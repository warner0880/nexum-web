"""Mezcla de audio sintetizada con numpy/scipy para «La Candileja» (ep. 7): voz + cama (pad menor cálido, viento, grillos, brasas) y los sonidos propios
del episodio: FUEGO sintético (crepitar `crackle`, ráfaga `flame_whoosh`, estallido `flare`, apagón `hiss`), la puerta (`door_slam`, `creak`), la llave
(`key_turn` + `lock_click`), vidrio roto, gallo y gallinas del amanecer, búho, tiple en la minihistoria. Los tiempos de las escenas vienen de build.py
(ST, DUR) y las palabras de words.json (`wk(l,k)` = instante de la palabra k de la línea l).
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
    # ---------- sonidos propios de La Candileja
    def crackle(a, b, g=.05, dens=22):             # crepitar de la llama: chasquidos secos de brasas, algunos más fuertes
        tt = a
        while tt < b:
            n = int(rng.uniform(.008, .03) * SR); big = rng.random() < .12
            x = bp(rng.standard_normal(n), 900 if not big else 400, 7500) * np.exp(-np.arange(n) / SR * rng.uniform(90, 220))
            place(x, tt, g * (rng.uniform(.25, .8) if not big else rng.uniform(1.0, 1.6))); tt += rng.exponential(1 / dens)
    def flame_whoosh(at, dur=1.0, g=.12):          # ráfaga de llama: ruido filtrado que sube y se apaga + cuerpo grave
        n = int(dur * SR); tt = np.arange(n) / SR; env = np.sin(np.pi * np.minimum(1, tt / dur)) ** 1.4
        x = bp(rng.standard_normal(n), 250, 2600) * env + lp(rng.standard_normal(n), 140, 2) * env * 1.4
        place(x, at, g)
    def flare(at, g=.2):                           # la bola se enciende de golpe: chasquido + ráfaga corta + eco
        n = int(.5 * SR); tt = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 300, 5000) * np.exp(-tt * 7) + lp(rng.standard_normal(n), 220, 2) * np.exp(-tt * 5) * 1.3
        x[:int(.015 * SR)] *= 2.2
        place(verb(x, .7, .3), at, g)
    def hiss(at, dur=.7, g=.1):                    # la llama se apaga: siseo que cae
        n = int(dur * SR); tt = np.arange(n) / SR
        place(hp(rng.standard_normal(n), 2500) * np.exp(-tt * 5) * np.minimum(1, tt / .02) + bp(rng.standard_normal(n), 400, 1500) * np.exp(-tt * 9) * .5, at, g)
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
    def glass(at, g=.2):                           # jarra que se rompe: estallido agudo + esquirlas
        place(burst(.5, 2500, 11000, 11) * 1.8, at, g)
        for k in range(7): ting(at + .03 + k * rng.uniform(.04, .09), float(rng.uniform(3400, 7200)), g * .12)
    def moo(at, g=.07):                            # vaca lejana: glide grave con armónicos
        n = int(1.5 * SR); tt = np.arange(n) / SR; f = 118 - 26 * (tt / 1.5) ** 1.3 + 3 * np.sin(2 * np.pi * 5 * tt); ph = 2 * np.pi * np.cumsum(f) / SR
        x = lp(sum(np.sin(h * ph) / h for h in (1, 2, 3, 4)), 900, 2) * np.hanning(n) ** .7
        place(verb(x, 1.2, .35), at, g)
    def cluck(at, g=.07):                          # gallina: 2-3 «bk» agudos
        for k in range(int(rng.integers(2, 4))):
            n = int(.07 * SR); tt = np.arange(n) / SR; f = rng.uniform(300, 440)
            place((np.sin(2 * np.pi * (f - 160 * tt / .07) * tt) + bp(rng.standard_normal(n), 800, 2600) * .4) * np.hanning(n) ** .7, at + k * rng.uniform(.1, .17), g)
    def rooster(at, g=.1):                         # gallo: «ki-ki-ri-kiii» con glissandos y caída final
        segs = ((.18, 620, 940), (.14, 700, 1000), (.55, 820, 1120), (.38, 1000, 520))
        tt0 = at
        for dur, f0, f1 in segs:
            n = int(dur * SR); tt = np.arange(n) / SR; f = (f0 + (f1 - f0) * (tt / dur)) * (1 + .018 * np.sin(2 * np.pi * 7 * tt)); ph = 2 * np.pi * np.cumsum(f) / SR
            x = lp(sum(np.sin(h * ph) / h ** .8 for h in (1, 2, 3, 4, 5)) + bp(rng.standard_normal(n), 1200, 3200) * .2, 3600, 2) * np.hanning(n) ** .5
            place(verb(x, .8, .25), tt0, g); tt0 += dur + .04
    def owl(at, g=.07):                            # búho: «uu… uu-uu»
        for off, dur in ((0, .35), (.7, .25), (1.05, .4)):
            n = int(dur * SR); tt = np.arange(n) / SR
            place(verb(np.sin(2 * np.pi * (380 - 40 * tt / dur) * tt) * np.hanning(n) ** .8, 1.1, .4), at + off, g)
    def snore(a, b, g=.05):                        # respiración lenta del que duerme
        n = int((b - a) * SR); tt = np.arange(n) / SR
        place(bp(rng.standard_normal(n), 200, 900) * (.5 + .5 * np.sin(2 * np.pi * .55 * tt)) ** 2, a, g)

    # ---------- voz
    voice = np.zeros(N)
    el = json.load(open("tools/el.json")); x, sr = sf.read(el["master"], dtype="float32"); x = x if x.ndim == 1 else x[:, 0]
    assert sr == SR, (sr, SR)
    a = int(el["offset"] * SR); b = min(N, a + len(x)); voice[a:b] += x[:b - a]
    voice = np.clip(voice * 0.95, -1, 1)
    sf.write("assets/audio/voice.wav", voice, SR, subtype="PCM_16")

    # ---------- cama: pad menor cálido, viento, grillos y brasas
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
    out += pad * (0.05 + 0.045 * mask(["s04", "s05", "s06", "s13", "s14", "s20", "s21", "s26", "s27", "s30", "s31", "s32", "s38", "s39", "s41"], .8))
    wmod = (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)))
    wind = bp(noise(), 120, 900, 2) * wmod
    out += wind * (0.05 + 0.07 * mask(["s01", "s03", "s15", "s16", "s17", "s18", "s22", "s23", "s24", "s25", "s26", "s28", "s33", "s35", "s36", "s41"], 1.5))
    out += hp(bp(noise(), 1200, 5000, 2), 1500) * wmod * 0.012 * mask(["s03", "s15", "s16", "s17", "s23", "s25"], 1.5)           # pasto que se roza
    cr_ids = ["s01", "s03", "s09", "s10", "s11", "s12", "s15", "s16", "s17", "s20", "s22", "s23", "s24", "s31", "s33", "s42"]
    gate = (np.sin(2 * np.pi * 38 * t) > 0.2) * (np.sin(2 * np.pi * 2.2 * t) > -0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.31 * t))
    cr = np.sin(2 * np.pi * 4300 * t) * lp(gate.astype(float), 120, 1) * 0.5 + np.sin(2 * np.pi * 5100 * t) * lp(np.roll(gate, 9000).astype(float), 120, 1) * 0.3
    out += cr * 0.03 * mask(cr_ids, 1.6)
    # zumbido grave de la llama, solo donde está la bola (más fuerte en el primer plano s21 y el crecer s26)
    hum = lp(noise(), 170, 2) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * t))
    out += hum * (0.05 * mask(["s01", "s14", "s15", "s16", "s17", "s20", "s22", "s24", "s25", "s27", "s33", "s35", "s36", "s37", "s38", "s41"], .6) + 0.1 * mask(["s21", "s26"], .4))

    # ---------- gancho: la bola de fuego y la puerta que se cierra
    crackle(ST["s01"] + .3, ST["s02"] + .6, .05); flame_whoosh(wk(0, 3) - .1, 1.0, .1); riser(wk(0, 8) - .3, .8, .08, 900); heart(wk(0, 9), ST["s02"] + .3, .8, .6, .05, .09)
    tcl = wk(0, 16) - .05; creak(tcl - .45, .4, .06); door_slam(tcl, .4); lock_click(tcl + .45, .1)
    # ---------- en los campos de Colombia cuentan de la Candileja
    bell(ST["s03"] + .1, .35, 196)
    for k in range(4): chirp(ST["s03"] + .3 + k * .8, .02)
    flare(wk(1, 8) - .1, .06)
    # ---------- la abuela que crió a sus nietos con amor (tiple tierno) · todo lo perdonaba (jarra rota)
    tiple(ST["s04"] + .1, ST["s07"] - .1, .34, .13, wet=.55, cut=3200)
    for k in range(3): ting(ST["s05"] + .5 + k * .6, 2093, .03)
    glass(wk(3, 6) + .34, .2)
    # ---------- nunca les dijo que no · nunca les enseñó a trabajar · perezosos, mentirosos, ladrones
    thud(wk(4, 4) - .1, .2, 80, .3); whoosh(wk(4, 2) - .1, .3, .08)
    thud(wk(4, 9) + .15, .2, 110, .25); thud(wk(4, 9) + .75, .2, 110, .25)
    snore(ST["s10"] + .1, ST["s11"], .05); whoosh(wk(5, 4) - .1, .25, .1)
    steps(ST["s12"] + .1, ST["s13"] - .1, .38, .07)
    for k, off in enumerate((.55, .95, 1.35)): ting(ST["s12"] + off, 3200 + 300 * k, .05)
    # ---------- murió: la vela se apaga · tuvo que pagar: llamas alrededor de la abuela
    tmu = wk(6, 4) - .05; hiss(tmu, .8, .1); boom(tmu + .05, .3, 1.5); heart(tmu + .3, ST["s14"], 1.1, 1.0, .05, .06)
    tpa = wk(6, 7) - .1; flame_whoosh(tpa, 1.2, .12); whisper(tpa, 1.8, .06); crackle(tpa, ST["s15"] + .3, .05); riser(tpa - .5, .6, .08, 900)
    # ---------- vaga por los campos, convertida en bola de fuego · flota a ras del suelo
    crackle(ST["s15"], ST["s19"], .045, 18); leaves(ST["s15"], ST["s16"], .03, 8)
    tbo = wk(7, 9) - .1; flare(tbo, .22); flame_whoosh(tbo - .1, 1.0, .13)
    flame_whoosh(ST["s17"] + .3, 1.6, .07)
    # ---------- se apaga, se enciende · sin hacer ruido (casi silencio)
    tap = wk(8, 6) - .05; ten = wk(8, 8) - .05
    hiss(tap, .8, .11); flare(ten, .24); boom(ten, .3, 1.2); steps(ST["s18"], ST["s19"], .9, .03)
    crackle(ST["s19"], ST["s20"], .012, 10)
    # ---------- dentro de la llama, el rostro de una anciana
    riser(ST["s20"] + .2, 1.5, .08, 800); rumble(ST["s20"] + .5, 1.8, .08, 38, 60)
    tay = wk(9, 11) - .12; riser(tay - .9, 1.0, .12, 800); heart(ST["s21"] + .2, ST["s22"], .85, .6, .07, .14); boom(tay, .3, 1.4); whisper(tay - .05, 1.5, .07)
    crackle(ST["s20"], ST["s22"], .05)
    # ---------- ronda las casas donde se consiente de más (perros lejanos y la bola que rodea la finca)
    for off, f_ in ((.3, 430), (1.1, 470), (2.0, 400)): dog(ST["s22"] + off, .08, f_)
    flame_whoosh(ST["s22"] + .3, .9, .06); flame_whoosh(ST["s22"] + 1.4, .9, .06); crackle(ST["s22"], ST["s23"], .045)
    # ---------- si la sigues te aleja del camino hasta perderte en el monte
    creak(ST["s23"] + .2, .8, .05); murmur(ST["s23"], ST["s24"], .025, 1500)
    steps(ST["s24"] + .1, ST["s25"] - .1, .6, .08); whisper(ST["s24"] + .6, 1.4, .05); crackle(ST["s24"], ST["s25"], .04)
    owl(ST["s25"] + .3, .07); leaves(ST["s25"], ST["s26"] + .2, .04, 10); riser(ST["s25"] + .9, 1.0, .08, 1000)
    # ---------- si le gritas, crece · si la ignoras, te acompaña hasta la puerta
    tcr = wk(12, 3) - .05; riser(tcr - .5, .6, .12, 600); flame_whoosh(tcr, 1.2, .16); rumble(tcr, 1.3, .12, 40, 80); crackle(ST["s26"], ST["s27"] + DUR["s27"], .06)
    steps(ST["s27"] + .3, ST["s28"] - .1, .7, .07)
    # ---------- al verla, entrar y cerrar con llave
    steps(ST["s28"], ST["s29"] - .05, .27, .1); heart(ST["s28"], ST["s30"], .45, .35, .08, .12); thud(ST["s28"] + .3, .1, 90, .2)
    door_slam(ST["s29"] + .1, .35); tk = wk(13, 10) - .25; key_turn(tk - .05, .4, .1); lock_click(tk + .38, .12)
    tt2 = wk(13, 12) - .1; key_turn(tt2, .35, .09); lock_click(tt2 + .32, .12)
    # ---------- MINIHISTORIA: tiple ámbar, farol, finca de Santander
    bell(ST["s31"] + .1, .6, 196); ting(ST["s31"] + .5, 1568, .08); ting(ST["s31"] + .75, 2093, .06)
    moo(ST["s31"] + .6, .05)
    for k in range(5): chirp(ST["s31"] + .3 + k * .5, .02)
    tiple(ST["s32"] + .1, ST["s33"] + .3, .3, .2, wet=.4, cut=3200);
    for k in range(3): ting(wk(14, 13) + k * .4, 2093, .03)
    # ---------- una noche vio una luz rondando la casa y se burló
    murmur(ST["s33"], ST["s34"], .02, 1500); flame_whoosh(wk(15, 5) - .1, 1.0, .06); crackle(ST["s33"], ST["s34"], .03)
    tiple(ST["s34"] - .05, ST["s35"] + .2, .26, .12, wet=.8, cut=1800); crackle(ST["s35"], ST["s36"], .03)
    whoosh(ST["s35"] + .5, .9, .05)
    # ---------- dejó la puerta abierta y la luz entró
    tdo = wk(16, 3) - .25; creak(tdo, .9, .08); whoosh(tdo + .3, 1.0, .07)
    ten2 = wk(16, 6) - .05; flame_whoosh(ten2 - .1, 1.0, .11); flare(ten2, .14); heart(ST["s37"] - .3, ST["s39"], .6, .4, .07, .16)
    crackle(ST["s36"], ST["s39"], .05)
    # ---------- no lo buscó a él, se quedó junto a la cama de la abuela hasta el amanecer
    whisper(ST["s37"] + .3, 1.2, .05); tiple(ST["s38"] + .1, ST["s39"] - .1, .6, .09, wet=.8, cut=2400)
    tw = wk(17, 16) - .2
    for k in range(5): chirp(tw + .3 + k * .35 + rng.uniform(0, .1), .03)
    hiss(tw + .35, 1.0, .05)
    # ---------- al amanecer: gallo, gallinas, pájaros
    rooster(ST["s39"] + .2, .1)
    for k in range(5): cluck(ST["s39"] + .5 + k * .45 + rng.uniform(0, .15), .06)
    for k in range(12): chirp(ST["s39"] + .3 + k * .24 + rng.uniform(0, .1), .05)
    bell(ST["s39"] + .15, .3, 220)
    # ---------- «no.»: casi silencio y un golpe seco
    tno = wk(18, 10) - .08; thud(tno, .5, 66, .6); ting(tno + .04, 1568, .08)
    # ---------- ¿ya cerraste la puerta? la luz crece al fondo
    heart(ST["s41"], ST["s42"], .8, .55, .07, .16); creak(ST["s41"] + .3, 1.0, .05); riser(ST["s41"] + 1.0, 1.6, .08, 900)
    flame_whoosh(ST["s41"] + 1.2, 1.8, .08); crackle(ST["s41"], ST["s42"], .05)
    # ---------- cierre: la puerta de la finca se cierra
    bell(ST["s42"] + .2, .45, 110); tiple(ST["s42"] + .5, ST["s42"] + 1.6, .4, .12, wet=.7, cut=2600)
    door_slam(ST["s42"] + 1.9, .4); lock_click(ST["s42"] + 2.3, .1)
    # ---------- ducking: la cama baja cuando habla la voz
    ve = lp(np.abs(voice), 7, 1); ve = ve / (np.percentile(ve, 98) + 1e-9)
    duck = 1 - 0.5 * np.clip(ve * 1.6, 0, 1)
    out = out * duck
    # huecos de silencio dramático: apagón de la bola (s18), «sin hacer ruido» (s19) y justo antes del «no.» (s40)
    out *= 1 - .55 * window(tap, ten, .15) - .45 * window(ST["s19"] + .3, ST["s20"] - .1, .2) - .6 * window(wk(18, 9) + .2, tno + .3, .2)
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
