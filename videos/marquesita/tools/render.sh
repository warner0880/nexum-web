#!/usr/bin/env bash
# Render final de la serie «Susurros del Pueblo».  Desde el ep. 12 sale en 4K vertical (2160x3840).
# Uso, desde la carpeta del proyecto (lánzalo con run_in_background, el comando DIRECTO, nunca "( … ) &"):
#   bash tools/render.sh <nombre>               -> renders/<nombre>-tiktok.mp4  (4K, CRF 20)
#   RES=1080p bash tools/render.sh <nombre>     -> 1080x1920 (solo para pruebas rápidas)
#   CRF=18 WORKERS=2 bash tools/render.sh <nombre>
# El composition NO cambia: Chrome rasteriza el SVG a mayor DPR, así que check/snapshot/lint siguen a 1080x1920.
# NO toques index.html, compositions/ ni assets/audio mientras renderiza (git add/commit sí).
# Después:  python3 tools/final_check.py renders/<nombre>-tiktok.mp4 --res 4k
set -euo pipefail
NAME="${1:?uso: bash tools/render.sh <nombre>}"
RES="${RES:-portrait-4k}"
CRF="${CRF:-20}"
WORKERS="${WORKERS:-4}"
CLI="${HF_CLI:-/home/user/nexum-web/.agents/skills/hyperframes/scripts/plugin-cli.mjs}"
mkdir -p renders
echo "render: $NAME · $RES · CRF $CRF · $WORKERS workers"
exec node "$CLI" render -o "renders/${NAME}-tiktok.mp4" --resolution "$RES" --crf "$CRF" --workers "$WORKERS" --skill hyperframes
