
# =========================================================== ESCENAS 1-11 · gancho, Guatavita, la ceremonia (cacique, pueblo, resina, polvo de oro)
def LG(p, pal="dawn", hz=1010, seed=3, **kw):
    return BG_LAGO(p, pal, hz, seed=seed, **kw)

# ---------------------------------------------------------------- 1 · «El Dorado no era una ciudad»: el espejismo de oro sobre la laguna
def s01():
    p = "s01"; d = DUR[p]
    s = LG(p, "dawn", 1010, 1, sun_xy=(540, 930, 60), stars_n=0) + glowc(p, 540, 770, 380, "#ffd27a", .55, 1, "gl") + ciudad_oro(p, 540, 915, .66, "cd")
    s += estrellitas(p, [(330, 720, 1.2), (780, 690, 1.0), (560, 650, 1.1), (430, 840, .9), (700, 830, .9)], "gt")
    html, css = TITLE2(p, "EL DORADO", "NO ERA UNA CIUDAD", 292, 94, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + PARAMO_JS(p, d) + TIN(f"#{p}-t", .25, d - .4)
    js += FT(f".{p}-cd", {"opacity": 0}, {"opacity": 1, "duration": .7, "ease": "power2.out"}, .15) + TO(f".{p}-cd", {"opacity": 0, "duration": .55, "ease": "power1.in"}, T(p, 0, 5, -.05))
    js += FT(f".{p}-gl", {"opacity": .25}, {"opacity": .7, "duration": 1.0, "yoyo": True, "repeat": 2, "ease": "sine.inOut"}, 0) + TO(f".{p}-gl", {"opacity": 0, "duration": .6}, T(p, 0, 5, -.05))
    js += GLINT(p, "gt", T(p, 0, 5, 0), .3, .2, .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · «Era un hombre»: el cacique dorado ante la laguna
def s02():
    p = "s02"; d = DUR[p]
    s = LG(p, "dawn", 1010, 2, sun_xy=(540, 900, 64), stars_n=0) + glowc(p, 540, 1330, 470, "#ffd27a", .6, 1, "gl")
    s += MV("cq", cacique("cq", p, 0, 0, 1.0, 1, None, "front", "calm"))
    s += estrellitas(p, [(380, 1130, 1.1), (700, 1210, 1.0), (450, 1500, .9), (650, 1020, .8), (420, 1010, .7), (730, 1450, .8)], "gt")
    html, css = TITLE2(p, "ERA", "UN HOMBRE", 292, 132, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -12) + PARAMO_JS(p, d) + TIN(f"#{p}-t", .5, d - .6)
    js += MOVE("cq", 540, 540, 0, 1.3, 1990, 1710, 1.85, 1.85, "power2.out") + SHINE("cq", d, .34, .8) + GLINT(p, "gt", d, .32, .2, .6) + PBREATH("cq", d, 4, 1.0) + BLINK("cq", [1.6])
    js += FT(f".{p}-gl", {"opacity": .3}, {"opacity": .75, "duration": 1.2, "yoyo": True, "repeat": 2, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · «en las montañas de Colombia»
def s03():
    p = "s03"; d = DUR[p]
    s = BG_ANDES(p, "dawn", 3, (540, 760, 70)) + scrim(p)
    html, css = TITLE2(p, "EN LAS MONTAÑAS", "DE COLOMBIA", 292, 104, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20, "power1.inOut") + ANDES_JS(p, d) + TIN(f"#{p}-t", .2, d - .6) + FLOCK(p, .2, d + .4, 9, "flock", -300, 1500, 24, .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · «los muiscas»: tres figuras miran la laguna desde el borde del cráter
def s04():
    p = "s04"; d = DUR[p]
    s = LG(p, "dawn", 1010, 4, sun_xy=(560, 900, 62), stars_n=0)
    s += muisca("m1", p, 250, 1760, 1.35, 1, "dawn", "man", "back") + muisca("m2", p, 540, 1800, 1.55, 1, "dawn", "man", "back", manta=("#2d5a7a", "#e8c06a")) + muisca("m3", p, 840, 1760, 1.3, -1, "dawn", "man", "back", manta=("#7a3a2a", "#e0c070"))
    html, css, tj = NOMBRE(p, "LOS MUISCAS", 300, 118, "#ffcf6e", .45, d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -16) + PARAMO_JS(p, d) + tj
    for k, i in enumerate(("m1", "m2", "m3")): js += PBREATH(i, d, 3, 1.1 + k * .1)
    js += FT("#m3-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -4, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · «una laguna sagrada: Guatavita» (el lago, con rayos de sol)
def s05():
    p = "s05"; d = DUR[p]
    s = LG(p, "dawn", 1010, 5, sun_xy=(540, 880, 74), stars_n=0) + rays(p, 540, 900, 9, "#ffe2b0", .13, 66, 1700)
    s += RINGS_SVG(p, 540, 1260, 4, "#ffe9c0", "ring", 3) + birds(p, 7, 55, 520, 1.0, "#2a3550", "bd", 60)
    html, css, tj = LABELS(p, [("LA LAGUNA SAGRADA", .12, T(p, 1, 13, -.2)), ("GUATAVITA", T(p, 1, 13, .0), d - .45)], 300, 112, "#ffcf6e")
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -30, "power1.inOut") + PARAMO_JS(p, d) + tj + FLOCK(p, .1, d + .3, 7, "bd", -300, 1500, 22, .3)
    js += RINGS_JS(p, 540, 1260, .5, 4, .7, 2.6, 6, .5, "ring", 2.2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · «un nuevo cacique tomaba el mando»: el joven cacique entre los ancianos, a la luz de dos fogatas
def s06():
    p = "s06"; d = DUR[p]
    s = LG(p, "night", 1000, 6, moon_xy=(800, 560, 90))
    s += '<ellipse cx="540" cy="1700" rx="330" ry="46" fill="#1c212e"/><ellipse cx="540" cy="1686" rx="300" ry="36" fill="#3a4156"/>'
    s += muisca("e1", p, 290, 1690, 1.2, 1, "night", "man", "front", manta=("#2d5a7a", "#e8c06a")) + muisca("e2", p, 790, 1690, 1.2, -1, "night", "man", "front", manta=("#7a3a2a", "#e0c070"))
    s += cacique("cq", p, 540, 1682, 1.4, 1, "night", "front", "calm", gold=False) + fogata("fa", p, 90, 1830, 1.15) + fogata("fb", p, 990, 1830, 1.15)
    html, css, tj = NOMBRE(p, "UN NUEVO CACIQUE", 300, 108, "#ffcf6e", .15, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + PARAMO_JS(p, d) + tj + FLAMES("fa", d, .2) + FLAMES("fb", d, .23, .07) + FGLOW(p, d)
    js += ARMS("e1", 125, -20) + ARMS("e2", 20, -125) + PBREATH("cq", d, 4, 1.0) + BLINK("cq", [1.3, 2.9])
    js += FT("#e1-aL", {"rotation": 110, "svgOrigin": "0 0"}, {"rotation": 132, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9)), "immediateRender": False}, 0)
    js += FT("#e2-aR", {"rotation": -110, "svgOrigin": "0 0"}, {"rotation": -132, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9)), "immediateRender": False}, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · «el pueblo entero»: la multitud baja con antorchas
def s07():
    p = "s07"; d = DUR[p]
    s = LG(p, "night", 1010, 7, moon_xy=(230, 720, 90))
    s += ROW(p, "ra", multitud(p, 1290, 10, 71, .5, "#0b101c", "#3a4e9a", "cr", torches=2)) + ROW(p, "rb", multitud(p, 1470, 8, 72, .85, "#080c16", "#3a4e9a", "cr", torches=3)) + ROW(p, "rc", multitud(p, 1690, 6, 73, 1.3, "#05080f", "#3a4e9a", "cr", torches=3))
    html, css, tj = NOMBRE(p, "EL PUEBLO ENTERO", 300, 112, "#ffcf6e", .12, d - .5)
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -24, "power1.inOut") + PARAMO_JS(p, d) + tj + CROWD(p, "cr", d, 1.4, .9) + TORCHES(p, d)
    js += PAR(p, "ra", 40, -40, d) + PAR(p, "rb", 70, -70, d) + PAR(p, "rc", 110, -110, d)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · «a su orilla, antes del amanecer»: la gente reunida junto a las fogatas
def s08():
    p = "s08"; d = DUR[p]
    s = LG(p, "dawn", 1010, 8, sun_xy=(540, 1010, 50), stars_n=30) + fogata("fa", p, 230, 1640, .9) + fogata("fb", p, 840, 1620, .85)
    s += ROW(p, "ra", multitud(p, 1480, 9, 81, .7, "#0b101c", "#7a86a8", "cr", torches=3)) + ROW(p, "rb", multitud(p, 1760, 7, 82, 1.35, "#05080f", "#7a86a8", "cr", torches=3))
    html, css, tj = NOMBRE(p, "ANTES DEL AMANECER", 300, 96, "#ffcf6e", .12, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PARAMO_JS(p, d) + tj + CROWD(p, "cr", d, 1.2, 1.0) + TORCHES(p, d) + FLAMES("fa", d, .2) + FLAMES("fb", d, .22, .1) + FGLOW(p, d)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 9 · «le cubrían el cuerpo con resina»: el cacique desnudo se va oscureciendo de arriba abajo mientras dos ayudantes lo untan
def s09():
    p = "s09"; d = DUR[p]
    s = LG(p, "night", 1010, 9, moon_xy=(850, 650, 90)) + fogata("fa", p, 70, 1860, 1.0) + fogata("fb", p, 1010, 1860, .95)
    s += ('<defs><filter id="s09-fs" x="-60%" y="-60%" width="220%" height="220%" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0.80 0 0 0 0  0 0.72 0 0 0  0.36 0 0 0 0  0 0 0 1 0"/></filter>'
          '<filter id="s09-fr" x="-60%" y="-60%" width="220%" height="220%" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0.26 0 0 0 0.03  0 0.17 0 0 0.01  0 0 0.26 0 0  0 0 0 1 0"/></filter>'
          '<clipPath id="s09-rc"><rect id="s09-rcr" x="0" y="1000" width="1080" height="0"/></clipPath></defs>')
    s += '<g filter="url(#s09-fs)">' + cacique("ca", p, 540, 1770, 1.55, 1, None, "front", "calm", crown=False) + '</g>'
    s += '<g clip-path="url(#s09-rc)"><g filter="url(#s09-fr)">' + cacique("cb", p, 540, 1770, 1.55, 1, None, "front", "calm", crown=False) + '</g></g>'
    s += muisca("a1", p, 190, 1790, 1.25, 1, "night", "man", "front", manta=("#2d5a7a", "#e8c06a")) + muisca("a2", p, 890, 1790, 1.25, -1, "night", "man", "front", manta=("#7a3a2a", "#e0c070"))
    html, css, tj = NOMBRE(p, "RESINA", 300, 128, "#ffcf6e", .15, d - .5)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + PARAMO_JS(p, d) + tj + FLAMES("fa", d, .2) + FLAMES("fb", d, .23, .07) + FGLOW(p, d)
    js += FT("#s09-rcr", {"attr": {"height": 0}}, {"attr": {"height": 900}, "duration": d - 1.0, "ease": "power1.inOut", "immediateRender": True}, .45)
    js += PBREATH("ca", d, 4, 1.0) + PBREATH("cb", d, 4, 1.0) + BLINK("ca", [1.6]) + BLINK("cb", [1.6])
    js += FT("#a1-aR", {"rotation": -95, "svgOrigin": "0 0"}, {"rotation": -125, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .55)), "immediateRender": False}, .3)
    js += FT("#a2-aL", {"rotation": 95, "svgOrigin": "0 0"}, {"rotation": 125, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .55)), "immediateRender": False}, .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 10 · «le soplaban polvo de oro»: un ayudante sopla por una caña y el cacique se vuelve dorado
def s10():
    p = "s10"; d = DUR[p]
    s = LG(p, "dawn", 1010, 10, sun_xy=(540, 960, 52), stars_n=20) + fogata("fa", p, 110, 1840, 1.0)
    s += cacique("cn", p, 730, 1690, 1.35, 1, None, "front", "calm", gold=False) + f'<g id="{p}-gw">' + cacique("cg", p, 730, 1690, 1.35, 1, None, "front", "calm") + '</g>'
    s += muisca("bl", p, 250, 1690, 1.3, 1, "dawn", "man", "side", manta=("#2d5a7a", "#e8c06a"))
    s += '<path d="M300 1368 L590 1428" stroke="#4a3418" stroke-width="16" stroke-linecap="round"/><path d="M300 1368 L590 1428" stroke="#b08a4a" stroke-width="9" stroke-linecap="round"/><circle cx="592" cy="1429" r="9" fill="#4a3418"/>'
    s += glowc(p, 700, 1450, 360, "#ffd27a", .0, 1, "gl") + polvo_oro(p, 596, 1430, 34, 5, "po", 130, 2.0, 5.5)
    html, css, tj = NOMBRE(p, "POLVO DE ORO", 300, 120, "#ffcf6e", .15, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PARAMO_JS(p, d) + tj + FLAMES("fa", d, .2) + FGLOW(p, d) + SHINE("cg", d, .34, .8)
    js += FT(f"#{p}-gw", {"opacity": 0}, {"opacity": 1, "duration": d - .9, "ease": "power1.in"}, .45) + FT(f".{p}-gl", {"opacity": 0}, {"opacity": .75, "duration": d - .6, "ease": "power1.in"}, .45)
    for k in range(4): js += POLVO(p, "po", .3 + k * .45, 1.1, (-20, 130), (-26, 40 + k * 8), .035)
    js += BLINK("cn", [1.1]) + PBREATH("cn", d, 4, 1.0) + PBREATH("cg", d, 4, 1.0) + PBREATH("bl", d, 3, 1.1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · «hasta que brillaba de pies a cabeza»: el cacique dorado, de los pies a la cabeza
def s11():
    p = "s11"; d = DUR[p]
    s = LG(p, "gold", 1010, 11, sun_xy=(540, 900, 66), stars_n=0) + rays(p, 540, 1180, 11, "#ffe9a0", .2, 74, 1900) + glowc(p, 540, 1330, 520, "#ffd27a", .7, 1, "gl")
    s += MV("cq", cacique("cq", p, 0, 0, 1.0, 1, None, "front", "calm")) + estrellitas(p, [(330, 1180, 1.2), (780, 1250, 1.1), (420, 1520, 1.0), (700, 1560, 1.0), (560, 1010, .9), (300, 1400, .8), (800, 1400, .9)], "gt")
    html, css, tj = NOMBRE(p, "DE PIES A CABEZA", 300, 112, "#ffcf6e", T(p, 3, 16, -.2), d - .4)
    js = CAM(p, 2.0, 1.15, 0, 0, -780, -120, "power2.inOut") + PARAMO_JS(p, d) + tj + MOVE("cq", 540, 540, 0, .01, 1760, 1760, 1.5, 1.5, "none") + SHINE("cq", d, .3, .1, .15) + GLINT(p, "gt", d, .3, .17, .2) + PBREATH("cq", d, 4, 1.0) + BLINK("cq", [2.2])
    js += FT(f".{p}-gl", {"opacity": .5}, {"opacity": .95, "duration": .9, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)
