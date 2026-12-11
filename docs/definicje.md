# Definicje ciężarówki w aktualnej grze

> **Pierwszeństwo:** układ paczki i definicji działającego moda opisany w `docs/wzorzec_dzialajacego_moda.md` jest ważniejszy niż ten dokument (przykład SCS jest z ok. 2015 r.). Paczka testowa 1b (`mod/star200_test/`, `bash tools/build.sh star200_test`) idzie za wzorcem; ten plik opisuje etap 0 i dokumentację.

Stan na 11.12.2026 (zadanie GRE-176). Założona wersja gry: **ETS2 1.61** (niepotwierdzona; narzędzia konwersji 2.21 są opisane jako „1.58+"). Wiki SCS wspomina już atrybut dodany w 1.62 (`doors` w kabinie), więc gra może być nowsza.

Źródła: strony dokumentacji modowania SCS (`modding.scssoft.com/wiki`, czytane 11.12.2026) oraz przykład `sample_truck_base` z SCS Blender Tools, czytany wyłącznie jako wzorzec formatu. Z przykładu niczego nie kopiujemy; nasze definicje są w `mod/` i są napisane od nowa.

Strony wiki, na których opiera się ten dokument:

- `Documentation/Engine/Game_data/Player_trucks_definitions` — układ katalogów ciężarówki, dealera i przeglądarki,
- `Documentation/Engine/Units/accessory_truck_data` (edytowana dla 1.61), `accessory_data`, `accessory_chassis_data`, `accessory_cabin_data`, `accessory_interior_data`, `accessory_engine_data`, `accessory_transmission_data`, `accessory_paint_job_data`, `accessory_wheel_data`, `accessory_rim_data`, `vehicle_wheel_accessory`, `vehicle_paint_job_accessory`,
- `Documentation/Engine/Sound` i podstrony `TruckEngine`, `TruckTransmission`, `TruckChassis`, `Modding`,
- `Documentation/Engine/Mod_manager` (manifest, ikona, opis),
- `Documentation/Tools/Game_Archive_Extractor`,
- przewodniki zmian `Games/ETS2/Modding_guides/1.37`, `1.39`, `1.40`, `1.44`, `1.47`, `1.50`,
- samouczek `Tutorials/Beginners/Truck_accessory` (części 1–3).

## 1. Najprostsza ciężarówka u dealera: lista plików

Ścieżki względem korzenia paczki. `<ciezarowka>` to katalog w zapisie `marka.model` (u nas `eutrack.box`).

| Plik | Klasa jednostki | Rola | U nas |
|---|---|---|---|
| `manifest.sii` | `mod_package` | opis paczki w Menedżerze modów | `mod/ciezarowka/manifest.sii` |
| `mod_description.txt` | — | opis (UTF-8, znaczniki kolorów) | jest |
| `mod_icon.jpg` | — | ikona, **JPG dokładnie 276×162 px** | generowana przy budowaniu |
| `def/vehicle/truck/<ciezarowka>/data.sii` | `accessory_truck_data` | marka i model (`info[]`), kamery, reguły zastępcze `fallback[]` | jest |
| `…/chassis/*.sii` | `accessory_chassis_data` | model, kolizja, wariant, osie, masy, zbiornik | `4x2.sii` |
| `…/cabin/*.sii` | `accessory_cabin_data` | model kabiny (u nas ten sam plik, inny wariant) | `box.sii` |
| `…/interior/*.sii` | `accessory_interior_data` | wnętrze; u nas bez modelu | `empty.sii` |
| `…/engine/*.sii` | `accessory_engine_data` | moment, pojemność, obroty, dźwięki silnika | `test.sii` |
| `…/transmission/*.sii` | `accessory_transmission_data` | przełożenia, dźwięki skrzyni | `test.sii` |
| `…/head_light/*.sii` | `accessory_head_lights_data` | reflektory (klasa tylko z przykładu, brak strony wiki) | `std.sii` |
| `…/paint_job/*.sii` | `accessory_paint_job_data` | lakier | `default.sii` |
| `def/vehicle/f_tire/*.sii`, `r_tire/` | `accessory_wheel_data` (`.ftire`, `.rtire`) | opony; model z wariantami `left`/`right` i lokatorem `bb` | `eutbox.sii` |
| `def/vehicle/f_disc/`, `f_hub/`, `f_nuts/`, `r_disc/`, `r_hub/`, `r_nuts/` | `accessory_rim_data` (`.fdisc`, `.fhub`, `.fnuts`, …) | tarcza, piasta, nakrętki; modele z wariantami `left`/`right` | `eutbox.sii` |
| `def/vehicle/truck_dealer/<marka>/*.sii` | `vehicle` + `vehicle_accessory`, `vehicle_paint_job_accessory`, `vehicle_wheel_accessory` | konfiguracja wystawiona u dealera; nazwa katalogu = marka | `man/eutrack_box.sii` |
| `def/vehicle/truck_desktop/*.sii` | jak wyżej | konfiguracja w przeglądarce ciężarówek (Truck Browser) | `eutrack_box.sii` |
| modele `.pmd/.pmg`, kolizja `.pmc`, materiały `/automat/…/*.mat`, tekstury `.tobj/.dds` | — | wynik konwersji | z `src/etap0/` |

Reguły zastępcze w `data.sii`: według strony `accessory_truck_data` (zmienianej dla 1.61) obowiązkowych jest **15**: `chassis, cabin, engine, transmission, f_tire, f_disc, f_hub, f_nuts, r_tire, r_disc, r_hub, r_nuts, head_light, paint_job, interior`. Strona `Player_trucks_definitions` (edytowana w marcu 2026) wciąż wymienia 8 reguł z `f_wheel`/`f_tire` i obowiązkowy katalog `sound/` — wiki jest tu niespójna; przyjęliśmy nowszą stronę z dopiskiem o 1.61.

Opcjonalne i pominięte w teście: `accessory/` (akcesoria w warsztacie; podkatalog = nazwa lokatora modelu), `fallback.sii` na poziomie ciężarówki (konfiguracja zastępcza, gdy zapis gry wskazuje ciężarówkę usuniętą z danych), `truck_dealer_uk/` i `truck_desktop_uk/` (wersje z kierownicą po prawej, gdy profil zaczyna w Wielkiej Brytanii), `truck_used/` (używane), `truck_company/` (szybkie zlecenia), LOD-y, cień, wycieraczki, lokatory świateł.

Nazwy jednostek: człony rozdzielone kropkami, każdy człon najwyżej 12 znaków (`a-z`, `0-9`, `_`); jednostki anonimowe zaczynają się kropką. Zasada obejmuje też `mod_package` (sprawdza ją `tools/sprawdz_sii.py`).

## 2. Gdzie przykład SCS jest starszy niż gra

Przykład pochodzi z ok. 2015 r. (model zapisany w Blenderze 2.76 i dodatku 0.6). Różnice ustalone z dokumentacji:

| Obszar | W przykładzie | Według dokumentacji dla aktualnej gry |
|---|---|---|
| **Dźwięk** | katalog `sound/` z `exterior.sii` i `interior.sii` (`accessory_sound_data`, pliki `.ogg` w `sound_data` / `sound_engine_data`, `@include common_sound_*.sui`), a w konfiguracji dealera akcesoria `vehicle_sound_accessory` (`soundint`, `soundext`) | od **1.37** dźwięk to FMOD (banki `.bank` + `.bank.guids`); od **1.39** każde akcesorium ma tablicę `sounds[]` w zapisie `"nazwa\|ścieżka"`, gdzie ścieżka to plik `.soundref` (`source="/sound/…bank#zdarzenie"`), bezpośrednie `bank#zdarzenie` albo `-` (brak). Silnik: `engine, exhaust, exhaust_ignite, start_bad, turbo`; skrzynia: `air_gear, retarder, gear_grind, gear_wrong`; podwozie: `air_brake, air_cutoff, reverse, lift_axle, hook_attach, hook_detach, trailer_cables`; kabina: `horn, air_horn, aero_noise, rain_noise`; wnętrze: ok. 21 zdarzeń. Atrybut `sound` silnika usunięty w 1.39. Wśród 15 obowiązkowych reguł nie ma typu dźwięku. |
| **Koła** | `f_rim`/`r_rim` (`accessory_rim_data`, `.frim`) + `f_tire/1.sii`; reguły `f_rim\|steel.sii` | opona + tarcza + piasta + nakrętki (`f_tire`, `f_disc`, `f_hub`, `f_nuts` i odpowiedniki `r_`), wszystkie w regułach zastępczych; domyślne dla typów w `def/vehicle/rim_data.sii`; od **1.44** typy kół nie tylko F/R (`s_`, `d_`…) |
| **`info[]` ciężarówki** | marka, model | od **1.61**: `[0]` marka, `[1]` model, `[2]` opis, `[3]` krótka marka, `[4]` seria |
| **Napęd** | `powered_wheel[]` na każde koło | `powered_axle[]` na oś (`kerb_weight[]`, `residual_travel[]` też na oś) |
| **Wnętrze** | `dashboard_path: "/ui/dashboard/man_tgx.sii"`, `glass.dat`, `seat.sui`, `animations.sui` | szyby w `glass.sui` (`glass.dat` to zapis przestarzały); nowe: `wiper_duration_and_delay` (1.35, zastąpiło `wiper_delay`), `sounds[]` (1.39), `show_chassis_rear` (1.44), tylko 8 kolorów `dashboard_color[]` dla moderów (1.47), `wiper_main_cycle` (1.61) |
| **Silnik** | `torque`, `volume`, `info[]` | dodatkowo `rpm_range_power` (1.37, `rpm_range_power_boost` przestarzałe), `auxiliary_brakes` (1.40), `type` (1.50; `petrol` od 1.61), `cold_start_rpm`, `flywheel_inertia` (1.61), `adblue_consumption` |
| **Kabina** | model, wariant, wycieraczki | dodatkowo `windows_model` (1.37), `sounds[]` (1.39), `suspension_type` (1.47), `rear_wiper_anim`, `animation` (1.61), `doors` (1.62) |
| **Światła** | parametry wiązek w `head_light` i maski `/material/custom/…` | zachowanie lamp w `/def/default_vehicle_lamp_setup.sii`, nadpisywane przez `lamp_setup` w podwoziu (1.40, opisane jako eksperymentalne); klasa `accessory_head_lights_data` nie ma strony w wiki |
| **Akcesoria** | `name, price, unlock, icon, exterior_model` | dodatkowo `part_type` (1.44), `overrides` (1.27); cena 0 ukrywa akcesorium w sklepie; od **1.61** piny akcesoriów w przeglądarce (`pin_*`, `use_non_wheel_pin_placement_from_model`) i `trims` |
| **Dealer i przeglądarka** | `truck_dealer/man/man_0.sii` (bez ramy `SiiNunit`), `truck_desktop/man_sample.sii` | ten sam podział katalogów; przeglądarka przyczep osobno w `trailer_desktop` (1.44); używane w `truck_used/` |
| **Kamery** | `camera.interior.man.tgx` | wzorzec `camera.interior.<marka>.<model>`; czy jednostki dla konkretnych ciężarówek istnieją w 1.61, dokumentacja nie mówi |

## 3. Czego nie wiemy (i jakie przyjęliśmy założenia)

1. **Czy gra przyjmie ciężarówkę bez akcesoriów dźwięku.** Przyjęliśmy, że tak (brak typu dźwięku w 15 regułach). Ciężarówka jest cicha.
2. **Kamera wnętrza.** Nie mamy własnej jednostki kamery i nie znamy jej klasy. Wskazujemy `camera.interior.renault.magnum` (nazwa z wzorca dokumentacji, niesprawdzona). Jeśli nie istnieje, log pokaże nierozwiązane odwołanie.
3. **Wnętrze bez modelu.** Nie wiemy, czy `accessory_interior_data` bez `model` jest dopuszczalne. Ścieżek modeli wnętrz z gry nie znamy, więc nie wskazujemy żadnego.
4. **Gdzie gra szuka plików kół** wskazanych regułą `f_tire|plik.sii`. Przyjęliśmy katalogi ogólne `def/vehicle/f_tire/` itd. (jak w przykładzie dla `f_rim`). Nie wiemy, czy piasty i nakrętki nie są dziś przypisane do konkretnych ciężarówek.
5. **Wymagania modelu koła** poza wariantami `left`/`right` i lokatorem `bb` (np. czy tarcza musi mieć lokator osadzenia opony). Lokator `bb` położyliśmy jak w przykładzie: na zewnętrznej krawędzi opony, w odległości promienia.
6. **Nazwy lokatorów kół** (`wheel_f_0_0`, `wheel_r_1_0`…) wzięte z modelu przykładu; nie wiemy, czy się nie zmieniły.
7. **Wspólny model podwozia i kabiny z wariantami** (jak w przykładzie). Dokumentacja kabiny opisuje ten układ jako typowy dla ETS2, ale nie wiemy, jak gra łączy oba warianty (czy kabina jest ustawiana według lokatora `cabin`).
8. **Reflektory**: klasa i minimalny zestaw atrybutów `accessory_head_lights_data` tylko z przykładu.
9. **Katalog dealera**: nazwa katalogu ma być marką; `man` z przykładu. Nie wiemy, czy w 1.61 dealer filtruje też po `info[0]` (u nas „EUTrack").
10. **Ikony akcesoriów** wskazują nazwy ikon z przykładu (`engine_01`, `f_grill_09`…); mogą już nie istnieć — wtedy tylko brak obrazka.
11. **Nazwa katalogu Renault Magnum**: samouczek pisze `renault_magnum`, przykład SCS używa kropki (`scania.r`). Przyjęliśmy `renault.magnum`; paczka akcesorium zawiera wersję także dla `scania.r`.
12. **Czy model z eksportu bez interfejsu i kolizja `.pmc` są poprawne dla gry** — konwerter je przyjmuje, gra jeszcze nie widziała.
13. **Wersja gry** — do odczytania z pierwszych wierszy `game.log.txt`.

## 4. Czy potrzebne są definicje z gry użytkownika

**Tak, żeby z etapu 2 zdjąć zgadywanie.** Pierwszy test (`docs/test_1.md`) może wypaść dobrze bez nich, ale punkty 2–9 powyżej rozstrzygnie dopiero porównanie z aktualnymi plikami gry. Pliki z gry służą tylko do czytania jako wzorzec; nic z nich nie trafia do repozytorium ani do paczki.

### Co wyciągnąć

Wszystko jest w archiwum `def.scs` w katalogu gry. Potrzebne:

1. `def/vehicle/truck/renault.magnum/` — **cały katalog** jednej ciężarówki z gry (w tym `data.sii`, `chassis/`, `cabin/`, `interior/`, `engine/`, `transmission/`, `head_light/`, `paint_job/`, ewentualne `sound/` i pliki `.sui`). Jeśli takiego katalogu nie ma, dowolna inna ciężarówka z gry podstawowej.
2. Spis katalogów w `def/vehicle/truck/` (same nazwy) — rozstrzyga zapis `marka.model`.
3. `def/vehicle/truck_dealer/` — spis podkatalogów i jeden plik z katalogu `man/`.
4. `def/vehicle/truck_desktop/` — jeden plik.
5. `def/vehicle/f_tire/`, `f_disc/`, `f_hub/`, `f_nuts/` — spis plików i po jednym pliku; do tego `def/vehicle/rim_data.sii`.
6. Plik z definicją kamer wnętrza (szukamy tekstu `camera.interior.`, patrz niżej).
7. `def/default_vehicle_lamp_setup.sii`.

### Jak to zrobić na Windows 11

1. Pobrać oficjalny **SCS Game Archive Extractor** dla gier 1.55 i nowszych: `https://download.eurotrucksimulator2.com/scs_extractor_1_55.zip` (link ze strony `Documentation/Tools/Game_Archive_Extractor`). Rozpakować do nowego, pustego folderu, np. `C:\scs_extract`.
2. Znaleźć katalog gry: w Steam prawy przycisk na Euro Truck Simulator 2 → *Zarządzaj* → *Przeglądaj pliki lokalne*. Zwykle `C:\Program Files (x86)\Steam\steamapps\common\Euro Truck Simulator 2`.
3. W wierszu polecenia (`cmd`):
   ```
   cd /d C:\scs_extract
   scs_extractor.exe "C:\Program Files (x86)\Steam\steamapps\common\Euro Truck Simulator 2\def.scs" C:\scs_extract\def_gry
   ```
   (Narzędzie przyjmuje `archiwum [katalog_wyjściowy]`; strona wiki nie opisuje filtrów, więc rozpakowuje się całe `def.scs`.)
4. Kamery: w `cmd` w katalogu `C:\scs_extract\def_gry` uruchomić
   `findstr /s /m /c:"camera.interior." *.sii *.sui` — wypisze pliki z definicjami kamer; potrzebny jest jeden z nich.
5. Spakować wybrane katalogi i pliki z listy powyżej do jednego ZIP-a i przesłać w rozmowie. Nie wrzucać ich do repozytorium ani do folderu projektu w chmurze na stałe.

Do późniejszych etapów (nie teraz): spis `sound/truck/` z archiwum z dźwiękami (do wskazania dźwięku silnika z gry w etapie 2) i ścieżki modeli wnętrz.
