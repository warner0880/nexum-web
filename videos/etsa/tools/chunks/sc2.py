# =========================================================== ESCENAS 18–34 · los dos solos, la verdad, el llanto, las plumas y el regreso de los pájaros
KS6 = ("tangara", "guacamayo", "jilguero", "loro", "gallito", "tucan")
def CIELOG(p, seed=41, hz=1240, sol=None, layers=(0, 1, 2)): return GRIS(defs(p, "sv_alba") + sky(p) + DOSEL(p, "sv_alba", hz, seed, sol, layers=layers, step=120))
# ---------------------------------------------------------------- 18 · estaban tan solos los dos… (diminutos en la selva enorme)
def s18():
    p = "s18"; d = DUR[p]
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1500, 43, trunks=((60, 210), (1010, 230)), mid=8)) + glowc(p, 560, 1600, 330, "#ffd9a0", .6, 7, "bg") + scrim(p, 800, 1080, .34, "#10161c")
    s += f'<g transform="translate(420,1716) rotate(4)">{CERB(-120, 0, 250, 9)}</g>' + ETSA(f"{p}a", p, 500, 1690, .82, face="side", ojo="sad", ly=3) + AVE(f"{p}b", "paloma", 668, 1690, .62, -1)
    js = CAM(p, 1.32, 1.0, 0, 0, -150, 0, "power2.out") + SOTJS(p, d, 8) + PULSE(f".{p}-bg", d, .6, .8) + AVEJS(f"{p}b", d, 0, 3) + QUIETO(f"{p}a", d, (.6, 1.6)) + FT(f"#{p}a-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 9, "duration": .8, "ease": "sine.inOut"}, .4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · …que se hicieron amigos (la paloma se posa en su mano)
def s19():
    p = "s19"; d = DUR[p]; ex, ey, z = 300, 1830, 2.25; hx, hy = ex + z * (-4 + 110), ey + z * (-198 + 6)
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 47)) + glowc(p, 560, 1330, 640, "#ffc58a", .6, 7, "bg") + scrim(p, 790, 1080, .42, "#1c1410") + ETSA(f"{p}a", p, ex, ey, z, face="side", ojo="calm", boca="risa", look=1)
    s += f'<g id="{p}-vu">{MV(f"{p}v", AVEV(f"{p}va", "paloma", flip=-1))}</g><g id="{p}-po" opacity="0">{AVE(f"{p}b", "paloma", hx + 6, hy - 22, 1.25, -1)}</g>' + notasv(p, "paloma", hx - 40, hy - 330, 1.2, "n0", dir=1)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + SOTJS(p, d) + SET(f"#{p}a-aR", {"rotation": -92, "svgOrigin": "0 0"}, 0) + SET(f"#{p}a-aL", {"rotation": -10, "svgOrigin": "0 0"}, 0) + MOVE(f"{p}v", 1120, hx + 40, 0, .52, 760, hy - 120, 1.15, 1.15, "sine.out") + VUELA(f"{p}va", .52, .1) + SET(f"#{p}-vu", {"opacity": 0}, .52) + SET(f"#{p}-po", {"opacity": 1}, .52)
    js += FT(f"#{p}b", {"y": -16}, {"y": 0, "duration": .22, "ease": "back.out(2)"}, .53) + FT(f"#{p}a-aR", {"rotation": -92, "svgOrigin": "0 0"}, {"rotation": -86, "duration": .12, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "immediateRender": False}, .53) + TRINO(p, f"{p}b", "paloma", .78, "n0", .9, 600, .5) + PULSE(f".{p}-bg", d, .55, .7) + FT(f"#{p}a-head", {"rotation": 3, "svgOrigin": "0 40"}, {"rotation": -7, "duration": .6, "ease": "sine.inOut"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 20 · y ella le contó lo que toda la selva sabía (los árboles abren los ojos)
def OJOA(p, k, x, y, s=1.0):
    return f'<g transform="translate({x},{y}) scale({s})"><path d="M-34 0 Q0 16 34 0 M42 0 Q76 16 110 0" stroke="#0c1012" stroke-width="7" fill="none" stroke-linecap="round" opacity=".7"/><g class="{p}-oa{k}" opacity="0">' + "".join(f'<ellipse cx="{q}" rx="34" ry="23" fill="#10181a"/><ellipse cx="{q}" rx="28" ry="18" fill="#ffe9a8"/><circle cx="{q + 5}" cy="4" r="11" fill="#3a2a14"/><circle cx="{q + 9}" cy="0" r="4" fill="#fff"/>' for q in (0, 76)) + '</g></g>'
def s20():
    p = "s20"; d = DUR[p]; z = 2.9; ex, ey = 430, 2150; t = T(p, 8, 5, -.1)
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 53, trunks=((60, 190), (1000, 220)))) + "".join(OJOA(p, k, x, y, q) for k, (x, y, q) in enumerate(((30, 560, 1.0), (940, 470, 1.15), (250, 400, .62), (770, 640, .66), (960, 1220, .9)))) + glowc(p, 560, 1350, 620, "#ffc58a", .5, 7, "bg") + scrim(p, 790, 1070, .44, "#141414")
    s += ETSA(f"{p}a", p, ex, ey, z, ojo="wow", boca="calm", look=6, ly=0) + AVE(f"{p}b", "paloma", 640, 1586, 1.75, -1) + f'<g class="{p}-su">' + "".join(f'<path class="{p}-sk" d="M{592 - k * 6} {1262 + k * 26} q-26 {-10 + k * 4} -40 {10 + k * 5}" stroke="#ffc2b4" stroke-width="7" fill="none" stroke-linecap="round" opacity="0"/>' for k in range(3)) + '</g>'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + SOTJS(p, d) + PULSE(f".{p}-bg", d, .6, .8) + QUIETO(f"{p}a", d, (.7, 2.3)) + AVEJS(f"{p}b", d, 0, 3) + "".join(FT(f".{p}-oa{k}", {"opacity": 0, "scaleY": .05, "transformOrigin": "50% 50%"}, {"opacity": 1, "scaleY": 1, "duration": .22, "ease": "power2.out"}, round(t + q, 3)) for k, q in enumerate((0, .16, .34, .5, .66)))
    js += "".join(FT(f"#{p}b-bk", {"rotation": 2, "svgOrigin": "20 8"}, {"rotation": 20, "duration": .1, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "immediateRender": False}, round(.3 + q * .27, 3)) for q in range(8)) + FT(f".{p}-sk", {"opacity": 0, "x": 8}, {"opacity": .9, "x": -8, "duration": .3, "ease": "sine.out", "stagger": .08, "yoyo": True, "repeat": 5}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · «Iwia no es tu padre» (las manos se sueltan; el mismo encuadre de s08, ya sin calor)
def s21():
    p = "s21"; d = DUR[p]; t = T(p, 8, 11, -.05)
    s = GRIS(defs(p, "sv_ocaso") + sky(p) + DOSEL(p, "sv_ocaso", 1150, 4, (300, 1000, 130), layers=(0, 1, 2), step=130), .8, .7) + '<path d="M-60 1690 Q540 1610 1140 1700 L1140 1980 L-60 1980Z" fill="#101218"/><path d="M-60 1690 Q540 1610 1140 1700" stroke="#6a7078" stroke-width="6" fill="none" opacity=".6"/>' + scrim(p, 790, 1080, .4, "#101218")
    s += IWIA(f"{p}i", p, 690, 1690, 1.2, face="back", tint="sil", bolsa=False, brazos=(14, -8)) + MV(f"{p}m", ETSA(f"{p}a", p, 236, 1690, 1.3, face="back", tint="sil")) + f'<path class="{p}-gr" d="M430 1290 L396 1372 L440 1430 L384 1512 L428 1590 L398 1680" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" stroke="#fff3d0" stroke-width="9" fill="none" stroke-linejoin="round" stroke-linecap="round"/>' + glowc(p, 410, 1480, 260, "#fff0c0", .55, 9, "lu").replace("<circle", '<circle opacity="0"', 0)
    js = CAM(p, 1.07, 1.0, 0, 0, 0, 0) + DOSJS(p, d, 10, (0, 1, 2)) + FT(f"#{p}a-aR", {"rotation": -97, "svgOrigin": "0 0"}, {"rotation": -6, "duration": .5, "ease": "power2.in"}, t) + FT(f"#{p}m-mv", {"x": 0}, {"x": -104, "duration": .8, "ease": "power2.out"}, round(t + .12, 3)) + FT(f".{p}-gr", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": .3, "ease": "power2.in"}, round(t + .05, 3)) + FT(f".{p}-lu", {"opacity": 0}, {"opacity": .8, "duration": .4}, round(t + .1, 3))
    js += FT(f"#{p}a-head", {"rotation": 11, "svgOrigin": "0 40"}, {"rotation": -9, "duration": .8, "ease": "sine.inOut"}, t) + FT(f"#{p}i", {"rotation": -.6, "svgOrigin": "0 0"}, {"rotation": .9, "duration": .95, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · «Se comió a tus padres» (dos luces frente a una sombra; quedan dos chispas)
def s22():
    p = "s22"; d = DUR[p]; t = T(p, 8, 16, .0)
    s = defs(p, "sv_noche") + f'<rect x="-60" y="-60" width="1200" height="2040" fill="#0c1016"/>' + glowc(p, 540, 1560, 620, "#ffcf6a", .5, 7, "bg") + f'<g id="{p}-sm">' + IWIA(f"{p}i", p, 540, 2380, 2.3, tint="sil", bolsa=False, sombra=False) + "".join(f'<circle cx="{540 + q * 166}" cy="510" r="{r_}" fill="{c}" opacity="{o}"/>' for q in (-1, 1) for r_, c, o in ((62, "#ffb52e", .18), (34, "#ffb52e", .95), (15, "#1a0c06", 1))) + '</g>' + scrim(p, 800, 1070, .3, "#05070a")
    pa = MONOC(person(f"{p}x", p, 420, 1740, 1.25, kind="man", hat=False, shadow=False) + person(f"{p}y", p, 660, 1740, 1.18, kind="woman", hat=False, shadow=False))
    s += f'<g id="{p}-pa">{pa}</g>' + "".join(f'<g class="{p}-ch{k}" opacity="0"><circle cx="{x}" cy="1520" r="60" fill="#ffe08a" opacity=".25"/><circle cx="{x}" cy="1520" r="24" fill="#ffe9a8"/><circle cx="{x}" cy="1520" r="12" fill="#fff"/></g>' for k, x in enumerate((430, 650)))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + FT(f"#{p}-sm", {"y": -170, "opacity": .4}, {"y": 60, "opacity": 1, "duration": 1.1, "ease": "power2.in"}, 0) + FT(f"#{p}-pa", {"opacity": 1}, {"opacity": 0, "duration": .5, "ease": "power1.in"}, round(t + .1, 3)) + "".join(FT(f".{p}-ch{k}", {"opacity": 0, "y": 0}, {"opacity": 1, "y": -40, "duration": .45, "ease": "power1.out"}, round(t + .3 + k * .1, 3)) + TO(f".{p}-ch{k}", {"y": -190, "duration": max(.3, d - t - .85), "ease": "sine.in"}, round(t + .76 + k * .1, 3)) for k in range(2)) + PULSE(f".{p}-bg", d, .6, .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 23 · Etsa lloró. Por ellos…
def s23():
    p = "s23"; d = DUR[p]; z = 3.3; ex, ey = 540, 2240; hx, hy = ex, ey - 270 * z
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 59, luz=.3), .93, .55) + glowc(p, 540, 1340, 560, "#ffd08a", .34, 7, "bg") + "".join(f'<circle class="{p}-es" cx="{x}" cy="{y}" r="{q}" fill="#ffe9a8"/>' for x, y, q in ((400, 480, 11), (660, 430, 11))) + "".join(glowc(p, x, y, 120, "#ffe08a", .6, 20 + k, "es") for k, (x, y) in enumerate(((400, 480), (660, 430))))
    s += ETSA(f"{p}a", p, ex, ey, z, ojo="sad", ly=-2) + "".join(LAGR(p, hx + q * 90, hy + 52, 1.9, f"l{k}") for k, q in enumerate((-1, 1, -1, 1))) + scrim(p, 790, 1060, .36, "#0c1014")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + SOTJS(p, d, 8) + PULSE(f".{p}-es", d, .55, .6) + FT(f"#{p}a-head", {"rotation": -2, "svgOrigin": "0 40"}, {"rotation": 3, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0) + BLINK(f"{p}a", (.42, 1.4)) + JADEO_T(f"{p}a", d)
    js += "".join(FT(f".{p}-l{k}", {"y": -16, "opacity": 0, "scale": .3, "transformOrigin": "50% 0%"}, {"y": 0, "opacity": 1, "scale": 1, "duration": .25, "ease": "power1.out"}, t0) + TO(f".{p}-l{k}", {"y": 150, "duration": .55, "ease": "power1.in"}, round(t0 + .25, 3)) + TO(f".{p}-l{k}", {"opacity": 0, "duration": .12}, round(t0 + .72, 3)) for k, t0 in enumerate((.36, .62, 1.12, 1.34)))
    return wrap(p, s, js)
def JADEO_T(i, d): return FT(f"#{i}-body", {"y": 0}, {"y": -5, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .3))}, 0)

# ---------------------------------------------------------------- 24 · …y por todos los pájaros (los que ya no están; las lágrimas caen sobre sus plumas)
def s24():
    p = "s24"; d = DUR[p]
    s = CIELOG(p, 61, 1200) + DARK(.25, "#0a0e12") + GRIS(RAMAG(-50, 760, 1130, 700, 44, "sv_alba", 5, brom=False)) + "".join(f'<g class="{p}-fa{k}" opacity="0">{GRIS(AVE(f"{p}f{k}", b, x, y, z, f, ojo="cerr"), .8, 1.25)}</g>' for k, (b, x, y, z, f) in enumerate((("tucan", 170, 742, .95, 1), ("tangara", 360, 736, 1.0, 1), ("guacamayo", 560, 730, .9, 1), ("loro", 740, 722, .95, -1), ("gallito", 920, 714, .95, -1))))
    s += MONTON(44, 1800, 1240, 250, 7, gris=True, s=(1.2, 1.7)) + "".join(f'<g class="{p}-pc{k}" opacity="0">{pluma_c(x, y, 1.7, q, KS6[k], glow=True)}</g>' for k, (x, y, q) in enumerate(((330, 1560, -40), (560, 1530, 12), (780, 1580, 48)))) + "".join(LAGR(p, x, 1080, 2.0, f"g{k}") for k, x in enumerate((330, 560, 780))) + scrim(p, 800, 1080, .4, "#0c1014")
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + DOSJS(p, d, 8, (0, 1, 2)) + "".join(FT(f".{p}-fa{k}", {"opacity": 0, "y": 14}, {"opacity": .5, "y": 0, "duration": .35, "ease": "sine.out"}, round(.1 + k * .12, 3)) for k in range(5))
    js += "".join(FT(f".{p}-g{k}", {"opacity": 1, "y": -60}, {"opacity": 1, "y": 440, "duration": .5, "ease": "power2.in"}, t0) + TO(f".{p}-g{k}", {"opacity": 0, "duration": .06}, round(t0 + .48, 3)) + FT(f".{p}-pc{k}", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power1.out"}, round(t0 + .48, 3)) for k, t0 in enumerate((.12, .5, .88)))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · «A ellos no puedes devolverles la vida», le dijo (dos luces suben y se vuelven estrellas)
def s25():
    p = "s25"; d = DUR[p]
    s = defs(p, "sv_noche") + sky(p) + stars(p, 8, 70, 900) + DOSEL(p, "sv_noche", 1240, 63, None, layers=(0, 1, 2), step=120) + '<path d="M-60 1700 Q540 1630 1140 1700 L1140 1980 L-60 1980Z" fill="#070d18"/>' + scrim(p, 800, 1080, .4, "#050a16") + ETSA(f"{p}a", p, 300, 1850, 2.0, face="back") + AVE(f"{p}b", "paloma", 726, 1836, 1.75, -1) + glowc(p, 700, 1650, 330, "#ffb09a", .35, 9, "bg")
    s += "".join(f'<g class="{p}-lz{k}">{glowc(p, x, y, 130, "#ffe08a", .75, 20 + k, "lzg")}<circle cx="{x}" cy="{y}" r="15" fill="#fff6d0"/><path d="M{x} {y - 52} L{x} {y + 52} M{x - 52} {y} L{x + 52} {y}" stroke="#fff6d0" stroke-width="5" stroke-linecap="round" opacity=".7"/></g>' for k, (x, y) in enumerate(((440, 470), (610, 400))))
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + DOSJS(p, d, 8, (0, 1, 2)) + "".join(FT(f".{p}-lz{k}", {"y": 1000, "x": -60 + 90 * k, "scale": .7, "transformOrigin": "50% 50%"}, {"y": 0, "x": 0, "scale": 1, "duration": 1.9, "ease": "power2.out"}, k * .12) for k in range(2)) + PULSE(f".{p}-lzg", d, .6, .5) + AVEJS(f"{p}b", d) + FT(f"#{p}a-head", {"rotation": -6, "svgOrigin": "0 40"}, {"rotation": 4, "duration": 1.6, "ease": "sine.inOut"}, 0) + PBREATH(f"{p}a", d, 3, 1.3)
    js += "".join(FT(f"#{p}b-bk", {"rotation": 2, "svgOrigin": "20 8"}, {"rotation": 20, "duration": .11, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "immediateRender": False}, round(.32 + q * .28, 3)) for q in range(9)) + BLINKG(f"#{p}b-ey", (1.2,), "12 -8")
    return wrap(p, s, js)

# ---------------------------------------------------------------- 26 · «A los pájaros, todavía sí» (una pluma recupera el color entre sus manos)
def CUENCO(i, x, y, s=1.0, sk=PIEL, sk2=PIEL2, tela=TUN):
    """dos manos juntas en cuenco vistas de frente (≈ 620 px de ancho a s=1); lo que sostienen va detrás de los dedos: devuelve (detrás, delante)"""
    a = f'<g transform="translate({x},{y}) scale({s})"><path d="M-250 -60 Q0 110 250 -60 Q220 -120 0 -110 Q-220 -120 -250 -60Z" fill="{sk2}"/></g>'
    m = lambda q: f'<g transform="scale({q},1)"><path d="M-330 420 C-360 250 -350 80 -286 -30 C-270 -64 -236 -70 -226 -40 C-190 44 -100 90 6 96 L10 168 C-60 190 -120 250 -150 420Z" fill="{sk}"/><path d="M-226 -40 C-190 44 -100 90 6 96 L8 128 C-110 122 -214 70 -254 -20Z" fill="{mez(sk, "#ffffff", .14)}"/><path d="M-196 60 q70 74 200 80 M-236 110 q80 80 210 74" stroke="{sk2}" stroke-width="7" fill="none" stroke-linecap="round" opacity=".7"/><path d="M-338 420 C-346 366 -350 330 -350 290 L-172 330 C-160 360 -152 390 -148 420Z" fill="{tela}"/><path d="M-350 292 L-172 332" stroke="{TUN2}" stroke-width="10"/></g>'
    return a, f'<g transform="translate({x},{y}) scale({s})"><g id="{i}">{m(-1)}{m(1)}</g></g>'
def s26():
    p = "s26"; d = DUR[p]; t = T(p, 10, 11, .1); a, b = CUENCO(f"{p}m", 540, 1560, 1.1)
    s = DOSCAPAS(p, defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 67, near=False)) + DARK(.22, "#0c1014") + glowc(p, 540, 1380, 620, "#6fc8ff", .75, 7, "bg") + scrim(p, 230, 640, .4, "#10161c") + a + f'<g class="{p}-pl">{pluma_c(540, 1390, 2.9, 14, "tangara", gris=True)}<g class="{p}-pc" opacity="0">{pluma_c(540, 1390, 2.9, 14, "tangara", glow=True)}</g></g>' + b + scrim(p + "b", 800, 1070, .5, "#10161c")
    s += "".join(sparkle(p, x, y, z, "spk") for x, y, z in ((330, 1240, 1.3), (760, 1210, 1.6), (420, 1130, 1.0), (680, 1480, 1.1)))
    html, css, jn = TITLE_ONE(p, "TODAVÍA SÍ", 300, 176, "#9fdcff", T(p, 10, 12, -.26), d - .47)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + SOTJS(p, d, near=False) + COLOR(p, t, 0, .32, .8) + FT(f".{p}-pc", {"opacity": 0}, {"opacity": 1, "duration": .55, "ease": "power1.inOut"}, t) + FT(f".{p}-bg", {"opacity": .1}, {"opacity": 1, "duration": .6}, t) + FT(f".{p}-pl", {"y": 14}, {"y": -18, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-spk", {"opacity": 0, "scale": .3, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1, "duration": .3, "stagger": .12, "yoyo": True, "repeat": 1}, round(t + .3, 3)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · «Mete sus plumas en la cerbatana» (seis colores entran por la boquilla)
def s27():
    p = "s27"; d = DUR[p]; bx, by = 520, 1400
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 71, near=False)) + DARK(.25, "#0c1014") + glowc(p, bx, by, 520, "#ffe0a0", .6, 7, "bg") + scrim(p, 800, 1080, .4, "#10161c") + f'<g transform="translate({bx},{by}) rotate(-14)">{CERB(0, 0, 900, 96, i=f"{p}t")}</g>'
    s += "".join(f'<g class="{p}-f{k}">{pluma_c(0, 0, 1.55, 90 - 14, KS6[k], glow=True)}</g>' for k in range(6)) + f'<g transform="translate({bx + 330},{by - 40})"><path d="M-70 -60 Q-30 -104 30 -96 Q96 -84 92 -20 L230 560 L60 600 L-40 40Z" fill="{PIEL}"/><path d="M-74 -44 q30 -34 74 -30 M-70 -6 q32 -30 80 -24 M-60 32 q30 -26 74 -20" stroke="{PIEL2}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M116 262 L200 560 L250 640 L20 640 L-14 296Z" fill="{TUN}"/></g>'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + SOTJS(p, d, near=False) + PULSE(f".{p}-bg", d, .6, .4)
    for k in range(6):
        x0, y0 = ((-90, 640), (120, 1960), (-90, 1200), (420, 1990), (-90, 1620), (300, 560))[k]; t0 = .03 + k * .24
        js += FT(f".{p}-f{k}", {"x": x0, "y": y0, "scale": 1.0, "rotation": -40 + 25 * k, "opacity": 1, "svgOrigin": "0 0"}, {"x": bx - 120, "y": by + 30, "scale": .8, "rotation": 0, "duration": .42, "ease": "sine.inOut"}, round(t0, 3)) + TO(f".{p}-f{k}", {"x": bx + 60, "y": by - 14, "scale": .22, "duration": .15, "ease": "power2.in"}, round(t0 + .42, 3)) + TO(f".{p}-f{k}", {"opacity": 0, "duration": .03}, round(t0 + .56, 3)) + TO(f"#{p}t-tb", {"x": 8, "duration": .05, "yoyo": True, "repeat": 1}, round(t0 + .55, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 28 · «Y sopla»
def s28():
    p = "s28"; d = DUR[p]; z = 3.5; t = round(1.28 - .04, 3)
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 73, near=False)) + DARK(.2, "#0c1014") + glowc(p, 420, 1340, 700, "#ffd77a", .7, 7, "bg") + scrim(p, 800, 1070, .4, "#14100c") + ETSA(f"{p}a", p, 330, 2260, z, face="side", pose="sopla", alfa=10, L=300, ojo="firme")
    html, css, jn = TITLE_ONE(p, "SOPLA", 292, 250, "#fff3c0", .12, d - .47)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 0, "power1.in") + SOTJS(p, d, near=False) + FT(f".{p}-bg", {"opacity": .35}, {"opacity": 1, "duration": t, "ease": "power1.in"}, 0) + SOPLO(f"{p}a", t, .8) + FT(f"#{p}a-head", {"y": 0, "rotation": 0, "svgOrigin": "0 40"}, {"y": -4, "rotation": -5, "duration": .8, "ease": "sine.inOut"}, .4) + FT(f"#{p}a-body", {"y": 0}, {"y": -8, "duration": .9, "ease": "sine.inOut"}, .3) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · y por la misma caña que los había callado… (la cámara viaja por dentro)
def s29():
    p = "s29"; d = DUR[p]; r = R(8)
    s = defs(p, "sv_alba") + '<rect width="1080" height="1920" fill="#1a0d08"/>' + f'<linearGradient id="{p}-in" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#241008"/><stop offset=".6" stop-color="#5a2e14"/><stop offset="1" stop-color="#ffcf7a"/></linearGradient><rect x="-60" y="700" width="1200" height="860" fill="url(#{p}-in)"/>' + glowc(p, 1120, 1130, 760, "#fff0b0", .95, 7, "bg")
    wall = lambda y, q: f'<path d="M-900 {y} L2000 {y} L2000 {y - q * 900} L-900 {y - q * 900}Z" fill="#7a4524"/><path d="M-900 {y} L2000 {y}" stroke="#e0a45a" stroke-width="16"/><path d="M-900 {y - q * 60} L2000 {y - q * 60}" stroke="#4a2612" stroke-width="30" opacity=".6"/>' + "".join(f'<path d="M{x} {y - q * r.randint(110, 520)} l{r.randint(90, 300)} {r.randint(-6, 6)}" stroke="{"#5a3018" if k % 2 else "#9a5e34"}" stroke-width="{r.randint(6, 14)}" stroke-linecap="round" opacity=".7"/>' for k, x in enumerate(range(-880, 1900, 62))) + "".join(f'<path d="M{x} {y} l0 {-q * 900}" stroke="#e0b060" stroke-width="30"/><path d="M{x + 44} {y} l0 {-q * 900}" stroke="#c98a3a" stroke-width="14"/>' for x in (-600, 200, 1000, 1800))
    s += f'<g class="{p}-pr">' + wall(700, 1) + wall(1560, -1) + '</g>' + "".join(f'<path class="{p}-vl" d="M0 {y} l{w} 0" stroke="#fff3c8" stroke-width="{q}" stroke-linecap="round" opacity=".5"/>' for y, w, q in [(r.randint(740, 1520), r.randint(140, 420), r.randint(4, 9)) for _ in range(12)]) + scrim(p, 790, 1070, .5, "#1a0a06")
    pj = (("tangara", 1120), ("guacamayo", 1330), ("jilguero", 1210), ("loro", 1440), ("gallito", 1090), ("tucan", 1370)); s += "".join(f'<g class="{p}-a{k}"><g class="{p}-pm{k}">{pluma_c(0, 0, 1.9, 86, b, glow=True)}</g><g class="{p}-av{k}" opacity="0">{AVEV(f"{p}v{k}", b, 0, 0, 1.05)}</g></g>' for k, (b, y) in enumerate(pj))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + FT(f".{p}-pr", {"x": 560}, {"x": -760, "duration": d, "ease": "power1.in"}, 0) + PULSE(f".{p}-bg", d, .55, .3) + FT(f".{p}-vl", {"x": -460}, {"x": 1300, "duration": .5, "ease": "none", "stagger": .07, "repeat": 3}, 0)
    for k, (b, y) in enumerate(pj):
        t0 = .02 + k * .2; du = 1.35 - k * .05; js += FT(f".{p}-a{k}", {"x": -260, "y": y + 20}, {"x": 1420, "y": y - 30, "duration": du, "ease": "power1.in"}, t0) + FT(f".{p}-pm{k}", {"opacity": 1}, {"opacity": 0, "duration": .22}, round(t0 + du * .5, 3)) + FT(f".{p}-av{k}", {"opacity": 0}, {"opacity": 1, "duration": .2}, round(t0 + du * .5, 3)) + VUELA(f"{p}v{k}", du, .1, t0, 8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 30 · …volvieron todos (salen de la caña hacia nosotros)
def s30():
    p = "s30"; d = DUR[p]; cx, cy = 540, 1240
    s = DOSCAPAS(p, defs(p, "sv_dia") + SOTO(p, "sv_dia", 1300, 77, near=False)) + glowc(p, cx, cy, 900, "#fff0b0", .95, 7, "bg") + f'<g class="{p}-ry">' + "".join(f'<path d="M{cx} {cy} L{cx + 1500 * math.cos(a - .05):.0f} {cy + 1500 * math.sin(a - .05):.0f} L{cx + 1500 * math.cos(a + .05):.0f} {cy + 1500 * math.sin(a + .05):.0f}Z" fill="#fff6cc" opacity=".28"/>' for a in [k * math.pi / 8 for k in range(16)]) + '</g>' + scrim(p, 780, 1080, .44, "#0a3028")
    dest = ((150, 560, 1.7, "guacamayo"), (930, 640, 1.6, "tangara"), (180, 1560, 1.7, "jilguero"), (900, 1500, 1.75, "loro"), (540, 380, 1.45, "gallito"), (560, 1700, 2.0, "tucan"), (250, 1230, 1.0, "colibri"), (850, 1220, 1.0, "guacamayo"), (400, 720, .9, "loro"), (740, 480, .95, "jilguero"), (620, 1420, .8, "tangara"))
    s += "".join(MV(f"{p}b{k}", AVEF(f"{p}b{k}a", b, rot=round((x - cx) * .03))) for k, (x, y, z, b) in reversed(list(enumerate(dest))))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + SOTJS(p, d, near=False) + COLOR(p, .05, 0, 1, .7) + FT(f".{p}-ry", {"rotation": 0, "svgOrigin": f"{cx} {cy}"}, {"rotation": 14, "duration": d, "ease": "none"}, 0) + FT(f".{p}-bg", {"opacity": 1}, {"opacity": .55, "duration": d}, 0)
    js += "".join(MOVE(f"{p}b{k}", cx, cx + (x - cx) * 1.0, .02 + k * .045, .75 + k * .045, cy, y, .06, z, "power2.out") + MOVE(f"{p}b{k}", x, cx + (x - cx) * 1.25, .75 + k * .045, d, y, cy + (y - cy) * 1.2, z, z * 1.16, "none", False) + ALETEA(f"{p}b{k}a", d, .13 + (k % 3) * .015) for k, (x, y, z, b) in enumerate(dest))
    _CANTOS.extend((round(ST[p] + .12 + k * .09, 3), b, .55, round((x - 540) / 700, 2)) for k, (x, y, z, b) in enumerate(dest))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · rojos, azules, amarillos
def s31():
    p = "s31"; d = DUR[p]; c = SV["sv_dia"]
    s = defs(p, "sv_dia") + sky(p) + DOSEL(p, "sv_dia", 1000, 79, (860, 600, 80), step=170) + scrim(p, 780, 1080, .42, "#0a3a34")
    car = ((470, "guacamayo", 1.2, 1, "#ff3a30", 11), (1240, "tangara", 1.45, -1, "#2f8cff", 12), (1610, "jilguero", 1.7, 1, "#ffd21e", 13)); js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + DOSJS(p, d)
    for q, (y, b, z, f, col, w) in enumerate(car):
        t = T(p, 12, w, -.1); s += f'<g class="{p}-bd{q}"><path d="M-200 {y - 130} Q540 {y - 210} 1280 {y - 120} L1280 {y + 110} Q540 {y + 50} -200 {y + 140}Z" fill="{col}" opacity=".3"/></g>' + "".join(MV(f"{p}{q}b{k}", AVEV(f"{p}{q}b{k}a", b, flip=f)) for k in range(4))
        js += FT(f".{p}-bd{q}", {"x": -f * 1400, "opacity": 0}, {"x": 0, "opacity": 1, "duration": .4, "ease": "power2.out"}, t)
        for k in range(4):
            x0 = 540 - f * (760 + k * 235); y0 = y + (-1) ** k * 46; js += MOVE(f"{p}{q}b{k}", x0, x0 + f * 1330, t, t + 1.0, y0 + 40, y0, z * .92, z * .92, "power1.out") + MOVE(f"{p}{q}b{k}", x0 + f * 1330, x0 + f * (1330 + 260 * max(.2, d - t - 1.0)), t + 1.0, max(t + 1.05, d), y0, y0 - 12, z * .92, z * .92, "none", False) + VUELA(f"{p}{q}b{k}a", d, .15 + .012 * k, 0, 8)
        _CANTOS.extend((round(ST[p] + t + .1 + k * .24, 3), b, .8, f * (-.5 + k * .4)) for k in range(3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 32 · cantando (la misma rama del principio, otra vez llena, con Yápankam)
def s32():
    p = "s32"; d = DUR[p]; todas = FILA + (("guacamayo", 905, 500, 1.2, -1), ("jilguero", 700, 526, 1.3, 1), ("paloma", 500, 556, 1.25, 1))
    s = FONDO_RAMA(p) + RAMAG(1130, 462, 340, 586, 44, seed=4, brom=False) + RAMAG(-50, 1506, 1130, 1446, 62) + MARCOH(p, "sv_alba", 3, top=False) + scrim(p, 780, 1080, .36, "#06302a")
    s += "".join(AVE(f"{p}a{k}", b, x, y, z, f) + notasv(p, b, x + f * 70 * z, y - 215 * z * AV[b]["s"], 1.35, f"n{k}", dir=f) for k, (b, x, y, z, f) in enumerate(todas))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + DOSJS(p, d) + MARJS(p, d) + "".join(AVEJS(f"{p}a{k}", d, .05 * k, 7) + TRINO(p, f"{p}a{k}", todas[k][0], round(.02 + ((k * 3) % 7) * .1, 3), f"n{k}", .75, todas[k][1], .5, out=False) for k in range(7))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 33 · desde entonces, el Sol y el gigante son enemigos (la luz avanza, él retrocede)
def s33():
    p = "s33"; d = DUR[p]
    s = defs(p, "sv_ocaso") + sky(p) + DOSEL(p, "sv_ocaso", 1180, 83, None, layers=(0, 1, 2), step=130) + '<path d="M-60 1720 Q540 1650 1140 1720 L1140 1980 L-60 1980Z" fill="#1a1430"/>'
    s += f'<linearGradient id="{p}-lx" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffe9a0" stop-opacity=".95"/><stop offset=".62" stop-color="#ffb84a" stop-opacity=".55"/><stop offset="1" stop-color="#ffb84a" stop-opacity="0"/></linearGradient><g class="{p}-lx"><rect x="-1100" y="-60" width="1700" height="2040" fill="url(#{p}-lx)"/></g>' + f'<g class="{p}-so">{SOLR(p, 200, 1130, 250)}{ETSA(f"{p}a", p, 200, 1840, 1.9, face="side", ojo="firme", sol=0)}</g>'
    s += MV(f"{p}w", IWIA(f"{p}i", p, 0, 0, 1.55, -1, ojo="furia", boca="abierta", bolsa=False, tint="dusk")) + scrim(p, 790, 1080, .5, "#3a140c")
    js = CAM(p, 1.0, 1.05, 0, 0, 0, 0) + DOSJS(p, d, 10, (0, 1, 2)) + FT(f".{p}-lx", {"x": -240}, {"x": 330, "duration": 2.2, "ease": "sine.inOut"}, .2) + FT(f".{p}-ry", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 34, "duration": d, "ease": "none"}, 0) + PULSE(f".{p}-sg", d, .7, .6) + FT(f"#{p}w-mv", {"x": 740, "y": 1900}, {"x": 960, "y": 1910, "duration": 1.9, "ease": "sine.inOut"}, .35)
    js += FT(f"#{p}i-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -118, "duration": .8, "ease": "power2.out"}, .4) + IWJS(f"{p}i", d, .6, 2) + FT(f"#{p}i-jw", {"y": -8}, {"y": 16, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 6}, 0) + QUIETO(f"{p}a", d, (1.0,)) + FT(f".{p}-so", {"x": -30}, {"x": 40, "duration": d, "ease": "sine.out"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · y cada amanecer, la selva canta
def s34():
    p = "s34"; d = DUR[p]
    s = defs(p, "sv_alba") + sky(p) + f'<g class="{p}-sa">{SOLR(p, 540, 640, 150, 16, ("#ffd24a", "#ffb02e", "#fff0a8"))}</g>' + DOSEL(p, "sv_alba", 960, 87, None, step=170) + JEA(p, 820, 1500, .5) + scrim(p, 780, 1080, .42, "#0a3a34") + MARCOH(p, "sv_alba", 13, top=False)
    ban = (("guacamayo", -200, 560, .62), ("guacamayo", -330, 640, .56), ("loro", -120, 1260, .8), ("tangara", -420, 1200, .8), ("jilguero", -260, 1350, .95), ("tucan", -520, 480, .6), ("paloma", -60, 1420, .9)); s += "".join(MV(f"{p}v{k}", AVEV(f"{p}v{k}a", b)) for k, (b, *_) in enumerate(ban)) + AVE(f"{p}t", "tucan", 250, 1690, 1.5, 1) + notasv(p, "tucan", 480, 1360, 1.3, "n0") + RAMAG(-50, 1712, 520, 1690, 46, seed=9, brom=False)
    js = CAM(p, 1.06, 1.0, 0, 0, 0, 0) + DOSJS(p, d) + MARJS(p, d) + FT(f".{p}-sa", {"y": 330}, {"y": 0, "duration": 1.9, "ease": "power2.out"}, 0) + FT(f".{p}-ry", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 26, "duration": d, "ease": "none"}, 0) + FT(f".{p}-hu", {"y": 10}, {"y": -18, "duration": d, "ease": "sine.out"}, 0) + AVEJS(f"{p}t", d) + TRINO(p, f"{p}t", "tucan", .5, "n0", .8, 250) + TRINO(p, f"{p}t", "tucan", 1.75, None, .8, 250)
    js += "".join(MOVE(f"{p}v{k}", x0, x0 + 1250, 0, d, y0, y0 - 150, z, z) + VUELA(f"{p}v{k}a", d, .16 + (k % 3) * .02, .03 * k) for k, (b, x0, y0, z) in enumerate(ban))
    _CANTOS.extend((round(ST[p] + t, 3), b, .5, x) for t, b, x in ((.15, "loro", -.5), (.9, "tangara", .4), (1.2, "jilguero", .1), (1.5, "guacamayo", -.3), (2.05, "tangara", .5), (2.3, "loro", 0)))
    return wrap(p, s, js)
