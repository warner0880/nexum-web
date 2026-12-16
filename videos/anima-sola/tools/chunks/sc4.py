# =========================================================== ESCENAS 38–47 · «Una noche no importa», las velas se apagan, «Nadie encendió una vela por mí», la viuda cumple · cierre
def ROOM(p, pal="amber", lit=True, wall="#4a2e1c", floor="#2a1a10", win="#1a1430", bed=True):
    """cuarto de la viuda: pared de tablas, altar del ánima a la izquierda (velas al1..al3) y cama a la derecha (cabeza bd-head, cobija bd-cov)"""
    s = defs(p, pal) + cuarto(p, wall, floor, win, (780, 420, 220, 300)) + ALTAR(p, 240, 1560, .95, lit, ("al1", "al2", "al3"))
    if bed: s += cama("bd", p, 730, 1700, 1.0, "abuela", "#5a2a3a", "#d8ccb0", "#3a2412", True, 1)
    return s

# ---------------------------------------------------------------- 38 · hasta un lunes en que pensó
def s38():
    p = "s38"; d = DUR[p]
    s = ROOM(p) + glowc(p, 240, 1380, 460, "#ffb347", .35, 0, "gl") + calendario("cl", 300, 720, .55, (0, 0)).replace("<g transform", "<g data-layout-ignore transform", 1) + WARM(.1)
    html, css, jn = NOMBRE(p, "UN LUNES", 292, 150, "#ffd27a", .55, d - .5)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + FLK(f".{p}-gl", d, .55, 1.0, .16, 3) + jn + FT("#bd-cov", {"y": 0}, {"y": -4, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d))}, 0)
    for k in range(3): js += CFLICK(f"al{k + 1}", d, 70, 2 + k)
    js += FT("#cl-ci", {"strokeDashoffset": 196}, {"strokeDashoffset": 0, "duration": .5, "ease": "power2.out", "immediateRender": False}, .7) + FT("#bd-head", {"rotation": 0, "svgOrigin": "-168 -222"}, {"rotation": -8, "duration": 1.2, "ease": "sine.inOut"}, .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 39 · «Una noche no importa»
def s39():
    p = "s39"; d = DUR[p]
    s = ROOM(p) + glowc(p, 240, 1380, 460, "#ffb347", .35, 0, "gl") + globo(540, 700, 860, 150, "Una noche no importa", (0, 1), 66, "#fff7e6", "#2a1c14", "gb", 40) + WARM(.1)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + FLK(f".{p}-gl", d, .55, 1.0, .16, 4) + FT("#bd-cov", {"y": 0}, {"y": -4, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d))}, 0)
    for k in range(3): js += CFLICK(f"al{k + 1}", d, 70, 5 + k)
    js += FT("#gb", {"opacity": 0, "scale": .8, "svgOrigin": "540 700"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "back.out(1.6)"}, round(max(.2, T(p, 13, 6, -.1)), 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 40 · las velas se apagaron
def s40():
    p = "s40"; d = DUR[p]
    s = ROOM(p) + glowc(p, 240, 1380, 520, "#ffb347", .4, 0, "gl") + WARM(.1) + f'<rect id="{p}-dk" width="1080" height="1920" fill="#02040c" opacity="0"/>'
    t0 = round(max(.35, T(p, 14, 1, -.15)), 3)
    rs, rj = RED_FLASH(p, t0, .5, .2, "#8a1a10")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + rj + FT("#bd-cov", {"y": 0}, {"y": -4, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d))}, 0)
    for k in range(3): js += CFLICK(f"al{k + 1}", d, 70, 5 + k) + COUT(f"al{k + 1}", t0 + k * .22, 70)
    js += FT(f".{p}-gl", {"opacity": .4}, {"opacity": 0, "duration": .9, "ease": "power1.in", "immediateRender": False}, t0 + .1) + FT(f"#{p}-dk", {"opacity": 0}, {"opacity": .6, "duration": .9, "ease": "power1.in", "immediateRender": False}, t0 + .1) + SHAKE(p, t0, 8, 6, .05)
    return wrap(p, s + rs, js)

# ---------------------------------------------------------------- 41 · y en la oscuridad, una voz susurró
def s41():
    p = "s41"; d = DUR[p]
    w1, j1 = WAVES(p, 250, 700, 1.0, 4, 1, "wvR", "#ffb070", 5, .6, 2.2, 6, .5, 55, 50)
    s = ROOM(p, "dark", False, "#1c120e", "#0a0605", "#0a0f22") + DARK(.45, "#02040c") + ojos_fuego(p, 250, 700, .5, 250, "oj") + w1
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -30) + j1 + FT("#bd-cov", {"y": 0}, {"y": -3, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d))}, 0)
    js += FT(f".{p}-oj", {"opacity": 0}, {"opacity": 1, "duration": .8, "ease": "power2.out"}, round(max(.4, T(p, 14, 8, -.3)), 3)) + FT(f".{p}-ojp", {"scale": 1, "svgOrigin": "0 0"}, {"scale": 1.25, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .55))}, 0)
    js += "".join(FT(f"#al{k + 1}-sm", {"opacity": .5, "y": 0}, {"opacity": 0, "y": -40, "duration": 1.6, "ease": "power1.out", "immediateRender": True}, 0) for k in range(3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · «Nadie encendió una vela por mí.»
def s42():
    p = "s42"; d = DUR[p]
    s = defs(p, "dark") + cuarto(p, "#1c120e", "#0a0605", "#0a0f22", (780, 420, 220, 300)) + glowc(p, 330, 1300, 560, "#ff7a2a", .45, 0, "gl")
    s += cama("bd", p, 800, 1760, .9, "abuela", "#4a2230", "#c8bca0", "#2a1a10", True, 1) + anima("a1", p, 330, 1520, 1.9, 1, "front", None, False, False, True, True, True, 420, True) + DARK(.3, "#02040c")
    t = round(max(.3, T(p, 14, 11, -.2)), 3)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + AFL("a1", d) + AIDLE("a1", d) + AGLOW("a1", d, .75, 1.0, .3) + FLK(f".{p}-gl", d, .5, 1.0, .16, 6) + BLINK("a1", [1.2, 2.4], 0, -380)
    js += FT("#a1-head", {"rotation": 0, "svgOrigin": "0 -340"}, {"rotation": -8, "duration": 1.2, "ease": "sine.inOut"}, t) + FT("#a1-tear", {"y": 0}, {"y": 36, "duration": 1.1, "ease": "sine.in", "repeat": 2, "immediateRender": False}, t)
    js += FT("#bd-cov", {"y": 0}, {"y": -3, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · temblando, la viuda encendió la suya
def s43():
    p = "s43"; d = DUR[p]
    s = defs(p, "amber") + cuarto(p, "#3a2418", "#1c1008", "#0c1030", (780, 460, 220, 300)) + glowc(p, 700, 1380, 520, "#ffb347", .45, 0, "gl")
    s += ALTAR(p, 700, 1560, 1.15, False, ("al1", "al2", "al3")) + VIUDA("v1", p, 280, 1720, 1.7, "side", "scared", "amber") + WARM(.1)
    t = round(max(.9, T(p, 15, 3, -.1)), 3)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -30) + FLK(f".{p}-gl", d, .5, 1.0, .16, 4) + IDLE("v1", d, 1.2, 1.6) + BLINK("v1", [.8, 1.8]) + ARMS("v1", 8, -70)
    js += FT("#v1-body", {"x": -3}, {"x": 3, "duration": .06, "ease": "none", "yoyo": True, "repeat": int(t / .06)}, 0)
    js += SET("#al2-fl", {"opacity": 0}, 0) + SET("#al2-lg", {"opacity": 0}, 0) + CON("al2", t, 70, 1.0) + CFLICK("al2", d, 70, 5)
    js += FT(f".{p}-gl", {"opacity": .2}, {"opacity": .6, "duration": .7, "ease": "power2.out", "immediateRender": False}, t)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 44 · ardió hasta el amanecer
def s44():
    p = "s44"; d = DUR[p]
    s = defs(p, "amber") + cuarto(p, "#3a2418", "#1c1008", "#0c1030", (760, 420, 240, 320)) + glowc(p, 880, 580, 360, "#ffd9a0", 0, 0, "dw") + glowc(p, 540, 1380, 620, "#ffb347", .5, 1, "gl")
    s += candela("c1", p, 540, 1700, 2.4, True, 100, "#efe3c0", True, 280) + WARM(.08)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + CFLICK("c1", d, 100, 6) + FLK(f".{p}-gl", d, .55, 1.0, .16, 5)
    js += TO(f"#{p}-win", {"fill": "#f8c890", "duration": d * .9, "ease": "sine.inOut"}, .1) + FT(f".{p}-dw", {"opacity": 0}, {"opacity": .85, "duration": d * .9, "ease": "sine.inOut"}, .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 45 · por primera vez en años, no durmió sola
def s45():
    p = "s45"; d = DUR[p]
    s = defs(p, "amber") + cuarto(p, "#4a2e1c", "#2a1a10", "#f8c890", (780, 420, 220, 300)) + glowc(p, 890, 570, 420, "#ffe0b0", .7, 0, "dw") + glowc(p, 130, 1500, 360, "#ffb347", .4, 1, "gl")
    s += mesita_vela("mv", p, 130, 1700, 1.2, True) + cama("bd", p, 520, 1700, 1.1, "abuela", "#5a2a3a", "#d8ccb0", "#3a2412", True, 1)
    s += f'<g id="{p}-gh" opacity=".5">' + anima("a1", p, 880, 1700, .95, 1, "front", None, False, False, True, True, False, 0, False) + '</g>' + WARM(.12)
    js = CAM(p, 1.12, 1.0, 0, 0, 0, 0, "sine.inOut") + FLK("#mv-lg", d, .5, .9, .16, 4) + FLK(f".{p}-gl", d, .55, 1.0, .16, 5) + AFL("a1", d, .3) + AIDLE("a1", d, True, True, 3.2)
    js += FT("#bd-cov", {"y": 0}, {"y": -4, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.3))}, 0) + FT(f"#{p}-gh", {"opacity": .2}, {"opacity": .55, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.4))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 46 · ¿a quién le debes una promesa?
def s46():
    p = "s46"; d = DUR[p]
    s = BG_VOID(p, 46, 12, 1060, 1800, "dark", "#030208", "#14080a") + ojos_fuego(p, 540, 760, .6, 270, "oj") + glowc(p, 540, 1400, 560, "#ffb060", .5, 0, "gl")
    s += candela("c1", p, 540, 1700, 2.2, True, 90, "#efe3c0", True, 260)
    html, css = TITLE2(p, "¿A QUIÉN LE DEBES", "UNA PROMESA?", 292, 98, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + CFLICK("c1", d, 90, 6) + FLK(f".{p}-gl", d, .55, 1.0, .16, 7) + TIN(f"#{p}-t", .15, None) + EMBERS(p, d, "emb", 300, 2.0, 40)
    js += FT(f".{p}-ojp", {"scale": 1, "svgOrigin": "0 0"}, {"scale": 1.25, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .6))}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 47 · sígueme para la próxima leyenda (tarjeta de marca: la vela y el alma)
def s47():
    p = "s47"; d = DUR[p]
    s = BG_LLANO(p, 47, 1250, (190, 980, 70), palms=((990, 1.0), (330, .5), (700, .4)), stars_n=90) + glowc(p, 540, 1560, 540, "#ffd27a", .5, 0, "cg") + glowc(p, 800, 1640, 280, "#cfe4ff", .45, 1, "ag")
    s += BADGE(p, 540, 654, .36) + vela(p, 540, 1740, 2.2) + MV("al", alma("al", p, 0, 0, 1.0, "#cfe4ff"))
    html = (f'<div id="{p}-top"><span>¿A QUIÉN LE DEBES?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 58, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + LLJS(p, d) + FLK(f".{p}-cg", d, .6, 1.0, .14, 47) + PULSE(f".{p}-ag", d, .5, 1.0)
    js += MOVE("al", 880, 640, .5, 3.4, 1500, 1640, 1.0, .85, "power2.inOut") + FLOATBOB("al", d, 12, 2.4)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += FT(f".{p}-ag", {"opacity": .1}, {"opacity": .75, "duration": 1.4, "ease": "sine.inOut"}, 3.0)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)
