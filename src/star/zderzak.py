"""Zderzak przedni z reflektorami, tablicą i hakami (GRE-193, szczegóły GRE-194).

Ze zdjęć nr 6 (zielony Star na postumencie), pomarańczowego Stara (kabina 642, ten
sam zderzak) i szarej wywrotki z kabiną 678:
  - belka o płaskim czole (szerokość płaskiej części w spec.yaml), czarna, z wąską
    fazą u góry; końce skośne do szerokości kabiny, na zdjęciu nr 6 wyraźnie osobne
    klocki (inny odcień, szczelina),
  - dwie pary okrągłych reflektorów w gniazdach z chromowaną obręczą,
  - tablica rejestracyjna przesunięta od środka w stronę prawej strony pojazdu,
    w płytkim wgłębieniu, nad nią prostokątny otwór (uchwyt do holowania),
  - nad zderzakiem dwa haki holownicze na końcach podłużnic ramy (zdjęcie nr 6).
Mocowanie zderzaka do ramy (wsporniki) jest od spodu, niewidoczne: zgadywane.

Obiekt "zderzak" (sama belka) mierzy pomiar.py: przód, dół i góra zderzaka.
"""
from mathutils import Matrix

import geometria as g
from uklad import oznacz


def zbuduj(p, u, rama_wym):
    wynik = []
    y_przod = u.y_od_osi_przedniej("przod_zderzaka")
    y_tyl = rama_wym["y_przod"]
    z0, z1 = sorted(p.m_lista("wysokosci_h.zderzak"))
    pz = p.m("szerokosc_plaskiej_czesci_zderzaka_mm") / 2
    pk = p.m("szerokosc_kabiny") / 2
    gl = y_przod - y_tyl
    faza = p.m("zderzak_faza_mm")
    szcz = p.m("zderzak_szczelina_konca_mm")

    # belka: płaskie czoło, faza przedniej krawędzi górnej, tył prosty
    x_b = pz - szcz
    naroza = []
    for sx in (-1, 1):
        naroza += [(sx * x_b, y_przod, z0), (sx * x_b, y_przod, z1 - faza), (sx * x_b, y_przod - faza, z1),
                   (sx * x_b, y_tyl, z1), (sx * x_b, y_tyl, z0)]
    belka = g.otoczka("zderzak", naroza)

    # końce: klocki skośne od płaskiej części do szerokości kabiny
    konce = []
    for sx in (-1, 1):
        pkt = []
        for z in (z0, z1 - faza):
            pkt += [(sx * pz, y_przod, z), (sx * pk, y_przod - gl / 2, z), (sx * pk, y_tyl, z), (sx * pz, y_tyl, z)]
        pkt += [(sx * pz, y_przod - faza, z1), (sx * pk, y_przod - gl / 2 - faza, z1), (sx * pk, y_tyl, z1), (sx * pz, y_tyl, z1)]
        konce.append(g.otoczka("zderzak_koniec", pkt))
    wynik.append(oznacz(g.polacz("zderzak_konce", konce), "rama", "chs"))

    # reflektory: dwie pary okrągłych lamp w gniazdach, chromowana obręcz, wypukły klosz
    el = "przod_kabiny_678.elementy.reflektory."
    r_l = p.m(el + "srednica") / 2
    x_pary, odst, h_osi = p.m(el + "x_srodka_pary"), p.m(el + "odstep_osi_w_parze"), p.m(el + "h_osi")
    wneka, obr = p.m("reflektor_wneka_mm"), p.m("reflektor_obrecz_mm")
    srodki = [(sx * (x_pary + dx * odst / 2), h_osi) for sx in (-1, 1) for dx in (-1, 1)]
    ciecia, lampy, obrecze = [], [], []
    do_y = Matrix.Rotation(1.5707963267948966, 4, "Z")    # oś X brył obrotowych -> oś Y
    for i, (x, z) in enumerate(srodki):
        ciecia.append(g.walec("ciecie_reflektor", r_l + obr * 0.5, 2 * wneka, srodek=(x, y_przod, z), os="y", boki=32))
        klosz = g.obrot("klosz_%d" % i, [(0.0, 0.0), (0.0, r_l), (0.006, r_l * 0.97), (0.012, r_l * 0.8), (0.016, r_l * 0.45),
                                         (0.018, 0.0)], boki=32)
        obrecz = g.obrot("obrecz_%d" % i, [(0.0, r_l - 0.004), (0.010, r_l - 0.004), (0.012, r_l + obr * 0.5),
                                            (0.0, r_l + obr * 0.5)], boki=32)
        for o, lista in ((klosz, lampy), (obrecz, obrecze)):
            o.data.transform(Matrix.Translation((x, y_przod - wneka + 0.004, z)) @ do_y)
            lista.append(o)

    # tablica w płytkim wgłębieniu i otwór nad nią
    tw, th = p.m_lista("tablica_przednia_wymiary_mm")
    tx = p.m("tablica_przednia_x_mm")
    tz0 = p.m("tablica_przednia_dol_mm")
    wg = p.m("tablica_wglebienie_mm")
    ciecia.append(g.prostopadloscian("ciecie_tablica", (tx - tw / 2 - 0.01, y_przod - wg, tz0 - 0.01),
                                     (tx + tw / 2 + 0.01, y_przod + 0.05, tz0 + th + 0.01)))
    ow, oh = p.m_lista("zderzak_otwor_wymiary_mm")
    ox, oz = p.m("zderzak_otwor_x_mm"), p.m("zderzak_otwor_srodek_mm")
    ciecia.append(g.prostopadloscian("ciecie_otwor", (ox - ow / 2, y_przod - 0.06, oz - oh / 2), (ox + ow / 2, y_przod + 0.05, oz + oh / 2)))
    g.odejmij(belka, ciecia)
    wynik.append(oznacz(belka, "rama", "chs"))
    wynik.append(oznacz(g.polacz("reflektory", lampy, gladki=True), "lampa", "chs"))
    wynik.append(oznacz(g.polacz("reflektory_obrecze", obrecze), "chrom", "chs"))
    tablica = g.prostopadloscian("tablica_przednia", (tx - tw / 2, y_przod - wg - 0.002, tz0), (tx + tw / 2, y_przod - wg + 0.004, tz0 + th))
    wynik.append(oznacz(tablica, "tablica_rej", "chs"))

    # wsporniki zderzaka na końcach podłużnic (od spodu) i haki holownicze nad zderzakiem
    x_r = rama_wym["x_zew"] - rama_wym["f"] / 2
    wsp, haki = [], []
    for sx in (-1, 1):
        wsp.append(g.prostopadloscian("wspornik_zderzaka", (sx * x_r - 0.05, y_tyl - 0.25, z0 + 0.02),
                                      (sx * x_r + 0.05, y_tyl + 0.01, rama_wym["z_dol"] + 0.02)))
    hx = p.m("hak_holowniczy_x_mm")
    hz = p.m("hak_holowniczy_z_mm")
    r_h = p.m("hak_holowniczy_grubosc_mm") / 2
    y_sc = u.y_od_osi_przedniej("przednia_sciana_kabiny")
    for sx in (-1, 1):
        x = sx * hx
        sciezka = [(x, y_sc - 0.04, hz), (x, y_sc + 0.05, hz), (x, y_sc + 0.085, hz + 0.02),
                   (x, y_sc + 0.095, hz + 0.05), (x, y_sc + 0.08, hz + 0.075), (x, y_sc + 0.055, hz + 0.08)]
        kolo = [(r_h * c, r_h * s) for c, s in ((1, 0), (0.5, 0.87), (-0.5, 0.87), (-1, 0), (-0.5, -0.87), (0.5, -0.87))]
        haki.append(g.przeciagnij("hak", sciezka, kolo, gora=(1.0, 0.0, 0.0), gladki=True))
        haki.append(g.prostopadloscian("hak_plyta", (x - 0.05, y_sc - 0.01, hz - 0.05), (x + 0.05, y_sc + 0.004, hz + 0.05)))
    wynik.append(oznacz(g.polacz("zderzak_wsporniki", wsp), "rama", "chs"))
    wynik.append(oznacz(g.polacz("haki_holownicze", haki), "rama", "chs"))
    return wynik
