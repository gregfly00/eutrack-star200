"""Materiały modelu: rodzaje SCS (lakier, guma, metal, szyba, światło) ustawiane skryptem.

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

  światło -> "dif.lum" (eut2.dif.lum): zapalone lampki kontrolne wnętrza (GRE-202),
            luminancja w atrybucie aux[5]; tekstura bez alfy.

Materiały ze wzorem (WZORY): tekstura generowana skryptem (wnetrze_tarcze.py) zamiast
jednolitego koloru: tarcze wskaźników, drewno boczków, podsufitka, skaj, wykładzina.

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
    # GRE-202: zapalone lampki kontrolne wnętrza. eut2.dif.lum (efekt świecących elementów
    # tablicy także w przykładzie SCS); luminancja w atrybucie aux[5] (dzień, noc), patrz LUMINANCJA
    "swiatlo": ("dif.lum", {"specular": (0.1, 0.1, 0.1), "shininess": 20.0}),
}

# Luminancja świecących materiałów (aux[5] presetu dif.lum: "Luminance (Output, Night)", w nitach).
# Nasz szacunek bez pomiaru; w grze niesprawdzone (lampka może świecić za słabo albo za mocno).
LUMINANCJA = (60.0, 15.0)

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
    "pulpit": ("guma", (0.34, 0.37, 0.41)),            # szaroniebieska nakładka pulpitu (zdjęcia wnętrza)
    "tablica": ("guma", (0.05, 0.06, 0.085)),          # ciemna, granatowa płyta tablicy
    "tarcza": ("guma", (0.92, 0.86, 0.52)),            # jasnożółta tarcza prędkościomierza
    "wskazowka": ("guma", (0.95, 0.93, 0.86)),         # jasne wskazówki (zdjęcie 1)
    "obicie": ("guma", (0.03, 0.03, 0.03)),            # czarne obicie fotela
    "kierownica": ("guma", (0.05, 0.05, 0.05)),
    # detale kabiny 678 (GRE-192/193)
    "guma_czarna": ("guma", (0.03, 0.03, 0.03)),       # uszczelki, szczeliny wlotów, napis, wycieraczki
    "lampa": ("metal", (0.86, 0.86, 0.82)),            # klosze reflektorów i lamp obrysowych
    "kierunkowskaz": ("metal", (0.95, 0.42, 0.05)),    # pomarańczowe klosze
    "chrom": ("metal", (0.72, 0.72, 0.72)),            # obręcze lamp, lusterka, uchwyty klamek
    # wnętrze kabiny (GRE-201..204), kolory z oglądania zdjęć wnętrza (FOTO_WNETRZE); kabina na
    # zdjęciach jest niebieska, a wnętrze ma kolor nadwozia, więc nasze blachy są zielone
    "lakier_wnetrza": ("metal", (0.07, 0.42, 0.27)),   # blachy kabiny od środka (kolor nadwozia, ciemniej)
    "ramka_tablicy": ("metal", (0.30, 0.32, 0.35)),    # obrzeże obudowy tablicy przyrządów
    "plastik_czarny": ("guma", (0.025, 0.025, 0.028)), # gałki, przełączniki, osłona kolumny, pedały
    "klosz_czerwony": ("metal", (0.38, 0.03, 0.02)),   # lampki kontrolne zgaszone (ciemne szkło)
    "klosz_zielony": ("metal", (0.03, 0.25, 0.08)),
    "klosz_pomaranczowy": ("metal", (0.45, 0.17, 0.02)),
    "klosz_fioletowy": ("metal", (0.20, 0.07, 0.30)),
    "swiatlo_czerwone": ("swiatlo", (1.0, 0.18, 0.10)),  # lampki zapalone (model animowany)
    "swiatlo_zielone": ("swiatlo", (0.25, 1.0, 0.30)),
    "swiatlo_pomaranczowe": ("swiatlo", (1.0, 0.62, 0.10)),
    "swiatlo_fioletowe": ("swiatlo", (0.70, 0.45, 1.0)),
    # materiały ze wzorem (tekstura z WZORY, kolor tylko do podglądu bez tekstury)
    "drewno_boczka": ("guma", (0.42, 0.24, 0.13)),     # okleina boczków drzwi i ściany tylnej
    "podsufitka": ("guma", (0.78, 0.72, 0.58)),        # pikowana podsufitka i osłony przeciwsłoneczne
    "skaj": ("guma", (0.045, 0.045, 0.05)),            # czarne obicia foteli i osłony silnika
    "wykladzina": ("guma", (0.06, 0.06, 0.06)),        # gumowa mata podłogi
}

# Materiały z teksturą generowaną skryptem: nazwa -> funkcja bez argumentów zwracająca piksele
# (H, W, 4), sRGB, wiersz 0 = dół (wnetrze_tarcze.py). Tarcze wskaźników dopisuje wnetrze.py
# (zależą od parametrów skal), wzory materiałów są stałe.
WZORY = {}


def _wzory_stale():
    import wnetrze_tarcze as wt
    WZORY.setdefault("drewno_boczka", lambda: wt.drewno(kolor=MATERIALY["drewno_boczka"][1]))
    WZORY.setdefault("podsufitka", lambda: wt.pikowanie(kolor=MATERIALY["podsufitka"][1]))
    WZORY.setdefault("skaj", lambda: wt.skaj(kolor=MATERIALY["skaj"][1]))
    WZORY.setdefault("wykladzina", lambda: wt.wykladzina(kolor=MATERIALY["wykladzina"][1]))


_wzory_stale()
_piksele = {}


def piksele_wzoru(nazwa):
    """Piksele tekstury materiału ze wzorem (liczone raz na nazwę)."""
    if nazwa not in _piksele:
        _piksele[nazwa] = WZORY[nazwa]()
    return _piksele[nazwa]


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
    bsdf.inputs["Roughness"].default_value = {"lakier": 0.35, "guma": 0.9, "metal": 0.45, "szyba": 0.05,
                                              "swiatlo": 0.3}[rodz]
    if nazwa in ("lampa", "kierunkowskaz", "lampa_tylna"):
        bsdf.inputs["Roughness"].default_value = 0.2
        bsdf.inputs["Emission Color"].default_value = tuple(_liniowy(c) for c in kolor) + (1.0,)
        bsdf.inputs["Emission Strength"].default_value = 0.15
    if rodz == "metal":
        bsdf.inputs["Metallic"].default_value = 0.6
    if rodz == "szyba":
        bsdf.inputs["Base Color"].default_value = (0.02, 0.03, 0.035, 1.0)
        bsdf.inputs["Specular IOR Level"].default_value = 0.8
    if rodz == "swiatlo":
        bsdf.inputs["Emission Color"].default_value = tuple(_liniowy(c) for c in kolor) + (1.0,)
        bsdf.inputs["Emission Strength"].default_value = 3.0
    if nazwa in WZORY:
        pk = piksele_wzoru(nazwa)
        obraz = bpy.data.images.new("wzor_" + nazwa, pk.shape[1], pk.shape[0])
        obraz.pixels.foreach_set(pk.ravel())
        obraz.pack()
        tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = obraz
        tex.interpolation = "Linear"
        mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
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
        if preset == "dif.lum":
            for i, wart in enumerate(LUMINANCJA):
                mat.scs_props.shader_attribute_aux5[i].value = wart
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
        if n in WZORY:
            wynik[n] = pomoc.tekstura_obraz(katalog_wzgledny, "s200_" + n, piksele_wzoru(n), alfa=ALFA.get(n))
            continue
        wynik[n] = pomoc.tekstura(katalog_wzgledny, "s200_" + n, kolor, kolor, kratka=1, rozmiar=64, alfa=ALFA.get(n))
    return wynik


if __name__ == "__main__":
    print(os.path.basename(__file__), "- moduł; użycie w eksport.py i podglad.py")
