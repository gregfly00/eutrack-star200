"""Podgląd wnętrza kabiny (paczka testowa 1b): widok z fotela kierowcy i widok z zewnątrz przez szybę.

Cycles na CPU (pułapka 7), małe klatki. Bez dodatku SCS: materiały podglądu
z materialy.material_podgladu. Bryły jak w eksporcie (wnetrze.py, scena.py),
w układzie ciężarówki.

  kierowca.png   z punktu oka kierowcy (punkt kamery wnętrza w grze, head_offset 0),
                 kąt widzenia jak camera_fov kamery wnętrza (68 stopni w poziomie),
                 lekko w dół; widać tylko model wnętrza, jak w grze w widoku z kabiny,
  tablica.png    z oka kierowcy na prędkościomierz (węższy kąt),
  przez_szybe.png  z zewnątrz, sprzed kabiny, przez szybę czołową (bez tafli szyb):
                 kabina z zewnątrz i wnętrze w środku,
  z_boku.png     przekrój: wnętrze bez lewej ściany i drzwi, z boku,
  tablica_anim.png  tablica z częściami ruchomymi ustawionymi jak animacja w połowie zakresu
                 (wskazówki w środku skali, lampki zapalone, dźwignia kierunkowskazów w środku):
                 sprawdzenie kierunku obrotu i położenia zera wskazówek.

    python -I podglad_wnetrza.py [--dane katalog] <katalog_wyjściowy> [--szybko]
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Euler, Matrix, Vector  # noqa: E402

import geometria as g  # noqa: E402
import materialy  # noqa: E402
import parametry  # noqa: E402
import scena  # noqa: E402
import wnetrze  # noqa: E402
from podglad import kamera  # noqa: E402
from uklad import Uklad  # noqa: E402

SZER, WYS, PROBKI = 640, 360, 24


def ukryj(obiekty, ukryte):
    for o in obiekty:
        o.hide_render = ukryte


def main():
    argumenty = parametry.bez_opcji()[1:]
    szybko = "--szybko" in argumenty
    argumenty = [a for a in argumenty if a != "--szybko"]
    wyj = os.path.abspath(argumenty[0])
    os.makedirs(wyj, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = parametry.Parametry(parametry.katalog_danych())
    u = Uklad(p)
    model = scena.zbuduj_ciezarowke(p)
    statyczne = wnetrze.zbuduj_statyczne(p, u)
    kosci = wnetrze.zbuduj_ruchome(p, u)
    ruchome = [o for k in kosci.values() for o in k.obiekty]
    wn = statyczne + ruchome
    for o in model.obiekty + wn:
        o.data.materials.clear()
        o.data.materials.append(materialy.material_podgladu(o["star_material"]))
    zewn = [o for o in model.obiekty if o["star_material"] != "szyba"]
    szyby = [o for o in model.obiekty if o["star_material"] == "szyba"]
    oko = Vector(wnetrze.oko(p, u))

    podloze = g.prostopadloscian("podloze", (-30, -30, -0.02), (30, 30, 0.0))
    mat_p = bpy.data.materials.new("podloze")
    mat_p.use_nodes = True
    mat_p.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.35, 0.35, 0.33, 1.0)
    podloze.data.materials.append(mat_p)
    slonce = bpy.data.objects.new("slonce", bpy.data.lights.new("slonce", "SUN"))
    slonce.data.energy = 3.0
    slonce.rotation_euler = Euler((math.radians(40), math.radians(10), math.radians(160)))
    bpy.context.collection.objects.link(slonce)
    lampa = bpy.data.objects.new("lampa", bpy.data.lights.new("lampa", "POINT"))
    lampa.data.energy = 40.0
    lampa.location = oko + Vector((0.5, -0.1, 0.1))
    bpy.context.collection.objects.link(lampa)
    swiat = bpy.data.worlds.new("swiat")
    swiat.use_nodes = True
    swiat.node_tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.80, 0.85, 1.0)
    swiat.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

    sc = bpy.context.scene
    sc.world = swiat
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 8 if szybko else PROBKI
    sc.render.resolution_x = SZER // 2 if szybko else SZER
    sc.render.resolution_y = WYS // 2 if szybko else WYS

    ukryj(szyby, True)
    lewa_sciana = [o for o in statyczne if o.name in ("wn_drzwi_l",)]
    widoki = [
        # nazwa, położenie, cel, ukryte zewnętrzne, ukryte wnętrze, ogniskowa
        ("kierowca", oko, oko + Vector((0.0, 1.0, -0.17)), zewn, [], None),
        ("tablica", oko, wnetrze.Geometria(p, u).wskazniki["predkosciomierz"]["c"], zewn, [], 45.0),
        ("przez_szybe", oko + Vector((0.3, 2.2, 0.45)), oko + Vector((0.0, 0.0, -0.45)), [], [], 30.0),
        ("z_boku", oko + Vector((-4.0, 0.25, -0.2)), oko + Vector((0.0, 0.25, -0.35)), zewn, lewa_sciana, 40.0),
    ]
    for nazwa, pol, cel, bez_zewn, bez_wn, ogn in widoki:
        ukryj(zewn + wn, False)
        ukryj(bez_zewn, True)
        ukryj(bez_wn, True)
        kam = kamera("kam_" + nazwa, tuple(pol), tuple(cel), ogniskowa=ogn or 35.0)
        if ogn is None:
            kam.data.sensor_fit = "HORIZONTAL"
            kam.data.angle = math.radians(68.0)
        kam.data.clip_start = 0.05
        sc.camera = kam
        if nazwa == "z_boku":
            # przekrój: obcięcie lewej ściany płaszczyzną kamery
            kam.data.clip_start = 4.0 - wnetrze.Geometria(p, u).b - oko.x + 0.05
        sc.render.filepath = os.path.join(wyj, nazwa + ".png")
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print("RENDER OK: %s (%.1f s)" % (sc.render.filepath, time.time() - t))
    # części ruchome w połowie zakresu animacji (jak eksport: obrót wokół osi kości, przesuw wzdłuż niej)
    for k in kosci.values():
        if not k.animacja:
            continue
        _, _, _, _, rodzaj, ruch = k.animacja
        glowa, os_ = Vector(k.glowa), (Vector(k.ogon) - Vector(k.glowa)).normalized()
        if rodzaj == "przesuw":
            m = Matrix.Translation(os_ * ruch)
        elif rodzaj == "obrot":
            m = Matrix.Translation(glowa) @ Matrix.Rotation(math.radians(ruch * 0.5), 4, os_) @ Matrix.Translation(-glowa)
        else:
            continue
        for o in k.obiekty:
            o.data.transform(m)
            o.data.update()
    ukryj(zewn + wn, False)
    ukryj(zewn, True)
    w = wnetrze.Geometria(p, u)
    srodek_tab = w.punkt_tablicy(0.45, 0.5)
    kam = kamera("kam_anim", tuple(srodek_tab + w.tab_n * 0.75), tuple(srodek_tab), ogniskowa=40.0)
    kam.data.clip_start = 0.05
    sc.camera = kam
    sc.render.filepath = os.path.join(wyj, "tablica_anim.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER OK: %s" % sc.render.filepath)
    print("PODGLĄD WNĘTRZA OK: %s" % wyj)


if __name__ == "__main__":
    main()
