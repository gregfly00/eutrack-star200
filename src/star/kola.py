"""Koła 8,25-20 (GRE-186, szczegóły GRE-196): pojedyncze z przodu, bliźniacze z tyłu.

Każde koło to trzy modele, jak w etapie 0 i w definicjach gry: opona,
tarcza (obręcz z tarczą) i piasta (z nakrętkami i kołpakiem). Geometria jest
budowana w układzie lokatora koła (oś koła = oś X, środek w początku układu)
dla strony prawej, czyli zewnętrzna strona koła w kierunku +X; strona lewa to odbicie.

Koło bliźniacze to jeden model z dwiema oponami po obu stronach lokatora
(lokator leży w połowie pary, tak jak mierzymy rozstaw kół tylnych).

Wygląd ze zdjęć (zielony Star na postumencie, szara wywrotka z kabiną 678,
pomarańczowy Star z boku):
  - opona: bark zaokrąglony, bok lekko wybrzuszony, bieżnik z rowkami obwodowymi
    biegnącymi zygzakiem (zielony Star: bieżnik żebrowy),
  - tarcza stalowa, wytłoczona: płaski środek z nakrętkami, stożkowe przejście do obręczy,
    na obwodzie otwory (8 na zdjęciu wywrotki), 8 nakrętek wokół kołpaka,
  - tył: tarcze obu kół bliźniaczych złożone w połowie pary, więc z zewnątrz tarcza
    jest głęboko wklęsła (zdjęcia nr 5 i wywrotki).
"""
import math

import geometria as g
from uklad import oznacz


def _profil_opony(x0, r_wew, r_zew, szer, szer_stopki, r_barku, rowki, glebokosc, szer_rowka, przesuniecie):
    """Zamknięty profil (x, r) opony: stopka, boki, barki i bieżnik z rowkami.

    Rowki obwodowe (liczba `rowki`) dzielą bieżnik na równe żebra; `przesuniecie`
    przesuwa wszystkie rowki w bok (zygzak w kolejnych krokach obrotu)."""
    pol = szer / 2
    sp = szer_stopki / 2
    h = r_zew - r_wew
    pts = [(-sp, r_wew), (sp, r_wew)]
    # bok zewnętrzny (+X): od stopki przez największą szerokość (ok. 40 % wysokości) do barku
    for u, w in ((0.10, 0.85), (0.38, 1.0), (0.62, 0.98), (0.82, 0.92)):
        pts.append((pol * w if w > sp / pol else sp, r_wew + h * u))
    for k in range(4):                         # bark zewnętrzny
        a = math.radians(90.0 * k / 3)
        pts.append((pol * 0.92 - r_barku + r_barku * math.cos(a), r_zew - r_barku + r_barku * math.sin(a)))
    # bieżnik od +X do -X z rowkami
    szer_b = 2 * (pol * 0.92 - r_barku)
    for i in range(rowki, 0, -1):
        xc = -szer_b / 2 + szer_b * i / (rowki + 1) + przesuniecie
        pts += [(xc + szer_rowka / 2, r_zew), (xc + szer_rowka / 2 * 0.6, r_zew - glebokosc),
                (xc - szer_rowka / 2 * 0.6, r_zew - glebokosc), (xc - szer_rowka / 2, r_zew)]
    for k in range(4):                         # bark wewnętrzny
        a = math.radians(90.0 + 90.0 * k / 3)
        pts.append((-pol * 0.92 + r_barku + r_barku * math.cos(a), r_zew - r_barku + r_barku * math.sin(a)))
    for u, w in ((0.82, 0.92), (0.62, 0.98), (0.38, 1.0), (0.10, 0.85)):
        pts.append((-(pol * w if w > sp / pol else sp), r_wew + h * u))
    return [(x + x0, r) for x, r in pts]


def _obrecz(x_srodka, r_osadzenia, szer, t, kolnierz):
    """Profil (x, r) obręczy: dwa kołnierze, półki osadzenia i wgłębienie środkowe."""
    pol = szer / 2
    wgl = kolnierz * 1.5
    prof = [(-pol, r_osadzenia + kolnierz), (-pol - t * 0.5, r_osadzenia + kolnierz * 0.6),
            (-pol, r_osadzenia - t), (-pol * 0.35, r_osadzenia - t), (-pol * 0.25, r_osadzenia - t - wgl),
            (pol * 0.25, r_osadzenia - t - wgl), (pol * 0.35, r_osadzenia - t), (pol, r_osadzenia - t),
            (pol + t * 0.5, r_osadzenia + kolnierz * 0.6), (pol, r_osadzenia + kolnierz),
            (pol - t, r_osadzenia + kolnierz * 0.7), (pol - t, r_osadzenia), (pol * 0.35 - t, r_osadzenia),
            (pol * 0.25 - t, r_osadzenia - wgl), (-pol * 0.25 + t, r_osadzenia - wgl), (-pol * 0.35 + t, r_osadzenia),
            (-pol + t, r_osadzenia), (-pol + t, r_osadzenia + kolnierz * 0.7)]
    return [(x + x_srodka, r) for x, r in prof]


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
    boki_opony = int(p.liczba("boki_opony"))
    rowki = int(p.liczba("liczba_rowkow_bieznika"))
    gl_rowka = p.m("glebokosc_rowkow_bieznika_mm")
    sz_rowka = p.m("szerokosc_rowkow_bieznika_mm")
    zygzak = p.m("zygzak_rowkow_bieznika_mm")
    n_otw = int(p.liczba("liczba_otworow_tarczy"))
    r_otw = p.m("promien_otworow_tarczy_mm")
    d_otw = p.m("srednica_otworow_tarczy_mm")
    wgl = p.m("wglebienie_tarczy_mm")
    n_nakr = int(p.liczba("liczba_nakretek_kola"))
    r_nakr = p.m("srednica_podzialu_nakretek_mm") / 2
    r_srodka = p.m("srednica_plaskiego_srodka_tarczy_mm") / 2
    r_kolpaka = p.m("srednica_kolpaka_mm") / 2

    def opona(nazwa, x):
        profile = [_profil_opony(x, r_osadz, R, W, w_obr, r_barku, rowki, gl_rowka, sz_rowka,
                                 zygzak / 2 * (1 if k % 2 else -1)) for k in range(boki_opony)]
        return g.obrot_zmienny(nazwa, profile)

    def tarcza(nazwa, x_srodka, kierunek):
        """Tarcza wytłoczona: płaski środek w x_srodka, stożek o głębokości `wgl`
        w stronę -kierunek, połączenie z obręczą; otwory na obwodzie."""
        x_obw = x_srodka - kierunek * wgl
        prof = [(x_srodka - t / 2, 0.03), (x_srodka + t / 2, 0.03), (x_srodka + t / 2, r_srodka),
                (x_obw + t / 2, r_srodka + wgl * 1.2), (x_obw + t / 2, r_osadz - t),
                (x_obw - t / 2, r_osadz - t), (x_obw - t / 2, r_srodka + wgl * 1.2), (x_srodka - t / 2, r_srodka)]
        obj = g.obrot(nazwa, prof, boki=40, gladki=True)
        otwory = []
        for i in range(n_otw):
            a = 2 * math.pi * (i + 0.5) / n_otw
            otwory.append(g.walec("otwor", d_otw / 2, 0.3, srodek=(x_obw, r_otw * math.cos(a), r_otw * math.sin(a)), boki=12))
        g.odejmij(obj, otwory)
        return obj

    def piasta(nazwa, x_tarczy, wysuniecie):
        """Kołpak (walec z zaokrąglonym końcem) od tarczy na zewnątrz, nakrętki na tarczy."""
        czesci = [g.obrot(nazwa + "_kolpak", [(x_tarczy, 0.0), (x_tarczy, r_kolpaka), (x_tarczy + wysuniecie * 0.75, r_kolpaka),
                                               (x_tarczy + wysuniecie * 0.92, r_kolpaka * 0.8),
                                               (x_tarczy + wysuniecie, r_kolpaka * 0.45), (x_tarczy + wysuniecie, 0.0)],
                          boki=24, gladki=True)]
        for i in range(n_nakr):
            a = 2 * math.pi * i / n_nakr
            czesci.append(g.szesciokat("nakretka", (x_tarczy, r_nakr * math.cos(a), r_nakr * math.sin(a)),
                                       p.m("nakretka_rozmiar_mm") / 2 / math.cos(math.radians(30)),
                                       p.m("nakretka_wysokosc_mm")))
        return g.polacz(nazwa, czesci, gladki=True)

    modele = {}
    # przód: płaski środek tarczy przy zewnętrznej krawędzi obręczy, stożek do środka koła
    x_tarczy_p = w_obr / 2 - t / 2
    modele["f_tire"] = [oznacz(opona("f_tire", 0.0), "opona", "r")]
    modele["f_disc"] = [oznacz(g.polacz("f_disc", [g.obrot("f_obrecz", _obrecz(0.0, r_osadz, w_obr, t, kolnierz), boki=40),
                                                   tarcza("f_tarcza", x_tarczy_p, 1)], gladki=True), "obrecz", "r")]
    modele["f_hub"] = [oznacz(piasta("f_hub", x_tarczy_p + t / 2, p.m("wysuniecie_piasty_przod_mm")), "piasta", "r")]
    # tył: dwie opony i obręcze, tarcze złożone w połowie pary (x = 0), stożki na zewnątrz każdej z nich
    modele["r_tire"] = [oznacz(g.polacz("r_tire", [opona("r_opona_w", -s / 2), opona("r_opona_z", s / 2)], gladki=True), "opona", "r")]
    modele["r_disc"] = [oznacz(g.polacz("r_disc", [g.obrot("r_obrecz_w", _obrecz(-s / 2, r_osadz, w_obr, t, kolnierz), boki=40),
                                                   g.obrot("r_obrecz_z", _obrecz(s / 2, r_osadz, w_obr, t, kolnierz), boki=40),
                                                   tarcza("r_tarcza_z", t / 2, -1), tarcza("r_tarcza_w", -t / 2, 1)],
                                        gladki=True), "obrecz", "r")]
    modele["r_hub"] = [oznacz(piasta("r_hub", t, p.m("wysuniecie_piasty_tyl_mm")), "piasta", "r")]
    szerokosc = {"f_tire": W, "r_tire": s + W}
    return modele, szerokosc
