#!/usr/bin/env bash
# Porównanie wnętrza kabiny ze zdjęciami wnętrza i widok kierowcy jak w grze
# (opis w tools/porownanie/porownaj_wnetrze.py).
#
#   bash tools/porownanie/porownaj_wnetrze.sh [--wyjscie build/porownanie_wnetrza/runda1] [--szybko] \
#        [--probki N] [--dane katalog] [zdjecie_w1=<ścieżka.jpg>] [zdjecie_w2=<ścieżka.jpg>]
#
# Zdjęcia leżą poza repozytorium; arkusze trafiają do build/ (ignorowany przez git).
# Bez zdjęć powstaje tylko widok kierowcy (kierowca_gra.png).
set -euo pipefail

ROOT="${STAR_TOOLCHAIN:-$HOME/star-toolchain}"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PY="$ROOT/venv/bin/python"
[ -x "$PY" ] || { echo "Brak $PY - uruchom najpierw: bash tools/setup_cloud.sh"; exit 1; }

WYJ="$REPO/build/porownanie_wnetrza"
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
"$PY" -I "$REPO/tools/porownanie/porownaj_wnetrze.py" "${ARGS[@]}" --wyjscie "$WYJ" > "$WYJ/porownaj.log" 2>&1 \
    || { tail -20 "$WYJ/porownaj.log"; echo "BŁĄD: porównanie wnętrza (log: $WYJ/porownaj.log)"; exit 1; }
grep -E "^KAMERA|^   |RENDER OK|ARKUSZ OK|OK:" "$WYJ/porownaj.log"
