"""Banda sonora sintetizada de Cantuña (ep. 25, no terror): cama cálida, cantería, fragua, diablillos y el tema de la piedra (cuatro notas a las que casi siempre les falta la última)."""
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


    # ---------- sonidos propios de El Dorado
    def drum(at, g=.2, f=105, d=.5):                        # tambor de tronco hueco con parche de cuero: golpe grave que cae + cuerpo de madera
        n = int(d * SR); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.exp(-tt * 40))) / SR) * np.exp(-tt * 9) + lp(burst(d, 120, 900, 30), 900) * .9 * (tt < .12) + .25 * np.sin(2 * np.pi * f * 2.1 * tt) * np.exp(-tt * 18)
        place(verb(x * np.minimum(1, tt / .003), .6, .2), at, g)
    def drums(a, b, per, g0=.1, g1=None, f=100, pat=(1.0, .0, .55, .0, .8, .55, .0, .6)):     # ritmo de tambores muiscas: compás de 8 pulsos
        g1 = g0 if g1 is None else g1; tt, k = a, 0
        while tt < b:
            acc = pat[k % len(pat)]
            if acc > 0: drum(tt + rng.uniform(0, .006), (g0 + (g1 - g0) * (tt - a) / max(.1, b - a)) * acc, f * (1.0 if acc > .7 else 1.22))
            tt += per; k += 1
    def conch(at, dur=1.8, g=.1, f=174):                    # caracola / fotuto: nota grave y áspera con vibrato lento y aire
        n = int(dur * SR); tt = np.arange(n) / SR
        fr = f * (1 + .01 * np.sin(2 * np.pi * 4.6 * tt) + .03 * np.exp(-tt * 6)); ph = 2 * np.pi * np.cumsum(fr) / SR
        w = sum(np.sin(h * ph) / h ** .9 for h in range(1, 8))
        x = lp(w, 2200, 2) * .8 + bp(rng.standard_normal(n), 350, 1800) * .25
        e = np.minimum(1, tt / .35) * np.minimum(1, (dur - tt) / .5)
        place(verb(x * e, 1.7, .4), at, g)
    def clank(at, g=.09):                                   # metal que choca (peto, espada)
        n = int(.5 * SR); tt = np.arange(n) / SR; f = float(rng.uniform(1500, 2400))
        x = sum(np.sin(2 * np.pi * f * m_ * tt) * np.exp(-tt * (14 + 9 * j)) for j, m_ in enumerate((1.0, 2.76, 5.4)))
        place(x, at, g); place(hp(burst(.03, 2500, 9000, 120), 2000), at, g * .8)
    def march(a, b, per, g=.1):                             # soldados que marchan: pasos pesados y metal cada dos pasos
        tt, k = a, 0
        while tt < b:
            step(tt + rng.uniform(0, .02), g * (1 if k % 2 == 0 else .8))
            if k % 2 == 0: clank(tt + .03, g * .55)
            tt += per; k += 1
    def pick(at, g=.12):                                    # pico contra la roca: golpe seco + ting metálico
        thud(at, g * .8, 110, .15); place(np.sin(2 * np.pi * rng.uniform(2300, 3200) * np.arange(int(.2 * SR)) / SR) * np.exp(-np.arange(int(.2 * SR)) / SR * 38), at, g * .5)
        place(burst(.1, 600, 5000, 40), at, g * .5)
    def rockfall(a, b, g=.2):                               # derrumbe: retumbo, piedras que ruedan y golpean, polvo
        n = int((b - a) * SR); tt = np.arange(n) / SR
        place((lp(rng.standard_normal(n), 200, 2) * 1.6 + bp(rng.standard_normal(n), 300, 2200) * .5) * np.minimum(1, tt / .2) * np.exp(-tt / ((b - a) * .55)), a, g)
        tk = a
        while tk < b - .3: thud(tk, g * rng.uniform(.4, 1.0) * np.exp(-(tk - a) / ((b - a) * .7)), float(rng.uniform(55, 120)), .25); tk += rng.exponential(.11)
    def cascade(a, b, g=.1):                                # cascada: ruido ancho con vibración rápida y base grave
        n = int((b - a) * SR); tt = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 500, 6500) * (.75 + .25 * np.sin(2 * np.pi * 7 * tt)) + lp(rng.standard_normal(n), 220, 2) * .8
        place(x * np.minimum(1, tt / .5) * np.minimum(1, (n / SR - tt) / .4), a, g)
    def blow(at, dur=.5, g=.08):                            # soplido (polvo de oro por la caña)
        n = int(dur * SR); tt = np.arange(n) / SR
        place(hp(rng.standard_normal(n), 1200) * np.hanning(n) ** 1.3 * .8 + bp(rng.standard_normal(n), 300, 1400) * np.hanning(n) * .35, at, g)
    def brush(a, b, per, g=.05):                            # pinceladas de resina: roces largos
        tt = a
        while tt < b:
            n = int(per * .85 * SR); place(bp(rng.standard_normal(n), 500, 3200) * np.hanning(n) ** 1.4, tt, g * rng.uniform(.7, 1.0)); tt += per
    def dust_fall(a, b, g=.04):                             # lluvia fina de partículas de oro: tintineos diminutos y aire
        tt = a
        while tt < b: ting(tt, float(rng.uniform(3000, 6500)), g * rng.uniform(.3, 1.0)); tt += rng.exponential(.09)
        n = int((b - a) * SR); place(hp(rng.standard_normal(n), 4500) * np.minimum(1, np.arange(n) / (SR * .3)) * np.minimum(1, (n - np.arange(n)) / (SR * .3)) * .12, a, g)
    def scrub(a, b, g=.05):                                 # frotar las manos en el agua
        n = int((b - a) * SR); tt = np.arange(n) / SR
        place(bp(rng.standard_normal(n), 400, 3500) * (.5 + .5 * np.sin(2 * np.pi * 3.6 * tt) ** 2) * np.minimum(1, tt / .1) * np.minimum(1, (n / SR - tt) / .1), a, g)

    # ---------- sonidos propios de María Lionza (selva, coro de la reina, maracas, ceremonia, anaconda, danta)
    def choir(at, dur=2.4, g=.08, f=196, wet=.5):          # «ah» de coro suave: armónicos con formantes, vibrato leve, ataque lento (la presencia de la reina)
        n = int(dur * SR); tt = np.arange(n) / SR
        ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 5.2 * tt + f))) / SR
        w = sum(np.sin(h * ph) / h ** .7 for h in range(1, 13))
        x = bp(w, 480, 1150) * .9 + bp(w, 1750, 3100) * .3 + lp(w, 380, 1) * .35
        x = x * np.minimum(1, tt / (dur * .4)) * np.minimum(1, (dur - tt) / (dur * .45))
        place(verb(x, 2.2, wet), at, g)
    def choir3(at, dur=2.6, g=.08, f=196, wet=.5):         # tres voces en acorde mayor (1, 5/4, 3/2)
        for m_, gg in ((1.0, 1.0), (1.25, .8), (1.5, .7)): choir(at + rng.uniform(0, .05), dur, g * gg, f * m_, wet)
    def maracas(a, b, per=.19, g=.05):                      # maracas: golpecitos de grano con acento cada 3
        tt, k = a, 0
        while tt < b:
            n = int(.08 * SR); place(hp(rng.standard_normal(n), 4200) * np.exp(-np.arange(n) / SR * 48), tt + rng.uniform(0, .006), g * (1.0 if k % 3 == 0 else .55)); tt += per; k += 1
    def cicadas(a, b, g=.03):                               # cigarras de la selva de día: zumbido agudo que sube y baja
        n = int((b - a) * SR); tt = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 3400, 7200) * (.55 + .45 * np.sin(2 * np.pi * .21 * tt + 1) ** 2) * (.7 + .3 * np.sin(2 * np.pi * 34 * tt))
        place(x * np.minimum(1, tt / 1.0) * np.minimum(1, (n / SR - tt) / 1.0), a, g)
    def tapir_steps(a, b, per=.78, g=.09):                  # pasos pesados y sordos de la danta, con hojarasca
        tt, k = a, 0
        while tt < b:
            thud(tt + rng.uniform(0, .02), g * (1 if k % 2 == 0 else .75), float(rng.uniform(70, 96)), .24); place(bp(rng.standard_normal(int(.14 * SR)), 1500, 5200) * np.hanning(int(.14 * SR)), tt + .03, g * .3); tt += per; k += 1
    def hiss_slither(a, b, g=.06):                          # la anaconda se desliza: siseo de escamas sobre hojas y agua
        n = int((b - a) * SR); tt = np.arange(n) / SR
        x = hp(rng.standard_normal(n), 2400) * (.5 + .5 * np.sin(2 * np.pi * 1.3 * tt) ** 2) * .6 + bp(rng.standard_normal(n), 300, 1600) * (.4 + .6 * np.sin(2 * np.pi * 1.3 * tt + 1.2) ** 2) * .5
        place(x * np.minimum(1, tt / .3) * np.minimum(1, (n / SR - tt) / .4), a, g)
    def candle_on(at, g=.06):                               # una vela que se enciende: chasquido de fósforo + soplido de llama
        place(burst(.05, 2000, 8000, 120) * 1.2, at, g); place(lp(burst(.5, 200, 1800, 5), 1800) * np.hanning(int(.5 * SR)), at + .03, g * .8); ting(at + .05, float(rng.choice([1319, 1568, 1760])), g * .45)
    def clap_rhythm(a, b, per=.5, g=.04):                   # palmas de la fiesta
        tt, k = a, 0
        while tt < b:
            place(bp(rng.standard_normal(int(.05 * SR)), 900, 4200) * np.exp(-np.arange(int(.05 * SR)) / SR * 60), tt, g * (1 if k % 2 == 0 else .65)); tt += per; k += 1
    def sunrise(at, dur=2.2, g=.06):                        # amanecer: barrido agudo suave + campanitas en cascada
        riser(at, dur * .7, g * 1.2, 1800)
        for k in range(8): ting(at + dur * .3 + k * .16, 880 * 2 ** (k / 4.0), g * (.4 + .6 * k / 8))


    # ---------- sonidos propios de Kerepakupai Merú
    def plane(a, b, g=.05, f0=86):                          # avioneta de hélice: armónicos con paso de pala (~26 Hz), aire y Doppler suave en el cruce
        n = int((b - a) * SR); tt = np.arange(n) / SR; u = tt / max(.1, b - a)
        f = f0 * (1 + .13 * np.tanh((.55 - u) * 5)); ph = 2 * np.pi * np.cumsum(f) / SR
        w = sum(np.sin(h * ph) / h ** .85 for h in range(1, 10)) * (.62 + .38 * np.sin(2 * np.pi * 26 * tt))
        x = lp(w, 1100, 2) * .9 + bp(rng.standard_normal(n), 160, 1400) * .3
        place(x * np.sin(np.pi * np.clip(u * .96 + .02, 0, 1)) ** .9 * np.minimum(1, tt / .5), a, g)
    def stamp(at, g=.12):                                   # sello sobre el mapa: golpe seco, papel y un tintineo
        thud(at, g, 92, .26); place(lp(burst(.07, 500, 4200, 55), 4200), at, g * .7); rustle(at + .02, .22, g * .3); ting(at + .05, 1319, g * .25)
    def glide_choir(at, dur=3.2, g=.07, f0=196, f1=392, wet=.55):     # coro «ah» que SUBE de tono (el agua que sube): tres voces en acorde mayor
        n = int(dur * SR); tt = np.arange(n) / SR
        for m_, gg in ((1.0, 1.0), (1.25, .8), (1.5, .7)):
            f = f0 * m_ * (f1 / f0) ** ((tt / dur) ** 1.2) * (1 + .004 * np.sin(2 * np.pi * 5.1 * tt))
            ph = 2 * np.pi * np.cumsum(f) / SR; w = sum(np.sin(h * ph) / h ** .7 for h in range(1, 11))
            x = (bp(w, 480, 1250) * .9 + bp(w, 1750, 3200) * .3 + lp(w, 420, 1) * .3) * np.minimum(1, tt / (dur * .3)) * np.minimum(1, (dur - tt) / (dur * .35))
            place(verb(x, 2.2, wet), at + rng.uniform(0, .05), g * gg)
    def mist(at, dur=1.8, g=.06):                           # neblina que se levanta: aire suave que sube de tono
        n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur
        place((bp(rng.standard_normal(n), 400, 2600) * (1 - u) + bp(rng.standard_normal(n), 1800, 7000) * u * .8) * np.hanning(n) ** 1.1, at, g)

    # ---------- sonidos propios de Amalivaca
    def stone_drum(at, g=.2, f=74, d=1.5):                  # el «tambor» de Amalivaca: piedra hueca, golpe grave con cola larga y un parcial de roca
        n = int(d * SR); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * np.cumsum(f * (1 + .28 * np.exp(-tt * 30))) / SR) * np.exp(-tt * 4.2) + .3 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 9) + .12 * np.sin(2 * np.pi * f * 5.1 * tt) * np.exp(-tt * 20)
        m = int(.06 * SR); x[:m] += lp(burst(.06, 200, 1600, 60), 1600)[:m] * .7
        place(verb(x * np.minimum(1, tt / .003), 1.8, .35), at, g)
    def carve(a, b, g=.05, per=.16):                        # raspar la roca: trazos cortos y ásperos
        tt = a
        while tt < b:
            n = int(per * .85 * SR); u = np.arange(n) / n
            place((bp(rng.standard_normal(n), 1400, 5200) + .5 * bp(rng.standard_normal(n), 500, 1300)) * np.sin(np.pi * u) ** .7 * (.7 + .3 * np.sign(np.sin(2 * np.pi * 70 * u * per))), tt, g * rng.uniform(.6, 1.0)); tt += per
    def flood(a, b, g=.1):                                  # la creciente: agua grave que sube y se ensancha
        n = int((b - a) * SR); tt = np.arange(n) / SR; u = tt / (b - a)
        x = lp(rng.standard_normal(n), 240, 2) * 1.5 + bp(rng.standard_normal(n), 240, 1500) * (.25 + .75 * u) + bp(rng.standard_normal(n), 1500, 5000) * u ** 2 * .35
        place(x * np.minimum(1, tt / .8) * np.minimum(1, (n / SR - tt) / .7) * (.8 + .2 * np.sin(2 * np.pi * .7 * tt)), a, g)
    def fruit(at, g=.1):                                    # fruto de moriche que cae en la tierra: golpe hueco y dos rebotes
        for off, k in ((0, 1.0), (.17, .45), (.27, .22)): thud(at + off, g * k, 150, .14); place(burst(.04, 700, 3000, 80), at + off, g * k * .35)
    def plop(at, g=.06, f=520):                             # semilla que entra en el agua: gota redonda + anillo
        n = int(.16 * SR); tt = np.arange(n) / SR
        place(verb(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.5 * tt / .16)) / SR) * np.exp(-tt * 24), .9, .35), at, g); place(burst(.12, 900, 5000, 40), at, g * .3)
    def sprout(at, dur=.8, g=.05):                          # algo que nace: crujido vegetal, aire y escala que sube
        creak(at, dur * .7, g * .5); riser(at, dur, g * .5, 1400)
        for k in range(6): ting(at + k * dur / 6, 523.25 * 2 ** ((0, 4, 7, 12, 16, 19)[k] / 12), g * (.5 + .1 * k))
    def laugh(at, f0=190, k=5, g=.05, per=.17):             # risa «ja, ja, ja»: pulsos de voz con formantes y aire, cada vez más bajos
        for i in range(k):
            n = int(per * .8 * SR); tt = np.arange(n) / SR; f = f0 * (1.12 - .05 * i) * (1 + .10 * np.exp(-tt * 18)); ph = 2 * np.pi * np.cumsum(f) / SR
            w = sum(np.sin(h * ph) / h ** .8 for h in range(1, 12))
            x = bp(w, 620, 980) + .55 * bp(w, 1150, 1600) + .3 * lp(w, 350, 1) + bp(rng.standard_normal(n), 900, 3200) * np.exp(-tt * 28) * 1.0
            place(verb(x * np.minimum(1, tt / .012) * np.exp(-tt * 9), .5, .2), at + i * per * rng.uniform(.96, 1.04), g * (1 - .1 * i))
    def rows(a, b, per, g=.045):                            # remos acompasados
        tt = a
        while tt < b: oar(tt, g * rng.uniform(.8, 1.0)); tt += per
    def fires(a, b, g=.02): crackle(a, b, g, 9)

    # ---------- sonidos propios de El Relámpago del Catatumbo (el relámpago NO suena: lleva una nota de luz, nunca un trueno)
    PENTA = (0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24)
    def glow(at, dur=1.6, g=.06, f=196):                    # la luz que crece dentro de la nube: acorde mayor de vidrio que se hincha y se va, con aire muy suave
        n = int(dur * SR); tt = np.arange(n) / SR; e = np.minimum(1, tt / .16) * np.exp(-np.maximum(0, tt - .16) * 2.6 / dur * 1.3)
        x = sum(a_ * np.sin(2 * np.pi * f * m_ * tt + .25 * np.sin(2 * np.pi * 5 * tt)) for m_, a_ in ((1, .8), (1.5, .5), (2.5, .35), (4, .16), (6, .06)))
        place(verb((x + bp(rng.standard_normal(n), 900, 4200) * .10) * e, 1.8, .5), at, g)
    def cocuyos(a, b, g=.022, dens=6, f=1046.5):            # cocuyos: chispas de nota pentatónica muy breves, dispersas
        tt = a
        while tt < b:
            n = int(.5 * SR); u = np.arange(n) / SR; fr = f * 2 ** (int(rng.choice(PENTA[:9])) / 12)
            place(verb(np.sin(2 * np.pi * fr * u) * np.exp(-u * 13) * np.minimum(1, u / .006), .7, .4), tt, g * rng.uniform(.35, 1.0)); tt += rng.exponential(1 / dens)
    def fly(at, dur=.7, g=.02, f=210):                      # aleteo de un cocuyo que pasa: zumbido suave
        n = int(dur * SR); u = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + .12 * np.sin(2 * np.pi * 2.3 * u))) / SR
        place(lp(sum(np.sin(h * ph) / h for h in range(1, 7)), 1500, 1) * np.hanning(n) * (.7 + .3 * np.sin(2 * np.pi * 31 * u)), at, g)
    def lid(at, g=.07):                                     # tapa de lata que gira y se suelta del vidrio
        for k in range(3): place(bp(rng.standard_normal(int(.10 * SR)), 1800, 6500) * np.hanning(int(.10 * SR)), at + k * .13, g * .6)
        place(burst(.06, 1500, 7000, 70), at + .42, g); ting(at + .43, 2637, g * .55); ting(at + .45, 1975, g * .35)
    def jar(at, g=.05): ting(at, 1568, g); ting(at + .02, 2349, g * .5); thud(at, g * .5, 170, .12)      # el frasco se apoya
    def sail(a, b, g=.04):                                  # vela y casco: lona que respira, madera, agua en la proa
        wake(a, b, g); tt = a + .3
        while tt < b: creak(tt, .6, g * .6); tt += 1.7
    def pluck(at, f, g=.05, d=1.4): place(verb(ks(f, d), 1.2, .4), at, g)                                # una nota de cuerda suelta
    def pencil(a, b, g=.03, per=.062):                      # lápiz que cuenta rayitas
        tt = a
        while tt < b: place(bp(rng.standard_normal(int(per * .7 * SR)), 2200, 7000) * np.hanning(int(per * .7 * SR)), tt, g * rng.uniform(.6, 1)); tt += per

    # ---------- sonidos propios de Cantuña
    def quill(at, dur=1.4, g=.05):                          # pluma que escribe: rasguños cortos y rítmicos
        tt_ = at
        while tt_ < at + dur:
            m = int(rng.uniform(.04, .11) * SR); place(bp(rng.standard_normal(m), 2200, 7500) * np.hanning(m) ** .8, tt_, g * rng.uniform(.5, 1.0)); tt_ += rng.uniform(.07, .16)
    def giggle(at, n=3, g=.05, f0=950, wet=.3):             # risita de niño/duende: «ji ji ji», sílabas cortas con tono que baja y aire
        tk = at
        for k in range(n):
            d_ = .1 + .02 * (k % 2); m = int(d_ * SR); tt = np.arange(m) / SR
            f = f0 * (1.12 - .28 * tt / d_) * (1 - .03 * k); ph = 2 * np.pi * np.cumsum(f) / SR
            v = sum(np.sin(h * ph) / h ** 1.1 for h in range(1, 8)) + bp(rng.standard_normal(m), 2500, 7000) * .25
            v = bp(v, 600, 4200) * np.sin(np.pi * tt / d_) ** 1.3
            sig = verb(v, .8, wet) if wet else v
            place(sig, tk, g); tk += .15 + .02 * rng.uniform(-1, 1)
    def church_bell(at, g=.1, f=392, dur=3.4):               # campana de bronce de la iglesia: parciales inarmónicos con caída distinta + reverb
        n = int(dur * SR); tt = np.arange(n) / SR
        parts = ((.5, .55, 1.1), (1.0, 1.0, 1.8), (1.2, .7, 2.2), (1.5, .35, 2.8), (2.0, .55, 3.4), (2.5, .3, 4.2), (3.0, .25, 5.0), (4.05, .2, 6.2))
        x = sum(np.sin(2 * np.pi * f * m_ * tt) * a_ * np.exp(-tt * dc) for m_, a_, dc in parts)
        m = int(.012 * SR); x[:m] *= np.linspace(0, 1, m); x = x / (np.max(np.abs(x)) + 1e-9)
        place(verb(x, 1.6, .3), at, g * .55)
    def conga(at, g=.1, f=150, slap=False):                  # tambor de cuero: golpe con caída de tono (o palmada seca)
        n = int(.38 * SR); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * (f * (1 + .35 * np.exp(-tt * 40))) * tt) * np.exp(-tt * (30 if slap else 15))
        x = x + bp(rng.standard_normal(n), 900, 4500) * np.exp(-tt * (55 if slap else 90)) * (.7 if slap else .35)
        place(x, at, g)
    def stone_step(at, g=.14):                              # bota sobre piedra: golpe sordo + clic de suela + eco de callejón
        n = int(.2 * SR); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * (150 - 60 * tt / .2) * tt) * np.exp(-tt * 38) * .9 + lp(burst(.2, 80, 600, 30), 700) * .9
        c = burst(.03, 1800, 6500, 160) * .9; x[:len(c)] += c
        place(x, at, g); place(lp(x, 2600, 1), at + .19, g * .4); place(lp(x, 1800, 1), at + .37, g * .18)
    def block(at, g=.12, big=1.0):                          # un sillar que se asienta: golpe sordo de piedra, roce y polvillo
        n = int(.34 * SR); u = np.arange(n) / SR
        x = np.sin(2 * np.pi * (118 / big - 40 * u) * u) * np.exp(-u * 26) + .55 * np.sin(2 * np.pi * 268 / big * u) * np.exp(-u * 48) + lp(rng.standard_normal(n), 900, 1) * np.exp(-u * 40) * .9
        place(x, at, g); place(burst(.05, 1400, 5200, 90), at, g * .55); place(bp(rng.standard_normal(int(.22 * SR)), 1800, 5200) * np.exp(-np.arange(int(.22 * SR)) / SR * 16), at + .05, g * .12)
    def chisel(at, g=.08, f=2350):                          # cincel: ting metálico corto + golpe de piedra
        n = int(.4 * SR); u = np.arange(n) / SR
        place(verb((np.sin(2 * np.pi * f * u) + .6 * np.sin(2 * np.pi * f * 1.51 * u) + .3 * np.sin(2 * np.pi * f * 2.76 * u)) * np.exp(-u * 24), .5, .25), at, g * .5); place(burst(.05, 700, 3600, 80), at, g)
    def anvil(at, g=.12, f=1180):                           # martillo sobre el yunque: ataque brillante y campaneo largo
        n = int(1.5 * SR); u = np.arange(n) / SR
        x = sum(a_ * np.sin(2 * np.pi * f * m_ * u) * np.exp(-u * dc) for m_, a_, dc in ((1, 1, 4.2), (1.47, .7, 5.5), (2.09, .6, 7), (2.94, .4, 9), (4.2, .25, 13)))
        place(verb(x, 1.0, .25), at, g * .5); place(burst(.05, 900, 6500, 90), at, g); thud(at, g * .8, 120, .16)
    def gatefall(at, g=.2):                                 # la reja cae: hierro pesado que retumba en piedra
        whoosh(at - .3, .3, g * .35); thud(at, g * 1.5, 70, .5); clank(at, g * .6); clank(at + .05, g * .4); anvil(at + .01, g * .32, 420); place(verb(lp(burst(.5, 80, 900, 9), 800), 1.6, .5), at, g * .8)
    def chain(at, k=5, g=.04):
        for q in range(k): place(burst(.05, 2200, 7600, 70), at + q * .09 * rng.uniform(.7, 1.2), g * rng.uniform(.6, 1)); ting(at + q * .09, 2100 + 260 * (q % 3), g * .22)
    PIZ = (293.66, 277.18, 220.0, 233.08, 174.61, 164.81, 146.83)      # el tema del diablo: pizzicato que baja con un semitono burlón (elegante, sin susto)
    def diabolo(at, g=.09, per=.2, n=7, wet=.35):
        for q in range(n): f = PIZ[q % 7]; place(verb(ks(f, .55, .992), 1.0, wet), at + q * per, g * (1.0 if q % 2 == 0 else .75)); place(verb(ks(f / 2, .5, .99), .8, wet), at + q * per, g * .5)
        clack(at + n * per, g * .5)
    def clack(at, g=.05): place(verb(burst(.05, 900, 3400, 75), .5, .3), at, g); place(burst(.04, 900, 3400, 75), at + .09, g * .6)      # chasquido de dedos / castañuela
    CUA = (523.25, 659.25, 783.99, 1046.5)                               # el tema de la piedra: cuatro notas… y casi siempre falta la última
    def tres(at, g=.05, per=.17, n=3, oct_=1.0):
        for q in range(n): place(verb(ks(CUA[q] * oct_, 1.2), 1.4, .45), at + q * per, g); ting(at + q * per, CUA[q] * 2 * oct_, g * .45)
    def scurry(a, b, per=.07, g=.03):                       # patitas de diablillo sobre losas
        tt = a
        while tt < b: place(burst(.04, 1100, 4200, 100), tt, g * rng.uniform(.5, 1)); place(lp(burst(.04, 120, 600, 60), 600), tt, g * .8); tt += per * rng.uniform(.75, 1.25)
    def chispa(at, g=.05): place(bp(rng.standard_normal(int(.3 * SR)), 3000, 9500) * np.exp(-np.arange(int(.3 * SR)) / SR * 15), at, g)
    def burn(at, dur=1.0, g=.06): place(bp(rng.standard_normal(int(dur * SR)), 700, 5200) * np.hanning(int(dur * SR)), at, g); crackle(at, at + dur, g * .9, 24)
    def cape(at, g=.08): whoosh2(at, .5, g, (180, 1500)); place(lp(rng.standard_normal(int(.4 * SR)), 500, 1) * np.hanning(int(.4 * SR)), at + .05, g)
    def zampona(at, f, dur=1.0, g=.05):                     # zampoña andina: soplo y nota, con ataque de aire
        n = int(dur * SR); u = np.arange(n) / SR; e = np.minimum(1, u / .05) * np.minimum(1, (dur - u) / .18)
        x = np.sin(2 * np.pi * f * u + .10 * np.sin(2 * np.pi * 4.8 * u) * np.minimum(1, u / .4)) + .28 * np.sin(2 * np.pi * 3 * f * u) + .08 * np.sin(2 * np.pi * 5 * f * u) + bp(rng.standard_normal(n), max(200, f * .8), min(9000, f * 3.2)) * (.16 + .5 * np.exp(-u * 26))
        place(verb(x * e, 1.6, .4), at, g)
    def zampo(at, seq, per=.3, g=.05):
        for q, f in enumerate(seq):
            if f: zampona(at + q * per, f, per * 1.25, g)

    # ---------- cama: pad cálido, brisa del Pichincha, noche con grillos; el corral y la plaza de día; interior de casa en la minihistoria
    out = np.zeros(N)
    chords = [(65.4, 130.8, 164.8, 196.0), (55.0, 110.0, 164.8, 220.0), (43.7, 87.3, 130.8, 174.6), (49.0, 98.0, 146.8, 196.0)]
    seg = 12.0; pad = np.zeros(N)
    for k, ch in enumerate(chords * int(END / (seg * 4) + 2)):
        a = k * seg
        if a >= END: break
        n = int(min(seg + 4, END - a) * SR); tt = np.arange(n) / SR
        e = np.minimum(1, tt / 4) * np.minimum(1, (seg + 4 - tt) / 4)
        v = sum(np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.17 * tt + f)) * (0.5 / (1 + j)) + 0.25 * np.sin(2 * np.pi * f * 2.003 * tt) for j, f in enumerate(ch))
        sl = slice(int(a * SR), int(a * SR) + n); pad[sl] += (v * e)[:len(pad[sl])]
    pad = lp(pad, 1000, 2)
    SC = lambda a, b: ["s%02d" % k for k in range(a, b + 1)]
    out += pad * (0.05 + 0.06 * mask(SC(1, 8) + SC(18, 19) + SC(31, 33) + SC(38, 43) + SC(47, 52), .9))
    wind = bp(noise(), 120, 900, 2) * (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    out += wind * (0.016 + 0.045 * mask(["s09", "s10", "s11", "s12", "s13", "s24", "s29", "s44"], 1.5))
    gate = (np.sin(2 * np.pi * 38 * t) > 0.2) * (np.sin(2 * np.pi * 2.2 * t) > -0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.31 * t))
    cr = np.sin(2 * np.pi * 4300 * t) * lp(gate.astype(float), 120, 1) * 0.5 + np.sin(2 * np.pi * 5100 * t) * lp(np.roll(gate, 9000).astype(float), 120, 1) * 0.3
    out += cr * 0.028 * mask(["s09"] + SC(11, 17) + SC(20, 21) + SC(24, 29) + SC(44, 46), 1.2)

    # ---------- gancho: «Frente a una iglesia de Quito falta una piedra. Y esa piedra… vale un alma.»
    church_bell(.12, .12, 392); church_bell(1.0, .06, 392); wings(.2, 1.6, .045); birds(.1, ST["s02"], .022, 3); tres(ST["s02"] + .2, .075, .2)
    choir3(ST["s03"] + .1, 2.4, .05, 196, .6); shimmer(ST["s03"] + .2, 1.6, .05); tres(ST["s03"] + .5, .035, .26, 3, .5)
    creak(ST["s04"] + .1, .5, .03); ting(wk(0, 14) - .05, 988, .05); glow(wk(0, 14) - .05, 1.5, .08, 220); drum(wk(0, 14) - .04, .12, 78)
    # ---------- es el atrio de San Francisco, en Ecuador
    zampo(ST["s05"] + .1, (392, 440, 523.25, 0, 587.33, 523.25, 440, 392), .32, .05); murmur(ST["s05"], ST["s06"], .028, 1500); coo(ST["s05"] + .4, .03); coo(ST["s05"] + 1.7, .025); steps(ST["s05"] + .1, ST["s05"] + 2.5, .3, .05); drum(ST["s05"] + .1, .1, 96)
    # ---------- cuentan que Cantuña, un indígena quiteño, prometió construirlo en seis meses
    for k, q in enumerate((.1, .62, 1.14, 1.66, 2.2)): chisel(ST["s06"] + q, .045 if k % 2 else .06)
    drum(wk(1, 10) - .05, .14, 88); zampona(wk(1, 10) - .05, 293.66, 1.2, .04); pluck(wk(1, 14) - .04, 220, .05)
    for k in range(6): ting(ST["s07"] + .35 + k * .24, 523.25 * 2 ** ((0, 2, 4, 7, 9, 12)[k] / 12), .045)
    drum(wk(1, 17) - .04, .13, 84); choir(wk(1, 17), 1.6, .03, 196, .5)
    # ---------- cargó, midió, talló
    for k in range(3): whoosh(wk(2, k) - .2, .3, .07); drum(wk(2, k) - .04, .13, (84, 96, 108)[k])
    for q in (.1, .55, 1.0): stone_step(ST["s08"] + q, .07)
    pluck(wk(2, 1), 440, .05); ting(wk(2, 1) + .3, 1319, .03); chisel(wk(2, 2) + .38, .13); chisel(wk(2, 2) + .83, .12)
    # ---------- pero el plazo se acababa; y si no cumplía, la cárcel
    for k in range(5): ting(ST["s09"] + .14 + k * .24, 523.25 * 2 ** (-(0, 2, 4, 7, 9)[k] / 12), .05); clack(ST["s09"] + .14 + k * .24, .02)
    heart(ST["s09"] + .3, ST["s10"] + 1.5, .8, .6, .05, .09); chain(ST["s10"] + .3, 6, .035); lap(ST["s10"], ST["s11"], .012)
    gatefall(wk(2, 15) - .05, .23); out *= 1 - .6 * window(wk(2, 15) + .55, ST["s11"] + .2, .15)
    # ---------- la última noche, entre las piedras, oyó una voz a su espalda: «Yo te lo termino»
    owl(ST["s11"] + .25, .06); fires(ST["s11"], ST["s14"], .022); pluck(ST["s11"] + .15, 146.8, .05); creak(ST["s12"] + .2, .8, .025); riser(ST["s12"] + .1, 1.5, .035, 1200)
    out *= 1 - .8 * window(wk(3, 7) - .1, wk(3, 12) - .12, .2); ghostly = wk(3, 8); place(verb(bp(rng.standard_normal(int(.9 * SR)), 500, 2600) * np.hanning(int(.9 * SR)), 1.6, .6), ghostly, .035); ting(ghostly, 311, .04)
    cape(ST["s14"] + .1, .07); diabolo(wk(3, 12) + .02, .095, .165, 7)
    # ---------- era el diablo. Y el precio, su alma
    boom(ST["s15"] + .15, .2, 1.4); cape(ST["s15"] + .05, .10); drum(wk(4, 2) - .05, .18, 66, .9); diabolo(wk(4, 2) + .15, .085, .15, 7, .45)
    for k in range(5): giggle(ST["s15"] + .5 + k * .13, 2, .012, 1100 + 90 * k, .5)
    t_ = wk(4, 6) - .05; cape(ST["s16"] + .1, .05); glow(ST["s16"] + .5, 1.6, .08, 293.7); shimmer(ST["s16"] + .6, 1.6, .045); choir(t_, 2.0, .05, 293.7, .65); drum(t_ + .24, .12, 62, .9)
    # ---------- Cantuña puso una condición: al salir el sol no podía faltar ni una sola piedra
    pluck(wk(5, 0) - .04, 220, .055); pluck(wk(5, 2) - .04, 293.7, .055); conga(wk(5, 3) - .04, .11, 130); fires(ST["s17"], ST["s18"], .02)
    sunrise(ST["s18"], 1.6, .06); rooster(ST["s18"] + .1, .045); church_bell(ST["s18"] + .5, .05, 523)
    for k in range(14): block(ST["s19"] + .14 + k * .075, .045 + .002 * k, 1.0)
    out *= 1 - .55 * window(wk(5, 13) - .05, wk(5, 14) - .09, .1); whoosh(wk(5, 14) - .42, .35, .08); block(wk(5, 14) + .02, .30, 1.35); thud(wk(5, 14) + .02, .22, 62, .5); tres(wk(5, 14) + .1, .06, .05, 4, .5)
    # ---------- firmó. Y la plaza se llenó de diablillos
    quill(ST["s20"] + .06, .66, .12); thud(ST["s20"] + .85, .08, 90, .2)
    for k, (q, f0) in enumerate(((.1, 1000), (.35, 1250), (.7, 900), (1.0, 1350), (1.35, 1100), (1.7, 1250))): giggle(ST["s21"] + q, 3, .032, f0, .3)
    scurry(ST["s21"], ST["s22"], .05, .045)
    for k in range(10): conga(ST["s21"] + .1 + k * .24, .07 + .006 * k, (150, 190, 120)[k % 3], k % 4 == 3)
    for k in range(4): thud(ST["s21"] + .72 + .25 * k, .06, 160, .1); pluck(ST["s21"] + .5 + .25 * k, (293.7, 311.1, 349.2, 370)[k], .05)
    # ---------- lo que a él le costó meses, ellos lo hacían en horas
    out *= 1 - .45 * window(ST["s22"] + .1, ST["s23"] - .05, .2)
    for q in (.1, .6, 1.1, 1.6): stone_step(ST["s22"] + q, .12); creak(ST["s22"] + q + .1, .3, .012)
    for k in range(6): ting(ST["s22"] + .12 + k * .25, 440 * 2 ** (-k / 12), .03)
    for k in range(6): block(ST["s23"] + .31 + k * .24, .14, 1.0 + .04 * k)
    for k in range(17): conga(ST["s23"] + .05 + k * .12, .07, (190, 120, 150)[k % 3], k % 4 == 2)
    for q in (.15, .7, 1.2, 1.6): giggle(ST["s23"] + q, 3, .026, 1150 + 200 * (q % .5), .25)
    scurry(ST["s23"], ST["s24"], .055, .035); diabolo(ST["s23"] + .1, .05, .12, 14, .2)
    # ---------- Cantuña veía crecer el muro… y entendió lo que había firmado
    for k in range(7): block(ST["s24"] + .27 + k * .27, .15 + .015 * k, 1.1 + .05 * k)
    for k in range(8): conga(ST["s24"] + .1 + k * .27, .06, (150, 110)[k % 2])
    riser(ST["s24"] + .6, 2.0, .04, 1400); burn(ST["s25"] + .1, 1.6, .035); heart(ST["s25"], ST["s26"], .7, .55, .07, .12); boom(wk(8, 10) - .08, .14, 1.0); pluck(wk(8, 10) - .06, 146.8, .07); pluck(wk(8, 10) + .1, 155.6, .05)
    out *= 1 - .7 * window(wk(8, 10) + .55, ST["s26"] + .1, .15)
    # ---------- entonces, cuando nadie miraba, tomó una piedra. Y la escondió
    for q, f in ((.4, 392), (1.05, 440), (1.55, 392), (1.95, 466)): pluck(ST["s26"] + q, f, .045, .5); clack(ST["s26"] + q, .015)
    scurry(ST["s26"], ST["s26"] + 1.4, .075, .025); drag(ST["s27"] + .15, ST["s27"] + .75, .05); tres(wk(9, 6) - .05, .075, .13); shimmer(ST["s27"] + .5, 1.0, .03)
    whoosh2(ST["s28"] + .1, .35, .09, (300, 2200)); rustle(ST["s28"] + .35, .4, .06); thud(ST["s28"] + .5, .07, 140, .12); scurry(ST["s28"] + .4, ST["s29"], .08, .03); giggle(ST["s28"] + .75, 2, .022, 1200, .2)
    # ---------- casi al amanecer, el diablo vino a cobrar
    choir(ST["s29"], 3.0, .03, 147, .6)
    for q in (.3, .75, 1.2, 1.65): stone_step(ST["s29"] + q, .13); clack(ST["s29"] + q + .02, .02)
    diabolo(wk(10, 4) - .05, .085, .17, 7, .4); cape(ST["s29"] + 1.6, .06); ting(wk(10, 7), 233, .05)
    # ---------- Cantuña metió la mano en un hueco: «Falta una»
    out *= 1 - .6 * window(ST["s30"] + .2, wk(10, 15) - .1, .3); rustle(wk(10, 9) - .1, .6, .06); drag(wk(10, 11), wk(10, 11) + .6, .035); sand(wk(10, 11) + .2, ST["s31"], .03)
    tres(wk(10, 15) - .04, .095, .19); choir3(wk(10, 16), 2.2, .05, 196, .5)
    # ---------- salió el sol. Y el diablo se fue con las manos vacías
    sunrise(ST["s32"] + .05, 2.2, .10); church_bell(ST["s32"] + .15, .14, 392); church_bell(ST["s32"] + 1.05, .10, 523); church_bell(ST["s33"] + .7, .09, 392); glide_choir(ST["s32"], 2.8, .08, 196, 392, .5); rooster(ST["s32"] + .55, .05); cape(ST["s32"] + .15, .09)
    burn(ST["s33"] + .25, .9, .045); scurry(ST["s33"] + .2, ST["s33"] + 2.3, .05, .035)
    for q in (.4, .8, 1.2): giggle(ST["s33"] + q, 2, .018, 1500, .3)
    for k in range(7): place(verb(ks(PIZ[k] * .5, .6, .992), 1.0, .4), wk(11, 6) + .1 + k * .26, .075 * (1 - .07 * k))
    cape(wk(11, 6), .07); birds(ST["s33"], ST["s34"], .03, 4)
    # ---------- Francisco Cantuña existió: fue un herrero indígena
    rustle(ST["s34"] + .05, .5, .06); drum(wk(12, 2) - .05, .15, 88); zampona(wk(12, 2) - .05, 293.66, 1.3, .045); fires(ST["s34"], ST["s35"], .025)
    fire_roar_ = bp(noise(), 90, 700, 2) * (.6 + .4 * np.sin(2 * np.pi * 1.7 * t)); out += fire_roar_ * .035 * mask(["s35"], .6); crackle(ST["s35"], ST["s36"], .04, 18)
    for q in (.42, .94, 1.44): anvil(ST["s35"] + q, .13); chispa(ST["s35"] + q, .05)
    # ---------- lo del diablo lo cuenta la gente, que todavía busca el hueco
    murmur(ST["s36"], ST["s38"], .042, 1700); pop(ST["s36"] + .32, .06); diabolo(wk(12, 9) - .04, .05, .15, 5, .3); laugh(ST["s36"] + 1.0, 200, 4, .025); giggle(ST["s36"] + 1.4, 3, .02, 700, .3); coo(ST["s36"] + .3, .02)
    for q in (.15, .5, .85, 1.2, 1.6): place(bp(rng.standard_normal(int(.14 * SR)), 900, 4200) * np.hanning(int(.14 * SR)), ST["s37"] + q, .035); thud(ST["s37"] + q + .1, .03, 210, .08)
    tres(wk(12, 18) - .05, .05, .15)
    # ---------- MINIHISTORIA: tarjeta ámbar y tiple; el viejo albañil que nunca cerraba del todo una casa
    for k in range(3): ting(ST["s38"] + .12 + k * .22, 1568 * 2 ** (k / 12), .04)
    tiple(ST["s38"] + .1, ST["s43"] - .1, .3, .13, wet=.45, cut=3200); birds(ST["s39"], ST["s42"], .022, 2.5)
    for k in range(2): block(ST["s39"] + .8 + k * .42, .09, .9)
    for k in range(9): place(bp(rng.standard_normal(int(.16 * SR)), 1500, 6000) * np.hanning(int(.16 * SR)), ST["s39"] + .1 + k * .34, .03)
    for k in range(6): thud(ST["s39"] + 1.86 + k * .03, .03, 260 + 20 * k, .06)
    drag(wk(13, 15) - .3, wk(13, 15) + .1, .045); block(wk(13, 15) + .08, .09, 1.1); drag(wk(13, 18) - .2, wk(13, 18) + .35, .035); glow(wk(13, 18) + .2, 1.3, .06, 196)
    # ---------- su nieta le preguntó por qué. «Por si un día, ahí adentro, alguien se desespera»
    pop(wk(14, 3), .06); pluck(wk(14, 5) - .04, 392, .05); pluck(wk(14, 5) + .16, 523.25, .05); rustle(ST["s42"] + .1, .4, .04); choir(wk(14, 6), 1.8, .025, 196, .5)
    glow(ST["s43"] + .1, 2.4, .07, 165); cocuyos(ST["s43"], ST["s44"], .014, 3); out *= 1 - .45 * window(wk(14, 12) - .15, ST["s44"] + .1, .3); pluck(wk(14, 14) - .04, 220, .05); pluck(wk(14, 14) + .3, 196, .045)
    # ---------- años después, sola y llena de deudas, ella oyó una voz a su espalda: «Yo te lo arreglo»
    fires(ST["s44"], ST["s47"], .024); owl(ST["s44"] + .3, .045)
    for q in (.5, .9, 1.4, 1.85, 2.2): rustle(ST["s44"] + q + .1, .28, .055); thud(ST["s44"] + q + .5, .05, 170, .1)
    for q, f in ((.2, 220), (.8, 207.65), (1.5, 196), (2.3, 174.6)): pluck(ST["s44"] + q, f, .05)
    out *= 1 - .8 * window(wk(15, 9) - .1, wk(15, 14) - .12, .2); place(verb(bp(rng.standard_normal(int(.9 * SR)), 500, 2600) * np.hanning(int(.9 * SR)), 1.6, .6), wk(15, 10), .035); ting(wk(15, 10), 311, .04)
    cape(ST["s46"] + .1, .07); diabolo(wk(15, 14) + .02, .095, .165, 7); rustle(ST["s46"] + .3, .4, .05); quill(ST["s46"] + .95, .4, .04)
    # ---------- levantó la cara, miró el hueco en la pared… y sonrió. «Falta una»
    out *= 1 - .6 * window(ST["s47"] + .1, wk(16, 3) - .1, .3); glow(wk(16, 3) - .1, 2.6, .10, 196); choir3(wk(16, 5) - .1, 3.4, .06, 196, .6); shimmer(wk(16, 3), 1.6, .035)
    pluck(wk(16, 10) - .04, 392, .055); pluck(wk(16, 10) + .16, 493.88, .055); glide_choir(wk(16, 10), 2.2, .045, 196, 294, .55)
    tres(wk(16, 11) - .04, .10, .19); glow(ST["s49"] + .1, 1.6, .08, 262)
    # ---------- ¿y si eso que a ti te falta… es lo que te está salvando?
    for k in range(10): block(ST["s50"] + .25 + k * .06, .045, 1.0)
    drum(wk(17, 5) - .04, .12, 84); tres(wk(17, 7) - .04, .06, .2, 3, .5); out *= 1 - .55 * window(wk(17, 7) + .5, wk(17, 8) - .05, .2)
    glow(ST["s51"] + .1, 2.2, .13, 196); glide_choir(ST["s51"], 2.6, .08, 196, 392, .55); cape(ST["s51"] + .3, .08)
    for k in range(5): place(verb(ks(PIZ[k + 2] * .5, .5, .992), 1.0, .5), ST["s51"] + .5 + k * .2, .05 * (1 - .15 * k))
    # ---------- cierre: tarjeta final; el sol entra por el hueco y, por fin, suena la cuarta nota
    choir3(ST["s52"] + 1.0, 4.4, .055, 131, .6); tiple(ST["s52"] + .4, ST["s52"] + 5.0, .34, .085, wet=.55, cut=2800); tres(ST["s52"] + 1.9, .08, .34, 3); place(verb(ks(CUA[3], 1.8), 1.8, .5), ST["s52"] + 3.2, .10); ting(ST["s52"] + 3.2, 2093, .05); glow(ST["s52"] + 1.6, 3.0, .10, 196); church_bell(ST["s52"] + 3.2, .05, 523)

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
