# =========================================================== ESCENAS 38–39 · la pregunta y la tarjeta de marca
# ---------------------------------------------------------------- 38 · ¿qué llevarías tú en la mano para empezar de nuevo?
def s38():
    p = "s38"; d = DUR[p]
    s = defs(p, "dawn") + sky(p, "dawn") + glowc(p, 540, 1500, 760, "#ffe8a0", .55, 0, "au") + rays(p, 540, 1500, 9, "#fff3c9", .2, 100, 1900)
    s += palma(f"{p}h", 540, 1800, 2.3, 0, "#c98f6a", "#a06a48") + glowc(p, 540, 1500, 130, "#ffe8a0", .55, 1, "eg")
    s += TWINK(p, [(360, 1380, 1.0), (700, 1340, 1.1), (780, 1600, .9), (320, 1620, .8), (540, 1180, 1.0)])
    html, css = TITLE2(p, "¿QUÉ LLEVARÍAS", "EN LA MANO?", 292, 116, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .35, 1.0) + TWJS(p, d) + FLOATBOB(f"{p}h", d, 8, 2.6) + TIN(f"#{p}-t", .2, None)
    js += FT(f".{p}-eg", {"scale": .5, "svgOrigin": "540 1500"}, {"scale": 1.6, "duration": d * .9, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 39 · sígueme para la próxima leyenda (tarjeta de marca: la palma y la luz)
def s39():
    p = "s39"; d = DUR[p]
    s = BG_LLANO(p, 39, 1250, (190, 980, 70), palms=((990, 1.0), (330, .5), (700, .4)), stars_n=90) + glowc(p, 540, 1560, 540, "#ffd27a", .5, 0, "cg")
    s += BADGE(p, 540, 654, .36) + palma(f"{p}h", 540, 1790, 1.5, 0, "#c98f6a", "#a06a48") + glowc(p, 520, 1720, 100, "#ffe8a0", .7, 1, "eg") + estampa(f"{p}e", 520, 1720, .5, 2)
    html = (f'<div id="{p}-top"><span>¿QUÉ LLEVARÍAS EN LA MANO?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 52, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + LLJS(p, d) + FLK(f".{p}-cg", d, .6, 1.0, .14, 39) + PULSE(f".{p}-eg", d, .5, 1.0) + FLOATBOB(f"{p}h", d, 8, 2.8) + FLOATBOB(f"{p}e", d, 8, 2.8)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += FT(f"#{p}e", {"scale": .7, "svgOrigin": "0 0"}, {"scale": 1, "duration": 1.2, "ease": "power2.out"}, .5)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)
