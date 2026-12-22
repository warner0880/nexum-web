# =========================================================== ESCENAS 1–11 · el gancho, el nombre, Puerto Cabello y Eustaquio
# ---------------------------------------------------------------- 1 · una carreta sin caballos acaba de… (rueda sola y frena)
def s01():
    p = "s01"; d = DUR[p]
    s = CALLE_F(p, "noche", 3, 1480, [dict(x=-60, w=600, v=0, plan="VP"), dict(x=540, w=640, v=1, plan="VV", lit=(0,), closed=.5)], None)
    s += MV(f"{p}c", carreton(f"{p}c", p))
    html, css = TITLE2(p, "UNA CARRETA", "SIN CABALLOS", 292, 138, "#f6f1de", ENF)
    js = CAM(p, 1.04, 1.12, 0, 0, 0, -30) + CALLEJS(p, d) + ROLL(f"{p}c", -760, 350, 0, 2.05, 1770, 1.12, "power1.out") + BUMP(f"{p}c", 1.9, 6, .3) + STRAPS(f"{p}c", d, 12, .5) + GWFLK(p, d) + TIN(f"#{p}-t", .12, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · …detenerse frente a tu casa (la rueda, en primer plano, se frena y levanta polvo)
def s02():
    p = "s02"; d = DUR[p]; ts = .85
    s = CALLE_F(p, "noche", 3, 1480, [dict(x=-300, w=760, v=0, plan="VP"), dict(x=460, w=760, v=1, plan="VV", lit=(0,), closed=.5)], None)
    s += DARK(.25, "#04070f") + MV(f"{p}c", carreton(f"{p}c", p, lamp=False)) + POLVO(p, 560, 1800, 6)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -20) + CALLEJS(p, d) + ROLL(f"{p}c", 180, 470, 0, ts, 1800, 2.7, "power2.out") + BUMP(f"{p}c", ts, 3, .24, lamp=0) + POLVOJS(p, ts - .12) + SHAKE(p, ts, 9, 5, .05) + GWFLK(p, d, .2, .4, 6)
    js += TO(f"#{p}c-w1", {"rotation": "-=7", "duration": .22, "ease": "sine.inOut"}, ts + .04) + TO(f"#{p}c-w1", {"rotation": "+=5", "duration": .3, "ease": "sine.inOut"}, ts + .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 3 · NO TE ASOMES (desde adentro: la luz enferma por las rendijas y una mano que se arrepiente)
def s03():
    p = "s03"; d = DUR[p]
    s = ALCOBA(p, cross=False) + f'<g id="{p}-mn">' + mano_arriba(560, 1890, 1.25, 1, "#7a5a44", "#4a3222").replace("#cfc8b8", "#3a3844") + '</g>'
    html, css = TITLE2(p, "NO TE", "ASOMES", 290, 186, "#f6f1de", ENF)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -26) + ALCJS(p, d) + FT(f"#{p}-mn", {"y": 220}, {"y": 0, "duration": .5, "ease": "power2.out"}, .05) + TO(f"#{p}-mn", {"y": 300, "duration": .5, "ease": "power2.in"}, .85) + TIN(f"#{p}-t", T(p, 0, 11, -.12), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · en Venezuela la llaman el Carretón de la Muerte (viene de frente, entre la niebla)
def s04():
    p = "s04"; d = DUR[p]
    s = CALLE_P(p, 4, (), "madrug") + MV(f"{p}c", carreton_f(f"{p}c", p)) + NIEBLAS(p, 5, 6, 1240, 1760, .34, "#c8d49a", (240, 420))
    html, css = TITLE2(p, "EL CARRETÓN", "DE LA MUERTE", 290, 142, "#f6f1de", ENF)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + VIENE(f"{p}c", .42, 1.12, 0, d) + BUMP(f"{p}c", d, 7, .34, lamp=12) + GWFLK(p, d, .28, .5) + NIEBLASJS(p, d) + FOG(p, 120) + TIN(f"#{p}-t", T(p, 1, 4, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · y dicen que nadie la guía (las varas vacías y las correas colgando)
def s05():
    p = "s05"; d = DUR[p]
    s = CALLE_F(p, "noche", 8, 1420, [dict(x=-200, w=640, v=2, plan="PV"), dict(x=440, w=700, v=0, plan="VP")], None) + DARK(.22, "#04070f")
    s += MV(f"{p}c", carreton(f"{p}c", p))
    html, css, jn = ETI(p, "NADIE LA GUÍA", 292, 140, "#f6f1de", T(p, 1, 12, -.15), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + CALLEJS(p, d) + ROLL(f"{p}c", -640, -390, 0, d, 1880, 2.0) + BUMP(f"{p}c", d, 5, .34, lamp=14) + STRAPS(f"{p}c", d, 13, .62) + GWFLK(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · Puerto Cabello (la bahía, el fortín y los barcos)
def s06():
    p = "s06"; d = DUR[p]
    s = BG_PUERTO(p, "colonia", 4, 1200, (190, 640, 74)) + castillo(330, 1214, .86) + barco(f"{p}b", p, 800, 1330, .72, -1) + barco(f"{p}a", p, 640, 1640, 1.35)
    s += '<path d="M-20 1800 L420 1760 L420 1790 L-20 1840Z M-20 1840 L420 1790 L420 1930 L-20 1930Z" fill="#7a5a38"/><path d="M-20 1800 L420 1760 L420 1776 L-20 1818Z" fill="#a87e50"/>' + "".join(f'<rect x="{x}" y="{1716 - x * .09:.0f}" width="26" height="220" rx="6" fill="#5a3f26"/>' for x in (40, 190, 340))
    s += scrim(p, 740, 1130, .5, "#0c2436")
    html, css, jn = ETI(p, "PUERTO CABELLO", 292, 126, "#fff6e0", .5, d - .5)
    js = CAM(p, 1.0, 1.08, 0, -10, 0, 0) + CLOUDS(p, 90) + PAR(p, "wv", -26, 26, d) + PAR(p, "far", -8, 8, d) + jn
    for i, a, per in ((f"{p}a", 2.2, 1.5), (f"{p}b", 1.5, 1.2)): js += FT(f"#{i}-rk", {"rotation": -a, "svgOrigin": "0 40"}, {"rotation": a, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    return wrap(p, s, js, html, css.replace("text-shadow:0 6px 30px rgba(0,0,0,.85)", "text-shadow:0 4px 14px rgba(8,30,50,.95), 0 6px 30px rgba(0,0,0,.85)"))

# ---------------------------------------------------------------- 7 · en tiempos de la colonia (la calle viva, de día)
def s07():
    p = "s07"; d = DUR[p]
    s = CALLE_F(p, "dia", 7, 1500, [dict(x=-60, w=560, v=0, plan="PV", closed=.12), dict(x=500, w=640, v=1, plan="VP", closed=.12)])
    s += scrim(p, 230, 480, .34, "#123a5a") + scrim(p, 740, 1130, .55, "#1c1a12")
    s += MV(f"{p}s", SOLC(f"{p}s", p, 0, 0, 1.0, "front", "calm")) + MV(f"{p}w", person(f"{p}w", p, 0, 0, 1.0, "woman", "side", "calm", hat=False, skin="#b9825a", hair="#1a1410", shirt="#f2e8d2", skirt="#3f7a8a", hairstyle="bun", scarf="#d8a441"))
    s += MV(f"{p}m", person(f"{p}m", p, 0, 0, 1.0, "man", "side", "calm", hat=True, skin="#8d5c3e", hair="#15100c", shirt="#e8dcc0", pants="#6a5a44", flip=-1)) + dog(f"{p}g", p, 640, 1800, 1.15, -1)
    html, css, jn = ETI(p, "LA COLONIA", 292, 150, "#fff6e0", .28, d - .5)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + CALLEJS(p, d, fogs=False) + jn + DOG(f"{p}g", d)
    js += PLACE(f"{p}s", 890, 1680, 1.35) + BLINK(f"{p}s", [.6]) + MOVE(f"{p}w", 170, 330, 0, d, 1700, 1700, 1.4, 1.4) + LEGS(f"{p}w", d, .7, 14) + MOVE(f"{p}m", 760, 560, 0, d, 1660, 1660, 1.3, 1.3) + LEGS(f"{p}m", d, .7, 18)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · cuando la peste llenó las calles de muertos (cruces blancas en las puertas y bultos en la acera)
def s08():
    p = "s08"; d = DUR[p]
    s = CALLE_F(p, "peste", 4, 1470, [dict(x=-60, w=580, v=0, plan="PV", mark=True), dict(x=520, w=640, v=1, plan="VP", mark=True)])
    B = ((250, 1545, 1.0, 2, 0), (700, 1560, 1.05, -2, 3), (430, 1650, 1.2, 3, 1), (860, 1680, 1.2, -3, 4), (190, 1760, 1.4, -2, 2), (620, 1800, 1.5, 2, 5))
    s += "".join(f'<g class="{p}-b">{bulto(x, y, sc, ro, c)}</g>' for x, y, sc, ro, c in B) + NIEBLAS(p, 5, 4, 1300, 1800, .3, "#d8cc90", (240, 400)) + scrim(p, 740, 1130, .5, "#161206")
    html, css, jn = ETI(p, "LA PESTE", 288, 180, "#f3ecc8", T(p, 2, 13, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + CALLEJS(p, d) + NIEBLASJS(p, d, amp=80) + jn
    for q, i in enumerate((f"{p}ap", f"{p}bp")): js += FT(f"#{i}-mk", {"opacity": 0, "y": -26}, {"opacity": 1, "y": 0, "duration": .3, "ease": "power2.out"}, .15 + q * .3)
    js += FT(f".{p}-b", {"opacity": 0}, {"opacity": 1, "duration": .35, "stagger": .2, "ease": "power1.out"}, round(T(p, 2, 15), 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 9 · cada noche, un carretero recogía los cuerpos (con su mula, a la luz de un farol)
FAR = dict(col="#ffb347")
def s09():
    p = "s09"; d = DUR[p]
    s = CALLE_F(p, "noche", 9, 1460, [dict(x=-60, w=600, v=2, plan="VP", mark=True), dict(x=540, w=640, v=0, plan="PV", mark=True)], (170, 620, 58))
    s += MV(f"{p}c", carreton(f"{p}c", p, straps=False, **FAR)) + mula(f"{p}m", p, 0, 0, 1.0).replace('id="s09m-pos" transform="translate(0,0) scale(1.0,1.0)"', f'id="{p}m-pos" transform="translate(748,1706) scale(1.12,1.12)" filter="url(#{p}-t-night)"')
    s += MV(f"{p}b", bulto(0, 0, 1.15, 0, 2)) + MV(f"{p}e", EUS(f"{p}e", p, 0, 0, 1.0, "back", "calm", "night", mask=False))
    s += f'<circle class="{p}-lz" cx="520" cy="1420" r="620" fill="url(#{p}-lamp)" opacity=".22"/>'
    html, css, jn = ETI(p, "CADA NOCHE", 292, 150, "#ffd9a0", .28, 1.75)
    js = CAM(p, 1.0, 1.09, 0, 0, 0, -10) + CALLEJS(p, d) + jn + PLACE(f"{p}c", 332, 1700, .9) + MULEIDLE(f"{p}m", d) + FLK(f".{p}-lz", d, .15, .26, .16, 3) + GWFLK(p, d, .2, .34)
    js += FT(f"#{p}c-lm", {"rotation": -5, "svgOrigin": "0 0"}, {"rotation": 5, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    t = T(p, 3, 4, -.35)
    js += PLACE(f"{p}e", 250, 1850, 1.5) + MOVE(f"{p}b", 280, 262, t, t + .85, 1700, 1330, 1, .95, "power2.inOut") + FT(f"#{p}e-aL", {"rotation": 8, "svgOrigin": "0 0"}, {"rotation": 146, "duration": .85, "ease": "power2.inOut"}, t) + FT(f"#{p}e-aR", {"rotation": -8, "svgOrigin": "0 0"}, {"rotation": -146, "duration": .85, "ease": "power2.inOut"}, t)
    js += TO(f"#{p}e-aL", {"rotation": 14, "duration": .5, "ease": "sine.inOut"}, t + 1.25) + TO(f"#{p}e-aR", {"rotation": -14, "duration": .5, "ease": "sine.inOut"}, t + 1.25) + FT(f"#{p}e-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 9, "duration": .5, "ease": "sine.inOut"}, t + 1.4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 10 · se llamaba Eustaquio (se baja el pañuelo)
def s10():
    p = "s10"; d = DUR[p]
    s = CALLE_F(p, "noche", 10, 1400, [dict(x=-260, w=700, v=1, plan="PV"), dict(x=440, w=760, v=2, plan="VP")], None) + DARK(.3, "#05080f")
    s += glowc(p, 880, 1250, 520, "#ffb347", .34, 1, "gl") + MV(f"{p}e", EUS(f"{p}e", p, 0, 0, 1.0, "front", "sad", "night", mask=True)) + farolito(p, f"{p}f", 900, 1330, 1.7, "#ffb347", 5, "fg", True, "#ffe0a0")
    html, css, jn = ETI(p, "EUSTAQUIO", 288, 178, "#ffd9a0", .4, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -16) + CALLEJS(p, d) + jn + PLACE(f"{p}e", 480, 2080, 2.7) + PBREATH(f"{p}e", d, 4, 1.4) + BLINK(f"{p}e", [.5, 1.5]) + FLK(f".{p}-gl", d, .22, .38, .15, 4) + FLK(f".{p}-fg", d, .45, .65, .15, 5)
    js += FT(f"#{p}e-pn", {"y": 0}, {"y": 50, "duration": .45, "ease": "power2.inOut"}, .3) + FT(f"#{p}f", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · no lo hacía por gusto: lo obligaban (los soldados del rey)
def s11():
    p = "s11"; d = DUR[p]
    s = CALLE_F(p, "noche", 11, 1450, [dict(x=-60, w=620, v=0, plan="PV", mark=True), dict(x=560, w=620, v=1, plan="VP")], (210, 535, 56))
    s += "".join(bulto(x, y, sc, ro, c) for x, y, sc, ro, c in ((560, 1580, .9, 3, 1), (420, 1620, .95, -4, 4)))
    s += MV(f"{p}e", EUS(f"{p}e", p, 0, 0, 1.0, "front", "sad", "night", look=0)) + MV(f"{p}a", SOLC(f"{p}a", p, 0, 0, 1.0, "side", "angry", "night")) + MV(f"{p}b", SOLC(f"{p}b", p, 0, 0, 1.0, "side", "angry", "night", flip=-1, rifle=False))
    html, css, jn = ETI(p, "LO OBLIGABAN", 292, 140, "#ff9a7a", T(p, 3, 16, -.15), d - .5)
    t = T(p, 3, 13)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + CALLEJS(p, d) + jn + PLACE(f"{p}e", 530, 1770, 1.45) + PBREATH(f"{p}e", d, 4, 1.4) + BLINK(f"{p}e", [.8, 2.1]) + FT(f"#{p}e-head", {"rotation": 0, "y": 0, "svgOrigin": "0 40"}, {"rotation": -7, "y": 7, "duration": .7, "ease": "power2.inOut"}, t)
    js += MOVE(f"{p}a", 40, 190, 0, .9, 1800, 1800, 1.6, 1.6, "power2.out") + LEGS(f"{p}a", .9, .5, 16) + MOVE(f"{p}b", 1040, 890, 0, .9, 1800, 1800, 1.6, 1.6, "power2.out") + LEGS(f"{p}b", .9, .5, 16, 0, ("aL",))
    js += FT(f"#{p}b-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -86, "duration": .35, "ease": "back.out(1.6)", "immediateRender": False}, .95) + FT(f"#{p}b-aR", {"rotation": -86, "svgOrigin": "0 0"}, {"rotation": -72, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 5, "immediateRender": False}, 1.32)
    return wrap(p, s, js, html, css)
