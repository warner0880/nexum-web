#!/usr/bin/env bash
# Render final de la serie «Susurros del Pueblo».  Desde el ep. 12 sale en 4K vertical (2160x3840).
# Uso, desde la carpeta del proyecto (lánzalo con run_in_background, el comando DIRECTO, nunca "( … ) &"):
#   bash tools/render.sh <nombre>               -> renders/<nombre>-tiktok.mp4  (4K, CRF 20, workers automáticos)
# Medido en el ep. 11 (12 s de prueba): 4K ≈ 0,45 s/fotograma → ≈ 25-30 min para 98 s; CRF 20 ≈ 9 Mbps ≈ 110 MB (CRF 16 ≈ 270 MB, SSIM 0,997 frente a CRF 20); 4 workers no aceleran con 4 núcleos.
#   RES=1080p bash tools/render.sh <nombre>     -> 1080x1920 (solo para pruebas rápidas)
#   CRF=18 bash tools/render.sh <nombre>        (WORKERS=n solo si quieres forzarlos)
# El composition NO cambia: Chrome rasteriza el SVG a mayor DPR, así que check/snapshot/lint siguen a 1080x1920.
# NO toques index.html, compositions/ ni assets/audio mientras renderiza (git add/commit sí).
# Después:  python3 tools/final_check.py renders/<nombre>-tiktok.mp4 --res 4k
set -euo pipefail
NAME="${1:?uso: bash tools/render.sh <nombre>}"
RES="${RES:-portrait-4k}"
CRF="${CRF:-20}"
WORKERS="${WORKERS:-}"
CLI="${HF_CLI:-/home/user/nexum-web/.agents/skills/hyperframes/scripts/plugin-cli.mjs}"
mkdir -p renders
ARGS=(render -o "renders/${NAME}-tiktok.mp4" --resolution "$RES" --crf "$CRF" --skill hyperframes)
[ -n "$WORKERS" ] && ARGS+=(--workers "$WORKERS")
echo "render: $NAME · $RES · CRF $CRF · workers ${WORKERS:-auto}"
exec node "$CLI" "${ARGS[@]}"
