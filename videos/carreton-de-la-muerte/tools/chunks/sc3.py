# =========================================================== ESCENAS 26–37 · cómo se le teme, y la minihistoria de La Candelaria (hasta que se asoma)
# ---------------------------------------------------------------- 26 · si pasa de largo, respira (la luz enferma barre el cuarto y sigue)
def s26():
    p = "s26"; d = DUR[p]
    s = ALCOBA(p, wx=740, wy=1590, ww=380, wh=520, cross=False)
    s += "".join(f'<path class="{p}-bx{k}" d="M{x} 1744 L{x + 34} 1744 L{x + 60} 1920 L{x - 30} 1920Z" fill="{ENF2}" opacity="0" filter="url(#{p}-soft)"/>' for k, x in enumerate((620, 700, 780, 860)))
    s += MV(f"{p}e", person(f"{p}e", p, 0, 0, 1.0, "woman", "front", "scared", hat=False, skin="#b9825a", hair="#1a1410", shirt="#e8dcc6", skirt="#4a5a6a", hairstyle="braid", tint="night")) + SOPLO(p, 330, 1420, "#dfe8f4", "so", 3, 1, .6)
    ts = T(p, 9, 4, -.05)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + PLACE(f"{p}e", 290, 1800, 1.75) + FT(f".{p}-sl", {"opacity": .3}, {"opacity": .95, "duration": .55, "ease": "sine.in"}, 0) + TO(f".{p}-sl", {"opacity": .06, "duration": .8, "ease": "sine.out"}, .75) + FT(f".{p}-ry", {"opacity": .1, "x": -160}, {"opacity": .55, "x": 0, "duration": .55, "ease": "none"}, 0) + TO(f".{p}-ry", {"opacity": .02, "x": 200, "duration": .8, "ease": "none"}, .58) + FT(f".{p}-wg", {"opacity": .3}, {"opacity": .1, "duration": .9}, .7)
    for k in range(4): js += FT(f".{p}-bx{k}", {"opacity": 0, "x": -120}, {"opacity": .5, "x": 60, "duration": .5, "ease": "none", "yoyo": True, "repeat": 1}, round(.05 + k * .12, 3))
    js += FT(f"#{p}e-body", {"y": 0}, {"y": -9, "duration": .4, "ease": "sine.out"}, round(ts - .4, 3)) + TO(f"#{p}e-body", {"y": 7, "duration": .6, "ease": "sine.inOut"}, ts) + SOPLOJS(p, ts) + BLINK(f"{p}e", [.4, ts + .1])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 27 · si se detiene frente a una casa…
def s27():
    p = "s27"; d = DUR[p]; ts = 1.25
    s = CALLE_F(p, "noche", 27, 1480, [dict(x=-220, w=560, v=2, plan="VV"), dict(x=340, w=460, v=0, plan="P"), dict(x=800, w=560, v=1, plan="VV")], None)
    s += MV(f"{p}c", carreton(f"{p}c", p)) + POLVO(p, 420, 1770, 4)
    html, css, jn = ETI(p, "SI SE DETIENE…", 292, 134, ENF, T(p, 9, 5, .1), d - .5)
    js = CAM(p, 1.0, 1.12, 0, -10, 0, -10) + CALLEJS(p, d) + jn + ROLL(f"{p}c", -300, 330, 0, ts, 1780, 1.05, "power2.out") + BUMP(f"{p}c", ts, 5, .3) + STRAPS(f"{p}c", d, 14, .5) + GWFLK(p, d, .24, .46) + POLVOJS(p, ts - .2) + SHAKE(p, ts, 7, 4, .05)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · alguien ahí adentro no verá el amanecer (la vela se apaga sola)
def s28():
    p = "s28"; d = DUR[p]; to = T(p, 9, 18, .05)
    s = ALCOBA(p, wx=560, wy=1420, ww=360, wh=340, cross=False, rayop=0) + cama(f"{p}b", p, 420, 1800, 1.2, "otro", "#4a5a52", "#cfc8b4") + f'<rect x="830" y="1640" width="170" height="24" rx="5" fill="#3a2617"/><path d="M850 1660 L840 1810 M980 1660 L990 1810" stroke="#2c1c11" stroke-width="18" stroke-linecap="round"/>' + candela(f"{p}v", p, 915, 1640, 1.4)
    s += f'<rect id="{p}-dk" width="1080" height="1920" fill="#02040a" opacity="0"/>'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + ALCJS(p, d, .55, .95) + CFLICK(f"{p}v", to - .1) + FT(f"#{p}b-cov", {"scaleY": 1, "transformOrigin": "50% 100%"}, {"scaleY": 1.05, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    js += TO(f"#{p}v-fl", {"opacity": 0, "scaleY": .2, "duration": .16, "ease": "power2.in"}, to) + TO(f"#{p}v-lg", {"opacity": 0, "duration": .22}, to) + FT(f"#{p}v-sm", {"opacity": 0, "y": 0}, {"opacity": .7, "y": -26, "duration": .5, "ease": "power1.out"}, to + .08) + TO(f"#{p}-dk", {"opacity": .55, "duration": .45, "ease": "power2.out"}, to)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 29 · por eso los viejos apagaban la luz
def s29():
    p = "s29"; d = DUR[p]; to = T(p, 10, 4, .12)
    s = ALCOBA(p, wall=("#40321f", "#1e150c"), wx=820, wy=1330, ww=300, wh=300, cross=False, slits=False, lop=.12) + f'<rect x="540" y="1540" width="420" height="30" rx="6" fill="#4a321e"/><path d="M580 1566 L566 1820 M920 1566 L934 1820" stroke="#33210f" stroke-width="24" stroke-linecap="round"/>' + candela(f"{p}v", p, 640, 1540, 1.7)
    s += MV(f"{p}e", VIEJOC(f"{p}e", p, 0, 0, 1.0, "side", "calm")) + SOPLO(p, 470, 1352, "#e6ecf6", "so", 3, 1, .7) + f'<circle class="{p}-lz" cx="640" cy="1400" r="720" fill="url(#{p}-lamp)" opacity=".32"/><rect id="{p}-dk" width="1080" height="1920" fill="#02040c" opacity="0"/>'
    html, css, jn = ETI(p, "APAGABAN LA LUZ", 292, 118, "#ffe0a8", .1, d - .5)
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + jn + PLACE(f"{p}e", 340, 1820, 1.75) + CFLICK(f"{p}v", to) + FT(f"#{p}e-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 9, "duration": .3, "ease": "power2.out"}, to - .3) + SOPLOJS(p, to - .16, dur=.3, hold=.1)
    js += TO(f"#{p}v-fl", {"opacity": 0, "scaleX": 1.6, "duration": .14, "ease": "power2.in"}, to + .06) + TO(f"#{p}v-lg", {"opacity": 0, "duration": .2}, to + .06) + TO(f".{p}-lz", {"opacity": 0, "duration": .25}, to + .06) + FT(f"#{p}v-sm", {"opacity": 0, "y": 0}, {"opacity": .7, "y": -26, "duration": .5, "ease": "power1.out"}, to + .14) + TO(f"#{p}-dk", {"opacity": .6, "duration": .35, "ease": "power2.out"}, to + .06)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · se persignaban y rezaban
def s30():
    p = "s30"; d = DUR[p]
    s = ALCOBA(p, wx=540, wy=1330, ww=320, wh=300, cross=False, lop=.4, rayop=.2) + '<path d="M540 470 L540 760 M446 566 L634 566" stroke="#5a4430" stroke-width="26" stroke-linecap="round"/>'
    s += MV(f"{p}a", VIEJOC(f"{p}a", p, 0, 0, 1.0, "front", "scared", "night")) + MV(f"{p}b", VIEJA(f"{p}b", p, 0, 0, 1.0, "front", "scared", "night", bext=_ROSARIO)) + MV(f"{p}k", person(f"{p}k", p, 0, 0, 1.0, "kid", "front", "scared", hat=False, skin="#b9825a", hair="#1a1410", shirt="#d8cdb0", pants="#4a4a58", tint="night"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ALCJS(p, d, .2, .5) + PLACE(f"{p}a", 270, 1800, 1.65) + PLACE(f"{p}b", 800, 1800, 1.6) + PLACE(f"{p}k", 540, 1830, 1.35) + BLINK(f"{p}a", [.5, 1.5]) + BLINK(f"{p}b", [.9]) + BLINK(f"{p}k", [1.2])
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 158, "duration": .3, "ease": "power2.out"}, .05) + "".join(TO(f"#{p}a-aR", {"rotation": r, "duration": .24, "ease": "sine.inOut"}, round(.42 + q * .28, 3)) for q, r in enumerate((40, 96, 62, 34)))
    js += FT(f"#{p}b-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -34, "duration": .4, "ease": "power2.out"}, .1) + FT(f"#{p}b-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 34, "duration": .4, "ease": "power2.out"}, .1) + FT(f"#{p}b-head", {"rotation": 0, "y": 0, "svgOrigin": "0 40"}, {"rotation": 4, "y": 6, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .3)
    js += FT(f"#{p}k-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -30, "duration": .4, "ease": "power2.out"}, .2) + FT(f"#{p}k-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 30, "duration": .4, "ease": "power2.out"}, .2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · y nadie miraba (la calle entera se cierra)
def s31():
    p = "s31"; d = DUR[p]
    s = CALLE_F(p, "noche", 31, 1500, [dict(x=-60, w=600, v=0, plan="VV", lit=(0, 1), wh=400, ww=210), dict(x=540, w=640, v=2, plan="VV", lit=(0, 1), wh=400, ww=210)], None) + glowc(p, -60, 1700, 700, ENF, .5, 2, "gf") + NIEBLAS(p, 4, 31, 1600, 1860, .32, "#b8c890", (260, 420))
    html, css, jn = ETI(p, "NADIE MIRABA", 292, 140, "#f6f1de", .28, d - .5)
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + CALLEJS(p, d) + NIEBLASJS(p, d, amp=80) + jn + FLK(f".{p}-gf", d, .3, .55, .14, 5)
    for q, i in enumerate((f"{p}av0", f"{p}av1", f"{p}bv0", f"{p}bv1")): js += POSTIGOS(i, .05 + q * .13, .24, .16, 1.0, "power3.in") + TO(f"#{i}-in", {"opacity": 0, "duration": .1}, round(.24 + q * .13, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 32 · tarjeta MINIHISTORIA (ámbar)
def s32():
    p = "s32"; d = DUR[p]
    s = CALLE_F(p, "amber", 32, 1500, [dict(x=-60, w=600, v=0, plan="VP", lit=(0,), closed=.4), dict(x=540, w=640, v=1, plan="PV")], None) + DARK(.3, "#120a05") + glowc(p, 540, 1200, 620, "#ffb347", .34, 1, "gl")
    s += BADGE(p, 540, 560, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + CALLEJS(p, d) + FLK(f".{p}-gl", d, .24, .4, .14, 29)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .35, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .25, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · un hombre de La Candelaria, en Caracas (vuelve a su casa con un farol)
def s33():
    p = "s33"; d = DUR[p]
    s = CALLE_F(p, "amber", 33, 1500, [dict(x=-300, w=560, v=0, plan="VV", lit=(1,), closed=.5), dict(x=820, w=560, v=1, plan="VV", lit=(0,), closed=.5)], (170, 600, 56), h=560) + iglesia_cand(p, 540, 1506, .84)
    s += "".join(f'<g transform="translate({x},1512)"><path d="M0 0 L0 -250" stroke="#160d08" stroke-width="13"/><path d="M-22 -250 L22 -250 L16 -316 L-16 -316Z" fill="#ffd98a"/><path d="M-26 -316 L0 -346 L26 -316Z" fill="#160d08"/></g>' + glowc(p, x, 1230, 190, "#ffb347", .5, k, "fa") for k, x in ((3, 250), (4, 830)))
    s += MV(f"{p}e", CUR(f"{p}e", p, 0, 0, 1.0, "side", "calm", "amber", hold=f'<g transform="translate(46,-116) scale(.58)">{farolito(p, f"{p}f", 0, 0, 1.0, "#ffb347", 6, "fg", True, "#ffe0a0")}</g>'))
    html, css, jn = ETI(p, "LA CANDELARIA", 292, 136, "#ffd27a", .3, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + CALLEJS(p, d) + jn + MOVE(f"{p}e", 200, 420, 0, d, 1760, 1760, 1.45, 1.45) + LEGS(f"{p}e", d, .62, 18, 0, ("aL",)) + FLK(f".{p}-fa", d, .4, .6, .16, 5) + FLK(f".{p}-fg", d, .45, .65, .15, 7) + FT(f"#{p}f", {"rotation": -8, "svgOrigin": "0 0"}, {"rotation": 8, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 34 · sí miró (un ojo en la rendija)
def s34():
    p = "s34"; d = DUR[p]
    s = defs(p, "amber") + '<rect width="1080" height="1920" fill="#3a2616"/>' + "".join(f'<rect x="{x}" y="-20" width="186" height="1960" fill="{c}"/><path d="M{x + 40} 60 q22 {h} -6 1700 M{x + 120} 20 q-18 900 10 1840" stroke="#000" stroke-opacity=".2" stroke-width="5" fill="none"/>' for x, c, h in ((-20, "#5a3c24", 700), (172, "#4e3420", 900), (690, "#543822", 800), (882, "#5a3c24", 600)))
    s += '<rect x="360" y="-20" width="326" height="1960" fill="#120a06"/><rect x="336" y="-20" width="30" height="1960" fill="#24160c"/><rect x="684" y="-20" width="26" height="1960" fill="#24160c"/>' + f'<clipPath id="{p}-cp"><rect x="366" y="-20" width="320" height="1960"/></clipPath><g clip-path="url(#{p}-cp)"><path d="M250 900 C330 720 720 720 820 900 L820 1960 L250 1960Z" fill="#c99470"/><path d="M250 1040 C340 1000 720 1000 820 1040 L820 900 L250 900Z" fill="#000" opacity=".1"/><path d="M640 860 Q600 1400 650 1960 L820 1960 L820 860Z" fill="#000" opacity=".1"/><path d="M250 900 C330 640 720 640 820 900 C720 790 340 790 250 900Z" fill="#2a1c14"/>'
    s += f'<g id="{p}-br"><path d="M388 1180 Q520 1100 670 1170" stroke="#2a1c14" stroke-width="36" fill="none" stroke-linecap="round"/></g><ellipse cx="530" cy="1350" rx="150" ry="112" fill="#a06a4a" opacity=".6"/><g id="{p}-ey"><path d="M392 1350 Q530 1220 668 1350 Q530 1466 392 1350Z" fill="#fbf4e2"/><g id="{p}-pu"><circle cx="530" cy="1346" r="56" fill="#5a3a1c"/><circle cx="530" cy="1346" r="30" fill="#140c06"/><circle cx="512" cy="1326" r="12" fill="{ENF2}"/><circle cx="546" cy="1362" r="6" fill="{ENF2}" opacity=".8"/></g><path d="M392 1350 Q530 1220 668 1350" stroke="#2a1a10" stroke-width="15" fill="none" stroke-linecap="round"/><path d="M392 1350 Q530 1466 668 1350" stroke="#7a4a30" stroke-width="7" fill="none"/></g></g>'
    s += glowc(p, 540, 1420, 620, ENF, .45, 2, "gf") + "".join(f'<rect x="-20" y="{y}" width="{w}" height="90" fill="#33200f"/><rect x="{700}" y="{y}" width="400" height="90" fill="#33200f"/>' for y, w in ((560, 372), (1650, 372)))
    html, css, jn = ETI(p, "SÍ MIRÓ", 292, 186, ENF, T(p, 11, 9, .02), d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + jn + FLK(f".{p}-gf", d, .26, .5, .14, 5) + FT(f"#{p}-ey", {"scaleY": .12, "svgOrigin": "530 1350"}, {"scaleY": 1, "duration": .26, "ease": "back.out(1.8)"}, .12) + FT(f"#{p}-pu", {"x": -34}, {"x": 30, "duration": .3, "ease": "power2.inOut"}, .6) + FT(f"#{p}-br", {"y": 24}, {"y": -8, "duration": .3, "ease": "power2.out"}, .12)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · oyó que la carreta paraba (se despierta: la luz enferma en las rendijas)
def s35():
    p = "s35"; d = DUR[p]
    s = ALCOBA(p, wall=AMURO, wx=780, wy=1480, ww=360, wh=430, cross=False, k=70) + cama_vacia(f"{p}b", p, 300, 1840, 1.15, who="otro", cover="#7a4a3a")
    ws, wj = WAVES(p, 640, 1270, .1, 4, -1, "wv", ENF, 7, .3, 1.3, 6, .8, 60, 60)
    s += ws + MV(f"{p}e", CUR(f"{p}e", p, 0, 0, 1.0, "side", "scared", "amber"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ALCJS(p, d, .5, .95) + wj + PLACE(f"{p}e", 330, 1840, 1.8) + PBREATH(f"{p}e", d, 6, .7) + FT(f"#{p}e-head", {"rotation": 12, "y": 10, "svgOrigin": "0 40"}, {"rotation": -5, "y": 0, "duration": .3, "ease": "back.out(2)"}, .2) + BLINK(f"{p}e", [.75])
    js += FT(f"#{p}e-aR", {"rotation": -10, "svgOrigin": "0 0"}, {"rotation": -132, "duration": .4, "ease": "power2.out"}, .45)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · y se asomó (abre los postigos de par en par)
def s36():
    p = "s36"; d = DUR[p]
    s = ALCOBA(p, wall=AMURO, wx=540, wy=1600, ww=560, wh=640, cross=False, lop=.95, rayop=.6) + MV(f"{p}e", CUR(f"{p}e", p, 0, 0, 1.0, "back", "calm", "sil", shadow=False)) + f'<rect id="{p}-fl" width="1080" height="1920" fill="{ENF}" opacity="0"/>'
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + ALCJS(p, d, .75, 1.0) + PSOPEN(p, .12, .4, 1.0, .12, "power2.out") + PLACE(f"{p}e", 540, 1890, 1.85) + PBREATH(f"{p}e", d, 5, .8) + FT(f"#{p}-fl", {"opacity": 0}, {"opacity": .26, "duration": .16, "ease": "power2.out"}, .16) + TO(f"#{p}-fl", {"opacity": .07, "duration": .5}, .34)
    js += FT(f"#{p}e-aL", {"rotation": 172, "svgOrigin": "0 0"}, {"rotation": 122, "duration": .4, "ease": "power2.out"}, .12) + FT(f"#{p}e-aR", {"rotation": -172, "svgOrigin": "0 0"}, {"rotation": -122, "duration": .4, "ease": "power2.out"}, .12)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · para ver a quién le tocaba (su cara en la reja, desde la calle)
def s37():
    p = "s37"; d = DUR[p]
    s, jv = VENTANA_FUERA(p, f"{p}e", "surprised")
    s += scrim(p, 740, 1130, .4, "#1a0e06")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + jv + BLINK(f"{p}e", [.7]) + PBREATH(f"{p}e", d, 4, .8) + FT(f"#{p}e-head", {"rotation": -6, "x": -10, "svgOrigin": "0 40"}, {"rotation": 6, "x": 12, "duration": .6, "ease": "power2.inOut"}, .45)
    return wrap(p, s, js)
