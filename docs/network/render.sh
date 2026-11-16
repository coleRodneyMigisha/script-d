#!/usr/bin/env bash
# Build the network diagram from PLAN.md, then render it to PNG and PDF with headless Chrome.
set -euo pipefail
cd "$(dirname "$0")"
python3 build.py
read -r W H < size.txt
google-chrome --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
  --window-size="$W,$H" --virtual-time-budget=15000 --screenshot=network.png "file://$PWD/network.html" >/dev/null 2>&1
google-chrome --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=15000 \
  --print-to-pdf=network.pdf "file://$PWD/network.html" >/dev/null 2>&1
rm -f size.txt
ls -la network.*
