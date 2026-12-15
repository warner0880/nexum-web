"""Mezcla de audio sintetizada con numpy/scipy para «El Duende» (ep. 10): voz + cama (pad menor, viento suave, grillos de cafetal, pájaros de amanecer) y los
sonidos propios del episodio: RISITAS DE NIÑO Y DE DUENDE (`giggle`, el «ji ji»), SILBIDO (`whistle`), PELOTA que rueda (`roll`), gritos de los padres (`shout`), pasos
pequeños (`step(s)`), cristal que se rompe, llaves (`ting`), nube de polvo (`pop`+`whoosh`), reloj del portal del tiempo (`tick`), portón que cruje (`creak`), «shhh»,
destellos de ojos (`ting`), tiple ámbar solo en la minihistoria y silencio dramático cuando la risa se detiene. Tiempos de escena de build.py (ST, DUR) y de palabra de
words.json (`wk(l,k)`). Incluye el limitador automático de la cama (ep. 5): simula voz×0.92 + cama×0.78 y baja la cama hasta que el pico quede ≤ -1.2 dB."""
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


    # ---------- sonidos propios de El Duende
    def whistle(at, dur, f0, f1, g=.1, wet=.5, vib=5.5, vd=.012, breath=.35, curve=1.0):
        # silbido humano: seno casi puro con glissando, vibrato leve que entra tarde, aire alrededor de la nota y entrada suave
        n = int(dur * SR); tt = np.arange(n) / SR; u = (tt / dur) ** curve
        f = (f0 + (f1 - f0) * u) * (1 + vd * np.sin(2 * np.pi * vib * tt) * np.minimum(1, tt / .25))
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.sin(ph) + .12 * np.sin(2 * ph) + bp(rng.standard_normal(n), 1500, 4200) * breath * .25
        x = x * np.minimum(1, tt / .06) * np.minimum(1, (dur - tt) / .12)
        place(verb(x, 1.6, wet) if wet else x, at, g)
    def giggle(at, n=3, g=.05, f0=950, wet=.3):             # risita de niño/duende: «ji ji ji», sílabas cortas con tono que baja y aire
        tk = at
        for k in range(n):
            d_ = .1 + .02 * (k % 2); m = int(d_ * SR); tt = np.arange(m) / SR
            f = f0 * (1.12 - .28 * tt / d_) * (1 - .03 * k); ph = 2 * np.pi * np.cumsum(f) / SR
            v = sum(np.sin(h * ph) / h ** 1.1 for h in range(1, 8)) + bp(rng.standard_normal(m), 2500, 7000) * .25
            v = bp(v, 600, 4200) * np.sin(np.pi * tt / d_) ** 1.3
            sig = verb(v, .8, wet) if wet else v
            place(sig, tk, g); tk += .15 + .02 * rng.uniform(-1, 1)
    def shout(at, dur, f0, g=.12, wet=.5):                  # grito lejano «¡niñooo!»: voz con formantes de «o» que sube
        n = int(dur * SR); tt = np.arange(n) / SR; f = f0 * (1 + .1 * np.sin(2 * np.pi * 5 * tt)) * (1 + .22 * np.minimum(1, tt / (dur * .7)))
        ph = 2 * np.pi * np.cumsum(f) / SR; v = sum(np.sin(h * ph) / h ** 1.05 for h in range(1, 13))
        v = (bp(v, 380, 700) * 1.2 + bp(v, 800, 1200) * .7) * np.minimum(1, tt / .05) * np.minimum(1, (dur - tt) / .25)
        place(verb(v, 1.4, wet), at, g)
    def roll(a, b, g=.05):                                  # pelota que rueda por tierra: murmullo grave con pulsos
        n = int((b - a) * SR); tt = np.arange(n) / SR
        x = (bp(rng.standard_normal(n), 140, 900) * (.5 + .5 * np.sin(2 * np.pi * 6 * tt)) + lp(rng.standard_normal(n), 260, 1) * .5)
        place(x * np.minimum(1, tt / .08) * np.minimum(1, (n / SR - tt) / .3), a, g)
    def tick(at, g=.05):                                    # tic del reloj del portal (golpe y seno por separado: longitudes distintas)
        place(burst(.025, 1800, 6500, 110) * 1.4, at, g); m = int(.03 * SR); place(np.sin(2 * np.pi * 1300 * np.arange(m) / SR) * .2 * np.exp(-np.arange(m) / SR * 90), at, g)
    def shh(at, dur=.9, g=.08):                             # «shhh» con el dedo en los labios
        n = int(dur * SR); tt = np.arange(n) / SR
        place(bp(rng.standard_normal(n), 3200, 8800) * np.hanning(n) ** .9 * (.7 + .3 * np.sin(2 * np.pi * 2 * tt)), at, g)
    def glint(at, g=.04, f=2093): ting(at, f, g)            # destello de ojos de duende
    def lantern_sway(a, b, g=.025):                         # asas de farol que rechinan
        creak(a, min(.5, b - a), g)

    # ---------- voz
    voice = np.zeros(N)
    el = json.load(open("tools/el.json")); x, sr = sf.read(el["master"], dtype="float32"); x = x if x.ndim == 1 else x[:, 0]
    assert sr == SR, (sr, SR)
    a = int(el["offset"] * SR); b = min(N, a + len(x)); voice[a:b] += x[:b - a]
    voice = np.clip(voice * 0.95, -1, 1)
    sf.write("assets/audio/voice.wav", voice, SR, subtype="PCM_16")


    # ---------- cama: pad menor, viento suave, grillos de cafetal y pájaros de amanecer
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
    NIGHT = ["s%02d" % k for k in range(1, 22)] + ["s24", "s25", "s26", "s34", "s40", "s41", "s42"]
    AMB = ["s%02d" % k for k in range(27, 34)]
    DAWN = ["s22", "s23"] + ["s%02d" % k for k in range(35, 40)]
    out += pad * (0.05 + 0.05 * mask(["s01", "s04", "s14", "s16", "s17", "s18", "s19", "s20", "s21", "s26", "s33", "s34", "s40", "s41"], .8))
    wmod = (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    wind = bp(noise(), 120, 900, 2) * wmod
    out += wind * (0.03 + 0.06 * mask(["s01", "s03", "s14", "s16", "s20", "s24", "s25", "s26", "s38", "s41"], 1.5))
    gate = (np.sin(2 * np.pi * 38 * t) > 0.2) * (np.sin(2 * np.pi * 2.2 * t) > -0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.31 * t))
    cr = np.sin(2 * np.pi * 4300 * t) * lp(gate.astype(float), 120, 1) * 0.5 + np.sin(2 * np.pi * 5100 * t) * lp(np.roll(gate, 9000).astype(float), 120, 1) * 0.3
    out += cr * 0.035 * (mask(NIGHT, 1.6) + .8 * mask(AMB[:6], 1.6))
    birds(ST["s22"], ST["s24"] - .3, .03, 4); birds(ST["s35"], ST["s40"] - .5, .028, 4)


    wkt = lambda l, k: wk(l, k)
    td = wk(13, 5)                      # «detuvo»: la risa se detiene
    # ---------- gancho: el niño habla de su amiguito · tras la mata asoma un sombrero
    glint(wk(0, 12) - .1, .04); giggle(wk(0, 12) + .35, 2, .035, 1000, .5); owl(ST["s03"] + .8, .04)
    # ---------- el Duende: pasos pequeños, sombrero enorme, pies al revés (huellas que aparecen una a una)
    steps(ST["s04"] + .2, ST["s05"], .3, .045); giggle(ST["s04"] + 1.4, 2, .03, 1050, .45)
    riser(wk(2, 4) - .4, .5, .06, 900); ting(wk(2, 4), 1760, .05); whoosh(ST["s05"] + .2, .5, .05); glint(wk(2, 10) - .1, .045, 2349)
    steps(ST["s06"] + .2, ST["s07"], .4, .06)
    for k in range(4): pop(ST["s06"] + .5 + .22 * k, .05)
    ting(ST["s06"] + 1.2, 1568, .04)
    for k in range(6): pop(ST["s07"] + .3 + .2 * k, .04)
    # ---------- cafetales y casas viejas: hojas, ojos que brillan, crujidos
    leaves(ST["s08"], ST["s09"], .04, 10); glint(ST["s08"] + .8, .04); giggle(ST["s08"] + 1.6, 2, .03, 900, .6)
    creak(ST["s09"] + .4, .9, .05); glint(wk(3, 7) - .1, .04); whisper(ST["s09"] + 1.4, 1.0, .04)
    # ---------- travesuras: el jarrón cae y se rompe · se esconden las llaves · se ríe bajito
    whoosh(ST["s10"] + .95, .5, .06); glass(ST["s10"] + 1.95, .17); giggle(wk(4, 10), 3, .05, 1000, .35)
    for k in range(3): ting(ST["s11"] + .35 + k * .18, 2600 + 300 * k, .035)
    ting(ST["s11"] + 1.05, 3100, .045); steps(ST["s11"] + .2, ST["s12"], .32, .045)
    # ---------- jugar con los niños: ronda, risitas, saltos
    for k in range(8): step(ST["s12"] + .26 * k, .05)
    giggle(ST["s12"] + 1.0, 3, .05, 900); giggle(ST["s12"] + 1.3, 3, .05, 1250); giggle(ST["s12"] + 1.6, 3, .04, 650)
    # ---------- se les aparece (nube de polvo) · les silba desde el monte
    ta = wk(5, 13); pop(ta - .03, .1); whoosh(ta - .1, .35, .08); ting(ta + .05, 1568, .06); giggle(ta + .5, 2, .04, 650, .4)
    tw = wk(5, 19); riser(tw - .6, .5, .05, 1200); whistle(tw - .05, .9, 1900, 2700, .13, .4, 6); whistle(tw + 1.1, .7, 1700, 2300, .07, .85)
    # ---------- lo sigue · piedras que se encienden · cueva escondida
    steps(ST["s15"] + .05, ST["s16"], .55, .06); steps(ST["s15"] + .2, ST["s16"], .55, .04); giggle(ST["s15"] + .6, 3, .035, 720, .45)
    for k in range(8): ting(ST["s16"] + .3 + .22 * k, 880 * 2 ** (k / 5), .04)
    steps(ST["s16"] + .2, ST["s17"], .6, .06); owl(ST["s16"] + .6, .04); whisper(ST["s16"] + .8, 1.2, .04); rumble(ST["s16"], 2.2, .05, 40, 70)
    rumble(ST["s17"], 2.2, .06, 40, 65); shimmer(ST["s17"] + .4, 1.2, .05); riser(ST["s17"] + .5, .4, .05, 1000); steps(ST["s17"] + .1, ST["s18"], .6, .05); giggle(ST["s17"] + 1.5, 3, .04, 700, .5)
    # ---------- allá el tiempo no pasa igual: reloj acelerado en el portal
    riser(ST["s18"], 3.0, .1, 1000); giggle(ST["s18"] + .4, 3, .05, 900); giggle(ST["s18"] + .9, 3, .045, 650)
    tt_, per = ST["s18"] + .2, .5
    while tt_ < ST["s19"]: tick(tt_, .04); tt_ += per; per = max(.12, per * .9)
    ting(ST["s19"] + .3, 1319, .05); t2 = wk(7, 10) - .1
    riser(t2 - .5, .5, .12, 800); whoosh(t2, 1.2, .16); zap(t2 + .05, .14)
    for k in range(14): tick(t2 + k * .1, .05)
    # ---------- los padres lo buscan gritando · solo oyen una risa pequeña
    shout(wk(8, 4) - .1, 1.0, 190, .13, .55); shout(wk(8, 4) + .25, .9, 330, .09, .55); steps(ST["s20"], ST["s21"], .8, .07); steps(ST["s20"] + .2, ST["s21"], .8, .05)
    glint(wk(8, 11) - .3, .04)
    for k, off in enumerate((-.2, .4, .9)): giggle(wk(8, 11) + off, 3, .05, 950, .8)
    whisper(ST["s21"] + .8, 1.4, .04); steps(ST["s21"], ST["s21"] + 1.6, .8, .05)
    # ---------- los que vuelven (amanecer) · nunca cuentan · la ventana
    rooster(ST["s22"] + .2, .05)
    tt_, k = ST["s22"], 0
    while tt_ < ST["s23"]: step(tt_, .04 + .05 * k / 4); tt_ += .55; k += 1
    shh(ST["s23"] + .7, .9, .08)
    whisper(ST["s24"] + .3, 1.6, .045); giggle(wk(9, 15) - .05, 3, .04, 900, .85)
    steps(ST["s25"], ST["s26"], .55, .08); steps(ST["s25"] + .1, ST["s26"], .7, .07); steps(ST["s25"] + .3, ST["s26"], .6, .05)
    # ---------- solo en el monte: ojos que se encienden uno a uno
    for k in range(9): ting(ST["s26"] + .2 + k * .19, 2093 + 120 * k, .02)
    heart(ST["s26"] + .3, ST["s27"], .6, .4, .05, .1); riser(ST["s26"] + .3, 1.5, .07, 900); whisper(ST["s26"] + .8, 1.5, .05)
    # ---------- MINIHISTORIA: tarjeta, tiple ámbar, la niña de Antioquia
    for k in range(3): ting(ST["s27"] + .2 + k * .35, 1568 * 2 ** (k / 12), .045)
    creak(ST["s27"] + .25, .6, .03)
    tiple(ST["s27"] + .1, td - .2, .3, .14, wet=.45, cut=3200)
    dog(ST["s28"] + .8, .04, 400)
    roll(ST["s29"] + .35, ST["s29"] + 1.3, .05); roll(ST["s29"] + 1.9, ST["s29"] + 3.0, .05); ting(ST["s29"] + 1.4, 1760, .04); giggle(ST["s29"] + .5, 3, .05, 950, .4)
    glint(wk(12, 9) - .1, .045); giggle(wk(12, 9) + .25, 2, .04, 650, .5)
    riser(ST["s32"] + .3, .8, .07, 900); rumble(ST["s32"] + .5, 2.0, .07, 40, 70); glint(wk(12, 13) - .1, .05)
    # ---------- una tarde la risa se detuvo (risas que se cortan en seco → silencio)
    for off, n_ in ((.4, 3), (1.05, 3), (1.6, 2)): giggle(ST["s33"] + off, n_, .05, 1000, .3)
    thud(td + .05, .12, 70, .4); rumble(td + .1, 1.4, .07, 35, 55)
    # ---------- tres días de búsqueda (día y noche, pájaros y búhos, gritos lejanos)
    steps(ST["s34"], ST["s35"], .85, .06); murmur(ST["s34"], ST["s35"], .03, 1400)
    for k in range(3): birds(ST["s34"] + .5 + .9 * k, ST["s34"] + .95 + .9 * k, .035, 8)
    owl(ST["s34"] + .2, .04); owl(ST["s34"] + 1.4, .04)
    shout(ST["s34"] + .8, .9, 190, .05, .85); shout(ST["s34"] + 2.0, .9, 300, .045, .85)
    # ---------- al tercer amanecer: el portón cruje · flores · abrazo
    creak(ST["s35"] + .2, 1.0, .06); rooster(ST["s35"] + .3, .05); steps(ST["s35"] + .3, ST["s36"], .6, .05)
    leaves(ST["s36"], ST["s37"], .04, 10)
    steps(ST["s37"], ST["s37"] + 1.2, .25, .1); ting(ST["s37"] + 1.25, 1568, .06); ting(ST["s37"] + 1.3, 2349, .05); giggle(ST["s37"] + 1.3, 3, .06, 1000, .25); heart(ST["s37"] + 1.3, ST["s38"], .7, .6, .05, .07)
    tiple(ST["s35"] - .2, ST["s40"] - .2, .55, .08, wet=.8, cut=2200)
    glint(wk(15, 3) - .1, .045); giggle(wk(15, 5) + .1, 2, .035, 650, .6)
    giggle(ST["s39"] + .5, 3, .05, 700, .35); giggle(ST["s39"] + 1.2, 3, .05, 640, .35); leaves(ST["s39"], ST["s40"], .035, 9)
    # ---------- ¿con quién juegan los niños cuando nadie los ve?
    for k in range(5): ting(ST["s40"] + .3 + k * .35, 1760 + 160 * k, .03)
    riser(wk(16, 2) - .4, 1.0, .07, 900); growl(ST["s40"] + .5, 1.2, .04, 60); whisper(wk(16, 3), 1.2, .045)
    roll(ST["s41"] + .3, ST["s41"] + 1.6, .05); giggle(ST["s41"] + .4, 3, .05, 950, .3)
    tn = wk(16, 10); ting(tn - .05, 2093, .05); giggle(tn + .15, 3, .05, 650, .7); riser(tn - .6, .6, .06, 900)
    # ---------- cierre: tiple suave, huellas que se alejan, un último destello y risita lejana, fundido a negro
    tiple(ST["s42"] + .5, ST["s42"] + 2.2, .5, .08, wet=.8, cut=2400)
    for k in range(10): pop(ST["s42"] + 1.3 + .2 * k, .03)
    ting(ST["s42"] + 3.4, 2093, .04); giggle(ST["s42"] + 3.6, 3, .04, 650, .9); rumble(ST["s42"] + 2.2, 3.5, .04, 40, 50)

    # ---------- ducking: la cama baja cuando habla la voz
    ve = lp(np.abs(voice), 7, 1); ve = ve / (np.percentile(ve, 98) + 1e-9)
    duck = 1 - 0.5 * np.clip(ve * 1.6, 0, 1)
    out = out * duck
    # huecos de silencio dramático: tras «detuvo» (la risa se corta) y bajo «risa pequeña»
    out *= 1 - .55 * window(td + .3, wk(13, 6) - .05, .15) - .4 * window(wk(8, 11) + .6, wk(8, 12) + .1, .2)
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

