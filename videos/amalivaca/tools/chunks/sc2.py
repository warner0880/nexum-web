# =========================================================== ESCENAS 14–25 · los dibujos, el moriche, la gente que nace de las semillas y el río en dos direcciones
# ---------------------------------------------------------------- 14 · navegando entre las cumbres
def s14():
    p = "s14"; d = DUR[p]
    s = BG_ORI(p, "ori_bruma", 14, 1160, sun_xy=(820, 660, 70), domes=((300, 300, 170), (640, 260, 130)), jungle=False, fog_op=.4)
    s += _dome(60, 1560, 620, 520, "#4a7478", "#dcecc8") + _dome(1010, 1620, 640, 600, "#3a6468", "#dcecc8") + AGUA(p, 1540, "ori_bruma", amp=8) + ESTELA(p, 480, 1500, 420, col="#fbf8dc") + AVCAN(f"{p}k", p, "side", "side", tint="dawn")
    s += _dome(170, 2060, 560, 330, "#24484c", "#a8d0c0") + "".join(bruma(p, x, y, rx, 80, .6, 30 + k, "br2", "#f0f0d4") for k, (x, y, rx) in enumerate(((180, 1560, 400), (880, 1610, 420))))
    s += birds(p, 5, 14, 640, .8, "#2a4a50")
    js = CAMAT(p, 540, 1380, 1.0, 1.14, 600, 1380) + ORIJS(p, d) + AGUAJS(p, d) + MOVE(f"{p}k", 330, 700, 0, d, 1470, 1462, .84, .84) + AVJS(f"{p}k", d) + FT(f".{p}-es", {"x": -170}, {"x": 190, "duration": d, "ease": "none"}, 0) + BIRDJS(p, d, 5) + FT(f".{p}-br2", {"x": -50}, {"x": 50, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · dibujó en la roca (el agua está tan alta que la canoa llega hasta lo alto)
def s15():
    p = "s15"; d = DUR[p]
    s = BG_ORI(p, "ori_oro", 15, 1230, sun_xy=(170, 720, 74), domes=((230, 420, 160),), jungle=False)
    s += roca(p, 960, 1900, 960, 1330, "ori_oro", False) + glowc(p, 800, 1300, 330, "#ffe08a", .5, 6, "gw") + glifo_sol(p, 805, 1300, .84, hid=True) + scrim(p, 740, 1110, .42, "#2a1c28")
    s += AVCAN(f"{p}k", p, "side", "front") + AGUA(p, 1640, "ori_oro", amp=14)
    js = CAMAT(p, 640, 1330, 1.02, 1.2, 660, 1330, 540, 1330) + ORIJS(p, d) + AGUAJS(p, d) + PLACE(f"{p}k", 390, 1560, 1.25) + ROCK(f"{p}kc", d, 1.2) + REMAR(f"{p}kpd", d, 4, 12, 1.4) + VIVO(f"{p}kv", d, 1.0, 1.6, (.6,)) + GLOWPULSE(f".{p}-gw", d, .3, .75, .5)
    js += FT(f"#{p}ka-aR", {"rotation": -96, "svgOrigin": "0 0"}, {"rotation": -124, "duration": .26, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .26))}, 0) + TRAZA(f".{p}-gs", .08, .32, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · el sol y la luna (los trazos se dibujan solos)
def s16():
    p = "s16"; d = DUR[p]; tl_ = T(p, 4, 12, -.2)
    s = _MURO(p, "ori_oro", hid=True, glow=.5) + scrim(p, 740, 1130, .45, "#1c1626") + TWINK(p, [(170, 1180, 1.1), (520, 1240, 1.0), (640, 1330, .9), (930, 1300, 1.1), (330, 1620, .9)])
    js = CAMAT(p, 470, 1380, 1.12, 1.12, 570, 1400, 540, 1380, 0, None, "sine.inOut") + GLOWPULSE(f".{p}-gw", d, .25, .75, .6) + TRAZA(f".{p}-gs", .02, .4, .035) + TRAZA(f".{p}-gl2", tl_, .4, .07) + TWJS(p, d)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · cuando bajó el agua (los dibujos se quedan arriba)
def s17():
    p = "s17"; d = DUR[p]
    s = BG_ORI(p, "ori_oro", 17, 1240, sun_xy=(150, 800, 72), domes=((190, 380, 240),)) + roca(p, 640, 1660, 860, 1290, "ori_oro", gs=.98, glow=.5, sol=(-.15, .79), luna=(.17, .71)) + PLAYA(p, 1640, "ori_oro", 17, 0, grass=False)
    s += AVCAN(f"{p}k", p, "front", "side") + AGUA(p, 1690, "ori_oro", amp=16)
    js = CAM(p, 1.0, 1.05, 0, 0, 0, 0) + ORIJS(p, d) + AGUAJS(p, d, amp=70) + FT(f".{p}-ag", {"y": -760}, {"y": 0, "duration": d * .95, "ease": "power1.inOut"}, 0) + MOVE(f"{p}k", 210, 250, 0, d * .95, 880, 1650, .72, .72, "power1.inOut") + AVJS(f"{p}k", d) + GLOWPULSE(f".{p}-gw", d, .3, .7, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · la pareja lanzó hacia atrás (caminan hacia nosotros y tiran los frutos por encima del hombro)
def s18():
    p = "s18"; d = DUR[p]; t0 = max(.05, T(p, 5, 6, -.25))
    s = BG_ORI(p, "ori_oro", 18, 1180, sun_xy=(860, 760, 74), domes=((200, 420, 300), (700, 260, 140))) + PLAYA(p, 1330, "ori_oro", 18, 0, grass=False, sand="#6a5a34")
    s += TAM(f"{p}a", p, 340, 1770, 1.62, "front", "calm", k=0) + TAW(f"{p}b", p, 740, 1780, 1.56, "front", "calm", k=1)
    s += "".join(f'<g transform="translate({x},{y})"><g class="{p}-{c}">{moriche(0, 0, 1.15)}</g></g>' for x, y, c in ((470, 1310, "fa"), (470, 1310, "fa2"), (850, 1330, "fb"), (850, 1330, "fb2")))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + ORIJS(p, d) + LEGS(f"{p}a", d, .8, 9, 0, (), 5) + LEGS(f"{p}b", d, .8, 9, .1, (), 5) + BLINK(f"{p}a", [.5, 1.3]) + BLINK(f"{p}b", [.8]) + IDLE(f"{p}a", d, 2, 1.2) + IDLE(f"{p}b", d, 2, 1.1)
    for i, c, t, dx in ((f"{p}a", "fa", t0, -330), (f"{p}b", "fb", t0 + .16, 250)):
        js += FT(f"#{i}-aR", {"rotation": -62, "svgOrigin": "0 0"}, {"rotation": -168, "duration": .3, "ease": "power2.in"}, round(t - .12, 3) if t > .15 else 0) + FT(f"#{i}-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 24, "duration": .3, "ease": "power2.out"}, .1)
        js += LANZA(f".{p}-{c}", t + .1, dx, 120, 470, .85) + LANZA(f".{p}-{c}2", t + .3, dx * .45, 90, 560, .95, -260)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · los frutos del moriche (caen en primer plano; la palma cargada detrás)
def s19():
    p = "s19"; d = DUR[p]
    s = BG_ORI(p, "ori_oro", 19, 1200, sun_xy=(170, 760, 70), domes=((420, 420, 260),)) + PAL_MOR(p, 860, 1740, 1.55, "ori_oro", h=560, seed=3) + PLAYA(p, 1560, "ori_oro", 19, 0, grass=False, sand="#5a4a2a") + scrim(p, 740, 1130, .35, "#2a1c28")
    P = ((300, 1610, 2.7, -14), (560, 1690, 3.3, 10), (820, 1640, 2.4, 24))
    s += "".join(f'<g class="{p}-f{k}">{moriche(x, y, q, rt)}</g>' for k, (x, y, q, rt) in enumerate(P))
    html, css, jn = NOMBRE(p, "EL MORICHE", 292, 150, "#ffcf6e", .22, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d) + MORJS(p, d) + jn + "".join(FT(f".{p}-f{k}", {"y": -1500}, {"y": 0, "duration": .62, "ease": "bounce.out"}, round(.02 + k * .16, 3)) for k in range(3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · de cada semilla se levantó alguien
def s20():
    p = "s20"; d = DUR[p]
    s = BG_ORI(p, "ori_oro", 20, 1150, sun_xy=(540, 700, 84), domes=((170, 400, 280), (930, 420, 320))) + PLAYA(p, 1430, "ori_oro", 20, 0, grass=False, sand="#5a4a2a")
    P = ((230, 1690, 1.35, TAM, 0), (550, 1740, 1.4, TAW, 1), (860, 1690, 1.3, TAM, 2))
    for k, (x, y, q, fn, c) in enumerate(P):
        s += glowc(p, x, y - 170, 250, "#ffe28a", 0, 10 + k, f"gs{k}") + f'<g class="{p}-sm{k}">{semilla(x, y - 14, 1.7, 14 * (k - 1))}</g>' + MV(f"{p}w{k}", fn(f"{p}p{k}", p, 0, 0, 1.0, "front", "calm", k=c))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d)
    for k, (x, y, q, fn, c) in enumerate(P):
        t = round((.35, .8, 1.25)[k], 3)
        js += FT(f".{p}-sm{k}", {"opacity": 1}, {"opacity": 0, "duration": .2, "immediateRender": False}, t) + FT(f".{p}-gs{k}", {"opacity": 0}, {"opacity": .85, "duration": .28, "ease": "power2.out", "immediateRender": False}, t - .12) + TO(f".{p}-gs{k}", {"opacity": .25, "duration": .7}, t + .25)
        js += FT(f"#{p}w{k}-mv", {"x": x, "y": y}, {"x": x, "y": y, "duration": .01}, 0) + FT(f"#{p}w{k}-sc", {"scale": .01, "svgOrigin": "0 0"}, {"scale": q, "duration": .55, "ease": "back.out(1.5)"}, t) + BLINK(f"{p}p{k}", [round(t + .75, 2)]) + PBREATH(f"{p}p{k}", d, 4, 1.0)
        js += FT(f"#{p}p{k}-aL", {"rotation": 14, "svgOrigin": "0 0"}, {"rotation": 62, "duration": .5, "ease": "power2.out"}, round(t + .3, 3)) + FT(f"#{p}p{k}-aR", {"rotation": -14, "svgOrigin": "0 0"}, {"rotation": -62, "duration": .5, "ease": "power2.out"}, round(t + .3, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · y la tierra volvió a tener gente (el poblado entero)
def s21():
    p = "s21"; d = DUR[p]
    s = BG_ORI(p, "ori_dia", 21, 1100, sun_xy=(200, 700, 78), domes=((820, 460, 340), (520, 280, 160)), birds_n=5) + scrim(p, 740, 1110, .5, "#1a3040") + PLAYA(p, 1270, "ori_dia", 21, 0, grass=False, sand="#4a8a3e")
    s += churuata(p, 220, 1420, .72) + churuata(p, 850, 1440, .8) + PAL_MOR(p, 1010, 1640, .95, "ori_dia") + PAL_MOR(p, 40, 1600, .85, "ori_dia", seed=5) + smoke(p, 220, 1150, 4, "smk", "#f4f4f4", 8, .5)
    P = [(430, 1450, .62, TAW, 0), (600, 1440, .6, TAM, 1), (330, 1540, .78, TAM, 2), (720, 1550, .8, TAW, 3), (150, 1700, 1.05, TAW, 1), (930, 1720, 1.05, TAM, 3), (540, 1600, .86, TAM, 0), (400, 1760, 1.12, TAM, 1), (690, 1780, 1.12, TAW, 2)]
    for k, (x, y, q, fn, c) in enumerate(P): s += MV(f"{p}w{k}", fn(f"{p}p{k}", p, 0, 0, 1.0, "front", "calm", k=c))
    s += TNI(f"{p}n1", p, 540, 1830, 1.35, state="laugh") + TNI(f"{p}n2", p, 270, 1820, 1.25, False, state="laugh")
    js = CAMAT(p, 540, 1480, 1.16, 1.0, 540, 1480, 540, 1400, 0, None, "power1.out") + ORIJS(p, d) + BIRDJS(p, d, 5) + MORJS(p, d) + FT(f".{p}-smk", {"y": 0, "opacity": 0, "scale": .6}, {"y": -150, "opacity": .5, "scale": 1.3, "duration": 2.2, "ease": "sine.out", "stagger": .5, "repeat": 1, "immediateRender": False}, 0)
    for k, (x, y, q, fn, c) in enumerate(P):
        js += FT(f"#{p}w{k}-mv", {"x": x, "y": y}, {"x": x, "y": y, "duration": .01}, 0) + FT(f"#{p}w{k}-sc", {"scale": .01, "svgOrigin": "0 0"}, {"scale": q, "duration": .45, "ease": "back.out(1.6)"}, round(.1 + k * .13, 3)) + PBREATH(f"{p}p{k}", d, 4, .8 + k * .05) + BLINK(f"{p}p{k}", [1.3 + k * .12])
    for i, t in ((f"{p}n1", .1), (f"{p}n2", .25)): js += FT(f"#{i}", {"y": 0}, {"y": -34, "duration": .26, "ease": "sine.out", "yoyo": True, "repeat": 9}, t) + ARMS(i, 140, -140)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · los hermanos quisieron… (de espaldas, señalan los dos rumbos del río)
def s22():
    p = "s22"; d = DUR[p]
    s = BG_ORI(p, "ori_dia", 22, 1090, sun_xy=(860, 720, 72), domes=((210, 440, 320), (640, 280, 150))) + scrim(p, 740, 1110, .42, "#1a3040") + _dome(540, 2060, 1240, 420, "#6a6a74", "#e8ecec")
    s += VOC(f"{p}v", p, 360, 1720, 1.6, "back") + AMA(f"{p}a", p, 720, 1720, 1.66, "back")
    s += f'<g class="{p}-fi">{_chev2(140, 1290, -1)}</g><g class="{p}-fd">{_chev2(940, 1290, 1)}</g>'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + ORIJS(p, d) + PBREATH(f"{p}v", d, 3, 1.3) + PBREATH(f"{p}a", d, 3, 1.5) + IDLE(f"{p}v", d, 1.6, 1.5) + IDLE(f"{p}a", d, 1.6, 1.4)
    js += FT(f"#{p}v-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 100, "duration": .5, "ease": "back.out(1.5)"}, .1) + FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -100, "duration": .5, "ease": "back.out(1.5)"}, .3)
    js += FT(f".{p}-fi", {"x": 30, "opacity": 0}, {"x": -20, "opacity": 1, "duration": .5, "ease": "sine.out", "repeat": 2}, .15) + FT(f".{p}-fd", {"x": -30, "opacity": 0}, {"x": 20, "opacity": 1, "duration": .5, "ease": "sine.out", "repeat": 2}, .35)
    return wrap(p, s, js)
def _chev2(x, y, sg, col="#ffffff"): return "".join(f'<path d="M{x + sg*(k*46 - 40)} {y - 34} l{sg*36} 34 l{-sg*36} 34" stroke="{col}" stroke-width="13" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{.45 + k*.25:.2f}"/>' for k in range(3))

# ---------------------------------------------------------------- 23 · el Orinoco en las dos direcciones (visto desde arriba)
def s23():
    p = "s23"; d = DUR[p]
    s = RIO_CENIT(p, "ori_dia", 23) + scrim(p, 740, 1130, .5, "#0c2a34")
    s += MV(f"{p}k1", curiara_cenit(f"{p}c1", p, 0, 0, 1.0, 0, 2)) + MV(f"{p}k2", curiara_cenit(f"{p}c2", p, 0, 0, 1.0, 180, 2, ("#b8503a", "#eadcbc")))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + CARRIL(p, "up", d, True) + CARRIL(p, "dn", d, False) + FT(f".{p}-waves", {"x": -14}, {"x": 14, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + FT(f".{p}-cp", {"scale": 1.0, "svgOrigin": "540 960"}, {"scale": 1.02, "duration": d, "ease": "none"}, 0)
    js += MOVE(f"{p}k1", 415, 415, 0, d, 1780, 1160, .9, .9, "none") + MOVE(f"{p}k2", 665, 665, 0, d, 260, 1500, .9, .9, "none") + ROCK(f"{p}c1", d, 2, .8) + ROCK(f"{p}c2", d, 2, .9)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 24 · para que nadie se cansara de remar (río arriba, sudando)
def s24():
    p = "s24"; d = DUR[p]
    s = BG_ORI(p, "ori_dia", 24, 1130, sun_xy=(200, 690, 88), domes=((880, 420, 300),)) + scrim(p, 740, 1110, .45, "#1a3040")
    s += "".join(f'<path class="{p}-ct" d="M{1200 + k*170} {1440 + (k % 5)*88} q-60 -12 -120 0 t-120 0" stroke="#fff" stroke-width="7" stroke-opacity=".7" fill="none" stroke-linecap="round"/>' for k in range(9))
    s += MV(f"{p}k", curiara(f"{p}c", p, TAM(f"{p}t", p, 20, 66, 1.15, "front", "sad", k=0), 290, None, canalete(f"{p}pd", 96, -168, .82, 10))) + SUDOR(p, 548, 1200, 4) + AGUA(p, 1720, "ori_dia", amp=18)
    js = CAMAT(p, 540, 1380, 1.0, 1.14, 540, 1380) + ORIJS(p, d) + AGUAJS(p, d, amp=-90) + MOVE(f"{p}k", 560, 500, 0, d, 1590, 1590, 1.45, 1.45, "sine.inOut") + ROCK(f"{p}c", d, 2.4, .7) + REMAR(f"{p}pd", d, -18, 26, 1.1) + BOGA(f"{p}t", d, -74, -30, 1.1, 8) + BLINK(f"{p}t", [.7, 1.8]) + SUDORJS(p, d) + FT(f"#{p}t-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 6, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .55)}, 0)
    js += FT(f".{p}-ct", {"x": 200}, {"x": -1500, "duration": 1.5, "ease": "none", "stagger": .16, "repeat": 1}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · no pudieron (el río sigue corriendo hacia un solo lado)
def s25():
    p = "s25"; d = DUR[p]
    s = BG_ORI(p, "ori_dia", 25, 1090, sun_xy=(985, 700, 54), domes=((190, 420, 300),)) + scrim(p, 740, 1110, .42, "#1a3040")
    s += "".join(f'<g class="{p}-fr">{_chev2(120 + k*280, 1160 + (k % 2)*70, 1)}</g>' for k in range(4))
    s += AMA(f"{p}a", p, 350, 1770, 1.66, "front", "sad") + VOC(f"{p}v", p, 740, 1780, 1.6, "front", "surprised") + AGUA(p, 1650, "ori_dia", amp=20)
    html, css = TITLE2(p, "NO", "PUDIERON", 292, 150, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + ORIJS(p, d) + AGUAJS(p, d, amp=100) + FT(f".{p}-fr", {"x": -60}, {"x": 60, "duration": .8, "ease": "none", "repeat": 2}, 0) + TIN(f"#{p}-t", T(p, 7, 18, -.12), d - .46)
    for i, t in ((f"{p}a", .2), (f"{p}v", .32)): js += FT(f"#{i}-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 58, "duration": .35, "ease": "back.out(1.8)"}, t) + FT(f"#{i}-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -58, "duration": .35, "ease": "back.out(1.8)"}, t) + FT(f"#{i}-body", {"y": 0}, {"y": -8, "duration": .3, "ease": "power2.out"}, t) + BLINK(i, [.9]) + IDLE(i, d, 2.4, .9)
    return wrap(p, s, js, html, css)

