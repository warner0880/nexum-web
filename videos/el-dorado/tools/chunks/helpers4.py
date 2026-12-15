# =========================================================== AYUDANTES · EP. 12 (El Dorado)
def man(i, p, x, y, s=1.0, face="front", state="calm", tint="night", hat=True, shirt="#d8d2c0", pants="#3b3029", **kw):
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, shirt=shirt, pants=pants, tint=tint, **kw)

def TALK(i, d, t0=0.0, per=.28):
    return FT(f"#{i}-head", {"y": 0}, {"y": -5, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / per))}, round(t0, 3))

def SWING(sel, a, b, per, d, t0=0.0, origin="0 0", ease="sine.inOut"):
    return FT(sel, {"rotation": a, "svgOrigin": origin}, {"rotation": b, "duration": per, "ease": ease, "yoyo": True, "repeat": max(1, int((d - t0) / per)), "immediateRender": False}, round(t0, 3))

def NOMBRE(p, txt, top=300, size=100, col="#ffcf6e", t=0.1, out=None):
    """etiqueta de una línea que entra a t y sale a `out`. -> (html, css, js)"""
    return (f'<div id="{p}-lab">{txt}</div>', TITLE_CSS(f"#{p}-lab", top, size, col), TIN(f"#{p}-lab", t, out))

def LABELS(p, specs, top=300, size=100, col="#ffcf6e"):
    """varias etiquetas de una línea en la misma escena, una tras otra. specs = [(texto, t_in, t_out)] -> (html, css, js). ids {p}-lb0, {p}-lb1…"""
    html, css, js = "", "", ""
    for k, (txt, t0, t1) in enumerate(specs):
        html += f'<div id="{p}-lb{k}">{txt}</div>'; css += TITLE_CSS(f"#{p}-lb{k}", top, size, col) + " "; js += TIN(f"#{p}-lb{k}", t0, t1)
    return html, css, js

def CLIPR(i, y0, y1, x0=-300, x1=1400): return f'<clipPath id="{i}"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/></clipPath>'

def CAMP(i, p, x, y, s=1.0, face="front", state="calm", tint="night", flip=1, ruana=("#7a4a2a", "#e0c070"), hat=True, **kw):
    """campesino de la sabana de Bogotá / Cundinamarca: sombrero y ruana de lana"""
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, skin="#b9825a", shirt="#d8d0bc", pants="#4a3a2c", poncho=ruana, flip=flip, tint=tint, **kw)

# ---------------- JS del episodio
def FLAMES(i, d, per=.2, ph=0.0):
    """parpadeo de las tres lenguas de llamas_svg(): ids {i}-f1/f2/f3 (bases en x=0, -34, 36)"""
    js = ""
    for k, (idn, ox, pr) in enumerate((("f1", 0, per), ("f2", -34, per * 1.3), ("f3", 36, per * .85))):
        js += FT(f"#{i}-{idn}", {"scaleY": .86, "scaleX": 1.06, "svgOrigin": f"{ox} 0"}, {"scaleY": 1.14, "scaleX": .9, "duration": pr, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / pr)), "immediateRender": True}, round(ph + k * .05, 3))
    return js

def FGLOW(p, d, lo=.45, hi=.8, per=.14, seed=2):
    """resplandor de las fogatas/antorchas (.{p}-fg) con parpadeo irregular"""
    return FLK(f".{p}-fg", d, lo, hi, per, seed)

def CROWD(p, cls, d, deg=1.5, per=.9):
    """balanceo de una multitud de multitud() (origen en la base de cada silueta)"""
    return FT(f".{p}-{cls}", {"rotation": -deg, "transformOrigin": "50% 100%"}, {"rotation": deg, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "stagger": .09}, 0)

def TORCHES(p, d, per=.16):
    """llamas e iluminación de las antorchas de multitud()"""
    return (FT(f".{p}-tf", {"scaleY": .85, "transformOrigin": "50% 100%"}, {"scaleY": 1.15, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "stagger": .05}, 0)
            + FLK(f".{p}-tg", d, .5, .85, .13, 4))

def SHINE(i, d, per=.34, t0=0.0, stag=.21):
    """destellos del cacique dorado (.{i}-sh path, solo opacidad)"""
    return FT(f".{i}-sh path", {"opacity": 0}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * 2))), "stagger": stag}, round(t0, 3))

def GLINT(p, cls, d, per=.34, stag=.25, t0=0.0):
    """destellos de 4 puntas (estrellitas) con la clase .{p}-{cls}: solo opacidad"""
    return FT(f".{p}-{cls}", {"opacity": 0}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * 2))), "stagger": stag}, round(t0, 3))

def TWINKLE(p, cls, d, lo=.72, per=.5, stag=.13):
    """las piezas de oro de pila_oro() pulsan de brillo"""
    return FT(f".{p}-{cls}", {"opacity": lo}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "stagger": stag}, 0)

def POLVO(p, cls, t0, dur=1.6, dx=(-40, 140), dy=(-30, 120), stagger=.05):
    """el polvo de oro (polvo_oro) sale disparado y cae: x/y relativos, sale y se desvanece"""
    return (FT(f".{p}-{cls}", {"x": 0, "y": 0, "opacity": 0}, {"x": dx[1], "y": dy[1], "opacity": 1, "duration": dur, "stagger": stagger, "ease": "power2.out", "immediateRender": False}, round(t0, 3))
            + FT(f".{p}-{cls}", {"opacity": 1}, {"opacity": 0, "duration": dur * .45, "stagger": stagger, "ease": "power1.in", "immediateRender": False}, round(t0 + dur * .55, 3)))

# ---------------- fondos
LAGO_PAL = {
    "dawn":  dict(far="#8a92b0", mid="#55658a", near="#1f2c3a", w1="#2a3652", w2="#c98a6c", mist="#ffd9b8", hl="#f6c9a0", wave="#ffe2c0", sk="dawn"),
    "night": dict(far="#1a2650", mid="#101a3c", near="#070d1e", w1="#050c1e", w2="#12274a", mist="#9fb4d8", hl="#3a4e9a", wave="#9fb7d9", sk="night"),
    "amber": dict(far="#8a5a34", mid="#52301c", near="#1e1008", w1="#2a1a10", w2="#9a6a38", mist="#e8c090", hl="#d09a5a", wave="#ffd9a0", sk="amber"),
    "gold":  dict(far="#c28a52", mid="#7a4e2c", near="#241408", w1="#5a3a22", w2="#ffd27a", mist="#ffe2a8", hl="#ffd27a", wave="#fff0c0", sk="dawn"),
}

def BG_LAGO(p, pal="dawn", horizon=1000, sun_xy=None, moon_xy=None, seed=3, stars_n=70, frail=True, mist=True, notch=None, mx=None, flank=True, wisp=True):
    """la laguna de Guatavita vista desde su orilla: cielo, cordilleras lejanas (.far), borde del cráter con dos filas de lomas, lago con reflejo (.refl/.waves),
    orillas oscuras a los lados, barro en primer plano, frailejones y neblina (.fogb). notch = x del tajo del borde (None = sin tajo)."""
    c = LAGO_PAL[pal]; sk = c["sk"]
    s = defs(p, sk) + sky(p)
    if pal in ("night", "dawn") and stars_n: s += stars(p, seed, stars_n if pal == "night" else 24, horizon - 260)
    if moon_xy: s += moon(p, *moon_xy)
    if sun_xy: s += sun(p, *sun_xy)
    if wisp: s += wisps(p, seed + 9, [300, 470, 650], c["mist"], .16)
    s += f'<g class="{p}-far">' + mountains(p, horizon - 80, [(c["far"], 250, c["hl"]), (c["mid"], 190, c["hl"])]) + '</g>'
    def rim(pts, fill, hl, base):
        d = f"M{pts[0][0]} {pts[0][1]}"
        for k in range(1, len(pts)):
            x0, y0 = pts[k - 1]; x1, y1 = pts[k]; d += f" Q{(x0 + x1) / 2:.0f} {min(y0, y1) - 26} {x1} {y1}"
        o = f'<path d="{d} L{pts[-1][0]} {base} L{pts[0][0]} {base}Z" fill="{fill}"/><path d="{d}" fill="none" stroke="{hl}" stroke-width="4" opacity=".5"/>'
        return o
    hz = horizon
    pts1 = [(-60, hz - 150), (140, hz - 250), (330, hz - 170), (520, hz - 215), (720, hz - 150), (900, hz - 245), (1140, hz - 160)]
    if notch is not None:      # el tajo: una V profunda en el borde
        pts1 = [pt for pt in pts1 if abs(pt[0] - notch) > 110] + [(notch - 70, hz - 175), (notch, hz - 60), (notch + 70, hz - 175)]; pts1.sort()
    s += f'<g class="{p}-mid">' + rim(pts1, c["mid"], c["hl"], hz + 40) + '</g>'
    s += rim([(-60, hz - 60), (170, hz - 120), (420, hz - 60), (700, hz - 105), (960, hz - 55), (1140, hz - 90)], c["near"], c["hl"], hz + 40)
    s += river(p, hz, c["w1"], c["w2"], mx if mx is not None else (sun_xy[0] if sun_xy else (moon_xy[0] if moon_xy else None)), 230, "#fff3d4" if pal in ("dawn", "gold") else "#f6f1de", c["wave"])
    if mist: s += fog(p, [hz - 10, hz + 120], .22 if pal in ("dawn", "gold") else .16, c["mist"])
    if flank:
        s += (f'<path d="M-60 {hz - 70} Q150 {hz - 40} 240 {hz + 70} Q310 {hz + 190} 210 {hz + 360} Q140 {hz + 500} -60 {hz + 560}Z" fill="{c["near"]}"/>'
              f'<path d="M-60 {hz - 70} Q150 {hz - 40} 240 {hz + 70} Q310 {hz + 190} 210 {hz + 360} Q140 {hz + 500} -60 {hz + 560}" fill="none" stroke="{c["hl"]}" stroke-width="4" opacity=".45"/>'
              f'<path d="M1140 {hz - 50} Q930 {hz - 20} 850 {hz + 90} Q790 {hz + 210} 880 {hz + 380} Q950 {hz + 500} 1140 {hz + 540}Z" fill="{c["near"]}"/>'
              f'<path d="M1140 {hz - 50} Q930 {hz - 20} 850 {hz + 90} Q790 {hz + 210} 880 {hz + 380} Q950 {hz + 500} 1140 {hz + 540}" fill="none" stroke="{c["hl"]}" stroke-width="4" opacity=".45"/>')
    s += f'<path d="M-60 {hz + 600} Q260 {hz + 540} 540 {hz + 575} T1140 {hz + 560} L1140 1960 L-60 1960Z" fill="{c["near"]}"/>'
    if frail:
        fc, fr = c["near"], c["hl"]
        s += "".join(frailejon(x, hz + dy, sc, fc, fr, f"{p}-fr") for x, dy, sc in ((90, 470, 1.55), (180, 520, 1.1), (980, 430, 1.35), (900, 500, 1.0), (560, 595, .9)))
        s += "".join(frailejon(x, hz - 52 + k * 7, .5, c["mid"], fr) for k, x in enumerate((130, 260, 790, 940)))
    return s

def PARAMO_JS(p, d, amp=70):
    """movimiento de fondo de BG_LAGO: lejanías en parallax, cirros que derivan, neblina y reflejos"""
    return PAR(p, "far", -amp * .3, amp * .3, d) + PAR(p, "mid", -amp * .6, amp * .6, d) + FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + FOG(p, 120) + SHIM(p)

def BG_CENIT(p, cx=540, cy=1000, r=340, pal="night", seed=3, fires=14, crowd=22, ring=None):
    """la laguna vista desde arriba: terreno, muros del cráter en anillos, disco de agua (.{p}-lake), orilla con fogatas (.{p}-fg) y gente (puntos).
    Clases: -wr (anillos de agua, usa RINGS_SVG), -fg (fogatas)."""
    pc = {"night": ("#0b1612", "#12261c", "#1b3a28", "#082a30", "#0f5a64", "#9ab4a0"), "dawn": ("#2a3a2c", "#3b5238", "#5a7a48", "#3a6a76", "#e8b890", "#d8c8a0"),
          "amber": ("#1a100a", "#2c1a10", "#4a2c18", "#3a2414", "#a8703a", "#c8a070")}[pal]
    rr = R(seed); s = defs(p, "night" if pal != "amber" else "amber") + f'<rect width="1080" height="1920" fill="{pc[0]}"/>'
    for k in range(70):
        a = rr.uniform(0, 6.283); d_ = rr.uniform(r * 1.2, r * 3.2); x = cx + math.cos(a) * d_; y = cy + math.sin(a) * d_
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rr.randint(30, 90)}" ry="{rr.randint(14, 36)}" fill="{pc[1]}" opacity=".45"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r * 1.85}" fill="{pc[1]}"/><circle cx="{cx}" cy="{cy}" r="{r * 1.5}" fill="{pc[2]}"/>'
    for k in range(48):      # estrías del muro del cráter
        a = k * 6.283 / 48 + rr.uniform(-.04, .04); r0 = r * 1.08; r1 = r * rr.uniform(1.4, 1.62)
        s += f'<path d="M{cx + math.cos(a) * r0:.0f} {cy + math.sin(a) * r0:.0f} L{cx + math.cos(a) * r1:.0f} {cy + math.sin(a) * r1:.0f}" stroke="#000" stroke-opacity=".16" stroke-width="{rr.randint(5, 12)}" stroke-linecap="round"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r * 1.12}" fill="#2a2418"/>'
    s += (f'<defs><radialGradient id="{p}-lk" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{pc[4]}"/><stop offset=".55" stop-color="{pc[3]}"/><stop offset="1" stop-color="#021014"/></radialGradient></defs>'
          f'<circle class="{p}-lake" cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}-lk)"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{pc[5]}" stroke-width="5" opacity=".35"/>')
    for k in range(7):
        a = rr.uniform(0, 6.283); d_ = rr.uniform(r * .2, r * .85); s += f'<path d="M{cx + math.cos(a) * d_ - 60:.0f} {cy + math.sin(a) * d_:.0f} q30 -10 60 0 t60 0" stroke="#fff" stroke-opacity=".16" stroke-width="3" fill="none" class="{p}-wv"/>'
    if crowd:
        for k in range(crowd):
            a = k * 6.283 / crowd + rr.uniform(-.1, .1); d_ = r * rr.uniform(1.08, 1.2)
            s += f'<circle cx="{cx + math.cos(a) * d_:.0f}" cy="{cy + math.sin(a) * d_:.0f}" r="{rr.uniform(5, 8):.1f}" fill="#05080c"/><path d="M{cx + math.cos(a) * d_:.0f} {cy + math.sin(a) * d_ - 5:.0f} l1 -9 l3 9z" fill="#c8a040"/>'
    for k in range(fires):
        a = k * 6.283 / fires + .2; d_ = r * 1.07
        s += f'<circle class="{p}-fg" cx="{cx + math.cos(a) * d_:.0f}" cy="{cy + math.sin(a) * d_:.0f}" r="{rr.randint(36, 52)}" fill="url(#{p}-fire)" opacity=".8"/><circle cx="{cx + math.cos(a) * d_:.0f}" cy="{cy + math.sin(a) * d_:.0f}" r="7" fill="#ffe08a"/>'
    return s


def ROW(p, cls, svg): return f'<g class="{p}-{cls}">{svg}</g>'

def BG_ANDES(p, pal="dawn", seed=3, sun_xy=(540, 760, 70), bases=(1000, 1130, 1280, 1450, 1640), flock=True):
    """cordillera andina en capas con neblina entre ellas (clases .mt0…mt4 para parallax, .fogb, .wisp) y una bandada de aves"""
    c = LAGO_PAL[pal]; sk = c["sk"]
    cols = {"dawn": ("#9aa0be", "#7a86a8", "#55658a", "#33445e", "#1c2836"), "night": ("#223062", "#1a2650", "#131d40", "#0d1530", "#070c1c"),
            "amber": ("#a8703c", "#80502c", "#5a3820", "#3a2414", "#1e1008"), "gold": ("#d8a064", "#b27a48", "#7c5230", "#4a301a", "#241408")}[pal]
    s = defs(p, sk) + sky(p) + (stars(p, seed, 60, 700) if pal == "night" else "")
    if sun_xy: s += sun(p, *sun_xy)
    s += wisps(p, seed + 9, [320, 470, 620, 760], c["mist"], .2)
    for k, (b, col) in enumerate(zip(bases, cols)):
        s += mountains(p, b, [(col, 280 - k * 24, c["hl"])]).replace(f'class="{p}-mt0"', f'class="{p}-mt{k}"')
        s += fog(p, [b - 30], .2 if k < 4 else .1, c["mist"], "fogb", seed + k)
    if flock: s += birds(p, 9, seed + 30, 560, 1.1, "#2a3550" if pal != "night" else "#9fb4d8", "flock", 70)
    return s

def ANDES_JS(p, d, amp=60):
    js = FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + FOG(p, 120)
    for k in range(5): js += PAR(p, f"mt{k}", -amp * (.2 + k * .25) * .5, amp * (.2 + k * .25) * .5, d)
    return js

def scrim(p, y0=740, y1=1120, op=.34, col="#0c1024"):
    """Velo oscuro suave tras la franja de subtítulos (y≈830-1030) para fondos claros (contraste de las palabras aún no dichas)."""
    return (f'<defs><linearGradient id="{p}-scr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset=".5" stop-color="{col}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient></defs><rect x="0" y="{y0}" width="1080" height="{y1 - y0}" fill="url(#{p}-scr)"/>')
