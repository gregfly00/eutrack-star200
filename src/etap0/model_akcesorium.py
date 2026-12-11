"""Etap 0, krok bezpieczniejszy: oteksturowane pudełko jako akcesorium
(osłona przednia, slot f_grill) dla ciężarówki z gry podstawowej.

Wzorowane na oficjalnym samouczku SCS „Truck accessory". Sprawdza tylko nasz
tor: geometria, materiał, tekstura, paczka. Model zawieszany jest w lokatorze
f_grill ciężarówki z gry, więc jego początek układu to punkt zaczepienia.

    python -I model_akcesorium.py <korzeń_moda> <plik_listy>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scs_pomoc as s  # noqa: E402

KATALOG = "vehicle/truck/upgrade/eutrack_test"

s.start(sys.argv[1])

# Płyta 1,4 × 0,6 m, 15 cm grubości, wysunięta 5 cm przed punkt zaczepienia,
# żeby była widoczna przed fabryczną osłoną.
plyta = s.prostopadloscian("plyta", (-0.70, 0.05, -0.30), (0.70, 0.20, 0.30))
tex = s.tekstura(KATALOG, "eut_box_grill", (0.95, 0.45, 0.05), (0.08, 0.08, 0.08),
                 kratka=8, ramka=(1.0, 1.0, 1.0))
s.material("eut_box_grill", tex, plyta)

root = s.korzen("eut_box_grill", [plyta])
s.eksport(root, KATALOG)
s.zakoncz(sys.argv[2])
