#!/usr/bin/env bash
# Crea un proyecto nuevo de leyenda vertical a partir de la plantilla de la skill.
# Uso: scaffold.sh videos/mi-leyenda   (desde la raíz del repo)
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"; DST="${1:?uso: scaffold.sh <carpeta>}"
mkdir -p "$DST/tools" "$DST/assets/audio/seg" "$DST/compositions" "$DST/renders"
cp "$SRC"/{art,build,audio,voice,align,el_import,el_tighten,lint}.py "$SRC/guion.txt" "$DST/tools/"
cp "$SRC"/package.json "$SRC"/hyperframes.json "$DST/"
# insignia del canal para la tarjeta final (sin ella BADGE() dibuja un círculo vacío; pasó en el ep. 8)
ICON="$SRC/../../../../branding/susurros-del-pueblo/icono.svg"
if [ -f "$ICON" ]; then mkdir -p "$DST/assets/brand"; cp "$ICON" "$DST/assets/brand/icono.svg"; fi
NAME="$(basename "$DST")"
printf '{\n  "id": "%s",\n  "name": "%s"\n}\n' "$NAME" "$NAME" > "$DST/meta.json"
sed -i "s/\"name\": \"llorona\"/\"name\": \"$NAME\"/" "$DST/package.json"
echo "Proyecto en $DST. Siguiente: editar tools/guion.txt, reescribir SCENE_DEF y las escenas en tools/build.py (ver SKILL.md)."
