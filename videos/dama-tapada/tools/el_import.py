#!/usr/bin/env python3
"""Importa una narración CONTINUA generada fuera (ElevenLabs v4) con sus tiempos por palabra.

  python3 tools/el_import.py assets/audio/el/take1.mp3 assets/audio/el/words_raw.json

Entrada : MP3 de la toma + JSON de palabras (creative_transcribe_audio -> words_download_url):
          {"words":[{"text","start","end"}, ...]}  (incluye etiquetas "[pause]" que aquí se descartan)
Salida  : assets/audio/el/master.wav   narración masterizada (44.1 kHz mono, -16 LUFS)
          tools/el.json                 desfase, inicio y duración por línea del guion
          tools/words.json              tiempo de cada palabra, relativo al inicio de su línea
          tools/voice.json              texto / duración / pausas por línea (lo que lee build.py)
Los finales de palabra del TTS incluyen la pausa posterior; se recortan contra la envolvente real del audio.
"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
mp3, wjson = sys.argv[1], sys.argv[2]
LEAD = 0.5                                   # la primera palabra suena a los 0.5 s del video
HOP = 0.010

lines = [l.strip() for l in open("tools/guion.txt", encoding="utf-8") if l.strip()]
raw = json.load(open(wjson, encoding="utf-8")); raw = raw["words"] if isinstance(raw, dict) else raw
words = [w for w in raw if w.get("type", "word") == "word" and "[" not in w["text"] and "]" not in w["text"]]
script = [w for l in lines for w in l.split()]
norm = lambda s: re.sub(r"[^\wáéíóúüñ]", "", s.lower())
if len(words) != len(script):
    sys.exit(f"palabras: audio={len(words)} guion={len(script)} — el TTS omitió o repitió palabras; revisar")
bad = [(a["text"], b) for a, b in zip(words, script) if norm(a["text"]) != norm(b)]
if bad: sys.exit(f"{len(bad)} palabras no coinciden con el guion, p. ej. {bad[:5]}")

# masterización ligera (la voz ya viene de estudio: sin eco añadido)
os.makedirs("assets/audio/el", exist_ok=True)
master = "assets/audio/el/master.wav"
subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ac", "1", "-af",
                       "highpass=f=60,equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3800:t=q:w=1.2:g=-1.5,"
                       "acompressor=threshold=-21dB:ratio=2:attack=10:release=160,loudnorm=I=-16:TP=-1.5:LRA=9,aresample=44100", master])
x, sr = sf.read(master, dtype="float32"); x = x if x.ndim == 1 else x[:, 0]
h = int(sr * HOP); n = len(x) // h
env = np.sqrt(np.maximum(1e-12, (x[:n * h].reshape(n, h) ** 2).mean(1)))
thr = np.percentile(env, 98) * 10 ** (-36 / 20)

# recorta el final de cada palabra al último instante con voz dentro de [start, end]
timed = []
for w in words:
    a, b = float(w["start"]), float(w["end"])
    ia, ib = int(a / HOP), min(n, int(b / HOP) + 1)
    on = np.where(env[ia:ib] > thr)[0]
    e = (ia + on[-1] + 1) * HOP if len(on) else a + 0.1
    timed.append([w["text"], round(a, 3), round(max(min(e, b), a + 0.08), 3)])
voiced = sum(1 for t in timed if env[int(t[1] / HOP):int(t[1] / HOP) + 8].max() > thr)
print(f"palabras con voz en su arranque: {voiced}/{len(timed)}")

# líneas
idx, out_words, starts, D, V = 0, [], [], [], []
off = round(LEAD - timed[0][1], 3)
for l in lines:
    k = len(l.split()); seg = timed[idx:idx + k]; idx += k
    s, e = seg[0][1], seg[-1][2]
    out_words.append([[w[0], round(w[1] - s, 3), round(w[2] - s, 3)] for w in seg])
    starts.append(round(off + s, 3)); D.append(round(e - s, 3))
    # pausas internas (>= 0.25 s entre palabras)
    pauses = [[round(a[2] - s, 3), round(b[1] - s, 3)] for a, b in zip(seg, seg[1:]) if b[1] - a[2] >= 0.25]
    V.append({"text": l, "dur": round(e - s, 3), "pauses": pauses})
json.dump({"offset": off, "master": master, "starts": starts, "D": D}, open("tools/el.json", "w"), indent=1)
json.dump(out_words, open("tools/words.json", "w", encoding="utf-8"), ensure_ascii=False)
json.dump(V, open("tools/voice.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
gaps = [round(starts[i + 1] - (starts[i] + D[i]), 2) for i in range(len(starts) - 1)]
print("offset", off, "| líneas", len(lines), "| huecos entre líneas (s):", gaps)
print("fin de la voz en el video:", round(starts[-1] + D[-1], 2))
# PALABRAS NUMERADAS (ep. 25): línea:índice con su instante absoluto en el video, para anclar escenas con W(l, k) / T(p, l, k) sin contar a mano
with open("tools/palabras.txt", "w", encoding="utf-8") as fh:
    for l, (st, ws) in enumerate(zip(starts, out_words)):
        row = f"L{l} [{st:.2f}–{st + D[l]:.2f}] " + "  ".join(f"{k}:{w[0]}@{st + w[1]:.2f}" for k, w in enumerate(ws))
        fh.write(row + "\n"); print(row)
