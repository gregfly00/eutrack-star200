"""Skrzynia ładunkowa (GRE-186, szczegóły GRE-195).

Wymiary wewnętrzne 4500 x 2200 mm i burty 500 mm z spec.yaml. Szerokość
zewnętrzna to szerokość pojazdu 2350 (spec.yaml: wymiary_mm.szerokosc; według
pomiaru przodu skrzynia wystaje ok. 100 mm poza kabinę), więc burty boczne
są grubsze od przedniej i tylnej. Tył skrzyni leży na końcu zwisu tylnego
(`zwis_tylny` liczony do końca skrzyni), przód skrzyni wynika z długości
wewnętrznej i grubości burt (odstęp od kabiny jest wynikiem, nie wejściem).

Od dołu: podłużnice skrzyni na ramie (od górnej półki ramy do spodu skrzyni)
z mocowaniami do ramy, poprzeczki z ceownika i obrzeże (od spodu skrzyni do
spodu podłogi), podłoga z desek, burty stojące na podłodze.

Burty jak na zdjęciach nr 6 (zielony Star, burty ciemnoszare) i nr 5 (pomarańczowy):
  - burta boczna podzielona słupkami na 4 równe pola (3 słupki pośrednie i 2 narożne),
  - w każdym polu poziome przetłoczenia (żebra), na zdjęciach 5-6,
  - górna i dolna rama burty, zawiasy na dole burty pod słupkami (burty opuszczane),
    zamki na górze słupków,
  - burta przednia i tylna o tej samej budowie (tylnej nie widać na żadnym zdjęciu).
Kolor skrzyni i błotników tylnych: parametr kolor_skrzyni_srgb (materialy.ustaw_kolory).
"""
import geometria as g
from uklad import oznacz


def _burta(nazwa, os_dl, d0, d1, w_wewn, w_zew, z0, z1, p, slupki_u, kierunek):
    """Burta: ramy górna i dolna, słupki, blacha z żebrami.

    os_dl: oś długości burty ("y" dla bocznych, "x" dla przedniej/tylnej), d0..d1 zakres
    długości; w_wewn..w_zew: grubość (współrzędna prostopadła do burty, w_zew po stronie
    zewnętrznej, kierunek = +1/-1 zgodnie ze zwrotem na zewnątrz)."""
    h_g = p.m("burta_rama_gorna_mm")
    h_d = p.m("burta_rama_dolna_mm")
    sl = p.m("burta_slupek_szerokosc_mm")
    gz = p.m("burta_glebokosc_zeber_mm")
    n_z = int(p.liczba("burta_liczba_zeber"))
    h_z = p.m("burta_wysokosc_zebra_mm")

    def bryla(nm, a0, a1, w0, w1, za, zb):
        """a: wzdłuż burty, w: w poprzek (grubość)."""
        w0, w1 = sorted((w0, w1))
        if os_dl == "y":
            return g.prostopadloscian(nm, (w0, a0, za), (w1, a1, zb))
        return g.prostopadloscian(nm, (a0, w0, za), (a1, w1, zb))

    czesci = [bryla("rama_gorna", d0, d1, w_wewn, w_zew, z1 - h_g, z1),
              bryla("rama_dolna", d0, d1, w_wewn, w_zew, z0, z0 + h_d),
              bryla("blacha", d0, d1, w_wewn, w_zew - kierunek * gz, z0 + h_d, z1 - h_g)]
    for u_ in slupki_u:
        a = d0 + (d1 - d0) * u_
        a0, a1 = max(d0, a - sl / 2), min(d1, a + sl / 2)
        czesci.append(bryla("slupek", a0, a1, w_wewn, w_zew, z0 + h_d, z1 - h_g))
    # żebra: trapezy wyciągnięte wzdłuż burty (słupki je przykrywają)
    zakres = (z1 - h_g) - (z0 + h_d)
    for k in range(n_z):
        zc = z0 + h_d + zakres * (k + 0.5) / n_z
        w_b = w_zew - kierunek * gz
        w_t = w_zew - kierunek * 0.003
        prof = [(w_b, zc - h_z / 2), (w_t, zc - h_z * 0.32), (w_t, zc + h_z * 0.32), (w_b, zc + h_z / 2)]
        if os_dl == "y":
            czesci.append(g.profil("zebro", prof, "y", d0, d1))
        else:
            czesci.append(g.profil("zebro", [(a, b) for a, b in prof], "x", d0, d1))
    return g.polacz(nazwa, czesci)


def zbuduj(p, u):
    """Zwraca listę obiektów skrzyni (część SCS "chs")."""
    wynik = []
    dl = p.m("dlugosc_wewn_mm")
    sz = p.m("szerokosc_wewn_mm")
    h_burty = p.m("wysokosc_burt_mm")
    tb = p.m("grubosc_burty_mm")
    z_podloga = p.m("wysokosc_podlogi_skrzyni")
    z_spod = p.m("spod_skrzyni")
    z_podloga_dol = z_podloga - p.m("grubosc_podlogi_skrzyni_mm")
    z_rama = p.m("gora_ramy_mm")
    okucia = p.m("burta_wystep_okuc_mm")

    y_tyl = u.y_os_t - p.m("zwis_tylny")
    y_przod = y_tyl + dl + 2 * tb
    xw = sz / 2                          # wewnętrzna ściana burty bocznej
    xz = p.m("wymiary_mm.szerokosc") / 2  # zewnętrzna: skrzynia (okucia burt) wyznacza szerokość pojazdu
    xo = xz - okucia                     # zewnętrzna ściana ramy burty
    z_burty = z_podloga + h_burty

    # --- podłoga z desek i obrzeże ------------------------------------------
    n_desek = int(p.liczba("liczba_desek_podlogi"))
    szczelina = p.m("szczelina_desek_mm")
    deski = []
    for i in range(n_desek):
        x0 = -xw + 2 * xw * i / n_desek
        x1 = -xw + 2 * xw * (i + 1) / n_desek - szczelina
        deski.append(g.prostopadloscian("deska", (x0, y_tyl + tb, z_podloga_dol), (x1, y_przod - tb, z_podloga)))
    deski.append(g.prostopadloscian("podloga_spod", (-xw, y_tyl + tb, z_podloga_dol), (xw, y_przod - tb, z_podloga - 0.01)))
    wynik.append(oznacz(g.polacz("skrzynia_podloga", deski), "drewno", "chs"))
    obrzeze = [
        ((-xo, y_tyl, z_spod), (-xw, y_przod, z_podloga)),
        ((xw, y_tyl, z_spod), (xo, y_przod, z_podloga)),
        ((-xw, y_tyl, z_spod), (xw, y_tyl + tb, z_podloga)),
        ((-xw, y_przod - tb, z_spod), (xw, y_przod, z_podloga)),
    ]
    for i, (a, b) in enumerate(obrzeze):
        wynik.append(oznacz(g.prostopadloscian("skrzynia_obrzeze_%d" % i, a, b), "lakier_skrzyni", "chs"))

    # --- poprzeczki z ceownika pod podłogą ------------------------------------
    n = int(p.liczba("liczba_poprzeczek_skrzyni"))
    sp = p.m("szerokosc_polki_ramy_mm")
    tr = p.m("grubosc_scianki_ramy_mm") * 0.6
    poprz = []
    for i in range(n):
        y = y_tyl + tb + sp / 2 + (dl - sp) * i / (n - 1)
        prof = [(y - sp / 2, z_spod), (y + sp / 2, z_spod), (y + sp / 2, z_spod + tr), (y - sp / 2 + tr, z_spod + tr),
                (y - sp / 2 + tr, z_podloga_dol - tr), (y + sp / 2, z_podloga_dol - tr), (y + sp / 2, z_podloga_dol),
                (y - sp / 2, z_podloga_dol)]
        poprz.append(g.profil("poprzeczka", prof, "x", -xw, xw))
    wynik.append(oznacz(g.polacz("skrzynia_poprzeczki", poprz), "rama", "chs"))

    # --- podłużnice skrzyni nad podłużnicami ramy, mocowania do ramy ---------------
    x_ramy = p.m("rozstaw_podluznic_mm") / 2 - sp / 2
    moc = []
    n_moc = int(p.liczba("liczba_mocowan_skrzyni"))
    for sx, strona in ((-1, "l"), (1, "r")):
        x0, x1 = sorted((sx * (x_ramy - sp / 2), sx * (x_ramy + sp / 2)))
        wynik.append(oznacz(g.prostopadloscian("skrzynia_podluznica_" + strona, (x0, y_tyl + tb, z_rama), (x1, y_przod - tb, z_spod)),
                            "rama", "chs"))
        for i in range(n_moc):
            y = y_tyl + 0.4 + (y_przod - y_tyl - 0.8) * i / max(1, n_moc - 1)
            xa, xb = sorted((sx * (x_ramy + sp / 2), sx * (x_ramy + sp / 2 + 0.008)))
            moc.append(g.prostopadloscian("mocowanie", (xa, y - 0.05, z_rama - 0.12), (xb, y + 0.05, z_spod - 0.01)))
    wynik.append(oznacz(g.polacz("skrzynia_mocowania", moc), "rama", "chs"))

    # --- burty --------------------------------------------------------------
    pola = int(p.liczba("burta_liczba_pol"))
    slupki = [i / pola for i in range(pola + 1)]
    wynik.append(oznacz(_burta("burta_prawa", "y", y_tyl, y_przod, xw, xo, z_podloga, z_burty, p, slupki, 1), "lakier_skrzyni", "chs"))
    wynik.append(oznacz(_burta("burta_lewa", "y", y_tyl, y_przod, -xw, -xo, z_podloga, z_burty, p, slupki, -1), "lakier_skrzyni", "chs"))
    wynik.append(oznacz(_burta("burta_przednia", "x", -xw, xw, y_przod - tb, y_przod, z_podloga, z_burty, p, [], 1),
                        "lakier_skrzyni", "chs"))
    wynik.append(oznacz(_burta("burta_tylna", "x", -xw, xw, y_tyl + tb, y_tyl, z_podloga, z_burty, p, [], -1),
                        "lakier_skrzyni", "chs"))

    # --- okucia: zawiasy na dole burt bocznych i tylnej, zamki na słupkach -------
    r_zaw = okucia
    zaw_dl = p.m("zawias_dlugosc_mm")
    ok = []
    for sx in (-1, 1):
        # zawiasy przy słupkach (zdjęcie nr 6: małe ciemne okucia na dole burty pod słupkami)
        for u_ in slupki:
            y = y_tyl + (y_przod - y_tyl) * u_
            y = min(max(y, y_tyl + zaw_dl / 2), y_przod - zaw_dl / 2)
            ok.append(g.walec("zawias", r_zaw, zaw_dl, srodek=(sx * (xz - r_zaw), y, z_podloga + r_zaw), os="y", boki=8))
            xa, xb = sorted((sx * xw, sx * (xz - r_zaw)))
            ok.append(g.prostopadloscian("zawias_ucho", (xa, y - zaw_dl * 0.3, z_spod + 0.01), (xb, y + zaw_dl * 0.3, z_podloga + 0.005)))
        for u_ in slupki:
            y = y_tyl + (y_przod - y_tyl) * u_
            y = min(max(y, y_tyl + 0.04), y_przod - 0.04)
            xa, xb = sorted((sx * xo, sx * xz))
            ok.append(g.prostopadloscian("zamek", (xa, y - 0.025, z_burty - 0.16), (xb, y + 0.025, z_burty - 0.05)))
        # zamki naroży łączące burty boczne z przednią i tylną (na czołach skrzyni)
        # (tylko z przodu: z tyłu wyszłyby poza koniec skrzyni, czyli poza długość pojazdu)
        for y_c, s_y in ((y_przod, 1),):
            ya, yb = sorted((y_c, y_c + s_y * 0.012))
            ok.append(g.prostopadloscian("zamek_naroza", (sx * (xw - 0.12), ya, z_burty - 0.14), (sx * (xw - 0.04), yb, z_burty - 0.06)))
    for k in (0.2, 0.5, 0.8):
        x = -xw + 2 * xw * k
        ok.append(g.walec("zawias_tyl", r_zaw, zaw_dl, srodek=(x, y_tyl + r_zaw, z_podloga + r_zaw), boki=8))
    wynik.append(oznacz(g.polacz("skrzynia_okucia", ok), "rama", "chs"))
    return wynik
