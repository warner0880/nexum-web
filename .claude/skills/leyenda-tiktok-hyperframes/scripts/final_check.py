#!/usr/bin/env python3
"""Chequeo final automático del MP4 renderizado (ep. 11; en el ep. 10 se hacía a mano).
Uso, desde la carpeta del proyecto:  python3 tools/final_check.py [renders/<video>.mp4] [--res 4k|1080p]
- ffprobe: h264, resolución (--res 4k = 2160x3840 [serie desde el ep. 12]; --res 1080p = 1080x1920; por defecto vale cualquiera de las dos y la imprime), 30 fps, audio AAC, duración = END de tools/timing.json (±0,15 s)
- tamaño: AVISO (no error) si pesa más de 250 MB, por el límite de subida de TikTok (comprobar el vigente)
- volumedetect: media entre -20 y -15 dB y pico < -1 dB
- un fotograma cada ~10 s (y el último) y dos de cada una de las TRES ÚLTIMAS escenas, donde van la pregunta, el «Sígueme» y la tarjeta (ep. 27: en el ep. 25 se entregó sin esos subtítulos) -> renders/final_chk/sheet.jpg (hoja de contactos para MIRAR antes de entregar)
Imprime una lista PASS/FAIL y sale con código 1 si algo falla."""
import glob, json, os, re, subprocess, sys
args = [a for a in sys.argv[1:] if not a.startswith("--")]
RES = (sys.argv[sys.argv.index("--res") + 1] if "--res" in sys.argv else "auto").lower()
args = [a for a in args if a.lower() not in ("4k", "1080p", "auto")]
mp4 = args[0] if args else (sorted(glob.glob("renders/*-tiktok.mp4")) or [None])[0]
if not mp4 or not os.path.exists(mp4): sys.exit("no hay MP4 en renders/ (pasa la ruta como argumento)")
def run(*a): return subprocess.run(a, capture_output=True, text=True)
pr = json.loads(run("ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,duration", "-show_entries", "format=duration,size", "-of", "json", mp4).stdout)
v = next(s for s in pr["streams"] if s["codec_type"] == "video"); a = next((s for s in pr["streams"] if s["codec_type"] == "audio"), None)
dur = float(pr["format"]["duration"]); size = int(pr["format"]["size"]) / 1e6
num, den = v["r_frame_rate"].split("/"); fps = float(num) / float(den)
try: end = json.load(open("tools/timing.json")).get("END") or json.load(open("tools/timing.json"))["end"]
except Exception: end = None
vd = run("ffmpeg", "-hide_banner", "-i", mp4, "-af", "volumedetect", "-vn", "-f", "null", "-").stderr
mean = float(re.search(r"mean_volume:\s*(-?[0-9.]+)", vd).group(1)); peak = float(re.search(r"max_volume:\s*(-?[0-9.]+)", vd).group(1))
WANT = {"4k": [(2160, 3840)], "1080p": [(1080, 1920)]}.get(RES, [(1080, 1920), (2160, 3840)])
checks = [("video h264", v["codec_name"] == "h264"), ("resolución %dx%d (esperada %s)" % (v["width"], v["height"], " o ".join("%dx%d" % w for w in WANT)), (v["width"], v["height"]) in WANT), ("30 fps", abs(fps - 30) < .01),
          ("audio AAC", bool(a) and a["codec_name"] == "aac"),
          ("duración %.2f s%s" % (dur, "" if end is None else " (END %.2f)" % end), end is None or abs(dur - end) <= .15),
          ("media %.1f dB (−20…−15)" % mean, -20 <= mean <= -15), ("pico %.1f dB (< −1)" % peak, peak < -1.0)]
out = "renders/final_chk"; os.makedirs(out, exist_ok=True)
for f in glob.glob(out + "/f*.png"): os.remove(f)
ts = list(range(2, int(dur) - 1, 10)) + [round(dur - .4, 2)]
try:
    for a_, d_ in list(json.load(open("tools/timing.json"))["scenes"].values())[-3:]: ts += [round(a_ + d_ * q, 2) for q in (.3, .7)]
except Exception: pass
ts = sorted(set(ts))
for t in ts: run("ffmpeg", "-v", "error", "-ss", str(t), "-i", mp4, "-frames:v", "1", "-vf", "scale=360:-1", "%s/f%06.2f.png" % (out, t))
try:
    from PIL import Image
    fs = sorted(glob.glob(out + "/f*.png")); ims = [Image.open(f) for f in fs]; w, h = ims[0].size; cols = 6; rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (w * cols, h * rows))
    for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(out + "/sheet.jpg", quality=85); print("hoja de fotogramas:", out + "/sheet.jpg", "(%d fotogramas, t = %s)" % (len(ims), ", ".join(str(t) for t in ts)))
except ImportError: print("sin PIL: fotogramas sueltos en", out)
print("%s · %.1f MB · %dx%d%s" % (mp4, size, v["width"], v["height"], "   AVISO: pesa más de 250 MB (revisa el límite de subida de TikTok o sube --crf)" if size > 250 else ""))
bad = 0
for name, ok in checks: print("  %s %s" % ("PASS" if ok else "FAIL", name)); bad += (not ok)
sys.exit(1 if bad else 0)
