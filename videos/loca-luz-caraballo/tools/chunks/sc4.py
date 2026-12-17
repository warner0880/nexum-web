# =========================================================== ESCENAS 34–44 · «¿Ha visto a mis hijos?», «¿alguien lo espera?», el amanecer, la ruana tibia y el cierre
MADRE = lambda i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw: PAISANA(i, p, x, y, s, face, state, tint, flip, old=True, **kw)

# ---------------------------------------------------------------- 34 · «¿Ha visto a mis hijos?» (la anciana, de frente, en la niebla)
def s34():
    p = "s34"; d = DUR[p]
    s = BGP(p, "night", 34, 1180, (180, 720, 66), fogs=(1150, 1290), fog_op=.4)
    s += ARRIERO(f"{p}a", p, 150, 1900, 1.5, "back", "scared", "night") + HAZE(p, 1050, 1940, .4) + LOCA(f"{p}b", p, 700, 1830, 1.7, "front", "sad", "night") + NIEBLAS(p, 3, 13, 1200, 1750, .28)
    gs, gj = GLOBOTXT(p, "gl", "¿HA VISTO A MIS HIJOS?", 620, 520, T(p, 12, 15, -.1), None, 52)
    ta = T(p, 12, 15, 0)
    js = CAM(p, 1.0, 1.12, 0, -20, 0, 20) + BGPJS(p, d) + NIEBLASJS(p, d) + PERS(f"{p}b", d, 1.6, 2.6, (1.0,), 3) + PERS(f"{p}a", d, 1.0, 3.0, (), 3) + LLAMAR(f"{p}b", ta, d - ta, .36) + gj
    return wrap(p, s + gs, js)

# ---------------------------------------------------------------- 35 · «No, señora.» Ella lo miró largo (dos planos; zoom lento al rostro)
def s35():
    p = "s35"; d = DUR[p]
    s = BGP(p, "night", 35, 1180, (900, 700, 66), fogs=(1150, 1290), fog_op=.4)
    s += ARRIERO(f"{p}a", p, 280, 1800, 1.5, "side", "scared", "night") + LOCA(f"{p}b", p, 790, 1800, 1.5, "front", "sad", "night", flip=1) + HAZE(p, 1100, 1940, .38)
    g1, j1 = GLOBOTXT(p, "ga", "NO, SEÑORA", 300, 560, T(p, 13, 0, 0), T(p, 13, 1, .55), 56)
    js = CAMAT(p, 700, 1450, 1.0, 1.34, 780, 1420) + BGPJS(p, d) + PERS(f"{p}a", d, 1.0, 3.0, (), 3) + PERS(f"{p}b", d, 1.2, 3.4, (2.4,), 2) + TALK(f"{p}a", T(p, 13, 1, .5), T(p, 13, 0, 0)) + j1
    return wrap(p, s + g1, js)

# ---------------------------------------------------------------- 36 · «¿Y a usted… alguien lo espera?» (primer plano de la anciana)
def s36():
    p = "s36"; d = DUR[p]
    s = BGP(p, "night", 36, 1180, None, stars_n=70, fogs=(1150, 1290), fog_op=.45) + HAZE(p, 1000, 1940, .45)
    s += LOCA(f"{p}b", p, 540, 1900, 2.35, "front", "sad", "night") + glowc(p, 540, 1300, 360, "#cfd8ee", .22, 2, "ag")
    g1, j1 = GLOBOTXT(p, "ga", "¿Y A USTED…?", 540, 520, T(p, 13, 6, -.05), T(p, 13, 9, -.3), 58)
    g2, j2 = GLOBOTXT(p, "gb", "¿ALGUIEN LO ESPERA?", 540, 520, T(p, 13, 9, -.05), None, 54)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 10) + BGPJS(p, d) + PERS(f"{p}b", d, 1.2, 3.4, (1.4,), 2) + LLAMAR(f"{p}b", T(p, 13, 6, 0), d - T(p, 13, 6, 0), .42) + j1 + j2
    return wrap(p, s + g1 + g2, js)

# ---------------------------------------------------------------- 37 · «Mi madre.» (la visión cálida de su madre)
def s37():
    p = "s37"; d = DUR[p]
    s = BGP(p, "night", 37, 1180, None, stars_n=60, fogs=(1150, 1290), fog_op=.4) + HAZE(p, 1050, 1940, .4)
    s += glowc(p, 770, 1380, 470, "#ffb347", .55, 3, "vg")
    s += MADRE(f"{p}m", p, 770, 1640, 1.15, "front", "calm", "amber") + farol(p, 900, 1420, .9, 4, "fa")
    s += ARRIERO(f"{p}a", p, 280, 1850, 1.5, "front", "calm", "night")
    html, css, jn = NOMBRE(p, "MI MADRE", 292, 130, "#ffcf6e", T(p, 14, 0, -.15), d - .55)
    t0 = T(p, 14, 0, 0)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 10) + BGPJS(p, d) + PERS(f"{p}a", d, 1.0, 3.0, (1.0,), 3) + PERS(f"{p}m", d, .8, 3.0, (), 3)
    js += FT(f".{p}-vg", {"opacity": 0}, {"opacity": 1, "duration": .5, "ease": "power2.out", "immediateRender": False}, t0)
    js += FT(f"#{p}m-pos", {"opacity": 0}, {"opacity": 1, "duration": .5, "ease": "power2.out", "immediateRender": False}, t0) + FLK(f".{p}-fa", d, .7, 1.0, .14, 37) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · «Entonces vuelva…» (señala hacia una casa lejana con luz)
def s38():
    p = "s38"; d = DUR[p]
    s = BGP(p, "night", 38, 1180, (180, 740, 66), fogs=(1150, 1290), fog_op=.34)
    s += glowc(p, 820, 1250, 300, "#ffb347", .45, 5, "hg") + house(p, 820, 1300, .5, True, "#bdb4a2", "#6a3a32", "#4a2e1c", True, True, 5) + HAZE(p, 1250, 1940, .3)
    s += LOCA(f"{p}b", p, 260, 1830, 1.6, "front", "sad", "night")
    html, css, jn = NOMBRE(p, "VUELVA", 292, 150, "#f6f1de", T(p, 14, 3, -.15), d - .55)
    ta = T(p, 14, 2, 0)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 10) + BGPJS(p, d) + PERS(f"{p}b", d, 1.0, 3.0, (), 3) + FLK(f".{p}-hg", d, .7, 1.0, .14, 38)
    js += FT(f"#{p}b-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -96, "duration": .7, "ease": "power2.out", "immediateRender": False}, ta) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 39 · «… que a mí ya no me espera nadie.» (se aleja de espaldas y la niebla se la traga)
def s39():
    p = "s39"; d = DUR[p]
    s = BGP(p, "night", 39, 1180, (860, 660, 66), fogs=(1150, 1290), fog_op=.4) + sendero(p, 1180, 540, 540, 20, 900, "#101c26", "#1a2a38", "#3a4a66")
    s += MV(f"{p}b", LOCA(f"{p}b", p, 0, 0, 1.0, "back", "sad", "night")) + HAZE(p, 950, 1940, .55) + NIEBLAS(p, 4, 14, 1100, 1700, .42)
    html, css, jn = NOMBRE(p, "NADIE", 292, 160, "#f6f1de", T(p, 14, 11, -.35), d - .55)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + BGPJS(p, d) + NIEBLASJS(p, d) + MOVE(f"{p}b", 540, 560, 0, d, 1680, 1350, 1.05, .42, "power1.out") + LEGS(f"{p}b", d, .9, 10, 0, bob=2)
    js += TO(f"#{p}b-mv", {"opacity": .12, "duration": d * .7, "ease": "power1.in"}, round(d * .3, 3)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 40 · «Al amanecer lo hallaron vivo» (valle claro, el arriero tendido y dos vecinos)
def s40():
    p = "s40"; d = DUR[p]
    s = BGP(p, "dawn", 40, 1180, None, (230, 980, 96), fogs=(1170, 1290), fog_op=.2) + scrim(p, 740, 1130, .5, "#2a3a48") + rays(p, 230, 980, 6, "#fff3c9", .12, 70, 1800)
    s += YACE(f"{p}a", p, 1010, 1740, 1.25, GRIS, "dawn") + PAISANO(f"{p}b", p, 140, 1830, 1.3, "side", "calm", "dawn") + PAISANA(f"{p}c", p, 350, 1790, 1.2, "side", "scared", "dawn")
    html, css, jn = NOMBRE(p, "AL AMANECER", 292, 130, "#ffe08a", T(p, 15, 0, -.1), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + BGPJS(p, d) + PERS(f"{p}b", d, 1.0, 3.0, (), 3) + PERS(f"{p}c", d, 1.0, 3.0, (1.2,), 3) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 41 · «envuelto en una ruana que no era suya…» (primer plano del arriero y la ruana gris)
def s41():
    p = "s41"; d = DUR[p]
    s = BGP(p, "dawn", 41, 1180, None, (900, 960, 90), fogs=(1170, 1290), fog_op=.2) + scrim(p, 740, 1130, .5, "#2a3a48")
    s += YACE(f"{p}a", p, 960, 1700, 2.0, GRIS, "dawn") + glowc(p, 560, 1640, 260, "#fff0d0", .3, 6, "rg")
    html, css, jn = NOMBRE(p, "NO ERA SUYA", 292, 130, "#f6f1de", T(p, 15, 10, -.1), d - .55)
    js = CAMAT(p, 600, 1600, 1.0, 1.2, 540, 1600) + BGPJS(p, d) + PERS(f"{p}a", d, .8, 3.4, (1.6,), 3) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 42 · «todavía tibia» (la ruana humea)
def s42():
    p = "s42"; d = DUR[p]
    s = BGP(p, "dawn", 42, 1180, None, (180, 1000, 90), fogs=(1170, 1290), fog_op=.2) + scrim(p, 740, 1130, .5, "#2a3a48")
    s += YACE(f"{p}a", p, 880, 1740, 2.0, GRIS, "dawn") + glowc(p, 560, 1730, 320, "#ffb347", .4, 7, "wg") + VAHO(p, 560, 1640, 5, 7, "#fff6e2", .7, "vh", (70, 120))
    html, css, jn = NOMBRE(p, "TIBIA", 292, 170, "#ffcf6e", T(p, 15, 14, -.25), d - .55)
    js = CAMAT(p, 580, 1650, 1.1, 1.3, 600, 1620) + BGPJS(p, d) + VAHOJS(p, d, 260, "vh", 1.4) + FLK(f".{p}-wg", d, .7, 1.0, .16, 42) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 43 · «¿Quién te espera en casa?» (la ventana encendida en la noche)
def s43():
    p = "s43"; d = DUR[p]
    s = BGP(p, "night", 43, 1180, (880, 700, 64), fogs=(1170, 1290), fog_op=.3) + sendero(p, 1180, 540, 540, 20, 900, "#101c26", "#1a2a38", "#3a4a66")
    s += glowc(p, 540, 1380, 520, "#ffb347", .4, 8, "hg") + house(p, 540, 1500, .95, True, "#bdb4a2", "#6a3a32", "#4a2e1c", True, True, 8) + HAZE(p, 1500, 1940, .25)
    html, css = TITLE2(p, "¿QUIÉN TE", "ESPERA?", 292, 130, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + BGPJS(p, d) + FLK(f".{p}-hg", d, .7, 1.0, .14, 43) + TIN(f"#{p}-t", T(p, 16, 0, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 44 · tarjeta final: insignia, la pregunta, la casa con la luz encendida
def s44():
    p = "s44"; d = DUR[p]
    s = BGP(p, "night", 44, 1180, None, fogs=(1170, 1290), fog_op=.3) + glowc(p, 540, 1560, 560, "#ffd27a", .3, 9, "cg") + house(p, 540, 1650, .8, True, "#bdb4a2", "#6a3a32", "#4a2e1c", True, True, 9)
    s += BADGE(p, 540, 654, .36)
    html = (f'<div id="{p}-top"><span>¿QUIÉN TE ESPERA EN CASA?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 52, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + BGPJS(p, d) + FLK(f".{p}-cg", d, .6, 1.0, .14, 44)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)
