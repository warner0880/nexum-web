
# =========================================================== ESCENAS 13–23 · la promesa, la fusión, «uno solo», María Lionza y la danta
def DANTALEGS(i, t0, t1, per=.9, amp=17, bob=6):
    """danta caminando SIN mover {i}-pos (la traslación la pone MOVE sobre el envoltorio MV): solo patas, lomo y cabeza"""
    n = max(1, int((t1 - t0) / (per / 2)))
    js = ""
    for sel, a in ((f"#{i}-lf", -amp), (f"#{i}-lb2", -amp), (f"#{i}-lb", amp), (f"#{i}-lf2", amp)):
        js += FT(sel, {"rotation": a, "svgOrigin": "0 0"}, {"rotation": -a, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, round(t0, 3))
    js += FT(f"#{i}-body", {"y": 0}, {"y": -bob, "duration": per / 4, "ease": "sine.inOut", "repeat": n * 2, "yoyo": True}, round(t0, 3))
    js += FT(f"#{i}-head", {"rotation": -3, "svgOrigin": "0 0"}, {"rotation": 4, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, round(t0, 3))
    return js

def POLVO(p, cx, cy, n=9, seed=5, groups=4): return "".join(polvo_oro(p, cx, cy, n, seed + k * 3, f"po{k}") for k in range(groups))
def POLVOJS(p, t0, dxs, dy, dur=1.7):
    """el polvo de oro sube hacia (cx+dx, cy+dy): un grupo por dx (para abrir el abanico), con desfase"""
    js = ""
    for k, dx in enumerate(dxs):
        js += FT(f".{p}-po{k}", {"x": 0, "y": 0, "opacity": 0, "scale": .6}, {"x": dx, "y": dy, "opacity": 1, "scale": 1.25, "duration": dur, "ease": "power1.in", "stagger": .12}, round(t0 + k * .06, 3))
        js += TO(f".{p}-po{k}", {"opacity": 0, "duration": .35, "stagger": .12}, round(t0 + dur - .15 + k * .06, 3))
    return js

def PRAYBG(p, seed, dk=.2):
    """fondo de la promesa (s13–s14): selva a la hora dorada, el cerro con corona y un velo verde oscuro (la serpiente la tiene)"""
    return BGS(p, "selva", seed, 1180, (210, 800, 60), canopy=True, ferns=False) + MR(p) + DARK(dk, "#04140a") + glowc(p, 858, 960, 520, "#ffe8a0", .6, 0, "mg")

# ---------------------------------------------------------------- 13 · le prometió a la montaña
def s13():
    p = "s13"; d = DUR[p]
    bk, fr = anaconda_coils(f"{p}k", p, 540, 1560, 250, 100, 3, 36, head_pos=(900, 1380), head_rot=-10, head_s=1.2)
    s = PRAYBG(p, 13) + bk + PRIN(f"{p}g", p, 540, 1880, 1.15, "back", "calm") + fr
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -30) + SJS(p, d, ferns=False) + MRJS(p, d) + GLOWPULSE(f".{p}-mg", d, .5, 1.0, .9)
    js += FT(f"#{p}g-aL", {"rotation": 30, "svgOrigin": "0 0"}, {"rotation": 150, "duration": .8, "ease": "power2.out"}, .08) + FT(f"#{p}g-aR", {"rotation": -30, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .8, "ease": "power2.out"}, .08)
    js += FT(f".{p}k-ring", {"scaleX": 1.0, "svgOrigin": "540 1700"}, {"scaleX": .95, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0) + PBREATH(f"{p}g", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 14 · se fundiría con ella
def s14():
    p = "s14"; d = DUR[p]
    bk, fr = anaconda_coils(f"{p}k", p, 540, 1560, 250, 100, 3, 36, head_pos=(900, 1380), head_rot=-10, head_s=1.2)
    s = PRAYBG(p, 13, .16) + glowc(p, 540, 1560, 460, "#ffd45a", .0, 0, "pg") + f'<g id="{p}-kb">{bk}</g>' + PRIN(f"{p}g", p, 540, 1880, 1.15, "back", "calm") + f'<g id="{p}-kf">{fr}</g>' + POLVO(p, 540, 1520)
    js = CAM(p, 1.14, 1.3, -10, 0, -30, -60) + SJS(p, d, ferns=False) + MRJS(p, d) + GLOWPULSE(f".{p}-mg", d, .6, 1.0, .8)
    js += ARMS(f"{p}g", 150, -150) + FT(f"#{p}-kb", {"opacity": 1}, {"opacity": 0, "duration": 1.0, "ease": "power1.in"}, .5) + FT(f"#{p}-kf", {"opacity": 1}, {"opacity": 0, "duration": 1.0, "ease": "power1.in"}, .5)
    js += FT(f".{p}-pg", {"opacity": 0}, {"opacity": .95, "duration": 1.3, "ease": "sine.inOut"}, .6) + FT(f"#{p}g-pos", {"opacity": 1}, {"opacity": .0, "duration": 1.5, "ease": "power1.inOut"}, 1.3)
    js += POLVOJS(p, .8, (200, 270, 330, 390), -570, 1.5) + PBREATH(f"{p}g", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · la montaña aceptó
def s15():
    p = "s15"; d = DUR[p]
    s = BGS(p, "selva", 15, 1180, (210, 800, 60), canopy=True, ferns=False) + MR(p) + rays(p, 858, 953, 11, "#fff3c9", .3, 150, 2300) + glowc(p, 858, 953, 760, "#fff6c8", .0, 0, "bst")
    s += river(p, 1560, "#1f6a74", "#6ab8aa", 420, 160, "#fff3c9", "#e8f6e0") + MV(f"{p}a", anaconda(f"{p}a", p, 0, 0, .9, 1, "selva", ANA_SWIM, shadow=False))
    s += f'<rect id="{p}-fl" width="1080" height="1920" fill="#fffbe0" opacity="0"/>'
    ta = T(p, 5, 2, -.05)
    js = CAM(p, 1.0, 1.22, 0, -30, 0, -40) + SJS(p, d, ferns=False) + MRJS(p, d) + SHIM(p) + ANAWAVE(f"{p}a", d, 12, .9) + MOVE(f"{p}a", 300, 1950, .2, d, 1700, 1650, .8, .65, "power1.in")
    js += FT(f".{p}-rays", {"opacity": 0, "rotation": -6, "svgOrigin": "858 953"}, {"opacity": 1, "rotation": 6, "duration": 1.3, "ease": "power2.out"}, ta) + FT(f".{p}-bst", {"opacity": 0}, {"opacity": .9, "duration": .5, "ease": "power2.out"}, ta)
    js += FT(f"#{p}-fl", {"opacity": 0}, {"opacity": .85, "duration": .1, "ease": "power2.out"}, ta) + TO(f"#{p}-fl", {"opacity": 0, "duration": .7, "ease": "power1.in"}, round(ta + .1, 3)) + SHAKE(p, ta, 12, 8, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · desde entonces, uno solo (arco del sol y fantasma de la reina sobre el cerro)
def s16():
    p = "s16"; d = DUR[p]
    s = BGS(p, "selva", 16, 1180, (150, 900, 64), canopy=True, ferns=False) + MR(p)
    s += f'<g id="{p}-gh" opacity="0">' + glowc(p, 540, 1220, 520, "#ffe8a0", .55, 0, "gha") + reina(f"{p}q", p, 540, 1960, 2.8, 1, None) + '</g>'
    s += f'<rect id="{p}-nt" width="1080" height="1920" fill="#0a1a38" opacity="0"/><rect id="{p}-wm" width="1080" height="1920" fill="#ff8a30" opacity="0"/>'
    html, css, jn = NOMBRE(p, "UNO SOLO", 292, 150, "#ffe08a", T(p, 5, 11, -.2), d - .55)
    tg = T(p, 5, 10, -.1)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + SJS(p, d, ferns=False) + MRJS(p, d) + jn
    js += FT(f"#{p}-sun", {"x": 0, "y": 0}, {"x": 390, "y": -420, "duration": d * .5, "ease": "sine.out"}, 0) + FT(f"#{p}-sun", {"x": 390, "y": -420}, {"x": 780, "y": 0, "duration": d * .5, "ease": "sine.in", "immediateRender": False}, round(d * .5, 3))
    js += FT(f"#{p}-wm", {"opacity": 0}, {"opacity": .22, "duration": d * .3, "ease": "sine.inOut"}, round(d * .55, 3)) + FT(f"#{p}-nt", {"opacity": 0}, {"opacity": .35, "duration": d * .25, "ease": "sine.inOut"}, round(d * .75, 3))
    js += FT(f"#{p}-gh", {"opacity": 0}, {"opacity": .62, "duration": 1.3, "ease": "sine.inOut"}, round(tg, 3)) + IDLE(f"{p}q", d, 1.2, 3.0) + BLINK(f"{p}q", [tg + .9]) + PBREATH(f"{p}q", d, 3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 17 · con los años (noche que gira: estrellas y luna)
def s17():
    p = "s17"; d = DUR[p]
    s = BGS(p, "selva_noche", 17, 1180, None, moon_xy=(200, 700, 54), stars_n=80, canopy=True, ferns=False) + MR(p, col="#06140f", rim="#3a8a6a") + fireflies(p, 12, 17, 1250, 1700)
    s += f'<rect id="{p}-dw" width="1080" height="1920" fill="#ffb060" opacity="0"/>'
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + SJS(p, d, ferns=False) + MRJS(p, d) + FIRE(p, 12)
    js += FT(f".{p}-star", {"rotation": 0, "svgOrigin": "540 1000"}, {"rotation": 38, "duration": d, "ease": "none"}, 0)
    js += FT(f"#{p}-moon", {"x": 0, "y": 40}, {"x": 700, "y": -70, "duration": d, "ease": "sine.inOut"}, 0) + FT(f"#{p}-dw", {"opacity": 0}, {"opacity": .2, "duration": 1.0, "ease": "sine.in"}, round(d - 1.0, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · María Lionza
def s18():
    p = "s18"; d = DUR[p]
    s = BGS(p, "selva", 18, 1100, (880, 700, 70), rays_on=True, canopy=True, ferns=True) + scrim(p, 230, 520, .3, "#0a2a14")
    s += glowc(p, 540, 1250, 560, "#ffe8a0", .6, 0, "au") + reina(f"{p}q", p, 540, 1750, 2.0, 1, None) + LEAVES(p, 10, 100, 980, 500, 1500, 18)
    html, css, jn = NOMBRE(p, "MARÍA LIONZA", 292, 124, "#ffe08a", T(p, 6, 10, -.1), d - .55)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + SJS(p, d) + jn + GLOWPULSE(f".{p}-au", d, .6, 1.0, 1.2) + LEAFDRIFT(p, d, 520, 70)
    js += IDLE(f"{p}q", d, 1.2, 2.8) + BLINK(f"{p}q", [.7, 1.6]) + PBREATH(f"{p}q", d, 3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 19 · la reina de la naturaleza (con el venado)
def s19():
    p = "s19"; d = DUR[p]
    s = BGS(p, "selva", 19, 1140, (800, 520, 70), rays_on=True, canopy=True, ferns=True) + scrim(p, 230, 560, .3, "#0a2a14") + birds(p, 5, 19, 640, .9, "#2a5a3a")
    s += glowc(p, 400, 1330, 420, "#ffe8a0", .5, 0, "au") + reina(f"{p}q", p, 400, 1660, 1.55, 1, None) + venado(f"{p}v", p, 800, 1660, .85, -1, "selva") + LEAVES(p, 8, 100, 980, 600, 1500, 19)
    html, css = TITLE2(p, "LA REINA", "DE LA NATURALEZA", 292, 100, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + SJS(p, d) + FLK_BIRDS(p, d, 5) + GLOWPULSE(f".{p}-au", d, .6, 1.0, 1.2) + TIN(f"#{p}-t", T(p, 6, 12, .1), d - .55)
    js += IDLE(f"{p}q", d, 1.0, 2.6) + BLINK(f"{p}q", [.9, 1.9]) + PBREATH(f"{p}q", d, 3) + FT(f"#{p}v-head", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 6, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.1))}, 0) + FT(f"#{p}v-tail", {"rotation": -8, "svgOrigin": "0 0"}, {"rotation": 10, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0) + LEAFDRIFT(p, d, 500, 60)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · guardiana de los ríos
def s20():
    p = "s20"; d = DUR[p]
    s = BGS(p, "selva", 20, 1000, (540, 360, 70), canopy=False, ferns=False, mts=True) + rocks(220, 1100, 3.4, "#2a5a3a", "#7ab88a") + rocks(880, 1090, 3.8, "#2a5a3a", "#7ab88a")
    s += cascada(p, 540, 760, 1400, 210, "fall", "#e8f8f4", 110) + river(p, 1400, "#2a7a8a", "#7ac8b8", 540, 120, "#fff3c9", "#e8f6e0") + bejucos(p, [150, 950], 100, 8, (300, 520), "#12351c", "vine", "#58b65a")
    s += glowc(p, 540, 1360, 480, "#ffe8a0", .5, 0, "au") + reina(f"{p}q", p, 540, 1720, 1.7, 1, None) + LEAVES(p, 6, 100, 980, 600, 1200, 20)
    js = CAM(p, 1.0, 1.18, 0, 0, 0, 30) + SJS(p, d, ferns=False, canopy=False) + CASC(p, d, .6) + SHIM(p) + SWAY(f".{p}-vine", 2.4, d, "540 0") + GLOWPULSE(f".{p}-au", d, .6, 1.0, 1.0) + LEAFDRIFT(p, d, 500, 60)
    js += FT(f"#{p}q-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 70, "duration": .8, "ease": "power2.out"}, .1) + FT(f"#{p}q-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -70, "duration": .8, "ease": "power2.out"}, .1) + IDLE(f"{p}q", d, 1.0, 2.4) + BLINK(f"{p}q", [.9]) + PBREATH(f"{p}q", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · quien se pierde en el monte (hombre con farol y luces verdes que lo guían)
def s21():
    p = "s21"; d = DUR[p]
    lights = [(690, 1450, 100), (770, 1380, 90), (840, 1320, 80), (900, 1270, 72), (950, 1230, 64)]
    s = BGS(p, "selva_noche", 21, 1150, None, moon_xy=None, stars_n=0, canopy=True, ferns=True, ff=10)
    s += tronco(60, -40, 1700, 220, "#04120c", "#2f6a4a", 7, True, mc=("#0f3a22", "#2a7a44"), mdens=.7) + tronco(1010, -40, 1640, 190, "#04120c", "#2f6a4a", 8, True, mc=("#0f3a22", "#2a7a44"), mdens=.7)
    s += "".join(glowc(p, x, y, r, ML_EYE, .75, 0, "gl") for x, y, r in lights)
    s += person(f"{p}h", p, 330, 1710, 1.4, "man", "front", "scared", True, tint="bosque", hold=farol(p, 56, -106, .75, 0, "fa", True))
    js = CAM(p, 1.0, 1.18, 0, -20, 0, -30) + SJS(p, d, ferns=True) + FIRE(p, 10) + FLK(f".{p}-fa", d, .75, 1.0, .12, 21)
    js += FT(f".{p}-gl", {"opacity": .2}, {"opacity": 1, "duration": .5, "ease": "sine.inOut", "stagger": .22, "yoyo": True, "repeat": max(1, int(d / .5))}, 0)
    js += IDLE(f"{p}h", d, 2.4, 1.2) + BLINK(f"{p}h", [.8, 1.8]) + PBREATH(f"{p}h", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · montada en una danta
def s22():
    p = "s22"; d = DUR[p]
    s = BGS(p, "selva", 22, 1130, (800, 480, 70), rays_on=True, canopy=True, ferns=False) + MR(p, 380, 1130, .45, crown=True) + sendero(p, 1170, 540, 540, 16, 1500, "#6a5a3a", "#8a7648", "#c8b078")
    s += MV(f"{p}d", danta(f"{p}d", p, 0, 0, 1.0, 1, "selva", reina_rider(f"{p}r", p, 1.0))) + LEAVES(p, 6, 100, 980, 700, 1400, 22)
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -14) + SJS(p, d, ferns=False) + MRJS(p, d)
    js += MOVE(f"{p}d", 230, 500, .1, d, 1700, 1700, 1.1, 1.1) + DANTALEGS(f"{p}d", .1, d) + DANTAIDLE(f"{p}d", d, 1.8)
    js += GLOWPULSE(f".{p}-crown", d, .6, 1.0, 1.4) + LEAFDRIFT(p, d, 450, 60)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 23 · con la mirada puesta en su monte
def s23():
    p = "s23"; d = DUR[p]
    s = BGS(p, "dusk", 23, 1200, (700, 760, 80), rays_on=True, canopy=False, ferns=False) + MR(p, -110, 1300, .6, col="#2a1c30", rim="#f2b08a") + VEIL("#ff7a3a", .1)
    s += glowc(p, 700, 1300, 360, "#ffd88a", .5, 0, "au") + danta(f"{p}d", p, 690, 1690, 1.06, -1, "dusk", reina_rider(f"{p}r", p, 1.0)) + LEAVES(p, 6, 100, 980, 700, 1400, 23, "lv", ("#f2b08a", "#e8a03a", "#c97a6a"))
    js = CAM(p, 1.0, 1.2, 0, -30, 0, -10) + SJS(p, d, ferns=False, canopy=False) + MRJS(p, d) + DANTAIDLE(f"{p}d", d, 2.0) + GLOWPULSE(f".{p}-au", d, .6, 1.0, 1.2) + GLOWPULSE(f".{p}-crown", d, .6, 1.0, 1.4) + LEAFDRIFT(p, d, 400, 50)
    return wrap(p, s, js)
