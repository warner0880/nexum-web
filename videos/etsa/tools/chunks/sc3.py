# =========================================================== ESCENAS 35–49 · minihistoria del viejo que silbaba, pregunta y tarjeta final
# ---------------------------------------------------------------- 35 · tarjeta MINIHISTORIA
def s35():
    p = "s35"; d = DUR[p]
    s = PUEBLO(p, sol=None) + DARK(.5, "#2a1008") + BADGE(p, 540, 520, .34) + scrim(p, 780, 1260, .6, "#2a1008")
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1074, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + DOSJS(p, d, 10, (0, 1, 2)) + FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04) + VIENTO(f".{p}-avh", d, .5)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 36 · en un pueblo junto a la selva
def s36():
    p = "s36"; d = DUR[p]
    s = PUEBLO(p) + scrim(p, 790, 1080, .46, "#3a180c") + MARCOH(p, "sv_mini", 5, top=False, left=False, s=.8)
    js = CAM(p, 1.0, 1.1, 0, 40, 0, 0) + DOSJS(p, d, 14, (0, 1, 2)) + VIENTO(f".{p}-avh", d, .6) + MARJS(p, d, left=False)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · un viejo silbaba cada mañana en su ventana
def s37():
    p = "s37"; d = DUR[p]; t = T(p, 14, 11, -.02)
    s = FUERA(p, viejo=VIEJO(f"{p}v", p, 520, 1660, 1.72, boca="silba", ojo="calm")) + notasv(p, "tangara", 690, 1250, 1.5, "n0") + notasv(p, "tucan", 690, 1230, 1.4, "n1") + scrim(p, 790, 1040, .42, "#3a180c")
    js = CAM(p, 1.12, 1.0, 0, 0, 0, 0, "power2.out") + DOSJS(p, d, 8, (0, 1, 2)) + BLINK(f"{p}v", (.4, 1.9)) + FT(f"#{p}v-head", {"rotation": 0, "svgOrigin": "0 -170"}, {"rotation": -7, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .5) + SILBA(p, "tangara", t, "n0", 1.0, .5) + SILBA(p, "tucan", 2.56, "n1", 1.0, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 38 · de niño fue el mejor con la resortera (tarros que caen uno tras otro)
def s38():
    p = "s38"; d = DUR[p]; z = 2.2; ex, ey = 250, 1800; hx, hy = ex + z * 108, ey - z * 194; tr = T(p, 15, 7, -.1); ts = (.42, round(tr, 3), round(min(d - .55, tr + .62), 3))
    s = PUEBLO(p, "sv_ayer", None, casas=((560, 1610, .8, 0), (900, 1600, .9, 3))) + scrim(p, 790, 1080, .5, "#2a1a08") + '<path d="M690 1560 V1840 M1000 1550 V1840" stroke="#5a3c20" stroke-width="34" stroke-linecap="round"/><path d="M620 1590 H1120" stroke="#7a5430" stroke-width="40" stroke-linecap="round"/><path d="M620 1580 H1120" stroke="#a87c4a" stroke-width="8" stroke-linecap="round"/>'
    s += "".join(f'<g transform="translate({x},1570)"><g class="{p}-ta{k}"><rect x="-38" y="-108" width="76" height="108" rx="8" fill="{c}"/><rect x="-38" y="-78" width="76" height="46" fill="#f0dca8"/><ellipse cy="-108" rx="38" ry="11" fill="#e8e0c8"/><ellipse cy="-108" rx="28" ry="7" fill="#6a5a40"/></g></g>' for k, (x, c) in enumerate(((730, "#a85a3a"), (870, "#7a7a4a"), (1000, "#9a4a3a"))))
    s += ETSA(f"{p}a", p, ex, ey, z, face="side", quien="nino", ojo="firme", boca="risa") + f'<g class="{p}-re">{RESORT(hx + 10, hy + 6, 1.05)}</g>' + "".join(f'<circle class="{p}-pi{k}" cx="0" cy="0" r="13" fill="#4a3a28" opacity="0"/>' for k in range(3)) + "".join(estrella_g(p, x, 1510, f"im{k}") for k, x in enumerate((730, 870, 1000)))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + DOSJS(p, d, 8, (0, 1, 2)) + SET(f"#{p}a-aR", {"rotation": -92, "svgOrigin": "0 0"}, 0) + FT(f"#{p}a-aL", {"rotation": -58, "svgOrigin": "0 0"}, {"rotation": -80, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, .1) + BLINK(f"{p}a", (.9,))
    for k, t in enumerate(ts):
        x = (730, 870, 1000)[k]; js += FT(f".{p}-pi{k}", {"x": hx + 20, "y": hy - 170, "opacity": 0}, {"x": x, "y": 1510, "opacity": 1, "duration": .13, "ease": "none"}, round(t - .13, 3)) + TO(f".{p}-pi{k}", {"opacity": 0, "duration": .04}, t) + FT(f".{p}-ta{k}", {"x": 0, "y": 0, "rotation": 0, "svgOrigin": "0 -54"}, {"x": 90 + 20 * k, "rotation": 260, "duration": .5, "ease": "power1.out"}, t) + TO(f".{p}-ta{k}", {"y": 420, "duration": .5, "ease": "power2.in"}, round(t + .02, 3)) + FT(f".{p}-im{k}", {"opacity": 0, "scale": .3, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1, "duration": .1, "yoyo": True, "repeat": 1}, t)
    _GOLPES.extend((round(ST[p] + t, 3), "tarro") for t in ts)
    return wrap(p, s, js)
_GOLPES = []
def estrella_g(p, x, y, cls): return f'<g transform="translate({x},{y})"><g class="{p}-{cls}" opacity="0"><path d="M0 -70 L14 -20 L64 -34 L26 6 L58 50 L10 30 L-14 72 L-20 24 L-68 30 L-30 0 L-60 -44 L-14 -22Z" fill="#fff0b0"/></g></g>'

# ---------------------------------------------------------------- 39 · tan bueno… que en su calle ya no cantaba nadie (el cable se vacía)
def s39():
    p = "s39"; d = DUR[p]; av = (("jilguero", 180, 1.2, 1), ("tangara", 370, 1.25, 1), ("loro", 560, 1.1, -1), ("gallito", 745, 1.1, -1), ("paloma", 920, 1.15, -1)); y0 = lambda x: 700 + 46 * math.sin((x + 40) / 1160 * math.pi)
    s = PUEBLO(p, "sv_ayer", None, casas=((170, 1640, 1.35, 0), (560, 1620, 1.15, 2), (930, 1640, 1.35, 3)), sol=None) + '<path d="M40 1640 V600 M1050 1640 V600" stroke="#4a3420" stroke-width="26"/><path d="M-10 690 H92 M1000 690 H1100" stroke="#4a3420" stroke-width="18"/>' + f'<path d="M-60 {y0(0) - 20:.0f} Q540 800 1140 {y0(0) - 20:.0f}" stroke="#2a1c10" stroke-width="7" fill="none"/>' + scrim(p, 800, 1080, .5, "#2a1a08") + scrim(p + "b", 230, 480, .34, "#2a1a08")
    yc = lambda x: (lambda t_: (1 - t_) ** 2 * (y0(0) - 20) + 2 * t_ * (1 - t_) * 800 + t_ ** 2 * (y0(0) - 20))((x + 60) / 1200)
    s += "".join(f'<g class="{p}-av{k}">{AVE(f"{p}a{k}", b, x, round(yc(x)), z, f)}</g>{pluma_c(x, 0, 1.0, 14 * (-1) ** k, b, f"{p}-p{k}")}' for k, (b, x, z, f) in enumerate(av)) + ETSA(f"{p}n", p, 540, 1860, 1.5, face="back", quien="nino") + f'<g class="{p}-re">{RESORT(540 + 62 * 1.5, 1860 - 230, .62, 20)}</g>'
    html, css, jn = TITLE_ONE(p, "SILENCIO", 292, 170, "#f6e6c0", T(p, 15, 14, -.05), d - .47)
    ts = (.3, .72, round(T(p, 15, 10, .05), 3), round(T(p, 15, 13, -.05), 3), round(T(p, 15, 15), 3)); js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + DOSJS(p, d, 8, (0, 1, 2)) + SET(f"#{p}n-aR", {"rotation": -30, "svgOrigin": "0 0"}, 0) + jn
    for k, t in enumerate(ts):
        b, x, z, f = av[k]; js += AVEJS(f"{p}a{k}", t, .07 * k) + TO(f".{p}-av{k}", {"opacity": 0, "duration": .14, "ease": "none"}, t) + CAEPL(f".{p}-p{k}", t, max(.7, d - t), round(yc(x)) - 90, round(yc(x)) + 560, 36, 40, 2)
        if k < 4: _CANTOS.append((round(ST[p] + max(0, t - .3), 3), b, .5, round((x - 540) / 700, 2)))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 40 · no podía devolverlos (la misma resortera, años después)
def s40():
    p = "s40"; d = DUR[p]; a, b = MANOP(f"{p}m", 500, 1540, 1.55, sk=PIELV, sk2=PIELV2, tela=CAMV, vieja=True)
    s = DENTRO(p, arbol=None) + DARK(.5, "#1c0a06") + glowc(p, 520, 1400, 560, "#ffb45a", .5, 7, "bg") + scrim(p, 800, 1080, .4, "#1c0a06") + a + f'<g class="{p}-re">{RESORT(470, 1480, 1.6, -64, vieja=True)}</g>' + b
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + PULSE(f".{p}-bg", d, .6, .7) + FT(f".{p}-re", {"y": -8}, {"y": 8, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0) + FT(f"#{p}m", {"y": -5}, {"y": 6, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · pero se acordaba de cada canto (cierra los ojos y ahí están)
def s41():
    p = "s41"; d = DUR[p]; lz = (("jilguero", 170, 640, 1.1, 1), ("loro", 420, 500, 1.15, 1), ("gallito", 700, 540, 1.1, -1), ("tangara", 930, 690, 1.3, -1), ("tucan", 890, 1530, 1.15, -1))
    s = DENTRO(p, arbol=None) + DARK(.62, "#1c0a06") + glowc(p, 480, 1400, 760, "#ffb45a", .5, 7, "bg") + "".join(LUZAVE(f"{p}l{k}", p, b, x, y, z, f, f"lu{k}") + notasv(p, b, x + f * 60, y - 230, 1.1, f"n{k}", dir=f) for k, (b, x, y, z, f) in enumerate(lz)) + VIEJO(f"{p}v", p, 420, 2010, 2.55, ojo="cerr", boca="risa") + scrim(p, 800, 1080, .42, "#1c0a06")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + PULSE(f".{p}-bg", d, .6, .8) + FT(f"#{p}v-head", {"rotation": 2, "svgOrigin": "0 -170"}, {"rotation": -5, "duration": 1.3, "ease": "sine.inOut"}, .1)
    for k, (b, *_) in enumerate(lz): t = round(.2 + k * .3, 3); js += FT(f".{p}-lu{k}", {"opacity": 0, "y": 18}, {"opacity": .92, "y": 0, "duration": .35, "ease": "sine.out"}, t) + CANTAV(p, b, round(t + .1, 3), f"n{k}", .5, out=False); _CANTOS.append((round(ST[p] + t + .1, 3), b, .28, 0))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · así que silbaba uno. Y después otro
def s42():
    p = "s42"; d = DUR[p]; ta, tb = T(p, 17, 3, .26), T(p, 17, 6, .14)
    s = FUERA(p, viejo=VIEJO(f"{p}v", p, 470, 1660, 1.72, boca="silba", ojo="calm"), detras=RAMAG(-40, 560, 420, 640, 36, "sv_mini", 6, brom=False)) + LUZAVE(f"{p}l0", p, "tangara", 300, 622, 1.35, 1, "lu0") + LUZAVE(f"{p}l1", p, "tucan", 820, 1636, 1.0, -1, "lu1") + notasv(p, "tangara", 640, 1250, 1.5, "n0") + notasv(p, "tucan", 640, 1250, 1.5, "n1") + scrim(p, 790, 1040, .42, "#3a180c")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + DOSJS(p, d, 8, (0, 1, 2)) + BLINK(f"{p}v", (1.25,)) + SILBA(p, "tangara", ta, "n0", 1.0, .45) + SILBA(p, "tucan", tb, "n1", 1.0, .45) + "".join(FT(f"#{p}v-head", {"rotation": 0, "svgOrigin": "0 -170"}, {"rotation": -8, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "immediateRender": q == 0}, t) for q, t in enumerate((ta, tb))) + FT(f".{p}-lu0", {"opacity": 0}, {"opacity": .95, "duration": .25}, round(ta + .1, 3)) + TO(f".{p}-lu0", {"opacity": 0, "duration": .45}, round(tb - .05, 3)) + FT(f".{p}-lu1", {"opacity": 0}, {"opacity": .95, "duration": .22}, round(tb + .06, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · años, frente a un árbol vacío (hojas, flor amarilla, ramas peladas, hojas otra vez)
def s43():
    p = "s43"; d = DUR[p]; ar = (720, 1640, 1.12); est = (("#4f7a34", "#86b04a", 1), ("#e0a81e", "#ffdc4a", 1), ("#000000", "#000000", 0), ("#4f7a34", "#86b04a", 1)); q = (d - .5) / 3
    fu = "".join(f'<g class="{p}-e{k}">{ARBOLV(p, *ar, hojas=h, cols=(a, b), cls=f"av{k}")}</g>' for k, (a, b, h) in enumerate(est)); dia = "".join(f'<rect class="{p}-no{k}" x="370" y="460" width="640" height="1110" fill="#1a1238" opacity="0"/>' for k in range(3))
    s = DENTRO(p, arbol=None, fuera=fu + dia, sol=None) + VIEJO(f"{p}v", p, 250, 1990, 2.05, boca="silba") + scrim(p, 800, 1080, .46, "#2a1008")
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + DOSJS(p, d, 8, (0, 1, 2)) + "".join(FT(f".{p}-e{k}", {"opacity": 0}, {"opacity": 1, "duration": .22, "ease": "none"}, round(.12 + k * q, 3)) + TO(f".{p}-e{k - 1}", {"opacity": 0, "duration": .22, "ease": "none"}, round(.16 + k * q, 3)) + FT(f".{p}-no{k - 1}", {"opacity": 0}, {"opacity": .5, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, round(k * q - .15, 3)) for k in range(1, 4)) + BLINK(f"{p}v", (.7, 1.8)) + FT(f"#{p}v-head", {"rotation": 0, "svgOrigin": "0 -170"}, {"rotation": 5, "duration": d - .3, "ease": "sine.inOut"}, .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 44 · hasta que una mañana… (la ventana se abre)
def s44():
    p = "s44"; d = DUR[p]
    s = DENTRO(p, "sv_alba", arbol=(720, 1640, 1.12), sol=(860, 660, 70)) + f'<g class="{p}-os">{DARK(.55, "#140806")}</g>'
    hoja = lambda x, k: f'<g transform="translate({x},470)"><g class="{p}-h{k}"><rect x="{0 if k == 0 else -310}" y="0" width="310" height="1090" fill="#3f706c"/>' + "".join(f'<path d="M{(24 if k == 0 else -286)} {50 + q * 74} h262" stroke="#6aa49c" stroke-width="10"/><path d="M{(24 if k == 0 else -286)} {64 + q * 74} h262" stroke="#244644" stroke-width="10"/>' for q in range(14)) + f'<rect x="{0 if k == 0 else -310}" y="0" width="310" height="1090" fill="none" stroke="#244644" stroke-width="16"/></g></g>'
    s += hoja(380, 0) + hoja(1000, 1) + VIEJO(f"{p}v", p, 230, 1990, 2.05, ojo="calm") + scrim(p, 800, 1080, .46, "#1c1410")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + "".join(FT(f".{p}-h{k}", {"scaleX": 1, "svgOrigin": "0 0"}, {"scaleX": .1, "duration": .75, "ease": "power2.inOut"}, .12) for k in range(2)) + FT(f".{p}-os", {"opacity": 1}, {"opacity": 0, "duration": .8, "ease": "power1.inOut"}, .2) + FT(f".{p}-lp", {"opacity": 0}, {"opacity": 1, "duration": .8}, .3) + BLINK(f"{p}v", (1.1,)) + DOSJS(p, d, 6, (0, 1, 2))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 45 · …desde el árbol… (algo se mueve entre las hojas)
def s45():
    p = "s45"; d = DUR[p]; t = T(p, 18, 6, .06)
    s = defs(p, "sv_alba") + sky(p) + DOSEL(p, "sv_alba", 1300, 4, (190, 560, 80), layers=(0, 1, 2), step=150) + ARBOLV(p, 640, 2080, 1.95, hojas=1) + f'<g class="{p}-as" opacity="0">{AVE(f"{p}b", "tangara", 330, 1410, 1.7, -1)}</g><g class="{p}-hj">' + "".join(copaj(x, y, w, h, c, "#a4cc62", 90 + k, 7) for k, (x, y, w, h, c) in enumerate(((330, 1430, 440, 260, "#5f8f3c"), (590, 1470, 380, 210, "#55843a")))) + '</g>' + scrim(p, 790, 1080, .46, "#12301c")
    js = CAM(p, 1.0, 1.14, 0, 36, 0, -20, "power1.in") + DOSJS(p, d, 8, (0, 1, 2)) + VIENTO(f".{p}-avh", d, .6) + FT(f".{p}-as", {"y": 150}, {"y": 0, "duration": .4, "ease": "back.out(1.3)"}, t) + SET(f".{p}-as", {"opacity": 1}, t) + "".join(FT(f".{p}-hj", {"x": 0, "rotation": 0, "svgOrigin": "400 1360"}, {"x": 10, "rotation": 1.6, "duration": .08, "ease": "sine.inOut", "yoyo": True, "repeat": 3, "immediateRender": q == 0}, tt) for q, tt in enumerate((.22, round(max(.62, t - .1), 3)))) + LEAVESF(p, d)
    return wrap(p, s.replace(f'<g class="{p}-hj">', HOJF(p) + f'<g class="{p}-hj">'), js)
def HOJF(p, n=7): r = R(6); return "".join(f'<path class="{p}-hf{k}" d="M0 0 q14 -16 32 0 q-18 14 -32 0Z" fill="{"#a4cc62" if k % 2 else "#6f9f44"}" transform="translate(0,0)" opacity="0"/>' for k in range(n))
def LEAVESF(p, d, n=7, x0=330, y0=1330):
    r = R(9); return "".join(FT(f".{p}-hf{k}", {"x": x0 + r.randint(-160, 190), "y": y0 + r.randint(-60, 60), "rotation": r.randint(-90, 90), "opacity": 1}, {"x": x0 + r.randint(-240, 260), "y": 1900, "rotation": r.randint(100, 300), "duration": max(.6, d - .3 - .06 * k), "ease": "sine.in"}, round(.25 + .06 * k, 3)) for k in range(n))

# ---------------------------------------------------------------- 46 · …alguien le contestó (la misma frase, desde la rama)
def s46():
    p = "s46"; d = DUR[p]; t = T(p, 18, 7, -.12); t2 = round(90.33 - ST[p], 3)      # la segunda frase cae en el hueco de la voz, después de «contestó»
    s = DENTRO(p, "sv_alba", arbol=(860, 1700, 1.55), sol=None) + RAMAG(1010, 800, 560, 772, 34, "sv_alba", 7, brom=False) + glowc(p, 760, 640, 330, "#8fd6ff", .6, 7, "bg") + AVE(f"{p}b", "tangara", 780, 790, 1.55, -1) + notasv(p, "tangara", 690, 480, 1.4, "n0", dir=-1) + notasv(p, "tangara", 520, 330, 1.5, "n1", dir=-1) + VIEJO(f"{p}v", p, 260, 1990, 2.2, ojo="wow", boca="risa", look=3, ly=-3) + LAGR(p, 346, 1520, 1.3, "lg") + scrim(p, 806, 1080, .46, "#12201c")
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + DOSJS(p, d, 6, (0, 1, 2)) + AVEJS(f"{p}b", d, 0, 5) + PULSE(f".{p}-bg", d, .5, .8) + TRINO(p, f"{p}b", "tangara", t, "n0", .6, 780, .6, out=False) + TRINO(p, f"{p}b", "tangara", t2, "n1", 1.5, 780, .6, out=False) + FT(f"#{p}v-head", {"rotation": 4, "svgOrigin": "0 -170"}, {"rotation": -10, "duration": .4, "ease": "power2.out"}, round(t + .1, 3)) + FT(f".{p}-lg", {"opacity": 0, "y": -20}, {"opacity": 1, "y": 0, "duration": .3}, round(t + .5, 3)) + TO(f".{p}-lg", {"y": 70, "duration": .5, "ease": "sine.in"}, round(t + .8, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 47 · de lo que rompiste… (la resortera colgada; un pájaro se le posa encima)
def s47():
    p = "s47"; d = DUR[p]
    s = DENTRO(p, "sv_alba", arbol=(860, 1700, 1.3), sol=(560, 620, 60)) + glowc(p, 700, 1400, 520, "#ffd98a", .4, 7, "bg") + f'<g transform="translate(610,1532) rotate(78)">{RESORT(0, 0, 1.75, vieja=True)}</g>' + f'<g class="{p}-pl">{pluma_c(300, 1430, 2.0, 24, "tangara", glow=True)}</g>' + scrim(p, 800, 1080, .46, "#12201c")
    js = CAM(p, 1.0, 1.1, 0, -30, 0, -20) + DOSJS(p, d, 6, (0, 1, 2)) + VIENTO(f".{p}-avh", d, .6) + PULSE(f".{p}-bg", d, .6, .7) + FT(f".{p}-pl", {"y": -520, "x": 70, "rotation": 30, "svgOrigin": "300 1430"}, {"y": 0, "x": 0, "rotation": 0, "duration": d - .25, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 48 · ¿qué puedes devolver todavía? (la pluma sube y vuelve a ser pájaro)
def s48():
    p = "s48"; d = DUR[p]; t = .95; a, b = MANOP(f"{p}m", 470, 1690, 1.35)
    s = defs(p, "sv_alba") + sky(p) + DOSEL(p, "sv_alba", 1180, 91, None, layers=(0, 1, 2), step=130) + glowc(p, 540, 1340, 640, "#fff0b0", .8, 7, "bg") + a + f'<g class="{p}-pl">{pluma_c(480, 1540, 2.2, 10, "tangara", glow=True)}</g>' + b + f'<g class="{p}-vv" opacity="0">{MV(f"{p}v", AVEF(f"{p}va", "tangara"))}</g>' + "".join(sparkle(p, x, y, z, "spk") for x, y, z in ((330, 1240, 1.3), (760, 1200, 1.6), (400, 1120, 1.0), (700, 1420, 1.1))) + scrim(p + "b", 800, 1070, .46, "#0a3038")
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + DOSJS(p, d, 10, (0, 1, 2)) + FT(f".{p}-pl", {"y": 0, "opacity": 1}, {"y": -230, "duration": t, "ease": "sine.in"}, 0) + TO(f".{p}-pl", {"opacity": 0, "duration": .18}, round(t - .1, 3)) + FT(f".{p}-vv", {"opacity": 0}, {"opacity": 1, "duration": .16}, round(t - .08, 3)) + MOVE(f"{p}v", 480, 560, round(t - .1, 3), d, 1330, 620, .7, 1.9, "power1.out") + ALETEA(f"{p}va", d, .14) + PULSE(f".{p}-bg", d, .6, .6) + FT(f".{p}-spk", {"opacity": 0, "scale": .3, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1, "duration": .3, "stagger": .1, "yoyo": True, "repeat": 1}, t)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 49 · tarjeta final (una rama vacía a la que alguien vuelve)
def s49():
    p = "s49"; d = DUR[p]; tl = 1.75
    s = defs(p, "sv_noche") + sky(p) + stars(p, 5, 60, 900) + DOSEL(p, "sv_noche", 1430, 95, None, layers=(0, 1, 2), step=130) + DARK(.15, "#050a16") + glowc(p, 560, 1600, 330, "#8fd6ff", .5, 8, "bg") + RAMAG(-50, 1760, 1130, 1700, 54, "sv_noche", 12) + BADGE(p, 540, 654, .36)
    s += f'<g class="{p}-vu">{MV(f"{p}v", AVEV(f"{p}va", "tangara", flip=-1))}</g><g class="{p}-po" opacity="0"><g class="{p}-pr">{AVE(f"{p}b", "tangara", 560, 1728, 1.5, -1)}</g></g>' + notasv(p, "tangara", 470, 1460, 1.2, "n0", dir=-1)
    html = (f'<div id="{p}-top"><span>¿QUÉ PUEDES DEVOLVER?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 56, "#9fdcff") + TITLE_CSS(f"#{p}-name", 1110, 92) + f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + DOSJS(p, d, 8, (0, 1, 2)) + PULSE(f".{p}-bg", d, .45, .9) + MOVE(f"{p}v", 1200, 590, .6, tl, 1360, 1600, 1.3, 1.3, "sine.out") + VUELA(f"{p}va", tl, .1) + TO(f".{p}-vu", {"opacity": 0, "duration": .04}, tl) + FT(f".{p}-po", {"opacity": 0}, {"opacity": 1, "duration": .04}, tl) + FT(f".{p}-pr", {"y": -14}, {"y": 0, "duration": .25, "ease": "back.out(2)"}, tl) + AVEJS(f"{p}b", d) + TRINO(p, f"{p}b", "tangara", 2.35, "n0", 1.2, 560, 1.0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2) + FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9) + TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)
