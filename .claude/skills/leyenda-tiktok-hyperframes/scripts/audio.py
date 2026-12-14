"""Mezcla de audio sintetizada con numpy/scipy: voz + cama (pad, viento, río, grillos, lluvia, pájaros, pasos, latidos, grito, lamento)."""
import numpy as np, soundfile as sf
from scipy.signal import butter, lfilter

SR = 44100
def _b(x, kind, fc, order=2):
    b, a = butter(order, np.array(fc) / (SR / 2), kind); return lfilter(b, a, x)
def lp(x, fc, o=2): return _b(x, "low", fc, o)
def hp(x, fc, o=2): return _b(x, "high", fc, o)
def bp(x, lo, hi, o=2): return _b(x, "band", [lo, hi], o)

def make(starts, D, END, ST, DUR, SCENE_DEF):
    rng = np.random.default_rng(7); N = int(END * SR); t = np.arange(N) / SR
    def noise(): return rng.standard_normal(N)
    def mask(ids, fade=1.2):
        m = np.zeros(N)
        for sid in ids:
            if sid in ST: a = int(ST[sid] * SR); b = min(N, int((ST[sid] + DUR[sid]) * SR)); m[a:b] = 1
        return np.clip(lp(m, 1 / fade, 1), 0, 1)
    def place(sig, at, gain=1.0):
        a = int(at * SR); b = min(N, a + len(sig))
        if a < N: out[a:b] += sig[:b - a] * gain
    def burst(d, fc_lo, fc_hi, decay):
        n = int(d * SR); x = bp(rng.standard_normal(n), fc_lo, fc_hi); return x * np.exp(-np.arange(n) / SR * decay)

    # ---------- voz
    voice = np.zeros(N)
    import json, os
    if os.path.exists("tools/el.json"):          # narración continua (ElevenLabs): una sola pista con su desfase
        el = json.load(open("tools/el.json")); x, sr = sf.read(el["master"], dtype="float32"); x = x if x.ndim == 1 else x[:, 0]
        assert sr == SR, (sr, SR)
        a = int(el["offset"] * SR); b = min(N, a + len(x)); voice[a:b] += x[:b - a]
    else:
        for i, s in enumerate(starts):
            x, sr = sf.read(f"assets/audio/seg/{i+1:02d}.wav", dtype="float32"); x = x if x.ndim == 1 else x[:, 0]
            a = int(s * SR); b = min(N, a + len(x)); voice[a:b] += x[:b - a]
    voice = np.clip(voice * 0.95, -1, 1)
    sf.write("assets/audio/voice.wav", voice, SR, subtype="PCM_16")

    # ---------- cama
    out = np.zeros(N)
    # pad armónico (Am - F - Dm - E) con vibrato lento
    chords = [(110.0, 164.8, 220.0, 261.6), (87.3, 130.8, 174.6, 261.6), (73.4, 110.0, 146.8, 220.0), (82.4, 123.5, 164.8, 207.7)]
    seg = 16.0; pad = np.zeros(N)
    for k, ch in enumerate(chords * int(END / (seg * 4) + 2)):
        a = k * seg
        if a >= END: break
        n = int(min(seg + 4, END - a) * SR); tt = np.arange(n) / SR
        e = np.minimum(1, tt / 4) * np.minimum(1, (seg + 4 - tt) / 4)
        v = sum(np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.17 * tt + f)) * (0.5 / (1 + j)) + 0.25 * np.sin(2 * np.pi * f * 2.003 * tt) for j, f in enumerate(ch))
        sl = slice(int(a * SR), int(a * SR) + n); pad[sl] += (v * e)[:len(pad[sl])]
    pad = lp(pad, 900, 2); out += pad * 0.045
    # viento
    wind = bp(noise(), 120, 700, 2) * (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    out += wind * (0.05 + 0.08 * mask(["s15", "s18", "s22", "s17", "s23"], 1.5))
    # río / agua
    water_ids = ["s01", "s02", "s11", "s12", "s13", "s15", "s17", "s18", "s21", "s22", "s26", "s29"]
    w = hp(bp(noise(), 300, 3200, 2), 200) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.35 * t + rng.random()))
    out += w * 0.045 * mask(water_ids, 1.6)
    # grillos
    cr_ids = ["s01", "s11", "s12", "s16", "s19", "s20", "s21", "s25", "s28", "s29"]
    gate = (np.sin(2 * np.pi * 38 * t) > 0.2) * (np.sin(2 * np.pi * 2.2 * t) > -0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.31 * t))
    cr = np.sin(2 * np.pi * 4300 * t) * lp(gate.astype(float), 120, 1) * 0.5 + np.sin(2 * np.pi * 5100 * t) * lp(np.roll(gate, 9000).astype(float), 120, 1) * 0.3
    out += cr * 0.03 * mask(cr_ids, 1.6)
    # lluvia
    rain = hp(noise(), 2500, 2) * 0.5 + bp(noise(), 800, 2400) * 0.2
    out += rain * 0.07 * mask(["s08", "s09"], 1.0)
    # pájaros (día)
    for sid in ("s03", "s04", "s05", "s07"):
        a, dd = ST[sid], DUR[sid]
        for k in range(int(dd / 1.4)):
            f0 = rng.uniform(2600, 4200); n = int(0.14 * SR); tt = np.arange(n) / SR
            chirp = np.sin(2 * np.pi * (f0 * tt + 900 * tt ** 2 * 6)) * np.hanning(n)
            for j in range(rng.integers(2, 4)): place(chirp * 0.05, a + 0.4 + k * 1.4 + rng.uniform(0, .5) + j * 0.17)
    # pasos y trote
    def steps(a, b, period, gain, cut=500):
        tt = a
        while tt < b:
            x = lp(burst(0.14, 60, 900, 28), cut) + 0.5 * np.sin(2 * np.pi * 70 * np.arange(int(.14 * SR)) / SR) * np.exp(-np.arange(int(.14 * SR)) / SR * 30)
            place(x, tt, gain); tt += period * (1 + 0.04 * rng.standard_normal())
    for sid, per, g in (("s05", .7, .5), ("s11", .8, .35), ("s16", .66, .5), ("s19", .66, .5), ("s21", .74, .5), ("s25", .36, .75), ("s07", .36, .3)):
        steps(ST[sid] + .2, ST[sid] + DUR[sid] - .3, per, g)
    # hooves (mula)
    for sid in ("s16",):
        a = ST[sid]; tt = a + .3
        while tt < a + DUR[sid] - .3:
            place(burst(0.05, 800, 2600, 70), tt, .35); place(burst(0.05, 700, 2200, 70), tt + .12, .25); tt += .66
    # latido (antes del giro y del vacío)
    a = ST["s22"] + 1.0; b = ST["s24"] + .35; tt = a; k = 0
    while tt < b:
        g = 0.25 + 0.55 * (tt - a) / (b - a)
        for off, gg in ((0, 1.0), (.2, .75)):
            n = int(.25 * SR); x = np.sin(2 * np.pi * 58 * np.arange(n) / SR) * np.exp(-np.arange(n) / SR * 14)
            place(x, tt + off, g * gg * 0.9)
        tt += max(.55, 1.05 - 0.4 * (tt - a) / (b - a)); k += 1
    # riser + grito
    ts = ST["s24"] + .35; n = int(1.3 * SR); tt = np.arange(n) / SR
    rise = bp(rng.standard_normal(n), 500, 6000) * (tt / 1.3) ** 2 * np.hanning(n * 2)[:n] * 0.0 + hp(rng.standard_normal(n), 1500) * (tt / 1.3) ** 3
    place(rise, ts - 1.3, .22)
    n = int(1.9 * SR); tt = np.arange(n) / SR
    f = 760 + 520 * np.sin(np.pi * np.minimum(tt / 1.2, 1)) + 12 * np.sin(2 * np.pi * 7 * tt)
    ph = 2 * np.pi * np.cumsum(f) / SR
    scream = sum(np.sin(h * ph) / h ** 0.7 for h in (1, 2, 3, 4, 5)) * np.exp(-tt * 1.3) * np.minimum(1, tt * 40)
    scream += hp(rng.standard_normal(n), 2000) * 0.25 * np.exp(-tt * 3)
    hit = lp(burst(.9, 40, 400, 5), 300) * 3
    place(scream * 0.28, ts, 1.0); place(hit, ts, .6)
    # lamento (La Llorona) en s17-s18 y al final
    def wail(a, d, g):
        n = int(d * SR); tt = np.arange(n) / SR
        f = 540 + 90 * np.sin(2 * np.pi * 0.22 * tt) - 60 * (tt / d) + 10 * np.sin(2 * np.pi * 5.5 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = (np.sin(ph) + .5 * np.sin(2 * ph) + .25 * np.sin(3 * ph)) * np.hanning(n) ** 1.5
        place(lp(x, 2400, 1) * g, a)
    wail(ST["s17"] + .5, 5.5, .05); wail(ST["s18"] + .6, 5.0, .06); wail(ST["s15"] + 1.0, 4.5, .035)
    wail(starts[19] + 1.0, 6.5, .06)
    # campana grave al inicio y en s28
    for a_, g_ in ((.1, .5), (ST["s28"] + .2, .35)):
        n = int(4.5 * SR); tt = np.arange(n) / SR
        bell = (np.sin(2 * np.pi * 196 * tt) + .6 * np.sin(2 * np.pi * 196 * 2.76 * tt) + .35 * np.sin(2 * np.pi * 196 * 5.4 * tt)) * np.exp(-tt * 1.1)
        place(bell, a_, g_ * 0.2)

    # ---------- ducking: la cama baja cuando habla la voz
    ve = lp(np.abs(voice), 7, 1); ve = ve / (np.percentile(ve, 98) + 1e-9)
    duck = 1 - 0.5 * np.clip(ve * 1.6, 0, 1)
    out = out * duck
    out = np.tanh(out * 1.8) * 0.66
    out = np.convolve(out, np.hanning(9) / np.hanning(9).sum(), "same")
    fade_in = np.minimum(1, t / 2.0); fade_out = np.minimum(1, (END - t) / 2.8)
    out *= fade_in * fade_out
    # ---------- LIMITADOR AUTOMÁTICO (ep. 5): simula la mezcla final voz×0.92 + cama×0.78 y baja la cama hasta que el pico quede ≤ -1.2 dB
    tgt = 10 ** (-1.2 / 20); g = 1.0
    for _ in range(14):
        pk = float(np.max(np.abs(voice * 0.92 + out * g * 0.78)))
        if pk <= tgt or g < .35: break
        g *= tgt / pk * .995
    out = out * g
    mix = voice * 0.92 + out * 0.78
    rms = float(np.sqrt(np.mean(mix ** 2))); pk = float(np.max(np.abs(mix)))
    sf.write("assets/audio/bed.wav", out.astype(np.float32), SR, subtype="PCM_16")
    print(f"audio ok: voice peak {np.max(np.abs(voice)):.3f}  bed peak {np.max(np.abs(out)):.3f}  bed gain {g:.2f}  | mezcla simulada: pico {20*np.log10(pk):.2f} dB  RMS {20*np.log10(rms):.2f} dB")
