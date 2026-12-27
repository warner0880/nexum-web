#!/usr/bin/env bash
# Crea un proyecto nuevo de leyenda vertical a partir de la plantilla de la skill.
# Uso: scaffold.sh videos/mi-leyenda   (desde la raíz del repo)
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"; DST="${1:?uso: scaffold.sh <carpeta>}"
mkdir -p "$DST/tools" "$DST/assets/audio/seg" "$DST/compositions" "$DST/renders"
cp "$SRC"/{art,build,audio,voice,align,el_import,el_tighten,el_pausas,el_ritmo,lint}.py "$SRC/guion.txt" "$DST/tools/"
# herramientas de proceso (ep. 10-11): fotogramas por escena, check en segundo plano, chequeo final del MP4, portada, ensamblador de trozos
cp "$SRC"/{snap_scenes.py,hoja.py,lote.sh,final_check.py,destellos.py,voz_clara.py,portada.cjs,check_run.sh,asm.sh,render.sh,bench.py} "$DST/tools/"   # bench.py (ep. 19): banco de pruebas de arte; hoja.py (ep. 22): hoja de contacto única de varios lotes de snap_scenes
cp "$SRC"/package.json "$SRC"/hyperframes.json "$DST/"
# insignia del canal para la tarjeta final (sin ella BADGE() dibuja un círculo vacío; pasó en el ep. 8)
ICON="$SRC/../../../../branding/susurros-del-pueblo/icono.svg"
if [ -f "$ICON" ]; then mkdir -p "$DST/assets/brand"; cp "$ICON" "$DST/assets/brand/icono.svg"; fi
NAME="$(basename "$DST")"
printf '{\n  "id": "%s",\n  "name": "%s"\n}\n' "$NAME" "$NAME" > "$DST/meta.json"
sed -i "s/\"name\": \"llorona\"/\"name\": \"$NAME\"/" "$DST/package.json"
# reglas de .gitignore del proyecto (MP4, snapshots, caché de HyperFrames, master.wav...) si faltan; antes se añadían a mano en cada episodio
GI="$(git -C "$(dirname "$DST")" rev-parse --show-toplevel 2>/dev/null || echo .)/.gitignore"
if [ -f "$GI" ] && ! grep -q "^$DST/renders/\*.mp4" "$GI"; then
  { echo "$DST/.hyperframes/"; echo "$DST/node_modules/"; echo "$DST/renders/*.mp4"; echo "$DST/renders/work-*/"; echo "$DST/renders/.*hf-transaction-*/"
    echo "$DST/assets/audio/el/master.wav"; echo "$DST/renders/snap*"; echo "$DST/renders/final/"; echo "$DST/renders/final_chk/"; echo "$DST/renders/*.log"; } >> "$GI"
fi
echo "Proyecto en $DST. Siguiente: editar tools/guion.txt, reescribir SCENE_DEF y las escenas en tools/build.py (ver SKILL.md)."
