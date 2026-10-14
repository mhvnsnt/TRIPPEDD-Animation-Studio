#!/usr/bin/env bash
# One-time setup for the studio pipeline on a fresh machine.
#   scripts/setup.sh [--core|--all|--none]   (default --core: only what the bundled templates need)
set -euo pipefail
cd "$(dirname "$0")/.."
MODE="${1:---core}"
command -v python3 >/dev/null || { echo "python3 required"; exit 1; }
command -v ffmpeg >/dev/null || echo "WARN: ffmpeg not found (needed for post/finish.py and post/proof.py)"
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip pyyaml
if command -v npm >/dev/null; then (cd tools/node && npm install --no-audit --no-fund --silent) || echo "WARN: npm install failed (needed only for meshopt/webp roster GLBs)"; else echo "WARN: npm not found (needed only for meshopt/webp roster GLBs)"; fi
if [ -z "${STUDIO_BLENDER:-}" ] && ! command -v blender >/dev/null; then
  echo "NOTE: Blender 4.2 LTS not found. Install it (https://www.blender.org/download/lts/4-2/) and export STUDIO_BLENDER=/path/to/blender"
fi
case "$MODE" in
  --core) .venv/bin/python fetch_assets.py --core ;;
  --all)  .venv/bin/python fetch_assets.py ;;
  --none) ;;
  *) echo "unknown mode $MODE"; exit 2 ;;
esac
echo "ready. try: .venv/bin/python find_asset.py --stats   |   .venv/bin/python render_shot.py shots/templates/demo_street_fight.yaml --validate"
