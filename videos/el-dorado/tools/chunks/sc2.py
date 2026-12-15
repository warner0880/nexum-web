
# =========================================================== ESCENAS 12-22 · la balsa, el centro de la laguna, las ofrendas, los españoles, «dorado»
def throw_item(p, kind, x, y, s, cls, rot=0):
    return f'<g class="{p}-{cls}" opacity="0">{oro_item(kind, x, y, s, rot, None)}</g>'

# ---------------------------------------------------------------- 12 · «Subía a una balsa cargada de oro y esmeraldas»
def s12():
    p = "s12"; d = DUR[p]
    s = LG(p, "dawn", 1010, 12, sun_xy=(540, 940, 58), stars_n=0)
    s += RINGS_SVG(p, 540, 1610, 2, "#ffe9c0", "rg", 3)
    s += balsa("bl", p, 540, 1560, 1.0, 1, None, True, True, 5)
    s += cacique("cq", p, 600, 1526, .72, 1, None, "front", "calm", crown=True)
    html, css, tj = NOMBRE(p, "BALSA DE ORO", 300, 120, "#ffcf6e", T(p, 4, 3, -.1), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + PARAMO_JS(p, d) + tj + SHIM(p) + SHINE("cq", d, .34, .6)
    js += FT("#bl", {"y": 0}, {"y": -6, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.0))}, 0)
    js += FT("#bl-oarA", {"rotation": -10, "svgOrigin": "-220 -34"}, {"rotation": 10, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9)), "immediateRender": False}, 0)
    js += FT("#bl-oarB", {"rotation": -10, "svgOrigin": "-90 -34"}, {"rotation": 10, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9)), "immediateRender": False}, .3)
    js += TWINKLE(p, "blc", d) + PBREATH("cq", d, 4, 1.0) + RINGS_JS(p, 540, 1610, .3, 2, .8, 2.4, 3, .5, "rg", 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 13 · «y remaba hasta»: plano cercano de la balsa y los remeros
def s13():
    p = "s13"; d = DUR[p]
    s = LG(p, "dawn", 1010, 13, sun_xy=(540, 930, 56), stars_n=0)
    s += RINGS_SVG(p, 540, 1720, 2, "#ffe9c0", "rg", 3)
    s += balsa("bl", p, 540, 1690, 1.55, 1, None, True, True, 6)
    s += cacique("cq", p, 640, 1690 - 52, 1.14, 1, None, "front", "calm")
    html, css = "", ""
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + PARAMO_JS(p, d) + SHIM(p) + SHINE("cq", d, .3, .3)
    js += FT("#bl", {"y": 0, "x": -24}, {"y": -8, "x": 24, "duration": d, "ease": "sine.inOut"}, 0)
    js += FT("#bl-oarA", {"rotation": -16, "svgOrigin": "-220 -34"}, {"rotation": 16, "duration": .62, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .62)), "immediateRender": False}, 0)
    js += FT("#bl-oarB", {"rotation": -16, "svgOrigin": "-90 -34"}, {"rotation": 16, "duration": .62, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .62)), "immediateRender": False}, .2)
    js += TWINKLE(p, "blc", d) + RINGS_JS(p, 540, 1720, 0, 2, .6, 1.6, 3, .5, "rg", 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · «el centro de la laguna»: la balsa, un punto de oro en medio del agua (vista cenital)
def s14():
    p = "s14"; d = DUR[p]
    s = BG_CENIT(p, 540, 1290, 330, "dawn", 14, 12, 18) + RINGS_SVG(p, 540, 1290, 3, "#ffe9c0", "wr", 3) + balsa_cenit("bz", p, 540, 1290, 1.0, -18, True)
    s += estrellitas(p, [(470, 1230, 1.0), (620, 1340, .9), (560, 1220, .8)], "gt")
    html, css, tj = NOMBRE(p, "EL CENTRO", 300, 128, "#ffcf6e", T(p, 4, 14, -.2), d - .5)
    js = CAM(p, 1.0, 1.3, 0, 0, 0, -50, "power1.inOut") + tj + FGLOW(p, d) + TWINKLE(p, "lake", d, .88, 1.0, .1) + GLINT(p, "gt", d, .3, .2, .1)
    js += RINGS_JS(p, 540, 1290, 0, 3, .5, 1.6, 4, .55, "wr", 1.0) + FT("#bz", {"x": -30, "y": 14}, {"x": 0, "y": 0, "duration": d - .3, "ease": "power1.out"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 15 · «Mientras la orilla ardía en fogatas»
def s15():
    p = "s15"; d = DUR[p]
    s = LG(p, "night", 1010, 15, moon_xy=(860, 700, 88))
    s += fogata("fa", p, 160, 1530, 1.15) + fogata("fb", p, 560, 1580, 1.0) + fogata("fc", p, 930, 1520, 1.2)
    s += ROW(p, "ra", multitud(p, 1450, 8, 151, .7, "#0b101c", "#7a86a8", "cr", torches=3)) + ROW(p, "rb", multitud(p, 1770, 7, 152, 1.35, "#05080f", "#7a86a8", "cr", torches=3))
    html, css, tj = NOMBRE(p, "LA ORILLA ARDÍA", 300, 112, "#ffcf6e", T(p, 5, 1, 0), d - .6)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -14) + PARAMO_JS(p, d) + tj + CROWD(p, "cr", d, 1.3, .9) + TORCHES(p, d)
    js += FLAMES("fa", d, .2) + FLAMES("fb", d, .23, .07) + FLAMES("fc", d, .18, .12) + FGLOW(p, d)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 16 · «arrojaba las ofrendas al agua»: el cacique lanza tunjos, copas y esmeraldas
def s16():
    p = "s16"; d = DUR[p]
    s = LG(p, "dawn", 1010, 16, sun_xy=(540, 940, 58), stars_n=0)
    s += RINGS_SVG(p, 250, 1650, 2, "#ffe9c0", "ra", 3) + RINGS_SVG(p, 860, 1620, 2, "#ffe9c0", "rb", 3) + RINGS_SVG(p, 140, 1590, 2, "#ffe9c0", "rc", 3)
    s += balsa("bl", p, 540, 1600, 1.0, 1, None, True, True, 7)
    s += cacique("cq", p, 560, 1566, .72, 1, None, "front", "calm")
    items = [("tunjo", 540, 1380, .9, "i1", 0), ("copa", 560, 1380, .8, "i2", 0), ("esmeralda", 540, 1380, .9, "i3", 0), ("disco", 570, 1380, .8, "i4", 0)]
    for kd, x, y, sc_, cl, rt in items: s += throw_item(p, kd, x, y, sc_, cl, rt)
    html, css, tj = NOMBRE(p, "LAS OFRENDAS", 300, 124, "#ffcf6e", T(p, 5, 7, -.1), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + PARAMO_JS(p, d) + tj + SHIM(p) + SHINE("cq", d, .34, .2) + PBREATH("cq", d, 4, 1.0)
    js += FT("#cq-aR", {"rotation": -150, "svgOrigin": "0 0"}, {"rotation": -20, "duration": .45, "ease": "power2.out", "repeat": 3, "repeatDelay": .0, "immediateRender": False}, .2)
    tgt = [(-330, 190, "ra", 250, 1650), (330, 220, "rb", 860, 1620), (-440, 150, "rc", 140, 1590), (260, 250, "rb", 860, 1620)]
    for k, (cl, (dx, dy, rg, lx, ly)) in enumerate(zip(("i1", "i2", "i3", "i4"), tgt)):
        t0 = .25 + k * .5
        js += FT(f".{p}-{cl}", {"x": 0, "y": 0, "opacity": 0}, {"opacity": 1, "duration": .05, "immediateRender": False}, t0)
        js += FT(f".{p}-{cl}", {"x": 0}, {"x": dx, "duration": .62, "ease": "none", "immediateRender": False}, t0)
        js += FT(f".{p}-{cl}", {"y": 0}, {"y": -190, "duration": .26, "ease": "power2.out", "immediateRender": False}, t0)
        js += FT(f".{p}-{cl}", {"y": -190}, {"y": dy, "duration": .36, "ease": "power2.in", "immediateRender": False}, t0 + .26)
        js += TO(f".{p}-{cl}", {"opacity": 0, "duration": .1}, t0 + .62)
    js += RINGS_JS(p, 250, 1650, .85, 2, .3, 1.2, 4, .6, "ra", 1.0) + RINGS_JS(p, 860, 1620, 1.35, 2, .3, 1.2, 4, .6, "rb", 1.0) + RINGS_JS(p, 140, 1590, 1.85, 2, .3, 1.2, 4, .6, "rc", 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 17 · «y se sumergía tras ellas»: bajo el agua, el cacique dorado se hunde entre las ofrendas
def s17():
    p = "s17"; d = DUR[p]
    s = defs(p, "night") + agua_fondo(p, False, 17, 1600)
    s += pila_oro(p, 540, 1640, 1.0, 17, "gd", 12, True)
    s += "".join(f'<g class="{p}-fi" opacity="0">{oro_item(kd, x, y, sc_, rt, None)}</g>' for kd, x, y, sc_, rt in (("tunjo", 250, 700, .9, 20), ("copa", 820, 600, .8, -20), ("esmeralda", 360, 400, .9, 0), ("disco", 700, 360, .8, 10)))
    s += MV("cq", cacique("cq", p, 0, 0, 1.0, 1, None, "front", "calm", crown=True))
    html, css, tj = NOMBRE(p, "SE SUMERGÍA", 300, 124, "#ffcf6e", T(p, 5, 12, -.1), d - .6)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -16) + tj + FT(f".{p}-sh", {"x": -30}, {"x": 30, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-al", {"rotation": -3, "transformOrigin": "50% 100%"}, {"rotation": 3, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.1)), "stagger": .12}, 0)
    js += FT(f".{p}-pt", {"y": 0}, {"y": -240, "duration": d, "ease": "none", "stagger": .03}, 0) + SHINE("cq", d, .3, .1) + TWINKLE(p, "gd", d)
    js += MOVE("cq", 540, 520, 0, d - .3, 520, 1500, 1.15, 1.2, "power1.in") + SWING("#cq-aL", 10, 40, .8, d) + SWING("#cq-aR", -10, -40, .8, d, .2)
    for k, cl in enumerate(("fi",)):
        js += FT(f".{p}-fi", {"y": 0, "opacity": 0}, {"y": 900, "opacity": .9, "duration": d, "stagger": .35, "ease": "none", "immediateRender": False}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · «No era riqueza.»: el oro de las ofrendas en el lecho
def s18():
    p = "s18"; d = DUR[p]
    s = defs(p, "night") + agua_fondo(p, False, 18, 1560)
    s += pila_oro(p, 540, 1560, 1.35, 18, "gd", 16, True) + pila_oro(p, 220, 1620, .8, 19, "ge", 8, False) + pila_oro(p, 880, 1610, .85, 20, "ge", 8, False)
    s += estrellitas(p, [(380, 1380, 1.2), (690, 1330, 1.1), (540, 1260, 1.0), (260, 1450, .9), (830, 1440, .9)], "gt")
    html, css, tj = NOMBRE(p, "NO ERA RIQUEZA", 300, 112, "#ffcf6e", .12, d - .45)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + tj + FT(f".{p}-sh", {"x": -30}, {"x": 30, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-pt", {"y": 0}, {"y": -200, "duration": d, "ease": "none", "stagger": .03}, 0)
    js += TWINKLE(p, "gd", d, .7, .4, .1) + TWINKLE(p, "ge", d, .72, .5, .12) + GLINT(p, "gt", d, .3, .2, .15)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 19 · «Era una ofrenda a los dioses del agua.»: amanecer sobre la laguna, ondas doradas
def s19():
    p = "s19"; d = DUR[p]
    s = LG(p, "gold", 1010, 19, sun_xy=(540, 900, 72), stars_n=0) + rays(p, 540, 900, 11, "#ffe9a0", .17, 72, 1800) + glowc(p, 540, 1290, 460, "#ffd27a", .5, 1, "gl")
    s += RINGS_SVG(p, 540, 1330, 4, "#fff0c0", "ring", 3) + birds(p, 6, 19, 540, 1.0, "#3a2a1c", "bd", 60)
    s += estrellitas(p, [(380, 1250, 1.1), (700, 1300, 1.0), (540, 1450, 1.2), (300, 1500, .9), (820, 1480, .9), (460, 1380, .8)], "gt")
    html, css, tj = NOMBRE(p, "OFRENDA A LOS DIOSES", 300, 88, "#ffcf6e", .25, d - .6)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -22, "power1.inOut") + PARAMO_JS(p, d) + tj + SHIM(p) + RINGS_JS(p, 540, 1330, .2, 4, .55, 2.4, 6, .55, "ring", 2.4) + GLINT(p, "gt", d, .34, .2, .2)
    js += FLOCK(p, .1, d + .3, 6, "bd", -300, 1500, 22, .3) + FT(f".{p}-gl", {"opacity": .3}, {"opacity": .75, "duration": 1.0, "yoyo": True, "repeat": 2, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- campamento español (s20-s21)
def tienda(x, y, s=1.0, col="#d8c8a0", dk="#8a7a52"):
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="6" rx="150" ry="16" fill="#000" opacity=".3"/><path d="M-140 0 L0 -190 L140 0Z" fill="{col}"/><path d="M0 -190 L140 0 L40 0Z" fill="{dk}" opacity=".35"/>'
            f'<path d="M0 -190 L-30 0 L30 0Z" fill="#2a1e12"/><path d="M0 -190 L0 -230" stroke="#4a3418" stroke-width="6"/><path d="M0 -226 L46 -214 L0 -202Z" fill="#a8301f"/></g>')

def CAMPO_ES(p, seed=20, fire=True):
    s = LG(p, "night", 1010, seed, moon_xy=(850, 700, 84), flank=False)
    s += tienda(220, 1330, 1.0) + tienda(860, 1350, .9, "#cfc09a", "#7a6a44")
    if fire: s += fogata("fa", p, 540, 1620, 1.2)
    return s

# ---------------------------------------------------------------- 20 · «Cuando los españoles lo oyeron,»
def s20():
    p = "s20"; d = DUR[p]
    s = CAMPO_ES(p, 20)
    s += conquistador("c1", p, 270, 1760, 1.2, 1, "night", "side", "calm") + conquistador("c2", p, 820, 1760, 1.2, -1, "night", "side", "calm") + conquistador("c3", p, 540, 1480, .8, 1, "night", "front", "calm")
    html, css, tj = NOMBRE(p, "LOS ESPAÑOLES", 300, 120, "#ffcf6e", .15, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + PARAMO_JS(p, d) + tj + FLAMES("fa", d, .2) + FGLOW(p, d)
    js += TALK("c1", d, .2) + TALK("c2", d, .4) + PBREATH("c3", d, 3, 1.1) + BLINK("c3", [.8, 1.6])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · «solo escucharon una palabra:»: primer plano del conquistador que escucha
def s21():
    p = "s21"; d = DUR[p]
    s = CAMPO_ES(p, 21, False) + glowc(p, 540, 1000, 520, "#ff9a3a", .3, 1, "gl")
    s += MV("cc", conquistador("cc", p, 0, 0, 1.0, 1, "night", "front", "calm"))
    s += estrellitas(p, [(150, 700, 1.1), (930, 640, 1.0), (880, 900, .9), (190, 940, .8)], "gt")
    html, css, tj = NOMBRE(p, "UNA PALABRA", 300, 124, "#ffcf6e", T(p, 7, 5, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + PARAMO_JS(p, d) + tj + MOVE("cc", 540, 540, 0, d, 1310, 1300, 2.0, 2.1, "none") + BLINK("cc", [.7, 1.9]) + PBREATH("cc", d, 3, 1.1)
    js += GLINT(p, "gt", d, .34, .3, T(p, 7, 5, 0)) + FT("#cc-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 5, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 22 · «dorado.»: la palabra
def s22():
    p = "s22"; d = DUR[p]
    s = LG(p, "gold", 1010, 22, sun_xy=(540, 800, 80), stars_n=0, flank=False) + rays(p, 540, 800, 13, "#ffe9a0", .22, 80, 1900) + glowc(p, 540, 760, 560, "#ffd27a", .8, 1, "gl")
    s += ciudad_oro(p, 540, 1150, 1.15, "cd", .75) + estrellitas(p, [(220, 560, 1.4), (880, 600, 1.2), (330, 960, 1.0), (760, 980, 1.1), (540, 480, 1.3), (160, 800, .9), (930, 820, .9)], "gt")
    html = f'<div id="{p}-big">DORADO</div>'
    css = (f'#{p}-big {{ position:absolute; left:0; right:0; top:560px; text-align:center; font-family:"Oswald",sans-serif; font-weight:700; letter-spacing:.06em; font-size:230px; line-height:1; '
           f'background:linear-gradient(180deg,#fff7c4 0%,#ffd45a 45%,#c98a14 100%); -webkit-background-clip:text; background-clip:text; color:transparent; '
           f'filter:drop-shadow(0 8px 26px rgba(0,0,0,.75)) drop-shadow(0 0 40px rgba(255,205,90,.7)); }}')
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -16, "power2.out") + PARAMO_JS(p, d)
    js += FT(f"#{p}-big", {"opacity": 0, "scale": .6, "y": 30}, {"opacity": 1, "scale": 1, "y": 0, "duration": .45, "ease": "back.out(2)"}, T(p, 7, 9, -.1)) + TO(f"#{p}-big", {"opacity": 0, "duration": .25, "ease": "power1.in"}, d - .3)
    js += FT(f".{p}-cd", {"opacity": 0}, {"opacity": .75, "duration": .6, "ease": "power2.out"}, .1) + GLINT(p, "gt", d, .3, .15, .2) + FT(f".{p}-gl", {"opacity": .4}, {"opacity": .95, "duration": .7, "yoyo": True, "repeat": 2, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)
