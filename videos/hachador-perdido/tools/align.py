#!/usr/bin/env python3
"""Alineación palabra a palabra del guion contra el audio real de cada segmento.

Sin ASR (los modelos Whisper de sherpa-onnx en GitHub no traen salidas de atención, y HuggingFace está bloqueado):
  1. envolvente de energía (RMS 10 ms, suavizada)
  2. se quitan los silencios internos (>=110 ms): quedan tramos "con voz"
  3. el reparto inicial es proporcional a sílabas españolas (+ un poco de consonantes)
  4. cada frontera se ajusta al valle de energía más cercano (consonante oclusiva / cierre entre palabras)
Resultado: tools/words.json  ->  [[ [palabra, ini, fin], ... ], ...]  (segundos relativos al inicio del segmento)
Uso: python3 tools/align.py [--debug N]
"""
import json, os, re, sys
import numpy as np, soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
HOP = 0.010
STRONG, WEAK = set("aeoáéóàèò"), set("iuüíú")
ACC_WEAK = set("íú")

def syllables(word):
    w = re.sub(r"[^a-záéíóúüñ]", "", word.lower())
    w = re.sub(r"(qu|gu)([eéií])", r"\1_\2", w)             # u muda: que, gui
    w = w.replace("_", "")
    nuc, prev = 0, None
    for ch in w:
        v = ch in STRONG or ch in WEAK
        if v:
            if prev is None: nuc += 1
            elif prev in STRONG and ch in STRONG: nuc += 1   # hiato fuerte+fuerte
            elif prev in ACC_WEAK or ch in ACC_WEAK: nuc += 1  # hiato con acento
            prev = ch
        else:
            prev = None
    return max(1, nuc)

def weight(word):
    core = re.sub(r"[^\wáéíóúüñ]", "", word.lower())
    return syllables(word) + 0.10 * len(core)

def envelope(wav, sr):
    h = int(sr * HOP); n = len(wav) // h
    e = np.sqrt(np.maximum(1e-12, (wav[:n * h].reshape(n, h) ** 2).mean(1)))
    k = np.hanning(7); k /= k.sum()
    return np.convolve(e, k, mode="same")

def voiced_runs(e, thr, min_sil):
    """Tramos [i0,i1) con voz; un silencio < min_sil frames no corta el tramo."""
    on = e > thr; runs = []; i = 0; n = len(e)
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]: j += 1
            runs.append([i, j]); i = j
        else: i += 1
    out = []
    for r in runs:
        if out and r[0] - out[-1][1] < min_sil: out[-1][1] = r[1]
        else: out.append(r)
    return out

def align_line(wav, sr, text):
    words = text.split()
    e = envelope(wav, sr); mx = np.percentile(e, 98)
    thr = mx * 10 ** (-38 / 20)
    runs = voiced_runs(e, thr, int(0.11 / HOP))
    if not runs: runs = [[0, len(e)]]
    # eje comprimido: concatena los tramos con voz
    idx = np.concatenate([np.arange(a, b) for a, b in runs]); ec = e[idx]
    N = len(ec)
    wts = np.array([weight(w) for w in words]); cum = np.cumsum(wts) / wts.sum() * N
    bounds = []
    avg = N / len(words)
    for k in range(len(words) - 1):
        t = int(round(cum[k])); win = int(0.30 * avg)
        a, b = max(1, t - win), min(N - 1, t + win)
        seg = ec[a:b]
        if len(seg) == 0: bounds.append(t); continue
        med = np.median(ec) + 1e-9
        pen = 0.35 * np.abs(np.arange(a, b) - t) / max(1, win)
        bounds.append(a + int(np.argmin(seg / med + pen)))
    # monótono, con duración mínima proporcional al peso de la palabra anterior
    for k in range(1, len(bounds)):
        mn = max(5, int(0.45 * wts[k] / wts.sum() * N))
        bounds[k] = max(bounds[k], bounds[k - 1] + mn)
    bounds = [min(b, N - 5 * (len(bounds) - k)) for k, b in enumerate(bounds)]
    bounds = [0] + bounds + [N]
    # mapa eje comprimido -> tiempo real. Inicio de palabra salta el silencio; fin de palabra para antes de él.
    def to_t(c, side):
        c = min(max(c, 0), N)
        if side == "start":
            return idx[min(c, N - 1)] * HOP
        return (idx[max(c - 1, 0)] + 1) * HOP
    res = []
    for k, w in enumerate(words):
        s, f = to_t(bounds[k], "start"), to_t(bounds[k + 1], "end")
        res.append([w, round(float(s), 3), round(float(max(f, s + 0.06)), 3)])
    return res, e, bounds, idx

def main():
    V = json.load(open("tools/voice.json", encoding="utf-8"))
    dbg = int(sys.argv[sys.argv.index("--debug") + 1]) if "--debug" in sys.argv else None
    out = []
    for i, v in enumerate(V):
        wav, sr = sf.read(f"assets/audio/seg/{i+1:02d}.wav", dtype="float32")
        if wav.ndim > 1: wav = wav.mean(1)
        res, e, bounds, idx = align_line(wav, sr, v["text"])
        out.append(res)
        if dbg == i:
            med = np.median(e)
            print(f"línea {i}: {v['text']}  dur={len(wav)/sr:.2f}")
            for k, (w, s, f) in enumerate(res):
                bi = int(s / HOP); print(f"  {w:14s} {s:6.2f} → {f:6.2f}   (energía al inicio {e[min(bi,len(e)-1)]/med:4.2f}× mediana)")
    json.dump(out, open("tools/words.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("words.json:", sum(len(x) for x in out), "palabras en", len(out), "líneas")

if __name__ == "__main__":
    main()
