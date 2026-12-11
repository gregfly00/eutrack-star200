#!/usr/bin/env bash
# Stawia tor produkcyjny moda w swiezej przestrzeni roboczej (Linux x86_64, root).
# Sprawdzone 2026-12-11 na Ubuntu 24.04 / Python 3.13.
#
#   bash tools/setup_cloud.sh            # instaluje do ~/star-toolchain
#   STAR_TOOLCHAIN=/inna/sciezka bash tools/setup_cloud.sh
#
# Skrypt mozna uruchamiac wielokrotnie: pomija kroki juz wykonane.
set -euo pipefail

ROOT="${STAR_TOOLCHAIN:-$HOME/star-toolchain}"
BLENDER_VERSION="5.1.2"          # ostatnia wersja zgodna z nieoficjalnym dodatkiem SCS
ADDON_REPO="https://github.com/Michaleczeq/BlenderTools"
ADDON_TAG="v2.4.1.9"
RUAMEL_VERSION="0.19.1"          # czytnik YAML, czysty Python (licencja MIT)
CT_VERSION="2_21"               # SCS Conversion Tools dla ETS2 1.58+
CT_URL="https://download.eurotrucksimulator2.com/conversion_tools_${CT_VERSION}.zip"

mkdir -p "$ROOT"

echo "== 1/4 Blender jako modul Pythona (bpy ${BLENDER_VERSION})"
if [ ! -x "$ROOT/venv/bin/python" ]; then
    python3 -m venv "$ROOT/venv"
fi
if ! "$ROOT/venv/bin/python" -c "import bpy" >/dev/null 2>&1; then
    "$ROOT/venv/bin/pip" install -q "bpy==${BLENDER_VERSION}"
fi
# Czytnik YAML dla danych modelu (src/star/parametry.py): czysty Python,
# bez rozszerzeń w C (--only-binary wymusza koło py3-none-any, --no-deps
# pomija opcjonalne ruamel.yaml.clib).
if ! "$ROOT/venv/bin/python" -c "import ruamel.yaml" >/dev/null 2>&1; then
    "$ROOT/venv/bin/pip" install -q --no-deps --only-binary :all: "ruamel.yaml==${RUAMEL_VERSION}"
fi

echo "== 2/4 Dodatek SCS Blender Tools (${ADDON_TAG})"
if [ ! -d "$ROOT/BlenderTools" ]; then
    git clone -q --depth 1 --branch "$ADDON_TAG" "$ADDON_REPO" "$ROOT/BlenderTools"
fi
# Dodatek wykrywa wlasny katalog tylko w scripts/addons Blendera;
# samo dopisanie go do sys.path konczy sie bledem rejestracji.
ADDONS_DIR="$("$ROOT/venv/bin/python" -c "import bpy; print(bpy.utils.user_resource('SCRIPTS', path='addons', create=True))" | tail -1)"
if [ ! -d "$ADDONS_DIR/io_scs_tools" ]; then
    cp -r "$ROOT/BlenderTools/addon/io_scs_tools" "$ADDONS_DIR/"
fi

echo "== 3/4 Wine (64-bit)"
if [ ! -x /usr/lib/wine/wine64 ]; then
    apt-get update -qq
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq wine64 >/dev/null
fi

echo "== 4/4 SCS Conversion Tools ${CT_VERSION//_/.}"
if [ ! -f "$ROOT/ct/bin/win_x64/tools/resconvert.exe" ]; then
    mkdir -p "$ROOT/dl" "$ROOT/ct"
    curl -fsS -m 300 -o "$ROOT/dl/conversion_tools_${CT_VERSION}.zip" "$CT_URL"
    unzip -q -o "$ROOT/dl/conversion_tools_${CT_VERSION}.zip" -d "$ROOT/ct"
fi

# Wine w tej przestrzeni roboczej przerywa prace ("free(): invalid pointer"),
# gdy dziedziczy zmienne MALLOC_* powloki. Dlatego zawsze przez czyste srodowisko.
cat > "$ROOT/wine_run.sh" <<EOF
#!/usr/bin/env bash
exec env -i HOME="\$HOME" PATH=/usr/bin:/bin \\
    WINEPREFIX="$ROOT/wineprefix" WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml=" \\
    /usr/lib/wine/wine64 "\$@"
EOF
chmod +x "$ROOT/wine_run.sh"

echo
echo "Gotowe: $ROOT"
echo "  python : $ROOT/venv/bin/python   (uruchamiaj z -I)"
echo "  wine   : $ROOT/wine_run.sh <program.exe> [argumenty]"
echo "  ct     : $ROOT/ct"
echo "Test toru: bash tools/smoke/run_smoke.sh"
