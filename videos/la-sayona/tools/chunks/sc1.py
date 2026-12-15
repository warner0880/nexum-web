
# =========================================================== ESCENAS 1–11 · gancho, Casilda, los celos y la tragedia
def LLROAD(p, seed, moon=(790, 520, 100), hz=1180, palms=((110, .85), (990, 1.0), (330, .5)), stars_n=120, **kw):
    """llano nocturno con el sendero en fuga (el camino de la Sayona)"""
    return BG_LLANO(p, seed, hz, moon, "llano", palms, stars_n, **kw) + sendero(p, hz, 540, 540, 20, 1500)

# ---------------------------------------------------------------- 1 · el camino vacío
def s01():
    p = "s01"; d = DUR[p]
    s = LLROAD(p, 1)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -22) + LLJS(p, d) + PAR(p, "far", 0, -26)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 2 · una mujer de blanco al final del camino
def s02():
    p = "s02"; d = DUR[p]
    s = LLROAD(p, 2, (895, 790, 80)) + SY(f"{p}s", p, "front")
    html, css = TITLE2(p, "LA MUJER", "DE BLANCO", 292, 128, "#f6f1de", "#dfe9ff")
    js = CAM(p, 1.0, 1.45, 0, 0, 0, 0, "power2.in") + LLJS(p, d) + PLACE(f"{p}s", 540, 1196, .3) + FT(f"#{p}s-mv", {"opacity": 0}, {"opacity": 1, "duration": .5, "ease": "power1.out"}, .2)
    js += SYIDLE(f"{p}s", d) + TIN(f"#{p}-t", T(p, 0, 7, -.15), d - .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · no te acerques
def s03():
    p = "s03"; d = DUR[p]
    s = LLROAD(p, 3, (170, 620, 80)) + SY(f"{p}s", p, "front") + HOMBRE(f"{p}m", p, 200, 1840, 1.7, "back", "calm", "night")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -16) + LLJS(p, d) + MOVE(f"{p}s", 540, 540, 0, d, 1300, 1340, 1.28, 1.6, "power1.in") + SYIDLE(f"{p}s", d, 2.6, 2.0) + FLOATBOB(f"{p}s", d, 8, 1.8)
    js += FT(f"#{p}m-body", {"y": 0}, {"y": -4, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0) + FT(f"#{p}m-pos", {"x": 200}, {"x": 150, "duration": d, "ease": "power1.in"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 4 · los llanos de Venezuela (atardecer)
def s04():
    p = "s04"; d = DUR[p]
    s = BG_LLANO(p, 4, 1250, None, "dusk", ((90, 1.0), (360, .55), (780, .7), (1010, 1.1)), 0, ("#4a2a3a", "#120a12"), "#2a1a2c", "#b0644a", 3, "#f6c89a", (1210, 1330), sun(p, 560, 1190, 80), "#f6c89a")
    s += rancho(p, 790, 1272, .5, True) + cow(f"{p}c0", p, 230, 1500, .6, 1, tint="dusk") + cow(f"{p}c1", p, 520, 1440, .45, -1, tint="dusk") + cow(f"{p}c2", p, 920, 1640, .8, -1, tint="dusk") + cow(f"{p}c3", p, 120, 1690, .9, 1, tint="dusk")
    s += scrim(p, 740, 1120, .42, "#1a0f24")
    html, css = TITLE2(p, "LOS LLANOS", "DE VENEZUELA", 292, 100, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.12, 0, -30, 0, -14) + LLJS(p, d) + PAR(p, "far", -20, 20) + COW(f"{p}c0", d) + COW(f"{p}c1", d, .7) + COW(f"{p}c2", d, 1.1) + COW(f"{p}c3", d, .3)
    js += TIN(f"#{p}-t", T(p, 1, 4, -.2), d - .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · Casilda
def s05():
    p = "s05"; d = DUR[p]
    s = BG_LLANO(p, 5, 1250, None, "dusk", ((90, 1.0), (1000, 1.2)), 0, ("#4a2a3a", "#120a12"), "#2a1a2c", "#b0644a", 3, "#f6c89a", (1210, 1330), sun(p, 300, 1190, 90), "#f6c89a")
    s += rancho(p, 700, 1330, .75, True) + CAS(f"{p}c", p, 330, 1560, 1.3, "front", "calm", "dusk", flower="#ffcf6e") + scrim(p, 740, 1120, .4, "#1a0f24")
    html, css, jn = NOMBRE(p, "CASILDA", 292, 140, "#ffcf6e", T(p, 1, 11, -.2), None)
    js = CAM(p, 1.0, 1.12, 0, -20, 0, -10) + LLJS(p, d) + jn + PBREATH(f"{p}c", d, 3) + IDLE(f"{p}c", d, 1.4, 3.0) + BLINK(f"{p}c", [1.0, 2.6])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · era hermosa
def s06():
    p = "s06"; d = DUR[p]
    s = BG_LLANO(p, 6, 1250, None, "dusk", ((90, 1.0), (1000, 1.2)), 0, ("#4a2a3a", "#120a12"), "#2a1a2c", "#b0644a", 3, "#f6c89a", (1210, 1330), sun(p, 800, 1160, 100), "#f6c89a")
    s += CAS(f"{p}c", p, 520, 1300, 1.9, "front", "calm", "dusk", flower="#ffcf6e") + scrim(p, 740, 1120, .4, "#1a0f24")
    js = CAM(p, 1.04, 1.16, 0, 0, 0, 10) + LLJS(p, d) + PBREATH(f"{p}c", d, 3) + IDLE(f"{p}c", d, 1.6, 2.6) + BLINK(f"{p}c", [.9, 2.2])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · los celos le envenenaban el alma
def s07():
    p = "s07"; d = DUR[p]
    s = BG_LLANO(p, 7, 1250, None, "dark", ((90, 1.0), (1000, 1.2)), 90, ("#10181c", "#040608"), "#06100c", "#2a5a40", 3, "#7da88d", (1210, 1330), "", "#9fd8b0")
    gm = GREEN_MIST(p, 520, 760, 520, .7, 0) + GREEN_MIST(p, 300, 1000, 300, .5, 1) + GREEN_MIST(p, 780, 1100, 320, .5, 2)
    s += gm + CAS(f"{p}c", p, 520, 1300, 1.9, "front", "angry", "night", flower="#ffcf6e") + DARK(.28, "#02140a") + scrim(p, 740, 1120, .35, "#02140a")
    js = CAM(p, 1.0, 1.18, 0, 0, 0, 14) + LLJS(p, d) + PBREATH(f"{p}c", d, 3) + IDLE(f"{p}c", d, 2.0, 2.0) + BLINK(f"{p}c", [1.2])
    js += FT(f".{p}-gm", {"scale": .85, "svgOrigin": "540 960"}, {"scale": 1.25, "duration": d, "ease": "sine.inOut"}, 0) + FLK(f".{p}-gm", d, .45, .85, .22, 5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · un día: la casa, Casilda mira por la ventana
def s08():
    p = "s08"; d = DUR[p]
    s = BG_LLANO(p, 8, 1250, (860, 560, 80), "llano", ((90, 1.0), (1000, 1.2)), 90)
    s += rancho(p, 690, 1330, .85, True) + CAS(f"{p}c", p, 150, 1800, 1.6, "back", "calm", "night") + DARK(.12)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -10) + LLJS(p, d) + FT(f"#{p}c-pos", {"x": 150}, {"x": 240, "duration": d, "ease": "power1.out"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · su esposo y su propia madre (por la ventana)
def s09():
    p = "s09"; d = DUR[p]
    s = f'<rect width="1080" height="1920" fill="#1b110e"/>' + "".join(f'<path d="M0 {y} L1080 {y}" stroke="#2a1a14" stroke-width="6" opacity=".7"/>' for y in range(90, 1920, 130))
    s += defs(p, "interior")
    s += CLIPR(f"{p}-win", 1100, 1660, 190, 890)
    s += f'<rect x="190" y="1100" width="700" height="560" fill="#ffb347" opacity=".92"/><circle cx="540" cy="1380" r="520" fill="url(#{p}-lamp)"/>'
    s += f'<g clip-path="url(#{p}-win)">' + ESPOSO(f"{p}e", p, 400, 1660, 1.0, "side", "calm", "amber") + MADRE(f"{p}m", p, 700, 1660, 1.0, "side", "calm", "amber", flip=-1)
    s += f'<rect x="190" y="1580" width="700" height="80" fill="#4a2e18"/>' + vela(p, 548, 1580, .9, f"{p}v") + '</g>'
    s += f'<rect x="180" y="1090" width="720" height="580" fill="none" stroke="#5a3a22" stroke-width="22"/><path d="M540 1100 L540 1660 M190 1380 L890 1380" stroke="#5a3a22" stroke-width="12"/>'
    s += CAS(f"{p}c", p, 60, 1960, 2.4, "back", "calm", "sil") + DARK(.1)
    js = CAM(p, 1.02, 1.14, 0, 0, 0, -10) + TALK(f"{p}e", d, 0, .3) + TALK(f"{p}m", d, .1, .34) + FLK(f"#{p}v", d, .7, 1, .12, 3) + FT(f"#{p}c-pos", {"x": 60}, {"x": 100, "duration": d, "ease": "power1.out"}, 0)
    js += FT(f"#{p}e-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 6, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.2))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · la traicionaban, cegada por la rabia
def s10():
    p = "s10"; d = DUR[p]
    s = f'<rect width="1080" height="1920" fill="#1a0707"/>' + defs(p, "dark")
    s += f'<circle cx="540" cy="900" r="640" fill="#c8201a" opacity=".45"/><circle cx="540" cy="860" r="360" fill="#ff5a2a" opacity=".25"/>'
    s += CAS(f"{p}c", p, 540, 1330, 2.1, "front", "angry", "fuego", flower="#ffcf6e") + VEIL("#c8201a", .22) + DARK(.22, "#200000")
    rf, jr = RED_FLASH(p, .05, .5, .35)
    js = CAM(p, 1.0, 1.22, 0, 0, 0, 20) + PBREATH(f"{p}c", d, 6, .4) + IDLE(f"{p}c", d, 2.4, 1.2) + SHAKE(p, .1, 9, 6, .05) + jr + SWING(f"#{p}c-aL", -6, 8, .2, d) + SWING(f"#{p}c-aR", 8, -6, .2, d)
    return wrap(p, s + rf, js)

# ---------------------------------------------------------------- 11 · los mató a los dos (sombras, sin sangre)
def s11():
    p = "s11"; d = DUR[p]
    s = (f'<defs><linearGradient id="{p}-wl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a0a0a"/><stop offset=".6" stop-color="#b8261a"/><stop offset="1" stop-color="#5a1008"/></linearGradient></defs>'
         f'<rect width="1080" height="1920" fill="url(#{p}-wl)"/>') + "".join(f'<path d="M0 {y} L1080 {y}" stroke="#2a0606" stroke-width="5" opacity=".35"/>' for y in range(120, 1920, 150))
    s += defs(p, "dark") + f'<circle cx="540" cy="1100" r="620" fill="#ffb060" opacity=".16"/>'
    s += person(f"{p}y", p, 520, 1600, 1.15, "woman", "side", "scared", False, old=True, hair="#1a1a1a", skirt="#2a0a0a", shirt="#2a0a0a", tint="sil", hairstyle="bun")
    s += person(f"{p}x", p, 760, 1800, 1.5, "man", "side", "scared", True, shirt="#2a0a0a", pants="#1a0505", tint="sil")
    k = person(f"{p}k", p, 880, 1780, 1.9, "woman", "side", "angry", False, hair="#05060a", shirt="#2a0a0a", skirt="#1a0505", tint="fuego", flip=-1, hairstyle="long")
    # el machete va dentro del grupo del brazo (-aR): sigue el golpe
    k = k.replace(f'<g id="{p}k-aR">', f'<g id="{p}k-aR"><g transform="translate(0,122) rotate(180) scale(.62)"><path d="M-6 0 L-6 -170 Q10 -214 32 -206 L14 0Z" fill="#e9eef5"/><path d="M-6 -170 Q10 -214 32 -206 Q14 -196 4 -170Z" fill="#fff" opacity=".55"/><rect x="-10" y="0" width="28" height="64" rx="6" fill="#1a0e08"/></g>', 1)
    # el brazo del machete se dibuja DESPUÉS de la cabeza (si no, la cabeza lo tapa y el machete parece salir del pelo)
    m = re.search(r'<g transform="translate\(-?[0-9.]+,-212\)"><g id="%sk-aR">.*?</g></g>' % p, k, re.S)
    if m and k.rstrip().endswith("</g></g>"):
        k = k.replace(m.group(0), "", 1); k = k.rstrip()[:-8] + m.group(0) + "</g></g>"
    s += k
    rf, jr = RED_FLASH(p, .05, .6, .55, "#ffddb0")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + jr + SHAKE(p, .08, 16, 8, .05) + ARMS(f"{p}k", 0, 0)
    js += FT(f"#{p}x", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -80, "duration": .6, "ease": "power2.in"}, .5) + FT(f"#{p}y", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -86, "duration": .7, "ease": "power2.in"}, .62)
    js += FT(f"#{p}k-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .28, "ease": "power2.out"}, .1) + FT(f"#{p}k-aR", {"rotation": -150, "svgOrigin": "0 0"}, {"rotation": -28, "duration": .24, "ease": "power3.in", "immediateRender": False}, .4)
    js += FT(f"#{p}k-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -8, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .4))}, 0)
    return wrap(p, s + rf, js)

