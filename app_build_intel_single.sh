#!/bin/bash
set -euo pipefail

# Intel (x86_64) Variante von app_build_arm_single.sh
# Unterschiede zu ARM:
#   - kein MLX (demucs_mlx / mlx / mlx_audio_io / mlx_spectro gibt es nur für Apple Silicon)
#     -> separator.py wählt auf Intel automatisch das Torch-Backend
#   - torch / torchaudio werden MIT eingepackt (statt ausgeschlossen)
#   - llama_server_bin/llama-server ist ein x86_64-Build ohne Metal (reine CPU)
#
# Einmalige Vorbereitung auf dem Intel-Mac:
#
# 1) venv (Python 3.11) ohne MLX-Pakete:
#      python3.11 -m venv venv
#      # sphn (von demucs 4.1.0 gebraucht) hat kein Intel-Wheel; der Opus-Build braucht mit CMake 4:
#      CMAKE_POLICY_VERSION_MINIMUM=3.5 MACOSX_DEPLOYMENT_TARGET=11.0 venv/bin/pip install sphn==0.2.1
#      grep -v -i -E "^(mlx|demucs-mlx|llama_cpp_python)" requirements_final.txt > /tmp/req-intel.txt
#      venv/bin/pip install -r /tmp/req-intel.txt
#
# 2) llama-server (gleicher Stand wie ARM: build 12032, commit dde879bc4), statisch, ohne Metal/OpenSSL:
#      git clone --depth 1 --branch b12032 https://github.com/ggml-org/llama.cpp.git llama.cpp-src
#      cd llama.cpp-src
#      MACOSX_DEPLOYMENT_TARGET=11.0 cmake -B build -DCMAKE_BUILD_TYPE=Release \
#          -DLLAMA_BUILD_NUMBER=12032 -DLLAMA_BUILD_COMMIT=dde879bc4 \
#          -DCMAKE_OSX_ARCHITECTURES=x86_64 -DGGML_METAL=OFF -DBUILD_SHARED_LIBS=OFF \
#          -DGGML_NATIVE=OFF -DGGML_AVX=ON -DGGML_AVX2=ON -DGGML_FMA=ON -DGGML_F16C=ON -DGGML_BMI2=ON \
#          -DLLAMA_OPENSSL=OFF -DLLAMA_CURL=OFF -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF
#      MACOSX_DEPLOYMENT_TARGET=11.0 cmake --build build --target llama-server -j 8
#      mkdir -p ../llama_server_bin && cp build/bin/llama-server ../llama_server_bin/
#    LLAMA_BUILD_NUMBER ist Pflicht: beim flachen Klon würde sonst die Web UI "b1" gesucht und der Build scheitert.

APP_NAME="DJ Gadget AI-Suite Pro v3.3.1 @bagueDEV Intel"
ICON_FILE="icon.icns"
VERSION="3.3.1"
DEST_APP="dist/$APP_NAME.app"

export MACOSX_DEPLOYMENT_TARGET=11.0

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}=== START SINGLE-BINARY BUILD (INTEL x86_64) ===${NC}"

if [ "$(uname -m)" != "x86_64" ]; then
    echo -e "${RED}❌ Dieses Skript muss auf einem Intel-Mac laufen.${NC}"
    exit 1
fi

PY_CMD="./venv/bin/python3.11"
[ -x "$PY_CMD" ] || PY_CMD="./venv/bin/python3"

if [ ! -x "llama_server_bin/llama-server" ]; then
    echo -e "${RED}❌ llama_server_bin/llama-server fehlt (x86_64-Build benötigt).${NC}"
    exit 1
fi

echo -e "${GREEN}🧹 Lösche alte Build-Ordner...${NC}"
rm -rf build dist *.spec

echo -e "${GREEN}🔨 Baue Single-Binary-App...${NC}"
"$PY_CMD" -m PyInstaller --noconfirm --distpath dist --workpath build --log-level WARN \
    --onedir --windowed \
    --target-arch x86_64 \
    --name="$APP_NAME" \
    --icon="$ICON_FILE" \
    --add-data "tabs:tabs" \
    --add-data "helpers.py:." \
    --add-data "analyzer.py:." \
    --add-data "separator.py:." \
    --add-data "transcriber.py:." \
    --add-data "chatbot.py:." \
    --add-data "melody_generator.py:." \
    --add-data "samples:samples" \
    --add-data "llama_server_bin:llama_cpp_server" \
    --add-data "LICENSE:." \
    --add-data "THIRD_PARTY_LICENSES.md:." \
    --collect-all "demucs" \
    --collect-all "faster_whisper" \
    --collect-all "numpy" \
    --collect-all "torch" \
    --collect-all "torchaudio" \
    --collect-all "certifi" \
    --exclude-module "demucs_mlx" \
    --exclude-module "mlx" \
    --exclude-module "mlx_audio_io" \
    --exclude-module "mlx_spectro" \
    --hidden-import "pandas" \
    --hidden-import "analyzer" \
    --hidden-import "separator" \
    --hidden-import "transcriber" \
    --hidden-import "chatbot" \
    main.py

if [ ! -d "$DEST_APP" ]; then
    echo -e "${RED}❌ Fehler: App-Bundle $DEST_APP wurde nicht gefunden.${NC}"
    exit 1
fi

PLIST_PATH="$DEST_APP/Contents/Info.plist"
if [ -f "$PLIST_PATH" ]; then
    echo "📝 Setze Version $VERSION in Info.plist..."
    /usr/libexec/PlistBuddy -c "Set :CFBundleShortVersionString $VERSION" "$PLIST_PATH" 2>/dev/null || \
    /usr/libexec/PlistBuddy -c "Add :CFBundleShortVersionString string $VERSION" "$PLIST_PATH"
    /usr/libexec/PlistBuddy -c "Set :CFBundleVersion $VERSION" "$PLIST_PATH" 2>/dev/null || \
    /usr/libexec/PlistBuddy -c "Add :CFBundleVersion string $VERSION" "$PLIST_PATH"
    /usr/libexec/PlistBuddy -c "Set :NSHighResolutionCapable true" "$PLIST_PATH" 2>/dev/null || \
    /usr/libexec/PlistBuddy -c "Add :NSHighResolutionCapable bool true" "$PLIST_PATH"
    /usr/libexec/PlistBuddy -c "Set :LSMinimumSystemVersion 11.0" "$PLIST_PATH" 2>/dev/null || \
    /usr/libexec/PlistBuddy -c "Add :LSMinimumSystemVersion string 11.0" "$PLIST_PATH"
fi

echo -e "${GREEN}🔑 Setze Ausführrechte, entferne Quarantäne & signiere ad-hoc...${NC}"
chmod +x "$DEST_APP/Contents/MacOS/$APP_NAME"
xattr -cr "$DEST_APP" 2>/dev/null || true
codesign --force --deep --sign - "$DEST_APP"

echo -e "${GREEN}📦 Erstelle DMG...${NC}"
DMG_PATH="dist/${APP_NAME}.dmg"
rm -f "$DMG_PATH"
mkdir -p dist/dmg_root
cp -R "$DEST_APP" dist/dmg_root/
cp LICENSE dist/dmg_root/LICENSE.txt
cp THIRD_PARTY_LICENSES.md dist/dmg_root/THIRD_PARTY_LICENSES.md
ln -s /Applications dist/dmg_root/Applications
hdiutil create -volname "$APP_NAME" -srcfolder dist/dmg_root -ov -format UDZO "$DMG_PATH"
rm -rf dist/dmg_root

echo -e "${GREEN}✅ FERTIG!${NC}"
echo "App: $DEST_APP"
echo "DMG: $DMG_PATH"
