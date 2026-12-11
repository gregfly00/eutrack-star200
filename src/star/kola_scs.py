"""Eksport modeli kół 8,25-20 do plików SCS (wspólny dla eksport.py i eksport_paczka.py).

Każdy model (f_tire, f_disc, f_hub, r_tire, r_disc, r_hub) ma części l/r
i warianty left/right; opony mają lokator "bb" (jak w etapie 0).
"""
import geometria as g
import materialy as m
import scena


def eksportuj(s, p, katalog):
    s.nowa_scena()
    modele, szerokosc = scena.zbuduj_kola(p)
    tekstury_kol = m.tekstury_scs(s, katalog, [o["star_material"] for ob in modele.values() for o in ob])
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
            # na zewnętrznej krawędzi opony, w odległości promienia, w części l
            s.lokator("bb", (szerokosc[nazwa] / 2, -scena.Uklad(p).promien_kola, 0.0), root, "l")
        s.eksport(root, katalog)
