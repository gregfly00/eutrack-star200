"""Osprzęt podwozia (GRE-194/195): zbiornik paliwa, akumulatory, zbiornik powietrza,
filtr za kabiną, wydech, koło zapasowe, błotniki tylne z chlapaczami, belka tylna
z lampami i tablicą.

Co pokazują zdjęcia (strona lewa: nr 6 zielony Star na postumencie, nr 5 pomarańczowy
z boku; strona prawa: szara wywrotka z kabiną 678):
  - zbiornik paliwa po lewej między osiami: czarny, o zaokrąglonym przekroju, z dwiema
    opaskami i przetłoczeniem wzdłuż, wlew u góry (zdjęcia nr 6 i nr 5),
  - tuż za kabiną po lewej pionowy walec (zdjęcie nr 5: jasny, ok. 190 mm średnicy) -
    przyjęty jako filtr powietrza (przeznaczenie zgadywane),
  - błotnik tylny: blacha łukiem nad kołami bliźniaczymi, z przodu skośna płyta
    (zdjęcia nr 6, nr 5 i wywrotki), z tyłu czarny wspornik z chlapaczem,
  - pod tyłem skrzyni czarna belka poprzeczna (zdjęcie nr 6) - przyjęta jako belka
    lamp tylnych (osłona przeciwwjazdowa),
  - tłumik po prawej przed osią tylną (zdjęcie wywrotki).
Zgadywane (żadne zdjęcie nie pokazuje): akumulatory i zbiornik powietrza po prawej,
koło zapasowe w koszu pod tyłem ramy, kształt lamp tylnych i miejsce tablicy z tyłu.
"""
import math

import geometria as g
from uklad import oznacz


def _kolo_zapasowe(p, u, srodek):
    """Leżące koło zapasowe (oś Z): uproszczona opona i tarcza."""
    R = u.promien_kola
    W = p.m("szerokosc_przekroju_opony_mm")
    r_o = p.m("srednica_osadzenia_obreczy_mm") / 2
    prof = [(-W * 0.35, r_o), (W * 0.35, r_o), (W * 0.48, r_o + 0.08), (W * 0.5, (r_o + R) / 2), (W * 0.42, R - 0.02),
            (W * 0.3, R), (-W * 0.3, R), (-W * 0.42, R - 0.02), (-W * 0.5, (r_o + R) / 2), (-W * 0.48, r_o + 0.08)]
    from mathutils import Matrix
    obr = Matrix.Translation(srodek) @ Matrix.Rotation(-math.pi / 2, 4, "Y")    # oś X -> oś Z
    opona = g.obrot("zapas_opona", prof, boki=32)
    opona.data.transform(obr)
    tarcza = g.obrot("zapas_tarcza", [(-0.07, 0.03), (0.0, 0.03), (0.0, r_o), (-0.07, r_o)], boki=24, gladki=False)
    tarcza.data.transform(obr)
    return opona, tarcza


def zbuduj(p, u, rw):
    wynik = []
    R = u.promien_kola
    x_zew, f, z_gora, z_dol = rw["x_zew"], rw["f"], rw["z_gora"], rw["z_dol"]

    def ozn(obj, mat):
        return oznacz(obj, mat, "chs")

    # --- zbiornik paliwa (lewa strona) ------------------------------------
    y_zb = sorted(u.y_lista_od_osi_przedniej("wzdluz_mm.zbiornik_paliwa"))
    z_zb = sorted(p.m_lista("wysokosci_mm.zbiornik_paliwa"))
    x_zb = x_zew + p.m("odstep_zbiornika_od_ramy_mm")
    gl = p.m("glebokosc_zbiornika_paliwa_mm")
    r_zb = p.m("zaokraglenie_zbiornika_mm")
    przekroj = g.prostokat_zaokraglony(-(x_zb + gl), -x_zb, z_zb[0], z_zb[1], r_zb, kroki=4)
    wynik.append(ozn(g.profil("zbiornik_paliwa", przekroj, "y", y_zb[0], y_zb[1]), "rama"))
    dod = []
    # przetłoczenie wzdłuż (zdjęcie nr 6: jasna linia w połowie wysokości)
    zs = (z_zb[0] + z_zb[1]) / 2
    dod.append(g.prostopadloscian("zbiornik_przetloczenie", (-(x_zb + gl) - 0.006, y_zb[0] + 0.02, zs - 0.012),
                                  (-(x_zb + gl) + 0.01, y_zb[1] - 0.02, zs + 0.012)))
    # opaski: pasy dookoła przekroju z odstępem, wspornik do ramy
    sz_op = p.m("opaska_zbiornika_szerokosc_mm")
    op_przekroj = g.prostokat_zaokraglony(-(x_zb + gl) - 0.006, -x_zb + 0.006, z_zb[0] - 0.006, z_zb[1] + 0.006, r_zb + 0.006, kroki=4)
    for k in (0.2, 0.8):
        y = y_zb[0] + (y_zb[1] - y_zb[0]) * k
        dod.append(g.profil("opaska", op_przekroj, "y", y - sz_op / 2, y + sz_op / 2))
        dod.append(g.prostopadloscian("wspornik_zbiornika", (-x_zew - 0.03, y - 0.04, z_zb[1] - 0.04), (-x_zew, y + 0.04, z_gora - 0.02)))
        dod.append(g.prostopadloscian("wspornik_zbiornika_poziom", (-x_zb - 0.04, y - 0.04, z_zb[1] - 0.02), (-x_zew, y + 0.04, z_zb[1] + 0.01)))
    # wlew z korkiem na górze, przy przedniej opasce od zewnątrz
    yw = y_zb[0] + (y_zb[1] - y_zb[0]) * p.liczba("wlew_paliwa_polozenie")
    xw = -(x_zb + gl * 0.75)
    dod.append(g.walec("wlew", 0.035, 0.05, srodek=(xw, yw, z_zb[1] + 0.02), os="z", boki=12))
    dod.append(g.walec("korek", 0.048, 0.025, srodek=(xw, yw, z_zb[1] + 0.055), os="z", boki=12))
    wynik.append(ozn(g.polacz("zbiornik_osprzet", dod), "rama"))

    # --- filtr powietrza (pionowy walec za kabiną, lewa strona) -------------
    yf = u.y_od_osi_przedniej("tylna_sciana_kabiny") - p.m("filtr_za_kabina_mm")
    rf = p.m("filtr_srednica_mm") / 2
    zf0, zf1 = p.m_lista("filtr_wysokosci_mm")
    xf = -(x_zew + 0.03 + rf)
    filtr = [g.walec("filtr", rf, zf1 - zf0, srodek=(xf, yf, (zf0 + zf1) / 2), os="z", boki=20),
             g.walec("filtr_pokrywa", rf + 0.01, 0.03, srodek=(xf, yf, zf1), os="z", boki=20),
             g.prostopadloscian("filtr_wspornik", (-x_zew - 0.03, yf - 0.03, zf0 + 0.08), (xf, yf + 0.03, zf0 + 0.14)),
             g.prostopadloscian("filtr_wspornik_2", (-x_zew - 0.03, yf - 0.03, zf1 - 0.14), (xf, yf + 0.03, zf1 - 0.08))]
    wynik.append(ozn(g.polacz("filtr_powietrza", filtr, gladki=True), "rama"))

    # --- akumulatory i zbiornik powietrza (prawa strona, zgadywane) ----------
    ya0, ya1 = sorted(u.y_od_osi_przedniej(n) for n in ("akumulatory_od_osi_mm", "akumulatory_do_osi_mm"))
    xa = x_zew + 0.02
    ga, za0, za1 = p.m("akumulatory_glebokosc_mm"), *sorted(p.m_lista("akumulatory_wysokosci_mm"))
    aku = [g.prostopadloscian("akumulatory", (xa, ya0, za0), (xa + ga, ya1, za1)),
           g.prostopadloscian("akumulatory_pokrywa", (xa - 0.005, ya0 - 0.01, za1 - 0.06), (xa + ga + 0.01, ya1 + 0.01, za1 + 0.01))]
    for y in (ya0 + 0.08, ya1 - 0.08):
        aku.append(g.prostopadloscian("akumulatory_wspornik", (x_zew, y - 0.03, za0 - 0.02), (xa + ga + 0.01, y + 0.03, za0)))
        aku.append(g.prostopadloscian("akumulatory_wspornik_pion", (x_zew, y - 0.03, za0 - 0.02), (x_zew + 0.02, y + 0.03, z_gora - 0.02)))
    wynik.append(ozn(g.polacz("akumulatory", aku), "rama"))
    yp0, yp1 = sorted(u.y_od_osi_przedniej(n) for n in ("zbiornik_powietrza_od_osi_mm", "zbiornik_powietrza_do_osi_mm"))
    rp = p.m("zbiornik_powietrza_srednica_mm") / 2
    xp = x_zew + 0.02 + rp
    zp = z_dol - rp + 0.04
    powietrze = [g.obrot("zbiornik_powietrza", [(yp0, 0.0), (yp0, rp * 0.7), (yp0 + rp * 0.3, rp), (yp1 - rp * 0.3, rp),
                                                  (yp1, rp * 0.7), (yp1, 0.0)], boki=16)]
    from mathutils import Matrix
    powietrze[0].data.transform(Matrix.Translation((xp, 0.0, zp)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    # obrót o 90 st. zamienia x->y i y->-x; zbiornik ma oś wzdłuż Y w punkcie (xp, 0, zp)
    for y in (yp0 + 0.12, yp1 - 0.12):
        powietrze.append(g.prostopadloscian("zbiornik_powietrza_opaska", (x_zew, y - 0.02, zp - 0.02), (xp + rp + 0.005, y + 0.02, zp + 0.02)))
    wynik.append(ozn(g.polacz("zbiornik_powietrza", powietrze, gladki=True), "rama"))

    # --- wydech: rura spod silnika po prawej, tłumik przed osią tylną, końcówka w dół --
    ym0, ym1 = sorted(u.y_od_osi_przedniej(n) for n in ("tlumik_od_osi_mm", "tlumik_do_osi_mm"))
    rm = p.m("tlumik_srednica_mm") / 2
    xm = x_zew + 0.03 + rm
    zm = z_dol - rm - 0.02
    r_r = p.m("rura_wydechowa_srednica_mm") / 2
    y_kol = u.y_od_osi_przedniej("tylna_sciana_kabiny") + 0.25
    rura = [(0.25, y_kol + 0.4, p.m("spod_silnika_mm") + 0.15), (0.3, y_kol, p.m("spod_silnika_mm") + 0.05),
            (xm - 0.08, y_kol - 0.35, zm), (xm, ym1 + 0.02, zm)]
    kolo = [(r_r * math.cos(a), r_r * math.sin(a)) for a in [2 * math.pi * k / 8 for k in range(8)]]
    wyd = [g.przeciagnij("rura_wydechowa", rura, kolo, gladki=True),
           g.walec("tlumik", rm, ym1 - ym0, srodek=(xm, (ym0 + ym1) / 2, zm), os="y", boki=16),
           g.przeciagnij("koncowka_wydechu", [(xm, ym0 + 0.02, zm), (xm, ym0 - 0.08, zm), (xm + 0.06, ym0 - 0.14, zm - 0.08),
                                              (xm + 0.09, ym0 - 0.16, zm - 0.16)], kolo, gladki=True)]
    for y in (ym0 + 0.1, ym1 - 0.1):
        wyd.append(g.prostopadloscian("tlumik_wspornik", (x_zew, y - 0.02, zm), (x_zew + 0.03, y + 0.02, z_dol + 0.02)))
    wynik.append(ozn(g.polacz("wydech", wyd, gladki=True), "wydech"))

    # --- koło zapasowe w koszu pod tyłem ramy (zgadywane) ------------------
    yz = u.y_os_t - p.m("kolo_zapasowe_za_osia_mm")
    W = p.m("szerokosc_przekroju_opony_mm")
    zz = z_dol - 0.03 - W / 2
    opona, tarcza = _kolo_zapasowe(p, u, (0.0, yz, zz))
    wynik.append(ozn(opona, "opona"))
    wynik.append(ozn(tarcza, "obrecz"))
    kosz = []
    for sx in (-1, 1):
        kosz.append(g.pret("kosz_bok", (sx * (R - 0.05), yz + R * 0.75, zz - W / 2 - 0.02), (sx * (R - 0.05), yz - R * 0.75, zz - W / 2 - 0.02), 0.015, boki=6))
        kosz.append(g.pret("kosz_wieszak", (sx * (R - 0.05), yz + R * 0.75, zz - W / 2 - 0.02), (sx * (x_zew - f / 2), yz + R * 0.75, z_dol), 0.015, boki=6))
        kosz.append(g.pret("kosz_wieszak", (sx * (R - 0.05), yz - R * 0.75, zz - W / 2 - 0.02), (sx * (x_zew - f / 2), yz - R * 0.75, z_dol), 0.015, boki=6))
    for dy in (-0.75, 0.0, 0.75):
        kosz.append(g.pret("kosz_poprzeczka", (-(R - 0.05), yz + R * dy, zz - W / 2 - 0.02), (R - 0.05, yz + R * dy, zz - W / 2 - 0.02), 0.015, boki=6))
    wynik.append(ozn(g.polacz("kosz_kola_zapasowego", kosz), "rama"))

    # --- błotniki tylne: łuk nad kołami bliźniaczymi, chlapacz z tyłu -------
    xt = p.m("rozstaw_kol_tyl") / 2
    s = p.m("odstep_kol_blizniaczych_mm")
    x_out = min(p.m("wymiary_mm.szerokosc") / 2 - 0.005, xt + (s + W) / 2 + 0.03)
    x_in = xt - (s + W) / 2 - 0.02
    r_bl = R + p.m("blotnik_tylny_luz_mm")
    a0, a1 = (float(a) for a in p.wartosc("blotnik_tylny_katy_deg"))   # stopnie, od kierunku do przodu w górę
    tb = 0.004
    z_chl = p.m("chlapacz_dol_mm")
    z_skrz = p.m("spod_skrzyni")
    for sx, strona in ((-1, "l"), (1, "r")):
        xa_, xb_ = sorted((sx * x_in, sx * x_out))
        bl = []
        kroki = 10
        # przód: płaska, stroma płyta od dołu (zdjęcia nr 6 i nr 5: jasna skośna płyta przed
        # kołem), potem łuk nad kołem do tyłu; a liczone od kierunku do przodu (+Y) w górę
        yz = [(u.y_os_t + p.m("blotnik_tylny_przod_dol_mm"), p.m("blotnik_tylny_plyta_dol_mm"))]
        for k in range(kroki + 1):
            a = math.radians(a0 + (a1 - a0) * k / kroki)
            yz.append((u.y_os_t + r_bl * math.cos(a), R + r_bl * math.sin(a)))
        pkt, ukl = [], []
        for i, (y, z) in enumerate(yz):
            ya, za = yz[max(0, i - 1)]
            yb, zb = yz[min(len(yz) - 1, i + 1)]
            ty, tz = yb - ya, zb - za
            dl_ = math.hypot(ty, tz)
            ny, nz = tz / dl_, -ty / dl_                 # prostopadła do stycznej
            if ny * (y - u.y_os_t) + nz * (z - R) < 0:   # na zewnątrz od środka koła
                ny, nz = -ny, -nz
            pkt.append((0.0, y, z))
            ukl.append(((1.0, 0.0, 0.0), (0.0, ny, nz)))
        przekr = [(xa_, 0.0), (xb_, 0.0), (xb_, tb), (xa_, tb)]
        bl.append(g.przeciagnij("blotnik_luk", pkt, przekr, uklady=ukl))
        # zagięty rant zewnętrzny (sztywność; na zdjęciach jasna krawędź)
        x_r = xb_ if sx > 0 else xa_
        rant = [(x_r - 0.004, 0.0), (x_r + 0.004, 0.0), (x_r + 0.004, 0.035), (x_r - 0.004, 0.035)]
        bl.append(g.przeciagnij("blotnik_rant", pkt, [(a, -b) for a, b in rant], uklady=ukl))
        blotnik = g.polacz("blotnik_tylny_" + strona, bl)
        wynik.append(ozn(blotnik, "lakier_skrzyni"))
        # chlapacz pod tylnym końcem łuku i wsporniki do ramy
        y_k = u.y_os_t + r_bl * math.cos(math.radians(a1))
        z_k = R + r_bl * math.sin(math.radians(a1))
        wynik.append(ozn(g.prostopadloscian("chlapacz_" + strona, (xa_, y_k - 0.008, z_chl), (xb_, y_k + 0.002, z_k + 0.02)), "guma_czarna"))
        wsp = [g.prostopadloscian("blotnik_wspornik_tyl", (sx * x_zew if sx > 0 else xa_, y_k + 0.002, z_k - 0.05),
                                  (xb_ if sx > 0 else -x_zew, y_k + 0.05, z_k + 0.05)),
               g.prostopadloscian("blotnik_wspornik_pion", (min(sx * x_zew, sx * (x_zew + 0.04)), y_k + 0.002, z_k),
                                  (max(sx * x_zew, sx * (x_zew + 0.04)), y_k + 0.05, z_skrz - 0.005))]
        y_p, z_p = yz[1]
        wsp.append(g.pret("blotnik_wspornik_przod", (sx * (x_in + 0.05), y_p - 0.03, z_p + 0.05), (sx * x_zew, y_p - 0.15, z_dol + 0.03), 0.015, boki=6))
        wynik.append(ozn(g.polacz("blotnik_wsporniki_" + strona, wsp), "rama"))

    # --- belka tylna z lampami i tablicą ------------------------------------
    y_b = rw["y_koniec_skrzyni"] + p.m("belka_tylna_przed_koncem_mm")
    zb0, zb1 = sorted(p.m_lista("belka_tylna_wysokosci_mm"))
    xb = p.m("belka_tylna_szerokosc_mm") / 2
    belka = [g.prostopadloscian("belka_tylna", (-xb, y_b - 0.08, zb0), (xb, y_b, zb1))]
    for sx in (-1, 1):
        belka.append(g.prostopadloscian("belka_tylna_wspornik", (sx * (x_zew - f / 2) - 0.04, y_b - 0.08, zb1 - 0.01),
                                        (sx * (x_zew - f / 2) + 0.04, y_b + 0.05, z_dol + 0.01)))
    # oprawy lamp na końcach belki (od tyłu), tablica po lewej od środka
    lw, lh = p.m_lista("lampa_tylna_wymiary_mm")
    xl = xb - lw / 2 - 0.02
    zl = (zb0 + zb1) / 2
    klosze_cz, klosze_po = [], []
    for sx in (-1, 1):
        belka.append(g.prostopadloscian("lampa_tylna_oprawa", (sx * xl - lw / 2, y_b - 0.11, zl - lh / 2), (sx * xl + lw / 2, y_b - 0.07, zl + lh / 2)))
        # czerwona część od zewnątrz, pomarańczowy kierunkowskaz od środka
        xc = sx * (xl + lw / 4)
        xo = sx * (xl - lw / 4)
        klosze_cz.append(g.prostopadloscian("klosz_czerwony", (xc - lw / 4 + 0.008, y_b - 0.118, zl - lh / 2 + 0.008),
                                            (xc + lw / 4 - 0.008, y_b - 0.105, zl + lh / 2 - 0.008)))
        klosze_po.append(g.prostopadloscian("klosz_pomaranczowy", (xo - lw / 4 + 0.008, y_b - 0.118, zl - lh / 2 + 0.008),
                                            (xo + lw / 4 - 0.008, y_b - 0.105, zl + lh / 2 - 0.008)))
    tw, th = p.m_lista("tablica_tylna_wymiary_mm")
    tx = p.m("tablica_tylna_x_mm")
    belka.append(g.prostopadloscian("tablica_tylna_uchwyt", (tx - tw / 2 - 0.02, y_b - 0.09, zb0 - th - 0.03), (tx + tw / 2 + 0.02, y_b - 0.08, zb1)))
    wynik.append(ozn(g.polacz("belka_tylna", belka), "rama"))
    wynik.append(ozn(g.polacz("lampy_tylne", klosze_cz), "lampa_tylna"))
    wynik.append(ozn(g.polacz("kierunkowskazy_tylne", klosze_po), "kierunkowskaz"))
    wynik.append(ozn(g.prostopadloscian("tablica_tylna", (tx - tw / 2, y_b - 0.098, zb0 - th - 0.015), (tx + tw / 2, y_b - 0.092, zb0 - 0.015)),
                     "tablica_rej"))
    return wynik
