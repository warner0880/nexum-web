# =========================================================== ESCENAS 1–11 · el gancho, los pemón, Kerepakupai Merú, los tepuyes, el Auyán-tepui
# ---------------------------------------------------------------- 1 · la cascada más alta del mundo (amanecer sobre el tepuy)
def s01():
    p = "s01"; d = DUR[p]
    s = TEP(p, "tepui_alba", 1, TP_STD, FX_STD, sun_xy=(190, 760, 78), churu=((230, 1650, .7, False),), palms=((985, 1560, 1.0), (50, 1580, .8)))
    s += birds(p, 5, 3, 360, .9, "#5a4a5a")
    js = CAMAT(p, 650, 880, 1.0, 1.22, 650, 760) + TEPJS(p, d) + BIRDJS(p, d, 5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 2 · ya tenía nombre… y no era Ángel (el salto de cerca; dos títulos seguidos)
def s02():
    p = "s02"; d = DUR[p]
    s = TEP(p, "tepui_alba", 1, TP_STD, FX_STD, sun_xy=(190, 760, 78), palms=((985, 1560, 1.0), (50, 1580, .8))) + scrim(p, 740, 1130, .5, "#2a2440")
    s += TWINK(p, [(640, 700, 1.0), (690, 900, .8), (610, 1100, 1.1)])
    ta = T(p, 0, 9, -.1)
    html = (f'<div id="{p}-t"><span>YA TENÍA NOMBRE</span></div><div id="{p}-lab"><span>Y NO ERA ÁNGEL</span></div>')
    css = TITLE_CSS(f"#{p}-t", 292, 112, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }}' + TITLE_CSS(f"#{p}-lab", 292, 112, "#ffd27a") + f' #{p}-lab {{ line-height:1.18; }}'
    js = CAMAT(p, 650, 800, 1.55, 1.8, 650, 920) + TEPJS(p, d) + TWJS(p, d) + TIN(f"#{p}-t", .1, round(ta - .3, 3)) + TIN(f"#{p}-lab", ta, round(d - .5, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · los pemón, el pueblo de la Gran Sabana
def s03():
    p = "s03"; d = DUR[p]
    s = TEP(p, "tepui_dia", 3, (760, 1420, 520, 760), 70, fw=22, far=True, churu=((250, 1640, 1.0, False), (900, 1560, .6, False)), palms=((985, 1500, .9), (70, 1520, .8)), sun_xy=(180, 640, 70)) + scrim(p, 740, 1130, .5, "#2a2440")
    s += smoke(p, 250, 1290, 4, "smk", "#e6e6e6", 9, .5)
    s += PM(f"{p}a", p, 560, 1800, 1.25, "front", "calm") + PW(f"{p}b", p, 700, 1810, 1.2, "front", "calm") + PN(f"{p}c", p, 820, 1830, 1.5, True)
    html, css, jn = NOMBRE(p, "LOS PEMÓN", 292, 150, "#ffe08a", T(p, 1, 0, .1), d - .55)
    js = CAM(p, 1.0, 1.12, 0, -10, 0, -20) + TEPJS(p, d) + FT(f".{p}-smk", {"y": 0, "opacity": 0, "scale": .6}, {"y": -150, "opacity": .55, "scale": 1.3, "duration": 2.2, "ease": "sine.out", "stagger": .5, "repeat": 2, "immediateRender": False}, 0)
    js += PERS(f"{p}a", d, 1.0, 3.0, (1.1, 2.9)) + PERS(f"{p}b", d, 1.2, 2.8, (.8, 2.6)) + PERS(f"{p}c", d, 1.4, 2.6, (1.5,)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · en Venezuela (mapa con alfiler en Canaima)
def s04():
    p = "s04"; d = DUR[p]
    s = defs(p, "night") + sky(p, "night") + stars(p, 4, 60, 900) + glowc(p, 540, 1340, 640, "#2a8f8a", .28, 0, "mg")
    m, (px, py) = mapa_ve(p, 540, 1340, 64)
    s += m + RINGS_SVG(p, px, py, 3, "#ffcf6e", "pr", 4)
    html, css, jn = NOMBRE(p, "VENEZUELA", 292, 150, "#ffe08a", T(p, 1, 9, -.05), d - .55)
    js = CAMAT(p, px, py, 1.0, 1.3, px, py) + PULSE(f".{p}-mg", d, .5, 1.0) + RINGS_JS(p, px, py, .2, 3, .45, 1.6, 5, .8, "pr") + jn
    js += FT(f".{p}-pin", {"scale": .2, "opacity": 0, "svgOrigin": f"{px:.0f} {py:.0f}"}, {"scale": 1, "opacity": 1, "duration": .5, "ease": "back.out(2)", "immediateRender": False}, .15)
    js += FT(f".{p}-mp", {"opacity": 0, "scale": .94, "svgOrigin": "540 1340"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "power2.out"}, .0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · Kerepakupai Merú
def s05():
    p = "s05"; d = DUR[p]
    s = TEP(p, "tepui_alba", 5, TP_STD, FX_STD, sun_xy=(930, 790, 70), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .55, "#2a2440")
    s += TWINK(p, [(600, 1000, 1.1), (700, 1150, .9), (610, 1240, 1.0), (680, 800, .8)]) + glowc(p, 650, 1230, 260, "#ffe8a0", .45, 1, "sg")
    html, css = TITLE2(p, "KEREPAKUPAI", "MERÚ", 292, 128, "#ffe08a", "#f6f1de")
    js = CAMAT(p, 650, 1250, 1.5, 1.7, 650, 1000) + TEPJS(p, d) + TWJS(p, d) + PULSE(f".{p}-sg", d, .5, 1.0) + TIN(f"#{p}-t", T(p, 1, 12, -.15), d - .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · el salto del lugar más profundo (visto hacia el abismo)
def s06():
    p = "s06"; d = DUR[p]
    s = ABISMO(p, "tepui_dia") + scrim(p, 740, 1130, .5, "#10243a")
    html = f'<div id="{p}-t"><span>EL SALTO DEL</span><span class="b">LUGAR MÁS PROFUNDO</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 100, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#ffe08a; }}'
    js = CAM(p, 1.0, 1.3, 0, 0, 0, -120) + ABISMOJS(p, d) + TIN(f"#{p}-t", T(p, 1, 14, -.1), d - .35)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · montañas de cima plana, los tepuyes
def s07():
    p = "s07"; d = DUR[p]
    c = TPC["tepui_alba"]
    s = defs(p, "tepui_alba") + sky(p, "tepui_alba") + sun(p, 900, 700, 70) + rays(p, 900, 700, 7, "#fff3c9", .14, 80, 1800) + wisps(p, 7, [260, 420, 600], c["fog"], .16)
    s += tepui(p, 120, 1380, 400, 600, (c["haze"], c["haze"]), c["haze"], "tpd", 11, strata=False, lit=False, talus=(c["haze"], c["haze"]), green="#7a9a8a", green2="#8aaa9a")
    s += tepui(p, 960, 1380, 380, 520, (c["haze"], c["haze"]), c["haze"], "tpd2", 12, strata=False, lit=False, talus=(c["haze"], c["haze"]), green="#7a9a8a", green2="#8aaa9a")
    s += f'<defs><linearGradient id="{p}-gnd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["gnd"][0]}"/><stop offset="1" stop-color="{c["gnd"][1]}"/></linearGradient></defs><rect y="1300" width="1080" height="640" fill="url(#{p}-gnd)"/>'
    s += tepui(p, 330, 1560, 640, 900, c["rock"], c["rim"], "tp", 5, notch=None) + tepui(p, 780, 1520, 560, 760, c["rock"], c["rim"], "tp2", 8, notch=None)
    s += nubes_cima(p, 330, 660, 520, 4, 3, "nc", c["cap"], .6) + nubes_cima(p, 780, 760, 440, 4, 6, "nc", c["cap"], .55)
    s += hills(p, 1560, c["gnd"][0], 4, 44) + hills(p, 1680, c["gnd"][1], 6, 30) + palma_moriche(p, 990, 1640, 1.0, c["palm"][0], c["palm"][1], "mor", 560, 3) + palma_moriche(p, 60, 1660, .8, c["palm"][0], c["palm"][1], "mor", 560, 4) + pasto(p, 1935, 8, 22, c["palm"][0], c["palm"][1], 70, 170)
    s += scrim(p, 740, 1130, .5, "#2a2440")
    html, css, jn = NOMBRE(p, "LOS TEPUYES", 292, 140, "#ffe08a", T(p, 2, 5, -.1), d - .3)
    js = CAMAT(p, 540, 1000, 1.0, 1.14, 520, 900) + FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + PAR(p, "tpd", -14, 14, d) + PAR(p, "tpd2", 14, -14, d) + PAR(p, "nc", -40, 40, d) + SWAY(f".{p}-mor", 1.3, d, "0 0", 0) + SWAY(f".{p}-gr", 1.6, d, "540 1935") + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · la casa de los dioses y de los espíritus (la cima, luz dorada)
def s08():
    p = "s08"; d = DUR[p]
    c = TPC["tepui_alba"]
    s = defs(p, "tepui_alba") + sky(p, "tepui_alba") + glowc(p, 540, 700, 700, "#ffe8a0", .6, 0, "au") + rays(p, 540, 500, 11, "#fff3c9", .22, 110, 1900) + wisps(p, 9, [300, 520], c["fog"], .2)
    s += tepui(p, 540, 1700, 900, 1000, c["rock"], c["rim"], "tp", 5, notch=None)
    s += nubes_cima(p, 540, 706, 760, 6, 5, "nc", c["cap"], .75)
    for k, (x, y, sc_) in enumerate(((330, 520, .34), (560, 440, .42), (760, 540, .32))): s += espiritu(f"{p}e{k}", p, x, y, sc_, "#cfeeff", "#ffffff", "calm", .9)
    s += TWINK(p, [(200, 520, 1.1), (880, 480, .9), (460, 330, .8), (700, 340, 1.0), (140, 760, .7)])
    s += scrim(p, 740, 1130, .5, "#2a2440")
    js = CAMAT(p, 540, 700, 1.0, 1.18, 540, 620) + PULSE(f".{p}-au", d, .6, 1.0) + PAR(p, "nc", -50, 50, d) + TWJS(p, d) + FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0)
    for k in range(3):
        t0 = T(p, 2, 15, .1 + k * .25)
        js += FT(f"#{p}e{k}", {"opacity": 0, "y": 40}, {"opacity": 1, "y": -30, "duration": 1.0, "ease": "sine.out", "immediateRender": False}, t0) + FT(f"#{p}e{k}", {"y": -30}, {"y": -70, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "immediateRender": False}, round(t0 + 1.0, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · por eso los tratan con mucho respeto
def s09():
    p = "s09"; d = DUR[p]
    s = TEP(p, "tepui_alba", 9, (540, 1560, 860, 1120), 120, fw=38, far=False, palms=((60, 1640, .8), (1000, 1620, .9)), sun_xy=(900, 760, 60)) + scrim(p, 740, 1130, .5, "#2a2440")
    s += PA(f"{p}a", p, 440, 1840, 1.5, "back", "calm", "dawn") + PW(f"{p}b", p, 650, 1860, 1.4, "back", "calm", "dawn") + PN(f"{p}c", p, 780, 1880, 1.6, False, "dawn", "calm", 1, "back")
    html, css, jn = NOMBRE(p, "CON RESPETO", 292, 140, "#ffe08a", T(p, 2, 24, -.5), d - .3)
    js = CAMAT(p, 540, 1150, 1.0, 1.16, 540, 900) + TEPJS(p, d) + PBREATH(f"{p}a", d, 3) + PBREATH(f"{p}b", d, 3) + PBREATH(f"{p}c", d, 2) + jn
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -28, "duration": .8, "ease": "power2.out", "immediateRender": False}, T(p, 2, 22, 0))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 10 · Auyán-tepui
def s10():
    p = "s10"; d = DUR[p]
    s = TEP(p, "tepui_dia", 10, TP_STD, FX_STD, sun_xy=(880, 620, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .5, "#1a2a44")
    html, css, jn = NOMBRE(p, "AUYÁN-TEPUI", 292, 130, "#ffe08a", T(p, 3, 3, -.35), d - .3)
    js = CAMAT(p, 540, 1000, 1.0, 1.1, 560, 760) + TEPJS(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · un hilo de agua de casi mil metros (regla de altura)
def s11():
    p = "s11"; d = DUR[p]
    s = TEP(p, "tepui_dia", 11, TP_STD, FX_STD, sun_xy=(880, 620, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .5, "#1a2a44")
    s += regla(p, 850, 486, 1290, "rg", "#ffe08a", 10) + f'<g id="{p}-km" opacity="0"><text x="876" y="700" font-family="Oswald,sans-serif" font-weight="700" font-size="42" fill="#ffe08a" paint-order="stroke" stroke="#000" stroke-width="6" stroke-opacity=".6">≈ 1 000 m</text></g>'
    html, css, jn = NOMBRE(p, "CASI MIL METROS", 292, 112, "#ffe08a", T(p, 3, 10, -.25), d - .3)
    js = CAMAT(p, 600, 900, 1.0, 1.08, 600, 860) + TEPJS(p, d) + FT(f".{p}-rg", {"scaleY": 0, "svgOrigin": "850 486"}, {"scaleY": 1, "duration": 1.7, "ease": "power2.inOut", "immediateRender": False}, .15)
    js += FT(f"#{p}-km", {"opacity": 0}, {"opacity": 1, "duration": .4}, round(T(p, 3, 10, 0) + .3, 3)) + jn
    return wrap(p, s, js, html, css)
