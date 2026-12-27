#!/usr/bin/env bash
# Auto Edit, Free mode: one-time setup inside the claude.ai chat sandbox.
# Everything comes from npm, PyPI or GitHub, the only sources the sandbox can reach.
# Usage: bash setup.sh            (core: render + transcribe)
#        bash setup.sh --cutout   (also the background-removal runtime)
set -euo pipefail

AE="${AE_HOME:-$HOME/ae}"
mkdir -p "$AE/models" "$AE/node"
cd "$AE/node"

say() { printf '[setup] %s\n' "$*"; }

# 1. ffmpeg
if ! command -v ffmpeg >/dev/null 2>&1; then
  say "ffmpeg not found, installing ffmpeg-static from npm"
  [ -f package.json ] || npm init -y >/dev/null
  npm install --no-audit --no-fund --silent ffmpeg-static ffprobe-static
  mkdir -p "$AE/bin"
  ln -sf "$(node -p "require('ffmpeg-static')")" "$AE/bin/ffmpeg"
  ln -sf "$(node -p "require('ffprobe-static').path")" "$AE/bin/ffprobe"
fi

# 2. HyperFrames + a Chromium that ships inside an npm package + local GSAP
if [ ! -x "$AE/node/node_modules/.bin/hyperframes" ]; then
  say "installing HyperFrames, Chromium and GSAP (npm)"
  [ -f package.json ] || npm init -y >/dev/null
  npm install --no-audit --no-fund --silent hyperframes@0.9.84 @sparticuz/chromium@153 gsap@3
fi
CHROME="$(node -e "require('@sparticuz/chromium').default.executablePath().then(p=>console.log(p))")"
say "chromium at $CHROME"

# 3. Python speech recognition
python3 -c "import sherpa_onnx, numpy" 2>/dev/null || {
  say "installing sherpa-onnx (PyPI)"
  pip install -q --break-system-packages sherpa-onnx numpy 2>/dev/null || pip install -q sherpa-onnx numpy
}

# 4. Background removal runtime (only when a cutout style is used)
if [ "${1:-}" = "--cutout" ]; then
  ORT="$HOME/.cache/hyperframes/optional/onnxruntime-node@1.21.1"
  if [ ! -d "$ORT/node_modules/onnxruntime-node" ]; then
    say "installing onnxruntime-node (CPU only)"
    ONNXRUNTIME_NODE_INSTALL_CUDA=skip npm install --no-audit --no-fund --silent onnxruntime-node@1.21.1 --prefix "$ORT"
  fi
fi

# 5. Env file the other scripts read
cat > "$AE/env.sh" <<EOF
export AE_HOME="$AE"
export PATH="$AE/bin:$AE/node/node_modules/.bin:\$PATH"
export HYPERFRAMES_BROWSER_PATH="$CHROME"
export HYPERFRAMES_SKIP_SKILLS=1
EOF
say "done. Run: source $AE/env.sh"
