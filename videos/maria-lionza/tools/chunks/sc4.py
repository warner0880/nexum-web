
# =========================================================== ESCENAS 35–47 · el joven junto al río, la mujer de ojos verdes, la hoja verde, cierre
def JV(i, p, x, y, s=1.0, face="side", state="calm", flip=1, tint="amber", bext=True, hold=None):
    """el joven de Nirgua (misma ropa que JOVEN) colocado directamente (sin MV)"""
    return person(i, p, x, y, s, "man", face, state, True, skin="#c98f6a", shirt="#d8d0bc", pants="#4a3a2c", flip=flip, tint=tint, bext=lena_bext() if bext else "", hold=hold)
def VELA_MANO(p): return f'<g transform="translate(50,-100)">{vela(p, 0, 0, .5)}</g>'

# ---------------------------------------------------------------- 35 · perdido, esperó el día junto a un río
def s35():
    p = "s35"; d = DUR[p]
    s = BGS(p, "amber", 35, 1150, None, moon_xy=(830, 640, 48), stars_n=50, canopy=True, ferns=False) + RIVAM(p, 1400, 180) + brasas(p, 12, 35, 520, 760, 1420, 1580)
    s += JV(f"{p}h", p, 320, 1690, 1.3, "side", "calm") + fogata(f"{p}f", p, 660, 1710, .85)
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -20) + SJS(p, d, ferns=False) + SHIM(p) + FLAMES(f"{p}f", d) + FGLOW(p, d, .5, .9, .14, 35) + EMBERS(p, d)
    js += IDLE(f"{p}h", d, 1.4, 3.0) + BLINK(f"{p}h", [1.0, 2.4]) + PBREATH(f"{p}h", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · al otro lado vio a una mujer (lejos, sobre la danta, con un resplandor verde)
def s36():
    p = "s36"; d = DUR[p]
    s = BGS(p, "amber", 36, 1100, None, moon_xy=(260, 600, 46), stars_n=50, canopy=True, ferns=False) + RIVAM(p, 1330, 140)
    s += glowc(p, 760, 1190, 300, ML_EYE, .55, 0, "gl") + danta(f"{p}d", p, 760, 1300, .42, -1, None, reina_rider(f"{p}r", p, 1.0)) + JV(f"{p}h", p, 230, 1800, 1.6, "back", "calm")
    js = CAM(p, 1.0, 1.18, 0, 0, 0, -20) + SJS(p, d, ferns=False) + SHIM(p) + GLOWPULSE(f".{p}-gl", d, .45, .9, 1.0) + DANTAIDLE(f"{p}d", d, 2.0) + IDLE(f"{p}h", d, 1.2, 2.6) + PBREATH(f"{p}h", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · de ojos verdes
def s37():
    p = "s37"; d = DUR[p]
    s = BGS(p, "selva_noche", 37, 1180, None, moon_xy=None, stars_n=0, canopy=True, ferns=True) + DARK(.35, "#020a06") + glowc(p, 540, 730, 520, ML_EYE, .35, 0, "gl") + ojos_ml(p, f"{p}e", 540, 730, 2.0) + LEAVES(p, 8, 100, 980, 400, 1500, 37)
    html, css, jn = NOMBRE(p, "OJOS VERDES", 292, 140, "#ffe08a", T(p, 11, 16, -.15), None)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + SJS(p, d, ferns=True) + GLOWPULSE(f".{p}-gl", d, .5, .9, .9) + LEAFDRIFT(p, d, 500, 60) + jn
    js += FT(f"#{p}e", {"opacity": 0}, {"opacity": 1, "duration": .4, "ease": "sine.out"}, .05)
    for nm, cx in (("L", -62), ("R", 62)): js += FT(f"#{p}e-eyes-{nm}", {"scaleY": 1, "svgOrigin": f"{cx} -2"}, {"scaleY": .08, "duration": .08, "ease": "power1.inOut", "yoyo": True, "repeat": 1, "immediateRender": False}, .95)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · montada en una danta
def s38():
    p = "s38"; d = DUR[p]
    s = BGS(p, "amber", 38, 1180, None, moon_xy=(220, 640, 46), stars_n=50, canopy=True, ferns=False) + RIVAM(p, 1690, 180) + fireflies(p, 10, 38, 1250, 1640)
    s += glowc(p, 560, 1190, 440, ML_EYE, .45, 0, "gl") + danta(f"{p}d", p, 620, 1610, 1.0, -1, None, reina_rider(f"{p}r", p, 1.0))
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -20) + SJS(p, d, ferns=False) + SHIM(p) + FIRE(p, 10) + GLOWPULSE(f".{p}-gl", d, .45, .9, 1.0) + DANTAIDLE(f"{p}d", d, 1.8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · ella echó a andar y él la siguió
def s39():
    p = "s39"; d = DUR[p]
    s = BGS(p, "amber", 39, 1160, None, moon_xy=(850, 620, 46), stars_n=40, canopy=True, ferns=True, ff=10)
    s += tronco(60, -40, 1700, 220, "#150b07", "#8a5a2a", 9, True, mc=("#2a1a0e", "#6a4018"), mdens=.5) + tronco(1010, -40, 1640, 190, "#150b07", "#8a5a2a", 10, True, mc=("#2a1a0e", "#6a4018"), mdens=.5) + glowc(p, 780, 1430, 380, ML_EYE, .4, 0, "gl")
    s += MV(f"{p}d", danta(f"{p}d", p, 0, 0, 1.0, 1, None, reina_rider(f"{p}r", p, 1.0))) + MV(f"{p}h", JOVEN(f"{p}h", p))
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -14) + SJS(p, d, ferns=True) + FIRE(p, 10) + GLOWPULSE(f".{p}-gl", d, .4, .8, 1.0)
    js += MOVE(f"{p}d", 500, 720, 0, d, 1560, 1560, .95, .95) + DANTALEGS(f"{p}d", 0, d) + MOVE(f"{p}h", 90, 260, 0, d, 1730, 1730, 1.25, 1.25) + STEP(f"{p}h", 0, d, .62, 22, ("aL", "aR"), 6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 40 · hasta el amanecer
def s40():
    p = "s40"; d = DUR[p]
    s = BGS(p, "dawn", 40, 1180, (700, 1100, 70), rays_on=True, canopy=True, ferns=False) + MR(p, -30, 1330, .74, col="#1a3a30", rim="#f6d9b0")
    s += MV(f"{p}d", danta(f"{p}d", p, 0, 0, 1.0, 1, "dawn", reina_rider(f"{p}r", p, 1.0))) + MV(f"{p}h", JOVEN(f"{p}h", p, "dawn"))
    s += f'<rect id="{p}-nt" width="1080" height="1920" fill="#050a14" opacity=".55"/>'
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -14) + SJS(p, d, ferns=False) + MRJS(p, d)
    js += FT(f"#{p}-sun", {"y": 140}, {"y": 0, "duration": d, "ease": "power1.out"}, 0) + FT(f"#{p}-nt", {"opacity": .55}, {"opacity": 0, "duration": d * .9, "ease": "sine.out"}, 0)
    js += MOVE(f"{p}d", 480, 640, 0, d, 1560, 1560, .95, .95) + DANTALEGS(f"{p}d", 0, d) + MOVE(f"{p}h", 80, 200, 0, d, 1730, 1730, 1.25, 1.25) + STEP(f"{p}h", 0, d, .62, 22, ("aL", "aR"), 6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · al pie del monte miró atrás
def s41():
    p = "s41"; d = DUR[p]
    s = BGS(p, "dawn", 41, 1160, (760, 820, 76), rays_on=True, canopy=True, ferns=True) + MR(p, -30, 1330, .74, col="#1a3a30", rim="#f6d9b0") + sendero(p, 1230, 700, 300, 14, 1500, "#6a5a3a", "#8a7648", "#c8b078")
    s += JV(f"{p}h", p, 700, 1740, 1.5, "side", "scared", -1, "dawn")
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -20) + SJS(p, d) + MRJS(p, d) + IDLE(f"{p}h", d, 3.0, 1.0) + BLINK(f"{p}h", [.7, 1.6]) + PBREATH(f"{p}h", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · no había nadie (el camino vacío)
def s42():
    p = "s42"; d = DUR[p]
    s = BGS(p, "dawn", 42, 1160, (540, 760, 80), rays_on=True, canopy=True, ferns=True) + sendero(p, 1210, 540, 540, 16, 1600, "#6a5a3a", "#8a7648", "#c8b078") + scrim(p, 230, 540, .4, "#1a2a20") + LEAVES(p, 8, 100, 980, 500, 1500, 42)
    html, css, jn = NOMBRE(p, "NO HABÍA NADIE", 292, 118, "#ffe08a", T(p, 13, 6, .0), d - .45)
    js = CAM(p, 1.0, 1.3, 0, 0, 0, 0) + SJS(p, d) + LEAFDRIFT(p, d, 500, 60) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 43 · una hoja verde en su mano
def s43():
    p = "s43"; d = DUR[p]
    s = defs(p, "selva") + sky(p, "selva") + VEIL("#0f3a1e", .22) + glowc(p, 540, 1300, 760, "#e6f6c0", .45, 0, "bg") + glowc(p, 540, 1380, 320, "#9ff08a", .6, "-lf", "lg")
    s += manos_copa(f"{p}m", p, 540, 1560, 1.5, "#c98f6a", "#8a5a38", 0.01) + hoja_grande(f"{p}lf", 540, 1640, .95, -6, glow=True, p=p) + LEAVES(p, 8, 100, 980, 500, 1500, 43)
    html, css, jn = NOMBRE(p, "UNA HOJA VERDE", 292, 124, "#ffe08a", T(p, 13, 11, -.2), None)
    js = CAM(p, 1.0, 1.22, 0, 0, 0, -40) + jn + GLOWPULSE(f".{p}-lg", d, .5, 1.0, 1.0) + GLOWPULSE(f".{p}-bg", d, .6, 1.0, 2.0) + LEAFDRIFT(p, d, 450, 50, per=3.6)
    js += FT(f"#{p}lf", {"opacity": 0, "scale": .5, "svgOrigin": "0 0"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "back.out(1.6)"}, T(p, 13, 11, -.3)) + FT(f"#{p}lf", {"rotation": -3, "svgOrigin": "0 0"}, {"rotation": 3, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.4)), "immediateRender": False}, round(T(p, 13, 11) + .6, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 44 · desde entonces, cada 12 de octubre sube con una vela
def s44():
    p = "s44"; d = DUR[p]
    pts = [(110, 1570, 1.3), (200, 1530, 1.2), (290, 1480, 1.15), (370, 1440, 1.1), (430, 1390, 1.05), (510, 1360, 1.0), (570, 1310, .95), (630, 1280, .9), (690, 1240, .88), (740, 1200, .85), (780, 1160, .8)]
    s = BGS(p, "amber", 44, 1180, None, moon_xy=(880, 640, 48), stars_n=50, canopy=True, ferns=False) + MR(p, col="#1a0e08", rim="#8a5a2a") + sendero_luces(p, pts)
    s += MV(f"{p}h", JV(f"{p}h", p, 0, 0, 1.0, "side", "calm", 1, "amber", False, VELA_MANO(p)))
    js = CAM(p, 1.0, 1.16, 0, -10, 0, -30) + SJS(p, d, ferns=False) + MRJS(p, d) + MOVE(f"{p}h", 150, 780, .2, d, 1800, 1640, 1.55, 1.25) + STEP(f"{p}h", .2, d, .62, 22, ("aL", "aR"), 6) + BLINK(f"{p}h", [1.2, 2.8, 3.6])
    js += FT(f".{p}-tl", {"opacity": 0}, {"opacity": 1, "duration": .3, "stagger": .2}, .3) + FT(f".{p}-tlg", {"opacity": 0}, {"opacity": .8, "duration": .3, "stagger": .2}, .3) + FLK(f".{p}-tlg", d, .5, .85, .17, 44, 2.5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 45 · no a pedir… a dar las gracias
def s45():
    p = "s45"; d = DUR[p]
    s = BGS(p, "amber", 45, 1180, None, moon_xy=None, stars_n=50, canopy=True, ferns=False) + MR(p, col="#1a0e08", rim="#8a5a2a") + rays(p, 858, 953, 9, "#ffe8a0", .12, 120, 2000) + glowc(p, 858, 960, 680, "#ffe8a0", .6, 0, "mg")
    s += f'<g id="{p}-gh" opacity="0">' + glowc(p, 760, 1250, 520, "#ffe8a0", .5, 1, "gha") + reina(f"{p}q", p, 760, 1960, 2.6, 1, None) + '</g>'
    s += glowc(p, 640, 1740, 320, "#9ff08a", .5, "-lf", "lg") + ofrenda_ml(p, 640, 1840, .9) + hoja_grande(f"{p}lf", 640, 1790, .5, 0, glow=True, p=p) + JV(f"{p}h", p, 330, 1780, 1.7, "back", "calm")
    html, css, jn = NOMBRE(p, "GRACIAS", 292, 150, "#ffe08a", T(p, 14, 16, -.25), None)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + SJS(p, d, ferns=False) + MRJS(p, d) + GLOWPULSE(f".{p}-mg", d, .6, 1.0, .9) + FLK(f".{p}-off", d, .75, 1.1, .12, 45) + GLOWPULSE(f".{p}-lg", d, .5, 1.0, 1.0) + jn
    js += FT(f"#{p}-gh", {"opacity": 0}, {"opacity": .34, "duration": 1.6, "ease": "sine.inOut"}, 1.0) + ARMS(f"{p}q", 62, -62) + IDLE(f"{p}h", d, 1.0, 2.8) + PBREATH(f"{p}h", d, 3) + IDLE(f"{p}q", d, 1.0, 3.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 46 · ¿qué le pedirías a la reina del monte?
def s46():
    p = "s46"; d = DUR[p]
    s = BGS(p, "selva_noche", 46, 1180, None, moon_xy=(910, 760, 44), stars_n=60, canopy=True, ferns=True) + MR(p, col="#06140f", rim="#3a8a6a") + glowc(p, 540, 1300, 560, "#ffe8a0", .5, 0, "au")
    s += reina(f"{p}q", p, 540, 1770, 2.0, 1, None) + LEAVES(p, 8, 100, 980, 600, 1500, 46)
    html, css = TITLE2(p, "¿QUÉ LE PEDIRÍAS", "A LA REINA?", 292, 108, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + SJS(p, d, ferns=True) + MRJS(p, d) + GLOWPULSE(f".{p}-au", d, .6, 1.0, 1.2) + LEAFDRIFT(p, d, 500, 60) + TIN(f"#{p}-t", T(p, 15, 2, .0), d - .5)
    js += ARMS(f"{p}q", 52, -52) + IDLE(f"{p}q", d, 1.0, 2.8) + BLINK(f"{p}q", [.9, 2.2]) + PBREATH(f"{p}q", d, 3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 47 · sígueme para la próxima leyenda (tarjeta de marca: la vela y la hoja)
def s47():
    p = "s47"; d = DUR[p]
    s = BGS(p, "selva_noche", 47, 1180, None, moon_xy=None, stars_n=60, canopy=True, ferns=True) + MR(p, col="#06140f", rim="#3a8a6a") + glowc(p, 540, 1560, 520, "#ffd27a", .5, 0, "cg") + glowc(p, 700, 1760, 260, "#9ff08a", .5, "-lf", "lg")
    s += BADGE(p, 540, 654, .36) + vela(p, 540, 1740, 2.2) + hoja_grande(f"{p}lf", 700, 1780, .55, 20, glow=True, p=p)
    html = (f'<div id="{p}-top"><span>¿QUÉ LE PEDIRÍAS?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 58, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + SJS(p, d, ferns=True) + MRJS(p, d) + FLK(f".{p}-cg", d, .6, 1.0, .14, 47) + GLOWPULSE(f".{p}-lg", d, .5, 1.0, 1.0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += FT(f"#{p}lf", {"y": -1100, "opacity": 0, "rotation": -50, "svgOrigin": "0 0"}, {"y": 0, "opacity": 1, "rotation": 0, "duration": 1.5, "ease": "sine.out"}, .5)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)
