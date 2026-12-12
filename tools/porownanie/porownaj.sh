#!/usr/bin/env bash
# Porównanie modelu ze zdjęciami: kamera dopasowana do zdjęcia, render, arkusz
# zdjęcie | render | nałożenie (opis w tools/porownanie/porownaj.py).
#
#   bash tools/porownanie/porownaj.sh [--wyjscie build/porownanie/runda1] [--szybko] [--probki N] \
#        [--dane katalog] zdjecie_6=<ścieżka.jpg> [zdjecie_3=<ścieżka.jpg>] [zdjecie_5=<ścieżka.jpg>]
#
# Zdjęcia leżą poza repozytorium; arkusze trafiają do build/ (ignorowany przez git).
set -euo pipefail

ROOT="${STAR_TOOLCHAIN:-$HOME/star-toolchain}"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PY="$ROOT/venv/bin/python"
[ -x "$PY" ] || { echo "Brak $PY - uruchom najpierw: bash tools/setup_cloud.sh"; exit 1; }

WYJ="$REPO/build/porownanie"
ARGS=()
while [ $# -gt 0 ]; do
    case "$1" in
        --wyjscie) WYJ="$2"; shift 2 ;;
        --dane|--probki) ARGS+=("$1" "$2"); shift 2 ;;
        --szybko) ARGS+=(--szybko); shift ;;
        *=*) ARGS+=("$1"); shift ;;
        *) echo "Nieznany argument: $1"; exit 1 ;;
    esac
done
mkdir -p "$WYJ"
"$PY" -I "$REPO/tools/porownanie/porownaj.py" "${ARGS[@]}" --wyjscie "$WYJ" > "$WYJ/porownaj.log" 2>&1 \
    || { tail -20 "$WYJ/porownaj.log"; echo "BŁĄD: porównanie (log: $WYJ/porownaj.log)"; exit 1; }
grep -E "^KAMERA|^   |ARKUSZ OK" "$WYJ/porownaj.log"
