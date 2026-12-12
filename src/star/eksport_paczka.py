"""Eksport modeli Stara 200 do paczki testowej 1b (cel `star200_test` w build.sh).

Układ według działającego moda (docs/wzorzec_dzialajacego_moda.md, punkt 3):
osobne pliki modelu podwozia i kabiny, każdy z własną kolizją, oraz
wnętrze z prawdziwym modelem (statycznym i animowanym).

  vehicle/truck/eutrack_s200/podwozie.*      podwozie ze skrzynią; lokatory kół
                                             (wheel_f_0_0 ...), lokator "cabin";
                                             kolizja podwozia
  vehicle/truck/eutrack_s200/kabina.*        kabina 678; lokator "interior" w punkcie
                                             oka kierowcy; kolizja kabiny
  vehicle/truck/eutrack_s200/interior/model.*   wnętrze statyczne (+ kolizja pulpitu)
  vehicle/truck/eutrack_s200/interior/anim.*    wnętrze animowane: szkielet z kośćmi
                                             "steering_w" (kierownica), wskazówek, dźwigni
                                             i lampek; po jednej animacji .pia na kość
                                             (lista: wnetrze.zbuduj_ruchome)
  vehicle/truck/eutrack_s200/wheel/*         własne koła 8,25-20 (jak w eksport.py)

Podwozie i kabina leżą w tym samym układzie (początek na jezdni, w połowie
rozstawu osi), tak jak dotąd we wspólnym modelu. Początek układu wnętrza to oko
kierowcy, czyli lokator "interior" kabiny (tak jak w przykładzie SCS).

    python -I eksport_paczka.py [--dane katalog] <korzeń_moda> <plik_listy>
"""
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TU, "..", "etap0"))
sys.path.insert(0, TU)
import scs_pomoc as s  # noqa: E402
import scs_start  # noqa: E402

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import geometria as g  # noqa: E402
import kola_scs  # noqa: E402
import materialy as m  # noqa: E402
import parametry  # noqa: E402
import scena  # noqa: E402
import wnetrze  # noqa: E402
from uklad import Uklad  # noqa: E402

KAT = "vehicle/truck/eutrack_s200"
KAT_WN = KAT + "/interior"
KLATKI = 24  # animacje wskazówek i dźwigni: 1 s; gra mapuje 0..1 animacji na min..max

korzen_moda, plik_listy = parametry.bez_opcji()[1:3]
p = parametry.Parametry(parametry.katalog_danych())
u = Uklad(p)
scs_start.start(korzen_moda)
from io_scs_tools.utils import get_scs_globals  # noqa: E402
get_scs_globals().export_pis_file = True
get_scs_globals().export_pia_file = True

OKO = Vector(wnetrze.oko(p, u))

# ======================= podwozie i kabina (osobne pliki) ====================
model = scena.zbuduj_ciezarowke(p)
tekstury = m.tekstury_scs(s, KAT, [o["star_material"] for o in model.obiekty])
for o in model.obiekty:
    m.material_scs(o["star_material"], tekstury[o["star_material"]], o)

chs = model.czesc("chs")
cab = model.czesc("cab")

chassis = s.korzen("podwozie", chs, czesci=["chs"])
for o in chs:
    s.do_czesci(o, "chs")
for nazwa, polozenie in sorted(model.lokatory_kol.items()):
    s.lokator(nazwa, polozenie, chassis, "chs")
s.lokator("cabin", model.lokator_kabiny, chassis, "chs")
czesc, od, do = model.kolizje["col_podwozie"]
s.lokator_kolizji_prostopadloscian("col_podwozie", od, do, chassis, czesc="chs")
s.eksport(chassis, KAT)

cabin = s.korzen("kabina", cab, czesci=["cab"])
for o in cab:
    s.do_czesci(o, "cab")
s.lokator("interior", tuple(OKO), cabin, "cab")
# Figura kierowcy z gry (widok z zewnątrz) staje w lokatorze "driver"; bez niego
# ląduje w początku układu, czyli pod ramą (test 1b). Położenie względem oka jak
# w przykładzie SCS.
KIEROWCA = OKO + Vector((p.m("kierowca_do_srodka_mm"), p.m("kierowca_przed_okiem_mm"),
                         -p.m("kierowca_pod_okiem_mm")))
s.lokator("driver", tuple(KIEROWCA), cabin, "cab")
czesc, od, do = model.kolizje["col_kabina"]
s.lokator_kolizji_prostopadloscian("col_kabina", od, do, cabin, czesc="cab")
s.eksport(cabin, KAT)

# ================================ koła ======================================
kola_scs.eksportuj(s, p, KAT + "/wheel")

# ========================== wnętrze statyczne ================================
s.nowa_scena()
statyczne = wnetrze.zbuduj_statyczne(p, u)
# materiały części ruchomych też dostają tekstury w katalogu wnętrza (zbiór nazw z próbnej budowy)
proba = wnetrze.zbuduj_ruchome(p, u)
mat_ruchome = {o["star_material"] for kosc in proba.values() for o in kosc.obiekty}
for kosc in proba.values():
    for o in kosc.obiekty:
        g.usun(o)
for o in statyczne:
    g.przesun(o, tuple(-OKO))
tekstury_wn = m.tekstury_scs(s, KAT_WN, sorted({o["star_material"] for o in statyczne} | mat_ruchome))
for o in statyczne:
    m.material_scs(o["star_material"], tekstury_wn[o["star_material"]], o)
model_wn = s.korzen("model", statyczne)
pulpit = next(o for o in statyczne if o.name == "pulpit")
mn, mx = g.obwiednia([pulpit])
s.lokator_kolizji_prostopadloscian("col_pulpit", tuple(mn), tuple(mx), model_wn)
s.eksport(model_wn, KAT_WN)
print("TRÓJKĄTY WNĘTRZA STATYCZNEGO: %d" % g.liczba_trojkatow(statyczne))

# ========================== wnętrze animowane ================================
# Szkielet: każda część ruchoma na własnej kości (pułapka 19: każdy wierzchołek
# musi mieć wagę kości; obroty jako kąty Eulera z interpolacją liniową).
# Każda animacja to osobna akcja z kluczami tylko jednej kości, więc plik .pma
# zawiera tylko jej kanał (jak animacje wskaźników w przykładzie SCS).
s.nowa_scena()
ruchome = wnetrze.zbuduj_ruchome(p, u)
arm_dane = bpy.data.armatures.new("szkielet")
szkielet = bpy.data.objects.new("szkielet", arm_dane)
bpy.context.collection.objects.link(szkielet)
bpy.context.view_layer.objects.active = szkielet
bpy.ops.object.mode_set(mode="EDIT")
for nazwa_kosci, kosc in sorted(ruchome.items()):
    eb = arm_dane.edit_bones.new(nazwa_kosci)
    eb.head = Vector(kosc.glowa) - OKO
    eb.tail = Vector(kosc.ogon) - OKO
bpy.ops.object.mode_set(mode="OBJECT")

czesci_anim = []
for nazwa_kosci, kosc in sorted(ruchome.items()):
    for o in kosc.obiekty:
        g.przesun(o, tuple(-OKO))
        m.material_scs(o["star_material"], tekstury_wn[o["star_material"]], o)
        grupa = o.vertex_groups.new(name=nazwa_kosci)
        grupa.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
        mod = o.modifiers.new("Armature", "ARMATURE")
        mod.object = szkielet
        o.parent = szkielet
        czesci_anim.append(o)
print("TRÓJKĄTY WNĘTRZA ANIMOWANEGO: %d" % g.liczba_trojkatow(czesci_anim))

from bpy_extras import anim_utils  # noqa: E402
szkielet.animation_data_create()
for pb in szkielet.pose.bones:
    pb.rotation_mode = "XYZ"
animacje = []   # (nazwa, klatka końcowa)
for nazwa_kosci, kosc in sorted(ruchome.items()):
    if not kosc.animacja:
        continue
    plik, atrybut, a_min, a_max, rodzaj, ruch = kosc.animacja
    akcja = bpy.data.actions.new(plik)
    szkielet.animation_data.action = akcja
    pb = szkielet.pose.bones[nazwa_kosci]
    if rodzaj == "przesuw":
        # lampka: dwa stany (wiki SCS: wskaźniki mają tylko dwie klatki kluczowe)
        koniec = 1
        for klatka, d in ((0, 0.0), (1, ruch)):
            pb.location = (0.0, d, 0.0)
            pb.keyframe_insert("location", frame=klatka)
        pb.location = (0.0, 0.0, 0.0)
    else:
        koniec = KLATKI
        for klatka in range(0, KLATKI + 1, 2):
            t = klatka / KLATKI
            kat = ruch * t if rodzaj == "obrot" else ruch * (t - 0.5)
            pb.rotation_euler = (0.0, math.radians(kat), 0.0)
            pb.keyframe_insert("rotation_euler", frame=klatka)
        pb.rotation_euler = (0.0, 0.0, 0.0)
    kanaly = anim_utils.action_get_channelbag_for_slot(akcja, szkielet.animation_data.action_slot)
    for krzywa in kanaly.fcurves:
        for punkt in krzywa.keyframe_points:
            punkt.interpolation = "LINEAR"
    animacje.append((plik, koniec))
    print("ANIMACJA %s: %s %s..%s, kość %s, %s %.3f" % (plik, atrybut, a_min, a_max, nazwa_kosci, rodzaj, ruch))

anim_root = s.korzen("anim", czesci_anim + [szkielet])
anim_root.scs_props.scs_root_animated = "anim"
for plik, koniec in animacje:
    wpis = anim_root.scs_object_animation_inventory.add()
    wpis.name = plik
    wpis.action = plik
    wpis.anim_start = 0
    wpis.anim_end = koniec
    wpis.length = 1.0

katalog = os.path.join(korzen_moda, KAT_WN)
przed = {f: os.path.getmtime(os.path.join(katalog, f)) for f in os.listdir(katalog)}
s.eksport(anim_root, KAT_WN)
for f in sorted(os.listdir(katalog)):
    if f.endswith(".pia") and f[:-4] in {a for a, _ in animacje}:
        s._zapisz_plik(os.path.join(KAT_WN, f))

print("OKO KIEROWCY (układ modelu, Blender X/Y/Z): %.3f %.3f %.3f" % tuple(OKO))
print(p.raport())
s.zakoncz(plik_listy)
