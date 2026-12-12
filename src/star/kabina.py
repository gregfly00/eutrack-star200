"""Kabina 678: powłoka, przeszklenie i drzwi (GRE-185, rozbudowa GRE-192/193).

Powłoka: otoczka wypukła pierścieni (przekrojów poziomych) w kształcie rzutu kabiny
z góry: płaski bok, ścięte przednie naroża, płaskie czoło. Krawędź czoło - ścięcie
jest ostra (przetłoczenie widoczne na zdjęciach), krawędź ścięcie - bok i tylne
naroża pionowe są zaokrąglone. Powyżej dolnej krawędzi szyby czołowej przód jest
pochylony do tyłu. Dach: łuk poprzeczny (wypukłość) i zaokrąglona krawędź dookoła.
Powłoka jest pogrubiana do środka i przecinana otworami: szyba czołowa, drzwi,
tylne szyby boczne, szyba tylna, nadkola.

Szyba czołowa jest jednoczęściowa i zachodzi na ściany ścięć naroży (gięta), aż do
wąskiego słupka A przy drzwiach (zdjęcia przodu 678). Jej obrys jest prostokątem o
zaokrąglonych narożnikach w "rozwinięciu" przodu: współrzędna sigma biegnie po
obwodzie przodu (czoło, potem ściany ścięć), z - wysokość. Z tego samego obrysu
powstają: otwór w powłoce, szyba i gumowa uszczelka. Model wnętrza kopiuje powłokę
z otworami (wnetrze.py), więc okna wnętrza zawsze zgadzają się z kabiną.

Detale (osłona przodu, lampy, lusterka, wycieraczki, błotniki, klamki, stopnie):
kabina_detale.py. Obiekty detali mają znacznik star_detal = 1 (wnętrze ich nie kopiuje,
obwiednia kabiny do lokatora i kolizji ich nie liczy).

Wymiary: szacunki_ze_zdjecia, przod_kabiny_678 (spec.yaml) i parametry robocze
(sekcje kabina i kabina_678_detale).
"""
import math

import geometria as g
from uklad import oznacz


class Bryla:
    """Wspólne wymiary i funkcje kształtu kabiny (używane też przez detale)."""

    def __init__(self, p, u):
        self.p, self.u = p, u
        self.t = p.m("grubosc_scian_bryly_mm")
        self.b = p.m("szerokosc_kabiny") / 2
        self.c = p.m("sciecie_naroza_poprzecznie")
        self.c_wzdl = p.m("sciecie_naroza_wzdluznie")
        self.B = self.b - self.c                      # połowa płaskiej części czoła
        self.alfa = math.radians(p.liczba("pochylenie_szyby_przedniej_deg"))
        self.y_tyl = u.y_od_osi_przedniej("tylna_sciana_kabiny")
        self.y_przod = u.y_od_osi_przedniej("przednia_sciana_kabiny")
        self.y_bok = self.y_przod - self.c_wzdl         # koniec ścięcia naroża, początek płaskiego boku
        self.y_drzwi_przod = min(u.y_od_osi_przedniej("przednia_krawedz_drzwi"), self.y_bok)
        self.y_drzwi_tyl = u.y_od_osi_przedniej("tylna_krawedz_drzwi")
        self.z_dol = p.m("prog_drzwi")
        self.z_dach = p.m("wysokosc_kabiny")
        self.korona = p.m("wypuklosc_dachu_mm")
        self.R_dach = p.m("zaokraglenie_krawedzi_dachu_mm")
        self.z_kraw = self.z_dach - self.korona       # krawędź dachu przy bokach (koniec zaokrąglenia)
        self.z_szyby_dol, self.z_szyby_gora = sorted(p.m_lista("wysokosci_h.szyba_czolowa"))
        self.z_pas = self.z_szyby_dol                 # od dolnej krawędzi szyby przód jest pochylony
        self.r_tyl = p.m("promien_naroza_tylnego_mm")
        self.r_sciecie = p.m("promien_krawedzi_sciecia_mm")
        # rozwinięcie przodu: nominalna długość ściany ścięcia (na wysokości pasa)
        self.L_nom = math.hypot(self.c, self.c_wzdl)
        self.slupek_a = p.m("slupek_a_na_scieciu_mm")
        self.r_kola = u.promien_kola
        self.r_nadkola = p.m("szczyt_nadkola_przedniego") - self.r_kola

    # --- kształt -------------------------------------------------------------------
    def y_przodu(self, z):
        return self.y_przod - max(0.0, z - self.z_pas) * math.tan(self.alfa)

    def wypuklosc(self, x):
        """Podniesienie dachu nad krawędź boczną (łuk poprzeczny, parabola)."""
        return self.korona * max(0.0, 1.0 - (x / self.b) ** 2)

    def rzut(self, z, wciecie=0.0, promienie=True):
        """Rzut z góry na wysokości z: punkty (x, y) wielokąta przeciwnie do ruchu
        wskazówek zegara, krawędzie odsunięte do środka o `wciecie`, naroża zaokrąglone."""
        yf = self.y_przodu(z)
        b, B, yb, yt = self.b, self.B, self.y_bok, self.y_tyl
        naroza = [(-b, yt), (b, yt), (b, yb), (B, yf), (-B, yf), (-b, yb)]
        r = [self.r_tyl, self.r_tyl, self.r_sciecie, 0.0, 0.0, self.r_sciecie] if promienie else [0.0] * 6
        return _wielokat_zaokraglony(naroza, wciecie, r)

    def na_przod(self, sigma, z):
        """Punkt (x, y) na obwodzie przodu w rozwinięciu i normalna pozioma ściany.

        |sigma| <= B: czoło; dalej ściana ścięcia, mierzona od krawędzi czoła
        (długość skalowana do nominalnej, bo powyżej pasa ściana ścięcia się skraca)."""
        yf = self.y_przodu(z)
        if abs(sigma) <= self.B:
            return (sigma, yf), (0.0, 1.0), 0
        s = 1.0 if sigma > 0 else -1.0
        dx, dy = s * self.c, self.y_bok - yf
        L = math.hypot(dx, dy)
        d = (abs(sigma) - self.B) * L / self.L_nom
        ux, uy = dx / L, dy / L
        n = (s * abs(uy), abs(ux))                     # na zewnątrz: w bok i do przodu
        return (s * self.B + ux * d, yf + uy * d), n, int(s)

    def punkt_przodu(self, sigma, z, odsuniecie=0.0, normalna=None):
        """Punkt 3D w rozwinięciu przodu, odsunięty poziomo wzdłuż normalnej ściany
        (na krawędzi czoło - ścięcie wzdłuż dwusiecznej, tak by obie ściany odsunęły się równo)."""
        (x, y), n, sciana = self.na_przod(sigma, z)
        if normalna is None:
            if abs(abs(sigma) - self.B) < 1e-9:
                (_, _), n2, _ = self.na_przod(math.copysign(self.B + 1e-4, sigma), z)
                bx, by = n2[0], n2[1] + 1.0
                dl = math.hypot(bx, by)
                cos_pol = (bx * 0 + by * 1) / dl
                n = (bx / dl / cos_pol, by / dl / cos_pol)
        else:
            n = normalna
        return (x + n[0] * odsuniecie, y + n[1] * odsuniecie, z)

    def sigma_konca_szyby(self):
        return self.B + self.L_nom - self.slupek_a


def zageszcz(punkty, krok):
    """Zamknięty wielokąt z dodatkowymi punktami co najwyżej co `krok` na każdym boku."""
    wynik = []
    for i in range(len(punkty)):
        (x0, y0), (x1, y1) = punkty[i], punkty[(i + 1) % len(punkty)]
        n = max(1, int(math.ceil(math.hypot(x1 - x0, y1 - y0) / krok)))
        wynik += [(x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n) for j in range(n)]
    return wynik


def _wielokat_zaokraglony(naroza, wciecie, promienie, kroki=5):
    """Wielokąt wypukły (naroża CCW) z krawędziami odsuniętymi do środka i zaokrąglonymi narożami."""
    n = len(naroza)
    linie = []
    for i in range(n):
        (x0, y0), (x1, y1) = naroza[i], naroza[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        dx, dy = (x1 - x0) / L, (y1 - y0) / L
        nx, ny = -dy, dx                                  # do środka (wielokąt CCW)
        linie.append(((x0 + nx * wciecie, y0 + ny * wciecie), (dx, dy)))
    wynik = []
    for i in range(n):
        (pa, da), (pb, db) = linie[i - 1], linie[i]
        # przecięcie prostych pa + s*da i pb + t*db
        det = da[0] * (-db[1]) - da[1] * (-db[0])
        s = ((pb[0] - pa[0]) * (-db[1]) - (pb[1] - pa[1]) * (-db[0])) / det
        V = (pa[0] + da[0] * s, pa[1] + da[1] * s)
        r = max(0.0, promienie[i] - wciecie)
        if r < 1e-4:
            wynik.append(V)
            continue
        cos_phi = -(da[0] * db[0] + da[1] * db[1])      # kąt wewnętrzny między -da i db
        phi = math.acos(max(-1.0, min(1.0, cos_phi)))
        tdl = r / math.tan(phi / 2)
        T1 = (V[0] - da[0] * tdl, V[1] - da[1] * tdl)
        T2 = (V[0] + db[0] * tdl, V[1] + db[1] * tdl)
        dwus = (-da[0] + db[0], -da[1] + db[1])
        dl = math.hypot(*dwus)
        C = (V[0] + dwus[0] / dl * r / math.sin(phi / 2), V[1] + dwus[1] / dl * r / math.sin(phi / 2))
        a1 = math.atan2(T1[1] - C[1], T1[0] - C[0])
        a2 = math.atan2(T2[1] - C[1], T2[0] - C[0])
        while a2 < a1:
            a2 += 2 * math.pi
        for k in range(kroki + 1):
            a = a1 + (a2 - a1) * k / kroki
            wynik.append((C[0] + r * math.cos(a), C[1] + r * math.sin(a)))
    return wynik


# --- obrys szyby czołowej w rozwinięciu przodu ------------------------------------
def obrys_szyby(k, poszerzenie, kroki=6):
    """Pętla (sigma, z) obrysu szyby czołowej poszerzonego o `poszerzenie` (m, ujemne = zwężenie).

    Zwraca (pętla, indeksy punktów na krawędziach czoło - ścięcie: dół lewy, dół prawy,
    góra prawa, góra lewa). Każdy odcinek pętli leży w całości na jednej ścianie."""
    S = k.sigma_konca_szyby() + poszerzenie
    z0, z1 = k.z_szyby_dol - poszerzenie, k.z_szyby_gora + poszerzenie
    r = max(0.005, k.p.m("promien_narozy_szyby_czolowej_mm") + poszerzenie)
    B = k.B

    def luk(cs, cz, a0):
        return [(cs + r * math.cos(math.radians(a0 + 90.0 * i / kroki)),
                 cz + r * math.sin(math.radians(a0 + 90.0 * i / kroki))) for i in range(kroki + 1)]

    petla = [(-B, z0), (B, z0)]
    petla += luk(S - r, z0 + r, -90.0) + luk(S - r, z1 - r, 0.0)
    petla += [(B, z1), (-B, z1)]
    petla += luk(-S + r, z1 - r, 90.0) + luk(-S + r, z0 + r, 180.0)
    i_bl, i_br = 0, 1
    i_gp = 2 + 2 * (kroki + 1)
    return petla, (i_bl, i_br, i_gp, i_gp + 1)


def _przytnij(wielokat, s0, s1):
    """Wielokąt (sigma, z) przycięty do pasa s0 <= sigma <= s1 (Sutherland-Hodgman)."""
    def ciecie(pkt, wewn, przec):
        wynik = []
        for i in range(len(pkt)):
            a, b = pkt[i - 1], pkt[i]
            if wewn(b):
                if not wewn(a):
                    wynik.append(przec(a, b))
                wynik.append(b)
            elif wewn(a):
                wynik.append(przec(a, b))
        return wynik

    def przec_s(s):
        return lambda a, b: (s, a[1] + (b[1] - a[1]) * (s - a[0]) / (b[0] - a[0]))
    w = ciecie(wielokat, lambda q: q[0] >= s0, przec_s(s0))
    return ciecie(w, lambda q: q[0] <= s1, przec_s(s1))


def narzedzia_szyby_czolowej(k, poszerzenie=0.0):
    """Bryły do wycięcia otworu szyby czołowej: po jednej na ścianę (lewe ścięcie, czoło,
    prawe ścięcie), każda odsuwana wzdłuż normalnej własnej ściany, z zakładką przez krawędź."""
    petla, _ = obrys_szyby(k, poszerzenie)
    gesta = []
    for i in range(len(petla)):  # dodatkowe punkty na długich odcinkach (pochylenie, skrót ścięcia)
        a, b = petla[i], petla[(i + 1) % len(petla)]
        for j in range(4):
            gesta.append((a[0] + (b[0] - a[0]) * j / 4, a[1] + (b[1] - a[1]) * j / 4))
    zak = 0.02
    wynik = []
    for nazwa, s0, s1, sig in (("l", -10.0, -k.B + zak, -1.0), ("c", -k.B - zak, k.B + zak, 0.0),
                               ("p", k.B - zak, 10.0, 1.0)):
        kawalek = _przytnij(gesta, s0, s1)
        if len(kawalek) < 3:
            continue
        n = k.na_przod(sig * (k.B + 0.05), k.z_szyby_dol)[1] if sig else (0.0, 1.0)
        pkt = []
        for s, z in kawalek:
            pkt.append(k.punkt_przodu(s, z, 0.12, n))
            pkt.append(k.punkt_przodu(s, z, -0.25, n))
        wynik.append(g.otoczka("ciecie_szyba_" + nazwa, pkt))
    return wynik


def szyba_czolowa(k, nazwa, odsuniecie, grubosc):
    """Gięta szyba czołowa (trzy płaskie części) jako cienka bryła."""
    petla, (i_bl, i_br, i_gp, i_gl) = obrys_szyby(k, k.p.m("zakladka_szyby_mm"))
    n = len(petla)
    srodek = [i_bl, i_br, i_gp, i_gl]
    prawa = list(range(i_br, i_gp + 1))
    lewa = list(range(i_gl, n)) + [i_bl]
    wielokaty = []
    for idx in (lewa, srodek, prawa):
        wielokaty.append([k.punkt_przodu(*petla[i], odsuniecie) for i in idx])
    obj = g.z_wielokatow(nazwa, wielokaty)
    return g.pogrub(obj, grubosc, 0.0)


def uszczelka_szyby(k, nazwa):
    """Gumowa uszczelka dookoła otworu szyby czołowej (pierścień na powierzchni)."""
    w_zew = k.p.m("uszczelka_szyby_szerokosc_mm")
    w_wew = k.p.m("zakladka_szyby_mm") * 0.6
    zew, _ = obrys_szyby(k, w_zew)
    wew, _ = obrys_szyby(k, -w_wew)
    przod, tyl = 0.004, -0.6 * k.t
    return g.pierscien_bryla(
        nazwa,
        ([k.punkt_przodu(s, z, przod) for s, z in wew], [k.punkt_przodu(s, z, tyl) for s, z in wew]),
        ([k.punkt_przodu(s, z, przod * 0.5) for s, z in zew], [k.punkt_przodu(s, z, tyl) for s, z in zew]))


# --- powłoka ---------------------------------------------------------------------
def _powloka(k):
    """Bryła wypukła kabiny (przed pogrubieniem i otworami)."""
    punkty = []
    z_luk = k.z_kraw - k.R_dach
    for z in (k.z_dol, k.z_pas):
        punkty += [(x, y, z) for x, y in k.rzut(z)]
    kroki = 6
    for i in range(kroki + 1):
        th = math.radians(90.0 * i / kroki)
        d = k.R_dach * (1 - math.cos(th))
        z = z_luk + k.R_dach * math.sin(th)
        for x, y in zageszcz(k.rzut(z, d), 0.12):
            # łuk dachu podnosi zaokrągloną krawędź (najmniej przy bokach)
            punkty.append((x, y, z + (k.wypuklosc(x) * math.sin(th) ** 0.5 if i else 0.0)))
    return g.otoczka("kabina_powloka", punkty, gladki=True)


def zbuduj(p, u):
    """Zwraca listę obiektów kabiny (część SCS "cab")."""
    k = Bryla(p, u)
    t, b = k.t, k.b

    powloka = _powloka(k)
    g.powloka(powloka, t)

    x_wew = p.m("rozstaw_kol_przod") / 2 - p.m("szerokosc_przekroju_opony_mm") / 2 - p.m("luz_nadkola_boczny_mm")
    z_polka = k.r_kola + k.r_nadkola                   # szczyt nadkola = spód półki błotnika

    def nadkole():
        """Narzędzia cięcia nadkola: walec nad kołem i (GRE-194) wnęka za kołem pod
        poziomą półką błotnika aż do tylnej ściany kabiny - na zdjęciach nr 6 i szarej
        wywrotki za kołem przednim nie ma blachy kabiny, tylko ciemna wnęka pod błotnikiem."""
        narz = [g.walec("ciecie_nadkole", k.r_nadkola, 2 * b + 0.2, srodek=(0.0, u.y_os_p, k.r_kola), boki=48)]
        for sx in (-1, 1):
            x0, x1 = sorted((sx * x_wew, sx * (b + 0.1)))
            narz.append(g.prostopadloscian("ciecie_wneka", (x0, k.y_tyl - 0.2, k.z_dol - 0.1), (x1, u.y_os_p, z_polka)))
        return narz

    ciecia = nadkole() + narzedzia_szyby_czolowej(k)

    # otwory drzwi
    ramka = p.m("ramka_szyby_drzwi_mm")
    z_okno = (p.m("dolna_krawedz_szyby_bocznej"), p.m("gorna_krawedz_szyby_bocznej"))
    z_drzwi_gora = z_okno[1] + p.m("ramka_szyby_drzwi_gora_mm")
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (b - 0.25), sx * (b + 0.10)))
        ciecia.append(g.prostopadloscian("ciecie_drzwi", (x0, k.y_drzwi_tyl, k.z_dol - 0.10),
                                         (x1, k.y_drzwi_przod, z_drzwi_gora)))

    # tylne szyby boczne (za drzwiami)
    r_ok = p.m("promien_narozy_szyb_bocznych_mm")
    y_sb0 = k.y_drzwi_tyl - p.m("szyba_boczna_tylna_odstep_mm") - p.m("szyba_boczna_tylna_szerokosc_mm")
    y_sb1 = k.y_drzwi_tyl - p.m("szyba_boczna_tylna_odstep_mm")
    obrys_sb = g.prostokat_zaokraglony(y_sb0, y_sb1, z_okno[0], z_okno[1], r_ok)
    for sx in (-1, 1):
        ciecia.append(g.profil("ciecie_szyba_bt", obrys_sb, "x", sx * (b - 0.25), sx * (b + 0.10)))

    # szyba tylna
    tw = p.m("tylna_szyba_szerokosc_mm") / 2
    z_tw = p.m("tylna_szyba_dolna_krawedz_mm")
    h_tw = p.m("tylna_szyba_wysokosc_mm")
    obrys_t = g.prostokat_zaokraglony(-tw, tw, z_tw, z_tw + h_tw, p.m("promien_narozy_szyby_tylnej_mm"))
    ciecia.append(g.profil("ciecie_szyba_t", obrys_t, "y", k.y_tyl - 0.10, k.y_tyl + 0.25))
    g.odejmij(powloka, ciecia)
    wynik = [oznacz(powloka, "lakier_kabiny", "cab")]

    # --- drzwi: płyty w otworach, z szybą ----------------------------------------
    szcz = p.m("szczelina_drzwi_mm")
    y_okno = (k.y_drzwi_tyl + ramka, k.y_drzwi_przod - p.m("ramka_szyby_drzwi_przod_mm"))
    obrys_okna = g.prostokat_zaokraglony(y_okno[0], y_okno[1], z_okno[0], z_okno[1], r_ok)
    zak = p.m("zakladka_szyby_mm")
    obrys_szyby_d = g.prostokat_zaokraglony(y_okno[0] - zak, y_okno[1] + zak, z_okno[0] - zak, z_okno[1] + zak, r_ok + zak)
    obrys_szyby_bt = g.prostokat_zaokraglony(y_sb0 - zak, y_sb1 + zak, z_okno[0] - zak, z_okno[1] + zak, r_ok + zak)
    for strona, sx in (("l", -1), ("r", 1)):
        x0, x1 = sorted((sx * (b - t), sx * b))
        drzwi = g.prostopadloscian("drzwi_" + strona, (x0, k.y_drzwi_tyl + szcz, k.z_dol),
                                   (x1, k.y_drzwi_przod - szcz, z_drzwi_gora - szcz))
        okno = g.profil("ciecie_okno", obrys_okna, "x", sx * (b - 0.2), sx * (b + 0.1))
        g.odejmij(drzwi, nadkole() + [okno])
        wynik.append(oznacz(drzwi, "lakier_kabiny", "cab"))
        xs0, xs1 = sorted((sx * (b - 0.6 * t), sx * (b - 0.4 * t)))
        wynik.append(oznacz(g.profil("szyba_drzwi_" + strona, obrys_szyby_d, "x", xs0, xs1), "szyba", "cab"))
        wynik.append(oznacz(g.profil("szyba_boczna_tylna_" + strona, obrys_szyby_bt, "x", xs0, xs1), "szyba", "cab"))

    # --- szyby przednia i tylna --------------------------------------------------
    wynik.append(oznacz(szyba_czolowa(k, "szyba_przednia_0", -0.5 * t, 0.2 * t), "szyba", "cab"))
    obrys_tg = g.prostokat_zaokraglony(-tw - zak, tw + zak, z_tw - zak, z_tw + h_tw + zak,
                                       p.m("promien_narozy_szyby_tylnej_mm") + zak)
    wynik.append(oznacz(g.profil("szyba_tylna", obrys_tg, "y", k.y_tyl + 0.4 * t, k.y_tyl + 0.6 * t), "szyba", "cab"))
    usz = uszczelka_szyby(k, "uszczelka_szyby_przedniej")
    usz["star_detal"] = 1
    wynik.append(oznacz(usz, "guma_czarna", "cab"))

    # --- podłoga kabiny ----------------------------------------------------------
    z_podl = p.m("podloga_kabiny_mm")
    podloga = g.prostopadloscian("kabina_podloga", (-(b - t), k.y_tyl + t, z_podl - t), (b - t, k.y_przodu(z_podl) - t, z_podl))
    g.odejmij(podloga, nadkole())
    wynik.append(oznacz(podloga, "wnetrze", "cab"))

    # --- nadkola: łuk nad kołem i ścianka wewnętrzna ------------------------------
    srodek = (0.0, u.y_os_p, k.r_kola)
    r_n = k.r_nadkola
    for strona, sx in (("l", -1), ("r", 1)):
        luk = g.obrot("nadkole_luk_" + strona, [(x_wew, r_n), (b - t, r_n), (b - t, r_n + t),
                                               (x_wew, r_n + t)], srodek=srodek, boki=48, kat=180.0, gladki=False)
        sciana = g.obrot("nadkole_sciana_" + strona, [(x_wew - t, 0.0), (x_wew, 0.0), (x_wew, r_n + t),
                                                     (x_wew - t, r_n + t)], srodek=srodek, boki=48, kat=180.0,
                         gladki=False)
        # wnęka za kołem: ścianka wewnętrzna i strop pod półką błotnika do tylnej ściany
        wneka = g.polacz("nadkole_wneka_" + strona, [
            g.prostopadloscian("wneka_sciana", (x_wew - t, k.y_tyl + t, k.z_dol), (x_wew, u.y_os_p, z_polka + t)),
            g.prostopadloscian("wneka_strop", (x_wew - t, k.y_tyl + t, z_polka), (b - t, u.y_os_p, z_polka + t)),
            g.prostopadloscian("wneka_tyl", (x_wew - t, k.y_tyl, k.z_dol), (b - t, k.y_tyl + t, z_polka + t))])
        for o in (luk, sciana, wneka):
            if sx < 0:
                o = g.lustro_x(o)
            wynik.append(oznacz(o, "rama", "cab"))

    import kabina_detale
    wynik += kabina_detale.zbuduj(p, u, k)
    return wynik
