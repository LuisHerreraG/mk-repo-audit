#!/usr/bin/env bash
# Regenera las tres imágenes del post desde HTML con Chrome headless (sin dependencias nuevas).
set -euo pipefail
cd "$(dirname "$0")"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
[ -x "$CHROME" ] || { echo "falta Chrome: exportá CHROME=/ruta/al/chrome" >&2; exit 1; }
OUT="${OUT:-$PWD}"

for pair in "01-arquitectura 01-arquitectura" "02-captura-real 02-captura-real" "03-metricas 03-metricas"; do
  set -- $pair
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
    --window-size=1200,1200 --screenshot="$OUT/$2.png" "$PWD/$1.html" >/dev/null 2>&1
  echo "  $2.png"
done
