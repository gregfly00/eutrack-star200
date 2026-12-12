# Struktura działającego moda ciężarówki (wzorzec formatu)

Stan na 11.12.2026. Źródło: mod ciężarówki dostarczony przez użytkownika jako przykład paczki, którą jego gra wczytuje (wpis `WZORZEC_MOD` w `data/zrodla.md`). Pliki w paczce mają daty z grudnia 2026, więc odpowiada aktualnej grze.

**Zasada korzystania:** z moda odczytujemy wyłącznie fakty o formacie gry: układ katalogów, klasy jednostek, nazwy atrybutów i ścieżki zasobów gry, na które wskazuje. Nie kopiujemy plików, fragmentów definicji, wartości liczbowych, modeli, tekstur ani dźwięków. Mod nie trafia do repozytorium. Definicje piszemy sami, z własnymi wartościami.

Ten plik uzupełnia `docs/definicje.md`. Tam, gdzie się różnią, obowiązuje ten plik, bo opisuje paczkę działającą dziś, a nie przykład SCS z dawnych wersji.

## 1. Paczka

- Archiwum ZIP: kompresja deflate, bez wpisów katalogów, bez pól dodatkowych, system utworzenia 0 (DOS), atrybuty zewnętrzne 0, zwykłe daty plików. Nasze paczki z etapu 0 miały system 3 (Unix), atrybuty `0x1a40000` i datę 1980-01-01. Nie wiemy, czy to grze przeszkadza; ujednolicamy na wszelki wypadek.
- W korzeniu: `manifest.sii`, opis `.txt`, ikona `.jpg`. Manifest jak u nas (`mod_package` z nazwą anonimową, `category[]`, `icon`, `description_file`), bez `compatible_versions`.
- Zawartość leży w katalogu `base/`, a dodatki zależne od DLC w katalogach `dlc_<nazwa>/`. Według wiki SCS (Mod manager) ten układ działa od 1.48; układ płaski, bez `base/`, też jest poprawny.

## 2. Katalogi definicji

```
def/camera/camera_storage.<id_moda>.sii        własna kamera wnętrza (dołącza plik z units/)
def/camera/units/<plik>.sui
def/vehicle/truck/<marka>.<model>/data.sii
def/vehicle/truck/<marka>.<model>/{chassis,cabin,interior,engine,transmission,head_light,paint_job,accessory,badge}/
def/vehicle/truck/<marka>.<model>/lamp_setup.sii
def/vehicle/truck_dealer/<marka>/<plik>.sii     katalog WŁASNEJ marki, nie marki z gry
def/vehicle/truck_desktop/<plik>.sii
def/vehicle/truck_company/<plik>.sii            ciężarówki dla zatrudnionych kierowców (opcjonalne)
locale/<język>/local_module.<id_moda>.sii       tłumaczenia kluczy @@...@@ (opcjonalne)
```

Nazwa ciężarówki ma dwa człony: `vehicle.<marka>.<model>`, katalog `<marka>.<model>`. Katalog dealera nazywa się tak jak marka. W etapie 0 wpisaliśmy ciężarówkę do katalogów siedmiu marek z gry; wzorzec tego nie robi.

## 3. Różnice wobec naszych definicji z etapu 0

| Miejsce | Wzorzec | Etap 0 (według przykładu SCS) | Wniosek |
|---|---|---|---|
| Kabina | `detail_model` i własny `collision`; osobny plik modelu kabiny | `model`, wspólny plik z podwoziem | zmienić na `detail_model`, rozdzielić modele |
| Podwozie | własny plik modelu i kolizji; `lamp_setup`; cień (`extended_shadow_*`, `ui_shadow`); `defaults[]`; dźwięki | wspólny plik, bez lamp i dźwięków | osobny model; dodać `lamp_setup` i dźwięki |
| Wnętrze | `model`, `collision`, `animated_model`, `look`, `variant`, animacje, dźwięki, szyby (`glass_panes[]`), fotel, `suitable_for[]` | sama nazwa i cena, bez modelu | wnętrze musi mieć model |
| Dźwięk | `sounds[]: "nazwa|ścieżka.soundref"` w podwoziu, kabinie, silniku, skrzyni i wnętrzu | brak | dodać, wskazując zasoby gry |
| Reflektory | jednostka `<nazwa>.<marka>.<model>.head_light` | końcówka `.head_lights` | poprawić końcówkę |
| Koła | definicje kół z gry (`/def/vehicle/f_tire/1.sii` itd.) | własne definicje i modele kół | w paczce testowej użyć kół z gry |
| Kamera wnętrza | własna jednostka `vehicle_interior_camera` | nazwa kamery z gry, niesprawdzona | zdefiniować własną |
| Dealer | katalog własnej marki | katalogi marek z gry | dodać katalog własnej marki |
| Silnik | krzywa momentu (`torque_curve[]`), zakresy obrotów (`rpm_range_*`), hamulec silnikowy | tylko moment i obroty graniczne | uzupełnić |

Zgodne z naszymi: format plików binarnych (PMG `0x15`, PMD 4, PMC 6, PMA 5, TOBJ), format materiałów (`effect : "eut2.….rfx"`), katalog `automat/`, postać definicji akcesorium (`accessory_addon_data : <nazwa>.<marka>.<model>.f_grill`, `exterior_model`), układ pliku dealera (`vehicle` z listą `accessories[]`, jednostki `vehicle_accessory`, `vehicle_paint_job_accessory`, `vehicle_wheel_accessory` z `offset`).

## 4. Atrybuty według klas

- **`accessory_truck_data`**: `info[]`, kamery (`behind_camera`, `interior_camera`, `interior_camera_oculus`, `bumper_camera`, `window_camera`, `cabin_camera`, `wheel_camera`, `top_camera`, `tv_camera`, `wander_camera`, `debug_camera`), `fallback[]` (postać `"typ|plik.sii"`, dla akcesoriów `"accessory|<slot>/<plik>.sii"`), `require[]`.
- **`accessory_cabin_data`**: `name`, `price`, `unlock`, `detail_model`, `collision`, `variant`, `look`, `icon`, opcjonalnie wycieraczki (`wiper_model`, `wiper_anim`), szyby (`windows_model`, `left_window_anim`, `right_window_anim`), `defaults[]`, `sounds[]`.
- **`accessory_chassis_data`**: `name`, `price`, `unlock`, `info[]`, `model`, `collision`, `residual_travel[]`, `icon`, `tank_size`, `variant`, `look`, `powered_axle[]`, `kerb_weight[]`, `lamp_setup`, `defaults[]`, `sounds[]`, cień.
- **`accessory_interior_data`**: `name`, `price`, `unlock`, `icon`, `model`, `collision`, `animated_model`, `look`, `variant`, animacje (`wiper_anim`, `speedometer_anim` z `_min`/`_max`, `tachometer_anim`, `blinker_anim` i inne), `sounds[]`, `dashboard_path`, `glass_panes[]`, `ext_model`, granice fotela (`seat_left_limit`, `seat_right_limit`, `seat_up_limit`, `seat_down_limit`, `seat_front_limit`, `seat_back_limit`), `suitable_for[]`.
- **`glass_pane_data`**: `locator`, `depth_texture`, `mask_texture`, `size`, `edge_angle`, `wipers[]` (jednostki `wiper_data`: `center_bone`, `length`).
- **`accessory_engine_data`**: `name`, `price`, `unlock`, `info[]`, `icon`, `torque`, `volume`, `torque_curve[]`, `rpm_idle`, `rpm_limit`, `rpm_limit_neutral`, `rpm_range_low_gear`, `rpm_range_high_gear`, `rpm_range_power`, `rpm_range_engine_brake`, `engine_brake`, `engine_brake_downshift`, `engine_brake_positions`, `consumption_coef`, `adblue_consumption`, `no_adblue_power_limit`, `sounds[]`.
- **`accessory_transmission_data`**: `name`, `price`, `unlock`, `icon`, `transmission_names` (jednostka `transmission_names`), `shift_time`, `differential_ratio`, `ratios_reverse[]`, `ratios_forward[]`, `sounds[]`.
- **`accessory_head_lights_data`**: `name`, `price`, `unlock`, `part_type`, `reflectors_offset`, `reflectors_distance`, dla każdej wiązki (`low_beam`, `hi_beam`, `front_beam`, `roof_beam`, `front_roof_beam`) zestaw `_left_rot`, `_right_rot`, `_color`, `_color_specular`, `_color_ambient`, `_bias`, `_range`, `_angle`, `_aspect` oraz `_refracted_*`.
- **`accessory_paint_job_data`**: `name`, `price`, `unlock`, `base_color`, `airbrush`, `flipflake`, `flake_*`, `flip_color`, `*_locked`.
- **`vehicle_lamp_setup`** z `vehicle_lamp_wire_composite`: kolory (`color_front_positional`, `color_rear_positional`, `color_side_positional`, `color_low_beam`, `color_high_beam`, `color_front_turn_signal`, `color_rear_turn_signal`, `color_brake`, `color_reverse`, `color_daytime_running`), `wire_composites[]`, kanały `channel_r_wire` … `channel_a_wire`.
- **`vehicle_interior_camera`**: `mouse_right_limit`, `mouse_left_limit`, `mouse_up_limit`, `mouse_down_limit`, `camera_fov`, `near_plane`, `far_plane`, `mouse_sensitivity`, `head_offset`, `mouse_up_down_default`, opcjonalnie `shake_anim*` i `azimuth_overrides[]` (jednostki `camera_azimuth_range`).
- **`localization_db`**: pary `key[]` / `val[]`. Nazwa w przeglądarce ciężarówek: klucz `truck_browser_brand_<nazwa pliku z truck_desktop>`.

## 5. Zasoby gry, na które wskazuje wzorzec

Istnieją w grze, skoro działający mod się do nich odwołuje. Wolno je wskazywać, bez kopiowania.

- Koła: `/def/vehicle/f_tire/1.sii`, `/def/vehicle/f_disc/front_disc_01_matt_gray.sii`, `/def/vehicle/f_hub/front_hub_01.sii`, `/def/vehicle/f_nuts/front_nuts_01_steel.sii`, `/def/vehicle/r_tire/1.sii`, `/def/vehicle/r_disc/rear_disc_01_matt_gray.sii`, `/def/vehicle/r_hub/rear_hub_01.sii`, `/def/vehicle/r_nuts/rear_nuts_01_steel.sii`.
- Kamery: `camera.behind.basic`, `camera.bumper.basic`, `camera.window.basic`, `camera.cabin.basic`, `camera.wheel.basic`, `camera.top.basic`, `camera.tv.basic`, `camera.wander`, `camera.debug`.
- Dźwięki `/sound/truck/default/`: `noise_aero`, `noise_rain`, `interior_noise`, `interior_weigh_green`, `interior_weigh_red`, `interior_window_click`, `interior_window_move`, `effects_air_cutoff`, `effects_air_gear`, `effects_gear_grind`, `effects_gear_wrong`, `effects_hook_attach`, `effects_hook_detach`, `effects_trailer_cables` (wszystkie z rozszerzeniem `.soundref`).
- Klakson: `/def/vehicle/truck/daf.xf_euro6/cabin/sound_horn.soundref`.
- Ikona skrzyni biegów: `transmission_generic`.

Nazwy dźwięków w `sounds[]`: podwozie `air_brake`, `air_cutoff`, `reverse`, `lift_axle`, `hook_attach`, `hook_detach`, `trailer_cables`; kabina `horn`, `aero_noise`, `rain_noise`; silnik `engine`, `exhaust`, `start_bad`, `turbo`, `remote`; skrzynia `retarder`, `air_gear`, `gear_grind`, `gear_wrong`; wnętrze `noise`, `blinker_on`, `blinker_off`, `air_warning`, `stick_*`, `weigh_green`, `weigh_red`, `window_click`, `window_move`, `wipers_up`, `wipers_down`. Wartość `""` albo `"-"` oznacza brak dźwięku. Plik `.soundref` to jeden wiersz `source="<plik.bank>#<zdarzenie>"`.

## 6. Czego wzorzec nie rozstrzyga

- Które z różnic w punkcie 3 naprawdę blokowały wczytanie paczek etapu 0. To pokaże dopiero `game.log.txt`.
- Dźwięki silnika: wzorzec ma własne banki dźwięków. Ścieżek dźwięków silnika z gry nie znamy (będą w definicjach z gry, GRE-214).
- Nazwy lokatorów i części w plikach modeli (zapisane binarnie, nie czytaliśmy ich).
- Które atrybuty wnętrza są obowiązkowe, a które opcjonalne.

## 7. Fakty o formacie dopisane przy paczce testowej 1b

Odczytane 11.12.2026 z definicji tekstowych wzorca (same nazwy, typy i układ; bez wartości) na potrzeby `mod/star200_test/`. Punkty oznaczone „(przykład SCS)” pochodzą z `sample_truck_base` dodatku SCS, a „(wiki)” z dokumentacji SCS.

- **Kamera wnętrza**: `def/camera/camera_storage.<id>.sii` zawiera w ramie `SiiNunit` wyłącznie `@include "units/<plik>.sui"`; plik `.sui` ma samą jednostkę `vehicle_interior_camera` (bez ramy `SiiNunit`). Nazwa jednostki `camera.interior.<marka>.<model>`; wzorzec ma osobną jednostkę dla gogli VR `camera.interior.<marka>.<model>.oculus` (w osobnym pliku storage). Granice myszy w stopniach (liczby), `camera_fov` liczba, `near_plane`/`far_plane` liczby, `head_offset` trójka `(x, y, z)`.
- **Punkt oka kierowcy** (przykład SCS): model kabiny ma lokator `interior`; model wnętrza jest zbudowany wokół tego punktu (jego lokatory, np. szyby, leżą ok. 1 m przed początkiem układu), czyli początek układu wnętrza = oko kierowcy. Kamera wnętrza dodaje do niego `head_offset`.
- **lamp_setup**: plik z jedną jednostką `vehicle_lamp_setup` o nazwie anonimowej; kolory to trójki liniowe `(r, g, b)`; `wire_composites[n]` wskazują anonimowe jednostki `vehicle_lamp_wire_composite` w tym samym pliku, a ich `channel_r_wire` … `channel_a_wire` to nazwy przewodów (tokeny, np. kierunkowskazów). Podwozie wskazuje plik: `lamp_setup: "/def/vehicle/truck/<marka>.<model>/lamp_setup.sii"`.
- **Dźwięki w plikach `.sui`**: definicje podwozia, kabiny, silnika, skrzyni i wnętrza dołączają `@include "sound.sui"` (ścieżka względna wobec pliku); w `.sui` przed tablicą bywa wiersz z liczbą elementów `sounds: <n>`.
- **Skrzynia**: `transmission_names: .<nazwa>` wskazuje jednostkę `transmission_names` w tym samym pliku, z atrybutami `neutral`, `forward[]`, `reverse[]` (napisy). Przełożenia wstecznych ujemne (też przykład SCS).
- **Silnik**: `torque_curve[]` to pary `(obroty, ułamek momentu 0..1)`; `rpm_range_*` to pary `(od, do)`; `info[]` z kluczami gry `@@hp@@`, `@@kw@@`, `@@nm@@`, `@@rpm@@`, `@@dg@@` (separator tysięcy).
- **Reflektory**: `part_type: factory` (token), `reflectors_offset` trójka, `reflectors_distance` liczba, `left_rot`/`right_rot` i `*_left_rot`/`*_right_rot` trójki, `*_refracted_offset_yz` para; reszta wiązek to liczby i trójki kolorów.
- **Lokalizacja**: `locale/<język>/local_module.<id>.sii` z jednostką `localization_db` o nazwie anonimowej i parami `key[]`/`val[]`; klucze `brand_<marka>`, `series_<marka>_<model>`, `truck_browser_brand_<plik z truck_desktop bez .sii>`. `data.sii` ma dwa wpisy `info[]`: `"@@brand_…@@"` i `"@@series_…@@"`.
- **Konfiguracje dealera, przeglądarki i firmowe** (`truck_dealer/<marka>/`, `truck_desktop/`, `truck_company/`): ta sama postać (`vehicle` z `accessories[]` i jednostki anonimowe). `vehicle_paint_job_accessory` ma obok `data_path` kolory `base_color`, `mask_r_color`, `mask_g_color`, `mask_b_color`, `flake_color`, `flip_color` (trójki); `vehicle_wheel_accessory` ma `offset`, czasem `paint_color`; akcesoria w slotach to `vehicle_addon_accessory` z `slot_name`, `slot_hookup`, `data_path`. Wzorzec ma kilka plików `truck_company/`.
- **Kierownica**: wzorzec nie używa `wheel_anim` (wiki: przestarzałe od 1.42); kierownica jest akcesorium w slocie `steering_w` (`accessory_addon_data` z `interior_model` i `electric_type`), a wnętrze ma `wheel_updown_anim`/`wheel_frontback_anim` (regulacja kolumny). Wiki (Truck Interior Animations and IDs): kość kierownicy powinna nazywać się `steering_w`; `speedometer_anim` 0..1 odpowiada `speedometer_anim_min`..`_max`.
- **Reguły zastępcze `fallback[]`** w `data.sii` dla kół wskazują pliki z gry po samej nazwie (`f_tire|1.sii` → `/def/vehicle/f_tire/1.sii`); wzorzec ma też `require[]` (zależności akcesoriów).

## 8. Ustalenia z testu 1b w grze (12.12.2026)

Źródło: relacja i zdjęcie ekranu od użytkownika; bez `game.log.txt`.

- Paczka w tym układzie się wczytuje: Stara da się kupić, widok z kabiny wypada we właściwym miejscu (lokator `interior` w modelu kabiny działa), koła z gry stoją na jezdni.
- **Figura kierowcy widoczna z zewnątrz staje w lokatorze `driver` modelu kabiny.** Bez niego ląduje w początku układu modelu (pod ramą, w połowie rozstawu osi). W przykładzie SCS lokator `driver` leży ok. 1,33 m poniżej i 0,69 m przed lokatorem `interior` (wersja z kierownicą po prawej: `driver1`, `interior1`).
- Silnik bez `sounds[]` jest niemy; użytkownik zgłosił, że silnika „nie ma" i nie da się go włączyć. Wzorzec ścieżek dźwięków silnika z wiki SCS (Sound/TruckEngine): `/def/vehicle/truck/<marka.model>/engine/sound_engine.soundref`, `sound_exhaust`, `sound_start_bad`, `sound_turbo`. Paczka 1c wskazuje te pliki dla ciężarówki z gry, której katalog potwierdza działający mod; czy istnieją pod tymi nazwami, pokaże dopiero gra.
- Lakier kabiny na zdjęciu ekranu wygląda na szarofioletowy z mocnym odbiciem nieba zamiast zielonego. Do sprawdzenia na zwykłym zrzucie ekranu (materiał `truckpaint`: siła odbić, kanał alfa tekstury, kolor z definicji lakieru).

## 9. Koła: wzorzec definicji i własne koła jako domyślne (GRE-196, 12.12.2026)

Odczytane z definicji tekstowych wzorca (same nazwy klas i atrybutów, bez wartości):

- Konfiguracje dealera, przeglądarki i firmowe wzorca wskazują koła gry przez `vehicle_wheel_accessory` z `offset` i `data_path` do plików w `/def/vehicle/<slot>/` (sloty `f_tire`, `f_disc`, `f_hub`, `f_nuts`, `r_tire`, `r_disc`, `r_hub`, `r_nuts`, czasem `f_cover`).
- Własne koło-akcesorium wzorca (kołpak w slocie `f_cover`) leży we wspólnym katalogu slotu, `def/vehicle/f_cover/<plik>.sii`, nie w katalogu ciężarówki. Klasa `accessory_rim_data`, nazwa jednostki dwuczłonowa `<id>.<slot bez podkreślnika>` (np. `….fcover`), atrybuty: `name`, `price`, `unlock`, `model`, `icon` (ścieżka względna ikony). **Bez `suitable_for[]`.**
- `fallback[]` dla kół: `"<slot>|<plik.sii>"`, plik szukany w `/def/vehicle/<slot>/`.

Nasze koła (`mod/star200_test/def/vehicle/{f,r}_{tire,disc,hub}/eutrack_s200.sii`) mają ten sam układ: wspólny katalog slotu, nazwa `eut_s200.<slot bez podkreślnika>`, `accessory_wheel_data` dla opon i `accessory_rim_data` dla tarcz i piast, atrybuty `name`, `price`, `unlock`, `icon`, `model`; `suitable_for[]` usunięte (wzorzec go nie ma). Od GRE-196 są domyślne w trzech konfiguracjach i w `fallback[]`; nakrętek z gry nie ma (nasze są w modelu piasty, a nakrętki gry pasują do piast gry). Klasy definicji opony i piasty z gry nie są znane (wzorzec ich nie zawiera): przyjęte jak wyżej.

## 10. Wnętrze: animacje i lampki (GRE-201..204, 12.12.2026)

Źródła: wiki SCS (Documentation/Engine/Truck Interior Animations and IDs) i oficjalny przykład `sample_truck_base` (plik `interior/animations.sui` i materiały `interior/*.pit`); same nazwy i układ, bez wartości.

- **Wskaźniki** (wiki): `speedometer_anim` (km/h), `tachometer_anim` (obr/min), `fuel_anim` (ułamek pełnego zbiornika), `water_temp_anim`, `oil_temp_anim` (stopnie C), `oil_pressure_anim`, `air_pressure_anim`, `brake_pressure_anim` (bar; dawne nazwy `*_psi_*` zmienione w ETS2 1.27), `battery_anim` (V) i inne; każdy z `<atrybut>_min`/`_max`, animacja 0..1 odpowiada min..max, wartości poza zakresem są obcinane.
- **Lampki** (wiki): dwa stany (0 zgaszona, 1 zapalona), dwie klatki kluczowe, wszystkie zapalają się przy sprawdzaniu instalacji po włączeniu zapłonu. Nazwy bez końcówki `_anim`: `button_left_blinker`, `button_right_blinker`, `button_parking_brake`, `button_lights`, `button_high_beam_lights`, `button_low_fuel`, `button_water_temp`, `button_battery_warning`, `indicator_low_air_pressure`, `indicator_low_oil_pressure` i inne. `blinker_delay` = połowa okresu migania (s).
- **Postać w definicji** (przykład SCS): `button_left_blinker: "<ścieżka>.pma"` w `animations.sui` dołączanym do `accessory_interior_data`; animacja lampki w przykładzie to przesunięcie jednej kości (dwie klatki), czyli lampka wysuwa się z ukrycia.
- **Dźwignie** (wiki): `blinker_anim` (0 lewy, 0,5 środek, 1 prawy), `parking_stick_anim` (0 zwolniony, 1 zaciągnięty; są też `parking_stick_handbrake_anim` i `parking_stick_electric_anim`).
- **Świecące elementy tablicy** (przykład SCS): efekt `eut2.dif.lum`; preset dodatku ma atrybut `aux[5]` „Luminance (Output, Night)”, konwerter zapisuje go w `.mat` jako `luminance_output` i `luminance_night`.
- Wycieraczki i szyby (`glass_panes[]`, `glass_pane_data`) pominięte: wymagają tekstur głębi i maski szyby, których formatu nie sprawdzaliśmy.
