# =========================================================== ESCENAS 39–47 · años después: la creciente, las palmas y el viejo en la última canoa
# ---------------------------------------------------------------- 39 · años después, una noche (las semillas se vuelven palmas mientras anochece)
def s39():
    p = "s39"; d = DUR[p]
    s = BG_ORI(p, "ori_amber", 39, 1130, sun_xy=(220, 760, 76), rays_on=False, domes=((860, 440, 300),)) + PLAYA(p, 1500, "ori_amber", 39, 0, grass=False, sand="#4a2a14")
    s += f'<g class="{p}-nt" opacity="0"><rect width="1080" height="1920" fill="#0a1638" opacity=".78"/>' + stars(p, 39, 90, 900) + '</g>' + f'<g class="{p}-mn" opacity="0">' + moon(p, 860, 640, 66) + '</g>'
    P = ((150, 1640, .92, 1), (390, 1580, .74, 4), (640, 1570, .7, 6), (900, 1650, .95, 2)); Q = ((270, 1800, .9), (760, 1790, .9), (520, 1700, .7))
    for k, (x, y, q, sd) in enumerate(P): s += f'<g transform="translate({x},{y})"><g class="{p}-g{k}">{PAL_MOR(p, 0, 0, q, "ori_noche", "mor", 620, sd)}</g></g>'
    for k, (x, y, q) in enumerate(Q): s += brote(f"{p}b{k}", x, y, q)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d) + MORJS(p, d, deg=2) + "".join(FT(f".{p}-g{k}", {"scale": .02, "svgOrigin": "0 0"}, {"scale": 1, "duration": 1.3, "ease": "power2.out"}, round(.05 + k * .12, 3)) for k in range(4)) + "".join(BROTA(f"{p}b{k}", .25 + k * .2, .8) for k in range(3))
    js += FT(f".{p}-nt", {"opacity": 0}, {"opacity": 1, "duration": 1.2, "ease": "sine.inOut"}, .45) + FT(f".{p}-mn", {"opacity": 0, "y": 160}, {"opacity": 1, "y": 0, "duration": 1.2, "ease": "sine.out"}, .55) + FT(f"#{p}-sun", {"y": 0}, {"y": 460, "opacity": 0, "duration": 1.0, "ease": "sine.in"}, .15)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 40 · el río se metió en las casas
def s40():
    p = "s40"; d = DUR[p]
    s = BG_ORI(p, "ori_noche", 40, 1120, stars_n=40, domes=((900, 420, 300),)) + CASA(p, 470, 1590, 1.35) + f'<g class="{p}-bk">' + '<g transform="translate(860,1660) rotate(12)"><path d="M-52 -62 L52 -62 L40 22 L-40 22Z" fill="#a8743a"/><path d="M-50 -40 L50 -40 M-46 -16 L46 -16" stroke="#6a4420" stroke-width="5"/></g></g>'
    s += VEC(f"{p}w", p, 400, 1800, 1.3, 3, "front", "scared", tint="night") + VEC(f"{p}n", p, 620, 1810, 1.5, 4, "front", "scared", tint="night") + LINT(p, 262, 1330, 1.1, 0)
    s += AGUA(p, 1720, "ori_noche", amp=26, op=.94) + rain(p, 40, 70)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d) + AGUAJS(p, d, amp=110) + FT(f".{p}-ag", {"y": 60}, {"y": -110, "duration": d, "ease": "sine.inOut"}, 0) + LLUVIA(p, d) + FLK(f".{p}-win", d, .72, 1.0, .14, 4) + FLK(f".{p}-lt", d, .5, .85, .13, 6) + FT(f".{p}-bk", {"x": 0, "y": 40}, {"x": 90, "y": -70, "duration": d, "ease": "sine.inOut"}, 0)
    js += VIVO(f"{p}w", d, 2.4, .8, (.7, 1.6)) + VIVO(f"{p}n", d, 2.6, .7, (1.1,)) + FT(f"#{p}w-aL", {"rotation": 60, "svgOrigin": "0 0"}, {"rotation": 146, "duration": .4, "ease": "back.out(1.4)"}, .02) + FT(f"#{p}n-aL", {"rotation": 10, "svgOrigin": "0 0"}, {"rotation": 70, "duration": .4, "ease": "power2.out"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · huyeron en canoas, sin ver la orilla (niebla y faroles)
def s41():
    p = "s41"; d = DUR[p]
    s = BG_ORI(p, "ori_noche", 41, 1100, stars_n=0, domes=(), jungle=False, fog_op=.4)
    G = (("a", [(2, -90, .92, "side"), (1, 90, .92, "front")], 330, 540, 1290, .72), ("b", [(0, -100, .95, "side"), (3, 70, .92, "front"), (4, 170, 1.1, "front")], 760, 620, 1540, 1.12))
    for k, (nm, who, x0, x1, y, q) in enumerate(G):
        sv, (lx, ly) = GCAN(f"{p}{nm}", p, who, 270, "night", True, k); s += sv.replace(f'<g id="{p}{nm}-sc">', f'<g id="{p}{nm}-sc">' + glowc(p, lx, ly, 300, "#ffbf5a", .5, 30 + k, "lt")) .replace('</g></g></g>', '</g></g></g>', 1)
        s = s[:-len('</g></g>')] + f'<path d="M{lx:.0f} {ly - 60:.0f} L{lx:.0f} -30" stroke="#3a2414" stroke-width="6"/>' + LINT(p, lx, ly, .9, k, "lz") + '</g></g>'
        if k == 0: s += "".join(bruma(p, x, y_, rx, 100, .55, 50 + j, "br2", "#8aa0c8") for j, (x, y_, rx) in enumerate(((240, 1330, 420), (820, 1300, 460))))
    s += "".join(bruma(p, x, y_, rx, 120, .5, 60 + j, "br3", "#8aa0c8") for j, (x, y_, rx) in enumerate(((160, 1700, 460), (900, 1740, 480)))) + rain(p, 41, 60)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + ORIJS(p, d) + LLUVIA(p, d) + FT(f".{p}-br2", {"x": -90}, {"x": 110, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-br3", {"x": 80}, {"x": -90, "duration": d, "ease": "sine.inOut"}, 0) + FLK(f".{p}-lt", d, .35, .6, .13, 3) + FLK(f".{p}-lz", d, .55, .85, .13, 5)
    for k, (nm, who, x0, x1, y, q) in enumerate(G):
        i = f"{p}{nm}"; js += MOVE(i, x1 - 90, x1, 0, d, y, y - 6, q, q) + ROCK(f"{i}c", d, 2.6, 1.1) + REMAR(f"{i}pd", d, -16, 24, .9) + BOGA(f"{i}w0", d, -64, -34, .9, 6) + "".join(VIVO(f"{i}w{n}", d, 3.0, .9, (.6 + n * .3, 2.0 + n * .2)) if n else BLINK(f"{i}w{n}", [.8, 2.1], 26 if who[0][3] == "side" else 0, -2) for n in range(len(who)))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · y asomando del agua, una tras otra, las palmas
def s42():
    p = "s42"; d = DUR[p]
    s = BG_ORI(p, "ori_noche", 42, 1080, stars_n=50, domes=(), jungle=False, fog_op=.4)
    P = ((820, 1175, .30), (700, 1235, .46), (880, 1330, .70), (640, 1480, 1.0)); T4 = [T(p, 13, 1, -.05), T(p, 13, 4, -.1), T(p, 13, 6, -.1), T(p, 13, 8, -.1)]; order = (3, 2, 1, 0)
    for k, (x, y, q) in enumerate(P): s += EMERGE(p, k, x, y, q)
    s += "".join(bruma(p, x, y_, rx, 90, .45, 50 + j, "br2", "#8aa0c8") for j, (x, y_, rx) in enumerate(((880, 1240, 420), (400, 1400, 420))))
    s += MV(f"{p}k", curiara(f"{p}c", p, VEC(f"{p}w0", p, -110, 62, .95, 0, "side", "calm") + VEC(f"{p}w1", p, 70, 62, .92, 1, "back", "calm"), 290, "night", canalete(f"{p}pd", -30, -132, .7, 10)) + '<path d="M232 -170 L232 -40" stroke="#3a2414" stroke-width="7"/>' + LINT(p, 232, -110, 1.0, 0)) + AGUA(p, 1790, "ori_noche", amp=16)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d) + AGUAJS(p, d) + MORJS(p, d, deg=2) + MOVE(f"{p}k", 230, 330, 0, d, 1720, 1700, 1.15, 1.1) + ROCK(f"{p}c", d, 2) + REMAR(f"{p}pd", d, -14, 22, 1.0) + BOGA(f"{p}w0", d, -60, -34, 1.0) + BLINK(f"{p}w0", [.9, 2.4], 26, -2) + IDLE(f"{p}w1", d, 2, 1.2) + FLK(f".{p}-lt", d, .5, .85, .13, 6)
    js += FT(f"#{p}w1-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -122, "duration": .4, "ease": "back.out(1.6)"}, round(T4[0] + .25, 3)) + FT(f".{p}-br2", {"x": -80, "opacity": .55}, {"x": 90, "opacity": .2, "duration": d, "ease": "sine.inOut"}, 0) + "".join(ASOMA(p, order[k], t) for k, t in enumerate(T4))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · les marcaron el camino al cerro (la fila de palmas, vista desde lo alto, lleva a tierra firme)
def s43():
    p = "s43"; d = DUR[p]
    s = BG_ORI(p, "ori_madrug", 43, 1080, sun_xy=(560, 1010, 84), domes=((100, 340, 170), (1000, 320, 150)), jungle=False, fog_op=.26) + _dome(560, 1190, 660, 330, "#26304c", "#ffd0a0") + "".join(bruma(p, x, 1190, 330, 34, .55, 80 + j, "br2", "#d8a8b4") for j, x in enumerate((330, 790))) + scrim(p, 740, 1090, .5, "#141838")
    P = ((520, 1235, .22), (640, 1275, .27), (470, 1330, .33), (690, 1395, .42), (390, 1480, .54), (770, 1590, .70), (280, 1720, .88))
    pts = [(250, 1890), (430, 1740), (640, 1610), (500, 1500), (600, 1400), (560, 1320), (580, 1250), (560, 1190)]
    s += f'<path class="{p}-ca" d="M250 1890 C420 1760 720 1700 620 1570 C540 1470 660 1420 570 1330 C540 1290 590 1250 560 1190" pathLength="1" stroke="#ffe2a0" stroke-width="13" stroke-linecap="round" fill="none" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" opacity=".55"/>'
    for k, (x, y, q) in enumerate(P): s += EMERGE(p, k, x, y, q, "ori_madrug", 420, "#ffd98a")
    for k, (x, y, q) in enumerate(((560, 1560, .36), (590, 1390, .24))): s += MV(f"{p}k{k}", curiara(f"{p}c{k}", p, VEC(f"{p}w{k}a", p, -80, 62, .95, k, "back") + VEC(f"{p}w{k}b", p, 90, 62, .95, k + 1, "back"), 260, "dawn") + LINT(p, 200, -90, 1.2, k))
    js = CAMAT(p, 560, 1200, 1.0, 1.12, 560, 1200, 540, 1200) + ORIJS(p, d) + MORJS(p, d, deg=2) + "".join(ASOMA(p, 6 - k, .02 + k * .09, .3) for k in range(7)) + FT(f".{p}-ca", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": 1.2, "ease": "sine.inOut"}, .25) + FLK(f".{p}-lt", d, .5, .85, .13, 6)
    js += MOVE(f"{p}k0", 640, 520, 0, d, 1620, 1490, .4, .32) + MOVE(f"{p}k1", 600, 570, 0, d, 1400, 1290, .24, .18) + ROCK(f"{p}c0", d, 2) + ROCK(f"{p}c1", d, 2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 44 · el viejo iba en la última canoa
def s44():
    p = "s44"; d = DUR[p]
    s = BG_ORI(p, "ori_madrug", 44, 1120, sun_xy=(880, 1040, 86), domes=((900, 520, 260),), jungle=False) + scrim(p, 740, 1090, .5, "#141838")
    s += PAL_MOR(p, 130, 1420, .62, "ori_madrug", h=520, seed=3) + PAL_MOR(p, 560, 1300, .4, "ori_madrug", h=520, seed=5) + PAL_MOR(p, 760, 1240, .28, "ori_madrug", h=520, seed=7)
    for k, (x, y, q) in enumerate(((880, 1290, .34), (690, 1380, .5))): s += MV(f"{p}g{k}", curiara(f"{p}gc{k}", p, VEC(f"{p}g{k}a", p, -80, 62, .95, k + 2, "back") + VEC(f"{p}g{k}b", p, 90, 62, .95, k, "back"), 260, "dawn") + LINT(p, 200, -90, 1.1, 2 + k))
    s += ESTELA(p, 400, 1690, 560, col="#ffe0c8") + VCAN(f"{p}k", p, "front", "calm", tint="dawn", lamp=True, k=1) + AGUA(p, 1760, "ori_madrug", amp=14)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d) + AGUAJS(p, d) + MORJS(p, d) + MOVE(f"{p}g0", 850, 890, 0, d, 1290, 1274, .34, .3) + MOVE(f"{p}g1", 640, 730, 0, d, 1390, 1362, .52, .46) + ROCK(f"{p}gc0", d, 2) + ROCK(f"{p}gc1", d, 2)
    js += MOVE(f"{p}k", 330, 440, 0, d, 1650, 1642, 1.35, 1.35) + ROCK(f"{p}kc", d) + REMAR(f"{p}kpd", d, -14, 18, 1.3) + BOGA(f"{p}kv", d, -56, -30, 1.3, 4) + BLINK(f"{p}kv", [.7, 2.0]) + FT(f".{p}-es", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + FLK(f".{p}-lt", d, .5, .85, .13, 6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 45 · lanzando semillas hacia atrás (de cerca, ya amanece)
def s45():
    p = "s45"; d = DUR[p]
    s = BG_ORI(p, "ori_oro", 45, 1140, sun_xy=(830, 760, 90), domes=((180, 420, 280),), jungle=True) + scrim(p, 740, 1110, .45, "#2a1c28") + PAL_MOR(p, 130, 1500, .62, "ori_oro", h=520, seed=3) + PAL_MOR(p, 960, 1480, .56, "ori_oro", h=520, seed=5)
    s += VCAN(f"{p}k", p, "front", "calm", basket=True) + AGUA(p, 1770, "ori_oro", amp=14)
    s += RINGS_SVG(p, 150, 1700, 2, "#fff3d0", "ra", 4) + RINGS_SVG(p, 260, 1640, 2, "#fff3d0", "rb", 4)
    s += "".join(f'<g class="{p}-sx{k}" opacity="0"><g transform="translate(420,1230)">{semilla(0, 0, 1.25)}</g></g>' for k in range(3))
    T0 = (.35, 1.05, 1.75); tg = ((150, 1700), (260, 1640), (90, 1650))
    js = CAMAT(p, 500, 1420, 1.0, 1.1, 500, 1420) + ORIJS(p, d) + AGUAJS(p, d) + MORJS(p, d) + MOVE(f"{p}k", 560, 610, 0, d, 1630, 1626, 1.62, 1.62) + ROCK(f"{p}kc", d) + REMAR(f"{p}kpd", d, -10, 12, 1.4) + VIVO(f"{p}kv", d, 1.6, 1.4, (.6, 1.9)) + ARMS(f"{p}kv", 20, -46)
    for k, t in enumerate(T0):
        js += FT(f"#{p}kv-aL", {"rotation": 20, "svgOrigin": "0 0"}, {"rotation": 162, "duration": .24, "ease": "power2.in", "immediateRender": k == 0}, round(t - .18, 3)) + TO(f"#{p}kv-aL", {"rotation": 20, "duration": .28, "ease": "sine.out"}, round(t + .18, 3))
        js += SET(f".{p}-sx{k}", {"opacity": 1}, t) + LANZA(f".{p}-sx{k}", t, tg[k][0] - 420, tg[k][1] - 1230, 240, .66, 0) + SET(f".{p}-sx{k}", {"opacity": 0}, round(t + .66, 3))
    js += RINGS_JS(p, 150, 1700, T0[0] + .64, 2, .25, 1.2, 3, .8, "ra", 1.0) + RINGS_JS(p, 260, 1640, T0[1] + .64, 2, .25, 1.2, 3, .8, "rb", 1.0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 46 · y tú… ¿qué estás sembrando para los que vienen detrás? (una semilla que brota en la mano abierta)
def s46():
    p = "s46"; d = DUR[p]
    s = BG_ORI(p, "ori_oro", 46, 1180, sun_xy=(190, 802, 76), domes=((860, 440, 300),)) + scrim(p, 740, 1110, .45, "#2a1c28") + glowc(p, 540, 1560, 520, "#ffe8a0", .6, 4, "au")
    s += palma(f"{p}m", 560, 1990, 1.75, 0, "#a06a45", "#6a4028") + brote(f"{p}b", 550, 1800, 2.3) + semilla(550, 1810, 2.0, 12) + TWINK(p, [(330, 1420, 1.1), (780, 1380, 1.3), (300, 1640, .9), (820, 1600, 1.0)])
    html, css = TITLE2(p, "¿QUÉ ESTÁS", "SEMBRANDO?", 292, 142, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + ORIJS(p, d) + GLOWPULSE(f".{p}-au", d, .35, .7, .9) + BROTA(f"{p}b", .7, 1.3) + TWJS(p, d, t0=.8) + FT(f"#{p}m", {"y": 40}, {"y": 0, "duration": .6, "ease": "power2.out"}, 0) + TIN(f"#{p}-t", T(p, 15, 2, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 47 · tarjeta final (insignia; cae una semilla de moriche y brota; la pantalla se funde a negro)
def s47():
    p = "s47"; d = DUR[p]
    s = BG_ORI(p, "ori_noche", 47, 1420, stars_n=140, domes=((160, 420, 230), (930, 420, 260))) + PLAYA(p, 1640, "ori_noche", 47, 0) + glowc(p, 540, 1600, 460, "#ffe08a", 0, 4, "au") + BADGE(p, 540, 654, .36)
    s += f'<g class="{p}-sm"><g transform="translate(540,1690)"><g id="{p}-sr">{semilla(0, 0, 1.6)}</g></g></g>' + brote(f"{p}b", 540, 1690, 1.75) + TWINK(p, [(390, 1500, 1.0), (700, 1460, 1.2), (430, 1390, .8), (660, 1600, .9)])
    html = (f'<div id="{p}-top"><span>¿QUÉ ESTÁS SEMBRANDO?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 52, "#ffd98a") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + ORIJS(p, d) + SWAY(f".{p}-gr", 1.4, d, "540 1935")
    js += FT(f".{p}-sm", {"y": -420, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .7, "ease": "bounce.out"}, 1.0) + FT(f"#{p}-sr", {"rotation": -200, "svgOrigin": "0 0"}, {"rotation": 14, "duration": .7, "ease": "power1.out"}, 1.0)
    js += BROTA(f"{p}b", 1.95, 1.6) + FT(f".{p}-au", {"opacity": 0}, {"opacity": .6, "duration": 1.0, "ease": "sine.out"}, 1.9) + TWJS(p, d, t0=2.3)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)

