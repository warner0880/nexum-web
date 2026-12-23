# =========================================================== ESCENAS 19–38 · la persecución, el cementerio, el velo y quién fue
# ---------------------------------------------------------------- 19 · si corrían, no se acercaban (la calle pasa volando; la distancia, la misma)
def s19():
    p = "s19"; d = DUR[p]
    s = defs(p, "g_noche") + sky(p, "g_noche") + stars(p, 19, 80, 900) + moon(p, 220, 440, 60) + CERRO(p, 840, "g_noche", 5, 0, 1.0, 24) + f'<g class="{p}-hs">' + "".join(CASAG(f"{p}h{k}", p, x, 1470, 470, "g_noche", k, ((k % 3,) if k % 2 else ())) for k, x in enumerate((-200, 320, 840, 1360, 1880))) + '</g>' + TIERRAG(p, 1468, "g_noche", 540, 6, ()) + scrim(p, 780, 1090, .42)
    s += "".join(f'<path class="{p}-sp" d="M{x} {y} l{w} 0" stroke="#cbb8ff" stroke-width="5" stroke-linecap="round" opacity=".45"/>' for x, y, w in ((900, 1230, 190), (700, 1400, 260), (1000, 1560, 220), (300, 1660, 240), (860, 1810, 280)))
    s += f'<g>{PERF(p, [(800, 1500), (690, 1590), (560, 1490), (440, 1580), (330, 1500)], 56, fs=.85, n=6)}</g>' + "".join(MV(f"{p}{q}", TUN(f"{p}{q}", p, k=k, face="side", state="scared")) for k, q in enumerate("tuv")) + MV(f"{p}a", DAMA(f"{p}a", p, face="side"))
    js = CAM(p, 1.02, 1.07, 0, 0, 0, 0) + FT(f".{p}-hs", {"x": 0}, {"x": -1040, "duration": d, "ease": "none"}, 0) + PAR(p, "ce", 20, -40, d) + FT(f".{p}-sp", {"x": 700}, {"x": -1300, "duration": .5, "ease": "none", "stagger": .11, "repeat": max(1, int(d / .5) - 1)}, 0) + PERFJS(p, d, n=6, amp=18, per=.9)
    js += "".join(MOVE(f"{p}{q}", x, x + 14, 0, d, y, y, 1.3, 1.3) + LEGS(f"{p}{q}", d, .3 + k * .02, 44, bob=16) + FT(f"#{p}{q}", {"rotation": 8, "svgOrigin": "0 0"}, {"rotation": 14, "duration": d, "ease": "sine.inOut"}, 0) for k, (q, x, y) in enumerate((("t", 390, 1770), ("u", 240, 1740), ("v", 100, 1780)))) + MOVE(f"{p}a", 830, 830, 0, d, 1770, 1770, 1.3, 1.3) + DAMJS(f"{p}a", d, 8, 1.2, 3, 4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 20 · si paraban, ella esperaba (ellos sin aire; ella, quieta, gira la sombrilla)
def s20():
    p = "s20"; d = DUR[p]
    s = CALLEJON(p, "g_noche", 1120, 1.7, 1000, 2.5, 12, lit=((1, 1),), lamps=((2, 1), (1, -1)), moon_xy=(540, 520, 66)) + scrim(p, 780, 1080, .34) + glowc(p, 540, 1330, 330, VIO2, .4, 8, "bg") + MV(f"{p}a", DAMA(f"{p}a", p)) + DARK(.12, "#05061a")
    s += "".join(MV(f"{p}{q}", TUN(f"{p}{q}", p, k=k, face="back")) for k, q in enumerate("tuv"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + CJJS(p, d) + PLACE(f"{p}a", 540, 1540, .86) + DAMJS(f"{p}a", d, 5, 1.5, 0) + FT(f"#{p}a-um", {"rotation": -7, "svgOrigin": "0 0"}, {"rotation": 7, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + PULSE(f".{p}-bg", d, .5, .7)
    js += "".join(PLACE(f"{p}{q}", x, y, z) + JADEO(f"{p}{q}", d, .4 + k * .04, 10) for k, (q, x, y, z) in enumerate((("t", 170, 1980, 1.95), ("u", 900, 1990, 1.95), ("v", 620, 2110, 2.0))))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · hasta que no quedaban ni luces (se apagan una por una)
def s21():
    p = "s21"; d = DUR[p]
    s = CALLEJON(p, "g_noche", 1120, 1.7, 1000, 2.5, 21, lit=((0, -1), (1, 1), (2, -1), (1, -1)), lamps=((1, 1),)) + scrim(p, 780, 1080, .34) + MV(f"{p}a", DAMA(f"{p}a", p)) + "".join(MV(f"{p}{q}", TUN(f"{p}{q}", p, k=k, face="back")) for k, q in enumerate("tv")) + TINTE(p, "#03040f", 0)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + FOG(p, 120) + PAR(p, "ce", -5, 5, d) + MOVE(f"{p}a", 540, 545, 0, d, 1420, 1390, .62, .54) + DAMJS(f"{p}a", d) + MOVE(f"{p}t", 400, 430, 0, d, 1730, 1680, 1.35, 1.2) + LEGS(f"{p}t", d, .6, 16) + MOVE(f"{p}v", 680, 660, 0, d, 1760, 1700, 1.38, 1.22) + LEGS(f"{p}v", d, .64, 16)
    for k, sel in enumerate((f".{p}-vl0L", f".{p}-vl1R", f".{p}-vl2L", f".{p}-fz", f".{p}-vl1L")): js += TO(sel, {"opacity": 0, "duration": .08, "ease": "none"}, round(.18 + k * .28, 3)) + TO(f".{p}-tn", {"opacity": round(.1 * (k + 1), 2), "duration": .1}, round(.18 + k * .28, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · …ni vecinos (queda uno solo; los otros ya no están)
def s22():
    p = "s22"; d = DUR[p]
    s = CALLEJON(p, "g_noche", 1120, 1.7, 1000, 3.4, 22, lit=(), lamps=(), dark=.34) + glowc(p, 540, 1560, 420, "#8a90e0", .34, 8, "bg") + MV(f"{p}t", TUN(f"{p}t", p, k=0, face="front", state="scared")) + NIEBLAS(p, 6, 4, 1240, 1800, .36, "#a9a6e0", (240, 420)) + scrim(p, 780, 1080, .3)
    js = CAM(p, 1.14, 1.0, 0, 0, 0, 0) + PLACE(f"{p}t", 540, 1660, 1.15) + PBREATH(f"{p}t", d, 7, .5) + FT(f"#{p}t-head", {"rotation": -9, "svgOrigin": "0 40"}, {"rotation": 9, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, .1) + FT(f"#{p}t-eyes", {"x": -6}, {"x": 6, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, .1) + NIEBLASJS(p, d) + PULSE(f".{p}-bg", d, .6, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 23 · se detenía frente a una casa abandonada
def s23():
    p = "s23"; d = DUR[p]
    s = CALLE_G(p, "g_noche", 23, 1470, [dict(x=110, w=860, v=2, old=True, n=5)], (870, 440, 70), hill=None, charcos=((830, 1800, 190),)) + scrim(p, 780, 1090, .42) + f'<g id="{p}-ow">' + "".join(f'<ellipse cx="{x}" cy="1395" rx="7" ry="9" fill="#ffe08a"/>' for x in (302, 328)) + '</g>'
    s += PERF(p, [(380, 1500), (250, 1590), (130, 1500), (-60, 1600)], 56, fs=.85, n=5) + MV(f"{p}a", DAMA(f"{p}a", p)) + "".join(f'<g class="{p}-lf" opacity=".8"><path d="M{x} {y} q14 -12 26 0 q-12 12 -26 0Z" fill="#6a5a7c"/></g>' for x, y in ((120, 1240), (300, 1120), (760, 1210), (930, 1330)))
    js = CAMAT(p, 540, 1200, 1.0, 1.14, 540, 1230, 540, 1200) + CGJS(p, d, hill=False) + PERFJS(p, d, n=5) + MOVE(f"{p}a", 420, 500, 0, 1.0, 1770, 1745, 1.3, 1.26, "power2.out") + DAMJS(f"{p}a", d) + FT(f"#{p}a-dr", {"scaleX": 1, "svgOrigin": "0 0"}, {"scaleX": .4, "duration": 1.3, "ease": "sine.inOut"}, 1.0) + FT(f".{p}-lf", {"x": 0, "y": 0, "rotation": 0}, {"x": 330, "y": 170, "rotation": 200, "duration": d, "ease": "none", "stagger": .1}, 0) + BLINKG(f"#{p}-ow", (.7, 1.7), "315 1395")
    return wrap(p, s, js)

# ---------------------------------------------------------------- 24 · o, según otros… (otro camino: el perfume sube la loma)
def s24():
    p = "s24"; d = DUR[p]; pa = [(520, 1960), (640, 1760), (420, 1600), (650, 1450), (500, 1330), (590, 1230), (540, 1160)]
    s = defs(p, "g_noche") + sky(p, "g_noche") + stars(p, 24, 100, 1000) + moon(p, 230, 470, 78) + f'<path d="M-60 1330 C160 1230 330 1120 540 1112 C760 1120 930 1220 1140 1310 L1140 1940 L-60 1940Z" fill="#1c1f4a"/><path d="M-60 1330 C160 1230 330 1120 540 1112 C760 1120 930 1220 1140 1310" stroke="#7a78c8" stroke-width="5" fill="none" opacity=".6"/>'
    s += f'<path d="M440 1960 C600 1800 330 1680 400 1590 C470 1500 620 1500 600 1430 C580 1370 470 1370 480 1310 C490 1260 560 1250 540 1140 L556 1140 C590 1250 540 1270 536 1310 C540 1360 690 1370 700 1440 C710 1540 540 1540 510 1610 C470 1700 760 1800 660 1960Z" fill="#3a3c78" opacity=".75"/>' + "".join(tumba(x, y, z, k, "g_noche") for x, y, z, k in ((180, 1400, .7, 0), (330, 1260, .5, 1), (760, 1300, .55, 3), (900, 1420, .75, 0), (110, 1620, 1.0, 3), (930, 1680, 1.1, 1), (800, 1560, .8, 4)))
    s += f'<g>{REJAC(p, 540, 1126, .42, "g_noche", .3, 260)}</g>' + PERF(p, pa, 62, fs=.8, n=9, hid=True) + scrim(p, 780, 1060, .4) + MV(f"{p}t", TUN(f"{p}t", p, k=0, face="back"))
    js = CAMAT(p, 540, 1100, 1.0, 1.16, 540, 1130, 540, 1080) + PERFJS(p, d, t0=0, dur=.95) + MOVE(f"{p}t", 500, 560, 0, d, 1870, 1780, 1.3, 1.12) + LEGS(f"{p}t", d, .6, 18) + FLK(f".{p}-fz", d, .4, .7, .15, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · …en la puerta del cementerio (las rejas se abren solas)
def s25():
    p = "s25"; d = DUR[p]
    s = defs(p, "g_noche") + sky(p, "g_noche") + stars(p, 25, 90, 900) + CERRO(p, 1360, "g_noche", 6, 0, .9, 0) + CAMPOS(p, 1480, "g_noche", 6, 7) + NIEBLAS(p, 4, 7, 1340, 1500, .3, "#a9a6e0", (200, 340)) + REJAC(p, 540, 1510, 1.22) + TIERRAG(p, 1508, "g_noche", 540, 25, ((220, 1780, 170),)) + scrim(p, 780, 1080, .36)
    s += PERF(p, [(560, 1560), (640, 1680), (500, 1790), (560, 1960)], 56, fs=.85, n=5) + MV(f"{p}a", DAMA(f"{p}a", p))
    js = CAMAT(p, 540, 1200, 1.0, 1.12, 540, 1240, 540, 1200) + NIEBLASJS(p, d) + PERFJS(p, d, n=5) + "".join(FT(f"#{p}-g{q}", {"scaleX": 1, "svgOrigin": "0 0"}, {"scaleX": .2, "duration": 1.35, "ease": "power1.inOut"}, .12) for q in "LR") + MOVE(f"{p}a", 540, 540, 0, d, 1750, 1640, 1.28, 1.06) + DAMJS(f"{p}a", d) + FLK(f".{p}-fz", d, .4, .7, .15, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 26 · y entonces el perfume cambiaba (la cinta y las flores se mueren a la vista)
def s26():
    p = "s26"; d = DUR[p]; tc = T(p, 8, 4, -.1); pts = [(-80, 700), (200, 800), (420, 720), (640, 830), (880, 740), (1160, 850)]
    s = defs(p, "g_noche") + sky(p, "g_noche") + glowc(p, 540, 1200, 900, VIO, .4, 3, "bg") + f'<g class="{p}-vi">' + PERF(p, pts, 130, fs=1.4, n=8) + vara_nardo(330, 1690, 2.9, -8) + ramito(740, 1640, 2.5, 8) + '</g>'
    s += f'<g class="{p}-mu" opacity="0"><rect width="1080" height="1920" fill="#0b1211" opacity=".72"/>' + glowc(p, 540, 1200, 900, MUE, .5, 4, "bg2") + PERF(p, pts, 130, fs=1.4, n=8, dead=True, cls="pd") + vara_nardo(330, 1690, 2.9, -8, wilt=True) + ramito(740, 1640, 2.5, 8, wilt=True) + "".join(f'<g class="{p}-pt"><path d="M{x} {y} q18 -20 34 0 q-16 18 -34 0Z" fill="{c}"/></g>' for x, y, c in ((300, 1330, "#a39a80"), (400, 1410, "#7c745c"), (690, 1440, "#5c5260"), (810, 1400, "#463e4c"), (350, 1240, "#a39a80"))) + '</g>' + scrim(p, 780, 1090, .5)
    html, css = TITLE2(p, "YA NO SON", "FLORES", 290, 132, "#eef2de", "#c2dcae")
    js = CAM(p, 1.0, 1.09, 0, 0, 0, 0) + PERFJS(p, d, n=8, amp=20) + PERFJS(p, d, cls="pd", n=8, amp=20) + FT(f".{p}-mu", {"opacity": 0}, {"opacity": 1, "duration": .55, "ease": "sine.inOut"}, round(tc - .55, 3)) + TO(f".{p}-vi", {"opacity": 0, "duration": .5, "ease": "sine.inOut"}, round(tc - .4, 3)) + FT(f".{p}-pt", {"y": 0, "rotation": 0}, {"y": 420, "rotation": 160, "duration": 1.3, "ease": "power1.in", "stagger": .06}, round(tc - .1, 3)) + TIN(f"#{p}-t", round(tc - .4, 3), d - .47)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · ella se volvía (en la reja, con la luz enferma)
def s27():
    p = "s27"; d = DUR[p]
    s = defs(p, "g_muer") + sky(p, "g_muer") + stars(p, 25, 60, 900) + CAMPOS(p, 1480, "g_muer", 6, 7) + REJAC(p, 540, 1510, 1.22, "g_muer", .2) + TIERRAG(p, 1508, "g_muer", 540, 25, ((220, 1780, 170),)) + NIEBLAS(p, 5, 7, 1380, 1760, .34, "#a8b89c", (240, 400)) + scrim(p, 780, 1080, .36)
    s += MV(f"{p}w", GI(f"{p}a", DAMA(f"{p}a", p, rim="#b8cfae")) + GI(f"{p}b", DAMA(f"{p}b", p, face="front", rim="#b8cfae"), True))
    js = CAMAT(p, 540, 1200, 1.0, 1.1, 540, 1160, 540, 1160) + NIEBLASJS(p, d) + PLACE(f"{p}w", 540, 1740, 1.75) + DAMJS(f"{p}a", d, 5, 1.8, 2) + DAMJS(f"{p}b", d, 5, 1.8, 2) + GIRO(f"{p}a", f"{p}b", T(p, 9, 2, -.05), .8) + FLK(f".{p}-fz", d, .25, .6, .1, 5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 28 · despacio (el velo tan cerca que algo se adivina)
def s28():
    p = "s28"; d = DUR[p]
    s = defs(p, "g_muer") + sky(p, "g_muer") + glowc(p, 540, 700, 900, MUE2, .34, 3, "bg") + DAMAB(f"{p}a", p, 540, 640, 1.7, veil=.9, skull=1, gem="#b8cfae") + scrim(p, 800, 1070, .3, "#060a08")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + DABJS(f"{p}a", d, 1.7, .8) + FT(f"#{p}a-vf", {"skewX": -1.4, "svgOrigin": "0 -232"}, {"skewX": 1.4, "duration": d, "ease": "sine.inOut"}, 0) + PULSE(f".{p}-bg", d, .5, .7)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 29 · y se levantaba el velo (dos manos enguantadas, sin prisa)
def s29():
    p = "s29"; d = DUR[p]; t0 = T(p, 9, 6, -.25); du = round(d - t0 - .1, 3)
    s = defs(p, "g_muer") + sky(p, "g_muer") + glowc(p, 540, 640, 900, MUE2, .3, 3, "bg") + DAMAB(f"{p}a", p, 540, 620, 1.6, veil=.96, gem="#b8cfae") + f'<g class="{p}-gu">' + guante(f"{p}l", 236, 1052, 1.25, -1, 6) + guante(f"{p}r", 844, 1052, 1.25, 1, -6) + '</g>' + scrim(p, 800, 1070, .3, "#060a08")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + DABJS(f"{p}a", d, 1.7, .5) + LIFTV(f"{p}a", t0, du, 1.0, .62, "sine.inOut") + FT(f".{p}-gu", {"y": 300}, {"y": 0, "duration": round(t0 - .05, 3), "ease": "power2.out"}, .02) + TO(f".{p}-gu", {"y": -300, "duration": du, "ease": "sine.inOut"}, t0) + PULSE(f".{p}-bg", d, .5, .8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 30 · no había rostro (un hueco)
def s30():
    p = "s30"; d = DUR[p]
    s = defs(p, "g_muer") + sky(p, "g_muer") + glowc(p, 540, 640, 900, MUE2, .3, 3, "bg") + DAMAB(f"{p}a", p, 540, 620, 1.6, veil=.96, gem="#b8cfae") + f'<g class="{p}-gu">' + guante(f"{p}l", 270, 470, 1.25, -1, 6) + guante(f"{p}r", 810, 470, 1.25, 1, -6) + '</g>' + "".join(f'<g class="{p}-pt"><path d="M{x} {y} q14 -16 28 0 q-14 14 -28 0Z" fill="#8a8272"/></g>' for x, y in ((120, 1000), (240, 1300), (860, 1260), (960, 940), (180, 700), (920, 600), (760, 1420), (360, 1440))) + scrim(p, 820, 1050, .3, "#060a08")
    js = CAMAT(p, 540, 640, 1.0, 1.5, 540, 640, 540, 700, ease="power1.in") + DABJS(f"{p}a", d, 1.7, .4) + LIFTV(f"{p}a", 0, .34, .62, .2, "power2.out") + TO(f".{p}-gu", {"y": 900, "duration": .7, "ease": "power2.in"}, .3)
    js += "".join(FT(f".{p}-pt:nth-of-type({k + 1})", {"y": 0}, {"y": 0, "duration": .01}, 0) for k in range(0)) + FT(f".{p}-pt", {"scale": 1, "rotation": 0, "svgOrigin": "540 660"}, {"scale": .05, "rotation": 70, "duration": 1.1, "ease": "power2.in", "stagger": .03}, .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · había una calavera (sale de lo negro)
def s31():
    p = "s31"; d = DUR[p]; t = T(p, 10, 5, -.12)
    s = defs(p, "g_muer") + '<rect width="1080" height="1920" fill="#030405"/>' + f'<g class="{p}-md">' + sky(p, "g_muer") + DAMAB(f"{p}a", p, 540, 640, 1.7, skull=1, lift=1, gem="#b8cfae") + '</g>' + f'<g class="{p}-ne"><rect width="1080" height="1920" fill="#030405"/></g>' + f'<g class="{p}-so"><g class="{p}-sk">{CRANEO(f"{p}k", 540, 671, 1.56)}</g></g>' + scrim(p, 850, 1050, .5, "#030405")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 30) + FT(f".{p}-so", {"opacity": 0, "scale": .72, "svgOrigin": "540 671"}, {"opacity": 1, "scale": 1, "duration": .42, "ease": "power3.out"}, t) + TO(f".{p}-ne", {"opacity": 0, "duration": .5, "ease": "sine.out"}, round(t + .3, 3)) + FT(f"#{p}k-jw", {"y": 0}, {"y": 34, "duration": .5, "ease": "sine.inOut"}, round(t + .42, 3)) + FT(f"#{p}a-cr-jw", {"y": 0}, {"y": 34, "duration": .5, "ease": "sine.inOut"}, round(t + .42, 3)) + SHAKE(p, t + .02, 8, 6, .05, f".{p}-sk")
    js += FT(f"#{p}k-ey", {"opacity": 0}, {"opacity": .9, "duration": .3}, round(t + .55, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 32 · y un olor a tumba (el aliento le llega a la cara)
def s32():
    p = "s32"; d = DUR[p]
    s = defs(p, "g_muer") + sky(p, "g_muer") + CAMPOS(p, 1500, "g_muer", 9, 6, s=1.1) + DARK(.35, "#060a08") + TUN(f"{p}t", p, 560, 2010, 3.2, 0, state="scared", tint="muer") + PERF(p, [(1180, 980), (960, 1090), (760, 1230), (560, 1210), (380, 1330), (160, 1220), (-80, 1380)], 150, fs=1.3, n=8, dead=True, hid=True) + scrim(p, 770, 1040, .42, "#060a08")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + PERFJS(p, d, t0=0, dur=.75, n=8, amp=18) + PBREATH(f"{p}t", d, 8, .4) + FT(f"#{p}t-head", {"rotation": 0, "svgOrigin": "0 40", "y": 0}, {"rotation": -6, "y": -6, "duration": .7, "ease": "power2.out"}, .3) + FT(f"#{p}t-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 26, "duration": .5}, .4) + FT(f"#{p}t-eyes", {"scaleY": 1, "svgOrigin": "0 -2"}, {"scaleY": 1.16, "duration": .3}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 33 · unos morían del susto (el sombrero rueda solo y la luz se apaga)
def s33():
    p = "s33"; d = DUR[p]; tl_ = T(p, 11, 3, 0)
    s = defs(p, "g_muer") + '<rect width="1080" height="1920" fill="#0c1211"/>' + TIERRAG(p, 700, "g_muer", 540, 33, ((760, 1560, 260), (220, 1180, 170))) + f'<linearGradient id="{p}-ne" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c1211"/><stop offset=".25" stop-color="#0c1211"/><stop offset="1" stop-color="#0c1211" stop-opacity="0"/></linearGradient><rect x="-60" y="560" width="1200" height="620" fill="url(#{p}-ne)"/>' + glowc(p, 300, 1520, 620, "#ffb35a", .6, 5, "lz") + scrim(p, 780, 1080, .3, "#060a08")
    s += f'<g transform="translate(300,1500) rotate(-76) scale(1.5)"><g id="{p}-li"><path d="M-14 26 Q0 -6 14 26" stroke="#2a1c18" stroke-width="5" fill="none"/><path d="M-24 34 L0 14 L24 34Z" fill="#2a1c18"/><rect x="-19" y="34" width="38" height="48" rx="3" fill="#3a3630"/><rect id="{p}-lu" x="-19" y="34" width="38" height="48" rx="3" fill="#fff0c0"/><path d="M-19 34 v48 M0 34 v48 M19 34 v48" stroke="#2a1c18" stroke-width="4"/><rect x="-24" y="80" width="48" height="10" rx="3" fill="#2a1c18"/></g></g>'
    s += '<ellipse cx="640" cy="1478" rx="230" ry="26" fill="#000" opacity=".45"/>' + MV(f"{p}h", CHAMBERGO(0, 0, 2.3, 0, 0)) + f'<g class="{p}-pl"><path d="M0 0 C36 -48 78 -42 90 -14 C66 -22 42 -8 12 12Z" fill="#d8402f"/></g>'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + MOVE(f"{p}h", 700, 640, 0, .42, 200, 1430, 1, 1, "power2.in") + TO(f"#{p}h-mv", {"y": 1340, "duration": .16, "ease": "power2.out", "yoyo": True, "repeat": 1}, .42) + FT(f"#{p}h-sc", {"rotation": -50, "svgOrigin": "0 0"}, {"rotation": 7, "duration": .42, "ease": "power1.in"}, 0) + TO(f"#{p}h-sc", {"rotation": 0, "duration": .5, "ease": "back.out(3)"}, .44) + FT(f".{p}-pl", {"x": 960, "y": 640, "rotation": 30}, {"x": 850, "y": 1690, "rotation": -70, "duration": d, "ease": "sine.inOut"}, 0)
    js += FLK(f".{p}-lz", max(.3, tl_), .4, .7, .1, 5) + TO(f".{p}-lz", {"opacity": 0, "duration": .22}, round(tl_ + .14, 3)) + FT(f"#{p}-lu", {"opacity": 1}, {"opacity": 0, "duration": .2}, round(tl_ + .14, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · los pocos que volvieron… (amanece y llega uno solo, sin sombrero)
def s34():
    p = "s34"; d = DUR[p]
    s = CALLEJON(p, "g_alba", 1120, 1.7, 1000, 2.5, 34, lit=(), lamps=(), stars_n=0) + scrim(p, 760, 1090, .6, "#2c2838") + glowc(p, 540, 1080, 420, "#ffe6c0", .55, 6, "bg") + MV(f"{p}t", TUN(f"{p}t", p, k=1, hat=False, state="scared", hair="#f1efe9"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + FOG(p, 120) + PAR(p, "ce", -5, 5, d) + MOVE(f"{p}t", 500, 560, 0, d, 1610, 1740, 1.25, 1.6) + LEGS(f"{p}t", d, .8, 12) + FT(f"#{p}t", {"rotation": -6, "svgOrigin": "0 0"}, {"rotation": 6, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + FT(f"#{p}t-aL", {"rotation": -30, "svgOrigin": "0 0"}, {"rotation": -26, "duration": .1}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 35 · …volvieron temblando (las manos no pueden con la taza)
def s35():
    p = "s35"; d = DUR[p]
    s = CALLE_G(p, "g_alba", 35, 1240, [dict(x=-120, w=620, v=0), dict(x=560, w=640, v=1)], hill=None, stars_n=0) + DARK(.3, "#2a2230") + scrim(p, 780, 1080, .6, "#2a2230")
    s += '<path d="M-60 1960 C-40 1500 180 1330 540 1330 C900 1330 1120 1500 1140 1960Z" fill="#6a5a78"/><path d="M-60 1960 C-40 1500 180 1330 540 1330 C900 1330 1120 1500 1140 1960" stroke="#b8a8c8" stroke-width="8" fill="none" opacity=".5"/>' + "".join(f'<path d="M{x} 1960 Q{540 + (x - 540) * .72:.0f} 1560 {540 + (x - 540) * .5:.0f} 1350" stroke="#4a3e58" stroke-width="16" fill="none" opacity=".45"/>' for x in (60, 260, 820, 1020))
    s += f'<g id="{p}-tz"><path d="M640 1392 q104 -6 96 84 q-8 74 -104 64" stroke="#e8e0d4" stroke-width="30" fill="none"/><path d="M400 1330 L680 1330 L650 1610 L430 1610Z" fill="#f4efe6"/><path d="M590 1330 L680 1330 L650 1610 L586 1610Z" fill="#c9beb4"/><ellipse cx="540" cy="1332" rx="140" ry="30" fill="#d8cec4"/><g class="{p}-cf"><ellipse cx="540" cy="1336" rx="122" ry="22" fill="#3a2018"/><ellipse cx="520" cy="1332" rx="60" ry="8" fill="#7a4a34" opacity=".7"/></g>'
    for sx in (1, -1): s += f'<g transform="translate({540 - sx * 168},1500) scale({sx},1)"><path d="M-330 420 C-250 250 -170 120 -86 40 L20 110 C-60 210 -120 330 -170 470Z" fill="#5a4a68"/><path d="M-96 44 C-60 -30 10 -70 60 -58 C96 -46 100 60 74 110 C40 140 -20 140 -60 110Z" fill="#a8704c"/>' + "".join(f'<path d="M20 {y} Q90 {y - 12} {150 - k * 8} {y + 4}" stroke="#7a4a30" stroke-width="40" fill="none" stroke-linecap="round"/><path d="M20 {y} Q90 {y - 12} {150 - k * 8} {y + 2}" stroke="#a8704c" stroke-width="34" fill="none" stroke-linecap="round"/>' for k, y in enumerate((-40, 0, 40, 80))) + '</g>'
    s += '</g>' + "".join(f'<path class="{p}-go" d="M{x} 1330 q14 24 0 40 q-14 -16 0 -40Z" fill="#4a2a1e" opacity="0"/>' for x in (410, 676, 440)) + VAHO(p, 540, 1240, 3, 5, "#fff6ea", .34)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + CGJS(p, d, hill=False) + TO(f"#{p}-tz", {"keyframes": [{"x": [7, -6, 5, -8, 6, -5][k % 6], "y": [-4, 5, -5, 3, -3, 6][k % 6], "rotation": [1.1, -.9, 1.3, -1.2, .8, -1.1][k % 6], "transformOrigin": "50% 80%", "duration": .055, "ease": "none"} for k in range(int(d / .055))]}, 0) + FT(f".{p}-cf", {"y": -3}, {"y": 5, "duration": .11, "ease": "none", "yoyo": True, "repeat": int(d / .11)}, 0)
    js += FT(f".{p}-go", {"y": 0, "opacity": 1}, {"y": 420, "opacity": 1, "duration": .55, "ease": "power2.in", "stagger": .3}, .25) + VAHOJS(p, d)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · dicen que la mató un hombre (la sombrilla rota y una sombra que se va)
def s36():
    p = "s36"; d = DUR[p]
    s = CALLE_G(p, "g_noche", 36, 1400, [dict(x=-160, w=700, v=1, door=False), dict(x=560, w=700, v=1, door=False)], hill=None, charcos=((820, 1790, 200),)) + glowc(p, 560, 1080, 760, "#ffb35a", .62, 7, "fa") + f'<g class="{p}-sh"><g transform="translate(470,1400) scale(2.3,2.5) skewX(-6)">{TUN(f"{p}m", p, 0, 0, 1, 1, "side", tint="sil", shadow=False)}</g></g>' + scrim(p, 780, 1080, .4)
    s += f'<g transform="translate(190,1770) rotate(66)"><g id="{p}-so">{sombrilla(f"{p}u", 0, 0, 1.45, 0, 1, 220)}</g></g><path d="M640 1490 L730 1440 M660 1770 l80 50 M700 1590 l96 -20" stroke="#c9a86a" stroke-width="9" stroke-linecap="round"/>' + "".join(violeta(x, y, z, r_) for x, y, z, r_ in ((820, 1640, 1.0, 20), (900, 1700, .8, -30), (560, 1850, .9, 60))) + nardo(960, 1560, .9, 12) + nardo(330, 1860, .8, 40)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + CGJS(p, d, hill=False) + FT(f".{p}-sh", {"x": -60, "opacity": .96}, {"x": 330, "opacity": .9, "duration": d, "ease": "power1.in"}, 0) + LEGS(f"{p}m", d, .7, 20) + FT(f"#{p}-so", {"rotation": -4, "svgOrigin": "0 -220"}, {"rotation": 5, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · o que la abandonó (la que espera en el balcón, y el barco que se va)
def s37():
    p = "s37"; d = DUR[p]
    s = defs(p, "g_noche") + sky(p, "g_noche") + stars(p, 37, 100, 1100) + moon(p, 770, 560, 90) + '<rect x="-60" y="1180" width="1200" height="800" fill="#2a2a62"/>' + "".join(f'<rect x="{770 - w / 2:.0f}" y="{1190 + k * 20}" width="{w}" height="6" rx="3" fill="#f6f1de" opacity="{.5 - k * .04:.2f}"/>' for k, w in enumerate((160, 130, 170, 110, 150, 90, 130, 80, 110, 70))) + MV(f"{p}b", barco(f"{p}b", p, 0, 0, 1.0)) + scrim(p, 800, 1060, .34)
    s += DAMA(f"{p}a", p, 300, 1800, 1.5, "back", par=False) + '<rect x="-40" y="1560" width="1160" height="24" rx="8" fill="#6a5f8c"/><rect x="-40" y="1800" width="1160" height="150" fill="#3a3266"/><rect x="-40" y="1800" width="1160" height="12" fill="#8a7ab0"/>' + "".join(f'<rect x="{x}" y="1580" width="16" height="224" fill="#6a5f8c"/>' for x in range(-10, 1100, 74)) + ramito(640, 1556, 1.1, 30, wilt=True)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + MOVE(f"{p}b", 640, 780, 0, d, 1290, 1262, .62, .46) + FT(f"#{p}b-rk", {"rotation": -2, "svgOrigin": "0 40"}, {"rotation": 2, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0) + DAMJS(f"{p}a", d, 3, 1.4, 0, 1.4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 38 · por eso busca a los que andan buscando (enorme sobre la ciudad; un hilo para cada uno)
def s38():
    p = "s38"; d = DUR[p]; hs = ((130, 1690, .95, 0), (330, 1780, 1.1, 1), (545, 1700, .95, 2), (760, 1790, 1.1, 0), (950, 1690, .95, 1))
    s = defs(p, "g_noche") + sky(p, "g_noche") + stars(p, 38, 110, 1200) + CERRO(p, 1420, "g_noche", 5, 0, 1.3, 34) + f'<g class="{p}-gh" opacity=".9">' + DAMAB(f"{p}a", p, 540, 560, 1.3, veil=.95) + '</g>' + f'<linearGradient id="{p}-vm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b1d4a" stop-opacity="0"/><stop offset="1" stop-color="#1b1d4a"/></linearGradient><rect y="980" width="1080" height="420" fill="url(#{p}-vm)"/>' + "".join(f'<g transform="translate({x},1500) scale(.5)">{CASAG(f"{p}h{k}", p, 0, 0, 460, "g_noche", k, (), door=False)}</g>' for k, x in enumerate((-60, 180, 420, 660, 900))) + TIERRAG(p, 1496, "g_noche", 540, 38, ()) + scrim(p, 800, 1070, .4)
    for k, (x, y, z, c) in enumerate(hs): s += PERF(p, [(540 + (x - 540) * .3, 940), (540 + (x - 540) * .75 + (30 if k % 2 else -30), 1140), (x + (24 if k % 2 else -24), 1310), (x, y - 372 * z)], 34, cls=f"q{k}", fs=.5, n=0, hid=True) + TUN(f"{p}t{k}", p, x, y, z, c, "back") + LINTERNA(p, f"{p}l{k}", x + (52 if k % 2 else -52) * z, y - 108 * z, .8, 40 + k)
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + FT(f".{p}-gh", {"opacity": 0, "y": 60}, {"opacity": .92, "y": 0, "duration": .8, "ease": "power2.out"}, 0) + DABJS(f"{p}a", d) + FLK(f".{p}-fz", d, .5, .8, .15, 6)
    for k in range(5): js += PERFJS(p, d, cls=f"q{k}", t0=round(.55 + k * .1, 3), dur=.7, n=0, amp=8) + PBREATH(f"{p}t{k}", d, 4, 1.2) + SWAY(f"#{p}l{k}", 6, .9, "0 0") + FT(f"#{p}t{k}-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": (-6, 5, -4, 6, -5)[k], "duration": .5, "ease": "sine.inOut"}, round(1.15 + k * .1, 3))
    return wrap(p, s, js)
