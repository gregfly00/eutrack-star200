"""Koła 8,25-20 (GRE-186): pojedyncze z przodu, bliźniacze z tyłu.

Każde koło to trzy modele, jak w etapie 0 i w definicjach gry: opona,
tarcza (obręcz z tarczą) i piasta. Geometria jest budowana w układzie
lokatora koła (oś koła = oś X, środek w początku układu) dla strony prawej,
czyli zewnętrzna strona koła w kierunku +X; strona lewa to odbicie.

Koło bliźniacze to jeden model z dwiema oponami po obu stronach lokatora
(lokator leży w połowie pary, tak jak mierzymy rozstaw kół tylnych).
"""
import math

import geometria as g
from uklad import oznacz


def _profil_opony(r_wew, r_zew, szer, r_barku, segmenty=3):
    pol = szer / 2
    pts = [(-pol, r_wew), (pol, r_wew)]
    for k in range(segmenty + 1):          # bark zewnętrzny (+X)
        a = math.radians(90.0 * k / segmenty)
        pts.append((pol - r_barku + r_barku * math.cos(a), r_zew - r_barku + r_barku * math.sin(a)))
    for k in range(segmenty + 1):          # bark wewnętrzny (-X)
        a = math.radians(90.0 + 90.0 * k / segmenty)
        pts.append((-pol + r_barku + r_barku * math.cos(a), r_zew - r_barku + r_barku * math.sin(a)))
    return pts


def _obrecz(nazwa, x_srodka, r_osadzenia, szer, t, kolnierz):
    pol = szer / 2
    prof = [(-pol, r_osadzenia - t), (pol, r_osadzenia - t), (pol, r_osadzenia + kolnierz), (pol - t, r_osadzenia + kolnierz),
            (pol - t, r_osadzenia), (-pol + t, r_osadzenia), (-pol + t, r_osadzenia + kolnierz), (-pol, r_osadzenia + kolnierz)]
    return g.obrot(nazwa, [(x + x_srodka, r) for x, r in prof], boki=40, gladki=False)


def zbuduj(p, u):
    """Słownik {model: [obiekty strony prawej]} dla f_tire, f_disc, f_hub, r_tire, r_disc, r_hub
    oraz {model: szerokość całkowita} do lokatora "bb"."""
    R = u.promien_kola
    W = p.m("szerokosc_przekroju_opony_mm")
    r_osadz = p.m("srednica_osadzenia_obreczy_mm") / 2
    w_obr = p.m("szerokosc_obreczy_mm")
    r_barku = p.m("zaokraglenie_barku_opony_mm")
    t = p.m("grubosc_tarczy_kola_mm")
    kolnierz = p.m("wysokosc_kolnierza_obreczy_mm")
    s = p.m("odstep_kol_blizniaczych_mm")
    r_piasty = p.m("srednica_piasty_mm") / 2

    def opona(nazwa, x):
        return g.obrot(nazwa, [(xx + x, r) for xx, r in _profil_opony(r_osadz, R, W, r_barku)], boki=40)

    def tarcza_plaska(nazwa, x):
        return g.obrot(nazwa, [(x - t / 2, 0.0), (x + t / 2, 0.0), (x + t / 2, r_osadz - t), (x - t / 2, r_osadz - t)],
                       boki=40, gladki=False)

    def piasta(nazwa, x0, x1):
        return g.walec(nazwa, r_piasty, x1 - x0, srodek=((x0 + x1) / 2, 0.0, 0.0), boki=24)

    modele = {}
    # przód: tarcza przy zewnętrznej krawędzi obręczy
    x_tarczy_p = w_obr / 2 - t / 2
    modele["f_tire"] = [oznacz(opona("f_tire", 0.0), "opona", "r")]
    modele["f_disc"] = [oznacz(g.polacz("f_disc", [_obrecz("f_obrecz", 0.0, r_osadz, w_obr, t, kolnierz),
                                                   tarcza_plaska("f_tarcza", x_tarczy_p)]), "obrecz", "r")]
    modele["f_hub"] = [oznacz(piasta("f_hub", x_tarczy_p, x_tarczy_p + p.m("wysuniecie_piasty_przod_mm")), "rama", "r")]
    # tył: dwie opony i obręcze, tarcze złożone w połowie pary (x = 0)
    modele["r_tire"] = [oznacz(g.polacz("r_tire", [opona("r_opona_w", -s / 2), opona("r_opona_z", s / 2)], gladki=True), "opona", "r")]
    modele["r_disc"] = [oznacz(g.polacz("r_disc", [_obrecz("r_obrecz_w", -s / 2, r_osadz, w_obr, t, kolnierz),
                                                   _obrecz("r_obrecz_z", s / 2, r_osadz, w_obr, t, kolnierz),
                                                   tarcza_plaska("r_tarcza", 0.0)]), "obrecz", "r")]
    modele["r_hub"] = [oznacz(piasta("r_hub", 0.0, p.m("wysuniecie_piasty_tyl_mm")), "rama", "r")]
    szerokosc = {"f_tire": W, "r_tire": s + W}
    return modele, szerokosc
