# =========================================================== ESCENAS 25–35 · el grito, los golpes, los celos y el comienzo de la minihistoria
# ---------------------------------------------------------------- 25 · suelta un grito
def s25():
    p = "s25"; d = DUR[p]
    s = LLROAD(p, 25, (170, 540, 74), 1180, ((990, 1.0), (330, .5)), 140) + glowc(p, 540, 1260, 560, "#9fb8ff", .3, 0, "hl")
    t0 = round(max(.2, T(p, 8, 3, -.28)), 3)
    ws, wj = WAVES(p, 540, 1330, t0, 5, 1, "wv", "#dfe9ff", 6, .5, 1.8, 7, .8, 70, 130)
    ws2, wj2 = WAVES(p, 540, 1330, t0 + .08, 5, -1, "wv2", "#dfe9ff", 6, .5, 1.8, 7, .8, 70, 130)
    rf, rj = RED_FLASH(p, t0, .45, .3, "#ffffff")
    s += SY(f"{p}s", p, "front", "monstruo", acol="#e6efff") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "scared", "night")) + ws + ws2 + rf
    js = CAM(p, 1.0, 1.3, 0, 0, 0, 10, "power1.in") + LLJS(p, d) + PLACE(f"{p}s", 540, 2330, 2.8) + SYIDLE(f"{p}s", d, 1.0, 1.4, .02) + MOVE(f"{p}m", 220, 200, 0, d, 2090, 2090, 1.3, 1.3)
    js += GRITO(f"{p}s", t0, d - t0, .13) + PUPILS(f"{p}s", 0, d, .13) + SHAKE(p, t0, 16, 10, .045) + wj + wj2 + rj
    return wrap(p, s, js)

# ---------------------------------------------------------------- 26 · que recorre la sabana
def s26():
    p = "s26"; d = DUR[p]
    s = LLROAD(p, 26, (850, 540, 84), 1180, ((90, 1.0), (1010, 1.1), (360, .5)), 150) + FOGBANK(p, (1260, 1440), .25)
    t0 = round(max(.1, T(p, 8, 5, -.2)), 3)
    ws, wj = WAVES(p, 540, 1215, 0.05, 6, 1, "wv", "#dfe9ff", 5, .4, 2.0, 13, .8, 60, 30)
    ws2, wj2 = WAVES(p, 540, 1215, .1, 6, -1, "wv2", "#dfe9ff", 5, .4, 2.0, 13, .8, 60, 30)
    s += SY(f"{p}s", p, "front", "monstruo", acol="#e6efff") + ws + ws2 + f'<g class="{p}-fk">' + birds(p, 9, 6, 520, 1.1) + '</g>' + f'<g class="{p}-fk2">' + birds(p, 7, 9, 700, .8, "#222c44", "flock2") + '</g>'
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -8) + LLJS(p, d, 3.0) + PLACE(f"{p}s", 540, 1330, .62) + GRITO(f"{p}s", 0, d, .15) + FLOATBOB(f"{p}s", d, 6, 1.4) + wj + wj2
    js += FT(f".{p}-fk", {"x": 120, "y": 0}, {"x": -620, "y": -240, "duration": d, "ease": "power1.in"}, .05) + FT(f".{p}-fk2", {"x": 900, "y": 0}, {"x": 80, "y": -260, "duration": d, "ease": "power1.in"}, .1)
    js += SHAKE(p, .1, 8, 6, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 27 · los golpea hasta dejarlos aterrados
def s27():
    p = "s27"; d = DUR[p]
    s = LLROAD(p, 27, (170, 520, 74), 1180, ((990, 1.0), (330, .5)), 120) + glowc(p, 540, 1100, 520, "#9fb8ff", .26, 0, "hl")
    s += SY(f"{p}s", p, "front", "monstruo", acol="#e6efff") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "front", "scared", "night"))
    slash = "".join(f'<path class="{p}-sl" d="M{x0} 1560 L{x0 + 150} 1790" stroke="#fff" stroke-width="12" stroke-linecap="round" opacity="0"/>' for x0 in (380, 470, 560))
    rf, rj = RED_FLASH(p, .3, .3, .25, "#ffffff")
    s += slash + rf
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 540, 1560, 2.2) + SYIDLE(f"{p}s", d, 1.0, 1.0, .03) + GRITO(f"{p}s", .2, d - .2, .15) + PUPILS(f"{p}s", 0, d, .13)
    js += MOVE(f"{p}m", 540, 540, 0, d, 1860, 1880, 1.25, 1.2) + FT(f"#{p}m", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -12, "duration": 1.0, "ease": "power1.out", "immediateRender": False}, .3) + TALK(f"{p}m", d, 0, .12)
    for k, tt in enumerate((.3, .9, 1.5, 2.1)):
        if tt < d - .3:
            js += SHAKE(p, tt, 14, 5, .04) + SWING(f"#{p}s-aL", 0, -60, .14, tt + .3, tt) + TO(f".{p}-sl", {"opacity": .9, "duration": .05, "stagger": .05}, round(tt, 3)) + TO(f".{p}-sl", {"opacity": 0, "duration": .2}, round(tt + .24, 3))
    js += rj
    return wrap(p, s, js)

# ---------------------------------------------------------------- 28 · a veces, hasta la muerte (el sombrero en el camino vacío)
def s28():
    p = "s28"; d = DUR[p]
    s = LLROAD(p, 28, (860, 560, 84), 1180, ((90, 1.0), (1010, 1.1), (360, .5)), 150) + FOGBANK(p, (1260, 1420, 1620), .3) + glowc(p, 540, 1560, 360, "#9fb8ff", .26, 0, "hl")
    s += MV(f"{p}h", sombrero_paja(0, 0, 1.0, 0)) + SY(f"{p}s", p, "back", acol="#e6efff")
    js = CAM(p, 1.0, 1.28, 0, 0, 0, -60, "power1.inOut") + LLJS(p, d) + MOVE(f"{p}h", 540, 540, 0, .01, 1600, 1600, 1.9, 1.9) + FT(f"#{p}h-sc", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += PLACE(f"{p}s", 540, 1240, .38) + SYIDLE(f"{p}s", d, 2.0, 1.8) + FT(f"#{p}s-mv", {"opacity": .9}, {"opacity": 0, "duration": d - .5, "ease": "power1.in"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 29 · para unos, castiga la infidelidad (las argollas se parten)
def s29():
    p = "s29"; d = DUR[p]
    s = LLROAD(p, 29, (170, 540, 74), 1180, ((990, 1.0), (330, .5)), 120) + DARK(.34, "#02040a") + glowc(p, 540, 1380, 460, "#ffcf6e", .45, 0, "gl")
    s += anillos(540, 1380, 2.5, True, f"{p}-rg")
    tb = round(max(.3, T(p, 9, 4, -.2)), 3)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -20, "power1.in") + LLJS(p, d) + FT(f".{p}-gl", {"opacity": .3}, {"opacity": .75, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += FT(f".{p}-rg-a", {"x": 0, "y": 0, "rotation": 0, "svgOrigin": "48 -46"}, {"x": -26, "y": 18, "rotation": -22, "duration": .5, "ease": "power2.out", "immediateRender": False}, tb)
    js += FT(f".{p}-rg-b", {"x": 0, "y": 0, "rotation": 0, "svgOrigin": "48 -46"}, {"x": 30, "y": 12, "rotation": 24, "duration": .5, "ease": "power2.out", "immediateRender": False}, tb) + SHAKE(p, tb, 10, 5, .045)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 30 · para otros, el recuerdo (el corazón con espinas)
def s30():
    p = "s30"; d = DUR[p]
    s = f'<rect width="1080" height="1920" fill="#040a07"/>' + defs(p, "dark") + GREEN_MIST(p, 540, 1380, 560, .55, 0) + GREEN_MIST(p, 300, 1100, 300, .35, 1) + GREEN_MIST(p, 800, 1620, 320, .35, 2)
    s += espinas(p, 540, 1380, 250, 22, 3, "th") + corazon_roto(f"{p}h", 540, 1380, 1.8, "#7fe05a")
    tb = round(max(.5, T(p, 9, 9, -.1)), 3)
    js = CAM(p, 1.0, 1.18, 0, 0, 0, -16) + FLK(f".{p}-gm", d, .45, .85, .22, 4) + FT(f".{p}-th", {"rotation": -6, "svgOrigin": "0 0"}, {"rotation": 6, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-th", {"opacity": 0}, {"opacity": 1, "duration": .6, "ease": "power2.out", "immediateRender": False}, 0)
    js += FT(f"#{p}h-hl", {"rotation": 0, "x": 0, "svgOrigin": "0 -20"}, {"rotation": -7, "x": -10, "duration": .5, "ease": "power2.out", "immediateRender": False}, tb) + FT(f"#{p}h-hr", {"rotation": 0, "x": 0, "svgOrigin": "0 -20"}, {"rotation": 7, "x": 10, "duration": .5, "ease": "power2.out", "immediateRender": False}, tb) + FT(f"#{p}h-cr", {"opacity": 0}, {"opacity": 1, "duration": .2}, tb) + SHAKE(p, tb, 9, 5, .045)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · lo que pueden hacer los celos (Casilda bajo la luna)
def s31():
    p = "s31"; d = DUR[p]
    s = BG_LLANO(p, 31, 1230, (900, 700, 86), "llano", ((90, 1.0), (1010, 1.1), (440, .5)), 140) + FOGBANK(p, (1320, 1500), .24)
    s += GREEN_MIST(p, 540, 1480, 420, .55, 0) + GREEN_MIST(p, 280, 1620, 300, .4, 1) + GREEN_MIST(p, 820, 1640, 300, .4, 2)
    s += CAS(f"{p}c", p, 540, 1700, 1.5, "back", "calm", "night")
    html, css, jn = NOMBRE(p, "LOS CELOS", 292, 116, "#9fe08a", T(p, 9, 13, -.1), d - .5)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -8) + LLJS(p, d) + PBREATH(f"{p}c", d, 4, .8) + IDLE(f"{p}c", d, 1.4, 2.4) + jn
    js += FT(f".{p}-gm", {"y": 0, "opacity": .55}, {"y": -90, "opacity": .9, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# =============================================================== MINIHISTORIA (luz ámbar)
# ---------------------------------------------------------------- 32 · tarjeta MINIHISTORIA
def s32():
    p = "s32"; d = DUR[p]
    s = BG_AMB(p, 32, (860, 520, 80)) + DARK(.18) + glowc(p, 540, 1300, 420, "#ffcf7a", .5, 1, "gl")
    s += RINGS_SVG(p, 540, 1380, 3, "#ffe0a0", "ring", 3) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LLJS(p, d) + RINGS_JS(p, 540, 1380, .2, 3, .5, 1.6, 6, .5, "ring", 1.8)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "power2.out"}, .15)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .4, "ease": "back.out(1.5)"}, .05) + TO(f"#{p}-title", {"opacity": 0, "duration": .25}, round(d - .3, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · un hombre de un hato de Apure
def s33():
    p = "s33"; d = DUR[p]
    s = BG_AMB(p, 33, (900, 650, 70), ((100, .9), (990, 1.0), (340, .5))) + rancho(p, 560, 1390, 1.25, True)
    s += cow(f"{p}c0", p, 190, 1650, .85, 1, tint="amber") + cow(f"{p}c1", p, 900, 1580, .62, -1, tint="amber") + cow(f"{p}c2", p, 800, 1780, .9, -1, tint="amber") + scrim(p, 740, 1120, .38, "#1a0c06")
    html, css, jn = NOMBRE(p, "HATO DE APURE", 292, 104, "#ffd27a", .1, d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + jn + COW(f"{p}c0", d) + COW(f"{p}c1", d, .7) + COW(f"{p}c2", d, 1.1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 34 · volvía de madrugada (con el farol)
def s34():
    p = "s34"; d = DUR[p]
    s = BG_AMB(p, 34, (140, 640, 70), ((990, 1.0), (330, .5))) + sendero(p, 1250, 540, 540, 22, 1500, "#3a2a1c", "#4a3822", "#8a6a3a") + FOGBANK(p, (1300, 1520), .2)
    hold = f'<g transform="translate(70,-112)"><g id="{p}l">{farol(p, 0, 0, .7, 1, "fa")}</g></g>'
    s += HOMBRE(f"{p}m", p, 140, 1720, 1.55, "side", "calm", "amber", hold=hold)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + WALK(f"{p}m", 140, 560, 0, d, .72, 18, ("aL", "aR"), 6) + SWING(f"#{p}l", -5, 5, .5, d, 0, "0 0") + FLK(f".{p}-fa", d, .7, 1, .13, 2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 35 · de casa de otra mujer
def s35():
    p = "s35"; d = DUR[p]
    s = BG_AMB(p, 35, (900, 640, 70), ((100, .9), (990, 1.0), (340, .5))) + rancho(p, 700, 1480, 1.5, True) + scrim(p, 740, 1120, .36, "#1a0c06")
    s += MUJER_HOGAR(f"{p}w", p, 700, 1480, .66, "front", "calm", "sil") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "calm", "amber", hold=f'<g transform="translate(-70,-112)">{farol(p, 0, 0, .7, 3, "fa")}</g>'))
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + MOVE(f"{p}m", 330, 230, 0, d, 1740, 1740, 1.3, 1.3, "power1.out") + LEGS(f"{p}m", d, .7, 14) + FLK(f".{p}-fa", d, .7, 1, .13, 4)
    js += SWING(f"#{p}w-aR", 0, -24, .55, d, .4) + TALK(f"{p}w", d, 0, .4)
    return wrap(p, s, js)

