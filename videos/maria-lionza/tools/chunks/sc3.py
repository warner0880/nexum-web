
# =========================================================== ESCENAS 24–34 · el 12 de octubre en el cerro Sorte, «una madre», MINIHISTORIA: el joven de Nirgua
def JOVEN(i, p, tint="amber", face="side", state="calm"):
    """el joven de Nirgua con su haz de leña a la espalda (dibujado en (0,0) a escala 1 para envolverlo con MV)"""
    return person(i, p, 0, 0, 1.0, "man", face, state, True, skin="#c98f6a", shirt="#d8d0bc", pants="#4a3a2c", tint=tint, bext=lena_bext())
def RIVAM(p, y0=1450, mw=200): return river(p, y0, "#2a1810", "#5a3a1c", 540, mw, "#ffd27a", "#e8c8a0")

# ---------------------------------------------------------------- 24 · cada 12 de octubre
def s24():
    p = "s24"; d = DUR[p]
    s = BGS(p, "dusk", 24, 1200, (260, 780, 76), rays_on=True, canopy=False, ferns=False) + MR(p, -50, 1290, .68, col="#2a1c30", rim="#f2b08a") + sendero(p, 1230, 540, 540, 14, 1700, "#4a3a46", "#5a4658", "#c89a8a")
    s += peregrinos(p, 1330, 8, 24, .55, "#1c1226", "#f2b08a", "pl", 300, 1000, candles=1) + peregrinos(p, 1530, 6, 25, .95, "#140c1c", "#f2b08a", "pl", 40, 1040, candles=2) + peregrinos(p, 1800, 4, 26, 1.5, "#0c0712", "#f2b08a", "pl", 60, 1020, candles=2)
    html, css, jn = NOMBRE(p, "12 DE OCTUBRE", 292, 118, "#ffe08a", T(p, 8, 1, -.1), d - .5)
    js = CAM(p, 1.0, 1.12, 0, -10, 0, -20) + SJS(p, d, ferns=False, canopy=False) + MRJS(p, d) + PEREGJS(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 25 · miles suben al cerro Sorte, en Chivacoa
def s25():
    p = "s25"; d = DUR[p]
    pts = [(110, 1570, 1.3), (200, 1530, 1.2), (290, 1480, 1.15), (370, 1440, 1.1), (430, 1390, 1.05), (510, 1360, 1.0), (570, 1310, .95), (630, 1280, .9), (690, 1240, .88), (740, 1200, .85), (780, 1160, .8), (800, 1120, .8),
           (160, 1630, 1.4), (330, 1540, 1.2), (470, 1440, 1.0), (600, 1360, .95), (700, 1300, .9), (240, 1590, 1.3), (540, 1400, 1.0), (660, 1215, .85)]
    s = BGS(p, "selva_noche", 25, 1180, None, moon_xy=(900, 640, 46), stars_n=50, canopy=True, ferns=False) + MR(p, col="#06140f", rim="#3a8a6a") + sendero_luces(p, pts)
    s += peregrinos(p, 1850, 5, 27, 1.7, "#020806", "#3a8a6a", "pl", 100, 980, candles=1)
    html, css, jn = NOMBRE(p, "CHIVACOA", 292, 150, "#ffe08a", T(p, 8, 10, -.2), None)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -50) + SJS(p, d, ferns=False) + MRJS(p, d) + PEREGJS(p, d) + jn
    js += FT(f".{p}-tl", {"opacity": 0}, {"opacity": 1, "duration": .25, "ease": "power1.out", "stagger": .12}, .1) + FT(f".{p}-tlg", {"opacity": 0}, {"opacity": .8, "duration": .25, "ease": "power1.out", "stagger": .12}, .1)
    js += FLK(f".{p}-tlg", d, .5, .85, .17, 25, 1.8)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · encienden velas
def s26():
    p = "s26"; d = DUR[p]
    s = BGS(p, "selva_noche", 26, 1180, None, moon_xy=None, stars_n=0, canopy=True, ferns=True) + VEIL("#ff8a30", .1) + glowc(p, 540, 1480, 640, "#ffb347", .45, 0, "gl")
    xs = [(170, 1640, 2.1), (370, 1580, 2.4), (560, 1620, 2.6), (760, 1570, 2.3), (930, 1640, 2.0)]
    s += "".join(vela(p, x, y, sc, f"{p}-v{k}") for k, (x, y, sc) in enumerate(xs))
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + SJS(p, d, ferns=True) + FLK(f".{p}-gl", d, .6, 1.0, .14, 26)
    for k in range(5):
        js += FT(f"#{p}-v{k}", {"opacity": 0, "scale": .2, "svgOrigin": "0 -64"}, {"opacity": 1, "scale": 1, "duration": .28, "ease": "back.out(2)"}, round(.12 + k * .27, 3))
        js += FT(f"#{p}-v{k}", {"scaleY": .9, "svgOrigin": "0 -64"}, {"scaleY": 1.12, "duration": .17 + k * .02, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .17)), "immediateRender": False}, round(.5 + k * .27, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 27 · tocan tambores
def s27():
    p = "s27"; d = DUR[p]
    s = BGS(p, "selva_noche", 27, 1180, None, moon_xy=None, stars_n=0, canopy=True, ferns=True) + VEIL("#ff8a30", .1) + glowc(p, 540, 1400, 640, "#ffb347", .4, 0, "gl")
    s += tambor(300, 1600, 2.4, f"{p}-tb") + tambor(790, 1650, 1.9, f"{p}-tb") + MANOS_TAMBOR(p, 255, 1326, 1.0) + MANOS_TAMBOR(p, 355, 1326, 1.0) + MANOS_TAMBOR(p, 745, 1433, .85) + MANOS_TAMBOR(p, 835, 1433, .85)
    s += RINGS_SVG(p, 300, 1326, 3, "#ffe0a0", "ring", 3)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + SJS(p, d, ferns=True) + FLK(f".{p}-gl", d, .6, 1.0, .14, 27) + RINGS_JS(p, 300, 1326, .1, 3, .3, .8, 3.2, .5, "ring", 1.6)
    js += FT(f".{p}-hd", {"y": -110}, {"y": 0, "duration": .13, "ease": "power2.in", "yoyo": True, "repeat": max(2, int(d / .13)), "stagger": .065}, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 28 · bailan junto al fuego
def s28():
    p = "s28"; d = DUR[p]
    s = BGS(p, "selva_noche", 28, 1150, None, moon_xy=None, stars_n=40, canopy=True, ferns=False) + MR(p, col="#06140f", rim="#3a8a6a") + VEIL("#ff8a30", .1)
    s += bailarines(p, 540, 1540, 9, 340, 90, 5, "#16342a", "#ffb04a", "bl", 1.45) + fogata(f"{p}f", p, 540, 1560, 1.45) + brasas(p, 14, 3, 380, 700, 1380, 1520)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + SJS(p, d, ferns=False) + MRJS(p, d) + FLAMES(f"{p}f", d) + FGLOW(p, d, .5, .9, .14, 28) + EMBERS(p, d)
    js += FT(f".{p}-bl", {"rotation": -3, "transformOrigin": "50% 100%"}, {"rotation": 3, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .45)), "stagger": .07}, 0)
    js += FT(f".{p}-bla", {"rotation": -9, "svgOrigin": "0 -140"}, {"rotation": 9, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .3)), "stagger": .05}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 29 · pidiéndole protección (velas en alto hacia el cerro)
def s29():
    p = "s29"; d = DUR[p]
    s = BGS(p, "selva_noche", 29, 1180, None, moon_xy=None, stars_n=50, canopy=True, ferns=False) + MR(p, col="#06140f", rim="#3a8a6a") + rays(p, 858, 953, 9, "#fff3c9", .12, 120, 2000) + glowc(p, 858, 960, 700, "#ffe8a0", .6, 0, "mg")
    s += peregrinos(p, 1560, 7, 29, .9, "#020806", "#3a8a6a", "pl", 30, 1050, candles=1, up_all=True) + peregrinos(p, 1830, 4, 30, 1.6, "#010503", "#3a8a6a", "pl", 90, 990, candles=1, up_all=True)
    html, css, jn = NOMBRE(p, "PROTECCIÓN", 292, 128, "#ffe08a", T(p, 8, 20, -.3), None)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -30) + SJS(p, d, ferns=False) + MRJS(p, d) + PEREGJS(p, d, deg=1.0, per=1.1) + GLOWPULSE(f".{p}-mg", d, .6, 1.0, .9) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · para quienes la veneran no es solo una leyenda
def s30():
    p = "s30"; d = DUR[p]
    s = BGS(p, "selva_noche", 30, 1180, None, moon_xy=None, stars_n=40, canopy=True, ferns=True) + MR(p, col="#06140f", rim="#3a8a6a") + VEIL("#ff8a30", .12) + glowc(p, 640, 1560, 600, "#ffb347", .5, 0, "gl")
    s += ofrenda_ml(p, 720, 1820, 1.2) + person(f"{p}h", p, 330, 1760, 1.9, "woman", "side", "calm", False, old=True, shirt="#efe6d2", skirt="#7a2a3a", tint="bosque", hold=f'<g transform="translate(50,-100)">{vela(p, 0, 0, .5)}</g>')
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -20) + SJS(p, d, ferns=True) + MRJS(p, d) + FLK(f".{p}-gl", d, .6, 1.0, .14, 30) + FLK(f".{p}-off", d, .75, 1.1, .12, 31)
    js += IDLE(f"{p}h", d, 2.0, 2.2) + BLINK(f"{p}h", [1.0, 2.6]) + PBREATH(f"{p}h", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · es una madre (la reina como una madre: fantasma sobre el cerro)
def s31():
    p = "s31"; d = DUR[p]
    s = BGS(p, "selva_noche", 31, 1180, None, moon_xy=(190, 700, 44), stars_n=60, canopy=True, ferns=False) + MR(p, col="#06140f", rim="#3a8a6a") + glowc(p, 858, 960, 600, "#ffe8a0", .5, 0, "mg")
    s += f'<g id="{p}-gh" opacity="0">' + glowc(p, 540, 1240, 560, "#ffe8a0", .55, 0, "gha") + reina(f"{p}q", p, 540, 1960, 2.8, 1, None) + '</g>'
    html, css, jn = NOMBRE(p, "UNA MADRE", 292, 150, "#ffe08a", T(p, 9, 10, -.2), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + SJS(p, d, ferns=False) + MRJS(p, d) + jn + FT(f"#{p}-gh", {"opacity": 0}, {"opacity": .66, "duration": 1.0, "ease": "sine.inOut"}, .1)
    js += ARMS(f"{p}q", 62, -62) + IDLE(f"{p}q", d, 1.0, 3.0) + BLINK(f"{p}q", [.9]) + PBREATH(f"{p}q", d, 3)
    return wrap(p, s, js, html, css)

# =============================================================== MINIHISTORIA (luz ámbar)
# ---------------------------------------------------------------- 32 · tarjeta MINIHISTORIA
def s32():
    p = "s32"; d = DUR[p]
    s = BGS(p, "amber", 32, 1180, (860, 520, 80), None, 0, False, True, False) + DARK(.18) + glowc(p, 540, 1300, 420, "#ffcf7a", .5, 1, "gl")
    s += RINGS_SVG(p, 540, 1380, 3, "#ffe0a0", "ring", 3) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + SJS(p, d, ferns=False) + RINGS_JS(p, 540, 1380, .15, 3, .3, 1.0, 5, .5, "ring", 1.8)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "power2.out"}, .08)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .35, "ease": "back.out(1.5)"}, .04) + TO(f"#{p}-title", {"opacity": 0, "duration": .2}, round(d - .22, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · un joven de Nirgua subió al cerro por leña
def s33():
    p = "s33"; d = DUR[p]
    s = BGS(p, "amber", 33, 1150, (820, 560, 74), None, 0, True, True, True) + MR(p, 380, 1160, .5, col="#1a0e08", rim="#8a5a2a", crown=True)
    s += MV(f"{p}h", JOVEN(f"{p}h", p))
    html, css, jn = NOMBRE(p, "NIRGUA", 292, 150, "#ffd27a", T(p, 10, 5, -.2), None)
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -20) + SJS(p, d) + MRJS(p, d) + jn + MOVE(f"{p}h", 140, 760, .1, d, 1760, 1610, 1.5, 1.25) + STEP(f"{p}h", .1, d, .62, 22, ("aL", "aR"), 6) + BLINK(f"{p}h", [1.2, 2.4])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 34 · la noche lo sorprendió
def s34():
    p = "s34"; d = DUR[p]
    s = BGS(p, "amber", 34, 1150, (820, 640, 74), None, 0, False, True, True) + MR(p, 380, 1160, .5, col="#1a0e08", rim="#8a5a2a", crown=True)
    s += f'<rect id="{p}-nt" width="1080" height="1920" fill="#050a14" opacity="0"/><g id="{p}-st" opacity="0">' + stars(p, 34, 50, 800) + '</g>'
    s += MV(f"{p}h", JOVEN(f"{p}h", p, "amber", "front", "scared"))
    js = CAM(p, 1.0, 1.16, 0, -20, 0, -20) + SJS(p, d) + MRJS(p, d) + MOVE(f"{p}h", 700, 680, 0, d, 1640, 1640, 1.3, 1.3) + IDLE(f"{p}h", d, 2.2, 1.4) + BLINK(f"{p}h", [.8, 1.7]) + PBREATH(f"{p}h", d, 3)
    js += FT(f"#{p}-nt", {"opacity": 0}, {"opacity": .78, "duration": 1.5, "ease": "sine.inOut"}, .1) + FT(f"#{p}-st", {"opacity": 0}, {"opacity": 1, "duration": 1.2, "ease": "sine.inOut"}, .8) + FT(f"#{p}-sun", {"y": 0}, {"y": 380, "duration": 1.6, "ease": "sine.in"}, 0)
    return wrap(p, s, js)
