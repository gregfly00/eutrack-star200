# STAR 200 dla Euro Truck Simulator 2 — plan projektu

Stan na 11.12.2026. Plan jest punktem wyjścia do sesji developerskich; kontekst techniczny dla modelu jest w `CLAUDE.md`.

## 1. Cel

Własny mod od zera: **Star 200 skrzyniowy w późnej odmianie z kabiną 678** (tłoczona osłona przodu, lampy obrysowe na dachu; produkowana od 1986 r.), którym da się jeździć w ETS2. Wszystko robimy samodzielnie, z danych zebranych przez nas i narzędzi o jasnej licencji.

**Zasada nadrzędna: jeśli status prawny czegoś jest niejasny, nie korzystamy z tego.** Szczegóły w punkcie 3.

**Poziom dokładności: projekt testowy.** Dbamy o jak najlepszą jakość, ale dopuszczamy kompromis: brakujące wymiary szacujemy ze zdjęć zamiast czekać na dokumentację fabryczną. Każdy szacunek jest w danych oznaczony jako szacunek.

| | Zakres |
|---|---|
| **Wersja 1.0** | Model zewnętrzny, wnętrze z działającymi wskaźnikami, lakier do wyboru, dane silnika i skrzyni wg dokumentacji, kupno u dealera w grze |
| **Później** | Wywrotka (W200), wczesna atrapa, ładunek na skrzyni, przyczepa, własny dźwięk silnika S359, publikacja |

Wariant skrzyniowy przyjąłem jako domyślny, bo jest najprostszy geometrycznie. Jeśli wolisz zacząć od wywrotki, zmienia się tylko etap 3.

## 2. Co jest już sprawdzone

Cały tor produkcyjny działa w przestrzeni roboczej w chmurze, bez Windowsa. Test odtwarza się dwoma poleceniami (`tools/setup_cloud.sh`, potem `tools/smoke/run_smoke.sh`); świeża instalacja trwa około minuty.

| Krok | Wynik |
|---|---|
| Blender 5.1.2 bez interfejsu (moduł `bpy`) | działa |
| Dodatek SCS Blender Tools v2.4.1.9 | działa po trzech obejściach opisanych w `CLAUDE.md` |
| Eksport modelu do formatu pośredniego (PIM/PIT) | działa |
| SCS Conversion Tools 2.21 pod Wine 9 → pliki gry (PMG/PMD) | działa |
| Konwersja tekstury TGA → DDS | działa |
| Podgląd modelu: render na procesorze, 960×540 | 7–12 s na klatkę |
| Materiały SCS ustawiane skryptem (lakier, guma, metal, szyba) | eksport i konwersja bez ostrzeżeń (11.12.2026) |
| Części, warianty, lokatory i bryły kolizji | eksport i konwersja działają (11.12.2026) |
| Animacja (PIS/PIA → PMA) bez interfejsu Blendera | eksport i konwersja działają na obiekcie próbnym (11.12.2026) |

**Jeszcze niesprawdzone:**

- czy gra wczytuje wynik (to pierwszy krok etapu 0),
- czy gra przyjmuje materiały, kolizję i animację, które przechodzą przez konwerter,
- zgodność narzędzi 2.21 (opisanych jako „1.58+") z Twoją wersją gry.

## 3. Czyste źródła

Nic nie trafia do projektu bez wpisu w rejestrze źródeł (`data/zrodla.md`): skąd pochodzi, na jakiej podstawie wolno z tego korzystać, kto i kiedy sprawdził.

| Źródło | Status | Jak korzystamy |
|---|---|---|
| Blender, Wine | wolne oprogramowanie | narzędzia |
| ruamel.yaml 0.19.1 | licencja MIT | narzędzie: czytnik danych modelu, instalowany przez `tools/setup_cloud.sh`, nie trafia do repozytorium ani do moda |
| SCS Blender Tools (wydanie nieoficjalne) | GPL v2, plik licencji w repozytorium | narzędzie |
| SCS Conversion Tools, dokumentacja modowania SCS | oficjalnie udostępnione przez SCS do tworzenia modów | narzędzie i opis formatów |
| Przykładowa ciężarówka SCS (`sample_truck_base`) | oficjalny przykład dla modderów | tylko do czytania jako wzorzec układu plików; nic z niej nie kopiujemy do moda |
| Definicje z Twojej kopii gry | zawartość SCS | tylko do czytania jako wzorzec formatu; nic nie kopiujemy |
| Dane techniczne i wymiary pojazdu | fakty | z dokumentacji fabrycznej; w repozytorium liczby i opis źródła, bez skanów |
| Zdjęcia pojazdu | zależnie od autora | do oglądania przy modelowaniu; jako tekstury wyłącznie zdjęcia Twojego autorstwa |
| Tekstury | własne | generowane skryptami albo malowane od zera |

**Poza projektem:**

- **Istniejący mod „F.S.C. Star 200".** Nie znaleźliśmy dla niego żadnej licencji, a autorów jest kilku. Nie pobieramy go, nie czytamy jego plików i nie używamy jako źródła danych.
- **Generatory modeli 3D ze zdjęć.** Niejasny status wyników i słaba jakość siatki.
- **Tekstury, dźwięki i modele z internetu** bez jednoznacznej licencji.

**Bramka publikacji.** Wersja 1.0 jest na własny użytek. Przed ewentualnym udostępnieniem trzeba osobno wyjaśnić trzy rzeczy, których dziś nie umiem potwierdzić w oficjalnych źródłach: użycie nazwy i znaku „Star", zasady SCS dotyczące modów odwołujących się do dźwięków gry oraz warunki Steam Workshop. Do tego czasu paczek moda nie publikujemy. Repozytorium ze źródłami jest publiczne z decyzji użytkownika (11.12.2026); zawiera kod, dane i plan, bez paczek do gry.

## 4. Jak pracujemy

1. **Model jako kod.** Stara budują skrypty Pythona z pliku wymiarów. Każdą zmianę da się powtórzyć i cofnąć; nikt nie klika ręcznie w Blenderze.
2. **Jedno polecenie buduje moda:** skrypty → eksport → konwersja → paczka `.scs`.
3. **Ja oglądam rendery, Ty oglądasz grę.** Po każdym etapie dostajesz paczkę, wrzucasz ją do gry i odsyłasz zrzuty ekranu oraz `game.log.txt`.
4. **Źródła w repozytorium Git.** Przestrzeń robocza w chmurze nie jest trwała (do około 30 dni), więc wszystko, co ważne, musi być w repozytorium albo w folderze EUTrack.

**Gra działa na osobnym komputerze z Windows 11.** Paczkę dostajesz jako plik w rozmowie, pobierasz ją na tym komputerze i kopiujesz do `Dokumenty\Euro Truck Simulator 2\mod`; log gry to `Dokumenty\Euro Truck Simulator 2\game.log.txt`. Pętlę można skrócić, otwierając tę rozmowę w aplikacji Claude na komputerze z grą i podłączając tam folder gry.

## 5. Układ projektu

```
EUTrack/
  PLAN.md, CLAUDE.md
  data/            wymiary i dane techniczne (spec.yaml), rejestr źródeł (zrodla.md)
  src/star/        skrypty budujące model (kabina, rama, skrzynia, koła, wnętrze)
  mod/             pliki moda pisane ręcznie: definicje .sii, manifest, ikony
  tools/           instalacja toru, budowanie, testy
  build/           wyniki budowania (poza repozytorium)
```

## 6. Etapy

Każdy etap kończy się czymś, co widać w grze albo na renderze.

### Etap 0 — Pudełko w grze
Cel: potwierdzić, że gra wczytuje to, co produkuje tor.
- Założyć repozytorium, przenieść do niego `tools/`.
- Skrypt budujący paczkę `.scs` (manifest, opis, ikona).
- Najprostsza ciężarówka z pudełkiem zamiast kabiny; definicje piszemy sami według dokumentacji SCS.
- Jako wzorzec formatu czytamy przykład SCS i definicje dowolnej ciężarówki z Twojej kopii gry (przykład jest stary i część formatów się zmieniła).
- **Gotowe, gdy:** pudełko stoi u dealera i da się nim ruszyć, a log gry nie ma błędów moda.

### Etap 1 — Dane
Cel: komplet wymiarów, zanim powstanie geometria.
- `data/spec.yaml` istnieje po pierwszym przeglądzie źródeł; do uzupełnienia wymiary kabiny, podwozia i tablicy przyrządów.
- Pozostałe wymiary (szerokość kabiny, przód odmiany 678, rozstaw kół) szacowane ze zdjęć frontalnych tą samą metodą co wymiary boczne.
- Układ tablicy przyrządów odczytany ze zdjęć wnętrza; zdjęcia służą tylko do oglądania.
- Każda liczba ma w pliku źródło; wartości z pamięci są oznaczone jako niepotwierdzone.
- **Gotowe, gdy:** z samego `spec.yaml` da się narysować rzut boczny i przedni, a nałożone na zdjęcia zgadzają się z nimi.

### Etap 2 — Bryła i pierwsza jazda
Cel: Star w skali, jeżdżący, jeszcze bez detali.
- Kabina, rama, skrzynia i koła jako proste bryły o właściwych proporcjach.
- Wnętrze i dźwięk tymczasowo wskazane w definicjach na zasoby gry (bez kopiowania plików), tylko na czas testów.
- Definicje silnika i skrzyni z danych etapu 1.
- **Gotowe, gdy:** sylwetka w grze jest rozpoznawalna jako Star 200, a koła stoją na jezdni i trafiają w nadkola.

### Etap 3 — Nadwozie
- Kabina 642: przetłoczenia, atrapa z napisem, zderzak z podwójnymi reflektorami, drzwi, szyby, lusterka, wycieraczki, oświetlenie dachowe.
- Podwozie: rama, zbiorniki, osie, resory, błotniki, wał.
- Skrzynia ładunkowa z burtami.
- Rozłożenie tekstur, materiały, lakier wybierany w grze.
- Światła, cień, bryła kolizji, uproszczony model do widoku z daleka.
- **Gotowe, gdy:** zrzut z gry obok zdjęcia referencyjnego nie pokazuje różnic w proporcjach, a wszystkie światła działają.

### Etap 4 — Wnętrze
- Tablica przyrządów, kierownica dwuramienna, fotele, boczki drzwi, dźwignie, pedały.
- Animacje: kierownica, wskazówki, kontrolki, wycieraczki.
- Kamery kierowcy, lusterka, szyby od środka.
- **Gotowe, gdy:** prędkościomierz i pozostałe wskaźniki pokazują to samo co interfejs gry.

### Etap 5 — Jazda i dźwięk
- Dostrojenie mas, zawieszenia i przełożeń, żeby auto zachowywało się jak 6-tonowa ciężarówka o mocy 150 KM.
- Dźwięk: w wersji 1.0 wskazany w definicjach na dźwięk z gry (bez kopiowania plików); własny wymaga Twoich nagrań i programu FMOD Studio na Macu.
- **Gotowe, gdy:** prędkość maksymalna i przyspieszenie zgadzają się z danymi fabrycznymi.

### Etap 6 — Wykończenie
- Ikony w interfejsie, opis, zestaw lakierów ze zdjęć (szary, zielony z czerwoną skrzynią, pomarańczowy z kremową).
- Test na czystym profilu i przegląd logu.
- Warianty z listy „później" według Twoich priorytetów.

## 7. Dane

Pierwszy przegląd źródeł jest zrobiony (11.12.2026). Wyniki: `data/spec.yaml` (wartości ze statusem i źródłem) oraz `data/zrodla.md` (rejestr źródeł, dokumenty do zdobycia, miejsca do fotografowania).

**Co już mamy** (25 wartości potwierdzonych w kilku źródłach, 17 z jednego źródła, 11 rozbieżnych):

- układ napędowy w komplecie: silnik S359 (6842 cm³, 150 KM przy 2800 obr/min, 432 Nm), przełożenia skrzyni S5-45 i mostu; wyliczona z nich prędkość maksymalna zgadza się z fabrycznymi 90 km/h,
- wymiary główne: rozstaw osi 3400 mm, skrzynia ładunkowa 4500 × 2200 mm, ogumienie 8,25-20,
- chronologia i trzy odmiany kabiny: 642, 642M (1985–86), 678 (od 1986).

**Szacunki ze zdjęcia** (11.12.2026): brakujące wymiary boczne wyznaczyłem z jednego zdjęcia w widoku ukośnym, kalibrując je rozstawem osi. Trzy wielkości kontrolne wyszły zgodnie ze źródłami (długość skrzyni 4499 wobec 4500 mm, wysokość burty 489 wobec 500 mm, wysokość dachu kabiny 2329 wobec 2330 mm), więc dokładność metody oceniam na 3–5%. Dzięki temu są już: wysokość i długość kabiny, położenie drzwi i szyb, zwisy, wysokość podłogi skrzyni, zderzak, zbiornik paliwa.

**Czego nadal brakuje:**

- szerokość kabiny i rozstaw kół (tylko zgrubne szacunki),
- geometria przodu kabiny 678 — do wymierzenia ze zdjęć frontalnych,
- układ tablicy przyrządów,
- rozmieszczenie reszty osprzętu na ramie.

**Żadna wartość nie została sprawdzona w dokumentacji fabrycznej** i przy obecnych ustaleniach nie będzie. Rozbieżności między źródłami (długość 6430/6470 mm, szerokość 2350/2480 mm, masa własna 4200/4650/4800 kg) rozstrzygamy wartością roboczą zapisaną w `spec.yaml`.

## 8. Ryzyka

| Ryzyko | Skutek | Zabezpieczenie |
|---|---|---|
| Gra odrzuca wynik toru | blokada | etap 0 sprawdza to przed jakąkolwiek pracą nad modelem |
| Dodatek SCS jest nieoficjalny i zależy od wersji Blendera | tor przestaje działać po aktualizacji | wersje przypięte w `setup_cloud.sh` |
| Aktualizacja gry zmienia format definicji | mod przestaje się ładować | trzymamy się jednej wersji gry do końca wersji 1.0 |
| Wymiary szacowane ze zdjęć zamiast z dokumentacji | odchyłki rzędu 3–5%, większe dla szerokości i przodu kabiny | szacunki oznaczone w danych; wymiary w kodzie jako parametry, więc poprawka nie wymaga przebudowy modelu |
| Materiał o niejasnym pochodzeniu trafia do projektu | konieczność wycofania pracy | rejestr źródeł; bez wpisu nic nie wchodzi do repozytorium |
| Samodzielny research trwa dłużej | etap 1 się wydłuża | etap 2 może ruszyć na wymiarach głównych, detale dochodzą później |
| Wnętrze i animacje okażą się trudne bez interfejsu Blendera | opóźnienie etapu 4 | próba jednej animacji już w etapie 2; w razie potrzeby Blender lokalnie |
| Ładunek na skrzyni wymaga innego typu pojazdu w grze | brak przewozu ładunków w wersji 1.0 | poza zakresem 1.0; osobne rozpoznanie |
| Własny dźwięk wymaga nagrań i FMOD Studio | brak dźwięku S359 | w 1.0 dźwięk wskazany na zasoby gry |

## 9. Decyzje po Twojej stronie

1. **Numer wersji gry** — do odczytania z logu przy pierwszym teście (gra działa na osobnym komputerze z Windows 11).
2. **Repozytorium GitHub** — prywatne, do podłączenia w sesji. Bez niego źródła żyją tylko w folderze EUTrack.
3. **Podłączenie folderu gry do sesji na komputerze z Windows** — opcjonalne, skraca każdą rundę testów.
4. **Wariant startowy** — skrzyniowy (domyślnie) czy wywrotka.

**Rozstrzygnięte 11.12.2026:**

- Kabina: odmiana 678.
- Dokumentacji fabrycznej nie kupujemy; szacujemy ze zdjęć.
- Istniejący mod jest całkowicie poza projektem.

**Mile widziane, nieobowiązkowe:** własne zdjęcia Stara 200 na wprost z przodu, z boku i z tyłu oraz wnętrza. Poprawią dokładność przodu i tablicy przyrządów i mogą posłużyć jako tekstury.

## 10. Lista zadań

Plan jest rozpisany na zadania w Linear, w projekcie „STAR 200 dla ETS2". Kamienie milowe odpowiadają etapom z punktu 6. Każde zadanie ma zakres, kryterium ukończenia i wykonawcę; zadania z prefiksem „[Poza dev]" to testy w grze i materiały po stronie użytkownika.

## 11. Pierwsza sesja developerska

1. `bash tools/setup_cloud.sh && bash tools/smoke/run_smoke.sh` — tor działa.
2. Repozytorium i układ katalogów z punktu 5, w tym `data/zrodla.md`.
3. Etap 0 do końca: paczka `.scs` z pudełkiem, test w grze.
4. Równolegle zbieranie źródeł do etapu 1.
