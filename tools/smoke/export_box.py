"""Test toru, krok 1: Blender bez interfejsu + dodatek SCS -> pliki posrednie.

Buduje pudelko, podpina je pod obiekt SCS Root i eksportuje PIM/PIT oraz
teksture TGA z plikiem TOBJ do katalogu, ktory konwerter SCS traktuje jak
korzen moda.

    python -I export_box.py <katalog_korzenia_moda>

Uwagi z testow (2026-12-11, Blender 5.1.2, dodatek v2.4.1.9):
- operator `scene.scs_tools_export_by_scope` wymaga okna 3D i bez interfejsu
  zwraca PASS_THROUGH, wiec eksport idzie bezposrednio przez `exp.pix.export`;
- `exp.batch_export` na koncu wywoluje operator raportu w oknie 3D i tez sie
  wywraca bez interfejsu;
- komunikaty postepu dodatku probuja odswiezyc okno (`wm.redraw_timer`) i bez
  interfejsu rzucaja wyjatek, wiec ponizej sa wylaczane;
- konwerter nie przyjmuje PNG jako zrodla tekstury, tylko TGA.
"""
import os
import sys

import bpy  # musi byc pierwszy: dopiero on udostepnia addon_utils
import addon_utils  # noqa: E402
import numpy as np  # noqa: E402

mod_root = os.path.abspath(sys.argv[1])
model_dir = os.path.join(mod_root, "vehicle", "truck", "star_smoke")
os.makedirs(model_dir, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
if not addon_utils.enable("io_scs_tools", default_set=True):
    sys.exit("Dodatek io_scs_tools nie zostal wlaczony (czy jest w scripts/addons?)")

from io_scs_tools.exp import pix  # noqa: E402
from io_scs_tools.utils import get_scs_globals  # noqa: E402
from io_scs_tools.utils import object as scs_object  # noqa: E402
from io_scs_tools.utils import printout as scs_printout  # noqa: E402

# Bez okna nie ma czego odswiezac: wylacz "natychmiastowe" komunikaty postepu.
scs_printout.immediate_messenger.can_report = lambda timeout: False

get_scs_globals().scs_project_path = mod_root

# --- geometria -----------------------------------------------------------
bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0.0, 0.0, 1.0))
box = bpy.context.active_object
box.name = "star_smoke_box"
bpy.ops.object.select_all(action="DESELECT")
box.select_set(True)
bpy.context.view_layer.objects.active = box
bpy.ops.object.scs_tools_create_scs_root()

# --- eksport modelu ------------------------------------------------------
game_objects = scs_object.sort_out_game_objects_for_export(tuple(bpy.data.objects))
if not game_objects:
    sys.exit("Brak obiektow SCS do eksportu")
for root, objects in game_objects.items():
    root.name = "star_smoke"
    if not pix.export(model_dir, "", root, objects):
        sys.exit("Eksport PIM/PIT nie powiodl sie")

# --- tekstura zrodlowa ---------------------------------------------------
pixels = np.zeros((256, 256, 4), dtype=np.float32)
pixels[..., 0], pixels[..., 1], pixels[..., 3] = 0.9, 0.45, 1.0
pixels[::32] = 0.1
image = bpy.data.images.new("star_smoke", 256, 256, alpha=False)
image.pixels.foreach_set(pixels.ravel())
image.file_format = "TARGA"
image.save(filepath=os.path.join(model_dir, "star_smoke.tga"))
with open(os.path.join(model_dir, "star_smoke.tobj"), "w") as tobj:
    tobj.write("map 2d\tstar_smoke.tga\naddr\n     repeat\n     repeat\n")

print("EKSPORT OK:", sorted(os.listdir(model_dir)))
