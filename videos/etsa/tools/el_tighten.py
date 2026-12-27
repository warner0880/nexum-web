#!/usr/bin/env python3
"""Acorta los silencios largos de una toma de ElevenLabs sin tocar el habla, para clavar la duración del formato fijo (≈98 s).

  python3 tools/el_tighten.py take.mp3 words_raw.json out.wav words_tight.json [--max-pause 0.55] [--long-pause 1.1] [--min-gap 0.65]

Las etiquetas v4 ([pause], [long pause]) y el tono lento dejan huecos de 1-2,6 s que suman ≈10 s: la voz de La Madremonte salió de 99 s
(frente a 93,6 s del Sombrerón con 1 265 car.) y el video habría pasado de 103 s. Este paso:
  1) detecta tramos de silencio >= --min-gap (envolvente < -38 dB bajo el pico del 98 %),
  2) los reduce a --max-pause (o a --long-pause si el tramo original duraba >= --long-min, 1,5 s: el respiro antes de la minihistoria, donde cae la tarjeta),
  3) deja 60 ms de cola a cada lado para no morder las consonantes,
  4) reescribe los tiempos de words_raw.json con la misma correspondencia (lineal por tramos).
Después se usa como siempre:  python3 tools/el_import.py out.wav words_tight.json
Imprime la duración antes/después y el tiempo ahorrado. Con --report solo calcula y no escribe."""
import json, subprocess, sys, argparse, tempfile, os
import numpy as np, soundfile as sf

ap = argparse.ArgumentParser()
ap.add_argument("mp3"); ap.add_argument("words"); ap.add_argument("out"); ap.add_argument("words_out")
ap.add_argument("--max-pause", type=float, default=0.55); ap.add_argument("--long-pause", type=float, default=1.1)
ap.add_argument("--min-gap", type=float, default=0.65); ap.add_argument("--long-min", type=float, default=1.5, help="silencios >= esto se dejan en --long-pause (el respiro antes de la minihistoria)")
ap.add_argument("--report", action="store_true")
a = ap.parse_args()

tmp = tempfile.mktemp(suffix=".wav")
subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", a.mp3, "-ac", "1", "-ar", "44100", tmp])
x, sr = sf.read(tmp, dtype="float32"); os.remove(tmp)
H = int(sr * .010); n = len(x) // H
env = np.sqrt(np.maximum(1e-12, (x[:n * H].reshape(n, H) ** 2).mean(1)))
quiet = env < np.percentile(env, 98) * 10 ** (-38 / 20)

# tramos silenciosos largos [i0, i1) en cuadros de 10 ms
runs, i = [], 0
while i < n:
    if quiet[i]:
        j = i
        while j < n and quiet[j]: j += 1
        if (j - i) * .010 >= a.min_gap: runs.append((i, j))
        i = j
    else: i += 1

TAIL = 6                                     # cuadros (60 ms) que se conservan a cada lado
keep = np.ones(len(x), bool); cuts = []      # cuts = (t_original_inicio_del_recorte, segundos_recortados)
for i0, i1 in runs:
    dur = (i1 - i0) * .010
    target = a.long_pause if dur >= a.long_min else a.max_pause
    if dur <= target + .05: continue
    s0 = (i0 + TAIL) * H; s1 = (i1 - TAIL) * H            # zona que se puede recortar
    drop = int((dur - target) * sr)
    drop = min(drop, max(0, s1 - s0))
    if drop <= 0: continue
    mid = (s0 + s1) // 2; r0 = mid - drop // 2; r1 = r0 + drop
    keep[r0:r1] = False; cuts.append((r0 / sr, drop / sr))

y = x[keep]
before, after = len(x) / sr, len(y) / sr
print(f"silencios largos: {len(runs)} | recortados: {len(cuts)} | {before:.2f} s -> {after:.2f} s (−{before-after:.2f} s)")

def remap(t):                                # tiempo original -> tiempo nuevo
    d = 0.0
    for t0, dd in cuts:
        if t >= t0 + dd: d += dd
        elif t > t0: d += t - t0
        else: break
    return t - d

raw = json.load(open(a.words, encoding="utf-8")); words = raw["words"] if isinstance(raw, dict) else raw
for w in words:
    if "start" in w: w["start"] = round(remap(float(w["start"])), 3)
    if "end" in w: w["end"] = round(remap(float(w["end"])), 3)
if not a.report:
    sf.write(a.out, y, sr, subtype="PCM_16")
    json.dump({"words": words} if isinstance(raw, dict) else words, open(a.words_out, "w", encoding="utf-8"), ensure_ascii=False)
    print("escrito", a.out, a.words_out)
