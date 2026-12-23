# =========================================================== ESCENAS 39–54 · la minihistoria del ciego que vendía flores y el cierre
CEM = ((190, 1660, 170), (830, 1790, 200))
def NOCHE_AMB(p, gy=1500, gs=1.2, open_=.35, seed=39, campos=True):
    """la puerta del cementerio con luz ámbar: el decorado de la minihistoria"""
    return defs(p, "g_amb") + sky(p, "g_amb") + stars(p, seed, 50, 800) + (CAMPOS(p, gy - 30, "g_amb", 6, 7) if campos else "") + REJAC(p, 540, gy, gs, "g_amb", open_) + TIERRAG(p, gy, "g_amb", 540, seed, CEM)

# ---------------------------------------------------------------- 39 · tarjeta MINIHISTORIA
def s39():
    p = "s39"; d = DUR[p]; a, b = PUESTO(p, 540, 1760, 1.25)
    s = NOCHE_AMB(p) + a + b + DARK(.5, "#1c0a08") + BADGE(p, 540, 520, .34) + scrim(p, 780, 1260, .6, "#1c0a08")
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1074, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + FLK(f".{p}-fz", d, .6, .95, .14, 3) + FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 40 · un ciego vendía flores (las conoce por el olor)
def s40():
    p = "s40"; d = DUR[p]
    s = NOCHE_AMB(p, 1330, 1.05, 0, 40, False) + DARK(.22, "#1c0a08") + glowc(p, 800, 1080, 620, "#ffb35a", .5, 6, "fz") + CIEGO(f"{p}c", p, 540, 1850, 2.3) + "".join(f'<g class="{p}-f{k}">{BALDE(p, k, x, 1960, 2.1, q)}</g>' for k, (x, q) in enumerate(((110, "n"), (390, "v"), (700, "n"), (980, "v")))) + scrim(p, 780, 1060, .4, "#1c0a08")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + FLK(f".{p}-fz", d, .6, .95, .14, 3) + PBREATH(f"{p}c", d, 6, 1.0) + FT(f"#{p}c-head", {"rotation": -6, "svgOrigin": "0 40"}, {"rotation": 7, "duration": d, "ease": "sine.inOut"}, 0) + "".join(FT(f".{p}-bk{k}", {"rotation": -2, "svgOrigin": "0 -88"}, {"rotation": 3, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, k * .08) for k in range(4))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · en la puerta del cementerio (se abre el plano: dónde está el puesto)
def s41():
    p = "s41"; d = DUR[p]; a, b = PUESTO(p, 700, 1720, 1.15)
    s = NOCHE_AMB(p, 1480, 1.2, .3, 41) + a + b + BASTON(150, 1500, .86, 0) + CIEGO(f"{p}c", p, 262, 1790, 1.6) + scrim(p, 780, 1080, .42, "#1c0a08")
    js = CAMAT(p, 540, 1420, 1.3, 1.0, 540, 1200, 540, 1300, ease="power2.out") + FLK(f".{p}-fz", d, .6, .95, .14, 3) + PBREATH(f"{p}c", d, 4, 1.1) + FT(f"#{p}c-head", {"rotation": -5, "svgOrigin": "0 40"}, {"rotation": 6, "duration": d, "ease": "sine.inOut"}, 0) + "".join(FT(f".{p}-bk{k}", {"rotation": -2, "svgOrigin": "0 -88"}, {"rotation": 3, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, k * .09) for k in range(4))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · una noche, sus amigos vieron pasar… (los tres del sombrero de paja)
def s42():
    p = "s42"; d = DUR[p]
    s = CALLE_G(p, "g_amb", 42, 1460, [dict(x=-140, w=620, v=1, lit=(1,)), dict(x=540, w=640, v=0, lit=(0, 2))], hill=None, stars_n=50) + scrim(p, 780, 1090, .46, "#1c0a08")
    s += "".join(AMI(f"{p}{q}", p, x, y, 1.72, k, "side" if k != 1 else "front", ("surprised", "surprised", "calm")[k]) for k, (q, x, y) in enumerate((("t", 230, 1760), ("u", 540, 1800), ("v", 840, 1750)))) + LINTERNA(p, f"{p}l", 640, 1612, 1.2, 44)
    js = CAM(p, 1.0, 1.08, 0, -20, 0, 0) + CGJS(p, d, hill=False) + FLK(f".{p}-fz", d, .6, .95, .14, 3) + SWAY(f"#{p}l", 6, .8, "0 0") + "".join(PBREATH(f"{p}{q}", d, 4, 1.0) for q in "tuv") + OJOS_X(f"{p}u", -8, 9, .5, .6) + FT(f"#{p}u-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 6, "duration": .7, "ease": "sine.inOut"}, .5) + FT(f"#{p}t-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -7, "duration": .5, "ease": "sine.inOut"}, .8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · …a una mujer con velo, y la siguieron
def s43():
    p = "s43"; d = DUR[p]; ts = T(p, 14, 11, -.1); a, b = PUESTO(p, 850, 1530, .82)
    s = NOCHE_AMB(p, 1440, 1.0, .5, 43) + a + b + CIEGO(f"{p}c", p, 560, 1560, 1.14) + scrim(p, 780, 1080, .42, "#1c0a08")
    s += "".join(MV(f"{p}{q}", AMI(f"{p}{q}", p, k=k, face="side", state="calm")) for k, q in enumerate("tuv")) + MV(f"{p}w", PERF(p, [(-60, -240), (-190, -130), (-330, -250), (-480, -120), (-660, -230), (-860, -130)], 64, fs=.9, n=8) + DAMA(f"{p}a", p, face="side"))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + FLK(f".{p}-fz", d, .6, .95, .14, 3) + MOVE(f"{p}w", 40, 960, 0, d, 1800, 1800, 1.4, 1.4) + DAMJS(f"{p}a", d) + PERFJS(p, d, n=8) + PBREATH(f"{p}c", d, 3, 1.1)
    js += "".join(MOVE(f"{p}{q}", x, x + dx, round(ts + k * .1, 3), d, 1790 - 14 * k, 1790 - 14 * k, 1.35, 1.35, "power1.in") + "".join(FT(f"#{p}{q}-{m}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": g, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, round(ts + k * .1, 3)) for m, g in (("lL", 24), ("lR", -24))) for k, (q, x, dx) in enumerate((("t", 560, 180), ("u", 370, 190), ("v", 180, 200))))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 44 · «Ven, que huele a gloria» (le tiran de la manga)
def s44():
    p = "s44"; d = DUR[p]
    s = NOCHE_AMB(p, 1400, 1.1, .5, 44) + glowc(p, 860, 1300, 620, VIO, .5, 6, "bg") + scrim(p, 780, 1080, .42, "#1c0a08") + PERF(p, [(1180, 1200), (980, 1130), (800, 1230), (620, 1150), (420, 1230), (200, 1150), (-80, 1250)], 90, fs=1.1, n=8, hid=True)
    s += CIEGO(f"{p}c", p, 330, 1830, 2.05) + BASTON(172, 1500, 1.0, 0) + AMI(f"{p}t", p, 790, 1840, 2.05, 0, "front", "laugh")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + PERFJS(p, d, t0=0, dur=.7, n=8) + FLK(f".{p}-fz", d, .5, .8, .14, 3) + FT(f"#{p}t-aL", {"rotation": 30, "svgOrigin": "0 0"}, {"rotation": 64, "duration": .32, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, .1) + FT(f"#{p}c-aR", {"rotation": -24, "svgOrigin": "0 0"}, {"rotation": -56, "duration": .32, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, .1) + FT(f"#{p}t", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 6, "duration": .32, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, .1) + FT(f"#{p}c", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 2.5, "duration": .32, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, .14)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 45 · él levantó la cara, respiró…
def s45():
    p = "s45"; d = DUR[p]; tc, tr = T(p, 15, 2, -.1), T(p, 15, 4, -.05)
    s = NOCHE_AMB(p, 1500, 1.35, .5, 45) + DARK(.3, "#1c0a08") + glowc(p, 540, 640, 700, VIO, .5, 6, "bg") + CIEGO(f"{p}c", p, 540, 1470, 3.0) + PERF(p, [(1180, 470), (1000, 640), (850, 700), (720, 640), (640, 700), (575, 690)], 66, fs=1.0, n=6, hid=True) + scrim(p, 830, 1060, .5, "#1c0a08") + "".join(BALDE(p, k, x, 1990, 2.2, q) for k, (x, q) in enumerate(((120, "v"), (410, "n"), (690, "v"), (970, "n"))))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + FT(f"#{p}c-head", {"rotation": 0, "y": 6, "svgOrigin": "0 40"}, {"rotation": -9, "y": -7, "duration": .7, "ease": "power2.out"}, tc) + PERFJS(p, d, t0=round(tc + .1, 3), dur=.9, n=6, amp=8, dx=-20) + PULSE(f".{p}-bg", d, .5, .8)
    js += FT(f"#{p}c-body", {"scaleY": 1, "scaleX": 1, "svgOrigin": "0 -100"}, {"scaleY": 1.035, "scaleX": 1.045, "duration": .75, "ease": "power2.out"}, tr) + TO(f"#{p}c-body", {"scaleY": 1, "scaleX": 1, "duration": .55, "ease": "sine.in"}, round(tr + .78, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 46 · …y no dio un paso (los demás se van; el bastón no se mueve)
def s46():
    p = "s46"; d = DUR[p]
    s = CALLE_G(p, "g_amb", 46, 1300, [dict(x=-140, w=620, v=1), dict(x=540, w=640, v=0, lit=(0,))], hill=None, stars_n=40, charcos=((700, 1780, 220),)) + scrim(p, 780, 1080, .46, "#1c0a08") + PERF(p, [(1180, 1360), (980, 1430), (780, 1370), (600, 1440)], 50, fs=.7, n=5)
    s += "".join(MV(f"{p}{q}", AMI(f"{p}{q}", p, k=k, face="side")) for k, q in enumerate("tuv")) + CIEGO(f"{p}c", p, 220, 1800, 7.7) + BASTON(640, 1090, 2.05, 0, 345)
    js = CAM(p, 1.0, 1.05, 0, 0, 0, 0) + CGJS(p, d, hill=False) + PERFJS(p, d, n=5) + "".join(MOVE(f"{p}{q}", x, x + 330, 0, d, 1500, 1480, 1.15, 1.1) + LEGS(f"{p}{q}", d, .5 + .04 * k, 24) for k, (q, x) in enumerate((("t", 900), ("u", 760), ("v", 620)))) + PBREATH(f"{p}c", d, 1.2, 1.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 47 · «Nardos y violetas», les dijo (toca una flor y la otra)
def s47():
    p = "s47"; d = DUR[p]; tn, tv = T(p, 16, 0, -.05), T(p, 16, 2, -.08)
    s = NOCHE_AMB(p, 1500, 1.35, .5, 45) + DARK(.34, "#1c0a08") + glowc(p, 290, 1560, 420, "#fff1d6", .5, 6, "gn") + glowc(p, 800, 1560, 420, VIO2, .6, 7, "gv") + CIEGO(f"{p}c", p, 540, 1470, 3.0) + scrim(p, 830, 1060, .5, "#1c0a08")
    s += '<rect x="-40" y="1800" width="1160" height="150" fill="#e8dcc4"/><rect x="-40" y="1800" width="1160" height="16" fill="#8a7a62"/>' + f'<g class="{p}-n">{BALDE(p, 0, 290, 1830, 3.0, "n")}</g><g class="{p}-v">{BALDE(p, 1, 800, 1830, 3.0, "v")}</g>'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + PBREATH(f"{p}c", d, 5, 1.0) + FT(f"#{p}c-head", {"rotation": 6, "svgOrigin": "0 40"}, {"rotation": 6, "duration": .1}, 0) + TO(f"#{p}c-head", {"rotation": -7, "duration": .35, "ease": "sine.inOut"}, tv) + TO(f"#{p}c-head", {"rotation": 0, "duration": .5, "ease": "sine.inOut"}, 1.6)
    js += "".join(FT(f".{p}-{q}", {"scale": 1, "svgOrigin": o}, {"scale": 1.13, "duration": .2, "ease": "back.out(2)", "yoyo": True, "repeat": 1, "repeatDelay": .25}, t) + FT(f".{p}-g{q}", {"opacity": .1}, {"opacity": 1, "duration": .3}, t) for q, o, t in (("n", "290 1830", tn), ("v", "800 1830", tv)))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 48 · «Son las que yo vendo» (las mismas flores, sobre las tumbas)
def s48():
    p = "s48"; d = DUR[p]
    s = defs(p, "g_amb") + sky(p, "g_amb") + stars(p, 48, 50, 900) + CAMPOS(p, 1300, "g_amb", 8, 9, s=.9) + TIERRAG(p, 1296, "g_amb", 540, 48, ()) + scrim(p, 780, 1080, .42, "#1c0a08") + f'<g class="{p}-pn">'
    for k, (x, y, z, tk) in enumerate(((190, 1640, 2.3, 0), (640, 1700, 2.6, 3), (1130, 1640, 2.3, 0))): s += tumba(x, y, z, tk, "g_amb") + f'<g class="{p}-fl{k}">' + (vara_nardo(x - 60, y + 90, 1.5, 58) + ramito(x + 70, y + 70, 1.35, -30)) + '</g>'
    s += '</g>' + PERF(p, [(-80, 1560), (180, 1440), (420, 1560), (680, 1440), (920, 1560), (1180, 1450)], 60, fs=.9, n=0, op=.75)
    js = CAM(p, 1.04, 1.1, 0, 0, 0, 0) + FT(f".{p}-pn", {"x": 40}, {"x": -170, "duration": d, "ease": "sine.inOut"}, 0) + PERFJS(p, d, n=0, amp=16) + "".join(FT(f".{p}-fl{k}", {"opacity": 0, "y": -60}, {"opacity": 1, "y": 0, "duration": .32, "ease": "power2.in"}, .1 + k * .26) for k in range(3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 49 · nadie le hizo caso (se van tras ella; las luces se apagan en la niebla)
def s49():
    p = "s49"; d = DUR[p]
    s = CALLEJON(p, "g_amb", 1120, 1.7, 1000, 2.5, 49, lit=((1, 1),), lamps=(), dark=.24) + glowc(p, 540, 1320, 420, VIO2, .5, 8, "bg") + MV(f"{p}a", DAMA(f"{p}a", p)) + PERF(p, [(540, 1430), (590, 1520), (480, 1640), (570, 1780), (500, 1960)], 54, fs=.8, n=6)
    s += "".join(MV(f"{p}{q}", AMI(f"{p}{q}", p, k=k, face="back") + f'<g class="{p}-lx{k}">{LINTERNA(p, f"{p}l{k}", 54 if k else -54, -112, .8, 50 + k)}</g>') for k, q in enumerate("tuv")) + NIEBLAS(p, 7, 9, 1240, 1760, .5, "#c8a890", (260, 460)) + scrim(p, 780, 1080, .4, "#1c0a08")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + CJJS(p, d, lamp=False) + NIEBLASJS(p, d) + PERFJS(p, d, n=6) + MOVE(f"{p}a", 540, 540, 0, d, 1450, 1400, .72, .56) + DAMJS(f"{p}a", d)
    for k, (q, x, y, z, x1, y1, z1) in enumerate((("t", 300, 1810, 1.5, 420, 1600, .98), ("u", 560, 1850, 1.55, 545, 1620, 1.0), ("v", 800, 1800, 1.5, 670, 1600, .98))):
        js += MOVE(f"{p}{q}", x, x1, 0, d, y, y1, z, z1) + LEGS(f"{p}{q}", d, .56 + k * .04, 18) + FT(f"#{p}{q}-sc", {"opacity": 1}, {"opacity": .12, "duration": .55, "ease": "sine.in"}, round(.75 + k * .36, 3)) + FT(f".{p}-lx{k}", {"opacity": 1}, {"opacity": 0, "duration": .14, "ease": "none"}, round(.75 + k * .36, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 50 · a la mañana siguiente (gente de luto hace fila en el puesto)
def LUTO(i, p, k, **kw):
    a = (dict(kind="woman", shirt="#23222c", skirt="#1b1a24", hairstyle="bun", hair="#2a1c16", skin="#b5805c"), dict(kind="man", shirt="#26252f", pants="#1b1a22", vest="#17161e", hat=False, skin="#a8704c"), dict(kind="woman", shirt="#201f29", skirt="#181720", hairstyle="long", hair="#17110e", skin="#c08a62"))[k % 3]
    return person(i, p, 0, 0, 1.0, face="side", state="sad", flip=-1, **{**dict(hat=False), **a, **kw})
def s50():
    p = "s50"; d = DUR[p]; a, b = PUESTO(p, 170, 1700, 1.02, "g_alba", lamp=False)
    s = defs(p, "g_alba") + sky(p, "g_alba") + clouds_g(p) + glowc(p, 540, 1240, 760, "#ffe6c0", .5, 6, "bg") + CAMPOS(p, 1420, "g_alba", 6, 7) + REJAC(p, 560, 1450, 1.15, "g_alba", .25, lamp=False) + TIERRAG(p, 1450, "g_alba", 540, 50, CEM) + scrim(p, 760, 1100, .66, "#2c2838") + a + b + CIEGO(f"{p}c", p, 470, 1770, 1.46) + f'<g id="{p}-dr">{ramito(584, 1588, .95, 14)}</g>' + "".join(MV(f"{p}{q}", LUTO(f"{p}{q}", p, k)) for k, q in enumerate("tuv"))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + PBREATH(f"{p}c", d, 4, 1.1) + "".join(MOVE(f"{p}{q}", x + 120, x, 0, d, 1760 + 16 * (k % 2), 1760 + 16 * (k % 2), 1.42, 1.42, "power1.out") + LEGS(f"{p}{q}", d, .72 + .05 * k, 11) for k, (q, x) in enumerate((("t", 722), ("u", 880), ("v", 1030)))) + FT(f"#{p}c-aL", {"rotation": -20, "svgOrigin": "0 0"}, {"rotation": -52, "duration": .5, "ease": "power2.out"}, .15) + FT(f"#{p}-dr", {"y": 60, "x": -40}, {"y": 0, "x": 0, "duration": .5, "ease": "power2.out"}, .15) + FT(f".{p}-wisp", {"x": -40}, {"x": 40, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)
def clouds_g(p): return wisps(p, 5, (300, 420, 560), "#e8dce4", .35)

# ---------------------------------------------------------------- 51 · el ciego vendió todas sus flores (de los baldes a tres cruces nuevas: los sombreros de sus amigos)
def s51():
    p = "s51"; d = DUR[p]; t0 = T(p, 17, 10, -.1)
    s = defs(p, "g_alba") + sky(p, "g_alba") + clouds_g(p) + f'<path d="M-60 700 Q540 560 1140 700 L1140 1960 L-60 1960Z" fill="#8d8494"/><path d="M-60 700 Q540 560 1140 700" stroke="#d8c8c8" stroke-width="5" fill="none" opacity=".6"/>' + TIERRAG(p, 1180, "g_alba", 540, 51, ())
    for k, x in enumerate((210, 540, 870)):
        y = 800 - (24 if k == 1 else 0)
        s += f'<ellipse cx="{x}" cy="{y + 14}" rx="130" ry="26" fill="#5c4a48"/><ellipse cx="{x}" cy="{y + 6}" rx="112" ry="18" fill="#7a625a"/><path d="M{x - 13} {y + 6} V{y - 300} H{x + 13} V{y + 6}Z M{x - 84} {y - 226} H{x + 84} V{y - 200} H{x - 84}Z" fill="#7a5640"/><path d="M{x + 3} {y + 6} V{y - 300} H{x + 13} V{y + 6}Z" fill="#54382a"/>' + TOQUILLA(x, y - 286, 1.5, (-7, 5, -4)[k], k, f"{p}h{k}") + f'<g class="{p}-gf{k}">{ramito(x + 42, y + 14, .95, 24)}{vara_nardo(x - 46, y + 26, .95, -48)}</g>'
    a, b = PUESTO(p, 540, 1860, 1.35, "g_alba", lamp=False)
    s += scrim(p, 800, 1080, .74, "#2c2838") + a.replace('height="600"', 'height="600" opacity="0"') + CIEGO(f"{p}c", p, 540, 1840, 1.95) + f'<g class="{p}-pu">{b}</g>'
    js = CAM(p, 1.0, 1.05, 0, 0, 0, 0) + PBREATH(f"{p}c", d, 4, 1.2) + "".join(FT(f".{p}-bk{k}", {"y": 0, "opacity": 1}, {"y": -150, "opacity": 0, "duration": .32, "ease": "power1.in"}, round(t0 + k * .27, 3)) for k in range(4)) + "".join(FT(f".{p}-gf{k}", {"y": -70, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .3, "ease": "power2.in"}, round(t0 + .26 + k * .27, 3)) for k in range(3))
    js += "".join(FT(f"#{p}h{k}", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": .95, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, k * .1) for k in range(3)) + FT(f"#{p}c-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 8, "y": 5, "duration": .8, "ease": "sine.inOut"}, round(t0 + .95, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 52 · ¿cuántas veces has seguido algo…? (hoy: el perfume sale de una pantalla)
def s52():
    p = "s52"; d = DUR[p]
    s = CALLEJON(p, "g_hoy", 1120, 1.7, 1000, 2.5, 52, lit=((1, -1), (2, 1), (3, -1)), lamps=((1, 1),)) + scrim(p, 780, 1080, .36) + glowc(p, 560, 1300, 320, VIO2, .45, 8, "bg") + MV(f"{p}a", DAMA(f"{p}a", p)) + PERF(p, [(560, 1440), (470, 1520), (560, 1640), (720, 1740), (860, 1660), (770, 1520)], 62, fs=.85, n=6, hid=True)
    s += person(f"{p}t", p, 300, 2040, 2.6, face="back", hat=False, hair="#2a1c16", shirt="#3a7a86", pants="#23283c", skin="#b5805c") + glowc(p, 730, 1500, 330, "#a9d8ff", .6, 9, "ph")
    s += f'<g id="{p}-ph"><path d="M426 1580 L560 1770" stroke="#3a7a86" stroke-width="74" stroke-linecap="round"/><path d="M560 1770 L700 1630" stroke="#b5805c" stroke-width="46" stroke-linecap="round"/><path d="M548 1782 L612 1718" stroke="#3a7a86" stroke-width="72" stroke-linecap="round"/><path d="M588 1690 L640 1742" stroke="#2c5f69" stroke-width="10" stroke-linecap="round"/><g transform="translate(730,1500) rotate(8)"><rect x="-66" y="-126" width="132" height="248" rx="20" fill="#12141f"/><rect x="-55" y="-113" width="110" height="222" rx="12" fill="#cfe6ff"/>{ramito(0, 50, .96)}<path d="M-58 150 Q-10 96 66 104" stroke="#b5805c" stroke-width="42" fill="none" stroke-linecap="round"/><path d="M-60 150 Q-86 100 -66 50" stroke="#b5805c" stroke-width="30" fill="none" stroke-linecap="round"/><path d="M20 112 L70 84 M28 142 L78 122" stroke="#b5805c" stroke-width="24" stroke-linecap="round"/></g></g>'
    html, css, jn = TITLE_ONE(p, "¿A QUIÉN SIGUES?", 300, 120, "#f6f1de", T(p, 18, 2, -.16), d - .47)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + CJJS(p, d) + SET(f"#{p}t-aR", {"opacity": 0}, 0) + MOVE(f"{p}a", 560, 562, 0, d, 1470, 1440, .74, .66) + DAMJS(f"{p}a", d) + PERFJS(p, d, t0=.1, dur=1.2, n=6) + PBREATH(f"{p}t", d, 4, 1.1) + FT(f"#{p}-ph", {"y": 0}, {"y": -10, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0) + PULSE(f".{p}-ph", d, .7, .7) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 53 · …sin verle la cara (el velo empieza a levantarse; corte)
def s53():
    p = "s53"; d = DUR[p]
    s = defs(p, "g_noche") + sky(p, "g_noche") + glowc(p, 540, 640, 900, VIO, .4, 3, "bg") + DAMAB(f"{p}a", p, 540, 620, 1.75, veil=.96) + f'<g class="{p}-gu">' + guante(f"{p}l", 216, 1092, 1.35, -1, 6) + guante(f"{p}r", 864, 1092, 1.35, 1, -6) + '</g>' + scrim(p, 830, 1060, .4, "#0a0618")
    t0 = .55; du = round(d - t0, 3)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, 40, "power1.in") + DABJS(f"{p}a", d, 1.7, .5) + LIFTV(f"{p}a", t0, du, 1.0, .6, "sine.in") + FT(f".{p}-gu", {"y": 320}, {"y": 0, "duration": .48, "ease": "power2.out"}, .02) + TO(f".{p}-gu", {"y": -330, "duration": du, "ease": "sine.in"}, t0) + PULSE(f".{p}-bg", d, .5, .8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 54 · la insignia… y ella, esperando al fondo
def s54():
    p = "s54"; d = DUR[p]
    s = CALLEJON(p, "g_noche", 1400, 1.7, 1000, 2.6, 54, lit=((2, 1),), lamps=((1, -1),), hill=False, charcos=((330, .2),)) + DARK(.2, "#05061a") + glowc(p, 540, 1560, 330, VIO2, .55, 8, "bg") + PERF(p, [(540, 1640), (600, 1700), (480, 1780), (580, 1870), (520, 1990)], 48, fs=.7, n=5) + MV(f"{p}w", GI(f"{p}a", DAMA(f"{p}a", p)) + GI(f"{p}b", DAMA(f"{p}b", p, face="front"), True)) + BADGE(p, 540, 654, .36)
    html = (f'<div id="{p}-top"><span>¿LE VISTE LA CARA?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 56, VIO2) + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + CJJS(p, d, hill=False) + PLACE(f"{p}w", 540, 1700, .62) + DAMJS(f"{p}a", d) + DAMJS(f"{p}b", d) + GIRO(f"{p}a", f"{p}b", 3.35, .6) + PERFJS(p, d, n=5) + PULSE(f".{p}-bg", d, .45, .9)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)
