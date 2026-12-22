# =========================================================== ESCENAS 38–49 · el vecino, la cara entre los bultos, el amanecer y el cierre
def MARCO(op=1.0):
    """el marco y los barrotes de su ventana en primer plano (miramos por sus ojos)"""
    return (f'<g opacity="{op}"><path fill-rule="evenodd" d="M-20 -20 L1100 -20 L1100 1940 L-20 1940Z M70 110 L70 1800 L1010 1800 L1010 110Z" fill="#1a100a"/><path d="M70 110 L1010 110 L1010 1800 L70 1800Z" fill="none" stroke="#4a3020" stroke-width="12"/>'
            + "".join(f'<rect x="{x}" y="100" width="17" height="1710" fill="#0e0805"/><rect x="{x + 3}" y="100" width="4" height="1710" fill="#7a5a3a" opacity=".45"/>' for x in (218, 376, 690, 848)) + '<rect x="60" y="640" width="960" height="20" fill="#0e0805"/><rect x="60" y="1560" width="960" height="20" fill="#0e0805"/></g>')

# ---------------------------------------------------------------- 38 · estaba frente a la casa del… (por la reja: el Carretón en la acera de enfrente)
def s38():
    p = "s38"; d = DUR[p]
    s = CALLE_F(p, "amber", 38, 1360, [dict(x=-60, w=620, v=0, plan="PV", lit=(0,), closed=.5), dict(x=560, w=620, v=2, plan="VP")], (850, 420, 50), h=560) + MV(f"{p}c", carreton(f"{p}c", p)) + NIEBLAS(p, 4, 38, 1480, 1700, .3, "#c8d08a", (240, 380)) + MARCO()
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + CALLEJS(p, d) + NIEBLASJS(p, d, amp=70) + PLACE(f"{p}c", 420, 1560, .95) + STRAPS(f"{p}c", d, 10, .7) + GWFLK(p, d, .28, .5) + FT(f"#{p}c-lm", {"rotation": -9, "svgOrigin": "0 0"}, {"rotation": 9, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · …vecino enfermo
def s39():
    p = "s39"; d = DUR[p]
    s = ALCOBA(p, wall=("#4a3626", "#22150d"), wx=700, wy=1400, ww=340, wh=340, cross=False, k=70) + cama(f"{p}b", p, 520, 1800, 1.5, "vecino", "#6a4a5a", "#d8ccb4") + f'<g transform="translate(262,1424) rotate(-10)"><rect x="-60" y="-24" width="120" height="44" rx="14" fill="#e6eef0"/><path d="M-46 -4 L46 -6" stroke="#000" stroke-opacity=".14" stroke-width="5"/></g>'
    s += "".join(f'<ellipse class="{p}-sw" cx="{x}" cy="{y}" rx="7" ry="10" fill="#cfe6f2" opacity=".9"/>' for x, y in ((330, 1470), (214, 1500), (340, 1512))) + candela(f"{p}v", p, 930, 1700, 1.3) + '<rect x="850" y="1700" width="170" height="24" rx="5" fill="#3a2617"/><path d="M870 1720 L860 1830 M1000 1720 L1010 1830" stroke="#2c1c11" stroke-width="18" stroke-linecap="round"/>'
    js = CAM(p, 1.0, 1.1, 0, 14, 0, -10) + ALCJS(p, d, .5, .95) + CFLICK(f"{p}v", d) + FT(f"#{p}b-cov", {"scaleY": 1, "transformOrigin": "50% 100%"}, {"scaleY": 1.06, "duration": .32, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + FT(f"#{p}b-head", {"rotation": -3, "svgOrigin": "-168 -180"}, {"rotation": 4, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + FT(f".{p}-sw", {"y": 0, "opacity": .9}, {"y": 26, "opacity": 0, "duration": .8, "stagger": .2, "ease": "power1.in"}, .2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 40 · el hombre respiró, tranquilo
def s40():
    p = "s40"; d = DUR[p]; ts = T(p, 13, 10, .05)
    s, jv = VENTANA_FUERA(p, f"{p}e", "calm")
    s += SOPLO(p, 590, 1318, "#fdf6e4", "so", 3, 1, .75) + scrim(p, 740, 1130, .4, "#1a0e06")
    html, css, jn = ETI(p, "NO ERA POR ÉL", 292, 136, "#ffd27a", T(p, 13, 11, -.2), d - .5)
    js = CAM(p, 1.04, 1.14, 0, 0, 0, -10) + jv + jn + FT(f"#{p}e-body", {"y": 0}, {"y": -8, "duration": .45, "ease": "sine.out"}, round(ts - .45, 3)) + TO(f"#{p}e-body", {"y": 9, "duration": .7, "ease": "sine.inOut"}, ts) + SOPLOJS(p, ts) + BLINK(f"{p}e", [.3, ts + .1, ts + .9]) + FT(f"#{p}e-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 5, "duration": .6, "ease": "sine.inOut"}, ts)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 41 · entonces, entre los cuerpos… (algo se mueve en la carga)
def s41():
    p = "s41"; d = DUR[p]
    s = CALLE_F(p, "amber", 41, 1240, [dict(x=-60, w=620, v=0, plan="VP"), dict(x=560, w=620, v=2, plan="PV")], None, h=600) + DARK(.34, "#0c0703") + MV(f"{p}c", carreton(f"{p}c", p, shafts=False)) + f'<g id="{p}-x">' + MV(f"{p}b", bulto(0, 0, 1.0, 0, 2)) + '</g>' + scrim(p, 740, 1090, .4, "#120a05")
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -10) + CALLEJS(p, d) + PLACE(f"{p}c", 500, 2060, 1.9) + GWFLK(p, d, .28, .5) + FT(f"#{p}c-lm", {"rotation": -7, "svgOrigin": "0 0"}, {"rotation": 7, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + PLACE(f"{p}b", 470, 1180, 1.95)
    t = T(p, 14, 1); js += FT(f"#{p}-x", {"rotation": 0, "svgOrigin": "700 1200"}, {"rotation": 3, "duration": .16, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, t) + TO(f"#{p}-x", {"rotation": 9, "duration": .7, "ease": "power2.inOut"}, t + .72)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · alguien levantó la cara
def _BULTOS(p, base=0): return "".join(bulto(x, y + base, sc, ro, c) for x, y, sc, ro, c in ((150, 1660, 2.2, -5, 5), (930, 1650, 2.2, 6, 4), (560, 1740, 2.4, 2, 1), (60, 1850, 2.3, 4, 3), (1000, 1860, 2.3, -4, 0)))
def s42():
    p = "s42"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + stars(p, 42, 50, 700) + glowc(p, 540, 1300, 900, ENF, .62, 2, "gf") + '<rect x="-20" y="1440" width="1120" height="500" fill="#17100a"/>' + "".join(bulto(x, y, sc, ro, c) for x, y, sc, ro, c in ((200, 1440, 2.1, 5, 0), (900, 1430, 2.1, -6, 2)))
    s += f'<g id="{p}-up">' + cara_manta(f"{p}f", p, 540, 1350, 1.95) + '</g>' + _BULTOS(p) + scrim(p, 740, 1080, .4, "#0c0a04")
    to = T(p, 14, 7, .1)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + FLK(f".{p}-gf", d, .42, .7, .14, 5) + FT(f"#{p}-up", {"y": 430}, {"y": 0, "duration": 1.15, "ease": "power2.out"}, .05) + FT(f"#{p}f-hd", {"rotation": 14, "svgOrigin": "0 160"}, {"rotation": 0, "duration": 1.15, "ease": "power2.out"}, .05) + FT(f"#{p}f-lid", {"opacity": 1}, {"opacity": 0, "duration": .12, "ease": "none"}, to) + FT(f".{p}-ey", {"opacity": 0}, {"opacity": .55, "duration": .3}, to) + FT(f"#{p}f-pu", {"x": -7}, {"x": -7, "duration": .1}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · y lo miró a él (los ojos)
def s43():
    p = "s43"; d = DUR[p]
    s = defs(p, "amber") + '<rect width="1080" height="1920" fill="#14110a"/>' + glowc(p, 540, 1300, 1000, ENF, .4, 2, "gf") + cara_manta(f"{p}f", p, 540, 1420, 5.0) + scrim(p, 700, 1120, .62, "#0c0a04")
    t = T(p, 14, 10, -.1)
    html, css, jn = ETI(p, "A ÉL", 292, 220, ENF, T(p, 14, 11, .05), d - .45)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -30) + jn + FLK(f".{p}-gf", d, .26, .46, .12, 5) + FLK(f".{p}-ey", d, .4, .7, .12, 3) + FT(f"#{p}f-pu", {"x": -8, "y": 2}, {"x": 0, "y": 0, "duration": .22, "ease": "power4.inOut"}, t) + FT(f"#{p}f-lid", {"opacity": 0}, {"opacity": 0, "duration": .1}, 0) + FT(f"#{p}f-hd", {"rotation": -4, "svgOrigin": "0 100"}, {"rotation": 0, "duration": .3, "ease": "power3.out"}, t) + SHAKE(p, t + .16, 7, 5, .05)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 44 · al amanecer, el vecino despertó sin fiebre
def s44():
    p = "s44"; d = DUR[p]
    s = ALCOBA(p, wall=("#e0c49a", "#b8946a"), wx=740, wy=1330, ww=400, wh=520, cross=False, slits=False, light="#ffe9b0", floor="#8a6240", view=f'<rect x="500" y="780" width="480" height="560" fill="#ffd9a0"/><circle cx="800" cy="1010" r="70" fill="#fff6d8"/><path d="M500 1230 Q640 1170 760 1220 Q880 1180 980 1240 L980 1340 L500 1340Z" fill="#7a9a7a"/>', closed=1.0)
    s = s.replace('fill="#0f0b09"', 'fill="#6a4630"') + f'<path class="{p}-sol" d="M560 830 L930 830 L520 1920 L-160 1920Z" fill="#fff2c0" opacity=".28"/>' + cama_vacia(f"{p}b", p, 360, 1760, 1.35, who="otro", cover="#6a4a5a", sheet="#f2e8d2") + MV(f"{p}e", VEC(f"{p}e", p, 0, 0, 1.0, "front", "laugh")) + scrim(p, 740, 1130, .55, "#2a1a0e")
    html, css, jn = ETI(p, "SIN FIEBRE", 292, 160, "#fff6e0", T(p, 15, 5, -.05), d - .5)
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + jn + PSOPEN(p, 0, .5, .6, .12, "power2.out") + FLK(f".{p}-sol", d, .22, .34, .3, 4) + FLK(f".{p}-wg", d, .2, .3, .3, 5) + MOVE(f"{p}e", 560, 560, .2, 1.1, 1960, 1840, 1.7, 1.7, "back.out(1.2)")
    js += FT(f"#{p}e-aL", {"rotation": 10, "svgOrigin": "0 0"}, {"rotation": 150, "duration": .7, "ease": "power2.out"}, .7) + FT(f"#{p}e-aR", {"rotation": -10, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .7, "ease": "power2.out"}, .7) + TO(f"#{p}e-aL", {"rotation": 24, "duration": .5, "ease": "sine.inOut"}, 1.9) + TO(f"#{p}e-aR", {"rotation": -24, "duration": .5, "ease": "sine.inOut"}, 1.9)
    return wrap(p, s, js, html, css.replace("text-shadow:0 6px 30px rgba(0,0,0,.85)", "text-shadow:0 4px 14px rgba(40,22,8,.95), 0 6px 30px rgba(0,0,0,.85)"))

# ---------------------------------------------------------------- 45 · y en la casa de enfrente…
def s45():
    p = "s45"; d = DUR[p]
    s = CALLE_F(p, "alba", 45, 1470, [dict(x=-80, w=520, v=2, plan="P"), dict(x=440, w=640, v=1, plan="V", closed=.14, inner=cortina(p, 615, 860, 190, 400), wh=440, ww=300)], None, (190, 640, 66), h=640)
    s += scrim(p, 740, 1130, .5, "#241810") + MV(f"{p}e", VEC(f"{p}e", p, 0, 0, 1.0, "back", "calm"))
    js = CAM(p, 1.0, 1.14, 0, -36, 0, -10) + CALLEJS(p, d, fogs=False) + CORTJS(p, d) + MOVE(f"{p}e", 180, 250, 0, .8, 1880, 1880, 1.7, 1.7, "power1.out") + LEGS(f"{p}e", .8, .5, 10) + FT(f"#{p}e-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 6, "duration": .4, "ease": "sine.inOut"}, .7)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 46 · la ventana seguía abierta (y un pañuelo rojo en la reja)
def s46():
    p = "s46"; d = DUR[p]
    wall, zoc, frame, roof, tile, door, leaf, iron = CAS["alba"][1]
    s = defs(p, "dawn") + f'<rect width="1080" height="1920" fill="{wall}"/><rect y="1760" width="1080" height="180" fill="{zoc}"/><path d="M-30 150 L1110 150 L1110 -20 L-30 -20Z" fill="{roof}"/>' + "".join(f'<path d="M{x} -20 L{x} 150" stroke="{tile}" stroke-width="22" stroke-linecap="round" opacity=".8"/>' for x in range(6, 1090, 48)) + '<rect y="148" width="1080" height="34" fill="#000" opacity=".25"/>'
    inn = '<rect x="250" y="700" width="580" height="960" fill="#17100c"/><rect x="250" y="700" width="580" height="960" fill="#3a2a20" opacity=".5"/>' + f'<g transform="translate(610,1650) rotate(-78)"><path d="M-60 0 L-60 -250 M60 0 L60 -130 M-60 -130 L60 -130 M-60 -240 L-60 -130" stroke="#6a4a30" stroke-width="24" stroke-linecap="round"/><path d="M-60 -170 L-60 -230" stroke="#8a6440" stroke-width="34"/></g>' + candela(f"{p}v", p, 700, 1650, 1.5, lit=False) + cortina(p, 268, 690, 300, 760, "cu") + cortina(p, 812, 690, 190, 800, "cv", flip=-1)
    s += reja(f"{p}w", 540, 1660, 560, 960, 0, "#ffb347", inn, frame, iron, .1, 5, leaf)
    s += f'<g transform="translate(633,1290)"><g class="{p}-pn"><path d="M-16 -10 L16 -10 L118 74 Q70 92 52 150 Q20 96 -6 82Z" fill="#a8322a"/><path d="M-16 -10 L16 -10 L118 74 Q60 60 -6 82Z" fill="#000" opacity=".14"/><path d="M8 20 Q30 60 52 130" stroke="#000" stroke-opacity=".2" stroke-width="4" fill="none"/><ellipse cx="0" cy="-8" rx="24" ry="17" fill="#8a241e"/></g></g>' + f'<path class="{p}-sol" d="M-40 300 L420 -20 L1120 1100 L700 1920 L300 1920Z" fill="#fff2c0" opacity=".12"/>' + scrim(p, 650, 1220, .5, "#1c120a")
    html, css, jn = ETI(p, "ABIERTA", 292, 190, "#fff1d8", T(p, 15, 16, -.1), d - .5)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + jn + CORTJS(p, d, "cu", -4, 12, .9) + CORTJS(p, d, "cv", -3, 9, 1.05) + FT(f".{p}-pn", {"rotation": -16, "skewX": -5, "svgOrigin": "0 0"}, {"rotation": 12, "skewX": 9, "duration": .62, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + FLK(f".{p}-sol", d, .08, .16, .3, 4) + FT(f"#{p}v-sm", {"opacity": .5, "y": 0}, {"opacity": 0, "y": -50, "duration": 1.6, "ease": "power1.out"}, .1)
    return wrap(p, s, js, html, css.replace("text-shadow:0 6px 30px rgba(0,0,0,.85)", "text-shadow:0 4px 14px rgba(40,22,8,.95), 0 6px 30px rgba(0,0,0,.85)"))

# ---------------------------------------------------------------- 47 · y tú… si se detiene en tu calle
def s47():
    p = "s47"; d = DUR[p]
    s = CALLE_P(p, 47, (), "madrug") + MV(f"{p}c", carreton_f(f"{p}c", p)) + NIEBLAS(p, 6, 47, 1240, 1800, .34, "#c8d49a", (260, 440))
    html, css, jn = ETI(p, "¿Y TÚ?", 292, 210, "#f6f1de", .28, 1.5)
    js = CAM(p, 1.0, 1.05, 0, 0, 0, 0) + VIENE(f"{p}c", .34, 1.32, 0, 1.95, "power1.out") + BUMP(f"{p}c", 1.9, 7, .32, lamp=0) + FT(f"#{p}c-lm", {"rotation": -12, "svgOrigin": "0 0"}, {"rotation": 12, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + GWFLK(p, d, .3, .52) + NIEBLASJS(p, d) + FOG(p, 120) + jn + SHAKE(p, 1.95, 7, 4, .05)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 48 · ¿te asomas? (tu mano, tu postigo)
def s48():
    p = "s48"; d = DUR[p]
    s = ALCOBA(p, wx=540, wy=1660, ww=520, wh=600, cross=False, lop=1.0, rayop=.6) + f'<g id="{p}-mn">' + mano_arriba(610, 1880, 1.35, 1, "#7a5a44", "#4a3222").replace("#cfc8b8", "#3a3844") + '</g>'
    html, css, jn = ETI(p, "¿TE ASOMAS?", 292, 158, ENF, .1, d - .35)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + jn + ALCJS(p, d, .7, 1.0) + FT(f"#{p}-mn", {"y": 330}, {"y": 0, "duration": .6, "ease": "power2.out"}, 0) + PSOPEN(p, .65, .5, 1.0, .9, "power1.inOut")
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 49 · tarjeta final (la ventana que se cierra sola)
def s49():
    p = "s49"; d = DUR[p]
    s = ALCOBA(p, wx=540, wy=1700, ww=340, wh=330, cross=False, lop=.9, rayop=.5, wall=("#1a1c28", "#0a0c14"), closed=1.0) + BADGE(p, 540, 690, .36)
    html = (f'<div id="{p}-top"><span>¿TE ASOMARÍAS?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 60, ENF) + TITLE_CSS(f"#{p}-name", 1090, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FLK(f".{p}-sl", 2.6, .6, .95, .15, 5) + FLK(f".{p}-ry", 2.6, .25, .5, .15, 5) + PSOPEN(p, 2.1, .38, .14, 1.0, "power3.in") + TO(f".{p}-ry", {"opacity": .06, "duration": .5}, 2.64) + TO(f".{p}-sl", {"opacity": .5, "duration": .4}, 2.64) + TO(f".{p}-wg", {"opacity": .08, "duration": .5}, 2.5)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)
