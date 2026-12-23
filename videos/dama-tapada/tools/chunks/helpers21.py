# =========================================================== AYUDANTES · EP. 26 (La Dama Tapada, terror, segundo de Ecuador)
# Guayaquil antiguo (casas de madera con soportal y chazas, cerro Santa Ana, calle de tierra con charcos), la dama de velo y sombrilla (de espaldas, de lado, de frente y en primer plano),
# el perfume como cinta de color que cambia, nardos y violetas, la calavera limpia, la puerta del cementerio con el puesto de flores, el ciego y sus tres amigos (cinta roja, azul y amarilla).
TINT["muer"] = "0.62 0.08 0 0 0.0  0.05 0.74 0 0 0.02  0 0.06 0.66 0 0.02  0 0 0 1 0"      # luz enferma cuando el perfume cambia
PAL["g_noche"] = dict(sky=("#070a1e", "#1b1d4a", "#4d3f80"), ground="#12122c", tint="night")
PAL["g_muer"] = dict(sky=("#0a1012", "#22302f", "#5d7060"), ground="#101614", tint="muer")
PAL["g_amb"] = dict(sky=("#2a1420", "#8a3f2c", "#f0a24e"), ground="#2a1710", tint="amber")
PAL["g_alba"] = dict(sky=("#4c5a80", "#a99bb4", "#f2d6b4"), ground="#8a7c78", tint=None)
PAL["g_hoy"] = dict(sky=("#0a0a22", "#2b1c58", "#8a3f86"), ground="#14122a", tint="night")
VIO, VIO2, CRE = "#7d4fd6", "#c9a2ff", "#fff1d6"            # colores del perfume (violeta, lila, crema de nardo)
MUE, MUE2, MUE3 = "#4f6152", "#8fa38c", "#cfd8c2"           # el mismo perfume, muerto
VES, VES2, VESD, ENC = "#4b2a58", "#74488a", "#2c1836", "#dccbef"      # vestido de la dama (ciruela, luz, sombra) y encaje

# ---------------------------------------------------------------- flores
def nardo(x, y, s=1.0, rot=0, cls=None, wilt=False):
    """flor de nardo (seis pétalos crema, centro verde claro). ≈ 60 px a s=1. wilt: marchita"""
    a, b, c = ("#fff6e2", "#e8d6b8", "#cfe0a0") if not wilt else ("#a39a80", "#7c745c", "#6a6a4a")
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g' + (f' class="{cls}"' if cls else "") + '>'
    for k in range(6): g += f'<path d="M0 0 C-13 -9 -11 -27 0 -33 C11 -27 13 -9 0 0Z" fill="{a if k % 2 else b}" transform="rotate({k * 60}){" scale(.86,.72)" if wilt and k % 2 else ""}"/>'
    return g + f'<circle r="6.5" fill="{c}"/><circle cx="-1.5" cy="-1.5" r="2.6" fill="#fffbe8" opacity=".8"/></g></g>'
def violeta(x, y, s=1.0, rot=0, cls=None, wilt=False):
    """violeta: cuatro pétalos arriba y uno grande abajo, centro amarillo"""
    a, b, c = ("#8a5ae0", "#6a3cc0", "#ffd24a") if not wilt else ("#5c5260", "#463e4c", "#7a7050")
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g' + (f' class="{cls}"' if cls else "") + '>'
    for r_, q in ((-118, .9), (118, .9), (-48, 1), (48, 1)): g += f'<path d="M0 0 C-15 -7 -15 -25 0 -28 C15 -25 15 -7 0 0Z" fill="{a if q == 1 else b}" transform="rotate({r_}) scale({q})"/>'
    g += f'<path d="M0 0 C-19 6 -18 27 0 31 C18 27 19 6 0 0Z" fill="{a}"/><path d="M0 4 L0 21 M-5 5 L-8 17 M5 5 L8 17" stroke="#2a1450" stroke-width="1.8" stroke-linecap="round" opacity=".6"/>'
    return g + f'<circle r="5" fill="{c}"/></g></g>'
def vara_nardo(x, y, s=1.0, rot=0, h=190, wilt=False, cls=None):
    """vara de nardos: tallo con flores que suben y botones en la punta. (x,y) = base del tallo"""
    st = "#5a8a48" if not wilt else "#5c5e3c"; bend = 0 if not wilt else 46
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g' + (f' class="{cls}"' if cls else "") + f'><path d="M0 0 Q{-4 + bend * .1} {-h * .6} {bend} {-h + bend * .5}" stroke="{st}" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M-1 {-h * .2} q-26 -16 -34 -52 q30 8 35 40Z M1 {-h * .12} q26 -14 36 -48 q-32 6 -37 38Z" fill="{st}"/>'
    for k, (dx, f, z) in enumerate(((-15, .5, .84), (16, .56, .84), (-13, .69, .76), (14, .76, .7), (-6, .87, .6))): g += nardo(dx + bend * f * f, -h * f + bend * .3 * f, z, k * 23, wilt=wilt)
    return g + f'<ellipse cx="{4 + bend}" cy="{-h + bend * .5 - 2}" rx="6" ry="11" fill="{"#e6efc4" if not wilt else "#7c7a58"}"/></g></g>'
def ramito(x, y, s=1.0, rot=0, wilt=False, cls=None, tie="#e8d6b8"):
    """ramito de violetas con hojas de corazón y lazo. (x,y) = lazo; las flores quedan arriba"""
    lf = "#3f7a44" if not wilt else "#4a4e34"
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g' + (f' class="{cls}"' if cls else "") + '>'
    g += "".join(f'<path d="M0 0 L{a} 52" stroke="{lf}" stroke-width="6" stroke-linecap="round"/>' for a in (-18, -6, 6, 18))
    for a in (-78, -40, 0, 40, 78): g += f'<path d="M0 -10 C-34 -30 -34 -74 0 -92 C34 -74 34 -30 0 -10Z" fill="{lf}" transform="rotate({a}) scale({1 if abs(a) < 60 else .86})"/>'
    for k, (fx, fy, z) in enumerate(((-44, -44, .9), (44, -46, .9), (0, -40, .95), (-22, -78, .95), (24, -80, .95), (0, -106, .8), (-58, -78, .7), (58, -80, .7))): g += violeta(fx, fy, z, (k * 37) % 50 - 25, wilt=wilt)
    return g + f'<rect x="-22" y="-10" width="44" height="17" rx="7" fill="{tie}"/><path d="M-2 6 q-22 22 -34 14 M4 6 q20 24 34 12" stroke="{tie}" stroke-width="6" fill="none" stroke-linecap="round"/></g></g>'

# ---------------------------------------------------------------- el perfume (cinta)
def _cr(pts, dy=0.0, ph=0.0, amp=0.0):
    """Catmull-Rom → Bézier; amp/ph desplazan cada punto para que las capas de la cinta no coincidan"""
    P = [(x, y + dy + amp * math.sin(ph + k * 1.7)) for k, (x, y) in enumerate(pts)]; P = [P[0]] + P + [P[-1]]
    d = f"M{P[1][0]:.0f} {P[1][1]:.0f}"
    for a, b, c, e in zip(P, P[1:], P[2:], P[3:]): d += f" C{b[0] + (c[0] - a[0]) / 6:.0f} {b[1] + (c[1] - a[1]) / 6:.0f} {c[0] - (e[0] - b[0]) / 6:.0f} {c[1] - (e[1] - b[1]) / 6:.0f} {c[0]:.0f} {c[1]:.0f}"
    return d
def _along(pts, f):
    n = len(pts) - 1; q = min(n - 1, int(f * n)); u = f * n - q; a, b = pts[q], pts[q + 1]; return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
def PERF(p, pts, w=70, cls="pf", dead=False, n=9, seed=3, fs=.62, op=1.0, hid=False, cols=None, amp=None):
    """el perfume visible: cinta de varias capas (.{p}-{cls} = trazos; .{p}-{cls}a/b/c = capas que ondulan) con florecitas sueltas .{p}-{cls}f. hid: nace oculta (revélala con PERFJS(t0=…)). dead: color y flores del perfume muerto"""
    c = cols or ((MUE, MUE2, MUE3) if dead else (VIO, VIO2, CRE)); am = w * .42 if amp is None else amp
    da = 'pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="' + ("1.1" if hid else "0") + '"'
    g = f'<g opacity="{op}">'
    for nm, dy, ph, ww, col, o in (("a", 0, 0.0, 1.0, c[0], .3), ("b", -w * .14, 1.3, .52, c[1], .42), ("c", w * .16, 2.6, .2, c[2], .72), ("c", -w * .3, 2.2, .06, c[2], .7)):
        g += f'<g class="{p}-{cls}{nm}"><path class="{p}-{cls}" d="{_cr(pts, dy, ph, am)}" {da} stroke="{col}" stroke-width="{w * ww:.0f}" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/></g>'
    r = R(seed)
    for k in range(n):
        x, y = _along(pts, (k + .5) / n); x += r.uniform(-w * .5, w * .5); y += r.uniform(-w * .75, w * .75); f = violeta if k % 2 else nardo
        g += f'<g class="{p}-{cls}f" opacity="{0 if hid else 1}">{f(round(x), round(y), round(fs * r.uniform(.75, 1.25), 2), r.randint(-60, 60), wilt=dead)}</g>'
    return g + '</g>'
def PERFJS(p, d, cls="pf", t0=None, dur=.8, amp=13, per=1.5, out=None, n=9, dx=26):
    """la cinta ondula (cada capa a su ritmo) y las flores flotan; con t0 se dibuja de principio a fin; con out se deshace hacia delante"""
    js = ""
    for k, nm in enumerate("abc"):
        q = per * (1 + .23 * k); js += FT(f".{p}-{cls}{nm}", {"y": -amp * (1 - .2 * k), "x": -5}, {"y": amp * (1 - .2 * k), "x": 5, "duration": q, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / q))}, 0)
    if n: js += FT(f".{p}-{cls}f", {"y": 10, "x": -dx / 2, "rotation": -14}, {"y": -12, "x": dx / 2, "rotation": 14, "duration": max(1.0, d), "ease": "sine.inOut", "stagger": .015}, 0)
    if t0 is not None:
        js += FT(f".{p}-{cls}", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": dur, "ease": "power1.inOut"}, t0)
        if n: js += FT(f".{p}-{cls}f", {"opacity": 0}, {"opacity": 1, "duration": .2, "stagger": round(dur * .75 / n, 3)}, t0 + dur * .2)
    if out is not None:
        js += TO(f".{p}-{cls}", {"strokeDashoffset": -1.1, "opacity": 0, "duration": .6, "ease": "power1.in"}, out) + (TO(f".{p}-{cls}f", {"opacity": 0, "duration": .3}, out + .2) if n else "")
    return js

# ---------------------------------------------------------------- la dama (cuerpo entero). ≈ 500 px de alto a s=1 (peineta incluida); con sombrilla ≈ 770
DAH = 500
def _volantes(w, y, n, col, op=.5, sw=3.4, dx=0):
    st = 2 * w / n; return f'<path d="M{-w + dx} {y} ' + "".join(f'q{st / 2:.1f} 13 {st:.1f} 0 ' for _ in range(n)) + f'" stroke="{col}" stroke-width="{sw}" fill="none" opacity="{op}" stroke-linecap="round"/>'
def sombrilla(i, x, y, s=1.0, rot=0, open_=1.0, L=300):
    """sombrilla de encaje: mango desde la mano (x,y) hacia arriba. ids {i} (gira en la mano), {i}-c (copa; scaleX abre y cierra desde la contera)"""
    n = 6; w = 205; st = 2 * w / n; ty = -L - 96; by = -L
    sc = "".join(f"q{-st / 2:.1f} -20 {-st:.1f} 0 " for _ in range(n))
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"><path d="M0 26 Q0 46 -14 44" stroke="#c9a86a" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M0 26 L0 {ty - 22}" stroke="#c9a86a" stroke-width="7" stroke-linecap="round"/>'
    g += f'<g id="{i}-c"' + (f' transform="scale({open_},1)"' if open_ != 1 else "") + f'><path d="M{-w} {by} C{-w * .8} {ty + 6} {-w * .3} {ty - 6} 0 {ty - 8} C{w * .3} {ty - 6} {w * .8} {ty + 6} {w} {by} {sc}Z" fill="{VES}"/>'
    for k, a in enumerate((-1, -.62, -.2, .2, .62)):
        b = (-.62, -.2, .2, .62, 1)[k]
        if k % 2 == 0: g += f'<path d="M0 {ty - 8} C{a * w * .5:.0f} {ty} {a * w * .86:.0f} {by - 40} {a * w:.0f} {by} Q{(a + b) / 2 * w:.0f} {by - 18} {b * w:.0f} {by} C{b * w * .86:.0f} {by - 40} {b * w * .5:.0f} {ty} 0 {ty - 8}Z" fill="{VES2}" opacity=".62"/>'
    g += f'<path d="M{-w} {by} C{-w * .8} {ty + 6} {-w * .3} {ty - 6} 0 {ty - 8}" stroke="{VIO2}" stroke-width="5" fill="none" opacity=".75"/>' + f'<path d="M{w} {by} {sc}" stroke="{ENC}" stroke-width="6" fill="none"/>' + "".join(f'<circle cx="{-w + st * (k + .5):.0f}" cy="{by - 2}" r="5" fill="{ENC}"/><circle cx="{-w + st * k:.0f}" cy="{by + 8}" r="6" fill="{ENC}"/>' for k in range(n)) + f'<circle cx="{w}" cy="{by + 8}" r="6" fill="{ENC}"/>'
    return g + f'<path d="M0 {ty - 6} L0 {ty - 34}" stroke="#e8c98a" stroke-width="8" stroke-linecap="round"/></g></g></g>'
def _encaje(pts_d, col=ENC, op=.55, sw=3): return f'<path d="{pts_d}" stroke="{col}" stroke-width="{sw}" fill="none" opacity="{op}" stroke-linecap="round" stroke-dasharray="1 9"/>'
def DAMA(i, p, x=0, y=0, s=1.0, face="back", flip=1, tint=None, par=True, shadow=True, rim=VIO2, veil=.96, prot=8, popen=1.0):
    """la Dama Tapada: saya ciruela de cola con volantes, peineta alta y mantilla negra de encaje que le tapa la cara, guantes y sombrilla. face: back | side (mira a +x) | front. No se le ven los pies: se desliza.
    ids {i}-pos > {i} > {i}-sk (falda), {i}-bd (cuerpo), {i}-vl (mantilla), {i}-hd (cabeza), {i}-um (sombrilla)"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    if shadow: g += '<ellipse cx="0" cy="2" rx="150" ry="15" fill="#000" opacity=".38"/>'
    gl = "#cdbde6"
    if face == "side":
        g += (f'<g id="{i}-sk"><path d="M-20 -292 L26 -292 C44 -220 70 -110 92 -6 q-18 12 -36 0 q-18 12 -36 0 q-18 12 -36 0 q-18 12 -36 0 q-18 12 -36 0 q-18 12 -36 0 q-20 12 -44 2 C-170 -40 -110 -110 -78 -190 C-62 -236 -44 -270 -20 -292Z" fill="{VES}"/>'
              f'<path d="M26 -292 C44 -220 70 -110 92 -6 q-18 12 -36 0 C46 -100 20 -210 6 -292Z" fill="{VES2}" opacity=".55"/><path d="M-20 -292 C-58 -250 -84 -170 -120 -104 C-146 -62 -166 -34 -168 -4 q24 10 44 -2 C-104 -90 -50 -190 -20 -292Z" fill="{VESD}" opacity=".7"/>'
              f'<path d="M-118 -102 q30 26 62 8 q30 22 60 4 q34 18 62 -4" stroke="{ENC}" stroke-width="4" fill="none" opacity=".55"/><path d="M-148 -50 q34 26 66 8 q34 22 68 4 q42 18 94 -4" stroke="{ENC}" stroke-width="4" fill="none" opacity=".5"/>'
              f'<path d="M-168 -6 q22 12 44 2 q18 12 36 0 q18 12 36 0 q18 12 36 0 q18 12 36 0 q18 12 36 0 q18 12 36 0" stroke="{ENC}" stroke-width="4.4" fill="none" opacity=".75"/><path d="M-20 -292 C-58 -250 -84 -170 -120 -104 C-146 -62 -166 -34 -168 -6" stroke="{rim}" stroke-width="3.6" fill="none" opacity=".6"/></g>')
        g += f'<g id="{i}-bd"><path d="M-24 -384 Q4 -396 30 -380 Q40 -340 26 -288 L-20 -288 Q-34 -340 -24 -384Z" fill="{VES}"/><path d="M12 -392 Q34 -384 32 -350 Q32 -314 26 -288 L10 -288Z" fill="{VES2}" opacity=".5"/><path d="M-20 -290 Q4 -282 26 -290" stroke="{ENC}" stroke-width="5" fill="none" opacity=".7"/>'
        if par: g += sombrilla(f"{i}-um", 66, -318, 1.0, prot - 22, popen, 236)
        g += f'<path d="M4 -372 Q18 -322 66 -318" stroke="{VES2}" stroke-width="25" fill="none" stroke-linecap="round"/><path d="M42 -322 L66 -318" stroke="{gl}" stroke-width="20" fill="none" stroke-linecap="round"/><circle cx="68" cy="-320" r="12" fill="{gl}"/></g>'
        g += (f'<g id="{i}-hd"><path d="M-14 -480 Q2 -520 20 -510 L16 -468Z" fill="#c9a86a"/><g id="{i}-vl"><path d="M8 -500 C48 -500 62 -470 62 -436 C64 -404 66 -376 60 -346 Q46 -354 34 -340 Q20 -352 4 -336 Q-14 -350 -30 -318 Q-46 -330 -62 -262 Q-76 -274 -96 -230 C-104 -310 -74 -360 -60 -404 C-52 -462 -30 -500 8 -500Z" fill="#120c20" opacity="{veil}"/>'
              f'<path d="M20 -480 Q46 -458 46 -400 M-6 -490 Q-34 -420 -50 -300 M4 -494 Q-10 -420 -20 -330" stroke="#8a74b8" stroke-width="3" fill="none" opacity=".4"/><path d="M8 -500 C-30 -500 -52 -462 -60 -404 C-74 -360 -104 -310 -96 -230" stroke="{rim}" stroke-width="3.6" fill="none" opacity=".65"/>'
              f'<path d="M62 -436 C64 -404 66 -376 60 -346 Q46 -354 34 -340 Q20 -352 4 -336 Q-14 -350 -30 -318 Q-46 -330 -62 -262 Q-76 -274 -96 -230" stroke="{ENC}" stroke-width="4" fill="none" opacity=".75"/>{_encaje("M54 -358 Q34 -352 6 -348 Q-20 -350 -36 -330 Q-54 -320 -70 -274")}</g></g>')
        return g + '</g></g>'
    # de espaldas y de frente comparten la falda
    g += (f'<g id="{i}-sk"><path d="M-30 -292 L30 -292 C58 -214 104 -116 142 -6 q-24 14 -47 0 q-24 14 -47 0 q-24 14 -48 0 q-24 14 -47 0 q-24 14 -47 0 q-24 14 -48 0 C-104 -116 -58 -214 -30 -292Z" fill="{VES}"/>'
          f'<path d="M-30 -292 C-58 -214 -104 -116 -142 -6 q24 14 48 0 C-70 -110 -36 -210 -10 -292Z" fill="{VES2}" opacity=".6"/><path d="M30 -292 C58 -214 104 -116 142 -6 q-24 14 -47 0 C78 -110 40 -210 12 -292Z" fill="{VESD}" opacity=".75"/>'
          f'<path d="M-6 -284 Q-22 -150 -44 -8 M10 -284 Q20 -150 30 -4" stroke="{VESD}" stroke-width="6" fill="none" opacity=".5"/>{_volantes(94, -118, 6, ENC, .5)}{_volantes(120, -58, 7, ENC, .5)}{_volantes(142, -6, 8, ENC, .8, 4.4)}'
          f'<path d="M-30 -292 C-58 -214 -104 -116 -142 -8" stroke="{rim}" stroke-width="3.6" fill="none" opacity=".7"/></g>')
    g += f'<g id="{i}-bd"><path d="M-36 -384 Q0 -398 36 -384 L30 -290 Q0 -280 -30 -290Z" fill="{VES}"/><path d="M-36 -384 Q-20 -392 -8 -393 L-10 -286 L-30 -290Z" fill="{VES2}" opacity=".5"/>'
    if face == "back": g += f'<path d="M-9 -372 L9 -356 M9 -372 L-9 -356 M-8 -346 L8 -330 M8 -346 L-8 -330 M-7 -320 L7 -304 M7 -320 L-7 -304" stroke="{ENC}" stroke-width="2.6" opacity=".6"/><path d="M-26 -290 Q0 -264 26 -290 Q18 -252 34 -226 Q0 -246 -34 -226 Q-18 -252 -26 -290Z" fill="{VES2}"/>'
    else: g += f'<path d="M-20 -390 L0 -340 L20 -390" fill="#e7dcf2" opacity=".5"/><path d="M-22 -388 L0 -336 L22 -388" stroke="{ENC}" stroke-width="4" fill="none" stroke-dasharray="2 5" stroke-linecap="round"/><circle cx="0" cy="-332" r="8" fill="{VIO2}"/><circle cx="-2" cy="-334" r="3" fill="#fff" opacity=".8"/>'
    g += f'<path d="M-31 -290 Q0 -280 31 -290" stroke="{ENC}" stroke-width="5" fill="none" opacity=".7"/>'
    if par: g += sombrilla(f"{i}-um", 62, -334, 1.0, prot - 20, popen, 220)
    g += (f'<path d="M34 -374 Q78 -330 62 -334" stroke="{VES}" stroke-width="25" fill="none" stroke-linecap="round"/><path d="M34 -374 Q66 -336 62 -334" stroke="{VESD}" stroke-width="8" fill="none" opacity=".5"/><circle cx="62" cy="-336" r="13" fill="{gl}"/>'
          f'<path d="M-34 -374 Q-66 -330 -58 -268" stroke="{VES}" stroke-width="25" fill="none" stroke-linecap="round"/><path d="M-61 -300 Q-60 -280 -58 -262" stroke="{gl}" stroke-width="19" fill="none" stroke-linecap="round"/></g>')
    if face == "back":
        g += (f'<g id="{i}-hd"><path d="M-24 -478 Q-26 -516 0 -520 Q26 -516 24 -478Z" fill="#c9a86a"/><path d="M-14 -482 L-14 -508 M0 -482 L0 -512 M14 -482 L14 -508" stroke="#6a4e24" stroke-width="3"/><g id="{i}-vl"><path d="M0 -508 C-40 -508 -56 -474 -58 -436 C-66 -394 -98 -340 -94 -236 Q-80 -252 -64 -230 Q-48 -250 -32 -226 Q-16 -248 0 -224 Q16 -248 32 -226 Q48 -250 64 -230 Q80 -252 94 -236 C98 -340 66 -394 58 -436 C56 -474 40 -508 0 -508Z" fill="#120c20" opacity="{veil}"/>'
              f'<path d="M-20 -496 Q-44 -400 -60 -260 M0 -498 L0 -250 M20 -496 Q44 -400 60 -260 M-10 -470 Q-24 -380 -30 -250 M12 -470 Q26 -380 32 -252" stroke="#8a74b8" stroke-width="3" fill="none" opacity=".34"/>'
              f'<path d="M0 -508 C-40 -508 -56 -474 -58 -436 C-66 -394 -98 -340 -94 -236" stroke="{rim}" stroke-width="3.6" fill="none" opacity=".75"/><path d="M-94 -236 Q-80 -252 -64 -230 Q-48 -250 -32 -226 Q-16 -248 0 -224 Q16 -248 32 -226 Q48 -250 64 -230 Q80 -252 94 -236" stroke="{ENC}" stroke-width="4.4" fill="none" opacity=".85"/>{_encaje("M-86 -258 Q-62 -254 -46 -254 Q0 -246 46 -254 Q62 -254 86 -258")}{_encaje("M-84 -274 Q-60 -272 -44 -270 Q0 -264 44 -270 Q60 -272 84 -274", op=.35)}</g></g>')
    else:
        g += (f'<g id="{i}-hd"><path d="M-24 -478 Q-26 -516 0 -520 Q26 -516 24 -478Z" fill="#c9a86a"/><g id="{i}-vl"><path d="M0 -508 C-42 -508 -58 -472 -60 -436 C-66 -394 -94 -344 -90 -262 Q-74 -276 -62 -256 C-60 -300 -54 -340 -48 -352 Q0 -330 48 -352 C54 -340 60 -300 62 -256 Q74 -276 90 -262 C94 -344 66 -394 60 -436 C58 -472 42 -508 0 -508Z" fill="#120c20" opacity="{veil}"/>'
              f'<ellipse cx="0" cy="-430" rx="33" ry="42" fill="#4a3c66" opacity=".28"/><path d="M-22 -494 Q-40 -430 -38 -356 M0 -496 L0 -350 M22 -494 Q40 -430 38 -356" stroke="#8a74b8" stroke-width="3" fill="none" opacity=".4"/>'
              f'<path d="M0 -508 C-42 -508 -58 -472 -60 -436 C-66 -394 -94 -344 -90 -262" stroke="{rim}" stroke-width="3.6" fill="none" opacity=".75"/><path d="M-52 -356 Q-40 -342 -26 -346 Q-12 -330 0 -340 Q12 -330 26 -346 Q40 -342 52 -356" stroke="{ENC}" stroke-width="4.4" fill="none" opacity=".9"/>{_encaje("M-50 -370 Q0 -350 50 -370")}</g></g>')
    return g + '</g></g>'
def DAMJS(i, d, amp=9, per=1.6, um=3, sk=2.2):
    """no camina: se desliza. Falda y mantilla ondean, la sombrilla se mece"""
    js = FT(f"#{i}", {"y": 0}, {"y": -amp, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0) + FT(f"#{i}-sk", {"skewX": -sk, "svgOrigin": "0 -290"}, {"skewX": sk, "duration": per * .7, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * .7)))}, 0)
    js += FT(f"#{i}-vl", {"skewX": sk * .8, "svgOrigin": "0 -500"}, {"skewX": -sk * .8, "duration": per * .85, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * .85)))}, 0)
    if um: js += FT(f"#{i}-um", {"rotation": -um, "svgOrigin": "0 0"}, {"rotation": um, "duration": per * 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * 1.2)))}, 0)
    return js

# ---------------------------------------------------------------- la dama en primer plano
def CRANEO(i, x=0, y=0, s=1.0, rot=0, flower=True, col=("#efe8d2", "#c9c0a6", "#8d8672"), eye="#07060c"):
    """calavera limpia, sin crudeza (≈ 250 × 350 px a s=1; centro de la cara en (0,0)). ids {i}, {i}-jw (mandíbula: baja con y), {i}-ey (brillo hondo de las cuencas)"""
    a, b, c = col
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}">'
    g += f'<g id="{i}-jw"><path d="M-74 66 C-76 104 -58 148 -30 160 Q0 169 30 160 C58 148 76 104 74 66 L54 80 C54 104 46 118 30 122 L-30 122 C-46 118 -54 104 -54 80Z" fill="{b}"/><path d="M-30 160 Q0 169 30 160 C44 154 56 138 64 118 Q40 144 0 144 Q-40 144 -64 118 C-56 138 -44 154 -30 160Z" fill="{c}" opacity=".6"/>' + "".join(f'<rect x="{-34 + k * 11.6:.1f}" y="101" width="10" height="20" rx="4" fill="{a}"/>' for k in range(6)) + '</g>'
    g += f'<path d="M0 -168 C-82 -168 -122 -112 -118 -44 C-116 -10 -104 8 -100 30 C-96 54 -82 62 -66 68 C-56 74 -56 92 -44 96 L44 96 C56 92 56 74 66 68 C82 62 96 54 100 30 C104 8 116 -10 118 -44 C122 -112 82 -168 0 -168Z" fill="{a}"/>'
    g += f'<path d="M0 -168 C82 -168 122 -112 118 -44 C116 -10 104 8 100 30 C96 54 82 62 66 68 C56 74 56 92 44 96 L20 96 C44 60 84 20 84 -40 C84 -110 50 -150 0 -168Z" fill="{b}" opacity=".7"/><path d="M-100 30 C-92 20 -80 20 -62 30 Q-72 50 -66 68 C-82 62 -96 54 -100 30Z M100 30 C92 20 80 20 62 30 Q72 50 66 68 C82 62 96 54 100 30Z" fill="{c}" opacity=".55"/>'
    g += f'<path d="M-90 -30 C-92 -66 -66 -74 -48 -70 C-26 -66 -16 -44 -20 -18 C-24 6 -42 16 -60 14 C-80 10 -90 -8 -90 -30Z M90 -30 C92 -66 66 -74 48 -70 C26 -66 16 -44 20 -18 C24 6 42 16 60 14 C80 10 90 -8 90 -30Z" fill="{eye}"/><path d="M-90 -34 C-90 -66 -66 -74 -48 -70 C-34 -67 -24 -56 -21 -40 M90 -34 C90 -66 66 -74 48 -70 C34 -67 24 -56 21 -40" stroke="{c}" stroke-width="6" fill="none" opacity=".8"/>'
    g += f'<g id="{i}-ey" opacity="0"><circle cx="-54" cy="-26" r="9" fill="{VIO2}"/><circle cx="54" cy="-26" r="9" fill="{VIO2}"/><circle cx="-54" cy="-26" r="4" fill="#fff"/><circle cx="54" cy="-26" r="4" fill="#fff"/></g>'
    g += f'<path d="M0 8 C-8 14 -20 34 -16 46 Q-8 52 -2 40 L2 40 Q8 52 16 46 C20 34 8 14 0 8Z" fill="{eye}"/>' + "".join(f'<rect x="{-41 + k * 11.9:.1f}" y="76" width="10.6" height="25" rx="4" fill="{a}"/><path d="M{-30 + k * 11.9:.1f} 78 l0 20" stroke="{c}" stroke-width="2" opacity=".7"/>' for k in range(7))
    g += f'<path d="M34 -160 l-10 26 l14 14 l-8 24" stroke="{c}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity=".8"/><path d="M-84 -110 Q-54 -150 -6 -154" stroke="#fff" stroke-width="9" fill="none" stroke-linecap="round" opacity=".5"/>'
    if flower: g += violeta(-98, -96, 1.15, -20, wilt=True) + nardo(-78, -132, .95, 10, wilt=True)
    return g + '</g></g>'
def _red(i, col="#a48fd0", op=.3, st=17):
    """trama de tul con florecitas para la mantilla de primer plano"""
    return (f'<pattern id="{i}-tu" width="{st * 4}" height="{st * 4}" patternUnits="userSpaceOnUse"><path d="' + " ".join(f"M{a} 0 L{a + st * 4} {st * 4} M{a + st * 4} 0 L{a} {st * 4}" for a in (-st * 2, 0, st * 2)) + f'" stroke="{col}" stroke-width="1.3" opacity="{op}"/><g fill="{col}" opacity="{op + .22}">' + "".join(f'<circle cx="{st * 2 + 7 * math.cos(q * 1.257):.1f}" cy="{st * 2 + 7 * math.sin(q * 1.257):.1f}" r="3.6"/>' for q in range(5)) + '</g></pattern>')
def _festón(x0, x1, y, n, dy=0, h=22):
    st = (x1 - x0) / n; return "".join(f'q{st / 2:.1f} {h + dy / n:.1f} {st:.1f} {dy / n:.1f} ' for _ in range(n))
def guante(i, x, y, s=1.0, flip=1, rot=0, col=("#d8cbea", "#a996c6", "#7d6a9c")):
    """mano enguantada que pellizca el velo (dedos hacia arriba y adentro). origen = punta de los dedos"""
    a, b, c = col
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s * flip},{s})"><g id="{i}"><path d="M150 900 C110 600 20 300 -2 172 L70 140 C104 280 220 560 290 900Z" fill="{a}"/><path d="M236 900 C180 600 80 300 48 150 L70 140 C104 280 220 560 290 900Z" fill="{b}"/><path d="M52 372 Q96 372 138 344 M64 412 Q110 412 154 382" stroke="{c}" stroke-width="5" fill="none" opacity=".5"/><path d="M-4 176 Q34 172 72 142" stroke="{c}" stroke-width="5" fill="none" opacity=".6"/>'
    g += f'<path d="M-4 176 C-24 140 -30 104 -14 78 C6 58 48 66 62 92 C74 114 76 130 70 142 C50 160 20 176 -4 176Z" fill="{a}"/>'
    for (x0, y0, x1, y1, x2, y2, w) in ((50, 96, 40, 40, 6, 12, 27), (28, 86, 14, 36, -4, 6, 27), (4, 88, -12, 44, -10, 4, 25), (62, 112, 66, 60, 30, 30, 24)): g += f'<path d="M{x0} {y0} Q{x1} {y1} {x2} {y2}" stroke="{c}" stroke-width="{w + 4}" fill="none" stroke-linecap="round" opacity=".55"/><path d="M{x0} {y0} Q{x1} {y1} {x2} {y2}" stroke="{a}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'
    return g + f'<path d="M-14 120 Q-34 70 -6 8" stroke="{b}" stroke-width="25" fill="none" stroke-linecap="round"/><path d="M6 206 Q44 200 82 170" stroke="{ENC}" stroke-width="7" fill="none" stroke-dasharray="2 9" stroke-linecap="round"/></g></g>'
def DAMAB(i, p, x=540, y=700, s=1.0, tint=None, veil=.9, skull=0.0, void=True, comb=True, gem=VIO2, lift=0, eyes=False):
    """la Dama en primer plano, de frente. centro de la cara en (x,y); ≈ 760 px de ancho en los hombros a s=1. Capas de atrás hacia delante: {i}-bk (mantilla y hombros), el vacío, {i}-sg (calavera, opacidad = skull), {i}-vf (velo que tapa la cara: se levanta con LIFTV).
    lift=1: velo ya levantado"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><defs>{_red(i)}<radialGradient id="{i}-vd"><stop offset="0" stop-color="#000"/><stop offset=".72" stop-color="#04030a"/><stop offset="1" stop-color="#1a1230"/></radialGradient><linearGradient id="{i}-vg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c1430"/><stop offset="1" stop-color="#0d0918"/></linearGradient></defs><g id="{i}">'
    g += f'<g id="{i}-bk">'
    if comb: g += '<path d="M-74 -196 C-150 -250 -138 -336 -92 -330 Q-78 -356 -48 -344 Q-30 -370 0 -358 Q30 -370 48 -344 Q78 -356 92 -330 C138 -336 150 -250 74 -196Z" fill="#c9a86a"/><path d="M-74 -196 C-150 -250 -138 -336 -92 -330 Q-78 -356 -48 -344 Q-30 -370 0 -358 Q30 -370 48 -344 Q78 -356 92 -330 C138 -336 150 -250 74 -196" stroke="#f3dca4" stroke-width="6" fill="none"/>' + "".join(f'<path d="M{a} -206 C{a * 1.5:.0f} -240 {a * 1.7:.0f} -270 {a * 1.25:.0f} -300 C{a * .9:.0f} -276 {a * .8:.0f} -240 {a} -206Z" fill="#5a4220"/>' for a in (-62, -36, 36, 62)) + '<path d="M0 -206 C-16 -240 -16 -280 0 -312 C16 -280 16 -240 0 -206Z" fill="#5a4220"/>' + "".join(f'<circle cx="{a}" cy="{b_}" r="7" fill="#fff0c8"/>' for a, b_ in ((-94, -312), (-48, -326), (0, -338), (48, -326), (94, -312)))
    g += f'<path d="M-330 1400 L-330 900 C-350 620 -330 440 -210 368 C-150 336 -96 320 -80 260 L80 260 C96 320 150 336 210 368 C330 440 350 620 330 900 L330 1400Z" fill="{VES}"/><path d="M-330 1400 L-330 900 C-350 620 -330 440 -210 368 C-180 352 -150 340 -126 326 C-190 460 -210 700 -200 900 L-200 1400Z" fill="{VES2}" opacity=".5"/><path d="M330 1400 L330 900 C350 620 330 440 210 368 L150 340 C210 460 220 700 210 900 L210 1400Z" fill="{VESD}" opacity=".7"/>'
    g += f'<path d="M-84 200 L84 200 L92 320 Q0 372 -92 320Z" fill="{VESD}"/><path d="M-88 214 Q0 250 88 214 M-90 246 Q0 284 90 246 M-92 280 Q0 320 92 280" stroke="{ENC}" stroke-width="5" fill="none" opacity=".45" stroke-dasharray="3 8" stroke-linecap="round"/><path d="M-120 330 Q0 420 120 330 L60 520 L0 560 L-60 520Z" fill="{ENC}" opacity=".2"/><path d="M-120 330 Q0 420 120 330" stroke="{ENC}" stroke-width="7" fill="none" opacity=".8" stroke-dasharray="2 11" stroke-linecap="round"/><ellipse cx="0" cy="352" rx="24" ry="30" fill="#e8c98a"/><ellipse cx="0" cy="352" rx="17" ry="22" fill="{gem}"/><ellipse cx="-5" cy="344" rx="5" ry="7" fill="#fff" opacity=".8"/>'
    mant = "M0 -236 C-128 -236 -172 -140 -178 -30 C-186 90 -260 210 -300 330 C-340 470 -330 640 -318 760 Q-286 720 -258 760 C-252 600 -226 430 -168 300 C-140 236 -128 170 -126 60 C-126 -40 -110 -150 0 -150 C110 -150 126 -40 126 60 C128 170 140 236 168 300 C226 430 252 600 258 760 Q286 720 318 760 C330 640 340 470 300 330 C260 210 186 90 178 -30 C172 -140 128 -236 0 -236Z"
    g += f'<path d="{mant}" fill="url(#{i}-vg)"/><path d="{mant}" fill="url(#{i}-tu)"/><path d="M0 -236 C-128 -236 -172 -140 -178 -30 C-186 90 -260 210 -300 330 C-340 470 -330 640 -318 760" stroke="{VIO2}" stroke-width="7" stroke-linecap="round" fill="none" opacity=".7"/><path d="M-126 60 C-128 170 -140 236 -168 300 C-226 430 -252 600 -258 760 M126 60 C128 170 140 236 168 300 C226 430 252 600 258 760" stroke="{ENC}" stroke-width="6" fill="none" opacity=".7" stroke-dasharray="2 10" stroke-linecap="round"/></g>'
    if void: g += f'<path d="M0 -160 C-112 -160 -132 -50 -130 50 C-128 150 -70 226 0 232 C70 226 128 150 130 50 C132 -50 112 -160 0 -160Z" fill="url(#{i}-vd)"/>'
    g += f'<g id="{i}-sg" opacity="{skull}">{CRANEO(f"{i}-cr", 0, 18, .92)}</g>'
    vf = f"M0 -240 C-132 -240 -174 -140 -178 -30 C-180 70 -196 170 -214 268 " + _festón(-214, 214, 268, 9, 0, 30) + "C196 170 180 70 178 -30 C174 -140 132 -240 0 -240Z"
    g += f'<g id="{i}-vf"' + (' transform="translate(0,-232) scale(.82,.2) translate(0,232)"' if lift else "") + f'><path d="{vf}" fill="url(#{i}-vg)" opacity="{veil}"/><path d="{vf}" fill="url(#{i}-tu)"/><path d="M-96 -190 C-128 -60 -132 100 -140 268 M-34 -222 C-50 -60 -48 100 -52 276 M34 -222 C50 -60 48 100 52 276 M96 -190 C128 -60 132 100 140 268" stroke="#b9a2e2" stroke-width="5" fill="none" opacity=".2"/>'
    g += f'<path d="M-214 268 {_festón(-214, 214, 268, 9, 0, 30)}" stroke="{ENC}" stroke-width="8" fill="none" opacity=".95" stroke-linecap="round"/><path d="M-206 236 {_festón(-206, 206, 236, 9, 0, 26)}" stroke="{ENC}" stroke-width="5" fill="none" opacity=".6" stroke-dasharray="2 9" stroke-linecap="round"/>' + "".join(f'<g transform="translate({-190 + k * 47.6:.0f},{262})" fill="{ENC}" opacity=".8">' + "".join(f'<circle cx="{8 * math.cos(q * 1.257):.1f}" cy="{8 * math.sin(q * 1.257):.1f}" r="4.4"/>' for q in range(5)) + '</g>' for k in range(9))
    g += f'<path d="M0 -240 C-132 -240 -174 -140 -178 -30 C-180 70 -196 170 -214 268" stroke="{VIO2}" stroke-width="7" stroke-linecap="round" fill="none" opacity=".6"/></g>'
    return g + '</g></g>'
def LIFTV(i, t0, dur=1.0, a=1.0, b=.2, ease="power2.inOut"):
    """el velo se recoge hacia la frente"""
    return FT(f"#{i}-vf", {"scaleY": a, "scaleX": 1 - .18 * (1 - a) / .8, "svgOrigin": "0 -232"}, {"scaleY": b, "scaleX": 1 - .18 * (1 - b) / .8, "duration": dur, "ease": ease}, t0)
def DABJS(i, d, per=1.7, sway=1.4):
    """respira apenas y el velo ondea"""
    return FT(f"#{i}-bk", {"y": 0}, {"y": -6, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0) + FT(f"#{i}", {"rotation": -sway / 2, "svgOrigin": "0 400"}, {"rotation": sway / 2, "duration": per * 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * 1.3)))}, 0)

# ---------------------------------------------------------------- Guayaquil antiguo
GQ = {   # paredes de tabla (3) · sombra del soportal · madera de postes · chazas · teja · filo de teja · suelo (lejos, cerca, huella, brillo) · cerro (color, filo) · bruma
    "g_noche": dict(w=("#3b3f70", "#46406e", "#343d68"), so="#10122a", po="#6a5f8c", ch="#54709a", te="#2c2148", tf="#7d6aa8", su=("#25264c", "#0e0f24", "#1a1b3a", "#5f63a0"), ce=("#141740", "#5a5aa0"), nb="#a9a6e0", lz="#ffcf7a"),
    "g_muer":  dict(w=("#33403e", "#3c4642", "#2c3a3a"), so="#0c1212", po="#5f6b5e", ch="#4a6058", te="#222a28", tf="#6d7c68", su=("#26302c", "#0c1110", "#18201d", "#6c7c68"), ce=("#141d1c", "#5a6c5a"), nb="#a8b89c", lz="#c8d49a"),
    "g_amb":   dict(w=("#8a5a3e", "#96643e", "#7c5038"), so="#22120c", po="#b98654", ch="#6a7a5a", te="#5a2c1e", tf="#c88a4e", su=("#5a3824", "#22120b", "#402616", "#d09a58"), ce=("#3a1c1e", "#a8603a"), nb="#f0c890", lz="#ffd88a"),
    "g_alba":  dict(w=("#c9bfb8", "#bfc4c8", "#d2c0a8"), so="#5a5258", po="#8c7a6c", ch="#6e8a94", te="#8a5a4c", tf="#d8b09a", su=("#a89a92", "#6c6264", "#8a7e7a", "#f0e0d0"), ce=("#7a86a0", "#d8c4c0"), nb="#ffffff", lz="#ffe2a8"),
    "g_hoy":   dict(w=("#4a3a78", "#3a4a80", "#5a3a70"), so="#120f2a", po="#7a6aa8", ch="#5a8ab0", te="#2a1f4c", tf="#8a78c0", su=("#2a2654", "#100e26", "#1c1a3e", "#8a7ad0"), ce=("#1c1748", "#6a58b0"), nb="#c0a8f0", lz="#ffe0a0"),
}
def chaza(x, y, w, h, col, lit=0, light="#ffcf7a", i=None, open_=1.0):
    """ventana de chazas (persianas de madera): dos hojas con lamas; (x,y) = esquina superior izquierda. lit = opacidad de la luz de adentro ({i}-in)"""
    g = f'<rect x="{x - 8}" y="{y - 8}" width="{w + 16}" height="{h + 16}" fill="#000" opacity=".35"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0b0c1c"/><rect' + (f' id="{i}-in"' if i else "") + f' x="{x}" y="{y}" width="{w}" height="{h}" fill="{light}" opacity="{lit}"/>'
    hw = w / 2 - 3
    for sx in (x, x + w / 2 + 3):
        g += f'<rect x="{sx}" y="{y}" width="{hw}" height="{h}" fill="none" stroke="{col}" stroke-width="8"/>' + "".join(f'<path d="M{sx + 5} {y + q} L{sx + hw - 5} {y + q}" stroke="{col}" stroke-width="6" opacity=".9"/>' for q in range(14, int(h) - 6, 13))
    return g
def CASAG(i, p, x, y, w=460, pal="g_noche", v=0, lit=(), h1=330, h2=300, door=True, n=3, old=False, sign=None, glow=True, dop=0):
    """casa de madera guayaquileña en alzado (≈ 700 px de alto): soportal con postes, piso alto de tablas con chazas, balcón corrido y techo de teja. Base en (x..x+w, y).
    lit: índices de ventanas altas encendidas ({i}v{k}-in) y «d» = puerta con luz ({i}-dl). old: casa abandonada (tablas caídas, chazas rotas, hiedra). sign: letrero bajo el soportal"""
    c = GQ[pal]; wa = c["w"][v % 3]; r = R(v * 11 + int(x) % 17 + 3)
    g = f'<rect x="{x}" y="{y - h1}" width="{w}" height="{h1}" fill="{wa}"/><rect x="{x}" y="{y - h1}" width="{w}" height="{h1}" fill="{c["so"]}" opacity=".62"/><rect x="{x}" y="{y - h1}" width="{w}" height="70" fill="#000" opacity=".45"/>'
    g += "".join(f'<path d="M{x + q} {y - h1 + 30} L{x + q} {y}" stroke="#000" stroke-width="3" opacity=".22"/>' for q in range(26, int(w), 34))
    if door:
        dx = x + w * (.5 if n % 2 == 0 else .64); on = "d" in lit
        g += f'<rect x="{dx - 62}" y="{y - 246}" width="124" height="246" fill="{c["po"]}" opacity=".8"/><rect x="{dx - 52}" y="{y - 236}" width="104" height="236" fill="#0b0c1a"/><rect id="{i}-dl" x="{dx - 52}" y="{y - 236}" width="104" height="236" fill="{c["lz"]}" opacity="{.95 if on else 0}"/>'
        g += f'<g transform="translate({dx - 52},{y - 236})"><g id="{i}-dr"' + (' transform="scale(.16,1)"' if on and not dop else "") + f'><rect width="104" height="236" fill="{c["so"]}"/><rect x="8" y="8" width="88" height="100" fill="{c["po"]}" opacity=".45"/><rect x="8" y="122" width="88" height="104" fill="{c["po"]}" opacity=".45"/><circle cx="90" cy="124" r="6" fill="{c["tf"]}"/></g></g>'
        g += chaza(x + w * .16, y - 226, 96, 120, c["ch"], .75 if "w" in lit else 0, c["lz"], f"{i}w")
    # piso alto en voladizo
    X, W_, Y = x - 16, w + 32, y - h1
    g += f'<rect x="{X}" y="{Y - h2}" width="{W_}" height="{h2}" fill="{wa}"/>' + "".join(f'<path d="M{X} {Y - q} L{X + W_} {Y - q}" stroke="#000" stroke-width="3" opacity=".2"/>' for q in range(24, h2, 26)) + f'<rect x="{X}" y="{Y - h2}" width="{W_}" height="44" fill="#000" opacity=".28"/>'
    for k in range(n):
        wx = X + W_ * (k + .5) / n - 48; broken = old and k % 2 == 0
        g += (f'<g transform="rotate(4 {wx + 48:.0f} {Y - 200})">' if broken else "") + chaza(round(wx), Y - h2 + 62, 96, 150, c["ch"], .9 if k in lit else 0, c["lz"], f"{i}v{k}") + ("</g>" if broken else "")
        if broken: g += f'<path d="M{wx - 14:.0f} {Y - h2 + 90} L{wx + 112:.0f} {Y - h2 + 176} M{wx - 10:.0f} {Y - h2 + 186} L{wx + 110:.0f} {Y - h2 + 118}" stroke="{c["po"]}" stroke-width="17" stroke-linecap="round"/>'
    # balcón
    g += f'<rect x="{X - 8}" y="{Y - 84}" width="{W_ + 16}" height="11" rx="4" fill="{c["po"]}"/><rect x="{X - 8}" y="{Y - 8}" width="{W_ + 16}" height="20" fill="{c["po"]}"/><rect x="{X - 8}" y="{Y + 10}" width="{W_ + 16}" height="12" fill="#000" opacity=".4"/>'
    for q in range(int(W_ / 24) + 1):
        if old and q % 5 in (1, 2): continue
        g += f'<rect x="{X - 4 + q * (W_ / int(W_ / 24)) - 3:.0f}" y="{Y - 76}" width="7" height="70" fill="{c["po"]}" opacity=".85"/>'
    # teja
    ry = Y - h2; m = int(W_ / 34)
    g += f'<path d="M{X - 30} {ry + 14} L{X + W_ + 30} {ry + 14} L{X + W_ - 8} {ry - 84} L{X + 8} {ry - 84}Z" fill="{c["te"]}"/>' + "".join(f'<path d="M{X + 8 + (W_ - 16) * q / m:.0f} {ry - 82} L{X - 28 + (W_ + 56) * q / m:.0f} {ry + 14}" stroke="{c["tf"]}" stroke-width="9" stroke-linecap="round" opacity=".42"/>' for q in range(m + 1) if not (old and q % 6 in (2, 3))) + f'<path d="M{X - 30} {ry + 15} L{X + W_ + 30} {ry + 15}" stroke="{c["tf"]}" stroke-width="7" opacity=".7"/>'
    # postes del soportal
    pn = max(2, round(w / 180))
    for q in range(pn + 1):
        px = x + 4 + (w - 26) * q / pn
        g += f'<rect x="{px:.0f}" y="{y - h1 + 20}" width="22" height="{h1 - 20}" fill="{c["po"]}"/><rect x="{px + 14:.0f}" y="{y - h1 + 20}" width="8" height="{h1 - 20}" fill="#000" opacity=".25"/><path d="M{px - 34:.0f} {y - h1 + 22} Q{px:.0f} {y - h1 + 26} {px + 2:.0f} {y - h1 + 74} L{px + 20:.0f} {y - h1 + 74} Q{px + 22:.0f} {y - h1 + 26} {px + 56:.0f} {y - h1 + 22}Z" fill="{c["po"]}"/><rect x="{px - 6:.0f}" y="{y - 22}" width="34" height="22" fill="{c["so"]}"/>'
    if sign: g += f'<path d="M{x + w * .3:.0f} {y - h1 + 24} l0 26 M{x + w * .7:.0f} {y - h1 + 24} l0 26" stroke="{c["tf"]}" stroke-width="4"/><rect x="{x + w * .5 - 120:.0f}" y="{y - h1 + 48}" width="240" height="60" rx="6" fill="#3a2230"/><rect x="{x + w * .5 - 114:.0f}" y="{y - h1 + 54}" width="228" height="48" rx="4" fill="none" stroke="{c["tf"]}" stroke-width="3"/><text x="{x + w * .5:.0f}" y="{y - h1 + 92}" font-family="Oswald" font-weight="600" font-size="38" letter-spacing="5" text-anchor="middle" fill="{c["lz"]}" data-layout-ignore="">{sign}</text>'
    if old: g += "".join(f'<path d="M{x + q} {y - h1 - r.randint(0, 40)} q{r.randint(-30, 30)} {r.randint(60, 110)} {r.randint(-24, 24)} {r.randint(150, 240)}" stroke="#2c4438" stroke-width="{r.randint(6, 11)}" fill="none" stroke-linecap="round"/>' for q in (30, 66, w - 60, w - 24, int(w * .45))) + f'<path d="M{X + 30} {Y - 6} l120 130" stroke="{c["po"]}" stroke-width="16" stroke-linecap="round"/>'
    if "d" in lit and glow: g += f'<ellipse cx="{dx:.0f}" cy="{y + 22}" rx="190" ry="34" fill="{c["lz"]}" opacity=".3" class="{p}-dg"/>'
    return g
def CERRO(p, y, pal="g_noche", seed=4, dx=0, s=1.0, n=26, cls="ce", lit=True):
    """cerro Santa Ana con casitas y luces trepando. y = base"""
    c = GQ[pal]; r = R(seed); X = lambda q: 540 + dx + (q - 540) * s; Y_ = lambda q: y - q * s
    g = f'<g class="{p}-{cls}"><path d="M{X(-140):.0f} {y + 20} C{X(60):.0f} {Y_(60):.0f} {X(190):.0f} {Y_(270):.0f} {X(370):.0f} {Y_(318):.0f} C{X(500):.0f} {Y_(350):.0f} {X(600):.0f} {Y_(300):.0f} {X(740):.0f} {Y_(190):.0f} C{X(880):.0f} {Y_(96):.0f} {X(1040):.0f} {Y_(80):.0f} {X(1240):.0f} {y + 20}Z" fill="{c["ce"][0]}"/><path d="M{X(-140):.0f} {y + 20} C{X(60):.0f} {Y_(60):.0f} {X(190):.0f} {Y_(270):.0f} {X(370):.0f} {Y_(318):.0f} C{X(500):.0f} {Y_(350):.0f} {X(600):.0f} {Y_(300):.0f} {X(740):.0f} {Y_(190):.0f} C{X(880):.0f} {Y_(96):.0f} {X(1040):.0f} {Y_(80):.0f} {X(1240):.0f} {y + 20}" stroke="{c["ce"][1]}" stroke-width="4" fill="none" opacity=".6"/>'
    for k in range(n):
        f = r.random(); hx = 150 + f * 600; top = 318 * math.exp(-((hx - 410) / 270) ** 2); hy = top * r.uniform(.12, .86); z = r.uniform(.7, 1.15) * s; q = c["w"][k % 3]
        g += f'<g transform="translate({X(hx):.0f},{Y_(hy):.0f}) scale({z:.2f})"><rect x="-19" y="-24" width="38" height="24" fill="{q}"/><path d="M-24 -22 L0 -40 L24 -22Z" fill="{c["te"]}"/>' + (f'<rect class="{p}-vq" x="-6" y="-17" width="10" height="11" fill="{c["lz"]}" opacity=".9"/>' if lit and k % 3 else "") + '</g>'
    return g + f'<path d="M{X(404):.0f} {Y_(318):.0f} l0 {-46 * s:.0f} M{X(388):.0f} {Y_(350):.0f} l{32 * s:.0f} 0" stroke="{c["ce"][1]}" stroke-width="{5 * s:.0f}"/></g>'
def TIERRAG(p, y0, pal="g_noche", vx=540, seed=3, charcos=((250, 1690, 170), (800, 1830, 210)), y1=1930, refl=None):
    """calle de tierra apisonada: huellas de carreta que fugan a (vx, y0) y charcos que reflejan la luz (.{p}-ch)"""
    c = GQ[pal]; a, b, h, br = c["su"]; r = R(seed)
    g = f'<linearGradient id="{p}-su" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient><rect x="-60" y="{y0}" width="1200" height="{y1 - y0}" fill="url(#{p}-su)"/>'
    H = y1 - y0
    for k in range(34):
        f = r.random() ** .7; y = y0 + 14 + f * H; w = 16 + 80 * f; g += f'<ellipse cx="{r.randint(-40, 1120)}" cy="{y:.0f}" rx="{w * r.uniform(.6, 1.3):.0f}" ry="{2 + 6 * f:.1f}" fill="{h if k % 3 else br}" opacity="{.55 if k % 3 else .16}"/>'
    for x1 in (vx - 360, vx + 300): g += f'<path d="M{vx + (x1 - vx) * .16:.0f} {y0 + 6} Q{vx + (x1 - vx) * .4:.0f} {y0 + H * .4:.0f} {x1} {y1}" stroke="{h}" stroke-width="{H * .045:.0f}" fill="none" opacity=".6"/>'
    for k, (cx, cy, rx) in enumerate(charcos): g += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{rx * .15:.0f}" fill="#05060f" opacity=".55"/><g class="{p}-ch"><ellipse cx="{cx}" cy="{cy - 2}" rx="{rx * .95:.0f}" ry="{rx * .125:.0f}" fill="{refl or PAL[pal]["sky"][2]}" opacity=".5"/><path d="M{cx - rx * .6:.0f} {cy - 4} l{rx * .7:.0f} 0 M{cx - rx * .1:.0f} {cy + 5} l{rx * .5:.0f} 0" stroke="{br}" stroke-width="4" stroke-linecap="round" opacity=".7"/></g>'
    return g
def CALLE_G(p, pal="g_noche", seed=3, base=1480, casas=None, moon_xy=None, sun_xy=None, hill=(1.0, 0), stars_n=80, charcos=((250, 1690, 170), (800, 1830, 210)), fogs=True, ay=0):
    """calle de Guayaquil antiguo en alzado: cielo, cerro Santa Ana (.ce), casas de madera con soportal, calle de tierra. casas = [dict(x=, w=, v=, lit=…)] → ids {p}a, {p}b…"""
    c = GQ[pal]; s = defs(p, pal) + sky(p, pal) + (stars(p, seed, stars_n, 760) if stars_n and pal != "g_alba" else "")
    if moon_xy: s += moon(p, *moon_xy)
    if sun_xy: s += sun(p, *sun_xy)
    s += wisps(p, seed + 9, [240, 380, 520], c["nb"], .14)
    if hill: s += CERRO(p, base - 640, pal, seed + 1, hill[1], hill[0])
    for q, k in enumerate(casas if casas is not None else [dict(x=-120, w=520, v=0, lit=(1,)), dict(x=440, w=460, v=1, lit=()), dict(x=944, w=400, v=2, lit=(0,))]): k = dict(k); s += CASAG(f"{p}{'abcdef'[q]}", p, k.pop("x"), base, k.pop("w"), pal, **k)
    s += TIERRAG(p, base - 2, pal, 540, seed, charcos) + f'<path d="M-40 {base} L1120 {base}" stroke="{c["po"]}" stroke-width="12" opacity=".55"/>'
    return s + (fog(p, [base - 40, base + 120], .16, c["nb"]) if fogs else "")
def CGJS(p, d, fogs=True, hill=True): return FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + (PAR(p, "ce", -9, 9, d) if hill else "") + (FOG(p, 130) if fogs else "") + FT(f".{p}-ch", {"opacity": .6}, {"opacity": 1, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .8))}, 0)
def CALLEJON(p, pal="g_noche", vy=1120, cam=1.7, F=1000, half=2.5, seed=2, lit=((1, -1), (2, 1)), lamps=((1, 1),), zfar=26, moon_xy=None, stars_n=90, hill=True, fogs=True, charcos=((330, .2), (720, .42)), dark=0):
    """callejón en fuga: casas de madera con el piso alto volado sobre el soportal, postes a los dos lados, tierra con charcos y faroles colgados del alero. Punto de fuga (540, vy). Suelo a la profundidad Z: y = vy + F·cam/Z.
    lit = {(tramo, lado)} con ventanas altas encendidas (.{p}-vl{tramo}{L|R}); lamps = {(tramo, lado)} faroles (.{p}-fz)"""
    c = GQ[pal]; r = R(seed); vx = 540
    pr = lambda X, Y, Z: (vx + F * X / Z, vy + F * (cam - Y) / Z)
    def q(pts, fill, ex=""): return '<path d="M' + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts) + f'Z" fill="{fill}" {ex}/>'
    s = defs(p, pal) + sky(p, pal) + (stars(p, seed + 3, stars_n, vy - 200) if stars_n else "") + (moon(p, *moon_xy) if moon_xy else "")
    if hill: s += CERRO(p, vy + 30, pal, seed + 2, 0, .72, 18)
    s += TIERRAG(p, vy + F * cam / zfar - 3, pal, vx, seed, [(cx, vy + (1930 - vy) * (.25 + f), 60 + 260 * f) for cx, f in charcos])
    segs = []; z = 1.15
    while z < zfar: segs.append(z); z += 2.3 + z * .12
    for side in (-1, 1):
        X, Xi = side * half, side * (half + 1.1); L = "L" if side < 0 else "R"
        for k in range(len(segs) - 1, -1, -1):
            a = segs[k]; b = segs[k + 1] if k + 1 < len(segs) else zfar; h2 = 5.7 + r.uniform(-.3, .8); w = c["w"][(k + (side > 0)) % 3]
            fade = min(.62, .1 + b * .022)
            s += q([pr(Xi, 0, a), pr(Xi, 0, b), pr(Xi, 2.9, b), pr(Xi, 2.9, a)], c["so"]) + q([pr(Xi, 0, a), pr(Xi, 0, b), pr(Xi, 2.9, b), pr(Xi, 2.9, a)], w, 'opacity=".28"')
            za, zb = a + (b - a) * .36, a + (b - a) * .58; s += q([pr(Xi, 0, za), pr(Xi, 0, zb), pr(Xi, 2.1, zb), pr(Xi, 2.1, za)], "#080916")
            s += q([pr(X, 0, a), pr(X, 0, b), pr(Xi, 0, b), pr(Xi, 0, a)], c["so"], 'opacity=".55"') + q([pr(X, 2.9, a), pr(X, 2.9, b), pr(Xi, 2.9, b), pr(Xi, 2.9, a)], "#07081a")
            s += q([pr(X, 2.8, a), pr(X, 2.8, b), pr(X, h2, b), pr(X, h2, a)], w)
            for yy in (3.3, 3.8, 4.3, 4.8, 5.3): (x0, y0), (x1, y1) = pr(X, yy, a), pr(X, yy, b); s += f'<path d="M{x0:.0f} {y0:.0f} L{x1:.0f} {y1:.0f}" stroke="#000" stroke-width="{max(1, 8 / a):.1f}" opacity=".18"/>'
            on = (k, side) in lit
            for f0 in (.16, .58):
                z0, z1 = a + (b - a) * f0, a + (b - a) * (f0 + .24); wq = [pr(X, 3.5, z0), pr(X, 3.5, z1), pr(X, 4.9, z1), pr(X, 4.9, z0)]
                s += q(wq, "#0a0b1e") + (q(wq, c["lz"], f'class="{p}-vl{k}{L}" opacity=".92"') if on else "")
                for yy in range(1, 9): (x0, y0), (x1, y1) = pr(X, 3.5 + yy * .155, z0), pr(X, 3.5 + yy * .155, z1); s += f'<path d="M{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f}" stroke="{c["ch"]}" stroke-width="{max(1, 9 / z0):.1f}"/>'
            (x0, y0), (x1, y1) = pr(X, 2.86, a), pr(X, 2.86, b); s += f'<path d="M{x0:.0f} {y0:.0f} L{x1:.0f} {y1:.0f}" stroke="{c["po"]}" stroke-width="{max(2, 22 / a):.1f}"/>'
            s += q([pr(X, h2, a), pr(X, h2, b), pr(X - side * .5, h2 - .1, b), pr(X - side * .5, h2 - .1, a)], c["te"]) + q([pr(X, h2, a), pr(X, h2, b), pr(X + side * .3, h2 + .7, b), pr(X + side * .3, h2 + .7, a)], c["te"])
            (x0, y0), (x1, y1) = pr(X - side * .5, h2 - .1, a), pr(X - side * .5, h2 - .1, b); s += f'<path d="M{x0:.0f} {y0:.0f} L{x1:.0f} {y1:.0f}" stroke="{c["tf"]}" stroke-width="{max(1.5, 13 / a):.1f}" opacity=".6"/>'
            s += q([pr(X, 0, a), pr(X, 0, b), pr(X, h2, b), pr(X, h2, a)], c["nb"], f'opacity="{fade * .22:.3f}"')
            for f0 in (.04, .52):
                z0 = a + (b - a) * f0; (x0, y0), (_, y1) = pr(X, 0, z0), pr(X, 2.86, z0); wp = 190 / z0 * .62; s += f'<rect x="{x0 - wp / 2:.1f}" y="{y1:.1f}" width="{wp:.1f}" height="{y0 - y1:.1f}" fill="{c["po"]}"/><rect x="{x0 + (0 if side < 0 else -wp / 2):.1f}" y="{y1:.1f}" width="{wp / 2:.1f}" height="{y0 - y1:.1f}" fill="#000" opacity=".28"/>'
            if (k, side) in lamps:
                z0 = a + (b - a) * .3; x0, y0 = pr(X - side * .55, 2.8, z0); u = 3.2 / z0
                s += f'<path d="M{x0:.0f} {y0 - 40 * u:.0f} L{x0:.0f} {y0:.0f}" stroke="{c["po"]}" stroke-width="{3 * u:.1f}"/>' + glowc(p, round(x0), round(y0 + 26 * u), round(230 * u), c["lz"], .75, 30 + k * 2 + (side > 0), "fz") + f'<path d="M{x0 - 20 * u:.0f} {y0 + 6 * u:.0f} L{x0:.0f} {y0 - 12 * u:.0f} L{x0 + 20 * u:.0f} {y0 + 6 * u:.0f}Z" fill="{c["so"]}"/><rect x="{x0 - 14 * u:.0f}" y="{y0 + 6 * u:.0f}" width="{28 * u:.0f}" height="{38 * u:.0f}" fill="#fff0c0"/><rect x="{x0 - 17 * u:.0f}" y="{y0 + 43 * u:.0f}" width="{34 * u:.0f}" height="{7 * u:.0f}" fill="{c["so"]}"/>'
    if dark: s += DARK(dark, "#03040e")
    return s + (fog(p, [vy + 60, vy + 190], .22, c["nb"]) if fogs else "")
def CJJS(p, d, fogs=True, hill=True, lamp=True): return (PAR(p, "ce", -5, 5, d) if hill else "") + (FOG(p, 120) if fogs else "") + (FLK(f".{p}-fz", d, .55, .85, .16, 4) if lamp else "") + FT(f".{p}-ch", {"opacity": .6}, {"opacity": 1, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .8))}, 0)
def ZY(z, vy=1120, cam=1.7, F=1000): return vy + F * cam / z

# ---------------------------------------------------------------- el cementerio y el puesto de flores
PIE = {"g_noche": ("#9a9ed2", "#5d6198", "#30335f"), "g_muer": ("#93a08c", "#5a6a5e", "#2b3530"), "g_amb": ("#e6b88c", "#a06c4a", "#4c2a20"), "g_alba": ("#f6f1ec", "#bcb6ba", "#7c7682"), "g_hoy": ("#a89ae0", "#6458a0", "#322a60")}
def tumba(x, y, s, k, pal="g_noche", cls=None):
    """k = 0 cruz de piedra · 1 lápida redonda · 2 mausoleo blanco con frontón · 3 cruz de palo · 4 obelisco. base en (x,y)"""
    a, b, c = PIE[pal]
    g = f'<g transform="translate({x},{y}) scale({s})"><g' + (f' class="{cls}"' if cls else "") + '><ellipse cx="0" cy="4" rx="86" ry="10" fill="#000" opacity=".35"/>'
    if k == 0: g += f'<rect x="-46" y="-34" width="92" height="36" fill="{b}"/><rect x="-14" y="-210" width="28" height="178" fill="{a}"/><rect x="-58" y="-166" width="116" height="28" fill="{a}"/><path d="M4 -210 h10 v178 h-10Z M14 -166 h44 v28 h-44Z" fill="{c}" opacity=".45"/>'
    elif k == 1: g += f'<path d="M-54 0 L-54 -106 C-54 -160 54 -160 54 -106 L54 0Z" fill="{a}"/><path d="M22 -142 C44 -134 54 -122 54 -106 L54 0 L26 0Z" fill="{c}" opacity=".4"/><path d="M-30 -86 L30 -86 M-30 -62 L18 -62" stroke="{c}" stroke-width="6" stroke-linecap="round"/><path d="M0 -132 l0 28 M-10 -122 l20 0" stroke="{c}" stroke-width="6"/>'
    elif k == 2: g += f'<rect x="-96" y="-190" width="192" height="192" fill="{a}"/><path d="M-114 -188 L0 -262 L114 -188Z" fill="{b}"/><path d="M-90 -194 L0 -250 L90 -194Z" fill="{a}"/><rect x="-32" y="-130" width="64" height="132" fill="{c}"/><path d="M-32 -130 Q0 -170 32 -130Z" fill="{c}"/><rect x="-84" y="-184" width="22" height="186" fill="{b}"/><rect x="62" y="-184" width="22" height="186" fill="{b}"/><path d="M0 -262 l0 -54 M-18 -298 l36 0" stroke="{a}" stroke-width="10"/><rect x="40" y="-186" width="56" height="188" fill="{c}" opacity=".25"/>'
    elif k == 3: g += f'<path d="M-70 4 Q0 -36 70 4Z" fill="{c}"/><rect x="-9" y="-176" width="18" height="168" fill="#7a5a44"/><rect x="-46" y="-136" width="92" height="16" fill="#7a5a44"/><path d="M3 -176 h6 v168 h-6Z" fill="#000" opacity=".3"/>'
    else: g += f'<rect x="-44" y="-40" width="88" height="42" fill="{b}"/><path d="M-26 -40 L-16 -236 L0 -262 L16 -236 L26 -40Z" fill="{a}"/><path d="M4 -258 L16 -236 L26 -40 L8 -40Z" fill="{c}" opacity=".45"/>'
    return g + '</g></g>'
def CAMPOS(p, y, pal="g_noche", seed=4, n=9, x0=-20, x1=1100, s=1.0, rows=2, cls="cmp"):
    """tumbas blancas en hileras (las de atrás, más chicas y más altas). Clase .{p}-{cls}{fila}"""
    r = R(seed); g = ""
    for row in range(rows):
        z = s * (.62 + .38 * row / max(1, rows - 1)) if rows > 1 else s; yy = y - (rows - 1 - row) * 92 * s; m = n + (rows - 1 - row) * 2
        g += f'<g class="{p}-{cls}{row}">' + "".join(tumba(round(x0 + (x1 - x0) * (k + .5) / m + r.randint(-22, 22)), round(yy + r.randint(-8, 8)), round(z * r.uniform(.85, 1.1), 2), r.choice((0, 1, 2, 0, 1, 4, 3)), pal) for k in range(m)) + '</g>'
        if row < rows - 1: g += f'<rect x="-60" y="{yy - 10:.0f}" width="1200" height="110" fill="{GQ[pal]["nb"]}" opacity=".07"/>'
    return g
def REJAC(p, x, y, s=1.0, pal="g_noche", open_=1.0, wall=700, urn=True, lamp=True, back=""):
    """la puerta del cementerio: dos pilares blancos con copa, arco de hierro con cruz y dos hojas de lanzas ({p}-gL/{p}-gR: scaleX 1 = cerradas, .14 = abiertas). `back` se pinta detrás de las hojas. base centro en (x,y); ≈ 560 × 800 a s=1"""
    a, b, c = PIE[pal]; ir = "#14142a" if pal != "g_amb" else "#2a140e"; hi = GQ[pal]["ce"][1]
    g = f'<g transform="translate({x},{y}) scale({s})">{back}'
    for sd in (-1, 1):
        x0 = sd * 190; g += f'<g transform="translate({x0},0)"><g id="{p}-g{"L" if sd < 0 else "R"}"' + (f' transform="scale({open_},1)"' if open_ != 1 else "") + '>'
        for k in range(8):
            bx = -sd * (10 + k * 24); h = 396 + 70 * math.sin(k / 7 * 1.5); g += f'<path d="M{bx} 0 L{bx} {-h:.0f}" stroke="{ir}" stroke-width="10"/><path d="M{bx - 9} {-h + 4:.0f} L{bx} {-h - 36:.0f} L{bx + 9} {-h + 4:.0f}Z" fill="{ir}"/><path d="M{bx - 4} 0 L{bx - 4} {-h:.0f}" stroke="{hi}" stroke-width="2" opacity=".7"/>'
        for yy in (-26, -210, -372): g += f'<rect x="{min(0, -sd * 186)}" y="{yy}" width="186" height="12" fill="{ir}"/><path d="M{min(0, -sd * 186)} {yy} l186 0" stroke="{hi}" stroke-width="2" opacity=".6"/>'
        g += "".join(f'<circle cx="{-sd * (34 + k * 48)}" cy="-290" r="20" stroke="{ir}" stroke-width="7" fill="none"/>' for k in range(3)) + '</g></g>'
    g += f'<path d="M-190 -520 C-150 -700 150 -700 190 -520" stroke="{ir}" stroke-width="14" fill="none"/><path d="M-190 -480 C-140 -640 140 -640 190 -480" stroke="{ir}" stroke-width="10" fill="none"/><path d="M-190 -526 C-150 -706 150 -706 190 -526" stroke="{hi}" stroke-width="3" fill="none" opacity=".7"/>' + "".join(f'<path d="M{q * 60} {-590 + abs(q) * 14} L{q * 66} {-650 + abs(q) * 20}" stroke="{ir}" stroke-width="7"/>' for q in (-2, -1, 0, 1, 2)) + f'<path d="M0 -650 l0 -118 M-36 -730 l72 0" stroke="{ir}" stroke-width="16"/><path d="M-6 -650 l0 -118" stroke="{hi}" stroke-width="3" opacity=".8"/>'
    for sd in (-1, 1):
        w0 = sd * 238; g += f'<rect x="{min(w0, w0 + sd * wall)}" y="-300" width="{wall}" height="300" fill="{b}"/><rect x="{min(w0, w0 + sd * wall)}" y="-322" width="{wall}" height="26" fill="{a}"/><rect x="{min(w0, w0 + sd * wall)}" y="-296" width="{wall}" height="14" fill="#000" opacity=".25"/><rect x="{min(w0, w0 + sd * wall)}" y="-46" width="{wall}" height="46" fill="{c}" opacity=".6"/>' + "".join(f'<path d="M{w0 + sd * q} {-280 + (q * 7) % 60} q{sd * 12} 60 {sd * -6} 130" stroke="{c}" stroke-width="5" fill="none" opacity=".35"/>' for q in range(90, wall, 130))
        g += f'<rect x="{w0 - 52}" y="-560" width="104" height="560" fill="{a}"/><rect x="{w0 + 14}" y="-560" width="38" height="560" fill="{c}" opacity=".38"/><rect x="{w0 - 66}" y="-592" width="132" height="36" fill="{a}"/><rect x="{w0 - 66}" y="-562" width="132" height="10" fill="#000" opacity=".25"/><rect x="{w0 - 64}" y="-50" width="128" height="50" fill="{b}"/><rect x="{w0 - 34}" y="-500" width="68" height="380" fill="none" stroke="{b}" stroke-width="6"/>'
        if urn: g += f'<path d="M{w0 - 24} -592 L{w0 + 24} -592 L{w0 + 14} -612 C{w0 + 48} -640 {w0 + 40} -672 {w0 + 24} -680 L{w0 - 24} -680 C{w0 - 40} -672 {w0 - 48} -640 {w0 - 14} -612Z" fill="{a}"/><path d="M{w0 + 4} -612 C{w0 + 48} -640 {w0 + 40} -672 {w0 + 24} -680 L{w0 + 6} -680Z" fill="{c}" opacity=".4"/><rect x="{w0 - 32}" y="-692" width="64" height="14" rx="5" fill="{a}"/>'
        if lamp: g += glowc(p, w0, -440, 210, GQ[pal]["lz"], .55, 60 + sd, "fz") + f'<path d="M{w0 - 20} -462 L{w0} -484 L{w0 + 20} -462Z" fill="{ir}"/><rect x="{w0 - 15}" y="-462" width="30" height="42" fill="#fff0c0"/><path d="M{w0 - 15} -462 v42 M{w0 + 15} -462 v42 M{w0 - 20} -418 h40" stroke="{ir}" stroke-width="5"/>'
    return g + '</g>'
def BALDE(p, k, x, y, s=1.0, kind="n", full=True, wilt=False, col=("#8a94a8", "#5c6478")):
    """balde de latón con flores: n = varas de nardo · v = violetas. Las flores van en .{p}-bk{k} (quítalas con opacity/y)"""
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if full:
        g += f'<g class="{p}-bk{k}">'
        if kind == "n": g += "".join(vara_nardo(dx, -66, z, rot, 170, wilt) for dx, z, rot in ((-26, .9, -16), (26, .92, 15), (-8, 1.05, -4), (12, .98, 6), (0, .8, 1)))
        else: g += "".join(ramito(dx, dy, z, rot, wilt) for dx, dy, z, rot in ((-34, -96, .62, -18), (34, -98, .62, 16), (0, -118, .7, 0), (-4, -76, .6, 4)))
        g += '</g>'
    return g + f'<path d="M-54 -88 L54 -88 L42 0 L-42 0Z" fill="{col[0]}"/><path d="M14 -88 L54 -88 L42 0 L12 0Z" fill="{col[1]}"/><ellipse cx="0" cy="-88" rx="54" ry="10" fill="{col[1]}"/>' + ("" if full else '<ellipse cx="0" cy="-87" rx="46" ry="7" fill="#1a1c28"/>') + f'<path d="M-50 -62 L50 -62 M-46 -26 L46 -26" stroke="#fff" stroke-width="3" opacity=".25"/></g>'
def PUESTO(p, x, y, s=1.0, pal="g_amb", full=(1, 1, 1, 1), toldo=("#efe0c4", "#7a4fa8"), lamp=True, front=""):
    """el puesto de flores del ciego: mesa con mantel y cuatro baldes, toldo de rayas y farol. Base centro en (x,y); ≈ 560 × 640. Devuelve (atrás, delante): pinta al ciego entre los dos"""
    dim = {"g_noche": .42, "g_muer": .5, "g_amb": .08, "g_alba": 0, "g_hoy": .3}[pal]
    b = f'<g transform="translate({x},{y}) scale({s})"><rect x="-272" y="-600" width="16" height="600" fill="#6a4a34"/><rect x="256" y="-600" width="16" height="600" fill="#6a4a34"/></g>'
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if lamp: g += glowc(p, 214, -430, 330, "#ffc46a", .6, 70, "fz") + '<path d="M214 -548 L214 -470" stroke="#3a2418" stroke-width="5"/><path d="M190 -462 L214 -486 L238 -462Z" fill="#3a2418"/><rect x="196" y="-462" width="36" height="50" fill="#fff0c0"/><path d="M196 -462 v50 M232 -462 v50 M190 -410 h48" stroke="#3a2418" stroke-width="6"/>'
    g += '<path d="M-280 -214 L280 -214 L262 0 L-262 0Z" fill="#e8dcc4"/><path d="M-280 -214 L280 -214 L278 -190 L-278 -190Z" fill="#000" opacity=".16"/>' + "".join(f'<path d="M{q} -200 Q{q + 12} -100 {q - 4} 0" stroke="#000" stroke-width="7" fill="none" opacity=".1"/>' for q in range(-220, 260, 74)) + '<path d="M-264 -40 ' + "q22 20 44 0 " * 12 + '" stroke="#7a4fa8" stroke-width="7" fill="none" opacity=".7"/><rect x="-290" y="-232" width="580" height="24" rx="6" fill="#7a5438"/>'
    for k, (bx, kd) in enumerate(((-202, "n"), (-72, "v"), (64, "n"), (198, "v"))): g += BALDE(p, k, bx, -230, .98, kd, bool(full[k]))
    n = 8; w = 600 / n; g += "".join(f'<path d="M{-300 + q * w:.0f} -560 L{-300 + (q + 1) * w:.0f} -560 L{-270 + (q + 1) * w * .9:.0f} -664 L{-270 + q * w * .9:.0f} -664Z" fill="{toldo[q % 2]}"/><path d="M{-300 + q * w:.0f} -562 h{w:.0f} v22 a{w / 2:.0f} 24 0 0 1 {-w:.0f} 0Z" fill="{toldo[q % 2]}"/>' for q in range(n)) + '<rect x="-300" y="-566" width="600" height="9" fill="#000" opacity=".22"/>'
    if dim: g += f'<path d="M-300 -664 L300 -664 L300 0 L-300 0Z" fill="#0a0c24" opacity="{dim * .5}"/>'
    return b, g + front + '</g>'

# ---------------------------------------------------------------- gente
def _parp(sk="#a8704c", dk="#5a3624"):
    """los ojos del ciego: párpados cerrados en calma (tapan los ojos del rig)"""
    return "".join(f'<ellipse cx="{sx * 17}" cy="-2" rx="15" ry="17.5" fill="{sk}"/><path d="M{sx * 17 - 13} 2 Q{sx * 17} 13 {sx * 17 + 13} 2" stroke="{dk}" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M{sx * 17 - 11} -9 Q{sx * 17} -15 {sx * 17 + 11} -9" stroke="{dk}" stroke-width="2" fill="none" opacity=".45"/>' for sx in (-1, 1))
CIK = "#a8704c"
def CIEGO(i, p, x=0, y=0, s=1.0, face="front", tint=None, flip=1, state="calm", **kw):
    """el ciego que vende flores: pelo y barba blancos, ojos cerrados, camisa cruda, chaleco verde oscuro y un ramito de violetas en el ojal. Sin sombrero (así se distingue de sus amigos)"""
    be = '<path d="M-44 6 C-46 44 -26 70 0 72 C26 70 46 44 44 6 C36 26 24 24 18 20 Q0 12 -18 20 C-24 24 -36 26 -44 6Z" fill="#f4f1ea"/><path d="M-10 32 Q0 38 10 32" stroke="#7a4030" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M-26 40 Q-20 56 -8 62 M26 40 Q20 56 8 62" stroke="#c8c2b8" stroke-width="3" fill="none"/>'
    hx = kw.pop("hext", "") if face == "front" else ""; bx = kw.pop("bext", "")
    k = dict(kind="man", face=face, state=state, hat=False, skin=CIK, hair="#f1efe9", shirt="#e8dcc4", pants="#4a4038", vest="#3e5a48", flip=flip, tint=tint, bext=(violeta(-26, -192, .42, -10) + violeta(-34, -182, .36, 20) if face == "front" else "") + bx, hext=(_parp(CIK) + be if face == "front" else "") + hx); k.update(kw); return person(i, p, x, y, s, **k)
CINTAS = ("#d8402f", "#2f86d8", "#f0b83a")
def _cinta_h(c): return f'<path d="M-49 -53 L49 -53 L48 -38 Q0 -30 -48 -38Z" fill="{c}"/><path d="M-49 -53 L49 -53" stroke="#fff" stroke-width="2.4" opacity=".4"/>'
def AMI(i, p, x=0, y=0, s=1.0, k=0, face="front", state="calm", flip=1, tint=None, **kw):
    """los tres amigos del ciego: sombrero de paja toquilla con cinta roja, azul o amarilla (k = 0, 1, 2)"""
    a = (dict(shirt="#f1e8d6", vest="#7a3a30", pants="#4a3a34", skin="#b5805c", mustache=True), dict(shirt="#dfe8ee", vest="#2f4a6e", pants="#3a3e4c", skin="#8d5c3e"), dict(shirt="#f4e6c8", scarf="#c8862a", pants="#5a4a3a", skin="#c08a62", mustache=True, hair="#3a2418"))[k % 3]
    d = dict(kind="man", face=face, state=state, hat=True, flip=flip, tint=tint, **a); d["hext"] = _cinta_h(CINTAS[k % 3]) + kw.pop("hext", ""); d.update(kw); return person(i, p, x, y, s, **d)
def TOQUILLA(x, y, s=1.0, rot=0, k=0, i=None):
    """sombrero de paja toquilla suelto (cinta de color k). centro del ala en (x,y)"""
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g' + (f' id="{i}"' if i else "") + f'><ellipse cx="0" cy="0" rx="86" ry="18" fill="#cdb07a"/><path d="M-48 -2 Q-50 -52 0 -54 Q50 -52 48 -2Z" fill="#e6cc9c"/><path d="M-30 -46 Q-4 -58 28 -48" stroke="#fff" stroke-opacity=".5" stroke-width="5" fill="none"/><path d="M-49 -19 L49 -19 L48 -3 Q0 6 -48 -3Z" fill="{CINTAS[k % 3]}"/><ellipse cx="0" cy="0" rx="86" ry="18" fill="none" stroke="#a8884e" stroke-width="3"/></g></g>'
CAPAS = (("#5a2430", "#8a3a44", "#d8402f"), ("#24405a", "#3a6284", "#e8e0d0"), ("#3e4a2a", "#64743e", "#f0b83a"))
def _chamb(k, back=False):
    c = CAPAS[k % 3]; f = f'<path d="M34 -62 C70 -110 112 -104 124 -76 C100 -84 76 -70 46 -50Z" fill="{c[2]}"/><path d="M42 -58 C70 -90 96 -96 116 -82" stroke="#fff" stroke-width="3" fill="none" opacity=".5"/>'
    return f + f'<path d="M-100 -30 Q-60 -52 0 -52 Q60 -52 100 -36 Q70 -14 0 -14 Q-70 -12 -100 -30Z" fill="#1c1626"/><path d="M-50 -40 Q-54 -92 0 -94 Q54 -92 50 -40Z" fill="#2a2236"/><path d="M-51 -54 Q0 -42 51 -54 L50 -40 Q0 -28 -50 -40Z" fill="{c[1]}"/><path d="M-100 -30 Q-60 -52 0 -52 Q60 -52 100 -36" stroke="#7a6a9c" stroke-width="3" fill="none" opacity=".6"/>'
def _capa(k, back=False):
    c = CAPAS[k % 3]
    if back: return f'<path d="M-46 -230 Q0 -246 46 -230 C70 -170 84 -90 88 -30 Q44 -14 0 -20 Q-44 -14 -88 -30 C-84 -90 -70 -170 -46 -230Z" fill="{c[0]}"/><path d="M-20 -232 Q-34 -120 -42 -22 M22 -232 Q36 -120 44 -22" stroke="#000" stroke-width="6" fill="none" opacity=".25"/><path d="M-46 -230 C-70 -170 -84 -90 -88 -30" stroke="{c[1]}" stroke-width="5" fill="none"/>'
    return f'<path d="M-46 -230 Q-20 -238 -10 -232 C-34 -170 -48 -90 -52 -18 Q-74 -18 -90 -30 C-84 -100 -70 -176 -46 -230Z" fill="{c[0]}"/><path d="M46 -230 Q20 -238 10 -232 C34 -170 48 -90 52 -18 Q74 -18 90 -30 C84 -100 70 -176 46 -230Z" fill="{c[0]}"/><path d="M-10 -232 C-34 -170 -48 -90 -52 -18 M10 -232 C34 -170 48 -90 52 -18" stroke="{c[1]}" stroke-width="5" fill="none"/><circle cx="0" cy="-226" r="7" fill="#e8c98a"/>'
def TUN(i, p, x=0, y=0, s=1.0, k=0, face="front", state="calm", flip=1, tint=None, hat=True, **kw):
    """los tunantes de hace tres siglos: capa y chambergo con pluma (k = 0, 1, 2)"""
    a = (dict(shirt="#efe6d6", pants="#2c2434", skin="#c08a62", mustache=True, hair="#1a1410"), dict(shirt="#e4dcd0", pants="#30303e", skin="#a8704c", mustache=True, hair="#3a2418"), dict(shirt="#f0e4cc", pants="#33302a", skin="#d0a07a", hair="#5a3418"))[k % 3]
    d = dict(kind="man", face=face, state=state, hat=False, flip=flip, tint=tint, **a); d["hext"] = kw.pop("hext", "") + (_chamb(k) if hat else ""); d["bext"] = _capa(k, face == "back") + kw.pop("bext", ""); d.update(kw); return person(i, p, x, y, s, **d)
def CHAMBERGO(x, y, s=1.0, rot=0, k=0, i=None): return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g' + (f' id="{i}"' if i else "") + f'><g transform="translate(0,32)">{_chamb(k)}</g></g></g>'
def BASTON(x, y, s=1.0, rot=0, L=330): return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><path d="M0 {L} L0 0 Q0 -26 24 -26 Q44 -24 40 -6" stroke="#8a5e3a" stroke-width="13" fill="none" stroke-linecap="round"/><path d="M-4 {L} L-4 6" stroke="#fff" stroke-width="3" opacity=".25"/></g>'
def LINTERNA(p, i, x, y, s=1.0, k=40, col="#ffc46a", cls="fz"):
    """farol de mano: cuelga de (x,y); {i} se mece"""
    return f'<g transform="translate({x},{y}) scale({s})"><g id="{i}">{glowc(p, 0, 58, 240, col, .7, k, cls)}<path d="M-14 26 Q0 -6 14 26" stroke="#2a1c18" stroke-width="5" fill="none"/><path d="M-24 34 L0 14 L24 34Z" fill="#2a1c18"/><rect x="-19" y="34" width="38" height="48" rx="3" fill="#fff0c0"/><path d="M-19 34 v48 M0 34 v48 M19 34 v48" stroke="#2a1c18" stroke-width="4"/><rect x="-24" y="80" width="48" height="10" rx="3" fill="#2a1c18"/></g></g>'

# ---------------------------------------------------------------- piezas sueltas
def TABERNA(p, seed=5, wall=("#3a2430", "#1e1220"), lampx=540):
    """la cantina por dentro: pared de tablas, repisa con botellas y farol de techo (.{p}-fz)"""
    r = R(seed); g = f'<linearGradient id="{p}-tw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{wall[1]}"/><stop offset=".6" stop-color="{wall[0]}"/><stop offset="1" stop-color="{wall[1]}"/></linearGradient><rect x="-40" width="1160" height="1920" fill="url(#{p}-tw)"/>' + "".join(f'<path d="M{q} 0 L{q} 1920" stroke="#000" stroke-width="5" opacity=".25"/>' for q in range(40, 1120, 92))
    for yy in (700, 980):
        g += f'<rect x="-40" y="{yy}" width="1160" height="22" fill="#6a4434"/><rect x="-40" y="{yy + 20}" width="1160" height="12" fill="#000" opacity=".35"/>'; x = 30
        while x < 1060:
            h = r.randint(90, 160); w = r.randint(34, 52); c = r.choice(("#3f6a58", "#7a4a34", "#5a4a7a", "#8a6a3a", "#3a5a7a")); g += f'<path d="M{x} {yy} L{x} {yy - h * .6:.0f} Q{x} {yy - h * .72:.0f} {x + w * .34:.0f} {yy - h * .78:.0f} L{x + w * .34:.0f} {yy - h} L{x + w * .66:.0f} {yy - h} L{x + w * .66:.0f} {yy - h * .78:.0f} Q{x + w} {yy - h * .72:.0f} {x + w} {yy - h * .6:.0f} L{x + w} {yy}Z" fill="{c}" opacity=".8"/><path d="M{x + 7} {yy - 8} L{x + 7} {yy - h * .56:.0f}" stroke="#fff" stroke-width="4" opacity=".25"/>'; x += w + r.randint(8, 60)
    return g + glowc(p, lampx, 520, 760, "#ffb35a", .55, 80, "fz") + f'<path d="M{lampx} 0 L{lampx} 440" stroke="#1a0f12" stroke-width="7"/><path d="M{lampx - 46} 470 L{lampx} 430 L{lampx + 46} 470Z" fill="#1a0f12"/><rect x="{lampx - 32}" y="470" width="64" height="84" rx="4" fill="#fff0c0"/><path d="M{lampx - 32} 470 v84 M{lampx} 470 v84 M{lampx + 32} 470 v84" stroke="#1a0f12" stroke-width="7"/><rect x="{lampx - 42}" y="552" width="84" height="14" rx="4" fill="#1a0f12"/>'
def JARRA(i, x, y, s=1.0, foam=True): return f'<g transform="translate({x},{y}) scale({s})"><g id="{i}"><path d="M40 -76 q44 0 40 36 q-4 30 -42 26" stroke="#a8b0c0" stroke-width="12" fill="none"/><path d="M-42 -92 L42 -92 L38 0 L-38 0Z" fill="#8a94a8"/><path d="M12 -92 L42 -92 L38 0 L12 0Z" fill="#5c6478"/><path d="M-34 -80 L-30 -10" stroke="#fff" stroke-width="6" opacity=".35"/>' + ('<path d="M-46 -90 q6 -26 24 -18 q10 -20 28 -6 q22 -12 34 6 q14 4 6 20Z" fill="#fff6e4"/>' if foam else '<ellipse cx="0" cy="-92" rx="42" ry="8" fill="#3a2a24"/>') + '</g></g>'
def RETICULA(p, route, w=92, seed=6, pal="g_noche"):
    """los callejones vistos desde el cielo: manzanas de techos de teja; route = [(x,y)…] camino por las calles"""
    c = GQ[pal]; r = R(seed); g = '<rect x="-60" y="-60" width="1200" height="2040" fill="#46487e"/>' + "".join(f'<ellipse cx="{r.randint(0, 1080)}" cy="{r.randint(0, 1920)}" rx="{r.randint(14, 60)}" ry="{r.randint(5, 14)}" fill="#5a5c96" opacity=".6"/>' for _ in range(60))
    xs = (-150, 118, 420, 700, 960, 1230); ys = (-190, 120, 430, 700, 1010, 1290, 1600, 1860, 2140)
    for a, b in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            X0, X1, Y0, Y1 = a + w / 2, b - w / 2, y0 + w / 2, y1 - w / 2; hor = r.random() < .5; t = c["te"]; n = 9
            g += f'<rect x="{X0 + 10}" y="{Y0 + 14}" width="{X1 - X0}" height="{Y1 - Y0}" fill="#000" opacity=".45"/><rect x="{X0}" y="{Y0}" width="{X1 - X0}" height="{Y1 - Y0}" fill="{t}"/>'
            if hor: g += f'<rect x="{X0}" y="{Y0}" width="{X1 - X0}" height="{(Y1 - Y0) / 2:.0f}" fill="{c["tf"]}" opacity=".22"/>' + "".join(f'<path d="M{X0 + (X1 - X0) * k / n:.0f} {Y0} V{Y1}" stroke="{c["tf"]}" stroke-width="6" opacity=".25"/>' for k in range(1, n)) + f'<path d="M{X0} {(Y0 + Y1) / 2:.0f} H{X1}" stroke="{c["tf"]}" stroke-width="9" opacity=".8"/>'
            else: g += f'<rect x="{X0}" y="{Y0}" width="{(X1 - X0) / 2:.0f}" height="{Y1 - Y0}" fill="{c["tf"]}" opacity=".22"/>' + "".join(f'<path d="M{X0} {Y0 + (Y1 - Y0) * k / n:.0f} H{X1}" stroke="{c["tf"]}" stroke-width="6" opacity=".25"/>' for k in range(1, n)) + f'<path d="M{(X0 + X1) / 2:.0f} {Y0} V{Y1}" stroke="{c["tf"]}" stroke-width="9" opacity=".8"/>'
    return g
def SOMBRI_C(i, s=1.0):
    """la sombrilla vista desde arriba (origen en el centro)"""
    n = 8; R0 = 62; P = [(R0 * math.cos(2 * math.pi * k / n), R0 * math.sin(2 * math.pi * k / n)) for k in range(n)]
    return f'<g transform="scale({s})"><g id="{i}"><circle r="{R0 + 9}" fill="#000" opacity=".35" cx="6" cy="8"/>' + "".join(f'<path d="M0 0 L{a[0]:.0f} {a[1]:.0f} Q{(a[0] + b[0]) * .55:.0f} {(a[1] + b[1]) * .55:.0f} {b[0]:.0f} {b[1]:.0f}Z" fill="{VES2 if k % 2 else VES}"/>' for k, (a, b) in enumerate(zip(P, P[1:] + P[:1]))) + "".join(f'<circle cx="{a[0] * 1.02:.0f}" cy="{a[1] * 1.02:.0f}" r="6" fill="{ENC}"/>' for a in P) + '<circle r="6" fill="#e8c98a"/></g></g>'
def SOMBRE_C(i, k=0, s=1.0, straw=False):
    a, b = ("#e6cc9c", "#cdb07a") if straw else ("#2a2236", "#1c1626"); return f'<g transform="scale({s})"><g id="{i}"><circle cx="5" cy="7" r="44" fill="#000" opacity=".35"/><circle r="43" fill="{b}" stroke="{"#a8884e" if straw else "#a99ad0"}" stroke-width="5"/><circle r="25" fill="{CINTAS[k % 3] if straw else CAPAS[k % 3][1]}"/><circle r="21" fill="{a}"/>' + ("" if straw else f'<path d="M18 -8 q30 -12 40 8 q-20 4 -36 4Z" fill="{CAPAS[k % 3][2]}"/>') + '</g></g>'
def RUTAM(i, pts, t0, t1, ease="none"):
    """mueve {i}-mv por la polilínea a velocidad constante"""
    L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; T_ = sum(L); js = FT(f"#{i}-mv", {"x": pts[0][0], "y": pts[0][1]}, {"x": pts[1][0], "y": pts[1][1], "duration": round((t1 - t0) * L[0] / T_, 3), "ease": ease}, round(t0, 3)); t = t0 + (t1 - t0) * L[0] / T_
    for (b, l) in zip(pts[2:], L[1:]): js += TO(f"#{i}-mv", {"x": b[0], "y": b[1], "duration": round((t1 - t0) * l / T_, 3), "ease": ease}, round(t, 3)); t += (t1 - t0) * l / T_
    return js
def LAMPARA3(p, k, x, y, s=1.0):
    """tres siglos de alumbrado: 0 candil de aceite colgado · 1 farol de gas · 2 bombilla en poste de cemento. Luz .{p}-lz{k}"""
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if k == 0: g += f'<path d="M-9 0 L-9 -520 L9 -520 L9 0Z" fill="#6a4a3a"/><path d="M0 -500 L74 -500 M0 -440 L56 -500" stroke="#6a4a3a" stroke-width="13" stroke-linecap="round"/><path d="M66 -498 l0 30" stroke="#2a1c18" stroke-width="5"/><g class="{p}-lz0">{glowc(p, 66, -430, 240, "#ff9a3a", .85, 90, "lq")}<path d="M66 -462 q14 20 0 36 q-14 -16 0 -36Z" fill="#fff0b0"/></g><path d="M42 -468 L66 -486 L90 -468Z" fill="#2a1c18"/><path d="M46 -468 v52 M86 -468 v52 M40 -414 h52" stroke="#2a1c18" stroke-width="6"/>'
    elif k == 1: g += f'<path d="M-8 0 L-8 -480 L8 -480 L8 0Z" fill="#23283e"/><rect x="-24" y="-46" width="48" height="46" fill="#23283e"/><path d="M-34 -430 h68 M-14 -300 h28" stroke="#23283e" stroke-width="10" stroke-linecap="round"/><g class="{p}-lz1">{glowc(p, 0, -530, 270, "#ffd98a", .85, 91, "lq")}<path d="M-34 -574 L34 -574 L24 -484 L-24 -484Z" fill="#fff2c4"/></g><path d="M-34 -574 L34 -574 L24 -484 L-24 -484Z" fill="none" stroke="#23283e" stroke-width="7"/><path d="M-42 -574 L0 -620 L42 -574Z" fill="#23283e"/><path d="M0 -620 v-20" stroke="#23283e" stroke-width="7"/>'
    else: g += f'<path d="M-12 0 L-8 -680 L8 -680 L12 0Z" fill="#6e7488"/><path d="M0 -668 Q10 -720 100 -706" stroke="#6e7488" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M-120 -600 h170 M-120 -570 h170" stroke="#3a3e52" stroke-width="5"/><g class="{p}-lz2">{glowc(p, 104, -680, 300, "#d8ecff", .9, 92, "lq")}<path d="M66 -704 L142 -700 L126 -680 L82 -684Z" fill="#fff"/></g><path d="M60 -712 Q104 -734 148 -706 L142 -698 L64 -702Z" fill="#9aa2b8"/>'
    return g + '</g>'

# ---------------------------------------------------------------- movimiento
def GIRO(a, b, t, dur=.44):
    """la figura a se da la vuelta y pasa a ser b (dos vistas del mismo rig en envoltorios {a}-gi / {b}-gi centrados en x=0): se estrecha, cambia y se abre"""
    h = dur / 2
    return (FT(f"#{a}-gi", {"scaleX": 1, "opacity": 1, "svgOrigin": "0 0"}, {"scaleX": .34, "opacity": 1, "duration": h, "ease": "sine.in"}, t) + SET(f"#{a}-gi", {"opacity": 0}, round(t + h, 3))
            + FT(f"#{b}-gi", {"opacity": 0}, {"opacity": 1, "duration": .02, "ease": "none"}, round(t + h - .01, 3)) + FT(f"#{b}-gi", {"scaleX": .34, "svgOrigin": "0 0"}, {"scaleX": 1, "duration": h, "ease": "sine.out"}, round(t + h, 3)))
def GI(i, rig, hid=False): return f'<g id="{i}-gi"' + (' opacity="0"' if hid else "") + f'>{rig}</g>'
def BOB(p, d, per=.62, amp=9, t0=0.0): return FT(f"#{p}-bob", {"y": 0, "x": -amp * .5}, {"y": amp, "x": amp * .5, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per / 2)))}, t0)
def OJOS_X(i, x0, x1, t0, dur=.5): return FT(f"#{i}-eyes", {"x": x0}, {"x": x1, "duration": dur, "ease": "sine.inOut"}, t0)
def JADEO(i, d, per=.42, amp=9): return FT(f"#{i}-body", {"y": 0}, {"y": -amp, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per / 2)))}, 0) + FT(f"#{i}-head", {"y": 0}, {"y": amp * .7, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per / 2)))}, .04)
def BLINKG(sel, times, org): return "".join(FT(sel, {"scaleY": 1, "svgOrigin": org}, {"scaleY": .08, "duration": .08, "yoyo": True, "repeat": 1, "ease": "none", "immediateRender": False}, round(t, 3)) for t in times)
