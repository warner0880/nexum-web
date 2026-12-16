# =========================================================== ESCENAS 1–13 · la vela sola, el ánima en el purgatorio, nadie reza por ella
# ---------------------------------------------------------------- 1 · gancho: una vela sola
def s01():
    p = "s01"; d = DUR[p]
    s = BG_VOID(p, 4, 16, 1060, 1800) + glowc(p, 540, 1330, 560, "#ffb060", .5, 0, "gl")
    s += candela("c1", p, 540, 1600, 2.5, True, 90, "#efe3c0", True, 260)
    html, css = TITLE2(p, "NO LE PROMETAS", "NADA", 292, 112, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.22, 0, 0, 0, -50) + CFLICK("c1", d, 90, 3) + PULSE(f".{p}-gl", d, .6, .7) + EMBERS(p, d, "emb", 380, 2.0, 50) + TIN(f"#{p}-t", .1, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · el ánima sola (silueta entre llamas)
def s02():
    p = "s02"; d = DUR[p]
    s = BG_PURG(p, 5, 1480) + anima("a1", p, 540, 1800, 1.7, 1, "front", None, True, True, True, True, True, 420, False)
    html, css, jn = NOMBRE(p, "ÁNIMA SOLA", 292, 130, "#ffb070", .05, d - .5)
    js = CAM(p, 1.0, 1.28, 0, 0, 0, -70) + PURGJS(p, d) + AFL("a1", d) + AIDLE("a1", d) + AGLOW("a1", d) + GLOW("a1", d, .6, .22) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · si no piensas cumplir (la mano que promete)
def s03():
    p = "s03"; d = DUR[p]
    s = BG_VOID(p, 6, 14, 1060, 1800) + glowc(p, 540, 1100, 520, "#ff7a2a", .45, 0, "gl")
    s += anima("a1", p, 540, 1050, .7, 1, "front", None, True, True, True, True, True, 330, False)
    s += mano_arriba(540, 1870, 1.9, 1, "#b07a55", "#7a4e32") + candela("c1", p, 540, 1380, 1.7, True, 80, "#efe3c0", True, 200)
    html, css, jn = NOMBRE(p, "SI NO CUMPLES…", 292, 112, "#ff8a50", max(.6, T(p, 0, 7, -.1)), d - .5)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -30) + AFL("a1", d) + AIDLE("a1", d) + CFLICK("c1", d, 80, 5) + PULSE(f".{p}-gl", d, .55, .7) + EMBERS(p, d, "emb", 320, 2.0, 40) + jn
    js += FT("#a1-eg", {"opacity": .3}, {"opacity": 1, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .8))}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · en Venezuela cuentan…
def s04():
    p = "s04"; d = DUR[p]
    s = BG_LLANO(p, 4, 1260, (900, 800, 80), palms=((110, .9), (990, 1.05), (350, .5))) + glowc(p, 540, 1250, 640, "#ff6a2a", .38, 0, "hz")
    s += rancho(p, 300, 1330, .62, True) + rancho(p, 760, 1300, .45, False) + scrim(p, 760, 1100, .3, "#060912")
    html, css, jn = NOMBRE(p, "VENEZUELA", 292, 150, "#ffe08a", max(.6, T(p, 1, 1, -.1)), d - .55)
    js = CAM(p, 1.0, 1.18, 0, -20, 0, -30) + LLJS(p, d) + PULSE(f".{p}-hz", d, .6, .9) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · un alma que nadie recuerda
def s05():
    p = "s05"; d = DUR[p]
    s = BG_VOID(p, 8, 18, 1060, 1800) + glowc(p, 540, 1460, 420, "#9fc4ff", .35, 0, "gl")
    s += alma("al", p, 540, 1560, 2.2, "#cfe4ff")
    html, css, jn = NOMBRE(p, "NADIE LA RECUERDA", 292, 104, "#cfe4ff", T(p, 1, 12, -.15), None)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -40) + FLOATBOB("al", d, 18, 2.4) + FT("#al-halo", {"opacity": .6}, {"opacity": 1, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.1))}, 0) + PULSE(f".{p}-gl", d, .6, .9) + EMBERS(p, d, "emb", 300, 2.2, 40) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · una mujer entre llamas
def s06():
    p = "s06"; d = DUR[p]
    s = BG_PURG(p, 6, 1500) + anima("a1", p, 540, 1760, 1.35, 1, "front", None, False, False, True, True, True, 420, True)
    js = CAM(p, 1.0, 1.24, 0, 0, 0, -60) + PURGJS(p, d) + AFL("a1", d) + AIDLE("a1", d) + AGLOW("a1", d) + BLINK("a1", [.9], 0, -380)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · rompiendo sus cadenas
def s07():
    p = "s07"; d = DUR[p]
    s = BG_PURG(p, 7, 1500) + anima("a1", p, 540, 1560, 2.4, 1, "front", None, False, False, True, True, True, 420, False)
    sk, sj = CHISPAS(p, 288, 700, T(p, 1, 20, -.3), 9, 300, "spL", .8, 3) ; sk2, sj2 = CHISPAS(p, 792, 700, T(p, 1, 20, -.3), 9, 300, "spR", .8, 5)
    s += sk + sk2 + glowc(p, 288, 700, 150, "#ffe08a", 0, 0, "fl1") + glowc(p, 792, 700, 150, "#ffe08a", 0, 0, "fl2")
    t = T(p, 1, 20, -.3)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + PURGJS(p, d) + AFL("a1", d) + AGLOW("a1", d) + sj + sj2
    js += FT("#a1-aL", {"rotation": -2, "svgOrigin": "-40 -312"}, {"rotation": 2, "duration": .06, "ease": "none", "yoyo": True, "repeat": 14}, .1) + FT("#a1-aR", {"rotation": 2, "svgOrigin": "40 -312"}, {"rotation": -2, "duration": .06, "ease": "none", "yoyo": True, "repeat": 14}, .1)
    js += TO("#a1-chL", {"y": 260, "x": -70, "rotation": 60, "opacity": 0, "svgOrigin": "-132 -438", "duration": .9, "ease": "power2.in"}, round(t, 3)) + TO("#a1-chR", {"y": 260, "x": 70, "rotation": -60, "opacity": 0, "svgOrigin": "132 -438", "duration": .9, "ease": "power2.in"}, round(t + .08, 3))
    js += FT(f".{p}-fl1", {"opacity": 0}, {"opacity": .9, "duration": .1, "yoyo": True, "repeat": 1, "immediateRender": False}, round(t, 3)) + FT(f".{p}-fl2", {"opacity": 0}, {"opacity": .9, "duration": .1, "yoyo": True, "repeat": 1, "immediateRender": False}, round(t + .08, 3)) + SHAKE(p, round(t, 3), 10, 6, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · nadie sabe su nombre
def s08():
    p = "s08"; d = DUR[p]
    s = BG_PURG(p, 8, 1560) + tumba_cruz(540, 1640, 2.6, "#5a3a22") + '<rect x="456" y="1330" width="168" height="108" rx="10" fill="#d9c9a0" opacity=".85"/><text x="540" y="1410" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="84" fill="#4a3220">?</text>'
    s += "".join(f'<text class="{p}-q" x="{300 + k * 230}" y="1000" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="{150 + k * 30}" fill="#ffcf6e" stroke="#2a1008" stroke-width="6" paint-order="stroke" opacity="0">?</text>' for k in range(3))
    html, css, jn = NOMBRE(p, "SIN NOMBRE", 292, 140, "#ffcf6e", T(p, 2, 1, -.15), d - .5)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + PURGJS(p, d) + FLOATUP(f".{p}-q", .3, -420, 0, 2.2, .35, 8, (.6, 1.05)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 9 · cambió su salvación por un amor
def s09():
    p = "s09"; d = DUR[p]
    s = BG_VOID(p, 9, 12, 1060, 1800, "dark", "#04030a", "#160610") + cono_luz(p, 380, 0, 1500, 260, 760, "#fff3c0", .6, "cn")
    s += glowc(p, 700, 1100, 420, "#ff6a86", .5, 0, "hg") + f'<g id="{p}-ht">' + corazon(700, 1100, 3.4, "#ff6a86", None, 0) + '</g>'
    s += anima("a1", p, 380, 1760, 1.2, 1, "front", None, False, False, True, True, True, 360, True)
    html, css, jn = NOMBRE(p, "UN AMOR", 292, 150, "#ff9ab0", T(p, 2, 10, -.1), None)
    js = CAM(p, 1.0, 1.14, 0, -20, 0, -30) + AFL("a1", d) + AIDLE("a1", d) + jn
    js += FT(f".{p}-cn", {"opacity": 1}, {"opacity": .12, "duration": d * .9, "ease": "sine.inOut"}, 0) + FT(f"#{p}-ht", {"scale": .6, "svgOrigin": "700 1100"}, {"scale": 1.12, "duration": d * .9, "ease": "sine.inOut"}, 0)
    js += FT(f".{p}-hg", {"opacity": .3}, {"opacity": .9, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .6))}, 0) + EMBERS(p, d, "emb", 300, 2.0, 40)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 10 · la condenó una traición
def s10():
    p = "s10"; d = DUR[p]
    s = BG_VOID(p, 10, 12, 1060, 1800, "dark", "#0a0204", "#240608") + glowc(p, 540, 1250, 520, "#c8201a", .5, 0, "hg")
    s += corazon_roto("hr1", 540, 1300, 2.6, "#e84a66") + punal("pn", 540, 1230, 1.25, 0) + f'<rect id="{p}-fl" width="1080" height="1920" fill="#c8201a" opacity="0"/>'
    html, css, jn = NOMBRE(p, "UNA TRAICIÓN", 292, 126, "#ff8a8a", T(p, 2, 17, -.15), None)
    t = round(max(.6, T(p, 2, 17, -.4)), 3)
    js = CAM(p, 1.0, 1.15, 0, 0, 0, -30) + jn + PULSE(f".{p}-hg", d, .6, .5)
    js += FT("#pn", {"y": -520, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .35, "ease": "power3.in", "immediateRender": False}, t - .35)
    js += FT("#hr1-hl", {"x": 0, "rotation": 0, "svgOrigin": "0 90"}, {"x": -44, "rotation": -11, "duration": .5, "ease": "power2.out", "immediateRender": False}, t) + FT("#hr1-hr", {"x": 0, "rotation": 0, "svgOrigin": "0 90"}, {"x": 44, "rotation": 11, "duration": .5, "ease": "power2.out", "immediateRender": False}, t)
    js += FT(f"#{p}-fl", {"opacity": 0}, {"opacity": .4, "duration": .06, "yoyo": True, "repeat": 1, "immediateRender": False}, t) + SHAKE(p, t, 12, 6, .05)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · nadie reza por ella
def s11():
    p = "s11"; d = DUR[p]
    s = BG_LLANO(p, 11, 1250, (870, 760, 78), palms=((90, .8), (1000, .9), (300, .4)), stars_n=90) + fog(p, [1330, 1500], .26, "#9fb4d8")
    s += tumba_cruz(250, 1500, 1.5, "#4a3a2a") + tumba_cruz(560, 1420, 1.1, "#4a3a2a") + tumba_cruz(860, 1560, 1.8, "#4a3a2a")
    s += candela("c1", p, 360, 1650, 1.0, False, 60, "#cfc7aa", False) + candela("c2", p, 700, 1700, 1.2, False, 60, "#cfc7aa", False) + candela("c3", p, 980, 1750, 1.0, False, 60, "#cfc7aa", False)
    html, css, jn = NOMBRE(p, "NADIE REZA", 292, 150, "#cfd9ee", .55, d - .5)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + LLJS(p, d) + jn + FOG(p, 120) + FT("#c1-sm", {"opacity": 0, "y": 0}, {"opacity": .55, "y": -24, "duration": 1.4, "ease": "power1.out"}, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 12 · nadie le enciende una vela
def s12():
    p = "s12"; d = DUR[p]
    s = BG_VOID(p, 12, 10, 1060, 1800) + glowc(p, 540, 1350, 380, "#7a8cb8", .22, 0, "gl")
    s += candela("c1", p, 540, 1640, 2.8, False, 90, "#cfc7aa", False)
    html, css, jn = NOMBRE(p, "NI UNA VELA", 292, 140, "#cfd9ee", .6, None)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -40) + jn + PULSE(f".{p}-gl", d, .5, 1.1) + FT("#c1-sm", {"opacity": 0, "y": 0}, {"opacity": .6, "y": -22, "duration": 1.4, "ease": "power1.out"}, .2) + EMBERS(p, d, "emb", 220, 2.6, 30)
    return wrap(p, s, js, html, css)
