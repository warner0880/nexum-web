# =========================================================== ESCENAS 23–32 · postrados, el bien y el mal, de frente al Santísimo, UNESCO y el inicio de la minihistoria
# ---------------------------------------------------------------- 23 · se postran boca abajo (vista desde arriba, el sacerdote bendice)
def s23():
    p = "s23"; d = DUR[p]
    s = adoquines(p, -40, -40, 1120, 1960, 84, 23) + cenit_diablos(p, 540, 1380, 4, 3, 230, 250, 23, "cz")
    s += (f'<g transform="translate(540,610)"><ellipse cy="14" rx="132" ry="110" fill="#000" opacity=".22"/><ellipse rx="120" ry="102" fill="#e8c25a" stroke="#b5873a" stroke-width="6"/>'
          f'<path d="M-118 4 Q0 70 118 4" stroke="#fff3c0" stroke-width="7" fill="none" stroke-dasharray="3 11" stroke-linecap="round"/><path d="M0 -102 L0 -30 M0 30 L0 102" stroke="#b5873a" stroke-width="8"/>'
          f'<rect x="-92" y="28" width="30" height="96" rx="15" fill="#f6f1e6" transform="rotate(14 -77 28)"/><rect x="62" y="28" width="30" height="96" rx="15" fill="#f6f1e6" transform="rotate(-14 77 28)"/>'
          f'<circle r="42" fill="#e0ddd6"/><ellipse cx="0" cy="12" rx="22" ry="16" fill="#d9b18f"/></g>')
    s += glowc(p, 540, 805, 340, "#ffd27a", .6, 12, "gl") + custodia(f"{p}c", 540, 805, .42, True, True, p) + RINGS_SVG(p, 540, 805, 3, "#ffe0a0", "ring", 3)
    js = CAM(p, 1.14, 1.0, 0, 0, 0, 0) + FT(f"#{p}c-rays", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 30, "duration": d, "ease": "none"}, 0) + FLK(f".{p}-gl", d, .7, 1.0, .14, 23) + RINGS_JS(p, 540, 805, .2, 3, .8, 2.6, 7, .6, "ring")
    js += FT(f".{p}-cz", {"opacity": 0, "y": -40, "scale": .9}, {"opacity": 1, "y": 0, "scale": 1, "duration": .45, "ease": "power2.out", "stagger": .16, "immediateRender": False}, .25)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 24 · el bien venciendo al mal (la luz de la custodia inclina la máscara)
def s24():
    p = "s24"; d = DUR[p]
    s = defs(p, "dusk") + sky(p, "dusk") + rays(p, 540, 1160, 9, "#fff3c9", .18, 80, 1800) + glowc(p, 540, 1160, 760, "#ffd27a", .6, 11, "gl")
    s += custodia(f"{p}c", 540, 1160, 1.5, True, True, p) + MV(f"{p}m", mascara(f"{p}mm", 0, 0, 1.0, 0)) + scrim(p, 740, 1130, .4, "#201028")
    html, css = TITLE2(p, "EL BIEN", "VENCE AL MAL", 292, 118, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + FT(f"#{p}c-rays", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 36, "duration": d, "ease": "none"}, 0) + FLK(f".{p}-gl", d, .7, 1.0, .14, 24)
    js += MOVE(f"{p}m", 540, 540, 0, d, 1620, 1740, .9, .75, "power1.inOut") + FT(f"#{p}mm", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -16, "duration": d, "ease": "power1.inOut"}, 0) + TIN(f"#{p}-t", T(p, 7, 12, -.2), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 25 · siempre de frente al Santísimo (de espaldas a nosotros)
def s25():
    p = "s25"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 25, 1080, (170, 700, 56), (540, 1140, .78), scr=.5) + glowc(p, 540, 1000, 300, "#ffd27a", .5, 13, "gl")
    s += diablos_fila(p, 1320, 8, 25, .6, "dza", -10, 1090, .1, False, "up", True, 8) + diablos_fila(p, 1500, 6, 26, .86, "dzb", 0, 1080, .1, False, "up", True, 10) + diablos_fila(p, 1790, 4, 27, 1.15, "dzc", 30, 1050, .08, False, "up", True, 12)
    html, css = TITLE2(p, "DE FRENTE", "AL SANTÍSIMO", 292, 112, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + BGYJS(p, d) + DZJS(p, d, "dza", 10, .3) + DZJS(p, d, "dzb", 12, .34, .05) + DZJS(p, d, "dzc", 14, .38, .1) + FLK(f".{p}-gl", d, .6, 1.0, .14, 25) + TIN(f"#{p}-t", T(p, 8, 3, -.2), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · darle la espalda a la gente (la espalda del diablo en primer plano)
def s26():
    p = "s26"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 26, 1080, (900, 700, 56), (540, 1150, .78), scr=.5) + glowc(p, 540, 1000, 300, "#ffd27a", .5, 14, "gl") + MV(f"{p}a", danzante(f"{p}a", p, 0, 0, 1.0, "back", "calm", 1, None, 0))
    html, css = TITLE2(p, "LA ESPALDA", "A LA GENTE", 292, 112, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + BGYJS(p, d, False) + MOVE(f"{p}a", 540, 540, 0, d, 1960, 1990, 2.1, 2.2, "none") + PBREATH(f"{p}a", d, 8) + FLK(f".{p}-gl", d, .6, 1.0, .14, 26) + TIN(f"#{p}-t", T(p, 8, 10, -.2), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · en 2012, la UNESCO reconoció… (el documento con su sello)
def s27():
    p = "s27"; d = DUR[p]
    s = defs(p, "tarde") + sky(p, "tarde") + rays(p, 540, 1500, 9, "#fff3c9", .16, 80, 1800) + glowc(p, 540, 1500, 700, "#ffd27a", .45, 15, "gl")
    s += pliego(p, 540, 1470, 560, 700, 7, "ln", -2, 27) + mascara(f"{p}pm", 540, 1290, .2, 0)
    s += (f'<g class="{p}-seal" transform="translate(730,1690)"><path d="M-40 40 L-70 150 L-30 124 L0 160 L20 40Z" fill="#c8201a"/><path d="M40 40 L70 150 L30 124 L0 160 L-20 40Z" fill="#a8180f"/><circle r="84" fill="#f2c14e" stroke="#b5873a" stroke-width="8"/>'
          f'<circle r="64" fill="none" stroke="#fff3c0" stroke-width="5" stroke-dasharray="2 10" stroke-linecap="round"/><path d="M0 -44 L13 -14 L46 -12 L20 8 L29 40 L0 22 L-29 40 L-20 8 L-46 -12 L-13 -14Z" fill="#fff3c0"/></g>')
    html, css = TITLE2(p, "UNESCO", "2012", 292, 150, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + FLK(f".{p}-gl", d, .7, 1.0, .14, 27) + TIN(f"#{p}-t", T(p, 9, 1, -.1), d - .5)
    js += FT(f".{p}-ln", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": .5, "ease": "power1.inOut", "stagger": .18, "immediateRender": False}, .3)
    js += FT(f".{p}-seal", {"opacity": 0, "scale": 1.7, "svgOrigin": "730 1690"}, {"opacity": 1, "scale": 1, "duration": .35, "ease": "back.out(1.6)", "immediateRender": False}, round(min(d - 1.0, 1.7), 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · … como patrimonio de la humanidad (el globo y las máscaras que lo rodean)
def s28():
    p = "s28"; d = DUR[p]
    s = defs(p, "night") + sky(p, "night") + stars(p, 28, 70, 900) + glowc(p, 540, 1440, 700, "#ffd27a", .3, 16, "gl") + globo_patrimonio(p, 540, 1440, 230)
    s += f'<g class="{p}-orb">' + "".join(mascara(f"{p}om{k}", 540 + 345 * math.cos(math.radians(k * 120 - 90)), 1440 + 345 * math.sin(math.radians(k * 120 - 90)), .3, k) for k in range(3)) + '</g>'
    html, css = TITLE2(p, "PATRIMONIO", "DE LA HUMANIDAD", 292, 100, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + FLK(f".{p}-gl", d, .7, 1.0, .14, 28) + FT(f".{p}-orb", {"rotation": 0, "svgOrigin": "540 1440"}, {"rotation": 60, "duration": d, "ease": "power1.inOut"}, 0) + TIN(f"#{p}-t", T(p, 9, 12, -.2), d - .5)
    js += FT(f".{p}-gp", {"opacity": 0, "scale": .8, "svgOrigin": "540 1440"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "back.out(1.4)", "immediateRender": False}, .1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · MINIHISTORIA (tarjeta ámbar)
def s29():
    p = "s29"; d = DUR[p]
    s = BG_YARE(p, "amber", 29, 1080, None, (540, 1150, .8), scr=.3) + glowc(p, 540, 1300, 460, "#ffcf7a", .5, 1, "gl") + MV(f"{p}a", danzante(f"{p}a", p, 0, 0, 1.0, "front", "calm", 1, "amber", 0))
    s += BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + BGYJS(p, d, True, 3) + MOVE(f"{p}a", 200, 420, 0, d, 1790, 1790, 1.1, 1.1) + LEGS(f"{p}a", d, .52, 14, 0, bob=8) + FLK(f".{p}-gl", d, .6, 1.0, .14, 29)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · un niño que les temía a los diablos (se asoma tras la esquina de la casa)
def s30():
    p = "s30"; d = DUR[p]
    s = BG_YARE(p, "amber", 30, 1080, None, None, scr=.3) + diablos_fila(p, 1500, 5, 30, .85, "dz", 360, 1100, .1, False, "up", False, 10)
    s += NINO(f"{p}n", p, 330, 1790, 1.8, "amber", "scared")
    s += (f'<rect x="-20" y="760" width="300" height="1200" fill="#5a3a22"/><rect x="250" y="760" width="30" height="1200" fill="#3a2412"/><rect x="-20" y="1450" width="300" height="500" fill="#4a2e1a"/>'
          + _tile(-60, 760, 300, 700, "#7a3a22", "#3a1a10", 5) + f'<rect x="40" y="960" width="130" height="170" fill="#ffcf7a" opacity=".85"/><rect x="40" y="960" width="130" height="170" fill="none" stroke="#2a1a10" stroke-width="10"/><path d="M105 960 L105 1130 M40 1045 L170 1045" stroke="#2a1a10" stroke-width="8"/>')
    html, css, jn = NOMBRE(p, "LES TEMÍA", 292, 130, "#ffcf6e", T(p, 10, 7, -.15), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + BGYJS(p, d, True, 3) + DZJS(p, d, "dz", 10, .34) + FT(f"#{p}n-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 6, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + BLINK(f"{p}n", [1.0, 2.2]) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · siguió a su padre (de espaldas, hacia las máscaras)
def s31():
    p = "s31"; d = DUR[p]
    s = BG_YARE(p, "amber", 31, 1080, None, (540, 1150, .8), scr=.3) + diablos_fila(p, 1390, 7, 31, .7, "dz", 0, 1080, .1, False, "up", False, 8)
    s += MV(f"{p}f", PADRE(f"{p}f", p, 0, 0, 1.0, "back", "calm", "amber")) + MV(f"{p}n", NINO(f"{p}n", p, 0, 0, 1.0, "amber", "calm", 1, "back"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + BGYJS(p, d, True, 3) + DZJS(p, d, "dz", 10, .34) + MOVE(f"{p}f", 430, 540, 0, d, 1880, 1640, 1.35, .95, "power1.out") + LEGS(f"{p}f", d, .55, 14, 0, bob=6) + MOVE(f"{p}n", 560, 620, 0, d, 1920, 1680, 1.3, .9, "power1.out") + LEGS(f"{p}n", d, .45, 14, .1, bob=5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 32 · y lo perdió entre las máscaras rojas
def s32():
    p = "s32"; d = DUR[p]
    s = BG_YARE(p, "amber", 32, 1080, None, None, scr=.3) + NINO(f"{p}n", p, 540, 1800, 1.7, "amber", "scared")
    for k, (x, mi) in enumerate(((100, 0), (300, 1), (790, 2), (980, 3))): s += MV(f"{p}d{k}", danzante(f"{p}d{k}", p, 0, 0, 1.0, "front", "calm", 1, "amber", mi))
    html, css = TITLE2(p, "ENTRE LAS", "MÁSCARAS ROJAS", 292, 104, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + BGYJS(p, d, True, 3) + FT(f"#{p}n-head", {"rotation": -10, "svgOrigin": "0 40"}, {"rotation": 10, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + TIN(f"#{p}-t", T(p, 10, 19, -.3), d - .5)
    for k, (x, y) in enumerate(((100, 1990), (300, 1960), (790, 1960), (980, 1990))): js += MOVE(f"{p}d{k}", x, x + (10 if k % 2 else -10), 0, d, y, y, 1.9, 1.9) + LEGS(f"{p}d{k}", d, .5 + k * .02, 8, k * .07, arms=("aL", "aR"), bob=8)
    return wrap(p, s, js, html, css)
