# =========================================================== ESCENAS 26–37 · MINIHISTORIA: la abuela de Portuguesa, el nieto y la estampa (luz ámbar)
# ---------------------------------------------------------------- 26 · tarjeta MINIHISTORIA
def s26():
    p = "s26"; d = DUR[p]
    s = BG_AMB(p, 26, (900, 760, 70), horizon=1250) + DARK(.18) + glowc(p, 540, 1300, 420, "#ffcf7a", .5, 1, "gl")
    s += RINGS_SVG(p, 540, 1380, 3, "#ffe0a0", "ring", 3) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LLJS(p, d) + FIRE(p, 10, d) + RINGS_JS(p, 540, 1380, .1, 3, .3, 1.0, 5, .5, "ring", 1.8)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · una abuela de Portuguesa le dio a su nieto…
def s27():
    p = "s27"; d = DUR[p]
    s = BG_AMB(p, 27, (880, 700, 70), palms=((60, .9), (1020, 1.0), (330, .45)), horizon=1260) + finca("fz", p, 780, 1440, 1.0, True, "#e4d4b2", "#7a3a22", "#4a6480", "#4a2e1c", 3, "#ffb347")
    s += ABU(f"{p}a", p, 330, 1740, 1.5, "side", "calm", "amber") + NIE(f"{p}n", p, 660, 1750, 1.5, "side", "calm", "amber", -1)
    s += glowc(p, 500, 1470, 200, "#ffe8a0", .7, 0, "eg") + estampa(f"{p}e", 500, 1470, .36, 4)
    html, css, jn = NOMBRE(p, "PORTUGUESA", 292, 140, "#ffd27a", max(.2, T(p, 10, 3, -.25)), d - .5)
    js = CAM(p, 1.0, 1.14, 0, -20, 0, -24) + LLJS(p, d) + FIRE(p, 10, d) + FLK("#fz-in", d, .5, 1.0, .15, 4) + PERS(f"{p}a", d, 1.0, 3.0, (1.2,)) + PERS(f"{p}n", d, 1.2, 2.8, (.8,)) + jn
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -75, "duration": .6, "ease": "power2.out"}, .45) + PULSE(f".{p}-eg", d, .5, .8)
    js += FT(f"#{p}e", {"opacity": 0, "scale": .3, "svgOrigin": "0 0"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "back.out(1.8)"}, .8)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · una estampa del tamaño de una moneda
def s28():
    p = "s28"; d = DUR[p]
    s = CHOZAINT(p, False) + glowc(p, 540, 1560, 620, "#ffb347", .5, 0, "au")
    s += palma(f"{p}h", 540, 1800, 2.3, 3, "#c9966e", "#a07050") + estampa(f"{p}e", 510, 1690, .55, 3) + glowc(p, 510, 1690, 160, "#ffe8a0", .7, 1, "eg") + f'<g class="{p}-co">' + moneda(830, 1640, 1.7, 14) + '</g>' + glowc(p, 830, 1640, 90, "#ffd27a", .5, 2, "cg")
    s += TWINK(p, [(400, 1400, 1.0), (680, 1360, .9), (760, 1560, 1.0), (330, 1650, .7)], "tw", "#ffe8a0")
    html, css, jn = NOMBRE(p, "UNA ESTAMPA", 292, 130, "#ffd27a", .2, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, .8) + TWJS(p, d) + FLOATBOB(f"{p}h", d, 8, 2.6) + FLOATBOB(f"{p}e", d, 8, 2.6) + jn
    js += FT(f".{p}-co", {"opacity": 0, "scale": .3, "svgOrigin": "830 1640"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "back.out(1.6)"}, max(.4, T(p, 10, 15, -.2)))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · antes de que se fuera lejos a trabajar
BUNDLE = ('<g transform="translate(0,-168)"><rect x="-46" y="-42" width="92" height="96" rx="20" fill="#7a4a2a"/><path d="M-46 -14 Q0 12 46 -14" stroke="#4a2a14" stroke-width="5" fill="none"/>'
          '<rect x="-12" y="-52" width="24" height="16" rx="6" fill="#4a2a14"/></g>')
def s29():
    p = "s29"; d = DUR[p]
    s = BG_AMB(p, 29, (900, 650, 70), horizon=1250) + sendero(p, 1250, 540, 540, 16, 1000, "#4a3320", "#5e4430", "#8a6a44")
    s += ABU(f"{p}a", p, 190, 1650, .9, "side", "calm", "amber") + MV(f"{p}n", NIE(f"{p}n", p, 0, 0, 1.0, "back", "calm", "amber", bext=BUNDLE))
    html, css, jn = NOMBRE(p, "LEJOS", 292, 170, "#ffd27a", max(.3, T(p, 10, 21, -.3)), None)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + LLJS(p, d) + FIRE(p, 10, d) + PERS(f"{p}a", d, .8, 3.0, (1.5,)) + SWING(f"#{p}a-aR", -150, -122, .45, d, 0) + jn
    js += MOVE(f"{p}n", 560, 560, .05, d, 1860, 1500, 1.45, .8, "none") + STEP(f"{p}n", .05, d, .6, 16, ("aL", "aR"), 5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · él sonrió: «Abuela, es muy pequeña.»
def s30():
    p = "s30"; d = DUR[p]
    s = BG_AMB(p, 30, (890, 780, 70), horizon=1250) + DARK(.12) + glowc(p, 540, 1330, 560, "#ffcf7a", .5, 1, "gl")
    s += NIE(f"{p}n", p, 540, 1990, 2.4, "front", "laugh", "amber")
    html, css, jn = NOMBRE(p, "MUY PEQUEÑA", 292, 140, "#ffd27a", max(.3, T(p, 11, 3, -.2)), d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + LLJS(p, d) + FIRE(p, 10, d) + FLK(f".{p}-gl", d, .6, 1.0, .16, 3) + IDLE(f"{p}n", d, 1.6, 2.4) + BLINK(f"{p}n", [1.2, 2.6]) + PBREATH(f"{p}n", d, 3) + TALK(f"{p}n", d, .6, .3) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · ella le cerró la mano sobre la estampa
def s31():
    p = "s31"; d = DUR[p]
    s = CHOZAINT(p, False) + glowc(p, 540, 1560, 620, "#ffb347", .5, 0, "au")
    s += palma(f"{p}h", 540, 1800, 2.3, 0, "#b07a55", "#8a5a3a") + glowc(p, 510, 1690, 170, "#ffe8a0", .7, 1, "eg") + estampa(f"{p}e", 510, 1690, .62, 3)
    s += palma(f"{p}o", 560, 1180, 2.3, 180, "#c9966e", "#a07050")
    s += TWINK(p, [(360, 1420, 1.0), (730, 1380, .9), (780, 1620, 1.0), (330, 1700, .7)], "tw", "#ffe8a0")
    html, css, jn = NOMBRE(p, "LE CERRÓ LA MANO", 292, 100, "#ffd27a", .25, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, .8) + TWJS(p, d) + jn
    js += FT(f"#{p}o", {"y": -700}, {"y": 0, "duration": 1.0, "ease": "power2.inOut"}, .35)
    js += FT(f"#{p}o-fing", {"scaleY": 1, "svgOrigin": "0 -108"}, {"scaleY": .55, "duration": .6, "ease": "power2.inOut"}, 1.5) + FT(f"#{p}o-thumb", {"rotation": -48, "svgOrigin": "-60 -60"}, {"rotation": -10, "duration": .6, "ease": "power2.inOut"}, 1.5)
    js += FT(f".{p}-eg", {"opacity": .7}, {"opacity": .15, "duration": .7, "ease": "power1.in"}, 1.3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 32 · y le dijo: «Así empezó todo.»
def s32():
    p = "s32"; d = DUR[p]
    s = BG_AMB(p, 32, (150, 760, 70), horizon=1250) + DARK(.12) + glowc(p, 540, 1330, 560, "#ffcf7a", .5, 1, "gl")
    s += ABU(f"{p}a", p, 540, 1990, 2.4, "front", "calm", "amber")
    html, css = TITLE2(p, "ASÍ EMPEZÓ", "TODO", 292, 130, "#f6f1de", "#ffd27a")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + LLJS(p, d) + FIRE(p, 10, d) + FLK(f".{p}-gl", d, .6, 1.0, .16, 5) + IDLE(f"{p}a", d, 1.4, 2.6) + BLINK(f"{p}a", [1.5, 2.8]) + PBREATH(f"{p}a", d, 3) + TALK(f"{p}a", d, 1.0, .3) + TIN(f"#{p}-t", max(.6, T(p, 12, 11, -.2)), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · años después, lejos de casa, una noche
def s33():
    p = "s33"; d = DUR[p]
    s = CIUDAD(p, 33, 1330, "noche") + MV(f"{p}h", HOM(f"{p}h", p, 0, 0, 1.0, "side", "sad", "night"))
    html, css, jn = NOMBRE(p, "AÑOS DESPUÉS", 292, 130, "#cfe0ff", .2, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + CIUDADJS(p, d) + MOVE(f"{p}h", 160, 640, .05, d, 1810, 1810, 1.3, 1.3, "none") + STEP(f"{p}h", .05, d, .62, 22, ("aL", "aR"), 6) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 34 · abrió su billetera y la encontró
def s34():
    p = "s34"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + DARK(.35) + glowc(p, 540, 1250, 760, "#ffb347", .45, 0, "au")
    s += billetera(f"{p}w", 540, 1500, 1.5, -3, True) + glowc(p, 330, 1455, 280, "#ffe8a0", .75, 1, "eg")
    s += TWINK(p, [(230, 1260, 1.2), (420, 1230, 1.0), (180, 1560, 1.0), (470, 1640, .8)], "tw", "#ffe8a0")
    html, css, jn = NOMBRE(p, "LA ENCONTRÓ", 292, 150, "#ffd27a", max(.3, T(p, 13, 11, -.3)), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, .9) + TWJS(p, d) + jn
    js += FT(f"#{p}w", {"y": 260, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .8, "ease": "power2.out"}, .05)
    js += FT(f"#{p}w-im", {"scale": .85, "svgOrigin": "0 0"}, {"scale": 1.2, "duration": .5, "ease": "back.out(2)", "yoyo": True, "repeat": 1}, T(p, 13, 11, -.2))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · y entendió lo que ella quiso decirle
def s35():
    p = "s35"; d = DUR[p]
    s = defs(p, "night") + sky(p) + DARK(.3) + glowc(p, 540, 1760, 640, "#ffcf7a", .6, 0, "au")
    s += HOM(f"{p}h", p, 540, 1990, 2.4, "front", "surprised", "amber") + glowc(p, 540, 1800, 200, "#ffe8a0", .8, 1, "eg") + estampa(f"{p}e", 540, 1800, 1.0, 0)
    html, css, jn = NOMBRE(p, "ENTENDIÓ", 292, 170, "#ffd27a", max(.3, T(p, 14, 1, -.2)), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .55, .9) + IDLE(f"{p}h", d, 1.4, 2.6) + BLINK(f"{p}h", [1.0, 2.4]) + PBREATH(f"{p}h", d, 3) + FLOATBOB(f"{p}e", d, 6, 2.2) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 36 · así empezó todo…
def s36():
    p = "s36"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + DARK(.2) + glowc(p, 540, 1500, 700, "#ffb347", .5, 0, "au")
    s += f'<g id="{p}-ag" opacity=".34">' + ABU(f"{p}a", p, 540, 2000, 2.6, "front", "calm", "amber") + '</g>'
    s += glowc(p, 540, 1640, 330, "#ffe8a0", .55, 1, "eg") + estampa(f"{p}e", 540, 1640, 2.0, 0)
    s += TWINK(p, [(210, 1300, 1.3), (880, 1260, 1.1), (170, 1700, 1.0), (930, 1700, 1.2)], "tw", "#ffe8a0")
    html, css = TITLE2(p, "ASÍ EMPEZÓ", "TODO", 292, 124, "#f6f1de", "#ffd27a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, .9) + TWJS(p, d) + FLOATBOB(f"{p}e", d, 7, 2.2) + TIN(f"#{p}-t", .15, d - .5)
    js += FT(f"#{p}-ag", {"opacity": 0}, {"opacity": .34, "duration": .9, "ease": "sine.inOut"}, 0) + FT(f"#{p}e", {"opacity": 0, "scale": .6, "svgOrigin": "0 0"}, {"opacity": 1, "scale": 1, "duration": .7, "ease": "power2.out"}, .1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 37 · y así se empieza de nuevo (amanece en la ciudad)
def s37():
    p = "s37"; d = DUR[p]
    s = CIUDAD(p, 37, 1330, "dawn", (770, 800, 80)) + glowc(p, 770, 900, 520, "#ffd9a0", .5, 0, "au") + MV(f"{p}h", HOM(f"{p}h", p, 0, 0, 1.0, "back", "calm", "dawn"))
    html, css, jn = NOMBRE(p, "DE NUEVO", 292, 160, "#ffe08a", max(.3, T(p, 14, 14, -.3)), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + CIUDADJS(p, d) + PULSE(f".{p}-au", d, .6, 1.0) + MOVE(f"{p}h", 500, 600, .05, d, 1880, 1560, 1.5, .95, "none") + STEP(f"{p}h", .05, d, .62, 18, ("aL", "aR"), 5) + jn
    return wrap(p, s, js, html, css)
