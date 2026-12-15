
# =========================================================== ESCENAS 10-19 · riqueza, pacto, el don que no pudo repartir, señales de su muerte
def DARKBG(p, seed=3, ray=(540, 700), rc="#ffe08a", rop=.12, pal="night"):
    return defs(p, pal) + sky(p) + stars(p, seed, 70, 1000) + rays(p, ray[0], ray[1], 9, rc, rop, 80, 1800)

# ---------------------------------------------------------------- 10 · nadie sabía de dónde venía tanta riqueza (cofre rebosante y signos de interrogación)
def s10():
    p = "s10"; d = DUR[p]
    s = cuarto(p, "#3a2616", "#1c1008", "#0a1430", (120, 520, 200, 290)) + glowc(p, 540, 1450, 540, "#ffcf6e", .5, 1, "gl")
    s += coin_pile(p, 220, 1650, 1.3, 30, 4) + coin_pile(p, 870, 1670, 1.2, 28, 5) + chest(p, 540, 1710, 2.0)
    s += "".join(sparkle(p, x, y, z, "spk") for x, y, z in ((380, 1400, 1.4), (700, 1340, 1.8), (540, 1240, 1.2), (220, 1500, 1.0), (880, 1480, 1.3)))
    html = "".join(f'<div class="{p}-q" style="left:{x}px;top:{y}px">?</div>' for x, y in ((250, 600), (480, 540), (720, 620)))
    css = f'.{p}-q {{ position:absolute; font-family:"Oswald",sans-serif; font-weight:700; font-size:160px; color:#ffcf6e; text-shadow:0 6px 30px rgba(0,0,0,.85); opacity:0; }}'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + PULSE(f".{p}-gl", d, .5, 1.0)
    js += FT(f".{p}-spk", {"opacity": 0, "scale": .2}, {"opacity": 1, "scale": 1.2, "duration": .4, "stagger": .3, "ease": "back.out(2)", "yoyo": True, "repeat": 3}, .2)
    js += FLOATUP(f".{p}-q", T(p, 4, 3, -.3), -240, 0, 2.2, .35, 8, (.6, 1.1))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · se murmuraba que tenía pacto con el diablo (la silueta le susurra al oído)
def s11():
    p = "s11"; d = DUR[p]
    s = BG_LLANO(p, 11, 1240, None) + VEIL("#ff2a1a", .1) + glowc(p, 700, 1000, 560, "#ff3a2a", .45, 1, "rg")
    s += MV("dv", diablo("dv", p, 0, 0, 1.0, 1, None, True, True)) + MV("mq", marquesita("mq", p, 0, 0, 1.0, 1, None, "front", "sad"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + LLJS(p, d) + PULSE(f".{p}-rg", d, .5, 1.1)
    js += MOVE("dv", 700, 680, 0, d, 1560, 1520, 1.5, 1.5, "none") + SWAY("#dv-cape", 1.4, 1.6, "0 -400") + FT("#dv", {"rotation": -2, "svgOrigin": "0 0"}, {"rotation": 4, "duration": d, "ease": "sine.inOut"}, 0)
    js += FT("#dv-eyes", {"opacity": .6}, {"opacity": 1, "duration": .35, "yoyo": True, "repeat": int(d / .35), "ease": "sine.inOut"}, 0)
    js += MOVE("mq", 360, 360, 0, d, 1730, 1730, 1.5, 1.5, "none") + BLINK("mq", [1.2, 2.2]) + PBREATH("mq", d, 4, 1.0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 12 · estaba en varios lugares a la vez (tres Marquesitas)
def s12():
    p = "s12"; d = DUR[p]
    s = BG_LLANO(p, 12, 1200, (870, 560, 88)) + finca(f"{p}f", p, 800, 1290, .62, True)
    s += marquesita("ma", p, 190, 1430, .9, 1, None, "front", "calm") + marquesita("mc", p, 880, 1400, .75, -1, None, "front", "calm") + marquesita("mb", p, 540, 1690, 1.3, 1, None, "front", "calm", glow=.9)
    html, css, tj = NOMBRE(p, "EN VARIOS LUGARES", 300, 100, "#ffcf6e", .1, d - .6)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LLJS(p, d) + tj
    for k, (i, t) in enumerate((("ma", .1), ("mc", .55), ("mb", 1.0))):
        js += FT(f"#{i}-pos", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power2.out"}, t) + BLINK(i, [t + 1.0]) + PBREATH(i, d, 4, 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 13 · y que caminaba sobre las aguas
def s13():
    p = "s13"; d = DUR[p]
    s = CIE(p, 13, (250, 700, 88), 250)
    s += MV("sh", '<ellipse cx="0" cy="8" rx="170" ry="20" fill="#fff6d8" opacity=".3"/><ellipse class="s13-rp" cx="0" cy="8" rx="130" ry="15" fill="none" stroke="#dff0ff" stroke-width="3" opacity=".6"/>')
    s += MV("mq", marquesita("mq", p, 0, 0, 1.0, 1, None, "front", "calm", glow=0)) + glowc(p, 540, 1100, 420, "#ffe9b0", .18, 3, "ag") + fireflies(p, 8, 5, 1100, 1750)
    html, css, tj = NOMBRE(p, "SOBRE LAS AGUAS", 300, 104, "#cfeee0", T(p, 4, 25, -.3), d - .3)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + FOG(p, 120) + SHIM(p) + PAR(p, "far", -16, 16) + FIRE(p, 8) + tj
    js += MOVE("mq", 380, 700, 0, d, 1590, 1590, 1.55, 1.55, "none") + MOVE("sh", 380, 700, 0, d, 1598, 1598, 1.55, 1.55, "none") + STEP("mq", 0, d, .85, 8, ("aL", "aR"), 7)
    js += FT(".s13-rp", {"scaleX": .7, "opacity": .7, "svgOrigin": "0 8"}, {"scaleX": 1.5, "opacity": 0, "duration": .9, "ease": "power1.out", "repeat": int(d / .9)}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · pero hubo un poder que no pudo repartir (reparte monedas y no puede soltar la luz)
def s14():
    p = "s14"; d = DUR[p]
    s = DARKBG(p, 14, (540, 700)) + glowc(p, 540, 700, 300, "#ffd27a", .9, 1, "orb") + '<circle cx="540" cy="700" r="54" fill="#fff6c0"/>'
    s += "".join(f'<g class="{p}-mn">{moneda(x, 1530, 1.2)}</g>' for x in (230, 270, 310, 780, 820, 860, 250, 840))
    s += MV("mq", marquesita("mq", p, 0, 0, 1.0, 1, None, "front", "sad"))
    html, css, tj = NOMBRE(p, "NO PUDO REPARTIR", 300, 100, "#ffcf6e", T(p, 5, 4, -.2), d - .6)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + PULSE(f".{p}-orb", d, .55, 1.0) + tj
    js += MOVE("mq", 540, 540, 0, d, 1730, 1730, 1.5, 1.5, "none") + ARMS("mq", 60, -60) + BLINK("mq", [1.3]) + PBREATH("mq", d, 4, 1.0)
    js += FT(f".{p}-mn", {"y": 0, "opacity": 1}, {"y": 300, "opacity": 0, "duration": 1.3, "stagger": .22, "ease": "power1.in", "repeat": 1, "immediateRender": False}, .3)
    js += FT(f".{p}-rays", {"rotation": -4, "svgOrigin": "540 700"}, {"rotation": 4, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 15 · el de la vida eterna (el reloj de arena brilla)
def s15():
    p = "s15"; d = DUR[p]
    s = DARKBG(p, 15, (540, 1100), "#ffe08a", .1) + reloj_arena("rl", p, 540, 1560, 2.1) + fireflies(p, 10, 15, 700, 1500)
    html, css, tj = NOMBRE(p, "LA VIDA ETERNA", 300, 112, "#ffcf6e", .12)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FIRE(p, 10) + tj + PULSE("#rl-gl", d, .55, .9)
    js += FT("#rl-top", {"scaleY": 1, "svgOrigin": "0 -176"}, {"scaleY": .55, "duration": d, "ease": "none"}, 0) + FT("#rl-bot", {"scaleY": .25, "svgOrigin": "0 -26"}, {"scaleY": .8, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 16 · cuando sintió cerca su muerte (la vela se apaga y el reloj casi vacío)
def s16():
    p = "s16"; d = DUR[p]
    s = cuarto(p, "#2e1e22", "#160c10", "#0a1430", (780, 480, 220, 300)) + moon(p, 890, 600, 60, 2.2)
    s += mesita_vela("cv", p, 870, 1790, 1.1) + reloj_arena("rl", p, 200, 1780, .8, level=.12) + MV("mq", marquesita("mq", p, 0, 0, 1.0, 1, None, "front", "sad"))
    s += f'<rect id="{p}-dk" width="1080" height="1920" fill="#000" opacity="0"/>'
    tm = T(p, 6, 4, .0)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -12) + MOVE("mq", 520, 500, 0, d, 1810, 1810, 1.6, 1.6, "none") + BLINK("mq", [.8]) + PBREATH("mq", d, 3, 1.4) + FT("#mq", {"rotation": -1.5, "svgOrigin": "0 0"}, {"rotation": 2.5, "duration": d, "ease": "sine.inOut"}, 0)
    js += FLK("#cv-fl", tm, .6, 1.0, .1, 3) + TO("#cv-fl", {"opacity": 0, "duration": .2}, round(tm, 3)) + TO("#cv-lg", {"opacity": 0, "duration": .3}, round(tm, 3)) + TO(f"#{p}-dk", {"opacity": .55, "duration": .9, "ease": "power1.in"}, round(tm, 3))
    js += FT("#rl-top", {"scaleY": 1, "svgOrigin": "0 -176"}, {"scaleY": .3, "duration": d, "ease": "none"}, 0) + FT("#rl-bot", {"scaleY": .8, "svgOrigin": "0 -26"}, {"scaleY": 1, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · el cielo dio señales (cometa y luna roja)
def s17():
    p = "s17"; d = DUR[p]
    s = BG_LLANO(p, 17, 1240, None, stars_n=140) + moon(p, 290, 640, 96) + '<circle cx="290" cy="640" r="96" fill="#d8381a" opacity=".62"/>' + VEIL("#ff2a1a", .08)
    s += MV("cm", cometa(p, 0, 0, 1.0, 152)) + birds(p, 9, 21, 900, 1.6, "#0a0a14", "fl", 90)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + LLJS(p, d) + MOVE("cm", 1250, 250, 0, d + .3, 180, 820, 1.1, .8, "power1.in")
    js += FLOCK(p, .2, d + .4, 9, "fl", -500, 1500, 30, .18) + FT(f"#{p}-moon", {"scale": 1, "svgOrigin": "290 640"}, {"scale": 1.12, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · la tierra tembló (grietas, la casa sacudida)
def s18():
    p = "s18"; d = DUR[p]
    s = BG_LLANO(p, 18, 1140, (870, 560, 90)) + f'<g id="{p}-hw">' + finca(f"{p}f", p, 540, 1330, 1.35, True) + '</g>'
    s += cow("cw1", p, 190, 1580, .8, 1, "#f3eee4", "#2b2622", "night") + cow("cw2", p, 900, 1640, .9, -1, "#7a4a2e", "#2e1c10", "night")
    cr = ""
    for k, pts in enumerate(("540 1400 500 1480 540 1560 470 1650 520 1740 450 1840 400 1930", "540 1400 590 1480 560 1570 640 1650 600 1750 690 1850 720 1930", "520 1560 380 1580 300 1640 210 1650", "560 1580 700 1590 800 1650 900 1660")):
        cr += f'<polyline points="{pts}" stroke="#ff9a3a" stroke-opacity=".35" stroke-width="26" fill="none" stroke-linejoin="round"/><polyline points="{pts}" stroke="#ffd27a" stroke-width="9" fill="none" stroke-linejoin="round"/>'
    s += f'<g class="{p}-crk">{cr}</g>'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LLJS(p, d) + FT(f".{p}-crk", {"scaleY": 0, "opacity": 0, "svgOrigin": "540 1400"}, {"scaleY": 1, "opacity": 1, "duration": .5, "ease": "power2.out"}, .15)
    for t in (.1, .65, 1.15): js += SHAKE(p, t, 16, 8, .05)
    js += FT(f"#{p}-hw", {"x": -9}, {"x": 9, "duration": .06, "yoyo": True, "repeat": 20, "ease": "sine.inOut"}, .1)
    js += FT("#cw1-pos", {"y": 1580}, {"y": 1560, "duration": .12, "yoyo": True, "repeat": 6, "ease": "power1.out"}, .2) + FT("#cw2", {"y": 0}, {"y": -16, "duration": .12, "yoyo": True, "repeat": 6, "ease": "power1.out"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · y en La Sierpe todos tuvieron malos sueños (hamacas y pesadillas)
def s19():
    p = "s19"; d = DUR[p]
    s = cuarto(p, "#2a1a22", "#150c10", "#4a0a16", (110, 560, 220, 300)) + VEIL("#ff2a3a", .07)
    s += hamaca("h1", p, 300, 1520, .85, True) + hamaca("h2", p, 800, 1730, 1.0, True)
    s += pesadilla(p, 300, 1130, 1.15, "pd") + pesadilla(p, 800, 1210, 1.4, "pd") + pesadilla(p, 560, 780, 1.7, "pd")
    s += zzz(430, 1360, 1.0, f"{p}-zz") + zzz(930, 1520, 1.1, f"{p}-zz")
    html, css, tj = NOMBRE(p, "MALOS SUEÑOS", 300, 112, "#ff8a7a", T(p, 6, 17, -.2), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + tj
    js += FT(f".{p}-pd", {"y": 0, "rotation": -4, "svgOrigin": "0 0"}, {"y": -26, "rotation": 4, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": 3, "stagger": .25}, 0)
    js += FT(f".{p}-pd", {"scale": .9}, {"scale": 1.08, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 3, "stagger": .2, "immediateRender": False}, 0)
    js += FT("#h1-sw", {"rotation": -2, "transformOrigin": "50% 0%"}, {"rotation": 2, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + FT("#h2-sw", {"rotation": 2, "transformOrigin": "50% 0%"}, {"rotation": -2, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT(f".{p}-zz", {"y": 0, "opacity": 0}, {"y": -60, "opacity": .9, "duration": 1.2, "ease": "sine.out", "stagger": .3, "repeat": 2}, 0)
    return wrap(p, s, js, html, css)
