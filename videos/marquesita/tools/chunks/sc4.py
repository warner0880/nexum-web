# =========================================================== ESCENAS 32-40 · el rebaño invisible, el oro, el amanecer, el comején, el cierre
def PESM(i, p, face="front", state="calm", tint="amber"):
    """el pescador de la minihistoria dentro de un MV (a escala 1,0; la escala la pone MOVE)"""
    return MV(i, PES(i, p, 0, 0, 1.0, face, state, tint, True))

# ---------------------------------------------------------------- 32 · …rodeada por un rebaño invisible (los ojos y cuernos aparecen en la oscuridad alrededor de la canoa)
def s32():
    p = "s32"; d = DUR[p]
    s = CIE(p, 32, (830, 580, 96), 830, pal="amber") + fireflies(p, 8, 32, 1100, 1750)
    s += rebano_fantasma(p, 540, 1380, 440, 150, 11, 4, "gh", part="far")
    s += MV("cn", canoe("cn", p, 0, 0, 1.0, 1, "amber", True, True, True, True, look="front"))
    s += rebano_fantasma(p, 540, 1380, 440, 150, 11, 4, "gh", part="near")
    html, css, tj = NOMBRE(p, "REBAÑO INVISIBLE", 300, 112, "#ffd27a", T(p, 11, 19, -.15), d - .6)
    tm = T(p, 11, 16, -.2)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -14) + FOG(p, 100) + SHIM(p) + FIRE(p, 8) + tj
    js += MOVE("cn", 540, 540, 0, d, 1400, 1400, 1.25, 1.25, "none") + FT("#cn", {"rotation": -1.2, "svgOrigin": "0 0"}, {"rotation": 1.2, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / 1.2)}, 0)
    js += FT(f".{p}-gh", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": .55, "stagger": .18, "ease": "power2.out", "immediateRender": False}, round(tm, 3))
    js += PULSE(f".{p}-ghe", d, .55, .45) + FT("#cnl-lamp", {"opacity": .7}, {"opacity": 1, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .2)}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · y en el fondo brilló el oro (desde el fondo se ve el casco de la canoa y el oro que brilla)
def s33():
    p = "s33"; d = DUR[p]
    s = agua_fondo(p, True, 33, 1590) + glowc(p, 540, 1400, 640, "#ffcf6e", .65, 1, "gl")
    s += f'<g class="{p}-hull"><path d="M60 -40 L1020 -40 L1020 150 Q900 250 540 270 Q180 250 60 150Z" fill="#150c06"/><path d="M60 150 Q180 250 540 270 Q900 250 1020 150" stroke="#8f6038" stroke-width="7" fill="none"/><circle cx="540" cy="260" r="200" fill="url(#{p}-lamp)" opacity=".7"/></g>'
    s += coin_pile(p, 540, 1600, 3.0, 60, 33) + chest(p, 190, 1590, 1.6) + idol(p, 900, 1600, 2.2)
    s += "".join(sparkle(p, x, y, z, "spk") for x, y, z in ((380, 1330, 1.6), (700, 1280, 1.9), (540, 1180, 1.3), (190, 1330, 1.2), (900, 1300, 1.5), (630, 1450, 1.1)))
    s += burbujas(p, 8, 80, 1000, 1000, 1500, 33, "bb")
    html, css, tj = NOMBRE(p, "EL ORO", 300, 140, "#ffcf6e", T(p, 12, 6, -.35), d - .6)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -16) + UWJS(p, d) + BURB(p, d) + tj + PULSE(f".{p}-gl", d, .5, .7)
    js += FT(f".{p}-spk", {"opacity": 0, "scale": .2}, {"opacity": 1, "scale": 1.3, "duration": .35, "stagger": .22, "ease": "back.out(2)", "yoyo": True, "repeat": 3}, .15)
    js += FT(f".{p}-hull", {"y": 0}, {"y": -14, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 34 · llenó el bolsillo con las dos manos (el pescador se llena los bolsillos de oro)
def s34():
    p = "s34"; d = DUR[p]
    s = CIE(p, 34, (820, 560, 96), 820, pal="amber") + glowc(p, 540, 1500, 560, "#ffcf6e", .45, 1, "gl") + '<rect y="1690" width="1080" height="240" fill="#2a190d"/><path d="M0 1690 L1080 1690" stroke="#8f6038" stroke-width="10"/>'
    s += "".join(f'<path d="M0 {y} L1080 {y}" stroke="#1a0e06" stroke-opacity=".5" stroke-width="4"/>' for y in (1760, 1830, 1895))
    s += coin_pile(p, 150, 1760, 1.3, 26, 41) + coin_pile(p, 930, 1770, 1.2, 24, 42) + PESM("pq", p, "front", "surprised")
    cn = [(190, 1690, 520, 1620), (900, 1700, 580, 1620), (150, 1670, 500, 1580), (940, 1680, 600, 1590), (210, 1700, 530, 1640), (880, 1690, 560, 1630)]
    s += "".join(f'<g class="{p}-m{k}">{moneda(x0, y0, 1.1)}</g>' for k, (x0, y0, x1, y1) in enumerate(cn))
    html, css, tj = NOMBRE(p, "LLENÓ SUS BOLSILLOS", 300, 100, "#ffcf6e", .4, d - .6)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FOG(p, 90) + tj + PULSE(f".{p}-gl", d, .55, .5)
    js += MOVE("pq", 540, 540, 0, d, 1790, 1790, 1.9, 1.9, "none") + BLINK("pq", [1.0, 2.3]) + PBREATH("pq", d, 5, .7) + TALK("pq", d, 0, .2)
    js += SWING("#pq-aL", -6, 26, .36, d, 0, "0 0") + SWING("#pq-aR", 6, -26, .36, d, .18, "0 0")
    for k, (x0, y0, x1, y1) in enumerate(cn):
        js += FT(f".{p}-m{k}", {"x": 0, "y": 0, "opacity": 0}, {"x": x1 - x0, "y": y1 - y0 - 160, "opacity": 1, "duration": .35, "ease": "power2.out"}, round(.3 + k * .38, 3))
        js += TO(f".{p}-m{k}", {"y": y1 - y0, "opacity": 0, "duration": .22, "ease": "power2.in"}, round(.3 + k * .38 + .35, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · al amanecer, la corriente lo dejó… (amanece en la ciénaga; la canoa vacía va a la deriva)
def s35():
    p = "s35"; d = DUR[p]
    s = BG_CIENAGA(p, None, 1000, 35, "dawn", None, 0, True, True, (1000, 1160), True, False, (540, 1000, 86)) + glowc(p, 540, 1020, 620, "#ffd9a0", .5, 1, "sg")
    s += MV("cn", canoe("cn", p, 0, 0, 1.0, 1, "dawn", False, False, False, True)) + fireflies(p, 5, 35, 1100, 1750)
    html, css, tj = NOMBRE(p, "AL AMANECER", 300, 124, "#fff0c8", .35, d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FOG(p, 120) + PAR(p, "far", -14, 14) + FIRE(p, 5) + tj
    js += FT(f"#{p}-sun", {"y": 90}, {"y": 0, "duration": d, "ease": "power1.out"}, 0) + PULSE(f".{p}-sg", d, .6, 1.0)
    js += MOVE("cn", 700, 520, 0, d, 1420, 1450, 1.35, 1.35, "sine.inOut") + FT("#cn", {"rotation": -2.5, "svgOrigin": "0 0"}, {"rotation": 2.5, "duration": 1.5, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / 1.5)}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 36 · …la corriente lo dejó en la orilla (el pescador yace en la orilla de barro)
def s36():
    p = "s36"; d = DUR[p]
    s = BG_CIENAGA(p, None, 1000, 36, "dawn", None, 0, False, True, (1000, 1160), True, False, (800, 1000, 84)) + glowc(p, 800, 1020, 560, "#ffd9a0", .5, 1, "sg")
    s += ORILLA(p, 1420, "#2c2a1c", "#55503a", 36)
    s += f'<g transform="translate(860,1650) rotate(-90) scale(1.9)">' + PES("pl", p, 0, 0, 1.0, "front", "calm", "dawn", True) + '</g>'
    s += "".join(f'<ellipse class="{p}-lp" cx="{x}" cy="{y}" rx="{rx}" ry="16" fill="#e8f4ee" opacity="0"/>' for x, y, rx in ((190, 1440, 230), (620, 1430, 280), (940, 1440, 210)))
    html, css, tj = NOMBRE(p, "LA ORILLA", 300, 124, "#fff0c8", .35, d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 100) + PAR(p, "far", -12, 12) + tj + PULSE(f".{p}-sg", d, .6, 1.0)
    js += FT(f".{p}-lp", {"opacity": 0, "scaleX": .6, "svgOrigin": "540 1440"}, {"opacity": .45, "scaleX": 1.1, "duration": .9, "stagger": .3, "ease": "sine.out", "yoyo": True, "repeat": 2, "immediateRender": False}, 0)
    js += FT(f"#{p}-sun", {"y": 40}, {"y": 0, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 37 · metió la mano al bolsillo… (primer plano: la mano entra en el bolsillo abultado)
def s37():
    p = "s37"; d = DUR[p]
    s = defs(p, "dawn") + f'<rect width="1080" height="1920" fill="#2a2a1c"/>' + ORILLA(p, 560, "#3a3826", "#55503a", 37)
    s += (f'<path d="M80 760 Q300 690 540 700 Q780 690 1000 760 L1040 1040 L40 1040Z" fill="#a89f84"/><path d="M80 760 Q300 690 540 700 Q780 690 1000 760" stroke="#cfc6b0" stroke-width="8" fill="none"/><path d="M60 940 Q300 990 540 960 Q780 990 1020 940 L1040 1040 L40 1040Z" fill="#5a4a36" opacity=".55"/>'
          f'<path d="M180 800 Q220 900 200 1030 M440 740 Q470 880 450 1030 M760 740 Q740 880 780 1030 M900 800 Q880 900 920 1030" stroke="#a89f88" stroke-width="6" fill="none" opacity=".6"/>')
    s += (f'<rect x="20" y="1010" width="1040" height="76" fill="#4a3320"/><rect x="20" y="1010" width="1040" height="14" fill="#6a4a30"/><rect x="470" y="1004" width="140" height="88" rx="10" fill="#d8a82a"/><rect x="494" y="1026" width="92" height="44" rx="6" fill="#4a3320"/>'
          f'<path d="M20 1086 L1060 1086 L1100 1940 L-20 1940Z" fill="#3b3029"/><path d="M540 1086 L540 1940" stroke="#241c17" stroke-width="6"/><path d="M60 1100 Q40 1500 20 1900 M1020 1100 Q1040 1500 1060 1900" stroke="#4a3d33" stroke-width="5" fill="none" opacity=".6"/>')
    MH = mano_arriba(0, 0, 1.25, 1, "#b07a55", "#7a4e32").replace("#cfc8b8", "#a89f84")
    s += f'<g id="{p}-hand"><g transform="translate(760,0) rotate(172)"><path d="M-62 120 L-74 330 L74 330 L62 120Z" fill="#a89f84"/><path d="M-62 120 L-74 330" stroke="#8a8068" stroke-width="5"/>{MH}</g></g>'
    s += (f'<g class="{p}-pk"><path d="M610 1110 Q760 1080 920 1120 L930 1480 Q780 1540 600 1480Z" fill="#4a3d33"/><path d="M610 1110 Q760 1080 920 1120" stroke="#17110d" stroke-width="9" fill="none"/>'
          f'<path d="M626 1130 Q770 1100 906 1138 L914 1466 Q780 1518 616 1466Z" stroke="#7a6a58" stroke-width="3" fill="none" stroke-dasharray="10 9"/></g>'
          f'<g class="{p}-bg"><ellipse cx="700" cy="1380" rx="44" ry="26" fill="#d8a82a" opacity=".0"/></g>')
    html, css, tj = NOMBRE(p, "EL BOLSILLO", 300, 124, "#fff0c8", .35, d - .6)
    js = CAM(p, 1.0, 1.16, 0, -30, 0, -30, "power1.inOut") + tj
    js += FT(f"#{p}-hand", {"y": 760}, {"y": 1060, "duration": d - .35, "ease": "power2.inOut"}, 0)
    js += FT(f".{p}-pk", {"scaleY": 1, "svgOrigin": "760 1110"}, {"scaleY": 1.05, "duration": .35, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · …y sacó un puñado de comején (el oro de la mano se vuelve comején)
def s38():
    p = "s38"; d = DUR[p]
    s = (f'<defs><linearGradient id="{p}-bk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6a4a3a"/><stop offset=".6" stop-color="#2a1e18"/><stop offset="1" stop-color="#120c08"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#{p}-bk)"/>'
         + glowc(p, 540, 1100, 620, "#ffd9a0", .35, 1, "sg") + f'<g id="{p}-hd">' + mano_arriba(540, 1740, 2.1, 1, "#b07a55", "#7a4e32") + '</g>')
    s += f'<g class="{p}-mn">' + "".join(moneda(x, y, 1.6, r) for x, y, r in ((470, 1430, 10), (590, 1450, -14), (530, 1360, 30), (430, 1520, -20), (640, 1520, 18))) + '</g>'
    s += "".join(f'<g class="{p}-hz{k}">' + comejenes(p, 540, 1430, 14, 38 + k, f"cj{k}", 130, 2.3) + '</g>' for k in range(3))
    html, css, tj = NOMBRE(p, "COMEJÉN", 300, 150, "#ffcf6e", T(p, 13, 17, -.15), d - .55)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -14) + tj + PULSE(f".{p}-sg", d, .6, .8)
    js += FT(f".{p}-mn", {"opacity": 1, "scale": 1, "svgOrigin": "540 1440"}, {"opacity": 0, "scale": .6, "duration": .5, "ease": "power2.in", "immediateRender": False}, .55)
    for k, (dx, dy) in enumerate(((-330, -470), (260, -560), (40, -690))):
        js += FT(f".{p}-cj{k}", {"opacity": 0, "x": 0, "y": 0}, {"opacity": 1, "x": 0, "y": 0, "duration": .25, "stagger": .03}, round(.5 + k * .08, 3))
        js += FT(f".{p}-hz{k}", {"x": 0, "y": 0}, {"x": dx, "y": dy, "duration": d - .9, "ease": "power1.out"}, round(.9 + k * .1, 3))
    js += FT(f"#{p}-hd", {"rotation": -2, "svgOrigin": "540 1740"}, {"rotation": 2, "duration": .12, "ease": "sine.inOut", "yoyo": True, "repeat": 9}, .9)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 39 · y tú… ¿qué darías por no morir nunca? (el reloj de arena se vacía en la noche)
def s39():
    p = "s39"; d = DUR[p]
    s = DARKBG(p, 39, (540, 1250), "#ffe08a", .1) + glowc(p, 540, 1380, 560, "#ffd27a", .5, 1, "gl") + reloj_arena("rl", p, 540, 1660, 2.1, level=.95) + coin_pile(p, 190, 1670, 1.3, 20, 39) + coin_pile(p, 890, 1670, 1.2, 18, 40)
    s += comejenes(p, 380, 1700, 7, 8, "cj", 60, 1.5) + comejenes(p, 720, 1700, 7, 9, "cj", 60, 1.5) + fireflies(p, 10, 39, 800, 1500)
    html, css = TITLE2(p, "¿QUÉ DARÍAS", "POR NO MORIR?", 292, 104, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FIRE(p, 10) + TIN(f"#{p}-t", T(p, 14, 2, -.2), d - .6) + PULSE("#rl-gl", d, .5, .9)
    js += FT("#rl-top", {"scaleY": 1, "svgOrigin": "0 -176"}, {"scaleY": .1, "duration": d, "ease": "none"}, 0) + FT("#rl-bot", {"scaleY": .2, "svgOrigin": "0 -26"}, {"scaleY": 1, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-cj", {"x": -20}, {"x": 40, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.2))}, 0) + PULSE(f".{p}-gl", d, .4, 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 40 · cierre: «Sígueme para la próxima leyenda» (insignia, el último grano del reloj y el comején que pasa)
def s40():
    p = "s40"; d = DUR[p]
    s = CIE(p, 40, (880, 580, 90), 880) + fireflies(p, 6, 40, 1100, 1750) + BADGE(p, 540, 654, .36)
    s += glowc(p, 540, 1560, 420, "#ffd27a", .5, 1, "gl") + reloj_arena("rl", p, 540, 1800, 1.05, level=.22) + comejenes(p, 60, 1870, 9, 40, "cj", 110, 1.3)
    s += RINGS_SVG(p, 540, 1800, 3, "#ffe7a8", "ring", 3)
    html = (f'<div id="{p}-top"><span>¿QUÉ DARÍAS POR NO MORIR?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Colombia</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 62, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:38px; font-weight:400; letter-spacing:.24em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FOG(p) + SHIM(p) + FIRE(p, 6)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7)
    js += FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += FT("#rl-top", {"scaleY": 1, "svgOrigin": "0 -176"}, {"scaleY": .02, "duration": 4.6, "ease": "none"}, 0.4) + FT("#rl-bot", {"scaleY": .5, "svgOrigin": "0 -26"}, {"scaleY": 1, "duration": 4.6, "ease": "none"}, 0.4)
    js += FT("#rl-gl", {"opacity": 1}, {"opacity": .15, "duration": 1.0, "ease": "power1.in"}, 5.0) + FT(f".{p}-gl", {"opacity": .5}, {"opacity": .1, "duration": 1.0, "ease": "power1.in"}, 5.0)
    js += FT(f".{p}-cj", {"x": 0, "opacity": 0}, {"x": 1100, "opacity": 1, "duration": 5.6, "ease": "none", "stagger": .12}, 1.0)
    js += RINGS_JS(p, 540, 1800, 5.0, 3, .5, 1.8, 7, .5, "ring", 2.2)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)
