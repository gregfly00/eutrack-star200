"""Parametry modelu Stara 200: odczyt z data/spec.yaml i data/parametry_robocze.yaml.

Zasada: kod geometrii nie ma wpisanych wymiarów. Każdą liczbę bierze stąd,
po nazwie parametru. Kolejność szukania:

  1. data/spec.yaml - dane projektu (pomiary, źródła). Jeśli wartość tu jest,
     zawsze wygrywa.
  2. data/parametry_robocze.yaml - wartości robocze tej sesji (status
     `szacunek`), tylko dla wymiarów, których spec.yaml jeszcze nie ma.

Nazwa parametru to nazwa klucza albo końcówka ścieżki z kropkami, np.
`rozstaw_osi` albo `wysokosci_mm.zbiornik_paliwa` (gdy sama nazwa powtarza się
w kilku sekcjach). Pasuje każdy węzeł z polem `wartosc`, którego ścieżka kończy
się podaną nazwą, w dowolnym miejscu pliku. Dzięki temu pomiar dopisany do
spec.yaml w dowolnej sekcji (np. `szerokosc_kabiny: {wartosc: 2290, ...}`)
zastępuje wartość roboczą bez zmian w kodzie. Wartości `null` i status `brak`
traktujemy jak brak wpisu.

Pełna ścieżka z kropkami może też wskazywać zwykłą liczbę bez pola `wartosc`
(np. `przod_kabiny_678.elementy.napis.szerokosc`), jeśli żaden wpis z polem
`wartosc` nie pasuje.

Gdy nazwa pasuje w spec.yaml do kilku węzłów o różnych liczbach, odczyt kończy
się błędem z listą ścieżek: trzeba wtedy użyć dłuższej nazwy albo dopisać do
wpisu w parametry_robocze.yaml pole `spec: <pełna.ścieżka>`.

Katalog danych można podmienić (np. na kopię do próby):
zmienna środowiska STAR_DANE albo argument `--dane <katalog>` skryptów.

Działa w Pythonie z Blenderem i bez niego (potrzebny tylko ruamel.yaml,
instalowany przez tools/setup_cloud.sh).
"""
import os
import sys

from ruamel.yaml import YAML

KATALOG_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PLIK_SPEC = "spec.yaml"
PLIK_ROBOCZE = "parametry_robocze.yaml"


class BladParametru(Exception):
    pass


def katalog_danych(argv=None):
    """Katalog danych: `--dane <katalog>` z argv, potem STAR_DANE, potem data/ repozytorium."""
    argv = sys.argv if argv is None else argv
    if "--dane" in argv:
        i = argv.index("--dane")
        return os.path.abspath(argv[i + 1])
    return os.path.abspath(os.environ.get("STAR_DANE") or os.path.join(KATALOG_REPO, "data"))


def bez_opcji(argv=None):
    """argv bez `--dane <katalog>` (pozostałe argumenty pozycyjne skryptu)."""
    argv = list(sys.argv if argv is None else argv)
    if "--dane" in argv:
        i = argv.index("--dane")
        del argv[i:i + 2]
    return argv


def _wezly(drzewo, sciezka=(), status_rodzica=None):
    """Wszystkie węzły z polem `wartosc`: (ścieżka, węzeł, status)."""
    if isinstance(drzewo, dict):
        status = drzewo.get("status", status_rodzica) if isinstance(drzewo.get("status"), str) else status_rodzica
        if "wartosc" in drzewo:
            yield sciezka, drzewo, status
        for k, v in drzewo.items():
            if isinstance(v, (dict, list)):
                yield from _wezly(v, sciezka + (str(k),), status)
    elif isinstance(drzewo, list):
        for i, v in enumerate(drzewo):
            yield from _wezly(v, sciezka + (str(i),), status_rodzica)


def _liczbowa(w):
    if isinstance(w, bool):
        return False
    if isinstance(w, (int, float)):
        return True
    if isinstance(w, list) and w and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in w):
        return True
    return False


class Parametry:
    """Słownik parametrów z pamięcią, skąd każda wartość pochodzi."""

    def __init__(self, katalog=None):
        self.katalog = katalog or katalog_danych()
        yaml = YAML(typ="safe", pure=True)
        with open(os.path.join(self.katalog, PLIK_SPEC), encoding="utf-8") as f:
            self._spec = yaml.load(f) or {}
        with open(os.path.join(self.katalog, PLIK_ROBOCZE), encoding="utf-8") as f:
            self._robocze = yaml.load(f) or {}
        self._wezly_spec = [w for w in _wezly(self._spec)
                            if w[1].get("wartosc") is not None and w[2] != "brak"]
        self._wezly_rob = list(_wezly(self._robocze))
        self.uzyte = {}  # nazwa -> (wartość, plik, ścieżka, status)

    @staticmethod
    def _pasuje(sciezka, nazwa):
        czlony = tuple(nazwa.split("."))
        return sciezka[-len(czlony):] == czlony

    def _szukaj(self, wezly, nazwa, plik):
        trafienia = [(s, w, st) for s, w, st in wezly if self._pasuje(s, nazwa) and _liczbowa(w.get("wartosc"))]
        rozne = {repr(w["wartosc"]) for _, w, _ in trafienia}
        if len(rozne) > 1:
            raise BladParametru("Parametr '%s' jest niejednoznaczny w %s: %s. Użyj dłuższej nazwy "
                                "albo pola `spec:` w %s." % (
                                    nazwa, plik, ", ".join(".".join(s) + "=" + repr(w["wartosc"]) for s, w, _ in trafienia),
                                    PLIK_ROBOCZE))
        return trafienia[0] if trafienia else None

    def _sciezka_spec(self, sciezka):
        """Węzeł spec.yaml pod pełną ścieżką: wpis z `wartosc` albo zwykła liczba
        (np. pola w `przod_kabiny_678.elementy`, które nie mają pola `wartosc`)."""
        for s, w, st in self._wezly_spec:
            if ".".join(s) == sciezka and _liczbowa(w.get("wartosc")):
                return s, w, st
        wezel, status = self._spec, None
        for czlon in sciezka.split("."):
            if isinstance(wezel, list) and czlon.isdigit() and int(czlon) < len(wezel):
                wezel = wezel[int(czlon)]  # element listy, np. wnetrze...wskazniki.0.u
                continue
            if not isinstance(wezel, dict) or czlon not in wezel:
                return None
            if isinstance(wezel.get("status"), str):
                status = wezel["status"]
            wezel = wezel[czlon]
        if _liczbowa(wezel):
            return tuple(sciezka.split(".")), {"wartosc": wezel}, status
        return None

    def wartosc(self, nazwa):
        """Liczba (albo lista liczb) parametru, w jednostkach z danych (zwykle mm)."""
        if nazwa in self.uzyte:
            return self.uzyte[nazwa][0]
        trafienie = self._szukaj(self._wezly_spec, nazwa, PLIK_SPEC)
        plik = PLIK_SPEC
        if trafienie is None:
            rob = self._szukaj(self._wezly_rob, nazwa, PLIK_ROBOCZE)
            if rob is not None and rob[1].get("spec"):
                # jawnie wskazane miejsce w spec.yaml ma pierwszeństwo przed wartością roboczą
                sciezki = rob[1]["spec"] if isinstance(rob[1]["spec"], list) else [rob[1]["spec"]]
                for sc in sciezki:
                    trafienie = self._sciezka_spec(sc)
                    if trafienie:
                        break
            if trafienie is None:
                trafienie, plik = rob, PLIK_ROBOCZE
        if trafienie is None and "." in nazwa:
            # pełna ścieżka w spec.yaml do zwykłej liczby bez pola `wartosc`
            # (np. przod_kabiny_678.elementy.napis.szerokosc)
            trafienie, plik = self._sciezka_spec(nazwa), PLIK_SPEC
        if trafienie is None:
            raise BladParametru("Brak parametru '%s' w %s i %s (katalog %s)" % (
                nazwa, PLIK_SPEC, PLIK_ROBOCZE, self.katalog))
        sciezka, wezel, status = trafienie
        wynik = wezel["wartosc"]
        self.uzyte[nazwa] = (wynik, plik, ".".join(sciezka), status or "?")
        return wynik

    def mm(self, nazwa):
        """Wartość w milimetrach (liczba)."""
        w = self.wartosc(nazwa)
        if isinstance(w, list):
            raise BladParametru("Parametr '%s' jest listą, a oczekiwano liczby" % nazwa)
        return float(w)

    def m(self, nazwa):
        """Wartość w metrach (parametr zapisany w mm)."""
        return self.mm(nazwa) / 1000.0

    def m_lista(self, nazwa):
        w = self.wartosc(nazwa)
        if not isinstance(w, list):
            raise BladParametru("Parametr '%s' nie jest listą" % nazwa)
        return [float(x) / 1000.0 for x in w]

    def liczba(self, nazwa):
        """Wartość bez przeliczenia (stopnie, liczby sztuk)."""
        w = self.wartosc(nazwa)
        if isinstance(w, list):
            raise BladParametru("Parametr '%s' jest listą, a oczekiwano liczby" % nazwa)
        return float(w)

    def raport(self):
        """Tabela użytych parametrów: nazwa, wartość, plik, ścieżka, status."""
        wiersze = ["%-40s %-14s %-24s %-11s %s" % ("parametr", "wartość", "plik", "status", "ścieżka")]
        for nazwa in sorted(self.uzyte):
            w, plik, sciezka, status = self.uzyte[nazwa]
            wiersze.append("%-40s %-14s %-24s %-11s %s" % (nazwa, w, plik, status, sciezka))
        return "\n".join(wiersze)


if __name__ == "__main__":
    # Podgląd: python -I src/star/parametry.py [--dane katalog] nazwa [nazwa ...]
    p = Parametry(katalog_danych())
    for n in bez_opcji()[1:]:
        p.wartosc(n)
    print(p.raport())
