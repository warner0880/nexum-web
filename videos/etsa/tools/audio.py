"""Banda sonora sintetizada de Etsa (ep. 27, no terror): la selva es un coro; cada especie canta su frase en re mayor, las voces se apagan con cada soplo, vuelven por la misma caña, y al viejo le contesta un pájaro con la frase que él silbaba."""


import json, os
import numpy as np, soundfile as sf
from scipy.signal import butter, lfilter, fftconvolve

SR = 44100
def _b(x, kind, fc, order=2):
    b, a = butter(order, np.array(fc) / (SR / 2), kind); return lfilter(b, a, x)
def lp(x, fc, o=2): return _b(x, "low", fc, o)
def hp(x, fc, o=2): return _b(x, "high", fc, o)
def bp(x, lo, hi, o=2): return _b(x, "band", [lo, hi], o)


CANTOS, SILBOS, GOLPES, CANTO = [], [], [], {}      # los llena build.py: cada pico que se abre en la imagen suena aquí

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

    # ---------- sonidos reutilizados de la serie
    def gasp(at, g=.08):                                    # jadeo: inhalación brusca
        n = int(.3 * SR); tt = np.arange(n) / SR; place(bp(rng.standard_normal(n), 600, 3500) * (tt / .3) ** 1.5 * np.minimum(1, (.3 - tt) / .02), at, g)
    def pop(at, g=.05):                                     # burbuja de chisme que aparece
        n = int(.12 * SR); tt = np.arange(n) / SR; place(np.sin(2 * np.pi * (380 + 700 * tt / .12) * tt) * np.exp(-tt * 28), at, g)
    def glass(at, g=.2):                                    # cristal/barro que se rompe: estallido agudo + esquirlas
        place(burst(.5, 2500, 11000, 11) * 1.8, at, g)
        for k in range(7): ting(at + .03 + k * rng.uniform(.04, .09), float(rng.uniform(3400, 7200)), g * .12)
    def hiss(at, dur=.7, g=.1):                             # siseo que cae (mecha, sotana)
        n = int(dur * SR); tt = np.arange(n) / SR
        place(hp(rng.standard_normal(n), 2500) * np.exp(-tt * 5) * np.minimum(1, tt / .02) + bp(rng.standard_normal(n), 400, 1500) * np.exp(-tt * 9) * .5, at, g)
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

    # ---------- sonidos propios de El Hombre Caimán (agua, ciénaga, frascos, caimán)
    def lap(a, b, g=.05):                                   # agua que lame la orilla: ruido filtrado con oleaje lento
        n = int((b - a) * SR); tt = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 250, 1800) * (.55 + .45 * np.sin(2 * np.pi * .35 * tt + 1) ** 2) + lp(rng.standard_normal(n), 500, 1) * .3 * (.5 + .5 * np.sin(2 * np.pi * .23 * tt))
        place(x * np.minimum(1, tt / .6) * np.minimum(1, (n / SR - tt) / .6), a, g)
    def bubble(at, g=.05, f0=None):
        f0 = f0 or float(rng.uniform(300, 900)); n = int(.1 * SR); tt = np.arange(n) / SR
        place(np.sin(2 * np.pi * (f0 + f0 * 1.6 * tt / .1) * tt) * np.exp(-tt * 38), at, g)
    def bubbles(a, b, g=.05, dens=7):
        tt = a
        while tt < b: bubble(tt, g * rng.uniform(.5, 1.0)); tt += rng.exponential(1 / dens)
    def splash(at, g=.3, big=1.0):                          # chapoteo: golpe de agua + espuma + burbujas
        n = int(.9 * big * SR); tt = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 400, 5200) * np.exp(-tt * 7 / big) + lp(rng.standard_normal(n), 300, 2) * np.exp(-tt * 12) * 1.4
        place(x * np.minimum(1, tt / .004), at, g)
        for k in range(int(4 + 4 * big)): bubble(at + .06 + k * .06 + rng.uniform(0, .03), g * .25)
    def wake(a, b, g=.07):                                  # estela de un cuerpo que nada: ruido barrido
        n = int((b - a) * SR); tt = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 180, 1400) * (.5 + .5 * np.sin(2 * np.pi * .9 * tt) ** 2) + lp(rng.standard_normal(n), 220, 2) * .5
        place(x * np.minimum(1, tt / .5) * np.minimum(1, (n / SR - tt) / .5), a, g)
    def oar(at, g=.06):                                     # remo que entra en el agua
        splash(at, g, .4); creak(at - .1, .25, g * .35)
    def frog(at, g=.04, f=None):                            # sapo/rana: ronquido en pulsos
        f = f or float(rng.uniform(520, 940)); n = int(rng.uniform(.25, .45) * SR); tt = np.arange(n) / SR
        pulse = (np.sin(2 * np.pi * rng.uniform(26, 36) * tt) > -.1).astype(float)
        place(lp(np.sin(2 * np.pi * f * tt * (1 + .06 * np.sin(2 * np.pi * 9 * tt))) * pulse * np.hanning(n) ** .7, 2600, 1), at, g)
    def frogs(a, b, g=.035, dens=1.6):
        tt = a
        while tt < b: frog(tt, g * rng.uniform(.5, 1.0)); tt += rng.exponential(1 / dens)
    def mud_step(at, g=.1):                                 # bota en el barro: chof sordo + succión
        n = int(.22 * SR); tt = np.arange(n) / SR
        x = lp(burst(.22, 90, 700, 20), 650) * 1.0 + np.sin(2 * np.pi * (110 - 40 * tt / .22) * tt) * np.exp(-tt * 28) * .4
        place(x, at, g); place(burst(.12, 600, 2400, 40), at + .01, g * .35); place(burst(.15, 400, 1800, 18), at + .16, g * .25)
    def mud_steps(a, b, per, g0=.08, g1=None):
        g1 = g0 if g1 is None else g1; tt, k = a, 0
        while tt < b:
            mud_step(tt + rng.uniform(0, .015), (g0 + (g1 - g0) * (tt - a) / max(.1, b - a)) * (1 if k % 2 == 0 else .85)); tt += per; k += 1
    def drag(a, b, g=.06):                                  # arrastre de un cuerpo pesado por el barro (el caimán sube a la orilla)
        n = int((b - a) * SR); tt = np.arange(n) / SR
        x = (lp(rng.standard_normal(n), 520, 2) + .5 * bp(rng.standard_normal(n), 700, 2200)) * (.4 + .6 * np.sin(2 * np.pi * 1.5 * tt) ** 2)
        place(x * np.minimum(1, tt / .3) * np.minimum(1, (n / SR - tt) / .3), a, g)
    def spray(at, g=.12):                                   # el chorro de la poción: siseo + gotitas de cristal
        n = int(.7 * SR); tt = np.arange(n) / SR
        place(hp(rng.standard_normal(n), 3200) * np.exp(-tt * 5) * np.minimum(1, tt / .02) + bp(rng.standard_normal(n), 800, 2600) * np.exp(-tt * 9) * .4, at, g)
        for k in range(5): ting(at + .05 + k * rng.uniform(.04, .09), float(rng.uniform(2600, 5200)), g * .18)
    def shimmer(at, dur=1.4, g=.09):                        # magia de transformación: campanitas que suben + siseo
        for k in range(9):
            f = 700 * 2 ** (k / 3.2); ting(at + k * dur / 9, f, g * (.5 + .5 * k / 9))
        riser(at, dur, g * 1.2, 1200)
    def roar(at, g=.35, d=1.5):                             # rugido del caimán enorme: gruñido grave + soplido áspero
        growl(at, d, g, 58); growl(at + .05, d * .8, g * .6, 83)
        n = int(d * SR); tt = np.arange(n) / SR; place(bp(rng.standard_normal(n), 300, 2400) * np.hanning(n) ** .7 * (.6 + .4 * np.sin(2 * np.pi * 14 * tt)), at, g * .35)
    def gulp(at, g=.1):                                     # trago: glissando grave corto + clic de garganta
        n = int(.16 * SR); tt = np.arange(n) / SR
        place(np.sin(2 * np.pi * (230 - 140 * tt / .16) * tt) * np.exp(-tt * 14), at, g); place(burst(.02, 1200, 4500, 150), at + .02, g * .5)
    def sniff(at, g=.07):                                   # olfateo: inhalación corta
        n = int(.28 * SR); tt = np.arange(n) / SR
        place(bp(rng.standard_normal(n), 700, 3200) * (tt / .28) ** 1.3 * np.minimum(1, (.28 - tt) / .03), at, g)
    def cork(at, g=.25):                                    # el corcho sale del frasco: «pop» hueco + siseo
        n = int(.18 * SR); tt = np.arange(n) / SR
        place(np.sin(2 * np.pi * (420 + 520 * tt / .18) * tt) * np.exp(-tt * 24), at, g); place(lp(burst(.06, 300, 2500, 60), 2500) * .8, at, g); hiss(at + .03, .6, g * .45); ting(at + .02, 1568, g * .25)
    def cork_in(at, g=.2):                                  # el corcho vuelve a entrar: golpe seco + tintineo
        thud(at, g * .8, 150, .15); place(lp(burst(.05, 300, 3000, 70), 3000) * .8, at, g * .5); ting(at + .02, 1319, g * .3)
    def bones(at, k=6, g=.05):                              # huesos y colmillos del collar del brujo que chocan
        for i in range(k):
            n = int(.05 * SR); tt = np.arange(n) / SR; f = rng.uniform(1400, 3600)
            tb = at + i * rng.uniform(.04, .1); gg = g * rng.uniform(.5, 1)
            place(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 90), tb, gg); place(burst(.015, 2000, 7000, 200), tb, gg)
    def crackle(a, b, g=.035, dens=11):                     # fuego de vela/hoguera
        tt = a
        while tt < b: place(burst(rng.uniform(.01, .04), 1500, 7500, 160) * 1.6, tt, g * rng.uniform(.3, 1.0)); tt += rng.exponential(1 / dens)
    def birds(a, b, g=.03, dens=3.0):                       # pájaros de amanecer
        tt = a
        while tt < b: chirp(tt, g * rng.uniform(.5, 1.0)); tt += rng.exponential(1 / dens)
    def zap(at, g=.2):                                      # golpe mágico: boom + brillo
        boom(at, g * 1.4, 1.2); ting(at + .01, 2093, g * .3); ting(at + .02, 3136, g * .2)

    # ---------- sonidos propios de La Marquesita (ganado, palomas, comején, agua que nace, oro)
    def moo(at, g=.12, f0=105, d=1.3, wet=0.0):             # mugido: armónicos con formante, sube y baja, vibrato lento y aire
        n = int(d * SR); tt = np.arange(n) / SR; u = tt / d
        f = f0 * (1 + .24 * np.sin(np.pi * u) ** 1.2 - .08 * u) * (1 + .012 * np.sin(2 * np.pi * 6.2 * tt)); ph = 2 * np.pi * np.cumsum(f) / SR
        w = sum(np.sin(h * ph) / h ** .75 for h in range(1, 10))
        x = lp(w, 1500, 2) * .8 + bp(w, 380, 780) * .9 + bp(rng.standard_normal(n), 200, 1200) * .12
        x = x * np.hanning(n) ** .55 * np.minimum(1, tt / .06)
        place(verb(x, 1.6, wet) if wet else x, at, g)
    def snort(at, g=.06):                                   # resoplido de res: golpe de aire grave
        n = int(.28 * SR); tt = np.arange(n) / SR
        place(bp(rng.standard_normal(n), 140, 1000) * np.exp(-tt * 9) * np.minimum(1, tt / .015) + hp(rng.standard_normal(n), 2200) * np.exp(-tt * 30) * .25, at, g)
    def stampede(a, b, g=.09, per0=.2, per1=None):          # galope de un hato: tríadas de cascos sordos y polvo
        per1 = per0 if per1 is None else per1; tt = a
        while tt < b:
            gg = g * (.45 + .55 * min(1, (tt - a) / 1.0))
            for off, k in ((0, 1.0), (.055, .6), (.115, .8)):
                thud(tt + off + rng.uniform(0, .012), gg * k * rng.uniform(.6, 1.0), float(rng.uniform(58, 98)), .22)
            tt += per0 + (per1 - per0) * (tt - a) / max(.1, b - a)
        n = int((b - a) * SR); place(lp(rng.standard_normal(n), 260, 2) * np.minimum(1, np.arange(n) / (SR * .8)) * np.minimum(1, (n - np.arange(n)) / (SR * .6)), a, g * .55)
    def wings(at, dur=1.2, g=.05):                          # aleteo de bandada de palomas
        n = int(dur * SR); tt = np.arange(n) / SR
        flap = lp((np.sin(2 * np.pi * 10 * tt) > .2).astype(float) + .6 * (np.sin(2 * np.pi * 13 * tt + 1) > .3), 70, 1)
        x = bp(rng.standard_normal(n), 1200, 6500) * flap + lp(rng.standard_normal(n), 500, 1) * .25 * flap
        place(x * np.hanning(n) ** .8, at, g)
    def coo(at, g=.04):                                     # arrullo de paloma: tres notas suaves
        for off, f in ((0, 420), (.18, 380), (.36, 340)):
            n = int(.2 * SR); tt = np.arange(n) / SR; place(np.sin(2 * np.pi * (f + 30 * np.sin(2 * np.pi * 18 * tt)) * tt) * np.hanning(n), at + off, g)
    def whoosh2(at, d=.35, g=.2, f=(300, 3500)):            # silbido de una patada: barrido de aire
        n = int(d * SR); tt = np.arange(n) / SR
        place(bp(rng.standard_normal(n), f[0], f[1]) * np.sin(np.pi * tt / d) ** 1.4, at, g)
    def termites(a, b, g=.05, dens=46):                     # comején: miles de patitas, crujido seco y fino
        tt = a
        while tt < b:
            place(hp(rng.standard_normal(int(rng.uniform(.006, .02) * SR)), 3200) * 1.5, tt, g * rng.uniform(.3, 1.0)); tt += rng.exponential(1 / dens)
        n = int((b - a) * SR); place(bp(rng.standard_normal(n), 4000, 9000) * np.minimum(1, np.arange(n) / (SR * .5)) * np.minimum(1, (n - np.arange(n)) / (SR * .5)) * .35, a, g * .6)
    def water_form(a, b, g=.12):                            # agua que nace: ruido que se abre en agudos, sube y se asienta
        n = int((b - a) * SR); tt = np.arange(n) / SR; u = tt / (b - a); z = rng.standard_normal(n)
        x = lp(z, 380, 2) * (.4 + u) + bp(z, 400, 2500) * u ** 1.6 + hp(z, 2500) * u ** 3 * .45
        place(x * np.sin(np.pi * np.minimum(1, u * .9 + .05)) ** .8, a, g)
        for k in range(14): bubble(a + (b - a) * (.25 + .7 * k / 14), g * .3)
    def underwater(a, b, g=.06):                            # ambiente bajo el agua: murmullo sordo
        n = int((b - a) * SR); tt = np.arange(n) / SR
        x = lp(rng.standard_normal(n), 320, 2) * (.7 + .3 * np.sin(2 * np.pi * .25 * tt)) + lp(rng.standard_normal(n), 120, 2) * .6
        place(x * np.minimum(1, tt / .5) * np.minimum(1, (n / SR - tt) / .5), a, g)
    def coins(at, k=4, g=.07):                              # monedas de oro que chocan
        for i in range(k):
            n = int(.4 * SR); tt = np.arange(n) / SR; f = float(rng.uniform(2300, 5200))
            x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 13) + .5 * np.sin(2 * np.pi * f * 2.7 * tt) * np.exp(-tt * 26)
            place(x, at + i * float(rng.uniform(.03, .09)), g * float(rng.uniform(.5, 1.0)))
    def sand(a, b, g=.03):                                  # arena que cae por el reloj: siseo fino constante
        n = int((b - a) * SR); tt = np.arange(n) / SR
        place(hp(rng.standard_normal(n), 3000) * (.7 + .3 * np.sin(2 * np.pi * 7 * tt)) * np.minimum(1, tt / .3) * np.minimum(1, (n / SR - tt) / .3), a, g)
    def rustle(at, dur=.5, g=.05):                          # tela que roza (la mano al bolsillo)
        n = int(dur * SR); tt = np.arange(n) / SR
        place(bp(rng.standard_normal(n), 1500, 5200) * (.5 + .5 * np.sin(2 * np.pi * 11 * tt) ** 2) * np.hanning(n), at, g)
    def toll(at, g=.1, f=98):                               # campana grave y lejana (último golpe del reloj)
        n = int(5 * SR); tt = np.arange(n) / SR
        x = (np.sin(2 * np.pi * f * tt) + .6 * np.sin(2 * np.pi * f * 2.4 * tt) + .35 * np.sin(2 * np.pi * f * 4.1 * tt)) * np.exp(-tt * .9)
        place(verb(x, 1.8, .4), at, g)


    # ---------- voz
    voice = np.zeros(N)
    el = json.load(open("tools/el.json")); x, sr = sf.read(el["master"], dtype="float32"); x = x if x.ndim == 1 else x[:, 0]
    assert sr == SR, (sr, SR)
    a = int(el["offset"] * SR); b = min(N, a + len(x)); voice[a:b] += x[:b - a]
    voice = np.clip(voice * 0.95, -1, 1)
    sf.write("assets/audio/voice.wav", voice, SR, subtype="PCM_16")


    # ---------- sonidos reutilizados de la serie (puerta, llave, aullido, metal)
    def door_slam(at, g=.45):                      # puerta que se cierra de golpe: golpe de madera + crujido corto
        thud(at, g, 62, .5); place(lp(burst(.25, 150, 2800, 24), 2800) * 1.4, at, g * .7); creak(at - .22, .2, g * .15)
    def lock_click(at, g=.12):                     # pestillo/llave: dos clics metálicos
        for off, f in ((0, 3100), (.11, 2300)):
            n = int(.08 * SR); tt = np.arange(n) / SR
            x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 70) * .6; c = burst(.012, 2500, 9500, 420) * 2.2; x[:len(c)] += c
            place(x, at + off, g)
    def key_turn(at, dur=.45, g=.1):               # llave que gira en la cerradura: roce metálico en pulsos
        n = int(dur * SR); tt = np.arange(n) / SR
        place(bp(rng.standard_normal(n), 1500, 5200) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 26 * tt))) * np.minimum(1, tt / .05) * np.minimum(1, (dur - tt) / .08), at, g)
    def howl(at, dur=1.8, f=430, g=.08):           # aullido de perro: sube, se sostiene y baja
        n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur
        f_ = f * (.8 + .45 * np.sin(np.pi * u) ** .8 - .15 * u) * (1 + .02 * np.sin(2 * np.pi * 6 * tt)); ph = 2 * np.pi * np.cumsum(f_) / SR
        x = lp((np.sin(ph) + .5 * np.sin(2 * ph) + .25 * np.sin(3 * ph)) * np.hanning(n) ** .6, 2500, 1)
        place(verb(x, 1.4, .4), at, g)
    def clank(at, g=.09):                          # metal que choca (el machete que cae)
        n = int(.5 * SR); tt = np.arange(n) / SR; f = float(rng.uniform(1500, 2400))
        x = sum(np.sin(2 * np.pi * f * m_ * tt) * np.exp(-tt * (14 + 9 * j)) for j, m_ in enumerate((1.0, 2.76, 5.4)))
        place(x, at, g); place(hp(burst(.03, 2500, 9000, 120), 2000), at, g * .8)

    # ---------- sonidos propios de La Sayona
    def scream(at, dur=1.6, g=.2, f0=620, f1=1450, wet=.5, rough=.35):   # GRITO de mujer: armónicos con formantes, glissando que sube, vibrato irregular y aspereza
        n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur
        f = (f0 + (f1 - f0) * np.minimum(1, u * 2.2) ** .7 - 170 * np.maximum(0, u - .7) / .3) * (1 + .018 * np.sin(2 * np.pi * 6.3 * tt) + .012 * np.sin(2 * np.pi * 11.7 * tt + 1))
        f = f * (1 + .025 * lp(rng.standard_normal(n), 25, 1)); ph = 2 * np.pi * np.cumsum(f) / SR
        w = sum(np.sin(h * ph) / h ** .8 for h in range(1, 14))
        x = bp(w, 700, 1200) + bp(w, 1800, 3000) * .9 + bp(w, 3000, 4300) * .5 + lp(w, 600, 1) * .3
        x = x + bp(rng.standard_normal(n), 1500, 6500) * rough * (.5 + .5 * np.sin(2 * np.pi * 70 * tt))
        x = x / (np.max(np.abs(x)) + 1e-9)
        env = np.minimum(1, tt / .04) * np.minimum(1, (dur - tt) / (dur * .35)) * (.75 + .25 * np.sin(np.pi * np.minimum(1, u * 1.6)))
        x = np.tanh(x * env * 2.4) * .7
        place(verb(x, 1.9, wet) if wet else x, at, g)
    def wail(at, dur=2.4, g=.06, f=440):                    # lamento fantasmal de mujer: «ooh» lento con vibrato, aire y mucha reverb
        n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur
        fr = f * (1 + .06 * np.sin(np.pi * u) - .03 * u) * (1 + .012 * np.sin(2 * np.pi * 5.2 * tt)); ph = 2 * np.pi * np.cumsum(fr) / SR
        w = sum(np.sin(h * ph) / h ** 1.1 for h in range(1, 9))
        x = bp(w, 350, 1100) + bp(w, 1800, 2800) * .4 + bp(rng.standard_normal(n), 2000, 7000) * .12
        place(verb(x * np.hanning(n) ** 1.4, 2.2, .6), at, g)
    def pant(a, b, g=.06, per=.4):                          # jadeo de quien corre: respiraciones cortas
        tt = a
        while tt < b:
            n = int(.2 * SR); place(bp(rng.standard_normal(n), 500, 3500) * np.hanning(n) ** 1.2, tt, g * rng.uniform(.7, 1.0)); tt += per * rng.uniform(.9, 1.1)
    def slash(at, g=.2):                                    # tajo: silbido de aire + golpe carnoso
        whoosh2(at - .12, .16, g * .8, (700, 6000)); thud(at, g * .7, 120, .12); place(burst(.08, 300, 1800, 50), at, g * .4)
    def body_fall(at, g=.25):                               # cuerpo que cae sobre el pasto: golpe sordo + roce
        thud(at, g, 70, .3); place(lp(burst(.25, 200, 1600, 18), 1600), at, g * .5); rustle(at + .05, .4, g * .25)
    def fall_wind(a, b, g=.2):                              # viento de la caída por el acantilado: agudo que se vuelve grave
        n = int((b - a) * SR); tt = np.arange(n) / SR; u = tt / (b - a); z = rng.standard_normal(n)
        x = hp(z, 1400) * (1 - u) ** 1.3 * .8 + bp(z, 300, 1400) * (.5 + .5 * u) + lp(z, 220) * u * .8
        place(x * np.minimum(1, tt / .15) * np.minimum(1, (n / SR - tt) / .05), a, g)
    def gust(at, dur=2.0, g=.08):                           # ráfaga de viento del llano
        n = int(dur * SR); tt = np.arange(n) / SR
        place(bp(rng.standard_normal(n), 200, 1800) * np.hanning(n) ** 1.2 * (.7 + .3 * np.sin(2 * np.pi * 2.3 * tt)), at, g)
    def thorns(a, b, g=.05, dens=9):                        # espinas que crecen: crujidos secos y finos
        tt = a
        while tt < b:
            m = int(.03 * SR); place(bp(rng.standard_normal(m), 900, 4500) * np.hanning(m), tt, g * rng.uniform(.4, 1.0)); tt += rng.exponential(1 / dens)
    def scratch(at, k=4, g=.06):                            # uñas que arañan: roces secos y rápidos
        for i in range(k):
            m = int(.09 * SR); place(bp(rng.standard_normal(m), 2500, 8000) * np.hanning(m) ** .7, at + i * float(rng.uniform(.07, .13)), g * float(rng.uniform(.6, 1.0)))
    def cracks(at, g=.2, k=6):                              # grietas que se abren: chasquidos secos y agudos
        for i in range(k):
            place(burst(.12, 1800, 9000, 38) * 1.4, at + i * float(rng.uniform(.04, .1)), g * float(rng.uniform(.5, 1.0)))
        place(lp(burst(.5, 80, 600, 7), 600) * 1.6, at, g * .8)

    # ---------- sonidos propios de El Ánima Sola
    def candle_on(at, g=.06):                               # una vela que se enciende: chasquido de fósforo + soplido de llama
        place(burst(.05, 2000, 8000, 120) * 1.2, at, g); place(lp(burst(.5, 200, 1800, 5), 1800) * np.hanning(int(.5 * SR)), at + .03, g * .8); ting(at + .05, float(rng.choice([1319, 1568, 1760])), g * .45)
    def candle_out(at, g=.06):                              # una vela que se apaga: soplo corto + siseo de la mecha
        n = int(.3 * SR); place(bp(rng.standard_normal(n), 500, 3500) * np.hanning(n) ** 1.3, at, g * 1.2); hiss(at + .08, .6, g)
    def choir(at, dur=2.4, g=.08, f=196, wet=.5):          # «ah» de coro suave: armónicos con formantes, vibrato leve, ataque lento
        n = int(dur * SR); tt = np.arange(n) / SR
        ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 5.2 * tt + f))) / SR
        w = sum(np.sin(h * ph) / h ** .7 for h in range(1, 13))
        x = bp(w, 480, 1150) * .9 + bp(w, 1750, 3100) * .3 + lp(w, 380, 1) * .35
        x = x * np.minimum(1, tt / (dur * .4)) * np.minimum(1, (dur - tt) / (dur * .45))
        place(verb(x, 2.2, wet), at, g)
    def choir3(at, dur=2.6, g=.08, f=196, wet=.5):         # tres voces en acorde mayor (1, 5/4, 3/2)
        for m_, gg in ((1.0, 1.0), (1.25, .8), (1.5, .7)): choir(at + rng.uniform(0, .05), dur, g * gg, f * m_, wet)
    def fire_roar(a, b, g=.2):                              # rugido grave del fuego del purgatorio: oleaje de ruido grave + chasquidos
        n = int((b - a) * SR); tt = np.arange(n) / SR
        x = lp(rng.standard_normal(n), 420, 2) * (.55 + .45 * np.sin(2 * np.pi * .33 * tt + 1) ** 2) + bp(rng.standard_normal(n), 900, 3400) * .10 * (.5 + .5 * np.sin(2 * np.pi * 1.9 * tt)) ** 2
        place(x * np.minimum(1, tt / 1.0) * np.minimum(1, (n / SR - tt) / 1.0), a, g)
    def chain_rattle(at, k=5, g=.07, spread=1.0):           # cadenas que tintinean: clics metálicos agudos
        tt_ = at
        for i in range(k):
            n = int(.3 * SR); tt = np.arange(n) / SR; f = float(rng.uniform(1800, 3600))
            x = (np.sin(2 * np.pi * f * tt) + .6 * np.sin(2 * np.pi * f * 2.32 * tt)) * np.exp(-tt * (26 + 9 * (i % 3)))
            gg = g * float(rng.uniform(.5, 1.0)); place(x, tt_, gg); place(hp(burst(.02, 3000, 9000, 200), 2500) * .8, tt_, gg); tt_ += float(rng.uniform(.05, .13)) * spread
    def chain_drag(a, b, g=.07):                            # cadena pesada arrastrada por la piedra: roce grave + eslabones sueltos
        n = int((b - a) * SR); tt = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 200, 1800) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 7.5 * tt + 2 * np.sin(2 * np.pi * .8 * tt)))) * (.6 + .4 * np.sin(2 * np.pi * .6 * tt) ** 2)
        place(x * np.minimum(1, tt / .4) * np.minimum(1, (n / SR - tt) / .4), a, g)
        tc = a + .15
        while tc < b - .2: chain_rattle(tc, 3, g * .9, .6); tc += float(rng.uniform(.35, .7))
    def chain_break(at, g=.2):                              # cadena que se rompe: tirón metálico, eslabón que salta y vibración larga
        place(burst(.06, 1500, 9000, 70) * 2, at, g); clank(at + .01, g * .9); clank(at + .12, g * .6)
        n = int(1.4 * SR); tt = np.arange(n) / SR
        place(verb((np.sin(2 * np.pi * 1180 * tt) + .5 * np.sin(2 * np.pi * 2780 * tt) + .3 * np.sin(2 * np.pi * 4900 * tt)) * np.exp(-tt * 5), 1.0, .5), at, g * .35)
        place(lp(burst(.4, 60, 500, 9), 500) * 1.2, at, g * .6); chain_rattle(at + .3, 6, g * .4, 1.4)
    def hot_wind(at, dur=3.0, g=.08):                       # viento caliente que da vueltas: soplo medio con barrido circular y silbido hueco
        n = int(dur * SR); tt = np.arange(n) / SR; sw = .5 + .5 * np.sin(2 * np.pi * (.9 + .5 * tt / dur) * tt)
        x = bp(rng.standard_normal(n), 250, 1400, 2) * sw ** 1.3 + bp(rng.standard_normal(n), 1400, 4200) * .22 * (.5 + .5 * np.sin(2 * np.pi * .9 * tt + 2)) ** 2
        x = x + np.sin(2 * np.pi * np.cumsum(520 + 120 * np.sin(2 * np.pi * .7 * tt)) / SR) * .05 * sw ** 2
        place(x * np.hanning(n) ** .7, at, g)
    def dagger(at, g=.2):                                   # puñal que se clava: filo + golpe sordo + destello metálico
        place(hp(burst(.18, 2500, 9000, 24), 2000) * 1.1, at, g * .8); slash(at + .02, g * .9); thud(at + .1, g * .5, 70, .2); ting(at + .04, 2093, g * .3)
    def tick(a, b, per=.5, g=.05):                          # reloj: tic-tac seco
        tt, k = a, 0
        while tt < b:
            n = int(.03 * SR); place(bp(rng.standard_normal(n), 1800, 5200) * np.exp(-np.arange(n) / SR * 140), tt, g * (1 if k % 2 == 0 else .7)); tt += per; k += 1
    def sunrise(at, dur=2.2, g=.06):                        # alivio: barrido agudo suave + campanitas en cascada
        riser(at, dur * .7, g * 1.2, 1800)
        for k in range(8): ting(at + dur * .3 + k * .16, 880 * 2 ** (k / 4.0), g * (.4 + .6 * k / 8))
    def A(sid, l, k, off=0.0, mn=.05): return ST[sid] + max(mn, wk(l, k) + off - ST[sid])   # instante absoluto de una palabra, igual que T() de las escenas

    # ---------- sonidos propios de La Loca Luz Caraballo
    def hoof(at, g=.14):                                    # un casco sobre tierra seca
        m = int(.1 * SR); tt = np.arange(m) / SR
        place(np.sin(2 * np.pi * 170 * tt) * np.exp(-tt * 38) + bp(rng.standard_normal(m), 900, 3500) * np.exp(-tt * 60) * .7, at, g)
    def trot(a, b, per, g=.14, g1=None):                    # cascos: pares de golpes (g → g1 si se acerca o se aleja)
        g1 = g if g1 is None else g1; tt, k = a, 0
        while tt < b:
            gg = g + (g1 - g) * (tt - a) / max(.1, b - a)
            hoof(tt + rng.uniform(0, .01), gg * (1 if k % 2 == 0 else .75)); hoof(tt + per * .22, gg * .55); tt += per; k += 1
    def neigh(at, g=.1):                                    # relincho: glissando con temblor y aire
        n = int(1.0 * SR); tt = np.arange(n) / SR
        f = 700 + 900 * np.sin(np.pi * np.minimum(1, tt * 1.3)) ** .7 - 350 * tt; ph = 2 * np.pi * np.cumsum(f * (1 + .03 * np.sin(2 * np.pi * 38 * tt))) / SR
        x = lp((np.sin(ph) + .6 * np.sin(2 * ph) + .4 * np.sin(3 * ph)) + bp(rng.standard_normal(n), 600, 3000) * .5, 3800, 1) * np.hanning(n) ** .5
        place(verb(x, .9, .3), at, g)
    def march(a, b, per, g=.1, g1=None):                    # soldados que marchan: botas acompasadas + tintineo de equipo cada tres pasos
        g1 = g if g1 is None else g1; tt, k = a, 0
        while tt < b:
            gg = g + (g1 - g) * (tt - a) / max(.1, b - a)
            thud(tt + rng.uniform(0, .015), gg * (1 if k % 2 == 0 else .8), float(rng.uniform(80, 112)), .16); place(burst(.06, 600, 3000, 60), tt, gg * .35)
            if k % 3 == 0: clank(tt + .03, gg * .2)
            tt += per; k += 1
    def drum(at, g=.1):                                     # caja de guerra: parche seco + golpe grave corto
        n = int(.2 * SR); tt = np.arange(n) / SR
        place(bp(rng.standard_normal(n), 1500, 6000) * np.exp(-tt * 30) * .8 + np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 32) * .6, at, g)
    def drum_roll(a, b, g=.06, per=.055):                   # redoble que crece
        tt = a
        while tt < b: drum(tt + rng.uniform(0, .008), g * (.5 + .5 * (tt - a) / max(.1, b - a)) * rng.uniform(.6, 1.0)); tt += per
    def call(at, dur=1.3, g=.1, f=330):                     # una voz de mujer que llama entre la niebla: «¡ooh!» que cae, vibrato y mucha reverb
        n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur
        fr = f * (1.18 - .28 * u) * (1 + .014 * np.sin(2 * np.pi * 5.5 * tt)); ph = 2 * np.pi * np.cumsum(fr) / SR
        w = sum(np.sin(h * ph) / h ** 1.0 for h in range(1, 9))
        x = bp(w, 300, 1100) + bp(w, 1700, 2700) * .35 + bp(rng.standard_normal(n), 1800, 6500) * .1
        place(verb(x * np.hanning(n) ** .8, 2.0, .55), at, g)
    def quill(at, dur=1.4, g=.05):                          # pluma que escribe: rasguños cortos y rítmicos
        tt_ = at
        while tt_ < at + dur:
            m = int(rng.uniform(.04, .11) * SR); place(bp(rng.standard_normal(m), 2200, 7500) * np.hanning(m) ** .8, tt_, g * rng.uniform(.5, 1.0)); tt_ += rng.uniform(.07, .16)

    # ---------- sonidos propios de El Hachador Perdido
    def chop(at, g=.3, far=0.0):                            # hachazo en madera: golpe hueco + clic del filo; far (0-1) = lejano: más sordo, con reverb y eco entre los troncos
        n = int(.4 * SR); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * (190 - 60 * tt / .4) * tt) * np.exp(-tt * 24) * .9
        x += bp(rng.standard_normal(n), 600, 3800) * np.exp(-tt * 60) * 1.0
        x += np.sin(2 * np.pi * 540 * tt) * np.exp(-tt * 40) * .35 + np.sin(2 * np.pi * 890 * tt) * np.exp(-tt * 55) * .18
        m = int(.004 * SR); x[:m] *= np.linspace(0, 1, m)
        if far > 0:
            x = lp(x, 3000 - 2300 * far, 2) * (1 - .35 * far); x = verb(x, 1.3 + 1.4 * far, .3 + .5 * far)
            place(x, at + .03 * far, g)
            if far > .3:
                place(lp(x, 1500, 1) * .4, at + .43 * (1 + far), g * .6); place(lp(x, 1200, 1) * .22, at + .9 * (1 + far), g * .5)
        else: place(verb(x, .8, .18), at, g)
    def ember(at, dur=2.0, g=.05, f=88):                    # ojos de brasa: zumbido grave que crece + chasquidos de brasa
        n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur
        x = (np.sin(2 * np.pi * f * tt) + .6 * np.sin(2 * np.pi * f * 1.01 * tt) + .3 * np.sin(2 * np.pi * f * 2 * tt)) * np.minimum(1, u * 1.6) ** 1.5 * np.minimum(1, (1 - u) * 3)
        place(lp(x, 400, 2), at, g); crackle(at, at + dur, g * .5, 14)
    def crickets(a, b, g=.02):                              # grillos: dos coros con pulsos distintos
        n = int((b - a) * SR); tt = np.arange(n) / SR
        for fq, per, ph0 in ((4300, 13.0, 0.0), (4900, 17.0, 1.7)):
            gate = lp((np.sin(2 * np.pi * per * tt + ph0) > .35).astype(float), 90, 1) * (np.sin(2 * np.pi * .31 * tt + ph0) > -.2)
            place(np.sin(2 * np.pi * fq * tt) * gate * np.minimum(1, tt / .6) * np.minimum(1, (n / SR - tt) / .6), a, g)
    def woodknock(at, g=.15):                               # ataúd: golpe hueco de caja de madera con eco y un crujido
        thud(at, g, 70, .5); place(verb(lp(burst(.25, 120, 1600, 22), 1800), 1.0, .35), at, g * .8); creak(at - .1, .3, g * .25)
    def tree_creak(at, dur=1.4, g=.06):                     # quejido grave de un tronco enorme
        n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur
        place(bp(rng.standard_normal(n), 140, 720) * (.5 + .5 * np.sign(np.sin(2 * np.pi * (4 + 3 * u) * tt))) * np.hanning(n), at, g)

    # ---------- sonidos propios de El Tirano Aguirre (fuego fatuo, voz de ultratumba, látigo, sello, retrato que se agrieta, antorchas)
    def fatuo(a, b, g=.04, f=680):                          # la luz fría: zumbido agudo y limpio con vibrato lento + soplo de aire; entra y sale suave
        n = int((b - a) * SR); tt = np.arange(n) / SR
        fr = f * (1 + .012 * np.sin(2 * np.pi * .7 * tt) + .006 * np.sin(2 * np.pi * 2.3 * tt + 1))
        x = (np.sin(2 * np.pi * np.cumsum(fr) / SR) + .35 * np.sin(2 * np.pi * np.cumsum(fr * 2.01) / SR)) * (.6 + .4 * np.sin(2 * np.pi * .45 * tt) ** 2) * .5
        x = x + bp(rng.standard_normal(n), 2500, 8000) * .09 * (.5 + .5 * np.sin(2 * np.pi * .3 * tt + 2))
        place(x * np.minimum(1, tt / 1.0) * np.minimum(1, (n / SR - tt) / 1.0), a, g)
    def flare(at, g=.08):                                   # la luz se enciende de golpe: chispazo + campanita + soplo
        place(burst(.25, 1800, 9000, 14) * 1.2, at, g); ting(at + .02, 1760, g * .6); riser(at - .15, .2, g * .5, 2500)
    def ghost_voice(at, dur=2.2, g=.07, f=116):             # voz de ultratumba: «ooh» grave de hombre con formantes, aire y mucha reverb
        n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur
        fr = f * (1 + .02 * np.sin(2 * np.pi * 4.6 * tt) - .04 * u); ph = 2 * np.pi * np.cumsum(fr) / SR
        w = sum(np.sin(h * ph) / h ** .9 for h in range(1, 16))
        x = bp(w, 280, 800) + bp(w, 900, 1400) * .45 + bp(w, 2200, 3200) * .2 + bp(rng.standard_normal(n), 1800, 6500) * .1
        place(verb(x * np.hanning(n) ** 1.1, 2.4, .6), at, g)
    def whip(at, g=.2):                                     # látigo: silbido de aire + chasquido seco
        whoosh2(at - .1, .12, g * .5, (900, 5200)); place(hp(burst(.06, 2500, 10000, 90), 2000) * 1.6, at, g); place(lp(burst(.1, 200, 1500, 40), 1500), at, g * .35)
    def stamp(at, g=.12):                                   # sello de cera / golpe de tinta: golpe seco + roce de papel
        thud(at, g, 110, .18); rustle(at + .02, .25, g * .4)
    def paper_crack(at, g=.1):                              # el retrato del rey se agrieta: chasquidos finos + tintineo de cristal
        cracks(at, g, 4); ting(at + .05, 2637, g * .25)
    def torch(a, b, g=.04):                                 # antorchas: chasquidos de brea + llama que ruge bajo
        crackle(a, b, g, 16)
        n = int((b - a) * SR); tt = np.arange(n) / SR
        place(lp(rng.standard_normal(n), 380, 2) * (.5 + .5 * np.sin(2 * np.pi * .5 * tt + 1) ** 2) * np.minimum(1, tt / .6) * np.minimum(1, (n / SR - tt) / .6), a, g * 1.2)
    def hush(a, b, g=.03):                                  # vacío sonoro tenso: ruido casi inaudible que sube y baja
        n = int((b - a) * SR); tt = np.arange(n) / SR
        place(bp(rng.standard_normal(n), 100, 600) * np.minimum(1, tt / .8) * np.minimum(1, (n / SR - tt) / .8), a, g)


    # ---------- sonidos propios de El Carretón de la Muerte
    def cart(a, b, g0=.06, g1=None, per=.36, sq=.5):        # carreta sobre empedrado: retumbo de madera que bachea + golpes irregulares de la llanta + chirrido del eje una vez por vuelta (sq)
        g1 = g0 if g1 is None else g1; n = int((b - a) * SR)
        if n < SR // 5: return
        tt = np.arange(n) / SR; u = tt / (b - a); gg = g0 + (g1 - g0) * u; e = np.minimum(1, tt / .15) * np.minimum(1, (b - a - tt) / .15)
        jolt = lp(np.abs(rng.standard_normal(n)), 9, 1); jolt = np.clip(jolt / (np.percentile(jolt, 90) + 1e-9), 0, 1.4)
        place((lp(rng.standard_normal(n), 210, 2) * 1.5 + bp(rng.standard_normal(n), 300, 1100) * .32) * (.35 + .65 * jolt) * gg * e, a, 1.0)
        tk = a + .05; k = 0
        while tk < b - .08:
            q = g0 + (g1 - g0) * (tk - a) / (b - a); m = int(.16 * SR); tm = np.arange(m) / SR; f = rng.uniform(105, 175)
            x = np.sin(2 * np.pi * f * tm) * np.exp(-tm * 34) + np.sin(2 * np.pi * f * 3.1 * tm) * np.exp(-tm * 60) * .4 + bp(rng.standard_normal(m), 700, 3200) * np.exp(-tm * 95) * .55
            place(x, tk, q * (1.25 if k % 3 == 0 else .75) * rng.uniform(.7, 1.1)); tk += per * rng.uniform(.38, .62); k += 1
        if sq > 0:
            tk = a + .25
            while tk < b - .5: axle(tk, rng.uniform(.4, .62), (g0 + (g1 - g0) * (tk - a) / (b - a)) * sq); tk += per * 3.1
    def axle(at, dur=.6, g=.05, f=620):                     # chirrido del eje seco: tono áspero que sube y baja, con armónicos
        n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur; fr = f * (1 + .32 * np.sin(np.pi * u) + .02 * np.sin(2 * np.pi * 31 * tt)); ph = 2 * np.pi * np.cumsum(fr) / SR
        x = np.sign(np.sin(ph)) * .3 + np.sin(ph * 2.02) * .4 + np.sin(ph * 3.05) * .2
        place(verb(bp(x * (.6 + .4 * np.sin(2 * np.pi * 47 * tt)), 450, 3600) * np.hanning(n), .9, .3), at, g)
    def cart_stop(at, g=.16):                               # la carreta frena: rasguño de llanta, golpe hondo y madera que se asienta
        n = int(.35 * SR); place(bp(rng.standard_normal(n), 300, 2200) * np.linspace(1, 0, n) ** 1.5, at - .28, g * .5); thud(at, g, 68, .5); creak(at + .1, .7, g * .35); thud(at + .32, g * .35, 105, .2)
    def moan(at, dur=1.4, g=.05, f=138):                    # quejido: vocal «uh» que se hunde, con aire y mucha reverb (tres voces desacompasadas si se llama varias veces)
        n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur; fr = f * (1.12 - .3 * u) * (1 + .018 * np.sin(2 * np.pi * 5.1 * tt)); ph = 2 * np.pi * np.cumsum(fr) / SR
        w = sum(np.sin(h * ph) / h for h in range(1, 13)); x = bp(w, 250, 620) + bp(w, 800, 1250) * .4 + bp(rng.standard_normal(n), 900, 4200) * .12
        place(verb(x * np.hanning(n), 2.0, .55), at, g)
    def exhale(at, dur=.9, g=.06):                          # soltar el aire: soplo que cae
        n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur; place(bp(rng.standard_normal(n), 500, 3600) * np.minimum(1, u * 9) * (1 - u) ** 1.6, at, g)
    def cough(at, g=.07):                                   # tos ahogada, dos golpes
        for q, (dt, v) in enumerate(((0, 1.0), (.27, .7))):
            m = int(.17 * SR); tm = np.arange(m) / SR; place(verb((bp(rng.standard_normal(m), 400, 2600) + np.sin(2 * np.pi * (190 - 260 * tm) * tm) * .5) * np.exp(-tm * 19), .5, .2), at + dt, g * v)
    def shutter(at, g=.12, open_=False):                    # postigo: bisagra y golpe de tabla (cerrar) o solo bisagra larga (abrir)
        creak(at - (.02 if open_ else .16), .6 if open_ else .22, g * (.8 if open_ else .4))
        if not open_: thud(at, g, 150, .16); place(burst(.05, 700, 3600, 80) * 1.2, at, g * .8)
    def sea(a, b, g=.05):                                   # oleaje de bahía
        n = int((b - a) * SR); tt = np.arange(n) / SR; place(bp(rng.standard_normal(n), 180, 1700) * (.25 + .75 * np.sin(2 * np.pi * .34 * tt + .4) ** 2) * np.minimum(1, tt / .5) * np.minimum(1, (n / SR - tt) / .5), a, g)
    def gull(at, g=.03):                                    # gaviota
        for q in range(3):
            m = int(.24 * SR); tm = np.arange(m) / SR; fr = 1500 + 700 * np.sin(np.pi * tm / .24) - 500 * tm / .24; ph = 2 * np.pi * np.cumsum(fr) / SR; place(verb((np.sin(ph) + .4 * np.sin(2 * ph)) * np.hanning(m), .9, .35), at + q * .31, g * (1 - .2 * q))
    def pray(a, b, g=.035):                                 # rezo en voz baja: dos voces que recitan a compás
        for f, ph0, v in ((128, 0.0, 1.0), (205, .07, .7)):
            n = int((b - a) * SR); tt = np.arange(n) / SR; syl = np.clip(np.sin(2 * np.pi * 4.3 * (tt + ph0)), 0, 1) ** .7 * (.6 + .4 * np.sin(2 * np.pi * .7 * tt)); fr = f * (1 + .03 * np.sin(2 * np.pi * .9 * tt)); w = sum(np.sin(h * 2 * np.pi * np.cumsum(fr) / SR) / h for h in range(1, 12))
            x = (bp(w, 300, 900) + bp(w, 1100, 2100) * .35 + bp(rng.standard_normal(n), 2200, 6000) * .12) * syl * np.minimum(1, tt / .3) * np.minimum(1, (n / SR - tt) / .3); place(verb(x, 1.0, .3), a, g * v)
    def eerie(a, b, g=.03, f=233):                          # la luz enferma: dos tonos casi iguales que baten y un velo de aire
        n = int((b - a) * SR); tt = np.arange(n) / SR; x = np.sin(2 * np.pi * f * tt) + np.sin(2 * np.pi * f * 1.018 * tt) + .5 * np.sin(2 * np.pi * f * 1.414 * tt) + bp(rng.standard_normal(n), 1800, 5200) * .2
        place(x * np.minimum(1, tt / .8) * np.minimum(1, (n / SR - tt) / .8) * .4, a, g)

    # ---------- sonidos propios de La Dama Tapada
    def glow(at, dur=1.6, g=.06, f=196):                    # la luz que crece dentro de la nube: acorde mayor de vidrio que se hincha y se va, con aire muy suave
        n = int(dur * SR); tt = np.arange(n) / SR; e = np.minimum(1, tt / .16) * np.exp(-np.maximum(0, tt - .16) * 2.6 / dur * 1.3)
        x = sum(a_ * np.sin(2 * np.pi * f * m_ * tt + .25 * np.sin(2 * np.pi * 5 * tt)) for m_, a_ in ((1, .8), (1.5, .5), (2.5, .35), (4, .16), (6, .06)))
        place(verb((x + bp(rng.standard_normal(n), 900, 4200) * .10) * e, 1.8, .5), at, g)
    def pluck(at, f, g=.05, d=1.4): place(verb(ks(f, d), 1.2, .4), at, g)                                # una nota de cuerda suelta
    def laugh(at, f0=190, k=5, g=.05, per=.17):             # risa «ja, ja, ja»: pulsos de voz con formantes y aire, cada vez más bajos
        for i in range(k):
            n = int(per * .8 * SR); tt = np.arange(n) / SR; f = f0 * (1.12 - .05 * i) * (1 + .10 * np.exp(-tt * 18)); ph = 2 * np.pi * np.cumsum(f) / SR
            w = sum(np.sin(h * ph) / h ** .8 for h in range(1, 12))
            x = bp(w, 620, 980) + .55 * bp(w, 1150, 1600) + .3 * lp(w, 350, 1) + bp(rng.standard_normal(n), 900, 3200) * np.exp(-tt * 28) * 1.0
            place(verb(x * np.minimum(1, tt / .012) * np.exp(-tt * 9), .5, .2), at + i * per * rng.uniform(.96, 1.04), g * (1 - .1 * i))
    def church_bell(at, g=.1, f=392, dur=3.4):               # campana de bronce de la iglesia: parciales inarmónicos con caída distinta + reverb
        n = int(dur * SR); tt = np.arange(n) / SR
        parts = ((.5, .55, 1.1), (1.0, 1.0, 1.8), (1.2, .7, 2.2), (1.5, .35, 2.8), (2.0, .55, 3.4), (2.5, .3, 4.2), (3.0, .25, 5.0), (4.05, .2, 6.2))
        x = sum(np.sin(2 * np.pi * f * m_ * tt) * a_ * np.exp(-tt * dc) for m_, a_, dc in parts)
        m = int(.012 * SR); x[:m] *= np.linspace(0, 1, m); x = x / (np.max(np.abs(x)) + 1e-9)
        place(verb(x, 1.6, .3), at, g * .55)
    def stone_step(at, g=.14):                              # bota sobre piedra: golpe sordo + clic de suela + eco de callejón
        n = int(.2 * SR); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * (150 - 60 * tt / .2) * tt) * np.exp(-tt * 38) * .9 + lp(burst(.2, 80, 600, 30), 700) * .9
        c = burst(.03, 1800, 6500, 160) * .9; x[:len(c)] += c
        place(x, at, g); place(lp(x, 2600, 1), at + .19, g * .4); place(lp(x, 1800, 1), at + .37, g * .18)
    def clack(at, g=.05): place(verb(burst(.05, 900, 3400, 75), .5, .3), at, g); place(burst(.04, 900, 3400, 75), at + .09, g * .6)      # chasquido de dedos / castañuela
    def conga(at, g=.1, f=150, slap=False):                  # tambor de cuero: golpe con caída de tono (o palmada seca)
        n = int(.38 * SR); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * (f * (1 + .35 * np.exp(-tt * 40))) * tt) * np.exp(-tt * (30 if slap else 15))
        x = x + bp(rng.standard_normal(n), 900, 4500) * np.exp(-tt * (55 if slap else 90)) * (.7 if slap else .35)
        place(x, at, g)
    def cocuyos(a, b, g=.022, dens=6, f=1046.5):            # cocuyos: chispas de nota pentatónica muy breves, dispersas
        tt = a
        while tt < b:
            n = int(.5 * SR); u = np.arange(n) / SR; fr = f * 2 ** (int(rng.choice(PENTA[:9])) / 12)
            place(verb(np.sin(2 * np.pi * fr * u) * np.exp(-u * 13) * np.minimum(1, u / .006), .7, .4), tt, g * rng.uniform(.35, 1.0)); tt += rng.exponential(1 / dens)
    def drum(at, g=.2, f=105, d=.5):                        # tambor de tronco hueco con parche de cuero: golpe grave que cae + cuerpo de madera
        n = int(d * SR); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.exp(-tt * 40))) / SR) * np.exp(-tt * 9) + lp(burst(d, 120, 900, 30), 900) * .9 * (tt < .12) + .25 * np.sin(2 * np.pi * f * 2.1 * tt) * np.exp(-tt * 18)
        place(verb(x * np.minimum(1, tt / .003), .6, .2), at, g)
    def choir(at, dur=2.4, g=.08, f=196, wet=.5):          # «ah» de coro suave: armónicos con formantes, vibrato leve, ataque lento (la presencia de la reina)
        n = int(dur * SR); tt = np.arange(n) / SR
        ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 5.2 * tt + f))) / SR
        w = sum(np.sin(h * ph) / h ** .7 for h in range(1, 13))
        x = bp(w, 480, 1150) * .9 + bp(w, 1750, 3100) * .3 + lp(w, 380, 1) * .35
        x = x * np.minimum(1, tt / (dur * .4)) * np.minimum(1, (dur - tt) / (dur * .45))
        place(verb(x, 2.2, wet), at, g)
    def choir3(at, dur=2.6, g=.08, f=196, wet=.5):         # tres voces en acorde mayor (1, 5/4, 3/2)
        for m_, gg in ((1.0, 1.0), (1.25, .8), (1.5, .7)): choir(at + rng.uniform(0, .05), dur, g * gg, f * m_, wet)
    PF = (880.0, 1046.5, 1318.5, 1244.5, 1568.0)             # el tema del perfume: cinco notas de cristal; la cuarta (re sostenido) avisa de que algo no va bien
    def glassn(at, f, g=.05, d=1.8, det=0.0):
        n = int(d * SR); u = np.arange(n) / SR
        x = (np.sin(2 * np.pi * f * u) + .4 * np.sin(2 * np.pi * f * (2.01 + det) * u) + .16 * np.sin(2 * np.pi * f * (3.02 + det * 2) * u)) * np.minimum(1, u / .03) * np.exp(-u * 2.6)
        place(verb(x, 1.8, .55), at, g)
    def perf(at, g=.05, per=.2, n=5, oct_=1.0):              # huele a flores: las notas suben envueltas en aire
        for q in range(n): glassn(at + q * per, PF[q % 5] * oct_, g * (1 - .08 * q))
        m = int((n * per + 1.0) * SR); place(bp(rng.standard_normal(m), 2600, 8200) * np.hanning(m), at, g * .16)
    def perf_mal(at, g=.05, per=.2, n=5):                    # el perfume se pudre: las mismas notas, al revés, desafinadas y resbalando hacia abajo
        for q in range(n):
            f = PF[(4 - q) % 5] * .5 * (1 - .022 * q); m = int(1.9 * SR); u = np.arange(m) / SR; fi = f * (1 - .07 * u / 1.9); ph = 2 * np.pi * np.cumsum(fi) / SR
            place(verb((np.sin(ph) + .7 * np.sin(ph * 1.06) + .3 * np.sin(ph * 2.13)) * np.minimum(1, u / .04) * np.exp(-u * 2.0), 1.8, .6), at + q * per, g)
    def heel(at, g=.08, wet=.35):                            # tacón de mujer sobre piedra: clic seco y eco de callejón
        x = burst(.035, 1700, 5200, 130) + .7 * burst(.035, 500, 1600, 110); place(x, at, g); place(verb(x, .7, .8), at + .004, g * wet); place(x, at + .19, g * .16)
    def heels(a, b, per=.62, g=.07, g1=None):
        tt = a; k = 0; g1 = g if g1 is None else g1
        while tt < b: heel(tt, g + (g1 - g) * (tt - a) / max(.01, b - a)); tt += per * (1.0 if k % 2 else .96); k += 1
    def silk(at, dur=.9, g=.04):                             # seda y encaje que rozan
        m = int(dur * SR); u = np.arange(m) / SR; place(bp(rng.standard_normal(m), 3000, 9500) * np.hanning(m) * (.55 + .45 * np.sin(2 * np.pi * 3.1 * u) ** 2), at, g)
    def run(a, b, per=.17, g=.09):                           # carrera sobre el empedrado
        tt = a
        while tt < b: stone_step(tt, g * rng.uniform(.75, 1.1)); tt += per * rng.uniform(.92, 1.08)
    def gate(at, dur=1.4, g=.08):                            # reja de hierro que se abre sola: chirrido que sube y baja
        m = int(dur * SR); u = np.arange(m) / SR; f = 520 + 260 * np.sin(np.pi * u / dur) + 30 * np.sin(2 * np.pi * 7 * u); ph = 2 * np.pi * np.cumsum(f) / SR
        x = (np.sign(np.sin(ph)) * .35 + np.sin(ph * 2.02) * .5 + np.sin(ph * 3.7) * .25) * (.45 + .55 * (np.sin(2 * np.pi * 17 * u) > -.2)) * np.hanning(m) ** .5
        place(verb(bp(x, 400, 5200), 1.4, .5), at, g); place(lp(rng.standard_normal(m), 240) * np.hanning(m), at, g * 1.6)
    def veilup(at, dur=1.0, g=.07):                          # el velo se levanta: tela y aire que suben
        silk(at, dur, g); m = int(dur * SR); u = np.arange(m) / SR; ph = 2 * np.pi * np.cumsum(180 + 420 * (u / dur) ** 2) / SR; place(verb(np.sin(ph) * np.hanning(m), 1.2, .6), at, g * .35)
    def jaw(at, g=.14):                                      # mandíbula que cae: dos golpes de hueso
        for q, h in ((0, 1.0), (.13, .7), (.24, .45)): place(verb(burst(.06, 700, 3000, 70) + .8 * burst(.06, 220, 900, 55), .5, .3), at + q, g * h)
    def off(at, g=.07):                                      # una luz que se apaga: clic de postigo y soplo
        place(burst(.05, 600, 3200, 90), at, g); hiss(at + .02, .3, g * .5)
    def cantina(a, b, g=.05):                                # taberna: voces, jarras y una cuerda alegre
        murmur(a, b, g, 1900)
        for q in np.arange(a + .2, b - .1, .72): ting(q + .1 * rng.uniform(0, 1), 1400 + 500 * rng.uniform(0, 1), g * .5); thud(q + .3, g * .8, 170, .1)

    # ---------- sonidos propios de Etsa: cada especie canta su frase (CANTO, la misma tabla que dibuja las notas) en re mayor pentatónico
    TIM = dict(tucan=((739.99, 880.0, 987.77, 1174.7), .35, 0.0, .05), guacamayo=((987.77, 1108.7, 1174.7, 1318.5), .5, .55, .16), tangara=((1479.98, 1760.0, 1975.5, 2349.3), .12, 0.0, .02),
               loro=((587.33, 739.99, 880.0, 987.77), .4, .3, .10), gallito=((440.0, 493.88, 587.33, 739.99), .5, .4, .10), jilguero=((1975.5, 2349.3, 2637.0, 2960.0), .06, 0.0, .02),
               colibri=((2349.3, 2637.0, 2960.0, 3520.0), .04, 0.0, .03), paloma=((293.66, 329.63, 369.99, 440.0), .10, 0.0, .04))      # alturas, armónicos, aspereza, aire
    def nota(f, d, arm, asp, aire, desl=.05):
        n = int(d * SR); u = np.arange(n) / SR; fi = f * (1 + desl * np.exp(-u * 60) - .012 * u / d); ph = 2 * np.pi * np.cumsum(fi) / SR
        x = np.sin(ph) + arm * np.sin(2 * ph) + arm * .4 * np.sin(3 * ph)
        if asp: x *= 1 - asp * .5 * (1 + np.sin(2 * np.pi * 62 * u))
        x += aire * bp(rng.standard_normal(n), max(300, f * .8), min(9000, f * 2.4)); return x * np.minimum(1, u / .012) * np.minimum(1, (d - u) / .05)
    def trino(at, k, g=.1, wet=.35):
        sc, arm, asp, aire = TIM[k]; C = CANTO[k]
        for q, (a, h) in enumerate(C):
            d = (C[q + 1][0] - a) * 1.02 if q + 1 < len(C) else (.42 if k == "paloma" else .2)
            x = nota(sc[min(3, h)], max(.09, d), arm, asp, aire, .02 if k == "paloma" else .06); place(verb(x, 1.3, wet), at + a, g * (1.0 if f_alto(sc[min(3, h)]) else 1.25))
    def f_alto(f): return f > 900
    def silbo(at, k, g=.1, wet=.3):                          # silbido humano: la misma frase una octava más abajo, ligada, con vibrato y aire
        sc = [f * (.5 if f > 1400 else 1.0) for f in TIM[k][0]]; C = CANTO[k]; L = [a * 1.15 for a, _ in C]; D_ = L[-1] + .42; n = int(D_ * SR); u = np.arange(n) / SR; f = np.zeros(n); e = np.ones(n)
        for q, (a, h) in enumerate(zip(L, [h for _, h in C])):
            f[int(a * SR):] = sc[min(3, h)]
            if q: e *= 1 - .55 * np.exp(-((u - a) / .022) ** 2)
        f = np.concatenate([np.full(2000, f[0]), f]); f = lp(f, 22, 1)[2000:] * (1 + .008 * np.sin(2 * np.pi * 5.6 * u) * np.clip(u * 3, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR
        x = (np.sin(ph) + .05 * np.sin(2 * ph) + .10 * bp(rng.standard_normal(n), 900, 5200)) * e * np.minimum(1, u / .05) * np.minimum(1, (D_ - u) / .14); place(verb(x, 1.2, wet), at, g)
    def coro(a, b, dens=5.0, g=.03, ks=("tangara", "jilguero", "tucan", "loro", "guacamayo", "gallito", "colibri"), wet=.7):      # el coro de la selva: frases sueltas al fondo
        tt = a
        while tt < b: trino(tt, ks[int(rng.integers(len(ks)))], g * rng.uniform(.45, 1.0), wet); tt += rng.exponential(1 / dens) + .04
    def soplido(at, g=.16):                                  # la cerbatana: golpe de aire por un tubo largo
        n = int(.34 * SR); u = np.arange(n) / SR; x = bp(rng.standard_normal(n), 260, 2400) * np.minimum(1, u / .008) * np.exp(-u * 11) + .5 * np.sin(2 * np.pi * 172 * u) * np.exp(-u * 26); place(verb(x, .7, .3), at, g)
    def apaga(at, g=.1):                                     # el color se va: tono que resbala hacia abajo, muy sordo
        n = int(1.1 * SR); u = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(294 * 2 ** (-1.4 * u)) / SR; place(verb(lp(np.sin(ph) + .4 * np.sin(2 * ph), 900) * np.minimum(1, u / .05) * np.exp(-u * 2.6), 1.6, .6), at, g)
    def cristal(at, f, g=.05, d=1.8):                        # nota de luz
        n = int(d * SR); u = np.arange(n) / SR; place(verb((np.sin(2 * np.pi * f * u) + .3 * np.sin(4 * np.pi * f * u)) * np.minimum(1, u / .02) * np.exp(-u * 2.6), 1.8, .5), at, g)
    def tubo(at, f, g=.08):                                  # una pluma entra en la caña: «tup» hueco afinado
        n = int(.5 * SR); u = np.arange(n) / SR; place(verb((np.sin(2 * np.pi * f * u) + .3 * np.sin(2 * np.pi * f * 3 * u)) * np.exp(-u * 13) + burst(.5, 700, 2600, 60) * .5, .8, .35), at, g)
    def gota(at, f, g=.06):
        n = int(.22 * SR); u = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + .5 * u / .22)) / SR; place(verb(np.sin(ph) * np.exp(-u * 20), 1.3, .5), at, g)
    def aire(a, b, g=.03, lo=200, hi=1100):
        n = int((b - a) * SR); u = np.arange(n) / SR; place(bp(rng.standard_normal(n), lo, hi) * (.6 + .4 * np.sin(2 * np.pi * .35 * u)) * np.clip(u * 3, 0, 1) * np.clip((b - a - u) * 3, 0, 1), a, g)
    def liga(at, g=.10):                                     # la resortera: goma que restalla y piedra que sale
        n = int(.22 * SR); u = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(190 * (1 + .9 * np.exp(-u * 30))) / SR; place(np.sign(np.sin(ph)) * .4 * np.exp(-u * 26) + np.sin(ph) * np.exp(-u * 20), at, g); place(burst(.16, 1500, 6000, 30), at + .02, g * .4)
    MAY = ((146.83, 220.0, 293.66, 369.99, 440.0), (98.0, 196.0, 293.66, 392.0, 493.88), (123.47, 246.94, 293.66, 369.99, 493.88), (110.0, 220.0, 277.18, 329.63, 440.0))
    def guit(a, b, step=.34, g=.09, wet=.45, cut=3000, pat=(0, 2, 3, 4, 3, 2)):      # tiple en re mayor (la minihistoria)
        tt, k = a, 0
        while tt < b - .1: x = lp(ks(MAY[(k // 6) % 4][pat[k % 6]], 1.2), cut, 1); place(verb(x, 1.3, wet), tt, g * (1.0 if k % 6 == 0 else .62)); tt += step; k += 1

    # ---------- cama: re mayor cálido que se vacía con cada soplo, casi nada en la selva muda, y vuelve entero con los pájaros
    out = np.zeros(N)
    chords = [(73.42, 146.83, 220.0, 293.66), (61.74, 123.47, 185.0, 293.66), (98.0, 146.83, 246.94, 293.66), (110.0, 164.81, 220.0, 329.63)]
    seg = 8.0; pad = np.zeros(N)
    for k, ch in enumerate(chords * int(END / (seg * 4) + 2)):
        a = k * seg
        if a >= END: break
        n = int(min(seg + 3, END - a) * SR); tt = np.arange(n) / SR
        e = np.minimum(1, tt / 3) * np.minimum(1, (seg + 3 - tt) / 3)
        v = sum(np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.17 * tt + f)) * (0.5 / (1 + j)) + 0.22 * np.sin(2 * np.pi * f * 2.003 * tt) for j, f in enumerate(ch))
        sl = slice(int(a * SR), int(a * SR) + n); pad[sl] += (v * e)[:len(pad[sl])]
    pad = lp(pad, 1000, 2)
    S = lambda a, b: [f"s{k:02d}" for k in range(a, b + 1)]
    GRIS_ = S(2, 4) + S(14, 28); AMBR = S(35, 47)
    out += pad * .062 * (1 - .62 * mask(GRIS_, .8)) * (1 - .2 * mask(AMBR, .8)) * (1 + .5 * mask(S(30, 34), .6))
    wind = bp(noise(), 120, 900, 2) * (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    out += wind * (0.016 + 0.045 * mask(GRIS_, 1.0))
    crickets(ST["s05"], ST["s12"], .008); lap(ST["s05"], ST["s06"] + .3, .035)

    # ---------- todos los cantos dibujados: cada pico que se abre
    for at, k, g, x in CANTOS: trino(at, k, (.17 if k == "paloma" else .12) * g, .75 if g < .3 else .32)
    for at, k, g in SILBOS: silbo(at, k, .20 * g)
    for at, k in GOLPES: liga(at - .16, .10); clank(at, .10); ting(at, 1240, .07); thud(at + .55, .08, 190, .12)

    # ---------- gancho: el coro del amanecer se apaga en «silencio»
    ts = wk(0, 6); coro(.05, ts - .1, 6.0, .035); leaves(.1, ts, .02, 6); out *= 1 - .86 * window(ts + .55, ST["s05"] - .1, .12); apaga(ts + .02, .12); aire(ts + .3, ST["s05"], .05)
    for q in range(6): cristal(ST["s02"] + .1 + q * .24, (880, 739.99, 587.33, 493.88, 440, 293.66)[q], .035, 1.2)
    boom(ST["s03"] + .15, .12, 1.6); aire(ST["s03"], ST["s04"], .05, 90, 500); cristal(ST["s04"] + .25, 587.33, .05); cristal(ST["s04"] + .45, 440, .04)
    # ---------- Lo cuentan los shuar… Y ese niño era Etsa, el Sol
    coro(ST["s05"] + .1, ST["s06"] + .6, 4.0, .022); wings(ST["s05"] + .4, 1.6, .04); drum(ST["s05"] + .15, .12, 92); drum(ST["s05"] + .75, .07, 110); drum(ST["s05"] + 1.35, .10, 92)
    glow(ST["s06"] + .2, 2.6, .07, 146.83); choir3(wk(1, 12) - .1, 2.0, .06, 146.83, .6)
    for q in range(4): cristal(wk(1, 13) - .05 + q * .09, (587.33, 739.99, 880, 1174.7)[q], .05)
    # ---------- Vivía con Iwia, un gigante al que llamaba padre
    rumble(ST["s07"] + .2, 1.6, .13, 36, 58); thud(ST["s07"] + .25, .30, 52, .5); thud(ST["s07"] + .95, .26, 48, .5); drum(ST["s07"] + .25, .10, 60); glow(ST["s08"] + .1, 2.0, .05, 123.47)
    # ---------- Cada amanecer, el gigante le pedía lo mismo: «Tráeme pájaros»
    coro(ST["s09"], ST["s10"], 3.0, .02); growl(wk(3, 3) - .05, 1.0, .10, 58); thud(ST["s10"] + .05, .22, 50, .5); growl(wk(3, 8) - .05, 1.2, .13, 52); drum(ST["s10"] + .1, .10, 58)
    # ---------- Etsa salía con su cerbatana. Un soplo, y callaba uno. Otro soplo, y callaba otro
    steps(ST["s11"] + .1, ST["s12"], .56, .05); leaves(ST["s11"], ST["s12"], .03, 9); coro(ST["s11"], wk(4, 6), 4.0, .024); wings(ST["s11"] + .3, 1.2, .03)
    for a, b, g in ((wk(4, 6) + .04, wk(4, 8), 1.0), (wk(4, 11) + .04, wk(4, 13), .9)): soplido(a, .26); apaga(b - .05, .10); cristal(b + .2, 587.33, .03)
    coro(ST["s13"], wk(4, 11), 2.2, .018, ("tucan", "jilguero", "loro"))
    # ---------- Iwia nunca se llenaba
    for q in range(7): thud(ST["s14"] + .1 + q * .26, .12, 74, .16); place(burst(.05, 300, 1400, 60), ST["s14"] + .1 + q * .26, .05)
    growl(ST["s14"] + .1, 1.7, .09, 50); drum(ST["s14"] + .05, .09, 56)
    # ---------- Hasta que un día levantó la cerbatana… y no había a quién apuntar
    out *= 1 - .5 * window(ST["s15"], ST["s17"], .3); aire(ST["s15"], ST["s17"], .06); rustle(wk(6, 4) - .05, .6, .05); soft = cristal
    soft(ST["s16"] + .1, 293.66, .06, 2.2); soft(ST["s16"] + .95, 277.18, .05, 2.2); aire(ST["s16"], ST["s16"] + 1.6, .06, 300, 900)
    # ---------- Solo quedaba una paloma, Yápankam. Estaban tan solos los dos… que se hicieron amigos
    glow(ST["s17"] + .2, 2.4, .05, 146.83); pluck(ST["s18"] + .1, 293.66, .06); pluck(ST["s18"] + .7, 369.99, .05); pluck(ST["s18"] + 1.3, 440, .05)
    wings(ST["s19"], .55, .07); pluck(ST["s19"] + .54, 587.33, .07); glow(ST["s19"] + .3, 1.6, .05, 220)
    # ---------- Y ella le contó lo que toda la selva sabía: «Iwia no es tu padre. Se comió a tus padres»
    for q in range(5): trino(ST["s20"] + .35 + q * .5, "paloma", .035, .4); woodknock(wk(8, 5) - .1 + q * .165, .035)
    paper_crack(wk(8, 11), .10); thud(wk(8, 11) + .02, .18, 62, .5); soft(wk(8, 11) + .3, 293.66, .05); rumble(ST["s22"] - .1, 1.5, .10, 34, 46)
    for q, f in enumerate((587.33, 440.0)): cristal(ST["s22"] + .15 + q * .12, f, .05); cristal(wk(8, 16) + .3 + q * .1, f * .5, .06, 2.2)
    # ---------- Etsa lloró. Por ellos… y por todos los pájaros
    for q, f in enumerate((293.66, 246.94, 220.0, 246.94, 185.0, 220.0, 293.66, 246.94)): pluck(ST["s23"] + .1 + q * .42, f, .085); pluck(ST["s23"] + .1 + q * .42, f * .5, .04)
    choir(ST["s23"] + .3, 3.0, .03, 146.83, .7)
    for q, f in enumerate((1760, 1174.7, 2349.3)): gota(ST["s24"] + .60 + q * .38, 900 + 120 * q, .09); cristal(ST["s24"] + .62 + q * .38, f * .5, .06)
    # ---------- «A ellos no puedes devolverles la vida», le dijo. «A los pájaros, todavía sí»
    shimmer(ST["s25"] + .1, 1.6, .03); cristal(ST["s25"] + .3, 587.33, .06, 2.4); cristal(ST["s25"] + .6, 739.99, .06, 2.4); crickets(ST["s25"], ST["s26"], .008); choir(ST["s25"] + .2, 2.4, .03, 146.83, .7)
    tf = wk(10, 11) + .1; glow(tf - .1, 2.0, .10, 146.83)
    for q in range(5): cristal(tf + q * .11, (587.33, 739.99, 880, 1174.7, 1479.98)[q], .065)
    # ---------- «Mete sus plumas en la cerbatana. Y sopla»
    for k in range(6): tubo(ST["s27"] + .58 + k * .24, (293.66, 369.99, 440, 493.88, 587.33, 739.99)[k], .13)
    out *= 1 - .55 * window(ST["s28"] + .1, ST["s28"] + 1.2, .15); gasp(ST["s28"] + .45, .14); riser(ST["s28"] + .3, .95, .05, 1200); soplido(ST["s28"] + 1.24, .42)
    # ---------- Y por la misma caña que los había callado… volvieron todos
    n_ = int((ST["s30"] + .1 - ST["s28"] - 1.24) * SR); aire(ST["s28"] + 1.24, ST["s30"] + .2, .10, 260, 1500); riser(ST["s29"] + .1, ST["s30"] - ST["s29"], .09, 1800)
    for k in range(16): cristal(ST["s29"] + .1 + 2.1 * (k / 16) ** .8, (293.66, 369.99, 440, 493.88, 587.33)[k % 5] * 2 ** (k // 5), .035, .9)
    for k, b in enumerate(("tangara", "guacamayo", "jilguero", "loro", "gallito", "tucan")): trino(ST["s29"] + .75 + k * .27, b, .05, .6)
    tv = wk(11, 6) - .1; drum(tv, .26, 74, .9); choir3(tv, 3.4, .10, 146.83, .55); choir3(tv + .05, 3.0, .05, 293.66, .6); wings(tv, 1.8, .10); shimmer(tv, 1.8, .06); glow(tv, 3.0, .09, 146.83)
    # ---------- Rojos, azules, amarillos. Cantando
    for q, w in enumerate((11, 12, 13)): whoosh(wk(12, w) - .12 if w > 11 else ST["s31"] + .02, .5, .07); wings(ST["s31"] + q * .7, .8, .05); drum(ST["s31"] + .1 + q * .72, .12, (92, 104, 118)[q])
    coro(ST["s31"], ST["s33"] + .2, 9.0, .035); choir3(ST["s32"] - .1, 2.2, .07, 146.83, .6)
    # ---------- Desde entonces, el Sol y el gigante son enemigos. Y cada amanecer, la selva canta
    growl(ST["s33"] + .3, 1.4, .10, 54); thud(ST["s33"] + .5, .22, 50, .5); thud(ST["s33"] + 1.3, .18, 48, .5); glow(ST["s33"] + .2, 3.0, .08, 146.83); sunrise(ST["s34"] + .1, 2.2, .05); coro(ST["s34"], ST["s35"] + .1, 8.0, .034); drum(ST["s34"] + .2, .12, 92); drum(ST["s34"] + 1.2, .10, 92); wings(ST["s34"] + .4, 1.8, .04)
    # ---------- MINIHISTORIA · un viejo silbaba cada mañana en su ventana
    for k in range(3): ting(ST["s35"] + .1 + k * .2, 1174.7 * 2 ** (k * 2 / 12), .045)
    guit(ST["s35"] + .1, ST["s38"], .34, .10); rooster(ST["s36"] + .3, .035); dog(ST["s36"] + 1.4, .025, 380)
    # ---------- De niño fue el mejor con la resortera. Tan bueno… que en su calle ya no cantaba nadie
    guit(ST["s38"], wk(15, 10), .34, .06, .7, 1600)
    for t_ in (ST["s39"] + .3, ST["s39"] + .72, wk(15, 10) + .05, wk(15, 13) - .05, wk(15, 15)): liga(t_ - .1, .13); wings(t_, .35, .05)
    apaga(wk(15, 15) + .1, .09); out *= 1 - .7 * window(wk(15, 17) + .2, wk(16, 2), .2); aire(wk(15, 14), ST["s41"], .05)
    # ---------- No podía devolverlos. Pero se acordaba de cada canto
    creak(ST["s40"] + .3, .7, .03); pluck(ST["s40"] + .15, 246.94, .06); pluck(ST["s40"] + .9, 220.0, .06); glow(ST["s41"] + .1, 2.4, .06, 146.83)
    # ---------- Así que silbaba uno. Y después otro. Años, frente a un árbol vacío
    guit(ST["s42"], ST["s43"] + .4, .34, .055, .5, 2600); leaves(ST["s43"], ST["s44"], .035, 9); tick(ST["s43"] + .1, ST["s44"] - .1, .25, .04)
    for q in range(3): whoosh(ST["s43"] + .1 + q * .68, .6, .05)
    silbo(wk(17, 9) + .1, "tangara", .06, .7); silbo(wk(17, 12) + .3, "tangara", .035, .85)
    # ---------- Hasta que una mañana, desde el árbol… alguien le contestó
    creak(ST["s44"] + .12, .8, .06); glow(ST["s44"] + .3, 2.6, .06, 146.83); leaves(ST["s45"], ST["s46"], .05, 14); rustle(ST["s45"] + .22, .35, .09); rustle(wk(18, 6) - .05, .4, .10)
    choir3(90.75, 2.4, .05, 146.83, .65); glow(90.35, 2.6, .08, 146.83)
    # ---------- De lo que rompiste… ¿qué puedes devolver todavía?
    pluck(ST["s47"] + .35, 293.66, .06); pluck(ST["s47"] + .95, 369.99, .06); cristal(ST["s47"] + 1.4, 587.33, .05); wings(ST["s48"] + .85, 1.2, .08); shimmer(ST["s48"] + .8, 1.2, .05)
    for q in range(5): cristal(ST["s48"] + .5 + q * .11, (587.33, 739.99, 880, 1174.7, 1479.98)[q], .05)
    trino(ST["s48"] + 1.5, "tangara", .06, .5)
    # ---------- cierre: la insignia, una rama vacía, y alguien que vuelve
    choir3(ST["s49"] + .6, 3.6, .05, 146.83, .7); glow(ST["s49"] + .4, 3.2, .06, 146.83); wings(ST["s49"] + 1.0, .8, .08); rustle(ST["s49"] + 1.75, .3, .06); trino(ST["s49"] + 3.5, "tangara", .05, .8)

    # ---------- sin capa «sting» (no terror)
    main = out; out = np.zeros(N)
    sting = out; out = main
    ve2 = lp(np.abs(voice), 7, 1); ve2 = ve2 / (np.percentile(ve2, 98) + 1e-9)
    sting = sting * (1 - 0.2 * np.clip(ve2 * 1.6, 0, 1))

    # ---------- ducking: la cama baja cuando habla la voz
    ve = lp(np.abs(voice), 7, 1); ve = ve / (np.percentile(ve, 98) + 1e-9)
    duck = 1 - 0.5 * np.clip(ve * 1.6, 0, 1)
    out = out * duck
    # huecos: la respuesta del pájaro (después de «contestó») queda sola
    out *= 1 + .25 * window(90.3, 90.82, .06)
    out = np.tanh(out * 1.8) * 0.66
    out = np.convolve(out, np.hanning(9) / np.hanning(9).sum(), "same")
    out = out + np.tanh(sting * 1.4) * 0.85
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
