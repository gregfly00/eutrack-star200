"""Wnętrze kabiny 678 (GRE-201..204): model statyczny i części ruchome.

Źródło kształtu: dwa zdjęcia wnętrza Stara 200 (FOTO_WNETRZE w data/zrodla.md, tylko do
oglądania) i spis tablicy przyrządów w spec.yaml (wnetrze). Wymiary: spec.yaml i
data/parametry_robocze.yaml, sekcja wnetrze_kabiny (wszystkie ze statusem szacunek).

Część statyczna (model wnętrza):
  - powłoka kabiny z otworami okien i drzwi, podłoga (kopie brył z kabina.py, od środka
    w kolorze nadwozia; podłoga z gumową matą), więc okna wnętrza zgadzają się z kabiną,
  - pulpit: górna nakładka na całą szerokość z zaokrągloną krawędzią, niższa ściana pulpitu
    po prawej z otworem schowka, szczeliny nawiewu szyby,
  - tablica przyrządów: obudowa z obrzeżem, pięć wskaźników (oprawy, tarcze z teksturą
    rysowaną skryptem), lampki kontrolne (zgaszone klosze), przełączniki dźwigienkowe,
    tabliczki opisowe, gałki, stacyjka z kluczykiem,
  - kolumna kierownicy z obudową przełączników, pedały, dźwignia zmiany biegów,
  - osłona silnika między fotelami i szerokie siedzisko pasażera z oparciem, fotel kierowcy,
  - boczki drzwi (okleina drewnopodobna) z podłokietnikiem, korbką szyby i klamką,
    okleina dolnej części ściany tylnej i ścian bocznych za drzwiami,
  - podsufitka pikowana, osłony przeciwsłoneczne, uchwyt na słupku przy drzwiach kierowcy.
Część ruchoma (model animowany, szkielet; każda część na własnej kości):
  - kierownica na kości "steering_w" (nazwa kości według wiki SCS, Truck Interior
    Animations and IDs),
  - wskazówki pięciu wskaźników, dźwignia kierunkowskazów, dźwignia hamulca ręcznego,
  - zapalone lampki kontrolne: świecąca nakładka schowana w kloszu, animacja wysuwa ją
    przed klosz (dwa stany jak w wiki: 0 zgaszona, 1 zapalona).

Początek układu modelu wnętrza = oko kierowcy (lokator "interior" w modelu kabiny).
Funkcje zwracają bryły w układzie ciężarówki; eksport przesuwa je o -oko(p, u).
Moduł nie zależy od dodatku SCS.
"""
import math

import bmesh
from mathutils import Matrix, Vector

import geometria as g
import kabina
import materialy
import wnetrze_tarcze
from uklad import oznacz

# ----------------------------------------------------------------- wskaźniki i lampki
# Kolejność i przeznaczenie wskaźników. Funkcje trzech z pięciu wskaźników są nieustalone
# (spec.yaml: wnetrze.nieustalone); przyjęte jak niżej i opisane w parametrach.
#   klucz: (kość, atrybut animacji w definicji wnętrza, parametr skali, opis wyglądu tarczy)
WSKAZNIKI = {
    "predkosciomierz": ("predkosc", "speedometer_anim"),
    "temperatura": ("temperatura", "water_temp_anim"),
    "paliwo": ("paliwo", "fuel_anim"),
    "olej": ("olej", "oil_pressure_anim"),
    "powietrze": ("powietrze", "air_pressure_anim"),
}

CZARNA = (0.035, 0.035, 0.04)
BIALA = (0.93, 0.92, 0.87)


def opis_tarczy(nazwa, zakres, kat):
    """Wygląd tarczy (kolory i podział skali) dla wnetrze_tarcze.tarcza."""
    a, b = zakres
    if nazwa == "predkosciomierz":
        # zdjęcie 1: czarna tarcza, białe liczby co 20 km/h, żółto-pomarańczowy pas po obwodzie
        return dict(zakres=zakres, kat=kat, duze=10, male=5, liczby=[a + 20 * i for i in range(int((b - a) // 20) + 1)],
                    tlo=CZARNA, rysunek=BIALA, luki=[(a, b, (0.95, 0.66, 0.12), 0.91, 0.965)], jednostka="km/h",
                    licznik=6)
    if nazwa == "temperatura":
        # zdjęcie 1: czarna tarcza, pomarańczowy łuk u góry, biały symbol w dole
        return dict(zakres=zakres, kat=kat, duze=(b - a) / 4, male=(b - a) / 8, liczby=[a, (a + b) / 2, b],
                    tlo=CZARNA, rysunek=BIALA, wysokosc_liczb=0.2,
                    luki=[(a, a + 0.75 * (b - a), (0.95, 0.55, 0.12), 0.91, 0.965),
                          (a + 0.75 * (b - a), b, (0.85, 0.12, 0.08), 0.84, 0.965)],
                    symbol="termometr", kolor_symbolu=(0.95, 0.6, 0.12))
    if nazwa == "paliwo":
        return dict(zakres=zakres, kat=kat, duze=(b - a) / 4, male=(b - a) / 8, liczby=[a, (a + b) / 2, b],
                    tlo=CZARNA, rysunek=BIALA, wysokosc_liczb=0.2,
                    luki=[(a, a + 0.15 * (b - a), (0.85, 0.12, 0.08), 0.84, 0.965)], symbol="dystrybutor")
    if nazwa == "olej":
        return dict(zakres=zakres, kat=kat, duze=1, male=0.5, liczby=list(range(int(a), int(b) + 1, 2)),
                    tlo=CZARNA, rysunek=BIALA, wysokosc_liczb=0.2,
                    luki=[(a, a + 0.15 * (b - a), (0.85, 0.12, 0.08), 0.84, 0.965)], jednostka="bar",
                    symbol="oliwiarka")
    if nazwa == "powietrze":
        # zdjęcie 1: biała tarcza z polami czerwonym i zielonym
        return dict(zakres=zakres, kat=kat, duze=2, male=1, liczby=list(range(int(a), int(b) + 1, 2)),
                    tlo=(0.92, 0.91, 0.86), rysunek=(0.05, 0.05, 0.05), wysokosc_liczb=0.19,
                    luki=[(a, a + 0.45 * (b - a), (0.80, 0.10, 0.08), 0.78, 0.9),
                          (a + 0.55 * (b - a), a + 0.8 * (b - a), (0.10, 0.58, 0.22), 0.78, 0.9)],
                    jednostka="bar")
    raise KeyError(nazwa)


# Lampki kontrolne: (rząd, kolor ze spec.yaml, kość albo None = bez animacji, atrybut wnętrza).
# Przypisanie funkcji do kolorów jest naszym wyborem (spec.yaml podaje tylko kolory).
LAMPKI_GORNE = [("czerwona_duza", "l_postoj", "button_parking_brake"),
                ("czerwona", "l_powietrze", "indicator_low_air_pressure"),
                ("zielona", "l_kier_l", "button_left_blinker"),
                ("zielona", "l_kier_p", "button_right_blinker"),
                ("zielona", "l_swiatla", "button_lights")]
LAMPKI_DOLNE = [("czerwona", "l_ladowanie", "button_battery_warning"),
                ("pomaranczowa", "l_paliwo", "button_low_fuel"),
                ("fioletowa", "l_drogowe", "button_high_beam_lights"),
                ("czerwona", "l_olej", "indicator_low_oil_pressure"),
                ("czerwona", "l_temp", "button_water_temp")]
KOLORY_LAMPEK = {"czerwona": "czerwony", "czerwona_duza": "czerwony", "zielona": "zielony",
                 "pomaranczowa": "pomaranczowy", "fioletowa": "fioletowy"}
SWIATLA = {"czerwony": "swiatlo_czerwone", "zielony": "swiatlo_zielone", "pomaranczowy": "swiatlo_pomaranczowe",
           "fioletowy": "swiatlo_fioletowe"}


def oko(p, u):
    """Punkt oka kierowcy (x, y, z) w układzie modelu ciężarówki."""
    return (-p.m("oko_kierowcy_od_srodka_mm"),
            u.y_od_osi_przedniej("tylna_sciana_kabiny") + p.m("oko_przed_tylna_sciana_mm"),
            p.m("podloga_kabiny_mm") + p.m("oko_nad_podloga_mm"))


def _w_ukladzie(obj, macierz):
    obj.data.transform(macierz)
    obj.data.update()
    return obj


def _baza(os_x, os_y, os_z, srodek):
    """Macierz 4x4: kolumny = osie lokalne, przesunięcie = srodek."""
    return Matrix((
        (os_x[0], os_y[0], os_z[0], srodek[0]),
        (os_x[1], os_y[1], os_z[1], srodek[1]),
        (os_x[2], os_y[2], os_z[2], srodek[2]),
        (0.0, 0.0, 0.0, 1.0)))


def _obrotowa_z(nazwa, profil, boki=24, gladki=True):
    """Bryła obrotowa o osi Z lokalnej: profil (z, r) jak w geometria.obrot (tam oś X)."""
    obj = g.obrot(nazwa, profil, boki=boki, gladki=gladki)
    return _w_ukladzie(obj, Matrix.Rotation(-math.pi / 2, 4, "Y"))


def _krazek(nazwa, r, boki=48):
    """Płaski krążek w płaszczyźnie XY (normalna +Z) z mapą UV obejmującą cały krążek."""
    bm = bmesh.new()
    srodek = bm.verts.new((0.0, 0.0, 0.0))
    obwod = [bm.verts.new((r * math.cos(2 * math.pi * k / boki), r * math.sin(2 * math.pi * k / boki), 0.0))
             for k in range(boki)]
    for k in range(boki):
        bm.faces.new([srodek, obwod[k], obwod[(k + 1) % boki]])
    obj = g.obiekt_z_bmesh(nazwa, bm)
    uv = obj.data.uv_layers.active.data
    for petla in obj.data.loops:
        co = obj.data.vertices[petla.vertex_index].co
        uv[petla.index].uv = (0.5 + co.x / (2 * r), 0.5 + co.y / (2 * r))
    return obj


def _pierscien(nazwa, r_wew, r_zew, z0, z1, boki=32):
    """Pierścień (oprawa wskaźnika) o osi Z: od z0 do z1, z zaokrągloną górą."""
    rs = (r_wew + r_zew) / 2
    return _obrotowa_z(nazwa, [(z0, r_wew), (z0, r_zew), (z1 - 0.3 * (z1 - z0), r_zew), (z1, rs + 0.2 * (r_zew - rs)),
                              (z1, rs - 0.2 * (rs - r_wew)), (z1 - 0.3 * (z1 - z0), r_wew)], boki=boki)


def _poduszka(nazwa, x0, x1, y0, y1, z0, z1, r, kat_deg=0.0, os_y=None, os_z=None):
    """Poduszka/obicie: prostopadłościan o zaokrąglonych krawędziach równoległych do X
    (profil w płaszczyźnie Y-Z), obrócony o kat_deg wokół osi X przechodzącej przez (os_y, os_z)."""
    profil = g.prostokat_zaokraglony(y0, y1, z0, z1, r, kroki=3)
    obj = g.profil(nazwa, profil, "x", x0, x1)
    if kat_deg:
        oy = y0 if os_y is None else os_y
        oz = z0 if os_z is None else os_z
        m = (Matrix.Translation((0.0, oy, oz)) @ Matrix.Rotation(math.radians(kat_deg), 4, "X")
             @ Matrix.Translation((0.0, -oy, -oz)))
        _w_ukladzie(obj, m)
    return obj


class Geometria:
    """Położenia elementów wnętrza (wspólne dla brył, szkieletu, animacji i podglądu)."""

    def __init__(self, p, u):
        self.p, self.u = p, u
        self.k = kabina.Bryla(p, u)
        self.oko = Vector(oko(p, u))
        self.t = p.m("grubosc_scian_bryly_mm")
        self.b = p.m("szerokosc_kabiny") / 2
        self.x_wew = self.b - self.t
        self.z_podl = p.m("podloga_kabiny_mm")
        self.y_tyl = u.y_od_osi_przedniej("tylna_sciana_kabiny")
        self.y_tyl_wew = self.y_tyl + self.t
        self.y_przod = u.y_od_osi_przedniej("przednia_sciana_kabiny")
        z_szyby = sorted(p.m_lista("wysokosci_h.szyba_czolowa"))[0]
        self.z_pulpit = z_szyby - p.m("pulpit_ponizej_szyby_mm")
        self.y_pulpit = self.y_przod - self.t - p.m("pulpit_glebokosc_mm")  # tylna krawędź nakładki pulpitu
        self.z_czola = self.z_pulpit - p.m("pulpit_czolo_wysokosc_mm")    # dolna krawędź nakładki
        self.y_sciana = self.y_pulpit + p.m("pulpit_sciana_cofniecie_mm")  # ściana pulpitu pod nakładką
        self.z_sciana_dol = self.z_podl + p.m("pulpit_sciana_dol_nad_podloga_mm")

        # tablica przyrządów: górna krawędź pod nakładką pulpitu, płyta pochylona górą do przodu
        a = math.radians(p.liczba("pochylenie_tablicy_deg"))
        self.tab_w = p.m("tablica_szerokosc_mm")
        self.tab_h = p.m("tablica_wysokosc_mm")
        self.tab_x0 = self.oko.x + p.m("tablica_przesuniecie_x_mm") - self.tab_w / 2
        self.tab_gora = Vector((self.tab_x0, self.y_pulpit - p.m("tablica_wysuniecie_mm"),
                                self.z_pulpit - p.m("tablica_gora_pod_pulpitem_mm")))
        self.tab_dol = Vector((0.0, -math.sin(a), -math.cos(a)))     # wzdłuż płyty w dół
        self.tab_n = Vector((0.0, -math.cos(a), math.sin(a)))        # normalna ku kierowcy
        self.ex = Vector((1.0, 0.0, 0.0))

        # wskaźniki: położenie (u, v) na płycie, średnica tarczy, skala
        self.wskazniki = {}
        margines = p.m("tablica_margines_mm")
        for nazwa in WSKAZNIKI:
            d = p.m(nazwa + "_srednica_mm")
            uu, vv = p.liczba(nazwa + "_u"), p.liczba(nazwa + "_v")
            # tarcza mieści się w płycie (spec.yaml podaje położenia z dokładnością do kilku procent)
            r_opr = d / 2 + p.m("oprawa_szerokosc_mm")
            uu = min(max(uu, (r_opr + margines) / self.tab_w), 1 - (r_opr + margines) / self.tab_w)
            vv = min(max(vv, (r_opr + margines) / self.tab_h), 1 - (r_opr + margines) / self.tab_h)
            zakres = [float(x) for x in p.wartosc(nazwa + "_zakres")]
            kat = p.liczba(nazwa + "_kat_skali_deg")
            self.wskazniki[nazwa] = dict(u=uu, v=vv, r=d / 2, c=self.punkt_tablicy(uu, vv, p.m("tarcza_glebokosc_mm")),
                                         zakres=zakres, kat=kat)

        # kierownica: płaszczyzna wieńca pochylona o beta od poziomu, przód wyżej
        beta = math.radians(p.liczba("kierownica_pochylenie_deg"))
        self.kier_c = self.oko + Vector((0.0, p.m("kierownica_przed_okiem_mm"), -p.m("kierownica_pod_okiem_mm")))
        self.kier_os = Vector((0.0, -math.sin(beta), math.cos(beta)))   # oś obrotu, ku kierowcy i w górę
        self.kier_r = p.m("kierownica_srednica_mm") / 2

        # osłona silnika i siedzisko pasażera
        self.x_oslony = [v / 1000.0 for v in p.wartosc("oslona_silnika_x_mm")]
        self.z_oslony = self.z_podl + p.m("oslona_silnika_wysokosc_mm")

    # --- układy lokalne ------------------------------------------------------
    def punkt_tablicy(self, uu, vv, d=0.0):
        """Punkt płyty tablicy: uu, vv - ułamki szerokości (od lewej) i wysokości (od góry),
        d - odsunięcie od płyty ku kierowcy (m)."""
        return (self.tab_gora + self.ex * (uu * self.tab_w) + self.tab_dol * (vv * self.tab_h) + self.tab_n * d)

    def baza_tablicy(self, srodek):
        """Układ płyty tablicy: x w prawo, y w górę płyty, z ku kierowcy."""
        return _baza(self.ex, -self.tab_dol, self.tab_n, srodek)

    def baza_kierownicy(self):
        """Układ kierownicy: x = oś obrotu, y w prawo, z w płaszczyźnie wieńca do przodu."""
        return _baza(self.kier_os, self.ex, self.kier_os.cross(self.ex), self.kier_c)

    def y_czola_wew(self, x, z):
        """Y wewnętrznej powierzchni przedniej ściany kabiny (z zapasem) w miejscu x
        (płaskie czoło i ścięte naroża)."""
        k = self.k
        y = k.y_przodu(z) - self.t - 0.006
        nadmiar = abs(x) - (k.B - 0.4 * self.t)
        if nadmiar > 0:
            y -= nadmiar * k.c_wzdl / k.c
        return y


# ======================================================================= statyczne
def _powloka(p, u, w):
    """Kopie brył kabiny w materiałach wnętrza (szyby, detale zewnętrzne i nadkola pomijamy:
    nadkola leżą pod podłogą kabiny)."""
    wynik = []
    for o in kabina.zbuduj(p, u):
        if o["star_material"] == "szyba" or o.get("star_detal") or o.name.startswith("nadkole"):
            g.usun(o)
            continue
        material = "wykladzina" if o.name == "kabina_podloga" else "lakier_wnetrza"
        if o.name.startswith("drzwi_"):
            o["star_drzwi"] = o.name[-1]
        o.name = "wn_" + o.name
        wynik.append(oznacz(o, material, "wn"))
    return wynik


def _pulpit(p, w):
    """Nakładka pulpitu na całą szerokość, ściana pulpitu po prawej z otworem schowka, nawiewy."""
    wynik = []
    k = w.k
    r = p.m("pulpit_promien_krawedzi_mm")
    # punkty rzutu wnętrza kabiny przed tylną krawędzią nakładki, na dwóch wysokościach
    punkty = []
    for z in (w.z_pulpit, w.z_czola):
        for x, y in k.rzut(z, wciecie=w.t + 0.006):
            if y > w.y_pulpit + r:
                punkty.append((x, y, z))
        for sx in (-1, 1):
            x = sx * (w.x_wew - 0.006)
            punkty.append((x, w.y_czola_wew(x, z), z))
    # zaokrąglona tylna krawędź (ćwierć łuku u góry, pion w dół)
    for sx in (-1, 1):
        x = sx * (w.x_wew - 0.006)
        for i in range(5):
            th = math.radians(90.0 * i / 4)
            punkty.append((x, w.y_pulpit + r - r * math.sin(th), w.z_pulpit - r + r * math.cos(th)))
        punkty.append((x, w.y_pulpit, w.z_czola))
    wynik.append(oznacz(g.otoczka("pulpit", punkty, gladki=True), "pulpit", "wn"))

    # ściana pulpitu pod nakładką: od prawej krawędzi tablicy do prawej ściany kabiny
    x0 = w.tab_x0 + w.tab_w - 0.02
    x1 = w.x_wew - 0.006
    pkt = []
    for z in (w.z_czola + 0.01, w.z_sciana_dol):
        for x in (x0, x1):
            pkt += [(x, w.y_sciana, z), (x, w.y_czola_wew(x, z), z)]
        for xx, yy in k.rzut(z, wciecie=w.t + 0.006):
            if x0 < xx < x1 and yy > w.y_sciana:
                pkt.append((xx, yy, z))
    wynik.append(oznacz(g.otoczka("sciana_pulpitu", pkt), "lakier_wnetrza", "wn"))

    # otwór schowka: ciemne pole na ścianie (bez wycinania)
    xs = p.m("schowek_od_osi_mm")
    sz, wy = p.m("schowek_szerokosc_mm"), p.m("schowek_wysokosc_mm")
    zs = (w.z_czola + w.z_sciana_dol) / 2
    wynik.append(oznacz(g.prostopadloscian("schowek", (xs - sz / 2, w.y_sciana - 0.003, zs - wy / 2),
                                           (xs + sz / 2, w.y_sciana + 0.01, zs + wy / 2)), "plastik_czarny", "wn"))
    # szczeliny nawiewu szyby na nakładce (dwie, symetrycznie)
    dl, sz_n = p.m("nawiew_dlugosc_mm"), p.m("nawiew_szerokosc_mm")
    y_n = w.y_czola_wew(0.0, w.z_pulpit) - p.m("nawiew_od_szyby_mm")
    for sx in (-1, 1):
        xa, xb = sorted((sx * 0.12, sx * (0.12 + dl)))
        wynik.append(oznacz(g.prostopadloscian("nawiew", (xa, y_n - sz_n, w.z_pulpit - 0.004),
                                               (xb, y_n, w.z_pulpit + 0.004)), "plastik_czarny", "wn"))
    return wynik


def _obrys_tablicy(w, poszerzenie=0.0):
    """Obrys płyty tablicy w układzie (s, q) płyty: s w prawo od lewej krawędzi, q w górę od
    górnej krawędzi (ujemne w dół). Lewa część ze wskaźnikami wyższa, prawy dolny róg ścięty
    (spec.yaml: 'lewa część ze wskaźnikami wyższa, prawa z przełącznikami niższa')."""
    p = w.p
    W, H = w.tab_w, w.tab_h
    v_p = p.liczba("tablica_prawy_dol_v")
    u_s = p.liczba("tablica_sciecie_u")
    naroza = [(0.0, -H), (u_s * W, -H), (W, -v_p * H), (W, 0.0), (0.0, 0.0)]
    r = p.m("tablica_promien_narozy_mm")
    return kabina._wielokat_zaokraglony(naroza, -poszerzenie, [r + poszerzenie] * 5, kroki=4)


def _tablica(p, w):
    """Obudowa tablicy przyrządów z obrzeżem i wszystko, co na niej nieruchome."""
    wynik = []
    up = -w.tab_dol

    def pkt3(s, q, d=0.0):
        return w.tab_gora + w.ex * s + up * q + w.tab_n * d

    # obudowa: płyta i jej rzut do przodu (do ściany pulpitu)
    obrys = _obrys_tablicy(w)
    y_tyl_ob = w.y_sciana + 0.03
    punkty = []
    for s, q in obrys:
        a = pkt3(s, q)
        punkty += [tuple(a), (a.x, max(y_tyl_ob, a.y + 0.02), a.z)]
    wynik.append(oznacz(g.otoczka("tablica", punkty), "tablica", "wn"))
    # obrzeże (ramka) dookoła płyty
    szer = p.m("tablica_obrzeze_mm")
    wew = _obrys_tablicy(w, -0.002)
    zew = _obrys_tablicy(w, szer)
    przod, tyl = 0.007, -0.015
    wynik.append(oznacz(g.pierscien_bryla(
        "tablica_obrzeze",
        ([tuple(pkt3(s, q, przod)) for s, q in wew], [tuple(pkt3(s, q, tyl)) for s, q in wew]),
        ([tuple(pkt3(s, q, przod * 0.6)) for s, q in zew], [tuple(pkt3(s, q, tyl)) for s, q in zew]),
        gladki=True), "ramka_tablicy", "wn"))

    # wskaźniki: oprawa (czarna z jasnym wewnętrznym rantem) i tarcza z teksturą
    gl = p.m("tarcza_glebokosc_mm")
    szer_opr = p.m("oprawa_szerokosc_mm")
    wys_opr = p.m("oprawa_wysokosc_mm")
    for nazwa, ws in w.wskazniki.items():
        srodek = w.punkt_tablicy(ws["u"], ws["v"])
        baza = w.baza_tablicy(srodek)
        r = ws["r"]
        opr = _pierscien("oprawa_" + nazwa, r, r + szer_opr, -0.004, wys_opr, boki=40)
        wynik.append(oznacz(_w_ukladzie(opr, baza), "plastik_czarny", "wn"))
        rant = _pierscien("rant_" + nazwa, r - 0.002, r + 0.0015, gl - 0.001, gl + 0.004, boki=40)
        wynik.append(oznacz(_w_ukladzie(rant, baza), "chrom", "wn"))
        dno = _krazek("tarcza_" + nazwa, r)
        _w_ukladzie(dno, Matrix.Translation(tuple(srodek + w.tab_n * gl)) @ baza.to_3x3().to_4x4())
        mat = "tarcza_" + nazwa
        materialy.MATERIALY[mat] = ("guma", (0.5, 0.5, 0.5))
        opis = opis_tarczy(nazwa, ws["zakres"], ws["kat"])
        rozm = 512 if nazwa == "predkosciomierz" else 256
        materialy.WZORY[mat] = (lambda o=opis, n=rozm: wnetrze_tarcze.tarcza(o, n))
        wynik.append(oznacz(dno, mat, "wn"))

    # lampki kontrolne: chromowana podstawa i klosz (zgaszony); zapalone są w modelu animowanym
    for lampka in _lampki(p, w):
        baza = w.baza_tablicy(lampka["srodek"])
        r = lampka["r"]
        pod = _obrotowa_z("lampka_podstawa", [(-0.002, 0.0), (-0.002, r + 0.003), (0.003, r + 0.003), (0.003, 0.0)],
                          boki=16, gladki=False)
        wynik.append(oznacz(_w_ukladzie(pod, baza), "chrom", "wn"))
        L = lampka["L"]
        kl = _obrotowa_z("lampka_klosz", [(0.0, 0.0), (0.0, r), (L - 0.3 * r, r), (L, 0.6 * r), (L, 0.0)], boki=16)
        wynik.append(oznacz(_w_ukladzie(kl, baza), "klosz_" + lampka["kolor"], "wn"))

    # przyciski i gałki: okrągły przycisk przy górnym rzędzie lampek, dwie gałki w lewym górnym rogu
    for uu, vv, rr in [(p.liczba("przycisk_u"), p.liczba("kontrolki_gorne_v"), p.m("przycisk_promien_mm"))] + \
            [(x, p.liczba("galki_v"), p.m("galka_promien_mm")) for x in p.wartosc("galki_u")]:
        baza = w.baza_tablicy(w.punkt_tablicy(uu, vv))
        gk = _obrotowa_z("galka", [(-0.002, 0.0), (-0.002, rr), (0.012, rr), (0.016, 0.7 * rr), (0.016, 0.0)], boki=16)
        wynik.append(oznacz(_w_ukladzie(gk, baza), "plastik_czarny", "wn"))
        wynik.append(oznacz(_w_ukladzie(_obrotowa_z("galka_rant", [(-0.002, rr), (-0.002, rr + 0.003), (0.002, rr + 0.003),
                                                                  (0.002, rr)], boki=16, gladki=False), baza),
                            "chrom", "wn"))

    # przełączniki dźwigienkowe w rzędzie (na zdjęciu 1 rząd tylko wygląda na schodkowy - perspektywa)
    u0, u1 = p.wartosc("przelaczniki_u")
    n = int(p.liczba("przelaczniki_liczba"))
    vv = p.liczba("przelaczniki_v")
    for i in range(n):
        uu = u0 + (u1 - u0) * i / (n - 1)
        baza = w.baza_tablicy(w.punkt_tablicy(uu, vv))
        tulejka = _obrotowa_z("przel_tulejka", [(-0.002, 0.0), (-0.002, 0.009), (0.004, 0.009), (0.004, 0.006),
                                                (0.012, 0.006), (0.012, 0.0)], boki=12, gladki=False)
        wynik.append(oznacz(_w_ukladzie(tulejka, baza), "plastik_czarny", "wn"))
        # dźwigienka: płaska łopatka w lewo, lekko w dół (jak na zdjęciu)
        lop = g.prostopadloscian("przel_dzwignia", (-0.024, -0.0035, 0.010), (0.002, 0.0035, 0.015))
        _w_ukladzie(lop, baza @ Matrix.Rotation(math.radians(10.0), 4, "Z"))
        wynik.append(oznacz(lop, "ramka_tablicy", "wn"))
    # tabliczki opisowe: pod przełącznikami i między rzędami lampek
    for (ua, ub, va) in ((u0 - 0.03, u1 + 0.03, vv + 0.085),
                         (p.wartosc("kontrolki_gorne_u")[0], p.wartosc("kontrolki_dolne_u")[1],
                          (p.liczba("kontrolki_gorne_v") + p.liczba("kontrolki_dolne_v")) / 2)):
        s0, s1 = ua * w.tab_w, ub * w.tab_w
        q = -va * w.tab_h
        wynik.append(oznacz(_w_ukladzie(g.prostopadloscian("tabliczka", (s0, q - 0.009, 0.0), (s1, q + 0.009, 0.0025)),
                                        w.baza_tablicy(w.tab_gora)), "ramka_tablicy", "wn"))

    # stacyjka z kluczykiem
    baza = w.baza_tablicy(w.punkt_tablicy(p.liczba("stacyjka_u"), p.liczba("stacyjka_v")))
    wynik.append(oznacz(_w_ukladzie(_obrotowa_z("stacyjka", [(-0.002, 0.0), (-0.002, 0.016), (0.012, 0.016),
                                                             (0.016, 0.012), (0.016, 0.0)], boki=16), baza),
                        "chrom", "wn"))
    kl = g.prostopadloscian("kluczyk", (-0.004, -0.045, 0.014), (0.004, 0.004, 0.016))
    wynik.append(oznacz(_w_ukladzie(kl, baza), "chrom", "wn"))
    return wynik


def _lampki(p, w):
    """Lampki kontrolne: lista słowników (srodek, r, L, kolor, kość, atrybut)."""
    wynik = []
    r_l, r_d = p.m("lampka_promien_mm"), p.m("lampka_duza_promien_mm")
    L = p.m("lampka_wysokosc_mm")
    for rzad, opis in (("gorne", LAMPKI_GORNE), ("dolne", LAMPKI_DOLNE)):
        u0, u1 = p.wartosc("kontrolki_%s_u" % rzad)
        vv = p.liczba("kontrolki_%s_v" % rzad)
        for i, (kolor, kosc, atrybut) in enumerate(opis):
            uu = u0 + (u1 - u0) * i / (len(opis) - 1)
            r = r_d if kolor == "czerwona_duza" else r_l
            wynik.append(dict(srodek=w.punkt_tablicy(uu, vv), r=r, L=L, kolor=KOLORY_LAMPEK[kolor], kosc=kosc,
                              atrybut=atrybut))
    # pojedyncza czerwona przy prędkościomierzu (funkcja nieustalona: bez animacji)
    wynik.append(dict(srodek=w.punkt_tablicy(p.liczba("kontrolka_pojedyncza_u"), p.liczba("kontrolka_pojedyncza_v")),
                      r=r_l, L=L, kolor="czerwony", kosc=None, atrybut=None))
    return wynik


def _kolumna_i_pedaly(p, w):
    wynik = []
    baza = w.baza_kierownicy()   # x = oś kierownicy (ku kierowcy), y w prawo
    dl = p.m("kolumna_dlugosc_mm")
    rk = p.m("kolumna_srednica_mm") / 2
    kol = g.walec("kolumna", rk, dl, srodek=(-(dl / 2 + 0.06), 0.0, 0.0), os="x", boki=16)
    wynik.append(oznacz(_w_ukladzie(kol, baza), "plastik_czarny", "wn"))
    # obudowa przełączników pod piastą (okrągła, z otworem - zdjęcie 1)
    ro = p.m("obudowa_kolumny_promien_mm")
    ob = g.obrot("obudowa_kolumny", [(-0.115, 0.0), (-0.115, ro * 0.8), (-0.10, ro), (-0.07, ro), (-0.06, ro * 0.7),
                                     (-0.06, 0.0)], boki=24)
    wynik.append(oznacz(_w_ukladzie(ob, baza), "plastik_czarny", "wn"))

    # pedały: sprzęgło i hamulec (podnóżki na ramionach z podłogi), gaz (płaski, uchylny)
    y_p = w.y_czola_wew(w.oko.x, w.z_podl) - p.m("pedaly_od_sciany_mm")
    kat = math.radians(p.liczba("pedaly_pochylenie_deg"))
    for nazwa, dx in (("sprzeglo", p.m("pedal_sprzegla_x_mm")), ("hamulec", p.m("pedal_hamulca_x_mm"))):
        x = w.oko.x + dx
        z_s = w.z_podl + p.m("pedaly_wysokosc_mm")
        # płytka nachylona do kierowcy
        pl = g.prostopadloscian(nazwa, (-0.04, -0.012, -0.05), (0.04, 0.0, 0.05))
        _w_ukladzie(pl, Matrix.Translation((x, y_p, z_s)) @ Matrix.Rotation(-kat, 4, "X"))
        wynik.append(oznacz(pl, "guma_czarna", "wn"))
        wynik.append(oznacz(g.pret(nazwa + "_ramie", (x, y_p + 0.01, z_s - 0.03), (x, y_p + 0.09, w.z_podl - 0.01),
                                   0.009, boki=6), "rama", "wn"))
    xg = w.oko.x + p.m("pedal_gazu_x_mm")
    dl_g = p.m("pedal_gazu_dlugosc_mm")
    gaz = g.prostopadloscian("gaz", (-0.035, 0.0, 0.0), (0.035, dl_g, 0.012))
    _w_ukladzie(gaz, Matrix.Translation((xg, y_p - 0.12, w.z_podl + 0.01)) @ Matrix.Rotation(
        math.radians(p.liczba("pedal_gazu_pochylenie_deg")), 4, "X"))
    wynik.append(oznacz(gaz, "guma_czarna", "wn"))

    # dźwignia zmiany biegów: z osłony silnika, z czarną gałką
    pg = Vector(p.wartosc("dzwignia_biegow_podstawa_mm")) / 1000.0
    kg = Vector(p.wartosc("dzwignia_biegow_galka_mm")) / 1000.0
    pg = Vector((w.oko.x + pg.x, w.y_tyl_wew + pg.y, w.z_podl + pg.z))
    kg = Vector((w.oko.x + kg.x, w.y_tyl_wew + kg.y, w.z_podl + kg.z))
    wynik.append(oznacz(g.pret("dzwignia_biegow", tuple(pg), tuple(kg), 0.008, boki=8), "chrom", "wn"))
    wynik.append(oznacz(g.walec("mieszek", 0.04, 0.05, srodek=tuple(pg + Vector((0, 0, 0.02))), os="z", boki=12),
                        "guma_czarna", "wn"))
    galka = _obrotowa_z("galka_biegow", [(-0.022, 0.0), (-0.022, 0.009), (-0.01, 0.018), (0.008, 0.017), (0.016, 0.009),
                                         (0.018, 0.0)], boki=16)
    wynik.append(oznacz(_w_ukladzie(galka, Matrix.Translation(tuple(kg))), "plastik_czarny", "wn"))
    return wynik


def _siedzenia(p, w):
    """Fotel kierowcy, osłona silnika, szerokie siedzisko pasażera z oparciem."""
    wynik = []
    sz, gl = p.m("siedzisko_szerokosc_mm"), p.m("siedzisko_glebokosc_mm")
    z_s = w.z_podl + p.m("siedzisko_nad_podloga_mm")
    y_op = w.y_tyl + p.m("oparcie_przed_tylna_sciana_mm")
    g_op = p.m("oparcie_grubosc_mm")
    g_s = p.m("siedzisko_grubosc_mm")
    xs = w.oko.x
    r = p.m("obicie_promien_mm")
    kat_s = p.liczba("siedzisko_pochylenie_deg")
    kat_o = p.liczba("oparcie_pochylenie_deg")
    y_s0 = y_op + g_op
    wynik.append(oznacz(_poduszka("siedzisko", xs - sz / 2, xs + sz / 2, y_s0, y_s0 + gl, z_s - g_s, z_s, r,
                                  kat_s, y_s0, z_s - g_s), "skaj", "wn"))
    wynik.append(oznacz(_poduszka("oparcie", xs - sz / 2, xs + sz / 2, y_op, y_op + g_op, z_s - 0.03,
                                  z_s + p.m("oparcie_wysokosc_mm"), r, -kat_o, y_op + g_op, z_s), "skaj", "wn"))
    wynik.append(oznacz(g.prostopadloscian("podstawa_fotela", (xs - sz / 2 + 0.04, y_s0 + 0.04, w.z_podl),
                                           (xs + sz / 2 - 0.04, y_s0 + gl - 0.06, z_s - g_s)), "lakier_wnetrza", "wn"))

    # osłona silnika (od ściany tylnej do pulpitu), obita skajem, zaokrąglone górne krawędzie
    xa, xb = w.x_oslony
    ro = p.m("oslona_silnika_promien_mm")
    prof = g.prostokat_zaokraglony(xa, xb, w.z_podl - 0.01, w.z_oslony, ro, kroki=4)
    oslona = g.profil("oslona_silnika", prof, "y", w.y_tyl_wew, w.y_sciana + 0.02)
    wynik.append(oznacz(oslona, "skaj", "wn"))

    # siedzisko pasażera: od osłony do prawych drzwi, na podstawie; oparcie na całą szerokość
    gl_p = p.m("siedzisko_pasazera_glebokosc_mm")
    g_opp = p.m("oparcie_pasazera_grubosc_mm")
    z_p = w.z_podl + p.m("siedzisko_pasazera_nad_podloga_mm")
    xa_p, xb_p = xa + 0.02, w.x_wew - 0.025
    y0 = w.y_tyl_wew + g_opp + 0.03
    wynik.append(oznacz(_poduszka("siedzisko_pasazera", xa_p, xb_p, y0, y0 + gl_p, z_p - g_s, z_p, r, kat_s, y0,
                                  z_p - g_s), "skaj", "wn"))
    wynik.append(oznacz(g.prostopadloscian("podstawa_pasazera", (xb + 0.01, y0 + 0.02, w.z_podl),
                                           (xb_p - 0.02, y0 + gl_p - 0.05, z_p - g_s)), "lakier_wnetrza", "wn"))
    wynik.append(oznacz(_poduszka("oparcie_pasazera", xa_p, xb_p, w.y_tyl_wew + 0.03, w.y_tyl_wew + 0.03 + g_opp,
                                  z_p - 0.03, z_p + p.m("oparcie_pasazera_wysokosc_mm"), r, -kat_o,
                                  w.y_tyl_wew + 0.03 + g_opp, z_p), "skaj", "wn"))

    # dźwignia hamulca ręcznego: część nieruchoma (wspornik przy osłonie silnika)
    pr = _punkt_recznego(p, w)
    wynik.append(oznacz(g.prostopadloscian("wspornik_recznego", (pr.x - 0.015, pr.y - 0.06, w.z_podl),
                                           (pr.x + 0.015, pr.y + 0.06, pr.z + 0.02)), "rama", "wn"))
    return wynik


def _punkt_recznego(p, w):
    v = Vector(p.wartosc("hamulec_reczny_os_mm")) / 1000.0
    return Vector((w.oko.x + v.x, w.y_tyl_wew + v.y, w.z_podl + v.z))


def _sciany(p, w):
    """Boczki drzwi i okleina ścian, podsufitka, osłony przeciwsłoneczne, uchwyt."""
    wynik = []
    k = w.k
    g_ok = p.m("okleina_grubosc_mm")
    z_ok0 = w.z_podl + p.m("okleina_dol_nad_podloga_mm")
    z_okna = p.m("dolna_krawedz_szyby_bocznej")
    z_ok1 = z_okna - p.m("okleina_pod_oknem_mm")
    y_d0, y_d1 = k.y_drzwi_tyl, k.y_drzwi_przod
    m = p.m("okleina_margines_mm")
    for strona, sx in (("l", -1), ("r", 1)):
        xa, xb = sorted((sx * (w.x_wew - g_ok), sx * w.x_wew))
        przed = len(wynik)
        # boczek drzwi
        wynik.append(oznacz(g.prostopadloscian("boczek_" + strona, (xa, y_d0 + m, z_ok0), (xb, y_d1 - m, z_ok1)),
                            "drewno_boczka", "wn"))
        # okleina ściany bocznej za drzwiami
        wynik.append(oznacz(g.prostopadloscian("okleina_bok_" + strona, (xa, w.y_tyl_wew, z_ok0),
                                               (xb, y_d0 - m, z_ok1)), "drewno_boczka", "wn"))
        # podłokietnik / uchwyt do zamykania pod oknem
        dl = p.m("podlokietnik_dlugosc_mm")
        xp_a, xp_b = sorted((sx * (w.x_wew - g_ok - p.m("podlokietnik_wysuniecie_mm")), sx * (w.x_wew - g_ok)))
        yc = (y_d0 + y_d1) / 2 + p.m("podlokietnik_przesuniecie_mm")
        wynik.append(oznacz(_poduszka("podlokietnik_" + strona, xp_a, xp_b, yc - dl / 2, yc + dl / 2,
                                      z_ok1 - 0.045, z_ok1 - 0.005, 0.012), "plastik_czarny", "wn"))
        # korbka szyby: oś, ramię i gałka
        yk = y_d1 - p.m("korbka_od_przodu_drzwi_mm")
        zk = z_ok0 + p.m("korbka_nad_okleina_mm")
        x_os = sx * (w.x_wew - g_ok)
        x_ram = sx * (w.x_wew - g_ok - 0.035)
        wynik.append(oznacz(g.pret("korbka_os", (x_os, yk, zk), (x_ram, yk, zk), 0.007, boki=8), "chrom", "wn"))
        ramie = p.m("korbka_ramie_mm")
        wynik.append(oznacz(g.pret("korbka_ramie", (x_ram, yk, zk), (x_ram, yk - 0.3 * ramie, zk - ramie), 0.006, boki=6),
                            "chrom", "wn"))
        wynik.append(oznacz(g.pret("korbka_galka", (x_ram, yk - 0.3 * ramie, zk - ramie),
                                   (x_ram - sx * 0.035, yk - 0.3 * ramie, zk - ramie), 0.011, boki=8),
                            "plastik_czarny", "wn"))
        # klamka wewnętrzna: dźwignia przy przedniej krawędzi drzwi
        yh = y_d1 - p.m("klamka_od_przodu_drzwi_mm")
        zh = z_ok1 - 0.08
        x_k = sx * (w.x_wew - g_ok - 0.02)
        wynik.append(oznacz(g.pret("klamka_wew", (x_k, yh, zh), (x_k, yh - 0.11, zh - 0.015), 0.007, boki=6),
                            "chrom", "wn"))
        wynik.append(oznacz(g.pret("klamka_wspornik", (sx * (w.x_wew - g_ok), yh, zh), (x_k, yh, zh), 0.009, boki=6),
                            "chrom", "wn"))
        for o in wynik[przed:]:
            if not o.name.startswith("okleina"):
                o["star_drzwi"] = strona     # część drzwi (porównanie ze zdjęciem 2: drzwi otwarte)

    # okleina dolnej części ściany tylnej
    wynik.append(oznacz(g.prostopadloscian("okleina_tyl", (-(w.x_wew - 0.002), w.y_tyl_wew, z_ok0),
                                           (w.x_wew - 0.002, w.y_tyl_wew + g_ok, p.m("tylna_szyba_dolna_krawedz_mm")
                                            - p.m("okleina_pod_oknem_mm"))), "drewno_boczka", "wn"))

    # podsufitka: płyta pod dachem w obrysie kabiny
    z_p = k.z_kraw - w.t - p.m("podsufitka_pod_dachem_mm")
    g_p = p.m("podsufitka_grubosc_mm")
    punkty = []
    for z in (z_p, z_p - g_p):
        punkty += [(x, y, z) for x, y in k.rzut(z, wciecie=w.t + 0.01)]
    wynik.append(oznacz(g.otoczka("podsufitka", punkty), "podsufitka", "wn"))

    # osłony przeciwsłoneczne (złożone pod dachem nad szybą), kierowcy i pasażera
    sz, gl, gr = p.m("oslona_slon_szerokosc_mm"), p.m("oslona_slon_glebokosc_mm"), p.m("oslona_slon_grubosc_mm")
    kat = math.radians(p.liczba("oslona_slon_pochylenie_deg"))
    y_z = k.y_przodu(z_p) - w.t - p.m("oslona_slon_od_szyby_mm")
    for nazwa, xc in (("oslona_slon_l", w.oko.x), ("oslona_slon_p", -w.oko.x)):
        os_ = _poduszka(nazwa, xc - sz / 2, xc + sz / 2, y_z - gl, y_z, z_p - g_p - gr, z_p - g_p, 0.008)
        _w_ukladzie(os_, Matrix.Translation((0.0, y_z, z_p - g_p)) @ Matrix.Rotation(kat, 4, "X")
                    @ Matrix.Translation((0.0, -y_z, -(z_p - g_p))))
        wynik.append(oznacz(os_, "podsufitka", "wn"))
        wynik.append(oznacz(g.walec(nazwa + "_zawias", 0.007, sz * 0.8, srodek=(xc, y_z, z_p - g_p - 0.008), os="x",
                                    boki=8), "chrom", "wn"))

    # uchwyt na słupku przy drzwiach kierowcy (zdjęcie 2: rura wzdłuż słupka)
    a = Vector(p.wartosc("uchwyt_dol_mm")) / 1000.0
    b = Vector(p.wartosc("uchwyt_gora_mm")) / 1000.0
    a = Vector((-(w.x_wew - a.x), w.y_czola_wew(-(w.x_wew - a.x), w.z_podl + a.z) - a.y, w.z_podl + a.z))
    b = Vector((-(w.x_wew - b.x), w.y_czola_wew(-(w.x_wew - b.x), w.z_podl + b.z) - b.y, w.z_podl + b.z))
    wynik.append(oznacz(g.pret("uchwyt", tuple(a), tuple(b), 0.012, boki=10), "lakier_wnetrza", "wn"))
    for pkt in (a, b):
        wynik.append(oznacz(g.pret("uchwyt_wspornik", tuple(pkt), tuple(pkt + Vector((0.0, 0.04, 0.0))), 0.01, boki=8),
                            "lakier_wnetrza", "wn"))
    return wynik


def zbuduj_statyczne(p, u):
    """Bryły modelu wnętrza (bez części ruchomych), w układzie ciężarówki."""
    w = Geometria(p, u)
    return (_powloka(p, u, w) + _pulpit(p, w) + _tablica(p, w) + _kolumna_i_pedaly(p, w) + _siedzenia(p, w)
            + _sciany(p, w))


# ======================================================================= ruchome
class Kosc:
    """Część ruchoma: obiekty, oś kości (głowa -> ogon) i animacja.

    animacja: (nazwa pliku .pma, atrybut definicji, min, max, rodzaj, ruch)
      rodzaj "obrot": ruch = kąt w stopniach dla wartości max (od 0 dla min), wokół osi kości,
                      dodatni = przeciwnie do ruchu wskazówek zegara patrząc od ogona,
      rodzaj "obrot_srodek": jak wyżej, ale 0,5 = położenie spoczynkowe (dźwignia kierunkowskazów),
      rodzaj "przesuw": ruch = przesunięcie w metrach wzdłuż osi kości dla wartości 1 (lampka)."""

    def __init__(self, obiekty, glowa, ogon, animacja=None):
        self.obiekty, self.glowa, self.ogon, self.animacja = obiekty, tuple(glowa), tuple(ogon), animacja


def _kierownica(p, w):
    """Wieniec, dwa żebrowane ramiona, duża okrągła piasta (spec.yaml: wnetrze.kierownica)."""
    R, gr = w.kier_r, p.m("kierownica_grubosc_wienca_mm") / 2
    profil = [(gr * math.cos(math.radians(k * 45)), R + gr * math.sin(math.radians(k * 45))) for k in range(8)]
    czesci = [g.obrot("wieniec", profil, boki=48)]
    # ramiona: lekko opuszczone ku piaście (kierownica "miskowa"), z poprzecznymi żebrami
    zag = p.m("kierownica_zaglebienie_mm")
    szer = p.m("ramie_kierownicy_szerokosc_mm")
    r_p = p.m("piasta_promien_mm")
    for sy in (-1, 1):
        a = Vector((0.0, sy * (R - gr * 0.5), 0.0))
        b = Vector((-zag, sy * r_p * 0.8, 0.0))
        os_ = (b - a).normalized()
        n = Vector((0.0, 0.0, 1.0))                     # w płaszczyźnie wieńca, prostopadle do ramienia
        e1 = Vector((1.0, 0.0, 0.0))
        e1 = (e1 - os_ * e1.dot(os_)).normalized()      # ku kierowcy (oś kierownicy)
        pkt = []
        for t, s in ((0.0, 0.55), (1.0, 1.0)):
            c = a + (b - a) * t
            for dx in (-1, 1):
                for dz in (-1, 1):
                    pkt.append(tuple(c + e1 * (dx * 0.008) + n * (dz * szer / 2 * s)))
        czesci.append(g.otoczka("ramie", pkt))
        for i in range(1, 6):
            c = a + (b - a) * (i / 6.2)
            zeb = g.otoczka("zebro", [tuple(c + e1 * (dx * 0.004 + 0.008) + n * (dz * szer * 0.42) + os_ * (dl * 0.005))
                                      for dx in (-1, 1) for dz in (-1, 1) for dl in (-1, 1)])
            czesci.append(zeb)
    # piasta: kopuła klaksonu na krótkiej tulei
    czesci.append(g.obrot("piasta", [(-zag - 0.05, 0.0), (-zag - 0.05, r_p * 0.6), (-zag, r_p), (-zag + 0.015, r_p),
                                     (-zag + 0.035, r_p * 0.75), (-zag + 0.045, r_p * 0.35), (-zag + 0.047, 0.0)],
                          boki=32))
    return [oznacz(_w_ukladzie(o, w.baza_kierownicy()), "kierownica", "wn") for o in czesci]


def zbuduj_ruchome(p, u):
    """Części ruchome: {kość: Kosc} w układzie ciężarówki. Oś kości to oś obrotu albo
    kierunek przesuwu. Każda część w położeniu spoczynkowym = stan dla wartości min
    (wskazówka na początku skali, lampka zgaszona, dźwignia kierunkowskazów w środku)."""
    w = Geometria(p, u)
    wynik = {}

    wynik["steering_w"] = Kosc(_kierownica(p, w), w.kier_c, w.kier_c + w.kier_os * 0.06)

    # wskazówki: w układzie tarczy (z ku kierowcy), obrócone do początku skali
    gl = p.m("tarcza_glebokosc_mm")
    for nazwa, (kosc, atrybut) in WSKAZNIKI.items():
        ws = w.wskazniki[nazwa]
        L = ws["r"] * p.liczba("wskazowka_dlugosc_wzgledna")
        sz = max(0.0035, ws["r"] * 0.07)
        wsk = g.otoczka("wskazowka_" + nazwa, [(-sz / 2, -0.25 * L, gl + 0.003), (sz / 2, -0.25 * L, gl + 0.003),
                                               (-sz / 2, -0.25 * L, gl + 0.0045), (sz / 2, -0.25 * L, gl + 0.0045),
                                               (-0.0008, L, gl + 0.003), (0.0008, L, gl + 0.003),
                                               (-0.0008, L, gl + 0.0045), (0.0008, L, gl + 0.0045)])
        piasta = _obrotowa_z("os_" + nazwa, [(gl, 0.0), (gl, 0.12 * ws["r"]), (gl + 0.007, 0.1 * ws["r"]),
                                             (gl + 0.008, 0.0)], boki=12)
        srodek = w.punkt_tablicy(ws["u"], ws["v"])
        zero = Matrix.Rotation(math.radians(ws["kat"] / 2), 4, "Z")
        baza = w.baza_tablicy(srodek)
        _w_ukladzie(wsk, baza @ zero)
        _w_ukladzie(piasta, baza)
        mn, mx = ws["zakres"]
        wynik[kosc] = Kosc([oznacz(wsk, "wskazowka", "wn"), oznacz(piasta, "plastik_czarny", "wn")],
                           srodek, srodek + w.tab_n * 0.03,
                           (kosc, atrybut, mn, mx, "obrot", -ws["kat"]))

    # zapalone lampki: nakładka schowana w kloszu, animacja wysuwa ją przed klosz
    for lampka in _lampki(p, w):
        if not lampka["kosc"]:
            continue
        r, L = lampka["r"], lampka["L"]
        wysuw = p.m("lampka_wysuw_mm")
        nak = _obrotowa_z("swiatlo", [(L + 0.0005 - wysuw, 0.0), (L + 0.0005 - wysuw, 0.85 * r),
                                      (L + 0.0022 - wysuw, 0.75 * r), (L + 0.0025 - wysuw, 0.0)], boki=16)
        _w_ukladzie(nak, w.baza_tablicy(lampka["srodek"]))
        wynik[lampka["kosc"]] = Kosc([oznacz(nak, SWIATLA[lampka["kolor"]], "wn")], lampka["srodek"],
                                     lampka["srodek"] + w.tab_n * 0.02,
                                     (lampka["kosc"], lampka["atrybut"], 0, 1, "przesuw", wysuw))

    # dźwignia kierunkowskazów: z lewej strony obudowy kolumny, ruch góra-dół
    baza = w.baza_kierownicy()
    dl = p.m("dzwignia_kierunkowskazow_mm")
    piv = baza @ Vector((-0.09, -p.m("obudowa_kolumny_promien_mm"), 0.0))
    koniec = piv + Vector((-dl, 0.02, -0.02))
    czesci = [g.pret("migacz", tuple(piv), tuple(koniec), 0.006, boki=8),
              _w_ukladzie(_obrotowa_z("migacz_galka", [(0.0, 0.0), (0.0, 0.011), (0.03, 0.011), (0.035, 0.0)], boki=12),
                          _baza(Vector((0, 1, 0)), Vector((0, 0, 1)), (koniec - piv).normalized(), koniec))]
    kier = (koniec - piv).normalized()
    os_m = kier.cross(Vector((0.0, 0.0, 1.0))).normalized()   # oś pozioma prostopadła do dźwigni
    kat_m = p.liczba("dzwignia_kierunkowskazow_kat_deg")
    wynik["migacz"] = Kosc([oznacz(o, "plastik_czarny", "wn") for o in czesci], piv, piv + os_m * 0.03,
                           ("migacz", "blinker_anim", 0, 1, "obrot_srodek", 2 * kat_m))

    # hamulec ręczny: dźwignia obracana wokół osi poprzecznej (zaciągnięty = do tyłu)
    pr = _punkt_recznego(p, w)
    dl_r = p.m("hamulec_reczny_dlugosc_mm")
    kat0 = math.radians(p.liczba("hamulec_reczny_pochylenie_deg"))
    koniec = pr + Vector((0.0, math.sin(kat0) * dl_r, math.cos(kat0) * dl_r))
    czesci = [g.pret("reczny", tuple(pr), tuple(koniec), 0.011, boki=8),
              g.pret("reczny_uchwyt", tuple(pr + (koniec - pr) * 0.7), tuple(koniec + (koniec - pr) * 0.05), 0.017,
                     boki=10)]
    wynik["reczny"] = Kosc([oznacz(czesci[0], "rama", "wn"), oznacz(czesci[1], "plastik_czarny", "wn")], pr,
                           pr + Vector((0.03, 0.0, 0.0)),
                           ("reczny", "parking_stick_anim", 0, 1, "obrot", p.liczba("hamulec_reczny_ruch_deg")))
    return wynik
