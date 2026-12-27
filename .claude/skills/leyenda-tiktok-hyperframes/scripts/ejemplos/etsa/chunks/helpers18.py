# =========================================================== AYUDANTES · EP. 23 (El Carretón de la Muerte)
# Kit nuevo: el carretón (de perfil, de frente) con ruedas que giran, bultos envueltos en mantas (sin crudeza), Eustaquio el carretero, soldados de la colonia con tricornio,
# casonas coloniales con ventana de reja y postigos, la alcoba vista desde adentro con luz enfermiza por las rendijas, la fosa, Puerto Cabello, La Candelaria y la cara que se levanta.
ENF, ENF2 = "#d9e36a", "#f3f7b0"          # la luz enferma del Carretón (amarillo verdoso): color propio del episodio
TINT["peste"] = "0.92 0 0 0 0.02  0 0.86 0 0 0.015  0 0 0.62 0 0.0  0 0 0 1 0"
PAL["peste"] = dict(sky=("#1f1c14", "#5e5230", "#c0a05a"), ground="#1a160c", tint="peste")
PAL["madrug"] = dict(sky=("#03050d", "#0a1628", "#24405a"), ground="#060a12", tint="night")
PAL["colonia"] = dict(sky=("#4d9ad2", "#a6d3ea", "#ffeccb"), ground="#b59a6a", tint=None)
PAL["sol"] = dict(sky=("#6d9cc8", "#f0c9a0", "#ffe9bf"), ground="#a8946a", tint=None)
MANTAS = ("#8d8468", "#6d756c", "#9a8663", "#625d6a", "#7d6f58", "#747a80")
WOOD, WOOD2, WOODK = "#5a3d26", "#7a5636", "#2c1c11"

def bulto(x, y, s=1.0, rot=0, c=0, cls=None, i=None, tone=1.0):
    """cuerpo envuelto en una manta, de lado (≈ 320 × 84 px a s=1), centro en (0,0), cabeza hacia −x. Solo tela y cuerdas."""
    m = MANTAS[c % len(MANTAS)]
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g' + (f' id="{i}"' if i else "") + (f' class="{cls}"' if cls else "") + '>'
    g += (f'<path d="M-160 4 C-162 -30 -132 -44 -108 -34 C-96 -30 -92 -26 -84 -32 C-52 -52 -6 -48 34 -36 C84 -24 124 -22 150 -26 C168 -22 168 20 150 26 C110 34 40 42 -20 42 C-84 44 -156 40 -160 4Z" fill="{m}"/>'
          f'<path d="M-160 4 C-150 34 -84 42 -20 42 C40 42 110 34 150 26 C160 22 164 10 163 0 C110 16 20 22 -50 18 C-100 16 -140 14 -160 4Z" fill="#000" opacity=".28"/>'
          '<path d="M-146 -14 Q-124 -34 -102 -26 M-70 -30 Q-20 -44 30 -30" stroke="#fff" stroke-opacity=".2" stroke-width="5" fill="none" stroke-linecap="round"/>'
          '<path d="M-58 -38 Q-40 0 -52 42 M-46 -40 Q-28 0 -40 42 M36 -36 Q50 0 40 40 M104 -26 Q114 4 106 34" stroke="#d6c69a" stroke-width="5" fill="none" opacity=".75"/>'
          '<path d="M-20 -40 Q-6 -10 -14 20 M70 -30 Q80 -6 72 16 M128 -24 Q134 0 130 18" stroke="#000" stroke-opacity=".2" stroke-width="4" fill="none"/>')
    return g + '</g></g>'

def bulto_pie(x, y, r=46, c=0, cls=None):
    """el mismo bulto visto por los pies (para el carretón de frente)"""
    m = MANTAS[c % len(MANTAS)]
    return (f'<g transform="translate({x},{y})"' + (f' class="{cls}"' if cls else "") + f'><ellipse rx="{r}" ry="{r * .8:.0f}" fill="{m}"/><path d="M{-r} 0 A{r} {r * .8:.0f} 0 0 0 {r} 0 Q0 {r * .5:.0f} {-r} 0Z" fill="#000" opacity=".3"/>'
            f'<path d="M{-r * .6:.0f} {-r * .4:.0f} Q0 {-r * .75:.0f} {r * .6:.0f} {-r * .4:.0f}" stroke="#fff" stroke-opacity=".2" stroke-width="4" fill="none"/>'
            f'<path d="M{-r * .2:.0f} {-r * .78:.0f} Q{r * .15:.0f} 0 {-r * .15:.0f} {r * .78:.0f} M{-r * .7:.0f} 0 Q0 {r * .22:.0f} {r * .7:.0f} 0" stroke="#d6c69a" stroke-width="5" fill="none" opacity=".7"/></g>')

def rueda(i, cx, cy, r=150, dark=False, iron="#8a8f98", spokes=12, broken=False):
    """rueda de carreta con radios; gira {i} (svgOrigin '0 0' porque el grupo exterior ya la traslada). Un radio lleva hierro claro: así se nota que gira"""
    a, b, k = ("#2e1f14", "#3c2a1c", "#150d08") if dark else (WOOD, WOOD2, WOODK)
    g = f'<g transform="translate({cx},{cy})"><g id="{i}">'
    for q in range(spokes):
        if broken and q in (2, 3, 7): continue
        an = 360 / spokes * q
        g += f'<g transform="rotate({an:.0f})"><path d="M{-r * .058:.1f} {-r * .14:.1f} L{-r * .04:.1f} {-r * .86:.1f} L{r * .04:.1f} {-r * .86:.1f} L{r * .058:.1f} {-r * .14:.1f}Z" fill="{b}"/><path d="M{r * .012:.1f} {-r * .14:.1f} L{r * .008:.1f} {-r * .86:.1f} L{r * .04:.1f} {-r * .86:.1f} L{r * .058:.1f} {-r * .14:.1f}Z" fill="#000" opacity=".25"/>'
        if q == 0 and not dark: g += f'<rect x="{-r * .07:.1f}" y="{-r * .62:.1f}" width="{r * .14:.1f}" height="{r * .12:.1f}" rx="3" fill="{iron}" opacity=".8"/>'
        g += '</g>'
    dash = f' stroke-dasharray="{r * 3.4:.0f} {r * .5:.0f}"' if broken else ""
    g += (f'<circle r="{r * .9:.1f}" fill="none" stroke="{a}" stroke-width="{r * .14:.1f}"{dash}/><circle r="{r * .975:.1f}" fill="none" stroke="{k}" stroke-width="{r * .055:.1f}"{dash}/>'
          f'<circle r="{r * .83:.1f}" fill="none" stroke="#000" stroke-opacity=".3" stroke-width="{r * .02:.1f}"/>')
    for q in range(6): g += f'<path transform="rotate({q * 60 + 15})" d="M0 {-r * .83:.1f} L0 {-r * .97:.1f}" stroke="#000" stroke-opacity=".35" stroke-width="3"/>'
    g += f'<circle r="{r * .19:.1f}" fill="{a}"/><circle r="{r * .19:.1f}" fill="none" stroke="{k}" stroke-width="{r * .035:.1f}"/><circle r="{r * .075:.1f}" fill="{k}"/><circle cx="{-r * .02:.1f}" cy="{-r * .025:.1f}" r="{r * .03:.1f}" fill="{iron}" opacity=".7"/>'
    return g + '</g></g>'

def farolito(p, i, x, y, s=1.0, col=ENF, k=40, cls="fl", glow=True, core=ENF2):
    """farol colgante del carretón: se mece {i} (cuelga de (0,0)); brillo .{p}-{cls}"""
    g = f'<g transform="translate({x},{y}) scale({s})"><g id="{i}">'
    if glow: g += glowc(p, 0, 52, 210, col, .6, k, cls)
    g += (f'<path d="M0 -4 L0 14" stroke="{WOODK}" stroke-width="5"/><path d="M-16 22 Q0 2 16 22" stroke="{WOODK}" stroke-width="5" fill="none"/><path d="M-24 28 L0 12 L24 28Z" fill="{WOODK}"/>'
          f'<rect x="-19" y="28" width="38" height="52" rx="3" fill="{core}"/><path d="M-19 28 L-19 80 M0 28 L0 80 M19 28 L19 80" stroke="{WOODK}" stroke-width="4"/><rect x="-23" y="78" width="46" height="9" rx="3" fill="{WOODK}"/>')
    return g + '</g></g>'

def carreton(i, p, *, load=True, lamp=True, glow=True, shafts=True, straps=True, col=ENF, k=30, burnt=False):
    """el Carretón de perfil mirando a +x, dibujado en (0,0) = suelo bajo el eje, a escala 1 (≈ 880 px de largo con varas, 440 de alto): colócalo con MV + PLACE/ROLL.
    ids: {i}-w1 rueda cercana, {i}-w2 lejana, {i}-bed (caja+carga+varas: rebota), {i}-ld (carga), {i}-lm (farol), {i}-st (correas vacías). Brillo .{p}-gw"""
    a, b, kk = ("#1c1410", "#2c2019", "#0a0705") if burnt else (WOOD, WOOD2, WOODK)
    g = glowc(p, 40, -250, 560, col, .34, k, "gw") if glow else ""
    g += '<ellipse cx="60" cy="6" rx="330" ry="20" fill="#000" opacity=".4"/>'
    g += rueda(f"{i}-w2", 40, -164, 142, True)
    g += f'<g id="{i}-bed">'
    if shafts: g += f'<path d="M230 -232 L596 -204 L596 -192 L230 -212Z" fill="#23170e"/>'
    g += f'<rect x="-262" y="-338" width="506" height="22" fill="#2a1c12"/><rect x="-262" y="-286" width="506" height="22" fill="#2a1c12"/>' + "".join(f'<rect x="{x}" y="-368" width="18" height="180" fill="#23170e"/>' for x in (-258, -90, 80, 226))
    if load:
        g += (f'<g id="{i}-ld">' + bulto(-40, -300, 1.28, 3, 0) + bulto(60, -342, 1.18, -4, 3) + bulto(-70, -372, 1.14, 5, 1) + bulto(70, -404, 1.05, -6, 4) + bulto(-50, -436, .98, 3, 2) + '</g>')
    # caja cercana
    g += f'<path d="M-280 -214 L262 -214 L262 -184 L-280 -184Z" fill="{a}"/><path d="M-280 -192 L262 -192 L262 -184 L-280 -184Z" fill="#000" opacity=".3"/>'
    for yy in (-268, -322): g += f'<rect x="-276" y="{yy}" width="534" height="26" rx="3" fill="{b}"/><rect x="-276" y="{yy + 18}" width="534" height="8" fill="#000" opacity=".22"/><path d="M-250 {yy + 8} L-120 {yy + 10} M-60 {yy + 7} L90 {yy + 9} M130 {yy + 8} L230 {yy + 7}" stroke="#000" stroke-opacity=".22" stroke-width="2.6"/>'
    for x in (-270, -110, 70, 232): g += f'<rect x="{x}" y="-366" width="24" height="182" rx="3" fill="{a}"/><path d="M{x + 5} -362 L{x + 5} -190" stroke="#fff" stroke-opacity=".12" stroke-width="3"/><circle cx="{x + 12}" cy="-308" r="4.5" fill="#8a8f98"/><circle cx="{x + 12}" cy="-254" r="4.5" fill="#8a8f98"/>'
    if shafts:
        g += f'<path d="M236 -210 L612 -178 L612 -162 L236 -184Z" fill="{b}"/><path d="M236 -192 L612 -168 L612 -162 L236 -184Z" fill="#000" opacity=".3"/><path d="M592 -208 L604 -206 L620 -160 L606 -158Z" fill="{a}"/>'
        if straps: g += (f'<g transform="translate(560,-172)"><g id="{i}-st"><path d="M-30 0 Q-34 56 0 74 Q34 56 28 2" stroke="#3a2415" stroke-width="9" fill="none"/><path d="M-6 72 L-10 128 M10 70 L16 112" stroke="#3a2415" stroke-width="7" fill="none" stroke-linecap="round"/><circle cx="0" cy="74" r="9" fill="none" stroke="#a8874a" stroke-width="5"/></g></g>')
    if lamp: g += f'<path d="M244 -366 L244 -420 L300 -420" stroke="{a}" stroke-width="11" fill="none" stroke-linejoin="round"/>' + farolito(p, f"{i}-lm", 298, -418, .95, col, k + 1)
    g += '</g>'
    return g + rueda(f"{i}-w1", 0, -150, 150, burnt)

def carreton_f(i, p, *, load=True, lamp=True, shafts=True, glow=True, col=ENF, k=34):
    """el Carretón de frente (viene hacia nosotros), suelo en (0,0), ≈ 520 × 560 px a s=1. ids {i}-bed (rebote), {i}-ld, {i}-lm, {i}-ch (cadena entre las varas vacías)"""
    g = glowc(p, 0, -300, 560, col, .42, k, "gw") if glow else ""
    g += '<ellipse cx="0" cy="8" rx="270" ry="24" fill="#000" opacity=".45"/>'
    for sg in (-1, 1): g += (f'<ellipse cx="{sg * 214}" cy="-152" rx="34" ry="154" fill="{WOODK}"/><ellipse cx="{sg * 206}" cy="-152" rx="24" ry="140" fill="{WOOD}"/><ellipse cx="{sg * 202}" cy="-152" rx="13" ry="120" fill="#0d0805"/>'
                              f'<path d="M{sg * 202} -270 L{sg * 202} -34 M{sg * 193} -210 L{sg * 211} -94 M{sg * 211} -210 L{sg * 193} -94" stroke="{WOOD2}" stroke-width="6"/><ellipse cx="{sg * 212}" cy="-152" rx="16" ry="24" fill="{WOOD}"/>')
    g += f'<rect x="-200" y="-166" width="400" height="26" rx="8" fill="{WOODK}"/><g id="{i}-bed">'
    if load:
        g += f'<g id="{i}-ld">'
        for row, (y, xs, r) in enumerate(((-356, (-126, -42, 42, 126), 50), (-424, (-92, 0, 92), 52), (-492, (-46, 48), 50))):
            for q, x in enumerate(xs): g += bulto_pie(x, y, r, row * 2 + q)
        g += '</g>'
    g += f'<path d="M-168 -186 L168 -186 L190 -350 L-190 -350Z" fill="{WOOD}"/>' + "".join(f'<path d="M{x * 1.13:.0f} -350 L{x} -186" stroke="#000" stroke-opacity=".32" stroke-width="5"/>' for x in range(-130, 150, 44))
    g += f'<path d="M-190 -350 L190 -350 L187 -326 L-187 -326Z" fill="{WOOD2}"/><path d="M-172 -214 L172 -214 L168 -186 L-168 -186Z" fill="{WOOD2}"/><path d="M-196 -408 L-176 -408 L-160 -186 L-178 -186Z M196 -408 L176 -408 L160 -186 L178 -186Z" fill="{WOOD}"/>'
    if shafts:
        g += (f'<path d="M-132 -214 L-104 -214 L-150 30 L-206 30Z" fill="{WOOD2}"/><path d="M132 -214 L104 -214 L150 30 L206 30Z" fill="{WOOD2}"/><path d="M-132 -214 L-122 -214 L-188 30 L-206 30Z M132 -214 L122 -214 L188 30 L206 30Z" fill="#fff" opacity=".1"/>'
              f'<ellipse cx="-178" cy="30" rx="28" ry="13" fill="{WOOD}"/><ellipse cx="178" cy="30" rx="28" ry="13" fill="{WOOD}"/>'
              f'<g id="{i}-ch"><path d="M-160 -20 Q0 74 160 -20" stroke="#3a2415" stroke-width="11" fill="none"/><path d="M-60 18 L-66 66 M54 20 L62 74" stroke="#3a2415" stroke-width="8" stroke-linecap="round"/><circle cx="0" cy="28" r="13" fill="none" stroke="#a8874a" stroke-width="6"/></g>')
    if lamp: g += f'<path d="M-186 -404 L-190 -470 L-236 -470" stroke="{WOOD}" stroke-width="11" fill="none" stroke-linejoin="round"/>' + farolito(p, f"{i}-lm", -234, -468, 1.0, col, k + 1)
    return g + '</g>'

def BUMP(i, d, amp=5, per=.34, t0=0.0, lamp=10):
    """traqueteo de la caja, la carga y el farol mientras rueda"""
    return (FT(f"#{i}-bed", {"y": 0}, {"y": -amp, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / (per / 2)))}, round(t0, 3))
            + (FT(f"#{i}-lm", {"rotation": -lamp, "svgOrigin": "0 0"}, {"rotation": lamp, "duration": .62, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / .62))}, round(t0, 3)) if lamp else ""))

def STRAPS(i, d, deg=9, per=.8, t0=0.0): return FT(f"#{i}-st", {"rotation": -deg, "svgOrigin": "0 0"}, {"rotation": deg, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / per))}, round(t0, 3))

def ROLL(i, x0, x1, t0, t1, y, s, ease="none", flip=1):
    """el Carretón rueda sin patinar: traslada el MV y gira las dos ruedas lo que corresponde a la distancia (mismo ease)"""
    deg = round(math.degrees((x1 - x0) * flip / (150 * s)), 1); du = round(t1 - t0, 3)
    js = MOVE(i, x0, x1, t0, t1, y, y, s, s, ease)
    for w in ("w1", "w2"): js += FT(f"#{i}-{w}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": deg, "duration": du, "ease": ease}, round(t0, 3))
    return js

def GWFLK(p, d, lo=.22, hi=.42, seed=4): return FLK(f".{p}-gw", d, lo, hi, .16, seed)

# ---------------- personajes
_PANO = '<path d="M-45 10 Q0 0 45 10 L38 42 Q0 66 -38 42Z" fill="#a8322a"/><path d="M-45 10 Q0 0 45 10" stroke="#000" stroke-opacity=".25" stroke-width="4" fill="none"/><path d="M-20 26 Q0 34 22 24 M-14 42 Q0 48 16 40" stroke="#000" stroke-opacity=".18" stroke-width="3" fill="none"/>'
def _mch(pts, cls): return "".join(f'<path class="{cls}" transform="translate({x},{y}) rotate({r}) scale({s})" d="M-10 -2 C-12 -12 -2 -15 5 -11 C14 -9 13 4 8 9 C2 15 -9 9 -10 -2Z" fill="#241a2c" opacity=".82"/>' for x, y, s, r in pts)
def EUS(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, *, mask=False, hat=True, stains=False, **kw):
    """Eustaquio, el carretero: camisa cruda, pañuelo rojo (mask=True: le tapa la boca; si no, al cuello). stains=True: manchas .{i}-mc en cara y cuello (anímalas con MANCHAS)"""
    hx = (f'<g id="{i}-pn">{_PANO}</g>' if mask and face == "front" else "") + (_mch([(-32, 22, .9, 20), (34, 18, 1.1, 10), (-6, -31, .6, 30), (18, 38, .6, 70)], f"{i}-mc") if stains else "") + f'<g id="{i}-lid" opacity="0">{_LIDS}</g>'
    return person(i, p, x, y, s, "man", face, state, hat=hat, skin="#8d5c3e", hair="#15100c", shirt="#cbbf9f", pants="#5f533e", flip=flip, tint=tint, scarf=(None if mask else "#a8322a"), hext=hx, **kw)
def MANCHAS(cls, t0, stag=.12, dur=.5): return FT(cls, {"opacity": 0}, {"opacity": .85, "duration": dur, "stagger": stag, "ease": "power2.out"}, round(t0, 3))

_TRIC = ('<path d="M-66 -36 Q-40 -78 0 -84 Q40 -78 66 -36 Q30 -52 0 -50 Q-30 -52 -66 -36Z" fill="#171a26"/><path d="M-66 -36 Q-30 -52 0 -50 Q30 -52 66 -36" stroke="#c9a24a" stroke-width="5" fill="none"/><circle cx="-26" cy="-58" r="8" fill="#a8322a"/><path d="M-30 -44 L30 -44 L34 -30 Q0 -40 -34 -30Z" fill="#171a26"/>')
def SOLC(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, rifle=True, **kw):
    """soldado de la guarnición (siglo XVIII): casaca azul, correaje blanco y tricornio"""
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#c28a64", hair="#e0dccf", shirt="#2f4a86", pants="#d6d2c2", mustache=True, flip=flip, tint=tint, bext=_BELTS, hext=_TRIC, hold=(_FUSIL if rifle else None), **kw)

def CUR(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """el hombre de La Candelaria (minihistoria): camisa de dormir blanca, chaleco oscuro, bigote, sin sombrero"""
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#c99470", hair="#2a1c14", shirt="#ece2cc", pants="#4a4036", vest="#5a3040", mustache=True, flip=flip, tint=tint, **kw)

def VIEJA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    return person(i, p, x, y, s, "woman", face, state, hat=False, old=True, skin="#c8987a", hair="#d8d8d8", shirt="#cfc6b0", skirt="#3a3448", hairstyle="bun", flip=flip, tint=tint, scarf="#4a4458", **kw)
def VIEJOC(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    return person(i, p, x, y, s, "man", face, state, hat=False, old=True, skin="#b98563", hair="#d8d8d8", shirt="#d6cbb0", pants="#4a4038", mustache=False, flip=flip, tint=tint, **kw)

def cara_manta(i, p, x, y, s=1.0, *, eyes=True, k=60, skin="#a3a884", stain=True):
    """la cara que se levanta entre los bultos (rostro pálido, manta como capucha y el pañuelo rojo de Eustaquio). Centro de la cara en (0,0), ≈ 200 × 260 px.
    ids {i}-hd (cabeza: súbela/gírala), {i}-lid (párpados: opacity 1→0 abre), {i}-pu (pupilas: x para dirigir la mirada), brillo .{p}-ey"""
    g = f'<g transform="translate({x},{y}) scale({s})"><g id="{i}-hd">'
    g += '<path d="M-150 170 C-168 20 -128 -128 0 -140 C128 -128 168 20 150 170 Q0 214 -150 170Z" fill="#5d5a4a"/><path d="M-150 170 C-168 20 -128 -128 0 -140 C-92 -112 -118 0 -104 176Z" fill="#fff" opacity=".07"/><path d="M-104 160 C-118 10 -84 -98 0 -104 C84 -98 118 10 104 160Z" fill="#191610"/>'
    g += '<path d="M-92 128 Q0 100 92 128 L80 188 Q0 214 -80 188Z" fill="#8a2a24"/><path d="M-92 128 Q0 100 92 128" stroke="#000" stroke-opacity=".3" stroke-width="6" fill="none"/><path d="M-20 122 L-6 172 L14 122Z" fill="#6a1e1a"/>'
    g += f'<path d="M-72 -10 C-74 -66 -40 -92 0 -92 C40 -92 74 -66 72 -10 C70 48 40 104 0 108 C-40 104 -70 48 -72 -10Z" fill="{skin}"/><path d="M8 -92 C44 -90 74 -64 72 -10 C70 48 40 104 0 108 C30 80 48 40 44 -10 C42 -52 30 -80 8 -92Z" fill="#000" opacity=".2"/>'
    g += '<path d="M-64 36 Q-40 46 -34 82 M64 36 Q40 46 34 82" stroke="#5a5c44" stroke-width="8" fill="none" opacity=".6" stroke-linecap="round"/><path d="M-6 -4 L-12 34 Q0 44 12 34 L6 -4" fill="#000" opacity=".16"/>'
    for sg in (-1, 1): g += f'<ellipse cx="{sg * 31}" cy="-12" rx="25" ry="22" fill="#221d18"/><path d="M{sg * 58} -40 Q{sg * 32} -52 {sg * 8} -36" stroke="#3a3426" stroke-width="7" fill="none" stroke-linecap="round"/>'
    if eyes:
        g += glowc(p, -31, -12, 46, ENF, .5, k, "ey") + glowc(p, 31, -12, 46, ENF, .5, k, "ey")
        g += '<ellipse cx="-31" cy="-12" rx="17" ry="13" fill="#eef0c8"/><ellipse cx="31" cy="-12" rx="17" ry="13" fill="#eef0c8"/>' + f'<g id="{i}-pu"><circle cx="-31" cy="-12" r="6" fill="#16120c"/><circle cx="31" cy="-12" r="6" fill="#16120c"/></g>'
        g += f'<g id="{i}-lid" opacity="0"><ellipse cx="-31" cy="-12" rx="22" ry="18" fill="{skin}"/><ellipse cx="31" cy="-12" rx="22" ry="18" fill="{skin}"/><path d="M-50 -8 Q-31 2 -12 -8 M12 -8 Q31 2 50 -8" stroke="#4a4a36" stroke-width="5" fill="none"/></g>'
    g += '<path d="M-22 72 Q0 64 22 72" stroke="#3a2a22" stroke-width="7" fill="none" stroke-linecap="round"/>'
    if stain: g += _mch([(-46, 50, 1.4, 20), (54, 30, 1.1, 70), (24, -72, 1.2, 10), (32, 86, .9, 0), (-14, -76, .7, 40)], f"{i}-mc")
    return g + '</g></g>'

# ---------------- arquitectura colonial
def reja(i, x, y, w=190, h=360, lit=0, glow="#ffb347", inner="", frame="#e6dcc6", wood="#3a2a1c", closed=1.0, bars=6, leaf="#4a6a5a", tone=1.0):
    """ventana colonial de reja: hueco de w×h con la base en (x,y) al centro; postigos por dentro ({i}-pL/{i}-pR: scaleX 1 = cerrados, .12 = abiertos), luz {i}-in, `inner` se ve al fondo"""
    x0 = x - w / 2; y0 = y - h; hw = w / 2
    g = f'<rect x="{x0 - 22}" y="{y0 - 20}" width="{w + 44}" height="{h + 32}" rx="4" fill="{frame}"/><rect x="{x0 - 22}" y="{y0 - 20}" width="{w + 44}" height="{h + 32}" rx="4" fill="none" stroke="#000" stroke-opacity=".25" stroke-width="4"/><rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="#0a0b10"/>'
    g += f'<rect id="{i}-in" x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{glow}" opacity="{lit}"/><clipPath id="{i}-cp"><rect x="{x0}" y="{y0}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#{i}-cp)">{inner}'
    for sd, nm, tx in ((-1, "pL", x0), (1, "pR", x0 + w)):
        g += (f'<g transform="translate({tx},{y0})"><g id="{i}-{nm}"{f' transform="scale({closed},1)"' if closed != 1 else ""}><rect x="{0 if sd < 0 else -hw}" y="0" width="{hw}" height="{h}" fill="{leaf}"/>'
              + "".join(f'<rect x="{(12 if sd < 0 else -hw + 12)}" y="{q}" width="{hw - 24}" height="{(h - 60) / 3:.0f}" fill="#000" opacity=".16"/>' for q in (14, 28 + (h - 60) / 3, 42 + 2 * (h - 60) / 3))
              + f'<rect x="{(hw - 5) if sd < 0 else -hw}" y="0" width="5" height="{h}" fill="#000" opacity=".4"/></g></g>')
    g += '</g>' + "".join(f'<rect x="{x0 + w * (q + 1) / (bars + 1) - 3:.0f}" y="{y0 - 6}" width="6" height="{h + 10}" rx="3" fill="{wood}"/>' for q in range(bars)) + "".join(f'<rect x="{x0 - 6}" y="{y0 + h * f:.0f}" width="{w + 12}" height="8" rx="3" fill="{wood}"/>' for f in (.16, .5, .84))
    g += f'<path d="M{x0 - 40} {y0 - 22} L{x0 + w + 40} {y0 - 22} L{x0 + w + 24} {y0 - 48} L{x0 - 24} {y0 - 48}Z" fill="{frame}"/><path d="M{x0 - 34} {y + 10} L{x0 + w + 34} {y + 10} L{x0 + w + 20} {y + 44} L{x0 - 20} {y + 44}Z" fill="{frame}"/><path d="M{x0 - 20} {y + 44} L{x0 + w + 20} {y + 44} L{x0 + w + 24} {y + 34} L{x0 - 24} {y + 34}Z" fill="#000" opacity=".25"/>'
    return g

def porton_c(i, x, y, w=200, h=430, col="#4a3020", frame="#e6dcc6", mark=False):
    """portón de dos hojas con clavos; mark=True: cruz blanca de la peste {i}-mk"""
    x0 = x - w / 2
    g = f'<path d="M{x0 - 26} {y} L{x0 - 26} {y - h - 26} L{x0 + w + 26} {y - h - 26} L{x0 + w + 26} {y}Z" fill="{frame}"/><path d="M{x0 - 44} {y - h - 26} L{x0 + w + 44} {y - h - 26} L{x0 + w + 30} {y - h - 54} L{x0 - 30} {y - h - 54}Z" fill="{frame}"/><rect x="{x0}" y="{y - h}" width="{w}" height="{h}" fill="{col}"/>'
    g += f'<path d="M{x} {y - h} L{x} {y}" stroke="#000" stroke-opacity=".5" stroke-width="6"/>' + "".join(f'<path d="M{x0 + 12} {y - h * f:.0f} L{x0 + w - 12} {y - h * f:.0f}" stroke="#000" stroke-opacity=".3" stroke-width="10"/>' + "".join(f'<circle cx="{x0 + w * q / 8:.0f}" cy="{y - h * f:.0f}" r="4.5" fill="#b8a070"/>' for q in (1, 2, 3, 5, 6, 7)) for f in (.14, .38, .62, .86))
    g += f'<circle cx="{x - 22}" cy="{y - h * .5:.0f}" r="13" fill="none" stroke="#b8a070" stroke-width="6"/><circle cx="{x + 22}" cy="{y - h * .5:.0f}" r="13" fill="none" stroke="#b8a070" stroke-width="6"/>'
    if mark: g += f'<g id="{i}-mk"><path d="M{x} {y - h * .92:.0f} L{x + 3} {y - h * .3:.0f} M{x - w * .32:.0f} {y - h * .7:.0f} L{x + w * .32:.0f} {y - h * .71:.0f}" stroke="#f3efe0" stroke-width="22" stroke-linecap="round" fill="none"/><path d="M{x - 6} {y - h * .3:.0f} l-3 46 M{x + 8} {y - h * .34:.0f} l2 30" stroke="#f3efe0" stroke-width="6" stroke-linecap="round" opacity=".8"/></g>'
    return g

CAS = {   # paletas de pared: (pared, zócalo, marco, techo, teja, portón, postigo, hierro)
    "dia":    [("#f0e2c4", "#b5633a", "#fff6e2", "#a8452f", "#c4623c", "#5a3a22", "#3f7a68", "#2a2420"), ("#e7b86a", "#8a4a2a", "#fbeccb", "#9a3f2a", "#b85a38", "#4a2e1c", "#4a6a8a", "#2a2420"), ("#cfe0d8", "#4f7a72", "#ffffff", "#a8452f", "#c4623c", "#5a3a22", "#7a4a2a", "#2a2420")],
    "peste":  [("#b8aa82", "#6a4a30", "#cfc4a0", "#5e3526", "#7a4a34", "#3a2618", "#3f4a3c", "#1c1814"), ("#a8925e", "#5a3a24", "#c8b98c", "#553024", "#6e4230", "#33211a", "#3c4448", "#1c1814"), ("#9ea48c", "#47554c", "#c2c4a8", "#5e3526", "#7a4a34", "#3a2618", "#4a3a2a", "#1c1814")],
    "noche":  [("#39435f", "#232b42", "#5a6688", "#2a1c24", "#3c2a34", "#1d1512", "#26343c", "#10131c"), ("#444762", "#2a2a40", "#606888", "#2c1d22", "#3f2c32", "#1d1512", "#2c3040", "#10131c"), ("#324058", "#1f293c", "#546284", "#2a1c24", "#3c2a34", "#1d1512", "#26343c", "#10131c")],
    "amber":  [("#6a4a34", "#3a2418", "#9a7650", "#2e1610", "#4a2618", "#1f120b", "#3a3a28", "#140c08"), ("#745038", "#40281a", "#a27c54", "#301810", "#4c281a", "#1f120b", "#33302a", "#140c08"), ("#5e4636", "#352218", "#8f7050", "#2e1610", "#4a2618", "#1f120b", "#3a3a28", "#140c08")],
    "alba":   [("#d8c0a0", "#8a5a44", "#f2e2c4", "#8a4434", "#a85a44", "#4a3020", "#4f7a6c", "#2a2420"), ("#d0a878", "#7a4a34", "#ecd8b4", "#84402e", "#a2563e", "#452c1c", "#506a80", "#2a2420"), ("#b9c4bc", "#587068", "#e4e6d8", "#8a4434", "#a85a44", "#4a3020", "#7a5236", "#2a2420")],
}
def casona(i, p, x, y, w=620, h=640, pal="noche", v=0, plan="VP", lit=(), closed=1.0, inner="", mark=False, glow="#ffb347", wh=360, ww=180):
    """casa colonial de una planta en alzado, base en (x..x+w, y): `plan` = letras de izquierda a derecha (V = ventana de reja, P = portón). ids de ventana {i}v0, {i}v1…; portón {i}p. lit = índices de ventanas encendidas"""
    wall, zoc, frame, roof, tile, door, leaf, iron = CAS[pal][v % 3]
    g = f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="{wall}"/><rect x="{x}" y="{y - 120}" width="{w}" height="120" fill="{zoc}"/><rect x="{x}" y="{y - 126}" width="{w}" height="8" fill="#000" opacity=".2"/><rect x="{x}" y="{y - h}" width="{w}" height="46" fill="#000" opacity=".22"/>'
    r = R(v * 7 + int(x) % 13 + 5)
    for _ in range(5): g += f'<path d="M{x + r.randint(30, w - 60)} {y - r.randint(150, h - 90)} q{r.randint(14, 40)} {r.randint(-14, 14)} {r.randint(40, 80)} {r.randint(-8, 8)}" stroke="#000" stroke-opacity=".1" stroke-width="{r.randint(3, 7)}" fill="none" stroke-linecap="round"/>'
    n = len(plan); vi = 0
    for q, c in enumerate(plan):
        cx = x + w * (q + .5) / n
        if c == "V":
            g += reja(f"{i}v{vi}", cx, y - 150, ww, wh, .85 if vi in lit else 0, glow, inner if vi == 0 else "", frame, iron, closed, 6, leaf); vi += 1
        elif c == "P": g += porton_c(f"{i}p", cx, y, 190, 450, door, frame, mark)
    g += f'<path d="M{x - 26} {y - h + 14} L{x + w + 26} {y - h + 14} L{x + w + 4} {y - h - 92} L{x - 4} {y - h - 92}Z" fill="{roof}"/>'
    m = int(w / 38)
    for q in range(m + 1): g += f'<path d="M{x - 4 + (w + 8) * q / m:.0f} {y - h - 90} L{x - 24 + (w + 48) * q / m:.0f} {y - h + 14}" stroke="{tile}" stroke-width="13" stroke-linecap="round" opacity=".8"/>'
    return g + f'<rect x="{x - 26}" y="{y - h + 10}" width="{w + 52}" height="12" fill="#000" opacity=".35"/>'

CIE = {"noche": "madrug", "amber": "amber", "dia": "colonia", "peste": "peste", "alba": "dawn"}
def CALLE_F(p, pal="noche", seed=3, base=1500, casas=None, moon_xy=None, sun_xy=None, stars_n=70, h=600, hills_=True, cobg=None, fogs=True):
    """calle colonial de frente (alzado): cielo, luna/sol, el cerro (Ávila) al fondo .{p}-far, casonas con la base en `base`, acera de losa y empedrado hasta y=1920.
    casas = [dict(x=, w=, v=, plan=, lit=, closed=, inner=, mark=…)] → ids {p}a, {p}b, {p}c…"""
    cp = CIE[pal]; s = defs(p, cp) + sky(p, cp) + (stars(p, seed, stars_n, 700) if pal in ("noche", "amber") and stars_n else "")
    if moon_xy: s += moon(p, *moon_xy)
    if sun_xy: s += sun(p, *sun_xy)
    s += wisps(p, seed + 9, [240, 380, 520], {"noche": "#7d93cf", "amber": "#e8c8a0", "peste": "#e8dca0"}.get(pal, "#ffffff"), .15)
    if hills_:
        c = {"noche": ("#0d1a30", "#2a4468"), "amber": ("#2a1510", "#7a4a2a"), "dia": ("#5f9a7a", "#a8d0a0"), "peste": ("#4a4024", "#8a7a44"), "alba": ("#5a7a86", "#d8c8a8")}[pal]
        s += f'<g class="{p}-far"><path d="M-80 {base - h + 60} C40 {base - h - 150} 180 {base - h - 235} 340 {base - h - 240} C480 {base - h - 245} 540 {base - h - 330} 700 {base - h - 325} C880 {base - h - 318} 960 {base - h - 170} 1080 {base - h - 110} C1130 {base - h - 80} 1160 {base - h} 1180 {base - h + 60}Z" fill="{c[0]}"/><path d="M-80 {base - h + 60} C40 {base - h - 150} 180 {base - h - 235} 340 {base - h - 240} C480 {base - h - 245} 540 {base - h - 330} 700 {base - h - 325} C880 {base - h - 318} 960 {base - h - 170} 1080 {base - h - 110} C1130 {base - h - 80} 1160 {base - h} 1180 {base - h + 60}" stroke="{c[1]}" stroke-width="5" fill="none" opacity=".5"/></g>'
    casas = casas or [dict(x=-60, w=600, v=0, plan="VP"), dict(x=540, w=640, v=1, plan="VV")]
    for q, c in enumerate(casas):
        c = dict(c); x = c.pop("x"); w = c.pop("w"); s += casona(f"{p}{'abcd'[q]}", p, x, base + c.pop("dy", 0), w, c.pop("h", h), pal, **c)
    g = {"noche": ("#1a2338", "#0c111d", ("#161d2f", "#1d2740", "#101626"), "#3a4c74"), "amber": ("#3a2418", "#160d08", ("#2c1b12", "#3a2417", "#20130c"), "#8a5a34"), "dia": ("#d8c49a", "#a08a62", ("#b8a47c", "#c8b48c", "#a8946c"), "#f0e2c0"),
         "peste": ("#6e6040", "#3a3220", ("#4e452e", "#5c5236", "#423a26"), "#9a8a5a"), "alba": ("#b8a07c", "#6e5e4c", ("#8a7862", "#9a8870", "#786854"), "#e0cca8")}[pal]
    s += f'<rect x="-40" y="{base - 2}" width="1160" height="46" fill="{g[0]}"/>' + "".join(f'<path d="M{x} {base} L{x - 8} {base + 44}" stroke="#000" stroke-opacity=".25" stroke-width="4"/>' for x in range(20, 1100, 150)) + f'<rect x="-40" y="{base + 40}" width="1160" height="10" fill="#000" opacity=".35"/>'
    s += empedrado(p, base + 48, 1930, seed + 20, g[2], g[3], base=g[1], rows=8)
    if fogs and pal in ("noche", "peste", "amber"): s += fog(p, [base - 60, base + 80], .16, {"noche": "#9fb4d8", "peste": "#d8cc90", "amber": "#e8c8a0"}[pal])
    return s
def CALLEJS(p, d, fogs=True, far=True): return FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + (PAR(p, "far", -10, 10, d) if far else "") + (FOG(p, 120) if fogs else "")

def POSTIGOS(i, t0, dur=.4, a=1.0, b=.12, ease="power2.inOut", imm=True):
    """los postigos de una reja pasan de escala a → b (1 cerrado, .12 abierto)"""
    return (FT(f"#{i}-pL", {"scaleX": a, "svgOrigin": "0 0"}, {"scaleX": b, "duration": dur, "ease": ease, "immediateRender": imm}, round(t0, 3)) + FT(f"#{i}-pR", {"scaleX": a, "svgOrigin": "0 0"}, {"scaleX": b, "duration": dur, "ease": ease, "immediateRender": imm}, round(t0, 3)))

# ---------------- interior: la alcoba con la ventana
def ALCOBA(p, *, wall=("#2c2a34", "#17161e"), wx=540, wy=1650, ww=430, wh=560, view="", closed=1.0, light=ENF, floor="#1a1512", cross=True, slits=True, k=70, wood="#4a3524", lop=.75, rayop=.4):
    """la alcoba vista desde adentro: muro encalado en sombra, ventana con dos postigos de tabla ({p}-psL/{p}-psR, scaleX 1 = cerrados), luz por las rendijas .{p}-sl, charco de luz en el piso .{p}-ry y `view` = lo que se ve afuera (tras la reja)"""
    x0, y0 = wx - ww / 2, wy - wh; hw = ww / 2
    s = (f'<defs><linearGradient id="{p}-mur" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{wall[1]}"/><stop offset=".6" stop-color="{wall[0]}"/><stop offset="1" stop-color="{wall[1]}"/></linearGradient></defs>'
         f'<rect width="1080" height="1920" fill="url(#{p}-mur)"/><rect y="1740" width="1080" height="200" fill="{floor}"/><rect y="1732" width="1080" height="12" fill="#000" opacity=".4"/>')
    s += "".join(f'<path d="M0 {y} L1080 {y + 10}" stroke="#000" stroke-opacity=".25" stroke-width="4"/>' for y in (1790, 1850)) + '<path d="M-20 150 L1100 150 L1100 96 L-20 96Z M-20 40 L1100 40 L1100 -20 L-20 -20Z" fill="#0f0b09"/>'
    if cross: s += '<path d="M540 520 L540 740 M476 588 L604 588" stroke="#0c0907" stroke-width="20" stroke-linecap="round"/><path d="M536 522 L536 738" stroke="#fff" stroke-opacity=".06" stroke-width="5"/>'
    s += glowc(p, wx, wy - wh / 2, ww * 1.25, light, .28, k, "wg") + f'<rect x="{x0 - 34}" y="{y0 - 34}" width="{ww + 68}" height="{wh + 60}" fill="#0f0b09"/><rect x="{x0 - 20}" y="{y0 - 20}" width="{ww + 40}" height="{wh + 32}" fill="#241a12"/>'
    s += f'<clipPath id="{p}-wcp"><rect x="{x0}" y="{y0}" width="{ww}" height="{wh}"/></clipPath><g clip-path="url(#{p}-wcp)"><rect x="{x0}" y="{y0}" width="{ww}" height="{wh}" fill="#0a1424"/>{view}<rect class="{p}-sl" x="{x0}" y="{y0}" width="{ww}" height="{wh}" fill="{light}" opacity="{lop if not view else 0}"/></g>'
    s += "".join(f'<rect x="{x0 + ww * (q + 1) / 8 - 4:.0f}" y="{y0}" width="8" height="{wh}" fill="#0c0907"/>' for q in range(7)) + f'<rect x="{x0}" y="{y0 + wh * .3:.0f}" width="{ww}" height="9" fill="#0c0907"/><rect x="{x0}" y="{y0 + wh * .68:.0f}" width="{ww}" height="9" fill="#0c0907"/>'
    for sd, nm, tx in ((-1, "psL", x0), (1, "psR", x0 + ww)):
        a = 0 if sd < 0 else -hw; pw = (hw - 9) / 3; g = ""
        for q in range(3): g += f'<rect x="{a + 2 + q * (pw + 3):.1f}" y="4" width="{pw - 1:.1f}" height="{wh - 8}" fill="{wood}"/><path d="M{a + 10 + q * (pw + 3):.1f} 40 q8 {wh / 3:.0f} -2 {wh - 90}" stroke="#000" stroke-opacity=".22" stroke-width="3" fill="none"/>'
        g += "".join(f'<rect x="{a + 4}" y="{wh * f:.0f}" width="{hw - 8}" height="34" fill="#38271a"/>' for f in (.14, .76)) + f'<circle cx="{(a + hw - 24) if sd < 0 else (a + 24)}" cy="{wh * .5:.0f}" r="10" fill="#8a7a50"/>'
        s += f'<g transform="translate({tx},{y0})"><g id="{p}-{nm}"{f' transform="scale({closed},1)"' if closed != 1 else ""}>{g}</g></g>'
    if slits: s += f'<path class="{p}-ry" d="M{x0 + 40} 1744 L{x0 + ww - 40} 1744 L{x0 + ww + 90} 1920 L{x0 - 90} 1920Z" fill="{light}" opacity="{rayop}" filter="url(#{p}-soft)"/>'
    return s
def ALCJS(p, d, lo=.5, hi=.85, seed=5): return FLK(f".{p}-sl", d, lo, hi, .15, seed) + FLK(f".{p}-ry", d, .18, .42, .15, seed) + FLK(f".{p}-wg", d, .16, .32, .15, seed + 1)
def PSOPEN(p, t0, dur=.5, a=1.0, b=.14, ease="power2.inOut"):
    return (FT(f"#{p}-psL", {"scaleX": a, "svgOrigin": "0 0"}, {"scaleX": b, "duration": dur, "ease": ease}, round(t0, 3)) + FT(f"#{p}-psR", {"scaleX": a, "svgOrigin": "0 0"}, {"scaleX": b, "duration": dur, "ease": ease}, round(t0, 3)))

# ---------------- la fosa
def CAMPO_N(p, hz=1180, seed=5, pal="madrug", moon_xy=None, stars_n=80):
    """campo santo improvisado, de noche: horizonte con lomas, cruces de palo y niebla. .{p}-far .{p}-gr .{p}-fogb .{p}-wisp"""
    s = defs(p, pal) + sky(p, pal) + stars(p, seed, stars_n, 800) + (moon(p, *moon_xy) if moon_xy else "") + wisps(p, seed + 9, [260, 420, 600], "#7d93cf", .14)
    s += f'<g class="{p}-far">' + hills(p, hz, "#0a1424", seed + 2, 40, "#22384e") + '</g>' + f'<rect y="{hz + 40}" width="1080" height="{1900 - hz}" fill="#141a20"/>'
    r = R(seed)
    for q in range(9): x = 60 + q * 122 + r.randint(-26, 26); yy = hz + 60 + r.randint(0, 90); k = .5 + (yy - hz) / 260; s += f'<g transform="translate({x},{yy}) scale({k:.2f}) rotate({r.randint(-9, 9)})"><path d="M0 0 L0 -130 M-38 -90 L38 -90" stroke="#070b12" stroke-width="15" stroke-linecap="round"/><path d="M-4 0 L-4 -128" stroke="#4a6488" stroke-opacity=".5" stroke-width="3"/><ellipse cx="0" cy="4" rx="46" ry="11" fill="#0c1016"/></g>'
    return s + fog(p, [hz + 40, hz + 150], .18, "#9fb4d8")
def CAMPOJS(p, d): return FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + PAR(p, "far", -8, 8, d) + FOG(p, 120)
def FOSA(p, hz=1180, seed=5, pal="madrug", bodies=True, glow=None, moon_xy=None):
    """la fosa abierta en primer plano (borde lejano y≈1420, borde cercano y≈1700), con bultos adentro. `glow` = svg que se pinta dentro o en el borde lejano (fuego, el carretero que cae…), antes del borde cercano"""
    s = CAMPO_N(p, hz, seed, pal, moon_xy)
    s += '<path d="M-60 1440 C40 1330 190 1330 250 1420 L210 1500 L-60 1520Z" fill="#2c241c"/><path d="M840 1430 C900 1330 1040 1320 1140 1420 L1140 1530 L870 1500Z" fill="#2c241c"/><path d="M-60 1440 C40 1330 190 1330 250 1420 M840 1430 C900 1330 1040 1320 1140 1420" stroke="#6a5a44" stroke-width="5" fill="none" opacity=".5"/>'
    s += '<path d="M150 1420 L930 1420 L1090 1712 L-10 1712Z" fill="#050406"/><path d="M150 1420 L930 1420 L960 1476 L120 1476Z" fill="#241c16"/><path d="M150 1420 L930 1420" stroke="#6a5a44" stroke-width="6" opacity=".7"/>'
    if bodies: s += "".join(bulto(x, y, sc, ro, c) for x, y, sc, ro, c in ((300, 1560, .95, 4, 1), (640, 1550, .95, -6, 3), (850, 1590, .9, 8, 0), (460, 1610, 1.1, -3, 4), (760, 1650, 1.15, 5, 2), (180, 1650, 1.1, -5, 5)))
    s += '<path d="M150 1476 L930 1476 L1090 1712 L-10 1712Z" fill="#000" opacity=".35"/>'
    if glow: s += glow
    s += '<path d="M-40 1690 Q160 1650 330 1700 Q520 1740 700 1698 Q900 1652 1120 1700 L1120 1930 L-40 1930Z" fill="#1d1812"/><path d="M-40 1690 Q160 1650 330 1700 Q520 1740 700 1698 Q900 1652 1120 1700" stroke="#7a6a50" stroke-width="6" fill="none" opacity=".55"/>'
    return s + pasto(p, 1935, seed + 3, 20, "#0a0d10", "#3a4a4a", 50, 120)

# ---------------- lugares
def castillo(x, y, s=1.0, wall="#c9b07e", dk="#8a7450", cls=None):
    """el fortín del puerto: baluartes en talud, garitas y bandera; base en (x,y), ≈ 620 px de ancho"""
    g = f'<g transform="translate({x},{y}) scale({s})"' + (f' class="{cls}"' if cls else "") + '>'
    g += f'<path d="M-310 0 L-270 -150 L270 -150 L310 0Z" fill="{wall}"/><path d="M60 -150 L270 -150 L310 0 L90 0Z" fill="{dk}" opacity=".55"/><path d="M-274 -138 L274 -138" stroke="{dk}" stroke-width="9"/>'
    g += "".join(f'<rect x="{xx}" y="-176" width="34" height="30" fill="{wall}"/>' for xx in range(-250, 250, 62)) + "".join(f'<path d="M{xx} -62 a16 16 0 0 1 32 0 l0 24 l-32 0Z" fill="#3a2e1e"/>' for xx in (-200, -110, -20, 70, 160))
    for xx in (-286, 262): g += f'<rect x="{xx - 4}" y="-214" width="44" height="76" fill="{wall}"/><path d="M{xx - 10} -214 Q{xx + 18} -262 {xx + 46} -214Z" fill="{dk}"/><rect x="{xx + 12}" y="-196" width="10" height="26" fill="#3a2e1e"/>'
    return g + f'<rect x="-6" y="-330" width="9" height="180" fill="{dk}"/><g id="cst-fl"><path d="M3 -328 L104 -318 L92 -290 L104 -262 L3 -272Z" fill="#f3ead2"/><path d="M12 -322 L92 -270 M12 -278 L94 -316" stroke="#b8322a" stroke-width="10"/></g></g>'

def BG_PUERTO(p, pal="colonia", seed=4, hz=1180, sun_xy=None):
    """Puerto Cabello en la colonia: bahía, fortín, bergantines y muelle con casas a la derecha. .{p}-far .{p}-wv (olas)"""
    d = pal == "colonia"; s = defs(p, pal) + sky(p, pal) + (sun(p, *sun_xy) if sun_xy else "") + clouds(p, seed, [300, 470, 640], "#ffffff", .5 if d else .14)
    s += f'<g class="{p}-far"><path d="M-60 {hz} L-60 {hz - 150} Q120 {hz - 260} 300 {hz - 200} Q520 {hz - 330} 760 {hz - 230} Q940 {hz - 290} 1140 {hz - 170} L1140 {hz}Z" fill="#7fb09a"/><path d="M-60 {hz - 60} Q200 {hz - 130} 460 {hz - 90} Q760 {hz - 150} 1140 {hz - 70} L1140 {hz}Z" fill="#5f9a7c"/></g>'
    s += f'<defs><linearGradient id="{p}-mar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5fb4c4"/><stop offset="1" stop-color="#1f6a86"/></linearGradient></defs><rect y="{hz - 4}" width="1080" height="{1930 - hz}" fill="url(#{p}-mar)"/>'
    r = R(seed); s += f'<g class="{p}-wv">' + "".join(f'<path d="M{r.randint(-40, 1000)} {hz + 20 + q * 17} q{20 + q} -8 {40 + q * 2} 0" stroke="#e6fbff" stroke-width="{2 + q * .09:.1f}" fill="none" opacity="{r.uniform(.2, .5):.2f}" stroke-linecap="round"/>' for q in range(34)) + '</g>'
    return s

def iglesia_cand(p, x, y, s=1.0, wall="#8a6a4c", lite="#b08c62", dk="#2a1710", roof="#3a1f16", lit=True, cls="igl"):
    """la iglesia de La Candelaria (versión libre): fachada con frontón curvo y dos torres; base en (x,y), ≈ 560 × 900 px"""
    g = f'<g class="{p}-{cls}" transform="translate({x},{y}) scale({s})"><rect x="-190" y="-470" width="380" height="470" fill="{wall}"/><path d="M-190 -470 Q-110 -480 -80 -560 Q0 -640 80 -560 Q110 -480 190 -470Z" fill="{wall}"/><path d="M-190 -470 Q-110 -480 -80 -560 Q0 -640 80 -560 Q110 -480 190 -470" stroke="{lite}" stroke-width="10" fill="none"/>'
    for sg in (-1, 1):
        g += f'<rect x="{sg * 235 - 65}" y="-640" width="130" height="640" fill="{wall}"/><rect x="{sg * 235 - 65}" y="-640" width="18" height="640" fill="{lite}" opacity=".35"/><rect x="{sg * 235 - 76}" y="-650" width="152" height="18" fill="{lite}"/><rect x="{sg * 235 - 76}" y="-470" width="152" height="14" fill="{lite}" opacity=".7"/>'
        g += f'<path d="M{sg * 235 - 28} -500 L{sg * 235 - 28} -580 A28 28 0 0 1 {sg * 235 + 28} -580 L{sg * 235 + 28} -500Z" fill="{dk}"/><path d="M{sg * 235 - 13} -520 Q{sg * 235 - 13} -552 {sg * 235} -554 Q{sg * 235 + 13} -552 {sg * 235 + 13} -520Z" fill="#c9a24a" opacity=".85"/><path d="M{sg * 235 - 60} -650 Q{sg * 235} -770 {sg * 235 + 60} -650Z" fill="{roof}"/><path d="M{sg * 235} -716 L{sg * 235} -780 M{sg * 235 - 16} -758 L{sg * 235 + 16} -758" stroke="{lite}" stroke-width="7"/>'
    g += f'<path d="M0 -600 L0 -690 M-24 -660 L24 -660" stroke="{lite}" stroke-width="10"/><path d="M-62 0 L-62 -200 A62 62 0 0 1 62 -200 L62 0Z" fill="{dk}"/><path d="M-62 0 L-62 -200 A62 62 0 0 1 62 -200 L62 0" stroke="{lite}" stroke-width="12" fill="none"/><circle cx="0" cy="-380" r="42" fill="{"#ffcf7a" if lit else dk}"/><circle cx="0" cy="-380" r="42" fill="none" stroke="{lite}" stroke-width="10"/><path d="M0 -422 L0 -338 M-42 -380 L42 -380" stroke="{dk}" stroke-width="6"/>'
    for xx in (-130, 130): g += f'<rect x="{xx - 26}" y="-300" width="52" height="150" rx="26" fill="{dk}"/><rect x="{xx - 26}" y="-300" width="52" height="150" rx="26" fill="none" stroke="{lite}" stroke-opacity=".6" stroke-width="7"/>'
    return g + '</g>'

def COLA_VAPOR(p, pts, w=60, col="#b9cf5a", cls="vp", op=.4):
    """hilo de vapor (el olor): trazo ancho y suave que serpentea por los puntos; anímalo con strokeDashoffset 1,1→0"""
    d = f"M{pts[0][0]} {pts[0][1]} " + " ".join(f"S{(a[0] + b[0]) / 2 + 40:.0f} {(a[1] + b[1]) / 2 - 30:.0f} {b[0]} {b[1]}" for a, b in zip(pts, pts[1:]))
    return f'<g filter="url(#{p}-soft)"><path class="{p}-{cls}" d="{d}" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round" opacity="{op}"/><path class="{p}-{cls}" d="{d}" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" stroke="#eef2b0" stroke-width="{w * .3:.0f}" fill="none" stroke-linecap="round" opacity="{op * .8:.2f}"/></g>'

def ETI(p, txt, top=292, size=120, col="#f6f1de", t=.12, out=None): return NOMBRE(p, txt, top, size, col, t, out)

def mula(i, p, x, y, s=1.0, flip=1, tint=None):
    """mula de tiro: la del kit sin la carga del lomo, con collera y retranca"""
    g = mule(i, p, x, y, s, flip, tint); a = g.index('<path d="M-90 -214'); b = g.index('</g><g id="' + i + '-head"')
    return g[:a] + '<path d="M96 -196 Q132 -150 100 -84" stroke="#3a2415" stroke-width="22" fill="none" stroke-linecap="round"/><path d="M-120 -140 L104 -134 M-60 -188 L-52 -84" stroke="#2c1c11" stroke-width="9" fill="none"/><path d="M-128 -170 Q-160 -130 -148 -84" stroke="#4a382a" stroke-width="13" fill="none" stroke-linecap="round"/>' + g[b:]
def MULEIDLE(i, d): return FT(f"#{i}-head", {"rotation": -3, "svgOrigin": "132 -176"}, {"rotation": 4, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.1))}, 0)

def CALLE_P(p, seed=2, lit=(), pal="madrug", moon_xy=None, star_n=70, tones=None, fogy=(900, 1010)):
    """la calle en fuga (de frente): punto de fuga (540, 860). El Carretón que viene: suelo y = 860 + 622·s"""
    st, pr = calle_fuga(p, 540, 860, 640, 1.7, 2.7, 30, seed, lit=lit, **(tones or {}))
    s = defs(p, pal) + sky(p, pal) + stars(p, seed + 3, star_n, 700) + (moon(p, *moon_xy) if moon_xy else "")
    s += f'<g class="{p}-far"><path d="M-60 900 L-60 760 C120 690 300 700 420 660 C600 600 780 640 900 700 C1000 740 1100 760 1140 780 L1140 900Z" fill="#0d1a30"/></g>' + st
    return s + (fog(p, list(fogy), .24) if fogy else "")
def VIENE(i, s0, s1, t0, t1, ease="none", x=540): return MOVE(i, x, x, t0, t1, round(860 + 622 * s0), round(860 + 622 * s1), s0, s1, ease)

def POLVO(p, cx, cy, n=5, col="#b8ac90", cls="pv", k=80, seed=3, op=.5):
    r = R(seed); return "".join(bruma(p, cx + r.randint(-130, 130), cy + r.randint(-20, 14), r.randint(70, 130), r.randint(26, 48), op, k + q, cls, col) for q in range(n))
def POLVOJS(p, t0, cls="pv", d=1.3): return FT(f".{p}-{cls}", {"opacity": 0, "scale": .4, "transformOrigin": "50% 100%"}, {"opacity": .55, "scale": 1.0, "duration": .22, "stagger": .03, "ease": "power2.out"}, round(t0, 3)) + TO(f".{p}-{cls}", {"opacity": 0, "scale": 1.7, "duration": d, "ease": "power1.out"}, round(t0 + .3, 3))

def TIERRA(p, seed=4, col=("#241a13", "#150e0a", "#2e2219", "#1c130d"), cx=540, cy=1150):
    """el fondo de la fosa visto desde arriba: tierra removida con piedras y raíces, luz de luna al centro"""
    r = R(seed); s = defs(p, "madrug") + f'<rect width="1080" height="1920" fill="{col[1]}"/>' + glowc(p, cx, cy, 900, "#7a93b8", .3, 90, "tl")
    s += "".join(f'<ellipse cx="{r.randint(0, 1080)}" cy="{r.randint(120, 1900)}" rx="{r.randint(20, 90)}" ry="{r.randint(10, 34)}" fill="{r.choice((col[0], col[2], col[3]))}" transform="rotate({r.randint(-20, 20)} 540 960)"/>' for _ in range(70))
    return s + "".join(f'<circle cx="{r.randint(0, 1080)}" cy="{r.randint(120, 1900)}" r="{r.randint(5, 13)}" fill="#4a4038" opacity=".6"/>' for _ in range(46))

def manos_lavar(i, p, x, y, s=1.0, skin="#8d5c3e", dk="#5a3622", cuff="#a89c80"):
    """las dos manos del carretero vistas por él mismo (dorsos); manchas .{i}-mc (opacity .82: anímalas con MANCHAS); {i}-hL / {i}-hR para temblar"""
    g = ""
    for sg, nm, pts in ((-1, "hL", [(-30, -60, 2.4, 20), (16, -130, 1.9, 60), (-6, -20, 1.6, 0), (30, -230, 1.2, 80)]), (1, "hR", [(18, -96, 2.6, 40), (-22, -150, 1.7, 10), (-10, -36, 1.8, 70), (-42, -240, 1.1, 0), (24, -270, 1.0, 40)])):
        g += f'<g transform="translate({x + sg * 175 * s:.0f},{y}) scale({s * -sg},{s}) rotate(-6)"><g id="{i}-{nm}">' + mano_arriba(0, 0, 1, 1, skin, dk).replace("#cfc8b8", cuff) + _mch(pts, f"{i}-mc") + '</g></g>'
    return g

def maceta(p, x, y, s=1.0, cols=("#e85a4a", "#f2c14e", "#e88ab0"), cls="mt"):
    """maceta de barro con tres flores: cada flor es .{p}-{cls}{k} (gírala con svgOrigin '0 0' para marchitarla)"""
    g = f'<g transform="translate({x},{y}) scale({s})">'
    for k, (dx, h, c) in enumerate(((-34, 130, cols[0]), (0, 172, cols[1]), (34, 118, cols[2]))):
        g += (f'<g transform="translate({dx * .5:.0f},-60)"><g class="{p}-{cls}{k}"><path d="M0 0 Q{dx * .3:.0f} {-h * .5:.0f} {dx} {-h}" stroke="#3f7a3a" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M{dx * .2:.0f} {-h * .4:.0f} q30 -22 44 -6 q-16 20 -44 6Z" fill="#4a8a40"/>'
              + "".join(f'<ellipse cx="{dx + 17 * math.cos(q * 1.257):.0f}" cy="{-h + 17 * math.sin(q * 1.257):.0f}" rx="13" ry="13" fill="{c}"/>' for q in range(5)) + f'<circle cx="{dx}" cy="{-h}" r="10" fill="#6a3a1a"/><g class="{p}-{cls}g" opacity="0"><circle cx="{dx}" cy="{-h}" r="33" fill="#4a4630" opacity=".72"/></g></g></g>')
    return g + '<path d="M-60 -66 L60 -66 L44 14 L-44 14Z" fill="#a8562f"/><rect x="-68" y="-82" width="136" height="26" rx="5" fill="#c06a3c"/><path d="M20 -56 L60 -56 L44 14 L16 14Z" fill="#000" opacity=".16"/></g>'

_LIDS = '<path d="M-31 -2 Q-19 8 -7 -2 M7 -2 Q19 8 31 -2" stroke="#1a100a" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
def ONDAS(p, cx, cy, t0, n=4, col=None, w=7, gap=.3, dur=1.3, sc=7, op=.8, ang=70, r0=70):
    """ondas de sonido hacia los dos lados desde (cx,cy) → (svg, js)"""
    a, ja = WAVES(p, cx, cy, t0, n, 1, "wv", col or ENF, w, gap, dur, sc, op, ang, r0); b, jb = WAVES(p, cx, cy, t0, n, -1, "wx", col or ENF, w, gap, dur, sc, op, ang, r0)
    return a + b, ja + jb

def VEC(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """el vecino enfermo (y luego sano): camisa de dormir gris verdosa, sin bigote"""
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#b9825f", hair="#3a261a", shirt="#c3cfc4", pants="#7a8478", mustache=False, flip=flip, tint=tint, **kw)

def cama_vacia(i, p, x, y, s=1.0, **kw):
    """la cama del kit sin nadie (la cobija corrida)"""
    g = cama(i, p, x, y, s, **kw); a = g.index(f'<g id="{i}-head">'); b = g.index(f'<g id="{i}-cov">'); return g[:a] + g[b:]

def cortina(p, x, y, w, h, cls="cu", col="#f3ecdc", flip=1, k=5):
    """cortina de tela clara colgada en (x,y) (esquina superior); .{p}-{cls} se mece con skewX desde arriba"""
    d = f"M0 0 L{w} 0 " + f"C{w * 1.08:.0f} {h * .35:.0f} {w * .86:.0f} {h * .7:.0f} {w * 1.02:.0f} {h} " + " ".join(f"Q{w * (1 - (q + .5) / k):.0f} {h + (26 if q % 2 else -10)} {w * (1 - (q + 1) / k):.0f} {h}" for q in range(k)) + f" C{-w * .12:.0f} {h * .66:.0f} {w * .08:.0f} {h * .3:.0f} 0 0Z"
    return (f'<g transform="translate({x},{y}) scale({flip},1)"><g class="{p}-{cls}"><path d="{d}" fill="{col}"/>' + "".join(f'<path d="M{w * (q + .7) / k:.0f} 6 C{w * (q + .9) / k:.0f} {h * .35:.0f} {w * (q + .5) / k:.0f} {h * .7:.0f} {w * (q + .8) / k:.0f} {h - 6}" stroke="#000" stroke-opacity=".12" stroke-width="{max(6, w // 16)}" fill="none"/>' for q in range(k)) + '</g></g>')
def CORTJS(p, d, cls="cu", a=-3, b=14, per=.9): return FT(f".{p}-{cls}", {"skewX": a, "scaleX": 1, "svgOrigin": "0 0"}, {"skewX": b, "scaleX": 1.1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)

def SOPLO(p, x, y, col="#e6ecf6", cls="so", n=3, flip=1, op=.6):
    """aliento o soplo: volutas que salen de la boca hacia el lado `flip` (.{p}-{cls})"""
    return "".join(f'<path class="{p}-{cls}" d="M{x} {y + q * 16 - 14} q{flip * 50} {-16 + q * 10} {flip * 96} {-4 + q * 12} q{flip * 30} 8 {flip * 26} 24" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" stroke="{col}" stroke-width="{11 - q * 2}" fill="none" stroke-linecap="round" opacity="{op}"/>' for q in range(n))
def SOPLOJS(p, t, cls="so", dur=.5, hold=.25): return FT(f".{p}-{cls}", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": dur, "stagger": .07, "ease": "power2.out"}, round(t, 3)) + TO(f".{p}-{cls}", {"opacity": 0, "x": 50, "duration": .45, "ease": "power1.in"}, round(t + dur + hold, 3))

_ROSARIO = '<g transform="translate(0,-122)"><path d="M-12 0 C-26 44 -8 74 0 84 C8 74 26 44 12 0" stroke="#e8d8a0" stroke-width="5" stroke-dasharray="1 9" stroke-linecap="round" fill="none"/><path d="M0 84 L0 118 M-11 96 L11 96" stroke="#e8d8a0" stroke-width="6" stroke-linecap="round"/></g>'
AMURO = ("#4c3423", "#24160e")       # muro ámbar de la alcoba de la minihistoria

def VENTANA_FUERA(p, i, state="calm", pal="amber", closed=.14, face="front", w=430, h=660, by=1590, look=0, fy=1880, s=2.25, enf=.2, k=20):
    """la ventana del hombre de La Candelaria vista desde la calle, en primer plano, con él adentro (rig {i}), y la luz enferma del Carretón en la cara"""
    wall, zoc, frame, roof, tile, door, leaf, iron = CAS[pal][1]
    g = defs(p, "amber") + f'<rect width="1080" height="1920" fill="{wall}"/><rect y="1700" width="1080" height="230" fill="{zoc}"/><rect y="1692" width="1080" height="10" fill="#000" opacity=".25"/>'
    r = R(31); g += "".join(f'<path d="M{r.randint(0, 1000)} {r.randint(120, 1600)} q{r.randint(14, 40)} {r.randint(-14, 14)} {r.randint(50, 110)} {r.randint(-8, 8)}" stroke="#000" stroke-opacity=".12" stroke-width="{r.randint(3, 7)}" fill="none" stroke-linecap="round"/>' for _ in range(24))
    g += f'<path d="M-30 150 L1110 150 L1110 -20 L-30 -20Z" fill="{roof}"/>' + "".join(f'<path d="M{x} -20 L{x} 150" stroke="{tile}" stroke-width="22" stroke-linecap="round" opacity=".8"/>' for x in range(6, 1090, 48)) + '<rect y="148" width="1080" height="34" fill="#000" opacity=".35"/>'
    inner = f'<rect x="{540 - w / 2}" y="{by - h}" width="{w}" height="{h}" fill="#7a5234"/>' + glowc(p, 620, by - h * .62, 330, "#ffc46a", .5, k + 1, "vl") + MV(i, CUR(i, p, 0, 0, 1.0, face, state, None, look=look, shadow=False)) + f'<rect class="{p}-en" x="{540 - w / 2}" y="{by - h}" width="{w}" height="{h}" fill="{ENF}" opacity="{enf}"/>'
    g += reja(f"{i}w", 540, by, w, h, 0, "#ffb347", inner, frame, iron, closed, 5, leaf)
    return g + glowc(p, 60, 1700, 820, ENF, .4, k, "gf"), PLACE(i, 540, fy, s) + FLK(f".{p}-en", DUR[p], enf * .6, enf * 1.25, .15, 4) + FLK(f".{p}-gf", DUR[p], .26, .46, .15, 6)
