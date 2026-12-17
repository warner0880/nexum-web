# =========================================================== ESCENAS 13–22 · la promesa por la lluvia, el cura sin fieles, el permiso, la iglesia, el Santísimo, los diablos se arrodillan
# ---------------------------------------------------------------- 13 · una promesa por la lluvia (tierra seca → nubes → lluvia)
def s13():
    p = "s13"; d = DUR[p]; r = R(13)
    s = defs(p, "fiesta") + sky(p, "fiesta") + f'<g class="{p}-sn">{sun(p, 880, 700, 64)}</g>' + clouds(p, 13, [330, 520], "#ffffff", .45)
    s += mountains(p, 1060, [("#9aa46a", 220, "#e8dca0"), ("#7a8a50", 150, "#c8c07a")]) + hills(p, 1090, "#8a7a48", 13, 30) + f'<rect y="1090" width="1080" height="860" fill="#b8905a"/>'
    for k in range(38):
        x, y = r.randint(-40, 1100), r.randint(1130, 1930); pts = [(x, y)]
        for _ in range(r.randint(3, 5)): x += r.randint(-70, 70); y += r.randint(15, 70); pts.append((x, y))
        s += f'<path d="M{" L".join(f"{a} {b}" for a, b in pts)}" stroke="#6a4a28" stroke-width="{r.randint(3, 7)}" fill="none" stroke-linejoin="round" opacity=".7"/>'
    s += '<path d="M180 1150 L186 1000 M186 1000 L130 930 M186 1000 L240 940 M186 1040 L120 1000 M150 960 L110 900" stroke="#4a3220" stroke-width="12" fill="none" stroke-linecap="round"/>'
    s += clouds(p, 23, [290, 420, 560], "#4a5876", 0.0, "dk") + f'<rect class="{p}-dkv" width="1080" height="1920" fill="#14223a" opacity="0"/>' + scrim(p, 740, 1130, .45, "#2a1a10")
    s += arrodillado(f"{p}a", p, 540, 1800, 1.5, 1, None, mask=None, bow=-6) + LLUVIA(p, 56, 7)
    tr = T(p, 4, 9, -.3)
    html, css, jn = NOMBRE(p, "POR LA LLUVIA", 292, 120, "#ffcf6e", T(p, 4, 6, -.1), d - .5)
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + FT(f".{p}-cl", {"x": -40}, {"x": 40, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-dk", {"opacity": 0, "x": -140}, {"opacity": .92, "x": 0, "duration": 1.2, "ease": "power1.out", "immediateRender": False}, round(max(.2, tr - .8), 3)) + FT(f".{p}-dkv", {"opacity": 0}, {"opacity": .4, "duration": 1.2, "immediateRender": False}, round(max(.2, tr - .6), 3))
    js += TO(f".{p}-sn", {"opacity": .15, "duration": 1.0}, round(max(.2, tr - .6), 3)) + LLUVIAJS(p, tr, d) + FT(f"#{p}a-head", {"rotation": -6, "svgOrigin": "0 40"}, {"rotation": -16, "duration": 1.0, "ease": "power2.inOut", "immediateRender": False}, round(max(.2, tr - .6), 3)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · otros, de un cura sin fieles (iglesia vacía)
def s14():
    p = "s14"; d = DUR[p]
    s = defs(p, "dawn") + iglesia_int(p, True, 4, "#6a5440", "#3a2412", True) + MV(f"{p}c", cura(f"{p}c", p, 0, 0, 1.0, 1, None, "front", True, "sad"))
    html, css = TITLE2(p, "UN CURA", "SIN FIELES", 292, 118, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 10) + FLK(f".{p}-cd", d, .6, 1.0, .14, 14) + MOVE(f"{p}c", 540, 540, 0, d, 1900, 1800, 1.55, 1.75, "power1.out") + IDLE(f"{p}c", d, 1.6, 3.0) + PBREATH(f"{p}c", d, 5) + TIN(f"#{p}-t", T(p, 4, 12, -.2), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 15 · «Si no hay creyentes…» (el cura habla en voz alta)
def s15():
    p = "s15"; d = DUR[p]
    s = defs(p, "dawn") + iglesia_int(p, True, 4, "#6a5440", "#3a2412", True) + MV(f"{p}c", cura(f"{p}c", p, 0, 0, 1.0, 1, None, "front", True, "calm"))
    gs, gj = GLOBOTXT(p, "gl", "SI NO HAY CREYENTES…", 540, 560, T(p, 4, 18, -.1), None, 50)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 0) + FLK(f".{p}-cd", d, .6, 1.0, .14, 15) + MOVE(f"{p}c", 540, 540, 0, d, 2010, 2010, 2.2, 2.35, "none") + TALK(f"{p}c", d, T(p, 4, 18, 0)) + PBREATH(f"{p}c", d, 6) + gj
    return wrap(p, s + gs, js)

# ---------------------------------------------------------------- 16 · «vendrán los diablos»: la puerta se abre y entran en silueta contra la luz
def s16():
    p = "s16"; d = DUR[p]
    arch = "M190 1560 L190 820 Q540 380 890 820 L890 1560Z"
    s = f'<clipPath id="{p}-arch"><path d="{arch}"/></clipPath><g clip-path="url(#{p}-arch)">' + BG_YARE(p, "fiesta", 16, 1080, (540, 900, 60), None, scr=0) + diablos_fila(p, 1520, 5, 21, .95, "dz", 200, 880, .1, False, "up", False, 8) + '</g>'
    s += f'<path d="M0 0H1080V1920H0Z {arch}" fill="#2a1a12" fill-rule="evenodd"/><path d="{arch}" fill="none" stroke="#6a4426" stroke-width="26"/><path d="M190 1560 L890 1560 L1080 1920 L0 1920Z" fill="#3a2412"/><path d="M200 1566 L880 1566 L1010 1920 L70 1920Z" fill="#ffe9b0" opacity=".26"/>'
    s += scrim(p, 740, 1130, .5, "#101830")
    js = CAMAT(p, 540, 1150, 1.0, 1.16, 540, 1150) + BGYJS(p, d, True, 4) + DZJS(p, d, "dz", 10, .3) + FT(f".{p}-cl", {"x": -40}, {"x": 40, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · antes de bailar, piden permiso al párroco
def s17():
    p = "s17"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 17, 1080, (170, 700, 56), (540, 1150, .9), scr=.5) + diablos_fila(p, 1440, 7, 17, .7, "dz", 0, 1080, .1, False, "up", False, 8)
    s += sacerdote(f"{p}s", p, 730, 1680, 1.35, "front", "calm") + arrodillado(f"{p}a", p, 320, 1760, 1.4, 1, None, mask=0, bow=6)
    html, css, jn = TITLE_ONE(p, "PIDEN PERMISO", 292, 118, "#f6f1de", T(p, 5, 3, -.2), d - .5)
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + BGYJS(p, d) + DZJS(p, d, "dz", 6, .5) + FT(f"#{p}a-head", {"rotation": 6, "svgOrigin": "0 40"}, {"rotation": 26, "duration": .8, "ease": "power2.inOut", "immediateRender": False}, T(p, 5, 4, 0))
    js += PERS(f"{p}s", d, 1.0, 3.0, (1.5,), 3) + FT(f"#{p}s-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -70, "duration": .6, "ease": "power2.out", "immediateRender": False}, T(p, 5, 5, 0)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · que los rocía con agua bendita
def s18():
    p = "s18"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 18, 1080, (900, 700, 56), (540, 1150, .9), scr=.5)
    s += arrodillado(f"{p}c", p, 250, 1650, 1.0, 1, None, mask=3, bow=16) + arrodillado(f"{p}a", p, 170, 1790, 1.2, 1, None, mask=0, bow=18) + arrodillado(f"{p}b", p, 400, 1780, 1.2, 1, None, mask=1, bow=18)
    s += sacerdote(f"{p}s", p, 760, 1700, 1.4, "front", "calm", hold=f'<g id="{p}s-hs">{hisopo(-169, -233, .9, -90)}</g>')
    s += gotas_agua(p, 520, 1360, 12, 3, "gw") + gotas_agua(p, 520, 1360, 12, 5, "gx") + glowc(p, 300, 1500, 300, "#bfe4ff", .16, 6, "gl")
    ta = T(p, 5, 9, -.1)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + BGYJS(p, d) + ARMS(f"{p}s", 100, 0) + PERS(f"{p}s", d, 1.0, 3.0, (1.5,), 3)
    js += FT(f"#{p}s-hs", {"rotation": 10, "svgOrigin": "-169 -233"}, {"rotation": -40, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": 7}, round(max(.1, ta - .1), 3))
    js += GOTASJS(p, ta, "gw", -300, 220, 1.0, .06) + GOTASJS(p, round(ta + .85, 3), "gx", -300, 260, 1.0, .06) + FLK(f".{p}-gl", d, .5, 1.0, .12, 18)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · bailan hasta la iglesia (de espaldas, camino de la fachada)
def s19():
    p = "s19"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 19, 1080, (170, 700, 56), (540, 1160, .95), scr=.5) + glowc(p, 540, 1000, 300, "#ffd27a", .4, 7, "gl")
    xs0 = (130, 330, 540, 750, 950); xs1 = (220, 380, 540, 700, 860)
    for k in range(5): s += MV(f"{p}{k}", danzante(f"{p}{k}", p, 0, 0, 1.0, "back", "calm", 1, None, k))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -20) + BGYJS(p, d)
    for k in range(5): js += MOVE(f"{p}{k}", xs0[k], xs1[k], 0, d, 1880 - (k % 2) * 40, 1600 - (k % 2) * 40, 1.55, .95, "power1.out") + LEGS(f"{p}{k}", d, .5, 14, k * .06, bob=8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 20 · allí el sacerdote muestra el Santísimo
def s20():
    p = "s20"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 20, 1080, (170, 700, 56), (540, 1250, 1.1), scr=.45)
    s += sacerdote(f"{p}s", p, 540, 1660, 1.35, "front", "calm") + glowc(p, 540, 1470, 440, "#ffd27a", .7, 8, "gl") + custodia(f"{p}c", 540, 1470, .8, True, True, p)
    s += diablos_fila(p, 2000, 2, 20, 1.3, "dz", -80, 330, .04, False, "down", True, 4) + diablos_fila(p, 2000, 2, 21, 1.3, "dz", 750, 1160, .04, False, "down", True, 4)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + BGYJS(p, d, False) + ARMS(f"{p}s", -55, 55) + PERS(f"{p}s", d, 1.0, 3.0, (1.5,), 3) + FT(f"#{p}c-rays", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 28, "duration": d, "ease": "none"}, 0) + FLK(f".{p}-gl", d, .7, 1.0, .14, 20)
    js += FT(f"#{p}c-w", {"opacity": 0, "y": 70, "scale": .85, "svgOrigin": "540 1470"}, {"opacity": 1, "y": 0, "scale": 1, "duration": .6, "ease": "back.out(1.5)", "immediateRender": False}, .15)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · y los diablos, uno a uno… (se arrodillan en cadena)
def s21():
    p = "s21"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 21, 1080, (900, 700, 56), (540, 1170, .85), scr=.5) + glowc(p, 540, 1040, 260, "#ffd27a", .5, 9, "gl")
    ks, kj = KNEELSEQ(p, 0, (130, 340, 540, 740, 950), 1650, 1.15, 5, .25, .36, 0)
    s += ks
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + BGYJS(p, d, False) + kj + FLK(f".{p}-gl", d, .6, 1.0, .14, 21)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · se arrodillan (todos, bajo la luz de la custodia)
def s22():
    p = "s22"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 22, 1080, None, None, scr=.5) + glowc(p, 540, 700, 520, "#ffd27a", .65, 10, "gl") + custodia(f"{p}c", 540, 700, .7, True, True, p)
    s += diablos_fila(p, 1330, 8, 22, .5, "kn", -10, 1090, .1, True, "up", False, 8) + diablos_fila(p, 1500, 6, 23, .75, "kn", 0, 1080, .1, True, "up", False, 10) + diablos_fila(p, 1790, 4, 24, 1.05, "kn", 30, 1050, .08, True, "up", False, 12)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + FT(f"#{p}c-rays", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 24, "duration": d, "ease": "none"}, 0) + FLK(f".{p}-gl", d, .7, 1.0, .14, 22) + FT(f".{p}-cl", {"x": -40}, {"x": 40, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-kn", {"y": -30, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .3, "ease": "bounce.out", "stagger": .05, "immediateRender": False}, .05)
    return wrap(p, s, js)
