"""Mezcla de audio sintetizada con numpy/scipy para «La Sayona» (ep. 13, REGISTRO TERROR): voz + cama (pad menor disonante, viento del llano, grillos, búho, arpa lejana)
y los sonidos propios del episodio: el GRITO de la Sayona (`scream`, sintetizado con formantes, vibrato y aspereza), lamento fantasmal (`wail`), jadeo de quien corre (`pant`),
tajo y caída de cuerpos (`slash`, `body_fall`), viento de la caída por el acantilado (`fall_wind`), espinas que crecen (`thorns`), aullidos (`howl`), cantos de gallo al amanecer,
puerta/llave/pestillo (`door_slam`, `key_turn`, `lock_click`), arañazos (`scratch`) y el tiple ámbar de la minihistoria. Tiempos de escena de build.py (ST, DUR) y de palabra de
words.json (`wk(l,k)`). Los gritos van en una capa aparte («sting») apenas atenuada por el ducking, para que se oigan sobre la voz.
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

    # ---------- cama: pad menor disonante, viento del llano, grillos, rana y búho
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
    AMB = ["s%02d" % k for k in range(32, 46)]
    out += pad * (0.055 + 0.05 * mask(["s01", "s02", "s03", "s15", "s16", "s18", "s24", "s25", "s29", "s30", "s31", "s36", "s37", "s38", "s39", "s40", "s46", "s47"], .8))
    wmod = (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    wind = bp(noise(), 120, 900, 2) * wmod
    out += wind * (0.035 + 0.06 * mask(["s01", "s04", "s05", "s13", "s14", "s15", "s16", "s19", "s20", "s23", "s26", "s28", "s34", "s36", "s38", "s41", "s46"], 1.5))
    gate = (np.sin(2 * np.pi * 38 * t) > 0.2) * (np.sin(2 * np.pi * 2.2 * t) > -0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.31 * t))
    cr = np.sin(2 * np.pi * 4300 * t) * lp(gate.astype(float), 120, 1) * 0.5 + np.sin(2 * np.pi * 5100 * t) * lp(np.roll(gate, 9000).astype(float), 120, 1) * 0.3
    out += cr * 0.03 * (mask(["s01", "s02", "s04", "s05", "s06", "s07", "s08", "s09", "s12", "s15", "s16", "s17", "s19", "s21", "s22", "s33", "s34", "s35", "s36", "s37", "s38", "s39", "s46"], 1.6) + .6 * mask(["s47"], 1.0))
    frogs(ST["s04"], ST["s05"] + 1.0, .02, 1.2); frogs(ST["s33"], ST["s35"] + 2.0, .03, 1.5); frogs(ST["s46"], ST["s47"], .018, 1.0)

    # ---------- gancho: «Si en el camino te espera una mujer de blanco… no te acerques.»
    gust(ST["s01"] + .1, 2.4, .06); owl(ST["s01"] + .6, .04); riser(wk(0, 9) - .55, .6, .05, 1000)
    wail(ST["s02"] + .25, 2.6, .05, 392); whisper(ST["s02"] + .4, 1.2, .04); heart(ST["s02"], ST["s04"], 1.0, .85, .035, .07)
    howl(wk(0, 10) + .4, 2.2, 360, .045)
    # ---------- cuentan que, en los llanos de Venezuela, vivió una mujer llamada Casilda (arpa llanera lejana)
    tiple(ST["s04"] + .1, ST["s06"] - .1, .42, .06, wet=.75, cut=2400); owl(ST["s04"] + 1.3, .035); gust(ST["s05"] + .2, 2.0, .045)
    # ---------- era hermosa, pero los celos le envenenaban el alma
    ting(wk(2, 1), 1318.5, .04); ting(wk(2, 1) + .12, 1975.5, .03)
    riser(wk(2, 4) - .4, .5, .05, 900); growl(wk(2, 4) + .05, 1.4, .05, 70); hiss(wk(2, 6), .9, .05)
    # ---------- un día creyó que su esposo y su propia madre la traicionaban… los mató a los dos
    murmur(ST["s09"], ST["s10"] + .5, .025, 1300); heart(ST["s08"], ST["s11"], .95, .55, .04, .12)
    riser(wk(3, 11) - .2, 1.5, .06, 1000); growl(wk(3, 13), 1.6, .06, 66); riser(wk(3, 16), .55, .08, 900)
    ts = ST["s11"] + .38; slash(ts, .24); slash(ts + .22, .2); body_fall(ST["s11"] + 1.05, .26); body_fall(ST["s11"] + 1.2, .22)
    scream(ts + .05, .5, .07, 500, 760, wet=.4); gasp(ts + .1, .06)
    # ---------- al darse cuenta de su error, corrió sin rumbo y se arrojó por un acantilado
    clank(ST["s12"] + .35, .1); thud(ST["s12"] + .4, .1, 100, .2); gasp(ST["s12"] + .15, .07); wail(ST["s12"] + .6, 1.8, .04, 300)
    pant(ST["s13"], ST["s14"] + .45, .06, .38); steps(ST["s13"] + .1, ST["s14"] + .6, .24, .1); gust(ST["s13"] + .3, 2.2, .05)
    tl = wk(4, 14) + .15
    thud(tl - .1, .12, 110, .2); fall_wind(tl, ST["s15"] + .2, .2); scream(tl + .1, 1.6, .09, 480, 900, wet=.85, rough=.2); thud(ST["s15"] + .22, .14, 55, .5)
    # ---------- desde entonces, su espíritu vaga por los caminos del llano, vestida con una saya blanca · La Sayona
    wail(ST["s15"] + .4, 2.8, .06, 330); whisper(ST["s15"] + .8, 1.3, .04); gust(ST["s16"] + .1, 2.4, .06); steps(ST["s16"] + .3, ST["s17"] - .2, .85, .04)
    whoosh2(wk(5, 13) - .12, .5, .05, (200, 2000)); owl(ST["s17"] + .4, .04)
    riser(wk(5, 17) - .7, .7, .07, 900); boom(wk(5, 17) + .05, .3, 1.8); growl(wk(5, 17) + .05, 1.6, .05, 60); wail(wk(5, 17) + .1, 2.8, .06, 262)
    # ---------- alta y hermosa, de largo cabello negro, esperando a los hombres infieles
    gust(ST["s19"] + .2, 2.6, .06); wail(ST["s19"] + .5, 3.0, .045, 349); heart(ST["s19"], ST["s20"], .95, .85, .03, .05)
    rustle(ST["s20"] + .2, 1.6, .045); whisper(ST["s20"] + .5, 1.1, .035); murmur(ST["s21"], ST["s22"], .02, 1200); owl(ST["s21"] + .6, .04); howl(ST["s21"] + 1.0, 2.0, 340, .035)
    # ---------- los enamora, los lleva lejos… y cuando se confían, su rostro cambia
    ting(ST["s22"] + .25, 880, .04); ting(ST["s22"] + .45, 1318.5, .03); steps(ST["s23"] + .1, ST["s24"] - .1, .62, .045)
    riser(wk(7, 8) - .6, 1.0, .07, 900); heart(ST["s24"] - .5, ST["s25"], .5, .38, .06, .13)
    # ---------- entonces suelta un grito que recorre la sabana (capa «sting»: se declara más abajo)
    # ---------- y los golpea hasta dejarlos aterrados
    for k in range(4): slash(wk(8, 10) + .02 + k * .3, .22)
    for k in range(3): body_fall(wk(8, 10) + .3 + k * .45, .2)
    growl(wk(8, 10), 1.8, .1, 74); gasp(wk(8, 11), .07); gasp(wk(8, 12) + .1, .07); heart(wk(8, 10), wk(8, 14), .55, .4, .08, .13)
    # ---------- a veces, hasta la muerte (silencio; el sombrero queda en el camino)
    gust(ST["s28"] + .2, 2.6, .06); thud(ST["s28"] + .55, .09, 130, .15); rustle(ST["s28"] + .6, .5, .03)
    # ---------- para unos, castiga la infidelidad · para otros, es el recuerdo de lo que pueden hacer los celos
    ting(ST["s29"] + .2, 1397, .05); ting(ST["s29"] + .5, 1175, .04); rumble(ST["s29"], 2.0, .05, 40, 62)
    thorns(ST["s30"] + .2, ST["s31"] + .3, .06, 10); hiss(ST["s30"] + .3, 1.4, .04); riser(ST["s30"] + .5, 1.6, .05, 900)
    wail(ST["s31"] + .3, 3.2, .055, 294); growl(ST["s31"] + .5, 2.0, .045, 58); heart(ST["s31"], ST["s32"], .8, .7, .05, .07)

    # ---------- MINIHISTORIA: tarjeta ámbar, tiple (arpa llanera) y la noche del hato
    for k in range(3): ting(ST["s32"] + .2 + k * .35, 1568 * 2 ** (k / 12), .045)
    tiple(ST["s32"] + .1, ST["s46"] - .05, .36, .12, wet=.4, cut=3200)
    # ---------- un hombre de un hato de Apure volvía de madrugada (vacas, grillos, pasos)
    moo(ST["s33"] + .5, .06, 100, 1.4, .5); moo(ST["s33"] + 1.9, .05, 112, 1.2, .5); snort(ST["s33"] + 1.2, .04)
    steps(ST["s34"] + .1, ST["s35"] - .15, .62, .05); creak(ST["s34"] + .3, .6, .035); creak(ST["s34"] + 1.2, .5, .03); owl(ST["s34"] + .3, .035)
    thud(ST["s35"] + .5, .09, 90, .2); creak(ST["s35"] + .25, .4, .05); murmur(ST["s35"], ST["s35"] + 1.0, .02, 900); gust(ST["s35"] + 1.0, 1.4, .035)
    # ---------- bajo un samán, una mujer de blanco le pidió que la acompañara
    leaves(ST["s36"], ST["s38"], .04, 10); wail(ST["s36"] + .5, 2.6, .05, 349); whisper(ST["s36"] + .3, 1.0, .035); heart(ST["s36"], ST["s38"], .9, .75, .045, .07)
    whisper(ST["s37"] + .3, 1.3, .04); riser(ST["s37"] + .6, 1.4, .05, 900)
    # ---------- él la siguió, y el camino se hizo largo (pasos que se repiten, el viento sube)
    steps(ST["s38"] + .1, ST["s39"] + .8, .56, .06); gust(ST["s38"] + .2, 3.0, .07); heart(ST["s38"] + .5, wk(12, 3) + .3, .7, .42, .06, .13)
    rumble(ST["s38"] + 1.0, 3.0, .05, 38, 62); riser(wk(11, 18) - .2, 2.0, .06, 900)
    # ---------- cuando ella se volvió, el grito partió la noche (silencio, grito, grietas, caída)
    cracks(wk(12, 5) + .3, .24, 7); boom(wk(12, 5) + .12, .5, 2.2); rumble(wk(12, 5) + .1, 2.4, .12, 36, 58); growl(wk(12, 5) + .1, 1.8, .12, 66)
    howl(wk(12, 8) + .3, 2.4, 380, .05)
    # ---------- al amanecer, lo hallaron en su portón (gallo, pájaros), sin voz y con las manos arañadas
    rooster(ST["s41"] + .45, .09); birds(ST["s41"] + .3, ST["s44"], .035, 3.0); creak(ST["s41"] + .3, .7, .04); wail(ST["s41"] + .1, 2.4, .035, 392)
    hiss(ST["s42"] + .3, .8, .05); gasp(ST["s42"] + .5, .06); ting(ST["s42"] + .6, 1109, .04)
    scratch(wk(13, 12) - .05, 5, .07); rustle(ST["s43"] + .3, .8, .035); heart(ST["s43"], ST["s44"] + .5, .85, .7, .05, .09)
    # ---------- nunca más salió de noche: la puerta con llave (la llave gira en «salió»)
    key_turn(wk(13, 16) - .2, .4, .1); lock_click(wk(13, 16) + .25, .14); thud(wk(13, 16) + .55, .08, 90, .2)
    # ---------- ni volvió a mentirle a su esposa (vela, calma)
    crackle(ST["s45"], ST["s46"] + .3, .02, 6); ting(wk(13, 25) + .1, 1046.5, .04)

    # ---------- cierre: «Y tú… ¿por qué camino vuelves a casa?» (viento, búho, aullido lejano, latido)
    gust(ST["s46"] + .2, 2.8, .06); owl(ST["s46"] + .6, .04); howl(ST["s46"] + 1.4, 2.6, 350, .04); wail(wk(14, 4), 3.0, .04, 330)
    heart(ST["s46"], ST["s47"] + 1.0, .95, .85, .04, .06)
    ting(ST["s47"] + .4, 1568, .05); ting(ST["s47"] + .75, 1318.5, .04); toll(ST["s47"] + .3, .07, 98); wail(ST["s47"] + .8, 3.4, .04, 262)
    tiple(ST["s47"] + .2, ST["s47"] + 3.4, .5, .07, wet=.7, cut=2600)

    # ---------- capa «sting» (gritos y transformación): se atenúa muy poco con el ducking para que suene sobre la voz
    main = out; out = np.zeros(N)
    growl(wk(7, 11) - .2, 1.6, .16, 78); scream(wk(7, 11) - .05, .7, .18, 520, 880, wet=.55)                       # el rostro cambia
    scream(wk(8, 3) + .12, 2.6, .5, 640, 1500, wet=.7); boom(wk(8, 3) + .12, .35, 2.0); rumble(wk(8, 3) + .1, 2.2, .1, 38, 58)   # EL GRITO que recorre la sabana
    wings(wk(8, 5) + .1, 1.5, .09); wings(wk(8, 5) + .75, 1.2, .07); howl(wk(8, 5) + 1.0, 2.4, 410, .07)
    scream(wk(12, 5) + .08, 3.0, .55, 600, 1650, wet=.75, rough=.45)                                                 # «el grito partió la noche»
    sting = out; out = main
    ve2 = lp(np.abs(voice), 7, 1); ve2 = ve2 / (np.percentile(ve2, 98) + 1e-9)
    sting = sting * (1 - 0.2 * np.clip(ve2 * 1.6, 0, 1))

    # ---------- ducking: la cama baja cuando habla la voz
    ve = lp(np.abs(voice), 7, 1); ve = ve / (np.percentile(ve, 98) + 1e-9)
    duck = 1 - 0.5 * np.clip(ve * 1.6, 0, 1)
    out = out * duck
    # huecos de silencio dramático: antes del grito (s25 y s40), tras «hasta la muerte» (s28) y antes de «Y tú…» (s46)
    out *= 1 - .45 * window(wk(8, 2) + .15, wk(8, 3) + .1, .12) - .4 * window(wk(12, 3) + .3, wk(12, 5) + .05, .15) - .4 * window(wk(8, 18) + .2, ST["s29"] + .5, .2) - .4 * window(wk(14, 0) + .2, wk(14, 2) - .05, .2)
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

