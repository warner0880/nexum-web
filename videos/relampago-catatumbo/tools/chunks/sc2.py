# =========================================================== ESCENAS 14–29 · los cocuyos, las almas, el faro y la sequía de 2010
def _circ(cx, cy, rx, ry, a0=0, a1=360, n=26): return [(cx + rx*math.cos(math.radians(a0 + (a1 - a0)*k/n)), cy + ry*math.sin(math.radians(a0 + (a1 - a0)*k/n))) for k in range(n + 1)]
def _bz(*P, n=22): return [bez(*P, k/n) for k in range(n + 1)]
# ---------------------------------------------------------------- 14 · millones de cocuyos que se juntan cada noche (una columna de luz sale del monte)
def s14():
    p = "s14"; d = DUR[p]
    s = _MONTEV(p, 1500, 14, None) + '<rect y="1504" width="1080" height="440" fill="#0a2018"/>' + glowc(p, 540, 1480, 620, CUYO, .34, 4, "au") + COPAS_L(-60, 1140, 1560, col="#0c2a1e", seed=9, h=150)
    s += f'<g class="{p}-up">' + CUYOS(p, P_ESPIRAL(330, 540, 1600, 560, 180, 2.4, 110, 860, 14, (2.8, 7.4), 34), op=1) + '</g>' + f'<g class="{p}-u2">' + CUYOS(p, P_ESPIRAL(130, 540, 2100, 540, 900, 2.0, 200, 420, 15, (2.8, 6), 40), "cv", 4, k=1) + '</g>'
    s += COPAS_L(-60, 1140, 1700, col="#071a12", seed=5, h=150) + scrim(p, 740, 1090, .3, "#04140f") + BARI(f"{p}a", p, 420, 1800, 1.15, face="back") + BARI(f"{p}b", p, 600, 1806, 1.1, True, face="back") + helechos(p, 1960, 3, 12, "#061a10", "#2f6a40")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + LAGOJS(p, d) + CUYJS(p, d, amp=22, per=.7) + CUYJS(p, d, "cv", 4, amp=20, per=.6) + GLOWPULSE(f".{p}-au", d, .22, .5, .9) + SWAY(f".{p}-fern", 1.4, d, "540 1960")
    js += FT(f".{p}-up", {"y": 330, "opacity": .2}, {"y": -60, "opacity": 1, "duration": d, "ease": "power1.out"}, 0) + FT(f".{p}-u2", {"y": 300}, {"y": -520, "duration": d, "ease": "none"}, 0) + "".join(FT(f"#{p}{q}-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": r_, "duration": .8, "ease": "sine.inOut"}, .3) for q, r_ in (("a", 6), ("b", -7)))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · para honrar a los padres de la creación (dos figuras hechas de cocuyos sobre el monte)
def s15():
    p = "s15"; d = DUR[p]
    def fig(x, y, s_, lady):
        q = lambda a, b: (x + a*s_, y + b*s_); L = [[q(a, b) for a, b in _circ(0, 0, 62, 72)]]
        L += [[q(*t) for t in _bz((-26, 72), (-40, 110), (-130, 104), (-160, 190))], [q(*t) for t in _bz((26, 72), (40, 110), (130, 104), (160, 190))]]
        L += [[q(*t) for t in _bz((-160, 190), (-190, 380), (-210, 620), (-236, 860))], [q(*t) for t in _bz((160, 190), (190, 380), (210, 620), (236, 860))]]
        if lady: L += [[q(*t) for t in _bz((-60, -30), (-110, 60), (-104, 170), (-96, 260))], [q(*t) for t in _bz((60, -30), (110, 60), (104, 170), (96, 260))]]
        return L
    A, B = fig(372, 380, .98, False), fig(716, 424, .92, True)
    hands = [_bz((420, 640), (470, 720), (520, 760), (548, 772)), _bz((676, 650), (630, 730), (590, 764), (556, 772))]
    r = R(15); inside = [(372 + r.uniform(-1, 1)*(90 + .22*t), 540 + t, r.uniform(2, 3.8)) for t in (r.uniform(0, 640) for _ in range(90))] + [(716 + r.uniform(-1, 1)*(84 + .2*t), 580 + t, r.uniform(2, 3.8)) for t in (r.uniform(0, 600) for _ in range(90))]
    s = _MONTEV(p, 1380, 15, None) + glowc(p, 372, 620, 560, CUYO, .3, 4, "au") + glowc(p, 716, 660, 520, "#f0ffb0", .28, 5, "au") + CUYOS(p, inside, "cv", 4, k=1, op=.55) + CUYOS(p, P_LINEA(A + B + hands, 17, 15, (3.2, 6), 4))
    s += '<rect y="1384" width="1080" height="560" fill="#0a2018"/>' + _sierra(p, 1400, 190, "#0d2c22", "#4a8a60", "sr2") + COPAS_L(-60, 1140, 1500, col="#0c2a1e", seed=9, h=150) + COPAS_L(-60, 1140, 1660, col="#071a12", seed=5, h=170) + CUYOS(p, P_RECT(46, 20, 1060, 1360, 1860, 16, (3, 6)), "cw", 5, k=2) + scrim(p, 750, 1090, .34, "#04140f")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + LAGOJS(p, d) + CUYJS(p, d, amp=7, lo=.62, per=.6) + CUYJS(p, d, "cv", 4, amp=10, per=.7) + CUYJS(p, d, "cw", 5, amp=24, per=.7) + GLOWPULSE(f".{p}-au", d, .2, .42, 1.0) + FT(f".{p}-cu", {"opacity": .1, "y": 40}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · uno solo apenas alumbra una hoja
def s16():
    p = "s16"; d = DUR[p]
    s = defs(p, "cat_verde") + '<rect width="1080" height="1920" fill="#0b2016"/>' + "".join(f'<g transform="translate({x},{y}) rotate({r_}) scale({q})"><path d="M0 0 Q-120 -150 0 -420 Q120 -150 0 0Z" fill="#12382a"/><path d="M0 0 L0 -400" stroke="#1f5a40" stroke-width="7"/></g>' for x, y, r_, q in ((120, 760, -30, 1.3), (900, 640, 24, 1.4), (980, 1800, 40, 1.5), (60, 1860, -46, 1.4), (520, 560, 6, 1.1)))
    lf = "M-470 60 Q-300 -290 60 -300 Q330 -290 500 -60 Q330 190 20 210 Q-290 220 -470 60Z"
    s += f'<g id="{p}-lf"><g transform="translate(540,1370)"><path d="M-470 60 Q-620 150 -760 170" stroke="#2a6a3a" stroke-width="26" fill="none" stroke-linecap="round"/><path d="{lf}" fill="#2f8a44"/><path d="M-470 60 Q-300 -290 60 -300 Q330 -290 500 -60 Q100 -110 -470 60Z" fill="#46a656"/><path d="M-470 60 Q20 -70 500 -60" stroke="#1f5a30" stroke-width="10" fill="none"/>' + "".join(f'<path d="M{a} {b} Q{a + 60} {b - 90} {a + 130} {c}" stroke="#1f5a30" stroke-width="5" fill="none" opacity=".7"/><path d="M{a} {b} Q{a + 70} {b + 60} {a + 150} {e}" stroke="#1f5a30" stroke-width="5" fill="none" opacity=".7"/>' for a, b, c, e in ((-330, 18, -206, 146), (-180, -14, -262, 180), (-20, -38, -274, 186), (140, -52, -244, 160))) + f'</g>{COCUYO(f"{p}c", p, 560, 1350, 1.05, 62, 1.0, 420)}</g>'
    s += SOMBRA(p, 580, 1340, 780, .95, "#020a07", .4)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + COCJS(f"{p}c", d, .7, .55) + FT(f"#{p}-lf", {"rotation": -1.6, "svgOrigin": "-100 1540"}, {"rotation": 1.6, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + PULSE(f".{p}-sb", d, .9, .7) + FT(f"#{p}c", {"rotation": -5, "svgOrigin": "0 0"}, {"rotation": 6, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · todos juntos encienden el cielo
def s17():
    p = "s17"; d = DUR[p]
    s = LAGO(p, "cat_verde", 1400, 17, (540, 1370, 1000, 900), .3, None, 130, stars_n=60, cols=("#12323a", "#2a5a5a", "#6aa07a"), nk=dict(hot=ALTO)) + CUYOS(p, P_NUBE(300, 540, 1370, 1000, 900, 17, (2.6, 6.4))) + CUYOS(p, P_RECT(120, 0, 1080, 560, 1460, 18, (2, 4.6)), "cv", 5, k=1)
    s += f'<g opacity=".5">{CUYOS(p, [(x, y, r_) for x, y, r_ in P_RECT(60, 160, 920, 1430, 1800, 19, (2, 4))], "cw", 4, k=2)}</g>' + scrim(p, 740, 1100, .34, "#04140f") + PALAF(p, 180, 1700, .8, 2, pal="cat_verde") + PALAF(p, 900, 1730, .86, 0, flip=-1, pal="cat_verde")
    html, css, jn = TITLE_ONE(p, "TODOS JUNTOS", 300, 148, "#d6ff8a", .16, d - .72)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LAGOJS(p, d) + CUYJS(p, d, amp=16, per=.5) + CUYJS(p, d, "cv", 5, amp=26, per=.6) + CUYJS(p, d, "cw", 4, amp=8, per=.5) + DESTELLO(p, 0, [T(p, 6, 8, .0)], .3) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · los wayuu (La Guajira, al anochecer)
def s18():
    p = "s18"; d = DUR[p]
    s = LAGO(p, "cat_rosa", 1250, 18, (790, 1236, 400, 320), .4, None, 40, water=False, stars_n=30) + '<rect y="1250" width="1080" height="700" fill="#8a4a44"/><path d="M-20 1320 Q300 1270 620 1330 T1100 1300 L1100 1960 L-20 1960Z" fill="#6a3438"/><path d="M-20 1560 Q360 1490 700 1570 T1100 1540 L1100 1960 L-20 1960Z" fill="#3f1f2a"/>' + CARDON(900, 1580, 1.15, "#1f2a30", "#c88a7a") + CARDON(740, 1420, .5, "#2a2a38", "#c88a7a")
    s += WAYUU(f"{p}a", p, 360, 1760, 1.95, tint="dusk")
    html, css, jn = NOMBRE(p, "LOS WAYUU", 300, 150, "#ffd9a0", .16, d - .5)
    js = CAM(p, 1.0, 1.07, 0, -12, 0, -10) + LAGOJS(p, d) + DESTELLO(p, 0, [.4], .4, ref=False) + VIVO(f"{p}a", d, 1.4, 1.4, (.8,)) + FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -104, "duration": .45, "ease": "back.out(1.5)"}, .18) + FT(f"#{p}a-hairb", {"x": 0}, {"x": 12, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 19 · y los yukpa lo cuentan de otra manera (la sierra de Perijá)
def s19():
    p = "s19"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1240, 19, (250, 1190, 520, 430), .3, None, 0, water=False, stars_n=90) + _sierra(p, 1300, 330, "#16204a", "#6a7ac8", "sa", dx=60) + _sierra(p, 1440, 290, "#0e1636", "#46569c", "sb", dx=-90) + scrim(p, 740, 1100, .26, "#0c0a28") + '<path d="M-20 1640 Q300 1500 640 1560 T1100 1500 L1100 1960 L-20 1960Z" fill="#0a1026"/><path d="M-20 1640 Q300 1500 640 1560 T1100 1500" stroke="#5a6ab0" stroke-width="6" fill="none" opacity=".6"/>'
    s += YUKPA(f"{p}a", p, 420, 1740, 1.55) + YUKPA(f"{p}b", p, 690, 1756, 1.48, woman=True)
    html, css, jn = NOMBRE(p, "LOS YUKPA", 300, 150, "#ffd9a0", .26, d - .6)
    js = CAM(p, 1.0, 1.08, 0, 14, 0, -10) + LAGOJS(p, d) + PAR(p, "sa", -10, 10, d) + PAR(p, "sb", 12, -12, d) + DESTELLO(p, 0, [.45], .3, ref=False) + VIVO(f"{p}a", d, 1.4, 2.0, (.7,)) + VIVO(f"{p}b", d, 1.6, 1.8, (1.3,)) + TALK(f"{p}a", d, .3) + jn
    js += FT(f"#{p}a-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 122, "duration": .55, "ease": "back.out(1.5)"}, .3) + FT(f"#{p}b-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 40, "duration": .5, "ease": "back.out(1.5)"}, .8)
    return wrap(p, s, js, html, css)

ALMA_C, ALMA_K = "#ffcf8a", "#fff8e6"
def P_ALMAS(n, x0, x1, y0, y1, seed, r=(7, 13)): return P_RECT(n, x0, x1, y0, y1, seed, r)
# ---------------------------------------------------------------- 20 · son las almas de los muertos (luces tibias que se levantan del agua)
def s20():
    p = "s20"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1240, 20, (540, 1215, 900, 700), .2, None, 60, nk=dict(hot=ALTO)) + f'<g class="{p}-up">' + CUYOS(p, P_ALMAS(30, 60, 1020, 1200, 1900, 20), "al", 5, ALMA_C, ALMA_K, 1) + CUYOS(p, P_ALMAS(22, 120, 960, 1500, 2200, 23, (9, 16)), "am", 4, ALMA_C, ALMA_K, 2) + '</g>' + scrim(p, 740, 1100, .3, "#0c0a28")
    s += "".join(f'<g class="{p}-rp"><ellipse cx="{x}" cy="{y}" rx="{w}" ry="{w*.2:.0f}" fill="none" stroke="{ALMA_C}" stroke-width="4" opacity=".5"/></g>' for x, y, w in ((230, 1640, 70), (720, 1560, 60), (500, 1760, 84), (890, 1720, 66)))
    html, css, jn = TITLE_ONE(p, "LAS ALMAS", 300, 176, "#ffd9a0", .28, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LAGOJS(p, d) + DESTELLO(p, 0, [.8], .2, .8) + CUYJS(p, d, "al", 5, amp=16, per=1.0, lo=.6) + CUYJS(p, d, "am", 4, amp=20, per=1.1, lo=.6) + FT(f".{p}-up", {"y": 120}, {"y": -260, "duration": d, "ease": "sine.out"}, 0) + jn
    js += FT(f".{p}-rp", {"opacity": 0, "scale": .5, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1.4, "duration": .8, "ease": "power1.out", "stagger": .16, "yoyo": True, "repeat": 1}, .1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · que siguen brillando (las luces entran en la nube)
def s21():
    p = "s21"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1420, 21, (540, 1390, 1020, 980), .3, None, 60, nk=dict(hot=ALTO, bolts=())) + CUYOS(p, P_NUBE(70, 540, 1390, 900, 900, 21, (6, 12)), "al", 5, ALMA_C, ALMA_K, 1) + f'<g class="{p}-up">' + CUYOS(p, P_ESPIRAL(26, 540, 1800, 540, 900, 1.2, 420, 200, 22, (7, 12), 30), "am", 4, ALMA_C, ALMA_K, 2) + '</g>' + scrim(p, 750, 1100, .34, "#0c0a28")
    js = CAM(p, 1.04, 1.16, 0, 0, 0, 0) + LAGOJS(p, d) + DESTELLO(p, 0, [.4], .3, .85, bolt=False) + CUYJS(p, d, "al", 5, amp=10, per=.7, lo=.5) + CUYJS(p, d, "am", 4, amp=14, per=.8, lo=.6) + FT(f".{p}-up", {"y": 160}, {"y": -320, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · unos ven gratitud (los barí, manos en alto bajo los cocuyos)
def s22():
    p = "s22"; d = DUR[p]
    s = _MONTEV(p, 1360, 22, None) + '<rect y="1364" width="1080" height="580" fill="#0a2018"/>' + COPAS_L(-60, 1140, 1430, col="#0c2a1e", seed=9, h=140) + PLAYA(p, 1640, "cat_verde", 5, 0, sand="#14301f") + glowc(p, 540, 620, 640, CUYO, .32, 4, "au") + CUYOS(p, P_RECT(130, 40, 1040, 240, 1000, 22, (3, 7.6))) + scrim(p, 750, 1090, .3, "#04140f")
    s += BARI(f"{p}a", p, 380, 1810, 2.0) + BARI(f"{p}b", p, 720, 1830, 1.92, True)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -20) + LAGOJS(p, d) + CUYJS(p, d, amp=26, per=.6) + GLOWPULSE(f".{p}-au", d, .2, .45, .8) + VIVO(f"{p}a", d, 1.2, 1.6, (1.1,)) + VIVO(f"{p}b", d, 1.4, 1.5, (.9,)) + SWAY(f".{p}-gr", 1.4, d, "540 1935") + FT(f".{p}-cu", {"y": -30}, {"y": 40, "duration": d, "ease": "sine.inOut"}, 0)
    js += "".join(FT(f"#{p}{q}-{a}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": r_, "duration": .6, "ease": "back.out(1.3)"}, .12 + .1*k) for k, q in enumerate("ab") for a, r_ in (("aL", 138), ("aR", -138)))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 23 · otros, a quienes ya se fueron (la abuela junto al chinchorro vacío, donde se posa una luz)
def CHINCHORRO(i, p, x, y, s=1.0, col="#c8604a", col2="#ffd9a0"):
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-330" y="-430" width="26" height="436" rx="8" fill="#2c1c18"/><rect x="304" y="-430" width="26" height="436" rx="8" fill="#2c1c18"/><path d="M-330 -430 L-330 6 M304 -430 L304 6" stroke="#7a5a48" stroke-width="6" opacity=".6"/><ellipse cx="0" cy="8" rx="260" ry="14" fill="#000" opacity=".3"/>'
    g += f'<g id="{i}"><path d="M-312 -392 L-232 -300 M308 -392 L232 -300" stroke="#e8d0a8" stroke-width="7"/><path d="M-240 -306 Q0 -30 240 -306 Q210 -250 170 -214 Q0 -80 -170 -214 Q-210 -250 -240 -306Z" fill="{col}"/><path d="M-240 -306 Q0 -100 240 -306 Q0 -30 -240 -306Z" fill="{col}" opacity=".75"/>' + "".join(f'<path d="M{-200 + q*36} {-262 + (1 - ((q - 5.5)/5.5)**2)*104:.0f} l0 46" stroke="{col2}" stroke-width="6" opacity=".8"/>' for q in range(12)) + f'<path d="M-240 -306 Q0 -30 240 -306" stroke="{col2}" stroke-width="6" fill="none" stroke-dasharray="4 14" stroke-linecap="round"/></g></g>'
    return g
def s23():
    p = "s23"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1210, 23, (760, 1190, 520, 420), .26, None, 50) + scrim(p, 740, 1100, .26, "#0c0a28") + MUELLE(p, 1600, h=360) + glowc(p, 640, 1430, 420, ALMA_C, .5, 5, "au") + CHINCHORRO(f"{p}h", p, 640, 1720, 1.15)
    s += f'<g class="{p}-lz">{glowc(p, 640, 1440, 170, ALMA_C, .95, 6, "lz2")}<circle cx="640" cy="1440" r="20" fill="{ALMA_K}"/></g>' + WAYUU(f"{p}a", p, 250, 1790, 1.72, old=True, col="#3a7a8a", col2="#245058")
    js = CAMAT(p, 540, 1200, 1.0, 1.14, 600, 1360, 560, 1240) + LAGOJS(p, d) + DESTELLO(p, 0, [1.35], .26, .8) + VIVO(f"{p}a", d, 1.4, 1.8, (.9, 2.1)) + SWAY(f"#{p}h", 2.2, 1.3, "0 -420") + GLOWPULSE(f".{p}-au", d, .3, .6, .9) + GLOWPULSE(f".{p}-lz2", d, .6, 1.0, .7)
    js += FT(f".{p}-lz", {"y": -330, "x": 90, "opacity": 0}, {"y": 0, "x": 0, "opacity": 1, "duration": 1.1, "ease": "sine.inOut"}, .1) + FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -76, "duration": .8, "ease": "sine.inOut"}, .5) + FT(f"#{p}a-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 6, "duration": .8, "ease": "sine.inOut"}, .4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 24 · y los navegantes, perdidos en la noche (una piragua de vela entre la niebla)
def s24():
    p = "s24"; d = DUR[p]
    s = LAGO(p, "cat_teal", 1230, 24, None, stars_n=26, sierra=0) + MV(f"{p}k", PIRAGUA(f"{p}b", p, MARINO(f"{p}m", p, -196, 10, .72, "side"))) + AGUA(p, 1676, "cat_teal", amp=20, op=.96) + NIEBLAS(p, 6, 24, 1080, 1620, .34, "#7ab8bc") + scrim(p, 740, 1100, .24, "#021016")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LAGOJS(p, d) + AGUAJS(p, d, amp=80) + MOVE(f"{p}k", 500, 590, 0, d, 1650, 1642, .88, .88) + PIRJS(f"{p}b", d, 3.0, 1.2) + NIEBLASJS(p, d) + FLK(f".{p}-{p}blt", d, .6, .95, .15, 3) + BLINK(f"{p}m", [.9, 2.2])
    js += FT(f"#{p}m-head", {"rotation": -9, "svgOrigin": "0 40"}, {"rotation": 12, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, .2) + FT(f"#{p}m-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -138, "duration": .6, "ease": "back.out(1.4)"}, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · veían un camino (el relámpago tiende un sendero de luz hasta la proa)
def s25():
    p = "s25"; d = DUR[p]
    s = LAGO(p, "cat_teal", 1180, 25, (760, 1165, 560, 470), .3, None, 40, stars_n=60, cols=("#12243f", "#234a66", "#4a7f94"))
    W_ = "".join(f'<rect class="{p}-ph" x="{760 - 430*f - (40 + 210*f)/2:.0f}" y="{1196 + 440*f:.0f}" width="{40 + 210*f:.0f}" height="{9 + 13*f:.0f}" rx="8" fill="{WARMC}" opacity="0"/>' for f in (k/13 for k in range(14)))
    s += W_ + scrim(p, 740, 1090, .26, "#021016") + MV(f"{p}k", PIRAGUA(f"{p}b", p, MARINO(f"{p}m", p, -196, 10, .72, "side"))) + AGUA(p, 1790, "cat_teal", amp=16, op=.96)
    js = CAM(p, 1.0, 1.08, 0, -14, 0, -6) + LAGOJS(p, d) + AGUAJS(p, d, amp=60) + DESTELLO(p, 0, [.18], .3, hold=.1) + FT(f".{p}-ph", {"opacity": 0, "scaleX": .3, "transformOrigin": "50% 50%"}, {"opacity": .85, "scaleX": 1, "duration": .3, "ease": "power2.out", "stagger": .045}, .24) + MOVE(f"{p}k", 270, 320, 0, d, 1764, 1756, .82, .82) + PIRJS(f"{p}b", d, 2.0, 1.2)
    js += FT(f"#{p}m-aR", {"rotation": -20, "svgOrigin": "0 0"}, {"rotation": -112, "duration": .4, "ease": "back.out(1.6)"}, .4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 26 · lo llamaron el Faro de Maracaibo
def s26():
    p = "s26"; d = DUR[p]
    beam = lambda a, k: f'<g class="{p}-bm{k}"><path d="M0 0 L-1500 {-a} L-1500 {a}Z" fill="url(#{p}-bg)"/><path d="M0 0 L1500 {-a} L1500 {a}Z" fill="url(#{p}-bg)"/></g>'
    s = LAGO(p, "cat_teal", 1250, 26, (540, 1232, 700, 470), .4, None, 40, stars_n=80, cols=("#12243f", "#234a66", "#4a7f94"), nk=dict(hot=((-.1, .5, .36), (.12, .7, .3))))
    i0 = s.index(f'<g class="{p}-nu0"'); s = s[:i0] + f'<defs><radialGradient id="{p}-bg" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1200"><stop offset="0" stop-color="{HOTC}" stop-opacity=".6"/><stop offset="1" stop-color="{WARMC}" stop-opacity="0"/></radialGradient></defs><g transform="translate(540,960)">{beam(120, 0)}</g>' + s[i0:]
    s += scrim(p, 750, 1090, .3, "#021016") + MV(f"{p}k", PIRAGUA(f"{p}b", p, MARINO(f"{p}m", p, -196, 10, .72, "side"))) + AGUA(p, 1800, "cat_teal", amp=16, op=.96)
    html, css = TITLE2(p, "FARO DE", "MARACAIBO", 292, 150, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -6) + LAGOJS(p, d) + AGUAJS(p, d, amp=60) + DESTELLO(p, 0, [.35, 1.6], .4) + FT(f".{p}-bm0", {"rotation": -24, "svgOrigin": "0 0"}, {"rotation": 16, "duration": d, "ease": "sine.inOut"}, 0) + MOVE(f"{p}k", 260, 560, 0, d, 1772, 1758, .7, .7) + PIRJS(f"{p}b", d, 2.0, 1.2) + TIN(f"#{p}-t", .5, d - .62)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · pero en 2010, en plena sequía
def s27():
    p = "s27"; d = DUR[p]
    s = LAGO(p, "cat_seca", 1230, 27, None, stars_n=0, water=False, fogs=False, sierra=60, sun_xy=(880, 790, 84)) + rays(p, 880, 790, 7, "#fff3c9", .12, 80, 1800) + SEQUIA(p, 1230) + scrim(p, 740, 1120, .62, "#4a2a10") + scrim(p, 200, 540, .4, "#5a3210").replace(f"{p}-scr", f"{p}-scr2")
    s += f'<g transform="translate(330,1640) rotate(-9)">{curiara(f"{p}c", p, "", 300)}</g><path d="M860 1560 Q850 1400 880 1290 M872 1400 Q930 1350 960 1290 M866 1460 Q810 1410 790 1350 M930 1346 L980 1350" stroke="#4a2e18" stroke-width="20" fill="none" stroke-linecap="round"/><ellipse cx="870" cy="1566" rx="90" ry="12" fill="#000" opacity=".25"/>' + VEC(f"{p}m", p, 640, 1740, 1.4, 0, "front", "sad")
    s += "".join(f'<path class="{p}-ht" d="M{x} 1220 q18 -40 0 -80 t0 -80" stroke="#fff2c8" stroke-width="7" fill="none" opacity=".5" stroke-linecap="round"/>' for x in (140, 330, 520, 960))
    html, css, jn = TITLE_ONE(p, "2010", 292, 210, "#fff0c8", T(p, 10, 2, -.14), d - .5)
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -20) + LAGOJS(p, d) + FT(f".{p}-ht", {"y": 20, "opacity": 0}, {"y": -46, "opacity": .55, "duration": 1.1, "ease": "sine.inOut", "stagger": .2, "yoyo": True, "repeat": 1}, 0) + VIVO(f"{p}m", d, 1.4, 2.2, (.8, 2.0)) + FT(f"#{p}m-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 156, "duration": .7, "ease": "power2.out"}, .6) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · el faro dejó de verse (la nube se borra; el marinero mira y no hay nada)
def s28():
    p = "s28"; d = DUR[p]
    s = LAGO(p, "cat_apag", 1230, 28, (560, 1212, 760, 620), .1, None, 50, stars_n=60, cols=("#0a0f26", "#141c40", "#2a3464"), nk=dict(hot=ALTO)) + MUELLE(p, 1580, h=380) + MARINO(f"{p}m", p, 380, 1800, 1.75, "back") + VEC(f"{p}n", p, 660, 1812, 1.95, 4, "back")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LAGOJS(p, d) + FT(f".{p}-nu0", {"opacity": .9}, {"opacity": 0, "duration": 1.1, "ease": "sine.inOut"}, .35) + FT(f".{p}-nr0", {"opacity": .4}, {"opacity": 0, "duration": .7, "ease": "sine.out"}, .1) + FT(f".{p}-nl0", {"opacity": .75}, {"opacity": .03, "duration": .8, "ease": "sine.out"}, .1)
    js += FT(f"#{p}m-aR", {"rotation": -150, "svgOrigin": "0 0"}, {"rotation": -8, "duration": .7, "ease": "power1.inOut"}, .95) + PBREATH(f"{p}m", d, 4, 1.4) + FT(f"#{p}m-head", {"y": 0}, {"y": 9, "duration": .6, "ease": "sine.inOut"}, 1.0) + FT(f"#{p}n-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -14, "duration": .5, "ease": "sine.inOut"}, 1.1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 29 · pasaron semanas (las lunas pasan sobre el lago a oscuras)
def s29():
    p = "s29"; d = DUR[p]
    s = LAGO(p, "cat_apag", 1230, 29, None, stars_n=90, sierra=50) + LUNAS(p, 600, 7, 56) + PALAF(p, 760, 1560, 1.15, 3, True, pal="cat_apag") + PASAR(p, -20, 560, 1560, 1.1) + PESCA(f"{p}k", p, tint=None)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -6) + LAGOJS(p, d) + FT(f".{p}-lu", {"opacity": 0, "y": 26}, {"opacity": 1, "y": 0, "duration": .26, "ease": "power2.out", "stagger": .15}, .04) + FT(f".{p}-win", {"opacity": .9}, {"opacity": .3, "duration": .2, "ease": "none", "yoyo": True, "repeat": 5}, .1) + MOVE(f"{p}k", 330, 350, 0, d, 1770, 1766, .8, .8) + ROCK(f"{p}kc", d, 1.4, .8)
    return wrap(p, s, js)
