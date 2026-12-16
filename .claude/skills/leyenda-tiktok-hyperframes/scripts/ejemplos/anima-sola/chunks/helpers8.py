
# =========================================================== AYUDANTES · EP. 15 (El Ánima Sola)
def ANI(i, p, face="front", flip=1, sil=False, eyes_on=False, flames=True, tint=None, tears=True, glow=True, r_glow=380, chains=True):
    """el Ánima Sola dibujada en (0,0) a escala 1 dentro de un envoltorio MV (muévela con MOVE/PLACE)"""
    return MV(i, anima(i, p, 0, 0, 1.0, flip, face, tint, sil, eyes_on, flames, chains, glow, r_glow, tears))

def AFL(i, d, per=.22, ph=0.0, front=True):
    """parpadeo de las llamas del ánima: traseras (-fa/-fb/-fc, base en y=-18) y delanteras (-ga/-gb, base en y=-4)"""
    js = ""
    for k, (idn, pr) in enumerate((("fa", per * 1.25), ("fb", per), ("fc", per * .8))):
        js += FT(f"#{i}-{idn}", {"scaleY": .88, "scaleX": 1.05, "svgOrigin": "0 -18"}, {"scaleY": 1.14, "scaleX": .93, "duration": pr, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / pr)), "immediateRender": True}, round(ph + k * .06, 3))
    if front:
        for k, (idn, pr) in enumerate((("ga", per * .9), ("gb", per * .7))):
            js += FT(f"#{i}-{idn}", {"scaleY": .86, "scaleX": 1.05, "svgOrigin": "0 -4"}, {"scaleY": 1.16, "scaleX": .94, "duration": pr, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / pr)), "immediateRender": True}, round(ph + k * .05, 3))
    return js

def AIDLE(i, d, arms=True, hair=True, per=2.6):
    """el ánima en reposo: respira, el cabello se mece y las cadenas rotas cuelgan y se balancean"""
    js = FT(f"#{i}-chL", {"rotation": -9, "svgOrigin": "-132 -438"}, {"rotation": 9, "duration": per * .45, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * .45)))}, 0)
    js += FT(f"#{i}-chR", {"rotation": 9, "svgOrigin": "132 -438"}, {"rotation": -9, "duration": per * .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * .5)))}, 0)
    if hair: js += FT(f"#{i}-hairb", {"skewX": -2.2, "svgOrigin": "0 -404"}, {"skewX": 2.2, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)
    if arms:
        js += FT(f"#{i}-aL", {"rotation": -2.4, "svgOrigin": "-40 -312"}, {"rotation": 2.4, "duration": per * 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * 1.1)))}, 0)
        js += FT(f"#{i}-aR", {"rotation": 2.4, "svgOrigin": "40 -312"}, {"rotation": -2.4, "duration": per * 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * 1.2)))}, 0)
    return js

def AGLOW(i, d, lo=.7, hi=1.0, per=.5, seed=3): return FLK(f"#{i}-glow", d, lo, hi, per, seed)

def CFLICK(i, d, h=70, seed=2, per=.13):
    """vela de candela(): la llama vibra y el brillo parpadea (llama {i}-fl con base en y=-h-6; brillo {i}-lg)"""
    return (FT(f"#{i}-fl", {"scaleY": .86, "scaleX": 1.06, "svgOrigin": f"0 {-h - 6}"}, {"scaleY": 1.16, "scaleX": .92, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "immediateRender": False}, 0)
            + FLK(f"#{i}-lg", d, .55, 1.0, per, seed))

def COUT(i, t, h=70, smoke=True):
    """la vela se apaga a t: la llama y el brillo caen, sube un hilo de humo"""
    js = TO(f"#{i}-fl", {"opacity": 0, "scaleY": .2, "svgOrigin": f"0 {-h - 6}", "duration": .14, "ease": "power2.in"}, round(t, 3)) + TO(f"#{i}-lg", {"opacity": 0, "duration": .25}, round(t, 3))
    if smoke: js += FT(f"#{i}-sm", {"opacity": 0, "y": 0}, {"opacity": .75, "y": -34, "duration": .45, "ease": "power1.out", "immediateRender": False}, round(t + .05, 3)) + TO(f"#{i}-sm", {"opacity": 0, "y": -90, "duration": 1.0, "ease": "power1.in"}, round(t + .5, 3))
    return js

def CON(i, t, h=70, op=1.0):
    """la vela se enciende a t"""
    return (FT(f"#{i}-fl", {"opacity": 0, "scaleY": .1, "svgOrigin": f"0 {-h - 6}"}, {"opacity": op, "scaleY": 1, "duration": .25, "ease": "back.out(2)", "immediateRender": False}, round(t, 3))
            + FT(f"#{i}-lg", {"opacity": 0}, {"opacity": .9, "duration": .4, "ease": "power1.out", "immediateRender": False}, round(t, 3)))

def TORB(p, d, cls="tb", sp=300, wob=10):
    """remolino: los aros giran (corren las rayas) y tiemblan de lado a lado"""
    return (FT(f".{p}-{cls}", {"strokeDashoffset": 0}, {"strokeDashoffset": -sp, "duration": d, "ease": "none", "stagger": .06}, 0)
            + FT(f".{p}-{cls}", {"x": -wob}, {"x": wob, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .7)), "stagger": .08}, 0))

def VIUDA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """la viuda de Miranda: anciana de luto, pañuelo oscuro y moño canoso"""
    return person(i, p, x, y, s, kind="woman", face=face, state=state, hat=False, skin="#c08f70", hair="#9d9a98", shirt="#2c2832", skirt="#17151d", hairstyle="bun", scarf="#1d1a24", old=True, tint=tint, flip=flip, **kw)

def PURGJS(p, d):
    """movimiento del purgatorio: llamas rastreras que arden y brasas que suben"""
    return (FT(f".{p}-fw", {"scaleY": .8, "scaleX": 1.04, "svgOrigin": "540 1920"}, {"scaleY": 1.2, "scaleX": .94, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5)), "stagger": .07}, 0) + EMBERS(p, d, "emb", 420, 2.4, 70))

def HOTWIND(p, t0, d, n=6, y0=1500, cls="hw", col="#ffb870"):
    """rachas de aire caliente: curvas que cruzan la escena (svg, js)"""
    r = R(7); svg = ""
    for k in range(n):
        yy = y0 - k * 120 + r.randint(-30, 30); x0 = r.randint(-200, 100)
        svg += f'<path class="{p}-{cls}" d="M{x0} {yy} q120 -60 240 0 t240 0 t240 0" stroke="{col}" stroke-width="{5 + k % 3}" fill="none" stroke-linecap="round" opacity="0"/>'
    js = FT(f".{p}-{cls}", {"x": -240, "opacity": 0}, {"x": 520, "opacity": .55, "duration": d, "ease": "power1.inOut", "stagger": .18, "immediateRender": False}, t0)
    js += FT(f".{p}-{cls}", {"opacity": .55}, {"opacity": 0, "duration": d * .4, "ease": "power1.in", "stagger": .18, "immediateRender": False}, t0 + d * .6)
    return svg, js

def BG_VOID(p, seed=2, n=14, y0=1060, y1=1800, pal="dark", top="#020104", bot="#16070a"):
    """vacío oscuro (el lugar donde nadie reza): degradado casi negro con un fondo rojizo muy tenue y unas brasas. Trae defs(p)"""
    return (defs(p, pal) + f'<defs><linearGradient id="{p}-vd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient></defs>'
            + f'<rect width="1080" height="1920" fill="url(#{p}-vd)"/>' + (brasas(p, n, seed, 60, 1020, y0, y1) if n else ""))

def cono_luz(p, cx, y0, y1, w0, w1, col="#fff3c0", op=.55, cls="cn"):
    """haz de luz (la salvación) que cae de y0 a y1 ensanchándose de w0 a w1; clase .{p}-{cls}"""
    return (f'<defs><linearGradient id="{p}-{cls}g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient></defs>'
            f'<path class="{p}-{cls}" d="M{cx - w0 / 2} {y0} L{cx + w0 / 2} {y0} L{cx + w1 / 2} {y1} L{cx - w1 / 2} {y1}Z" fill="url(#{p}-{cls}g)"/>')

def punal(i, x, y, s=1.0, rot=0):
    """puñal de traición: hoja, guarda y empuñadura. Punta en (0,0) apuntando hacia abajo antes de rotar; id {i}"""
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"><path d="M-22 -250 L22 -250 L0 0Z" fill="#c9d3e6"/><path d="M0 -250 L0 0 L22 -250Z" fill="#8a97b0"/>'
            f'<rect x="-70" y="-276" width="140" height="28" rx="8" fill="#6a4a1a"/><rect x="-16" y="-420" width="32" height="150" rx="10" fill="#3a1a12"/><circle cx="0" cy="-430" r="24" fill="#6a4a1a"/></g></g>')

def CHISPAS(p, cx, cy, t0, n=8, r=260, cls="sp", dur=.7, seed=4, col="#ffd27a"):
    """chispas que salen disparadas de (cx,cy) (svg, js). Cada chispa lleva su propia clase .{p}-{cls}{k}"""
    rr = R(seed); svg = ""; js = ""
    for k in range(n):
        a = k / n * 6.283 + rr.uniform(-.3, .3); rad = rr.uniform(.6, 1.0) * r
        svg += f'<circle class="{p}-{cls}{k}" cx="{cx}" cy="{cy}" r="{rr.uniform(5, 11):.1f}" fill="{col}" opacity="0"/>'
        js += FT(f".{p}-{cls}{k}", {"x": 0, "y": 0, "opacity": 0}, {"x": math.cos(a) * rad, "y": math.sin(a) * rad + 40, "opacity": 1, "duration": dur * .5, "ease": "power2.out", "immediateRender": False}, round(t0, 3))
        js += TO(f".{p}-{cls}{k}", {"opacity": 0, "duration": dur * .5, "ease": "power1.in"}, round(t0 + dur * .5, 3))
    return svg, js

def MANO_H(i, x, y, rot, s=1.0, skin="#b07a55", dk="#7a4e32", chain=False):
    """mano horizontal (dedos hacia la derecha si rot=90, hacia la izquierda si rot=-90) dentro de MV: {i}-mv > {i}-sc. Muñeca en (0,0) antes de rotar. chain=True: grillete con cadena rota en la muñeca"""
    rig = f'<g transform="rotate({rot})">' + mano_arriba(0, 0, 1.0, 1, skin, dk) + (f'<ellipse cx="0" cy="-8" rx="70" ry="22" fill="#aeb9cf" stroke="#51586a" stroke-width="5"/><path d="M-66 8 Q-80 60 -52 96 M66 8 Q84 56 56 100" stroke="#aeb9cf" stroke-width="7" fill="none" stroke-dasharray="14 8" stroke-linecap="round"/>' if chain else "") + '</g>'
    return MV(i, rig)

def MESA(x, y, w=700, h=70, col="#3a2412"):
    """mesa/repisa de madera vista de frente: tablero con el borde de luz, y patas cortas. (x,y) = centro del borde superior"""
    return (f'<g><rect x="{x - w / 2}" y="{y}" width="{w}" height="{h}" rx="8" fill="{col}"/><rect x="{x - w / 2}" y="{y}" width="{w}" height="10" rx="5" fill="#fff" opacity=".14"/>'
            f'<rect x="{x - w / 2 + 30}" y="{y + h}" width="26" height="240" fill="{col}"/><rect x="{x + w / 2 - 56}" y="{y + h}" width="26" height="240" fill="{col}"/></g>')

def ojos_fuego(p, cx, cy, s=1.0, gap=260, cls="oj"):
    """dos ojos enormes de brasa en la oscuridad (el ánima mirando). Grupo .{p}-{cls}; las pupilas .{p}-{cls}p laten"""
    g = f'<g class="{p}-{cls}" transform="translate({cx},{cy}) scale({s})">'
    for sx in (-1, 1):
        g += (f'<g transform="translate({sx * gap / 2},0)"><circle r="150" fill="url(#{p}-fire)" opacity=".85"/><path d="M-100 0 Q0 -66 100 0 Q0 56 -100 0Z" fill="#12070a" stroke="#ff7a2a" stroke-width="7"/>'
              f'<circle class="{p}-{cls}p" r="36" fill="#ffd27a"/><ellipse rx="9" ry="30" fill="#1a0806"/></g>')
    return g + '</g>'

def MESITA_ON(i, t, op=1.0):
    """enciende la llama de mesita_vela() (base de la llama en y=-206): arranca oculta con SET en t=0"""
    return (SET(f"#{i}-fl", {"opacity": 0}, 0) + SET(f"#{i}-lg", {"opacity": 0}, 0)
            + FT(f"#{i}-fl", {"opacity": 0, "scaleY": .1, "svgOrigin": "0 -206"}, {"opacity": op, "scaleY": 1, "duration": .3, "ease": "back.out(2)", "immediateRender": False}, round(t, 3))
            + FT(f"#{i}-lg", {"opacity": 0}, {"opacity": .8, "duration": .5, "ease": "power1.out", "immediateRender": False}, round(t, 3)))

def MESITA_OUT(i, t):
    return TO(f"#{i}-fl", {"opacity": 0, "scaleY": .2, "svgOrigin": "0 -206", "duration": .14, "ease": "power2.in"}, round(t, 3)) + TO(f"#{i}-lg", {"opacity": 0, "duration": .3}, round(t, 3))

def ALTAR(p, x=250, y=1600, s=1.0, lit=True, ids=("al1", "al2", "al3")):
    """altar del ánima: mesa baja con la estampa (marco con el ánima pintada) y tres velas (ids al1..al3, h=70, s=1.0). Devuelve el svg; las velas son candela(...)"""
    g = ""
    g += MESA(x, y, 440 * s, 60 * s, "#3a2412")
    g += (f'<g transform="translate({x},{y - 330 * s}) scale({s})"><rect x="-120" y="-150" width="240" height="320" rx="10" fill="#2a1a10"/><rect x="-104" y="-134" width="208" height="288" fill="#1a0a06"/>'
          f'<circle cx="0" cy="40" r="110" fill="url(#{p}-fire)" opacity=".8"/></g>')
    g += anima(f"{ids[0]}p", p, x, y - 200 * s, .26 * s, 1, "front", None, True, True, True, False, False, 0, False)
    for k, i in enumerate(ids):
        g += candela(i, p, x + (k - 1) * 150 * s, y, 1.0 * s, lit, 70, "#efe3c0", True, 190)
    return g
