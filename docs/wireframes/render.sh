#!/usr/bin/env bash
# Render every wireframe page to png/<name>.png with headless Chrome, trimmed to the sheet plus a desk border.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p png
for f in [0-9][0-9]-*.html; do
  n="${f%.html}"
  google-chrome --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
    --window-size=1300,1500 --virtual-time-budget=4000 --screenshot="png/$n.png" "file://$PWD/$f" >/dev/null 2>&1
  convert "png/$n.png" -fuzz 2% -trim +repage -bordercolor '#E8E3D8' -border 24 "png/$n.png"
done
ls png | wc -l
