# =========================================================== ESCENAS 1–12 · el gancho, los llanos, el hachador que no creía en nada, los abuelos, Viernes Santo, el ataúd propio
# ---------------------------------------------------------------- 1 · el monte en la niebla: un golpe de hacha llega de lejos (gancho)
def s01():
    p = "s01"; d = DUR[p]
    s = BG_MONTE(p, 1, "monte", 1300, (830, 660, 90), 1.0, 70)
    ws, wj = WAVES(p, 1130, 1120, .3, 4, -1, "wv", "#dfe9ff", 5, .5, 2.2, 8, .6, 62, 40)
    s += ws
    js = CAM(p, 1.0, 1.1, 0, -20, 0, 20) + MONTEJS(p, d) + wj
    return wrap(p, s, js)

# ---------------------------------------------------------------- 2 · un hacha clavada en el tronco, suena
def s02():
    p = "s02"; d = DUR[p]
    s = BG_MONTE(p, 2, "monte", 1300, (200, 700, 80), 1.0, 70, edge=False)
    s += tronco(520, -80, 1560, 420, "#0d1a2a", "#6a96c8", 5, False) + '<path d="M700 930 L760 1020 L690 1100Z" fill="#02060c" opacity=".8"/>'
    s += f'<g id="{p}-ax">' + hacha(1090, 1010, 2.0, -92) + '</g>' + astillas(p, 700, 1100, 12, 4, cls="ast", spread=120)
    s += ESTRELLA(p, 715, 1080, 1.0, cls="imp")
    ws, wj = WAVES(p, 1000, 1000, .5, 4, 1, "wv", "#dfe9ff", 6, .45, 2.0, 7, .6, 60, 60)
    s += ws
    th, tc, tj = TOC(p, f"{p}-toc", "¡TOC!", 700, 700, T(p, 0, 6, -.05), size=150, out=d - .4)
    js = CAM(p, 1.0, 1.1, 0, -20, 0, -10) + MONTEJS(p, d) + wj + tj + IMPACTO(p, T(p, 0, 6, -.05), svg_origin="715 1080") + CHIPS(p, T(p, 0, 6, -.05)) + SHAKE(p, T(p, 0, 6, -.05), 10, 6, .05)
    js += FT(f"#{p}-ax", {"rotation": 0, "svgOrigin": "1090 1010"}, {"rotation": 2.2, "duration": .12, "yoyo": True, "repeat": 3, "ease": "sine.inOut", "immediateRender": False}, T(p, 0, 6, -.05) + .05)
    return wrap(p, s, js, th, tc)

# ---------------------------------------------------------------- 3 · ojos de brasa entre los troncos: NO VAYAS A VER
def s03():
    p = "s03"; d = DUR[p]
    s = BG_MONTE(p, 3, "monte", 1300, None, 1.1, 40)
    s += glowc(p, 540, 1130, 380, "#ff6a14", .26, 5, "gl") + ojos_brasa(p, 540, 1130, 1.7, gap=40, cls="eb", k=7, op=.95)
    html, css = TITLE2(p, "NO VAYAS", "A VER", 292, 150, "#f6f1de", "#ff9a3a")
    js = CAM(p, 1.0, 1.16, 0, 0, 0, 40) + MONTEJS(p, d) + FLK(f".{p}-eb", d, .6, 1.0, .12, 3) + FLK(f".{p}-gl", d, .6, 1.0, .15, 5)
    js += FT(f".{p}-ebw", {"opacity": 0, "scale": .6, "svgOrigin": "540 1130"}, {"opacity": 1, "scale": 1, "duration": .35, "ease": "power2.out", "immediateRender": False}, .15) + TIN(f"#{p}-t", T(p, 0, 10, -.05), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · los llanos de Venezuela
def s04():
    p = "s04"; d = DUR[p]
    s = BG_LLANO(p, 4, 1240, (860, 720, 92)) + rancho(p, 210, 1250, .55, True)
    html, css = TITLE2(p, "LOS LLANOS", "DE VENEZUELA", 292, 112, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.1, 0, -20, 0, 10) + LLJS(p, d) + TIN(f"#{p}-t", T(p, 1, 0, -.05), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · vivía un hachador que no creía en nada
def s05():
    p = "s05"; d = DUR[p]
    s = BG_LLANO(p, 5, 1240, (180, 720, 80)) + rancho(p, 800, 1256, .7, True) + scrim(p, 780, 1120, .35)
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="front", state="calm", axe=180, tint="night"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + PLACE(f"{p}h", 540, 1690, 1.78) + PBREATH(f"{p}h", d, 4, 1.4) + BLINK(f"{p}h", [1.0, 2.4]) + IDLE(f"{p}h", d, 1.4, 3.0)
    js += ARMAX(f"{p}h", T(p, 1, 12, -.1), 0, 26, .35, "power2.out") + FT(f"#{p}h-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -26, "duration": .35, "ease": "power2.out", "immediateRender": False}, T(p, 1, 12, -.1))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 6 · los abuelos dicen…
def s06():
    p = "s06"; d = DUR[p]
    s = BG_LLANO(p, 6, 1240, (880, 700, 84)) + rancho(p, 300, 1258, .95, True, seed=4) + scrim(p, 780, 1120, .35)
    s += MV(f"{p}a", VIEJOS(f"{p}a", p, 0, 0, 1.0, who="abuela", tint="night")) + MV(f"{p}b", VIEJOS(f"{p}b", p, 0, 0, 1.0, who="abuelo", tint="night", flip=-1))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + PLACE(f"{p}a", 400, 1640, 1.5) + PLACE(f"{p}b", 700, 1650, 1.55) + TALK(f"{p}a", d, .2, .3) + BLINK(f"{p}a", [1.2, 2.8]) + BLINK(f"{p}b", [1.6, 3.0]) + PBREATH(f"{p}b", d, 4, 1.6)
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .5, "ease": "power2.out", "immediateRender": False}, .4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · en Viernes Santo no se corta nada (la cruz)
def s07():
    p = "s07"; d = DUR[p]
    s = BG_LLANO(p, 7, 1240, (540, 980, 130), stars_n=150) + f'<path d="M-40 1930 L-40 1500 Q300 1380 540 1360 Q800 1380 1120 1500 L1120 1930Z" fill="#050b14"/>' + scrim(p, 780, 1120, .3)
    s += glowc(p, 540, 900, 520, "#a87ac8", .28, 3, "gl") + cruz_morada(540, 1440, 1.35, cls=f"{p}-cr")
    html, css, jn = NOMBRE(p, "VIERNES SANTO", 292, 124, "#ffcf6e", T(p, 2, 5, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + LLJS(p, d) + jn + PULSE(f".{p}-gl", d, .55, 1.4) + FT(f".{p}-cr", {"opacity": 0}, {"opacity": 1, "duration": .6, "ease": "power1.out", "immediateRender": False}, .05)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · sería herir el cuerpo de Dios
def s08():
    p = "s08"; d = DUR[p]
    s = BG_MONTE(p, 8, "monte", 1300, None, 1.0, 40, edge=False)
    # un haz de luz en forma de cruz tras el tronco
    s += f'<g class="{p}-ray"><rect x="-80" y="760" width="1240" height="110" fill="#ffe9b0" opacity=".16" filter="url(#{p}-blur)"/><rect x="480" y="120" width="120" height="1500" fill="#ffe9b0" opacity=".14" filter="url(#{p}-blur)"/></g>'
    s += glowc(p, 540, 820, 480, "#ffe9b0", .35, 4, "gl")
    s += tronco(540, -80, 1600, 430, "#070e18", "#5a82b0", 5, False)
    # la herida del hachazo: corte en V con madera clara y savia roja que gotea
    s += f'<g class="{p}-wd"><path d="M420 1040 L660 980 L690 1018 L470 1110Z" fill="#7a5530"/><path d="M440 1046 L650 992 L668 1014 L478 1090Z" fill="#e0b880"/><path d="M470 1100 L690 1020 L680 1034 L490 1116Z" fill="#2a0e08"/>'
    s += f'<path class="{p}-sap" d="M520 1100 Q516 1180 522 1270 M610 1072 Q606 1130 612 1190" stroke="#9a1c14" stroke-width="11" stroke-linecap="round" fill="none"/><circle class="{p}-sap2" cx="522" cy="1282" r="10" fill="#9a1c14"/></g>'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + MONTEJS(p, d) + PULSE(f".{p}-gl", d, .5, 1.3) + PULSE(f".{p}-ray", d, .6, 1.6)
    js += FT(f".{p}-sap", {"opacity": 0}, {"opacity": 1, "duration": .6, "ease": "power1.out", "immediateRender": False}, T(p, 2, 12, -.1)) + FT(f".{p}-sap2", {"y": -150, "opacity": 0}, {"y": 0, "opacity": 1, "duration": 1.0, "ease": "power2.in", "immediateRender": False}, T(p, 2, 12, 0))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · pero él se reía
def s09():
    p = "s09"; d = DUR[p]
    s = BG_LLANO(p, 9, 1240, (860, 700, 88)) + rancho(p, 220, 1252, .62, True, seed=3) + scrim(p, 780, 1120, .35)
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="front", state="laugh", axe=180, tint="night"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + PLACE(f"{p}h", 540, 1700, 1.9) + PBREATH(f"{p}h", d, 9, .5) + TALK(f"{p}h", d, 0, .24)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · tomó su hacha y se fue al monte
def s10():
    p = "s10"; d = DUR[p]
    s = BG_LLANO(p, 10, 1240, (830, 720, 88), palms=((90, .9), (990, 1.0))) + rancho(p, 150, 1258, .6, True, seed=5)
    s += '<g>' + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#050a12"/>' for x, y, rx, ry in ((850, 1215, 70, 46), (930, 1190, 80, 60), (1010, 1210, 90, 52), (1070, 1180, 70, 70), (780, 1232, 50, 30))) + '</g>'
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", axe=180, tint="night"))
    js = CAM(p, 1.0, 1.08, 0, -10, 0, 10) + LLJS(p, d) + MOVE(f"{p}h", 360, 800, .2, d - .1, 1640, 1560, 1.35, .95, "none") + LEGS(f"{p}h", d, .6, 20, .2, bob=6) + FT(f"#{p}h-ax", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": .3, "yoyo": True, "repeat": int(d / .3), "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 11 · a buscar tronco
def s11():
    p = "s11"; d = DUR[p]
    s = BG_MONTE(p, 11, "monte", 1300, (200, 720, 80), 1.0, 60)
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", axe=180, tint="night"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 60) + MONTEJS(p, d) + PLACE(f"{p}h", 540, 1680, 1.15) + FT(f"#{p}h-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -16, "duration": 1.0, "ease": "sine.inOut", "immediateRender": False}, .3) + PBREATH(f"{p}h", d, 3, 1.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 12 · su propio ataúd
def s12():
    p = "s12"; d = DUR[p]
    s = BG_MONTE(p, 12, "monte", 1300, None, 1.0, 40, edge=False)
    s += tronco(540, -80, 1600, 520, "#070e18", "#4a76a8", 8, False) + glowc(p, 540, 1130, 420, "#ffe9b0", .22, 4, "gl")
    s += f'<g class="{p}-ca">' + ataud(f"{p}k", 540, 1230, 1.55) + silueta_hombre(540, 1248, 1.26, cls=f"{p}-sh") + '</g>'
    html, css = TITLE2(p, "SU PROPIO", "ATAÚD", 292, 126, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + MONTEJS(p, d) + FT(f".{p}-ca", {"opacity": 0, "scale": .85, "svgOrigin": "540 1230"}, {"opacity": 1, "scale": 1, "duration": .45, "ease": "back.out(1.4)", "immediateRender": False}, .15) + TIN(f"#{p}-t", .1, d - .5)
    js += PULSE(f".{p}-sh", d, .5, .5)
    return wrap(p, s, js, html, css)
