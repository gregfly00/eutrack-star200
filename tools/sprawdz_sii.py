"""Sprawdza definicje .sii w gotowej paczce .scs, na ile da się to zrobić bez gry.

Konwerter SCS kopiuje pliki .sii bez sprawdzania składni („textcopy”), więc
ten skrypt jest jedyną kontrolą definicji przed testem w grze. Sprawdza:
  - ramę `SiiNunit { ... }` i zbalansowane nawiasy (poza napisami i komentarzami),
  - nagłówki jednostek `klasa : nazwa` i zasady nazw (człony a-z0-9_, do 12 znaków),
  - powtórzone nazwy jednostek w całej paczce,
  - wiersze atrybutów `klucz: wartość` (także `klucz[]:` i `klucz[n]:`),
  - ścieżki w cudzysłowie zaczynające się od „/”: czy są w paczce; te, których
    nie ma, wypisuje jako odwołania do zasobów gry (do potwierdzenia w grze),
  - ikony i kamery (wypisuje je jako odwołania do zasobów gry),
  - odwołania do jednostek w accessories[] (muszą być w tym samym pliku),
  - reguły fallback[] z data.sii: czy wskazany plik jest w paczce.
Odwołania do naszych własnych katalogów, których nie ma w paczce, są błędem.

    python -I sprawdz_sii.py <paczka.scs> [prefiks_własny ...]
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
}
TYPY_KOL = {"f_tire", "f_disc", "f_hub", "f_nuts", "r_tire", "r_disc", "r_hub", "r_nuts",
            "f_cover", "r_cover"}
CZLON = re.compile(r"^[a-z0-9_]{1,12}$")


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


def sprawdz(paczka, wlasne):
    z = zipfile.ZipFile(paczka)
    pliki = set(z.namelist())
    bledy, ostrzezenia, zewnetrzne = [], [], set()
    jednostki = {}

    for nazwa_pliku in sorted(p for p in pliki if p.endswith(".sii")):
        tekst = z.read(nazwa_pliku).decode("utf-8")
        wiersze = [bez_komentarzy(w).strip() for w in tekst.splitlines()]
        gdzie = lambda n: "%s:%d" % (nazwa_pliku, n + 1)  # noqa: E731

        niepuste = [(i, w) for i, w in enumerate(wiersze) if w]
        if not niepuste or niepuste[0][1] != "SiiNunit":
            bledy.append("%s: plik nie zaczyna się od SiiNunit" % nazwa_pliku)
        poziom = 0
        w_pliku = {}
        odwolania = []
        for i, w in enumerate(wiersze):
            bez_napisow = re.sub(r'"[^"]*"', '""', w)
            if bez_napisow.count('"') % 2:
                bledy.append("%s: niezamknięty napis" % gdzie(i))
            poziom_przed = poziom
            poziom += bez_napisow.count("{") - bez_napisow.count("}")
            if poziom < 0:
                bledy.append("%s: nadmiarowy nawias }" % gdzie(i))
                poziom = 0
            if not w or w in ("{", "}", "SiiNunit"):
                continue
            m = re.match(r"^([a-z_]+)\s*:\s*(\.?[A-Za-z0-9_.]+)\s*(\{)?$", w)
            if m and poziom_przed == 1:  # nagłówek jednostki stoi bezpośrednio w SiiNunit
                klasa, nazwa = m.group(1), m.group(2)
                if klasa not in ZNANE_KLASY:
                    ostrzezenia.append("%s: klasa %s spoza listy znanych klas" % (gdzie(i), klasa))
                if not nazwa_poprawna(nazwa):
                    bledy.append("%s: niepoprawna nazwa jednostki %s" % (gdzie(i), nazwa))
                if nazwa in jednostki:
                    bledy.append("%s: nazwa %s już użyta w %s" % (gdzie(i), nazwa, jednostki[nazwa]))
                jednostki.setdefault(nazwa, gdzie(i))
                w_pliku[nazwa] = klasa
                continue
            m = re.match(r"^([a-z_0-9]+)(\[\d*\])?\s*:\s*(.+)$", w)
            if not m:
                bledy.append("%s: nie rozumiem wiersza: %s" % (gdzie(i), w))
                continue
            klucz, wartosc = m.group(1), m.group(3).strip()
            for sciezka in re.findall(r'"(/[^"|]+)"', wartosc):
                odwolania.append((i, sciezka))
            if klucz == "icon" and nazwa_pliku != "manifest.sii":
                zewnetrzne.add("ikona %s (/material/ui/accessory/)" % wartosc.strip('"'))
            if klucz.endswith("_camera") or klucz == "interior_camera_oculus":
                zewnetrzne.add("kamera %s" % wartosc)
            if klucz == "accessories":
                odwolania.append((i, "@" + wartosc))
            if klucz == "fallback":
                odwolania.append((i, "%" + wartosc.strip('"')))
        if poziom != 0:
            bledy.append("%s: niezbalansowane nawiasy (poziom %d na końcu)" % (nazwa_pliku, poziom))

        katalog_ciezarowki = None
        m = re.match(r"^def/vehicle/truck/([^/]+)/data\.sii$", nazwa_pliku)
        if m:
            katalog_ciezarowki = m.group(1)
        for i, odw in odwolania:
            if odw.startswith("@"):
                if odw[1:] not in w_pliku:
                    bledy.append("%s: akcesorium %s nie jest zdefiniowane w tym pliku" % (gdzie(i), odw[1:]))
            elif odw.startswith("%"):
                typ, _, plik = odw[1:].partition("|")
                if typ in TYPY_KOL:
                    cel = "def/vehicle/%s/%s" % (typ, plik)
                elif typ == "accessory":
                    cel = "def/vehicle/truck/%s/accessory/%s" % (katalog_ciezarowki, plik)
                else:
                    cel = "def/vehicle/truck/%s/%s/%s" % (katalog_ciezarowki, typ, plik)
                if cel not in pliki:
                    bledy.append("%s: reguła fallback %s wskazuje brakujący plik %s" % (gdzie(i), odw[1:], cel))
            else:
                cel = odw.lstrip("/")
                if cel in pliki:
                    continue
                if any(cel.startswith(p.lstrip("/")) for p in wlasne):
                    bledy.append("%s: brak naszego pliku %s" % (gdzie(i), odw))
                else:
                    zewnetrzne.add(odw)

    for p in sorted(pliki):
        if p.endswith(".pmd"):
            pmg = p[:-4] + ".pmg"
            if pmg not in pliki:
                bledy.append("%s: brak geometrii %s" % (p, pmg))

    for o in ostrzezenia:
        print("UWAGA  " + o)
    for e in sorted(zewnetrzne):
        print("ZASÓB GRY (nie sprawdzony)  " + e)
    for b in bledy:
        print("BŁĄD   " + b)
    print("SII %s: %d plików .sii, %d jednostek, %d błędów, %d odwołań do zasobów gry"
          % (os.path.basename(paczka), len([p for p in pliki if p.endswith(".sii")]),
             len(jednostki), len(bledy), len(zewnetrzne)))
    return not bledy


if __name__ == "__main__":
    sys.exit(0 if sprawdz(sys.argv[1], sys.argv[2:]) else 1)
