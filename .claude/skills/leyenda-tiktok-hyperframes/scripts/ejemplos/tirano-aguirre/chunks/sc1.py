# =========================================================== ESCENAS 1–13 · el gancho (la luz que camina sola), quién fue Lope de Aguirre, la expedición, la ira de Dios, la carta al rey
# ---------------------------------------------------------------- 1 · el llano de Barquisimeto y un caminante solo
def s01():
    p = "s01"; d = DUR[p]
    s = BG_LLANO(p, 1, 1240, (880, 790, 92)) + sendero(p, 1240, 560, 540, 14, 1300) + scrim(p, 780, 1120, .3)
    s += MV(f"{p}w", MANO(f"{p}w", p, 0, 0, 1.0, "calm", "back", "night"))
    html, css = TITLE2(p, "LOS LLANOS DE", "BARQUISIMETO", 292, 104, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.1, 0, -20, 0, 10) + LLJS(p, d) + MOVE(f"{p}w", 530, 548, 0, d, 1730, 1580, 1.55, 1.1) + LEGS(f"{p}w", d, .62, 18, 0, bob=6) + TIN(f"#{p}-t", .1, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · una luz que camina sola
def s02():
    p = "s02"; d = DUR[p]
    s = BG_LLANO(p, 2, 1240, (170, 700, 80)) + sendero(p, 1240, 620, 560, 14, 1300) + scrim(p, 780, 1120, .3)
    s += LUZ_SUELO(p, 650, 1296, 250, 36, "#9fd0ff", .3, "fz")
    s += MV(f"{p}f", fuego_fatuo(f"{p}f", p, 0, 0, 1.0, glow_r=250))
    s += MV(f"{p}w", MANO(f"{p}w", p, 0, 0, 1.0, "calm", "back", "night"))
    js = CAM(p, 1.0, 1.12, 0, -30, 0, 20) + LLJS(p, d) + PLACE(f"{p}w", 330, 1700, 1.5) + PBREATH(f"{p}w", d, 4, 1.5)
    js += MOVE(f"{p}f", 700, 610, 0, d, 1200, 1230, .5, .85, "none") + FFJS(f"{p}f", d, .7, 3) + FT(f"#{p}f-mv", {"opacity": 0}, {"opacity": 1, "duration": .5, "ease": "power1.out", "immediateRender": False}, T(p, 0, 8, -.35))
    js += FLK(f".{p}-fz", d, .6, 1.0, .15, 6) + FT(f".{p}-fz", {"opacity": 0}, {"opacity": .9, "duration": .6, "immediateRender": False}, T(p, 0, 8, -.3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 3 · NO LE GRITES
def s03():
    p = "s03"; d = DUR[p]
    s = BG_OSCURO(p, 3, 1250, 150) + glowc(p, 540, 1340, 520, "#6aa8ff", .22, 2, "gl") + LUZ_SUELO(p, 540, 1610, 420, 60, "#9fd0ff", .34, "fz")
    s += MV(f"{p}f", fuego_fatuo(f"{p}f", p, 0, 0, 1.0, eyes=True, glow_r=300))
    html, css = TITLE2(p, "NO LE", "GRITES", 292, 170, "#f6f1de", "#ff8a6a")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 20) + PLACE(f"{p}f", 540, 1340, 2.1) + FFJS(f"{p}f", d, .6, 5) + FLK(f".{p}-gl", d, .6, 1.0, .15, 5) + FLK(f".{p}-fz", d, .6, 1.0, .15, 7)
    js += FT(f"#{p}f-eyes", {"opacity": 0}, {"opacity": .9, "duration": .45, "ease": "power1.in", "immediateRender": False}, T(p, 0, 13, -.1)) + TIN(f"#{p}-t", T(p, 0, 12, -.2), d - .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · Lope de Aguirre, el Tirano (busto)
def s04():
    p = "s04"; d = DUR[p]
    s = defs(p, "llano") + sky(p, "llano") + stars(p, 4, 90, 900) + glowc(p, 540, 1180, 540, "#5a86c8", .22, 1, "gl")
    s += f'<defs><linearGradient id="{p}-bt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05070c" stop-opacity="0"/><stop offset="1" stop-color="#05070c"/></linearGradient></defs><rect y="1480" width="1080" height="440" fill="url(#{p}-bt)"/>'
    s += aguirre_busto(f"{p}b", p, 540, 1210, 1.32) + scrim(p, 780, 1120, .22)
    html = f'<div id="{p}-t"><span>LOPE DE</span><span class="b">AGUIRRE</span></div><div id="{p}-tg">EL TIRANO</div>'
    css = TITLE_CSS(f"#{p}-t", 292, 128, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#ffcf6e; }} ' + TITLE_CSS(f"#{p}-tg", 640, 78, "#ff6a5a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + FLK(f".{p}-gl", d, .7, 1.0, .16, 4) + TIN(f"#{p}-t", T(p, 1, 6, -.15), d - .5) + TIN(f"#{p}-tg", T(p, 1, 9, -.1), d - .5)
    js += FT(f"#{p}b-eyes", {"opacity": 0}, {"opacity": .85, "duration": .5, "ease": "power1.in", "immediateRender": False}, T(p, 1, 10, .0)) + SWAY(f"#{p}b", 0.8, d, "0 200", 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · un soldado español
def s05():
    p = "s05"; d = DUR[p]
    s = BG_HIST(p, 5, 1240, (850, 780, 84)) + scrim(p, 780, 1120, .5, "#1a0c14") + birds(p, 5, 5, 430, .8, "#1a1018")
    s += MV(f"{p}a", AGUIRRE(f"{p}a", p, 0, 0, 1.0, "front", "calm", "dusk"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + PLACE(f"{p}a", 520, 1690, 1.6) + PBREATH(f"{p}a", d, 4, 1.5) + BLINK(f"{p}a", [.8, 1.7]) + IDLE(f"{p}a", d, 1.2, 3.0) + FLOCK(p, .2, d, 5, "flock", -340, 1500, 30, .22)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 6 · 1561 (el año, sobre el mapa de Venezuela con Barquisimeto marcada)
def s06():
    p = "s06"; d = DUR[p]
    s = f'<defs><radialGradient id="{p}-pp" cx=".5" cy=".55" r=".85"><stop offset="0" stop-color="#4a3420"/><stop offset="1" stop-color="#120a05"/></radialGradient></defs><rect width="1080" height="1920" fill="url(#{p}-pp)"/>'
    ms, (px, py) = mapa_ve(p, 540, 1290, 66, (-69.32, 10.07), "mp", "#4a3220", "#e0b878")
    s += ms + scrim(p, 780, 1120, .25, "#120a05")
    html = f'<div id="{p}-t"><span>1561</span></div>'; css = TITLE_CSS(f"#{p}-t", 292, 300, "#f6e3b0") + f' #{p}-t {{ line-height:1.1; }}'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 10) + FT(f".{p}-pin", {"opacity": 0, "scale": .3, "svgOrigin": f"{px:.0f} {py:.0f}"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "back.out(2)", "immediateRender": False}, .25)
    js += RINGS_JS(p, px, py, .45, 3, .45, 1.5, 6, .85, "pr") + TIN(f"#{p}-t", .08, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · se alzó contra su propio rey
def s07():
    p = "s07"; d = DUR[p]
    s = defs(p, "tormenta") + sky(p, "tormenta") + stars(p, 7, 40, 700) + glowc(p, 540, 1100, 560, "#c4302b", .2, 1, "gl")
    s += retrato_rey(f"{p}k", 730, 720, 1.1)
    s += f'<rect y="1380" width="1080" height="540" fill="#05070c"/>' + glowc(p, 300, 1500, 300, "#c4302b", .18, 2, "g2")
    s += MV(f"{p}a", AGUIRRE(f"{p}a", p, 0, 0, 1.0, "back", "angry", "night"))
    rs, rj = RAYOS(p, [(T(p, 1, 18, -.05), 200, 260, 380, 900, 3), (T(p, 1, 21, -.05), 840, 240, 700, 760, 5)], "#ffd8c8", .45)
    js = CAM(p, 1.0, 1.1, 0, -10, 0, 10) + PLACE(f"{p}a", 300, 1740, 1.55) + PBREATH(f"{p}a", d, 4, 1.2) + FLK(f".{p}-gl", d, .6, 1.0, .14, 6)
    js += FT(f"#{p}a-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 152, "duration": .45, "ease": "power2.out", "immediateRender": False}, T(p, 1, 17, -.05))
    js += FT(f"#{p}k-cr", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": .35, "ease": "power2.in", "immediateRender": False}, T(p, 1, 21, -.02)) + SHAKE(p, T(p, 1, 21, -.02), 10, 6, .05) + rj
    return wrap(p, s + rs, js)

# ---------------------------------------------------------------- 8 · la expedición que buscaba El Dorado (bergantín en el río y la ciudad de oro en el aire)
def s08():
    p = "s08"; d = DUR[p]
    s = defs(p, "dusk") + sky(p, "dusk") + sun(p, 220, 760, 70) + f'<g class="{p}-far">' + hills(p, 1160, "#1a1620", 8, 40) + '</g>' + river(p, 1170, "#2a1e34", "#8a5a62", 220, 240)
    s += ciudad_oro(p, 800, 1010, .7, "cd", 1.0) + glowc(p, 800, 860, 300, "#ffd45a", .3, 2, "gc2") + canopy(p, "l", 11) + canopy(p, "r", 12, reach=360, drop=270) + scrim(p, 780, 1120, .45, "#1a0c14")
    s += MV(f"{p}b", barco(f"{p}b", p, 0, 0, 1.0, 1, "dusk"))
    nh, nc, nj = NOMBRE(p, "EL DORADO", 292, 140, "#ffd45a", T(p, 2, 6, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, -20, 0, 10) + SHIM(p) + MOVE(f"{p}b", 250, 560, 0, d, 1330, 1380, .85, 1.05) + SWAY(f"#{p}b-rk", 1.6, 2.4, "0 0") + SWAY(f"#{p}b-flag", 5, 1.0, "0 -300") + nj
    js += FT(f".{p}-cd", {"opacity": 0}, {"opacity": 1, "duration": .8, "ease": "power1.out", "immediateRender": False}, T(p, 2, 6, -.2)) + FT(f".{p}-gc2", {"opacity": 0}, {"opacity": 1, "duration": .9, "immediateRender": False}, T(p, 2, 6, -.2)) + FLK(f".{p}-gc2", d, .6, 1.0, .18, 9, T(p, 2, 6, .7))
    return wrap(p, s, js, nh, nc)

# ---------------------------------------------------------------- 9 · por el camino (la columna de soldados)
def s09():
    p = "s09"; d = DUR[p]
    s = BG_MONTE(p, 9, "monte", 1300, (160, 640, 70), 1.0, 70) + scrim(p, 780, 1120, .35, "#05080f")
    ids = []
    for k in range(4):
        i = f"{p}m{k}"; ids.append(i)
        s += MV(i, (AGUIRRE if k == 3 else conquistador)(i, p, 0, 0, 1.0, face="side", state="calm", tint="night") if k == 3 else conquistador(i, p, 0, 0, 1.0, 1, "night", "side", "calm"))
    js = CAM(p, 1.0, 1.08, 0, -10, 0, 10) + MONTEJS(p, d)
    for k, i in enumerate(ids):
        x0 = 40 - k * 235; x1 = 330 - k * 235
        js += MOVE(i, x0, x1, 0, d, 1640 + (k % 2) * 28, 1640 + (k % 2) * 28, 1.45, 1.45) + LEGS(i, d, .66, 20, 0, bob=5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · mató a quien dudó de él
def s10():
    p = "s10"; d = DUR[p]
    s = BG_MONTE(p, 10, "monte", 1300, None, 1.0, 40) + glowc(p, 180, 1300, 380, "#ff7a2a", .3, 3, "g1") + glowc(p, 920, 1320, 360, "#ff7a2a", .26, 4, "g2")
    s += scrim(p, 780, 1120, .4, "#05080f") + morrion(260, 1690, 1.0, -14, False, f"{p}-hm") + espada_suelo(910, 1700, 1.25, 6)
    s += MV(f"{p}a", AGUIRRE(f"{p}a", p, 0, 0, 1.0, "front", "angry", "night"))
    rf, rfj = RED_FLASH(p, T(p, 2, 13, -.05), .6, .42)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, 30) + MONTEJS(p, d) + PLACE(f"{p}a", 560, 1700, 1.75) + PBREATH(f"{p}a", d, 5, 1.1) + FLK(f".{p}-g1", d, .6, 1.0, .12, 2) + FLK(f".{p}-g2", d, .6, 1.0, .13, 4)
    js += FT(f".{p}-hm", {"rotation": -14, "svgOrigin": "260 1690"}, {"rotation": 26, "duration": .5, "ease": "bounce.out", "immediateRender": False}, T(p, 2, 13, .0)) + rfj + SHAKE(p, T(p, 2, 13, -.05), 12, 6, .05)
    return wrap(p, s + rf, js)

# ---------------------------------------------------------------- 11 · incluso a los suyos (los soldados lo miran con miedo)
def s11():
    p = "s11"; d = DUR[p]
    s = BG_MONTE(p, 11, "monte", 1300, None, 1.0, 40) + glowc(p, 540, 1360, 620, "#ff7a2a", .22, 3, "g1") + scrim(p, 780, 1120, .4, "#05080f")
    for k, (x, sc) in enumerate(((210, 1.25), (540, 1.4), (870, 1.25))):
        s += MV(f"{p}s{k}", conquistador(f"{p}s{k}", p, 0, 0, 1.0, 1, "night", "front", "scared"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + MONTEJS(p, d) + FLK(f".{p}-g1", d, .6, 1.0, .12, 3)
    for k, (x, y, sc) in enumerate(((210, 1700, 1.25), (540, 1730, 1.4), (870, 1700, 1.25))):
        js += PLACE(f"{p}s{k}", x, y, sc) + PBREATH(f"{p}s{k}", d, 3, .5 + k * .06) + BLINK(f"{p}s{k}", [.5 + k * .2, 1.4]) + SWING(f"#{p}s{k}-head", -2, 2, .09, d, k * .03, "0 40", "none")
    return wrap(p, s, js)

# ---------------------------------------------------------------- 12 · «la ira de Dios»
def s12():
    p = "s12"; d = DUR[p]
    s = defs(p, "tormenta") + sky(p, "tormenta") + glowc(p, 540, 1200, 620, "#c4302b", .2, 1, "gl") + f'<g class="{p}-far">' + hills(p, 1380, "#05070c", 4, 40) + '</g>'
    s += f'<rect y="1370" width="1080" height="550" fill="#05070c"/>' + scrim(p, 780, 1120, .35, "#05070c")
    s += MV(f"{p}a", AGUIRRE(f"{p}a", p, 0, 0, 1.0, "back", "angry", "night"))
    rs, rj = RAYOS(p, [(T(p, 3, 3, -.05), 160, 280, 360, 1000, 3), (T(p, 3, 6, -.05), 920, 260, 760, 980, 8)], "#ffd8c8", .5)
    html, css = TITLE2(p, "LA IRA", "DE DIOS", 292, 160, "#f6f1de", "#ff6a4a")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 20) + PLACE(f"{p}a", 540, 1790, 1.7) + PBREATH(f"{p}a", d, 4, 1.2) + FLK(f".{p}-gl", d, .6, 1.0, .14, 8) + rj + TIN(f"#{p}-t", T(p, 3, 3, -.15), d - .5)
    js += FT(f"#{p}a-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 154, "duration": .5, "ease": "power2.out", "immediateRender": False}, T(p, 3, 4, -.2)) + SHAKE(p, T(p, 3, 3, -.05), 10, 6, .05)
    return wrap(p, s + rs, js, html, css)

# ---------------------------------------------------------------- 13 · le escribió al rey Felipe que ya no lo obedecía
def s13():
    p = "s13"; d = DUR[p]
    s = f'<defs><linearGradient id="{p}-wl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c1008"/><stop offset="1" stop-color="#0c0603"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#{p}-wl)"/>'
    s += glowc(p, 850, 1200, 520, "#ffb347", .34, 1, "gl") + retrato_rey(f"{p}k", 300, 640, .55) + f'<rect y="1090" width="1080" height="830" fill="#2a1a10"/><rect y="1090" width="1080" height="10" fill="#4a2e1c"/>'
    s += glowc(p, 850, 1200, 400, "#ffb347", .2, 2, "g2") + pliego(p, 520, 1450, 520, 600, 8, "ln", -3, 2) + vela(p, 880, 1250, 1.4, f"{p}-fl")
    s += sello_cera(690, 1650, 1.0, f"{p}-sl") + pluma(f"{p}-pl", 400, 1250, 1.0, 20) + scrim(p, 780, 1120, .3, "#0c0603")
    t0 = T(p, 3, 8, -.1)
    js = CAM(p, 1.0, 1.1, 0, -20, 0, -10) + FLK(f"#{p}-fl", d, .7, 1.0, .1, 5) + FLK(f".{p}-gl", d, .6, 1.0, .13, 3) + FLK(f".{p}-g2", d, .6, 1.0, .12, 7)
    js += FT(f".{p}-ln", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": .3, "ease": "none", "stagger": .27, "immediateRender": False}, t0)
    js += FT(f".{p}-pl", {"x": 0, "y": 0}, {"x": 150, "y": 120, "duration": 2.1, "ease": "none", "immediateRender": False}, t0) + SWING(f".{p}-pl", -3, 6, .12, 2.1, t0, "400 1250", "none") + TO(f".{p}-pl", {"opacity": 0, "duration": .3}, round(t0 + 2.2, 3))
    js += FT(f".{p}-sl", {"opacity": 0, "scale": 2.2, "svgOrigin": "690 1650"}, {"opacity": 1, "scale": 1, "duration": .22, "ease": "power4.in", "immediateRender": False}, T(p, 3, 15, -.1)) + SHAKE(p, T(p, 3, 15, .1), 12, 5, .05)
    js += FT(f"#{p}k-cr", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": .3, "ease": "power2.in", "immediateRender": False}, T(p, 3, 16, .1))
    return wrap(p, s, js)
