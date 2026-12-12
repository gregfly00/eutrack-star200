# EUTrack — STAR 200 dla Euro Truck Simulator 2

Własny mod ciężarówki Star 200 (wariant skrzyniowy, kabina 678) budowany od zera. Plan etapów i kryteria ukończenia: `PLAN.md`. Ten plik to kontekst techniczny dla sesji developerskich.

## Zasady projektu

- Rozmowa z użytkownikiem po polsku.
- **Żadnych cudzych modeli, tekstur ani definicji.** Szczegóły w sekcji „Czyste źródła".
- **Model jako kod:** geometria powstaje ze skryptów `bpy` i danych w `data/spec.yaml`. Nie zapisujemy ręcznie edytowanych plików `.blend` jako źródła.
- Dane pojazdu: `data/spec.yaml` (każda wartość ma status i źródła), rejestr źródeł: `data/zrodla.md`. Nowa liczba bez źródła dostaje status `szacunek` albo `brak`, nigdy `potwierdzone`.
- **Cel wersji 1.0: Star 200 skrzyniowy z kabiną 678** (decyzja użytkownika z 11.12.2026).
- **Projekt testowy:** najlepsza osiągalna jakość, ale kompromis jest dopuszczalny. Dokumentacji fabrycznej nie kupujemy; brakujące wymiary szacujemy ze zdjęć (`tools/pomiar_zdjecia/estimate.py` pokazuje metodę) i zapisujemy ze statusem `szacunek`. Wymiary w kodzie modelu mają być parametrami czytanymi z `data/spec.yaml`.
- Trzymamy jedną wersję gry do końca wersji 1.0 moda.
- Lista zadań jest w Linear, w projekcie „STAR 200 dla ETS2" (zadania GRE-172 i dalsze). Kamienie milowe odpowiadają etapom z `PLAN.md`, a każde zadanie ma w opisie zakres, kryterium „Gotowe, gdy" i wykonawcę. Zadania z prefiksem „[Poza dev]" wykonuje użytkownik.
- Podział pracy: sesja prowadząca planuje, mierzy, przegląda wyniki i przygotowuje testy; development robią osobne sesje uruchamiane do konkretnych zadań. Sesja developerska nie wypycha zmian sama: zostawia je do przeglądu sesji prowadzącej, która sprawdza je pod kątem publicznego repozytorium.
- Gry nie widać z chmury. Wynik w grze potwierdza użytkownik (zrzuty ekranu i `game.log.txt`); nie zgłaszaj etapu jako ukończonego bez tego potwierdzenia.

## Czyste źródła

Decyzja użytkownika z 11.12.2026: **robimy wszystko samodzielnie; jeśli status prawny czegoś jest niejasny, nie korzystamy z tego.** W razie wątpliwości przerwij i zapytaj, zamiast zakładać, że wolno.

- Każdy materiał spoza projektu ma wpis w `data/zrodla.md` (pochodzenie, podstawa użycia, data sprawdzenia). Bez wpisu nic nie trafia do repozytorium.
- **Istniejący mod „F.S.C. Star 200" (Ekualizer i inni) jest całkowicie poza projektem.** Nie znaleźliśmy dla niego żadnej licencji, a autorów jest kilku. Nie pobieraj go, nie czytaj jego plików, nie bierz z jego opisów danych technicznych.
- `sample_truck_base` SCS i definicje z gry użytkownika: wyłącznie do czytania jako wzorzec formatu. Definicje moda piszemy sami; żadnych skopiowanych plików ani fragmentów.
- Zasoby gry (wnętrze, dźwięk) wolno wskazywać w definicjach, bez kopiowania plików do moda.
- Tekstury: generowane skryptami, malowane od zera albo ze zdjęć autorstwa użytkownika. Zdjęcia z internetu służą tylko do oglądania przy modelowaniu.
- Dane techniczne: z jawnych źródeł wpisanych do rejestru i z własnych pomiarów na zdjęciach; w repozytorium liczby i opis źródła, bez skanów i cudzych zdjęć. Wikipedia tylko jako trop (angielska strona o Starze 200 zawiera sprzeczności).
- Bez generatorów 3D ze zdjęć i bez modeli, tekstur czy dźwięków z internetu bez jednoznacznej licencji.
- Publikacja moda jest poza zakresem do czasu wyjaśnienia znaku „Star", zasad SCS i Steam Workshop (patrz `PLAN.md`, punkt 3).

## Środowisko

- Chmura: Linux x86_64, 2 rdzenie, bez karty graficznej. Stan instalacji znika z sesją — zawsze zaczynaj od `bash tools/setup_cloud.sh` (około minuty), potem `bash tools/smoke/run_smoke.sh`.
- Gra: Euro Truck Simulator 2 uruchamiany na **osobnym komputerze z Windows 11**, nie na Macu. Numer wersji gry nieustalony: przyjmij aktualną (w grudniu 2026 katalogi modów mają dział 1.61) i potwierdź z pierwszych linii `game.log.txt` przy pierwszym teście.
- Pętla testów: paczkę `.scs` wysyłasz użytkownikowi jako plik w rozmowie (nie do repozytorium); użytkownik pobiera ją na komputerze z grą, kopiuje do `Dokumenty\Euro Truck Simulator 2\mod`, włącza w Menedżerze modów i odsyła zrzuty ekranu oraz `Dokumenty\Euro Truck Simulator 2\game.log.txt`. Jedna runda to praca ręczna po jego stronie, więc w jednej paczce zbieraj możliwie dużo zmian i mów dokładnie, co ma sprawdzić.
- Repozytorium: `gregfly00/eutrack-star200` na GitHubie, **publiczne** z decyzji użytkownika. Nie umieszczaj w nim danych osobowych, ścieżek z komputera użytkownika, cudzych zdjęć, skanów ani paczek `.scs`.
- Komputery użytkownika: MacBook z Apple Silicon (tu bywa podłączony do sesji folder projektu `EUTrack`) oraz komputer z Windows 11 z grą. Windows jest też planem awaryjnym dla konwersji, gdyby Wine w chmurze przestał wystarczać.
- Przypięte wersje (zmiana tylko świadomie, z ponownym testem toru):
  - Blender **5.1.2** jako moduł `bpy` — nieoficjalny dodatek SCS nie działa na 5.2,
  - SCS Blender Tools, wydanie nieoficjalne **v2.4.1.9** (`github.com/Michaleczeq/BlenderTools`),
  - SCS Conversion Tools **2.21** (opisane jako ETS2 1.58+), binaria 64-bitowe,
  - Wine **9.0** z repozytorium Ubuntu 24.04 (`wine64`).
  - ruamel.yaml **0.19.1** (czytnik YAML danych modelu; czysty Python, licencja MIT; `setup_cloud.sh` instaluje go do środowiska Blendera).

## Tor budowania

```
skrypty bpy ──► PIM/PIT/PIA + TGA/TOBJ + .sii ──► resconvert.exe (Wine) ──► @cache ──► zip = .scs
```

- Katalog moda musi leżeć obok `ct/base` w katalogu narzędzi konwersji; konwersja: `resconvert.exe -update -root <nazwa_katalogu>` uruchamiane z `ct/bin/win_x64/tools`.
- Wynik: `ct/rsrc/<nazwa>/@cache`. Paczka moda to archiwum ZIP zawartości `@cache` (plus manifest), z rozszerzeniem `.scs`.
- Log konwersji przy bezpośrednim uruchomieniu `resconvert.exe`: `ct/bin/win_x64/tools/mass_convert.log`.
- **Jedno polecenie:** `bash tools/build.sh [akcesorium|ciezarowka]` — eksport (`src/etap0/`), pliki z `mod/<paczka>/`, ikona, konwersja, pakowanie (`tools/pakuj.py`), kontrola definicji (`tools/sprawdz_sii.py`). Paczki i logi w `build/`. Kończy się błędem przy ostrzeżeniu dodatku SCS, błędzie konwertera, braku oczekiwanego pliku albo błędzie w `.sii`. Paczka jest bajtowo powtarzalna (sprawdzone: drugi przebieg i przebieg od pustego katalogu dają ten sam SHA-256).
- **Paczka testowa Stara 200 (`star200_test`):** `bash tools/build.sh star200_test` → `build/eutrack_test3_star200.scs`. Układ według `docs/wzorzec_dzialajacego_moda.md` (ważniejszy niż `docs/definicje.md`): osobne modele podwozia (`podwozie.pmd`, `model`) i kabiny (`kabina.pmd`, `detail_model`), każdy z kolizją; wnętrze z modelem statycznym i animowanym (`src/star/wnetrze.py`: kości `steering_w` i `predkosc`, animacja prędkościomierza); własna kamera wnętrza (`def/camera/`), `sounds[]` z zasobami gry, `lamp_setup`, dealer w katalogu własnej marki `truck_dealer/eutrack/`, `truck_desktop/`, `truck_company/`, `locale/`. Eksport: `src/star/eksport_paczka.py`, definicje: `mod/star200_test/`. Paczka akcesorium nazywa się teraz `eutrack_test1b_akcesorium.scs`.
- **Kontener ZIP** (`tools/pakuj.py`, wszystkie paczki): deflate, system 0, atrybuty 0, data 2026-01-01, bez katalogów i pól dodatkowych, manifest, opis i ikona na początku (jak działający mod).
- **Kontrola paczki** (`tools/sprawdz_sii.py`, krok 5 build.sh): kontener ZIP, `@include` i osierocone `.sui`, każda ścieżka w cudzysłowie (`data_path`, `model`, `collision`, `*_anim`, `sounds[]` …), `fallback[]`, kamery, tekstury w `.mat`, nazwy jednostek wobec katalogu ciężarówki, `data.sii` w konfiguracjach dealera/przeglądarki/firmowych, klucz `truck_browser_brand_<plik>` w każdym module `locale/`. Z `--scisle` (cel `star200_test`) odwołanie do zasobu gry spoza `tools/zasoby_gry.txt` jest błędem.
- **Powtarzalność od pustego katalogu:** `STAR_MONTAZ_PRZYROSTEK=_swiezyN bash tools/build.sh …` buduje w nowych katalogach montowania.
- **Model Stara 200 (etap 2):** `bash tools/build.sh star200` — eksport i konwersja samej geometrii (`src/star/eksport.py`, katalog `vehicle/truck/eutrack_s200/`), bez paczki moda, bo definicji pojazdu jeszcze nie ma (GRE-188). Zamiast `.scs` powstaje archiwum kontrolne `build/star200_kontrola.zip` (pakuj.py `--bez-manifestu`), które sprawdza komplet plików; jego SHA-256 jest powtarzalny. `bash tools/build.sh proba_animacji` buduje obiekt próbny z animacją (pułapka 19).
- **Podgląd i pomiar modelu:** `bash tools/podglad.sh [--dane <katalog>] [--wyjscie <katalog>] [--szybko]` — rendery z ośmiu stron (w tym zbliżenie kabiny z przodu z lewej, tył z lewej `tyl_lewy.png` i podwozie nisko z lewej `podwozie_lewy.png`), `pomiar.md` (wymiary zmierzone na geometrii wobec danych) i `parametry.txt` (skąd wzięto każdą wartość) w `build/podglad/`. Około 8 s. Z `--wnetrze`: wnętrze kabiny (widok kierowcy, tablica, przez szybę, przekrój) w `build/podglad_wnetrza/`.
- **Porównanie ze zdjęciem (GRE-192/193):** `bash tools/porownanie/porownaj.sh [--wyjscie build/porownanie/rundaN] [--szybko] zdjecie_6=<plik.jpg> [zdjecie_3=<plik.jpg>]` — kamera dopasowana do zdjęcia (najmniejsze kwadraty na parach punkt modelu - piksel zapisanych w `porownaj.py`), render i arkusze `porownanie_<zdjęcie>.png` (zdjęcie | render | nałożenie z krzyżykami) oraz `kabina_<zdjęcie>.png` (zbliżenie kabiny) i `podwozie_<zdjęcie>.png` (podwozie i skrzynia za kabiną). `zdjecie_5=<plik>` (pomarańczowy Star z boku, kabina 642) dopasowuje kamerę do punktów niezależnych od kabiny (koła, naroża skrzyni, zbiornik) i służy do porównania podwozia i skrzyni z boku. Zdjęcia spoza repozytorium podaje się w wywołaniu; ok. 10 s.
- **Wnętrze kabiny (GRE-201..204):** geometria `src/star/wnetrze.py` (pulpit, tablica z pięcioma wskaźnikami, lampkami, przełącznikami i stacyjką, kolumna, pedały, dźwignie, fotel, osłona silnika, siedzisko pasażera, boczki drzwi, okleina, podsufitka, osłony przeciwsłoneczne), tekstury rysowane skryptem `src/star/wnetrze_tarcze.py` (tarcze wskaźników z własną czcionką kreskową - bez plików czcionek; drewno, pikowanie, skaj, wykładzina). Materiały ze wzorem: `materialy.WZORY`, zapis TGA: `scs_pomoc.tekstura_obraz`. Lampki zapalone: materiał `dif.lum` (luminancja `materialy.LUMINANCJA`). Części ruchome to obiekty `wnetrze.Kosc` (kość, oś, animacja); eksport robi po jednej akcji i jednym `.pia` na kość, definicje w `interior/animations.sui`. Parametry: `parametry_robocze.yaml`, sekcja `wnetrze_kabiny`.
- **Porównanie wnętrza ze zdjęciami:** `bash tools/porownanie/porownaj_wnetrze.sh [--wyjscie build/porownanie_wnetrza/rundaN] [--szybko] [zdjecie_w1=<plik>] [zdjecie_w2=<plik>]` - arkusze zdjęcie | render | nałożenie (w2: kamera dopasowana do okien kabiny przy stałej ogniskowej, lewe drzwi ukryte; w1: kamera ręczna) i zawsze `kierowca_gra.png` (widok z oka z `camera_fov` jako kątem pionowym i `mouse_up_down_default` z definicji kamery). `bash tools/podglad.sh --wnetrze` daje też `tablica_anim.png` (części ruchome w połowie zakresu: kontrola kierunku wskazówek).
- **Kabina 678:** powłoka, szyby i drzwi w `src/star/kabina.py` (szyba czołowa gięta na ścięcia naroży, opisana w „rozwinięciu” przodu), detale w `src/star/kabina_detale.py` (znacznik `star_detal`: wnętrze ich nie kopiuje, lokator i kolizja kabiny ich nie liczą). Napis i znak na osłonie przodu wyłączają parametry `pokaz_napis` / `pokaz_znak` w `parametry_robocze.yaml`.
- **Podwozie, skrzynia, koła (GRE-194..196):** `src/star/rama.py` (rama, osie z resorami piórowymi, bębny, układ kierowniczy, silnik ze skrzynią biegów, wał), `src/star/zderzak.py` (zderzak z reflektorami, tablicą, otworem i hakami), `src/star/osprzet.py` (zbiornik paliwa z opaskami, filtr za kabiną, akumulatory, zbiornik powietrza, wydech, koło zapasowe, błotniki tylne z chlapaczami, belka tylna z lampami i tablicą), `src/star/skrzynia.py` (burty z polami, słupkami, żebrami, zawiasami i zamkami, podłoga z desek, poprzeczki), `src/star/kola.py` (opona z bieżnikiem, tarcza z otworami, piasta z nakrętkami), błotniki przednie w `kabina_detale.py`, wnęka za kołem przednim w `kabina.py`. Kolor skrzyni i błotników tylnych: parametr `kolor_skrzyni_srgb` (`materialy.ustaw_kolory`). Nasze koła są domyślne u dealera, w przeglądarce i w konfiguracji firmowej (bez nakrętek z gry); `fallback[]` wskazuje koła z gry jako zastępcze; wzorzec definicji kół: `docs/wzorzec_dzialajacego_moda.md`, punkt 9.
- **Dane modelu:** każdy wymiar czyta `src/star/parametry.py`, najpierw ze `spec.yaml` (po nazwie klucza albo końcówce ścieżki, w dowolnej sekcji), potem z `data/parametry_robocze.yaml` (wartości tymczasowe, status `szacunek`); pełna ścieżka z kropkami sięga też do zwykłych liczb bez pola `wartosc` (np. `przod_kabiny_678.elementy.napis.szerokosc`). Pomiar dopisany do `spec.yaml` pod tą samą nazwą zastępuje wartość roboczą bez zmian w kodzie. Kopię danych do prób wskazuje `--dane` albo `STAR_DANE`.
- Opis definicji ciężarówki dla aktualnej gry i różnic względem przykładu SCS: `docs/definicje.md`.

## Pułapki ustalone w testach (11.12.2026)

1. **Dodatek musi leżeć w `scripts/addons` Blendera.** Dopisanie go do `sys.path` kończy się błędem rejestracji („installation directory couldn't be detected"). `setup_cloud.sh` kopiuje go we właściwe miejsce.
2. **`import bpy` przed `import addon_utils`.**
3. **Operatory eksportu wymagają okna.** `scene.scs_tools_export_by_scope` zwraca `PASS_THROUGH`, a `exp.batch_export` wywraca się na operatorze raportu. Eksportuj przez `io_scs_tools.exp.pix.export(katalog, "", root, obiekty)`; listę obiektów daje `utils.object.sort_out_game_objects_for_export`.
4. **Komunikaty postępu odświeżają okno** (`wm.redraw_timer`) i bez interfejsu rzucają wyjątek. Przed eksportem: `printout.immediate_messenger.can_report = lambda timeout: False`.
5. **Wine przerywa pracę („free(): invalid pointer"), gdy dziedziczy zmienne `MALLOC_*`** z powłoki tej przestrzeni roboczej. Uruchamiaj wyłącznie przez `wine_run.sh` (czyste środowisko).
6. **Konwerter nie przyjmuje PNG.** Tekstury źródłowe w TGA, obok plik `.tobj`.
7. **Podgląd tylko przez Cycles na CPU.** 960×540 przy 24 próbkach to 7–12 s; rendery testowe trzymaj małe.
8. Zabezpieczenia sesji blokują `rm` na ścieżkach ze zmiennych powłoki. Skrypty mają nadpisywać pliki albo pisać do nowych katalogów, nie kasować.

9. **Biblioteka presetów shaderów nie wczytuje się bez interfejsu** (`shader_presets.get_section("dif")` → `KeyError`). Najpierw `internals.containers.config.update_shader_presets_path(utils.path.get_shader_presets_filepath())`.
10. **Tekstura w materiale SCS potrzebuje wskazania warstwy UV** (`mat.scs_props.shader_texture_base_uv[i].value = <nazwa warstwy UV>`), inaczej eksport ostrzega „missing UV mapping value". Warstwy `Col`/`Col_alpha` dodaje operator `mesh.scs_tools_add_vertex_colors_to_active` (działa bez okna). Obie rzeczy robi `src/etap0/scs_pomoc.py: material()`.
11. **Lokator kolizji typu Box jest domyślnie „niewyśrodkowany"**: eksport przesuwa bryłę o połowę wymiaru Y. Ustawiaj `locator_collider_centered = True`, wtedy położenie lokatora to środek bryły.
12. **Materiały z PIT konwerter zapisuje jako `/automat/<xx>/<skrót>.mat`**, nie obok modelu. Trzeba je spakować; `tools/pakuj.py` czyta ich ścieżki z plików `.pmd` (są tam jawnym tekstem).
13. **Konwerter kopiuje `.sii` bez sprawdzania** („textcopy"): błędu składni nie zgłosi. Jedyna kontrola przed grą to `tools/sprawdz_sii.py`.
14. **`ct/<katalog_moda>` i `@cache` nie są czyszczone** (pułapka 8 + konwersja przyrostowa `-update`). Plik usunięty z `mod/` zostaje w `ct/<katalog_moda>` i dalej jest konwertowany; uszkodzony pozostały plik wywraca budowanie. Do paczki trafia tylko to, co wynika z listy źródeł bieżącego przebiegu. Pozostałość usuwa się `rm` z dosłowną ścieżką albo budując do nowego katalogu.
15. **Nazwy jednostek: każdy człon (między kropkami) najwyżej 12 znaków**, także w `mod_package` w manifeście.
16. **Ikona moda musi być JPG dokładnie 276×162 px**; konwerter kopiuje `.jpg` i `.txt` z korzenia moda bez zmian.

Ustalone przy etapie 2 (11.12.2026, GRE-187 i GRE-189):

17. **Tekstury z zasobów gry w presetach shaderów.** Presety `truckpaint` i `glass` wskazują teksturę odbić `/material/environment/vehicle_reflection` (zasób gry). Dodatek szuka jej w katalogu moda, zgłasza `ERROR … doesn't exists inside current Project Base Path` i zostawia puste pole. Rozwiązanie bez kopiowania pliku: `shader_texture_<typ>_use_imported = True` i `shader_texture_<typ>_imported_tobj = "/material/environment/vehicle_reflection"` (**bez rozszerzenia** — konwerter sam dopisuje `.tobj`; z rozszerzeniem powstaje `….tobj.tobj`). Konwerter nie sprawdza, czy zasób istnieje; `pakuj.py --zasoby-gry /material/environment/` dopuszcza takie odwołanie i wypisuje je. Kolory atrybutów (`specular`, `tint`, `diffuse`) podaje się jak w interfejsie (sRGB); w `.mat` trafiają przeliczone na liniowe (0,5 → 0,214). Zestaw: `src/star/materialy.py` (lakier `truckpaint`, guma `dif`, metal `dif.spec`, szyba `glass`).
18. **Procedura dodatku `object_data_check` (`bpy.app.handlers.depsgraph_update_pre`) śledzi kopiowanie i usuwanie obiektów w interfejsie.** Gdy skrypt usuwa obiekty (bryły pomocnicze do odejmowania) albo zmienia nazwę korzenia SCS, rzuca wyjątki `KeyError` (`.scs_connection_storage`, stara nazwa korzenia). Pliki wynikowe są takie same, ale log jest zaśmiecony. `src/star/scs_start.py` wyłącza tę procedurę po starcie dodatku. Wiersz `ERROR Invalid operator call 'WM_OT_scs_tools_show_3dview_report'` z logu Blendera pojawia się też w etapie 0 i nie jest błędem dodatku (build.sh sprawdza tylko wiersze zaczynające się od `ERROR`/`WARNING`).
19. **Animacja (PIS + PIA) eksportuje się bez interfejsu** przez ten sam `pix.export` (sprawdzone 11.12.2026, `src/star/proba_animacji.py`): korzeń SCS z `scs_root_animated = "anim"`, szkielet (Armature) jako dziecko korzenia, siatki przypięte grupami wierzchołków o nazwach kości i modyfikatorem Armature, wpis w `root.scs_object_animation_inventory` (`name`, `action`, `anim_start`, `anim_end`, `length`). Konwerter robi `pia2pma` (wynik `.pma`); `.pis` nie daje osobnego pliku. Warunki: **każdy wierzchołek** modelu animowanego musi mieć wagę jakiejś kości (inaczej `ERROR … not skinned`) — części nieruchome przypina się do kości nieruchomej; **obroty jako kąty Eulera** z interpolacją liniową: kwaterniony dodatek zapisuje bez normalizacji (między kluczami macierze ze skalą). Niesprawdzone: czy gra odtwarza tę animację (wymaga definicji, np. wskaźnika we wnętrzu).

Ustalone przy paczce testowej 1b (11.12.2026):

20. **`zipfile.writestr` zamienia zerowe atrybuty zewnętrzne na `0o600 << 16`.** Atrybuty są tylko w katalogu centralnym, zapisywanym przy zamknięciu archiwum, więc `pakuj.py` zeruje `external_attr` w opisie wpisu po zapisie.
21. **Nazwy obiektów Blendera są wspólne dla całej sceny.** Korzeń SCS nazwany jak istniejący obiekt (np. korzeń `cabin` przy lokatorze `cabin` podwozia) dostaje nazwę `cabin.001`, a eksport pisze `cabin.001.pim`. Dlatego modele paczki 1b nazywają się `podwozie` i `kabina`.
22. **Kierownica we wnętrzu:** `wheel_anim` jest przestarzałe od 1.42 (wiki); kość kierownicy w modelu animowanym nazywa się `steering_w`. Czy gra obraca ją sama w naszym modelu, niesprawdzone.

Wzorzec działającego eksportu: `tools/smoke/export_box.py`; z materiałem, częściami, wariantami, lokatorami i kolizją: `src/etap0/`; parametryczny model z czterema rodzajami materiałów: `src/star/`; animacja: `src/star/proba_animacji.py`.

Ustalone przy kabinie 678 (12.12.2026, GRE-193):

23. **`truckpaint` mnoży kolor tekstury bazowej przez kolor lakieru z definicji (`base_color`), a alfa tekstury bazowej to maska odblasku i odbić** (tak shader buduje dodatek SCS; wzorzec SCS: lakierowane części tekstury prawie białe z alfą ok. 0,8, `env_factor` 0,3). **Kolory w definicjach `.sii` są liniowe** (wzorzec: `base_color: (0.0664, …)`), tekstury DDS są sRGB (konwerter robi `BC1/BC3_UNORM_SRGB`). Test 1c: ciemnozielona tekstura × ten sam kolor jako lakier liniowy + pełna alfa dały w grze szary fiolet z odbiciem nieba. Teraz zieleń jest w teksturze `lakier_kabiny` (alfa 0,3, TGA 32-bitowa: `scs_pomoc.tekstura(..., alfa=)`), lakier w definicjach biały. Preset dodatku nie ma atrybutu `env_factor`, więc siłę odbić ogranicza tylko alfa.

Ustalone przy podwoziu i skrzyni (12.12.2026, GRE-194/195):

24. **Nazwy materiałów w `materialy.MATERIALY` są wspólne dla kabiny, podwozia i wnętrza.** Powtórzony klucz w słowniku Python po cichu zastępuje wcześniejszy (tablica rejestracyjna nazwana `tablica` dostała czarny kolor tablicy przyrządów). Nowy materiał: sprawdź `grep '"<nazwa>"' src/star/materialy.py`; tablica rejestracyjna to `tablica_rej`.

Ustalone przy wnętrzu (12.12.2026, GRE-201..204):

25. **Kilka animacji na jednym szkielecie eksportuje się bez interfejsu**: każda akcja przypisana kolejno do `animation_data.action`, klucze tylko jednej kości; dodatek czyta kanały każdej akcji przez bieżący `action_slot` szkieletu i to działa (sprawdzone: każdy `.pia` ma jeden kanał swojej kości). Wpis w `scs_object_animation_inventory` na akcję.
26. **Dopasowanie kamery do zdjęcia wnętrza z wolną ogniskową ucieka w daleką kamerę z teleobiektywem** (okna prawdziwej kabiny mają inne proporcje niż model). `porownaj_wnetrze.py` trzyma ogniskową stałą (zdjęcie w1: EXIF 42 mm odpowiednika).
27. **Lampka kontrolna = ruch kości, nie zmiana materiału** (przykład SCS: `button_*` wskazuje `.pma` z dwiema klatkami przesuwu). U nas świecąca nakładka leży w spoczynku schowana w kloszu; gdy gra nie odtworzy animacji, lampki są zgaszone, a nie stale zapalone.

## Czego jeszcze nie wiemy

- Czy gra odtwarza animacje wnętrza z paczki (wskazówki, `blinker_anim`, `parking_stick_anim`, lampki `button_*`/`indicator_*`) i czy obraca kierownicę na kości `steering_w` (oś kości: oś kierownicy, ku kierowcy) - nazwy z wiki SCS, mechanizm lampek z przykładu SCS. Czy `camera_fov` to kąt pionowy (tak przyjmuje `kierowca_gra.png`).
- Jak świeci materiał `eut2.dif.lum` z luminancją (60, 15) w dzień i w nocy.

- Czy gra wczytuje wynik toru (pierwszy krok etapu 0).
- Czy gra wyświetla ciężarówkę z paczki 1b (przeglądarka ciężarówek, marka EUTrack) i czy model wnętrza stoi w punkcie lokatora `interior` kabiny. Stara ciężarówka-pudełko nie pojawiła się nigdzie; jej reflektory miały końcówkę `.head_lights` (sprawdz_sii wypisuje to jako uwagę).
- Czy gra przyjmuje to, co już przechodzi przez konwerter: materiał `eut2.dif` z naszą teksturą, części i warianty, lokatory, kolizja `.pmc` (eksport bez interfejsu działa od 11.12.2026; patrz `src/etap0/`).
- Jak w grze wygląda lakier kabiny po poprawce z pułapki 23 (kolor, siła odbić) i czy gra nakłada lakier z `paint_job` na model podwozia (skrzynia była w teście 1c czerwona jak tekstura).
- Czy gra przyjmuje materiały `truckpaint`, `dif.spec` i `glass` z odwołaniem do tekstury odbić gry (pułapka 17) i animację `.pma` z eksportu bez interfejsu (pułapka 19); konwerter przyjmuje oba.
- Szczegóły definicji ciężarówki w aktualnej grze: różnice względem przykładu ustalone z dokumentacji są w `docs/definicje.md` (punkt 2), pytania otwarte w punkcie 3; rozstrzygną je definicje wyciągnięte z gry (punkt 4).
- Czy gra przyjmuje nasze koła jako domyślne (definicje opony/tarczy/piasty bez `suitable_for[]`, bez nakrętek z gry) i czy promień koła 480 mm z modelu daje właściwą wysokość pojazdu na jezdni.
- Dokładny numer wersji gry użytkownika.

## Źródła

- Dokumentacja modowania SCS: `modding.scssoft.com/wiki`
- Narzędzia konwersji: `modding.scssoft.com/wiki/Documentation/Tools/Conversion_Tools`
- Przykład kompletnej ciężarówki: `BlenderTools/data/sample_truck_base` (definicje, modele, wnętrze, wersja z kierownicą po prawej)
