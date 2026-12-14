"""Mezcla de audio sintetizada con numpy/scipy para «El Sombrerón» (ep. 4): voz + cama (pad menor en La, viento, grillos, galope sobre empedrado
con chispas, cadenas de hierro, perros, cantina con vasos y dados, latidos, el sombrero que vuela y crece, amanecer con campana y pájaros,
tiple cálido en la minihistoria, cabello que se vuelve blanco, campana final).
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
    rng = np.random.default_rng(41); N = int(END * SR); t = np.arange(N) / SR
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
    # ---------- sonidos propios de El Sombrerón
    def hoof(at, g=.15, spark=False):                 # casco de hierro sobre empedrado: cuerpo grave + chasquido metálico
        n = int(.22 * SR); tt = np.arange(n) / SR
        place(np.sin(2 * np.pi * 92 * tt) * np.exp(-tt * 26), at, g * .9)
        place(lp(burst(.09, 70, 700, 55), 800), at, g); place(burst(.05, 2200, 7500, 110), at, g * .55)
        if spark:
            for k in range(3): place(burst(.03, 3000, 9500, 160), at + .01 + k * .022 + rng.uniform(0, .01), g * .35)
    def gallop(a, b, per=.5, g0=.15, g1=None, spark=False, ting_every=3):
        g1 = g0 if g1 is None else g1; tt, k = a, 0
        while tt < b - .05:
            g = g0 + (g1 - g0) * (tt - a) / max(.1, b - a)
            for i, off in enumerate((0, .125, .26)):
                if tt + off < b: hoof(tt + off + rng.uniform(0, .006), g * (1, .8, .92)[i], spark)
            if k % ting_every == 1: ting(tt + .03, float(rng.choice([2349, 2794, 3136])), g * .22)
            tt += per; k += 1
    def clink(at, g=.1, f=None):                      # eslabón de hierro
        f = f or rng.uniform(1900, 3400); n = int(.5 * SR); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 22) + .6 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 30) + .35 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt * 45)
        x[:int(.03 * SR)] += burst(.03, 2000, 9000, 120) * .7
        place(x, at, g)
    def chain(a, b, g=.1, dens=6.5):                  # cadena arrastrada: tintineo irregular + roce grave
        tt = a
        while tt < b:
            clink(tt, g * rng.uniform(.45, 1.0)); tt += rng.exponential(1 / dens) + .035
        n = int((b - a) * SR); env = np.clip(lp(np.abs(rng.standard_normal(n)), 8, 1) * 7, 0, 1) * np.hanning(n) ** .5
        place(bp(rng.standard_normal(n), 700, 3800) * env, a, g * .55)
    def paw(at, g=.06): place(burst(.05, 800, 5000, 90), at, g)
    def murmur(a, b, g=.05, cut=2200):                # voces de cantina (sin palabras)
        n = int((b - a) * SR); env = np.clip(lp(np.abs(rng.standard_normal(n)), 3.5, 1) * 5, 0, 1)
        x = (bp(rng.standard_normal(n), 220, 900) * .8 + bp(rng.standard_normal(n), 1000, max(cut, 1300)) * .4) * env
        place(x * np.minimum(1, np.arange(n) / (SR * .5)) * np.minimum(1, (n - np.arange(n)) / (SR * .5)), a, g)
    def glass(at, g=.08):
        ting(at, float(rng.choice([2093, 2637, 3136])), g); place(burst(.04, 1500, 6000, 90), at, g * .8)
    def dice(at, g=.1):                               # rodar de dados sobre madera y asentarse
        tt = at
        for k in range(14):
            place(burst(.03, 1800, 7500, 140), tt, g * (.4 + .6 * rng.random())); place(lp(burst(.05, 100, 800, 70), 700), tt, g * .5)
            tt += max(.035, .17 - k * .011) + rng.uniform(0, .02)
        for off in (.1, .24): thud(tt + off, g * .6, 130, .1)
    def coin(at, g=.06): ting(at, float(rng.choice([3136, 3520, 3951])), g)
    def whisper(at, dur, g=.1):
        n = int(dur * SR); tt = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 1800, 7500) * (.5 + .5 * np.sin(2 * np.pi * 5.5 * tt)) ** 1.5 * np.hanning(n) ** 1.2
        place(verb(x, 1.2, .45), at, g)
    def squelch(at, g=.1):
        n = int(.3 * SR); tt = np.arange(n) / SR
        place(lp(rng.standard_normal(n), 300, 2) * np.exp(-tt * 12) * 1.3 + np.sin(2 * np.pi * (170 - 90 * tt / .3) * tt) * np.exp(-tt * 14) * .5, at, g)
    def door(at, g=.22):                              # puerta pesada + pestillo
        thud(at, g * 1.6, 70, .35); creak(at - .5, .5, g * .5); ting(at + .08, 1500, g * .35); place(burst(.08, 1200, 5000, 40), at + .06, g * .4)
    def shimmer(at, dur, f0, f1, g=.1):               # destello que sube (el cabello se vuelve blanco)
        n = int(dur * SR); tt = np.arange(n) / SR; f = f0 + (f1 - f0) * (tt / dur) ** 1.5
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = (np.sin(ph) + .5 * np.sin(2.01 * ph) + .3 * np.sin(3.02 * ph)) * np.minimum(1, tt / (dur * .6)) * np.minimum(1, (dur - tt) / .12)
        place(verb(x, 1.8, .6), at, g)

    # ---------- voz
    voice = np.zeros(N)
    el = json.load(open("tools/el.json")); x, sr = sf.read(el["master"], dtype="float32"); x = x if x.ndim == 1 else x[:, 0]
    assert sr == SR, (sr, SR)
    a = int(el["offset"] * SR); b = min(N, a + len(x)); voice[a:b] += x[:b - a]
    voice = np.clip(voice * 0.95, -1, 1)
    sf.write("assets/audio/voice.wav", voice, SR, subtype="PCM_16")

    # ---------- cama
    out = np.zeros(N)
    chords = [(55.0, 110.0, 130.8, 164.8), (87.3, 130.8, 174.6, 220.0), (73.4, 110.0, 146.8, 174.6), (82.4, 123.5, 164.8, 207.7)]
    seg = 12.0; pad = np.zeros(N)
    for k, ch in enumerate(chords * int(END / (seg * 4) + 2)):
        a = k * seg
        if a >= END: break
        n = int(min(seg + 4, END - a) * SR); tt = np.arange(n) / SR
        e = np.minimum(1, tt / 4) * np.minimum(1, (seg + 4 - tt) / 4)
        v = sum(np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.17 * tt + f)) * (0.5 / (1 + j)) + 0.25 * np.sin(2 * np.pi * f * 2.003 * tt) for j, f in enumerate(ch))
        sl = slice(int(a * SR), int(a * SR) + n); pad[sl] += (v * e)[:len(pad[sl])]
    pad = lp(pad, 900, 2)
    out += pad * (0.05 + 0.03 * mask(["s08", "s14", "s15", "s20", "s21", "s22", "s24", "s26", "s38", "s40", "s41"], .8))
    # viento (más fuerte en los momentos de tensión)
    wind = bp(noise(), 120, 700, 2) * (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    out += wind * (0.04 + 0.08 * mask(["s01", "s08", "s14", "s15", "s21", "s22", "s24", "s34", "s38", "s40", "s41"], 1.5))
    # grillos de monte (solo noche tranquila: antes del jinete y en el pueblo)
    cr_ids = ["s01", "s03", "s04", "s13", "s14", "s30", "s31", "s37", "s42"]
    gate = (np.sin(2 * np.pi * 38 * t) > 0.2) * (np.sin(2 * np.pi * 2.2 * t) > -0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.31 * t))
    cr = np.sin(2 * np.pi * 4300 * t) * lp(gate.astype(float), 120, 1) * 0.5 + np.sin(2 * np.pi * 5100 * t) * lp(np.roll(gate, 9000).astype(float), 120, 1) * 0.3
    out += cr * 0.03 * mask(cr_ids, 1.6)

    # ---------- gancho: cascos y cadenas lejos, cada vez más cerca
    bell(.1, .45, 110)
    gallop(ST["s01"] + 1.2, ST["s03"] - .1, .56, .04, .16, ting_every=4)
    chain(ST["s01"] + 1.6, ST["s02"] + DUR["s02"], .06, 4.0); riser(ST["s02"] + .3, DUR["s02"] - .6, .08, 700)
    # ---------- el pueblo y la cantina
    for k in range(5): chirp(ST["s03"] + .3 + k * .5, .03)
    td = wtime(1, "cierr")
    door(td + .1); murmur(ST["s04"], td + .4, .05); murmur(td + .6, ST["s04"] + DUR["s04"] + .3, .035, 1600)      # cierran las cantinas; los borrachos salen
    for k, off in enumerate((.3, 1.1, 1.9)): glass(ST["s04"] + off, .05)
    # ---------- el jinete
    gallop(ST["s05"], ST["s06"] - .05, .5, .15, .18, spark=True, ting_every=2)
    tch = wtime(2, "chispas")
    gallop(ST["s06"], ST["s07"] - .05, .46, .2, .22, spark=True, ting_every=2); whoosh(tch - .2, .4, .12)
    gallop(ST["s07"], ST["s08"] + 1.0, .5, .15, .06, spark=False)
    growl(ST["s08"] + .1, DUR["s08"] - .1, .12, 52); riser(ST["s08"] + .3, DUR["s08"] - .6, .07, 500)
    # ---------- los perros y las cadenas
    T9 = DUR["s09"]
    tt_ = ST["s09"]
    while tt_ < ST["s09"] + T9 - .2: paw(tt_, .07); tt_ += .11
    for off in (.4, 1.3): growl(ST["s09"] + off, 1.0, .09, 90)
    dog(ST["s09"] + 1.6, .1, 360); chain(ST["s09"] + .2, ST["s10"] + DUR["s10"], .13, 7.5)
    for k in range(7): place(burst(.03, 3000, 9500, 160), ST["s10"] + .2 + k * .3 + rng.uniform(0, .05), .08)   # chispas de la cadena
    boom(ST["s11"] + .35, .5, 1.2); riser(ST["s11"] - .4, .6, .08, 900); bell(ST["s11"] + .35, .25, 110)               # título
    gallop(ST["s11"] + .2, ST["s11"] + DUR["s11"] * .55, .5, .06, .2, ting_every=3)
    gallop(ST["s11"] + DUR["s11"] * .55, ST["s12"] + .4, .5, .2, .05, ting_every=3)
    # ---------- a quién busca
    murmur(ST["s12"], ST["s12"] + DUR["s12"] + .3, .075, 2600)
    for k, off in enumerate((.5, 1.4, 2.6, 3.3)): glass(ST["s12"] + off, .06)
    dice(ST["s12"] + 1.9, .07); creak(ST["s12"] + 2.4, .6, .06)
    murmur(ST["s13"], ST["s13"] + DUR["s13"], .045, 1500)                                               # tras la ventana
    for off in (.6, 1.5): glass(ST["s13"] + off, .04)
    for k in range(4): place(bp(rng.standard_normal(int(.5 * SR)), 300, 1100) * np.hanning(int(.5 * SR)) * .02, ST["s14"] + .3 + k * .8, 1.0)   # hambre: lamento lejano
    # ---------- el galope y la voz
    tg = wtime(9, "galop")
    heart(ST["s15"] + .2, ST["s16"] + DUR["s16"], 1.0, .62, .08, .18)
    gallop(tg - .1, ST["s17"] - .1, .5, .05, .2, spark=True, ting_every=2)                                 # primero se oye el galope
    chain(ST["s16"] + .3, ST["s17"], .09, 6.0)
    tp = wtime(10, "pong")
    boom(tp - .1, .45, 1.4); rumble(ST["s17"], DUR["s17"] + .3, .12, 40, 70)                                # «¿Me lo pongo?»
    whisper(tp - .25, .9, .06)
    gallop(ST["s17"] + .3, ST["s20"] - .05, .42, .2, .28, spark=True, ting_every=2)
    heart(ST["s17"], ST["s19"], .55, .36, .22, .4)
    steps(ST["s18"], ST["s19"] + .6, .2, .18)                                                              # corre
    tv = wtime(11, "vuel")
    whoosh(tv - .1, .6, .32); thud(tv + .5, .25, 80); riser(tv - .2, .7, .12, 900)                         # el sombrero vuela…
    tc2 = wtime(11, "crec")
    rumble(tc2 - .2, ST["s21"] - tc2 + .5, .3, 35, 110); growl(tc2, 1.6, .12, 48)                          # …y empieza a crecer
    tcub = wtime(12, "cubr")
    boom(tcub, .6, 2.0); rumble(tcub + .2, 1.2, .14, 60, 30); heart(tcub + .4, ST["s22"] + 1.4, .7, .9, .18, .06)   # te cubre entero
    growl(ST["s22"] + .6, 1.6, .16, 55); dog(ST["s22"] + 1.9, .08, 350)
    # ---------- amanecer
    bell(ST["s23"] + .2, .4, 220); bell(ST["s23"] + 2.0, .3, 220)
    for k in range(10): chirp(ST["s23"] + .4 + k * .33 + rng.uniform(0, .1), .05)
    for k in range(6): chirp(ST["s24"] + .2 + k * .55 + rng.uniform(0, .15), .035)
    steps(ST["s24"] + .3, ST["s24"] + DUR["s24"] - .5, .55, .08)
    glass(ST["s25"] + .6, .09); place(lp(rng.standard_normal(int(.6 * SR)), 900, 1) * np.hanning(int(.6 * SR)) * .06, ST["s25"] + .5, 1.0)      # empuja botella y vaso
    n_c = int(DUR["s26"] / .09)
    for k in range(n_c):
        if rng.random() < .4: place(burst(.04, 1500, 7000, 80), ST["s26"] + k * .09 + rng.uniform(0, .05), .05 + .05 * rng.random())          # vela
    for k in range(3): squelch(ST["s27"] + .3 + k * .7, .08)
    t_cas, t_per = wtime(16, "casc"), wtime(16, "perr")
    for k in range(4): thud(t_cas + .25 + k * .18 - .25, .16, 120, .12)
    for k in range(5): paw(t_per + k * .1, .08)
    # ---------- minihistoria
    bell(ST["s29"] + .15, .6, 196); ting(ST["s29"] + .5, 1568, .08); ting(ST["s29"] + .75, 2093, .06)
    tiple(ST["s30"] + .1, ST["s34"] - .1, .5, .24, wet=.5, cut=3200, pat=(0, 2, 3, 2, 1, 3, 4, 3))
    for k in range(4): chirp(ST["s30"] + .3 + k * 1.1, .02)
    murmur(ST["s31"], ST["s31"] + DUR["s31"] + .3, .045, 1800)
    for k in range(4): coin(ST["s31"] + .3 + k * .45, .05)
    steps(ST["s31"] + .2, ST["s31"] + DUR["s31"], .5, .07)
    td17 = wtime(17, "dados")
    dice(td17 - .2, .12); coin(ST["s32"] + 1.0, .07); coin(ST["s32"] + 1.2, .06); coin(ST["s32"] + 1.45, .06)
    dice(ST["s32"] + DUR["s32"] - 1.4, .1)
    door(ST["s33"] + .25, .16); steps(ST["s33"] + .6, ST["s33"] + DUR["s33"], .42, .1)
    tcad = wtime(19, "caden")
    chain(tcad - .3, ST["s35"] + DUR["s35"], .12, 6.5); heart(ST["s34"], ST["s36"] + DUR["s36"], .6, .42, .14, .4)      # en la esquina oyó cadenas
    tp2 = wtime(19, "pong")
    whisper(tp2 - 1.0, 1.2, .1); growl(ST["s35"] + .8, 1.8, .1, 50)
    boom(tp2 - .05, .4, 1.4); rumble(ST["s36"] + .3, DUR["s36"], .1, 45, 80)                                     # «¿Me lo pongo?»
    steps(ST["s37"], ST["s37"] + DUR["s37"] - .3, .5, .08); creak(ST["s37"] + DUR["s37"] - 1.4, .8, .08); thud(ST["s37"] + DUR["s37"] - .6, .22, 75)
    growl(ST["s38"] + .2, DUR["s38"], .08, 48); heart(ST["s38"] + .2, ST["s39"] + .5, .85, .6, .1, .2)         # bolsillos vacíos
    tpe, tbl = wtime(20, "pelo"), wtime(20, "blanc")
    shimmer(tpe, tbl - tpe + .3, 700, 3600, .09); whoosh(tbl, .5, .22); boom(tbl, .5, 1.6); ting(tbl + .1, 3136, .08)  # el pelo se vuelve blanco
    # ---------- cierre
    gallop(ST["s40"] + .2, ST["s41"] + DUR["s41"] * .4, .5, .04, .14, ting_every=3)
    chain(ST["s40"] + .3, ST["s41"] + DUR["s41"] - .4, .07, 4.5)
    rumble(ST["s40"] + 1.2, DUR["s40"] - 1.0, .12, 40, 75)                                                   # la copa del sombrero asciende
    riser(ST["s41"] + .3, DUR["s41"] - .5, .1, 700); heart(ST["s41"], ST["s41"] + DUR["s41"], .7, .6, .1, .16)
    bell(ST["s42"] + .2, .45, 110); ting(ST["s42"] + .5, 1568, .05)

    # ---------- ducking: la cama baja cuando habla la voz
    ve = lp(np.abs(voice), 7, 1); ve = ve / (np.percentile(ve, 98) + 1e-9)
    duck = 1 - 0.5 * np.clip(ve * 1.6, 0, 1)
    out = out * duck
    out = np.tanh(out * 1.8) * 0.66
    out = np.convolve(out, np.hanning(9) / np.hanning(9).sum(), "same")
    fade_in = np.minimum(1, t / 2.0); fade_out = np.minimum(1, (END - t) / 2.8)
    out *= fade_in * fade_out
    sf.write("assets/audio/bed.wav", out.astype(np.float32), SR, subtype="PCM_16")
    print("audio ok: voice peak", float(np.max(np.abs(voice))), "bed peak", float(np.max(np.abs(out))))
