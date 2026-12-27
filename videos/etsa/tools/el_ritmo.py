#!/usr/bin/env python3
"""Acelera (o frena) la narración sin cambiar el tono y ajusta los tiempos de las palabras (ep. 27: toma única de 101 s con pausas ya cortas; sin créditos para otra).
Uso: python3 tools/el_ritmo.py take.mp3 words.json factor salida.wav salida.json     (1.04 = 4 % más rápido; no pasar de 1.06: por encima se nota)
Se aplica ANTES de el_tighten.py / el_pausas.py. Imprime la duración y el tono medio antes y después (deben coincidir)."""
import json, subprocess, sys
import numpy as np
src, wj, f, out, oj = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5]
if not .94 <= f <= 1.06: sys.exit("factor fuera de .94–1.06: la voz dejaría de sonar natural")
has = "rubberband" in subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
flt = f"rubberband=tempo={f}:pitchq=quality:formant=preserved:transients=smooth" if has else f"atempo={f}"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", "44100", "-af", flt, out], check=True)
raw = json.load(open(wj, encoding="utf-8")); ws = raw["words"] if isinstance(raw, dict) else raw
for w in ws: w["start"] = round(w["start"] / f, 4); w["end"] = round(w["end"] / f, 4)
json.dump(raw, open(oj, "w", encoding="utf-8"), ensure_ascii=False)
def pcm(p): return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
def f0(x, sr=16000, n=1024):
    v = []
    for k in range(0, len(x) - n, n):
        a = x[k:k + n] - x[k:k + n].mean()
        if (a ** 2).mean() < 1e-4: continue
        c = np.correlate(a, a, "full")[n - 1:]; lo, hi = sr // 260, sr // 60; q = lo + int(np.argmax(c[lo:hi]))
        if c[q] > .55 * c[0]: v.append(sr / q)
    return float(np.median(v))
a, b = pcm(src), pcm(out)
print(f"{flt.split('=')[0]} ×{f}: {len(a) / 16000:.2f} s → {len(b) / 16000:.2f} s | tono medio {f0(a):.1f} → {f0(b):.1f} Hz | pico {abs(b).max():.2f}")
