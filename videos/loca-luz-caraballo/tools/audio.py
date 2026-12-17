"""Mezcla de audio sintetizada con numpy/scipy para «La Loca Luz Caraballo» (ep. 18, REGISTRO TERROR TRÁGICO): voz + cama (pad menor disonante, viento frío del páramo, latido) y los sonidos
propios del episodio: voz que llama entre la niebla (`call`, `wail`), marcha de soldados con tambor y equipo (`march`, `drum`, `drum_roll`), cascos y relincho (`hoof`, `trot`, `neigh`), pluma sobre papel,
reloj del tiempo que pasa (`tick`), campana lejana (`toll`), amanecer con pájaros y gallo, coro suave para la ruana tibia (`choir3`) y el tiple ámbar de la minihistoria. Tiempos de escena de
build.py (ST, DUR) y de palabra de words.json (`wk(l,k)`). Los gritos y lamentos van en una capa aparte («sting») apenas atenuada por el ducking. Incluye el limitador automático de la cama (ep. 5):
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

    # ---------- cama: pad menor disonante (los acordes de la serie), viento frío del páramo, latidos en las escenas tensas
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
    AMBR = ["s29", "s30"]; DAWN = ["s14", "s26", "s40", "s41", "s42"]
    TENSE = ["s01", "s02", "s17", "s18", "s22", "s23", "s31", "s32", "s33", "s34", "s35", "s36", "s39"]
    out += pad * (0.055 + 0.045 * mask(TENSE, .8)) * (1 - .35 * mask(AMBR, .8)) * (1 - .45 * mask(DAWN, .8))
    wmod = (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    wind = bp(noise(), 120, 900, 2) * wmod
    out += wind * (0.035 + 0.05 * mask(["s03", "s04", "s19", "s20", "s21", "s22", "s31", "s32", "s33", "s34", "s35", "s36", "s39", "s43"], 1.4) - .02 * mask(DAWN, 1.0))
    whs = hp(noise(), 2600) * lp(np.abs(noise()), 1.2, 1) * 3                        # silbido agudo del viento del páramo
    out += whs * .012 * mask(["s19", "s20", "s21", "s22", "s23", "s31", "s32", "s39"], 1.2)
    crackle(ST["s24"], ST["s25"], .03, 8)                                            # la vela del poeta

    # ---------- gancho: «Si en el páramo una mujer te pregunta por sus hijos… piensa bien qué respondes.»
    ting(ST["s01"] + .15, 1568, .05); heart(ST["s01"], ST["s03"], 1.0, .8, .03, .055); gust(ST["s01"] + .1, 2.2, .05)
    riser(wk(0, 11) - .5, .5, .06, 1000); growl(wk(0, 11) + .05, 1.4, .05, 62); whisper(wk(0, 13), 1.1, .035); rumble(wk(0, 12), 1.5, .05, 40, 70)
    # ---------- Cuentan que en los páramos de Mérida · el mapa · Timotes y Apartaderos · Luz Caraballo
    ting(A("s03", 1, 4, .1), 1318.5, .04); ting(A("s03", 1, 6, .1), 1760, .035); murmur(ST["s04"], ST["s05"], .018, 1000)
    dog(ST["s04"] + .6, .05, 360); howl(ST["s04"] + 1.3, 1.5, 380, .035); ting(A("s05", 1, 12, 0), 1318.5, .04); whisper(ST["s05"] + .4, 1.0, .028)
    # ---------- Su marido y sus hijos se fueron a la guerra de independencia · Ella se quedó esperando
    steps(ST["s06"] + .2, ST["s07"] + .1, .75, .05); owl(ST["s06"] + .9, .03)
    drum_roll(ST["s07"] + .1, ST["s07"] + 1.6, .05, .06); march(ST["s07"] + .2, ST["s08"] - .1, .46, .06, .03); ting(A("s07", 2, 9, 0), 1046.5, .03)
    gust(ST["s08"] + .2, 2.0, .04); whisper(A("s08", 2, 12, 0), 1.2, .03); owl(ST["s08"] + 1.0, .03); heart(ST["s08"], ST["s09"] - .1, 1.0, .9, .025, .04)
    # ---------- Un día llegaron los soldados del rey, persiguiendo a Bolívar: «¿Por dónde se fue?»
    march(ST["s09"] + .1, ST["s11"] + .6, .44, .03, .11); trot(ST["s09"] + .5, ST["s10"] + .2, .34, .03, .08); drum_roll(A("s09", 3, 4, -.3), A("s09", 3, 4, .9), .05, .06)
    trot(ST["s10"], ST["s11"], .4, .1, .06); neigh(ST["s10"] + 1.1, .07); murmur(ST["s11"], ST["s12"], .02, 1000); heart(ST["s11"], ST["s12"], .8, .7, .04, .06)
    # ---------- Luz levantó el brazo… y señaló el camino equivocado
    riser(A("s12", 4, 1, -.1), .8, .05, 1000); rustle(A("s12", 4, 1, .1), .7, .05); heart(ST["s12"], ST["s13"], .9, .8, .04, .05)
    thud(A("s13", 4, 5, -.05), .1, 90, .3); ting(A("s13", 4, 5, 0), 880, .03)
    trot(ST["s13"] + .1, ST["s14"] - .1, .26, .1, .02); neigh(ST["s13"] + .5, .06); gust(ST["s13"] + .2, 1.8, .05)
    # ---------- Bolívar se salvó · pero a ella nadie le devolvió a los suyos
    sunrise(ST["s14"] + .05, 1.8, .04); birds(ST["s14"] + .3, ST["s15"] - .1, .025, 2.4); neigh(ST["s14"] + .7, .035)
    steps(ST["s15"] + .1, ST["s16"] - .2, .8, .05); thud(A("s15", 5, 8, -.05), .12, 70, .4); rumble(A("s15", 5, 8, -.2), 1.6, .05, 36, 56); wail(A("s15", 5, 6, 0), 3.0, .035, 262)
    # ---------- Esperó tanto que perdió la razón · y la gente empezó a llamarla «la loca»
    tick(ST["s16"], ST["s17"] + .3, .5, .045); toll(ST["s16"] + .3, .05, 98); gust(ST["s16"] + .2, 2.0, .04)
    riser(A("s17", 6, 5, -.8), .8, .07, 1200); wail(A("s17", 6, 5, -.1), 2.4, .05, 311); ting(A("s17", 6, 5, 0), 740, .035); ting(A("s17", 6, 5, .1), 779, .035)
    murmur(ST["s18"], ST["s19"] + .5, .022, 1100); whisper(A("s18", 6, 12, -.1), 1.0, .04); gasp(A("s18", 6, 13, .05), .04)
    # ---------- Dicen que aún camina el páramo, de Chachopo a Apartaderos, llamando a sus hijos entre la niebla
    steps(ST["s19"] + .3, ST["s20"] + .3, 1.0, .04); gust(ST["s19"] + .2, 2.2, .05); call(ST["s19"] + 1.2, 1.4, .05, 330)
    riser(A("s20", 7, 7, -.3), .9, .05, 1100); ting(A("s20", 7, 9, -.9), 1318.5, .04); ting(A("s20", 7, 9, 0), 1760, .04); toll(A("s20", 7, 7, 0), .04, 98)
    call(A("s21", 7, 10, .5), 1.6, .07, 349); call(A("s21", 7, 13, .6), 1.4, .06, 330); murmur(ST["s21"], ST["s22"], .02, 900); heart(ST["s21"], ST["s22"], .85, .8, .035, .05)
    # ---------- Si te acercas, te mira como si buscara, en tu cara, la de ellos
    steps(ST["s22"] + .15, ST["s23"] + .6, .75, .03); riser(A("s22", 8, 2, -.2), .8, .06, 1000); heart(ST["s23"], ST["s24"] - .2, .8, .6, .045, .08)
    whisper(A("s23", 8, 4, 0), 1.2, .035); rumble(A("s23", 8, 7, -.2), 1.8, .06, 38, 66); growl(A("s23", 8, 11, .1), 1.4, .05, 60); boom(A("s23", 8, 13, .05), .25, 1.5)
    # ---------- El poeta Andrés Eloy Blanco la volvió poema · una estatua suya alza el brazo
    quill(A("s24", 9, 5, .1), 1.6, .05); ting(A("s24", 9, 7, 0), 1318.5, .035); toll(A("s25", 9, 10, -.1), .05, 98); gust(ST["s25"] + .2, 2.4, .045)
    sunrise(A("s26", 9, 17, -.2), 2.2, .045); birds(ST["s26"] + .2, ST["s27"], .02, 2.2); gust(ST["s26"] + .1, 2.2, .04)
    # ---------- Nadie sabe si existió · pero en el páramo, dicen, todavía se oye su voz
    rustle(ST["s27"] + .15, .8, .05); tick(ST["s27"] + .3, ST["s28"] - .1, .5, .035); ting(A("s27", 10, 3, 0), 740, .035)
    gust(ST["s28"] + .1, 2.4, .06); call(A("s28", 10, 9, 0), 2.4, .06, 294)
    # ---------- MINIHISTORIA · el arriero de Timotes cruzaba el páramo
    shimmer(ST["s29"] + .05, 1.2, .045); tiple(ST["s29"] + .2, ST["s31"] + .4, .46, .085, wet=.4, cut=2800)
    trot(ST["s30"] + .1, ST["s31"] + .3, .62, .075); steps(ST["s30"] + .2, ST["s31"] + .3, .62, .035); leaves(ST["s30"], ST["s31"], .02, 8)
    # ---------- cayó la niebla · una voz llamaba nombres de hombre · de la niebla salió una anciana vestida de gris
    gust(A("s31", 11, 10, -.2), 2.4, .06); riser(A("s31", 11, 10, -.5), .7, .05, 1000); rumble(A("s31", 11, 10, 0), 1.6, .05, 36, 54); wail(ST["s32"] + .1, 2.6, .03, 247)
    heart(ST["s32"], ST["s34"], .9, .75, .035, .06); murmur(ST["s32"], ST["s33"], .016, 900); whisper(A("s32", 12, 5, .2), 1.2, .03)
    riser(A("s33", 12, 8, -.2), 1.2, .08, 1200); rumble(A("s33", 12, 8, 0), 2.4, .06, 36, 60); heart(ST["s33"], ST["s34"], .75, .6, .05, .09)
    # ---------- «¿Ha visto a mis hijos?» · «No, señora.» · «¿Y a usted… alguien lo espera?»
    heart(ST["s34"], ST["s36"], .75, .7, .06, .075); gust(ST["s34"] + .2, 2.0, .04); whisper(A("s35", 13, 2, 0), 1.2, .03)
    rumble(A("s36", 13, 6, -.2), 1.8, .06, 38, 62); riser(A("s36", 13, 9, -.3), .6, .05, 1100); growl(A("s36", 13, 9, .1), 1.2, .045, 58)
    # ---------- «Mi madre.» · «Entonces vuelva… que a mí ya no me espera nadie.» (la ternura entre el miedo)
    ting(A("s37", 14, 1, 0), 1318.5, .05); choir3(A("s37", 14, 1, -.1), 2.8, .05, 220, .7); tiple(ST["s37"] + .2, ST["s39"] + .3, .5, .06, wet=.6, cut=2600); candle_on(ST["s37"] + .3, .05)
    steps(ST["s39"] + .2, ST["s40"] - .1, .85, .045, ); ting(A("s38", 14, 3, 0), 987.8, .035)
    # ---------- Al amanecer lo hallaron vivo · envuelto en una ruana que no era suya… todavía tibia
    sunrise(ST["s40"] + .1, 2.2, .05); birds(ST["s40"] + .4, ST["s43"] - .2, .03, 3.0); rooster(ST["s40"] + .9, .055); murmur(ST["s40"], ST["s41"] + 1.0, .02, 1200); steps(ST["s40"] + .1, ST["s41"] + .4, .6, .03)
    rustle(A("s41", 15, 5, .1), .8, .06); rustle(A("s41", 15, 8, .1), .6, .04); ting(A("s41", 15, 10, 0), 880, .03); heart(ST["s41"], ST["s43"], 1.0, 1.0, .03, .04)
    choir3(A("s42", 15, 13, .1), 3.2, .055, 196, .7); ting(A("s42", 15, 14, 0), 1318.5, .045); candle_on(A("s42", 15, 14, .15), .04)
    # ---------- cierre: «¿Quién te espera en casa?»
    gust(ST["s43"] + .2, 2.2, .04); owl(ST["s43"] + .7, .03); heart(ST["s43"], ST["s44"], .95, .9, .035, .04); tiple(ST["s43"] + .3, ST["s44"] + 3.8, .5, .07, wet=.7, cut=2600)
    ting(ST["s44"] + .4, 1568, .05); ting(ST["s44"] + .75, 1318.5, .04); toll(ST["s44"] + .3, .06, 98); candle_on(ST["s44"] + 2.4, .06); choir3(ST["s44"] + 1.0, 4.0, .045, 165, .75)

    # ---------- capa «sting» (voces y golpes): se atenúa muy poco con el ducking para que suene sobre la voz
    main = out; out = np.zeros(N)
    wail(A("s33", 12, 8, -.1), 3.4, .13, 294); wail(A("s33", 12, 8, .9), 2.6, .10, 349)                          # de la niebla… el lamento que se acerca
    ts = A("s33", 12, 11, -.05)
    boom(ts, .38, 1.8); rumble(ts, 2.2, .1, 36, 54); growl(ts + .02, 1.6, .08, 60); wail(ts + .2, 2.8, .10, 247)    # «una anciana…»: golpe de terror
    call(A("s32", 12, 3, -.2), 1.3, .12, 349); call(A("s32", 12, 3, .35), 1.3, .11, 330); call(A("s32", 12, 3, .9), 1.5, .10, 311)   # ¡José! ¡Pedro! ¡Miguel!
    call(ST["s21"] + 2.15, 1.7, .12, 349)                                                                        # «¡hijos!» en el hueco entre líneas
    wail(A("s28", 10, 11, 0), 3.2, .10, 294)                                                                    # «todavía se oye su voz»
    wail(A("s36", 13, 8, .3), 2.4, .08, 247)                                                                    # «¿alguien lo espera?»
    wail(A("s39", 14, 5, 0), 3.6, .09, 262)                                                                     # «ya no me espera nadie»: lamento triste
    wail(A("s42", 15, 14, .2), 3.0, .075, 330); ting(A("s42", 15, 14, .05), 1568, .05)                          # «todavía tibia»: su voz, tierna y lejana
    sting = out; out = main
    ve2 = lp(np.abs(voice), 7, 1); ve2 = ve2 / (np.percentile(ve2, 98) + 1e-9)
    sting = sting * (1 - 0.2 * np.clip(ve2 * 1.6, 0, 1))

    # ---------- ducking: la cama baja cuando habla la voz
    ve = lp(np.abs(voice), 7, 1); ve = ve / (np.percentile(ve, 98) + 1e-9)
    duck = 1 - 0.5 * np.clip(ve * 1.6, 0, 1)
    out = out * duck
    # huecos de silencio dramático: el brazo en alto, «¿Y a usted…», «nadie.», «todavía tibia»
    out *= (1 - .4 * window(wk(4, 3) + .2, wk(4, 4) + .05, .15) - .4 * window(wk(13, 5) + .4, wk(13, 6) - .05, .15)
            - .4 * window(wk(14, 10) + .2, wk(14, 11) + .1, .15) - .4 * window(wk(15, 12) + .35, wk(15, 13) + .05, .15))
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
