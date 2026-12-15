"""Mezcla de audio sintetizada con numpy/scipy para «El Dorado» (ep. 12): voz + cama (pad menor, viento de páramo, grillos, agua que lame, fogatas) y los sonidos
propios del episodio: TAMBORES muiscas (`drum`), caracola/fotuto (`conch`), multitud (`murmur`), fogatas (`crackle`), remos y agua (`oar`, `splash`, `lap`, `wake`),
polvo de oro soplado (`blow`) y pinceladas de resina (`brush`), metal de los conquistadores (`clank`, `march`), picos contra la roca (`pick`), cascada y derrumbe (`cascade`,
`rockfall`), brillo del oro (`shimmer`, `coins`, `ting`) y el tiple ámbar de la minihistoria. Tiempos de escena de build.py (ST, DUR) y de palabra de words.json (`wk(l,k)`).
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

    # ---------- cama: pad menor, viento de páramo, grillos y agua que lame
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
    NIGHT = ["s06", "s07", "s09", "s15", "s20", "s21", "s26", "s30", "s43"]
    AMB = ["s%02d" % k for k in range(32, 42)]
    out += pad * (0.05 + 0.05 * mask(["s01", "s02", "s05", "s11", "s14", "s19", "s22", "s25", "s30", "s31", "s32", "s44", "s45"], .8))
    wmod = (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    wind = bp(noise(), 120, 900, 2) * wmod
    out += wind * (0.03 + 0.06 * mask(["s03", "s04", "s05", "s23", "s24", "s25", "s26", "s27", "s30", "s42"], 1.5))
    gate = (np.sin(2 * np.pi * 38 * t) > 0.2) * (np.sin(2 * np.pi * 2.2 * t) > -0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.31 * t))
    cr = np.sin(2 * np.pi * 4300 * t) * lp(gate.astype(float), 120, 1) * 0.5 + np.sin(2 * np.pi * 5100 * t) * lp(np.roll(gate, 9000).astype(float), 120, 1) * 0.3
    out += cr * 0.03 * (mask(NIGHT, 1.6) + .7 * mask(["s39", "s42"], 1.2))
    lap(ST["s01"], ST["s06"], .03); lap(ST["s08"], ST["s10"], .03); lap(ST["s12"], ST["s17"], .04); lap(ST["s19"], ST["s20"], .035); lap(ST["s30"], ST["s31"], .04)
    lap(ST["s33"], ST["s39"], .035); lap(ST["s43"], END - 2, .03)

    # ---------- gancho: «El Dorado no era una ciudad. Era un hombre.»
    shimmer(ST["s01"] + .25, 1.3, .07); ting(ST["s01"] + .35, 2349, .05); riser(wk(0, 6) - .5, .6, .05, 1000)
    conch(wk(0, 6) - .05, 1.8, .06, 174); shimmer(wk(0, 6), 1.2, .06); coins(ST["s02"] + .5, 4, .04); heart(ST["s02"], ST["s03"], .9, .8, .035, .05)
    # ---------- cuentan que, en las montañas de Colombia, los muiscas tenían una laguna sagrada: Guatavita
    birds(ST["s03"], ST["s05"], .02, 2.0); murmur(ST["s04"], ST["s05"], .02, 1400); steps(ST["s04"] + .2, ST["s04"] + 1.4, .62, .05)
    conch(wk(1, 11) - .1, 2.2, .06, 164); shimmer(wk(1, 12), 1.4, .05); ting(wk(1, 12) + .1, 1568, .04)
    # ---------- cuando un nuevo cacique tomaba el mando (dos fogatas) · el pueblo entero se reunía a su orilla, antes del amanecer
    crackle(ST["s06"], ST["s08"] + 2.9, .03, 10); murmur(ST["s06"], ST["s09"], .03, 1600); drums(ST["s06"] + .3, ST["s08"] + 2.5, .62, .05, .09, 96)
    steps(ST["s07"], ST["s08"], .58, .06); murmur(ST["s07"], ST["s08"], .045, 1800); birds(ST["s08"] + .4, ST["s09"], .015, 2.0)
    # ---------- le cubrían el cuerpo con resina (pinceladas) y le soplaban polvo de oro (polvo)
    brush(ST["s09"] + .25, ST["s10"] - .1, .26, .05); crackle(ST["s09"], ST["s10"], .02, 9); murmur(ST["s09"], ST["s10"] + 1.0, .02, 1300)
    for k in range(4): blow(ST["s10"] + .28 + k * .42, .42, .07)
    shimmer(ST["s10"] + .5, 1.6, .06); dust_fall(ST["s10"] + .5, ST["s11"] + .3, .03)
    # ---------- hasta que brillaba de pies a cabeza
    tb = wk(3, 13) - .15; riser(tb - .5, .6, .07, 1000); shimmer(tb, 1.6, .1); ting(tb + .05, 2093, .07); ting(tb + .2, 3136, .05); conch(tb, 2.2, .07, 196); coins(tb + .1, 5, .05)
    # ---------- subía a una balsa cargada de oro y esmeraldas
    creak(ST["s12"] + .2, 1.2, .06); coins(ST["s12"] + .8, 6, .05); oar(ST["s12"] + 1.6, .05); oar(ST["s12"] + 2.5, .05); drums(ST["s12"] + .2, ST["s14"] + 1.5, .7, .035, .055, 92)
    # ---------- y remaba hasta el centro de la laguna
    for k in range(3): oar(ST["s13"] + .15 + k * .5, .08)
    wake(ST["s13"], ST["s14"] + 1.2, .06); shimmer(ST["s14"] + .3, 1.2, .06); ting(ST["s14"] + .35, 1760, .05)
    # ---------- mientras la orilla ardía en fogatas (fuego, multitud, tambores)
    crackle(ST["s15"], ST["s16"] + 2.0, .06, 16); murmur(ST["s15"], ST["s17"], .06, 2000); drums(ST["s15"] + .1, ST["s17"] + 1.0, .5, .1, .15, 100)
    conch(ST["s15"] + .3, 2.2, .07, 164)
    # ---------- arrojaba las ofrendas al agua (cuatro objetos: whoosh, chapoteo y tintineo)
    for k in range(4):
        t0_ = ST["s16"] + .25 + k * .5
        whoosh2(t0_, .5, .09, (400, 3600)); splash(t0_ + .62, .09, .5); ting(t0_ + .62, float(rng.choice([1568, 1760, 2093, 2349])), .05)
    # ---------- y se sumergía tras ellas (bajo el agua)
    ts = wk(5, 11) - .05
    splash(ts, .2, 1.1); underwater(ts, ST["s19"], .09); bubbles(ts + .1, ST["s19"] - .5, .05, 9); shimmer(ts + .2, 1.8, .07); coins(ts + .5, 5, .05)
    # ---------- no era riqueza (el oro dormido; pausa) · era una ofrenda a los dioses del agua
    coins(ST["s18"] + .25, 4, .03); shimmer(ST["s18"] + .3, 1.2, .045)
    birds(ST["s19"] + .2, ST["s20"], .03, 3.0); conch(wk(6, 4) - .1, 2.4, .08, 174); shimmer(wk(6, 8), 1.4, .06); ting(wk(6, 10), 2349, .05); lap(ST["s19"], ST["s20"], .04)
    # ---------- cuando los españoles lo oyeron… (campamento: fuego, voces, pasos, metal)
    crackle(ST["s20"], ST["s22"], .05, 12); murmur(ST["s20"], ST["s22"], .04, 1500); march(ST["s20"] + .1, ST["s20"] + 1.4, .55, .07); clank(ST["s20"] + 1.7, .06)
    # ---------- solo escucharon una palabra: dorado.
    heart(ST["s21"], ST["s22"] + .2, .85, .65, .05, .09); riser(wk(7, 8) - .6, .6, .07, 900)
    td = wk(7, 9) - .02
    boom(td, .32, 1.6); thud(td, .22, 62, .6); shimmer(td, 1.6, .1); ting(td + .02, 2349, .07); coins(td + .1, 7, .06)
    # ---------- expediciones enteras se perdieron buscando una ciudad de oro que nunca encontraron (marcha, niebla, espejismo, casco)
    march(ST["s23"] + .05, ST["s24"] + .3, .56, .1); wind_ = bp(noise(), 250, 1400, 1) * window(ST["s23"], ST["s26"], .6) * .04; out += wind_
    whisper(ST["s24"] + .2, 1.1, .05); heart(ST["s24"], ST["s25"], .95, .8, .04, .07); owl(ST["s24"] + .5, .04)
    shimmer(ST["s25"] + .1, 1.4, .07); ting(wk(8, 6) - .05, 1760, .06); ting(wk(8, 8), 2349, .05)
    clank(ST["s26"] + .35, .07); drums(ST["s26"] + .6, ST["s27"] - .1, 1.1, .04, .03, 80); conch(ST["s26"] + .2, 1.8, .045, 130)
    # ---------- cuentan que hasta abrieron un tajo en la montaña para vaciar la laguna (picos, cascada), pero un derrumbe lo tapó
    for k in range(7): pick(ST["s27"] + .35 + k * .33, .09)
    murmur(ST["s27"], ST["s28"], .02, 1200); rumble(ST["s27"] + .3, 2.0, .05, 40, 60)
    tc = ST["s28"] + .1; cascade(tc, ST["s29"] + .3, .12); water_form(tc, tc + 1.6, .07); splash(tc + .2, .07, .9)
    tr = wk(9, 14) - .05
    riser(tr - .4, .4, .06, 900); rockfall(tr, ST["s30"] + .1, .26); boom(tr, .4, 2.0); rumble(tr, 2.0, .1, 34, 55)
    # ---------- y dicen que, en el fondo, aún duerme el oro de los caciques (silencio, luego brillo)
    lap(ST["s30"], ST["s31"], .05); owl(ST["s30"] + .8, .04); heart(ST["s30"], ST["s31"] + 1.0, .95, .85, .035, .05)
    underwater(ST["s31"], ST["s32"], .08); bubbles(ST["s31"], ST["s32"], .04, 6); shimmer(wk(10, 8), 1.6, .07); coins(wk(10, 8) + .3, 5, .04); conch(wk(10, 8) - .05, 2.6, .05, 146)
    # ---------- MINIHISTORIA: tarjeta ámbar, tiple
    for k in range(3): ting(ST["s32"] + .2 + k * .35, 1568 * 2 ** (k / 12), .045)
    tiple(ST["s32"] + .1, ST["s39"] - .05, .3, .14, wet=.45, cut=3200); lap(ST["s32"], ST["s34"], .04)
    # ---------- unos campesinos vieron salir de la laguna a un hombre cubierto de oro
    birds(ST["s33"], ST["s36"], .03, 3.0); steps(ST["s33"] + .1, ST["s33"] + .9, .62, .04); murmur(ST["s33"], ST["s34"], .02, 1200)
    water_form(ST["s34"] + .1, ST["s35"] + .2, .08); rumble(ST["s34"], 1.8, .05, 36, 56); shimmer(ST["s34"] + .5, 1.3, .06)
    te = wk(11, 13) - .1; splash(te, .12, 1.2); shimmer(te, 1.8, .1); ting(te + .02, 2093, .07); conch(te, 2.0, .06, 164); gasp(te + .3, .05)
    # ---------- caminó despacio entre ellos, dejando caer polvo dorado sobre sus manos (pasos lentos, polvo que cae)
    steps(ST["s36"] + .2, ST["s36"] + 2.1, .75, .06); shimmer(ST["s36"] + .3, 1.6, .05); coins(ST["s36"] + 1.5, 3, .03); gasp(ST["s36"] + 1.2, .035)
    dust_fall(ST["s37"] + .2, ST["s37"] + 2.8, .05); blow(ST["s37"] + .15, .9, .04); shimmer(ST["s37"] + .6, 1.8, .07)
    # ---------- y volvió al agua sin decir nada (pasos que se alejan, el agua lo cubre, silencio)
    steps(ST["s38"] + .1, ST["s38"] + 1.4, .75, .045); wake(ST["s38"] + 1.3, ST["s38"] + 2.8, .06); splash(ST["s38"] + 1.6, .06, .5); splash(ST["s38"] + 2.2, .08, .9)
    shimmer(ST["s38"] + 1.8, 1.4, .05)
    # ---------- esa noche, uno se miró las manos (silencio de cuarto: vela, grillos, corazón)
    crackle(ST["s39"], ST["s42"], .012, 6); heart(ST["s39"], ST["s41"] + 1.5, .85, .6, .04, .1); rustle(ST["s39"] + 1.5, .5, .03)
    # ---------- seguían brillando
    ts_ = wk(13, 7) - .05; shimmer(ts_, 1.6, .1); ting(ts_ + .02, 2093, .07); ting(ts_ + .18, 3136, .05); riser(ts_ - .4, .4, .05, 900)
    # ---------- se las lavó mil veces, pero el oro no salía… (agua, frotar, monedas)
    for k in range(7): splash(ST["s41"] + .45 + k * .55, .05, .35)
    scrub(ST["s41"] + .3, ST["s42"] - .3, .05); coins(ST["s41"] + 2.0, 3, .035); shimmer(wk(13, 16) - .05, 1.4, .06)
    heart(ST["s41"] + 1.0, ST["s43"] + .4, .6, .45, .08, .14); riser(wk(13, 18) - .3, .6, .06, 900)
    # ---------- …y a lo lejos, empezaron a sonar tambores (primero uno, lejano; luego muchos)
    wind_ = bp(noise(), 250, 1500, 1) * window(ST["s42"], ST["s44"], .5) * .05; out += wind_
    owl(ST["s42"] + .3, .04); drums(ST["s42"] + .6, ST["s43"], .8, .03, .07, 85)
    drums(wk(13, 23) - .1, ST["s45"] + 2.5, .42, .09, .16, 98); drums(wk(13, 25) + .2, ST["s45"] + 1.2, .84, .06, .12, 70, (1.0, 0, 0, 0, .6, 0, 0, 0))
    murmur(ST["s43"], ST["s44"] + 1.0, .045, 1700); crackle(ST["s43"], ST["s44"], .03, 10); riser(ST["s43"] + .2, 1.4, .07, 900)
    # ---------- y tú… ¿qué le ofrecerías a la laguna? (los tambores bajan; brillo, caracola)
    shimmer(wk(14, 3), 1.8, .06); conch(wk(14, 4) - .1, 2.6, .06, 174); tiple(ST["s44"] + .3, ST["s45"] + 1.5, .45, .09, wet=.7, cut=2600)
    # ---------- cierre: pregunta + tarjeta final (balsa que se aleja), el tambor final y la pantalla se funde a negro
    ting(ST["s45"] + .5, 1568, .05); shimmer(ST["s45"] + 1.0, 1.6, .05); conch(ST["s45"] + 2.4, 3.0, .07, 146)
    drum(ST["s45"] + 4.6, .16, 80, .8); rumble(ST["s45"] + 4.4, 2.2, .04, 38, 48)

    # ---------- ducking: la cama baja cuando habla la voz
    ve = lp(np.abs(voice), 7, 1); ve = ve / (np.percentile(ve, 98) + 1e-9)
    duck = 1 - 0.5 * np.clip(ve * 1.6, 0, 1)
    out = out * duck
    # huecos de silencio dramático: tras «Era un hombre.» (s02), antes de «dorado» (s22), «aún duerme…» (s31), «uno se miró las manos» (s39) y «Y tú…» (s44)
    out *= 1 - .4 * window(wk(0, 8) + .1, wk(0, 8) + .9, .15) - .4 * window(wk(7, 7) + .15, wk(7, 9) - .05, .15) - .4 * window(wk(13, 5) + .1, wk(13, 7) - .1, .2) - .45 * window(wk(14, 0) + .2, wk(14, 2) - .05, .2)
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
