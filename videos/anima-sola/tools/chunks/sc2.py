# =========================================================== ESCENAS 13–24 · Sola, los desesperados, el trato, si le fallas
# ---------------------------------------------------------------- 13 · por eso la llaman Sola
def s13():
    p = "s13"; d = DUR[p]
    s = BG_VOID(p, 13, 10, 1060, 1800) + glowc(p, 540, 1480, 480, "#ff7a2a", .35, 0, "gl")
    s += anima("a1", p, 540, 1700, .85, 1, "front", None, True, True, True, True, True, 320, False)
    html, css, jn = NOMBRE(p, "SOLA", 300, 280, "#ffcf6e", max(.45, T(p, 3, 13, -.4)), None)
    js = CAM(p, 1.34, 1.0, 0, 0, 0, 0, "power1.out") + AFL("a1", d) + AIDLE("a1", d) + AGLOW("a1", d) + PULSE(f".{p}-gl", d, .5, .8) + EMBERS(p, d, "emb", 300, 2.2, 40) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · a ella acuden los desesperados
def s14():
    p = "s14"; d = DUR[p]
    s = BG_LLANO(p, 14, 1230, (180, 780, 70), palms=((1000, 1.0), (300, .5), (700, .4)), stars_n=100) + glowc(p, 760, 1230, 760, "#ff6a2a", .5, 0, "hz")
    s += peregrinos(p, 1700, 6, 5, 2.0, "#08080f", "#ff9a3a", "pl", -30, 1110, .15, 1, False)
    html, css, jn = NOMBRE(p, "LOS DESESPERADOS", 292, 100, "#ffcf9a", .5, d - .5)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + LLJS(p, d) + PEREGJS(p, d, "pl", 1.3, 1.0, 7) + PULSE(f".{p}-hz", d, .6, .8) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 15 · sin dinero, ni amor
def s15():
    p = "s15"; d = DUR[p]
    s = BG_VOID(p, 15, 8, 1060, 1800, "dark", "#050309", "#160a0c") + glowc(p, 540, 1380, 560, "#ff8a40", .28, 0, "gl")
    s += bolsa_monedas(300, 1480, 3.0, 0) + corazon(790, 1330, 3.6, "#e84a66", None, 0)
    s += "".join(moneda(300 + (k - 1) * 40, 1400, 1.6, k * 20, f"{p}-cn") for k in range(3))
    s += ('<g transform="translate(300,1400)"><path class="%s-x1" pathLength="100" d="M-110 -110 L110 110" stroke="#d3261a" stroke-width="26" stroke-linecap="round" fill="none" stroke-dasharray="100" stroke-dashoffset="100"/>'
          '<path class="%s-x1" pathLength="100" d="M110 -110 L-110 110" stroke="#d3261a" stroke-width="26" stroke-linecap="round" fill="none" stroke-dasharray="100" stroke-dashoffset="100"/></g>' % (p, p))
    s += ('<g transform="translate(790,1330)"><path class="%s-x2" pathLength="100" d="M-120 -120 L120 120" stroke="#d3261a" stroke-width="28" stroke-linecap="round" fill="none" stroke-dasharray="100" stroke-dashoffset="100"/>'
          '<path class="%s-x2" pathLength="100" d="M120 -120 L-120 120" stroke="#d3261a" stroke-width="28" stroke-linecap="round" fill="none" stroke-dasharray="100" stroke-dashoffset="100"/></g>' % (p, p))
    html, css, jn = NOMBRE(p, "NI DINERO NI AMOR", 292, 96, "#ffb8a0", .5, d - .5)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + PULSE(f".{p}-gl", d, .55, .8) + jn
    js += FT(f".{p}-cn", {"y": 0, "opacity": 1}, {"y": 760, "opacity": 0, "duration": 1.2, "ease": "power2.in", "stagger": .18, "immediateRender": False}, round(T(p, 4, 10, -.3), 3))
    js += FT(f".{p}-x1", {"strokeDashoffset": 100}, {"strokeDashoffset": 0, "duration": .22, "ease": "power2.out", "stagger": .18, "immediateRender": False}, round(T(p, 4, 10, .1), 3))
    js += FT(f".{p}-x2", {"strokeDashoffset": 100}, {"strokeDashoffset": 0, "duration": .22, "ease": "power2.out", "stagger": .18, "immediateRender": False}, round(T(p, 4, 12, .1), 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 16 · a quién más pedirle
def s16():
    p = "s16"; d = DUR[p]
    s = defs(p, "dark") + cuarto(p, "#2a1a12", "#140a06", "#0a0f22", (780, 480, 220, 300)) + glowc(p, 880, 640, 340, "#ff7a2a", .35, 1, "wg")
    s += anima("a1", p, 890, 770, .45, 1, "front", None, True, True, True, False, True, 260, False) + '<rect x="764" y="464" width="252" height="332" fill="none" stroke="#2a1a10" stroke-width="16"/>'
    s += glowc(p, 720, 1700, 360, "#ffb060", .55, 2, "cg") + candela("c1", p, 720, 1740, 1.5, True, 80, "#efe3c0", True, 220)
    s += man("m1", p, 380, 1730, 1.7, "side", "scared", None, True, "#8a7a5a", "#2a2018") + DARK(.28, "#000")
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -30) + CFLICK("c1", d, 80, 4) + PULSE(f".{p}-cg", d, .6, .7) + PULSE(f".{p}-wg", d, .4, 1.0) + ARMS("m1", -62, -78) + IDLE("m1", d, 2.2, 1.4) + PBREATH("m1", d, 4) + BLINK("m1", [.8, 1.7]) + GLOW("a1", d, .5, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · ella escucha y concede
def s17():
    p = "s17"; d = DUR[p]
    s = BG_PURG(p, 17, 1500) + glowc(p, 540, 860, 560, "#ffd27a", .3, 0, "gd") + anima("a1", p, 540, 1650, 2.6, 1, "front", None, False, True, True, True, True, 520, False)
    s += f'<rect id="{p}-gf" width="1080" height="1920" fill="#ffd98a" opacity="0"/>'
    t = round(max(.7, T(p, 5, 3, -.1)), 3)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -40) + PURGJS(p, d) + AFL("a1", d) + AIDLE("a1", d) + AGLOW("a1", d) + BLINK("a1", [1.1], 0, -380)
    js += FT("#a1-head", {"rotation": 0, "svgOrigin": "0 -340"}, {"rotation": 7, "duration": .9, "ease": "sine.inOut"}, .2)
    js += FT(f"#{p}-gf", {"opacity": 0}, {"opacity": .35, "duration": .15, "yoyo": True, "repeat": 1, "immediateRender": False}, t) + FT(f".{p}-gd", {"opacity": .3}, {"opacity": 1, "duration": .5, "ease": "sine.out", "immediateRender": False}, t)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · el trato es exacto
def s18():
    p = "s18"; d = DUR[p]
    s = BG_VOID(p, 18, 10, 1060, 1800, "dark", "#04030a", "#14060a") + glowc(p, 540, 1350, 340, "#ffd27a", 0, 0, "gm")
    s += MANO_H("h1", 0, 0, 90, 1.5, "#b07a55", "#7a4e32", False) + MANO_H("h2", 0, 0, -90, 1.5, "#cfc4d6", "#8a7a96", True)
    sk, sj = CHISPAS(p, 540, 1350, 1.75, 10, 260, "sp", .8, 6)
    s += sk
    html, css, jn = NOMBRE(p, "EL TRATO", 292, 160, "#ffcf6e", max(.5, T(p, 6, 2, -.3)), d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + MOVE("h1", -330, -52, .1, 1.75, 1350, 1350, 1.5, 1.5, "power2.out") + MOVE("h2", 1410, 1132, .1, 1.75, 1350, 1350, 1.5, 1.5, "power2.out") + jn + sj
    js += FT(f".{p}-gm", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power2.out", "immediateRender": False}, 1.75) + SHAKE(p, 1.75, 8, 4, .05)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 19 · la vela prometida
def s19():
    p = "s19"; d = DUR[p]
    s = BG_VOID(p, 19, 14, 1060, 1800, "dark", "#050309", "#170a08") + glowc(p, 540, 1300, 620, "#ffb060", .55, 0, "gl")
    s += candela("c1", p, 540, 1600, 2.6, True, 100, "#efe3c0", True, 300)
    html, css, jn = NOMBRE(p, "LA VELA", 292, 170, "#ffd27a", .4, d - .5)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -40) + CFLICK("c1", d, 100, 6) + PULSE(f".{p}-gl", d, .65, .7) + EMBERS(p, d, "emb", 360, 2.0, 50) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · el día prometido
def s20():
    p = "s20"; d = DUR[p]
    s = BG_VOID(p, 20, 8, 1060, 1800, "dark", "#050309", "#170a08") + glowc(p, 540, 1380, 560, "#ffb060", .3, 0, "gl")
    s += calendario("cl", 540, 840, 1.45, (0, 0)) + candela("c1", p, 540, 1700, 1.3, True, 80, "#efe3c0", True, 220)
    html, css, jn = NOMBRE(p, "EL DÍA PROMETIDO", 292, 104, "#ffd27a", .5, None)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + CFLICK("c1", d, 80, 7) + PULSE(f".{p}-gl", d, .6, .8) + jn
    js += FT("#cl-ci", {"strokeDashoffset": 196}, {"strokeDashoffset": 0, "duration": .5, "ease": "power2.out", "immediateRender": False}, round(max(.4, T(p, 6, 9, -.1)), 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · si le fallas
def s21():
    p = "s21"; d = DUR[p]
    s = BG_PURG(p, 21, 1500) + anima("a1", p, 540, 1650, 2.6, 1, "front", None, False, True, True, True, True, 560, False)
    rs, rj = RED_FLASH(p, .05, .6, .5)
    js = CAM(p, 1.0, 1.26, 0, 0, 0, -50) + PURGJS(p, d) + AIDLE("a1", d) + AGLOW("a1", d, .8, 1.0, .25) + rj + SHAKE(p, .05, 14, 8, .05)
    js += FT("#a1-fa", {"scaleY": 1.0, "scaleX": 1.0, "svgOrigin": "0 -18"}, {"scaleY": 1.28, "scaleX": 1.1, "duration": .5, "ease": "power2.out", "immediateRender": False}, .05)
    js += FT("#a1-fb", {"scaleY": 1.0, "svgOrigin": "0 -18"}, {"scaleY": 1.24, "duration": .5, "ease": "power2.out", "immediateRender": False}, .08)
    return wrap(p, s + rs, js)

# ---------------------------------------------------------------- 22 · primero se apagan las velas solas
def s22():
    p = "s22"; d = DUR[p]
    s = defs(p, "dark") + cuarto(p, "#2a1a12", "#140a06", "#0a0f22", (780, 460, 220, 300)) + MESA(540, 1560, 800, 70)
    s += glowc(p, 540, 1380, 700, "#ffb060", .45, 0, "gl")
    s += "".join(candela(f"c{k + 1}", p, 540 + (k - 1) * 250, 1560, 1.6, True, 80, "#efe3c0", True, 230) for k in range(3))
    s += f'<rect id="{p}-dk" width="1080" height="1920" fill="#000" opacity="0"/>'
    html, css, jn = NOMBRE(p, "SE APAGAN LAS VELAS", 292, 90, "#ffcf9a", .15, d - .5)
    t0 = round(max(.5, T(p, 7, 5, .1)), 3)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + jn + PULSE(f".{p}-gl", d, .6, .6)
    for k in range(3): js += CFLICK(f"c{k + 1}", d, 80, 3 + k) + COUT(f"c{k + 1}", t0 + k * .55, 80)
    js += FT(f".{p}-gl", {"opacity": .45}, {"opacity": 0, "duration": 1.6, "ease": "power1.in", "immediateRender": False}, t0 + .4) + FT(f"#{p}-dk", {"opacity": 0}, {"opacity": .55, "duration": 1.4, "ease": "power1.in", "immediateRender": False}, t0 + .6)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 23 · un viento caliente da vueltas
def s23():
    p = "s23"; d = DUR[p]
    hs, hj = HOTWIND(p, 0, d, 6, 1500, "hw", "#ffb870")
    s = defs(p, "dark") + cuarto(p, "#241610", "#120a06", "#0a0f22", (780, 440, 220, 300)) + glowc(p, 540, 1500, 640, "#ff6a2a", .4, 0, "gl")
    s += torbellino(p, 540, 1740, 1.9, 8, "tb", "#ff9a3a", "#ffe0a8") + hs + MESA(160, 1560, 300, 60)
    html, css, jn = NOMBRE(p, "VIENTO CALIENTE", 292, 124, "#ffb070", .15, None)
    js = CAM(p, 1.0, 1.18, 0, 0, 0, -40) + TORB(p, d, "tb", 360, 14) + hj + PULSE(f".{p}-gl", d, .5, .5) + SHAKE(p, .2, 10, 6, .05) + SHAKE(p, 1.4, 8, 6, .05) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · en la casa cerrada
def s24():
    p = "s24"; d = DUR[p]
    s = BG_LLANO(p, 24, 1260, (880, 720, 70), palms=((100, .9), (1000, 1.0), (330, .5)), stars_n=100) + finca("fz", p, 540, 1560, 1.7, False, "#d8c8a8", "#6a3a2a", "#3a5470", "#3a2412", 3, "#ff8a30")
    s += glowc(p, 540, 1380, 420, "#ff7a2a", .5, 0, "gl") + scrim(p, 780, 1100, .3, "#05070f")
    html, css, jn = NOMBRE(p, "CASA CERRADA", 292, 130, "#ffb070", .55, None)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + LLJS(p, d) + jn + SHAKE(p, .15, 9, 10, .05) + PULSE(f".{p}-gl", d, .4, .35)
    js += SET("#fz-win0", {"fill": "#ff7a2a"}, 0) + SET("#fz-win1", {"fill": "#ff7a2a"}, 0) + FLK("#fz-win0", d, .35, 1.0, .1, 2) + FLK("#fz-win1", d, .35, 1.0, .1, 5)
    js += FT("#fz-spill", {"opacity": 0}, {"opacity": .7, "duration": .3}, 0) + FLK("#fz-spill", d, .3, .8, .12, 8)
    return wrap(p, s, js, html, css)
