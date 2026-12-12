"""Wspólne funkcje skryptów etapu 0: Blender bez interfejsu + dodatek SCS.

Moduł zbiera obejścia opisane w CLAUDE.md (pułapki 1-4) i wzorzec z
`tools/smoke/export_box.py`, tak żeby skrypty modeli zajmowały się tylko
geometrią. Wszystko, co powstaje, to nasza własna geometria i tekstury
generowane kodem.

Układ współrzędnych w Blenderze (dodatek przelicza go przy eksporcie na układ gry):
    X - w prawo (patrząc w kierunku jazdy), Y - do przodu, Z - do góry.
W grze to odpowiednio X, -Z, Y.

Każdy skrypt modelu zapisuje listę plików, które wyprodukował
(ścieżki względne wobec korzenia moda), żeby `tools/build.sh` pakował
dokładnie to, co powstało w tym przebiegu, a nie pozostałości po starszych.
"""
import math
import os
import sys

import bpy  # musi być pierwszy: dopiero on udostępnia addon_utils
import addon_utils  # noqa: E402
import numpy as np  # noqa: E402

_wyprodukowane = []
_korzen_moda = None


def start(korzen_moda):
    """Czysta scena, włączony dodatek SCS, ustawiony katalog projektu."""
    global _korzen_moda
    _korzen_moda = os.path.abspath(korzen_moda)
    os.makedirs(_korzen_moda, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not addon_utils.enable("io_scs_tools", default_set=True):
        sys.exit("Dodatek io_scs_tools nie został włączony (czy jest w scripts/addons?)")

    from io_scs_tools.utils import get_scs_globals
    from io_scs_tools.utils import printout as scs_printout

    # Bez okna nie ma czego odświeżać (pułapka 4).
    scs_printout.immediate_messenger.can_report = lambda timeout: False
    get_scs_globals().scs_project_path = _korzen_moda


def _zapisz_plik(sciezka_wzgledna):
    _wyprodukowane.append(sciezka_wzgledna.replace(os.sep, "/").lstrip("/"))


def _aktywuj(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


# --- dane z data/spec.yaml ------------------------------------------------

def wymiar_ze_spec(klucz, plik=None):
    """Liczba `wartosc` pierwszego wpisu `klucz` w data/spec.yaml.

    Prosty odczyt bez biblioteki YAML (venv Blendera jej nie ma, a tor nie
    pobiera niczego ponad setup_cloud.sh). Obsługuje oba zapisy używane w pliku:
    `klucz: {wartosc: N, ...}` oraz `klucz:` z `wartosc: N` w następnym wierszu.
    """
    import re
    if plik is None:
        plik = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "spec.yaml")
    wiersze = open(plik, encoding="utf-8").read().splitlines()
    for i, w in enumerate(wiersze):
        m = re.match(r"^\s*%s:\s*(.*)$" % re.escape(klucz), w)
        if not m:
            continue
        reszta = m.group(1) or (wiersze[i + 1] if i + 1 < len(wiersze) else "")
        liczba = re.search(r"wartosc:\s*([0-9]+(?:\.[0-9]+)?)", reszta)
        if liczba:
            return float(liczba.group(1))
    sys.exit("Brak liczbowej wartości '%s' w %s" % (klucz, plik))


# --- tekstury -------------------------------------------------------------

def tekstura(katalog_wzgledny, nazwa, kolor_a, kolor_b, kratka=8, ramka=None, rozmiar=256, alfa=None):
    """Generuje teksturę TGA w kratkę (własny wzór) i plik TOBJ obok.

    kolor_a, kolor_b: RGB 0..1. ramka: kolor obwódki pól albo None.
    alfa: None = TGA bez kanału alfa (jak dotąd); liczba 0..1 = TGA 32-bitowa
    z tą wartością alfa (w shaderach SCS alfa tekstury bazowej to zwykle maska
    odblasku i odbić otoczenia).
    Zwraca ścieżkę tekstury w zapisie dodatku SCS ("//katalog/nazwa.tga").
    """
    katalog = os.path.join(_korzen_moda, katalog_wzgledny)
    os.makedirs(katalog, exist_ok=True)

    y, x = np.mgrid[0:rozmiar, 0:rozmiar]
    pole = rozmiar // kratka
    wzor = ((x // pole + y // pole) % 2).astype(bool)
    piksele = np.ones((rozmiar, rozmiar, 4), dtype=np.float32)
    piksele[..., :3] = np.where(wzor[..., None], np.array(kolor_a), np.array(kolor_b))
    if ramka is not None:
        brzeg = ((x % pole) < 2) | ((y % pole) < 2)
        piksele[brzeg, :3] = ramka

    if alfa is not None:
        piksele[..., 3] = alfa
    obraz = bpy.data.images.new(nazwa, rozmiar, rozmiar, alpha=alfa is not None)
    obraz.pixels.foreach_set(piksele.ravel())
    obraz.file_format = "TARGA"
    obraz.filepath_raw = os.path.join(katalog, nazwa + ".tga")
    obraz.save(filepath=os.path.join(katalog, nazwa + ".tga"))
    with open(os.path.join(katalog, nazwa + ".tobj"), "w") as tobj:
        tobj.write("map 2d\t%s.tga\naddr\n     repeat\n     repeat\n" % nazwa)

    _zapisz_plik(os.path.join(katalog_wzgledny, nazwa + ".tga"))
    _zapisz_plik(os.path.join(katalog_wzgledny, nazwa + ".tobj"))
    return "//" + katalog_wzgledny.replace(os.sep, "/").strip("/") + "/" + nazwa + ".tga"


def tekstura_obraz(katalog_wzgledny, nazwa, piksele, alfa=None):
    """Tekstura TGA+TOBJ z gotowej tablicy pikseli (H, W, 4), 0..1, sRGB, wiersz 0 = dół
    (np. tarcze wskaźników z src/star/wnetrze_tarcze.py). alfa jak w tekstura().
    Zwraca ścieżkę tekstury w zapisie dodatku SCS."""
    katalog = os.path.join(_korzen_moda, katalog_wzgledny)
    os.makedirs(katalog, exist_ok=True)
    wys, szer = piksele.shape[:2]
    dane = np.array(piksele, dtype=np.float32, copy=True)
    dane[..., 3] = 1.0 if alfa is None else alfa
    obraz = bpy.data.images.new(nazwa, szer, wys, alpha=alfa is not None)
    obraz.pixels.foreach_set(dane.ravel())
    obraz.file_format = "TARGA"
    obraz.filepath_raw = os.path.join(katalog, nazwa + ".tga")
    obraz.save(filepath=os.path.join(katalog, nazwa + ".tga"))
    with open(os.path.join(katalog, nazwa + ".tobj"), "w") as tobj:
        tobj.write("map 2d\t%s.tga\naddr\n     repeat\n     repeat\n" % nazwa)
    _zapisz_plik(os.path.join(katalog_wzgledny, nazwa + ".tga"))
    _zapisz_plik(os.path.join(katalog_wzgledny, nazwa + ".tobj"))
    return "//" + katalog_wzgledny.replace(os.sep, "/").strip("/") + "/" + nazwa + ".tga"


# --- materiały ------------------------------------------------------------

def material(nazwa, sciezka_tekstury, obiekt):
    """Materiał SCS z presetem "dif" (efekt eut2.dif) i naszą teksturą.

    Preset "dif" nie wymaga tekstury odbić z zasobów gry, więc konwerter
    nie potrzebuje niczego spoza moda.
    """
    from io_scs_tools.internals import shader_presets as _shader_presets
    from io_scs_tools.internals.containers import config as _config
    from io_scs_tools.utils import material as _material_utils
    from io_scs_tools.utils import path as _path_utils

    # Bez interfejsu biblioteka presetów nie wczytuje się sama.
    if not _shader_presets.has_preset("dif"):
        _config.update_shader_presets_path(_path_utils.get_shader_presets_filepath())

    mat = bpy.data.materials.new(nazwa)
    obiekt.data.materials.append(mat)
    _aktywuj(obiekt)
    obiekt.active_material_index = len(obiekt.data.materials) - 1

    sekcja = _shader_presets.get_section("dif")
    if sekcja is None:
        sys.exit("Brak presetu shadera 'dif' w dodatku SCS")
    mat.scs_props.mat_effect_name = sekcja.get_prop_value("Effect")
    _material_utils.set_shader_data_to_material(mat, sekcja)
    mat.scs_props.active_shader_preset_name = "dif"
    mat.scs_props.shader_texture_base = sciezka_tekstury
    # Tekstura ma czytać współrzędne z warstwy UV siatki (bez okna nikt jej nie wskaże).
    warstwa_uv = obiekt.data.uv_layers.active.name
    for mapowanie in mat.scs_props.shader_texture_base_uv:
        mapowanie.value = warstwa_uv

    # Warstwy kolorów wierzchołków Col i Col_alpha z neutralną wartością (0,5),
    # inaczej dodatek ostrzega i podstawia własne.
    bpy.ops.mesh.scs_tools_add_vertex_colors_to_active()
    return mat


# --- geometria ------------------------------------------------------------

def prostopadloscian(nazwa, od, do):
    """Prostopadłościan od narożnika `od` do narożnika `do` (metry, układ Blendera)."""
    srodek = tuple((a + b) / 2 for a, b in zip(od, do))
    wymiar = tuple(abs(b - a) for a, b in zip(od, do))
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=srodek)
    obj = bpy.context.active_object
    obj.name = nazwa
    obj.scale = wymiar
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return obj


def walec_osi_x(nazwa, promien, szerokosc, srodek=(0.0, 0.0, 0.0), boki=24):
    """Walec o osi X (oś koła), zastosowane przekształcenia."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=boki, radius=promien, depth=szerokosc,
                                        location=srodek, rotation=(0.0, math.pi / 2, 0.0))
    obj = bpy.context.active_object
    obj.name = nazwa
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return obj


# --- obiekty SCS ----------------------------------------------------------

def korzen(nazwa, dzieci, czesci=None, warianty=None):
    """Tworzy SCS Root, podpina dzieci, zakłada części i warianty.

    czesci: lista nazw części (pierwsza zastępuje domyślną "defaultpart"),
    warianty: słownik {nazwa_wariantu: [części widoczne]}.
    Przynależność obiektu do części ustawia się osobno (`do_czesci`).
    """
    from io_scs_tools.internals import inventory as _inventory

    _aktywuj(dzieci[0])
    for d in dzieci:
        d.select_set(True)
    bpy.ops.object.scs_tools_create_scs_root()
    root = bpy.context.active_object
    root.name = nazwa
    _aktywuj(root)

    if czesci:
        root.scs_object_part_inventory[0].name = czesci[0]
        for c in czesci[1:]:
            _inventory.add_item(root.scs_object_part_inventory, c)
    if warianty:
        inw = root.scs_object_variant_inventory
        while len(inw) < len(warianty):
            inw.add()
        for (nazwa_w, widoczne), wariant in zip(warianty.items(), inw):
            wariant.name = nazwa_w
            for c in czesci:
                wpis = next((p for p in wariant.parts if p.name == c), None)
                if wpis is None:
                    wpis = wariant.parts.add()
                    wpis.name = c
                wpis.include = c in widoczne
    return root


def do_czesci(obj, czesc):
    obj.scs_props.scs_part = czesc


def lokator(nazwa, polozenie, rodzic, czesc=None, hookup=""):
    """Lokator typu Model (punkt zaczepienia), bez obrotu."""
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=polozenie)
    obj = bpy.context.active_object
    obj.name = nazwa
    obj.scs_props.empty_object_type = "Locator"
    obj.scs_props.locator_type = "Model"
    if hookup:
        obj.scs_props.locator_model_hookup = hookup
    obj.parent = rodzic
    if czesc:
        obj.scs_props.scs_part = czesc
    return obj


def kopia(obj, nazwa):
    """Kopia obiektu z własną siatką (materiały i warstwy kolorów zostają)."""
    nowy = obj.copy()
    nowy.data = obj.data.copy()
    nowy.name = nazwa
    bpy.context.collection.objects.link(nowy)
    return nowy


def lokator_kolizji_prostopadloscian(nazwa, od, do, rodzic, masa=1.0, czesc=None):
    """Lokator kolizji typu Box (do pliku PIC -> PMC)."""
    srodek = tuple((a + b) / 2 for a, b in zip(od, do))
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=srodek)
    obj = bpy.context.active_object
    obj.name = nazwa
    obj.scs_props.empty_object_type = "Locator"
    obj.scs_props.locator_type = "Collision"
    obj.scs_props.locator_collider_type = "Box"
    obj.scs_props.locator_collider_centered = True  # położenie = środek bryły
    obj.scs_props.locator_collider_box_x = abs(do[0] - od[0])
    obj.scs_props.locator_collider_box_y = abs(do[1] - od[1])
    obj.scs_props.locator_collider_box_z = abs(do[2] - od[2])
    obj.scs_props.locator_collider_mass = masa
    obj.parent = rodzic
    if czesc:
        obj.scs_props.scs_part = czesc
    return obj


# --- eksport --------------------------------------------------------------

def eksport(root, katalog_wzgledny):
    """Eksport PIM/PIT (i PIC/PIS, jeśli są) jednego obiektu SCS Root (pułapka 3)."""
    from io_scs_tools.exp import pix
    from io_scs_tools.utils import object as scs_object

    katalog = os.path.join(_korzen_moda, katalog_wzgledny)
    os.makedirs(katalog, exist_ok=True)
    przed = {f: os.path.getmtime(os.path.join(katalog, f)) for f in os.listdir(katalog)}

    obiekty = scs_object.sort_out_game_objects_for_export(tuple(root.children_recursive) + (root,))
    if root not in obiekty:
        sys.exit("Obiekt %s nie jest gotowy do eksportu" % root.name)
    if not pix.export(katalog, "", root, obiekty[root]):
        sys.exit("Eksport %s nie powiódł się" % root.name)

    for f in sorted(os.listdir(katalog)):
        sciezka = os.path.join(katalog, f)
        if os.path.splitext(f)[0] == root.name and f.endswith((".pim", ".pit", ".pic", ".pis")):
            if f not in przed or os.path.getmtime(sciezka) != przed[f]:
                _zapisz_plik(os.path.join(katalog_wzgledny, f))


def nowa_scena():
    """Usuwa obiekty z poprzedniego modelu, zostawia ustawienia dodatku."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)


def zakoncz(plik_listy):
    """Zapisuje listę wyprodukowanych plików (jedna ścieżka na wiersz)."""
    with open(plik_listy, "w") as f:
        for p in sorted(set(_wyprodukowane)):
            f.write(p + "\n")
    print("EKSPORT OK: %d plików" % len(set(_wyprodukowane)))
