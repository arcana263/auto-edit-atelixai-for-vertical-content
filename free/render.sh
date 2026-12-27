#!/usr/bin/env bash
# Auto Edit, Free mode: render a HyperFrames project in the background.
# Rendering takes about 4 to 5 seconds per second of video on the sandbox CPU, which can
# outlast one command. So this starts the render detached and returns at once.
# Usage: bash render.sh PROJECT_DIR OUT.mp4     start
#        bash render.sh --status OUT.mp4         check (prints RUNNING, DONE or FAILED + log tail)
set -uo pipefail
source "${AE_HOME:-$HOME/ae}/env.sh"
if [ "${1:-}" = "--status" ]; then
  OUT="$2"; LOG="$OUT.log"
  if [ -f "$OUT.done" ]; then echo DONE; ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$OUT"
  elif [ -f "$OUT.failed" ]; then echo FAILED; tail -20 "$LOG"
  else echo RUNNING; tail -3 "$LOG" 2>/dev/null; fi
  exit 0
fi
DIR="$1"; OUT="$(realpath -m "$2")"
rm -f "$OUT.done" "$OUT.failed"
cd "$DIR"
nohup bash -c "hyperframes render -o '$OUT' --fps 30 --quality delivery --no-browser-gpu --workers 2 \
  && touch '$OUT.done' || touch '$OUT.failed'" > "$OUT.log" 2>&1 &
echo "[render] started (pid $!). Check with: bash $(realpath "$0") --status $OUT"
