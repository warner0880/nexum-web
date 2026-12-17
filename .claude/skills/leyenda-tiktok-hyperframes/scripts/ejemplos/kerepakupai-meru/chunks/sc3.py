# =========================================================== ESCENAS 23–34 · los dos nombres, los pemón, la minihistoria de Canaima (luz ámbar)
# ---------------------------------------------------------------- 23 · hoy los dos nombres conviven
def s23():
    p = "s23"; d = DUR[p]
    s = TEP(p, "tepui_alba", 23, TP_STD, FX_STD, sun_xy=(190, 760, 70), palms=((985, 1560, 1.0), (50, 1580, .8))) + scrim(p, 740, 1130, .55, "#2a2440")
    s += TWINK(p, [(640, 760, 1.0), (700, 960, .9), (610, 1120, 1.1)])
    html = f'<div id="{p}-t"><span>KEREPAKUPAI MERÚ</span></div><div id="{p}-lab"><span>SALTO ÁNGEL</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 100, "#ffe08a") + f' #{p}-t {{ line-height:1.18; }}' + TITLE_CSS(f"#{p}-lab", 420, 120, "#f6f1de") + f' #{p}-lab {{ line-height:1.18; }}'
    js = CAMAT(p, 650, 820, 1.35, 1.5, 650, 900) + TEPJS(p, d) + TWJS(p, d) + TIN(f"#{p}-t", .5, round(d - .5, 3)) + TIN(f"#{p}-lab", 1.05, round(d - .5, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · pero los pemón ya la nombraban desde antes
def s24():
    p = "s24"; d = DUR[p]
    s = TEP(p, "tepui_alba", 24, TP_STD, FX_STD, sun_xy=(520, 880, 90), churu=((880, 1630, .8, True),), palms=((985, 1520, .9),)) + scrim(p, 740, 1130, .5, "#2a2440")
    s += smoke(p, 880, 1340, 3, "smk", "#e6e6e6", 9, .5)
    s += PA(f"{p}a", p, 170, 1800, 1.4, "side", "calm", "dawn", 1) + PW(f"{p}b", p, 340, 1810, 1.3, "side", "calm", "dawn", 1) + PN(f"{p}c", p, 470, 1830, 1.6, False, "dawn", "calm", 1, "side")
    html, css, jn = NOMBRE(p, "DESDE ANTES", 292, 150, "#ffe08a", T(p, 8, 10, -.2), d - .3)
    js = CAMAT(p, 560, 1100, 1.0, 1.14, 600, 1000) + TEPJS(p, d) + PERS(f"{p}a", d, 1.0, 3.0, (1.1,)) + PERS(f"{p}b", d, 1.2, 2.8, (.8,)) + PERS(f"{p}c", d, 1.4, 2.6, (1.5,)) + jn
    js += FT(f".{p}-smk", {"y": 0, "opacity": 0, "scale": .6}, {"y": -150, "opacity": .55, "scale": 1.3, "duration": 2.2, "ease": "sine.out", "stagger": .5, "repeat": 2, "immediateRender": False}, 0)
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -120, "duration": .7, "ease": "power2.out", "immediateRender": False}, T(p, 8, 7, 0))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 25 · para quien vive a sus pies, nunca necesitó ser descubierta
def s25():
    p = "s25"; d = DUR[p]
    s = TEP(p, "tepui_dia", 25, (540, 1480, 860, 1100), 110, fw=36, sun_xy=(940, 730, 66), churu=((250, 1660, 1.0, False), (870, 1620, .8, False), (560, 1600, .55, False)), palms=((60, 1560, .9), (1000, 1540, 1.0))) + scrim(p, 740, 1130, .5, "#1a2a44")
    s += smoke(p, 250, 1310, 4, "smk", "#e6e6e6", 9, .5) + smoke(p, 870, 1300, 3, "smk", "#e6e6e6", 9, .5)
    s += PW(f"{p}b", p, 520, 1830, 1.3, "front", "calm") + PM(f"{p}a", p, 700, 1840, 1.25, "front", "calm") + PN(f"{p}c", p, 410, 1850, 1.5, True)
    html = f'<div id="{p}-t"><span>NUNCA NECESITÓ</span><span class="b">SER DESCUBIERTA</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 96, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#ffe08a; }}'
    js = CAMAT(p, 540, 1650, 1.2, 1.2, 640, 820, 540, 960, 0, None, "sine.inOut") + TEPJS(p, d) + TIN(f"#{p}-t", T(p, 9, 6, -.1), d - .35)
    js += FT(f".{p}-smk", {"y": 0, "opacity": 0, "scale": .6}, {"y": -150, "opacity": .55, "scale": 1.3, "duration": 2.2, "ease": "sine.out", "stagger": .5, "repeat": 3, "immediateRender": False}, 0)
    js += PERS(f"{p}a", d, 1.0, 3.0, (1.1, 2.9)) + PERS(f"{p}b", d, 1.2, 2.8, (.8, 2.6)) + PERS(f"{p}c", d, 1.4, 2.6, (1.5,))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · tarjeta MINIHISTORIA (luz ámbar)
def s26():
    p = "s26"; d = DUR[p]
    s = TEP(p, "amber", 26, TP_STD, FX_STD, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + DARK(.18) + glowc(p, 540, 1300, 420, "#ffcf7a", .5, 1, "gl")
    s += RINGS_SVG(p, 540, 1380, 3, "#ffe0a0", "ring", 3) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + TEPJS(p, d) + RINGS_JS(p, 540, 1380, .1, 3, .3, 1.0, 5, .5, "ring", 1.8)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · en Canaima
def s27():
    p = "s27"; d = DUR[p]
    c = TPC["amber"]
    s = TEP(p, "amber", 27, TP_STD, FX_STD, sun_xy=(880, 640, 66), gnd_extra=river(p, 1590, "#2a1208", "#8a4a22", 540, 260, "#ffe0a0", "#ffd0a0"), churu=((200, 1610, .7, True),), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .4, "#2a1408")
    html, css, jn = NOMBRE(p, "CANAIMA", 292, 160, "#ffe08a", T(p, 10, 3, -.2), d - .3)
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -20) + TEPJS(p, d) + SHIM(p) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · una niña le preguntó a su abuelo
def s28():
    p = "s28"; d = DUR[p]
    s = TEP(p, "amber", 28, (700, 1460, 640, 860), 80, fw=24, sun_xy=(200, 760, 60), churu=((240, 1600, .75, True),), palms=((990, 1520, .8),)) + scrim(p, 740, 1130, .4, "#2a1408")
    s += PA(f"{p}a", p, 760, 1800, 1.55, "side", "calm", "amber", -1) + PN(f"{p}c", p, 400, 1830, 2.1, False, "amber", "calm", 1, "side")
    s += "".join(f'<text class="{p}-q" x="{480 + k * 60}" y="1250" font-family="Oswald,sans-serif" font-weight="700" font-size="{80 - k * 12}" fill="#ffe08a" paint-order="stroke" stroke="#2a1408" stroke-width="8" opacity="0">?</text>' for k in range(3))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + TEPJS(p, d) + PERS(f"{p}a", d, 1.0, 3.0, (1.1,)) + PERS(f"{p}c", d, 1.4, 2.6, (1.5,)) + FLOATUP(f".{p}-q", .45, -110, 12, 1.6, .25, 10, (.7, 1.1))
    js += FT(f"#{p}c-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -125, "duration": .5, "ease": "power2.out", "immediateRender": False}, .25)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 29 · por qué el agua del salto…
def s29():
    p = "s29"; d = DUR[p]
    s = TEP(p, "amber", 29, TP_STD, FX_STD, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .4, "#2a1408")
    s += PN(f"{p}c", p, 330, 1850, 2.0, False, "amber", "calm", 1, "back") + PA(f"{p}a", p, 560, 1860, 1.5, "back", "calm", "amber")
    js = CAMAT(p, 620, 1180, 1.28, 1.42, 650, 1000) + TEPJS(p, d) + PBREATH(f"{p}c", d, 3) + PBREATH(f"{p}a", d, 3)
    js += FT(f"#{p}c-aR", {"rotation": -125, "svgOrigin": "0 0"}, {"rotation": -140, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.2)), "immediateRender": False}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 30 · …se deshacía antes de llegar al suelo
def s30():
    p = "s30"; d = DUR[p]
    s = TEP(p, "amber", 30, TP_STD, FX_STD, fade=(.3, .8), fw=38, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .4, "#2a1408")
    s += MISTRISE(p, d, 5, 500, 820, 1130, 600, (120, 200), 3.0, "mr2", 6, "#ffe8c8", .5)
    js = CAMAT(p, 640, 1100, 1.45, 1.6, 650, 1180) + TEPJS(p, d) + FT(f".{p}-sam", {"scale": 1}, {"scale": 1.7, "duration": d, "ease": "sine.inOut", "transformOrigin": "50% 50%"}, 0) + MISTRISEJS(p, d, 480, 2.6, "mr2", 1.6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · él sonrió: «Mira bien, hija.»
def s31():
    p = "s31"; d = DUR[p]
    s = TEP(p, "amber", 31, TP_STD, FX_STD, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + DARK(.35) + scrim(p, 740, 1130, .5, "#2a1408")
    s += PA(f"{p}a", p, 540, 2070, 2.7, "front", "laugh", "amber")
    html, css, jn = NOMBRE(p, "MIRA BIEN", 292, 150, "#ffe08a", T(p, 11, 2, -.1), d - .55)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + TEPJS(p, d, .7, True, 14, True, False) + PERS(f"{p}a", d, 1.0, 3.0, (1.4, 2.8)) + jn
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -160, "duration": .7, "ease": "power2.out", "immediateRender": False}, T(p, 11, 3, 0))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 32 · «Ahí no cae.»
def s32():
    p = "s32"; d = DUR[p]
    s = TEP(p, "amber", 32, TP_STD, FX_STD, fade=(.3, .8), fw=38, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .4, "#2a1408")
    s += MISTRISE(p, d, 5, 500, 820, 1170, 600, (120, 200), 2.6, "mr2", 7, "#ffe8c8", .55)
    html, css, jn = NOMBRE(p, "AHÍ NO CAE", 292, 160, "#ffe08a", .1, d - .45)
    js = CAMAT(p, 640, 1150, 1.5, 1.7, 650, 820) + TEPJS(p, d) + CASCUP(p, d) + MISTRISEJS(p, d, 560, 2.2, "mr2", 1.6) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · ella creció viendo la neblina
def s33():
    p = "s33"; d = DUR[p]
    s = TEP(p, "amber", 33, TP_STD, FX_STD, fade=(.3, .8), fw=36, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .4, "#2a1408")
    s += MISTRISE(p, d, 4, 520, 800, 1180, 600, (120, 200), 3.0, "mr2", 8, "#ffe8c8", .5)
    s += PN(f"{p}c", p, 420, 1850, 1.9, False, "amber", "calm", 1, "back") + PMJ(f"{p}m", p, 420, 1860, 1.5, "back", "calm", "amber")
    js = CAMAT(p, 600, 1150, 1.2, 1.3, 640, 1000) + TEPJS(p, d) + MISTRISEJS(p, d, 480, 2.8, "mr2", 1.5) + PBREATH(f"{p}c", d, 3) + PBREATH(f"{p}m", d, 3)
    js += FT(f"#{p}c-pos", {"opacity": 1}, {"opacity": 0, "duration": .6, "ease": "power1.inOut", "immediateRender": False}, round(d * .35, 3)) + FT(f"#{p}m-pos", {"opacity": 0}, {"opacity": 1, "duration": .6, "ease": "power1.inOut", "immediateRender": False}, round(d * .35, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · subir pegada a la roca, hasta perderse en la cima
def s34():
    p = "s34"; d = DUR[p]
    s = TEP(p, "amber", 34, TP_STD, FX_STD, fade=(.3, .8), fw=34, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .4, "#2a1408")
    s += MISTRISE(p, d, 6, 560, 760, 1150, 600, (110, 190), 3.4, "mr2", 9, "#ffe8c8", .55)
    js = CAMAT(p, 650, 1300, 1.4, 1.4, 640, 560, 540, 960, 0, None, "sine.inOut") + TEPJS(p, d) + MISTRISEJS(p, d, 700, 3.2, "mr2", 1.5)
    js += FT(f".{p}-nc", {"opacity": .62}, {"opacity": 1, "duration": d * .8, "ease": "sine.in"}, 0)
    return wrap(p, s, js)
