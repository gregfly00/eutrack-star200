"""Etap 0, krok właściwy: najprostsza samodzielna ciężarówka z pudełkiem
zamiast kabiny, z własnymi kołami.

To nie jest model Stara. Główne proporcje (rozstaw osi, rozstaw kół, zwisy,
szerokość, wysokość kabiny, opona) są czytane z data/spec.yaml tylko po to,
żeby pudełko miało sensowną skalę; kształt to same prostopadłościany i walce.

Powstają trzy rodzaje modeli:
  vehicle/truck/eutrack_box/truck.*      podwozie i kabina w jednym pliku;
                                         wariant "chassis" pokazuje część chs,
                                         wariant "cabin" część cab (ten sam układ
                                         co w przykładzie SCS: obie definicje
                                         wskazują jeden model, każda swój wariant),
  vehicle/truck/eutrack_box/wheel/*      opona, tarcza i piasta (także jako nakrętki),
                                         każde z wariantami "left" i "right".

    python -I model_ciezarowka.py <korzeń_moda> <plik_listy>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scs_pomoc as s  # noqa: E402

KAT = "vehicle/truck/eutrack_box"
KAT_KOLA = KAT + "/wheel"

mm = lambda klucz: s.wymiar_ze_spec(klucz) / 1000.0  # noqa: E731

# --- parametry (metry, układ Blendera: X w prawo, Y do przodu, Z do góry) ---
ROZSTAW_OSI = mm("rozstaw_osi")                  # 3,40
ROZSTAW_KOL_P = mm("rozstaw_kol_przod")          # 1,85 (szacunek)
ROZSTAW_KOL_T = mm("rozstaw_kol_tyl")            # 1,75 (szacunek)
ZWIS_P = mm("zwis_przedni")                      # 1,25 (szacunek)
ZWIS_T = mm("zwis_tylny")                        # 1,80 (szacunek)
SZEROKOSC = mm("szerokosc")                      # 2,35 (wartość robocza)
WYS_KABINY = mm("wysokosc_kabiny")               # 2,33 (szacunek)
DL_KABINY = mm("dlugosc_kabiny")                 # 1,57 (szacunek)
PODLOGA_SKRZYNI = mm("wysokosc_podlogi_skrzyni") # 1,20 (szacunek)
OPONA_SZER = mm("szerokosc_przekroju_opony_mm")  # 0,235 (szacunek)
# Opona 8,25-20 (spec: ogumienie): obręcz 20" i profil ok. 100% szerokości
# nominalnej 8,25" -> promień = 10" + 8,25" = 463,6 mm. Wyliczenie, nie pomiar.
PROMIEN_KOLA = (10.0 + 8.25) * 0.0254
PROMIEN_OBRECZY = 10.0 * 0.0254

# Początek układu modelu: na jezdni, w połowie rozstawu osi.
Y_OS_P = ROZSTAW_OSI / 2
Y_OS_T = -ROZSTAW_OSI / 2
Y_PRZOD = Y_OS_P + ZWIS_P
Y_TYL = Y_OS_T - ZWIS_T

s.start(sys.argv[1])

# ============================== ciężarówka ==================================
tex_kab = s.tekstura(KAT, "eutbox_cab", (0.10, 0.35, 0.80), (0.85, 0.85, 0.85), kratka=8, ramka=(0.0, 0.0, 0.0))
tex_ram = s.tekstura(KAT, "eutbox_frame", (0.25, 0.25, 0.25), (0.40, 0.40, 0.40), kratka=4)
tex_skrz = s.tekstura(KAT, "eutbox_bed", (0.85, 0.20, 0.10), (0.95, 0.80, 0.30), kratka=16)

szer_ramy = 0.90
z_rama = (PODLOGA_SKRZYNI - 0.40, PODLOGA_SKRZYNI - 0.15)
rama = s.prostopadloscian("rama", (-szer_ramy / 2, Y_TYL, z_rama[0]), (szer_ramy / 2, Y_PRZOD - 0.10, z_rama[1]))
s.material("eutbox_frame", tex_ram, rama)

y_kab_tyl = Y_PRZOD - DL_KABINY
skrzynia = s.prostopadloscian("skrzynia", (-SZEROKOSC / 2 + 0.05, Y_TYL, PODLOGA_SKRZYNI - 0.15),
                              (SZEROKOSC / 2 - 0.05, y_kab_tyl - 0.15, PODLOGA_SKRZYNI + 0.50))
s.material("eutbox_bed", tex_skrz, skrzynia)

kabina = s.prostopadloscian("kabina", (-SZEROKOSC / 2 + 0.10, y_kab_tyl, z_rama[1]),
                            (SZEROKOSC / 2 - 0.10, Y_PRZOD, WYS_KABINY))
s.material("eutbox_cab", tex_kab, kabina)

truck = s.korzen("truck", [rama, skrzynia, kabina], czesci=["chs", "cab"],
                 warianty={"chassis": ["chs"], "cabin": ["cab"]})
s.do_czesci(rama, "chs")
s.do_czesci(skrzynia, "chs")
s.do_czesci(kabina, "cab")

# Lokatory kół: nazwy jak w przykładzie SCS (wheel_<f|r>_<strona>_<oś>,
# strona 0 = lewa, 1 = prawa); wysokość = promień koła, czyli oś nad jezdnią.
for nazwa, x, y in (("wheel_f_0_0", -ROZSTAW_KOL_P / 2, Y_OS_P),
                    ("wheel_f_1_0", ROZSTAW_KOL_P / 2, Y_OS_P),
                    ("wheel_r_0_0", -ROZSTAW_KOL_T / 2, Y_OS_T),
                    ("wheel_r_1_0", ROZSTAW_KOL_T / 2, Y_OS_T)):
    s.lokator(nazwa, (x, y, PROMIEN_KOLA), truck, "chs")

# Kabina na podwoziu i punkty dla kamer oraz wnętrza (położenia orientacyjne).
s.lokator("cabin", (0.0, y_kab_tyl + DL_KABINY / 2, z_rama[1]), truck, "chs")
x_kier = -0.50
s.lokator("driver", (x_kier, Y_PRZOD - 0.80, z_rama[1] + 0.55), truck, "cab")
s.lokator("interior", (x_kier, Y_PRZOD - 0.80, WYS_KABINY - 0.10), truck, "cab")
s.lokator("swheel", (x_kier, Y_PRZOD - 0.45, z_rama[1] + 0.95), truck, "cab")
s.lokator("cam_cabin", (0.0, y_kab_tyl, WYS_KABINY + 0.80), truck, "cab")

# Bryła kolizji: jeden prostopadłościan obejmujący całość nad kołami.
s.lokator_kolizji_prostopadloscian("col_body", (-SZEROKOSC / 2, Y_TYL, z_rama[0]),
                                   (SZEROKOSC / 2, Y_PRZOD, WYS_KABINY), truck, czesc="chs")
s.eksport(truck, KAT)

# ================================ koła ======================================
tex_opona = s.tekstura(KAT_KOLA, "eutbox_tire", (0.05, 0.05, 0.05), (0.15, 0.15, 0.15), kratka=16)
tex_tarcza = s.tekstura(KAT_KOLA, "eutbox_disc", (0.80, 0.80, 0.80), (0.55, 0.55, 0.55), kratka=4)


def kolo(nazwa, promien, szerokosc, tex, bb=False):
    """Model koła z częściami l/r i wariantami left/right (oba walce o osi X)."""
    s.nowa_scena()
    lewy = s.walec_osi_x(nazwa + "_l", promien, szerokosc)
    s.material(nazwa, tex, lewy)
    prawy = s.kopia(lewy, nazwa + "_r")  # z materiałem i warstwami kolorów
    root = s.korzen(nazwa, [lewy, prawy], czesci=["l", "r"],
                    warianty={"left": ["l"], "right": ["r"]})
    s.do_czesci(lewy, "l")
    s.do_czesci(prawy, "r")
    if bb:
        # Lokator "bb" wyznacza promień toczenia i kolizji koła; leży na
        # zewnętrznej krawędzi opony (jak w przykładzie SCS, w części l).
        s.lokator("bb", (szerokosc / 2, -promien, 0.0), root, "l")
    s.eksport(root, KAT_KOLA)


kolo("eutbox_tire", PROMIEN_KOLA, OPONA_SZER, tex_opona, bb=True)
kolo("eutbox_disc", PROMIEN_OBRECZY, OPONA_SZER * 0.8, tex_tarcza)
kolo("eutbox_hub", 0.12, OPONA_SZER * 0.9, tex_tarcza)

s.zakoncz(sys.argv[2])
