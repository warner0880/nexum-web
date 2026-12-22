# =========================================================== ESCENAS 12–25 · las manchas, la fosa, el fuego y el regreso
# ---------------------------------------------------------------- 12 · hasta que un día… (se lava las manos al amanecer)
def s12():
    p = "s12"; d = DUR[p]
    s = CALLE_F(p, "alba", 12, 1440, [dict(x=-60, w=600, v=1, plan="VP"), dict(x=540, w=640, v=2, plan="PV")], None, (190, 610, 70)) + scrim(p, 740, 1130, .55, "#241a18")
    s += f'<rect x="560" y="1560" width="330" height="26" rx="6" fill="#5a3f26"/><path d="M590 1584 L574 1800 M860 1584 L876 1800" stroke="#4a321e" stroke-width="22" stroke-linecap="round"/>' + palangana(p, 725, 1560, 1.3)
    s += MV(f"{p}e", EUS(f"{p}e", p, 0, 0, 1.0, "side", "calm", None))
    js = CAM(p, 1.0, 1.08, 0, -14, 0, 0) + CALLEJS(p, d, fogs=False) + PLACE(f"{p}e", 440, 1800, 1.7) + PBREATH(f"{p}e", d, 5, 1.0) + FT(f"#{p}e-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 13, "duration": .7, "ease": "power2.inOut"}, .15)
    for a, sg in (("aL", 1), ("aR", 1)): js += FT(f"#{p}e-{a}", {"rotation": -58 * sg, "svgOrigin": "0 0"}, {"rotation": -72 * sg, "duration": .24, "ease": "sine.inOut", "yoyo": True, "repeat": 7}, 0 if a == "aL" else .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · las manchas aparecieron en su propia piel (sus manos, vistas por él)
def s13():
    p = "s13"; d = DUR[p]
    s = TIERRA(p, 13, ("#8a7858", "#6e5e44", "#7c6b4e", "#645439"), 540, 1300).replace('fill="#4a4038"', 'fill="#a8946c"') + DARK(.12, "#1a1208") + f'<g transform="translate(540,1770) scale(2.9,3.2)">' + palangana(p, 0, 0, 1.0) + '</g>'
    s += manos_lavar(f"{p}m", p, 540, 1690, 1.36) + scrim(p, 740, 1130, .5, "#140e08")
    html, css, jn = ETI(p, "LAS MANCHAS", 292, 146, "#e8dcff", .3, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + jn + MANCHAS(f".{p}m-mc", .25, .16, .55) + "".join(FT(f"#{p}m-{h}", {"y": 0}, {"y": a, "duration": .09, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .09)}, 0) for h, a in (("hL", 5), ("hR", -5)))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · una noche, al borde de la fosa (tambalea junto a su carreta)
def s14():
    p = "s14"; d = DUR[p]
    IN = f'<g transform="translate(196,1412) scale(.78)">{carreton(f"{p}c", p, straps=False, load=False, shafts=False, **FAR)}</g>' + MV(f"{p}e", EUS(f"{p}e", p, 0, 0, 1.0, "front", "sad", "night", stains=True, mask=False))
    s = FOSA(p, 1160, 14, glow=IN, moon_xy=(860, 600, 64))
    html, css, jn = ETI(p, "LA FOSA", 292, 170, "#cfd8ea", T(p, 5, 4, .1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -16) + CAMPOJS(p, d) + jn + GWFLK(p, d, .18, .32) + FT(f"#{p}c-lm", {"rotation": -5, "svgOrigin": "0 0"}, {"rotation": 5, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += MOVE(f"{p}e", 470, 600, 0, 1.5, 1440, 1440, 1.2, 1.2, "power1.out") + LEGS(f"{p}e", 1.5, .75, 10, 0, ("aL",), 5) + FT(f"#{p}e", {"rotation": -5, "svgOrigin": "0 0"}, {"rotation": 6, "duration": .62, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0)
    js += FT(f"#{p}e-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -128, "duration": .7, "ease": "power2.out"}, .9) + BLINK(f"{p}e", [.9, 1.7])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 15 · cayó
def s15():
    p = "s15"; d = DUR[p]
    IN = f'<g id="{p}-ro">' + MV(f"{p}e", EUS(f"{p}e", p, 0, 0, 1.0, "front", "surprised", "night", stains=True, hat=False)) + '</g>' + MV(f"{p}h", sombrero_paja(0, 0, 1.5))
    s = FOSA(p, 1120, 14, glow=IN, moon_xy=(200, 600, 60)) + POLVO(p, 600, 1690, 5, "#6a5a48", "pv", 80, 6)
    js = CAM(p, 1.12, 1.24, -20, -20, 20, -20) + CAMPOJS(p, d) + MOVE(f"{p}e", 600, 620, .1, .75, 1440, 1700, 1.3, 1.3, "power2.in") + FT(f"#{p}-ro", {"rotation": 0, "svgOrigin": "600 1440"}, {"rotation": 34, "duration": .65, "ease": "power2.in"}, .1)
    js += "".join(FT(f"#{p}e-{a}", {"rotation": r0, "svgOrigin": "0 0"}, {"rotation": r1, "duration": .4, "ease": "power2.out"}, .08) for a, r0, r1 in (("aL", 30, 140), ("aR", -30, -140)))
    js += MOVE(f"{p}h", 600, 850, .16, 1.3, 1040, 1600, 1.0, 1.0, "power1.in") + FT(f"#{p}h-sc", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 150, "duration": 1.1, "ease": "none"}, .16) + POLVOJS(p, .7) + SHAKE(p, .74, 10, 5, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · entre los mismos muertos que había llevado (desde arriba, cierra los ojos)
def s16():
    p = "s16"; d = DUR[p]
    s = TIERRA(p, 16) + "".join(bulto(x, y, sc, ro, c) for x, y, sc, ro, c in ((250, 330, 1.7, -14, 3), (840, 300, 1.7, 12, 0), (560, 500, 1.8, -4, 4), (130, 620, 1.7, 24, 1), (950, 620, 1.7, -28, 5), (500, 760, 1.8, 7, 2), (120, 1050, 1.8, -66, 5), (985, 1040, 1.8, 72, 3), (170, 1560, 1.9, -98, 4), (930, 1580, 1.9, 82, 0)))
    s += f'<g transform="rotate(-9 540 1300)">' + MV(f"{p}e", EUS(f"{p}e", p, 0, 0, 1.0, "front", "sad", "night", stains=True, hat=False, shadow=False, ext="")) + '</g>' + sombrero_paja(770, 1220, 1.7, 24) + DARK(.16, "#04070f") + scrim(p, 740, 1110, .3)
    js = CAM(p, 1.16, 1.0, 0, 0, 30, 0) + FLK(f".{p}-tl", d, .24, .34, .3, 6) + PLACE(f"{p}e", 540, 1800, 2.1) + PBREATH(f"{p}e", d * .6, 3, 1.4) + FT(f"#{p}e-eyes", {"scaleY": 1, "opacity": 1, "transformOrigin": "50% 50%"}, {"scaleY": .1, "opacity": 0, "duration": .6, "ease": "power2.in"}, .7) + FT(f"#{p}e-lid", {"opacity": 0}, {"opacity": 1, "duration": .2}, 1.15)
    js += FT(f"#{p}e-aL", {"rotation": 34, "svgOrigin": "0 0"}, {"rotation": 26, "duration": 1.2, "ease": "sine.out"}, 0) + FT(f"#{p}e-aR", {"rotation": -52, "svgOrigin": "0 0"}, {"rotation": -40, "duration": 1.2, "ease": "sine.out"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · nadie bajó por él (desde el fondo de la fosa: los de arriba se van)
def s17():
    p = "s17"; d = DUR[p]
    s = defs(p, "madrug") + sky(p, "madrug") + stars(p, 17, 90, 1100) + wisps(p, 8, [520, 700], "#7d93cf", .16)
    s += glowc(p, 620, 860, 700, "#ff9a3a", .55, 1, "gl")
    figs = (("a", 330, 1.45, 1), ("b", 560, 1.5, 1), ("c", 790, 1.45, -1))
    for k, x, sc, fl in figs: s += MV(f"{p}{k}", SOLC(f"{p}{k}", p, 0, 0, 1.0, "front", "calm", "sil", fl, rifle=(k != "b"), shadow=False))
    s += antorcha(f"{p}t", p, 960, 1150, 1.15)
    r = R(17); s += '<g transform="translate(0,-120)"><path d="M-20 1250 Q120 1210 300 1246 Q520 1280 760 1240 Q940 1214 1100 1250 L1100 2060 L-20 2060Z" fill="#150f0b"/><path d="M-20 1250 Q120 1210 300 1246 Q520 1280 760 1240 Q940 1214 1100 1250" stroke="#8a6a48" stroke-width="7" fill="none" opacity=".6"/>'
    s += "".join(f'<path d="M{x} {1262 + r.randint(0, 20)} q{r.randint(-40, 40)} {r.randint(60, 120)} {r.randint(-30, 30)} {r.randint(140, 260)}" stroke="#2c1f15" stroke-width="{r.randint(6, 13)}" fill="none" stroke-linecap="round"/>' for x in range(60, 1060, 96)) + "".join(f'<ellipse cx="{r.randint(0, 1080)}" cy="{r.randint(1320, 1900)}" rx="{r.randint(14, 50)}" ry="{r.randint(9, 26)}" fill="#241a13"/>' for _ in range(34)) + '</g>'
    s += f'<g id="{p}-mn">' + mano_arriba(540, 1910, 1.3, 1, "#7a5038", "#3f2618").replace("#cfc8b8", "#a89c80") + '</g>'
    html, css, jn = ETI(p, "NADIE BAJÓ", 292, 156, "#cfd8ea", .15, d - .5)
    js = CAM(p, 1.0, 1.05, 0, 0, 0, 20) + FT(f".{p}-wisp", {"x": -40}, {"x": 40, "duration": d, "ease": "none"}, 0) + jn + FLAMES(f"{p}t", d) + FLK(f".{p}-gl", d, .25, .45, .14, 4) + FGLOW(p, d)
    for q, (k, x, sc, fl) in enumerate(figs): js += MOVE(f"{p}{k}", x, x + (-50, 10, 70)[q], .5 + q * .1, 1.9, 1142, 1142, sc, sc * .8, "power1.in") + TO(f"#{p}{k}-mv", {"opacity": 0, "duration": .5, "ease": "power1.in"}, 1.15 + q * .1)
    js += FT(f"#{p}-mn", {"y": 260}, {"y": 0, "duration": .7, "ease": "power2.out"}, 0) + TO(f"#{p}-mn", {"y": 320, "duration": .6, "ease": "power2.in"}, 1.15)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · quemaron la fosa
def s18():
    p = "s18"; d = DUR[p]
    FL = ((210, 1715, 2.2), (400, 1735, 2.9), (610, 1745, 3.4), (800, 1735, 2.7), (940, 1715, 2.0))
    IN = MV(f"{p}a", SOLC(f"{p}a", p, 0, 0, 1.0, "side", "calm", "sil", 1, rifle=False)) + MV(f"{p}b", SOLC(f"{p}b", p, 0, 0, 1.0, "side", "calm", "sil", -1, rifle=False)) + antorcha(f"{p}t", p, 190, 1420, .95) + antorcha(f"{p}u", p, 890, 1420, .95) + glowc(p, 540, 1500, 700, "#ff7a2a", .7, 2, "gf") + "".join(llamas_svg(f"{p}l{k}", x, y, sc) for k, (x, y, sc) in enumerate(FL))
    s = FOSA(p, 1160, 18, glow=IN) + brasas(p, 22, 18, 120, 960, 900, 1560) + LIGHT(p, 540, 1500, 900, "fl", .3)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + CAMPOJS(p, d) + PLACE(f"{p}a", 100, 1420, 1.15) + PLACE(f"{p}b", 980, 1420, 1.15) + FLAMES(f"{p}t", d) + FLAMES(f"{p}u", d, .22) + FLK(f".{p}-gf", d, .45, .8, .12, 3) + FLK(f".{p}-fl", d, .2, .4, .13, 5) + FGLOW(p, d) + EMBERS(p, d, rise=360, per=1.2)
    for k, (x, y, sc) in enumerate(FL): js += FLAMES(f"{p}l{k}", d, .18 + .02 * k, .03 * k)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · y quemaron la carreta
def s19():
    p = "s19"; d = DUR[p]
    FL = ((300, 1490, 2.6), (470, 1490, 3.7), (660, 1490, 3.0), (380, 1706, 1.5), (700, 1706, 1.7))
    s = CAMPO_N(p, 1150, 19) + glowc(p, 540, 1400, 760, "#ff7a2a", .62, 2, "gf") + "".join(llamas_svg(f"{p}l{k}", x, y, sc) for k, (x, y, sc) in enumerate(FL)) + f'<g id="{p}-ct"><g transform="translate(520,1700) scale(1.12)">{carreton(f"{p}c", p, load=False, lamp=False, glow=False, straps=False, burnt=True)}</g></g>'
    s += MV(f"{p}h", sombrero_paja(0, 0, 1.5)) + brasas(p, 24, 19, 160, 940, 760, 1560) + LIGHT(p, 540, 1450, 900, "fl", .3)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + CAMPOJS(p, d) + FLK(f".{p}-gf", d, .42, .74, .12, 3) + FLK(f".{p}-fl", d, .2, .4, .13, 5) + EMBERS(p, d, rise=420, per=1.3) + FT(f"#{p}-ct", {"rotation": 0, "svgOrigin": "520 1700"}, {"rotation": -3.5, "duration": .5, "ease": "power3.in"}, .85)
    js += MOVE(f"{p}h", 600, 760, .1, d, 1240, 700, .9, .62, "sine.inOut") + FT(f"#{p}h-sc", {"rotation": -14, "svgOrigin": "0 0"}, {"rotation": 22, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    for k, (x, y, sc) in enumerate(FL): js += FLAMES(f"{p}l{k}", d, .17 + .02 * k, .03 * k)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 20 · pero dicen que las ruedas… (la ceniza y la rueda quemada)
def _CENIZA(x=540, y=1690, s=1.0):
    r = R(20); g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="20" rx="440" ry="66" fill="#0a0a0c"/><path d="M-400 20 Q-300 -50 -150 -46 Q-30 -92 110 -60 Q280 -66 410 20 Q200 60 0 58 Q-220 60 -400 20Z" fill="#3a3a40"/><path d="M-300 -4 Q-160 -40 -40 -40 Q90 -64 220 -28" stroke="#6a6a74" stroke-width="9" fill="none" opacity=".6" stroke-linecap="round"/>'
    for q in range(9): g += f'<rect x="{r.randint(-300, 200)}" y="{r.randint(-60, 10)}" width="{r.randint(90, 200)}" height="{r.randint(16, 26)}" rx="5" fill="{r.choice(("#17120f", "#221a15", "#0d0a09"))}" transform="rotate({r.randint(-28, 28)})"/>'
    return g + '</g>'
def s20():
    p = "s20"; d = DUR[p]
    s = CAMPO_N(p, 1150, 20, moon_xy=(850, 580, 66)) + _CENIZA(540, 1700, 1.05) + f'<g transform="translate(560,1560) scale(1,.96) rotate(-12)">{rueda(f"{p}w", 0, 0, 230, True, broken=True)}</g>' + _CENIZA(560, 1790, .8)
    s += "".join(f'<circle class="{p}-bz{k % 3}" cx="{x}" cy="{y}" r="{r}" fill="#ff8a3a"/>' for k, (x, y, r) in enumerate(((360, 1700, 8), (450, 1740, 6), (610, 1760, 9), (720, 1710, 7), (820, 1742, 6), (270, 1752, 6), (540, 1700, 5)))) + NIEBLAS(p, 4, 20, 1380, 1640, .3, "#8a90a0", (160, 280))
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + CAMPOJS(p, d) + NIEBLASJS(p, d, amp=70) + "".join(FLK(f".{p}-bz{k}", d, .2, .9, .16, 3 + k) for k in range(3)) + FT(f"#{p}w", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 5, "duration": .3, "ease": "back.out(3)"}, T(p, 7, 4, .15)) + TO(f"#{p}w", {"rotation": 2, "duration": .4, "ease": "sine.inOut"}, T(p, 7, 4, .5))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · volvieron a sonar (la rueda se levanta entera, sola, con luz enferma)
def s21():
    p = "s21"; d = DUR[p]
    s = CAMPO_N(p, 1150, 20) + glowc(p, 540, 1420, 760, ENF, .5, 2, "gf") + _CENIZA(540, 1750, 1.1)
    ws, wj = ONDAS(p, 540, 1430, .1, 4, None, 7, .3, 1.3, 7, .8, 60, 70)
    s += ws + f'<g id="{p}-up">{rueda(f"{p}w", 540, 1430, 300)}</g>' + _CENIZA(560, 1840, .8) + brasas(p, 16, 21, 200, 900, 1300, 1700, "emb", ENF)
    html, css, jn = ETI(p, "VOLVIERON", 292, 168, ENF, .28, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + CAMPOJS(p, d) + jn + wj + FLK(f".{p}-gf", d, .35, .6, .13, 4) + FT(f"#{p}w", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 230, "duration": d, "ease": "power2.in"}, 0) + FT(f"#{p}-up", {"y": 130}, {"y": 0, "duration": .7, "ease": "power2.out"}, 0) + EMBERS(p, d, rise=420, per=1.3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 22 · desde entonces, pasa de madrugada (las ventanas se apagan a su paso)
def s22():
    p = "s22"; d = DUR[p]
    s = CALLE_F(p, "noche", 22, 1460, [dict(x=-60, w=600, v=1, plan="VV", lit=(0, 1)), dict(x=540, w=640, v=2, plan="VV", lit=(0, 1))])
    s += MV(f"{p}c", carreton(f"{p}c", p)) + NIEBLAS(p, 4, 22, 1640, 1860, .3, "#b8c890", (240, 400))
    html, css, jn = ETI(p, "DE MADRUGADA", 292, 136, "#f6f1de", .35, d - .5)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + CALLEJS(p, d) + NIEBLASJS(p, d, amp=90) + jn + ROLL(f"{p}c", -560, 620, 0, d, 1770, 1.0) + BUMP(f"{p}c", d, 6, .32) + STRAPS(f"{p}c", d, 12, .55) + GWFLK(p, d)
    for q, i in enumerate((f"{p}av0", f"{p}av1", f"{p}bv0", f"{p}bv1")): js += TO(f"#{i}-in", {"opacity": 0, "duration": .22, "ease": "power2.in"}, .35 + q * .42) + POSTIGOS(i, .25 + q * .42, .3, .3, 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 23 · madera que cruje (el eje, muy cerca)
def s23():
    p = "s23"; d = DUR[p]
    s = CALLE_F(p, "noche", 23, 1700, [dict(x=-300, w=860, v=2, plan="V", h=1100), dict(x=560, w=860, v=1, plan="V", h=1100)], None, hills_=False) + DARK(.42, "#04070f") + MV(f"{p}c", carreton(f"{p}c", p, lamp=False, shafts=False)) + scrim(p, 740, 1130, .34, "#120b06")
    ws, wj = ONDAS(p, 540, 1330, .05, 4, None, 8, .26, 1.1, 7, .85, 60, 80)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + CALLEJS(p, d, far=False) + wj + ROLL(f"{p}c", 480, 600, 0, d, 1930, 4.0) + BUMP(f"{p}c", d, 3, .22, lamp=0) + GWFLK(p, d, .2, .4, 7) + SHAKE(p, .5, 5, 6, .06)
    return wrap(p, s + ws, js)

# ---------------------------------------------------------------- 24 · quejidos (la carga respira)
def s24():
    p = "s24"; d = DUR[p]
    s = defs(p, "madrug") + sky(p, "madrug") + stars(p, 24, 60, 700) + glowc(p, 540, 1250, 860, ENF, .5, 2, "gf")
    B = ((230, 1660, 2.3, 2, 3), (890, 1665, 2.3, -3, 5), (560, 1500, 2.4, 3, 1), (60, 1440, 2.2, -5, 4), (1040, 1430, 2.2, 5, 0), (300, 1270, 2.3, 4, 2), (850, 1250, 2.3, -6, 3), (560, 1100, 2.2, 3, 4))
    s += "".join(bulto(x, y, sc, ro, c, None, f"{p}b{k}") for k, (x, y, sc, ro, c) in enumerate(B)) + f'<rect x="-20" y="1690" width="1120" height="250" fill="#0c0805"/><rect x="-20" y="1700" width="1120" height="90" fill="{WOOD2}"/><rect x="-20" y="1810" width="1120" height="120" fill="{WOOD}"/><rect x="-20" y="1770" width="1120" height="20" fill="#000" opacity=".3"/><rect x="70" y="1560" width="70" height="380" fill="{WOOD}"/><rect x="930" y="1560" width="70" height="380" fill="{WOOD}"/>'
    s += scrim(p, 740, 1110, .5, "#0c0a06") + POLVO(p, 520, 900, 4, "#d8e0a8", "va", 60, 9, .3)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + FLK(f".{p}-gf", d, .34, .6, .14, 5) + FT(f".{p}-va", {"opacity": 0, "y": 40}, {"opacity": .45, "y": -90, "duration": 1.2, "stagger": .1, "ease": "sine.out"}, .1)
    for k in range(len(B)): js += FT(f"#{p}b{k}", {"scaleY": 1, "y": 0, "transformOrigin": "50% 100%"}, {"scaleY": 1.09, "y": -5, "duration": .42, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, round(k * .09, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · y un olor que nadie quiere nombrar (el vaho, las flores que se marchitan, el perro que huye)
def s25():
    p = "s25"; d = DUR[p]
    s = CALLE_F(p, "noche", 25, 1560, [dict(x=-120, w=640, v=1, plan="P"), dict(x=520, w=700, v=0, plan="V", lit=(0,), closed=.8, wh=460, ww=260)], None, h=720)
    s += maceta(p, 740, 1408, 1.0) + maceta(p, 890, 1408, .9, ("#f2c14e", "#f3ead2", "#e85a4a"), "mu") + MV(f"{p}g", dog(f"{p}g", p, 0, 0, 1.0, 1, tint="night"))
    s += glowc(p, -40, 1500, 620, ENF, .5, 2, "gf") + COLA_VAPOR(p, [(-120, 1640), (180, 1540), (430, 1640), (700, 1480), (1000, 1380), (1180, 1420)], 74, "#b9cf5a", "vp", .5) + COLA_VAPOR(p, [(-120, 1420), (160, 1330), (420, 1420), (720, 1260), (1160, 1200)], 54, "#a8bf50", "vq", .36)
    html, css, jn = ETI(p, "Y UN OLOR…", 292, 150, "#dfe88a", .28, d - .5)
    js = CAM(p, 1.0, 1.08, 0, -14, 0, 0) + CALLEJS(p, d) + jn + FLK(f".{p}-gf", d, .3, .55, .14, 5) + FT(f".{p}-vp", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": 1.5, "ease": "power1.out"}, .1) + FT(f".{p}-vq", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": 1.6, "ease": "power1.out"}, .3)
    js += PLACE(f"{p}g", 330, 1760, 1.35) + TO(f"#{p}g-mv", {"x": 1240, "duration": 1.0, "ease": "power2.in"}, 1.05) + "".join(FT(f"#{p}g-{l}", {"rotation": a, "svgOrigin": "0 0"}, {"rotation": -a, "duration": .15, "ease": "sine.inOut", "yoyo": True, "repeat": 8}, 1.05) for l, a in (("lf", -30), ("lb", 30))) + FT(f"#{p}g-head", {"rotation": -6, "svgOrigin": "0 0"}, {"rotation": 10, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    for c in ("mt", "mu"): js += "".join(FT(f".{p}-{c}{k}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": (-62, 48, 74)[k], "duration": .9, "ease": "power2.in"}, .95 + k * .1 + (.15 if c == "mu" else 0)) for k in range(3)) + FT(f".{p}-{c}g", {"opacity": 0}, {"opacity": 1, "duration": .8}, 1.0)
    return wrap(p, s, js, html, css)
