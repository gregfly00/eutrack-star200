# Test 1 — pierwsze paczki w grze (etap 0)

Dwie paczki o różnym ryzyku. Najpierw akcesorium (sprawdza tylko nasz tor budowania), potem ciężarówka-pudełko (definicje napisane bez wzorca z aktualnej gry, więc wersja „best-effort").

| Paczka | Co zawiera | Czego się spodziewać |
|---|---|---|
| `eutrack_test0_akcesorium.scs` | pomarańczowo-czarna płyta w kratkę jako osłona przednia dla **Scania R 2009** i **Renault Magnum** | powinna działać; jeśli nie, problem jest w torze budowania |
| `eutrack_test0_ciezarowka_best_effort.scs` | ciężarówka „EUTrack Test 0 (pudelko)”: niebieska kabina-pudełko w kratkę, czerwono-żółta skrzynia, szara rama, cztery czarne koła | może się nie wczytać albo wczytać częściowo; każdy wynik jest wartościowy, byle był log |

Ciężarówka **nie ma wnętrza, dźwięku ani świateł** — tak ma być na tym etapie.

**Wersja paczek do tego testu:** zbudowane z commita `4357f0d`. SHA-256: akcesorium `f5a41eeb99d02232…`, ciężarówka `02c56cfbb4abc15d…`. Model pudełka czyta wymiary z `data/spec.yaml`, a te zostały później poprawione, więc budowanie z nowszego commita daje inną paczkę ciężarówki (`0b59971d1748a8d3…`). Przy analizie logu z tego testu odtwarzaj paczkę z commita `4357f0d`.

## Ważne przed startem

- **`game.log.txt` jest nadpisywany przy każdym uruchomieniu gry.** Po każdej rundzie (A i B) skopiuj go od razu, zanim włączysz grę ponownie. Plik: `Dokumenty\Euro Truck Simulator 2\game.log.txt`.
- Rundę B rób tak, żeby nie ryzykować głównego zapisu. Kupienie ciężarówki z moda, a potem wyłączenie moda może popsuć zapis gry. Dwa sposoby:
  - **kopia zapasowa:** przed testem skopiuj folder `Dokumenty\Euro Truck Simulator 2\profiles` w bezpieczne miejsce i testuj na głównym profilu, gdzie masz już pieniądze i odkrytych dealerów; po teście sprzedaj ciężarówkę albo przywróć kopię,
  - **nowy profil testowy:** bezpieczny, ale na starcie może nie mieć dostępu do żadnego dealera; wtedy da się zrobić tylko krok z przeglądarką ciężarówek (zrzut B1).
- Jeśli gra się wysypie: zamknij ją, skopiuj `game.log.txt` i wyłącz paczkę z ciężarówką w Menedżerze modów.

## Instalacja

1. Pobierz obie paczki `.scs` z rozmowy na komputer z grą.
2. Skopiuj je do `Dokumenty\Euro Truck Simulator 2\mod` (jeśli folderu `mod` nie ma, utwórz go).
3. Niczego nie rozpakowuj.

## Runda A — akcesorium

1. Uruchom grę. W **Menedżerze modów** powinny być widoczne obie paczki:
   - „EUTrack test 0: akcesorium” z pomarańczową ikoną w ukośne pasy i jasnym pudełkiem,
   - „EUTrack test 0: pudelko (best-effort)” z niebieską ikoną.
   **Zrzut A1:** Menedżer modów z obiema paczkami (zaznacz jedną, żeby był widoczny opis).
2. Włącz **tylko** „EUTrack test 0: akcesorium”, potwierdź zmiany, wczytaj dowolny profil (może być główny — akcesorium kosztuje 1 € i nic nie zmienia, dopóki go nie kupisz).
3. Otwórz **przeglądarkę ciężarówek** (Truck Browser). W samouczku SCS jest w menu *About → Truck Browser*; w nowszych wersjach gry może być w innym miejscu menu.
4. Wybierz **Scania R** (wersja 2009, nie „R 2016”/„S”) i otwórz akcesoria przodu → **osłona przednia** (front grill). Szukaj pozycji **„EUTrack test 0”**. Jeśli przeglądarka nie pokazuje akcesoriów: to samo widać w konfiguratorze u dealera Scanii albo w warsztacie, gdy masz taką ciężarówkę.
   **Zrzut A2:** lista osłon z naszą pozycją. **Zrzut A3:** ciężarówka z założoną płytą, widok z przodu i z boku (płyta pomarańczowo-czarna w kratkę z białymi liniami, ok. 1,4 × 0,6 m przed atrapą).
5. To samo dla **Renault Magnum**. **Zrzut A4** (lista) i **A5** (ciężarówka z płytą). Jeśli Magnum nie ma tej pozycji, a Scania ma — to też ważna informacja, zanotuj.
6. Zamknij grę. **Skopiuj `game.log.txt` jako `game_A.log.txt`.**

## Runda B — ciężarówka-pudełko

1. Uruchom grę. W Menedżerze modów włącz **obie** paczki.
2. Wczytaj profil wybrany do testu (patrz „Ważne przed startem”).
3. **Przeglądarka ciężarówek:** szukaj marki **„EUTrack”**, model **„Test 0 (pudelko)”**.
   **Zrzut B1:** ciężarówka w przeglądarce (albo lista marek, jeśli jej tam nie ma).
4. **Dowolny dealer** (ciężarówka jest dopisana do oferty wszystkich siedmiu marek z gry podstawowej: DAF, Iveco, MAN, Mercedes, Renault, Scania, Volvo): otwórz ofertę któregokolwiek odkrytego dealera — przez menu zakupu ciężarówek albo jadąc do salonu na mapie. Zanotuj, u których marek ją widać.
   **Zrzut B2:** oferta dealera z naszą ciężarówką (albo bez niej).
5. Jeśli jest w ofercie: kup ją (ok. 21 100 €; na nowym profilu może być potrzebny kredyt w banku). **Zrzut B3:** ekran konfiguracji przed zakupem (lista części: podwozie 4x2, kabina „Pudelko”, silnik „Test 0”, skrzynia „Test 5”, koła „EUTrack test”).
6. Wsiądź i spróbuj ruszyć:
   - **Zrzut B4:** widok zewnętrzny (klawisz 2) — czy koła stoją na jezdni i trafiają pod skrzynię i kabinę, czy kabina jest na swoim miejscu.
   - Ruszyj, skręć w obie strony, rozpędź się na prostej. **Zrzut B5:** w ruchu, z widoczną prędkością (oczekiwane maks. ok. 90 km/h na 5. biegu).
   - **Zrzut B6:** widok z kabiny (klawisz 1) — spodziewamy się pustki albo dziwnego widoku; zanotuj, co widać.
7. Zamknij grę. **Skopiuj `game.log.txt` jako `game_B.log.txt`.**
8. Po teście możesz wyłączyć paczkę z ciężarówką i usunąć profil testowy.

## Co odesłać

- Zrzuty A1–A5 i B1–B6 (te, które udało się zrobić; brak zrzutu też jest informacją).
- `game_A.log.txt` i `game_B.log.txt` z `Dokumenty\Euro Truck Simulator 2\` — **pełne pliki**, bez wycinania.
- Krótko: na którym kroku coś się nie zgadzało, czy gra się wysypała, i czy profil startowy jest w Wielkiej Brytanii (wtedy gra szuka innych plików dla kierownicy po prawej).
- Opcjonalnie, jeśli masz chwilę: pliki definicji z gry według `docs/definicje.md`, punkt 4 — przydadzą się niezależnie od wyniku.

Z logu odczytamy wersję gry (pierwsze wiersze), błędy wczytywania naszych plików (szukamy `eutrack`, `eutbox`, `eut_box`) i brakujące zasoby, na które wskazują nasze definicje.
