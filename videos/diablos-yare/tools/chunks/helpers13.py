

# =========================================================== EP. 19 (2.ª parte): custodia, iglesia de Yare, pueblo en fiesta, sacerdote, familia
def custodia(i, x=0, y=0, s=1.0, rays=True, glow=True, p=None, gold="#f2c14e", dk="#b5873a"):
    """custodia (ostensorio): sol de oro con hostia blanca, tallo y base; el sol = (0,0). Rayos {i}-rays (giran), brillo {i}-gl, hostia {i}-host"""
    g = f'<g id="{i}-w"><g id="{i}" transform="translate({x},{y}) scale({s})">'
    if glow and p: g += f'<circle id="{i}-gl" cx="0" cy="0" r="300" fill="url(#{p}-gold)" opacity=".75"/>'
    if rays:
        g += f'<g id="{i}-rays">' + "".join(f'<path transform="rotate({k * 15})" d="M-{6 if k % 2 else 9} -70 L0 -{150 if k % 2 == 0 else 112} L{6 if k % 2 else 9} -70Z" fill="{gold}" stroke="{dk}" stroke-width="2"/>' for k in range(24)) + '</g>'
    g += (f'<circle r="72" fill="{gold}" stroke="{dk}" stroke-width="5"/><circle r="60" fill="none" stroke="#fff3c0" stroke-width="4" stroke-dasharray="2 9" stroke-linecap="round"/>'
          f'<circle id="{i}-host" r="42" fill="#fffdf4"/><circle r="42" fill="none" stroke="{dk}" stroke-width="4"/><path d="M-4 -26 h8 v14 h14 v8 h-14 v26 h-8 v-26 h-14 v-8 h14z" fill="{gold}" opacity=".85"/>'
          f'<rect x="-9" y="70" width="18" height="86" rx="5" fill="{gold}" stroke="{dk}" stroke-width="3"/><ellipse cx="0" cy="104" rx="22" ry="12" fill="{gold}" stroke="{dk}" stroke-width="3"/>'
          f'<path d="M-44 190 Q0 152 44 190 L52 202 Q0 208 -52 202Z" fill="{gold}" stroke="{dk}" stroke-width="3"/><circle cx="0" cy="-76" r="0" fill="{gold}"/></g></g>')
    return g

def _tile(x0, y0, x1, y1, col, dk, n=7):
    return f'<path d="M{x0} {y0} L{x1} {y0} L{x1 + 16} {y1} L{x0 - 16} {y1}Z" fill="{col}"/>' + "".join(f'<path d="M{x0 - 16 * k / n:.0f} {y0 + (y1 - y0) * k / n:.0f} L{x1 + 16 * k / n:.0f} {y0 + (y1 - y0) * k / n:.0f}" stroke="{dk}" stroke-opacity=".5" stroke-width="3"/>' for k in range(1, n))

def iglesia_yare(p, x, y, s=1.0, wall="#f6efdc", trim="#d9a441", roof="#b5522f", door="#5a3a22", open_=False, cls="ig"):
    """iglesia colonial de frente con espadaña y campana; (x,y) = centro del pie de la fachada (≈ 560 de ancho, 640 de alto)"""
    g = f'<g class="{p}-{cls}" transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="8" rx="330" ry="22" fill="#000" opacity=".22"/>'
    g += f'<rect x="-250" y="-300" width="500" height="300" fill="{wall}"/><rect x="-250" y="-300" width="40" height="300" fill="#000" opacity=".06"/><rect x="-250" y="-30" width="500" height="30" fill="{trim}" opacity=".55"/>'
    g += f'<path d="M-270 -296 L0 -388 L270 -296Z" fill="{wall}" stroke="{trim}" stroke-width="10" stroke-linejoin="round"/><path d="M0 -388 L270 -296 L270 -300 L12 -380Z" fill="#000" opacity=".1"/><circle cx="0" cy="-330" r="20" fill="#2a3a5a" stroke="{trim}" stroke-width="6"/>'
    g += f'<rect x="-100" y="-560" width="200" height="190" fill="{wall}" stroke="{trim}" stroke-width="6"/><path d="M-100 -560 L-70 -600 L70 -600 L100 -560Z" fill="{wall}" stroke="{trim}" stroke-width="6"/><path d="M-60 -600 L-34 -640 L34 -640 L60 -600Z" fill="{wall}" stroke="{trim}" stroke-width="6"/>'
    g += f'<path d="M-6 -690 h12 v34 h-12z M-22 -672 h44 v10 h-44z" fill="{trim}"/><rect x="-100" y="-380" width="200" height="14" fill="{trim}" opacity=".6"/>'
    for sx in (-1, 1):
        g += f'<path d="M{sx * 50 - 30} -430 L{sx * 50 - 30} -520 Q{sx * 50} -556 {sx * 50 + 30} -520 L{sx * 50 + 30} -430Z" fill="#241a2e"/>'
    g += f'<g id="{p}-bell"><path d="M-22 -440 Q-24 -480 0 -490 Q24 -480 22 -440Z" fill="#c8963a"/><circle cx="0" cy="-436" r="6" fill="#6a4814"/></g>'
    g += f'<path d="M-58 0 L-58 -140 Q0 -204 58 -140 L58 0Z" fill="{trim}"/>'
    g += f'<path d="M-46 0 L-46 -134 Q0 -188 46 -134 L46 0Z" fill="{"#ffcf7a" if open_ else door}"/>'
    if not open_: g += f'<path d="M0 -176 L0 0 M-46 -80 L46 -80" stroke="#2a1a10" stroke-width="4"/><circle cx="-12" cy="-60" r="4" fill="#d9a441"/><circle cx="12" cy="-60" r="4" fill="#d9a441"/>'
    for sx in (-1, 1):
        g += f'<path d="M{sx * 160 - 20} -100 L{sx * 160 - 20} -190 Q{sx * 160} -222 {sx * 160 + 20} -190 L{sx * 160 + 20} -100Z" fill="#2c4468" stroke="{trim}" stroke-width="6"/>'
    g += f'<path d="M-130 0 L130 0 L150 14 L-150 14Z" fill="#d8ccb2"/><path d="M-110 14 L110 14 L130 28 L-130 28Z" fill="#c8bca0"/>'
    return g + '</g>'

def casas(p, y, seed=3, x0=-60, x1=1140, hmin=150, hmax=250, wmin=170, wmax=270, op=1.0, cls="cas"):
    """hilera de casas coloniales de pueblo (de frente, pies en y): paredes de colores, tejado de teja, ventanas con postigos y puertas"""
    r = R(seed); WALLS = ["#f2e6c8", "#e8c27a", "#eab09a", "#8fc4bc", "#a9c8e8", "#f6efdc", "#d9a8b8", "#c8d890"]; o = ""; x = x0
    while x < x1:
        w = r.randint(wmin, wmax); h = r.randint(hmin, hmax); wc = r.choice(WALLS); ro = r.choice(["#b5522f", "#a8452f", "#c4623c"])
        o += f'<g class="{p}-{cls}" opacity="{op}"><rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="{wc}"/><rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="#000" opacity=".04"/><rect x="{x}" y="{y - 24}" width="{w}" height="24" fill="#000" opacity=".1"/>'
        o += _tile(x - 6, y - h - 4, x + w + 6, y - h - 52, ro, "#5a2a18", 5)
        nwin = 2 if w > 200 else 1; doorx = x + w * (.5 if nwin == 1 else .34)
        o += f'<rect x="{doorx - 24:.0f}" y="{y - 120}" width="48" height="120" rx="2" fill="#5a3a22"/><path d="M{doorx:.0f} {y - 120} L{doorx:.0f} {y}" stroke="#2a1a10" stroke-width="3"/>'
        for q in range(nwin):
            wx = x + w * (.78 if nwin == 2 else .2) if q == 0 else x + w * .12
            if nwin == 2 and q == 1: wx = x + w * .1
            o += f'<rect x="{wx:.0f}" y="{y - h + 40}" width="46" height="62" fill="#2c4468"/><rect x="{wx - 12:.0f}" y="{y - h + 40}" width="12" height="62" fill="#3a8a5a"/><rect x="{wx + 46:.0f}" y="{y - h + 40}" width="12" height="62" fill="#3a8a5a"/><rect x="{wx - 4:.0f}" y="{y - h + 102}" width="54" height="7" fill="#6a4426"/>'
        o += '</g>'; x += w + r.randint(-6, 8)
    return o

def banderines(p, x0, y0, x1, y1, n=14, sag=44, cls="ban", seed=2, cols=("#e8453a", "#f2c14e", "#3a7ad8", "#fff3d6", "#3aa86a"), size=46):
    """cuerda con banderines triangulares colgando entre (x0,y0) y (x1,y1): cada banderín = <g transform><g class=\"{p}-{cls}\">"""
    r = R(seed); o = f'<path d="M{x0} {y0} Q{(x0 + x1) / 2} {(y0 + y1) / 2 + sag * 2} {x1} {y1}" stroke="#4a3a2a" stroke-width="3" fill="none"/>'
    for k in range(n):
        t = (k + .5) / n; xx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * (x0 + x1) / 2 + t * t * x1; yy = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * ((y0 + y1) / 2 + sag * 2) + t * t * y1
        o += f'<g transform="translate({xx:.0f},{yy:.0f})"><g class="{p}-{cls}"><path d="M-{size * .5:.0f} 0 L{size * .5:.0f} 0 L0 {size * 1.1:.0f}Z" fill="{cols[k % len(cols)]}"/></g></g>'
    return o

def BG_YARE(p, pal="fiesta", seed=3, hz=1080, sun_xy=None, church=None, ban=True, scr=.5, houses=True, cob=True, far=True):
    """pueblo de Yare en día de fiesta: cielo, cerros, casas coloniales (.cas), iglesia opcional (church=(x,y,s)), plaza empedrada (.cob) y banderines (.ban); scrim tras los subtítulos.
    pal: fiesta|tarde|amber|dusk (los colores de casas/cerros toman el tinte de la paleta)"""
    c = PAL[pal]; tn = c["tint"]; r = R(seed)
    s = defs(p, pal) + sky(p, pal)
    if sun_xy: s += sun(p, *sun_xy)
    s += clouds(p, seed + 3, [250, 430, 600], "#ffffff", .5 if pal in ("fiesta", "tarde") else .12)
    hl = {"fiesta": [("#6fae8a", 250, "#cfe8c0"), ("#4a8f6a", 170, "#a8d49a")], "tarde": [("#5a8a6a", 250, "#e8d49a"), ("#3f7458", 170, "#c8b87a")],
          "amber": [("#3a2412", 250, "#a86a2a"), ("#2a180a", 170, "#8a5018")], "dusk": [("#5a3a5a", 250, "#f2b08a"), ("#3a2a44", 170, "#c97a6a")]}[pal]
    inner = mountains(p, hz - 90, hl) + hills(p, hz - 30, {"fiesta": "#3f7a52", "tarde": "#376a4a", "amber": "#1a0e08", "dusk": "#2a1c30"}[pal], seed + 2, 40)
    if houses:
        inner += casas(p, hz + 10, seed + 4, -60, 1140, 110, 170, 150, 220, .78, "cas0") + casas(p, hz + 74, seed + 5, -80, 1160, 150, 240, 170, 270, 1.0, "cas")
    if church: inner += iglesia_yare(p, *church, open_=False)
    s += f'<g filter="url(#{p}-t-{tn})">{inner}</g>' if tn and pal in ("tarde",) else inner
    gcol = {"fiesta": ("#b8a584", "#8a7a5c"), "tarde": ("#a8906a", "#6a5238"), "amber": ("#3a2412", "#150b06"), "dusk": ("#4a3848", "#1a1220")}[pal]
    s += f'<defs><linearGradient id="{p}-pl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{gcol[0]}"/><stop offset="1" stop-color="{gcol[1]}"/></linearGradient></defs><rect y="{hz + 74}" width="1080" height="{1946 - hz - 74}" fill="url(#{p}-pl)"/>'
    if cob:
        cc = {"fiesta": ("#c8b68e", "#b6a47c", "#a89570"), "tarde": ("#b89a6a", "#a8895a", "#987a4c"), "amber": ("#4a2c14", "#3a2210", "#2a180a"), "dusk": ("#5a4658", "#4a3848", "#3a2a38")}[pal]
        s += empedrado(p, hz + 120, 1940, seed, cc, {"fiesta": "#efe3c4", "tarde": "#e8cf9a", "amber": "#a86a2a", "dusk": "#a08aa0"}[pal], -40, 1120, gcol[1], 10, 40)
    if ban:
        bc = ("#e8453a", "#f2c14e", "#3a7ad8", "#fff3d6", "#3aa86a") if pal in ("fiesta", "tarde") else ("#c8602a", "#d9a441", "#8a4a2a", "#e8c8a0", "#9a5a2a")
        s += banderines(p, -20, 600, 1100, 640, 16, 52, "ban", seed, bc, 52) + banderines(p, -20, 700, 1100, 690, 16, 40, "ban", seed + 1, bc[::-1], 46)
    if scr: s += scrim(p, 740, 1130, scr, "#101830" if pal in ("fiesta", "tarde") else "#0c0806")
    return s

def BGYJS(p, d, ban=True, sway=5):
    """vida de fondo de BG_YARE: banderines al viento, nubes que derivan, cerros en parallax"""
    js = FT(f".{p}-cl", {"x": -50}, {"x": 50, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-mt0", {"x": -14}, {"x": 14, "duration": d, "ease": "none"}, 0) + FT(f".{p}-mt1", {"x": 10}, {"x": -10, "duration": d, "ease": "none"}, 0)
    if ban: js += FT(f".{p}-ban", {"rotation": -sway, "svgOrigin": "0 0"}, {"rotation": sway, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.2)), "stagger": .06}, 0)
    return js

def maraca(x, y, s=1.0, rot=0, cls=None, col="#d9a441", pat="#c8201a"):
    """maraca de calabaza con mango y flecos"""
    c = f' class="{cls}"' if cls else ""
    return (f'<g{c} transform="translate({x},{y}) rotate({rot}) scale({s})"><rect x="-6" y="0" width="12" height="70" rx="5" fill="#6a4426"/><ellipse cx="0" cy="-40" rx="38" ry="52" fill="{col}"/><ellipse cx="-10" cy="-52" rx="12" ry="22" fill="#fff" opacity=".22"/>'
            f'<path d="M-34 -52 Q0 -26 34 -52 M-36 -30 Q0 -4 36 -30" stroke="{pat}" stroke-width="7" fill="none"/><circle cx="0" cy="-70" r="7" fill="{pat}"/><path d="M-10 70 l-6 22 M0 70 l0 26 M10 70 l6 22" stroke="{pat}" stroke-width="4" stroke-linecap="round"/></g>')

def sacerdote(i, p, x, y, s=1.0, face="front", state="calm", flip=1, tint=None, **kw):
    """sacerdote con alba blanca y capa pluvial dorada (Corpus Christi); rig de person ({i}-aL/-aR para alzar los brazos)"""
    gold, gdk = "#e8c25a", "#b5873a"
    bx = (f'<path d="M-46 -226 L46 -226 L74 -6 Q0 14 -74 -6Z" fill="#f6f1e6"/><path d="M-46 -226 L-8 -226 L-24 -4 L-74 -6Z M46 -226 L8 -226 L24 -4 L74 -6Z" fill="{gold}"/>'
          f'<path d="M-46 -226 Q-60 -150 -74 -6 M46 -226 Q60 -150 74 -6" stroke="{gdk}" stroke-width="5" fill="none"/><path d="M-30 -220 Q-40 -120 -50 -12 M30 -220 Q40 -120 50 -12" stroke="#fff3c0" stroke-width="6" fill="none" stroke-dasharray="3 12" stroke-linecap="round"/>'
          f'<path d="M-9 -214 h18 v30 h28 v16 h-28 v70 h-18 v-70 h-28 v-16 h28z" fill="#fff3c0" opacity=".0"/><path d="M-16 -230 L0 -208 L16 -230" stroke="{gdk}" stroke-width="6" fill="none"/>')
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#d9b18f", hair="#e0ddd6", shirt=gold, pants="#f6f1e6", flip=flip, tint=tint, old=True, bext=bx, **kw)

def hisopo(x, y, s=1.0, rot=0, cls=None):
    """hisopo (aspersorio) de agua bendita: mango de plata con bola agujereada"""
    c = f' class="{cls}"' if cls else ""
    return f'<g{c} transform="translate({x},{y}) rotate({rot}) scale({s})"><rect x="-5" y="0" width="10" height="120" rx="4" fill="#c8ccd4" stroke="#7a808c" stroke-width="2"/><circle cx="0" cy="-8" r="22" fill="#d8dce4" stroke="#7a808c" stroke-width="3"/>' + "".join(f'<circle cx="{dx}" cy="{dy - 8}" r="2.6" fill="#7a808c"/>' for dx, dy in ((-9, -8), (8, -10), (0, 6), (-4, -18), (10, 4))) + '</g>'

def gotas_agua(p, x, y, n=12, seed=3, cls="gw", spread=180, rise=140, col="#bfe4ff"):
    """gotas de agua bendita que salen de (x,y) en abanico"""
    r = R(seed); o = ""
    for k in range(n):
        o += f'<g transform="translate({x + r.randint(-14, 14)},{y})"><g class="{p}-{cls}" opacity="0"><path d="M0 -10 Q8 2 0 10 Q-8 2 0 -10Z" fill="{col}" stroke="#fff" stroke-width="1.5"/></g></g>'
    return o

def GOTASJS(p, t0, n=12, seed=3, cls="gw", spread=190, rise=150, fall=260, dur=1.1, stagger=.07):
    r = R(seed); js = ""
    for k in range(n):
        dx = r.randint(-spread, spread); js += FT(f".{p}-{cls}:nth-child(1)", {"opacity": 0}, {"opacity": 0, "duration": .01}, 0) if False else ""
    return (FT(f".{p}-{cls}", {"opacity": 0, "x": 0, "y": 0}, {"opacity": 1, "duration": .12, "ease": "none", "stagger": stagger, "immediateRender": True}, t0)
            + FT(f".{p}-{cls}", {"x": 0, "y": 0}, {"x": spread * .7, "y": fall, "duration": dur, "ease": "power1.in", "stagger": stagger, "immediateRender": False}, t0)
            + TO(f".{p}-{cls}", {"opacity": 0, "duration": .2, "stagger": stagger}, round(t0 + dur - .1, 3)))

def NINO(i, p, x, y, s=1.0, tint=None, state="calm", flip=1, face="front"):
    return person(i, p, x, y, s * .62, "kid", face, state, hat=False, skin="#c18a68", hair="#1a1410", shirt="#e8c25a", pants="#3a4a6a", skirt=None, tint=tint, flip=flip, kidk=True)

def PADRE(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#b07a55", hair="#16100c", shirt="#f1e9d6", pants="#3a4458", mustache=True, tint=tint, flip=flip, **kw)

def MAMA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#c18a68", hair="#1a1410", shirt="#f1e9d6", skirt="#3a6a8a", hairstyle="bun", apron="#e8d8b0", tint=tint, flip=flip, **kw)

def cuna(i, p, x, y, s=1.0, tint=None, pale=True):
    """cuna de madera con un bebé envuelto en una manta ({i}-baby sube y baja al respirar); (x,y) = centro del suelo"""
    skin = "#e8c4a8" if pale else "#d9a581"
    g = f'<g transform="translate({x},{y}) scale({s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + '><ellipse cx="0" cy="8" rx="190" ry="16" fill="#000" opacity=".3"/>'
    g += '<path d="M-150 -40 Q-120 28 -70 12 L70 12 Q120 28 150 -40Z" fill="#6a4426"/><path d="M-150 -40 Q-110 -14 -70 -14 L70 -14 Q110 -14 150 -40" fill="#7a5232"/>'
    g += f'<g id="{i}-baby"><ellipse cx="-20" cy="-44" rx="108" ry="44" fill="#f6f1e6"/><path d="M-100 -50 Q-20 -80 70 -52" stroke="#d8cdb4" stroke-width="5" fill="none"/><circle cx="-92" cy="-66" r="34" fill="{skin}"/><path d="M-110 -80 Q-92 -100 -72 -84" stroke="#2a1c14" stroke-width="5" fill="none"/><path d="M-106 -64 Q-98 -58 -90 -64 M-86 -64 Q-78 -58 -70 -64" stroke="#2a1c14" stroke-width="3.4" fill="none" stroke-linecap="round"/><path d="M-96 -48 Q-88 -42 -80 -48" stroke="#a8503a" stroke-width="3" fill="none" stroke-linecap="round"/></g>'
    g += '<path d="M-150 -40 L-150 -170 M-110 -34 L-110 -150 M-70 -30 L-70 -140 M-30 -28 L-30 -134 M30 -28 L30 -134 M70 -30 L70 -140 M110 -34 L110 -150 M150 -40 L150 -170" stroke="#8a5a30" stroke-width="9" stroke-linecap="round" opacity=".0"/>'
    g += '<path d="M-150 -170 Q0 -190 150 -170" stroke="#8a5a30" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M-150 -40 L-150 -170 M150 -40 L150 -170" stroke="#8a5a30" stroke-width="12" stroke-linecap="round"/>'
    g += '<path d="M-150 -40 Q-150 -30 -140 -22 M150 -40 Q150 -30 140 -22" stroke="#6a4426" stroke-width="10" fill="none"/>'
    return g + '</g>'

def manos_suelo(i, x, y, s=1.0, skin="#a96a48", dk="#7a4430", cuff="#c8201a", trim="#f2c14e"):
    """dos manos de hombre apoyadas en el suelo con las palmas hacia abajo, vistas de frente, con puños de traje rojo, cicatriz y una pulsera de cuentas con cruz (las manos del padre). Origen = centro entre ambas"""
    def mano(sx):
        g = f'<g transform="scale({sx},1)"><rect x="-70" y="-190" width="78" height="120" rx="14" fill="{cuff}"/><rect x="-70" y="-100" width="78" height="14" fill="{trim}"/><rect x="-66" y="-84" width="70" height="36" rx="10" fill="{skin}"/>'
        g += f'<path d="M-62 -46 Q-70 -4 -62 14 Q-40 24 -6 18 Q8 4 4 -46Z" fill="{skin}"/><path d="M-62 -46 Q-70 -4 -62 14 Q-40 24 -6 18 Q8 4 4 -46Z" fill="#000" opacity=".1"/>'
        g += "".join(f'<rect x="{-62 + k * 15}" y="{-2 + (3 if k in (0, 3) else 0)}" width="13" height="{44 - (6 if k in (0, 3) else 0)}" rx="6.5" fill="{skin}"/>' for k in range(4)) + f'<rect x="-76" y="-24" width="13" height="34" rx="6.5" fill="{skin}" transform="rotate(-20 -70 -10)"/>'
        g += f'<path d="M-40 -66 l14 18 M-34 -70 l12 14" stroke="#e8c4a8" stroke-width="4" stroke-linecap="round" opacity=".9"/><path d="M-30 -80 Q-34 -76 -34 -70" stroke="#e8c4a8" stroke-width="3" fill="none"/>'
        g += f'<path d="M-68 -78 Q-30 -66 6 -78" stroke="#6a4426" stroke-width="8" fill="none" stroke-dasharray="0 10" stroke-linecap="round"/><path d="M-60 -62 h6 v12 h-6z" fill="#f6e8c8"/></g>'
        return g
    return f'<g id="{i}" transform="translate({x},{y}) scale({s})"><g transform="translate(-96,0)">{mano(1)}</g><g transform="translate(96,0)">{mano(-1)}</g></g>'

def manos_unidas(i, x, y, s=1.0, skin="#a96a48", kid="#c18a68", cuff="#f1e9d6"):
    """la mano grande de un padre que envuelve la mano pequeña de su hijo (recuerdo cálido); origen = centro de las manos"""
    g = f'<g id="{i}" transform="translate({x},{y}) scale({s})">'
    g += f'<rect x="-250" y="-50" width="190" height="120" rx="20" fill="{cuff}"/><rect x="-80" y="-44" width="40" height="108" fill="{skin}"/>'
    g += f'<path d="M-70 -46 Q-20 -90 70 -66 Q120 -50 110 -10 Q104 40 40 56 Q-30 74 -70 62Z" fill="{skin}"/><path d="M-70 -46 Q-20 -90 70 -66 Q120 -50 110 -10 Q104 40 40 56 Q-30 74 -70 62Z" fill="#000" opacity=".1"/>'
    g += f'<path d="M-40 -38 Q10 -64 60 -48" stroke="#e8c4a8" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M-60 -72 Q-20 -96 20 -86" stroke="#6a4426" stroke-width="9" fill="none" stroke-dasharray="0 11" stroke-linecap="round"/>'
    g += f'<ellipse cx="120" cy="6" rx="30" ry="34" fill="{kid}"/><rect x="30" y="-6" width="104" height="26" rx="12" fill="{kid}"/>'
    g += "".join(f'<rect x="{40 + k * 3}" y="{-40 + k * 20}" width="86" height="24" rx="12" fill="{skin}"/>' for k in range(4)) + '</g>'
    return g

def globo_patrimonio(p, cx, cy, r=250, cls="gp"):
    """globo terráqueo dorado con ramas de laurel: patrimonio de la humanidad (genérico, sin logotipos)"""
    g = f'<g class="{p}-{cls}"><circle cx="{cx}" cy="{cy}" r="{r + 90}" fill="url(#{p}-gold)" opacity=".5"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="#2a64a8"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}-skin)"/>'
    for ex, ey, rx, ry, rot in ((-.28, -.2, .34, .2, -20), (.2, -.3, .3, .16, 12), (-.1, .22, .22, .3, 8), (.4, .18, .16, .2, -10)):
        g += f'<ellipse cx="{cx + ex * r:.0f}" cy="{cy + ey * r:.0f}" rx="{rx * r:.0f}" ry="{ry * r:.0f}" fill="#4aa86a" transform="rotate({rot} {cx + ex * r:.0f} {cy + ey * r:.0f})"/>'
    g += "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="{r * k:.0f}" ry="{r}" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="3"/>' for k in (.35, .7)) + "".join(f'<path d="M{cx - r} {cy + r * k:.0f} Q{cx} {cy + r * k + 30:.0f} {cx + r} {cy + r * k:.0f}" stroke="#fff" stroke-opacity=".25" stroke-width="3" fill="none"/>' for k in (-.5, 0, .5))
    g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#f2c14e" stroke-width="12"/>'
    for sx in (-1, 1):
        for k in range(11):
            a = math.radians(110 + k * 14.5); lx = cx + sx * (r + 52) * math.cos(a) * -1 * 1; ly = cy - (r + 52) * math.sin(a) * -1
            lx = cx + sx * (r + 54) * math.sin(math.radians(20 + k * 14)); ly = cy + (r + 54) * math.cos(math.radians(20 + k * 14))
            g += f'<ellipse cx="{lx:.0f}" cy="{ly:.0f}" rx="12" ry="28" fill="#f2c14e" stroke="#b5873a" stroke-width="3" transform="rotate({sx * (20 + k * 14 - 90) + 90 - 90} {lx:.0f} {ly:.0f})"/>'
    return g + '</g>'

def cruz_svg(x, y, s=1.0, col="#fff3d6", st="#2a0e0a", cls=None):
    c = f' class="{cls}"' if cls else ""
    return f'<g{c} transform="translate({x},{y}) scale({s})"><path d="M-14 -70 h28 v36 h36 v28 h-36 v100 h-28 v-100 h-36 v-28 h36z" fill="{col}" stroke="{st}" stroke-width="4" stroke-linejoin="round"/></g>'
