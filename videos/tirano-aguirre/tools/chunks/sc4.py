# =========================================================== ESCENAS 41–47 · el amanecer, el capataz de pelo blanco que ya no grita, la pregunta y la tarjeta final
def BG_ALBA(p, seed=3, sun_xy=(760, 760, 96), palms=((100, .9), (990, 1.0), (340, .5))):
    """llanura al amanecer (fin de la minihistoria): cielo de alba, sol bajo con halo, camino de tierra clara y velo tras título y subtítulos"""
    s = BG_LLANO(p, seed, 1240, None, "alba", palms, 0, ("#7a8a52", "#2e3a22"), "#4a5a68", "#c8b898", 3, "#ffe9c8", (1200, 1330), "", "#f0dcc0")
    s += sun(p, *sun_xy) + glowc(p, sun_xy[0], sun_xy[1], 420, "#ffe0aa", .3, 1, "gl")
    s += sendero(p, 1240, 600, 560, 14, 1300, "#6a5a3a", "#7a6a48", "#a8946a")
    return s + scrim(p, 230, 480, .5, "#1a0c14") + scrim(p, 740, 1130, .55, "#1a0c14")

# ---------------------------------------------------------------- 41 · al amanecer (la luz se desvanece al fondo del camino)
def s41():
    p = "s41"; d = DUR[p]
    s = BG_ALBA(p, 41, (260, 700, 96)) + LUZ_SUELO(p, 620, 1240, 90, 14, "#9fd0ff", .3, "fz") + _LZ(p, 620, 1190, .3)
    js = CAM(p, 1.0, 1.1, 0, -20, 0, 10) + LLJS(p, d) + FLK(f".{p}-gl", d, .6, 1.0, .16, 4)
    js += MOVE(f"{p}f", 620, 620, 0, d, 1190, 1190, .3, .3, "none") + FFJS(f"{p}f", d, .7, 3)
    js += TO(f"#{p}f-mv", {"opacity": 0, "duration": .8, "ease": "power1.in"}, .2) + TO(f".{p}-fz, .{p}-fze", {"opacity": 0, "duration": .8}, .2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · lo hallaron sentado en el camino (de espaldas; los peones llegan por detrás)
def s42():
    p = "s42"; d = DUR[p]
    s = BG_ALBA(p, 42, (860, 720, 96))
    s += MV(f"{p}c", sentado(f"{p}c", p, 0, 0, 1.0, tint="dawn", face="back")) + MV(f"{p}a", PAISANO(f"{p}a", p, 0, 0, 1.0, face="back", state="calm", tint="dawn")) + MV(f"{p}b", PAISANO(f"{p}b", p, 0, 0, 1.0, face="back", state="calm", tint="dawn", flip=-1))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + FLK(f".{p}-gl", d, .6, 1.0, .16, 4)
    js += PLACE(f"{p}c", 560, 1500, 1.15) + PBREATH(f"{p}c", d, 3, 1.2)
    js += MOVE(f"{p}a", 190, 300, 0, d - .2, 1850, 1760, 1.55, 1.4, "power1.out") + LEGS(f"{p}a", d, .66, 14, 0, bob=5)
    js += MOVE(f"{p}b", 940, 820, .25, d - .2, 1860, 1770, 1.6, 1.42, "power1.out") + LEGS(f"{p}b", d, .66, 14, .25, bob=5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · con el pelo blanco (primer plano: el pelo se vuelve blanco)
def s43():
    p = "s43"; d = DUR[p]; tb = T(p, 12, 11, -.35)
    s = BG_ALBA(p, 43, (260, 700, 96)) + glowc(p, 540, 1440, 460, "#ffe0aa", .22, 2, "gh")
    s += MV(f"{p}c", sentado(f"{p}c", p, 0, 0, 1.0, tint="dawn", hat=False, face="front"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + LLJS(p, d) + FLK(f".{p}-gl", d, .6, 1.0, .16, 4) + FLK(f".{p}-gh", d, .6, 1.0, .12, 6)
    js += PLACE(f"{p}c", 540, 2140, 2.3) + PBREATH(f"{p}c", d, 5, 1.0)
    js += FT(f"#{p}c-hairf", {"fill": "#1a140e"}, {"fill": "#f4f1ea", "duration": .7, "ease": "power1.inOut", "immediateRender": False}, round(tb, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 44 · desde esa noche, el capataz (en la hacienda, ya sin látigo)
def s44():
    p = "s44"; d = DUR[p]
    s = BG_ALBA(p, 44, (900, 720, 96)) + finca(f"{p}h", p, 250, 1274, .8, False)
    for k, x in enumerate((600, 760, 900)):
        s += MV(f"{p}w{k}", PAISANO(f"{p}w{k}", p, 0, 0, 1.0, face="back", state="calm", tint="dawn", hold=f'<g transform="translate(-44,-40) rotate(34)">{machete(0, 0, .5)}</g>'))
    s += MV(f"{p}c", CAPATAZ(f"{p}c", p, 0, 0, 1.0, "front", "calm", "dawn", whip=False, hair="#f1eee6"))
    html, css, jn = NOMBRE(p, "DESDE ESA NOCHE", 292, 112, "#fff2c8", .15, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + FLK(f".{p}-gl", d, .6, 1.0, .16, 4) + jn
    for k, x in enumerate((600, 760, 900)):
        js += PLACE(f"{p}w{k}", x, 1300 + k * 12, .5) + PBREATH(f"{p}w{k}", d, 4, .7 + k * .1) + SWING(f"#{p}w{k}-aR", 8, -40, .7 + k * .1, d, 0, "0 0")
    js += MOVE(f"{p}c", 420, 500, 0, d, 1790, 1790, 1.6, 1.6, "none") + LEGS(f"{p}c", d, .7, 10, 0, bob=4) + BLINK(f"{p}c", [.6, 1.7])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 45 · no le volvió a levantar la voz a nadie (habla bajito con un peón; el látigo queda en el suelo)
def s45():
    p = "s45"; d = DUR[p]
    s = BG_ALBA(p, 45, (880, 700, 96)) + f'<g class="{p}-wh">' + latigo(560, 1800, 1.1, 8) + '</g>'
    s += MV(f"{p}c", CAPATAZ(f"{p}c", p, 0, 0, 1.0, "front", "calm", "dawn", whip=False, hair="#f1eee6")) + MV(f"{p}w", PAISANO(f"{p}w", p, 0, 0, 1.0, face="front", state="calm", tint="dawn"))
    vs, vj = VOZ(p, 450, 1280, .5, 3, 1, "vz", "#ffe9b0", .4, 40, .7, 2.0, 5)
    html, css, jn = NOMBRE(p, "NI UN GRITO MÁS", 292, 112, "#fff2c8", .2, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + FLK(f".{p}-gl", d, .6, 1.0, .16, 4) + jn + vj
    js += PLACE(f"{p}c", 340, 1790, 1.6) + PBREATH(f"{p}c", d, 4, 1.0) + BLINK(f"{p}c", [.8, 2.1]) + PLACE(f"{p}w", 760, 1790, 1.5) + PBREATH(f"{p}w", d, 4, .9) + BLINK(f"{p}w", [1.2, 2.5])
    js += FT(f".{p}-wh", {"opacity": 0}, {"opacity": 1, "duration": .3, "immediateRender": False}, .1)
    return wrap(p, s + vs, js, html, css)

# ---------------------------------------------------------------- 46 · ¿le gritarías a la luz? (noche azul otra vez, el camino vacío y la luz que se acerca)
def s46():
    p = "s46"; d = DUR[p]
    s = BG_LLANO(p, 46, 1240, (880, 800, 90)) + sendero(p, 1240, 560, 540, 14, 1300) + scrim(p, 780, 1120, .3)
    s += LUZ_SUELO(p, 580, 1262, 120, 20, "#9fd0ff", .3, "fz") + _LZ(p, 580, 1190, .3)
    html, css = TITLE2(p, "¿LE GRITARÍAS", "A LA LUZ?", 292, 116, "#f6f1de", "#9fd0ff")
    js = CAM(p, 1.0, 1.12, 0, -20, 0, 10) + LLJS(p, d) + MOVE(f"{p}f", 580, 580, 0, d, 1190, 1210, .3, .5, "power1.in") + FFJS(f"{p}f", d, .7, 3) + FLK(f".{p}-fz", d, .6, 1.0, .14, 3) + TIN(f"#{p}-t", T(p, 13, 2, -.15), d - .5)
    js += FT(f"#{p}f-mv", {"opacity": 0}, {"opacity": 1, "duration": .6, "immediateRender": False}, .1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 47 · tarjeta final (insignia, el camino y la luz que viene; la pantalla se funde a negro)
def s47():
    p = "s47"; d = DUR[p]
    s = BG_OSCURO(p, 47, 1250, 150) + sendero(p, 1250, 540, 540, 16, 1100, "#0e1822", "#16222f", "#2a4058") + glowc(p, 540, 1600, 520, "#9fd0ff", .14, 3, "gf")
    s += LUZ_SUELO(p, 540, 1560, 200, 30, "#9fd0ff", .3, "fz") + _LZ(p, 540, 1340, .3, helm=True, glow_r=260)
    s += BADGE(p, 540, 654, .36)
    html = (f'<div id="{p}-top"><span>¿LE GRITARÍAS A LA LUZ?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 52, "#9fd0ff") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FOG(p, 100) + FFJS(f"{p}f", d, .7, 5) + FLK(f".{p}-fz", d, .6, 1.0, .14, 3) + FLK(f".{p}-gf", d, .6, 1.0, .15, 5)
    js += MOVE(f"{p}f", 540, 540, 0, d - .5, 1340, 1640, .3, .85, "power1.in")
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += FT(f"#{p}f-helm", {"opacity": 0}, {"opacity": .9, "duration": 1.2, "ease": "power1.in"}, 2.6)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)
