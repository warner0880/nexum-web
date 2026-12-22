# =========================================================== ESCENAS 1–13 · el gancho, los tamanacos, el diluvio y la canoa de Amalivaca
# ---------------------------------------------------------------- 1 · una roca del Orinoco (amanecer)
def s01():
    p = "s01"; d = DUR[p]
    s = BG_ORI(p, "ori_alba", 1, 1140, sun_xy=(170, 800, 78), domes=((250, 420, 250),), birds_n=5)
    s += roca(p, 640, 1500, 860, 1130, "ori_alba", gs=.98, glow=.35) + AGUA(p, 1480, "ori_alba", amp=10)
    s += MV(f"{p}k", curiara(f"{p}c", p, TAM(f"{p}t", p, 20, 62, .95, "side", tint=None), 250, "dawn", canalete(f"{p}pd", 88, -130, .72, 12))) + ESTELA(p, 300, 1640, 340)
    js = CAMAT(p, 590, 760, 1.0, 1.2, 590, 760, 540, 600) + ORIJS(p, d) + AGUAJS(p, d) + BIRDJS(p, d, 5) + GLOWPULSE(f".{p}-gw", d, .22, .5, 1.1)
    js += MOVE(f"{p}k", 190, 300, 0, d, 1620, 1612, .8, .8) + ROCK(f"{p}c", d) + REMAR(f"{p}pd", d, -14, 20, 1.2) + BOGA(f"{p}t", d, -60, -36, 1.2) + FT(f".{p}-es", {"x": -60}, {"x": 50, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)

def _MURO(p, pal="ori_alba", sun=(330, 1350), lun=(770, 1430), gs=1.5, hid=False, glow=.4):
    """la roca de cerca: llena la pantalla, con el sol y la luna bajo la franja de subtítulos"""
    x, y, w, h = 540, 2440, 1560, 2350
    return defs(p, pal) + f'<rect width="1080" height="1920" fill="{ORI[pal]["rock"][1]}"/>' + roca(p, x, y, w, h, pal, True, gs, "rk", 6, hid, glow, False, ((sun[0] - x) / w, (y - sun[1]) / h), ((lun[0] - x) / w, (y - lun[1]) / h))

# ---------------------------------------------------------------- 2 · un sol y una luna dibujados (de cerca) · ¿QUIÉN LOS DIBUJÓ?
def s02():
    p = "s02"; d = DUR[p]
    s = _MURO(p) + scrim(p, 740, 1130, .45, "#1c1626") + glowc(p, 0, 1300, 620, "#ffe0b0", .3, 5, "sw")
    html, css = TITLE2(p, "¿QUIÉN LOS", "DIBUJÓ?", 292, 146, "#f6f1de", "#ffcf6e")
    js = CAMAT(p, 540, 1380, 1.0, 1.14, 540, 1380) + GLOWPULSE(f".{p}-gw", d, .3, .7, .9) + FT(f".{p}-sw", {"x": -200}, {"x": 1300, "duration": d, "ease": "sine.inOut"}, 0) + TIN(f"#{p}-t", .12, d - .75)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · tan alto… que nadie alcanza a tocarlos (la cámara sube desde la gente hasta los dibujos)
def s03():
    p = "s03"; d = DUR[p]; tq = T(p, 0, 14, -.1)
    s = BG_ORI(p, "ori_alba", 3, 1240, sun_xy=(150, 900, 70), domes=((200, 380, 230),)) + roca(p, 580, 1640, 900, 1330, "ori_alba", gs=1.05, glow=.4)
    s += AGUA(p, 1650, "ori_alba", amp=10) + f'<g>{boulder(420, 1700, 1.5, "#4a4456", "#9a8a94")}{boulder(700, 1716, 1.3, "#3e3a4a", "#8a7c8a")}</g>'
    s += TAM(f"{p}a", p, 380, 1650, .82, "back", tint="dawn") + TNI(f"{p}b", p, 500, 1660, 1.0, tint="dawn", face="back") + TAW(f"{p}c", p, 650, 1668, .78, "back", tint="dawn", k=1)
    js = CAMAT(p, 520, 1560, 1.6, 1.42, 560, 690, 540, 600, .0, d, "power2.inOut") + ORIJS(p, d) + AGUAJS(p, d) + GLOWPULSE(f".{p}-gw", d, .3, .65, 1.0)
    for i, a, b in ((f"{p}a", -150, 1), (f"{p}b", -160, 1), (f"{p}c", -146, 1)):
        js += FT(f"#{i}-aR", {"rotation": -8, "svgOrigin": "0 0"}, {"rotation": a, "duration": .5, "ease": "back.out(1.6)"}, .15) + FT(f"#{i}", {"y": 0}, {"y": -16, "duration": .32, "ease": "sine.inOut", "yoyo": True, "repeat": 7}, .4)
    js += FT(f"#{p}a-aL", {"rotation": 8, "svgOrigin": "0 0"}, {"rotation": 150, "duration": .5, "ease": "back.out(1.6)"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 4 · los tamanacos contaban quién los dejó ahí (el anciano junto al fuego señala la roca)
def s04():
    p = "s04"; d = DUR[p]
    s = BG_ORI(p, "ori_ocaso", 4, 1130, sun_xy=(230, 820, 70), domes=((180, 380, 230),)) + roca(p, 800, 1200, 400, 620, "ori_ocaso", gs=.46, glow=.6) + AGUA(p, 1206, "ori_ocaso", "ag0", amp=5, k=2, h=300)
    s += PLAYA(p, 1420, "ori_ocaso", 4, 0) + glowc(p, 560, 1640, 520, "#ff9a3a", .5, 3, "fg2")
    s += TAM(f"{p}e", p, 300, 1660, 1.35, "front", "calm", old=True, k=1, tint="dusk") + TAW(f"{p}b", p, 850, 1700, 1.2, "front", "calm", k=0, tint="dusk", flip=-1) + TNI(f"{p}n", p, 700, 1740, 1.5, tint="dusk", state="surprised")
    s += fogata(f"{p}f", p, 530, 1730, 1.0) + brasas(p, 8, 4, 430, 640, 1480, 1700)
    html, css, jn = NOMBRE(p, "LOS TAMANACOS", 292, 128, "#ffd98a", .15, d - .55)
    js = CAM(p, 1.0, 1.1, 0, -20, 0, -10) + ORIJS(p, d) + FLAMES(f"{p}f", d) + FLK(f".{p}-fg2", d, .35, .6, .13, 3) + EMBERS(p, d) + GLOWPULSE(f".{p}-gw", d, .3, .8, .8) + jn
    js += VIVO(f"{p}e", d) + VIVO(f"{p}b", d, 1.4, 2.6, (1.2,)) + VIVO(f"{p}n", d, 1.8, 2.2, (.7, 2.1)) + TALK(f"{p}e", d) + FT(f"#{p}e-aR", {"rotation": -6, "svgOrigin": "0 0"}, {"rotation": -128, "duration": .6, "ease": "back.out(1.4)"}, .35) + SWAY(f".{p}-gr", 1.5, d, "540 1935")
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · y que llegó en canoa (silueta contra el sol)
def s05():
    p = "s05"; d = DUR[p]
    s = BG_ORI(p, "ori_oro", 5, 1240, sun_xy=(600, 1180, 132), domes=((150, 420, 300), (980, 380, 240))) + scrim(p, 740, 1090, .5, "#3a2430")
    s += ESTELA(p, 500, 1490, 560, col="#fff3cc") + AVCAN(f"{p}k", p, "side", "side", tint="sil")
    html, css = TITLE2(p, "LLEGÓ", "EN CANOA", 292, 146, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + ORIJS(p, d) + MOVE(f"{p}k", 400, 560, 0, d, 1470, 1462, 1.12, 1.16) + AVJS(f"{p}k", d) + FT(f".{p}-es", {"x": -80}, {"x": 70, "duration": d, "ease": "none"}, 0) + TIN(f"#{p}-t", .24, d - .46)
    return wrap(p, s, js, html, css)

def _RAYOLUZ(p): return ""

# ---------------------------------------------------------------- 6 · una vez el agua… (lluvia; el río sube hasta las casas)
def s06():
    p = "s06"; d = DUR[p]
    s = BG_ORI(p, "ori_diluvio", 6, 1150, domes=((230, 420, 330), (860, 460, 380)), fog_op=.3) + PLAYA(p, 1360, "ori_diluvio", 6, 0, grass=False)
    s += churuata(p, 300, 1500, 1.15, False) + churuata(p, 780, 1470, .95, False) + PAL_MOR(p, 990, 1560, .95, "ori_diluvio") + PAL_MOR(p, 70, 1600, 1.05, "ori_diluvio", seed=4)
    s += AGUA(p, 1560, "ori_diluvio", amp=22) + rain(p, 6, 110)
    js = CAM(p, 1.04, 1.12, 0, 0, 0, -10) + ORIJS(p, d) + AGUAJS(p, d, amp=90) + FT(f".{p}-ag", {"y": 90}, {"y": -130, "duration": d, "ease": "sine.in"}, 0) + LLUVIA(p, d) + MORJS(p, d, deg=5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · el agua lo cubrió todo (solo asoman las copas de las palmas y se hunden)
def s07():
    p = "s07"; d = DUR[p]
    s = BG_ORI(p, "ori_diluvio", 7, 1190, domes=((200, 460, 300), (800, 560, 420)), jungle=False, wat=False, fog_op=.3)
    s += AGUA(p, 1180, "ori_diluvio", "ag2", amp=16, k=1, seed=8)
    s += "".join(PAL_MOR(p, x, y, sc, "ori_diluvio", seed=k) for k, (x, y, sc) in enumerate(((170, 1820, .9), (470, 1900, 1.0), (760, 1840, .92), (980, 1930, 1.05))))
    s += churuata(p, 620, 1560, 1.0, False) + AGUA(p, 1420, "ori_diluvio", amp=34, seed=5) + rain(p, 9, 110)
    html, css = TITLE2(p, "EL AGUA LO", "CUBRIÓ TODO", 292, 132, "#f6f1de", "#9fe6dc")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + ORIJS(p, d) + AGUAJS(p, d, "ag2", 50) + AGUAJS(p, d, amp=100) + FT(f".{p}-ag2", {"y": 30}, {"y": -130, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-ag", {"y": 60}, {"y": -250, "duration": d * .92, "ease": "power1.inOut"}, 0)
    js += LLUVIA(p, d) + MORJS(p, d, deg=6) + TIN(f"#{p}-t", .2, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · solo un hombre y una mujer se salvaron (abrazados en lo alto, bajo la lluvia)
def s08():
    p = "s08"; d = DUR[p]
    s = BG_ORI(p, "ori_diluvio", 8, 1240, domes=((120, 360, 120), (960, 340, 100)), jungle=False, fog_op=.3) + AGUA(p, 1500, "ori_diluvio", amp=20)
    s += _dome(540, 1980, 1300, 330, "#2c474d", "#8ac0b8")
    s += TAM(f"{p}a", p, 440, 1720, 1.7, "front", "sad", tint="lluvia", k=0) + TAW(f"{p}b", p, 640, 1730, 1.62, "front", "scared", tint="lluvia", k=1) + rain(p, 12, 110)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + ORIJS(p, d) + AGUAJS(p, d, amp=90) + FT(f".{p}-ag", {"y": 40}, {"y": -30, "duration": d, "ease": "sine.inOut"}, 0) + LLUVIA(p, d)
    js += VIVO(f"{p}a", d, 1.6, 1.4, (.7, 1.9)) + VIVO(f"{p}b", d, 2.0, 1.2, (1.1, 2.2)) + ARMS(f"{p}a", 0, -52) + ARMS(f"{p}b", 46, 0) + FT(f"#{p}b-hairb", {"x": 0}, {"x": 16, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .5)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · en la cima de un monte (plano general: un punto en medio del agua)
def s09():
    p = "s09"; d = DUR[p]
    s = BG_ORI(p, "ori_diluvio", 9, 1080, domes=(), jungle=False, fog_op=.34) + glowc(p, 540, 1010, 460, "#e8f4d0", .3, 4, "cl2")
    s += _dome(540, 1440, 460, 190, "#3a5a5e", "#c8ece0") + TAM(f"{p}a", p, 515, 1262, .36, "back", tint="lluvia") + TAW(f"{p}b", p, 565, 1264, .34, "back", tint="lluvia", k=1)
    s += AGUA(p, 1420, "ori_diluvio", amp=14) + rain(p, 15, 80)
    js = CAMAT(p, 540, 1300, 1.75, 1.0, 540, 1300, 540, 1330, 0, None, "power1.out") + ORIJS(p, d) + AGUAJS(p, d, amp=70) + LLUVIA(p, d) + PULSE(f".{p}-cl2", d, .15, .7) + PBREATH(f"{p}a", d, 3, 1.0) + PBREATH(f"{p}b", d, 3, .9)
    js += FT(f"#{p}-rain", {"opacity": .5}, {"opacity": .12, "duration": d, "ease": "power1.in"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · entonces apareció una canoa (sale de la bruma, con la luz detrás)
def s10():
    p = "s10"; d = DUR[p]
    s = BG_ORI(p, "ori_bruma", 10, 1120, sun_xy=(560, 700, 74), domes=((170, 360, 200), (940, 380, 260)), jungle=False, fog_op=.4) + glowc(p, 560, 1180, 520, "#fff4c8", .5, 4, "cl2")
    s += AVCAN(f"{p}k", p, "front", "side", tint="dawn")
    s += "".join(bruma(p, x, y, rx, 90, .7, 30 + k, "br2", "#f0f0d4") for k, (x, y, rx) in enumerate(((300, 1320, 420), (820, 1380, 460), (520, 1260, 380))))
    s += _dome(150, 1990, 760, 420, "#24464a", "#a8d0c0") + TAM(f"{p}a", p, 150, 1650, 1.0, "back", tint="lluvia") + TAW(f"{p}b", p, 290, 1690, .95, "back", tint="lluvia", k=1)
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -10) + ORIJS(p, d) + PULSE(f".{p}-cl2", d, .5, 1.0) + MOVE(f"{p}k", 700, 640, 0, d, 1300, 1390, .5, .92, "power1.inOut") + AVJS(f"{p}k", d)
    js += FT(f"#{p}k-mv", {"opacity": 0}, {"opacity": 1, "duration": .9, "ease": "power1.in"}, .05) + FT(f".{p}-br2", {"opacity": .75, "x": 0}, {"opacity": .12, "x": 130, "duration": d, "ease": "power1.inOut", "stagger": .1}, 0)
    js += VIVO(f"{p}a", d, 1.0, 2.0, ()) + VIVO(f"{p}b", d, 1.2, 1.8, ()) + FT(f"#{p}b-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -140, "duration": .6, "ease": "back.out(1.5)"}, round(T(p, 3, 3, -.1), 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 11 · era Amalivaca (primer plano)
def s11():
    p = "s11"; d = DUR[p]
    s = BG_ORI(p, "ori_bruma", 11, 1180, sun_xy=(880, 720, 66), domes=((180, 420, 300),), jungle=False, fog_op=.35) + glowc(p, 540, 1330, 620, "#ffe08a", .55, 4, "au") + f'<g transform="translate(540,1290)"><g class="{p}-hr">{halo_rayos(p + "h", 200, 18, "#ffe8a0", .5)}</g></g>'
    s += AMA(f"{p}a", p, 540, 2010, 2.6, "front", "calm")
    html, css, jn = NOMBRE(p, "AMALIVACA", 292, 168, "#ffcf6e", .12, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + ORIJS(p, d) + GLOWPULSE(f".{p}-au", d, .35, .65, .8) + ROTJS(f".{p}-hr", d, 14) + VIVO(f"{p}a", d, 1.4, 1.5, (.75,)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 12 · el padre de los tamanacos (su figura enorme y translúcida sobre su gente)
def s12():
    p = "s12"; d = DUR[p]
    s = BG_ORI(p, "ori_oro", 12, 1230, sun_xy=(540, 730, 120), rays_on=True, domes=((150, 420, 300), (960, 400, 260))) + glowc(p, 540, 820, 620, "#fff0b8", .5, 4, "au")
    s += f'<g id="{p}-big" opacity=".72">' + AMA(f"{p}a", p, 540, 1470, 2.75, "front", "calm", shadow=False) + '</g>' + scrim(p, 780, 1090, .42, "#2a1c28") + PLAYA(p, 1520, "ori_oro", 5, 0, grass=False)
    for k, (x, fn) in enumerate(((120, TAM), (290, TAW), (460, TAM), (630, TAW), (800, TAM), (960, TAW))): s += fn(f"{p}t{k}", p, x, 1720 + (k % 2) * 26, 1.0, "front", "calm", k=k, tint="dawn")
    s += TNI(f"{p}n", p, 545, 1800, 1.15, tint="dawn")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d) + GLOWPULSE(f".{p}-au", d, .35, .6, .9) + FT(f"#{p}-big", {"opacity": 0}, {"opacity": .72, "duration": .6, "ease": "power1.out"}, .05) + VIVO(f"{p}a", d, 1.0, 2.0, (1.0,))
    js += FT(f"#{p}a-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 58, "duration": .9, "ease": "power2.out"}, .15) + FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -58, "duration": .9, "ease": "power2.out"}, .15)
    js += "".join(PBREATH(f"{p}t{k}", d, 4, .7 + k * .06) + BLINK(f"{p}t{k}", [.4 + k * .18]) for k in range(6)) + PBREATH(f"{p}n", d, 5, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · con su hermano Vochi (los dos en la curiara)
def s13():
    p = "s13"; d = DUR[p]
    s = BG_ORI(p, "ori_bruma", 13, 1130, sun_xy=(200, 720, 70), domes=((900, 420, 330), (560, 300, 180)), jungle=False, fog_op=.35) + ESTELA(p, 520, 1640, 700, col="#fbf8dc")
    s += AVCAN(f"{p}k", p, "front", "front") + AGUA(p, 1700, "ori_bruma", amp=14)
    html, css, jn = NOMBRE(p, "VOCHI", 292, 168, "#bfe6f0", T(p, 3, 13, -.1), d - .5)
    js = CAMAT(p, 420, 1400, 1.0, 1.16, 420, 1400) + ORIJS(p, d) + AGUAJS(p, d) + MOVE(f"{p}k", 500, 580, 0, d, 1590, 1586, 1.5, 1.5) + AVJS(f"{p}k", d) + BLINK(f"{p}kv", [.5, 1.3]) + FT(f".{p}-es", {"x": -70}, {"x": 60, "duration": d, "ease": "none"}, 0) + jn
    return wrap(p, s, js, html, css)

