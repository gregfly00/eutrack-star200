"""Detale zewnętrzne kabiny 678 (GRE-192, GRE-193).

Osobne bryły nakładane na powłokę z kabina.py (bez odejmowania brył, więc tanie):
  - daszek: wysunięta przednia krawędź dachu nad szybą czołową, z łukiem dachu,
  - osłona przodu: panel środkowy (tłoczony, wysunięty), wloty górne, dolne
    i boczne (rzędy szczelin), napis i okrągły znak firmowy (oba wyłączane
    parametrami pokaz_napis i pokaz_znak),
  - kierunkowskazy na ścianach ścięć naroży i boczne przy tylnej ścianie,
  - lampy obrysowe przy przednich narożach dachu,
  - lusterka na dwóch ramionach, wycieraczki (trzy, w położeniu spoczynkowym),
  - klamki kasetowe drzwi, rant błotnika nad kołem, stopień przed kołem.

Litery napisu są złożone z prostych kresek (własny kształt blokowy, nie odwzorowanie
kroju z pojazdu); znak firmowy to gładki krążek z obrzeżem, bez rysunku logo.

Każdy obiekt ma znacznik star_detal = 1. Wymiary: spec.yaml (przod_kabiny_678)
i parametry robocze (sekcja kabina_678_detale).
"""
import math

import geometria as g
from kabina import zageszcz
from uklad import oznacz


def _detal(obj, material):
    obj["star_detal"] = 1
    return oznacz(obj, material, "cab")


def _kreska(nazwa, a, b, szer, y0, y1):
    """Kreska litery od a do b (punkty (x, z)) o szerokości szer, wyciągnięta od y0 do y1;
    przedłużona o pół szerokości na końcach (czyste narożniki liter)."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dz)
    ux, uz = dx / L, dz / L
    h = szer / 2
    a2 = (a[0] - ux * h, a[1] - uz * h)
    b2 = (b[0] + ux * h, b[1] + uz * h)
    nx, nz = -uz * h, ux * h
    pkt = []
    for (px, pz) in (a2, b2):
        for s in (-1, 1):
            for y in (y0, y1):
                pkt.append((px + s * nx, y, pz + s * nz))
    return g.otoczka(nazwa, pkt)


# kreski liter w polu jednostkowym (u w prawo dla czytającego, v w górę)
LITERY = {
    "S": [((1, 1), (0, 1)), ((0, 1), (0, 0.5)), ((0, 0.5), (1, 0.5)), ((1, 0.5), (1, 0)), ((1, 0), (0, 0))],
    "T": [((0, 1), (1, 1)), ((0.5, 1), (0.5, 0))],
    "A": [((0, 0), (0.5, 1)), ((0.5, 1), (1, 0)), ((0.24, 0.36), (0.76, 0.36))],
    "R": [((0, 0), (0, 1)), ((0, 1), (1, 1)), ((1, 1), (1, 0.52)), ((1, 0.52), (0, 0.52)), ((0.45, 0.52), (1, 0))],
}


def _rzedy_szczelin(nazwa, x_przedzialy, z0, z1, rzedy, wypelnienie, y0, y1):
    """Szczeliny wlotu: `rzedy` poziomych pasów w każdym przedziale x."""
    wynik = []
    krok = (z1 - z0) / rzedy
    h = krok * wypelnienie
    for i in range(rzedy):
        zc = z0 + krok * (i + 0.5)
        for j, (xa, xb) in enumerate(x_przedzialy):
            wynik.append(g.prostopadloscian("%s_%d_%d" % (nazwa, j, i), (xa, y0, zc - h / 2), (xb, y1, zc + h / 2)))
    return wynik


def _przedzialy(szer, udzialy):
    """Podział szerokości `szer` (wyśrodkowanej) na grupy o udziałach, z równymi przerwami."""
    n = len(udzialy)
    przerwa = szer * (1.0 - sum(udzialy)) / max(1, n - 1)
    x = -szer / 2
    wynik = []
    for u in udzialy:
        wynik.append((x, x + u * szer))
        x += u * szer + przerwa
    return wynik


def zbuduj(p, u, k):
    wynik = []
    el = "przod_kabiny_678.elementy."
    yf = k.y_przod
    b, B = k.b, k.B

    # ---------------------------- daszek -----------------------------------------
    wys = p.m("daszek_wysuniecie_mm")
    z_d = p.m("daszek_dolna_krawedz_mm")
    zasieg = p.m("daszek_zasieg_na_boki_mm")
    pkt = []
    for z, odsun, luk in ((z_d, 0.012, 0.0), (z_d + 0.018, 0.8 * wys, 0.0),
                          ((z_d + k.z_kraw) / 2 + 0.008, wys, 0.5), (k.z_kraw - 0.004, 0.65 * wys, 1.0)):
        for x, y in zageszcz(k.rzut(z, -odsun), 0.12):
            if y >= k.y_bok - zasieg:
                pkt.append((x, y, z + luk * k.wypuklosc(x)))
    for x, y in zageszcz(k.rzut(k.z_kraw, 0.08), 0.12):
        if y >= k.y_bok - zasieg:
            pkt.append((x, y, k.z_kraw + k.wypuklosc(x) - 0.003))
    wynik.append(_detal(g.otoczka("daszek", pkt, gladki=True), "lakier_kabiny"))

    # ---------------------------- osłona przodu ----------------------------------
    pan_z = sorted(p.m_lista("wysokosci_h.panel_srodkowy"))
    pan_w = p.m("panel_srodkowy_wysuniecie_mm")
    y_pan = yf + pan_w
    wynik.append(_detal(g.prostopadloscian("panel_srodkowy", (-B + 0.004, yf - 0.01, pan_z[0]), (B - 0.004, y_pan, pan_z[1])),
                        "lakier_kabiny"))
    wyp = p.liczba("szczeliny_wypelnienie")
    gl = p.m("szczeliny_glebokosc_mm")

    # wloty górne (na panelu), dolne (na ścianie pod panelem), boczne (na panelu)
    zg = p.m_lista(el + "wloty_gorne.h")
    gr = _przedzialy(p.m(el + "wloty_gorne.szerokosc"), p.wartosc("wloty_gorne_podzial"))
    sz = _rzedy_szczelin("wlot_gorny", gr, zg[0], zg[1], int(p.liczba("wloty_gorne_rzedy")), wyp, y_pan - gl, y_pan + 0.002)
    zd = p.m_lista(el + "wloty_dolne.h")
    dr = _przedzialy(p.m(el + "wloty_dolne.szerokosc"), p.wartosc("wloty_dolne_podzial"))
    sz += _rzedy_szczelin("wlot_dolny", dr, zd[0], zd[1], int(p.liczba("wloty_dolne_rzedy")), wyp, yf - gl, yf + 0.002)
    xb = p.m_lista(el + "wloty_boczne.x")
    zb = p.m_lista(el + "wloty_boczne.h")
    sz += _rzedy_szczelin("wlot_boczny", [(xb[0], xb[1]), (-xb[1], -xb[0])], zb[0], zb[1],
                          int(p.liczba("wloty_boczne_rzedy")), wyp, y_pan - gl, y_pan + 0.002)
    wynik.append(_detal(g.polacz("wloty", sz), "guma_czarna"))

    # napis: litery z kresek; czytany od strony +x (prawa strona pojazdu = lewa dla patrzącego)
    if p.liczba("pokaz_napis") >= 0.5:
        nw = p.m(el + "napis.szerokosc")
        nz = p.m_lista(el + "napis.h")
        lw = p.m("napis_szerokosc_litery_mm")
        kr = p.m("napis_grubosc_kreski_mm")
        rel = p.m("napis_wypuklosc_mm")
        tekst = "STAR"
        odst = (nw - lw * len(tekst)) / (len(tekst) - 1)
        kreski = []
        for i, lit in enumerate(tekst):
            x_lewy = nw / 2 - i * (lw + odst)          # lewa krawędź litery dla patrzącego
            for (ua, va), (ub, vb) in LITERY[lit]:
                def xz(uu, vv):
                    return (x_lewy - kr / 2 - uu * (lw - kr), nz[0] + kr / 2 + vv * (nz[1] - nz[0] - kr))
                kreski.append(_kreska("napis_%d" % len(kreski), xz(ua, va), xz(ub, vb), kr, y_pan - 0.002, y_pan + rel))
        wynik.append(_detal(g.polacz("napis", kreski), "guma_czarna"))

    # obwódka pola napisu i wlotów górnych
    if p.liczba("pokaz_napis") >= 0.5:
        mr = p.m("ramka_napisu_mm")
        xa = max(p.m(el + "napis.szerokosc"), p.m(el + "wloty_gorne.szerokosc")) / 2 + mr
        za, zb_ = p.m_lista(el + "wloty_gorne.h")[0] - mr, p.m_lista(el + "napis.h")[1] + mr
        w_ = 0.008
        listwy = [g.prostopadloscian("ramka_g", (-xa, y_pan - 0.002, zb_ - w_), (xa, y_pan + 0.002, zb_)),
                  g.prostopadloscian("ramka_d", (-xa, y_pan - 0.002, za), (xa, y_pan + 0.002, za + w_)),
                  g.prostopadloscian("ramka_l", (-xa, y_pan - 0.002, za), (-xa + w_, y_pan + 0.002, zb_)),
                  g.prostopadloscian("ramka_p", (xa - w_, y_pan - 0.002, za), (xa, y_pan + 0.002, zb_))]
        wynik.append(_detal(g.polacz("ramka_napisu", listwy), "guma_czarna"))

    # znak firmowy: krążek z obrzeżem (bez rysunku)
    if p.liczba("pokaz_znak") >= 0.5:
        r = p.m(el + "znak_firmowy.srednica") / 2
        hz = p.m(el + "znak_firmowy.h")
        rel = p.m("napis_wypuklosc_mm")
        znak = g.obrot("znak", [(0.0, 0.0), (rel, 0.0), (rel, r * 0.8), (rel * 0.6, r), (0.0, r)], boki=32)
        znak.data.transform(g.Matrix.Rotation(math.pi / 2, 4, "Z"))
        g.przesun(znak, (0.0, y_pan - 0.001, hz))
        wynik.append(_detal(znak, "guma_czarna"))

    # ---------------------------- kierunkowskazy ---------------------------------
    kz = p.m_lista(el + "kierunkowskazy.h")
    kl = p.m(el + "kierunkowskazy.dlugosc")
    kw = p.m("kierunkowskaz_wysuniecie_mm")
    od_czola = p.m("kierunkowskaz_od_czola_mm")
    ud_l, ud_h = p.wartosc("kierunkowskaz_klosz_udzial")
    for strona, s in (("l", -1), ("r", 1)):
        n = k.na_przod(s * (B + 0.05), kz[0])[1]

        def bryla(nazwa, s0, s1, z0, z1, o0, o1):
            pkt = [k.punkt_przodu(s * sg, z, o, n) for sg in (s0, s1) for z in (z0, z1) for o in (o0, o1)]
            return g.otoczka(nazwa, pkt)
        s0 = B + od_czola
        wynik.append(_detal(bryla("kierunkowskaz_oprawa_" + strona, s0, s0 + kl, kz[0], kz[1], -0.01, 0.4 * kw), "chrom"))
        zc, hh = (kz[0] + kz[1]) / 2, (kz[1] - kz[0]) * ud_h / 2
        dl_kl = kl * ud_l
        s_kl = s0 + kl - dl_kl - 0.01
        wynik.append(_detal(bryla("kierunkowskaz_" + strona, s_kl, s0 + kl - 0.01, zc - hh, zc + hh, 0.0, kw), "kierunkowskaz"))
        wynik.append(_detal(bryla("pozycyjne_" + strona, s0 + 0.01, s_kl - 0.005, zc - hh, zc + hh, 0.0, kw * 0.9), "lampa"))
    # boczne, przy tylnej ścianie
    kb_y = k.y_tyl + p.m("kierunkowskaz_boczny_od_tylu_mm")
    kb_w = p.m_lista("kierunkowskaz_boczny_wymiary_mm")   # [długość wzdłuż, wysokość, wysunięcie]
    kb_z = p.m("kierunkowskaz_boczny_srodek_mm")
    for strona, s in (("l", -1), ("r", 1)):
        x0, x1 = sorted((s * (b - 0.005), s * (b + kb_w[2] * 0.6)))
        wynik.append(_detal(g.prostopadloscian("kierunkowskaz_boczny_obudowa_" + strona,
                                               (x0, kb_y - kb_w[0] / 2 - 0.01, kb_z - kb_w[1] / 2 - 0.01),
                                               (x1, kb_y + kb_w[0] / 2 + 0.01, kb_z + kb_w[1] / 2 + 0.01)), "guma_czarna"))
        x0, x1 = sorted((s * (b + kb_w[2] * 0.5), s * (b + kb_w[2])))
        wynik.append(_detal(g.prostopadloscian("kierunkowskaz_boczny_" + strona, (x0, kb_y - kb_w[0] / 2, kb_z - kb_w[1] / 2),
                                               (x1, kb_y + kb_w[0] / 2, kb_z + kb_w[1] / 2)), "kierunkowskaz"))

    # ---------------------------- lampy obrysowe na dachu ------------------------
    lw_, ld_, lh_ = p.m_lista("lampa_obrysowa_wymiary_mm")
    for strona, s in (("l", -1), ("r", 1)):
        x = s * (B - p.m("lampa_obrysowa_od_naroza_mm"))
        y = k.y_przodu(k.z_dach) - p.m("lampa_obrysowa_za_przodem_mm")
        z = k.z_kraw + k.wypuklosc(x) - 0.01
        wynik.append(_detal(g.prostopadloscian("lampa_obrysowa_podstawa_" + strona, (x - lw_ / 2 - 0.01, y - ld_ / 2 - 0.01, z),
                                               (x + lw_ / 2 + 0.01, y + ld_ / 2 + 0.01, z + 0.02)), "guma_czarna"))
        wynik.append(_detal(g.prostopadloscian("lampa_obrysowa_" + strona, (x - lw_ / 2, y - ld_ / 2, z + 0.02),
                                               (x + lw_ / 2, y + ld_ / 2, z + lh_)), "lampa"))

    # ---------------------------- lusterka ---------------------------------------
    mw, mh = p.m("lusterko_szerokosc_mm"), p.m("lusterko_wysokosc_mm")
    m_odl = p.m("lusterko_odsuniecie_mm")
    m_dol = p.m("lusterko_dolna_krawedz_mm")
    m_y = k.y_drzwi_przod - p.m("lusterko_za_przodem_drzwi_mm")
    rr = p.m("ramie_lusterka_srednica_mm") / 2
    z_gora_ram = p.m("gorna_krawedz_szyby_bocznej") - 0.04
    z_dol_ram = p.m("ramie_lusterka_dolne_z_mm")
    for strona, s in (("l", -1), ("r", 1)):
        xc = s * (b + m_odl)
        x0, x1 = sorted((xc - mw / 2, xc + mw / 2))
        wynik.append(_detal(g.prostopadloscian("lusterko_obudowa_" + strona, (x0, m_y, m_dol), (x1, m_y + 0.045, m_dol + mh)),
                            "guma_czarna"))
        wynik.append(_detal(g.prostopadloscian("lusterko_szklo_" + strona, (x0 + 0.012, m_y - 0.004, m_dol + 0.012),
                                               (x1 - 0.012, m_y + 0.002, m_dol + mh - 0.012)), "chrom"))
        x_wew = xc - s * mw / 2
        ramiona = [
            g.pret("ramie_gorne", (s * (b - 0.01), k.y_bok - 0.02, z_gora_ram), (x_wew - s * 0.02, m_y + 0.03, m_dol + mh - 0.04), rr),
            g.pret("ramie_dolne", (s * (b - 0.005), k.y_drzwi_przod - 0.06, z_dol_ram), (x_wew - s * 0.02, m_y + 0.03, m_dol + 0.04), rr),
            g.pret("ramie_pion", (x_wew - s * 0.02, m_y + 0.03, m_dol + 0.02), (x_wew - s * 0.02, m_y + 0.03, m_dol + mh - 0.02), rr),
        ]
        wynik.append(_detal(g.polacz("lusterko_ramiona_" + strona, ramiona), "rama"))

    # ---------------------------- wycieraczki ------------------------------------
    dl = p.m("wycieraczka_dlugosc_mm")
    kat = math.radians(p.liczba("wycieraczki_kat_deg"))
    z0 = k.z_szyby_dol + p.m("wycieraczki_nad_dolem_szyby_mm")
    for i, x in enumerate(p.m_lista("wycieraczki_x_osi_mm")):
        tip = (x + dl * math.cos(kat), z0 + dl * math.sin(kat))
        czesci = [g.pret("ramie", k.punkt_przodu(x, z0 - 0.03, 0.025), k.punkt_przodu(*tip, 0.03), 0.008, boki=6),
                  g.pret("pioro", k.punkt_przodu(x + 0.03, z0 + 0.004, 0.012), k.punkt_przodu(tip[0], tip[1] + 0.004, 0.016),
                         0.009, boki=4),
                  g.walec("os", 0.018, 0.04, srodek=k.punkt_przodu(x, z0 - 0.03, 0.01), os="y", boki=12)]
        wynik.append(_detal(g.polacz("wycieraczka_%d" % i, czesci), "guma_czarna"))

    # ---------------------------- klamki kasetowe --------------------------------
    kd, kh = p.m_lista("klamka_wymiary_mm")
    ky = k.y_drzwi_tyl + p.m("klamka_od_tylu_drzwi_mm")
    kz_ = p.m("klamka_wysokosc_mm")
    for strona, s in (("l", -1), ("r", 1)):
        x0, x1 = sorted((s * (b - 0.003), s * (b + 0.004)))
        wynik.append(_detal(g.prostopadloscian("klamka_" + strona, (x0, ky - kd / 2, kz_ - kh / 2), (x1, ky + kd / 2, kz_ + kh / 2)),
                            "guma_czarna"))
        x0, x1 = sorted((s * (b + 0.003), s * (b + 0.012)))
        wynik.append(_detal(g.prostopadloscian("klamka_uchwyt_" + strona, (x0, ky - kd * 0.35, kz_ - kh * 0.2),
                                               (x1, ky + kd * 0.35, kz_ + kh * 0.2)), "chrom"))

    # ---------------------------- błotniki przednie -------------------------------
    # GRE-194. Zdjęcia nr 6, nr 3 i szarej wywrotki z kabiną 678: błotnik to wypukły pas
    # wystający z boku kabiny, który z przodu schodzi prawie pionowo przed kołem do wysokości
    # dołu zderzaka, nad kołem biegnie łukiem, a za kołem przechodzi w poziomą półkę aż do
    # tylnej ściany kabiny (pod półką ciemna wnęka - cięcie w kabina.py). Przekrój wypukły:
    # zaokrąglona krawędź zewnętrzna, dolny brzeg cofnięty.
    bw, bo = p.m("blotnik_szerokosc_mm"), p.m("blotnik_wysuniecie_mm")
    zag = p.m("blotnik_zaokraglenie_mm")
    r_n = k.r_nadkola
    yc, zc = u.y_os_p, k.r_kola
    a_min = math.degrees(math.asin(max(-1.0, min(1.0, (k.z_dol + 0.01 - zc) / r_n))))
    pkt, ukl = [], []
    kroki = 14
    for i in range(kroki + 1):
        a = math.radians(a_min + (90.0 - a_min) * i / kroki)
        pkt.append((0.0, yc + r_n * math.cos(a), zc + r_n * math.sin(a)))
        ukl.append(((1.0, 0.0, 0.0), (0.0, math.cos(a), math.sin(a))))
    for y in (yc - 0.15, k.y_tyl + 0.004):
        pkt.append((0.0, y, zc + r_n))
        ukl.append(((1.0, 0.0, 0.0), (0.0, 0.0, 1.0)))
    # przekrój (a = x od osi pojazdu, b = od krawędzi nadkola na zewnątrz łuku)
    przekr = [(b - 0.03, -0.004), (b + bo * 0.55, -0.004)]
    for j in range(5):                      # zaokrąglona krawędź zewnętrzna
        th = math.radians(-90.0 + 180.0 * j / 4)
        przekr.append((b + bo - zag + zag * math.cos(th), bw / 2 + (bw / 2 - zag * 0.2) * math.sin(th) * 0.9))
    przekr += [(b + bo * 0.55, bw), (b - 0.03, bw)]
    for strona, s_ in (("l", -1), ("r", 1)):
        bl = g.przeciagnij("blotnik_" + strona, pkt, przekr, uklady=ukl, gladki=True)
        if s_ < 0:
            bl = g.lustro_x(bl)
        wynik.append(_detal(bl, "lakier_kabiny"))

    # ---------------------------- stopnie ----------------------------------------
    st_z = p.m("stopien_wysokosc_mm")
    st_y = sorted(u.y_od_osi_przedniej(n) for n in ("stopien_przod_od_osi_mm", "stopien_tyl_od_osi_mm"))
    st_g = p.m("stopien_glebokosc_mm")
    for strona, s in (("l", -1), ("r", 1)):
        xa, xb_ = sorted((s * (b - 0.03), s * (b - 0.03 - st_g)))
        czesci = [g.prostopadloscian("stopien", (xa, st_y[0], st_z - 0.03), (xb_, st_y[1], st_z))]
        for yy in (st_y[0] + 0.03, st_y[1] - 0.03):
            czesci.append(g.pret("wieszak", (s * (b - 0.05), yy, st_z - 0.01), (s * (b - 0.08), yy, k.z_dol + 0.02), 0.012, boki=6))
        wynik.append(_detal(g.polacz("stopien_" + strona, czesci), "rama"))
    return wynik
