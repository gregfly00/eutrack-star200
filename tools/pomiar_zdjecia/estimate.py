"""Szacowanie wymiarów Stara 200 z jednego zdjęcia w widoku ukośnym z boku.

Metoda (perspektywa jednopunktowa wzdłuż boku pojazdu):
  - punkty leżące na płaszczyźnie boku opisuje współrzędna x na zdjęciu,
  - odległość wzdłuż boku:  s(x) = K / (xv - x),  xv = punkt zbiegu krawędzi wzdłużnych,
    K kalibrowane znanym rozstawem osi 3400 mm,
  - skala pionowa na głębokości punktu x:  m(x) = m_f * (xv - x_f) / (xv - x),
    m_f = skala pionowa przy przednim kole,
  - wysokość nad jezdnią:  H = Hc + (yh - y) * m(x); linia horyzontu yh i wysokość aparatu Hc
    wynikają z warunku, że środki obu kół leżą na wysokości promienia opony pod obciążeniem.

Uwaga (11.12.2026): wartości wzdłużne z tego skryptu zostały potem skorygowane o ok. 2 procent
(patrz `poprawka_2026_12_11` w data/spec.yaml); skrypt zostaje jako zapis metody.

Parametry niepewne (xv, m_f, promień) są zmieniane w rozsądnym zakresie; wynik to wartość
środkowa i rozrzut. Współrzędne odczytane ręcznie z siatki co 10 px (dokładność ok. +/-2 px).
"""
import itertools
import statistics

WHEELBASE = 3400.0
FRONT_WHEEL = (452.0, 532.0)   # środek przedniego koła (x, y) w pikselach zdjęcia
REAR_WHEEL = (839.0, 511.5)    # środek tylnego koła (zewnętrzne z pary)

# punkty: nazwa -> (x, y); y = None, gdy liczy się tylko położenie wzdłuż boku
POINTS = {
    "drzwi_przednia_krawedz": (335.7, None),
    "drzwi_tylna_krawedz": (455.0, None),
    "kabina_tyl": (505.0, None),
    "skrzynia_przod": (540.0, None),
    "skrzynia_tyl": (1011.0, None),
    "zbiornik_przod": (601.7, None),
    "zbiornik_tyl": (720.0, None),
    "dach_przy_tyle_kabiny": (491.7, 244.3),
    "dach_nad_drzwiami": (363.0, 235.7),
    "prog_drzwi": (365.0, 516.7),
    "dolna_krawedz_szyby_bocznej": (443.0, 334.0),
    "gorna_krawedz_szyby_bocznej": (443.0, 255.0),
    "szczyt_nadkola_przedniego": (447.0, 441.7),
    "zderzak_gora": (330.0, 478.0),
    "zderzak_dol": (330.0, 516.7),
    "burta_gora_przod": (540.0, 343.3),
    "burta_dol_przod": (540.0, 413.3),
    "burta_gora_tyl": (1010.0, 339.3),
    "burta_dol_tyl": (1010.0, 407.3),
    "spod_skrzyni_przod": (546.0, 426.0),
    "zbiornik_gora": (660.0, 456.7),
    "zbiornik_dol": (660.0, 506.7),
}


def solve(xv, m_f, radius):
    xf, yf = FRONT_WHEEL
    xr, yr = REAR_WHEEL
    k = WHEELBASE / (1.0 / (xv - xr) - 1.0 / (xv - xf))
    scale = lambda x: m_f * (xv - xf) / (xv - x)
    along = lambda x: k / (xv - x) - k / (xv - xf)      # mm za osią przednią (ujemne = przed osią)
    m_r = scale(xr)
    yh = (m_r * yr - m_f * yf) / (m_r - m_f)             # horyzont
    hc = radius + (yf - yh) * m_f                        # wysokość aparatu
    height = lambda x, y: hc + (yh - y) * scale(x)
    out = {"wysokosc_aparatu": hc}
    for name, (x, y) in POINTS.items():
        out["s_" + name] = along(x)
        if y is not None:
            out["H_" + name] = height(x, y)
    out["dlugosc_skrzyni_zewn"] = out["s_skrzynia_tyl"] - out["s_skrzynia_przod"]
    out["zwis_tylny_do_konca_skrzyni"] = out["s_skrzynia_tyl"] - WHEELBASE
    out["odstep_kabina_skrzynia"] = out["s_skrzynia_przod"] - out["s_kabina_tyl"]
    out["szerokosc_drzwi"] = out["s_drzwi_tylna_krawedz"] - out["s_drzwi_przednia_krawedz"]
    out["dlugosc_zbiornika"] = out["s_zbiornik_tyl"] - out["s_zbiornik_przod"]
    out["wysokosc_burty"] = 0.5 * ((out["H_burta_gora_przod"] - out["H_burta_dol_przod"])
                                   + (out["H_burta_gora_tyl"] - out["H_burta_dol_tyl"]))
    out["wysokosc_podlogi_skrzyni"] = 0.5 * (out["H_burta_dol_przod"] + out["H_burta_dol_tyl"])
    out["wysokosc_dachu_kabiny"] = 0.5 * (out["H_dach_przy_tyle_kabiny"] + out["H_dach_nad_drzwiami"])
    out["wysokosc_zderzaka"] = out["H_zderzak_gora"] - out["H_zderzak_dol"]
    out["wysokosc_szyby_bocznej"] = out["H_gorna_krawedz_szyby_bocznej"] - out["H_dolna_krawedz_szyby_bocznej"]
    out["wysokosc_zbiornika"] = out["H_zbiornik_gora"] - out["H_zbiornik_dol"]
    return out


runs = [solve(xv, m_f, r) for xv, m_f, r in
        itertools.product((3400.0, 3900.0, 4400.0), (6.2, 6.4, 6.6), (455.0, 465.0, 475.0))]
print("%-34s %8s %8s %8s" % ("wielkosc [mm]", "srodek", "min", "max"))
for key in runs[0]:
    vals = [r[key] for r in runs]
    print("%-34s %8.0f %8.0f %8.0f" % (key, statistics.median(vals), min(vals), max(vals)))
