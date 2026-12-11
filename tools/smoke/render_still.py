"""Test toru, krok 3: podglad modelu jako render na procesorze.

Przestrzen robocza w chmurze nie ma karty graficznej, wiec jedyny podglad to
Cycles na CPU. 960x540 przy 24 probkach trwa okolo 12 s na dwoch rdzeniach.

    python -I render_still.py <plik_wyjsciowy.png>
"""
import sys
import time

import bpy

out = sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0.0, 0.0, 1.0))
bpy.ops.mesh.primitive_plane_add(size=20.0)
bpy.ops.object.light_add(type="SUN", rotation=(0.8, 0.2, 0.5))
bpy.context.object.data.energy = 4.0
bpy.ops.object.camera_add(location=(6.0, -6.0, 4.0), rotation=(1.1, 0.0, 0.785))

scene = bpy.context.scene
scene.camera = bpy.context.object
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 24
scene.render.resolution_x, scene.render.resolution_y = 960, 540
scene.render.filepath = out

start = time.time()
bpy.ops.render.render(write_still=True)
print("RENDER OK: %.1f s -> %s" % (time.time() - start, out))
