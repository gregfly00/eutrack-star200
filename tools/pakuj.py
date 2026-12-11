"""Pakuje wynik konwersji do paczki moda .scs (ZIP) w sposób powtarzalny.

Pakowane są wyłącznie pliki wynikające z listy źródeł tego przebiegu
(eksport z Blendera + pliki z mod/ + ikona), a nie cała zawartość @cache:
konwerter pracuje przyrostowo (-update), więc w @cache mogą leżeć wyniki
starszych przebiegów. Każdy oczekiwany plik musi istnieć i nie być pusty,
inaczej pakowanie kończy się błędem.

Odwzorowanie źródło -> wynik konwersji (sprawdzone na Conversion Tools 2.21):
    .pim -> .pmg   .pit -> .pmd   .pic -> .pmc   .tga -> .dds (przez .tobj)
    .tobj, .sii, .sui, .txt, .jpg, .mat, .soundref -> kopia
Materiały z plików PIT konwerter zapisuje jako /automat/xx/<skrót>.mat;
ich ścieżki odczytujemy z plików .pmd, w których są zapisane jawnym tekstem.

Paczka jest bajtowo powtarzalna: stała kolejność plików, stała data, stałe
atrybuty, stały poziom kompresji.

Postać wpisów ZIP jak w działającym modzie (docs/wzorzec_dzialajacego_moda.md, punkt 1):
deflate, system utworzenia 0 (DOS), atrybuty zewnętrzne 0, zwykła data
(2026-01-01 00:00:00 zamiast 1980-01-01), bez wpisów katalogów i bez pól
dodatkowych; manifest, opis i ikona na początku archiwum.

    python -I pakuj.py <katalog_cache> <plik_listy_źródeł> <paczka.scs>
                       [--bez-manifestu] [--zasoby-gry <prefiks> ...]

--bez-manifestu: archiwum kontrolne samego modelu (cele modelowe w build.sh),
    bez manifestu, opisu i ikony; nie jest paczką moda.
--zasoby-gry: materiały mogą wskazywać pliki o tym prefiksie spoza paczki
    (zasoby gry, np. /material/environment/ dla tekstur odbić); są wypisywane.
Bez tych opcji zachowanie jest takie jak w etapie 0.
"""
import os
import re
import sys
import zipfile

WYNIK = {".pim": ".pmg", ".pit": ".pmd", ".pic": ".pmc", ".tga": ".dds", ".pia": ".pma"}
KOPIA = {".tobj", ".sii", ".sui", ".txt", ".jpg", ".mat", ".soundref", ".dat"}
DATA = (2026, 1, 1, 0, 0, 0)
NA_POCZATKU = ("manifest.sii", "mod_description.txt", "mod_icon.jpg")


def blad(tekst):
    sys.exit("BŁĄD PAKOWANIA: " + tekst)


def oczekiwane(zrodla):
    wynik = set()
    for z in zrodla:
        baza, ext = os.path.splitext(z)
        if ext in WYNIK:
            wynik.add(baza + WYNIK[ext])
        elif ext in KOPIA:
            wynik.add(z)
        elif ext == ".pis":
            continue  # szkielet: wchodzi do .pmg/.pmd, osobnego pliku nie ma
        else:
            blad("nie wiem, co konwerter robi z plikiem %s" % z)
    return wynik


def materialy_automat(cache, pliki):
    """Ścieżki /automat/...mat zapisane w plikach .pmd."""
    znalezione = set()
    for p in pliki:
        if p.endswith(".pmd"):
            dane = open(os.path.join(cache, p), "rb").read()
            for m in re.finditer(rb"/(automat/[0-9a-f]{2}/[0-9a-f]+\.mat)", dane):
                znalezione.add(m.group(1).decode())
    return znalezione


def tekstury_materialow(cache, pliki, zasoby_gry=(), zewnetrzne=None):
    """Każdy .mat/.tobj z paczki może wskazywać pliki z paczki; zwraca brakujące.

    Odwołania z prefiksem z `zasoby_gry` nie są brakami; trafiają do `zewnetrzne`."""
    braki = []
    for p in sorted(pliki):
        sciezka = os.path.join(cache, p)
        if p.endswith(".mat"):
            for m in re.finditer(r'source\s*:\s*"([^"]+)"', open(sciezka, encoding="utf-8").read()):
                cel = m.group(1)
                if any(cel.startswith(z) for z in zasoby_gry):
                    if zewnetrzne is not None:
                        zewnetrzne.add(cel)
                    continue
                cel = cel.lstrip("/") if cel.startswith("/") else os.path.join(os.path.dirname(p), cel)
                if cel not in pliki:
                    braki.append("%s -> %s" % (p, cel))
    return braki


def main():
    cache, lista, paczka = sys.argv[1:4]
    opcje = sys.argv[4:]
    bez_manifestu = "--bez-manifestu" in opcje
    zasoby_gry = tuple(opcje[i + 1] for i, o in enumerate(opcje) if o == "--zasoby-gry")
    zrodla = [w.strip() for w in open(lista, encoding="utf-8") if w.strip()]
    if not zrodla:
        blad("pusta lista źródeł %s" % lista)

    pliki = oczekiwane(zrodla)
    pliki |= materialy_automat(cache, pliki)

    braki = [p for p in sorted(pliki)
             if not os.path.isfile(os.path.join(cache, p)) or os.path.getsize(os.path.join(cache, p)) == 0]
    if braki:
        blad("brak oczekiwanych plików w %s:\n  %s" % (cache, "\n  ".join(braki)))
    if not bez_manifestu:
        for wymagany in ("manifest.sii", "mod_description.txt", "mod_icon.jpg"):
            if wymagany not in pliki:
                blad("w paczce musi być %s" % wymagany)
    zewnetrzne = set()
    braki = tekstury_materialow(cache, pliki, zasoby_gry, zewnetrzne)
    if braki:
        blad("materiały wskazują pliki spoza paczki:\n  " + "\n  ".join(braki))
    for z in sorted(zewnetrzne):
        print("odwołanie do zasobu gry (nie w paczce): %s" % z)

    os.makedirs(os.path.dirname(os.path.abspath(paczka)), exist_ok=True)
    tymczasowa = paczka + ".tmp"
    with zipfile.ZipFile(tymczasowa, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        kolejnosc = [p for p in NA_POCZATKU if p in pliki] + sorted(pliki - set(NA_POCZATKU))
        for p in kolejnosc:
            info = zipfile.ZipInfo(p, date_time=DATA)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0
            info.create_system = 0
            info.extra = b""
            with open(os.path.join(cache, p), "rb") as f:
                z.writestr(info, f.read(), compresslevel=9)
            # writestr podstawia uprawnienia 0o600, gdy atrybuty są zerowe; atrybuty
            # trafiają tylko do katalogu centralnego (zapisywanego przy zamknięciu),
            # więc zerujemy je w zapisanym opisie wpisu.
            z.filelist[-1].external_attr = 0
    os.replace(tymczasowa, paczka)
    print("PACZKA OK: %s (%d plików, %d B)" % (paczka, len(pliki), os.path.getsize(paczka)))


if __name__ == "__main__":
    main()
