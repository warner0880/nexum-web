"""Mezcla de audio sintetizada con numpy/scipy para «El Mohán»: voz + cama (pad menor, río, grillos, sapos, viento, tiple Karplus-Strong,
burbujas, red, chapoteo, destellos de oro, ofrendas, marea, latido y golpe final). Los tiempos de las escenas vienen de build.py."""
import json, os
import numpy as np, soundfile as sf
from scipy.signal import butter, lfilter, fftconvolve

SR = 44100
def _b(x, kind, fc, order=2):
    b, a = butter(order, np.array(fc) / (SR / 2), kind); return lfilter(b, a, x)
def lp(x, fc, o=2): return _b(x, "low", fc, o)
def hp(x, fc, o=2): return _b(x, "high", fc, o)
def bp(x, lo, hi, o=2): return _b(x, "band", [lo, hi], o)

def make(starts, D, END, ST, DUR, SCENE_DEF):
    rng = np.random.default_rng(11); N = int(END * SR); t = np.arange(N) / SR
    LINES = [v["text"] for v in json.load(open("tools/voice.json", encoding="utf-8"))]
    WORDS = json.load(open("tools/words.json", encoding="utf-8"))
    def wtime(l, w):                       # instante absoluto (s) de la palabra que empieza con w en la línea l
        for k, x in enumerate(LINES[l].split()):
            if x.lower().strip('.,…¿?').startswith(w): return starts[l] + WORDS[l][k][1]
        raise KeyError(w)
    def noise(): return rng.standard_normal(N)
    def mask(ids, fade=1.2):
        m = np.zeros(N)
        for sid in ids:
            if sid in ST: a = int(ST[sid] * SR); b = min(N, int((ST[sid] + DUR[sid]) * SR)); m[a:b] = 1
        return np.clip(lp(m, 1 / fade, 1), 0, 1)
    def place(sig, at, gain=1.0):
        a = int(at * SR); b = min(N, a + len(sig))
        if 0 <= a < N: out[a:b] += sig[:b - a] * gain
    def burst(d, fc_lo, fc_hi, decay):
        n = int(d * SR); x = bp(rng.standard_normal(n), fc_lo, fc_hi); return x * np.exp(-np.arange(n) / SR * decay)
    def verb(x, tail=1.1, mix=.45):         # reverb sencilla: convolución con ruido decreciente
        n = int(tail * SR); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 4.2); ir = lp(ir, 3500, 1) / np.sqrt(np.sum(ir ** 2) + 1e-9) * .5
        y = fftconvolve(x, ir)[:len(x) + n]; z = np.zeros(len(y)); z[:len(x)] = x
        return z * (1 - mix) + y * mix
    def ks(freq, dur, decay=.9965):         # cuerda pulsada (Karplus-Strong); 3 cuerdas del curso + octava, como el tiple
        n = int(dur * SR); y = np.zeros(n)
        for cents, g in ((0, 1.0), (-4, .8), (5, .8), (1200, .22)):
            f = freq * 2 ** (cents / 1200); P = max(8, int(SR / f)); x = np.zeros(n); x[:P] = rng.uniform(-1, 1, P)
            a = np.zeros(P + 2); a[0] = 1; a[P] = -decay * .5; a[P + 1] = -decay * .5
            y += lfilter([1], a, x) * g
        y = lp(y, 5200, 1); y /= (np.max(np.abs(y)) + 1e-9)
        return y * np.minimum(1, np.arange(n) / (SR * .004))
    CH = {"Dm": [146.83, 220.0, 293.66, 349.23, 440.0], "Gm": [196.0, 233.08, 293.66, 392.0, 466.16],
          "A7": [110.0, 220.0, 277.18, 329.63, 392.0], "Bb": [116.54, 233.08, 293.66, 349.23, 466.16]}
    PROG = ["Dm", "Dm", "Gm", "A7"]
    def tiple(a, b, step, gain, wet=0, cut=None, pat=(0, 2, 3, 2, 1, 3, 4, 3)):
        tt, k = a, 0
        while tt < b - .1:
            ch = CH[PROG[(k // len(pat)) % len(PROG)]]; i = pat[k % len(pat)]
            note = ks(ch[i], 1.1 if wet else .75)
            if cut: note = lp(note, cut, 1)
            amp = gain * (1.0 if k % 4 == 0 else .72 if k % 2 == 0 else .55)
            place(verb(note, 1.3, wet)[:len(note) + int(.3 * SR)] if wet else note, tt + rng.uniform(0, .008), amp)
            tt += step; k += 1

    # ---------- voz
    voice = np.zeros(N)
    el = json.load(open("tools/el.json")); x, sr = sf.read(el["master"], dtype="float32"); x = x if x.ndim == 1 else x[:, 0]
    assert sr == SR, (sr, SR)
    a = int(el["offset"] * SR); b = min(N, a + len(x)); voice[a:b] += x[:b - a]
    voice = np.clip(voice * 0.95, -1, 1)
    sf.write("assets/audio/voice.wav", voice, SR, subtype="PCM_16")

    # ---------- cama
    out = np.zeros(N)
    # pad menor (Dm - Bb - Gm - A) con vibrato lento
    chords = [(73.4, 110.0, 146.8, 174.6), (58.3, 116.5, 146.8, 174.6), (98.0, 146.8, 196.0, 233.1), (55.0, 110.0, 138.6, 164.8)]
    seg = 12.0; pad = np.zeros(N)
    for k, ch in enumerate(chords * int(END / (seg * 4) + 2)):
        a = k * seg
        if a >= END: break
        n = int(min(seg + 4, END - a) * SR); tt = np.arange(n) / SR
        e = np.minimum(1, tt / 4) * np.minimum(1, (seg + 4 - tt) / 4)
        v = sum(np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.17 * tt + f)) * (0.5 / (1 + j)) + 0.25 * np.sin(2 * np.pi * f * 2.003 * tt) for j, f in enumerate(ch))
        sl = slice(int(a * SR), int(a * SR) + n); pad[sl] += (v * e)[:len(pad[sl])]
    pad = lp(pad, 900, 2); out += pad * 0.05
    # viento
    wind = bp(noise(), 120, 700, 2) * (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    out += wind * (0.04 + 0.08 * mask(["s04", "s05", "s21", "s22", "s23"], 1.5))
    # río (todas las escenas de orilla; la cueva interior s16 va seca)
    water_ids = ["s01", "s02", "s03", "s04", "s05", "s06", "s08", "s09", "s10", "s11", "s12", "s13", "s17", "s19", "s20", "s21", "s22", "s23"]
    w = hp(bp(noise(), 300, 3200, 2), 200) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.35 * t + rng.random()))
    out += w * 0.05 * mask(water_ids, 1.6)
    out += lp(noise(), 260, 2) * 0.12 * mask(["s08"], 1.0)       # remolinos: rumor grave
    # grillos y sapos
    cr_ids = ["s01", "s03", "s06", "s09", "s12", "s17", "s18", "s20", "s22", "s23"]
    gate = (np.sin(2 * np.pi * 38 * t) > 0.2) * (np.sin(2 * np.pi * 2.2 * t) > -0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.31 * t))
    cr = np.sin(2 * np.pi * 4300 * t) * lp(gate.astype(float), 120, 1) * 0.5 + np.sin(2 * np.pi * 5100 * t) * lp(np.roll(gate, 9000).astype(float), 120, 1) * 0.3
    out += cr * 0.03 * mask(cr_ids, 1.6)
    for sid in ("s01", "s03", "s06", "s09", "s12", "s17", "s23"):
        for _ in range(int(DUR[sid] / 1.6)):
            tt0 = ST[sid] + rng.uniform(.3, max(.4, DUR[sid] - .8)); n = int(.22 * SR); tt = np.arange(n) / SR
            frog = np.sin(2 * np.pi * (330 + 90 * tt / .22) * tt) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 26 * tt))) * np.hanning(n)
            place(frog, tt0, .03)
    # búho lejano (hu-hu) al comienzo y en s20
    for a_ in (ST["s03"] + .6, ST["s20"] + 1.2):
        for off in (0, .55):
            n = int(.38 * SR); tt = np.arange(n) / SR
            place(np.sin(2 * np.pi * (410 - 60 * tt / .38) * tt) * np.hanning(n) ** 1.4, a_ + off, .035)

    # ---------- efectos por escena
    # burbujas al aparecer los ojos (s02 «mirando», s03 «cuevas»)
    def bubble(at, g=.2):
        n = int(.09 * SR); tt = np.arange(n) / SR
        place(np.sin(2 * np.pi * (300 + 1500 * tt / .09) * tt) * np.exp(-tt * 40), at, g)
    tm = max(.5, wtime(0, "mirando") - ST["s02"] - .15) + ST["s02"]
    for k, off in enumerate((0, .12, .31)): bubble(tm + off, .16)
    for off in (0, .15): bubble(wtime(1, "cuevas") + .3 + off, .12)
    place(lp(burst(1.2, 40, 160, 3.5), 200) * 1.2, tm, .5)                       # golpe sordo bajo el agua
    # mano que asoma (s05): chorro de agua
    place(burst(.9, 500, 5000, 5) , ST["s05"] + .2, .22)
    # tabaco/humo s06: chupada (suave silbido de aire)
    place(bp(rng.standard_normal(int(.7 * SR)), 1800, 4200) * np.hanning(int(.7 * SR)) * .03, ST["s06"] + 1.5, 1.0)
    # s09: pez picando + mano que roba (chapoteo corto)
    tj = wtime(3, "carnada")
    place(burst(.45, 400, 4000, 8), tj - .2, .3)
    for k in range(3): place(burst(.08, 1500, 5000, 50), tj + .1 + k * .12, .15)
    # s10: la red se enreda (frotes de cuerda/ruido modulado)
    a = ST["s10"] + .3; n = int(1.6 * SR); tt = np.arange(n) / SR
    rustle = bp(rng.standard_normal(n), 2200, 7000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * tt))) * np.hanning(n) * (.5 + .5 * np.sin(2 * np.pi * 2.1 * tt))
    place(rustle, a, .09)
    place(lp(burst(.35, 60, 300, 12), 300), ST["s10"] + 1.3, .35)                  # nudo
    # s11: la canoa se voltea: golpe de agua + gotas lentas
    tf = ST["s11"] + .65
    place(lp(burst(1.4, 60, 900, 3.2), 900) * 1.3, tf, .7); place(burst(.9, 900, 6000, 5), tf, .22)
    for k in range(10):
        tt0 = tf + .5 + k * .16 + rng.uniform(0, .05); n = int(.12 * SR); tt = np.arange(n) / SR
        place(np.sin(2 * np.pi * (rng.uniform(900, 1700) - 900 * tt / .12) * tt) * np.exp(-tt * 35), tt0, .08)
    # s12/s13: lavar (frotes y chapoteos suaves)
    for k in range(int(DUR["s12"] / .35)): place(burst(.18, 600, 4500, 22), ST["s12"] + .2 + k * .35 + rng.uniform(0, .04), .07)
    # tiple: s07-s08 (primer plano), s14-s16 (hipnótico, con eco), s20-s21 (lejano)
    tiple(ST["s07"] + .1, ST["s08"] + DUR["s08"] * .75, .2, .55)
    tiple(ST["s14"] + .2, ST["s15"] + DUR["s15"], .46, .34, wet=.45, pat=(0, 3, 1, 4, 2, 3))
    tiple(ST["s16"] + .1, ST["s17"] + .4, .5, .26, wet=.5, pat=(0, 3, 1, 4, 2, 3))
    tiple(ST["s20"] + .3, ST["s21"] + DUR["s21"] * .55, .42, .2, wet=.6, cut=2200, pat=(0, 2, 3, 2, 1, 3, 4, 3))
    # s15: gotas de la cueva; s16: destellos del oro
    for k in range(7):
        a = ST["s15"] + .3 + k * .45 + rng.uniform(0, .2); n = int(.35 * SR); tt = np.arange(n) / SR
        place(verb(np.sin(2 * np.pi * rng.uniform(1100, 1800) * tt) * np.exp(-tt * 18), .9, .5), a, .1)
    for k in range(18):
        a = ST["s16"] + .15 + k * .12 + rng.uniform(0, .06); n = int(.5 * SR); tt = np.arange(n) / SR
        f0 = rng.choice([2093, 2637, 3136, 3951, 4699]); place((np.sin(2 * np.pi * f0 * tt) + .4 * np.sin(2 * np.pi * f0 * 2.4 * tt)) * np.exp(-tt * 9), a, .05)
    n = int(2.4 * SR); tt = np.arange(n) / SR
    place(np.sin(2 * np.pi * 196 * tt) * np.hanning(n) * .08 + np.sin(2 * np.pi * 294 * tt) * np.hanning(n) * .06, ST["s16"] + .1, 1.0)     # acorde cálido
    # s17/s18: ofrendas (golpe suave en la arena, sal, vidrio)
    def thud(at, g=.4, f=95):
        n = int(.3 * SR); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 22) * g; x[:int(.12 * SR)] += lp(burst(.12, 100, 900, 40), 700) * g
        place(x, at, 1.0)
    thud(wtime(6, "tabaco") - .45 + .45 + .0, .35)
    ts_, tb_ = wtime(6, "sal") - ST["s18"] - .15, wtime(6, "aguardiente") - ST["s18"] - .15
    thud(ST["s18"] + max(.1, ts_) + .45, .3, 110); place(burst(.4, 3000, 9000, 9), ST["s18"] + max(.1, ts_) + .45, .08)       # sal
    thud(ST["s18"] + max(.4, tb_) + .45, .3, 80)
    n = int(.6 * SR); tt = np.arange(n) / SR
    place((np.sin(2 * np.pi * 2480 * tt) + .5 * np.sin(2 * np.pi * 3760 * tt)) * np.exp(-tt * 12), ST["s18"] + max(.4, tb_) + .45, .08)    # vidrio
    # s19: la ola se lleva todo
    a = ST["s19"] + .25; n = int(2.6 * SR); tt = np.arange(n) / SR
    wash = bp(rng.standard_normal(n), 250, 3600) * np.hanning(n) ** 1.3 * (.6 + .4 * np.sin(2 * np.pi * .8 * tt))
    place(wash, a, .22); place(lp(burst(.9, 40, 200, 3), 250) * 1.2, a + .6, .3)
    # s21 → s22: latido creciente, riser y golpe seco del título
    a = ST["s21"] + .2; b = ST["s22"] + .1; tt = a
    while tt < b:
        g = 0.22 + 0.6 * (tt - a) / (b - a)
        for off, gg in ((0, 1.0), (.2, .75)):
            n = int(.25 * SR); x = np.sin(2 * np.pi * 58 * np.arange(n) / SR) * np.exp(-np.arange(n) / SR * 14)
            place(x, tt + off, g * gg * 0.9)
        tt += max(.5, 1.0 - 0.42 * (tt - a) / (b - a))
    n = int(1.4 * SR); tt = np.arange(n) / SR
    place(hp(rng.standard_normal(n), 1500) * (tt / 1.4) ** 3, ST["s22"] - .9, .2)
    place(lp(burst(1.1, 40, 400, 4.5), 300) * 3, ST["s22"] + .12, .6)
    # campana grave al principio y en la tarjeta final
    for a_, g_ in ((.1, .5), (ST["s23"] + .2, .4)):
        n = int(4.5 * SR); tt = np.arange(n) / SR
        bell = (np.sin(2 * np.pi * 147 * tt) + .6 * np.sin(2 * np.pi * 147 * 2.76 * tt) + .35 * np.sin(2 * np.pi * 147 * 5.4 * tt)) * np.exp(-tt * 1.1)
        place(bell, a_, g_ * 0.2)

    # ---------- ducking: la cama baja cuando habla la voz
    ve = lp(np.abs(voice), 7, 1); ve = ve / (np.percentile(ve, 98) + 1e-9)
    duck = 1 - 0.5 * np.clip(ve * 1.6, 0, 1)
    out = out * duck
    out = np.tanh(out * 1.8) * 0.9
    out = np.convolve(out, np.hanning(9) / np.hanning(9).sum(), "same")
    fade_in = np.minimum(1, t / 2.0); fade_out = np.minimum(1, (END - t) / 2.8)
    out *= fade_in * fade_out
    sf.write("assets/audio/bed.wav", out.astype(np.float32), SR, subtype="PCM_16")
    print("audio ok: voice peak", float(np.max(np.abs(voice))), "bed peak", float(np.max(np.abs(out))))
