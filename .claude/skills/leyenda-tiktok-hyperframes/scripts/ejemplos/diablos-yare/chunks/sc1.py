# =========================================================== ESCENAS 1–12 · el gancho, el jueves de Corpus en Yare, el traje y la máscara, los promeseros
# ---------------------------------------------------------------- 1 · la máscara en primer plano (gancho)
def s01():
    p = "s01"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 1, 1080, (900, 700, 56), (540, 1130, .78), scr=.45) + glowc(p, 540, 1350, 560, "#ffd27a", .55, 1, "gl")
    s += MV(f"{p}m", mascara(f"{p}mm", 0, 0, 1.0, 0))
    html, css = TITLE2(p, "LOS DIABLOS", "QUE SE ARRODILLAN", 292, 100, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + BGYJS(p, d) + MOVE(f"{p}m", 540, 540, 0, .55, 1390, 1390, .7, 1.4, "back.out(1.5)") + MOVE(f"{p}m", 540, 540, .55, d, 1390, 1390, 1.4, 1.52, "none", False)
    js += SWAY(f"#{p}mm", 3, d, "0 0") + FLK(f".{p}-gl", d, .6, 1.0, .14, 1) + TIN(f"#{p}-t", .15, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · los diablos salen a bailar por las calles
def s02():
    p = "s02"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 2, 1080, (170, 690, 56), None, scr=.5)
    s += diablos_fila(p, 1380, 8, 5, .62, "dz", -10, 1090, .12, False, "up", False, 10) + diablos_fila(p, 1540, 6, 6, .86, "dza", 0, 1080, .12, False, "up", False, 12)
    s += MV(f"{p}a", danzante(f"{p}a", p, 0, 0, 1.0, "front", "calm", 1, None, 0)) + MV(f"{p}b", danzante(f"{p}b", p, 0, 0, 1.0, "front", "calm", 1, None, 1))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + BGYJS(p, d) + DZJS(p, d, "dz", 12, .32) + DZJS(p, d, "dza", 14, .36, .1)
    js += MOVE(f"{p}a", 250, 330, 0, d, 1800, 1800, 1.25, 1.25) + LEGS(f"{p}a", d, .5, 16, 0, bob=8) + MOVE(f"{p}b", 830, 760, 0, d, 1810, 1810, 1.3, 1.3) + LEGS(f"{p}b", d, .46, 16, .1, bob=8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 3 · y terminan de rodillas
def s03():
    p = "s03"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 3, 1080, None, (540, 1130, .8), scr=.62) + scrim(p, 230, 480, .5, "#101830")
    s += diablos_fila(p, 1440, 6, 7, .8, "kn", 0, 1080, .1, True, "up", False, 10) + arrodillado(f"{p}a", p, 540, 1830, 1.55, 1, None, mask=0, bow=0)
    html, css, jn = NOMBRE(p, "DE RODILLAS", 292, 130, "#ffcf6e", T(p, 0, 15, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + BGYJS(p, d, False) + FT(f".{p}-kn", {"opacity": 0, "y": -40}, {"opacity": 1, "y": 0, "duration": .35, "ease": "bounce.out", "stagger": .1, "immediateRender": False}, T(p, 0, 14, 0))
    js += FT(f"#{p}a-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 16, "duration": .7, "ease": "power2.inOut", "immediateRender": False}, T(p, 0, 16, 0)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · el jueves de Corpus Christi (la custodia)
def s04():
    p = "s04"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 4, 1080, (170, 700, 56), (540, 1130, .78), scr=.35) + glowc(p, 540, 1400, 560, "#ffd27a", .6, 2, "gl") + custodia(f"{p}c", 540, 1400, 1.7, True, True, p)
    html, css = TITLE2(p, "JUEVES DE", "CORPUS CHRISTI", 292, 104, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + BGYJS(p, d) + FT(f"#{p}c-rays", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 30, "duration": d, "ease": "none"}, 0) + FLK(f".{p}-gl", d, .7, 1.0, .14, 4)
    js += FT(f"#{p}c-w", {"opacity": 0, "scale": .8, "svgOrigin": "540 1400"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "back.out(1.5)", "immediateRender": False}, .1) + TIN(f"#{p}-t", .2, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · en San Francisco de Yare, Miranda (mapa)
def s05():
    p = "s05"; d = DUR[p]
    s = defs(p, "night") + sky(p, "night") + stars(p, 5, 60, 900) + glowc(p, 540, 1420, 700, "#2a8f8a", .3, 0, "mg")
    m, (px, py) = mapa_ve(p, 540, 1420, 70, pin=(-66.85, 10.18))
    s += m + f'<g class="{p}-pm">{mascara(f"{p}pm", px, py - 62, .2, 0)}</g>'
    html, css = TITLE2(p, "SAN FRANCISCO", "DE YARE", 292, 104, "#f6f1de", "#ffe08a")
    js = CAMAT(p, px, py, 1.0, 1.3, px, py, 540, 1190) + PULSE(f".{p}-mg", d, .5, 1.0) + RINGS_JS(p, px, py, .25, 3, .45, 1.6, 5, .8, "pr") + TIN(f"#{p}-t", .25, d - .5)
    js += FT(f".{p}-pin", {"scale": .2, "opacity": 0, "svgOrigin": f"{px:.0f} {py:.0f}"}, {"scale": 1, "opacity": 1, "duration": .5, "ease": "back.out(2)", "immediateRender": False}, .15)
    js += FT(f".{p}-pm", {"scale": .2, "opacity": 0, "svgOrigin": f"{px:.0f} {py - 40:.0f}"}, {"scale": 1, "opacity": 1, "duration": .5, "ease": "back.out(2)", "immediateRender": False}, .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · hombres de rojo
def s06():
    p = "s06"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 6, 1080, None, None, scr=.5)
    s += diablos_fila(p, 1300, 10, 11, .5, "dza", -20, 1100, .12, False, "up", False, 8) + diablos_fila(p, 1490, 7, 12, .78, "dzb", -10, 1090, .12, False, "up", False, 10) + diablos_fila(p, 1780, 4, 13, 1.1, "dzc", 20, 1060, .1, False, "up", False, 12)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + BGYJS(p, d) + DZJS(p, d, "dza", 10, .3) + DZJS(p, d, "dzb", 12, .34, .05) + DZJS(p, d, "dzc", 14, .38, .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · máscaras de cuernos (primer plano)
def s07():
    p = "s07"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 7, 1080, (900, 700, 56), None, scr=.4) + glowc(p, 540, 1360, 520, "#ffd27a", .5, 3, "gl") + MV(f"{p}m", mascara(f"{p}mm", 0, 0, 1.0, 1))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + BGYJS(p, d, False) + MOVE(f"{p}m", 540, 540, 0, .4, 1400, 1400, .8, 1.5, "back.out(1.4)") + MOVE(f"{p}m", 540, 540, .4, d, 1400, 1400, 1.5, 1.6, "none", False) + SWAY(f"#{p}mm", 4, d, "0 0")
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · cruces y rosarios (el pecho del diablo en primer plano)
def s08():
    p = "s08"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 8, 1080, None, None, scr=.4) + glowc(p, 540, 1500, 520, "#ffd27a", .4, 4, "gl")
    s += MV(f"{p}a", danzante(f"{p}a", p, 0, 0, 1.0, "front", "calm", 1, None, 0))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -20) + BGYJS(p, d, False) + MOVE(f"{p}a", 540, 540, 0, d, 2000, 2060, 3.2, 3.3, "none") + PBREATH(f"{p}a", d, 8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · bailan al son de maracas y tambores
def s09():
    p = "s09"; d = DUR[p]
    hold, hjs = MAR(p, d)
    s = BG_YARE(p, "fiesta", 9, 1080, (900, 700, 56), (540, 1150, .8), scr=.5) + f'<g class="{p}-tb">' + tambor(150, 1880, 1.9) + '</g><g class="{p}-tb">' + tambor(930, 1890, 1.7) + '</g>'
    for k, (x, mi) in enumerate(((330, 0), (540, 1), (750, 2))): s += MV(f"{p}{'abc'[k]}", danzante(f"{p}{'abc'[k]}", p, 0, 0, 1.0, "front", "calm", 1, None, mi, hold=hold))
    s += notes(p, 540, 1220, 6, "nt", "#ffe9a8", 1.2)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + BGYJS(p, d) + hjs + FLOATUP(f".{p}-nt", .1, -380, 20, 2.4, .35, 10, (.6, 1.1))
    for k, (x, y, sc) in enumerate(((290, 1780, 1.4), (540, 1830, 1.55), (790, 1780, 1.4))):
        i = f"{p}{'abc'[k]}"; js += ARMSUP(i) + MOVE(i, x, x + (14 if k % 2 else -14), 0, d, y, y, sc, sc) + LEGS(i, d, .46, 12, k * .05, arms=(), bob=9)
    js += FT(f".{p}-tb", {"y": 0}, {"y": -10, "duration": .23, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .23))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · se llaman promeseros (un diablo camina hacia nosotros)
def s10():
    p = "s10"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 10, 1080, (170, 700, 56), (540, 1130, .78), scr=.5) + MV(f"{p}a", danzante(f"{p}a", p, 0, 0, 1.0, "front", "calm", 1, None, 0))
    html, css, jn = TITLE_ONE(p, "LOS PROMESEROS", 292, 112, "#f6f1de", T(p, 3, 2, -.1), d - .5)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + BGYJS(p, d) + MOVE(f"{p}a", 540, 540, 0, d, 1640, 1830, .95, 1.55, "power1.out") + LEGS(f"{p}a", d, .52, 16, 0, bob=8) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · cada uno le pidió un favor al Santísimo (reza arrodillado; la máscara a su lado)
def s11():
    p = "s11"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 11, 1080, None, None, scr=.5) + glowc(p, 540, 700, 420, "#ffd27a", .6, 5, "gl") + custodia(f"{p}c", 540, 700, .62, True, True, p)
    s += arrodillado(f"{p}a", p, 470, 1760, 1.55, 1, None, mask=None, bow=10) + mascara(f"{p}mk", 790, 1740, .42, 0, -1)
    html, css, jn = NOMBRE(p, "UN FAVOR", 292, 150, "#ffcf6e", T(p, 3, 8, -.15), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + BGYJS(p, d, False) + FT(f"#{p}c-rays", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 24, "duration": d, "ease": "none"}, 0) + FLK(f".{p}-gl", d, .7, 1.0, .14, 11)
    js += FT(f"#{p}c-w", {"opacity": 0, "y": -40}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out", "immediateRender": False}, .2) + FT(f"#{p}a-head", {"rotation": 10, "svgOrigin": "0 40"}, {"rotation": 4, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 12 · y baila para cumplir su promesa
def s12():
    p = "s12"; d = DUR[p]
    hold, hjs = MAR(p, d)
    s = BG_YARE(p, "fiesta", 12, 1080, (900, 700, 56), (540, 1130, .85), scr=.5) + MV(f"{p}a", danzante(f"{p}a", p, 0, 0, 1.0, "front", "calm", 1, None, 0, hold=hold)) + notes(p, 540, 1260, 6, "nt", "#ffe9a8", 1.2)
    html, css, jn = NOMBRE(p, "UNA PROMESA", 292, 130, "#ffcf6e", T(p, 3, 13, -.15), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + BGYJS(p, d) + hjs + ARMSUP(f"{p}a") + MOVE(f"{p}a", 520, 560, 0, d, 1790, 1790, 1.45, 1.5) + LEGS(f"{p}a", d, .46, 14, 0, arms=(), bob=10) + FLOATUP(f".{p}-nt", .1, -380, 20, 2.4, .35, 10, (.6, 1.1)) + jn
    return wrap(p, s, js, html, css)
