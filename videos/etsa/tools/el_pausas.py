#!/usr/bin/env python3
"""Abre pausas en la narración SOLO donde el relato las pide (ep. 24). Es la pareja de el_tighten.py: aquel acorta silencios, este los alarga; no cuesta créditos.

  python3 tools/el_pausas.py toma.mp3 words.json "vez…|no=.35" "cielo…|parpadeó=.45" [--out assets/audio/el/take1]

Cada orden es  palabra_anterior|palabra_siguiente=segundos  (tal como están en el guion; si la pareja se repite, se usa la primera; «|2» al final elige otra:  "a|b|2=.3").
El silencio se inserta en el punto más callado entre las dos palabras (la v4 baja a ≈ −90 dB ahí: no se nota el corte). Avisa y no toca nada si el hueco no llega a −50 dB.
Escribe OUT.wav y OUT.json (los tiempos de las palabras siguientes ya desplazados): pásaselos a el_import.py.
Cuándo usarla: mide los huecos; si todas las pausas de la toma duran casi lo mismo (≈ .4 s) la voz «lee» en vez de contar. Dale .3–.5 s al giro, al silencio que se nombra y al paso a la minihistoria."""
import json, subprocess, sys
import numpy as np, soundfile as sf

args = sys.argv[1:]; out = "assets/audio/el/take1_p"
if "--out" in args: k = args.index("--out"); out = args[k + 1]; del args[k:k + 2]
src, wj, orders = args[0], args[1], args[2:]
SR = 44100
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
raw = json.load(open(wj, encoding="utf-8")); W = raw["words"] if isinstance(raw, dict) else raw
real = [w for w in W if "[" not in w["text"]]
h = SR // 200; e = np.sqrt(np.convolve(x ** 2, np.ones(h * 4) / (h * 4), "same") + 1e-14)
cuts = []
for o in orders:
    pair, sec = o.rsplit("=", 1); parts = pair.split("|"); n = int(parts[2]) if len(parts) > 2 else 1
    hits = [(a, b) for a, b in zip(real, real[1:]) if a["text"].strip("«»") == parts[0].strip("«»") and b["text"].strip("«»") == parts[1].strip("«»")]
    if len(hits) < n: sys.exit(f"no encuentro la pareja «{pair}» en la toma")
    a, b = hits[n - 1]; i0, i1 = int((a["start"] + .12) * SR), int((b["start"] + .03) * SR)
    q = e[i0:i1]; lo = q.min(); quiet = np.flatnonzero(q <= lo * 1.6 + 1e-5); at = i0 + int(quiet[len(quiet) // 2]); db = 20 * np.log10(e[at])
    if db > -50: sys.exit(f"«{pair}»: el hueco solo baja a {db:.0f} dB; ahí se oiría el corte")
    cuts.append((at, float(sec), pair, db))
cuts.sort(); out_x, last = [], 0
f = int(.006 * SR); ramp = np.linspace(0, 1, f, dtype=np.float32)
for at, sec, pair, db in cuts:
    seg = x[last:at].copy(); seg[-f:] *= ramp[::-1]
    if last: seg[:f] *= ramp
    out_x += [seg, np.zeros(int(sec * SR), np.float32)]; last = at
seg = x[last:].copy()
if cuts: seg[:f] *= ramp
out_x.append(seg); y = np.concatenate(out_x)
for w in W:
    for k in ("start", "end"):
        t = w[k]; w[k] = round(t + sum(s for at, s, _, _ in cuts if at / SR <= (t if k == "start" else t - .02)), 3)
    if w["end"] < w["start"]: w["end"] = w["start"] + .02
sf.write(out + ".wav", y, SR); json.dump({"words": W}, open(out + ".json", "w", encoding="utf-8"), ensure_ascii=False)
for at, sec, pair, db in cuts: print(f"  +{sec:.2f} s en {at/SR:6.2f} s  «{pair}»  (hueco a {db:.0f} dB)")
print(f"toma: {len(x)/SR:.2f} s -> {len(y)/SR:.2f} s   {out}.wav / {out}.json")
