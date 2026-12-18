# =========================================================== ESCENAS 13–23 · el árbol enorme, el hacha en alto, la muerte, el espectro (alto, calvo, ojos de brasa, manos de rana), los golpes de hacha
# ---------------------------------------------------------------- 13 · escogió un árbol enorme
def s13():
    p = "s13"; d = DUR[p]
    s = BG_MONTE(p, 13, "monte", 1300, (170, 640, 80), .8, 60, edge=False)
    s += tronco(560, -500, 1780, 700, "#0d1a2a", "#6a96c8", 13, False) + glowc(p, 300, 900, 300, "#9fb4d8", .12, 2, "gl")
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", axe=180, tint="night"))
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 130) + MONTEJS(p, d) + PLACE(f"{p}h", 170, 1790, .8) + FT(f"#{p}h-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -14, "duration": .9, "ease": "sine.inOut", "immediateRender": False}, .3) + PBREATH(f"{p}h", d, 2, 1.3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 14 · levantó el hacha…
def s14():
    p = "s14"; d = DUR[p]
    s = BG_MONTE(p, 14, "monte", 1300, None, 1.0, 50, edge=False)
    s += tronco(540, -300, 1800, 800, "#0d1a2a", "#6a96c8", 14, False) + glowc(p, 540, 1100, 400, "#9fb4d8", .3, 3, "gl")
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", axe=180, tint="night"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 40) + MONTEJS(p, d) + PLACE(f"{p}h", 540, 1800, 1.5) + ARMAX(f"{p}h", .35, 0, -165, 1.0, "power2.out") + PULSE(f".{p}-gl", d, .5, 1.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · y nunca bajó el golpe (todo se detiene)
def s15():
    p = "s15"; d = DUR[p]
    s = BG_MONTE(p, 14, "monte", 1300, None, 1.0, 50, edge=False)
    s += tronco(540, -300, 1800, 800, "#0d1a2a", "#6a96c8", 14, False) + glowc(p, 540, 1100, 400, "#9fb4d8", .3, 3, "gl")
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", axe=180, tint="night"))
    fs, fj = FLASH(p, T(p, 4, 9, -.1), .9, "#ffffff", .85)
    s += f'<rect class="{p}-vl" width="1080" height="1920" fill="#7f94b4" opacity="0"/>' + fs
    js = CAM(p, 1.08, 1.12, 0, 0, 20, 30) + PLACE(f"{p}h", 540, 1800, 1.5) + AXPOSE(f"{p}h", -165) + fj
    js += "".join(FT(f"#{p}h-{n}", {"rotation": -165, "svgOrigin": "0 0"}, {"rotation": -172, "duration": .16, "ease": "sine.inOut", "yoyo": True, "repeat": 3, "immediateRender": False}, .1) for n in ("aR", "ax"))
    js += TO(f".{p}-vl", {"opacity": .42, "duration": .5, "ease": "power1.out"}, T(p, 4, 9, -.05)) + TO(f".{p}-gl", {"opacity": .05, "duration": .4}, T(p, 4, 9, -.05))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · murió ahí mismo, con el hacha en alto
def s16():
    p = "s16"; d = DUR[p]
    s = BG_MONTE(p, 16, "monte", 1300, (540, 820, 120), .9, 80, edge=False) + glowc(p, 540, 900, 520, "#cfe0ff", .3, 4, "gl") + scrim(p, 740, 1130, .4)
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", axe=180, tint="sil")) + VAHO(p, 540, 1830, 5, 3, "#cfe0ff", .28, "vh", (70, 110))
    js = CAMAT(p, 540, 1300, 1.0, 1.3, 540, 1150, 540, 1080) + MONTEJS(p, d) + PLACE(f"{p}h", 540, 1800, 1.5) + AXPOSE(f"{p}h", -165) + VAHOJS(p, d, 260, "vh", 2.4) + PULSE(f".{p}-gl", d, .6, 1.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · desde entonces su alma vaga por el llano
def s17():
    p = "s17"; d = DUR[p]
    s = BG_LLANO(p, 17, 1240, (230, 700, 84), palms=((880, .9), (1040, 1.0), (360, .5)))
    s += tronco(150, 760, 1260, 90, "#050a12", "#2a4a66", 17, False, grietas=False) + VAHO(p, 150, 1230, 5, 2, "#cfe0ff", .5, "vh", (50, 90))
    s += MV(f"{p}e", espectro(f"{p}e", p, 0, 0, 1.0, eyes=True, axe=180, shadow=False))
    js = CAM(p, 1.0, 1.1, 0, -10, 0, 10) + LLJS(p, d) + VAHOJS(p, d, 300, "vh", 2.2) + MOVE(f"{p}e", 720, 650, 0, d, 1250, 1256, .3, .4) + FT(f"#{p}e-mv", {"opacity": 0}, {"opacity": 1, "duration": 1.0, "ease": "power1.in", "immediateRender": False}, .5)
    js += FLK(f".{p}e-eb", d, .6, 1.0, .12, 4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · alto, calvo,
def s18():
    p = "s18"; d = DUR[p]
    s = BG_MONTE(p, 18, "monte", 1300, (870, 700, 80), 1.0, 70, edge=False) + glowc(p, 540, 800, 420, "#cfe0ff", .16, 4, "gl")
    s += MV(f"{p}e", espectro(f"{p}e", p, 0, 0, 1.0, eyes=False, axe=180))
    js = CAMAT(p, 540, 640, 1.0, 1.75, 540, 640, 540, 760, .9, d, "power2.inOut")
    js += MONTEJS(p, d) + PLACE(f"{p}e", 540, 1340, .95) + SWAY(f"#{p}e-aL", 2.5, 2.4, "0 0") + SWAY(f"#{p}e-aR", -2.5, 2.4, "0 0")
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · de ojos como brasas
def s19():
    p = "s19"; d = DUR[p]
    s = BG_MONTE(p, 19, "monte", 1300, None, 1.0, 50, edge=False) + glowc(p, 540, 700, 520, "#ff6a14", .22, 5, "gl")
    s += MV(f"{p}b", espectro_busto(f"{p}b", p, 0, 0, 1.0, eyes=True))
    html, css, jn = NOMBRE(p, "OJOS DE BRASA", 292, 118, "#ff9a3a", T(p, 6, 10, -.05), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + MONTEJS(p, d) + PLACE(f"{p}b", 540, 720, 1.9) + jn + FLK(f".{p}b-eb", d, .6, 1.0, .1, 5) + FLK(f".{p}-gl", d, .5, 1.0, .15, 7)
    js += FT(f"#{p}b-eyes", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power2.out", "immediateRender": False}, T(p, 6, 11, -.2))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · manos planas, como de rana
def s20():
    p = "s20"; d = DUR[p]
    s = BG_MONTE(p, 20, "monte", 1300, (200, 700, 80), 1.0, 60, edge=False)
    s += MV(f"{p}a", mano_rana(f"{p}a", 0, 0, 1.0, -7)) + MV(f"{p}b", mano_rana(f"{p}b", 0, 0, 1.0, 7, flip=-1)) + rana(540, 1840, 1.4, cls=f"{p}-fr")
    html, css, jn = NOMBRE(p, "MANOS DE RANA", 292, 118, "#cfe0ff", T(p, 6, 14, -.05), d - .5)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 10) + MONTEJS(p, d) + MOVE(f"{p}a", 250, 240, 0, .8, 2350, 1860, 1.7, 1.7, "power2.out") + MOVE(f"{p}b", 830, 840, 0, .8, 2350, 1860, 1.7, 1.7, "power2.out") + jn
    js += MOVE(f"{p}a", 240, 230, .8, d, 1860, 1840, 1.7, 1.7, "sine.inOut", False) + MOVE(f"{p}b", 840, 850, .8, d, 1860, 1840, 1.7, 1.7, "sine.inOut", False)
    js += FT(f".{p}-fr", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power2.out", "immediateRender": False}, T(p, 6, 17, -.1))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · no se anuncia con pasos (las huellas se borran)
def s21():
    p = "s21"; d = DUR[p]
    s = BG_LLANO(p, 21, 1240, (830, 700, 84)) + path_road(1236, "#1b2232", "#283044")
    fps = [(470 + (44 if k % 2 else -44) - k * 8, 1780 - k * 92, .95 - k * .09, (9 if k % 2 else -9)) for k in range(6)]
    s += "".join(f'<g class="{p}-fp{k}">' + footprint(x, y, sc, rot, "#0a0e18", "#3a4660") + '</g>' for k, (x, y, sc, rot) in enumerate(fps))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + LLJS(p, d)
    js += "".join(TO(f".{p}-fp{k}", {"opacity": 0, "duration": .45, "ease": "power1.in"}, round(.3 + k * .24, 2)) for k in range(6))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · se anuncia con golpes de hacha
def s22():
    p = "s22"; d = DUR[p]
    s = BG_LLANO(p, 22, 1240, (860, 700, 84)) + COPAS_L(-40, 330, 1240, seed=5)
    s += MV(f"{p}e", espectro(f"{p}e", p, 0, 0, 1.0, eyes=True, axe=180, shadow=False))
    ws1, wj1 = WAVES(p, 250, 1100, .9, 4, 1, "wv1", "#dfe9ff", 6, .45, 2.0, 7, .6, 60, 40); ws2, wj2 = WAVES(p, 250, 1100, 1.8, 4, 1, "wv2", "#dfe9ff", 6, .45, 2.0, 7, .6, 60, 40)
    h1, c1, j1 = TOC(p, f"{p}-ta", "¡TOC!", 430, 780, .9, size=120, out=1.55); h2, c2, j2 = TOC(p, f"{p}-tb", "¡TOC!", 690, 690, 1.8, size=140, out=d - .4, rot=7)
    html, css, jn = NOMBRE(p, "GOLPES DE HACHA", 292, 112, "#ffcf6e", T(p, 7, 5, -.05), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + PLACE(f"{p}e", 230, 1245, .32) + ESHACHAZOS(f"{p}e", [.3, 1.2]) + FLK(f".{p}e-eb", d, .6, 1.0, .12, 6) + wj1 + wj2 + j1 + j2 + jn + SHAKE(p, .9, 6, 6, .05) + SHAKE(p, 1.8, 8, 6, .05)
    return wrap(p, s + ws1 + ws2, js, html + h1 + h2, css + c1 + c2)

# ---------------------------------------------------------------- 23 · secos, largos, lejanos
def s23():
    p = "s23"; d = DUR[p]
    s = BG_LLANO(p, 23, 1240, (540, 640, 90)) + COPAS_L(-40, 1120, 1244, col="#04080f", seed=7, h=30)
    s += MV(f"{p}e", espectro(f"{p}e", p, 0, 0, 1.0, eyes=True, axe=180, shadow=False))
    rj = ""
    for k, (t, sc, op) in enumerate(((.75, 7, .7), (1.6, 11, .5), (2.6, 16, .3))):
        s += RINGS_SVG(p, 540, 1235, 2, "#dfe9ff", f"rg{k}", 4)
        rj += RINGS_JS(p, 540, 1235, t, 2, .35, 1.8 + k * .4, sc, op, f"rg{k}", sc * .38)
    js = CAMAT(p, 540, 1235, 1.0, 1.15, 540, 1235, 540, 1100) + LLJS(p, d) + PLACE(f"{p}e", 540, 1243, .2) + ESHACHAZOS(f"{p}e", [.15, 1.0, 2.0]) + FLK(f".{p}e-eb", d, .6, 1.0, .12, 8) + rj
    return wrap(p, s, js)
