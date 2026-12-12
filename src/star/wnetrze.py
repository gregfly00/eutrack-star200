"""Proste wnętrze kabiny 678 (paczka testowa 1b): bryły blokowe w układzie modelu.

Część statyczna (model wnętrza):
  - powłoka kabiny z otworami okien, drzwi i podłoga (kopie brył z kabina.py
    w materiale wnętrza; od środka widać ich wewnętrzne ściany),
  - pulpit na całą szerokość pod szybą czołową,
  - tablica przyrządów w obudowie przed kierowcą (wymiary ze spec.yaml) z tarczą
    prędkościomierza w miejscu ze spisu wnętrza (u, v, średnica),
  - kolumna kierownicy, fotel kierowcy (siedzisko na podstawie i oparcie).
Część ruchoma (model animowany, szkielet):
  - kierownica (wieniec, dwa ramiona, piasta) na kości "steering_w"
    (nazwa kości według dokumentacji SCS, Truck Interior Animations and IDs),
  - wskazówka prędkościomierza na kości "predkosc".

Początek układu modelu wnętrza = oko kierowcy (lokator "interior" w modelu
kabiny; tak jest w przykładzie SCS: wnętrze jest rysowane w punkcie tego
lokatora). Funkcje zwracają bryły w układzie ciężarówki; eksport przesuwa je
o -oko(p, u).

Wszystkie wymiary z parametrów (spec.yaml, parametry_robocze.yaml: wnetrze_kabiny).
Moduł nie zależy od dodatku SCS.
"""
import math

from mathutils import Matrix, Vector

import geometria as g
import kabina
from uklad import oznacz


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
    m = Matrix((
        (os_x[0], os_y[0], os_z[0], srodek[0]),
        (os_x[1], os_y[1], os_z[1], srodek[1]),
        (os_x[2], os_y[2], os_z[2], srodek[2]),
        (0.0, 0.0, 0.0, 1.0)))
    return m


class Geometria:
    """Położenia elementów wnętrza (wspólne dla brył, szkieletu i podglądu)."""

    def __init__(self, p, u):
        self.p, self.u = p, u
        self.oko = Vector(oko(p, u))
        self.t = p.m("grubosc_scian_bryly_mm")
        self.b = p.m("szerokosc_kabiny") / 2
        self.z_podl = p.m("podloga_kabiny_mm")
        self.y_tyl = u.y_od_osi_przedniej("tylna_sciana_kabiny")
        self.y_przod = u.y_od_osi_przedniej("przednia_sciana_kabiny")
        z_szyby = sorted(p.m_lista("wysokosci_h.szyba_czolowa"))[0]
        self.z_pulpit = z_szyby - p.m("pulpit_ponizej_szyby_mm")
        self.y_pulpit = self.y_przod - self.t - p.m("pulpit_glebokosc_mm")  # tylna ściana pulpitu

        # tablica przyrządów: górna krawędź przy pulpicie, dół wysunięty ku kierowcy
        a = math.radians(p.liczba("pochylenie_tablicy_deg"))
        self.tab_w = p.m("tablica_szerokosc_mm")
        self.tab_h = p.m("tablica_wysokosc_mm")
        self.tab_x0 = self.oko.x - self.tab_w / 2
        self.tab_gora = Vector((0.0, self.y_pulpit, self.z_pulpit - 0.01))
        self.tab_dol = Vector((0.0, -math.sin(a), -math.cos(a)))     # wzdłuż płyty w dół
        self.tab_n = Vector((0.0, -math.cos(a), math.sin(a)))        # normalna ku kierowcy

        # prędkościomierz
        uu, vv = p.liczba("predkosciomierz_u"), p.liczba("predkosciomierz_v")
        self.tarcza_r = p.m("predkosciomierz_srednica_mm") / 2
        self.tarcza_c = (Vector((self.tab_x0 + uu * self.tab_w, 0.0, 0.0)) + self.tab_gora
                         + self.tab_dol * (vv * self.tab_h) + self.tab_n * 0.004)
        self.kat_skali = p.liczba("predkosciomierz_kat_skali_deg")

        # kierownica: płaszczyzna wieńca pochylona o beta od poziomu, przód wyżej
        beta = math.radians(p.liczba("kierownica_pochylenie_deg"))
        self.kier_c = self.oko + Vector((0.0, p.m("kierownica_przed_okiem_mm"), -p.m("kierownica_pod_okiem_mm")))
        self.kier_os = Vector((0.0, -math.sin(beta), math.cos(beta)))   # oś obrotu, ku kierowcy i w górę
        self.kier_r = p.m("kierownica_srednica_mm") / 2

    def baza_tablicy(self, srodek):
        """Układ płyty tablicy: x w prawo, y w górę płyty, z ku kierowcy."""
        return _baza(Vector((1.0, 0.0, 0.0)), -self.tab_dol, self.tab_n, srodek)

    def baza_kierownicy(self):
        """Układ kierownicy: x = oś obrotu, y w prawo, z w płaszczyźnie wieńca do przodu."""
        e1 = Vector((1.0, 0.0, 0.0))
        return _baza(self.kier_os, e1, self.kier_os.cross(e1), self.kier_c)


def zbuduj_statyczne(p, u):
    """Bryły modelu wnętrza (bez części ruchomych), w układzie ciężarówki."""
    w = Geometria(p, u)
    wynik = []

    # powłoka, drzwi, podłoga i nadkola z modelu kabiny; szyby i detale zewnętrzne
    # (kabina_detale.py, uszczelka szyby) pomijamy
    for o in kabina.zbuduj(p, u):
        if o["star_material"] == "szyba" or o.get("star_detal"):
            g.usun(o)
            continue
        o.name = "wn_" + o.name
        wynik.append(oznacz(o, "wnetrze", "wn"))

    # pulpit
    x_wew = w.b - w.t
    pulpit = g.prostopadloscian("pulpit", (-x_wew, w.y_pulpit, w.z_podl), (x_wew, w.y_przod - w.t, w.z_pulpit))
    wynik.append(oznacz(pulpit, "pulpit", "wn"))

    # obudowa tablicy przyrządów: klin między ścianą pulpitu a pochyloną płytą
    x0, x1 = w.tab_x0, w.tab_x0 + w.tab_w
    dol = w.tab_gora + w.tab_dol * w.tab_h
    punkty = []
    for x in (x0, x1):
        punkty += [(x, w.tab_gora.y, w.tab_gora.z), (x, dol.y, dol.z), (x, w.y_pulpit, dol.z)]
    wynik.append(oznacz(g.otoczka("tablica", punkty), "tablica", "wn"))

    # tarcza prędkościomierza (cienki walec na płycie)
    tarcza = g.walec("tarcza", w.tarcza_r, 0.006, os="z")
    wynik.append(oznacz(_w_ukladzie(tarcza, w.baza_tablicy(w.tarcza_c)), "tarcza", "wn"))

    # kolumna kierownicy: od piasty w dół wzdłuż osi
    dl = p.m("kolumna_dlugosc_mm")
    kolumna = g.walec("kolumna", p.m("kolumna_srednica_mm") / 2, dl, srodek=(-(dl / 2 + 0.04), 0.0, 0.0), os="x")
    wynik.append(oznacz(_w_ukladzie(kolumna, w.baza_kierownicy()), "kierownica", "wn"))

    # fotel kierowcy
    sz, gl = p.m("siedzisko_szerokosc_mm"), p.m("siedzisko_glebokosc_mm")
    z_s = w.z_podl + p.m("siedzisko_nad_podloga_mm")
    y_op = w.y_tyl + p.m("oparcie_przed_tylna_sciana_mm")
    g_op = p.m("oparcie_grubosc_mm")
    xs = w.oko.x
    wynik.append(oznacz(g.prostopadloscian("siedzisko", (xs - sz / 2, y_op + g_op, z_s - p.m("siedzisko_grubosc_mm")),
                                           (xs + sz / 2, y_op + g_op + gl, z_s)), "obicie", "wn"))
    wynik.append(oznacz(g.prostopadloscian("podstawa_fotela", (xs - sz / 3, y_op + g_op + 0.05, w.z_podl),
                                           (xs + sz / 3, y_op + g_op + gl - 0.05, z_s - p.m("siedzisko_grubosc_mm"))),
                        "pulpit", "wn"))
    wynik.append(oznacz(g.prostopadloscian("oparcie", (xs - sz / 2, y_op, z_s), (xs + sz / 2, y_op + g_op,
                                                                                    z_s + p.m("oparcie_wysokosc_mm"))),
                        "obicie", "wn"))
    return wynik


def zbuduj_ruchome(p, u):
    """Części ruchome: {kość: (obiekty, głowa, ogon)} w układzie ciężarówki.

    Oś kości (głowa -> ogon) to oś obrotu części. Wskazówka w położeniu
    spoczynkowym wskazuje 0 km/h (lewy dół tarczy)."""
    w = Geometria(p, u)

    # kierownica w układzie lokalnym: x = oś, pierścień w płaszczyźnie y-z
    R, gr = w.kier_r, p.m("kierownica_grubosc_wienca_mm") / 2
    profil = [(gr * math.cos(math.radians(k * 60)), R + gr * math.sin(math.radians(k * 60))) for k in range(6)]
    wieniec = g.obrot("wieniec", profil, boki=40)
    ramiona = g.prostopadloscian("ramiona", (-0.012, -R, -0.018), (0.012, R, 0.018))
    piasta = g.walec("piasta", 0.07, 0.05, os="x")
    kier = []
    for o in (wieniec, ramiona, piasta):
        kier.append(oznacz(_w_ukladzie(o, w.baza_kierownicy()), "kierownica", "wn"))

    # wskazówka: w lokalnym układzie tarczy (z ku kierowcy), obrócona do zera skali
    L = p.m("wskazowka_dlugosc_mm")
    wsk = g.prostopadloscian("wskazowka", (-0.003, -0.008, 0.004), (0.003, L, 0.008))
    zero = Matrix.Rotation(math.radians(zero_skali(w.kat_skali)), 4, "Z")
    _w_ukladzie(wsk, w.baza_tablicy(w.tarcza_c) @ zero)
    oznacz(wsk, "wskazowka", "wn")

    return {
        "steering_w": (kier, tuple(w.kier_c), tuple(w.kier_c + w.kier_os * 0.06)),
        "predkosc": ([wsk], tuple(w.tarcza_c), tuple(w.tarcza_c + w.tab_n * 0.03)),
    }


def zero_skali(kat_skali):
    """Kąt (stopnie, przeciwnie do ruchu wskazówek zegara od pionu) położenia 0 km/h:
    skala symetryczna względem pionu, rośnie zgodnie z ruchem wskazówek zegara."""
    return kat_skali / 2
