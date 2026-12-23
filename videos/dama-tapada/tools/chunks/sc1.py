# =========================================================== ESCENAS 1–18 · el gancho, Guayaquil, la dama, el perfume y los que la siguieron
# ---------------------------------------------------------------- 1 · una mujer camina delante de ti (la vemos con nuestros ojos: el callejón se mueve al paso)
def s01():
    p = "s01"; d = DUR[p]
    s = f'<g id="{p}-bob">' + CALLEJON(p, "g_noche", 1000, 1.0, 1100, 2.5, 5, lit=((0, -1), (2, 1), (3, -1)), lamps=((1, 1),)) + scrim(p, 760, 1100, .3)
    s += PERF(p, [(560, 1330), (640, 1500), (420, 1640), (200, 1700), (330, 1840), (640, 1990)], 74, fs=.95, n=8) + MV(f"{p}a", DAMA(f"{p}a", p)) + '</g>'
    html, css, jn = ETI(p, "GUAYAQUIL, MEDIANOCHE", 300, 76, "#f6f1de", .12, d - .5)
    js = CAM(p, 1.05, 1.13, 0, 0, 0, -20) + CJJS(p, d) + BOB(p, d, .84, 10) + PERFJS(p, d, n=8) + MOVE(f"{p}a", 540, 548, 0, d, 1650, 1622, 1.92, 1.82) + DAMJS(f"{p}a", d, 8, 1.5) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · huele a flores (la cinta del perfume nos envuelve)
def s02():
    p = "s02"; d = DUR[p]
    s = defs(p, "g_noche") + sky(p, "g_noche") + stars(p, 6, 60, 900) + glowc(p, 760, 620, 620, VIO, .5, 3, "bg") + "".join(glowc(p, x, y, r, "#ffcf7a", .32, 5 + k, "bk") for k, (x, y, r) in enumerate(((150, 1240, 150), (920, 1380, 190), (330, 480, 110))))
    s += PERF(p, [(1180, 330), (860, 520), (560, 760), (260, 1130), (420, 1480), (880, 1640), (1200, 1900)], 250, fs=2.5, n=11, hid=True, seed=8) + scrim(p, 780, 1080, .42)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 0) + PERFJS(p, d, t0=.0, dur=.75, amp=20, n=11, dx=60) + PULSE(f".{p}-bk", d, .6, .7) + FT(f".{p}-star:nth-child(2n)", {"opacity": .2}, {"opacity": .8, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 3 · por más que corras, no la alcanzas (el callejón vuela y ella sigue igual de lejos)
def s03():
    p = "s03"; d = DUR[p]; r = R(9)
    s = f'<g id="{p}-bob"><g class="{p}-zm">' + CALLEJON(p, "g_noche", 1000, 1.0, 1100, 2.5, 9, lit=((1, -1), (2, 1)), lamps=((2, -1),), hill=False) + '</g>'
    s += "".join(f'<path class="{p}-sp" d="M{540 + 260 * math.cos(a):.0f} {1000 + 300 * math.sin(a):.0f} L{540 + 420 * math.cos(a):.0f} {1000 + 480 * math.sin(a):.0f}" stroke="#cbb8ff" stroke-width="5" stroke-linecap="round" opacity="0"/>' for a in [k * .42 + r.uniform(-.1, .1) for k in range(15)])
    s += scrim(p, 760, 1100, .3) + PERF(p, [(560, 1420), (600, 1540), (470, 1660), (560, 1800), (520, 1960)], 60, fs=.8, n=6) + MV(f"{p}a", DAMA(f"{p}a", p)) + f'<g id="{p}-h1">{mano_arriba(330, 1900, 1.5, 1, "#a8704c", "#5a3624").replace("#cfc8b8", "#3a2a4a")}</g>' + '</g>'
    html, css = TITLE2(p, "NO LA", "ALCANZAS", 292, 168, "#f6f1de", VIO2)
    js = CAM(p, 1.05, 1.09, 0, 0, 0, 0) + BOB(p, d, .3, 15) + FT(f".{p}-zm", {"scale": 1.0, "svgOrigin": "540 1000"}, {"scale": 1.75, "duration": d, "ease": "power1.in"}, 0) + PERFJS(p, d, n=6) + MOVE(f"{p}a", 540, 540, 0, d, 1500, 1500, 1.35, 1.35) + DAMJS(f"{p}a", d, 8, 1.3, 4) + FLK(f".{p}-fz", d, .55, .85, .16, 4)
    js += FT(f".{p}-sp", {"scale": .7, "opacity": 0, "svgOrigin": "540 1000"}, {"scale": 2.5, "opacity": .55, "duration": .42, "ease": "power1.in", "stagger": .03, "repeat": max(1, int(d / .48) - 1), "repeatDelay": .06}, 0) + FT(f"#{p}-h1", {"y": 260}, {"y": -40, "duration": .55, "ease": "power2.out"}, .5) + TO(f"#{p}-h1", {"y": 30, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 1.1) + TIN(f"#{p}-t", T(p, 0, 13, -.12), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · hasta que ella quiere (se detiene y ladea la cabeza)
def s04():
    p = "s04"; d = DUR[p]
    s = CALLEJON(p, "g_noche", 1000, 1.0, 1100, 2.5, 5, lit=((2, 1),), lamps=((1, 1),), dark=.28) + glowc(p, 540, 900, 760, VIO, .34, 4, "bg") + MV(f"{p}w", GI(f"{p}a", DAMA(f"{p}a", p)) + GI(f"{p}b", DAMA(f"{p}b", p, face="side"), True)) + scrim(p, 780, 1090, .34)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + CJJS(p, d, hill=True) + PLACE(f"{p}w", 520, 2290, 3.3) + DAMJS(f"{p}a", d, 6, 1.6, 2) + DAMJS(f"{p}b", d, 6, 1.6, 2) + GIRO(f"{p}a", f"{p}b", T(p, 0, 19, -.12), .5) + PULSE(f".{p}-bg", d, .5, .8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 5 · en Guayaquil… (el río Guayas, el cerro Santa Ana y las luces)
def s05():
    p = "s05"; d = DUR[p]; c = GQ["g_noche"]
    s = defs(p, "g_noche") + sky(p, "g_noche") + stars(p, 12, 110, 1000) + moon(p, 850, 700, 74) + CERRO(p, 1290, "g_noche", 5, 0, 1.45, 44)
    s += "".join(f'<g transform="translate({x},1300) scale(.34)">{CASAG(f"{p}h{k}", p, 0, 0, 460, "g_noche", k, (k % 3,), door=False)}</g>' for k, x in enumerate(range(-60, 1080, 172)))
    s += f'<linearGradient id="{p}-ri" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a4488"/><stop offset="1" stop-color="#0b0c22"/></linearGradient><rect x="-60" y="1300" width="1200" height="640" fill="url(#{p}-ri)"/><rect x="-60" y="1292" width="1200" height="14" fill="{c["po"]}"/>'
    s += f'<g class="{p}-wv">' + "".join(f'<rect x="{x}" y="{1312 + k * 9}" width="{w}" height="5" rx="2" fill="{c["lz"]}" opacity="{.5 - k * .035:.2f}"/>' for x0 in range(20, 1080, 172) for k in range(11) for x, w in [(x0 + (k * 13) % 30, 34 + (k * 7) % 22)]) + "".join(f'<path d="M{R(k).randint(-40, 1000)} {1420 + k * 26} q60 -9 120 0" stroke="#9a90d8" stroke-width="4" fill="none" opacity=".4"/>' for k in range(19)) + '</g>'
    s += barco(f"{p}b", p, 300, 1640, 1.0) + barco(f"{p}c", p, 850, 1470, .55, -1) + scrim(p, 780, 1080, .3)
    html, css, jn = ETI(p, "ECUADOR", 296, 176, "#f6f1de", .1, d - .47)
    js = CAM(p, 1.0, 1.08, 0, -8, 0, 0) + PAR(p, "ce", -8, 8, d) + FT(f".{p}-wv", {"x": -14}, {"x": 14, "duration": d, "ease": "sine.inOut"}, 0) + jn + "".join(FT(f"#{i}-rk", {"rotation": -a, "svgOrigin": "0 40"}, {"rotation": a, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0) for i, a in ((f"{p}b", 2.0), (f"{p}c", 1.5)))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · la llaman la Dama Tapada (su retrato: no se ve nada detrás del velo)
def s06():
    p = "s06"; d = DUR[p]
    s = defs(p, "g_noche") + sky(p, "g_noche") + stars(p, 16, 80, 1100) + moon(p, 540, 560, 330, 1.9) + CERRO(p, 1500, "g_noche", 5, 0, 1.4, 30) + DAMAB(f"{p}a", p, 540, 610, 1.24, skull=0) + PERF(p, [(-60, 1560), (220, 1420), (430, 1560), (700, 1700), (940, 1520), (1160, 1400)], 120, fs=1.6, n=9, hid=True) + scrim(p, 1040, 1300, .5, "#0a0618")
    html, css, jn = TITLE_ONE(p, "LA DAMA TAPADA", 1086, 124, "#fff3da", T(p, 1, 5, -.12), d - .47)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + DABJS(f"{p}a", d) + PERFJS(p, d, t0=.05, dur=.8) + FT(f"#{p}a-vf", {"skewX": -1.6, "svgOrigin": "0 -232"}, {"skewX": 1.6, "duration": d, "ease": "sine.inOut"}, 0) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · dicen que recorre esas calles (se desliza por delante de los soportales)
def s07():
    p = "s07"; d = DUR[p]
    s = CALLE_G(p, "g_noche", 3, 1480, [dict(x=-180, w=480, v=0, lit=(2,)), dict(x=330, w=470, v=1, lit=()), dict(x=830, w=460, v=2, lit=(0,))], (240, 420, 66)) + scrim(p, 780, 1090, .42)
    s += MV(f"{p}w", PERF(p, [(-60, -240), (-190, -130), (-330, -260), (-480, -120), (-660, -230)], 60, fs=.85, n=7) + DAMA(f"{p}a", p, face="side"))
    js = CAM(p, 1.0, 1.05, 0, -14, 0, 0) + CGJS(p, d) + MOVE(f"{p}w", 330, 720, 0, d, 1760, 1760, 1.4, 1.4) + DAMJS(f"{p}a", d) + PERFJS(p, d, n=7)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · hace más de tres siglos (candil, farol de gas, bombilla: la luz cambia y ella no)
def s08():
    p = "s08"; d = DUR[p]
    s = defs(p, "g_noche") + sky(p, "g_noche") + stars(p, 18, 90, 1000) + CERRO(p, 1500, "g_noche", 5, 0, 1.2, 0) + TIERRAG(p, 1500, "g_noche", 540, 8, ((300, 1760, 180), (820, 1850, 160)))
    s += LAMPARA3(p, 0, 150, 1560, 1.3) + LAMPARA3(p, 1, 520, 1560, 1.3) + LAMPARA3(p, 2, 830, 1560, 1.3) + scrim(p, 800, 1070, .3) + MV(f"{p}a", DAMA(f"{p}a", p, face="side"))
    js = CAM(p, 1.0, 1.05, 0, 0, 0, 0) + MOVE(f"{p}a", 40, 950, 0, d, 1720, 1720, 1.05, 1.05) + DAMJS(f"{p}a", d) + "".join(FT(f".{p}-lz{k}", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power1.out"}, t) for k, t in enumerate((.02, .55, 1.1))) + FT(f".{p}-ch", {"opacity": .5}, {"opacity": 1, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · salía a medianoche (la luna es el reloj: las dos agujas se juntan en las doce)
def s09():
    p = "s09"; d = DUR[p]; cx, cy = 540, 580; tm = T(p, 2, 2, .25)
    s = defs(p, "g_noche") + sky(p, "g_noche") + stars(p, 21, 110, 1200) + moon(p, cx, cy, 320, 1.7)
    s += "".join(f'<path d="M{cx + 300 * math.sin(k * math.pi / 6):.0f} {cy - 300 * math.cos(k * math.pi / 6):.0f} L{cx + (258 if k % 3 == 0 else 278) * math.sin(k * math.pi / 6):.0f} {cy - (258 if k % 3 == 0 else 278) * math.cos(k * math.pi / 6):.0f}" stroke="#3a2a5a" stroke-width="{15 if k % 3 == 0 else 8}" stroke-linecap="round"/>' for k in range(12))
    s += f'<g id="{p}-hh"><path d="M{cx} {cy + 40} L{cx} {cy - 160}" stroke="#3a2a5a" stroke-width="22" stroke-linecap="round"/><path d="M{cx - 24} {cy - 140} L{cx} {cy - 196} L{cx + 24} {cy - 140}Z" fill="#3a2a5a"/></g><g id="{p}-hm"><path d="M{cx} {cy + 50} L{cx} {cy - 226}" stroke="#5b3f8a" stroke-width="13" stroke-linecap="round"/><path d="M{cx - 16} {cy - 212} L{cx} {cy - 256} L{cx + 16} {cy - 212}Z" fill="#5b3f8a"/></g><circle cx="{cx}" cy="{cy}" r="22" fill="#3a2a5a"/><circle cx="{cx}" cy="{cy}" r="8" fill="#e8c98a"/>'
    s += CERRO(p, 1560, "g_noche", 5, 0, 1.3, 26) + "".join(f'<g transform="translate({x},1660) scale(.52)">{CASAG(f"{p}h{k}", p, 0, 0, 460, "g_noche", k, (k % 3,), door=False)}</g>' for k, x in enumerate((-80, 180, 440, 700, 960))) + TIERRAG(p, 1656, "g_noche", 540, 4, ()) + RINGS_SVG(p, cx, cy, 3, "#fff3d0", w=5) + scrim(p, 800, 1070, .5)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + PAR(p, "ce", -6, 6, d) + FT(f"#{p}-hh", {"rotation": -16, "svgOrigin": f"{cx} {cy}"}, {"rotation": 0, "duration": tm, "ease": "power2.in"}, 0) + FT(f"#{p}-hm", {"rotation": -150, "svgOrigin": f"{cx} {cy}"}, {"rotation": 0, "duration": tm, "ease": "power2.in"}, 0) + RINGS_JS(p, cx, cy, tm, 3, .2, 1.0, 9, .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · cuando cerraban las cantinas (los últimos salen y la luz se apaga detrás)
def s10():
    p = "s10"; d = DUR[p]; tc = T(p, 2, 4, .1)
    s = CALLE_G(p, "g_noche", 7, 1480, [dict(x=-250, w=420, v=2, lit=()), dict(x=230, w=620, v=0, lit=("d", "w"), sign="CANTINA", dop=1), dict(x=900, w=420, v=1, lit=())], (170, 430, 60)) + scrim(p, 780, 1090, .42)
    s += MV(f"{p}t", TUN(f"{p}t", p, k=0, state="laugh")) + MV(f"{p}u", TUN(f"{p}u", p, k=1, face="side", flip=-1))
    js = CAM(p, 1.02, 1.1, 0, -20, 0, 0) + CGJS(p, d) + MOVE(f"{p}t", 400, 270, 0, d, 1790, 1830, 1.4, 1.5) + LEGS(f"{p}t", d, .8, 15) + FT(f"#{p}t", {"rotation": -5, "svgOrigin": "0 0"}, {"rotation": 6, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + MOVE(f"{p}u", 760, 900, 0, d, 1770, 1810, 1.36, 1.44) + LEGS(f"{p}u", d, .8, 16) + FT(f"#{p}u", {"rotation": 5, "svgOrigin": "0 0"}, {"rotation": -5, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT(f"#{p}b-dr", {"scaleX": .16, "svgOrigin": "0 0"}, {"scaleX": 1, "duration": .5, "ease": "power2.in"}, tc) + "".join(FT(f"#{p}b{q}", {"opacity": a}, {"opacity": 0, "duration": .16, "ease": "none"}, round(tc + .42, 3)) for q, a in (("-dl", .95), ("w-in", .75))) + FT(f".{p}-dg", {"opacity": .3}, {"opacity": 0, "duration": .2}, round(tc + .4, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 11 · vestido elegante, sombrilla… (la cámara sube del ruedo a la sombrilla que se abre)
def s11():
    p = "s11"; d = DUR[p]; ts = T(p, 2, 9, -.05)
    s = defs(p, "g_noche") + sky(p, "g_noche") + stars(p, 24, 70, 1500) + f'<g class="{p}-bgm">' + "".join(f'<g transform="translate({x},1330) scale(1.15)">{CASAG(f"{p}h{k}", p, 0, 0, 460, "g_noche", k, (1,) if k else ())}</g>' for k, x in enumerate((-160, 480))) + TIERRAG(p, 1326, "g_noche", 540, 11, ((240, 1560, 190),), 2700) + '</g>' + DARK(.22, "#05061a")
    s += f'<g class="{p}-til">' + MV(f"{p}a", DAMA(f"{p}a", p, face="side")) + '</g>' + scrim(p, 780, 1090, .4)
    js = CAM(p, 1.0, 1.04, 0, 0, 0, 0) + PLACE(f"{p}a", 470, 1560, 2.7) + FT(f".{p}-til", {"y": 0}, {"y": 1230, "duration": round(ts + .25, 3), "ease": "power2.inOut"}, .1) + FT(f".{p}-bgm", {"y": 0}, {"y": 300, "duration": round(ts + .25, 3), "ease": "power2.inOut"}, .1) + DAMJS(f"{p}a", d, 6, 1.4, 2, 2.6)
    js += FT(f"#{p}a-um-c", {"scaleX": .12, "svgOrigin": "0 0"}, {"scaleX": 1, "duration": .55, "ease": "back.out(1.5)"}, ts)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 12 · …y un velo sobre la cara (muy de cerca; algo hay detrás)
def s12():
    p = "s12"; d = DUR[p]
    s = defs(p, "g_noche") + sky(p, "g_noche") + glowc(p, 540, 620, 900, VIO, .32, 3, "bg") + DAMAB(f"{p}a", p, 540, 640, 2.05, veil=.93, skull=0) + scrim(p, 800, 1070, .3, "#0a0618")
    js = CAM(p, 1.0, 1.13, 0, 0, 0, 30) + DABJS(f"{p}a", d) + FT(f"#{p}a-vf", {"skewX": -2.4, "svgOrigin": "0 -232"}, {"skewX": 2.2, "duration": round(d * .55, 3), "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0) + PULSE(f".{p}-bg", d, .5, .8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · no llamaba a nadie. Solo pasaba (y las miradas se van detrás)
def s13():
    p = "s13"; d = DUR[p]
    s = CALLE_G(p, "g_noche", 13, 1440, [dict(x=-120, w=560, v=1, lit=(0,)), dict(x=490, w=640, v=0, lit=(2,), n=4)], (880, 420, 60)) + scrim(p, 780, 1090, .42)
    s += TUN(f"{p}t", p, 150, 1600, 1.42, 0, state="surprised") + TUN(f"{p}u", p, 930, 1610, 1.42, 2, state="surprised", flip=-1)
    s += MV(f"{p}w", PERF(p, [(-50, -240), (-180, -130), (-320, -250), (-470, -120), (-640, -230), (-800, -140)], 66, fs=.9, n=8) + DAMA(f"{p}a", p, face="side"))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + CGJS(p, d) + MOVE(f"{p}w", 160, 860, 0, d, 1810, 1810, 1.5, 1.5) + DAMJS(f"{p}a", d) + PERFJS(p, d, n=8) + OJOS_X(f"{p}t", -4, 8, .1, 1.2) + OJOS_X(f"{p}u", 8, -4, .5, 1.3) + FT(f"#{p}t-head", {"rotation": -5, "svgOrigin": "0 40"}, {"rotation": 7, "duration": 1.4, "ease": "sine.inOut"}, .1) + FT(f"#{p}u-head", {"rotation": 7, "svgOrigin": "0 40"}, {"rotation": -4, "duration": 1.4, "ease": "sine.inOut"}, .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 14 · un perfume de nardos y violetas (la lámina de las dos flores: la pista)
def s14():
    p = "s14"; d = DUR[p]; tn, tv = T(p, 3, 11, -.12), T(p, 3, 13, -.12)
    s = defs(p, "g_noche") + sky(p, "g_noche") + glowc(p, 300, 520, 560, "#fff1d6", .2, 3, "bg") + glowc(p, 790, 1370, 620, VIO, .5, 4, "bg") + PERF(p, [(-80, 1500), (200, 1240), (480, 960), (720, 760), (960, 640), (1180, 420)], 190, fs=1.2, n=9, hid=True, seed=5)
    s += f'<g id="{p}-n">{vara_nardo(290, 800, 2.35, -7, 190)}</g><g id="{p}-v">{ramito(780, 1560, 2.9, 5)}</g>' + scrim(p, 800, 1070, .5)
    html = f'<div id="{p}-a" class="{p}-et"><span>NARDO</span></div><div id="{p}-b" class="{p}-et"><span>VIOLETA</span></div>'
    css = f'.{p}-et {{ position:absolute; font-family:"Oswald",sans-serif; font-weight:600; font-size:88px; line-height:1.15; letter-spacing:.14em; color:#fff3da; text-shadow:0 4px 20px rgba(0,0,0,.9); }} #{p}-a {{ left:520px; top:430px; }} #{p}-b {{ left:90px; top:1110px; color:{VIO2}; }}'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + PERFJS(p, d, t0=0, dur=1.0, amp=16, dx=40) + "".join(FT(f"#{p}-{i}", {"scale": .3, "opacity": 0, "rotation": rr, "svgOrigin": o}, {"scale": 1, "opacity": 1, "rotation": 0, "duration": .5, "ease": "back.out(1.5)"}, t) for i, o, t, rr in (("n", "290 800", tn, -24), ("v", "780 1560", tv, 24)))
    js += "".join(FT(f"#{p}-{i}", {"opacity": 0, "x": dx}, {"opacity": 1, "x": 0, "duration": .28, "ease": "power2.out"}, t + .06) + TO(f"#{p}-{i}", {"opacity": 0, "duration": .2}, round(d - .47, 3)) for i, t, dx in (("a", tn, 40), ("b", tv, -40)))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 15 · ningún trasnochador se ganaba su fama… (la mesa de los que presumen)
def s15():
    p = "s15"; d = DUR[p]
    s = defs(p, "g_noche") + TABERNA(p, 15) + scrim(p, 780, 1090, .5, "#160a12") + TUN(f"{p}t", p, 220, 1790, 1.75, 0, state="laugh") + TUN(f"{p}u", p, 870, 1790, 1.75, 1, state="laugh", flip=-1) + TUN(f"{p}v", p, 545, 1720, 1.9, 2, state="calm")
    s += '<path d="M-40 1640 L1120 1640 L1120 1700 L-40 1700Z" fill="#7a5038"/><path d="M-40 1640 L1120 1640 L1120 1654 L-40 1654Z" fill="#b07a50"/><rect x="-40" y="1700" width="1160" height="240" fill="#4a2e22"/>' + "".join(f'<path d="M{x} 1704 V1930" stroke="#000" stroke-width="5" opacity=".25"/>' for x in range(60, 1100, 150)) + JARRA(f"{p}j", 350, 1644, 1.15) + JARRA(f"{p}k", 760, 1644, 1.15) + JARRA(f"{p}l", 90, 1644, 1.0, False)
    js = CAM(p, 1.0, 1.09, 0, 0, 0, 0) + FLK(f".{p}-fz", d, .6, .95, .14, 3) + VIVO(f"{p}t", d) + VIVO(f"{p}u", d) + QUIETO(f"{p}v", d, (.7,)) + FT(f"#{p}v-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .5, "ease": "back.out(1.4)"}, .25) + FT(f"#{p}v-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -7, "duration": .5, "ease": "sine.inOut"}, .25)
    js += "".join(FT(f"#{p}{q}", {"y": 0}, {"y": -26, "duration": .24, "ease": "power2.out", "yoyo": True, "repeat": 1}, t) for q, t in (("j", .7), ("k", .76), ("j", 1.5), ("k", 1.56)))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · …sin haberla seguido al menos una vez (el perfume le tira de la nariz)
def s16():
    p = "s16"; d = DUR[p]
    s = CALLE_G(p, "g_noche", 7, 1480, [dict(x=-120, w=620, v=0, lit=("d", "w"), sign="CANTINA"), dict(x=560, w=640, v=2, lit=())], (900, 430, 60)) + scrim(p, 780, 1090, .42)
    s += MV(f"{p}t", TUN(f"{p}t", p, k=2, face="side", state="calm")) + PERF(p, [(1160, 1210), (960, 1120), (800, 1290), (640, 1200), (510, 1262)], 72, fs=.95, n=7, hid=True)
    js = CAM(p, 1.0, 1.07, 0, -16, 0, 0) + CGJS(p, d) + FLK(f".{p}-dg", d, .6, 1, .14, 3) + PERFJS(p, d, t0=.05, dur=.55, n=7) + MOVE(f"{p}t", 330, 400, .55, d, 1760, 1740, 1.85, 1.85, "power1.in") + FT(f"#{p}t", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 11, "duration": .6, "ease": "power2.out"}, .5) + FT(f"#{p}t-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 34, "duration": .6, "ease": "power2.out"}, .5) + FT(f"#{p}t-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -52, "duration": .6, "ease": "power2.out"}, .5)
    js += FT(f"#{p}t-lL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 20, "duration": .34, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, .7) + FT(f"#{p}t-lR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -20, "duration": .34, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, .7)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · iban tras ella (la fila: ella delante, ellos detrás)
def s17():
    p = "s17"; d = DUR[p]
    s = CALLE_G(p, "g_noche", 17, 1460, [dict(x=-160, w=500, v=1, lit=(1,)), dict(x=380, w=460, v=2, lit=()), dict(x=880, w=440, v=0, lit=(0,))], (190, 430, 60)) + scrim(p, 780, 1090, .42) + f'<g class="{p}-gr">' + PERF(p, [(790, 1490), (640, 1580), (500, 1480), (330, 1560), (170, 1470), (30, 1530)], 54, fs=.8, n=8) + '</g>'
    s += "".join(MV(f"{p}{q}", TUN(f"{p}{q}", p, k=k, face="side")) for k, q in enumerate("tuv")) + MV(f"{p}a", DAMA(f"{p}a", p, face="side"))
    js = CAM(p, 1.0, 1.05, 0, 0, 0, 0) + CGJS(p, d) + PERFJS(p, d, n=8) + "".join(MOVE(f"{p}{q}", x, x + 70, 0, d, 1760 - k * 8, 1760 - k * 8, 1.3, 1.3) + LEGS(f"{p}{q}", d, .56 + k * .05, 24) for k, (q, x) in enumerate((("t", 420), ("u", 250), ("v", 80)))) + MOVE(f"{p}a", 830, 900, 0, d, 1770, 1770, 1.25, 1.25) + DAMJS(f"{p}a", d)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · callejón tras callejón (desde el cielo: el laberinto)
def s18():
    p = "s18"; d = DUR[p]; rt = [(118, 1900), (118, 1600), (420, 1600), (420, 1290), (700, 1290), (700, 1010), (420, 1010), (420, 700), (960, 700), (960, 430), (700, 430), (700, 60)]
    L = [math.dist(a, b) for a, b in zip(rt, rt[1:])]
    s = defs(p, "g_noche") + RETICULA(p, rt) + DARK(.12, "#05061a")
    s += f'<path class="{p}-ru" d="M' + " L".join(f"{x} {y}" for x, y in rt) + f'" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" stroke="{VIO}" stroke-width="46" fill="none" stroke-linejoin="round" stroke-linecap="round" opacity=".5"/><path class="{p}-ru" d="M' + " L".join(f"{x} {y}" for x, y in rt) + f'" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" stroke="{VIO2}" stroke-width="15" fill="none" stroke-linejoin="round" stroke-linecap="round" opacity=".95"/>'
    s += "".join(MV(f"{p}h{k}", SOMBRE_C(f"{p}h{k}", k, 1.25)) for k in range(3)) + MV(f"{p}a", glowc(p, 0, 0, 150, VIO2, .6, 6, "sg") + SOMBRI_C(f"{p}a", 1.05)) + scrim(p, 780, 1090, .46)
    js = CAM(p, 1.03, 1.12, 0, 0, 0, 0) + RUTAM(f"{p}a", rt, 0, d + .15) + FT(f".{p}-ru", {"strokeDashoffset": 1.0}, {"strokeDashoffset": 0, "duration": round(d + .15, 3), "ease": "none"}, 0) + FT(f"#{p}a", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 200, "duration": d, "ease": "none"}, 0)
    js += "".join(RUTAM(f"{p}h{k}", [(118, 1960 + 20 * k)] + rt[1:10], .16 + .13 * k, d + .35 + .13 * k) for k in range(3))
    return wrap(p, s, js)
