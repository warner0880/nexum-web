"""Mezcla de audio sintetizada con numpy/scipy para «La Madremonte» (ep. 5): voz + cama (pad menor, viento entre hojas que se detiene, grillos, truenos
sin nubes con destello, bosque que cruje y se cierra, hachazos, árbol que cae, agua envenenada, musgo que crece, latidos, tiple cálido en la minihistoria,
velas, campana final). Los tiempos de las escenas vienen de build.py (ST, DUR) y las palabras de words.json.
NOVEDAD ep. 5: limitador automático de la cama (simula voz×0.92 + cama×0.78 y baja la cama hasta que el pico quede ≤ -1.2 dB)."""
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
    # ---------- sonidos propios de La Madremonte
    def thunder(at, g=.5, d=2.6):                      # trueno: chasquido seco + retumbo largo que rueda
        n = int(d * SR); tt = np.arange(n) / SR
        crack = burst(.35, 400, 6500, 9.0) * 1.6
        roll = lp(rng.standard_normal(n), 220, 2) * np.exp(-tt * 1.5) * (.6 + .4 * np.sin(2 * np.pi * 7 * tt)) * 1.6
        sub = np.sin(2 * np.pi * (44 + 16 * np.exp(-tt * 2)) * tt) * np.exp(-tt * 1.8) * .8
        x = roll + sub; x[:len(crack)] += crack
        place(verb(x, 1.8, .35), at, g)
    def chop(at, g=.25):                               # hachazo en madera: golpe seco + resonancia
        n = int(.35 * SR); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * (150 - 60 * tt / .35) * tt) * np.exp(-tt * 20) * .9; bb = lp(burst(.1, 200, 2200, 40), 2200); x[:len(bb)] += bb
        place(x, at, g); place(burst(.05, 1800, 7000, 90), at + .004, g * .35)
    def leaves(a, b, g=.05, dens=14):                  # hojas que se rozan
        tt = a
        while tt < b:
            n = int(rng.uniform(.04, .12) * SR); place(bp(rng.standard_normal(n), 2400, 8500) * np.hanning(n), tt, g * rng.uniform(.4, 1.0)); tt += rng.exponential(1 / dens)
    def groan(at, dur=1.1, g=.12, f=70):               # madera enorme que cruje y gime
        n = int(dur * SR); tt = np.arange(n) / SR
        x = (np.sign(np.sin(2 * np.pi * (f + 14 * np.sin(2 * np.pi * 1.7 * tt)) * tt)) * .5 + bp(rng.standard_normal(n), 120, 900) * .6) * (.6 + .4 * np.sin(2 * np.pi * 11 * tt))
        place(lp(x, 900, 2) * np.hanning(n) ** .8, at, g)
    def owl(at, g=.07):
        for k, off in enumerate((0, .55)):
            n = int(.4 * SR); tt = np.arange(n) / SR; f = 340 - 40 * k
            place((np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * f * 2 * tt)) * np.hanning(n) ** 1.5, at + off, g)
    def pour(a, b, g=.08):                             # chorro de líquido sobre agua
        n = int((b - a) * SR); tt = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 1400, 6000) * (.6 + .4 * np.sin(2 * np.pi * 23 * tt)) * np.minimum(1, tt / .2) * np.minimum(1, (b - a - tt) / .3)
        place(x, a, g)
    def bubble(at, g=.05):
        n = int(.12 * SR); tt = np.arange(n) / SR; place(np.sin(2 * np.pi * (500 + 1400 * tt / .12) * tt) * np.exp(-tt * 30), at, g)
    def mossgrow(a, b, g=.07):                         # musgo que crece: roce suave que se hincha + zumbido grave
        n = int((b - a) * SR); tt = np.arange(n) / SR
        env = np.minimum(1, tt / ((b - a) * .7)) ** 1.5 * np.minimum(1, (b - a - tt) / .25)
        x = hp(rng.standard_normal(n), 2600) * (.4 + .6 * np.abs(np.sin(2 * np.pi * 6 * tt))) * env * .8 + np.sin(2 * np.pi * 48 * tt) * env * .5
        place(x, a, g)
    def wood_fall(at, g=.3):                           # árbol que cae: crujido, silbido de ramas, impacto
        for k in range(5): place(burst(.06, 600, 4500, 60), at + k * .07 + rng.uniform(0, .02), g * .5)
        n = int(.8 * SR); place(bp(rng.standard_normal(n), 300, 3500) * np.linspace(0, 1, n) ** 2 * np.hanning(n * 2)[n:] ** .2, at, g * .5)
        thud(at + .8, g * 1.2, 55, .5); rumble(at + .8, 1.0, g * .5, 40, 30); place(burst(.5, 300, 2500, 8), at + .8, g * .6)
    def candle(a, b, g=.04):
        tt = a
        while tt < b: place(burst(.03, 1500, 7000, 90), tt, g * rng.uniform(.3, 1.0)); tt += rng.exponential(.14)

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
    out += pad * (0.05 + 0.04 * mask(["s04", "s08", "s10", "s16", "s19", "s20", "s21", "s22", "s23", "s26", "s27", "s39", "s40", "s41"], .8))
    # viento entre hojas: sopla en el gancho y SE DETIENE del todo con «se detiene» (silencio antes del trueno)
    t_stop = wtime(6, "detiene"); t_thu = wtime(6, "trueno"); t_back = wtime(7, "caminos")
    wmod = (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    wenv = np.ones(N); i0, i1 = int(t_stop * SR), int((t_back + 1.0) * SR)
    wenv[i0:i1] = 0.0; wenv[i0 - int(.6 * SR):i0] = np.linspace(1, 0, int(.6 * SR)); wenv[i1:i1 + int(1.5 * SR)] = np.linspace(0, 1, int(1.5 * SR))
    wind = bp(noise(), 120, 900, 2) * wmod * wenv
    out += wind * (0.05 + 0.08 * mask(["s01", "s02", "s05", "s10", "s11", "s12", "s13", "s14", "s17", "s18", "s21", "s22", "s23", "s24", "s34", "s40", "s41"], 1.5))
    # grillos (noche tranquila: se callan junto con el viento)
    cr_ids = ["s03", "s04", "s05", "s09", "s11", "s13", "s17", "s18", "s29", "s30", "s31", "s36", "s40"]
    gate = (np.sin(2 * np.pi * 38 * t) > 0.2) * (np.sin(2 * np.pi * 2.2 * t) > -0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.31 * t))
    cr = np.sin(2 * np.pi * 4300 * t) * lp(gate.astype(float), 120, 1) * 0.5 + np.sin(2 * np.pi * 5100 * t) * lp(np.roll(gate, 9000).astype(float), 120, 1) * 0.3
    out += cr * 0.03 * mask(cr_ids, 1.6) * wenv
    # lluvia fina en la tormenta de la minihistoria (s33)
    out += hp(noise(), 2500) * 0.035 * mask(["s33"], .3)

    # ---------- gancho: los pájaros se callan, truena sin nubes
    t_call = wtime(0, "callan")
    for k in range(9):
        tt_ = ST["s01"] + .3 + k * .33 + rng.uniform(0, .1)
        if tt_ < t_call + .3: chirp(tt_, .05)
    riser(wtime(0, "truena") - .5, .6, .1, 900); thunder(wtime(0, "truena") - .05, .55, 2.4)
    # ---------- el monte: Antioquia, Caldas y el Valle
    for k in range(5): chirp(ST["s03"] + .3 + k * .6, .025)
    tmm = wtime(1, "madremonte"); boom(tmm - .05, .45, 1.6); rumble(tmm - .4, 1.4, .1, 38, 70); heart(tmm, ST["s05"], .9, .8, .08, .08)
    # ---------- la mujer gigante: roce de hojas, bejucos y ojos
    leaves(ST["s05"], ST["s07"], .05, 10); groan(ST["s05"] + .6, 1.4, .09, 62)
    tmg = wtime(2, "musgo"); mossgrow(tmg - .2, ST["s07"], .06); leaves(ST["s06"], ST["s07"], .07, 18)
    leaves(ST["s07"], ST["s08"], .06, 13); whisper(wtime(3, "bejucos") - .2, 1.4, .06); heart(ST["s07"], ST["s09"], .9, .75, .08, .11)
    growl(wtime(3, "ojos"), 1.6, .08, 52); owl(ST["s09"] + .4, .05); owl(ST["s09"] + 2.6, .04)
    tdu = wtime(4, "dueña"); boom(tdu, .35, 1.4); rumble(tdu, 1.6, .1, 45, 75)
    tpe = wtime(4, "perdona"); growl(tpe - .1, 1.6, .16, 50); riser(tpe - .3, 1.2, .08, 600)
    # ---------- a quién busca
    steps(ST["s11"] + .3, ST["s11"] + DUR["s11"] - .2, .75, .06); heart(ST["s11"], ST["s12"], .8, .7, .06, .1)
    tta = wtime(5, "tala")
    for k in range(3): chop(tta + .25 + k * .9 + .2, .26)
    leaves(ST["s12"], ST["s13"], .04, 10)
    tpo = wtime(5, "envenena"); pour(tpo + .1, tpo + 2.4, .08)
    for k in range(6): bubble(tpo + .9 + k * .35 + rng.uniform(0, .1), .04)
    out_idx = ST["s13"]; place(np.sin(2 * np.pi * 82 * np.arange(int(2.5 * SR)) / SR) * np.hanning(int(2.5 * SR)) * .06, tpo, 1.0)
    # ---------- primero el viento se detiene, luego el trueno
    leaves(ST["s14"], t_stop, .06, 22)                       # hojas que se mueven... y se quedan quietas
    place(lp(rng.standard_normal(int(1.2 * SR)), 300, 1) * np.linspace(0, 1, int(1.2 * SR)) ** 2 * .05, t_stop, 1.0)    # presión de silencio
    heart(t_stop, ST["s16"], 1.0, .72, .06, .12)
    riser(t_thu - .6, .55, .12, 800); thunder(t_thu - .05, .6, 2.6)
    # ---------- los árboles se cierran
    t_cl = wtime(7, "cierran")
    groan(t_cl - .3, 1.6, .15, 60); groan(t_cl + .5, 1.4, .13, 74); rumble(ST["s16"] + .5, DUR["s16"] - .6, .1, 40, 60); leaves(ST["s16"], ST["s17"], .06, 18)
    boom(wtime(7, "desaparecen") - .1, .25, 1.0)
    # ---------- caminas, caminas…
    steps(ST["s17"] + .2, ST["s18"] + 1.5, .6, .09); heart(ST["s17"], ST["s19"], .8, .5, .08, .2)
    tmis = wtime(8, "mismo"); groan(tmis - .2, 1.2, .12, 64); riser(tmis - .1, 1.0, .08, 700)
    tve = wtime(9, "ves"); boom(tve - .1, .4, 1.4); whisper(tve - .5, 1.0, .08)
    # ---------- la ves
    growl(ST["s19"] + .8, 3.0, .14, 46); rumble(ST["s20"], DUR["s20"], .12, 38, 80); leaves(ST["s20"], ST["s21"], .07, 16); mossgrow(ST["s20"] + .3, ST["s21"], .05)
    heart(ST["s19"], ST["s21"] + 1.5, .55, .4, .14, .26); growl(ST["s21"] + .2, DUR["s21"], .1, 44)
    # ---------- «Este es mi monte»: el trueno habla
    for tf_ in (wtime(10, "trueno") - .1, wtime(10, "parece") + .55, wtime(10, "hablar") + .5): thunder(tf_ + .1, .5, 2.2)
    for wd, tag in (("este", .55), ("monte", .6)):
        tw_ = wtime(10, wd); thunder(tw_ - .05, tag, 2.4); rumble(tw_, 1.2, .12, 36, 70)
    # ---------- al amanecer
    bell(ST["s24"] + .15, .3, 220)
    for k in range(14): chirp(ST["s24"] + .3 + k * .3 + rng.uniform(0, .12), .05)
    for k in range(7): chirp(ST["s25"] + .2 + k * .5 + rng.uniform(0, .15), .035)
    for k in range(3): ting(wtime(11, "saber") + .1 + k * .35, float(rng.choice([1568, 1760, 2093])), .04)
    leaves(ST["s26"], ST["s27"], .02, 6); place(lp(rng.standard_normal(int(2.6 * SR)), 380, 1) * np.hanning(int(2.6 * SR)) * .05, ST["s26"], 1.0)
    tcir = wtime(13, "círc"); mossgrow(tcir - .2, ST["s28"], .08); heart(tcir, ST["s29"], .9, .7, .08, .12)
    # ---------- minihistoria (tiple de farol)
    bell(ST["s28"] + .15, .6, 196); ting(ST["s28"] + .5, 1568, .08); ting(ST["s28"] + .75, 2093, .06)
    tiple(ST["s29"] + .1, ST["s34"] - .1, .5, .24, wet=.5, cut=3200, pat=(0, 2, 3, 2, 1, 3, 4, 3))
    for k in range(4): chirp(ST["s29"] + .3 + k * 1.0, .02)
    candle(ST["s30"], ST["s30"] + DUR["s30"], .03)
    for k in range(3): chop(ST["s31"] + .35 + k * .5, .24)
    tf_ = ST["s32"] + .2; wood_fall(tf_, .3); leaves(tf_, tf_ + .9, .08, 30)
    thunder(ST["s33"] + .35, .6, 2.2); thunder(ST["s33"] + 1.35, .5, 2.2)
    steps(ST["s34"] + .1, ST["s35"] + .5, .3, .14); heart(ST["s34"], ST["s36"], .42, .3, .2, .35); leaves(ST["s34"], ST["s35"], .06, 24)
    tfall = wtime(16, "tocón") - .1 + .55
    thud(tfall, .3, 70, .3); thud(tfall + .2, .15, 90, .2); groan(ST["s35"] + .2, 1.2, .1, 58); whisper(ST["s35"] + .8, 1.0, .06)
    place(lp(rng.standard_normal(int(2.4 * SR)), 300, 1) * np.hanning(int(2.4 * SR)) * .05, ST["s36"], 1.0)
    for k in range(10): chirp(ST["s36"] + .3 + k * .3 + rng.uniform(0, .1), .04)
    murmur(ST["s36"] + .3, ST["s36"] + DUR["s36"], .03, 1500)
    tmu = wtime(17, "musgo"); mossgrow(tmu - .1, ST["s38"], .09); heart(tmu, ST["s39"], .9, .75, .08, .12)
    for k in range(int((DUR["s38"] - .3) / .22)): place(bp(rng.standard_normal(int(.14 * SR)), 900, 4500) * np.hanning(int(.14 * SR)), ST["s38"] + .15 + k * .22, .035)   # agua al frotar
    groan(ST["s38"] + 1.0, 1.4, .06, 66)
    tsu = wtime(18, "sube"); mossgrow(tsu - 1.0, ST["s40"] - .2, .1); riser(tsu - .3, 1.0, .08, 800); boom(tsu + .1, .3, 1.2)
    # ---------- cierre
    t_ent = wtime(19, "entres"); leaves(ST["s40"], ST["s41"], .05, 14); steps(ST["s40"] + .3, ST["s41"] + .3, .7, .06)
    wind_back = bp(noise(), 150, 900, 2) * 0.05 * mask(["s40"], .5); out += wind_back
    candle(ST["s41"], ST["s42"] + 1.0, .035); tpe2 = wtime(19, "pedirías"); whisper(tpe2 - .5, 1.2, .08); riser(tpe2 - .3, .8, .06, 800); boom(tpe2 + .1, .3, 1.4)
    bell(ST["s42"] + .2, .45, 110); ting(ST["s42"] + .5, 1568, .05)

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
