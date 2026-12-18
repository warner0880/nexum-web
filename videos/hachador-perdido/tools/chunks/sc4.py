# =========================================================== ESCENAS 34–48 · la minihistoria del joven de Cojedes (luz ámbar), el amanecer con el ataúd, el cierre
def GASH(p, x, y, s=1.0, cls="wd"):
    """herida del hachazo en un tronco: corte en V de madera clara con interior oscuro y un hilo de savia (solo se anima la opacidad)"""
    return (f'<g class="{p}-{cls}" transform="translate({x},{y}) scale({s})"><path d="M-130 -40 L130 -34 L4 84Z" fill="#e0b880"/><path d="M-100 -30 L102 -26 L2 58Z" fill="#1a0a06"/>'
            f'<path d="M2 84 Q-3 140 4 220" stroke="#7a1a14" stroke-width="9" stroke-linecap="round" fill="none"/></g>')

# ---------------------------------------------------------------- 34 · tarjeta MINIHISTORIA (ámbar)
def s34():
    p = "s34"; d = DUR[p]
    s = BG_MONTE(p, 34, "amber", 1300, None, 1.0, 0) + glowc(p, 540, 1300, 560, "#ffb347", .3, 1, "gl")
    s += BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + MONTEJS(p, d) + FLK(f".{p}-gl", d, .6, 1.0, .14, 29)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · un joven de un hato de Cojedes
def s35():
    p = "s35"; d = DUR[p]
    s = BG_AMB(p, 35, (860, 520, 80)) + rancho(p, 200, 1262, .7, True, seed=6) + glowc(p, 200, 1200, 260, "#ffcf7a", .3, 2, "gl")
    s += MV(f"{p}h", JOVEN(f"{p}h", p, 0, 0, 1.0, face="front", state="calm", tint="amber", axe=180))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + FIRE(p, 10, d, 50) + FLK(f".{p}-gl", d, .6, 1.0, .14, 5)
    js += MOVE(f"{p}h", 640, 560, 0, d, 1560, 1790, .9, 1.25, "none") + LEGS(f"{p}h", d, .55, 16, 0, bob=6) + BLINK(f"{p}h", [.7, 1.6])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · salió un Viernes Santo a cortar unos palos (de espaldas hacia el monte)
def s36():
    p = "s36"; d = DUR[p]
    s = BG_MONTE(p, 36, "amber", 1300, None, 1.0, 0, sun_xy=(240, 800, 84)) + glowc(p, 240, 800, 380, "#ffb347", .22, 1, "gl")
    s += MV(f"{p}h", JOVEN(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", tint="amber", axe=180))
    html, css, jn = NOMBRE(p, "VIERNES SANTO", 292, 112, "#ffcf6e", T(p, 10, 11, -.1), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + MONTEJS(p, d) + FLK(f".{p}-gl", d, .6, 1.0, .15, 6) + jn
    js += MOVE(f"{p}h", 400, 700, 0, d, 1800, 1780, 1.3, 1.05, "none") + LEGS(f"{p}h", d, .6, 18, 0, bob=6) + FT(f"#{p}h-ax", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": .3, "yoyo": True, "repeat": int(d / .3), "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 37 · «Solo un rato», se dijo (busto del joven, rostro bajo los subtítulos)
def s37():
    p = "s37"; d = DUR[p]
    s = BG_MONTE(p, 37, "amber", 1300, None, 1.0, 0, edge=False) + glowc(p, 540, 1480, 460, "#ffb347", .26, 1, "gl")
    s += MV(f"{p}h", JOVEN(f"{p}h", p, 0, 0, 1.0, face="front", state="calm", tint="amber", axe=None))
    html, css, jn = NOMBRE(p, "«SOLO UN RATO»", 292, 104, "#ffcf6e", T(p, 10, 17, -.1), d - .5)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + MONTEJS(p, d) + FLK(f".{p}-gl", d, .6, 1.0, .15, 7) + jn + PLACE(f"{p}h", 540, 2230, 2.5) + BLINK(f"{p}h", [.6, 1.7]) + TALK(f"{p}h", d, T(p, 10, 20, -.1), .28) + PBREATH(f"{p}h", d, 4, 1.1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · dio el primer hachazo
def s38():
    p = "s38"; d = DUR[p]; ti = round(T(p, 11, 3, -.12), 3)
    s = BG_MONTE(p, 38, "amber", 1300, None, 1.0, 0, edge=False)
    s += tronco(780, -80, 1700, 420, "#3a2418", "#e0a860", 38, False) + glowc(p, 760, 1150, 420, "#ffb347", .22, 1, "gl")
    s += GASH(p, 665, 1495, .7, "wd") + astillas(p, 640, 1500, 10, 5, cls="ast", spread=120) + ESTRELLA(p, 625, 1500, 1.0, cls="imp")
    s += MV(f"{p}h", JOVEN(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", tint="amber", axe=180))
    th, tc, tj = TOC(p, f"{p}-toc", "¡TOC!", 700, 660, ti, size=130, out=d - .15)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + MONTEJS(p, d) + PLACE(f"{p}h", 240, 1800, 1.4) + HACHAZOS(f"{p}h", [round(ti - .70, 3)], up=-150, dn=-100) + FLK(f".{p}-gl", d, .6, 1.0, .14, 4) + tj
    js += FT(f".{p}-wd", {"opacity": 0}, {"opacity": 1, "duration": .1, "ease": "none", "immediateRender": False}, ti) + IMPACTO(p, ti, svg_origin="625 1500") + CHIPS(p, ti) + SHAKE(p, ti, 10, 6, .05)
    return wrap(p, s, js, th, tc)

# ---------------------------------------------------------------- 39 · y desde el monte, llegó otro (el eco que no es eco)
def s39():
    p = "s39"; d = DUR[p]; te = T(p, 11, 8, -.35)
    s = BG_MONTE(p, 39, "amber", 1300, None, 1.0, 0) + glowc(p, 800, 700, 260, "#ff6a14", .18, 5, "gl")
    s += ojos_brasa(p, 800, 700, .8, gap=34, cls="eb", k=7, op=.9)
    ws, wj = WAVES(p, 800, 700, te, 5, -1, "wv", "#ffd9a0", 6, .5, 2.2, 8, .6, 70, 50)
    s += ws + MV(f"{p}h", JOVEN(f"{p}h", p, 0, 0, 1.0, face="front", state="scared", tint="amber", axe=180))
    th, tc, tj = TOC(p, f"{p}-toc", "¡TOC!", 640, 470, te, size=120, col="#ffb070", rot=7, out=d - .25)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + MONTEJS(p, d) + wj + tj + PLACE(f"{p}h", 330, 1790, 1.25) + PBREATH(f"{p}h", d, 3, .9) + FLK(f".{p}-eb", d, .6, 1.0, .12, 3) + FLK(f".{p}-gl", d, .6, 1.0, .15, 5)
    js += FT(f"#{p}h-body", {"x": -2}, {"x": 2, "duration": .06, "yoyo": True, "repeat": int(d / .06), "ease": "none"}, te)
    js += FT(f".{p}-ebw", {"opacity": 0, "scale": .5, "svgOrigin": "800 700"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "power2.out", "immediateRender": False}, round(te + .2, 3))
    js += SHAKE(p, te + .1, 8, 6, .05)
    return wrap(p, s, js, th, tc)

# ---------------------------------------------------------------- 40 · dio el segundo… y otro respondió, más cerca
def s40():
    p = "s40"; d = DUR[p]; ti = round(T(p, 12, 2, .3), 3); te = T(p, 12, 5, -.3); tm = T(p, 12, 6, -.4)
    s = BG_MONTE(p, 40, "amber", 1300, None, 1.0, 0, edge=False)
    s += tronco(780, -80, 1700, 420, "#3a2418", "#e0a860", 38, False) + glowc(p, 760, 1150, 420, "#ffb347", .2, 1, "gl")
    s += GASH(p, 665, 1495, .7, "wd0") + GASH(p, 660, 1600, .6, "wd") + astillas(p, 640, 1595, 10, 6, cls="ast", spread=120) + ESTRELLA(p, 612, 1590, 1.0, cls="imp")
    s += glowc(p, 210, 700, 300, "#ff6a14", .2, 5, "gl2") + ojos_brasa(p, 210, 700, .7, gap=34, cls="eb", k=7, op=.95)
    ws, wj = WAVES(p, 210, 700, te, 6, 1, "wv", "#ffd9a0", 7, .45, 2.2, 9, .7, 70, 50)
    s += ws + MV(f"{p}h", JOVEN(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", tint="amber", axe=180))
    th, tc, tj = TOC(p, f"{p}-toc", "¡TOC!", 740, 700, ti, size=130, out=ti + .7)
    h2, c2, j2 = TOC(p, f"{p}-toc2", "¡TOC!", 430, 440, te, size=160, col="#ffb070", rot=-7, out=d - .4)
    js = CAM(p, 1.0, 1.14, 0, -30, 0, -20) + MONTEJS(p, d) + PLACE(f"{p}h", 240, 1780, 1.4) + HACHAZOS(f"{p}h", [round(ti - .70, 3)], up=-150, dn=-85) + FLK(f".{p}-eb", d, .6, 1.0, .12, 3) + FLK(f".{p}-gl2", d, .6, 1.0, .14, 5) + tj + j2 + wj
    js += FT(f".{p}-wd", {"opacity": 0}, {"opacity": 1, "duration": .1, "ease": "none", "immediateRender": False}, ti) + IMPACTO(p, ti, svg_origin="612 1590") + CHIPS(p, ti) + SHAKE(p, ti, 10, 6, .05)
    js += FT(f".{p}-ebw", {"opacity": 0, "scale": .45, "svgOrigin": "210 700"}, {"opacity": 1, "scale": .8, "duration": .5, "ease": "power2.out", "immediateRender": False}, round(te + .2, 3))
    js += TO(f".{p}-ebw", {"scale": 1.9, "duration": d - tm - .3, "ease": "power1.in"}, round(tm, 3)) + SHAKE(p, te + .1, 8, 6, .05)
    js += FT(f"#{p}h-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -9, "duration": .5, "ease": "sine.inOut", "immediateRender": False}, round(te, 3))
    return wrap(p, s, js, th + h2, tc + c2)

# ---------------------------------------------------------------- 41 · soltó el hacha y corrió sin mirar atrás
def s41():
    p = "s41"; d = DUR[p]
    s = BG_AMB(p, 41, (200, 640, 80)) + rancho(p, 870, 1262, .5, True, seed=7) + glowc(p, 870, 1210, 240, "#ffcf7a", .32, 2, "gl")
    s += MV(f"{p}e", espectro(f"{p}e", p, 0, 0, 1.0, eyes=True, axe=180, tint="sil", shadow=False))
    s += f'<g class="{p}-hx">' + hacha(360, 1830, 1.15, -74) + '</g>'
    s += MV(f"{p}h", JOVEN(f"{p}h", p, 0, 0, 1.0, face="back", state="scared", tint="amber", axe=None))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 10) + LLJS(p, d) + FIRE(p, 10, d, 50) + FLK(f".{p}-gl", d, .6, 1.0, .14, 5) + FLK(f".{p}e-eb", d, .6, 1.0, .12, 4)
    js += PLACE(f"{p}e", 160, 1330, .6) + FT(f"#{p}e-mv", {"opacity": 0}, {"opacity": 1, "duration": .9, "ease": "power1.in", "immediateRender": False}, round(T(p, 12, 14, -.4), 3))
    js += FT(f".{p}-hx", {"y": -260, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .3, "ease": "power2.in", "immediateRender": False}, .12)
    js += MOVE(f"{p}h", 360, 820, .3, d - .1, 1810, 1520, 1.3, .8, "power1.in", False) + LEGS(f"{p}h", d, .3, 28, .3, bob=8) + PLACE(f"{p}h", 360, 1810, 1.3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · al amanecer hallaron el hacha clavada en el tronco (los campesinos llegan)
def s42():
    p = "s42"; d = DUR[p]
    s = BG_MONTE(p, 42, "dawn", 1300, None, 1.0, 0, sun_xy=(860, 700, 96), edge=False) + scrim(p, 740, 1130, .5)
    s += tronco(520, -80, 1560, 420, "#1a2028", "#c8b498", 42, False) + '<path d="M700 930 L760 1020 L690 1100Z" fill="#10141a" opacity=".7"/>'
    s += f'<g id="{p}-ax">' + hacha(1090, 1010, 2.0, -92) + '</g>' + glowc(p, 860, 700, 360, "#ffe0aa", .3, 1, "gl")
    s += MV(f"{p}a", PAISANO(f"{p}a", p, 0, 0, 1.0, face="back", state="calm", tint="dawn")) + MV(f"{p}b", PAISANA(f"{p}b", p, 0, 0, 1.0, face="back", state="calm", tint="dawn")) + MV(f"{p}c", VIEJOS(f"{p}c", p, 0, 0, 1.0, face="back", who="abuelo", tint="dawn"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + MONTEJS(p, d) + FLK(f".{p}-gl", d, .6, 1.0, .16, 4)
    js += MOVE(f"{p}a", -120, 190, 0, d - .2, 1800, 1800, 1.15, 1.15, "power1.out") + MOVE(f"{p}b", -330, 60, .3, d - .2, 1800, 1800, 1.1, 1.1, "power1.out") + MOVE(f"{p}c", -540, -60, .6, d - .2, 1800, 1800, 1.12, 1.12, "power1.out")
    js += LEGS(f"{p}a", d, .6, 16, 0, bob=5) + LEGS(f"{p}b", d, .6, 16, .3, bob=5) + LEGS(f"{p}c", d, .6, 14, .6, bob=4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · y a su lado, un ataúd recién cortado
def s43():
    p = "s43"; d = DUR[p]
    s = BG_MONTE(p, 43, "dawn", 1300, None, 1.0, 0, sun_xy=(250, 700, 96), edge=False) + scrim(p, 740, 1130, .5)
    s += tronco(520, -80, 1560, 420, "#1a2028", "#c8b498", 42, False) + '<path d="M700 930 L760 1020 L690 1100Z" fill="#10141a" opacity=".7"/>'
    s += f'<g id="{p}-ax">' + hacha(1090, 1010, 2.0, -92) + '</g>'
    s += f'<g class="{p}-ca">' + ataud(f"{p}k", 800, 1470, 1.3, -4) + '</g>' + astillas(p, 800, 1500, 12, 7, cls="ast", spread=200)
    js = CAM(p, 1.0, 1.1, 0, -30, 0, 10) + MONTEJS(p, d) + FT(f".{p}-ca", {"opacity": 0, "scale": .85, "svgOrigin": "800 1470"}, {"opacity": 1, "scale": 1, "duration": .45, "ease": "back.out(1.4)", "immediateRender": False}, T(p, 13, 13, -.15)) + CHIPS(p, T(p, 13, 13, -.1))
    js += FT(f"#{p}-ax", {"rotation": 0, "svgOrigin": "1090 1010"}, {"rotation": 2.2, "duration": .12, "yoyo": True, "repeat": 3, "ease": "sine.inOut", "immediateRender": False}, .15)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 44 · de su medida (la silueta cabe en el ataúd)
def s44():
    p = "s44"; d = DUR[p]
    s = BG_MONTE(p, 44, "dawn", 1300, None, 1.0, 0, sun_xy=(860, 720, 96), edge=False) + scrim(p, 740, 1130, .55)
    s += tronco(540, -80, 1600, 520, "#1a2028", "#c8b498", 8, False) + glowc(p, 540, 1130, 420, "#ffe9b0", .24, 4, "gl")
    s += f'<g class="{p}-ca">' + ataud(f"{p}k", 540, 1330, 1.9) + silueta_hombre(540, 1352, 1.54, cls=f"{p}-sh") + '</g>'
    html, css, jn = NOMBRE(p, "DE SU MEDIDA", 292, 120, "#ffcf6e", T(p, 13, 17, -.1), d - .2)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + MONTEJS(p, d) + jn + FT(f".{p}-ca", {"opacity": 0, "scale": .9, "svgOrigin": "540 1330"}, {"opacity": 1, "scale": 1, "duration": .3, "ease": "power2.out", "immediateRender": False}, 0)
    js += FT(f".{p}-sh", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power1.out", "immediateRender": False}, round(T(p, 13, 17, -.05), 3)) + PULSE(f".{p}-sh", d, .6, .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 45 · desde entonces, en esa finca…
def s45():
    p = "s45"; d = DUR[p]
    s = BG_LLANO(p, 45, 1240, None, "alba", palms=((100, .9), (990, 1.0), (340, .5)), stars_n=0, gnd=("#7a8a52", "#2e3a22"), col="#4a5a68", rim="#c8b898", wisp="#ffe9c8", fogy=(1200, 1330), fogc="#f0dcc0")
    s += sun(p, 760, 760, 96) + glowc(p, 760, 760, 420, "#ffe0aa", .3, 1, "gl") + rancho(p, 540, 1264, 1.0, False, seed=8) + scrim(p, 740, 1130, .55)
    s += MV(f"{p}a", VIEJOS(f"{p}a", p, 0, 0, 1.0, face="front", state="calm", tint="dawn", who="abuela")) + MV(f"{p}b", VIEJOS(f"{p}b", p, 0, 0, 1.0, face="front", state="calm", tint="dawn", who="abuelo", flip=-1))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + FLK(f".{p}-gl", d, .7, 1.0, .18, 3) + PLACE(f"{p}a", 360, 1800, 1.3) + PLACE(f"{p}b", 720, 1800, 1.35) + BLINK(f"{p}a", [.8, 2.0]) + BLINK(f"{p}b", [1.2, 2.4]) + PBREATH(f"{p}a", d, 3, 1.3) + PBREATH(f"{p}b", d, 3, 1.5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 46 · nadie corta nada en Semana Santa (el hacha colgada y la cruz de palma)
def s46():
    p = "s46"; d = DUR[p]
    s = defs(p, "interior") + '<rect width="1920" height="1920" x="-420" fill="#1c110b"/>' + glowc(p, 540, 950, 600, "#ffb347", .3, 1, "gl")
    s += f'<g class="{p}-wl">' + herramientas_pared(540, 950, 1.3) + '</g>'
    html, css, jn = NOMBRE(p, "NADIE CORTA NADA", 292, 100, "#ffcf6e", .2, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 3) + jn + FT(f".{p}-wl", {"y": 0}, {"y": -8, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 47 · ¿si el monte te contestara? (ojos de brasa que se acercan)
def s47():
    p = "s47"; d = DUR[p]
    s = BG_MONTE(p, 47, "monte", 1300, None, 1.0, 50) + glowc(p, 540, 760, 360, "#ff6a14", .2, 5, "gl") + ojos_brasa(p, 540, 760, 1.0, gap=40, cls="eb", k=7, op=.95)
    ws, wj = WAVES(p, 540, 760, .6, 5, 1, "wv", "#dfe9ff", 6, .5, 2.2, 8, .5, 360, 60); ws2, wj2 = WAVES(p, 540, 760, .6, 5, -1, "wv2", "#dfe9ff", 6, .5, 2.2, 8, .5, 360, 60)
    html, css = TITLE2(p, "¿SI EL MONTE", "TE CONTESTA?", 292, 104, "#f6f1de", "#ff9a3a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + MONTEJS(p, d) + wj + wj2 + FLK(f".{p}-eb", d, .6, 1.0, .12, 3) + FLK(f".{p}-gl", d, .6, 1.0, .15, 5) + TIN(f"#{p}-t", .2, d - .5)
    js += FT(f".{p}-ebw", {"opacity": 0, "scale": .35, "svgOrigin": "540 760"}, {"opacity": 1, "scale": 1.0, "duration": d - .3, "ease": "power1.in", "immediateRender": False}, .1)
    return wrap(p, s + ws + ws2, js, html, css)

# ---------------------------------------------------------------- 48 · tarjeta final (insignia, el tronco con el hacha clavada, ojos de brasa; la pantalla se funde a negro)
def s48():
    p = "s48"; d = DUR[p]
    s = BG_MONTE(p, 48, "monte", 1300, None, 1.0, 40, edge=False) + glowc(p, 540, 1560, 520, "#9fb4d8", .16, 3, "gl")
    s += tronco(540, 1330, 1930, 340, "#0d1a2a", "#6a96c8", 48, False) + f'<g id="{p}-ax">' + hacha(1000, 1580, 1.5, -92) + '</g>'
    s += ojos_brasa(p, 190, 1500, .6, gap=34, cls="eb", k=7, op=.85)
    s += BADGE(p, 540, 654, .36)
    html = (f'<div id="{p}-top"><span>¿SI EL MONTE TE CONTESTARA?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 52, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + MONTEJS(p, d) + FLK(f".{p}-eb", d, .6, 1.0, .12, 3) + FLK(f".{p}-gl", d, .6, 1.0, .15, 5)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += FT(f".{p}-ebw", {"opacity": 0}, {"opacity": 1, "duration": 1.2, "ease": "power1.in", "immediateRender": False}, 2.6)
    js += FT(f"#{p}-ax", {"rotation": 0, "svgOrigin": "1000 1580"}, {"rotation": 1.6, "duration": .14, "yoyo": True, "repeat": 3, "ease": "sine.inOut", "immediateRender": False}, .12)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)
