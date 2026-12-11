"""GRE-189: próba eksportu animacji (PIS + PIA) przez dodatek SCS bez interfejsu.

Obiekt testowy, nie część Stara: tarcza wskaźnika i wskazówka obracana
kością szkieletu o 270 stopni w ciągu 2 s. Wymiary to umowna skala obiektu
próbnego (nie wymiary pojazdu), więc nie pochodzą z danych.

Kroki:
  1. siatki tarczy i wskazówki, materiał "guma"/"metal" z katalogu,
  2. szkielet (Armature) z jedną kością "wskazowka"; wskazówka przypięta
     grupą wierzchołków o tej nazwie i modyfikatorem Armature,
  3. akcja z kluczami obrotu kości (kwaterniony),
  4. SCS Root w trybie "anim" z wpisem w inwentarzu animacji,
  5. eksport io_scs_tools.exp.pix.export -> .pim, .pit, .pis, .pia.

    python -I proba_animacji.py <korzeń_moda> <plik_listy>
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "etap0"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scs_pomoc as s  # noqa: E402
import scs_start  # noqa: E402

import bpy  # noqa: E402

import geometria as g  # noqa: E402
import materialy as m  # noqa: E402

KAT = "vehicle/truck/eutrack_s200/proba_anim"
NAZWA = "s200_wskaznik"
ANIMACJA = "obrot"
KLATKI = 48        # 2 s przy 24 kl./s
KAT_OBROTU = 270.0  # stopnie

korzen_moda, plik_listy = sys.argv[1], sys.argv[2]
scs_start.start(korzen_moda)

# Ustawienia eksportu: PIS i PIA domyślnie są włączone; ustawiamy jawnie.
from io_scs_tools.utils import get_scs_globals  # noqa: E402
_gl = get_scs_globals()
_gl.export_pis_file = True
_gl.export_pia_file = True

# 1. tarcza (oś wskazówki to oś Y, tarcza w płaszczyźnie XZ, przodem do -Y)
tarcza = g.walec("tarcza", 0.06, 0.01, srodek=(0.0, 0.005, 0.0), os="y", boki=32)
wskazowka = g.prostopadloscian("wskazowka", (-0.003, -0.004, -0.005), (0.050, -0.001, 0.005))
tex = m.tekstury_scs(s, KAT, ["wnetrze", "obrecz"])
m.material_scs("wnetrze", tex["wnetrze"], tarcza)
m.material_scs("obrecz", tex["obrecz"], wskazowka)

# 2. szkielet z jedną kością wzdłuż osi obrotu (Y)
arm_dane = bpy.data.armatures.new("szkielet")
szkielet = bpy.data.objects.new("szkielet", arm_dane)
bpy.context.collection.objects.link(szkielet)
bpy.context.view_layer.objects.active = szkielet
bpy.ops.object.mode_set(mode="EDIT")
podstawa = arm_dane.edit_bones.new("podstawa")  # kość nieruchoma, dla tarczy
podstawa.head = (0.0, 0.01, 0.0)
podstawa.tail = (0.0, 0.04, 0.0)
kosc = arm_dane.edit_bones.new("wskazowka")
kosc.head = (0.0, 0.0, 0.0)
kosc.tail = (0.0, -0.03, 0.0)
bpy.ops.object.mode_set(mode="OBJECT")

grupa = wskazowka.vertex_groups.new(name="wskazowka")
grupa.add(list(range(len(wskazowka.data.vertices))), 1.0, "REPLACE")
mod = wskazowka.modifiers.new("Armature", "ARMATURE")
mod.object = szkielet
wskazowka.parent = szkielet
# W modelu animowanym każdy wierzchołek musi mieć wagę jakiejś kości, inaczej
# dodatek zgłasza ERROR ("vertices which are not skinned"); tarcza idzie do
# kości nieruchomej.
grupa_t = tarcza.vertex_groups.new(name="podstawa")
grupa_t.add(list(range(len(tarcza.data.vertices))), 1.0, "REPLACE")
mod_t = tarcza.modifiers.new("Armature", "ARMATURE")
mod_t.object = szkielet
tarcza.parent = szkielet

# 3. akcja: obrót kości wokół jej osi Y (kierunek head->tail), kąty Eulera
# z interpolacją liniową. Kwaterniony dodatek eksportuje bez normalizacji
# (interpolacja składowych daje między kluczami macierze ze skalą), więc ich
# nie używamy.
from bpy_extras import anim_utils  # noqa: E402
szkielet.animation_data_create()
akcja = bpy.data.actions.new(ANIMACJA)
szkielet.animation_data.action = akcja
pb = szkielet.pose.bones["wskazowka"]
pb.rotation_mode = "XYZ"
for klatka, ulamek in ((0, 0.0), (KLATKI, 1.0)):
    pb.rotation_euler = (0.0, math.radians(KAT_OBROTU * ulamek), 0.0)
    pb.keyframe_insert("rotation_euler", frame=klatka)
kanaly = anim_utils.action_get_channelbag_for_slot(akcja, szkielet.animation_data.action_slot)
for krzywa in kanaly.fcurves:
    for punkt in krzywa.keyframe_points:
        punkt.interpolation = "LINEAR"
print("AKCJA:", akcja.name, "slot:", szkielet.animation_data.action_slot)

# 4. SCS Root w trybie animowanym
root = s.korzen(NAZWA, [tarcza, wskazowka, szkielet])
root.scs_props.scs_root_animated = "anim"
anim = root.scs_object_animation_inventory.add()
anim.name = ANIMACJA
anim.action = ANIMACJA
anim.anim_start = 0
anim.anim_end = KLATKI
anim.length = KLATKI / 24.0

# 5. eksport; s.eksport zapisuje tylko pliki o nazwie korzenia, więc listę
# uzupełniamy o wszystko, co pojawiło się w katalogu (PIA ma nazwę animacji).
katalog = os.path.join(korzen_moda, KAT)
os.makedirs(katalog, exist_ok=True)
przed = {f: os.path.getmtime(os.path.join(katalog, f)) for f in os.listdir(katalog)}
s.eksport(root, KAT)
for f in sorted(os.listdir(katalog)):
    if f.endswith((".pis", ".pia")) and (f not in przed or os.path.getmtime(os.path.join(katalog, f)) != przed[f]):
        s._zapisz_plik(os.path.join(KAT, f))
s.zakoncz(plik_listy)
