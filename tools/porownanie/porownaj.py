"""Porównanie modelu ze zdjęciem: dopasowanie kamery do zdjęcia i arkusz porównawczy.

Dla każdego podanego zdjęcia:
  1. dopasowuje kamerę (położenie, obrót, ogniskowa) metodą najmniejszych kwadratów
     do par punktów: punkt modelu (liczony z parametrów, jak geometria) i jego
     położenie na zdjęciu w pikselach (odczytane ręcznie z powiększenia z siatką,
     zapisane niżej w PUNKTY_ZDJEC),
  2. renderuje model (Cycles na CPU) z tej kamery w rozdzielczości zdjęcia,
  3. składa arkusz: zdjęcie | render | nałożenie (render na zdjęciu w 55 %, krzyżyki:
     czerwone = punkty odczytane ze zdjęcia, niebieskie = te same punkty modelu
     po rzutowaniu kamerą dopasowaną).

Zdjęcia nie są częścią repozytorium (data/zrodla.md): ścieżki podaje się w wywołaniu,
a arkusze trafiają do katalogu wyników (build/ jest ignorowany przez git).
Numery zdjęć jak w data/zrodla.md (FOTO_PRZOD_678: nr 6 i nr 3; FOTO_BOK: nr 5).

    python -I porownaj.py [--dane katalog] [--szybko] [--probki N] --wyjscie <katalog> \
        zdjecie_6=<plik.jpg> [zdjecie_3=<plik.jpg>] [zdjecie_5=<plik.jpg>]

Zdjęcie nr 5 (pomarańczowy Star z boku, kabina 642) służy do porównania podwozia i skrzyni
z boku: kamerę dopasowują punkty niezależne od odmiany kabiny (koła, naroża skrzyni, zbiornik).

Uruchamianie: bash tools/porownanie/porownaj.sh (ustawia Pythona z Blenderem).
"""
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TU, "..", "..", "src", "star"))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

import geometria as g  # noqa: E402
import parametry  # noqa: E402
import podglad  # noqa: E402
import scena  # noqa: E402
from uklad import Uklad  # noqa: E402


# --- punkty modelu (układ modelu: X w prawo, Y do przodu, Z w górę; metry) ---------
def punkty_modelu(p, u):
    """Charakterystyczne punkty rzeczywistego pojazdu w układzie modelu, z parametrów.

    Strona lewa pojazdu (x < 0) to strona bliższa na obu zdjęciach przodu 678."""
    b = p.m("szerokosc_kabiny") / 2
    c, c_wz = p.m("sciecie_naroza_poprzecznie"), p.m("sciecie_naroza_wzdluznie")
    y_przod = u.y_od_osi_przedniej("przednia_sciana_kabiny")
    y_zd = u.y_od_osi_przedniej("przod_zderzaka")
    y_drzwi_tyl = u.y_od_osi_przedniej("tylna_krawedz_drzwi")
    y_tyl = u.y_od_osi_przedniej("tylna_sciana_kabiny")
    el = "przod_kabiny_678.elementy."
    h_znak = p.m(el + "znak_firmowy.h")
    x_lamp = p.m(el + "reflektory.x_srodka_pary")
    h_lamp = p.m(el + "reflektory.h_osi")
    napis_x = p.m(el + "napis.szerokosc") / 2
    napis_dol = p.m_lista(el + "napis.h")[0]
    wlot_x = p.m(el + "wloty_dolne.szerokosc") / 2
    wlot_dol = p.m_lista(el + "wloty_dolne.h")[0]
    kier = p.m_lista(el + "kierunkowskazy.h")
    R = u.promien_kola
    opona = p.m("szerokosc_przekroju_opony_mm")
    szer_skrz = p.m("wymiary_mm.szerokosc") / 2
    y_skrz_tyl = u.y_os_t - p.m("zwis_tylny")
    okno_gora = p.m("gorna_krawedz_szyby_bocznej")
    okno_dol = p.m("dolna_krawedz_szyby_bocznej")
    ramka = p.m("ramka_szyby_drzwi_mm")
    y_skrz_przod = u.y_od_osi_przedniej("przod_skrzyni")
    y_zb = sorted(u.y_lista_od_osi_przedniej("wzdluz_mm.zbiornik_paliwa"))
    z_zb = sorted(p.m_lista("wysokosci_mm.zbiornik_paliwa"))
    x_zb = p.m("rozstaw_podluznic_mm") / 2 + p.m("odstep_zbiornika_od_ramy_mm") + p.m("glebokosc_zbiornika_paliwa_mm")
    # środek ściany ścięcia naroża (kierunkowskaz)
    xs, ys = -(b - c / 2), y_przod - c_wz / 2
    return {
        "znak": (0.0, y_przod, h_znak),
        "lampy_lewe": (-x_lamp, y_zd, h_lamp),
        "lampy_prawe": (x_lamp, y_zd, h_lamp),
        "napis_dol_lewy": (-napis_x, y_przod, napis_dol),
        "napis_dol_prawy": (napis_x, y_przod, napis_dol),
        "wlot_dolny_dol_lewy": (-wlot_x, y_przod, wlot_dol),
        "wlot_dolny_dol_prawy": (wlot_x, y_przod, wlot_dol),
        "kierunkowskaz_lewy_dol": (xs, ys, kier[0]),
        "kierunkowskaz_lewy_gora": (xs, ys, kier[1]),
        "okno_drzwi_tyl_gora": (-b, y_drzwi_tyl + ramka, okno_gora),
        "okno_drzwi_tyl_dol": (-b, y_drzwi_tyl + ramka, okno_dol),
        "dach_tyl_lewy": (-b + 0.03, y_tyl, p.m("wysokosc_kabiny") - 0.03),
        # piasty kół: środek zewnętrznej strony koła
        "kolo_przod_lewe": (-(p.m("rozstaw_kol_przod") + opona * 0.5) / 2, u.y_os_p, R),
        "kolo_tyl_lewe": (-(p.m("rozstaw_kol_tyl") + p.m("odstep_kol_blizniaczych_mm") + opona * 0.5) / 2, u.y_os_t, R),
        "skrzynia_tyl_gora_lewa": (-szer_skrz, y_skrz_tyl, p.m("gora_burty")),
        "skrzynia_tyl_dol_lewa": (-szer_skrz, y_skrz_tyl, p.m("spod_skrzyni")),
        # GRE-194/195: punkty niezależne od kabiny (zdjęcie nr 5 ma kabinę 642)
        "skrzynia_tyl_podloga_lewa": (-szer_skrz, y_skrz_tyl, p.m("wysokosc_podlogi_skrzyni")),
        "skrzynia_przod_gora_lewa": (-szer_skrz, y_skrz_przod, p.m("gora_burty")),
        "skrzynia_przod_podloga_lewa": (-szer_skrz, y_skrz_przod, p.m("wysokosc_podlogi_skrzyni")),
        "zbiornik_gora": (-x_zb, (y_zb[0] + y_zb[1]) / 2, z_zb[1]),
        "zbiornik_dol": (-x_zb, (y_zb[0] + y_zb[1]) / 2, z_zb[0]),
        "zbiornik_przod": (-x_zb, y_zb[1], (z_zb[0] + z_zb[1]) / 2),
        "zbiornik_tyl": (-x_zb, y_zb[0], (z_zb[0] + z_zb[1]) / 2),
    }


# --- punkty na zdjęciach (piksele, zdjęcia 1024 x 768, początek w lewym górnym rogu) ---
# Odczytane z powiększeń z siatką co 5 px; dokładność ok. 2-3 px. Część punktów przodu
# pochodzi z tools/pomiar_zdjecia/przod_z_tablicy.py (te same odczyty).
PUNKTY_ZDJEC = {
    # nr 6: zielony Star 200 na postumencie (zdjęcie główne)
    "zdjecie_6": {
        "znak": (347.3, 378.3),
        "lampy_lewe": (392.2, 478.3),
        "lampy_prawe": (266.0, 465.0),
        "napis_dol_lewy": (386.0, 400.0),
        "napis_dol_prawy": (311.7, 398.5),
        "wlot_dolny_dol_lewy": (385.0, 454.5),
        "wlot_dolny_dol_prawy": (309.3, 453.0),
        "kierunkowskaz_lewy_dol": (442.5, 429.3),
        "kierunkowskaz_lewy_gora": (442.5, 413.3),
        "okno_drzwi_tyl_gora": (545.0, 287.0),
        "okno_drzwi_tyl_dol": (546.0, 355.0),
        "dach_tyl_lewy": (585.6, 293.8),
        "kolo_przod_lewe": (537.0, 530.0),
        "kolo_tyl_lewe": (776.0, 560.0),
        "skrzynia_tyl_gora_lewa": (895.0, 442.0),
        "skrzynia_tyl_dol_lewa": (890.0, 497.0),
    },
    # nr 5: pomarańczowy Star z boku (kabina 642, ta sama bryła; zdjęcie 1160 x 768). Punkty
    # z tools/pomiar_zdjecia/estimate.py (te same odczyty): koła, naroża skrzyni, zbiornik,
    # szyba drzwi; do porównania podwozia i skrzyni z boku (GRE-194/195)
    "zdjecie_5": {
        "kolo_przod_lewe": (452.0, 532.0),
        "kolo_tyl_lewe": (839.0, 511.5),
        "skrzynia_przod_gora_lewa": (540.0, 343.3),
        "skrzynia_przod_podloga_lewa": (540.0, 413.3),
        "skrzynia_tyl_gora_lewa": (1010.0, 339.3),
        "skrzynia_tyl_podloga_lewa": (1010.0, 407.3),
        "zbiornik_gora": (660.0, 456.7),
        "zbiornik_dol": (660.0, 506.7),
        "zbiornik_przod": (601.7, 482.0),
        "zbiornik_tyl": (720.0, 481.0),
        "okno_drzwi_tyl_gora": (443.0, 255.0),
        "okno_drzwi_tyl_dol": (443.0, 334.0),
    },
    # nr 3: zielony z przyczepą; inne (wyższe) podwozie, więc tylko punkty kabiny
    "zdjecie_3": {
        "znak": (227.5, 376.5),
        "napis_dol_lewy": (276.7, 400.0),
        "napis_dol_prawy": (184.0, 401.0),
        "wlot_dolny_dol_lewy": (280.0, 458.0),
        "wlot_dolny_dol_prawy": (181.7, 458.5),
        "kierunkowskaz_lewy_dol": (350.0, 422.7),
        "kierunkowskaz_lewy_gora": (350.0, 408.3),
        "okno_drzwi_tyl_gora": (439.5, 256.0),
        "okno_drzwi_tyl_dol": (439.5, 332.0),
    },
}
ROZMIARY_ZDJEC = {"zdjecie_6": (1024, 768), "zdjecie_3": (1024, 768), "zdjecie_5": (1160, 768)}
# punkt startowy dopasowania: (położenie kamery, punkt, na który patrzy)
START = {
    "zdjecie_6": ((-7.0, 13.0, 1.6), (0.0, 0.5, 1.2)),
    "zdjecie_3": ((-5.0, 9.0, 1.6), (0.0, 1.8, 1.5)),
    "zdjecie_5": ((-11.0, 2.0, 1.5), (0.0, -0.5, 1.0)),
}


# --- dopasowanie kamery ---------------------------------------------------------
def _macierz(ex, ey, ez):
    return np.array(Euler((ex, ey, ez), "XYZ").to_matrix())


def rzutuj(x, P, W, H):
    """x = [cx, cy, cz, ex, ey, ez, f_px]; P: (N, 3). Zwraca (N, 2) pikseli."""
    R = _macierz(*x[3:6])
    pc = (P - x[:3]) @ R          # = R^T (P - C), wierszami
    z = -pc[:, 2]
    return np.stack([W / 2 + x[6] * pc[:, 0] / z, H / 2 - x[6] * pc[:, 1] / z], axis=1)


def dopasuj(P, Q, W, H, start):
    """Levenberg-Marquardt z jakobianem numerycznym. Zwraca (x, błąd RMS w px)."""
    pol, cel = start
    kier = Vector(cel) - Vector(pol)
    e = kier.to_track_quat("-Z", "Y").to_euler("XYZ")
    x = np.array(list(pol) + [e.x, e.y, e.z, 1500.0])
    lam = 1e-3

    def reszty(v):
        return (rzutuj(v, P, W, H) - Q).ravel()

    r = reszty(x)
    for _ in range(500):
        J = np.empty((r.size, x.size))
        for i in range(x.size):
            d = 1e-6 * max(1.0, abs(x[i]))
            xp = x.copy()
            xp[i] += d
            J[:, i] = (reszty(xp) - r) / d
        A = J.T @ J
        g = J.T @ r
        while True:
            krok = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -g)
            xn = x + krok
            rn = reszty(xn)
            if rn @ rn < r @ r:
                x, r, lam = xn, rn, max(lam / 3, 1e-9)
                break
            lam *= 4
            if lam > 1e8:
                break
        if lam > 1e8 or np.linalg.norm(krok) < 1e-10:
            break
    return x, math.sqrt(float(r @ r) / (r.size / 2))


# --- obrazy (numpy, bez dodatkowych bibliotek) -------------------------------------
def wczytaj(sciezka):
    """Obraz jako tablica (H, W, 4) float, wiersz 0 = góra."""
    im = bpy.data.images.load(sciezka)
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
    bpy.data.images.remove(im)
    return a


def zapisz(a, sciezka):
    h, w = a.shape[:2]
    im = bpy.data.images.new(os.path.basename(sciezka), w, h, alpha=False)
    im.pixels.foreach_set(np.ascontiguousarray(a[::-1]).ravel())
    im.filepath_raw = sciezka
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


def skaluj(a, w, h):
    """Najbliższy sąsiad (wystarczy do arkusza)."""
    ys = (np.arange(h) * a.shape[0] / h).astype(int)
    xs = (np.arange(w) * a.shape[1] / w).astype(int)
    return a[ys][:, xs]


def krzyzyk(a, u, v, kolor, r=6):
    h, w = a.shape[:2]
    u, v = int(round(u)), int(round(v))
    for d in range(-r, r + 1):
        for (yy, xx) in ((v, u + d), (v + d, u), (v + 1, u + d), (v + d, u + 1)):
            if 0 <= yy < h and 0 <= xx < w:
                a[yy, xx, :3] = kolor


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
        if k not in PUNKTY_ZDJEC:
            sys.exit("Nieznane zdjęcie '%s' (znane: %s)" % (k, ", ".join(sorted(PUNKTY_ZDJEC))))
    os.makedirs(wyj, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = parametry.Parametry(parametry.katalog_danych())
    u = Uklad(p)
    model = scena.zbuduj_ciezarowke(p)
    kola = scena.kola_na_lokatorach(p, model)
    sc = podglad.przygotuj_scene(model.obiekty + kola, szybko, slonce_rot=(40.0, 0.0, -120.0))
    bpy.data.objects["podloze"].hide_render = True
    sc.render.film_transparent = True
    sc.cycles.samples = 8 if szybko else probki
    pm = punkty_modelu(p, u)

    for klucz, sciezka in sorted(zdjecia.items()):
        W, H = ROZMIARY_ZDJEC[klucz]
        nazwy = sorted(PUNKTY_ZDJEC[klucz])
        P = np.array([pm[n] for n in nazwy])
        Q = np.array([PUNKTY_ZDJEC[klucz][n] for n in nazwy])
        x, rms = dopasuj(P, Q, W, H, START[klucz])
        print("KAMERA %s: położenie (%.2f, %.2f, %.2f) m, obrót XYZ (%.1f, %.1f, %.1f) st., ogniskowa %.0f px, "
              "błąd RMS %.1f px (%d punktów)" % (klucz, *x[:3], *np.degrees(x[3:6]), x[6], rms, len(nazwy)))
        rz = rzutuj(x, P, W, H)
        for n, q, r in zip(nazwy, Q, rz):
            print("   %-26s zdjęcie (%6.1f, %6.1f)  model (%6.1f, %6.1f)" % (n, q[0], q[1], r[0], r[1]))

        dane = bpy.data.cameras.new("kam_" + klucz)
        dane.sensor_fit = "HORIZONTAL"
        dane.sensor_width = 36.0
        dane.lens = x[6] * 36.0 / W
        dane.clip_start = 0.1
        kam = bpy.data.objects.new("kam_" + klucz, dane)
        sc.collection.objects.link(kam)
        kam.location = tuple(x[:3])
        kam.rotation_euler = Euler(tuple(x[3:6]), "XYZ")
        sc.camera = kam
        skala = 0.5 if szybko else 1.0
        sc.render.resolution_x, sc.render.resolution_y = int(W * skala), int(H * skala)
        plik_r = os.path.join(wyj, "render_%s.png" % klucz)
        sc.render.filepath = plik_r
        bpy.ops.render.render(write_still=True)

        foto = skaluj(wczytaj(os.path.abspath(sciezka)), W, H)
        rend = skaluj(wczytaj(plik_r), W, H)
        alfa = rend[..., 3:4]
        tlo = np.ones_like(rend)
        tlo[..., :3] = 0.82
        panel_r = rend * alfa + tlo * (1 - alfa)
        panel_r[..., 3] = 1.0
        nal = foto.copy()
        nal[..., :3] = foto[..., :3] * (1 - 0.55 * alfa) + rend[..., :3] * 0.55 * alfa
        for q, r in zip(Q, rz):
            krzyzyk(nal, q[0], q[1], (1.0, 0.1, 0.1))
            krzyzyk(nal, r[0], r[1], (0.1, 0.3, 1.0))
        przerwa = np.ones((H, 8, 4), dtype=np.float32)
        arkusz = np.concatenate([foto, przerwa, panel_r, przerwa, nal], axis=1)
        arkusz[..., 3] = 1.0
        plik = os.path.join(wyj, "porownanie_%s.png" % klucz)
        zapisz(arkusz, plik)
        print("ARKUSZ OK: %s" % plik)

        # zbliżenia: kabina (obwiednia z detalami) i podwozie ze skrzynią za kabiną
        # (GRE-194/195), rzutowane kamerą, z marginesem; dla zdjęcia nr 5 (inna kabina) tylko podwozie
        kab = [o for o in model.obiekty if o["star_czesc"] == "cab"]
        y_kab = g.obwiednia(kab)[0][1]
        pod = [o for o in model.obiekty if o["star_czesc"] == "chs" and g.obwiednia([o])[1][1] < y_kab + 0.3] + kola
        for nazwa_z, obiekty_z in (("kabina", kab), ("podwozie", pod)):
            if nazwa_z == "kabina" and klucz == "zdjecie_5":
                continue
            mn, mx = g.obwiednia(obiekty_z)
            naroza = np.array([(x_, y_, z_) for x_ in (mn[0], mx[0]) for y_ in (mn[1], mx[1]) for z_ in (mn[2], mx[2])])
            pk = rzutuj(x, naroza, W, H)
            u0, v0 = np.clip(pk.min(0) - 15, 0, None).astype(int)
            u1, v1 = np.minimum(pk.max(0) + 15, (W, H)).astype(int)
            wys_z = 560
            szer_z = int(round((u1 - u0) * wys_z / (v1 - v0)))
            panele = [skaluj(a[v0:v1, u0:u1], szer_z, wys_z) for a in (foto, panel_r, nal)]
            przerwa = np.ones((wys_z, 8, 4), dtype=np.float32)
            zbl = np.concatenate([panele[0], przerwa, panele[1], przerwa, panele[2]], axis=1)
            zbl[..., 3] = 1.0
            plik = os.path.join(wyj, "%s_%s.png" % (nazwa_z, klucz))
            zapisz(zbl, plik)
            print("ARKUSZ OK: %s" % plik)


if __name__ == "__main__":
    main()
