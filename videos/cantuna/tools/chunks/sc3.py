# =========================================================== ESCENAS 34–52 · el Cantuña real, la minihistoria (el albañil y su nieta) y el cierre
MADERA = ("#3a2418", "#2c1a12", "#4a2f20")
def _TABLAS(p, y0=-20, col=MADERA, h=190):
    """tablero de madera visto desde arriba (escritorio)"""
    r = R(8); g = f'<rect x="-30" y="{y0}" width="1140" height="2000" fill="{col[0]}"/>'
    for k in range(11): y = y0 + k*h; g += f'<rect x="-30" y="{y}" width="1140" height="{h - 6}" fill="{col[k % 2 * 2]}"/><path d="M-30 {y + r.randint(40, 150)} Q300 {y + r.randint(30, 150)} 600 {y + r.randint(40, 150)} T1110 {y + r.randint(40, 150)}" stroke="{col[1]}" stroke-width="4" fill="none" opacity=".6"/><rect x="-30" y="{y + h - 6}" width="1140" height="6" fill="{col[1]}"/>'
    return g
# ---------------------------------------------------------------- 34 · Francisco Cantuña existió (un papel viejo de archivo)
def s34():
    p = "s34"; d = DUR[p]
    s = defs(p, "interior") + _TABLAS(p) + glowc(p, 300, 1500, 1000, "#ffb050", .5, 4, "fg2") + DARK(.12) + f'<g class="{p}-dc">{CONTRATO(p, 560, 1190, 1.2, 4, 8, signed=True, seal=False).replace("#ecd9ae", "#d9c08c").replace("#7a0f14", "#3a2010").replace("#8a1a1a", "#3a2010")}</g>' + candela(f"{p}v", p, 130, 1700, 1.7, r_glow=260) + pluma(f"{p}-pl", 800, 1800, 1.5, 40) + scrim(p, 740, 1090, .72, "#241408") + scrim(p, 180, 560, .62, "#241408").replace(f"{p}-scr", f"{p}-scr2")
    html, css, jn = TITLE_ONE(p, "EXISTIÓ", 296, 210, "#ffd77a", T(p, 12, 2, -.12), d - .5)
    js = CAM(p, 1.0, 1.09, 0, 0, 0, -14) + SET(f".{p}-ln", {"strokeDashoffset": 0}, 0) + CFLICK(f"{p}v", d) + FLK(f".{p}-fg2", d, .36, .54, .13, 3) + FT(f".{p}-dc", {"y": 260, "rotation": 7, "svgOrigin": "560 1190"}, {"y": 0, "rotation": 0, "duration": .5, "ease": "power2.out"}, 0) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · fue un herrero indígena (la fragua)
def YUNQUE(x, y, s=1.0): return f'<g transform="translate({x},{y}) scale({s})"><path d="M-70 0 L70 0 L54 -90 L-54 -90Z" fill="#4a3020"/><path d="M-70 0 L70 0 L66 -22 L-66 -22Z" fill="#2c1a12"/><path d="M-34 -90 L34 -90 L26 -128 L64 -138 L64 -172 L-70 -172 Q-128 -166 -150 -150 Q-110 -134 -64 -136 L-26 -128Z" fill="#59616e"/><path d="M-146 -152 Q-112 -168 -70 -172 L64 -172" stroke="#c4ccd8" stroke-width="7" fill="none"/></g>'
def s35():
    p = "s35"; d = DUR[p]; hits = [.42, .94, 1.44]
    s = defs(p, "interior") + ADOBE(p, -40, -20, 1180, 16, 104, seed=4, tone="n") + '<rect x="-20" y="1560" width="1120" height="400" fill="#20140e"/>' + '<path d="M600 1580 L600 1010 Q800 830 1000 1010 L1000 1580Z" fill="#120a08"/><path d="M600 1580 L600 1010 Q800 830 1000 1010 L1000 1580" stroke="#6e4c38" stroke-width="34" fill="none"/>' + fogata(f"{p}fo", p, 800, 1570, 1.9, r_glow=300) + glowc(p, 760, 1400, 780, "#ff8a30", .5, 4, "fg2")
    s += CANT(f"{p}c", p, 330, 1840, 2.0, poncho=False, delantal=True) + YUNQUE(610, 1850, 1.35) + f'<path class="{p}-hi" d="M560 1608 L700 1608" stroke="#ff8a30" stroke-width="20" stroke-linecap="round"/>' + f'<g transform="translate(422,1410)"><g class="{p}-mz"><path d="M0 0 L196 34" stroke="#7a5230" stroke-width="18" stroke-linecap="round"/><rect x="166" y="-12" width="62" height="104" rx="8" fill="#8a93a2"/><rect x="166" y="-12" width="16" height="104" rx="6" fill="#c4ccd8"/></g></g>' + CHISPAS(p, 628, 1600, 20, 6, "ch", "#ffe08a", 90, 330) + scrim(p, 750, 1090, .3, "#140a06")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FLAMES(f"{p}fo", d) + FLK(f".{p}-fg2", d, .36, .6, .11, 3) + QUIETO(f"{p}c", d, (.7,)) + FLK(f".{p}-hi", d, .75, 1.0, .1, 2) + "".join(CHJS(p, t) for t in hits)
    js += FT(f"#{p}c-head", {"rotation": 5, "svgOrigin": "0 40"}, {"rotation": 9, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + SET(f".{p}-mz", {"rotation": -62, "svgOrigin": "0 0"}, 0) + SET(f"#{p}c-aR", {"rotation": -120, "svgOrigin": "0 0"}, 0)
    for t in hits: js += TO(f".{p}-mz", {"rotation": 34, "duration": .13, "ease": "power3.in"}, round(t - .13, 3)) + TO(f".{p}-mz", {"rotation": -62, "duration": .27, "ease": "power2.out"}, round(t + .04, 3)) + TO(f"#{p}c-aR", {"rotation": -74, "duration": .13, "ease": "power3.in"}, round(t - .13, 3)) + TO(f"#{p}c-aR", {"rotation": -120, "duration": .27, "ease": "power2.out"}, round(t + .04, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · lo del diablo lo cuenta la gente (la plaza de hoy)
def s36():
    p = "s36"; d = DUR[p]
    s = ATRIO(p, "q_tarde", 1230, 5, 58, 5, None, .96) + scrim(p, 750, 1090, .42, "#2a1a3a") + GENTE(f"{p}a", p, 250, 1830, 1.75, 2, "front", "laugh") + GENTE(f"{p}b", p, 600, 1790, 1.6, 4, "back") + GENTE(f"{p}c", p, 790, 1830, 1.65, 3, "front", "surprised") + GENTE(f"{p}e", p, 960, 1800, 1.6, 1, "front", "surprised")
    s += f'<g class="{p}-gl">{globo(560, 560, 520, 420, "", (-1, 1), 46, "#fff7e6", "#2a1c14", None, 36, "#2a1c14")}<g transform="translate(560,622) scale(1.45)">{_eg(f"{p}h")}{_cabeza_d(f"{p}h")}</g></g>'
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -8) + ATJS(p, d) + FT(f".{p}-gl", {"opacity": 0, "scale": .3, "svgOrigin": "330 800"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "back.out(1.5)"}, .3) + TO(f".{p}-gl", {"y": -12, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, .75) + QUIETO(f"{p}a", d, ()) + VIVO(f"{p}c", d, 2, .8, (1.2,)) + VIVO(f"{p}e", d, 1.6, .9, (.8, 1.8)) + PBREATH(f"{p}b", d, 3, 1.1)
    js += FT(f"#{p}a-aR", {"rotation": -40, "svgOrigin": "0 0"}, {"rotation": -140, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, .1) + FT(f"#{p}a-aL", {"rotation": 20, "svgOrigin": "0 0"}, {"rotation": 60, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .2) + FT(f"#{p}a-head", {"rotation": -6, "svgOrigin": "0 40"}, {"rotation": 7, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · que todavía busca el hueco (manos que palpan el muro; el hueco, donde nadie mira)
def s37():
    p = "s37"; d = DUR[p]
    s = QS(p, "q_tarde") + SILLARES(p, -40, -20, 1180, 14, 118, (170, 270), 37, "q_tarde", (850, 190, 2), detail=1) + HUECO(p, 850, 1278 + 118, 190, 118, op=.6) + PLAZA(p, 1632, "q_tarde") + scrim(p, 750, 1090, .42, "#2a1a3a") + GENTE(f"{p}a", p, 215, 1850, 1.95, 0) + GENTE(f"{p}b", p, 470, 1830, 1.85, 1) + GENTE(f"{p}c", p, 680, 1850, 1.9, 3)
    js = CAM(p, 1.0, 1.08, -20, 20, 0, -8) + FT(f".{p}-hu", {"opacity": .35}, {"opacity": 1, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, .1) + "".join(PBREATH(f"{p}{q}", d, 3, 1.1) for q in "abc")
    for q, a0, a1, b0, b1, per in (("a", -170, -140, 160, 128, .55), ("b", -160, -128, 172, 140, .48), ("c", -174, -146, 150, 176, .4)): js += FT(f"#{p}{q}-aR", {"rotation": a0, "svgOrigin": "0 0"}, {"rotation": a1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": int(d/per)}, 0) + FT(f"#{p}{q}-aL", {"rotation": b0, "svgOrigin": "0 0"}, {"rotation": b1, "duration": per*1.2, "ease": "sine.inOut", "yoyo": True, "repeat": int(d/per/1.2)}, .05)
    js += FT(f"#{p}b-head", {"rotation": -7, "svgOrigin": "0 40"}, {"rotation": 7, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + FT(f"#{p}c-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -10, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 38 · tarjeta MINIHISTORIA (la casa de adobe con su hueco)
def s38():
    p = "s38"; d = DUR[p]
    s = QS(p, "q_amb") + ADOBE(p, -60, -40, 1220, 13, 160, (220, 330), 38, "c", (400, 280, 3)) + DARK(.42, "#2a1408") + HUECO(p, 400, 1400, 280, 160, "#fff0b8", op=1) + BADGE(p, 540, 520, .34) + scrim(p, 780, 1260, .55, "#2a1408")
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1074, 118, "#ffd27a")
    js = CAMAT(p, 540, 1480, 1.0, 1.08, 540, 1480, 540, 1460) + FT(f".{p}-hu", {"opacity": .82}, {"opacity": 1, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 39 · un viejo albañil nunca cerraba del todo una casa
def CASAD(p, x=430, y=1080, w=560, rows=6, bh=100, hole=True, seed=5, roof=True):
    """la casa de adobe del albañil: pared por filas, puerta, techo de teja (`.{p}-te`) y su hueco (x+330, 3.ª fila desde abajo)"""
    H = rows*bh; g = ADOBE(p, x, y, w, rows, bh, (130, 200), seed, "c", (x + 330, 150, 3) if hole else None)
    g += f'<path d="M{x + 60} {y + H} L{x + 60} {y + H - 330} Q{x + 140} {y + H - 372} {x + 220} {y + H - 330} L{x + 220} {y + H}Z" fill="#4a2a1a"/><path d="M{x + 76} {y + H} L{x + 76} {y + H - 316} Q{x + 140} {y + H - 350} {x + 204} {y + H - 316} L{x + 204} {y + H}Z" fill="#7a4a2a"/><path d="M{x + 140} {y + H - 336} L{x + 140} {y + H}" stroke="#4a2a1a" stroke-width="6"/><circle cx="{x + 126}" cy="{y + H - 160}" r="8" fill="#e0b060"/>'
    if roof: g += f'<g class="{p}-te"><path d="M{x - 60} {y + 14} L{x + 50} {y - 130} L{x + w - 50} {y - 130} L{x + w + 60} {y + 14}Z" fill="#a8482c"/>' + "".join(f'<path d="M{x - 60 + q*(w + 120)/14:.0f} {y + 14} L{x + 50 + q*(w - 100)/14:.0f} {y - 130}" stroke="#7a2f1c" stroke-width="7"/>' for q in range(15)) + f'<path d="M{x - 60} {y + 14} L{x + w + 60} {y + 14}" stroke="#6a2818" stroke-width="16" stroke-linecap="round"/></g>'
    return g
def _PATIO(p, hz=1500):
    """campo ámbar de la minihistoria: cielo, Pichincha y suelo de tierra"""
    r = R(12); return QS(p, "q_amb") + PICHI(p, hz - 60, "q_amb", h=1.0) + f'<rect x="-30" y="{hz}" width="1140" height="{1960 - hz}" fill="#a8703e"/><path d="M-30 {hz + 2} L1110 {hz + 2}" stroke="#ffe0a0" stroke-width="7" opacity=".5"/>' + "".join(f'<ellipse cx="{r.randint(0, 1080)}" cy="{r.randint(hz + 40, 1900)}" rx="{r.randint(14, 46)}" ry="{r.randint(4, 10)}" fill="#7a4a2a" opacity=".4"/>' for _ in range(34))
def s39():
    p = "s39"; d = DUR[p]
    s = _PATIO(p, 1590) + CASAD(p, 440, 1070, 560, 6, 100) + HUECO(p, 770, 1270 + 100, 150, 100, op=.2) + PILA_B(110, 1720, "q_amb", 1.4, (2, 1), 1) + ALB(f"{p}a", p, 300, 1850, 1.9) + f'<g class="{p}-pa"><g transform="translate(0,0)"><path d="M0 0 L34 -10" stroke="#6a3e20" stroke-width="16" stroke-linecap="round"/><path d="M36 -34 L108 -16 L40 18Z" fill="#c8d0da"/><path d="M36 -34 L108 -16" stroke="#fff" stroke-width="4"/></g></g>' + scrim(p, 750, 1090, .5, "#3a1a0a")
    js = CAMAT(p, 560, 1400, 1.12, 1.0, 540, 1300, 540, 1330, 0, d, "sine.inOut") + FT(f".{p}-ce", {"x": -8}, {"x": 8, "duration": d, "ease": "none"}, 0) + "".join(ALZA(p, k, .1 + (k - 3)*.42, .3, "rw", -150) for k in range(4, 6)) + FT(f".{p}-te", {"y": -520, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .5, "ease": "power2.in"}, 1.4)
    js += QUIETO(f"{p}a", d, (.8, 2.5)) + FT(f"#{p}a-aR", {"rotation": -78, "svgOrigin": "0 0"}, {"rotation": -104, "duration": .34, "ease": "sine.inOut", "yoyo": True, "repeat": 9}, 0) + FT(f".{p}-pa", {"x": 512, "y": 1520, "rotation": -8, "svgOrigin": "0 0"}, {"x": 502, "y": 1436, "rotation": -26, "duration": .34, "ease": "sine.inOut", "yoyo": True, "repeat": 9}, 0) + FT(f"#{p}a-head", {"rotation": 3, "svgOrigin": "0 40"}, {"rotation": 9, "duration": .68, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + FT(f".{p}-hu", {"opacity": .1}, {"opacity": .9, "duration": .8, "ease": "sine.inOut"}, 2.3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 40 · dejaba un hueco, del tamaño de una piedra (la prueba y la retira)
CAMISA = ("#5d7f98", "#4a687e")
def s40():
    p = "s40"; d = DUR[p]; t2 = T(p, 13, 15, -.15)
    s = QS(p, "q_amb") + ADOBE(p, -60, -40, 1220, 12, 176, (260, 360), 40, "c", (400, 290, 4)) + HUECO(p, 400, 1192, 290, 176, op=.5) + scrim(p, 740, 1090, .55, "#3a1a0a") + f'<g class="{p}-mn">{MANOPIE(f"{p}z", p, .84, "a", CAMISA, "#b47c58", "#7a4a2c", band=False, glow=.5)}</g>'
    js = CAMAT(p, 545, 1280, 1.0, 1.12, 545, 1280, 540, 1300) + PIEJS(p, d, per=.5) + FT(f".{p}-mn", {"x": 640, "y": 2250, "rotation": 8}, {"x": 560, "y": 1560, "rotation": 2, "duration": .55, "ease": "power2.out"}, .05) + TO(f".{p}-mn", {"x": 546, "y": 1284, "rotation": 0, "duration": .5, "ease": "power2.inOut"}, round(t2 - .3, 3)) + TO(f".{p}-mn", {"x": 640, "y": 1980, "rotation": 8, "duration": .75, "ease": "power2.inOut"}, round(t2 + .75, 3)) + FT(f".{p}-hu", {"opacity": .35}, {"opacity": 1, "duration": .6, "ease": "sine.inOut"}, round(t2 + 1.0, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · su nieta le preguntó por qué
def s41():
    p = "s41"; d = DUR[p]
    g, gj = GLOBOTXT(p, "gb", "¿POR QUÉ?", 330, 620, T(p, 14, 3, -.05), d - .5, 92, w=520, h=190, tail=(0, 1))
    s = _PATIO(p, 1590) + CASAD(p, 330, 1000, 640, 6, 108, seed=6) + HUECO(p, 660, 1216, 150, 108, op=.9) + scrim(p, 750, 1090, .5, "#3a1a0a") + ALB(f"{p}a", p, 790, 1850, 2.05, flip=-1) + NIET(f"{p}n", p, 330, 1830, 2.1) + g
    js = CAM(p, 1.0, 1.08, 0, 10, 0, -10) + gj + FT(f".{p}-ce", {"x": -8}, {"x": 8, "duration": d, "ease": "none"}, 0) + QUIETO(f"{p}a", d, (.6, 1.9)) + QUIETO(f"{p}n", d, (1.1,)) + FT(f"#{p}n-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 11, "duration": .5, "ease": "power2.out"}, .3) + FT(f"#{p}n-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -128, "duration": .5, "ease": "back.out(1.5)"}, .4) + FT(f"#{p}a-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 11, "duration": .5, "ease": "sine.inOut"}, .9) + TALK(f"{p}n", 1.7, .8, .17) + FT(f".{p}-hu", {"opacity": .5}, {"opacity": 1, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · «Por si un día…» (él se agacha hasta ella)
def s42():
    p = "s42"; d = DUR[p]
    s = QS(p, "q_amb") + ADOBE(p, -60, -40, 1220, 13, 160, (220, 330), 42, "c") + glowc(p, 540, 1250, 900, "#ffe0a0", .4, 4, "fg2") + scrim(p, 740, 1080, .5, "#3a1a0a") + f'<g id="{p}a-mv"><g id="{p}a-sc">{ALB(f"{p}a", p, 0, 0, 1, flip=-1)}</g></g>' + NIET(f"{p}n", p, 300, 2090, 3.0)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + MOVE(f"{p}a", 770, 740, 0, .5, 2040, 2170, 2.8, 2.9, "power2.out") + QUIETO(f"{p}a", d, (1.0,)) + QUIETO(f"{p}n", d, (.6,)) + FT(f"#{p}a-head", {"rotation": 4, "svgOrigin": "0 40"}, {"rotation": 12, "duration": .5, "ease": "power2.out"}, .2) + TALK(f"{p}a", d, .3, .16) + FT(f"#{p}n-head", {"rotation": 2, "svgOrigin": "0 40"}, {"rotation": 9, "duration": .5, "ease": "power2.out"}, .25) + FLK(f".{p}-fg2", d, .3, .42, .2, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · «ahí adentro, alguien se desespera» (el cuarto a oscuras y el rayo que entra)
def _CUARTO(p, tone="n", hole=(640, 230, 7), seed=43, op=.9, pal="interior"):
    """interior de la casa que hizo el abuelo: pared de adobe con el hueco en lo alto y piso de tierra. hueco → (x, y, w, h)"""
    y = -40 + (13 - 1 - hole[2])*130; return defs(p, pal) + ADOBE(p, -60, -40, 1220, 13, 130, (190, 280), seed, tone, hole) + '<rect x="-20" y="1650" width="1120" height="300" fill="#20140e"/><path d="M-20 1652 L1100 1652" stroke="#6e4c38" stroke-width="8" opacity=".6"/>' + HUECO(p, hole[0], y, hole[1], 130, op=op), (hole[0] + hole[1]/2, y + 65)
def s43():
    p = "s43"; d = DUR[p]
    b, (hx, hy) = _CUARTO(p)
    s = b + DARK(.34, "#0a0604") + RAYOL(p, hx, hy, 150, 400, 1790, 560, op=.5) + f'<ellipse cx="400" cy="1800" rx="330" ry="46" fill="#ffe0a0" opacity=".2"/>' + '<rect x="820" y="1470" width="170" height="26" rx="6" fill="#3a2418"/><path d="M836 1496 L836 1720 M974 1496 L974 1720 M836 1470 L836 1270 M974 1470 L974 1270 M836 1300 L974 1300 M836 1370 L974 1370" stroke="#3a2418" stroke-width="18" stroke-linecap="round"/>' + f'<g class="{p}-al" opacity="0">{sentado(f"{p}x", p, 400, 1790, 1.75, hat=False, hair="#0c0806", shirt="#1c1210", pants="#120c0a", skin="#1a100c", face="back")}</g>' + scrim(p, 750, 1090, .3, "#0a0604")
    js = CAM(p, 1.0, 1.09, 0, 0, 0, -14) + RAYJS(p, d, lo=.42, hi=.6) + FT(f".{p}-al", {"opacity": 0}, {"opacity": 1, "duration": .6, "ease": "sine.inOut"}, T(p, 14, 12, -.3)) + FT(f"#{p}x-head", {"y": 0}, {"y": 16, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 1.0) + FT(f"#{p}x-body", {"scaleY": 1, "svgOrigin": "0 0"}, {"scaleY": .96, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, .8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 44 · años después, sola y llena de deudas
def _PAPEL(cls, k, rot=0):
    """recibo de deuda: hoja con renglones y sello rojo (sin texto legible)"""
    return f'<g class="{cls}{k}"><g transform="rotate({rot})"><rect x="-74" y="-96" width="148" height="192" rx="4" fill="#efe4c8"/><rect x="-74" y="-96" width="148" height="192" rx="4" fill="none" stroke="#b8a070" stroke-width="3"/>' + "".join(f'<path d="M-54 {-66 + q*24} L{(50, 30, 44, 16, 38)[q]} {-66 + q*24}" stroke="#6a5a44" stroke-width="6" opacity=".7"/>' for q in range(5)) + '<rect x="-34" y="52" width="88" height="30" rx="4" fill="none" stroke="#c0392b" stroke-width="6"/><path d="M-20 67 L40 67" stroke="#c0392b" stroke-width="7"/></g></g>'
def s44():
    p = "s44"; d = DUR[p]
    b, _ = _CUARTO(p, hole=(760, 230, 8), op=.06)
    s = b + DARK(.4, "#080410") + glowc(p, 250, 1400, 760, "#ffb050", .5, 4, "fg2") + ELLA(f"{p}e", p, 560, 2010, 2.3, state="sad") + '<path d="M-20 1650 L1100 1650 L1100 1960 L-20 1960Z" fill="#3a2418"/><path d="M-20 1652 L1100 1652" stroke="#7a5236" stroke-width="16"/><path d="M-20 1760 L1100 1764" stroke="#2c1a12" stroke-width="7"/>'
    s += "".join(_PAPEL(f"{p}-pa", k, r_) for k, r_ in enumerate((-14, 9, -5, 18, -22))) + candela(f"{p}v", p, 170, 1690, 1.9, r_glow=230) + scrim(p, 750, 1090, .3, "#080410")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + CFLICK(f"{p}v", d) + FLK(f".{p}-fg2", d, .34, .54, .13, 3) + QUIETO(f"{p}e", d, (.5, 2.4)) + FT(f"#{p}e-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -7, "y": 10, "duration": .9, "ease": "sine.inOut"}, .4)
    for k, (xa, x, y, t0) in enumerate(((250, 340, 1770, .5), (990, 900, 1760, .9), (900, 740, 1800, 1.4), (1010, 560, 1830, 1.85), (200, 420, 1850, 2.2))): js += FT(f".{p}-pa{k}", {"x": xa, "y": 1080 - k*50, "rotation": 26*(-1)**k, "opacity": 0, "svgOrigin": "0 0"}, {"x": x, "y": y, "rotation": 0, "opacity": 1, "duration": .5, "ease": "power1.in"}, t0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 45 · ella oyó una voz a su espalda (las mismas brasas)
def s45():
    p = "s45"; d = DUR[p]; t0 = T(p, 15, 9, -.1)
    w, wj = VOZ(p, 640, 640, t0 + .1, 3, -1, "vz", "#ffb08a", .6, 50, .3, 1.1, 5)
    s = defs(p, "interior") + ADOBE(p, -40, -20, 1180, 15, 130, seed=45, tone="n") + DARK(.6, "#080410") + glowc(p, 200, 1500, 700, "#ffb050", .5, 4, "fg2") + _OJOSD(p, 720, 600, 1.25) + w + scrim(p, 760, 1080, .2, "#080410") + ELLA(f"{p}e", p, 430, 2130, 3.2, state="sad")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + FLK(f".{p}-fg2", d, .35, .55, .13, 3) + _OJJS(p, 720, 600, t0, d) + wj + PBREATH(f"{p}e", d, 4, 1.0) + BLINK(f"{p}e", [.25]) + FT(f"#{p}e-eyes", {"x": 0}, {"x": 7, "duration": .2, "ease": "power2.out"}, round(t0 + .25, 3)) + FT(f"#{p}e-head", {"rotation": -5, "svgOrigin": "0 40"}, {"rotation": 6, "duration": .45, "ease": "power2.out"}, round(t0 + .3, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 46 · «Yo te lo arreglo» (el mismo pacto, la misma pluma)
def s46():
    p = "s46"; d = DUR[p]
    s = defs(p, "interior") + ADOBE(p, -40, -20, 1180, 15, 130, seed=45, tone="n") + DARK(.52, "#080410") + glowc(p, 820, 620, 640, "#c8301a", .35, 5, "rj") + glowc(p, 200, 1500, 700, "#ffb050", .45, 4, "fg2") + MV(f"{p}d", DIAB(f"{p}d", p, 0, 0, 1, shadow=False)) + ELLA(f"{p}e", p, 320, 2130, 2.75, state="surprised")
    s += f'<g class="{p}-ct"><g transform="translate(800,1560)">{CONTRATO(p, -10, -60, .56, -7)}</g><g transform="translate(866,1690)">{BRAZOD(.86, up=False, pen=True)}</g></g>' + scrim(p, 780, 1070, .28, "#080410")
    js = CAM(p, 1.0, 1.07, 0, -10) + MOVE(f"{p}d", 830, 770, 0, .8, 2060, 2050, 2.55, 2.55, "power2.out") + DIAJS(f"{p}d", d) + TALK(f"{p}d", d, .25, .16) + SET(f".{p}-ln", {"strokeDashoffset": 0}, 0) + FT(f"#{p}d-head", {"rotation": 10, "svgOrigin": "0 60"}, {"rotation": -7, "duration": .6, "ease": "power2.out"}, 0) + SET(f"#{p}d-aL", {"rotation": 14, "svgOrigin": "0 0"}, 0) + SET(f"#{p}d-aR", {"rotation": -8, "svgOrigin": "0 0"}, 0)
    js += FT(f".{p}-ct", {"x": 640, "y": 160}, {"x": 0, "y": 0, "duration": .5, "ease": "power2.out"}, .2) + QUIETO(f"{p}e", d, (1.0,)) + FT(f"#{p}e-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 8, "duration": .4, "ease": "power2.out"}, .3) + FT(f"#{p}e-eyes", {"x": 0}, {"x": 7, "y": 4, "duration": .3}, .4) + FLK(f".{p}-rj", d, .25, .42, .15, 5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 47 · levantó la cara, miró el hueco en la pared
def s47():
    p = "s47"; d = DUR[p]; tm = T(p, 16, 3, -.15)
    b, (hx, hy) = _CUARTO(p, hole=(680, 230, 9), op=.2, seed=47)
    s = b + DARK(.36, "#080410") + f'<g class="{p}-rr">{RAYOL(p, hx, hy, 150, 330, 1560, 520, op=.55)}</g>' + ELLA(f"{p}e", p, 360, 2080, 2.7) + '<path d="M-20 1760 L1100 1760 L1100 1960 L-20 1960Z" fill="#3a2418"/><path d="M-20 1762 L1100 1762" stroke="#7a5236" stroke-width="16"/>' + f'<g transform="translate(760,1830)">{_PAPEL(f"{p}-pa", 0, 12)}</g><g transform="translate(560,1870)">{_PAPEL(f"{p}-pa", 1, -16)}</g>' + scrim(p, 760, 1075, .26, "#080410")
    js = CAMAT(p, 480, 1300, 1.12, 1.0, 560, 1150, 540, 1240, 0, d, "sine.inOut") + FT(f".{p}-rr", {"opacity": 0}, {"opacity": 1, "duration": .9, "ease": "sine.inOut"}, tm) + RAYJS(p, d, lo=.45, hi=.62) + FT(f".{p}-hu", {"opacity": .2}, {"opacity": 1, "duration": .9, "ease": "sine.inOut"}, tm) + QUIETO(f"{p}e", d, (.9,)) + FT(f"#{p}e-head", {"rotation": -9, "y": 16, "svgOrigin": "0 40"}, {"rotation": 7, "y": -4, "duration": .8, "ease": "power2.inOut"}, .15) + FT(f"#{p}e-eyes", {"y": 6, "x": 0}, {"y": -7, "x": 7, "duration": .4, "ease": "power2.out"}, tm)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 48 · y sonrió
def s48():
    p = "s48"; d = DUR[p]; ts = T(p, 16, 10, -.1)
    sm = f'<g class="{p}-sm" opacity="0"><ellipse cx="0" cy="29" rx="16" ry="8" fill="{NSKN}"/><path d="M-14 22 Q0 40 14 22" stroke="#8a2a2a" stroke-width="4.6" fill="none" stroke-linecap="round"/><path d="M-18 19 Q-15 23 -12 20 M18 19 Q15 23 12 20" stroke="#8a4a34" stroke-width="2.6" fill="none" stroke-linecap="round"/></g>'
    s = defs(p, "interior") + ADOBE(p, -40, -20, 1180, 15, 130, seed=48, tone="a") + DARK(.3, "#140a06") + RAYOL(p, 940, 240, 200, 380, 1500, 900, op=.55) + ELLA(f"{p}e", p, 510, 2190, 3.5, hext=sm) + glowc(p, 640, 1240, 640, "#ffe0a0", .3, 4, "fg2") + scrim(p, 760, 1070, .34, "#140a06")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + RAYJS(p, d, lo=.45, hi=.62) + QUIETO(f"{p}e", d, (1.05,)) + FT(f"#{p}e-eyes", {"y": -7, "x": 7}, {"y": 0, "x": 3, "duration": .5, "ease": "sine.inOut"}, .2) + FT(f"#{p}e-head", {"rotation": 6, "svgOrigin": "0 40"}, {"rotation": -3, "duration": .7, "ease": "sine.inOut"}, .15) + FT(f".{p}-sm", {"opacity": 0}, {"opacity": 1, "duration": .22, "ease": "power1.inOut"}, ts) + FT(f".{p}-fg2", {"opacity": .12}, {"opacity": .36, "duration": 1.0, "ease": "sine.inOut"}, .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 49 · «Falta una» (el hueco del abuelo, y las brasas que se apagan)
def s49():
    p = "s49"; d = DUR[p]
    s = defs(p, "interior") + ADOBE(p, -60, -40, 1220, 12, 176, (260, 360), 49, "a", (400, 290, 4)) + DARK(.36, "#140a06") + rays(p, 545, 1280, 13, "#ffe6a8", .14, 340, 1700) + HUECO(p, 400, 1192, 290, 176, "#fff0b8", op=1) + scrim(p, 740, 1080, .36, "#140a06") + scrim(p, 180, 520, .45, "#140a06").replace(f"{p}-scr", f"{p}-scr2")
    html, css, jn = TITLE_ONE(p, "FALTA UNA", 296, 196, "#ffd77a", T(p, 16, 11, -.12), d - .47)
    js = CAMAT(p, 545, 1280, 1.0, 1.18, 545, 1280, 540, 1300) + jn + FT(f".{p}-hu", {"opacity": .86}, {"opacity": 1, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + FT(f".{p}-rays", {"rotation": -7, "svgOrigin": "545 1280", "opacity": .3}, {"rotation": 7, "opacity": 1, "duration": d, "ease": "sine.out"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 50 · ¿y si eso que a ti te falta… (una persona hecha de sillares, con su hueco en el pecho)
def s50():
    p = "s50"; d = DUR[p]
    s = QS(p, "q_madrug") + stars(p, 5, 70, 1000) + glowc(p, 540, 1330, 900, "#8a6ad0", .3, 3, "bg") + BUSTO_B(p, 540, 1010 + 250, 1.0, "q_noche") + scrim(p, 740, 1060, .3, "#120a30")
    html, css = TITLE2(p, "¿QUÉ", "TE FALTA?", 296, 172, "#f6f1de", "#ffd77a")
    js = CAM(p, 1.0, 1.09, 0, 0, 0, -10) + "".join(FT(f".{p}-bs{k}", {"y": -140, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .26, "ease": "power2.in"}, round(.02 + k*.06, 3)) for k in range(10)) + FT(f".{p}-hu", {"opacity": .1}, {"opacity": 1, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, .7) + TIN(f"#{p}-t", T(p, 17, 5, -.1), d - .5) + FT(f".{p}-star:nth-child(2n)", {"opacity": .2}, {"opacity": .8, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 51 · es lo que te está salvando? (la luz del hueco aparta la sombra)
def s51():
    p = "s51"; d = DUR[p]
    s = QS(p, "q_madrug") + stars(p, 5, 70, 1000) + MV(f"{p}d", DIAB(f"{p}d", p, 0, 0, 1, tint="sil", shadow=False)) + rays(p, 615, 1542, 15, "#ffe6a8", .15, 345, 1900) + BUSTO_B(p, 540, 1260, 1.0, "q_noche") + f'<g class="{p}-gg">{glowc(p, 605, 1542, 560, "#ffd98a", .7, 9, "gu")}</g>' + scrim(p, 740, 1060, .3, "#120a30")
    js = CAMAT(p, 605, 1480, 1.0, 1.1, 590, 1500, 540, 1400) + FT(f".{p}-rays", {"rotation": -10, "svgOrigin": "615 1542", "opacity": 0}, {"rotation": 8, "opacity": 1, "duration": 1.2, "ease": "power2.out"}, .1) + FT(f".{p}-gg", {"scale": .3, "svgOrigin": "605 1542", "opacity": .4}, {"scale": 1.35, "opacity": 1, "duration": 1.1, "ease": "power2.out"}, .1) + FT(f".{p}-hu", {"opacity": .6}, {"opacity": 1, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += MOVE(f"{p}d", 540, 1240, .15, d - .1, 1700, 1500, 2.1, 1.2, "power1.in") + FT(f"#{p}d-aL", {"rotation": 60, "svgOrigin": "0 0"}, {"rotation": 140, "duration": .6, "ease": "power2.out"}, .2) + FT(f"#{p}d-aR", {"rotation": -60, "svgOrigin": "0 0"}, {"rotation": -140, "duration": .6, "ease": "power2.out"}, .2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 52 · tarjeta final: el muro, la piedra que falta y el sol que entra
def s52():
    p = "s52"; d = DUR[p]
    s = QS(p, "q_madrug") + stars(p, 52, 90, 1200) + glowc(p, 540, 1500, 1000, "#ffb070", .5, 6, "al") + BADGE(p, 540, 654, .36) + SILLARES(p, -40, 1370, 1180, 5, 118, (170, 270), 52, "q_madrug", (440, 200, 3), detail=2) + HUECO(p, 440, 1488, 200, 118, "#fff0b8", op=1) + f'<g class="{p}-rr">{RAYOL(p, 540, 1547, 170, 540, 1940, 760, "#ffe9a8", .6)}</g>'
    html = (f'<div id="{p}-top"><span>¿QUÉ TE FALTA?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 56, "#ffd98a") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FT(f".{p}-star:nth-child(2n)", {"opacity": .2}, {"opacity": .8, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 6}, 0) + FT(f".{p}-al", {"opacity": .1}, {"opacity": .6, "duration": 3.6, "ease": "sine.inOut"}, .4)
    js += FT(f".{p}-hu", {"opacity": .1}, {"opacity": 1, "duration": 1.8, "ease": "sine.inOut"}, 1.2) + FT(f".{p}-rr", {"opacity": 0}, {"opacity": 1, "duration": 1.8, "ease": "sine.inOut"}, 1.7) + RAYJS(p, d, lo=.45, hi=.65)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)
