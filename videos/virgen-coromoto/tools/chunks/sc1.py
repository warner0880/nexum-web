# =========================================================== ESCENAS 1–10 · la Patrona, Guanare 1652, Coromoto, la mujer junto a la corriente
# ---------------------------------------------------------------- 1 · la Patrona de Venezuela (gancho)
def s01():
    p = "s01"; d = DUR[p]
    s = LLN(p, "alba", 1, 1200, (860, 760, 92), palms=((90, 1420, 1.0), (1000, 1440, .8)))
    s += AURA(p, 400, 1250, 520, "#ffe8a0", .5, 0, "au") + basilica(p, 400, 1480, .62) + birds(p, 5, 3, 540, .9, "#6a5a4a")
    html, css = TITLE2(p, "LA PATRONA", "DE VENEZUELA", 292, 118, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.16, 0, -30, 0, -40) + LLNJS(p, d) + PULSE(f".{p}-au", d, .6, 1.0) + BIRDJS(p, d, 5) + TIN(f"#{p}-t", .2, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · una imagen del tamaño de una moneda
def s02():
    p = "s02"; d = DUR[p]
    s = defs(p, "dawn") + sky(p, "dawn") + AURA(p, 540, 1500, 660, "#ffe8a0", .55, 0, "au") + rays(p, 540, 1500, 9, "#fff3c9", .2, 100, 1900)
    s += palma(f"{p}h", 470, 1570, 1.5, -4) + estampa(f"{p}e", 450, 1500, .44, 4) + moneda(640, 1560, 1.3) + glowc(p, 450, 1500, 120, "#ffe8a0", .7, 1, "eg")
    s += TWINK(p, [(380, 1380, 1.0), (560, 1420, .8), (660, 1470, 1.1), (330, 1560, .7)])
    html, css = TITLE2(p, "DEL TAMAÑO", "DE UNA MONEDA", 292, 112, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, .8) + TWJS(p, d) + FLOATBOB(f"{p}h", d, 10, 2.6) + TIN(f"#{p}-t", .2, d - .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · Guanare, llanos de Portuguesa
def s03():
    p = "s03"; d = DUR[p]
    s = LLN(p, "alba", 3, 1160, (200, 700, 80), palms=((70, 1380, 1.1), (1010, 1400, .9), (880, 1340, .5)))
    s += scrim(p, 740, 1130, .62, "#2a2440") + church(p, 700, 1290, .9, "#f3ead2", "#c4623c") + house(p, 430, 1300, .6, True, "#efe4cf", "#c4623c") + house(p, 920, 1290, .5, False, "#f3ead2", "#b8553a") + birds(p, 4, 7, 480, .9, "#6a5a4a")
    html, css, jn = NOMBRE(p, "GUANARE", 292, 150, "#ffe08a", T(p, 1, 3, -.15), d - .5)
    js = CAM(p, 1.0, 1.14, 0, -20, 0, -30) + LLNJS(p, d) + BIRDJS(p, d, 4) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · hacia el año 1652: el poblado cospe
def s04():
    p = "s04"; d = DUR[p]
    s = LLN(p, "alba", 4, 1180, (860, 680, 86), palms=((60, 1400, .9), (1020, 1410, .8)))
    s += rancho(p, 300, 1430, .85, True) + rancho(p, 770, 1400, .75, False) + fogata("fg", p, 540, 1650, .8) + AURA(p, 540, 1560, 300, "#ffb870", .4, 1, "fa")
    s += CAC(f"{p}c", p, 190, 1740, .95, "front", "calm", "dawn") + ESPO(f"{p}e", p, 890, 1730, .9, "front", "calm", "dawn", -1)
    html, css, jn = NOMBRE(p, "1652", 292, 190, "#ffe08a", T(p, 1, 11, -.2), d - .5)
    js = CAM(p, 1.0, 1.12, 0, -10, 0, -20) + LLNJS(p, d) + FLAMES("fg", d) + FLK9(f".{p}-fa", d, .6, .13, 4) + PERS(f"{p}c", d, 1.2, 3.0, (1.2, 3.0)) + PERS(f"{p}e", d, 1.4, 2.8, (.8, 2.6)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · vivía Coromoto, cacique del pueblo cospe
def s05():
    p = "s05"; d = DUR[p]
    s = LLN(p, "alba", 5, 1200, (190, 800, 70), palms=((70, 1420, 1.0), (1000, 1430, .9))) + AURA(p, 540, 1330, 420, "#ffe8a0", .45, 0, "au")
    s += CAC(f"{p}c", p, 540, 2010, 2.5, "front", "calm", "dawn")
    html, css = TITLE2(p, "COROMOTO", "CACIQUE COSPE", 292, 118, "#ffe08a", "#f6f1de")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + LLNJS(p, d) + PULSE(f".{p}-au", d, .6, 1.0) + IDLE(f"{p}c", d, 1.0, 3.2) + BLINK(f"{p}c", [1.3, 3.1]) + PBREATH(f"{p}c", d, 3) + TIN(f"#{p}-t", .25, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · cruzando una corriente con su esposa
def s06():
    p = "s06"; d = DUR[p]
    s = LLN(p, "alba", 6, 1130, (830, 650, 80), palms=((90, 1330, .8), (1000, 1340, .7)), grass=False) + river(p, 1250, "#3a7a8a", "#9ad8c8", 540, 300, "#fff3c9", "#e8f6e0")
    s += rocks(150, 1700, 1.6, "#6a7a6a", "#9aaa8a") + rocks(930, 1730, 1.4, "#6a7a6a", "#9aaa8a")
    s += MV(f"{p}c", CAC(f"{p}c", p, 0, 0, 1.0, "side", "calm", "dawn")) + MV(f"{p}e", ESPO(f"{p}e", p, 0, 0, 1.0, "side", "calm", "dawn"))
    s += f'<rect y="1600" width="1080" height="260" fill="#4a9aa8" opacity=".42"/><path d="M0 1640 Q270 1620 540 1640 T1080 1640" stroke="#e8f6e0" stroke-width="4" fill="none" opacity=".5" class="{p}-waves"/>'
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -16) + LLNJS(p, d, False) + SHIM(p) + MOVE(f"{p}c", 260, 700, .1, d, 1670, 1670, 1.3, 1.3) + STEP(f"{p}c", .1, d, .7, 14, ("aL", "aR"), 5)
    js += MOVE(f"{p}e", 90, 560, .1, d, 1690, 1690, 1.2, 1.2) + STEP(f"{p}e", .1, d, .7, 14, ("aL", "aR"), 5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · vio a una mujer (al otro lado del agua)
def s07():
    p = "s07"; d = DUR[p]
    s = LLN(p, "alba", 7, 1130, (200, 640, 80), palms=((90, 1330, .8), (1000, 1340, .7)), grass=False) + river(p, 1250, "#3a7a8a", "#9ad8c8", 540, 300, "#fff3c9", "#e8f6e0")
    s += AURA(p, 700, 1230, 330, "#ffe8a0", .7, 0, "au") + f'<g id="{p}-vg" opacity="0">' + virgen(f"{p}v", p, 700, 1330, .72, 1, None, "front", "calm", True, .5) + '</g>'
    s += CAC(f"{p}c", p, 230, 1770, 1.35, "side", "calm", "dawn") + ESPO(f"{p}e", p, 420, 1790, 1.25, "side", "calm", "dawn")
    s += TWINK(p, [(600, 1130, 1.1), (800, 1180, .9), (740, 1050, 1.0), (560, 1260, .7)])
    js = CAM(p, 1.0, 1.16, 0, -40, 0, -20) + LLNJS(p, d, False) + SHIM(p) + FT(f"#{p}-vg", {"opacity": 0}, {"opacity": .96, "duration": .9, "ease": "sine.inOut"}, .15) + FT(f".{p}-au", {"opacity": 0}, {"opacity": 1, "duration": .9}, .15) + PULSE(f".{p}-au", d, .6, 1.0)
    js += ROTJS(f"#{p}v-halo", d, 50) + TWJS(p, d) + PERS(f"{p}c", d, 1.0, 3.0, (1.0, 2.8)) + PERS(f"{p}e", d, 1.2, 2.8, (.7, 2.4))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · una belleza que nunca había visto
def s08():
    p = "s08"; d = DUR[p]
    s = defs(p, "dawn") + sky(p, "dawn") + AURA(p, 540, 1260, 700, "#ffe8a0", .6, 0, "au") + rays(p, 540, 1260, 11, "#fff3c9", .22, 110, 1900)
    s += virgen(f"{p}v", p, 540, 2020, 2.6, 1, None, "front", "calm", True, .5) + TWINK(p, [(200, 1180, 1.3), (880, 1100, 1.1), (160, 1500, .9), (930, 1480, 1.2), (330, 1000, .8), (760, 1020, 1.0)])
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .65, 1.0) + ROTJS(f"#{p}v-halo", d, 40) + TWJS(p, d) + IDLE(f"{p}v", d, .8, 3.4) + BLINK(f"{p}v", [1.4]) + PBREATH(f"{p}v", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · ella les pidió que fueran a recibir el bautismo
def s09():
    p = "s09"; d = DUR[p]
    s = LLN(p, "alba", 9, 1180, (870, 700, 78), palms=((60, 1390, .9), (1020, 1410, .8)))
    s += church(p, 770, 1290, .85, "#f3ead2", "#c4623c") + AURA(p, 300, 1450, 360, "#ffe8a0", .55, 0, "au")
    s += virgen(f"{p}v", p, 300, 1740, 1.6, 1, None, "front", "calm", True, .5) + CAC(f"{p}c", p, 740, 1780, 1.15, "side", "calm", "dawn", -1) + ESPO(f"{p}e", p, 900, 1790, 1.05, "side", "calm", "dawn", -1)
    html, css, jn = NOMBRE(p, "EL BAUTISMO", 292, 128, "#ffe08a", T(p, 3, 6, -.2), d - .5)
    js = CAM(p, 1.0, 1.12, 0, -20, 0, -20) + LLNJS(p, d) + PULSE(f".{p}-au", d, .6, 1.0) + ROTJS(f"#{p}v-halo", d, 40) + PERS(f"{p}v", d, .8, 3.0, (1.6,)) + PERS(f"{p}c", d, 1.0, 3.0, (1.1,)) + PERS(f"{p}e", d, 1.2, 2.8, (.8,))
    js += FT(f"#{p}v-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -70, "duration": .7, "ease": "power2.out"}, .3) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 10 · pero el cacique dudó
def s10():
    p = "s10"; d = DUR[p]
    s = LLN(p, "dusk", 10, 1200, (190, 800, 70), palms=((70, 1420, 1.0), (1000, 1430, .9))) + AURA(p, 840, 1350, 300, "#ffe8a0", .45, 0, "au")
    s += CAC(f"{p}c", p, 500, 2010, 2.5, "front", "calm", "dusk")
    html, css, jn = NOMBRE(p, "DUDÓ…", 292, 150, "#ffe08a", .3, d - .45)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + LLNJS(p, d) + FT(f".{p}-au", {"opacity": .9}, {"opacity": 0.15, "duration": d * .8, "ease": "sine.inOut"}, .2) + IDLE(f"{p}c", d, 2.2, 2.4) + BLINK(f"{p}c", [1.0, 2.2]) + PBREATH(f"{p}c", d, 3) + jn
    return wrap(p, s, js, html, css)

