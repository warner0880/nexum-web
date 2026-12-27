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
    "amber":  dict(sky=("#120810", "#3a1a1c", "#9a5a2a"), ground="#150d0b", tint="amber"),
}
TINT = {
    "night": "0.66 0 0 0 0.00  0 0.70 0 0 0.01  0 0 0.92 0 0.035  0 0 0 1 0",
    "dusk":  "1.0 0 0 0 0.0  0 0.80 0 0 0.0  0 0 0.70 0 0.02  0 0 0 1 0",
    "dawn":  "0.80 0 0 0 0.03  0 0.82 0 0 0.03  0 0 0.95 0 0.05  0 0 0 1 0",
    "sil":   "0.10 0 0 0 0.012  0 0.12 0 0 0.024  0 0 0.20 0 0.07  0 0 0 1 0",
    "amber": "1.0 0 0 0 0.02  0 0.80 0 0 0.0  0 0 0.55 0 0.0  0 0 0 1 0",
}

def defs(p, pal="night"):
    c = PAL[pal]["sky"]
    out = [f'<defs>',
        f'<linearGradient id="{p}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c[0]}"/><stop offset=".55" stop-color="{c[1]}"/><stop offset="1" stop-color="{c[2]}"/></linearGradient>',
        f'<radialGradient id="{p}-mglow"><stop offset="0" stop-color="#f6f1de" stop-opacity=".6"/><stop offset="1" stop-color="#f6f1de" stop-opacity="0"/></radialGradient>',
        f'<radialGradient id="{p}-sun"><stop offset="0" stop-color="#ffe2a8" stop-opacity=".9"/><stop offset="1" stop-color="#ffb060" stop-opacity="0"/></radialGradient>',
        f'<radialGradient id="{p}-aura"><stop offset="0" stop-color="#cfe0ff" stop-opacity=".42"/><stop offset=".6" stop-color="#cfe0ff" stop-opacity=".14"/><stop offset="1" stop-color="#cfe0ff" stop-opacity="0"/></radialGradient>',
        f'<radialGradient id="{p}-fire"><stop offset="0" stop-color="#ffe08a" stop-opacity=".9"/><stop offset=".3" stop-color="#ff9a30" stop-opacity=".5"/><stop offset=".65" stop-color="#ff5a14" stop-opacity=".17"/><stop offset="1" stop-color="#ff4a10" stop-opacity="0"/></radialGradient>',
        f'<radialGradient id="{p}-lamp"><stop offset="0" stop-color="#ffd27a" stop-opacity=".7"/><stop offset=".45" stop-color="#ffb347" stop-opacity=".25"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>',
        f'<linearGradient id="{p}-dress" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#a9bbd6"/></linearGradient>',
        f'<radialGradient id="{p}-skin" cx=".38" cy=".3" r=".8"><stop offset="0" stop-color="#fff" stop-opacity=".28"/><stop offset="1" stop-color="#000" stop-opacity=".12"/></radialGradient>',
        f'<radialGradient id="{p}-gold"><stop offset="0" stop-color="#fff0a8" stop-opacity=".95"/><stop offset=".35" stop-color="#ffc94a" stop-opacity=".75"/><stop offset="1" stop-color="#c8801a" stop-opacity="0"/></radialGradient>',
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
        pts.append((1220, base_y - r.randint(h // 3, h)))       # cierra el borde derecho (sin tajo vertical)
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
    if state == "laugh":      # ojos cerrados de risa
        return "".join(f'<path d="M{sx*17-13} 3 Q{sx*17} -13 {sx*17+13} 3" stroke="#1a1410" stroke-width="5" fill="none" stroke-linecap="round"/>' for sx in (-1, 1))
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
         "blank": ("M-30 -25 L-8 -25", "M30 -25 L8 -25"),
         "laugh": ("M-30 -28 Q-19 -34 -7 -29", "M30 -28 Q19 -34 7 -29")}[state]
    return f'<path d="{P[0]}" stroke="{col}" stroke-width="{thick}" fill="none" stroke-linecap="round"/><path d="{P[1]}" stroke="{col}" stroke-width="{thick}" fill="none" stroke-linecap="round"/>'

def mouth_svg(state="calm"):
    return {"calm": '<path d="M-9 25 Q0 31 9 25" stroke="#6a2a22" stroke-width="3.6" fill="none" stroke-linecap="round"/>',
            "sad": '<path d="M-10 29 Q0 21 10 29" stroke="#6a2a22" stroke-width="3.6" fill="none" stroke-linecap="round"/>',
            "angry": '<path d="M-11 28 Q0 23 11 28" stroke="#6a2a22" stroke-width="4" fill="none" stroke-linecap="round"/>',
            "scared": '<ellipse cx="0" cy="29" rx="8" ry="11" fill="#4a1a1a"/><ellipse cx="0" cy="35" rx="5" ry="4" fill="#c4545a"/>',
            "surprised": '<ellipse cx="0" cy="28" rx="6" ry="8" fill="#4a1a1a"/>',
            "blank": '<path d="M-7 28 L7 28" stroke="#6a2a22" stroke-width="3.4" stroke-linecap="round"/>',
            "laugh": '<path d="M-17 20 Q0 52 17 20Z" fill="#4a1a1a"/><path d="M-13 22 Q0 27 13 22Z" fill="#f4eee0"/><ellipse cx="0" cy="40" rx="8" ry="5" fill="#c4545a"/>'}[state]

def person(i, p, x, y, s=1.0, kind="man", face="front", state="calm", hat=True, skin="#c98f6a", hair="#1a1410",
           shirt="#efe6d2", pants="#3b3029", poncho=None, skirt="#a8452f", flip=1, tint=None, old=False,
           look=0, hold=None, shadow=True, kidk=False, ext="", hairstyle="long", vest=None, apron=None, mustache=False, scarf=None, flower=None, bext="", hext="", iris=None):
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
            br = "".join(f'<ellipse cx="{sx*58}" cy="{40 + k*26}" rx="{15 - k*0.9:.1f}" ry="15" fill="{hair}" stroke="#fff" stroke-opacity=".16" stroke-width="2.2" transform="rotate({sx*(4 + k)} {sx*58} {40 + k*26})"/>' for sx in (-1, 1) for k in range(6))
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
    g += bext + '</g>'      # bext (ep. 12): ropa/adornos del torso que siguen el balanceo del cuerpo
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
        g += f'<g id="{i}-eyes">{eyes_svg(state, look, 0, "#1a1410", iris)}</g>' + brows_svg(state, "#d8d8d8" if old else "#2a1c14") + f'<g id="{i}-mouth">{mouth_svg(state)}</g>'
        if girl: g += "".join(f'<path d="M{sx*28} -12 l{sx*6} -6 M{sx*30} -6 l{sx*8} -3" stroke="#1a1410" stroke-width="3" stroke-linecap="round" fill="none"/>' for sx in (-1, 1))
        if kind == "woman": g += "".join(f'<circle cx="{sx*49}" cy="19" r="5" fill="#f2c14e"/><circle cx="{sx*50}" cy="17.5" r="1.8" fill="#fff" opacity=".7"/>' for sx in (-1, 1))
        if mustache and not old: g += f'<path d="M-17 20 Q-8 11 0 17 Q8 11 17 20 Q8 27 0 22 Q-8 27 -17 20Z" fill="{hair}"/>'
        if old and kind == "man": g += '<path d="M-26 22 Q-12 12 0 18 Q12 12 26 22 Q12 30 0 24 Q-12 30 -26 22Z" fill="#cfcfcf"/>'
        if old: g += '<path d="M-36 -2 q4 6 0 12 M36 -2 q-4 6 0 12" stroke="#000" stroke-opacity=".18" stroke-width="2.4" fill="none"/>'
    elif face == "side":
        g += f'<g id="{i}-eyes"><ellipse cx="26" cy="-2" rx="11" ry="14" fill="#fbf8f2"/><circle cx="30" cy="-2" r="6" fill="#1a1410"/><circle cx="32" cy="-5" r="2" fill="#fff"/></g><path d="M20 -26 Q30 -30 38 -26" stroke="#2a1c14" stroke-width="4" fill="none" stroke-linecap="round"/><ellipse cx="45" cy="10" rx="6" ry="5" fill="{skin}"/><path d="M26 28 Q34 32 40 28" stroke="#6a2a22" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
    # pelo
    hc = "#f1f1f1" if (old and hair == "#1a1410") else hair
    if face == "back":
        g += f'<ellipse id="{i}-hairf" cx="0" cy="-2" rx="47" ry="50" fill="{hc}"/>'
    elif not hat:
        if (kind == "woman" or kind == "kid") and hairstyle == "bun":
            g += f'<circle cx="0" cy="-74" r="25" fill="{hc}"/><circle cx="0" cy="-74" r="25" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="4"/><path d="M-22 -58 Q0 -50 22 -58" stroke="#e0457b" stroke-width="6" fill="none" stroke-linecap="round"/>'
        if kind == "woman" or kind == "kid":
            g += f'<path d="M-49 -4 Q-56 -64 0 -64 Q56 -64 49 -4 Q42 -36 22 -40 Q4 -26 -18 -40 Q-40 -36 -49 -4Z" fill="{hc}"/><path d="M-30 -52 Q-6 -66 22 -54" stroke="#fff" stroke-opacity=".18" stroke-width="5" fill="none"/>'
        else:
            g += f'<path id="{i}-hairf" d="M-49 -6 Q-52 -62 0 -64 Q52 -62 49 -6 Q42 -34 0 -36 Q-42 -34 -49 -6Z" fill="{hc}"/><path d="M-32 -50 Q-4 -64 28 -52" stroke="#fff" stroke-opacity=".18" stroke-width="5" fill="none"/>'
    if hat and face != "back-nohat":
        g += (f'<ellipse cx="0" cy="-34" rx="84" ry="16" fill="#cdb07a"/><path d="M-48 -36 Q-50 -86 0 -88 Q50 -86 48 -36Z" fill="#e6cc9c"/>'
              f'<path d="M-30 -80 Q-4 -92 28 -82" stroke="#fff" stroke-opacity=".4" stroke-width="5" fill="none"/><rect x="-48" y="-52" width="96" height="12" fill="#3a2a1c"/><ellipse cx="0" cy="-34" rx="84" ry="16" fill="none" stroke="#a8884e" stroke-width="3"/>'
              f'<path d="M-60 -30 Q0 -14 60 -30 Q0 -22 -60 -30Z" fill="#000" opacity=".25"/>')
    if flower and face == "front" and not hat:      # flor en el pelo
        g += "".join(f'<circle cx="{-36 + dx}" cy="{-40 + dy}" r="7" fill="{flower}"/>' for dx, dy in ((0, -9), (9, 0), (0, 9), (-9, 0))) + f'<circle cx="-36" cy="-40" r="5" fill="#f2c14e"/>'
    g += hext + '</g></g>' + ext + '</g></g>'      # hext (ep. 12): tocados/cascos/barbas dentro de {i}-head (giran con la cabeza)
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


# ======================================================================= EL MOHÁN (episodio 2)
# Kit del Mohán, del río y de la cueva. Convenciones: pies/origen en (0,0), y negativa hacia arriba;
# rigs como en person(): <g id=-pos transform=…><g id=…>…</g></g> (GSAP rota el interior con svgOrigin "0 0").
MO_SKIN, MO_DK, MO_HAIR, MO_HL = "#7d6a52", "#4d3f2f", "#0b1218", "#3a5266"
BONE, GOLD, GOLD2, GOLDD = "#efe6c8", "#f2c14e", "#ffe28a", "#9a6a1c"

def _tn(p, tint): return (f' filter="url(#{p}-t-{tint})"' if tint else "")

def claw(x, y, rot, L=34, w=5.4, curv=7, col=BONE):
    """garra curva que apunta a +y antes de rotar"""
    return (f'<path transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f})" d="M{-w} 0 Q{-w*.5:.1f} {L*.55:.1f} {curv} {L} Q{w*1.2:.1f} {L*.5:.1f} {w} 0Z" '
            f'fill="{col}" stroke="#000" stroke-opacity=".3" stroke-width="1.2"/>')

def hand_claw(skin=MO_SKIN, dk=MO_DK, L=34):
    """mano peluda con garras; apunta a +y; origen en la muñeca"""
    g = f'<ellipse cx="0" cy="14" rx="21" ry="17" fill="{skin}"/><ellipse cx="5" cy="20" rx="12" ry="8" fill="{dk}" opacity=".4"/>'
    for a in (-26, -9, 9, 26):
        r = math.radians(a); x0, y0 = math.sin(r) * 15, 24
        tx, ty = x0 + math.sin(r) * 30, y0 + math.cos(r) * 30
        g += (f'<path d="M{x0:.1f} {y0} L{tx:.1f} {ty:.1f}" stroke="{skin}" stroke-width="11" stroke-linecap="round"/>'
              f'<path d="M{x0+2:.1f} {y0} L{tx+2:.1f} {ty:.1f}" stroke="{dk}" stroke-width="4" stroke-linecap="round" opacity=".35"/>')
        g += claw(tx, ty - 2, -a * .9, L, 5.4, 7 if a > 0 else -7)
    g += f'<path d="M-16 8 L-34 26" stroke="{skin}" stroke-width="11" stroke-linecap="round"/>' + claw(-34, 25, 40, L * .78, 5, -6)
    g += f'<path d="M-20 -6 l-6 10 M-9 -8 l-3 12 M3 -8 l1 12 M14 -6 l5 10" stroke="{MO_HAIR}" stroke-width="3" stroke-linecap="round"/>'
    return g

def hairy_arm(x1, y1, x2, y2, w=24, skin=MO_SKIN, seed=1):
    """brazo peludo de un segmento (trazo redondeado + pelos perpendiculares)"""
    r = R(seed); dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    g = (f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{skin}" stroke-width="{w}" stroke-linecap="round"/>'
         f'<path d="M{x1+nx*w*.28:.1f} {y1+ny*w*.28:.1f} L{x2+nx*w*.28:.1f} {y2+ny*w*.28:.1f}" stroke="{MO_DK}" stroke-width="{w*.35:.1f}" stroke-linecap="round" opacity=".35"/>')
    for k in range(max(2, int(L / 9))):
        t = (k + .5) / max(2, int(L / 9)); px, py = x1 + dx * t, y1 + dy * t; sg = r.choice((-1, 1)); ln = r.uniform(7, 13)
        g += f'<path d="M{px+nx*sg*w*.45:.1f} {py+ny*sg*w*.45:.1f} l{nx*sg*ln:.1f} {ny*sg*ln:.1f}" stroke="{MO_HAIR}" stroke-width="2.4" stroke-linecap="round"/>'
    return g

def mo_eyes(p, glow=True):
    out = ""
    for sx in (-1, 1):
        cx = sx * 21
        if glow: out += f'<circle cx="{cx}" cy="-4" r="28" fill="#ffe27a" opacity=".3" filter="url(#{p}-soft)"/>'
        out += (f'<path d="M{cx-15} -4 Q{cx} -20 {cx+15} -4 Q{cx} 9 {cx-15} -4Z" fill="#fff4b0"/>'
                f'<ellipse cx="{cx}" cy="-4" rx="4.6" ry="8.4" fill="#1a1006"/><circle cx="{cx+1.6}" cy="-7" r="1.9" fill="#fff"/>')
    return out

def mo_head(p, i, eyes=True, cigar=False):
    """cabeza del Mohán en coordenadas locales (centro 0,0): melena enorme, barba larga hasta y≈224, ojos amarillos"""
    g = f'<g id="{i}-head">'
    g += (f'<path d="M-100 20 Q-130 -60 -70 -112 Q-40 -156 4 -128 Q46 -158 80 -110 Q136 -64 102 22 Q130 74 92 128 L70 84 L48 130 L26 84 L0 134 L-26 84 L-48 130 L-70 84 L-92 128 Q-130 74 -100 20Z" fill="{MO_HAIR}"/>'
          f'<path d="M-70 -100 Q-90 -40 -84 10 M-10 -128 Q-24 -80 -22 -56 M60 -108 Q82 -50 80 8" stroke="{MO_HL}" stroke-width="5" fill="none" stroke-linecap="round" opacity=".7"/>')
    g += f'<ellipse cx="0" cy="0" rx="46" ry="53" fill="{MO_SKIN}"/><ellipse cx="0" cy="0" rx="46" ry="53" fill="url(#{p}-skin)"/>'
    g += f'<path d="M-44 -4 Q-40 -50 0 -52 Q40 -50 44 -4 Q30 -30 0 -28 Q-30 -30 -44 -4Z" fill="#000" opacity=".16"/>'
    g += f'<path d="M-52 -6 Q-62 -70 -8 -72 Q46 -76 54 -4 Q44 -40 24 -42 L14 -22 L2 -46 L-12 -26 L-26 -46 Q-44 -38 -52 -6Z" fill="{MO_HAIR}"/>'
    g += f'<path d="M-40 -22 Q-24 -36 -5 -18 L-7 -9 Q-24 -24 -39 -12Z" fill="{MO_HAIR}"/><path d="M40 -22 Q24 -36 5 -18 L7 -9 Q24 -24 39 -12Z" fill="{MO_HAIR}"/>'
    if eyes: g += f'<g id="{i}-eyes">{mo_eyes(p)}</g>'
    g += (f'<path d="M-6 4 Q-17 22 -10 29 Q0 35 10 29 Q17 22 6 4 Q0 11 -6 4Z" fill="{MO_DK}"/>'
          f'<path d="M-36 8 q7 9 2 18 M36 8 q-7 9 -2 18" stroke="#000" stroke-opacity=".25" stroke-width="2.6" fill="none" stroke-linecap="round"/>')
    g += f'<path d="M-36 32 Q-18 18 0 29 Q18 18 36 32 Q20 46 0 40 Q-20 46 -36 32Z" fill="{MO_HAIR}"/>'
    g += (f'<path d="M-48 18 Q-62 82 -34 150 L-22 196 L-8 160 L0 224 L10 160 L22 198 L34 150 Q62 82 48 18 Q32 48 0 44 Q-32 48 -48 18Z" fill="{MO_HAIR}"/>'
          f'<path d="M-24 58 Q-30 110 -16 170 M0 52 L0 196 M24 58 Q30 110 16 170 M-38 40 Q-48 90 -30 130 M38 40 Q48 90 30 130" stroke="{MO_HL}" stroke-width="3.2" fill="none" stroke-linecap="round" opacity=".65"/>')
    if cigar:
        g += (f'<path d="M8 41 L62 53" stroke="#6a4420" stroke-width="12" stroke-linecap="round"/><path d="M8 39 L62 51" stroke="#a9753a" stroke-width="4" stroke-linecap="round" opacity=".6"/>'
              f'<circle cx="64" cy="54" r="15" fill="#ff7a2a" opacity=".5" filter="url(#{p}-soft)"/><circle cx="64" cy="54" r="6.5" fill="#ff5a1a"/><circle cx="63" cy="53" r="3" fill="#ffe08a"/>')
    return g + '</g>'

def mo_torso(w=72, top=-236, bot=-84, seed=5, fur=60):
    r = R(seed)
    g = f'<path d="M{-w} {bot} Q{-w-22} {(top+bot)/2:.0f} {-w+6} {top+6} Q0 {top-30} {w-6} {top+6} Q{w+22} {(top+bot)/2:.0f} {w} {bot}Z" fill="{MO_SKIN}"/>'
    g += f'<path d="M{w*.25:.0f} {top+10} Q{w+14} {(top+bot)/2:.0f} {w} {bot} L{w*.3:.0f} {bot}Z" fill="#000" opacity=".16"/>'
    for k in range(fur):
        x = r.uniform(-w + 8, w - 8); y = r.uniform(top + 14, bot - 6); l = r.uniform(8, 16); a = r.uniform(-.7, .7)
        g += f'<path d="M{x:.1f} {y:.1f} l{math.sin(a)*l:.1f} {math.cos(a)*l:.1f}" stroke="{MO_HAIR}" stroke-width="2.6" stroke-linecap="round" opacity=".75"/>'
    return g

def tiple(p, col="#b5753a", dk="#5f3818"):
    """tiple colombiano: cuerpo centrado en (0,0), mástil hacia -y, 12 cuerdas en 4 órdenes"""
    g = f'<rect x="-9" y="-215" width="18" height="170" rx="4" fill="#3a2414"/><rect x="-13" y="-248" width="26" height="42" rx="6" fill="#3a2414"/>'
    g += "".join(f'<circle cx="{sx*17}" cy="{yy}" r="4.4" fill="#d9cfa8"/>' for sx in (-1, 1) for yy in (-240, -226, -212))
    g += "".join(f'<path d="M-9 {yy} L9 {yy}" stroke="#d9cfa8" stroke-width="2" opacity=".6"/>' for yy in (-190, -160, -134, -112, -92, -76, -62))
    g += f'<path d="M-52 -34 Q-60 -80 -26 -78 Q0 -72 26 -78 Q60 -80 52 -34 Q42 -12 58 20 Q70 78 0 84 Q-70 78 -58 20 Q-42 -12 -52 -34Z" fill="{col}"/>'
    g += f'<path d="M-52 -34 Q-60 -80 -26 -78 Q-10 -76 0 -74 Q-30 -66 -40 -30 Q-48 -10 -38 22 Q-46 60 -20 78 Q-70 78 -58 20 Q-42 -12 -52 -34Z" fill="#fff" opacity=".1"/>'
    g += f'<circle cx="0" cy="12" r="20" fill="#1a0f08"/><circle cx="0" cy="12" r="23" fill="none" stroke="{dk}" stroke-width="4"/><rect x="-22" y="52" width="44" height="9" rx="3" fill="{dk}"/>'
    g += "".join(f'<path d="M{k*4} -214 L{k*4} 56" stroke="#e8e0c0" stroke-width="1.3" opacity=".8"/>' for k in (-3, -1, 1, 3))
    return g

MO_TIP = (62, -251)      # brasa del tabaco en mohan_sit (coordenadas locales, antes de escala y flip)

def mohan_sit(i, p, x, y, s=1.0, flip=1, tint=None, tiple_on=True, cigar=True, eyes=True, hs=.9):
    """El Mohán sentado en una roca (pies en 0,0). ids: -pos -body -head -eyes -tiple -aR (antebrazo que rasguea, pivote en el codo)"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"{_tn(p, tint)}><g id="{i}"><g id="{i}-body">'
    for sx in (-1, 1):
        g += (f'<path d="M{sx*40} -92 Q{sx*128} -104 {sx*132} -34 Q{sx*130} -2 {sx*98} 0 L{sx*30} 0Z" fill="{MO_SKIN}"/>'
              f'<path d="M{sx*40} -92 Q{sx*128} -104 {sx*132} -34 Q{sx*100} -60 {sx*60} -66Z" fill="#000" opacity=".12"/>'
              f'<ellipse cx="{sx*112}" cy="-2" rx="30" ry="11" fill="{MO_DK}"/>' + "".join(f'<ellipse cx="{sx*(96+k*13)}" cy="-6" rx="6" ry="8" fill="{MO_SKIN}"/>' for k in range(3)))
    g += '<path d="M-82 -100 L82 -100 L96 -8 L74 2 L58 -16 L36 2 L14 -14 L-6 2 L-30 -14 L-54 2 L-72 -12 L-96 -6Z" fill="#26362f"/><path d="M-82 -100 L82 -100 L84 -84 L-84 -84Z" fill="#000" opacity=".25"/>'
    g += mo_torso(72, -236, -84, 5, 60)
    g += "".join(f'<ellipse cx="{sx*70}" cy="-226" rx="30" ry="24" fill="{MO_SKIN}"/>' for sx in (-1, 1)) + '</g>'
    g += f'<g transform="translate(4,-300) scale({hs})">{mo_head(p, i, eyes, cigar)}</g>'
    if tiple_on: g += f'<g id="{i}-tiple" transform="translate(34,-118) rotate(-52)">{tiple(p)}</g>'
    g += hairy_arm(-70, -226, -112, -150, 26, MO_SKIN, 3) + hairy_arm(-112, -150, -88, -202, 24, MO_SKIN, 4)
    g += f'<g transform="translate(-88,-202) rotate(-150)">{hand_claw(L=26)}</g>'
    g += hairy_arm(72, -226, 104, -146, 26, MO_SKIN, 5)
    g += (f'<g transform="translate(104,-146)"><g id="{i}-aR">' + hairy_arm(0, 0, -62, 22, 24, MO_SKIN, 6)
          + f'<g transform="translate(-62,22) rotate(105)">{hand_claw(L=26)}</g></g></g>')
    return g + '</g></g>'

def mohan_bust(i, p, x, y, s=1.0, flip=1, tint=None, eyes=True, hs=1.0):
    """El Mohán asomando (cabeza y hombros). Origen = línea de agua. ids: -pos -body -head -eyes"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"{_tn(p, tint)}><g id="{i}"><g id="{i}-body">'
    g += mo_torso(150, -90, 120, 8, 90) + '</g>'
    g += f'<g transform="translate(0,-205) scale({hs})">{mo_head(p, i, eyes)}</g></g></g>'
    return g

def water_eyes(p, i, x, y, s=1.0, gap=34):
    """dos ojos amarillos brillando bajo el agua. #i (opacity) > #i-eyes (parpadeo)"""
    g = f'<g id="{i}" transform="translate({x},{y}) scale({s})" opacity="0"><g id="{i}-eyes">'
    for sx in (-1, 1):
        cx = sx * gap
        g += (f'<circle cx="{cx}" cy="0" r="46" fill="#ffe27a" opacity=".3" filter="url(#{p}-glow)"/>'
              f'<path d="M{cx-22} 0 Q{cx} -17 {cx+22} 0 Q{cx} 15 {cx-22} 0Z" fill="#fff4b0"/><ellipse cx="{cx}" cy="0" rx="5" ry="12" fill="#1a1006"/>')
    return g + '</g></g>'

def hand_rising(p, i, x, y, s=1.0, flip=1, tint=None, L=420, up=34):
    """brazo peludo (cónico) que sale del agua con la mano abierta y garras hacia arriba. Origen = línea de agua; `up` = cuánto asoma el brazo sobre ella antes de la mano. ids: -pos > i"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"{_tn(p, tint)}><g id="{i}">'
    g += f'<path d="M-34 {L} Q-30 {L*.4:.0f} -22 {-up} L22 {-up} Q32 {L*.4:.0f} 38 {L}Z" fill="{MO_SKIN}"/><path d="M6 {L} Q10 {L*.4:.0f} 6 {-up} L22 {-up} Q32 {L*.4:.0f} 38 {L}Z" fill="#000" opacity=".14"/>'
    r = R(11)
    for k in range(int((L + up) / 13)):
        yy = -up + 4 + k * 13; hw = 22 + (yy + up) / (L + up) * 14; sg = 1 if k % 2 else -1; ln = r.uniform(8, 15)
        g += f'<path d="M{sg*hw:.0f} {yy} l{sg*ln:.1f} {r.uniform(-3,5):.1f}" stroke="{MO_HAIR}" stroke-width="2.6" stroke-linecap="round"/>'
    g += f'<g transform="translate(0,{-up}) rotate(180) scale(1.9)">{hand_claw(L=36)}</g></g></g>'
    return g

def canoe(i, p, x, y, s=1.0, flip=1, tint=None, fisher=True, lamp=True, rod=True, hat=True, shirt="#efe6d2", look="front"):
    """canoa de tronco con pescador sentado. ids: -pos (mueve/escala) > i (rota/vuelca; pivote 0 0 = flotación) > -fish -rod -lamp.
    El tinte nocturno solo afecta al casco y al pescador, no a la luz del farol."""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"><g id="{i}"><g{_tn(p, tint)}>'
    g += '<ellipse cx="0" cy="30" rx="215" ry="14" fill="#000" opacity=".3"/>'
    g += '<path d="M-190 -36 Q-150 -26 0 -26 Q150 -26 190 -36 L176 -18 Q0 -8 -176 -18Z" fill="#26150a"/>'
    if fisher:
        g += (f'<clipPath id="{i}-clip"><rect x="-320" y="-640" width="640" height="676"/></clipPath><g id="{i}-fish"><g clip-path="url(#{i}-clip)">'
              + person(f"{i}f", p, 10, 56, .58, "man", look, "calm", hat, shirt=shirt, pants="#3b3029", shadow=False, mustache=True, scarf="#c0392b") + '</g></g>')
    if rod: g += f'<g id="{i}-rod"><path d="M34 -44 L-176 -214" stroke="#4a3320" stroke-width="6" stroke-linecap="round"/><path d="M-176 -214 L-190 26" stroke="#e8f0ff" stroke-opacity=".7" stroke-width="1.8"/></g>'
    g += ('<path d="M-196 -40 Q-176 20 -110 30 L110 30 Q176 20 196 -40 Q150 -24 0 -24 Q-150 -24 -196 -40Z" fill="#6a4426"/>'
          '<path d="M-196 -40 Q-150 -24 0 -24 Q150 -24 196 -40 L190 -30 Q0 -12 -190 -30Z" fill="#8f6038"/>'
          '<path d="M-170 -2 Q0 12 170 -2 M-150 12 Q0 24 150 12" stroke="#2a190d" stroke-opacity=".4" stroke-width="3" fill="none"/>'
          '<path d="M-110 30 Q0 38 110 30" stroke="#000" stroke-opacity=".25" stroke-width="5" fill="none"/>')
    g += '<path d="M160 -34 L160 -128" stroke="#3a2414" stroke-width="6"/></g>' if lamp else '</g>'
    if lamp: g += lantern(f"{i}l", p, 160, -138, .8)
    return g + '</g></g>'

def net(p, i, x, y, rx=230, ry=120, col="#d8d2b8", mesh=30):
    """atarraya (red circular de lanzar) con malla en rombos, flotadores y plomos. ids: i > -n1 (malla) -n2 (segunda capa) -knot"""
    pid = f"{i}-pat"
    g = (f'<defs><pattern id="{pid}" width="{mesh}" height="{mesh}" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
         f'<path d="M0 0 L{mesh} 0 M0 0 L0 {mesh}" stroke="{col}" stroke-width="2.6" fill="none"/></pattern></defs>')
    g += f'<g transform="translate({x},{y})"><g id="{i}">'
    for k, (rr, rot) in enumerate(((1.0, 0), (.86, 25))):
        g += f'<g id="{i}-n{k+1}"><ellipse cx="0" cy="0" rx="{rx*rr}" ry="{ry*rr}" fill="url(#{pid})" opacity="{.95 if k == 0 else .7}"/><ellipse cx="0" cy="0" rx="{rx*rr}" ry="{ry*rr}" fill="none" stroke="{col}" stroke-width="4"/>'
        for a in range(0, 360, 30):
            ax, ay = math.cos(math.radians(a + rot)) * rx * rr, math.sin(math.radians(a + rot)) * ry * rr
            g += f'<ellipse cx="{ax:.0f}" cy="{ay:.0f}" rx="9" ry="6" fill="{"#e8d6a0" if (a//30) % 2 else "#2a2a30"}"/>'
        g += '</g>'
    g += (f'<g id="{i}-knot" opacity="0"><path d="M-60 0 C-60 -50 60 -50 60 0 C60 50 -60 50 -60 0 M-30 -30 C40 -60 70 20 0 40 C-60 50 -70 -20 -10 -30 M20 -10 C50 -20 40 40 -10 30" stroke="{col}" stroke-width="7" fill="none" stroke-linecap="round"/></g>')
    return g + '</g></g>'

def cave(p, i, x, y, s=1.0, gold=False, rock="#0b1020", rim="#2a3f86"):
    """peña con cueva (boca en el centro). Con gold=True la boca brilla dorada. ids: i, -glow"""
    mouth = "M-120 0 Q-132 -150 0 -206 Q132 -150 120 0Z"
    g = f'<g id="{i}" transform="translate({x},{y}) scale({s})">'
    g += f'<path d="M-380 0 Q-360 -250 -150 -340 Q0 -410 150 -340 Q360 -250 380 0Z" fill="{rock}"/>'
    g += f'<path d="M-380 0 Q-360 -250 -150 -340 Q-30 -392 40 -396 Q-110 -330 -190 -240 Q-300 -130 -330 0Z" fill="{rim}" opacity=".5"/>'
    g += f'<clipPath id="{i}-mc"><path d="{mouth}"/></clipPath><path d="{mouth}" fill="#010208"/>'
    if gold:
        g += (f'<g clip-path="url(#{i}-mc)"><g id="{i}-glow"><ellipse cx="0" cy="-60" rx="170" ry="150" fill="url(#{p}-gold)"/>'
              f'<ellipse cx="0" cy="-8" rx="110" ry="30" fill="{GOLD}"/><ellipse cx="-50" cy="-24" rx="46" ry="18" fill="{GOLD2}"/><ellipse cx="46" cy="-22" rx="38" ry="16" fill="{GOLD2}"/>'
              f'<path d="M-30 -30 L-18 -70 L-6 -30Z M20 -30 L34 -88 L46 -30Z" fill="{GOLDD}"/></g></g>')
    g += (f'<path d="M-124 -128 L-100 -92 L-84 -150 L-54 -88 L-30 -172 L0 -98 L28 -178 L56 -94 L84 -156 L100 -98 L126 -132 Q134 -156 0 -214 Q-134 -156 -124 -128Z" fill="{rock}"/>'
          f'<path d="M-300 -60 Q-290 -140 -214 -170 M-250 -10 Q-250 -90 -170 -110" stroke="{rim}" stroke-width="5" fill="none" opacity=".35"/>'
          '<path d="M-150 -330 Q-160 -270 -152 -214 M-40 -388 Q-48 -330 -42 -280 M100 -360 Q112 -300 104 -250 M210 -300 Q222 -246 214 -200" stroke="#142a1c" stroke-width="7" fill="none" stroke-linecap="round"/>')
    return g + '</g>'

def coin_pile(p, x, y, s=1.0, n=26, seed=4):
    r = R(seed); g = f'<g transform="translate({x},{y}) scale({s})"><path d="M-170 0 Q-120 -90 0 -110 Q120 -90 170 0Z" fill="{GOLDD}"/>'
    for k in range(n):
        cx = r.uniform(-140, 140); cy = -r.uniform(0, 100) * (1 - abs(cx) / 200)
        g += f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{r.uniform(15,24):.0f}" ry="{r.uniform(7,11):.0f}" fill="{r.choice([GOLD, GOLD2, "#e0a830"])}" stroke="{GOLDD}" stroke-width="2"/>'
    return g + '</g>'

def chest(p, x, y, s=1.0):
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-110" y="-110" width="220" height="110" rx="10" fill="#5a3418"/><rect x="-110" y="-110" width="220" height="30" fill="#7a4a24"/>'
    g += f'<path d="M-100 -108 Q0 -190 100 -108Z" fill="#6a3d1c"/><path d="M-100 -108 Q0 -150 100 -108" stroke="#c9a24a" stroke-width="7" fill="none"/>'
    g += f'<rect x="-114" y="-78" width="228" height="12" fill="#c9a24a"/><rect x="-14" y="-92" width="28" height="36" rx="5" fill="#e0b24a"/><circle cx="0" cy="-74" r="5" fill="#2a190d"/>'
    g += f'<path d="M-90 -112 Q-40 -150 0 -146 Q60 -150 96 -112Z" fill="{GOLD}"/>' + "".join(f'<ellipse cx="{xx}" cy="{-122-k%2*9}" rx="18" ry="8" fill="{GOLD2}" stroke="{GOLDD}" stroke-width="2"/>' for k, xx in enumerate(range(-70, 80, 30)))
    return g + '</g>'

def idol(p, x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-30 0 L-22 -70 L22 -70 L30 0Z" fill="{GOLDD}"/><path d="M-34 -70 Q0 -96 34 -70 L26 -140 Q0 -170 -26 -140Z" fill="{GOLD}"/>'
            f'<circle cx="0" cy="-168" r="26" fill="{GOLD2}"/><path d="M-26 -176 Q0 -210 26 -176 M-38 -160 l-20 -18 M38 -160 l20 -18" stroke="{GOLD}" stroke-width="6" fill="none" stroke-linecap="round"/>'
            f'<circle cx="-9" cy="-170" r="3.4" fill="#2a190d"/><circle cx="9" cy="-170" r="3.4" fill="#2a190d"/></g>')

def sparkle(p, x, y, s=1.0, cls="spk", col="#fff6c0"):
    return f'<path class="{p}-{cls}" transform="translate({x},{y}) scale({s})" d="M0 -22 Q2 -3 22 0 Q2 3 0 22 Q-2 3 -22 0 Q-2 -3 0 -22Z" fill="{col}" opacity="0"/>'

def offerings(p, i, x, y, s=1.0):
    """ofrendas sobre una hoja de plátano: tabaco, sal y aguardiente. ids: i > -tab -sal -bot"""
    g = f'<g transform="translate({x},{y}) scale({s})"><g id="{i}">'
    g += '<path d="M-270 6 Q-130 -48 0 -40 Q140 -48 270 6 Q140 46 0 46 Q-130 46 -270 6Z" fill="#2f6a3c"/><path d="M0 -40 L0 44 M-130 -34 L-170 22 M130 -34 L170 22" stroke="#1f4a2a" stroke-width="3" opacity=".6"/>'
    g += f'<g id="{i}-tab">' + "".join(
        f'<g transform="translate({-170+k*14},{-8+k*22}) rotate({-12+k*9})"><rect x="-70" y="-13" width="140" height="26" rx="13" fill="#7a4a22"/><rect x="-70" y="-13" width="140" height="9" rx="4" fill="#a9753a" opacity=".6"/>'
        f'<rect x="-20" y="-14" width="26" height="28" fill="#c0392b"/><rect x="-15" y="-14" width="4" height="28" fill="{GOLD}"/><path d="M-70 -4 l-9 -3 M-70 4 l-10 3" stroke="#7a4a22" stroke-width="3"/></g>' for k in range(2)) + '</g>'
    g += (f'<g id="{i}-sal" transform="translate(10,-4)"><path d="M-64 -4 Q-58 44 0 48 Q58 44 64 -4Z" fill="#a8602f"/><ellipse cx="0" cy="-4" rx="64" ry="13" fill="#c27b44"/>'
          '<path d="M-54 -6 Q-30 -54 0 -58 Q30 -54 54 -6Z" fill="#f4f1ea"/><path d="M-30 -20 Q-14 -40 4 -44" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" opacity=".7"/></g>')
    g += (f'<g id="{i}-bot" transform="translate(176,-6)"><rect x="-24" y="-124" width="48" height="136" rx="16" fill="#cfe4d8" opacity=".85"/><rect x="-24" y="-124" width="14" height="136" rx="7" fill="#fff" opacity=".35"/>'
          '<rect x="-10" y="-166" width="20" height="48" rx="5" fill="#cfe4d8" opacity=".85"/><rect x="-12" y="-176" width="24" height="14" rx="3" fill="#a9753a"/>'
          '<rect x="-24" y="-82" width="48" height="50" fill="#efe6d2"/><rect x="-24" y="-66" width="48" height="10" fill="#c0392b"/><circle cx="0" cy="-47" r="4" fill="#c0392b"/></g>')
    return g + '</g></g>'

def smoke(p, x, y, n=5, cls="smk", col="#cfd8ea", w=11, op=.6):
    """espirales de humo (cada una = <g class=p-cls>, nace en 0,0 y sube): animar con y/opacity/scale en stagger"""
    one = f'<path d="M0 0 C-34 -26 -34 -62 0 -74 C34 -86 34 -124 2 -134 C-24 -142 -22 -170 0 -178" stroke="{col}" stroke-width="{w}" stroke-linecap="round" fill="none" opacity="{op}" filter="url(#{p}-soft)"/>'
    return f'<g transform="translate({x},{y})">' + "".join(f'<g class="{p}-{cls}" opacity="0">{one}</g>' for _ in range(n)) + '</g>'

def notes(p, x, y, n=6, cls="nt", col="#ffe9a8", s=1.0):
    """notas musicales flotantes (cada nota = <g class=p-cls>)"""
    out = f'<g transform="translate({x},{y}) scale({s})">'
    for k in range(n):
        ox = (k % 3 - 1) * 70 + (k * 13) % 30; oy = -(k % 2) * 40
        head = f'<ellipse cx="0" cy="0" rx="13" ry="9.5" transform="rotate(-22)" fill="{col}"/>'
        if k % 2 == 0: shape = head + f'<path d="M11 -3 L11 -52" stroke="{col}" stroke-width="4.4" stroke-linecap="round"/><path d="M11 -52 Q30 -44 28 -26 Q24 -40 11 -40Z" fill="{col}"/>'
        else: shape = head + f'<ellipse cx="34" cy="-8" rx="13" ry="9.5" transform="rotate(-22 34 -8)" fill="{col}"/><path d="M11 -3 L11 -54 L45 -62 L45 -10" stroke="{col}" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round" fill="none"/><path d="M11 -54 L45 -62 L45 -48 L11 -40Z" fill="{col}"/>'
        out += f'<g transform="translate({ox},{oy})"><g class="{p}-{cls}" opacity="0">{shape}<circle cx="14" cy="-20" r="30" fill="{col}" opacity=".16" filter="url(#{p}-soft)"/></g></g>'
    return out + '</g>'

def clothes(p, x, y, cls="clo"):
    """prendas flotando río abajo (camisa, falda, toalla, blusa). cada una <g class=p-clo> con el pivote en su centro"""
    shirt = '<path d="M-34 -20 L-16 -28 Q0 -18 16 -28 L34 -20 L50 6 L30 14 L24 2 L24 40 L-24 40 L-24 2 L-30 14 L-50 6Z" fill="{c}"/><path d="M-16 -28 Q0 -18 16 -28" stroke="#000" stroke-opacity=".25" stroke-width="3" fill="none"/>'
    skirt = '<path d="M-26 -22 L26 -22 L52 38 Q0 50 -52 38Z" fill="{c}"/><rect x="-26" y="-26" width="52" height="9" fill="#00000030"/><path d="M-12 -18 L-22 38 M8 -18 L14 40" stroke="#000" stroke-opacity=".2" stroke-width="3"/>'
    towel = '<rect x="-46" y="-22" width="92" height="44" rx="4" fill="{c}"/><path d="M-46 -8 L46 -8 M-46 8 L46 8" stroke="#fff" stroke-opacity=".7" stroke-width="5"/>'
    items = [(shirt, "#f4efe2", -380, 20, 0), (skirt, "#c0392b", -170, 70, 1), (towel, "#3a7ac9", 60, 10, 2), (shirt, "#f2c14e", 260, 62, 3)]
    out = f'<g transform="translate({x},{y})">'
    for k, (shp, c, dx, dy, _) in enumerate(items):
        out += f'<g transform="translate({dx},{dy}) scale(1,.55)"><g class="{p}-{cls}">{shp.format(c=c)}</g></g>'
    return out + '</g>'

def whirl(p, cx, cy, R_=300, flat=.3, arms=3, col="#bcd0f0", extra=""):
    """remolino visto en perspectiva: espirales que giran (animar #p-whirl con rotation, svgOrigin '0 0')"""
    paths = ""
    for k in range(arms):
        pts = []
        for j in range(61):
            t = j / 60; a = t * 2.4 * math.pi + k * 2 * math.pi / arms; r = R_ * (1 - t * .95)
            pts.append(f'{math.cos(a)*r:.0f} {math.sin(a)*r:.0f}')
        paths += f'<path d="M{" L".join(pts)}" stroke="{col}" stroke-width="{8 - k}" fill="none" stroke-linecap="round" opacity="{.8-k*.1:.2f}"/>'
    return (f'<g transform="translate({cx},{cy}) scale(1,{flat})"><ellipse cx="0" cy="0" rx="{R_*1.05}" ry="{R_*1.05}" fill="#02040c" opacity=".35"/>'
            f'<g id="{p}-whirl">{paths}{extra}</g><circle cx="0" cy="0" r="{R_*.1:.0f}" fill="#01030a"/></g>')

def boulder(x, y, s=1.0, col="#141b2e", hl="#34498f"):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-220 0 Q-230 -110 -120 -150 Q-30 -190 70 -160 Q200 -130 230 -40 L240 0Z" fill="{col}"/>'
            f'<path d="M-220 0 Q-230 -110 -120 -150 Q-30 -190 70 -160 Q-70 -140 -150 -90 Q-210 -50 -214 0Z" fill="{hl}" opacity=".55"/>'
            f'<path d="M80 -150 Q170 -120 210 -50 Q150 -100 80 -150Z" fill="{hl}" opacity=".3"/></g>')

def hat_float(i, p, x, y, s=1.0):
    """sombrero de pescador flotando"""
    return (f'<g id="{i}" transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="8" rx="90" ry="16" fill="#000" opacity=".3"/>'
            f'<ellipse cx="0" cy="0" rx="84" ry="16" fill="#cdb07a"/><path d="M-48 -2 Q-50 -52 0 -54 Q50 -52 48 -2Z" fill="#e6cc9c"/><rect x="-48" y="-18" width="96" height="12" fill="#3a2a1c"/></g>')


# ======================================================================= LA PATASOLA (episodio 3)
# Convenciones como en el kit del Mohán: pies en (0,0), y negativa hacia arriba, cabeza centrada en (0,-270).
PA_SKIN, PA_DK, PA_HAIR, PA_HL = "#8f9d8e", "#4d5a50", "#05070c", "#34425e"
PA_DRESS, PA_RAG, EMBER = "#8c1f38", "#cbbfa6", "#ff6a1a"

def pat_eyes(p, glow=True):
    """ojos de brasa (centro 0,0): dos almendras naranja con pupila rasgada"""
    out = ""
    for sx in (-1, 1):
        cx = sx * 19
        if glow: out += f'<circle cx="{cx}" cy="-2" r="30" fill="{EMBER}" opacity=".5" filter="url(#{p}-soft)"/>'
        out += (f'<g transform="rotate({sx*-9} {cx} -2)"><path d="M{cx-16} -2 Q{cx} -20 {cx+16} -2 Q{cx} 11 {cx-16} -2Z" fill="#ffa63a"/>'
                f'<path d="M{cx-10} -3 Q{cx} -12 {cx+10} -3 Q{cx} 5 {cx-10} -3Z" fill="#fff0b0"/><ellipse cx="{cx}" cy="-3" rx="2.8" ry="7.5" fill="#3a0a00"/></g>')
    return out

def pat_head(p, i, eyes=True, open_=True, hair_front=True):
    """cabeza de la Patasola monstruo (centro 0,0): piel gris verdosa, ojos de brasa, colmillos, melena enmarañada"""
    g = f'<g id="{i}-head">'
    g += (f'<path d="M-64 -22 Q-90 60 -72 154 L-54 122 L-46 176 L-32 128 L-20 184 L-4 130 L10 188 L24 130 L40 178 L52 122 L70 154 Q90 60 64 -22 Q40 -80 0 -78 Q-40 -80 -64 -22Z" fill="{PA_HAIR}"/>'
          f'<ellipse cx="0" cy="2" rx="42" ry="52" fill="{PA_SKIN}"/><ellipse cx="0" cy="2" rx="42" ry="52" fill="url(#{p}-skin)"/>'
          f'<path d="M-36 12 Q-28 32 -12 42 Q-30 42 -40 28Z" fill="#000" opacity=".25"/><path d="M36 12 Q28 32 12 42 Q30 42 40 28Z" fill="#000" opacity=".25"/>'
          f'<ellipse cx="-19" cy="-2" rx="20" ry="15" fill="#10150f" opacity=".6"/><ellipse cx="19" cy="-2" rx="20" ry="15" fill="#10150f" opacity=".6"/>'
          f'<path d="M-30 -22 Q-19 -28 -8 -20 M30 -22 Q19 -28 8 -20" stroke="#10150f" stroke-width="4.5" fill="none" stroke-linecap="round"/>')
    if eyes: g += f'<g id="{i}-eyes">{pat_eyes(p)}</g>'
    g += '<path d="M-6 16 Q0 8 6 16" stroke="#000" stroke-opacity=".45" stroke-width="3" fill="none" stroke-linecap="round"/>'
    if open_:
        g += '<path d="M-26 28 Q0 19 26 28 Q22 58 0 64 Q-22 58 -26 28Z" fill="#1a0408"/>'
        g += "".join(f'<path d="M{x} 27 L{x+4.5} {27+h} L{x+9} 27Z" fill="#f5f0dc"/>' for x, h in ((-24, 22), (-13, 14), (4, 14), (15, 22)))
        g += "".join(f'<path d="M{x} 61 L{x+4} {61-h} L{x+8} 61Z" fill="#f5f0dc"/>' for x, h in ((-15, 12), (7, 12)))
        g += '<path d="M-9 54 Q0 45 9 54 Q0 63 -9 54Z" fill="#8a2a3a"/><path d="M-16 60 Q0 84 16 60 Q12 94 0 100 Q-12 94 -16 60Z" fill="#7a1020" opacity=".85"/>'
    else:
        g += '<path d="M-16 34 Q0 40 16 34" stroke="#2a0a10" stroke-width="3.6" fill="none" stroke-linecap="round"/>'
    if hair_front:
        g += (f'<path d="M-47 -8 Q-54 -62 0 -64 Q54 -62 47 -8 Q32 -44 8 -46 Q-4 -30 -18 -46 Q-38 -42 -47 -8Z" fill="{PA_HAIR}"/>'
              f'<path d="M-50 -6 Q-72 56 -56 126 Q-46 84 -42 40Z" fill="{PA_HAIR}"/><path d="M50 -6 Q72 56 56 126 Q46 84 42 40Z" fill="{PA_HAIR}"/>'
              f'<path d="M-30 -52 Q-6 -66 24 -54" stroke="{PA_HL}" stroke-width="4" fill="none" opacity=".6"/>')
    return g + '</g>'

def patasola(i, p, x, y, s=1.0, flip=1, tint=None, eyes=True, open_=True):
    """La Patasola monstruo, de cuerpo entero, con UNA sola pierna. ids: -pos > i; -hair -leg -body -aL -aR -head -eyes (-leg pivota en la cadera)"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"><g id="{i}"><g{_tn(p, tint)}>'
    g += '<ellipse cx="4" cy="3" rx="52" ry="10" fill="#000" opacity=".3"/>'
    g += (f'<g id="{i}-hair" transform="translate(0,-300)"><path d="M-66 -10 Q-122 90 -94 232 L-76 198 L-66 264 L-48 208 L-38 280 L-22 210 L-6 284 L10 212 L28 278 L42 208 L60 264 L70 198 L90 234 Q124 90 66 -10Z" fill="{PA_HAIR}"/>'
          f'<path d="M-52 20 Q-84 110 -66 212 M0 40 Q-6 140 4 252 M50 20 Q82 110 64 212" stroke="{PA_HL}" stroke-width="4" fill="none" opacity=".5"/></g>')
    g += (f'<g transform="translate(4,-128)"><g id="{i}-leg"><path d="M-17 0 Q-15 30 -12 62 L-9 124 L11 124 L14 62 Q17 30 19 0Z" fill="{PA_SKIN}"/>'
          f'<path d="M5 0 Q10 40 11 124 L14 62 Q17 30 19 0Z" fill="#000" opacity=".16"/><ellipse cx="0" cy="62" rx="14" ry="9" fill="{PA_DK}" opacity=".55"/>'
          f'<path d="M-12 122 Q-28 128 -32 134 Q-4 142 28 136 Q26 124 12 122Z" fill="{PA_SKIN}"/>'
          + claw(26, 130, -90, 16, 3.6, 3) + claw(27, 135, -80, 15, 3.4, 3) + claw(24, 139, -70, 14, 3.2, 3) + '</g></g>')
    g += f'<path d="M-42 -170 L42 -170 L60 -88 L50 -76 L42 -94 L30 -60 L18 -92 L4 -54 L-8 -88 L-22 -62 L-30 -92 L-46 -70 L-60 -94Z" fill="{PA_DRESS}"/>'
    g += '<path d="M-42 -170 L42 -170 L60 -88 L36 -90Z" fill="#000" opacity=".16"/>'
    g += (f'<g id="{i}-body"><path d="M-34 -250 Q0 -266 34 -250 L40 -164 L34 -148 L26 -162 L16 -146 L6 -162 L-4 -146 L-14 -162 L-24 -146 L-34 -162 L-40 -164Z" fill="{PA_RAG}"/>'
          '<path d="M-20 -230 Q-6 -200 -12 -170 M18 -236 Q8 -200 14 -166" stroke="#5a1a1a" stroke-width="8" fill="none" opacity=".45" stroke-linecap="round"/></g>')
    for sx in (-1, 1):
        nm = "aL" if sx < 0 else "aR"
        g += (f'<g transform="translate({sx*36},-246)"><g id="{i}-{nm}"><path d="M0 0 Q{sx*4} 62 {sx*2} 118" stroke="{PA_SKIN}" stroke-width="17" fill="none" stroke-linecap="round"/>'
              f'<path d="M{sx*3} 6 Q{sx*8} 62 {sx*5} 118" stroke="#000" stroke-opacity=".14" stroke-width="6" fill="none"/>'
              f'<g transform="translate({sx*2},118) scale(.8)">{hand_claw(PA_SKIN, PA_DK, 30)}</g></g></g>')
    g += f'<g transform="translate(0,-270)">{pat_head(p, i, eyes and not tint, open_)}</g></g>'      # cierra cabeza + grupo del tinte
    if tint and eyes: g += f'<g transform="translate(0,-270)"><g id="{i}-eyes">{pat_eyes(p)}</g></g>'   # ojos fuera del tinte: siguen brillando en la silueta
    return g + '</g></g>'      # cierra {i} y {i}-pos

def patasola_bella(i, p, x, y, s=1.0, flip=1, tint=None, state="calm", face="front", hat=False, **kw):
    """La Patasola en su forma hermosa (mujer de pelo largo y vestido vino). Mismo rig que person(): -aL -aR -head -eyes -body"""
    return person(i, p, x, y, s, "woman", face, state, hat=hat, skin="#e3bfa5", hair="#07080d", shirt="#f4ebdc", skirt="#a82a43",
                  hairstyle="long", flower="#f2c14e", flip=flip, tint=tint, **kw)

def footprint(x, y, s=1.0, rot=0, col="#2b1d14", hl="#7a5f40"):
    """huella de un pie descalzo (derecho); origen en el centro"""
    toes = ((-14, -52, 6.6), (-5, -58, 6), (4, -58, 5.4), (12, -54, 5), (18, -46, 4.4))
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">'
    g += f'<path d="M0 -46 C-14 -48 -22 -34 -20 -16 C-18 4 -14 22 -10 36 C-6 52 8 52 12 36 C16 22 20 6 20 -14 C22 -34 12 -46 0 -46Z" fill="{hl}" opacity=".55" transform="translate(2,3)"/>'
    g += f'<path d="M0 -46 C-14 -48 -22 -34 -20 -16 C-18 4 -14 22 -10 36 C-6 52 8 52 12 36 C16 22 20 6 20 -14 C22 -34 12 -46 0 -46Z" fill="{col}"/>'
    g += "".join(f'<circle cx="{tx}" cy="{ty}" r="{tr}" fill="{col}"/><circle cx="{tx+1.6}" cy="{ty+1.8}" r="{tr*.55:.1f}" fill="{hl}" opacity=".35"/>' for tx, ty, tr in toes)
    return g + '</g>'

def guadual(p, xs, y, seed, hmin=520, hmax=980, col="#071a17", rim="#1d4a3c", cls="gua", w=(16, 28)):
    """guaduas (bambú gigante del Eje Cafetero): tallos con nudos y hojas arriba; cada tallo = .{p}-{cls}"""
    r = R(seed); out = []
    for x in xs:
        h = r.uniform(hmin, hmax); lean = r.uniform(-60, 60); ww = r.uniform(*w)
        cx, cy = x + lean * .25, y - h * .5; tx, ty = x + lean, y - h
        d = f"M{x:.0f} {y} Q{cx:.0f} {cy:.0f} {tx:.0f} {ty:.0f}"
        g = (f'<g class="{p}-{cls}"><path d="{d}" stroke="{col}" stroke-width="{ww:.0f}" fill="none" stroke-linecap="round"/>'
             f'<path d="{d}" stroke="{rim}" stroke-width="{ww*.22:.1f}" fill="none" transform="translate({-ww*.28:.1f},0)" opacity=".7"/>')
        n = max(2, int(h / 88))
        for k in range(1, n):
            t = k / n; bx = (1-t)**2*x + 2*(1-t)*t*cx + t*t*tx; by = (1-t)**2*y + 2*(1-t)*t*cy + t*t*ty
            g += f'<path d="M{bx-ww*.62:.1f} {by:.1f} L{bx+ww*.62:.1f} {by-4:.1f}" stroke="{rim}" stroke-width="3.2" stroke-linecap="round" opacity=".75"/>'
        for k in range(5):
            a = r.uniform(-1.3, 1.3); ln = r.uniform(70, 140)
            g += f'<path d="M{tx:.0f} {ty + k*34:.0f} q{math.sin(a)*ln*.6:.0f} {-ln*.28:.0f} {math.sin(a)*ln:.0f} {ln*.22:.0f}" stroke="{col}" stroke-width="7" fill="none" stroke-linecap="round"/>'
        out.append(g + '</g>')
    return "".join(out)

def palma_cera(p, x, y, s=1.0, col="#091821", rim="#2a4a63", cls="palma", h=760):
    """palma de cera del Quindío: tronco altísimo y delgado con anillos, copa de frondas arqueadas hacia arriba"""
    hh = h * s; top = y - hh
    g = f'<g class="{p}-{cls}"><path d="M{x-7*s:.0f} {y} Q{x+10*s:.0f} {y-hh*.5:.0f} {x:.0f} {top:.0f}" stroke="{col}" stroke-width="{15*s:.1f}" fill="none"/>'
    g += f'<path d="M{x-10*s:.0f} {y} Q{x+7*s:.0f} {y-hh*.5:.0f} {x-3*s:.0f} {top:.0f}" stroke="{rim}" stroke-width="{3*s:.1f}" fill="none" opacity=".6"/>'
    for k in range(1, int(hh / 52)):
        t = k * 52 / hh; yy = y - hh * t; xx = x + 4 * s * math.sin(t * 3.0)
        g += f'<path d="M{xx-8*s:.1f} {yy:.1f} L{xx+8*s:.1f} {yy-3:.1f}" stroke="{rim}" stroke-width="{2.6*s:.1f}" opacity=".55"/>'
    for a in range(-5, 6):
        ang = a * .3; ex = x + math.sin(ang) * 270 * s; ey = top + abs(a) * 20 * s - 10 * s
        g += f'<path d="M{x:.0f} {top:.0f} Q{x + math.sin(ang)*150*s:.0f} {top - (120 - abs(a)*8)*s:.0f} {ex:.0f} {ey:.0f}" stroke="{col}" stroke-width="{9*s:.1f}" fill="none" stroke-linecap="round"/>'
    g += f'<ellipse cx="{x:.0f}" cy="{top+10*s:.0f}" rx="{10*s:.1f}" ry="{24*s:.1f}" fill="{col}"/>'
    return g + '</g>'

def machete(x, y, s=1.0, rot=0, col="#9fb1c6"):
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><path d="M-6 0 L-6 -170 Q10 -214 32 -206 L14 0Z" fill="{col}"/><path d="M-6 -170 Q10 -214 32 -206 Q14 -196 4 -170Z" fill="#fff" opacity=".55"/>'
            f'<rect x="-10" y="0" width="28" height="64" rx="6" fill="#4a3320"/><rect x="-12" y="-4" width="32" height="9" fill="#2a1e14"/></g>')


# ====================================================================== EL SOMBRERÓN (episodio 4)
# Siluetas casi negras con borde de luz azul (SB_RIM) para que se lean sobre el cielo nocturno. Rigs como en person():
# <g id=-pos transform=…><g id=…>…</g></g>. Todo mira a +x salvo que se pase flip=-1.
SB_COL, SB_RIM, SB_BAND = "#06080e", "#2f4468", "#161c2e"

def sombrero(i, p, x, y, s=1.0, flip=1, tint=None, col=SB_COL, rim=SB_RIM, band=SB_BAND, w=214):
    """El sombrero enorme del Sombrerón. Origen = centro del ala. ids: {i}-pos > {i}. Ala rx=w, copa de ~190 px."""
    k = w / 214
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"><g id="{i}"><g{_tn(p, tint)}><g transform="scale({k:.3f})">'
    g += f'<ellipse cx="0" cy="6" rx="214" ry="40" fill="{col}"/>'
    g += f'<path d="M-118 0 C-126 -120 -92 -178 -40 -190 Q0 -198 40 -190 C92 -178 126 -120 118 0Z" fill="{col}"/>'
    g += f'<path d="M-117 -6 Q0 24 117 -6 L114 -36 Q0 -8 -114 -36Z" fill="{band}"/>'
    g += f'<path d="M-117 -36 Q0 -8 114 -36" stroke="{rim}" stroke-width="3" fill="none" opacity=".55"/>'
    g += f'<path d="M-92 -150 Q-60 -184 -10 -190 Q30 -192 62 -184" stroke="{rim}" stroke-width="5" fill="none" stroke-linecap="round" opacity=".75"/>'
    g += f'<path d="M-208 14 Q-190 40 -100 42 Q0 46 100 42 Q190 40 208 14" stroke="{rim}" stroke-width="4" fill="none" opacity=".55"/>'
    g += f'<path d="M-212 2 Q-140 -26 -118 -2" stroke="{rim}" stroke-width="4" fill="none" opacity=".6"/><path d="M212 2 Q140 -26 118 -2" stroke="{rim}" stroke-width="4" fill="none" opacity=".45"/>'
    return g + '</g></g></g></g>'

def sombrero_bajo(i, p, x, y, s=1.0, w=214, rim=SB_RIM):
    """El sombrero visto desde abajo/delante: un óvalo de vacío negro con el ala como aro. Para el momento en que 'te cubre entero'."""
    k = w / 214
    return (f'<g id="{i}-pos" transform="translate({x},{y}) scale({s})"><g id="{i}"><g transform="scale({k:.3f})">'
            f'<ellipse cx="0" cy="0" rx="214" ry="120" fill="#010207"/><ellipse cx="0" cy="0" rx="214" ry="120" fill="none" stroke="{rim}" stroke-width="7" opacity=".6"/>'
            f'<ellipse cx="0" cy="-6" rx="150" ry="78" fill="none" stroke="{rim}" stroke-width="3" opacity=".25"/><ellipse cx="0" cy="-10" rx="86" ry="44" fill="none" stroke="{rim}" stroke-width="2.4" opacity=".18"/>'
            f'</g></g></g>')

def _leg(i, nm, px, py, col, hoof="#010207", L=200):
    return (f'<g transform="translate({px},{py})"><g id="{i}-{nm}"><path d="M-19 0 L19 0 L14 {L*.46:.0f} L10.5 {L-18} L-10.5 {L-18} L-14 {L*.46:.0f}Z" fill="{col}"/>'
            f'<path d="M-10.5 {L-20} L10.5 {L-20} L16 {L+2} L-15 {L+2}Z" fill="{hoof}"/><path d="M-13 {L-60} Q-2 {L-52} 12 {L-60}" stroke="{SB_RIM}" stroke-width="2.6" fill="none" opacity=".4"/></g></g>')

def caballo(i, p, x, y, s=1.0, flip=1, tint=None, col=SB_COL, rim=SB_RIM, rider=False, hat_w=190, eye="#dfe9ff", hat=True, extra=""):
    """Caballo negro de perfil mirando a +x. Pies en y=0. ids: {i}-pos > {i} > {i}-bob (cuerpo+jinete); patas {i}-lf1 {i}-lf2 {i}-lb1 {i}-lb2
    (pivotan en la cadera/hombro); {i}-tail {i}-mane {i}-head {i}-cape {i}-hat (si rider=True)."""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"><g id="{i}"><g{_tn(p, tint)}>'
    g += '<ellipse cx="0" cy="6" rx="190" ry="15" fill="#000" opacity=".34"/>'
    far = "#0a0d17"
    g += _leg(i, "lf2", 62, -200, far) + _leg(i, "lb2", -66, -204, far)
    g += f'<g id="{i}-bob"><g transform="translate(0,-26)">'
    # cola
    g += (f'<g transform="translate(-146,-244)"><g id="{i}-tail"><path d="M0 0 C-58 6 -92 52 -84 138 C-80 176 -104 192 -108 150 C-120 70 -76 18 0 -18Z" fill="{col}"/>'
          f'<path d="M-8 -4 C-56 10 -78 56 -72 120" stroke="{rim}" stroke-width="3.4" fill="none" opacity=".55"/><path d="M-30 20 C-70 50 -84 100 -92 150" stroke="{rim}" stroke-width="2.6" fill="none" opacity=".35"/></g></g>')
    # cuerpo (pecho alto, vientre recogido hacia las ancas)
    g += (f'<path d="M-152 -262 C-120 -296 -46 -294 8 -290 C70 -294 134 -300 164 -276 C192 -250 190 -208 158 -184 C122 -160 80 -154 40 -158 L-40 -164 C-92 -160 -146 -170 -164 -202 C-176 -228 -168 -246 -152 -262Z" fill="{col}"/>'
          f'<path d="M-150 -262 Q-40 -300 40 -290 Q110 -294 152 -272" stroke="{rim}" stroke-width="4.4" fill="none" stroke-linecap="round" opacity=".8"/>'
          f'<path d="M-170 -222 Q-178 -186 -146 -166" stroke="{rim}" stroke-width="3.4" fill="none" opacity=".5"/><path d="M-60 -156 Q0 -148 70 -158" stroke="{rim}" stroke-width="2.6" fill="none" opacity=".35"/>')
    # cuello + crines + cabeza
    g += (f'<path d="M92 -292 C116 -350 146 -404 172 -458 L242 -440 C232 -386 218 -330 200 -256 C172 -232 128 -236 92 -262Z" fill="{col}"/>'
          f'<g id="{i}-mane"><path d="M82 -288 C104 -318 132 -368 150 -420 L166 -472 L182 -460 L176 -442 L192 -446 L184 -424 L200 -424 C178 -366 152 -322 124 -274Z" fill="{col}"/>'
          f'<path d="M92 -296 C116 -328 140 -372 156 -424 M114 -280 C138 -312 160 -350 176 -400" stroke="{rim}" stroke-width="3" fill="none" opacity=".6"/></g>'
          f'<g transform="translate(222,-448) rotate(34) scale(.92)"><g id="{i}-head"><path d="M-30 -22 C8 -36 62 -28 104 30 C118 52 116 76 98 82 C72 90 40 62 8 32 C-10 20 -26 6 -30 -22Z" fill="{col}"/>'
          f'<path d="M-18 -26 L-30 -74 L8 -38Z" fill="{col}"/><path d="M-6 -32 L-12 -60" stroke="{rim}" stroke-width="2.6" opacity=".6"/>'
          f'<path d="M-22 -28 C14 -42 62 -32 100 24" stroke="{rim}" stroke-width="3.4" fill="none" opacity=".7"/>'
          f'<ellipse cx="22" cy="-4" rx="9" ry="6" fill="{eye}"/><circle cx="24" cy="-4" r="3.4" fill="#05060a"/><circle cx="25.4" cy="-5.4" r="1.2" fill="#fff"/>'
          f'<ellipse cx="98" cy="62" rx="5" ry="7" fill="#1a0a0a" opacity=".9"/><path d="M60 54 Q80 70 100 74" stroke="#000" stroke-width="2.4" fill="none" opacity=".7"/></g></g>')
    if rider:
        g += (f'<path d="M-44 -272 Q4 -296 56 -268 L46 -232 Q4 -244 -38 -232Z" fill="{SB_BAND}"/>'
              # torso con capa
              f'<g id="{i}-cape"><path d="M18 -434 C-56 -448 -146 -410 -204 -334 L-168 -326 L-190 -290 L-138 -300 L-130 -262 L-96 -296 C-52 -322 -8 -312 14 -278Z" fill="{col}"/>'
              f'<path d="M6 -430 C-60 -438 -132 -404 -184 -340" stroke="{rim}" stroke-width="3.4" fill="none" opacity=".55"/></g>'
              f'<path d="M-30 -282 C-48 -362 -22 -426 14 -438 C52 -428 66 -362 56 -282Z" fill="{col}"/>'
              f'<path d="M12 -438 C48 -428 62 -366 54 -300" stroke="{rim}" stroke-width="3.2" fill="none" opacity=".6"/>'
              f'<path d="M30 -418 C62 -396 92 -372 112 -344" stroke="{col}" stroke-width="26" fill="none" stroke-linecap="round"/><circle cx="116" cy="-340" r="14" fill="{col}"/>'
              f'<path d="M122 -344 Q160 -352 190 -392" stroke="#2a3248" stroke-width="3" fill="none" opacity=".8"/>'
              f'<path d="M-4 -284 Q30 -232 44 -186 L66 -178 L68 -158 L28 -160 L16 -202 Q-8 -240 -26 -272Z" fill="{col}"/>'
              f'<path d="M30 -226 Q44 -200 52 -186" stroke="{rim}" stroke-width="2.6" fill="none" opacity=".5"/>'
              f'<circle cx="14" cy="-452" r="30" fill="#010205"/>'
              + (f'<g id="{i}-hat"><g transform="translate(14,-494)"><g id="{i}-hatin">{sombrero(f"{i}-h", p, 0, 0, hat_w/214, 1, None, col, rim)}</g></g></g>' if hat else ''))
    g += extra + '</g></g>'     # bob (extra = jinete llanero, silla vacía…, en coordenadas del caballo)
    g += _leg(i, "lf1", 100, -198, col) + _leg(i, "lb1", -104, -202, col)
    return g + '</g></g></g>'

def jinete(i, p, x, y, s=1.0, flip=1, tint=None, hat_w=190, hat=True):
    """El Sombrerón a caballo (caballo negro + jinete encapado con sombrero enorme que le tapa la cara)."""
    return caballo(i, p, x, y, s, flip, tint, rider=True, hat_w=hat_w, hat=hat)

def chain_links(P0, P1, P2, n=16, rx=9, ry=5, col="#aeb9cf", sw=3, hl="#e6edf9"):
    """eslabones de cadena siguiendo una curva de Bézier cuadrática P0-P1-P2 (puntos (x,y))."""
    out = []
    for k in range(n):
        t = k / max(1, n - 1)
        x = (1-t)**2*P0[0] + 2*(1-t)*t*P1[0] + t*t*P2[0]; y = (1-t)**2*P0[1] + 2*(1-t)*t*P1[1] + t*t*P2[1]
        dx = 2*(1-t)*(P1[0]-P0[0]) + 2*t*(P2[0]-P1[0]); dy = 2*(1-t)*(P1[1]-P0[1]) + 2*t*(P2[1]-P1[1])
        a = math.degrees(math.atan2(dy, dx))
        if k % 2: out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx*.55:.1f}" ry="{ry*1.25:.1f}" fill="none" stroke="{col}" stroke-width="{sw}" transform="rotate({a:.0f} {x:.1f} {y:.1f})"/>')
        else: out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{col}" stroke-width="{sw}" transform="rotate({a:.0f} {x:.1f} {y:.1f})"/>'
                         f'<path d="M{x-rx*.5:.1f} {y-ry*.7:.1f} l{rx:.1f} 0" stroke="{hl}" stroke-width="{sw*.5:.1f}" opacity=".5" transform="rotate({a:.0f} {x:.1f} {y:.1f})"/>')
    return "".join(out)

def perro_negro(i, p, x, y, s=1.0, flip=1, tint=None, chain=True):
    """Perro negro de ojos pálidos que arrastra una cadena (rig de dog(): {i}-tail {i}-head {i}-lf {i}-lb; cadena {i}-chain)."""
    g = dog(i, p, x, y, s, flip, col="#0b0e17", dk="#05070c", belly="#161c2c", tint=tint)
    g = g.replace('<circle cx="10" cy="-8" r="5" fill="#1a1410"/><circle cx="11.5" cy="-9.5" r="1.6" fill="#fff"/>',
                  '<circle cx="10" cy="-8" r="9" fill="#ffd86a" opacity=".35"/><circle cx="10" cy="-8" r="5.4" fill="#ffe9a0"/><circle cx="11" cy="-8.4" r="2.2" fill="#2a1500"/>')
    g = g.replace('<ellipse cx="0" cy="-64" rx="66" ry="34" fill="#0b0e17"/>', '<ellipse cx="0" cy="-64" rx="66" ry="34" fill="#0b0e17"/><path d="M-56 -86 Q0 -104 60 -84" stroke="#33466a" stroke-width="3" fill="none" opacity=".7"/>')
    if chain:
        ch = f'<g id="{i}-chain">' + chain_links((54, -74), (-70, -10), (-250, -8), 15, 8, 4.6) + '</g>'
        g = g.replace(f'<g id="{i}-body">', ch + f'<g id="{i}-body">', 1)
    return g

def huella_casco(x, y, s=1.0, rot=0, col="#150f0a", hl="#7a6248"):
    """huella de herradura (una U con clavos) en el barro"""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">'
    g += f'<path d="M-24 22 C-34 -8 -26 -38 0 -40 C26 -38 34 -8 24 22" stroke="{hl}" stroke-width="12" fill="none" stroke-linecap="round" opacity=".5" transform="translate(2,3)"/>'
    g += f'<path d="M-24 22 C-34 -8 -26 -38 0 -40 C26 -38 34 -8 24 22" stroke="{col}" stroke-width="11" fill="none" stroke-linecap="round"/>'
    g += "".join(f'<circle cx="{cx}" cy="{cy}" r="2.2" fill="{hl}" opacity=".5"/>' for cx, cy in ((-26, -6), (-18, -28), (0, -38), (18, -28), (26, -6)))
    return g + '</g>'

def huella_perro(x, y, s=1.0, rot=0, col="#150f0a", hl="#7a6248"):
    """huella de pata de perro (almohadilla + 4 dedos)"""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">'
    for off, c, o in ((3, hl, .5), (0, col, 1)):
        g += f'<g transform="translate({off*.7},{off})" opacity="{o}"><ellipse cx="0" cy="10" rx="17" ry="14" fill="{c}"/>' + "".join(f'<ellipse cx="{tx}" cy="{ty}" rx="6.4" ry="8.4" fill="{c}"/>' for tx, ty in ((-18, -10), (-6, -22), (7, -22), (19, -10))) + '</g>'
    return g + '</g>'

def empedrado(p, y0, y1, seed=5, cols=("#161d2f", "#1d2740", "#101626"), hl="#3a4c74", x0=-40, x1=1120, base="#0c111d", rows=11, k0=40):
    """calle empedrada de frente (adoquines que crecen hacia abajo): una banda entre y0 e y1"""
    r = R(seed); out = [f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="{base}"/>']
    for rw in range(rows):
        t0, t1 = rw / rows, (rw + 1) / rows
        ya = y0 + (y1 - y0) * t0 ** 1.6; yb = y0 + (y1 - y0) * t1 ** 1.6
        h = max(5, (yb - ya) * .9); w = h * 2.1 + 14; xs = x0 - r.uniform(0, w)
        while xs < x1:
            ww = w * r.uniform(.8, 1.15)
            out.append(f'<ellipse cx="{xs+ww/2:.0f}" cy="{(ya+yb)/2:.0f}" rx="{ww/2*.93:.0f}" ry="{h/2:.0f}" fill="{r.choice(cols)}"/>'
                       f'<path d="M{xs+ww*.2:.0f} {ya+h*.18:.0f} Q{xs+ww*.5:.0f} {ya-h*.04:.0f} {xs+ww*.8:.0f} {ya+h*.2:.0f}" stroke="{hl}" stroke-width="{max(1.6,h*.07):.1f}" fill="none" opacity=".35" stroke-linecap="round"/>')
            xs += ww
    return f'<g class="{p}-cob">{"".join(out)}</g>'

def calle_fuga(p, vx=540, vy=860, F=640, cam=1.7, half=2.7, zfar=30, seed=2, lit=(), walls=("#161d30", "#1d2640", "#131a2b"), cob=("#161d2f", "#1d2740", "#101626"),
               light="#ffd27a", roof="#2a1d22", glowc="#ffb347", base="#0c111d", edge="#34466e", win="#0a0f1c"):
    """Calle en perspectiva de un punto de fuga (casas coloniales a ambos lados, adoquines, ventanas y puertas).
    Proyección: sx=vx+F*X/Z, sy=vy+F*(cam-Y)/Z. Devuelve (svg, proy) con proy(Z,X)->(sx,sy,escala_persona)."""
    r = R(seed)
    pr = lambda X, Y, Z: (vx + F * X / Z, vy + F * (cam - Y) / Z)
    def quad(pts, fill, extra=""): return f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}Z" fill="{fill}" {extra}/>'
    out = [f'<rect x="-40" y="{vy-4}" width="1160" height="{1960-vy+4}" fill="{base}"/>']
    # adoquines (filas en profundidad)
    Z = 1.0; rowk = 0
    while Z < zfar * .8:
        dz = Z * .13; za, zb = Z, Z + dz
        ya = vy + F * cam / zb; yb = vy + F * cam / za; h = (yb - ya) * .88
        wst = .34; n = int(2 * half / wst) + 3
        for k in range(n):
            X = -half - .2 + k * wst + (wst / 2 if rowk % 2 else 0) + r.uniform(-.02, .02)
            sx = vx + F * X / ((za + zb) / 2); wpx = F * wst / ((za + zb) / 2) * .94
            if sx + wpx < -40 or sx - wpx > 1120: continue
            out.append(f'<ellipse cx="{sx:.0f}" cy="{(ya+yb)/2:.0f}" rx="{wpx/2:.1f}" ry="{max(1.4,h/2):.1f}" fill="{r.choice(cob)}"/>')
        Z = zb; rowk += 1
    # casas a ambos lados: tramos de ~3.4 unidades de fondo
    zs = 2.9; hk = 0
    segs = []
    while zs < zfar:
        segs.append(zs); zs += 3.4 * (1 + zs * .012)
    for side in (-1, 1):
        X = side * half
        for k in range(len(segs) - 1, -1, -1):          # de lejos a cerca
            za, zb = segs[k], segs[k + 1] if k + 1 < len(segs) else zfar
            hgt = 5.2 + r.uniform(-.4, .7) + (.8 if (k + (side > 0)) % 3 == 0 else 0)
            wc = walls[(k + (side > 0)) % len(walls)]
            p0, p1, p2, p3 = pr(X, 0, za), pr(X, 0, zb), pr(X, hgt, zb), pr(X, hgt, za)
            out.append(quad([p0, p1, p2, p3], wc))
            # alero / techo de teja
            out.append(quad([pr(X, hgt, za), pr(X, hgt, zb), pr(X + side * -.05, hgt + .5, zb), pr(X, hgt + .5, za)], roof))
            # ventanas (2) y puerta
            islit = (k, side) in lit
            for wz in (.28, .62):
                zA, zB = za + (zb - za) * (wz - .09), za + (zb - za) * (wz + .09)
                Y0, Y1 = 2.4, 3.9
                wp = [pr(X, Y0, zA), pr(X, Y0, zB), pr(X, Y1, zB), pr(X, Y1, zA)]
                out.append(quad(wp, light if islit else win, f'opacity="{.95 if islit else .9}"'))
                if islit: out.append(quad(wp, glowc, f'opacity=".35" filter="url(#{p}-glow)"'))
                out.append(f'<path d="M{wp[0][0]:.1f} {wp[0][1]:.1f} L{wp[1][0]:.1f} {wp[1][1]:.1f} L{wp[2][0]:.1f} {wp[2][1]:.1f} L{wp[3][0]:.1f} {wp[3][1]:.1f}Z" fill="none" stroke="#3a2a22" stroke-width="{max(1.2, 6*3/zA):.1f}"/>')
            zA, zB = za + (zb - za) * .42, za + (zb - za) * .56
            out.append(quad([pr(X, 0, zA), pr(X, 0, zB), pr(X, 2.5, zB), pr(X, 2.5, zA)], "#2a1c16"))
            # arista vertical (borde de la casa)
            out.append(f'<path d="M{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f}" stroke="{edge}" stroke-width="{max(1, 8/zb):.1f}" opacity=".5"/>')
    def proy(Zd, Xd=0.0):
        sx, sy = vx + F * Xd / Zd, vy + F * cam / Zd
        return sx, sy, F * 1.7 / Zd / 340.0
    return "".join(out), proy

def cantina(p, x, y, s=1.0, lit=True, wall="#5a3a24", roof="#3a1a1a", text="CANTINA"):
    """fachada de cantina de pueblo (dos plantas, balcón, letrero, puerta abierta con luz). Origen = centro del suelo."""
    o = f'<g class="{p}-cantina" transform="translate({x},{y}) scale({s})">'
    o += '<ellipse cx="0" cy="6" rx="270" ry="16" fill="#000" opacity=".3"/>'
    o += f'<rect x="-250" y="-330" width="500" height="330" fill="{wall}"/><rect x="-250" y="-40" width="500" height="40" fill="#2a1a10"/>'
    o += f'<path d="M-282 -330 L0 -450 L282 -330Z" fill="{roof}"/>' + "".join(f'<path d="M{k*52} -330 L{k*26} -446" stroke="#000" stroke-opacity=".2" stroke-width="3"/>' for k in range(-5, 6))
    o += '<path d="M-282 -330 L0 -450 L0 -430 L-262 -326Z" fill="#fff" opacity=".07"/>'
    win = "#ffd27a" if lit else "#1a2236"
    for wx in (-190, 120):
        o += f'<rect x="{wx}" y="-290" width="70" height="92" fill="#2a1a10"/><rect x="{wx+6}" y="-284" width="58" height="80" fill="{win}"/><path d="M{wx+35} -284 L{wx+35} -204 M{wx+6} -244 L{wx+64} -244" stroke="#2a1a10" stroke-width="4"/>'
        if lit: o += f'<rect x="{wx+6}" y="-284" width="58" height="80" fill="#ffd27a" opacity=".5" filter="url(#{p}-glow)"/>'
    o += f'<rect x="-260" y="-186" width="520" height="12" fill="#2a1a10"/>' + "".join(f'<rect x="{k*26-3}" y="-174" width="6" height="40" fill="#2a1a10"/>' for k in range(-9, 10))
    if lit:
        o += f'<path d="M-52 0 L-52 -112 Q0 -126 52 -112 L52 0Z" fill="#ffd27a"/><rect x="-52" y="-112" width="104" height="112" fill="#ffb347" opacity=".55" filter="url(#{p}-glow)"/>'
        o += '<path d="M-52 0 L-86 0 L-86 -108 L-52 -112Z M52 0 L86 0 L86 -108 L52 -112Z" fill="#3a2414"/>'
    else:
        o += '<path d="M-52 0 L-52 -112 Q0 -126 52 -112 L52 0Z" fill="#241610"/><path d="M0 -118 L0 0" stroke="#000" stroke-opacity=".4" stroke-width="3"/><circle cx="-12" cy="-52" r="4" fill="#c9a24a"/><circle cx="12" cy="-52" r="4" fill="#c9a24a"/>'
    sg = ''
    sg += f'<rect x="-150" y="-134" width="300" height="70" rx="6" fill="#2a1a10"/><rect x="-142" y="-128" width="284" height="58" rx="4" fill="#7a2a1c"/>'
    sg += f'<text x="0" y="-84" text-anchor="middle" font-family="Oswald, sans-serif" font-weight="700" font-size="46" letter-spacing="6" fill="#f2d9a0">{text}</text>'
    sg += f'<path d="M-112 -66 L-112 -50 M112 -66 L112 -50" stroke="#2a1a10" stroke-width="4"/>'
    o += sg
    return o + '</g>'

def botella(x, y, s=1.0, rot=0, col="#2c5a3a", label="#e8d6a0"):
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><path d="M-14 0 L-14 -70 Q-14 -92 -6 -104 L-6 -134 L6 -134 L6 -104 Q14 -92 14 -70 L14 0Z" fill="{col}"/>'
            f'<rect x="-14" y="-62" width="28" height="30" fill="{label}"/><path d="M-9 -128 L-9 -62" stroke="#fff" stroke-width="3" opacity=".35"/><rect x="-6" y="-140" width="12" height="9" rx="2" fill="#6a4a2a"/></g>')

def vaso(x, y, s=1.0, col="#e8c27a"):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-16 -50 L16 -50 L12 0 L-12 0Z" fill="#cfe3ff" opacity=".28"/><path d="M-14 -34 L14 -34 L12 0 L-12 0Z" fill="{col}" opacity=".9"/>'
            f'<path d="M-12 -46 L-10 -4" stroke="#fff" stroke-width="2.4" opacity=".5"/></g>')

def dado(x, y, s=1.0, rot=0, face=5):
    pts = {1: [(0, 0)], 2: [(-6, -6), (6, 6)], 3: [(-6, -6), (0, 0), (6, 6)], 4: [(-6, -6), (6, -6), (-6, 6), (6, 6)], 5: [(-6, -6), (6, -6), (0, 0), (-6, 6), (6, 6)], 6: [(-6, -7), (6, -7), (-6, 0), (6, 0), (-6, 7), (6, 7)]}[face]
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><rect x="-17" y="-17" width="34" height="34" rx="6" fill="#f3ead2"/><rect x="-17" y="-17" width="34" height="34" rx="6" fill="none" stroke="#9a8a62" stroke-width="2"/>'
            + "".join(f'<circle cx="{a}" cy="{b}" r="3.2" fill="#1a1410"/>' for a, b in pts) + '</g>')

def mesa(x, y, s=1.0, w=360, col="#4a2e1c", top="#6a4426"):
    """mesa de cantina vista de frente (tablero y patas); origen = centro del borde delantero del tablero"""
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="{-w/2+12}" y="10" width="16" height="150" fill="{col}"/><rect x="{w/2-28}" y="10" width="16" height="150" fill="{col}"/>'
            f'<path d="M{-w/2-14} 10 L{w/2+14} 10 L{w/2-6} -22 L{-w/2+6} -22Z" fill="{top}"/><rect x="{-w/2-14}" y="10" width="{w+28}" height="14" fill="{col}"/>'
            f'<path d="M{-w/2+10} -18 L{w/2-10} -18" stroke="#fff" stroke-opacity=".12" stroke-width="3"/></g>')

def cadena_suelo(p, x0, y0, x1, y1, n=14, rx=22, ry=12, sw=7, sag=26, col="#aeb9cf"):
    """cadena grande arrastrada en un primer plano (se ve de cerca)"""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + sag
    return f'<g class="{p}-chain">' + chain_links((x0, y0), (mx, my), (x1, y1), n, rx, ry, col, sw) + '</g>'

def pelo_blanco_hint(): return "#f1f1f1"


# ====================================================================== LA MADREMONTE (episodio 5)
# Bosque nublado de noche: verdes muy oscuros con borde de luz de musgo (MM_RIM) y ojos amarillo-verdosos que brillan.
MM_COL, MM_MOSS, MM_MOSS2, MM_RIM, MM_BARK, MM_EYE = "#06100a", "#235530", "#3a7840", "#5f9c58", "#2a1d14", "#e9ff7c"
MM_FACE = "#0c2216"

def bez(p0, p1, p2, p3, t):
    """punto de una curva cúbica en t (para pegar hojas sobre bejucos/ramas)"""
    u = 1 - t
    return (u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0], u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1])
TINT["bosque"] = "0.66 0 0 0 0.0  0 0.76 0 0 0.02  0 0 0.68 0 0.03  0 0 0 1 0"   # más cálido que antes: la piel ya no sale verde lima
PAL["bosque"] = dict(sky=("#020604", "#071810", "#12301f"), ground="#050c08", tint="bosque")
PAL["tormenta"] = dict(sky=("#01030a", "#071225", "#16294a"), ground="#04070c", tint="night")

def hoja(x, y, L=44, rot=0, col=MM_MOSS2, w=.38):
    return f'<path d="M0 0 Q{L*w:.1f} {-L*.5:.1f} 0 {-L:.1f} Q{-L*w:.1f} {-L*.5:.1f} 0 0Z" fill="{col}" transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f})"/>'

def clump(x, y, r, c1=MM_MOSS, c2=MM_MOSS2, seed=0):
    """matojo de musgo: 5 bolitas + luces"""
    rr = R(seed + int(x) * 7 + int(y)); o = ""
    for k in range(5):
        a = k * 1.26 + rr.uniform(0, .6); d = r * rr.uniform(.2, .7); cr = r * rr.uniform(.45, .8)
        o += f'<circle cx="{x + math.cos(a)*d:.1f}" cy="{y + math.sin(a)*d*.7:.1f}" r="{cr:.1f}" fill="{c1}"/>'
    o += f'<circle cx="{x - r*.2:.1f}" cy="{y - r*.28:.1f}" r="{r*.45:.1f}" fill="{c2}" opacity=".85"/><circle cx="{x + r*.25:.1f}" cy="{y - r*.1:.1f}" r="{r*.22:.1f}" fill="{c2}" opacity=".6"/>'
    return o

def tronco(x, ytop, ybot, w, col="#0a1a12", rim="#2d5a3a", seed=1, moss=True, cls=None, lean=0, grietas=True, mc=None, mdens=1.0):
    """tronco grueso con raíces que se abren abajo, borde de luz a la izquierda, musgo y grietas"""
    r = R(seed); wt = w * .62; h = ybot - ytop
    d = (f"M{x - w*.82:.0f} {ybot + 14} Q{x - w*.52:.0f} {ybot - 26} {x - w*.46:.0f} {ybot - 96} C{x - w*.44 + lean*.3:.0f} {ybot - h*.4:.0f} {x - wt/2 + lean*.8:.0f} {ytop + h*.38:.0f} {x - wt/2 + lean:.0f} {ytop} "
         f"L{x + wt/2 + lean:.0f} {ytop} C{x + wt/2 + lean*.8:.0f} {ytop + h*.38:.0f} {x + w*.44 + lean*.3:.0f} {ybot - h*.4:.0f} {x + w*.46:.0f} {ybot - 96} Q{x + w*.52:.0f} {ybot - 26} {x + w*.82:.0f} {ybot + 14}Z")
    o = f'<g class="{cls}">' if cls else '<g>'
    o += f'<path d="{d}" fill="{col}"/>'
    rl = f"M{x - w*.46:.0f} {ybot - 96} C{x - w*.44 + lean*.3:.0f} {ybot - h*.4:.0f} {x - wt/2 + lean*.8:.0f} {ytop + h*.38:.0f} {x - wt/2 + lean:.0f} {ytop}"
    o += f'<path d="{rl}" stroke="{rim}" stroke-width="{max(3, w*.035):.1f}" fill="none" opacity=".7"/>'
    if grietas:
        for k in range(int(3 + w / 60)):
            gx = x + r.uniform(-.3, .3) * w; gy = ytop + r.uniform(.1, .8) * h; gl = r.uniform(.12, .3) * h
            o += f'<path d="M{gx:.0f} {gy:.0f} q{r.uniform(-9, 9):.0f} {gl*.4:.0f} {r.uniform(-6, 6):.0f} {gl:.0f}" stroke="#000" stroke-opacity=".35" stroke-width="{r.uniform(2.5, 5):.1f}" fill="none" stroke-linecap="round"/>'
    if moss:
        c1, c2 = mc or (MM_MOSS, MM_MOSS2)
        for k in range(int((3 + h / 220) * mdens)):
            my = ytop + r.uniform(.3, .97) * h; side = r.choice((-1, 1)); mx = x + side * r.uniform(.1, .34) * w * (1.2 - (my - ytop) / h * .3)
            o += clump(mx, my, r.uniform(.06, .13) * w + 8, c1, c2, seed + k)
    return o + '</g>'

def bejucos(p, xs, y0, seed, L=(240, 560), col="#0b2415", cls="vine", leaf=MM_MOSS2, w=(5, 9)):
    """bejucos colgantes: cada uno es .{p}-{cls} (se mecen con GSAP, origen = su arriba); hojas pegadas a la curva"""
    r = R(seed); out = ""
    for x in xs:
        ln = r.uniform(*L); sw = r.uniform(30, 70) * r.choice((-1, 1)); ww = r.uniform(*w)
        P = ((x, y0), (x + sw, y0 + ln * .3), (x - sw, y0 + ln * .65), (x + sw * .3, y0 + ln))
        g = f'<g class="{p}-{cls}"><path d="M{P[0][0]:.0f} {P[0][1]} C{P[1][0]:.0f} {P[1][1]:.0f} {P[2][0]:.0f} {P[2][1]:.0f} {P[3][0]:.0f} {P[3][1]:.0f}" stroke="{col}" stroke-width="{ww:.1f}" fill="none" stroke-linecap="round"/>'
        for k in range(int(ln / 90) + 1):
            lx, ly = bez(*P, min(.95, .22 + k * .2)); g += hoja(lx, ly, r.uniform(26, 44), r.choice((-70, 70, -40, 40)), leaf if k % 2 else MM_MOSS)
        out += g + '</g>'
    return out

def helechos(p, y, seed, n=14, col="#06150d", rim=MM_MOSS, x0=0, x1=1080, hmin=70, hmax=190, cls="fern"):
    """helechos del suelo del bosque"""
    r = R(seed); out = ""
    for k in range(n):
        x = r.uniform(x0, x1); h = r.uniform(hmin, hmax); g = f'<g class="{p}-{cls}">'
        for a in range(-3, 4):
            ang = a * .34; ex = x + math.sin(ang) * h * 1.1; ey = y - math.cos(ang) * h
            g += f'<path d="M{x:.0f} {y + 10} Q{x + math.sin(ang)*h*.45:.0f} {y - h*.8:.0f} {ex:.0f} {ey:.0f}" stroke="{col}" stroke-width="{h*.1:.1f}" fill="none" stroke-linecap="round"/>'
            if a % 2 == 0: g += f'<path d="M{x:.0f} {y + 10} Q{x + math.sin(ang)*h*.45:.0f} {y - h*.8:.0f} {ex:.0f} {ey:.0f}" stroke="{rim}" stroke-width="2" fill="none" opacity=".45"/>'
        out += g + '</g>'
    return out

def bosque(p, seed=3, pal="bosque", horizon=1280, moon_xy=None, stars_n=70, mist=True, dens=1.0):
    """bosque nublado en capas con parallax: .{p}-fz0 (lejos, niebla) .{p}-fz1 (medio) .{p}-fz2 (troncos del borde). Incluye cielo, suelo y helechos."""
    r = R(seed); c = PAL[pal]["sky"]
    s = defs(p, pal) + sky(p, pal) + stars(p, seed + 1, stars_n, 700)
    if moon_xy: s += moon(p, *moon_xy)
    s += f'<g class="{p}-fz0">' + "".join(tronco(r.uniform(-40, 1120), 120, horizon, r.uniform(34, 56), "#0f2a1e", "#3d6a52", seed + k, False, grietas=False) for k in range(int(16 * dens))) + '</g>'
    s += f'<rect y="{horizon - 160}" width="1080" height="260" fill="{c[2]}" opacity=".18" filter="url(#{p}-blur)"/>'
    s += f'<g class="{p}-fz1">' + "".join(tronco(r.uniform(-30, 1110), 60, horizon + 30, r.uniform(70, 110), "#07160e", "#2d6a3a", seed + 30 + k, True, mc=("#143a24", "#1f5232"), mdens=.6) for k in range(int(8 * dens))) + '</g>'
    s += f'<rect y="{horizon}" width="1080" height="{1940 - horizon}" fill="#040c07"/><path d="M-40 {horizon + 10} Q540 {horizon - 34} 1120 {horizon + 10} L1120 {horizon + 80} L-40 {horizon + 80}Z" fill="#071a0f"/>'
    s += helechos(p, horizon + 40, seed + 5, int(12 * dens), x0=-20, x1=1100)
    s += f'<g class="{p}-fz2">' + tronco(70, -40, horizon + 120, 220, "#050e08", "#3f7a48", seed + 60, True, mc=("#1a4a2a", "#2a6a3a"), mdens=.8) + tronco(1010, -40, horizon + 140, 250, "#050e08", "#3f7a48", seed + 61, True, mc=("#1a4a2a", "#2a6a3a"), mdens=.8) + '</g>'
    return s

# ---------------------------------------------------------------- la Madremonte
def mm_eyes(p, i, x, y, s=1.0, gap=30, glow=True, slit=True):
    """par de ojos que brillan (almendra, pupila rasgada). id {i}; cada ojo {i}-L {i}-R para parpadear."""
    o = f'<g transform="translate({x},{y}) scale({s})"><g id="{i}">'
    for sg, nm in ((-1, "L"), (1, "R")):
        cx = sg * gap
        o += f'<g id="{i}-{nm}">'
        if glow: o += f'<ellipse cx="{cx}" cy="0" rx="46" ry="30" fill="{MM_EYE}" opacity=".22" filter="url(#{p}-soft)"/>'
        o += (f'<path d="M{cx - 22} 2 Q{cx} -17 {cx + 22} 2 Q{cx} 13 {cx - 22} 2Z" fill="{MM_EYE}"/><path d="M{cx - 15} 1 Q{cx} -9 {cx + 15} 1" stroke="#fff" stroke-width="2.4" fill="none" opacity=".7"/>')
        if slit: o += f'<ellipse cx="{cx}" cy="1" rx="3" ry="8.5" fill="#1a2a00"/>'
        o += '</g>'
    return o + '</g></g>'

def madremonte(i, p, x, y, s=1.0, flip=1, tint=None, eyes=True, arm=6, seed=7, hair=True):
    """La Madremonte: mujer gigante de musgo, hojas y raíces (alto ≈ 1 230 px con la corona a s=1; pies en (0,0), de frente).
    Talle fino, falda de raíces irregular, brazos largos con dedos de raíz, corona de astas y bejucos como cabello.
    ids: {i}-pos > {i} ; {i}-eyes (par, con {i}-eyes-L/R) ; {i}-aL {i}-aR (brazos, pivote en el hombro) ; .{p}-{i}v (bejucos del pelo) ; {i}-head"""
    r = R(seed); sx = s * flip
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({sx},{s})"><g id="{i}">'
    body = ""
    for k in range(10):      # raíces que se abren al pie
        sg = -1 if k % 2 else 1; bx = sg * r.uniform(90, 240); ln = r.uniform(120, 280)
        body += f'<path d="M{bx*.5:.0f} -26 Q{bx:.0f} {-6 + r.uniform(-10, 14):.0f} {bx + sg*ln:.0f} {r.uniform(8, 30):.0f}" stroke="{MM_COL}" stroke-width="{r.uniform(14, 28):.0f}" fill="none" stroke-linecap="round"/>'
    d = ("M-250 0 Q-210 24 -170 0 Q-130 26 -90 2 Q-50 28 0 4 Q50 28 90 2 Q130 26 170 0 Q210 24 250 0 C236 -160 150 -330 80 -500 C74 -560 118 -620 126 -700 Q120 -748 70 -768 L28 -772 L26 -832 L-26 -832 L-28 -772 L-70 -768 "
         "Q-120 -748 -126 -700 C-118 -620 -74 -560 -80 -500 C-150 -330 -236 -160 -250 0Z")
    body += f'<path d="{d}" fill="{MM_COL}"/>'
    body += f'<path d="M-250 0 C-236 -160 -150 -330 -80 -500 C-74 -560 -118 -620 -126 -700 Q-120 -748 -70 -768" stroke="{MM_RIM}" stroke-width="5" fill="none" opacity=".5"/>'
    for k in range(14):     # raíces como vetas de corteza sobre la falda
        xx = r.uniform(-200, 200); yy = -r.uniform(30, 300)
        body += f'<path d="M{xx:.0f} {yy:.0f} q{r.uniform(-30, 30):.0f} {-r.uniform(60, 120):.0f} {r.uniform(-24, 24):.0f} {-r.uniform(140, 240):.0f}" stroke="{MM_BARK}" stroke-width="{r.uniform(5, 11):.0f}" fill="none" stroke-linecap="round" opacity=".9"/>'
    # musgo en racimos (hombros, pecho, talle, falda) y hojas sueltas
    for cx, cy, n, spr in ((-96, -724, 5, 34), (96, -724, 5, 34), (0, -640, 4, 40), (-40, -540, 4, 28), (40, -520, 3, 28), (-150, -300, 6, 46), (140, -250, 6, 50), (-60, -170, 6, 60), (70, -90, 6, 70), (-170, -60, 5, 40), (190, -140, 4, 40)):
        for q in range(n): body += clump(cx + r.uniform(-spr, spr), cy + r.uniform(-spr * .6, spr * .6), r.uniform(14, 32), MM_MOSS, MM_MOSS2, seed + q + int(cx))
    for k in range(18):
        yy = -r.uniform(40, 720); hw_ = 240 - (-yy) * .24 if -yy < 500 else 90 + (-yy - 500) * .12
        body += hoja(r.uniform(-.85, .85) * hw_, yy, r.uniform(36, 70), r.uniform(-90, 90), MM_MOSS2 if k % 2 else MM_MOSS)
    g += _tn_wrap(p, tint, body)
    # brazos finos con dedos de raíz
    for sg, nm in ((-1, "aL"), (1, "aR")):
        arm_ = (f'<path d="M-26 0 C-32 140 -26 300 -12 470 L12 470 C26 300 32 140 26 0Z" fill="{MM_COL}"/><path d="M{-26 if sg < 0 else 26} 0 C{-32 if sg < 0 else 32} 140 {-26 if sg < 0 else 26} 300 {-12 if sg < 0 else 12} 470" stroke="{MM_RIM}" stroke-width="4" fill="none" opacity=".5"/>')
        for k in range(4): arm_ += clump(r.uniform(-10, 10), 60 + k * 110, r.uniform(13, 24), MM_MOSS, MM_MOSS2, seed + 50 + k)
        for a in (-52, -26, 0, 26, 52):
            arm_ += f'<path d="M{a*.12:.0f} 462 Q{a*.9:.0f} 520 {a*1.5:.0f} {585 - abs(a)*.5:.0f}" stroke="{MM_COL}" stroke-width="10" fill="none" stroke-linecap="round"/>' + hoja(a * 1.5, 580 - abs(a) * .5, 24, a * 1.1, MM_MOSS2)
        g += _tn_wrap(p, tint, f'<g transform="translate({sg*112},-738)"><g id="{i}-{nm}" transform="rotate({sg*-arm})">{arm_}</g></g>')
    # cabeza: rostro, corona de astas, bejucos
    hd = f'<ellipse cx="0" cy="-892" rx="56" ry="70" fill="{MM_FACE}"/><path d="M-50 -850 Q0 -812 50 -850" stroke="{MM_RIM}" stroke-width="3" fill="none" opacity=".4"/><path d="M-56 -892 C-56 -950 -20 -962 0 -962" stroke="{MM_RIM}" stroke-width="3.5" fill="none" opacity=".45"/>'
    hd += (f'<path d="M-40 -916 Q-24 -930 -8 -918 M40 -916 Q24 -930 8 -918" stroke="{MM_BARK}" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M0 -905 L-5 -870 Q0 -862 6 -870" stroke="#000" stroke-opacity=".5" stroke-width="4" fill="none" stroke-linecap="round"/>'
           f'<path d="M-20 -846 Q0 -838 20 -846" stroke="#000" stroke-opacity=".6" stroke-width="4.5" fill="none" stroke-linecap="round"/>')
    for sg in (-1, 1):      # corona de astas ramificadas
        for q, (ex, ey, w_) in enumerate(((220, -1150, 11), (150, -1230, 9), (70, -1170, 7))):
            P = ((sg * 24, -944), (sg * (40 + q * 30), -1040 - q * 30), (sg * ex * .7, ey + 90), (sg * ex, ey))
            hd += f'<path d="M{P[0][0]} {P[0][1]} C{P[1][0]:.0f} {P[1][1]:.0f} {P[2][0]:.0f} {P[2][1]:.0f} {P[3][0]:.0f} {P[3][1]:.0f}" stroke="{MM_BARK}" stroke-width="{w_}" fill="none" stroke-linecap="round"/>'
            for t in (.45, .7, 1.0):
                px, py = bez(*P, t); hd += hoja(px, py, 30 + 10 * (t > .9), sg * r.choice((40, 70, 100)) + (0 if t < 1 else -sg * 30), MM_MOSS2 if q % 2 else MM_MOSS)
        hd += clump(sg * 40, -950, 22, MM_MOSS, MM_MOSS2, seed + sg)
    vines = ""
    if hair:
        for k in range(14):
            sg = -1 if k % 2 else 1; hx = sg * (38 + (k // 2) * 5); ln = r.uniform(300, 540); sw_ = r.uniform(18, 50)
            P = ((hx, -940), (hx + sg * sw_ * 1.5, -940 + ln * .3), (hx - sg * sw_ * .4, -940 + ln * .65), (hx + sg * sw_ * .8 + sg * 18, -940 + ln))
            vines += (f'<g class="{p}-{i}v"><path d="M{P[0][0]} {P[0][1]} C{P[1][0]:.0f} {P[1][1]:.0f} {P[2][0]:.0f} {P[2][1]:.0f} {P[3][0]:.0f} {P[3][1]:.0f}" stroke="#0b2415" stroke-width="{r.uniform(8, 14):.0f}" fill="none" stroke-linecap="round"/>'
                      + "".join(hoja(*bez(*P, t), r.uniform(26, 44), sg * r.choice((60, -50)), MM_MOSS2 if q % 2 else MM_MOSS) for q, t in enumerate((.25, .45, .65, .88))) + '</g>')
    g += _tn_wrap(p, tint, f'<g id="{i}-head">{hd}</g>' + vines)
    if eyes: g += mm_eyes(p, f"{i}-eyes", 0, -888, 1.0, 26)
    return g + '</g></g>'

def _tn_wrap(p, tint, inner): return f'<g filter="url(#{p}-t-{tint})">{inner}</g>' if tint else inner

def mm_face(i, p, x, y, s=1.0, flip=1, tint=None, seed=3, angry=False):
    """rostro enorme de la Madremonte (primer plano). ids {i}-pos > {i}; {i}-eyes (con -L/-R), {i}-brow, {i}-mouth, .{p}-{i}v (bejucos)"""
    r = R(seed)
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"><g id="{i}">'
    vin = ""
    for k in range(18):         # cabello de bejucos que cae a ambos lados
        sg = -1 if k % 2 else 1; hx = sg * r.uniform(200, 330); ln = r.uniform(700, 1050); sw_ = r.uniform(40, 110)
        P = ((hx, -300), (hx + sg * sw_, -300 + ln * .3), (hx - sg * sw_ * .5, -300 + ln * .65), (hx + sg * sw_ * .3, -300 + ln))
        vin += (f'<g class="{p}-{i}v"><path d="M{P[0][0]:.0f} {P[0][1]:.0f} C{P[1][0]:.0f} {P[1][1]:.0f} {P[2][0]:.0f} {P[2][1]:.0f} {P[3][0]:.0f} {P[3][1]:.0f}" stroke="#0a2012" stroke-width="{r.uniform(14, 26):.0f}" fill="none" stroke-linecap="round"/>'
                + "".join(hoja(*bez(*P, t), r.uniform(44, 76), sg*r.choice((60, -50)), MM_MOSS2 if q % 2 else MM_MOSS) for q, t in enumerate((.2, .4, .6, .8))) + '</g>')
    face = f'<ellipse cx="0" cy="0" rx="285" ry="390" fill="{MM_FACE}"/><path d="M-285 0 C-285 -230 -170 -390 0 -390" stroke="{MM_RIM}" stroke-width="6" fill="none" opacity=".5"/>'
    for k in range(26):         # musgo y cortezas sobre el rostro
        a = r.uniform(0, 6.283); rr = r.uniform(.35, .92); xx = math.cos(a) * 285 * rr; yy = math.sin(a) * 390 * rr
        if abs(xx) < 190 and -120 < yy < 90: continue
        face += clump(xx, yy, r.uniform(20, 50), MM_MOSS, MM_MOSS2, seed + k)
    for k in range(12):
        xx = r.uniform(-210, 210); yy = r.uniform(-340, 330)
        face += f'<path d="M{xx:.0f} {yy:.0f} q{r.uniform(-25, 25):.0f} {r.uniform(40, 90):.0f} {r.uniform(-18, 18):.0f} {r.uniform(100, 170):.0f}" stroke="#000" stroke-opacity=".4" stroke-width="{r.uniform(4, 8):.0f}" fill="none" stroke-linecap="round"/>'
    brow = (f'<g id="{i}-brow"><path d="M-240 -92 Q-150 {-168 if angry else -150} -40 {-76 if angry else -104}" stroke="{MM_BARK}" stroke-width="30" fill="none" stroke-linecap="round"/>'
            f'<path d="M240 -92 Q150 {-168 if angry else -150} 40 {-76 if angry else -104}" stroke="{MM_BARK}" stroke-width="30" fill="none" stroke-linecap="round"/>'
            f'<path d="M-230 -100 Q-150 -158 -60 -100" stroke="{MM_MOSS}" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M230 -100 Q150 -158 60 -100" stroke="{MM_MOSS}" stroke-width="12" fill="none" stroke-linecap="round"/></g>')
    nose = '<path d="M0 -20 L-22 150 Q-50 182 -76 160 M0 -20 L22 150 Q50 182 76 160" stroke="#000" stroke-opacity=".55" stroke-width="12" fill="none" stroke-linecap="round"/><ellipse cx="-34" cy="168" rx="14" ry="9" fill="#000" opacity=".6"/><ellipse cx="34" cy="168" rx="14" ry="9" fill="#000" opacity=".6"/>'
    mouth = (f'<g id="{i}-mouth"><path d="M-130 250 Q0 {290 if not angry else 262} 130 250" stroke="#000" stroke-width="14" fill="none" stroke-linecap="round"/><path d="M-110 250 Q0 {282 if not angry else 256} 110 250" stroke="{MM_MOSS}" stroke-width="5" fill="none" opacity=".7"/>'
             + "".join(f'<path d="M{xx} 252 l{d_} 26" stroke="#000" stroke-width="7" stroke-linecap="round"/>' for xx, d_ in ((-70, -6), (-30, 4), (20, -4), (64, 6))) + '</g>')
    g += _tn_wrap(p, tint, vin + face + brow + nose + mouth)
    g += mm_eyes(p, f"{i}-eyes", 0, -30, 3.1, 52)
    return g + '</g></g>'

# ---------------------------------------------------------------- escenario y atrezo
def rayo(p, k, x0, y0, x1, y1, seed=1, w=9, col="#e6f2ff"):
    """rayo ramificado (grupo #{p}-ry{k}, opacidad 0: se enciende con GSAP)"""
    r = R(seed); n = 11; pts = []
    for q in range(n + 1):
        t = q / n; pts.append((x0 + (x1 - x0) * t + (r.uniform(-60, 60) if 0 < q < n else 0), y0 + (y1 - y0) * t))
    d = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in pts)
    br = ""
    for q in (3, 5, 7, 9):
        a, b = pts[q]; sg = r.choice((-1, 1)); e = (a + sg * r.uniform(90, 200), b + r.uniform(120, 240))
        br += f'<path d="M{a:.0f} {b:.0f} L{(a + e[0]) / 2 + r.uniform(-24, 24):.0f} {(b + e[1]) / 2:.0f} L{e[0]:.0f} {e[1]:.0f}" stroke="{col}" stroke-width="{w*.45:.1f}" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
    return (f'<g id="{p}-ry{k}" opacity="0"><path d="{d}" stroke="#9cc8ff" stroke-width="{w*3.4:.0f}" fill="none" opacity=".28" filter="url(#{p}-soft)" stroke-linejoin="round"/>'
            f'<path d="{d}" stroke="{col}" stroke-width="{w}" fill="none" stroke-linejoin="round" stroke-linecap="round"/>{br}</g>')

def tocon(p, x, y, s=1.0, moss=True, cls=None, hachazos=True):
    """tocón ancho con anillos en la cima, musgo y muescas de hacha. Pies en (x,y); la cima queda a y-150·s."""
    o = f'<g transform="translate({x},{y}) scale({s})"' + (f' class="{cls}"' if cls else "") + '>'
    o += f'<ellipse cx="0" cy="6" rx="250" ry="34" fill="#000" opacity=".4"/>'
    o += f'<path d="M-200 0 Q-230 6 -262 22 Q-210 12 -184 -40 L-176 -150 L176 -150 L186 -40 Q212 12 262 22 Q230 6 200 0Z" fill="#241a12"/><path d="M-176 -150 L-184 -40 Q-210 12 -262 22" stroke="#4a3a28" stroke-width="5" fill="none" opacity=".7"/>'
    for k in range(7): o += f'<path d="M{-150 + k*50} -146 q{(-1)**k*8} 60 {(-1)**k*-4} 130" stroke="#000" stroke-opacity=".35" stroke-width="5" fill="none" stroke-linecap="round"/>'
    o += f'<ellipse cx="0" cy="-150" rx="178" ry="52" fill="#c9a874"/><ellipse cx="0" cy="-150" rx="178" ry="52" fill="none" stroke="#6a4a2a" stroke-width="5"/>'
    for k, (rx, ry) in enumerate(((140, 40), (104, 30), (70, 20), (38, 11), (14, 4))): o += f'<ellipse cx="0" cy="{-150 + k}" rx="{rx}" ry="{ry}" fill="none" stroke="#8a6a3e" stroke-width="3" opacity=".8"/>'
    if hachazos: o += '<path d="M60 -170 l50 -12 l8 14 l-52 14z" fill="#6a4a2a" opacity=".8"/><path d="M-120 -156 l40 -6 l4 12 l-40 8z" fill="#6a4a2a" opacity=".7"/>'
    if moss:
        for q, (mx, my, mr) in enumerate(((-176, -130, 38), (-120, -70, 30), (150, -110, 34), (178, -50, 28), (-60, -158, 20), (96, -158, 18), (-210, 8, 24))): o += clump(mx, my, mr, MM_MOSS, MM_MOSS2, q)
    return o + '</g>'

def arbol_marca(p, x, y, s=1.0, cls=None):
    """el 'mismo árbol': tronco enorme con un hueco que parece una boca, una cinta roja atada y una cicatriz en X. Pies en (x,y); alto ≈ 1 500·s."""
    o = tronco(0, -2500, 0, 260, "#16381f", "#86c28c", 91, True, mc=("#2a6a3a", "#4a8a4a"), mdens=1.0)
    o += '<path d="M-52 -520 Q-70 -610 -22 -690 Q40 -700 62 -610 Q70 -520 20 -470 Q-20 -440 -52 -520Z" fill="#010402"/><path d="M-52 -520 Q-70 -610 -22 -690" stroke="#69b061" stroke-width="5" fill="none" opacity=".45"/>'
    o += '<path d="M-130 -1150 l90 -90 M-40 -1150 l-90 -90" stroke="#c9b27a" stroke-width="9" stroke-linecap="round" opacity=".75"/>'
    o += '<g id="' + p + '-cinta"><rect x="-120" y="-380" width="240" height="26" fill="#b3261e"/><path d="M96 -380 q40 40 20 120 q-20 -60 -40 -90z" fill="#b3261e"/><path d="M-120 -380 L120 -380" stroke="#e05a4a" stroke-width="4" opacity=".6"/></g>'
    return f'<g transform="translate({x},{y}) scale({s})"' + (f' class="{cls}"' if cls else "") + f'>{o}</g>'

def hacha(x, y, s=1.0, rot=0, cls=None):
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"' + (f' class="{cls}"' if cls else "") + '><rect x="-7" y="-210" width="14" height="260" rx="6" fill="#6a4426"/><rect x="-7" y="-210" width="5" height="260" fill="#8a6038" opacity=".6"/>'
            '<path d="M-7 -214 Q-70 -230 -92 -176 Q-60 -190 -7 -168Z" fill="#aab6c6"/><path d="M-7 -214 L8 -214 L8 -166 L-7 -168Z" fill="#6a7686"/><path d="M-92 -176 Q-72 -218 -22 -222" stroke="#fff" stroke-width="3" fill="none" opacity=".7"/></g>')

def escopeta(x, y, s=1.0, rot=0):
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><rect x="-8" y="-6" width="250" height="12" rx="5" fill="#2a2e38"/><path d="M-70 -14 L-8 -14 L-8 10 Q-50 22 -80 10Z" fill="#6a4426"/><rect x="60" y="-9" width="54" height="8" rx="3" fill="#6a4426"/>'
            '<rect x="-8" y="-6" width="250" height="3" fill="#8a96aa" opacity=".6"/></g>')

def venado(i, p, x, y, s=1.0, flip=1, tint=None, col="#2b2218", rim="#8a7048"):
    """venado de cola blanca: cuerpo, 4 patas, cuello y cabeza con cuernos. ids {i}-pos > {i}; {i}-head, {i}-tail"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    g += '<ellipse cx="0" cy="4" rx="150" ry="14" fill="#000" opacity=".3"/>'
    for lx, a in ((-98, 4), (-70, -3), (84, -3), (112, 4)):
        g += f'<path d="M{lx-9} -150 L{lx+9} -150 L{lx+6+a} -60 L{lx+4+a} 0 L{lx-4+a} 0 L{lx-6+a} -60Z" fill="{col}"/><path d="M{lx-5+a} -8 L{lx+5+a} -8 L{lx+6+a} 2 L{lx-6+a} 2Z" fill="#0c0904"/>'
    g += f'<path d="M-130 -150 C-140 -230 -60 -250 40 -240 C120 -236 152 -210 146 -160 C100 -130 -60 -120 -130 -150Z" fill="{col}"/><path d="M-120 -218 C-80 -246 20 -250 100 -238" stroke="{rim}" stroke-width="4" fill="none" opacity=".55"/><path d="M-60 -150 Q0 -130 90 -150 Q40 -120 -60 -150Z" fill="#d9c9a8" opacity=".5"/>'
    g += f'<g transform="translate(-122,-196)"><g id="{i}-tail"><path d="M0 0 Q-30 -22 -36 -50 Q-6 -34 8 -6Z" fill="#f0e8d8"/></g></g>'
    g += f'<g transform="translate(130,-218)"><g id="{i}-head"><path d="M-18 24 C-6 -20 20 -64 52 -86 L84 -66 C70 -42 50 -8 30 36Z" fill="{col}"/><path d="M52 -86 L118 -60 Q130 -50 118 -42 L84 -58Z" fill="{col}"/><ellipse cx="116" cy="-52" rx="9" ry="6" fill="#050301"/><circle cx="68" cy="-70" r="6" fill="#f3efe0"/><circle cx="70" cy="-70" r="3" fill="#050301"/><path d="M52 -92 L40 -150 M44 -122 L8 -132 M40 -150 L58 -190 M40 -150 L18 -176" stroke="#a89068" stroke-width="7" stroke-linecap="round" fill="none"/><path d="M62 -88 Q38 -100 28 -112 Q54 -100 70 -80Z" fill="{col}"/></g></g>'
    return g + '</g></g>'

def pez_muerto(x, y, s=1.0, rot=0, col="#9fb0a0"):
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><path d="M-46 0 Q-14 -22 32 -4 L58 -20 L54 8 L58 26 L32 10 Q-14 26 -46 0Z" fill="{col}"/><path d="M-30 4 Q0 12 30 6" stroke="#fff" stroke-width="3" fill="none" opacity=".7"/><circle cx="-32" cy="-3" r="4.4" fill="#e8e8d8"/><path d="M-36 -8 l8 10 M-28 -8 l-8 10" stroke="#222" stroke-width="2.2"/></g>')

def balde(x, y, s=1.0, rot=0, cls=None):
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"' + (f' class="{cls}"' if cls else "") + '><path d="M-46 -64 L46 -64 L36 0 L-36 0Z" fill="#6a7482"/><path d="M-46 -64 L46 -64" stroke="#aab6c6" stroke-width="6"/><path d="M-46 -64 Q0 -120 46 -64" stroke="#3a4250" stroke-width="5" fill="none"/><path d="M-40 -30 L40 -30" stroke="#4a5462" stroke-width="3" opacity=".7"/></g>')

def palangana(p, x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="6" rx="190" ry="26" fill="#000" opacity=".3"/><path d="M-170 -70 L170 -70 L130 0 L-130 0Z" fill="#7a8896"/><ellipse cx="0" cy="-70" rx="170" ry="36" fill="#3a4654"/><ellipse cx="0" cy="-66" rx="150" ry="28" fill="#5a7a8a" opacity=".85"/><ellipse cx="0" cy="-70" rx="170" ry="36" fill="none" stroke="#aab6c6" stroke-width="6"/></g>')

def mano_arriba(x, y, s=1.0, flip=1, skin="#b07a55", dk="#7a4e32", dedos=(0, 1, 2, 3)):
    """mano vista desde arriba (dorso), dedos hacia arriba, con antebrazo y manga. Muñeca en (x,y)."""
    o = f'<g transform="translate({x},{y}) scale({s*flip},{s})">'
    o += f'<path d="M-62 120 L-54 0 L54 0 L62 120Z" fill="#cfc8b8"/><path d="M-54 0 L54 0 L50 -22 L-50 -22Z" fill="{skin}"/>'
    o += f'<path d="M-56 -20 C-64 -90 -62 -150 -52 -190 L52 -190 C62 -150 64 -90 56 -20Z" fill="{skin}"/><path d="M20 -22 C34 -90 34 -150 28 -190 L52 -190 C62 -150 64 -90 56 -20Z" fill="#000" opacity=".1"/>'
    for k, (fx, fl, ang) in enumerate(((-40, 150, -8), (-14, 182, -2), (14, 170, 3), (40, 130, 10))):
        o += f'<g transform="translate({fx},-186) rotate({ang})"><rect x="-14" y="{-fl}" width="28" height="{fl+8}" rx="14" fill="{skin}"/><rect x="2" y="{-fl}" width="11" height="{fl+4}" rx="5" fill="#000" opacity=".09"/><path d="M-9 {-fl+22} l18 0 M-9 {-fl*.55:.0f} l18 0" stroke="{dk}" stroke-width="3" opacity=".5"/></g>'
    o += f'<g transform="translate(-52,-70) rotate(-48)"><rect x="-15" y="-120" width="30" height="130" rx="15" fill="{skin}"/><path d="M-9 -60 l18 0" stroke="{dk}" stroke-width="3" opacity=".5"/></g>'
    return o + '</g>'

def musgo_en(p, k0, pts, r0=26, seed=1, cls="mg"):
    """matojos de musgo en puntos (x,y): cada uno es #{p}-{cls}{k} (opacidad 0 -> crecer con GSAP). Devuelve svg."""
    rr = R(seed); o = ""
    for k, (x, y) in enumerate(pts):
        o += f'<g id="{p}-{cls}{k0 + k}" opacity="0">{clump(x, y, r0 * rr.uniform(.8, 1.3), MM_MOSS, MM_MOSS2, seed + k)}</g>'
    return o

def circulo_musgo(p, cx, cy, rx, ry, seed=2, n=34, cls="cm"):
    """círculo perfecto de musgo en el suelo (elipse por perspectiva): matojos #{p}-{cls}{k} ordenados alrededor, para crecer en cadena"""
    rr = R(seed); o = f'<ellipse cx="{cx}" cy="{cy}" rx="{rx*.9:.0f}" ry="{ry*.9:.0f}" fill="#050b06" opacity=".8"/>'
    for k in range(n):
        a = k / n * 6.283 - 1.5708; x = cx + math.cos(a) * rx; y = cy + math.sin(a) * ry; sc = .8 + .4 * (math.sin(a) + 1) / 2
        o += f'<g id="{p}-{cls}{k}" opacity="0">{clump(x, y, 34 * sc, MM_MOSS, MM_MOSS2, seed + k)}</g>'
    return o


def copas(p, y, seed, col="#030a06", rim="#2d6a3a", n=16, rmin=80, rmax=170, cls="copas"):
    """línea de copas de árboles (silueta irregular) desde y hasta el fondo; borde de luz arriba"""
    r = R(seed); o = f'<g class="{p}-{cls}">'; cs = []
    for k in range(n + 1): cs.append((-40 + k * 1160 / n + r.uniform(-30, 30), y - r.uniform(0, 60), r.uniform(rmin, rmax)))
    for cx, cy, rr in cs: o += f'<ellipse cx="{cx:.0f}" cy="{cy - 7:.0f}" rx="{rr*1.2:.0f}" ry="{rr:.0f}" fill="{rim}" opacity=".6"/>'
    for cx, cy, rr in cs: o += f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rr*1.2:.0f}" ry="{rr:.0f}" fill="{col}"/>'
    return o + f'<rect x="-60" y="{y}" width="1200" height="{1960 - y}" fill="{col}"/></g>'

def rama(x0, y0, x1, y1, w=16, col="#020805", seed=1, hojas=True, leaf="#0b2415"):
    """rama curva con hojas (primer plano en silueta)"""
    r = R(seed); mx = (x0 + x1) / 2 + r.uniform(-50, 50); my = (y0 + y1) / 2 + r.uniform(-60, 40)
    o = f'<path d="M{x0} {y0} Q{mx:.0f} {my:.0f} {x1} {y1}" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'
    if hojas:
        for k in range(14):
            t = .25 + k * .055; qx = (1-t)**2*x0 + 2*(1-t)*t*mx + t*t*x1; qy = (1-t)**2*y0 + 2*(1-t)*t*my + t*t*y1
            o += hoja(qx, qy, r.uniform(48, 92), r.choice((-70, 70, -30, 30, 110, -110)), leaf if k % 3 else col, .42)
    return o

def ramas_fg(p, seed=3, col="#020805", leaf="#0b2415", cls="ramas"):
    """ramas de primer plano que entran por los bordes (enmarcan y tapan: .{p}-ramas se mece con GSAP)"""
    return (f'<g class="{p}-{cls}">' + rama(-60, 300, 420, 520, 24, col, seed, True, leaf) + rama(1140, 380, 640, 600, 22, col, seed + 1, True, leaf)
            + rama(-60, 1500, 360, 1380, 20, col, seed + 2, True, leaf) + rama(1140, 1560, 700, 1420, 22, col, seed + 3, True, leaf) + '</g>')

def vela(p, x, y, s=1.0, id_=None):
    """vela encendida (ofrenda); la llama es #{id_} si se da"""
    fl = f'<g id="{id_}">' if id_ else '<g>'
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="4" rx="26" ry="7" fill="#000" opacity=".35"/><rect x="-12" y="-58" width="24" height="58" rx="4" fill="#efe3c0"/><path d="M-12 -52 Q-2 -42 -12 -30" stroke="#cdbd96" stroke-width="3" fill="none"/>'
            f'<circle cx="0" cy="-86" r="62" fill="url(#{p}-lamp)" opacity=".9"/>{fl}<path d="M0 -112 Q14 -88 0 -64 Q-14 -88 0 -112Z" fill="#ffd77a"/><path d="M0 -100 Q7 -84 0 -70 Q-7 -84 0 -100Z" fill="#fff6c8"/></g></g>')

def sombrero_paja(x, y, s=1.0, rot=0):
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><ellipse cx="0" cy="8" rx="96" ry="12" fill="#000" opacity=".3"/><ellipse cx="0" cy="-4" rx="84" ry="16" fill="#cdb07a"/><path d="M-48 -6 Q-50 -56 0 -58 Q50 -56 48 -6Z" fill="#e6cc9c"/>'
            '<rect x="-48" y="-22" width="96" height="12" fill="#3a2a1c"/><path d="M-30 -50 Q-4 -62 28 -52" stroke="#fff" stroke-opacity=".4" stroke-width="5" fill="none"/><ellipse cx="0" cy="-4" rx="84" ry="16" fill="none" stroke="#a8884e" stroke-width="3"/></g>')


# ====================================================================== EL SILBÓN (episodio 6)
# Llanura (Colombia/Venezuela): figura alta y flaca de silueta oscura con borde de luz azul, costal de huesos, silbido en ondas.
# Todo mira a +x salvo flip=-1; los pies en (0,0). Rigs como person(): <g id=-pos transform><g id=…>.
SL_COL, SL_RIM, SL_BAND = "#07090f", "#6a8ec0", "#1a2236"
PAL["llano"] = dict(sky=("#02050f", "#0a1a38", "#35537c"), ground="#08101a", tint="night")

def hueso(x, y, s=1.0, rot=0, col=None, sh="#b9ad8a"):
    """hueso largo con dos nudos por punta, centrado en (x,y)"""
    col = col or BONE
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><path d="M-46 -5 L46 -5 L46 5 L-46 5Z" fill="{col}"/>'
            f'<circle cx="-48" cy="-8" r="9" fill="{col}"/><circle cx="-48" cy="8" r="9" fill="{col}"/><circle cx="48" cy="-8" r="9" fill="{col}"/><circle cx="48" cy="8" r="9" fill="{col}"/>'
            f'<path d="M-40 2 L40 2" stroke="{sh}" stroke-width="2.5" opacity=".7"/></g>')

def calavera(x, y, s=1.0, rot=0, col=None):
    col = col or BONE
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><path d="M-46 -6 C-52 -62 -22 -84 0 -84 C22 -84 52 -62 46 -6 C44 10 34 18 30 30 L-30 30 C-34 18 -44 10 -46 -6Z" fill="{col}"/>'
            f'<ellipse cx="-19" cy="-12" rx="14" ry="17" fill="#0a0c12"/><ellipse cx="19" cy="-12" rx="14" ry="17" fill="#0a0c12"/><path d="M0 4 L-7 22 L7 22Z" fill="#0a0c12"/>'
            f'<path d="M-24 30 L-24 46 M-8 30 L-8 48 M8 30 L8 48 M24 30 L24 46" stroke="{col}" stroke-width="9" stroke-linecap="round"/><path d="M-36 -48 Q-10 -76 22 -70" stroke="#fff" stroke-width="5" fill="none" opacity=".4"/></g>')

def _costal(col="#7a6640", dk="#4a3c22", rope="#2a2014", seed=3, bones=True, n=7, sc=1.0):
    """costal colgando desde (0,0) (la atadura) hacia abajo; huesos asomando por la boca"""
    r = R(seed)
    g = f'<g transform="scale({sc})"><path d="M-34 0 C-104 46 -122 162 -90 244 C-60 306 60 306 90 244 C122 162 104 46 34 0Z" fill="{col}"/>'
    g += f'<path d="M-44 22 C-92 90 -98 170 -70 238" stroke="{dk}" stroke-width="6" fill="none" opacity=".55"/><path d="M30 18 C72 70 90 150 74 214" stroke="#fff" stroke-width="5" fill="none" opacity=".16"/>'
    for k in range(7):      # bultos de huesos bajo la tela
        bx = r.uniform(-62, 62); by = r.uniform(60, 240); g += f'<ellipse cx="{bx:.0f}" cy="{by:.0f}" rx="{r.uniform(12,24):.0f}" ry="{r.uniform(8,15):.0f}" fill="{dk}" opacity=".28" transform="rotate({r.uniform(-60,60):.0f} {bx:.0f} {by:.0f})"/>'
    g += f'<path d="M-30 -4 Q0 14 30 -4 L34 12 Q0 32 -34 12Z" fill="{rope}"/><path d="M-12 14 L-18 46 M10 16 L16 44" stroke="{rope}" stroke-width="5" stroke-linecap="round"/>'
    if bones:       # huesos que asoman por la boca del costal (dibujados antes de la soga, detrás de ella)
        bs_ = "".join(hueso(bx, by, bz, rt - 90) for bx, by, rt, bz in ((-18, -44, -38, .62), (14, -52, 18, .7), (-2, -36, -8, .55), (30, -30, 52, .5), (-34, -22, -64, .5))[:n])
        g = g.replace('<path d="M-30 -4 Q0 14 30 -4', bs_ + '<path d="M-30 -4 Q0 14 30 -4', 1)
    return g + '</g>'

def costal(i, p, x, y, s=1.0, flip=1, tint=None, bones=True):
    """costal de huesos colgando desde (x,y). ids {i}-pos > {i} (balancear con rotation, svgOrigin '0 0')"""
    return f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"{_tn(p, tint)}><g id="{i}">{_costal(bones=bones)}</g></g>'

def _silbon_eyes(face, i):
    if face == "back": return ""
    ex = (-12, 12) if face == "front" else (6, 24)
    g = f'<g id="{i}-eyes">'
    for e in ex:
        g += f'<circle cx="{e}" cy="-566" r="15" fill="#cfe3ff" opacity=".28"/><ellipse cx="{e}" cy="-566" rx="6.4" ry="3.6" fill="#eef6ff"/>'
    return g + '</g>'

def silbon(i, p, x, y, s=1.0, flip=1, tint=None, face="front", hat_w=124, sack=True, mouth=True, shadow=True, eyes=True):
    """El Silbón: ~710 px de alto a s=1. Rig: {i}-body (torso+cabeza+brazos), {i}-aL {i}-aR (brazos largos), {i}-lL {i}-lR (patas), {i}-head, {i}-eyes, {i}-sack (costal), {i}-mouth.
    face: front|side|back. STEP(i,…,amp=11) lo hace caminar; los brazos cuelgan casi hasta las rodillas."""
    col, rim = SL_COL, SL_RIM
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"{_tn(p, tint)}><g id="{i}">'
    if shadow: g += '<ellipse cx="0" cy="4" rx="74" ry="11" fill="#000" opacity=".4"/>'
    for nm, px_ in (("lR", 14), ("lL", -14)):
        g += (f'<g transform="translate({px_},-300)"><g id="{i}-{nm}"><path d="M-11 0 L11 0 L8 150 L12 288 L-10 288 L-7 150Z" fill="{col}"/>'
              f'<path d="M-11 4 L-8 150 L-10 286" stroke="{rim}" stroke-width="2.6" fill="none" opacity=".55"/><path d="M-12 284 L14 284 L30 300 L-14 300Z" fill="#020306"/></g></g>')
    g += f'<g id="{i}-body">'
    if sack and face == "side":
        g += f'<g transform="translate(-36,-506)"><g id="{i}-sack">{_costal(sc=.82)}</g></g>'
    elif sack and face == "front":      # de frente: el costal asoma por encima del hombro y cuelga a un lado
        g += f'<g transform="translate(-52,-500)"><g id="{i}-sack">{_costal(sc=.78)}</g></g>'
    # abrigo largo
    g += (f'<path d="M-40 -522 C-50 -440 -42 -350 -38 -292 L-48 -246 L-20 -262 L0 -242 L20 -262 L48 -246 L38 -292 C42 -350 50 -440 40 -522 Z" fill="{col}"/>'
          f'<path d="M-40 -520 C-48 -440 -42 -350 -38 -294" stroke="{rim}" stroke-width="3.4" fill="none" opacity=".7"/><path d="M0 -500 L0 -300" stroke="#10182a" stroke-width="3" opacity=".7"/>')
    if sack and face == "back":      # de espaldas: el costal va SOBRE el abrigo, colgando entre los brazos
        g += f'<g transform="translate(0,-508)"><g id="{i}-sack">{_costal(sc=.9)}</g></g>'
    # brazos largos
    for nm, px_, sg in (("aL", -40, 1), ("aR", 40, -1)):
        g += (f'<g transform="translate({px_},-510)"><g id="{i}-{nm}"><path d="M-9 0 L9 0 L7 140 L11 270 L-9 270 L-7 140Z" fill="{col}"/>'
              f'<path d="M{-9 * sg} 2 L{-7 * sg} 140 L{-9 * sg} 268" stroke="{rim}" stroke-width="2.4" fill="none" opacity=".5"/>'
              f'<ellipse cx="0" cy="282" rx="11" ry="16" fill="{col}"/><path d="M-8 292 l-3 22 M0 294 l0 26 M8 292 l3 22" stroke="{col}" stroke-width="4.4" stroke-linecap="round"/></g></g>')
    # cabeza y sombrero
    g += f'<g id="{i}-head"><rect x="-10" y="-546" width="20" height="30" fill="{col}"/><ellipse cx="0" cy="-566" rx="30" ry="38" fill="#0c111c"/>'
    g += f'<path d="M-30 -566 C-30 -600 -8 -606 0 -606" stroke="{rim}" stroke-width="2.6" fill="none" opacity=".5"/>'
    if mouth and face != "back":
        mx = 0 if face == "front" else 18
        g += f'<g id="{i}-mouth"><ellipse cx="{mx}" cy="-544" rx="6" ry="7" fill="none" stroke="#cfe3ff" stroke-width="3" opacity=".8"/></g>'
    g += f'<g transform="translate(0,-596)">{sombrero(f"{i}-h", p, 0, 0, 1, 1, None, col, rim, SL_BAND, hat_w)}</g>'
    if eyes: g += _silbon_eyes(face, i)
    g += '</g></g>'
    return g + '</g></g>'

def arcos_silbido(p, cx, cy, n=4, cls="wv", col="#dfe9ff", w=5, ang=62, side=1, r0=50):
    """arcos de sonido (como un silbido que se abre) hacia +x (side=1) o -x. Se animan con RINGS_JS(p,cx,cy,t0,n,cls='wv')"""
    a = math.radians(ang); out = []
    x0 = cx + side * r0 * math.cos(a); y0 = cy - r0 * math.sin(a); y1 = cy + r0 * math.sin(a)
    for _ in range(n):
        out.append(f'<path class="{p}-{cls}" d="M{x0:.1f} {y0:.1f} A{r0} {r0} 0 0 {1 if side == 1 else 0} {x0:.1f} {y1:.1f}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" vector-effect="non-scaling-stroke" opacity="0"/>')
    return "".join(out)

def palma_moriche(p, x, y, s=1.0, col="#06100c", rim="#2f5f50", cls="mor", h=620, seed=1, fronds=9):
    """palma de moriche: tronco esbelto y corona de abanicos (cada uno {p}-{cls}, pivota en la corona con svgOrigin '0 0')"""
    r = R(seed)
    g = f'<g transform="translate({x},{y}) scale({s})"><path d="M-13 0 C-15 {-h*.4:.0f} -7 {-h*.75:.0f} 3 {-h} L16 {-h} C8 {-h*.75:.0f} 3 {-h*.4:.0f} 14 0Z" fill="{col}"/>'
    g += f'<path d="M-12 -4 C-14 {-h*.4:.0f} -6 {-h*.75:.0f} 4 {-h+6:.0f}" stroke="{rim}" stroke-width="3" fill="none" opacity=".5"/>'
    for k in range(0, int(h), 46): g += f'<path d="M-14 {-k} l28 -6" stroke="{rim}" stroke-width="2" opacity=".25"/>'
    g += f'<g transform="translate(10,{-h})">'
    for k in range(fronds):
        ang = -92 + k * (184 / (fronds - 1)); L = r.uniform(190, 250)
        dx = L * math.cos(math.radians(ang - 90 + 90)) ; ex = L * math.sin(math.radians(ang)) ; ey = -L * math.cos(math.radians(ang)) * .55 + L * .42 * (abs(ang) / 92)
        mx, my = ex * .5, ey * .5 - 40
        g += (f'<g class="{p}-{cls}"><path d="M0 0 Q{mx - 14:.0f} {my - 8:.0f} {ex:.0f} {ey:.0f} Q{mx + 18:.0f} {my + 22:.0f} 0 8Z" fill="{col}"/>'
              f'<path d="M0 2 Q{mx:.0f} {my:.0f} {ex:.0f} {ey:.0f}" stroke="{rim}" stroke-width="2.4" fill="none" opacity=".55"/></g>')
    return g + '</g></g>'

def pasto(p, y, seed, n=26, col="#0a1c18", rim="#2f6a55", hmin=60, hmax=150, cls="gr", x0=-20, x1=1100):
    """fila de matas de pasto (todo en un <g class={p}-{cls}> para mecerlo con SWAY, origen '540 {y}')"""
    r = R(seed); o = f'<g class="{p}-{cls}">'
    for k in range(n):
        bx = x0 + (x1 - x0) * (k + r.uniform(.1, .9)) / n; by = y + r.uniform(-8, 22); hh = r.uniform(hmin, hmax)
        for b in range(6):
            lean = r.uniform(-36, 36); hb = hh * r.uniform(.55, 1.0); w = r.uniform(3, 6.5)
            o += f'<path d="M{bx - w + b * 4 - 10:.0f} {by:.0f} Q{bx + lean * .4 + b * 4 - 10:.0f} {by - hb * .6:.0f} {bx + lean + b * 4 - 10:.0f} {by - hb:.0f} Q{bx + lean * .5 + b * 4 - 6:.0f} {by - hb * .55:.0f} {bx + w + b * 4 - 10:.0f} {by:.0f}Z" fill="{col}"/>'
        o += f'<path d="M{bx - 8:.0f} {by - 2:.0f} Q{bx + 4:.0f} {by - hh * .6:.0f} {bx + r.uniform(-20, 20):.0f} {by - hh * .96:.0f}" stroke="{rim}" stroke-width="2" fill="none" opacity=".4"/>'
    return o + '</g>'

def rancho(p, x, y, s=1.0, lit=True, wall="#e2d3b0", roof="#7a5a2a", roof2="#54401f", seed=2):
    """casa llanera: paredes de bahareque, techo de palma a dos aguas, corredor con postes y puerta/ventana encendidas"""
    r = R(seed)
    g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="8" rx="330" ry="18" fill="#000" opacity=".3"/>'
    if lit: g += f'<circle cx="0" cy="-120" r="360" fill="url(#{p}-lamp)" opacity=".5"/>'
    g += f'<rect x="-240" y="-176" width="480" height="176" fill="{wall}"/><rect x="-240" y="-30" width="480" height="30" fill="#000" opacity=".12"/>'
    g += f'<path d="M-310 -150 L-190 -352 L190 -352 L310 -150 Q0 -128 -310 -150Z" fill="{roof}"/><path d="M-310 -150 Q0 -128 310 -150 L300 -134 Q0 -114 -300 -134Z" fill="{roof2}"/>'
    for k in range(18): g += f'<path d="M{-300 + k * 34:.0f} -148 L{-182 + k * 21:.0f} -346" stroke="{roof2}" stroke-width="3" opacity=".55"/>'
    g += f'<path d="M-186 -348 L186 -348" stroke="#fff" stroke-width="3" opacity=".18"/>'
    glow = "#ffd77a" if lit else "#2a3042"
    g += f'<rect x="-190" y="-142" width="72" height="84" fill="{glow}"/><rect x="118" y="-142" width="72" height="84" fill="{glow}"/><rect x="-34" y="-148" width="68" height="148" rx="4" fill="{"#ffc760" if lit else "#241a12"}"/>'
    g += f'<path d="M-154 -142 L-154 -58 M-190 -100 L-118 -100 M154 -142 L154 -58 M118 -100 L190 -100" stroke="#5a3a22" stroke-width="4"/>'
    for px_ in (-250, -160, 160, 250): g += f'<rect x="{px_ - 7}" y="-170" width="14" height="172" fill="#4a3320"/>'
    g += '<rect x="-266" y="-6" width="532" height="9" fill="#3a2818"/>'
    return g + '</g>'

def aji(x, y, s=1.0, rot=0, col="#d8321c"):
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><path d="M-8 -40 C-26 -10 -20 40 18 78 C10 30 20 -12 8 -40Z" fill="{col}"/>'
            f'<path d="M-4 -34 C-16 -6 -10 30 10 60" stroke="#ff8a6a" stroke-width="4" fill="none" opacity=".6"/><path d="M-12 -40 Q0 -54 12 -40 Q8 -34 0 -34 Q-8 -34 -12 -40Z" fill="#3a8a3a"/><path d="M0 -50 Q4 -66 18 -70" stroke="#2f7a30" stroke-width="5" fill="none" stroke-linecap="round"/></g>')

def silla(x, y, s=1.0, rot=0, col="#4a2e18", rim="#9a6a3a"):
    """silla de montar vacía (en coordenadas del caballo)"""
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><path d="M-54 0 C-60 -26 -40 -40 -22 -38 L26 -38 C52 -40 66 -22 58 0Z" fill="{col}"/>'
            f'<path d="M-50 -22 Q0 -40 52 -22" stroke="{rim}" stroke-width="3" fill="none" opacity=".6"/><path d="M-6 0 L-8 38 L8 38 L8 0Z" fill="#2a1a0e"/><ellipse cx="0" cy="40" rx="16" ry="6" fill="#8a8a92"/></g>')

def vaquero_jinete(shirt="#cdbf98", hatc="#e6d3a0", skin="#a97555", i="vq", laugh=False):
    """jinete llanero (sin capa) para pasar como extra= a caballo(); coordenadas del caballo, silla en (8,-282). ids {i}-rider {i}-hat {i}-vh"""
    g = f'<g id="{i}-rider">'
    g += f'<path d="M-6 -286 Q30 -250 52 -196 L74 -184 L66 -164 L30 -176 Q-6 -214 -22 -262Z" fill="#2f3550"/><path d="M52 -196 L74 -184" stroke="{SB_RIM}" stroke-width="3" opacity=".6"/>'
    g += f'<path d="M-30 -282 C-48 -362 -22 -426 14 -438 C52 -428 66 -362 56 -282Z" fill="{shirt}"/><path d="M12 -438 C48 -428 62 -366 54 -300" stroke="#fff" stroke-width="3" fill="none" opacity=".35"/>'
    g += f'<path d="M30 -418 C62 -396 92 -372 112 -344" stroke="{shirt}" stroke-width="26" fill="none" stroke-linecap="round"/><circle cx="116" cy="-340" r="13" fill="{skin}"/><path d="M122 -344 Q160 -352 186 -388" stroke="#2a3248" stroke-width="3" fill="none" opacity=".8"/>'
    g += f'<g id="{i}-vh"><circle cx="14" cy="-456" r="28" fill="{skin}"/><circle cx="26" cy="-460" r="4" fill="#1a120c"/>'
    g += (f'<path d="M12 -442 Q24 -430 38 -442" stroke="#5a1a14" stroke-width="3.4" fill="none"/>' if not laugh else '<path d="M8 -446 Q24 -420 40 -446Z" fill="#4a1a1a"/><path d="M12 -444 Q24 -440 36 -444Z" fill="#f4eee0"/>')
    g += f'</g><g id="{i}-hat"><ellipse cx="14" cy="-478" rx="72" ry="13" fill="{hatc}"/><path d="M-16 -480 Q-18 -526 14 -528 Q46 -526 44 -480Z" fill="{hatc}"/><rect x="-16" y="-494" width="60" height="9" fill="#5a3a22"/><ellipse cx="14" cy="-478" rx="72" ry="13" fill="none" stroke="#a8884e" stroke-width="2.4"/></g></g>'
    return g

def latigo(x, y, s=1.0, rot=0, cls=None, col="#3a2616"):
    """látigo: mango en (x,y) y tira curva hacia +x"""
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"' + (f' class="{cls}"' if cls else "") +
            f'><rect x="-10" y="-8" width="64" height="16" rx="7" fill="#6a4426"/><path d="M52 0 C120 -50 200 40 290 -12 C320 -30 340 -4 352 14" stroke="{col}" stroke-width="7" fill="none" stroke-linecap="round"/></g>')

def cuerda_vueltas(x, y, w=70, n=4, gap=22, col="#8a6a3a"):
    return "".join(f'<path d="M{x - w} {y + k * gap} Q{x} {y + k * gap + 14} {x + w} {y + k * gap}" stroke="{col}" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M{x - w} {y + k * gap + 3} Q{x} {y + k * gap + 17} {x + w} {y + k * gap + 3}" stroke="#2a1c0e" stroke-width="2" fill="none" opacity=".5"/>' for k in range(n))


# ====================================================================== LA CANDILEJA (episodio 7)
# Bola de fuego con el rostro de una anciana, la abuela, la finca con puerta que se abre y se cierra, el cuarto con cama, llave y cerradura.
# El fuego es la fuente de luz de la imagen: llama() lleva su propio resplandor ({i}-glow) y luz_suelo() pinta el charco de luz en el suelo.
CD = dict(o="#ff4a10", m="#ff8a1e", i="#ffc83a", c="#fff0b8")
TINT["fuego"] = "1.0 0 0 0 0.04  0 0.78 0 0 0.0  0 0 0.5 0 0.0  0 0 0 1 0"
PAL["interior"] = dict(sky=("#1a0e0a", "#2c1a12", "#4a2a1a"), ground="#2a1a10", tint="amber")

_FL_OUT = "M0 -215 C14 -170 30 -148 56 -124 C100 -84 118 -30 106 28 C94 86 50 124 0 124 C-50 124 -94 86 -106 28 C-118 -30 -100 -84 -56 -124 C-30 -148 -14 -170 0 -215Z"

def _rostro_abuela(i, eyes="closed", mouth="calm"):
    """el rostro de la anciana dentro de la llama (centrado en (0,20), ~100 px de alto). {i}-ec ojos cerrados, {i}-eo abiertos, {i}-mo boca, {i}-mo2 boca abierta"""
    g = f'<g id="{i}-face"><path d="M-46 14 Q-54 -44 0 -48 Q54 -44 46 14 Q38 -22 0 -26 Q-38 -22 -46 14Z" fill="#fff6e6"/><circle cx="0" cy="-62" r="19" fill="#fff6e6"/>'
    g += '<ellipse cx="0" cy="22" rx="40" ry="50" fill="#ffd8a0" stroke="#e8801e" stroke-width="3"/><ellipse cx="-14" cy="6" rx="22" ry="26" fill="#fff0cc" opacity=".45"/>'
    g += '<path d="M-26 -8 Q-14 -14 -4 -9 M4 -9 Q14 -14 26 -8" stroke="#b5521a" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
    g += f'<g id="{i}-ec" opacity="{1 if eyes == "closed" else 0}"><path d="M-25 12 Q-15 21 -5 12" stroke="#6a2410" stroke-width="3.8" fill="none" stroke-linecap="round"/><path d="M5 12 Q15 21 25 12" stroke="#6a2410" stroke-width="3.8" fill="none" stroke-linecap="round"/></g>'
    g += (f'<g id="{i}-eo" opacity="{1 if eyes == "open" else 0}"><ellipse cx="-15" cy="13" rx="10" ry="7.5" fill="#fffbe8"/><ellipse cx="15" cy="13" rx="10" ry="7.5" fill="#fffbe8"/>'
          '<circle cx="-15" cy="13" r="4.2" fill="#3a1204"/><circle cx="15" cy="13" r="4.2" fill="#3a1204"/><circle cx="-13.6" cy="11.6" r="1.4" fill="#fff"/><circle cx="16.4" cy="11.6" r="1.4" fill="#fff"/></g>')
    g += '<path d="M0 16 Q-7 34 2 40" stroke="#c8601a" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M-33 26 q5 9 0 17 M33 26 q-5 9 0 17 M-18 -22 q18 -6 36 0" stroke="#c8601a" stroke-width="2.4" fill="none" opacity=".7"/>'
    g += f'<path id="{i}-mo" d="M-13 54 Q0 59 13 54" stroke="#8a2a10" stroke-width="3.8" fill="none" stroke-linecap="round" opacity="{0 if mouth == "open" else 1}"/>'
    g += f'<ellipse id="{i}-mo2" cx="0" cy="57" rx="11" ry="15" fill="#4a1004" opacity="{1 if mouth == "open" else 0}"/></g>'
    return g

def llama(i, p, x, y, s=1.0, flip=1, face=None, eyes="closed", mouth="calm", glow=True, r_glow=340, tongues=True):
    """la Candileja: bola de fuego con la punta hacia arriba. Núcleo en (0,0); punta en y≈-215, base en y≈124. face=None|'abuela'.
    ids: {i}-glow {i}-fa {i}-fb {i}-fc (capas, parpadean) {i}-tl {i}-tr (lenguas) {i}-face {i}-ec {i}-eo {i}-mo {i}-mo2. Úsala dentro de MV() (envoltorio sin transform) si la vas a mover."""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"><g id="{i}">'
    if glow: g += f'<g id="{i}-glow"><circle cx="0" cy="-20" r="{r_glow}" fill="url(#{p}-fire)"/></g>'
    if tongues:
        g += f'<g id="{i}-tl"><path d="M-92 -40 C-134 -98 -112 -152 -76 -200 C-74 -152 -50 -128 -44 -96Z" fill="{CD["o"]}"/></g>'
        g += f'<g id="{i}-tr"><path d="M92 -40 C134 -98 112 -152 76 -200 C74 -152 50 -128 44 -96Z" fill="{CD["o"]}"/></g>'
    g += f'<g id="{i}-fa"><path d="{_FL_OUT}" fill="{CD["o"]}"/></g>'
    g += f'<g id="{i}-fb"><g transform="translate(0,26) scale(.8)"><path d="{_FL_OUT}" fill="{CD["m"]}"/></g></g>'
    g += f'<g id="{i}-fc"><g transform="translate(0,48) scale(.58)"><path d="{_FL_OUT}" fill="{CD["i"]}"/></g></g>'
    if face == "abuela":
        g += f'<ellipse cx="0" cy="26" rx="58" ry="74" fill="{CD["c"]}" opacity=".9"/>' + _rostro_abuela(i, eyes, mouth)
    else:
        g += f'<ellipse cx="0" cy="40" rx="42" ry="58" fill="{CD["c"]}"/>'
    return g + '</g></g>'

def llama_chica(x, y, s=1.0, cls=None, col=None):
    """llamita (vela, fuego a los pies): base en (x,y), punta en y-110·s"""
    return (f'<g transform="translate({x},{y}) scale({s})"' + (f' class="{cls}"' if cls else "") +
            f'><path d="M0 -112 C10 -80 26 -62 26 -32 C26 -10 14 0 0 0 C-14 0 -26 -10 -26 -32 C-26 -62 -10 -80 0 -112Z" fill="{col or CD["m"]}"/>'
            f'<path d="M0 -76 C6 -56 15 -46 15 -26 C15 -10 8 0 0 0 C-8 0 -15 -10 -15 -26 C-15 -46 -6 -56 0 -76Z" fill="{CD["i"]}"/><ellipse cx="0" cy="-12" rx="7" ry="11" fill="{CD["c"]}"/></g>')

def luz_suelo(p, cx, cy, rx, ry, cls="lz", op=.8):
    """charco de luz del fuego sobre el suelo (elipse con degradado)"""
    return f'<g transform="translate({cx},{cy}) scale(1,{ry / rx:.4f})"><circle class="{p}-{cls}" cx="0" cy="0" r="{rx}" fill="url(#{p}-fire)" opacity="{op}"/></g>'

def brasas(p, n, seed, x0=0, x1=1080, y0=900, y1=1500, cls="emb", col="#ffb347"):
    """brasas que suben (clase .{p}-emb: anímalas con EMBERS())"""
    r = R(seed); out = []
    for k in range(n):
        x = r.uniform(x0, x1); y = r.uniform(y0, y1); rr = r.uniform(2.6, 6.4)
        out.append(f'<g class="{p}-{cls}"><circle cx="{x:.0f}" cy="{y:.0f}" r="{rr * 3:.1f}" fill="{col}" opacity=".28"/><circle cx="{x:.0f}" cy="{y:.0f}" r="{rr:.1f}" fill="#ffe7a0"/></g>')
    return "".join(out)

def corazon(x, y, s=1.0, col="#ff6a86", cls=None, rot=0):
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"' + (f' class="{cls}"' if cls else "") +
            f'><path d="M0 34 C-60 -6 -34 -50 0 -20 C34 -50 60 -6 0 34Z" fill="{col}"/><path d="M-22 -20 Q-34 -26 -36 -8" stroke="#fff" stroke-width="5" fill="none" opacity=".5" stroke-linecap="round"/></g>')

def jarra(x, y, s=1.0, rot=0, broken=False, col="#b5653a", dk="#7a3a1e"):
    """jarra de barro; broken=True la deja hecha pedazos en el suelo"""
    if not broken:
        return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><ellipse cx="0" cy="4" rx="46" ry="9" fill="#000" opacity=".28"/>'
                f'<path d="M-20 -118 Q-24 -100 -44 -80 C-60 -50 -52 -6 -34 0 L34 0 C52 -6 60 -50 44 -80 Q24 -100 20 -118Z" fill="{col}"/><ellipse cx="0" cy="-118" rx="22" ry="7" fill="{dk}"/>'
                f'<path d="M-30 -60 Q0 -48 30 -60" stroke="{dk}" stroke-width="5" fill="none"/><path d="M-36 -78 Q-44 -40 -30 -10" stroke="#fff" stroke-width="5" opacity=".25" fill="none" stroke-linecap="round"/></g>')
    sh = [(-46, -4, -20, 24), (-12, -2, 14, -30), (24, -6, -8, 40), (52, -2, 28, 14), (-28, -20, 12, -62), (6, -22, -34, 50)]
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="4" rx="80" ry="10" fill="#000" opacity=".25"/>' +
            "".join(f'<path d="M0 0 L{22 - k * 2} -6 L{8 + k} -26Z" transform="translate({a},{b}) rotate({c})" fill="{col if k % 2 else dk}"/>' for k, (a, b, c, _) in enumerate(sh)) + '</g>')

def moneda(x, y, s=1.0, rot=0, cls=None):
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"' + (f' class="{cls}"' if cls else "") +
            '><circle r="22" fill="#d8a82a"/><circle r="22" fill="none" stroke="#fff0a8" stroke-width="3" opacity=".7"/><circle r="14" fill="none" stroke="#a87a14" stroke-width="2.4"/><path d="M-6 -8 L6 8 M6 -8 L-6 8" stroke="#a87a14" stroke-width="2.6"/></g>')

def bolsa_monedas(x, y, s=1.0, rot=0):
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><ellipse cx="0" cy="4" rx="54" ry="9" fill="#000" opacity=".28"/>'
            '<path d="M-14 -88 Q-60 -40 -52 -4 Q0 12 52 -4 Q60 -40 14 -88Z" fill="#7a5a34"/><path d="M-16 -88 Q0 -76 16 -88" stroke="#3a2614" stroke-width="7" fill="none"/>'
            '<path d="M-14 -92 L-24 -112 M14 -92 L24 -112" stroke="#3a2614" stroke-width="6" stroke-linecap="round"/><circle cx="0" cy="-36" r="18" fill="#d8a82a"/><path d="M-6 -42 L6 -30 M6 -42 L-6 -30" stroke="#8a6414" stroke-width="3"/></g>')

def zzz(x, y, s=1.0, cls="zz", col="#dfe9ff"):
    return "".join(f'<text class="{cls}" x="{x + k * 34 * s:.0f}" y="{y - k * 44 * s:.0f}" font-family="Oswald,sans-serif" font-weight="700" font-size="{(48 + k * 16) * s:.0f}" fill="{col}" text-anchor="middle">Z</text>' for k in range(3))

def globo(x, y, w, h, text, tail=(0, 1), size=84, col="#fff7e6", ink="#2a1c14", i=None, rx=36, stroke="#2a1c14"):
    """globo de diálogo centrado en (x,y); tail=(dx_dir, dy_dir) hacia donde apunta la colita (-1/0/1). El texto lleva id {i}-tx"""
    tx = tail[0] * (w * .28); ty = tail[1] * (h / 2)
    ty2 = ty + tail[1] * 54; tx2 = tx + tail[0] * 40
    idg = f' id="{i}"' if i else ""
    return (f'<g{idg}><path d="M{tx - 22:.0f} {ty:.0f} L{tx2:.0f} {ty2:.0f} L{tx + 22:.0f} {ty:.0f}Z" transform="translate({x},{y})" fill="{col}" stroke="{stroke}" stroke-width="5" stroke-linejoin="round"/>'
            f'<rect x="{x - w / 2:.0f}" y="{y - h / 2:.0f}" width="{w}" height="{h}" rx="{rx}" fill="{col}" stroke="{stroke}" stroke-width="5"/>'
            f'<path d="M{tx - 16:.0f} {ty:.0f} L{tx + 16:.0f} {ty:.0f}" transform="translate({x},{y})" stroke="{col}" stroke-width="9"/>'
            f'<text id="{i or "gb"}-tx" x="{x}" y="{y + size * .34:.0f}" font-family="Oswald,sans-serif" font-weight="700" font-size="{size}" fill="{ink}" text-anchor="middle">{text}</text></g>')

def llave(x, y, s=1.0, rot=0, cls=None, col="#c9a24a", dk="#7a5a1a"):
    """llave antigua: aro a la izquierda, paletón a la derecha, centrada en (x,y)"""
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"' + (f' class="{cls}"' if cls else "") +
            f'><circle cx="-110" cy="0" r="44" fill="none" stroke="{col}" stroke-width="20"/><circle cx="-110" cy="0" r="44" fill="none" stroke="{dk}" stroke-width="4" opacity=".5"/>'
            f'<rect x="-70" y="-9" width="190" height="18" rx="6" fill="{col}"/><rect x="-70" y="-9" width="190" height="7" rx="3" fill="#fff" opacity=".25"/>'
            f'<path d="M84 9 L84 44 L104 44 L104 9Z M108 9 L108 32 L124 32 L124 9Z" fill="{col}"/><path d="M-110 -44 L-110 -30" stroke="#fff" stroke-width="5" opacity=".4"/></g>')

def cerradura(x, y, s=1.0, col="#2a2018", plate="#8a6a34"):
    """placa de cerradura con ojo de llave en (x,y)"""
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-58" y="-96" width="116" height="192" rx="26" fill="{plate}"/><rect x="-58" y="-96" width="116" height="192" rx="26" fill="none" stroke="#e8c878" stroke-width="5" opacity=".5"/>'
            f'<circle cx="-30" cy="-68" r="6" fill="#3a2a10"/><circle cx="30" cy="-68" r="6" fill="#3a2a10"/><circle cx="-30" cy="68" r="6" fill="#3a2a10"/><circle cx="30" cy="68" r="6" fill="#3a2a10"/>'
            f'<circle cx="0" cy="-12" r="19" fill="{col}"/><path d="M-9 -4 L-14 44 L14 44 L9 -4Z" fill="{col}"/></g>')

def finca(i, p, x, y, s=1.0, lit=True, wall="#efe4cf", roof="#a8452f", zocalo="#5f7fa0", door_col="#5a3a22", seed=3, interior="#ffb347"):
    """casa de finca campesina (muros blancos, zócalo azul, techo de teja, corredor). Puerta central que se abre/cierra: grupo {i}-door (escala X con transformOrigin '0% 50%'),
    interior {i}-in (luz cálida detrás), derrame de luz {i}-spill (opacity 0 de salida), ventanas {i}-win. Pies en (x,y), ancho ≈ 520, alto ≈ 350."""
    r = R(seed); o = f'<g class="{p}-house" transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="8" rx="300" ry="16" fill="#000" opacity=".3"/>'
    o += f'<rect x="-230" y="-230" width="460" height="230" fill="{wall}"/><rect x="-230" y="-46" width="460" height="46" fill="{zocalo}"/><rect x="-230" y="-232" width="460" height="10" fill="#000" opacity=".1"/>'
    o += f'<path d="M-282 -222 L-180 -332 L180 -332 L282 -222Z" fill="{roof}"/><path d="M-282 -222 L-180 -332 L-180 -318 L-266 -224Z" fill="#fff" opacity=".13"/>'
    for k in range(-6, 7): o += f'<path d="M{k * 42} -224 L{k * 28} -330" stroke="#000" stroke-opacity=".16" stroke-width="3"/>'
    o += f'<rect x="-282" y="-226" width="564" height="10" fill="#6a2a1e"/>'
    wc = "#ffd27a" if lit else "#27324a"
    for wx in (-168, 108):
        o += f'<rect x="{wx - 6}" y="-188" width="78" height="96" fill="#4a3320"/><rect id="{i}-win{(wx > 0) + 0}" x="{wx}" y="-182" width="66" height="84" fill="{wc}"/><path d="M{wx + 33} -182 L{wx + 33} -98 M{wx} -140 L{wx + 66} -140" stroke="#4a3320" stroke-width="5"/>'
        if lit: o += f'<circle cx="{wx + 33}" cy="-140" r="96" fill="url(#{p}-lamp)" opacity=".55"/>'
    o += f'<rect x="-50" y="-186" width="100" height="186" fill="#2a1a10"/><rect id="{i}-in" x="-44" y="-180" width="88" height="180" fill="{interior}" opacity=".0"/>'
    o += (f'<g id="{i}-door"><rect x="-44" y="-180" width="88" height="180" fill="{door_col}"/><path d="M-14 -180 L-14 0 M16 -180 L16 0" stroke="#000" stroke-opacity=".22" stroke-width="3"/>'
          f'<rect x="-44" y="-180" width="88" height="180" fill="none" stroke="#3a2412" stroke-width="5"/><circle cx="28" cy="-86" r="6" fill="#d8b36a"/><rect x="-40" y="-160" width="80" height="6" fill="#000" opacity=".12"/></g>')
    o += f'<path id="{i}-spill" d="M-44 0 L44 0 L190 150 L-190 150Z" fill="url(#{p}-fire)" opacity="0"/>'
    for k in (-196, 196): o += f'<path d="M{k - 16} -214 L{k + 16} -214 L{k + 11} -194 L{k - 11} -194Z" fill="#b5532f"/><circle cx="{k}" cy="-224" r="14" fill="{r.choice(["#e0457b", "#f2c14e", "#e86f3c"])}"/>'
    return o + '</g>'

def cuarto(p, wall="#4a2e1c", floor="#2a1a10", win="#0a1430", win_xy=(780, 480, 220, 300), planks=True, lamp=False):
    """interior de un cuarto de finca (pared de tablas, piso, ventana id {p}-win). El fondo ocupa los 1080×1920"""
    wx, wy, ww, wh = win_xy
    o = f'<rect width="1080" height="1920" fill="{wall}"/><rect y="1380" width="1080" height="540" fill="{floor}"/><rect y="1372" width="1080" height="14" fill="#000" opacity=".3"/>'
    if planks:
        for k in range(0, 1080, 90): o += f'<path d="M{k} 0 L{k} 1380" stroke="#000" stroke-opacity=".2" stroke-width="4"/>'
        for k in range(1380, 1920, 70): o += f'<path d="M0 {k} L1080 {k + 26}" stroke="#000" stroke-opacity=".16" stroke-width="3"/>'
    o += f'<rect x="{wx - 16}" y="{wy - 16}" width="{ww + 32}" height="{wh + 32}" fill="#2a1a10"/><rect id="{p}-win" x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="{win}"/>'
    o += f'<path d="M{wx + ww / 2} {wy} L{wx + ww / 2} {wy + wh} M{wx} {wy + wh / 2} L{wx + ww} {wy + wh / 2}" stroke="#2a1a10" stroke-width="8"/>'
    return o

def cama(i, p, x, y, s=1.0, who="abuela", cover="#7a3a4a", sheet="#e8dcc0", wood="#3a2412", asleep=True, flip=1):
    """cama de lado con una persona durmiendo: cabecera a la izquierda, almohada, cabeza (con moño blanco si who='abuela') y cobija. Pies de la cama en (x,y). Ancho ≈ 520."""
    g = f'<g transform="translate({x},{y}) scale({s * flip},{s})"><ellipse cx="0" cy="8" rx="290" ry="16" fill="#000" opacity=".35"/>'
    g += f'<rect x="-270" y="-250" width="30" height="250" rx="10" fill="{wood}"/><rect x="-278" y="-262" width="46" height="26" rx="10" fill="{wood}"/><rect x="250" y="-110" width="24" height="110" rx="8" fill="{wood}"/>'
    g += f'<rect x="-250" y="-120" width="506" height="48" rx="10" fill="{wood}"/><rect x="-250" y="-72" width="22" height="72" fill="{wood}"/><rect x="232" y="-72" width="22" height="72" fill="{wood}"/>'
    g += f'<rect x="-240" y="-168" width="486" height="56" rx="16" fill="{sheet}"/><ellipse cx="-170" cy="-186" rx="70" ry="30" fill="#f6efe0"/><path d="M-224 -192 Q-170 -214 -116 -192" stroke="#000" stroke-opacity=".1" stroke-width="4" fill="none"/>'
    skin = "#c98f6a" if who == "abuela" else "#cf9672"
    hair = "#f1f1f1" if who == "abuela" else "#1a1410"
    g += f'<g id="{i}-head"><circle cx="-168" cy="-222" r="44" fill="{skin}"/><path d="M-212 -226 Q-208 -274 -166 -268 Q-130 -262 -124 -232 Q-142 -250 -166 -246 Q-196 -250 -212 -226Z" fill="{hair}"/>'
    if who == "abuela": g += f'<circle cx="-198" cy="-272" r="19" fill="{hair}"/>'
    g += ('<path d="M-186 -218 Q-176 -210 -166 -218" stroke="#3a1a10" stroke-width="3.6" fill="none" stroke-linecap="round"/><path d="M-148 -216 Q-139 -209 -130 -216" stroke="#3a1a10" stroke-width="3.6" fill="none" stroke-linecap="round"/>'
          '<path d="M-168 -206 Q-163 -198 -156 -203" stroke="#a8603a" stroke-width="3" fill="none"/><path d="M-174 -190 Q-160 -184 -146 -190" stroke="#8a3a2a" stroke-width="3.4" fill="none" stroke-linecap="round"/></g>')
    g += f'<g id="{i}-cov"><path d="M-130 -216 Q-60 -250 40 -236 Q150 -222 250 -186 L250 -112 L-130 -112Z" fill="{cover}"/><path d="M-100 -208 Q-40 -232 30 -222" stroke="#fff" stroke-opacity=".22" stroke-width="6" fill="none"/>'
    g += f'<path d="M-130 -190 Q-60 -196 40 -196 Q150 -190 250 -170" stroke="#000" stroke-opacity=".16" stroke-width="5" fill="none"/><path d="M60 -230 Q70 -170 64 -112 M150 -218 Q160 -160 156 -112" stroke="#000" stroke-opacity=".14" stroke-width="5" fill="none"/></g></g>'
    return g

def mesita_vela(i, p, x, y, s=1.0, lit=True):
    """mesita de noche con una vela; la llama es {i}-fl (apágala con opacity 0)"""
    g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="8" rx="70" ry="10" fill="#000" opacity=".3"/><rect x="-54" y="-150" width="108" height="150" rx="8" fill="#4a2e1c"/><rect x="-54" y="-150" width="108" height="14" fill="#6a4426"/><rect x="-40" y="-110" width="80" height="56" rx="5" fill="#3a2412"/><circle cx="0" cy="-82" r="5" fill="#c9a24a"/>'
    g += '<rect x="-14" y="-206" width="28" height="56" rx="4" fill="#efe3c0"/><path d="M-14 -200 Q-4 -190 -14 -176" stroke="#cdbd96" stroke-width="3" fill="none"/>'
    if lit: g += f'<circle id="{i}-lg" cx="0" cy="-236" r="150" fill="url(#{p}-fire)" opacity=".8"/><g id="{i}-fl">{llama_chica(0, -206, .46)}</g>'
    return g + '</g>'

def tumba_cruz(x, y, s=1.0, col="#6a4a2a", cls=None):
    return (f'<g transform="translate({x},{y}) scale({s})"' + (f' class="{cls}"' if cls else "") + f'><ellipse cx="0" cy="6" rx="110" ry="14" fill="#000" opacity=".35"/><path d="M-90 4 Q0 -28 90 4 L80 18 L-80 18Z" fill="#241a14"/>'
            f'<rect x="-10" y="-210" width="20" height="214" fill="{col}"/><rect x="-62" y="-166" width="124" height="18" fill="{col}"/><path d="M-10 -210 L-10 0" stroke="#fff" stroke-opacity=".15" stroke-width="4"/></g>')

def hamaca(i, p, x, y, s=1.0, kid=True, col="#c9732a", seed=2):
    """hamaca colgada entre dos postes (x,y = centro del suelo). Con kid=True lleva un niño tumbado con el sombrero sobre la cara. Grupo balanceable {i}-sw (rotación con transformOrigin '50% 0%')"""
    g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="8" rx="300" ry="14" fill="#000" opacity=".28"/><rect x="-292" y="-300" width="22" height="304" rx="8" fill="#4a3320"/><rect x="270" y="-300" width="22" height="304" rx="8" fill="#4a3320"/>'
    g += f'<g id="{i}-sw"><path d="M-270 -280 Q0 -90 270 -280 L270 -262 Q0 -60 -270 -262Z" fill="{col}"/><path d="M-250 -266 Q0 -86 250 -266" stroke="#fff" stroke-width="4" stroke-dasharray="14 12" fill="none" opacity=".4"/>'
    g += '<path d="M-270 -290 L-292 -312 M270 -290 L292 -312" stroke="#2a1c10" stroke-width="5"/>'
    if kid:
        g += '<g transform="translate(0,-148)"><path d="M-110 -2 Q-6 22 104 -2 L100 -34 Q-6 -10 -106 -34Z" fill="#e8dcc0"/><ellipse cx="-70" cy="-34" rx="44" ry="26" fill="#cf9672"/>'
        g += '<path d="M-26 -40 Q34 -60 94 -40 L96 -8 Q34 -18 -26 -8Z" fill="#4a3a30"/><ellipse cx="-92" cy="-44" rx="40" ry="14" fill="#e6cc9c" transform="rotate(-8 -92 -44)"/><path d="M-126 -50 Q-92 -78 -56 -52" fill="#e6cc9c"/></g>'
    return g + '</g></g>'


# =====================================================================================================================
# KIT · EL CURA SIN CABEZA (episodio 8)
# =====================================================================================================================
def cura(i, p, x, y, s=1.0, flip=1, tint=None, face="front", head=False, state="calm", skin="#d9c3a5", hair="#cfcfcf",
         sot="#191b29", lite="#2d3148", rim="#6a7aaa", shadow=True, tongue=False, mist=True, collar="#f4f1e6"):
    """El cura (≈ 300 px a s=1, pies en (0,0)). Sotana negra hasta el suelo, fajín y zapatos. head=False: la sotana acaba en un CUELLO VACÍO (aro blanco + hueco oscuro + bruma {i}-mist).
    head=True: el párroco en vida (cabeza con rig {i}-head/{i}-eyes/{i}-mouth; tongue=True saca la lengua {i}-tg).
    Rig: {i}-pos > {i} > {i}-lL {i}-lR (zapatos) · {i}-body ({i}-hem = bajo de la sotana) · {i}-aL {i}-aR (mangas anchas)."""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    if shadow: g += '<ellipse cx="0" cy="3" rx="86" ry="13" fill="#000" opacity=".34"/>'
    shoe = '<rect x="-12" y="0" width="24" height="20" rx="8" fill="#0a0b12"/><ellipse cx="4" cy="22" rx="19" ry="8" fill="#0a0b12"/>'
    g += limb(f"{i}-lL", -24, -22, shoe) + limb(f"{i}-lR", 24, -22, shoe)
    g += f'<g id="{i}-body"><path d="M-44 -222 Q0 -242 44 -222 L52 -150 L60 -92 L-60 -92 L-52 -150Z" fill="{sot}"/>'
    g += f'<path d="M-18 -216 Q-26 -150 -36 -94 M22 -216 Q28 -150 38 -94" stroke="{lite}" stroke-width="5" fill="none" opacity=".7"/>'
    g += f'<path d="M-44 -222 L-52 -150 L-60 -92" stroke="{rim}" stroke-width="3.4" fill="none" opacity=".5" stroke-linecap="round"/>'
    g += f'<g id="{i}-hem"><path d="M-60 -94 L60 -94 L88 -4 Q0 12 -88 -4Z" fill="{sot}"/>'
    g += f'<path d="M-22 -92 Q-32 -44 -48 -6 M20 -92 Q32 -44 50 -6 M-2 -92 L-2 -2" stroke="{lite}" stroke-width="5" fill="none" opacity=".7"/>'
    g += f'<path d="M-60 -94 L-88 -4" stroke="{rim}" stroke-width="3.4" fill="none" opacity=".5" stroke-linecap="round"/><path d="M-88 -4 Q0 12 88 -4" stroke="#000" stroke-width="5" fill="none" opacity=".35"/></g>'
    g += '<path d="M-54 -132 Q0 -118 54 -132 L56 -112 Q0 -98 -56 -112Z" fill="#0b0c14"/><path d="M26 -116 L40 -52 L24 -56Z" fill="#0b0c14"/>'
    g += "".join(f'<circle cx="0" cy="{yy}" r="3.2" fill="#07080e"/>' for yy in (-212, -194, -176, -158, -140))
    if not head:
        g += f'<ellipse cx="0" cy="-232" rx="28" ry="10.5" fill="{collar}"/><ellipse cx="0" cy="-234" rx="22" ry="7.5" fill="#04050a"/><path d="M-22 -234 Q0 -227 22 -234" fill="#0d0f1c" opacity=".9"/>'
    g += '</g>'
    # brazos (mangas anchas, manos pálidas)
    arm = (f'<path d="M-15 -6 Q-23 40 -28 88 L28 88 Q23 40 15 -6Z" fill="{sot}"/><path d="M8 -4 Q15 40 22 88 L28 88 Q23 40 15 -6Z" fill="{lite}" opacity=".65"/>'
           f'<path d="M-28 88 L28 88" stroke="#000" stroke-opacity=".45" stroke-width="5"/><rect x="-9" y="82" width="18" height="28" rx="9" fill="{skin}"/><circle cx="0" cy="112" r="13" fill="{skin}"/>'
           f'<ellipse cx="-7" cy="123" rx="3.8" ry="7.5" fill="{skin}"/><ellipse cx="0" cy="125" rx="3.8" ry="8.5" fill="{skin}"/><ellipse cx="7" cy="123" rx="3.8" ry="7.5" fill="{skin}"/><ellipse cx="12" cy="110" rx="4" ry="8" fill="{skin}" transform="rotate(-25 12 110)"/>')
    g += limb(f"{i}-aL", -44, -212, arm) + limb(f"{i}-aR", 44, -212, arm)
    if not head and mist:
        g += (f'<g id="{i}-mist" filter="url(#{p}-soft)"><ellipse cx="-6" cy="-262" rx="20" ry="28" fill="#9fb4e8" opacity=".16"/><ellipse cx="10" cy="-292" rx="17" ry="26" fill="#9fb4e8" opacity=".12"/>'
              f'<ellipse cx="-2" cy="-324" rx="14" ry="22" fill="#9fb4e8" opacity=".09"/></g>')
    if head:
        g += f'<rect x="-14" y="-246" width="28" height="26" rx="6" fill="{skin}"/><rect x="-16" y="-242" width="32" height="14" rx="3" fill="{collar}"/><rect x="-5" y="-240" width="10" height="9" fill="#cfc9b4"/>'
        g += f'<g transform="translate(0,-270)"><g id="{i}-head"><ellipse cx="-45" cy="4" rx="8" ry="12" fill="{skin}"/><ellipse cx="45" cy="4" rx="8" ry="12" fill="{skin}"/>'
        g += f'<ellipse cx="0" cy="0" rx="45" ry="49" fill="{skin}"/><ellipse cx="0" cy="0" rx="45" ry="49" fill="url(#{p}-skin)"/>'
        g += f'<path d="M-46 -2 Q-50 -34 -34 -46 Q-38 -22 -37 4Z M46 -2 Q50 -34 34 -46 Q38 -22 37 4Z" fill="{hair}"/><path d="M-26 -42 Q0 -56 26 -42" stroke="#fff" stroke-opacity=".3" stroke-width="5" fill="none"/>'
        if face == "back": g += f'<ellipse cx="0" cy="-2" rx="46" ry="50" fill="{skin}"/><path d="M-46 -2 Q-50 -40 0 -46 Q50 -40 46 -2 Q40 30 0 34 Q-40 30 -46 -2Z" fill="{hair}" opacity=".9"/>'
        else:
            g += f'<circle cx="-28" cy="14" r="8" fill="#e0786a" opacity=".3"/><circle cx="28" cy="14" r="8" fill="#e0786a" opacity=".3"/><path d="M-3.5 4 Q0 13 3.5 4" stroke="#000" stroke-opacity=".28" stroke-width="2.8" fill="none" stroke-linecap="round"/>'
            g += f'<g id="{i}-eyes">{eyes_svg(state, 0)}</g>' + brows_svg(state, "#cfcfcf") + f'<g id="{i}-mouth">{mouth_svg(state)}</g>'
            g += '<path d="M-36 -2 q4 6 0 12 M36 -2 q-4 6 0 12" stroke="#000" stroke-opacity=".16" stroke-width="2.4" fill="none"/>'
            if tongue: g += f'<g id="{i}-tg"><path d="M-9 32 Q-12 78 0 86 Q12 78 9 32Z" fill="#d6606c"/><path d="M0 38 L0 70" stroke="#a83a46" stroke-width="3"/></g>'
        g += '</g></g>'
    return g + '</g></g>'


def campana(i, p, x, y, s=1.0, tint=None, beam=True, flip=1, bronze="#b98a3a", dark="#6a4814", lite="#f0cf7a"):
    """campana de bronce colgada de un yugo: el pivote es (x,y). Rig: {i} (balanceo: rotación con svgOrigin '0 0') y {i}-cl (badajo: svgOrigin '0 120'). Alto ≈ 250 px a s=1."""
    g = f'<g transform="translate({x},{y}) scale({s*flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + '>'
    if beam: g += '<rect x="-190" y="-34" width="380" height="30" rx="5" fill="#3a2614"/><rect x="-190" y="-34" width="380" height="9" fill="#6a4426" opacity=".6"/>'
    g += f'<g id="{i}"><rect x="-74" y="-26" width="148" height="30" rx="7" fill="#4a3320"/><rect x="-74" y="-26" width="148" height="9" rx="4" fill="#7a5430" opacity=".7"/>'
    g += f'<path d="M-24 4 L24 4 C30 50 40 92 74 150 C92 182 100 198 106 216 Q0 240 -106 216 C-100 198 -92 182 -74 150 C-40 92 -30 50 -24 4Z" fill="{bronze}"/>'
    g += f'<path d="M-24 4 L-30 50 C-40 92 -58 130 -80 168 C-92 190 -100 204 -106 216 L-84 218 C-76 190 -62 150 -44 108 C-34 78 -28 40 -24 4Z" fill="{lite}" opacity=".5"/>'
    g += f'<path d="M24 4 C30 50 40 92 74 150 C92 182 100 198 106 216 L84 218 C70 170 52 120 38 80 C30 50 26 30 24 4Z" fill="{dark}" opacity=".45"/>'
    g += f'<path d="M-38 112 Q0 124 38 112 M-72 160 Q0 176 72 160" stroke="{dark}" stroke-width="6" fill="none" opacity=".8"/><ellipse cx="0" cy="216" rx="106" ry="15" fill="{dark}"/><ellipse cx="0" cy="217" rx="92" ry="9" fill="#2a1a08"/>'
    g += f'<g id="{i}-cl"><path d="M0 120 L0 218" stroke="#3a2a14" stroke-width="7"/><circle cx="0" cy="232" r="16" fill="#5a4018"/><circle cx="-5" cy="227" r="5" fill="{lite}" opacity=".5"/></g></g></g>'
    return g


def campanario(i, p, x, y, s=1.0, wall="#2a3350", roof="#1a1824", rim="#6a7aaa", lit=False, cross="#10131c"):
    """torre de la iglesia con el campanario abierto y la campana dentro ({i}-b es la campana, ver campana()). Pies en (x,y); ≈ 820 px de alto a s=1."""
    g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="8" rx="180" ry="18" fill="#000" opacity=".35"/>'
    g += f'<rect x="-116" y="-620" width="232" height="620" fill="{wall}"/><rect x="62" y="-620" width="54" height="620" fill="{rim}" opacity=".16"/><rect x="-116" y="-620" width="22" height="620" fill="#000" opacity=".16"/>'
    for yy in range(-40, -440, -44): g += f'<path d="M-116 {yy} L116 {yy}" stroke="#000" stroke-opacity=".16" stroke-width="3"/>'
    for k, yy in enumerate(range(-76, -440, -44)):
        for xx in (-60 + (k % 2) * 40, 20 + (k % 2) * 40): g += f'<path d="M{xx} {yy} L{xx} {yy - 44}" stroke="#000" stroke-opacity=".1" stroke-width="3"/>'
    wl = "#ffd27a" if lit else "#0a0e1a"
    for yy in (-130, -270):
        g += f'<path d="M-14 {yy} L-14 {yy - 54} Q0 {yy - 74} 14 {yy - 54} L14 {yy}Z" fill="{wl}"/>' + (f'<circle cx="0" cy="{yy - 30}" r="60" fill="url(#{p}-lamp)" opacity=".55"/>' if lit else "")
    g += f'<path d="M-62 -456 L-62 -540 Q-62 -604 0 -604 Q62 -604 62 -540 L62 -456Z" fill="#04060c"/>'
    g += campana(f"{i}-b", p, 0, -590, .6, beam=True)
    g += f'<path d="M-62 -456 L-62 -540 Q-62 -604 0 -604 Q62 -604 62 -540 L62 -456" fill="none" stroke="#000" stroke-opacity=".5" stroke-width="10"/><path d="M-72 -456 L-72 -542 Q-72 -616 0 -616 Q72 -616 72 -542 L72 -456" fill="none" stroke="{rim}" stroke-opacity=".28" stroke-width="5"/>'
    g += f'<rect x="-134" y="-640" width="268" height="26" fill="{wall}"/><rect x="-134" y="-640" width="268" height="8" fill="{rim}" opacity=".22"/><rect x="-128" y="-456" width="256" height="16" fill="{wall}"/>'
    g += f'<path d="M-138 -640 L0 -776 L138 -640Z" fill="{roof}"/><path d="M0 -776 L138 -640 L96 -640Z" fill="{rim}" opacity=".14"/>'
    for k in range(-4, 5): g += f'<path d="M{k * 30} -642 L{k * 8} -770" stroke="#000" stroke-opacity=".2" stroke-width="3"/>'
    g += f'<path d="M0 -776 L0 -840 M-22 -814 L22 -814" stroke="{cross}" stroke-width="9" stroke-linecap="round"/>'
    return g + '</g>'


def iglesia_int(p, dawn=False, seed=4, nave="#1c2238", wood="#2e1c10", cand=True):
    """interior de la iglesia en perspectiva (1080×1920): nave, bancas, alfombra, altar con cruz y candelabros (llamas = clase .{p}-cd), vitrales (.{p}-vit). dawn=True: luz de amanecer entrando por los vitrales."""
    F_, CAM_, VX, VY = 600, 2.3, 540, 810
    pr = lambda X, Y, Z: (VX + F_ * X / Z, VY + F_ * (CAM_ - Y) / Z)
    def q(pts, fill, extra=""): return f'<path d="M{" L".join(f"{a:.1f} {b:.1f}" for a, b in pts)}Z" fill="{fill}" {extra}/>'
    wall = "#2a3250" if not dawn else "#5a5a6a"; floor = "#161a2a" if not dawn else "#3a3440"; ceil = "#10142a" if not dawn else "#3a3a4e"
    o = f'<rect width="1080" height="1920" fill="#06080f"/>'
    o += q([(-40, -40), (1120, -40), (1120, 209), (820, 520), (260, 520), (-40, 209)], ceil)
    o += q([(-40, 209), (260, 520), (260, 1100), (-40, 1411)], wall) + q([(1120, 209), (820, 520), (820, 1100), (1120, 1411)], wall, 'opacity=".9"')
    o += q([(260, 520), (820, 520), (820, 1100), (260, 1100)], "#222a46" if not dawn else "#4a4a5e")
    o += q([(-40, 1411), (260, 1100), (820, 1100), (1120, 1411), (1120, 1960), (-40, 1960)], floor)
    for X in (-2.2, 2.2):                               # pilastras y arcos de las paredes
        for Z in (1.45, 2.45, 3.45, 4.45):
            o += q([pr(X, 0, Z), pr(X, 0, Z + .26), pr(X, 4.57, Z + .26), pr(X, 4.57, Z)], "#3a4468" if not dawn else "#7a7a8a", 'opacity=".55"')
    for k in range(-5, 6): o += f'<path d="M{VX + k * 60} 1100 L{VX + k * 240} 1960" stroke="#000" stroke-opacity=".28" stroke-width="3"/>'
    for Z in (1.35, 1.6, 1.95, 2.45, 3.1, 3.9, 4.6): a = pr(-2.2, 0, Z); b = pr(2.2, 0, Z); o += f'<path d="M{a[0]:.0f} {a[1]:.0f} L{b[0]:.0f} {b[1]:.0f}" stroke="#000" stroke-opacity=".3" stroke-width="3"/>'
    # vitrales (arco alto en cada pared) + rayos de luz
    cols = ["#d94a4a", "#e0a82e", "#3a6ad9", "#3aa86a"]
    for side in (-1, 1):
        for zk, Zc in enumerate((2.0, 3.2)):
            X = side * 2.2; za, zb = Zc - .38, Zc + .38
            w = [pr(X, 1.9, za), pr(X, 1.9, zb), pr(X, 3.5, zb), pr(X, 3.5, za)]
            o += q(w, "#0a1430" if not dawn else "#ffe7b0", f'class="{p}-vit"')
            for kk in range(4):
                zz = za + (zb - za) * kk / 4; zz2 = za + (zb - za) * (kk + 1) / 4
                o += q([pr(X, 1.9, zz), pr(X, 1.9, zz2), pr(X, 3.5, zz2), pr(X, 3.5, zz)], cols[(kk + zk) % 4], f'class="{p}-vit" opacity="{.55 if not dawn else .8}"')
            top = pr(X, 3.5, Zc); o += q([pr(X, 3.5, za), pr(X, 3.5, zb), (top[0] - side * 12, top[1] - 50)], "#2a3250", 'opacity=".9"')
            o += q(w, "none", 'stroke="#10142a" stroke-width="7"')
            if dawn:
                fl = [pr(X * .3, 0, za + .4), pr(X * .3, 0, zb + 1.5)]
                o += q([pr(X, 1.9, za), pr(X, 1.9, zb), pr(X * .1, 0, zb + 1.6), pr(X * .1, 0, za + 1.2)], "#ffe3a0", f'class="{p}-ray" opacity=".16"')
    # fondo: altar
    o += q([pr(-1.7, 0, 4.7), pr(1.7, 0, 4.7), pr(1.9, 0, 4.2), pr(-1.9, 0, 4.2)], "#3a2a22")
    o += q([pr(-.55, 0, 1.3), pr(.55, 0, 1.3), pr(.38, 0, 4.7), pr(-.38, 0, 4.7)], "#5a1a22") + q([pr(-.55, 0, 1.3), pr(-.5, 0, 1.3), pr(-.34, 0, 4.7), pr(-.38, 0, 4.7)], "#d8b04a", 'opacity=".7"')
    a1, a2 = pr(-1.0, 1.1, 4.55), pr(1.0, 0, 4.55)
    o += f'<rect x="{a1[0]:.0f}" y="{a1[1]:.0f}" width="{a2[0] - a1[0]:.0f}" height="{a2[1] - a1[1]:.0f}" fill="{"#e8dcc0" if dawn else "#b9ae94"}"/><rect x="{a1[0]:.0f}" y="{a1[1]:.0f}" width="{a2[0] - a1[0]:.0f}" height="7" fill="#d8b04a"/>'
    cx, cy0 = pr(0, 2.0, 4.7)[0], pr(0, 2.0, 4.7)[1]; cb = pr(0, 4.2, 4.7)[1]
    o += f'<circle cx="{cx:.0f}" cy="{(cy0 + cb) / 2:.0f}" r="150" fill="url(#{p}-lamp)" opacity=".55"/><rect x="{cx - 11:.0f}" y="{cb:.0f}" width="22" height="{cy0 - cb + 40:.0f}" fill="#4a3320"/><rect x="{cx - 64:.0f}" y="{cb + 52:.0f}" width="128" height="20" fill="#4a3320"/>'
    if cand:
        for X in (-1.45, 1.45):
            bx, by = pr(X, 0, 4.45); tx, ty = pr(X, 1.45, 4.45)
            o += f'<rect x="{bx - 6:.0f}" y="{ty:.0f}" width="12" height="{by - ty:.0f}" fill="#c9a24a"/><ellipse cx="{bx:.0f}" cy="{by:.0f}" rx="26" ry="8" fill="#c9a24a"/>'
            o += f'<circle class="{p}-cd" cx="{tx:.0f}" cy="{ty - 24:.0f}" r="95" fill="url(#{p}-lamp)" opacity=".9"/><path class="{p}-cd" d="M{tx:.0f} {ty - 50:.0f} Q{tx + 10:.0f} {ty - 24:.0f} {tx:.0f} {ty - 6:.0f} Q{tx - 10:.0f} {ty - 24:.0f} {tx:.0f} {ty - 50:.0f}Z" fill="#ffd77a"/>'
    # bancas (de lejos a cerca)
    for Z0 in (4.35, 3.75, 3.15, 2.65, 2.2, 1.8, 1.5):
        for side in (-1, 1):
            Xa, Xb = sorted((side * .6, side * 2.0)); dz = .34
            o += q([pr(Xa, .5, Z0), pr(Xb, .5, Z0), pr(Xb, 1.16, Z0), pr(Xa, 1.16, Z0)], wood)
            o += q([pr(Xa, 1.16, Z0), pr(Xb, 1.16, Z0), pr(Xb, 1.16, Z0 + dz * .35), pr(Xa, 1.16, Z0 + dz * .35)], "#5a3a20")
            o += q([pr(Xa, .5, Z0), pr(Xb, .5, Z0), pr(Xb, .5, Z0 - dz), pr(Xa, .5, Z0 - dz)], "#241408", 'opacity=".9"')
            o += q([pr(Xa, 0, Z0), pr(Xb, 0, Z0), pr(Xb, .5, Z0), pr(Xa, .5, Z0)], "#150c06")
    return o


def penitente(i, p, x, y, s=1.0, flip=1, tint=None, col="#0e0f18", rim="#6a7aaa"):
    """penitente de perfil con mantilla negra, inclinada hacia la rejilla (mira a la derecha con flip=1). Pies/rodillas en (x,y); ≈ 330 px de alto. Rig {i}-pos > {i} > {i}-head"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    g += f'<path d="M-70 0 Q-76 -120 -40 -200 Q0 -232 40 -200 Q64 -150 60 0Z" fill="{col}"/><path d="M-40 -200 Q0 -232 40 -200" stroke="{rim}" stroke-width="3" fill="none" opacity=".5"/>'
    g += f'<g id="{i}-head" transform="translate(28,-246)"><path d="M-50 40 Q-60 -40 -10 -54 Q46 -52 54 -6 Q50 30 40 56Z" fill="{col}"/>'
    g += f'<ellipse cx="30" cy="8" rx="20" ry="26" fill="#d9ad86"/><path d="M-6 -30 Q30 -52 54 -14 Q46 -2 30 -10 Q10 -34 -6 -30Z" fill="{col}"/><circle cx="40" cy="-2" r="2.6" fill="#1a1410"/><path d="M26 20 Q38 26 48 20" stroke="#7a3a2a" stroke-width="3" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M-50 40 Q-60 -40 -10 -54" stroke="{rim}" stroke-width="3" fill="none" opacity=".5"/></g>'
    g += f'<path d="M20 -110 Q60 -100 82 -126 L92 -112 Q66 -80 20 -86Z" fill="{col}"/><circle cx="92" cy="-120" r="10" fill="#d9ad86"/></g></g>'
    return g


def confesionario(i, p, x, y, s=1.0, lit=True, wood="#3a2412", lite="#6a4426"):
    """confesionario de madera (≈ 560 × 640 px a s=1; pies en (x,y)): cabina central con cortina roja {i}-cur y lámpara, dos cabinas laterales con rejilla {i}-lat. Interior lateral visible (hueco oscuro {i}-lo / {i}-ro)."""
    g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="10" rx="330" ry="22" fill="#000" opacity=".35"/>'
    g += f'<rect x="-290" y="-420" width="580" height="420" fill="{wood}"/><rect x="-290" y="-420" width="580" height="14" fill="{lite}" opacity=".7"/>'
    for sd in (-1, 1):                                  # cabinas laterales (abiertas, oscuras)
        g += f'<rect x="{sd * 195 - 75}" y="-370" width="150" height="360" fill="#07060a" id="{i}-{"l" if sd < 0 else "r"}o"/><rect x="{sd * 195 - 75}" y="-370" width="150" height="360" fill="none" stroke="{lite}" stroke-width="8"/>'
        g += f'<path d="M{sd * 195 - 75} -370 Q{sd * 195} -400 {sd * 195 + 75} -370" fill="{wood}" stroke="{lite}" stroke-width="6"/>'
    g += f'<rect x="-92" y="-440" width="184" height="440" fill="#4a2e1c"/><rect x="-92" y="-440" width="184" height="12" fill="{lite}"/>'
    g += f'<rect x="-70" y="-380" width="140" height="372" fill="#2a1a0e"/><g id="{i}-cur"><rect x="-64" y="-374" width="128" height="362" fill="#6a1c26"/><path d="M-32 -374 L-32 -12 M0 -374 L0 -12 M32 -374 L32 -12" stroke="#000" stroke-opacity=".25" stroke-width="5"/></g>'
    for sd in (-1, 1):                                  # rejillas a ambos lados de la cabina central
        g += f'<g id="{i}-lat{"l" if sd < 0 else "r"}"><rect x="{sd * 112 - 22}" y="-290" width="44" height="110" fill="#0a0608"/>' + "".join(f'<path d="M{sd * 112 - 22} {-290 + k * 22} L{sd * 112 + 22} {-290 + k * 22} M{sd * 112 - 22 + k * 11} -290 L{sd * 112 - 22 + k * 11} -180" stroke="#8a6a3a" stroke-width="3"/>' for k in range(1, 5)) + f'<rect x="{sd * 112 - 22}" y="-290" width="44" height="110" fill="none" stroke="{lite}" stroke-width="5"/></g>'
    g += f'<path d="M-130 -440 L0 -520 L130 -440Z" fill="{wood}"/><path d="M-130 -440 L0 -520 L0 -500 L-110 -442Z" fill="{lite}" opacity=".5"/><path d="M0 -520 L0 -560 M-14 -544 L14 -544" stroke="#c9a24a" stroke-width="5" stroke-linecap="round"/>'
    if lit: g += f'<circle cx="0" cy="-470" r="120" fill="url(#{p}-lamp)" opacity=".7"/><rect x="-9" y="-482" width="18" height="24" rx="4" fill="#ffd77a"/>'
    for k in range(-3, 4): g += f'<path d="M{k * 80} -410 L{k * 80} -16" stroke="#000" stroke-opacity=".12" stroke-width="3"/>'
    return g + '</g>'


def chisme(x, y, s=1.0, cls="bb", col="#fff7e6", ink="#2a1c14", rot=0, dots=True, tail=-1):
    """globo de chisme: burbuja con tres puntos (…) y colita. Centrada en (x,y); ≈ 150×100 px a s=1."""
    d = '<circle cx="-30" cy="-4" r="8" fill="#2a1c14"/><circle cx="0" cy="-4" r="8" fill="#2a1c14"/><circle cx="30" cy="-4" r="8" fill="#2a1c14"/>' if dots else ""
    return (f'<g class="{cls}" transform="translate({x},{y}) rotate({rot}) scale({s})"><path d="M{tail * 30 - 16} 34 L{tail * 54} 68 L{tail * 30 + 14} 34Z" fill="{col}" stroke="{ink}" stroke-width="5" stroke-linejoin="round"/>'
            f'<rect x="-72" y="-44" width="144" height="86" rx="40" fill="{col}" stroke="{ink}" stroke-width="5"/><path d="M{tail * 30 - 12} 38 L{tail * 30 + 10} 38" stroke="{col}" stroke-width="9"/>{d}</g>')


def candado(i, p, x, y, s=1.0, col="#d8a82a", dk="#8a6414", open_=False):
    """candado dorado (≈ 260×320 px a s=1; centro del cuerpo en (x,y)). Rig {i}-bd (cuerpo) y {i}-sh (arco: súbelo/bájalo con y para abrir/cerrar; open_=True lo dibuja arriba)."""
    up = -54 if open_ else 0
    g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="118" rx="120" ry="14" fill="#000" opacity=".3"/>'
    g += f'<g id="{i}-sh"><g transform="translate(0,{up})"><path d="M-62 -40 L-62 -104 Q-62 -168 0 -168 Q62 -168 62 -104 L62 -40" stroke="#c8c8d0" stroke-width="26" fill="none" stroke-linecap="butt"/><path d="M-62 -40 L-62 -104 Q-62 -168 0 -168" stroke="#fff" stroke-width="7" fill="none" opacity=".4"/></g></g>'
    g += f'<g id="{i}-bd"><rect x="-110" y="-44" width="220" height="164" rx="26" fill="{col}"/><rect x="-110" y="-44" width="220" height="40" rx="22" fill="#fff" opacity=".22"/><rect x="-110" y="76" width="220" height="44" rx="22" fill="{dk}" opacity=".45"/>'
    g += f'<rect x="-110" y="-44" width="220" height="164" rx="26" fill="none" stroke="{dk}" stroke-width="6"/><circle cx="0" cy="22" r="20" fill="#2a1a08"/><path d="M-8 28 L-14 76 L14 76 L8 28Z" fill="#2a1a08"/>'
    g += f'<circle cx="-84" cy="-18" r="6" fill="{dk}"/><circle cx="84" cy="-18" r="6" fill="{dk}"/><circle cx="-84" cy="96" r="6" fill="{dk}"/><circle cx="84" cy="96" r="6" fill="{dk}"/></g></g>'
    return g


def puerta_c(i, p, x, y, s=1.0, wall="#2a3350", stone="#3a4468", door="#4a2e1c", inner="", lit=False, interior="#ffb347", rim="#6a7aaa"):
    """puerta colonial grande en su muro (≈ 520×760 px a s=1; pies en (x,y) al centro). Rig: {i}-door (hoja: escala X con transformOrigin '0% 50%'), {i}-in (interior detrás, opacity),
    {i}-kn (aldaba), {i}-dlt (línea de luz bajo la puerta). `inner` = SVG que se ve a través del hueco (entre el interior y la hoja)."""
    g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="10" rx="300" ry="18" fill="#000" opacity=".35"/>'
    g += f'<rect x="-260" y="-760" width="520" height="760" fill="{wall}"/><rect x="170" y="-760" width="90" height="760" fill="{rim}" opacity=".12"/>'
    for yy in range(-720, 0, 70): g += f'<path d="M-260 {yy} L260 {yy}" stroke="#000" stroke-opacity=".14" stroke-width="3"/>'
    g += f'<path d="M-140 0 L-140 -440 Q-140 -560 0 -560 Q140 -560 140 -440 L140 0Z" fill="{stone}"/><path d="M-116 0 L-116 -436 Q-116 -534 0 -534 Q116 -534 116 -436 L116 0Z" fill="#07060a"/>'
    g += f'<path d="M-116 0 L-116 -436 Q-116 -534 0 -534 Q116 -534 116 -436 L116 0Z" fill="{interior}" id="{i}-in" opacity="{.9 if lit else 0}"/>'
    g += f'<clipPath id="{i}-oc"><path d="M-116 0 L-116 -436 Q-116 -534 0 -534 Q116 -534 116 -436 L116 0Z"/></clipPath><g clip-path="url(#{i}-oc)">{inner}'
    g += (f'<g id="{i}-door"><path d="M-116 0 L-116 -436 Q-116 -534 0 -534 Q116 -534 116 -436 L116 0Z" fill="{door}"/><path d="M-58 -540 L-58 0 M0 -540 L0 0 M58 -540 L58 0" stroke="#000" stroke-opacity=".3" stroke-width="4"/>'
          f'<path d="M-116 -300 L116 -300 M-116 -120 L116 -120" stroke="#1a1008" stroke-width="12"/>' + "".join(f'<circle cx="{xx}" cy="{yy}" r="5" fill="#9a8a6a"/>' for xx in (-90, -30, 30, 90) for yy in (-300, -120)) +
          f'<g id="{i}-kn"><circle cx="0" cy="-210" r="26" fill="none" stroke="#9a8a6a" stroke-width="9"/><rect x="-9" y="-248" width="18" height="22" rx="4" fill="#9a8a6a"/></g></g></g>')
    g += f'<path d="M-116 0 L-116 -436 Q-116 -534 0 -534 Q116 -534 116 -436 L116 0" fill="none" stroke="#000" stroke-opacity=".5" stroke-width="8"/><rect x="-180" y="-8" width="360" height="22" rx="4" fill="{stone}"/><rect x="-150" y="-30" width="300" height="24" rx="4" fill="{stone}" opacity=".8"/>'
    g += f'<rect id="{i}-dlt" x="-112" y="-10" width="224" height="6" fill="#ffd27a" opacity="0"/>'
    return g + '</g>'


def fachada(i, p, x, y, s=1.0, wall="#3a4468", roof="#2a1a24", trim="#6a7aaa", inner="", lit=True, glow="#ffb347", door="#4a2e1c", pots=True, shut="#2e5a4a"):
    """fachada colonial de dos pisos (≈ 620 × 980 px a s=1; pies en (x,y) al centro). Ventana alta (hueco 190×230 centrado en (0,-545)): `inner` se ve a través (recortado al hueco), luz {i}-in,
    persianas {i}-shL/{i}-shR, repisa con macetas. Puerta baja {i}-door (hoja con transformOrigin '0% 50%'), aldaba {i}-kn y luz bajo la puerta {i}-dlt."""
    g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="10" rx="360" ry="20" fill="#000" opacity=".35"/>'
    g += f'<rect x="-310" y="-900" width="620" height="900" fill="{wall}"/><rect x="214" y="-900" width="96" height="900" fill="{trim}" opacity=".13"/><rect x="-310" y="-900" width="26" height="900" fill="#000" opacity=".14"/>'
    g += f'<rect x="-310" y="-470" width="620" height="16" fill="{trim}" opacity=".3"/><rect x="-310" y="-70" width="620" height="70" fill="#000" opacity=".16"/>'
    g += f'<path d="M-350 -896 L-290 -990 L290 -990 L350 -896Z" fill="{roof}"/><path d="M-350 -896 L-290 -990 L-290 -972 L-330 -898Z" fill="{trim}" opacity=".15"/><rect x="-350" y="-904" width="700" height="14" fill="#000" opacity=".3"/>'
    for k in range(-7, 8): g += f'<path d="M{k * 42} -992 L{k * 46} -898" stroke="#000" stroke-opacity=".18" stroke-width="3"/>'
    # ventana alta
    g += f'<rect x="-112" y="-684" width="224" height="278" fill="#2a1a10"/><rect x="-95" y="-660" width="190" height="230" fill="#0a0608"/><rect id="{i}-in" x="-95" y="-660" width="190" height="230" fill="{glow}" opacity="{.8 if lit else 0}"/>'
    g += f'<clipPath id="{i}-wc"><rect x="-95" y="-660" width="190" height="230"/></clipPath><g clip-path="url(#{i}-wc)">{inner}</g>'
    g += f'<rect x="-112" y="-428" width="224" height="26" rx="4" fill="{trim}" opacity=".55"/><rect x="-112" y="-428" width="224" height="8" fill="#fff" opacity=".12"/>'
    g += f'<path d="M-95 -660 L-95 -430 M95 -660 L95 -430" stroke="#2a1a10" stroke-width="4" opacity="0"/>'
    g += f'<g id="{i}-shL"><rect x="-204" y="-668" width="88" height="262" fill="{shut}"/><path d="M-196 -650 L-124 -650 M-196 -600 L-124 -600 M-196 -550 L-124 -550 M-196 -500 L-124 -500 M-196 -450 L-124 -450" stroke="#000" stroke-opacity=".3" stroke-width="5"/><rect x="-204" y="-668" width="88" height="262" fill="none" stroke="#1a2a22" stroke-width="5"/></g>'
    g += f'<g id="{i}-shR"><rect x="116" y="-668" width="88" height="262" fill="{shut}"/><path d="M124 -650 L196 -650 M124 -600 L196 -600 M124 -550 L196 -550 M124 -500 L196 -500 M124 -450 L196 -450" stroke="#000" stroke-opacity=".3" stroke-width="5"/><rect x="116" y="-668" width="88" height="262" fill="none" stroke="#1a2a22" stroke-width="5"/></g>'
    if pots:
        for k, c in enumerate(("#e0457b", "#f2c14e", "#e86f3c")):
            xx = -70 + k * 70; g += f'<path d="M{xx - 20} -428 L{xx + 20} -428 L{xx + 15} -462 L{xx - 15} -462Z" fill="#b5532f"/><circle cx="{xx}" cy="-478" r="17" fill="{c}"/><circle cx="{xx - 15}" cy="-468" r="11" fill="#3d8a4a"/><circle cx="{xx + 14}" cy="-470" r="10" fill="#3d8a4a"/>'
    # ventanitas con reja a los lados de la puerta
    for sd in (-1, 1):
        g += f'<rect x="{sd * 215 - 45}" y="-290" width="90" height="120" fill="#2a1a10"/><rect x="{sd * 215 - 36}" y="-282" width="72" height="104" fill="#0a0608"/>' + "".join(f'<path d="M{sd * 215 - 36 + k * 18} -282 L{sd * 215 - 36 + k * 18} -178" stroke="#6a5a3a" stroke-width="4"/>' for k in range(1, 4))
    # puerta baja
    g += f'<rect x="-118" y="-400" width="236" height="400" fill="#1a1008"/><rect x="-104" y="-388" width="208" height="388" fill="#07060a"/><rect id="{i}-dlt" x="-104" y="-8" width="208" height="8" fill="#ffd27a" opacity="0"/>'
    g += (f'<g id="{i}-door"><rect x="-104" y="-388" width="208" height="388" fill="{door}"/><path d="M-52 -388 L-52 0 M0 -388 L0 0 M52 -388 L52 0" stroke="#000" stroke-opacity=".3" stroke-width="4"/>'
          f'<path d="M-104 -280 L104 -280 M-104 -110 L104 -110" stroke="#1a1008" stroke-width="12"/>' + "".join(f'<circle cx="{xx}" cy="{yy}" r="5" fill="#9a8a6a"/>' for xx in (-80, -26, 26, 80) for yy in (-280, -110)) +
          f'<g id="{i}-kn"><circle cx="0" cy="-200" r="22" fill="none" stroke="#9a8a6a" stroke-width="8"/><rect x="-8" y="-234" width="16" height="20" rx="4" fill="#9a8a6a"/></g></g>')
    g += f'<rect x="-118" y="-400" width="236" height="400" fill="none" stroke="{trim}" stroke-opacity=".5" stroke-width="10"/><rect x="-150" y="-14" width="300" height="20" rx="4" fill="{trim}" opacity=".5"/><rect x="-124" y="-34" width="248" height="22" rx="4" fill="{trim}" opacity=".4"/>'
    return g + '</g>'


def corazon_roto(i, x, y, s=1.0, col="#ff6a86"):
    """corazón grande partido por una grieta en zigzag: mitades {i}-hl y {i}-hr (sepáralas/rótalas con GSAP, svgOrigin en la grieta) y la grieta {i}-cr (opacity 0 de salida). Centro en (x,y), ≈ 240 px de ancho a s=1."""
    h = 'M0 70 C-130 -20 -84 -104 0 -44 C84 -104 130 -20 0 70Z'
    zz = 'M0 -120 L10 -70 L-10 -30 L12 8 L-8 40 L2 90'
    g = f'<g transform="translate({x},{y}) scale({s})"><clipPath id="{i}-cl"><path d="M-140 -130 L0 -130 L10 -70 L-10 -30 L12 8 L-8 40 L2 90 L-140 90Z"/></clipPath><clipPath id="{i}-cr2"><path d="M0 -130 L140 -130 L140 90 L2 90 L-8 40 L12 8 L-10 -30 L10 -70Z"/></clipPath>'
    g += f'<g id="{i}-hl"><g clip-path="url(#{i}-cl)"><path d="{h}" fill="{col}"/><path d="M-60 -46 Q-84 -56 -90 -28" stroke="#fff" stroke-width="9" fill="none" opacity=".5" stroke-linecap="round"/></g></g>'
    g += f'<g id="{i}-hr"><g clip-path="url(#{i}-cr2)"><path d="{h}" fill="{col}"/><path d="M60 -50 Q84 -56 90 -30" stroke="#000" stroke-width="9" fill="none" opacity=".14" stroke-linecap="round"/></g></g>'
    g += f'<path id="{i}-cr" d="{zz}" stroke="#fff6e6" stroke-width="7" fill="none" stroke-linejoin="round" opacity="0"/></g>'
    return g


# =========================================================== KIT · EL HOMBRE CAIMÁN (ep. 9)
CA_BODY = "#17361f"; CA_DK = "#0b1d12"; CA_BELLY = "#a3b070"; CA_RIM = "#5a9a62"; CA_SCUTE = "#2c6a3c"

def cabeza_h(i, p, face="front", state="calm", skin="#c98f6a", hair="#1a1410", mustache=True, look=0, wet=True, eyes=True):
    """cabeza de hombre (origen = centro de la cabeza, ~92x98 px). face: front | side (mira a +x). ids: {i}-head > {i}-eyes {i}-mouth"""
    g = f'<g id="{i}-head"><ellipse cx="-46" cy="4" rx="8" ry="12" fill="{skin}"/>' + (f'<ellipse cx="46" cy="4" rx="8" ry="12" fill="{skin}"/>' if face == "front" else "")
    g += f'<ellipse cx="0" cy="0" rx="46" ry="49" fill="{skin}"/><ellipse cx="0" cy="0" rx="46" ry="49" fill="url(#{p}-skin)"/>'
    if face == "front":
        g += '<circle cx="-29" cy="14" r="8" fill="#e0786a" opacity=".3"/><circle cx="29" cy="14" r="8" fill="#e0786a" opacity=".3"/>'
        g += '<ellipse cx="0" cy="10" rx="5.5" ry="4.5" fill="#000" opacity=".14"/><path d="M-3.5 4 Q0 13 3.5 4" stroke="#000" stroke-opacity=".28" stroke-width="2.8" fill="none" stroke-linecap="round"/>'
        if eyes: g += f'<g id="{i}-eyes">{eyes_svg(state, look)}</g>'
        g += brows_svg(state) + f'<g id="{i}-mouth">{mouth_svg(state)}</g>'
        if mustache: g += f'<path d="M-17 20 Q-8 11 0 17 Q8 11 17 20 Q8 27 0 22 Q-8 27 -17 20Z" fill="{hair}"/>'
    else:
        mo = '<path d="M24 30 Q34 24 42 30" stroke="#6a2a22" stroke-width="3.4" fill="none" stroke-linecap="round"/>' if state == "sad" else '<path d="M26 28 Q34 32 40 28" stroke="#6a2a22" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
        g += (f'<g id="{i}-eyes"><ellipse cx="26" cy="-2" rx="11" ry="14" fill="#fbf8f2"/><circle cx="{30 + look}" cy="-2" r="6" fill="#1a1410"/><circle cx="{32 + look}" cy="-5" r="2" fill="#fff"/></g>'
              f'<path d="M18 {-24 if state != "sad" else -20} Q30 {-31 if state != "sad" else -30} 40 {-25 if state != "sad" else -32}" stroke="#2a1c14" stroke-width="4" fill="none" stroke-linecap="round"/>'
              f'<ellipse cx="46" cy="10" rx="6" ry="5" fill="{skin}"/><circle cx="14" cy="14" r="8" fill="#e0786a" opacity=".28"/>{mo}')
        if mustache: g += f'<path d="M30 20 Q40 14 51 20 Q42 26 30 22Z" fill="{hair}"/>'
    g += f'<path d="M-49 -6 Q-52 -62 0 -64 Q52 -62 49 -6 Q42 -34 0 -36 Q-42 -34 -49 -6Z" fill="{hair}"/>'
    if wet: g += '<path d="M-30 -50 Q-4 -62 26 -52" stroke="#fff" stroke-opacity=".22" stroke-width="5" fill="none"/>'
    return g + '</g>'

def _pata_ca(x, y, col, claw="#d8d0b0"):
    return (f'<g transform="translate({x},{y})"><path d="M-22 0 Q-34 24 -26 48 Q-38 54 -32 66 L-16 62 L-9 71 L1 62 L17 67 L19 52 Q32 24 22 0Z" fill="{col}"/>'
            f'<path d="M-30 62 l-5 8 M-9 70 l-3 8 M1 62 l1 9 M17 66 l6 7" stroke="{claw}" stroke-width="3.2" stroke-linecap="round"/></g>')

def caiman(i, p, x, y, s=1.0, flip=1, tint=None, head="caiman", state="calm", eyes=True, shadow=True, sub=None, skin="#c98f6a", hair="#1a1410", scutes=True, kid=False):
    """caimán de perfil mirando a +x (≈ 790 px de largo, pies/barriga en y=0). head: caiman | human.
    ids: {i}-pos > {i} > {i}-tail {i}-head {i}-jaw {i}-eyes (caimán) | {i}-hh-head (humana) {i}-lf {i}-lb. sub = línea de agua local (solo se ve lo de arriba)."""
    B, DK, BE, RIM = CA_BODY, CA_DK, CA_BELLY, CA_RIM
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"{_tn(p, tint)}><g id="{i}">'
    if sub is not None: g += f'<clipPath id="{i}-wl"><rect x="-900" y="-700" width="1900" height="{700 + sub}"/></clipPath><g clip-path="url(#{i}-wl)">'
    elif shadow: g += '<ellipse cx="-30" cy="3" rx="340" ry="16" fill="#000" opacity=".38"/>'
    g += f'<g id="{i}-lb">' + _pata_ca(-130, -52, DK) + '</g>' + f'<g id="{i}-lf">' + _pata_ca(128, -52, DK) + '</g>'
    # cola
    tp = [(0, -24), (-90, -46), (-230, -34), (-360, 28)]
    g += f'<g transform="translate(-205,-82)"><g id="{i}-tail"><path d="M0 -24 C-90 -46 -230 -34 -360 28 C-230 4 -90 22 0 24Z" fill="{B}"/>'
    g += f'<path d="M0 8 C-90 12 -230 6 -350 26 C-230 14 -90 18 0 18Z" fill="{BE}" opacity=".45"/>'
    for k in range(1, 12):
        t = k / 12; px, py = bez(tp[0], tp[1], tp[2], tp[3], t); h = 17 * (1 - t) + 4
        g += f'<path d="M{px - 8:.0f} {py + 2:.0f} L{px:.0f} {py - h:.0f} L{px + 8:.0f} {py + 2:.0f}Z" fill="{CA_SCUTE}"/>'
    for k in range(2, 10): g += f'<path d="M{-k * 33} {-12 - (9 - k) * 2} l-6 34" stroke="#000" stroke-opacity=".2" stroke-width="7"/>'
    g += '</g></g>'
    # torso
    g += f'<path d="M-205 -102 C-120 -134 60 -130 190 -104 C208 -90 208 -70 190 -56 C130 -30 -40 -26 -205 -58Z" fill="{B}"/>'
    g += f'<path d="M190 -56 C130 -30 -40 -26 -205 -58 C-120 -46 40 -50 190 -66Z" fill="{BE}" opacity=".8"/>'
    g += "".join(f'<path d="M{k * 34 - 30} -122 l-12 52" stroke="#000" stroke-opacity=".22" stroke-width="9" stroke-linecap="round"/>' for k in range(-4, 5))
    g += f'<path d="M-200 -100 C-120 -132 60 -128 186 -103" stroke="{RIM}" stroke-width="3.4" fill="none" opacity=".7"/>'
    if scutes:
        for k in range(0, 17):
            px = -190 + k * 23; t = (px + 205) / 395; py = bez((-205, -102), (-120, -134), (60, -130), (190, -104), t)[1]
            g += f'<path d="M{px - 9} {py + 4:.0f} L{px} {py - 17:.0f} L{px + 9} {py + 4:.0f}Z" fill="{CA_SCUTE}"/><path d="M{px - 9} {py + 4:.0f} L{px} {py - 17:.0f}" stroke="{RIM}" stroke-width="1.6" opacity=".7"/>'
    g += f'<g id="{i}-lb2">' + _pata_ca(-112, -50, B) + '</g>' + f'<g id="{i}-lf2">' + _pata_ca(146, -50, B) + '</g>'
    if head == "caiman":
        g += f'<g transform="translate(184,-82)"><g id="{i}-head"><g transform="translate(-6,16)"><g id="{i}-jaw"><path d="M0 0 L226 -2 C200 14 120 26 30 24 L-10 18Z" fill="{DK}"/><path d="M40 20 C120 24 200 12 224 0 C190 8 110 16 40 14Z" fill="{BE}" opacity=".6"/>'
        g += "".join(f'<path d="M{x0} 0 l5 -13 l5 13Z" fill="#f4efe0"/>' for x0 in range(96, 214, 22)) + '</g></g>'
        g += f'<path d="M-16 -22 C30 -44 90 -40 140 -27 C190 -22 214 -16 224 -6 L226 10 C200 16 120 18 30 18 L-16 18Z" fill="{B}"/>'
        g += f'<path d="M-10 -22 C30 -42 90 -38 138 -26" stroke="{RIM}" stroke-width="3" fill="none" opacity=".7"/>'
        g += "".join(f'<path d="M{x0} 14 l5 14 l5 -14Z" fill="#f4efe0"/>' for x0 in range(110, 214, 22))
        g += f'<ellipse cx="214" cy="-14" rx="13" ry="9" fill="{DK}"/><circle cx="218" cy="-15" r="3" fill="#000"/><ellipse cx="68" cy="-36" rx="26" ry="16" fill="{B}"/><path d="M44 -38 Q68 -54 92 -38" stroke="{RIM}" stroke-width="3" fill="none" opacity=".7"/>'
        g += "".join(f'<circle cx="{90 + k * 22}" cy="{-33 - k}" r="3.4" fill="{CA_SCUTE}"/>' for k in range(5))
        if eyes: g += (f'<g id="{i}-eyes"><circle cx="72" cy="-32" r="38" fill="#ffd44a" opacity=".3" filter="url(#{p}-glow)"/><ellipse cx="72" cy="-32" rx="13" ry="8.5" fill="#ffe27a"/>'
                       '<ellipse cx="72" cy="-32" rx="2.8" ry="8" fill="#1a1006"/><path d="M58 -36 Q72 -45 87 -36" stroke="#000" stroke-opacity=".5" stroke-width="3" fill="none"/></g>')
        g += '</g></g>'
    else:
        g += f'<path d="M92 -116 C150 -124 192 -132 212 -156 L292 -148 C292 -108 238 -72 168 -46 L100 -50Z" fill="{skin}"/><path d="M212 -156 L292 -148 C292 -108 238 -72 200 -58Z" fill="#000" opacity=".14"/>'
        g += "".join(f'<ellipse cx="{118 + k * 19}" cy="{-96 - k * 8 + (k % 2) * 14}" rx="{11 - k}" ry="{7 - k * .5:.1f}" fill="{CA_SCUTE}" opacity="{.95 - k * .12:.2f}"/>' for k in range(6))
        g += f'<g transform="translate(252,-186) rotate(-4) scale({1.12 if kid else 1.3})"><g id="{i}-hh">' + cabeza_h(f"{i}-hh", p, "side", state, skin, hair, not kid, 0, True, eyes) + '</g></g>'
    if sub is not None: g += '</g>'
    return g + '</g></g>'

def hc_busto(i, p, x, y, s=1.0, flip=1, tint=None, state="calm", skin="#c98f6a", hair="#1a1410", eyes=True, arms=True):
    """el Hombre Caimán de frente, asomando del agua (origen = línea de agua). ids: {i}-pos > {i} > {i}-hh-head {i}-hh-eyes"""
    B, RIM = CA_BODY, CA_RIM
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"{_tn(p, tint)}><g id="{i}">'
    g += f'<path d="M-250 0 Q-230 -120 -120 -160 L0 -176 L120 -160 Q230 -120 250 0Z" fill="{B}"/><path d="M-250 0 Q-230 -120 -120 -160" stroke="{RIM}" stroke-width="4" fill="none" opacity=".6"/>'
    g += "".join(f'<path d="M{-210 + k * 60} {-60 - (1 - abs(k - 3.5) / 3.5) * 70:.0f} l8 -26 l8 26Z" fill="{CA_SCUTE}"/>' for k in range(8))
    if arms:
        for sx in (-1, 1): g += f'<g transform="translate({sx * 200},-18)"><path d="M{-30 * sx} 0 Q{-6 * sx} 28 {10 * sx} 20 L{54 * sx} 30 L{58 * sx} 14 L{30 * sx} -14Z" fill="{CA_DK}"/><path d="M{40 * sx} 30 l{10 * sx} 8 M{50 * sx} 22 l{12 * sx} 4 M{26 * sx} 28 l{6 * sx} 10" stroke="#d8d0b0" stroke-width="3.4" stroke-linecap="round"/></g>'
    g += f'<path d="M-36 -176 L-44 -128 Q0 -100 44 -128 L36 -176Z" fill="{skin}"/><path d="M-44 -128 Q0 -100 44 -128" stroke="#000" stroke-opacity=".25" stroke-width="3" fill="none"/>'
    g += "".join(f'<ellipse cx="{k * 14}" cy="{-120 + abs(k) * 3}" rx="8" ry="5" fill="{CA_SCUTE}"/>' for k in range(-2, 3))
    g += f'<g transform="translate(0,-232) scale(1.22)">' + cabeza_h(f"{i}-hh", p, "front", state, skin, hair, True, 0, True, eyes) + '</g>'
    return g + '</g></g>'

def frasco(i, p, x, y, s=1.0, rot=0, liq="#7fe05a", glow=True, sym=None, level=.62, cork=True):
    """frasco de cristal con corcho y líquido que brilla (≈ 190 px de alto, base en y=0). sym: caiman | hombre | None. ids: {i} (grupo) {i}-liq {i}-gl"""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}">'
    if glow: g += f'<radialGradient id="{i}-gg"><stop offset="0" stop-color="{liq}" stop-opacity=".85"/><stop offset=".55" stop-color="{liq}" stop-opacity=".28"/><stop offset="1" stop-color="{liq}" stop-opacity="0"/></radialGradient><circle id="{i}-gl" cx="0" cy="-70" r="190" fill="url(#{i}-gg)" opacity=".6"/>'
    body = 'M-14 -150 L-14 -122 C-66 -104 -58 -22 -46 -6 Q0 10 46 -6 C58 -22 66 -104 14 -122 L14 -150Z'
    top = -122 + (1 - level) * 118
    g += f'<clipPath id="{i}-cp"><path d="{body}"/></clipPath><path d="{body}" fill="#cfe6ee" opacity=".16"/>'
    g += f'<g clip-path="url(#{i}-cp)"><path id="{i}-liq" d="M-80 {top:.0f} Q-40 {top - 8:.0f} 0 {top:.0f} T80 {top:.0f} L80 20 L-80 20Z" fill="{liq}" opacity=".92"/><ellipse cx="-22" cy="-36" rx="9" ry="30" fill="#fff" opacity=".28"/></g>'
    g += f'<path d="{body}" fill="none" stroke="#e9f6ff" stroke-width="3.4" opacity=".6"/><path d="M-30 -96 Q-42 -60 -36 -24" stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none" opacity=".5"/>'
    if sym:
        g += '<rect x="-34" y="-84" width="68" height="40" rx="5" fill="#e8d6a0" opacity=".95"/>'
        if sym == "caiman": g += '<path d="M-26 -62 Q-6 -72 14 -64 L28 -60 L16 -56 Q-4 -52 -22 -54 L-30 -48 L-28 -58Z" fill="#2c5a38"/><circle cx="6" cy="-66" r="2" fill="#ffd44a"/>'
        else: g += '<circle cx="0" cy="-71" r="8" fill="#8a5a38"/><path d="M-14 -46 Q-12 -62 0 -62 Q12 -62 14 -46Z" fill="#8a5a38"/>'
    if cork: g += '<rect x="-17" y="-182" width="34" height="34" rx="6" fill="#a8743a"/><path d="M-12 -176 l24 0 M-13 -166 l26 0 M-12 -156 l24 0" stroke="#5a3a1a" stroke-width="2.4" opacity=".6"/><rect x="-17" y="-182" width="12" height="34" rx="5" fill="#fff" opacity=".12"/>'
    return g + '</g></g>'

def brujo(i, p, x, y, s=1.0, flip=1, tint=None, face="front", state="calm", staff=True):
    """brujo anciano: sombrero ancho con pluma, barba larga, poncho, collares de huesos y bastón con calavera. Mismo rig que person()."""
    hx = -270
    ext = (f'<g transform="translate(0,{hx})"><path d="M-32 22 Q-38 70 -10 108 Q0 118 10 108 Q38 70 32 22 Q0 40 -32 22Z" fill="#e8e8e8"/><path d="M-14 56 Q0 76 14 56 M-8 80 Q0 96 8 80" stroke="#aaa" stroke-width="3" fill="none"/>'
           f'<ellipse cx="0" cy="-36" rx="98" ry="19" fill="#1a1218"/><path d="M-52 -38 Q-56 -96 0 -98 Q56 -96 52 -38Z" fill="#241a22"/><rect x="-52" y="-58" width="104" height="13" fill="#7a2e44"/>'
           f'<path d="M30 -70 Q70 -118 96 -92 Q64 -96 40 -62Z" fill="#c43a3a"/><path d="M34 -68 Q68 -108 90 -92" stroke="#ffd44a" stroke-width="3" fill="none"/>'
           f'<ellipse cx="0" cy="-36" rx="98" ry="19" fill="none" stroke="#3a2a36" stroke-width="3"/></g>')
    ext += ('<g><path d="M-40 -226 Q0 -170 40 -226" stroke="#e8d8b0" stroke-width="5" fill="none" stroke-dasharray="2 12" stroke-linecap="round"/>'
            + "".join(f'<path d="M{k*15} {-190 + abs(k) * -4 + 24 - abs(k)*0} l-3 16 l6 0Z" fill="#f4efe0"/>' for k in range(-2, 3)) + '</g>')
    if staff:
        ext += ('<g transform="translate(112,-120)"><rect x="-5" y="-250" width="10" height="260" rx="4" fill="#4a3320"/><path d="M-5 -150 l10 0" stroke="#2a1a0e" stroke-width="3"/>'
                '<ellipse cx="0" cy="-268" rx="22" ry="20" fill="#e8dfc4"/><rect x="-11" y="-252" width="22" height="12" rx="3" fill="#e8dfc4"/><circle cx="-8" cy="-270" r="5" fill="#1a1410"/><circle cx="8" cy="-270" r="5" fill="#1a1410"/>'
                '<path d="M-3 -255 l3 -6 l3 6Z" fill="#1a1410"/><path d="M-14 -226 q-12 20 -4 40 M14 -226 q12 20 4 40" stroke="#c43a3a" stroke-width="4" fill="none"/></g>')
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#a97555", shirt="#6a3a2a", pants="#2a2018", poncho=("#7a3a22", "#e0b24a"), flip=flip, tint=tint, old=True, ext=ext)

def banista(i, p, x, y, s=1.0, flip=1, tint=None, hair="#1a1410", hairstyle="long", face="front", state="calm", lift=0):
    """mujer en el agua, solo cabeza y hombros sobre la línea de agua (y=0); se baña de lejos. ids: {i}-pos > {i}-b-head/-aL/-aR…"""
    sc = .62
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"{_tn(p, tint)}><clipPath id="{i}-c"><rect x="-200" y="-640" width="400" height="640"/></clipPath><g clip-path="url(#{i}-c)">'
    g += person(f"{i}b", p, 0, 146 * sc, sc, "woman", face, state, hat=False, hair=hair, shirt="#e8d8b8", skirt="#7a3a4a", hairstyle=hairstyle, shadow=False, flower=None) + '</g>'
    g += '<path d="M-82 0 Q0 12 82 0" stroke="#dff0ff" stroke-opacity=".55" stroke-width="4" fill="none" stroke-linecap="round"/>'
    return g + '</g>'

def batea(x, y, s=1.0, rot=0, col="#6a4426"):
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><ellipse cx="0" cy="0" rx="74" ry="22" fill="{col}"/><ellipse cx="0" cy="-4" rx="62" ry="15" fill="#2a190d"/>'
            f'<ellipse cx="0" cy="-3" rx="56" ry="11" fill="#e8dcc0" opacity=".85"/><path d="M-74 0 Q0 30 74 0" stroke="#000" stroke-opacity=".3" stroke-width="4" fill="none"/></g>')

def buchon(p, x, y, s=1.0, cls="bu", col="#1f5a34", hl="#4f9a5a", flor="#b48ae0"):
    """lirio/buchón de agua (hojas redondas lustrosas y una espiga lila). Origen = línea de agua."""
    g = f'<g class="{p}-{cls}" transform="translate({x},{y}) scale({s})">'
    for k, (dx, dy, rx, ry) in enumerate(((-52, 0, 46, 15), (50, 2, 44, 14), (0, -8, 40, 14), (-20, 8, 34, 11), (28, 10, 32, 10))):
        g += f'<ellipse cx="{dx}" cy="{dy}" rx="{rx}" ry="{ry}" fill="{col}"/><path d="M{dx - rx * .6:.0f} {dy - 3} Q{dx} {dy - ry:.0f} {dx + rx * .6:.0f} {dy - 3}" stroke="{hl}" stroke-width="2.6" fill="none" opacity=".7"/>'
    g += f'<path d="M4 -8 L4 -44" stroke="{col}" stroke-width="4"/>' + "".join(f'<ellipse cx="{4 + (k % 2) * 5 - 2}" cy="{-50 - k * 9}" rx="9" ry="6" fill="{flor}"/>' for k in range(4))
    return g + '</g>'

def manglar(p, x, y, s=1.0, col="#07180f", rim="#2f6a46", cls="mg", roots=7):
    """mangle: tronco con raíces zancudas en arco hasta el agua (y) y copa arriba"""
    g = f'<g class="{p}-{cls}" transform="translate({x},{y}) scale({s})">'
    for k in range(roots):
        a = -330 + k * (660 / (roots - 1)); top = -260 - (k % 3) * 36
        g += f'<path d="M{a * .22:.0f} {top} Q{a * .8:.0f} {top * .55:.0f} {a:.0f} 0" stroke="{col}" stroke-width="{11 + (k % 2) * 4}" fill="none" stroke-linecap="round"/><path d="M{a * .22 + 3:.0f} {top} Q{a * .8 + 3:.0f} {top * .55:.0f} {a + 3:.0f} 0" stroke="{rim}" stroke-width="2" fill="none" opacity=".55"/>'
    g += f'<path d="M-30 -230 Q-24 -380 -14 -520 L26 -520 Q30 -380 36 -230Z" fill="{col}"/><circle cx="4" cy="-560" r="150" fill="{col}"/><circle cx="-130" cy="-520" r="96" fill="{col}"/><circle cx="140" cy="-520" r="104" fill="{col}"/>'
    g += f'<path d="M-100 -590 Q4 -690 120 -600" stroke="{rim}" stroke-width="5" fill="none" opacity=".5"/>'
    return g + '</g>'

def ceiba(p, x, y, s=1.0, col="#07130d", rim="#2a5a40", cls="ce"):
    """ceiba monumental: contrafuertes en la base, tronco alto y copa en sombrilla"""
    g = f'<g class="{p}-{cls}" transform="translate({x},{y}) scale({s})">'
    g += f'<path d="M-150 0 Q-90 -40 -50 -220 L-40 -560 L40 -560 L52 -220 Q96 -40 160 0Z" fill="{col}"/><path d="M-50 -220 Q-70 -80 -150 0 M52 -220 Q80 -80 160 0" stroke="{rim}" stroke-width="3" fill="none" opacity=".4"/>'
    g += f'<path d="M-30 -560 Q-200 -640 -330 -600 M30 -560 Q200 -650 340 -610 M0 -560 Q4 -700 -40 -760" stroke="{col}" stroke-width="30" fill="none" stroke-linecap="round"/>'
    for cx, cy, rx, ry in ((-300, -640, 190, 82), (-110, -740, 230, 92), (150, -730, 220, 90), (320, -640, 180, 80), (10, -650, 260, 72)):
        g += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{col}"/>'
    g += f'<path d="M-380 -680 Q-250 -760 -90 -800 M60 -800 Q240 -770 380 -690" stroke="{rim}" stroke-width="4" fill="none" opacity=".4"/>'
    return g + '</g>'

def ojos_h(p, i, x, y, s=1.0, state="calm", look=0, skin="#b07a55", hat=True):
    """cabeza de hombre con sombrero que espía (centro de la cabeza en x,y; la escena tapa la mitad de abajo con juncos). ids: {i}-pos > {i} > {i}-eyes"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s})"><g id="{i}">'
    g += cabeza_h(i, p, "front", state, skin, "#1a1410", True, look, False)
    g += f'<ellipse cx="0" cy="8" rx="52" ry="56" fill="#02100f" opacity=".28"/>'
    if hat: g += '<path d="M-48 -34 Q-52 -92 0 -94 Q52 -92 48 -34Z" fill="#e6cc9c"/><rect x="-48" y="-52" width="96" height="12" fill="#3a2a1c"/><ellipse cx="0" cy="-34" rx="92" ry="17" fill="#cdb07a"/><ellipse cx="0" cy="-34" rx="92" ry="17" fill="none" stroke="#a8884e" stroke-width="3"/>'
    return g + '</g></g>'

def sandalias(x, y, s=1.0, rot=0, col="#8a5a30"):
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">'
    for dx, r in ((-34, -8), (34, 6)):
        g += (f'<g transform="translate({dx},0) rotate({r})"><ellipse cx="0" cy="0" rx="22" ry="58" fill="#2a190d" opacity=".35" transform="translate(4,6)"/><path d="M-20 -50 Q0 -64 20 -50 L24 40 Q0 62 -24 40Z" fill="{col}"/>'
              f'<path d="M-16 -30 Q0 -10 16 -30 M-18 4 Q0 24 18 4" stroke="#3a2412" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M-20 -50 Q0 -64 20 -50" stroke="#c89a62" stroke-width="3" fill="none" opacity=".6"/></g>')
    return g + '</g>'

def gota(x, y, s=1.0, col="#7fe05a", cls=None, rot=0, op=1):
    c = f' class="{cls}"' if cls else ""
    return (f'<g{c} transform="translate({x},{y}) rotate({rot}) scale({s})" opacity="{op}"><path d="M0 -26 C14 -6 18 4 18 12 A18 18 0 0 1 -18 12 C-18 4 -14 -6 0 -26Z" fill="{col}"/>'
            '<ellipse cx="-6" cy="8" rx="4" ry="7" fill="#fff" opacity=".5"/></g>')

def nube_p(p, cx, cy, n=9, seed=3, col="#8fe86a", cls="np", rmin=40, rmax=110, spread=150):
    """bruma de poción: círculos suaves (se animan con escala/opacidad). Cada uno en su <g translate> para que GSAP no pise la posición."""
    r = R(seed); g = f'<g filter="url(#{p}-blur)">'
    for k in range(n):
        g += f'<g transform="translate({cx + r.randint(-spread, spread)},{cy + r.randint(-spread // 2, spread // 2)})"><circle class="{p}-{cls}" cx="0" cy="0" r="{r.randint(rmin, rmax)}" fill="{col}" opacity="0"/></g>'
    return g + '</g>'

def estela(p, x, y, s=1.0, cls="wk", col="#dff0ff", flip=1):
    """estela en V que deja algo que nada hacia +x (origen = punta de la nariz)"""
    g = f'<g class="{p}-{cls}" transform="translate({x},{y}) scale({s * flip},{s})" opacity=".7">'
    for k in range(3): g += f'<path d="M{-30 - k * 70} {-4 - k * 8} L{-200 - k * 120} {-36 - k * 26} M{-30 - k * 70} {4 + k * 8} L{-200 - k * 120} {36 + k * 26}" stroke="{col}" stroke-opacity="{.5 - k * .12:.2f}" stroke-width="4" stroke-linecap="round" fill="none"/>'
    return g + '</g>'

def rastro_gotas(p, n, x0, x1, y0, y1, seed=4, col="#7fe05a", cls="gt"):
    r = R(seed); return "".join(gota(r.randint(x0, x1), r.randint(y0, y1), r.uniform(.5, 1.0), col, f"{p}-{cls}", r.randint(-20, 20)) for _ in range(n))


def glowc(p, cx, cy, r, col="#7fe05a", op=.5, k=0, cls="gc"):
    """resplandor suave (gradiente radial, sin bordes duros). cls para animarlo: .{p}-{cls}"""
    gid = f"{p}-gc{k}"
    return (f'<radialGradient id="{gid}"><stop offset="0" stop-color="{col}" stop-opacity="1"/><stop offset=".5" stop-color="{col}" stop-opacity=".35"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<circle class="{p}-{cls}" cx="{cx}" cy="{cy}" r="{r}" fill="url(#{gid})" opacity="{op}"/>')


# ======================================================================= EL DUENDE (episodio 10)
# Kit del Duende: hombrecito con sombrero enorme, pies al revés, cafetal, huellas, cueva escondida, niña, portón, ramo, pelota, portal del tiempo.
DU_HAT, DU_HAT2, DU_BAND = "#7a2e24", "#a24a38", "#e0b24a"
DU_COAT, DU_COAT2, DU_SKIN = "#3f6a3a", "#2d4f2c", "#b9825a"

def duende(i, p, x, y, s=1.0, flip=1, tint=None, face="front", state="calm", hat_col=DU_HAT, eyes_on=True, coat=DU_COAT):
    """El Duende: hombrecito (≈ 395 px de alto con el sombrero a s=1; junto a un adulto ponlo a s≈.45) con un sombrero ENORME que le tapa la cara y los pies al revés.
    face: 'front' (se ven los talones al frente) | 'side' (mira a +x y las puntas de las botas apuntan a −x, al revés).
    state: calm | laugh (sonrisa grande) | peek (solo los ojos).
    ids: {i}-pos > {i} ; {i}-body {i}-hat {i}-aL {i}-aR {i}-lL {i}-lR ; {i}-eyes y {i}-smile NO se tiñen (brillan aun en silueta)."""
    sd = face == "side"; fx = 22 if sd else 0
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"><g id="{i}">'
    g += '<ellipse cx="0" cy="3" rx="80" ry="12" fill="#000" opacity=".32"/>'
    t0 = f'<g filter="url(#{p}-t-{tint})">' if tint else '<g>'
    g += t0
    # piernas con botas al revés
    for nm, px in (("lL", -18), ("lR", 18)):
        if sd:
            boot = ('<rect x="-10" y="0" width="21" height="62" rx="9" fill="#3a2a20"/><rect x="-10" y="0" width="8" height="62" rx="4" fill="#fff" opacity=".07"/>'
                    '<path d="M-8 56 L12 56 L16 70 L19 80 L-34 80 Q-38 70 -24 66 L-8 62Z" fill="#241610"/><rect x="-36" y="78" width="56" height="7" rx="3" fill="#0e0806"/>'
                    '<rect x="8" y="70" width="12" height="14" rx="3" fill="#0e0806"/><path d="M-30 70 Q-22 66 -14 68" stroke="#6a4a36" stroke-width="2.4" fill="none" opacity=".7"/>')
        else:
            boot = ('<rect x="-11" y="0" width="22" height="62" rx="10" fill="#3a2a20"/><rect x="-11" y="0" width="8" height="62" rx="4" fill="#fff" opacity=".07"/>'
                    '<path d="M-17 54 L17 54 L20 74 Q0 86 -20 74Z" fill="#241610"/><rect x="-21" y="73" width="42" height="9" rx="4" fill="#0e0806"/>'
                    '<path d="M-10 58 Q0 63 10 58" stroke="#6a4a36" stroke-width="2.6" fill="none" opacity=".7"/><rect x="-9" y="66" width="18" height="12" rx="4" fill="#120a06"/>')
        g += limb(f"{i}-{nm}", px + (4 if sd else 0), -82, boot)
    # cuerpo (abrigo verde con cinturón)
    g += f'<g id="{i}-body"><path d="M-48 -178 Q0 -190 48 -178 L62 -78 Q0 -66 -62 -78Z" fill="{coat}"/><path d="M14 -184 Q48 -178 48 -178 L62 -78 Q36 -72 20 -74Z" fill="#000" opacity=".16"/>'
    g += f'<path d="M-62 -78 Q0 -66 62 -78 L66 -66 Q0 -52 -66 -66Z" fill="{DU_COAT2}"/><rect x="-60" y="-128" width="120" height="13" fill="#2a1a10"/><rect x="-11" y="-131" width="22" height="19" rx="3" fill="{DU_BAND}"/><rect x="-5" y="-126" width="10" height="9" fill="#7a5a1a"/>'
    g += '<path d="M-20 -176 L0 -150 L20 -176" stroke="#e6d6a8" stroke-width="5" fill="none" stroke-linejoin="round"/><circle cx="0" cy="-104" r="3.4" fill="#e6d6a8"/><circle cx="0" cy="-90" r="3.4" fill="#e6d6a8"/>'
    g += '<path d="M-30 -110 Q-26 -90 -32 -72 M30 -108 Q28 -88 34 -72" stroke="#000" stroke-opacity=".16" stroke-width="4" fill="none"/></g>'
    # brazos
    arm = (f'<rect x="-10" y="-4" width="20" height="56" rx="10" fill="{coat}"/><rect x="2" y="-4" width="8" height="54" rx="4" fill="#000" opacity=".12"/><rect x="-8" y="46" width="16" height="12" fill="#e6d6a8"/>'
           f'<circle cx="0" cy="66" r="11.5" fill="{DU_SKIN}"/><ellipse cx="-6" cy="76" rx="3.4" ry="6.5" fill="{DU_SKIN}"/><ellipse cx="0" cy="78" rx="3.4" ry="7.5" fill="{DU_SKIN}"/><ellipse cx="6" cy="76" rx="3.4" ry="6.5" fill="{DU_SKIN}"/>')
    g += limb(f"{i}-aL", -50 + fx * .3, -166, arm) + limb(f"{i}-aR", 50 + fx * .3, -166, arm)
    # cara en sombra bajo el ala (solo se ve debajo del ala)
    g += f'<g id="{i}-head"><ellipse cx="{fx}" cy="-212" rx="40" ry="38" fill="#150a06"/><path d="M{fx - 22} -178 Q{fx} -168 {fx + 22} -178" stroke="#2a140c" stroke-width="12" fill="none" stroke-linecap="round" opacity=".7"/></g>'
    g += '</g>'     # fin del grupo teñido
    # ojos y sonrisa (sin tinte)
    ex = (fx + 22, fx + 38) if sd else (fx - 15, fx + 15)
    eyes = "".join(f'<circle cx="{e}" cy="-199" r="17" fill="#ffd27a" opacity=".22"/><ellipse cx="{e}" cy="-199" rx="6.2" ry="{3.6 if state == "peek" else 7.4}" fill="#ffe9a0"/><circle cx="{e + 1.5}" cy="-201" r="2" fill="#fff"/>' for e in ex)
    g += f'<g id="{i}-eyes" opacity="{1 if eyes_on else 0}">{eyes}</g>'
    mx = fx + (30 if sd else 0)
    if state == "laugh": sm = f'<path d="M{mx - 19} -190 Q{mx} -166 {mx + 19} -190Z" fill="#f6ead0"/><path d="M{mx - 19} -190 Q{mx} -184 {mx + 19} -190" stroke="#2a140c" stroke-width="2.4" fill="none"/>'
    elif state == "peek": sm = ""
    else: sm = f'<path d="M{mx - 14} -186 Q{mx} -175 {mx + 14} -186" stroke="#f6ead0" stroke-width="3.6" fill="none" stroke-linecap="round"/>'
    g += f'<g id="{i}-smile">{sm}</g>'
    # sombrero enorme
    hc2 = DU_HAT2 if hat_col == DU_HAT else "#c8684a"
    g += f'<g id="{i}-hat"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + '>'
    g += f'<path d="M-186 -238 C-140 -200 140 -200 186 -238 C160 -278 -160 -278 -186 -238Z" fill="{hat_col}"/>'
    g += f'<path d="M-186 -238 C-140 -200 140 -200 186 -238" stroke="{hc2}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M-150 -246 C-110 -226 110 -226 150 -246" stroke="#000" stroke-opacity=".22" stroke-width="8" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M-104 -252 C-114 -296 -86 -340 -26 -352 C8 -358 42 -356 72 -346 C106 -332 118 -296 104 -252 C40 -240 -40 -240 -104 -252Z" fill="{hat_col}"/>'
    g += f'<path d="M-104 -252 C-114 -296 -86 -340 -26 -352 C-70 -326 -88 -292 -80 -250Z" fill="{hc2}" opacity=".5"/><path d="M-24 -352 Q-6 -322 -18 -288 M26 -356 Q42 -326 32 -290" stroke="#000" stroke-opacity=".25" stroke-width="5" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M-104 -252 C-40 -240 40 -240 104 -252 L102 -278 C40 -266 -40 -266 -102 -278Z" fill="{DU_BAND}"/><path d="M-104 -252 C-40 -240 40 -240 104 -252" stroke="#7a5a1a" stroke-width="3" fill="none"/>'
    g += '<path d="M60 -268 Q100 -296 116 -340 Q92 -312 64 -290Z" fill="#e8f0d0"/><path d="M66 -276 Q98 -300 114 -336" stroke="#9aa878" stroke-width="2.4" fill="none"/>'
    g += '</g>'
    return g + '</g></g>'

def huellas_rev(p, x0, y0, x1, y1, n=8, s=.55, cls="hr", col="#2b1d14", hl="#7a5f40", gap=14, rev=True):
    """huellas pequeñas de un hombrecito que camina de (x0,y0) a (x1,y1), alternando pie izquierdo y derecho.
    Con rev=True las PUNTAS miran hacia atrás (al revés: el rastro parece venir de donde él va). Cada huella lleva .{p}-{cls} para revelarlas en orden."""
    th = math.atan2(y1 - y0, x1 - x0); ang = math.degrees(th)
    rot = ang - 90 if rev else ang + 90
    out = ""
    for k in range(n):
        f = k / max(1, n - 1)
        cx = x0 + (x1 - x0) * f; cy = y0 + (y1 - y0) * f
        side = 1 if k % 2 == 0 else -1
        cx += -math.sin(th) * gap * side; cy += math.cos(th) * gap * side
        out += f'<g class="{p}-{cls}" opacity="0"><g transform="translate({cx:.1f},{cy:.1f}) rotate({rot:.1f}) scale({s * (-side)},{s})">{footprint(0, 0, 1.0, 0, col, hl)}</g></g>'
    return out

def cafeto(p, x, y, s=1.0, seed=1, cls="cf", col="#0e3a22", col2="#1d6a3a", cherries=True, flip=1):
    """arbusto de café (hojas ovaladas brillantes y cerezas rojas), pies en (x,y), ancho ≈ 330. Todo el arbusto es .{p}-{cls} (para mecerlo)"""
    r = R(seed); g = f'<g class="{p}-{cls}" transform="translate({x},{y}) scale({s * flip},{s})">'
    g += '<ellipse cx="0" cy="8" rx="170" ry="16" fill="#000" opacity=".32"/><path d="M-7 0 L-5 -90 L7 -90 L9 0Z" fill="#2a1c10"/>'
    for k in range(40):
        lx = r.uniform(-150, 150); top = 300 * max(.12, 1 - (abs(lx) / 190) ** 2)
        ly = -r.uniform(70, top); rot = r.uniform(-75, 75) + (lx / 150) * 28
        c = r.choice([col, col2, "#14502e", col])
        g += (f'<g transform="translate({lx:.0f},{ly:.0f}) rotate({rot:.0f})"><ellipse cx="0" cy="0" rx="34" ry="15" fill="{c}"/>'
              f'<path d="M-28 0 Q0 -4 28 0" stroke="#7acf88" stroke-width="2.2" fill="none" opacity=".45"/></g>')
    if cherries:
        for k in range(18):
            cx = r.uniform(-120, 120); cy = -r.uniform(90, 230) * max(.4, 1 - (abs(cx) / 190) ** 2)
            cc = r.choice(["#c4252e", "#d83a30", "#c4252e", "#e0b83a"])
            g += f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="8" fill="{cc}"/><circle cx="{cx - 2.5:.0f}" cy="{cy - 3:.0f}" r="2.4" fill="#fff" opacity=".5"/>'
    return g + '</g>'

def cafetal_lejos(p, y0, y1, rows=7, col="#0b2a20", hl="#1f5a40", seed=3, cls="cfl", cherries=True):
    """ladera de cafetal: filas de matas redondas que crecen hacia el frente. Clase .{p}-{cls} (parallax)"""
    r = R(seed); g = f'<g class="{p}-{cls}">'
    for k in range(rows):
        f = k / max(1, rows - 1); y = y0 + (y1 - y0) * f; sz = .55 + f * 1.15
        step = 120 * sz * 1.1; x = -60 + r.uniform(0, step)
        while x < 1160:
            rx = 56 * sz; ry = 34 * sz
            g += (f'<ellipse cx="{x:.0f}" cy="{y + ry * .6:.0f}" rx="{rx * .95:.0f}" ry="{ry * .35:.0f}" fill="#000" opacity=".25"/>'
                  f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{col}"/><ellipse cx="{x - rx * .18:.0f}" cy="{y - ry * .3:.0f}" rx="{rx * .62:.0f}" ry="{ry * .5:.0f}" fill="{hl}" opacity=".42"/>')
            if cherries and sz > .9:
                for _ in range(3): g += f'<circle cx="{x + r.uniform(-rx * .7, rx * .7):.0f}" cy="{y + r.uniform(-ry * .5, ry * .3):.0f}" r="{2.6 * sz:.1f}" fill="#d83a30"/>'
            x += step * r.uniform(.92, 1.08)
    return g + '</g>'

def porton(i, p, x, y, s=1.0, wood="#5a3a22", wood2="#7a5232"):
    """portón de finca: dos postes con travesaño, cerca a los lados y una hoja de tablas {i}-door (gira con transformOrigin '0% 50%'). Pies en (x,y). Ancho ≈ 1 100"""
    g = f'<g class="{p}-gate" transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="8" rx="540" ry="14" fill="#000" opacity=".25"/>'
    for sg in (-1, 1):       # cerca
        for k in range(3):
            g += f'<rect x="{sg * (290 + k * 110) - 10}" y="-190" width="20" height="190" rx="4" fill="{wood}"/>'
        g += f'<rect x="{min(sg * 270, sg * 620)}" y="-170" width="350" height="14" fill="{wood2}"/><rect x="{min(sg * 270, sg * 620)}" y="-110" width="350" height="14" fill="{wood2}"/>'
    g += f'<rect x="-262" y="-330" width="32" height="332" rx="6" fill="{wood}"/><rect x="230" y="-330" width="32" height="332" rx="6" fill="{wood}"/><rect x="-278" y="-352" width="556" height="26" rx="6" fill="{wood2}"/>'
    g += f'<g id="{i}-door">'
    for k in range(5): g += f'<rect x="-222" y="{-286 + k * 62}" width="444" height="22" rx="4" fill="{wood2}"/>'
    g += f'<rect x="-222" y="-290" width="20" height="290" rx="4" fill="{wood}"/><rect x="202" y="-290" width="20" height="290" rx="4" fill="{wood}"/><path d="M-210 -22 L204 -270" stroke="{wood}" stroke-width="18"/><circle cx="170" cy="-150" r="7" fill="#d8b36a"/></g>'
    return g + '</g>'

def ramo(x, y, s=1.0, seed=2, rot=0, n=9):
    """ramo de flores silvestres (amarillas, rosadas, blancas y moradas) con tallos verdes, origen en el atado"""
    r = R(seed); g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">'
    cols = ["#f2c14e", "#ff7aa0", "#fff2e0", "#b080e0", "#ff9a4a"]
    for k in range(n):
        a = -50 + k * (100 / max(1, n - 1)) + r.uniform(-6, 6); L = r.uniform(120, 170)
        ex = math.sin(math.radians(a)) * L; ey = -math.cos(math.radians(a)) * L
        g += f'<path d="M0 0 Q{ex * .4:.0f} {ey * .5:.0f} {ex:.0f} {ey:.0f}" stroke="#2f7a3a" stroke-width="5" fill="none" stroke-linecap="round"/>'
        c = cols[k % len(cols)]
        g += "".join(f'<ellipse cx="{ex + math.cos(math.radians(q)) * 13:.0f}" cy="{ey + math.sin(math.radians(q)) * 13:.0f}" rx="11" ry="7" fill="{c}" transform="rotate({q} {ex + math.cos(math.radians(q)) * 13:.0f} {ey + math.sin(math.radians(q)) * 13:.0f})"/>' for q in range(0, 360, 72))
        g += f'<circle cx="{ex:.0f}" cy="{ey:.0f}" r="6" fill="#ffe27a"/>'
    g += '<path d="M-26 8 Q0 -4 26 8 L20 -26 Q0 -34 -20 -26Z" fill="#3a8a44"/><rect x="-14" y="-10" width="28" height="10" rx="4" fill="#c9732a"/>'
    return g + '</g>'

def pelota(x, y, r=38, cls=None, rot=0):
    """pelota de trapo roja y amarilla"""
    c = f' class="{cls}"' if cls else ""
    return (f'<g{c} transform="translate({x},{y}) rotate({rot})"><ellipse cx="0" cy="{r + 4}" rx="{r * .9:.0f}" ry="{r * .2:.0f}" fill="#000" opacity=".3"/><circle cx="0" cy="0" r="{r}" fill="#d83a30"/>'
            f'<path d="M-{r} 0 Q0 {r * .55:.0f} {r} 0 Q0 -{r * .55:.0f} -{r} 0Z" fill="#f2c14e"/><path d="M0 -{r} Q{r * .5:.0f} 0 0 {r}" stroke="#7a1a14" stroke-width="3.4" fill="none"/>'
            f'<circle cx="-{r * .35:.0f}" cy="-{r * .4:.0f}" r="{r * .16:.0f}" fill="#fff" opacity=".4"/></g>')

def cueva_d(p, i, x, y, s=1.0, rock="#0b1018", rim="#2f5a4a", light="#ffd27a"):
    """cueva escondida entre bejucos con luz cálida dentro (boca ≈ 240 px de ancho a s=1). ids: {i} ; {i}-glow (luz de adentro) ; .{p}-{i}v (bejucos de la entrada)"""
    mouth = "M-120 0 Q-132 -150 0 -206 Q132 -150 120 0Z"
    g = f'<g id="{i}" transform="translate({x},{y}) scale({s})">'
    g += f'<path d="M-380 0 Q-360 -250 -150 -340 Q0 -410 150 -340 Q360 -250 380 0Z" fill="{rock}"/>'
    g += f'<path d="M-380 0 Q-360 -250 -150 -340 Q-30 -392 40 -396 Q-110 -330 -190 -240 Q-300 -130 -330 0Z" fill="{rim}" opacity=".45"/>'
    g += f'<clipPath id="{i}-mc"><path d="{mouth}"/></clipPath><path d="{mouth}" fill="#010208"/>'
    g += (f'<radialGradient id="{i}-lg"><stop offset="0" stop-color="{light}" stop-opacity=".95"/><stop offset=".5" stop-color="#ffb347" stop-opacity=".4"/><stop offset="1" stop-color="#ff8a30" stop-opacity="0"/></radialGradient>'
          f'<g clip-path="url(#{i}-mc)"><g id="{i}-glow"><ellipse cx="0" cy="-40" rx="170" ry="150" fill="url(#{i}-lg)"/><ellipse cx="0" cy="-6" rx="116" ry="26" fill="#ffe9a8" opacity=".55"/>'
          + "".join(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="#fff6c0"/>' for cx, cy, rr in ((-60, -80, 4), (46, -120, 3.4), (20, -60, 3), (-20, -150, 3), (70, -50, 4)))
          + '</g></g>')
    g += (f'<path d="M-124 -128 L-100 -92 L-84 -150 L-54 -88 L-30 -172 L0 -98 L28 -178 L56 -94 L84 -156 L100 -98 L126 -132 Q134 -156 0 -214 Q-134 -156 -124 -128Z" fill="{rock}"/>'
          f'<path d="M-300 -60 Q-290 -140 -214 -170 M-250 -10 Q-250 -90 -170 -110" stroke="{rim}" stroke-width="5" fill="none" opacity=".35"/>')
    for k, vx in enumerate((-96, -52, -10, 34, 78, 112)):       # bejucos que cuelgan de la entrada
        L = 90 + (k * 37) % 90
        g += (f'<g class="{p}-{i}v"><path d="M{vx} -196 Q{vx + 16} {-196 + L * .5:.0f} {vx - 4} {-196 + L:.0f}" stroke="#12331f" stroke-width="7" fill="none" stroke-linecap="round"/>'
              f'<ellipse cx="{vx + 8}" cy="{-196 + L * .45:.0f}" rx="14" ry="6" fill="#1f6a3a" transform="rotate(30 {vx + 8} {-196 + L * .45:.0f})"/><ellipse cx="{vx - 6}" cy="{-196 + L * .85:.0f}" rx="13" ry="6" fill="#2a7a44" transform="rotate(-24 {vx - 6} {-196 + L * .85:.0f})"/></g>')
    return g + '</g>'

def piedras_luz(p, pts, cls="pl", col="#ffd27a", s=1.0):
    """piedras de un sendero que se enciende (pts=[(x,y)]); cada una .{p}-{cls} con opacidad 0 para revelarlas una por una"""
    out = ""
    for k, (x, y) in enumerate(pts):
        sc = s * (.55 + .5 * (y / 1900))
        out += (f'<g class="{p}-{cls}" opacity="0"><ellipse cx="{x}" cy="{y}" rx="{70 * sc:.0f}" ry="{26 * sc:.0f}" fill="{col}" opacity=".18"/>'
                f'<ellipse cx="{x}" cy="{y}" rx="{44 * sc:.0f}" ry="{15 * sc:.0f}" fill="#3a3028"/><ellipse cx="{x}" cy="{y - 2}" rx="{40 * sc:.0f}" ry="{11 * sc:.0f}" fill="{col}" opacity=".9"/></g>')
    return out

def portal_dias(p, cx, cy, r=310, id_="pd"):
    """ventana del tiempo: círculo de cielo con el sol y la luna dando vueltas tras una colina. ids: {p}-{id_}-orb (gira con svgOrigin 'cx cy'), {p}-{id_}-nt (velo de noche)"""
    cid = f"{p}-{id_}-cl"
    g = f'<clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
    g += f'<circle cx="{cx}" cy="{cy}" r="{r + 16}" fill="#0b0f1c"/><circle cx="{cx}" cy="{cy}" r="{r + 16}" fill="none" stroke="#ffd27a" stroke-width="6" opacity=".6"/>'
    g += f'<g clip-path="url(#{cid})"><rect x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" fill="#79b8e8"/><rect x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{r * .9:.0f}" fill="#ffd9a0" opacity=".45"/>'
    g += f'<rect id="{p}-{id_}-nt" x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" fill="#050a22" opacity="0"/>'
    g += (f'<g id="{p}-{id_}-orb"><circle cx="{cx}" cy="{cy - r * .66:.0f}" r="{r * .21:.0f}" fill="#ffe27a"/><circle cx="{cx}" cy="{cy - r * .66:.0f}" r="{r * .36:.0f}" fill="#ffd27a" opacity=".3"/>'
          f'<circle cx="{cx}" cy="{cy + r * .66:.0f}" r="{r * .18:.0f}" fill="#f6f1de"/><circle cx="{cx - r * .05:.0f}" cy="{cy + r * .62:.0f}" r="{r * .04:.0f}" fill="#c9c2a8" opacity=".5"/></g>')
    g += f'<path d="M{cx - r} {cy + r * .12:.0f} Q{cx - r * .4:.0f} {cy - r * .1:.0f} {cx} {cy + r * .08:.0f} T{cx + r} {cy + r * .1:.0f} L{cx + r} {cy + r} L{cx - r} {cy + r}Z" fill="#14301f"/>'
    g += f'<path d="M{cx - r} {cy + r * .3:.0f} Q{cx} {cy + r * .12:.0f} {cx + r} {cy + r * .3:.0f} L{cx + r} {cy + r} L{cx - r} {cy + r}Z" fill="#0a1d13"/></g>'
    return g


# ======================================================================= LA MARQUESITA DE LA SIERPE (episodio 11)
# Kit: la Marquesita (rubia, vestido crema), el diablo (silueta con cuernos), comején y termitero, bota que patea, hato visto desde arriba,
# hacienda desde arriba, agua que crece, reloj de arena, cometa, pesadilla, mapa de Colombia, burbujas, fondo submarino, canoa vista desde arriba,
# rebaño fantasma (ojos y cuernos en la oscuridad).
MQ_HAIR, MQ_SKIN, MQ_DRESS, MQ_GOLD = "#e8c04e", "#f3d3b1", "#efe1bd", "#d9a92e"

def marquesita(i, p, x, y, s=1.0, flip=1, tint=None, face="front", state="calm", glow=0, **kw):
    """la Marquesita: mujer rubia de piel clara, vestido largo crema con vuelo dorado, collar y diadema de oro. Rig de person(): {i}-body/-head/-eyes/-aL/-aR/-lL/-lR. glow>0 = aureola dorada detrás"""
    ext = ('<path d="M-122 -2 Q-62 20 0 12 Q62 20 122 -2 L102 -46 Q0 -24 -102 -46Z" fill="#f4e9cc"/>'
           '<path d="M-122 -2 Q-62 20 0 12 Q62 20 122 -2" stroke="#d9a92e" stroke-width="8" fill="none"/>'
           '<path d="M-110 -26 Q0 -2 110 -26" stroke="#d9a92e" stroke-width="4" fill="none" stroke-dasharray="3 10" stroke-linecap="round"/>')
    if face != "back":
        ext += ('<path d="M-27 -228 Q0 -200 27 -228" stroke="#d9a92e" stroke-width="5" fill="none"/><circle cx="0" cy="-206" r="7" fill="#c8323a"/><circle cx="-1.8" cy="-208" r="2" fill="#fff" opacity=".6"/>'
                '<path d="M-39 -322 Q0 -350 39 -322" stroke="#d9a92e" stroke-width="6" fill="none" stroke-linecap="round"/><circle cx="0" cy="-337" r="5" fill="#c8323a"/><circle cx="-24" cy="-331" r="3.4" fill="#fff6c0"/><circle cx="24" cy="-331" r="3.4" fill="#fff6c0"/>')
    a = ""
    if glow: a = f'<ellipse cx="{x}" cy="{y - 280 * s:.0f}" rx="{330 * s * glow:.0f}" ry="{440 * s * glow:.0f}" fill="url(#{p}-gold)" opacity=".38"/>'
    return a + person(i, p, x, y, s, "woman", face, state, False, skin=MQ_SKIN, hair=MQ_HAIR, shirt="#f6eedb", skirt=MQ_DRESS, hairstyle="long", flip=flip, tint=tint, ext=ext, **kw)

def diablo(i, p, x, y, s=1.0, flip=1, tint=None, eyes=True, smoke=True, col="#06020a", rim="#5a1424"):
    """silueta del diablo (≈ 640 px a s=1): capa larga, cuernos, barbilla, brazos con garras, ojos rojos que brillan. ids: {i}-pos > {i} > {i}-cape {i}-eyes"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    g += f'<radialGradient id="{i}-eg"><stop offset="0" stop-color="#ff5a3a" stop-opacity="1"/><stop offset=".45" stop-color="#ff2a1a" stop-opacity=".4"/><stop offset="1" stop-color="#ff2a1a" stop-opacity="0"/></radialGradient>'
    g += f'<g id="{i}-cape"><path d="M-62 -470 Q-196 -250 -178 0 Q-60 18 0 8 Q60 18 178 0 Q196 -250 62 -470Z" fill="{col}"/><path d="M62 -470 Q196 -250 178 0 Q150 6 120 6 Q150 -250 62 -470Z" fill="{rim}" opacity=".55"/>'
    g += f'<path d="M-30 -380 Q-60 -200 -70 -10 M30 -380 Q60 -200 70 -10" stroke="{rim}" stroke-width="4" fill="none" opacity=".5"/></g>'
    g += f'<path d="M-52 -466 L-164 -300 L-190 -170 L-150 -178 L-132 -280 L-40 -400Z" fill="{col}"/><path d="M52 -466 L164 -300 L190 -170 L150 -178 L132 -280 L40 -400Z" fill="{col}"/>'
    for sx in (-1, 1):
        g += f'<path d="M{sx*190} -170 l{sx*6} 46 M{sx*180} -168 l{sx*18} 40 M{sx*168} -172 l{sx*26} 30" stroke="{col}" stroke-width="7" stroke-linecap="round"/>'
    g += f'<path d="M-44 -520 Q-52 -600 0 -606 Q52 -600 44 -520 Q40 -462 0 -440 Q-40 -462 -44 -520Z" fill="{col}"/><path d="M-6 -440 L0 -402 L8 -440Z" fill="{col}"/>'
    for sx in (-1, 1):
        g += f'<path d="M{sx*34} -586 Q{sx*74} -650 {sx*40} -724 Q{sx*104} -676 {sx*66} -596Z" fill="{col}"/><path d="M{sx*40} -604 Q{sx*86} -656 {sx*46} -716" stroke="{rim}" stroke-width="3.5" fill="none" opacity=".7"/>'
        g += f'<path d="M{sx*40} -544 L{sx*84} -560 L{sx*50} -530Z" fill="{col}"/>'
    if eyes:
        g += f'<g id="{i}-eyes"><circle cx="-20" cy="-536" r="34" fill="url(#{i}-eg)"/><circle cx="20" cy="-536" r="34" fill="url(#{i}-eg)"/>'
        g += '<path d="M-34 -544 Q-20 -530 -8 -538 Q-20 -552 -34 -544Z" fill="#ff7a5a"/><path d="M34 -544 Q20 -530 8 -538 Q20 -552 34 -544Z" fill="#ff7a5a"/>'
        g += '<path d="M-22 -498 Q0 -484 22 -498" stroke="#ff7a5a" stroke-width="3" fill="none" opacity=".7"/></g>'
    if smoke: g += f'<g filter="url(#{p}-blur)" opacity=".5"><ellipse cx="-90" cy="-20" rx="120" ry="38" fill="{rim}"/><ellipse cx="90" cy="-8" rx="130" ry="34" fill="{rim}"/></g>'
    return g + '</g></g>'

def termitero(i, p, x, y, s=1.0, col="#8a5a34", hl="#b4814e", dk="#5a381f"):
    """termitero (nido de comején): torre de barro con grietas. ids {i}-pos > {i}"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s})"><g id="{i}"><ellipse cx="0" cy="4" rx="170" ry="16" fill="#000" opacity=".3"/>'
    g += f'<path d="M-150 0 Q-134 -90 -92 -150 Q-84 -230 -40 -270 Q-14 -330 12 -318 Q44 -300 56 -250 Q100 -190 110 -130 Q150 -70 156 0Z" fill="{col}"/>'
    g += f'<path d="M12 -318 Q44 -300 56 -250 Q100 -190 110 -130 Q150 -70 156 0 L84 0 Q92 -90 56 -170 Q40 -240 12 -318Z" fill="{dk}" opacity=".55"/>'
    g += f'<path d="M-92 -150 Q-60 -170 -40 -200 M-120 -60 Q-80 -90 -50 -110 M-30 -250 Q-20 -226 -8 -214 M40 -170 Q70 -150 96 -150" stroke="{hl}" stroke-width="5" fill="none" stroke-linecap="round" opacity=".7"/>'
    g += f'<path d="M-8 -12 Q-4 -60 8 -90 M60 -40 Q70 -90 56 -126 M-70 -20 Q-66 -50 -52 -64" stroke="{dk}" stroke-width="4" fill="none" stroke-linecap="round" opacity=".8"/>'
    return g + '</g></g>'

def comejenes(p, x, y, n=24, seed=3, cls="cj", spread=140, sc=1.0, col="#3a2418", wing="#f2e6c8"):
    """enjambre de comején alado: cada insecto va en su <g translate> y su <g class='{p}-{cls}'> interno se anima (x, y, opacity, scale)"""
    r = R(seed); g = ""
    for k in range(n):
        ox, oy, rot = r.randint(-spread, spread), r.randint(-int(spread * .7), int(spread * .7)), r.randint(0, 359); z = sc * r.uniform(.8, 1.3)
        g += (f'<g transform="translate({x + ox},{y + oy}) rotate({rot}) scale({z:.2f})"><g class="{p}-{cls}">'
              f'<ellipse cx="-4" cy="-6" rx="17" ry="5.5" fill="{wing}" opacity=".7" transform="rotate(-18 -4 -6)"/><ellipse cx="-4" cy="6" rx="17" ry="5.5" fill="{wing}" opacity=".7" transform="rotate(18 -4 6)"/>'
              f'<ellipse cx="0" cy="0" rx="11" ry="4.4" fill="{col}"/><circle cx="12" cy="0" r="4.4" fill="{col}"/><path d="M15 -2 l7 -4 M15 2 l7 4" stroke="{col}" stroke-width="1.6"/></g></g>')
    return g

def bota(i, x, y, s=1.0):
    """pierna con bota y vuelo del vestido, colgando desde la cadera (pivote en (0,0)): girar #{i} con svgOrigin '0 0' (rotación negativa = patada hacia +x)"""
    g = f'<g transform="translate({x},{y}) scale({s})"><g id="{i}">'
    g += '<path d="M-70 0 C-150 80 -210 220 -236 330 C-110 374 30 360 140 296 C132 190 108 80 66 0Z" fill="#efe1bd"/><path d="M-236 330 C-110 374 30 360 140 296" stroke="#d9a92e" stroke-width="9" fill="none"/>'
    g += '<path d="M-52 30 C-100 130 -128 240 -150 352 M0 40 C-20 150 -22 250 -10 364 M52 36 C70 130 90 220 112 316" stroke="#c9b88e" stroke-width="4" fill="none" opacity=".7"/><path d="M66 0 C108 80 132 190 140 296 C110 220 90 120 40 0Z" fill="#000" opacity=".1"/>'
    g += '<rect x="-30" y="300" width="64" height="140" rx="26" fill="#f4ede0"/><path d="M-30 440 L34 440 L40 500 Q34 524 -8 528 L-90 528 Q-122 524 -112 498 Q-70 490 -42 470Z" fill="#6a3a22"/>'
    g += '<path d="M-30 440 L34 440 L34 452 L-30 452Z" fill="#d9a92e"/><circle cx="2" cy="446" r="7" fill="#fff6c0"/><path d="M-112 498 Q-70 490 -42 470" stroke="#3a1c10" stroke-width="5" fill="none"/><rect x="-30" y="520" width="48" height="12" rx="4" fill="#2a140a"/>'
    return g + '</g></g>'

def hato_cenit(p, cx, cy, r, n=14, seed=2, cls="hz", cols=("#7a4a2e", "#efe6d2", "#2a2018", "#a8703c", "#c9b08a"), sc=1.0):
    """hato visto desde arriba formando un anillo de radio r; girar con #.{p}-{cls} (rotation, svgOrigin '0 0'). Cada animal mira en el sentido del giro (antihorario en pantalla = +)"""
    rr = R(seed); g = f'<g transform="translate({cx},{cy})"><g class="{p}-{cls}">'
    for k in range(n):
        a = k * 360 / n + rr.uniform(-6, 6); c = cols[k % len(cols)]; rad = r + rr.uniform(-18, 18)
        x, y = rad * math.cos(math.radians(a)), rad * math.sin(math.radians(a))
        g += (f'<g transform="translate({x:.0f},{y:.0f}) rotate({a + 90:.0f}) scale({sc})"><ellipse cx="0" cy="3" rx="52" ry="26" fill="#000" opacity=".25"/><path d="M-50 0 Q-72 -8 -88 8" stroke="{c}" stroke-width="6" fill="none" stroke-linecap="round"/>'
              f'<ellipse cx="0" cy="0" rx="50" ry="24" fill="{c}"/><ellipse cx="-14" cy="-4" rx="22" ry="9" fill="#000" opacity=".12"/><ellipse cx="52" cy="0" rx="21" ry="15" fill="{c}"/>'
              f'<path d="M58 -12 Q70 -28 82 -22 M58 12 Q70 28 82 22" stroke="#efe6d2" stroke-width="5" fill="none" stroke-linecap="round"/><ellipse cx="42" cy="-18" rx="8" ry="4" fill="{c}"/><ellipse cx="42" cy="18" rx="8" ry="4" fill="{c}"/></g>')
    return g + '</g></g>'

def hacienda_cenit(p, cx, cy, s=1.0, roof="#a8452f", roof2="#7a2e20", wall="#e8dcc0"):
    """hacienda vista desde arriba: tejado a cuatro aguas con patio central, sombra y tejas"""
    g = f'<g transform="translate({cx},{cy}) scale({s})"><ellipse cx="14" cy="22" rx="250" ry="190" fill="#000" opacity=".3"/>'
    g += f'<rect x="-230" y="-160" width="460" height="320" rx="10" fill="{wall}"/><rect x="-210" y="-140" width="420" height="280" rx="6" fill="{roof}"/>'
    g += f'<path d="M-210 -140 L-110 -40 L110 -40 L210 -140Z" fill="#fff" opacity=".1"/><path d="M-210 140 L-110 40 L110 40 L210 140Z" fill="#000" opacity=".18"/>'
    g += f'<rect x="-100" y="-44" width="200" height="88" fill="#6a8f4a"/><rect x="-100" y="-44" width="200" height="88" fill="#000" opacity=".16"/><circle cx="0" cy="0" r="22" fill="#6aa8b8"/><circle cx="0" cy="0" r="12" fill="#bfe6f0"/>'
    for k in range(-4, 5):
        g += f'<path d="M{k * 24} -140 L{k * 24} -48 M{k * 24} 48 L{k * 24} 140" stroke="{roof2}" stroke-width="3" opacity=".65"/>'
    return g + f'<path d="M-210 -140 L-110 -40 M210 -140 L110 -40 M-210 140 L-110 40 M210 140 L110 40" stroke="{roof2}" stroke-width="5"/></g>'

def agua_crece(p, cx, cy, r, cls="aw", col="#1d6f78", dk="#082a34"):
    """agua vista desde arriba que crece desde el centro: #.{p}-{cls} (escala, svgOrigin '0 0') y anillos .{p}-{cls}r"""
    return (f'<radialGradient id="{p}-{cls}g"><stop offset="0" stop-color="{col}"/><stop offset=".75" stop-color="{dk}"/><stop offset="1" stop-color="{dk}"/></radialGradient>'
            f'<g transform="translate({cx},{cy})"><ellipse class="{p}-{cls}" cx="0" cy="0" rx="{r}" ry="{r}" fill="url(#{p}-{cls}g)" opacity="0"/>'
            + "".join(f'<circle class="{p}-{cls}r" cx="0" cy="0" r="{r * (.5 + .22 * k):.0f}" fill="none" stroke="#bfe6f0" stroke-opacity=".5" stroke-width="4" vector-effect="non-scaling-stroke" opacity="0"/>' for k in range(3)) + '</g>')

def reloj_arena(i, p, x, y, s=1.0, sand="#f2c84a", glass="#cfeaf2", wood="#6a4426", level=.9, glow=True):
    """reloj de arena (≈ 360 px a s=1, base en y). ids: {i}-top (arena de arriba: scaleY, svgOrigin '0 -176') {i}-bot (montículo: scaleY, svgOrigin '0 -26') {i}-fall (hilo de arena) {i}-gl (resplandor)"""
    bulb = "M-100 -306 L100 -306 Q100 -230 14 -176 L14 -150 Q100 -96 100 -26 L-100 -26 Q-100 -96 -14 -150 L-14 -176 Q-100 -230 -100 -306Z"
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if glow: g += f'<radialGradient id="{i}-gg"><stop offset="0" stop-color="{sand}" stop-opacity=".85"/><stop offset=".5" stop-color="{sand}" stop-opacity=".25"/><stop offset="1" stop-color="{sand}" stop-opacity="0"/></radialGradient><circle id="{i}-gl" cx="0" cy="-166" r="330" fill="url(#{i}-gg)"/>'
    g += f'<clipPath id="{i}-cp"><path d="{bulb}"/></clipPath><path d="{bulb}" fill="{glass}" fill-opacity=".16"/>'
    g += f'<g clip-path="url(#{i}-cp)"><g id="{i}-top"><path d="M-100 {-306 + (1 - level) * 130:.0f} L100 {-306 + (1 - level) * 130:.0f} L100 -176 L-100 -176Z" fill="{sand}"/></g>'
    g += f'<g id="{i}-bot"><path d="M-100 -26 L-100 -30 Q-30 -34 0 -78 Q30 -34 100 -30 L100 -26Z" fill="{sand}"/></g><rect id="{i}-fall" x="-2.5" y="-176" width="5" height="150" fill="{sand}"/></g>'
    g += f'<path d="{bulb}" fill="none" stroke="{glass}" stroke-width="5" stroke-opacity=".8"/><path d="M-80 -290 Q-86 -230 -40 -200" stroke="#fff" stroke-width="5" fill="none" stroke-opacity=".5" stroke-linecap="round"/>'
    g += f'<rect x="-128" y="-330" width="256" height="28" rx="10" fill="{wood}"/><rect x="-128" y="-30" width="256" height="28" rx="10" fill="{wood}"/><rect x="-128" y="-330" width="256" height="9" rx="4" fill="#fff" opacity=".14"/>'
    g += f'<rect x="-116" y="-302" width="12" height="276" rx="5" fill="{wood}"/><rect x="104" y="-302" width="12" height="276" rx="5" fill="{wood}"/>'
    return g + '</g>'

def cometa(p, x, y, s=1.0, rot=-28, cls="co", col="#ff7a4a"):
    """cometa con cola larga hacia -x (rotación rot); mover/escalar #{p}-{cls}"""
    return (f'<linearGradient id="{p}-{cls}g" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#fff2dc" stop-opacity=".95"/><stop offset=".35" stop-color="{col}" stop-opacity=".6"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>'
            f'<g id="{p}-{cls}" transform="translate({x},{y}) rotate({rot}) scale({s})"><path d="M0 -20 L-760 -64 L-760 64 L0 20Z" fill="url(#{p}-{cls}g)"/><path d="M0 -8 L-520 -20 L-520 20 L0 8Z" fill="#fff2dc" opacity=".35"/>'
            f'<circle cx="0" cy="0" r="62" fill="url(#{p}-aura)" opacity=".9"/><circle cx="0" cy="0" r="22" fill="#fff6e8"/></g>')

def pesadilla(p, x, y, s=1.0, cls="pd", col="#2a0a26", rim="#7a1a3a"):
    """nube de pesadilla: masa oscura con ojos rojos y boca dentada; el <g class='{p}-{cls}'> se anima"""
    g = f'<g transform="translate({x},{y}) scale({s})"><g class="{p}-{cls}">'
    for dx, dy, rx, ry in ((-70, 10, 84, 54), (50, -6, 96, 62), (-6, -40, 78, 50), (96, 26, 62, 42), (-110, -20, 58, 40)):
        g += f'<ellipse cx="{dx}" cy="{dy}" rx="{rx}" ry="{ry}" fill="{col}"/>'
    g += f'<path d="M-150 -24 Q-60 -110 40 -86 Q130 -70 150 10" stroke="{rim}" stroke-width="5" fill="none" opacity=".6"/>'
    g += '<circle cx="-30" cy="-12" r="12" fill="#ff3a2a"/><circle cx="34" cy="-12" r="12" fill="#ff3a2a"/><circle cx="-30" cy="-12" r="26" fill="#ff3a2a" opacity=".25"/><circle cx="34" cy="-12" r="26" fill="#ff3a2a" opacity=".25"/>'
    g += '<path d="M-40 24 L-30 36 L-20 22 L-10 36 L0 22 L10 36 L20 22 L30 36 L40 24" stroke="#f0e6d2" stroke-width="5" fill="none" stroke-linejoin="round"/>'
    g += '<path d="M-60 60 Q-70 90 -50 110 M20 64 Q16 100 36 118" stroke="' + col + '" stroke-width="12" fill="none" stroke-linecap="round"/>'
    return g + '</g></g>'

MAP_COL = [(-71.67, 12.46), (-72.4, 12.0), (-72.9, 11.55), (-73.6, 11.3), (-74.2, 11.25), (-74.85, 11.0), (-75.5, 10.4), (-75.65, 9.5), (-76.4, 8.8), (-76.85, 8.2), (-77.35, 8.65), (-77.6, 7.2),
           (-77.4, 6.2), (-77.5, 5.2), (-77.2, 4.0), (-78.2, 2.6), (-78.8, 1.8), (-78.8, 1.2), (-77.7, 0.8), (-76.5, 0.35), (-75.3, -0.1), (-73.5, -1.7), (-72.2, -2.4), (-70.0, -4.2),
           (-69.5, -1.0), (-70.0, 1.0), (-67.1, 1.8), (-67.5, 2.8), (-67.7, 4.0), (-67.4, 6.2), (-69.0, 6.2), (-70.1, 6.9), (-72.0, 7.0), (-72.5, 8.0), (-72.2, 9.0), (-72.2, 10.4), (-72.0, 11.2), (-71.3, 11.9)]

def mapa_col(p, cx, cy, k=40, pin=(-75.2, 9.0), cls="mp", land="#17404a", rim="#6fcfc0"):
    """silueta estilizada de Colombia centrada en (cx,cy) = (lon -73, lat 4), k px por grado; con alfiler en pin (clase .{p}-pin) y anillos .{p}-pr"""
    pts = " ".join(f"{cx + (lo + 73) * k:.0f},{cy - (la - 4) * k:.0f}" for lo, la in MAP_COL)
    px, py = cx + (pin[0] + 73) * k, cy - (pin[1] - 4) * k
    g = f'<g class="{p}-{cls}"><polygon points="{pts}" fill="{land}" stroke="{rim}" stroke-width="6" stroke-linejoin="round"/><polygon points="{pts}" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="16" stroke-linejoin="round"/>'
    for gx in range(-4, 5): g += f'<path d="M{cx + gx * 70} {cy - 380} L{cx + gx * 70} {cy + 380}" stroke="{rim}" stroke-opacity=".08" stroke-width="2"/>'
    for gy in range(-5, 6): g += f'<path d="M{cx - 330} {cy + gy * 70} L{cx + 330} {cy + gy * 70}" stroke="{rim}" stroke-opacity=".08" stroke-width="2"/>'
    g += f'<ellipse cx="{px:.0f}" cy="{py + 8:.0f}" rx="28" ry="16" fill="#2a8f8a" opacity=".9"/></g>'
    g += "".join(f'<circle class="{p}-pr" cx="{px:.0f}" cy="{py:.0f}" r="26" fill="none" stroke="#ffcf6e" stroke-width="4" vector-effect="non-scaling-stroke" opacity="0"/>' for _ in range(3))
    g += f'<g class="{p}-pin"><circle cx="{px:.0f}" cy="{py:.0f}" r="22" fill="#ffcf6e" opacity=".35"/><circle cx="{px:.0f}" cy="{py:.0f}" r="11" fill="#ffcf6e" stroke="#fff" stroke-width="3"/></g>'
    return g, (px, py)

def burbujas(p, n, x0, x1, y0, y1, seed=4, cls="bb", col="#cfeaf2"):
    """burbujas de agua: cada una en su <g translate>; se anima el círculo interior .{p}-{cls}"""
    r = R(seed); g = ""
    for k in range(n):
        z = r.uniform(.5, 1.3)
        g += (f'<g transform="translate({r.randint(x0, x1)},{r.randint(y0, y1)}) scale({z:.2f})"><g class="{p}-{cls}"><circle cx="0" cy="0" r="14" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".7" stroke-width="3"/>'
              f'<circle cx="-5" cy="-5" r="4" fill="#fff" opacity=".7"/></g></g>')
    return g

def agua_fondo(p, amber=False, seed=3, floor=1560):
    """fondo submarino: degradado desde la superficie, haces de luz (.{p}-sh), partículas (.{p}-pt) y lecho de fango con algas (.{p}-al)"""
    c = ("#6a4a2a", "#2a1a10", "#0a0504") if amber else ("#1d6a72", "#08323c", "#010a10")
    r = R(seed)
    g = (f'<defs><linearGradient id="{p}-uw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c[0]}"/><stop offset=".45" stop-color="{c[1]}"/><stop offset="1" stop-color="{c[2]}"/></linearGradient></defs>'
         f'<rect width="1080" height="1920" fill="url(#{p}-uw)"/>')
    for k in range(6):
        x0 = r.randint(-100, 900); w = r.randint(60, 150)
        g += f'<path class="{p}-sh" d="M{x0} -40 L{x0 + w} -40 L{x0 + w + r.randint(60, 220) - 80} {floor} L{x0 - 120} {floor}Z" fill="{"#ffe0a0" if amber else "#bfe6f0"}" opacity="{r.uniform(.05, .1):.2f}"/>'
    for k in range(34): g += f'<circle class="{p}-pt" cx="{r.randint(0, 1080)}" cy="{r.randint(200, floor)}" r="{r.choice([1.6, 2.2, 3])}" fill="#e8f6ff" opacity="{r.uniform(.2, .6):.2f}"/>'
    g += f'<path d="M-40 {floor} Q200 {floor - 40} 460 {floor - 8} T900 {floor - 30} T1120 {floor - 6} L1120 1960 L-40 1960Z" fill="{"#1a100a" if amber else "#06181c"}"/>'
    g += f'<path d="M-40 {floor} Q200 {floor - 40} 460 {floor - 8} T900 {floor - 30} T1120 {floor - 6}" stroke="{"#5a3a22" if amber else "#2a6a70"}" stroke-width="5" fill="none"/>'
    for k in range(12):
        x = r.randint(0, 1080); h = r.randint(120, 300)
        g += f'<path class="{p}-al" d="M{x} {floor + 20} Q{x - 40} {floor - h * .5:.0f} {x + 10} {floor - h}" stroke="{"#3a2a14" if amber else "#0f4a40"}" stroke-width="{r.randint(9, 16)}" fill="none" stroke-linecap="round"/>'
    return g

def canoa_cenit(i, p, x, y, s=1.0, flip=1, lamp=True, tint=None):
    """canoa con pescador vista desde arriba (≈ 560×170 a s=1). ids {i}-pos (traslada/escala) > {i} (gira con svgOrigin '0 0')"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    g += '<ellipse cx="0" cy="8" rx="300" ry="96" fill="#000" opacity=".3"/><path d="M-280 0 Q-220 -88 0 -90 Q220 -88 290 0 Q220 88 0 90 Q-220 88 -280 0Z" fill="#5a3a1e"/>'
    g += '<path d="M-262 0 Q-206 -70 0 -72 Q206 -70 270 0 Q206 70 0 72 Q-206 70 -262 0Z" fill="#2c1a0c"/><path d="M-280 0 Q-220 -88 0 -90 Q220 -88 290 0" stroke="#8f6038" stroke-width="6" fill="none"/>'
    g += '<rect x="-30" y="-84" width="22" height="168" rx="6" fill="#6a4426"/><rect x="120" y="-80" width="18" height="160" rx="6" fill="#6a4426"/>'
    g += '<ellipse cx="-70" cy="0" rx="34" ry="62" fill="#efe6d2"/><ellipse cx="-70" cy="-48" rx="14" ry="22" fill="#e4d6bc"/><ellipse cx="-70" cy="50" rx="14" ry="22" fill="#e4d6bc"/>'
    g += '<circle cx="-72" cy="0" r="30" fill="#cdb07a"/><circle cx="-72" cy="0" r="58" fill="none" stroke="#a8884e" stroke-width="5"/><circle cx="-72" cy="0" r="12" fill="#a8884e"/>'
    g += '<path d="M-34 40 L120 120 L130 112 L-24 30Z" fill="#8f6038"/><ellipse cx="136" cy="116" rx="26" ry="10" fill="#8f6038" transform="rotate(32 136 116)"/>'
    if lamp: g += f'<circle cx="200" cy="0" r="120" fill="url(#{p}-lamp)" opacity=".9"/><circle cx="200" cy="0" r="14" fill="#ffd77a"/>'
    return g + '</g></g>'

def rebano_fantasma(p, cx, cy, rx, ry, n=11, seed=3, cls="gh", eye="#f2eac0", part=None):
    """rebaño invisible: cabezas de res (cuernos pálidos y ojos que brillan) en un óvalo de radio rx,ry alrededor de (cx,cy); más grandes las de delante. part="far"/"near" dibuja solo las de atrás/delante (para meter la canoa en medio). Cada una .{p}-{cls}; sus ojos .{p}-{cls}e"""
    r = R(seed); g = ""
    order = sorted(range(n), key=lambda k: math.sin(math.radians(k * 360 / n + 20)))
    for k in order:
        a = math.radians(k * 360 / n + 20 + r.uniform(-8, 8)); depth = (math.sin(a) + 1) / 2        # 0 = lejos, 1 = cerca
        z = .55 + depth * .75; x = cx + rx * math.cos(a); y = cy + ry * math.sin(a)
        if (part == "far" and depth >= .5) or (part == "near" and depth < .5): continue
        g += (f'<g transform="translate({x:.0f},{y:.0f}) scale({z:.2f})"><g class="{p}-{cls}" opacity="0">'
              f'<ellipse cx="0" cy="40" rx="80" ry="16" fill="#000" opacity=".3"/><path d="M-62 -34 Q-110 -60 -104 -112 Q-84 -80 -46 -64Z" fill="#cfc6a6" opacity=".85"/><path d="M62 -34 Q110 -60 104 -112 Q84 -80 46 -64Z" fill="#cfc6a6" opacity=".85"/>'
              f'<path d="M-58 -48 Q-70 -8 -52 36 Q0 62 52 36 Q70 -8 58 -48 Q0 -76 -58 -48Z" fill="#0b1114"/><path d="M-58 -48 Q0 -76 58 -48" stroke="#4a6a66" stroke-width="4" fill="none" opacity=".7"/>'
              f'<ellipse cx="0" cy="26" rx="34" ry="22" fill="#10181a"/><ellipse cx="-12" cy="30" rx="5" ry="7" fill="#050808"/><ellipse cx="12" cy="30" rx="5" ry="7" fill="#050808"/>'
              f'<g class="{p}-{cls}e"><circle cx="-30" cy="-10" r="30" fill="{eye}" opacity=".22"/><circle cx="30" cy="-10" r="30" fill="{eye}" opacity=".22"/><ellipse cx="-30" cy="-10" rx="11" ry="8" fill="{eye}"/><ellipse cx="30" cy="-10" rx="11" ry="8" fill="{eye}"/>'
              f'<circle cx="-30" cy="-10" r="3.6" fill="#10181a"/><circle cx="30" cy="-10" r="3.6" fill="#10181a"/></g></g></g>')
    return g


# ======================================================================= EL DORADO (episodio 12)
# Kit de El Dorado: cacique dorado, muiscas, conquistadores, balsa muisca, ofrendas de oro y esmeraldas, fogatas, multitudes, frailejones,
# ciudad de oro, tambores, manos con oro. Colores: oro #f2c14e / reflejo #fff0a8 / sombra #b07414; esmeralda #1fae7a.
GOLD_HI, GOLD_MID, GOLD_DK = "#fff0a8", "#e0a830", "#b07414"
EMER, EMER_HI, EMER_DK = "#1fae7a", "#9af2cc", "#0a5a40"
STEEL, STEEL_HI, STEEL_DK = "#8d98a8", "#d6dde8", "#4a5462"

def _gg(gid, vertical=True):
    """degradado de oro (brillante arriba, bronce abajo)"""
    x2, y2 = ("0", "1") if vertical else ("1", "0")
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="#fff3b0"/><stop offset=".3" stop-color="#f6c94e"/>'
            f'<stop offset=".7" stop-color="#d49424"/><stop offset="1" stop-color="#8f5a10"/></linearGradient>')

def _it(x, y, s, rot, cls):
    c = f' class="{cls}"' if cls else ""
    return f'<g{c} transform="translate({x},{y}) rotate({rot}) scale({s})">'

def tunjo(x, y, s=1.0, rot=0, cls=None, col=GOLD, dk=GOLD_DK):
    """figurilla de oro muisca (tunjo): cuerpo plano con brazos abiertos y tocado de media luna. ≈ 120 px de alto a s=1"""
    return (_it(x, y, s, rot, cls) + f'<path d="M-6 -4 L-32 -34 L-24 -40 L-8 -24 L-8 -50 L8 -50 L8 -24 L24 -40 L32 -34 L6 -4 L16 40 L4 40 L0 14 L-4 40 L-16 40Z" fill="{col}" stroke="{dk}" stroke-width="2.6" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="-62" r="12" fill="{col}" stroke="{dk}" stroke-width="2.6"/><path d="M-26 -68 Q0 -100 26 -68 Q0 -80 -26 -68Z" fill="{col}" stroke="{dk}" stroke-width="2.2"/>'
            f'<circle cx="-4.5" cy="-63" r="1.9" fill="{dk}"/><circle cx="4.5" cy="-63" r="1.9" fill="{dk}"/><path d="M-3 -34 L3 -34 M-4 -24 L4 -24 M-5 -14 L5 -14" stroke="{dk}" stroke-width="2.2"/>'
            f'<path d="M-30 -36 L-10 -24" stroke="{GOLD_HI}" stroke-width="2.4" opacity=".7"/></g>')

def copa_oro(x, y, s=1.0, rot=0, cls=None, col=GOLD, dk=GOLD_DK):
    return (_it(x, y, s, rot, cls) + f'<path d="M-30 -38 Q-28 8 0 12 Q28 8 30 -38Z" fill="{col}" stroke="{dk}" stroke-width="2.6"/><ellipse cx="0" cy="-38" rx="30" ry="8" fill="{GOLD_HI}" stroke="{dk}" stroke-width="2.2"/>'
            f'<rect x="-5" y="12" width="10" height="22" fill="{col}" stroke="{dk}" stroke-width="2"/><ellipse cx="0" cy="36" rx="24" ry="7" fill="{col}" stroke="{dk}" stroke-width="2.2"/>'
            f'<path d="M-20 -22 Q0 -8 20 -22" stroke="{dk}" stroke-width="2.4" fill="none"/><path d="M-22 -34 Q-20 -6 -8 4" stroke="{GOLD_HI}" stroke-width="3" fill="none" opacity=".7"/></g>')

def disco_oro(x, y, s=1.0, rot=0, cls=None, col=GOLD, dk=GOLD_DK):
    return (_it(x, y, s, rot, cls) + f'<circle r="38" fill="{col}" stroke="{dk}" stroke-width="3"/><circle r="28" fill="none" stroke="{dk}" stroke-width="2.4"/><circle r="16" fill="{GOLD_HI}" stroke="{dk}" stroke-width="2.2"/>'
            f'<path d="M0 0 m-5 0 a5 5 0 1 1 10 0 a10 10 0 1 1 -20 0 a16 16 0 1 1 32 0" stroke="{dk}" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
            + "".join(f'<circle cx="{33*math.cos(a):.1f}" cy="{33*math.sin(a):.1f}" r="2.6" fill="{dk}"/>' for a in [k * math.pi / 4 for k in range(8)]) + '</g>')

def esmeralda(x, y, s=1.0, rot=0, cls=None):
    return (_it(x, y, s, rot, cls) + f'<path d="M0 -26 L22 -9 L15 24 L-15 24 L-22 -9Z" fill="{EMER}" stroke="{EMER_DK}" stroke-width="2.6" stroke-linejoin="round"/><path d="M0 -26 L-22 -9 L22 -9Z" fill="{EMER_HI}" opacity=".65"/>'
            f'<path d="M-22 -9 L0 9 L22 -9 M0 9 L0 24" stroke="{EMER_DK}" stroke-width="2" fill="none"/><path d="M-9 -6 L-2 -16" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".8"/></g>')

def oro_item(kind, x, y, s=1.0, rot=0, cls=None):
    return {"tunjo": tunjo, "copa": copa_oro, "disco": disco_oro, "esmeralda": esmeralda}[kind](x, y, s, rot, cls)

def pila_oro(p, x, y, s=1.0, seed=4, cls="gd", n=15, glow=True):
    """montón de ofrendas (tunjos, copas, discos, esmeraldas) con resplandor; cada pieza lleva la clase .{p}-{cls} (para destellos)"""
    r = R(seed); kinds = ["tunjo", "copa", "disco", "esmeralda", "disco", "tunjo", "esmeralda", "copa"]
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if glow: g += f'<ellipse cx="0" cy="-50" rx="330" ry="150" fill="url(#{p}-gold)" opacity=".55"/>'
    items = []
    for k in range(n):
        row = k % 3; xx = r.randint(-210 + row * 50, 210 - row * 50); yy = -row * 46 + r.randint(-14, 14)
        items.append((yy, kinds[(k + seed) % len(kinds)], xx, yy, r.uniform(.62, 1.0) * (1.06 - row * .08), r.randint(-40, 40)))
    for _, kd, xx, yy, sc_, ro in sorted(items):
        g += oro_item(kd, xx, yy, sc_, ro, f"{p}-{cls}")
    return g + '</g>'

def polvo_oro(p, cx, cy, n=24, seed=3, cls="po", spread=120, rmin=2.0, rmax=5.0, col="#ffd45a"):
    """partículas de polvo de oro alrededor de (cx,cy); todas arrancan en (cx,cy) con opacidad 0 (anímalas con x/y relativos)"""
    r = R(seed); g = ""
    for k in range(n):
        rr = r.uniform(rmin, rmax)
        g += f'<circle class="{p}-{cls}" cx="{cx + r.randint(-6, 6)}" cy="{cy + r.randint(-6, 6)}" r="{rr:.1f}" fill="{col if k % 3 else "#fff3b0"}" opacity="0"/>'
    return g

def estrellitas(p, pts, cls="sh", s=1.0, col="#fff6c0"):
    """destellos de 4 puntas en las posiciones dadas (opacidad 0; anímalos con stagger)"""
    return "".join(sparkle(p, x, y, s * sc_, cls, col) for (x, y, sc_) in pts)

# ---------- fuego
def llamas_svg(i, x=0, y=0, s=1.0):
    """tres lenguas de fuego con ids {i}-f1 (central, base en x=0), {i}-f2 (izq., base x=-34), {i}-f3 (der., base x=36)"""
    def fl(idn, bx, sc_, out, mid, inn):
        return (f'<g id="{i}-{idn}"><path d="M{bx-26*sc_:.0f} 0 C{bx-40*sc_:.0f} {-34*sc_:.0f} {bx-22*sc_:.0f} {-80*sc_:.0f} {bx-4*sc_:.0f} {-132*sc_:.0f} C{bx+2*sc_:.0f} {-96*sc_:.0f} {bx+22*sc_:.0f} {-84*sc_:.0f} {bx+24*sc_:.0f} {-48*sc_:.0f} C{bx+44*sc_:.0f} {-70*sc_:.0f} {bx+36*sc_:.0f} {-20*sc_:.0f} {bx+26*sc_:.0f} 0Z" fill="{out}"/>'
                f'<path d="M{bx-14*sc_:.0f} 0 C{bx-22*sc_:.0f} {-28*sc_:.0f} {bx-8*sc_:.0f} {-60*sc_:.0f} {bx:.0f} {-92*sc_:.0f} C{bx+6*sc_:.0f} {-64*sc_:.0f} {bx+20*sc_:.0f} {-40*sc_:.0f} {bx+14*sc_:.0f} 0Z" fill="{mid}"/>'
                f'<path d="M{bx-6*sc_:.0f} 0 C{bx-9*sc_:.0f} {-18*sc_:.0f} {bx-2*sc_:.0f} {-34*sc_:.0f} {bx:.0f} {-52*sc_:.0f} C{bx+4*sc_:.0f} {-34*sc_:.0f} {bx+9*sc_:.0f} {-16*sc_:.0f} {bx+6*sc_:.0f} 0Z" fill="{inn}"/></g>')
    return (f'<g transform="translate({x},{y}) scale({s})">' + fl("f2", -34, .62, "#ff5a14", "#ff9a2e", "#ffe9a0") + fl("f3", 36, .7, "#ff5a14", "#ff9a2e", "#ffe9a0") + fl("f1", 0, 1.0, "#ff6a18", "#ffb040", "#fff0b0") + '</g>')

def fogata(i, p, x, y, s=1.0, glow=True, r_glow=250):
    """fogata con leños y llamas (ids {i}-f1/f2/f3 + resplandor .{p}-fg)"""
    g = f'<g transform="translate({x},{y}) scale({s})"><g id="{i}">'
    if glow: g += f'<circle class="{p}-fg" cx="0" cy="-70" r="{r_glow}" fill="url(#{p}-fire)" opacity=".6"/>'
    g += '<ellipse cx="0" cy="6" rx="86" ry="12" fill="#000" opacity=".35"/>'
    g += llamas_svg(i, 0, -6, 1.0)
    g += '<g transform="translate(-6,0) rotate(-14)"><rect x="-76" y="-14" width="152" height="26" rx="12" fill="#3a2418"/><rect x="-76" y="-14" width="152" height="8" rx="4" fill="#6a4430"/><circle cx="-76" cy="-1" r="12" fill="#5a3a24"/></g>'
    g += '<g transform="translate(6,2) rotate(14)"><rect x="-76" y="-14" width="152" height="26" rx="12" fill="#2e1c10"/><rect x="-76" y="-14" width="152" height="8" rx="4" fill="#5a3a24"/><circle cx="76" cy="-1" r="12" fill="#4a2e1c"/></g>'
    return g + '</g></g>'

def antorcha(i, p, x, y, s=1.0, glow=True):
    """antorcha de mano: palo + llama (ids {i}-f1/f2/f3)"""
    g = f'<g transform="translate({x},{y}) scale({s})"><g id="{i}">'
    if glow: g += f'<circle class="{p}-fg" cx="0" cy="-196" r="170" fill="url(#{p}-fire)" opacity=".6"/>'
    g += '<rect x="-7" y="-160" width="14" height="170" rx="6" fill="#4a2e1c"/><path d="M-12 -152 Q0 -140 12 -152 L9 -166 L-9 -166Z" fill="#2a1a10"/>'
    return g + llamas_svg(i, 0, -160, .78) + '</g></g>'

# ---------- gente
def multitud(p, y, n, seed=3, s=1.0, col="#0b101c", rim=None, cls="cr", x0=-30, x1=1110, torches=3, var=.22, plumas="#e8b84a"):
    """fila de siluetas de muiscas (manto, cabeza, un brazo en alto, plumas en la frente). Cada persona = <g class="{p}-{cls}">; las antorchas llevan .{p}-tf (llama) y .{p}-tg (resplandor)"""
    r = R(seed); g = ""
    for k in range(n):
        x = x0 + (x1 - x0) * (k + r.uniform(.15, .85)) / n; sc_ = s * r.uniform(1 - var, 1 + var * .6); yy = y + r.randint(-24, 24)
        up = r.choice((-1, 1)); lit = bool(torches) and (k % torches == 0)
        g += f'<g class="{p}-{cls}" transform="translate({x:.0f},{yy}) scale({sc_:.2f})">'
        g += f'<path d="M-22 -122 Q0 -138 22 -122 L34 0 L-34 0Z" fill="{col}"/><circle cx="0" cy="-150" r="17" fill="{col}"/>'
        if rim: g += f'<path d="M-22 -122 Q0 -138 22 -122" stroke="{rim}" stroke-width="3" fill="none" opacity=".7"/><path d="M-12 -164 Q0 -172 12 -164" stroke="{rim}" stroke-width="2.4" fill="none" opacity=".6"/>'
        g += f'<path d="M{up*20} -118 Q{up*46} -150 {up*52} -196" stroke="{col}" stroke-width="12" fill="none" stroke-linecap="round"/>'
        g += f'<path d="M{-up*20} -112 Q{-up*34} -76 {-up*28} -48" stroke="{col}" stroke-width="12" fill="none" stroke-linecap="round"/>'
        if k % 2 == 0: g += f'<path d="M-4 -166 Q0 -196 6 -166Z" fill="{col}"/><path d="M-12 -164 Q-14 -186 -7 -166Z" fill="{col}"/>'
        if lit:
            g += (f'<rect x="{up*52-3}" y="-216" width="6" height="26" rx="2" fill="{col}"/><circle class="{p}-tg" cx="{up*52}" cy="-232" r="46" fill="url(#{p}-fire)" opacity=".7"/>'
                  f'<path class="{p}-tf" d="M{up*52-9} -214 C{up*52-14} -234 {up*52-2} -250 {up*52} -266 C{up*52+4} -250 {up*52+15} -236 {up*52+9} -214Z" fill="#ffae3a"/><path class="{p}-tf" d="M{up*52-4} -216 C{up*52-6} -230 {up*52} -240 {up*52} -250 C{up*52+3} -238 {up*52+7} -228 {up*52+4} -216Z" fill="#fff0b0"/>')
        g += '</g>'
    return g

def _muisca_hext(band="#c9a24a", feather="#e8c85a", gold_on=True):
    return (f'<path d="M-48 -34 Q0 -50 48 -34 L48 -24 Q0 -40 -48 -24Z" fill="{band}"/><path d="M-48 -34 Q0 -50 48 -34" stroke="#fff" stroke-opacity=".3" stroke-width="3" fill="none"/>'
            + (f'<circle cx="0" cy="-37" r="7" fill="{GOLD}" stroke="{GOLD_DK}" stroke-width="2"/>' if gold_on else "")
            + f'<path d="M-14 -44 Q-18 -86 -4 -112 Q0 -80 4 -46Z" fill="{feather}"/><path d="M6 -44 Q16 -80 12 -104 Q20 -78 18 -44Z" fill="{feather}" opacity=".85"/>')

def muisca(i, p, x, y, s=1.0, flip=1, tint=None, kind="man", face="front", state="calm", manta=("#a8452f", "#e8c06a"), skin="#b9825a", hold=None, band="#c9a24a", feather="#e8c85a"):
    """muisca con manto de lana y cinta con plumas en la frente (rig de person: -body -head -eyes -aL -aR -lL -lR)"""
    return person(i, p, x, y, s, kind, face, state, hat=False, skin=skin, hair="#14100c", shirt="#efe6d2", pants="#e8d8b0", poncho=manta if kind == "man" else None,
                  skirt=manta[0], flip=flip, tint=tint, hold=hold, hairstyle="braid" if kind == "woman" else "long", hext=_muisca_hext(band, feather) if face != "back" else "")

def cacique(i, p, x, y, s=1.0, flip=1, tint=None, face="front", state="calm", gold=True, crown=True):
    """el cacique. gold=True: cubierto de oro de pies a cabeza (torso dorado, tocado de oro, pectoral, orejeras, nariguera, taparrabo rojo) con destellos {i}-sh;
    gold=False: joven cacique con manto blanco, cinta y tocado. Rig de person."""
    if not gold:
        return muisca(i, p, x, y, s, flip, tint, "man", face, state, ("#efe6d2", "#a8452f"), "#b9825a", None, "#c9a24a", "#e8c85a")
    skin, shirt, pants = "#e9b83e", "#e2ae36", "#d09a2c"
    gid = f"{i}-gg"
    bext = (f'<defs>{_gg(gid)}</defs>'
            f'<path d="M-42 -222 Q0 -240 42 -222 L38 -104 Q0 -92 -38 -104Z" fill="url(#{gid})"/><path d="M12 -226 Q40 -222 42 -222 L38 -104 Q18 -100 12 -102Z" fill="#8f5a10" opacity=".28"/>'
            f'<path d="M-30 -196 Q-12 -178 0 -196 Q12 -178 30 -196" stroke="{GOLD_DK}" stroke-width="3" fill="none" opacity=".55"/><path d="M-26 -150 Q0 -138 26 -150" stroke="{GOLD_DK}" stroke-width="3" fill="none" opacity=".45"/>'
            f'<path d="M-34 -228 Q0 -196 34 -228" stroke="{GOLD_HI}" stroke-width="6" fill="none" stroke-dasharray="2 9" stroke-linecap="round"/>'
            f'<circle cx="0" cy="-176" r="21" fill="{GOLD_HI}" stroke="{GOLD_DK}" stroke-width="3.4"/><circle cx="0" cy="-176" r="13" fill="none" stroke="{GOLD_DK}" stroke-width="2.6"/><circle cx="0" cy="-176" r="5" fill="{GOLD_DK}"/>'
            f'<path d="M-44 -110 L44 -110 L38 -44 L0 -22 L-38 -44Z" fill="#a8452f"/><path d="M-44 -110 L44 -110 L42 -96 L-42 -96Z" fill="#e8c06a"/><path d="M-30 -80 L30 -80 M-24 -60 L24 -60" stroke="#e8c06a" stroke-width="4"/>'
            f'<g class="{i}-sh">' + "".join(f'<path transform="translate({sx},{sy}) scale({ss})" d="M0 -16 Q1.5 -2 16 0 Q1.5 2 0 16 Q-1.5 2 -16 0 Q-1.5 -2 0 -16Z" fill="#fffbe0" opacity="0"/>' for sx, sy, ss in ((-20, -208, .9), (22, -150, 1.0), (-8, -128, .8), (28, -190, .7), (-24, -160, .8))) + '</g>')
    hext = ""
    if crown:
        hext = (f'<defs>{_gg(gid + "h")}</defs><path d="M-52 -30 Q0 -52 52 -30 L52 -16 Q0 -38 -52 -16Z" fill="url(#{gid}h)" stroke="{GOLD_DK}" stroke-width="2.4"/>'
                + "".join(f'<path d="M{k*15} -42 L{k*20} {-104 + abs(k)*8} L{k*15+8} -42Z" fill="url(#{gid}h)" stroke="{GOLD_DK}" stroke-width="2" stroke-linejoin="round"/>' for k in (-3, -2, -1, 0, 1, 2, 3))
                + f'<circle cx="0" cy="-30" r="9" fill="{EMER}" stroke="{GOLD_DK}" stroke-width="2.4"/><circle cx="-3" cy="-33" r="2.6" fill="{EMER_HI}"/>'
                + (f'<circle cx="-47" cy="8" r="13" fill="url(#{gid}h)" stroke="{GOLD_DK}" stroke-width="2.4"/><circle cx="47" cy="8" r="13" fill="url(#{gid}h)" stroke="{GOLD_DK}" stroke-width="2.4"/>' if face == "front" else "")
                + (f'<path d="M-14 11 Q0 31 14 11" stroke="{GOLD}" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M-12 12 Q0 26 12 12" stroke="{GOLD_HI}" stroke-width="2" fill="none" opacity=".8"/>' if face == "front" else ""))
    return person(i, p, x, y, s, "man", face, state, hat=False, skin=skin, hair="#14100c", shirt=shirt, pants=pants, flip=flip, tint=tint, bext=bext, hext=hext)

def conquistador(i, p, x, y, s=1.0, flip=1, tint=None, face="front", state="calm", beard=True, cape="#7a1f1a"):
    """soldado español: morrión con cresta, coraza, gorguera, barba y espada (rig de person)"""
    gid = f"{i}-st"
    bext = (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{STEEL_HI}"/><stop offset=".45" stop-color="{STEEL}"/><stop offset="1" stop-color="{STEEL_DK}"/></linearGradient></defs>'
            f'<path d="M-44 -224 Q0 -242 44 -224 L38 -112 Q0 -98 -38 -112Z" fill="url(#{gid})" stroke="{STEEL_DK}" stroke-width="2.6"/><path d="M0 -232 L0 -104" stroke="{STEEL_DK}" stroke-width="3" opacity=".6"/>'
            f'<path d="M-36 -176 Q0 -162 36 -176 M-34 -140 Q0 -126 34 -140" stroke="{STEEL_DK}" stroke-width="2.6" fill="none" opacity=".55"/><path d="M-40 -214 Q-30 -170 -34 -130" stroke="#fff" stroke-width="5" fill="none" opacity=".35" stroke-linecap="round"/>'
            f'<path d="M-40 -116 L40 -116 L44 -92 L-44 -92Z" fill="{cape}"/><rect x="-40" y="-116" width="80" height="10" fill="#2a1a10"/><circle cx="0" cy="-111" r="7" fill="{GOLD}"/>'
            f'<path d="M-40 -226 Q0 -216 40 -226 L36 -216 Q0 -208 -36 -216Z" fill="#f2efe6" opacity=".95"/><path d="M-36 -222 q4 8 8 0 q4 8 8 0 q4 8 8 0 q4 8 8 0 q4 8 8 0 q4 8 8 0 q4 8 8 0 q4 8 8 0" stroke="#d8d4c4" stroke-width="2" fill="none"/>')
    hext = ""
    if face != "back":
        hext = (f'<defs><linearGradient id="{gid}h" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{STEEL_HI}"/><stop offset=".5" stop-color="{STEEL}"/><stop offset="1" stop-color="{STEEL_DK}"/></linearGradient></defs>'
                f'<path d="M-54 -26 Q-56 -86 0 -92 Q56 -86 54 -26 Q40 -42 0 -42 Q-40 -42 -54 -26Z" fill="url(#{gid}h)" stroke="{STEEL_DK}" stroke-width="2.6"/>'
                f'<path d="M-92 -52 Q-62 -22 0 -26 Q62 -22 92 -52 Q60 -36 0 -38 Q-60 -36 -92 -52Z" fill="url(#{gid}h)" stroke="{STEEL_DK}" stroke-width="2.6" stroke-linejoin="round"/>'
                f'<path d="M-46 -78 Q0 -122 46 -78 L36 -80 Q0 -108 -36 -80Z" fill="{STEEL_DK}"/><path d="M-30 -74 Q-10 -88 12 -82" stroke="#fff" stroke-width="4" fill="none" opacity=".5" stroke-linecap="round"/>'
                + (f'<path d="M-32 22 Q-36 58 0 68 Q36 58 32 22 Q12 40 0 38 Q-12 40 -32 22Z" fill="#3a2418"/><path d="M-16 24 Q0 16 16 24 Q0 32 -16 24Z" fill="#3a2418"/>' if beard and face == "front" else ""))
    else:
        hext = (f'<path d="M-54 -26 Q-56 -86 0 -92 Q56 -86 54 -26 Q40 -42 0 -42 Q-40 -42 -54 -26Z" fill="{STEEL}" stroke="{STEEL_DK}" stroke-width="2.6"/>'
                f'<path d="M-92 -52 Q-62 -22 0 -26 Q62 -22 92 -52 Q60 -36 0 -38 Q-60 -36 -92 -52Z" fill="{STEEL}" stroke="{STEEL_DK}" stroke-width="2.6"/>')
    hold = f'<g transform="translate(-50,-104) rotate(-72)"><rect x="-4" y="-6" width="8" height="120" rx="3" fill="{STEEL}"/><rect x="-20" y="-12" width="40" height="8" rx="3" fill="{GOLD_DK}"/><circle cx="0" cy="-16" r="6" fill="{GOLD}"/></g>'
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#d9a581", hair="#2a1a10", shirt="#7a2e24", pants="#2a2a38", flip=flip, tint=tint, hold=hold, bext=bext, hext=hext, mustache=(beard and face == "front"))

# ---------- balsa muisca
def balsa(i, p, x, y, s=1.0, flip=1, tint=None, cargo=True, remeros=True, seed=5):
    """balsa muisca vista de lado (eslora ≈ 640 px a s=1; popa a la izquierda): troncos atados, barandas de junco, montón de ofrendas y dos remeros.
    ids: {i} > {i}-hull, {i}-oarA/{i}-oarB (remos), {i}-cargo. Pon al cacique encima con cacique(..., x≈0, y≈-30, s≈.62)."""
    g = f'<g transform="translate({x},{y}) scale({s*flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    g += '<ellipse cx="0" cy="22" rx="360" ry="20" fill="#000" opacity=".3"/>'
    g += f'<g id="{i}-hull">'
    for k in range(4):
        yy = -6 + k * 11 - 4; col = ("#8a6a3a", "#7a5a2e", "#6a4c26", "#5a3e1e")[k]
        g += f'<rect x="-320" y="{yy - 13}" width="640" height="26" rx="13" fill="{col}"/><rect x="-312" y="{yy - 11}" width="624" height="6" rx="3" fill="#fff" opacity=".1"/>'
    for k in range(4): g += f'<circle cx="320" cy="{-10 + k * 11}" r="13" fill="#a8844a" stroke="#4a3418" stroke-width="2"/>'
    g += '<path d="M-250 -22 L-250 26 M-120 -22 L-120 26 M20 -22 L20 26 M170 -22 L170 26 M290 -22 L290 26" stroke="#c9a24a" stroke-width="5"/>'
    g += '<rect x="-300" y="-34" width="600" height="14" rx="6" fill="#a8844a"/><rect x="-300" y="-34" width="600" height="4" rx="2" fill="#fff" opacity=".15"/>'
    for k in range(-5, 6): g += f'<path d="M{k*52} -34 L{k*52+6} -110" stroke="#c9b27a" stroke-width="5" stroke-linecap="round"/>'
    g += '<path d="M-286 -92 Q0 -78 292 -92" stroke="#c9b27a" stroke-width="6" fill="none"/><path d="M-290 -64 Q0 -50 296 -64" stroke="#c9b27a" stroke-width="5" fill="none"/>'
    g += '</g>'
    if cargo: g += f'<g id="{i}-cargo">' + pila_oro(p, 150, -30, .72, seed, f"{i}c", 11, False) + '</g>'
    if remeros:
        for nm, rx_, rot in (("oarA", -220, -28), ("oarB", -90, -18)):
            g += (f'<g transform="translate({rx_},-34)"><path d="M-16 0 Q-22 -60 -2 -84 Q18 -60 14 0Z" fill="#14100c"/><circle cx="-2" cy="-98" r="16" fill="#14100c"/>'
                  f'<path d="M-12 -92 Q-4 -118 6 -94Z" fill="#14100c"/>'
                  f'<g id="{i}-{nm}"><path d="M0 -50 L-26 -26" stroke="#14100c" stroke-width="11" stroke-linecap="round"/><g transform="translate(-26,-26) rotate({rot})"><rect x="-4" y="-30" width="8" height="190" rx="4" fill="#7a5a2e"/><path d="M-12 120 Q0 100 12 120 L10 170 Q0 182 -10 170Z" fill="#8a6a3a"/></g></g></g>')
    return g + '</g></g>'

def balsa_cenit(i, p, x, y, s=1.0, rot=0, glow=True):
    """balsa vista desde arriba (punto de oro en el centro de la laguna): rectángulo de troncos, figura dorada y destello. id {i}"""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}">'
    if glow: g += f'<circle cx="0" cy="0" r="140" fill="url(#{p}-gold)" opacity=".85"/>'
    g += '<rect x="-52" y="-24" width="104" height="48" rx="12" fill="#7a5a2e" stroke="#3a2812" stroke-width="3"/>' + "".join(f'<path d="M{-44 + k*17} -22 L{-44 + k*17} 22" stroke="#3a2812" stroke-width="2.4" opacity=".6"/>' for k in range(6))
    g += f'<circle cx="0" cy="0" r="15" fill="{GOLD}" stroke="{GOLD_DK}" stroke-width="3"/><circle cx="-3" cy="-3" r="5" fill="{GOLD_HI}"/>'
    g += f'<circle cx="30" cy="8" r="7" fill="{GOLD_MID}"/><circle cx="-32" cy="-6" r="6" fill="{EMER}"/><circle cx="34" cy="-8" r="5" fill="{EMER_HI}"/>'
    return g + '</g></g>'

# ---------- naturaleza andina
def frailejon(x, y, s=1.0, col="#17230f", rim="#9ab27a", cls=None, h=70):
    """frailejón (planta del páramo): tronco grueso cubierto de hojas secas colgantes y roseta densa de hojas aterciopeladas"""
    c = f' class="{cls}"' if cls else ""
    g = f'<g{c} transform="translate({x},{y}) scale({s})"><path d="M-13 0 Q-15 {-h*.5:.0f} -11 {-h} L11 {-h} Q15 {-h*.5:.0f} 13 0Z" fill="{col}"/>'
    for k in range(7):      # hojas secas que cuelgan del tronco
        yy = -h + 8 + k * (h / 7.5); g += f'<path d="M-12 {yy:.0f} q-16 6 -20 {20:.0f} M12 {yy+4:.0f} q16 6 20 {20:.0f}" stroke="{col}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    for a in range(-96, 97, 16):
        rad = math.radians(a); L = 50 - abs(a) * .1
        x1, y1 = math.sin(rad) * L, -h - math.cos(rad) * L * .8
        g += f'<path d="M0 {-h} Q{x1*.5:.0f} {(-h+y1)/2 - 6:.0f} {x1:.0f} {y1:.0f}" stroke="{col}" stroke-width="17" fill="none" stroke-linecap="round"/>'
    for a in range(-80, 81, 32):
        rad = math.radians(a); L = 40
        x1, y1 = math.sin(rad) * L, -h - 8 - math.cos(rad) * L * .8
        g += f'<path d="M0 {-h} Q{x1*.5:.0f} {(-h+y1)/2 - 6:.0f} {x1:.0f} {y1:.0f}" stroke="{rim}" stroke-width="5" fill="none" stroke-linecap="round" opacity=".6"/>'
    return g + '</g>'

def ciudad_oro(p, x, y, s=1.0, cls="cd", op=1.0):
    """espejismo de la ciudad de oro (torres, cúpulas y un templo escalonado). Clase .{p}-{cls}; base en y=0, ≈ 420 px de alto"""
    gid = f"{p}-cdg"
    g = f'<g class="{p}-{cls}" transform="translate({x},{y}) scale({s})" opacity="{op}"><defs>{_gg(gid)}</defs>'
    g += f'<ellipse cx="0" cy="-170" rx="520" ry="300" fill="url(#{p}-gold)" opacity=".75"/>'
    towers = [(-300, 70, 190, "dome"), (-205, 60, 250, "spire"), (-110, 80, 170, "dome"), (110, 80, 170, "dome"), (205, 60, 260, "spire"), (300, 70, 200, "dome")]
    for cx, w, h, kd in towers:
        g += f'<rect x="{cx - w/2}" y="{-h}" width="{w}" height="{h}" fill="url(#{gid})" stroke="{GOLD_DK}" stroke-width="2.4"/>'
        g += (f'<path d="M{cx - w/2 - 6} {-h} Q{cx} {-h - 78} {cx + w/2 + 6} {-h}Z" fill="url(#{gid})" stroke="{GOLD_DK}" stroke-width="2.4"/>' if kd == "dome"
              else f'<path d="M{cx - w/2 - 4} {-h} L{cx} {-h - 120} L{cx + w/2 + 4} {-h}Z" fill="url(#{gid})" stroke="{GOLD_DK}" stroke-width="2.4"/>')
        g += "".join(f'<rect x="{cx - 7}" y="{-h + 30 + k*44}" width="14" height="22" rx="7" fill="#fff6c0" opacity=".85"/>' for k in range(int(h / 60)))
    for k, (w, h) in enumerate(((300, 54), (236, 54), (172, 54), (110, 54))):
        yy = -k * 54; g += f'<rect x="{-w/2}" y="{yy - h}" width="{w}" height="{h}" fill="url(#{gid})" stroke="{GOLD_DK}" stroke-width="2.4"/><rect x="{-w/2 + 14}" y="{yy - h + 6}" width="{w - 28}" height="8" fill="#fff6c0" opacity=".35"/>'
    g += f'<path d="M-36 -216 L0 -274 L36 -216Z" fill="url(#{gid})" stroke="{GOLD_DK}" stroke-width="2.4"/><rect x="-14" y="-196" width="28" height="40" rx="14" fill="#7a4a0c"/>'
    return g + '</g>'

def tambor(x, y, s=1.0, cls=None, skin="#e8d2a0", body="#5a3a22", rot=0):
    """tambor muisca de tronco hueco con parche de cuero"""
    c = f' class="{cls}"' if cls else ""
    return (f'<g{c} transform="translate({x},{y}) rotate({rot}) scale({s})"><ellipse cx="0" cy="8" rx="52" ry="9" fill="#000" opacity=".3"/><path d="M-38 0 L-44 -112 Q0 -132 44 -112 L38 0 Q0 12 -38 0Z" fill="{body}"/>'
            f'<path d="M-44 -112 Q0 -132 44 -112 L40 -92 Q0 -108 -40 -92Z" fill="#fff" opacity=".07"/><ellipse cx="0" cy="-114" rx="45" ry="15" fill="{skin}" stroke="#2a1a10" stroke-width="3"/>'
            f'<path d="M-41 -62 Q0 -48 41 -62 M-39 -24 Q0 -10 39 -24" stroke="#a8452f" stroke-width="7" fill="none"/><path d="M-28 -8 L-34 -100 M0 5 L0 -102 M28 -8 L34 -100" stroke="#000" stroke-opacity=".2" stroke-width="3"/></g>')

def manos_copa(i, p, x, y, s=1.0, skin="#b9825a", dk="#7a4e32", gold=0.0, flip=1):
    """dos manos juntas con las palmas hacia arriba (vista cenital, dedos hacia el frente). gold = opacidad del oro sobre la piel (id {i}-gl).
    Centro de las manos en (x,y); ≈ 330 px de ancho a s=1"""
    def hand(sx):
        h = f'<g transform="translate({sx*72},0) scale({sx},1)">'
        h += f'<path d="M-70 120 Q-86 40 -62 -12 Q0 -34 66 -12 Q88 40 70 120Z" fill="{skin}"/><path d="M26 -16 Q70 -4 82 44 Q86 90 70 120 L40 118 Q60 60 26 -16Z" fill="#000" opacity=".1"/>'
        for fx, fl, ang in ((-52, 98, -12), (-20, 122, -4), (14, 114, 4), (46, 86, 14)):
            h += f'<g transform="translate({fx},-14) rotate({ang})"><rect x="-15" y="{-fl}" width="30" height="{fl+12}" rx="15" fill="{skin}"/><rect x="3" y="{-fl}" width="11" height="{fl}" rx="5" fill="#000" opacity=".08"/><path d="M-10 {-fl*.62:.0f} l20 0 M-10 {-fl*.3:.0f} l20 0" stroke="{dk}" stroke-width="3" opacity=".45"/></g>'
        h += f'<g transform="translate(-62,70) rotate(-62)"><rect x="-16" y="-90" width="32" height="100" rx="16" fill="{skin}"/><path d="M-10 -52 l20 0" stroke="{dk}" stroke-width="3" opacity=".45"/></g>'
        if gold: h += f'<path class="{i}-gl" d="M-70 120 Q-86 40 -62 -12 Q0 -34 66 -12 Q88 40 70 120Z" fill="url(#{i}-gg)" opacity="{gold}"/>'
        return h + '</g>'
    return (f'<g transform="translate({x},{y}) scale({s*flip},{s})"><defs>{_gg(f"{i}-gg")}</defs><g id="{i}">' + hand(-1) + hand(1) + '</g></g>')


# ======================================================================= LA SAYONA (episodio 13)
# Mujer altísima de saya blanca y cabello negro hasta la cintura; su rostro hermoso se funde con el de un espectro.
# Más: samán (árbol en parasol), risco/acantilado, argollas de matrimonio, manos arañadas, sendero del llano en fuga.
# Todo con los pies en (0,0). Rigs como person(): <g id=-pos transform><g id=…>…  (envuélvelo en MV() si se mueve).
SY_SKIN, SY_HAIR = "#e9dad0", "#04050a"

def _sy_bella(p, i):
    g = f'<g id="{i}-fb"><ellipse cx="0" cy="0" rx="43" ry="53" fill="{SY_SKIN}"/><ellipse cx="0" cy="0" rx="43" ry="53" fill="url(#{p}-skin)"/>'
    g += '<circle cx="-27" cy="14" r="8" fill="#c98a90" opacity=".25"/><circle cx="27" cy="14" r="8" fill="#c98a90" opacity=".25"/>'
    g += f'<g id="{i}-eyes">'
    for sx in (-1, 1):
        cx = sx * 17
        g += (f'<path d="M{cx-14} -3 Q{cx} -17 {cx+14} -3 Q{cx} 9 {cx-14} -3Z" fill="#fbf8f2"/><circle cx="{cx}" cy="-3" r="7.4" fill="#12090f"/><circle cx="{cx+2.6}" cy="-5.6" r="2.1" fill="#fff"/>'
              f'<path d="M{cx-14} -3 Q{cx} -16 {cx+14} -3" stroke="#0a0508" stroke-width="2.6" fill="none" stroke-linecap="round"/><path d="M{cx + 13*sx} -5 l{3.4*sx} -4" stroke="#0a0508" stroke-width="2.2" stroke-linecap="round"/>')
    g += '</g><path d="M-31 -27 Q-19 -35 -6 -29 M31 -27 Q19 -35 6 -29" stroke="#0a0508" stroke-width="2.8" fill="none" stroke-linecap="round"/>'
    g += '<path d="M-3 4 Q0 14 4 5" stroke="#000" stroke-opacity=".25" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
    g += '<path d="M-12 27 Q0 21 12 27 Q0 38 -12 27Z" fill="#8f2a3c"/><path d="M-12 27 Q0 30 12 27" stroke="#5a1624" stroke-width="2" fill="none"/></g>'
    return g

def _sy_mon(p, i, op=0):
    g = f'<g id="{i}-fm" opacity="{op}"><ellipse cx="0" cy="8" rx="45" ry="64" fill="#cdd3cc"/><ellipse cx="0" cy="8" rx="45" ry="64" fill="url(#{p}-skin)"/>'
    g += '<path d="M-42 -2 Q-47 40 -26 72 M42 -2 Q47 40 26 72" stroke="#000" stroke-opacity=".3" stroke-width="10" fill="none"/>'
    for sx in (-1, 1):
        cx = sx * 18
        g += (f'<ellipse cx="{cx}" cy="-4" rx="15" ry="23" fill="#06040a"/><circle id="{i}-pu{"l" if sx < 0 else "r"}" cx="{cx}" cy="-2" r="3.8" fill="#f2f6ff"/>'
              f'<path d="M{cx} 19 Q{cx + sx*4} 44 {cx - sx*2} 68" stroke="#0a0810" stroke-width="5" fill="none" opacity=".6" stroke-linecap="round"/>')
    g += '<path d="M-5 24 l-3 10 M5 24 l3 10" stroke="#2a2a30" stroke-width="3.4" stroke-linecap="round"/>'
    g += f'<g id="{i}-mouth"><path d="M-30 40 Q0 50 30 40 Q38 78 0 98 Q-38 78 -30 40Z" fill="#08030a"/>'
    g += "".join(f'<path d="M{k*6.6 - 3.3:.1f} 43 l3.3 13 l3.3 -13Z" fill="#e9e6da"/>' for k in range(-4, 5))
    g += '<ellipse cx="0" cy="84" rx="14" ry="8" fill="#7a2a36"/></g>'
    g += f'<g id="{i}-hs"><path d="M-40 -58 C-54 -4 -48 56 -58 112" stroke="{SY_HAIR}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M-26 -62 C-34 -10 -22 34 -30 80" stroke="{SY_HAIR}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M40 -58 C54 -2 46 50 56 108" stroke="{SY_HAIR}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M24 -62 C34 -8 20 36 28 76" stroke="{SY_HAIR}" stroke-width="6" fill="none" stroke-linecap="round"/></g>'
    return g + '</g>'

def sayona(i, p, x, y, s=1.0, flip=1, tint=None, face="front", mode="bella", aura=True, acol="#cfe0ff", shadow=True):
    """La Sayona. ≈ 440 px de alto a s=1 (cabeza centrada en y=-372). face: front | back. mode: bella | monstruo (el rostro del otro modo existe con opacity 0
    para fundirlo: #{i}-fb hermoso, #{i}-fm espectral, #{i}-mouth boca, #{i}-eyes ojos de la cara hermosa). Rig: -pos > {i} > -hairb -skirt -body -aL -aR -head."""
    hair = SY_HAIR; skin = SY_SKIN
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    if aura:
        g += (f'<defs><radialGradient id="{i}-ag"><stop offset="0" stop-color="{acol}" stop-opacity=".42"/><stop offset=".6" stop-color="{acol}" stop-opacity=".14"/><stop offset="1" stop-color="{acol}" stop-opacity="0"/></radialGradient></defs>'
              f'<ellipse id="{i}-aura" cx="0" cy="-250" rx="270" ry="450" fill="url(#{i}-ag)"/>')
    if shadow: g += '<ellipse cx="0" cy="3" rx="104" ry="13" fill="#000" opacity=".3"/>'
    g += (f'<g id="{i}-hairb"><path d="M0 -442 C-62 -442 -68 -402 -72 -362 C-104 -300 -122 -180 -98 -62 Q0 -30 98 -62 C122 -180 104 -300 72 -362 C68 -402 62 -442 0 -442Z" fill="{hair}"/>'
          '<path d="M0 -442 C-62 -442 -68 -402 -72 -362 C-104 -300 -122 -180 -98 -62 M0 -442 C62 -442 68 -402 72 -362 C104 -300 122 -180 98 -62" stroke="#4a5c94" stroke-width="3.4" fill="none" opacity=".7"/>'
          '<path d="M-52 -380 Q-76 -220 -56 -86 M38 -390 Q70 -230 54 -78" stroke="#2a3250" stroke-width="5" fill="none" opacity=".55"/></g>')
    g += (f'<g id="{i}-skirt"><path d="M-30 -262 L30 -262 C50 -180 96 -92 138 -8 q-23 14 -46 0 q-23 14 -46 0 q-23 14 -46 0 q-23 14 -46 0 q-23 14 -46 0 q-23 14 -46 0 C-96 -92 -50 -180 -30 -262Z" fill="url(#{p}-dress)"/>'
          '<path d="M-8 -252 Q-30 -130 -66 -14 M12 -252 Q14 -130 26 -4 M26 -248 Q56 -130 100 -12 M-24 -246 Q-66 -140 -116 -18" stroke="#8ea3c6" stroke-width="3.4" fill="none" opacity=".55"/>'
          '<path d="M-136 -10 q23 14 46 0 q23 14 46 0 q23 14 46 0 q23 14 46 0 q23 14 46 0 q23 14 46 0" stroke="#7d8fb2" stroke-width="3" fill="none" opacity=".5"/></g>')
    g += f'<g id="{i}-body"><path d="M-36 -336 Q0 -348 36 -336 L30 -258 Q0 -248 -30 -258Z" fill="#f6f3ec"/><path d="M12 -336 L36 -336 L30 -258 Q18 -254 12 -254Z" fill="#000" opacity=".1"/>'
    g += f'<path d="M-20 -340 L0 -302 L20 -340" fill="{skin}"/><path d="M-22 -338 L0 -298 L22 -338" stroke="#d8d4c8" stroke-width="3" fill="none" stroke-dasharray="3 4"/><path d="M-30 -262 Q0 -250 30 -262" stroke="#9fb0cc" stroke-width="4" fill="none"/></g>'
    if face == "back":
        g += (f'<g id="{i}-hairf"><path d="M-54 -352 C-92 -262 -96 -172 -74 -88 Q0 -58 74 -88 C96 -172 92 -262 54 -352Z" fill="{hair}"/>'
              '<path d="M-54 -352 C-92 -262 -96 -172 -74 -88 M54 -352 C92 -262 96 -172 74 -88" stroke="#4a5c94" stroke-width="3.4" fill="none" opacity=".6"/>'
              '<path d="M-28 -330 Q-48 -200 -32 -98 M20 -334 Q42 -210 30 -94" stroke="#2a3250" stroke-width="5" fill="none" opacity=".5"/></g>')
    arm = (f'<rect x="-11" y="-6" width="22" height="86" rx="11" fill="#f6f3ec"/><rect x="3" y="-6" width="8" height="82" rx="4" fill="#000" opacity=".1"/><path d="M-12 70 q12 10 24 0" stroke="#d2d6e2" stroke-width="3" fill="none"/>'
           f'<rect x="-8" y="72" width="16" height="42" rx="8" fill="{skin}"/><ellipse cx="0" cy="124" rx="12" ry="16" fill="{skin}"/>'
           f'<ellipse cx="-8" cy="148" rx="3.4" ry="15" fill="{skin}"/><ellipse cx="-2.6" cy="151" rx="3.4" ry="17" fill="{skin}"/><ellipse cx="3" cy="150" rx="3.4" ry="16" fill="{skin}"/><ellipse cx="8.4" cy="144" rx="3.2" ry="13" fill="{skin}"/>'
           f'<ellipse cx="13" cy="122" rx="3.6" ry="11" fill="{skin}" transform="rotate(-22 13 122)"/>')
    g += limb(f"{i}-aL", -40, -322, arm) + limb(f"{i}-aR", 40, -322, arm)
    g += f'<g transform="translate(0,-372)"><g id="{i}-head"><rect x="-12" y="30" width="24" height="46" rx="8" fill="{skin}"/><rect x="-12" y="30" width="24" height="12" fill="#000" opacity=".16"/>'
    if face == "back":
        g += f'<ellipse cx="0" cy="-2" rx="48" ry="57" fill="{hair}"/><path d="M-26 -40 Q-4 -54 22 -42" stroke="#2a3250" stroke-width="4" fill="none" opacity=".6"/>'
    else:
        bo = 0 if mode == "monstruo" else 1; mo = 1 - bo
        g += _sy_bella(p, i).replace(f'<g id="{i}-fb">', f'<g id="{i}-fb" opacity="{bo}">', 1) + _sy_mon(p, i, mo)
        g += (f'<path d="M-48 -6 Q-53 -64 0 -68 Q53 -64 48 -6 Q40 -38 20 -45 Q2 -34 -20 -45 Q-40 -38 -48 -6Z" fill="{hair}"/><path d="M-26 -56 Q-4 -68 24 -58" stroke="#fff" stroke-opacity=".14" stroke-width="5" fill="none"/>'
              f'<path d="M-46 -4 C-64 50 -68 126 -56 188 M46 -4 C64 50 68 126 56 188" stroke="{hair}" stroke-width="20" fill="none" stroke-linecap="round"/>')
    return g + '</g></g></g></g>'

def saman(p, x, y, s=1.0, col="#050a0f", rim="#2d4a5c", cls="sm", seed=4, moss=True):
    """samán: tronco grueso con contrafuertes y una copa enorme en parasol (≈ 1 100 px de ancho a s=1, ≈ 760 px de alto). La copa es .{p}-{cls} (SWAY suave, origen en su base)."""
    r = R(seed)
    g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="6" rx="270" ry="16" fill="#000" opacity=".3"/>'
    g += f'<path d="M-72 0 C-54 -40 -46 -120 -42 -260 L-34 -440 L34 -440 L42 -260 C46 -120 58 -40 78 0Z" fill="{col}"/>'
    g += f'<path d="M-124 4 C-86 -22 -62 -84 -48 -196 L-40 -196 C-54 -84 -82 -12 -72 4Z" fill="{col}"/><path d="M126 4 C88 -22 64 -84 50 -196 L42 -196 C56 -84 84 -12 76 4Z" fill="{col}"/>'
    g += f'<path d="M-36 -430 C-34 -250 -46 -110 -64 -10" stroke="{rim}" stroke-width="3.4" fill="none" opacity=".5"/>'
    g += f'<path d="M-30 -410 Q-190 -480 -340 -484 M30 -410 Q190 -490 350 -494 M0 -430 Q-24 -530 -100 -574" stroke="{col}" stroke-width="30" fill="none" stroke-linecap="round"/>'
    cl = []
    for k in range(15):
        cx = -520 + k * 74 + r.uniform(-24, 24); cy = -470 - 130 * (1 - (cx / 540) ** 2) + r.uniform(-26, 26)
        rx = r.uniform(112, 172); cl.append((cx, cy, rx, rx * r.uniform(.42, .58)))
    g += f'<g class="{p}-{cls}">'
    g += "".join(f'<ellipse cx="{cx - 4:.0f}" cy="{cy - 10:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{rim}" opacity=".8"/>' for cx, cy, rx, ry in cl)
    g += "".join(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{col}"/>' for cx, cy, rx, ry in cl)
    if moss:
        for k in range(12):
            mx = -470 + k * 86 + r.uniform(-20, 20); my = -430 + r.uniform(-30, 40) + 30 * (1 - (mx / 520) ** 2); ln = r.uniform(70, 150)
            g += f'<path d="M{mx:.0f} {my:.0f} q{r.uniform(-14, 14):.0f} {ln * .5:.0f} {r.uniform(-6, 6):.0f} {ln:.0f} q{r.uniform(8, 16):.0f} {-ln * .5:.0f} {r.uniform(4, 9):.0f} {-ln:.0f}z" fill="{col}"/>'
    return g + '</g></g>'

def risco(p, x_edge, y_top, col="#070b13", rim="#4a5c80", side=-1, seed=5, cls="rk"):
    """acantilado: masa de roca a un lado (side=-1 roca a la izquierda de x_edge, +1 a la derecha) con el borde en voladizo; baja hasta el pie del cuadro. Clase .{p}-{cls}"""
    r = R(seed); sg = side
    X = lambda dx: x_edge + sg * dx
    far = -140 if sg < 0 else 1220
    pts = [(far, y_top), (X(0), y_top), (X(26), y_top + 46), (X(-16), y_top + 120), (X(30), y_top + 220), (X(-30), y_top + 340), (X(10), y_top + 470), (X(-40), y_top + 620), (X(0), y_top + 760), (X(-60), y_top + 900), (X(-20), 1960), (far, 1960)]
    d = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in pts) + "Z"
    g = f'<g class="{p}-{cls}"><path d="{d}" fill="{col}"/>'
    g += f'<path d="M{far} {y_top} L{X(0)} {y_top} L{X(26)} {y_top + 46} L{X(-16)} {y_top + 120} L{X(30)} {y_top + 220}" fill="none" stroke="{rim}" stroke-width="5" opacity=".75" stroke-linejoin="round"/>'
    for k in range(7):
        yy = y_top + 150 + k * 110 + r.uniform(-20, 20); xx = X(-r.uniform(40, 220))
        g += f'<path d="M{xx:.0f} {yy:.0f} l{sg * -r.uniform(30, 80):.0f} {r.uniform(40, 110):.0f}" stroke="{rim}" stroke-width="3" opacity=".3" fill="none"/>'
    return g + '</g>'

def anillos(x, y, s=1.0, broken=True, cls="rg"):
    """dos argollas de matrimonio de oro; la segunda, partida en dos mitades que se separan (.{cls}-a .{cls}-b)"""
    g = f'<g transform="translate({x},{y}) scale({s})">'
    g += f'<circle cx="-48" cy="0" r="46" fill="none" stroke="#e8b84a" stroke-width="16"/><path d="M-84 -22 A46 46 0 0 1 -48 -46" stroke="#fff3c0" stroke-width="5" fill="none" stroke-linecap="round" opacity=".8"/>'
    if broken:
        g += (f'<g class="{cls}-a"><path d="M48 -46 A46 46 0 0 0 20 28" stroke="#e8b84a" stroke-width="16" fill="none" stroke-linecap="round"/></g>'
              f'<g class="{cls}-b"><path d="M48 -46 A46 46 0 0 1 82 26" stroke="#c9962f" stroke-width="16" fill="none" stroke-linecap="round"/></g>')
    else:
        g += f'<circle cx="48" cy="0" r="46" fill="none" stroke="#e8b84a" stroke-width="16"/>'
    return g + '</g>'

def manos_ara(i, x, y, s=1.0, skin="#c98f6a", cuff="#d8cfb4"):
    """dos manos de dorso con los dedos abiertos y arañazos rojos (.{i}-sc). Cada mano {i}-hL/{i}-hR para temblar"""
    def hand(sx):
        h = f'<g transform="scale({sx},1)"><rect x="-34" y="120" width="68" height="120" rx="20" fill="{cuff}"/><rect x="-26" y="70" width="52" height="64" rx="18" fill="{skin}"/>'
        h += f'<path d="M-40 52 Q-44 -10 -30 -16 L30 -16 Q46 -10 42 52 Q40 92 0 100 Q-40 92 -40 52Z" fill="{skin}"/><path d="M-40 52 Q-44 -10 -30 -16 L30 -16 Q46 -10 42 52" fill="url(#{i}-hg)" opacity=".5"/>'
        for k, (fx, fl, fa) in enumerate(((-30, 98, -12), (-10, 112, -3), (11, 108, 5), (31, 90, 14))):
            h += f'<g transform="translate({fx},-10) rotate({fa})"><rect x="-10" y="{-fl}" width="20" height="{fl}" rx="10" fill="{skin}"/><ellipse cx="0" cy="{-fl + 8}" rx="8" ry="10" fill="#000" opacity=".08"/></g>'
        h += f'<g transform="translate(-44,40) rotate(-52)"><rect x="-10" y="-70" width="20" height="74" rx="10" fill="{skin}"/></g>'
        h += '<g class="' + i + '-sc" fill="none" stroke-linecap="round"><path d="M-30 -2 L12 64" stroke="#9a1c22" stroke-width="7"/><path d="M-20 -8 L22 56" stroke="#c4343a" stroke-width="4"/><path d="M-6 -6 L30 52" stroke="#9a1c22" stroke-width="6"/><path d="M10 -8 L36 38" stroke="#c4343a" stroke-width="3.6"/><path d="M-22 70 L2 96" stroke="#9a1c22" stroke-width="5"/></g>'
        return h + '</g>'
    g = f'<g transform="translate({x},{y}) scale({s})"><defs><linearGradient id="{i}-hg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".3"/><stop offset="1" stop-color="#000" stop-opacity=".25"/></linearGradient></defs>'
    g += f'<g id="{i}-hL" transform="translate(-118,0) rotate(-10)">{hand(-1)}</g><g id="{i}-hR" transform="translate(118,10) rotate(10)">{hand(1)}</g>'
    return g + '</g>'

def sendero(p, hz=1200, vx=540, bx=540, wfar=18, wnear=1500, col="#2a2a26", col2="#38362c", rim="#5a5846", cls="snd", ruts=True):
    """camino de tierra del llano que sale en fuga desde (vx,hz) hasta la base del cuadro (centrado en bx). Clase .{p}-{cls} para animarlo"""
    L0, R0 = vx - wfar / 2, vx + wfar / 2; L1, R1 = bx - wnear / 2, bx + wnear / 2
    g = f'<g class="{p}-{cls}"><path d="M{L0} {hz} L{R0} {hz} L{R1} 1960 L{L1} 1960Z" fill="{col}"/><path d="M{L0} {hz} L{R0} {hz} L{R1} 1960 L{L1} 1960Z" fill="none" stroke="{rim}" stroke-width="4" opacity=".45"/>'
    if ruts:
        for f_ in (-.24, .24):
            g += f'<path d="M{vx + f_ * wfar:.0f} {hz} L{bx + f_ * wnear:.0f} 1960" stroke="{col2}" stroke-width="{wnear * .05:.0f}" opacity=".5" fill="none"/>'
        g += f'<path d="M{vx} {hz} L{bx} 1960" stroke="{col2}" stroke-width="{wnear * .02:.0f}" stroke-dasharray="18 40" opacity=".5" fill="none"/>'
    return g + '</g>'


# ======================================================================= MARÍA LIONZA (episodio 14, no terror)
# Kit: montaña-reina (el cerro Sorte con perfil de mujer), anaconda, danta, reina (rider y busto), cascada, bailarines, hoja grande, leña, ofrenda.
TINT["selva"] = "0.95 0 0 0 0.02  0 0.98 0 0 0.02  0 0 0.74 0 0.0  0 0 0 1 0"      # luz dorada de selva: la piel no se vuelve verde
PAL["selva"] = dict(sky=("#2c6b66", "#a3c98a", "#f8de9e"), ground="#1c4a2a", tint="selva")
PAL["selva_noche"] = dict(sky=("#03110f", "#0a2824", "#1c4a3e"), ground="#06130d", tint="bosque")
ML_GOLD, ML_GREEN, ML_GREEN2, ML_EYE = "#f2c14e", "#2f8a4a", "#58b65a", "#3be07a"

def _cr_d(pts):
    """trazo suave (Catmull-Rom → Bézier) por los puntos"""
    d = f"M{pts[0][0]:.0f} {pts[0][1]:.0f}"
    for k in range(len(pts) - 1):
        p0 = pts[max(k - 1, 0)]; p1 = pts[k]; p2 = pts[k + 1]; p3 = pts[min(k + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6); c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.0f} {c1[1]:.0f} {c2[0]:.0f} {c2[1]:.0f} {p2[0]:.0f} {p2[1]:.0f}"
    return d

def _cr_pts(pts, n):
    """n puntos repartidos sobre la curva Catmull-Rom"""
    out = []; m = len(pts) - 1; per = max(1, n // m)
    for k in range(m):
        p0 = pts[max(k - 1, 0)]; p1 = pts[k]; p2 = pts[k + 1]; p3 = pts[min(k + 2, m)]
        for j in range(per):
            t = j / per; t2 = t * t; t3 = t2 * t
            out.append(tuple(.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    out.append(pts[-1]); return out

# perfil de la montaña-reina: mujer recostada mirando al cielo (pies a la izquierda, rostro y corona a la derecha). Coordenadas locales (x 0..1420, y 0 = base, negativo = alto)
MR_BODY = [(0, 0), (40, -70), (84, -98), (132, -80), (190, -52), (262, -130), (330, -212), (392, -190), (432, -132), (500, -170), (560, -192), (620, -176), (680, -130), (740, -214), (790, -252), (846, -262), (900, -234), (950, -206), (986, -198)]
MR_FACE = [(1004, -208), (1020, -218), (1030, -232), (1040, -240), (1050, -250), (1056, -244), (1062, -246), (1072, -258), (1084, -266), (1098, -288), (1114, -302), (1122, -314), (1128, -330), (1140, -334), (1152, -346), (1164, -372), (1190, -392)]
MR_HAIR = [(1190, -392), (1250, -400), (1316, -352), (1366, -250), (1396, -120), (1420, 0)]

def montana_reina(p, x0=-30, base_y=1260, sc=.76, sy=None, col="#0d2f20", rim="#4a9a5a", cls="mr", crown=True, mist=True, glow="#ffe8a0", seed=3):
    """el cerro con perfil de mujer recostada mirando al cielo (rodillas, busto, barbilla, labios, nariz, frente y cabello). Clases: .{p}-mr (cerro), .{p}-crown (corona de luz), .{p}-meye (ojo verde), .{p}-mmist (nubes)"""
    sy = sy or sc * 1.3; r = R(seed)
    T = lambda q: (x0 + q[0] * sc, base_y + q[1] * sy)
    bd, fc, hr = [T(q) for q in MR_BODY], [T(q) for q in MR_FACE], [T(q) for q in MR_HAIR]
    d = _cr_d(bd) + "".join(f" L{x:.0f} {y:.0f}" for x, y in fc) + _cr_d(hr).replace("M", "L", 1)
    o = f'<g class="{p}-{cls}"><path d="{d} L{hr[-1][0] + 60:.0f} 1960 L{bd[0][0] - 60:.0f} 1960Z" fill="{col}"/>'
    o += f'<path d="{d}" stroke="{rim}" stroke-width="6" fill="none" opacity=".8" stroke-linejoin="round" stroke-linecap="round"/>'
    o += f'<path d="{d}" stroke="#fff6c8" stroke-width="2" fill="none" opacity=".3" transform="translate(0,-4)" stroke-linejoin="round"/>'
    for q, (cx, cy) in enumerate(_cr_pts(bd, 40)[2:-1] + _cr_pts(hr, 14)[1:-1]):     # arboledas sobre la cresta
        rr = r.uniform(10, 19) * sc; o += f'<circle cx="{cx:.0f}" cy="{cy + rr * .4:.0f}" r="{rr:.0f}" fill="{rim}" opacity="{r.uniform(.28, .5):.2f}"/>'
    o += '</g>'
    fx, fy = x0 + 1200 * sc, base_y - 392 * sy
    if crown:
        o += (f'<g class="{p}-crown"><circle cx="{fx:.0f}" cy="{fy - 20 * sc:.0f}" r="{200 * sc:.0f}" fill="url(#{p}-sun)" opacity=".8"/>'
              + "".join(f'<path transform="translate({fx + math.cos(a) * 64 * sc:.0f},{fy + 6 * sc + math.sin(a) * 26 * sc:.0f}) rotate({math.degrees(a) + 90:.0f})" d="M0 0 Q8 -15 0 -32 Q-8 -15 0 0Z" fill="{ML_GREEN2 if k % 2 else ML_GOLD}"/>'
                        for k, a in enumerate([-math.pi * .95 + j * math.pi * .9 / 8 for j in range(9)])) + '</g>')
    ex, ey = x0 + 1136 * sc, base_y - 332 * sy
    o += f'<circle class="{p}-meye" cx="{ex:.0f}" cy="{ey:.0f}" r="{6 * sc:.1f}" fill="{ML_EYE}" opacity=".95"/><circle class="{p}-meye" cx="{ex:.0f}" cy="{ey:.0f}" r="{26 * sc:.0f}" fill="{ML_EYE}" opacity=".2" filter="url(#{p}-soft)"/>'
    if mist:
        for q in range(3):
            yy = base_y - 40 * sy - q * 120 * sy
            o += f'<ellipse class="{p}-mmist" cx="{x0 + (300 + q * 420) * sc:.0f}" cy="{yy:.0f}" rx="{300 * sc:.0f}" ry="{34 * sc:.0f}" fill="#e8f4dc" opacity=".16" filter="url(#{p}-blur)"/>'
    return o

def cascada(p, x, y0, y1, w=44, cls="fall", col="#dff2f0", top_w=None):
    """cascada: cinta de agua con rayas que bajan (anímala con CASC) y bruma al pie. Recorte con el ancho w."""
    h = y1 - y0; cid = f"{p}-fc{int(x)}{int(y0)}"; tw = top_w or w * .7
    o = (f'<clipPath id="{cid}"><path d="M{x - tw / 2:.0f} {y0} L{x + tw / 2:.0f} {y0} L{x + w / 2:.0f} {y1} L{x - w / 2:.0f} {y1}Z"/></clipPath>'
         f'<path d="M{x - tw / 2:.0f} {y0} L{x + tw / 2:.0f} {y0} L{x + w / 2:.0f} {y1} L{x - w / 2:.0f} {y1}Z" fill="{col}" opacity=".5"/><g clip-path="url(#{cid})" class="{p}-{cls}">')
    for k in range(-1, int(h / 64) + 2):
        for q, dx in enumerate((-.28, .05, .3)):
            o += f'<rect class="fs" x="{x + dx * w - 3:.0f}" y="{y0 + k * 64 + q * 21}" width="6" height="34" rx="3" fill="#fff" opacity="{.5 + .15 * q:.2f}"/>'
    o += f'</g><ellipse class="{p}-{cls}m" cx="{x}" cy="{y1}" rx="{w * .95:.0f}" ry="{w * .32:.0f}" fill="#fff" opacity=".55" filter="url(#{p}-soft)"/>'
    return o

def _serp_head(i, p, x, y, s, rot, col, dk, tongue=True, eye="#f2c14e"):
    o = f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.1f}) scale({s})"><g id="{i}-head">'
    o += (f'<path d="M-14 -34 Q46 -50 104 -26 Q134 -12 140 6 Q134 26 104 32 Q46 46 -14 38Z" fill="{col}"/><path d="M-14 -34 Q46 -50 104 -26 Q134 -12 140 6 Q96 -18 -14 -22Z" fill="{dk}" opacity=".55"/>'
          f'<path d="M-4 -10 L30 -22 L56 -6 L30 8Z M60 -10 L88 -16 L104 -2 L84 6Z" fill="{dk}" opacity=".6"/>'
          f'<path d="M126 10 Q82 28 20 22" stroke="#12200c" stroke-width="3.4" fill="none" stroke-linecap="round" opacity=".8"/><circle cx="130" cy="-4" r="3.4" fill="#12200c"/>'
          f'<circle cx="64" cy="-20" r="11" fill="{eye}"/><ellipse cx="64" cy="-20" rx="3.6" ry="9" fill="#12200c"/><circle cx="60" cy="-25" r="2.6" fill="#fff" opacity=".85"/>')
    if tongue: o += f'<g id="{i}-tg"><path d="M138 8 L196 8 M180 8 L204 -6 M180 8 L204 22" stroke="#d63a4a" stroke-width="6" fill="none" stroke-linecap="round"/></g>'
    return o + '</g></g>'

ANA_EMERGE = [(-700, 40), (-520, -10), (-360, 50), (-200, -20), (-60, -130), (30, -270), (130, -360), (260, -372), (360, -350)]
ANA_SWIM = [(-700, 0), (-520, -34), (-340, 22), (-170, -30), (0, 22), (170, -16), (330, -6)]
ANA_RISE = [(-420, 40), (-300, -10), (-160, 20), (-60, -90), (-10, -260), (40, -430), (120, -540), (230, -560)]

def anaconda(i, p, x, y, s=1.0, flip=1, tint=None, pts=None, r0=26, r1=46, n=52, col="#4f7a2c", dk="#1c3012", belly="#c8cf8a", shadow=False, tongue=True, eyecol="#f2c14e"):
    """anaconda gigante: cadena de segmentos .{i}-sg (anímalos con una onda desfasada) y cabeza {i}-head (con lengua {i}-tg). Cabeza hacia +x; flip=-1 la gira."""
    pts = pts or ANA_EMERGE; P = _cr_pts(pts, n); N = len(P)
    g = f'<g transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    for k, (cx, cy) in enumerate(P[:-1]):
        t = k / (N - 2); rr = r0 + (r1 - r0) * min(1, t * 1.5) ** .8
        nx, ny = P[k + 1]; ang = math.degrees(math.atan2(ny - cy, nx - cx))
        g += (f'<g class="{i}-sg"><circle cx="{cx:.0f}" cy="{cy:.0f}" r="{rr:.0f}" fill="{col}"/>'
              f'<ellipse cx="{cx:.0f}" cy="{cy + rr * .42:.0f}" rx="{rr * .86:.0f}" ry="{rr * .46:.0f}" fill="{belly}" opacity=".5"/>'
              + (f'<ellipse cx="{cx:.0f}" cy="{cy - rr * .15:.0f}" rx="{rr * .5:.0f}" ry="{rr * .42:.0f}" fill="{dk}" transform="rotate({ang:.0f} {cx:.0f} {cy:.0f})"/><ellipse cx="{cx - rr * .12:.0f}" cy="{cy - rr * .28:.0f}" rx="{rr * .16:.0f}" ry="{rr * .1:.0f}" fill="#fff" opacity=".22"/>' if k % 3 == 0 else '')
              + '</g>')
    ex, ey = P[-1]; px, py = P[-3]; ang = math.degrees(math.atan2(ey - py, ex - px))
    g += _serp_head(i, p, ex, ey, r1 / 40.0, ang, col, dk, tongue, eyecol)
    if shadow: g = f'<ellipse cx="0" cy="8" rx="{r1 * 6}" ry="14" fill="#000" opacity=".28"/>' + g
    return g + '</g></g>'

def anaconda_coils(i, p, cx, cy, rx=210, gap=120, turns=3, r=30, col="#4f7a2c", dk="#1c3012", ry=None, head_pos=None, head_rot=-20, head_s=1.25):
    """anillos de anaconda alrededor de una figura. Devuelve (atrás, delante): pon `atrás` antes de la figura y `delante` después. La cabeza va en `delante` (id {i}-head)."""
    ry = ry or rx * .26; back = front = ""
    for k in range(turns):
        yy = cy + k * gap; sh = 14 * ((-1) ** k)
        a = f"M{cx - rx} {yy + sh} A{rx} {ry} 0 0 1 {cx + rx} {yy - sh}"; b = f"M{cx - rx} {yy + sh} A{rx} {ry} 0 0 0 {cx + rx} {yy - sh}"
        for part, d in (("back", a), ("front", b)):
            seg = (f'<g class="{i}-ring"><path d="{d}" stroke="{col}" stroke-width="{r * 2}" fill="none" stroke-linecap="round"/><path d="{d}" stroke="{dk}" stroke-width="{r * 1.05}" fill="none" stroke-dasharray="26 62" stroke-linecap="butt"/>'
                   f'<path d="{d}" stroke="#d9dfa0" stroke-width="{r * .5}" fill="none" opacity=".25" transform="translate(0,{r * .45})"/></g>')
            if part == "back": back += seg
            else: front += seg
    hx, hy = head_pos or (cx + rx * .55, cy - 150)
    front += f'<path d="M{cx + rx - 10} {cy - 10} Q{cx + rx + 10} {cy - 90} {hx - 40:.0f} {hy + 20:.0f}" stroke="{col}" stroke-width="{r * 1.7}" fill="none" stroke-linecap="round"/>' + _serp_head(i, p, hx, hy, head_s, head_rot, col, dk)
    return back, front

def danta(i, p, x, y, s=1.0, flip=1, tint=None, rider="", shadow=True, col="#4a3c34", belly="#8a7666"):
    """danta (tapir) mirando a +x (flip=-1 a la izquierda). ≈ 650 px de largo, lomo a y≈-290. Rig: {i}-body {i}-head {i}-lf {i}-lb (patas cercanas) {i}-lf2 {i}-lb2 (lejanas) {i}-tail; `rider` va sobre el lomo"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    if shadow: g += '<ellipse cx="40" cy="4" rx="300" ry="14" fill="#000" opacity=".28"/>'
    leg = lambda dk: (f'<path d="M-20 0 L-24 140 Q-28 156 -12 162 L14 162 Q28 158 22 140 L18 0Z" fill="{dk}"/><path d="M-16 150 Q0 160 18 150 L16 164 L-14 164Z" fill="#1a1410"/>')
    g += limb(f"{i}-lb2", -140, -150, leg("#2a211c")) + limb(f"{i}-lf2", 160, -150, leg("#2a211c"))
    g += f'<g id="{i}-body">'
    g += (f'<path d="M-260 -172 C-262 -248 -130 -296 20 -290 C168 -286 252 -262 306 -216 L350 -176 C336 -126 252 -92 160 -104 C70 -84 -50 -84 -150 -98 C-226 -104 -258 -122 -260 -172Z" fill="{col}"/>'
          f'<path d="M-230 -128 C-150 -86 -40 -80 70 -90 C170 -92 270 -100 336 -140 C320 -108 250 -82 160 -94 C60 -76 -60 -78 -150 -92 C-200 -96 -232 -108 -230 -128Z" fill="{belly}" opacity=".55"/>'
          f'<path d="M-200 -240 C-110 -290 40 -304 190 -282 C250 -270 290 -246 306 -216 C240 -250 120 -270 20 -266 C-70 -262 -150 -250 -200 -240Z" fill="#241a14" opacity=".7"/>'
          f'<path d="M-170 -210 C-90 -250 20 -256 120 -240" stroke="#fff" stroke-opacity=".12" stroke-width="8" fill="none" stroke-linecap="round"/>'
          f'<path d="M-258 -190 C-286 -192 -296 -170 -280 -150 C-270 -160 -262 -168 -260 -176Z" fill="#241a14"/>')       # cola corta
    g += f'<g id="{i}-tail"><path d="M-258 -180 Q-288 -176 -286 -150" stroke="{col}" stroke-width="16" fill="none" stroke-linecap="round"/></g>'
    g += rider + '</g>'
    g += limb(f"{i}-lb", -170, -150, leg(col)) + limb(f"{i}-lf", 130, -150, leg(col))
    # cabeza con trompa caída, orejas de punta blanca
    g += f'<g transform="translate(300,-226)"><g id="{i}-head">'
    g += (f'<path d="M-40 -34 C-6 -66 70 -62 106 -30 C150 -2 186 22 192 54 C196 82 170 90 152 72 C138 58 132 44 106 42 C70 44 20 40 -22 12 C-44 -2 -50 -22 -40 -34Z" fill="{col}"/>'
          f'<path d="M102 -34 C140 -6 182 22 192 54 C196 82 170 90 152 72 C168 54 150 20 100 -4Z" fill="{belly}" opacity=".5"/>'
          f'<path d="M-20 18 C30 38 90 40 130 30" stroke="#e6dcc6" stroke-width="12" fill="none" stroke-linecap="round" opacity=".35"/>'
          f'<path d="M-34 -30 C-60 -64 -52 -92 -26 -84 C-22 -60 -16 -42 -14 -30Z" fill="#241a14"/><ellipse cx="-34" cy="-88" rx="14" ry="22" fill="{col}" transform="rotate(-18 -34 -88)"/><ellipse cx="-38" cy="-102" rx="10" ry="13" fill="#f1ead8" transform="rotate(-18 -38 -102)"/>'
          f'<circle cx="62" cy="-18" r="9" fill="#120c08"/><circle cx="59" cy="-21" r="3" fill="#fff" opacity=".85"/><ellipse cx="150" cy="22" rx="9" ry="5" fill="#120c08" opacity=".7" transform="rotate(30 150 22)"/>'
          f'<path d="M-30 -40 C10 -60 60 -58 96 -34" stroke="#fff" stroke-opacity=".14" stroke-width="6" fill="none" stroke-linecap="round"/>')
    g += '</g></g>'
    return g + '</g></g>'

def reina_rider(i, p, s=1.0, glow=True, dress="#2f8a4a", dress2="#58b65a", skin="#c98f6a", hair="#120d0a"):
    """María Lionza sentada de lado sobre el lomo de la danta (coordenadas del lomo; pies a y≈0 = lomo). Corona de hojas y flores con aura dorada"""
    g = f'<g transform="translate(-10,-262) scale({s})">'
    if glow: g += f'<circle cx="14" cy="-170" r="170" fill="url(#{p}-gold)" opacity=".55"/>'
    g += (f'<path id="{i}-hairb" d="M-6 -214 C-60 -190 -96 -110 -70 -20 C-50 -60 -34 -104 -14 -150Z" fill="{hair}"/>'
          f'<path d="M-70 8 C-90 -50 -40 -118 -10 -152 L52 -152 C74 -100 96 -40 140 6 C60 24 -20 24 -70 8Z" fill="{dress}"/><path d="M52 -152 C74 -100 96 -40 140 6 C110 16 80 20 50 22 C60 -30 56 -100 40 -152Z" fill="#000" opacity=".16"/>'
          f'<path d="M-52 -8 Q10 14 120 0" stroke="{ML_GOLD}" stroke-width="6" fill="none"/><path d="M-28 -90 Q20 -70 70 -90" stroke="{dress2}" stroke-width="7" fill="none" opacity=".7"/>'
          f'<path d="M-12 -152 Q18 -166 48 -152 L44 -100 Q18 -90 -8 -100Z" fill="#efe6d2"/><path d="M-6 -152 Q18 -138 42 -152" stroke="{ML_GOLD}" stroke-width="4" fill="none"/>'
          f'<path d="M40 -140 Q70 -110 96 -92" stroke="{skin}" stroke-width="15" fill="none" stroke-linecap="round"/>'
          f'<rect x="8" y="-176" width="20" height="28" rx="8" fill="{skin}"/><ellipse cx="18" cy="-206" rx="36" ry="38" fill="{skin}"/>'
          f'<path d="M-20 -204 C-22 -250 6 -258 28 -250 C54 -244 56 -216 50 -196 C48 -214 36 -226 12 -226 C-6 -224 -16 -214 -20 -204Z" fill="{hair}"/>'
          f'<g id="{i}-eye"><ellipse cx="34" cy="-208" rx="7" ry="6" fill="#fff"/><circle cx="36" cy="-208" r="4.2" fill="{ML_EYE}"/><circle cx="35" cy="-209" r="1.6" fill="#fff"/></g>'
          f'<path d="M30 -190 Q38 -186 44 -190" stroke="#8a3a30" stroke-width="3" fill="none" stroke-linecap="round"/>')
    g += f'<g id="{i}-crown">' + "".join(f'<path transform="translate({18 + math.cos(a) * 36:.0f},{-232 + math.sin(a) * 15:.0f}) rotate({math.degrees(a) + 90:.0f})" d="M0 0 Q7 -13 0 -28 Q-7 -13 0 0Z" fill="{ML_GREEN2 if k % 2 else ML_GOLD}"/>' for k, a in enumerate([-math.pi + j * math.pi / 6 for j in range(7)])) + '</g>'
    return g + '</g>'

REINA_HEXT = ('<path d="M-52 -34 Q0 -58 52 -34 L52 -22 Q0 -46 -52 -22Z" fill="#2f8a4a"/>' + "".join(f'<path transform="translate({k * 17},{-40 - (3 - abs(k)) * 4}) rotate({k * 14})" d="M0 0 Q9 -16 0 -36 Q-9 -16 0 0Z" fill="{ML_GREEN2 if k % 2 else "#2f8a4a"}"/>' for k in range(-3, 4))
              + f'<circle cx="0" cy="-36" r="9" fill="{ML_GOLD}"/><circle cx="-26" cy="-34" r="6" fill="#f08aa0"/><circle cx="26" cy="-34" r="6" fill="#f08aa0"/><circle cx="0" cy="-36" r="4" fill="#fff6c8"/>')
REINA_BEXT = (f'<path d="M-36 -226 Q0 -246 36 -226 L56 -150 Q0 -120 -56 -150Z" fill="#2f8a4a"/><path d="M-36 -226 Q0 -246 36 -226" stroke="{ML_GOLD}" stroke-width="5" fill="none"/>'
              + "".join(f'<path transform="translate({sx * 30},{-196 + k * 22}) rotate({sx * 40})" d="M0 0 Q8 -12 0 -26 Q-8 -12 0 0Z" fill="{ML_GREEN2}"/>' for sx in (-1, 1) for k in range(3))
              + f'<circle cx="0" cy="-200" r="9" fill="{ML_GOLD}"/><circle cx="0" cy="-200" r="4.5" fill="#fff6c8"/>')

def reina(i, p, x, y, s=1.0, flip=1, tint=None, face="front", state="calm", **kw):
    """María Lionza de pie (rig de person): vestido verde, manto y corona de hojas y flores, ojos verdes, cabello largo negro"""
    return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#c98f6a", hair="#120d0a", shirt="#efe6d2", skirt="#2f8a4a", flip=flip, tint=tint, hairstyle="long", bext=REINA_BEXT, hext=REINA_HEXT if face != "back" else "", iris=ML_EYE, **kw)

def princesa(i, p, x, y, s=1.0, flip=1, tint=None, face="front", state="calm", **kw):
    """la hija del cacique (rig de person; cinta con plumas, trenzas, manta clara)"""
    return muisca(i, p, x, y, s, flip, tint, "woman", face, state, ("#efe6d2", "#a8452f"), "#b9825a", None, "#d9a441", "#e8c85a")

def hoja_grande(i, x, y, s=1.0, rot=0, col="#4fae52", dk="#2a7a38", glow=True, p=None):
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}">'
    if glow and p: g += f'<circle cx="0" cy="-70" r="140" fill="url(#{p}-gc-lf)" opacity=".7"/>'
    g += (f'<path d="M0 0 C-86 -40 -92 -150 0 -210 C92 -150 86 -40 0 0Z" fill="{col}"/><path d="M0 0 C46 -40 64 -120 0 -210 C-20 -120 -10 -50 0 0Z" fill="{dk}" opacity=".5"/>'
          f'<path d="M0 6 L0 -204" stroke="#d8f0b0" stroke-width="5" stroke-linecap="round"/>' + "".join(f'<path d="M0 {-30 - k * 34} Q{sx * 36} {-48 - k * 34} {sx * 56} {-72 - k * 34 + 18 * k}" stroke="#d8f0b0" stroke-width="3" fill="none" stroke-linecap="round" opacity=".8"/>' for k in range(4) for sx in (-1, 1)))
    return g + '</g></g>'

def lena_bext():
    """haz de leña atado a la espalda (para person(... bext=...) de espaldas o de lado)"""
    return ('<g transform="rotate(-18 0 -130)">' + "".join(f'<rect x="{-62 + k * 22}" y="-292" width="17" height="250" rx="8" fill="{["#6a4a30", "#5a3c26", "#7a5a3a"][k % 3]}"/>' for k in range(6))
            + '<path d="M-70 -200 L70 -200 M-70 -150 L70 -150" stroke="#c8b078" stroke-width="7"/></g>')

def bailarines(p, cx, cy, n, rx=300, ry=70, seed=5, col="#0b1a14", rim="#ff9a3a", cls="bl", s=1.0):
    """círculo de bailarines (siluetas con falda y brazos en alto) alrededor de (cx,cy); cada uno = <g class="{p}-{cls}"> con brazos .{p}-{cls}a para balancear. Los de atrás primero."""
    r = R(seed); items = []
    for k in range(n):
        a = k * 2 * math.pi / n + r.uniform(-.15, .15); items.append((cy + math.sin(a) * ry, cx + math.cos(a) * rx, a))
    o = ""
    for yy, xx, a in sorted(items):
        sc_ = s * (.78 + .32 * (yy - (cy - ry)) / (2 * ry)); up = 1 if math.cos(a) > 0 else -1
        o += (f'<g transform="translate({xx:.0f},{yy:.0f}) scale({sc_:.2f})"><g class="{p}-{cls}"><ellipse cx="0" cy="4" rx="40" ry="9" fill="#000" opacity=".3"/>'
              f'<path d="M-24 -150 Q0 -164 24 -150 L62 0 L-62 0Z" fill="{col}"/><circle cx="0" cy="-186" r="21" fill="{col}"/><path d="M-20 -200 Q0 -226 20 -200Z" fill="{col}"/>'
              f'<path d="M24 -150 L62 0" stroke="{rim}" stroke-width="3" fill="none" opacity=".7"/><circle cx="{up * 16}" cy="-188" r="18" fill="{rim}" opacity=".16"/>'
              f'<g class="{p}-{cls}a"><path d="M-16 -138 Q-54 -170 -46 -226" stroke="{col}" stroke-width="13" fill="none" stroke-linecap="round"/><path d="M16 -138 Q54 -170 46 -226" stroke="{col}" stroke-width="13" fill="none" stroke-linecap="round"/></g>'
              f'</g></g>')
    return o

def ofrenda_ml(p, x, y, s=1.0, cls="of"):
    """ofrenda: paño, flores, frutas, tabaco y velas (llamas .{p}-{cls}f)"""
    o = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="10" rx="260" ry="26" fill="#000" opacity=".3"/><path d="M-250 0 L250 0 L270 36 L-270 36Z" fill="#8a2a3a"/><path d="M-250 0 L250 0" stroke="{ML_GOLD}" stroke-width="5"/>'
    for k, (fx, c1) in enumerate(((-180, "#f08aa0"), (-120, "#ffd45a"), (120, "#f06a5a"), (190, "#ff9ad0"))):
        o += f'<circle cx="{fx}" cy="-14" r="20" fill="{c1}"/><circle cx="{fx}" cy="-14" r="8" fill="#fff6c8"/><path d="M{fx} 6 L{fx} -2" stroke="#2f8a4a" stroke-width="5"/>'
    o += f'<circle cx="-60" cy="-16" r="22" fill="#e8a028"/><circle cx="-56" cy="-22" r="7" fill="#fff" opacity=".3"/><circle cx="64" cy="-16" r="20" fill="#d84a2a"/>'
    for k, vx in enumerate((-30, 0, 30)):
        o += f'<rect x="{vx - 7}" y="{-62 - (k % 2) * 14}" width="14" height="{62 + (k % 2) * 14}" rx="3" fill="#efe3c0"/><path class="{p}-{cls}f" d="M{vx} {-92 - (k % 2) * 14} Q{vx + 9} {-74 - (k % 2) * 14} {vx} {-60 - (k % 2) * 14} Q{vx - 9} {-74 - (k % 2) * 14} {vx} {-92 - (k % 2) * 14}Z" fill="#ffd77a"/>'
    return o + '</g>'

def ojos_ml(p, i, x, y, s=1.0, gap=62, col=ML_EYE, glow=True):
    """los ojos verdes de María Lionza (almendra, iris que brilla, pupila, pestañas) sobre la silueta apenas insinuada del rostro. id {i}-eyes (par; {i}-eyes-L/R)"""
    o = f'<g transform="translate({x},{y}) scale({s})"><g id="{i}">'
    o += '<path d="M-150 -86 Q-110 -150 0 -154 Q110 -150 150 -86" stroke="#fff6c8" stroke-opacity=".10" stroke-width="10" fill="none"/>'
    for sg, nm in ((-1, "L"), (1, "R")):
        cx = sg * gap
        o += f'<g id="{i}-eyes-{nm}">'
        if glow: o += f'<ellipse cx="{cx}" cy="0" rx="66" ry="40" fill="{col}" opacity=".20" filter="url(#{p}-soft)"/>'
        o += (f'<path d="M{cx - 46} 4 Q{cx} -34 {cx + 46} 4 Q{cx} 28 {cx - 46} 4Z" fill="#eaf6e8"/><circle cx="{cx}" cy="-2" r="23" fill="{col}"/><circle cx="{cx}" cy="-2" r="23" fill="none" stroke="#0b5a2e" stroke-width="3.4" opacity=".7"/>'
              f'<circle cx="{cx}" cy="-2" r="10.5" fill="#06140c"/><circle cx="{cx - 7}" cy="-10" r="5" fill="#fff" opacity=".95"/><circle cx="{cx + 7}" cy="4" r="2.4" fill="#fff" opacity=".7"/>'
              f'<path d="M{cx - 50} 4 Q{cx} -40 {cx + 50} 4" stroke="#0a0f0c" stroke-width="6" fill="none" stroke-linecap="round"/>'
              f'<path d="M{cx - 48} 2 q-10 -4 -18 -12 M{cx + 48} 2 q10 -4 18 -12 M{cx - 30} -22 q-4 -8 -8 -14" stroke="#0a0f0c" stroke-width="3.6" fill="none" stroke-linecap="round"/></g>')
    return o + '</g></g>'

def sendero_luces(p, pts, cls="tl", core="#fff1b0"):
    """hilera de lucecitas (velas de los peregrinos) sobre una lista de puntos; cada una = círculo .{p}-{cls} + resplandor .{p}-{cls}g"""
    o = ""
    for k, (x, y, s_) in enumerate(pts):
        o += f'<circle class="{p}-{cls}g" cx="{x:.0f}" cy="{y:.0f}" r="{30 * s_:.0f}" fill="url(#{p}-lamp)" opacity=".8"/><circle class="{p}-{cls}" cx="{x:.0f}" cy="{y:.0f}" r="{5.5 * s_:.1f}" fill="{core}"/>'
    return o


# ====================================================================== EL ÁNIMA SOLA (episodio 15)
# La estampa popular de las ánimas del purgatorio: mujer entre llamas con las cadenas rotas en las muñecas. Velas, remolino de viento caliente,
# calendario, papel de deuda, alma solitaria y el fondo del purgatorio. Todo mira al frente; los pies de la ánima en (0,0).
AN = dict(dress="#5b4a58", dress2="#3a2c3c", rim="#ff9a3a", skin="#d9c6b8", hair="#08060c", fl_o="#ff5a14", fl_m="#ffa22e", fl_i="#fff0a0", chain="#aeb9cf")

def _tg(cx, w, h, lean=0):
    """lengua de fuego: base en y=0 entre cx-w y cx+w, punta en y=-h"""
    return (f"M{cx - w:.0f} 0 C{cx - w * 1.15:.0f} {-h * .42:.0f} {cx - w * .25 + lean:.0f} {-h * .6:.0f} {cx + lean:.0f} {-h:.0f} "
            f"C{cx + w * .3 + lean:.0f} {-h * .6:.0f} {cx + w * 1.15:.0f} {-h * .4:.0f} {cx + w:.0f} 0Z")

def _an_fl(i, kind="b"):
    """llamas de la ánima. kind 'b': detrás (altas, ids {i}-fa/-fb/-fc); kind 'f': delante del dobladillo (bajas, ids {i}-ga/-gb)"""
    if kind == "b":
        sp = [(-150, 46, 250, -14), (-96, 52, 330, 8), (-40, 56, 400, -10), (22, 58, 440, 12), (82, 54, 340, -8), (138, 48, 270, 14)]
        cols = (("fa", AN["fl_o"], 1.0), ("fb", AN["fl_m"], .72), ("fc", AN["fl_i"], .44)); ty = -18
    else:
        sp = [(-176, 38, 104, 10), (-122, 40, 130, 8), (-62, 44, 160, -6), (0, 46, 180, 4), (62, 44, 150, -8), (122, 40, 122, 6), (176, 38, 100, -10)]
        cols = (("ga", AN["fl_o"], 1.0), ("gb", AN["fl_m"], .64)); ty = -4
    o = ""
    for nm, col, k in cols:
        o += f'<g id="{i}-{nm}" transform="translate(0,{ty})">' + "".join(f'<path d="{_tg(cx, w * k, h * k, ln * k)}" fill="{col}"/>' for cx, w, h, ln in sp) + '</g>'
    return o

def anima(i, p, x, y, s=1.0, flip=1, face="front", tint=None, sil=False, eyes_on=False, flames=True, chains=True, glow=True, r_glow=380, tears=True):
    """El Ánima Sola (≈ 470 px de alto con los brazos en alto; cabeza en y≈-378). Mujer de vestido ceniza con las manos en alto, grilletes y cadenas rotas, entre llamas.
    ids: {i}-pos > {i} > {i}-glow {i}-fa/-fb/-fc (llamas traseras) {i}-hairb {i}-body {i}-aL/-aR (brazos) {i}-chL/-chR (cadenas) {i}-head {i}-eyes {i}-eg (ojos de brasa) {i}-mouth {i}-tear {i}-ga/-gb (llamas delanteras).
    face='front'|'back'. sil=True: silueta negra (los ojos siguen brillando)."""
    dr, dr2, sk, hr = (AN["dress"], AN["dress2"], AN["skin"], AN["hair"]) if not sil else ("#0b0810", "#0b0810", "#0b0810", "#0b0810")
    rim = AN["rim"]; ch = AN["chain"]
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    if glow: g += f'<g id="{i}-glow"><circle cx="0" cy="-230" r="{r_glow}" fill="url(#{p}-fire)"/></g>'
    if flames: g += _an_fl(i, "b")
    g += f'<g id="{i}-hairb"><path d="M-52 -404 Q-98 -250 -76 -84 Q0 -58 76 -84 Q98 -250 52 -404Z" fill="{hr}"/></g>'
    g += (f'<g id="{i}-body"><path d="M-44 -318 Q-54 -236 -72 -150 Q-98 -74 -124 -30 Q0 -2 124 -30 Q98 -74 72 -150 Q54 -236 44 -318 Q0 -334 -44 -318Z" fill="{dr}"/>'
          f'<path d="M-30 -300 Q-60 -200 -96 -60" stroke="{dr2}" stroke-width="9" fill="none" opacity=".75"/><path d="M26 -300 Q54 -200 88 -60" stroke="{dr2}" stroke-width="9" fill="none" opacity=".75"/>'
          f'<path d="M-124 -30 Q0 -2 124 -30" stroke="{rim}" stroke-width="6" fill="none" opacity=".85"/><path d="M-44 -318 Q-54 -236 -72 -150" stroke="{rim}" stroke-width="3" fill="none" opacity=".4"/>'
          f'<path d="M-38 -318 Q0 -300 38 -318 L34 -300 Q0 -284 -34 -300Z" fill="{dr2}"/></g>')
    for side, ax in (("L", -1), ("R", 1)):
        sx = 40 * ax; wx, wy = 132 * ax, -462
        arm = (f'<g id="{i}-a{side}"><path d="M{sx} -312 Q{sx + 56 * ax} -350 {wx} {wy}" stroke="{dr}" stroke-width="26" stroke-linecap="round" fill="none"/>'
               f'<path d="M{sx + 44 * ax} -352 Q{sx + 74 * ax} -404 {wx} {wy + 22}" stroke="{sk}" stroke-width="17" stroke-linecap="round" fill="none"/><circle cx="{wx}" cy="{wy - 6}" r="13" fill="{sk}"/>')
        if chains:
            arm += f'<ellipse cx="{wx}" cy="{wy + 24}" rx="19" ry="9" fill="{ch}" stroke="#51586a" stroke-width="3"/><g id="{i}-ch{side}">'
            for k in range(3):
                arm += f'<ellipse cx="{wx}" cy="{wy + 42 + k * 19}" rx="{7 if k % 2 == 0 else 10}" ry="{10 if k % 2 == 0 else 6}" fill="none" stroke="{ch}" stroke-width="4"/>'
            arm += f'<path d="M{wx - 8} {wy + 100} Q{wx - 15} {wy + 114} {wx - 7} {wy + 124}" stroke="{ch}" stroke-width="4" fill="none" stroke-linecap="round"/></g>'
        g += arm + '</g>'
    if face == "front":
        g += (f'<g id="{i}-head"><rect x="-12" y="-352" width="24" height="30" fill="{sk}"/><ellipse cx="0" cy="-378" rx="32" ry="39" fill="{sk}"/>'
              f'<path d="M-35 -386 Q-35 -432 0 -432 Q35 -432 35 -386 Q20 -410 0 -408 Q-20 -410 -35 -386Z" fill="{hr}"/><path d="M-35 -386 Q-40 -330 -48 -296 M35 -386 Q40 -330 48 -296" stroke="{hr}" stroke-width="12" fill="none"/>'
              f'<path d="M-22 -392 Q-13 -397 -4 -391 M22 -392 Q13 -397 4 -391" stroke="{hr}" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
              f'<g id="{i}-eyes"><ellipse cx="-13" cy="-380" rx="8" ry="6.5" fill="#f6f1de"/><circle cx="-13" cy="-379" r="3.8" fill="#1a1410"/><ellipse cx="13" cy="-380" rx="8" ry="6.5" fill="#f6f1de"/><circle cx="13" cy="-379" r="3.8" fill="#1a1410"/></g>'
              f'<g id="{i}-eg" opacity="{1 if eyes_on else 0}"><circle cx="-13" cy="-380" r="12" fill="#ff7a2a" opacity=".38"/><circle cx="13" cy="-380" r="12" fill="#ff7a2a" opacity=".38"/><circle cx="-13" cy="-380" r="6" fill="#ffd27a"/><circle cx="13" cy="-380" r="6" fill="#ffd27a"/></g>'
              f'<path id="{i}-mouth" d="M-9 -358 Q0 -354 9 -358" stroke="#7a3a3a" stroke-width="3.2" fill="none" stroke-linecap="round"/>'
              f'<path id="{i}-tear" d="M-16 -372 Q-21 -359 -16 -352 Q-11 -359 -16 -372Z" fill="#bfe0ff" opacity="{.85 if tears else 0}"/></g>')
    else:
        g += f'<g id="{i}-head"><ellipse cx="0" cy="-378" rx="34" ry="40" fill="{hr}"/><path d="M-30 -396 Q0 -420 30 -396" stroke="#fff" stroke-opacity=".1" stroke-width="5" fill="none"/></g>'
    if flames: g += _an_fl(i, "f")
    return g + '</g></g>'

def anima_busto(i, p, x, y, s=1.0, **kw):
    """la misma ánima pensada para primer plano (escala 2,2-3,0: la cabeza queda en y ≈ y − 378·s): sin llamas delanteras"""
    return anima(i, p, x, y, s, **kw)

def alma(i, p, x, y, s=1.0, col="#cfe4ff"):
    """un alma solitaria: llamita blanco-azulada con ojos tristes y halo (centro del cuerpo en (0,-40))"""
    return (f'<g id="{i}-pos" transform="translate({x},{y}) scale({s})"><g id="{i}"><circle id="{i}-halo" cx="0" cy="-40" r="170" fill="url(#{p}-aura)"/>'
            f'<path d="M0 -140 C22 -96 54 -70 54 -24 C54 12 30 32 0 32 C-30 32 -54 12 -54 -24 C-54 -70 -22 -96 0 -140Z" fill="{col}" opacity=".92"/>'
            f'<path d="M0 -92 C12 -66 28 -52 28 -24 C28 -2 16 14 0 14 C-16 14 -28 -2 -28 -24 C-28 -52 -12 -66 0 -92Z" fill="#fff"/>'
            f'<ellipse cx="-10" cy="-20" rx="3.6" ry="6" fill="#4a5a7a"/><ellipse cx="10" cy="-20" rx="3.6" ry="6" fill="#4a5a7a"/><path d="M-6 -4 Q0 -8 6 -4" stroke="#4a5a7a" stroke-width="2.6" fill="none" stroke-linecap="round"/></g></g>')

def candela(i, p, x, y, s=1.0, lit=True, h=70, col="#efe3c0", glow=True, r_glow=180):
    """vela de cera con llama {i}-fl, brillo {i}-lg y humo {i}-sm (opacity 0; se muestra al apagarla). Base en (x,y). lit=False: llama y brillo ocultos"""
    o = "1" if lit else "0"
    g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="6" rx="34" ry="8" fill="#000" opacity=".35"/>'
    g += (f'<rect x="-16" y="{-h}" width="32" height="{h}" rx="5" fill="{col}"/><path d="M-16 {-h + 8} Q-4 {-h + 20} -16 {-h + 40}" stroke="#cdbd96" stroke-width="4" fill="none"/>'
          f'<ellipse cx="0" cy="{-h}" rx="16" ry="5" fill="#fff6dc"/><rect x="-1.5" y="{-h - 12}" width="3" height="12" fill="#2a1c12"/>')
    if glow: g += f'<circle id="{i}-lg" cx="0" cy="{-h - 40}" r="{r_glow}" fill="url(#{p}-fire)" opacity="{o}"/>'
    g += f'<g id="{i}-fl" opacity="{o}">{llama_chica(0, -h - 6, .5)}</g>'
    g += f'<path id="{i}-sm" d="M0 {-h - 12} C-18 {-h - 60} 20 {-h - 100} -4 {-h - 170}" stroke="#cfd6e4" stroke-width="7" fill="none" stroke-linecap="round" opacity="0"/>'
    return g + '</g>'

def torbellino(p, cx, cy, s=1.0, n=8, cls="tb", col="#ff9a3a", col2="#ffe0a8"):
    """remolino de viento caliente: aros elípticos apilados que se ensanchan hacia arriba (embudo). Base en (cx,cy). Aros .{p}-{cls} (anímalos con TORB)"""
    g = f'<g transform="translate({cx},{cy}) scale({s})"><ellipse cx="0" cy="-30" rx="60" ry="120" fill="url(#{p}-fire)" opacity=".5"/>'
    for k in range(n):
        yy = -k * 62; rx = 38 + k * 34; ry = 12 + k * 3.2
        g += (f'<ellipse class="{p}-{cls}" cx="0" cy="{yy}" rx="{rx}" ry="{ry:.0f}" fill="none" stroke="{col if k % 2 == 0 else col2}" stroke-width="{max(3.6, 11 - k * .7):.1f}" '
              f'stroke-dasharray="{90 + k * 8} {50 + k * 6}" stroke-linecap="round" opacity="{max(.35, .9 - k * .07):.2f}"/>')
    return g + '</g>'

def calendario(i, x, y, s=1.0, circ=(0, 1), paper="#f3ead2"):
    """hoja de calendario (7 columnas L M X J V S D, 5 filas) con el círculo rojo {i}-ci (trazo dibujable) en la casilla (col,fila)"""
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-210" y="-250" width="420" height="500" rx="16" fill="#000" opacity=".3" transform="translate(8,10)"/><rect x="-210" y="-250" width="420" height="500" rx="16" fill="{paper}"/>'
    g += '<rect x="-210" y="-250" width="420" height="86" rx="16" fill="#b8352a"/><rect x="-210" y="-190" width="420" height="26" fill="#b8352a"/>'
    g += '<text x="0" y="-186" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="56" fill="#fff3dc" letter-spacing="6">LUNES</text>'
    for c, L in enumerate("LMXJVSD"):
        g += f'<text x="{-174 + c * 58}" y="-128" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="600" font-size="30" fill="#7a2a22">{L}</text>'
    n = 0
    for r in range(5):
        for c in range(7):
            n += 1
            if n > 31: break
            g += f'<text x="{-174 + c * 58}" y="{-66 + r * 74}" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="500" font-size="38" fill="#3a2c24">{n}</text>'
    cx, cy = -174 + circ[0] * 58, -78 + circ[1] * 74
    g += f'<circle id="{i}-ci" cx="{cx}" cy="{cy}" r="31" fill="none" stroke="#d3261a" stroke-width="7" stroke-linecap="round" stroke-dasharray="196" stroke-dashoffset="196" transform="rotate(-90 {cx} {cy})"/>'
    return g + '</g>'

def papel_deuda(i, x, y, s=1.0, rot=-4):
    """papel de deuda: hoja con renglones y sello rojo ({i}-st) 'DEUDA'; el papel es {i}-pp"""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"><g id="{i}-pp"><rect x="-150" y="-200" width="300" height="400" rx="6" fill="#00000040" transform="translate(7,9)"/><rect x="-150" y="-200" width="300" height="400" rx="6" fill="#efe3c4"/>'
    for k in range(9): g += f'<rect x="-116" y="{-150 + k * 30}" width="{232 if k % 3 else 170}" height="8" rx="3" fill="#8a7a5a" opacity=".55"/>'
    g += (f'<g id="{i}-st" transform="rotate(-14 20 70)"><rect x="-96" y="40" width="232" height="82" rx="8" fill="none" stroke="#c8261a" stroke-width="8"/>'
          f'<text x="20" y="104" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="64" fill="#c8261a" letter-spacing="6">DEUDA</text></g></g></g></g>')
    return g

def BG_PURG(p, seed=3, hz=1480):
    """el purgatorio: bóveda de roca negra con el resplandor del fuego abajo; llamas rastreras (.{p}-fw) y brasas (.{p}-emb). Necesita defs(p) (lo trae)"""
    r = R(seed)
    s = defs(p, "night") + (f'<defs><linearGradient id="{p}-pg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#040203"/><stop offset=".5" stop-color="#1a0806"/><stop offset="1" stop-color="#8a2a0a"/></linearGradient></defs>'
                            f'<rect width="1080" height="1920" fill="url(#{p}-pg)"/><circle cx="540" cy="{hz}" r="900" fill="url(#{p}-fire)" opacity=".75"/>')
    def _roca(sg):
        pts = [(0, 0), (430, 0)] + [(430 - 150 * t + r.randint(-26, 26), 60 + 1000 * t * 0.9 + r.randint(-20, 20)) for t in (.12, .25, .38, .5, .62, .74, .86)] + [(0, 1330)]
        P = "M" + " L".join(f"{(x if sg < 0 else 1080 - x):.0f} {y:.0f}" for x, y in pts) + "Z"
        return P, pts
    for sg in (-1, 1):
        P, pts = _roca(sg)
        s += f'<path d="{P}" fill="#070304"/>'
        s += '<path d="M' + " L".join(f"{(x if sg < 0 else 1080 - x):.0f} {y:.0f}" for x, y in pts[1:-1]) + '" stroke="#ff7a2a" stroke-opacity=".34" stroke-width="5" fill="none" stroke-linejoin="round"/>'
        for k in range(4):
            x, y = pts[2 + k * 2][0], pts[2 + k * 2][1]; xx = x if sg < 0 else 1080 - x
            s += f'<path d="M{xx - sg * 20:.0f} {y + 30:.0f} L{xx - sg * 120:.0f} {y + 90 + k * 30:.0f} L{xx - sg * 190:.0f} {y + 70 + k * 40:.0f}" stroke="#ff5a14" stroke-opacity=".5" stroke-width="4" fill="none"/>'
    for k in range(7):
        x0 = 450 + k * 30; hh = r.randint(70, 190)
        s += f'<path d="M{x0} 0 L{x0 + 34} 0 L{x0 + 17 + r.randint(-8, 8)} {hh}Z" fill="#0a0405"/>'
    for k in range(9):
        cx = 60 + k * 120 + r.randint(-30, 30); h = r.randint(150, 330); w = r.randint(48, 74)
        s += f'<g transform="translate(0,{hz + 440})"><path class="{p}-fw" d="{_tg(cx, w, h, r.randint(-16, 16))}" fill="{"#ff4a10" if k % 2 else "#ff7a1c"}" opacity=".9"/></g>'
    s += brasas(p, 22, seed + 4, 80, 1000, 1050, 1700)
    return s


# =========================================================== KIT · EP. 16 · La Virgen de Coromoto y el cacique (no terror, FHD)
VG_MANTLE, VG_MANTLE2, VG_GOLD, VG_VEIL = "#3b6db5", "#27497f", "#f2c14e", "#f4efe2"

def halo_rayos(i, r=120, n=14, col="#ffe8a0", op=.55):
    """halo de rayos suaves centrado en (0,0): {i}-halo (el grupo que gira) y un disco de luz"""
    rr = "".join(f'<path transform="rotate({k * 360 / n:.1f})" d="M-9 -{r * .62:.0f} L0 -{r * 1.5:.0f} L9 -{r * .62:.0f}Z" fill="{col}" opacity="{op * (.55 if k % 2 else 1):.2f}"/>' for k in range(n))
    return f'<g id="{i}-halo">{rr}<circle r="{r * .62:.0f}" fill="{col}" opacity="{op * .55:.2f}"/><circle r="{r * .5:.0f}" fill="none" stroke="{VG_GOLD}" stroke-width="5" opacity=".9"/></g>'

def _vg_bext():
    """manto azul con ribete dorado y el niño en brazos (coordenadas de cuerpo de person: hombros y≈-226, cintura y≈-150, suelo y=0)"""
    m = (f'<path d="M-44 -232 Q0 -254 44 -232 L96 -40 Q100 0 70 6 L-70 6 Q-100 0 -96 -40Z" fill="{VG_MANTLE}"/>'
         f'<path d="M-44 -232 Q0 -254 44 -232 L96 -40 Q100 0 70 6" stroke="{VG_GOLD}" stroke-width="6" fill="none"/>'
         f'<path d="M-44 -232 L-96 -40 Q-100 0 -70 6" stroke="{VG_GOLD}" stroke-width="6" fill="none"/>'
         f'<path d="M-30 -226 Q0 -210 30 -226 L34 -60 Q0 -48 -34 -60Z" fill="{VG_MANTLE2}" opacity=".55"/>'
         f'<path d="M-58 -150 Q0 -120 58 -150" stroke="{VG_GOLD}" stroke-width="3" fill="none" opacity=".7"/>')
    kid = (f'<g transform="translate(-8,-168)"><path d="M-26 22 Q-30 -22 -8 -26 Q16 -28 22 22Z" fill="{VG_VEIL}"/><circle cx="-6" cy="-40" r="20" fill="#e4b08a"/>'
           f'<path d="M-24 -46 Q-8 -66 12 -48 Q2 -54 -6 -52 Q-18 -52 -24 -46Z" fill="#3a2a1c"/><circle cx="-12" cy="-40" r="2.6" fill="#2a1a10"/><circle cx="2" cy="-40" r="2.6" fill="#2a1a10"/>'
           f'<path d="M-9 -30 Q-5 -26 -1 -30" stroke="#8a3a30" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
           f'<circle cx="-6" cy="-40" r="31" fill="none" stroke="{VG_GOLD}" stroke-width="2.5" opacity=".7"/></g>')
    return m + kid

_VG_HEXT = (f'<path d="M-50 44 Q-64 -22 -32 -58 Q0 -76 32 -58 Q64 -22 50 44 L38 44 Q48 -8 26 -44 Q0 -58 -26 -44 Q-48 -8 -38 44Z" fill="{VG_VEIL}"/>'
            f'<path d="M-50 44 Q-64 -22 -32 -58 Q0 -76 32 -58 Q64 -22 50 44" stroke="{VG_GOLD}" stroke-width="4" fill="none"/>'
            f'<path d="M-24 -62 L-14 -80 L-4 -64 L0 -86 L4 -64 L14 -80 L24 -62Z" fill="{VG_GOLD}"/>')

def virgen(i, p, x, y, s=1.0, flip=1, tint=None, face="front", state="calm", halo=True, halo_op=.55, **kw):
    """la Virgen de Coromoto como figura de luz (rig de person): velo claro con corona, manto azul con ribete dorado, el niño en brazos y un halo de rayos {i}-halo detrás de la cabeza.
    Se dibuja a escala s y los pies en y; usa glowc/AURA aparte para el resplandor general"""
    h = ""
    if halo and face != "back":
        h = f'<g transform="translate({x},{y}) scale({s * flip},{s})"><g transform="translate(0,-292)">{halo_rayos(i, 118, 14, "#ffe8a0", halo_op)}</g></g>'
    return h + person(i, p, x, y, s, "woman", face, state, hat=False, skin="#d9a47c", hair="#3a2a1c", shirt=VG_VEIL, skirt=VG_VEIL, flip=flip, tint=tint, hairstyle="long",
                      bext=_vg_bext() if face != "back" else "", hext=_VG_HEXT if face != "back" else "", shadow=False, **kw)

def estampa(i, x, y, s=1.0, rot=0, frame="#d9a441"):
    """la imagen diminuta: óvalo con la Virgen y el niño sobre fondo azul noche, marco dorado (≈ 124×172 px a s=1). Brillo aparte con glowc"""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}">'
    g += f'<ellipse rx="64" ry="88" fill="#1a2748"/><ellipse rx="64" ry="88" fill="url(#{i}-bg)" opacity=".0"/>'
    g += '<g clip-path="url(#' + i + '-cp)">'
    g += (f'<circle cx="0" cy="-34" r="34" fill="#ffe8a0" opacity=".5"/><circle cx="0" cy="-34" r="26" fill="none" stroke="{VG_GOLD}" stroke-width="3"/>'
          f'<path d="M-46 92 L-34 8 Q0 -14 34 8 L46 92Z" fill="{VG_MANTLE}"/><path d="M-34 8 Q0 -14 34 8" stroke="{VG_GOLD}" stroke-width="3" fill="none"/>'
          f'<path d="M-20 14 Q0 28 20 14 L22 56 Q0 66 -22 56Z" fill="{VG_VEIL}"/>'
          f'<circle cx="0" cy="-34" r="14" fill="#d9a47c"/><path d="M-18 -28 Q-22 -50 0 -52 Q22 -50 18 -28 Q14 -42 0 -42 Q-14 -42 -18 -28Z" fill="{VG_VEIL}"/>'
          f'<circle cx="-5" cy="-34" r="1.7" fill="#2a1a10"/><circle cx="5" cy="-34" r="1.7" fill="#2a1a10"/>'
          f'<circle cx="2" cy="26" r="11" fill="#e4b08a"/><path d="M-9 36 Q2 28 13 36 L12 52 L-8 52Z" fill="{VG_VEIL}"/>')
    g += '</g>'
    g += f'<ellipse rx="64" ry="88" fill="none" stroke="{frame}" stroke-width="8"/><ellipse rx="56" ry="80" fill="none" stroke="#fff3c0" stroke-width="1.6" opacity=".6"/>'
    g += f'<defs><clipPath id="{i}-cp"><ellipse rx="60" ry="84"/></clipPath></defs></g></g>'
    return g

def pergamino(i, x, y, s=1.0, rot=0, w=250, h=330):
    """pergamino enrollado arriba y abajo, con la imagen dentro"""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}">'
    g += (f'<rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="6" fill="#ead9ae"/><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="6" fill="none" stroke="#b89a5e" stroke-width="3"/>'
          f'<path d="M{-w / 2 + 8} {-h / 2 + 30} L{w / 2 - 8} {-h / 2 + 30} M{-w / 2 + 8} {h / 2 - 30} L{w / 2 - 8} {h / 2 - 30}" stroke="#b89a5e" stroke-width="2" opacity=".6"/>'
          f'<rect x="{-w / 2 - 14}" y="{-h / 2 - 16}" width="{w + 28}" height="32" rx="16" fill="#c9a96a"/><rect x="{-w / 2 - 14}" y="{h / 2 - 16}" width="{w + 28}" height="32" rx="16" fill="#c9a96a"/>'
          f'<ellipse cx="{-w / 2 - 14}" cy="{-h / 2}" rx="8" ry="16" fill="#8a6a3a"/><ellipse cx="{w / 2 + 14}" cy="{-h / 2}" rx="8" ry="16" fill="#8a6a3a"/>'
          f'<ellipse cx="{-w / 2 - 14}" cy="{h / 2}" rx="8" ry="16" fill="#8a6a3a"/><ellipse cx="{w / 2 + 14}" cy="{h / 2}" rx="8" ry="16" fill="#8a6a3a"/>')
    return g + estampa(f"{i}-im", 0, 0, 1.0) + '</g></g>'

def corteza(i, x, y, s=1.0, rot=0):
    """trozo de corteza de árbol con vetas y la imagen dentro"""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}">'
    g += ('<path d="M-132 -176 L-60 -190 L10 -176 L84 -192 L134 -150 L142 -60 L124 20 L140 96 L112 170 L40 184 L-30 170 L-96 190 L-142 140 L-128 50 L-146 -40Z" fill="#6a4a2c"/>'
          '<path d="M-132 -176 L-60 -190 L10 -176 L84 -192 L134 -150 L142 -60 L124 20 L140 96 L112 170 L40 184 L-30 170 L-96 190 L-142 140 L-128 50 L-146 -40Z" fill="none" stroke="#3c2814" stroke-width="5"/>')
    g += "".join(f'<path d="M{-120 + k * 38} -170 Q{-110 + k * 38 + (k % 3 - 1) * 14} 0 {-124 + k * 40} 176" stroke="#4a3220" stroke-width="3" fill="none" opacity=".55"/>' for k in range(7))
    return g + estampa(f"{i}-im", 0, 0, 1.0) + '</g></g>'

def basilica(p, x, y, s=1.0, lit=True, wall="#f3ead2", roof="#c4623c", cls="bas"):
    """basílica de Guanare, estilizada: nave central con cúpula y cruz, dos torres con ventanas y escalinata (≈ 760×620 px a s=1; base en y)"""
    L = "#ffd98a" if lit else "#2a3550"
    g = f'<g transform="translate({x},{y}) scale({s})" class="{p}-{cls}">'
    g += f'<path d="M-380 0 L-380 -34 L380 -34 L380 0Z" fill="#b7a98a"/><path d="M-330 -34 L-330 -62 L330 -62 L330 -34Z" fill="#c9bb9a"/>'
    g += f'<rect x="-300" y="-250" width="600" height="190" fill="{wall}"/><rect x="-300" y="-250" width="600" height="190" fill="#000" opacity=".06"/>'
    for sx in (-1, 1):
        g += f'<rect x="{sx * 236 - 56}" y="-460" width="112" height="400" fill="{wall}"/><rect x="{sx * 236 - 56}" y="-460" width="112" height="400" fill="#000" opacity=".05"/>'
        g += f'<path d="M{sx * 236 - 64} -460 L{sx * 236} -540 L{sx * 236 + 64} -460Z" fill="{roof}"/><path d="M{sx * 236} -540 L{sx * 236} -586 M{sx * 236 - 14} -566 L{sx * 236 + 14} -566" stroke="#8a7a58" stroke-width="7" stroke-linecap="round"/>'
        g += f'<path d="M{sx * 236 - 22} -410 Q{sx * 236} -450 {sx * 236 + 22} -410 L{sx * 236 + 22} -340 L{sx * 236 - 22} -340Z" fill="{L}"/>'
    g += f'<path d="M-130 -250 Q-130 -330 0 -360 Q130 -330 130 -250Z" fill="{wall}"/><path d="M-100 -330 Q0 -470 100 -330Z" fill="{roof}"/><path d="M-40 -418 Q0 -470 40 -418Z" fill="{roof}" opacity=".7"/>'
    g += f'<path d="M0 -470 L0 -530 M-18 -506 L18 -506" stroke="#8a7a58" stroke-width="8" stroke-linecap="round"/>'
    g += f'<path d="M-80 -60 L-80 -170 Q0 -240 80 -170 L80 -60Z" fill="{L}"/><path d="M-80 -60 L-80 -170 Q0 -240 80 -170 L80 -60Z" fill="none" stroke="#9a8a68" stroke-width="6"/>'
    g += f'<path d="M0 -60 L0 -196" stroke="#9a8a68" stroke-width="4"/>'
    for k in range(-2, 3): g += f'<path d="M{k * 100 - 22} -160 Q{k * 100} -196 {k * 100 + 22} -160 L{k * 100 + 22} -100 L{k * 100 - 22} -100Z" fill="{L}" opacity="{0 if abs(k) < 1 else 1}"/>' if abs(k) >= 1 else ""
    return g + '</g>'

def billetera(i, x, y, s=1.0, rot=0, estampa_on=True):
    """billetera de cuero abierta (≈ 520×360 px a s=1) con billetes y la estampa asomando en el bolsillo izquierdo"""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}">'
    g += ('<rect x="-266" y="-176" width="532" height="352" rx="26" fill="#4a2c18"/><rect x="-266" y="-176" width="532" height="352" rx="26" fill="none" stroke="#2a190d" stroke-width="6"/>'
          '<path d="M0 -176 L0 176" stroke="#2a190d" stroke-width="8"/><path d="M-8 -176 L-8 176 M8 -176 L8 176" stroke="#7a5030" stroke-width="2" opacity=".6"/>')
    g += '<rect x="26" y="-146" width="214" height="120" rx="8" fill="#6bae6e"/><rect x="26" y="-146" width="214" height="120" rx="8" fill="none" stroke="#2f6a36" stroke-width="3"/><circle cx="133" cy="-86" r="26" fill="#9bd29b" opacity=".6"/>'
    g += '<rect x="34" y="-6" width="214" height="120" rx="8" fill="#7cb87c"/><rect x="34" y="-6" width="214" height="120" rx="8" fill="none" stroke="#2f6a36" stroke-width="3"/><circle cx="141" cy="54" r="26" fill="#a9d8a9" opacity=".6"/>'
    if estampa_on: g += estampa(f"{i}-im", -140, -34, .95, -4)
    g += '<path d="M-250 20 L-26 20 L-26 164 Q-138 176 -250 164Z" fill="#5a3820"/><path d="M-250 20 L-26 20" stroke="#8a5a34" stroke-width="5"/><path d="M-240 40 L-36 40" stroke="#8a5a34" stroke-width="2" stroke-dasharray="6 6" opacity=".7"/>'
    return g + '</g></g>'

def palma(i, x, y, s=1.0, rot=0, skin="#c98f6a", dk="#a06a48", flip=1, curl=0.0):
    """mano abierta, palma hacia arriba, vista de frente (≈ 360 px de alto a s=1, muñeca abajo en (0,0)); curl 0..1 dobla los dedos. Rig: {i}-fing (dedos) {i}-thumb"""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s * flip},{s})"><g id="{i}">'
    g += f'<path d="M-62 40 L-56 -84 Q-90 -110 -96 -150 L-70 -158 Q-50 -128 -34 -108 L48 -108 L56 40Z" fill="{skin}"/>'
    g += f'<g id="{i}-fing">'
    for k, (fx, fy, fl, fa) in enumerate([(-44, -104, 128, -10), (-14, -112, 156, -3), (16, -112, 148, 3), (44, -104, 118, 10)]):
        g += f'<g transform="translate({fx},{fy}) rotate({fa})"><rect x="-14" y="{-fl}" width="28" height="{fl + 6}" rx="14" fill="{skin}"/><path d="M-9 {-fl * .45:.0f} L9 {-fl * .45:.0f} M-9 {-fl * .75:.0f} L9 {-fl * .75:.0f}" stroke="{dk}" stroke-width="2.4" opacity=".55"/></g>'
    g += '</g>'
    g += f'<g id="{i}-thumb" transform="translate(-60,-60) rotate(-48)"><rect x="-15" y="-112" width="30" height="124" rx="15" fill="{skin}"/><path d="M-10 -58 L10 -58" stroke="{dk}" stroke-width="2.4" opacity=".55"/></g>'
    g += f'<path d="M-44 -30 Q0 -6 48 -30" stroke="{dk}" stroke-width="3" fill="none" opacity=".5"/><path d="M-30 -62 Q-4 -40 -4 -8" stroke="{dk}" stroke-width="3" fill="none" opacity=".45"/>'
    g += f'<path d="M-62 40 L-58 100 L58 100 L56 40Z" fill="{skin}"/><path d="M-62 40 L-58 100 L58 100 L56 40Z" fill="#000" opacity=".08"/>'
    return g + '</g></g>'


# ======================================================================= KEREPAKUPAI MERÚ / SALTO ÁNGEL (episodio 17)
# Kit del tepuy y la cascada más alta: tepuy de cima plana con paredes verticales, salto (cinta de agua que se deshace en neblina), bruma,
# churuata pemón, avioneta de 1933, espíritu, mapa de Venezuela, regla de altura, y paletas «tepui_*».
PAL["tepui_dia"] = dict(sky=("#5da6dc", "#b4dbea", "#fff0d2"), ground="#4a8a3a", tint=None)
PAL["tepui_alba"] = dict(sky=("#5a86c4", "#eab4a2", "#ffe0aa"), ground="#4a6a3a", tint="dawn")
PAL["tepui_noche"] = dict(sky=("#03061a", "#0a1a44", "#1d3566"), ground="#07101c", tint="night")
TPC = {   # colores por paleta: roca (clara, oscura), reborde, bruma, suelo (alto, bajo), palmas (tronco, abanico), niebla
    "tepui_dia":   dict(rock=("#a2663f", "#4d2c22"), rim="#e8ac78", haze="#8fb0c8", gnd=("#6fa23e", "#2c5e26"), palm=("#25502a", "#68b45e"), fog="#f6f8f2", cap="#ffffff", sub="#d8f0ea"),
    "tepui_alba":  dict(rock=("#b8663c", "#4a2a2c"), rim="#ffd08a", haze="#d9a8a8", gnd=("#86a246", "#305c2a"), palm=("#2a4a28", "#8aaa56"), fog="#fff0e0", cap="#fff3e4", sub="#ffe6c8"),
    "tepui_noche": dict(rock=("#27355e", "#0b1330"), rim="#6f8fd0", haze="#2a3c70", gnd=("#0f2238", "#050c16"), palm=("#05101a", "#2a5a58"), fog="#9fb4e0", cap="#c8d8ff", sub="#bcd2ff"),
    "amber":       dict(rock=("#7a4420", "#2e180c"), rim="#f0a85a", haze="#a06a38", gnd=("#4a2c16", "#120a06"), palm=("#1a0e08", "#8a5a2a"), fog="#f0d0a0", cap="#ffe8c8", sub="#ffe0b0"),
    "dusk":        dict(rock=("#7a4a54", "#2e1c2c"), rim="#ffb07a", haze="#b88a9a", gnd=("#5a4a3a", "#1a1218"), palm=("#1c1424", "#a86a5a"), fog="#f2c8a0", cap="#ffe0c8", sub="#ffd8b8"),
}
TPC["dawn"] = TPC["tepui_alba"]; TPC["day"] = TPC["tepui_dia"]; TPC["night"] = TPC["tepui_noche"]

def bruma(p, cx, cy, rx, ry, op=.5, k=0, cls="br", col="#ffffff"):
    """nube/bruma suave y elíptica (gradiente radial sin bordes duros): clase .{p}-{cls}"""
    gid = f"{p}-bm{k}"
    return (f'<radialGradient id="{gid}"><stop offset="0" stop-color="{col}" stop-opacity=".95"/><stop offset=".55" stop-color="{col}" stop-opacity=".4"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse class="{p}-{cls}" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#{gid})" opacity="{op}"/>')

def tepui(p, cx, base, w, h, rock=("#a2663f", "#4d2c22"), rim="#e8ac78", cls="tp", seed=3, green="#2d6a35", green2="#4f9a4a", talus=("#3e6a30", "#1e3a1c"), notch=None, strata=True, lit=True):
    """tepuy: montaña de cima plana con paredes verticales y quebradas (columnas, estrías oscuras, estratos, matas en las repisas), vegetación en la cima y talud de selva en la base.
    (cx, base) = centro y pie; w = ancho en la base; h = altura total. notch = x del borde por donde cae el agua (hendidura en el labio). Grupo .{p}-{cls}"""
    r = R(seed); a = w * .40; b = w * .50; yt = base - h; yc = base - h * .22; gid = f"{p}-{cls}g"; n = max(3, int((yc - yt) / 90))
    lw_ = [(cx - a + (r.randint(-12, 12) if 0 < k < n else 0), yt + (yc - yt) * k / n) for k in range(n + 1)]
    rw_ = [(cx + a + (r.randint(-12, 12) if 0 < k < n else 0), yt + (yc - yt) * k / n) for k in range(n + 1)]
    tp = [(cx - a, yt)]; x = cx - a
    while x < cx + a - 30:
        x += r.randint(34, 70); tp.append((min(x, cx + a), yt + r.randint(-7, 7)))
    wall = ("M" + " L".join(f"{px:.0f} {py:.0f}" for px, py in lw_) + f" L{cx - b:.0f} {base} L{cx + b:.0f} {base} L" + " L".join(f"{px:.0f} {py:.0f}" for px, py in reversed(rw_)) + " L" + " L".join(f"{px:.0f} {py:.0f}" for px, py in reversed(tp)) + "Z")
    o = (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{rock[0]}"/><stop offset=".5" stop-color="{rock[0]}"/><stop offset="1" stop-color="{rock[1]}"/></linearGradient>'
         f'<linearGradient id="{gid}v" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset=".65" stop-color="#000" stop-opacity=".06"/><stop offset="1" stop-color="#000" stop-opacity=".5"/></linearGradient>'
         f'<linearGradient id="{gid}t" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{talus[0]}"/><stop offset="1" stop-color="{talus[1]}"/></linearGradient>'
         f'<clipPath id="{gid}c"><path d="{wall}"/></clipPath></defs><g class="{p}-{cls}"><path d="{wall}" fill="url(#{gid})"/><g clip-path="url(#{gid}c)">')
    xs = sorted(r.uniform(cx - a, cx + a) for _ in range(9))                      # columnas: bandas verticales de tono alterno
    for k in range(len(xs) - 1):
        if k % 2 == 0: o += f'<rect x="{xs[k]:.0f}" y="{yt}" width="{xs[k + 1] - xs[k]:.0f}" height="{base - yt}" fill="#000" opacity="{r.uniform(.05, .12):.2f}"/>'
        else: o += f'<rect x="{xs[k]:.0f}" y="{yt}" width="{xs[k + 1] - xs[k]:.0f}" height="{base - yt}" fill="{rim}" opacity="{r.uniform(.03, .08):.2f}"/>'
    for k in range(34):                                                              # estrías verticales (agua y erosión)
        xx = r.uniform(cx - a, cx + a); y0 = yt + r.randint(0, 120); y1 = r.randint(int(y0 + 200), int(base)); ww = r.uniform(2, 9)
        o += f'<path d="M{xx:.0f} {y0} L{xx + r.randint(-8, 8):.0f} {y1}" stroke="#000" stroke-opacity="{r.uniform(.1, .28):.2f}" stroke-width="{ww:.1f}" stroke-linecap="round"/>'
    for k in range(16):                                                              # vetas claras
        xx = r.uniform(cx - a, cx - a * .05); y0 = yt + r.randint(0, 200); y1 = y0 + r.randint(160, 520)
        o += f'<path d="M{xx:.0f} {y0} L{xx + r.randint(-6, 6):.0f} {y1}" stroke="{rim}" stroke-opacity="{r.uniform(.08, .22):.2f}" stroke-width="{r.uniform(2, 6):.1f}" stroke-linecap="round"/>'
    if strata:
        for k in range(6):
            yy = yt + (k + 1) * (yc - yt) / 7 + r.randint(-14, 14)
            o += f'<path d="M{cx - b} {yy:.0f} Q{cx} {yy + r.randint(-14, 14):.0f} {cx + b} {yy + r.randint(-10, 10):.0f}" stroke="#000" stroke-opacity=".12" stroke-width="{r.randint(5, 12)}" fill="none"/>'
    for k in range(7):                                                               # repisas con matas
        xx = r.uniform(cx - a + 30, cx + a - 30); yy = yt + r.uniform(.15, .85) * (yc - yt); ww = r.randint(50, 120)
        o += f'<path d="M{xx - ww / 2:.0f} {yy:.0f} L{xx + ww / 2:.0f} {yy:.0f}" stroke="#000" stroke-opacity=".3" stroke-width="6" stroke-linecap="round"/>' + "".join(f'<ellipse cx="{xx - ww / 2 + q * ww / 4:.0f}" cy="{yy - 6:.0f}" rx="{r.randint(10, 18)}" ry="{r.randint(7, 12)}" fill="{green}" opacity=".85"/>' for q in range(5))
    o += f'<rect x="{cx - b}" y="{yt}" width="{2 * b}" height="{base - yt}" fill="url(#{gid}v)"/><rect x="{cx - a - 20}" y="{yt}" width="{2 * a + 40}" height="26" fill="#000" opacity=".22"/></g>'
    if lit: o += f'<path d="M{lw_[-1][0]:.0f} {lw_[-1][1]:.0f} L' + " L".join(f"{px:.0f} {py:.0f}" for px, py in reversed(lw_)) + f' L{tp[1][0]:.0f} {tp[1][1]:.0f}" stroke="{rim}" stroke-width="5" fill="none" opacity=".5" stroke-linejoin="round"/>'
    if notch is not None: o += f'<path d="M{notch - 22:.0f} {yt - 4} L{notch - 10:.0f} {yt + 20} L{notch + 10:.0f} {yt + 20} L{notch + 22:.0f} {yt - 4}Z" fill="#000" opacity=".4"/>'
    for k in range(int((2 * a) / 26)):                                               # vegetación de la cima
        xx = cx - a + 12 + k * 26 + r.randint(-6, 6); rr = r.randint(10, 22)
        o += f'<ellipse cx="{xx}" cy="{yt - 2}" rx="{rr * 1.3:.0f}" ry="{rr}" fill="{green if k % 3 else green2}"/>'
    # talud de selva: cuerpo con degradado + copas redondeadas en el borde superior (sin línea recta)
    ty = yc - h * .02
    o += f'<path d="M{cx - b - 60:.0f} {base + 14} L{cx - a + 10:.0f} {ty + 40:.0f} L{cx + a - 10:.0f} {ty + 40:.0f} L{cx + b + 60:.0f} {base + 14}Z" fill="url(#{gid}t)"/>'
    xx = cx - a - 24
    while xx < cx + a + 24:
        rr = r.randint(26, 46); yy = ty + r.randint(0, 36) + max(0, abs(xx - cx) - a) * .9
        o += f'<ellipse cx="{xx:.0f}" cy="{yy:.0f}" rx="{rr * 1.25:.0f}" ry="{rr}" fill="{"#2a5a32" if r.random() < .5 else "#1f4a2c"}"/><ellipse cx="{xx - rr * .2:.0f}" cy="{yy - rr * .3:.0f}" rx="{rr * .8:.0f}" ry="{rr * .5:.0f}" fill="{green2}" opacity=".35"/>'
        xx += r.randint(34, 60)
    for k in range(int(w / 28)):                                                     # copas del talud (más abajo)
        xx = cx - b - 50 + k * 30 + r.randint(-8, 8); yy = ty + r.randint(30, int(base - ty)); rr = r.randint(18, 36)
        o += f'<ellipse cx="{xx}" cy="{yy}" rx="{rr * 1.2:.0f}" ry="{rr}" fill="{"#2d6a35" if k % 2 else "#1f4a2c"}" opacity=".92"/>'
    return o + '</g>'

def salto(p, x, y0, y1, w=30, cls="sa", col="#f4fbfa", fade=(.5, .95), mist=True, k=0):
    """el salto: cinta de agua que arranca fina en el labio (y0) y se ensancha hasta y1; las rayas blancas bajan con CASC(p,d,per,cls) (o suben con CASCUP);
    fade=(a,b): la cinta es opaca hasta la fracción a de su altura y se deshace del todo en b (neblina, no llega al suelo: b=1.0 y a=1.0 = cae entera).
    Clases: .{p}-{cls} (rayas), .{p}-{cls}m (bruma donde se deshace), .{p}-{cls}t (espuma en el labio)"""
    h = y1 - y0; cid = f"{p}-sc{k}"; mid = f"{p}-sm{k}"; tw = w * .45
    path = f"M{x - tw / 2:.0f} {y0} L{x + tw / 2:.0f} {y0} L{x + w / 2:.0f} {y1} L{x - w / 2:.0f} {y1}Z"
    o = (f'<defs><clipPath id="{cid}"><path d="{path}"/></clipPath><linearGradient id="{mid}g" x1="0" y1="{y0}" x2="0" y2="{y1}" gradientUnits="userSpaceOnUse">'
         f'<stop offset="0" stop-color="#fff"/><stop offset="{fade[0]}" stop-color="#fff"/><stop offset="{fade[1]}" stop-color="#fff" stop-opacity="0"/></linearGradient>'
         f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="{x - w}" y="{y0 - 10}" width="{w * 2}" height="{h + 20}"><rect x="{x - w}" y="{y0 - 10}" width="{w * 2}" height="{h + 20}" fill="url(#{mid}g)"/></mask></defs>')
    o += f'<g mask="url(#{mid})"><path d="{path}" fill="{col}" opacity=".5"/><g clip-path="url(#{cid})" class="{p}-{cls}">'
    sw = max(3, w * .17)
    for kk in range(-1, int(h / 64) + 2):
        for q, dx in enumerate((-.3, .02, .3)):
            o += f'<rect class="fs" x="{x + dx * w - sw / 2:.0f}" y="{y0 + kk * 64 + q * 21}" width="{sw:.1f}" height="34" rx="{sw / 2:.1f}" fill="#fff" opacity="{.55 + .15 * q:.2f}"/>'
    o += '</g></g>'
    o += f'<ellipse class="{p}-{cls}t" cx="{x}" cy="{y0 + 4}" rx="{w * .55:.0f}" ry="{max(6, w * .22):.0f}" fill="#fff" opacity=".6" filter="url(#{p}-soft)"/>'
    if mist:
        ym = y0 + h * (fade[1] if fade[1] < 1 else 1.0) - h * .04
        o += bruma(p, x, ym, w * 3.4, w * 1.5, .6, 40 + k, f"{cls}m", col) + bruma(p, x - w * .9, ym - w * .4, w * 2.2, w * 1.0, .45, 50 + k, f"{cls}m", col)
    return o

def nubes_cima(p, cx, y, w, n=5, seed=4, cls="nc", col="#ffffff", op=.7):
    """nubes que coronan una cima: elipses suaves y anchas a lo largo del borde; clase .{p}-{cls} (se desplazan con PAR)"""
    r = R(seed); o = ""
    for k in range(n):
        o += bruma(p, cx + r.randint(int(-w * .5), int(w * .5)), y + r.randint(-26, 30), r.randint(int(w * .22), int(w * .4)), r.randint(34, 62), op * r.uniform(.6, 1), 60 + k, cls, col)
    return o

def churuata(p, x, y, s=1.0, lit=False, cls="chu", roof="#9a7440", roof2="#6a4a24", wall="#6a4a2e", door="#1a0e08"):
    """churuata pemón: casa redonda con techo cónico de palma que baja casi hasta el suelo y paredes bajas de barro; (x,y) = pie del centro"""
    r = R(int(x) % 97)
    g = f'<g transform="translate({x},{y}) scale({s})"><g class="{p}-{cls}"><ellipse cx="0" cy="8" rx="230" ry="18" fill="#000" opacity=".28"/>'
    g += f'<path d="M-170 -4 L-170 -78 L170 -78 L170 -4Z" fill="{wall}"/><path d="M-170 -78 L170 -78 L170 -64 L-170 -64Z" fill="#000" opacity=".16"/>'
    if lit: g += f'<circle cx="0" cy="-60" r="150" fill="url(#{p}-lamp)" opacity=".5"/>'
    g += f'<path d="M-62 -4 L-62 -62 Q0 -86 62 -62 L62 -4Z" fill="{door}"/>'
    if lit: g += f'<path d="M-50 -4 L-50 -56 Q0 -76 50 -56 L50 -4Z" fill="#ffb347" opacity=".75"/>'
    g += f'<path d="M-232 -66 Q-120 -118 -26 -330 L0 -352 L26 -330 Q120 -118 232 -66 Q150 -48 0 -52 Q-150 -48 -232 -66Z" fill="{roof}"/>'
    g += f'<path d="M-232 -66 Q-150 -48 0 -52 Q150 -48 232 -66 L226 -52 Q150 -34 0 -38 Q-150 -34 -226 -52Z" fill="{roof2}"/>'
    for k in range(26):
        a = -1 + 2 * k / 25; xe = a * 226
        g += f'<path d="M{a * 18:.0f} -330 Q{a * 120:.0f} {-190 + abs(a) * 40:.0f} {xe:.0f} -56" stroke="{roof2}" stroke-width="{r.randint(2, 4)}" stroke-opacity="{r.uniform(.3, .6):.2f}" fill="none"/>'
    g += f'<path d="M0 -352 L2 -392 L-4 -392Z" fill="{roof2}"/><path d="M-26 -330 Q0 -344 26 -330" stroke="{roof2}" stroke-width="6" fill="none"/>'
    return g + '</g></g>'

def avioneta(i, p, x, y, s=1.0, flip=1, tint=None, body="#d8452c", wing="#efe3c0", prop=True):
    """avioneta monomotor de ala alta (años 30), vista de costado, mirando a la derecha (≈ 400 px de largo a s=1): hélice {i}-prop (anímala con PROP), piloto {i}-pil.
    Rig: {i}-pos > {i}. Con flip=-1 mira a la izquierda."""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    g += '<ellipse cx="0" cy="96" rx="150" ry="10" fill="#000" opacity=".16"/>'
    g += f'<path d="M-186 -32 L-228 -108 L-196 -112 L-150 -44Z" fill="{body}"/><path d="M-196 -18 L-250 -24 L-246 -4 L-176 0Z" fill="{wing}"/>'              # cola: deriva y estabilizador
    g += f'<path d="M176 -4 C168 -48 60 -66 -40 -56 L-190 -26 L-190 -2 C-150 22 30 36 122 28 C158 22 174 12 176 -4Z" fill="{body}"/>'                     # fuselaje
    g += f'<path d="M-190 -2 C-150 22 30 36 122 28 C158 22 174 12 176 -4 C150 8 20 18 -190 -12Z" fill="#000" opacity=".16"/><path d="M-60 -26 L130 -22 L132 -12 L-60 -14Z" fill="{wing}" opacity=".9"/>'
    g += f'<path d="M-6 -58 C10 -86 56 -86 74 -58Z" fill="#9fd4ec" opacity=".85"/><path d="M-6 -58 C10 -86 56 -86 74 -58" stroke="#2a1c14" stroke-width="3" fill="none"/>'          # cabina
    g += f'<g id="{i}-pil"><circle cx="34" cy="-70" r="13" fill="#c98f6a"/><path d="M20 -74 Q34 -92 48 -74 L48 -68 L20 -68Z" fill="#5a3a22"/><rect x="22" y="-76" width="24" height="6" rx="3" fill="#c9a24a"/></g>'
    g += f'<rect x="-50" y="-80" width="160" height="16" rx="8" fill="{wing}"/><path d="M-40 -64 L100 -64" stroke="#000" stroke-opacity=".18" stroke-width="3"/>'   # ala alta
    g += f'<rect x="-46" y="-80" width="152" height="5" rx="2.5" fill="#fff" opacity=".55"/><path d="M-14 -64 L12 -26 M62 -64 L50 -26" stroke="#2a1c14" stroke-width="5" stroke-linecap="round"/>'
    g += '<path d="M52 24 L40 70 M70 24 L82 70" stroke="#2a1c14" stroke-width="6" stroke-linecap="round"/><circle cx="40" cy="78" r="20" fill="#1a1410"/><circle cx="82" cy="78" r="20" fill="#1a1410"/><circle cx="40" cy="78" r="8" fill="#6a6a70"/><circle cx="82" cy="78" r="8" fill="#6a6a70"/>'
    g += '<circle cx="-186" cy="2" r="9" fill="#1a1410"/>'
    g += f'<path d="M172 -2 L194 -10 L194 8Z" fill="#6a6a70"/>'
    if prop: g += f'<g id="{i}-prop"><ellipse cx="196" cy="-1" rx="7" ry="64" fill="#2a2a30" opacity=".85"/><ellipse cx="196" cy="-1" rx="22" ry="64" fill="#9aa0aa" opacity=".18"/></g>'
    return g + '</g></g>'

def espiritu(i, p, x, y, s=1.0, col="#bfeeff", core="#ffffff", arms="calm", op=.92, eyes=True):
    """espíritu: figura humana luminosa y translúcida (cabeza, capa que se deshace en jirones, sin piernas) con halo suave. arms: calm | up (trepando). (x,y)= donde se disuelve;
    ≈ 330 px de alto. Rig: {i}-pos > {i} (-body -aL -aR -eyes -halo -wisp)"""
    g = (f'<defs><linearGradient id="{i}-gr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{core}"/><stop offset=".45" stop-color="{col}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient></defs>'
         f'<g id="{i}-pos" transform="translate({x},{y}) scale({s})"><g id="{i}"><circle id="{i}-halo" cx="0" cy="-170" r="230" fill="url(#{p}-aura)"/><g id="{i}-body" opacity="{op}">')
    g += f'<g id="{i}-wisp"><path d="M-24 -20 C-34 10 -18 30 -26 56 M0 -10 C8 20 -6 40 2 70 M24 -20 C34 10 18 30 26 52" stroke="{col}" stroke-width="9" fill="none" stroke-linecap="round" opacity=".55"/></g>'
    g += f'<path d="M-52 -128 C-60 -90 -50 -40 -32 4 C-18 -10 -8 8 0 -8 C8 8 18 -10 32 4 C50 -40 60 -90 52 -128 C40 -148 -40 -148 -52 -128Z" fill="url(#{i}-gr)"/>'
    g += f'<ellipse cx="0" cy="-96" rx="18" ry="38" fill="{core}" opacity=".55"/><circle cx="0" cy="-186" r="34" fill="url(#{i}-gr)"/><circle cx="0" cy="-188" r="22" fill="{core}" opacity=".7"/></g>'
    for sg, nm in ((-1, "aL"), (1, "aR")):
        d_ = f"M0 0 Q{sg * 34} -46 {sg * 22} -104" if arms == "up" else f"M0 0 Q{sg * 30} 30 {sg * 20} 78"
        tip = (sg * 22, -104) if arms == "up" else (sg * 20, 78)
        g += (f'<g transform="translate({sg * 48},-122)"><g id="{i}-{nm}"><path d="{d_}" stroke="{col}" stroke-width="15" fill="none" stroke-linecap="round" opacity="{op}"/>'
              f'<path d="{d_}" stroke="{core}" stroke-width="6" fill="none" stroke-linecap="round" opacity=".6"/><circle cx="{tip[0]}" cy="{tip[1]}" r="9" fill="{core}" opacity=".8"/></g></g>')
    if eyes: g += f'<g id="{i}-eyes"><ellipse cx="-11" cy="-190" rx="4.2" ry="7" fill="#2a4a6a"/><ellipse cx="11" cy="-190" rx="4.2" ry="7" fill="#2a4a6a"/></g>'
    return g + '</g></g>'

MAP_VE = [(-71.35, 11.85), (-70.9, 11.7), (-70.2, 11.45), (-70.05, 12.2), (-69.75, 11.7), (-69.2, 11.45), (-68.5, 11.0), (-68.0, 10.5), (-67.0, 10.5), (-66.1, 10.6), (-65.0, 10.2), (-64.1, 10.65),
          (-63.3, 10.6), (-62.6, 10.7), (-61.9, 10.55), (-62.2, 10.1), (-62.4, 9.85), (-61.6, 9.1), (-60.9, 8.65), (-60.1, 8.55), (-60.3, 8.0), (-60.7, 7.5), (-60.6, 6.8), (-60.9, 6.3), (-60.7, 5.25),
          (-61.4, 4.5), (-62.7, 4.05), (-64.0, 4.1), (-64.7, 4.2), (-64.4, 3.5), (-64.0, 2.55), (-63.4, 2.4), (-64.1, 1.8), (-65.1, 1.1), (-66.3, 0.75), (-66.9, 1.3), (-67.3, 1.85), (-67.1, 2.4), (-67.8, 2.8),
          (-67.6, 3.4), (-67.4, 3.9), (-67.8, 4.6), (-67.6, 5.6), (-67.5, 6.2), (-69.4, 6.1), (-70.1, 6.95), (-71.2, 7.05), (-72.1, 7.1), (-72.4, 7.9), (-72.0, 8.8), (-72.7, 9.5), (-72.9, 10.3), (-72.35, 11.15), (-71.97, 11.55)]
def mapa_ve(p, cx, cy, k=62, pin=(-62.85, 6.25), cls="mp", land="#17404a", rim="#6fcfc0"):
    """silueta estilizada de Venezuela centrada en (cx,cy) = (lon -66.4, lat 6.5), k px por grado; lago de Maracaibo, alfiler en pin (Canaima: clase .{p}-pin) y anillos .{p}-pr"""
    f = lambda lo, la: (cx + (lo + 66.4) * k, cy - (la - 6.5) * k)
    pts = " ".join("%.0f,%.0f" % f(lo, la) for lo, la in MAP_VE); px, py = f(*pin); lx, ly = f(-71.55, 9.85)
    g = f'<g class="{p}-{cls}"><polygon points="{pts}" fill="{land}" stroke="{rim}" stroke-width="6" stroke-linejoin="round"/><polygon points="{pts}" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="16" stroke-linejoin="round"/>'
    g += f'<ellipse cx="{lx:.0f}" cy="{ly:.0f}" rx="{k * .5:.0f}" ry="{k * .85:.0f}" fill="#0b1c2a" stroke="{rim}" stroke-width="3" stroke-opacity=".6"/>'
    for gx in range(-5, 6): g += f'<path d="M{cx + gx * 90} {cy - 420} L{cx + gx * 90} {cy + 420}" stroke="{rim}" stroke-opacity=".08" stroke-width="2"/>'
    for gy in range(-5, 6): g += f'<path d="M{cx - 460} {cy + gy * 90} L{cx + 460} {cy + gy * 90}" stroke="{rim}" stroke-opacity=".08" stroke-width="2"/>'
    g += f'<ellipse cx="{px:.0f}" cy="{py + 8:.0f}" rx="28" ry="16" fill="#2a8f8a" opacity=".9"/></g>'
    g += "".join(f'<circle class="{p}-pr" cx="{px:.0f}" cy="{py:.0f}" r="26" fill="none" stroke="#ffcf6e" stroke-width="4" vector-effect="non-scaling-stroke" opacity="0"/>' for _ in range(3))
    g += f'<g class="{p}-pin"><circle cx="{px:.0f}" cy="{py:.0f}" r="22" fill="#ffcf6e" opacity=".35"/><circle cx="{px:.0f}" cy="{py:.0f}" r="11" fill="#ffcf6e" stroke="#fff" stroke-width="3"/></g>'
    return g, (px, py)

def regla(p, x, y0, y1, cls="rg", col="#ffe08a", ticks=10):
    """regla vertical de altura: línea con puntas y marcas cada y1-y0 / ticks; clase .{p}-{cls} (se dibuja con scaleY desde y0)"""
    g = f'<g class="{p}-{cls}"><path d="M{x} {y0} L{x} {y1}" stroke="{col}" stroke-width="5" stroke-linecap="round"/>'
    g += f'<path d="M{x - 24} {y0} L{x + 24} {y0} M{x - 24} {y1} L{x + 24} {y1}" stroke="{col}" stroke-width="6" stroke-linecap="round"/>'
    for k in range(1, ticks): g += f'<path d="M{x - (18 if k == ticks // 2 else 11)} {y0 + (y1 - y0) * k / ticks:.0f} L{x + (18 if k == ticks // 2 else 11)} {y0 + (y1 - y0) * k / ticks:.0f}" stroke="{col}" stroke-width="3.5" stroke-linecap="round"/>'
    return g + '</g>'

def viento(p, y0, y1, n=7, seed=4, cls="wn", col="#ffffff", op=.5, x0=-100, x1=1180):
    """rayas de viento horizontales (clase .{p}-{cls}; muévelas con PAR/FT en x)"""
    r = R(seed); o = ""
    for k in range(n):
        yy = y0 + (y1 - y0) * (k + r.uniform(0, .8)) / n; xx = r.randint(x0, x1 - 400); ll = r.randint(160, 380)
        o += f'<path class="{p}-{cls}" d="M{xx} {yy:.0f} q{ll * .3:.0f} -14 {ll * .6:.0f} 0 t{ll * .4:.0f} 0" stroke="{col}" stroke-opacity="{op}" stroke-width="{r.randint(3, 6)}" fill="none" stroke-linecap="round"/>'
    return o


# ======================================================================= LA LOCA LUZ CARABALLO (episodio 18, terror trágico)
# Kit: estatua de Apartaderos (brazo en alto), pliego del poema con pluma, columna de patriotas con bandera, soldados del rey (hext/bext), ruana gris.
def estatua(i, p, x, y, s=1.0, tint=None, stone="#8d96a1", lite="#c3cbd4", dk="#586270"):
    """estatua de piedra sobre pedestal (≈ 440 px a s=1, pies de pedestal en (0,0)): mujer con ruana, el brazo derecho en alto señalando. ids {i}-pos > {i} > {i}-arm (pivota en el hombro: svgOrigin '0 0')"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}"><ellipse cx="0" cy="8" rx="200" ry="16" fill="#000" opacity=".35"/>'
    g += (f'<rect x="-128" y="-168" width="256" height="168" fill="{dk}"/><rect x="-128" y="-168" width="96" height="168" fill="{stone}" opacity=".5"/>'
          f'<rect x="-152" y="-198" width="304" height="34" fill="{stone}"/><rect x="-152" y="-198" width="304" height="9" fill="{lite}" opacity=".6"/>'
          f'<rect x="-68" y="-132" width="136" height="64" rx="4" fill="#2a323c"/><path d="M-50 -114 L50 -114 M-50 -98 L50 -98 M-50 -82 L28 -82" stroke="{lite}" stroke-width="4" opacity=".55" stroke-linecap="round"/>')
    g += (f'<path d="M-74 -198 C-70 -250 -66 -300 -60 -352 L60 -352 C66 -300 70 -250 74 -198Z" fill="{stone}"/><path d="M14 -352 L60 -352 C66 -300 70 -250 74 -198 L30 -198 C34 -250 28 -300 14 -352Z" fill="{dk}" opacity=".55"/>'
          f'<path d="M-30 -202 Q-26 -272 -34 -342 M10 -202 Q12 -272 6 -342" stroke="{dk}" stroke-width="5" fill="none" opacity=".5"/>')
    g += (f'<path d="M-84 -304 C-100 -274 -104 -242 -98 -216" stroke="{stone}" stroke-width="24" fill="none" stroke-linecap="round"/>'
          f'<path d="M-100 -322 Q0 -396 100 -322 L90 -262 Q0 -236 -90 -262Z" fill="{lite}"/><path d="M-100 -322 Q0 -396 100 -322" stroke="#fff" stroke-opacity=".3" stroke-width="5" fill="none"/>'
          f'<path d="M-90 -262 Q0 -236 90 -262 L92 -250 Q0 -224 -92 -250Z" fill="{dk}" opacity=".6"/>')
    g += (f'<path d="M-30 -390 Q-84 -380 -98 -300 Q-62 -312 -34 -346Z" fill="{dk}"/><ellipse cx="0" cy="-398" rx="36" ry="42" fill="{stone}"/><ellipse cx="-11" cy="-406" rx="15" ry="25" fill="{lite}" opacity=".35"/>'
          f'<path d="M-37 -402 Q-42 -446 0 -448 Q42 -446 37 -402 Q12 -424 -37 -402Z" fill="{dk}"/>')
    g += (f'<g transform="translate(84,-324)"><g id="{i}-arm"><path d="M0 0 L84 -50 L170 -92" stroke="{stone}" stroke-width="26" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
          f'<path d="M0 0 L84 -50" stroke="{lite}" stroke-width="8" fill="none" opacity=".45" stroke-linecap="round"/><ellipse cx="182" cy="-100" rx="22" ry="13" fill="{stone}" transform="rotate(-28 182 -100)"/>'
          f'<path d="M198 -108 L238 -124" stroke="{stone}" stroke-width="9" stroke-linecap="round"/></g></g>')
    return g + '</g></g>'

def pliego(p, cx, cy, w=520, h=700, n=9, cls="ln", rot=-3, seed=2, ink="#2a1c14", paper="#efe3c0", top=96):
    """hoja con renglones escritos a mano que se dibujan con strokeDashoffset (1,1→0; trazo «1 1.2» para que el extremo redondo no pinte un punto): clase .{p}-{cls}"""
    r = R(seed); g = f'<g transform="translate({cx},{cy}) rotate({rot})"><rect x="{-w/2 + 12}" y="{-h/2 + 16}" width="{w}" height="{h}" rx="6" fill="#000" opacity=".32"/><rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="6" fill="{paper}"/>'
    g += f'<rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="6" fill="none" stroke="#a8884e" stroke-width="3" opacity=".5"/>'
    for k in range(n):
        y0 = -h / 2 + top + k * (h - top - 70) / n; ln = r.randint(int(w * .52), int(w * .84)); x0 = -w / 2 + 48 + (0 if k % 4 else 36)
        d = f"M{x0:.0f} {y0:.0f} " + " ".join(f"q{ln / 14:.0f} {r.choice([-13, 13])} {ln / 7:.0f} 0" for _ in range(7))
        g += f'<path class="{p}-{cls}" d="{d}" stroke="{ink}" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/>'
    return g + '</g>'

def pluma(cls, x, y, s=1.0, rot=0):
    """pluma de escribir (clase `cls` en el grupo exterior; la punta está en (x,y))"""
    return (f'<g class="{cls}" transform="translate({x},{y}) rotate({rot}) scale({s})"><path d="M0 0 L-8 -34 L8 -34Z" fill="#2a1c14"/><path d="M-6 -34 Q-60 -120 -22 -250 Q10 -200 6 -150 Q2 -90 6 -34Z" fill="#f4eedd"/>'
            f'<path d="M0 -34 Q-18 -130 -14 -230" stroke="#bdb39a" stroke-width="3" fill="none"/><path d="M-20 -80 L-32 -88 M-18 -120 L-34 -130 M-14 -164 L-28 -176" stroke="#bdb39a" stroke-width="2.5" stroke-linecap="round"/></g>')

def marcha(p, x0, y, n=7, sc=.5, col="#0a0f18", cls="mc", dx=64, flag=True, rim="#2a3a5a"):
    """columna de hombres en silueta que marchan: cada uno = <g translate><g class=".{p}-{cls}"> (anima la clase con y: rebote); fusiles con punta y, si flag, una bandera tricolor al frente (.{p}-flg ondea)"""
    g = ""
    for k in range(n):
        xx = x0 + k * dx; bob = (k % 3) * 6
        g += (f'<g transform="translate({xx},{y - bob}) scale({sc})"><g class="{p}-{cls}"><ellipse cx="0" cy="4" rx="40" ry="8" fill="#000" opacity=".3"/>'
              f'<path d="M-18 0 L-12 -100 L-4 -100 L0 -60 L4 -100 L12 -100 L18 0Z" fill="{col}"/><path d="M-26 -100 Q0 -118 26 -100 L22 -200 Q0 -212 -22 -200Z" fill="{col}"/>'
              f'<circle cx="0" cy="-232" r="24" fill="{col}"/><path d="M-30 -246 Q0 -290 30 -246 L22 -238 L-22 -238Z" fill="{col}"/>'
              f'<path d="M34 -2 L26 -270" stroke="{col}" stroke-width="7" stroke-linecap="round"/><path d="M26 -270 L24 -296" stroke="{rim}" stroke-width="4" stroke-linecap="round"/>'
              f'<path d="M-26 -190 Q0 -176 26 -190" stroke="{rim}" stroke-width="3" fill="none" opacity=".7"/></g></g>')
    if flag:
        fx = x0 + (n - 1) * dx + 70
        g += (f'<g transform="translate({fx},{y}) scale({sc})"><g class="{p}-{cls}"><path d="M0 0 L0 -430" stroke="#2a1c14" stroke-width="8" stroke-linecap="round"/>'
              f'<g class="{p}-flg"><path d="M4 -428 L150 -420 L150 -380 L4 -388Z" fill="#f2c14e"/><path d="M4 -388 L150 -380 L150 -340 L4 -348Z" fill="#2a5fb0"/><path d="M4 -348 L150 -340 L150 -300 L4 -308Z" fill="#c4302b"/></g></g></g>')
    return g
