#!/bin/bash
# Builds the Linux AppImage from the page. Usage: build.sh <work dir>   (run tools/pack.py first)
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; page="$here/.."; W="$1"; V=44.12.1; R=https://github.com/electron/electron/releases/download/v$V; Z=electron-v$V-linux-x64.zip
ver="$(python3 -c "import json;print(json.load(open('$here/package.json'))['version'])")"
mkdir -p "$W/dl"; cd "$W/dl"
[ -f "$Z" ] || curl -fsSLO "$R/$Z"
curl -fsSL "$R/SHASUMS256.txt" | grep " \*$Z\$" | sha256sum -c -
[ -f runtime-x86_64 ] || curl -fsSLO https://github.com/AppImage/type2-runtime/releases/download/continuous/runtime-x86_64
[ -f appimagetool-x86_64.AppImage ] || curl -fsSLO https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage
for f in figtree marcellus; do [ -d $f ] || { mkdir $f; curl -fsSL https://registry.npmjs.org/@fontsource/$f/-/$f-5.3.1.tgz | tar xz -C $f; }; done
D="$W/AppDir"; rm -rf "$D"; mkdir -p "$D"; unzip -q "$Z" -d "$D"; mv "$D/electron" "$D/smite2-god-builder"; rm -f "$D/chrome-sandbox" "$D/resources/default_app.asar"
find "$D/locales" -type f ! -name 'en-US.pak' -delete
A="$D/resources/app"; mkdir -p "$A"; cp "$here"/{package.json,main.js,preload.js,update.js} "$A"; cp "$here/icon.png" "$A/icon.png"
python3 "$here/site.py" "$page" "$W/dl" "$A/site" "$ver" "First version with automatic updates"
install -m755 "$here/AppRun" "$D/AppRun"; cp "$here/smite2-god-builder.desktop" "$D"; cp "$here/icon.png" "$D/smite2-god-builder.png"; cp "$here/icon.png" "$D/.DirIcon"
chmod +x appimagetool-x86_64.AppImage; out="$W/Smite-2-god-builder-$ver-x86_64.AppImage"
ARCH=x86_64 APPIMAGE_EXTRACT_AND_RUN=1 ./appimagetool-x86_64.AppImage --no-appstream --comp zstd --mksquashfs-opt -Xcompression-level --mksquashfs-opt 19 --runtime-file runtime-x86_64 "$D" "$out" >"$W/tool.log" 2>&1 || { tail -20 "$W/tool.log"; exit 1; }
ls -l "$out"
