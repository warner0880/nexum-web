"""Mezcla de audio sintetizada con numpy/scipy para «El Hachador Perdido» (ep. 20, REGISTRO TERROR): voz + cama (pad menor disonante, viento frío, grillos, latido) y los sonidos propios del
episodio: hachazos en madera con distancia y eco (`chop`), zumbido y brasas de los ojos del espectro (`ember`), grillos (`crickets`), golpe hueco del ataúd (`woodknock`), quejido del árbol
(`tree_creak`), jadeo y pasos de quien huye (`pant`, `steps`), trueno, gallo y pájaros del amanecer. Tiempos de escena de build.py (ST, DUR) y de palabra de words.json (`wk(l,k)`, `A(sid,l,k,off)`).
Los hachazos que RESPONDEN desde el monte y el ataúd van en una capa aparte («sting») apenas atenuada por el ducking. Incluye el limitador automático de la cama (ep. 5):
simula voz×0.92 + cama×0.78 y baja la cama hasta que el pico quede ≤ -1.2 dB."""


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

    # ---------- cama: pad menor disonante (los acordes de la serie), viento frío, grillos, latidos en las escenas tensas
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
    AMBR = ["s34", "s35", "s36", "s37"]; DAWN = ["s42", "s43", "s44", "s45", "s46"]
    TENSE = ["s01", "s02", "s03", "s14", "s15", "s16", "s17", "s18", "s19", "s20", "s22", "s23", "s27", "s28", "s30", "s31", "s32", "s33", "s38", "s39", "s40", "s41", "s47", "s48"]
    out += pad * (0.055 + 0.045 * mask(TENSE, .8)) * (1 - .35 * mask(AMBR, .8)) * (1 - .45 * mask(DAWN, .8))
    wmod = (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    wind = bp(noise(), 120, 900, 2) * wmod
    out += wind * (0.03 + 0.045 * mask(["s01", "s02", "s03", "s17", "s18", "s21", "s22", "s23", "s30", "s31", "s32", "s33", "s39", "s40", "s47", "s48"], 1.4) - .018 * mask(DAWN, 1.0))
    crickets(ST["s04"], ST["s11"], .016); crickets(ST["s16"], ST["s20"], .012); crickets(ST["s34"], ST["s38"], .014); crickets(ST["s47"], END - 2.0, .012)

    # ---------- gancho: «Si en Viernes Santo oyes un hacha en el monte… no vayas a ver.»
    chop(ST["s01"] + .3, .16, .8); ting(ST["s01"] + .15, 1568, .04); heart(ST["s01"], ST["s03"], 1.0, .85, .03, .05); gust(ST["s01"] + .1, 2.2, .045)
    chop(A("s02", 0, 6, -.05), .22, 0); rumble(A("s02", 0, 6, -.05), 1.4, .04, 40, 60)
    ember(A("s03", 0, 10, -.3), 1.8, .06); whisper(A("s03", 0, 11, 0), 1.1, .04); rumble(A("s03", 0, 11, 0), 1.6, .05, 40, 66); growl(A("s03", 0, 12, 0), 1.2, .05, 60)
    # ---------- Cuentan que en los llanos de Venezuela vivía un hachador que no creía en nada
    dog(ST["s04"] + .6, .04, 360); howl(ST["s04"] + 1.4, 1.4, 380, .03); owl(ST["s05"] + 1.0, .03); gust(ST["s04"] + .2, 2.2, .04); ting(A("s05", 1, 8, 0), 1318.5, .035)
    # ---------- Los abuelos dicen que en Viernes Santo no se corta nada: sería herir el cuerpo de Dios
    murmur(ST["s06"], ST["s07"], .02, 1000); toll(A("s07", 2, 5, -.1), .05, 98); choir3(ST["s07"] + .2, 2.6, .03, 165, .6)
    rumble(ST["s08"], 1.8, .05, 36, 56); ting(A("s08", 2, 16, 0), 880, .04); bubble(ST["s08"] + 1.4, .05, 300); bubble(ST["s08"] + 1.9, .04, 260)
    # ---------- Pero él se reía · tomó su hacha y se fue al monte · a buscar tronco · para su propio ataúd
    clank(A("s10", 3, 6, 0), .05); steps(ST["s10"] + .2, ST["s11"] + .4, .62, .05); leaves(ST["s11"], ST["s13"], .02, 8)
    woodknock(A("s12", 3, 18, -.1), .1); ting(A("s12", 3, 18, 0), 1318.5, .04); rumble(A("s12", 3, 18, -.1), 1.4, .05, 36, 54)
    # ---------- Escogió un árbol enorme · levantó el hacha… y nunca bajó el golpe · murió ahí mismo, con el hacha en alto
    tree_creak(ST["s13"] + .3, 1.4, .05); gust(ST["s13"] + .2, 2.0, .04); riser(A("s14", 4, 4, -.1), 1.0, .05, 1100); creak(A("s14", 4, 5, 0), .8, .06)
    boom(A("s15", 4, 9, -.1), .12, 2.0); rumble(A("s15", 4, 9, -.1), 2.0, .05, 36, 50)
    heart(ST["s16"], ST["s16"] + 2.4, 1.1, 1.9, .05, .02); toll(ST["s16"] + .4, .05, 98)
    # ---------- Desde entonces su alma vaga por el llano: alto, calvo, de ojos como brasas y manos planas, como de rana
    gust(ST["s17"] + .1, 2.6, .045); rumble(ST["s18"], 2.2, .06, 38, 60); ember(ST["s18"] + .9, 1.6, .05); steps(ST["s17"] + .2, ST["s18"] - .1, 1.1, .02)
    ember(A("s19", 6, 11, -.1), 1.8, .07); growl(A("s19", 6, 11, .1), 1.4, .05, 60); riser(A("s19", 6, 10, -.2), .8, .05, 1000)
    for k, off in enumerate((.2, .75, 1.35, 1.95)): frog(A("s20", 6, 14, off), .05)
    thud(A("s20", 6, 14, .5), .06, 130, .2); thud(A("s20", 6, 14, 1.1), .05, 120, .2); rustle(ST["s20"] + .3, .7, .04)
    # ---------- No se anuncia con pasos. Se anuncia con golpes de hacha. Secos, largos, lejanos.
    gust(ST["s21"] + .1, 2.0, .05); owl(ST["s21"] + 1.2, .03)
    chop(ST["s22"] + .9, .26, .25); chop(ST["s22"] + 1.8, .26, .6)
    chop(ST["s23"] + .75, .26, .2); chop(ST["s23"] + 1.6, .26, .5); chop(ST["s23"] + 2.6, .24, .85)
    # ---------- Dicen que busca a quien entra al monte por ambición, no por hambre. Y a ese lo alcanza: con una paliza… o con la muerte.
    steps(ST["s24"] + .1, ST["s24"] + 2.1, .6, .05); leaves(ST["s24"], ST["s25"], .02, 8); ember(ST["s24"] + .3, 1.8, .04)
    coins(ST["s25"] + .2, 5, .06); coins(ST["s25"] + .8, 4, .04)
    crackle(ST["s26"], ST["s27"], .03, 9); gasp(ST["s26"] + 1.0, .03)
    riser(ST["s27"], 1.6, .06, 1100); rumble(ST["s27"], 2.0, .06, 38, 64); growl(ST["s27"] + .4, 1.4, .05, 60); heart(ST["s27"], ST["s28"], .8, .6, .05, .08)
    slash(ST["s28"] + .62, .2); body_fall(ST["s28"] + .9, .12); pant(ST["s28"] + 1.0, ST["s29"], .05, .38)
    body_fall(ST["s29"] + .05, .1); rumble(ST["s29"] + .1, 1.4, .04, 36, 50)
    # ---------- Unos dicen que es un castigo. Otros, que es el guardián del monte. Todos coinciden: el hacha sigue sonando.
    thunder(A("s30", 9, 3, -.15), .28, 3.0); thunder(A("s30", 9, 3, .35), .2, 2.5); rain(ST["s30"], ST["s31"] + .3, .02)
    choir3(ST["s31"] + .2, 2.8, .03, 165, .7); owl(ST["s31"] + 1.4, .03); leaves(ST["s31"], ST["s32"], .02, 8)
    murmur(ST["s32"], ST["s33"], .018, 1000); gust(ST["s32"] + .1, 1.7, .045); ember(ST["s33"] + 1.0, 1.4, .05)
    # ---------- MINIHISTORIA · un joven de un hato de Cojedes salió un Viernes Santo a cortar unos palos · «Solo un rato», se dijo
    shimmer(ST["s34"] + .05, 1.0, .04); tiple(ST["s34"] + .1, ST["s38"] - .1, .46, .08, wet=.4, cut=2800)
    steps(ST["s35"] + .3, ST["s37"] - .2, .6, .04); toll(A("s36", 10, 11, -.1), .04, 98); owl(ST["s36"] + 1.6, .025); rustle(A("s37", 10, 17, 0), .6, .03)
    # ---------- Dio el primer hachazo (main) · y desde el monte, llegó otro (sting, abajo)
    t38 = A("s38", 11, 3, -.12); whoosh2(t38 - .22, .2, .08); chop(t38, .3, 0); rumble(t38, 1.0, .03, 40, 60)
    t39 = A("s39", 11, 8, -.35); heart(ST["s39"], ST["s40"], .7, .6, .04, .07); ember(t39 + .2, 1.6, .06)
    t40 = A("s40", 12, 2, .3); whoosh2(t40 - .22, .2, .08); chop(t40, .3, 0)
    te40 = A("s40", 12, 5, -.3); tm40 = A("s40", 12, 6, -.4)
    riser(tm40, 1.0, .08, 1000); ember(tm40, 2.0, .07); heart(ST["s40"], ST["s41"], .6, .45, .05, .09)
    # ---------- Soltó el hacha y corrió sin mirar atrás
    clank(ST["s41"] + .42, .1); thud(ST["s41"] + .42, .08, 90, .2); pant(ST["s41"] + .5, ST["s42"], .07, .36); steps(ST["s41"] + .3, ST["s42"] - .2, .28, .09)
    heart(ST["s41"], ST["s42"], .45, .4, .07, .09); growl(A("s41", 12, 13, 0), 1.6, .05, 60)
    # ---------- Al amanecer hallaron el hacha clavada en el tronco… y a su lado, un ataúd recién cortado, de su medida
    sunrise(ST["s42"] + .05, 2.2, .045); birds(ST["s42"] + .3, ST["s46"] - .5, .025, 2.6); rooster(ST["s42"] + .6, .055); murmur(ST["s42"], ST["s43"], .02, 1200); steps(ST["s42"] + .1, ST["s43"] + .4, .6, .035)
    woodknock(A("s43", 13, 14, -.15), .14); rustle(A("s43", 13, 15, 0), .7, .035)
    rumble(A("s44", 13, 17, -.1), 1.4, .05, 36, 50); ting(A("s44", 13, 19, 0), 740, .035)
    # ---------- Desde entonces, en esa finca, nadie corta nada en Semana Santa
    tiple(ST["s45"] + .2, ST["s47"] - .2, .5, .06, wet=.6, cut=2400); gust(ST["s45"] + .1, 2.4, .03)
    creak(ST["s46"] + 1.2, .8, .05); crackle(ST["s46"], ST["s47"], .02, 5); toll(ST["s46"] + .5, .04, 98)
    # ---------- Y tú… ¿qué harías si el monte te contestara?
    riser(A("s47", 15, 5, -.2), 1.2, .06, 1100); ember(ST["s47"] + .6, 3.0, .07); rumble(A("s47", 15, 7, -.3), 2.4, .06, 36, 58); heart(ST["s47"], ST["s48"], .8, .6, .04, .09)
    chop(ST["s47"] + .6, .12, .8); chop(ST["s47"] + 1.8, .14, .85); chop(ST["s47"] + 2.9, .16, .7)
    ember(ST["s48"] + 2.6, 2.5, .05); toll(ST["s48"] + .8, .05, 98)

    # ---------- capa «sting» (hachazos que responden y ataúd): se atenúa muy poco con el ducking para que suene sobre la voz
    main = out; out = np.zeros(N)
    chop(ST["s28"] + .62, .3, 0); boom(ST["s28"] + .6, .28, 1.4); growl(ST["s28"] + .62, 1.0, .08, 60)                  # la paliza
    wail(ST["s29"] + .4, 2.6, .07, 262)                                                                               # «o con la muerte»
    chop(ST["s33"] + .3, .3, .3); boom(ST["s33"] + .3, .2, 1.4); chop(ST["s33"] + 1.4, .22, .8)                         # «el hacha sigue sonando»
    chop(t39, .34, .45); boom(t39, .22, 1.8); rumble(t39, 2.0, .08, 36, 56)                                           # «llegó otro»
    chop(te40, .4, .25); boom(te40, .26, 1.8); growl(te40 + .05, 1.4, .07, 60)                                         # «otro respondió»
    chop(A("s40", 12, 6, .3), .44, .1); boom(A("s40", 12, 6, .3), .3, 1.8); rumble(A("s40", 12, 6, .3), 2.2, .09, 36, 56)   # «más cerca»
    boom(A("s43", 13, 14, -.1), .22, 1.8); wail(A("s43", 13, 14, 0), 2.6, .06, 262)                                   # «un ataúd»
    chop(ST["s48"] + .1, .3, .3); boom(ST["s48"] + .1, .16, 1.4); wail(ST["s48"] + .5, 3.0, .04, 247)                  # el monte contesta
    sting = out; out = main
    ve2 = lp(np.abs(voice), 7, 1); ve2 = ve2 / (np.percentile(ve2, 98) + 1e-9)
    sting = sting * (1 - 0.2 * np.clip(ve2 * 1.6, 0, 1))

    # ---------- ducking: la cama baja cuando habla la voz
    ve = lp(np.abs(voice), 7, 1); ve = ve / (np.percentile(ve, 98) + 1e-9)
    duck = 1 - 0.5 * np.clip(ve * 1.6, 0, 1)
    out = out * duck
    # huecos de silencio dramático: «nunca bajó el golpe», «llegó otro», «ataúd recién cortado», «de su medida», «Y tú…»
    out *= (1 - .4 * window(wk(4, 8) + .1, wk(4, 11) + .5, .15) - .4 * window(wk(11, 3) + .3, wk(11, 8), .15)
            - .4 * window(wk(13, 8) + .35, wk(13, 13) - .05, .15) - .4 * window(wk(13, 16) + .35, wk(13, 17) + .1, .15))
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
