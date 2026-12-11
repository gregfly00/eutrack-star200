"""Nakładki rzutów z data/spec.yaml na dwa zdjęcia odniesienia.

Zdjęcie boczne (kabina 642, tylko proporcje boku): model jednopunktowej perspektywy
z tools/pomiar_zdjecia/estimate.py:
    s(x) = K/(xv - x) - K/(xv - xf)           (mm za osią przednią)
    m(x) = m_f * (xv - xf) / (xv - x)         (mm na piksel w pionie)
    H    = Hc + (yh - y) * m(x)
Zdjęcie przodu (kabina 678): odwzorowanie ze słownika S6 w tools/pomiar_zdjecia/przod_z_tablicy.py:
poziomo ze skali tablicy rejestracyjnej z członem perspektywy, pionowo interpolacją
między linią dołu zderzaka (600 mm) a przednią krawędzią dachu (2300 mm).

Użycie:
    python3 tools/rzuty/nakladka.py --bok SCIEZKA_BOK.jpg --przod SCIEZKA_PRZOD.jpg [--out build/rzuty]

Ścieżki do zdjęć podaje się tylko w wierszu poleceń. Zdjęć ani nakładek nie wolno dodawać do repozytorium.
Wyniki: nakladka_bok.png, nakladka_przod.png, raport_nakladki.txt (w katalogu --out).
Skrypt tylko raportuje odchyłki; nie zmienia danych.
"""
import argparse
import contextlib
import importlib.util
import io
import math
import os
import sys

from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, AQUI)
import rzuty  # noqa: E402


def _wczytaj(sciezka, nazwa):
    """Wczytuje istniejący skrypt pomiarowy jako moduł (bez jego wydruków przy imporcie)."""
    spec = importlib.util.spec_from_file_location(nazwa, sciezka)
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- bok

class BokFoto:
    """Odwzorowanie (s [mm za osią przednią], H [mm]) <-> (x, y) w pikselach zdjęcia bocznego."""

    def __init__(self, est, xv=3900.0, m_f=6.4, promien=465.0):
        self.xv, self.m_f, self.promien = xv, m_f, promien
        xf, yf = est.FRONT_WHEEL
        xr, yr = est.REAR_WHEEL
        self.xf = xf
        self.k = est.WHEELBASE / (1.0 / (xv - xr) - 1.0 / (xv - xf))
        m_r = self.skala(xr)
        self.yh = (m_r * yr - m_f * yf) / (m_r - m_f)
        self.hc = promien + (yf - self.yh) * m_f

    def skala(self, x):
        return self.m_f * (self.xv - self.xf) / (self.xv - x)

    def s_z_x(self, x):
        return self.k / (self.xv - x) - self.k / (self.xv - self.xf)

    def x_z_s(self, s):
        return self.xv - self.k / (s + self.k / (self.xv - self.xf))

    def h_z_xy(self, x, y):
        return self.hc + (self.yh - y) * self.skala(x)

    def punkt(self, p):
        s, h = p
        x = self.x_z_s(s)
        return (x, self.yh - (h - self.hc) / self.skala(x))


# ---------------------------------------------------------------- przód

class PrzodFoto:
    """Odwzorowanie (x od osi symetrii [mm], h [mm]) -> piksele zdjęcia przodu (słownik S6)."""

    def __init__(self, mod, xv=-2500.0):
        self.d = mod.S6
        self.xv = xv
        self.plate = mod.PLATE
        self.hb, self.hr = mod.H_BUMPER_BOTTOM, mod.H_ROOF_LIP
        self.line_y = mod.line_y
        d = self.d
        self.s = lambda x: 1.0 / (x - xv)
        self.k = self.plate / abs(self.s(d["plate"][0]) - self.s(d["plate"][1]))
        self.sc = self.s(d["centre_x"])

    def pos(self, x):       # piksel -> mm od osi
        return self.k * (self.sc - self.s(x))

    def x_z_pos(self, X):   # mm od osi -> piksel
        return self.xv + 1.0 / (self.sc - X / self.k)

    def h_z_xy(self, x, y):
        yb, yr = self.line_y(self.d["bumper_bottom"], x), self.line_y(self.d["roof_lip"], x)
        return self.hb + (yb - y) / (yb - yr) * (self.hr - self.hb)

    def punkt(self, p):
        X, h = p
        x = self.x_z_pos(X)
        yb, yr = self.line_y(self.d["bumper_bottom"], x), self.line_y(self.d["roof_lip"], x)
        return (x, yb - (h - self.hb) / (self.hr - self.hb) * (yb - yr))


# ---------------------------------------------------------------- rysowanie nakładki

def _gesc(a, b, n=24):
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]


def naloz(sc, odwz, foto, wynik, dodaj_kola=True):
    img = Image.open(foto).convert("RGBA")
    warstwa = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(warstwa)
    for p in sc.prym:
        if p[0] == "linia":
            pts = list(p[1]) + ([p[1][0]] if p[2] else [])
            wlk = []
            for a, b in zip(pts[:-1], pts[1:]):
                seg = _gesc(a, b)
                wlk += [odwz.punkt(q) for q in seg]
            kol = p[3]
            dr.line(wlk, fill=kol + "ff" if len(kol) == 7 else kol, width=2)
        elif p[0] == "kolo" and dodaj_kola:
            c, r = p[1], p[2]
            pts = [odwz.punkt((c[0] + r * math.cos(2 * math.pi * i / 72), c[1] + r * math.sin(2 * math.pi * i / 72))) for i in range(73)]
            dr.line(pts, fill=p[3] + "ff", width=2)
    wyn = Image.alpha_composite(img, warstwa).convert("RGB")
    wyn.save(wynik)


# ---------------------------------------------------------------- sprawdzenie liczbowe

def raport_bok(d, est, M, wyjscie):
    """Porównanie: wartość ze spec vs. odczyt piksela ze zdjęcia przeliczony tym samym modelem."""
    L = lambda k: d.get("szacunki_ze_zdjecia.wzdluz_mm." + k)
    W = lambda k: d.get("szacunki_ze_zdjecia.wysokosci_mm." + k)
    P = est.POINTS
    zb = L("zbiornik_paliwa")
    # (nazwa, wartość ze spec, klucz odczytu, "s"|"H", wymiar odniesienia [mm])
    wzd = [("przednia krawędź drzwi", L("przednia_krawedz_drzwi"), "drzwi_przednia_krawedz", 920),
           ("tylna krawędź drzwi", L("tylna_krawedz_drzwi"), "drzwi_tylna_krawedz", 920),
           ("tylna ściana kabiny", L("tylna_sciana_kabiny"), "kabina_tyl", 1530),
           ("przód skrzyni", L("przod_skrzyni"), "skrzynia_przod", 4550),
           ("koniec skrzyni", L("koniec_skrzyni"), "skrzynia_tyl", 4550),
           ("przód zbiornika", zb[0], "zbiornik_przod", 1045),
           ("tył zbiornika", zb[1], "zbiornik_tyl", 1045)]
    wys = [("dach (tył kabiny)", W("dach_kabiny"), "dach_przy_tyle_kabiny", 2330),
           ("dach (nad drzwiami)", W("dach_kabiny"), "dach_nad_drzwiami", 2330),
           ("górna kr. szyby bocznej", W("gorna_krawedz_szyby_bocznej"), "gorna_krawedz_szyby_bocznej", 505),
           ("dolna kr. szyby bocznej", W("dolna_krawedz_szyby_bocznej"), "dolna_krawedz_szyby_bocznej", 505),
           ("szczyt nadkola przedniego", W("szczyt_nadkola_przedniego"), "szczyt_nadkola_przedniego", 1045),
           ("zderzak góra", W("zderzak_gora"), "zderzak_gora", 240),
           ("zderzak dół", W("zderzak_dol"), "zderzak_dol", 240),
           ("próg drzwi", W("prog_drzwi"), "prog_drzwi", 590),
           ("góra burty (przód)", W("gora_burty"), "burta_gora_przod", 495),
           ("góra burty (tył)", W("gora_burty"), "burta_gora_tyl", 495),
           ("podłoga skrzyni (przód)", W("podloga_skrzyni"), "burta_dol_przod", 495),
           ("podłoga skrzyni (tył)", W("podloga_skrzyni"), "burta_dol_tyl", 495),
           ("spód skrzyni (przód)", W("spod_skrzyni"), "spod_skrzyni_przod", 495),
           ("góra zbiornika", W("zbiornik_paliwa")[1], "zbiornik_gora", 345),
           ("dół zbiornika", W("zbiornik_paliwa")[0], "zbiornik_dol", 345)]
    wyjscie.append("\n== BOK: spec vs odczyt ze zdjęcia przeliczony modelem (xv=%.0f, m_f=%.1f, R=%.0f)" % (M.xv, M.m_f, M.promien))
    wyjscie.append("%-28s %7s %7s %7s %6s %s" % ("element", "spec", "zdjęcie", "różn.", "% wym.", ""))
    flagi = []
    for nazwa, spec, klucz, ref in wzd:
        x = P[klucz][0]
        f = M.s_z_x(x)
        roz = spec - f
        pr = 100.0 * abs(roz) / ref
        wyjscie.append("%-28s %7.0f %7.0f %+7.0f %5.1f%% %s" % (nazwa, spec, f, roz, pr, "<-- >5%" if pr > 5 else ""))
        if pr > 5:
            flagi.append(nazwa)
    wyjscie.append("-- wysokości")
    for nazwa, spec, klucz, ref in wys:
        x, y = P[klucz]
        f = M.h_z_xy(x, y)
        roz = spec - f
        pr = 100.0 * abs(roz) / ref
        wyjscie.append("%-28s %7.0f %7.0f %+7.0f %5.1f%% %s" % (nazwa, spec, f, roz, pr, "<-- >5%" if pr > 5 else ""))
        if pr > 5:
            flagi.append(nazwa)
    return flagi


def raport_przod(d, mod, M, wyjscie):
    S = mod.S6
    B = lambda k: d.get("przod_kabiny_678.bryla." + k)
    E = d.spec["przod_kabiny_678"]["elementy"]
    H = d.spec["przod_kabiny_678"]["wysokosci_h"]
    szer, plaska = B("szerokosc_kabiny"), B("plaska_czesc_przodu_szerokosc")
    # pozycje: (nazwa, spec [mm od osi], klucz x_points, wymiar odniesienia)
    poz = [("naroże dalekie", -szer / 2.0, "naroze_dalekie", szer),
           ("naroże bliskie", szer / 2.0, "naroze_bliskie", szer),
           ("szew daleki (płaska część)", -plaska / 2.0, "szew_daleki", szer),
           ("szew bliski (płaska część)", plaska / 2.0, "szew_bliski", szer),
           ("środek pary lamp daleka", -E["reflektory"]["x_srodka_pary"], "lampy_dalekie_srodek", szer),
           ("środek pary lamp bliska", E["reflektory"]["x_srodka_pary"], "lampy_bliskie_srodek", szer),
           ("napis lewy", -E["napis"]["szerokosc"] / 2.0, "napis_lewy", szer),
           ("napis prawy", E["napis"]["szerokosc"] / 2.0, "napis_prawy", szer),
           ("koniec zderzaka daleki", -E["zderzak"]["plaska_czesc_szerokosc"] / 2.0, "zderzak_koniec_daleki", szer),
           ("koniec zderzaka bliski", E["zderzak"]["plaska_czesc_szerokosc"] / 2.0, "zderzak_koniec_bliski", szer),
           ("wlot boczny daleki zewn.", -E["wloty_boczne"]["x"][1], "wlot_boczny_daleki_zewn", szer),
           ("wlot boczny daleki wewn.", -E["wloty_boczne"]["x"][0], "wlot_boczny_daleki_wewn", szer)]
    sze = [("szerokość kabiny", szer, "szerokosc_kabiny"), ("płaska część", plaska, "plaska_czesc"),
           ("napis", E["napis"]["szerokosc"], "napis_szer"), ("wloty górne", E["wloty_gorne"]["szerokosc"], "wlot_gorny_szer"),
           ("wloty dolne", E["wloty_dolne"]["szerokosc"], "wlot_dolny_szer"),
           ("zderzak płaska część", E["zderzak"]["plaska_czesc_szerokosc"], "zderzak_plaski_szer"),
           ("odstęp lamp w parze", E["reflektory"]["odstep_osi_w_parze"], "lampy_odstep_w_parze"),
           ("średnica lampy", E["reflektory"]["srednica"], "lampa_srednica"),
           ("średnica znaku", E["znak_firmowy"]["srednica"], "znak_srednica")]
    wys = [("zderzak góra", H["zderzak"]["wartosc"][1], "zderzak_gora"),
           ("lampy (oś)", E["reflektory"]["h_osi"], "lampy_os"),
           ("wloty dolne dół", E["wloty_dolne"]["h"][0], "wlot_dolny_dol"),
           ("wloty dolne góra", E["wloty_dolne"]["h"][1], "wlot_dolny_gora"),
           ("wloty górne dół", E["wloty_gorne"]["h"][0], "wlot_gorny_dol"),
           ("wloty górne góra", E["wloty_gorne"]["h"][1], "wlot_gorny_gora"),
           ("napis dół", E["napis"]["h"][0], "napis_dol"),
           ("napis góra", E["napis"]["h"][1], "napis_gora"),
           ("znak (oś)", E["znak_firmowy"]["h"], "znak_os"),
           ("dół panelu środkowego", H["panel_srodkowy"]["wartosc"][0], "panel_dol"),
           ("góra panelu (przetłoczenie)", H["panel_srodkowy"]["wartosc"][1], "przetloczenie_gora_panelu"),
           ("góra osłony/pasa pod szybą", H["pas_pod_szyba"]["wartosc"][1], "oslona_gora"),
           ("dół szyby czołowej", H["szyba_czolowa"]["wartosc"][0], "szyba_dol"),
           ("góra szyby czołowej", H["szyba_czolowa"]["wartosc"][1], "szyba_gora"),
           ("kierunkowskaz dół", E["kierunkowskazy"]["h"][0], "kierunkowskaz_dol"),
           ("kierunkowskaz góra", E["kierunkowskazy"]["h"][1], "kierunkowskaz_gora")]
    wyjscie.append("\n== PRZÓD: spec vs odczyt ze zdjęcia przeliczony modelem (xv=%.0f)" % M.xv)
    wyjscie.append("%-30s %7s %7s %7s %6s" % ("element", "spec", "zdjęcie", "różn.", "% wym."))
    flagi = []

    def wiersz(nazwa, spec, f, ref):
        roz = spec - f
        pr = 100.0 * abs(roz) / ref
        wyjscie.append("%-30s %7.0f %7.0f %+7.0f %5.1f%% %s" % (nazwa, spec, f, roz, pr, "<-- >5%" if pr > 5 else ""))
        if pr > 5:
            flagi.append(nazwa)
    wyjscie.append("-- położenia poprzeczne (% szerokości kabiny)")
    for nazwa, spec, klucz, ref in poz:
        wiersz(nazwa, spec, M.pos(S["x_points"][klucz]), ref)
    wyjscie.append("-- szerokości (% własnego wymiaru)")
    for nazwa, spec, klucz in sze:
        xa, xb = S["x_spans"][klucz]
        wiersz(nazwa, spec, abs(M.pos(xb) - M.pos(xa)), spec)
    wyjscie.append("-- wysokości (% zakresu 600-2300 = 1700 mm)")
    for nazwa, spec, klucz in wys:
        x, y = S["heights"][klucz]
        wiersz(nazwa, spec, M.h_z_xy(x, y), 1700.0)
    # czułość na punkt zbiegu
    wyjscie.append("-- czułość na xv: szerokość kabiny / położenie bliskiego naroża dla xv = %s" % (mod.XV,))
    for xv in mod.XV:
        m2 = PrzodFoto(mod, xv)
        xa, xb = S["x_spans"]["szerokosc_kabiny"]
        wyjscie.append("   xv=%8.0f  szerokość %5.0f  naroże bliskie %+6.0f  naroże dalekie %+6.0f" %
                       (xv, abs(m2.pos(xb) - m2.pos(xa)), m2.pos(xb), m2.pos(xa)))
    return flagi


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bok", required=True, help="zdjęcie boczne (1160x768)")
    ap.add_argument("--przod", required=True, help="zdjęcie przodu z kabiną 678 (1024x768)")
    ap.add_argument("--spec", default=os.path.join(REPO, "data", "spec.yaml"))
    ap.add_argument("--out", default=os.path.join(REPO, "build", "rzuty"))
    ap.add_argument("--xv-bok", type=float, default=3900.0)
    ap.add_argument("--mf", type=float, default=6.4)
    ap.add_argument("--promien", type=float, default=465.0, help="promień koła pod obciążeniem [mm]")
    ap.add_argument("--xv-przod", type=float, default=-2500.0)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    pom = os.path.join(REPO, "tools", "pomiar_zdjecia")
    est = _wczytaj(os.path.join(pom, "estimate.py"), "estimate_mod")
    przod = _wczytaj(os.path.join(pom, "przod_z_tablicy.py"), "przod_mod")
    d = rzuty.Dane(a.spec)
    wyj = []
    MB = BokFoto(est, a.xv_bok, a.mf, a.promien)
    sb = rzuty.scena_bok(d, promien_srodka=a.promien)   # środki kół na promieniu z kalibracji zdjęcia
    naloz(sb, MB, a.bok, os.path.join(a.out, "nakladka_bok.png"))
    MP = PrzodFoto(przod, a.xv_przod)
    sp = rzuty.scena_przod(d)
    naloz(sp, MP, a.przod, os.path.join(a.out, "nakladka_przod.png"))
    fb = raport_bok(d, est, MB, wyj)
    fp = raport_przod(d, przod, MP, wyj)
    wyj.append("\nPowyżej 5%% wymiaru odniesienia: bok %s; przód %s" % (fb or "brak", fp or "brak"))
    wyj.append("\nUwaga: odczyty pikselowe pochodzą z tych samych skryptów, z których powstały wartości w spec.yaml,"
               "\nwięc tabela pokazuje głównie skutek późniejszej poprawki wymiarów wzdłużnych (ok. 2 procent) i wyboru xv."
               "\nPunkty przodu oznaczone >5% leżą poza płaszczyzną osłony (naroża ok. 200 mm za nią, zderzak i lampy"
               "\n150-200 mm przed nią), więc ich przesunięcie to skutek głębi, nie błąd danych;"
               "\nniezależną kontrolą jest ocena wzrokowa nakładek.")
    tekst = "\n".join(wyj)
    with open(os.path.join(a.out, "raport_nakladki.txt"), "w", encoding="utf-8") as f:
        f.write(tekst + "\n")
    print(tekst)


if __name__ == "__main__":
    sys.exit(main())
