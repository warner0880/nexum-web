
# =========================================================== ESCENAS 23-35 · los españoles lo buscan, el tajo, el derrumbe, el oro dormido y el comienzo de la minihistoria
def STEPS(i, t0, t1, per=.6, amp=24, bob=6):
    """pasos sin mover la figura (la traslación va aparte con MOVE): piernas, brazos y balanceo del cuerpo"""
    n = max(1, int((t1 - t0) / (per / 2)))
    js = FT(f"#{i}-lL", {"rotation": -amp, "svgOrigin": "0 0"}, {"rotation": amp, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True, "immediateRender": False}, round(t0, 3))
    js += FT(f"#{i}-lR", {"rotation": amp, "svgOrigin": "0 0"}, {"rotation": -amp, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True, "immediateRender": False}, round(t0, 3))
    js += FT(f"#{i}-aL", {"rotation": amp * .7, "svgOrigin": "0 0"}, {"rotation": -amp * .7, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True, "immediateRender": False}, round(t0, 3))
    js += FT(f"#{i}-aR", {"rotation": -amp * .7, "svgOrigin": "0 0"}, {"rotation": amp * .7, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True, "immediateRender": False}, round(t0, 3))
    js += FT(f"#{i}-body", {"y": 0}, {"y": -bob, "duration": per / 4, "ease": "sine.inOut", "repeat": n * 2, "yoyo": True, "immediateRender": False}, round(t0, 3))
    return js

# ---------------------------------------------------------------- 23 · «Expediciones enteras»: una columna de soldados cruza el páramo
def s23():
    p = "s23"; d = DUR[p]
    s = BG_ANDES(p, "dawn", 23, (700, 740, 66)) + '<rect y="1640" width="1080" height="280" fill="#0f1a24"/><path d="M-40 1640 Q300 1600 560 1640 T1120 1630 L1120 1700 L-40 1700Z" fill="#1c2a36"/>'
    s += frailejon(110, 1800, 1.6, cls=f"{p}-fr") + frailejon(960, 1830, 1.9, cls=f"{p}-fr") + frailejon(520, 1880, 2.2, cls=f"{p}-fr")
    spec = [("m1", -150, 1230, 1540, .8), ("m2", -420, 1020, 1590, .92), ("m3", -690, 820, 1650, 1.04), ("m4", -960, 600, 1710, 1.16)]
    for i, x0, x1, y, sc_ in spec: s += MV(i, conquistador(i, p, 0, 0, 1.0, 1, "dusk", "side", "calm", beard=True))
    html, css, tj = NOMBRE(p, "EXPEDICIONES", 300, 124, "#ffcf6e", .12, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + ANDES_JS(p, d) + tj
    for i, x0, x1, y, sc_ in spec: js += MOVE(i, x0, x1, 0, d, y, y, sc_, sc_, "none") + STEPS(i, 0, d, .66, 22, 6)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · «se perdieron buscando»: la niebla se los traga
def s24():
    p = "s24"; d = DUR[p]
    s = BG_ANDES(p, "dawn", 24, (540, 800, 60), flock=False) + scrim(p, 700, 1120, .42) + '<rect y="1620" width="1080" height="300" fill="#0f1a24"/>'
    s += MV("a1", conquistador("a1", p, 0, 0, 1.0, 1, "dusk", "front", "scared")) + MV("a2", conquistador("a2", p, 0, 0, 1.0, -1, "dusk", "side", "calm")) + MV("a3", conquistador("a3", p, 0, 0, 1.0, 1, "dusk", "back", "calm"))
    s += fog(p, [1250, 1400, 1550, 1700], .45, "#e8dcd0", "fogc", 24)
    s += "".join(f'<text class="{p}-q" x="{x}" y="{y}" font-family="Oswald,sans-serif" font-weight="700" font-size="{sz}" fill="#ffe08a" stroke="#3a2a10" stroke-width="5" paint-order="stroke" text-anchor="middle" opacity="0">?</text>' for x, y, sz in ((300, 1235, 110), (560, 1215, 130), (800, 1245, 100)))
    html, css, tj = NOMBRE(p, "SE PERDIERON", 300, 124, "#ffcf6e", .1, d - .45)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + ANDES_JS(p, d) + tj + FT(f".{p}-fogc", {"x": -90, "opacity": .2}, {"x": 90, "opacity": .75, "duration": d, "ease": "none"}, 0)
    js += MOVE("a1", 300, 300, 0, d, 1680, 1680, 1.2, 1.2, "none") + MOVE("a2", 800, 800, 0, d, 1660, 1660, 1.15, 1.15, "none") + MOVE("a3", 560, 560, 0, d, 1560, 1560, .9, .9, "none")
    js += SWING("#a1-head", -12, 12, .8, d) + SWING("#a2-head", 14, -14, .9, d, .2) + SWING("#a3-head", -16, 16, .7, d, .1) + PBREATH("a1", d, 3, 1.1)
    js += FT(f".{p}-q", {"opacity": 0, "y": 20}, {"opacity": 1, "y": -30, "duration": .5, "stagger": .3, "ease": "power2.out", "immediateRender": False}, .35)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 25 · «una ciudad de oro»: el espejismo
def s25():
    p = "s25"; d = DUR[p]
    s = BG_ANDES(p, "gold", 25, (540, 880, 70), flock=False) + glowc(p, 540, 700, 420, "#ffd27a", .5, 1, "gl")
    s += ciudad_oro(p, 540, 830, .62, "cd", 0) + '<rect y="1640" width="1080" height="280" fill="#241408"/>'
    s += MV("b1", conquistador("b1", p, 0, 0, 1.0, 1, None, "back", "calm")) + MV("b2", conquistador("b2", p, 0, 0, 1.0, 1, None, "back", "calm"))
    s += estrellitas(p, [(330, 640, 1.1), (760, 620, 1.0), (540, 520, 1.2)], "gt")
    html, css, tj = NOMBRE(p, "CIUDAD DE ORO", 300, 120, "#ffcf6e", T(p, 8, 5, -.05), d - .45)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -14) + ANDES_JS(p, d) + tj + FT(f".{p}-cd", {"opacity": 0}, {"opacity": .95, "duration": .8, "ease": "power2.out"}, .1) + FT(f".{p}-gl", {"opacity": .2}, {"opacity": .8, "duration": .8, "yoyo": True, "repeat": 2, "ease": "sine.inOut"}, 0)
    js += MOVE("b1", 300, 300, 0, d, 1780, 1780, 1.3, 1.3, "none") + MOVE("b2", 800, 800, 0, d, 1800, 1800, 1.4, 1.4, "none") + PBREATH("b1", d, 3, 1.0) + PBREATH("b2", d, 3, 1.1) + GLINT(p, "gt", d, .34, .2, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · «que nunca encontraron»: un morrión abandonado en el barro
def morrion(x, y, s=1.0, rot=0, cls=None):
    c = f' class="{cls}"' if cls else ""
    gid = f"mr{int(x)}{int(y)}"
    return (f'<g{c} transform="translate({x},{y}) rotate({rot}) scale({s})"><defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{STEEL_HI}"/><stop offset=".5" stop-color="{STEEL}"/><stop offset="1" stop-color="{STEEL_DK}"/></linearGradient></defs>'
            f'<ellipse cx="0" cy="6" rx="110" ry="18" fill="#000" opacity=".4"/><path d="M-70 0 Q-74 -80 0 -92 Q74 -80 70 0Z" fill="url(#{gid})" stroke="{STEEL_DK}" stroke-width="3"/>'
            f'<path d="M-118 -4 Q-70 24 0 16 Q70 24 118 -4 Q70 -14 0 -16 Q-70 -14 -118 -4Z" fill="url(#{gid})" stroke="{STEEL_DK}" stroke-width="3"/><path d="M0 -92 Q8 -120 0 -134 Q-8 -120 0 -92Z" fill="{STEEL_DK}"/>'
            f'<path d="M-52 -62 Q-30 -78 -6 -78" stroke="#fff" stroke-width="5" fill="none" opacity=".45" stroke-linecap="round"/><path d="M-30 -40 L-20 -10 M20 -50 L34 -14" stroke="#7a4a2a" stroke-width="4" opacity=".6"/></g>')

def s26():
    p = "s26"; d = DUR[p]
    s = LG(p, "night", 1010, 26, moon_xy=(830, 700, 84), flank=False) + '<path d="M-40 1380 Q300 1340 560 1380 T1120 1370 L1120 1920 L-40 1920Z" fill="#1a1410"/><path d="M-40 1380 Q300 1340 560 1380 T1120 1370" stroke="#3a2a1e" stroke-width="6" fill="none"/>'
    s += '<ellipse cx="540" cy="1640" rx="420" ry="60" fill="#0e0a07" opacity=".7"/>' + morrion(500, 1640, 2.3, -8, f"{p}-mo")
    s += '<g class="s26-sw"><path d="M760 1700 L770 1380" stroke="#7a8696" stroke-width="12" stroke-linecap="round"/><rect x="730" y="1380" width="80" height="10" rx="4" fill="#8a6a2a"/><circle cx="770" cy="1362" r="14" fill="#8a6a2a"/></g>'
    s += fog(p, [1500, 1700], .4, "#9fb4d8", "fogb", 26)
    html, css, tj = NOMBRE(p, "NUNCA LA ENCONTRARON", 300, 82, "#ffcf6e", .15, d - .45)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -14) + PARAMO_JS(p, d) + tj + FOG(p, 120) + FT(f".{p}-mo", {"rotation": -8, "svgOrigin": "500 1640"}, {"rotation": -4, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- el tajo (s27-s29)
def pico(x, y, s=1.0, rot=0, cls=None):
    c = f' class="{cls}"' if cls else ""
    return f'<g{c} transform="translate({x},{y}) rotate({rot}) scale({s})"><rect x="-5" y="-130" width="10" height="150" rx="4" fill="#6a4426"/><path d="M-66 -128 Q0 -170 66 -128 Q0 -146 -66 -128Z" fill="{STEEL}" stroke="{STEEL_DK}" stroke-width="3"/></g>'

def TAJO(p, pal="dawn", seed=27, op=0.0):
    """colina del borde del cráter con un tajo en V por el que se ve la laguna; el tajo es .{p}-cut (escala Y), la colina .{p}-hill"""
    s = LG(p, pal, 1010, seed, sun_xy=(540, 930, 60) if pal == "dawn" else None, moon_xy=(840, 640, 84) if pal == "night" else None, flank=False, stars_n=0 if pal == "dawn" else 60)
    s += (f'<path class="{p}-hill" d="M-40 1280 Q200 1250 440 1290 L500 1300 L580 1300 L640 1290 Q880 1250 1120 1280 L1120 1920 L-40 1920Z" fill="#4a3424"/>'
          f'<path class="{p}-hill" d="M-40 1280 Q200 1250 440 1290 L500 1300 L580 1300 L640 1290 Q880 1250 1120 1280" stroke="#8a6a44" stroke-width="8" fill="none"/>'
          f'<g class="{p}-cut" opacity="{op}"><defs><linearGradient id="{p}-cg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9ad0e0"/><stop offset="1" stop-color="#2a6a86"/></linearGradient></defs>'
          f'<path d="M430 1290 L650 1290 L600 1860 L480 1860Z" fill="url(#{p}-cg)"/><path d="M430 1290 L480 1860 M650 1290 L600 1860" stroke="#2a1a10" stroke-width="10" fill="none"/></g>')
    return s

# ---------------------------------------------------------------- 27 · «abrieron un tajo en la montaña»
def s27():
    p = "s27"; d = DUR[p]
    s = TAJO(p, "dawn", 27, 1) + ''.join(f'<g id="{p}-hole{k}"></g>' for k in range(0))
    s += MV("w1", man("w1", p, 0, 0, 1.0, "side", "calm", "dusk", True, "#d8d2c0", "#3b3029")) + MV("w2", man("w2", p, 0, 0, 1.0, "side", "calm", "dusk", True, "#cfc09a", "#3b3029", flip=-1))
    s += pico(0, 0, 1.0, 0, f"{p}-pk1") + pico(0, 0, 1.0, 0, f"{p}-pk2")
    s += "".join(f'<ellipse class="{p}-ds" cx="{x}" cy="1300" rx="40" ry="28" fill="#d8c0a0" opacity="0"/>' for x in (420, 470, 610, 660, 520, 580))
    html, css, tj = NOMBRE(p, "UN TAJO", 300, 128, "#ffcf6e", T(p, 9, 3, -.1), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + PARAMO_JS(p, d) + tj
    js += FT(f".{p}-cut", {"scaleY": .02, "scaleX": .3, "svgOrigin": "540 1290"}, {"scaleY": 1, "scaleX": 1, "duration": d - .5, "ease": "power1.inOut", "immediateRender": True}, .3)
    js += MOVE("w1", 250, 250, 0, d, 1340, 1340, 1.0, 1.0, "none") + MOVE("w2", 830, 830, 0, d, 1340, 1340, 1.0, 1.0, "none")
    js += FT(f".{p}-pk1", {"x": 300, "y": 1130, "rotation": -50}, {"rotation": 20, "duration": .45, "ease": "power2.in", "yoyo": True, "repeat": max(1, int(d / .45)), "immediateRender": True}, 0)
    js += FT(f".{p}-pk2", {"x": 780, "y": 1130, "rotation": 50}, {"rotation": -20, "duration": .45, "ease": "power2.in", "yoyo": True, "repeat": max(1, int(d / .45)), "immediateRender": True}, .2)
    js += FT(f".{p}-ds", {"opacity": 0, "y": 0, "scale": .4}, {"opacity": .7, "y": -60, "scale": 1.3, "duration": .7, "stagger": .22, "ease": "power1.out", "yoyo": True, "repeat": 2, "immediateRender": False}, .6)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · «para vaciar la laguna»: el agua se derrama por el tajo
def s28():
    p = "s28"; d = DUR[p]
    s = TAJO(p, "dawn", 28, 1)
    s += "".join(f'<path class="{p}-st" d="M{x} 1290 L{x - dx} 1870" stroke="#e8f6ff" stroke-width="{w}" stroke-linecap="round" stroke-dasharray="70 80" opacity=".8"/>' for x, dx, w in ((510, 8, 26), (545, 0, 34), (580, -8, 26)))
    s += "".join(f'<ellipse class="{p}-fm" cx="{x}" cy="1880" rx="{r}" ry="{r*.5:.0f}" fill="#fff" opacity=".7"/>' for x, r in ((470, 60), (540, 90), (610, 60)))
    html, css, tj = NOMBRE(p, "VACIAR LA LAGUNA", 300, 104, "#ffcf6e", .12, d - .45)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -16) + PARAMO_JS(p, d) + tj + FT(f".{p}-st", {"strokeDashoffset": 0}, {"strokeDashoffset": -450, "duration": d, "ease": "none", "stagger": .05}, 0)
    js += FT(f".{p}-fm", {"scale": .8, "opacity": .5}, {"scale": 1.25, "opacity": .85, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .3)), "stagger": .06}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · «pero un derrumbe lo tapó»
def s29():
    p = "s29"; d = DUR[p]
    s = TAJO(p, "dawn", 29, 1)
    rocks = [(440, 1380, 1.0), (640, 1420, 1.1), (540, 1500, 1.3), (470, 1640, 1.0), (610, 1700, 1.2), (540, 1800, 1.1)]
    for k, (x, y, sc_) in enumerate(rocks): s += f'<g class="{p}-rk" opacity="0">{boulder(x, y, sc_, "#5a4230", "#b08a5a")}</g>'
    s += "".join(glowc(p, x, y, 190, "#e8d0b0", 0, 30 + k, "ds") for k, (x, y) in enumerate(((420, 1360), (660, 1400), (540, 1560), (540, 1760))))
    html, css, tj = NOMBRE(p, "UN DERRUMBE", 300, 124, "#ffcf6e", .12, d - .45)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + PARAMO_JS(p, d) + tj + SHAKE(p, .35, 16, 10, .05)
    js += FT(f".{p}-rk", {"y": -900, "opacity": 1}, {"y": 0, "duration": .5, "ease": "power2.in", "stagger": .17, "immediateRender": True}, .2)
    js += FT(f".{p}-ds", {"opacity": 0, "scale": .5, "svgOrigin": "540 1550"}, {"opacity": .8, "scale": 1.5, "duration": .9, "ease": "power1.out", "stagger": .17, "immediateRender": False}, .6)
    js += FT(f".{p}-ds", {"opacity": .8}, {"opacity": 0, "duration": .7, "ease": "power1.in", "stagger": .17, "immediateRender": False}, 1.3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · «Y dicen que, en el fondo,»: la laguna, quieta, bajo la luna
def s30():
    p = "s30"; d = DUR[p]
    s = LG(p, "night", 1010, 30, moon_xy=(900, 770, 90)) + RINGS_SVG(p, 540, 1380, 4, "#9fb7d9", "ring", 3) + glowc(p, 540, 1400, 380, "#ffd27a", .0, 1, "gl")
    html, css, tj = NOMBRE(p, "EN EL FONDO", 300, 124, "#ffcf6e", .15, d - .5)
    js = CAM(p, 1.0, 1.25, 0, 0, 0, -50, "power1.inOut") + PARAMO_JS(p, d) + tj + SHIM(p) + RINGS_JS(p, 540, 1380, .2, 4, .6, 2.2, 6, .5, "ring", 2.0) + FT(f".{p}-gl", {"opacity": 0}, {"opacity": .6, "duration": d - .3, "ease": "power1.in"}, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · «aún duerme el oro de los caciques.»: el lecho con el oro y un cacique dormido
def s31():
    p = "s31"; d = DUR[p]
    s = defs(p, "night") + agua_fondo(p, False, 31, 1620)
    s += pila_oro(p, 540, 1640, 1.45, 31, "gd", 18, True) + pila_oro(p, 170, 1690, .8, 32, "ge", 8, False) + pila_oro(p, 920, 1690, .85, 33, "ge", 8, False)
    s += '<g id="s31-sl" opacity=".8"><g transform="translate(540,1450) rotate(-84) scale(.82)">' + cacique("sl", p, 0, 0, 1.0, 1, None, "front", "calm", crown=True) + '</g></g>'
    s += "".join(f'<text class="{p}-z" x="{x}" y="{y}" font-family="Oswald,sans-serif" font-weight="700" font-size="{sz}" fill="#ffe9a0" opacity="0">z</text>' for x, y, sz in ((760, 1280, 70), (830, 1200, 96), (900, 1100, 120)))
    html, css, tj = NOMBRE(p, "EL ORO DUERME", 300, 120, "#ffcf6e", T(p, 10, 8, -.2), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + tj + FT(f".{p}-sh", {"x": -30}, {"x": 30, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-pt", {"y": 0}, {"y": -160, "duration": d, "ease": "none", "stagger": .03}, 0)
    js += TWINKLE(p, "gd", d, .7, .6, .1) + TWINKLE(p, "ge", d, .72, .6, .12) + SHINE("sl", d, .5, .1) + FT("#s31-sl", {"y": 0}, {"y": -10, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.4))}, 0)
    js += FT(f".{p}-z", {"opacity": 0, "y": 20}, {"opacity": .9, "y": -50, "duration": 1.0, "stagger": .5, "ease": "sine.out", "immediateRender": False}, .7)
    return wrap(p, s, js, html, css)

# =============================================================== MINIHISTORIA (luz ámbar)
# ---------------------------------------------------------------- 32 · tarjeta MINIHISTORIA
def s32():
    p = "s32"; d = DUR[p]
    s = LG(p, "amber", 1010, 32, sun_xy=(540, 960, 60), stars_n=0) + DARK(.18) + glowc(p, 540, 1300, 420, "#ffcf7a", .5, 1, "gl")
    s += RINGS_SVG(p, 540, 1380, 3, "#ffe0a0", "ring", 3) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + PARAMO_JS(p, d) + SHIM(p) + RINGS_JS(p, 540, 1380, .2, 3, .5, 1.6, 6, .5, "ring", 1.8)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "power2.out"}, .15)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .4, "ease": "back.out(1.5)"}, .05) + TO(f"#{p}-title", {"opacity": 0, "duration": .25}, round(d - .3, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · «unos campesinos vieron»
def s33():
    p = "s33"; d = DUR[p]
    s = LG(p, "amber", 1010, 33, sun_xy=(540, 960, 56), stars_n=0)
    s += CAMP("k1", p, 230, 1740, 1.3, "back", "calm", "amber", 1) + CAMP("k2", p, 560, 1780, 1.5, "back", "calm", "amber", 1, ("#2d5a7a", "#e8c06a")) + CAMP("k3", p, 880, 1740, 1.3, "back", "calm", "amber", 1, ("#8a3a2a", "#e0c070"))
    html, css, tj = NOMBRE(p, "UNOS CAMPESINOS", 300, 112, "#ffd27a", .3, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + PARAMO_JS(p, d) + tj + SHIM(p)
    for k, i in enumerate(("k1", "k2", "k3")): js += PBREATH(i, d, 3, 1.1 + k * .1)
    js += FT("#k2-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -4, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 34 · «salir de la laguna a»: la superficie se abomba y brilla
def s34():
    p = "s34"; d = DUR[p]
    s = LG(p, "amber", 1010, 34, sun_xy=(540, 960, 52), stars_n=0) + glowc(p, 540, 1400, 440, "#ffd27a", .0, 1, "gl") + RINGS_SVG(p, 540, 1420, 4, "#ffe9c0", "ring", 3)
    s += estrellitas(p, [(470, 1330, 1.2), (620, 1380, 1.1), (540, 1260, 1.3)], "gt")
    html, css, tj = NOMBRE(p, "SALÍA DEL AGUA", 300, 112, "#ffd27a", .2, d - .5)
    js = CAM(p, 1.0, 1.18, 0, 0, 0, -26, "power1.inOut") + PARAMO_JS(p, d) + tj + SHIM(p) + RINGS_JS(p, 540, 1420, 0, 4, .35, 1.6, 6, .6, "ring", 2.0)
    js += FT(f".{p}-gl", {"opacity": 0}, {"opacity": .85, "duration": d - .2, "ease": "power1.in"}, 0) + GLINT(p, "gt", d, .3, .2, .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · «un hombre cubierto de oro.»
def s35():
    p = "s35"; d = DUR[p]
    s = LG(p, "amber", 1010, 35, sun_xy=(540, 960, 52), stars_n=0) + glowc(p, 540, 1380, 480, "#ffd27a", .6, 1, "gl")
    s += f'<defs>{CLIPR("s35-cl", 0, 1590)}</defs><g clip-path="url(#s35-cl)">' + MV("cq", cacique("cq", p, 0, 0, 1.0, 1, None, "front", "calm")) + '</g>'
    s += RINGS_SVG(p, 540, 1600, 3, "#ffe9c0", "ring", 3) + CAMP("k1", p, 120, 1840, 1.3, "back", "calm", "amber", 1) + CAMP("k3", p, 960, 1840, 1.3, "back", "calm", "amber", 1, ("#8a3a2a", "#e0c070"))
    s += estrellitas(p, [(380, 1300, 1.1), (700, 1280, 1.1), (420, 1480, .9), (660, 1500, .9)], "gt")
    html, css, tj = NOMBRE(p, "CUBIERTO DE ORO", 300, 112, "#ffd27a", T(p, 11, 12, -.15), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + PARAMO_JS(p, d) + tj + SHIM(p) + MOVE("cq", 540, 540, 0, d - .3, 2060, 1640, 1.5, 1.5, "power2.out") + SHINE("cq", d, .34, .5) + GLINT(p, "gt", d, .3, .2, .4)
    js += RINGS_JS(p, 540, 1600, 0, 3, .45, 1.8, 6, .6, "ring", 2.0) + PBREATH("cq", d, 4, 1.0) + FT(f".{p}-gl", {"opacity": .3}, {"opacity": .85, "duration": .8, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)
