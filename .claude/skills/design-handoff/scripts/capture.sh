#!/usr/bin/env bash
# Full-page screenshot of a local HTML file with headless Chrome/Chromium at 1.5x.
# Usage: bash capture.sh page.html out.png [width=1280] [height=2800]
set -euo pipefail
in="$1"; out="$2"; w="${3:-1280}"; h="${4:-2800}"
bin=""
for c in google-chrome chromium chromium-browser "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; do
  if command -v "$c" >/dev/null 2>&1 || [ -x "$c" ]; then bin="$c"; break; fi
done
[ -n "$bin" ] || { echo "No Chrome/Chromium found" >&2; exit 1; }
abs="$(cd "$(dirname "$in")" && pwd)/$(basename "$in")"
timeout 90 "$bin" --headless=new --no-sandbox --disable-gpu --hide-scrollbars \
  --force-device-scale-factor=1.5 --window-size="$w,$h" --screenshot="$out" "file://$abs" >/dev/null 2>&1
echo "wrote $out"
