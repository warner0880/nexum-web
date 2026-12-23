"""Mezcla de audio sintetizada con numpy/scipy para «El Relámpago del Catatumbo» (ep. 24, no terror, FHD): voz + cama cálida (pad mayor, agua del lago siempre al fondo, brisa, grillos y ranas)
y los sonidos propios del episodio: la NOTA DE LUZ del relámpago (`glow`: nunca un trueno, porque la narración dice que «no se oye»), los cocuyos (`cocuyos`, `fly`), el lápiz que cuenta (`pencil`),
la piragua (`sail`), el frasco (`jar`, `lid`), cuerdas sueltas (`pluck`) y tiple ámbar en la minihistoria. Cuando el cielo se apaga, la cama entera se calla (`window`). Registro NO terror: sin capa «sting».
Tiempos de escena de build.py (ST, DUR) y de palabra de words.json (`wk(l,k)`).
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

    # ---------- cama: pad cálido (acordes mayores), agua del lago siempre al fondo, brisa, grillos y ranas de noche; todo se calla cuando el cielo se apaga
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
    out += pad * (0.05 + 0.06 * mask(SC(1, 2) + SC(4, 6) + SC(12, 17) + SC(20, 26) + SC(41, 47), .9))
    wind = bp(noise(), 120, 900, 2) * (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    out += wind * (0.018 + 0.05 * mask(["s03", "s06", "s19", "s24", "s27", "s28", "s29"], 1.5))
    lago = bp(noise(), 250, 1700, 2) * (.55 + .45 * np.sin(2 * np.pi * .33 * t + 1) ** 2) + lp(noise(), 420, 1) * .35 * (.5 + .5 * np.sin(2 * np.pi * .21 * t))
    out += lago * .030 * mask(SC(1, 4) + SC(7, 8) + SC(20, 26) + SC(28, 32) + SC(34, 37) + SC(40, 47), 1.0)
    gate = (np.sin(2 * np.pi * 38 * t) > 0.2) * (np.sin(2 * np.pi * 2.2 * t) > -0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.31 * t))
    cr = np.sin(2 * np.pi * 4300 * t) * lp(gate.astype(float), 120, 1) * 0.5 + np.sin(2 * np.pi * 5100 * t) * lp(np.roll(gate, 9000).astype(float), 120, 1) * 0.3
    out += cr * 0.030 * mask(SC(1, 2) + SC(8, 17) + SC(22, 23) + SC(30, 33) + SC(42, 43) + ["s46", "s47"], 1.2)

    # ---------- gancho: «Hay un relámpago que vuelve siempre al mismo lugar. Y una vez… no volvió.»
    frogs(.2, ST["s03"], .022, 1.6); oar(.5, .04); oar(1.5, .035)
    glow(.22, 1.7, .10, 196); glow(1.24, 1.3, .06, 220); glow(ST["s02"] + .74, 1.6, .10, 196)
    for k in range(4): plop(ST["s02"] + .12 + k * .4, .035 - .005 * k, 420 + 40 * k)
    out *= 1 - .75 * window(ST["s03"] + .9, wk(0, 13) + .5, .25)                    # la noche entera se calla
    ting(wk(0, 12) - .03, 659, .03); choir(wk(0, 13) + .1, 1.8, .03, 147, .6)
    # ---------- es el relámpago del Catatumbo, al sur del lago de Maracaibo, en Venezuela
    glow(ST["s04"] + .16, 1.8, .11, 196); choir3(wk(1, 4) - .1, 2.8, .055, 196, .55); drum(wk(1, 4) - .05, .12, 92); rows(ST["s04"] + .4, ST["s05"], 1.0, .03)
    whoosh(ST["s05"] - .1, .5, .05); ting(wk(1, 10) - .05, 1319, .045); ting(wk(1, 12) - .05, 1760, .045); drum(wk(1, 12) - .05, .10, 98)
    mist(ST["s06"], 1.8, .045); shimmer(ST["s06"] + .4, 1.8, .035); choir3(wk(1, 17) - .1, 2.4, .04, 165, .55); ting(wk(1, 19) - .05, 1976, .045)
    # ---------- de lejos se ve, pero no se oye. El cielo parpadea… en silencio
    frogs(ST["s07"], ST["s08"], .018, 1.2); glow(ST["s07"] + .35, 1.3, .05, 175)
    out *= 1 - .7 * window(wk(2, 4) - .05, wk(2, 7) + .55, .15)
    out *= 1 - .8 * window(wk(2, 11) - .05, wk(2, 12) + .85, .2)
    # ---------- mucho antes de que alguien lo midiera, los pueblos de esa tierra ya sabían contarlo
    pencil(ST["s09"] + .05, ST["s09"] + 1.45, .035); fires(ST["s10"], ST["s11"] + .5, .028); murmur(ST["s10"], ST["s11"] + .2, .016, 1000); pluck(ST["s10"] + .1, 196, .05); pluck(wk(3, 13) - .05, 293.7, .05); drum(wk(3, 14) - .05, .09, 88)
    # ---------- dicen que, para los barí, no es una tormenta. Son cocuyos.
    owl(ST["s11"] + .2, .03); drum(wk(4, 4) - .05, .12, 84); choir3(wk(4, 4) - .1, 2.0, .035, 165, .55)
    cocuyos(ST["s12"] + .4, ST["s13"], .030, 11); t_ = wk(4, 10) - .06; shimmer(t_, 1.2, .055); choir3(t_, 2.4, .055, 220, .55); fly(ST["s13"] + .1, 1.0, .03)
    # ---------- millones de cocuyos que se juntan cada noche para honrar a los padres de la creación
    cocuyos(ST["s14"], ST["s16"], .030, 14); glide_choir(ST["s14"] + .1, 2.9, .05, 196, 330, .55); drums(ST["s14"] + .2, ST["s16"] - .1, .21, .035, .07, 86)
    choir3(wk(5, 12) - .1, 3.0, .065, 220, .6); glow(wk(5, 12), 2.0, .06, 220)
    # ---------- uno solo apenas alumbra una hoja. Todos juntos encienden el cielo.
    out *= 1 - .5 * window(ST["s16"] + .1, ST["s17"] - .1, .3); ting(wk(6, 1) - .05, 1568, .05); fly(ST["s16"] + .5, 1.2, .022)
    cocuyos(ST["s17"], ST["s18"], .034, 18); glow(wk(6, 8), 2.0, .12, 196); choir3(wk(6, 8) - .1, 2.6, .07, 196, .55); drum(wk(6, 8) - .05, .16, 84); drum(wk(6, 10) - .05, .12, 84)
    # ---------- los wayuu y los yukpa lo cuentan de otra manera: son las almas de los muertos, que siguen brillando
    pluck(ST["s18"] + .1, 220, .05); drum(wk(7, 1) - .04, .10, 96); drum(wk(7, 4) - .04, .10, 84); pluck(wk(7, 4), 261.6, .045); glow(ST["s18"] + .4, 1.2, .04, 175)
    tA = wk(7, 12) - .1; choir3(tA, 3.6, .065, 175, .65); 
    for k in range(6): ting(ST["s20"] + .15 + k * .26, 880 * 2 ** (PENTA[k] / 12), .028); plop(ST["s20"] + .2 + k * .27, .022, 460 + 30 * k)
    glide_choir(ST["s21"] - .1, 2.2, .05, 220, 330, .6); glow(ST["s21"] + .4, 1.8, .07, 220)
    # ---------- unos ven gratitud. Otros, a quienes ya se fueron.
    cocuyos(ST["s22"], ST["s23"], .028, 9); drums(ST["s22"] + .1, ST["s23"] - .1, .2, .05, .06, 90); maracas(ST["s22"] + .1, ST["s23"] - .1, .2, .022)
    pluck(ST["s23"] + .15, 196, .045); pluck(ST["s23"] + .6, 246.9, .04); pluck(ST["s23"] + 1.1, 293.7, .04); creak(ST["s23"] + .3, 1.0, .02); choir(ST["s23"] + .5, 2.4, .035, 196, .65); ting(ST["s23"] + 1.15, 1175, .035)
    # ---------- y los navegantes, perdidos en la noche, veían un camino. Lo llamaron el Faro de Maracaibo.
    sail(ST["s24"], ST["s27"] - .2, .055); conch(ST["s24"] + .6, 1.7, .035, 147); lap(ST["s24"], ST["s27"], .03)
    glow(ST["s25"] + .18, 1.8, .11, 220)
    for k in range(7): ting(ST["s25"] + .28 + k * .07, 784 * 2 ** (PENTA[k] / 12), .030)
    choir3(wk(9, 13) - .1, 3.0, .06, 196, .55); drum(wk(9, 13) - .05, .13, 90); drum(wk(9, 15) - .05, .11, 90); glow(ST["s26"] + 1.6, 1.4, .06, 196)
    # ---------- pero en 2010, en plena sequía, el faro dejó de verse. Pasaron semanas.
    drum(wk(10, 2) - .06, .13, 70, .8); cicadas(ST["s27"], ST["s28"] + .1, .030)
    for k in range(5): place(burst(.03, 700, 3500, 90), ST["s27"] + .4 + k * .43, .05)
    glow(ST["s28"], 1.2, .05, 165); out *= 1 - .7 * window(ST["s28"] + .95, ST["s29"] + .1, .35)
    for k in range(7): ting(ST["s29"] + .06 + k * .15, 523.25 * 2 ** (-k * 2 / 12), .032)
    # ---------- MINIHISTORIA: tarjeta ámbar y tiple; la niña guarda cocuyos en un frasco
    for k in range(3): ting(ST["s30"] + .12 + k * .26, 1568 * 2 ** (k / 12), .04)
    tiple(ST["s30"] + .1, ST["s34"] + .2, .3, .13, wet=.45, cut=3200); rows(ST["s30"] + .4, ST["s32"], 1.3, .03); cocuyos(ST["s30"], ST["s34"], .022, 4)
    fly(ST["s32"] + .1, 1.6, .035); jar(ST["s32"] + 1.85, .05); creak(ST["s33"] + .3, 1.0, .03)
    # ---------- cuando el cielo se apagó, su frasco era la única luz
    glow(ST["s34"] - .1, 1.0, .06, 165); ting(wk(12, 4) - .04, 523, .04); thud(wk(12, 4) + .05, .07, 72, .4); out *= 1 - .65 * window(wk(12, 4) + .1, wk(12, 6) - .1, .15)
    ting(wk(12, 6) - .04, 1319, .045); cocuyos(ST["s35"], ST["s36"], .022, 4); choir(wk(12, 9) - .1, 2.2, .03, 196, .6)
    # ---------- todos querían verlo, y ella lo abrazaba: «Son míos»
    murmur(ST["s36"], ST["s37"] + .4, .030, 1300); steps(ST["s36"] + .1, ST["s37"], .27, .05); rustle(wk(12, 17), .5, .04); jar(wk(12, 17) + .1, .03)
    out *= 1 - .7 * window(wk(12, 18) - .1, wk(12, 19) + .5, .12); drum(wk(12, 19) + .55, .07, 74, .7)
    # ---------- hasta que una noche notó que ellos también se estaban apagando
    for k in range(9): ting(ST["s39"] + .4 + k * .2, 1568 * 2 ** (-(0, 2, 4, 7, 9, 12, 14, 16, 19)[k] / 12), .036 * (1 - .07 * k))
    pluck(ST["s38"] + .1, 220, .045); pluck(ST["s38"] + .9, 174.6, .045); pluck(ST["s39"] + .1, 146.8, .05); thud(ST["s39"] + 1.38, .03, 190, .1); ting(ST["s39"] + 1.38, 2093, .02); heart(ST["s39"] + .3, ST["s40"], .8, .95, .03, .02)
    # ---------- salió al borde de su casa… y abrió el frasco
    steps(ST["s40"] + .1, ST["s40"] + 1.7, .42, .06); creak(ST["s40"] + .5, .5, .03); lid(wk(14, 7) - .35, .10); shimmer(wk(14, 7) + .25, 1.2, .045); cocuyos(wk(14, 7) + .3, ST["s42"], .03, 9)
    # ---------- los cocuyos subieron, uno por uno, hacia el monte (cada uno, una nota que sube)
    tiple(ST["s42"], ST["s44"] + .1, .3, .10, wet=.5, cut=3400); cocuyos(ST["s42"], ST["s43"], .030, 12); glide_choir(ST["s42"], 2.6, .06, 196, 330, .55); fly(ST["s42"] + .1, 1.0, .03); laugh(ST["s42"] + .3, 360, 3, .016, .14)
    for k in range(10): ting(ST["s43"] + .1 + k * .17, 784 * 2 ** (PENTA[k] / 12), .036)
    # ---------- y allá lejos, sin hacer ruido, el cielo… parpadeó
    tP = wk(15, 8); out *= 1 - .82 * window(wk(15, 3) - .1, tP - .06, .3)
    glow(tP - .02, 3.0, .17, 196); choir3(tP - .02, 4.0, .09, 196, .6); shimmer(tP + .1, 1.8, .05); drum(tP, .12, 78, .9)
    for k in range(6): ting(tP + .15 + k * .11, 784 * 2 ** (PENTA[k] / 12), .034)
    # ---------- Y tú… ¿qué luz tienes guardada?
    cocuyos(ST["s46"], ST["s47"] + 4.5, .022, 4); fly(ST["s46"] + .3, 1.4, .025); pluck(wk(16, 3) - .05, 293.7, .05); pluck(wk(16, 5) - .05, 392, .05); glow(ST["s46"] + 1.7, 1.4, .05, 220)
    # ---------- cierre: tarjeta final (insignia; un cocuyo sale del frasco y, lejos, el cielo contesta), fundido a negro
    ting(ST["s47"] + .5, 1568, .04); fly(ST["s47"] + .8, 2.2, .035); choir3(ST["s47"] + 1.2, 4.2, .05, 147, .6); tiple(ST["s47"] + .4, ST["s47"] + 5.0, .34, .085, wet=.55, cut=2800)
    glow(ST["s47"] + 3.9, 2.4, .13, 196); ting(ST["s47"] + 3.95, 1976, .04)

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
