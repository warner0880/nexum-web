# =========================================================== AYUDANTES · EP. 20 (El Hachador Perdido)
# Kit nuevo: monte nocturno/ámbar/alba, hachador (persona con hacha en el brazo), espectro (alto, calvo, ojos de brasa, manos de rana),
# manos de rana, rana, ataúd, silueta de hombre, astillas, troncos, cruz de Viernes Santo, herramientas en la pared, golpes y palabras de sonido.
# Las figuras NUEVAS llevan los argumentos de estilo SOLO por nombre (tras «*»): así no se repite el fallo del ep. 19 (arrodillado(...) posicional = figura negra y calva).

PAL["monte"] = dict(sky=("#02050e", "#0a1832", "#27415f"), ground="#050a10", tint="night")
EMB, EMB2 = "#ff6a14", "#ffd27a"
# (tronco lejano, borde lejano, tronco medio, borde medio, tronco de borde, borde, suelo, neblina)
MT = {"monte": ("#0b1624", "#2f4a68", "#070e18", "#35567a", "#04080f", "#3f6890", "#050a10", "#9fb4d8"),
      "amber": ("#2a1710", "#8a5a2a", "#1a0e09", "#9a6a34", "#0e0705", "#b07a3e", "#0f0806", "#e8c8a0"),
      "dawn":  ("#2a323c", "#a89a88", "#1a2028", "#b8a890", "#10141a", "#c8b498", "#10161c", "#f0dcc0")}

def BG_MONTE(p, seed=3, pal="monte", horizon=1300, moon_xy=(820, 640, 90), dens=1.0, stars_n=70, fogy=(1190, 1330), sun_xy=None, rows=2, edge=True):
    """monte de galería: cielo + troncos lejanos (.fz0) + troncos medios (.fz1) + suelo con pasto (.gr) + neblina (.fogb) + troncos de borde (.fz2)."""
    c = MT[pal]; r = R(seed)
    s = defs(p, pal) + sky(p, pal) + (stars(p, seed + 1, stars_n, 700) if stars_n else "")
    if moon_xy: s += moon(p, *moon_xy)
    if sun_xy: s += sun(p, *sun_xy)
    s += f'<g class="{p}-fz0">' + "".join(tronco(r.uniform(-30, 1110), 140, horizon, r.uniform(26, 46), c[0], c[1], seed + k, False, grietas=False) for k in range(int(16 * dens))) + '</g>'
    s += f'<rect y="{horizon - 170}" width="1080" height="280" fill="{c[7]}" opacity=".13" filter="url(#{p}-blur)"/>'
    s += f'<g class="{p}-fz1">' + "".join(tronco(r.uniform(-30, 1110), 40, horizon + 40, r.uniform(64, 104), c[2], c[3], seed + 30 + k, False, grietas=True) for k in range(int(7 * dens))) + '</g>'
    s += f'<rect y="{horizon}" width="1080" height="{1940 - horizon}" fill="{c[6]}"/><path d="M-40 {horizon + 8} Q540 {horizon - 30} 1120 {horizon + 8} L1120 {horizon + 80} L-40 {horizon + 80}Z" fill="{c[6]}"/>'
    s += fog(p, list(fogy), .2, c[7])
    for q in range(rows):
        s += pasto(p, horizon + 70 + q * 150, seed + 20 + q, 20 + q * 4, c[6], c[1], 40 + q * 30, 90 + q * 60, "gr")
    s += f'<g class="{p}-fz2">' + (tronco(50, -40, horizon + 120, 210, c[4], c[5], seed + 60, False) + tronco(1030, -40, horizon + 140, 240, c[4], c[5], seed + 61, False) if edge else "") + '</g>'
    return s

def MONTEJS(p, d, par=10, gr=1.5):
    return PAR(p, "fz0", -par * .5, par * .5) + PAR(p, "fz1", -par, par) + PAR(p, "fz2", -par * 1.6, par * 1.6) + FOG(p, 120) + SWAY(f".{p}-gr", gr, d * .9, "540 1700")

# ---------------------------------------------------------------- el hachador (persona viva con el hacha en la mano derecha)
def HAC(i, p, x, y, s=1.0, *, face="front", state="calm", tint=None, flip=1, axe=180, axs=.62, hat=True, shirt="#a8442c", pants="#3e3228", mustache=True, **kw):
    """leñador llanero. `axe` = giro del hacha dentro del brazo (180 = cabeza hacia abajo, 0 = hacia arriba; None = sin hacha). El hacha {i}-ax gira con el brazo {i}-aR: usa ARMAX."""
    ext = ""
    if axe is not None:
        ext = f'<g transform="translate(46,-212)"><g id="{i}-ax"><g transform="translate(0,104)">' + hacha(0, 0, axs, axe) + '</g></g></g>'
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, skin="#b07a55", hair="#16100c", shirt=shirt, pants=pants, flip=flip, tint=tint, mustache=mustache, ext=ext, **kw)

def ARMAX(i, t0, a0, a1, dur, ease="power2.in", imm=False):
    """brazo derecho + hacha a la vez (rotación sobre el hombro; −165 = hacha en alto)"""
    return "".join(FT(f"#{i}-{n}", {"rotation": a0, "svgOrigin": "0 0"}, {"rotation": a1, "duration": dur, "ease": ease, "immediateRender": imm}, round(t0, 3)) for n in ("aR", "ax"))

def AXPOSE(i, a): return "".join(SET(f"#{i}-{n}", {"rotation": a, "svgOrigin": "0 0"}, 0) for n in ("aR", "ax"))

def HACHAZOS(i, times, up=-150, dn=18, tup=.45, tdn=.13, hold=.12):
    """una serie de hachazos: sube (tup), baja de golpe (tdn) y vuelve a la pose de reposo. times = inicios"""
    js = ""
    for t in times:
        js += ARMAX(i, t, 0, up, tup, "power2.out", False) + ARMAX(i, t + tup + hold, up, dn, tdn, "power3.in", False) + ARMAX(i, t + tup + hold + tdn, dn, 0, .3, "power2.out", False)
    return js

# ---------------------------------------------------------------- ojos de brasa, manos de rana, rana
def ojos_brasa(p, cx, cy, s=1.0, *, gap=34, cls="eb", k=7, op=.9, rot=9, halo=64):
    """par de ojos como brasas: brillo suave + dos rendijas. Brillo = .{p}-{cls} (parpadeo), todo el par = .{p}-{cls}w"""
    o = f'<g class="{p}-{cls}w">' + "".join(glowc(p, cx + sx * gap * s, cy, halo * s, EMB, op, k, cls) for sx in (-1, 1))
    for sx in (-1, 1):
        o += (f'<g transform="translate({cx + sx * gap * s:.0f},{cy}) scale({s}) rotate({-sx * rot})"><path d="M-19 0 Q0 -12 19 0 Q0 10 -19 0Z" fill="{EMB2}"/>'
              f'<path d="M-10 0 Q0 -5 10 0 Q0 4 -10 0Z" fill="#fff6d0"/></g>')
    return o + '</g>'

def mano_rana(i, x, y, s=1.0, rot=0, *, skin="#8f9c8a", dk="#4a5748", pad="#b4c2ae", flip=1):
    """mano plana y larga de rana, dedos hacia arriba, muñeca en (x,y): palma ancha, cuatro dedos con almohadillas redondas y membrana entre ellos"""
    fing = ((-58, 150, -21), (-20, 186, -7), (20, 186, 7), (58, 150, 21))
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s * flip},{s})"' + (f' id="{i}"' if i else "") + '>'
    # membrana
    for (fx0, L0, a0), (fx1, L1, a1) in zip(fing, fing[1:]):
        b0 = (fx0, -120); d0 = (math.sin(math.radians(a0)), -math.cos(math.radians(a0))); b1 = (fx1, -120); d1 = (math.sin(math.radians(a1)), -math.cos(math.radians(a1)))
        pts = [(b0[0] + d0[0] * L0 * .1, b0[1] + d0[1] * L0 * .1), (b0[0] + d0[0] * L0 * .64, b0[1] + d0[1] * L0 * .64), (b1[0] + d1[0] * L1 * .64, b1[1] + d1[1] * L1 * .64), (b1[0] + d1[0] * L1 * .1, b1[1] + d1[1] * L1 * .1)]
        mx = (pts[1][0] + pts[2][0]) / 2; my = (pts[1][1] + pts[2][1]) / 2 + 20
        g += f'<path d="M{pts[0][0]:.0f} {pts[0][1]:.0f} L{pts[1][0]:.0f} {pts[1][1]:.0f} Q{mx:.0f} {my:.0f} {pts[2][0]:.0f} {pts[2][1]:.0f} L{pts[3][0]:.0f} {pts[3][1]:.0f}Z" fill="{dk}" opacity=".55"/>'
    # pulgar
    g += f'<g transform="translate(-60,-60) rotate(-62)"><path d="M-14 0 L-10 -92 L10 -92 L14 0Z" fill="{skin}"/><circle cx="0" cy="-96" r="17" fill="{pad}"/><circle cx="0" cy="-96" r="7" fill="{dk}" opacity=".5"/></g>'
    # palma
    g += f'<path d="M-54 6 C-76 -36 -84 -92 -74 -128 L74 -128 C84 -92 76 -36 54 6 Q0 20 -54 6Z" fill="{skin}"/><path d="M26 6 C58 -40 70 -92 62 -128 L74 -128 C84 -92 76 -36 54 6Z" fill="#000" opacity=".13"/>'
    g += f'<path d="M-30 -20 Q-4 -60 -26 -100 M12 -14 Q34 -60 16 -104" stroke="{dk}" stroke-width="3.4" fill="none" stroke-linecap="round" opacity=".5"/>'
    # dedos
    for fx, L, a in fing:
        g += (f'<g transform="translate({fx},-120) rotate({a})"><path d="M-17 0 L-11 {-L} L11 {-L} L17 0Z" fill="{skin}"/><path d="M5 0 L8 {-L} L11 {-L} L17 0Z" fill="#000" opacity=".12"/>'
              f'<path d="M-8 {-L * .35:.0f} l16 0 M-8 {-L * .62:.0f} l16 0" stroke="{dk}" stroke-width="3" opacity=".5"/><circle cx="0" cy="{-L - 4}" r="21" fill="{pad}"/><circle cx="0" cy="{-L - 4}" r="9" fill="{dk}" opacity=".45"/><circle cx="-7" cy="{-L - 11}" r="5" fill="#fff" opacity=".35"/></g>')
    return g + '</g>'

def rana(x, y, s=1.0, *, flip=1, col="#3f6040", belly="#b8c8a0", cls=None, eye="#f2c14e"):
    """rana sentada (≈ 190 px de ancho), mira a +x"""
    g = f'<g transform="translate({x},{y}) scale({s * flip},{s})"' + (f' class="{cls}"' if cls else "") + '>'
    g += '<ellipse cx="0" cy="4" rx="92" ry="12" fill="#000" opacity=".3"/>'
    g += f'<path d="M-82 0 C-96 -30 -78 -86 -22 -92 C30 -98 82 -76 84 -20 C84 -4 70 2 52 2 Z" fill="{col}"/>'      # cuerpo
    g += f'<path d="M-82 0 C-86 -20 -78 -40 -56 -46 C-40 -20 -30 -6 -30 0Z" fill="#000" opacity=".2"/>'              # muslo trasero
    g += f'<path d="M-20 -88 C20 -104 74 -100 86 -62 C70 -66 40 -72 -6 -64Z" fill="#fff" opacity=".12"/>'
    g += f'<path d="M30 -2 C52 -12 78 -10 90 -2 L88 4 L28 4Z" fill="{belly}" opacity=".7"/>'
    g += f'<path d="M52 -28 Q66 -4 82 0 L96 0 L96 8 L76 8 Q58 4 46 -22Z" fill="{col}"/>'                              # pata delantera
    for ex in (48, 70):
        g += f'<circle cx="{ex}" cy="-96" r="17" fill="{col}"/><circle cx="{ex + 2}" cy="-97" r="10" fill="{eye}"/><ellipse cx="{ex + 2}" cy="-97" rx="3.2" ry="8" fill="#10140c"/><circle cx="{ex - 2}" cy="-102" r="2.6" fill="#fff" opacity=".8"/>'
    g += '<path d="M54 -62 Q76 -52 92 -60" stroke="#10200f" stroke-width="3.2" fill="none" stroke-linecap="round"/><ellipse cx="22" cy="-80" rx="6" ry="4" fill="#fff" opacity=".18"/>'
    return g + '</g>'

# ---------------------------------------------------------------- espectro del hachador (alto, calvo, ojos de brasa, manos de rana)
ES_CLO, ES_CLO2, ES_RIM, ES_SK = "#14161d", "#1d2029", "#7a94b8", "#98a392"

def _esp_head(i, p, eyes=True, mouth=True):
    """cabeza calva y larga centrada en (0,0): ≈ 80 de ancho × 112 de alto"""
    g = f'<g id="{i}-head">'
    g += f'<ellipse cx="-39" cy="8" rx="8" ry="17" fill="{ES_SK}" transform="rotate(8 -39 8)"/><ellipse cx="39" cy="8" rx="8" ry="17" fill="{ES_SK}" transform="rotate(-8 39 8)"/>'
    g += f'<path d="M-38 -10 C-40 -66 -20 -90 0 -90 C20 -90 40 -66 38 -10 C38 30 22 56 0 62 C-22 56 -38 30 -38 -10Z" fill="{ES_SK}"/>'
    g += f'<path d="M-38 -10 C-40 -66 -20 -90 0 -90" stroke="{ES_RIM}" stroke-width="3" fill="none" opacity=".55"/>'
    g += '<path d="M14 -86 C34 -70 40 -40 38 -10 C38 30 22 56 0 62 C16 30 20 -30 14 -86Z" fill="#000" opacity=".16"/>'
    g += '<path d="M-24 -66 Q-8 -84 16 -82" stroke="#fff" stroke-width="6" fill="none" opacity=".28" stroke-linecap="round"/>'
    g += '<path d="M-34 -4 Q-24 18 -14 30 M34 -4 Q24 18 14 30" stroke="#000" stroke-width="8" fill="none" opacity=".2" stroke-linecap="round"/>'          # mejillas hundidas
    g += '<path d="M-30 -18 Q-18 -26 -6 -16 M30 -18 Q18 -26 6 -16" stroke="#000" stroke-width="9" fill="none" opacity=".4" stroke-linecap="round"/>'        # cejas
    for sx in (-1, 1): g += f'<ellipse cx="{sx * 17}" cy="-6" rx="13" ry="9" fill="#0a0a10" transform="rotate({-sx * 12} {sx * 17} -6)"/>'
    if eyes: g += f'<g id="{i}-eyes">' + ojos_brasa(i, 0, -6, .62, gap=27.4, cls="eb", k=9, op=.85, rot=9, halo=70) + '</g>'
    g += '<path d="M-5 14 L-3 24 M5 14 L3 24" stroke="#000" stroke-width="3.4" opacity=".5" stroke-linecap="round"/>'
    if mouth: g += '<path d="M-17 40 Q0 47 17 40" stroke="#1a1214" stroke-width="3.6" fill="none" stroke-linecap="round"/>' + "".join(f'<path d="M{mx} 41 l1 7" stroke="#d8d8c0" stroke-width="2.6" opacity=".8"/>' for mx in (-10, -4, 3, 9))
    return g + '</g>'

def espectro(i, p, x, y, s=1.0, *, flip=1, tint=None, face="front", eyes=True, axe=None, axs=1.2, shadow=True, arms="down"):
    """el Hachador Perdido: ≈ 830 px de alto a s=1 (pies en (0,0), cabeza en y≈−770). Rig: {i}-pos > {i} > {i}-body {i}-head {i}-eyes {i}-aL {i}-aR {i}-ax {i}-lL {i}-lR.
    axe = giro del hacha en la mano derecha (180 = cabeza abajo, 0 = arriba; None = sin hacha)."""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    if shadow: g += '<ellipse cx="0" cy="4" rx="80" ry="12" fill="#000" opacity=".4"/>'
    leg = (f'<path d="M-15 0 Q-18 190 -11 366 L-13 380 L13 380 L11 366 Q16 190 15 0Z" fill="{ES_CLO}"/><path d="M-15 0 Q-18 190 -11 366" stroke="{ES_RIM}" stroke-width="2.4" fill="none" opacity=".5"/>'
           f'<path d="M-13 330 l5 22 l5 -16 l6 24 l6 -20" stroke="{ES_CLO2}" stroke-width="4" fill="none"/><ellipse cx="2" cy="378" rx="25" ry="8" fill="{ES_SK}"/><path d="M-20 376 q-3 6 0 8 M-6 380 q-1 6 2 8 M8 380 q1 6 4 8" stroke="#000" stroke-width="2" opacity=".3"/>')
    g += limb(f"{i}-lL", -22, -380, leg) + limb(f"{i}-lR", 22, -380, leg)
    # torso
    g += f'<g id="{i}-body"><path d="M-48 -690 Q0 -708 48 -690 L36 -396 Q0 -386 -36 -396Z" fill="{ES_CLO}"/><path d="M-48 -690 L-36 -396" stroke="{ES_RIM}" stroke-width="2.6" opacity=".5" fill="none"/>'
    g += f'<path d="M14 -690 Q40 -690 48 -690 L36 -396 Q18 -392 10 -394Z" fill="#000" opacity=".25"/>'
    g += f'<path d="M-20 -640 l16 6 l-8 26 Z M12 -560 l20 4 l-10 30 Z M-26 -500 l14 3 l-6 24Z" fill="{ES_SK}" opacity=".55"/><path d="M-22 -600 Q0 -590 22 -600 M-24 -570 Q0 -560 24 -570" stroke="#000" stroke-width="3.6" opacity=".25" fill="none"/>'
    g += f'<path d="M-36 -404 Q0 -394 36 -404 L38 -388 Q0 -378 -38 -388Z" fill="#3a2a1a"/><path d="M-30 -396 q4 20 0 40 M-12 -394 q-3 24 -6 44 M10 -394 q4 24 8 40" stroke="{ES_CLO2}" stroke-width="5" fill="none"/>'
    g += f'<rect x="-10" y="-724" width="20" height="40" rx="9" fill="{ES_SK}"/></g>'
    # brazos largos con manos de rana
    sleeve = f'<path d="M-16 0 Q-19 70 -14 150 L14 150 Q19 70 16 0Z" fill="{ES_CLO}"/><path d="M-14 148 l4 16 l5 -12 l5 16 l5 -14 l5 12 l4 -18Z" fill="{ES_CLO}"/>'
    forearm = f'<path d="M-9 150 Q-12 240 -7 372 L7 372 Q12 240 9 150Z" fill="{ES_SK}"/><path d="M4 150 Q8 240 5 372 L7 372 Q12 240 9 150Z" fill="#000" opacity=".14"/>'
    hand = mano_rana(None, 0, 372, .5, 180, skin="#8f9c8a", dk="#4a5748")
    axe_svg = ""
    if axe is not None: axe_svg = f'<g id="{i}-ax"><g transform="translate(0,382)">' + hacha(0, 0, axs, axe) + '</g></g>'
    g += limb(f"{i}-aL", -50, -684, sleeve + forearm + hand) + limb(f"{i}-aR", 50, -684, sleeve + forearm + hand + axe_svg)
    g += f'<g transform="translate(0,-770)">{_esp_head(i, p, eyes)}</g>'
    return g + '</g></g>'

def espectro_busto(i, p, x, y, s=1.0, *, eyes=True, tint=None, mouth=True):
    """cabeza y hombros del espectro para el primer plano; cabeza centrada en (x,y)"""
    g = f'<g transform="translate({x},{y}) scale({s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    g += f'<path d="M-36 84 C-100 100 -152 142 -178 232 L-192 340 L192 340 L178 232 C152 142 100 100 36 84Z" fill="{ES_CLO}"/>'
    g += f'<path d="M-36 84 C-100 100 -152 142 -178 232 L-192 340" stroke="{ES_RIM}" stroke-width="4" fill="none" opacity=".55"/><path d="M40 90 C104 106 156 150 180 236 L192 340 L120 340 C130 220 100 130 40 90Z" fill="#000" opacity=".22"/>'
    g += f'<path d="M-34 90 Q0 200 34 90Z" fill="{ES_SK}" opacity=".75"/><path d="M-62 98 L-34 152 L-12 96Z M62 98 L34 152 L12 96Z" fill="#232733"/>'
    g += '<path d="M-20 130 Q0 138 20 130 M-24 152 Q0 160 24 152 M-26 174 Q0 182 26 174" stroke="#000" stroke-width="3.4" opacity=".25" fill="none"/>'
    g += f'<path d="M-130 190 l30 18 l-8 40 Z M96 210 l34 -8 l-2 36Z" fill="{ES_SK}" opacity=".35"/>'
    g += f'<rect x="-20" y="38" width="40" height="64" rx="14" fill="{ES_SK}"/><path d="M-20 70 Q0 82 20 70" stroke="#000" stroke-width="5" opacity=".2" fill="none"/>'
    g += _esp_head(i, p, eyes, mouth) + '</g></g>'
    return g

# ---------------------------------------------------------------- ataúd, silueta de hombre, astillas, troncos, cruz, herramientas
def ataud(i, x, y, s=1.0, rot=0, *, wood="#dcb47c", edge="#a8794a", dark="#7a5530", cross=True, cls=None):
    """ataúd de madera recién cortada visto desde arriba con un poco de grosor (≈ 150 × 380 a s=1), cabecera arriba"""
    pts = [(-40, -190), (40, -190), (76, -70), (54, 190), (-54, 190), (-76, -70)]; off = 24
    po = lambda dy=0: " ".join(f"{a},{b + dy}" for a, b in pts)
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"' + (f' class="{cls}"' if cls else "") + f'><g id="{i}">'
    g += f'<ellipse cx="0" cy="{190 + off + 10}" rx="104" ry="15" fill="#000" opacity=".35"/>'
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
        g += f'<polygon points="{a},{b} {c},{d} {c},{d + off} {a},{b + off}" fill="{dark}"/>'
    g += f'<polygon points="{po(off)}" fill="{dark}"/><polygon points="{po()}" fill="{wood}"/>'
    g += f'<polygon points="{po()}" fill="none" stroke="{edge}" stroke-width="5" stroke-linejoin="round"/>'
    g += f'<polygon points="-26,-166 26,-166 56,-66 40,166 -40,166 -56,-66" fill="none" stroke="{edge}" stroke-width="3.4" stroke-linejoin="round" opacity=".8"/>'
    g += "".join(f'<path d="M{gx} -150 Q{gx + 6} 0 {gx - 3} 160" stroke="{edge}" stroke-width="2.6" fill="none" opacity=".42"/>' for gx in (-30, -12, 8, 28))
    g += '<path d="M-60 -60 L-44 160" stroke="#fff" stroke-width="7" opacity=".28" stroke-linecap="round"/>'
    if cross: g += f'<path d="M0 -118 L0 -40 M-24 -92 L24 -92" stroke="{dark}" stroke-width="12" stroke-linecap="round" opacity=".8"/><path d="M0 -118 L0 -40 M-24 -92 L24 -92" stroke="{edge}" stroke-width="4" stroke-linecap="round" opacity=".9"/>'
    g += "".join(f'<circle cx="{cx}" cy="{cy}" r="4.4" fill="{dark}"/>' for cx, cy in ((-34, -150), (34, -150), (-48, 156), (48, 156)))
    return g + '</g></g>'

def silueta_hombre(x, y, s=1.0, *, col="#ffe9a8", cls="sh", rot=0):
    """contorno de un hombre tendido (cabeza arriba) para mostrar «su medida»: ≈ 340 de alto a s=1"""
    d = ("M0 -170 a30 32 0 1 1 .1 0Z M-34 -126 L34 -126 Q46 -126 48 -100 L50 -20 L36 -20 L34 -80 L30 40 L30 168 L6 168 L4 40 L-4 40 L-6 168 L-30 168 L-30 40 L-34 -80 L-36 -20 L-50 -20 L-48 -100 Q-46 -126 -34 -126Z")
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})" class="{cls}"><path d="{d}" fill="{col}" opacity=".16"/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="5" stroke-linejoin="round" stroke-dasharray="14 9" opacity=".95"/></g>')

def astillas(p, x, y, n=14, seed=3, *, cls="ast", spread=150, col="#e8c88a", col2="#c89a5a"):
    """astillas de madera repartidas alrededor de (x,y); clase .{p}-{cls} (CHIPS las lanza)"""
    r = R(seed); o = ""
    for k in range(n):
        a = r.uniform(0, 2 * math.pi); d = r.uniform(.25, 1) * spread; px = x + math.cos(a) * d; py = y + math.sin(a) * d * .55
        L = r.uniform(12, 30); w = r.uniform(4, 8); rot = r.uniform(0, 180)
        o += f'<g class="{p}-{cls}" transform="translate({px:.0f},{py:.0f}) rotate({rot:.0f})"><path d="M{-L} 0 L{L} {-w * .5:.1f} L{L * .8:.0f} {w * .5:.1f}Z" fill="{col if k % 3 else col2}"/></g>'
    return o

def CHIPS(p, t, *, cls="ast", up=70, dur=.9):
    """las astillas saltan hacia arriba y se desvanecen; ojo: el <g> trae su translate, así que se anima solo la opacidad y se mueve un <g> hijo vacío no existe → solo opacidad + escala"""
    return FT(f".{p}-{cls}", {"opacity": 0, "scale": .4}, {"opacity": 1, "scale": 1, "duration": .12, "ease": "power2.out", "stagger": .015, "immediateRender": False}, round(t, 3)) + TO(f".{p}-{cls}", {"opacity": 0, "duration": dur, "ease": "power1.in", "stagger": .015}, round(t + .25, 3))

def pila_troncos(x, y, s=1.0, *, n=(4, 3, 2), col="#5a3a24", end="#d8b27a", cls=None):
    """pila de troncos cortados vistos de frente (por las puntas); pies en (x,y)"""
    g = f'<g transform="translate({x},{y}) scale({s})"' + (f' class="{cls}"' if cls else "") + '><ellipse cx="0" cy="6" rx="250" ry="16" fill="#000" opacity=".35"/>'
    for row, cnt in enumerate(n):
        for k in range(cnt):
            cx = (k - (cnt - 1) / 2) * 112; cy = -46 - row * 96
            g += (f'<circle cx="{cx}" cy="{cy}" r="52" fill="{col}"/><circle cx="{cx}" cy="{cy}" r="43" fill="{end}"/><circle cx="{cx}" cy="{cy}" r="31" fill="none" stroke="#a8844e" stroke-width="3"/>'
                  f'<circle cx="{cx}" cy="{cy}" r="17" fill="none" stroke="#a8844e" stroke-width="3"/><circle cx="{cx}" cy="{cy}" r="5" fill="#8a6a3a"/>')
    return g + '</g>'

def cruz_morada(x, y, s=1.0, *, cls=None, cloth="#5a2a78", wood="#3a2a1e"):
    """cruz de madera con el paño morado de Viernes Santo; pie en (x,y), alto ≈ 640·s"""
    return (f'<g transform="translate({x},{y}) scale({s})"' + (f' class="{cls}"' if cls else "") + f'><rect x="-18" y="-640" width="36" height="640" rx="5" fill="{wood}"/><rect x="-150" y="-520" width="300" height="34" rx="5" fill="{wood}"/>'
            f'<path d="M-18 -560 L-90 -486 Q-100 -420 -70 -330 Q-44 -400 -18 -330 Q0 -250 18 -330 Q44 -420 70 -330 Q100 -420 90 -486 L18 -560Z" fill="{cloth}"/>'
            f'<path d="M-18 -560 L-90 -486 Q-100 -420 -70 -330" stroke="#a87ac8" stroke-width="4" fill="none" opacity=".6"/><rect x="-18" y="-640" width="9" height="640" fill="#fff" opacity=".08"/></g>')

def herramientas_pared(x, y, s=1.0, *, cls=None):
    """pared de tablas con el hacha, el machete y el serrucho colgados de clavos; centro del hacha ≈ (x, y)"""
    g = f'<g transform="translate({x},{y}) scale({s})"' + (f' class="{cls}"' if cls else "") + '><rect x="-330" y="-420" width="660" height="780" fill="#4a2e1c"/>'
    g += "".join(f'<path d="M{-330 + k * 110} -420 L{-330 + k * 110} 360" stroke="#1a0e08" stroke-width="4" opacity=".6"/>' for k in range(1, 6))
    g += '<rect x="-330" y="-420" width="660" height="780" fill="none" stroke="#2a1a10" stroke-width="10"/>'
    g += "".join(f'<circle cx="{cx}" cy="{cy}" r="7" fill="#aab6c6"/>' for cx, cy in ((-110, -300), (150, -300), (-230, -250)))
    g += hacha(-110, -150, .92, 0) + machete(150, -120, .9, 180) + f'<g transform="translate(-230,-90)"><path d="M0 -60 L0 90 L86 90 Z" fill="#aab6c6"/><path d="M0 -60 L0 90" stroke="#fff" stroke-width="3" opacity=".5"/><rect x="-26" y="-70" width="40" height="22" rx="6" fill="#6a4426"/></g>'
    g += cruz_palma(0, 130, 1.0)
    return g + '</g>'

def cruz_palma(x, y, s=1.0):
    """cruz tejida con hojas de palma (Semana Santa)"""
    g = f'<g transform="translate({x},{y}) scale({s})"><path d="M0 -150 L0 120 M-80 -70 L80 -70" stroke="#8aa04a" stroke-width="22" stroke-linecap="round"/><path d="M0 -150 L0 120 M-80 -70 L80 -70" stroke="#c8d27a" stroke-width="7" stroke-linecap="round" opacity=".7"/>'
    g += "".join(f'<path d="M-10 {yy} L10 {yy + 10}" stroke="#4a5a22" stroke-width="3" opacity=".6"/>' for yy in range(-130, 110, 24))
    return g + '</g>'

def ESTRELLA(p, cx, cy, s=1.0, *, cls="imp", col="#fff1b0", n=11, r0=44, r1=120, seed=2):
    """destello de impacto (estrella de puntas) con la clase .{p}-{cls}"""
    r = R(seed); pts = []
    for k in range(n * 2):
        a = math.pi * k / n; rr = (r1 if k % 2 == 0 else r0) * (r.uniform(.78, 1.1) if k % 2 == 0 else 1)
        pts.append(f"{cx + math.cos(a) * rr * s:.0f},{cy + math.sin(a) * rr * s:.0f}")
    return f'<g class="{p}-{cls}" opacity="0"><polygon points="{" ".join(pts)}" fill="{col}" opacity=".92"/><circle cx="{cx}" cy="{cy}" r="{r0 * .9 * s:.0f}" fill="#fff"/></g>'

def IMPACTO(p, t, *, cls="imp", sc=1.25, hold=.07, out=.3, svg_origin=None):
    """pop del destello: aparece, crece y se apaga"""
    return (FT(f".{p}-{cls}", {"opacity": 0, "scale": .3, "svgOrigin": svg_origin or "0 0"} if svg_origin else {"opacity": 0, "scale": .3}, {"opacity": 1, "scale": sc, "duration": .07, "ease": "power2.out", "immediateRender": False}, round(t, 3))
            + TO(f".{p}-{cls}", {"opacity": 0, "scale": sc * 1.2, "duration": out, "ease": "power2.in"}, round(t + hold, 3)))

def TOC(p, cid, txt, x, y, t0, *, size=130, col="#ffe9b0", rot=-8, out=None, stroke="#1a0e08"):
    """palabra de sonido grande («¡TOC!») centrada en (x,y). Va dentro de un <div> fijo: solo se anima escala/rotación/opacidad. -> (html, css, js)"""
    html = f'<div id="{cid}-w" class="toc-w"><div id="{cid}" class="toc">{txt}</div></div>'
    css = (f'#{cid}-w {{ position:absolute; left:{x}px; top:{int(y - size * .6)}px; width:0; height:0; }} #{cid} {{ position:absolute; left:-420px; width:840px; top:0; text-align:center; font-family:"Oswald",sans-serif; font-weight:700; '
           f'font-size:{size}px; line-height:1.1; letter-spacing:.04em; color:{col}; -webkit-text-stroke:5px {stroke}; paint-order:stroke fill; text-shadow:0 6px 24px rgba(0,0,0,.8); opacity:0; }}')
    js = FT(f"#{cid}", {"opacity": 0, "scale": .3, "rotation": rot - 8}, {"opacity": 1, "scale": 1, "rotation": rot, "duration": .22, "ease": "back.out(2.4)", "immediateRender": False}, round(t0, 3))
    if out is not None: js += TO(f"#{cid}", {"opacity": 0, "scale": 1.2, "duration": .25, "ease": "power1.in"}, round(out, 3))
    return html, css, js

def GOLPE(p, t, *, cx=None, shake=10, flash=None):
    """temblor de cámara sincronizado con un golpe + (opcional) destello de pantalla"""
    return SHAKE(p, t, shake, 6, .05)

# ---------------------------------------------------------------- personajes de la minihistoria y de la leyenda
def JOVEN(i, p, x, y, s=1.0, *, face="front", state="calm", tint=None, flip=1, axe=180, **kw):
    """el joven del hato de Cojedes: más claro de ropa que el hachador, sombrero de paja y hacha"""
    return HAC(i, p, x, y, s, face=face, state=state, tint=tint, flip=flip, axe=axe, shirt="#d8cfae", pants="#4a4a56", mustache=False, **kw)

def VIEJOS(i, p, x, y, s=1.0, *, face="front", state="calm", tint=None, flip=1, who="abuela", **kw):
    if who == "abuela": return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#c9966e", hair="#d8d4cc", shirt="#e8dcc0", skirt="#6a3a4a", flip=flip, tint=tint, old=True, hairstyle="bun", **kw)
    return person(i, p, x, y, s, "man", face, state, hat=True, skin="#b07a55", hair="#d8d4cc", shirt="#d8d2c0", pants="#3b3029", flip=flip, tint=tint, old=True, **kw)

def LARGA(p, i, t0, t1, *, rot=-160):
    """sube el brazo del espectro con el hacha: aR + ax a la vez"""
    return "".join(FT(f"#{i}-{n}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": rot, "duration": t1 - t0, "ease": "power2.out", "immediateRender": False}, round(t0, 3)) for n in ("aR", "ax"))

def ESHACHAZOS(i, times, *, up=-150, dn=18, tup=.5, tdn=.14, hold=.1):
    """hachazos del espectro (el hacha va dentro de su brazo {i}-aR): sube, cae de golpe y vuelve. `times` = inicio de cada tanda (el impacto cae en t + tup + hold)"""
    js = ""
    for t in times:
        for a0, a1, du, e, tt in ((0, up, tup, "power2.out", t), (up, dn, tdn, "power3.in", t + tup + hold), (dn, 0, .3, "power2.out", t + tup + hold + tdn)):
            js += FT(f"#{i}-aR", {"rotation": a0, "svgOrigin": "0 0"}, {"rotation": a1, "duration": du, "ease": e, "immediateRender": False}, round(tt, 3))
    return js

def COPAS_L(x0, x1, y, *, col="#050a12", seed=4, h=60):
    """franja baja de monte (copas oscuras) en el horizonte, entre x0 y x1"""
    r = R(seed); o = ""; x = x0
    while x < x1:
        rx = r.randint(46, 92); o += f'<ellipse cx="{x}" cy="{y - r.randint(0, h)}" rx="{rx}" ry="{r.randint(34, 62)}" fill="{col}"/>'; x += int(rx * .8)
    return f'<g>{o}</g>'
