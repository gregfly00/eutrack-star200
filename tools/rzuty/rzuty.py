"""Rzuty kontrolne Stara 200 (kabina 678) rysowane wyłącznie z data/spec.yaml.

Dwa rzuty ortogonalne w skali: bok (s = mm za osią przednią, H = mm nad jezdnią)
i przód kabiny 678 (x = mm od osi symetrii, h = mm nad jezdnią).
Każda liczba pochodzi ze spec.yaml; gdy brakuje wartości potrzebnej do elementu,
element jest pomijany, a powód trafia na listę braków (wydruk i braki.txt).

Użycie:
    python3 tools/rzuty/rzuty.py [--spec data/spec.yaml] [--out build/rzuty]

Wyniki: bok.png, bok.svg, przod.png, przod.svg, braki.txt.
Moduł jest też używany przez nakladka.py (funkcje scena_bok i scena_przod).
"""
import argparse
import math
import os
import re
import sys

import yaml

FONT_TTF = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]


# ---------------------------------------------------------------- dane

class Dane:
    """Dostęp do spec.yaml po ścieżce; brak wartości trafia na listę braków."""

    def __init__(self, sciezka):
        with open(sciezka, encoding="utf-8") as f:
            self.spec = yaml.safe_load(f)
        self.braki = []

    def brak(self, opis):
        if opis not in self.braki:
            self.braki.append(opis)

    def get(self, sciezka, opis=None):
        """Zwraca `wartosc` (lub sam węzeł, gdy nie ma pola wartosc); None, gdy brak."""
        wezel = self.spec
        for klucz in sciezka.split("."):
            if not isinstance(wezel, dict) or klucz not in wezel:
                self.brak("%s: brak w spec.yaml" % (opis or sciezka))
                return None
            wezel = wezel[klucz]
        if isinstance(wezel, dict) and "wartosc" in wezel:
            wezel = wezel["wartosc"]
        if wezel is None:
            self.brak("%s: wartość null w spec.yaml" % (opis or sciezka))
        return wezel


# ---------------------------------------------------------------- scena

class Scena:
    """Lista prymitywów we współrzędnych świata (poziomo, pionowo) w mm."""

    def __init__(self, tytul):
        self.tytul = tytul
        self.prym = []   # ("linia", pts, zamk, kolor, grub, kreska) | ("kolo", c, r, kolor, grub) | ("tekst", p, s, kolor)
        self.wymiary = []  # (p1, p2, odsuniecie, tekst, kierunek) tylko w rzucie ortogonalnym

    def linia(self, pts, kolor="#222222", grub=2, zamk=False, kreska=False):
        self.prym.append(("linia", list(pts), zamk, kolor, grub, kreska))

    def prost(self, x1, y1, x2, y2, **kw):
        self.linia([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], zamk=True, **kw)

    def kolo(self, c, r, kolor="#222222", grub=2):
        self.prym.append(("kolo", c, r, kolor, grub))

    def tekst(self, p, s, kolor="#555555"):
        self.prym.append(("tekst", p, s, kolor))

    def wymiar(self, p1, p2, odsuniecie, tekst, kierunek):
        self.wymiary.append((p1, p2, odsuniecie, tekst, kierunek))


def _przedzial(d, sciezka):
    """Wartość typu [dół, góra]; None gdy brak."""
    v = d.get(sciezka)
    if isinstance(v, (list, tuple)) and len(v) == 2:
        return v
    if v is not None:
        d.brak("%s: oczekiwano przedziału [od, do]" % sciezka)
    return None


# ---------------------------------------------------------------- rzut boczny

def scena_bok(d, promien_srodka=None):
    """Bok: s = mm za osią przednią (ujemne = przed osią), H = mm nad jezdnią.

    promien_srodka: wysokość środków kół; domyślnie połowa średnicy opony ze spec.
    (spec nie podaje promienia pod obciążeniem; nakladka.py podaje tu wartość
    z kalibracji zdjęcia).
    """
    sc = Scena("Star 200 skrzyniowy, kabina 678 - rzut boczny (z spec.yaml)")
    L = "szacunki_ze_zdjecia.wzdluz_mm."
    W = "szacunki_ze_zdjecia.wysokosci_mm."
    rozstaw = d.get("wymiary_mm.rozstaw_osi")
    sred = d.get("kola.srednica_zewnetrzna_opony_mm")
    przod_sciana = d.get(L + "przednia_sciana_kabiny")
    tyl_kabiny = d.get(L + "tylna_sciana_kabiny")
    drzwi_p = d.get(L + "przednia_krawedz_drzwi")
    drzwi_t = d.get(L + "tylna_krawedz_drzwi")
    zderzak_x = d.get(L + "przod_zderzaka")
    skrz_p = d.get(L + "przod_skrzyni")
    skrz_k = d.get(L + "koniec_skrzyni")
    zb_s = d.get(L + "zbiornik_paliwa")
    dach = d.get(W + "dach_kabiny")
    okno_g = d.get(W + "gorna_krawedz_szyby_bocznej")
    okno_d = d.get(W + "dolna_krawedz_szyby_bocznej")
    nadkole = d.get(W + "szczyt_nadkola_przedniego")
    zd_g = d.get(W + "zderzak_gora")
    zd_d = d.get(W + "zderzak_dol")
    prog = d.get(W + "prog_drzwi")
    burta_g = d.get(W + "gora_burty")
    podloga = d.get(W + "podloga_skrzyni")
    spod = d.get(W + "spod_skrzyni")
    zb_h = d.get(W + "zbiornik_paliwa")
    lip = d.get("przod_kabiny_678.wysokosci_h.przednia_krawedz_dachu")
    d.get("wymiary_mm.wysokosc_ramy", "rama (linia ramy)")
    d.brak("rama: wysokosc_ramy = null, linii ramy nie rysuję (rysuję tylko spód skrzyni)")
    d.brak("tylna szyba boczna (za drzwiami, od tylnej krawędzi drzwi do ściany kabiny): brak wymiarów w spec")
    d.brak("tylne nadkole i błotnik tylny: brak wymiarów w spec")
    d.brak("burty: spec podaje tylko wysokość burt (podłoga-góra burty), bez podziału na listwy ani położenia słupków")
    d.brak("dolna krawędź przodu kabiny poniżej zderzaka: brak w spec (kabina rysowana od progu drzwi)")
    d.brak("zawieszenie, osie, zwisy pod ramą: brak w spec")

    hc = promien_srodka if promien_srodka is not None else (sred / 2.0 if sred else None)
    kol = "#1f3a93"
    kab = "#c0392b"
    skr = "#7a6a1e"
    pal = "#555555"
    # koła
    if sred and rozstaw and hc is not None:
        felga = None
        m = re.search(r"-(\d+)\s*$", str(d.get("kola.ogumienie") or ""))
        if m:
            felga = int(m.group(1)) * 25.4   # średnica obręczy w calach z oznaczenia opony
        for s in (0.0, float(rozstaw)):
            sc.kolo((s, hc), sred / 2.0, kol, 3)
            if felga:
                sc.kolo((s, hc), felga / 2.0, kol, 1)
            sc.kolo((s, hc), 40, kol, 1)
        if nadkole:
            # łuk nadkola przedniego: współśrodkowy z kołem, szczyt na wysokości z pomiaru
            rn = nadkole - hc
            n = 40
            pts = [(rn * math.cos(math.radians(a)), hc + rn * math.sin(math.radians(a)))
                   for a in [15 + 150.0 * i / n for i in range(n + 1)]]
            sc.linia(pts, kab, 2)
    # kabina
    if None not in (przod_sciana, tyl_kabiny, dach, prog, lip):
        sc.linia([(przod_sciana, prog), (przod_sciana, lip), (przod_sciana, dach),
                  (tyl_kabiny, dach), (tyl_kabiny, prog)], kab, 3)
        sc.linia([(przod_sciana, prog), (tyl_kabiny, prog)], kab, 2)
        sc.tekst((przod_sciana + 20, dach + 25), "dach %d" % dach)
    if None not in (drzwi_p, drzwi_t, prog, okno_g):
        sc.linia([(drzwi_p, prog), (drzwi_p, okno_g), (drzwi_t, okno_g), (drzwi_t, prog)], kab, 2, zamk=True)
        if okno_d is not None:
            sc.prost(drzwi_p + 60, okno_d, drzwi_t - 60, okno_g - 0, kolor=kab, grub=2)
            d.brak("szyba boczna w drzwiach: poziome marginesy 60 mm to założenie rysunkowe (spec daje tylko wysokości)")
    # zderzak
    if None not in (zderzak_x, przod_sciana, zd_d, zd_g):
        sc.prost(zderzak_x, zd_d, przod_sciana, zd_g, kolor="#444444", grub=3)
        sc.tekst((zderzak_x - 40, zd_g + 30), "zderzak")
    # skrzynia ładunkowa
    if None not in (skrz_p, skrz_k, spod, burta_g, podloga):
        sc.prost(skrz_p, spod, skrz_k, burta_g, kolor=skr, grub=3)
        sc.linia([(skrz_p, podloga), (skrz_k, podloga)], skr, 2)
        sc.tekst((skrz_p + 200, burta_g + 30), "burta %d-%d" % (podloga, burta_g))
    # zbiornik paliwa
    if zb_s and zb_h:
        sc.prost(zb_s[0], zb_h[0], zb_s[1], zb_h[1], kolor=pal, grub=2)
        sc.tekst((zb_s[0] + 100, zb_h[0] - 80), "zbiornik")
    # wymiary
    base = -150
    if rozstaw:
        sc.wymiar((0, 0), (rozstaw, 0), -260, "rozstaw osi %d" % rozstaw, "x")
    if zderzak_x is not None and skrz_k is not None:
        sc.wymiar((zderzak_x, 0), (skrz_k, 0), -520, "długość %d (od zderzaka do końca skrzyni)" % (skrz_k - zderzak_x), "x")
    if skrz_p is not None and skrz_k is not None and burta_g:
        sc.wymiar((skrz_p, burta_g), (skrz_k, burta_g), 260, "skrzynia %d (zewn.)" % (skrz_k - skrz_p), "x")
    if dach:
        sc.wymiar((przod_sciana if przod_sciana is not None else 0, 0), (przod_sciana if przod_sciana is not None else 0, dach),
                  -300, "dach %d" % dach, "y")
    if sred:
        sc.wymiar((0, hc - sred / 2.0), (0, hc + sred / 2.0), 520, "opona Ø%d" % sred, "y")
    if podloga:
        sc.wymiar((skrz_k if skrz_k else 0, 0), (skrz_k if skrz_k else 0, podloga), 250, "podłoga %d" % podloga, "y")
    return sc


# ---------------------------------------------------------------- rzut z przodu

def scena_przod(d):
    """Przód kabiny 678: x = mm od osi symetrii (dodatnie ku prawej stronie rysunku), h = mm nad jezdnią."""
    sc = Scena("Star 200, kabina 678 - widok z przodu (z spec.yaml)")
    B = "przod_kabiny_678.bryla."
    Hh = "przod_kabiny_678.wysokosci_h."
    E = "przod_kabiny_678.elementy."
    szer = d.get(B + "szerokosc_kabiny")
    plaska = d.get(B + "plaska_czesc_przodu_szerokosc")
    sciecie = d.get(B + "sciecie_naroza_poprzecznie")
    zder = _przedzial(d, Hh + "zderzak")
    p_dol = _przedzial(d, Hh + "panel_dolny_z_wlotami")
    p_sr = _przedzial(d, Hh + "panel_srodkowy")
    pas = _przedzial(d, Hh + "pas_pod_szyba")
    szyba = _przedzial(d, Hh + "szyba_czolowa")
    lip = d.get(Hh + "przednia_krawedz_dachu")
    dach = d.get("wymiary_mm.wysokosc_kabiny")
    znak = d.get(E + "znak_firmowy")
    napis = d.get(E + "napis")
    wl_g = d.get(E + "wloty_gorne")
    wl_b = d.get(E + "wloty_boczne")
    wl_d = d.get(E + "wloty_dolne")
    kier = d.get(E + "kierunkowskazy")
    refl = d.get(E + "reflektory")
    zdr = d.get(E + "zderzak")
    d.get(E + "lampy_obrysowe.uwagi")
    d.brak("lampy obrysowe przy narożach dachu: położenie niezmierzone (spec: uwagi bez liczb), pominięte")
    d.brak("szyba czołowa: spec podaje tylko wysokości (1750-2245), brak szerokości i kształtu; rysuję same znaczniki wysokości po lewej")
    d.brak("słupki A, wycieraczki, lusterka: brak w spec")
    d.brak("skosy końców zderzaka: spec mówi tylko o skośnych końcach, bez wymiaru; zderzak rysowany jako prostokąt")
    d.brak("dolna krawędź kabiny pod zderzakiem i koła: brak w spec (koła nie rysowane)")
    d.brak("kierunkowskaz: położenie poprzeczne wyliczone ze ściany ścięcia (335 mm) rzutowanej na ścięcie poprzeczne 265 mm")
    K = "#c0392b"
    G = "#444444"
    T = "#1f3a93"
    if szer and plaska and sciecie and p_dol and lip:
        w2, f2 = szer / 2.0, plaska / 2.0
        dol = p_dol[0]
        # obrys kabiny: od górnej krawędzi zderzaka do przedniej krawędzi dachu
        sc.linia([(-w2, dol), (-w2, lip), (w2, lip), (w2, dol)], K, 3)
        if dach:
            sc.linia([(-f2, lip), (-f2, dach), (f2, dach), (f2, lip)], K, 1, kreska=True)
            sc.tekst((f2 + 20, dach), "dach %d" % dach)
        # szwy ścięcia naroży (płaska część przodu)
        sc.linia([(-f2, dol), (-f2, lip)], K, 2)
        sc.linia([(f2, dol), (f2, lip)], K, 2)
        if abs(w2 - f2 - sciecie) > 15:
            d.brak("niespójność: szerokość kabiny/2 - płaska/2 = %.0f, ścięcie poprzeczne = %.0f" % (w2 - f2, sciecie))
        # poziome linie podziału płaskiej części
        for h in {p_dol[1], p_sr[0] if p_sr else None, p_sr[1] if p_sr else None, pas[1] if pas else None}:
            if h:
                sc.linia([(-f2, h), (f2, h)], K, 1)
        if p_sr:
            sc.tekst((-f2 + 15, p_sr[1] - 55), "panel środkowy %d-%d" % tuple(p_sr))
        if pas:
            sc.tekst((-f2 + 15, pas[1] - 55), "pas pod szybą %d-%d" % tuple(pas))
    # znaczniki wysokości szyby czołowej
    if szyba and szer:
        for h in szyba:
            sc.linia([(-szer / 2.0 - 80, h), (-szer / 2.0 - 10, h)], T, 2)
        sc.linia([(-szer / 2.0 - 45, szyba[0]), (-szer / 2.0 - 45, szyba[1])], T, 1, kreska=True)
        sc.tekst((-szer / 2.0 - 380, szyba[1] - 30), "szyba %d-%d" % tuple(szyba), T)
    # zderzak
    if zder and zdr:
        zf = zdr["plaska_czesc_szerokosc"] / 2.0
        sc.prost(-zf, zder[0], zf, zder[1], kolor=G, grub=3)
        sc.tekst((-zf + 15, zder[0] - 55), "zderzak %d-%d, płaska część %d" % (zder[0], zder[1], zdr["plaska_czesc_szerokosc"]))
    # reflektory
    if refl and zder:
        r = refl["srednica"] / 2.0
        for znak_x in (-1, 1):
            for dx in (-1, 1):
                x = znak_x * refl["x_srodka_pary"] + dx * refl["odstep_osi_w_parze"] / 2.0
                sc.kolo((x, refl["h_osi"]), r, T, 2)
    # wloty dolne
    if wl_d:
        a, b = wl_d["h"]
        sc.prost(-wl_d["szerokosc"] / 2.0, a, wl_d["szerokosc"] / 2.0, b, kolor=G, grub=2)
        n = 7
        for i in range(1, n):
            y = a + (b - a) * i / n
            sc.linia([(-wl_d["szerokosc"] / 2.0, y), (wl_d["szerokosc"] / 2.0, y)], G, 1)
        d.brak("liczba i podział szczelin wlotów dolnych i górnych: brak w spec, rysuję 6 i 3 poziome kreski poglądowo")
    # wloty górne i boczne
    if wl_g:
        a, b = wl_g["h"]
        sc.prost(-wl_g["szerokosc"] / 2.0, a, wl_g["szerokosc"] / 2.0, b, kolor=G, grub=2)
        for i in (1, 2):
            y = a + (b - a) * i / 3.0
            sc.linia([(-wl_g["szerokosc"] / 2.0, y), (wl_g["szerokosc"] / 2.0, y)], G, 1)
    if wl_b:
        x1, x2 = wl_b["x"]
        a, b = wl_b["h"]
        for sg in (-1, 1):
            sc.prost(sg * x1, a, sg * x2, b, kolor=G, grub=2)
    # napis, znak
    if napis:
        sc.prost(-napis["szerokosc"] / 2.0, napis["h"][0], napis["szerokosc"] / 2.0, napis["h"][1], kolor=T, grub=2)
        sc.tekst((-300, napis["h"][1] + 15), "S T A R", T)
    if znak:
        sc.kolo((znak["x"], znak["h"]), znak["srednica"] / 2.0, T, 2)
    # kierunkowskazy: ściana ścięcia ma 335 mm, jej rzut poprzeczny to ścięcie 265 mm
    if kier and szer and plaska and sciecie and "sciana_sciecia_szerokosc" in d.spec["przod_kabiny_678"]["bryla"]:
        sciana = d.get(B + "sciana_sciecia_szerokosc")
        rzut = kier["dlugosc"] * sciecie / sciana
        xc = plaska / 2.0 + sciecie / 2.0
        for sg in (-1, 1):
            sc.prost(sg * (xc - rzut / 2.0), kier["h"][0], sg * (xc + rzut / 2.0), kier["h"][1], kolor=T, grub=2)
    # wymiary
    if szer and dol:
        sc.wymiar((-szer / 2.0, 0), (szer / 2.0, 0), -230, "szerokość kabiny %d" % szer, "x")
    if plaska:
        sc.wymiar((-plaska / 2.0, lip + 0 if lip else 2300), (plaska / 2.0, lip if lip else 2300), 230, "płaska część %d" % plaska, "x")
    if zdr:
        sc.wymiar((-zdr["plaska_czesc_szerokosc"] / 2.0, 600), (zdr["plaska_czesc_szerokosc"] / 2.0, 600), -120, "zderzak %d" % zdr["plaska_czesc_szerokosc"], "x")
    if lip and szer:
        sc.wymiar((szer / 2.0, 0), (szer / 2.0, lip), 260, "przednia krawędź dachu %d" % lip, "y")
    return sc


# ---------------------------------------------------------------- render

def _font(rozm):
    from PIL import ImageFont
    for p in FONT_TTF:
        if os.path.exists(p):
            return ImageFont.truetype(p, rozm)
    return ImageFont.load_default()


def _obwod_kola(c, r, n=48):
    return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def renderuj(sc, skala, margines, wynik_png, wynik_svg):
    """Rysuje scenę w rzucie ortogonalnym (skala px/mm). Zwraca rozmiar obrazu."""
    from PIL import Image, ImageDraw
    xs, ys = [], []
    for p in sc.prym:
        if p[0] == "linia":
            xs += [q[0] for q in p[1]]; ys += [q[1] for q in p[1]]
        elif p[0] == "kolo":
            xs += [p[1][0] - p[2], p[1][0] + p[2]]; ys += [p[1][1] - p[2], p[1][1] + p[2]]
    for w in sc.wymiary:
        xs += [w[0][0], w[1][0]]; ys += [w[0][1], w[1][1]]
    x0, x1 = min(xs) - 450, max(xs) + 900
    y0, y1 = min(ys) - 650, max(ys) + 450
    W = int((x1 - x0) * skala) + 2 * margines
    H = int((y1 - y0) * skala) + 2 * margines + 40
    P = lambda p: (margines + (p[0] - x0) * skala, margines + 40 + (y1 - p[1]) * skala)
    img = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(img)
    f, f2 = _font(14), _font(18)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="DejaVu Sans, sans-serif">' % (W, H, W, H),
           '<rect width="100%" height="100%" fill="white"/>']
    dr.text((margines, 10), sc.tytul, fill="black", font=f2)
    svg.append('<text x="%d" y="26" font-size="18">%s</text>' % (margines, sc.tytul))
    # jezdnia
    y_j = P((0, 0))[1]
    dr.line([(margines, y_j), (W - margines, y_j)], fill="#999999", width=1)
    svg.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#999" stroke-width="1"/>' % (margines, y_j, W - margines, y_j))
    for p in sc.prym:
        if p[0] == "linia":
            pts = [P(q) for q in p[1]] + ([P(p[1][0])] if p[2] else [])
            kol, gr, kr = p[3], p[4], p[5]
            if kr:
                for a, b in zip(pts[:-1], pts[1:]):
                    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / 8))
                    for i in range(0, n, 2):
                        dr.line([(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n),
                                 (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)], fill=kol, width=gr)
            else:
                dr.line(pts, fill=kol, width=gr, joint="curve")
            svg.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%d"%s/>' % (
                " ".join("%.1f,%.1f" % q for q in pts), kol, gr, ' stroke-dasharray="6 4"' if kr else ""))
        elif p[0] == "kolo":
            pts = [P(q) for q in _obwod_kola(p[1], p[2])]
            dr.line(pts, fill=p[3], width=p[4])
            cx, cy = P(p[1])
            svg.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="%d"/>' % (cx, cy, p[2] * skala, p[3], p[4]))
        elif p[0] == "tekst":
            q = P(p[1])
            dr.text(q, p[2], fill=p[3], font=f, anchor="ls")
            svg.append('<text x="%.1f" y="%.1f" font-size="14" fill="%s">%s</text>' % (q[0], q[1], p[3], p[2]))
    # wymiary
    for (a, b, odsun, tekst, kier) in sc.wymiary:
        if kier == "x":
            ya = a[1] + odsun
            A, B = P((a[0], ya)), P((b[0], ya))
            ext = [(P(a), A), (P(b), B)]
        else:
            xa = a[0] + odsun
            A, B = P((xa, a[1])), P((xa, b[1]))
            ext = [(P(a), A), (P(b), B)]
        kol = "#0a7d32"
        for u, v in ext:
            dr.line([u, v], fill="#9fd3ae", width=1)
            svg.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#9fd3ae"/>' % (u[0], u[1], v[0], v[1]))
        dr.line([A, B], fill=kol, width=1)
        svg.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s"/>' % (A[0], A[1], B[0], B[1], kol))
        for t in (A, B):
            dr.ellipse([t[0] - 3, t[1] - 3, t[0] + 3, t[1] + 3], fill=kol)
        mx, my = (A[0] + B[0]) / 2.0, (A[1] + B[1]) / 2.0
        if kier == "x":
            dr.text((mx, my - 4), tekst, fill=kol, font=f, anchor="ms")
            svg.append('<text x="%.1f" y="%.1f" font-size="14" fill="%s" text-anchor="middle">%s</text>' % (mx, my - 4, kol, tekst))
        else:
            dr.text((mx + 6, my), tekst, fill=kol, font=f, anchor="lm")
            svg.append('<text x="%.1f" y="%.1f" font-size="14" fill="%s">%s</text>' % (mx + 6, my, kol, tekst))
    svg.append("</svg>")
    img.save(wynik_png)
    with open(wynik_svg, "w", encoding="utf-8") as fh:
        fh.write("\n".join(svg))
    return W, H


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    repo = os.path.abspath(os.path.join(here, "..", ".."))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spec", default=os.path.join(repo, "data", "spec.yaml"))
    ap.add_argument("--out", default=os.path.join(repo, "build", "rzuty"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    d = Dane(a.spec)
    bok = scena_bok(d)
    przod = scena_przod(d)
    print("bok:", renderuj(bok, 0.22, 20, os.path.join(a.out, "bok.png"), os.path.join(a.out, "bok.svg")))
    print("przod:", renderuj(przod, 0.38, 20, os.path.join(a.out, "przod.png"), os.path.join(a.out, "przod.svg")))
    with open(os.path.join(a.out, "braki.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(d.braki) + "\n")
    print("\nBraki w spec.yaml / pominięte elementy:")
    for b in d.braki:
        print(" -", b)


if __name__ == "__main__":
    sys.exit(main())
