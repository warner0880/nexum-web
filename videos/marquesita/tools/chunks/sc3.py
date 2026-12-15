# =========================================================== ESCENAS 20-31 · los rebaños giran, nace la ciénaga, el tesoro, la minihistoria del pescador
def GROUND(p, seed=3, cx=540, cy=1280, c0="#566032", c1="#232b14", trail=None):
    """suelo de sabana visto desde arriba (para planos cenitales): degradado radial, matas de pasto y, opcional, el sendero pisoteado (trail = radio)"""
    r = R(seed)
    g = (f'<defs><radialGradient id="{p}-gd" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="1150"><stop offset="0" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/></radialGradient></defs>'
         f'<rect width="1080" height="1920" fill="url(#{p}-gd)"/>')
    for k in range(90):
        x, y = r.randint(0, 1080), r.randint(0, 1920); l = r.randint(10, 30)
        g += f'<path d="M{x} {y} l{r.randint(-6, 6)} {-l} M{x + 8} {y} l{r.randint(-6, 6)} {-l + 6}" stroke="{r.choice(["#7a8a46", "#3a4420", "#8a8a4e"])}" stroke-width="3" stroke-linecap="round" opacity=".55"/>'
    if trail: g += f'<circle cx="{cx}" cy="{cy}" r="{trail}" fill="none" stroke="#6a4c2a" stroke-opacity=".5" stroke-width="150"/><circle cx="{cx}" cy="{cy}" r="{trail}" fill="none" stroke="#a88050" stroke-opacity=".3" stroke-width="70"/>'
    return g

def UWJS(p, d, amp=40):
    """movimiento de fondo submarino: haces de luz que derivan, partículas que suben, algas que se mecen"""
    return (FT(f".{p}-sh", {"x": -amp}, {"x": amp, "duration": d, "ease": "sine.inOut"}, 0)
            + FT(f".{p}-pt", {"y": 0}, {"y": -90, "duration": d, "ease": "none"}, 0)
            + FT(f".{p}-al", {"x": -8}, {"x": 8, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.6))}, 0))

def BURB(p, d, cls="bb", rise=520, per=2.0):
    return (FT(f".{p}-{cls}", {"y": 0, "opacity": 0}, {"y": -rise, "opacity": .9, "duration": per, "stagger": .2, "ease": "none", "repeat": max(1, int(d / per)), "immediateRender": False}, 0))

def DUST(p, cx, cy, t0, n=8, seed=4, cls="dp", dur=1.1):
    return (nube_p(p, cx, cy, n, seed, "#8a6a44", cls, 40, 90, 200),
            FT(f".{p}-{cls}", {"scale": .2, "opacity": 0, "svgOrigin": "0 0"}, {"scale": 1.25, "opacity": .55, "duration": dur, "ease": "power2.out", "stagger": .05, "immediateRender": False}, round(t0, 3))
            + TO(f".{p}-{cls}", {"opacity": 0, "duration": .7, "stagger": .05}, round(t0 + dur * .7, 3)))

# ---------------------------------------------------------------- 20 · entonces reunió sus rebaños frente a su casa (los rebaños llegan de todas partes)
def s20():
    p = "s20"; d = DUR[p]
    s = BG_LLANO(p, 20, 1170, (880, 640, 90), palms=((90, .9), (640, .45))) + finca(f"{p}f", p, 800, 1310, .95, True)
    plan = [("c4", 1250, .45, 1, -150, 480, 0), ("c1", 1330, .55, -1, 1250, 880, .1), ("c5", 1335, .6, 1, -260, 590, .2), ("c2", 1410, .75, -1, 1350, 700, .15),
            ("c7", 1480, .85, 1, -300, 560, .3), ("c3", 1510, .95, -1, 1460, 860, .05), ("c6", 1590, 1.1, -1, 1500, 800, .25)]
    for k, (i, y, sc_, fl, x0, x1, dl) in enumerate(plan):
        c = COWC[k % 5]; s += MV(i, cow(i, p, 0, 0, 1.0, fl, c[0], c[1], "night"))
    dsv, djs = DUST(p, 700, 1580, .5, 9, 21)
    s += dsv + MV("mq", marquesita("mq", p, 0, 0, 1.0, 1, None, "front", "calm"))
    html, css, tj = NOMBRE(p, "REUNIÓ SUS REBAÑOS", 300, 100, "#ffcf6e", .4, d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + LLJS(p, d) + tj + djs + ARMS("mq", 125, -125)
    for k, (i, y, sc_, fl, x0, x1, dl) in enumerate(plan):
        js += MOVE(i, x0, x1, dl, d - .3, y, y, sc_, sc_, "power2.out") + COW(i, d, k * .3)
    js += MOVE("mq", 300, 300, 0, d, 1730, 1730, 1.55, 1.55, "none") + BLINK("mq", [1.1]) + PBREATH("mq", d, 4, 1.0) + TALK("mq", d, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · …y los hizo girar dos días enteros (desde el aire, el hato gira alrededor de la hacienda; el día y la noche pasan)
def s21():
    p = "s21"; d = DUR[p]
    s = GROUND(p, 21, 540, 1290, trail=400) + hacienda_cenit(p, 540, 1290, .85) + hato_cenit(p, 540, 1290, 400, 14, 2, "hz")
    s += f'<rect class="{p}-dk" width="1080" height="1920" fill="#02081a" opacity="0"/>'
    html, css, tj = NOMBRE(p, "DOS DÍAS", 300, 124, "#ffcf6e", T(p, 7, 12, -.15), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + tj
    js += FT(f".{p}-hz", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 250, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-dk", {"opacity": 0}, {"opacity": .72, "duration": .55, "ease": "sine.inOut"}, .35) + TO(f".{p}-dk", {"opacity": 0, "duration": .5, "ease": "sine.inOut"}, 1.2) + TO(f".{p}-dk", {"opacity": .72, "duration": .5, "ease": "sine.inOut"}, 1.9)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 22 · los animales dieron vueltas y vueltas (más cerca y más rápido, con polvo)
def s22():
    p = "s22"; d = DUR[p]
    s = GROUND(p, 22, 540, 1250, "#6a6a3a", "#2a3016", trail=470) + hacienda_cenit(p, 540, 1250, .62) + hato_cenit(p, 540, 1250, 470, 12, 3, "hz", sc=1.3) + hato_cenit(p, 540, 1250, 290, 7, 8, "hy", sc=1.05)
    s += f'<circle class="{p}-tr" cx="540" cy="1250" r="470" fill="none" stroke="#c9a074" stroke-opacity=".2" stroke-width="90" stroke-linecap="round" stroke-dasharray="1 150"/>'
    s += f'<rect width="1080" height="1920" fill="#02081a" opacity=".28"/>'
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -18)
    js += FT(f".{p}-hz", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 360, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-hy", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -420, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-tr", {"rotation": 0, "svgOrigin": "540 1250"}, {"rotation": -300, "duration": d, "ease": "none"}, 0) + PULSE(f".{p}-tr", d, .5, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 23 · …hasta que se formó la ciénaga de La Sierpe (el agua brota del centro y se traga la hacienda)
def s23():
    p = "s23"; d = DUR[p]
    s = GROUND(p, 23, 540, 1250, "#566032", "#232b14", trail=400) + hacienda_cenit(p, 540, 1250, .85) + hato_cenit(p, 540, 1250, 400, 14, 5, "hz")
    s += agua_crece(p, 540, 1250, 640, "aw") + glowc(p, 540, 1250, 520, "#bfe6f0", .0, 1, "gl")
    s += f'<rect width="1080" height="1920" fill="#02081a" opacity=".3"/>'
    html, css = TITLE2(p, "LA CIÉNAGA", "DE LA SIERPE", 292, 104, "#f6f1de", "#9fe0d8")
    tm = T(p, 8, 11, -.25)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + TIN(f"#{p}-t", tm, d - .6)
    js += FT(f".{p}-hz", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 170, "duration": d, "ease": "power1.out"}, 0)
    js += FT(f".{p}-aw", {"scale": .05, "opacity": 0, "svgOrigin": "0 0"}, {"scale": 1, "opacity": .97, "duration": 2.3, "ease": "power2.inOut"}, .3)
    js += FT(f".{p}-awr", {"scale": .3, "opacity": 0, "svgOrigin": "0 0"}, {"scale": 1.15, "opacity": .6, "duration": 1.7, "stagger": .32, "ease": "power1.out", "immediateRender": False}, .9) + TO(f".{p}-awr", {"opacity": 0, "duration": .9, "stagger": .2}, 2.4)
    js += FT(f".{p}-gl", {"opacity": 0}, {"opacity": .55, "duration": 1.6, "ease": "sine.inOut"}, 1.2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · dicen que en el centro del agua… (la ciénaga quieta guarda un brillo dorado)
def s24():
    p = "s24"; d = DUR[p]
    s = CIE(p, 24, (850, 640, 90), 540) + glowc(p, 540, 1330, 420, "#ffcf6e", .0, 1, "gd") + RINGS_SVG(p, 540, 1330, 3, "#ffe7a8", "ring", 3) + fireflies(p, 9, 24, 1100, 1750)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -22) + FOG(p, 120) + SHIM(p) + PAR(p, "far", -14, 14) + FIRE(p, 9)
    js += FT(f".{p}-gd", {"opacity": 0}, {"opacity": .75, "duration": 1.1, "ease": "sine.inOut"}, .25) + PULSE(f".{p}-gd", d, .55, .8)
    js += RINGS_JS(p, 540, 1330, .5, 3, .45, 1.8, 7, .55, "ring", 2.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · …quedaron enterrados su tesoro (el cofre y el oro en el fondo)
def s25():
    p = "s25"; d = DUR[p]
    s = agua_fondo(p, False, 25, 1580) + glowc(p, 540, 1380, 560, "#ffcf6e", .55, 1, "gl")
    s += coin_pile(p, 170, 1590, 1.6, 30, 4) + coin_pile(p, 900, 1600, 1.5, 28, 6) + chest(p, 540, 1590, 2.5)
    s += "".join(sparkle(p, x, y, z, "spk") for x, y, z in ((360, 1330, 1.4), (700, 1290, 1.7), (540, 1160, 1.2), (190, 1450, 1.0), (880, 1470, 1.3)))
    s += burbujas(p, 10, 80, 1000, 1000, 1500, 25, "bb")
    html, css, tj = NOMBRE(p, "EL TESORO", 300, 124, "#ffcf6e", T(p, 9, 10, -.25), d - .6)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -16) + UWJS(p, d) + BURB(p, d) + tj + PULSE(f".{p}-gl", d, .5, .9)
    js += FT(f".{p}-spk", {"opacity": 0, "scale": .2}, {"opacity": 1, "scale": 1.2, "duration": .4, "stagger": .25, "ease": "back.out(2)", "yoyo": True, "repeat": 3}, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · …y el secreto de la vida eterna (el reloj de arena que no se acaba, brillando bajo el agua)
def s26():
    p = "s26"; d = DUR[p]
    s = agua_fondo(p, False, 26, 1640) + glowc(p, 540, 1380, 620, "#ffe08a", .6, 1, "gl") + reloj_arena("rl", p, 540, 1650, 1.8, level=.95) + coin_pile(p, 190, 1650, 1.2, 22, 8) + coin_pile(p, 890, 1650, 1.1, 20, 9)
    s += burbujas(p, 10, 60, 1020, 900, 1500, 26, "bb") + "".join(sparkle(p, x, y, z, "spk") for x, y, z in ((360, 1260, 1.2), (730, 1180, 1.5), (540, 1050, 1.0)))
    html, css, tj = NOMBRE(p, "EL SECRETO", 300, 124, "#ffe08a", T(p, 9, 13, -.25), d - .6)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -16) + UWJS(p, d) + BURB(p, d) + tj + PULSE(f".{p}-gl", d, .5, .8) + PULSE("#rl-gl", d, .55, .9)
    js += FT("#rl-top", {"scaleY": 1, "svgOrigin": "0 -176"}, {"scaleY": .7, "duration": d, "ease": "none"}, 0) + FT("#rl-bot", {"scaleY": .3, "svgOrigin": "0 -26"}, {"scaleY": .62, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-spk", {"opacity": 0, "scale": .2}, {"opacity": 1, "scale": 1.2, "duration": .4, "stagger": .3, "ease": "back.out(2)", "yoyo": True, "repeat": 3}, .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · tarjeta MINIHISTORIA (ciénaga ámbar con una canoa lejana y su farol)
def s27():
    p = "s27"; d = DUR[p]
    s = CIE(p, 27, (800, 560, 96), 800, pal="amber") + DARK(.2) + MV("cn", canoe("cn", p, 0, 0, 1.0, 1, "amber", True, True, True, True))
    s += fireflies(p, 12, 41, 1100, 1750) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FOG(p, 110) + SHIM(p) + FIRE(p, 12) + MOVE("cn", 430, 520, 0, d, 1380, 1380, .9, .9, "none")
    js += FT("#cnl-lamp", {"opacity": .8}, {"opacity": 1, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .22)}, 0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "power2.out"}, .15)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .4, "ease": "back.out(1.5)"}, .05) + TO(f"#{p}-title", {"opacity": 0, "duration": .25}, round(d - .3, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · un pescador remó hasta el centro de la ciénaga
def s28():
    p = "s28"; d = DUR[p]
    s = CIE(p, 28, (830, 620, 96), 830, pal="amber") + fireflies(p, 9, 28, 1100, 1750)
    rip = f'<ellipse class="{p}-rp" cx="0" cy="34" rx="250" ry="20" fill="none" stroke="#ffe0a0" stroke-width="3" opacity=".6"/><ellipse class="{p}-rp" cx="0" cy="34" rx="200" ry="14" fill="none" stroke="#ffe0a0" stroke-width="3" opacity=".4"/>'
    s += MV("cn", rip + canoe("cn", p, 0, 0, 1.0, 1, "amber", True, True, True, True, look="side"))
    html, css, tj = NOMBRE(p, "UN PESCADOR", 300, 118, "#ffd27a", T(p, 10, 5, -.35), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FOG(p, 120) + SHIM(p) + PAR(p, "far", -14, 14) + FIRE(p, 9) + tj
    js += MOVE("cn", 90, 800, 0, d, 1500, 1470, 1.4, 1.4, "sine.inOut") + FT("#cn", {"rotation": -1.6, "svgOrigin": "0 0"}, {"rotation": 1.6, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / 1.3)}, 0)
    js += SWING("#cn-rod", -7, 9, .9, d, 0, "34 -44") + FT("#cnl-lamp", {"opacity": .75}, {"opacity": 1, "duration": .25, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .25)}, 0)
    js += FT(f".{p}-rp", {"scaleX": .8, "opacity": .7, "svgOrigin": "0 34"}, {"scaleX": 1.5, "opacity": 0, "duration": 1.0, "stagger": .5, "ease": "power1.out", "repeat": int(d / 1.0), "immediateRender": False}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · el agua estaba quieta (silencio; la canoa, diminuta, en un espejo)
def s29():
    p = "s29"; d = DUR[p]
    s = CIE(p, 29, (540, 640, 100), 540, pal="amber", fogy=(1000, 1200)) + MV("cn", canoe("cn", p, 0, 0, 1.0, 1, "amber", True, True, True, True, look="front"))
    s += glowc(p, 540, 1230, 400, "#ffd27a", .25, 1, "gl")
    html, css, tj = NOMBRE(p, "AGUA QUIETA", 300, 120, "#ffd27a", .12, d - .6)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -26, "power1.inOut") + FOG(p, 90) + FT(f".{p}-refl", {"x": -4}, {"x": 4, "duration": d, "ease": "sine.inOut"}, 0) + tj
    js += MOVE("cn", 540, 540, 0, d, 1180, 1180, .85, .85, "none") + FT("#cn", {"rotation": -.6, "svgOrigin": "0 0"}, {"rotation": .6, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    js += PULSE(f".{p}-gl", d, .6, 1.0) + FLK("#cnl-lamp", d, .8, 1.0, .18, 6)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · …y de pronto se oyeron bramidos (la canoa tiembla; ondas y mugidos)
def s30():
    p = "s30"; d = DUR[p]
    s = CIE(p, 30, (820, 600, 96), 820, pal="amber") + fireflies(p, 8, 30, 1100, 1750) + RINGS_SVG(p, 540, 1500, 4, "#ffd27a", "ring", 3) + MV("cn", canoe("cn", p, 0, 0, 1.0, 1, "amber", True, True, True, True, look="front"))
    html = "".join(f'<div class="{p}-mu" style="left:{x}px;top:{y}px;font-size:{sz}px">MUUU</div>' for x, y, sz in ((40, 560, 120), (330, 650, 150), (170, 770, 110)))
    css = f'.{p}-mu {{ position:absolute; font-family:"Oswald",sans-serif; font-weight:700; color:#ffcf6e; text-shadow:0 6px 30px rgba(0,0,0,.9); opacity:0; letter-spacing:.06em; }}'
    tm = T(p, 11, 9, -.15)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + FOG(p, 90) + SHIM(p) + FIRE(p, 8)
    js += MOVE("cn", 540, 540, 0, d, 1460, 1460, 1.5, 1.5, "none") + FT("#cn", {"rotation": -1.2, "svgOrigin": "0 0"}, {"rotation": 1.2, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / 1.1)}, 0)
    js += SHAKE(p, tm, 11, 8, .05, "#cn") + SHAKE(p, tm + .9, 9, 6, .05, "#cn") + FT("#cnl-lamp", {"opacity": .6}, {"opacity": 1, "duration": .1, "yoyo": True, "repeat": int(d / .1), "ease": "none"}, 0)
    js += RINGS_JS(p, 540, 1500, max(.1, tm - .1), 4, .38, 1.7, 7, .6, "ring", 2.2) + FLOATUP(f".{p}-mu", tm, -230, 0, 1.6, .38, 7, (.6, 1.1))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · la canoa empezó a girar, despacio (vista desde arriba, en el remolino)
def s31():
    p = "s31"; d = DUR[p]
    s = (f'<defs><radialGradient id="{p}-wt" gradientUnits="userSpaceOnUse" cx="540" cy="1230" r="1000"><stop offset="0" stop-color="#5a3c22"/><stop offset=".55" stop-color="#2a1a10"/><stop offset="1" stop-color="#0a0504"/></radialGradient></defs>'
         f'<rect width="1080" height="1920" fill="url(#{p}-wt)"/>' + whirl(p, 540, 1230, 460, 1.0, 4, "#ffd27a") + glowc(p, 540, 1230, 480, "#ffcf6e", .22, 1, "gl")
         + MV("cz", canoa_cenit("cz", p, 0, 0, 1.0, 1, True, "amber")))
    s += "".join(sparkle(p, x, y, z, "spk") for x, y, z in ((250, 960, 1.2), (850, 1480, 1.4), (330, 1500, 1.0)))
    html, css, tj = NOMBRE(p, "LA CANOA GIRA", 300, 112, "#ffd27a", .18, d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + tj + PULSE(f".{p}-gl", d, .5, .9)
    js += FT(f"#{p}-whirl", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -200, "duration": d, "ease": "power1.in"}, 0)
    js += MOVE("cz", 540, 540, 0, d, 1230, 1230, 1.15, 1.15, "none") + FT("#cz", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 150, "duration": d, "ease": "power1.in"}, 0)
    js += FT(f".{p}-spk", {"opacity": 0, "scale": .2}, {"opacity": 1, "scale": 1.1, "duration": .5, "stagger": .4, "ease": "back.out(2)", "yoyo": True, "repeat": 1}, .3)
    return wrap(p, s, js, html, css)
