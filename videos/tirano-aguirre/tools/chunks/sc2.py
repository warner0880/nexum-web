# =========================================================== ESCENAS 14–28 · Barquisimeto, su hija, su alma sin reposo, el fuego que vaga por el llano, el pantano y los campesinos
def CRUZ(p, x, y, s=1.0, helm=True, cls="cz"):
    """cruz de madera sobre un montículo de tierra con el morrión de Aguirre colgado de ella"""
    g = (f'<g class="{p}-{cls}" transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="6" rx="190" ry="20" fill="#000" opacity=".35"/><path d="M-170 6 Q0 -60 170 6 L150 24 L-150 24Z" fill="#1c140e"/>'
         '<rect x="-14" y="-380" width="28" height="390" rx="4" fill="#4a3220"/><rect x="-92" y="-300" width="184" height="26" rx="4" fill="#4a3220"/><path d="M-14 -380 L-14 10" stroke="#fff" stroke-width="4" opacity=".1"/>')
    if helm: g += f'<g transform="translate(0,-392) rotate(-10) scale(.5)">{_morrion(True)}</g>'
    return g + '</g>'

# ---------------------------------------------------------------- 14 · llegó a Barquisimeto
def s14():
    p = "s14"; d = DUR[p]
    s = BG_PB(p, "dusk", 14, 1260, True, 740, (240, 760, 72)) + scrim(p, 780, 1120, .4, "#1a0c14")
    s += MV(f"{p}a", AGUIRRE(f"{p}a", p, 0, 0, 1.0, "side", "calm", "dusk"))
    html, css, tj = TITLE_ONE(p, "BARQUISIMETO", 292, 118, "#f6f1de", .1, d - .45)
    js = CAM(p, 1.0, 1.08, 0, -20, 0, 10) + FT(f".{p}-far", {"x": -14}, {"x": 14, "duration": d, "ease": "none"}, 0) + SWAY(f".{p}-gr", 1.4, d, "540 1700") + FOG(p, 120)
    js += MOVE(f"{p}a", 120, 520, 0, d, 1700, 1700, 1.45, 1.45) + LEGS(f"{p}a", d, .66, 18, 0, bob=5) + tj
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 15 · rodeado, sin salida (los enemigos cierran el cerco)
def s15():
    p = "s15"; d = DUR[p]
    s = BG_PB(p, "night", 15, 1260, True, 760, None, (860, 700, 70), 110) + scrim(p, 780, 1120, .35, "#05080f")
    L = f'<g id="{p}-ml">' + marcha(p, -420, 1370, 6, .62, "#05080e", "mc", 72, False, "#3a2a2a") + glowc(p, -330, 1200, 120, "#ff8a30", .55, 3, "tl") + glowc(p, -120, 1215, 110, "#ff8a30", .5, 3, "tl") + '</g>'
    R_ = f'<g id="{p}-mr"><g transform="translate(1080,0) scale(-1,1)">' + marcha(p, -420, 1370, 6, .62, "#05080e", "mq", 72, False, "#3a2a2a") + '</g>' + glowc(p, 1410, 1200, 120, "#ff8a30", .55, 3, "tl") + glowc(p, 1200, 1215, 110, "#ff8a30", .5, 3, "tl") + '</g>'
    s += L + R_ + MV(f"{p}a", AGUIRRE(f"{p}a", p, 0, 0, 1.0, "back", "calm", "night"))
    nh, nc, nj = NOMBRE(p, "SIN SALIDA", 292, 140, "#ff8a6a", T(p, 4, 4, -.1), d - .45)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 10) + FT(f"#{p}-ml", {"x": 0}, {"x": 520, "duration": d, "ease": "power1.inOut"}, 0) + FT(f"#{p}-mr", {"x": 0}, {"x": -520, "duration": d, "ease": "power1.inOut"}, 0)
    js += FT(f".{p}-mc", {"y": 0}, {"y": -8, "duration": .24, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .24)}, 0) + FT(f".{p}-mq", {"y": 0}, {"y": -8, "duration": .24, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .24)}, 0)
    js += FLK(f".{p}-tl", d, .6, 1.0, .12, 3) + PLACE(f"{p}a", 540, 1760, 1.6) + PBREATH(f"{p}a", d, 4, 1.0) + nj
    return wrap(p, s, js, nh, nc)

# ---------------------------------------------------------------- 16 · y ahí mató a su propia hija (la vela se apaga)
def s16():
    p = "s16"; d = DUR[p]
    s = defs(p, "interior") + f'<defs><linearGradient id="{p}-wl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#241610"/><stop offset="1" stop-color="#0e0805"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#{p}-wl)"/>'
    s += f'<rect y="1380" width="1080" height="540" fill="#1c1008"/><rect y="1380" width="1080" height="8" fill="#3a2414"/>'
    s += f'<rect x="740" y="520" width="230" height="330" fill="#1a1230"/><rect x="740" y="520" width="230" height="330" fill="none" stroke="#4a2e1c" stroke-width="14"/><path d="M855 520 L855 850 M740 685 L970 685" stroke="#4a2e1c" stroke-width="9"/>'
    s += glowc(p, 855, 690, 340, "#ff7a2a", .0, 6, "wn") + glowc(p, 480, 1250, 520, "#ffb347", .42, 1, "gl") + vela(p, 480, 1400, 1.6, f"{p}-fl") + scrim(p, 780, 1120, .3, "#0c0603")
    s += MV(f"{p}a", AGUIRRE(f"{p}a", p, 0, 0, 1.0, "side", "sad", "amber", -1)) + MV(f"{p}g", child(f"{p}g", p, 0, 0, 1.0, False, "amber", "calm", 1))
    s += f'<rect id="{p}-dk" width="1080" height="1920" fill="#030201" opacity="0"/>' + glowc(p, 855, 690, 340, "#ff7a2a", .0, 7, "wn2")
    tk = T(p, 4, 8, -.05)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 10) + FLK(f"#{p}-fl", tk, .7, 1.0, .1, 5) + FLK(f".{p}-gl", tk, .6, 1.0, .13, 3) + PLACE(f"{p}a", 300, 1690, 1.7) + PBREATH(f"{p}a", d, 3, 1.4) + PLACE(f"{p}g", 700, 1690, 1.45) + PBREATH(f"{p}g", d, 3, 1.1)
    js += TO(f"#{p}-fl", {"opacity": 0, "duration": .14}, tk) + TO(f".{p}-gl", {"opacity": 0, "duration": .25}, tk) + TO(f"#{p}-dk", {"opacity": .86, "duration": .5, "ease": "power2.in"}, round(tk + .05, 3))
    js += FT(f".{p}-wn2", {"opacity": 0}, {"opacity": .5, "duration": .9, "ease": "power1.in", "immediateRender": False}, round(tk + .5, 3)) + FT(f".{p}-wn2", {"opacity": .5}, {"opacity": .75, "duration": .25, "yoyo": True, "repeat": 6, "ease": "sine.inOut", "immediateRender": False}, round(tk + 1.4, 3))
    js += TO(f"#{p}g-mv", {"opacity": 0, "duration": .4}, round(tk + .3, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · para que no cayera en manos de sus enemigos (vista desde arriba: las antorchas cierran el cerco)
def s17():
    p = "s17"; d = DUR[p]
    s = f'<defs><radialGradient id="{p}-tg"><stop offset="0" stop-color="#ffd27a" stop-opacity=".9"/><stop offset=".35" stop-color="#ff8a30" stop-opacity=".5"/><stop offset="1" stop-color="#ff5a10" stop-opacity="0"/></radialGradient>'
    s += f'<radialGradient id="{p}-gr0" cx=".5" cy=".6" r=".8"><stop offset="0" stop-color="#2a1e18"/><stop offset="1" stop-color="#07050a"/></radialGradient></defs><rect width="1080" height="1920" fill="url(#{p}-gr0)"/>'
    r = R(17)
    for k in range(40): s += f'<ellipse cx="{r.randint(0, 1080)}" cy="{r.randint(0, 1920)}" rx="{r.randint(30, 120)}" ry="{r.randint(12, 40)}" fill="#000" opacity="{r.uniform(.12, .3):.2f}"/>'
    s += hacienda_cenit(p, 540, 1160, 1.15, "#a8452f", "#7a2e20", "#e8dcc0") + scrim(p, 780, 1120, .25, "#07050a")
    N = 18
    for k in range(N):
        a = k * 6.2832 / N + .2; rr = 900 if k % 2 == 0 else 1000
        x = 540 + rr * math.cos(a) * .86; y = 1160 + rr * math.sin(a) * 1.0
        s += f'<g id="{p}-tc{k}"><circle cx="{x:.0f}" cy="{y:.0f}" r="92" fill="url(#{p}-tg)"/><circle cx="{x:.0f}" cy="{y:.0f}" r="10" fill="#ffb85a"/></g>'
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 0)
    for k in range(N):
        a = k * 6.2832 / N + .2; rr0 = 900 if k % 2 == 0 else 1000; dx = -rr0 * math.cos(a) * .86; dy = -rr0 * math.sin(a)
        f = .72 - (k % 3) * .02
        js += FT(f"#{p}-tc{k}", {"x": 0, "y": 0}, {"x": round(dx * f, 1), "y": round(dy * f, 1), "duration": d - .1, "ease": "power1.inOut"}, 0)
    js += FLK(f"#{p}-tc0", d, .7, 1.0, .12, 1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · murió en esas tierras (la cruz con el morrión)
def s18():
    p = "s18"; d = DUR[p]
    s = BG_HIST(p, 18, 1240, (790, 780, 84), ((110, .85), (990, 1.0)), 0) + scrim(p, 780, 1120, .45, "#1a0c14") + birds(p, 4, 18, 430, .8, "#1a1018")
    s += CRUZ(p, 540, 1660, 1.55)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 10) + LLJS(p, d) + SWAY(f".{p}-cz", .6, d, "540 1660") + FLOCK(p, .2, d, 4, "flock", -340, 1500, 30, .22)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · su alma no encontró reposo (una luz se alza de la tumba)
def s19():
    p = "s19"; d = DUR[p]
    s = BG_LLANO(p, 19, 1240, (850, 720, 78)) + scrim(p, 780, 1120, .35)
    s += CRUZ(p, 540, 1660, 1.55) + LUZ_SUELO(p, 540, 1670, 300, 44, "#9fd0ff", .3, "fz")
    s += MV(f"{p}f", fuego_fatuo(f"{p}f", p, 0, 0, 1.0, glow_r=230))
    t0 = T(p, 5, 4, -.1)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + MOVE(f"{p}f", 540, 470, t0, round(t0 + 1.2, 3), 1500, 1330, .3, .55, "power1.out") + MOVE(f"{p}f", 470, 620, round(t0 + 1.2, 3), d, 1330, 1180, .55, .7, "sine.inOut", False) + FFJS(f"{p}f", d, .7, 2)
    js += FT(f"#{p}f-mv", {"opacity": 0}, {"opacity": 1, "duration": .6, "immediateRender": False}, round(t0, 3)) + FLK(f".{p}-fz", d, .6, 1.0, .15, 6) + SWAY(f".{p}-cz", .6, d, "540 1660")
    return wrap(p, s, js)

# ---------------------------------------------------------------- 20 · en las noches más oscuras
def s20():
    p = "s20"; d = DUR[p]
    s = BG_OSCURO(p, 20, 1250, 190) + scrim(p, 780, 1120, .15, "#02040a")
    html = f'<div id="{p}-t"><span>LAS NOCHES</span><span class="b">MÁS OSCURAS</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 126, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#9fb4d8; }}'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 10) + FT(f".{p}-gr", {"x": -12}, {"x": 12, "duration": d, "ease": "sine.inOut"}, 0) + FOG(p, 100) + TIN(f"#{p}-t", .25, d - .5)
    js += FT(f".{p}-star", {"opacity": .6}, {"opacity": 1, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .8), "stagger": .05}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · vaga por el llano como un fuego
def s21():
    p = "s21"; d = DUR[p]
    s = BG_OSCURO(p, 21, 1250, 170) + scrim(p, 780, 1120, .2, "#02040a")
    s += MV(f"{p}g", LUZ_SUELO(p, 0, 0, 260, 38, "#9fd0ff", .34, "fz")) + MV(f"{p}f", fuego_fatuo(f"{p}f", p, 0, 0, 1.0, glow_r=250))
    js = CAM(p, 1.0, 1.08, 0, 30, 0, 10) + FT(f".{p}-gr", {"x": -12}, {"x": 12, "duration": d, "ease": "sine.inOut"}, 0) + FOG(p, 100) + FFJS(f"{p}f", d, .7, 4) + FLK(f".{p}-fz", d, .6, 1.0, .14, 3)
    js += MOVE(f"{p}f", -120, 1200, 0, d, 1250, 1300, .6, .7, "sine.inOut") + MOVE(f"{p}g", -120, 1200, 0, d, 1368, 1400, 1.0, 1.1, "sine.inOut")
    js += FT(f"#{p}f", {"y": 0}, {"y": -34, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .9)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · se apaga
def s22():
    p = "s22"; d = DUR[p]
    s = BG_OSCURO(p, 22, 1250, 170) + scrim(p, 780, 1120, .2, "#02040a")
    s += MV(f"{p}g", LUZ_SUELO(p, 0, 0, 260, 38, "#9fd0ff", .34, "fz")) + MV(f"{p}f", fuego_fatuo(f"{p}f", p, 0, 0, 1.0, glow_r=250))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 10) + FT(f".{p}-gr", {"x": -12}, {"x": 12, "duration": d, "ease": "sine.inOut"}, 0) + FOG(p, 100) + FFJS(f"{p}f", d, .5, 5)
    js += MOVE(f"{p}f", 600, 600, 0, .75, 1310, 1310, 1.15, .06, "power2.in") + TO(f"#{p}f-mv", {"opacity": 0, "duration": .2}, .6) + MOVE(f"{p}g", 600, 600, 0, .75, 1480, 1480, 1.0, .05, "power2.in") + TO(f"#{p}g-mv", {"opacity": 0, "duration": .2}, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 23 · se enciende (más cerca)
def s23():
    p = "s23"; d = DUR[p]
    s = BG_OSCURO(p, 23, 1250, 170) + scrim(p, 780, 1120, .2, "#02040a")
    s += MV(f"{p}g", LUZ_SUELO(p, 0, 0, 260, 38, "#9fd0ff", .34, "fz")) + MV(f"{p}f", fuego_fatuo(f"{p}f", p, 0, 0, 1.0, glow_r=250)) + f'<rect id="{p}-fl" width="1080" height="1920" fill="#cfe8ff" opacity="0"/>'
    t0 = T(p, 6, 15, -.12)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + FT(f".{p}-gr", {"x": -12}, {"x": 12, "duration": d, "ease": "sine.inOut"}, 0) + FOG(p, 100) + FFJS(f"{p}f", d, .6, 6) + FLK(f".{p}-fz", d, .6, 1.0, .14, 3)
    js += MOVE(f"{p}f", 300, 300, round(t0, 3), round(t0 + .35, 3), 1330, 1330, .1, 1.0, "back.out(2.2)") + MOVE(f"{p}f", 300, 360, round(t0 + .35, 3), d, 1330, 1300, 1.0, 1.15, "none", False)
    js += FT(f"#{p}f-mv", {"opacity": 0}, {"opacity": 1, "duration": .12, "immediateRender": True}, round(t0, 3))
    js += FT(f"#{p}g-mv", {"opacity": 0}, {"opacity": 1, "duration": .4, "immediateRender": False}, round(t0, 3)) + MOVE(f"{p}g", 300, 360, 0, d, 1500, 1500, 1.0, 1.2, "none")
    js += TO(f"#{p}-fl", {"opacity": .35, "duration": .06}, round(t0, 3)) + TO(f"#{p}-fl", {"opacity": 0, "duration": .45, "ease": "power2.out"}, round(t0 + .06, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 24 · se mueve sin que nadie lo cargue (por el camino, sin nadie)
def s24():
    p = "s24"; d = DUR[p]
    s = BG_LLANO(p, 24, 1240, (170, 700, 80)) + sendero(p, 1240, 620, 620, 14, 1100) + scrim(p, 780, 1120, .3)
    s += MV(f"{p}g", LUZ_SUELO(p, 0, 0, 240, 36, "#9fd0ff", .32, "fz")) + MV(f"{p}f", fuego_fatuo(f"{p}f", p, 0, 0, 1.0, glow_r=250))
    js = CAM(p, 1.0, 1.1, 0, -20, 0, 10) + LLJS(p, d) + FFJS(f"{p}f", d, .7, 3) + FLK(f".{p}-fz", d, .6, 1.0, .14, 3)
    js += MOVE(f"{p}f", 640, 470, 0, d, 1180, 1330, .4, 1.0, "power1.in") + MOVE(f"{p}g", 640, 470, 0, d, 1262, 1470, .5, 1.1, "power1.in")
    js += FT(f"#{p}f", {"y": 0}, {"y": -22, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .8)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · aparece ante quien camina solo
def s25():
    p = "s25"; d = DUR[p]
    s = BG_LLANO(p, 25, 1240, (880, 780, 90)) + sendero(p, 1240, 560, 540, 14, 1300) + scrim(p, 780, 1120, .3)
    s += LUZ_SUELO(p, 580, 1262, 120, 20, "#9fd0ff", .3, "fz") + MV(f"{p}f", fuego_fatuo(f"{p}f", p, 0, 0, 1.0, glow_r=240)) + MV(f"{p}w", MANO(f"{p}w", p, 0, 0, 1.0, "calm", "back", "night"))
    js = CAM(p, 1.0, 1.1, 0, -10, 0, 10) + LLJS(p, d) + MOVE(f"{p}w", 520, 540, 0, d, 1740, 1600, 1.6, 1.2) + LEGS(f"{p}w", d, .62, 18, 0, bob=6)
    js += MOVE(f"{p}f", 580, 575, 0, d, 1170, 1180, .3, .42, "none") + FFJS(f"{p}f", d, .7, 3) + FT(f"#{p}f-mv", {"opacity": 0}, {"opacity": 1, "duration": .6, "immediateRender": False}, T(p, 7, 0, .3)) + FT(f".{p}-fz", {"opacity": 0}, {"opacity": 1, "duration": .6, "immediateRender": False}, T(p, 7, 0, .3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 26 · y se acerca despacio
def s26():
    p = "s26"; d = DUR[p]
    s = BG_LLANO(p, 26, 1240, (170, 700, 80)) + sendero(p, 1240, 600, 560, 14, 1300) + scrim(p, 780, 1120, .3)
    s += MV(f"{p}g", LUZ_SUELO(p, 0, 0, 260, 38, "#9fd0ff", .34, "fz")) + MV(f"{p}f", fuego_fatuo(f"{p}f", p, 0, 0, 1.0, eyes=True, glow_r=260)) + MV(f"{p}w", MANO(f"{p}w", p, 0, 0, 1.0, "calm", "back", "night"))
    js = CAM(p, 1.0, 1.16, 0, -30, 0, 20) + LLJS(p, d) + PLACE(f"{p}w", 330, 1740, 1.65) + PBREATH(f"{p}w", d, 3, 1.1) + SWING(f"#{p}w-aL", 1, -2, .1, d, 0, "0 0", "none")
    js += MOVE(f"{p}f", 600, 640, 0, d, 1210, 1300, .45, 1.15, "power1.in") + MOVE(f"{p}g", 600, 640, 0, d, 1280, 1460, .5, 1.25, "power1.in") + FFJS(f"{p}f", d, .6, 4) + FLK(f".{p}-fz", d, .6, 1.0, .14, 3)
    js += FT(f"#{p}f-eyes", {"opacity": 0}, {"opacity": .8, "duration": .5, "ease": "power1.in", "immediateRender": False}, round(d - 1.0, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 27 · gases del pantano
def s27():
    p = "s27"; d = DUR[p]
    s = BG_LLANO(p, 27, 1240, (850, 740, 82), rows=2) + reeds(p, 1300, 16, 27, "#04080c", (120, 260))
    for k, (cx, cy, rx) in enumerate(((300, 1500, 330), (760, 1600, 360), (520, 1750, 440))):
        s += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{int(rx * .16)}" fill="#0c1c20"/><ellipse cx="{cx}" cy="{cy - 6}" rx="{rx * .9:.0f}" ry="{int(rx * .12)}" fill="#1c3a3a" opacity=".6"/>'
    s += scrim(p, 780, 1120, .35) + burbujas(p, 14, 160, 920, 1480, 1780, 5, "bb", "#bfe8d0") + nube_p(p, 540, 1440, 11, 3, "#8fe8a8", "np", 40, 96, 240)
    s += llama_chica(300, 1500, .5, f"{p}-lf0", "#7ab8ff") + llama_chica(780, 1600, .6, f"{p}-lf1", "#7ab8ff")
    html = f'<div id="{p}-t"><span>GASES DEL</span><span class="b">PANTANO</span></div>'; css = TITLE_CSS(f"#{p}-t", 292, 132, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#8fe8a8; }}'
    js = CAM(p, 1.0, 1.1, 0, -10, 0, 10) + LLJS(p, d) + FT(f".{p}-bb", {"y": 0, "opacity": 0}, {"y": -150, "opacity": .85, "duration": 1.4, "stagger": .18, "repeat": int(d / 1.6), "ease": "sine.out", "immediateRender": False}, 0)
    js += FT(f".{p}-np", {"y": 0, "opacity": .0}, {"y": -120, "opacity": .55, "duration": 1.5, "stagger": .2, "repeat": int(d / 1.5), "ease": "sine.out", "immediateRender": False}, 0) + FLK(f".{p}-lf0", d, .5, 1.0, .12, 2) + FLK(f".{p}-lf1", d, .5, 1.0, .12, 4) + TIN(f"#{p}-t", T(p, 8, 3, -.2), d - .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · los campesinos, de Aguirre
def s28():
    p = "s28"; d = DUR[p]
    s = BG_LLANO(p, 28, 1240, None, stars_n=130) + rancho(p, 200, 1256, .55, True, seed=3) + scrim(p, 780, 1120, .3)
    s += LUZ_SUELO(p, 560, 1290, 200, 28, "#9fd0ff", .3, "fz") + MV(f"{p}f", fuego_fatuo(f"{p}f", p, 0, 0, 1.0, helm=True, glow_r=250))
    for k, (x, y, sc, f) in enumerate(((250, 1730, 1.6, "man"), (540, 1750, 1.7, "woman"), (840, 1730, 1.6, "man"))):
        i = f"{p}c{k}"; s += MV(i, (PAISANO if f == "man" else PAISANA)(i, p, 0, 0, 1.0, face="back", state="calm", tint="night"))
    nh, nc, nj = NOMBRE(p, "¿O AGUIRRE?", 292, 136, "#ff8a6a", T(p, 8, 7, -.1), d - .45)
    js = CAM(p, 1.0, 1.12, 0, -10, 0, 10) + LLJS(p, d) + MOVE(f"{p}f", 560, 575, 0, d, 1180, 1160, .6, .8, "none") + FFJS(f"{p}f", d, .7, 3) + FLK(f".{p}-fz", d, .6, 1.0, .14, 3)
    js += FT(f"#{p}f-helm", {"opacity": 0}, {"opacity": 1, "duration": .8, "ease": "power1.in", "immediateRender": False}, T(p, 8, 9, -.1)) + nj
    for k, (x, y, sc, f) in enumerate(((250, 1730, 1.6, "man"), (540, 1750, 1.7, "woman"), (840, 1730, 1.6, "man"))):
        js += PLACE(f"{p}c{k}", x, y, sc) + PBREATH(f"{p}c{k}", d, 3, 1.2 + k * .1)
    return wrap(p, s, js, nh, nc)
