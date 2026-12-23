#!/usr/bin/env bash
# Render final de la serie «Susurros del Pueblo».  Ep. 12–15: 4K (2160x3840). DESDE EL EP. 16 (decisión del usuario, 2026-12-16): FHD vertical 1080x1920, CRF 16 (la calidad «looks» de los ep. 1–11; ≈ 12–16 min para 98 s, ≈ 65–80 MB).
#   4K si se pide:  RES=portrait-4k CRF=20 bash tools/render.sh <nombre>   (≈ 25–30 min, ≈ 110 MB)
# Uso, desde la carpeta del proyecto (lánzalo con run_in_background, el comando DIRECTO, nunca "( … ) &"):
#   bash tools/render.sh <nombre>               -> renders/<nombre>-tiktok.mp4  (FHD 1080x1920, CRF 16, workers automáticos)
# Medido en el ep. 11 (12 s de prueba): 4K ≈ 0,45 s/fotograma → ≈ 25-30 min para 98 s; CRF 20 ≈ 9 Mbps ≈ 110 MB (CRF 16 ≈ 270 MB, SSIM 0,997 frente a CRF 20); 4 workers no aceleran con 4 núcleos.
#   CRF=18 bash tools/render.sh <nombre>        (WORKERS=n para forzarlos; por defecto 3 en FHD)
# El composition NO cambia: Chrome rasteriza el SVG a mayor DPR, así que check/snapshot/lint siguen a 1080x1920.
# NO toques index.html, compositions/ ni assets/audio mientras renderiza (git add/commit sí).
# Después:  python3 tools/final_check.py renders/<nombre>-tiktok.mp4 --res 1080p   (--res 4k si se renderizó en 4K)
set -euo pipefail
NAME="${1:?uso: bash tools/render.sh <nombre>}"
RES="${RES:-portrait}"
CRF="${CRF:-16}"
WORKERS="${WORKERS:-}"
# ep. 24: el CLI elige solo 1 proceso de captura en FHD. Medido en el mismo tramo de 5 s (4 núcleos): 1 proceso 28,7 s de captura · 2 → 18,9 s · 3 → 15,5 s, misma imagen (SSIM 0,999). Por defecto 3 (deja un núcleo libre); en 4K se deja en automático (no medido).
if [ -z "$WORKERS" ] && [ "$RES" = portrait ]; then N=$(nproc); WORKERS=$(( N > 3 ? 3 : (N > 1 ? N - 1 : 1) )); fi
CLI="${HF_CLI:-/home/user/nexum-web/.agents/skills/hyperframes/scripts/plugin-cli.mjs}"
mkdir -p renders
# ep. 15: el caché «warmCheck» del CLI (`hyperframes/dist/warmCheck.js`, 5 min) deja un Chromium vivo tras `check`/`snapshot` y en el ep. 14 compitió con el render 4K (37 min en vez de ≈ 28).
# En el ep. 15 el render esperó 90 s a que se fuera solo y hubo que matarlo a mano: ahora se cierra aquí (solo ese helper, que es de `check`/`snapshot`; no toca otros Chromium).
if pgrep -f "hyperframes/dist/warmCheck.js" >/dev/null 2>&1; then
  echo "render: cierro el warmCheck de check/snapshot (Chromium en caché) para no competir con el render"; pkill -f "hyperframes/dist/warmCheck.js" || true; sleep 3
fi
n=$(pgrep -fc "chrom" || true); [ "${n:-0}" -gt 0 ] && echo "render: AVISO — hay $n procesos Chromium vivos (de otra tarea); pueden ralentizar el render 4K"
# ep. 23: la captura rápida (BeginFrame) exige chrome-headless-shell y NO pasar --resolution. El entorno apunta PUPPETEER_EXECUTABLE_PATH a google-chrome, que solo captura por pantallazo («Screenshot capture (slower)»).
# Medido en el mismo tramo de 6 s: google-chrome 58 s de captura (con o sin --resolution) → headless_shell 31,5 s, misma imagen (SSIM). Se usa solo si el binario existe; HYPERFRAMES_BROWSER_PATH ya definido manda.
SHELL_BIN="${PLAYWRIGHT_BROWSERS_PATH:-/opt/pw-browsers}/chromium_headless_shell"
if [ -z "${HYPERFRAMES_BROWSER_PATH:-}" ] && [ -x "$SHELL_BIN" ]; then export HYPERFRAMES_BROWSER_PATH="$SHELL_BIN"; echo "render: navegador $SHELL_BIN (captura BeginFrame)"; fi
ARGS=(render -o "renders/${NAME}-tiktok.mp4" --crf "$CRF" --skill hyperframes)
[ "$RES" != portrait ] && ARGS+=(--resolution "$RES")      # portrait = tamaño nativo: sin el parámetro
[ -n "${START:-}" ] && ARGS+=(--start "$START"); [ -n "${STOP:-}" ] && ARGS+=(--end "$STOP")      # START=43 STOP=49 bash tools/render.sh prueba → tramo corto
[ -n "$WORKERS" ] && ARGS+=(--workers "$WORKERS")
echo "render: $NAME · $RES · CRF $CRF · workers ${WORKERS:-auto}"
exec node "$CLI" "${ARGS[@]}"
