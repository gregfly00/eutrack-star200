"""Porównanie wnętrza kabiny ze zdjęciami wnętrza (GRE-201..204) i widok kierowcy z gry.

Dla każdego podanego zdjęcia wnętrza:
  1. kamera: dla zdjęcia w2 (od drzwi kierowcy w poprzek kabiny) dopasowana metodą
     najmniejszych kwadratów do par punkt kabiny - piksel (krawędzie okien prawych drzwi,
     tylnej szyby bocznej, tylnej szyby i słupka szyby czołowej: wymiary kabiny z danych,
     niezależne od wnętrza); dla zdjęcia w1 (zza kierownicy) ustawiona ręcznie
     (KAMERY_RECZNE), bo na zdjęciu brak pewnych punktów kabiny,
  2. render wnętrza (Cycles na CPU) z tej kamery w rozdzielczości zdjęcia; przy zdjęciu w2
     lewe drzwi są ukryte (na zdjęciu otwarte),
  3. arkusz: zdjęcie | render | nałożenie (render na zdjęciu w 55 %, krzyżyki: czerwone =
     punkty ze zdjęcia, niebieskie = punkty modelu po rzutowaniu).
Do tego zawsze: widok kierowcy jak w grze (kierowca_gra.png): z punktu oka, z kątem widzenia
i domyślnym pochyleniem kamery wnętrza (def/camera/units/eutrack_star200.sui).

Zdjęcia nie są częścią repozytorium (data/zrodla.md, FOTO_WNETRZE); arkusze trafiają do
katalogu wyników (build/ jest ignorowany przez git).

    python -I porownaj_wnetrze.py [--dane katalog] [--szybko] [--probki N] --wyjscie <katalog> \
        [zdjecie_w1=<plik.jpg>] [zdjecie_w2=<plik.jpg>]

Uruchamianie: bash tools/porownanie/porownaj_wnetrze.sh.
"""
import math
import os
import re
import sys

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
sys.path.insert(0, os.path.join(TU, "..", "..", "src", "star"))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

import geometria as g  # noqa: E402
import kabina  # noqa: E402
import materialy  # noqa: E402
import parametry  # noqa: E402
import wnetrze  # noqa: E402
from porownaj import krzyzyk, rzutuj, skaluj, wczytaj, zapisz  # noqa: E402
from uklad import Uklad  # noqa: E402

ROZMIARY = {"zdjecie_w1": (1024, 768), "zdjecie_w2": (1024, 768)}

# Zdjęcie w2: piksele odczytane z powiększeń z siatką (krawędzie proste przedłużone do narożników).
PUNKTY_W2 = {
    "okno_drzwi_p_tyl_gora": (685.0, 100.0),
    "okno_drzwi_p_tyl_dol": (685.0, 312.0),
    "szyba_bt_p_przod_gora": (737.0, 105.0),
    "szyba_bt_p_przod_dol": (737.0, 312.0),
    "szyba_bt_p_tyl_gora": (820.0, 105.0),
    "szyba_bt_p_tyl_dol": (820.0, 312.0),
    "szyba_tylna_p_dol": (862.0, 220.0),
    "szyba_tylna_l_dol": (980.0, 220.0),
    "szyba_tylna_p_gora": (860.0, 100.0),
    "szyba_tylna_l_gora": (973.0, 62.0),
    "szyba_czolowa_p_gora": (422.0, 82.0),
    "szyba_czolowa_p_dol": (360.0, 300.0),
}
START_W2 = ((-1.4, 2.3, 1.8), (1.0, 1.5, 1.6))
# Ogniskowa w pikselach (obraz 1024 px szerokości). Przy wolnej ogniskowej dopasowanie ucieka
# w daleką kamerę z teleobiektywem (okna kabiny na zdjęciu mają inne proporcje niż w modelu),
# więc ogniskowa jest stała: zdjęcie w1 ma w metadanych EXIF ogniskową 42 mm (odpowiednik
# małego obrazka), co daje ok. 1200-1350 px; zdjęcie w2 metadanych nie ma, wygląda na
# szeroki kąt zestawu tego aparatu (ok. 27 mm odpowiednika) - przyjęte 800 px.
OGNISKOWA_PX = {"zdjecie_w1": 1250.0, "zdjecie_w2": 800.0}

# Zdjęcie w1: kamera ręczna (położenie, cel, poziomy kąt widzenia w stopniach), dobrana tak,
# żeby piasta kierownicy, tablica i przednia krawędź lewych drzwi wypadły jak na zdjęciu.
KAMERY_RECZNE = {
    "zdjecie_w1": ((-0.12, 1.40, 2.10), (-0.50, 2.30, 1.52)),
}


def dopasuj_stala_ogniskowa(P, Q, W, H, start, f):
    """Jak porownaj.dopasuj, ale z ustaloną ogniskową f (piksele): 6 niewiadomych."""
    pol, cel = start
    e = (Vector(cel) - Vector(pol)).to_track_quat("-Z", "Y").to_euler("XYZ")
    x = np.array(list(pol) + [e.x, e.y, e.z])
    lam = 1e-3

    def reszty(v):
        return (rzutuj(np.append(v, f), P, W, H) - Q).ravel()

    r = reszty(x)
    for _ in range(500):
        J = np.empty((r.size, x.size))
        for i in range(x.size):
            d = 1e-6 * max(1.0, abs(x[i]))
            xp = x.copy()
            xp[i] += d
            J[:, i] = (reszty(xp) - r) / d
        A = J.T @ J
        gr = J.T @ r
        while True:
            krok = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -gr)
            rn = reszty(x + krok)
            if rn @ rn < r @ r:
                x, r, lam = x + krok, rn, max(lam / 3, 1e-9)
                break
            lam *= 4
            if lam > 1e8:
                break
        if lam > 1e8 or np.linalg.norm(krok) < 1e-10:
            break
    return np.append(x, f), math.sqrt(float(r @ r) / (r.size / 2))


def punkty_kabiny(p, u):
    k = kabina.Bryla(p, u)
    xw = k.b - k.t
    z0, z1 = p.m("dolna_krawedz_szyby_bocznej"), p.m("gorna_krawedz_szyby_bocznej")
    y_okno0 = k.y_drzwi_tyl + p.m("ramka_szyby_drzwi_mm")
    y_sb1 = k.y_drzwi_tyl - p.m("szyba_boczna_tylna_odstep_mm")
    y_sb0 = y_sb1 - p.m("szyba_boczna_tylna_szerokosc_mm")
    tw = p.m("tylna_szyba_szerokosc_mm") / 2
    zt0 = p.m("tylna_szyba_dolna_krawedz_mm")
    zt1 = zt0 + p.m("tylna_szyba_wysokosc_mm")
    yt = k.y_tyl + k.t
    S = k.sigma_konca_szyby()
    return {
        "okno_drzwi_p_tyl_gora": (xw, y_okno0, z1), "okno_drzwi_p_tyl_dol": (xw, y_okno0, z0),
        "szyba_bt_p_przod_gora": (xw, y_sb1, z1), "szyba_bt_p_przod_dol": (xw, y_sb1, z0),
        "szyba_bt_p_tyl_gora": (xw, y_sb0, z1), "szyba_bt_p_tyl_dol": (xw, y_sb0, z0),
        "szyba_tylna_p_dol": (tw, yt, zt0), "szyba_tylna_l_dol": (-tw, yt, zt0),
        "szyba_tylna_p_gora": (tw, yt, zt1), "szyba_tylna_l_gora": (-tw, yt, zt1),
        "szyba_czolowa_p_gora": k.punkt_przodu(S, k.z_szyby_gora, -k.t),
        "szyba_czolowa_p_dol": k.punkt_przodu(S, k.z_szyby_dol, -k.t),
    }


def ustawienia_kamery_gry(repo):
    """(fov, pochylenie) z definicji kamery wnętrza (pierwsza jednostka w pliku .sui)."""
    with open(os.path.join(repo, "mod", "star200_test", "def", "camera", "units", "eutrack_star200.sui"),
              encoding="utf-8") as f:
        tekst = f.read()
    fov = float(re.search(r"camera_fov:\s*([-\d.]+)", tekst).group(1))
    poch = float(re.search(r"mouse_up_down_default:\s*([-\d.]+)", tekst).group(1))
    return fov, poch


def scena_wnetrza(p, u, szybko, probki):
    statyczne = wnetrze.zbuduj_statyczne(p, u)
    ruchome = [o for k in wnetrze.zbuduj_ruchome(p, u).values() for o in k.obiekty]
    wszystkie = statyczne + ruchome
    for o in wszystkie:
        o.data.materials.clear()
        o.data.materials.append(materialy.material_podgladu(o["star_material"]))
    # otoczenie: jezdnia, słońce, niebo; w kabinie słabe światło rozproszone (jak w dzień przez okna)
    podloze = g.prostopadloscian("podloze", (-40, -40, -0.02), (40, 60, 0.0))
    mat = bpy.data.materials.new("podloze")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.25, 0.32, 0.18, 1.0)
    podloze.data.materials.append(mat)
    slonce = bpy.data.objects.new("slonce", bpy.data.lights.new("slonce", "SUN"))
    slonce.data.energy = 4.0
    slonce.rotation_euler = Euler((math.radians(50), math.radians(10), math.radians(200)))
    bpy.context.collection.objects.link(slonce)
    oko = Vector(wnetrze.oko(p, u))
    for i, (dx, dy) in enumerate(((0.3, 0.3), (-0.3, -0.1), (0.6, 0.6))):
        sw = bpy.data.objects.new("lampa%d" % i, bpy.data.lights.new("lampa%d" % i, "POINT"))
        sw.data.energy = 25.0
        sw.data.shadow_soft_size = 0.3
        sw.location = oko + Vector((dx, dy, 0.1))
        bpy.context.collection.objects.link(sw)
    swiat = bpy.data.worlds.new("swiat")
    swiat.use_nodes = True
    swiat.node_tree.nodes["Background"].inputs["Color"].default_value = (0.72, 0.80, 0.90, 1.0)
    swiat.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.2
    sc = bpy.context.scene
    sc.world = swiat
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 8 if szybko else probki
    sc.render.film_transparent = False
    return sc, wszystkie


def kamera(nazwa, pol, rot=None, cel=None, kat_poziomy=None, ogniskowa_px=None, W=1024):
    dane = bpy.data.cameras.new(nazwa)
    dane.sensor_fit = "HORIZONTAL"
    dane.sensor_width = 36.0
    if kat_poziomy is not None:
        dane.angle = math.radians(kat_poziomy)
    else:
        dane.lens = ogniskowa_px * 36.0 / W
    dane.clip_start = 0.03
    obj = bpy.data.objects.new(nazwa, dane)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = tuple(pol)
    if rot is not None:
        obj.rotation_euler = Euler(tuple(rot), "XYZ")
    else:
        obj.rotation_euler = (Vector(cel) - Vector(pol)).to_track_quat("-Z", "Y").to_euler()
    return obj


def arkusz(foto, plik_r, W, H, wyj, klucz, Q=None, rz=None):
    rend = skaluj(wczytaj(plik_r), W, H)
    rend[..., 3] = 1.0
    nal = foto.copy()
    nal[..., :3] = foto[..., :3] * 0.45 + rend[..., :3] * 0.55
    if Q is not None:
        for q, r in zip(Q, rz):
            krzyzyk(nal, q[0], q[1], (1.0, 0.1, 0.1))
            krzyzyk(nal, r[0], r[1], (0.1, 0.3, 1.0))
    przerwa = np.ones((H, 8, 4), dtype=np.float32)
    ark = np.concatenate([foto, przerwa, rend, przerwa, nal], axis=1)
    ark[..., 3] = 1.0
    plik = os.path.join(wyj, "porownanie_%s.png" % klucz)
    zapisz(ark, plik)
    print("ARKUSZ OK: %s" % plik)


def main():
    arg = parametry.bez_opcji()[1:]
    szybko = "--szybko" in arg
    arg = [a for a in arg if a != "--szybko"]
    probki = 24
    if "--probki" in arg:
        i = arg.index("--probki")
        probki = int(arg[i + 1])
        del arg[i:i + 2]
    i = arg.index("--wyjscie")
    wyj = os.path.abspath(arg[i + 1])
    del arg[i:i + 2]
    zdjecia = dict(a.split("=", 1) for a in arg)
    for k in zdjecia:
        if k not in ROZMIARY:
            sys.exit("Nieznane zdjęcie '%s' (znane: %s)" % (k, ", ".join(sorted(ROZMIARY))))
    os.makedirs(wyj, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = parametry.Parametry(parametry.katalog_danych())
    u = Uklad(p)
    sc, obiekty = scena_wnetrza(p, u, szybko, probki)
    skala = 0.5 if szybko else 1.0

    # widok kierowcy jak w grze: oko, kąt widzenia kamery wnętrza (przyjęty jako pionowy, jak
    # suwak FOV w grze) i domyślne pochylenie (mouse_up_down_default), obraz 16:9
    fov, poch = ustawienia_kamery_gry(os.path.join(TU, "..", ".."))
    oko = Vector(wnetrze.oko(p, u))
    kier = Vector((0.0, math.cos(math.radians(poch)), math.sin(math.radians(poch))))
    kam = kamera("kam_gra", oko, cel=oko + kier, kat_poziomy=None, ogniskowa_px=1.0)
    kam.data.sensor_fit = "VERTICAL"
    kam.data.angle = math.radians(fov)
    sc.camera = kam
    sc.render.resolution_x, sc.render.resolution_y = int(960 * skala), int(540 * skala)
    sc.render.filepath = os.path.join(wyj, "kierowca_gra.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER OK: %s (camera_fov %.0f pionowo, pochylenie %.0f)" % (sc.render.filepath, fov, poch))

    for klucz, sciezka in sorted(zdjecia.items()):
        W, H = ROZMIARY[klucz]
        ukryte = []
        Q = rz = None
        if klucz == "zdjecie_w2":
            pk = punkty_kabiny(p, u)
            nazwy = sorted(PUNKTY_W2)
            P = np.array([pk[n] for n in nazwy])
            Q = np.array([PUNKTY_W2[n] for n in nazwy])
            x, rms = dopasuj_stala_ogniskowa(P, Q, W, H, START_W2, OGNISKOWA_PX[klucz])
            rz = rzutuj(x, P, W, H)
            print("KAMERA %s: położenie (%.2f, %.2f, %.2f) m, obrót XYZ (%.1f, %.1f, %.1f) st., ogniskowa %.0f px, "
                  "błąd RMS %.1f px (%d punktów)" % (klucz, *x[:3], *np.degrees(x[3:6]), x[6], rms, len(nazwy)))
            for n, q, r in zip(nazwy, Q, rz):
                print("   %-26s zdjęcie (%6.1f, %6.1f)  model (%6.1f, %6.1f)" % (n, q[0], q[1], r[0], r[1]))
            kam = kamera("kam_" + klucz, x[:3], rot=x[3:6], ogniskowa_px=x[6], W=W)
            ukryte = [o for o in obiekty if o.get("star_drzwi") == "l"]
        else:
            pol, cel = KAMERY_RECZNE[klucz]
            kam = kamera("kam_" + klucz, pol, cel=cel, ogniskowa_px=OGNISKOWA_PX[klucz], W=W)
            print("KAMERA %s: ręczna, położenie (%.2f, %.2f, %.2f), cel (%.2f, %.2f, %.2f), ogniskowa %.0f px" % (
                klucz, *pol, *cel, OGNISKOWA_PX[klucz]))
        for o in obiekty:
            o.hide_render = o in ukryte
        sc.camera = kam
        sc.render.resolution_x, sc.render.resolution_y = int(W * skala), int(H * skala)
        plik_r = os.path.join(wyj, "render_%s.png" % klucz)
        sc.render.filepath = plik_r
        bpy.ops.render.render(write_still=True)
        foto = skaluj(wczytaj(os.path.abspath(sciezka)), W, H)
        arkusz(foto, plik_r, W, H, wyj, klucz, Q, rz)
    print("PORÓWNANIE WNĘTRZA OK: %s" % wyj)


if __name__ == "__main__":
    main()
