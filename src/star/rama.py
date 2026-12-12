"""Podwozie (GRE-186, szczegóły GRE-194/195): rama, osie z resorami, układ napędowy.

Rama: dwie podłużnice z ceownika (półki do środka) i poprzeczki z ceownika. Oś
przednia to belka dwuteowa z obniżonym środkiem, zwrotnicami i drążkami
kierowniczymi; most tylny to pochwa z obudową przekładni głównej. Resory
półeliptyczne: pakiety piór wygiętych łukiem (strzałka), ucho na końcu pióra
głównego, wieszak z przodu i jarzmo (wahacz) z tyłu, strzemiona na osi, z przodu
amortyzatory teleskopowe, z tyłu odbojniki gumowe na ramie (spec.yaml:
podwozie.zawieszenie_*). Bębny hamulcowe w kołach (spec.yaml: srednica_bebnow_mm).
Silnik i skrzynia biegów pod kabiną, wał napędowy z łożyskiem pośrednim.

Zderzak z reflektorami: zderzak.py; osprzęt (zbiornik, akumulatory, wydech,
błotniki tylne, lampy): osprzet.py.

Czego nie widać na żadnym zdjęciu (spód, strona prawa): kształt silnika i skrzyni,
układ kierowniczy, położenie łożyska wału - najprostsze prawdopodobne bryły (zgadywane).
"""
import math

from mathutils import Matrix

import geometria as g
from uklad import oznacz


def wymiary_ramy(p, u):
    """Wspólne wymiary ramy (używane też przez osprzęt i zderzak)."""
    d = {}
    d["x_zew"] = p.m("rozstaw_podluznic_mm") / 2
    d["h"] = p.m("wysokosc_przekroju_ramy_mm")
    d["f"] = p.m("szerokosc_polki_ramy_mm")
    d["tr"] = p.m("grubosc_scianki_ramy_mm")
    d["z_gora"] = p.m("gora_ramy_mm")
    d["z_dol"] = d["z_gora"] - d["h"]
    d["y_przod"] = u.y_od_osi_przedniej("przednia_sciana_kabiny") - p.m("zachodzenie_zderzaka_pod_kabine_mm")
    d["y_koniec_skrzyni"] = u.y_os_t - p.m("zwis_tylny")
    d["y_tyl"] = d["y_koniec_skrzyni"] + p.m("cofniecie_konca_ramy_mm")
    return d


def resor(nazwa, x_c, y_c, z_spod, dlugosc, szer, n_pior, t_pior, strzalka, skrot):
    """Pakiet piór resoru półeliptycznego (oś wzdłuż Y).

    Pióra wygięte łukiem: środek najniżej (na osi), końce wyżej o `strzalka`.
    Najdłuższe pióro (główne, z uchami) na górze, kolejne krótsze o `skrot` długości.
    z_spod: spód pakietu pod środkiem (na podkładce osi). Zwraca (obiekt, (y, z) końców ucha)."""
    czesci = []
    pol = dlugosc / 2

    def z_luk(y):
        return strzalka * ((y - y_c) / pol) ** 2

    for i in range(n_pior):
        L = dlugosc * (1.0 - skrot * i / max(1, n_pior - 1))
        z_os = z_spod + (n_pior - i - 0.5) * t_pior        # oś pióra pod środkiem
        pkt = [(x_c, y_c + L / 2 * k / 4, z_os + z_luk(y_c + L / 2 * k / 4)) for k in range(-4, 5)]
        czesci.append(g.przeciagnij("pioro", pkt, [(-szer / 2, -t_pior / 2), (szer / 2, -t_pior / 2),
                                                   (szer / 2, t_pior / 2), (-szer / 2, t_pior / 2)]))
    z_gl = z_spod + (n_pior - 0.5) * t_pior + strzalka
    r_ucha = t_pior * 2.2
    konce = []
    for s in (-1, 1):
        yk = y_c + s * pol
        czesci.append(g.walec("ucho", r_ucha, szer, srodek=(x_c, yk, z_gl + r_ucha * 0.6), boki=10))
        konce.append((yk, z_gl + r_ucha * 0.6))
    return g.polacz(nazwa, czesci), konce


def zbuduj(p, u):
    """Zwraca listę obiektów podwozia (część SCS "chs")."""
    wynik = []
    r_kola = u.promien_kola
    d = wymiary_ramy(p, u)
    x_zew, h, f, tr, z_gora, z_dol = d["x_zew"], d["h"], d["f"], d["tr"], d["z_gora"], d["z_dol"]
    y_rama_przod, y_rama_tyl = d["y_przod"], d["y_tyl"]

    def czarne(obj):
        return oznacz(obj, "rama", "chs")

    # --- rama ------------------------------------------------------------
    # ceownik w płaszczyźnie XZ dla prawej podłużnicy, półki do środka (-X)
    ceownik = [(x_zew, z_dol), (x_zew, z_gora), (x_zew - f, z_gora), (x_zew - f, z_gora - tr),
               (x_zew - tr, z_gora - tr), (x_zew - tr, z_dol + tr), (x_zew - f, z_dol + tr), (x_zew - f, z_dol)]
    prawa = g.profil("rama_podluznica_r", ceownik, "y", y_rama_tyl, y_rama_przod)
    lewa = g.lustro_x(g.profil("rama_podluznica_l", ceownik, "y", y_rama_tyl, y_rama_przod))
    wynik += [czarne(prawa), czarne(lewa)]

    # poprzeczki z ceownika (półki do tyłu), z blachami węzłowymi przy podłużnicach
    n = int(p.liczba("liczba_poprzeczek_ramy"))
    hp = h * 0.7
    x_p = x_zew - tr
    poprz = []
    for i in range(n):
        y = y_rama_tyl + f / 2 + (y_rama_przod - y_rama_tyl - f) * i / (n - 1)
        zc = (z_gora + z_dol) / 2
        prof = [(y + f / 2, zc - hp / 2), (y + f / 2, zc + hp / 2), (y - f / 2, zc + hp / 2), (y - f / 2, zc + hp / 2 - tr),
                (y + f / 2 - tr, zc + hp / 2 - tr), (y + f / 2 - tr, zc - hp / 2 + tr), (y - f / 2, zc - hp / 2 + tr),
                (y - f / 2, zc - hp / 2)]
        poprz.append(g.profil("poprzeczka", prof, "x", -x_p, x_p))
        for sx in (-1, 1):
            xa, xb = sorted((sx * (x_zew - f), sx * (x_zew - f - 0.12)))
            poprz.append(g.prostopadloscian("blacha_wezlowa", (xa, y - f / 2 - 0.06, z_dol + tr), (xb, y + f / 2 + 0.06, z_dol + tr + 0.006)))
    wynik.append(czarne(g.polacz("rama_poprzeczki", poprz)))

    # --- oś przednia: belka dwuteowa z obniżonym środkiem ------------------
    rozstaw_p = p.m("rozstaw_kol_przod")
    rozstaw_t = p.m("rozstaw_kol_tyl")
    szer_opony = p.m("szerokosc_przekroju_opony_mm")
    odst_bliz = p.m("odstep_kol_blizniaczych_mm")
    belka_sz, belka_h = p.m_lista("przekroj_osi_przedniej_mm")
    obnizenie = p.m("obnizenie_osi_przedniej_mm")
    x_resoru = x_zew - f / 2
    x_sworznia = rozstaw_p / 2 - p.m("sworzen_od_srodka_kola_mm")
    zc = r_kola
    tf, tw = belka_h * 0.18, belka_sz * 0.3
    dwuteownik = [(-belka_sz / 2, -belka_h / 2), (belka_sz / 2, -belka_h / 2), (belka_sz / 2, -belka_h / 2 + tf),
                  (tw / 2, -belka_h / 2 + tf), (tw / 2, belka_h / 2 - tf), (belka_sz / 2, belka_h / 2 - tf),
                  (belka_sz / 2, belka_h / 2), (-belka_sz / 2, belka_h / 2), (-belka_sz / 2, belka_h / 2 - tf),
                  (-tw / 2, belka_h / 2 - tf), (-tw / 2, -belka_h / 2 + tf), (-belka_sz / 2, -belka_h / 2 + tf)]
    xs = x_resoru
    sciezka = [(-x_sworznia, u.y_os_p, zc), (-xs - 0.06, u.y_os_p, zc), (-xs + 0.22, u.y_os_p, zc - obnizenie),
               (xs - 0.22, u.y_os_p, zc - obnizenie), (xs + 0.06, u.y_os_p, zc), (x_sworznia, u.y_os_p, zc)]
    os_p = [g.przeciagnij("os_belka", sciezka, dwuteownik)]
    for sx in (-1, 1):
        os_p.append(g.prostopadloscian("podkladka_resoru", (sx * xs - 0.06, u.y_os_p - 0.09, zc + belka_h / 2 - 0.002),
                                       (sx * xs + 0.06, u.y_os_p + 0.09, zc + belka_h / 2 + 0.012)))
        # sworzeń zwrotnicy i czop koła
        os_p.append(g.walec("sworzen", 0.045, belka_h * 2.0, srodek=(sx * x_sworznia, u.y_os_p, zc), os="z", boki=12))
        os_p.append(g.walec("czop", 0.05, 0.12, srodek=(sx * (x_sworznia + 0.06), u.y_os_p, zc), boki=12))
    wynik.append(czarne(g.polacz("os_przednia", os_p)))

    # bębny hamulcowe (wewnątrz obręczy, za tarczą koła; widać je przez otwory tarczy)
    r_bebna = p.m("srednica_bebnow_mm") / 2 - 0.01
    bebny = []
    for sx in (-1, 1):
        bebny.append(g.walec("beben_p", r_bebna, 0.13, srodek=(sx * (rozstaw_p / 2 - 0.045), u.y_os_p, r_kola), boki=20))
        bebny.append(g.walec("beben_t", r_bebna, 0.14, srodek=(sx * (rozstaw_t / 2 - odst_bliz / 2 + 0.01), u.y_os_t, r_kola), boki=20))
    wynik.append(czarne(g.polacz("bebny_hamulcowe", bebny)))

    # układ kierowniczy: drążek poprzeczny za osią, ramiona zwrotnic, drążek podłużny do przekładni
    # na lewej podłużnicy (kierownica po lewej)
    kier = []
    z_dr = zc - 0.02
    y_dr = u.y_os_p - 0.16
    for sx in (-1, 1):
        kier.append(g.pret("ramie_zwrotnicy", (sx * x_sworznia, u.y_os_p - 0.02, zc - 0.05), (sx * (x_sworznia - 0.05), y_dr, z_dr), 0.018))
    kier.append(g.pret("drazek_poprzeczny", (-(x_sworznia - 0.05), y_dr, z_dr), (x_sworznia - 0.05, y_dr, z_dr), 0.018))
    y_przekl = u.y_os_p + 0.55
    kier.append(g.prostopadloscian("przekladnia_kier", (-x_zew - 0.13, y_przekl - 0.1, z_dol - 0.02), (-x_zew, y_przekl + 0.1, z_dol + 0.14)))
    kier.append(g.pret("drazek_podluzny", (-x_zew - 0.08, y_przekl - 0.05, z_dol - 0.1), (-(x_sworznia - 0.02), u.y_os_p + 0.18, zc + 0.12), 0.017))
    kier.append(g.pret("ramie_przekladni", (-x_zew - 0.08, y_przekl - 0.02, z_dol + 0.02), (-x_zew - 0.08, y_przekl - 0.05, z_dol - 0.1), 0.02))
    kier.append(g.pret("ramie_gorne_zwrotnicy", (-x_sworznia, u.y_os_p + 0.02, zc + 0.08), (-(x_sworznia - 0.02), u.y_os_p + 0.18, zc + 0.12), 0.018))
    wynik.append(czarne(g.polacz("uklad_kierowniczy", kier)))

    # --- most tylny ------------------------------------------------------
    r_pochwy = p.m("srednica_pochwy_mostu_mm") / 2
    x_pochwy = rozstaw_t / 2 - odst_bliz / 2 - szer_opony / 2
    most = [g.walec("most_pochwa", r_pochwy, 2 * x_pochwy, srodek=(0.0, u.y_os_t, r_kola), boki=20)]
    r_przekl = p.m("srednica_obudowy_przekladni_glownej_mm") / 2
    # obudowa przekładni głównej: gruszka z nosem ku przodowi (oś Y), pokrywa z tyłu
    gruszka = g.obrot("most_przekladnia", [(-0.14, 0.0), (-0.14, r_przekl * 0.75), (-0.08, r_przekl), (0.06, r_przekl),
                                           (0.14, r_przekl * 0.8), (0.24, r_przekl * 0.38), (0.36, r_przekl * 0.3),
                                           (0.36, 0.0)], boki=24, gladki=True)
    gruszka.data.transform(Matrix.Translation((0.0, u.y_os_t, r_kola)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    most.append(gruszka)
    for sx in (-1, 1):   # stożkowe przejścia pochwy do czopów kół
        most.append(g.walec("most_czop", r_pochwy * 0.75, 0.2, srodek=(sx * (x_pochwy + 0.1), u.y_os_t, r_kola), boki=16))
    wynik.append(czarne(g.polacz("most", most, gladki=True)))

    # --- resory -----------------------------------------------------------
    s_resoru = p.m("szerokosc_resoru_mm")
    t_pior = p.m("grubosc_piora_resoru_mm")
    for nazwa, y_osi, dlugosc, n_pior, z_spod in (
            ("przod", u.y_os_p, p.m("dlugosc_resoru_przedniego_mm"), int(p.liczba("liczba_pior_resoru_przedniego")),
             zc + belka_h / 2 + 0.012),
            ("tyl", u.y_os_t, p.m("dlugosc_resoru_tylnego_mm"), int(p.liczba("liczba_pior_resoru_tylnego")),
             r_kola + r_pochwy + 0.012)):
        strzalka = p.m("strzalka_resoru_mm")
        for sx in (-1, 1):
            strona = "l" if sx < 0 else "r"
            x = sx * x_resoru
            pakiet, konce = resor("resor_%s_%s" % (nazwa, strona), x, y_osi, z_spod, dlugosc, s_resoru, n_pior, t_pior,
                                  strzalka, p.liczba("skrot_pior_resoru"))
            czesci = [pakiet]
            # przód resoru: wieszak stały; tył: jarzmo (dwie płytki) zwisające z wieszaka
            (y_t, z_t), (y_p, z_p) = konce
            czesci.append(g.prostopadloscian("wieszak", (x - s_resoru / 2 - 0.012, y_p - 0.05, z_p - 0.02),
                                             (x + s_resoru / 2 + 0.012, y_p + 0.05, z_dol + 0.01)))
            dl_jarzma = p.m("dlugosc_jarzma_resoru_mm")
            for dx in (-1, 1):
                czesci.append(g.pret("jarzmo", (x + dx * (s_resoru / 2 + 0.008), y_t, z_t),
                                     (x + dx * (s_resoru / 2 + 0.008), y_t - 0.03, z_t + dl_jarzma), 0.012, boki=6))
            czesci.append(g.prostopadloscian("wieszak_jarzma", (x - s_resoru / 2 - 0.02, y_t - 0.08, z_t + dl_jarzma - 0.03),
                                             (x + s_resoru / 2 + 0.02, y_t + 0.02, z_dol + 0.01)))
            # strzemiona: płytka pod osią i cztery pręty do podkładki na resorze
            z_pak = z_spod + n_pior * t_pior
            z_pod = (zc - belka_h / 2 if nazwa == "przod" else r_kola - r_pochwy) - 0.02
            czesci.append(g.prostopadloscian("plytka_strzemion", (x - s_resoru / 2 - 0.03, y_osi - 0.08, z_pod - 0.015),
                                             (x + s_resoru / 2 + 0.03, y_osi + 0.08, z_pod)))
            czesci.append(g.prostopadloscian("nakladka_resoru", (x - s_resoru / 2 - 0.005, y_osi - 0.07, z_pak),
                                             (x + s_resoru / 2 + 0.005, y_osi + 0.07, z_pak + 0.02)))
            for dx in (-1, 1):
                for dy in (-1, 1):
                    czesci.append(g.pret("strzemie", (x + dx * (s_resoru / 2 + 0.016), y_osi + dy * 0.06, z_pod - 0.02),
                                         (x + dx * (s_resoru / 2 + 0.016), y_osi + dy * 0.06, z_pak + 0.035), 0.009, boki=6))
            if nazwa == "przod":
                # amortyzator teleskopowy: od osi (przed resorem, od zewnątrz) skośnie do ramy
                xa = x + sx * (s_resoru / 2 + 0.05)
                czesci.append(g.pret("amortyzator_dol", (xa, y_osi + 0.12, zc + 0.02), (xa, y_osi + 0.2, zc + 0.2), 0.03, boki=10))
                czesci.append(g.pret("amortyzator_gora", (xa, y_osi + 0.2, zc + 0.2), (xa, y_osi + 0.27, z_dol + 0.05), 0.022, boki=10))
                czesci.append(g.prostopadloscian("amortyzator_wspornik", (min(xa, sx * x_zew) - 0.01, y_osi + 0.23, z_dol + 0.02),
                                                 (max(xa, sx * x_zew) + 0.01, y_osi + 0.31, z_dol + 0.09)))
            else:
                # odbojnik gumowy (resor dodatkowy) pod ramą nad osią
                czesci.append(g.prostopadloscian("odbojnik", (x - 0.05, y_osi - 0.06, z_dol - 0.07), (x + 0.05, y_osi + 0.06, z_dol)))
            wynik.append(czarne(g.polacz("resor_%s_%s" % (nazwa, strona), czesci)))

    # --- silnik, skrzynia biegów, wał napędowy (pod kabiną, zgadywane) ---------
    x_wn = x_zew - f - 0.02                         # wolna przestrzeń między półkami podłużnic
    sil_y0, sil_y1 = u.y_os_p + p.m("silnik_od_osi_mm"), u.y_os_p + p.m("silnik_od_osi_mm") - p.m("dlugosc_silnika_mm")
    z_miski = p.m("spod_silnika_mm")
    naped = [g.otoczka("silnik", [(sx * x_wn * k, y, z) for sx in (-1, 1) for y in (sil_y0, sil_y1)
                                   for k, z in ((0.55, z_miski), (1.0, z_miski + 0.12), (1.0, z_gora + 0.05))])]
    sk_y1 = sil_y1 - p.m("dlugosc_skrzyni_biegow_mm")
    naped.append(g.otoczka("skrzynia_biegow", [(sx * k, y, z) for sx in (-1, 1) for y, k in ((sil_y1, 0.24), (sk_y1, 0.15))
                                                for z in (z_miski + 0.1, z_gora - 0.02)]))
    z_wal0 = z_miski + 0.2
    y_lozyska = (sk_y1 + u.y_os_t) / 2
    z_loz = (z_wal0 + r_kola) / 2 + 0.03
    y_most = u.y_os_t + 0.36
    naped.append(g.walec("lozysko_posrednie", 0.06, 0.08, srodek=(0.0, y_lozyska, z_loz), os="y", boki=12))
    naped.append(g.prostopadloscian("wspornik_lozyska", (-0.12, y_lozyska - 0.03, z_loz), (0.12, y_lozyska + 0.03, z_dol + 0.02)))
    wynik.append(czarne(g.polacz("silnik_skrzynia", naped)))
    wal = [g.pret("wal_1", (0.0, sk_y1, z_wal0), (0.0, y_lozyska, z_loz), 0.04, boki=10),
           g.pret("wal_2", (0.0, y_lozyska, z_loz), (0.0, y_most, r_kola), 0.045, boki=10)]
    for y, z in ((sk_y1 - 0.02, z_wal0), (y_lozyska - 0.07, z_loz), (y_most + 0.03, r_kola)):
        wal.append(g.walec("przegub", 0.06, 0.06, srodek=(0.0, y, z), os="y", boki=10))
    wynik.append(czarne(g.polacz("wal_napedowy", wal)))
    return wynik
