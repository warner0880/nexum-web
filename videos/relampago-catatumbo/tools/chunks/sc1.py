# =========================================================== ESCENAS 1–13 · el gancho, el Catatumbo, el silencio y los barí
def _PUEBLO(p, pal="cat_noche", lit=True, y=1480):
    """el caserío del gancho: dos palafitos y su pasarela (mismo encuadre en s01 y s03)"""
    return PASAR(p, 430, 660, y + 6, .9) + PALAF(p, 250, y, 1.02, 0, lit, pal=pal) + PALAF(p, 846, y + 26, 1.12, 1, lit, flip=-1, pal=pal, hang=True)

# ---------------------------------------------------------------- 1 · hay un relámpago (la nube se enciende por dentro y un rayo baja al agua)
def s01():
    p = "s01"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1240, 1, (560, 1215, 980, 900), .26, (500, 900, 540, 1242), nk=dict(hot=ALTO)) + scrim(p, 760, 1110, .4, "#0c0a28") + _PUEBLO(p) + PESCA(f"{p}k", p, tint=None)
    js = CAMAT(p, 540, 900, 1.0, 1.12, 540, 880, 540, 900) + LAGOJS(p, d) + DESTELLO(p, 0, [.22, 1.24], .26) + MOVE(f"{p}k", 520, 570, 0, d, 1690, 1686, .92, .92) + PESJS(f"{p}k", d)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 2 · que vuelve siempre al mismo lugar (el rayo cae otra vez en el mismo punto: ondas en el agua)
def s02():
    p = "s02"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1240, 1, (560, 1215, 980, 900), .3, (500, 900, 540, 1300), nk=dict(hot=ALTO, bolts=((-.2, .7, -.1, .4), (.1, .9, .26, .56), (-.05, .5, .06, .3)))) + RINGS_SVG(p, 540, 1320, 4, "#ffe6bc", "ring", 5) + glowc(p, 540, 1310, 210, WARMC, .3, 7, "pt")
    js = CAMAT(p, 540, 1080, 1.3, 1.5, 540, 1100, 540, 980) + LAGOJS(p, d) + DESTELLO(p, 0, [.74], .3) + RINGS_JS(p, 540, 1320, .1, 4, .42, 1.2, 5, .8, "ring", 1.5) + FT(f".{p}-pt", {"opacity": .2}, {"opacity": .9, "duration": .3, "ease": "power2.out", "yoyo": True, "repeat": 5}, .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 3 · y una vez… no volvió (el mismo lugar, a oscuras)
def s03():
    p = "s03"; d = DUR[p]
    s = LAGO(p, "cat_apag", 1240, 1, None, stars_n=70) + _PUEBLO(p, "cat_apag") + PESCA(f"{p}k", p, tint=None)
    s += f'<rect class="{p}-dk" width="1080" height="1920" fill="#02030c" opacity="0"/>'
    html, css = TITLE2(p, "UNA VEZ…", "NO VOLVIÓ", 300, 158, "#d8dcf4", "#ffcf6e"); t2 = T(p, 0, 12, -.08)
    js = CAMAT(p, 540, 900, 1.12, 1.0, 540, 900, 540, 900) + LAGOJS(p, d) + MOVE(f"{p}k", 570, 580, 0, d, 1690, 1688, .92, .92) + ROCK(f"{p}kc", d, 1.0) + FT(f"#{p}km-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -14, "duration": .7, "ease": "power2.out"}, .5)
    js += FT(f".{p}-win", {"opacity": 1}, {"opacity": .28, "duration": 1.3, "ease": "power1.inOut", "stagger": .3}, .7) + FT(f".{p}-dk", {"opacity": 0}, {"opacity": .38, "duration": 1.6, "ease": "sine.inOut"}, .5)
    js += TIN(f"#{p}-t", T(p, 0, 9, -.02), d - .62) + FT(f"#{p}-t .b", {"opacity": 0, "y": 22}, {"opacity": 1, "y": 0, "duration": .4, "ease": "power2.out"}, t2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · es el relámpago del Catatumbo (la boca del río, la nube y el nombre)
def s04():
    p = "s04"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1420, 4, (540, 1400, 940, 780), .3, (560, 1180, 520, 1424), 60) + COPAS_L(-60, 300, 1470, col="#0a0f26", seed=4, h=110) + COPAS_L(800, 1150, 1480, col="#0a0f26", seed=7, h=130)
    s += palma_moriche(p, 120, 1520, .95, "#070a1c", "#3a3a78", "mor", 560, 2) + palma_moriche(p, 1000, 1540, 1.05, "#070a1c", "#3a3a78", "mor", 560, 5) + PESCA(f"{p}k", p, tint=None) + scrim(p, 760, 1100, .3, "#0c0a28")
    html, css, jn = TITLE_ONE(p, "CATATUMBO", 296, 188, "#ffcf6e", .28, d - .62)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + LAGOJS(p, d) + DESTELLO(p, 0, [.16, 1.24], .3) + jn + MORJS(p, d) + MOVE(f"{p}k", 470, 540, 0, d, 1740, 1734, .8, .8) + PESJS(f"{p}k", d)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · al sur del lago de Maracaibo, en Venezuela (mapa: la cámara baja al sur del lago)
def s05():
    p = "s05"; d = DUR[p]
    m, (px, py) = mapa_ve(p, 640, 1330, 72, (-71.75, 9.05), land="#1d2a5e", rim="#8c9af0")
    s = defs(p, "cat_noche") + sky(p, "cat_noche") + stars(p, 5, 60, 760) + m + NUBE(p, round(px) - 20, round(py) + 112, 190, 124, 0, 5, .4)
    html, css, jn = NOMBRE(p, "LAGO DE MARACAIBO", 300, 92, "#ffcf6e", .28, d - .55)
    js = CAMAT(p, 540, 1240, 1.0, 1.6, px + 90, py + 20, 540, 1300, 0, d, "power2.inOut") + DESTELLO(p, 0, [.45, 1.6], .4, ref=False) + jn
    js += FT(f".{p}-pr", {"scale": .3, "opacity": 0, "transformOrigin": "50% 50%"}, {"scale": 4.2, "opacity": .8, "duration": 1.0, "ease": "power1.out", "stagger": .5, "immediateRender": False}, .4) + FT(f".{p}-pr", {"opacity": .8}, {"opacity": 0, "duration": .5, "stagger": .5, "ease": "power1.in", "immediateRender": False}, .95) + FT(f".{p}-star:nth-child(2n)", {"opacity": .3}, {"opacity": .9, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · ningún otro lugar del planeta tiene tantos (la Tierra de noche)
def s06():
    p = "s06"; d = DUR[p]; g, (gx, gy) = GLOBOT(p, 540, 1400, 520)
    s = defs(p, "cat_apag") + sky(p, "cat_apag") + stars(p, 6, 170, 1300) + g + RINGS_SVG(p, gx, gy, 4, "#ffe0a8", "ring", 5)
    js = CAMAT(p, 540, 1320, 1.0, 1.22, gx, gy + 60, 540, 1300, 0, d, "sine.inOut") + FT(f".{p}-gd", {"opacity": .1}, {"opacity": .95, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": 5, "stagger": .11}, 0) + FT(f".{p}-gm", {"opacity": .4}, {"opacity": 1, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .55))}, 0)
    js += RINGS_JS(p, gx, gy, T(p, 1, 18, -.3), 4, .4, 1.3, 6, .8) + FT(f"#{p}-gl", {"x": -26}, {"x": 10, "duration": d, "ease": "none"}, 0) + FT(f".{p}-star:nth-child(3n)", {"opacity": .25}, {"opacity": .95, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · de lejos se ve, pero no se oye (padre e hija en la orilla; él pone la mano en la oreja)
def s07():
    p = "s07"; d = DUR[p]
    s = LAGO(p, "cat_tarde", 1210, 7, (770, 1200, 420, 330), .35, None, 50, stars_n=40, ref=420) + scrim(p, 740, 1110, .3, "#2a1438") + PLAYA(p, 1560, "cat_tarde", 7, 0) + PAL_MOR(p, 96, 1620, 1.15, "cat_tarde", fruta=False)
    s += VEC(f"{p}a", p, 400, 1730, 1.5, 0, "front", "calm", tint="dusk", hold=None) + VEC(f"{p}b", p, 650, 1750, 1.7, 4, "front", "surprised", tint="dusk")
    js = CAM(p, 1.0, 1.09, 0, -20, 0, -20) + LAGOJS(p, d) + DESTELLO(p, 0, [.35, 1.5], .35) + VIVO(f"{p}a", d, 1.4, 2.4, (1.1,)) + VIVO(f"{p}b", d, 1.8, 2.0, (.8, 2.0)) + MORJS(p, d) + SWAY(f".{p}-gr", 1.5, d, "540 1935")
    js += FT(f"#{p}b-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -112, "duration": .45, "ease": "back.out(1.6)"}, .3) + "".join(FT(f"#{p}a-{a}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": r_, "duration": .45, "ease": "back.out(1.6)"}, T(p, 2, 4, -.1)) for a, r_ in (("aL", 64), ("aR", -64))) + FT(f"#{p}a-head", {"y": 0}, {"y": 4, "duration": .4}, T(p, 2, 5))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · el cielo parpadea… en silencio (agua quieta; una garza duerme en un pilote)
def s08():
    p = "s08"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1330, 8, (600, 1310, 860, 640), .24, None, 50, nk=dict(hot=((-.2, .3, .3), (.18, .2, .28)))) + scrim(p, 740, 1100, .3, "#0c0a28")
    s += f'<g>{"".join(f"""<rect x="{x}" y="{y}" width="26" height="420" rx="8" fill="#140f1c"/><rect x="{x}" y="{y}" width="8" height="420" rx="4" fill="#5a4a6a" opacity=".6"/>""" for x, y in ((186, 1560), (300, 1610), (96, 1640)))}</g>' + egret(p, 206, 1562, 1.25)
    html, css, jn = TITLE_ONE(p, "EN SILENCIO", 300, 156, "#f6f1de", T(p, 2, 11, -.12), d - .46)
    js = CAM(p, 1.0, 1.08, 0, 14, 0, -10) + LAGOJS(p, d) + DESTELLO(p, 0, [T(p, 2, 10, .05), T(p, 2, 12, 0)], .24, .9) + EGRET(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 9 · mucho antes de que alguien lo midiera (el cuaderno de conteo)
def s09():
    p = "s09"; d = DUR[p]
    s = defs(p, "interior") + '<rect width="1080" height="1920" fill="#3a2418"/>' + "".join(f'<path d="M-20 {y} L1100 {y + 8}" stroke="#24140c" stroke-width="7" opacity=".8"/><path d="M-20 {y + 7} L1100 {y + 15}" stroke="#6a4630" stroke-width="3" opacity=".4"/>' for y in range(60, 1920, 190))
    s += f'<rect class="{p}-wf" width="1080" height="1920" fill="{WARMC}" opacity="0"/>' + glowc(p, 860, 620, 640, "#ffbf6a", .6, 3, "lp") + CUADERNO(p, 540, 1440, 1.16) + f'<g class="{p}-lz">{LAPIZ(f"{p}l", 0, 0, 1.25, 30)}</g>'
    s += f'<g transform="translate(850,560)">{farol(p, 0, 0, 1.5, 6)}</g>' + scrim(p, 750, 1010, .35, "#1a0e08")
    n = 23; js = CAM(p, 1.06, 1.16, 0, -14, 0, -10) + FLK(f".{p}-lp", d, .45, .65, .14, 4) + FLK(f".{p}-fa", d, .7, 1.0, .13, 2) + FT(f".{p}-pa", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": .09, "ease": "none", "stagger": .062}, .05)
    pts = [(540 + (-366 + (k // 5 % 3)*114 + (k % 5)*17)*1.16, 1440 + (-190 + (k // 15)*150)*1.16) for k in range(0, n, 2)]
    js += FT(f".{p}-lz", {"x": pts[0][0], "y": pts[0][1]}, {"x": pts[1][0], "y": pts[1][1], "duration": .124, "ease": "none"}, .05) + "".join(TO(f".{p}-lz", {"x": a, "y": b, "duration": .124, "ease": "none"}, round(.05 + .124*(k + 1), 3)) for k, (a, b) in enumerate(pts[2:])) + TO(f".{p}-lz", {"x": 790, "y": 1450, "duration": .3, "ease": "power2.inOut"}, 1.45)
    js += FT(f"#{p}l", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 5, "duration": .062, "ease": "none", "yoyo": True, "repeat": 21}, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · los pueblos de esa tierra ya sabían contarlo (alrededor del fuego, con la nube al fondo)
def s10():
    p = "s10"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1220, 10, (560, 1195, 720, 760), .26, None, 80, nk=dict(hot=ALTO)) + scrim(p, 740, 1100, .3, "#0c0a28") + PLAYA(p, 1480, "cat_noche", 10, 0) + glowc(p, 540, 1690, 640, "#ff9a3a", .55, 3, "fg2")
    s += BARI(f"{p}a", p, 210, 1700, 1.4, old=True, tint=None) + WAYUU(f"{p}b", p, 868, 1720, 1.32, flip=-1) + YUKPA(f"{p}c", p, 690, 1660, 1.16, flip=-1, tint=None) + VEC(f"{p}n", p, 390, 1770, 1.5, 4, "front", "surprised")
    s += fogata(f"{p}f", p, 545, 1800, 1.15) + brasas(p, 8, 4, 440, 650, 1500, 1760)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + LAGOJS(p, d) + DESTELLO(p, 0, [.5, 1.9], .26, .9) + FLAMES(f"{p}f", d) + FLK(f".{p}-fg2", d, .4, .62, .13, 3) + EMBERS(p, d) + TALK(f"{p}a", d) + SWAY(f".{p}-gr", 1.5, d, "540 1935")
    js += "".join(VIVO(f"{p}{q}", d, 1.4, 2.0 + k*.3, (.7 + k*.4, 2.2 + k*.2)) for k, q in enumerate("abcn")) + FT(f"#{p}a-aR", {"rotation": -10, "svgOrigin": "0 0"}, {"rotation": -140, "duration": .7, "ease": "back.out(1.4)"}, .5) + FT(f"#{p}a-aL", {"rotation": 6, "svgOrigin": "0 0"}, {"rotation": 30, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 11 · dicen que, para los barí… (la casa comunal en el claro)
def _MONTEV(p, hz=1240, seed=11, cloud=(620, 1210, 700, 620), lit=.24, **k):
    return LAGO(p, "cat_verde", hz, seed, cloud, lit, None, 120, water=False, fogs=True, cols=("#0e2a2c", "#1f5048", "#4a8a68"), **k)
def s11():
    p = "s11"; d = DUR[p]
    s = _MONTEV(p, 1280, 11, (700, 1250, 640, 640), nk=dict(hot=ALTO)) + f'<rect y="1284" width="1080" height="660" fill="#0a2018"/>' + COPAS_L(-60, 1140, 1330, col="#0c2a1e", seed=3, h=120) + PLAYA(p, 1440, "cat_verde", 5, 0, sand="#14301f") + BOHIO(p, 640, 1540, 1.12) + scrim(p, 740, 1100, .3, "#04140f")
    s += BARI(f"{p}a", p, 160, 1740, 1.5) + BARI(f"{p}b", p, 430, 1764, 1.42, True) + helechos(p, 1950, 6, 12, "#061a10", "#2f6a40")
    html, css, jn = NOMBRE(p, "LOS BARÍ", 300, 150, "#d6ff8a", .16, d - .5)
    js = CAM(p, 1.0, 1.09, 0, -16, 0, -10) + LAGOJS(p, d) + DESTELLO(p, 0, [.4], .24, .8, ref=False) + VIVO(f"{p}a", d, 1.4, 2.0, (.9,)) + VIVO(f"{p}b", d, 1.6, 1.8, (1.2,)) + FLK(f".{p}-win", d, .75, 1.0, .16, 2) + SWAY(f".{p}-fern", 1.4, d, "540 1950") + SWAY(f".{p}-gr", 1.4, d, "540 1935") + jn
    js += "".join(FT(f"#{p}{q}-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": a, "duration": .5, "ease": "back.out(1.5)"}, t) for q, a, t in (("a", -146, .45), ))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 12 · no es una tormenta (la nube se deshace en puntos de luz)
def s12():
    p = "s12"; d = DUR[p]
    s = _MONTEV(p, 1420, 12, (540, 1390, 960, 940), .4, nk=dict(hot=ALTO)) + CUYOS(p, P_NUBE(420, 540, 1390, 960, 940, 12, (2.6, 6.4)), op=0) + f'<rect y="1424" width="1080" height="500" fill="#0a2018"/>' + COPAS_L(-60, 1140, 1500, col="#0c2a1e", seed=9, h=150) + COPAS_L(-60, 1140, 1640, col="#071a12", seed=5, h=170) + scrim(p, 740, 1090, .26, "#04140f")
    t0 = T(p, 4, 8, -.1); js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LAGOJS(p, d) + DESTELLO(p, 0, [.1], .4, .9, ref=False) + CUYJS(p, d, amp=18, per=.5, lo=.55)
    js += FT(f".{p}-nu0", {"opacity": 1}, {"opacity": .1, "duration": .55, "ease": "power1.inOut"}, max(.05, t0 - .1)) + FT(f".{p}-cu", {"opacity": 0}, {"opacity": 1, "duration": .4, "ease": "power1.out"}, max(.05, t0 - .15))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · son cocuyos (de cerca, sobre la corteza)
def s13():
    p = "s13"; d = DUR[p]
    s = defs(p, "cat_verde") + '<rect width="1080" height="1920" fill="#0a1c14"/>' + CUYOS(p, P_RECT(34, 20, 1060, 560, 1880, 21, (4, 9)), "bk", 5, k=1, op=.45) + f'<g transform="translate(540,1430) rotate(-9)">' + tronco(0, -1900, 900, 520, "#2c2016", "#7a6a40", 6, True) + '</g>'
    s += COCUYO(f"{p}c", p, 0, 0, 1.0).join((f'<g id="{p}c-mv"><g id="{p}c-sc">', '</g></g>'))
    html, css, jn = TITLE_ONE(p, "COCUYOS", 296, 200, "#d6ff72", T(p, 4, 10, -.16), d - .45)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + MOVE(f"{p}c", 500, 560, 0, d, 1500, 1380, 2.3, 2.3) + FT(f"#{p}c", {"rotation": 10, "svgOrigin": "0 0"}, {"rotation": 22, "duration": d, "ease": "sine.inOut"}, 0) + COCJS(f"{p}c", d, .45, .45) + CUYJS(p, d, "bk", amp=26, per=.6) + jn
    js += FT(f"#{p}c-lg", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": .16, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .16)}, 0)
    return wrap(p, s, js, html, css)
