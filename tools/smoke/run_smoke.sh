#!/usr/bin/env bash
# Test calego toru: Blender -> pliki posrednie -> konwerter SCS pod Wine -> pliki gry.
# Wymaga wczesniejszego `bash tools/setup_cloud.sh`.
set -euo pipefail

ROOT="${STAR_TOOLCHAIN:-$HOME/star-toolchain}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$ROOT/venv/bin/python"
MOUNT="star_smoke_mod"                 # katalog obok ct/base, widziany przez konwerter
CACHE="$ROOT/ct/rsrc/$MOUNT/@cache"

echo "== 1/3 eksport z Blendera"
mkdir -p "$ROOT/out"
if ! "$PY" -I "$HERE/export_box.py" "$ROOT/ct/$MOUNT" > "$ROOT/out/smoke_export.log" 2>&1; then
    tail -15 "$ROOT/out/smoke_export.log"
    echo "Eksport nie powiodl sie (pelny log: $ROOT/out/smoke_export.log)"
    exit 1
fi
grep -E "EKSPORT OK" "$ROOT/out/smoke_export.log"

echo "== 2/3 konwersja pod Wine"
(cd "$ROOT/ct/bin/win_x64/tools" && "$ROOT/wine_run.sh" resconvert.exe -update -root "$MOUNT") || echo "Konwerter zglosil blad"

echo "== 3/3 render podgladu"
"$PY" -I "$HERE/render_still.py" "$ROOT/out/smoke_render.png" 2>&1 | grep -E "RENDER OK|Error" || echo "Render nie powiodl sie"

echo
status=0
for f in vehicle/truck/star_smoke/star_smoke.pmg \
         vehicle/truck/star_smoke/star_smoke.pmd \
         vehicle/truck/star_smoke/star_smoke.dds \
         vehicle/truck/star_smoke/star_smoke.tobj; do
    if [ -s "$CACHE/$f" ]; then echo "OK    $f"; else echo "BRAK  $f"; status=1; fi
done
if [ -s "$ROOT/out/smoke_render.png" ]; then echo "OK    out/smoke_render.png"; else echo "BRAK  out/smoke_render.png"; status=1; fi
exit $status
