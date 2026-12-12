"""Składanie modelu z części: ciężarówka (kabina + podwozie + skrzynia),
lokatory kół i bryły kolizji, modele kół.

Używane przez eksport (eksport.py), podgląd (podglad.py) i pomiar (pomiar.py).
Ten moduł nie zależy od dodatku SCS: zwraca zwykłe obiekty Blendera
z oznaczeniem materiału i części (uklad.oznacz).
"""
import geometria as g
import kabina
import kola
import materialy
import osprzet
import rama
import skrzynia
import zderzak
from uklad import Uklad


class Model:
    """Wynik składania: obiekty ciężarówki i dane lokatorów."""

    def __init__(self, uklad, obiekty, lokatory_kol, lokator_kabiny, kolizje):
        self.uklad = uklad
        self.obiekty = obiekty                # lista obiektów (część "chs" albo "cab")
        self.lokatory_kol = lokatory_kol      # {nazwa: (x, y, z)}
        self.lokator_kabiny = lokator_kabiny  # (x, y, z)
        self.kolizje = kolizje                # {nazwa: (część, od, do)}

    def czesc(self, nazwa):
        return [o for o in self.obiekty if o["star_czesc"] == nazwa]


def zbuduj_ciezarowke(p):
    u = Uklad(p)
    materialy.ustaw_kolory(p)
    rw = rama.wymiary_ramy(p, u)
    obiekty = (kabina.zbuduj(p, u) + rama.zbuduj(p, u) + zderzak.zbuduj(p, u, rw) + osprzet.zbuduj(p, u, rw)
               + skrzynia.zbuduj(p, u))

    # Lokatory kół: nazwy i położenie jak w etapie 0 (wheel_<f|r>_<strona>_<oś>,
    # strona 0 = lewa, 1 = prawa), wysokość = promień koła.
    R = u.promien_kola
    xp, xt = p.m("rozstaw_kol_przod") / 2, p.m("rozstaw_kol_tyl") / 2
    lokatory = {
        "wheel_f_0_0": (-xp, u.y_os_p, R), "wheel_f_1_0": (xp, u.y_os_p, R),
        "wheel_r_0_0": (-xt, u.y_os_t, R), "wheel_r_1_0": (xt, u.y_os_t, R),
    }

    # Lokator "cabin" jak w etapie 0: środek kabiny na wysokości górnej półki ramy.
    # bez detali zewnętrznych (lusterka, daszek, błotniki...): lokator i kolizja
    # zależą tylko od bryły kabiny
    kab = [o for o in obiekty if o["star_czesc"] == "cab" and not o.get("star_detal")]
    mn, mx = g.obwiednia(kab)
    lokator_kabiny = (0.0, (mn[1] + mx[1]) / 2, p.m("gora_ramy_mm"))

    # Kolizja: prostopadłościan kabiny i prostopadłościan podwozia ze skrzynią.
    chs = [o for o in obiekty if o["star_czesc"] == "chs"]
    mn_c, mx_c = g.obwiednia(chs)
    kolizje = {
        "col_kabina": ("cab", tuple(mn), tuple(mx)),
        "col_podwozie": ("chs", (mn_c[0], mn_c[1], p.m("gora_ramy_mm") - p.m("wysokosc_przekroju_ramy_mm")), tuple(mx_c)),
    }
    return Model(u, obiekty, lokatory, lokator_kabiny, kolizje)


def zbuduj_kola(p):
    """({model: [obiekty strony prawej]}, {model: szerokość}) - patrz kola.zbuduj."""
    materialy.ustaw_kolory(p)
    return kola.zbuduj(p, Uklad(p))


def kola_na_lokatorach(p, model):
    """Do podglądu i pomiaru: kopie modeli kół ustawione na lokatorach
    (strona lewa odbita). Zwraca listę obiektów."""
    modele, _ = zbuduj_kola(p)
    wynik = []
    for nazwa_lok, (x, y, z) in sorted(model.lokatory_kol.items()):
        os_kola = nazwa_lok.split("_")[1]  # f albo r
        lewa = nazwa_lok.split("_")[2] == "0"
        for nazwa_modelu, obiekty in modele.items():
            if not nazwa_modelu.startswith(os_kola + "_"):
                continue
            for o in obiekty:
                kopia = g.bpy.data.objects.new("%s_%s" % (nazwa_lok, nazwa_modelu), o.data.copy())
                g.bpy.context.collection.objects.link(kopia)
                if lewa:
                    kopia = g.lustro_x(kopia)
                g.przesun(kopia, (x, y, z))
                kopia["star_material"] = o["star_material"]
                kopia["star_czesc"] = "kolo"
                wynik.append(kopia)
    for obiekty in modele.values():
        for o in obiekty:
            g.usun(o)
    return wynik
