# =========================================================== ESCENAS 23–33 · «si te acercas», el poema, la estatua, MINIHISTORIA, el arriero y la niebla
# ---------------------------------------------------------------- 23 · te mira como si buscara, en tu cara, la de ellos (los ojos y tres caritas en la niebla)
def s23():
    p = "s23"; d = DUR[p]
    s = BGP(p, "night", 23, 1180, None, stars_n=60, fogs=(1150, 1300), fog_op=.45)
    s += CARITA(p, 270, 690, 1.0, "ck", 0) + CARITA(p, 540, 620, 1.15, "ck", 1) + CARITA(p, 810, 690, 1.0, "ck", 2) + NIEBLAS(p, 3, 8, 640, 960, .3)
    s += LOCA(f"{p}a", p, 540, 1900, 3.0, "front", "sad", "night") + HAZE(p, 1180, 1940, .3)
    t3 = T(p, 8, 11, 0)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -20) + BGPJS(p, d) + NIEBLASJS(p, d) + PERS(f"{p}a", d, .8, 3.4, (2.1, 3.6), 3)
    js += FT(f"#{p}a-eyes", {"x": -7}, {"x": 7, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .7))}, 0)
    js += FT(f".{p}-ck", {"opacity": 0, "scale": .6, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1, "duration": .6, "stagger": .22, "ease": "power2.out", "immediateRender": False}, t3)
    js += FT(f".{p}-ck", {"y": 0}, {"y": -16, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.4)), "stagger": .3}, t3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 24 · el poeta Andrés Eloy Blanco la volvió poema
def s24():
    p = "s24"; d = DUR[p]
    s = cuarto(p, "#4a2e1c", "#2a1a10", "#0a1430", (760, 420, 220, 300), True, False) + glowc(p, 880, 1660, 340, "#ffb347", .45, 1, "dg")
    s += POETA(f"{p}a", p, 250, 1800, 1.35, "side", "calm", "amber")
    s += '<rect x="380" y="1700" width="650" height="36" fill="#6a4426"/><rect x="380" y="1736" width="650" height="190" fill="#3a2412"/>'
    s += pliego(p, 690, 1390, 560, 640, 6, "ln", -2, 3, top=190)
    s += (f'<g transform="translate(690,1390) rotate(-2)"><g class="{p}-pt"><text x="0" y="-248" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="40" fill="#2a1c14">PALABREO DE LA</text>'
          f'<text x="0" y="-202" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="40" fill="#2a1c14">LOCA LUZ CARABALLO</text></g></g>')
    s += f'<g class="{p}-pw">' + pluma(f"{p}-pl", 520, 1580, .55, -35) + '</g>' + candela(f"{p}c", p, 985, 1700, 1.0, True, 70)
    html, css, jn = NOMBRE(p, "ANDRÉS ELOY BLANCO", 292, 84, "#ffe08a", T(p, 9, 2, -.1), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + PERS(f"{p}a", d, .8, 3.4, (1.6,), 3) + CFLICK(f"{p}c", d, 70, 3) + FLK(f".{p}-dg", d, .6, 1.0, .14, 4) + jn
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -75, "duration": .4, "ease": "power2.out", "immediateRender": False}, .1)
    js += FT(f".{p}-pt", {"opacity": 0}, {"opacity": 1, "duration": .5, "ease": "power1.out"}, .1)
    js += FT(f".{p}-ln", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": .5, "stagger": .4, "ease": "none", "immediateRender": False}, .5)
    js += FT(f".{p}-pw", {"x": 0, "y": 0}, {"x": 40, "y": -6, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .2))}, .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 25 · y en Apartaderos, una estatua suya (plano general)
def s25():
    p = "s25"; d = DUR[p]
    s = BGP(p, "dusk", 25, 1180, None, (180, 820, 70), fogs=(1170, 1290), fog_op=.2) + scrim(p, 740, 1130, .5, "#2a2440")
    s += estatua(f"{p}e", p, 420, 1880, 1.15, "dusk") + frailejon(960, 1900, 2.2, "#1c1418", "#e0a070", f"{p}-fr", 70) + frailejon(90, 1920, 2.0, "#1c1418", "#e0a070", f"{p}-fr", 70)
    html, css, jn = NOMBRE(p, "EN APARTADEROS", 292, 100, "#f6f1de", T(p, 9, 9, -.1), d - .4)
    js = CAMAT(p, 520, 1500, 1.0, 1.2, 580, 1400) + BGPJS(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · alza el brazo, señalando el horizonte (el brazo y el sol naciente)
def s26():
    p = "s26"; d = DUR[p]
    s = BGP(p, "dawn", 26, 1180, None, (880, 1150, 90), fogs=(1170, 1290), fog_op=.2) + rays(p, 880, 1150, 7, "#fff3c9", .14, 80, 1800) + scrim(p, 740, 1130, .5, "#2a3a48")
    s += estatua(f"{p}e", p, 380, 2010, 1.5, "dawn")
    html, css, jn = NOMBRE(p, "EL HORIZONTE", 292, 130, "#ffe08a", T(p, 9, 18, -.1), d - .4)
    js = CAMAT(p, 450, 1400, 1.12, 1.32, 560, 1350) + BGPJS(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · nadie sabe si existió (la hoja que se borra y la pregunta)
def s27():
    p = "s27"; d = DUR[p]
    s = BGP(p, "night", 27, 1180, None, stars_n=60, fogs=(1150, 1300), fog_op=.45) + HAZE(p, 1000, 1940, .4)
    s += pliego(p, 540, 1440, 640, 720, 6, "ln", 0, 5, top=150) + f'<text id="{p}-q" x="540" y="1600" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="420" fill="#8a1c1c" opacity="0">?</text>'
    html, css, jn = NOMBRE(p, "¿EXISTIÓ?", 292, 150, "#ff9a8a", T(p, 10, 3, -.2), d - .3)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 20) + BGPJS(p, d) + jn
    js += FT(f".{p}-ln", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": .35, "stagger": .1, "ease": "none", "immediateRender": False}, .1)
    js += TO(f".{p}-ln", {"strokeDashoffset": -1.1, "opacity": 0, "duration": .5, "stagger": .12, "ease": "power1.in"}, round(T(p, 10, 1, 0), 3))
    js += FT(f"#{p}-q", {"opacity": 0, "scale": .8, "svgOrigin": "540 1440"}, {"opacity": .9, "scale": 1, "duration": .6, "ease": "power2.out", "immediateRender": False}, round(T(p, 10, 3, -.3), 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · pero en el páramo, dicen, todavía se oye su voz (la voz sin dueña)
def s28():
    p = "s28"; d = DUR[p]
    s = BGP(p, "night", 28, 1180, (260, 720, 68), fogs=(1150, 1290), fog_op=.4)
    s += MV(f"{p}a", LOCA(f"{p}a", p, 0, 0, 1.0, "front", "sad", "night")) + HAZE(p, 1100, 1940, .5)
    ws, wj = WAVES(p, 700, 1230, T(p, 10, 11, -.3), 4, -1, "wv", "#dfe9ff", 5, .5, 2.0, 7, .7, 70, 40)
    s += ws
    html = f'<div id="{p}-fl">¡HIJOS!</div>'
    css = f'#{p}-fl {{ position:absolute; left:560px; top:1110px; font-family:"Oswald",sans-serif; font-weight:700; font-size:96px; letter-spacing:.05em; color:#dfe9ff; text-shadow:0 6px 30px rgba(0,0,0,.85); opacity:0; }}'
    h2, c2, j2 = NOMBRE(p, "SU VOZ", 292, 150, "#f6f1de", T(p, 10, 12, -.1), d - .55)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + BGPJS(p, d) + PLACE(f"{p}a", 720, 1500, .62) + SET(f"#{p}a-mv", {"opacity": .5}, 0) + wj + FLOATUP(f"#{p}-fl", T(p, 10, 12, 0), -110, -40, 2.4, .3, 8, (.7, 1.1)) + j2
    return wrap(p, s, js, html + h2, css + c2)

# ---------------------------------------------------------------- 29 · tarjeta MINIHISTORIA (luz ámbar) con el arriero y su mula
def s29():
    p = "s29"; d = DUR[p]
    s = BGP(p, "amber", 29, 1180, None, (840, 760, 70), fogs=(1170, 1290), fog_op=.2) + DARK(.16) + glowc(p, 540, 1300, 420, "#ffcf7a", .5, 1, "gl")
    s += MV(f"{p}m", mule(f"{p}m", p, 0, 0, 1.0, 1, "amber")) + MV(f"{p}a", ARRIERO(f"{p}a", p, 0, 0, 1.0, "side", "calm", "amber"))
    s += RINGS_SVG(p, 540, 1380, 3, "#ffe0a0", "ring", 3) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + BGPJS(p, d) + RINGS_JS(p, 540, 1380, .1, 3, .3, 1.0, 5, .5, "ring", 1.8)
    js += MOVE(f"{p}m", 130, 380, 0, d, 1740, 1740, .85, .85) + MULEWALK(f"{p}m", d, .8, 14) + MOVE(f"{p}a", 520, 770, 0, d, 1740, 1740, 1.15, 1.15) + LEGS(f"{p}a", d, .7, 16, 0, bob=3)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · un arriero de Timotes cruzaba el páramo
def s30():
    p = "s30"; d = DUR[p]
    s = BGP(p, "amber", 30, 1180, None, (860, 820, 70), fogs=(1170, 1290), fog_op=.2) + scrim(p, 740, 1130, .4, "#2a1408") + sendero(p, 1180, 540, 540, 20, 900, "#2a1a10", "#3a2616", "#7a5a2a")
    s += MV(f"{p}m", mule(f"{p}m", p, 0, 0, 1.0, 1, "amber")) + MV(f"{p}a", ARRIERO(f"{p}a", p, 0, 0, 1.0, "side", "calm", "amber"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + BGPJS(p, d) + MOVE(f"{p}m", -60, 520, 0, d, 1700, 1700, 1.0, 1.0) + MULEWALK(f"{p}m", d, .7, 14) + MOVE(f"{p}a", 330, 900, 0, d, 1700, 1700, 1.2, 1.2) + LEGS(f"{p}a", d, .6, 16, 0, bob=3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · cayó la niebla (el azul frío se la traga)
def s31():
    p = "s31"; d = DUR[p]
    s = BGP(p, "night", 31, 1180, (820, 700, 70), fogs=(1150, 1290), fog_op=.3)
    s += MV(f"{p}m", mule(f"{p}m", p, 0, 0, 1.0, 1, "night")) + MV(f"{p}a", ARRIERO(f"{p}a", p, 0, 0, 1.0, "side", "calm", "night")) + HAZE(p, 900, 1940, .85) + NIEBLAS(p, 5, 11, 1000, 1700, .55)
    html, css, jn = NOMBRE(p, "CAYÓ LA NIEBLA", 292, 110, "#f6f1de", T(p, 11, 10, -.1), d - .55)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d) + MOVE(f"{p}m", 120, 470, 0, d, 1700, 1700, 1.0, 1.0) + MULEWALK(f"{p}m", d, .8, 12) + MOVE(f"{p}a", 560, 840, 0, d, 1700, 1700, 1.2, 1.2) + LEGS(f"{p}a", d, .7, 14, 0, bob=3)
    js += FT(f".{p}-hz", {"opacity": 0}, {"opacity": 1, "duration": d * .85, "ease": "power1.in"}, 0) + FT(f".{p}-nb", {"opacity": 0}, {"opacity": 1, "duration": d * .8, "stagger": .15, "ease": "power1.in"}, 0) + NIEBLASJS(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 32 · una voz llamaba nombres de hombre
def s32():
    p = "s32"; d = DUR[p]
    s = BGP(p, "night", 32, 1180, (860, 640, 66), fogs=(1150, 1290), fog_op=.4)
    s += ARRIERO(f"{p}a", p, 620, 1800, 1.8, "front", "scared", "night") + HAZE(p, 1000, 1940, .45)
    ws, wj = WAVES(p, 40, 1300, T(p, 12, 2, -.2), 5, 1, "wv", "#dfe9ff", 5, .45, 2.2, 8, .6, 80, 40)
    s += ws
    names = "".join(f'<div class="{p}-nm" style="left:{x}px; top:{y}px">¡{n}!</div>' for n, x, y in (("JOSÉ", 90, 640), ("PEDRO", 400, 560), ("MIGUEL", 690, 650)))
    css = f'.{p}-nm {{ position:absolute; font-family:"Oswald",sans-serif; font-weight:700; font-size:80px; letter-spacing:.05em; color:#dfe9ff; text-shadow:0 6px 30px rgba(0,0,0,.85); opacity:0; }}'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + BGPJS(p, d) + PERS(f"{p}a", d, 1.6, 2.2, (1.4,), 3) + wj + FLOATUP(f".{p}-nm", T(p, 12, 3, -.2), -110, 0, 1.4, .3, 8, (.7, 1.1))
    return wrap(p, s, js, names, css)

# ---------------------------------------------------------------- 33 · de la niebla salió una anciana vestida de gris (golpe de terror)
def s33():
    p = "s33"; d = DUR[p]
    s = BGP(p, "night", 33, 1180, (200, 700, 66), fogs=(1150, 1290), fog_op=.4)
    s += MV(f"{p}b", LOCA(f"{p}b", p, 0, 0, 1.0, "front", "sad", "night")) + HAZE(p, 1050, 1940, .5) + ARRIERO(f"{p}a", p, 230, 1880, 1.6, "back", "scared", "night") + NIEBLAS(p, 3, 12, 1100, 1700, .3)
    html, css = TITLE2(p, "UNA ANCIANA", "DE GRIS", 292, 112, "#f6f1de", "#c8ccd8")
    t0 = T(p, 12, 8, 0)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + BGPJS(p, d) + NIEBLASJS(p, d) + SET(f"#{p}b-mv", {"opacity": 0}, 0) + MOVE(f"{p}b", 700, 700, t0, d - .1, 1500, 1640, .5, 1.3, "power2.in") + FT(f"#{p}b-mv", {"opacity": 0}, {"opacity": 1, "duration": 1.4, "ease": "power1.in", "immediateRender": False}, round(t0, 3))
    js += LEGS(f"{p}b", d - t0, .9, 8, t0, bob=2) + PERS(f"{p}b", d, 1.0, 3.0, (2.2,), 2) + PERS(f"{p}a", d, 1.2, 2.2, (), 4) + TIN(f"#{p}-t", T(p, 12, 11, -.1), d - .5)
    return wrap(p, s, js, html, css)
