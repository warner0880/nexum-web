# =========================================================== ESCENAS 1–12 · la montaña que es una reina, Yaracuy, la princesa y la anaconda
def MR(p, x0=-30, by=1330, sc=.74, **kw): return montana_reina(p, x0, by, sc, **kw)
def MRJS(p, d): return GLOWPULSE(f".{p}-crown", d, .6, 1.0, 1.8) + GLOWPULSE(f".{p}-meye", d, .5, 1.0, 1.2) + FT(f".{p}-mmist", {"x": -40}, {"x": 40, "duration": d, "ease": "sine.inOut"}, 0)
def FLK_BIRDS(p, d, n=5, x0=-340, x1=1500): return FLOCK(p, 0.2, max(3.0, d * .9), n, "flock", x0, x1, 30, .22)
def PRIN(i, p, x, y, s=1.0, face="front", state="calm", tint="selva", flip=1): return princesa(i, p, x, y, s, flip, tint, face, state)

# ---------------------------------------------------------------- 1 · la montaña (gancho)
def s01():
    p = "s01"; d = DUR[p]
    s = BGS(p, "selva", 1, 1180, (210, 780, 70), rays_on=True) + MR(p) + birds(p, 5, 3, 420, .9, "#2a5a3a")
    html, css = TITLE2(p, "LA MONTAÑA", "QUE ES UNA REINA", 292, 118, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.2, 0, -40, 0, -50) + SJS(p, d) + MRJS(p, d) + FLK_BIRDS(p, d) + TIN(f"#{p}-t", .25, d - .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · roca y selva
def s02():
    p = "s02"; d = DUR[p]
    s = BGS(p, "selva", 2, 1180, (800, 420, 80), rays_on=True, ferns=True) + bejucos(p, [180, 380, 640, 880], 160, 7, (260, 560), "#12351c", "vine", "#58b65a")
    s += tronco(60, -40, 1560, 210, "#0f2a16", "#5fa85a", 5, True, mc=("#1f5a2a", "#3a8a44"), mdens=.8) + tronco(1030, -40, 1580, 240, "#0f2a16", "#5fa85a", 6, True, mc=("#1f5a2a", "#3a8a44"), mdens=.8)
    s += rocks(300, 1620, 2.4, "#16301f", "#3f7a52") + rocks(780, 1700, 1.8, "#16301f", "#3f7a52") + LEAVES(p, 10, 120, 960, 500, 1100, 4) + birds(p, 4, 6, 380, .9, "#2a5a3a")
    js = CAM(p, 1.0, 1.28, 0, 0, 0, -30) + SJS(p, d) + SWAY(f".{p}-vine", 2.4, d, "540 0") + LEAFDRIFT(p, d, 600, 80) + FLK_BIRDS(p, d, 4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 3 · una reina (el cerro se vuelve ella)
def s03():
    p = "s03"; d = DUR[p]
    s = BGS(p, "selva", 3, 1180, (540, 640, 90), rays_on=True) + MR(p)
    s += f'<g id="{p}-gh" opacity="0">' + glowc(p, 540, 1220, 520, "#ffe8a0", .55, 0, "gha") + reina(f"{p}q", p, 540, 1960, 2.8, 1, None) + '</g>'
    html, css, jn = NOMBRE(p, "UNA REINA", 292, 150, "#ffe08a", T(p, 0, 15, -.1), d - .55)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + SJS(p, d) + MRJS(p, d) + jn + FT(f"#{p}-gh", {"opacity": 0}, {"opacity": .62, "duration": 1.3, "ease": "sine.inOut"}, round(T(p, 0, 14), 3))
    js += IDLE(f"{p}q", d, 1.2, 3.0) + BLINK(f"{p}q", [T(p, 0, 15) + .6]) + PBREATH(f"{p}q", d, 3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · Yaracuy
def s04():
    p = "s04"; d = DUR[p]
    s = BGS(p, "selva", 4, 1130, (540, 560, 80), rays_on=True, ferns=False, canopy=False) + river(p, 1250, "#2a7a8a", "#7ac8b8", 540, 200, "#fff3c9", "#e8f6e0")
    s += palm_banana(120, 1480, 1.5) + palm_banana(960, 1500, 1.7) + palm_banana(820, 1330, .9) + rancho(p, 260, 1290, .55, True) + MR(p, -30, 1130, .5, crown=True)
    html, css, jn = NOMBRE(p, "YARACUY", 292, 150, "#ffe08a", T(p, 1, 5, -.2), None)
    js = CAM(p, 1.0, 1.16, 0, -20, 0, -20) + SJS(p, d, ferns=False, canopy=False) + SHIM(p) + jn + SWAY(f"#{p}-flock", 0, 1, "0 0") if False else None
    js = CAM(p, 1.0, 1.16, 0, -20, 0, -20) + SJS(p, d, ferns=False, canopy=False) + SHIM(p) + jn + MRJS(p, d)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · nació la hija del cacique
def s05():
    p = "s05"; d = DUR[p]
    s = BGS(p, "selva", 5, 1140, (820, 440, 80), rays_on=True, ferns=False) + rancho(p, 760, 1320, .7, True) + palm_banana(110, 1500, 1.5)
    s += muisca(f"{p}c", p, 360, 1660, 1.5, 1, "selva", "man", "front", "calm", ("#efe6d2", "#a8452f")) + PRIN(f"{p}n", p, 740, 1660, 1.05, "front", "calm")
    s += glowc(p, 740, 1380, 260, "#ffe8a0", .45, 0, "gl")
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -16) + SJS(p, d, ferns=False) + IDLE(f"{p}c", d, 1.2, 3.2) + IDLE(f"{p}n", d, 1.6, 2.6) + BLINK(f"{p}c", [1.2, 3.0]) + BLINK(f"{p}n", [.8, 2.4]) + PBREATH(f"{p}c", d, 3) + PBREATH(f"{p}n", d, 3, 1.0) + GLOWPULSE(f".{p}-gl", d)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 6 · su padre la envió (ella camina hacia el monte)
def s06():
    p = "s06"; d = DUR[p]
    s = BGS(p, "selva", 6, 1160, (800, 500, 80), rays_on=True, canopy=True, ferns=False) + MR(p, 170, 1160, .5) + sendero(p, 1170, 540, 540, 16, 1500, "#6a5a3a", "#8a7648", "#c8b078")
    s += muisca(f"{p}f", p, 170, 1740, 1.3, 1, "selva", "man", "side", "calm", ("#efe6d2", "#a8452f")) + MV(f"{p}g", PRIN(f"{p}g", p, 0, 0, 1.0, "back", "calm"))
    js = CAM(p, 1.0, 1.12, 0, -10, 0, -14) + SJS(p, d, ferns=False) + MOVE(f"{p}g", 600, 548, .2, d, 1790, 1330, 1.5, .55, "power1.inOut") + STEP(f"{p}g", .2, d, .7, 18, ("aL", "aR"), 5)
    js += IDLE(f"{p}f", d, 1.0, 3.0) + PBREATH(f"{p}f", d, 3) + FT(f"#{p}f-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -80, "duration": .6, "ease": "power2.out"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · al monte Sorte
def s07():
    p = "s07"; d = DUR[p]
    s = BGS(p, "selva", 7, 1190, (820, 700, 70), rays_on=True, canopy=False, ferns=False) + MR(p, -30, 1330, .74) + cascada(p, 330, 1180, 1330, 46) + cascada(p, 640, 1170, 1330, 34) + birds(p, 4, 9, 520, .8, "#2a5a3a")
    s += LEAVES(p, 6, 100, 980, 1400, 1800, 6)
    html, css, jn = NOMBRE(p, "MONTE SORTE", 292, 128, "#ffe08a", T(p, 2, 7, -.2), d - .55)
    js = CAM(p, 1.0, 1.26, 0, -90, 0, -80) + SJS(p, d, ferns=False, canopy=False) + MRJS(p, d) + CASC(p, d) + jn + FLK_BIRDS(p, d, 4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · entre ríos y cascadas
def s08():
    p = "s08"; d = DUR[p]
    s = BGS(p, "selva", 8, 1000, (540, 360, 70), canopy=False, ferns=False, mts=True) + rocks(240, 1100, 3.6, "#2a5a3a", "#7ab88a") + rocks(860, 1090, 4.0, "#2a5a3a", "#7ab88a")
    s += cascada(p, 540, 760, 1400, 210, "fall", "#e8f8f4", 110) + river(p, 1400, "#2a7a8a", "#7ac8b8", 540, 120, "#fff3c9", "#e8f6e0") + bejucos(p, [150, 950], 100, 8, (300, 520), "#12351c", "vine", "#58b65a")
    s += PRIN(f"{p}g", p, 250, 1760, .85, "side", "calm") + LEAVES(p, 6, 100, 980, 600, 1200, 8)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, 30) + SJS(p, d, ferns=False, canopy=False) + CASC(p, d, .6) + SHIM(p) + SWAY(f".{p}-vine", 2.4, d, "540 0") + IDLE(f"{p}g", d, 1.4, 2.8) + PBREATH(f"{p}g", d, 3) + LEAFDRIFT(p, d, 500, 60)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · al asomarse al río
def s09():
    p = "s09"; d = DUR[p]
    s = BGS(p, "selva", 9, 1120, (800, 460, 70), canopy=True, ferns=False) + river(p, 1400, "#1f6a74", "#6ab8aa", 420, 160, "#fff3c9", "#e8f6e0")
    s += rocks(930, 1460, 2.2, "#2a5a3a", "#7ab88a") + PRIN(f"{p}g", p, 380, 1500, 1.4, "side", "calm") + RINGS_SVG(p, 540, 1640, 3, "#e8f6e0", "ring", 4)
    js = CAM(p, 1.0, 1.18, 0, 20, 0, -30) + SJS(p, d, ferns=False) + SHIM(p) + RINGS_JS(p, 540, 1640, .4, 3, .6, 2.2, 5, .6, "ring", 2) + IDLE(f"{p}g", d, 1.4, 2.4) + PBREATH(f"{p}g", d, 3) + FT(f"#{p}g-body", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 5, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · una anaconda gigante
def s10():
    p = "s10"; d = DUR[p]
    s = BGS(p, "selva", 10, 1120, (800, 460, 70), canopy=True, ferns=False) + river(p, 1240, "#1f6a74", "#6ab8aa", 420, 140, "#fff3c9", "#e8f6e0")
    s += PRIN(f"{p}g", p, 250, 1480, 1.2, "front", "scared") + anaconda(f"{p}a", p, 980, 1440, .95, -1, "selva", ANA_EMERGE, shadow=False) + RINGS_SVG(p, 700, 1440, 3, "#e8f6e0", "ring", 4)
    html, css, jn = NOMBRE(p, "ANACONDA", 292, 150, "#ffe08a", T(p, 3, 7, -.1), d - .55)
    js = CAM(p, 1.0, 1.22, 0, -60, 0, -20) + SJS(p, d, ferns=False) + SHIM(p) + ANAWAVE(f"{p}a", d) + jn + RINGS_JS(p, 700, 1440, .2, 3, .5, 2.2, 5, .55, "ring", 2)
    js += FT(f"#{p}a-mv", {"y": 0}, {"y": 0, "duration": .01}, 0) if False else ""
    js += IDLE(f"{p}g", d, 2.4, 1.0) + BLINK(f"{p}g", [1.0]) + SHAKE(p, T(p, 3, 7, .2), 8, 4, .05)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · la atrapó
def s11():
    p = "s11"; d = DUR[p]
    bk, fr = anaconda_coils(f"{p}k", p, 540, 1470, 190, 105, 3, 32, head_pos=(300, 1300), head_rot=8, head_s=1.25)
    s = BGS(p, "selva", 11, 1120, (800, 460, 70), canopy=True, ferns=False) + river(p, 1300, "#1f6a74", "#6ab8aa", 420, 140, "#fff3c9", "#e8f6e0")
    s += bk + PRIN(f"{p}g", p, 540, 1770, 1.25, "front", "scared") + fr
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -40) + SJS(p, d, ferns=False) + SHIM(p) + FT(f".{p}k-ring", {"scaleX": 1.0, "svgOrigin": "540 1560"}, {"scaleX": .93, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .45))}, 0)
    js += SHAKE(p, .1, 10, 6, .05) + IDLE(f"{p}g", d, 2.6, .9) + FT(f"#{p}k-tg", {"scaleX": .2, "svgOrigin": "138 8"}, {"scaleX": 1, "duration": .22, "yoyo": True, "repeat": max(1, int(d / .8)), "repeatDelay": .45, "immediateRender": False}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 12 · desde dentro de la serpiente
def s12():
    p = "s12"; d = DUR[p]
    bk, fr = anaconda_coils(f"{p}k", p, 540, 1560, 330, 150, 3, 46, head_pos=(900, 1100), head_rot=8, head_s=1.7)
    s = BGS(p, "selva_noche", 12, 1120, None, moon_xy=None, canopy=True, ferns=False, stars_n=0) + VEIL("#3a6a1a", .22) + glowc(p, 540, 1380, 520, "#b8f08a", .5, 0, "gl")
    s += bk + PRIN(f"{p}g", p, 540, 1930, 2.0, "front", "scared", None) + fr + DARK(.26, "#04140a")
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -50) + SJS(p, d, ferns=False) + GLOWPULSE(f".{p}-gl", d, .45, .9, 1.4) + FT(f".{p}k-ring", {"scaleX": 1.0, "svgOrigin": "540 1700"}, {"scaleX": .95, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .6))}, 0)
    js += IDLE(f"{p}g", d, 1.6, 1.6) + BLINK(f"{p}g", [1.0, 2.4]) + PBREATH(f"{p}g", d, 4, .8)
    return wrap(p, s, js)
