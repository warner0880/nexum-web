#!/usr/bin/env python3
"""destellos.py video.mp4 — mide los destellos del MP4 final con el criterio de WCAG 2.3.1 (epilepsia fotosensible), ep. 24.
Un destello = subida y bajada de luminancia relativa ≥ 0,10 (con la parte oscura < 0,80). Límite: ≤ 3 por segundo en más del 2,8 % de la pantalla (25 % de un campo visual de 10°).
Se mide a 54×96 px por fotograma (aproximación: no evalúa el rojo saturado). Los cortes de escena cuentan como cambio de luz. Sale con código 1 si se pasa del límite."""
import subprocess, sys
import numpy as np
W, H, AREA, TH = 54, 96, .028, .10
f = sys.argv[1]
fps = eval(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", f], text=True).strip().split("\n")[0].strip(","))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={W}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, check=True).stdout
V = np.frombuffer(raw, np.uint8).reshape(-1, W * H, 3).astype(np.float32) / 255; n = len(V)
lin = np.where(V <= .04045, V / 12.92, ((V + .055) / 1.055) ** 2.4); L = lin @ np.array([.2126, .7152, .0722], np.float32)
ext = L[0].copy(); sgn = np.zeros(W * H, int); T = np.zeros((n, W * H), bool)      # transiciones opuestas ≥ TH medidas desde el último extremo
for k in range(1, n):
    x = L[k]; up = (x - ext >= TH) & (ext < .8); dn = (ext - x >= TH) & (x < .8)
    nu, nd = up & (sgn != 1), dn & (sgn != -1); T[k] = nu | nd
    sgn = np.where(nu, 1, np.where(nd, -1, sgn)); same = ((sgn == 1) & (x > ext)) | ((sgn == -1) & (x < ext)) | nu | nd | ((sgn == 0) & False); ext = np.where(same, x, ext)
w = int(round(fps)); C = np.cumsum(np.vstack([np.zeros((1, W * H), int), T.astype(int)]), 0); S = C[w:] - C[:-w]      # transiciones en cada ventana de 1 s
F = S // 2; fr = lambda q: (F >= q).mean(1)
top = max((q for q in range(0, 16) if (fr(q) >= AREA).any()), default=0); bad = fr(4)
print(f"{n} fotogramas a {fps:.0f} fps · máximo con área > {AREA:.1%}: {top} destello(s)/s" + (f" (primero en {int(np.argmax(fr(top) >= AREA)) / fps:.1f} s)" if top else ""))
print(f"mayor área con más de 3 destellos/s: {bad.max():.2%} de la pantalla" + (f" en {int(bad.argmax()) / fps:.1f} s" if bad.max() else ""))
lv = np.max([(fr(q) >= AREA) * q for q in range(0, 16)], 0)      # ep. 27: lista los tramos que se pasan, para ir directo a la escena
k = 0
while k < len(lv):
    if lv[k] > 3:
        j = k
        while j < len(lv) and lv[j] > 3: j += 1
        print(f"  tramo {k / fps:.1f}–{(j - 1) / fps + 1:.1f} s: hasta {lv[k:j].max()} destellos/s"); k = j
    k += 1
ok = top <= 3; print("PASS destellos seguros (≤ 3 por segundo)" if ok else "FAIL demasiados destellos: sepáralos o baja la luz"); sys.exit(0 if ok else 1)
