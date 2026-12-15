# =========================================================== ESCENAS 12–24 · el error, el acantilado, la Sayona, el hombre infiel
# ---------------------------------------------------------------- 12 · al darse cuenta de su error
def s12():
    p = "s12"; d = DUR[p]
    s = LLROAD(p, 12, (160, 560, 70), 1180, ((990, 1.0), (330, .5)), 100)
    s += CAS(f"{p}c", p, 540, 1330, 1.9, "front", "scared", "night", flower="#ffcf6e") + DARK(.16, "#040814")
    s += f'<g id="{p}-mc" transform="translate(300,1560)"><g id="{p}-mq">{machete(0, 0, 1.0, 74, "#9fb1c6")}</g></g>'
    js = CAM(p, 1.0, 1.2, 0, 0, 0, 14) + LLJS(p, d) + PBREATH(f"{p}c", d, 6, .5) + IDLE(f"{p}c", d, 2.0, 1.6) + BLINK(f"{p}c", [.5])
    js += FT(f"#{p}c-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -9, "duration": 1.1, "ease": "power1.out", "immediateRender": False}, .4)
    js += FT(f"#{p}-mq", {"y": -520, "rotation": -40, "svgOrigin": "0 0"}, {"y": 0, "rotation": 0, "duration": .45, "ease": "bounce.out"}, .12)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · corrió sin rumbo por la sabana
def s13():
    p = "s13"; d = DUR[p]
    s = BG_LLANO(p, 13, 1230, (860, 520, 80), "llano", ((90, 1.0), (440, .6), (780, .8), (1010, 1.1)), 130) + FOGBANK(p, (1330, 1480), .22)
    s += CAS(f"{p}c", p, -160, 1690, 1.55, "side", "scared", "night", flip=1)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + LLJS(p, d, 3.0) + WALK(f"{p}c", -160, 1240, 0, d, .36, 44, ("aL", "aR"), 12)
    js += FT(f"#{p}c-hairb", {"rotation": 6, "svgOrigin": "0 -250"}, {"rotation": -10, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .3))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 14 · se arrojó por un acantilado
def s14():
    p = "s14"; d = DUR[p]
    s = defs(p, "llano") + sky(p, "llano") + stars(p, 14, 120, 900) + moon(p, 880, 500, 84) + wisps(p, 23, [300, 470, 650], "#7d93cf", .14)
    s += (f'<defs><linearGradient id="{p}-ab" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#16284a"/><stop offset=".45" stop-color="#070d1c"/><stop offset="1" stop-color="#010204"/></linearGradient></defs>'
          f'<rect x="0" y="980" width="1080" height="940" fill="url(#{p}-ab)"/>') + glowc(p, 800, 1500, 420, "#9fb8e8", .3, 0, "gb") + FOGBANK(p, (1180, 1400, 1640), .2)
    s += risco(p, 560, 1040, "#070b13", "#4a5c80", -1, 7)
    s += MV(f"{p}c", CAS(f"{p}c", p, 0, 0, 1.0, "side", "scared", "night", flower="#ffcf6e"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -30, "none") + FOG(p, 120) + FT(f".{p}-gb", {"opacity": .2}, {"opacity": .55, "duration": d, "ease": "sine.inOut"}, 0)
    t_edge = round(max(.45, T(p, 4, 14, .12)), 3)
    js += MOVE(f"{p}c", 110, 520, 0, t_edge, 1040, 1040, 1.25, 1.25, "power1.in") + MOVE(f"{p}c", 520, 760, t_edge, round(d - .1, 3), 1040, 1990, 1.25, .9, "power2.in", False)
    js += FT(f"#{p}c-lL", {"rotation": -42, "svgOrigin": "0 0"}, {"rotation": 42, "duration": .17, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(t_edge / .17))}, 0) + FT(f"#{p}c-lR", {"rotation": 42, "svgOrigin": "0 0"}, {"rotation": -42, "duration": .17, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(t_edge / .17))}, 0)
    js += FT(f"#{p}c", {"rotation": 0, "svgOrigin": "0 -150"}, {"rotation": 250, "duration": d - t_edge - .1, "ease": "power1.in", "immediateRender": False}, t_edge)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · desde entonces: el vaho blanco sube del abismo
def s15():
    p = "s15"; d = DUR[p]
    s = defs(p, "llano") + sky(p, "llano") + stars(p, 15, 120, 900) + moon(p, 200, 560, 80)
    s += (f'<defs><linearGradient id="{p}-ab" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#16284a"/><stop offset=".45" stop-color="#070d1c"/><stop offset="1" stop-color="#010204"/></linearGradient></defs>'
          f'<rect x="0" y="980" width="1080" height="940" fill="url(#{p}-ab)"/>') + risco(p, 360, 1040, "#070b13", "#4a5c80", -1, 7)
    s += FOGBANK(p, (1240, 1480, 1700), .34) + glowc(p, 760, 1700, 460, "#dfe9ff", .55, 0, "mist") + glowc(p, 700, 1560, 300, "#f2f6ff", .5, 1, "mist")
    s += SY(f"{p}s", p, "front", acol="#e6efff")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + FOG(p, 160) + FT(f".{p}-mist", {"y": 220, "opacity": 0}, {"y": -300, "opacity": .85, "duration": d, "ease": "power1.out"}, 0)
    js += MOVE(f"{p}s", 760, 740, 0, d, 2150, 1660, .9, 1.15, "power1.out") + FT(f"#{p}s-mv", {"opacity": 0}, {"opacity": .85, "duration": d * .9, "ease": "power1.in"}, 0) + SYIDLE(f"{p}s", d, 3, 1.4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · su espíritu vaga por los caminos del llano
def s16():
    p = "s16"; d = DUR[p]
    s = LLROAD(p, 16, (860, 610, 84), 1180, ((90, 1.0), (1010, 1.1), (360, .5)), 130) + FOGBANK(p, (1260, 1420, 1600), .26)
    s += SY(f"{p}s", p, "back")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -12) + LLJS(p, d) + MOVE(f"{p}s", 540, 560, 0, d, 1840, 1300, 1.5, .55, "power1.inOut") + SYIDLE(f"{p}s", d, 2.8, 2.2) + FLOATBOB(f"{p}s", d, 10, 1.8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · vestida con una saya blanca
def s17():
    p = "s17"; d = DUR[p]
    s = LLROAD(p, 17, (170, 600, 80), 1180, ((990, 1.0), (330, .5)), 120) + glowc(p, 540, 1380, 520, "#cfe0ff", .38, 0, "hl") + FOGBANK(p, (1300, 1560), .2)
    s += SY(f"{p}s", p, "front")
    html, css, jn = NOMBRE(p, "UNA SAYA BLANCA", 292, 96, "#dfe9ff", T(p, 5, 10, -.15), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 540, 1740, 1.7) + SYIDLE(f"{p}s", d, 2.0, 1.9, .06) + FLOATBOB(f"{p}s", d, 12, 2.0) + jn
    js += FT(f".{p}-hl", {"opacity": .25}, {"opacity": .6, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · la llaman: la Sayona (título)
def s18():
    p = "s18"; d = DUR[p]
    s = LLROAD(p, 18, (130, 720, 80), 1180, ((90, 1.0), (1010, 1.1), (330, .5)), 140) + glowc(p, 540, 1260, 420, "#9fb8ff", .3, 0, "hl")
    s += SY(f"{p}s", p, "front")
    html, css = TITLE2(p, "LA", "SAYONA", 292, 150, "#f6f1de", "#dfe9ff")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + LLJS(p, d) + PLACE(f"{p}s", 540, 1700, 1.3) + SYIDLE(f"{p}s", d, 2.4, 2.2) + FLOATBOB(f"{p}s", d, 8, 2.0) + TIN(f"#{p}-t", T(p, 5, 17, -.2), d - .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 19 · una mujer alta y hermosa (junto a un hombre pequeño)
def s19():
    p = "s19"; d = DUR[p]
    s = LLROAD(p, 19, (170, 560, 76), 1180, ((990, 1.0), (330, .5)), 130) + FOGBANK(p, (1280, 1500), .2)
    s += SY(f"{p}s", p, "front") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "calm", "night"))
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 690, 1700, 1.3) + SYIDLE(f"{p}s", d, 2.2, 2.2) + FLOATBOB(f"{p}s", d, 9, 2.2)
    js += MOVE(f"{p}m", 250, 340, 0, d, 1760, 1760, 1.0, 1.0, "power1.out") + FT(f"#{p}m-body", {"y": 0}, {"y": -4, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 20 · de largo cabello negro
def s20():
    p = "s20"; d = DUR[p]
    s = LLROAD(p, 20, (850, 560, 70), 1180, ((990, 1.0), (330, .5)), 150)
    s += SY(f"{p}s", p, "back")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 12) + LLJS(p, d) + PLACE(f"{p}s", 540, 2080, 2.3) + SYIDLE(f"{p}s", d, 5.5, 1.3, .03) + FLOATBOB(f"{p}s", d, 8, 1.6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · esperando a los hombres infieles (bajo el samán)
def s21():
    p = "s21"; d = DUR[p]
    s = LLROAD(p, 21, (150, 520, 70), 1180, ((990, 1.0), (330, .5)), 120)
    s += saman(p, 520, 1480, .95, "#04080e", "#2d4a5c", "sm", 6) + FOGBANK(p, (1300, 1520), .22)
    s += SY(f"{p}s", p, "front") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "side", "calm", "night", flip=-1))
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + SWAY(f".{p}-sm", 0.6, d, "0 -440", 0) + PLACE(f"{p}s", 470, 1620, .95) + SYIDLE(f"{p}s", d, 2.0, 2.0) + FLOATBOB(f"{p}s", d, 7, 2.0)
    js += MOVE(f"{p}m", 1120, 790, 0, d, 1640, 1640, .8, .8, "power1.out") + LEGS(f"{p}m", d, .5, 16)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · los enamora
def s22():
    p = "s22"; d = DUR[p]
    s = LLROAD(p, 22, (880, 620, 76), 1180, ((90, 1.0), (330, .5)), 130) + FOGBANK(p, (1300, 1560), .2)
    hs, hj = HEARTS(p, 8, 380, 700, 1250, .15, d, 3)
    s += SY(f"{p}s", p, "front") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "side", "calm", "night", flip=-1)) + hs
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 380, 1660, 1.05) + SYIDLE(f"{p}s", d, 2.0, 1.6) + FLOATBOB(f"{p}s", d, 7, 1.6)
    js += MOVE(f"{p}m", 760, 640, 0, .9, 1680, 1680, 1.05, 1.05, "power1.out") + hj
    return wrap(p, s, js)

# ---------------------------------------------------------------- 23 · los lleva lejos…
def s23():
    p = "s23"; d = DUR[p]
    s = LLROAD(p, 23, (860, 600, 84), 1180, ((90, 1.0), (1010, 1.1), (360, .5)), 140) + FOGBANK(p, (1260, 1440, 1640), .26)
    s += SY(f"{p}s", p, "back") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "calm", "night"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + MOVE(f"{p}s", 520, 548, 0, d, 1760, 1290, 1.25, .42, "power1.inOut") + SYIDLE(f"{p}s", d, 2.6, 2.0) + FLOATBOB(f"{p}s", d, 9, 1.8)
    js += MOVE(f"{p}m", 640, 580, 0, d, 1840, 1310, 1.25, .38, "power1.inOut") + LEGS(f"{p}m", d, .5, 18)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 24 · cuando se confían, su rostro cambia
def s24():
    p = "s24"; d = DUR[p]
    s = LLROAD(p, 24, (170, 540, 74), 1180, ((990, 1.0), (330, .5)), 140) + glowc(p, 540, 1260, 520, "#9fb8ff", .26, 0, "hl")
    s += SY(f"{p}s", p, "front", acol="#e6efff") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "scared", "night"))
    t_ch = T(p, 7, 11, -.12)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, 10, "power1.in") + LLJS(p, d) + PLACE(f"{p}s", 540, 2330, 2.8) + SYIDLE(f"{p}s", d, 1.2, 2.4, .02) + MOVE(f"{p}m", 220, 200, 0, d, 2090, 2090, 1.3, 1.3, "none")
    js += FACE_TURN(f"{p}s", t_ch, .3) + PUPILS(f"{p}s", t_ch + .1, d - t_ch, .14) + SHAKE(p, t_ch + .05, 12, 6, .045) + RED_FLASH(p, t_ch, .4, .18, "#9fc0ff")[1]
    return wrap(p, s + RED_FLASH(p, t_ch, .4, .18, "#9fc0ff")[0], js)

