"""Sprawdza gotową paczkę .scs: kontener ZIP i definicje .sii, na ile da się to zrobić bez gry.

Konwerter SCS kopiuje pliki .sii bez sprawdzania składni („textcopy”), więc
ten skrypt jest jedyną kontrolą definicji przed testem w grze. Sprawdza:
  - kontener ZIP (postać jak w działającym modzie, docs/wzorzec_dzialajacego_moda.md):
    deflate, system 0, atrybuty 0, data 2026-01-01, bez katalogów i pól
    dodatkowych, ścieżki względne bez „..” i „\\”, manifest, opis i ikona na początku,
  - dołączenia `@include "plik"` (względem pliku dołączającego): plik musi być
    w paczce; treść jest wstawiana przed dalszą kontrolą; pliki .sui, których
    nic nie dołącza, są błędem,
  - ramę `SiiNunit { ... }` i zbalansowane nawiasy (poza napisami i komentarzami),
  - nagłówki jednostek `klasa : nazwa` i zasady nazw (człony a-z0-9_, do 12 znaków),
  - powtórzone nazwy jednostek w całej paczce (poza plikami locale/, gdzie każdy
    język ma własny moduł),
  - wiersze atrybutów `klucz: wartość` (także `klucz[]:` i `klucz[n]:`),
  - ścieżki w cudzysłowie zaczynające się od „/”: czy są w paczce; inne są
    odwołaniami do zasobów gry,
  - odwołania do jednostek: accessories[] i transmission_names (w tym samym pliku),
    kamery (w paczce albo w grze),
  - reguły fallback[] z data.sii: plik w paczce albo (dla kół) w grze,
  - klucze @@...@@: czy moduły locale/ definiują ten sam zestaw kluczy; klucze
    spoza naszych modułów są wypisywane jako klucze gry.
Odwołania do naszych własnych katalogów, których nie ma w paczce, są błędem.

Z opcją --scisle odwołania do zasobów gry (ścieżki, kamery) muszą być na liście
tools/zasoby_gry.txt (zasoby znane z działającego moda i z dodatku SCS);
inne są błędem. Bez niej są tylko wypisywane.

    python -I sprawdz_sii.py <paczka.scs> [--scisle] [prefiks_własny ...]
"""
import os
import re
import sys
import zipfile

ZNANE_KLASY = {
    "mod_package", "accessory_truck_data", "accessory_chassis_data", "accessory_cabin_data",
    "accessory_interior_data", "accessory_engine_data", "accessory_transmission_data",
    "accessory_head_lights_data", "accessory_paint_job_data", "accessory_wheel_data",
    "accessory_rim_data", "accessory_addon_data", "vehicle", "vehicle_accessory",
    "vehicle_paint_job_accessory", "vehicle_wheel_accessory", "vehicle_addon_accessory",
    "transmission_names", "vehicle_lamp_setup", "vehicle_lamp_wire_composite",
    "vehicle_interior_camera", "camera_azimuth_range", "localization_db", "glass_pane_data",
}
TYPY_KOL = {"f_tire", "f_disc", "f_hub", "f_nuts", "r_tire", "r_disc", "r_hub", "r_nuts",
            "f_cover", "r_cover"}
CZLON = re.compile(r"^[a-z0-9_]{1,12}$")
DATA_ZIP = (2026, 1, 1, 0, 0, 0)
NA_POCZATKU = ["manifest.sii", "mod_description.txt", "mod_icon.jpg"]
ZASOBY_GRY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "zasoby_gry.txt")


def bez_komentarzy(wiersz):
    """Usuwa komentarz # lub // spoza napisów."""
    w_napisie = False
    for i, c in enumerate(wiersz):
        if c == '"':
            w_napisie = not w_napisie
        elif not w_napisie and (c == "#" or wiersz.startswith("//", i)):
            return wiersz[:i]
    return wiersz


def nazwa_poprawna(nazwa):
    czlony = nazwa[1:].split(".") if nazwa.startswith(".") else nazwa.split(".")
    return all(CZLON.match(c) for c in czlony)


def znane_zasoby():
    """Zbiór zasobów gry z tools/zasoby_gry.txt (ścieżki i nazwy kamer)."""
    wynik = set()
    for w in open(ZASOBY_GRY, encoding="utf-8"):
        w = w.split("#", 1)[0].strip()
        if w:
            wynik.add(w)
    return wynik


def sprawdz_zip(z, bledy):
    """Postać wpisów archiwum."""
    wpisy = z.infolist()
    nazwy = [i.filename for i in wpisy]
    oczekiwane = [n for n in NA_POCZATKU if n in nazwy]
    if nazwy[:len(oczekiwane)] != oczekiwane:
        bledy.append("ZIP: manifest, opis i ikona nie stoją na początku archiwum (%s)" % nazwy[:3])
    if len(set(nazwy)) != len(nazwy):
        bledy.append("ZIP: powtórzone wpisy")
    for i in wpisy:
        n = i.filename
        problemy = []
        if n.endswith("/"):
            problemy.append("wpis katalogu")
        if n.startswith("/") or "\\" in n or ".." in n.split("/") or re.match(r"^[A-Za-z]:", n):
            problemy.append("ścieżka nie jest względna")
        if i.compress_type != zipfile.ZIP_DEFLATED:
            problemy.append("kompresja %d zamiast deflate" % i.compress_type)
        if i.create_system != 0:
            problemy.append("system %d zamiast 0" % i.create_system)
        if i.external_attr != 0:
            problemy.append("atrybuty 0x%x zamiast 0" % i.external_attr)
        if i.date_time != DATA_ZIP:
            problemy.append("data %s" % (i.date_time,))
        if i.extra:
            problemy.append("pola dodatkowe")
        if problemy:
            bledy.append("ZIP %s: %s" % (n, ", ".join(problemy)))
    return len(wpisy)


def rozwin(z, pliki, nazwa_pliku, bledy, dolaczone, stos=()):
    """Wiersze pliku z wstawionymi plikami @include: lista (miejsce, wiersz)."""
    if nazwa_pliku in stos:
        bledy.append("%s: cykliczne @include" % nazwa_pliku)
        return []
    wynik = []
    tekst = z.read(nazwa_pliku).decode("utf-8")
    for n, w in enumerate(tekst.splitlines()):
        m = re.match(r'^\s*@include\s+"([^"]+)"\s*$', w)
        if m:
            cel = m.group(1)
            cel = cel.lstrip("/") if cel.startswith("/") else os.path.normpath(
                os.path.join(os.path.dirname(nazwa_pliku), cel)).replace(os.sep, "/")
            if cel not in pliki:
                bledy.append("%s:%d: @include wskazuje brakujący plik %s" % (nazwa_pliku, n + 1, cel))
                continue
            dolaczone.add(cel)
            wynik += rozwin(z, pliki, cel, bledy, dolaczone, stos + (nazwa_pliku,))
            continue
        wynik.append(("%s:%d" % (nazwa_pliku, n + 1), w))
    return wynik


def sprawdz(paczka, argumenty):
    scisle = "--scisle" in argumenty
    wlasne = [a for a in argumenty if a != "--scisle"]
    z = zipfile.ZipFile(paczka)
    pliki = set(z.namelist())
    bledy, ostrzezenia = [], []
    zewnetrzne = {}          # opis -> rodzaj ("ścieżka", "kamera", "ikona", "klucz")
    jednostki = {}           # nazwa -> miejsce
    klasy = {}               # nazwa -> klasa
    dolaczone = set()
    kamery_uzyte = []        # (miejsce, nazwa)
    klucze_uzyte = set()
    moduly_locale = {}       # plik -> zbiór kluczy

    liczba_wpisow = sprawdz_zip(z, bledy)

    for nazwa_pliku in sorted(p for p in pliki if p.endswith(".sii")):
        wiersze_z = rozwin(z, pliki, nazwa_pliku, bledy, dolaczone)
        wiersze = [(gdzie, bez_komentarzy(w).strip()) for gdzie, w in wiersze_z]
        locale = nazwa_pliku.startswith("locale/")

        niepuste = [w for _, w in wiersze if w]
        if not niepuste or niepuste[0] != "SiiNunit":
            bledy.append("%s: plik nie zaczyna się od SiiNunit" % nazwa_pliku)
        poziom = 0
        w_pliku = {}
        odwolania = []
        for gdzie, w in wiersze:
            bez_napisow = re.sub(r'"[^"]*"', '""', w)
            if bez_napisow.count('"') % 2:
                bledy.append("%s: niezamknięty napis" % gdzie)
            poziom_przed = poziom
            poziom += bez_napisow.count("{") - bez_napisow.count("}")
            if poziom < 0:
                bledy.append("%s: nadmiarowy nawias }" % gdzie)
                poziom = 0
            if not w or w in ("{", "}", "SiiNunit"):
                continue
            m = re.match(r"^([a-z_]+)\s*:\s*(\.?[A-Za-z0-9_.]+)\s*(\{)?$", w)
            if m and poziom_przed == 1:  # nagłówek jednostki stoi bezpośrednio w SiiNunit
                klasa, nazwa = m.group(1), m.group(2)
                if klasa not in ZNANE_KLASY:
                    ostrzezenia.append("%s: klasa %s spoza listy znanych klas" % (gdzie, klasa))
                if not nazwa_poprawna(nazwa):
                    bledy.append("%s: niepoprawna nazwa jednostki %s" % (gdzie, nazwa))
                klucz_jedn = (nazwa_pliku, nazwa) if locale else nazwa
                if klucz_jedn in jednostki:
                    bledy.append("%s: nazwa %s już użyta w %s" % (gdzie, nazwa, jednostki[klucz_jedn]))
                jednostki.setdefault(klucz_jedn, gdzie)
                klasy[nazwa] = klasa
                w_pliku[nazwa] = klasa
                continue
            m = re.match(r"^([a-z_0-9]+)(\[\d*\])?\s*:\s*(.+)$", w)
            if not m:
                bledy.append("%s: nie rozumiem wiersza: %s" % (gdzie, w))
                continue
            klucz, wartosc = m.group(1), m.group(3).strip()
            if locale:
                if klucz == "key":
                    moduly_locale.setdefault(nazwa_pliku, set()).add(wartosc.strip('"'))
                continue
            for k in re.findall(r"@@([a-z0-9_]+)@@", wartosc):
                klucze_uzyte.add(k)
            for sciezka in re.findall(r'"(/[^"|]+)"', wartosc):
                odwolania.append((gdzie, sciezka))
            for sciezka in re.findall(r'"[a-z_]+\|(/[^"]+)"', wartosc):
                odwolania.append((gdzie, sciezka))
            if klucz == "icon" and nazwa_pliku != "manifest.sii":
                zewnetrzne["ikona %s" % wartosc.strip('"')] = "ikona"
            if klucz.endswith("_camera") or klucz == "interior_camera_oculus":
                kamery_uzyte.append((gdzie, wartosc))
            if klucz in ("accessories", "transmission_names", "wire_composites", "glass_panes"):
                odwolania.append((gdzie, "@" + wartosc))
            if klucz == "fallback":
                odwolania.append((gdzie, "%" + wartosc.strip('"')))
        if poziom != 0:
            bledy.append("%s: niezbalansowane nawiasy (poziom %d na końcu)" % (nazwa_pliku, poziom))

        katalog_ciezarowki = None
        m = re.match(r"^def/vehicle/truck/([^/]+)/data\.sii$", nazwa_pliku)
        if m:
            katalog_ciezarowki = m.group(1)
        for gdzie, odw in odwolania:
            if odw.startswith("@"):
                if odw[1:] not in w_pliku:
                    bledy.append("%s: jednostka %s nie jest zdefiniowana w tym pliku" % (gdzie, odw[1:]))
            elif odw.startswith("%"):
                typ, _, plik = odw[1:].partition("|")
                if typ in TYPY_KOL:
                    cel = "def/vehicle/%s/%s" % (typ, plik)
                elif typ == "accessory":
                    cel = "def/vehicle/truck/%s/accessory/%s" % (katalog_ciezarowki, plik)
                else:
                    cel = "def/vehicle/truck/%s/%s/%s" % (katalog_ciezarowki, typ, plik)
                if cel in pliki:
                    continue
                if typ in TYPY_KOL and not any(cel.startswith(p.lstrip("/")) for p in wlasne):
                    zewnetrzne["/" + cel] = "ścieżka"
                else:
                    bledy.append("%s: reguła fallback %s wskazuje brakujący plik %s" % (gdzie, odw[1:], cel))
            else:
                cel = odw.lstrip("/")
                if cel in pliki:
                    continue
                if any(cel.startswith(p.lstrip("/")) for p in wlasne):
                    bledy.append("%s: brak naszego pliku %s" % (gdzie, odw))
                else:
                    zewnetrzne[odw] = "ścieżka"

    for gdzie, kamera in kamery_uzyte:
        if kamera in klasy:
            if klasy[kamera] != "vehicle_interior_camera":
                bledy.append("%s: %s nie jest jednostką kamery" % (gdzie, kamera))
        else:
            zewnetrzne[kamera] = "kamera"

    wzorzec = []  # z --scisle błędy, bez niej uwagi (stary cel ciezarowka)
    # Warunki wyświetlenia ciężarówki (wzorzec działającego moda):
    # nazwa jednostki zgodna z katalogiem, przyrostki akcesoriów zgodne z typem,
    # konfiguracje dealera/przeglądarki/firmowe wskazują data.sii,
    # klucz nazwy w przeglądarce dla każdego pliku truck_desktop.
    for nazwa_pliku in sorted(pliki):
        m = re.match(r"^def/vehicle/truck/([^/]+)/(.+)\.sii$", nazwa_pliku)
        if not m:
            continue
        katalog, reszta = m.group(1), m.group(2)
        nazwy = re.findall(r"^\s*([a-z_]+)\s*:\s*([a-z0-9_.]+)\s*\{?\s*$", z.read(nazwa_pliku).decode("utf-8"), re.M)
        if reszta == "data":
            if ("accessory_truck_data", "vehicle." + katalog) not in nazwy:
                wzorzec.append("%s: brak jednostki accessory_truck_data : vehicle.%s" % (nazwa_pliku, katalog))
            continue
        czlony = reszta.split("/")
        typ = czlony[1] if czlony[0] == "accessory" and len(czlony) > 2 else czlony[0]
        for klasa, nazwa in nazwy:
            if klasa.startswith("accessory_") and not nazwa.endswith(".%s.%s" % (katalog, typ)):
                wzorzec.append("%s: jednostka %s powinna kończyć się na .%s.%s" % (nazwa_pliku, nazwa, katalog, typ))
    for nazwa_pliku in sorted(pliki):
        m = re.match(r"^def/vehicle/(truck_dealer/[^/]+|truck_desktop|truck_company)/([^/]+)\.sii$", nazwa_pliku)
        if not m:
            continue
        tekst = z.read(nazwa_pliku).decode("utf-8")
        dane = re.findall(r'data_path\s*:\s*"/(def/vehicle/truck/([^/]+)/data\.sii)"', tekst)
        if len(dane) != 1:
            wzorzec.append("%s: konfiguracja musi wskazywać dokładnie jeden data.sii (jest %d)" % (nazwa_pliku, len(dane)))
        elif dane[0][0] not in pliki:
            wzorzec.append("%s: data.sii %s nie ma w paczce" % (nazwa_pliku, dane[0][0]))
        if m.group(1) == "truck_desktop" and moduly_locale:
            klucz = "truck_browser_brand_" + m.group(2)
            for plik, klucze in sorted(moduly_locale.items()):
                if klucz not in klucze:
                    wzorzec.append("%s: brak klucza %s (nazwa w przeglądarce dla %s)" % (plik, klucz, nazwa_pliku))

    (bledy if scisle else ostrzezenia).extend(wzorzec)

    # materiały (.mat, tekst): tekstury w paczce albo zasób gry
    for p in sorted(x for x in pliki if x.endswith(".mat")):
        for cel in re.findall(r'source\s*:\s*"([^"]+)"', z.read(p).decode("utf-8")):
            sciezka = cel.lstrip("/") if cel.startswith("/") else os.path.normpath(
                os.path.join(os.path.dirname(p), cel)).replace(os.sep, "/")
            if sciezka not in pliki:
                zewnetrzne["/" + sciezka] = "ścieżka"

    for p in sorted(pliki):
        if p.endswith(".sui") and p not in dolaczone:
            bledy.append("%s: plik .sui, którego nic nie dołącza" % p)
        if p.endswith(".pmd"):
            pmg = p[:-4] + ".pmg"
            if pmg not in pliki:
                bledy.append("%s: brak geometrii %s" % (p, pmg))

    if moduly_locale:
        zestawy = list(moduly_locale.values())
        for plik, klucze in sorted(moduly_locale.items()):
            if klucze != zestawy[0]:
                bledy.append("%s: inny zestaw kluczy niż w %s" % (plik, sorted(moduly_locale)[0]))
    nasze_klucze = set().union(*moduly_locale.values()) if moduly_locale else set()
    for k in sorted(klucze_uzyte - nasze_klucze):
        zewnetrzne["klucz @@%s@@" % k] = "klucz"

    znane = znane_zasoby()
    for opis, rodzaj in sorted(zewnetrzne.items()):
        if rodzaj in ("ścieżka", "kamera"):
            if opis in znane:
                print("ZASÓB GRY (z listy znanych)  %s" % opis)
            elif scisle:
                bledy.append("odwołanie do zasobu gry spoza tools/zasoby_gry.txt: %s" % opis)
            else:
                print("ZASÓB GRY (nie sprawdzony)  %s" % opis)
        else:
            print("ZASÓB GRY (nie sprawdzony)  %s" % opis)

    for o in ostrzezenia:
        print("UWAGA  " + o)
    for b in bledy:
        print("BŁĄD   " + b)
    print("SII %s: %d wpisów ZIP, %d plików .sii, %d .sui, %d jednostek, %d błędów, %d odwołań do zasobów gry"
          % (os.path.basename(paczka), liczba_wpisow, len([p for p in pliki if p.endswith(".sii")]),
             len([p for p in pliki if p.endswith(".sui")]), len(jednostki), len(bledy), len(zewnetrzne)))
    return not bledy


if __name__ == "__main__":
    sys.exit(0 if sprawdz(sys.argv[1], sys.argv[2:]) else 1)
