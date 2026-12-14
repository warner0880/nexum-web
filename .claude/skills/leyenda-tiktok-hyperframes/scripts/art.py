"""Kit de arte vectorial 2D plano (estilo cuento ilustrado) para La Llorona.
Todo devuelve strings SVG. Las coordenadas de personajes son locales: los pies en (0,0), cabeza arriba (y negativa)."""
import json, math, random

def R(seed): return random.Random(seed)

# ------------------------------------------------------------------ paletas / defs
PAL = {
    "night":  dict(sky=("#04060f", "#0b1536", "#1d2d63"), ground="#0a1018", tint="night"),
    "dusk":   dict(sky=("#2a1d4a", "#9a4a5a", "#f2a65a"), ground="#2b2231", tint="dusk"),
    "day":    dict(sky=("#5aa9e0", "#a9d6ee", "#fff0d2"), ground="#6a8f4a", tint=None),
    "dawn":   dict(sky=("#46598a", "#c99a9a", "#f6d9b0"), ground="#3a4a52", tint="dawn"),
    "dark":   dict(sky=("#020309", "#070d1f", "#101a38"), ground="#05070c", tint="night"),
}
TINT = {
    "night": "0.66 0 0 0 0.00  0 0.70 0 0 0.01  0 0 0.92 0 0.035  0 0 0 1 0",
    "dusk":  "1.0 0 0 0 0.0  0 0.80 0 0 0.0  0 0 0.70 0 0.02  0 0 0 1 0",
    "dawn":  "0.80 0 0 0 0.03  0 0.82 0 0 0.03  0 0 0.95 0 0.05  0 0 0 1 0",
}

def defs(p, pal="night"):
    c = PAL[pal]["sky"]
    out = [f'<defs>',
        f'<linearGradient id="{p}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c[0]}"/><stop offset=".55" stop-color="{c[1]}"/><stop offset="1" stop-color="{c[2]}"/></linearGradient>',
        f'<radialGradient id="{p}-mglow"><stop offset="0" stop-color="#f6f1de" stop-opacity=".6"/><stop offset="1" stop-color="#f6f1de" stop-opacity="0"/></radialGradient>',
        f'<radialGradient id="{p}-sun"><stop offset="0" stop-color="#ffe2a8" stop-opacity=".9"/><stop offset="1" stop-color="#ffb060" stop-opacity="0"/></radialGradient>',
        f'<radialGradient id="{p}-aura"><stop offset="0" stop-color="#cfe0ff" stop-opacity=".42"/><stop offset=".6" stop-color="#cfe0ff" stop-opacity=".14"/><stop offset="1" stop-color="#cfe0ff" stop-opacity="0"/></radialGradient>',
        f'<radialGradient id="{p}-lamp"><stop offset="0" stop-color="#ffd27a" stop-opacity=".7"/><stop offset=".45" stop-color="#ffb347" stop-opacity=".25"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>',
        f'<linearGradient id="{p}-dress" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#a9bbd6"/></linearGradient>',
        f'<radialGradient id="{p}-skin" cx=".38" cy=".3" r=".8"><stop offset="0" stop-color="#fff" stop-opacity=".28"/><stop offset="1" stop-color="#000" stop-opacity=".12"/></radialGradient>',
        f'<filter id="{p}-glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="10"/></filter>',
        f'<filter id="{p}-soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3"/></filter>',
        f'<filter id="{p}-blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="30"/></filter>']
    for k, m in TINT.items():
        out.append(f'<filter id="{p}-t-{k}" x="-60%" y="-60%" width="220%" height="220%" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="{m}"/></filter>')
    out.append('</defs>')
    return "".join(out)

def sky(p, pal="night", extra=""):
    return f'<rect width="1080" height="1920" fill="url(#{p}-sky)"/>' + extra

def stars(p, seed=1, n=70, ymax=900):
    r = R(seed); out = []
    for i in range(n):
        out.append(f'<circle class="{p}-star" cx="{r.randint(8,1072)}" cy="{r.randint(20,ymax)}" r="{r.choice([1.2,1.6,2.0,2.6])}" fill="#fff" opacity="{r.uniform(.35,.95):.2f}"/>')
    return f'<g>{"".join(out)}</g>'

def moon(p, cx, cy, r, glow=2.8):
    return (f'<g id="{p}-moon"><circle cx="{cx}" cy="{cy}" r="{r*glow}" fill="url(#{p}-mglow)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#f6f1de"/>'
            f'<circle cx="{cx-r*.32}" cy="{cy-r*.2}" r="{r*.2}" fill="#c9c2a8" opacity=".35"/>'
            f'<circle cx="{cx+r*.36}" cy="{cy+r*.25}" r="{r*.28}" fill="#c9c2a8" opacity=".3"/>'
            f'<circle cx="{cx+r*.05}" cy="{cy-r*.55}" r="{r*.12}" fill="#c9c2a8" opacity=".3"/></g>')

def sun(p, cx, cy, r):
    return (f'<g id="{p}-sun"><circle cx="{cx}" cy="{cy}" r="{r*3}" fill="url(#{p}-sun)"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff1c9"/></g>')

def clouds(p, seed, ys, color="#ffffff", op=.5, cls="cl"):
    r = R(seed); out = []
    for y in ys:
        x = r.randint(-100, 900); w = r.randint(260, 460)
        out.append(f'<g class="{p}-{cls}" opacity="{op}"><ellipse cx="{x}" cy="{y}" rx="{w/2}" ry="{w/9}" fill="{color}"/><ellipse cx="{x+w*.12}" cy="{y-w/12}" rx="{w/3.4}" ry="{w/10}" fill="{color}"/><ellipse cx="{x-w*.18}" cy="{y-w/18}" rx="{w/4}" ry="{w/12}" fill="{color}"/></g>')
    return "".join(out)

def ridge(pts, fill, base=1920, hl=None):
    """cordillera: lista de puntos -> path suavizado; hl = color del borde de luz"""
    d = f"M{pts[0][0]} {pts[0][1]}"
    for k in range(1, len(pts)):
        x0, y0 = pts[k-1]; x1, y1 = pts[k]; mx = (x0 + x1) / 2
        d += f" Q{mx} {min(y0,y1) - 20} {x1} {y1}"
    d += f" L{pts[-1][0]} {base} L{pts[0][0]} {base}Z"
    out = f'<path d="{d}" fill="{fill}"/>'
    if hl: out += f'<path d="{d.split(" L"+str(pts[-1][0])+" "+str(base))[0]}" fill="none" stroke="{hl}" stroke-width="3" opacity=".5"/>'
    return out

def mountains(p, base_y, kinds):
    """kinds: lista de (color, altura, hl). Devuelve capas con picos aleatorios deterministas"""
    out = []
    for n, (col, h, hl) in enumerate(kinds):
        r = R(100 + n); pts = [(-60, base_y - r.randint(0, h // 2))]
        x = 60
        while x < 1160:
            pts.append((x, base_y - r.randint(h // 3, h))); x += r.randint(130, 260)
        out.append(f'<g class="{p}-mt{n}">{ridge(pts, col, hl=hl)}</g>')
    return "".join(out)

def tree(x, y, s=1, trunk="#3a2a20", leaf="#2d5a3a", leaf2="#3b7048", style="round"):
    out = f'<g transform="translate({x},{y}) scale({s})">'
    out += f'<path d="M-14 0 Q-10 -90 -6 -170 L10 -170 Q12 -90 16 0Z" fill="{trunk}"/>'
    if style == "round":
        out += f'<circle cx="0" cy="-230" r="92" fill="{leaf}"/><circle cx="-56" cy="-190" r="64" fill="{leaf}"/><circle cx="62" cy="-196" r="66" fill="{leaf}"/>'
        out += f'<circle cx="-18" cy="-260" r="50" fill="{leaf2}" opacity=".7"/><circle cx="40" cy="-224" r="36" fill="{leaf2}" opacity=".55"/>'
    else:   # cipres/eucalipto alto
        out += f'<path d="M0 -420 Q70 -250 38 -120 L-38 -120 Q-70 -250 0 -420Z" fill="{leaf}"/><path d="M4 -400 Q40 -250 22 -130 L-6 -130 Q10 -260 4 -400Z" fill="{leaf2}" opacity=".5"/>'
    return out + "</g>"

def palm_banana(x, y, s=1, col="#2f6a3c", col2="#3f8450"):
    out = f'<g transform="translate({x},{y}) scale({s})"><path d="M-6 0 L-4 -120 L6 -120 L8 0Z" fill="#4a3a28"/>'
    for a in (-70, -35, 0, 35, 70):
        out += f'<path d="M0 -120 Q{a*2.2} {-210+abs(a)} {a*3.4} {-120+abs(a)*1.6}" stroke="{col}" stroke-width="34" fill="none" stroke-linecap="round"/><path d="M0 -122 Q{a*2.2} {-212+abs(a)} {a*3.4} {-122+abs(a)*1.6}" stroke="{col2}" stroke-width="6" fill="none" opacity=".6"/>'
    return out + "</g>"

def hills(p, y, col, seed=3, amp=60, hl=None):
    r = R(seed); pts = [(-40, y)]; x = 0
    while x < 1120:
        x += r.randint(160, 300); pts.append((x, y - r.randint(10, amp)))
    return ridge(pts, col, hl=hl)

def house(p, x, y, s=1, lit=False, wall="#efe4cf", roof="#a8452f", door="#5a3a22", balcony=True, glow=True, seed=0):
    """casa colonial andina: muros blancos, techo de teja, balcón de madera con macetas"""
    o = f'<g class="{p}-house" transform="translate({x},{y}) scale({s})">'
    o += f'<ellipse cx="0" cy="6" rx="230" ry="16" fill="#000" opacity=".25"/>'
    o += f'<rect x="-200" y="-230" width="400" height="230" fill="{wall}"/><rect x="-200" y="-30" width="400" height="30" fill="#c8b48e"/>'
    o += f'<path d="M-240 -230 L0 -350 L240 -230 Z" fill="{roof}"/><path d="M-240 -230 L0 -350 L0 -330 L-220 -226Z" fill="#fff" opacity=".12"/>'
    for k in range(-5, 6): o += f'<path d="M{k*42} -230 L{k*20} -346" stroke="#000" stroke-opacity=".14" stroke-width="3"/>'
    win = "#ffd27a" if lit else "#27324a"
    for wx in (-130, 90):
        o += f'<rect x="{wx}" y="-190" width="62" height="86" fill="#4a3320"/><rect x="{wx+6}" y="-184" width="50" height="74" fill="{win}"/><path d="M{wx+31} -184 L{wx+31} -110 M{wx+6} -147 L{wx+56} -147" stroke="#4a3320" stroke-width="4"/>'
        if lit and glow: o += f'<rect x="{wx+6}" y="-184" width="50" height="74" fill="#ffd27a" opacity=".5" filter="url(#{p}-glow)"/>'
    o += f'<rect x="-34" y="-150" width="68" height="150" rx="6" fill="{door}"/><circle cx="20" cy="-70" r="5" fill="#d8b36a"/>'
    if balcony:
        o += f'<rect x="-210" y="-106" width="420" height="10" fill="#5a3a22"/>'
        for k in range(-10, 11): o += f'<rect x="{k*19-2}" y="-96" width="4" height="40" fill="#5a3a22"/>'
        rr = R(seed + 5)
        for k in (-170, -110, 110, 170): o += f'<path d="M{k-14} -106 L{k+14} -106 L{k+10} -126 L{k-10} -126Z" fill="#b5532f"/><circle cx="{k}" cy="-138" r="14" fill="{rr.choice(["#e0457b","#f2c14e","#e86f3c"])}"/><circle cx="{k-13}" cy="-130" r="9" fill="#3d8a4a"/>'
    return o + "</g>"

def church(p, x, y, s=1, wall="#efe4cf", roof="#8a3a2a"):
    o = f'<g transform="translate({x},{y}) scale({s})"><rect x="-90" y="-210" width="180" height="210" fill="{wall}"/><path d="M-110 -210 L0 -290 L110 -210Z" fill="{roof}"/>'
    o += f'<rect x="-30" y="-380" width="60" height="180" fill="{wall}"/><path d="M-40 -380 L0 -440 L40 -380Z" fill="{roof}"/><rect x="-10" y="-360" width="20" height="40" fill="#2a2a38"/><path d="M0 -440 L0 -475 M-12 -460 L12 -460" stroke="#2a2a38" stroke-width="4"/><path d="M-26 0 L-26 -80 Q0 -110 26 -80 L26 0Z" fill="#4a3320"/><circle cx="0" cy="-160" r="16" fill="#2a2a38"/></g>'
    return o

def fence(x0, x1, y, col="#4a3320", h=70, gap=46):
    o = f'<g><rect x="{x0}" y="{y-h*.78}" width="{x1-x0}" height="7" fill="{col}"/><rect x="{x0}" y="{y-h*.38}" width="{x1-x0}" height="7" fill="{col}"/>'
    x = x0
    while x <= x1:
        o += f'<rect x="{x}" y="{y-h}" width="9" height="{h}" rx="3" fill="{col}"/>'; x += gap
    return o + "</g>"

def corn(p, y0, y1, seed, color="#0c2a26", n=26, leaf="#103833", w=6, cob=True, cls="corn"):
    r = R(seed); out = [f'<g class="{p}-{cls}">']
    for i in range(n):
        x = r.randint(-20, 1100); top = y0 + r.randint(0, 110)
        out.append(f'<path d="M{x} {y1} L{x} {top}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="round"/>')
        for k in range(4):
            yy = top + 28 + k * ((y1 - top) / 5); s = 1 if k % 2 == 0 else -1
            out.append(f'<path d="M{x} {yy:.0f} q{s*46} -38 {s*88} {r.randint(-4,30)}" stroke="{leaf}" stroke-width="{w-1}" fill="none" stroke-linecap="round"/>')
        if cob: out.append(f'<ellipse cx="{x+9}" cy="{top+r.randint(46,90)}" rx="7" ry="23" fill="#c9b36a" opacity=".6"/>')
    out.append("</g>")
    return "".join(out)

def reeds(p, y, n, seed, color="#04070f", h=(200, 420), x0=0, x1=1080, cls="reed"):
    r = R(seed); out = [f'<g class="{p}-{cls}">']
    for i in range(n):
        x = r.randint(x0, x1); hh = r.randint(*h); lean = r.randint(-34, 34); wd = r.randint(5, 10)
        out.append(f'<path d="M{x} {y} Q{x+lean/2} {y-hh/2} {x+lean} {y-hh}" stroke="{color}" stroke-width="{wd}" fill="none" stroke-linecap="round"/>')
        if r.random() < .35: out.append(f'<ellipse cx="{x+lean}" cy="{y-hh-14}" rx="7" ry="22" fill="{color}"/>')
    out.append("</g>")
    return "".join(out)

def rocks(x, y, s, col="#1b2230", hl="#2c3750"):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-110 0 Q-100 -70 -40 -86 Q20 -110 70 -70 Q116 -40 120 0Z" fill="{col}"/>'
            f'<path d="M-40 -86 Q20 -110 70 -70 Q30 -84 -10 -70Z" fill="{hl}" opacity=".7"/></g>')

def river(p, y0, c1="#07122a", c2="#13294d", mx=None, mw=150, shimmer="#f6f1de", wave="#9fb7d9", bank=None):
    out = [f'<defs><linearGradient id="{p}-rv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c2}"/><stop offset="1" stop-color="{c1}"/></linearGradient></defs>',
           f'<rect class="{p}-river" x="0" y="{y0}" width="1080" height="{1920-y0}" fill="url(#{p}-rv)"/>']
    if mx is not None:
        for i in range(10):
            w = mw - i * (mw / 11); out.append(f'<rect class="{p}-refl" x="{mx-w/2}" y="{y0+16+i*28}" width="{w}" height="8" rx="4" fill="{shimmer}" opacity="{0.55-i*.045:.2f}"/>')
    r = R(y0)
    out.append(f'<g class="{p}-waves">')
    for i in range(16):
        y = y0 + 34 + i * (1920 - y0 - 60) / 16; x = r.randint(-60, 900); w = r.randint(120, 340)
        out.append(f'<path d="M{x} {y:.0f} q{w/4} -9 {w/2} 0 t{w/2} 0" stroke="{wave}" stroke-opacity=".24" stroke-width="3" fill="none" stroke-linecap="round"/>')
    out.append("</g>")
    return "".join(out)

def fog(p, ys, op=.16, color="#cfd9e8", cls="fogb", seed=7):
    r = R(seed); out = [f'<g filter="url(#{p}-blur)">']
    for y in ys:
        out.append(f'<ellipse class="{p}-{cls}" cx="{r.randint(100,980)}" cy="{y}" rx="{r.randint(320,480)}" ry="{r.randint(60,100)}" fill="{color}" opacity="{op}"/>')
    return "".join(out) + "</g>"

def fireflies(p, n, seed, y0=1100, y1=1700, cls="ff"):
    r = R(seed); out = [f'<g>']
    for i in range(n):
        x = r.randint(30, 1050); y = r.randint(y0, y1)
        out.append(f'<g class="{p}-{cls}"><circle cx="{x}" cy="{y}" r="16" fill="#e8ff9a" opacity=".25" filter="url(#{p}-soft)"/><circle cx="{x}" cy="{y}" r="4.5" fill="#f4ffb8"/></g>')
    return "".join(out) + "</g>"

def rain(p, seed=2, n=70):
    r = R(seed); out = [f'<g id="{p}-rain" opacity=".5">']
    for k in range(-1, 6):
        for i in range(n // 6):
            x = r.randint(0, 1100); y = k * 400 + r.randint(0, 400); l = r.randint(40, 80)
            out.append(f'<path d="M{x} {y} l-8 {l}" stroke="#bcd0ee" stroke-width="2.4" stroke-linecap="round" opacity="{r.uniform(.3,.8):.2f}"/>')
    return "".join(out) + "</g>"

def path_road(y0, col="#5a4332", col2="#6d5440", curve=0):
    return (f'<path d="M{380+curve} {y0} L{700+curve} {y0} L1180 1920 L-100 1920Z" fill="{col}"/>'
            f'<path d="M{480+curve} {y0} L{600+curve} {y0} L{800} 1920 L{300} 1920Z" fill="{col2}" opacity=".45"/>')

def lantern(i, p, x=0, y=0, s=1):
    return (f'<g id="{i}-lamp" transform="translate({x},{y}) scale({s})"><circle cx="0" cy="0" r="190" fill="url(#{p}-lamp)"/>'
            f'<path d="M-3 -34 L-3 -22 M3 -34 L3 -22" stroke="#2a1e14" stroke-width="3"/><rect x="-14" y="-24" width="28" height="36" rx="5" fill="#ffd77a"/><rect x="-17" y="-28" width="34" height="6" rx="2" fill="#2a1e14"/><rect x="-17" y="10" width="34" height="6" rx="2" fill="#2a1e14"/>'
            f'<path d="M-14 -24 L-14 12 M0 -24 L0 12 M14 -24 L14 12" stroke="#2a1e14" stroke-width="1.8" opacity=".6"/></g>')

# ------------------------------------------------------------------ personajes
def limb(i, px, py, inner):
    return f'<g transform="translate({px},{py})"><g id="{i}">{inner}</g></g>'

def eyes_svg(state="calm", look=0, ly=0, pupil="#1a1410", iris=None):
    big = state in ("scared", "surprised"); rx = 15 if big else 12; ry = 18 if big else 14.5
    pr = 4.2 if state == "scared" else 7 if state != "angry" else 6
    o = ""
    for sx in (-1, 1):
        o += f'<ellipse cx="{sx*17}" cy="-2" rx="{rx}" ry="{ry}" fill="#fbf8f2"/>'
        if iris: o += f'<circle cx="{sx*17+look}" cy="{-2+ly}" r="{pr+2.5}" fill="{iris}"/>'
        o += f'<circle cx="{sx*17+look}" cy="{-2+ly}" r="{pr}" fill="{pupil}"/><circle cx="{sx*17+look+2.5}" cy="{-5+ly}" r="2" fill="#fff"/>'
    return o

def brows_svg(state="calm", col="#2a1c14", thick=4.5):
    P = {"calm": ("M-30 -24 Q-19 -29 -7 -25", "M30 -24 Q19 -29 7 -25"),
         "sad": ("M-30 -20 Q-18 -24 -6 -31", "M30 -20 Q18 -24 6 -31"),
         "angry": ("M-30 -32 Q-18 -26 -6 -20", "M30 -32 Q18 -26 6 -20"),
         "scared": ("M-31 -34 Q-19 -41 -6 -36", "M31 -34 Q19 -41 6 -36"),
         "surprised": ("M-31 -34 Q-19 -41 -6 -36", "M31 -34 Q19 -41 6 -36"),
         "blank": ("M-30 -25 L-8 -25", "M30 -25 L8 -25")}[state]
    return f'<path d="{P[0]}" stroke="{col}" stroke-width="{thick}" fill="none" stroke-linecap="round"/><path d="{P[1]}" stroke="{col}" stroke-width="{thick}" fill="none" stroke-linecap="round"/>'

def mouth_svg(state="calm"):
    return {"calm": '<path d="M-9 25 Q0 31 9 25" stroke="#6a2a22" stroke-width="3.6" fill="none" stroke-linecap="round"/>',
            "sad": '<path d="M-10 29 Q0 21 10 29" stroke="#6a2a22" stroke-width="3.6" fill="none" stroke-linecap="round"/>',
            "angry": '<path d="M-11 28 Q0 23 11 28" stroke="#6a2a22" stroke-width="4" fill="none" stroke-linecap="round"/>',
            "scared": '<ellipse cx="0" cy="29" rx="8" ry="11" fill="#4a1a1a"/><ellipse cx="0" cy="35" rx="5" ry="4" fill="#c4545a"/>',
            "surprised": '<ellipse cx="0" cy="28" rx="6" ry="8" fill="#4a1a1a"/>',
            "blank": '<path d="M-7 28 L7 28" stroke="#6a2a22" stroke-width="3.4" stroke-linecap="round"/>'}[state]

def person(i, p, x, y, s=1.0, kind="man", face="front", state="calm", hat=True, skin="#c98f6a", hair="#1a1410",
           shirt="#efe6d2", pants="#3b3029", poncho=None, skirt="#a8452f", flip=1, tint=None, old=False,
           look=0, hold=None, shadow=True, kidk=False, ext="", hairstyle="long", vest=None, apron=None, mustache=False, scarf=None, flower=None):
    """persona completa con rig: {i}-body {i}-head {i}-eyes {i}-aL {i}-aR {i}-lL {i}-lR.  kind: man|woman|kid"""
    hs = 1.0 if not kidk else 1.18      # cabeza más grande en niños
    body_w = 42 if kind == "man" else 34
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + '><g id="' + i + '">'
    if shadow: g += '<ellipse cx="0" cy="3" rx="64" ry="12" fill="#000" opacity=".3"/>'
    # pelo trasero (mujer)
    if kind == "woman" or (kind == "kid" and skirt):
        if hairstyle == "long":
            g += f'<g id="{i}-hairb" transform="translate(0,-268)"><path d="M-54 -26 Q-74 70 -54 190 Q0 206 54 190 Q74 70 54 -26Z" fill="{hair}"/><path d="M-30 20 Q-40 100 -30 180" stroke="#fff" stroke-opacity=".08" stroke-width="10" fill="none"/></g>'
        elif hairstyle == "braid":      # dos trenzas sobre los hombros
            br = "".join(f'<ellipse cx="{sx*58}" cy="{40 + k*26}" rx="{15 - k*0.9:.1f}" ry="15" fill="{hair}" transform="rotate({sx*(4 + k)} {sx*58} {40 + k*26})"/>' for sx in (-1, 1) for k in range(6))
            g += f'<g id="{i}-hairb" transform="translate(0,-268)"><path d="M-48 -20 Q-62 20 -56 44 L56 44 Q62 20 48 -20Z" fill="{hair}"/>{br}<circle cx="-62" cy="188" r="9" fill="#e0457b"/><circle cx="62" cy="188" r="9" fill="#e0457b"/></g>'
        else:
            g += f'<g id="{i}-hairb"></g>'
    # piernas
    if kind == "woman":
        leg = f'<rect x="-10" y="0" width="20" height="100" rx="10" fill="{skin}"/><rect x="2" y="0" width="8" height="100" rx="4" fill="#000" opacity=".1"/><ellipse cx="0" cy="104" rx="21" ry="9" fill="#2a1e18"/><path d="M-13 99 Q0 91 13 99" stroke="#b9824a" stroke-width="4" fill="none" stroke-linecap="round"/><ellipse cx="0" cy="110" rx="21" ry="3.6" fill="#6a5230"/>'
    else:
        leg = f'<rect x="-12" y="0" width="24" height="104" rx="11" fill="{pants}"/><rect x="-12" y="0" width="9" height="104" rx="4" fill="#fff" opacity=".07"/><path d="M-10 54 Q0 60 10 54" stroke="#000" stroke-opacity=".2" stroke-width="3" fill="none"/><rect x="-12" y="90" width="24" height="7" fill="#000" opacity=".16"/><ellipse cx="2" cy="106" rx="22" ry="9" fill="{"#d8c8a0" if kind=="man" else "#2a1e18"}"/><path d="M-16 102 Q2 94 20 102" stroke="#7a5a2c" stroke-width="4" fill="none" stroke-linecap="round"/><ellipse cx="2" cy="112" rx="22" ry="3.6" fill="#6a5230"/>'
    g += limb(f"{i}-lL", -19, -112, leg) + limb(f"{i}-lR", 19, -112, leg)
    # torso
    g += f'<g id="{i}-body">'
    if kind == "woman":
        g += f'<path d="M-34 -224 L34 -224 C42 -170 60 -120 92 -8 Q50 6 0 2 Q-50 6 -92 -8 C-60 -120 -42 -170 -34 -224Z" fill="{skirt}"/>'
        g += f'<path d="M20 -224 L34 -224 C42 -170 60 -120 92 -8 Q70 2 40 4 C40 -80 34 -160 20 -224Z" fill="#000" opacity=".14"/>'
        g += f'<path d="M-80 -22 Q0 -4 80 -22" stroke="#f2c14e" stroke-width="7" fill="none"/><path d="M-84 -38 Q0 -20 84 -38" stroke="#efe6d2" stroke-width="4" fill="none" stroke-dasharray="10 8"/>'
        g += f'<path d="M-34 -226 Q0 -238 34 -226 L32 -160 Q0 -150 -32 -160Z" fill="{shirt}"/><path d="M-20 -224 Q0 -206 20 -224" stroke="#d8c8a8" stroke-width="4" fill="none"/>'
        g += ('<path d="M-36 -226 Q0 -240 36 -226 L40 -213 Q0 -225 -40 -213Z" fill="#fff" opacity=".55"/>'
              '<path d="M-40 -213 q6 8 12 0 q6 8 12 0 q6 8 12 0 q6 8 12 0 q6 8 12 0 q6 8 12 0 q6 8 12 0" stroke="#d8c8a8" stroke-width="2.6" fill="none"/>'
              '<path d="M-32 -164 Q0 -152 32 -164" stroke="#000" stroke-opacity=".28" stroke-width="7" fill="none" stroke-linecap="round"/>'
              '<path d="M-14 -150 Q-34 -80 -62 -14 M10 -150 Q8 -80 14 -6 M30 -146 Q50 -80 76 -16" stroke="#000" stroke-opacity=".12" stroke-width="4" fill="none"/>'
              '<path d="M-18 -226 Q0 -208 18 -226" stroke="#e0b24a" stroke-width="5" fill="none" stroke-dasharray="3 5" stroke-linecap="round"/>')
    else:
        g += f'<path d="M-{body_w} -222 Q0 -238 {body_w} -222 L{body_w-4} -106 Q0 -96 -{body_w-4} -106Z" fill="{shirt}"/>'
        g += f'<path d="M12 -226 Q{body_w} -222 {body_w} -222 L{body_w-4} -106 Q20 -102 12 -104Z" fill="#000" opacity=".12"/>'
        if not poncho:
            g += ('<path d="M-16 -230 L0 -206 L-26 -214Z" fill="#fff" opacity=".4"/><path d="M16 -230 L0 -206 L26 -214Z" fill="#fff" opacity=".28"/><path d="M0 -206 L0 -112" stroke="#000" stroke-opacity=".16" stroke-width="3"/>'
                  + "".join(f'<circle cx="0" cy="{yy}" r="3" fill="#000" opacity=".4"/>' for yy in (-190, -162, -134))
                  + '<path d="M-26 -176 Q-18 -150 -24 -118 M24 -170 Q18 -146 22 -118" stroke="#000" stroke-opacity=".08" stroke-width="5" fill="none"/>')
        if kind == "man": g += f'<rect x="-{body_w-4}" y="-114" width="{2*(body_w-4)}" height="12" fill="#2a1e14"/><rect x="-7" y="-116" width="14" height="16" fill="#c9a24a"/>'
    if poncho:
        a, b = poncho
        g += f'<path d="M-60 -216 Q0 -246 60 -216 L74 -80 Q0 -62 -74 -80Z" fill="{a}"/><path d="M-70 -128 Q0 -112 70 -128 L72 -108 Q0 -92 -72 -108Z" fill="{b}"/><path d="M-72 -96 Q0 -80 72 -96 L74 -82 Q0 -66 -74 -82Z" fill="{b}" opacity=".8"/>'
        g += f'<path d="M-22 -234 Q0 -214 22 -234" stroke="#2a1e14" stroke-opacity=".5" stroke-width="5" fill="none"/>'
        for k in range(-6, 7): g += f'<path d="M{k*11} -80 l0 14" stroke="{a}" stroke-width="3"/>'
    if vest and not poncho:      # chaleco sobre la camisa
        g += (f'<path d="M-{body_w} -222 L-10 -228 L-6 -106 L-{body_w-4} -108Z" fill="{vest}"/><path d="M{body_w} -222 L10 -228 L6 -106 L{body_w-4} -108Z" fill="{vest}"/>'
              f'<path d="M-10 -228 L-6 -106 M10 -228 L6 -106" stroke="#000" stroke-opacity=".25" stroke-width="3"/><circle cx="-3" cy="-170" r="3" fill="#2a1e14"/><circle cx="-3" cy="-140" r="3" fill="#2a1e14"/>')
    if apron and kind == "woman":      # delantal
        g += (f'<path d="M-24 -172 L24 -172 L58 -14 Q0 -2 -58 -14Z" fill="{apron}"/><path d="M-24 -172 L24 -172" stroke="#000" stroke-opacity=".2" stroke-width="4"/>'
              f'<path d="M-24 -172 Q0 -150 24 -172" stroke="{apron}" stroke-width="6" fill="none"/><path d="M-36 -34 Q0 -22 36 -34" stroke="#000" stroke-opacity=".12" stroke-width="4" fill="none"/>')
    if scarf:      # pañuelo al cuello
        g += f'<path d="M-30 -228 Q0 -214 30 -228 L10 -190 L0 -178 L-10 -190Z" fill="{scarf}"/><path d="M-30 -228 Q0 -214 30 -228" stroke="#000" stroke-opacity=".18" stroke-width="3" fill="none"/>'
    g += '</g>'
    # brazos
    sleeve = shirt if not poncho else poncho[0]
    arm = (f'<rect x="-12" y="-4" width="24" height="74" rx="12" fill="{sleeve}"/><rect x="3" y="-4" width="9" height="70" rx="4.5" fill="#000" opacity=".1"/><rect x="-9.5" y="58" width="19" height="48" rx="9.5" fill="{skin}"/><rect x="-12.5" y="52" width="25" height="9" rx="3" fill="#000" opacity=".16"/><circle cx="0" cy="106" r="12.5" fill="{skin}"/>'
           f'<ellipse cx="-7" cy="117" rx="3.8" ry="7.5" fill="{skin}"/><ellipse cx="0" cy="119" rx="3.8" ry="8.5" fill="{skin}"/><ellipse cx="7" cy="117" rx="3.8" ry="7.5" fill="{skin}"/><ellipse cx="12" cy="104" rx="4" ry="8" fill="{skin}" transform="rotate(-25 12 104)"/>'
           '<path d="M-3.5 113 l0 9 M3.5 113 l0 9" stroke="#000" stroke-opacity=".18" stroke-width="1.8"/>')
    sx = 46 if kind == "man" else 40
    g += limb(f"{i}-aL", -sx, -212, arm) + limb(f"{i}-aR", sx, -212, arm)
    if hold: g += hold
    # cabeza
    g += f'<g transform="translate(0,-270) scale({hs})"><g id="{i}-head">'
    g += f'<rect x="-14" y="26" width="28" height="30" rx="8" fill="{skin}"/><rect x="-14" y="26" width="28" height="12" fill="#000" opacity=".16"/>'
    g += f'<ellipse cx="-46" cy="4" rx="8" ry="12" fill="{skin}"/><ellipse cx="46" cy="4" rx="8" ry="12" fill="{skin}"/>'
    g += f'<ellipse cx="0" cy="0" rx="46" ry="49" fill="{skin}"/><ellipse cx="0" cy="0" rx="46" ry="49" fill="url(#{p}-skin)"/>'
    if face == "front":
        g += f'<circle cx="-29" cy="14" r="8" fill="#e0786a" opacity=".32"/><circle cx="29" cy="14" r="8" fill="#e0786a" opacity=".32"/>'
        g += f'<ellipse cx="0" cy="10" rx="5.5" ry="4.5" fill="#000" opacity=".14"/><path d="M-3.5 4 Q0 13 3.5 4" stroke="#000" stroke-opacity=".28" stroke-width="2.8" fill="none" stroke-linecap="round"/><ellipse cx="-1.4" cy="6" rx="2.6" ry="1.8" fill="#fff" opacity=".22"/>'
        girl = kind == "woman" or (kind == "kid" and skirt)
        if girl: g += '<ellipse cx="0" cy="27" rx="11" ry="4.4" fill="#d0605a" opacity=".38"/>'
        g += f'<g id="{i}-eyes">{eyes_svg(state, look)}</g>' + brows_svg(state, "#d8d8d8" if old else "#2a1c14") + f'<g id="{i}-mouth">{mouth_svg(state)}</g>'
        if girl: g += "".join(f'<path d="M{sx*28} -12 l{sx*6} -6 M{sx*30} -6 l{sx*8} -3" stroke="#1a1410" stroke-width="3" stroke-linecap="round" fill="none"/>' for sx in (-1, 1))
        if kind == "woman": g += "".join(f'<circle cx="{sx*49}" cy="19" r="5" fill="#f2c14e"/><circle cx="{sx*50}" cy="17.5" r="1.8" fill="#fff" opacity=".7"/>' for sx in (-1, 1))
        if mustache and not old: g += f'<path d="M-17 20 Q-8 11 0 17 Q8 11 17 20 Q8 27 0 22 Q-8 27 -17 20Z" fill="{hair}"/>'
        if old: g += '<path d="M-26 22 Q-12 12 0 18 Q12 12 26 22 Q12 30 0 24 Q-12 30 -26 22Z" fill="#cfcfcf"/><path d="M-36 -2 q4 6 0 12 M36 -2 q-4 6 0 12" stroke="#000" stroke-opacity=".18" stroke-width="2.4" fill="none"/>'
    elif face == "side":
        g += f'<g id="{i}-eyes"><ellipse cx="26" cy="-2" rx="11" ry="14" fill="#fbf8f2"/><circle cx="30" cy="-2" r="6" fill="#1a1410"/><circle cx="32" cy="-5" r="2" fill="#fff"/></g><path d="M20 -26 Q30 -30 38 -26" stroke="#2a1c14" stroke-width="4" fill="none" stroke-linecap="round"/><ellipse cx="45" cy="10" rx="6" ry="5" fill="{skin}"/><path d="M26 28 Q34 32 40 28" stroke="#6a2a22" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
    # pelo
    hc = "#f1f1f1" if old else hair
    if face == "back":
        g += f'<ellipse cx="0" cy="-2" rx="47" ry="50" fill="{hc}"/>'
    elif not hat:
        if (kind == "woman" or kind == "kid") and hairstyle == "bun":
            g += f'<circle cx="0" cy="-74" r="25" fill="{hc}"/><circle cx="0" cy="-74" r="25" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="4"/><path d="M-22 -58 Q0 -50 22 -58" stroke="#e0457b" stroke-width="6" fill="none" stroke-linecap="round"/>'
        if kind == "woman" or kind == "kid":
            g += f'<path d="M-49 -4 Q-56 -64 0 -64 Q56 -64 49 -4 Q42 -36 22 -40 Q4 -26 -18 -40 Q-40 -36 -49 -4Z" fill="{hc}"/><path d="M-30 -52 Q-6 -66 22 -54" stroke="#fff" stroke-opacity=".18" stroke-width="5" fill="none"/>'
        else:
            g += f'<path d="M-49 -6 Q-52 -62 0 -64 Q52 -62 49 -6 Q42 -34 0 -36 Q-42 -34 -49 -6Z" fill="{hc}"/><path d="M-32 -50 Q-4 -64 28 -52" stroke="#fff" stroke-opacity=".18" stroke-width="5" fill="none"/>'
    if hat and face != "back-nohat":
        g += (f'<ellipse cx="0" cy="-34" rx="84" ry="16" fill="#cdb07a"/><path d="M-48 -36 Q-50 -86 0 -88 Q50 -86 48 -36Z" fill="#e6cc9c"/>'
              f'<path d="M-30 -80 Q-4 -92 28 -82" stroke="#fff" stroke-opacity=".4" stroke-width="5" fill="none"/><rect x="-48" y="-52" width="96" height="12" fill="#3a2a1c"/><ellipse cx="0" cy="-34" rx="84" ry="16" fill="none" stroke="#a8884e" stroke-width="3"/>'
              f'<path d="M-60 -30 Q0 -14 60 -30 Q0 -22 -60 -30Z" fill="#000" opacity=".25"/>')
    if flower and face == "front" and not hat:      # flor en el pelo
        g += "".join(f'<circle cx="{-36 + dx}" cy="{-40 + dy}" r="7" fill="{flower}"/>' for dx, dy in ((0, -9), (9, 0), (0, 9), (-9, 0))) + f'<circle cx="-36" cy="-40" r="5" fill="#f2c14e"/>'
    g += '</g></g>' + ext + '</g></g>'
    return g

def child(i, p, x, y, s=1.0, boy=True, tint=None, state="calm", flip=1, color="#d9a441"):
    return person(i, p, x, y, s * 0.62, "kid", "front", state, hat=False, skin="#cf9672", hair="#1a1410", shirt=color,
                  pants="#4a3a30", skirt=None if boy else color, tint=tint, flip=flip, kidk=True)

def llorona(i, p, x, y, s=1.0, face="back", arms="down", glow=True, float_=True):
    """La Llorona: vestido blanco, cabello negro larguísimo. face: back | void | side"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s})"><g id="{i}">'
    if glow: g += f'<ellipse cx="0" cy="-170" rx="230" ry="330" fill="url(#{p}-aura)"/>'
    g += f'<g id="{i}-hairb"><path d="M-54 -318 C-96 -230 -104 -90 -76 18 Q0 40 76 18 C104 -90 96 -230 54 -318Z" fill="#06060b"/><path d="M-40 -250 Q-60 -130 -50 -10 M30 -260 Q56 -130 44 0" stroke="#2a2f45" stroke-width="5" fill="none" opacity=".6"/></g>'
    g += f'<g id="{i}-body"><path d="M-36 -240 L36 -240 C48 -176 80 -90 112 -4 q-18 16 -37 0 q-18 16 -37 0 q-19 16 -38 0 q-18 16 -37 0 q-19 16 -37 0 C-80 -90 -48 -176 -36 -240Z" fill="url(#{p}-dress)"/>'
    g += '<path d="M-10 -228 Q-24 -120 -46 -6 M14 -228 Q12 -120 26 -2 M34 -220 Q56 -120 82 -6" stroke="#8ea3c6" stroke-width="3.4" fill="none" opacity=".55"/>'
    g += '<path d="M-36 -240 C-26 -250 26 -250 36 -240" stroke="#9fb2d0" stroke-width="3" fill="none"/></g>'
    ang = {"down": (0, 0), "out": (-62, 62), "up": (-150, 150)}[arms]
    arm = '<path d="M0 0 Q-6 70 2 126" stroke="#e8eef8" stroke-width="22" fill="none" stroke-linecap="round"/><path d="M2 118 l-6 22 M2 118 l3 24 M2 118 l11 18" stroke="#e8eef8" stroke-width="5" stroke-linecap="round"/>'
    g += f'<g id="{i}-aLw" transform="translate(-44,-228) rotate({ang[0]*-1 if arms!="down" else 0})"><g id="{i}-aL">{arm}</g></g><g id="{i}-aRw" transform="translate(44,-228) rotate({ang[1]*-1 if arms!="down" else 0})"><g id="{i}-aR">{arm}</g></g>'
    g += f'<g transform="translate(0,-272)"><g id="{i}-head">'
    if face == "back":
        g += '<ellipse cx="0" cy="-2" rx="52" ry="58" fill="#06060b"/>'
    else:
        g += '<ellipse cx="0" cy="2" rx="40" ry="48" fill="#dfe6ef"/><ellipse cx="0" cy="8" rx="30" ry="38" fill="#02020a"/>'
        g += '<path d="M-56 -4 C-60 -76 60 -76 56 -4 C48 -40 28 -50 8 -42 C-2 -26 -26 -46 -56 -4Z" fill="#06060b"/><path d="M-56 -4 C-64 40 -60 90 -50 130 M56 -4 C64 40 60 90 50 130" stroke="#06060b" stroke-width="26" fill="none" stroke-linecap="round"/>'
    g += '</g></g></g></g>'
    return g

def mule(i, p, x, y, s=1.0, flip=1, tint=None):
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}"><ellipse cx="0" cy="4" rx="150" ry="14" fill="#000" opacity=".3"/>'
    col, dk = "#6b5240", "#4a382a"
    for lx in (-92, -60, 70, 100): g += f'<g id="{i}-l{lx}" transform="translate({lx},-96)"><rect x="-11" y="0" width="22" height="94" rx="9" fill="{dk if lx in (-60,100) else col}"/><rect x="-12" y="86" width="24" height="14" rx="5" fill="#2a1e14"/></g>'
    g += f'<g id="{i}-body"><rect x="-130" y="-190" width="260" height="110" rx="52" fill="{col}"/><ellipse cx="0" cy="-92" rx="110" ry="22" fill="#000" opacity=".12"/>'
    g += f'<path d="M-90 -214 Q-10 -250 110 -214 L110 -186 Q0 -208 -90 -186Z" fill="#a8452f"/><rect x="-76" y="-282" width="70" height="66" rx="12" fill="#c9a46a"/><rect x="0" y="-270" width="62" height="56" rx="12" fill="#b8925a"/><path d="M-76 -250 L-6 -250 M0 -240 L62 -240" stroke="#6a4a2a" stroke-width="4"/></g>'
    g += f'<g id="{i}-head" transform="translate(132,-176)"><path d="M0 0 Q40 -20 70 40 Q78 76 52 80 Q24 82 4 50Z" fill="{col}"/><ellipse cx="62" cy="62" rx="26" ry="20" fill="#8a6c54"/><circle cx="44" cy="22" r="6" fill="#1a1410"/><path d="M12 -8 L-4 -64 Q20 -52 30 -10Z" fill="{col}"/><path d="M26 -10 L30 -70 Q48 -50 46 -4Z" fill="{dk}"/></g></g></g>'
    return g

def cart_basket(): return ''


# ------------------------------------------------------------------ marco y profundidad (copas, hierba de primer plano, murciélagos)
def canopy(p, side, seed, col="#050b19", rim="#26397d", reach=430, drop=330):
    """Copa/rama oscura que entra por una esquina superior (enmarca la escena, como la acacia de la referencia)."""
    r = R(seed); sg = 1 if side == "l" else -1; x0 = 0 if side == "l" else 1080
    X = lambda dx: round(x0 + sg * dx, 1)
    out = [f'<path d="M{X(-40)} 30 Q{X(reach*.38)} 40 {X(reach*.62)} {drop*.5:.0f} T{X(reach*.92)} {drop:.0f}" fill="none" stroke="{col}" stroke-width="30" stroke-linecap="round"/>',
           f'<path d="M{X(reach*.3)} 52 Q{X(reach*.5)} {drop*.18:.0f} {X(reach*.62)} {drop*.2:.0f}" fill="none" stroke="{col}" stroke-width="14" stroke-linecap="round"/>']
    clumps = []
    for k in range(11):
        t = k / 10
        cx = X(-20 + t * reach + r.uniform(-45, 45)); cy = 40 + t * drop * .92 + r.uniform(-20, 55)
        rx = r.uniform(78, 150) * (1.1 - t * .35); ry = rx * r.uniform(.5, .72)
        clumps.append((cx, cy, rx, ry))
    for cx, cy, rx, ry in clumps:   # borde de luz lunar (arriba-izquierda), detrás del relleno
        out.append(f'<ellipse cx="{cx - sg*5:.0f}" cy="{cy - 9:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{rim}" opacity=".85"/>')
    for cx, cy, rx, ry in clumps:
        out.append(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{col}"/>')
    for k in range(7):     # hojas colgantes
        lx = X(r.uniform(40, reach * .9)); ly = 60 + (abs(float(lx) - x0) / reach) * drop * .85 + r.uniform(20, 60); ll = r.uniform(34, 80)
        out.append(f'<path d="M{lx} {ly:.0f} q{r.uniform(-8,8):.0f} {ll*.5:.0f} {r.uniform(-4,4):.0f} {ll:.0f} q{r.uniform(5,10):.0f} {-ll*.5:.0f} {r.uniform(4,9):.0f} {-ll:.0f}z" fill="{col}"/>')
    return f'<g class="{p}-canopy-{side}">{"".join(out)}</g>'

def fgrass(p, side, seed, col="#02040a", width=300, hmin=120, hmax=340):
    """Hierba alta en el borde inferior (primer plano, delante de los personajes)."""
    r = R(seed); out = []; x = 0.0
    x0 = 0 if side == "l" else 1080 - width
    while x < width:
        bx = x0 + x; h = r.uniform(hmin, hmax) * (1 - .45 * (x / width) if side == "l" else .55 + .45 * (x / width)); lean = r.uniform(-34, 34)
        out.append(f'<path d="M{bx-9:.0f} 1930 Q{bx-4+lean*.4:.0f} {1930-h*.6:.0f} {bx+lean:.0f} {1930-h:.0f} Q{bx+7+lean*.4:.0f} {1930-h*.6:.0f} {bx+9:.0f} 1930z" fill="{col}"/>')
        x += r.uniform(9, 17)
    return f'<g class="{p}-fgrass-{side}">{"".join(out)}</g>'

def bats(p, n, seed, ymin=170, ymax=470):
    """Murciélagos de silueta; cada uno = grupo #p-bat{k} con alas #p-bwL{k}/#p-bwR{k}."""
    r = R(seed); out = []
    for k in range(n):
        y = r.randint(ymin, ymax); s = r.uniform(.8, 1.35)
        out.append(f'<g id="{p}-bat{k}" transform="translate(-200 {y}) scale({s:.2f})"><g class="{p}-batin">'
                   f'<path id="{p}-bwL{k}" d="M0 0 Q-16 -22 -46 -12 Q-34 -6 -28 6 Q-16 -2 -8 8 Q-3 4 0 8z" fill="#03050c"/>'
                   f'<path id="{p}-bwR{k}" d="M0 0 Q16 -22 46 -12 Q34 -6 28 6 Q16 -2 8 8 Q3 4 0 8z" fill="#03050c"/>'
                   f'<ellipse cx="0" cy="3" rx="6" ry="9" fill="#03050c"/><path d="M-4 -4 l-3 -9 l6 5 l2 0 l6 -5 l-3 9z" fill="#03050c"/></g></g>')
    return "".join(out)


# ------------------------------------------------------------------ fauna (siluetas planas, rig simple para GSAP)
def _tf(i, x, y, s, flip, p, tint):
    return (f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">')

def cow(i, p, x, y, s=1.0, flip=1, col="#f3eee4", patch="#2b2622", tint=None, shadow=True):
    """Vaca de perfil mirando a +x. Rig: {i}-head (pasta), {i}-tail."""
    g = _tf(i, x, y, s, flip, p, tint)
    if shadow: g += '<ellipse cx="0" cy="4" rx="180" ry="14" fill="#000" opacity=".28"/>'
    for lx, dk in ((-104, 1), (-70, 0), (70, 0), (106, 1)):
        g += f'<rect x="{lx-12}" y="-118" width="24" height="116" rx="9" fill="{"#d8d0c2" if dk else col}"/><rect x="{lx-13}" y="-16" width="26" height="16" rx="5" fill="#3a2e26"/>'
    g += f'<g transform="translate(-142,-208)"><g id="{i}-tail"><path d="M0 0 Q-34 30 -22 104" stroke="{col}" stroke-width="10" fill="none" stroke-linecap="round"/><ellipse cx="-22" cy="110" rx="9" ry="18" fill="{patch}"/></g></g>'
    g += f'<g id="{i}-body"><rect x="-150" y="-238" width="300" height="146" rx="66" fill="{col}"/>'
    g += f'<path d="M-100 -236 Q-60 -250 -20 -232 Q-34 -190 -74 -176 Q-118 -184 -100 -236Z" fill="{patch}"/><path d="M40 -230 Q96 -240 130 -208 Q120 -168 80 -176 Q50 -190 40 -230Z" fill="{patch}"/><ellipse cx="-110" cy="-130" rx="26" ry="20" fill="{patch}"/>'
    g += f'<ellipse cx="0" cy="-96" rx="130" ry="18" fill="#000" opacity=".1"/><ellipse cx="64" cy="-94" rx="28" ry="18" fill="#f2b8b0"/></g>'
    g += (f'<g transform="translate(138,-206)"><g id="{i}-head"><rect x="-26" y="-12" width="70" height="86" rx="26" fill="{col}"/>'
          f'<path d="M-8 -6 Q40 -30 76 24 Q92 62 66 78 Q34 88 6 60Z" fill="{col}"/><ellipse cx="74" cy="60" rx="30" ry="22" fill="#f2b8b0"/><ellipse cx="84" cy="56" rx="4" ry="6" fill="#a8685f"/><ellipse cx="66" cy="66" rx="4" ry="6" fill="#a8685f"/>'
          f'<circle cx="40" cy="18" r="6.5" fill="#1a1410"/><circle cx="42" cy="16" r="2" fill="#fff"/><path d="M6 -6 L-4 -40 Q16 -34 24 -10Z" fill="#e9dfcc"/>'
          f'<path d="M-14 6 Q-44 -2 -50 24 Q-26 30 -10 22Z" fill="{patch}"/><path d="M-6 -4 Q-2 -22 8 -26" stroke="#e9dfcc" stroke-width="7" fill="none" stroke-linecap="round"/></g></g>')
    return g + '</g></g>'

def dog(i, p, x, y, s=1.0, flip=1, col="#b98550", dk="#6f4a2a", belly="#e8cfa4", tint=None):
    """Perro de perfil mirando a +x. Rig: {i}-tail, {i}-head, patas {i}-lf/{i}-lb."""
    g = _tf(i, x, y, s, flip, p, tint) + '<ellipse cx="0" cy="3" rx="82" ry="9" fill="#000" opacity=".28"/>'
    for nm, lx in (("lb", -40), ("lf", 42)):
        g += f'<g transform="translate({lx},-50)"><g id="{i}-{nm}"><rect x="-8" y="0" width="16" height="48" rx="7" fill="{dk if nm=="lb" else col}"/><ellipse cx="3" cy="48" rx="13" ry="6" fill="#3a2a1e"/></g></g>'
    g += f'<g transform="translate(-60,-84)"><g id="{i}-tail"><path d="M0 0 Q-30 -6 -36 -44" stroke="{col}" stroke-width="15" fill="none" stroke-linecap="round"/></g></g>'
    g += f'<g id="{i}-body"><ellipse cx="0" cy="-64" rx="66" ry="34" fill="{col}"/><ellipse cx="6" cy="-46" rx="46" ry="14" fill="{belly}" opacity=".85"/></g>'
    g += (f'<g transform="translate(62,-92)"><g id="{i}-head"><circle cx="0" cy="0" r="30" fill="{col}"/><ellipse cx="28" cy="10" rx="24" ry="15" fill="{belly}"/><circle cx="48" cy="2" r="7" fill="#1a1410"/>'
          f'<circle cx="10" cy="-8" r="5" fill="#1a1410"/><circle cx="11.5" cy="-9.5" r="1.6" fill="#fff"/><path d="M-6 -22 Q-34 -8 -26 28 Q-6 26 4 -4Z" fill="{dk}"/><path d="M26 22 Q36 28 44 20" stroke="#6a2a22" stroke-width="2.6" fill="none" stroke-linecap="round"/></g></g>')
    return g + '</g></g>'

def hen(i, p, x, y, s=1.0, flip=1, col="#c9733a", tint=None):
    """Gallina de perfil mirando a +x. Rig: {i}-head (picoteo)."""
    g = _tf(i, x, y, s, flip, p, tint) + '<ellipse cx="0" cy="2" rx="38" ry="6" fill="#000" opacity=".25"/>'
    g += '<path d="M-6 -34 L-8 0 M-8 0 l-10 2 M-8 0 l2 6 M-8 0 l10 4 M10 -34 L12 0 M12 0 l-10 2 M12 0 l2 6 M12 0 l10 4" stroke="#e0a02a" stroke-width="4" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M-46 -54 L-74 -92 Q-52 -92 -34 -78 L-62 -100 Q-36 -98 -22 -78Z" fill="#7a3a1a"/><path d="M-46 -48 Q-40 -16 2 -14 Q44 -16 40 -56 Q32 -84 4 -82 Q-24 -80 -46 -48Z" fill="{col}"/><path d="M-20 -52 Q-6 -34 22 -48 Q8 -28 -18 -34Z" fill="#9a4a22"/>'
    g += (f'<g transform="translate(34,-78)"><g id="{i}-head"><circle cx="0" cy="-8" r="13" fill="{col}"/><path d="M-6 -20 q2 -12 8 -4 q4 -10 8 0 q6 -6 4 8Z" fill="#d0342c"/><path d="M12 -10 L26 -6 L12 -2Z" fill="#f2c14e"/><circle cx="5" cy="-10" r="2.6" fill="#1a1410"/><ellipse cx="11" cy="3" rx="3" ry="6" fill="#d0342c"/></g></g>')
    return g + '</g></g>'

def owl(p, x, y, s=1.0, col="#0a0f22", rim="#3e4f8f"):
    """Búho posado en una rama (arriba/borde). Rig: #{p}-owlh (cabeza), #{p}-owle (ojos)."""
    g = f'<g id="{p}-owl" transform="translate({x},{y}) scale({s})">'
    g += f'<path d="M-130 4 Q-20 -8 120 6" stroke="{col}" stroke-width="18" fill="none" stroke-linecap="round"/><path d="M-130 -2 Q-20 -14 120 0" stroke="{rim}" stroke-width="3" fill="none" opacity=".7"/>'
    g += f'<ellipse cx="0" cy="-52" rx="34" ry="52" fill="{col}"/><path d="M-30 -80 Q-38 -40 -24 -4" stroke="{rim}" stroke-width="3" fill="none" opacity=".7"/><ellipse cx="0" cy="-38" rx="20" ry="32" fill="#151c3a"/>'
    g += f'<path d="M-6 -2 l-2 8 M-14 -2 l-2 8 M6 -2 l2 8 M14 -2 l2 8" stroke="#2a3050" stroke-width="3" stroke-linecap="round"/>'
    g += (f'<g transform="translate(0,-104)"><g id="{p}-owlh"><ellipse cx="0" cy="0" rx="38" ry="30" fill="{col}"/><path d="M-34 -16 L-40 -46 L-16 -26Z M34 -16 L40 -46 L16 -26Z" fill="{col}"/>'
          f'<path d="M-36 -8 Q-38 -26 -30 -34" stroke="{rim}" stroke-width="3" fill="none" opacity=".7"/>'
          f'<g id="{p}-owle"><circle cx="-16" cy="-2" r="14" fill="#ffd86a"/><circle cx="16" cy="-2" r="14" fill="#ffd86a"/><circle cx="-16" cy="-2" r="5.5" fill="{col}"/><circle cx="16" cy="-2" r="5.5" fill="{col}"/>'
          f'<circle cx="-16" cy="-2" r="30" fill="#ffd86a" opacity=".14"/><circle cx="16" cy="-2" r="30" fill="#ffd86a" opacity=".14"/></g><path d="M-5 8 L0 20 L5 8Z" fill="#c9a14a"/></g></g>')
    return g + '</g>'

def egret(p, x, y, s=1.0, col="#e6edf8", glow=True):
    """Garza blanca de pie en el agua. Rig: #{p}-egn (cuello)."""
    g = f'<g id="{p}-egret" transform="translate({x},{y}) scale({s})">'
    if glow: g += f'<ellipse cx="10" cy="-150" rx="130" ry="190" fill="url(#{p}-aura)" opacity=".55"/>'
    g += f'<path d="M-6 -96 L-10 0 M10 -96 L14 0" stroke="#4a5a70" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M-10 0 l-14 2 M14 0 l14 2" stroke="#4a5a70" stroke-width="4" stroke-linecap="round"/>'
    g += f'<path d="M-40 -128 Q-76 -104 -92 -86 Q-52 -92 -22 -104Z" fill="{col}" opacity=".9"/><ellipse cx="6" cy="-122" rx="44" ry="26" fill="{col}"/><path d="M-30 -118 Q0 -100 36 -116" stroke="#b9c6dc" stroke-width="3" fill="none" opacity=".7"/>'
    g += (f'<g transform="translate(30,-132)"><g id="{p}-egn"><path d="M0 0 Q30 -30 6 -60 Q-12 -84 18 -104" stroke="{col}" stroke-width="13" fill="none" stroke-linecap="round"/><circle cx="20" cy="-110" r="11" fill="{col}"/><path d="M29 -112 L66 -104 L29 -104Z" fill="#e8c24a"/><circle cx="23" cy="-113" r="2.4" fill="#0a1020"/></g></g>')
    return g + '</g>'

def fishjump(p, x, y, cls="fish"):
    """Pececito plateado que salta; JS lo anima (id #{p}-{cls})."""
    return (f'<g id="{p}-{cls}" opacity="0" transform="translate({x},{y})"><g class="{p}-{cls}in"><path d="M-24 0 Q0 -13 24 0 Q0 13 -24 0Z" fill="#d6e4f7"/><path d="M-22 0 L-38 -11 L-38 11Z" fill="#b9cbe6"/><path d="M-4 -9 L4 -20 L10 -8Z" fill="#b9cbe6"/>'
            f'<circle cx="13" cy="-2" r="2.4" fill="#0a1020"/><path d="M-12 -3 Q0 -6 10 -3" stroke="#8da4c8" stroke-width="2" fill="none"/></g></g>')

# ------------------------------------------------------------------ cielo
def birds(p, n, seed, y=420, s=1.0, col="#2a3550", cls="flock", spread=70):
    """Bandada en V. Grupo #{p}-{cls} (se desplaza con JS) y alas #{p}-{cls}-wl{k}/#{p}-{cls}-wr{k}."""
    r = R(seed); out = [f'<g id="{p}-{cls}"><g transform="translate(0 {y}) scale({s})">']
    for k in range(n):
        side = 1 if k % 2 else -1; rank = (k + 1) // 2
        dx = -rank * spread * 0.8 + r.uniform(-8, 8); dy = side * rank * spread * 0.45 + r.uniform(-10, 10); sc = r.uniform(.8, 1.15)
        out.append(f'<g transform="translate({dx:.0f},{dy:.0f}) scale({sc:.2f})"><path id="{p}-{cls}-wl{k}" d="M0 0 Q-14 -20 -40 -9 Q-24 -6 -12 5Z" fill="{col}"/><path id="{p}-{cls}-wr{k}" d="M0 0 Q14 -20 40 -9 Q24 -6 12 5Z" fill="{col}"/><ellipse cx="0" cy="2" rx="6.5" ry="5" fill="{col}"/></g>')
    return "".join(out) + '</g></g>'

def wisps(p, seed, ys, color="#6d82b8", op=.2, cls="wisp"):
    """Cirros alargados (vetas de nube) que cruzan el cielo."""
    r = R(seed); out = []
    for y in ys:
        x = r.randint(-200, 700); w = r.randint(520, 860)
        out.append(f'<g class="{p}-{cls}" opacity="{op}"><ellipse cx="{x}" cy="{y}" rx="{w/2:.0f}" ry="{r.randint(8,15)}" fill="{color}"/><ellipse cx="{x + w*.18:.0f}" cy="{y - 14}" rx="{w/3.2:.0f}" ry="{r.randint(6,10)}" fill="{color}"/><ellipse cx="{x - w*.2:.0f}" cy="{y + 12}" rx="{w/3.6:.0f}" ry="{r.randint(5,9)}" fill="{color}"/></g>')
    return "".join(out)

def shoot(p, x, y, ang=24, L=300):
    """Estrella fugaz; id #{p}-shoot (JS la mueve y desvanece)."""
    return (f'<g id="{p}-shoot" opacity="0"><linearGradient id="{p}-trail" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#cfe0ff" stop-opacity="0"/></linearGradient>'
            f'<g transform="translate({x},{y}) rotate({ang})"><path d="M0 0 L{-L} 0" stroke="url(#{p}-trail)" stroke-width="4" stroke-linecap="round"/><circle cx="0" cy="0" r="5" fill="#fff"/><circle cx="0" cy="0" r="14" fill="#cfe0ff" opacity=".35"/></g></g>')

def rays(p, cx, cy, n=7, color="#fff3c9", op=.16, span=70, length=1800):
    """Rayos de sol en abanico (se ve como luz atravesando el cielo)."""
    out = []
    for k in range(n):
        a = math.radians(-span / 2 + k * span / max(1, n - 1) + 90); w = math.radians(2.6)
        x1, y1 = cx + math.cos(a - w) * length, cy + math.sin(a - w) * length; x2, y2 = cx + math.cos(a + w) * length, cy + math.sin(a + w) * length
        out.append(f'<path d="M{cx} {cy} L{x1:.0f} {y1:.0f} L{x2:.0f} {y2:.0f}Z" fill="{color}" opacity="{op}"/>')
    return f'<g class="{p}-rays">{"".join(out)}</g>'

# ------------------------------------------------------------------ atrezo y campo
def haystack(x, y, s=1.0, col="#d8b25a", dk="#a8843a"):
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="4" rx="84" ry="10" fill="#000" opacity=".25"/><path d="M-76 0 Q-82 -84 0 -112 Q82 -84 76 0Z" fill="{col}"/>'
            f'<path d="M-40 -6 Q-46 -62 -6 -100 M10 -4 Q14 -60 4 -108 M44 -6 Q50 -50 34 -86" stroke="{dk}" stroke-width="4" fill="none" opacity=".6"/><path d="M-76 -28 Q0 -18 76 -28" stroke="{dk}" stroke-width="5" fill="none" opacity=".5"/></g>')

def stall(p, x, y, s=1.0, c1="#e0457b", c2="#fff4e0"):
    """Puesto de mercado con toldo a rayas y cajones de fruta."""
    g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="6" rx="190" ry="14" fill="#000" opacity=".22"/>'
    g += '<rect x="-160" y="-250" width="12" height="250" fill="#6a4a2a"/><rect x="148" y="-250" width="12" height="250" fill="#6a4a2a"/>'
    for k in range(8):
        x0 = -176 + k * 44; g += f'<path d="M{x0} -250 L{x0+44} -250 L{x0+52} -196 L{x0+8} -196Z" fill="{c1 if k%2==0 else c2}"/>'
    g += f'<path d="M-176 -196 Q-154 -178 -132 -196 Q-110 -178 -88 -196 Q-66 -178 -44 -196 Q-22 -178 0 -196 Q22 -178 44 -196 Q66 -178 88 -196 Q110 -178 132 -196 Q154 -178 176 -196" fill="none" stroke="{c1}" stroke-width="6"/>'
    g += '<rect x="-170" y="-96" width="340" height="14" fill="#8a5a30"/><rect x="-160" y="-82" width="320" height="82" fill="#a8743c"/><path d="M-160 -50 L160 -50" stroke="#6a4420" stroke-width="3"/>'
    for k, (cc, cx) in enumerate((("#e86f3c", -110), ("#d0342c", -40), ("#f2c14e", 30), ("#4ab870", 100))):
        g += f'<rect x="{cx-30}" y="-120" width="60" height="26" rx="4" fill="#c9a46a"/>' + "".join(f'<circle cx="{cx-18+j*18}" cy="{-130 - (j%2)*6}" r="12" fill="{cc}"/>' for j in range(3))
    return g + '</g>'

def well(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="6" rx="86" ry="12" fill="#000" opacity=".25"/><rect x="-66" y="-70" width="132" height="70" rx="10" fill="#b9b2a2"/><path d="M-66 -40 L66 -40 M-22 -70 L-22 -40 M26 -40 L26 0" stroke="#8f887a" stroke-width="3"/>'
            f'<rect x="-66" y="-84" width="132" height="18" rx="6" fill="#9c9484"/><rect x="-60" y="-190" width="10" height="110" fill="#6a4a2a"/><rect x="50" y="-190" width="10" height="110" fill="#6a4a2a"/>'
            f'<path d="M-86 -186 L0 -236 L86 -186Z" fill="#a8452f"/><path d="M0 -190 L0 -120" stroke="#2a1e14" stroke-width="3"/><path d="M-12 -120 L12 -120 L8 -98 L-8 -98Z" fill="#8a5a30"/></g>')

def laundry(p, x0, x1, y, cls="cloth"):
    """Tendedero con ropa meciéndose (clase {p}-{cls})."""
    cols = ["#f4ead6", "#e0457b", "#3a7ac9", "#f2c14e", "#4ab870"]; o = f'<path d="M{x0} {y} Q{(x0+x1)/2} {y+34} {x1} {y}" stroke="#4a3a2c" stroke-width="3" fill="none"/>'
    n = 5
    for k in range(n):
        t = (k + .5) / n; px = x0 + (x1 - x0) * t; py = y + 34 * 4 * t * (1 - t)
        o += f'<g class="{p}-{cls}" transform="translate({px:.0f},{py:.0f})"><g><rect x="-17" y="0" width="34" height="{44+(k%3)*10}" rx="3" fill="{cols[k%5]}"/><rect x="-17" y="0" width="34" height="8" fill="#000" opacity=".1"/></g></g>'
    return o

def field(p, y0, y1, c1="#7aa84a", c2="#8dbb55", n=9, xt=(120, 960), xb=(-260, 1340), horizon=None):
    """Campo labrado: trapecio de surcos que convergen (profundidad)."""
    out = [f'<path d="M{xt[0]} {y0} L{xt[1]} {y0} L{xb[1]} {y1} L{xb[0]} {y1}Z" fill="{c1}"/>']
    for k in range(0, n, 2):
        a0, a1 = k / n, (k + 1) / n
        pt = lambda a, yy: (xt[0] + (xt[1] - xt[0]) * a, xb[0] + (xb[1] - xb[0]) * a)
        t0, b0 = pt(a0, 0); t1, b1 = pt(a1, 0)
        out.append(f'<path d="M{t0:.0f} {y0} L{t1:.0f} {y0} L{b1:.0f} {y1} L{b0:.0f} {y1}Z" fill="{c2}"/>')
    return f'<g class="{p}-field">{"".join(out)}</g>'

def terraces(p, y0, y1, col="#2f6a3a", hl="#5aa05a", n=7, seed=3):
    """Cafetales en curvas de nivel sobre una ladera (franjas onduladas)."""
    r = R(seed); out = []
    for k in range(n):
        y = y0 + (y1 - y0) * k / n; amp = r.uniform(14, 34); ph = r.uniform(0, 80)
        d = f"M-20 {y:.0f} " + " ".join(f"Q{x+120:.0f} {y + (amp if (j%2==0) else -amp):.0f} {x+240:.0f} {y:.0f}" for j, x in enumerate(range(-20 - int(ph), 1100, 240)))
        out.append(f'<path d="{d}" stroke="{hl}" stroke-width="{6 + k*1.2:.1f}" fill="none" opacity=".45" stroke-linecap="round"/><path d="{d}" transform="translate(0 {10 + k*2})" stroke="{col}" stroke-width="{8 + k*1.4:.1f}" fill="none" opacity=".55" stroke-linecap="round"/>')
    return f'<g class="{p}-terr">{"".join(out)}</g>'

def cypress_row(p, xs, y, s=1.0, col="#0a1a22", rim=None):
    """Hilera de cipreses (silueta alta, da profundidad al horizonte)."""
    o = ""
    for k, x in enumerate(xs):
        h = 220 + (k * 53 % 90); sc = s * (.9 + (k * 37 % 30) / 100)
        o += f'<g transform="translate({x},{y}) scale({sc:.2f})"><path d="M0 {-h} Q34 {-h*.55} 22 0 L-22 0 Q-34 {-h*.55} 0 {-h}Z" fill="{col}"/>' + (f'<path d="M-2 {-h+10} Q-26 {-h*.55} -18 0" stroke="{rim}" stroke-width="3" fill="none" opacity=".6"/>' if rim else '') + '</g>'
    return o
