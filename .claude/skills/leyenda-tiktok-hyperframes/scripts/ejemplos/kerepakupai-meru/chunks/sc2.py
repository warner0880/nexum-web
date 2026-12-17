# =========================================================== ESCENAS 12–22 · el viento y la neblina, varias historias, el espíritu, 1933, Jimmy Angel, el mundo
# ---------------------------------------------------------------- 12 · el viento lo…
def s12():
    p = "s12"; d = DUR[p]
    s = TEP(p, "tepui_dia", 12, TP_STD, FX_STD, sun_xy=(880, 620, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .5, "#1a2a44")
    s += viento(p, 560, 1250, 9, 6, "wn", "#ffffff", .45)
    js = CAMAT(p, 650, 860, 1.5, 1.7, 650, 1000) + TEPJS(p, d) + FT(f".{p}-wn", {"x": -200, "opacity": 0}, {"x": 900, "opacity": .8, "duration": 1.5, "ease": "sine.inOut", "stagger": .16, "repeat": max(1, int(d / 1.6)), "immediateRender": False}, 0)
    js += FT(f".{p}-swg", {"skewX": 0, "svgOrigin": f"{TP_STD[0] + FX_STD} 486"}, {"skewX": -8, "duration": d * .9, "ease": "sine.inOut", "immediateRender": False}, .2)
    js += SWAY(f".{p}-mor", 3.5, d, "0 0", 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · …lo deshace en neblina antes de tocar el suelo
def s13():
    p = "s13"; d = DUR[p]
    s = TEP(p, "tepui_dia", 13, TP_STD, FX_STD, fade=(.35, .86), fw=36, sun_xy=(880, 620, 66), churu=((230, 1670, .8, True), (880, 1640, .6, False)), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .5, "#1a2a44")
    s += smoke(p, 230, 1380, 3, "smk", "#e6e6e6", 9, .5) + MISTRISE(p, d, 5, 500, 820, 1160, 600, (120, 200), 3.0, "mr2", 4, "#ffffff", .5)
    js = CAMAT(p, 620, 1130, 1.28, 1.42, 620, 1190) + TEPJS(p, d) + FT(f".{p}-sam", {"scale": 1}, {"scale": 1.55, "duration": d, "ease": "sine.inOut", "transformOrigin": "50% 50%"}, 0)
    js += FT(f".{p}-smk", {"y": 0, "opacity": 0, "scale": .6}, {"y": -150, "opacity": .55, "scale": 1.3, "duration": 2.2, "ease": "sine.out", "stagger": .5, "repeat": 2, "immediateRender": False}, 0) + MISTRISEJS(p, d, 520, 2.6, "mr2", 1.6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 14 · varias historias (el abuelo cuenta junto al fuego)
def s14():
    p = "s14"; d = DUR[p]
    s = TEP(p, "dusk", 14, (700, 1420, 640, 880), 80, fw=24, sun_xy=(200, 920, 64), churu=((880, 1640, .85, True), (150, 1580, .6, False)), palms=((990, 1500, .8),)) + scrim(p, 740, 1130, .45, "#2a1c30")
    s += fogata(f"{p}f", p, 520, 1760, .9) + glowc(p, 520, 1640, 360, "#ffb347", .5, 1, "fg2")
    s += PA(f"{p}a", p, 290, 1790, 1.4, "side", "calm", "dusk", 1) + PN(f"{p}b", p, 770, 1830, 1.7, True, "dusk", "calm", -1, "side") + PN(f"{p}c", p, 900, 1840, 1.5, False, "dusk", "calm", -1, "side")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + TEPJS(p, d) + FLAMES(f"{p}f", d) + FLK(f".{p}-fg", d, .5, .9, .13, 3) + FLK(f".{p}-fg2", d, .4, .7, .13, 5) + PERS(f"{p}b", d, 1.4, 2.6, (1.2,)) + PERS(f"{p}c", d, 1.2, 2.8, (2.0,))
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -55, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9)), "immediateRender": False}, .3) + TALK(f"{p}a", d, .2, .26)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · …y no todas coinciden (tres burbujas de relato que se separan)
def s15():
    p = "s15"; d = DUR[p]
    s = TEP(p, "dusk", 15, TP_STD, FX_STD, fade=(.45, .95), sun_xy=(880, 980, 60), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .45, "#2a1c30")
    def bub(k, cx, cy, icon):
        return (f'<g transform="translate({cx},{cy})"><g class="{p}-bb">' + f'<circle r="118" fill="#fff" opacity=".1"/><circle r="118" fill="url(#{p}-aura)" opacity=".9"/><circle r="112" fill="none" stroke="#fff4d8" stroke-width="5" opacity=".8"/>' + icon + '</g></g>')
    ic1 = f'<g transform="scale(.5) translate(0,60)"><path d="M-40 20 C-44 -40 -20 -70 0 -70 C20 -70 44 -40 40 20 C26 10 16 30 0 14 C-16 30 -26 10 -40 20Z" fill="#cfeeff"/><circle cx="0" cy="-92" r="24" fill="#cfeeff"/></g>'
    ic2 = '<path d="M-52 0 C-52 -46 52 -46 52 0 C52 46 -28 46 -28 6 C-28 -22 22 -22 22 2" stroke="#cfeeff" stroke-width="9" fill="none" stroke-linecap="round"/>'
    ic3 = '<path d="M-60 40 L-38 -30 L-16 -30 L-6 -48 L18 -48 L30 -30 L56 -30 L66 40Z" fill="#cfeeff"/><path d="M-6 -48 L4 -20 L10 -48Z" fill="#7a4a34"/>'
    s += bub(0, 250, 600, ic1) + bub(1, 560, 470, ic2) + bub(2, 850, 640, ic3)
    js = CAMAT(p, 540, 800, 1.0, 1.1, 540, 760) + TEPJS(p, d)
    js += FT(f".{p}-bb", {"opacity": 0, "scale": .6}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "back.out(1.6)", "stagger": .18, "immediateRender": False}, .05)
    js += FT(f".{p}-bb", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.4)), "stagger": .2, "immediateRender": False}, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · un espíritu (noche azul)
def s16():
    p = "s16"; d = DUR[p]
    s = TEP(p, "tepui_noche", 16, TP_STD, FX_STD, fade=(.45, .95), palms=((60, 1580, .9), (990, 1560, 1.0))) + glowc(p, 330, 1500, 380, "#9fd8ff", .5, 1, "eg")
    s += MV(f"{p}w", espiritu(f"{p}e", p, 0, 0, 1.0, "#bfeeff", "#ffffff", "calm", .95))
    js = CAMAT(p, 400, 1250, 1.0, 1.22, 380, 1160) + TEPJS(p, d) + MOVE(f"{p}w", 330, 330, 0, .01, 1620, 1620, 1.5, 1.5) + FT(f"#{p}e", {"opacity": 0}, {"opacity": 1, "duration": .7, "ease": "sine.inOut", "immediateRender": False}, .25)
    js += FT(f"#{p}e", {"y": 0}, {"y": -18, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.3))}, 0) + PULSE(f"#{p}e-halo", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, 1.0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · que huyó de su gente
def s17():
    p = "s17"; d = DUR[p]
    s = TEP(p, "tepui_noche", 17, TP_STD, FX_STD, fade=(.45, .95), palms=((990, 1560, 1.0),), churu=((150, 1660, .7, True),)) + fogata(f"{p}f", p, 200, 1790, .7) + glowc(p, 200, 1700, 300, "#ff9a30", .4, 2, "fg2")
    for k, (x, y, sc_, fl) in enumerate(((90, 1830, 1.1, 1), (300, 1840, 1.0, -1), (390, 1850, 1.1, -1))): s += person(f"{p}g{k}", p, x, y, sc_, "man" if k != 1 else "woman", "side", "calm", hat=False, flip=fl, tint="sil")
    s += glowc(p, 700, 1500, 380, "#9fd8ff", .45, 1, "eg") + MV(f"{p}w", espiritu(f"{p}e", p, 0, 0, 1.0, "#bfeeff", "#ffffff", "calm", .95))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + TEPJS(p, d) + FLAMES(f"{p}f", d) + FLK(f".{p}-fg", d, .5, .9, .13, 3) + FLK(f".{p}-fg2", d, .4, .7, .13, 5) + PULSE(f".{p}-eg", d, .5, 1.0)
    js += MOVE(f"{p}w", 520, 960, 0, d, 1640, 1560, 1.3, 1.0, "power1.in") + FT(f"#{p}e", {"y": 0}, {"y": -22, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0)
    for k in range(3): js += PBREATH(f"{p}g{k}", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · y trepó hasta la cima de la montaña
def s18():
    p = "s18"; d = DUR[p]
    s = TEP(p, "tepui_noche", 18, TP_STD, FX_STD, fade=(.45, .95), palms=((60, 1580, .9), (990, 1560, 1.0))) + glowc(p, 480, 700, 420, "#9fd8ff", .45, 1, "eg")
    s += MV(f"{p}w", espiritu(f"{p}e", p, 0, 0, 1.0, "#bfeeff", "#ffffff", "up", .97))
    s += TWINK(p, [(330, 480, 1.4), (620, 420, 1.1), (440, 360, 1.2), (700, 520, 1.0)], "tw", "#e8f6ff")
    js = CAMAT(p, 480, 1440, 1.5, 1.4, 480, 620, 540, 900) + TEPJS(p, d)
    js += MOVE(f"{p}w", 480, 480, 0, d - .9, 1500, 560, 1.15, .85, "sine.inOut") + FT(f"#{p}e-aL", {"rotation": -14, "svgOrigin": "0 0"}, {"rotation": 14, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .45))}, 0)
    js += FT(f"#{p}e-aR", {"rotation": 14, "svgOrigin": "0 0"}, {"rotation": -14, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .45))}, 0)
    js += FT(f".{p}-eg", {"scale": .5, "opacity": .3, "svgOrigin": "480 700"}, {"scale": 1.4, "opacity": .85, "duration": d - .3, "ease": "sine.in"}, 0)
    js += FT(f"#{p}e-halo", {"scale": 1, "svgOrigin": "0 -170"}, {"scale": 1.8, "duration": .9, "ease": "power2.out", "immediateRender": False}, round(d - 1.0, 3)) + TWJS(p, d, "tw", d * .5, .9, .25)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · en mil novecientos treinta y tres (tarjeta sepia)
def s19():
    p = "s19"; d = DUR[p]
    s = defs(p, "dusk") + (f'<defs><linearGradient id="{p}-sp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a281a"/><stop offset=".55" stop-color="#8a6a44"/><stop offset="1" stop-color="#d8b886"/></linearGradient></defs>'
                           f'<rect width="1080" height="1920" fill="url(#{p}-sp)"/>')
    s += f'<g class="{p}-gr1">' + "".join(f'<circle cx="{(k * 137) % 1080}" cy="{(k * 251) % 1920}" r="{1 + k % 3}" fill="#fff" opacity=".12"/>' for k in range(90)) + '</g>'
    s += f'<rect x="40" y="40" width="1000" height="1840" fill="none" stroke="#f2e2bc" stroke-opacity=".5" stroke-width="8"/><rect x="62" y="62" width="956" height="1796" fill="none" stroke="#f2e2bc" stroke-opacity=".3" stroke-width="3"/>'
    s += sun(p, 820, 1300, 70) + mountains(p, 1560, [("#3a2a1c", 240, "#8a6a44"), ("#2a1c12", 170, "#6a4a2a")]) + f'<rect y="1560" width="1080" height="400" fill="#1c120a"/>'
    s += MV(f"{p}w", avioneta(f"{p}a", p, 0, 0, 1.0, 1, "amber"))
    html = f'<div id="{p}-t"><span>1933</span></div>'; css = TITLE_CSS(f"#{p}-t", 292, 300, "#f2e2bc") + f' #{p}-t {{ line-height:1.18; }}'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + MOVE(f"{p}w", -260, 1300, .0, d, 1180, 1100, .6, .6) + PROP(f"{p}a", d) + FT(f".{p}-gr1", {"x": 0, "y": 0}, {"x": -40, "y": -30, "duration": d, "ease": "steps(8)"}, 0) + TIN(f"#{p}-t", .15, d - .4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · un piloto estadounidense, Jimmy Angel
def s20():
    p = "s20"; d = DUR[p]
    s = TEP(p, "tepui_alba", 20, TP_STD, FX_STD, sun_xy=(200, 760, 70), palms=((985, 1560, 1.0),)) + scrim(p, 740, 1130, .5, "#2a2440")
    s += MV(f"{p}w", avioneta(f"{p}a", p, 0, 0, 1.0, 1))
    s += PILOTO(f"{p}p", p, 540, 2060, 2.45, "front", "calm")
    html, css, jn = NOMBRE(p, "JIMMY ANGEL", 292, 140, "#ffe08a", T(p, 7, 8, -.1), d - .3)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + TEPJS(p, d) + MOVE(f"{p}w", -240, 1300, .1, d, 700, 640, 1.0, 1.0) + PROP(f"{p}a", d) + PERS(f"{p}p", d, 1.0, 3.0, (1.4,)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · la sobrevoló
def s21():
    p = "s21"; d = DUR[p]
    s = TEP(p, "tepui_alba", 21, TP_STD, FX_STD, sun_xy=(200, 760, 70), palms=((60, 1580, .9), (985, 1560, 1.0)))
    s += MV(f"{p}w", avioneta(f"{p}a", p, 0, 0, 1.0, 1))
    js = CAMAT(p, 560, 560, 1.3, 1.45, 700, 520) + TEPJS(p, d) + MOVE(f"{p}w", 120, 1000, 0, d, 470, 420, .8, .8) + PROP(f"{p}a", d) + FT(f"#{p}a", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -4, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · y el mundo la llama Salto Ángel (mapa, nombres, sello)
def s22():
    p = "s22"; d = DUR[p]
    s = defs(p, "night") + sky(p, "night") + stars(p, 22, 70, 900) + glowc(p, 540, 1330, 640, "#2a8f8a", .3, 0, "mg")
    m, (px, py) = mapa_ve(p, 540, 1370, 60)
    s += m + RINGS_SVG(p, px, py, 3, "#ffcf6e", "pr", 4)
    sv1, j1 = GLOBOTXT(p, "g1", "ANGEL FALLS", 300, 600, T(p, 7, 15, 0), None, 50, w=420, h=98)
    sv2, j2 = GLOBOTXT(p, "g2", "CHUTES ANGEL", 790, 665, T(p, 7, 17, 0), None, 50, w=460, h=98)
    sv3, j3 = GLOBOTXT(p, "g3", "SALTO ÁNGEL", 430, 740, T(p, 7, 19, .25), None, 50, w=430, h=98)
    s += sv1 + sv2 + sv3
    ts = T(p, 7, 22, -.12)
    html = f'<div id="{p}-lab"><span class="st">SALTO ÁNGEL</span></div>'
    css = TITLE_CSS(f"#{p}-lab", 292, 120, "#ffd27a") + f' #{p}-lab {{ line-height:1.18; }} #{p}-lab .st {{ display:inline-block; border:10px solid #e0453a; border-radius:16px; padding:0 36px; transform:rotate(-4deg); background:rgba(40,12,12,.35); }}'
    js = CAMAT(p, 540, 1100, 1.0, 1.1, 540, 1150) + PULSE(f".{p}-mg", d, .5, 1.0) + RINGS_JS(p, px, py, .3, 3, .5, 1.8, 5, .8, "pr") + j1 + j2 + j3
    js += FT(f".{p}-pin", {"scale": .2, "opacity": 0, "svgOrigin": f"{px:.0f} {py:.0f}"}, {"scale": 1, "opacity": 1, "duration": .5, "ease": "back.out(2)", "immediateRender": False}, .15)
    js += FT(f"#{p}-lab", {"opacity": 0, "scale": 2.2, "y": -20}, {"opacity": 1, "scale": 1, "y": 0, "duration": .32, "ease": "power4.in", "immediateRender": False}, round(ts, 3)) + SHAKE(p, round(ts + .32, 3), 10, 5, .04, f"#{p}-cam") + TO(f"#{p}-lab", {"opacity": 0, "duration": .2}, round(d - .25, 3))
    return wrap(p, s, js, html, css)
