# =========================================================== ESCENAS 30–39 · MINIHISTORIA: la niña del frasco
AMB_NU = dict(cols=("#4a2a3a", "#8a4a48", "#f0a868"))
def _CASAS(p, pal, y=1500, lit=True, ks=(0, 1, 2)): return PALAF(p, 150, y - 60, .7, ks[0], lit, pal=pal) + PASAR(p, 300, 780, y - 56, .7) + PALAF(p, 930, y - 50, .74, ks[1], lit, flip=-1, pal=pal) + (PALAF(p, 520, y + 130, 1.05, ks[2], lit, pal=pal, hang=True) if ks[2] is not None else "")
def CUARTO_P(p, amb="#ffb45a"):
    """la casa por dentro: tablas, ventana al lago ({p}-vn: cielo) y piso"""
    s = defs(p, "interior") + f'<rect width="1080" height="1920" fill="#4a2e2c"/>' + "".join(f'<rect x="{q*120}" y="0" width="114" height="1500" fill="{("#573633", "#523230", "#5b3a35")[q % 3]}"/><rect x="{q*120}" y="0" width="5" height="1500" fill="#7a5248" opacity=".5"/>' for q in range(9))
    s += '<path d="M0 1500 L1080 1500 L1080 1920 L0 1920Z" fill="#2e1c1a"/>' + "".join(f'<path d="M{540 + (q - 5)*110} 1500 L{540 + (q - 5)*210} 1920" stroke="#1c100f" stroke-width="6"/>' for q in range(11)) + '<rect x="0" y="1488" width="1080" height="16" fill="#7a5248"/>'
    return s
def VENTANA(p, x, y, w, h, cloud=True):
    g = f'<g><clipPath id="{p}-vc"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#{p}-vc)"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#141a4a"/>' + "".join(f'<circle cx="{x + 30 + (q*97) % (w - 40)}" cy="{y + 20 + (q*61) % (h*.5):.0f}" r="{2 + q % 2}" fill="#fff" opacity=".7"/>' for q in range(14))
    if cloud: g += NUBE(p, x + w*.5, y + h*.86, w*.86, h*.66, 0, 6, .3)
    return g + f'<rect x="{x}" y="{y + h*.84:.0f}" width="{w}" height="{h*.2:.0f}" fill="#2a3272"/></g><path d="M{x} {y} h{w} v{h} h{-w}Z M{x + w/2} {y} v{h}" fill="none" stroke="#2a1816" stroke-width="22"/><path d="M{x - 11} {y - 11} h{w + 22}" stroke="#8a6050" stroke-width="6"/><rect x="{x - 26}" y="{y + h}" width="{w + 52}" height="26" rx="6" fill="#6a4638"/></g>'

# ---------------------------------------------------------------- 30 · tarjeta MINIHISTORIA
def s30():
    p = "s30"; d = DUR[p]
    s = LAGO(p, "cat_ambar", 1330, 30, None, stars_n=50, sun_xy=None) + DARK(.12) + BADGE(p, 540, 480, .34) + _CASAS(p, "cat_ambar", 1560, ks=(0, 1, None)) + PESCA(f"{p}k", p, tint="sil") + CUYOS(p, P_RECT(26, 60, 1020, 1300, 1800, 30, (3, 6)))
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + LAGOJS(p, d) + CUYJS(p, d, amp=20, per=.6) + MOVE(f"{p}k", 500, 580, 0, d, 1740, 1736, .9, .9) + PESJS(f"{p}k", d)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · en un pueblo de casas sobre el agua
def s31():
    p = "s31"; d = DUR[p]
    s = LAGO(p, "cat_ambar", 1210, 31, (690, 1195, 460, 380), .3, None, 50, stars_n=50, **AMB_NU) + scrim(p, 740, 1090, .4, "#2a1010") + _CASAS(p, "cat_ambar", 1470, ks=(2, 3, 0)) + LUCIA(f"{p}n", p, 676, 1504, .62) + PESCA(f"{p}k", p, tint=None)
    js = CAMAT(p, 540, 1300, 1.0, 1.16, 600, 1420, 540, 1300) + LAGOJS(p, d) + DESTELLO(p, 0, [.7], .28, .8, bolt=False) + MOVE(f"{p}k", 150, 260, 0, d, 1810, 1806, .95, .95) + PESJS(f"{p}k", d) + VIVO(f"{p}n", d, 1.4, 1.8, (1.2,)) + FT(f"#{p}n-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .5, "ease": "back.out(1.5)"}, .9)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 32 · una niña guardaba cocuyos en un frasco
def s32():
    p = "s32"; d = DUR[p]
    s = LAGO(p, "cat_ambar", 1190, 32, (250, 1175, 420, 340), .26, None, 40, stars_n=40, **AMB_NU) + scrim(p, 740, 1090, .4, "#2a1010") + MUELLE(p, 1560, h=400) + PALAF(p, 940, 1580, 1.25, 1, True, pal="cat_ambar", refl=False, flip=-1)
    s += LUCIA(f"{p}n", p, 470, 1800, 2.25, state="calm") + FRASCOC(f"{p}f", p, 742, 1800, 1.25, 7, False, 1.0) + CUYOS(p, P_RECT(30, 60, 1020, 1120, 1640, 32, (3, 6.5)))
    s += f'<g class="{p}-uno">{glowc(p, 0, 0, 90, CUYO, .9, 9, "ug")}<circle r="9" fill="{CUYO2}"/></g>'
    js = CAMAT(p, 540, 1360, 1.0, 1.12, 590, 1440, 540, 1360) + LAGOJS(p, d) + CUYJS(p, d, amp=26, per=.6) + FRJS(f"{p}f", d) + VIVO(f"{p}n", d, 1.4, 1.6, (.7, 2.0))
    js += FT(f".{p}-uno", {"x": 240, "y": 1180}, {"x": 470, "y": 1240, "duration": .7, "ease": "sine.inOut"}, 0) + TO(f".{p}-uno", {"x": 690, "y": 1320, "duration": .6, "ease": "sine.inOut"}, .7) + TO(f".{p}-uno", {"x": 742, "y": 1690, "duration": .5, "ease": "sine.in"}, 1.3)
    js += FT(f"#{p}n-aR", {"rotation": -20, "svgOrigin": "0 0"}, {"rotation": -128, "duration": .6, "ease": "power2.out"}, .3) + TO(f"#{p}n-aR", {"rotation": -52, "duration": .5, "ease": "sine.inOut"}, 1.35) + FT(f"#{p}n-head", {"rotation": -6, "svgOrigin": "0 40"}, {"rotation": 9, "duration": 1.4, "ease": "sine.inOut"}, .2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 33 · para no dormir a oscuras (el chinchorro y el frasco)
def s33():
    p = "s33"; d = DUR[p]
    s = CUARTO_P(p) + VENTANA(p, 330, 470, 420, 300) + scrim(p, 780, 1090, .3, "#1a0c0a")
    # la niña acostada: cabeza a la izquierda, manta en el chinchorro
    s += f'<g id="{p}-hm"><path d="M-40 1060 L150 1330 M1120 1060 L930 1330" stroke="#e8d0a8" stroke-width="12"/><path d="M130 1310 Q540 1720 950 1310 Q900 1480 760 1580 Q540 1690 320 1580 Q180 1480 130 1310Z" fill="#a84a3a"/>'
    s += f'<g transform="translate(330,1440) rotate(-62)">{LUCIA(f"{p}n", p, 0, 200, 1.55, state="calm")}</g>'
    s += f'<path d="M130 1310 Q200 1400 330 1480 Q560 1420 800 1420 Q900 1390 950 1310 Q910 1520 760 1610 Q540 1720 320 1610 Q170 1520 130 1310Z" fill="#c8604a"/><path d="M180 1430 Q540 1720 900 1430" stroke="#ffd9a0" stroke-width="9" fill="none" stroke-dasharray="5 18" stroke-linecap="round"/><path d="M230 1500 Q540 1760 850 1500" stroke="#f0b83c" stroke-width="12" fill="none" opacity=".8"/></g>'
    s += '<g><rect x="690" y="1700" width="300" height="24" rx="6" fill="#7a5240"/><rect x="716" y="1724" width="22" height="150" fill="#54362c"/><rect x="942" y="1724" width="22" height="150" fill="#54362c"/></g>' + FRASCOC(f"{p}f", p, 840, 1700, 1.05, 8, True, 1.0) + SOMBRA(p, 760, 1500, 1150, .72, "#0c0608", .5)
    js = CAM(p, 1.0, 1.07, 0, 0, 0, -10) + DESTELLO(p, 0, [.5], .3, .8, ref=False) + FRJS(f"{p}f", d) + FT(f"#{p}-hm", {"rotation": -1.6, "svgOrigin": "540 1000"}, {"rotation": 1.6, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0) + FT(f"#{p}n-eyes", {"scaleY": 1, "transformOrigin": "50% 50%"}, {"scaleY": .07, "duration": .3, "ease": "power1.inOut"}, .75)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · cuando el cielo se apagó
def s34():
    p = "s34"; d = DUR[p]
    s = LAGO(p, "cat_apag", 1210, 34, (560, 1195, 760, 640), .1, None, 40, stars_n=40, cols=("#0a0f26", "#141c40", "#2a3464"), nk=dict(hot=ALTO)) + _CASAS(p, "cat_apag", 1480, ks=(2, 3, 0))
    js = CAM(p, 1.0, 1.07, 0, 0, 0, -10) + LAGOJS(p, d) + FT(f".{p}-nl0", {"opacity": .85}, {"opacity": .02, "duration": .7, "ease": "sine.out"}, T(p, 12, 3, -.1)) + FT(f".{p}-nr0", {"opacity": .5}, {"opacity": 0, "duration": .6, "ease": "sine.out"}, T(p, 12, 3, -.1)) + FT(f".{p}-nu0", {"opacity": .95}, {"opacity": .12, "duration": .8, "ease": "sine.inOut"}, T(p, 12, 4, -.1))
    js += FT(f".{p}-win", {"opacity": 1}, {"opacity": .06, "duration": .3, "ease": "power1.in", "stagger": .1}, T(p, 12, 4, .05))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 35 · su frasco era la única luz
def s35():
    p = "s35"; d = DUR[p]
    s = LAGO(p, "cat_apag", 1210, 34, None, stars_n=50) + _CASAS(p, "cat_apag", 1480, False, ks=(2, 3, None)) + MUELLE(p, 1620, h=340) + LUCIA(f"{p}n", p, 540, 1840, 2.0, state="calm", jar=True) + SOMBRA(p, 540, 1560, 760, .9)
    js = CAMAT(p, 540, 1500, 1.0, 1.2, 540, 1520, 540, 1480) + LAGOJS(p, d) + FRJS(f"{p}nf", d) + VIVO(f"{p}n", d, 1.4, 1.8, (.8, 1.9)) + PULSE(f".{p}-sb", d, .88, .7)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · todos querían verlo (los vecinos se asoman)
def s36():
    p = "s36"; d = DUR[p]
    s = LAGO(p, "cat_apag", 1190, 34, None, stars_n=50) + _CASAS(p, "cat_apag", 1440, False, ks=(2, 3, None)) + MUELLE(p, 1500, h=460)
    s += VECP(f"{p}a", p, 180, 1700, 1.35, 0, face="front", state="surprised") + VECP(f"{p}b", p, 900, 1700, 1.32, 1, face="front", state="surprised", flip=-1) + VECP(f"{p}c", p, 340, 1790, 1.55, 4, face="front", state="surprised") + VECP(f"{p}e", p, 752, 1796, 1.4, 2, face="front", state="surprised", flip=-1)
    s += FRASCOC(f"{p}f", p, 546, 1800, 1.35, 9, True, 1.0) + SOMBRA(p, 546, 1600, 860, .88)
    js = CAMAT(p, 540, 1500, 1.0, 1.14, 546, 1600, 540, 1480) + LAGOJS(p, d) + FRJS(f"{p}f", d) + "".join(VIVO(f"{p}{q}", d, 1.2 + k*.15, 1.0 + k*.2, (.5 + k*.22,)) for k, q in enumerate("abce"))
    js += "".join(FT(f"#{p}{q}-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": r_, "duration": .45, "ease": "back.out(1.4)"}, .15 + k*.1) for k, (q, r_) in enumerate((("a", 9), ("c", 11), ("e", -11), ("b", -9)))) + "".join(FT(f"#{p}{q}-{a}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": r_, "duration": .5, "ease": "back.out(1.4)"}, .3 + k*.12) for k, (q, a, r_) in enumerate((("c", "aR", -58), ("e", "aR", -58))))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · y ella lo abrazaba: «Son míos»
def s37():
    p = "s37"; d = DUR[p]
    s = LAGO(p, "cat_apag", 1190, 34, None, stars_n=50) + _CASAS(p, "cat_apag", 1440, False, ks=(2, 3, None)) + MUELLE(p, 1500, h=460) + VECP(f"{p}a", p, 120, 1700, 1.4, 0, face="front", state="sad") + VECP(f"{p}c", p, 950, 1720, 1.4, 1, face="front", state="sad", flip=-1)
    s += LUCIA(f"{p}n", p, 540, 1850, 2.7, state="angry", jar=True) + SOMBRA(p, 540, 1500, 800, .88)
    html, css, jn = TITLE_ONE(p, "SON MÍOS", 300, 180, "#d6ff8a", T(p, 12, 18, -.1), d - .4)
    js = CAMAT(p, 540, 1480, 1.0, 1.14, 540, 1500, 540, 1460) + LAGOJS(p, d) + FRJS(f"{p}nf", d, .35) + VIVO(f"{p}n", d, 1.4, 1.8, (.6, 2.6)) + VIVO(f"{p}a", d, 1.5, 2.2, (1.2,)) + VIVO(f"{p}c", d, 1.6, 2.0, (1.7,)) + TALK(f"{p}n", d, T(p, 12, 18))
    js += FT(f"#{p}n-body", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -4, "duration": .4, "ease": "back.out(1.6)"}, T(p, 12, 17)) + "".join(FT(f"#{p}{q}-head", {"y": 0}, {"y": 8, "duration": .5, "ease": "sine.inOut"}, T(p, 12, 19, .1)) for q in "ac") + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · hasta que una noche notó… (mira el frasco)
def s38():
    p = "s38"; d = DUR[p]
    s = CUARTO_P(p) + VENTANA(p, 610, 480, 330, 290, False) + LUCIA(f"{p}n", p, 390, 1810, 2.6, state="surprised") + '<g><rect x="620" y="1600" width="380" height="28" rx="6" fill="#7a5240"/><rect x="650" y="1628" width="26" height="260" fill="#54362c"/><rect x="944" y="1628" width="26" height="260" fill="#54362c"/></g>' + FRASCOC(f"{p}f", p, 790, 1600, 1.6, 9, True, .8) + SOMBRA(p, 720, 1450, 900, .9, "#0c0608")
    js = CAMAT(p, 540, 1400, 1.0, 1.15, 640, 1440, 560, 1400) + FRJS(f"{p}f", d, .2, .42) + VIVO(f"{p}n", d, 1.4, 1.6, (.5, 1.3)) + FT(f"#{p}n-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 12, "duration": .5, "ease": "sine.inOut"}, .4) + FT(f"#{p}n-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -70, "duration": .6, "ease": "back.out(1.3)"}, .5) + FT(f".{p}-sb", {"opacity": .85}, {"opacity": 1, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · …que ellos también se estaban apagando
def s39():
    p = "s39"; d = DUR[p]
    s = CUARTO_P(p) + '<rect x="-20" y="1720" width="1120" height="40" fill="#8a6050"/><rect x="-20" y="1760" width="1120" height="200" fill="#4a2e28"/>' + FRASCOC(f"{p}f", p, 560, 1750, 2.6, 9, True, 1.0) + f'<g class="{p}-mi">{MANO_F(316, 1540, 1.45)}</g>' + SOMBRA(p, 540, 1480, 980, .92, "#0a0506")
    js = CAMAT(p, 540, 1380, 1.0, 1.14, 540, 1480) + FT(f".{p}-mi", {"x": -330}, {"x": 0, "duration": .7, "ease": "power2.out"}, .5) + "".join(FT(f"#{p}f", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 1.4, "duration": .09, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 1.35) for _ in (0,))
    js += FT(f".{p}f-ck", {"opacity": .95}, {"opacity": .1, "duration": .6, "ease": "sine.inOut", "stagger": .2}, .35) + FT(f"#{p}f-gl", {"opacity": .95}, {"opacity": .22, "duration": d - .5, "ease": "sine.inOut"}, .3) + FT(f".{p}-sb", {"opacity": .82}, {"opacity": 1, "duration": d - .3, "ease": "sine.inOut"}, .2)
    return wrap(p, s, js)
