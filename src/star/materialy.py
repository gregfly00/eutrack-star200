"""Materiały modelu: cztery rodzaje SCS (lakier, guma, metal, szyba) ustawiane skryptem.

Rodzaj = preset shadera z biblioteki dodatku SCS (shader_presets.txt) plus
nasze wartości atrybutów. Wybór (GRE-187, opis w CLAUDE.md, pułapka 17):

  lakier -> "truckpaint" (eut2.truckpaint), bez dodatkowych odmian (flavors).
            Shader lakieru ciężarówek; gra nakłada na niego kolor lakieru
            wybranego w warsztacie. Wymaga tekstury odbić - preset wskazuje
            zasób gry /material/environment/vehicle_reflection (odwołanie,
            nie kopia; konwerter go nie sprawdza).
  guma   -> "dif" (eut2.dif): sama tekstura, bez odblasku z tekstury.
            Opony, wykładzina, drewniana podłoga skrzyni (matowe).
  metal  -> "dif.spec" (eut2.dif.spec): odblask sterowany kanałem alfa
            tekstury; bez odbić otoczenia, więc nie potrzebuje zasobów gry.
            Rama, osie, zbiornik, obręcze, zderzak.
  szyba  -> "glass" (eut2.glass): przezroczystość, zabarwienie (tint) i
            odbicia; teksturę bazową dajemy własną (preset podsuwa
            /vehicle/truck/share/glass_ex z gry), teksturę odbić zostawiamy
            z presetu (zasób gry, jak przy lakierze).

Kolory są wyborem do podglądu i do tekstur blokowych (jednolity kolor,
generowany skryptem), nie wymiarem, więc są tutaj, a nie w danych.

Lakier kabiny (GRE-193, poprawka po teście 1c, gdzie kabina w grze wyglądała na
szaro-fioletową z mocnym odbiciem nieba):
  - W shaderze truckpaint kolor tekstury bazowej jest MNOŻONY przez kolor lakieru
    z definicji (base_color z paint_job), a kanał alfa tekstury bazowej jest maską
    odblasku i odbić otoczenia (tak buduje ten shader dodatek SCS: węzeł
    "BasePaintMult" mnoży kolor tekstury przez kolor lakieru, a "Weighted Alpha"
    z alfy tekstury steruje odbiciem). We wzorcu SCS tekstura lakierowanej części
    jest prawie biała (ok. 0,9) z alfą ok. 0,8, a materiał ma env_factor 0,3.
  - Kolory w definicjach SCS są liniowe (wzorzec: base_color 0,0664 dla ciemnej
    szarości). Dotąd tekstura miała ciemną zieleń (0,16; 0,34; 0,20 w sRGB), lakier
    tę samą trójkę jako kolor liniowy, a alfa tekstury była pełna (1,0): kolor
    bazowy wychodził bardzo ciemny, a odbicie nieba w pełnej sile - stąd szary fiolet.
  - Teraz: zieleń z zdjęć (sRGB) jest w teksturze, lakier w definicjach jest biały
    (1, 1, 1), więc kolor wychodzi ten sam bez względu na to, czy gra nakłada
    lakier na dany model; alfa tekstury 0,3 ogranicza odbicie (nasz materiał nie
    ma atrybutu env_factor, bo preset dodatku go nie zawiera, więc maską jest alfa).

Materiały do podglądu (Cycles) są osobne: zwykły Principled BSDF w tych
samych kolorach, bez dodatku SCS.
"""
import os
import sys

import bpy

# rodzaj -> (preset SCS, atrybuty shadera ustawiane po presecie)
RODZAJE = {
    "lakier": ("truckpaint", {}),
    "guma": ("dif", {"specular": (0.05, 0.05, 0.05), "shininess": 5.0}),
    "metal": ("dif.spec", {"specular": (0.5, 0.5, 0.5), "shininess": 60.0}),
    "szyba": ("glass", {"tint": (0.80, 0.86, 0.86), "tint_opacity": 0.15}),
}

# alfa tekstury bazowej (maska odblasku i odbić) dla materiałów, które jej potrzebują;
# pozostałe tekstury są bez kanału alfa (jak dotąd)
ALFA = {
    "lakier_kabiny": 0.3,
    # GRE-194/195: każda lakierowana część jak kabina (pułapka 23): kolor w teksturze,
    # niska alfa ogranicza odbicie nieba
    "lakier_skrzyni": 0.3,
}

# materiał -> (rodzaj, kolor tekstury RGB 0..1, sRGB)
MATERIALY = {
    # zieleń kabiny z próbek zdjęć nr 6 i nr 3 (nasłonecznione drzwi i czoło, uśrednione:
    # ok. (16..25, 99..191, 63..126) w 8 bitach); patrz opis lakieru wyżej
    "lakier_kabiny": ("lakier", (0.07, 0.50, 0.32)),
    # skrzynia i tylne błotniki: kolor z parametru kolor_skrzyni_srgb (ustaw_kolory niżej);
    # tu wartość zapasowa
    "lakier_skrzyni": ("lakier", (0.22, 0.27, 0.29)),
    # podwozie, zderzak, zbiornik: czarne jak na zdjęciu nr 6 (próbki ok. 17..24 w 8 bitach)
    "rama": ("metal", (0.05, 0.05, 0.055)),
    # tarcze kół: czarne (zdjęcie nr 6; pomarańczowy Star z boku ma jasnoszare)
    "obrecz": ("metal", (0.06, 0.06, 0.06)),
    "piasta": ("metal", (0.10, 0.10, 0.10)),           # kołpaki i nakrętki
    "opona": ("guma", (0.05, 0.05, 0.05)),
    "drewno": ("guma", (0.42, 0.30, 0.18)),
    "wydech": ("metal", (0.20, 0.19, 0.18)),           # rura wydechowa i tłumik
    "lampa_tylna": ("metal", (0.70, 0.06, 0.04)),      # czerwone klosze tylnych lamp
    "tablica_rej": ("guma", (0.88, 0.88, 0.85)),       # pusta tablica rejestracyjna (bez napisu)
    "wnetrze": ("guma", (0.18, 0.18, 0.17)),
    "szyba": ("szyba", (0.60, 0.66, 0.68)),
    # wnętrze kabiny (paczka testowa 1b): kolory z opisu zdjęć wnętrza w spec.yaml
    "pulpit": ("guma", (0.42, 0.43, 0.42)),            # szary pulpit
    "tablica": ("guma", (0.06, 0.06, 0.06)),           # ciemna płyta tablicy
    "tarcza": ("guma", (0.92, 0.86, 0.52)),            # jasnożółta tarcza prędkościomierza
    "wskazowka": ("guma", (0.90, 0.12, 0.05)),
    "obicie": ("guma", (0.03, 0.03, 0.03)),            # czarne obicie fotela
    "kierownica": ("guma", (0.05, 0.05, 0.05)),
    # detale kabiny 678 (GRE-192/193)
    "guma_czarna": ("guma", (0.03, 0.03, 0.03)),       # uszczelki, szczeliny wlotów, napis, wycieraczki
    "lampa": ("metal", (0.86, 0.86, 0.82)),            # klosze reflektorów i lamp obrysowych
    "kierunkowskaz": ("metal", (0.95, 0.42, 0.05)),    # pomarańczowe klosze
    "chrom": ("metal", (0.72, 0.72, 0.72)),            # obręcze lamp, lusterka, uchwyty klamek
}


def ustaw_kolory(p):
    """Kolory zależne od danych (GRE-195): kolor skrzyni z parametru `kolor_skrzyni_srgb`
    (trójka 0..1 w sRGB, data/parametry_robocze.yaml). Wołane przed budową modelu."""
    kolor = p.wartosc("kolor_skrzyni_srgb")
    MATERIALY["lakier_skrzyni"] = (MATERIALY["lakier_skrzyni"][0], tuple(float(c) for c in kolor))


def rodzaj(nazwa_materialu):
    return MATERIALY[nazwa_materialu][0]


# --- podgląd (Cycles, bez dodatku SCS) ------------------------------------

def _liniowy(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def material_podgladu(nazwa):
    """Principled BSDF w kolorze materiału (raz na nazwę)."""
    mat = bpy.data.materials.get("podglad_" + nazwa)
    if mat:
        return mat
    rodz, kolor = MATERIALY[nazwa]
    mat = bpy.data.materials.new("podglad_" + nazwa)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = tuple(_liniowy(c) for c in kolor) + (1.0,)
    bsdf.inputs["Roughness"].default_value = {"lakier": 0.35, "guma": 0.9, "metal": 0.45, "szyba": 0.05}[rodz]
    if nazwa in ("lampa", "kierunkowskaz", "lampa_tylna"):
        bsdf.inputs["Roughness"].default_value = 0.2
        bsdf.inputs["Emission Color"].default_value = tuple(_liniowy(c) for c in kolor) + (1.0,)
        bsdf.inputs["Emission Strength"].default_value = 0.15
    if rodz == "metal":
        bsdf.inputs["Metallic"].default_value = 0.6
    if rodz == "szyba":
        bsdf.inputs["Base Color"].default_value = (0.02, 0.03, 0.035, 1.0)
        bsdf.inputs["Specular IOR Level"].default_value = 0.8
    mat.diffuse_color = tuple(_liniowy(c) for c in kolor) + (1.0,)
    return mat


# --- materiały SCS do eksportu ---------------------------------------------

def _biblioteka_presetow():
    """Wczytuje bibliotekę presetów bez interfejsu (pułapka 9)."""
    from io_scs_tools.internals import shader_presets as _sp
    from io_scs_tools.internals.containers import config as _config
    from io_scs_tools.utils import path as _path_utils
    if not _sp.has_preset("dif"):
        _config.update_shader_presets_path(_path_utils.get_shader_presets_filepath())
    return _sp


def material_scs(nazwa, sciezka_tekstury, obiekt):
    """Materiał SCS rodzaju z katalogu, z naszą teksturą bazową, przypisany do obiektu.

    Ten sam materiał (po nazwie) jest współdzielony między obiektami. Ustawia
    mapowanie UV wszystkich współrzędnych tekstury bazowej (truckpaint czyta ją
    z trzech: 0, 1, 2) na aktywną warstwę UV siatki (pułapka 10) i dodaje warstwy
    kolorów wierzchołków Col/Col_alpha.
    """
    from io_scs_tools.utils import material as _material_utils

    _sp = _biblioteka_presetow()
    preset, atrybuty = RODZAJE[MATERIALY[nazwa][0]]
    warstwa_uv = obiekt.data.uv_layers.active.name

    mat = bpy.data.materials.get(nazwa)
    nowy = mat is None
    if nowy:
        mat = bpy.data.materials.new(nazwa)
    obiekt.data.materials.clear()
    obiekt.data.materials.append(mat)

    bpy.ops.object.select_all(action="DESELECT")
    obiekt.select_set(True)
    bpy.context.view_layer.objects.active = obiekt
    obiekt.active_material_index = 0

    if nowy:
        sekcja = _sp.get_section(preset)
        if sekcja is None:
            sys.exit("Brak presetu shadera '%s' w dodatku SCS" % preset)
        mat.scs_props.mat_effect_name = sekcja.get_prop_value("Effect")
        _material_utils.set_shader_data_to_material(mat, sekcja)
        mat.scs_props.active_shader_preset_name = preset
        mat.scs_props.shader_texture_base = sciezka_tekstury
        for mapowanie in mat.scs_props.shader_texture_base_uv:
            mapowanie.value = warstwa_uv
        for klucz, wartosc in atrybuty.items():
            setattr(mat.scs_props, "shader_attribute_" + klucz, wartosc)
        # Tekstury, które preset wskazuje w zasobach gry (np. odbicia otoczenia),
        # zapisujemy jako gotowe odwołanie. Bez tego dodatek szuka pliku w
        # katalogu moda, zgłasza ERROR i zostawia puste pole (pułapka 17).
        for tekst in sekcja.sections:
            if tekst.type != "Texture":
                continue
            typ = tekst.get_prop_value("Tag").split(":")[1][len("texture_"):]
            wartosc = tekst.get_prop_value("Value") or ""
            if typ != "base" and wartosc.startswith("/"):
                setattr(mat.scs_props, "shader_texture_%s_use_imported" % typ, True)
                setattr(mat.scs_props, "shader_texture_%s_imported_tobj" % typ, wartosc)

    bpy.ops.mesh.scs_tools_add_vertex_colors_to_active()
    return mat


def tekstury_scs(pomoc, katalog_wzgledny, nazwy):
    """Jednolite tekstury TGA+TOBJ dla podanych materiałów; zwraca {nazwa: ścieżka SCS}."""
    wynik = {}
    for n in sorted(set(nazwy)):
        kolor = MATERIALY[n][1]
        wynik[n] = pomoc.tekstura(katalog_wzgledny, "s200_" + n, kolor, kolor, kratka=1, rozmiar=64, alfa=ALFA.get(n))
    return wynik


if __name__ == "__main__":
    print(os.path.basename(__file__), "- moduł; użycie w eksport.py i podglad.py")
