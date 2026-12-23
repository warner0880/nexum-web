# =========================================================== ESCENAS 1–16 · el gancho, el encargo, la última noche y el diablo
# ---------------------------------------------------------------- 1 · frente a una iglesia de Quito (la cámara baja de San Francisco al muro, donde late un hueco)
def s01():
    p = "s01"; d = DUR[p]
    s = ATRIO(p, "q_alba", 1180, 6, 62, 3, (520, 128, 3), .96, sun_xy=None) + HUECO(p, 520, 1304, 128, 62, op=.9) + scrim(p, 760, 1090, .42, "#2a1a3a") + birds(p, 7, 4, 560, 1.0, "#4a3a58", "fl", 60)
    s += GENTE(f"{p}a", p, 270, 1800, 1.0, 0) + GENTE(f"{p}b", p, 395, 1770, .95, 1) + GENTE(f"{p}c", p, 880, 1830, 1.1, 4)
    js = CAMAT(p, 540, 820, 1.0, 1.28, 584, 1240, 540, 960, 0, d, "sine.inOut") + ATJS(p, d) + FLOCK(p, 0, d + 1.4, 7, "fl", -200, 1300, 30) + FT(f".{p}-hu", {"opacity": .35}, {"opacity": 1, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .1)
    js += "".join(PBREATH(f"{p}{q}", d, 3, 1.3) for q in "abc") + FT(f"#{p}c-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -124, "duration": .5, "ease": "back.out(1.4)"}, .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 2 · falta una piedra (el hueco de cerca; una mano lo señala)
def s02():
    p = "s02"; d = DUR[p]
    s = QS(p, "q_alba") + SILLARES(p, -60, -40, 1220, 14, 146, (230, 340), 6, "q_alba", (400, 290, 4), detail=2) + HUECO(p, 400, 1274, 290, 146, op=.4) + scrim(p, 740, 1090, .45, "#2a1a3a") + scrim(p, 180, 680, .5, "#2a1a3a").replace(f"{p}-scr", f"{p}-scr2")
    s += f'<g class="{p}-br">' + f'<g transform="translate(790,1500) rotate(24)">{BRAZOH(1.0, 1, "#b9825c", ("#e8b23c", "#c8922a"), point=True)}</g></g>'
    html, css = TITLE2(p, "FALTA", "UNA PIEDRA", 296, 160, "#fff6e2", "#ffd77a")
    js = CAMAT(p, 545, 1347, 1.0, 1.14, 545, 1347, 540, 1330) + FT(f".{p}-hu", {"opacity": .3}, {"opacity": .85, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + FT(f".{p}-br", {"x": 460, "y": 160}, {"x": 0, "y": 0, "duration": .55, "ease": "power2.out"}, .15) + TO(f".{p}-br", {"x": -16, "y": -8, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .72)
    return wrap(p, s, js + TIN(f"#{p}-t", .16, d - .5), html, css)

# ---------------------------------------------------------------- 3 · y esa piedra… (sola en la oscuridad, con luz propia)
def s03():
    p = "s03"; d = DUR[p]
    s = QS(p, "q_noche") + DARK(.45, "#03051a") + stars(p, 3, 60, 1900) + rays(p, 540, 420, 7, "#ffd98a", .07, 60) + MV(f"{p}z", PIEDRA(f"{p}zz", p, glow=.85, gr=430)) + "".join(sparkle(p, x, y, q) for x, y, q in ((250, 1180, 1.1), (830, 1240, .9), (330, 1560, .8), (790, 1540, 1.2)))
    js = CAM(p, 1.0, 1.1) + MOVE(f"{p}z", 540, 540, 0, d, 1420, 1340, 1.5, 1.95, "sine.out") + FT(f"#{p}zz", {"rotation": -9, "svgOrigin": "0 0"}, {"rotation": 6, "duration": d, "ease": "sine.inOut"}, 0) + PIEJS(p, d, per=.6) + FT(f".{p}-star:nth-child(2n)", {"opacity": .2}, {"opacity": .9, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT(f".{p}-spk", {"opacity": 0, "scale": .3, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1.1, "duration": .35, "stagger": .22, "yoyo": True, "repeat": 1, "ease": "sine.inOut"}, .3) + FT(f".{p}-rays", {"rotation": -4, "svgOrigin": "540 420"}, {"rotation": 4, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 4 · vale un alma (la balanza: la piedra y una luz pesan lo mismo)
def s04():
    p = "s04"; d = DUR[p]; b = f"{p}b"
    s = QS(p, "q_madrug") + DARK(.3, "#0a0626") + stars(p, 7, 60, 900) + glowc(p, 540, 1240, 720, "#ffb070", .3, 3, "bg") + BALANZA(b, p, 540, 1790, 1.36, PIEDRA(f"{p}z", p, 0, -40, .47, glow=.6, gr=300), ALMAL(f"{p}l", p, 0, -20, .95)) + scrim(p, 740, 1090, .3, "#0a0626")
    js = CAM(p, 1.0, 1.07, 0, 0, 0, -10) + BALJS(b, [(0, -9, .01), (.12, 5, .5), (.62, 0, .45)]) + ALJS(f"{p}l", p, d) + PIEJS(p, d, per=.5) + FT(f".{p}-bg", {"opacity": .2}, {"opacity": .45, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 5 · es el atrio de San Francisco, en Ecuador (la plaza de día)
def s05():
    p = "s05"; d = DUR[p]
    s = ATRIO(p, "q_dia", 1230, 5, 58, 5, None, 1.0) + birds(p, 9, 6, 600, 1.0, "#3a4a66", "fl", 64) + scrim(p, 750, 1090, .4, "#1a2440") + scrim(p, 200, 520, .35, "#1a3a66").replace(f"{p}-scr", f"{p}-scr2")
    s += GENTE(f"{p}a", p, 170, 1700, .92, 2) + GENTE(f"{p}b", p, 760, 1690, .86, 1, "back") + GENTE(f"{p}c", p, 850, 1712, .86, 3) + f'<g id="{p}w-mv"><g id="{p}w-sc">{GENTE(f"{p}w", p, 0, 0, 1.25, 5, "side")}</g></g>' + PILA_B(-200, 0)
    html, css, jn = TITLE_ONE(p, "QUITO, ECUADOR", 300, 118, "#ffffff", .3, d - .55)
    js = CAM(p, 1.08, 1.0, -20, 0, -40, 0, "sine.out") + ATJS(p, d) + FLOCK(p, .1, d + 1.2, 9, "fl", -300, 1300, 40) + jn + MOVE(f"{p}w", 330, 560, 0, d, 1840, 1840, 1, 1) + STEP(f"{p}w", 0, d, .6, 20) + "".join(PBREATH(f"{p}{q}", d, 3, 1.2) for q in "abc")
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -138, "duration": .55, "ease": "back.out(1.3)"}, .5) + FT(f"#{p}c-body", {"rotation": -3, "svgOrigin": "0 0"}, {"rotation": 4, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": 6}, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · cuentan que Cantuña, un indígena quiteño… (el maestro de obra, entre andamios)
def _OBRA(p, pal, hz=1200, built=1, seed=8, church=.92, **k): return ATRIO(p, pal, hz, 5, 60, seed, None, church, built=built, **k)
def s06():
    p = "s06"; d = DUR[p]; tn = T(p, 1, 10, -.12)
    s = _OBRA(p, "q_tarde", 1200) + ANDAMIO(790, 1520, 250, 350) + PILA_B(150, 1640, "q_tarde", 1.5) + PILA_B(930, 1700, "q_tarde", 1.6, (2, 1), 2) + scrim(p, 750, 1090, .42, "#2a1a3a") + scrim(p, 190, 500, .4, "#1a1440").replace(f"{p}-scr", f"{p}-scr2") + CANT(f"{p}c", p, 520, 1800, 2.05, tint="dusk")
    html, css, jn = TITLE_ONE(p, "CANTUÑA", 292, 200, "#ffd77a", tn, d - .5)
    js = CAMAT(p, 530, 1330, 1.0, 1.13, 525, 1330, 540, 1330) + ATJS(p, d) + jn + QUIETO(f"{p}c", d, (.5, 2.0)) + FT(f"#{p}c-head", {"rotation": -7, "svgOrigin": "0 40"}, {"rotation": 3, "duration": .7, "ease": "power2.out"}, .2)
    js += FT(f"#{p}c-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 62, "duration": .5, "ease": "back.out(1.4)"}, .35) + FT(f"#{p}c-aR", {"rotation": -150, "svgOrigin": "0 0"}, {"rotation": -10, "duration": .6, "ease": "power2.inOut"}, .1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · prometió construirlo en seis meses (la palabra dada a los frailes; seis lunas se encienden)
def s07():
    p = "s07"; d = DUR[p]
    s = _OBRA(p, "q_madrug", 1240, 0, 9, .86, stars_n=80) + DARK(.12, "#0a0626") + LUNAS6(p, 640, 46) + scrim(p, 750, 1090, .4, "#120a30")
    s += FRAILE(f"{p}f", p, 790, 1740, 1.6, "front", "calm", "dawn", -1, 0) + FRAILE(f"{p}g", p, 960, 1700, 1.5, "front", "calm", "dawn", -1, 1) + CANT(f"{p}c", p, 320, 1780, 1.78, tint="dawn")
    html, css, jn = TITLE_ONE(p, "SEIS MESES", 296, 176, "#ffe2a0", T(p, 1, 17, -.22), d - .46)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -16) + ATJS(p, d) + jn + "".join(FT(f".{p}-lm{k}", {"opacity": 0}, {"opacity": 1, "duration": .22, "ease": "power2.out"}, round(.35 + k*.24, 3)) for k in range(6)) + QUIETO(f"{p}c", d, (1.1,)) + VIVO(f"{p}f", d, 1.5, 1.6, (.7, 2.1)) + VIVO(f"{p}g", d, 1.2, 1.9, (1.4,))
    js += FT(f"#{p}c-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -158, "duration": .55, "ease": "back.out(1.5)"}, .15) + FT(f"#{p}c-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -34, "duration": .4, "ease": "power2.out"}, .2) + FT(f"#{p}c-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 6, "duration": .5, "ease": "sine.inOut"}, .3) + FT(f"#{p}f-head", {"y": 0}, {"y": 9, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 1.3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · cargó, midió, talló (tres franjas: mañana, mediodía y tarde)
def s08():
    p = "s08"; d = DUR[p]; s = "" ; js = ""
    def franja(k, pal, sol, fig):
        x = k*360
        return (f'<clipPath id="{p}-cp{k}"><rect x="{x + 6}" y="-20" width="348" height="1960"/></clipPath><g class="{p}-fr{k}"><g clip-path="url(#{p}-cp{k})">' + QS(p + "abc"[k], pal) + f'<g class="{p}-sl{k}">{glowc(p, x + 180, sol, 230, "#ffe2a0", .8, 10 + k, "sg")}<circle cx="{x + 180}" cy="{sol}" r="52" fill="#fff4d0"/></g>'
                + f'<g transform="translate({(-330, 0, 330)[k]},0)">{PICHI(p + "abc"[k], 1260, pal, h=.9)}</g><rect x="{x}" y="1250" width="360" height="700" fill="{QC[pal]["pz"][0]}"/><rect x="{x}" y="1250" width="360" height="16" fill="#fff" opacity=".2"/><path d="M{x} 1640 L{x + 360} 1640 M{x} 1790 L{x + 360} 1790" stroke="{QC[pal]["pz"][2]}" stroke-width="5" opacity=".5"/>' + fig + '</g></g>')
    f0 = f'<g id="{p}a-mv"><g id="{p}a-sc">{CANT(f"{p}a", p, 0, 0, 1.6, "side", ext="")}<g transform="translate(8,-560)">{BLQ(0, 0, 190, 108, "q_alba", 1, 26)}</g></g></g>'
    f1 = CANT(f"{p}b", p, 480, 1800, 1.6) + f'<g transform="translate(648,1306)"><g class="{p}-cu"><path d="M0 0 L0 400" stroke="#f4e6b8" stroke-width="5"/><path d="M-20 400 L20 400 L16 432 L0 474 L-16 432Z" fill="#c9983e"/><path d="M-20 400 L0 400 L0 474 L-16 432Z" fill="#fff0b8" opacity=".5"/></g></g>'
    f2 = BLQ(960, 1830, 190, 190, "q_tarde", 2, 34) + CANT(f"{p}c", p, 820, 1800, 1.6) + f'<g class="{p}-cn" ><path d="M918 1570 L948 1634" stroke="#cfd6e2" stroke-width="16" stroke-linecap="round"/></g>' + CHISPAS(p, 950, 1638, 12, 5, "ch", "#fff0c0", 40, 130)
    s = '<rect width="1080" height="1920" fill="#140c22"/>' + franja(0, "q_alba", 700, f0) + franja(1, "q_dia", 500, f1) + franja(2, "q_tarde", 720, f2) + scrim(p, 750, 1080, .5, "#140c22")
    ts = [.02, T(p, 2, 1, -.12), T(p, 2, 2, -.12)]
    for k in range(3): js += FT(f".{p}-fr{k}", {"y": 1960 if k % 2 == 0 else -1960}, {"y": 0, "duration": .34, "ease": "power3.out"}, ts[k]) + FT(f".{p}-sl{k}", {"y": 30}, {"y": -30, "duration": d, "ease": "none"}, 0) + FT(f".{p}{'abc'[k]}-ce", {"x": -8}, {"x": 8, "duration": d, "ease": "none"}, 0)
    js += MOVE(f"{p}a", 100, 240, 0, d, 1800, 1800, 1, 1) + STEP(f"{p}a", 0, d, .62, 22, arms=()) + ARMS(f"{p}a", 168, -168) + PBREATH(f"{p}b", d, 4, .8) + FT(f"#{p}b-aR", {"rotation": -20, "svgOrigin": "0 0"}, {"rotation": -146, "duration": .3, "ease": "power2.out"}, ts[1] + .1) + FT(f"#{p}b-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 18, "duration": .3, "ease": "power2.out"}, ts[1] + .1) + FT(f".{p}-cu", {"rotation": 16, "opacity": 0, "svgOrigin": "0 0"}, {"rotation": -9, "opacity": 1, "duration": .42, "ease": "sine.inOut"}, ts[1] + .2) + TO(f".{p}-cu", {"rotation": 5, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, ts[1] + .62) + FT(f"#{p}b-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 8, "duration": .3, "ease": "power2.out"}, ts[1] + .2) + BLINK(f"{p}b", [1.4])
    hit = [ts[2] + .38, ts[2] + .92]
    js += SET(f"#{p}c-aL", {"rotation": -46, "svgOrigin": "0 0"}, 0) + FT(f"#{p}c-aR", {"rotation": -150, "svgOrigin": "0 0"}, {"rotation": -52, "duration": .14, "ease": "power3.in"}, hit[0] - .14) + TO(f"#{p}c-aR", {"rotation": -150, "duration": .28, "ease": "power2.out"}, hit[0] + .03) + TO(f"#{p}c-aR", {"rotation": -52, "duration": .14, "ease": "power3.in"}, hit[1] - .14) + CHJS(p, hit[0]) + CHJS(p, hit[1])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · pero el plazo se acababa (las lunas se apagan una a una sobre el muro a medias)
def s09():
    p = "s09"; d = DUR[p]
    s = _OBRA(p, "q_noche", 1230, 2, 10, .86) + LUNAS6(p, 640, 46) + ANDAMIO(60, 1540, 230, 320) + scrim(p, 750, 1090, .3, "#060a22") + f'<g id="{p}c-mv"><g id="{p}c-sc">{CANT(f"{p}c", p, 0, 0, 1.42, "side", tint="night")}<g transform="translate(6,-520)">{BLQ(0, 0, 170, 96, "q_noche", 2, 24)}</g></g></g>' + TINTE(p, "#02030f")
    js = CAM(p, 1.0, 1.09, 0, 0, 0, -14) + ATJS(p, d) + "".join(TO(f".{p}-lm{k}", {"opacity": .04, "duration": .16, "ease": "power2.in"}, round(.12 + k*.24, 3)) for k in range(5)) + FT(f".{p}-lm5", {"opacity": 1}, {"opacity": .45, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, .75)
    js += MOVE(f"{p}c", 330, 520, 0, d, 1790, 1790, 1, 1) + STEP(f"{p}c", 0, d, .8, 16, arms=(), bob=5) + ARMS(f"{p}c", 168, -168) + FT(f".{p}-tn", {"opacity": 0}, {"opacity": .28, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · y si no cumplía, lo esperaba la cárcel (la reja cae)
def s10():
    p = "s10"; d = DUR[p]; tb = T(p, 2, 15, -.05)
    s = QS(p, "q_noche") + SILLARES(p, -40, -20, 1180, 13, 118, (180, 270), 14, "q_noche", detail=2) + DARK(.42, "#02030f") + '<rect x="-20" y="1510" width="1120" height="440" fill="#0e132c"/><path d="M-20 1512 L1100 1512" stroke="#4a5a90" stroke-width="6" opacity=".6"/>'
    s += f'<rect x="650" y="420" width="220" height="260" rx="14" fill="#1c2c5e"/><g transform="translate(0,0)">{moon(p, 790, 520, 42)}</g>' + "".join(f'<rect x="{x}" y="414" width="18" height="272" rx="6" fill="#0a0f24"/>' for x in (694, 750, 806)) + '<rect x="640" y="410" width="240" height="280" rx="16" fill="none" stroke="#5a6aa0" stroke-width="14"/>'
    s += RAYOL(p, 760, 690, 210, 400, 1700, 520, "#a8c0ff", .4, k=0) + '<rect x="120" y="1420" width="360" height="40" rx="8" fill="#3a2a22"/><path d="M150 1460 L150 1530 M450 1460 L450 1530" stroke="#2a1c16" stroke-width="20"/>' + f'<g transform="translate(930,1130)"><g class="{p}-gri"><path d="M0 0 L0 120" stroke="#6a7cb4" stroke-width="12" stroke-dasharray="22 10" stroke-linecap="round"/><circle cx="0" cy="160" r="40" fill="none" stroke="#6a7cb4" stroke-width="14"/></g></g>' + f'<g transform="translate(0,0)">{CANT(f"{p}c", p, 466, 1740, 1.72, state="sad", tint="night")}</g>' + scrim(p, 750, 1090, .3, "#02030f")
    s += f'<g class="{p}-rj">' + "".join(f'<rect x="{x}" y="-40" width="40" height="2000" fill="#0a0d1c"/><rect x="{x + 5}" y="-40" width="8" height="2000" fill="#6a7cb4" opacity=".6"/>' for x in range(40, 1080, 172)) + '<rect x="-20" y="1060" width="1120" height="46" fill="#0a0d1c"/><rect x="-20" y="1064" width="1120" height="8" fill="#6a7cb4" opacity=".5"/><rect x="-20" y="250" width="1120" height="46" fill="#0a0d1c"/></g>'
    js = CAMAT(p, 480, 1360, 1.0, 1.14, 484, 1360, 540, 1340) + RAYJS(p, d, lo=.3, hi=.44) + QUIETO(f"{p}c", d, (.6, 1.7)) + FT(f"#{p}c-pos", {"opacity": 0}, {"opacity": 1, "duration": .7, "ease": "power1.inOut"}, .3) + FT(f".{p}-rj", {"y": -1980}, {"y": 0, "duration": .3, "ease": "power3.in"}, round(tb - .3, 3)) + FT(f"#{p}c-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -8, "duration": .5, "ease": "power2.out"}, round(tb + .05, 3)) + SHAKE(p, tb, 12, 5, .05, f".{p}-rj") + FT(f".{p}-gri", {"rotation": -7, "svgOrigin": "0 0"}, {"rotation": 7, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 11 · la última noche (solo, ante el muro sin terminar)
def s11():
    p = "s11"; d = DUR[p]
    s = _OBRA(p, "q_noche", 1240, 3, 11, .9, moon_xy=(800, 560, 74), stars_n=110) + PILA_B(170, 1690, "q_noche", 1.5) + PILA_B(920, 1660, "q_noche", 1.4, (3, 2), 1) + glowc(p, 700, 1760, 420, "#ffb347", .5, 4, "fg2") + sentado(f"{p}c", p, 520, 1790, 1.35, hat=False, hair="#15100c", shirt=PONCHO[0], pants="#4a4038", skin=CSK, face="back", tint=None) + farol(p, 720, 1700, 1.2, 6) + scrim(p, 750, 1090, .25, "#060a22")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -18) + ATJS(p, d) + FLK(f".{p}-fg2", d, .35, .6, .13, 3) + FLK(f".{p}-fa", d, .6, .95, .12, 2) + FT(f"#{p}c-head", {"rotation": 0, "svgOrigin": "0 -250"}, {"rotation": -5, "duration": .8, "ease": "sine.inOut"}, .3) + FT(f"#{p}c-body", {"scaleY": 1, "svgOrigin": "0 0"}, {"scaleY": .975, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 12 · entre las piedras (una sombra con cuernos crece en el muro, detrás de él)
def s12():
    p = "s12"; d = DUR[p]
    s = QS(p, "q_noche") + SILLARES(p, -40, -20, 1180, 14, 112, (170, 260), 12, "q_noche", detail=1) + glowc(p, 420, 1300, 820, "#ffb050", .5, 4, "fg2") + f'<g class="{p}-sh"><g opacity=".72">{DIAB(f"{p}d", p, 690, 1660, 1.72, tint="sil", shadow=False)}</g></g>' + '<rect x="-20" y="1540" width="1120" height="400" fill="#141a38"/>' + PILA_B(200, 1720, "q_noche", 1.9, (2, 1), 1) + PILA_B(900, 1760, "q_noche", 2.0, (2, 1), 0) + CANT(f"{p}c", p, 500, 1790, 1.95, state="sad", tint=None) + farol(p, 300, 1500, 1.4, 6) + scrim(p, 760, 1080, .22, "#050616")
    js = CAM(p, 1.0, 1.08, 0, -10, 0, -10) + FLK(f".{p}-fg2", d, .4, .58, .13, 3) + FLK(f".{p}-fa", d, .7, .95, .12, 2) + FT(f".{p}-sh", {"y": 760, "opacity": .2}, {"y": 0, "opacity": 1, "duration": d - .3, "ease": "power1.out"}, .1) + QUIETO(f"{p}c", d, (.5,)) + FT(f"#{p}c-head", {"rotation": -6, "svgOrigin": "0 40"}, {"rotation": 4, "duration": .8, "ease": "sine.inOut"}, .4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · oyó una voz a su espalda (dos brasas se abren en lo oscuro)
def _OJOSD(p, x, y, s=1.0, cls="od"):
    """las dos brasas del diablo en la oscuridad (se abren con scaleY)"""
    return f'<g class="{p}-{cls}" opacity="0">{glowc(p, x - 62*s, y, 120*s, "#ff5a1e", .8, 70, "odg")}{glowc(p, x + 62*s, y, 120*s, "#ff5a1e", .8, 71, "odg")}<g class="{p}-{cls}e"><path d="M{x - 104*s} {y - 16*s} Q{x - 62*s} {y - 20*s} {x - 24*s} {y + 16*s} Q{x - 70*s} {y + 26*s} {x - 104*s} {y - 16*s}Z M{x + 104*s} {y - 16*s} Q{x + 62*s} {y - 20*s} {x + 24*s} {y + 16*s} Q{x + 70*s} {y + 26*s} {x + 104*s} {y - 16*s}Z" fill="#ffd27a"/><circle cx="{x - 60*s}" cy="{y + 3*s}" r="{9*s}" fill="#8a1a10"/><circle cx="{x + 60*s}" cy="{y + 3*s}" r="{9*s}" fill="#8a1a10"/></g></g>'
def _OJJS(p, x, y, t, d, cls="od"): return FT(f".{p}-{cls}", {"opacity": 0}, {"opacity": 1, "duration": .25, "ease": "power2.out"}, t) + FT(f".{p}-{cls}e", {"scaleY": .05, "svgOrigin": f"{x} {y}"}, {"scaleY": 1, "duration": .3, "ease": "power2.out"}, t) + FT(f".{p}-odg", {"opacity": .5}, {"opacity": .9, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t)/.4))}, t)
def s13():
    p = "s13"; d = DUR[p]; t0 = T(p, 3, 8, -.1)
    w, wj = VOZ(p, 640, 640, t0 + .1, 3, -1, "vz", "#ffb08a", .6, 50, .3, 1.1, 5)
    s = QS(p, "q_noche") + SILLARES(p, -40, -20, 1180, 15, 130, (190, 290), 13, "q_noche") + DARK(.62, "#02030f") + glowc(p, 250, 1500, 700, "#ffb050", .5, 4, "fg2") + _OJOSD(p, 700, 620, 1.25) + w + scrim(p, 760, 1080, .2, "#02030f") + CANT(f"{p}c", p, 430, 2120, 3.2, state="surprised")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + FLK(f".{p}-fg2", d, .35, .55, .13, 3) + _OJJS(p, 700, 620, t0, d) + wj + PBREATH(f"{p}c", d, 4, 1.0) + BLINK(f"{p}c", [.3]) + FT(f"#{p}c-eyes", {"x": 0}, {"x": 7, "duration": .2, "ease": "power2.out"}, round(t0 + .25, 3)) + FT(f"#{p}c-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 7, "duration": .45, "ease": "power2.out"}, round(t0 + .3, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 14 · «Yo te lo termino» (el diablo se inclina; la mano larga sobre el hombro)
def s14():
    p = "s14"; d = DUR[p]
    s = QS(p, "q_noche") + SILLARES(p, -40, -20, 1180, 15, 130, (190, 290), 13, "q_noche") + DARK(.55, "#02030f") + glowc(p, 820, 620, 640, "#c8301a", .35, 5, "rj") + glowc(p, 200, 1500, 700, "#ffb050", .45, 4, "fg2") + f'<g id="{p}d-mv"><g id="{p}d-sc">{DIAB(f"{p}d", p, 0, 0, 2.55, shadow=False)}</g></g>' + CANT(f"{p}c", p, 320, 2130, 2.75, state="surprised")
    s += f'<g class="{p}-hd"><g transform="translate(486,1476) rotate(26) scale(2.5)"><path d="M-22 -90 L22 -90 L19 -18 L-19 -18Z" fill="#251230"/><path d="M-20 -30 L20 -30 L17 -2 L-17 -2Z" fill="#efe6d6"/>{_mano_d("#8c3c50")}</g></g>' + scrim(p, 780, 1070, .28, "#02030f")
    js = CAM(p, 1.0, 1.07, 0, -14) + MOVE(f"{p}d", 830, 760, 0, .8, 2040, 2030, 1, 1, "power2.out") + DIAJS(f"{p}d", d) + TALK(f"{p}d", d, .25, .16) + FT(f"#{p}d-head", {"rotation": 10, "svgOrigin": "0 60"}, {"rotation": -7, "duration": .6, "ease": "power2.out"}, 0) + SET(f"#{p}d-aL", {"rotation": 24, "svgOrigin": "0 0"}, 0) + SET(f"#{p}d-aR", {"rotation": -8, "svgOrigin": "0 0"}, 0)
    js += FT(f".{p}-hd", {"x": 150, "y": -120, "opacity": 0}, {"x": 0, "y": 0, "opacity": 1, "duration": .4, "ease": "power2.out"}, .15) + QUIETO(f"{p}c", d, (.9,)) + FT(f"#{p}c-head", {"rotation": 3, "svgOrigin": "0 40"}, {"rotation": 9, "duration": .4, "ease": "power2.out"}, .3) + FT(f"#{p}c-eyes", {"x": 5}, {"x": 7, "y": -4, "duration": .3}, .25) + FLK(f".{p}-rj", d, .25, .42, .15, 5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · era el diablo (de cuerpo entero, sobre el muro, contra la luna)
def s15():
    p = "s15"; d = DUR[p]
    s = _OBRA(p, "q_noche", 1420, 5, 15, 0, moon_xy=(540, 700, 215), stars_n=120, casas=True) + MV(f"{p}d", DIAB(f"{p}d", p, 0, 0, 1.0)) + HAZE(p, 1360, 1960, .35, "#8a9ae0") + CANT(f"{p}c", p, 210, 1880, 1.15, "back", tint="night") + "".join(f'<g class="{p}-oj{k}" opacity="0"><ellipse cx="{x - 11}" cy="{y}" rx="7" ry="9" fill="#ffe27a"/><ellipse cx="{x + 11}" cy="{y}" rx="7" ry="9" fill="#ffe27a"/></g>' for k, (x, y) in enumerate(((820, 1500), (930, 1580), (700, 1610), (120, 1480), (1000, 1470))))
    js = CAMAT(p, 540, 1000, 1.14, 1.0, 540, 1000, 540, 1000, 0, d, "power2.out") + ATJS(p, d) + MOVE(f"{p}d", 540, 540, 0, .4, 1436, 1424, 1.22, 1.3, "power2.out") + DIAJS(f"{p}d", d, 2.4, .7) + FT(f"#{p}d-aL", {"rotation": 4, "svgOrigin": "0 0"}, {"rotation": 74, "duration": .5, "ease": "back.out(1.3)"}, .25) + FT(f"#{p}d-aR", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 36, "duration": .5, "ease": "power2.out"}, .55) + FT(f"#{p}d-head", {"rotation": 0, "svgOrigin": "0 60"}, {"rotation": 8, "duration": .5, "ease": "sine.inOut"}, .6)
    js += "".join(FT(f".{p}-oj{k}", {"opacity": 0}, {"opacity": 1, "duration": .12}, round(.5 + k*.13, 2)) for k in range(5)) + PBREATH(f"{p}c", d, 3, 1.0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · y el precio, su alma (la luz sale del pecho y flota hasta la palma)
def s16():
    p = "s16"; d = DUR[p]; t0 = T(p, 4, 6, -.12)
    s = QS(p, "q_noche") + DARK(.4, "#04051a") + stars(p, 16, 60, 1500) + glowc(p, 760, 1500, 620, "#a01c1c", .4, 5, "rj") + CANT(f"{p}c", p, 250, 2010, 2.5, state="scared") + f'<g class="{p}-md"><g transform="translate(760,1560)">{BRAZOD(1.12)}</g></g><g class="{p}-av">{ALMAL(f"{p}l", p, 0, 0, 1.5)}</g>' + scrim(p, 750, 1080, .2, "#04051a")
    html, css, jn = TITLE_ONE(p, "SU ALMA", 300, 200, "#bfe6ff", t0, d - .5)
    js = CAM(p, 1.0, 1.08, 0, -10, 0, -10) + jn + ALJS(f"{p}l", p, d) + FT(f".{p}-md", {"x": 620}, {"x": 0, "duration": .65, "ease": "power2.out"}, .1) + FT(f".{p}-av", {"x": 262, "y": 1660, "opacity": 0, "scale": .5}, {"x": 262, "y": 1560, "opacity": 1, "scale": .8, "duration": .4, "ease": "power2.out"}, .5) + TO(f".{p}-av", {"x": 700, "y": 1400, "scale": 1, "duration": 1.0, "ease": "sine.inOut"}, .92) + FLK(f".{p}-rj", d, .3, .5, .15, 4)
    js += PBREATH(f"{p}c", d, 4, .9) + FT(f"#{p}c-eyes", {"x": -3, "y": 6}, {"x": 7, "y": 2, "duration": 1.0, "ease": "sine.inOut"}, .85) + FT(f"#{p}c-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -52, "duration": .5, "ease": "power2.out"}, .5) + FT(f".{p}-star:nth-child(2n)", {"opacity": .2}, {"opacity": .8, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js, html, css)
