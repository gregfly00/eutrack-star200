"""Kabina 678 jako bryła blokowa (GRE-185).

Powłoka kabiny: otoczka wypukła narożników (ścięte przednie narożniki,
pochylona szyba przednia, zaokrąglona krawędź dachu jako ścięcie),
pogrubiona do środka i przecięta otworami: szyba przednia, drzwi z szybą,
szyba tylna, nadkola przednie. Drzwi są osobnymi płytami w otworach, ze
szczeliną dookoła. Nadkola i podłoga kabiny to proste bryły.

Bez detali etapu 3: osłony przodu, lamp, klamek, lusterek.

Wymiary boczne z `szacunki_ze_zdjecia`, szerokość, ścięcia naroży i szyba
czołowa z `przod_kabiny_678` w spec.yaml; pochylenie przodu, słupki, szyba
tylna i grubości z parametrów roboczych.
"""
import math

import geometria as g
from uklad import oznacz


def zbuduj(p, u):
    """Zwraca listę obiektów kabiny (część SCS "cab")."""
    t = p.m("grubosc_scian_bryly_mm")
    b = p.m("szerokosc_kabiny") / 2
    c = p.m("sciecie_naroza_poprzecznie")
    c_wzdl = p.m("sciecie_naroza_wzdluznie")
    r_dach = p.m("zaokraglenie_krawedzi_dachu_mm")
    alfa = math.radians(p.liczba("pochylenie_szyby_przedniej_deg"))

    y_tyl = u.y_od_osi_przedniej("tylna_sciana_kabiny")
    y_przod = u.y_od_osi_przedniej("przednia_sciana_kabiny")
    y_bok = y_przod - c_wzdl  # tu kończy się ścięcie naroża i zaczyna płaski bok
    # drzwi zaczynają się na płaskim boku (w danych obie wartości się pokrywają)
    y_drzwi_przod = min(u.y_od_osi_przedniej("przednia_krawedz_drzwi"), y_bok)
    y_drzwi_tyl = u.y_od_osi_przedniej("tylna_krawedz_drzwi")
    z_dol = p.m("prog_drzwi")
    z_dach = p.m("wysokosc_kabiny")
    z_szyby_dol, z_szyby_gora = sorted(p.m_lista("wysokosci_h.szyba_czolowa"))
    z_pas = z_szyby_dol  # od dolnej krawędzi szyby czołowej przód jest pochylony

    def y_przodu(z):
        return y_przod - max(0.0, z - z_pas) * math.tan(alfa)

    # --- powłoka: otoczka narożników ------------------------------------
    def pierscien(z, bb, yb, yf):
        # płaski bok od tyłu do końca ścięcia naroża, dalej ścięcie do czoła
        return [(sx * bb, yb, z) for sx in (-1, 1)] + \
               [(sx * bb, y_bok, z) for sx in (-1, 1)] + \
               [(sx * (bb - c), yf, z) for sx in (-1, 1)]

    punkty = (pierscien(z_dol, b, y_tyl, y_przodu(z_dol)) +
              pierscien(z_pas, b, y_tyl, y_przodu(z_pas)) +
              pierscien(z_dach - r_dach, b, y_tyl, y_przodu(z_dach - r_dach)) +
              pierscien(z_dach, b - r_dach, y_tyl + r_dach, y_przodu(z_dach) - r_dach))
    powloka = g.otoczka("kabina_powloka", punkty)
    g.powloka(powloka, t)

    # --- narzędzia otworów -------------------------------------------------
    r_kola = u.promien_kola
    r_nadkola = p.m("szczyt_nadkola_przedniego") - r_kola

    def nadkole():
        return g.walec("ciecie_nadkole", r_nadkola, 2 * b + 0.2, srodek=(0.0, u.y_os_p, r_kola), boki=48)

    x_szyby = b - c - p.m("szerokosc_slupka_a_mm")
    pol_slupka = p.m("szerokosc_slupka_srodkowego_mm") / 2
    zakresy_x = [(-x_szyby, x_szyby)] if pol_slupka <= 0 else [(-x_szyby, -pol_slupka), (pol_slupka, x_szyby)]

    def klin_przodu(nazwa, x0, x1, z0, z1, glebiej, plycej):
        """Bryła przylegająca do pochylonego czoła między z0 i z1 (od czoła w głąb o `glebiej`)."""
        pts = []
        for z in (z0, z1):
            yf = y_przodu(z)
            for x in (x0, x1):
                pts += [(x, yf - glebiej, z), (x, yf + plycej, z)]
        return g.otoczka(nazwa, pts)

    ciecia = [nadkole()]
    for i, (x0, x1) in enumerate(zakresy_x):
        ciecia.append(klin_przodu("ciecie_szyba_p%d" % i, x0, x1, z_szyby_dol, z_szyby_gora, 0.25, 0.10))

    z_drzwi_gora = p.m("gorna_krawedz_szyby_bocznej") + p.m("ramka_szyby_drzwi_mm")
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (b - 0.25), sx * (b + 0.10)))
        ciecia.append(g.prostopadloscian("ciecie_drzwi", (x0, y_drzwi_tyl, z_dol - 0.10), (x1, y_drzwi_przod, z_drzwi_gora)))

    tw = p.m("tylna_szyba_szerokosc_mm") / 2
    z_tw = p.m("tylna_szyba_dolna_krawedz_mm")
    h_tw = p.m("tylna_szyba_wysokosc_mm")
    ciecia.append(g.prostopadloscian("ciecie_szyba_t", (-tw, y_tyl - 0.10, z_tw), (tw, y_tyl + 0.25, z_tw + h_tw)))
    g.odejmij(powloka, ciecia)
    wynik = [oznacz(powloka, "lakier_kabiny", "cab")]

    # --- drzwi: płyty w otworach, z szybą --------------------------------
    szcz = p.m("szczelina_drzwi_mm")
    ramka = p.m("ramka_szyby_drzwi_mm")
    z_okno = (p.m("dolna_krawedz_szyby_bocznej"), p.m("gorna_krawedz_szyby_bocznej"))
    y_okno = (y_drzwi_tyl + ramka, y_drzwi_przod - ramka)
    for strona, sx in (("l", -1), ("r", 1)):
        x0, x1 = sorted((sx * (b - t), sx * b))
        drzwi = g.prostopadloscian("drzwi_" + strona, (x0, y_drzwi_tyl + szcz, z_dol), (x1, y_drzwi_przod - szcz, z_drzwi_gora - szcz))
        xo0, xo1 = sorted((sx * (b - 0.2), sx * (b + 0.1)))
        okno = g.prostopadloscian("ciecie_okno", (xo0, y_okno[0], z_okno[0]), (xo1, y_okno[1], z_okno[1]))
        g.odejmij(drzwi, [nadkole(), okno])
        wynik.append(oznacz(drzwi, "lakier_kabiny", "cab"))
        xs0, xs1 = sorted((sx * (b - 0.6 * t), sx * (b - 0.4 * t)))
        wynik.append(oznacz(g.prostopadloscian("szyba_drzwi_" + strona, (xs0, y_okno[0] - 0.01, z_okno[0] - 0.01),
                                                (xs1, y_okno[1] + 0.01, z_okno[1] + 0.01)), "szyba", "cab"))

    # --- szyby przednia i tylna --------------------------------------------
    for i, (x0, x1) in enumerate(zakresy_x):
        szyba = klin_przodu("szyba_przednia_%d" % i, x0 - 0.01, x1 + 0.01, z_szyby_dol - 0.01, z_szyby_gora + 0.01,
                            0.6 * t, -0.4 * t)
        wynik.append(oznacz(szyba, "szyba", "cab"))
    wynik.append(oznacz(g.prostopadloscian("szyba_tylna", (-tw - 0.01, y_tyl + 0.4 * t, z_tw - 0.01),
                                           (tw + 0.01, y_tyl + 0.6 * t, z_tw + h_tw + 0.01)), "szyba", "cab"))

    # --- podłoga kabiny ----------------------------------------------------
    z_podl = p.m("podloga_kabiny_mm")
    podloga = g.prostopadloscian("kabina_podloga", (-(b - t), y_tyl + t, z_podl - t), (b - t, y_przodu(z_podl) - t, z_podl))
    g.odejmij(podloga, [nadkole()])
    wynik.append(oznacz(podloga, "wnetrze", "cab"))

    # --- nadkola: łuk nad kołem i ścianka wewnętrzna ------------------------
    x_wew = p.m("rozstaw_kol_przod") / 2 - p.m("szerokosc_przekroju_opony_mm") / 2 - p.m("luz_nadkola_boczny_mm")
    srodek = (0.0, u.y_os_p, r_kola)
    for strona, sx in (("l", -1), ("r", 1)):
        luk = g.obrot("nadkole_luk_" + strona, [(x_wew, r_nadkola), (b - t, r_nadkola), (b - t, r_nadkola + t),
                                               (x_wew, r_nadkola + t)], srodek=srodek, boki=48, kat=180.0, gladki=False)
        sciana = g.obrot("nadkole_sciana_" + strona, [(x_wew - t, 0.0), (x_wew, 0.0), (x_wew, r_nadkola + t),
                                                     (x_wew - t, r_nadkola + t)], srodek=srodek, boki=48, kat=180.0,
                         gladki=False)
        for o in (luk, sciana):
            if sx < 0:
                o = g.lustro_x(o)
            wynik.append(oznacz(o, "rama", "cab"))
    return wynik
