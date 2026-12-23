# =========================================================== ESCENAS 40–47 · abre el frasco, el cielo parpadea y el cierre
# ---------------------------------------------------------------- 40 · salió al borde de su casa…
def s40():
    p = "s40"; d = DUR[p]
    s = LAGO(p, "cat_apag", 1190, 40, None, stars_n=90) + PALAF(p, 250, 1640, 1.75, 0, False, pal="cat_apag", refl=False) + MUELLE(p, 1620, h=340) + LUCIA(f"{p}n", p, 0, 0, 1.0, jar=True).join((f'<g id="{p}n-mv"><g id="{p}n-sc">', '</g></g>')) + f'<g class="{p}-shw">{SOMBRA(p, 540, 1560, 780, .86)}</g>'
    n = 4; js = CAMAT(p, 540, 1460, 1.0, 1.1, 640, 1480, 520, 1460) + LAGOJS(p, d) + MOVE(f"{p}n", 330, 690, 0, d - .5, 1800, 1840, 1.7, 1.9, "sine.inOut") + FT(f"#{p}n-body", {"y": 0}, {"y": -7, "duration": (d - .5) / (2*n), "ease": "sine.inOut", "yoyo": True, "repeat": 2*n - 1}, 0)
    js += "".join(FT(f"#{p}n-{a}", {"rotation": r_, "svgOrigin": "0 0"}, {"rotation": -r_, "duration": (d - .5) / n, "ease": "sine.inOut", "yoyo": True, "repeat": n - 1}, 0) for a, r_ in (("lL", 13), ("lR", -13))) + FRJS(f"{p}nf", d, .15, .6) + FT(f".{p}-shw", {"x": -180}, {"x": 160, "duration": d - .5, "ease": "sine.inOut"}, 0) + BLINK(f"{p}n", [.8])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · y abrió el frasco (las manos quitan la tapa)
def s41():
    p = "s41"; d = DUR[p]; t0 = T(p, 14, 7, -.02)
    s = LAGO(p, "cat_apag", 1120, 41, None, stars_n=70) + MUELLE(p, 1700, h=300) + FRASCOC(f"{p}f", p, 540, 1720, 2.35, 9, True, .7) + f'<g class="{p}-mi">{MANO_F(300, 1500, 1.5)}</g><g class="{p}-md">{MANO_F(752, 1190, 1.35, -1)}</g>' + CUYOS(p, [(540 + dx, 1230 - dy, r_) for dx, dy, r_ in ((-60, 0, 7), (40, 30, 8), (0, 70, 6.6), (80, 90, 7), (-90, 110, 7.4))], "sal", 5, k=1, op=0) + SOMBRA(p, 540, 1430, 900, .8)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + LAGOJS(p, d) + FRJS(f"{p}f", d, .35, .4) + FT(f"#{p}f-lid", {"y": 0, "x": 0, "rotation": 0, "svgOrigin": "0 -200"}, {"y": -46, "x": 74, "rotation": 26, "duration": .55, "ease": "power2.inOut"}, t0) + FT(f".{p}-md", {"y": 0, "x": 0}, {"y": -108, "x": 174, "duration": .55, "ease": "power2.inOut"}, t0)
    js += FT(f".{p}-mi", {"x": -30}, {"x": 0, "duration": .35, "ease": "power2.out"}, 0) + FT(f".{p}-sal", {"opacity": 0, "y": 220}, {"opacity": 1, "y": -40, "duration": .8, "ease": "power1.out"}, t0 + .35) + CUYJS(p, d, "sal", 5, amp=18, per=.4, lo=.6) + FT(f"#{p}f-gl", {"opacity": .6}, {"opacity": 1, "duration": .5}, t0 + .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · los cocuyos subieron
def s42():
    p = "s42"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1190, 42, None, stars_n=110) + scrim(p, 740, 1090, .3, "#0c0a28") + MUELLE(p, 1640, h=320, pal="cat_noche") + LUCIA(f"{p}n", p, 540, 1860, 2.2, state="laugh") + FRASCOC(f"{p}f", p, 800, 1856, 1.0, 0, False, .3, bugs=False) + f'<g class="{p}-up">' + CUYOS(p, P_ESPIRAL(26, 560, 1500, 500, 260, 1.6, 90, 330, 42, (5, 9), 46), "cu", 5) + '</g>'
    js = CAM(p, 1.0, 1.07, 0, 0, 0, -20) + LAGOJS(p, d) + CUYJS(p, d, amp=20, per=.5, lo=.6) + FT(f".{p}-up", {"y": 380, "opacity": .4}, {"y": -40, "opacity": 1, "duration": d, "ease": "power1.out"}, 0) + VIVO(f"{p}n", d, 1.2, 1.5, (1.0,)) + "".join(FT(f"#{p}n-{a}", {"rotation": r_*.3, "svgOrigin": "0 0"}, {"rotation": r_, "duration": .6, "ease": "back.out(1.3)"}, .1) for a, r_ in (("aL", 148), ("aR", -148))) + FT(f"#{p}n-head", {"y": 0}, {"y": -8, "duration": .5, "ease": "power2.out"}, .15)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · uno por uno, hacia el monte
def s43():
    p = "s43"; d = DUR[p]; tr = [bez((250, 1500), (420, 1000), (660, 640), (850, 1120), t) for t in (k/9 for k in range(10))]
    s = LAGO(p, "cat_noche", 1240, 43, None, stars_n=120, sierra=150) + _sierra(p, 1262, 210, "#0e1238", "#5a62a8", "sa", dx=80) + scrim(p, 750, 1080, .2, "#0c0a28") + PALAF(p, 180, 1640, 1.15, 0, False, pal="cat_noche") + LUCIA(f"{p}n", p, 300, 1538, .8, face="back")
    s += "".join(f'<g class="{p}-v{k}" opacity="0">{glowc(p, 0, 0, 74 - k*4, CUYO, .9, k, "vg")}<circle r="{9 - k*.45:.1f}" fill="{CUYO2}"/></g>' for k in range(10))
    js = CAM(p, 1.0, 1.08, 0, -16, 0, -10) + LAGOJS(p, d) + PBREATH(f"{p}n", d, 3, 1.4)
    for k in range(10):
        t0 = .05 + k*.17; a, b, c = bez((320, 1420), (420, 1000), (640, 600), (850 + k*8, 1130), .30), bez((320, 1420), (420, 1000), (640, 600), (850 + k*8, 1130), .66), (820 + k*14, 1130 - (k % 3)*22)
        js += FT(f".{p}-v{k}", {"x": 320, "y": 1420, "opacity": 0}, {"x": round(a[0]), "y": round(a[1]), "opacity": 1, "duration": .5, "ease": "sine.in"}, round(t0, 3)) + TO(f".{p}-v{k}", {"x": round(b[0]), "y": round(b[1]), "duration": .5, "ease": "none"}, round(t0 + .5, 3)) + TO(f".{p}-v{k}", {"x": round(c[0]), "y": round(c[1]), "opacity": .75, "duration": .6, "ease": "sine.out"}, round(t0 + 1.0, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 44 · y allá lejos, sin hacer ruido… (a oscuras, esperando)
def _LEJOS(p, cloud, lit):
    return LAGO(p, "cat_noche", 1230, 44, cloud, lit, None, 110, stars_n=130, nk=dict(hot=ALTO)) + scrim(p, 750, 1090, .3, "#0c0a28") + MUELLE(p, 1600, h=360, pal="cat_noche")
def s44():
    p = "s44"; d = DUR[p]
    s = _LEJOS(p, None, .1) + LUCIA(f"{p}n", p, 540, 1770, 1.6, face="back") + FRASCOC(f"{p}f", p, 736, 1772, .8, 0, False, .0, bugs=False) + CUYOS(p, P_RECT(12, 420, 900, 1130, 1215, 44, (2.4, 4)), "lj", 4)
    js = CAMAT(p, 540, 1300, 1.0, 1.1, 560, 1240, 540, 1300) + LAGOJS(p, d) + PBREATH(f"{p}n", d, 4, 1.5) + CUYJS(p, d, "lj", 4, amp=8, per=.6) + FT(f".{p}-lj", {"opacity": 1}, {"opacity": 0, "duration": 1.5, "ease": "sine.inOut"}, .7) + FT(f"#{p}n-head", {"rotation": -5, "svgOrigin": "0 40"}, {"rotation": 6, "duration": 1.2, "ease": "sine.inOut"}, .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 45 · el cielo… parpadeó
def s45():
    p = "s45"; d = DUR[p]; t0 = T(p, 15, 8, .02)
    s = _LEJOS(p, (560, 1215, 860, 820), .02) + LUCIA(f"{p}n", p, 540, 1770, 1.6, face="back") + FRASCOC(f"{p}f", p, 736, 1772, .8, 0, False, .0, bugs=False)
    js = CAMAT(p, 540, 1240, 1.1, 1.0, 540, 1240, 540, 1240) + LAGOJS(p, d) + FT(f".{p}-nu0", {"opacity": 0}, {"opacity": 1, "duration": .5, "ease": "sine.out"}, t0 - .16) + DESTELLO(p, 0, [t0], .02, 1.0, hold=.5) + PBREATH(f"{p}n", d, 4, 1.5) + "".join(FT(f"#{p}n-{a}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": r_, "duration": .5, "ease": "back.out(1.4)"}, t0 + .16) for a, r_ in (("aL", 128), ("aR", -128)))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 46 · ¿qué luz tienes guardada?
def s46():
    p = "s46"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1230, 46, (560, 1215, 860, 640), .34, None, 60, nk=dict(hot=((-.2, .34, .3), (.2, .3, .28)))) + scrim(p, 740, 1090, .4, "#0c0a28") + MUELLE(p, 1600, h=360, pal="cat_noche") + LUCIA(f"{p}n", p, 400, 1840, 2.1, state="calm") + FRASCOC(f"{p}f", p, 700, 1836, 1.35, 1, False, .8) + f'<g class="{p}-uno">{glowc(p, 0, 0, 100, CUYO, .9, 9, "ug")}<circle r="10" fill="{CUYO2}"/></g>'
    html, css = TITLE2(p, "¿QUÉ LUZ", "GUARDAS?", 296, 158, "#f6f1de", "#d6ff8a")
    js = CAMAT(p, 540, 1380, 1.0, 1.1, 540, 1420, 540, 1380) + LAGOJS(p, d) + DESTELLO(p, 0, [1.7], .3, .8, bolt=False) + VIVO(f"{p}n", d, 1.4, 1.8, (.7, 1.9)) + FT(f".{p}-uno", {"x": 700, "y": 1700}, {"x": 640, "y": 1420, "duration": 1.1, "ease": "sine.inOut"}, .2) + TO(f".{p}-uno", {"x": 740, "y": 1240, "duration": 1.3, "ease": "sine.inOut"}, 1.3) + FT(f"#{p}n-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -96, "duration": .6, "ease": "back.out(1.4)"}, .4) + FT(f"#{p}n-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 7, "duration": .6, "ease": "sine.inOut"}, .4)
    js += TIN(f"#{p}-t", T(p, 16, 2, -.08), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 47 · tarjeta final: el frasco abierto, un cocuyo que se va y el cielo que contesta
def s47():
    p = "s47"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1420, 47, (820, 1410, 330, 150), .06, None, 50, stars_n=140, nk=dict(hot=((0, .4, .4),))) + MUELLE(p, 1720, h=260, pal="cat_noche") + BADGE(p, 540, 654, .36) + FRASCOC(f"{p}f", p, 400, 1770, 1.25, 1, False, .8) + f'<g class="{p}-uno">{glowc(p, 0, 0, 110, CUYO, .95, 9, "ug")}<circle r="10" fill="{CUYO2}"/></g>'
    html = (f'<div id="{p}-top"><span>¿QUÉ LUZ GUARDAS?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 56, "#ffd98a") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + LAGOJS(p, d) + FT(f".{p}-uno", {"x": 400, "y": 1650}, {"x": 470, "y": 1500, "duration": 1.1, "ease": "sine.inOut"}, .8) + TO(f".{p}-uno", {"x": 640, "y": 1540, "duration": .9, "ease": "sine.inOut"}, 1.9) + TO(f".{p}-uno", {"x": 800, "y": 1390, "scale": .4, "duration": 1.0, "ease": "sine.in"}, 2.8)
    js += DESTELLO(p, 0, [3.9], .06, 1.0, bolt=False, hold=.4) + FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)
