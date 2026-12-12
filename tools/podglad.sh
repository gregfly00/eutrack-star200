#!/usr/bin/env bash
# Podgląd modelu Stara 200 (etap 2): rendery z pięciu stron i tabela pomiaru.
#
#   bash tools/podglad.sh                       # dane z data/, wynik w build/podglad/
#   bash tools/podglad.sh --dane /inny/katalog  # kopia danych (np. do próby zmiany parametru)
#   bash tools/podglad.sh --wyjscie build/inny  # inny katalog wyników
#   bash tools/podglad.sh --szybko              # mniejsze klatki, mniej próbek
#   bash tools/podglad.sh --wnetrze             # wnętrze kabiny (paczka 1b): widok kierowcy,
#                                               # tablica, przez szybę, przekrój; wynik w build/podglad_wnetrza/
#
# Wynik: lewy.png, prawy.png, przod.png, tyl.png, trzy_czwarte.png, kabina_przod_lewy.png, pomiar.md, parametry.txt.
set -euo pipefail

ROOT="${STAR_TOOLCHAIN:-$HOME/star-toolchain}"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="$ROOT/venv/bin/python"
[ -x "$PY" ] || { echo "Brak $PY - uruchom najpierw: bash tools/setup_cloud.sh"; exit 1; }

WYJ=""
SKRYPT="podglad.py"
ARGS=()
while [ $# -gt 0 ]; do
    case "$1" in
        --dane) ARGS+=(--dane "$2"); shift 2 ;;
        --wyjscie) WYJ="$2"; shift 2 ;;
        --szybko) ARGS+=(--szybko); shift ;;
        --wnetrze) SKRYPT="podglad_wnetrza.py"; shift ;;
        *) echo "Nieznany argument: $1"; exit 1 ;;
    esac
done
if [ -z "$WYJ" ]; then
    if [ "$SKRYPT" = "podglad.py" ]; then WYJ="$REPO/build/podglad"; else WYJ="$REPO/build/podglad_wnetrza"; fi
fi
mkdir -p "$WYJ"
"$PY" -I "$REPO/src/star/$SKRYPT" "${ARGS[@]}" "$WYJ" > "$WYJ/podglad.log" 2>&1 \
    || { tail -20 "$WYJ/podglad.log"; echo "BŁĄD: podgląd (log: $WYJ/podglad.log)"; exit 1; }
grep -E "RENDER OK|PODGLĄD( WNĘTRZA)? OK" "$WYJ/podglad.log"
[ "$SKRYPT" = "podglad.py" ] && echo "Pomiar: $WYJ/pomiar.md" || true
