# =========================================================== ESCENAS 1–11 · el gancho, el páramo, Luz, la guerra, los soldados, «¿Por dónde se fue?»
# ---------------------------------------------------------------- 1 · en el páramo, una mujer entre la niebla (gancho)
def s01():
    p = "s01"; d = DUR[p]
    s = BGP(p, "night", 1, 1180, (830, 640, 78), fogs=(1160, 1290), fog_op=.3) + sendero(p, 1180, 540, 540, 16, 1100, "#16222c", "#1f2f3c", "#3a5266")
    s += MV(f"{p}a", LOCA(f"{p}a", p, 0, 0, 1.0, "front", "sad", "night")) + HAZE(p, 1080, 1940, .55) + NIEBLAS(p, 5, 3, 1150, 1500, .4)
    t0 = T(p, 0, 5, .1)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, 40) + BGPJS(p, d) + NIEBLASJS(p, d)
    js += MOVE(f"{p}a", 540, 540, t0, d, 1320, 1500, .6, .95, "power1.out") + FT(f"#{p}a-mv", {"opacity": 0}, {"opacity": 1, "duration": 1.0, "ease": "power1.in", "immediateRender": False}, round(t0, 3))
    js += LEGS(f"{p}a", d - t0, .9, 10, t0, bob=2) + PERS(f"{p}a", d, 1.0, 3.0, (2.2,), 2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 2 · «piensa bien qué respondes» (primer plano de la mujer)
def s02():
    p = "s02"; d = DUR[p]
    s = BGP(p, "night", 2, 1180, None, stars_n=70, fogs=(1150, 1300), fog_op=.4)
    s += LOCA(f"{p}a", p, 540, 1790, 2.4, "front", "sad", "night") + HAZE(p, 1000, 1940, .5) + NIEBLAS(p, 4, 6, 1300, 1800, .4)
    html, css = TITLE2(p, "PIENSA BIEN", "QUÉ RESPONDES", 292, 118, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -40) + BGPJS(p, d) + NIEBLASJS(p, d) + PERS(f"{p}a", d, 1.2, 3.0, (1.3, 2.3), 4) + TIN(f"#{p}-t", T(p, 0, 11, -.1), d - .4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · en los páramos de Mérida (mapa con alfiler)
def s03():
    p = "s03"; d = DUR[p]
    s = defs(p, "night") + sky(p, "night") + stars(p, 4, 60, 900) + glowc(p, 540, 1340, 640, "#2a8f8a", .28, 0, "mg")
    m, (px, py) = mapa_ve(p, 540, 1340, 64, pin=(-71.0, 8.7))
    s += m
    html, css = TITLE2(p, "LOS PÁRAMOS", "DE MÉRIDA", 292, 104, "#f6f1de", "#ffe08a")
    js = CAMAT(p, px, py, 1.0, 1.25, px, py) + PULSE(f".{p}-mg", d, .5, 1.0) + RINGS_JS(p, px, py, .25, 3, .45, 1.6, 5, .8, "pr") + TIN(f"#{p}-t", T(p, 1, 4, -.15), d - .5)
    js += FT(f".{p}-pin", {"scale": .2, "opacity": 0, "svgOrigin": f"{px:.0f} {py:.0f}"}, {"scale": 1, "opacity": 1, "duration": .5, "ease": "back.out(2)", "immediateRender": False}, .15)
    js += FT(f".{p}-mp", {"opacity": 0, "scale": .94, "svgOrigin": "540 1340"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "power2.out"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · entre Timotes y Apartaderos (dos pueblos con luces)
def s04():
    p = "s04"; d = DUR[p]
    s = BGP(p, "night", 4, 1180, (540, 420, 66), fogs=(1170, 1290), fog_op=.25)
    for (x, y, sc_, sd) in ((150, 1262, .32, 1), (290, 1290, .24, 2), (60, 1310, .27, 3), (850, 1256, .34, 4), (980, 1290, .26, 5), (730, 1290, .22, 6)):
        s += f'<g filter="url(#{p}-t-night)">' + house(p, x, y, sc_, True, "#b9b0a0", "#7a4a3a", "#5a3a22", False, True, sd) + '</g>'
    s += glowc(p, 170, 1180, 150, "#ffb347", .45, 0, "vg") + glowc(p, 860, 1170, 150, "#ffb347", .45, 0, "vg")
    html = f'<div id="{p}-la">TIMOTES</div><div id="{p}-lb">APARTADEROS</div>'
    css = (f'#{p}-la, #{p}-lb {{ position:absolute; font-family:"Oswald",sans-serif; font-weight:700; line-height:1.18; letter-spacing:.05em; color:#ffe08a; text-shadow:0 6px 30px rgba(0,0,0,.85), 0 0 26px rgba(255,207,110,.32); }}'
           f' #{p}-la {{ left:0; width:540px; top:560px; text-align:center; font-size:84px; }} #{p}-lb {{ left:540px; width:540px; top:700px; text-align:center; font-size:72px; }}')
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d) + PULSE(f".{p}-vg", d, .55, 1.0) + TIN(f"#{p}-la", T(p, 1, 8, -.1), d - .35) + TIN(f"#{p}-lb", T(p, 1, 10, -.1), d - .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · vivió Luz Caraballo (Luz joven ante su casa de piedra, atardecer)
def s05():
    p = "s05"; d = DUR[p]
    s = BGP(p, "dusk", 5, 1180, None, (860, 800, 70), fogs=(1170, 1280), fog_op=.2) + scrim(p, 740, 1130, .5, "#2a2440")
    s += house(p, 730, 1500, .95, True, "#cfc4ae", "#8a4a3a", "#5a3a22", True, True, 3) + LUZ(f"{p}a", p, 300, 1720, 1.3, "front", "calm", "dusk") + glowc(p, 700, 1380, 260, "#ffb347", .35, 2, "gc")
    html, css = TITLE2(p, "LUZ", "CARABALLO", 292, 140, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d) + PERS(f"{p}a", d, 1.4, 2.8, (.9, 1.8), 3) + TIN(f"#{p}-t", T(p, 1, 12, -.1), d - .55)
    js += FLK(f".{p}-gc", d, .6, 1.0, .14, 4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · su marido y sus hijos se fueron (de espaldas, camino arriba, atardecer)
def s06():
    p = "s06"; d = DUR[p]
    s = BGP(p, "dusk", 6, 1180, None, (540, 1050, 90), fogs=(1170, 1280), fog_op=.18) + scrim(p, 740, 1130, .5, "#2a2440") + sendero(p, 1180, 540, 540, 20, 1200, "#3a2a34", "#4a3642", "#7a5a66")
    figs = [("a", MARIDO, 470, 540, 1.2, 0), ("b", None, 585, 575, 1.0, 0), ("c", None, 640, 600, .95, 1), ("d", None, 700, 560, .9, 2)]
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d)
    for (k, fn, x0, x1, s0, hk) in figs:
        i = f"{p}{k}"; rig = MARIDO(i, p, 0, 0, 1.0, "back", "calm", "dusk") if fn else HIJO(i, p, 0, 0, 1.0, hk, "back", "dusk")
        s += MV(i, rig); y0 = {"a": 1620, "b": 1600, "c": 1585, "d": 1610}[k]; js += MOVE(i, x0, x1, 0, d, y0, 1320, s0, s0 * .55, "power1.inOut") + LEGS(i, d, .7, 14, 0, bob=3)
    s += LUZ(f"{p}l", p, 170, 1860, 1.35, "back", "calm", "dusk")
    html, css, jn = NOMBRE(p, "MARIDO E HIJOS", 292, 100, "#f6f1de", T(p, 2, 1, -.1), d - .5)
    js += PERS(f"{p}l", d, .6, 3.0, (), 3) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · a la guerra de independencia (columna con bandera sobre la cresta)
def s07():
    p = "s07"; d = DUR[p]
    s = BGP(p, "dusk", 7, 1180, None, (700, 960, 110), fogs=(1170, 1280), fog_op=.18) + scrim(p, 740, 1130, .55, "#2a2440")
    s += hills(p, 1480, "#0c0812", 8, 40) + f'<g id="{p}-mch">' + marcha(p, 40, 1484, 6, .85, "#0a0710", "mc", 105, True, "#6a4a5a") + '</g>'
    s += f'<rect y="1484" width="1080" height="500" fill="#0c0812"/>' + fog(p, [1440, 1520], .22, "#f2c8a0")
    html, css = TITLE2(p, "GUERRA DE", "INDEPENDENCIA", 292, 100, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 30) + BGPJS(p, d) + MARCHAJS(p, d, -520, 140) + TIN(f"#{p}-t", T(p, 2, 9, -.15), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · ella se quedó esperando (sola ante la puerta, cae la noche)
def s08():
    p = "s08"; d = DUR[p]
    s = BGP(p, "night", 8, 1180, (830, 700, 70), fogs=(1170, 1290), fog_op=.3) + house(p, 640, 1560, 1.1, True, "#bdb4a2", "#6a3a32", "#4a2e1c", True, True, 4)
    s += LUZ(f"{p}a", p, 250, 1760, 1.4, "side", "sad", "night") + glowc(p, 640, 1400, 330, "#ffb347", .35, 2, "dg") + HAZE(p, 1300, 1940, .3)
    html, css, jn = NOMBRE(p, "ESPERANDO", 292, 130, "#ffcf6e", T(p, 2, 15, -.15), d - .5)
    js = CAM(p, 1.12, 1.0, 0, 0, 40, 0) + BGPJS(p, d) + PERS(f"{p}a", d, 1.0, 3.2, (1.2, 2.0), 3) + FLK(f".{p}-dg", d, .55, 1.0, .15, 5) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 9 · llegaron los soldados del rey (de noche, con un farol)
def s09():
    p = "s09"; d = DUR[p]
    s = BGP(p, "night", 9, 1180, (200, 660, 66), fogs=(1170, 1290), fog_op=.3) + house(p, 330, 1500, .95, True, "#bdb4a2", "#6a3a32", "#4a2e1c", True, True, 5)
    sv, sj = SOLDS(p, [(f"{p}a", 600, 1690, 1.12, "front"), (f"{p}b", 770, 1710, 1.05, "front"), (f"{p}c", 940, 1680, 1.12, "front")], T(p, 3, 2, -.3), .9)
    s += sv + farol(p, 580, 1360, 1.0, 1, "fa") + HAZE(p, 1350, 1940, .28)
    html, css = TITLE2(p, "LOS SOLDADOS", "DEL REY", 292, 112, "#f6f1de", "#ff9a8a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d) + sj + FLK(f".{p}-fa", d, .6, 1.0, .13, 3) + TIN(f"#{p}-t", T(p, 3, 2, -.1), d - .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 10 · persiguiendo a Bolívar (jinete en silueta galopando por la cresta, bajo la luna)
def s10():
    p = "s10"; d = DUR[p]
    s = BGP(p, "night", 10, 1180, (640, 700, 90), fogs=(1170, 1290), fog_op=.26) + hills(p, 1420, "#04060d", 11, 46)
    s += MV(f"{p}h", caballo(f"{p}h", p, 0, 0, 1.0, 1, "sil", rider=True, hat=False)) + f'<rect y="1420" width="1080" height="560" fill="#04060d"/>' + "".join(frailejon(x, 1900 - k * 30, 2.4 - k * .3, "#03050a", "#1a2a3a", f"{p}-fr", 70) for k, x in enumerate((90, 960, 520)))
    html, css, jn = NOMBRE(p, "BOLÍVAR", 292, 150, "#ffcf6e", T(p, 3, 9, -.1), d - .4)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d) + GALLOP(f"{p}h", -380, 1500, .1, d, .42, 36, 1420, 16, 10, "none", True, .85) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · «¿Por dónde se fue?» (el oficial, primer plano)
def s11():
    p = "s11"; d = DUR[p]
    s = BGP(p, "night", 11, 1180, (180, 700, 62), fogs=(1170, 1290), fog_op=.3)
    s += SOLD(f"{p}b", p, 230, 1700, 1.3, "front", "calm", "night") + SOLD(f"{p}a", p, 640, 1800, 1.9, "front", "sad", "night") + HAZE(p, 1300, 1940, .22)
    gs, gj = GLOBOTXT(p, "gl", "¿POR DÓNDE SE FUE?", 540, 560, T(p, 3, 10, -.1), None, 62)
    s += gs
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + BGPJS(p, d) + PERS(f"{p}a", d, 1.4, 2.4, (1.0,), 3) + PERS(f"{p}b", d, 1.0, 3.0, (1.5,), 3) + TALK(f"{p}a", d, T(p, 3, 10, -.1), .26) + gj
    return wrap(p, s, js)
