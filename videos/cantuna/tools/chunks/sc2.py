# =========================================================== ESCENAS 17–33 · la condición, la firma, los diablillos, la piedra escondida y el amanecer
# ---------------------------------------------------------------- 17 · Cantuña puso una condición (cara a cara; él levanta la mano)
def s17():
    p = "s17"; d = DUR[p]
    s = _OBRA(p, "q_noche", 1260, 2, 17, .8, moon_xy=(200, 560, 66)) + glowc(p, 800, 760, 560, "#c8301a", .3, 5, "rj") + MV(f"{p}d", DIAB(f"{p}d", p)) + CANT(f"{p}c", p, 290, 1830, 1.95) + farol(p, 90, 1640, 1.3, 6) + scrim(p, 750, 1090, .3, "#060a22")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -14) + ATJS(p, d) + PLACE(f"{p}d", 800, 1880, 2.06) + DIAJS(f"{p}d", d) + QUIETO(f"{p}c", d, (.4, 1.7)) + FLK(f".{p}-fa", d, .7, .95, .12, 2) + FLK(f".{p}-rj", d, .2, .36, .15, 5)
    js += FT(f"#{p}c-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -156, "duration": .5, "ease": "back.out(1.6)"}, T(p, 5, 2, -.1)) + FT(f"#{p}c-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 5, "duration": .45, "ease": "power2.out"}, T(p, 5, 2, 0)) + TALK(f"{p}c", d, .7, .17)
    js += FT(f"#{p}d-head", {"rotation": 0, "svgOrigin": "0 60"}, {"rotation": -11, "duration": .6, "ease": "sine.inOut"}, T(p, 5, 3, .1)) + FT(f"#{p}d-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 28, "duration": .6, "ease": "power2.out"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · al salir el sol (la torre de la iglesia y el sol que sube detrás)
def s18():
    p = "s18"; d = DUR[p]
    s = QS(p, "q_alba") + SOLB(p, 560, 0, 150) + rays(p, 560, 700, 12, "#fff0b8", .2, 330, 1500) + PICHI(p, 1560, "q_alba", h=1.25) + SANFCO(p, 240, 2080, 2.35, "q_alba", 900, True) + birds(p, 7, 5, 420, 1.1, "#6a4a58", "fl", 60) + scrim(p, 740, 1100, .5, "#3a1a3a")
    js = CAM(p, 1.0, 1.09, 0, 0, 0, 16) + FT(f".{p}-so", {"y": 1330}, {"y": 700, "duration": d, "ease": "sine.out"}, 0) + FT(f".{p}-rays", {"opacity": 0, "rotation": -8, "svgOrigin": "560 700"}, {"opacity": 1, "rotation": 6, "duration": d, "ease": "sine.out"}, .1) + FLOCK(p, 0, d + 1.0, 7, "fl", -100, 1300, 40) + FT(f".{p}-ce", {"x": -8}, {"x": 8, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · no podía faltar ni una sola piedra (el muro se llena y cae la última)
def s19():
    p = "s19"; d = DUR[p]; tf = T(p, 5, 14, -.04)
    c = QC["q_noche"]
    s = QS(p, "q_noche") + SILLARES(p, -60, -40, 1220, 14, 146, (230, 340), 6, "q_noche", (400, 290, 4), detail=2) + HUECO(p, 400, 1274, 290, 146, op=.5) + scrim(p, 740, 1090, .4, "#060a22") + scrim(p, 180, 690, .5, "#060a22").replace(f"{p}-scr", f"{p}-scr2")
    s += f'<g class="{p}-ub">{glowc(p, 545, 1347, 330, "#ffcf7a", .5, 8, "ug")}<rect x="405" y="1279" width="280" height="136" rx="13" fill="#7f8fce"/><path d="M424 1290 L664 1290" stroke="#dfe6ff" stroke-width="7" stroke-linecap="round" opacity=".7"/><path d="M424 1404 L666 1404" stroke="#000" stroke-width="9" stroke-linecap="round" opacity=".2"/></g>' + "".join(f'<g class="{p}-pv">{bruma(p, 545 + x, 1420, 120, 44, .6, 40 + q, "pb", "#c8d4f4")}</g>' for q, x in enumerate((-170, -60, 60, 170)))
    html, css = TITLE2(p, "NI UNA", "SOLA PIEDRA", 296, 160, "#f6f1de", "#ffd77a")
    js = CAMAT(p, 545, 1347, 1.0, 1.12, 545, 1347, 540, 1330) + "".join(ALZA(p, k, .02 + k*.075, .24, "rw", -190) for k in range(14)) + TIN(f"#{p}-t", T(p, 5, 9, -.02), d - .5)
    js += FT(f".{p}-ub", {"y": -1500, "rotation": -16, "svgOrigin": "545 1347"}, {"y": 0, "rotation": 0, "duration": .42, "ease": "power3.in"}, round(tf - .36, 3)) + SHAKE(p, round(tf + .06, 3), 13, 5, .05) + FT(f".{p}-pv", {"opacity": 0, "y": 20}, {"opacity": .8, "y": -20, "duration": .12, "ease": "power2.out"}, round(tf + .06, 3)) + TO(f".{p}-pv", {"opacity": 0, "y": -70, "duration": .6, "ease": "power1.out"}, round(tf + .2, 3))
    js += FT(f".{p}-hu", {"opacity": .35}, {"opacity": .7, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · firmó (la pluma escribe su nombre)
def s20():
    p = "s20"; d = DUR[p]
    s = QS(p, "q_noche") + DARK(.45, "#04051a") + glowc(p, 540, 1300, 900, "#ffb050", .42, 4, "fg2") + CONTRATO(p, 540, 1070, 1.44, -3) + scrim(p, 740, 1090, .72, "#2a1410")
    s += f'<g class="{p}-pm"><g transform="translate(150,-66) rotate(26)">{BRAZOH(.86, 1)}</g>' + pluma(f"{p}-pl", 0, 0, 1.35, 30) + '</g>'
    xs = [(356, 1440), (430, 1412), (500, 1450), (580, 1424), (660, 1450), (760, 1420), (812, 1428)]
    js = CAMAT(p, 560, 1300, 1.0, 1.14, 590, 1330, 540, 1250) + SET(f".{p}-ln", {"strokeDashoffset": 0}, 0) + FT(f".{p}-fi", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": .66, "ease": "none"}, .06) + FLK(f".{p}-fg2", d, .32, .5, .13, 3)
    js += "".join((FT(f".{p}-pm", {"x": xs[k][0], "y": xs[k][1]}, {"x": xs[k + 1][0], "y": xs[k + 1][1], "duration": .11, "ease": "none", "immediateRender": k == 0}, round(.06 + k*.11, 3))) for k in range(6)) + TO(f".{p}-pm", {"x": 900, "y": 1500, "duration": .35, "ease": "power2.out"}, .76)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · y la plaza se llenó de diablillos
def s21():
    p = "s21"; d = DUR[p]; js = ""
    s = _OBRA(p, "q_noche", 1160, 2, 21, .84, moon_xy=(840, 480, 70))
    #        x0    x1   y     s    t0   dur  k  mood   tras Cantuña?
    A = [(-180, 160, 1540, .85, .05, .9, 0, "risa", 0), (1260, 900, 1530, .85, .2, .9, 1, "risa", 0), (-200, 370, 1580, .95, .45, 1.0, 2, "risa", 0), (1300, 730, 1590, .95, .6, 1.0, 3, "risa", 0),
         (-240, 210, 1740, 1.35, .75, 1.0, 1, "risa", 1), (1320, 880, 1760, 1.4, .9, 1.0, 0, "risa", 1), (-260, 420, 1880, 1.6, 1.15, 1.05, 3, "risa", 1), (1340, 700, 1900, 1.65, 1.3, 1.0, 2, "risa", 1)]
    for k, (x0, x1, y, sc, t0, du, c, m, fr) in enumerate(A):
        if k == 4: s += CANT(f"{p}c", p, 545, 1690, 1.36, state="surprised")
        s += MV(f"{p}q{k}", DLL(f"{p}q{k}", p, 0, 0, 1, 1, c, mood=m)); js += MOVE(f"{p}q{k}", x0, x1, t0, t0 + du, y, y, sc, sc, "power1.out") + DLRUN(f"{p}q{k}", d, .26 + .02*(k % 3), 34, 0, 10, True)
    for k, (x, y, sc, t0, c) in enumerate(((120, 1150, .62, .5, 3), (310, 1150, .62, .75, 0), (775, 1150, .62, 1.0, 1), (960, 1150, .62, 1.25, 2))):      # estos saltan desde detrás del talud
        s += f'<g class="{p}-sl{k}">{DLL(f"{p}j{k}", p, x, 1400, sc, 1, c)}</g>'; js += FT(f".{p}-sl{k}", {"y": -900, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .42, "ease": "bounce.out"}, t0) + DLRUN(f"{p}j{k}", d, .3, 26, 0, 12, True)
    s += scrim(p, 750, 1090, .3, "#060a22")
    js += CAM(p, 1.1, 1.0, 0, 0, 0, 0, "sine.out") + ATJS(p, d) + QUIETO(f"{p}c", d, (.6, 1.8)) + FT(f"#{p}c-head", {"rotation": -9, "svgOrigin": "0 40"}, {"rotation": 9, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · lo que a él le costó meses (solo, un sillar a cuestas; pasan las lunas)
def s22():
    p = "s22"; d = DUR[p]
    s = _OBRA(p, "q_tarde", 1240, 1, 22, .88) + LUNAS6(p, 520, 40, 6, 200, 880) + ANDAMIO(760, 1560, 240, 330) + scrim(p, 750, 1090, .36, "#2a1a3a") + TINTE(p, "#0a0a30", 0)
    s += f'<g id="{p}c-mv"><g id="{p}c-sc">{CANT(f"{p}c", p, 0, 0, 1.75, "side", state="sad", tint="dusk")}<g transform="translate(6,-628)">{BLQ(0, 0, 230, 128, "q_tarde", 1, 32)}</g></g></g>'
    js = CAM(p, 1.0, 1.06, 0, -8, 0, -10) + ATJS(p, d) + "".join(FT(f".{p}-lm{k}", {"opacity": 0}, {"opacity": 1, "duration": .2, "ease": "power2.out"}, round(.12 + k*.25, 3)) for k in range(6)) + FT(f".{p}-tn", {"opacity": 0}, {"opacity": .34, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += MOVE(f"{p}c", 300, 460, 0, d, 1830, 1830, 1, 1) + STEP(f"{p}c", 0, d, 1.0, 14, arms=(), bob=4) + ARMS(f"{p}c", 168, -168) + FT(f"#{p}c-body", {"rotation": 5, "svgOrigin": "0 0"}, {"rotation": 9, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 23 · ellos lo hacían en horas (la cadena de diablillos; el muro sube fila a fila)
def s23():
    p = "s23"; d = DUR[p]; js = ""
    s = ATRIO(p, "q_noche", 1130, 6, 70, 23, None, .84, moon_xy=(200, 500, 66), bank=True)
    for k, x in enumerate((90, 315, 540, 765, 990)):
        s += DLL(f"{p}q{k}", p, x, 1800 - (k % 2)*14, 1.25, 1, k % 4, pose="carga", load=False, mood="risa" if k % 2 == 0 else "esfuerzo"); js += FT(f"#{p}q{k}-body", {"rotation": -13, "svgOrigin": "0 0"}, {"rotation": 13, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": int(d/.22)}, round(.05*(k % 2), 2)) + FT(f"#{p}q{k}-tail", {"rotation": -16, "svgOrigin": "0 0"}, {"rotation": 18, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 6}, 0)
    for k in range(7):
        t0 = -.0 + k*.24; s += f'<g class="{p}-px{k}"><g class="{p}-py{k}">{BLQ(0, 0, 124, 76, "q_noche", k % 3, 20)}</g></g>'
        js += FT(f".{p}-px{k}", {"x": -140}, {"x": 1220, "duration": 1.3, "ease": "none"}, round(t0, 3)) + FT(f".{p}-py{k}", {"y": 1578}, {"y": 1536, "duration": .11, "ease": "sine.out", "yoyo": True, "repeat": 11}, round(t0, 3))
    s += scrim(p, 750, 1085, .3, "#060a22")
    js += CAM(p, 1.0, 1.05, 0, 0, 0, -8) + ATJS(p, d) + "".join(ALZA(p, k, .12 + k*.24, .2, "rw", -150) for k in range(6))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 24 · Cantuña veía crecer el muro (de espaldas, y el muro le tapa la iglesia)
def s24():
    p = "s24"; d = DUR[p]
    s = ATRIO(p, "q_noche", 1010, 7, 92, 24, None, .92, moon_xy=(850, 470, 64), bank=True, plaza=False) + '<rect x="-20" y="1650" width="1120" height="300" fill="#0e132c"/>' + glowc(p, 540, 1700, 620, "#ffb050", .3, 4, "fg2") + "".join(f'<g class="{p}-tp{k}" opacity="0">{DLL(f"{p}u{k}", p, x, 1012, .72, 1, c)}</g>' for k, (x, c) in enumerate(((80, 1), (1000, 2)))) + CANT(f"{p}c", p, 540, 1990, 2.7, "back", tint="night") + scrim(p, 750, 1085, .32, "#060a22")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + ATJS(p, d) + "".join(ALZA(p, k, .05 + k*.27, .22, "rw", -170) for k in range(7)) + PBREATH(f"{p}c", d, 4, .9) + FLK(f".{p}-fg2", d, .2, .36, .13, 3) + FT(f"#{p}c-head", {"y": 6}, {"y": -8, "duration": 1.8, "ease": "sine.inOut"}, .1)
    js += "".join(FT(f".{p}-tp{k}", {"opacity": 0, "y": -200}, {"opacity": 1, "y": 0, "duration": .34, "ease": "bounce.out"}, round(1.95 + k*.12, 2)) + DLRUN(f"{p}u{k}", d, .28, 20, 0, 14, True) for k in range(2))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · y entendió lo que había firmado (el pacto arde en su cabeza)
def s25():
    p = "s25"; d = DUR[p]; tf = T(p, 8, 10, -.1)
    s = QS(p, "q_noche") + DARK(.55, "#04051a") + glowc(p, 540, 560, 760, "#d8401c", .5, 5, "rj") + f'<g class="{p}-ct">{CONTRATO(p, 540, 470, .82, -5, signed=True)}</g>' + brasas(p, 16, 5, 160, 920, 620, 800) + scrim(p, 760, 1080, .5, "#14040a") + CANT(f"{p}c", p, 540, 2140, 3.1, state="surprised")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + SET(f".{p}-ln", {"strokeDashoffset": 0}, 0) + FLK(f".{p}-rj", d, .35, .62, .13, 5) + EMBERS(p, d, rise=420, per=1.5) + FT(f".{p}-ct", {"scale": .9, "rotation": -3, "svgOrigin": "540 470", "opacity": .55}, {"scale": 1.03, "rotation": 2, "opacity": 1, "duration": 1.3, "ease": "power2.out"}, .15)
    js += FT(f".{p}-fi", {"stroke": "#7a0f14", "strokeWidth": 8}, {"stroke": "#ff4a1c", "strokeWidth": 14, "duration": .35, "ease": "power2.out"}, tf) + PBREATH(f"{p}c", d, 5, .6) + BLINK(f"{p}c", [.25]) + FT(f"#{p}c-eyes", {"y": 0}, {"y": -8, "duration": .3, "ease": "power2.out"}, .5) + TO(f"#{p}c-eyes", {"y": 3, "duration": .3, "ease": "power2.inOut"}, round(tf + .2, 3)) + FT(f"#{p}c-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -4, "duration": .5, "ease": "sine.inOut"}, .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 26 · entonces, cuando nadie miraba (los ojos a un lado y al otro)
def s26():
    p = "s26"; d = DUR[p]
    s = QS(p, "q_madrug") + SILLARES(p, -40, -20, 1180, 13, 118, (170, 270), 26, "q_noche", detail=1) + '<rect x="-20" y="1510" width="1120" height="440" fill="#141a38"/><path d="M-20 1512 L1100 1512" stroke="#5a6aa0" stroke-width="6" opacity=".5"/>' + glowc(p, 540, 1500, 760, "#ffb050", .36, 4, "fg2")
    s += MV(f"{p}q0", DLL(f"{p}q0", p, 0, 0, 1, 1, 0, pose="carga")) + MV(f"{p}q1", DLL(f"{p}q1", p, 0, 0, 1, 1, 3, pose="carga")) + PILA_B(890, 1830, "q_noche", 2.0, (2, 1), 0) + CANT(f"{p}c", p, 500, 1950, 2.5, state="blank") + scrim(p, 760, 1080, .3, "#060a22")
    js = CAM(p, 1.0, 1.09, 0, 0, 0, -6) + FLK(f".{p}-fg2", d, .26, .42, .13, 3) + MOVE(f"{p}q0", 190, -260, 0, 1.3, 1600, 1600, 1.15, 1.15) + DLRUN(f"{p}q0", d, .28, 34) + MOVE(f"{p}q1", 820, 1330, .2, 1.6, 1590, 1590, 1.15, 1.15) + DLRUN(f"{p}q1", d, .28, 34, .05) + PBREATH(f"{p}c", d, 3, 1.0) + BLINK(f"{p}c", [2.2])
    js += FT(f"#{p}c-eyes", {"x": 0}, {"x": -9, "duration": .14, "ease": "power2.out"}, .4) + TO(f"#{p}c-eyes", {"x": 9, "duration": .16, "ease": "power2.inOut"}, 1.05) + TO(f"#{p}c-eyes", {"x": -8, "duration": .16, "ease": "power2.inOut"}, 1.55) + TO(f"#{p}c-eyes", {"x": 8, "y": 6, "duration": .16, "ease": "power2.inOut"}, 1.95)
    js += FT(f"#{p}c-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -9, "duration": .28, "ease": "power2.inOut"}, .42) + TO(f"#{p}c-head", {"rotation": 9, "duration": .32, "ease": "power2.inOut"}, 1.08) + TO(f"#{p}c-head", {"rotation": 5, "y": 6, "duration": .3, "ease": "power2.inOut"}, 1.95)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 27 · tomó una piedra (LA piedra sale del montón)
def s27():
    p = "s27"; d = DUR[p]
    s = QS(p, "q_noche") + SILLARES(p, -40, -20, 1180, 13, 118, (170, 270), 26, "q_noche", detail=1) + DARK(.45, "#04051a") + '<rect x="-20" y="1510" width="1120" height="440" fill="#0c102a"/>' + PILA_B(540, 1960, "q_noche", 4.0, (3, 2), 1) + f'<g class="{p}-mn">{MANOPIE(f"{p}z", p, 1.2)}</g>' + "".join(sparkle(p, x, y, q) for x, y, q in ((330, 1200, 1.0), (770, 1230, 1.2), (300, 1480, .9))) + scrim(p, 750, 1070, .24, "#04051a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + PIEJS(p, d, per=.45) + FT(f".{p}-mn", {"x": 560, "y": 1760, "rotation": 5}, {"x": 540, "y": 1330, "rotation": -3, "duration": .75, "ease": "power2.out"}, .12) + TO(f".{p}-mn", {"y": 1316, "duration": .5, "ease": "sine.inOut"}, .88) + FT(f".{p}-spk", {"opacity": 0, "scale": .3, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1.1, "duration": .3, "stagger": .16, "yoyo": True, "repeat": 1, "ease": "sine.inOut"}, .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 28 · y la escondió (a la espalda, justo cuando pasa un diablillo)
def s28():
    p = "s28"; d = DUR[p]
    s = QS(p, "q_madrug") + SILLARES(p, -40, -20, 1180, 13, 118, (170, 270), 26, "q_noche", detail=1) + '<rect x="-20" y="1510" width="1120" height="440" fill="#141a38"/><path d="M-20 1512 L1100 1512" stroke="#5a6aa0" stroke-width="6" opacity=".5"/>' + glowc(p, 540, 1500, 760, "#ffb050", .36, 4, "fg2")
    s += f'<g class="{p}-pz">{PIEDRA(f"{p}z", p, 0, 0, .66, glow=.8)}</g>' + CANT(f"{p}c", p, 520, 1860, 2.15) + MV(f"{p}q", DLL(f"{p}q", p, 0, 0, 1, 1, 2, pose="carga")) + scrim(p, 760, 1080, .28, "#060a22") + scrim(p, 180, 520, .4, "#060a22").replace(f"{p}-scr", f"{p}-scr2")
    html, css, jn = TITLE_ONE(p, "LA ESCONDIÓ", 300, 154, "#ffd77a", .16, d - .47)
    js = CAM(p, 1.0, 1.07, 0, 0, 0, -8) + jn + PIEJS(p, d, per=.4) + FLK(f".{p}-fg2", d, .26, .42, .13, 3) + FT(f".{p}-pz", {"x": 800, "y": 1440, "rotation": 12}, {"x": 530, "y": 1530, "rotation": 0, "duration": .42, "ease": "power2.in"}, .06) + FT(f"#{p}c-aR", {"rotation": -78, "svgOrigin": "0 0"}, {"rotation": 14, "duration": .42, "ease": "power2.in"}, .06) + SET(f"#{p}c-aL", {"rotation": -14, "svgOrigin": "0 0"}, 0)
    js += MOVE(f"{p}q", 1250, 700, .3, d, 1880, 1880, 1.35, 1.35) + DLRUN(f"{p}q", d, .28, 34) + PBREATH(f"{p}c", d, 3, .8) + FT(f"#{p}c-eyes", {"x": -7}, {"x": 8, "duration": .16, "ease": "power2.out"}, .52) + FT(f"#{p}c-head", {"rotation": -7, "svgOrigin": "0 40"}, {"rotation": 6, "duration": .3, "ease": "power2.inOut"}, .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · casi al amanecer, el diablo vino a cobrar
def s29():
    p = "s29"; d = DUR[p]
    s = ATRIO(p, "q_madrug", 1200, 5, 62, 29, (330, 124, 2), .88, stars_n=60) + HUECO(p, 330, 1324, 124, 62, op=0) + glowc(p, 540, 1180, 900, "#ffb890", .4, 7, "al") + CANT(f"{p}c", p, 215, 1840, 1.6, tint="dawn")
    s += MV(f"{p}d", f'<g id="{p}dd">' + DIAB(f"{p}d", p, up=(True, False)) + f'<g class="{p}-pp">{CONTRATO(p, 116, -178, .17, 5, signed=True)}</g></g>') + scrim(p, 750, 1090, .4, "#1a0c30")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -14) + ATJS(p, d) + SET(f".{p}-ln", {"strokeDashoffset": 0}, 0) + MOVE(f"{p}d", 1330, 760, .1, 1.75, 1850, 1850, 1.9, 1.9, "power1.out") + FT(f"#{p}dd", {"y": 0}, {"y": -9, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": 7}, .1) + DIAJS(f"{p}d", d, 2.2, .5) + SET(f"#{p}d-aR", {"rotation": -15, "svgOrigin": "0 0"}, 0)
    js += FT(f"#{p}d-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 62, "duration": .5, "ease": "back.out(1.3)"}, T(p, 10, 6, -.15)) + FT(f"#{p}d-head", {"rotation": 0, "svgOrigin": "0 60"}, {"rotation": -8, "duration": .5, "ease": "sine.inOut"}, 1.5) + FT(f".{p}-al", {"opacity": .1}, {"opacity": .6, "duration": d, "ease": "none"}, 0) + QUIETO(f"{p}c", d, (.8, 2.3)) + FT(f"#{p}c-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 6, "duration": .5, "ease": "sine.inOut"}, .8) + ARMS(f"{p}c", -12, 12)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 30 · Cantuña metió la mano en un hueco
def s30():
    p = "s30"; d = DUR[p]; tm = T(p, 10, 9, -.1)
    s = QS(p, "q_madrug") + SILLARES(p, -60, -40, 1220, 14, 146, (230, 340), 6, "q_madrug", (400, 290, 4), detail=2) + HUECO(p, 400, 1274, 290, 146, op=.3) + f'<clipPath id="{p}-cph"><path d="M412 -60 L1300 -60 L1300 2000 L412 2000Z"/></clipPath><g clip-path="url(#{p}-cph)"><g class="{p}-br"><g transform="translate(560,1352) rotate(3)">{BRAZOH(1.0, 1)}</g></g></g>'
    s += f'<linearGradient id="{p}-lgh"><stop offset="0" stop-color="#0a0a14" stop-opacity=".95"/><stop offset=".75" stop-color="#0a0a14" stop-opacity=".25"/><stop offset="1" stop-color="#0a0a14" stop-opacity="0"/></linearGradient><rect x="404" y="1278" width="282" height="138" rx="8" fill="url(#{p}-lgh)"/>' + scrim(p, 740, 1090, .42, "#1a0c30") + scrim(p, 100, 700, .4, "#1a0c30").replace(f"{p}-scr", f"{p}-scr2")
    s += "".join(f'<circle class="{p}-ar" cx="{x}" cy="{y}" r="{q}" fill="#cbb8e8"/>' for x, y, q in ((430, 1416, 5), (470, 1418, 7), (520, 1416, 4), (580, 1418, 6), (640, 1416, 5), (668, 1418, 4)))
    js = CAMAT(p, 545, 1347, 1.0, 1.2, 545, 1347, 540, 1310) + FT(f".{p}-br", {"x": 780, "y": 120}, {"x": 250, "y": 20, "duration": max(.3, tm - .1), "ease": "power2.out"}, .05) + TO(f".{p}-br", {"x": 0, "y": 0, "duration": .5, "ease": "power2.inOut"}, tm) + TO(f".{p}-br", {"x": 22, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, round(tm + .56, 3))
    js += FT(f".{p}-ar", {"y": 0, "opacity": 0}, {"y": 190, "opacity": .9, "duration": .6, "stagger": .09, "ease": "power2.in"}, round(tm + .3, 3)) + FT(f".{p}-ar", {"r": 5}, {"r": 0, "duration": .22, "stagger": .09, "ease": "power1.in", "immediateRender": False}, round(tm + .68, 3)).replace('"r"', '"attr"').replace('"attr": 5', '"attr": {"r": 5}').replace('"attr": 0', '"attr": {"r": 0}') + FT(f".{p}-hu", {"opacity": .15}, {"opacity": .6, "duration": 1.6, "ease": "sine.inOut"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · «Falta una» (la sonrisa)
def s31():
    p = "s31"; d = DUR[p]
    s = QS(p, "q_madrug") + SILLARES(p, -40, -20, 1180, 17, 122, (190, 290), 31, "q_madrug", (720, 240, 7), detail=2) + HUECO(p, 720, 1078, 240, 122, op=.6) + glowc(p, 840, 1140, 620, "#ffcf8a", .4, 7, "al") + CANT(f"{p}c", p, 360, 1990, 2.6) + scrim(p, 760, 1070, .34, "#1a0c30") + scrim(p, 180, 520, .45, "#1a0c30").replace(f"{p}-scr", f"{p}-scr2")
    html, css, jn = TITLE_ONE(p, "FALTA UNA", 296, 196, "#ffd77a", T(p, 10, 15, -.1), d - .47)
    js = CAMAT(p, 420, 1300, 1.0, 1.12, 400, 1300, 540, 1280) + jn + QUIETO(f"{p}c", d, (.12,)) + FT(f"#{p}c-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -128, "duration": .4, "ease": "back.out(1.5)"}, .1) + FT(f"#{p}c-head", {"rotation": -5, "svgOrigin": "0 40"}, {"rotation": 7, "duration": .4, "ease": "power2.out"}, .2) + TALK(f"{p}c", 1.0, .3, .16) + FT(f".{p}-hu", {"opacity": .7}, {"opacity": 1, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, .1) + FT(f".{p}-al", {"opacity": .2}, {"opacity": .55, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 32 · salió el sol (la luz pasa por el hueco y le da al diablo)
def s32():
    p = "s32"; d = DUR[p]
    s = ATRIO(p, "q_alba", 1200, 5, 62, 29, (330, 124, 2), .88, sun_xy=(420, 560, 92)) + rays(p, 420, 560, 13, "#fff0b8", .2, 335, 1700) + HUECO(p, 330, 1324, 124, 62, "#fff0b8", op=1) + f'<g class="{p}-so">{glowc(p, 392, 1355, 420, "#ffe9a8", .95, 44, "sog")}</g>' + RAYOL(p, 392, 1355, 90, 1010, 1850, 620, "#ffe9a8", .7)
    s += DIAB(f"{p}d", p, 770, 1850, 1.9, smile=False) + CANT(f"{p}c", p, 200, 1840, 1.6, state="laugh") + scrim(p, 750, 1090, .46, "#3a1a3a")
    js = CAMAT(p, 420, 1355, 1.12, 1.0, 540, 1200, 540, 1290, 0, d, "power2.out") + ATJS(p, d) + FT(f".{p}-rays", {"opacity": 0, "rotation": -10, "svgOrigin": "420 560"}, {"opacity": 1, "rotation": 8, "duration": .9, "ease": "power2.out"}, .05) + FT(f".{p}-so", {"scale": .2, "svgOrigin": "392 1355"}, {"scale": 1.25, "duration": .8, "ease": "power2.out"}, .05) + RAYJS(p, d, lo=.5, hi=.75)
    js += FT(f"#{p}d-aR", {"rotation": -20, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .35, "ease": "power2.out"}, .15) + FT(f"#{p}d-aL", {"rotation": 20, "svgOrigin": "0 0"}, {"rotation": 146, "duration": .35, "ease": "power2.out"}, .12) + FT(f"#{p}d-head", {"rotation": 0, "svgOrigin": "0 60"}, {"rotation": 16, "duration": .35, "ease": "power2.out"}, .15) + FT(f"#{p}d-cape", {"scaleX": 1, "svgOrigin": "0 -470"}, {"scaleX": 1.28, "duration": .4, "ease": "power2.out"}, .15) + QUIETO(f"{p}c", d, ()) + ARMS(f"{p}c", 150, -150)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 33 · y el diablo se fue con las manos vacías (el pacto se hace ceniza)
def s33():
    p = "s33"; d = DUR[p]; tw = T(p, 11, 6, -.1)
    s = ATRIO(p, "q_alba", 1200, 5, 62, 29, (330, 124, 2), .88, sun_xy=(420, 500, 92)) + HUECO(p, 330, 1324, 124, 62, "#fff0b8", op=.9) + MV(f"{p}d", f'<g id="{p}dd">' + DIAB(f"{p}d", p, up=(True, True), smile=False) + '</g>') + f'<g class="{p}-ct">{CONTRATO(p, 190, 1500, .4, -8, signed=True)}</g>' + brasas(p, 22, 5, 90, 300, 1330, 1640, col="#5a4a44") + scrim(p, 750, 1090, .46, "#3a1a3a")
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + ATJS(p, d) + SET(f".{p}-ln", {"strokeDashoffset": 0}, 0) + MOVE(f"{p}d", 560, 1420, tw, d, 1850, 1800, 1.9, 1.7, "sine.in") + DIAJS(f"{p}d", d, 2.0, .7) + FT(f"#{p}d-aL", {"rotation": 40, "svgOrigin": "0 0"}, {"rotation": 58, "duration": .4, "ease": "power2.out"}, .1) + FT(f"#{p}d-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -58, "duration": .4, "ease": "power2.out"}, .3) + FT(f"#{p}d-head", {"rotation": -10, "svgOrigin": "0 60"}, {"rotation": 12, "y": 10, "duration": .5, "ease": "sine.inOut"}, .5) + FT(f"#{p}dd", {"y": 0}, {"y": -9, "duration": .24, "ease": "sine.inOut", "yoyo": True, "repeat": 7}, tw)
    js += FT(f".{p}-ct", {"opacity": 1, "scale": 1, "y": 0, "svgOrigin": "190 1500"}, {"opacity": 0, "scale": .7, "y": 60, "duration": .8, "ease": "power1.in"}, .3) + EMBERS(p, d, rise=340, per=1.4, dx=160)
    for k, (x0, x1, y, sc, t0, c) in enumerate(((330, 1330, 1640, .9, .25, 0), (150, 1360, 1880, 1.4, .5, 3), (-160, 1300, 1700, 1.05, .8, 2))):
        s += MV(f"{p}q{k}", DLL(f"{p}q{k}", p, 0, 0, 1, 1, c, mood="susto")); js += MOVE(f"{p}q{k}", x0, x1, t0, t0 + 1.6, y, y, sc, sc, "power1.in") + DLRUN(f"{p}q{k}", d, .22, 40, 0, 12, True)
    s += CANT(f"{p}c", p, 175, 1960, 1.9, "back", tint="dawn"); js += PBREATH(f"{p}c", d, 3, 1.1)
    return wrap(p, s, js)
