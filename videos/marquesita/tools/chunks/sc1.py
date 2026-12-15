
# =========================================================== ESCENAS 1-9 · gancho, La Mojana, la Marquesita, comején y novillos, palomas
COWC = [("#f3eee4", "#2b2622"), ("#c9a074", "#5a3a20"), ("#7a4a2e", "#2e1c10"), ("#d8d0c0", "#6a4a2e"), ("#3a2a20", "#1a120c")]

def CIE(p, seed, moon=(840, 690, 88), mx=840, **kw):
    return BG_CIENAGA(p, moon, 1000, seed, mx=mx, **kw)

# ---------------------------------------------------------------- 1 · gancho: una ciénaga entera nació de un pacto (el agua se tiñe de rojo en el centro)
def s01():
    p = "s01"; d = DUR[p]
    s = CIE(p, 11)
    s += glowc(p, 540, 1390, 300, "#ff3a2a", .0, 1, "rg") + RINGS_SVG(p, 540, 1390, 3, "#ff7a5a", "ring", 4) + fireflies(p, 8, 5, 1100, 1750)
    html, css = TITLE2(p, "UNA CIÉNAGA", "NACIÓ DE UN PACTO", 292, 100, "#f6f1de", "#ff7a5a")
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -26) + FOG(p, 120) + SHIM(p) + PAR(p, "far", -16, 16) + FIRE(p, 8) + TIN(f"#{p}-t", .3, d - .6)
    js += FT(f".{p}-rg", {"opacity": 0}, {"opacity": .9, "duration": 1.3, "ease": "sine.inOut"}, T(p, 0, 7, -.4))
    js += RINGS_JS(p, 540, 1390, T(p, 0, 8, -.1), 3, .5, 2.2, 7, .65, "ring", 2.2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · …con el diablo (la silueta sube del agua)
def s02():
    p = "s02"; d = DUR[p]
    s = CIE(p, 12) + glowc(p, 540, 1380, 460, "#ff3a2a", .5, 1, "rg") + CLIPR(f"{p}-cl", 0, 1510)
    s += f'<g clip-path="url(#{p}-cl)">' + MV("dv", diablo("dv", p, 0, 0, 1.0, 1, None, True, False)) + '</g>'
    s += RINGS_SVG(p, 540, 1510, 3, "#ff7a5a", "ring", 4) + fireflies(p, 6, 6, 1100, 1750)
    html, css, tj = NOMBRE(p, "CON EL DIABLO", 300, 104, "#ff7a5a", .12, d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -22) + FOG(p, 100) + SHIM(p) + FIRE(p, 6) + tj
    js += MOVE("dv", 540, 540, 0, 1.0, 1900, 1520, 1.3, 1.3, "power2.out") + SWAY("#dv-cape", 1.2, d, "0 -400")
    js += FT("#dv-eyes", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power2.out"}, .75) + FT(f".{p}-rg", {"opacity": .3}, {"opacity": .75, "duration": .8, "yoyo": True, "repeat": 2, "ease": "sine.inOut"}, 0)
    js += RINGS_JS(p, 540, 1510, .35, 3, .4, 1.8, 7, .65, "ring", 2.2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · en La Mojana, al norte de Colombia (mapa con alfiler)
def s03():
    p = "s03"; d = DUR[p]
    m, (px, py) = mapa_col(p, 540, 920, 40)
    s = defs(p) + sky(p) + stars(p, 5, 70, 1200) + fog(p, [1300, 1500], .12, "#6fcfc0") + m
    html, css, tj = NOMBRE(p, "LA MOJANA", 300, 132, "#ffcf6e", .25, d - .6)
    js = CAM(p, 1.0, 1.42, 0, 120, 0, 270, "power1.inOut") + FOG(p, 100) + tj
    js += FT(f".{p}-mp", {"opacity": 0, "scale": .94, "svgOrigin": "540 920"}, {"opacity": 1, "scale": 1, "duration": .8, "ease": "power2.out"}, 0)
    js += FT(f".{p}-pin", {"opacity": 0, "scale": .2, "svgOrigin": f"{px:.0f} {py:.0f}"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "back.out(2)"}, .55)
    js += RINGS_JS(p, round(px), round(py), .7, 3, .5, 1.7, 4, .85, "pr")
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · …la Marquesita de La Sierpe (aparece ante su hacienda)
def s04():
    p = "s04"; d = DUR[p]
    s = BG_LLANO(p, 4, 1240, (180, 760, 86)) + finca(f"{p}f", p, 790, 1330, .8, True)
    s += glowc(p, 540, 1330, 420, "#ffd27a", .32, 2, "gh") + MV("mq", marquesita("mq", p, 0, 0, 1.0, 1, None, "front", "calm"))
    html, css = TITLE2(p, "LA MARQUESITA", "DE LA SIERPE", 292, 108, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LLJS(p, d) + TIN(f"#{p}-t", .15, d - .4)
    js += MOVE("mq", 540, 540, 0, 1.1, 1790, 1700, 1.65, 1.65, "power2.out") + BLINK("mq", [1.1]) + PBREATH("mq", d, 4, 1.0)
    js += FT(f".{p}-gh", {"opacity": .2}, {"opacity": .5, "duration": 1.2, "yoyo": True, "repeat": 1, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · una mujer rubia, que nunca se casó (sola ante el arco que da a la llanura)
def s05():
    p = "s05"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 9, 70, 800) + moon(p, 640, 880, 110)
    s += f'<g class="{p}-far">' + hills(p, 1280, "#07101c", 5, 22) + "".join(palma_moriche(p, x, 1288, sc_, "#06101a", "#2a4a66", "mor", 520, 5 + k, 8) for k, (x, sc_) in enumerate(((250, .7), (820, .85)))) + '</g>'
    s += f'<rect y="1272" width="1080" height="650" fill="#0a1522"/>' + pasto(p, 1330, 3, 16, "#0a1824", "#2a4a66", 40, 100, "gr")
    s += (f'<path fill-rule="evenodd" d="M-20 -20 H1100 V1940 H-20Z M170 1620 V860 Q170 600 540 600 Q910 600 910 860 V1620Z" fill="#2c1e22"/>'
          f'<path d="M170 1620 V860 Q170 600 540 600 Q910 600 910 860 V1620" stroke="#5a3a34" stroke-width="16" fill="none"/><rect x="120" y="1620" width="840" height="320" fill="#1c1216"/><rect x="120" y="1610" width="840" height="18" fill="#4a3228"/>')
    s += mesita_vela("cv", p, 870, 1800, .9) + MV("mq", marquesita("mq", p, 0, 0, 1.0, 1, None, "front", "sad"))
    html, css, tj = NOMBRE(p, "NUNCA SE CASÓ", 300, 108, "#ffcf6e", .9)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FT(f".{p}-far", {"x": -14}, {"x": 14, "duration": d, "ease": "none"}, 0) + SWAY(f".{p}-gr", 1.5, d, "540 1900") + tj
    js += MOVE("mq", 420, 470, 0, d, 1830, 1830, 1.7, 1.7, "none") + BLINK("mq", [1.3]) + PBREATH("mq", d, 4, 1.0) + FLK("#cv-fl", d + .5, .6, 1.0, .1, 3)
    js += FT("#mq-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 4, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · con más ganado del que nadie podía contar (el hato cubre la llanura)
def s06():
    p = "s06"; d = DUR[p]
    s = BG_LLANO(p, 6, 1130, (200, 640, 90), palms=((960, .8), (700, .45)))
    r = R(6); js_cows = ""; rows = ((1150, .26, 10), (1235, .4, 8), (1380, .62, 6), (1590, 1.0, 4))
    n = 0
    for (y, sc_, cnt) in rows:
        for k in range(cnt):
            x = 60 + k * (1000 / cnt) + r.randint(-30, 30) + (y % 40); c = COWC[(n + k) % 5]; fl = 1 if (n + k) % 3 else -1
            s += cow(f"c{n}", p, x, y + r.randint(-8, 8), sc_, fl, c[0], c[1], "night"); js_cows += COW(f"c{n}", d, (n % 5) * .3); n += 1
    html, css, tj = NOMBRE(p, "NADIE PODÍA CONTAR", 300, 100, "#ffcf6e", T(p, 2, 12, -.5), d - .2)
    js = CAM(p, 1.0, 1.1, 0, -14, 0, -18) + LLJS(p, d) + js_cows + tj
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · con una patada…  (la bota golpea el termitero)
def s07():
    p = "s07"; d = DUR[p]
    s = BG_LLANO(p, 7, 1180, (860, 620, 92)) + termitero("tm", p, 740, 1590, 1.3)
    s += "".join(comejenes(p, 740, 1400, 12, 7 + k, f"cj{k}", 120, 1.7) for k in range(3)) + nube_p(p, 700, 1380, 7, 5, "#8a6a44", "dp", 60, 120, 150) + bota("bt", 100, 1040, 1.12)
    tk = T(p, 3, 4, .05)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LLJS(p, d)
    js += FT("#bt", {"rotation": 28, "svgOrigin": "0 0"}, {"rotation": 34, "duration": tk - .35, "ease": "sine.out"}, 0) + TO("#bt", {"rotation": -66, "svgOrigin": "0 0", "duration": .24, "ease": "power3.in"}, round(tk - .24, 3))
    js += TO("#bt", {"rotation": -50, "svgOrigin": "0 0", "duration": .5, "ease": "power2.out"}, round(tk + .02, 3))
    js += SHAKE(p, tk, 18, 8, .045) + FT("#tm", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 4, "duration": .08, "yoyo": True, "repeat": 5, "ease": "sine.inOut", "immediateRender": False}, round(tk, 3))
    js += FT(f".{p}-dp", {"scale": .2, "opacity": 0, "svgOrigin": "0 0"}, {"scale": 1.3, "opacity": .7, "duration": .5, "ease": "power2.out", "stagger": .03, "immediateRender": False}, round(tk, 3))
    js += TO(f".{p}-dp", {"opacity": 0, "duration": .6, "stagger": .03}, round(tk + .45, 3))
    for k, (dx, dy) in enumerate(((-130, -330), (60, -420), (240, -300))):
        js += FT(f".{p}-cj{k}", {"opacity": 0, "x": 0, "y": 0}, {"opacity": 1, "x": dx, "y": dy, "duration": .9, "ease": "power2.out", "stagger": .03, "immediateRender": False}, round(tk + .02, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · …un comején en novillo (el enjambre se arremolina y de él sale un novillo)
def s08():
    p = "s08"; d = DUR[p]
    s = BG_LLANO(p, 8, 1180, (860, 620, 92)) + nube_p(p, 540, 1500, 7, 8, "#8a6a44", "dp", 60, 120, 170)
    s += MV("nv", cow("nv", p, 0, 0, 1.0, 1, "#7a4a2e", "#2e1c10", "night")) + f'<g class="{p}-sw">' + comejenes(p, 540, 1420, 40, 18, "cj", 210, 1.9) + '</g>'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d)
    js += FT(f".{p}-cj", {"opacity": 0}, {"opacity": 1, "duration": .15, "stagger": .015}, 0) + FT(f".{p}-sw", {"rotation": 0, "svgOrigin": "540 1420"}, {"rotation": 240, "duration": 1.3, "ease": "power1.inOut"}, 0)
    js += FT(f".{p}-sw", {"scale": 1}, {"scale": .5, "duration": 1.3, "ease": "power1.in", "svgOrigin": "540 1420", "immediateRender": False}, 0) + TO(f".{p}-cj", {"opacity": 0, "duration": .4, "stagger": .01}, .9)
    js += MOVE("nv", 540, 540, .6, 1.2, 1600, 1600, .3, 1.45, "back.out(1.5)") + FT("#nv-mv", {"opacity": 0}, {"opacity": 1, "duration": .2}, .6) + COW("nv", d, .9)
    js += FT(f".{p}-dp", {"scale": .2, "opacity": 0, "svgOrigin": "0 0"}, {"scale": 1.2, "opacity": .55, "duration": .7, "ease": "power2.out", "stagger": .04, "immediateRender": False}, .55) + TO(f".{p}-dp", {"opacity": 0, "duration": .6}, 1.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · y que sus palomas oscurecían el cielo
def s09():
    p = "s09"; d = DUR[p]
    s = BG_LLANO(p, 9, 1240, (880, 560, 96))
    flocks = ((18, "fa", 300, 2.6, -700), (18, "fb", 520, 3.0, -900), (18, "fc", 200, 2.2, -500), (18, "fd", 700, 3.2, -1100), (18, "fe", 420, 2.4, -300), (18, "fg", 640, 2.8, -1300))
    s += "".join(birds(p, n, 30 + k, y, sc_, "#f4f1e6", cls, 120) for k, (n, cls, y, sc_, _) in enumerate(flocks))
    s += f'<rect class="{p}-dk" width="1080" height="1920" fill="#000" opacity="0"/>' + MV("mq", marquesita("mq", p, 0, 0, 1.0, 1, "night", "back"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -12) + LLJS(p, d)
    for k, (n, cls, y, sc_, x0) in enumerate(flocks): js += FLOCK(p, k * .12, d + .6, n, cls, x0, 1500, 28 + 6 * k, .18)
    js += FT(f".{p}-dk", {"opacity": 0}, {"opacity": .62, "duration": d, "ease": "power1.in"}, 0) + MOVE("mq", 230, 230, 0, d, 1800, 1800, 1.4, 1.4, "none") + ARMS("mq", 125, -125) + PBREATH("mq", d, 4, 1.0)
    return wrap(p, s, js)
