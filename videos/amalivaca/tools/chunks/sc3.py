# =========================================================== ESCENAS 26–38 · la promesa, la anciana que dudó, la roca hoy y el viejo canoero
# ---------------------------------------------------------------- 26 · al irse, Amalivaca… (la curiara se aleja; la gente despide desde la orilla)
def s26():
    p = "s26"; d = DUR[p]
    s = BG_ORI(p, "ori_ocaso", 26, 1140, sun_xy=(700, 760, 84), domes=((190, 400, 280),)) + ESTELA(p, 560, 1380, 380, col="#ffe2b0") + AVCAN(f"{p}k", p, "front", "side", tint="dusk") + PLAYA(p, 1640, "ori_ocaso", 26, 0, grass=False)
    P = ((130, 1800, 1.2, TAM, 0), (330, 1850, 1.25, TAW, 1), (760, 1850, 1.25, TAM, 2), (950, 1800, 1.2, TAW, 3))
    for k, (x, y, q, fn, c) in enumerate(P): s += fn(f"{p}p{k}", p, x, y, q, "back", "calm", k=c, tint="dusk")
    s += TNI(f"{p}n", p, 545, 1880, 1.6, tint="dusk", face="back")
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + ORIJS(p, d) + MOVE(f"{p}k", 470, 640, 0, d, 1390, 1330, 1.0, .74, "none") + AVJS(f"{p}k", d) + FT(f".{p}-es", {"x": -70}, {"x": 80, "duration": d, "ease": "none"}, 0) + FT(f"#{p}ka-aR", {"rotation": -140, "svgOrigin": "0 0"}, {"rotation": -164, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .3)}, 0)
    for k in range(4): js += FT(f"#{p}p{k}-a{'R' if k < 2 else 'L'}", {"rotation": -142 if k < 2 else 142, "svgOrigin": "0 0"}, {"rotation": -164 if k < 2 else 164, "duration": .3 + k * .03, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .3)}, 0) + PBREATH(f"{p}p{k}", d, 4, .9)
    js += FT(f"#{p}n-aR", {"rotation": -140, "svgOrigin": "0 0"}, {"rotation": -166, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .2)}, 0) + FT(f"#{p}n", {"y": 0}, {"y": -18, "duration": .3, "ease": "sine.out", "yoyo": True, "repeat": int(d / .3)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 27 · …prometió que nadie moriría (primer plano, la mano en alto y la luz)
def s27():
    p = "s27"; d = DUR[p]
    s = BG_ORI(p, "ori_ocaso", 27, 1180, domes=((180, 400, 280), (920, 380, 260))) + glowc(p, 540, 1310, 640, "#ffd070", .55, 4, "au") + f'<g transform="translate(540,1300)"><g class="{p}-hr">{halo_rayos(p + "h", 210, 18, "#ffe8a0", .55)}</g></g>'
    s += AMA(f"{p}a", p, 540, 2000, 2.55, "front", "calm") + TWINK(p, [(240, 1180, 1.2), (850, 1120, 1.4), (900, 1420, 1.0), (180, 1480, 1.1)])
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + ORIJS(p, d) + GLOWPULSE(f".{p}-au", d, .4, .75, .7) + ROTJS(f".{p}-hr", d, 18) + VIVO(f"{p}a", d, 1.2, 1.6, (.9,)) + TWJS(p, d)
    js += FT(f"#{p}a-aR", {"rotation": -20, "svgOrigin": "0 0"}, {"rotation": -152, "duration": .55, "ease": "back.out(1.4)"}, .02)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 28 · solo cambiarían de piel (una línea de luz baja por el anciano y lo deja joven)
def s28():
    p = "s28"; d = DUR[p]; X, Y, S = 540, 1780, 1.85; a, b = 1130, 1800
    s = BG_ORI(p, "ori_ocaso", 28, 1160, domes=((160, 400, 270), (930, 400, 300))) + PLAYA(p, 1660, "ori_ocaso", 28, 0, grass=False) + glowc(p, 540, 1440, 560, "#ffd070", .4, 4, "au")
    s += f'<clipPath id="{p}-cy"><rect id="{p}-ry" x="0" y="{a - 400}" width="1080" height="400"/></clipPath><clipPath id="{p}-co"><rect id="{p}-ro" x="0" y="{a}" width="1080" height="900"/></clipPath>'
    s += f'<g clip-path="url(#{p}-cy)">' + TAM(f"{p}y", p, X, Y, S, "front", "calm", k=1) + f'</g><g clip-path="url(#{p}-co)">' + TAM(f"{p}o", p, X, Y, S, "front", "calm", k=1, old=True) + '</g>'
    s += f'<g class="{p}-ln">' + glowc(p, 540, a, 210, "#fff0b0", .9, 6, "lg") + f'<rect x="300" y="{a - 4}" width="480" height="8" rx="4" fill="#fffbe0"/></g>' + TWINK(p, [(330, 1300, 1.2), (760, 1380, 1.3), (350, 1560, 1.0), (740, 1640, 1.1)])
    html, css = TITLE2(p, "CAMBIAR", "DE PIEL", 292, 150, "#f6f1de", "#ffcf6e")
    t0, du = .35, 1.0
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + ORIJS(p, d) + GLOWPULSE(f".{p}-au", d, .3, .6, .6) + TIN(f"#{p}-t", .12, d - .5) + TWJS(p, d, t0=.5)
    js += FT(f"#{p}-ro", {"attr": {"y": a, "height": 900}}, {"attr": {"y": b, "height": 200}, "duration": du, "ease": "sine.inOut"}, t0) + FT(f"#{p}-ry", {"attr": {"y": a - 400, "height": 400}}, {"attr": {"y": a - 400, "height": b - a + 400}, "duration": du, "ease": "sine.inOut"}, t0)
    js += FT(f".{p}-ln", {"y": 0}, {"y": b - a, "duration": du, "ease": "sine.inOut"}, t0) + FT(f".{p}-ln", {"opacity": 0}, {"opacity": 1, "duration": .15}, t0 - .1) + TO(f".{p}-ln", {"opacity": 0, "duration": .2}, t0 + du)
    js += "".join(ARMS(f"{p}{q}", 24, -24) for q in "yo")
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · una anciana dudó (primer plano)
def s29():
    p = "s29"; d = DUR[p]
    s = BG_ORI(p, "ori_ocaso", 29, 1180, sun_xy=(880, 760, 70), domes=((200, 420, 280),)) + TAW(f"{p}w", p, 540, 2010, 2.55, "front", "blank", k=3, old=True, tint="dusk")
    s += "".join(f'<g transform="translate({x},{y})"><g class="{p}-q"><text x="0" y="0" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="{z}" fill="#ffe2a4" stroke="#2a1430" stroke-width="10" paint-order="stroke" data-layout-ignore="true">?</text></g></g>' for x, y, z in ((250, 1330, 150), (860, 1300, 180)))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + ORIJS(p, d) + BLINK(f"{p}w", [.5, 1.3]) + PBREATH(f"{p}w", d, 3, 1.4) + FT(f"#{p}w-head", {"rotation": -5, "svgOrigin": "0 40"}, {"rotation": 6, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .5)}, .1)
    js += FT(f"#{p}w-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 158, "duration": .5, "ease": "power2.out"}, .1) + FT(f".{p}-q", {"opacity": 0, "y": 50, "scale": .5, "svgOrigin": "0 0"}, {"opacity": 1, "y": 0, "scale": 1, "duration": .4, "ease": "back.out(2)", "stagger": .22}, .35)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 30 · y por esa duda, dicen… (la luz se apaga y la curiara se pierde en la bruma)
def s30():
    p = "s30"; d = DUR[p]
    s = BG_ORI(p, "ori_ocaso", 30, 1150, sun_xy=(560, 960, 90), domes=((170, 420, 300), (940, 420, 330)), fog_op=.3) + glowc(p, 560, 1300, 480, "#ffd070", .7, 4, "au") + scrim(p, 740, 1110, .5, "#1a1028")
    s += AVCAN(f"{p}k", p, "back", "back", tint="dusk") + "".join(bruma(p, x, y, rx, 90, .5, 30 + k, "br2", "#c8a0b0") for k, (x, y, rx) in enumerate(((260, 1420, 420), (840, 1370, 440)))) + f'<rect class="{p}-dk" width="1080" height="1920" fill="#0c0a20" opacity="0"/>'
    js = CAM(p, 1.0, 1.04, 0, 0, 0, 0) + ORIJS(p, d) + MOVE(f"{p}k", 560, 600, 0, d, 1430, 1310, 1.0, .5, "power1.in") + AVJS(f"{p}k", d).replace(BLINK(f"{p}ka", [t for t in (.8, 2.4) if t < d - .1]), "") + FT(f".{p}-au", {"opacity": .7}, {"opacity": 0, "duration": d * .8, "ease": "power1.in"}, 0)
    js += FT(f".{p}-br2", {"x": -90, "opacity": .3}, {"x": 60, "opacity": .85, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-dk", {"opacity": 0}, {"opacity": .42, "duration": d * .9, "ease": "power1.in"}, .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · todos morimos (una hoja seca cae sobre el agua quieta)
def s31():
    p = "s31"; d = DUR[p]
    s = BG_ORI(p, "ori_ocaso", 31, 1080, sun_xy=(540, 1010, 100), domes=((180, 380, 230), (920, 400, 270)), fog_op=.2) + scrim(p, 740, 1110, .55, "#1a1028") + DARK(.2, "#0c0a20")
    s += RINGS_SVG(p, 540, 1560, 3, "#ffe2b0", "rg3", 4) + f'<g class="{p}-hj"><g transform="translate(540,1555)"><g id="{p}-hr">' + hoja_grande(f"{p}h", 0, 0, 1.5, 74, "#c8843a", "#7a4418", glow=False) + '</g></g></g>'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d) + FT(f".{p}-hj", {"y": -560, "x": -130}, {"y": 0, "x": 0, "duration": .95, "ease": "sine.in"}, 0) + FT(f"#{p}-hr", {"rotation": -46, "svgOrigin": "0 0"}, {"rotation": 0, "duration": .95, "ease": "sine.inOut"}, 0) + RINGS_JS(p, 540, 1560, .92, 3, .28, 1.3, 6, .7, "rg3", 1.8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 32 · hoy la lengua de los tamanacos ya no se habla (la fogata apagada; los signos suben y se deshacen)
def s32():
    p = "s32"; d = DUR[p]
    s = BG_ORI(p, "ori_noche", 32, 1130, moon_xy=(830, 660, 70), stars_n=90, domes=((200, 420, 300),)) + PLAYA(p, 1390, "ori_noche", 32, 0) + churuata(p, 150, 1490, .8, roof="#2f3a58", roof2="#1a2440", wall="#1c2540", door="#070b18") + churuata(p, 950, 1470, .7, roof="#2f3a58", roof2="#1a2440", wall="#1c2540", door="#070b18") + DARK(.16, "#050a1c")
    s += glowc(p, 540, 1560, 420, "#ffd98a", .3, 4, "au") + smoke(p, 540, 1650, 4, "smk", "#a8b8d8", 10, .5) + lenos(540, 1690, 1.25)
    for x in (250, 830): s += f'<g transform="translate({x},1760)"><rect x="-92" y="-30" width="184" height="44" rx="20" fill="#2a2430"/><rect x="-92" y="-30" width="184" height="11" rx="5" fill="#5a5064"/><circle cx="92" cy="-8" r="21" fill="#4a4054"/><circle cx="92" cy="-8" r="11" fill="none" stroke="#2a2430" stroke-width="4"/></g>'
    s += simbolos(p, [(420, 1540, 1.25), (680, 1560, 1.15), (550, 1420, 1.3), (380, 1340, 1.05), (720, 1360, 1.15)])
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + ORIJS(p, d) + GLOWPULSE(f".{p}-au", d, .1, .35, .9) + SWAY(f".{p}-gr", 1.4, d, "540 1935") + FT(f".{p}-smk", {"y": 0, "opacity": 0, "scale": .6}, {"y": -190, "opacity": .5, "scale": 1.4, "duration": 2.2, "ease": "sine.out", "stagger": .4, "repeat": 1, "immediateRender": False}, 0)
    js += FT(f".{p}-sy", {"y": 60, "opacity": 0, "scale": .8, "svgOrigin": "0 0"}, {"y": -20, "opacity": .95, "scale": 1, "duration": .8, "ease": "sine.out", "stagger": .16}, .05) + TO(f".{p}-sy", {"y": -170, "opacity": 0, "duration": 1.1, "ease": "power1.in", "stagger": .14}, 1.15)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 33 · pero la roca sigue contando (hoy, gente que llega a mirarla)
def s33():
    p = "s33"; d = DUR[p]
    s = BG_ORI(p, "ori_alba", 33, 1200, sun_xy=(140, 760, 74), domes=((180, 400, 250),), birds_n=5)
    s += roca(p, 640, 1560, 880, 1240, "ori_alba", gs=1.0, glow=.6, sol=(-.15, .79), luna=(.17, .72)) + RINGS_SVG(p, 508, 580, 3, "#ffe2a4", "r1", 4) + RINGS_SVG(p, 790, 667, 3, "#ffe2a4", "r2", 4) + AGUA(p, 1560, "ori_alba", amp=10)
    s += PLAYA(p, 1700, "ori_alba", 33, 1, grass=True) + VEC(f"{p}a", p, 760, 1770, 1.2, 1, "back", tint="dawn") + VEC(f"{p}b", p, 930, 1760, 1.25, 2, "back", tint="dawn") + VEC(f"{p}c", p, 600, 1810, 1.4, 4, "back", tint="dawn")
    js = CAMAT(p, 600, 800, 1.0, 1.1, 600, 760, 540, 640) + ORIJS(p, d) + AGUAJS(p, d) + BIRDJS(p, d, 5) + SWAY(f".{p}-gr", 1.4, d, "540 1935") + GLOWPULSE(f".{p}-gw", d, .25, .85, .7) + RINGS_JS(p, 508, 580, .3, 3, .5, 1.7, 5, .55, "r1") + RINGS_JS(p, 790, 667, .6, 3, .5, 1.7, 5, .5, "r2")
    js += FT(f"#{p}c-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 146, "duration": .45, "ease": "back.out(1.6)"}, .35) + "".join(PBREATH(f"{p}{q}", d, 4, 1.0) + IDLE(f"{p}{q}", d, 1.6, 1.5) for q in "abc")
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · tarjeta MINIHISTORIA (luz ámbar)
def s34():
    p = "s34"; d = DUR[p]
    s = BG_ORI(p, "ori_amber", 34, 1380, sun_xy=(540, 1390, 118), domes=((160, 420, 290), (940, 400, 260))) + DARK(.16) + RINGS_SVG(p, 540, 1640, 3, "#ffe0a0", "ring", 3) + BADGE(p, 540, 480, .34) + VCAN(f"{p}k", p, "side", tint="sil")
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + ORIJS(p, d) + RINGS_JS(p, 540, 1640, .1, 3, .3, 1.0, 5, .5, "ring", 1.8) + MOVE(f"{p}k", 500, 590, 0, d, 1660, 1656, .95, .95) + ROCK(f"{p}kc", d) + REMAR(f"{p}kpd", d) + BOGA(f"{p}kv", d)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · comía moriche mientras remaba (de cerca)
def s35():
    p = "s35"; d = DUR[p]
    s = BG_ORI(p, "ori_amber", 35, 1130, sun_xy=(220, 720, 80), domes=((860, 440, 300),)) + scrim(p, 740, 1110, .4, "#1a0a06") + ESTELA(p, 520, 1650, 700, col="#ffd8a0")
    s += VCAN(f"{p}k", p, "front", "calm", eat=True) + AGUA(p, 1720, "ori_amber", amp=14)
    js = CAMAT(p, 560, 1400, 1.0, 1.12, 560, 1400) + ORIJS(p, d) + AGUAJS(p, d) + MOVE(f"{p}k", 480, 530, 0, d, 1600, 1596, 1.55, 1.55) + ROCK(f"{p}kc", d) + REMAR(f"{p}kpd", d, -8, 10, 1.4) + BLINK(f"{p}kv", [.4, 1.4]) + PBREATH(f"{p}kv", d, 3, 1.2)
    js += FT(f"#{p}kv-eat", {"rotation": -62, "svgOrigin": "0 0"}, {"rotation": 0, "duration": .42, "ease": "power2.inOut", "yoyo": True, "repeat": 3, "repeatDelay": .16}, .05) + FT(f"#{p}kv-mouth", {"scaleY": 1, "svgOrigin": "0 26"}, {"scaleY": 1.7, "duration": .16, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .16)}, .3) + FT(f".{p}-es", {"x": -70}, {"x": 60, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · y lanzaba las semillas hacia atrás, sin mirar
def s36():
    p = "s36"; d = DUR[p]
    s = BG_ORI(p, "ori_amber", 36, 1120, sun_xy=(860, 700, 76), domes=((560, 340, 200),)) + scrim(p, 740, 1110, .4, "#1a0a06") + PLAYA(p, 1520, "ori_amber", 36, 0, "py0", False, "#5a3418").replace("M-30 1550 Q540 1460 1110 1560", "M-30 1430 Q300 1440 430 1600 Q470 1700 380 1960") + ESTELA(p, 650, 1560, 460, col="#ffd8a0")
    s += "".join(f'<g transform="translate({x},{y})"><g class="{p}-rs{k}" opacity="0"><ellipse cx="0" cy="8" rx="34" ry="9" fill="#2a1408"/>{semilla(0, 0, .9, 70)}</g></g>' for k, (x, y) in enumerate(((150, 1620), (270, 1720), (110, 1790))))
    s += VCAN(f"{p}k", p, "side", "calm")
    T0 = [round(max(.2, T(p, 10, 10, -.1)) + k * .8, 3) for k in range(3)]; tg = ((150, 1620), (270, 1720), (110, 1790))
    s += "".join(f'<g class="{p}-sx{k}" opacity="0"><g transform="translate(610,1290)">{semilla(0, 0, 1.05)}</g></g>' for k in range(3))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + ORIJS(p, d) + MOVE(f"{p}k", 610, 720, 0, d, 1540, 1536, 1.28, 1.28) + ROCK(f"{p}kc", d) + REMAR(f"{p}kpd", d, -14, 18, 1.2) + BLINK(f"{p}kv", [.6, 1.9], 26, -2) + PBREATH(f"{p}kv", d, 3, 1.3) + FT(f"#{p}kv-aR", {"rotation": -62, "svgOrigin": "0 0"}, {"rotation": -40, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .6)}, 0) + FT(f".{p}-es", {"x": -60}, {"x": 70, "duration": d, "ease": "none"}, 0)
    for k, t in enumerate(T0):
        gx, gy = tg[k][0] - 610, tg[k][1] - 1290
        js += FT(f"#{p}kv-aL", {"rotation": 20, "svgOrigin": "0 0"}, {"rotation": 160, "duration": .24, "ease": "power2.in", "immediateRender": k == 0}, round(t - .18, 3)) + TO(f"#{p}kv-aL", {"rotation": 20, "duration": .28, "ease": "sine.out"}, round(t + .16, 3))
        js += SET(f".{p}-sx{k}", {"opacity": 1}, t) + LANZA(f".{p}-sx{k}", t, gx, gy, 260, .62, 0).replace('"rotation": 0', '"rotation": 0') + SET(f".{p}-sx{k}", {"opacity": 0}, round(t + .63, 3)) + FT(f".{p}-rs{k}", {"opacity": 0}, {"opacity": 1, "duration": .05}, round(t + .61, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · «Nunca las vas a ver crecer», se reían (los vecinos desde la orilla)
def s37():
    p = "s37"; d = DUR[p]
    s = BG_ORI(p, "ori_amber", 37, 1110, sun_xy=(200, 700, 76), domes=((880, 420, 300),)) + scrim(p, 740, 1110, .42, "#1a0a06") + VCAN(f"{p}k", p, "side", tint="amber") + PLAYA(p, 1500, "ori_amber", 37, 0, grass=False, sand="#4a2a14")
    P = ((190, 1780, 1.42, 0), (450, 1810, 1.36, 1), (900, 1780, 1.42, 2))
    for k, (x, y, q, c) in enumerate(P): s += VEC(f"{p}p{k}", p, x, y, q, c, "front", "laugh", tint="amber")
    s += VEC(f"{p}n", p, 680, 1850, 1.7, 4, "front", "laugh", tint="amber")
    s += "".join(f'<g transform="translate({x},{y})"><text class="{p}-ja" x="0" y="0" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="{z}" fill="#ffe2a4" stroke="#2a1008" stroke-width="9" paint-order="stroke" data-layout-ignore="true" opacity="0">¡JA!</text></g>' for x, y, z in ((170, 1200, 84), (450, 1250, 92), (900, 1250, 88), (690, 1200, 76)))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d) + MOVE(f"{p}k", 200, 640, 0, d, 1330, 1326, .62, .62, "none") + ROCK(f"{p}kc", d) + REMAR(f"{p}kpd", d) + BOGA(f"{p}kv", d)
    for i, per in ((f"{p}p0", .16), (f"{p}p1", .18), (f"{p}p2", .15), (f"{p}n", .14)): js += FT(f"#{i}-body", {"y": 0}, {"y": -9, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / per)}, 0) + FT(f"#{i}-head", {"rotation": -6, "svgOrigin": "0 40", "y": 0}, {"rotation": 7, "y": -8, "duration": per * 2, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / per / 2)}, 0)
    js += FT(f"#{p}p0-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -128, "duration": .4, "ease": "back.out(1.6)"}, .3) + FT(f"#{p}p2-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 126, "duration": .4, "ease": "back.out(1.6)"}, .5) + ARMS(f"{p}p1", -20, 20)
    js += FT(f".{p}-ja", {"opacity": 0, "scale": .4, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1, "duration": .3, "ease": "back.out(2)", "stagger": .3}, .4) + TO(f".{p}-ja", {"opacity": 0, "y": -50, "duration": .5, "stagger": .2}, 1.9)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 38 · «No son para mí»
def s38():
    p = "s38"; d = DUR[p]; tq = T(p, 11, 11, -.15)
    s = BG_ORI(p, "ori_amber", 38, 1160, sun_xy=(970, 700, 58), domes=((200, 420, 280),)) + scrim(p, 740, 1110, .4, "#1a0a06") + glowc(p, 540, 1380, 560, "#ffcf7a", .4, 4, "au") + VIEJO(f"{p}v", p, 540, 2030, 2.5, "front", "calm")
    s = s.replace(f'<g id="{p}v-aL">', f'<g id="{p}v-aL">{semilla(0, 128, .9)}') + TWINK(p, [(300, 1760, 1.0), (380, 1660, .8), (240, 1650, .9)])
    html, css = TITLE2(p, "NO SON", "PARA MÍ", 292, 150, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + ORIJS(p, d) + GLOWPULSE(f".{p}-au", d, .25, .5, .8) + VIVO(f"{p}v", d, 1.6, 1.7, (.5, 1.9)) + TALK(f"{p}v", d, max(.1, tq)) + TWJS(p, d) + TIN(f"#{p}-t", tq, d - .28)
    js += FT(f"#{p}v-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 26, "duration": .6, "ease": "power2.out"}, .15)
    return wrap(p, s, js, html, css)

