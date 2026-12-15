# =========================================================== AYUDANTES · EP. 11 (copiados de ejemplos anteriores)
def man(i, p, x, y, s=1.0, face="front", state="calm", tint="night", hat=True, shirt="#d8d2c0", pants="#3b3029", **kw):
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, shirt=shirt, pants=pants, tint=tint, **kw)

def wom(i, p, x, y, s=1.0, face="front", state="calm", tint="night", skirt="#8a3a4a", shirt="#e8d8b8", hairstyle="bun", **kw):
    return person(i, p, x, y, s, kind="woman", face=face, state=state, hat=False, shirt=shirt, skirt=skirt, hairstyle=hairstyle, tint=tint, **kw)

def TALK(i, d, t0=0.0, per=.28):
    return FT(f"#{i}-head", {"y": 0}, {"y": -5, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / per))}, round(t0, 3))

def SWING(sel, a, b, per, d, t0=0.0, origin="0 0", ease="sine.inOut"):
    return FT(sel, {"rotation": a, "svgOrigin": origin}, {"rotation": b, "duration": per, "ease": ease, "yoyo": True, "repeat": max(1, int((d - t0) / per)), "immediateRender": False}, round(t0, 3))

def NOMBRE(p, txt, top=300, size=100, col="#ffcf6e", t=0.1, out=None):
    """etiqueta de una línea que entra a t y sale a `out`. -> (html, css, js)"""
    return (f'<div id="{p}-lab">{txt}</div>', TITLE_CSS(f"#{p}-lab", top, size, col), TIN(f"#{p}-lab", t, out))

def PES(i, p, x, y, s=1.0, face="front", state="calm", tint="night", hat=True, **kw):
    """el pescador (siempre igual: camisa clara, bigote, pañuelo rojo)"""
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, shirt="#efe6d2", pants="#3b3029", mustache=True, scarf="#c0392b", tint=tint, **kw)

def CLIPR(i, y0, y1, x0=-300, x1=1400): return f'<clipPath id="{i}"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/></clipPath>'

def WATER(p, y0, c1="#06161a", c2="#124046", mx=None, mw=190, seed=0):
    """agua de ciénaga/río con reflejo de luna (mx), olas y brillo. Clases: -river -refl -waves"""
    return river(p, y0, c1, c2, mx, mw, "#f6f1de", "#a8d8d0")

def SILU_FAR(p, y, seed=3, col="#071813", rim="#1e4a3a", palmas=True):
    """línea de árboles lejana (ceibas y palmas) sobre el horizonte; clase -far para parallax"""
    r = R(seed); g = f'<g class="{p}-far"><path d="M-40 {y} Q200 {y - 70} 420 {y - 24} T820 {y - 40} T1120 {y - 16} L1120 {y + 60} L-40 {y + 60}Z" fill="{col}"/>'
    for k in range(5):
        cx = 80 + k * 230 + r.randint(-40, 40); h = r.randint(70, 130)
        g += f'<ellipse cx="{cx}" cy="{y - 40 - h * .4:.0f}" rx="{r.randint(90, 150)}" ry="{h * .5:.0f}" fill="{col}"/><path d="M{cx - 8} {y} L{cx - 4} {y - h * .5:.0f} L{cx + 6} {y - h * .5:.0f} L{cx + 10} {y}Z" fill="{col}"/>'
    if palmas:
        for cx in (150, 640, 940):
            g += f'<path d="M{cx} {y} L{cx + 3} {y - 150}" stroke="{col}" stroke-width="7"/>' + "".join(f'<path d="M{cx + 3} {y - 150} q{a * 1.2:.0f} {-34 + abs(a) * .3:.0f} {a * 2:.0f} {abs(a) * .5 + 12:.0f}" stroke="{col}" stroke-width="9" fill="none" stroke-linecap="round"/>' for a in (-52, -28, 0, 28, 52))
    return g + '</g>'

def BG_CIENAGA(p, moon_xy=(800, 560, 96), horizon=1020, seed=3, pal="night", mx=None, stars_n=80, lilies=True, mangle=True, fogy=(1000, 1160), far=True, warm=False, sun_xy=None):
    """ciénaga del Magdalena de noche: cielo, luna, línea de árboles, agua verdosa con reflejo, buchones y mangle. Clases: -far -refl -waves -bu -mg"""
    s = defs(p, pal) + sky(p, pal) + stars(p, seed, stars_n, 760)
    if moon_xy: s += moon(p, *moon_xy)
    dw = (pal == "dawn")
    s += wisps(p, seed + 9, [300, 440, 640], "#c08a5a" if pal == "amber" else "#ffd0a8" if dw else "#7dc0b0", .22 if dw else .12)
    if sun_xy: s += sun(p, *sun_xy)
    am = (pal == "amber")
    if far: s += SILU_FAR(p, horizon, seed + 1, *(("#1c120d", "#5a3a22") if am else ("#2a3a3a", "#8a7a6a") if dw else ()))
    s += WATER(p, horizon, *(("#1b130f", "#5a3c26") if am else ("#30505a", "#d49a80") if dw else ("#041214", "#0f3a3e")), mx if mx is not None else (moon_xy[0] if moon_xy else None), 200)
    if lilies:
        r = R(seed + 5)
        for k in range(5): s += buchon(p, r.randint(80, 1000), horizon + 150 + k * 90 + r.randint(-20, 20), r.uniform(.8, 1.4) + k * .12)
    if mangle: s += manglar(p, -40, horizon + 90, 1.35) + manglar(p, 1120, horizon + 90, 1.15)
    s += fog(p, list(fogy), .2 if dw else .16, "#e8c090" if am else "#ffe0c0" if dw else "#a8d8d0")
    return s

def ORILLA(p, y=1500, col="#1b2417", hl="#33432b", seed=2):
    """orilla de barro en primer plano (borde ondulado en y, huellas de barro)"""
    r = R(seed); g = f'<path d="M-40 {y} Q200 {y - 30} 460 {y - 6} T900 {y - 18} T1120 {y - 4} L1120 1960 L-40 1960Z" fill="{col}"/>'
    g += f'<path d="M-40 {y} Q200 {y - 30} 460 {y - 6} T900 {y - 18} T1120 {y - 4}" stroke="{hl}" stroke-width="5" fill="none"/>'
    for k in range(14): g += f'<ellipse cx="{r.randint(0, 1080)}" cy="{r.randint(y + 40, 1900)}" rx="{r.randint(30, 90)}" ry="{r.randint(5, 12)}" fill="#000" opacity=".22"/>'
    return g

def BG_LLANO(p, seed=3, horizon=1240, moon_xy=(800, 540, 100), pal="llano", palms=((110, .85), (990, 1.05), (330, .5)), stars_n=120, gnd=("#12243a", "#050a12"),
             col="#06101a", rim="#2a4a66", rows=3, wisp="#7d93cf", fogy=(1200, 1330), sky_extra="", fogc="#9fb4d8"):
    """llanura: cielo enorme, horizonte plano con moriches (.far/.mor), pasto en filas (.gr), neblina (.fogb) y cirros (.wisp). El suelo llega hasta y=1920."""
    s = defs(p, pal) + sky(p, pal) + (stars(p, seed, stars_n, 930) if stars_n else "")
    if moon_xy: s += moon(p, *moon_xy)
    s += wisps(p, seed + 9, [260, 430, 610, 790], wisp, .14) + sky_extra
    s += f'<g class="{p}-far">' + hills(p, horizon - 8, col, seed + 2, 16) + "".join(palma_moriche(p, x, horizon + 6, sc, col, rim, "mor", 620, seed + k, 9) for k, (x, sc) in enumerate(palms)) + '</g>'
    s += (f'<defs><linearGradient id="{p}-gnd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{gnd[0]}"/><stop offset="1" stop-color="{gnd[1]}"/></linearGradient></defs>'
          f'<rect y="{horizon - 4}" width="1080" height="{1930 - horizon}" fill="url(#{p}-gnd)"/>') + fog(p, list(fogy), .2, fogc)
    for q in range(rows):
        yy = horizon + 50 + q * 150 + q * q * 20
        s += pasto(p, yy, seed + 20 + q, 18 + q * 4, col, rim, 40 + q * 36, 90 + q * 70, "gr")
    return s

def LLJS(p, d, gr=1.6, y=1700):
    """movimiento de fondo de la llanura: cirros que derivan, moriches y pasto que se mecen, neblina"""
    return (FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + SWAY(f".{p}-mor", 1.3, d, "0 0", 0)
            + SWAY(f".{p}-gr", gr, d * .9, f"540 {y}") + FOG(p, 140))

def PLACE(i, x, y, s): return MOVE(i, x, x, 0, .01, y, y, s, s)

def WAVES(p, cx, cy, t0, n=4, side=1, cls="wv", col="#dfe9ff", w=5, gap=.55, dur=2.0, sc=7, op=.7, ang=60, r0=40):
    """arcos de silbido que se abren desde (cx,cy) hacia la derecha (side=1) o la izquierda (side=-1). -> (svg, js). Una clase distinta por llamada"""
    return arcos_silbido(p, cx, cy, n, cls, col, w, ang, side, r0), RINGS_JS(p, cx, cy, t0, n, gap, dur, sc, op, cls)
