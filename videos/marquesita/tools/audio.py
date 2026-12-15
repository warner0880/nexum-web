"""Mezcla de audio sintetizada con numpy/scipy para «La Marquesita de La Sierpe» (ep. 11): voz + cama (pad menor, viento, grillos, agua que lame, ranas) y los
sonidos propios del episodio: GANADO (`moo` mugido con formante y vibrato, `stampede` galope de un hato, `snort` resoplido), PALOMAS (`wings`, `coo`), la PATADA al termitero
(`whoosh` + `thud`) y el COMEJÉN (`termites` crujido de miles de patitas), AGUA que nace (`water_form`), bajo el agua (`underwater`), ORO (`coins` monedas), arena
(`sand`), tela (`rustle`), temblor de tierra (`rumble`, `crackle`), campana grave final y el tiple ámbar de la minihistoria. Tiempos de escena de build.py (ST, DUR) y de
palabra de words.json (`wk(l,k)`). Incluye el limitador automático de la cama (ep. 5): simula voz×0.92 + cama×0.78 y baja la cama hasta que el pico quede ≤ -1.2 dB."""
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


    # ---------- cama: pad menor, viento suave, grillos y agua que lame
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
    NIGHT = ["s%02d" % k for k in range(1, 27)] + ["s39", "s40"]
    AMB = ["s%02d" % k for k in range(27, 35)]
    DAWN = ["s%02d" % k for k in range(35, 39)]
    out += pad * (0.05 + 0.05 * mask(["s01", "s02", "s04", "s14", "s15", "s16", "s17", "s18", "s19", "s23", "s24", "s26", "s31", "s32", "s33", "s38", "s39", "s40"], .8))
    wmod = (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    wind = bp(noise(), 120, 900, 2) * wmod
    out += wind * (0.03 + 0.06 * mask(["s01", "s02", "s05", "s16", "s17", "s18", "s24", "s29", "s31", "s39"], 1.5))
    gate = (np.sin(2 * np.pi * 38 * t) > 0.2) * (np.sin(2 * np.pi * 2.2 * t) > -0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.31 * t))
    cr = np.sin(2 * np.pi * 4300 * t) * lp(gate.astype(float), 120, 1) * 0.5 + np.sin(2 * np.pi * 5100 * t) * lp(np.roll(gate, 9000).astype(float), 120, 1) * 0.3
    out += cr * 0.035 * (mask(NIGHT, 1.6) + .8 * mask(AMB[:4], 1.6))
    lap(ST["s01"], ST["s05"], .035); lap(ST["s23"] + 1.5, ST["s27"], .04); lap(ST["s28"], ST["s31"], .04); lap(ST["s35"], ST["s38"], .035); lap(ST["s40"], END - 2, .03)
    frogs(ST["s01"], ST["s03"], .03, 1.2); frogs(ST["s13"], ST["s14"], .03, 1.6); frogs(ST["s24"], ST["s25"], .035, 1.6); frogs(ST["s28"], ST["s30"], .03, 1.3); frogs(ST["s40"], END - 1, .03, 1.2)

    # ---------- gancho: «una ciénaga entera nació de un pacto con el diablo» (retumbo, el agua se tiñe de rojo, el diablo sube)
    rumble(wk(0, 4) - .3, 2.0, .09, 38, 70); riser(wk(0, 8) - .6, .8, .09, 900); boom(wk(0, 8) - .02, .3, 1.5); heart(wk(0, 9), ST["s03"] + .3, .85, .65, .05, .09)
    splash(ST["s02"] + .3, .16, .8); growl(ST["s02"] + .55, 1.5, .1, 55); whisper(ST["s02"] + 1.2, 1.2, .05)
    # ---------- en La Mojana (mapa y alfiler) · la Marquesita de La Sierpe
    ting(ST["s03"] + .6, 1760, .06); ting(ST["s03"] + .78, 2349, .045); riser(ST["s03"] + .1, .6, .05, 1200)
    shimmer(ST["s04"] + .35, 1.1, .06); ting(ST["s04"] + .4, 1319, .05); owl(ST["s04"] + .9, .04)
    # ---------- una mujer rubia, que nunca se casó (arco, vela) · con más ganado del que nadie podía contar
    crackle(ST["s05"], ST["s06"], .015, 8); owl(ST["s05"] + .8, .04); creak(ST["s05"] + 1.4, .5, .03)
    for k, off in enumerate((.3, 1.1, 1.9)): moo(ST["s06"] + off, .06 - .01 * k, float(rng.uniform(92, 120)), 1.2, .3)
    stampede(ST["s06"] + .1, ST["s07"], .03, .3)
    # ---------- una patada convertía un comején en novillo
    tk = wk(3, 4) + .05
    whoosh2(tk - .33, .3, .22); thud(tk, .38, 70, .45); place(lp(burst(.5, 200, 2400, 9), 2400) * 1.6, tk, .15); termites(tk, ST["s08"] + .6, .06)
    shimmer(ST["s08"] + .3, 1.0, .07); riser(ST["s08"] + .1, .7, .07, 1100); moo(ST["s08"] + 1.0, .1, 100, 1.3, .35); thud(ST["s08"] + .65, .2, 62, .5)
    # ---------- y sus palomas oscurecían el cielo
    for k in range(5): wings(ST["s09"] + .1 + k * .45, 1.5, .05 + .01 * k)
    coo(ST["s09"] + .3, .035); coo(ST["s09"] + 1.2, .03); rumble(ST["s09"] + 1.0, 1.6, .06, 40, 60)
    # ---------- nadie sabía de dónde venía tanta riqueza · se murmuraba que tenía pacto con el diablo
    shimmer(ST["s10"] + .2, 1.0, .05); coins(ST["s10"] + .4, 6, .05); whisper(wk(4, 3) - .1, 1.2, .04)
    whisper(ST["s11"] + .15, 1.7, .07); growl(ST["s11"] + .5, 1.4, .08, 55); heart(ST["s11"], ST["s12"], .9, .7, .05, .08); riser(wk(4, 12) - .5, .6, .06, 900)
    # ---------- estaba en varios lugares a la vez (tres Marquesitas) · caminaba sobre las aguas
    for t_ in (.1, .55, 1.0): ting(ST["s12"] + t_ + .05, 1760 * 2 ** (t_ / 2), .05)
    shimmer(ST["s12"] + .3, 1.2, .05)
    for k in range(3): splash(ST["s13"] + .25 + k * .85, .045, .25)
    bubbles(ST["s13"], ST["s14"], .03, 4); shimmer(ST["s13"] + .2, 1.0, .04)
    # ---------- pero hubo un poder que no pudo repartir (las monedas caen) · el de la vida eterna (reloj de arena)
    for k in range(8): coins(ST["s14"] + .3 + k * .22, 2, .05)
    ting(ST["s14"] + .3, 1568, .05); riser(wk(5, 7) - .4, .5, .05, 900)
    shimmer(ST["s15"] + .15, 1.3, .08); sand(ST["s15"] + .2, ST["s16"], .03); ting(wk(5, 9), 1976, .05)
    # ---------- cuando sintió cerca su muerte (la vela se apaga) · el cielo dio señales (luna roja y cometa)
    heart(ST["s16"], ST["s17"] + .4, .9, .7, .05, .09); tm = wk(6, 4); hiss(tm, .8, .1); thud(tm, .12, 75, .3); sand(ST["s16"], ST["s17"], .02)
    whoosh2(ST["s17"] + .15, 1.9, .14, (200, 2600)); riser(ST["s17"] + .1, 1.4, .08, 1000); thunder(ST["s17"] + 1.0, .16, 2.6)
    for k in range(3): wings(ST["s17"] + .3 + k * .35, 1.2, .03)
    # ---------- la tierra tembló (grietas, la casa sacudida)
    rumble(ST["s18"], 2.4, .16, 34, 68); crackle(ST["s18"] + .1, ST["s18"] + 1.5, .05, 14)
    for t_ in (.1, .65, 1.15): thud(ST["s18"] + t_, .3, 58, .45); boom(ST["s18"] + t_, .12, .8)
    moo(ST["s18"] + .5, .06, 96, 1.0, .3); creak(ST["s18"] + .2, 1.2, .07)
    # ---------- y en La Sierpe todos tuvieron malos sueños
    whisper(ST["s19"] + .2, 1.6, .05); murmur(ST["s19"], ST["s19"] + 2.4, .03, 1400); heart(ST["s19"], ST["s20"], .9, .75, .04, .07)
    # ---------- entonces reunió sus rebaños frente a su casa (llegan de todas partes)
    stampede(ST["s20"] + .1, ST["s21"], .09, .24, .2)
    for k, off in enumerate((.3, .9, 1.5, 2.0)): moo(ST["s20"] + off, .06, float(rng.uniform(90, 125)), 1.1, .25)
    # ---------- y los hizo girar dos días enteros (el hato gira alrededor de la hacienda; el día y la noche pasan)
    stampede(ST["s21"], ST["s22"] + 2.5, .11, .21, .17); rumble(ST["s21"], 5.0, .06, 36, 60)
    for t_ in (.35, 1.2, 1.9): ting(ST["s21"] + t_, 880 if t_ < 1.0 else 1320, .035)
    wind_ = bp(noise(), 300, 1500, 1) * window(ST["s21"], ST["s23"], .5) * .05; out += wind_
    # ---------- los animales dieron vueltas y vueltas
    for k, off in enumerate((.2, 1.0, 1.7)): moo(ST["s22"] + off, .05, float(rng.uniform(88, 128)), 1.0, .35)
    # ---------- …hasta que se formó la ciénaga de La Sierpe (el agua brota y se traga la hacienda)
    stampede(ST["s23"], ST["s23"] + 1.4, .08, .15, .2); water_form(ST["s23"] + .35, ST["s23"] + 2.8, .13); splash(ST["s23"] + 1.0, .14, 1.2); bubbles(ST["s23"] + 1.0, ST["s24"], .05, 9)
    shimmer(ST["s23"] + 2.0, 1.2, .05)
    # ---------- dicen que en el centro del agua… quedaron enterrados su tesoro
    ting(ST["s24"] + .35, 1318, .045); ting(ST["s24"] + .8, 1760, .04); heart(ST["s24"] + .2, ST["s25"] + .3, .9, .8, .04, .06); owl(ST["s24"] + .5, .04)
    underwater(ST["s25"], ST["s27"], .07); bubbles(ST["s25"], ST["s27"], .05, 8); coins(ST["s25"] + .35, 7, .06); shimmer(ST["s25"] + .6, 1.0, .05)
    # ---------- …y el secreto de la vida eterna (el reloj bajo el agua)
    shimmer(ST["s26"] + .35, 1.5, .08); sand(ST["s26"] + .2, ST["s27"], .03); ting(wk(9, 13), 1760, .06); ting(wk(9, 16) + .1, 2093, .05); riser(wk(9, 16) - .3, 1.0, .06, 1000)
    # ---------- MINIHISTORIA: tarjeta con la canoa lejana, tiple ámbar
    for k in range(3): ting(ST["s27"] + .2 + k * .35, 1568 * 2 ** (k / 12), .045)
    creak(ST["s27"] + .3, .6, .03); tiple(ST["s27"] + .1, ST["s30"] - .05, .3, .15, wet=.45, cut=3200)
    # ---------- un pescador remó hasta el centro de la ciénaga
    for k in range(4): oar(ST["s28"] + .4 + k * .8, .06)
    wake(ST["s28"] + .2, ST["s29"], .05); owl(ST["s28"] + 1.0, .045); crackle(ST["s28"], ST["s29"], .015, 8)
    # ---------- el agua estaba quieta (silencio)
    bubble(ST["s29"] + .9, .04, 520); oar(ST["s29"] + .15, .03)
    # ---------- y de pronto se oyeron bramidos (mugidos lejanos con eco, tiembla la canoa)
    tmu = wk(11, 9)
    riser(tmu - .9, .9, .08, 800); rumble(tmu - .3, 2.2, .1, 36, 75)
    for k, (off, f0) in enumerate(((-.1, 82), (.6, 74), (1.2, 90))): moo(tmu + off, .14, f0, 1.5, .55)
    for t_ in (0, .9): thud(tmu + t_, .22, 60, .4)
    heart(tmu - .2, ST["s31"] + .6, .8, .55, .05, .12)
    # ---------- la canoa empezó a girar, despacio (vista desde arriba, el remolino)
    wake(ST["s31"], ST["s32"] + .4, .09); water_form(ST["s31"] + .2, ST["s31"] + 2.8, .07); moo(ST["s31"] + .5, .08, 78, 1.6, .6); moo(ST["s31"] + 1.7, .07, 88, 1.4, .6)
    creak(ST["s31"] + .3, 1.5, .05); rumble(ST["s31"], 3.2, .08, 36, 62)
    # ---------- rodeada por un rebaño invisible (cada cabeza aparece con un resoplido y un mugido sordo)
    t32 = wk(11, 16) - .2
    for k in range(11): snort(t32 + k * .18 + .02, .06)
    for k, off in enumerate((0, .5, 1.1)): moo(t32 + off, .11, float(rng.uniform(70, 95)), 1.4, .6)
    riser(t32 - .5, .6, .06, 900); heart(ST["s32"], ST["s33"] + .2, .75, .55, .07, .12); stampede(t32 + .3, ST["s33"], .02, .5)
    # ---------- y en el fondo brilló el oro
    underwater(ST["s33"], ST["s35"], .08); bubbles(ST["s33"], ST["s34"], .05, 8); shimmer(ST["s33"] + .2, 1.3, .1); coins(wk(12, 6) - .2, 8, .08); ting(wk(12, 6), 2093, .07)
    # ---------- llenó el bolsillo con las dos manos (cae el oro al bolsillo)
    for k in range(6): coins(ST["s34"] + .3 + k * .38 + .35, 3, .07); rustle(ST["s34"] + .3 + k * .38 + .3, .25, .035)
    heart(ST["s34"], ST["s35"], .75, .55, .06, .11); tiple(ST["s34"] + .2, ST["s35"] - .05, .3, .09, wet=.5, cut=2800)
    # ---------- al amanecer, la corriente lo dejó en la orilla
    rooster(ST["s35"] + .6, .07); birds(ST["s35"], ST["s38"], .035, 4.5); lap(ST["s35"], ST["s37"], .05)
    splash(ST["s36"] + .3, .06, .6); splash(ST["s36"] + 1.1, .05, .5); drag(ST["s36"] + .2, ST["s36"] + 1.2, .035)
    # ---------- metió la mano al bolsillo… (tela, monedas que ya no son)
    rustle(ST["s37"] + .5, 1.2, .06); heart(ST["s37"], ST["s38"] + .4, .85, .55, .05, .12); coins(ST["s37"] + 1.0, 2, .03)
    riser(wk(13, 13) - .4, .8, .08, 800)
    # ---------- …y sacó un puñado de comején (las monedas se vuelven comején)
    tc = wk(13, 15); termites(tc - .1, ST["s39"] + .3, .09, 60); gasp(tc, .06); sniff(tc + .5, .03)
    thud(wk(13, 19) - .05, .26, 62, .6); boom(wk(13, 19) - .05, .22, 1.8); rumble(wk(13, 19), 2.2, .06, 40, 55)
    # ---------- y tú… ¿qué darías por no morir nunca?
    sand(ST["s39"] + .2, ST["s40"] + 3.0, .035); termites(ST["s39"], ST["s39"] + 2.4, .035, 28); heart(ST["s39"], ST["s40"] + .6, .9, .75, .05, .09)
    whisper(wk(14, 2) - .05, 1.3, .045); riser(wk(14, 5) - .3, 1.2, .06, 900)
    # ---------- cierre: tiple suave, el último grano cae, campana grave y la pantalla se funde a negro
    tiple(ST["s40"] + .5, ST["s40"] + 4.0, .5, .09, wet=.8, cut=2400); termites(ST["s40"] + 1.0, ST["s40"] + 6.0, .025, 20)
    ting(ST["s40"] + 5.05, 2093, .05); toll(ST["s40"] + 5.1, .11); rumble(ST["s40"] + 4.5, 2.2, .04, 40, 50)

    # ---------- ducking: la cama baja cuando habla la voz
    ve = lp(np.abs(voice), 7, 1); ve = ve / (np.percentile(ve, 98) + 1e-9)
    duck = 1 - 0.5 * np.clip(ve * 1.6, 0, 1)
    out = out * duck
    # huecos de silencio dramático: la pausa tras «eterna.» (s14-s15), el «bolsillo…» (s37) y «Y tú…» (s39)
    out *= 1 - .4 * window(wk(5, 7) + .25, wk(5, 8) + .05, .15) - .45 * window(wk(13, 13) + .1, wk(13, 15) - .15, .2) - .45 * window(wk(14, 1) + .2, wk(14, 2) - .05, .2)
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
