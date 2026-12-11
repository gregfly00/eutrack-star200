"""Ikona moda dla Menedżera modów: JPG dokładnie 276×162 px (wymóg SCS).

Własny, generowany wzór: tło w kolorze paczki, ukośne pasy i jasne pudełko
pośrodku (pudełko to temat etapu 0). Bez tekstu i bez cudzych grafik.

    python -I ikona_moda.py <plik.jpg> <r> <g> <b>
"""
import sys

import bpy
import numpy as np

SZER, WYS = 276, 162

sciezka = sys.argv[1]
kolor = np.array([float(v) for v in sys.argv[2:5]], dtype=np.float32)

y, x = np.mgrid[0:WYS, 0:SZER]
piksele = np.ones((WYS, SZER, 4), dtype=np.float32)
piksele[..., :3] = kolor
pasy = ((x + y) // 18) % 2 == 0
piksele[pasy, :3] = kolor * 0.75

# pudełko z obwódką
bx0, bx1, by0, by1 = 88, 188, 36, 126
pudelko = (x >= bx0) & (x < bx1) & (y >= by0) & (y < by1)
piksele[pudelko, :3] = (0.93, 0.93, 0.90)
obwodka = pudelko & ((x < bx0 + 5) | (x >= bx1 - 5) | (y < by0 + 5) | (y >= by1 - 5))
piksele[obwodka, :3] = (0.10, 0.10, 0.10)
# „taśma” przez środek pudełka
tasma = pudelko & (abs(x - (bx0 + bx1) // 2) < 7)
piksele[tasma, :3] = kolor

bpy.ops.wm.read_factory_settings(use_empty=True)
obraz = bpy.data.images.new("ikona", SZER, WYS, alpha=False)
obraz.pixels.foreach_set(piksele.ravel())
scena = bpy.context.scene
scena.render.image_settings.file_format = "JPEG"
scena.render.image_settings.quality = 92
obraz.save_render(sciezka, scene=scena)
print("IKONA OK:", sciezka)
