"""Eksport modelu blokowego Stara 200 do plików pośrednich SCS (PIM/PIT/PIC).

Wywoływany przez `bash tools/build.sh star200`. Powstaje sama geometria
(bez definicji pojazdu - to zadanie GRE-188):

  vehicle/truck/eutrack_s200/truck.*      podwozie i kabina w jednym modelu;
                                          część "chs" i "cab", warianty "chassis"
                                          i "cabin" (układ jak w etapie 0),
                                          lokatory kół, lokator "cabin",
                                          dwie bryły kolizji,
  vehicle/truck/eutrack_s200/wheel/*      f_tire, f_disc, f_hub, r_tire, r_disc,
                                          r_hub; każdy z częściami l/r
                                          i wariantami left/right; opony
                                          z lokatorem "bb" (jak w etapie 0).

    python -I eksport.py [--dane katalog] <korzeń_moda> <plik_listy>
"""
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TU, "..", "etap0"))
sys.path.insert(0, TU)
import scs_pomoc as s  # noqa: E402
import scs_start  # noqa: E402

import geometria as g  # noqa: E402
import materialy as m  # noqa: E402
import parametry  # noqa: E402
import scena  # noqa: E402

KAT = "vehicle/truck/eutrack_s200"
KAT_KOLA = KAT + "/wheel"

korzen_moda, plik_listy = parametry.bez_opcji()[1:3]
p = parametry.Parametry(parametry.katalog_danych())
scs_start.start(korzen_moda)

# ============================== ciężarówka ==================================
model = scena.zbuduj_ciezarowke(p)
tekstury = m.tekstury_scs(s, KAT, [o["star_material"] for o in model.obiekty])
for o in model.obiekty:
    m.material_scs(o["star_material"], tekstury[o["star_material"]], o)

truck = s.korzen("truck", model.obiekty, czesci=["chs", "cab"], warianty={"chassis": ["chs"], "cabin": ["cab"]})
for o in model.obiekty:
    s.do_czesci(o, o["star_czesc"])
for nazwa, polozenie in sorted(model.lokatory_kol.items()):
    s.lokator(nazwa, polozenie, truck, "chs")
s.lokator("cabin", model.lokator_kabiny, truck, "chs")
for nazwa, (czesc, od, do) in sorted(model.kolizje.items()):
    s.lokator_kolizji_prostopadloscian(nazwa, od, do, truck, czesc=czesc)
s.eksport(truck, KAT)

# ================================ koła ======================================
s.nowa_scena()
modele, szerokosc = scena.zbuduj_kola(p)
tekstury_kol = m.tekstury_scs(s, KAT_KOLA, [o["star_material"] for ob in modele.values() for o in ob])
for nazwa in sorted(modele):
    prawe = modele[nazwa]
    lewe = []
    for o in prawe:
        lewy = g.lustro_x(o, o.name + "_l")
        lewy["star_material"] = o["star_material"]
        lewe.append(lewy)
        o.name = o.name + "_r"
    for o in prawe + lewe:
        m.material_scs(o["star_material"], tekstury_kol[o["star_material"]], o)
    root = s.korzen(nazwa, prawe + lewe, czesci=["l", "r"], warianty={"left": ["l"], "right": ["r"]})
    for o in prawe:
        s.do_czesci(o, "r")
    for o in lewe:
        s.do_czesci(o, "l")
    if nazwa in szerokosc:
        # jak w etapie 0: na zewnętrznej krawędzi opony, w odległości promienia, w części l
        s.lokator("bb", (szerokosc[nazwa] / 2, -scena.Uklad(p).promien_kola, 0.0), root, "l")
    s.eksport(root, KAT_KOLA)

print(p.raport())
s.zakoncz(plik_listy)
