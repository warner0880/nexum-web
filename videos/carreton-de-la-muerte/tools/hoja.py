#!/usr/bin/env python3
"""Hoja de contacto compacta para la pasada visual (ep. 22): junta los fotogramas de varias carpetas de `snap_scenes.py` en un solo JPG de 5 columnas.
Uso, desde la carpeta del proyecto (lotes en paralelo, 2–4 a la vez, y una sola imagen que mirar):
  ( python3 tools/snap_scenes.py s01,s02,s03 .3 renders/snapA & python3 tools/snap_scenes.py s04,s05,s06 .3 renders/snapB & wait )
  python3 tools/hoja.py renders/snapT.jpg renders/snapA renders/snapB
Descarta el último fotograma de cada carpeta (`snapshot` añade uno extra del final del vídeo). Todo lo que empieza por renders/snap está en .gitignore."""
import glob, sys
from PIL import Image
W, H, N = 360, 640, 5
fs = [f for d in sys.argv[2:] for f in sorted(glob.glob(d + "/frame-*.png"))[:-1]]
if not fs: sys.exit("sin fotogramas en " + " ".join(sys.argv[2:]))
o = Image.new("RGB", (N * W, ((len(fs) + N - 1) // N) * H))
for k, f in enumerate(fs): o.paste(Image.open(f).convert("RGB").resize((W, H)), ((k % N) * W, (k // N) * H))
o.save(sys.argv[1], quality=88); print(sys.argv[1], len(fs), "fotogramas")
