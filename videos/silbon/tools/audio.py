"""Mezcla de audio sintetizada con numpy/scipy para «El Silbón» (ep. 6): voz + cama (pad menor, viento sobre el pasto de la llanura, grillos) y los
sonidos propios del episodio: SILBIDO humano sintético (glissando, vibrato, aire; `whistle`), huesos que chocan (`bones`), costal arrastrado (`drag`),
látigo, aullidos, relinchos, cascos al trote, maracas y arpa llanera en la minihistoria, ají que se vierte. Los tiempos de las escenas vienen de
build.py (ST, DUR) y las palabras de words.json (`wtime` por prefijo, `wk(l,k)` por índice de palabra).
Incluye el limitador automático de la cama (ep. 5): simula voz×0.92 + cama×0.78 y baja la cama hasta que el pico quede ≤ -1.2 dB."""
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
    rng = np.random.default_rng(55); N = int(END * SR); t = np.arange(N) / SR
    LINES = [v["text"] for v in json.load(open("tools/voice.json", encoding="utf-8"))]
    WORDS = json.load(open("tools/words.json", encoding="utf-8"))
    def wtime(l, w):                       # instante absoluto (s) de la palabra que empieza con w en la línea l
        for k, x in enumerate(LINES[l].split()):
            if x.lower().strip('.,…¿?').startswith(w): return starts[l] + WORDS[l][k][1]
        raise KeyError((l, w))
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
    CH = {"Am": [110.0, 220.0, 261.63, 329.63, 440.0], "Dm": [146.83, 220.0, 293.66, 349.23, 440.0],
          "E7": [164.81, 207.65, 246.94, 293.66, 329.63], "F": [174.61, 220.0, 261.63, 349.23, 440.0]}
    PROG = ["Am", "Dm", "E7", "Am"]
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
    def growl(at, dur, g=.22, f=62):
        n = int(dur * SR); tt = np.arange(n) / SR
        x = (np.sign(np.sin(2 * np.pi * f * tt)) * .5 + np.sin(2 * np.pi * f * 2 * tt) * .3) * (.6 + .4 * np.sin(2 * np.pi * 27 * tt))
        x = lp(x + .45 * bp(rng.standard_normal(n), 100, 900), 1300, 2) * np.hanning(n) ** .6
        place(x, at, g)
    def riser(at, dur, g=.18, lo=1500):
        n = int(dur * SR); tt = np.arange(n) / SR; place(hp(rng.standard_normal(n), lo) * (tt / dur) ** 3, at, g)
    def rumble(at, dur, g=.2, f0=40, f1=90):   # retumbo grave que sube
        n = int(dur * SR); tt = np.arange(n) / SR; f = f0 + (f1 - f0) * (tt / dur) ** 2
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * .7 + lp(rng.standard_normal(n), 160, 2) * .8
        place(x * np.minimum(1, tt / (dur * .5)) ** 1.5 * np.minimum(1, (dur - tt) / .2), at, g)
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
    def whisper(at, dur, g=.1):
        n = int(dur * SR); tt = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 1800, 7500) * (.5 + .5 * np.sin(2 * np.pi * 5.5 * tt)) ** 1.5 * np.hanning(n) ** 1.2
        place(verb(x, 1.2, .45), at, g)
    def murmur(a, b, g=.05, cut=2200):                # voces lejanas (sin palabras)
        n = int((b - a) * SR); env = np.clip(lp(np.abs(rng.standard_normal(n)), 3.5, 1) * 5, 0, 1)
        x = (bp(rng.standard_normal(n), 220, 900) * .8 + bp(rng.standard_normal(n), 1000, max(cut, 1300)) * .4) * env
        place(x * np.minimum(1, np.arange(n) / (SR * .5)) * np.minimum(1, (n - np.arange(n)) / (SR * .5)), a, g)
    # ---------- sonidos propios de El Silbón
    def whistle(at, dur, f0, f1, g=.1, wet=.5, vib=5.5, vd=.012, breath=.35, curve=1.0):
        # silbido humano: seno casi puro con glissando, vibrato leve que entra tarde, aire alrededor de la nota y entrada suave
        n = int(dur * SR); tt = np.arange(n) / SR; u = (tt / dur) ** curve
        f = (f0 + (f1 - f0) * u) * (1 + vd * np.sin(2 * np.pi * vib * tt) * np.minimum(1, tt / .25))
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.sin(ph) + .12 * np.sin(2 * ph) + bp(rng.standard_normal(n), 1500, 4200) * breath * .25
        x = x * np.minimum(1, tt / .06) * np.minimum(1, (dur - tt) / .12)
        place(verb(x, 1.6, wet) if wet else x, at, g)
    def bones(at, n=5, g=.12, spread=.09):         # huesos que chocan: golpecitos huecos con tono distinto
        tk = at
        for k in range(n):
            f = rng.uniform(650, 1250); m = int(.09 * SR); tt = np.arange(m) / SR
            x = (np.sin(2 * np.pi * f * tt) + .5 * np.sin(2 * np.pi * f * 2.3 * tt)) * np.exp(-tt * 55); b2 = burst(.03, 1500, 6000, 150); x[:len(b2)] += b2 * .5
            place(x, tk, g * rng.uniform(.6, 1.0)); tk += spread * rng.uniform(.6, 1.4)
    def whip(at, g=.3):                            # latigazo: silbido agudo corto + chasquido seco
        n = int(.12 * SR); tt = np.arange(n) / SR
        place(np.sin(2 * np.pi * (2400 + 3000 * tt / .12) * tt) * np.hanning(n) * .4, at - .1, g); place(burst(.12, 1500, 9000, 60) * 2.2, at, g)
    def howl(at, dur=1.8, f=430, g=.08):           # aullido de perro: sube, se sostiene y baja
        n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur
        f_ = f * (.8 + .45 * np.sin(np.pi * u) ** .8 - .15 * u) * (1 + .02 * np.sin(2 * np.pi * 6 * tt)); ph = 2 * np.pi * np.cumsum(f_) / SR
        x = lp((np.sin(ph) + .5 * np.sin(2 * ph) + .25 * np.sin(3 * ph)) * np.hanning(n) ** .6, 2500, 1)
        place(verb(x, 1.4, .4), at, g)
    def neigh(at, g=.1):                           # relincho: glissando con temblor y aire
        n = int(1.0 * SR); tt = np.arange(n) / SR; u = tt
        f = 700 + 900 * np.sin(np.pi * np.minimum(1, u * 1.3)) ** .7 - 350 * u; ph = 2 * np.pi * np.cumsum(f * (1 + .03 * np.sin(2 * np.pi * 38 * tt))) / SR
        x = lp((np.sin(ph) + .6 * np.sin(2 * ph) + .4 * np.sin(3 * ph)) + bp(rng.standard_normal(n), 600, 3000) * .5, 3800, 1) * np.hanning(n) ** .5
        place(verb(x, .9, .3), at, g)
    def hoof(at, g=.14):
        m = int(.1 * SR); tt = np.arange(m) / SR
        place(np.sin(2 * np.pi * 170 * tt) * np.exp(-tt * 38) + bp(rng.standard_normal(m), 900, 3500) * np.exp(-tt * 60) * .7, at, g)
    def trot(a, b, per, g=.14):                    # cascos: pares de golpes
        tt, k = a, 0
        while tt < b: hoof(tt + rng.uniform(0, .01), g * (1 if k % 2 == 0 else .75)); hoof(tt + per * .22, g * .55); tt += per; k += 1
    def maracas(a, b, per, g):                     # maracas del joropo (acento cada 3)
        tt, k = a, 0
        while tt < b:
            n = int(.05 * SR); place(hp(rng.standard_normal(n), 3500) * np.exp(-np.arange(n) / SR * 55), tt, g * (1.0 if k % 3 == 0 else .55)); tt += per; k += 1
    def drag(a, b, g=.07):                         # costal arrastrado sobre pasto seco
        n = int((b - a) * SR); tt = np.arange(n) / SR
        place(bp(rng.standard_normal(n), 180, 1600) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 1.3 * tt))) * np.minimum(1, tt / .3) * np.minimum(1, (b - a - tt) / .3), a, g)
    def tremble(a, b, g=.06):                      # caballo que tiembla: grave con temblor + aliento
        n = int((b - a) * SR); tt = np.arange(n) / SR
        place((np.sin(2 * np.pi * 92 * tt) * (.5 + .5 * np.sin(2 * np.pi * 14 * tt)) + bp(rng.standard_normal(n), 400, 1800) * .25) * np.minimum(1, tt / .3), a, g)
    def chop(at, g=.25):
        n = int(.35 * SR); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * (150 - 60 * tt / .35) * tt) * np.exp(-tt * 20) * .9; bb = lp(burst(.1, 200, 2200, 40), 2200); x[:len(bb)] += bb
        place(x, at, g); place(burst(.05, 1800, 7000, 90), at + .004, g * .35)
    def pour(a, b, g=.08):
        n = int((b - a) * SR); tt = np.arange(n) / SR
        place(bp(rng.standard_normal(n), 1400, 6000) * (.6 + .4 * np.sin(2 * np.pi * 23 * tt)) * np.minimum(1, tt / .2) * np.minimum(1, (b - a - tt) / .3), a, g)
    def candle(a, b, g=.04):
        tt = a
        while tt < b: place(burst(.03, 1500, 7000, 90), tt, g * rng.uniform(.3, 1.0)); tt += rng.exponential(.14)
    def leaves(a, b, g=.05, dens=14):
        tt = a
        while tt < b:
            n = int(rng.uniform(.04, .12) * SR); place(bp(rng.standard_normal(n), 2400, 8500) * np.hanning(n), tt, g * rng.uniform(.4, 1.0)); tt += rng.exponential(1 / dens)
    def wk(l, k): return starts[l] + WORDS[l][k][1]

    # ---------- voz
    voice = np.zeros(N)
    el = json.load(open("tools/el.json")); x, sr = sf.read(el["master"], dtype="float32"); x = x if x.ndim == 1 else x[:, 0]
    assert sr == SR, (sr, SR)
    a = int(el["offset"] * SR); b = min(N, a + len(x)); voice[a:b] += x[:b - a]
    voice = np.clip(voice * 0.95, -1, 1)
    sf.write("assets/audio/voice.wav", voice, SR, subtype="PCM_16")

    # ---------- cama: pad menor, viento sobre el pasto de la llanura, grillos y ranas
    out = np.zeros(N)
    chords = [(55.0, 110.0, 130.8, 164.8), (73.4, 110.0, 146.8, 174.6), (82.4, 123.5, 164.8, 207.7), (55.0, 110.0, 130.8, 164.8)]
    seg = 12.0; pad = np.zeros(N)
    for k, ch in enumerate(chords * int(END / (seg * 4) + 2)):
        a = k * seg
        if a >= END: break
        n = int(min(seg + 4, END - a) * SR); tt = np.arange(n) / SR
        e = np.minimum(1, tt / 4) * np.minimum(1, (seg + 4 - tt) / 4)
        v = sum(np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.17 * tt + f)) * (0.5 / (1 + j)) + 0.25 * np.sin(2 * np.pi * f * 2.003 * tt) for j, f in enumerate(ch))
        sl = slice(int(a * SR), int(a * SR) + n); pad[sl] += (v * e)[:len(pad[sl])]
    pad = lp(pad, 900, 2)
    out += pad * (0.05 + 0.04 * mask(["s04", "s08", "s09", "s12", "s16", "s18", "s19", "s20", "s21", "s26", "s27", "s31", "s39", "s40", "s41"], .8))
    wmod = (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    wind = bp(noise(), 120, 900, 2) * wmod
    out += wind * (0.06 + 0.07 * mask(["s01", "s02", "s05", "s06", "s07", "s13", "s16", "s17", "s18", "s20", "s21", "s26", "s34", "s39", "s41"], 1.5))
    out += hp(bp(noise(), 1200, 5000, 2), 1500) * wmod * 0.012 * mask(["s03", "s04", "s05", "s06", "s16", "s17", "s23"], 1.5)           # pasto que se roza
    cr_ids = ["s03", "s04", "s09", "s10", "s11", "s14", "s15", "s16", "s17", "s22", "s23", "s32", "s33", "s34", "s39", "s40", "s41", "s42"]
    gate = (np.sin(2 * np.pi * 38 * t) > 0.2) * (np.sin(2 * np.pi * 2.2 * t) > -0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.31 * t))
    cr = np.sin(2 * np.pi * 4300 * t) * lp(gate.astype(float), 120, 1) * 0.5 + np.sin(2 * np.pi * 5100 * t) * lp(np.roll(gate, 9000).astype(float), 120, 1) * 0.3
    out += cr * 0.03 * mask(cr_ids, 1.6)

    # ---------- gancho: un silbido lejano que se acerca
    whistle(wk(0, 3) + .5, 1.5, 1500, 1950, .04, .85, curve=.7)
    tya = wk(0, 10); riser(tya - .7, 1.0, .08, 900); whistle(tya + .1, 1.3, 1800, 1150, .06, .5); heart(tya, ST["s03"], .8, .65, .07, .12)
    # ---------- los llanos de Colombia y Venezuela
    for k in range(4): chirp(ST["s03"] + .3 + k * .7, .02)
    tsil = wk(1, 9); boom(tsil - .05, .4, 1.5); rumble(tsil - .3, 1.3, .08, 38, 64); whistle(tsil + .35, 1.4, 1250, 1750, .06, .6)
    # ---------- altísimo y flaco, arrastra el costal con los huesos del padre
    steps(ST["s05"], ST["s07"], .95, .07); drag(ST["s06"], ST["s07"] + .5, .08); bones(ST["s06"] + .5, 4, .06, .12)
    tos = wtime(3, "huesos"); bones(tos - .05, 6, .1, .08); creak(ST["s07"] + .3, .8, .06)
    tpa = wtime(3, "padre"); boom(tpa - .05, .3, 1.4); heart(ST["s08"], ST["s09"], .9, .75, .07, .1)
    # ---------- el origen: la asadura de venado, el padre, el machete
    for k in range(3): chirp(ST["s09"] + .3 + k * .8, .02)
    steps(ST["s11"] + .2, ST["s12"] - .1, .7, .07)
    tra = wtime(6, "rabia"); riser(tra - .2, 1.0, .1, 700); growl(tra, 1.2, .07, 50)
    tma = wtime(6, "mat"); riser(tma - .9, .9, .12, 800); chop(tma, .5); thud(tma, .5, 55, .6); boom(tma + .02, .5, 1.8)
    # ---------- el castigo: látigo, ají, dos perros
    taz = wtime(7, "azot"); whip(taz, .35); whip(taz + .7, .3)
    taj = wtime(7, "aj"); pour(taj + .1, taj + 1.3, .06); riser(taj - .1, .6, .06, 1500)
    tso = wtime(7, "solt")
    for k in range(7): dog(tso + .2 + k * .28, .09, float(rng.uniform(360, 520)))
    steps(tso + .1, ST["s16"] - .1, .18, .08)
    # ---------- vaga por la llanura condenado
    steps(ST["s16"], ST["s17"] + DUR["s17"], 1.0, .1); drag(ST["s16"] + .2, ST["s17"] + 1.2, .06); bones(ST["s17"] + .4, 5, .08, .15); bones(ST["s17"] + 1.5, 4, .07, .2)
    growl(wtime(8, "condenado"), 1.6, .08, 48)
    # ---------- el silbido sube y baja (el sonido-marca del episodio)
    tsu = wtime(9, "sube"); tba = wtime(9, "baja"); tla = wtime(9, "lamento")
    whistle(tsu - .1, 1.1, 1000, 2000, .09, .5); whistle(tba - .15, 1.4, 2000, 950, .09, .5); whistle(tla, 2.2, 1200, 1500, .06, .7, vib=4.5, vd=.03, curve=.6)
    leaves(ST["s18"], ST["s19"], .03, 9)
    # ---------- suena lejos / está cerca; suena cerca / está lejos
    whistle(wk(10, 2) + .1, 1.6, 1200, 1550, .035, .9); heart(ST["s20"] + 1.0, ST["s22"], .7, .5, .06, .16)
    whistle(wk(10, 9) + .15, 1.2, 1700, 1750, .12, .15); whistle(wk(10, 11) + .4, 1.4, 1500, 1750, .03, .9)
    # ---------- borrachos, mujeriegos y quien camina solo de noche
    ting(wk(11, 2) + .05, 2200, .06); murmur(ST["s22"], ST["s23"] + .3, .03, 1500); steps(ST["s22"] + .2, ST["s23"] + .3, .55, .09)
    creak(ST["s23"] + .2, .9, .05); steps(ST["s23"] + .3, ST["s24"] - .1, .7, .08); candle(ST["s23"], ST["s24"], .02)
    # ---------- primero los perros aúllan, luego los caballos se encabritan
    tau = wk(12, 3) - .2
    for off, f_ in ((0, 430), (.55, 470), (1.2, 400)): howl(tau + off, 1.7, f_, .08)
    tca = wk(12, 6); neigh(tca + .1, .1); neigh(wk(12, 8) - .2, .1)
    for k in range(6): hoof(wk(12, 8) + k * .17, .12)
    # ---------- el golpeteo seco de los huesos
    whistle(ST["s26"] + .1, 1.5, 1200, 1700, .05, .6); bones(wk(13, 6) - .05, 5, .12, .1); creak(ST["s27"] + .2, .9, .05); bones(wk(13, 10) - .05, 7, .14, .09)
    # ---------- solo teme al ají y a los perros
    whistle(ST["s28"] + .3, 1.2, 1700, 900, .05, .6); riser(wk(14, 8) - .5, .6, .08, 1200)
    for k in range(4): dog(wk(14, 12) - .1 + k * .3, .09, float(rng.uniform(380, 500)))
    whistle(ST["s30"] + .5, 1.6, 1300, 500, .06, .7)
    # ---------- MINIHISTORIA: arpa llanera + maracas; el farol
    bell(ST["s31"] + .1, .6, 196); ting(ST["s31"] + .5, 1568, .08); ting(ST["s31"] + .75, 2093, .06)
    tiple(ST["s32"] + .1, ST["s34"] - .05, .24, .22, wet=.5, cut=3200, pat=(0, 2, 3, 2, 1, 3, 4, 3)); maracas(ST["s32"] + .1, ST["s34"] - .05, .12, .05)
    for k in range(4): chirp(ST["s32"] + .3 + k * 1.0, .02)
    tiple(ST["s34"] - .05, ST["s35"] + .2, .26, .12, wet=.8, cut=1800); murmur(ST["s34"], ST["s35"] + .3, .025, 1500); trot(ST["s34"] + .1, ST["s35"] + .5, .42, .12)
    whistle(wk(16, 8) + .3, 1.6, 1400, 1850, .05, .9)
    tvs = wk(17, 4); whistle(tvs + .1, .9, 1300, 1800, .1, .25); whistle(tvs + 1.5, 1.1, 1800, 1300, .04, .9)
    tpr = wk(18, 3); hoof(tpr, .15); hoof(tpr + .2, .1); tremble(tpr + .3, ST["s38"] + .2, .06); heart(ST["s37"], ST["s39"], .6, .35, .1, .3)
    tsn = wk(18, 8); whistle(tsn - .05, 1.2, 1850, 1900, .14, .1, breath=.5); boom(wk(18, 9) - .05, .35, 1.2)
    # ---------- al amanecer, el caballo llega solo con un hueso tibio en la silla
    for k in range(12): chirp(ST["s39"] + .3 + k * .28 + rng.uniform(0, .1), .05)
    bell(ST["s39"] + .15, .3, 220); trot(ST["s39"] + .3, ST["s40"] - .1, .8, .09)
    bones(wtime(19, "hueso") - .05, 3, .12, .14); heart(ST["s40"], ST["s41"], .9, .8, .05, .08); whisper(wtime(19, "tibio") - .1, 1.0, .05)
    # ---------- cierre: ¿qué tan lejos está?
    whistle(ST["s41"] + .4, 1.8, 1400, 1900, .04, .9); whistle(wk(20, 9), 1.6, 1300, 1700, .05, .8)
    bell(ST["s42"] + .2, .45, 110); whistle(ST["s42"] + 1.2, 2.0, 1500, 1850, .07, .5, curve=.6); bones(ST["s42"] + 3.4, 3, .05, .35)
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
