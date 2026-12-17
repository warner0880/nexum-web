# =========================================================== ESCENAS 35–42 · años después, «No cae. Sube.», la pregunta y la tarjeta de marca
# ---------------------------------------------------------------- 35 · años después, un visitante
def s35():
    p = "s35"; d = DUR[p]
    s = TEP(p, "tepui_alba", 35, TP_STD, FX_STD, sun_xy=(190, 760, 70), churu=((880, 1640, .8, False),), palms=((60, 1580, .9), (985, 1560, 1.0))) + scrim(p, 740, 1130, .5, "#2a2440")
    s += PMJ(f"{p}m", p, 340, 1810, 1.5, "side", "calm", "dawn", 1) + MV(f"{p}v", VIS(f"{p}vi", p, 0, 0, 1.0, "side", "calm", "dawn", -1))
    html, css, jn = NOMBRE(p, "AÑOS DESPUÉS", 292, 140, "#ffe08a", .1, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + TEPJS(p, d) + PERS(f"{p}m", d, 1.0, 3.0, (1.2,)) + MOVE(f"{p}v", 1250, 760, 0, 1.7, 1820, 1820, 1.5, 1.5, "sine.out") + STEP(f"{p}vi", 0, 1.7, .6, 20, ("aL", "aR"), 5) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 36 · le preguntó: «¿Cómo se llama ese salto tan alto?»
def s36():
    p = "s36"; d = DUR[p]
    s = TEP(p, "tepui_alba", 36, TP_STD, FX_STD, sun_xy=(190, 760, 70), palms=((985, 1560, 1.0),)) + scrim(p, 740, 1130, .5, "#2a2440")
    s += PMJ(f"{p}m", p, 330, 1850, 1.85, "side", "calm", "dawn", 1) + VIS(f"{p}v", p, 770, 1860, 1.8, "side", "calm", "dawn", -1)
    sv, jg = GLOBOTXT(p, "gb", "¿CÓMO SE LLAMA?", 700, 1190, T(p, 13, 6, -.15), round(d - .4, 3), 50, w=500, h=98, tail=(0.3, 1))
    s += sv
    js = CAMAT(p, 540, 1300, 1.05, 1.25, 600, 1000) + TEPJS(p, d) + PERS(f"{p}m", d, 1.0, 3.0, (1.2,)) + PERS(f"{p}v", d, 1.2, 2.8, (.9,)) + jg
    js += FT(f"#{p}v-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .6, "ease": "power2.out", "immediateRender": False}, T(p, 13, 5, 0))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · ella respondió: «Kerepakupai Merú.»
def s37():
    p = "s37"; d = DUR[p]
    s = TEP(p, "tepui_alba", 37, TP_STD, FX_STD, sun_xy=(190, 760, 70), palms=((985, 1560, 1.0),)) + DARK(.22) + scrim(p, 740, 1130, .5, "#2a2440") + glowc(p, 650, 1000, 500, "#ffe8a0", .4, 1, "sg")
    s += PMJ(f"{p}m", p, 540, 2070, 2.6, "front", "calm", "dawn")
    html, css = TITLE2(p, "KEREPAKUPAI", "MERÚ", 292, 128, "#ffe08a", "#f6f1de")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + TEPJS(p, d) + PULSE(f".{p}-sg", d, .5, 1.0) + PERS(f"{p}m", d, 1.0, 3.0, (1.3, 2.6)) + TALK(f"{p}m", d, T(p, 14, 2, -.05), .24) + TIN(f"#{p}-t", T(p, 14, 2, -.15), d - .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · y añadió, como le enseñó su abuelo (el abuelo, en recuerdo)
def s38():
    p = "s38"; d = DUR[p]
    s = TEP(p, "amber", 38, TP_STD, FX_STD, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .45, "#2a1408") + VEIL("#ff9a40", .12)
    s += PMJ(f"{p}m", p, 300, 1850, 1.8, "back", "calm", "amber")
    s += glowc(p, 700, 1450, 420, "#ffd8a0", .55, 1, "gh") + f'<g id="{p}-gh" opacity="0">' + PA(f"{p}a", p, 710, 1850, 1.8, "side", "calm", "amber", -1) + '</g>'
    js = CAMAT(p, 560, 1250, 1.15, 1.3, 620, 1100) + TEPJS(p, d) + PBREATH(f"{p}m", d, 3) + PBREATH(f"{p}a", d, 3) + PULSE(f".{p}-gh", d, .5, 1.0)
    js += FT(f"#{p}-gh", {"opacity": 0}, {"opacity": .62, "duration": 1.0, "ease": "sine.inOut", "immediateRender": False}, T(p, 14, 6, 0)) + FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .7, "ease": "power2.out", "immediateRender": False}, T(p, 14, 8, 0))
    js += FT(f"#{p}m-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -140, "duration": .7, "ease": "power2.out", "immediateRender": False}, T(p, 14, 4, 0))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · «No cae.»
def s39():
    p = "s39"; d = DUR[p]
    s = TEP(p, "tepui_alba", 39, TP_STD, FX_STD, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .55, "#2a2440")
    s += TWINK(p, [(640, 700, 1.0), (690, 930, .8), (620, 1100, 1.1)])
    html, css, jn = NOMBRE(p, "NO CAE.", 292, 200, "#f6f1de", .1, d - .55)
    js = CAMAT(p, 650, 900, 1.5, 1.65, 650, 980) + TEPJS(p, d) + TWJS(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 40 · «Sube.» (el agua sube)
def s40():
    p = "s40"; d = DUR[p]
    s = TEP(p, "tepui_alba", 40, TP_STD, FX_STD, fade=(.3, .85), fw=40, sun_xy=(950, 780, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .55, "#2a2440")
    s += MISTRISE(p, d, 6, 540, 780, 1150, 600, (110, 190), 2.0, "mr2", 11, "#ffffff", .6) + glowc(p, 650, 700, 420, "#ffe8a0", .5, 1, "sg")
    s += TWINK(p, [(600, 1100, 1.2), (700, 900, 1.0), (640, 700, .9), (580, 520, 1.1)])
    html, css, jn = NOMBRE(p, "SUBE.", 292, 250, "#ffe08a", .05, d - .5)
    js = CAMAT(p, 650, 1250, 1.4, 1.7, 650, 560, 540, 960, 0, None, "power2.in") + TEPJS(p, d) + CASCUP(p, d, .5) + MISTRISEJS(p, d, 620, 1.8, "mr2", 1.5) + PULSE(f".{p}-sg", d, .5, 1.0) + TWJS(p, d, "tw", .1, .7, .2) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 41 · ¿cómo se llamaba tu tierra antes de llamarse como hoy?
def s41():
    p = "s41"; d = DUR[p]
    s = TEP(p, "tepui_alba", 41, (700, 1440, 640, 760), 70, fw=24, sun_xy=(220, 900, 70), palms=((985, 1520, 1.0),)) + scrim(p, 740, 1130, .5, "#2a2440")
    s += (f'<g transform="translate(290,1830)"><rect x="-13" y="-330" width="26" height="330" fill="#5a3a22"/><rect x="-13" y="-330" width="9" height="330" fill="#fff" opacity=".1"/>'
          f'<g class="{p}-pl"><path d="M-190 -360 L130 -360 L200 -310 L130 -260 L-190 -260Z" fill="#9a7440" stroke="#3a2412" stroke-width="7" stroke-linejoin="round"/>'
          f'<path d="M-170 -350 L120 -350" stroke="#fff" stroke-opacity=".2" stroke-width="4"/><text x="-10" y="-290" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="84" fill="#fff3d0" paint-order="stroke" stroke="#3a2412" stroke-width="6">?</text></g></g>')
    html = f'<div id="{p}-t"><span>¿CÓMO SE LLAMABA</span><span class="b">TU TIERRA?</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 100, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#ffe08a; }}'
    js = CAM(p, 1.0, 1.14, 0, -20, 0, -20) + TEPJS(p, d) + SWAY(f".{p}-pl", 2.2, 2.4, "-170 -300") + TIN(f"#{p}-t", .75, round(d - .5, 3)) + PULSE(f".{p}-pl", d, .85, 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 42 · sígueme para la próxima leyenda (tarjeta de marca: el salto que sube)
def s42():
    p = "s42"; d = DUR[p]
    s = TEP(p, "tepui_noche", 42, (540, 1800, 700, 880), 70, fw=26, fade=(.3, .85), palms=((60, 1620, .8), (990, 1600, .9)), far=False, cap=True) + glowc(p, 540, 1560, 540, "#ffd27a", .3, 0, "cg")
    s += MISTRISE(p, d, 4, 420, 700, 1520, 500, (100, 160), 3.0, "mr2", 12, "#bcd2ff", .45)
    s += BADGE(p, 540, 654, .36)
    html = (f'<div id="{p}-top"><span>¿CÓMO SE LLAMABA TU TIERRA?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 52, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + TEPJS(p, d, .6, True, 14, True, True) + CASCUP(p, d, .6) + MISTRISEJS(p, d, 460, 3.0, "mr2", 1.4) + FLK(f".{p}-cg", d, .6, 1.0, .14, 39)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)
