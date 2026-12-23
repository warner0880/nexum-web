"""Banda sonora sintetizada de La Dama Tapada (ep. 26, terror): tacones y seda, el tema del perfume (cinco notas de cristal que se pudren), la reja, el velo y la calavera."""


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

    # ---------- cama: pad menor de la serie, brisa del río, grillos; cálida en la minihistoria; fría en el cementerio
    out = np.zeros(N)
    chords = [(55.0, 110.0, 130.8, 155.6), (58.3, 116.5, 138.6, 174.6), (49.0, 98.0, 116.5, 138.6), (51.9, 103.8, 123.5, 155.6)]
    seg = 12.0; pad = np.zeros(N)
    for k, ch in enumerate(chords * int(END / (seg * 4) + 2)):
        a = k * seg
        if a >= END: break
        n = int(min(seg + 4, END - a) * SR); tt = np.arange(n) / SR
        e = np.minimum(1, tt / 4) * np.minimum(1, (seg + 4 - tt) / 4)
        v = sum(np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.17 * tt + f)) * (0.5 / (1 + j)) + 0.25 * np.sin(2 * np.pi * f * 2.003 * tt) for j, f in enumerate(ch))
        sl = slice(int(a * SR), int(a * SR) + n); pad[sl] += (v * e)[:len(pad[sl])]
    pad = lp(pad, 900, 2)
    S = lambda a, b: [f"s{k:02d}" for k in range(a, b + 1)]
    AMBR = S(39, 49); DAWN = ["s34", "s35", "s50", "s51"]; TENSE = S(1, 4) + S(18, 33) + S(43, 49) + ["s53"]
    out += pad * (0.058 + 0.045 * mask(TENSE, .8)) * (1 - .3 * mask(AMBR, .8)) * (1 - .5 * mask(DAWN, .8))
    wind = bp(noise(), 120, 900, 2) * (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    out += wind * (0.024 + 0.045 * mask(S(20, 33) + ["s36", "s37", "s49"], 1.4) - .012 * mask(DAWN, 1.0))
    crickets(ST["s01"], ST["s04"], .010); crickets(ST["s07"], ST["s14"], .012); crickets(ST["s16"], ST["s21"], .012); crickets(ST["s36"], ST["s46"], .013)

    # ---------- gancho: «Una mujer camina delante de ti. Huele a flores. Por más que corras, no la alcanzas… hasta que ella quiere.»
    heels(ST["s01"] + .3, ST["s02"] + .2, .84, .13, .13); silk(ST["s01"] + .4, 1.4, .04); eerie(ST["s01"] + .1, ST["s03"], .03)
    perf(ST["s02"] + .05, .085, .19); shimmer(ST["s02"] + .3, 1.2, .035)
    run(ST["s03"] + .05, ST["s04"] - .1, .29, .10); pant(ST["s03"] + .4, ST["s04"], .04, .42); heart(ST["s03"], ST["s04"], .55, .42, .06, .11); riser(ST["s03"] + .9, 1.6, .06, 1300)
    out *= 1 - .75 * window(ST["s04"] + .1, wk(0, 19) - .15, .12); heel(ST["s04"] + .15, .15); silk(wk(0, 19) - .15, .7, .08); glassn(wk(0, 19), 622.25, .07); boom(wk(0, 19) + .02, .12, 1.4)
    # ---------- En Guayaquil la llaman la Dama Tapada
    lap(ST["s05"], ST["s06"] + .2, .05); creak(ST["s05"] + .5, .7, .04); gull(ST["s05"] + .3, .02); toll(ST["s05"] + .2, .06, 131)
    drum(wk(1, 5) - .05, .14, 74); choir3(wk(1, 5) - .1, 2.0, .045, 147, .65); silk(ST["s06"] + .1, 1.2, .05); perf(ST["s06"] + .5, .04, .16)
    # ---------- Dicen que recorre esas calles hace más de tres siglos
    heels(ST["s07"] + .15, ST["s08"], .62, .09); silk(ST["s07"] + .2, 1.2, .045)
    for k, q in enumerate((.06, .58, 1.12)): ting(ST["s08"] + q, (523.25, 659.25, 830.6)[k], .055); place(burst(.05, 500, 3000, 60), ST["s08"] + q, .05)
    heels(ST["s08"] + .3, ST["s09"], .5, .06)
    # ---------- Salía a medianoche, cuando cerraban las cantinas
    for k in range(6): clack(ST["s09"] + .06 + k * .11, .022)
    toll(wk(2, 2) + .22, .15, 98); toll(wk(2, 2) + 1.2, .08, 98); owl(ST["s09"] + .9, .045)
    cantina(ST["s10"] - .1, wk(2, 4) + .5, .055); laugh(ST["s10"] + .15, 180, 5, .05); steps(ST["s10"] + .1, ST["s11"], .4, .05); creak(wk(2, 4) + .05, .5, .07); thud(wk(2, 4) + .55, .16, 95, .3); lock_click(wk(2, 4) + .75, .08)
    # ---------- Vestido elegante, sombrilla… y un velo sobre la cara
    silk(ST["s11"] + .1, 1.3, .07); whoosh2(wk(2, 9) - .1, .4, .09, (300, 2600)); thud(wk(2, 9) + .1, .06, 190, .12); veilup(ST["s12"] + .1, 1.6, .05); eerie(ST["s12"], ST["s13"] + .1, .05); pluck(wk(2, 12) - .04, 220, .05); pluck(wk(2, 15) - .04, 155.6, .055)
    # ---------- No llamaba a nadie. Solo pasaba, y dejaba un perfume de nardos y violetas
    heels(ST["s13"] + .1, ST["s14"], .6, .10); silk(ST["s13"] + .4, 1.6, .05); hush(ST["s13"], ST["s14"], .02)
    perf(ST["s14"] + .0, .07, .15); pluck(wk(3, 11) - .05, 440, .06); glassn(wk(3, 11) - .05, 880, .07); pluck(wk(3, 13) - .05, 523.25, .06); glassn(wk(3, 13) - .05, 1046.5, .07)
    # ---------- Ningún trasnochador se ganaba su fama sin haberla seguido al menos una vez
    cantina(ST["s15"], ST["s16"] + .1, .075); laugh(ST["s15"] + .25, 170, 5, .055); laugh(ST["s15"] + 1.0, 215, 5, .045)
    for q in (.88, 1.68): glassn(ST["s15"] + q, 1760, .04, .8); thud(ST["s15"] + q, .08, 210, .1)
    tiple(ST["s15"] + .05, ST["s16"], .2, .06, wet=.4, cut=2600)
    sniff(ST["s16"] + .35, .10); perf(ST["s16"] + .1, .06, .16); steps(ST["s16"] + .7, ST["s17"], .34, .07)
    # ---------- Iban tras ella, callejón tras callejón
    steps(ST["s17"], ST["s18"], .28, .06); steps(ST["s17"] + .13, ST["s18"], .30, .05); heels(ST["s17"] + .1, ST["s18"], .62, .09); conga(ST["s17"] + .1, .05, 110)
    for k in range(8): pluck(ST["s18"] + .05 + k * .2, (220, 261.6, 311.1, 293.7)[k % 4], .05); conga(ST["s18"] + .05 + k * .2, .05, (120, 150)[k % 2])
    # ---------- Si corrían, no se acercaban. Si paraban, ella esperaba
    run(ST["s19"], ST["s20"] + .05, .15, .10); run(ST["s19"] + .07, ST["s20"], .17, .08); heels(ST["s19"] + .1, ST["s20"], .62, .10); pant(ST["s19"], ST["s20"], .04, .36); whoosh(ST["s19"] + .3, .5, .05); riser(ST["s19"] + .1, 1.6, .04, 1200)
    out *= 1 - .5 * window(ST["s20"] + .15, ST["s21"], .15); pant(ST["s20"] + .1, ST["s21"], .10, .4); silk(ST["s20"] + .5, 1.1, .06); glassn(wk(5, 14) - .05, 622.25, .06)
    # ---------- Hasta que no quedaban ni luces ni vecinos
    for k in range(5): off(ST["s21"] + .18 + k * .28, .11); glassn(ST["s21"] + .18 + k * .28, 660 * 2 ** (-k / 12), .025, .8)
    dog(ST["s21"] + .3, .03, 380); hush(ST["s22"] - .1, ST["s23"], .04); heart(ST["s22"], ST["s23"], .7, .6, .09, .12); exhale(ST["s22"] + .5, .8, .06)
    # ---------- Se detenía frente a una casa abandonada. O, según otros, en la puerta del cementerio
    heels(ST["s23"] + .1, ST["s23"] + 1.05, .45, .10); owl(ST["s23"] + .7, .07); creak(ST["s23"] + 1.0, 1.2, .10); gust(ST["s23"] + .2, 1.8, .05); leaves(ST["s23"], ST["s24"], .03, 10)
    perf(ST["s24"] + .1, .045, .17); steps(ST["s24"] + .1, ST["s25"], .36, .05); gust(ST["s24"], 1.4, .05)
    gate(ST["s25"] + .1, 1.45, .10); toll(wk(7, 14) - .1, .10, 87); eerie(ST["s25"], ST["s27"], .04)
    # ---------- Y entonces el perfume cambiaba
    perf(ST["s26"] + .02, .06, .13); perf_mal(wk(8, 4) - .2, .075, .16); hiss(wk(8, 4) - .1, 1.0, .03); termites(wk(8, 4), ST["s27"] + .1, .02, 26)
    # ---------- Ella se volvía, despacio. Y se levantaba el velo
    silk(ST["s27"] + .2, 1.3, .08); drag(ST["s27"] + .3, ST["s27"] + 1.0, .04); eerie(ST["s27"], ST["s30"], .042); heart(ST["s27"], ST["s30"], .8, .55, .06, .09); hush(ST["s28"], ST["s29"], .03)
    veilup(wk(9, 6) - .25, max(.6, ST["s30"] - wk(9, 6) + .1), .06); riser(wk(9, 6) - .2, 1.3, .035, 1500)
    # ---------- No había rostro. Había una calavera. Y un olor a tumba
    hot_wind(ST["s30"], 1.3, .06); rumble(ST["s30"], 1.4, .09, 34, 52); hiss(ST["s30"] + .1, .9, .04)
    bones(wk(10, 5) + .45, 5, .07); eerie(ST["s31"], ST["s33"], .05); perf_mal(ST["s32"] + .1, .032, .2, 4); gasp(ST["s32"] + .3, .06); heart(ST["s32"], ST["s33"], .45, .38, .07, .09); hot_wind(ST["s32"], 1.6, .03)
    # ---------- Unos morían del susto. Los pocos que volvieron, volvieron temblando
    body_fall(ST["s33"] + .38, .20); clank(ST["s33"] + .5, .05); hiss(wk(11, 3) + .15, .7, .08); hush(ST["s33"] + .6, ST["s34"], .04)
    rooster(ST["s34"] + .2, .05); steps(ST["s34"] + .1, ST["s35"], .4, .05); birds(ST["s34"], ST["s36"], .018, 2.4); exhale(ST["s34"] + .8, .8, .05)
    for q in np.arange(ST["s35"] + .05, ST["s36"] - .1, .075): ting(float(q), 1900 + 260 * rng.uniform(-1, 1), .014); place(burst(.03, 1500, 5200, 130), float(q), .028)
    pant(ST["s35"], ST["s36"], .045, .3)
    # ---------- Dicen que la mató un hombre. O que la abandonó. Por eso busca a los que andan buscando
    steps(ST["s36"] + .1, ST["s37"], .42, .10); creak(ST["s36"] + .3, .6, .03); pluck(wk(12, 3) - .04, 146.8, .08); pluck(wk(12, 3) + .1, 155.6, .05); wail(ST["s36"] + .3, 1.3, .015, 220)
    lap(ST["s37"], ST["s38"], .04); creak(ST["s37"] + .4, .7, .035); toll(ST["s37"] + .5, .06, 131); choir(ST["s37"], 1.5, .03, 220, .7)
    eerie(ST["s38"], ST["s39"], .05); perf(ST["s38"] + .55, .055, .12); choir3(ST["s38"], 2.2, .05, 110, .7); drum(wk(12, 17) - .05, .14, 66, .9); crackle(ST["s38"], ST["s39"], .015, 6)
    # ---------- MINIHISTORIA · un ciego vendía flores en la puerta del cementerio
    for k in range(3): ting(ST["s39"] + .1 + k * .2, 1568 * 2 ** (k / 12), .045)
    tiple(ST["s39"] + .1, ST["s43"] + .2, .34, .11, wet=.45, cut=3000); rustle(ST["s40"] + .3, .5, .05); glassn(ST["s40"] + .5, 880, .03); glassn(ST["s40"] + .8, 1046.5, .03); crackle(ST["s40"], ST["s46"], .014, 6); gate(ST["s41"] + .3, .8, .025)
    # ---------- Una noche, sus amigos vieron pasar a una mujer con velo, y la siguieron. «Ven, que huele a gloria»
    owl(ST["s42"] + .2, .04); laugh(ST["s42"] + .1, 185, 4, .035); gasp(ST["s42"] + .75, .06)
    heels(ST["s43"] + .1, ST["s44"], .6, .11); silk(ST["s43"] + .5, 1.6, .06); perf(ST["s43"] + .4, .05, .2); steps(wk(14, 11), ST["s44"] + .1, .3, .07); steps(wk(14, 11) + .14, ST["s44"] + .1, .32, .06)
    laugh(ST["s44"] + .15, 200, 5, .05); rustle(ST["s44"] + .1, .5, .07); rustle(ST["s44"] + .8, .5, .06); perf(ST["s44"] + .6, .045, .16)
    # ---------- Él levantó la cara, respiró… y no dio un paso
    out *= 1 - .6 * window(wk(15, 2) + .1, wk(15, 5) - .05, .2); sniff(wk(15, 4) - .02, .16); sniff(wk(15, 4) + .42, .09); glassn(wk(15, 4) + .1, 1244.5, .06); eerie(wk(15, 4), ST["s47"], .04)
    steps(ST["s46"] + .1, ST["s47"], .3, .05); thud(wk(15, 9) - .02, .20, 88, .3); woodknock(wk(15, 9) - .02, .14)
    # ---------- «Nardos y violetas», les dijo. «Son las que yo vendo»
    out *= 1 - .5 * window(wk(16, 0) - .3, wk(16, 3), .15); glassn(wk(16, 0) - .03, 880, .08); pluck(wk(16, 0) - .03, 440, .05); glassn(wk(16, 2) - .03, 1046.5, .08); pluck(wk(16, 2) - .03, 523.25, .05)
    toll(ST["s48"] + .1, .12, 87); eerie(ST["s48"], ST["s50"], .06); perf_mal(ST["s48"] + .5, .05, .2, 4)
    for k in range(3): thud(ST["s48"] + .38 + k * .26, .09, 130, .15); rustle(ST["s48"] + .3 + k * .26, .3, .05)
    # ---------- Nadie le hizo caso
    steps(ST["s49"], ST["s49"] + 1.6, .34, .07); steps(ST["s49"] + .12, ST["s49"] + 1.7, .36, .06); heels(ST["s49"] + .05, ST["s50"], .62, .08, .03); gust(ST["s49"] + .3, 1.8, .06)
    for k in range(3): off(ST["s49"] + .75 + k * .36, .12); boom(ST["s49"] + .75 + k * .36, .07, .9)
    # ---------- A la mañana siguiente, el ciego vendió todas sus flores
    church_bell(ST["s50"] + .1, .11, 262); church_bell(ST["s51"] + .5, .09, 262); birds(ST["s50"], ST["s52"], .016, 2.0); steps(ST["s50"], ST["s50"] + 1.4, .5, .05); murmur(ST["s50"], ST["s51"] + .4, .02, 1300)
    for k in range(4): rustle(wk(17, 10) - .1 + k * .27, .25, .06); glassn(wk(17, 10) - .1 + k * .27, (1046.5, 880, 698.5, 622.25)[k], .05)
    church_bell(wk(17, 13) + .1, .12, 262); choir3(wk(17, 10), 2.4, .035, 110, .7)
    # ---------- ¿Cuántas veces has seguido algo… sin verle la cara?
    pop(ST["s52"] + .15, .07); ting(ST["s52"] + .2, 1568, .05); perf(ST["s52"] + .3, .06, .22); heels(ST["s52"] + .2, ST["s53"], .62, .07, .10); heart(ST["s52"] + .8, ST["s54"], .7, .45, .06, .13); eerie(ST["s52"] + .8, ST["s54"] + .4, .05)
    veilup(ST["s53"] + .5, 1.3, .10); riser(ST["s53"] + .2, 1.6, .08, 1500)
    # ---------- cierre: la insignia, los tacones que se acercan… y ella se da la vuelta
    out *= 1 - .8 * window(ST["s54"] - .05, ST["s54"] + .25, .06); choir3(ST["s54"] + .6, 3.6, .045, 110, .7); perf(ST["s54"] + 1.9, .05, .24, 4); heels(ST["s54"] + 1.6, ST["s54"] + 3.3, .56, .05, .13); silk(ST["s54"] + 3.35, .7, .12); perf_mal(ST["s54"] + 4.0, .045, .2, 4)

    # ---------- capa «sting» (suena SOBRE la voz): solo la calavera, la caída del susto y la última vuelta
    main = out; out = np.zeros(N)
    tk = wk(10, 5) - .06; boom(tk, .50, 2.4); whoosh2(tk - .22, .3, .12, (300, 5200)); jaw(tk + .42, .22); wail(tk + .05, 1.2, .06, 233); ghost_voice(tk + .1, 1.2, .09, 98); rumble(tk, 1.6, .10, 34, 54)
    boom(ST["s33"] + .4, .26, 1.6)
    boom(ST["s54"] + 3.62, .24, 2.0)
    sting = out; out = main
    ve2 = lp(np.abs(voice), 7, 1); ve2 = ve2 / (np.percentile(ve2, 98) + 1e-9)
    sting = sting * (1 - 0.2 * np.clip(ve2 * 1.6, 0, 1))

    # ---------- ducking: la cama baja cuando habla la voz
    ve = lp(np.abs(voice), 7, 1); ve = ve / (np.percentile(ve, 98) + 1e-9)
    duck = 1 - 0.5 * np.clip(ve * 1.6, 0, 1)
    out = out * duck
    # huecos de silencio dramático: antes de «hasta que ella quiere», «despacio», «No había rostro», «respiró…», «y no dio un paso»
    out *= (1 - .35 * window(wk(0, 15) + .35, wk(0, 16) - .05, .12) - .45 * window(wk(9, 3) + .4, wk(9, 4) - .05, .15) - .5 * window(wk(10, 2) + .3, wk(10, 3) - .02, .1)
            - .3 * window(wk(16, 9) + .3, wk(17, 0) - .05, .12))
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
