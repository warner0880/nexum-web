# =========================================================== ESCENAS 24–33 · a quién busca (ambición, hambre), la paliza, la muerte, castigo o guardián, el hacha sigue sonando
# ---------------------------------------------------------------- 24 · busca a quien entra al monte
def s24():
    p = "s24"; d = DUR[p]
    s = BG_MONTE(p, 24, "monte", 1300, None, 1.1, 40) + glowc(p, 300, 1130, 260, "#ff6a14", .18, 5, "gl") + ojos_brasa(p, 300, 1130, 1.0, gap=34, cls="eb", k=7, op=.9)
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", axe=180, tint="night"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + MONTEJS(p, d) + MOVE(f"{p}h", 800, 640, 0, d, 1800, 1790, .95, .9) + LEGS(f"{p}h", d, .62, 18, 0, bob=5) + FLK(f".{p}-eb", d, .6, 1.0, .12, 3) + FLK(f".{p}-gl", d, .6, 1.0, .15, 5)
    js += FT(f".{p}-ebw", {"opacity": 0}, {"opacity": 1, "duration": .5, "ease": "power1.in", "immediateRender": False}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · por ambición (troncos y monedas)
def s25():
    p = "s25"; d = DUR[p]
    s = BG_MONTE(p, 25, "monte", 1300, (850, 700, 80), 1.0, 60) + scrim(p, 780, 1120, .3)
    s += pila_troncos(770, 1790, .85, n=(4, 3, 2)) + bolsa_monedas(930, 1790, 1.1) + sparkle(p, 900, 1650, 1.4, "spk") + sparkle(p, 960, 1700, 1.0, "spk2")
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="front", state="laugh", axe=180, tint="night"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + MONTEJS(p, d) + PLACE(f"{p}h", 340, 1790, 1.3) + PBREATH(f"{p}h", d, 6, .45) + TALK(f"{p}h", d, 0, .25) + PULSE(f".{p}-spk", d, .3, .5) + PULSE(f".{p}-spk2", d, .3, .7)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 26 · no por hambre (leña y un fogón)
def s26():
    p = "s26"; d = DUR[p]
    s = BG_MONTE(p, 26, "monte", 1300, (850, 700, 80), 1.0, 60) + scrim(p, 780, 1120, .3)
    s += fogata(f"{p}f", p, 780, 1800, 1.0, True, 300)
    s += "".join(f'<path d="M{150 + k * 14} {1790 - k * 2} L{300 + k * 10} {1810 + k * 3}" stroke="#4a2e1c" stroke-width="{9 - k}" stroke-linecap="round"/>' for k in range(4))
    s += MV(f"{p}h", PAISANO(f"{p}h", p, 0, 0, 1.0, face="front", state="sad", tint="night", flip=-1))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + MONTEJS(p, d) + PLACE(f"{p}h", 450, 1790, 1.3) + PBREATH(f"{p}h", d, 3, 1.5) + FLAMES(f"{p}f", d, .2) + FGLOW(p, d) + BLINK(f"{p}h", [.8, 1.8])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 27 · y a ese lo alcanza: el espectro se acerca
def s27():
    p = "s27"; d = DUR[p]
    s = BG_MONTE(p, 27, "monte", 1300, None, 1.1, 40) + glowc(p, 540, 760, 420, "#ff6a14", .16, 5, "gl")
    s += MV(f"{p}e", espectro(f"{p}e", p, 0, 0, 1.0, eyes=True, axe=180)) + pila_troncos(260, 1820, .7, n=(3, 2))
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", axe=None, tint="night"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + MONTEJS(p, d) + MOVE(f"{p}e", 540, 540, 0, d, 1490, 1560, .95, 1.3, "power1.in") + MOVE(f"{p}h", 600, 600, 0, d, 1830, 1830, 1.15, 1.15) + FLK(f".{p}e-eb", d, .6, 1.0, .12, 9) + FLK(f".{p}-gl", d, .5, 1.0, .12, 2)
    js += FT(f"#{p}h-body", {"x": -2}, {"x": 2, "duration": .06, "yoyo": True, "repeat": int(d / .06), "ease": "none"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 28 · con una paliza…
def s28():
    p = "s28"; d = DUR[p]
    s = BG_MONTE(p, 28, "monte", 1300, None, 1.1, 40)
    s += MV(f"{p}e", espectro(f"{p}e", p, 0, 0, 1.0, eyes=True, axe=180))
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="front", state="scared", axe=None, tint="night"))
    rf, rj = RED_FLASH(p, .62, .6, .5)
    s += ESTRELLA(p, 540, 1560, 1.3, cls="imp") + rf
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 10) + MONTEJS(p, d) + PLACE(f"{p}e", 540, 1500, 1.15) + PLACE(f"{p}h", 540, 1850, 1.15) + ESHACHAZOS(f"{p}e", [-.1], up=-150, dn=40) + rj + IMPACTO(p, .62, svg_origin="540 1560", sc=1.4) + SHAKE(p, .62, 16, 8, .05)
    js += FT(f"#{p}h-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 150, "duration": .3, "ease": "power2.out", "immediateRender": False}, .1) + FT(f"#{p}h-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .3, "ease": "power2.out", "immediateRender": False}, .1)
    js += FT(f"#{p}h-body", {"x": -3}, {"x": 3, "duration": .05, "yoyo": True, "repeat": int(d / .05), "ease": "none"}, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 29 · o con la muerte (el sombrero y la cruz)
def s29():
    p = "s29"; d = DUR[p]
    s = BG_MONTE(p, 29, "monte", 1300, (850, 680, 84), 1.0, 70, edge=False) + glowc(p, 540, 1650, 420, "#cfe0ff", .08, 3, "gl")
    s += tumba_cruz(700, 1690, 1.7) + sombrero_paja(430, 1740, 1.5, -8) + VAHO(p, 540, 1760, 4, 6, "#cfe0ff", .15, "vh", (80, 130))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 40) + MONTEJS(p, d) + VAHOJS(p, d, 160, "vh", 2.6) + PULSE(f".{p}-gl", d, .5, 1.4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 30 · unos dicen que es un castigo (el rayo)
def s30():
    p = "s30"; d = DUR[p]
    s = BG_MONTE(p, 30, "monte", 1300, None, .9, 30, edge=False)
    s += tronco(540, 760, 1500, 220, "#0d1a2a", "#6a96c8", 30, False) + '<path d="M440 770 L500 700 L540 760 L590 690 L640 770Z" fill="#0d1a2a"/>'
    rs, rj = RAYOS(p, [(T(p, 9, 3, -.15), 430, -40, 540, 730, 4), (T(p, 9, 3, .35), 640, -40, 560, 730, 7)], "#d4e8ff", .45)
    html, css = TITLE2(p, "¿CASTIGO", "O GUARDIÁN?", 292, 112, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + MONTEJS(p, d) + rj + SHAKE(p, T(p, 9, 3, -.15), 10, 6, .05) + TIN(f"#{p}-t", T(p, 9, 0, -.05), d - .5)
    return wrap(p, s + rs, js, html, css)

# ---------------------------------------------------------------- 31 · el guardián del monte
def s31():
    p = "s31"; d = DUR[p]
    s = BG_MONTE(p, 31, "monte", 1300, (230, 700, 84), 1.0, 90) + glowc(p, 700, 900, 460, "#5fd0b0", .14, 6, "gl") + fireflies(p, 14, 31, 1180, 1760)
    s += MV(f"{p}d", venado(f"{p}d", p, 0, 0, 1.0, 1, "night")) + MV(f"{p}e", espectro(f"{p}e", p, 0, 0, 1.0, eyes=True, axe=180))
    js = CAM(p, 1.0, 1.1, 0, -10, 0, 20) + MONTEJS(p, d) + FIRE(p, 14, d, 50) + PLACE(f"{p}d", 270, 1640, 1.15) + PLACE(f"{p}e", 700, 1500, .95) + FLK(f".{p}e-eb", d, .7, 1.0, .15, 3) + PULSE(f".{p}-gl", d, .6, 1.6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 32 · todos coinciden
def s32():
    p = "s32"; d = DUR[p]
    s = BG_LLANO(p, 32, 1240, (860, 700, 84)) + COPAS_L(-40, 1120, 1244, col="#04080f", seed=9, h=24)
    s += MV(f"{p}a", HAC(f"{p}a", p, 0, 0, 1.0, face="back", state="calm", axe=180, tint="night")) + MV(f"{p}b", PAISANO(f"{p}b", p, 0, 0, 1.0, face="back", state="calm", tint="night"))
    s += MV(f"{p}c", PAISANA(f"{p}c", p, 0, 0, 1.0, face="back", state="calm", tint="night")) + MV(f"{p}d", VIEJOS(f"{p}d", p, 0, 0, 1.0, face="back", who="abuelo", tint="night"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + PLACE(f"{p}a", 230, 1790, 1.15) + PLACE(f"{p}b", 450, 1800, 1.2) + PLACE(f"{p}c", 650, 1790, 1.15) + PLACE(f"{p}d", 860, 1800, 1.2)
    for k, c in enumerate("abcd"): js += FT(f"#{p}{c}-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": (-9 if k % 2 else 9), "duration": .5, "ease": "sine.inOut", "immediateRender": False}, .2 + k * .18) + PBREATH(f"{p}{c}", d, 2, 1.4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 33 · el hacha sigue sonando
def s33():
    p = "s33"; d = DUR[p]
    s = BG_MONTE(p, 33, "monte", 1300, (200, 700, 80), 1.0, 70) + tocon(p, 540, 1620, 1.3, True)
    s += f'<g id="{p}-ax">' + hacha(540, 1120, 1.3, 180) + '</g>' + astillas(p, 540, 1380, 10, 6, cls="ast", spread=150)
    s += ojos_brasa(p, 880, 1090, .8, gap=34, cls="eb", k=7, op=.85) + ESTRELLA(p, 540, 1380, 1.0, cls="imp")
    ws, wj = WAVES(p, 540, 1380, .25, 5, 1, "wv", "#dfe9ff", 6, .5, 2.2, 8, .6, 70, 50); ws2, wj2 = WAVES(p, 540, 1380, .25, 5, -1, "wv2", "#dfe9ff", 6, .5, 2.2, 8, .6, 70, 50)
    th, tc, tj = TOC(p, f"{p}-toc", "¡TOC!", 540, 760, .3, size=150, out=d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + MONTEJS(p, d) + wj + wj2 + tj + IMPACTO(p, .3, svg_origin="540 1380") + CHIPS(p, .3) + SHAKE(p, .3, 10, 6, .05) + FLK(f".{p}-eb", d, .6, 1.0, .12, 7)
    js += FT(f".{p}-ebw", {"opacity": 0}, {"opacity": 1, "duration": .6, "ease": "power1.in", "immediateRender": False}, 1.2) + FT(f"#{p}-ax", {"rotation": 0, "svgOrigin": "540 1120"}, {"rotation": 2.5, "duration": .12, "yoyo": True, "repeat": 3, "ease": "sine.inOut", "immediateRender": False}, .35)
    return wrap(p, s + ws + ws2, js, th, tc)
