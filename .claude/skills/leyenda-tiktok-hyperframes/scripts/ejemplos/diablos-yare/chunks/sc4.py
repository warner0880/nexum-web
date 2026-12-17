# =========================================================== ESCENAS 33–45 · el diablo más grande, las manos del padre, la promesa, la pregunta y la tarjeta final
# ---------------------------------------------------------------- 33 · frente a la iglesia, el diablo más grande
def s33():
    p = "s33"; d = DUR[p]
    s = BG_YARE(p, "amber", 33, 1080, None, (540, 1120, .86), scr=.55) + glowc(p, 540, 1500, 520, "#ffcf7a", .4, 1, "gl")
    s += diablos_fila(p, 1480, 7, 33, .68, "dza", 20, 1060, .1, False, "up", False, 8)
    s += MV(f"{p}b", danzante(f"{p}b", p, 0, 0, 1.0, "front", "calm", 1, "amber", mi=1, nh=7))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + BGYJS(p, d, True, 3) + DZJS(p, d, "dza", 10, .34) + FLK(f".{p}-gl", d, .6, 1.0, .14, 33)
    js += MOVE(f"{p}b", 540, 540, 0, d, 1900, 1900, 1.5, 1.7, "power1.out") + LEGS(f"{p}b", d, .55, 10, 0, arms=("aL", "aR"), bob=10)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · se tiró al suelo, boca abajo
def s34():
    p = "s34"; d = DUR[p]
    s = BG_YARE(p, "amber", 33, 1080, None, (540, 1120, .86), scr=.55) + diablos_fila(p, 1480, 7, 33, .68, "dza", 20, 1060, .1, False, "up", False, 8)
    s += f'<g id="{p}-fall">' + MV(f"{p}b", danzante(f"{p}b", p, 0, 0, 1.0, "front", "calm", 1, "amber", mi=1, nh=7)) + '</g>'
    s += f'<g id="{p}-pr" opacity="0">' + MV(f"{p}d", prono(f"{p}dd", p, 0, 0, 1.0, 1, "amber", 1)) + '</g>'
    s += "".join(glowc(p, 540 + dx, 1800, 110, "#c8a070", .55, 30 + k, f"dust{k}") for k, dx in enumerate((-250, 0, 250)))
    t0 = 1.0
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + BGYJS(p, d, True, 3) + DZJS(p, d, "dza", 8, .34, 0)
    js += MOVE(f"{p}b", 540, 540, 0, 0.01, 1900, 1900, 1.7, 1.7) + FT(f"#{p}-fall", {"rotation": 0, "svgOrigin": "540 1900"}, {"rotation": -86, "duration": .5, "ease": "power2.in"}, t0)
    js += TO(f"#{p}-fall", {"opacity": 0, "duration": .06}, round(t0 + .5, 3)) + MOVE(f"{p}d", 520, 520, 0, 0.01, 1860, 1860, 1.65, 1.65) + FT(f"#{p}-pr", {"opacity": 0}, {"opacity": 1, "duration": .06}, round(t0 + .48, 3))
    for k in range(3): js += FT(f".{p}-dust{k}", {"opacity": 0, "scale": .3, "svgOrigin": f"{540 + (-250, 0, 250)[k]} 1800"}, {"opacity": .8, "scale": 1.8, "duration": .5, "ease": "power2.out", "immediateRender": False}, round(t0 + .5, 3)) + TO(f".{p}-dust{k}", {"opacity": 0, "duration": .6}, round(t0 + 1.0, 3))
    js += SHAKE(p, round(t0 + .5, 3), 12, 5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 35 · entonces el niño vio… (primer plano del niño asustado)
def s35():
    p = "s35"; d = DUR[p]
    s = BG_YARE(p, "amber", 35, 1080, None, None, scr=.35) + glowc(p, 540, 1300, 480, "#ffcf7a", .45, 1, "gl")
    s += MV(f"{p}n", NINO(f"{p}n", p, 0, 0, 1.0, "amber", "scared"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + BGYJS(p, d, True, 3) + FLK(f".{p}-gl", d, .6, 1.0, .14, 35) + MOVE(f"{p}n", 540, 540, 0, d, 1960, 1950, 3.2, 3.5, "power1.out") + BLINK(f"{p}n", [.9]) + FT(f"#{p}n-head", {"rotation": -3, "svgOrigin": "0 40"}, {"rotation": 3, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · sus manos (primer plano de las manos apoyadas en el suelo)
def s36():
    p = "s36"; d = DUR[p]
    s = BG_YARE(p, "amber", 36, 1080, None, None, scr=.5, ban=False, houses=False) + glowc(p, 540, 1500, 520, "#ffcf7a", .4, 1, "gl")
    s += MV(f"{p}m", manos_suelo(f"{p}mm", 0, 0, 1.0))
    html, css, jn = NOMBRE(p, "SUS MANOS", 292, 130, "#ffcf6e", T(p, 11, 18, -.2), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 36) + MOVE(f"{p}m", 540, 540, 0, .45, 1540, 1660, 2.7, 2.6, "power3.in") + jn + SHAKE(p, .45, 10, 4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 37 · eran las de su padre (recuerdo cálido)
def s37():
    p = "s37"; d = DUR[p]
    s = defs(p, "interior") + sky(p, "interior") + glowc(p, 540, 1380, 760, "#ffcf7a", .5, 2, "gl") + glowc(p, 540, 1380, 420, "#fff3c9", .45, 3, "gl2")
    s += MV(f"{p}m", manos_unidas(f"{p}mm", 0, 0, 1.0)) + "".join(f'<circle class="{p}-pt" cx="{x}" cy="{y}" r="{r}" fill="#ffe7a8" opacity=".0"/>' for x, y, r in ((220, 1500, 7), (860, 1560, 9), (330, 1250, 6), (760, 1180, 8), (560, 1090, 5)))
    html, css, jn = NOMBRE(p, "DE SU PADRE", 292, 124, "#ffcf6e", T(p, 11, 22, -.4), d - .2)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 37) + MOVE(f"{p}m", 660, 620, 0, d, 1500, 1480, 2.0, 2.2, "power1.out") + jn
    js += FT(f".{p}-pt", {"opacity": 0, "y": 0}, {"opacity": .8, "y": -90, "duration": 1.4, "ease": "sine.out", "stagger": .18, "immediateRender": False}, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · su madre le contó… (la madre y el niño en el cuarto)
def s38():
    p = "s38"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#4a2e1c", "#2a1a10", "#0a1430", (760, 500, 220, 300)) + glowc(p, 540, 1450, 640, "#ffcf7a", .35, 1, "gl")
    s += MV(f"{p}a", MAMA(f"{p}a", p, 0, 0, 1.0, "front", "calm", "amber")) + MV(f"{p}n", NINO(f"{p}n", p, 0, 0, 1.0, "amber", "calm"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 38)
    js += MOVE(f"{p}a", 360, 360, 0, d, 1800, 1800, 1.55, 1.6, "power1.out") + TALK(f"{p}a", d, .1) + BLINK(f"{p}a", [1.1]) + MOVE(f"{p}n", 760, 760, 0, d, 1800, 1800, 1.75, 1.8, "power1.out") + BLINK(f"{p}n", [.6])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · cuando naciste casi no vives (la cuna, los padres preocupados)
def s39():
    p = "s39"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#3a2416", "#22160c", "#0a1430", (110, 520, 200, 280)) + glowc(p, 540, 1480, 560, "#ffcf7a", .4, 1, "gl")
    s += mesita_vela(f"{p}v", p, 540, 1470, .9) + cuna(f"{p}c", p, 540, 1690, 1.3, "amber")
    s += MV(f"{p}f", PADRE(f"{p}f", p, 0, 0, 1.0, "side", "calm", "amber")) + MV(f"{p}m", MAMA(f"{p}m", p, 0, 0, 1.0, "side", "calm", "amber", flip=-1))
    html, css, jn = NOMBRE(p, "CASI NO VIVES", 292, 124, "#ffcf6e", T(p, 12, 6, -.35), d - .35)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 39) + FLK(f"#{p}v-lg", d, .6, 1.0, .12, 40) + jn
    js += FT(f"#{p}c-baby", {"y": 0}, {"y": -7, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += MOVE(f"{p}f", 230, 250, 0, d, 1800, 1800, 1.4, 1.45, "power1.out") + FT(f"#{p}f-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 7, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    js += MOVE(f"{p}m", 850, 830, 0, d, 1800, 1800, 1.4, 1.45, "power1.out") + FT(f"#{p}m-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -7, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 40 · tu papá prometió bailar cada año (el padre reza junto a la cuna)
def s40():
    p = "s40"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#3a2416", "#22160c", "#0a1430", (780, 480, 220, 300)) + glowc(p, 540, 1500, 560, "#ffcf7a", .4, 1, "gl")
    s += cuna(f"{p}c", p, 800, 1700, 1.05, "amber") + arrodillado(f"{p}k", p, 340, 1780, 1.5, 1, "amber", mask=None, bow=6)
    s += glowc(p, 340, 1130, 260, "#ffd27a", .6, 4, "gm") + f'<g class="{p}-mk">' + mascara(f"{p}mm", 340, 1130, .4, 0) + '</g>'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 41) + FT(f"#{p}k-head", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 6, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    js += FT(f"#{p}c-baby", {"y": 0}, {"y": -6, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += FT(f".{p}-mk, .{p}-gm", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out", "immediateRender": False}, T(p, 12, 12, -.1))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · si te quedabas (la cuna, el bebé respira)
def s41():
    p = "s41"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#3a2416", "#22160c", "#0a1430", (110, 480, 200, 300)) + glowc(p, 700, 1450, 620, "#ffcf7a", .45, 1, "gl")
    s += mesita_vela(f"{p}v", p, 960, 1600, 1.6) + cuna(f"{p}c", p, 500, 1760, 2.2, "amber")
    s += "".join(f'<circle class="{p}-pt" cx="{x}" cy="{y}" r="{r}" fill="#ffe7a8" opacity="0"/>' for x, y, r in ((300, 1500, 7), (700, 1420, 9), (860, 1300, 6), (420, 1250, 8)))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 42) + FLK(f"#{p}v-lg", d, .6, 1.0, .12, 43) + FT(f"#{p}c-baby", {"y": 0}, {"y": -9, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT(f".{p}-pt", {"opacity": 0, "y": 0}, {"opacity": .7, "y": -80, "duration": 1.2, "ease": "sine.out", "stagger": .15, "immediateRender": False}, .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · el diablo más temido de Yare (la máscara en primer plano)
def s42():
    p = "s42"; d = DUR[p]
    s = defs(p, "interior") + sky(p, "interior") + rays(p, 540, 1380, 9, "#fff3c9", .16, 80, 1800) + glowc(p, 540, 1380, 760, "#ffcf7a", .5, 2, "gl") + MV(f"{p}m", mascara(f"{p}mm", 0, 0, 1.0, 0)) + scrim(p, 740, 1130, .5, "#1a0c08")
    html, css, jn = NOMBRE(p, "EL MÁS TEMIDO", 292, 124, "#ffcf6e", T(p, 13, 3, -.1), d - .4)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 44) + MOVE(f"{p}m", 540, 540, 0, d, 1580, 1560, 1.55, 1.75, "power1.out") + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 43 · bailaba por él (el diablo grande baila, el niño ríe frente a la iglesia)
def s43():
    p = "s43"; d = DUR[p]
    s = BG_YARE(p, "amber", 43, 1080, None, (540, 1120, .86), scr=.55) + glowc(p, 540, 1500, 560, "#ffcf7a", .5, 1, "gl")
    s += MV(f"{p}b", danzante(f"{p}b", p, 0, 0, 1.0, "front", "calm", 1, "amber", mi=1, nh=7)) + MV(f"{p}n", NINO(f"{p}n", p, 0, 0, 1.0, "amber", "laugh"))
    hs, hj = HEARTS(p, 5, 300, 800, 1250, .2, d - .3, 43)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + BGYJS(p, d, True, 3) + FLK(f".{p}-gl", d, .6, 1.0, .14, 45) + hj
    js += MOVE(f"{p}b", 330, 330, 0, d, 1900, 1900, 1.6, 1.7, "power1.out") + LEGS(f"{p}b", d, .5, 10, 0, arms=("aL", "aR"), bob=10) + MOVE(f"{p}n", 790, 790, 0, d, 1900, 1900, 1.7, 1.75, "power1.out") + FT(f"#{p}n-head", {"rotation": -5, "svgOrigin": "0 40"}, {"rotation": 5, "duration": .35, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0)
    return wrap(p, s + hs, js)

# ---------------------------------------------------------------- 44 · ¿quién prometió algo por ti, sin que lo sepas?
def s44():
    p = "s44"; d = DUR[p]
    s = BG_YARE(p, "dusk", 44, 1080, None, (540, 1180, .78), scr=.3, ban=True) + glowc(p, 540, 1690, 600, "#ffcf7a", .5, 1, "gl") + candela(f"{p}c", p, 540, 1860, 2.6, True, 90, "#efe3c0", True, 300)
    html, css = TITLE2(p, "¿QUIÉN PROMETIÓ", "ALGO POR TI?", 292, 104, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + BGYJS(p, d, True, 3) + FLK(f".{p}-gl", d, .6, 1.0, .14, 46) + FLK(f"#{p}c-lg", d, .6, 1.0, .12, 47) + FLK(f"#{p}c-fl", d, .8, 1.0, .09, 48) + TIN(f"#{p}-t", .2, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 45 · tarjeta final (insignia, máscara, vela encendida; la pantalla se funde a negro)
def s45():
    p = "s45"; d = DUR[p]
    s = BG_YARE(p, "dusk", 45, 1300, None, None, scr=.3, ban=False, houses=False) + glowc(p, 540, 1640, 560, "#ffcf7a", .35, 1, "gl")
    s += BADGE(p, 540, 654, .36) + MV(f"{p}m", mascara(f"{p}mm", 0, 0, 1.0, 0)) + candela(f"{p}c", p, 800, 1800, 1.5, True, 90, "#efe3c0", True, 220)
    html = (f'<div id="{p}-top"><span>¿QUIÉN PROMETIÓ POR TI?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 52, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 49) + FLK(f"#{p}c-lg", d, .6, 1.0, .12, 50) + FLK(f"#{p}c-fl", d, .8, 1.0, .09, 51)
    js += MOVE(f"{p}m", 470, 480, 0, d, 1640, 1630, .55, .6, "sine.inOut")
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)
