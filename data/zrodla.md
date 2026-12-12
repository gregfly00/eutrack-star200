# Rejestr źródeł

Stan na 11.12.2026. Zasada projektu: jeśli status prawny źródła jest niejasny, nie korzystamy z niego. Z każdego źródła bierzemy wyłącznie fakty (liczby, daty, nazwy), nigdy tekst, ilustracje ani pliki.

Identyfikatory z tej tabeli są używane w `spec.yaml` w polu `zrodla`.

## A. Źródła wykorzystane

| ID | Źródło | Rodzaj | Co wzięliśmy | Uwagi o wiarygodności |
|---|---|---|---|---|
| `POLMO1980` | „Informacja dotycząca zabezpieczenia silników wysokoprężnych dla samochodów rodziny Star", Ministerstwo Przemysłu Maszynowego / Zjednoczenie Przemysłu Motoryzacyjnego POLMO, oprac. MOTOPROJEKT Warszawa, ok. 1980. Biblioteka Cyfrowa Politechniki Śląskiej: `https://delibra.bg.polsl.pl//Content/37666/BCPS_41183_1980_Informacja-dotyczaca.pdf` | dokument źródłowy z epoki, w publicznej bibliotece cyfrowej | dane silnika 359: układ, pojemność, moc, moment, zużycie jednostkowe | Najmocniejsze źródło w zestawie. Odczyt z OCR: średnica i skok, masa i wymiary silnika są niepewne. |
| `LGT` | Lubelska Galeria Transportowa, opisy pojazdów na podwoziu Star 200: `https://fototransport.kolej.org.pl/details.php?image_id=1289`, `…image_id=1765`, `…image_id=702` | galeria hobbystyczna z tabelą danych | masy, wymiary główne, skrzynia ładunkowa, przełożenia skrzyni i mostu, moment, obroty, ogumienie, obręcze, typ kabiny | Trzy opisy podają te same liczby. Strona nie podaje własnych źródeł. W dniu sprawdzenia strony zwracały błąd serwera; dane odczytane z wyników wyszukiwarki, więc tabela może być niepełna (obcięte m.in. pozycje po „Kabina kierowcy: typ 642"). |
| `FLEETLOG` | Michał Kij, „Star 200. Duma i uprzedzenie?", fleetLOG.pl, 12.07.2025: `https://fleetlog.pl/aktualnosci/star-200-duma-i-uprzedzenie/` | artykuł historyczny w prasie branżowej | chronologia, odmiany kabiny (642, 642M, 678), rozstawy osi wersji, skrzynia biegów, zawieszenie, układ kierowniczy | Autor podpisany, artykuł spójny z pozostałymi źródłami. 81 zdjęć, w tym tablica przyrządów z 1985 r. — tylko do oglądania. |
| `TM2017` | Robert Przybylski, „Jedenastka ze Starachowic", Trucks&Machines nr 9/2017: `https://www.trucks-machines.pl/samochody-ciezarowe/historia/764-jedenastka-ze-starachowic` | artykuł historyczny (o Starze 1142) z bibliografią | rozpiętość przełożeń S5-45 i moment wejściowy, długość skrzyni ładunkowej (pośrednio), elementy wspólne ze Starem 200 | Podaje źródła: A. Chmielnicki „Star znad Kamiennej", gazeta zakładowa „Budujemy samochody", relacje pracowników. |
| `WIKI_PL` | Wikipedia (pl), hasło „Star 200", odczyt przez kopię na wikiwand.com | encyklopedia społecznościowa | rozstawy osi wersji, masy własne wersji, zbiornik paliwa, liczba miejsc, długości | Tylko jako trop. Wysokość „do 3800 mm" jest niewiarygodna. Strony nie udało się otworzyć w całości; dane z wyników wyszukiwarki. |
| `WIKI_EN` | Wikipedia (en), hasła „Star 200", „Star 1142", „Star 244", „Star 28/29" | encyklopedia społecznościowa | lata produkcji, ładowność, masa przyczepy, zużycie paliwa, wymiary pokrewnych modeli | Tylko jako trop. Hasło „Star 200" przeczy samo sobie (silnik „V6" w tabelce, rzędowy w tekście; masa własna 4800 i 4200 kg). |
| `WIKI_T359E` | Wikipedia (pl), hasło „Star T359E": `https://pl.wikipedia.org/wiki/Star_T359E` | encyklopedia społecznościowa | średnica cylindra i skok tłoka S359M | Zgodne z `MASZYNY` i z wyliczoną pojemnością. |
| `MASZYNY` | maszyny.pw, „Silnik S359 oraz S359M": `https://www.maszyny.pw/index.php/star-266/219-silnik-359-oraz-359m` | strona hobbystyczna | średnica, skok, stopień sprężania, moc, moment i obroty | Dane z wyników wyszukiwarki; strony nie udało się otworzyć. Nie podaje źródeł. |
| `POLAUTA` | polskie-auta.pl, „Star 200 oraz 28/29": `http://www.polskie-auta.pl/stara/star200.htm` | strona hobbystyczna | dane prototypu z 1965 r. | Dotyczy prototypu, nie wersji seryjnej. Używane tylko do porównania. |
| `PZ_OGL` | Ogłoszenie sprzedaży Stara 200 11T, platformazakupowa.pl, postępowanie 1305159 | dane jednego egzemplarza | rozstaw osi 3350 mm w wywrotce, DMC 11 000 kg | Pojedynczy egzemplarz w zabudowie samowyładowczej; pokazuje rozrzut danych między wersjami. |
| `CENEO_OGL` | Ogłoszenie sprzedaży Stara 200, ceneo.pl/79989790 | dane jednego egzemplarza | wysokość burt 540 mm, zbiornik 150 l, ogumienie | Pojedyncze ogłoszenie, wewnętrznie niespójne (silnik SW-400 z mocą 110 kW). Niska wiarygodność. |
| `MUZEUM` | Doniesienia PAP (dzieje.pl) i Radia Kielce o kolekcji Muzeum Przyrody i Techniki w Starachowicach; strona miasta o „Ścieżce STAR-a" | informacje prasowe | gdzie można obejrzeć i sfotografować zachowane egzemplarze | — |
| `FOTO_BOK` | Pomiar ze zdjęcia nr 5 przekazanego przez użytkownika (pomarańczowy skrzyniowy, widok ukośny z lewej). Skrypt: `tools/pomiar_zdjecia/estimate.py` | własny pomiar proporcji rzeczywistego pojazdu | wysokości i położenia wzdłużne kabiny, skrzyni, zderzaka, zbiornika | Kalibracja rozstawem osi 3400 mm. Trzy wielkości kontrolne wyszły zgodnie ze źródłami (skrzynia 4499 wobec 4500, burta 489 wobec 500, dach kabiny 2329 wobec 2330). Dokładność ok. 3-5%. Samo zdjęcie nie trafia do projektu. |
| `FOTO_PRZOD_678` | Pomiar przodu kabiny 678 ze zdjęć nr 6 (zielony Star 200 na postumencie) i nr 3 (zielony z przyczepą) przekazanych przez użytkownika. Skrypt: `tools/pomiar_zdjecia/przod_z_tablicy.py` | własny pomiar proporcji rzeczywistych pojazdów | szerokość kabiny, ścięcia naroży, położenie elementów osłony przodu, zderzaka i reflektorów | Skala pozioma z tablicy rejestracyjnej 520 mm. Dwa egzemplarze dały szerokości zgodne w granicach 0,6-2,3%. Zdjęcie nr 3 pokazuje pojazd na wyższym podwoziu, więc wysokości wzięte tylko ze zdjęcia nr 6. Próba pełnej rekonstrukcji przestrzennej z jednego zdjęcia dała wyniki wewnętrznie sprzeczne i została odrzucona. Same zdjęcia nie trafiają do projektu. |
| `FOTO_DETALE_678` | Odczyty detali kabiny 678 (GRE-192/193, 12.12.2026) ze zdjęć przekazanych przez użytkownika: nr 6 i nr 3 (przód 678), nr 5 (bok kabiny 642, wspólna bryła drzwi i szyb bocznych), szara wywrotka z kabiną 678 od przodu, pomarańczowy pojazd z góry. Powiększenia z siatką pikseli; arkusze porównawcze z kamerą dopasowaną do zdjęcia: `tools/porownanie/porownaj.py` | własny odczyt proporcji rzeczywistych pojazdów | parametry robocze sekcji `kabina_678_detale` i części sekcji `kabina` (zaokrąglenia, szyba czołowa gięta na ścięcia naroży, szyby boczne, lusterka, wycieraczki, klamki, kierunkowskazy, błotnik, stopień), kolor lakieru tekstury (próbki pikseli) | Wartości tylko w `data/parametry_robocze.yaml` ze statusem `szacunek`; dokładność zwykle 10-30 %, część elementów zgadywana (opis przy wpisach). Zdjęcia nie trafiają do projektu. |
| `FOTO_PODWOZIE` | Odczyty podwozia, skrzyni i kół (GRE-194..196, 12.12.2026) ze zdjęć przekazanych przez użytkownika: nr 6 (zielony Star na postumencie: zderzak, tablica, haki, błotnik przedni, burty, zbiornik, błotnik tylny, koła, próbki koloru burt), nr 5 (pomarańczowy z boku: podział burt, zbiornik, filtr za kabiną, błotnik tylny), szara wywrotka z kabiną 678 (tarcza koła: otwory i nakrętki, błotniki, tłumik po prawej). Powiększenia z siatką pikseli; arkusze porównawcze z kamerą dopasowaną do zdjęć nr 6 i nr 5: `tools/porownanie/porownaj.py` | własny odczyt proporcji rzeczywistych pojazdów | parametry robocze sekcji `rama` (część), `zderzak`, `osprzet`, `skrzynia` (budowa burt, kolor), `kola` (bieżnik, tarcza, nakrętki), błotnik przedni w `kabina_678_detale` | Wartości tylko w `data/parametry_robocze.yaml` ze statusem `szacunek`; spód, strona prawa i tył pojazdu w większości zgadywane (opis przy wpisach). Zdjęcia nie trafiają do projektu. |
| `FOTO_WNETRZE` | Spis elementów wnętrza z dwóch zdjęć wnętrza przekazanych przez użytkownika (nr 1 i 4) | własny opis rzeczywistego pojazdu | lista wskaźników, kontrolek, przełączników, kierownica, drzwi, siedzenia | Odmiana kabiny na zdjęciach nieustalona; tablica częściowo zasłonięta kierownicą; położenia przybliżone. Przy wnętrzu (GRE-201..204) zdjęcia służą też do porównania renderów (`tools/porownanie/porownaj_wnetrze.py`, punkty kabiny i ogniskowa z metadanych EXIF zdjęcia nr 1); do repozytorium trafiają tylko liczby. Napisy na tarczach rysuje własna czcionka kreskowa w kodzie (bez plików czcionek). |
| `OBLICZENIA` | Własne przeliczenia w tym projekcie | wyliczenie | pojemność z wymiarów cylindra, przeliczenia jednostek, prędkości na biegach | Służą do sprawdzenia spójności, nie zastępują źródła. |

## B. Dokumenty, które mogłyby zastąpić szacunki

Decyzja z 11.12.2026: nie kupujemy dokumentacji; brakujące wymiary szacujemy ze zdjęć (projekt testowy, dopuszczalny kompromis). Lista zostaje jako droga do poprawy dokładności. Żadnego z tych dokumentów nie widzieliśmy. To one zawierają rysunki wymiarowe, których nie ma w internecie w wiarygodnej postaci.

| Dokument | Co da | Gdzie szukać |
|---|---|---|
| „Star 200. Instrukcja obsługi samochodu", Wydawnictwa Przemysłu Maszynowego WEMA; wydania m.in. 1975, 1981, 1988; wydanie z 1998 r. (Z. Koenig, L. Kenig, C. Kornecki, 100 s.) | wymiary główne z rysunkiem, masy i naciski osi, dane regulacyjne, opis tablicy przyrządów i przełączników, schemat elektryczny | antykwariaty i serwisy aukcyjne (egzemplarze papierowe są dostępne); biblioteki |
| „Star 200. Katalog części zamiennych", wyd. II, 1977 | rysunki zespołów w rozbiciu na części: kabina, rama, osie, skrzynia ładunkowa | antykwariaty i serwisy aukcyjne |
| „Katalog zespołów i części zamiennych samochodów marki Star. T. 1: Album rysunków zespołów samochodów STAR 200, 244, 266 i 1142", Sztab Generalny WP, Zarząd Techniczny, 1998 | album rysunków zespołów | Centralna Biblioteka Wojskowa w Warszawie (pozycja w katalogu) |
| Antoni Chmielnicki, „Star znad Kamiennej" | historia konstrukcji, zmiany w produkcji | biblioteki, antykwariaty |

Kupiony lub wypożyczony egzemplarz papierowy to jasne źródło. Z dokumentu przepisujemy liczby do `spec.yaml`; skanów nie umieszczamy w repozytorium.

## C. Gdzie sfotografować pojazd

- **Muzeum Przyrody i Techniki „Ekomuzeum" im. Jana Pazdura, ul. Wielkopiecowa 1, Starachowice.** Kolekcja około 20 ciężarówek Star, w tym Star 200, oraz silnik 359 na ekspozycji. Ekspozycja samochodów jest dostępna w sezonie letnim (1 kwietnia – 31 października wg informacji z 2018 r.; przed wyjazdem trzeba sprawdzić aktualne godziny).
- **„Ścieżka STAR-a" w Starachowicach:** Star 200 ustawiony przy Alei Niepodległości / ul. Ks. Kard. Stefana Wyszyńskiego, dostępny z ulicy.
- Zdjęcia zrobione osobiście przez użytkownika mogą służyć także jako tekstury.

## D. Tropy niesprawdzone lub odrzucone

| Źródło | Decyzja | Powód |
|---|---|---|
| Pliki PDF instrukcji i katalogów części na chomikuj.pl | **nie korzystamy** | skany wrzucone przez osoby prywatne, brak podstawy prawnej do pobrania |
| Rysunki „FSC Star 28-29 (1968)" na getoutlines.com i the-blueprints.com | **nie korzystamy, do wyjaśnienia** | opis „Creative Commons" bez wskazania wariantu licencji i autora; pochodzenie rysunku nieznane |
| Istniejący mod „F.S.C. Star 200" do ETS2 i jego opisy | **nie korzystamy** | nie znaleźliśmy licencji, autorów jest kilku |
| Strony ogólne (carterpolska.pl, polti.pl, wicarsworld.pl) | pominięte | powtarzają dane z Wikipedii bez źródeł |
| Wikimedia Commons, kategoria „Star trucks" | do sprawdzenia | zdjęcia mają jawne licencje przy każdym pliku; nadają się do oglądania, a jako tekstury tylko po sprawdzeniu warunków konkretnego pliku |

## E. Zdjęcia przekazane przez użytkownika (8 sztuk, 11.12.2026)

Pochodzenie zdjęć nie zostało ustalone, więc służą wyłącznie do oglądania. Obserwacje (moja interpretacja na podstawie opisu odmian kabiny w `FLEETLOG`, do potwierdzenia):

- pomarańczowy skrzyniowy z ozdobną atrapą i osobnymi literami „STAR": kabina **642** (do ok. 1985 r.),
- szara wywrotka, zielony skrzyniowy z czerwoną skrzynią, zielony na postumencie, pomarańczowy hakowiec: prosta tłoczona osłona przodu i lampy obrysowe na dachu, czyli kabina **678** (od 2. połowy 1986 r.),
- dwa zdjęcia wnętrza: tablica z okrągłymi wskaźnikami, siatka na szybach; odmiany kabiny nie da się z nich ustalić.

Zdjęcia pokazują więc dwie różne generacje kabiny. **Decyzja z 11.12.2026: wersja 1.0 odtwarza kabinę 678** (więcej zdjęć, prostszy przód, egzemplarz dostępny w Starachowicach).

## F. Źródła formatu plików moda (nie danych pojazdu)

Sprawdzone 11.12.2026. Z tych źródeł bierzemy wyłącznie wiedzę o formacie (nazwy klas, atrybutów i katalogów); definicje w `mod/` są napisane samodzielnie, bez kopiowania plików ani fragmentów.

| Źródło | Podstawa użycia | Co z niego wynika |
|---|---|---|
| Dokumentacja modowania SCS, `modding.scssoft.com/wiki` (strony wymienione w `docs/definicje.md`) | oficjalna dokumentacja udostępniona przez SCS dla twórców modów | układ katalogów ciężarówki, klasy jednostek i atrybuty, manifest i ikona moda, zmiany między wersjami gry |
| Samouczek SCS „Truck accessory" (`Tutorials/Beginners/Truck_accessory`) | jw. | układ paczki z akcesorium (test etapu 0) |
| `sample_truck_base` i `sample_base` z SCS Blender Tools | oficjalny przykład dla modderów, tylko do czytania | wzorzec formatu: nazwy lokatorów kół, układ wariantów podwozie/kabina, struktura modelu koła; GRE-193: sposób działania truckpaint (kolor lakieru w definicji liniowy, tekstura lakierowanych części prawie biała z alfą ok. 0,8, env_factor 0,3) - tylko jako fakt o formacie, nic nie skopiowane |
| `WZORZEC_MOD`: mod „Ford Trucks F-MAX" v4.0 (SimülasyonTÜRK i współautorzy), darmowy mod innej ciężarówki, dostarczony przez użytkownika 11.12.2026 jako przykład paczki działającej w jego grze | decyzja użytkownika z 11.12.2026: oprzeć się na strukturze działającego moda. Licencji moda nie znamy, więc czytamy wyłącznie fakty o formacie gry (układ katalogów, klasy, nazwy atrybutów, ścieżki zasobów gry). Żadnych plików, fragmentów definicji, wartości, modeli, tekstur ani dźwięków; mod nie trafia do repozytorium | aktualna struktura paczki i definicji ciężarówki, różnice wobec przykładu SCS: `docs/wzorzec_dzialajacego_moda.md` |
