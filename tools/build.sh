#!/usr/bin/env bash
# Buduje paczki moda jednym poleceniem:
#   eksport z Blendera -> pliki z mod/ i ikona -> konwersja pod Wine -> paczka .scs w build/
#
#   bash tools/build.sh                  # wszystkie paczki
#   bash tools/build.sh akcesorium       # tylko wybrane
#
# Wymaga `bash tools/setup_cloud.sh` (ścieżka narzędzi: STAR_TOOLCHAIN, domyślnie ~/star-toolchain).
# Kończy się błędem, gdy eksport, konwerter, pakowanie albo kontrola definicji zgłosi błąd.
# Paczki i logi trafiają do build/ (poza repozytorium).
set -euo pipefail

ROOT="${STAR_TOOLCHAIN:-$HOME/star-toolchain}"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="$ROOT/venv/bin/python"
TOOLS="$ROOT/ct/bin/win_x64/tools"
BUILD="$REPO/build"

# paczka | katalog montowania obok ct/base | skrypt modelu | kolor ikony (RGB 0..1) | nazwa pliku .scs | własne ścieżki
PACZKI=(
    "akcesorium|eutrack_akc|src/etap0/model_akcesorium.py|0.90 0.45 0.05|eutrack_test0_akcesorium.scs|/vehicle/truck/upgrade/eutrack_test /def/vehicle/truck/scania.r/accessory/f_grill/eutrack_test.sii"
    "ciezarowka|eutrack_box|src/etap0/model_ciezarowka.py|0.10 0.35 0.80|eutrack_test0_ciezarowka_best_effort.scs|/vehicle/truck/eutrack_box /def/vehicle/truck/eutrack.box /def/vehicle/f_ /def/vehicle/r_"
)

for wymagane in "$PY" "$ROOT/wine_run.sh" "$TOOLS/resconvert.exe"; do
    [ -e "$wymagane" ] || { echo "Brak $wymagane - uruchom najpierw: bash tools/setup_cloud.sh"; exit 1; }
done
mkdir -p "$BUILD"

zbuduj() {
    local nazwa="$1" mount="$2" skrypt="$3" kolor="$4" plik="$5" wlasne="$6"
    local src="$ROOT/ct/$mount" cache="$ROOT/ct/rsrc/$mount/@cache"
    local log="$BUILD/$nazwa" lista="$BUILD/$nazwa/zrodla.txt"
    mkdir -p "$src" "$log"
    echo "=== $nazwa"

    echo "--- 1/5 eksport modelu ($skrypt)"
    if ! "$PY" -I "$REPO/$skrypt" "$src" "$log/eksport_lista.txt" > "$log/eksport.log" 2>&1; then
        tail -20 "$log/eksport.log"; echo "BŁĄD: eksport nie powiódł się (log: $log/eksport.log)"; return 1
    fi
    if grep -E "^(ERROR|WARNING)\b" "$log/eksport.log"; then
        echo "BŁĄD: dodatek SCS zgłosił ostrzeżenia lub błędy (log: $log/eksport.log)"; return 1
    fi
    grep "EKSPORT OK" "$log/eksport.log"

    echo "--- 2/5 pliki pisane ręcznie (mod/$nazwa) i ikona"
    cp -r "$REPO/mod/$nazwa/." "$src/"
    (cd "$REPO/mod/$nazwa" && find . -type f | sed 's|^\./||') > "$log/mod_lista.txt"
    # shellcheck disable=SC2086
    "$PY" -I "$REPO/src/etap0/ikona_moda.py" "$src/mod_icon.jpg" $kolor > "$log/ikona.log" 2>&1 \
        || { cat "$log/ikona.log"; echo "BŁĄD: ikona"; return 1; }
    cat "$log/eksport_lista.txt" "$log/mod_lista.txt" <(echo mod_icon.jpg) | LC_ALL=C sort -u > "$lista"

    echo "--- 3/5 konwersja pod Wine (Conversion Tools)"
    local kod=0
    (cd "$TOOLS" && "$ROOT/wine_run.sh" resconvert.exe -update -root "$mount") > "$log/konwersja.log" 2>&1 || kod=$?
    cp "$TOOLS/mass_convert.log" "$log/mass_convert.log" 2>/dev/null || true
    if [ "$kod" -ne 0 ] || grep -q "ERROR" "$log/konwersja.log"; then
        grep -E "ERROR|error" "$log/konwersja.log" | head -30
        echo "BŁĄD: konwerter zakończył się kodem $kod (log: $log/konwersja.log)"; return 1
    fi
    tail -1 "$log/konwersja.log"

    echo "--- 4/5 pakowanie"
    "$PY" -I "$REPO/tools/pakuj.py" "$cache" "$lista" "$BUILD/$plik"

    echo "--- 5/5 kontrola definicji"
    # shellcheck disable=SC2086
    "$PY" -I "$REPO/tools/sprawdz_sii.py" "$BUILD/$plik" $wlasne | tee "$log/sprawdz_sii.log"
    [ "${PIPESTATUS[0]}" -eq 0 ] || { echo "BŁĄD: kontrola definicji"; return 1; }
    sha256sum "$BUILD/$plik" | tee "$log/sha256.txt"
}

wybrane=("$@")
for wpis in "${PACZKI[@]}"; do
    IFS="|" read -r nazwa mount skrypt kolor plik wlasne <<< "$wpis"
    if [ ${#wybrane[@]} -gt 0 ] && [[ ! " ${wybrane[*]} " == *" $nazwa "* ]]; then
        continue
    fi
    zbuduj "$nazwa" "$mount" "$skrypt" "$kolor" "$plik" "$wlasne"
done
echo
echo "GOTOWE. Paczki:"
ls -l "$BUILD"/*.scs
