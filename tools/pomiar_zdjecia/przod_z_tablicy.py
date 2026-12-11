"""Przód kabiny 678: wymiary w płaszczyźnie przodu ze zdjęć ukośnych.

Skala pozioma: tablica rejestracyjna o znanej szerokości 520 mm leży w płaszczyźnie przodu,
więc jest skrócona perspektywicznie tak samo jak cały przód. Położenie wzdłuż przodu:
s(x) = K / (x - xv), gdzie xv to punkt zbiegu krawędzi poprzecznych (daleko poza kadrem);
jego niepewność obejmuje zakres wartości XV.
Skala pionowa: interpolacja między dwiema liniami o wysokościach znanych z pomiaru bocznego
(dolna krawędź zderzaka 600 mm, przednia krawędź dachu 2300 mm nad jezdnią).
Współrzędne poziome liczone od osi symetrii (znak firmowy), dodatnie ku stronie widocznej.
"""
import statistics

PLATE = 520.0
H_BUMPER_BOTTOM, H_ROOF_LIP = 600.0, 2300.0
XV = (-1500.0, -2500.0, -4000.0, -1e7)       # ostatnia wartość = brak perspektywy

def line_y(line, x):
    (x1, y1), (x2, y2) = line
    return y1 + (y2 - y1) * (x - x1) / (x2 - x1)

def analyse(name, d):
    rows = {}
    for xv in XV:
        s = lambda x: 1.0 / (x - xv)
        k = PLATE / abs(s(d["plate"][0]) - s(d["plate"][1]))
        pos = lambda x: k * (s(d["centre_x"]) - s(x))            # mm od osi symetrii
        r = {}
        for key, x in d["x_points"].items():
            r[key] = pos(x)
        for key, (xa, xb) in d["x_spans"].items():
            r[key] = abs(pos(xb) - pos(xa))
        for key, (x, y) in d["heights"].items():
            yb, yr = line_y(d["bumper_bottom"], x), line_y(d["roof_lip"], x)
            r[key] = H_BUMPER_BOTTOM + (yb - y) / (yb - yr) * (H_ROOF_LIP - H_BUMPER_BOTTOM)
        for key, val in r.items():
            rows.setdefault(key, []).append(val)
    print("\n== %s" % name)
    out = {}
    for key, vals in rows.items():
        out[key] = (statistics.median(vals), min(vals), max(vals))
        print("%-30s %7.0f  (%5.0f .. %5.0f)" % (key, *out[key]))
    return out

S6 = {  # zielony Star 200 na postumencie
    "plate": (299.3, 345.0), "centre_x": 347.3,
    "bumper_bottom": ((243.3, 478.3), (448.3, 496.7)), "roof_lip": ((320.0, 271.7), (496.7, 275.0)),
    "x_points": {"naroze_dalekie": 275.0, "szew_daleki": 280.0, "szew_bliski": 425.0, "naroze_bliskie": 469.3,
                 "lampy_dalekie_srodek": 267.7, "lampy_bliskie_srodek": 392.2, "napis_lewy": 311.7, "napis_prawy": 386.0,
                 "zderzak_koniec_daleki": 242.7, "zderzak_koniec_bliski": 415.7, "zderzak_skos_bliski": 450.0,
                 "wlot_boczny_daleki_zewn": 286.7, "wlot_boczny_daleki_wewn": 300.0},
    "x_spans": {"szerokosc_kabiny": (275.0, 469.3), "plaska_czesc": (280.0, 425.0), "napis_szer": (311.7, 386.0),
                "wlot_gorny_szer": (310.0, 386.7), "wlot_dolny_szer": (309.3, 385.0), "zderzak_plaski_szer": (242.7, 415.7),
                "lampy_odstep_w_parze": (384.3, 400.0), "lampa_srednica": (377.8, 390.8), "znak_srednica": (342.3, 352.3)},
    "heights": {"zderzak_gora": (346.7, 458.0), "lampy_os": (392.0, 478.3), "wlot_dolny_dol": (347.0, 454.0), "wlot_dolny_gora": (347.0, 429.3),
                "wlot_gorny_dol": (347.0, 416.7), "wlot_gorny_gora": (347.0, 401.7), "napis_dol": (347.0, 399.3), "napis_gora": (347.0, 389.3),
                "znak_os": (347.3, 378.3), "przetloczenie_gora_panelu": (363.3, 369.3), "panel_dol": (350.0, 426.7),
                "oslona_gora": (363.3, 347.3), "szyba_dol": (363.3, 343.0), "szyba_gora": (396.7, 280.0),
                "kierunkowskaz_dol": (442.5, 429.3), "kierunkowskaz_gora": (442.5, 413.3)},
}
S3 = {  # zielony z przyczepą (inne podwozie; używany tylko do proporcji przodu kabiny)
    "plate": (186.0, 244.3), "centre_x": 227.3,
    "bumper_bottom": ((143.3, 521.0), (366.7, 523.5)), "roof_lip": ((165.0, 253.3), (386.7, 245.0)),
    "x_points": {"naroze_dalekie": 132.0, "szew_daleki": 142.3, "szew_bliski": 325.0, "naroze_bliskie": 375.0,
                 "lampy_dalekie_srodek": 142.7, "lampy_bliskie_srodek": 301.3, "napis_lewy": 184.0, "napis_prawy": 276.7},
    "x_spans": {"szerokosc_kabiny": (132.0, 375.0), "plaska_czesc": (142.3, 325.0), "napis_szer": (184.0, 276.7),
                "wlot_gorny_szer": (182.7, 278.3), "wlot_dolny_szer": (181.7, 280.0), "lampy_odstep_w_parze": (291.7, 311.0),
                "lampa_srednica": (283.7, 299.7), "znak_srednica": (221.3, 233.3)},
    "heights": {"zderzak_gora": (243.3, 468.3), "lampy_os": (301.0, 485.0), "wlot_dolny_dol": (230.0, 458.3), "wlot_dolny_gora": (230.0, 430.7),
                "wlot_gorny_dol": (230.0, 418.3), "wlot_gorny_gora": (230.0, 403.3), "napis_dol": (230.0, 400.7), "napis_gora": (230.0, 389.3),
                "znak_os": (227.3, 376.7), "oslona_gora": (243.3, 338.3), "szyba_dol": (243.3, 334.0), "szyba_gora": (270.0, 261.7),
                "kierunkowskaz_dol": (350.0, 422.7), "kierunkowskaz_gora": (350.0, 408.3)},
}
if __name__ == "__main__":
    a = analyse("zdjęcie 6 (Star 200, kabina 678)", S6)
    b = analyse("zdjęcie 3 (kabina 678, inne podwozie)", S3)
    print("\n== porównanie dwóch zdjęć (mediany)")
    for key in a:
        if key in b:
            print("%-30s %7.0f %7.0f   różnica %5.1f%%" % (key, a[key][0], b[key][0], 100.0 * (a[key][0] - b[key][0]) / max(1.0, abs(b[key][0]))))
