"""Start dodatku SCS dla skryptów modelu etapu 2 (eksport, próba animacji).

Robi to samo co scs_pomoc.start z etapu 0, a dodatkowo wyłącza
procedurę dodatku `object_data_check` (bpy.app.handlers.depsgraph_update_pre),
która w interfejsie śledzi kopiowanie i usuwanie obiektów przez użytkownika.
Bez okna myli ona tworzenie i usuwanie obiektów przez skrypt (np. brył
pomocniczych do odejmowania) z edycją i rzuca wyjątki KeyError
(".scs_connection_storage", nazwa korzenia sprzed zmiany nazwy) - pułapka 18.
Eksport z niej nie korzysta.
"""
import bpy

import scs_pomoc as s


def start(korzen_moda):
    s.start(korzen_moda)
    for h in list(bpy.app.handlers.depsgraph_update_pre):
        if getattr(h, "__module__", "").startswith("io_scs_tools") and h.__name__ == "object_data_check":
            bpy.app.handlers.depsgraph_update_pre.remove(h)
    pozostale = [h.__name__ for h in bpy.app.handlers.depsgraph_update_pre
                 if getattr(h, "__module__", "").startswith("io_scs_tools")]
    print("SCS: wyłączone śledzenie edycji obiektów; pozostałe procedury dodatku:", pozostale)
