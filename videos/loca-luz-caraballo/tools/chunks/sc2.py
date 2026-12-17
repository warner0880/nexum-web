# =========================================================== ESCENAS 12–22 · el brazo, el camino equivocado, la espera, la loca, el páramo, «si te acercas»
# ---------------------------------------------------------------- 12 · Luz levantó el brazo… (ella y el oficial)
def s12():
    p = "s12"; d = DUR[p]
    s = BGP(p, "night", 12, 1180, (860, 700, 66), fogs=(1170, 1290), fog_op=.3)
    s += SOLD(f"{p}b", p, 900, 1780, 1.7, "back", "calm", "night") + LUZ(f"{p}a", p, 380, 1800, 1.55, "front", "sad", "night") + HAZE(p, 1300, 1940, .22)
    ta = T(p, 4, 1, -.1)
    js = CAMAT(p, 540, 1300, 1.0, 1.18, 460, 1290) + BGPJS(p, d) + PERS(f"{p}a", d, 1.0, 3.0, (1.2,), 3) + PERS(f"{p}b", d, 1.0, 3.0, (), 3)
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -112, "duration": .9, "ease": "power2.inOut", "immediateRender": False}, ta)
    js += FT(f"#{p}a-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 5, "duration": .9, "ease": "sine.inOut", "immediateRender": False}, ta)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · … y señaló el camino equivocado (bifurcación: ella señala a la derecha)
def s13():
    p = "s13"; d = DUR[p]
    s = BGP(p, "night", 13, 1180, (150, 720, 62), fogs=(1170, 1290), fog_op=.3) + FORK(p, 1190, "#1c2832", "#2a3c4a")
    s += MV(f"{p}h", caballo(f"{p}h", p, 0, 0, 1.0, -1, "sil", rider=True, hat=False))
    s += f'<g id="{p}-mch">' + marcha(p, 760, 1250, 3, .26, "#060a14", "mc", 46, False, "#2a3a5a") + '</g>'
    s += LUZ(f"{p}a", p, 380, 1860, 1.6, "back", "sad", "night") + HAZE(p, 1350, 1940, .22)
    html, css = TITLE2(p, "EL CAMINO", "EQUIVOCADO", 292, 118, "#f6f1de", "#ff9a8a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d) + PERS(f"{p}a", d, .8, 3.0, (), 3) + SET(f"#{p}a-aR", {"rotation": -112, "svgOrigin": "0 0"}, 0)
    js += GALLOP(f"{p}h", 360, 250, 0, d, .5, 28, 1240, 8, 8, "none", True, .3) + MARCHAJS(p, d, 0, 120, 0, 4, .5, "mc", False) + TIN(f"#{p}-t", T(p, 4, 7, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · Bolívar se salvó (amanecer, jinete sereno en la cresta)
def s14():
    p = "s14"; d = DUR[p]
    s = BGP(p, "dawn", 14, 1180, None, (560, 980, 100), fogs=(1170, 1290), fog_op=.2) + scrim(p, 740, 1130, .5, "#2a3a48")
    s += hills(p, 1420, "#0f1a24", 15, 40) + MV(f"{p}h", caballo(f"{p}h", p, 0, 0, 1.0, -1, "sil", rider=True, hat=False)) + f'<rect y="1420" width="1080" height="560" fill="#0f1a24"/>'
    s += "".join(frailejon(x, 1900 - k * 30, 2.4 - k * .3, "#0a121a", "#2a4a52", f"{p}-fr", 70) for k, x in enumerate((90, 960, 520)))
    html, css, jn = NOMBRE(p, "BOLÍVAR SE SALVÓ", 292, 100, "#f6f1de", .15, d - .45)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + BGPJS(p, d) + PLACE(f"{p}h", 640, 1420, .85) + FT(f"#{p}h-tail", {"rotation": -6, "svgOrigin": "0 0"}, {"rotation": 6, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .8))}, 0) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 15 · pero a ella nadie le devolvió a los suyos (los tres se pierden en el horizonte)
def s15():
    p = "s15"; d = DUR[p]
    s = BGP(p, "dusk", 15, 1180, None, (540, 1060, 90), fogs=(1170, 1290), fog_op=.2) + scrim(p, 740, 1130, .5, "#2a2440") + sendero(p, 1180, 540, 540, 20, 1200, "#3a2a34", "#4a3642", "#7a5a66")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d)
    for k, (fn, x0, hk) in enumerate((("m", 500, 0), ("a", 560, 0), ("b", 610, 1), ("c", 660, 2))):
        i = f"{p}{fn}"; rig = MARIDO(i, p, 0, 0, 1.0, "back", "calm", "dusk") if fn == "m" else HIJO(i, p, 0, 0, 1.0, hk, "back", "dusk")
        s += MV(i, rig); js += MOVE(i, x0, 540 + (k - 1.5) * 8, 0, d, 1380, 1250, .5 - .05 * (fn != "m"), .22, "power1.out") + LEGS(i, d, .8, 10, 0, bob=2) + TO(f"#{i}-mv", {"opacity": 0, "duration": d * .6}, round(d * .35, 3))
    s += LUZ(f"{p}l", p, 270, 1860, 1.45, "back", "sad", "dusk")
    html, css = TITLE2(p, "NADIE", "LOS DEVOLVIÓ", 292, 130, "#f6f1de", "#ff9a8a")
    js += PERS(f"{p}l", d, .6, 3.4, (), 3) + TIN(f"#{p}-t", T(p, 5, 6, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 16 · esperó tanto (el tiempo pasa: la luna cruza el cielo y el día parpadea)
def s16():
    p = "s16"; d = DUR[p]
    s = BGP(p, "night", 16, 1180, (150, 760, 66), fogs=(1170, 1290), fog_op=.24) + f'<rect id="{p}-day" width="1080" height="1920" fill="#f2c8a0" opacity="0"/>'
    s += LUZ(f"{p}a", p, 300, 1800, 1.5, "back", "sad", "night") + house(p, 780, 1500, .8, True, "#bdb4a2", "#6a3a32", "#4a2e1c", True, True, 4)
    html, css, jn = NOMBRE(p, "ESPERÓ", 292, 150, "#ffcf6e", .15, d - .55)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 20) + BGPJS(p, d) + FT(f"#{p}-moon", {"x": 0}, {"x": 800, "duration": d, "ease": "none"}, 0) + FT(f"#{p}-moon", {"y": 0}, {"y": -150, "duration": d / 2, "ease": "sine.out", "yoyo": True, "repeat": 1}, 0)
    js += FT(f"#{p}-day", {"opacity": 0}, {"opacity": .4, "duration": d / 6, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + PERS(f"{p}a", d, .6, 3.0, (), 3) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 17 · perdió la razón (el rostro y la espiral)
def s17():
    p = "s17"; d = DUR[p]
    s = BGP(p, "night", 17, 1180, None, stars_n=60, fogs=(1150, 1300), fog_op=.4)
    s += ESPIRAL(p, 540, 620, 190, "spi", "#cfd8f0", 3.4, 8, .8) + LOCA(f"{p}a", p, 540, 1840, 2.5, "front", "scared", "night") + HAZE(p, 1000, 1940, .45)
    html, css, jn = NOMBRE(p, "LA RAZÓN", 292, 140, "#ff9a8a", .15, d - .3)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + BGPJS(p, d) + ROTJS(f".{p}-spi", d, 220) + PERS(f"{p}a", d, 2.2, 1.0, (.5, 1.2), 4) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · la gente empezó a llamarla «la loca» (aldeanos murmurando)
def s18():
    p = "s18"; d = DUR[p]
    s = BGP(p, "dusk", 18, 1180, None, (880, 800, 70), fogs=(1170, 1290), fog_op=.2) + scrim(p, 740, 1130, .5, "#2a2440")
    s += sendero(p, 1180, 540, 540, 20, 700, "#3a2a34", "#4a3642", "#7a5a66") + LOCA(f"{p}l", p, 540, 1480, .72, "front", "sad", "dusk")
    s += PAISANO(f"{p}a", p, 170, 1760, 1.2, "front", "calm", "dusk", 1) + PAISANA(f"{p}b", p, 330, 1780, 1.2, "front", "calm", "dusk", -1) + PAISANO(f"{p}c", p, 910, 1770, 1.2, "front", "calm", "dusk", -1)
    g1, j1 = GLOBOTXT(p, "ga", "LA LOCA", 250, 1190, T(p, 6, 12, -.1), None, 54)
    g2, j2 = GLOBOTXT(p, "gb", "¡LA LOCA!", 840, 1230, T(p, 6, 13, -.05), None, 54)
    s += g1 + g2
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + BGPJS(p, d) + PERS(f"{p}l", d, 1.0, 3.2, (1.0,), 2) + TALK(f"{p}a", d, .3, .24) + TALK(f"{p}b", d, .4, .26) + TALK(f"{p}c", d, .6, .24) + j1 + j2
    for k in "abc": js += PBREATH(f"{p}{k}", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · aún camina el páramo (la anciana cruza la cresta bajo la luna)
def s19():
    p = "s19"; d = DUR[p]
    s = BGP(p, "night", 19, 1180, (700, 640, 84), fogs=(1170, 1290), fog_op=.3) + hills(p, 1440, "#05080f", 19, 36)
    s += MV(f"{p}a", LOCA(f"{p}a", p, 0, 0, 1.0, "side", "sad", "night")) + f'<rect y="1440" width="1080" height="540" fill="#05080f"/>' + glowc(p, 540, 1300, 360, "#bcd0ff", .18, 3, "hg") + HAZE(p, 1380, 1940, .28)
    s += "".join(frailejon(x, 1900 - k * 30, 2.4 - k * .3, "#03050a", "#1a2a3a", f"{p}-fr", 70) for k, x in enumerate((90, 960, 520)))
    html, css, jn = NOMBRE(p, "AÚN CAMINA", 292, 130, "#f6f1de", T(p, 7, 2, -.1), d - .4)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d) + MOVE(f"{p}a", 130, 960, 0, d, 1440, 1440, 1.0, 1.0) + LEGS(f"{p}a", d, .8, 14, 0, bob=3) + PERS(f"{p}a", d, 1.0, 3.0, (1.4,), 2) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · de Chachopo a Apartaderos (la ruta)
def s20():
    p = "s20"; d = DUR[p]
    s = BGP(p, "night", 20, 1180, (840, 560, 64), fogs=(1170, 1290), fog_op=.25)
    rs, P = RUTA(p, [(150, 1520), (540, 1180), (930, 1480)], "ru", "#ffd27a", 9, True)
    s += rs + glowc(p, 150, 1520, 120, "#ffb347", .6, 7, "pg") + glowc(p, 930, 1480, 120, "#ffb347", .6, 7, "pg")
    html = f'<div id="{p}-la">CHACHOPO</div><div id="{p}-lb">APARTADEROS</div>'
    css = (f'#{p}-la, #{p}-lb {{ position:absolute; font-family:"Oswald",sans-serif; font-weight:700; line-height:1.18; letter-spacing:.05em; color:#ffe08a; text-shadow:0 6px 30px rgba(0,0,0,.85), 0 0 26px rgba(255,207,110,.32); font-size:68px; top:1590px; text-align:center; }}'
           f' #{p}-la {{ left:0; width:420px; }} #{p}-lb {{ left:600px; width:480px; }}')
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + BGPJS(p, d) + RUTAJS(p, P, .15, d - .6) + PULSE(f".{p}-pg", d, .5, 1.0) + TIN(f"#{p}-la", T(p, 7, 7, -.1), d - .3) + TIN(f"#{p}-lb", T(p, 7, 9, -.1), d - .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · llamando a sus hijos entre la niebla
def s21():
    p = "s21"; d = DUR[p]
    s = BGP(p, "night", 21, 1180, (840, 600, 70), fogs=(1160, 1280), fog_op=.4)
    s += "".join(MV(f"{p}k{k}", HIJO(f"{p}k{k}", p, 0, 0, 1.0, k, "front", "night")) for k in range(3)) + HAZE(p, 1180, 1940, .6)
    s += LOCA(f"{p}a", p, 380, 1760, 1.4, "front", "sad", "night")
    ws, wj = WAVES(p, 470, 1395, T(p, 7, 10, 0), 4, 1, "wv", "#dfe9ff", 5, .5, 2.0, 7, .7, 70, 40)
    s += ws + NIEBLAS(p, 4, 9, 1300, 1700, .35)
    html, css, jn = TITLE_ONE(p, "¡HIJOS!", 292, 160, "#ffcf6e", T(p, 7, 13, -.15), d - .55)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + BGPJS(p, d) + PERS(f"{p}a", d, 1.0, 2.6, (1.0, 2.2), 3) + LLAMAR(f"{p}a", T(p, 7, 10, 0), d - 1.0) + wj + NIEBLASJS(p, d) + jn
    for k, (x, y) in enumerate(((720, 1330), (830, 1360), (930, 1320))):
        js += PLACE(f"{p}k{k}", x, y, .46 + .03 * k) + SET(f"#{p}k{k}-mv", {"opacity": 0}, 0) + FT(f"#{p}k{k}-mv", {"opacity": 0}, {"opacity": .5, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 2, "immediateRender": False}, round(T(p, 7, 12) + k * .35, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 22 · si te acercas (sale de la niebla hacia la cámara)
def s22():
    p = "s22"; d = DUR[p]
    s = BGP(p, "night", 22, 1180, None, stars_n=70, fogs=(1150, 1290), fog_op=.4) + sendero(p, 1180, 540, 540, 16, 900, "#16222c", "#1f2f3c", "#3a5266")
    s += MV(f"{p}a", LOCA(f"{p}a", p, 0, 0, 1.0, "front", "sad", "night")) + HAZE(p, 1050, 1940, .5)
    html, css, jn = NOMBRE(p, "SI TE ACERCAS", 292, 120, "#f6f1de", .12, d - .3)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + BGPJS(p, d) + MOVE(f"{p}a", 540, 540, 0, d, 1320, 1840, .55, 2.4, "power2.in") + LEGS(f"{p}a", d, .7, 10, 0, bob=2) + PERS(f"{p}a", d, 1.0, 3.0, (1.0,), 2) + jn
    return wrap(p, s, js, html, css)
