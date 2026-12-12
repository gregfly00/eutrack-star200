#!/usr/bin/env python3
"""Wariant awaryjny paczki Stara: te same pliki, ale konfiguracje dealera,
przeglądarki i firmowa wskazują koła z gry (sprawdzone w teście 1b) zamiast naszych.

Użycie: python3 tools/wariant_kola_z_gry.py <paczka.scs> <wynik.scs>
Kontener jak w tools/pakuj.py (system 0, atrybuty 0, data 2026-01-01).
"""
import sys
import zipfile

ZAMIANY = {
    "/def/vehicle/f_tire/eutrack_s200.sii": "/def/vehicle/f_tire/1.sii",
    "/def/vehicle/f_disc/eutrack_s200.sii": "/def/vehicle/f_disc/front_disc_01_matt_gray.sii",
    "/def/vehicle/f_hub/eutrack_s200.sii": "/def/vehicle/f_hub/front_hub_01.sii",
    "/def/vehicle/r_tire/eutrack_s200.sii": "/def/vehicle/r_tire/1.sii",
    "/def/vehicle/r_disc/eutrack_s200.sii": "/def/vehicle/r_disc/rear_disc_01_matt_gray.sii",
    "/def/vehicle/r_hub/eutrack_s200.sii": "/def/vehicle/r_hub/rear_hub_01.sii",
}
KONFIGURACJE = ("def/vehicle/truck_dealer/", "def/vehicle/truck_desktop/", "def/vehicle/truck_company/")


def main(zrodlo, wynik):
    a = zipfile.ZipFile(zrodlo)
    b = zipfile.ZipFile(wynik, "w", zipfile.ZIP_DEFLATED)
    zamian = 0
    for wpis in a.infolist():
        dane = a.read(wpis.filename)
        if wpis.filename.startswith(KONFIGURACJE):
            tekst = dane.decode("utf-8")
            for stare, nowe in ZAMIANY.items():
                zamian += tekst.count(stare)
                tekst = tekst.replace(stare, nowe)
            dane = tekst.encode("utf-8")
        if wpis.filename == "manifest.sii":
            tekst = dane.decode("utf-8")
            wiersze = []
            for w in tekst.split("\n"):
                if w.strip().startswith("display_name:") and w.rstrip().endswith('"'):
                    w = w.rstrip()[:-1] + ' (kola z gry)"'
                wiersze.append(w)
            dane = "\n".join(wiersze).encode("utf-8")
        zi = zipfile.ZipInfo(wpis.filename, date_time=(2026, 1, 1, 0, 0, 0))
        zi.compress_type = zipfile.ZIP_DEFLATED
        zi.create_system = 0
        b.writestr(zi, dane)
    for zi in b.infolist():   # pułapka 20: writestr wpisuje 0o600
        zi.external_attr = 0
    b.close()
    if zamian == 0:
        sys.exit("BŁĄD: w konfiguracjach nie znaleziono odwołań do naszych kół")
    print("wariant z kołami z gry: %s (%d zamian)" % (wynik, zamian))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
