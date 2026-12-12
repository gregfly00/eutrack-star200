"""Podwozie jako bryły blokowe (GRE-186): rama drabinowa, osie, resory,
zbiornik paliwa i zderzak.

Rama: dwie podłużnice z ceownika (półki do środka) i poprzeczki. Oś przednia
to belka, most tylny to pochwa z obudową przekładni głównej. Resory to
pakiety piór na osiach z wieszakami do ramy. Zbiornik po lewej stronie
między osiami, położenie i wysokość z `szacunki_ze_zdjecia`.
"""
import geometria as g
from uklad import oznacz


def zbuduj(p, u):
    """Zwraca listę obiektów podwozia (część SCS "chs")."""
    wynik = []
    r_kola = u.promien_kola

    # --- rama ------------------------------------------------------------
    x_zew = p.m("rozstaw_podluznic_mm") / 2      # zewnętrzna ściana podłużnicy
    h = p.m("wysokosc_przekroju_ramy_mm")
    f = p.m("szerokosc_polki_ramy_mm")
    tr = p.m("grubosc_scianki_ramy_mm")
    z_gora = p.m("gora_ramy_mm")
    z_dol = z_gora - h

    y_zderzak_przod = u.y_od_osi_przedniej("przod_zderzaka")
    y_zderzak_tyl = u.y_od_osi_przedniej("przednia_sciana_kabiny") - p.m("zachodzenie_zderzaka_pod_kabine_mm")
    y_rama_przod = y_zderzak_tyl
    y_koniec_skrzyni = u.y_os_t - p.m("zwis_tylny")
    y_rama_tyl = y_koniec_skrzyni + p.m("cofniecie_konca_ramy_mm")

    # ceownik w płaszczyźnie XZ dla prawej podłużnicy, półki do środka (-X)
    ceownik = [(x_zew, z_dol), (x_zew, z_gora), (x_zew - f, z_gora), (x_zew - f, z_gora - tr),
               (x_zew - tr, z_gora - tr), (x_zew - tr, z_dol + tr), (x_zew - f, z_dol + tr), (x_zew - f, z_dol)]
    prawa = g.profil("rama_podluznica_r", ceownik, "y", y_rama_tyl, y_rama_przod)
    lewa = g.lustro_x(g.profil("rama_podluznica_l", ceownik, "y", y_rama_tyl, y_rama_przod))
    wynik += [oznacz(prawa, "rama", "chs"), oznacz(lewa, "rama", "chs")]

    n = int(p.liczba("liczba_poprzeczek_ramy"))
    for i in range(n):
        y = y_rama_tyl + f / 2 + (y_rama_przod - y_rama_tyl - f) * i / (n - 1)
        wynik.append(oznacz(g.prostopadloscian("rama_poprzeczka_%d" % i, (-(x_zew - tr), y - f / 2, z_dol + tr),
                                               (x_zew - tr, y + f / 2, z_gora - tr)), "rama", "chs"))

    # --- osie ------------------------------------------------------------
    rozstaw_p = p.m("rozstaw_kol_przod")
    rozstaw_t = p.m("rozstaw_kol_tyl")
    szer_opony = p.m("szerokosc_przekroju_opony_mm")
    odst_bliz = p.m("odstep_kol_blizniaczych_mm")
    belka_sz, belka_h = p.m_lista("przekroj_osi_przedniej_mm")
    x_belki = rozstaw_p / 2 - szer_opony / 2
    wynik.append(oznacz(g.prostopadloscian("os_przednia", (-x_belki, u.y_os_p - belka_sz / 2, r_kola - belka_h / 2),
                                           (x_belki, u.y_os_p + belka_sz / 2, r_kola + belka_h / 2)), "rama", "chs"))
    r_pochwy = p.m("srednica_pochwy_mostu_mm") / 2
    x_pochwy = rozstaw_t / 2 - odst_bliz / 2 - szer_opony / 2
    wynik.append(oznacz(g.walec("most_pochwa", r_pochwy, 2 * x_pochwy, srodek=(0.0, u.y_os_t, r_kola)), "rama", "chs"))
    r_przekl = p.m("srednica_obudowy_przekladni_glownej_mm") / 2
    wynik.append(oznacz(g.walec("most_przekladnia", r_przekl, 2 * r_przekl * 0.8, srodek=(0.0, u.y_os_t, r_kola),
                                os="y", boki=24), "rama", "chs"))

    # --- resory: pakiet na osi i wieszaki do dolnej półki ramy -------------
    g_resoru = p.m("grubosc_pakietu_resoru_mm")
    s_resoru = p.m("szerokosc_resoru_mm")
    x_resoru = x_zew - f / 2
    for nazwa, y_osi, dlugosc, z_osi_gora in (
            ("przod", u.y_os_p, p.m("dlugosc_resoru_przedniego_mm"), r_kola + belka_h / 2),
            ("tyl", u.y_os_t, p.m("dlugosc_resoru_tylnego_mm"), r_kola + r_pochwy)):
        for sx in (-1, 1):
            x0, x1 = sorted((sx * (x_resoru - s_resoru / 2), sx * (x_resoru + s_resoru / 2)))
            strona = "l" if sx < 0 else "r"
            wynik.append(oznacz(g.prostopadloscian("resor_%s_%s" % (nazwa, strona), (x0, y_osi - dlugosc / 2, z_osi_gora),
                                                   (x1, y_osi + dlugosc / 2, z_osi_gora + g_resoru)), "rama", "chs"))
            for k, y_konca in enumerate((y_osi - dlugosc / 2, y_osi + dlugosc / 2 - s_resoru)):
                wynik.append(oznacz(g.prostopadloscian("resor_%s_%s_wieszak%d" % (nazwa, strona, k),
                                                       (x0, y_konca, z_osi_gora + g_resoru),
                                                       (x1, y_konca + s_resoru, z_dol)), "rama", "chs"))

    # --- zbiornik paliwa (lewa strona) ------------------------------------
    y_zb = sorted(u.y_lista_od_osi_przedniej("wzdluz_mm.zbiornik_paliwa"))
    z_zb = sorted(p.m_lista("wysokosci_mm.zbiornik_paliwa"))
    x_zb = x_zew + p.m("odstep_zbiornika_od_ramy_mm")
    wynik.append(oznacz(g.prostopadloscian("zbiornik_paliwa", (-(x_zb + p.m("glebokosc_zbiornika_paliwa_mm")), y_zb[0], z_zb[0]),
                                           (-x_zb, y_zb[1], z_zb[1])), "rama", "chs"))

    # --- zderzak przedni (na ramie): płaski przód, skośne końce do szerokości kabiny
    z_zd = sorted(p.m_lista("wysokosci_h.zderzak"))
    pz = p.m("szerokosc_plaskiej_czesci_zderzaka_mm") / 2
    pk = p.m("szerokosc_kabiny") / 2
    gl = y_zderzak_przod - y_zderzak_tyl
    naroza = []
    for z in z_zd:
        naroza += [(sx * pz, y_zderzak_przod, z) for sx in (-1, 1)]
        naroza += [(sx * pk, y_zderzak_przod - gl / 2, z) for sx in (-1, 1)]
        naroza += [(sx * pk, y_zderzak_tyl, z) for sx in (-1, 1)]
    zderzak = g.otoczka("zderzak", naroza)

    # reflektory (GRE-193): dwie pary okrągłych lamp w gniazdach zderzaka, z chromowaną
    # obręczą i lekko wypukłym kloszem (przod_kabiny_678.elementy.reflektory)
    el = "przod_kabiny_678.elementy.reflektory."
    r_l = p.m(el + "srednica") / 2
    x_pary, odst, h_osi = p.m(el + "x_srodka_pary"), p.m(el + "odstep_osi_w_parze"), p.m(el + "h_osi")
    wneka, obr = p.m("reflektor_wneka_mm"), p.m("reflektor_obrecz_mm")
    srodki = [(sx * (x_pary + dx * odst / 2), h_osi) for sx in (-1, 1) for dx in (-1, 1)]
    gniazda, lampy, obrecze = [], [], []
    from mathutils import Matrix
    do_y = Matrix.Rotation(1.5707963267948966, 4, "Z")    # oś X brył obrotowych -> oś Y
    for i, (x, z) in enumerate(srodki):
        gniazda.append(g.walec("ciecie_reflektor", r_l + obr * 0.5, 2 * wneka, srodek=(x, y_zderzak_przod, z), os="y", boki=32))
        klosz = g.obrot("klosz_%d" % i, [(0.0, 0.0), (0.0, r_l), (0.006, r_l * 0.97), (0.012, r_l * 0.8), (0.016, r_l * 0.45),
                                         (0.018, 0.0)], boki=32)
        obrecz = g.obrot("obrecz_%d" % i, [(0.0, r_l - 0.004), (0.010, r_l - 0.004), (0.012, r_l + obr * 0.5),
                                            (0.0, r_l + obr * 0.5)], boki=32)
        for o, lista in ((klosz, lampy), (obrecz, obrecze)):
            o.data.transform(Matrix.Translation((x, y_zderzak_przod - wneka + 0.004, z)) @ do_y)
            lista.append(o)
    g.odejmij(zderzak, gniazda)
    wynik.append(oznacz(zderzak, "rama", "chs"))
    wynik.append(oznacz(g.polacz("reflektory", lampy, gladki=True), "lampa", "chs"))
    wynik.append(oznacz(g.polacz("reflektory_obrecze", obrecze), "chrom", "chs"))
    return wynik
