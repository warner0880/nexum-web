"""Mezcla de audio sintetizada con numpy/scipy para «El Cura sin Cabeza» (ep. 8): voz + cama (pad menor, viento, grillos, lluvia) y los sonidos propios del episodio:
la CAMPANA sintética (`campana`: parciales inarmónicos de bronce + golpe de badajo + reverb), PASOS sobre piedra con eco de callejón (`stone_step(s)`), tormenta
(`thunder`, `rain`), candado (`lock_click` + `ting`), monedas, vela que se sopla (`blow`), jadeo (`gasp`), burbujas de chisme (`pop`), murmullos y susurros.
Los tiempos de las escenas vienen de build.py (ST, DUR) y las palabras de words.json (`wk(l,k)` = instante de la palabra k de la línea l).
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
    rng = np.random.default_rng(77); N = int(END * SR); t = np.arange(N) / SR
    WORDS = json.load(open("tools/words.json", encoding="utf-8"))
    def noise(): return rng.standard_normal(N)
    def mask(ids, fade=1.2):
        m = np.zeros(N)
        for sid in ids:
            if sid in ST: a = int(ST[sid] * SR); b = min(N, int((ST[sid] + DUR[sid]) * SR)); m[a:b] = 1
        return np.clip(lp(m, 1 / fade, 1), 0, 1)
    def window(a, b, fade=.25):            # 1 entre a y b (s), con bordes suaves
        m = np.zeros(N); m[int(max(0, a) * SR):min(N, int(b * SR))] = 1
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
          "E7": [164.81, 207.65, 246.94, 293.66, 329.63], "F": [174.61, 220.0, 261.63, 349.23, 440.0], "C": [130.81, 196.0, 261.63, 329.63, 392.0]}
    PROG = ["Am", "F", "C", "E7"]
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
    def leaves(a, b, g=.05, dens=14):
        tt = a
        while tt < b:
            n = int(rng.uniform(.04, .12) * SR); place(bp(rng.standard_normal(n), 2400, 8500) * np.hanning(n), tt, g * rng.uniform(.4, 1.0)); tt += rng.exponential(1 / dens)
    def wk(l, k): return starts[l] + WORDS[l][k][1]

    # ---------- sonidos propios de El Cura sin Cabeza
    def campana(at, g=.5, f=170, dur=4.8, wet=.5):          # campana de iglesia: bronce con parciales inarmónicos que decaen a distinto ritmo + golpe de badajo
        n = int(dur * SR); tt = np.arange(n) / SR; x = np.zeros(n)
        for r, a, dc in ((.5, .55, .55), (1, 1.0, .9), (1.2, .6, 1.2), (1.5, .45, 1.5), (2, .55, 1.9), (2.5, .28, 2.4), (3, .22, 3.0), (4.05, .14, 4.2)):
            x += a * np.sin(2 * np.pi * f * r * tt + .3 * np.sin(2 * np.pi * .7 * tt)) * np.exp(-tt * dc * .8)
            x += a * .5 * np.sin(2 * np.pi * f * r * 1.004 * tt) * np.exp(-tt * dc * .8)      # batido: la campana «vibra»
        c = burst(.06, 700, 5200, 55) * 2.4; x[:len(c)] += c
        x *= np.minimum(1, tt / .003)
        place(verb(x, 1.8, wet), at, g * .22)
    def toll(times, g=.5, f=170, wet=.5, fall=.9):          # varios campanazos seguidos (cada uno un poco más suave)
        for k, tm in enumerate(times): campana(tm, g * fall ** k, f, 4.8, wet)
    def stone_step(at, g=.14):                              # bota sobre piedra: golpe sordo + clic de suela + eco de callejón
        n = int(.2 * SR); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * (150 - 60 * tt / .2) * tt) * np.exp(-tt * 38) * .9 + lp(burst(.2, 80, 600, 30), 700) * .9
        c = burst(.03, 1800, 6500, 160) * .9; x[:len(c)] += c
        place(x, at, g); place(lp(x, 2600, 1), at + .19, g * .4); place(lp(x, 1800, 1), at + .37, g * .18)
    def stone_steps(a, b, per, g0=.12, g1=None):
        g1 = g0 if g1 is None else g1; tt, k = a, 0
        while tt < b:
            stone_step(tt + rng.uniform(0, .015), (g0 + (g1 - g0) * (tt - a) / max(.1, b - a)) * (1 if k % 2 == 0 else .85)); tt += per; k += 1
    def thunder(at, g=.5, d=3.2):                           # trueno: chasquido seco + retumbo que rueda
        n = int(d * SR); tt = np.arange(n) / SR
        crack = hp(rng.standard_normal(n), 900) * np.exp(-tt * 14) * (tt < .5)
        env = np.exp(-tt / 1.4) * (.6 + .4 * np.sin(2 * np.pi * 3.7 * tt + 1.3) ** 2)
        rum = lp(rng.standard_normal(n), 140, 2) * env * 3 + lp(rng.standard_normal(n), 380, 2) * env * .9
        place(crack * .9 + rum, at, g)
    def rain(a, b, g=.06):                                  # lluvia: ruido agudo con leve oleaje
        n = int((b - a) * SR); tt = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 2000, 9000) * (.8 + .2 * np.sin(2 * np.pi * .4 * tt)) + lp(rng.standard_normal(n), 600, 1) * .25
        place(x * np.minimum(1, tt / .8) * np.minimum(1, (n / SR - tt) / .8), a, g)
    def coins(at, g=.07, k=6):                              # monedas que tintinean (la bolsa del traidor)
        for i in range(k):
            n = int(.18 * SR); tt = np.arange(n) / SR; f = rng.uniform(2300, 4300)
            place((np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 2.7 * tt)) * np.exp(-tt * 26), at + i * rng.uniform(.05, .11), g * rng.uniform(.5, 1))
    def blow(at, g=.12):                                    # soplo sobre una vela + siseo de la mecha
        n = int(.5 * SR); place(bp(rng.standard_normal(n), 500, 3500) * np.hanning(n) ** 1.3, at, g); hiss(at + .22, .6, g * .7)
    def gasp(at, g=.08):                                    # jadeo: inhalación brusca
        n = int(.3 * SR); tt = np.arange(n) / SR; place(bp(rng.standard_normal(n), 600, 3500) * (tt / .3) ** 1.5 * np.minimum(1, (.3 - tt) / .02), at, g)
    def pop(at, g=.05):                                     # burbuja de chisme que aparece
        n = int(.12 * SR); tt = np.arange(n) / SR; place(np.sin(2 * np.pi * (380 + 700 * tt / .12) * tt) * np.exp(-tt * 28), at, g)
    def glass(at, g=.2):                                    # cristal/barro que se rompe: estallido agudo + esquirlas
        place(burst(.5, 2500, 11000, 11) * 1.8, at, g)
        for k in range(7): ting(at + .03 + k * rng.uniform(.04, .09), float(rng.uniform(3400, 7200)), g * .12)
    def crack_(at, g=.25):                                  # el candado se rompe: chasquido metálico + golpe seco
        place(burst(.3, 400, 9000, 26) * 2, at, g); thud(at, g * .8, 70, .4); ting(at + .02, 2400, g * .3)
    def hiss(at, dur=.7, g=.1):                             # siseo que cae (mecha, sotana)
        n = int(dur * SR); tt = np.arange(n) / SR
        place(hp(rng.standard_normal(n), 2500) * np.exp(-tt * 5) * np.minimum(1, tt / .02) + bp(rng.standard_normal(n), 400, 1500) * np.exp(-tt * 9) * .5, at, g)
    def door_slam(at, g=.45):                               # puerta de madera que se cierra de golpe
        thud(at, g, 62, .5); place(lp(burst(.25, 150, 2800, 24), 2800) * 1.4, at, g * .7); creak(at - .22, .2, g * .15)
    def lock_click(at, g=.12):                              # candado/pestillo: dos clics metálicos
        for off, f in ((0, 3100), (.11, 2300)):
            n = int(.08 * SR); tt = np.arange(n) / SR
            x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 70) * .6; c = burst(.012, 2500, 9500, 420) * 2.2; x[:len(c)] += c
            place(x, at + off, g)
    def rooster(at, g=.1):                                  # gallo: «ki-ki-ri-kiii»
        tt0 = at
        for dur, f0, f1 in ((.18, 620, 940), (.14, 700, 1000), (.55, 820, 1120), (.38, 1000, 520)):
            n = int(dur * SR); tt = np.arange(n) / SR; f = (f0 + (f1 - f0) * (tt / dur)) * (1 + .018 * np.sin(2 * np.pi * 7 * tt)); ph = 2 * np.pi * np.cumsum(f) / SR
            x = lp(sum(np.sin(h * ph) / h ** .8 for h in (1, 2, 3, 4, 5)) + bp(rng.standard_normal(n), 1200, 3200) * .2, 3600, 2) * np.hanning(n) ** .5
            place(verb(x, .8, .25), tt0, g); tt0 += dur + .04
    def owl(at, g=.07):
        for off, dur in ((0, .35), (.7, .25), (1.05, .4)):
            n = int(dur * SR); tt = np.arange(n) / SR
            place(verb(np.sin(2 * np.pi * (380 - 40 * tt / dur) * tt) * np.hanning(n) ** .8, 1.1, .4), at + off, g)

    # ---------- voz
    voice = np.zeros(N)
    el = json.load(open("tools/el.json")); x, sr = sf.read(el["master"], dtype="float32"); x = x if x.ndim == 1 else x[:, 0]
    assert sr == SR, (sr, SR)
    a = int(el["offset"] * SR); b = min(N, a + len(x)); voice[a:b] += x[:b - a]
    voice = np.clip(voice * 0.95, -1, 1)
    sf.write("assets/audio/voice.wav", voice, SR, subtype="PCM_16")

    # ---------- cama: pad menor, viento, grillos y lluvia
    out = np.zeros(N)
    chords = [(55.0, 110.0, 130.8, 164.8), (43.7, 87.3, 130.8, 174.6), (65.4, 98.0, 130.8, 164.8), (41.2, 82.4, 123.5, 164.8)]
    seg = 12.0; pad = np.zeros(N)
    for k, ch in enumerate(chords * int(END / (seg * 4) + 2)):
        a = k * seg
        if a >= END: break
        n = int(min(seg + 4, END - a) * SR); tt = np.arange(n) / SR
        e = np.minimum(1, tt / 4) * np.minimum(1, (seg + 4 - tt) / 4)
        v = sum(np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.17 * tt + f)) * (0.5 / (1 + j)) + 0.25 * np.sin(2 * np.pi * f * 2.003 * tt) for j, f in enumerate(ch))
        sl = slice(int(a * SR), int(a * SR) + n); pad[sl] += (v * e)[:len(pad[sl])]
    pad = lp(pad, 900, 2)
    out += pad * (0.05 + 0.05 * mask(["s01", "s04", "s08", "s13", "s14", "s17", "s18", "s19", "s20", "s21", "s22", "s26", "s27", "s28", "s35", "s36", "s41"], .8))
    wmod = (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    wind = bp(noise(), 120, 900, 2) * wmod
    out += wind * (0.04 + 0.08 * mask(["s01", "s03", "s04", "s14", "s18", "s19", "s20", "s21", "s22", "s23", "s24", "s25", "s26", "s35", "s36", "s41"], 1.5))
    gate = (np.sin(2 * np.pi * 38 * t) > 0.2) * (np.sin(2 * np.pi * 2.2 * t) > -0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.31 * t))
    cr = np.sin(2 * np.pi * 4300 * t) * lp(gate.astype(float), 120, 1) * 0.5 + np.sin(2 * np.pi * 5100 * t) * lp(np.roll(gate, 9000).astype(float), 120, 1) * 0.3
    out += cr * 0.03 * mask(["s03", "s05", "s06", "s11", "s12", "s30", "s31", "s32", "s39"], 1.6)
    rain(ST["s13"] + 1.9, ST["s15"] + .6, .05)

    # ---------- gancho: la campana suena sola · «no salgas a ver» · el hombre cierra la puerta
    toll([ST["s01"] + 1.95, ST["s01"] + 3.05, ST["s01"] + 4.15], .55, 175, .5, .92)
    riser(wk(0, 7) - .2, 1.6, .08, 900)
    tc = wk(0, 14) - .08; creak(tc - .45, .4, .06); door_slam(tc, .4); lock_click(tc + .45, .1)
    heart(wk(0, 11) + .2, ST["s03"] + .2, .85, .7, .05, .08)
    # ---------- en los pueblos viejos de Colombia: noche, búho, perro y campana lejana
    owl(ST["s03"] + .3, .06); dog(ST["s03"] + 1.3, .06, 400); campana(ST["s03"] + .6, .14, 160, 4.0, .8)
    # ---------- el Cura sin Cabeza se acerca (se ve primero la sotana)
    stone_steps(ST["s04"] + .2, ST["s05"] + .2, .62, .07, .13); whisper(wk(1, 8) - .1, 1.4, .05); riser(wk(1, 10) - .6, .6, .1, 900); boom(wk(1, 10) - .05, .3, 1.4)
    # ---------- párroco muy querido (tiple tierno) · oía las confesiones · le contaban sus secretos
    tiple(ST["s05"] + .1, ST["s08"] - .1, .34, .13, wet=.55, cut=3200)
    campana(ST["s05"] + .2, .16, 196, 3.5, .7)
    for k in range(4): ting(ST["s05"] + .6 + k * .45, 2093 + 140 * k, .028)
    murmur(ST["s06"], ST["s07"], .03, 1400); creak(ST["s06"] + .3, .5, .04)
    whisper(wk(3, 5) - .2, 1.5, .08); murmur(ST["s07"], ST["s08"], .025, 1500)
    # ---------- seguros de que él los guardaría (candado) · pero tenía la lengua suelta
    tg = wk(3, 11) - .12; lock_click(tg, .16); ting(tg + .02, 1760, .05); thud(tg + .1, .1, 90, .2)
    tp = wk(4, 0) - .1; riser(tp - .7, .7, .1, 800); crack_(tp, .22); boom(tp + .02, .3, 1.2)
    for k in range(5): whoosh(ST["s09"] + .25 + k * .26, .12, .05)
    murmur(ST["s09"], ST["s10"], .035, 2200)
    # ---------- lo que oía en el confesionario lo repetía en las calles · los secretos corrían de casa en casa
    whisper(ST["s10"] + .3, 1.2, .06); murmur(ST["s10"], ST["s11"], .03, 1500)
    steps(ST["s11"] + .1, ST["s12"] - .1, .4, .07); whisper(ST["s11"] + .5, 1.3, .06); dog(ST["s11"] + 1.4, .05, 440)
    for k, off in enumerate((.5, 1.0, 1.55)): pop(ST["s12"] + off, .05); whoosh(ST["s12"] + off - .1, .25, .07)
    murmur(ST["s12"], ST["s13"] + .6, .04, 1800)
    # ---------- las familias se rompían: discusión sorda y el corazón que se parte
    tb = wk(6, 11) - .15; murmur(ST["s13"], tb, .05, 1800); riser(tb - .6, .6, .1, 700); glass(tb, .13); thud(tb, .25, 75, .4); boom(tb + .05, .3, 1.6)
    # ---------- tormenta · la campana sonó sola · amanece y lo hallan sin cabeza
    thunder(ST["s14"] + .5, .5, 3.4); thunder(ST["s14"] + 1.65, .55, 3.6)
    toll([wk(7, 5) - .05 + k * .9 for k in range(4)], .55, 165, .6, .95)
    rooster(ST["s15"] + .15, .08)
    for k in range(8): chirp(ST["s15"] + .4 + k * .3 + rng.uniform(0, .08), .035)
    steps(ST["s15"] + .2, ST["s16"] + .2, .22, .08); murmur(ST["s15"], ST["s16"] + .4, .05, 1800)
    gasp(ST["s16"] + .5, .07); murmur(ST["s16"], ST["s17"], .045, 1500); creak(ST["s16"] + .1, .5, .05)
    t17 = wk(7, 16) - .05; riser(t17 - .9, .9, .12, 800); heart(ST["s17"], ST["s18"] + .5, .8, .65, .06, .1); boom(t17, .4, 1.6); gasp(t17 + .2, .06)
    # ---------- nunca la encontraron · buscan con faroles
    whisper(wk(7, 18) - .05, 1.5, .06); campana(ST["s18"] + 1.3, .16, 150, 4.0, .8); steps(ST["s18"] + .3, ST["s19"], .8, .04); creak(ST["s18"] + .8, .5, .04)
    # ---------- camina por las calles empedradas, con su sotana negra, buscando su cabeza
    stone_steps(ST["s19"] + .1, ST["s21"] - .2, .78, .13); campana(ST["s19"] + .3, .2, 150, 4.2, .8); hiss(wk(8, 9) - .1, .9, .04)
    riser(wk(8, 11) - .4, .8, .08, 900); whisper(wk(8, 11), 1.6, .06); rumble(ST["s20"] + .5, 1.8, .08, 38, 60)
    # ---------- antes de verlo se oye la campana, y sus pasos sobre las piedras
    riser(ST["s21"] + .2, 1.0, .1, 800)
    toll([wk(9, 5) - .05 + k * .9 for k in range(3)], .5, 165, .7, .92); heart(ST["s21"] + .3, ST["s23"], .85, .6, .06, .13)
    stone_steps(wk(9, 9) - .05, ST["s23"] + .3, .6, .16, .2)
    # ---------- busca a los que hablan de más: al chismoso, al traidor
    murmur(ST["s23"], ST["s24"], .04, 2000); whisper(ST["s23"] + .4, 1.4, .06); stone_steps(ST["s23"] + .5, ST["s24"] + .2, .7, .06, .09)
    coins(wk(10, 9) + .1, .08, 7); stone_steps(ST["s24"] + .4, ST["s25"], .72, .1, .13)
    # ---------- no dice una palabra: solo pasos lentos · se detiene frente a la puerta, y espera
    stone_steps(ST["s25"] + .2, ST["s26"] + .8, .85, .12, .14); heart(ST["s25"] + .4, ST["s27"], 1.0, .8, .05, .08)
    stone_step(wk(11, 6) - .1, .14); creak(ST["s26"] + 1.8, .7, .04); riser(wk(11, 12) - .8, .9, .09, 800)
    # ---------- cuando suena la campana, adentro, en silencio: la familia oye · apagan la vela
    toll([wk(12, 3) - .15 + k * .9 for k in range(3)], .55, 170, .6, .92); gasp(wk(12, 3) + .1, .06); heart(ST["s27"] + .5, ST["s28"] + 1.2, .75, .6, .06, .1)
    tbl = wk(12, 12) + .1; blow(tbl, .13); heart(tbl + .6, ST["s29"] + .2, 1.0, .9, .05, .06)
    # ---------- MINIHISTORIA: tarjeta con farol, tiple ámbar, pueblo de Boyacá, la mujer que cuenta secretos
    campana(ST["s29"] + .1, .35, 196, 3.5, .6); ting(ST["s29"] + .45, 1568, .06); ting(ST["s29"] + .7, 2093, .05); creak(ST["s29"] + .25, .6, .03)
    tiple(ST["s30"] + .1, ST["s32"] - .05, .3, .16, wet=.45, cut=3200)
    for k in range(5): chirp(ST["s30"] + .3 + k * .5, .02)
    dog(ST["s30"] + 1.0, .05, 430); murmur(ST["s31"], ST["s32"], .035, 2200); whisper(wk(13, 12), 1.4, .06)
    for k, off in enumerate((.7, 1.1, 1.6)): pop(ST["s31"] + off, .04)
    # ---------- una noche, asomada a la ventana, en pleno chisme, sonó la campana
    tiple(ST["s32"] + .1, wk(14, 9) - .6, .28, .11, wet=.8, cut=1800); owl(ST["s32"] + .5, .05); creak(ST["s32"] + 1.1, .6, .04)
    tsb = wk(14, 9); riser(tsb - .8, .8, .12, 800); toll([tsb, tsb + .9], .55, 165, .6, .95); thud(tsb, .2, 70, .4); gasp(tsb + .15, .08)
    heart(tsb + .2, ST["s36"], .7, .45, .07, .17)
    # ---------- ella siguió hablando · los pasos se acercaron por la calle de piedra
    murmur(ST["s34"], ST["s35"], .05, 2200); tiple(ST["s34"] + .1, ST["s37"] - .1, .5, .08, wet=.8, cut=1800)
    stone_steps(wk(15, 5) - .1, wk(16, 1) - .05, .62, .08, .2)
    # ---------- se detuvieron frente a su puerta · nadie tocó · nadie habló
    stone_step(wk(16, 1) - .05, .18); riser(wk(16, 1) + .1, 1.2, .07, 900)
    ting(wk(16, 6) - .25, 1800, .03); gasp(wk(16, 8) - .15, .06)
    heart(ST["s37"], ST["s39"], .6, .5, .07, .1)
    # ---------- desde esa noche, la mujer no volvió a contar un solo secreto (amanecer amable, vecinos que hablan; ella calla)
    tiple(ST["s39"] + .2, ST["s40"] + .3, .6, .1, wet=.8, cut=2400); murmur(ST["s39"], ST["s40"], .035, 2200)
    for k in range(5): chirp(ST["s39"] + .4 + k * .5, .02)
    t40 = wk(17, 11) - .12 + .08; riser(t40 - .9, .9, .1, 900); lock_click(t40, .2); ting(t40 + .02, 1760, .06); thud(t40 + .1, .12, 85, .25)
    # ---------- y tú… ¿sabes guardar un secreto? el cura espera al fondo
    campana(ST["s41"] + .9, .24, 150, 4.2, .85); heart(ST["s41"], ST["s42"], .85, .6, .06, .13); whisper(wk(18, 1) - .05, 1.2, .05); riser(wk(18, 2) - .3, 1.4, .07, 900)
    # ---------- cierre: campana grave, tiple suave y el candado que se cierra
    campana(ST["s42"] + .2, .4, 110, 4.8, .6); tiple(ST["s42"] + .5, ST["s42"] + 1.6, .4, .1, wet=.7, cut=2600)
    lock_click(ST["s42"] + 1.85, .16); thud(ST["s42"] + 1.95, .12, 85, .25)
    # ---------- ducking: la cama baja cuando habla la voz
    ve = lp(np.abs(voice), 7, 1); ve = ve / (np.percentile(ve, 98) + 1e-9)
    duck = 1 - 0.5 * np.clip(ve * 1.6, 0, 1)
    out = out * duck
    # huecos de silencio dramático: «no dice una palabra» (s25), la vela soplada (s28), nadie tocó / nadie habló (s37–s38)
    out *= 1 - .4 * window(ST["s25"] + .3, ST["s26"] + .3, .3) - .55 * window(tbl, ST["s29"] + .4, .2) - .5 * window(ST["s37"] + .2, ST["s39"] - .1, .25)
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
