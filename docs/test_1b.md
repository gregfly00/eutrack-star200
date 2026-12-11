# Test 1b — Star 200 w układzie działającego moda

Test nr 1 pokazał, że ciężarówka-pudełko nie pojawiła się nigdzie, a akcesorium nie dało się sprawdzić. Paczki 1b mają definicje ułożone tak jak mod, który w tej grze działa (`docs/wzorzec_dzialajacego_moda.md`).

| Paczka | Co zawiera |
|---|---|
| `eutrack_test1b_star200.scs` | Star 200 skrzyniowy (bryła blokowa): zielona kabina, skrzynia, rama, proste wnętrze z kierownicą i prędkościomierzem, silnik S359, skrzynia S5-45. Koła domyślnie z gry. |
| `eutrack_test1b_akcesorium.scs` | ta sama płyta w kratkę co poprzednio, w poprawionym archiwum. Krok dodatkowy. |

Silnik jest na razie niemy. Świateł na modelu nie widać. Tak ma być.

## Najważniejsze

**Odeślij `game.log.txt` niezależnie od wyniku**, także wtedy, gdy Stara nigdzie nie będzie. Plik: `Dokumenty\Euro Truck Simulator 2\game.log.txt`. Gra nadpisuje go przy każdym uruchomieniu, więc skopiuj go zaraz po zamknięciu gry.

## Przygotowanie

1. Skopiuj folder `Dokumenty\Euro Truck Simulator 2\profiles` w bezpieczne miejsce (kopia zapasowa zapisu).
2. Usuń z `Dokumenty\Euro Truck Simulator 2\mod` stare pliki `eutrack_test0_*.scs`.
3. Skopiuj tam obie nowe paczki. Niczego nie rozpakowuj.

## Kroki

1. **Menedżer modów:** włącz „EUTrack test 1b: Star 200" i „EUTrack test 1b: akcesorium". **Zrzut 1:** lista modów.
2. **Przeglądarka ciężarówek** (ta sama, w której była Scania): szukaj marki **EUTrack**, pozycja „EUTrack Star 200 (test)". **Zrzut 2:** Star w przeglądarce albo lista marek, jeśli go nie ma.
3. **Dealerzy:** otwórz listę dealerów ciężarówek i sprawdź, czy jest pozycja z modami albo marka EUTrack. **Zrzut 3:** lista dealerów.
4. Jeśli Stara da się kupić, kup go i zrób zrzuty:
   - **Zrzut 4:** widok z zewnątrz, z boku (klawisz 2). Czy koła stoją na jezdni i mieszczą się w nadkolach, czy kabina i skrzynia są na swoich miejscach.
   - **Zrzut 5:** widok z kabiny (klawisz 1). Czy widać wnętrze, kierownicę i tarczę prędkościomierza, czy oczy kierowcy są w sensownym miejscu.
   - **Zrzut 6:** w ruchu. Czy wskazówka prędkościomierza się rusza, czy kierownica się obraca, ile wynosi prędkość maksymalna (spodziewane około 90 km/h na 5. biegu).
   - Sprawdź klakson i dźwięk zmiany biegów.
5. **Dodatkowo, jeśli Star jeździ:** w warsztacie zmień opony, tarcze i piasty na „Star 200: …" (nasze koła 8,25-20). **Zrzut 7:** Star na własnych kołach.
6. **Dodatkowo, akcesorium:** tylko jeśli masz własną Scanię R (2009) albo Renault Magnum. W warsztacie poszukaj wśród części przodu pozycji „EUTrack test 0". Jeśli nie ma takiej kategorii części, pomiń ten krok.
7. Zamknij grę i **skopiuj `game.log.txt`**.

## Co odesłać

- `game.log.txt` (pełny plik).
- Zrzuty, które udało się zrobić.
- Jedno zdanie: na którym kroku się skończyło.

Po teście możesz wyłączyć obie paczki. Jeśli kupiłeś Stara, sprzedaj go przed wyłączeniem albo przywróć kopię profili.

**Wersja paczek:** SHA-256 Star 200 `589a7955f25149d2…`, akcesorium `8f4c53e30e3b1cc7…`.
