
# =========================================================== ESCENAS 36-45 · la minihistoria (el hombre de oro entre los campesinos, el polvo, las manos que no se limpian, los tambores) y el cierre
# ---------------------------------------------------------------- 36 · «Caminó despacio entre ellos,»
def s36():
    p = "s36"; d = DUR[p]
    s = LG(p, "amber", 1010, 36, sun_xy=(540, 960, 52), stars_n=0) + glowc(p, 540, 1450, 460, "#ffd27a", .5, 1, "gl")
    s += CAMP("k1", p, 170, 1800, 1.25, "side", "calm", "amber", 1) + CAMP("k3", p, 910, 1800, 1.25, "side", "calm", "amber", -1, ("#8a3a2a", "#e0c070"))
    s += MV("cq", cacique("cq", p, 0, 0, 1.0, 1, None, "front", "calm")) + estrellitas(p, [(400, 1380, 1.0), (690, 1360, 1.0), (330, 1560, .9), (760, 1580, .9)], "gt")
    html, css, tj = NOMBRE(p, "DESPACIO", 300, 128, "#ffd27a", .2, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + PARAMO_JS(p, d) + tj + SHIM(p) + MOVE("cq", 540, 540, 0, d, 1360, 1730, .9, 1.5, "power1.inOut") + STEPS("cq", 0, d, .8, 10, 8)
    js += SHINE("cq", d, .34, .3) + GLINT(p, "gt", d, .3, .2, .2) + PBREATH("k1", d, 3, 1.1) + PBREATH("k3", d, 3, 1.2) + FT(f".{p}-gl", {"opacity": .3}, {"opacity": .8, "duration": .9, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 37 · «dejando caer polvo dorado sobre sus manos,»
def s37():
    p = "s37"; d = DUR[p]
    s = LG(p, "amber", 1010, 37, sun_xy=(540, 960, 52), stars_n=0) + DARK(.5, "#120a06") + glowc(p, 540, 1450, 520, "#ffd27a", .6, 1, "gl")
    s += manos_copa("mc", p, 540, 1480, 2.1, "#b9825a", "#7a4e32", 0.01)
    s += polvo_oro(p, 470, 1160, 20, 37, "po", 60, 3.0, 7.0) + polvo_oro(p, 610, 1160, 20, 38, "pb", 60, 3.0, 7.0)
    s += estrellitas(p, [(380, 1340, 1.2), (700, 1320, 1.1), (540, 1260, 1.3), (300, 1500, .9), (790, 1510, .9)], "gt")
    html, css, tj = NOMBRE(p, "POLVO DORADO", 300, 128, "#ffd27a", T(p, 12, 4, -.2), d - .6)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -16) + tj + FT(f".mc-gl", {"opacity": 0}, {"opacity": .85, "duration": d - .6, "ease": "power1.in"}, .6)
    for k in range(5): js += POLVO(p, "po", .2 + k * .5, 1.5, (-20, -10), (0, 300), .06) + POLVO(p, "pb", .4 + k * .5, 1.5, (20, 10), (0, 300), .06)
    js += GLINT(p, "gt", d, .3, .22, .5) + FT(f".{p}-gl", {"opacity": .4}, {"opacity": .9, "duration": .8, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · «y volvió al agua sin decir nada.»
def s38():
    p = "s38"; d = DUR[p]
    s = LG(p, "amber", 1010, 38, sun_xy=(540, 960, 52), stars_n=0) + glowc(p, 540, 1350, 460, "#ffd27a", .5, 1, "gl")
    s += f'<defs><clipPath id="s38-cl"><rect id="s38-clr" x="-100" y="0" width="1300" height="1960"/></clipPath></defs><g clip-path="url(#s38-cl)">' + MV("cq", cacique("cq", p, 0, 0, 1.0, 1, None, "back", "calm")) + '</g>'
    s += RINGS_SVG(p, 540, 1470, 3, "#ffe9c0", "ring", 3) + CAMP("k1", p, 120, 1850, 1.3, "back", "calm", "amber", 1) + CAMP("k3", p, 960, 1850, 1.3, "back", "calm", "amber", 1, ("#8a3a2a", "#e0c070"))
    html, css, tj = NOMBRE(p, "SIN DECIR NADA", 300, 112, "#ffd27a", T(p, 12, 14, -.2), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + PARAMO_JS(p, d) + tj + SHIM(p) + MOVE("cq", 540, 540, 0, d - .2, 1840, 1560, 1.5, .95, "power1.inOut") + STEPS("cq", 0, d - .6, .8, 10, 8) + SHINE("cq", d, .34, .2)
    js += FT("#s38-clr", {"attr": {"height": 1960}}, {"attr": {"height": 1500}, "duration": 1.3, "ease": "power1.inOut", "immediateRender": True}, 1.4)
    js += RINGS_JS(p, 540, 1470, 1.8, 3, .45, 1.8, 6, .6, "ring", 2.0) + PBREATH("k1", d, 3, 1.1) + PBREATH("k3", d, 3, 1.2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 39 · «Esa noche, uno se miró…»: un campesino en su cuarto, a la luz de una vela
def s39():
    p = "s39"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#4a2e1c", "#2a1a10", "#0a1430", (760, 420, 220, 300)) + DARK(.25, "#120804")
    s += mesita_vela("mv", p, 880, 1560, 1.25) + CAMP("pz", p, 400, 1780, 1.5, "front", "calm", "fuego", 1, hat=False)
    html, css, tj = NOMBRE(p, "ESA NOCHE", 300, 128, "#ffd27a", .15, d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + tj + FT("#mv-fl", {"scaleY": .86, "svgOrigin": "880 1290"}, {"scaleY": 1.12, "duration": .18, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .18)), "immediateRender": True}, 0) + FLK("#mv-lg", d, .55, .9, .13, 3)
    js += PBREATH("pz", d, 3, 1.1) + BLINK("pz", [.8, 2.1]) + FT("#pz-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 10, "duration": 1.2, "ease": "power1.inOut"}, .6) + ARMS("pz", 16, -16)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 40 · «Seguían brillando.»: las manos, doradas, bajo la luz de la vela
def s40():
    p = "s40"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#4a2e1c", "#2a1a10", "#0a1430", (760, 420, 220, 300)) + DARK(.5, "#120804") + glowc(p, 540, 1500, 560, "#ffd27a", .7, 1, "gl") + rays(p, 540, 1500, 9, "#ffe9a0", .16, 60, 1200)
    s += manos_copa("mc", p, 540, 1560, 2.4, "#b9825a", "#7a4e32", .9)
    s += estrellitas(p, [(330, 1330, 1.3), (760, 1310, 1.2), (540, 1220, 1.4), (260, 1520, 1.0), (840, 1540, 1.0)], "gt")
    html, css, tj = NOMBRE(p, "SEGUÍAN BRILLANDO", 300, 104, "#ffd27a", .12, d - .45)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + tj + GLINT(p, "gt", d, .26, .16, .1) + FT(f".{p}-gl", {"opacity": .45}, {"opacity": .95, "duration": .6, "yoyo": True, "repeat": 4, "ease": "sine.inOut"}, 0) + FT(".mc-gl", {"opacity": .6}, {"opacity": 1, "duration": .5, "yoyo": True, "repeat": 4, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 41 · «Se las lavó mil veces, pero el oro no salía…»
def s41():
    p = "s41"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#4a2e1c", "#2a1a10", "#0a1430", (760, 420, 220, 300)) + DARK(.35, "#120804") + glowc(p, 540, 1500, 520, "#ffd27a", .5, 1, "gl")
    s += MV("mh", manos_copa("mc", p, 0, 0, 1.0, "#b9825a", "#7a4e32", .85)) + palangana(p, 540, 1720, 1.9)
    s += "".join(f'<circle class="{p}-dp" cx="{x}" cy="1560" r="{r}" fill="#cfe6f0" opacity="0"/>' for x, r in ((380, 9), (450, 7), (630, 8), (700, 10), (540, 6), (590, 7), (490, 8), (660, 6)))
    s += estrellitas(p, [(380, 1420, 1.0), (700, 1400, 1.0), (540, 1340, 1.2)], "gt")
    html, css, tj = NOMBRE(p, "MIL VECES", 300, 140, "#ffd27a", T(p, 13, 12, -.2), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + tj + GLINT(p, "gt", d, .3, .2, .2) + FT(f".{p}-gl", {"opacity": .4}, {"opacity": .85, "duration": .7, "yoyo": True, "repeat": 5, "ease": "sine.inOut"}, 0)
    n = max(4, int((d - .3) / .55))
    for k in range(n):
        a = .2 + k * .55
        js += MOVE("mh", 540, 540, a, a + .27, 1380, 1530, 1.7, 1.7, "power1.in", imm=(k == 0)) + MOVE("mh", 540, 540, a + .27, a + .55, 1530, 1380, 1.7, 1.7, "power1.out", imm=False)
    js += FT(f".{p}-dp", {"y": 0, "x": 0, "opacity": 0}, {"y": -150, "opacity": .9, "duration": .35, "ease": "power2.out", "stagger": .5 / 8, "repeat": 4, "repeatDelay": .8, "immediateRender": False}, .4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 42 · «y a lo lejos,»: por la ventana se ven antorchas en la colina
def s42():
    p = "s42"; d = DUR[p]
    wx, wy, ww, wh = 190, 520, 700, 760
    s = defs(p, "interior") + cuarto(p, "#4a2e1c", "#2a1a10", "#050a1c", (wx, wy, ww, wh))
    s += (f'<defs><clipPath id="s42-wc"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}"/></clipPath><linearGradient id="s42-wsk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#020510"/><stop offset="1" stop-color="#16284a"/></linearGradient></defs>'
          f'<g clip-path="url(#s42-wc)"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="url(#s42-wsk)"/>'
          + stars(p, 42, 40, 700).replace('<g ', '<g ', 1) +
          f'<g id="s42-wfar"><path d="M{wx - 20} 1000 Q{wx + 200} 880 {wx + 380} 960 T{wx + ww + 20} 930 L{wx + ww + 20} {wy + wh} L{wx - 20} {wy + wh}Z" fill="#0b1630"/>'
          f'<path d="M{wx - 20} 1100 Q{wx + 260} 1020 {wx + 520} 1090 T{wx + ww + 20} 1060 L{wx + ww + 20} {wy + wh} L{wx - 20} {wy + wh}Z" fill="#070e22"/></g>')
    for k in range(9):
        tx = wx + 70 + k * 72 + (k % 3) * 8; ty = 1030 + (k % 4) * 22 - k * 3
        s += f'<g class="{p}-tt" opacity="0"><circle cx="{tx}" cy="{ty}" r="26" fill="url(#{p}-fire)" opacity=".85"/><path d="M{tx} {ty + 6} Q{tx - 7} {ty - 8} {tx} {ty - 20} Q{tx + 7} {ty - 8} {tx} {ty + 6}Z" fill="#ffd27a"/></g>'
    s += '</g>'
    s += f'<path d="M{wx + ww / 2} {wy} L{wx + ww / 2} {wy + wh} M{wx} {wy + wh / 2} L{wx + ww} {wy + wh / 2}" stroke="#2a1a10" stroke-width="10"/>' + DARK(.2, "#120804")
    s += mesita_vela("mv", p, 940, 1560, 1.05) + CAMP("pz", p, 200, 1880, 1.7, "back", "calm", "fuego", 1, hat=False)
    html, css, tj = NOMBRE(p, "A LO LEJOS", 300, 128, "#ffd27a", .15, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + tj + FT(f".{p}-tt", {"opacity": 0, "scale": .6, "transformOrigin": "50% 100%"}, {"opacity": 1, "scale": 1, "duration": .3, "stagger": .11, "ease": "power2.out", "immediateRender": False}, .35)
    js += FLK(f".{p}-tt", d, .7, 1.0, .15, 5, .9) + FT("#mv-fl", {"scaleY": .86, "svgOrigin": "940 1330"}, {"scaleY": 1.12, "duration": .18, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .18)), "immediateRender": True}, 0)
    js += PBREATH("pz", d, 3, 1.1) + FT("#pz-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -6, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 43 · «sonar tambores.»: en la colina, a oscuras, suenan los tambores muiscas
def s43():
    p = "s43"; d = DUR[p]
    s = LG(p, "night", 1010, 43, moon_xy=(850, 740, 88), flank=False)
    s += ROW(p, "ra", multitud(p, 1330, 14, 431, .45, "#05080f", "#3a4e9a", "cr", torches=3)) + ROW(p, "rb", multitud(p, 1450, 12, 432, .62, "#05080f", "#3a4e9a", "cr", torches=2))
    s += RINGS_SVG(p, 300, 1650, 3, "#ffe9c0", "wa", 4) + RINGS_SVG(p, 780, 1660, 3, "#ffe9c0", "wb", 4)
    s += '<g class="s43-ta">' + tambor(300, 1790, 2.0) + '</g><g class="s43-tb">' + tambor(780, 1800, 2.2) + '</g>'
    html, css, tj = NOMBRE(p, "SUENAN TAMBORES", 300, 112, "#ffcf6e", .15, d - .45)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -12) + PARAMO_JS(p, d) + tj + CROWD(p, "cr", d, 1.3, .9) + TORCHES(p, d)
    per = .42
    js += FT(".s43-ta", {"scaleY": 1, "scaleX": 1, "svgOrigin": "300 1790"}, {"scaleY": .93, "scaleX": 1.04, "duration": per / 2, "ease": "power2.out", "yoyo": True, "repeat": max(1, int(d / per))}, 0)
    js += FT(".s43-tb", {"scaleY": 1, "scaleX": 1, "svgOrigin": "780 1800"}, {"scaleY": .93, "scaleX": 1.04, "duration": per / 2, "ease": "power2.out", "yoyo": True, "repeat": max(1, int(d / per))}, per / 2)
    js += RINGS_JS(p, 300, 1650, .1, 3, per * 2, 1.4, 5, .55, "wa", 1.0) + RINGS_JS(p, 780, 1660, .3, 3, per * 2, 1.4, 5, .55, "wb", 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 44 · «Y tú… ¿qué le ofrecerías a la laguna?»
def s44():
    p = "s44"; d = DUR[p]
    s = LG(p, "dawn", 1010, 44, sun_xy=(540, 960, 66), stars_n=0) + glowc(p, 540, 1300, 420, "#ffd27a", .6, 1, "gl") + RINGS_SVG(p, 540, 1560, 4, "#ffe9c0", "ring", 3)
    s += f'<g id="{p}-of">{tunjo(540, 1370, 2.2, 0, None)}</g>' + manos_copa("mc", p, 540, 1680, 1.7, "#b9825a", "#7a4e32", 0.0)
    s += estrellitas(p, [(380, 1180, 1.2), (700, 1150, 1.2), (540, 1020, 1.3), (330, 1360, 1.0), (760, 1340, 1.0)], "gt")
    html, css, tj = NOMBRE(p, "¿QUÉ LE OFRECERÍAS?", 300, 100, "#ffcf6e", T(p, 14, 2, -.15), d - .45)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -14) + PARAMO_JS(p, d) + tj + SHIM(p) + RINGS_JS(p, 540, 1560, .2, 4, .6, 2.2, 6, .5, "ring", 2.0) + GLINT(p, "gt", d, .34, .2, .2)
    js += FT(f"#{p}-of", {"y": 20}, {"y": -16, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.6))}, 0) + FT(f".{p}-gl", {"opacity": .3}, {"opacity": .85, "duration": 1.0, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 45 · tarjeta final: insignia + balsa dorada que se aleja + pregunta
def s45():
    p = "s45"; d = DUR[p]
    s = LG(p, "dawn", 1010, 45, sun_xy=(540, 960, 66), stars_n=0) + BADGE(p, 540, 654, .36) + glowc(p, 540, 1500, 420, "#ffd27a", .45, 1, "gl")
    s += MV("bl", balsa("bl", p, 0, 0, 1.0, 1, None, True, False, 9)) + RINGS_SVG(p, 540, 1560, 3, "#ffe9c0", "ring", 3)
    html = (f'<div id="{p}-top"><span>¿QUÉ LE OFRECERÍAS A LA LAGUNA?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Colombia</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 58, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:38px; font-weight:400; letter-spacing:.24em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + PARAMO_JS(p, d) + SHIM(p) + FT("#bl-mv", {"x": 380, "y": 1720}, {"x": 640, "y": 1420, "duration": d - 1.2, "ease": "power1.inOut", "immediateRender": True}, 0) + FT("#bl-sc", {"scale": .62, "svgOrigin": "0 0"}, {"scale": .3, "duration": d - 1.2, "ease": "power1.inOut", "immediateRender": True}, 0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7)
    js += FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += TWINKLE(p, "blc", d) + RINGS_JS(p, 540, 1560, 1.0, 3, .8, 2.4, 6, .5, "ring", 2.0)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)
