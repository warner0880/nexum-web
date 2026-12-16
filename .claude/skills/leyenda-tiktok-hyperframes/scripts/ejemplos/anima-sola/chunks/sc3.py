# =========================================================== ESCENAS 25–37 · cadenas, lamento, «algo peor» · MINIHISTORIA: la viuda de Miranda (luz ámbar)
# ---------------------------------------------------------------- 25 · se oye arrastrar cadenas
def s25():
    p = "s25"; d = DUR[p]
    s = defs(p, "dark") + cuarto(p, "#1c120e", "#0c0705", "#0a0f22", (780, 440, 220, 300)) + glowc(p, 120, 1560, 480, "#ff7a2a", .32, 0, "gl")
    s += cadena_suelo(p, -420, 1540, 1500, 1610, 30, 34, 19, 9, 64)
    k1, j1 = CHISPAS(p, 300, 1590, .35, 7, 200, "spa", .6, 3); k2, j2 = CHISPAS(p, 380, 1600, 1.25, 7, 200, "spb", .6, 8)
    s += k1 + k2 + DARK(.2)
    html, css, jn = NOMBRE(p, "ARRASTRAR CADENAS", 292, 98, "#ffb070", .55, d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + FT(f".{p}-chain", {"x": 260, "y": 0}, {"x": -260, "y": 6, "duration": d, "ease": "none"}, 0) + SHAKE(p, .35, 7, 6, .05) + SHAKE(p, 1.25, 7, 6, .05) + FLK(f".{p}-gl", d, .5, 1.0, .18, 3) + j1 + j2 + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · un lamento de mujer que se acerca
def s26():
    p = "s26"; d = DUR[p]
    w1, j1 = WAVES(p, 540, 1280, .2, 4, 1, "wvR", "#ffb070", 6, .6, 2.2, 6, .6, 60, 60); w2, j2 = WAVES(p, 540, 1280, .2, 4, -1, "wvL", "#ffb070", 6, .6, 2.2, 6, .6, 60, 60)
    s = defs(p, "dark") + cuarto(p, "#1c120e", "#0c0705", "#0a0f22", (780, 440, 220, 300)) + glowc(p, 540, 1200, 460, "#ff6a2a", .5, 0, "gl")
    s += '<rect x="372" y="700" width="336" height="740" rx="10" fill="#2a1810"/><rect x="392" y="720" width="296" height="720" fill="#150806"/>' + glowc(p, 540, 1260, 260, "#ff8a30", .7, 1, "dg")
    s += MV("a1", anima("a1", p, 0, 0, 1.0, 1, "front", None, True, True, True, True, True, 360, False)) + w1 + w2 + DARK(.15)
    html, css, jn = NOMBRE(p, "LAMENTO DE MUJER", 292, 100, "#ffb070", .55, None)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + MOVE("a1", 540, 540, .05, d, 1440, 1790, .42, 1.45, "power2.in") + AFL("a1", d) + AGLOW("a1", d) + GLOW("a1", d, .6, .2) + FLK(f".{p}-gl", d, .5, 1.0, .15, 5) + j1 + j2 + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · dicen que no te mata
def s27():
    p = "s27"; d = DUR[p]
    s = defs(p, "dark") + cuarto(p, "#1c120e", "#0c0705", "#0a0f22", (780, 440, 220, 300)) + glowc(p, 540, 1000, 600, "#ff6a2a", .38, 0, "gl")
    s += anima("a1", p, 540, 1480, 1.9, 1, "front", None, True, True, True, True, True, 460, False) + man("m1", p, 540, 1740, 1.7, "front", "scared", None, True, "#8a7a5a", "#2a2018") + DARK(.18)
    html, css, jn = NOMBRE(p, "NO TE MATA", 292, 150, "#ffb070", max(.15, T(p, 9, 2, -.1)), d - .5)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -40) + AFL("a1", d) + AIDLE("a1", d) + AGLOW("a1", d) + GLOW("a1", d, .6, .2) + IDLE("m1", d, 2.2, 1.0) + BLINK("m1", [.8, 1.6]) + PBREATH("m1", d, 4, .8) + FLK(f".{p}-gl", d, .5, 1.0, .16, 7) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · hace algo peor
def s28():
    p = "s28"; d = DUR[p]
    s = BG_VOID(p, 28, 10, 1060, 1800, "dark", "#030104", "#120406") + ojos_fuego(p, 540, 760, 1.35, 270, "oj")
    html, css, jn = NOMBRE(p, "ALGO PEOR", 292, 150, "#ff8a50", .1, d - .5)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, 0) + jn + FT(f".{p}-ojp", {"scale": 1, "svgOrigin": "0 0"}, {"scale": 1.25, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0) + FT(f".{p}-oj", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power2.out"}, .05) + EMBERS(p, d, "emb", 300, 2.0, 40)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · te deja tan solo como ella
def s29():
    p = "s29"; d = DUR[p]
    s = BG_VOID(p, 29, 10, 1060, 1800, "dark", "#040208", "#12060a") + glowc(p, 790, 1450, 380, "#ff7a2a", .3, 0, "gl") + glowc(p, 290, 1500, 340, "#9fb4d8", .22, 1, "gm")
    s += f'<g id="{p}-gh">' + anima("a1", p, 790, 1640, 1.1, 1, "front", None, False, False, True, True, True, 360, True) + '</g>'
    s += man("m1", p, 290, 1700, 1.5, "front", "sad", None, True, "#8a7a5a", "#2a2018")
    html, css, jn = NOMBRE(p, "TAN SOLO", 292, 160, "#cfd9ee", max(.2, T(p, 9, 10, -.1)), None)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + AFL("a1", d) + AIDLE("a1", d) + IDLE("m1", d, 1.8, 2.4) + PBREATH("m1", d, 3, 1.1) + BLINK("m1", [.9, 2.0]) + jn + FLK(f".{p}-gl", d, .5, 1.0, .16, 9)
    js += FT(f"#{p}-gh", {"opacity": 1}, {"opacity": .18, "duration": d * .85, "ease": "sine.inOut"}, .3) + EMBERS(p, d, "emb", 260, 2.4, 30)
    return wrap(p, s, js, html, css)

# =============================================================== MINIHISTORIA (luz ámbar)
# ---------------------------------------------------------------- 30 · tarjeta MINIHISTORIA
def s30():
    p = "s30"; d = DUR[p]
    s = BG_AMB(p, 30, (900, 760, 70), horizon=1250) + DARK(.18) + glowc(p, 540, 1300, 420, "#ffcf7a", .5, 1, "gl")
    s += RINGS_SVG(p, 540, 1380, 3, "#ffe0a0", "ring", 3) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LLJS(p, d) + FIRE(p, 10, d) + RINGS_JS(p, 540, 1380, .15, 3, .3, 1.0, 5, .5, "ring", 1.8)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "power2.out"}, .08)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .35, "ease": "back.out(1.5)"}, .04) + TO(f"#{p}-title", {"opacity": 0, "duration": .2}, round(d - .22, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · una viuda de un pueblo de Miranda
def s31():
    p = "s31"; d = DUR[p]
    s = BG_AMB(p, 31, (880, 800, 70), palms=((100, .9), (990, 1.0), (330, .45)), horizon=1260) + finca("fz", p, 700, 1480, 1.25, True, "#e4d4b2", "#7a3a22", "#4a6480", "#4a2e1c", 3, "#ffb347")
    s += VIUDA("v1", p, 250, 1740, 1.6, "side", "sad", "amber")
    html, css, jn = NOMBRE(p, "MIRANDA", 292, 150, "#ffd27a", max(.55, T(p, 10, 8, -.1)), None)
    js = CAM(p, 1.0, 1.14, 0, -20, 0, -30) + LLJS(p, d) + FIRE(p, 10, d) + IDLE("v1", d, 1.6, 2.6) + PBREATH("v1", d, 3) + BLINK("v1", [1.0, 2.0]) + jn + FLK("#fz-in", d, .5, 1.0, .15, 4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 32 · iba a perder su casa por una deuda
def s32():
    p = "s32"; d = DUR[p]
    s = BG_VOID(p, 32, 8, 1060, 1800, "amber", "#1a0c08", "#2a140a") + glowc(p, 540, 760, 620, "#ffb347", .4, 0, "gl")
    s += papel_deuda("pd", 540, 720, 1.4, -4) + VIUDA("v1", p, 540, 1760, 1.5, "front", "scared", "amber")
    t = round(max(.3, T(p, 10, 15, -.25)), 3)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + IDLE("v1", d, 2.0, 1.2) + PBREATH("v1", d, 3, .8) + BLINK("v1", [.9, 1.9]) + FLK(f".{p}-gl", d, .55, 1.0, .16, 6)
    js += FT("#pd-st", {"opacity": 0, "scale": 2.6, "svgOrigin": "20 80"}, {"opacity": 1, "scale": 1, "duration": .22, "ease": "power3.in", "immediateRender": False}, t) + SHAKE(p, t + .2, 10, 5, .05)
    js += FT("#pd", {"y": -300, "opacity": 0, "rotation": -10, "svgOrigin": "0 0"}, {"y": 0, "opacity": 1, "rotation": 0, "duration": .5, "ease": "back.out(1.4)", "immediateRender": False}, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 33 · le encendió una vela al ánima
def s33():
    p = "s33"; d = DUR[p]
    s = defs(p, "amber") + cuarto(p, "#4a2e1c", "#2a1a10", "#1a1430", (780, 460, 220, 300)) + glowc(p, 700, 1380, 500, "#ffb347", .3, 0, "gl")
    s += ALTAR(p, 700, 1560, 1.15, False, ("al1", "al2", "al3")) + VIUDA("v1", p, 280, 1720, 1.7, "side", "sad", "amber") + WARM(.1)
    t = round(max(.4, T(p, 11, 1, -.1)), 3)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + FLK(f".{p}-gl", d, .5, 1.0, .18, 3) + IDLE("v1", d, 1.6, 2.2) + PBREATH("v1", d, 3, 1.0) + BLINK("v1", [1.0, 2.0]) + ARMS("v1", 8, -70)
    js += SET("#al2-fl", {"opacity": 0}, 0) + SET("#al2-lg", {"opacity": 0}, 0) + CON("al2", t, 70, 1.0) + CFLICK("al2", d, 70, 5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · «Ayúdame,
def s34():
    p = "s34"; d = DUR[p]
    s = BG_VOID(p, 34, 8, 1060, 1800, "amber", "#1a0c08", "#2a140a") + glowc(p, 540, 1500, 560, "#ffb347", .5, 0, "gl")
    s += VIUDA("v1", p, 540, 1860, 2.2, "front", "sad", "amber") + candela("c1", p, 540, 1900, 1.8, True, 80, "#efe3c0", True, 240)
    html, css, jn = NOMBRE(p, "AYÚDAME", 292, 170, "#ffd27a", .12, d - .5)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + IDLE("v1", d, 1.4, 1.8) + PBREATH("v1", d, 3, 1.0) + BLINK("v1", [.9]) + CFLICK("c1", d, 80, 5) + FLK(f".{p}-gl", d, .55, 1.0, .16, 8) + jn + EMBERS(p, d, "emb", 280, 2.2, 30)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · y cada lunes te enciendo otra
def s35():
    p = "s35"; d = DUR[p]
    s = BG_VOID(p, 35, 8, 1060, 1800, "amber", "#1a0c08", "#2a140a") + glowc(p, 540, 1380, 560, "#ffb347", .3, 0, "gl")
    s += calendario("cl", 540, 640, 1.1, (0, 0))
    s += f'<g transform="translate(540,640) scale(1.1)">' + "".join(f'<circle class="{p}-ci2" cx="-174" cy="{-78 + r * 74}" r="31" fill="none" stroke="#d3261a" stroke-width="7" stroke-linecap="round" stroke-dasharray="196" stroke-dashoffset="196" transform="rotate(-90 -174 {-78 + r * 74})"/>' for r in range(1, 5)) + '</g>'
    s += "".join(candela(f"c{k + 1}", p, 300 + k * 160, 1680, 1.0, True, 70, "#efe3c0", True, 170) for k in range(4))
    t0 = round(max(.3, T(p, 11, 9, -.1)), 3)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + FLK(f".{p}-gl", d, .55, 1.0, .16, 8)
    js += FT(f".{p}-ci2", {"strokeDashoffset": 196}, {"strokeDashoffset": 0, "duration": .32, "ease": "power2.out", "stagger": .18, "immediateRender": False}, t0)
    for k in range(4): js += SET(f"#c{k + 1}-fl", {"opacity": 0}, 0) + SET(f"#c{k + 1}-lg", {"opacity": 0}, 0) + CON(f"c{k + 1}", t0 + .25 + k * .3, 70) + CFLICK(f"c{k + 1}", d, 70, 3 + k)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · la deuda desapareció
def s36():
    p = "s36"; d = DUR[p]
    s = BG_VOID(p, 36, 12, 1060, 1800, "amber", "#1a0c08", "#2a140a") + glowc(p, 540, 790, 640, "#ffb347", .45, 0, "gl") + papel_deuda("pd", 540, 790, 1.15, -3)
    ks, kj = CHISPAS(p, 540, 880, T(p, 12, 2, -.1), 12, 360, "sp", 1.0, 4, "#ffd27a")
    s += ks + f'<rect id="{p}-fl" width="1080" height="1920" fill="#ffd27a" opacity="0"/>'
    html, css, jn = NOMBRE(p, "DESAPARECIÓ", 292, 130, "#ffd27a", max(.3, T(p, 12, 2, -.2)), d - .45)
    t = round(max(.5, T(p, 12, 2, -.1)), 3)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + FLK(f".{p}-gl", d, .55, 1.0, .16, 9) + jn + kj + EMBERS(p, d, "emb", 300, 2.0, 30)
    js += TO("#pd", {"opacity": 0, "y": -60, "scale": .7, "rotation": 8, "svgOrigin": "0 0", "duration": .8, "ease": "power2.in"}, t) + FT(f"#{p}-fl", {"opacity": 0}, {"opacity": .35, "duration": .12, "yoyo": True, "repeat": 1, "immediateRender": False}, t)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 37 · y ella cumplió… tres años
def s37():
    p = "s37"; d = DUR[p]
    s = BG_VOID(p, 37, 8, 1060, 1800, "amber", "#1a0c08", "#2a140a") + glowc(p, 540, 1500, 700, "#ffb347", .4, 0, "gl")
    for r in range(3):
        for k in range(5): s += f'<g class="{p}-cd">' + candela(f"q{r}{k}", p, 140 + k * 200 + (r % 2) * 40, 1260 + r * 190, 1.0 - r * .0, True, 70, "#efe3c0", True, 170) + '</g>'
    html, css, jn = NOMBRE(p, "TRES AÑOS", 292, 170, "#ffd27a", max(.3, T(p, 12, 6, -.35)), None)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + FLK(f".{p}-gl", d, .55, 1.0, .16, 10) + jn
    js += FT(f".{p}-cd", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0, "duration": .3, "ease": "power2.out", "stagger": .1, "immediateRender": False}, .15)
    for r in range(3):
        for k in range(5): js += CFLICK(f"q{r}{k}", d, 70, 2 + r * 5 + k)
    return wrap(p, s, js, html, css)
