"""Mezcla de audio sintetizada con numpy/scipy para «La Patasola» (ep. 3): voz + cama (pad menor, viento, grillos, pájaros del amanecer,
silbido largo, saltos a un pie, crujir de guaduas, latidos, gruñidos, machete, fogón, perros lejanos, tiple en la minihistoria y campana final).
Los tiempos de las escenas vienen de build.py (ST, DUR) y las palabras de words.json."""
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
    rng = np.random.default_rng(23); N = int(END * SR); t = np.arange(N) / SR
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
    def verb(x, tail=1.1, mix=.45):
        n = int(tail * SR); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 4.2); ir = lp(ir, 3500, 1) / np.sqrt(np.sum(ir ** 2) + 1e-9) * .5
        y = fftconvolve(x, ir)[:len(x) + n]; z = np.zeros(len(y)); z[:len(x)] = x
        return z * (1 - mix) + y * mix
    def ks(freq, dur, decay=.9965):        # cuerda pulsada (Karplus-Strong), 3 cuerdas + octava como el tiple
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
    # ---------- sonidos reutilizables
    def thud(at, g=.4, f=95, d=.3):
        n = int(d * SR); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 22) * g; m = min(n, int(.12 * SR)); x[:m] += lp(burst(m / SR, 100, 900, 40), 700)[:m] * g
        place(x, at, 1.0)
    def step(at, g=.14):
        place(lp(burst(.14, 60, 420, 36), 450), at, g); place(burst(.12, 1500, 6000, 40), at + .01, g * .45)
    def steps(a, b, per, g=.14):
        tt, k = a, 0
        while tt < b: step(tt + rng.uniform(0, .02), g * (1 if k % 2 == 0 else .8)); tt += per; k += 1
    def heart(a, b, p0, p1, g0, g1):
        tt = a
        while tt < b:
            g = g0 + (g1 - g0) * (tt - a) / max(.1, b - a)
            for off, gg in ((0, 1.0), (.2, .75)):
                n = int(.25 * SR); place(np.sin(2 * np.pi * 58 * np.arange(n) / SR) * np.exp(-np.arange(n) / SR * 14), tt + off, g * gg)
            tt += p0 + (p1 - p0) * (tt - a) / max(.1, b - a)
    def whistle(at, dur, f0, f1, g=.16, wet=.5, vib=5.2):
        n = int(dur * SR); tt = np.arange(n) / SR
        f = f0 + (f1 - f0) * np.sin(np.pi * tt / dur)
        ph = 2 * np.pi * np.cumsum(f + 16 * np.sin(2 * np.pi * vib * tt)) / SR
        env = np.minimum(1, tt / .3) * np.minimum(1, (dur - tt) / .6)
        x = (np.sin(ph) + .12 * np.sin(2 * ph)) * env + bp(rng.standard_normal(n), 1800, 4800) * .04 * env
        place(verb(x, 1.8, wet), at, g)
    def growl(at, dur, g=.22, f=62):
        n = int(dur * SR); tt = np.arange(n) / SR
        x = (np.sign(np.sin(2 * np.pi * f * tt)) * .5 + np.sin(2 * np.pi * f * 2 * tt) * .3) * (.6 + .4 * np.sin(2 * np.pi * 27 * tt))
        x = lp(x + .45 * bp(rng.standard_normal(n), 100, 900), 1300, 2) * np.hanning(n) ** .6
        place(x, at, g)
    def riser(at, dur, g=.18, lo=1500):
        n = int(dur * SR); tt = np.arange(n) / SR; place(hp(rng.standard_normal(n), lo) * (tt / dur) ** 3, at, g)
    def boom(at, g=.6, d=1.2): place(lp(burst(d, 40, 400, 4.0), 300) * 3, at, g)
    def whoosh(at, d=.3, g=.2):
        n = int(d * SR); place(bp(rng.standard_normal(n), 500, 5200) * np.hanning(n) ** 1.2, at, g)
    def creak(at, dur=.7, g=.09):
        n = int(dur * SR); tt = np.arange(n) / SR
        place(bp(rng.standard_normal(n), 300, 1300) * (.5 + .5 * np.sign(np.sin(2 * np.pi * (9 + 7 * tt / dur) * tt))) * np.hanning(n), at, g)
    def chirp(at, g=.05):
        n = int(.12 * SR); tt = np.arange(n) / SR; f = rng.uniform(2600, 3800)
        place(np.sin(2 * np.pi * (f + 900 * np.sin(2 * np.pi * 14 * tt)) * tt) * np.hanning(n), at, g)
    def dog(at, g=.1, f=420):
        n = int(.22 * SR); tt = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 300, 1400) * np.exp(-tt * 14) + np.sin(2 * np.pi * (f - 120 * tt / .22) * tt) * np.exp(-tt * 16) * .6
        place(verb(x, .9, .4), at, g)
    def ting(at, f=1760, g=.1):
        n = int(1.2 * SR); tt = np.arange(n) / SR
        place(verb((np.sin(2 * np.pi * f * tt) + .5 * np.sin(2 * np.pi * f * 2.4 * tt)) * np.exp(-tt * 5), .8, .4), at, g)
    def bell(a_, g_, f=147):
        n = int(4.5 * SR); tt = np.arange(n) / SR
        place((np.sin(2 * np.pi * f * tt) + .6 * np.sin(2 * np.pi * f * 2.76 * tt) + .35 * np.sin(2 * np.pi * f * 5.4 * tt)) * np.exp(-tt * 1.1), a_, g_ * 0.2)

    # ---------- voz
    voice = np.zeros(N)
    el = json.load(open("tools/el.json")); x, sr = sf.read(el["master"], dtype="float32"); x = x if x.ndim == 1 else x[:, 0]
    assert sr == SR, (sr, SR)
    a = int(el["offset"] * SR); b = min(N, a + len(x)); voice[a:b] += x[:b - a]
    voice = np.clip(voice * 0.95, -1, 1)
    sf.write("assets/audio/voice.wav", voice, SR, subtype="PCM_16")

    # ---------- cama
    out = np.zeros(N)
    chords = [(73.4, 110.0, 146.8, 174.6), (58.3, 116.5, 146.8, 174.6), (98.0, 146.8, 196.0, 233.1), (55.0, 110.0, 138.6, 164.8)]
    seg = 12.0; pad = np.zeros(N)
    for k, ch in enumerate(chords * int(END / (seg * 4) + 2)):
        a = k * seg
        if a >= END: break
        n = int(min(seg + 4, END - a) * SR); tt = np.arange(n) / SR
        e = np.minimum(1, tt / 4) * np.minimum(1, (seg + 4 - tt) / 4)
        v = sum(np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.17 * tt + f)) * (0.5 / (1 + j)) + 0.25 * np.sin(2 * np.pi * f * 2.003 * tt) for j, f in enumerate(ch))
        sl = slice(int(a * SR), int(a * SR) + n); pad[sl] += (v * e)[:len(pad[sl])]
    pad = lp(pad, 900, 2)
    out += pad * (0.05 + 0.03 * mask(["s23", "s24", "s25", "s26", "s37", "s38", "s40"], .8))
    # viento (más fuerte en los momentos de tensión)
    wind = bp(noise(), 120, 700, 2) * (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    out += wind * (0.04 + 0.08 * mask(["s08", "s09", "s21", "s22", "s39", "s40"], 1.5))
    # grillos de monte
    cr_ids = ["s01", "s02", "s03", "s05", "s06", "s08", "s12", "s13", "s14", "s17", "s19", "s20", "s30", "s31", "s35", "s41"]
    gate = (np.sin(2 * np.pi * 38 * t) > 0.2) * (np.sin(2 * np.pi * 2.2 * t) > -0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.31 * t))
    cr = np.sin(2 * np.pi * 4300 * t) * lp(gate.astype(float), 120, 1) * 0.5 + np.sin(2 * np.pi * 5100 * t) * lp(np.roll(gate, 9000).astype(float), 120, 1) * 0.3
    out += cr * 0.03 * mask(cr_ids, 1.6)
    # búho lejano al comienzo y en la minihistoria
    for a_ in (ST["s03"] + .6, ST["s30"] + 1.2):
        for off in (0, .55):
            n = int(.38 * SR); tt = np.arange(n) / SR
            place(np.sin(2 * np.pi * (410 - 60 * tt / .38) * tt) * np.hanning(n) ** 1.4, a_ + off, .035)

    # ---------- gancho y origen
    bell(.1, .5)                                                                                     # campana grave de apertura
    whistle(ST["s01"] + .6, 2.6, 1300, 1520, .09, .6)                                                # silbido muy lejano en el gancho
    boom(ST["s04"] + .15, .45, 1.0); riser(ST["s04"] - .5, .6, .08)                                  # título
    steps(ST["s02"] + .2, ST["s02"] + DUR["s02"] - .4, .7, .1)                                       # el hombre sube
    steps(ST["s06"] + .1, ST["s06"] + 1.6, .22, .12)                                                 # el amante huye
    tc = wtime(3, "cort")                                                                            # machetazo
    whoosh(tc - .32, .3, .26); thud(tc, .5, 70); place(burst(.5, 1500, 7000, 12), tc, .22); ting(tc + .05, 2400, .09); boom(tc, .35, .8)
    heart(ST["s08"] + .5, ST["s08"] + DUR["s08"] - .2, 1.15, 1.9, .2, .05)                           # se apaga
    # ---------- la Patasola vaga
    riser(ST["s09"] - .2, 1.3, .1, 400); growl(ST["s09"] + .5, 1.4, .13, 55)
    T10 = (DUR["s10"] - .1) / 3                                                                      # saltos a un pie (HOP n=3)
    for k in range(3): tl_ = ST["s10"] + .05 + (k + 1) * T10; thud(tl_, .34, 72); place(burst(.2, 1200, 5500, 20), tl_, .1)
    for k in range(5): place(bp(rng.standard_normal(int(.5 * SR)), 2500, 7000) * np.hanning(int(.5 * SR)) * .03, ST["s10"] + .2 + k * .5, 1.0)
    tsed = wtime(4, "sed")                                                                           # sed: respiración áspera
    for k in range(3): place(bp(rng.standard_normal(int(.9 * SR)), 900, 3800) * np.hanning(int(.9 * SR)) ** 1.3 * .10, tsed - .2 + k * 1.0, 1.0)
    growl(ST["s11"] + .3, 2.2, .1, 58)
    ting(ST["s12"] + .6, 900, .05); place(bp(rng.standard_normal(int(1.5 * SR)), 1500, 5000) * np.hanning(int(1.5 * SR)) * .03, ST["s12"] + .4, 1.0)
    steps(ST["s12"], ST["s12"] + DUR["s12"], .7, .1); steps(ST["s13"], ST["s13"] + DUR["s13"], .38, .12)                      # arrieros / leñador
    for k in range(int(DUR["s13"] / .38)): thud(ST["s13"] + .05 + k * .38, .07, 120, .12)                                      # cascos de la mula
    ting(ST["s14"] + .3, 1760, .13); ting(ST["s14"] + .75, 2093, .08); place(burst(.5, 800, 3500, 14), ST["s14"] + 1.1, .09)    # anillo que se agrieta
    # ---------- el silbido largo
    ts = wtime(6, "silb")
    whistle(ts - .1, 2.8, 1250, 1750, .17, .55)
    whistle(ST["s16"] + .1, 1.6, 1500, 1900, .11, .65); whistle(ST["s16"] + .7, 1.5, 1120, 1450, .10, .7); whistle(ST["s16"] + 1.2, 1.4, 1650, 2000, .08, .7)
    heart(ST["s16"] + .3, ST["s17"] + .3, .9, .6, .06, .14)
    # ---------- ella aparece
    for k, f in enumerate((660, 880, 990, 1320, 1760)): ting(ST["s17"] + .4 + k * .22, f, .07)                                  # destello cristalino
    steps(ST["s20"], ST["s20"] + DUR["s20"], .7, .1); steps(ST["s21"] + .1, ST["s21"] + DUR["s21"], .7, .1)
    for k in range(6): creak(ST["s21"] + .3 + k * .55 + rng.uniform(0, .15), .7, .1)                                           # guaduas que se cierran
    heart(ST["s21"] + .5, ST["s22"] + DUR["s22"] * .6, 1.0, .5, .12, .46)
    tvuelta = wtime(9, "vuelt") - 1.0                                                                                          # «se da la vuelta»
    riser(tvuelta - .4, 1.2, .16); boom(tvuelta + 1.1, .4, .9)
    # ---------- transformación y monstruo
    tt23 = ST["s23"] + .55
    riser(ST["s23"] - .3, .85, .2); boom(tt23, .75, 1.6); place(burst(.7, 2500, 9000, 8), tt23, .2)
    for k in range(5): place(burst(.05, 1500, 7000, 60), tt23 - .1 + k * .07, .12)
    growl(tt23 + .2, 1.4, .24, 60); growl(ST["s24"] + .1, DUR["s24"], .3, 52); growl(ST["s25"] + .1, DUR["s25"], .34, 48); heart(ST["s24"], ST["s26"], .4, .32, .35, .5)
    T26 = (DUR["s26"] - .3) / 4
    for k in range(4): tl_ = ST["s26"] + (k + 1) * T26; thud(tl_, .18 + .17 * k, 66); place(burst(.22, 1000, 5000, 18), tl_, .05 + .05 * k)
    # ---------- amanecer
    for k in range(10): chirp(ST["s27"] + .2 + k * .27 + rng.uniform(0, .1), .05)
    for k in range(6): chirp(ST["s28"] + .2 + k * .5 + rng.uniform(0, .15), .035)
    for k in range(8): thud(ST["s28"] + .15 + k * .3 + .15, .05, 130, .1)                                                       # cada huella
    # ---------- minihistoria
    bell(ST["s29"] + .15, .6, 196); ting(ST["s29"] + .5, 1568, .08); ting(ST["s29"] + .75, 2093, .06)
    tiple(ST["s30"] + .1, ST["s33"] - .1, .5, .24, wet=.5, cut=3200, pat=(0, 2, 3, 2, 1, 3, 4, 3))
    steps(ST["s30"], ST["s30"] + DUR["s30"], .38, .1)
    for k in range(int(DUR["s30"] / .38)): thud(ST["s30"] + .05 + k * .38, .06, 120, .12)
    tw_ = wtime(12, "oy")                                                                                                       # la voz de la esposa
    for off, f0, f1 in ((0, 330, 392), (1.35, 349, 415)):
        n = int(1.0 * SR); tt = np.arange(n) / SR; f = f0 + (f1 - f0) * tt / 1.0
        ph = 2 * np.pi * np.cumsum(f + 6 * np.sin(2 * np.pi * 5 * tt)) / SR
        v = (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph)) * np.hanning(n) ** 1.2
        place(verb(bp(v, 500, 2600), 1.6, .6), tw_ + .1 + off, .12)
    growl(ST["s31"] + 1.2, 1.5, .05, 70)
    crackle_n = int(DUR["s32"] / .09)                                                                                           # fogón y vela
    for k in range(crackle_n):
        if rng.random() < .45: place(burst(.04, 1500, 7000, 80), ST["s32"] + k * .09 + rng.uniform(0, .05), .07 + .06 * rng.random())
    place(lp(rng.standard_normal(int(DUR["s32"] * SR)), 500, 1) * .05, ST["s32"], 1.0)
    heart(ST["s33"], ST["s33"] + DUR["s33"] + .3, .62, .5, .28, .4)                                                             # «No contestó»
    steps(ST["s34"], ST["s35"] + DUR["s35"] - .5, .17, .14); heart(ST["s34"], ST["s35"] - .2, .45, .32, .4, .5)                 # corre
    for k in range(5): place(bp(rng.standard_normal(int(.5 * SR)), 2500, 7000) * np.hanning(int(.5 * SR)) * .05, ST["s34"] + .2 + k * .55, 1.0)
    for k in range(3): creak(ST["s34"] + .4 + k * .8, .6, .09)
    for k, off in enumerate((1.0, 1.55, 2.3)): dog(ST["s35"] + off, .08, 380 + 40 * k)                                         # perros de la vereda
    # ---------- amanecer en casa y la huella
    for k in range(8): chirp(ST["s36"] + .2 + k * .34 + rng.uniform(0, .12), .045)
    for k in range(3):
        n = int(.2 * SR); tt = np.arange(n) / SR; place(np.sin(2 * np.pi * (520 + 120 * np.sin(2 * np.pi * 9 * tt)) * tt) * np.hanning(n) * .03 + burst(.2, 800, 3000, 20) * .05, ST["s36"] + .4 + k * .8, 1.0)   # gallinas
    growl(ST["s37"] + .3, DUR["s37"], .08, 56); riser(ST["s37"] + .2, DUR["s37"] - .4, .07)
    growl(ST["s38"] + .2, DUR["s38"], .12, 50); ting(ST["s38"] + .95, 1320, .07); ting(ST["s38"] + 1.5, 990, .06)
    boom(ST["s38"] + .9, .4, 1.4); heart(ST["s38"] + .3, ST["s39"], .75, .6, .16, .26)
    # ---------- cierre
    whistle(ST["s39"] + .5, 2.2, 1200, 1500, .09, .75)
    for k in range(4): ting(ST["s39"] + 1.0 + k * .55, 1240, .03)                                                               # anillos de voz
    for k in range(7): thud(ST["s40"] + .25 + k * .36, .12, 70 + 8 * k, .25); place(bp(rng.standard_normal(int(.3 * SR)), 2000, 6000) * np.hanning(int(.3 * SR)) * .03, ST["s40"] + .25 + k * .36, 1.0)
    growl(ST["s40"] + .3, DUR["s40"] - .6, .12, 54)
    for k, f in enumerate((440, 523, 659, 880)): ting(ST["s41"] + .3 + k * .45, f, .04)
    bell(ST["s42"] + .2, .45)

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
