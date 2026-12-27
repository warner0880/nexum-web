# =========================================================== AYUDANTES · EP. 27 (Etsa y el silencio de la selva, NO terror, tercero de Ecuador)
# Selva amazónica por capas con versión sin color (GRIS), aves con rig (posadas, en vuelo y de frente), el canto de cada una como notas de color, Etsa con su cerbatana, Iwia, la casa shuar,
# el viejo que silba, su calle y el árbol. El color de la selva depende de los pájaros: cada soplo apaga uno.
import colorsys
def _hx(c): c = c.lstrip("#"); c = "".join(q * 2 for q in c) if len(c) == 3 else c; return [int(c[k:k + 2], 16) / 255 for k in (0, 2, 4)]
def mez(a, b, t):
    """mezcla dos colores (t=0 → a, t=1 → b)"""
    return "#" + "".join(f"{round(255 * (x + (y - x) * t)):02x}" for x, y in zip(_hx(a), _hx(b)))
def GRIS(svg, k=.93, f=.74, c=(.95, 1.0, 1.05)):
    """la misma imagen sin color: pasa cada #rrggbb a gris azulado (k = cuánto color pierde, f = brillo). Sin filtros: no cuesta nada al renderizar"""
    def g(m):
        r, gg, b = _hx(m.group(0)); y = .3 * r + .59 * gg + .11 * b
        return "#" + "".join(f"{round(255 * max(0, min(1, (v + (y * q - v) * k) * f))):02x}" for v, q in zip((r, gg, b), c))
    return re.sub(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?=[\"; )])", g, svg)

PAL["sv_alba"] = dict(sky=("#2f86b4", "#8fd0be", "#ffeeb0"), ground="#0f4a35", tint=None)
PAL["sv_dia"] = dict(sky=("#2a90cc", "#93d8dc", "#f4f6c8"), ground="#0f4a35", tint=None)
PAL["sv_ocaso"] = dict(sky=("#2c2a5c", "#a8506a", "#ffb25e"), ground="#1c1c30", tint="dusk")
PAL["sv_noche"] = dict(sky=("#050a1c", "#0e2444", "#24507a"), ground="#07131c", tint="night")
PAL["sv_mini"] = dict(sky=("#8a4a4a", "#e2985a", "#ffe6a8"), ground="#6a4428", tint="amber")
PAL["sv_ayer"] = dict(sky=("#6a5030", "#c49a5c", "#f2deaa"), ground="#6a4c2a", tint=None)
SV = {   # capas de copas (lejos → cerca: color, filo) · bruma · tronco (lejos, medio, cerca, filo) · suelo (arriba, abajo) · hoja grande (color, envés, nervio) · luz
    "sv_alba":  dict(cp=(("#a4d8b4", "#cdeebc"), ("#62b48a", "#98daa0"), ("#2f9062", "#69c673"), ("#17684a", "#43a457")), nb="#fff6d2", tr=("#7fbf9c", "#3a7a5c", "#123f34", "#5fae74"), su=("#2f8a58", "#0b3a2c"), hj=("#1f7a48", "#0f5238", "#7fd070"), lz="#fff0b0"),
    "sv_dia":   dict(cp=(("#9cdcc4", "#c8f0cc"), ("#58bc92", "#92e0a4"), ("#28986a", "#5fce78"), ("#126e4c", "#3cac5a")), nb="#f2fff0", tr=("#7cc6a8", "#368062", "#0f4438", "#62b67c"), su=("#2c905e", "#0a3e2e"), hj=("#1c8450", "#0d583c", "#84da74"), lz="#fffad0"),
    "sv_ocaso": dict(cp=(("#8a4a6a", "#d07a70"), ("#5c3a62", "#a85a70"), ("#3a2c54", "#7a4a72"), ("#241f42", "#5a3f6a")), nb="#ffc08a", tr=("#6a3e62", "#3c2a50", "#1a1734", "#8a5478"), su=("#3a2a4a", "#14122a"), hj=("#2a2648", "#1a1836", "#8a5a84"), lz="#ffb870"),
    "sv_noche": dict(cp=(("#1f4a6a", "#3a6e8c"), ("#16385a", "#2c5a7a"), ("#0f2946", "#214a68"), ("#0a1c34", "#1a3c58")), nb="#8fb8dc", tr=("#1c4060", "#102a46", "#081626", "#2c5a7a"), su=("#0f2a40", "#050d18"), hj=("#0e2c44", "#081a2c", "#2f6a88"), lz="#bfe0ff"),
    "sv_mini":  dict(cp=(("#d8a064", "#f2c884"), ("#a8784c", "#d8a868"), ("#6e6a44", "#a89a5c"), ("#4a5234", "#86864a")), nb="#fff0c8", tr=("#b08050", "#7a5a3a", "#3a2c20", "#c89a60"), su=("#a87848", "#5a3c24"), hj=("#5a6a38", "#3a4a28", "#c0b860"), lz="#ffe8a8"),
}
SV["sv_ayer"] = {k: (tuple(tuple(mez(q, "#a8854e", .55) for q in v) for v in vs) if k == "cp" else mez(vs, "#d8b878", .5) if isinstance(vs, str) else tuple(mez(q, "#8a6a3a", .55) for q in vs)) for k, vs in SV["sv_mini"].items()}

# ---------------------------------------------------------------- vegetación
def _bump(x, y, w, h, n, seed):
    """copa: borde de n lóbulos sobre media elipse; base plana en y"""
    r = R(seed); P = [(x - w / 2, y)] + [(x - w / 2 * math.cos(math.pi * (k + r.uniform(-.18, .18)) / n), y - h * math.sin(math.pi * (k + r.uniform(-.18, .18)) / n) * r.uniform(.9, 1.08)) for k in range(1, n)] + [(x + w / 2, y)]
    d = f"M{P[0][0]:.0f} {P[0][1]:.0f}"
    for a, b in zip(P, P[1:]): q = math.hypot(b[0] - a[0], b[1] - a[1]) * .56; d += f" A{q:.0f} {q:.0f} 0 0 1 {b[0]:.0f} {b[1]:.0f}"
    return d + "Z", P
def copaj(x, y, w, h, col, hl, seed=1, n=7, op=.55):
    """una copa con volumen: masa, media luna de luz arriba a la izquierda y golpes de hoja"""
    d, P = _bump(x, y, w, h, n, seed); d2, _ = _bump(x - w * .13, y - h * .2, w * .6, h * .62, max(4, n - 2), seed + 5); r = R(seed + 9)
    g = f'<path d="{d}" fill="{col}"/><path d="{d2}" fill="{hl}" opacity="{op * .5:.2f}"/>'
    dd = ""
    for k in range(int(5 + w / 60)):
        a = r.uniform(.12, .88) * math.pi; q = r.uniform(.35, .86); xx, yy = x - w / 2 * q * math.cos(a), y - h * q * math.sin(a); z = r.uniform(.05, .09) * w
        dd += f"M{xx - z:.0f} {yy:.0f} q{z * .5:.0f} {-z * .7:.0f} {z:.0f} 0 q{z * .5:.0f} {-z * .7:.0f} {z:.0f} 0"
    return g + f'<path d="{dd}" stroke="{hl}" stroke-width="{max(2.5, w * .012):.1f}" fill="none" stroke-linecap="round" opacity="{op}"/>'
def DOSEL(p, pal="sv_alba", hz=1150, seed=3, sun_xy=None, layers=(0, 1, 2, 3), emerg=True, step=150, amp=1.0, op=1.0):
    """la selva vista desde arriba de las copas: cuatro capas (.{p}-c0 … .{p}-c3) con bruma entre ellas, ceibos que sobresalen y sol. hz = altura de la capa más lejana"""
    c = SV[pal]; r = R(seed); g = ""
    if sun_xy: x, y, q = sun_xy; g += f'<g class="{p}-sol"><circle cx="{x}" cy="{y}" r="{q * 4.2:.0f}" fill="url(#{p}-sun)"/><circle cx="{x}" cy="{y}" r="{q}" fill="#fffbe0"/></g>'
    for k in layers:
        y = hz + k * step * (1 + k * .18); sc = (.62, .85, 1.25, 1.9)[k] * amp; col, hl = c["cp"][k]; g += f'<g class="{p}-c{k}">'
        if emerg and k in (1, 2):
            for _ in range(2 if k == 1 else 1):
                ex = r.choice((r.randint(40, 330), r.randint(740, 1040))); eh = r.randint(150, 230) * sc
                g += f'<path d="M{ex - 9 * sc:.0f} {y + 30:.0f} L{ex - 5 * sc:.0f} {y - eh:.0f} L{ex + 5 * sc:.0f} {y - eh:.0f} L{ex + 9 * sc:.0f} {y + 30:.0f}Z" fill="{mez(col, "#e8e0c0", .25)}"/>' + copaj(ex, y - eh + 26 * sc, 250 * sc, 78 * sc, col, hl, seed + k * 7, 7) + copaj(ex + 60 * sc, y - eh - 8 * sc, 170 * sc, 60 * sc, mez(col, hl, .25), hl, seed + k * 7 + 1, 6)
        x = -60 - r.randint(0, 80); q = 0
        while x < 1160:
            w = r.randint(150, 240) * sc; h = r.randint(80, 130) * sc
            g += copaj(x + w * .4, y + 40 * sc, w, h, mez(col, "#000000", .05 * (q % 2)), hl, seed * 31 + k * 97 + q, 7); x += w * .62; q += 1
        g += f'<rect x="-80" y="{y + 36 * sc:.0f}" width="1240" height="{max(60, 2000 - y - 36 * sc):.0f}" fill="{col}"/></g>'
        if k < 3: g += f'<ellipse class="{p}-nb" cx="540" cy="{y + 60 * sc:.0f}" rx="820" ry="{70 + 26 * k}" fill="url(#{p}-nbg)" opacity="{(.8, .6, .4)[k] * op}"/>'
    return f'<radialGradient id="{p}-nbg"><stop offset="0" stop-color="{c["nb"]}" stop-opacity=".75"/><stop offset="1" stop-color="{c["nb"]}" stop-opacity="0"/></radialGradient>' + g
def DOSJS(p, d, a=12, layers=(0, 1, 2, 3)):
    return "".join(PAR(p, f"c{k}", (-1) ** k * a * (.4 + k * .3), -(-1) ** k * a * (.4 + k * .3), d) for k in layers) + FT(f".{p}-nb", {"x": -50}, {"x": 50, "duration": d, "ease": "none"}, 0)
def tronco_a(x, y0, y1, w, col, hl, seed=1, roots=True, vine=True):
    """tronco amazónico con raíces tablares, luz de lado y corteza"""
    r = R(seed); L = r.uniform(-14, 14); rw = w * (1.25 if roots else .62)
    g = f'<path d="M{x - w / 2 + L:.0f} {y0} C{x - w / 2:.0f} {(y0 + y1) / 2:.0f} {x - w * .52:.0f} {y1 - w * 1.6:.0f} {x - rw:.0f} {y1} Q{x - w * .55:.0f} {y1 - w * .3:.0f} {x - w * .32:.0f} {y1 + 8} Q{x:.0f} {y1 - w * .34:.0f} {x + w * .36:.0f} {y1 + 10} Q{x + w * .6:.0f} {y1 - w * .3:.0f} {x + rw:.0f} {y1 + 2} C{x + w * .52:.0f} {y1 - w * 1.6:.0f} {x + w / 2:.0f} {(y0 + y1) / 2:.0f} {x + w / 2 + L:.0f} {y0}Z" fill="{col}"/>'
    g += f'<path d="M{x - w / 2 + L + 4:.0f} {y0} C{x - w / 2 + 4:.0f} {(y0 + y1) / 2:.0f} {x - w * .46:.0f} {y1 - w * 1.6:.0f} {x - rw * .9:.0f} {y1 - 6}" stroke="{hl}" stroke-width="{w * .1:.0f}" fill="none" opacity=".55" stroke-linecap="round"/>'
    g += f'<path d="' + " ".join(f"M{x + w * f + L:.0f} {y0 + r.randint(20, 200)} Q{x + w * f + r.randint(-10, 10):.0f} {(y0 + y1) / 2:.0f} {x + w * f * 1.1:.0f} {y1 - r.randint(60, 260)}" for f in (-.18, .08, .28)) + f'" stroke="#000" stroke-width="{max(3, w * .045):.0f}" fill="none" opacity=".16" stroke-linecap="round"/>'
    if vine: vx = x + w * r.choice((-.75, .8)); g += f'<path d="M{vx:.0f} {y0} q{r.randint(-40, 40)} {(y1 - y0) * .35:.0f} {r.randint(-16, 16)} {(y1 - y0) * r.uniform(.55, .8):.0f}" stroke="{mez(col, hl, .3)}" stroke-width="{max(4, w * .07):.0f}" fill="none" stroke-linecap="round"/>'
    return g
def hoja_pl(x, y, L=300, rot=0, w=.26, cols=("#1f7a48", "#0f5238", "#7fd070"), cls=None, cortes=5, seed=1):
    """hoja grande de platanillo: (x,y) = base del pecíolo, crece hacia arriba y se gira con rot"""
    a, b, c = cols; W = L * w; r = R(seed); g = f'<g transform="translate({x},{y}) rotate({rot})"><g' + (f' class="{cls}"' if cls else "") + '>'
    g += f'<path d="M0 0 L0 {-L * .2:.0f}" stroke="{c}" stroke-width="{L * .028:.0f}" stroke-linecap="round"/><path d="M0 {-L * .1:.0f} C{-W * 1.25:.0f} {-L * .3:.0f} {-W * 1.1:.0f} {-L * .8:.0f} 0 {-L} C{W * 1.1:.0f} {-L * .8:.0f} {W * 1.25:.0f} {-L * .3:.0f} 0 {-L * .1:.0f}Z" fill="{a}"/><path d="M0 {-L * .1:.0f} C{W * 1.25:.0f} {-L * .3:.0f} {W * 1.1:.0f} {-L * .8:.0f} 0 {-L}Z" fill="{b}" opacity=".6"/>'
    g += f'<path d="M0 {-L * .1:.0f} L0 {-L * .97:.0f}" stroke="{c}" stroke-width="{L * .018:.0f}" stroke-linecap="round"/><path d="' + " ".join(f"M0 {-L * f:.0f} Q{sx * W * .5:.0f} {-L * (f + .05):.0f} {sx * W * (.86 - abs(f - .5) * .7):.0f} {-L * (f + .13):.0f}" for f in [.2 + k * .1 for k in range(7)] for sx in (-1, 1)) + f'" stroke="{c}" stroke-width="{L * .007:.1f}" fill="none" opacity=".45"/>'
    return g + '</g></g>'
def hoja_mo(x, y, L=300, rot=0, cols=("#1f7a48", "#0f5238", "#7fd070"), cls=None):
    """hoja calada (costilla de Adán): (x,y) = base del pecíolo"""
    a, b, c = cols; g = f'<g transform="translate({x},{y}) rotate({rot}) scale({L / 300:.2f})"><g' + (f' class="{cls}"' if cls else "") + '>'
    half = "M0 -60 C-50 -30 -118 -50 -132 -100 L-70 -108 L-140 -128 Q-146 -152 -138 -172 L-68 -148 L-128 -198 Q-116 -224 -98 -240 L-52 -182 L-78 -258 Q-44 -290 0 -300 "
    g += f'<path d="M0 0 L0 -70" stroke="{c}" stroke-width="8" stroke-linecap="round"/><path d="{half}L0 -60Z" fill="{a}"/><g transform="scale(-1,1)"><path d="{half}L0 -60Z" fill="{mez(a, b, .6)}"/></g><path d="M0 -60 L0 -290 M0 -92 L-96 -76 M0 -130 L-108 -140 M0 -168 L-92 -206 M0 -208 L-62 -254 M0 -92 L96 -76 M0 -130 L108 -140 M0 -168 L92 -206 M0 -208 L62 -254" stroke="{c}" stroke-width="4.5" fill="none" stroke-linecap="round" opacity=".6"/>'
    return g + '</g></g>'
def fronda(x, y, L=300, rot=0, cols=("#1f7a48", "#0f5238", "#7fd070"), cls=None, n=11):
    """fronda de palma/helecho arqueada"""
    a, b, c = cols; g = f'<g transform="translate({x},{y}) rotate({rot})"><g' + (f' class="{cls}"' if cls else "") + '>'; d1 = d2 = ""
    for k in range(n):
        f = .16 + .82 * k / (n - 1); px, py = L * .22 * f * f, -L * f + L * .1 * f * f; l = L * .36 * math.sin(math.pi * min(.98, f * .86 + .1)) + 8; t = .5 + f * .35
        d1 += f"M{px:.0f} {py:.0f} q{-l * .5:.0f} {-l * .12:.0f} {-l * math.cos(t - .3):.0f} {-l * math.sin(t - .5) + l * .22:.0f} q{l * .3:.0f} {-l * .3:.0f} {l * math.cos(t - .3):.0f} {l * math.sin(t - .5) - l * .22 - L * .03:.0f}Z"; d2 += f"M{px:.0f} {py:.0f} q{l * .5:.0f} {-l * .3:.0f} {l * .92:.0f} {-l * .1:.0f} q{-l * .5:.0f} {-l * .02 + 4:.0f} {-l * .92:.0f} {l * .1 + L * .03:.0f}Z"
    return g + f'<path d="{d1}" fill="{a}"/><path d="{d2}" fill="{mez(a, b, .55)}"/><path d="M0 0 Q{L * .02:.0f} {-L * .5:.0f} {L * .22:.0f} {-L * .9:.0f}" stroke="{c}" stroke-width="{L * .02:.0f}" fill="none" stroke-linecap="round" opacity=".8"/></g></g>'
def MARCOH(p, pal="sv_alba", seed=3, top=True, bot=True, dark=.35, s=1.0, left=True, right=True, col=None):
    """hojas grandes de primer plano en las esquinas: clases .{p}-hl / .{p}-hr (se mecen con MARJS)"""
    c = col or tuple(mez(q, "#02120e", dark) for q in SV[pal]["hj"]); r = R(seed); g = ""
    for side, on in (("l", left), ("r", right)):
        if not on: continue
        X = (lambda v: v) if side == "l" else (lambda v: 1080 - v); q = 1 if side == "l" else -1; g += f'<g class="{p}-h{side}">'
        if top: g += fronda(X(-40), 60, 420 * s, q * 118, c) + hoja_pl(X(-30), -30, 430 * s, q * 142, .24, c, seed=seed) + hoja_mo(X(60), -60, 300 * s, q * (168 + r.randint(-8, 8)), c)
        if bot: g += hoja_pl(X(-40), 1960, 520 * s, q * 34, .22, c, seed=seed + 1) + fronda(X(20), 1960, 470 * s, q * 12, c) + hoja_mo(X(-30), 1800, 330 * s, q * 62, c) + hoja_pl(X(150), 1990, 330 * s, q * 26, .28, c, seed=seed + 2)
        g += '</g>'
    return g
def MARJS(p, d, a=1.3, left=True, right=True):
    return (SWAY(f".{p}-hl", a, d, "0 960") if left else "") + (SWAY(f".{p}-hr", -a, d, "1080 960") if right else "")
def SOTO(p, pal="sv_alba", hz=1240, seed=3, rays_=True, near=True, path=True, glow=(540, 900, 760), trunks=((90, 150), (960, 170)), mid=6, luz=.5):
    """el interior de la selva a la altura del suelo: claro de luz al fondo, tres filas de troncos (.t0 lejos, .t1 medio, .t2 cerca), haces de luz (.hz), suelo, sendero y helechos (.fe)"""
    c = SV[pal]; r = R(seed); g = f'<linearGradient id="{p}-sb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["cp"][3][0]}"/><stop offset=".45" stop-color="{c["cp"][1][0]}"/><stop offset=".72" stop-color="{c["cp"][0][0]}"/><stop offset="1" stop-color="{c["cp"][2][0]}"/></linearGradient><rect x="-60" y="-60" width="1200" height="2040" fill="url(#{p}-sb)"/>' + glowc(p, *glow, c["lz"], .85, "sl", "sl")
    g += f'<g class="{p}-t0">' + "".join(tronco_a(x, -40, hz + r.randint(-20, 10), r.randint(26, 46), c["tr"][0], c["nb"], seed + k, True, False) for k, x in enumerate(range(20, 1080, 118))) + '</g>'
    g += f'<g class="{p}-cq">' + "".join(copaj(x, r.randint(150, 300), r.randint(260, 380), 210, mez(c["cp"][1][0], c["cp"][2][0], .5), c["cp"][1][1], seed + 50 + k, 7, .4) for k, x in enumerate(range(0, 1150, 190))) + '</g>'
    g += f'<ellipse cx="540" cy="{hz}" rx="760" ry="120" fill="{c["nb"]}" opacity=".3" filter="url(#{p}-blur)"/>'
    g += f'<g class="{p}-t1">' + "".join(tronco_a(x, -40, hz + r.randint(40, 80), r.randint(54, 84), c["tr"][1], c["tr"][3], seed + 20 + k) for k, x in enumerate([int(60 + q * 960 / max(1, mid - 1)) + r.randint(-30, 30) for q in range(mid)]) if not 380 < x < 700) + '</g>'
    g += f'<linearGradient id="{p}-su" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["su"][0]}"/><stop offset="1" stop-color="{c["su"][1]}"/></linearGradient><path d="M-60 {hz + 30} Q270 {hz + 4} 540 {hz + 20} T1140 {hz + 26} L1140 1990 L-60 1990Z" fill="url(#{p}-su)"/>'
    if path: g += f'<linearGradient id="{p}-pg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["lz"]}" stop-opacity=".5"/><stop offset="1" stop-color="{c["lz"]}" stop-opacity=".04"/></linearGradient><path d="M506 {hz + 22} C500 {hz + 120} 380 {hz + 190} 420 {hz + 330} C450 {hz + 440} 330 {hz + 560} 260 1980 L860 1980 C760 {hz + 560} 640 {hz + 470} 640 {hz + 340} C640 {hz + 210} 560 {hz + 130} 566 {hz + 20}Z" fill="url(#{p}-pg)"/>'
    g += "".join(f'<path d="M{x} {y} q{w * .5:.0f} {-w * .16:.0f} {w} 0" stroke="{c["cp"][2][1]}" stroke-width="5" fill="none" opacity=".35" stroke-linecap="round"/>' for x, y, w in [(r.randint(-20, 1000), r.randint(hz + 60, 1880), r.randint(50, 130)) for _ in range(16)])
    fc = (c["cp"][2][0], c["cp"][3][0], c["cp"][2][1]); g += f'<g class="{p}-fe">' + "".join(fronda(x, hz + r.randint(50, 100), r.randint(110, 190), a, fc, n=8) for x in range(10, 1090, 150) if not 400 < x < 680 for a in (-38, 4, 40)) + '</g>'
    if rays_: g += f'<linearGradient id="{p}-hzg" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{hz + 280}"><stop offset="0" stop-color="{c["lz"]}"/><stop offset=".6" stop-color="{c["lz"]}" stop-opacity=".7"/><stop offset="1" stop-color="{c["lz"]}" stop-opacity="0"/></linearGradient><g class="{p}-hz" opacity="{luz}">' + "".join(f'<path d="M{x} -60 L{x + w} -60 L{x + w * 2.4 - 420:.0f} {hz + 300} L{x - 420 - w:.0f} {hz + 300}Z" fill="url(#{p}-hzg)" opacity="{o}"/>' for x, w, o in ((420, 70, .26), (620, 120, .2), (860, 60, .24), (1060, 150, .16))) + '</g>'
    if near: g += f'<g class="{p}-t2">' + "".join(tronco_a(x, -60, 1800 + r.randint(-40, 60), w, c["tr"][2], c["tr"][3], seed + 40 + k) for k, (x, w) in enumerate(trunks)) + '</g>'
    return g
def SOTJS(p, d, a=10, rays_=True, near=True):
    js = PAR(p, "t0", -a * .5, a * .5, d) + PAR(p, "t1", a, -a, d) + SWAY(f".{p}-fe", 1.6, d * .95, "540 1500") + FT(f".{p}-sl", {"opacity": .7}, {"opacity": .95, "duration": max(.6, d / 2), "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0) + SWAY(f".{p}-cq", .5, d, "540 0")
    if near: js += PAR(p, "t2", a * 1.8, -a * 1.8, d)
    if rays_: js += FT(f".{p}-hz", {"x": -26}, {"x": 26, "duration": d, "ease": "sine.inOut"}, 0)
    return js
def RAMAG(x0, y0, x1, y1, w=54, pal="sv_alba", seed=3, moss=True, brom=True, cls=None):
    """rama gruesa de primer plano donde se posan las aves (musgo, bromelias, ramitas)"""
    c = SV[pal]; a, hl = mez(c["tr"][2], "#5a3a24", .45), c["cp"][2][1]; r = R(seed); mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + 26
    g = '<g' + (f' class="{cls}"' if cls else "") + f'><path d="M{x0} {y0 - w * .62:.0f} Q{mx} {my - w * .5:.0f} {x1} {y1 - w * .34:.0f} L{x1} {y1 + w * .3:.0f} Q{mx} {my + w * .56:.0f} {x0} {y0 + w * .7:.0f}Z" fill="{a}"/><path d="M{x0} {y0 + w * .2:.0f} Q{mx} {my + w * .3:.0f} {x1} {y1 + w * .12:.0f} L{x1} {y1 + w * .3:.0f} Q{mx} {my + w * .56:.0f} {x0} {y0 + w * .7:.0f}Z" fill="#000" opacity=".25"/>'
    if moss: g += f'<path d="M{x0} {y0 - w * .6:.0f} Q{mx} {my - w * .48:.0f} {x1} {y1 - w * .33:.0f}" stroke="{c["cp"][2][0]}" stroke-width="{w * .3:.0f}" fill="none" stroke-linecap="round"/><path d="M{x0} {y0 - w * .7:.0f} Q{mx} {my - w * .58:.0f} {x1} {y1 - w * .42:.0f}" stroke="{hl}" stroke-width="{w * .1:.0f}" fill="none" stroke-linecap="round" stroke-dasharray="26 18"/>'
    if brom:
        for f in (.12, .9):
            bx, by = x0 + (x1 - x0) * f, (1 - f) ** 2 * y0 + 2 * f * (1 - f) * my + f * f * y1 + w * .1; g += "".join(hoja_pl(round(bx), round(by), 120, q, .1, (c["cp"][2][0], c["cp"][3][0], hl)) for q in (-70, -40, 40, 70, -12, 14)) + f'<path d="M{bx:.0f} {by - 20:.0f} l-9 -46 l9 -22 l9 22Z" fill="#ff5a4a"/>'
    return g + '</g>'

# ---------------------------------------------------------------- las aves
CV = dict(tucan="#ffb52e", guacamayo="#ff4a3c", tangara="#38b6ff", loro="#7be04a", gallito="#ff7a2a", jilguero="#ffd92e", colibri="#c084ff", paloma="#ffa9a0")      # color del canto de cada ave
CANTO = dict(tucan=((0, 1), (.2, 1), (.4, 0)), guacamayo=((0, 2), (.16, 0), (.32, 2)), tangara=((0, 1), (.15, 3), (.3, 2), (.46, 1)), loro=((0, 0), (.14, 1), (.28, 2)), gallito=((0, 0), (.22, 2)), jilguero=((0, 3), (.11, 2), (.22, 3), (.33, 1)), colibri=((0, 3), (.09, 3), (.18, 3)), paloma=((0, 0), (.3, 1), (.6, 0)))   # (segundo, altura): la misma tabla suena en audio.py
AV = {    # espalda · vientre · cabeza · garganta · ala (cerca del hombro, medio, puntas) · cola · pata · anillo del ojo · pico · escala
    "tucan":     dict(e="#1b1d2b", v="#1b1d2b", c="#1b1d2b", g="#ffe37a", a=("#2b3044", "#232739", "#12141f"), q="#12141f", p="#5a86a8", o="#4cc0f0", pk="tucan", s=1.12, vt="#e8402e"),
    "guacamayo": dict(e="#e8352b", v="#d42a26", c="#e8352b", g="#e8352b", a=("#e8352b", "#ffc928", "#2478e0"), q="#e8352b", p="#4a4450", o="#fff4e6", pk="gancho", s=1.22, vt="#c0201f"),
    "tangara":   dict(e="#1c5fd8", v="#49c8ff", c="#27d6cf", g="#6a3ce0", a=("#1c5fd8", "#143f9a", "#0c2350"), q="#0f2f78", p="#2a3450", o="#0c2350", pk="cono", s=.82, vt="#ffb52e"),
    "loro":      dict(e="#38b344", v="#7ad64a", c="#38b344", g="#8fe04e", a=("#2f9a40", "#e8402e", "#2166c8"), q="#23803a", p="#6a7078", o="#fff4e6", pk="gancho2", s=1.0, vt="#d8e84a"),
    "gallito":   dict(e="#ff5a22", v="#ff7a34", c="#ff5a22", g="#ff6a2a", a=("#2c2f3e", "#9aa0b4", "#14161f"), q="#1b1d29", p="#ffc23a", o="#ffe0a0", pk="cresta", s=1.0, vt="#ff7a34"),
    "jilguero":  dict(e="#e8b812", v="#ffe23a", c="#ffd92e", g="#ffe85a", a=("#3c3a30", "#fff3c4", "#1f1e1a"), q="#26251f", p="#7a5a34", o="#1f1e1a", pk="cono", s=.76, vt="#fff3a0"),
    "colibri":   dict(e="#1fae74", v="#8ae6c0", c="#1fae74", g="#a63cf0", a=("#1a8a62", "#146a58", "#0e4644"), q="#0e4a5a", p="#26303a", o="#0e3a34", pk="aguja", s=.62, vt="#d8fff0"),
    "paloma":    dict(e="#a4524e", v="#e0958a", c="#d98a84", g="#f0b0a4", a=("#8e4644", "#74383a", "#54282e"), q="#5e2c32", p="#ff5a50", o="#ffd0a0", pk="fino", s=.94, vt="#f0c0b0"),
}
def _pico(k, i, c):
    """pico (dentro de la cabeza, que está centrada en 0,0 y mira a +x). La mandíbula de abajo ({i}-bk) se abre con rotación en (20, 8)"""
    lo = lambda s: f'<g id="{i}-bk">{s}</g>'
    if k == "tucan": return lo('<path d="M22 6 C60 12 100 16 132 40 C104 40 58 34 24 24Z" fill="#f08a1c"/><path d="M118 32 L134 41 L108 39Z" fill="#1b1d2b"/>') + '<path d="M20 -20 C58 -42 122 -32 140 34 C142 42 134 42 130 34 C118 16 70 10 22 10Z" fill="#ff9a24"/><path d="M24 -20 C62 -38 116 -28 134 18 C112 -10 68 -18 24 -8Z" fill="#ffe04e"/><path d="M122 4 C134 16 141 28 140 36 C139 42 133 40 130 34 C128 26 126 18 122 4Z" fill="#1b1d2b"/><path d="M20 -22 Q31 -4 23 20" stroke="#1b1d2b" stroke-width="7" fill="none" stroke-linecap="round"/>'
    if k in ("gancho", "gancho2"):
        a, b = ("#fff0d8", "#3a3440") if k == "gancho" else ("#d8d2c4", "#6a6468"); return lo(f'<path d="M20 10 C34 12 42 18 40 28 C32 34 22 30 18 22Z" fill="{b}"/>') + f'<path d="M18 -20 C46 -26 62 -8 58 18 C57 32 50 38 46 34 C46 20 38 10 18 8Z" fill="{a}"/><path d="M58 6 C60 22 54 38 47 34 C48 24 50 16 58 6Z" fill="{b}" opacity=".8"/><circle cx="30" cy="-10" r="3" fill="{b}" opacity=".7"/>'
    if k == "cresta": return lo('<path d="M26 8 L46 10 L26 16Z" fill="#e0a020"/>') + '<path d="M24 0 L50 8 L24 10Z" fill="#ffc83a"/>'
    if k == "aguja": return lo('<path d="M26 4 L112 6 L26 9Z" fill="#101820"/>') + '<path d="M24 -4 L116 4 L24 5Z" fill="#26303a"/>'
    if k == "fino": return lo('<path d="M26 6 L54 11 L27 14Z" fill="#3a2a30"/>') + '<path d="M26 -3 Q42 -4 57 9 Q42 9 27 8Z" fill="#54424a"/>'
    return lo('<path d="M24 6 L54 10 L25 17Z" fill="#3a3a44"/>') + '<path d="M22 -9 Q44 -8 58 8 L24 9Z" fill="#54545e"/>'
def _cabeza_av(i, k, ojo="abierto"):
    c = AV[k]; g = ""
    if c["pk"] == "cresta": g += f'<path d="M-32 6 C-52 -40 -14 -78 26 -62 C56 -50 58 -14 44 4 Q8 20 -32 6Z" fill="{c["e"]}"/><path d="M-24 -10 C-32 -44 0 -66 28 -52" stroke="#c23a12" stroke-width="6" fill="none" stroke-linecap="round"/>'
    g += f'<circle r="34" fill="{c["c"]}"/>'
    if k == "tucan": g += f'<path d="M4 34 C28 30 38 14 34 -8 C24 -14 10 -6 4 6 C-4 18 -6 28 4 34Z" fill="{c["g"]}"/>'
    if k == "guacamayo": g += '<path d="M2 -20 C20 -26 34 -16 34 4 C34 20 20 26 8 20 C-4 12 -6 -12 2 -20Z" fill="#fff4e6"/><path d="M6 8 l18 -2 M8 14 l16 -1" stroke="#e8352b" stroke-width="2.4" stroke-linecap="round"/>'
    if k == "loro": g += '<path d="M-10 -32 C10 -40 32 -28 33 -10 C18 -20 2 -20 -10 -32Z" fill="#ffd93a"/>'
    if k == "jilguero": g += '<path d="M-22 -26 C-4 -42 28 -36 33 -12 C16 -20 -4 -14 -22 -26Z" fill="#26251f"/>'
    if k == "tangara": g += '<path d="M12 -30 C28 -26 36 -10 33 6 C24 2 14 -12 12 -30Z" fill="#0c2350"/>'
    if k in ("colibri", "paloma"): g += f'<path d="M34 6 C32 26 14 38 -6 34 C6 22 20 12 34 6Z" fill="{c["g"]}"/>'
    g += _pico(c["pk"], i, c); ex, ey = (12, -8) if k != "gallito" else (14, -6)
    if ojo == "abierto": g += f'<g id="{i}-ey"><circle cx="{ex}" cy="{ey}" r="11.5" fill="{c["o"]}"/><circle cx="{ex + 1}" cy="{ey}" r="7.4" fill="#0c0c14"/><circle cx="{ex + 3.6}" cy="{ey - 3}" r="2.7" fill="#fff"/></g>'
    else: g += f'<g id="{i}-ey"><path d="M{ex - 11} {ey} Q{ex} {ey + 9} {ex + 11} {ey}" stroke="{"#fff4e6" if k == "tucan" else "#1b1d2b"}" stroke-width="4.5" fill="none" stroke-linecap="round"/></g>'
    return g + '<path d="M-22 -18 Q-10 -31 6 -30" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" opacity=".28"/>'
def AVE(i, k, x=0, y=0, s=1.0, flip=1, gris=False, ojo="abierto", patas=True, cls=None):
    """ave posada, de perfil, mirando a +x (flip=-1: a −x). (x,y) = las patas; ≈ 210 px de alto a s=1. ids {i} (cuerpo entero), {i}-hd (cabeza, pivote en 28 −150), {i}-bk (pico de abajo), {i}-wg (ala), {i}-tl (cola)"""
    c = AV[k]; z = s * c["s"]; a, b, d = c["a"]
    g = f'<g transform="translate({x},{y}) scale({z * flip:.3f},{z:.3f})"><g id="{i}"' + (f' class="{cls}"' if cls else "") + '>'
    # cola
    if k == "guacamayo": t = f'<path d="M-34 -52 C-62 10 -86 90 -98 190 C-80 178 -52 90 -14 -14Z" fill="{c["q"]}"/><path d="M-30 -30 C-52 40 -64 90 -70 158 C-54 140 -34 70 -10 0Z" fill="#2478e0"/><path d="M-36 -46 C-62 14 -84 90 -96 180" stroke="#ff8a5a" stroke-width="4" fill="none" opacity=".6"/>'
    elif k == "colibri": t = f'<path d="M-30 -40 C-54 -6 -74 30 -84 62 L-60 40 L-52 66 C-40 34 -24 10 -8 -16Z" fill="{c["q"]}"/>'
    else: L = dict(tucan=84, tangara=62, loro=58, gallito=44, jilguero=60, paloma=76)[k]; t = f'<path d="M-32 -54 L{-44 - L * .62:.0f} {L * .62:.0f} L{-20 - L * .5:.0f} {L * .84:.0f} L-6 -16Z" fill="{c["q"]}"/><path d="M-20 -34 L{-32 - L * .56:.0f} {L * .72:.0f}" stroke="#fff" stroke-width="3" opacity=".16"/>'
    g += f'<g id="{i}-tl">{t}</g>'
    if patas: g += f'<path d="M-2 -20 L0 2 M20 -24 L20 2" stroke="{c["p"]}" stroke-width="8" stroke-linecap="round"/><path d="M-14 4 L12 4 M8 4 L36 4" stroke="{c["p"]}" stroke-width="8" stroke-linecap="round"/>'
    g += f'<path d="M30 -156 C66 -132 72 -70 38 -32 C18 -10 -22 -8 -44 -34 C-64 -60 -42 -122 -12 -150 Z" fill="{c["e"]}"/><path d="M36 -146 C68 -122 68 -66 38 -34 C22 -16 2 -12 -14 -18 C24 -46 36 -96 16 -146Z" fill="{c["v"]}"/>'
    if k == "tucan": g += f'<path d="M30 -156 C60 -140 70 -112 62 -92 C44 -84 24 -96 14 -120 Q8 -142 12 -152Z" fill="{c["g"]}"/><path d="M62 -94 C46 -84 26 -94 15 -116" stroke="#e8402e" stroke-width="7" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M-14 -18 C-2 -12 16 -14 28 -24 Q10 -34 -6 -26Z" fill="{c["vt"]}"/>'
    # ala plegada
    g += f'<g id="{i}-wg"><path d="M2 -138 C-38 -126 -66 -70 -92 4 C-62 -2 -18 -30 8 -66 C24 -92 18 -124 2 -138Z" fill="{d}"/><path d="M2 -138 C-34 -126 -58 -84 -76 -26 C-46 -36 -12 -52 9 -76 C22 -98 16 -126 2 -138Z" fill="{b}"/><path d="M2 -138 C-26 -128 -44 -102 -54 -66 C-30 -70 -4 -76 12 -92 C18 -110 12 -130 2 -138Z" fill="{a}"/><path d="M-20 -70 Q-46 -40 -74 -12 M2 -72 Q-26 -36 -58 -8" stroke="#000" stroke-width="3" opacity=".22" fill="none" stroke-linecap="round"/><path d="M-6 -126 Q-32 -108 -44 -78" stroke="#fff" stroke-width="4" opacity=".25" fill="none" stroke-linecap="round"/></g>'
    g += f'<g transform="translate(26,-172)"><g id="{i}-hd">{_cabeza_av(i, k, ojo)}</g></g></g></g>'
    return GRIS(g, .96, .62) if gris else g
def CANTA(i, k, t0, n=1, gap=.9, tilt=-13):
    """abre el pico y alza la cabeza en cada nota de su canto (CANTO). Una sola vez por ave y escena: n = repeticiones"""
    js = ""
    for q in range(n):
        t = t0 + q * gap; T_ = [a for a, _ in CANTO[k]]
        js += TO(f"#{i}-hd", {"rotation": tilt, "svgOrigin": "-6 24", "duration": .12, "ease": "power2.out"}, t) + TO(f"#{i}-hd", {"rotation": 0, "svgOrigin": "-6 24", "duration": .2, "ease": "power1.inOut"}, t + T_[-1] + .16)
        for a in T_: js += FT(f"#{i}-bk", {"rotation": 3, "svgOrigin": "20 8"}, {"rotation": 24, "duration": .055, "ease": "power1.out", "yoyo": True, "repeat": 1, "immediateRender": False}, round(t + a, 3))
    return js
def AVEJS(i, d, ph=0.0, amp=4):
    """vida de un ave posada: respira y mueve la cola"""
    return FT(f"#{i}", {"y": 0}, {"y": -amp, "duration": .62, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .62))}, ph) + FT(f"#{i}-tl", {"rotation": -4, "svgOrigin": "-20 -34"}, {"rotation": 5, "duration": .85, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .85))}, ph)
def notasv(p, k, x, y, s=1.0, cls="nt", dx=62, dir=1, col=None):
    """el canto dibujado: una nota de luz por sonido, a la altura de su tono, unidas por un hilo. Clases .{p}-{cls}0, 1, 2… Aparecen con CANTAV"""
    c = col or CV[k]; P = [(x + dir * dx * s * (.6 + q), y - h * 38 * s - q * 14 * s) for q, (_, h) in enumerate(CANTO[k])]; g = ""
    for q, (a, b) in enumerate(P):
        if q: g += f'<g class="{p}-{cls}{q}" opacity="0"><path d="M{P[q - 1][0]:.0f} {P[q - 1][1]:.0f} L{a:.0f} {b:.0f}" stroke="{c}" stroke-width="{5 * s:.1f}" stroke-linecap="round" opacity=".55"/></g>'
        g += f'<g class="{p}-{cls}{q}" opacity="0"><circle cx="{a:.0f}" cy="{b:.0f}" r="{30 * s:.0f}" fill="{c}" opacity=".2"/><ellipse cx="{a:.0f}" cy="{b:.0f}" rx="{17 * s:.0f}" ry="{14 * s:.0f}" fill="{c}" transform="rotate(-18 {a:.0f} {b:.0f})"/><ellipse cx="{a - 5 * s:.0f}" cy="{b - 5 * s:.0f}" rx="{5 * s:.0f}" ry="{3.5 * s:.0f}" fill="#fff" opacity=".8"/></g>'
    return f'<g class="{p}-{cls}g">{g}</g>'
def CANTAV(p, k, t0, cls="nt", hold=.7, rise=26, out=True):
    """las notas aparecen al ritmo del canto y suben; out: se apagan al final"""
    js = "".join(FT(f".{p}-{cls}{q}", {"opacity": 0}, {"opacity": 1, "duration": .07, "ease": "none"}, round(t0 + a, 3)) for q, (a, _) in enumerate(CANTO[k])); T1 = CANTO[k][-1][0]
    js += FT(f".{p}-{cls}g", {"y": 0}, {"y": -rise, "duration": T1 + hold + .35, "ease": "sine.out"}, round(t0, 3))
    return js + (TO(f".{p}-{cls}g", {"opacity": 0, "duration": .3, "ease": "power1.in"}, round(t0 + T1 + hold, 3)) if out else "")
def pluma_c(x, y, s=1.0, rot=0, k="tangara", cls=None, col=None, glow=False, gris=False):
    """una pluma de color (≈ 150 px a s=1). (x,y) = centro"""
    c = AV[k]; a, b = col or ((c["v"], c["e"]) if k not in ("tucan", "gallito") else ("#ffe37a", "#ff9a24") if k == "tucan" else ("#ff8a3a", "#ff5a22"))
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g' + (f' class="{cls}"' if cls else "") + '>'
    if glow: g += "".join(f'<ellipse rx="{q}" ry="{q * 1.5}" fill="{a}" opacity="{o}"/>' for q, o in ((78, .08), (58, .1), (42, .12)))
    g += f'<path d="M0 84 C-6 60 -30 34 -30 -8 C-30 -46 -12 -72 4 -82 C20 -62 32 -36 28 0 C26 34 8 58 0 84Z" fill="{b}"/><path d="M0 84 C-6 60 -30 34 -30 -8 C-30 -46 -12 -72 4 -82 C2 -30 2 30 0 84Z" fill="{a}"/><path d="M0 96 C0 40 4 -20 4 -76" stroke="#fff" stroke-width="3.4" fill="none" stroke-linecap="round" opacity=".8"/><path d="M-26 14 L-10 4 M-29 -14 L-12 -22 M26 18 L10 8" stroke="#000" stroke-width="3" opacity=".22" stroke-linecap="round"/>'
    g += '</g></g>'; return GRIS(g, .96, .72) if gris else g
def AVEV(i, k, x=0, y=0, s=1.0, flip=1, gris=False, cls=None):
    """ave en vuelo, de perfil, hacia +x. (x,y) = centro del cuerpo; ≈ 300 px de largo a s=1. ids {i}, {i}-w1 (ala cercana), {i}-w2 (ala lejana): se baten con VUELA"""
    c = AV[k]; z = s * (.75 + c["s"] * .25); a, b, d = c["a"]; L = dict(guacamayo=190, colibri=60, tucan=96, paloma=86).get(k, 72)
    g = f'<g transform="translate({x},{y}) scale({z * flip:.3f},{z:.3f})"><g id="{i}"' + (f' class="{cls}"' if cls else "") + '>'
    al = lambda q: f'<path d="M34 -8 C20 -70 -30 -130 -92 -176 C-104 -150 -96 -126 -110 -118 C-104 -92 -96 -80 -104 -66 C-88 -44 -74 -36 -76 -22 C-50 -4 -10 6 18 4Z" fill="{d}"/><path d="M34 -8 C22 -60 -16 -104 -60 -136 C-74 -92 -70 -52 -52 -16 C-30 -2 -4 4 18 4Z" fill="{b}"/><path d="M34 -8 C26 -44 4 -72 -24 -94 C-38 -62 -36 -34 -24 -8 Q-4 4 18 4Z" fill="{a}"/><path d="M-20 -86 Q-50 -110 -86 -146 M-32 -50 Q-60 -70 -98 -92 M-28 -20 Q-54 -34 -84 -46" stroke="#000" stroke-width="3" opacity=".2" fill="none" stroke-linecap="round"/>'
    g += f'<g id="{i}-w2" opacity=".85"><g transform="translate(14,-2) scale(.9)">{al(1)}<path d="M34 -8 C20 -70 -30 -130 -92 -176 C-96 -100 -76 -40 18 4Z" fill="#000" opacity=".2"/></g></g>'
    g += f'<path d="M-44 -10 L{-60 - L} {8 + L * .12:.0f} L{-48 - L * .8:.0f} {26 + L * .1:.0f} L-34 22Z" fill="{c["q"]}"/>' + (f'<path d="M-44 4 L{-40 - L * .8:.0f} {24 + L * .1:.0f} L-34 20Z" fill="#2478e0"/>' if k == "guacamayo" else "")
    g += f'<path d="M66 -24 C40 -44 -20 -34 -58 0 C-40 26 10 38 48 24 C66 14 76 -6 66 -24Z" fill="{c["e"]}"/><path d="M70 -4 C62 18 20 40 -30 18 C0 20 40 10 66 -14Z" fill="{c["v"]}"/><g transform="translate(74,-16) scale(.8)"><g id="{i}-hd">{_cabeza_av(i, k)}</g></g><g id="{i}-w1">{al(0)}</g></g></g>'
    return GRIS(g, .96, .62) if gris else g
def VUELA(i, d, per=.17, t0=0.0, bob=10):
    n = max(1, int(d / per)); js = ""
    for w, lo in (("w1", -.62), ("w2", -.5)): js += FT(f"#{i}-{w}", {"scaleY": 1, "svgOrigin": "10 -4"}, {"scaleY": lo, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0)
    return js + FT(f"#{i}", {"y": bob}, {"y": -bob, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0)
def AVEF(i, k, x=0, y=0, s=1.0, rot=0, cls=None):
    """ave de frente con las alas abiertas (viene hacia nosotros). (x,y) = centro; ≈ 430 px de ancho a s=1. ids {i}, {i}-wl, {i}-wr: se baten con VIENEF"""
    c = AV[k]; a, b, d = c["a"]; w = f'<path d="M14 -10 C40 -74 110 -112 210 -120 C204 -98 212 -88 198 -76 C200 -58 188 -48 180 -44 C176 -26 160 -20 148 -20 C136 -4 110 4 90 0 C60 18 30 24 12 20Z" fill="{d}"/><path d="M14 -10 C38 -62 90 -92 158 -98 C156 -60 130 -30 96 -14 C60 10 30 22 12 18Z" fill="{b}"/><path d="M14 -10 C34 -48 64 -68 104 -74 C102 -46 74 -16 44 4 Q24 16 12 16Z" fill="{a}"/><path d="M96 -66 Q140 -90 190 -102 M80 -34 Q130 -52 178 -58 M56 -4 Q96 -18 140 -28" stroke="#000" stroke-width="3" fill="none" opacity=".2" stroke-linecap="round"/>'
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"' + (f' class="{cls}"' if cls else "") + f'><path d="M-14 36 L-22 {120 if k == "guacamayo" else 84} L0 {150 if k == "guacamayo" else 92} L22 {120 if k == "guacamayo" else 84} L14 36Z" fill="{c["q"]}"/><g id="{i}-wr">{w}</g><g id="{i}-wl"><g transform="scale(-1,1)">{w}</g></g>'
    g += f'<path d="M0 -44 C34 -40 42 0 28 36 Q0 62 -28 36 C-42 0 -34 -40 0 -44Z" fill="{c["v"]}"/><circle cy="-44" r="33" fill="{c["c"]}"/>'
    if k == "guacamayo": g += '<path d="M-28 -52 Q-14 -66 -6 -44 Q-10 -28 -24 -32Z M28 -52 Q14 -66 6 -44 Q10 -28 24 -32Z" fill="#fff4e6"/>'
    if k == "tucan": g += '<path d="M-28 -30 Q0 -8 28 -30 Q24 4 0 10 Q-24 4 -28 -30Z" fill="#ffe37a"/>'
    if k == "gallito": g += f'<path d="M-10 -70 Q0 -104 10 -70 L8 -40 L-8 -40Z" fill="#c23a12"/>'
    if k == "loro": g += '<path d="M-20 -70 Q0 -82 20 -70 Q12 -54 0 -54 Q-12 -54 -20 -70Z" fill="#ffd93a"/>'
    pk = dict(tucan=("#ff9a24", 15, 30), guacamayo=("#fff0d8", 13, 24), loro=("#d8d2c4", 12, 20), gallito=("#ffc83a", 7, 12)).get(k, ("#3a3a44", 7, 14))
    g += "".join(f'<circle cx="{q * 17}" cy="-50" r="8.5" fill="{c["o"]}"/><circle cx="{q * 16}" cy="-50" r="5.6" fill="#0c0c14"/><circle cx="{q * 16 + 2}" cy="-52" r="2" fill="#fff"/>' for q in (-1, 1)) + f'<path d="M{-pk[1]} -42 Q0 {-42 - pk[1] * .7:.0f} {pk[1]} -42 Q{pk[1] * .7:.0f} {-42 + pk[2] * .6:.0f} 0 {-42 + pk[2]} Q{-pk[1] * .7:.0f} {-42 + pk[2] * .6:.0f} {-pk[1]} -42Z" fill="{pk[0]}"/><path d="M0 -44 L0 {-44 + pk[2]}" stroke="#000" stroke-width="2.4" opacity=".25"/>'
    return g + '</g></g>'
def ALETEA(i, d, per=.16, t0=0.0, baja=52):
    """aleteo de frente: las alas giran desde el hombro (con scaleY pasaban por cero y en la mitad de los fotogramas eran una raya). Aves grandes sobre fondo claro: per ≥ .6 y baja ≈ 38, o destellos.py falla (con .13 daban 7 destellos/s)"""
    n = max(1, int(d / per)); return "".join(FT(f"#{i}-{w}", {"rotation": -q * 20, "scaleY": 1.05, "svgOrigin": "0 0"}, {"rotation": q * baja, "scaleY": .78, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0) for w, q in (("wl", -1), ("wr", 1)))

# ---------------------------------------------------------------- cabezas (Etsa, el niño de la resortera, el viejo)
def _ojosn(i, st, iris="#6a3a1c", s=1.0, look=0, ly=0, ceja="#241610", gc=5):
    """ojos grandes con iris y párpado. st: calm | sad | wow | cerr (cerrados) | risa | firme"""
    if st in ("cerr", "risa"): dy = 1 if st == "cerr" else -1; o = "".join(f'<path d="M{q * 21 - 13} {-1 - 5 * (dy < 0)} Q{q * 21} {-1 + 12 * dy} {q * 21 + 13} {-1 - 5 * (dy < 0)}" stroke="{ceja}" stroke-width="5" fill="none" stroke-linecap="round"/>' for q in (-1, 1))
    else:
        ry = dict(wow=19, firme=13).get(st, 16); o = "".join(f'<ellipse cx="{q * 21}" cy="-2" rx="14.5" ry="{ry}" fill="#fffaf0"/><circle cx="{q * 21 + look}" cy="{-1 + ly}" r="{9.6 if st != "wow" else 8.6}" fill="{iris}"/><circle cx="{q * 21 + look}" cy="{-1 + ly}" r="5.4" fill="#120a08"/><circle cx="{q * 21 + look + 3.6}" cy="{-5 + ly}" r="3" fill="#fff"/><circle cx="{q * 21 + look - 3}" cy="{3 + ly}" r="1.5" fill="#fff" opacity=".8"/><path d="M{q * 21 - 15} {-ry * .55 - 1 + (-5 * q if st == "sad" else 4 * q if st == "firme" else 0):.0f} Q{q * 21} {-ry - 6} {q * 21 + 15} {-ry * .55 - 1 + (5 * q if st == "sad" else -4 * q if st == "firme" else 0):.0f}" stroke="{ceja}" stroke-width="4" fill="none" stroke-linecap="round"/>' for q in (-1, 1))
    b = dict(sad=("M-40 -21 Q-25 -29 -9 -37", "M40 -21 Q25 -29 9 -37"), wow=("M-38 -36 Q-23 -46 -8 -40", "M38 -36 Q23 -46 8 -40"), firme=("M-38 -34 Q-23 -32 -8 -25", "M38 -34 Q23 -32 8 -25")).get(st, ("M-37 -29 Q-23 -37 -9 -31", "M37 -29 Q23 -37 9 -31"))
    return f'<g id="{i}-eyes">{o}</g>' + "".join(f'<path d="{q}" stroke="{ceja}" stroke-width="{gc}" fill="none" stroke-linecap="round"/>' for q in b)
def _bocan(i, st, lab="#8a3a2e"):
    m = {"calm": f'<path d="M-10 31 Q0 38 10 31" stroke="{lab}" stroke-width="4.4" fill="none" stroke-linecap="round"/>', "sad": f'<path d="M-11 36 Q0 26 11 36" stroke="{lab}" stroke-width="4.4" fill="none" stroke-linecap="round"/>', "firme": f'<path d="M-10 33 L10 33" stroke="{lab}" stroke-width="4.4" fill="none" stroke-linecap="round"/>',
         "wow": f'<ellipse cy="34" rx="8" ry="10" fill="#4a1a18"/><ellipse cy="39" rx="5" ry="4" fill="#d06a62"/>', "risa": '<path d="M-19 26 Q0 56 19 26 Q0 31 -19 26Z" fill="#4a1a18"/><path d="M-15 28 Q0 33 15 28 L13 33 Q0 37 -13 33Z" fill="#fffaf0"/><ellipse cy="43" rx="8" ry="4.5" fill="#d06a62"/>', "silba": f'<circle cy="33" r="8.5" fill="{lab}"/><circle cy="33" r="4.2" fill="#3a1210"/>'}
    return f'<g id="{i}-mouth">{m.get(st, m["calm"])}</g>'
PIEL, PIEL2 = "#b9794c", "#96593a"
def CABN(i, p, face="front", ojo="calm", boca=None, look=0, ly=0, quien="etsa"):
    """cabeza centrada en (0,0), radio ≈ 56. quien: etsa | nino | viejo. face: front | side (a +x) | back. ids {i}-eyes, {i}-mouth, {i}-ck (mejilla que se infla, solo side)"""
    boca = boca or (ojo if ojo in ("sad", "wow", "risa", "firme") else "calm"); vj = quien == "viejo"; sk, sk2 = (PIEL, PIEL2) if quien == "etsa" else ("#c08a60", "#9a6644"); h, hl = ("#f2efe8", "#ffffff") if vj else ("#1d1518", "#5a4650") if quien == "etsa" else ("#2c1c14", "#6a4a34")
    g = ""
    if quien == "etsa": g += f'<path d="M-54 -10 C-62 10 -58 28 -48 34 L48 34 C58 28 62 10 54 -10Z" fill="{mez(h, "#000000", .25)}"/>' if face != "side" else ""
    g += f'<rect x="-15" y="38" width="30" height="34" rx="9" fill="{sk2}"/>'
    if face == "back": return g + f'<ellipse rx="57" ry="60" fill="{sk}"/>' + (f'<path d="M-61 6 C-66 -78 66 -78 61 6 C60 22 54 30 46 34 Q0 46 -46 34 C-54 30 -60 22 -61 6Z" fill="{h}"/><path d="M-34 -44 C-46 0 -42 18 -32 36 M0 -56 L0 40 M34 -44 C46 0 42 18 32 36" stroke="{hl}" stroke-width="4" fill="none" opacity=".35" stroke-linecap="round"/>' if quien == "etsa" else f'<path d="M-58 4 C-62 -72 62 -72 58 4 C52 40 24 52 0 52 C-24 52 -52 40 -58 4Z" fill="{h}"/>')
    if face == "side":
        g += f'<path d="M-50 -4 C-50 -48 -20 -62 6 -61 C38 -59 52 -38 52 -14 C52 -8 54 -4 60 6 C66 14 60 19 53 19 C54 25 55 28 52 32 C52 42 44 56 22 57 C-24 58 -50 34 -50 -4Z" fill="{sk}"/><path d="M-50 -4 C-50 34 -24 58 22 57 C6 48 -24 36 -30 -10Z" fill="{sk2}" opacity=".5"/>'
        g += f'<g id="{i}-ck"><circle cx="33" cy="27" r="15" fill="{mez(sk, "#ffffff", .1)}"/><circle cx="33" cy="26" r="10" fill="#e0705a" opacity=".35"/></g>' if quien != "viejo" else '<circle cx="30" cy="24" r="11" fill="#e0705a" opacity=".28"/>'
        if ojo in ("cerr", "risa"): g += f'<g id="{i}-eyes"><path d="M18 -4 Q30 {6 if ojo == "cerr" else -16} 41 -5" stroke="#241610" stroke-width="5" fill="none" stroke-linecap="round"/></g>'
        else: g += f'<g id="{i}-eyes"><ellipse cx="29" cy="-6" rx="13" ry="{18 if ojo == "wow" else 15.5}" fill="#fffaf0"/><circle cx="{34 + look}" cy="{-5 + ly}" r="9" fill="#6a3a1c"/><circle cx="{35 + look}" cy="{-5 + ly}" r="5" fill="#120a08"/><circle cx="{37 + look}" cy="{-9 + ly}" r="2.8" fill="#fff"/><path d="M15 -15 Q28 -28 42 -17" stroke="#241610" stroke-width="4" fill="none" stroke-linecap="round"/></g>'
        g += f'<path d="M16 {-32 if ojo != "wow" else -40} Q30 {-41 if ojo != "wow" else -50} 43 {-33 if ojo != "sad" else -28}" stroke="{h if vj else "#241610"}" stroke-width="{8 if vj else 5}" fill="none" stroke-linecap="round"/>'
        g += f'<g id="{i}-mouth">' + (f'<ellipse cx="53" cy="31" rx="7" ry="6.5" fill="#8a3a2e"/><circle cx="56" cy="31" r="2.8" fill="#3a1210"/>' if boca == "silba" else '<path d="M34 28 Q46 44 54 28Z" fill="#4a1a18"/><path d="M36 29 L52 29 L50 33 L39 33Z" fill="#fffaf0"/>' if boca == "risa" else '<ellipse cx="46" cy="34" rx="6" ry="8" fill="#4a1a18"/>' if boca == "wow" else f'<path d="M36 {33 if boca != "sad" else 38} Q46 {38 if boca != "sad" else 31} 53 {31 if boca != "sad" else 37}" stroke="#8a3a2e" stroke-width="4.4" fill="none" stroke-linecap="round"/>') + '</g>'
        g += f'<ellipse cx="-8" cy="4" rx="9" ry="13" fill="{sk}"/><path d="M-11 -2 Q-3 4 -9 11" stroke="{sk2}" stroke-width="3" fill="none"/>'
        if quien == "etsa": g += f'<path d="M50 -32 C44 -68 6 -76 -22 -66 C-58 -52 -66 -10 -58 20 C-54 32 -48 36 -38 36 C-32 28 -30 22 -24 14 C-18 16 -12 14 -10 8 C-14 -4 -12 -16 -6 -30 Q12 -34 24 -40 Q38 -34 50 -32Z" fill="{h}"/><path d="M34 -52 C8 -62 -34 -56 -44 -4" stroke="{hl}" stroke-width="6" fill="none" opacity=".6" stroke-linecap="round"/>'
        elif vj: g += f'<path d="M4 -62 C-34 -66 -62 -38 -56 0 C-54 16 -46 26 -36 28 C-28 14 -26 0 -18 -10 C-10 -20 -8 -40 4 -62Z" fill="{h}"/><path d="M34 14 q8 8 3 16 M24 -2 l-7 4 M24 4 l-6 6" stroke="{sk2}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".8"/>'
        else: g += f'<path d="M48 -26 C40 -68 -20 -76 -46 -42 C-60 -22 -54 12 -42 24 C-34 6 -26 -10 -16 -18 Q10 -20 22 -34 Q34 -28 48 -26Z" fill="{h}"/>'
        return g
    g += f'<ellipse cx="-56" cy="6" rx="10" ry="14" fill="{sk}"/><ellipse cx="56" cy="6" rx="10" ry="14" fill="{sk}"/><ellipse rx="56" ry="60" fill="{sk}"/><path d="M12 -58 C60 -50 70 40 6 60 C40 40 44 -30 12 -58Z" fill="{sk2}" opacity=".35"/><circle cx="-34" cy="20" r="11" fill="#e0705a" opacity=".32"/><circle cx="34" cy="20" r="11" fill="#e0705a" opacity=".32"/>'
    g += f'<path d="M-5 13 Q0 {19 if not vj else 22} 6 13" stroke="{sk2}" stroke-width="4" fill="none" stroke-linecap="round"/>' + _ojosn(i, ojo, look=look, ly=ly, ceja="#241610" if not vj else "#5a4a40", gc=5) + _bocan(i, boca)
    if quien == "etsa": g += f'<path d="M-60 6 C-74 -40 -54 -76 0 -76 C54 -76 74 -40 60 6 Q52 6 49 -6 C50 -18 49 -28 46 -38 Q34 -46 22 -42 Q12 -50 2 -42 Q-10 -50 -20 -42 Q-34 -46 -46 -38 C-49 -28 -50 -18 -49 -6 Q-52 6 -60 6Z" fill="{h}"/><path d="M-40 -54 C-20 -68 14 -70 36 -58" stroke="{hl}" stroke-width="6" fill="none" opacity=".6" stroke-linecap="round"/>'
    elif vj: g += f'<path d="M-57 10 C-70 -30 -48 -62 -20 -62 C-34 -50 -44 -30 -47 -8Z M57 10 C70 -30 48 -62 20 -62 C34 -50 44 -30 47 -8Z" fill="{h}"/><path d="M-22 -60 Q0 -76 24 -60 Q0 -66 -22 -60Z" fill="{h}"/><path d="M-39 -31 Q-23 -42 -8 -33 M39 -31 Q23 -42 8 -33" stroke="{h}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M-22 -48 Q0 -53 22 -48 M-24 16 Q-26 28 -18 36 M24 16 Q26 28 18 36 M-44 -4 l-7 -4 M-44 2 l-8 1 M44 -4 l7 -4 M44 2 l8 1" stroke="{sk2}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".75"/>'
    else: g += f'<path d="M-58 -2 C-66 -54 -36 -74 2 -72 C40 -74 66 -50 58 -2 C52 -20 44 -30 30 -38 Q10 -26 -12 -36 Q-40 -32 -58 -2Z" fill="{h}"/><path d="M-34 -52 C-14 -64 16 -64 34 -52" stroke="{hl}" stroke-width="5" fill="none" opacity=".5" stroke-linecap="round"/>'
    return g

# ---------------------------------------------------------------- Etsa
TUN, TUN2, TUN3, FAJA = "#f3dfb2", "#9c5230", "#d99a3a", "#c93f2c"
def CERB(x0=0, y0=0, L=520, w=15, op_=True, i=None):
    """cerbatana horizontal: boquilla en (x0,y0), boca en x0+L. {i}-tb"""
    return f'<g' + (f' id="{i}-tb"' if i else "") + f'><path d="M{x0} {y0 - w * .62:.1f} L{x0 + L} {y0 - w * .42:.1f} L{x0 + L} {y0 + w * .42:.1f} L{x0} {y0 + w * .62:.1f}Z" fill="#5a3420"/><path d="M{x0} {y0 - w * .3:.1f} L{x0 + L} {y0 - w * .2:.1f}" stroke="#a8703e" stroke-width="{w * .24:.1f}"/><path d="' + " ".join(f"M{x0 + L * f:.0f} {y0 - w * .55:.1f} l0 {w * 1.1:.1f}" for f in (.24, .27, .52, .55, .8, .83)) + f'" stroke="#e0b060" stroke-width="{w * .3:.1f}"/><path d="M{x0 - 10} {y0 - w * .8:.1f} L{x0 + 12} {y0 - w * .62:.1f} L{x0 + 12} {y0 + w * .62:.1f} L{x0 - 10} {y0 + w * .8:.1f}Z" fill="#e8d2a0"/><ellipse cx="{x0 + L}" cy="{y0}" rx="{w * .22:.1f}" ry="{w * .42:.1f}" fill="#160a06"/></g>'
def _brazo(x0, y0, x1, y1, x2, y2, sk=PIEL, tela=TUN, w=23):
    """brazo doblado: hombro → codo → mano, con manga corta"""
    mx, my = x0 + (x1 - x0) * .55, y0 + (y1 - y0) * .55
    return f'<path d="M{x0} {y0} Q{x1} {y1} {x2} {y2}" stroke="{sk}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M{x0} {y0} L{mx:.0f} {my:.0f}" stroke="{tela}" stroke-width="{w + 9}" stroke-linecap="round"/><circle cx="{x2}" cy="{y2}" r="{w * .6:.1f}" fill="{sk}"/>'
def ETSA(i, p, x=0, y=0, s=1.0, flip=1, face="front", ojo="calm", boca=None, pose="normal", alfa=0, L=520, look=0, ly=0, sombra=True, sol=0.0, tint=None, quien="etsa"):
    """Etsa niño (≈ 345 px a s=1): túnica de algodón a rayas, faja roja y collar de semillas, sin corona de plumas. Pose «sopla» y «hombro» llevan la cerbatana y los dos brazos dentro del rig (nunca tres brazos).
    ids {i}-pos > {i} > {i}-lL/-lR, {i}-body, {i}-aL/-aR (pose normal), {i}-head, {i}-ar (pose sopla: brazos + tubo + cabeza, gira en 4 −206), {i}-tb. sol: brillo dorado detrás"""
    n = quien == "nino"; tu, t2, t3, fj = (TUN, TUN2, TUN3, FAJA) if not n else ("#e9e2cf", "#c8b890", "#c8b890", "#6a4a2c"); sk, sk2 = (PIEL, PIEL2) if not n else ("#c08a60", "#9a6644")
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip:.3f},{s:.3f})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    if sol: g += f'<g id="{i}-hal"><circle cy="-190" r="330" fill="url(#{p}-gold)" opacity="{sol * .7:.2f}"/></g>'
    if sombra: g += '<ellipse cx="0" cy="2" rx="62" ry="11" fill="#000" opacity=".28"/>'
    pn = "" if not n else f'<path d="M-13 -4 L13 -4 L12 50 L-12 50Z" fill="#5a6a80"/>'
    leg = f'<path d="M-11 0 L11 0 L9 92 L-9 92Z" fill="{sk}"/><path d="M-11 0 L-3 0 L-4 92 L-9 92Z" fill="{sk2}" opacity=".5"/>{pn}<path d="M-11 88 L10 88 Q26 94 26 104 Q26 108 18 108 L-10 108 Q-14 100 -11 88Z" fill="{sk}"/><path d="M14 104 l0 -5 M20 104 l0 -4" stroke="{sk2}" stroke-width="2.4" stroke-linecap="round"/>'
    leg2 = leg if face == "side" else leg.replace("M-11 88 L10 88 Q26 94 26 104 Q26 108 18 108 L-10 108 Q-14 100 -11 88Z", "M-10 86 L10 86 Q18 98 14 107 Q0 111 -14 107 Q-18 98 -10 86Z").replace("M14 104 l0 -5 M20 104 l0 -4", "M-5 108 l0 -6 M0 109 l0 -7 M5 108 l0 -6")
    g += limb(f"{i}-lL", -17 if face != "side" else -8, -108, leg2) + limb(f"{i}-lR", 17 if face != "side" else 8, -108, leg2)
    if face == "side": b = "M-24 -212 Q4 -226 28 -210 C38 -170 42 -120 44 -78 Q4 -66 -40 -78 C-36 -120 -32 -170 -24 -212Z"; xs = (-22, -4, 14, 32); m = .0
    else: b = "M-36 -212 Q0 -228 36 -212 C44 -170 50 -124 56 -78 Q0 -64 -56 -78 C-50 -124 -44 -170 -36 -212Z"; xs = (-38, -19, 0, 19, 38); m = .2
    if n: b = b.replace("-78", "-98").replace("-64", "-88").replace("-66", "-88")
    g += f'<g id="{i}-body"><path d="{b}" fill="{tu}"/>'
    if not n: g += (f'<path d="M-48 -142 Q0 -132 48 -142 L58 -72 Q0 -58 -58 -72Z" fill="{t2}"/>' if m else f'<path d="M-35 -142 Q2 -132 41 -142 L47 -72 Q2 -60 -43 -72Z" fill="{t2}"/>') + "".join(f'<path d="M{q * .98:.0f} -136 L{q * 1.14:.0f} -70" stroke="{t3 if k % 2 else "#f3dfb2"}" stroke-width="{6 if k % 2 else 4.5}"/>' for k, q in enumerate(xs))
    else: g += f'<path d="M0 -208 L0 -96" stroke="{t2}" stroke-width="3"/><circle cy="-180" r="3" fill="{fj}"/><circle cy="-150" r="3" fill="{fj}"/>'
    g += (f'<path d="M{-42 if m else -29} -146 Q0 -138 {42 if m else 35} -146 L{44 if m else 37} -130 Q0 -122 {-44 if m else -31} -130Z" fill="{fj}"/>' + (f'<path d="M{-40 if m else -28} -139 Q0 -131 {40 if m else 34} -139" stroke="#ffd98a" stroke-width="3" fill="none" stroke-dasharray="6 6"/>' if not n else ""))
    g += f'<path d="M8 -222 C40 -200 36 -110 48 -76 L56 -78 C50 -124 44 -170 36 -212Z" fill="#000" opacity=".12"/>' if m else ""
    if not n and face != "back": g += "".join(f'<circle cx="{q:.0f}" cy="{-206 + 20 * (1 - (q / 26) ** 2):.0f}" r="4.4" fill="{"#ffcf3a" if k % 2 else "#c93f2c"}"/>' for k, q in enumerate([-24 + 6 * v for v in range(9)]) if m or q > 2)
    g += '</g>'; hd = lambda dx=0, dy=0: f'<g transform="translate({dx},{-270 + dy}) scale(1.12)"><g id="{i}-head">{CABN(i, p, face, ojo, boca, look, ly, quien)}</g></g>'
    if pose == "sopla":
        g += f'<g transform="translate(4,-206) rotate({-alfa}) translate(-4,206)"><g id="{i}-ar">' + _brazo(18, -196, 90, -160, 176, -236, sk2, mez(tu, "#000000", .14)) + hd(4) + CERB(64, -235, L, i=i) + _brazo(-8, -196, 40, -146, 106, -230, sk, tu) + '</g></g>'
    elif pose == "hombro":
        g += hd(2) + f'<g transform="translate(34,-168) rotate(-152)">{CERB(-70, 0, L, i=i)}</g>' + _brazo(-4, -196, 6, -128, 48, -160, sk, tu)
    else:
        arm = f'<path d="M-10 -4 Q0 -14 10 -4 L9 100 Q0 108 -9 100Z" fill="{sk}"/><path d="M-15 -6 Q0 -18 15 -6 L15 42 Q0 50 -15 42Z" fill="{tu}"/>' + ("" if n else f'<path d="M-15 36 Q0 44 15 36" stroke="{t2}" stroke-width="5" fill="none"/>') + f'<circle cy="104" r="12" fill="{sk}"/><path d="M-6 112 l0 6 M0 114 l0 7 M6 112 l0 6" stroke="{sk}" stroke-width="7" stroke-linecap="round"/>'
        if face == "side": g += limb(f"{i}-aL", 6, -198, arm.replace(tu, mez(tu, "#000000", .14))) + hd(4) + limb(f"{i}-aR", -4, -198, arm)
        elif pose == "vara": g += limb(f"{i}-aL", -36, -200, arm) + f'<g transform="translate(72,2) rotate(-90)">{CERB(0, 0, L, i=i)}</g><g transform="translate(36,-200) rotate(-19)"><g id="{i}-aR">{arm}</g></g>' + hd()      # de pie, con la cerbatana apoyada en el suelo
        else: g += limb(f"{i}-aL", -36, -200, arm) + limb(f"{i}-aR", 36, -200, arm) + hd()
    return g + '</g></g>'
def SOPLO(i, t, back=.32):
    """el soplo: la mejilla se infla, la cabeza se echa atrás y el tubo da un golpe hacia delante"""
    return (FT(f"#{i}-ck", {"scale": .5, "svgOrigin": "33 27"}, {"scale": 1.35, "duration": back, "ease": "power2.in"}, round(t - back, 3)) + TO(f"#{i}-ck", {"scale": .55, "svgOrigin": "33 27", "duration": .16, "ease": "power2.out"}, t)
            + FT(f"#{i}-tb", {"x": -7}, {"x": 9, "duration": .07, "ease": "power2.out", "immediateRender": False}, t) + TO(f"#{i}-tb", {"x": 0, "duration": .3, "ease": "power1.out"}, round(t + .08, 3)))
def AIRE(p, x, y, t, dir=1, ang=0, cls="ar", col="#ffffff", L=420):
    """el soplo que sale de la caña: tres rizos de aire. -> (svg, js)"""
    g = f'<g transform="translate({x},{y}) rotate({ang}) scale({dir},1)">' + "".join(f'<path class="{p}-{cls}" d="M0 {dy} C{L * .3:.0f} {dy * 2.4:.0f} {L * .55:.0f} {dy * 1.4:.0f} {L * .8:.0f} {dy * 3:.0f} q{L * .12:.0f} {dy * .9 + (14 if dy >= 0 else -14):.0f} {L * .02:.0f} {dy * 1.2 + (24 if dy >= 0 else -24):.0f}" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round" opacity=".85"/>' for dy, w in ((-13, 6), (0, 9), (13, 6))) + '</g>'
    return g, FT(f".{p}-{cls}", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": .2, "ease": "power1.out", "stagger": .03}, t) + TO(f".{p}-{cls}", {"strokeDashoffset": -1.1, "opacity": 0, "duration": .32, "ease": "power1.in", "stagger": .03}, round(t + .26, 3))

# ---------------------------------------------------------------- Iwia (gigante de corteza y musgo: un ogro del monte, no una persona)
IWK, IWK2, IWL, IWM, IWM2 = "#6b5b48", "#4a3d32", "#8f7a5e", "#4e7a3c", "#86b354"
def SHIGRA(x, y, s=1.0, plumas=0, i=None):
    """bolsa tejida de fibra; plumas = cuántas plumas de color asoman"""
    ks = ("tangara", "guacamayo", "jilguero", "loro", "gallito", "tucan"); g = f'<g transform="translate({x},{y}) scale({s})"' + (f' id="{i}"' if i else "") + '>'
    g += "".join(pluma_c(-62 + 124 * (k + .5) / max(1, plumas), -66 - (k * 37) % 26, .62, -34 + 68 * (k + .5) / max(1, plumas), ks[k % 6]) for k in range(plumas))
    g += '<path d="M-86 -48 C-104 40 -84 122 0 126 C84 122 104 40 86 -48 Q0 -28 -86 -48Z" fill="#b98a4e"/>' + "".join(f'<path d="M{-92 + abs(q - 1) * 3} {-20 + q * 38} Q0 {2 + q * 38} {92 - abs(q - 1) * 3} {-20 + q * 38}" stroke="{c}" stroke-width="13" fill="none"/>' for q, c in enumerate(("#a43a2a", "#f0dcae", "#4a2c1c", "#a43a2a"))) + '<path d="M-86 -48 Q0 -28 86 -48 Q0 -66 -86 -48Z" fill="#3a2214"/><path d="M-86 -48 Q0 -28 86 -48" stroke="#e8c88a" stroke-width="7" fill="none"/>'
    return g + '</g>'
def _cabiw(i, ojo="hambre", boca="cerrada"):
    """cabeza de Iwia centrada en (0,0): ≈ 330 de ancho. ids {i}-jw (mandíbula, baja con y), {i}-oj (ojos)"""
    g = '<path d="M-150 -30 C-190 60 -190 190 -160 290 Q-130 250 -122 300 Q-96 240 -80 280 L-70 60Z M150 -30 C190 60 190 190 160 290 Q130 250 122 300 Q96 240 80 280 L70 60Z" fill="#2c3a24"/><path d="M-160 40 Q-176 150 -150 250 M160 40 Q176 150 150 250 M-124 70 Q-134 160 -114 240 M124 70 Q134 160 114 240" stroke="#5e8044" stroke-width="7" fill="none" stroke-linecap="round" opacity=".7"/>'
    g += f'<g id="{i}-jw"><path d="M-128 34 C-136 110 -78 158 0 158 C78 158 136 110 128 34Z" fill="{IWK2}"/><path d="M-112 60 C-108 116 -62 140 0 140 C62 140 108 116 112 60Z" fill="{IWK}"/>' + ("".join(f'<path d="M{q - 15} 66 L{q - 11} 34 Q{q} 24 {q + 11} 34 L{q + 15} 66Z" fill="#e8dcb8"/>' for q in (-70, -34, 34, 70)) if boca != "cerrada" else "") + '</g>'
    if boca != "cerrada": g += '<path d="M-112 26 Q0 0 112 26 L104 84 Q0 112 -104 84Z" fill="#1c0c0a"/><path d="M-60 78 Q0 54 60 78 Q30 98 0 98 Q-30 98 -60 78Z" fill="#8a3a34"/>'
    g += f'<path d="M-140 10 C-156 -90 -96 -140 0 -140 C96 -140 156 -90 140 10 C132 44 70 34 0 34 C-70 34 -132 44 -140 10Z" fill="{IWK}"/><path d="M-120 -40 C-104 -108 -50 -124 0 -124" stroke="{IWL}" stroke-width="14" fill="none" stroke-linecap="round" opacity=".6"/>'
    if boca != "cerrada": g += "".join(f'<path d="M{q - 17} 26 L{q - 12} 58 Q{q} 70 {q + 12} 58 L{q + 17} 26Z" fill="#f4e8c4"/>' for q in (-84, -50, -17, 17, 50, 84))
    else: g += '<path d="M-98 48 Q0 74 98 48" stroke="#2a1c14" stroke-width="11" fill="none" stroke-linecap="round"/>' + "".join(f'<path d="M{q - 13} 52 L{q - 8} 30 Q{q} 22 {q + 8} 30 L{q + 13} 54Z" fill="#f4e8c4"/>' for q in (-64, 64))
    g += f'<path d="M-46 14 C-50 -22 -20 -44 0 -44 C20 -44 50 -22 46 14 Q0 34 -46 14Z" fill="{IWL}"/><ellipse cx="-20" cy="10" rx="10" ry="7" fill="#2a1c14"/><ellipse cx="20" cy="10" rx="10" ry="7" fill="#2a1c14"/>'
    ey = {"hambre": (17, 0), "furia": (15, 0), "dormido": (0, 0)}[ojo]; g += f'<g id="{i}-oj">' + ("".join(f'<circle cx="{q * 72}" cy="-38" r="27" fill="#241a14"/><circle cx="{q * 72}" cy="-36" r="{ey[0] + 3}" fill="#ffb52e"/><circle cx="{q * 70}" cy="-34" r="8" fill="#1a0c06"/><circle cx="{q * 70 + 5}" cy="-40" r="4" fill="#fff4c8"/>' for q in (-1, 1))) + '</g>'
    g += f'<path d="M-122 {-58 if ojo == "furia" else -72} Q-76 {-86 if ojo != "furia" else -70} -30 {-60 if ojo != "furia" else -40} M122 {-58 if ojo == "furia" else -72} Q76 {-86 if ojo != "furia" else -70} 30 {-60 if ojo != "furia" else -40}" stroke="#2c3a24" stroke-width="22" fill="none" stroke-linecap="round"/>'
    g += "".join(f'<circle cx="{x}" cy="{y}" r="{r_}" fill="{c}"/>' for x, y, r_, c in ((-96, -116, 34, IWM), (-54, -138, 38, IWM), (0, -146, 40, IWM), (54, -138, 38, IWM), (96, -116, 34, IWM), (-74, -138, 24, IWM2), (-22, -156, 26, IWM2), (34, -156, 24, IWM2), (82, -134, 20, IWM2))) + '<path d="M56 -168 q-4 -30 2 -44" stroke="#f0e0c0" stroke-width="10" fill="none" stroke-linecap="round"/><path d="M32 -206 Q58 -240 86 -206 Q58 -196 32 -206Z" fill="#d8503a"/><circle cx="50" cy="-214" r="4" fill="#fff4dc"/><circle cx="66" cy="-212" r="3.4" fill="#fff4dc"/>'
    return g
def IWIA(i, p, x=0, y=0, s=1.0, flip=1, face="front", ojo="hambre", boca="cerrada", plumas=5, tint=None, bolsa=True, brazos=(8, -8), sombra=True):
    """Iwia de pie: ≈ 960 px de alto y 700 de ancho a s=1. ids {i}-pos > {i} > {i}-bl (panza, respira), {i}-aL/-aR (hombros en ±236, −640), {i}-head, {i}-jw, {i}-oj, {i}-sh (bolsa). brazos = ángulos iniciales"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip:.3f},{s:.3f})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    if sombra: g += '<ellipse cy="4" rx="310" ry="34" fill="#000" opacity=".32"/>'
    for q in (-1, 1): g += f'<g transform="translate({q * 118},0) scale({q},1)"><path d="M-78 -250 C-84 -150 -76 -80 -70 -40 L-86 -10 Q-88 6 -60 6 L96 6 Q112 2 100 -24 L72 -50 C80 -110 84 -180 80 -250Z" fill="{IWK2 if q > 0 else IWK}"/><path d="M-56 4 q0 -26 20 -26 q16 0 18 22 q4 -24 22 -24 q18 0 20 22 q4 -20 20 -20 q18 2 18 26" stroke="#2a2018" stroke-width="6" fill="none" opacity=".5"/><path d="M-60 -200 Q-66 -120 -56 -60" stroke="{IWL}" stroke-width="12" fill="none" opacity=".4" stroke-linecap="round"/></g>'
    g += '<path d="M-226 -330 C-240 -250 -226 -190 -214 -150 q22 26 44 0 q22 26 44 0 q22 26 42 0 q22 26 44 0 q22 26 42 0 q22 26 44 0 q22 26 44 0 q22 26 42 0 q22 26 44 0 q22 26 44 0 C226 -190 240 -250 226 -330Z" fill="#7a4a2c"/><path d="M-196 -320 L-190 -160 M-130 -300 L-126 -150 M-64 -290 L-62 -146 M0 -288 L0 -146 M64 -290 L62 -146 M130 -300 L126 -150 M196 -320 L190 -160" stroke="#4a2a18" stroke-width="12" opacity=".7"/>'
    arm = lambda q: f'<path d="M-58 -10 C-66 90 -60 190 -66 290 Q-70 380 0 392 Q70 380 60 290 C62 190 74 90 62 -10 Q0 -60 -58 -10Z" fill="{IWK if q < 0 else IWK2}"/><path d="M-40 20 Q-46 140 -44 270" stroke="{IWL}" stroke-width="14" fill="none" opacity=".45" stroke-linecap="round"/><path d="M-52 330 Q-66 400 -44 424 M-18 372 L-16 436 M18 372 L20 436 M50 340 Q62 400 46 424" stroke="{IWK if q < 0 else IWK2}" stroke-width="36" stroke-linecap="round" fill="none"/><path d="M-32 380 l2 40 M2 384 l1 44 M34 380 l0 40" stroke="#2a2018" stroke-width="5" opacity=".5"/>'
    if face == "back": g += f'<g id="{i}-head"><g transform="translate(0,-790)"><path d="M-140 10 C-156 -90 -96 -140 0 -140 C96 -140 156 -90 140 10 C150 120 160 220 140 290 Q100 250 80 290 Q40 250 0 294 Q-40 250 -80 290 Q-100 250 -140 290 C-160 220 -150 120 -140 10Z" fill="#2c3a24"/></g></g>'
    g += f'<g id="{i}-bl"><path d="M-190 -690 C-290 -640 -300 -500 -286 -420 C-276 -320 -160 -262 0 -262 C160 -262 276 -320 286 -420 C300 -500 290 -640 190 -690 Q0 -740 -190 -690Z" fill="{IWK}"/>' + (f'<path d="M-150 -590 C-230 -540 -240 -360 -120 -306 Q0 -274 120 -306 C240 -360 230 -540 150 -590 Q0 -640 -150 -590Z" fill="{IWL}" opacity=".75"/><circle cy="-390" r="13" fill="{IWK2}"/><path d="M-90 -560 Q-140 -500 -146 -430" stroke="#c4aa84" stroke-width="13" fill="none" opacity=".5" stroke-linecap="round"/><path d="M-110 -660 Q0 -600 110 -660" stroke="{IWK2}" stroke-width="10" fill="none" opacity=".6" stroke-linecap="round"/>' if face != "back" else f'<path d="M0 -690 L0 -330" stroke="{IWK2}" stroke-width="12" opacity=".6"/>') + '</g>'
    if bolsa and face != "back": g += f'<path d="M150 -690 C60 -560 -80 -420 -206 -330" stroke="#a43a2a" stroke-width="22" fill="none"/><path d="M150 -690 C60 -560 -80 -420 -206 -330" stroke="#f0dcae" stroke-width="6" fill="none" stroke-dasharray="16 14"/>'
    for q, nm, a in ((-1, "aL", brazos[0]), (1, "aR", brazos[1])): g += f'<g transform="translate({q * 240},-634) rotate({a})"><g id="{i}-{nm}">{arm(q)}</g></g>'
    g += "".join(f'<circle cx="{q * x}" cy="{y}" r="{r_}" fill="{c}"/>' for q in (-1, 1) for x, y, r_, c in ((196, -690, 46, IWM), (246, -676, 48, IWM), (288, -636, 36, IWM), (222, -712, 30, IWM2), (268, -694, 24, IWM2)))
    if bolsa and face != "back": g += f'<g id="{i}-sh">{SHIGRA(-226, -270, 1.15, plumas)}</g>'
    if face != "back": g += f'<g transform="translate(0,-776)"><g id="{i}-head">{_cabiw(i, ojo, boca)}</g></g>'
    return g + '</g></g>'
def IWJS(i, d, per=1.15, head=2.5):
    """Iwia respira y balancea la cabeza"""
    n = max(1, int(d / per)); return FT(f"#{i}-bl", {"scale": 1, "svgOrigin": "0 -300"}, {"scale": 1.03, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": n}, 0) + (FT(f"#{i}-head", {"rotation": -head, "svgOrigin": "0 100"}, {"rotation": head, "duration": per * 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": n}, 0) if head else "")
def JEA(p, x, y, s=1.0, pal="sv_alba", luz=True, humo=True, cls="je"):
    """casa shuar: planta ovalada, paredes de chonta y techo alto de palma. ≈ 520 px de ancho a s=1. humo: .{p}-hu"""
    a, b, c = ("#c79a58", "#94683a", "#e8c684") if pal != "sv_noche" else ("#4a5a70", "#2c3c52", "#7a8ca4")
    g = f'<g transform="translate({x},{y}) scale({s})"><g class="{p}-{cls}"><ellipse cy="4" rx="280" ry="26" fill="#000" opacity=".25"/><path d="M-196 -120 Q0 -96 196 -120 L190 0 Q0 26 -190 0Z" fill="{mez(b, "#2a1a10", .45)}"/>' + "".join(f'<path d="M{q} {-112 + abs(q) * -.02:.0f} L{q * .98:.0f} {16 - abs(q) * .08:.0f}" stroke="{b}" stroke-width="12"/>' for q in range(-182, 190, 21))
    g += '<path d="M-40 -106 L40 -106 L38 18 L-38 18Z" fill="#1a0e08"/>' + ('<path d="M-32 -96 L32 -96 L30 16 L-30 16Z" fill="#ffb04a" opacity=".8"/>' if luz else "")
    g += f'<path d="M-268 -96 C-210 -190 -150 -300 -92 -330 Q0 -350 92 -330 C150 -300 210 -190 268 -96 q-26 22 -52 0 q-26 24 -54 2 q-26 24 -54 2 q-26 24 -54 0 q-26 24 -54 0 q-26 24 -54 0 q-26 24 -54 -2 q-26 22 -54 -2 q-26 22 -54 0Z" fill="{a}"/><path d="M92 -330 C150 -300 210 -190 268 -96 q-26 22 -52 0 q-26 24 -54 2 q-22 20 -44 8 C110 -180 80 -270 40 -338Z" fill="{b}" opacity=".6"/>' + '<path d="' + " ".join(f"M{q * .36:.0f} -330 Q{q * .8:.0f} -210 {q} -100" for q in range(-236, 240, 34)) + f'" stroke="{b}" stroke-width="5" fill="none" opacity=".6"/><path d="M-206 -178 Q0 -132 206 -178 M-150 -258 Q0 -222 150 -258" stroke="{c}" stroke-width="5" fill="none" opacity=".55"/><path d="M-100 -330 Q0 -360 100 -330 Q0 -318 -100 -330Z" fill="{c}"/>'
    if humo: g += "".join(f'<circle class="{p}-hu" cx="{(q % 3 - 1) * 16}" cy="{-350 - q * 34}" r="{20 + q * 7}" fill="#ffffff" opacity="{.34 - q * .05:.2f}"/>' for q in range(5))
    return g + '</g></g>'
def LAGR(p, x, y, s=1.0, cls="lg"): return f'<g transform="translate({x},{y}) scale({s})"><g class="{p}-{cls}"><path d="M0 -16 C8 -2 11 4 11 10 A11 11 0 0 1 -11 10 C-11 4 -8 -2 0 -16Z" fill="#a8e4ff"/><path d="M-5 8 A6 6 0 0 0 0 15" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/></g></g>'

# ---------------------------------------------------------------- minihistoria: el viejo, su casa, la calle y el árbol
def RESORT(x, y, s=1.0, rot=0, i=None, tira=0, vieja=False):
    """resortera: horqueta con ligas y badana. (x,y) = empuñadura; tira = cuánto se estira hacia abajo. ≈ 260 px de alto a s=1"""
    m, l = ("#8a5a34", "#c08a54") if not vieja else ("#7a6450", "#a8927a"); ty = -150 + tira
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"' + (f' id="{i}"' if i else "") + f'><path d="M0 60 L0 -70 M0 -66 C-8 -110 -64 -120 -72 -190 M0 -66 C8 -110 64 -120 72 -190" stroke="{m}" stroke-width="26" fill="none" stroke-linecap="round"/><path d="M-7 50 L-7 -66 M-12 -84 C-26 -114 -72 -128 -79 -186" stroke="{l}" stroke-width="6" fill="none" stroke-linecap="round" opacity=".8"/>'
    return g + f'<path d="M-72 -184 L-16 {ty} M72 -184 L16 {ty}" stroke="#7a2e2a" stroke-width="9" stroke-linecap="round"/><path d="M-22 {ty - 10} Q0 {ty + 10} 22 {ty - 10} L18 {ty + 14} Q0 {ty + 24} -18 {ty + 14}Z" fill="#4a3020"/><path d="M-84 -178 l24 -6 M60 -184 l24 6" stroke="#e8c88a" stroke-width="8" stroke-linecap="round"/></g>'
def VIEJO(i, p, x=0, y=0, s=1.0, flip=1, face="side", ojo="calm", boca=None, look=0, ly=0, tint=None, brazos=True):
    """el viejo de la ventana, de medio cuerpo (≈ 330 px de alto a s=1; (x,y) = borde de abajo). ids {i}, {i}-head, {i}-eyes, {i}-mouth"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip:.3f},{s:.3f})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    if face == "side": g += '<path d="M-78 0 C-84 -90 -72 -170 -30 -196 Q0 -208 34 -194 C62 -170 70 -90 72 0Z" fill="#5f86a8"/><path d="M-78 0 C-84 -90 -72 -170 -30 -196 C-44 -140 -44 -70 -34 0Z" fill="#3f6280"/><path d="M-4 -198 Q22 -184 36 -194 L30 -168 L8 -172Z" fill="#e8e2d0"/>'
    else: g += '<path d="M-104 0 C-108 -90 -96 -166 -52 -192 Q0 -212 52 -192 C96 -166 108 -90 104 0Z" fill="#5f86a8"/><path d="M52 -192 C96 -166 108 -90 104 0 L56 0 C64 -80 66 -150 40 -196Z" fill="#3f6280"/><path d="M-26 -200 L0 -172 L26 -200 L30 -178 L0 -146 L-30 -178Z" fill="#e8e2d0"/><path d="M0 -150 L0 0" stroke="#3f6280" stroke-width="4"/><circle cy="-116" r="4.5" fill="#e8e2d0"/><circle cy="-70" r="4.5" fill="#e8e2d0"/>'
    g += f'<g transform="translate({6 if face == "side" else 0},-248) scale(1.12)"><g id="{i}-head">{CABN(i, p, face, ojo, boca, look, ly, "viejo")}</g></g>'
    if brazos: g += (_brazo(-6, -160, -30, -40, 66, -22, "#c08a60", "#6f97b8", 30) if face == "side" else _brazo(-76, -150, -128, -50, -44, -14, "#c08a60", "#6f97b8", 30) + _brazo(76, -150, 128, -50, 44, -14, "#c08a60", "#54789a", 30))
    return g + '</g></g>'
def ARBOLV(p, x, y, s=1.0, hojas=1, cols=("#4f7a34", "#86b04a"), tr=("#5a3e2a", "#8a6440"), cls="av"):
    """el árbol frente a la ventana (≈ 900 px de alto a s=1). hojas: 0 = pelado, 1 = con hojas (.{p}-{cls}h). (x,y) = base. Rama libre en (x−150·s, y−560·s)"""
    a, b = tr; g = f'<g transform="translate({x},{y}) scale({s})"><g class="{p}-{cls}"><ellipse cy="6" rx="150" ry="18" fill="#000" opacity=".22"/>'
    g += f'<path d="M-46 0 C-30 -120 -34 -240 -26 -330 L26 -330 C30 -240 34 -120 56 0 Q0 14 -46 0Z" fill="{a}"/><path d="M-30 -20 C-20 -140 -22 -240 -14 -320" stroke="{b}" stroke-width="10" fill="none" stroke-linecap="round" opacity=".7"/>'
    g += f'<path d="M0 -310 C-20 -420 -90 -470 -210 -550 M-6 -330 C-10 -470 -40 -560 -70 -700 M8 -320 C20 -450 100 -500 200 -590 M4 -340 C30 -500 60 -600 70 -740 M-110 -482 C-150 -480 -200 -470 -250 -440 M120 -500 C160 -490 210 -470 250 -430 M-46 -590 C-90 -640 -130 -660 -170 -690 M52 -610 C90 -660 130 -690 160 -720" stroke="{a}" stroke-width="26" fill="none" stroke-linecap="round"/><path d="M-250 -440 l-40 14 M250 -430 l36 18 M-210 -550 l-40 -18 M200 -590 l40 -20 M-70 -700 l-16 -44 M70 -740 l12 -40 M-170 -690 l-34 -20 M160 -720 l30 -24" stroke="{a}" stroke-width="12" stroke-linecap="round"/>'
    if hojas: g += f'<g class="{p}-{cls}h">' + "".join(copaj(cx, cy, w, h_, mez(cols[0], cols[1], q), mez(cols[1], "#ffffff", .15), 70 + k, 8) for k, (cx, cy, w, h_, q) in enumerate(((-230, -470, 260, 170, 0), (240, -460, 260, 170, 0), (0, -560, 380, 240, .12), (-190, -620, 290, 200, .2), (190, -650, 300, 200, .2), (0, -730, 360, 220, .32)))) + '</g>'
    return g + '</g></g>'
def CASITA(p, x, y, s=1.0, wall="#e2b46a", roof="#8a4a34", v=0, luz=False, cls="cs"):
    """casa de madera del pueblo (≈ 300 px de ancho), sobre pilotes bajos y con techo de zinc"""
    d = mez(wall, "#3a2214", .35); g = f'<g transform="translate({x},{y}) scale({s})"><g class="{p}-{cls}"><path d="M-130 -26 l0 28 M-44 -26 l0 28 M44 -26 l0 28 M130 -26 l0 28" stroke="#4a3020" stroke-width="13"/><rect x="-146" y="-220" width="292" height="196" fill="{wall}"/>' + "".join(f'<path d="M-146 {-196 + k * 24} l292 0" stroke="{d}" stroke-width="3" opacity=".5"/>' for k in range(8))
    g += f'<path d="M-176 -212 L-120 -306 L120 -306 L176 -212Z" fill="{roof}"/><path d="' + " ".join(f"M{q * .7:.0f} -304 L{q} -214" for q in range(-150, 160, 30)) + f'" stroke="#000" stroke-width="4" opacity=".18"/><rect x="{-104 if v % 2 else 34}" y="-150" width="66" height="126" fill="#5a3420"/><rect x="{20 if v % 2 else -112}" y="-160" width="96" height="78" fill="{"#ffe08a" if luz else "#4a5a5c"}"/><path d="M{68 if v % 2 else -64} -160 l0 78 M{20 if v % 2 else -112} -121 l96 0" stroke="{d}" stroke-width="7"/><rect x="{14 if v % 2 else -118}" y="-166" width="108" height="90" fill="none" stroke="{d}" stroke-width="9"/>'
    return g + '</g></g>'

# ---------------------------------------------------------------- color que se apaga y canto sincronizado con el audio
def GEMELO(p, svg, **kw):
    """copia sin color con ids propios (…_q) y las mismas clases: se mueve igual que la original y queda debajo"""
    g = GRIS(svg, **kw); return re.sub(rf'url\(#({p}[^)]*)\)', r'url(#\1_q)', re.sub(rf'id="({p}[^"]*)"', r'id="\1_q"', g))
def DOSCAPAS(p, svg, **kw):
    """fondo con y sin color: apágalo (o enciéndelo) animando la opacidad de #{p}-clr"""
    return f'{GEMELO(p, svg, **kw)}<g id="{p}-clr">{svg}</g>'
def COLOR(p, t, a, b, dur=.5, ease="power1.inOut"): return FT(f"#{p}-clr", {"opacity": a}, {"opacity": b, "duration": dur, "ease": ease}, round(t, 3))
_CANTOS = []      # (segundo absoluto, ave, volumen, panorama): build.py se lo pasa a audio.py, así cada pico que se abre suena
def TRINO(p, i, k, t, nt=None, g=1.0, x=540, hold=.6, out=True):
    """canta una vez: pico, cabeza, notas dibujadas (nt = clase de notasv) y sonido"""
    _CANTOS.append((round(ST[p] + t, 3), k, g, round((x - 540) / 700, 2))); return CANTA(i, k, t) + (CANTAV(p, k, t, nt, hold, out=out) if nt else "")
def MUDA(i, t, dur=.16):
    """el ave i se queda sin color: aparece su copia gris ({i}q) encima y ella se apaga"""
    return FT(f"#{i}q", {"opacity": 0}, {"opacity": 1, "duration": dur, "ease": "none"}, round(t, 3))
def AVEQ(i, k, x, y, s=1.0, flip=1, ojo2="cerr"):
    """ave + su copia gris encima (nace invisible)"""
    return AVE(i, k, x, y, s, flip) + f'<g id="{i}q" opacity="0">{AVE(i + "z", k, x, y, s, flip, gris=True, ojo=ojo2)}</g>'
def TIP(x, y, s, alfa, flip=1, L=520):
    """punto donde termina la cerbatana de ETSA(pose="sopla")"""
    a = math.radians(alfa); u, v = 60 + L, -29; return x + flip * s * (4 + u * math.cos(a) + v * math.sin(a)), y + s * (-206 - u * math.sin(a) + v * math.cos(a))
def CAEPL(sel, t, dur, y0, y1, amp=60, rot=50, n=3, fin=True):
    """una pluma que baja meciéndose"""
    js = FT(sel, {"y": y0, "opacity": 0}, {"y": y1, "duration": dur, "ease": "sine.in"}, round(t, 3)) + TO(sel, {"opacity": 1, "duration": .15}, round(t, 3)); q = dur / n
    return js + FT(sel, {"x": -amp, "rotation": -rot}, {"x": amp, "rotation": rot, "duration": q, "ease": "sine.inOut", "yoyo": True, "repeat": n - 1}, round(t, 3))
def MONOC(svg, c1="#fff3b8", c0="#e89a2a"):
    """toda la figura en un solo tono (de c0 en lo oscuro a c1 en lo claro): para recuerdos y siluetas de luz"""
    def g(m): r, gg, b = _hx(m.group(0)); return mez(c0, c1, min(1, .15 + 1.05 * (.3 * r + .59 * gg + .11 * b)))
    return re.sub(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?=[\"; )])", g, svg)
def MONTON(n=30, y=1800, w=1000, h=120, seed=4, gris=False, s=(.9, 1.3), x0=540, cls=None, ks=("tangara", "guacamayo", "jilguero", "loro", "gallito", "tucan")):
    """montón de plumas en el suelo"""
    r = R(seed); L = []
    for k in range(n): f = (k + .5) / n; L.append((r.uniform(-w / 2, w / 2), ks[k % len(ks)], r.uniform(*s), r.randint(-110, 110), r.uniform(0, 1)))
    return "".join(pluma_c(round(x0 + a), round(y - h * (1 - (2 * a / w) ** 2) * u), round(z, 2), q, k, cls, gris=gris) for a, k, z, q, u in sorted(L, key=lambda v: -v[4]))
def MANOP(i, x, y, s=1.0, flip=1, sk=PIEL, sk2=PIEL2, tela=TUN, vieja=False):
    """mano abierta de lado, palma hacia arriba, con el brazo que entra por abajo a la derecha (≈ 420 px de ancho a s=1; (x,y) = centro de la palma). Devuelve (detrás, delante): lo que sostiene va en medio"""
    T_ = lambda q: f'<g transform="translate({x},{y}) scale({s * flip:.3f},{s:.3f})">{q}</g>'; hi = mez(sk, "#ffffff", .16)
    det = f'<path d="M60 20 C0 24 -70 24 -120 -4 C-150 -26 -176 -62 -190 -84 C-200 -104 -170 -114 -158 -94 C-140 -62 -120 -40 -84 -26 C-30 -10 40 -10 90 -14Z" fill="{sk2}"/>'
    f = f'<path d="M196 96 L640 330 L520 560 L150 176Z" fill="{sk}"/><path d="M196 96 L640 330 L616 376 L186 138Z" fill="{hi}" opacity=".6"/><path d="M330 150 L720 350 L560 640 L236 280 Q262 200 330 150Z" fill="{tela}"/><path d="M330 150 Q262 200 236 280" stroke="{TUN2 if tela == TUN else mez(tela, "#000000", .3)}" stroke-width="16" fill="none"/>'
    f += f'<path d="M214 100 C150 40 90 14 20 16 C-50 18 -110 6 -152 -26 C-178 -48 -204 -84 -220 -76 C-242 -64 -222 -14 -190 24 C-150 74 -70 116 20 130 C80 140 120 156 156 184Z" fill="{sk}"/><path d="M-196 -62 C-170 -20 -120 26 -40 38 C30 48 100 40 160 76 C100 14 60 16 20 16 C-50 18 -110 6 -152 -26 C-172 -44 -190 -66 -204 -74Z" fill="{hi}"/>'
    f += f'<path d="M-196 6 C-176 -2 -166 -12 -160 -28 M-158 46 C-140 36 -128 22 -122 2 M-112 78 C-96 66 -86 50 -82 30" stroke="{sk2}" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M176 112 C120 92 84 50 66 -4 C56 -40 92 -56 108 -24 C124 12 160 34 200 60Z" fill="{sk}"/><path d="M70 -12 C66 -34 92 -46 104 -20 C96 -16 82 -10 72 -2Z" fill="{hi}"/><path d="M166 104 C124 84 98 50 84 10" stroke="{sk2}" stroke-width="5" fill="none" opacity=".7"/>'
    if vieja: f += f'<path d="M40 96 q40 -4 70 16 M20 74 q40 -2 64 10 M-60 70 q30 12 60 10 M230 160 q20 -20 44 -16 M210 190 q26 -24 56 -14" stroke="{sk2}" stroke-width="5" fill="none" stroke-linecap="round" opacity=".8"/>'
    return T_(det), f'<g transform="translate({x},{y}) scale({s * flip:.3f},{s:.3f})"><g id="{i}">{f}</g></g>'
CAMV, PIELV, PIELV2 = "#5f86ab", "#bd8860", "#99683f"
_SILBOS = []      # (segundo absoluto, ave a la que imita, volumen): lo que silba el viejo
def SILBA(p, k, t, nt, g=1.0, hold=.6, out=True): _SILBOS.append((round(ST[p] + t, 3), k, g)); return CANTAV(p, k, t, nt, hold, out=out)
def LUZAVE(i, p, k, x, y, s=1.0, flip=1, cls="lu"):
    """el recuerdo de un ave: silueta de luz (clase .{p}-{cls})"""
    return f'<g class="{p}-{cls}" opacity="0">{glowc(p, x, round(y - 110 * s), round(210 * s), CV[k], .5, "u" + i[-2:], "lug")}{MONOC(AVE(i, k, x, y, s, flip), "#fffbe6", mez(CV[k], "#ffd98a", .35))}</g>'
def PUEBLO(p, pal="sv_mini", arbol=(850, 1690, .95), hojas=1, casas=((190, 1690, 1.35, 0), (560, 1660, 1.0, 1)), sol=(250, 600, 74)):
    """la calle del pueblo junto a la selva: copas al fondo, casas de madera, el árbol y la calle de tierra"""
    w = (("#e2b46a", "#8a4a34"), ("#8fb8a0", "#6a4a3a"), ("#d98a6a", "#7a5a48"), ("#e8d4a0", "#8a4a34"))
    g = defs(p, pal) + sky(p) + DOSEL(p, pal, 1060, 4, sol, layers=(0, 1, 2), step=150); cs = mez(SV[pal]["cp"][3][0], "#8a5a34", .55)
    g += f'<path d="M-60 1610 Q540 1570 1140 1610 L1140 1980 L-60 1980Z" fill="{mez(cs, "#3a2a14", .25)}"/><path d="M-60 1730 Q540 1690 1140 1730 L1140 1980 L-60 1980Z" fill="{mez(cs, "#ffe0a0", .22)}"/><path d="M60 1800 h120 M330 1850 h160 M640 1790 h110 M820 1870 h150" stroke="{mez(cs, "#3a2a14", .2)}" stroke-width="9" stroke-linecap="round" opacity=".5"/>'
    return g + "".join(CASITA(p, x, y, z, *w[q], v=k % 2, luz=False, cls=f"cs{k}") for k, (x, y, z, q) in enumerate(casas)) + (ARBOLV(p, *arbol, hojas=hojas) if arbol else "")
def FUERA(p, pal="sv_mini", viejo="", detras=""):
    """la casa del viejo por fuera: pared de tablas, alero y ventana abierta con él adentro (hueco x 290–790, y 1040–1640)"""
    g = defs(p, pal) + sky(p) + DOSEL(p, pal, 620, 8, (860, 480, 66), layers=(0, 1, 2), step=140) + detras + '<rect x="-60" y="850" width="1200" height="1130" fill="#c98f4e"/>' + "".join(f'<path d="M-60 {y} H1140" stroke="#9a6232" stroke-width="7" opacity=".7"/><path d="M-60 {y + 7} H1140" stroke="#e2b070" stroke-width="4" opacity=".6"/>' for y in range(930, 1980, 86))
    g += '<path d="M-80 700 L1160 700 L1160 868 L-80 868Z" fill="#7a3f2e"/>' + "".join(f'<path d="M{x} 700 V868" stroke="#5a2c20" stroke-width="9"/><path d="M{x + 14} 700 V868" stroke="#a05a40" stroke-width="6"/>' for x in range(-60, 1160, 62)) + '<path d="M-80 868 H1160" stroke="#4a241a" stroke-width="18"/><rect x="-60" y="876" width="1200" height="70" fill="#5a3018" opacity=".35"/>'
    g += f'<clipPath id="{p}-vc"><rect x="290" y="1040" width="500" height="600"/></clipPath><rect x="290" y="1040" width="500" height="600" fill="#3a2016"/><radialGradient id="{p}-vg"><stop offset="0" stop-color="#ffb45a" stop-opacity=".5"/><stop offset="1" stop-color="#ffb45a" stop-opacity="0"/></radialGradient><rect x="290" y="1040" width="500" height="600" fill="url(#{p}-vg)"/><g clip-path="url(#{p}-vc)">{viejo}</g>'
    hj = lambda x, q: f'<g transform="translate({x},1030) scale({q},1)"><path d="M0 0 L196 -34 L196 654 L0 620Z" fill="#4f8a86"/><path d="M0 0 L196 -34 M0 620 L196 654 M196 -34 V654" stroke="#2f5a58" stroke-width="12"/>' + "".join(f'<path d="M24 {40 + k * 66} L172 {22 + k * 71}" stroke="#7ab4ac" stroke-width="9" opacity=".8"/><path d="M24 {52 + k * 66} L172 {34 + k * 71}" stroke="#2f5a58" stroke-width="8" opacity=".7"/>' for k in range(9)) + '</g>'
    g += hj(270, -1) + hj(810, 1) + '<path d="M276 1026 H804 V1654 H276Z" fill="none" stroke="#6a3c20" stroke-width="30"/><rect x="236" y="1640" width="608" height="44" rx="8" fill="#8a5430"/><rect x="236" y="1640" width="608" height="14" rx="7" fill="#c08850"/>'
    return g + "".join(f'<g transform="translate({x},1640)"><path d="M-34 -46 H34 L26 0 H-26Z" fill="#b8553a"/>' + "".join(f'<path d="M0 -46 q{q * 14} -30 {q * 26} -{52 + abs(q) * -6}" stroke="#4a8a4a" stroke-width="7" fill="none"/><circle cx="{q * 26}" cy="-{98 + abs(q) * -6}" r="12" fill="{c}"/>' for q in (-1, 0, 1)) + '</g>' for x, c in ((372, "#ffd04a"), (716, "#f06a8a")))
def DENTRO(p, pal="sv_mini", fuera="", arbol=(700, 1640, 1.15), hojas=1, sol=(860, 640, 60)):
    """la ventana vista desde adentro del cuarto (hueco x 380–1000, y 470–1560) con el árbol al otro lado; el viejo se pone delante, a la izquierda"""
    g = defs(p, pal) + f'<clipPath id="{p}-dc"><rect x="380" y="470" width="620" height="1090"/></clipPath><g clip-path="url(#{p}-dc)">' + sky(p) + DOSEL(p, pal, 1080, 4, sol, layers=(0, 1, 2), step=150) + (ARBOLV(p, *arbol, hojas=hojas) if arbol else "") + fuera + '</g>'
    g += f'<path fill-rule="evenodd" d="M-60 -60 H1140 V1980 H-60Z M380 470 V1560 H1000 V470Z" fill="#5a3020"/>' + "".join(f'<path d="M{x} -60 V{470 if 380 < x < 1000 else 1980}" stroke="#40200f" stroke-width="7" opacity=".7"/><path d="M{x + 8} -60 V{470 if 380 < x < 1000 else 1980}" stroke="#7a4a30" stroke-width="4" opacity=".6"/>' for x in range(-10, 1140, 92)) + f'<rect x="350" y="1600" width="680" height="380" fill="#5a3020"/>'
    return g + '<path d="M366 456 H1014 V1574 H366Z" fill="none" stroke="#8a5430" stroke-width="34"/><path d="M382 472 H998 V1558 H382Z" fill="none" stroke="#c08850" stroke-width="6"/><rect x="326" y="1558" width="728" height="50" rx="8" fill="#9a6236"/><rect x="326" y="1558" width="728" height="14" rx="7" fill="#d09a5c"/>' + f'<linearGradient id="{p}-lp" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd98a" stop-opacity=".34"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></linearGradient><path class="{p}-lp" d="M380 1608 L1014 1608 L800 1980 L-60 1980 L-60 1880Z" fill="url(#{p}-lp)"/>'
def VIENTO(sel, d, a=.5, per=1.1): return FT(sel, {"rotation": -a, "transformOrigin": "50% 100%"}, {"rotation": a, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)      # copa que se mece
