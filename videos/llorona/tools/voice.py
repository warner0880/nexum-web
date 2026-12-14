#!/usr/bin/env python3
"""Voz narradora, un archivo por línea de tools/guion.txt, masterizado y medido.

Motores intercambiables:
  python3 tools/voice.py                  Piper es_MX-claude-high vía sherpa-onnx (<2), local y gratis (por defecto)
  python3 tools/voice.py --from-dir DIR   usa audios ya generados por otro motor (ElevenLabs, Speko, grabación propia…):
                                          DIR/01.wav|mp3|m4a … uno por línea del guion, mismo orden.
En ambos casos se aplica la misma masterización y se escribe tools/voice.json (texto, duración, pausas).
Después: python3 tools/align.py  (tiempos por palabra para los subtítulos) y python3 tools/build.py --audio
"""
import os, sys, subprocess, json, glob, numpy as np, soundfile as sf
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
MODEL = os.environ.get("PIPER_DIR", os.path.expanduser("~/.cache/piper/vits-piper-es_MX-claude-high"))
SRC = sys.argv[sys.argv.index("--from-dir") + 1] if "--from-dir" in sys.argv else None
lines = [l.strip() for l in open("tools/guion.txt", encoding="utf-8") if l.strip()]
os.makedirs("assets/audio/seg", exist_ok=True); info = []

tts = None
if not SRC:
    import sherpa_onnx
    cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(
        model=f"{MODEL}/es_MX-claude-high.onnx", tokens=f"{MODEL}/tokens.txt", data_dir=f"{MODEL}/espeak-ng-data",
        noise_scale=0.72, noise_scale_w=0.9, length_scale=1.0), num_threads=4))
    tts = sherpa_onnx.OfflineTts(cfg)

# masterización: recorte de silencios, pasa-altos, calidez, compresión suave, reverb corta, loudness
AF = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,"
      "highpass=f=70,equalizer=f=180:t=q:w=1:g=2.5,equalizer=f=3500:t=q:w=1.2:g=-2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=140,"
      "aecho=0.88:0.3:55|130:0.16|0.08,loudnorm=I=-16:TP=-1.5:LRA=7,aresample=44100")
if SRC and "--dry" in sys.argv:      # voz externa que ya viene "de estudio": sin eco ni EQ añadidos
    AF = AF.split("highpass")[0] + "loudnorm=I=-16:TP=-1.5:LRA=7,aresample=44100"

for i, text in enumerate(lines):
    raw = f"assets/audio/seg/raw{i+1:02d}.wav"
    if SRC:
        cand = sorted(glob.glob(f"{SRC}/{i+1:02d}.*"))
        if not cand: sys.exit(f"falta {SRC}/{i+1:02d}.* (línea {i+1}: {text[:40]}…)")
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", cand[0], "-ac", "1", raw])
    else:
        speed = 0.9 if i in (0, 7, 14, 19) else 0.95      # frases clave, más lentas
        a = tts.generate(text.replace("…", "..."), sid=0, speed=speed)
        sf.write(raw, np.asarray(a.samples, dtype=np.float32), a.sample_rate)
    out = f"assets/audio/seg/{i+1:02d}.wav"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", AF, out])
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]).decode())
    # pausas internas (silencios >= 0.14 s)
    r = subprocess.run(["ffmpeg", "-i", out, "-af", "silencedetect=noise=-38dB:d=0.14", "-f", "null", "-"], capture_output=True, text=True).stderr
    pauses = []; s0 = None
    for ln in r.splitlines():
        if "silence_start" in ln: s0 = float(ln.split("silence_start:")[1])
        if "silence_end" in ln and s0 is not None:
            e = float(ln.split("silence_end:")[1].split("|")[0])
            if 0.1 < s0 < d - 0.15: pauses.append([round(s0, 3), round(e, 3)])
            s0 = None
    info.append({"text": text, "dur": round(d, 3), "pauses": pauses}); print(i + 1, round(d, 2), pauses)
json.dump(info, open("tools/voice.json", "w"), ensure_ascii=False, indent=1)
