# =========================================================== ESCENAS 11–25 · la segunda aparición, la imagen, las versiones, Guanare hoy
# ---------------------------------------------------------------- 11 · la mujer volvió a presentarse en su choza
def s11():
    p = "s11"; d = DUR[p]
    s = LLN(p, "dusk", 11, 1190, (900, 800, 70), palms=((60, 1420, 1.0), (1020, 1430, .85)))
    s += scrim(p, 760, 1110, .3, "#1c1424")
    s += rancho(p, 300, 1460, 1.05, True) + fogata("fg", p, 700, 1810, .62, True, 220) + AURA(p, 700, 1710, 260, "#ffb870", .4, 1, "fa")
    s += CAC(f"{p}c", p, 500, 1760, 1.0, "front", "calm", "dusk") + ESPO(f"{p}e", p, 600, 1770, .95, "front", "calm", "dusk", -1)
    s += f'<g id="{p}-aw" opacity="0">' + AURA(p, 900, 1450, 400, "#ffe8a0", .8, 0, "au") + '</g>' + MV(f"{p}v", virgen(f"{p}v", p, 0, 0, 1.0, 1, None, "front", "calm", True, .5))
    html, css, jn = NOMBRE(p, "VOLVIÓ", 292, 160, "#ffe08a", max(.3, T(p, 4, 3, -.2)), d - .5)
    t0 = T(p, 4, 5, -.2)
    js = CAM(p, 1.0, 1.12, 0, -20, 0, -24) + LLNJS(p, d) + FLAMES("fg", d) + FLK9(f".{p}-fa", d, .6, .13, 4) + PERS(f"{p}c", d, 1.2, 3.0, (1.2, 3.0)) + PERS(f"{p}e", d, 1.4, 2.8, (.8, 2.6)) + jn
    js += MOVE(f"{p}v", 1010, 900, t0, t0 + 1.3, 1745, 1745, 1.3, 1.3, "power2.out") + FT(f"#{p}v-mv", {"opacity": 0}, {"opacity": 1, "duration": .9, "ease": "sine.inOut"}, t0)
    js += FT(f"#{p}-aw", {"opacity": 0}, {"opacity": 1, "duration": 1.0, "ease": "sine.inOut"}, t0) + PULSE(f".{p}-au", d, .7, 1.0) + ROTJS(f"#{p}v-halo", d, 40) + PERS(f"{p}v", d, .8, 3.0, (1.3,))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 12 · un ocho de septiembre (dentro de la choza)
def s12():
    p = "s12"; d = DUR[p]
    s = CHOZAINT(p, True) + glowc(p, 900, 1250, 460, "#ffe8a0", .85, 0, "au")
    s += virgen(f"{p}v", p, 900, 1575, 1.25, 1, None, "front", "calm", True, .5) + CAC(f"{p}c", p, 300, 1720, 1.45, "side", "calm", "dusk")
    html, css, jn = NOMBRE(p, "8 DE SEPTIEMBRE", 292, 104, "#ffe08a", .15, d - .45)
    js = CAM(p, 1.0, 1.12, 0, -20, 0, -24) + PULSE(f".{p}-au", d, .65, 1.0) + ROTJS(f"#{p}v-halo", d, 40) + PERS(f"{p}v", d, .8, 3.0, (1.2,)) + PERS(f"{p}c", d, 1.0, 3.0, (1.0,)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 13 · furioso
def s13():
    p = "s13"; d = DUR[p]
    s = CHOZAINT(p, False) + glowc(p, 540, 1350, 640, "#ff6a3a", .45, 0, "au") + DARK(.12)
    s += CAC(f"{p}c", p, 540, 2010, 2.5, "front", "angry", "dusk")
    html, css, jn = NOMBRE(p, "FURIOSO", 292, 170, "#ff9a6a", .1, d - .35)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + SHAKE(p, .3, 10, 8, .05) + PULSE(f".{p}-au", d, .6, 1.0) + IDLE(f"{p}c", d, 1.4, 1.2) + PBREATH(f"{p}c", d, 4, .5) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · él quiso agarrarla…
def s14():
    p = "s14"; d = DUR[p]
    s = CHOZAINT(p, True) + glowc(p, 900, 1250, 460, "#ffe8a0", .85, 0, "au") + virgen(f"{p}v", p, 900, 1575, 1.25, 1, None, "front", "calm", True, .5)
    s += MV(f"{p}c", CAC(f"{p}c", p, 0, 0, 1.0, "side", "angry", "dusk"))
    js = CAM(p, 1.0, 1.14, 0, -20, 0, -24) + PULSE(f".{p}-au", d, .65, 1.0) + ROTJS(f"#{p}v-halo", d, 40) + PERS(f"{p}v", d, .8, 3.0, (1.2,))
    js += MOVE(f"{p}c", 210, 470, .1, d - .15, 1720, 1720, 1.45, 1.45, "power2.in") + STEP(f"{p}c", .1, d - .15, .5, 14, ("aL",), 4)
    js += FT(f"#{p}c-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -95, "duration": .5, "ease": "power2.out"}, .15) + FT(f"#{p}v-body", {"x": 0}, {"x": 16, "duration": d - .4, "ease": "sine.inOut"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · y ella desapareció
def s15():
    p = "s15"; d = DUR[p]
    fl_svg, fl_js = FLASH(p, .15, .7, "#fff6d0", .9)
    s = CHOZAINT(p, True) + f'<g id="{p}-aw">' + glowc(p, 900, 1250, 460, "#ffe8a0", .85, 0, "au") + '</g>' + f'<g id="{p}-vg">' + virgen(f"{p}v", p, 900, 1575, 1.25, 1, None, "front", "calm", True, .5) + '</g>'
    s += CAC(f"{p}c", p, 470, 1720, 1.45, "side", "surprised", "dusk") + TWINK(p, [(850, 1380, 1.2), (930, 1270, 1.0), (880, 1500, .9), (960, 1450, 1.1), (820, 1260, .8)]) + fl_svg
    html, css, jn = NOMBRE(p, "DESAPARECIÓ", 292, 130, "#ffe08a", max(.3, T(p, 5, 6, -.2)), d - .5)
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -20) + ARMS(f"{p}c", 0, -95) + fl_js + jn
    js += FT(f"#{p}-vg", {"opacity": 1}, {"opacity": 0, "duration": .45, "ease": "power2.in"}, .2) + FT(f"#{p}-aw", {"opacity": 1}, {"opacity": 0, "duration": .8, "ease": "power1.in"}, .25)
    js += FT(f".{p}-tw", {"opacity": 0, "scale": .3, "y": 0, "svgOrigin": "0 0"}, {"opacity": 1, "scale": 1.2, "y": -90, "duration": .9, "ease": "sine.out", "stagger": .12, "immediateRender": False}, .3)
    js += IDLE(f"{p}c", d, 1.2, 2.4) + BLINK(f"{p}c", [1.2])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 16 · en su mano solo quedó una imagen diminuta
def s16():
    p = "s16"; d = DUR[p]
    s = CHOZAINT(p, False) + glowc(p, 540, 1540, 620, "#ffd98a", .5, 0, "au")
    s += palma(f"{p}h", 540, 1790, 2.3, -3, "#b9825a", "#8a5a3a") + estampa(f"{p}e", 508, 1680, .62, 3) + glowc(p, 508, 1680, 170, "#ffe8a0", .7, 1, "eg")
    s += TWINK(p, [(380, 1380, 1.0), (640, 1330, .9), (700, 1560, 1.0), (330, 1620, .7), (560, 1240, .8)])
    html, css = TITLE2(p, "UNA IMAGEN", "DIMINUTA", 292, 118, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, .8) + TWJS(p, d) + FLOATBOB(f"{p}h", d, 8, 2.6) + FLOATBOB(f"{p}e", d, 8, 2.6) + TIN(f"#{p}-t", .2, d - .5)
    js += FT(f"#{p}e", {"opacity": 0, "scale": .2, "svgOrigin": "0 0"}, {"opacity": 1, "scale": 1, "duration": .7, "ease": "back.out(1.6)", "immediateRender": True}, .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 17 · la misma mujer, con un niño en brazos
def s17():
    p = "s17"; d = DUR[p]
    s = defs(p, "dawn") + sky(p, "dawn") + glowc(p, 540, 1400, 700, "#ffe8a0", .55, 0, "au") + rays(p, 540, 1400, 11, "#fff3c9", .24, 110, 1900)
    s += f'<g transform="translate(540,1400)">{halo_rayos(f"{p}h", 330, 16, "#ffe8a0", .45)}</g>' + estampa(f"{p}e", 540, 1400, 3.0, 0) + glowc(p, 540, 1400, 300, "#ffe8a0", .45, 1, "eg")
    s += TWINK(p, [(210, 1180, 1.4), (880, 1130, 1.2), (160, 1560, 1.0), (940, 1600, 1.3), (330, 1000, .9), (780, 1030, 1.0)])
    html, css = TITLE2(p, "LA MISMA", "MUJER", 292, 130, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .65, 1.0) + PULSE(f".{p}-eg", d, .5, .9) + ROTJS(f"#{p}h-halo", d, 40) + TWJS(p, d) + TIN(f"#{p}-t", .25, d - .5)
    js += FT(f"#{p}e", {"opacity": 0, "scale": .55, "svgOrigin": "0 0"}, {"opacity": 1, "scale": 1, "duration": .8, "ease": "power2.out"}, .05) + FLOATBOB(f"{p}e", d, 8, 2.8, .8)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · unos dicen que en un pergamino
def s18():
    p = "s18"; d = DUR[p]
    s = LLN(p, "dusk", 18, 1220, (180, 700, 70), palms=((70, 1440, 1.0), (1010, 1450, .9))) + scrim(p, 760, 1100, .3, "#1c1424") + AURA(p, 540, 1440, 560, "#ffe8a0", .5, 0, "au")
    s += pergamino(f"{p}g", 540, 1450, 1.35, -3) + glowc(p, 540, 1450, 210, "#ffe8a0", .5, 1, "eg")
    html, css, jn = NOMBRE(p, "PERGAMINO", 292, 150, "#ffe08a", max(.3, T(p, 7, 5, -.25)), d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -18) + LLNJS(p, d) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, .9) + SWING(f"#{p}g", -3, 3, 2.4, d) + FLOATBOB(f"{p}g", d, 8, 2.4) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 19 · otros, en corteza
def s19():
    p = "s19"; d = DUR[p]
    s = BGS(p, "selva", 19, 1180) + DARK(.32) + scrim(p, 760, 1100, .3, "#0a1c10") + AURA(p, 540, 1450, 520, "#ffe8a0", .45, 0, "au")
    s += corteza(f"{p}g", 540, 1450, 1.5, 3) + glowc(p, 540, 1450, 210, "#ffe8a0", .45, 1, "eg")
    html, css, jn = NOMBRE(p, "CORTEZA", 292, 160, "#ffe08a", max(.6, T(p, 7, 8, -.2)), None)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -18) + SJS(p, d) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, .9) + SWING(f"#{p}g", 3, -3, 2.4, d) + FLOATBOB(f"{p}g", d, 8, 2.4) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · del cacique se cuentan finales distintos
def s20():
    p = "s20"; d = DUR[p]
    s = LLN(p, "dusk", 20, 1240, (190, 760, 70), palms=((70, 1400, 1.0), (1010, 1410, .9)), grass=False) + FORK(p, 1290)
    s += AURA(p, 200, 1290, 200, "#ffe8a0", .7, 0, "au") + AURA(p, 880, 1290, 200, "#9a8aff", .5, 1, "av")
    s += CAC(f"{p}c", p, 540, 1880, 1.25, "back", "calm", "dusk")
    html, css = TITLE2(p, "FINALES", "DISTINTOS", 292, 130, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + LLNJS(p, d, False) + PULSE(f".{p}-au", d, .5, 1.0) + PULSE(f".{p}-av", d, .4, 1.1) + IDLE(f"{p}c", d, 3.0, 2.6) + PBREATH(f"{p}c", d, 3) + TIN(f"#{p}-t", T(p, 8, 4, -.3), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · de la imagen, uno solo
def s21():
    p = "s21"; d = DUR[p]
    s = defs(p, "night") + sky(p) + stars(p, 21, 70, 900) + glowc(p, 540, 1400, 640, "#ffe8a0", .5, 0, "au")
    s += f'<g transform="translate(540,1400)">{halo_rayos(f"{p}h", 300, 16, "#ffe8a0", .4)}</g>'
    s += pergamino(f"{p}pg", 280, 1400, .7, -6) + corteza(f"{p}ct", 800, 1400, .55, 6) + estampa(f"{p}e", 540, 1400, 2.5, 0) + glowc(p, 540, 1400, 260, "#ffe8a0", .45, 1, "eg")
    s += TWINK(p, [(220, 1180, 1.3), (860, 1140, 1.1), (180, 1620, 1.0), (920, 1620, 1.2), (540, 1100, .9)])
    html, css, jn = NOMBRE(p, "UNO SOLO", 292, 150, "#ffe08a", max(.3, T(p, 8, 9, -.3)), d - .45)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .65, 1.0) + PULSE(f".{p}-eg", d, .5, .9) + ROTJS(f"#{p}h-halo", d, 40) + TWJS(p, d) + jn
    js += FT(f"#{p}pg", {"x": 0, "opacity": .85}, {"x": 190, "opacity": 0, "duration": 1.2, "ease": "power2.in"}, .2) + FT(f"#{p}ct", {"x": 0, "opacity": .85}, {"x": -190, "opacity": 0, "duration": 1.2, "ease": "power2.in"}, .2)
    js += FT(f"#{p}e", {"scale": .8, "svgOrigin": "0 0"}, {"scale": 1, "duration": 1.2, "ease": "power2.out"}, .2) + FLOATBOB(f"{p}e", d, 8, 2.6, 1.3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 22 · hoy se venera en Guanare
def s22():
    p = "s22"; d = DUR[p]
    s = LLN(p, "alba", 22, 1290, (880, 700, 78), palms=((60, 1500, 1.1), (1020, 1520, .95)))
    s += AURA(p, 540, 1380, 560, "#ffe8a0", .5, 0, "au") + basilica(p, 540, 1690, 1.05) + birds(p, 5, 9, 620, .9, "#6a5a4a")
    html, css, jn = NOMBRE(p, "EN GUANARE", 292, 140, "#ffe08a", .2, d - .45)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + LLNJS(p, d) + PULSE(f".{p}-au", d, .6, 1.0) + BIRDJS(p, d, 5) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 23 · como la Virgen de Coromoto
def s23():
    p = "s23"; d = DUR[p]
    s = defs(p, "dawn") + sky(p, "dawn") + glowc(p, 540, 1330, 720, "#ffe8a0", .6, 0, "au") + rays(p, 540, 1330, 11, "#fff3c9", .22, 110, 1900)
    s += virgen(f"{p}v", p, 540, 1900, 1.8, 1, None, "front", "calm", True, .5) + TWINK(p, [(210, 1180, 1.3), (870, 1120, 1.1), (150, 1520, .9), (940, 1480, 1.2), (330, 1020, .8), (760, 1040, 1.0)])
    html, css = TITLE2(p, "VIRGEN DE", "COROMOTO", 292, 130, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .65, 1.0) + ROTJS(f"#{p}v-halo", d, 40) + TWJS(p, d) + PERS(f"{p}v", d, .8, 3.0, (1.4,)) + TIN(f"#{p}-t", .15, d - .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · cada ocho de septiembre, miles de peregrinos llegan
def s24():
    p = "s24"; d = DUR[p]
    s = LLN(p, "alba", 24, 1210, (900, 800, 80), palms=((50, 1440, 1.0), (1030, 1450, .9)), grass=False)
    s += AURA(p, 540, 1300, 520, "#ffe8a0", .45, 0, "au") + basilica(p, 540, 1480, .66)
    s += '<g class="s24-pwa">' + peregrinos(p, 1590, 10, 24, .62, "#3a2a22", "#ffd9a0", "pl", -30, 1110, .15, 2) + '</g>'
    s += '<g class="s24-pwb">' + peregrinos(p, 1850, 7, 25, 1.15, "#2a1c16", "#ffd9a0", "pl", -30, 1110, .12, 2) + '</g>'
    html, css = TITLE2(p, "MILES DE", "PEREGRINOS", 292, 124, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.12, 0, -20, 0, -24) + LLNJS(p, d, False) + PULSE(f".{p}-au", d, .6, 1.0) + PEREGJS(p, d) + TIN(f"#{p}-t", max(.4, T(p, 9, 4, -.3)), d - .5)
    js += FT(f".{p}-pwa", {"x": -40}, {"x": 40, "duration": d, "ease": "none"}, 0) + FT(f".{p}-pwb", {"x": 60}, {"x": -60, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 25 · llegan con flores, velas y promesas
def s25():
    p = "s25"; d = DUR[p]
    s = defs(p, "dawn") + sky(p, "dawn") + AURA(p, 540, 1300, 700, "#ffb870", .5, 0, "au") + basilica(p, 540, 1400, .66, True, "#e8dcc0", "#b8553a") + DARK(.25)
    s += '<rect y="1400" width="1080" height="560" fill="#4a4036"/><rect y="1400" width="1080" height="14" fill="#8a7a62"/><rect y="1560" width="1080" height="10" fill="#2a2520" opacity=".6"/><rect y="1730" width="1080" height="12" fill="#2a2520" opacity=".6"/>'
    back = [(110, 1560, 1.2, 60), (300, 1575, 1.3, 70), (480, 1560, 1.1, 50), (660, 1578, 1.3, 70), (850, 1562, 1.2, 60), (990, 1575, 1.1, 60)]
    front = [(160, 1760, 2.0, 70), (380, 1790, 2.3, 90), (600, 1750, 1.9, 60), (800, 1795, 2.4, 100), (960, 1760, 1.9, 70)]
    cs = back + front
    for k, (x, y, sc_, h) in enumerate(cs): s += candela(f"{p}c{k}", p, x, y, sc_, True, h, "#efe3c0", True, 170)
    s += ramo(480, 1900, 1.6, 5, -8, 11) + ramo(700, 1905, 1.6, 7, 8, 11)
    s += glowc(p, 540, 1650, 520, "#ffb870", .35, 1, "wg")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .6, 1.0) + FLK(f".{p}-wg", d, .5, 1.0, .15, 6)
    for k, (x, y, sc_, h) in enumerate(cs): js += CFLICK(f"{p}c{k}", d, h, k + 2, .12 + k * .01) + FT(f"#{p}c{k}-fl", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power1.out"}, round(.2 + k * .28, 3))
    return wrap(p, s, js)
