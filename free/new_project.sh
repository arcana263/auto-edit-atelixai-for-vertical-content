#!/usr/bin/env bash
# Auto Edit, Free mode: start a HyperFrames project that renders with no internet.
# - GSAP is copied in locally (the default CDN link is blocked in the sandbox)
# - the skill's fonts are copied in and declared with @font-face (Google Fonts is blocked)
# Usage: bash new_project.sh PROJECT_DIR VIDEO.mp4 [RESOLUTION]
set -euo pipefail
if [[ -n "${AUTO_EDIT_HYPERFRAMES_PREFIX:-}" ]]; then
  NODE_MODULES="$AUTO_EDIT_HYPERFRAMES_PREFIX/node_modules"
  export PATH="$NODE_MODULES/.bin:$PATH"
else
  source "${AE_HOME:-$HOME/ae}/env.sh"
  NODE_MODULES="$AE_HOME/node/node_modules"
fi
DIR="$1"; VIDEO="$2"; RESOLUTION="${3:-portrait}"
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
PARENT="$(dirname "$DIR")"; NAME="$(basename "$DIR")"
mkdir -p "$PARENT"
cd "$PARENT"
hyperframes init "$NAME" --video "$VIDEO" --skip-transcribe --skip-skills --non-interactive --resolution "$RESOLUTION" >/dev/null
cd "$NAME"
cp "$NODE_MODULES/gsap/dist/gsap.min.js" .
mkdir -p fonts && cp "$SKILL/guide/fonts/"*.woff2 fonts/
python3 -I - <<'EOF'
import re
p = "index.html"; s = open(p).read()
s = re.sub(r'https://cdn\.jsdelivr\.net/npm/gsap@[^"]+/gsap\.min\.js', "gsap.min.js", s)
faces = """
@font-face{font-family:'Plus Jakarta Sans';font-weight:500 800;src:url(fonts/PlusJakartaSans-variable.woff2) format('woff2')}
@font-face{font-family:'Instrument Serif';font-style:italic;font-weight:400;src:url(fonts/InstrumentSerif-400-italic.woff2) format('woff2')}
@font-face{font-family:'Inter';font-weight:500;src:url(fonts/Inter-500-normal.woff2) format('woff2')}
@font-face{font-family:'Inter';font-weight:600;src:url(fonts/Inter-600-normal.woff2) format('woff2')}
@font-face{font-family:'Inter Tight';font-weight:800;src:url(fonts/InterTight-800-normal.woff2) format('woff2')}
@font-face{font-family:'JetBrains Mono';font-weight:500 700;src:url(fonts/JetBrainsMono-variable.woff2) format('woff2')}
"""
s = s.replace("<style>", "<style>" + faces, 1)
open(p, "w").write(s)
EOF
grep -q "cdn.jsdelivr" index.html && { echo "[project] WARNING: a CDN link is still in index.html"; } || true
echo "[project] ready: $(pwd)"
echo "[project] fonts: Plus Jakarta Sans, Instrument Serif (italic), Inter 500/600, Inter Tight 800, JetBrains Mono"
