"""Podgląd modelu: rendery z ośmiu stron i tabela pomiaru.

Cycles na CPU (pułapka 7), małe klatki. Widoki z boku, z przodu i z tyłu
są ortogonalne (do porównania proporcji ze zdjęciami), widok 3/4 perspektywiczny.
Bez dodatku SCS: materiały podglądu z materialy.material_podgladu.

    python -I podglad.py [--dane katalog] <katalog_wyjściowy> [--szybko]

Zapisuje: lewy.png, prawy.png, przod.png, tyl.png, trzy_czwarte.png, kabina_przod_lewy.png,
tyl_lewy.png, podwozie_lewy.png (GRE-194/195),
pomiar.md (tabela z pomiar.py) i parametry.txt (skąd wzięto każdą wartość).
--szybko: mniej próbek i mniejsze klatki (do sprawdzania zmian).
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

import geometria as g  # noqa: E402
import materialy  # noqa: E402
import parametry  # noqa: E402
import pomiar  # noqa: E402

SZER, WYS, PROBKI = 640, 360, 16


def kamera(nazwa, polozenie, cel, orto=None, ogniskowa=35.0):
    dane = bpy.data.cameras.new(nazwa)
    if orto:
        dane.type = "ORTHO"
        dane.ortho_scale = orto
    else:
        dane.lens = ogniskowa
    obj = bpy.data.objects.new(nazwa, dane)
    bpy.context.collection.objects.link(obj)
    obj.location = polozenie
    kierunek = Vector(cel) - Vector(polozenie)
    obj.rotation_euler = kierunek.to_track_quat("-Z", "Y").to_euler()
    return obj


def przygotuj_scene(obiekty, szybko=False, slonce_rot=(50.0, 15.0, -35.0)):
    """Materiały podglądu, podłoże, słońce, tło i ustawienia Cycles; zwraca scenę."""
    for o in obiekty:
        o.data.materials.clear()
        o.data.materials.append(materialy.material_podgladu(o["star_material"]))

    podloze = g.prostopadloscian("podloze", (-20, -20, -0.02), (20, 20, 0.0))
    mat_p = bpy.data.materials.new("podloze")
    mat_p.use_nodes = True
    mat_p.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.35, 0.35, 0.33, 1.0)
    podloze.data.materials.append(mat_p)
    slonce = bpy.data.objects.new("slonce", bpy.data.lights.new("slonce", "SUN"))
    slonce.data.energy = 3.5
    slonce.rotation_euler = Euler([math.radians(a) for a in slonce_rot])
    bpy.context.collection.objects.link(slonce)
    swiat = bpy.data.worlds.new("swiat")
    swiat.use_nodes = True
    swiat.node_tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.80, 0.85, 1.0)
    swiat.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8

    scena = bpy.context.scene
    scena.world = swiat
    scena.render.engine = "CYCLES"
    scena.cycles.device = "CPU"
    scena.cycles.samples = 8 if szybko else PROBKI
    scena.render.resolution_x = SZER // 2 if szybko else SZER
    scena.render.resolution_y = WYS // 2 if szybko else WYS
    scena.render.film_transparent = False
    return scena


def main():
    argumenty = parametry.bez_opcji()[1:]
    szybko = "--szybko" in argumenty
    argumenty = [a for a in argumenty if a != "--szybko"]
    wyj = os.path.abspath(argumenty[0])
    os.makedirs(wyj, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = parametry.Parametry(parametry.katalog_danych())
    model, kola, wiersze = pomiar.zbuduj_i_zmierz(p)
    with open(os.path.join(wyj, "pomiar.md"), "w", encoding="utf-8") as f:
        f.write(pomiar.tabela(wiersze, p.katalog) + "\n")
    with open(os.path.join(wyj, "parametry.txt"), "w", encoding="utf-8") as f:
        f.write(p.raport() + "\n")

    scena = przygotuj_scene(model.obiekty + kola, szybko)
    mn, mx = g.obwiednia(model.obiekty + kola)
    srodek = Vector(((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, (mx[2]) / 2))

    dl = mx[1] - mn[1]
    odl = 20.0
    zc = srodek.z
    widoki = {
        "lewy": ((-odl, srodek.y, zc), (0.0, srodek.y, zc), dl * 1.08),
        "prawy": ((odl, srodek.y, zc), (0.0, srodek.y, zc), dl * 1.08),
        "przod": ((0.0, odl, zc), (0.0, 0.0, zc), (mx[2] + 0.2) * 16 / 9 * 1.05),
        "tyl": ((0.0, -odl, zc), (0.0, 0.0, zc), (mx[2] + 0.2) * 16 / 9 * 1.05),
        "trzy_czwarte": ((6.5, 9.0, 3.6), (0.0, srodek.y * 0.5, 1.0), None),
        # kabina z przodu z lewej, jak na zdjęciach przodu 678 (GRE-192/193)
        "kabina_przod_lewy": ((-2.5, 5.0, 1.75), (-0.15, 2.1, 1.4), None),
        # GRE-194/195: tył z lewej (skrzynia, lampy, błotniki tylne) i podwozie nisko z lewej
        "tyl_lewy": ((-5.5, -9.5, 2.6), (0.0, -2.2, 0.9), None),
        "podwozie_lewy": ((-4.2, 1.2, 0.55), (0.0, -0.6, 0.75), None),
    }
    for nazwa, (pol, cel, orto) in widoki.items():
        scena.camera = kamera("kam_" + nazwa, pol, cel, orto=orto, ogniskowa=30.0)
        scena.render.filepath = os.path.join(wyj, nazwa + ".png")
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print("RENDER OK: %s (%.1f s)" % (scena.render.filepath, time.time() - t))
    print("PODGLĄD OK: %s" % wyj)


if __name__ == "__main__":
    main()
