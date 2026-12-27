# =========================================================== ESCENAS 1–17 · el gancho, los shuar, Iwia, los dos soplos y la selva muda
FILA = (("tucan", 170, 1486, 1.3, 1), ("tangara", 420, 1476, 1.4, 1), ("loro", 668, 1468, 1.3, -1), ("gallito", 912, 1458, 1.3, -1))      # las aves de la rama (s01, s32, s49)
def FONDO_RAMA(p, pal="sv_alba", sol=(700, 700, 84)): return defs(p, pal) + sky(p) + DOSEL(p, pal, 1060, 3, sol)
# ---------------------------------------------------------------- 1 · una mañana, la selva amaneció en silencio (el coro se apaga ave por ave)
def s01():
    p = "s01"; d = DUR[p]; ts = T(p, 0, 6)
    alto = (("guacamayo", 905, 500, 1.2, -1), ("jilguero", 620, 540, 1.35, 1)); todas = FILA + alto
    s = DOSCAPAS(p, FONDO_RAMA(p) + RAMAG(1130, 462, 440, 566, 44, seed=4, brom=False) + RAMAG(-50, 1506, 1130, 1446, 62) + MARCOH(p, "sv_alba", 3, top=False)) + scrim(p, 780, 1080, .3, "#06302a")
    s += "".join(AVEQ(f"{p}a{k}", b, x, y, z, f) + notasv(p, b, x + f * 70 * z, y - 215 * z * AV[b]["s"], 1.15, f"n{k}", dir=f) for k, (b, x, y, z, f) in enumerate(todas))
    js = CAM(p, 1.06, 1.0, 0, 0, 0, 0, "sine.out") + DOSJS(p, d) + MARJS(p, d) + "".join(AVEJS(f"{p}a{k}", ts, .1 * k) for k in range(6))
    cor = ((0, .1), (4, .34), (2, .62), (5, .86), (1, 1.08), (3, 1.32), (0, 1.52), (4, 1.72), (2, 1.96), (5, 2.12)); ya = set()
    for k, t in cor: b, x = todas[k][:2]; js += TRINO(p, f"{p}a{k}", b, t, None if k in ya else f"n{k}", .8, x, .5); ya.add(k)
    js += "".join(MUDA(f"{p}a{k}", ts + .02 + q * .1, .12) for q, k in enumerate((1, 5, 0, 3, 4, 2))) + COLOR(p, ts + .05, 1, 0, .75)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 2 · ni un solo pájaro (la rama vacía; solo caen las plumas)
def s02():
    p = "s02"; d = DUR[p]
    s = GRIS(FONDO_RAMA(p, sol=None) + RAMAG(-50, 1506, 1130, 1446, 62) + MARCOH(p, "sv_alba", 3, top=False)) + scrim(p, 230, 700, .42, "#14181c") + scrim(p + "b", 800, 1080, .3, "#14181c")
    pl = (("tucan", 190, -30), ("tangara", 400, 16), ("jilguero", 560, -8), ("loro", 700, 30), ("gallito", 850, -20), ("guacamayo", 980, 12)); s += "".join(pluma_c(x, 0, 1.15, r_, k, f"{p}-p{q}", glow=True) for q, (k, x, r_) in enumerate(pl))
    html, css = TITLE2(p, "NI UN SOLO", "PÁJARO", 300, 158, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + DOSJS(p, d, 8) + MARJS(p, d) + "".join(CAEPL(f".{p}-p{q}", .02 + .05 * ((q * 5) % 6), d, 1090 + 60 * (q % 3), 1660 + 50 * ((q * 2) % 3), 34, 24, 2) for q in range(6)) + TIN(f"#{p}-t", .1, d - .47)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · y el culpable… (una sombra enorme con una caña larga)
def s03():
    p = "s03"; d = DUR[p]
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 11, luz=.3)) + DARK(.3, "#0a0e14") + glowc(p, 760, 1300, 700, "#ffdf9a", .4, 7, "bg") + f'<g class="{p}-so" opacity=".93">' + ETSA(f"{p}a", p, 330, 2000, 3.9, face="side", pose="sopla", alfa=24, L=250, sombra=False, tint="sil") + '</g>' + scrim(p, 790, 1080, .3)
    js = CAM(p, 1.0, 1.1, 0, -30, 0, 0) + SOTJS(p, d) + FT(f".{p}-so", {"x": -520}, {"x": 0, "duration": .75, "ease": "power2.out"}, 0) + FT(f"#{p}a-ar", {"rotation": 14, "svgOrigin": "4 -206"}, {"rotation": 0, "duration": 1.0, "ease": "power2.out"}, .1) + PULSE(f".{p}-bg", d, .6, .7)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 4 · …era un niño
def s04():
    p = "s04"; d = DUR[p]
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 11)) + glowc(p, 540, 1300, 620, "#ffd77a", .55, 7, "bg") + ETSA(f"{p}a", p, 540, 1840, 2.35, ojo="sad", pose="vara", L=560) + scrim(p, 780, 1060, .42)
    js = CAM(p, 1.12, 1.0, 0, 0, 0, 0, "power2.out") + SOTJS(p, d) + QUIETO(f"{p}a", d, (.75,)) + PULSE(f".{p}-bg", d, .6, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 5 · lo cuentan los shuar, en la Amazonía de Ecuador
def s05():
    p = "s05"; d = DUR[p]; c = SV["sv_alba"]
    s = defs(p, "sv_alba") + sky(p) + DOSEL(p, "sv_alba", 760, 9, (250, 660, 66), layers=(0, 1), step=130)
    s += f'<rect x="-60" y="1010" width="1200" height="960" fill="{c["cp"][2][0]}"/><linearGradient id="{p}-ri" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0c0"/><stop offset=".35" stop-color="#8fd6d8"/><stop offset="1" stop-color="#2f8fa8"/></linearGradient><path d="M560 968 C700 1010 760 1050 560 1110 C340 1176 130 1190 150 1290 C176 1400 460 1420 400 1560 C350 1690 120 1760 60 1960 L600 1960 C560 1800 700 1640 640 1510 C580 1390 330 1370 340 1290 C350 1220 640 1190 760 1120 C850 1060 800 1000 660 966Z" fill="url(#{p}-ri)"/>'
    s += f'<g class="{p}-rf">' + "".join(f'<path d="M{x} {y} q{w / 2:.0f} -8 {w} 0" stroke="#fff" stroke-width="5" fill="none" opacity=".55" stroke-linecap="round"/>' for x, y, w in ((590, 1052, 70), (420, 1172, 90), (190, 1290, 80), (330, 1420, 110), (450, 1540, 120), (330, 1690, 140), (230, 1820, 160), (420, 1880, 120))) + '</g>'
    r = R(5); s += "".join(copaj(x, y, w, w * .5, mez(c["cp"][2][0], c["cp"][3][0], q), c["cp"][2][1], 60 + k) for k, (x, y, w, q) in enumerate(((60, 1140, 230, .2), (230, 1110, 190, .1), (930, 1150, 260, .2), (1060, 1240, 260, .4), (30, 1420, 260, .5), (40, 1600, 230, .6), (560, 1290, 200, .3), (760, 1270, 230, .35), (980, 1390, 260, .5))))
    s += f'<ellipse cx="850" cy="1650" rx="300" ry="92" fill="#c9b26a" opacity=".75"/>' + JEA(p, 850, 1650, .98) + copaj(1080, 1880, 360, 200, c["cp"][3][0], c["cp"][3][1], 81) + copaj(700, 1960, 330, 170, c["cp"][3][0], c["cp"][3][1], 82) + MARCOH(p, "sv_alba", 5, top=False, right=False, s=.8) + scrim(p, 230, 640, .34, "#0a3a44") + scrim(p + "b", 790, 1080, .42, "#0a3a34")
    s += "".join(MV(f"{p}v{k}", AVEV(f"{p}v{k}a", b)) for k, b in enumerate(("guacamayo", "guacamayo", "loro")))
    html, css = TITLE2(p, "LOS SHUAR", "AMAZONÍA, ECUADOR", 296, 150, "#fff8e0", "#ffd45e"); css += f' #{p}-t .b {{ font-size:84px; }}'
    js = CAM(p, 1.0, 1.08, 0, 10, 0, 0) + DOSJS(p, d, 8, (0, 1)) + FT(f".{p}-rf", {"x": -12}, {"x": 14, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-hu", {"y": 14, "x": -4}, {"y": -22, "x": 12, "duration": d, "ease": "sine.out"}, 0) + MARJS(p, d, right=False) + TIN(f"#{p}-t", T(p, 1, 2, -.1), d - .47)
    js += "".join(MOVE(f"{p}v{k}", x0, x0 + 900, 0, d, y0, y0 - 130, z, z) + VUELA(f"{p}v{k}a", d, .19 + k * .02, k * .03) for k, (x0, y0, z) in enumerate(((-150, 1330, .62), (-330, 1390, .56), (-60, 1470, .46))))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · y ese niño era Etsa, el Sol
def SOLR(p, x, y, r, n=18, col=("#ffb92e", "#ff8f1f", "#ffe07a")):
    """sol grande con rayos que giran (.{p}-ry); color hondo para que se lean los subtítulos encima"""
    return glowc(p, x, y, r * 3.0, "#ffc04a", .8, 60, "sg") + f'<g transform="translate({x},{y})"><g class="{p}-ry">' + "".join(f'<path d="M{-r * .085:.0f} {-r * 1.1:.0f} L0 {-r * (1.62 if k % 2 else 1.4):.0f} L{r * .085:.0f} {-r * 1.1:.0f}Z" fill="{col[2 if k % 2 else 0]}" transform="rotate({k * 360 / n:.0f})"/>' for k in range(n)) + f'</g><circle r="{r}" fill="{col[0]}"/><circle r="{r * .84:.0f}" fill="{col[1]}" opacity=".55"/></g>'
def s06():
    p = "s06"; d = DUR[p]
    s = defs(p, "sv_ocaso") + sky(p) + SOLR(p, 540, 1130, 330) + DOSEL(p, "sv_alba", 1430, 21, layers=(2, 3), step=100, emerg=False, amp=.8) + ETSA(f"{p}a", p, 540, 1880, 2.5, ojo="calm") + MARCOH(p, "sv_alba", 6, top=False, s=.8) + scrim(p, 790, 1070, .5, "#5a1c10")
    html, css, jn = TITLE_ONE(p, "ETSA, EL SOL", 300, 160, "#fff3c0", T(p, 1, 13, -.14), d - .47)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + FT(f".{p}-ry", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 24, "duration": d, "ease": "none"}, 0) + PULSE(f".{p}-sg", d, .75, .8) + VIVO(f"{p}a", d, 1.4, 1.4, (1.0,)) + PAR(p, "c2", -8, 8, d) + MARJS(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · vivía con Iwia (de los pies del niño a la cara del gigante)
def s07():
    p = "s07"; d = DUR[p]
    s = defs(p, "sv_ocaso") + SOTO(p, "sv_ocaso", 1300, 7, near=False, luz=.35) + f'<g id="{p}-pan">' + IWIA(f"{p}i", p, 620, 1790, 2.0, -1, plumas=4) + ETSA(f"{p}a", p, 178, 1810, 1.25, face="side", look=2, ly=-3) + '</g>' + scrim(p, 780, 1080, .3)
    js = CAM(p, 1.0, 1.04, 0, 0, 0, 0) + SOTJS(p, d, near=False) + FT(f"#{p}-pan", {"y": -60}, {"y": 470, "duration": 1.15, "ease": "power2.inOut"}, .12) + IWJS(f"{p}i", d, .8) + BLINK(f"{p}a", (.35,))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · un gigante al que llamaba padre (de la mano, de espaldas)
def s08():
    p = "s08"; d = DUR[p]
    s = defs(p, "sv_ocaso") + sky(p) + DOSEL(p, "sv_ocaso", 1150, 4, (300, 1000, 130), layers=(0, 1, 2), step=130) + f'<path d="M-60 1690 Q540 1610 1140 1700 L1140 1980 L-60 1980Z" fill="#14122a"/><path d="M-60 1690 Q540 1610 1140 1700" stroke="#c06a6a" stroke-width="6" fill="none" opacity=".6"/>' + scrim(p, 790, 1080, .4)
    s += f'<g id="{p}-gr">' + IWIA(f"{p}i", p, 690, 1690, 1.2, face="back", tint="sil", bolsa=False, brazos=(14, -8)) + ETSA(f"{p}a", p, 236, 1690, 1.3, face="back", tint="sil") + '</g>'
    html, css, jn = TITLE_ONE(p, "IWIA", 296, 190, "#ffd9a0", .1, d - .47)
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + DOSJS(p, d, 10, (0, 1, 2)) + SET(f"#{p}a-aR", {"rotation": -97, "svgOrigin": "0 0"}, 0) + FT(f"#{p}i", {"rotation": -.9, "svgOrigin": "0 0"}, {"rotation": .9, "duration": .95, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + FT(f"#{p}a-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 11, "duration": .7, "ease": "sine.inOut"}, .4) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 9 · cada amanecer, el gigante le pedía lo mismo
def s09():
    p = "s09"; d = DUR[p]; tk = T(p, 3, 3)
    s = defs(p, "sv_alba") + SOTO(p, "sv_alba", 1300, 14, near=False) + IWIA(f"{p}i", p, 620, 2010, 1.8, -1, boca="abierta", plumas=3) + ETSA(f"{p}a", p, 170, 1840, 1.2, face="side", look=2, ly=-3, L=300) + scrim(p, 800, 1080, .4)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + SOTJS(p, d, near=False) + IWJS(f"{p}i", d, 1.0, 0) + "".join(FT(f"#{p}i-jw", {"y": -26}, {"y": 14, "duration": .15, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "immediateRender": q == 0}, round(tk + q * .33, 3)) for q in range(5)) + FT(f"#{p}i-head", {"rotation": -3, "svgOrigin": "0 100"}, {"rotation": 6, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, .3)
    js += FT(f"#{p}i-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -26, "duration": .7, "ease": "power2.out"}, tk) + QUIETO(f"{p}a", d, (.8, 2.1)) + FT(f"#{p}a-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -14, "duration": .5, "ease": "power2.out"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · «Tráeme pájaros»
def s10():
    p = "s10"; d = DUR[p]
    s = defs(p, "sv_ocaso") + SOTO(p, "sv_ocaso", 1300, 14, near=False, luz=.3) + glowc(p, 540, 1400, 800, "#ff9a3a", .45, 7, "bg") + IWIA(f"{p}i", p, 540, 3230, 2.35, boca="abierta", sombra=False, bolsa=False) + scrim(p, 800, 1080, .4, "#1a0a14")
    html, css = TITLE2(p, "«TRÁEME", "PÁJAROS»", 296, 176, "#f6f1de", "#ffb52e")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10, "power1.in") + SOTJS(p, d, near=False) + "".join(FT(f"#{p}i-jw", {"y": -24}, {"y": 18, "duration": .13, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "immediateRender": q == 0}, round(T(p, 3, 8) + t, 3)) for q, t in enumerate((0, .28, .56, .84, 1.12))) + PULSE(f".{p}-bg", d, .6, .6) + TIN(f"#{p}-t", .22, d - .47)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · Etsa salía con su cerbatana (la selva está llena)
def s11():
    p = "s11"; d = DUR[p]
    s = defs(p, "sv_dia") + SOTO(p, "sv_dia", 1240, 17) + RAMAG(-40, 560, 470, 640, 40, "sv_dia", 6) + AVE(f"{p}b0", "tangara", 330, 612, 1.35, 1) + AVE(f"{p}b1", "jilguero", 130, 580, 1.3, 1) + notasv(p, "tangara", 420, 440, 1.1, "n0") + notasv(p, "jilguero", 180, 400, 1.0, "n1") + scrim(p, 790, 1080, .46, "#06302a")
    s += MV(f"{p}v0", AVEV(f"{p}v0a", "guacamayo", flip=-1)) + MV(f"{p}a", ETSA(f"{p}a", p, face="side", pose="hombro", L=420)) + MARCOH(p, "sv_dia", 8, top=False, s=.8) + MV(f"{p}v1", AVEV(f"{p}v1a", "colibri"))
    js = CAM(p, 1.0, 1.06, 0, -16, 0, 0) + SOTJS(p, d, 18) + MOVE(f"{p}a", 330, 650, 0, d, 1760, 1760, 1.9, 1.9) + LEGS(f"{p}a", d, .56, 24, arms=(), bob=6) + BLINK(f"{p}a", (.7, 1.7)) + MARJS(p, d) + MOVE(f"{p}v0", 1180, 700, 0, d, 380, 300, .85, .85) + VUELA(f"{p}v0a", d, .2) + MOVE(f"{p}v1", 900, 860, 0, d, 1330, 1290, 1.0, 1.0) + VUELA(f"{p}v1a", d, .06, 0, 5)
    js += AVEJS(f"{p}b0", d) + AVEJS(f"{p}b1", d, .2) + TRINO(p, f"{p}b0", "tangara", .12, "n0", .9, 330) + TRINO(p, f"{p}b1", "jilguero", .72, "n1", .7, 130) + TRINO(p, f"{p}b0", "tangara", 1.35, None, .7, 330)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 12 y 13 · un soplo, y callaba uno · otro soplo, y callaba otro
def SOPLOESC(p, k, wt_, wc, lado, antes, despues, seed, ang=50):
    """Etsa sopla, el ave deja de cantar a media nota, pierde el color y con ella se apaga un poco la selva. lado 1: Etsa a la izquierda"""
    d = DUR[p]; t = T(p, *wt_, .04); tc = T(p, *wc, -.05); X = (lambda v: v) if lado == 1 else (lambda v: 1080 - v)
    s = DOSCAPAS(p, defs(p, "sv_dia") + SOTO(p, "sv_dia", 1240, seed, trunks=((X(20), 120),)) + RAMAG(X(1130), 640, X(560), 742, 46, "sv_dia", seed)) + scrim(p, 800, 1080, .46, "#08262a")
    bz = 1.55 / AV[k]["s"]; bx, by = X(800), 694; hx, hy = bx - lado * 34 * bz, by - 215 * bz * AV[k]["s"]
    s += AVEQ(f"{p}b", k, bx, by, bz, -lado) + notasv(p, k, hx - lado * 60, hy + 6, 1.35, "n0", dir=-lado) + pluma_c(bx, 0, 1.5, 10, k, f"{p}-pl", glow=True)
    ex, ey, es = X(235), 1810, 1.75; tx, ty = TIP(ex, ey, es, ang, lado, 210); ad, aj = AIRE(p, tx, ty, t, 1, -58 if lado == 1 else -122, L=430)
    s += ETSA(f"{p}a", p, ex, ey, es, lado, face="side", pose="sopla", alfa=ang, L=210, ojo="firme") + ad + MARCOH(p, "sv_dia", seed, top=False, s=.75, left=lado != 1, right=lado == 1, col=tuple(mez(q, "#1a2024", .55) for q in SV["sv_dia"]["hj"]))
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + SOTJS(p, d) + (MARJS(p, d, left=lado != 1, right=lado == 1)) + AVEJS(f"{p}b", t) + TRINO(p, f"{p}b", k, .03, "n0", 1.0, bx, .1) + SOPLO(f"{p}a", t, .26) + aj + BLINK(f"{p}a", (1.5,))
    js += FT(f"#{p}b", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -7, "duration": .09, "ease": "power2.out", "yoyo": True, "repeat": 1, "immediateRender": False}, round(t + .2, 3)) + MUDA(f"{p}b", t + .24, .14) + COLOR(p, tc, antes, despues, .5) + TO(f"#{p}bq", {"opacity": 0, "duration": .3, "ease": "none"}, round(tc + .3, 3)) + SET(f"#{p}b", {"opacity": 0}, round(t + .42, 3)) + CAEPL(f".{p}-pl", tc + .1, max(.9, d - tc - .1), by - 110, by + 760, 46, 34, 2)
    return wrap(p, s, js)
def s12(): return SOPLOESC("s12", "tangara", (4, 6), (4, 8), 1, 1.0, .62, 23)
def s13(): return SOPLOESC("s13", "guacamayo", (4, 11), (4, 13), -1, .62, .28, 29)

# ---------------------------------------------------------------- 14 · Iwia nunca se llenaba
def s14():
    p = "s14"; d = DUR[p]; r = R(4); ks = ("tangara", "guacamayo", "jilguero", "loro", "gallito", "tucan")
    s = GRIS(defs(p, "sv_ocaso") + SOTO(p, "sv_ocaso", 1300, 31, near=False, luz=.3), .7, .8) + glowc(p, 560, 1300, 820, "#ff9a3a", .3, 7, "bg") + IWIA(f"{p}i", p, 600, 2030, 1.8, plumas=9, ojo="hambre", boca="abierta") + scrim(p, 800, 1080, .42, "#160c12")
    s += "".join(pluma_c(x, y, z, a, ks[k % 6]) for k, (x, y, z, a) in enumerate([(r.randint(-10, 1090), 1890 - int(70 * math.sin(q / 26 * 3.1)) + r.randint(-20, 40), r.uniform(.8, 1.15), r.randint(-100, 100)) for q in range(27)])) + "".join(pluma_c(r.randint(80, 1000), 0, .8, r.randint(-40, 40), ks[k % 6], f"{p}-p{k}") for k in range(6))
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + SOTJS(p, d, near=False) + FT(f"#{p}i-bl", {"scale": 1, "svgOrigin": "0 -300"}, {"scale": 1.07, "duration": .42, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + FT(f"#{p}i-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -30, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, .1) + FT(f"#{p}i-jw", {"y": -20}, {"y": 16, "duration": .26, "ease": "sine.inOut", "yoyo": True, "repeat": 6}, 0)
    js += "".join(CAEPL(f".{p}-p{k}", .05 + k * .18, 1.2, 1050, 1780, 44, 40, 2) for k in range(6)) + PULSE(f".{p}-bg", d, .6, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · hasta que un día levantó la cerbatana…
def s15():
    p = "s15"; d = DUR[p]; t = T(p, 6, 4, -.08)
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 37)) + RAMAG(1130, 520, 560, 650, 46, "sv_alba", 9).replace("<g>", "<g>", 1) + scrim(p, 780, 1090, .56, "#10161c") + glowc(p, 400, 1400, 520, "#ffd77a", .3, 7, "bg") + ETSA(f"{p}a", p, 370, 1830, 2.05, face="side", pose="sopla", alfa=0, L=330, ojo="firme")
    s = s.replace(RAMAG(1130, 520, 560, 650, 46, "sv_alba", 9), GRIS(RAMAG(1130, 520, 560, 650, 46, "sv_alba", 9)))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + SOTJS(p, d) + FT(f"#{p}a-ar", {"rotation": 26, "svgOrigin": "4 -206"}, {"rotation": -54, "duration": .95, "ease": "power2.inOut"}, t) + PULSE(f".{p}-bg", d, .6, .8) + BLINK(f"{p}a", (.5, 2.1)) + PBREATH(f"{p}a", d, 3, 1.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · …y no había a quién apuntar (lo que se ve por la caña: ramas vacías)
def s16():
    p = "s16"; d = DUR[p]; cx, cy, q = 540, 1420, 326
    s = f'<rect width="1080" height="1920" fill="#0c0a0c"/><clipPath id="{p}-oj"><circle cx="{cx}" cy="{cy}" r="{q}"/></clipPath><g clip-path="url(#{p}-oj)"><g class="{p}-mira">' + GRIS(defs(p, "sv_alba") + f'<rect x="-900" y="600" width="2900" height="1400" fill="url(#{p}-sky)"/>' + "".join(copaj(x, 1800, 420, 210, SV["sv_alba"]["cp"][1][0], SV["sv_alba"]["cp"][1][1], 40 + k) for k, x in enumerate(range(-760, 1900, 300))) + "".join(RAMAG(x0, y0, x1, y1, w, "sv_alba", 40 + k) for k, (x0, y0, x1, y1, w) in enumerate(((-900, 1330, 40, 1450, 60), (20, 1560, 1000, 1420, 66), (820, 1300, 1900, 1400, 58))))) + '</g></g>'
    s += "".join(f'<circle cx="{cx}" cy="{cy}" r="{q + a}" fill="none" stroke="{c}" stroke-width="{w}"/>' for a, c, w in ((26, "#4a2a18", 54), (8, "#8a5630", 14), (70, "#2a160c", 38), (52, "#a8703e", 5))) + f'<circle cx="{cx}" cy="{cy}" r="{q}" fill="none" stroke="#000" stroke-width="60" opacity=".28"/>'
    html, css = TITLE2(p, "¿A QUIÉN", "APUNTAR?", 296, 168, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.05, 0, 0, 0, 0) + FT(f".{p}-mira", {"x": 560, "y": 20}, {"x": -20, "y": -30, "duration": .62, "ease": "power2.inOut"}, 0) + TO(f".{p}-mira", {"x": -600, "y": 26, "duration": .62, "ease": "power2.inOut"}, .84) + TO(f".{p}-mira", {"x": -330, "y": 0, "duration": .5, "ease": "sine.inOut"}, 1.62) + TIN(f"#{p}-t", .12, d - .47)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 17 · solo quedaba una paloma, Yápankam (lo único con color)
def s17():
    p = "s17"; d = DUR[p]
    s = GRIS(defs(p, "sv_alba") + sky(p) + DOSEL(p, "sv_alba", 1240, 41, None, layers=(0, 1, 2), step=120) + RAMAG(-50, 1566, 1130, 1500, 66, "sv_alba", 12) + MARCOH(p, "sv_alba", 9, top=False, s=.75)) + scrim(p, 230, 560, .4, "#14181c") + scrim(p + "b", 800, 1070, .34, "#14181c") + glowc(p, 560, 1330, 430, "#ffb09a", .55, 7, "bg") + AVE(f"{p}b", "paloma", 540, 1530, 2.0) + notasv(p, "paloma", 660, 1150, 1.3, "n0")
    html, css, jn = TITLE_ONE(p, "YÁPANKAM", 300, 176, "#ffc2b4", T(p, 7, 4, -.62), d - .47)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 0) + DOSJS(p, d, 8, (0, 1, 2)) + MARJS(p, d) + AVEJS(f"{p}b", d, 0, 5) + BLINKG(f"#{p}b-ey", (.5, 1.9), "12 -8") + TRINO(p, f"{p}b", "paloma", .35, "n0", 1.0, 560, .5) + PULSE(f".{p}-bg", d, .6, .9) + jn
    return wrap(p, s, js, html, css)
