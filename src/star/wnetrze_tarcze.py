"""Tekstury wnętrza generowane skryptem: tarcze wskaźników i wzory materiałów (GRE-202).

Wszystko rysujemy sami w numpy, bez cudzych obrazów i bez plików czcionek:
liczby i napisy na tarczach są pisane własną czcionką kreskową (KRESKI niżej:
każdy znak to kilka łamanych w polu 0,6 x 1,0), więc nie zależą od czcionek
zainstalowanych w systemie ani od ich licencji.

Tablice mają kształt (H, W, 4), wartości 0..1 w sRGB, wiersz 0 = DÓŁ obrazu
(tak jak piksele obrazu Blendera i współrzędna v mapy UV), więc trafiają do
obrazu bez odwracania. Rysowanie w pikselach: (x, y), y w górę.

Kąty na tarczy: 0 = do góry, dodatnie zgodnie z ruchem wskazówek zegara.
Skala wskaźnika jest symetryczna względem pionu: początek w -kat/2, koniec w +kat/2.

Wzory materiałów (drewno boczków, podsufitka, skaj, wykładzina) mają skalę
1 tekstura = 1 metr (jak rzut UV w geometria.py) i powtarzają się bez szwów.
"""
import math

import numpy as np

# ---------------------------------------------------------------- czcionka kreskowa
def _elipsa(cx, cy, rx, ry, a0=0.0, a1=360.0, n=20):
    return [(cx + rx * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.cos(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _obrot180(linie):
    return [[(0.6 - x, 1.0 - y) for x, y in ln] for ln in linie]


_SZESC = [[(0.52, 0.92), (0.36, 1.0), (0.18, 0.95), (0.07, 0.75), (0.04, 0.42), (0.08, 0.15), (0.2, 0.0),
           (0.42, 0.0), (0.56, 0.15), (0.56, 0.38), (0.42, 0.55), (0.2, 0.55), (0.05, 0.4)]]

KRESKI = {
    "0": [_elipsa(0.3, 0.5, 0.26, 0.5)],
    "1": [[(0.12, 0.78), (0.34, 1.0), (0.34, 0.0)]],
    "2": [[(0.05, 0.76), (0.12, 0.93), (0.3, 1.0), (0.48, 0.93), (0.55, 0.76), (0.5, 0.58), (0.05, 0.0), (0.58, 0.0)]],
    "3": [[(0.05, 0.9), (0.2, 1.0), (0.42, 1.0), (0.55, 0.88), (0.55, 0.68), (0.42, 0.55), (0.25, 0.54)],
          [(0.42, 0.55), (0.57, 0.4), (0.57, 0.15), (0.42, 0.0), (0.18, 0.0), (0.03, 0.12)]],
    "4": [[(0.46, 0.0), (0.46, 1.0), (0.03, 0.3), (0.6, 0.3)]],
    "5": [[(0.55, 1.0), (0.1, 1.0), (0.06, 0.56), (0.25, 0.62), (0.45, 0.6), (0.57, 0.45), (0.57, 0.17),
           (0.43, 0.02), (0.2, 0.0), (0.03, 0.12)]],
    "6": _SZESC,
    "7": [[(0.03, 1.0), (0.57, 1.0), (0.22, 0.0)]],
    "8": [_elipsa(0.3, 0.77, 0.22, 0.23), _elipsa(0.3, 0.27, 0.27, 0.27)],
    "9": _obrot180(_SZESC),
    "/": [[(0.05, 0.0), (0.5, 1.0)]],
    "k": [[(0.06, 1.0), (0.06, 0.0)], [(0.5, 0.62), (0.06, 0.24)], [(0.2, 0.36), (0.52, 0.0)]],
    "m": [[(0.03, 0.0), (0.03, 0.62)], [(0.03, 0.48), (0.12, 0.62), (0.22, 0.6), (0.29, 0.48), (0.29, 0.0)],
          [(0.29, 0.48), (0.37, 0.62), (0.48, 0.6), (0.56, 0.48), (0.56, 0.0)]],
    "h": [[(0.06, 1.0), (0.06, 0.0)], [(0.06, 0.45), (0.2, 0.6), (0.4, 0.6), (0.52, 0.45), (0.52, 0.0)]],
    "b": [[(0.06, 1.0), (0.06, 0.0)], _elipsa(0.3, 0.3, 0.24, 0.3)],
    "a": [_elipsa(0.28, 0.3, 0.23, 0.3), [(0.52, 0.62), (0.52, 0.0)]],
    "r": [[(0.06, 0.62), (0.06, 0.0)], [(0.06, 0.38), (0.2, 0.58), (0.44, 0.62)]],
    "C": [_elipsa(0.33, 0.5, 0.28, 0.5, 40.0, 320.0)],
    "o": [_elipsa(0.15, 0.85, 0.12, 0.15)],   # znak stopnia
    "x": [[(0.05, 0.62), (0.5, 0.0)], [(0.05, 0.0), (0.5, 0.62)]],
    " ": [],
}
SZEROKOSC_ZNAKU = {"o": 0.3, " ": 0.3, "1": 0.45, "m": 0.62}


# ---------------------------------------------------------------- rysowanie
class Obraz:
    """Obraz RGBA (wiersz 0 = dół) z rysowaniem antyaliasowanym (pokrycie z odległości)."""

    def __init__(self, szer, wys, kolor):
        self.a = np.zeros((wys, szer, 4), dtype=np.float32)
        self.a[...] = tuple(kolor) + (1.0,) if len(kolor) == 3 else kolor
        self.W, self.H = szer, wys

    def _mieszaj(self, y0, y1, x0, x1, pokrycie, kolor):
        k = np.array(kolor[:3], dtype=np.float32)
        okno = self.a[y0:y1, x0:x1, :3]
        okno[...] = okno * (1.0 - pokrycie[..., None]) + k * pokrycie[..., None]

    def _okno(self, xmin, xmax, ymin, ymax):
        x0, x1 = max(0, int(math.floor(xmin)) - 1), min(self.W, int(math.ceil(xmax)) + 2)
        y0, y1 = max(0, int(math.floor(ymin)) - 1), min(self.H, int(math.ceil(ymax)) + 2)
        if x1 <= x0 or y1 <= y0:
            return None
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        return y0, y1, x0, x1, xx + 0.5, yy + 0.5

    def kreska(self, p0, p1, grubosc, kolor):
        """Odcinek o zaokrąglonych końcach."""
        (ax, ay), (bx, by) = p0, p1
        r = grubosc / 2
        o = self._okno(min(ax, bx) - r, max(ax, bx) + r, min(ay, by) - r, max(ay, by) + r)
        if o is None:
            return
        y0, y1, x0, x1, xx, yy = o
        dx, dy = bx - ax, by - ay
        dl2 = dx * dx + dy * dy
        t = np.clip(((xx - ax) * dx + (yy - ay) * dy) / dl2, 0.0, 1.0) if dl2 > 0 else 0.0
        d = np.hypot(xx - (ax + t * dx), yy - (ay + t * dy))
        self._mieszaj(y0, y1, x0, x1, np.clip(r - d + 0.5, 0.0, 1.0), kolor)

    def lamana(self, punkty, grubosc, kolor):
        for a, b in zip(punkty[:-1], punkty[1:]):
            self.kreska(a, b, grubosc, kolor)

    def kolo(self, c, r, kolor):
        o = self._okno(c[0] - r, c[0] + r, c[1] - r, c[1] + r)
        if o is None:
            return
        y0, y1, x0, x1, xx, yy = o
        d = np.hypot(xx - c[0], yy - c[1])
        self._mieszaj(y0, y1, x0, x1, np.clip(r - d + 0.5, 0.0, 1.0), kolor)

    def wycinek(self, c, r0, r1, a0, a1, kolor):
        """Wycinek pierścienia r0..r1 między kątami tarczy a0..a1 (stopnie, 0 = góra, zgodnie z zegarem)."""
        o = self._okno(c[0] - r1, c[0] + r1, c[1] - r1, c[1] + r1)
        if o is None:
            return
        y0, y1, x0, x1, xx, yy = o
        d = np.hypot(xx - c[0], yy - c[1])
        kat = np.degrees(np.arctan2(xx - c[0], yy - c[1]))
        srodek, pol = (a0 + a1) / 2, abs(a1 - a0) / 2
        roznica = np.abs((kat - srodek + 180.0) % 360.0 - 180.0)
        kat_pokr = np.clip((pol - roznica) * np.radians(1.0) * d + 0.5, 0.0, 1.0)
        prom_pokr = np.clip(np.minimum(d - r0, r1 - d) + 0.5, 0.0, 1.0)
        self._mieszaj(y0, y1, x0, x1, kat_pokr * prom_pokr, kolor)

    def prostokat(self, x0, y0, x1, y1, kolor):
        o = self._okno(x0, x1, y0, y1)
        if o is None:
            return
        ya, yb, xa, xb, xx, yy = o
        pokr = (np.clip(np.minimum(xx - x0, x1 - xx) + 0.5, 0, 1) * np.clip(np.minimum(yy - y0, y1 - yy) + 0.5, 0, 1))
        self._mieszaj(ya, yb, xa, xb, pokr, kolor)

    def napis(self, tekst, srodek, wysokosc, kolor, grubosc=None):
        """Napis czcionką kreskową, wyśrodkowany w punkcie `srodek`."""
        grubosc = grubosc or wysokosc * 0.13
        odstep = 0.22
        szer = sum(SZEROKOSC_ZNAKU.get(z, 0.6) + odstep for z in tekst) - odstep
        x = srodek[0] - szer * wysokosc / 2
        y = srodek[1] - wysokosc / 2
        for z in tekst:
            for linia in KRESKI[z]:
                self.lamana([(x + px * wysokosc, y + py * wysokosc) for px, py in linia], grubosc, kolor)
            x += (SZEROKOSC_ZNAKU.get(z, 0.6) + odstep) * wysokosc


def _punkt(c, r, kat):
    return (c[0] + r * math.sin(math.radians(kat)), c[1] + r * math.cos(math.radians(kat)))


# ---------------------------------------------------------------- symbole
def _termometr(ob, c, s, kolor):
    ob.kreska((c[0], c[1] - 0.2 * s), (c[0], c[1] + 0.5 * s), 0.12 * s, kolor)
    ob.kolo((c[0], c[1] - 0.3 * s), 0.16 * s, kolor)
    for i in range(3):
        ob.kreska((c[0] + 0.1 * s, c[1] + (0.05 + 0.15 * i) * s), (c[0] + 0.25 * s, c[1] + (0.05 + 0.15 * i) * s),
                  0.05 * s, kolor)
    for dx in (-0.45, 0.45):  # fale cieczy po obu stronach
        ob.lamana([(c[0] + (dx - 0.15) * s, c[1] - 0.55 * s), (c[0] + (dx - 0.05) * s, c[1] - 0.48 * s),
                   (c[0] + (dx + 0.05) * s, c[1] - 0.55 * s), (c[0] + (dx + 0.15) * s, c[1] - 0.48 * s)],
                  0.05 * s, kolor)


def _dystrybutor(ob, c, s, kolor):
    ob.prostokat(c[0] - 0.25 * s, c[1] - 0.45 * s, c[0] + 0.15 * s, c[1] + 0.45 * s, kolor)
    ob.prostokat(c[0] - 0.17 * s, c[1] + 0.12 * s, c[0] + 0.07 * s, c[1] + 0.35 * s, (0.05, 0.05, 0.05))
    ob.lamana([(c[0] + 0.15 * s, c[1] + 0.25 * s), (c[0] + 0.32 * s, c[1] + 0.1 * s), (c[0] + 0.32 * s, c[1] - 0.3 * s),
               (c[0] + 0.42 * s, c[1] - 0.35 * s), (c[0] + 0.42 * s, c[1] + 0.2 * s)], 0.06 * s, kolor)


def _oliwiarka(ob, c, s, kolor):
    ob.prostokat(c[0] - 0.35 * s, c[1] - 0.2 * s, c[0] + 0.15 * s, c[1] + 0.12 * s, kolor)
    ob.lamana([(c[0] + 0.15 * s, c[1] + 0.05 * s), (c[0] + 0.45 * s, c[1] + 0.2 * s)], 0.07 * s, kolor)
    ob.kolo((c[0] + 0.48 * s, c[1] - 0.12 * s), 0.05 * s, kolor)
    ob.kreska((c[0] - 0.12 * s, c[1] + 0.12 * s), (c[0] - 0.12 * s, c[1] + 0.25 * s), 0.08 * s, kolor)


SYMBOLE = {"termometr": _termometr, "dystrybutor": _dystrybutor, "oliwiarka": _oliwiarka}


# ---------------------------------------------------------------- tarcze
def _format(v):
    if abs(v - round(v)) < 1e-6:
        return "%d" % round(v)
    if abs(v - 0.5) < 1e-6:
        return "1/2"
    return ("%.1f" % v).rstrip("0")


def tarcza(opis, rozmiar=512):
    """Tarcza wskaźnika według opisu (słownik):

    zakres (min, max), kat (stopnie, cała skala), duze / male (co ile kreski długie / krótkie),
    liczby (wartości do opisania), tlo, rysunek (kolor kresek i napisów), luki: lista
    (od, do, kolor, r_wew, r_zew) w wartościach skali i ułamkach promienia, jednostka (napis
    pod środkiem), symbol (nazwa z SYMBOLE), licznik (liczba cyfr licznika kilometrów albo 0).
    Zwraca tablicę (rozmiar, rozmiar, 4)."""
    N = rozmiar
    c = (N / 2, N / 2)
    R = N / 2
    ob = Obraz(N, N, opis["tlo"])
    a, b = opis["zakres"]
    kat = opis["kat"]
    rys = opis["rysunek"]

    def kat_wart(v):
        return -kat / 2 + kat * (v - a) / (b - a)

    # zewnętrzna obwódka (wnętrze oprawy) i pasy barwne
    ob.wycinek(c, 0.965 * R, 1.01 * R, -181, 181, (0.02, 0.02, 0.02))
    for od, do, kolor, r0, r1 in opis.get("luki", []):
        ob.wycinek(c, r0 * R, r1 * R, kat_wart(od), kat_wart(do), kolor)

    # kreski skali
    def kreski(krok, r_wew, grub):
        n = int(round((b - a) / krok))
        for i in range(n + 1):
            k = kat_wart(a + i * krok)
            ob.kreska(_punkt(c, r_wew * R, k), _punkt(c, 0.9 * R, k), grub * R, rys)
    if opis.get("male"):
        kreski(opis["male"], 0.83, 0.018)
    kreski(opis["duze"], 0.74, 0.032)

    # liczby
    h = opis.get("wysokosc_liczb", 0.16) * R
    for v in opis["liczby"]:
        ob.napis(_format(v), _punkt(c, 0.56 * R, kat_wart(v)), h, rys, grubosc=h * 0.14)

    if opis.get("jednostka"):
        ob.napis(opis["jednostka"], (c[0], c[1] - (0.3 if not opis.get("licznik") else 0.27) * R), 0.11 * R, rys,
                 grubosc=0.016 * R)
    if opis.get("symbol"):
        SYMBOLE[opis["symbol"]](ob, (c[0], c[1] - 0.42 * R if opis.get("jednostka") else c[1] - 0.35 * R),
                                0.22 * R, opis.get("kolor_symbolu", rys))
    cyfry = opis.get("licznik", 0)
    if cyfry:
        w, hh = 0.075 * R, 0.11 * R
        x0 = c[0] - cyfry * w / 2
        y0 = c[1] - 0.74 * R
        ob.prostokat(x0 - 0.01 * R, y0 - 0.01 * R, x0 + cyfry * w + 0.01 * R, y0 + hh + 0.01 * R, (0.55, 0.55, 0.52))
        for i in range(cyfry):
            tlo = (0.02, 0.02, 0.02) if i < cyfry - 1 else (0.85, 0.85, 0.82)
            ob.prostokat(x0 + i * w + 0.004 * R, y0, x0 + (i + 1) * w - 0.004 * R, y0 + hh, tlo)
            kol = (0.9, 0.9, 0.88) if i < cyfry - 1 else (0.05, 0.05, 0.05)
            ob.napis("0", (x0 + (i + 0.5) * w, y0 + hh / 2), 0.08 * R, kol, grubosc=0.011 * R)
    # środek (pod osią wskazówki)
    ob.kolo(c, 0.07 * R, (0.04, 0.04, 0.04))
    return ob.a


# ---------------------------------------------------------------- wzory materiałów
def _szum(rng, n, skala):
    """Gładki szum okresowy (suma kilku harmonicznych o losowych fazach)."""
    t = np.arange(n) / n
    w = np.zeros(n, dtype=np.float32)
    for k in range(1, skala + 1):
        w += np.sin(2 * np.pi * (k * t + rng.random())) / k
    return w / np.abs(w).max()


def drewno(rozmiar=512, kolor=(0.42, 0.24, 0.13)):
    """Okleina drewnopodobna boczków drzwi: słoje wzdłuż osi u (poziomo), lekko falujące."""
    rng = np.random.default_rng(200)
    N = rozmiar
    v = np.arange(N, dtype=np.float32)[:, None] / N
    u = np.arange(N, dtype=np.float32)[None, :] / N
    fala = 0.012 * _szum(rng, N, 4)[None, :]
    faza = (v + fala) * 38.0 + 3.0 * _szum(rng, N, 6)[:, None]
    slój = 0.5 + 0.5 * np.sin(2 * np.pi * faza)
    drobne = 0.5 + 0.5 * np.sin(2 * np.pi * ((v + 0.3 * fala) * 230.0 + u * 2.0))
    jasnosc = 0.82 + 0.16 * slój ** 3 + 0.05 * drobne
    a = np.ones((N, N, 4), dtype=np.float32)
    a[..., :3] = np.clip(np.array(kolor, dtype=np.float32) * jasnosc[..., None], 0, 1)
    return a


def pikowanie(rozmiar=512, kolor=(0.78, 0.72, 0.58), oczka=10):
    """Podsufitka: jasny materiał pikowany w kratkę z perforacją (oczka na metr)."""
    N = rozmiar
    ob = Obraz(N, N, kolor)
    a = ob.a
    k = N // oczka
    yy, xx = np.mgrid[0:N, 0:N]
    # cieniowanie poduszek między szwami
    fu = (xx % k) / k
    fv = (yy % k) / k
    cien = 0.9 + 0.1 * np.sin(np.pi * fu) * np.sin(np.pi * fv)
    a[..., :3] *= cien[..., None]
    perf = ((xx % 6) == 0) & ((yy % 6) == 0)
    a[perf, :3] *= 0.75
    szew = (xx % k < 2) | (yy % k < 2)
    a[szew, :3] *= 0.7
    return a


def skaj(rozmiar=256, kolor=(0.045, 0.045, 0.05), pola=6):
    """Czarny skaj obicia: lekko pofałdowane pola zszyte w kratkę (pola na metr)."""
    N = rozmiar
    yy, xx = np.mgrid[0:N, 0:N]
    k = N // pola
    fu = (xx % k) / k
    fv = (yy % k) / k
    jas = 0.85 + 0.3 * np.sin(np.pi * fu) * np.sin(np.pi * fv)
    a = np.ones((N, N, 4), dtype=np.float32)
    a[..., :3] = np.array(kolor, dtype=np.float32) * jas[..., None]
    szew = (xx % k < 2) | (yy % k < 2)
    a[szew, :3] = np.array(kolor, dtype=np.float32) * 0.5
    return a


def wykladzina(rozmiar=256, kolor=(0.06, 0.06, 0.06), prazki=50):
    """Gumowa wykładzina podłogi: poprzeczne prążki (prążki na metr)."""
    N = rozmiar
    yy = np.arange(N)[:, None] * np.ones((1, N))
    k = N / prazki
    jas = 0.8 + 0.4 * (np.abs(((yy % k) / k) - 0.5) < 0.2)
    a = np.ones((N, N, 4), dtype=np.float32)
    a[..., :3] = np.array(kolor, dtype=np.float32) * jas[..., None]
    return a
