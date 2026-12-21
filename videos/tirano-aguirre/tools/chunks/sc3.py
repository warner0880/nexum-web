# =========================================================== ESCENAS 29–40 · la minihistoria del capataz de Lara (luz ámbar): el grito a la luz y la voz «Yo también mandaba»
def _LZ(p, x, y, s, helm=False, eyes=False, glow_r=240, tail=True):
    """luz fría del fuego fatuo dentro de un MV (id {p}f): se mueve con MOVE/PLACE"""
    return MV(f"{p}f", fuego_fatuo(f"{p}f", p, 0, 0, 1.0, helm=helm, eyes=eyes, glow_r=glow_r, tail=tail))

# ---------------------------------------------------------------- 29 · tarjeta MINIHISTORIA (ámbar)
def s29():
    p = "s29"; d = DUR[p]
    s = BG_AMB(p, 29, (890, 600, 64)) + glowc(p, 540, 1300, 560, "#ffb347", .3, 1, "gl")
    s += BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LLJS(p, d) + FIRE(p, 10, d, 50) + FLK(f".{p}-gl", d, .6, 1.0, .14, 29)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · un capataz de una hacienda de Lara
def s30():
    p = "s30"; d = DUR[p]
    s = BG_AMB(p, 30, (170, 620, 64)) + scrim(p, 780, 1120, .3, "#1a0e06")
    s += finca(f"{p}h", p, 720, 1272, 1.05, True) + glowc(p, 720, 1150, 330, "#ffcf7a", .3, 2, "gl")
    s += MV(f"{p}c", CAPATAZ(f"{p}c", p, 0, 0, 1.0, "front", "calm", "amber"))
    html, css, jn = NOMBRE(p, "HACIENDA DE LARA", 292, 104, "#ffd27a", .12, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + FIRE(p, 10, d, 50) + FLK(f".{p}-gl", d, .6, 1.0, .14, 5) + jn
    js += MOVE(f"{p}c", 250, 360, 0, d, 1780, 1780, 1.55, 1.55) + LEGS(f"{p}c", d, .62, 12, 0, bob=5) + BLINK(f"{p}c", [.7, 1.6])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · trataba a sus peones a gritos
def s31():
    p = "s31"; d = DUR[p]
    s = BG_AMB(p, 31, (900, 640, 62)) + scrim(p, 780, 1120, .35, "#1a0e06")
    s += MV(f"{p}c", CAPATAZ(f"{p}c", p, 0, 0, 1.0, "side", "angry", "amber"))
    for k in range(2):
        s += MV(f"{p}p{k}", PAISANO(f"{p}p{k}", p, 0, 0, 1.0, face="back", state="calm", tint="amber", hold=f'<g transform="translate(-44,-40) rotate(34)">{machete(0, 0, .5)}</g>'))
    ws, wj = WAVES(p, 420, 1250, .3, 4, 1, "wv", "#ffd9a0", 6, .42, 1.6, 8, .6, 55, 60)
    html, css, jn = NOMBRE(p, "A GRITOS", 292, 124, "#ff9a6a", .2, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 10) + LLJS(p, d) + FIRE(p, 10, d, 50) + jn + wj
    js += PLACE(f"{p}c", 250, 1780, 1.6) + PBREATH(f"{p}c", d, 6, .5) + FT(f"#{p}c-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -26, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .3)}, 0)
    for k, (x, sc) in enumerate(((640, 1.3), (850, 1.35))):
        js += PLACE(f"{p}p{k}", x, 1760, sc) + PBREATH(f"{p}p{k}", d, 9, .6 + k * .08) + SWING(f"#{p}p{k}-aR", 8, -40, .6 + k * .08, d, 0, "0 0")
    return wrap(p, s + ws, js, html, css)

# ---------------------------------------------------------------- 32 · «Aquí mando yo», decía (primer plano, rostro bajo la franja de subtítulos)
def s32():
    p = "s32"; d = DUR[p]
    s = BG_AMB(p, 32, (900, 600, 60)) + finca(f"{p}h", p, 860, 1262, .5, True) + glowc(p, 540, 1480, 520, "#ffb347", .26, 1, "gl") + scrim(p, 780, 1120, .35, "#1a0e06")
    s += MV(f"{p}c", CAPATAZ(f"{p}c", p, 0, 0, 1.0, "front", "angry", "amber", whip=False, hext=SHOUT_MOUTH))
    html, css, jn = NOMBRE(p, "AQUÍ MANDO YO", 292, 118, "#ff8a6a", .15, d - .45)
    ws, wj = WAVES(p, 540, 1340, .4, 5, 1, "wv", "#ffd9a0", 7, .45, 2.0, 9, .6, 360, 60); ws2, wj2 = WAVES(p, 540, 1340, .4, 5, -1, "wv2", "#ffd9a0", 7, .45, 2.0, 9, .6, 360, 60)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + LLJS(p, d) + FIRE(p, 10, d, 50) + FLK(f".{p}-gl", d, .6, 1.0, .14, 6) + jn + wj + wj2
    js += PLACE(f"{p}c", 540, 2060, 2.3) + BLINK(f"{p}c", [1.0, 2.0]) + TALK(f"{p}c", d, .1, .2) + PBREATH(f"{p}c", d, 5, .5)
    return wrap(p, s + ws + ws2, js, html, css)

# ---------------------------------------------------------------- 33 · una noche, volviendo solo (de espaldas por el camino)
def s33():
    p = "s33"; d = DUR[p]
    s = BG_RC(p, 33, (860, 600, 70))
    s += MV(f"{p}c", CAPATAZ(f"{p}c", p, 0, 0, 1.0, "back", "calm", "amber"))
    js = CAM(p, 1.0, 1.1, 0, -10, 0, 10) + LLJS(p, d) + FIRE(p, 10, d, 50)
    js += MOVE(f"{p}c", 690, 560, 0, d, 1770, 1630, 1.65, 1.25) + LEGS(f"{p}c", d, .64, 16, 0, bob=6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · vio una luz en el llano (lejos, sobre el camino)
def s34():
    p = "s34"; d = DUR[p]
    s = BG_RC(p, 34, (200, 640, 70)) + LUZ_SUELO(p, 620, 1236, 90, 14, "#9fd0ff", .3, "fz")
    s += _LZ(p, 620, 1190, .28) + MV(f"{p}c", CAPATAZ(f"{p}c", p, 0, 0, 1.0, "back", "calm", "amber"))
    js = CAM(p, 1.0, 1.14, 0, -30, 0, 20) + LLJS(p, d) + FIRE(p, 10, d, 50)
    js += PLACE(f"{p}c", 330, 1750, 1.65) + PBREATH(f"{p}c", d, 4, .9) + FT(f"#{p}c-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 6, "duration": .5, "ease": "sine.inOut", "immediateRender": False}, .3)
    js += MOVE(f"{p}f", 620, 620, 0, d, 1190, 1190, .28, .3, "none") + FFJS(f"{p}f", d, .7, 3)
    js += FT(f"#{p}f-mv", {"opacity": 0}, {"opacity": 1, "duration": .5, "immediateRender": False}, round(T(p, 10, 4, -.15), 3)) + FT(f".{p}-fz", {"opacity": 0}, {"opacity": 1, "duration": .5, "immediateRender": False}, round(T(p, 10, 4, -.15), 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 35 · y le gritó (primer plano: respira hondo y abre la boca; el resplandor frío a su derecha)
def s35():
    p = "s35"; d = DUR[p]
    s = BG_AMB(p, 35, (150, 600, 60)) + glowc(p, 880, 1400, 460, "#9fd0ff", .28, 3, "gf") + scrim(p, 780, 1120, .4, "#1a0e06")
    s += MV(f"{p}c", CAPATAZ(f"{p}c", p, 0, 0, 1.0, "front", "angry", "amber", whip=False, hext=SHOUT_MOUTH))
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -30) + LLJS(p, d) + FIRE(p, 10, d, 50) + FLK(f".{p}-gf", d, .6, 1.0, .14, 7)
    js += PLACE(f"{p}c", 500, 2100, 2.4) + PBREATH(f"{p}c", d, 10, .8) + BLINK(f"{p}c", [.5])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · «¡Quítate, que aquí mando yo!» (de espaldas, el puño en alto; los gritos cruzan el llano)
def s36():
    p = "s36"; d = DUR[p]; tg = T(p, 10, 13, -.05)
    s = BG_RC(p, 36, (200, 640, 70)) + LUZ_SUELO(p, 620, 1236, 100, 16, "#9fd0ff", .3, "fz")
    s += _LZ(p, 620, 1190, .34) + MV(f"{p}c", CAPATAZ(f"{p}c", p, 0, 0, 1.0, "back", "angry", "amber"))
    ws, wj = WAVES(p, 430, 1290, tg, 5, 1, "wv", "#ffd9a0", 7, .4, 1.8, 7, .7, 44, 50)
    html, css, jn = NOMBRE(p, "¡QUÍTATE!", 292, 150, "#ff8a6a", .1, d - .45)
    js = CAM(p, 1.0, 1.1, 0, -20, 0, 10) + LLJS(p, d) + FIRE(p, 10, d, 50) + jn + wj
    js += PLACE(f"{p}c", 330, 1750, 1.65) + PBREATH(f"{p}c", d, 5, .5) + FT(f"#{p}c-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -152, "duration": .3, "ease": "power2.out", "immediateRender": False}, round(tg - .1, 3))
    js += MOVE(f"{p}f", 620, 620, 0, d, 1190, 1190, .34, .36, "none") + FFJS(f"{p}f", d, .7, 4) + FLK(f".{p}-fz", d, .6, 1.0, .14, 3)
    return wrap(p, s + ws, js, html, css)

# ---------------------------------------------------------------- 37 · la luz no se quitó (quieta, fría, indiferente)
def s37():
    p = "s37"; d = DUR[p]
    s = BG_RC(p, 37, (860, 600, 70)) + LUZ_SUELO(p, 620, 1240, 120, 18, "#9fd0ff", .34, "fz")
    s += _LZ(p, 620, 1190, .46) + MV(f"{p}c", CAPATAZ(f"{p}c", p, 0, 0, 1.0, "back", "calm", "amber"))
    html, css, jn = NOMBRE(p, "NO SE QUITÓ", 292, 126, "#bfe0ff", .3, d - .5)
    js = CAM(p, 1.0, 1.12, -10, -30, 0, 10) + LLJS(p, d) + FIRE(p, 10, d, 50) + jn
    js += PLACE(f"{p}c", 300, 1760, 1.45) + PBREATH(f"{p}c", d, 4, .8) + MOVE(f"{p}f", 620, 620, 0, d, 1190, 1190, .46, .5, "none") + FFJS(f"{p}f", d, .8, 5) + FLK(f".{p}-fz", d, .7, 1.0, .1, 4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · se acercó (la luz salta hacia él: sacudida y destello frío)
def s38():
    p = "s38"; d = DUR[p]; ta = .35
    s = BG_RC(p, 38, (200, 640, 70)) + LUZ_SUELO(p, 540, 1500, 220, 36, "#9fd0ff", .3, "fz")
    s += _LZ(p, 620, 1190, .5, glow_r=300) + MV(f"{p}c", CAPATAZ(f"{p}c", p, 0, 0, 1.0, "back", "scared", "amber")) + f'<rect id="{p}-fl" width="1080" height="1920" fill="#cfe8ff" opacity="0"/>'
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 10) + LLJS(p, d) + FIRE(p, 10, d, 50) + FFJS(f"{p}f", d, .5, 6) + FLK(f".{p}-fz", d, .5, 1.0, .12, 4)
    js += MOVE(f"{p}f", 620, 540, ta, round(ta + .6, 3), 1190, 1420, .5, 1.35, "power3.in") + MOVE(f"{p}f", 540, 540, round(ta + .6, 3), d, 1420, 1420, 1.35, 1.45, "none", False)
    js += PLACE(f"{p}c", 330, 1750, 1.65) + MOVE(f"{p}c", 330, 250, round(ta + .5, 3), d, 1750, 1750, 1.65, 1.65, "power2.out", False)
    js += TO(f"#{p}-fl", {"opacity": .34, "duration": .06}, round(ta + .6, 3)) + TO(f"#{p}-fl", {"opacity": 0, "duration": .4, "ease": "power2.out"}, round(ta + .66, 3)) + SHAKE(p, ta + .6, 14, 6, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · y una voz que no era la suya le susurró (rostro asustado; la voz llega desde la luz)
def s39():
    p = "s39"; d = DUR[p]; tv = T(p, 11, 16, -.2)
    s = BG_AMB(p, 39, (150, 580, 60)) + glowc(p, 1040, 1300, 440, "#9fd0ff", .34, 3, "gf") + scrim(p, 780, 1120, .4, "#1a0e06")
    vs, vj = VOZ(p, 980, 1330, .3, 4, -1, "vz", "#bfe0ff", .6, 55, .55, 1.8, 6)
    s += MV(f"{p}c", CAPATAZ(f"{p}c", p, 0, 0, 1.0, "front", "scared", "amber", whip=False)) + vs
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + LLJS(p, d) + FIRE(p, 10, d, 50) + FLK(f".{p}-gf", d, .5, 1.0, .12, 8) + vj
    js += PLACE(f"{p}c", 470, 2100, 2.4) + PBREATH(f"{p}c", d, 8, .6) + BLINK(f"{p}c", [.9, 2.2])
    js += FT(f"#{p}c-head", {"x": -3}, {"x": 3, "duration": .07, "yoyo": True, "repeat": int((d - .3) / .07), "ease": "none", "immediateRender": False}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 40 · «Yo también mandaba» (la luz con el morrión y los ojos rojos, gigante)
def s40():
    p = "s40"; d = DUR[p]; ty = T(p, 11, 17, -.05)
    s = BG_RC(p, 40, (150, 780, 60)) + scrim(p, 740, 1130, .5, "#02040a") + glowc(p, 540, 1350, 460, "#9fd0ff", .3, 4, "gh")
    s += LUZ_SUELO(p, 540, 1560, 300, 44, "#9fd0ff", .34, "fz") + _LZ(p, 540, 1330, 1.5, helm=True, eyes=True, glow_r=330) + MV(f"{p}c", CAPATAZ(f"{p}c", p, 0, 0, 1.0, "back", "scared", "amber"))
    vs, vj = VOZ(p, 540, 1260, ty, 4, 1, "vz", "#ffd0c0", .5, 70, .45, 1.8, 6); vs2, vj2 = VOZ(p, 540, 1260, ty, 4, -1, "vz2", "#ffd0c0", .5, 70, .45, 1.8, 6)
    html, css = TITLE2(p, "YO TAMBIÉN", "MANDABA", 292, 126, "#f6f1de", "#ff6a5a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + FIRE(p, 10, d, 50) + vj + vj2 + FLK(f".{p}-gh", d, .5, 1.0, .12, 5) + FLK(f".{p}-fz", d, .5, 1.0, .12, 4) + TIN(f"#{p}-t", .2, d - .2)
    js += MOVE(f"{p}f", 540, 540, 0, d, 1330, 1300, 1.5, 1.65, "none") + FFJS(f"{p}f", d, .6, 7) + PLACE(f"{p}c", 210, 1780, 1.25) + PBREATH(f"{p}c", d, 4, .7)
    js += FT(f"#{p}f-helm", {"opacity": 0}, {"opacity": 1, "duration": .4, "ease": "power1.in", "immediateRender": False}, round(ty - .3, 3)) + FT(f"#{p}f-eyes", {"opacity": 0}, {"opacity": .9, "duration": .4, "ease": "power1.in", "immediateRender": False}, round(ty - .3, 3))
    return wrap(p, s + vs + vs2, js, html, css)
