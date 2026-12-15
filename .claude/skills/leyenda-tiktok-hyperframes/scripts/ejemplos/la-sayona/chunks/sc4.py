# =========================================================== ESCENAS 36–47 · el samán, el grito, el amanecer y el cierre
def AMBROAD(p, seed, moon=(140, 680, 70), palms=((990, 1.0), (330, .5))):
    """llanura ámbar con el sendero (minihistoria)"""
    return BG_AMB(p, seed, moon, palms) + sendero(p, 1250, 540, 540, 22, 1500, "#3a2a1c", "#4a3822", "#8a6a3a")

# ---------------------------------------------------------------- 36 · bajo un samán, una mujer de blanco
def s36():
    p = "s36"; d = DUR[p]
    s = BG_AMB(p, 36, (900, 640, 70), ((100, .9), (360, .5))) + saman(p, 480, 1500, .95, "#150b07", "#6a3a1a", "sm", 8) + FOGBANK(p, (1380, 1560), .2)
    s += SY(f"{p}s", p, "front", acol="#e6efff")
    hold = f'<g transform="translate(70,-112)"><g id="{p}l">{farol(p, 0, 0, .7, 1, "fa")}</g></g>'
    s += HOMBRE(f"{p}m", p, 1180, 1660, .85, "side", "calm", "amber", flip=-1, hold=hold)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + SWAY(f".{p}-sm", 0.6, d, "0 -440", 0) + PLACE(f"{p}s", 440, 1640, 1.0) + SYIDLE(f"{p}s", d, 2.0, 2.0) + FLOATBOB(f"{p}s", d, 7, 2.0)
    js += WALK(f"{p}m", 1180, 840, 0, d, .66, 16, ("aL", "aR"), 5) + SWING(f"#{p}l", -5, 5, .5, d, 0, "0 0") + FLK(f".{p}-fa", d, .7, 1, .13, 2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · le pidió que la acompañara (la mano extendida)
def s37():
    p = "s37"; d = DUR[p]
    s = AMBROAD(p, 37, (900, 660, 70)) + glowc(p, 640, 1300, 420, "#cfe0ff", .25, 0, "hl")
    s += SY(f"{p}s", p, "front", acol="#e6efff")
    hold = f'<g transform="translate(-70,-112)"><g id="{p}l">{farol(p, 0, 0, .7, 3, "fa")}</g></g>'
    s += MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "calm", "amber", hold=hold))
    te = round(max(.15, T(p, 11, 8, -.2)), 3)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 670, 1700, 1.5) + SYIDLE(f"{p}s", d, 2.0, 2.0) + FLOATBOB(f"{p}s", d, 8, 2.0) + MOVE(f"{p}m", 240, 260, 0, d, 1850, 1850, 1.35, 1.35, "power1.out") + FLK(f".{p}-fa", d, .7, 1, .13, 4)
    js += FT(f"#{p}s-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 78, "duration": .5, "ease": "power2.out", "immediateRender": False}, te) + SWING(f"#{p}s-aL", 78, 68, .6, d, te + .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 38 · él la siguió y el camino se hizo largo
def s38():
    p = "s38"; d = DUR[p]
    s = AMBROAD(p, 38, (870, 620, 76), ((90, 1.0), (1010, 1.1), (360, .5))) + FOGBANK(p, (1280, 1440, 1620), .26)
    hold = f'<g transform="translate(-70,-112)"><g id="{p}l">{farol(p, 0, 0, .7, 3, "fa")}</g></g>'
    s += SY(f"{p}s", p, "back", acol="#e6efff") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "calm", "amber", hold=hold))
    js = CAM(p, 1.3, 1.0, 0, 0, -50, 0, "power1.out") + LLJS(p, d) + MOVE(f"{p}s", 520, 548, 0, d, 1760, 1288, 1.25, .34, "power1.inOut") + SYIDLE(f"{p}s", d, 2.6, 2.0) + FLOATBOB(f"{p}s", d, 8, 1.8)
    js += MOVE(f"{p}m", 640, 578, 0, d, 1840, 1306, 1.25, .3, "power1.inOut") + LEGS(f"{p}m", d, .6, 16) + FLK(f".{p}-fa", d, .7, 1, .13, 5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · cuando ella se volvió
def s39():
    p = "s39"; d = DUR[p]
    s = AMBROAD(p, 39, (150, 660, 72)) + FOGBANK(p, (1300, 1520), .2) + glowc(p, 540, 1330, 440, "#cfe0ff", .22, 0, "hl")
    hold = f'<g transform="translate(-70,-112)"><g id="{p}l">{farol(p, 0, 0, .7, 3, "fa")}</g></g>'
    s += SY(f"{p}b", p, "back", acol="#e6efff") + SY(f"{p}f", p, "front", acol="#e6efff") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "scared", "amber", hold=hold))
    tt = round(max(.5, T(p, 12, 3, -.1)), 3)
    rf, rj = RED_FLASH(p, tt, .35, .22, "#cfe0ff")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}b", 600, 1620, 1.2) + PLACE(f"{p}f", 600, 1620, 1.2) + SYIDLE(f"{p}b", d, 2.0, 2.0) + SYIDLE(f"{p}f", d, 2.0, 2.0) + FLOATBOB(f"{p}b", d, 7, 2.0) + FLOATBOB(f"{p}f", d, 7, 2.0)
    js += FT(f"#{p}f-mv", {"opacity": 0}, {"opacity": 0, "duration": .01}, 0) + TO(f"#{p}f-mv", {"opacity": 1, "duration": .2}, tt) + TO(f"#{p}b-mv", {"opacity": 0, "duration": .2}, tt)
    js += MOVE(f"{p}m", 280, 270, 0, d, 1890, 1890, 1.35, 1.35) + FLK(f".{p}-fa", d, .7, 1, .13, 6) + rj
    return wrap(p, s + rf, js)

# ---------------------------------------------------------------- 40 · el grito partió la noche (el cielo se agrieta)
def s40():
    p = "s40"; d = DUR[p]
    s = AMBROAD(p, 40, (150, 660, 72)) + glowc(p, 540, 1260, 560, "#cfe0ff", .3, 0, "hl")
    t0 = round(max(.12, T(p, 12, 5, -.2)), 3); tc = round(max(.3, T(p, 12, 6, -.15)), 3)
    ws, wj = WAVES(p, 540, 1330, t0, 5, 1, "wv", "#fff3d0", 6, .5, 1.8, 7, .8, 70, 130)
    ws2, wj2 = WAVES(p, 540, 1330, t0 + .08, 5, -1, "wv2", "#fff3d0", 6, .5, 1.8, 7, .8, 70, 130)
    cracks = "".join(f'<path class="{p}-ck" d="{pt}" stroke="#ffffff" stroke-width="{w}" fill="none" stroke-linejoin="miter" stroke-linecap="round" stroke-dasharray="2400" stroke-dashoffset="2400" opacity=".92"/>' for pt, w in (
        ("M540 -20 L498 140 L566 252 L512 396 L588 520 L540 660 L610 800", 7), ("M498 140 L360 190 L300 300 L190 340", 5), ("M588 520 L720 560 L790 680 L900 720", 5), ("M540 660 L430 760 L380 900", 4), ("M566 252 L700 240 L790 150", 4)))
    rf, rj = RED_FLASH(p, tc, .4, .4, "#ffffff")
    s += SY(f"{p}s", p, "front", "monstruo", acol="#e6efff") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "scared", "amber")) + ws + ws2 + cracks + rf
    js = CAM(p, 1.0, 1.3, 0, 0, 0, 10, "power1.in") + LLJS(p, d) + PLACE(f"{p}s", 540, 2330, 2.8) + SYIDLE(f"{p}s", d, 1.0, 1.4, .02) + MOVE(f"{p}m", 220, 200, 0, d, 2090, 2090, 1.3, 1.3)
    js += GRITO(f"{p}s", t0, d - t0, .13) + PUPILS(f"{p}s", 0, d, .13) + SHAKE(p, tc, 18, 10, .045) + wj + wj2 + rj
    js += FT(f".{p}-ck", {"strokeDashoffset": 2400}, {"strokeDashoffset": 0, "duration": .55, "ease": "power2.out", "stagger": .06, "immediateRender": False}, tc)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · al amanecer, lo hallaron en su portón
def s41():
    p = "s41"; d = DUR[p]
    s = BG_LLANO(p, 41, 1230, None, "dawn", ((90, 1.0), (1010, 1.1), (330, .5)), 0, ("#3a4a52", "#161e22"), "#243038", "#8a9ab0", 3, "#f6d9b0", (1260, 1400), sun(p, 540, 1210, 84), "#f6d9b0")
    s += porton(f"{p}g", p, 560, 1580, 1.0) + HOMBRE(f"{p}m", p, 760, 1700, 1.3, "side", "scared", "dawn")
    s += f'<g class="{p}-fk">' + birds(p, 6, 5, 560, 1.0, "#46364a") + '</g>' + scrim(p, 740, 1120, .3, "#1a1018")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + FT(f"#{p}m", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -82, "duration": .01, "ease": "none", "immediateRender": True}, 0) + FT(f".{p}-fk", {"x": 820}, {"x": -700, "y": -40, "duration": d + .6, "ease": "none"}, 0)
    js += FT(f"#{p}m-body", {"y": 0}, {"y": -3, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.2))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · sin voz (el globo vacío)
def s42():
    p = "s42"; d = DUR[p]
    s = BG_LLANO(p, 42, 1230, None, "dawn", ((90, 1.0), (1010, 1.1), (330, .5)), 0, ("#3a4a52", "#161e22"), "#243038", "#8a9ab0", 3, "#f6d9b0", (1260, 1400), sun(p, 860, 1200, 70), "#f6d9b0")
    s += HOMBRE(f"{p}m", p, 480, 1860, 2.6, "front", "scared", "dawn", hat=False) + scrim(p, 740, 1120, .3, "#1a1018")
    gb = globo(690, 640, 330, 190, "…", (-1, 1), 130, "#f4efe6", "#2a2230", f"{p}gb") + f'<path id="{p}-x" d="M610 580 L770 700 M770 580 L610 700" stroke="#c8201a" stroke-width="14" stroke-linecap="round" opacity="0"/>'
    s += f'<g id="{p}-bub">' + gb + '</g>'
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + PBREATH(f"{p}m", d, 5, .6) + TALK(f"{p}m", d, 0, .16) + SHAKE(p, .3, 6, 4, .06)
    js += FT(f"#{p}-bub", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0, "duration": .35, "ease": "back.out(1.6)"}, .1) + FT(f"#{p}-x", {"opacity": 0}, {"opacity": 1, "duration": .15}, .55)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · con las manos arañadas
def s43():
    p = "s43"; d = DUR[p]
    s = BG_LLANO(p, 43, 1230, None, "dawn", ((90, 1.0), (1010, 1.1), (330, .5)), 0, ("#3a4a52", "#161e22"), "#243038", "#8a9ab0", 3, "#f6d9b0", (1260, 1400), sun(p, 200, 1200, 70), "#f6d9b0") + DARK(.3, "#120a10")
    s += manos_ara(f"{p}h", 540, 1280, 2.3, "#b0764f", "#cdbf98")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -12) + LLJS(p, d) + SWING(f"#{p}h-hL", -10, -5, .09, d, 0, "0 0") + SWING(f"#{p}h-hR", 10, 6, .1, d, 0, "0 0")
    js += FT(f".{p}h-sc", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power2.out", "stagger": .08, "immediateRender": False}, .15)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 44 · nunca más salió de noche (la llave gira)
def s44():
    p = "s44"; d = DUR[p]
    s = (f'<defs><linearGradient id="{p}-bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a1210"/><stop offset="1" stop-color="#0a0604"/></linearGradient></defs>'
         f'<rect width="1080" height="1920" fill="url(#{p}-bg)"/>') + "".join(f'<path d="M{k} 0 L{k} 1920" stroke="#000" stroke-opacity=".3" stroke-width="5"/>' for k in range(0, 1080, 110))
    s += defs(p, "interior") + glowc(p, 140, 1000, 520, "#ffb347", .4, 0, "lamp") + glowc(p, 960, 480, 360, "#8aa8ff", .22, 1, "moonb")
    s += f'<rect x="250" y="620" width="580" height="1060" rx="10" fill="#2a1a10"/>'
    for k in range(5): s += f'<rect x="{262 + k * 112}" y="632" width="106" height="1036" fill="{"#5a3a22" if k % 2 else "#68442a"}"/>'
    s += '<rect x="262" y="930" width="556" height="34" fill="#3a2414"/><rect x="262" y="1330" width="556" height="34" fill="#3a2414"/>'
    s += '<circle cx="300" cy="946" r="9" fill="#1a0e08"/><circle cx="300" cy="1346" r="9" fill="#1a0e08"/><circle cx="780" cy="946" r="9" fill="#1a0e08"/><circle cx="780" cy="1346" r="9" fill="#1a0e08"/>'
    s += cerradura(690, 1190, 1.5) + f'<g id="{p}-k"><g transform="translate(690,1176)"><rect x="-8" y="0" width="16" height="118" rx="5" fill="#c9a24a"/><circle cx="0" cy="146" r="46" fill="none" stroke="#c9a24a" stroke-width="18"/><rect x="-28" y="104" width="56" height="10" rx="4" fill="#7a5a1a"/></g></g>'
    tk = round(max(.3, T(p, 13, 16, -.1)), 3)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -20) + FLK(f".{p}-lamp", d, .6, 1, .16, 3) + FT(f"#{p}-k", {"rotation": 0, "svgOrigin": "690 1176"}, {"rotation": -92, "duration": .5, "ease": "power2.inOut", "immediateRender": False}, tk) + SHAKE(p, tk + .5, 9, 4, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 45 · ni volvió a mentirle a su esposa
def s45():
    p = "s45"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#4a2e1c", "#2a1a10", "#1a2448", (780, 560, 220, 300)) + glowc(p, 540, 1380, 560, "#ffb347", .45, 0, "lamp")
    hs, hj = HEARTS(p, 6, 420, 660, 1220, .4, d, 7)
    s += mesita_vela(f"{p}v", p, 540, 1620, 1.2, True) + HOMBRE(f"{p}a", p, 300, 1700, 1.5, "front", "calm", "amber", hat=False) + MUJER_HOGAR(f"{p}b", p, 790, 1700, 1.5, "front", "calm", "amber") + hs
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + FLK(f"#{p}v-fl", d, .75, 1, .13, 4) + FLK(f".{p}-lamp", d, .7, 1, .16, 2) + PBREATH(f"{p}a", d, 4, 1.0) + PBREATH(f"{p}b", d, 4, 1.1) + IDLE(f"{p}a", d, 1.6, 2.4) + IDLE(f"{p}b", d, 1.6, 2.6) + BLINK(f"{p}a", [1.0]) + BLINK(f"{p}b", [1.6]) + hj
    return wrap(p, s, js)

# ---------------------------------------------------------------- 46 · ¿por qué camino vuelves a casa? (la bifurcación)
def s46():
    p = "s46"; d = DUR[p]
    s = BG_LLANO(p, 46, 1180, (140, 780, 80), "llano", ((990, 1.0), (330, .5)), 140) + sendero(p, 1180, 540, 160, 20, 560, cls="snd") + sendero(p, 1180, 540, 920, 20, 560, cls="snd2") + FOGBANK(p, (1260, 1450, 1650), .26)
    s += glowc(p, 540, 1230, 360, "#cfe0ff", .3, 0, "hl") + SY(f"{p}s", p, "front", acol="#e6efff")
    html, css = TITLE2(p, "¿POR QUÉ CAMINO", "VUELVES?", 292, 100, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 540, 1290, .6) + SYIDLE(f"{p}s", d, 2.0, 2.0) + FLOATBOB(f"{p}s", d, 6, 2.0) + TIN(f"#{p}-t", T(p, 14, 2, -.2), d - .55)
    js += FT(f".{p}-hl", {"opacity": .2}, {"opacity": .5, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 47 · sígueme para la próxima leyenda (tarjeta de marca)
def s47():
    p = "s47"; d = DUR[p]
    s = LLROAD(p, 47, (150, 1000, 70), 1250, ((990, 1.0), (330, .5)), 140) + glowc(p, 540, 1480, 420, "#cfe0ff", .25, 0, "hl") + BADGE(p, 540, 654, .36) + RINGS_SVG(p, 540, 1520, 3, "#dfe9ff", "ring", 3)
    s += SY(f"{p}s", p, "front", acol="#e6efff")
    html = (f'<div id="{p}-top"><span>¿POR QUÉ CAMINO VUELVES?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 58, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 540, 1500, .5) + SYIDLE(f"{p}s", d, 2.0, 2.0) + FLOATBOB(f"{p}s", d, 6, 2.0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7)
    js += FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += RINGS_JS(p, 540, 1520, 1.0, 3, .8, 2.4, 6, .5, "ring", 2.0)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)

