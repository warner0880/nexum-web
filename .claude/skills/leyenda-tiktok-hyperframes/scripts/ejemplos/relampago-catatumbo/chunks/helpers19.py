# =========================================================== AYUDANTES · EP. 24 (El Relámpago del Catatumbo, no terror, FHD)
# ---------------- paletas del lago (PAL = cielo; ORI = agua/orillas, para AGUA, PLAYA, MUELLE…)
def _pal(k, sky, tint, far, near, w, wave, rf, fog, rock=("#565a78", "#1c2238"), jg=("#101c30", "#33507a")):
    PAL[k] = dict(sky=sky, ground=near[0], tint=tint); ORI[k] = dict(far=far, dome=(far, near[1]), jg=jg, near=near, w=w, wave=wave, rf=rf, fog=fog, rock=rock); MORV[k] = (near[0], near[1])
_pal("cat_noche", ("#070a26", "#1c1c58", "#5a3d86"), "night", "#1b1a4a", ("#090c22", "#4a4a8c"), ("#060a20", "#3a2f6e"), "#c0b4f0", "#ffdcaa", "#8c7cc8")
_pal("cat_apag", ("#03050f", "#080d24", "#121a3a"), "night", "#0a0f26", ("#04060f", "#1e2a4e"), ("#03050e", "#101a36"), "#6a7cae", "#8a9ccc", "#3a4a78")
_pal("cat_tarde", ("#241a4c", "#8a3f6c", "#f59a5c"), "dusk", "#5a2f5e", ("#1c1230", "#a85a5a"), ("#1a1438", "#d87a5c"), "#ffd4b0", "#ffe6b8", "#f0a890")
_pal("cat_teal", ("#03101c", "#0a3046", "#2a6a72"), "night", "#0e3344", ("#04121a", "#2f6a70"), ("#03101a", "#1c5662"), "#a8e0e0", "#ffe6b0", "#6ab0b4")
_pal("cat_verde", ("#04140f", "#0f3a30", "#3f7a52"), "bosque", "#12382c", ("#04120c", "#2f6a46"), ("#04140f", "#1f5a46"), "#b8e8c0", "#e8ffa8", "#7ab08a", jg=("#0a2a1c", "#2f6a40"))
_pal("cat_rosa", ("#1c1444", "#7a3a72", "#f0956e"), "dusk", "#5a3568", ("#3a1f2c", "#c87a5a"), ("#241a44", "#c8708a"), "#ffd8d0", "#ffe6c0", "#f0b0a8")
_pal("cat_ambar", ("#160e2a", "#4c2440", "#b0603a"), "amber", "#3a1f38", ("#140a14", "#7a4630"), ("#120a1c", "#8a4a3a"), "#ffc890", "#ffe0a0", "#c88a68")
_pal("cat_seca", ("#b8742e", "#e6b060", "#fbe2a4"), None, "#c08a4a", ("#7a5228", "#e8c080"), ("#7a5a34", "#caa060"), "#fff0c8", "#fff6d8", "#f8e0b0", rock=("#a8804e", "#5a3f22"))
WARMC = "#ffd49a"; HOTC = "#fff3dc"          # luz del relámpago: durazno por fuera, crema por dentro
CUYO = "#d6ff72"; CUYO2 = "#f6ffc8"          # luz del cocuyo: verde lima

# ---------------- la nube del Catatumbo (un cúmulo enorme con el relámpago por dentro)
_NPUFF = [(-.40, .10, .15), (-.24, .13, .19), (-.05, .12, .21), (.15, .13, .20), (.33, .11, .17), (.45, .08, .11), (-.31, .33, .17), (-.13, .36, .21), (.08, .38, .22), (.26, .32, .18),
          (-.20, .57, .17), (-.02, .62, .20), (.17, .57, .17), (-.10, .80, .15), (.08, .84, .16), (.24, .74, .12), (-.30, .68, .10), (.0, .95, .10)]
def _bolt(x0, y0, x1, y1, seed, n=7, amp=.16):
    r = R(seed); L = math.hypot(x1 - x0, y1 - y0); pts = [(x0, y0)]
    for k in range(1, n): f = k / n; pts.append((x0 + (x1 - x0)*f + r.uniform(-1, 1)*L*amp, y0 + (y1 - y0)*f + r.uniform(-.4, .4)*L*amp*.5))
    pts.append((x1, y1)); d_ = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in pts); br = ""
    for q in (n // 3, n // 2 + 1):
        a, b = pts[q]; s_ = 1 if r.random() > .5 else -1; br += f"M{a:.0f} {b:.0f} l{s_*L*.1:.0f} {L*.09:.0f} l{s_*L*.05:.0f} {L*.1:.0f} l{s_*L*.09:.0f} {L*.05:.0f}"
    return d_, br
def NUBE(p, cx, cy, w, h, k=0, seed=3, lit=.22, cols=("#17153f", "#2a2560", "#4a3f88"), bolts=((-.16, .52, -.3, .16), (.12, .7, .24, .3)), strike=None, hot=((-.18, .34, .34), (.16, .55, .36)), warm=WARMC, op=1.0):
    """nube del Catatumbo: base plana en (cx,cy), ancho w, alto h. Capas: silueta (cols[0]) con volumen, luz interior `.{p}-nl{k}` (opacidad inicial = lit) recortada a la nube,
    rayos finos `.{p}-nb{k}` (opacity 0) y, si strike=(x0,y0,x1,y1) en coordenadas de escena, un rayo que baja al agua. Enciéndela con DESTELLO(p, k, [t…])."""
    r = R(seed); P = [(cx + (a + r.uniform(-.02, .02))*w, cy - (b + r.uniform(-.015, .015))*h, q*min(w, h*1.05)*r.uniform(.92, 1.08)) for a, b, q in _NPUFF]
    cid = f"{p}-nc{k}"; g = f'<g class="{p}-nu{k}" opacity="{op}"><defs><clipPath id="{cid}">' + "".join(f'<circle cx="{a:.0f}" cy="{b:.0f}" r="{q:.0f}"/>' for a, b, q in P) + f'<rect x="{cx - w*.46:.0f}" y="{cy - h*.12:.0f}" width="{w*.93:.0f}" height="{h*.12:.0f}" rx="{h*.05:.0f}"/></clipPath>'
    g += f'<radialGradient id="{cid}v" cx=".36" cy=".26" r=".8"><stop offset="0" stop-color="{cols[2]}"/><stop offset=".55" stop-color="{cols[1]}" stop-opacity=".75"/><stop offset="1" stop-color="{cols[0]}" stop-opacity="0"/></radialGradient>'
    g += f'<radialGradient id="{cid}h"><stop offset="0" stop-color="{HOTC}"/><stop offset=".28" stop-color="{warm}" stop-opacity=".95"/><stop offset=".68" stop-color="#ff8f7a" stop-opacity=".34"/><stop offset="1" stop-color="#b060c0" stop-opacity="0"/></radialGradient>'
    g += f'<linearGradient id="{cid}b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{cols[0]}" stop-opacity="0"/><stop offset="1" stop-color="{cols[0]}"/></linearGradient></defs>'
    g += f'<g clip-path="url(#{cid})"><rect x="{cx - w*.7:.0f}" y="{cy - h*1.2:.0f}" width="{w*1.4:.0f}" height="{h*1.25:.0f}" fill="{cols[0]}"/>'
    for a, b, q in sorted(P, key=lambda t: t[1]): g += f'<circle cx="{a:.0f}" cy="{b:.0f}" r="{q:.0f}" fill="url(#{cid}v)" opacity=".85"/>'
    g += f'<g class="{p}-nl{k}" opacity="{lit}">' + "".join(f'<circle cx="{cx + a*w:.0f}" cy="{cy - b*h:.0f}" r="{q*w:.0f}" fill="url(#{cid}h)"/>' for a, b, q in hot)
    for a, b, q in P[6:]: g += f'<path d="M{a - q*.86:.0f} {b - q*.42:.0f} A{q*.96:.0f} {q*.96:.0f} 0 0 1 {a + q*.5:.0f} {b - q*.8:.0f}" stroke="{HOTC}" stroke-width="{max(3, q*.05):.0f}" fill="none" opacity=".5" stroke-linecap="round"/>'
    g += '</g>'
    for j, (a, b, c, e) in enumerate(bolts):
        d_, br = _bolt(cx + a*w, cy - b*h, cx + c*w, cy - e*h, seed*7 + j)
        g += f'<g class="{p}-nb{k}" opacity="0"><path d="{d_}" stroke="{warm}" stroke-width="{max(8, w*.02):.0f}" fill="none" opacity=".45" stroke-linejoin="round" stroke-linecap="round"/><path d="{d_}" stroke="#fffdf4" stroke-width="{max(4, w*.0075):.1f}" fill="none" stroke-linejoin="round" stroke-linecap="round"/><path d="{br}" stroke="#fffdf4" stroke-width="{max(2.6, w*.0045):.1f}" fill="none" stroke-linejoin="round" stroke-linecap="round"/></g>'
    g += f'<rect x="{cx - w*.7:.0f}" y="{cy - h*.26:.0f}" width="{w*1.4:.0f}" height="{h*.27:.0f}" fill="url(#{cid}b)" opacity=".8"/></g>'
    if strike:
        d_, br = _bolt(*strike, seed*11 + 3, 9, .09)
        g += f'<g class="{p}-nb{k}" opacity="0"><path d="{d_}" stroke="{warm}" stroke-width="20" fill="none" opacity=".35" stroke-linejoin="round" stroke-linecap="round"/><path d="{d_}" stroke="#fffdf4" stroke-width="6.5" fill="none" stroke-linejoin="round" stroke-linecap="round"/><path d="{br}" stroke="#fffdf4" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>'
    return g + '</g>'

def RESPL(p, cx, y, w=700, h=620, k=0, col=WARMC, op0=.05, op=1.0):
    """el resplandor de la nube: halo en el cielo y estela temblorosa en el agua (`.{p}-nr{k}`, opacidad inicial op0); DESTELLO lo enciende a la vez"""
    g = f'<g class="{p}-nr{k}" opacity="{op0}">' + glowc(p, cx, y - 60, round(w*.95), col, .34*op, 60 + k*2, "rh")
    for q in range(13):
        f = q / 12; ww = w*(.62 - .34*f)*(1 if q % 2 else .72); g += f'<rect class="{p}-rw" x="{cx - ww/2 + (q % 3 - 1)*w*.03:.0f}" y="{y + 18 + f*h:.0f}" width="{ww:.0f}" height="{8 + 6*f:.0f}" rx="6" fill="{col}" opacity="{(.62 - .42*f)*op:.2f}"/>'
    return g + '</g>'

_DEST = []      # (instante absoluto, escena) de todos los destellos: la cola de build.py comprueba el espaciado entre escenas vecinas
def DESTELLO(p, k, times, lo=.22, hi=1.0, ref=True, lo_r=.05, echo=True, bolt=True, hold=.0):
    """relámpago SEGURO (sin riesgo para fotosensibles): la luz crece DENTRO de la nube, nunca a pantalla completa; cada destello = un pico y un eco suave.
    Regla dura: ≥ 1 s entre destellos (≤ 2 picos por segundo; el límite WCAG es 3). `times` relativos a la escena."""
    for a, b in zip(times, times[1:]):
        if b - a < 1.0 - 1e-6: raise ValueError(f"{p}: destellos a {b - a:.2f} s (mínimo 1 s)")
    js = ""; _DEST.extend((round(ST[p] + t, 2), p) for t in times if p in ST)
    for t in times:
        for cls, base, top in ((f".{p}-nl{k}", lo, hi),) + (((f".{p}-nr{k}", lo_r, .95*hi),) if ref else ()):
            js += TO(cls, {"opacity": top, "duration": .12, "ease": "power2.out"}, round(t, 3))
            if echo: js += TO(cls, {"opacity": base + (top - base)*.42, "duration": .22, "ease": "sine.inOut"}, round(t + .14 + hold, 3)) + TO(cls, {"opacity": base + (top - base)*.74, "duration": .12, "ease": "sine.out"}, round(t + .38 + hold, 3))
            js += TO(cls, {"opacity": base, "duration": .46, "ease": "power1.out"}, round(t + (.52 if echo else .16) + hold, 3))
        if bolt: js += TO(f".{p}-nb{k}", {"opacity": 1, "duration": .05, "ease": "none"}, round(t + .03, 3)) + TO(f".{p}-nb{k}", {"opacity": 0, "duration": .38, "ease": "power1.in"}, round(t + .16 + hold, 3))
    return js

_SIERRA = [(0, .35), (90, .62), (190, .44), (300, .86), (400, .58), (520, .98), (640, .64), (740, .8), (860, .5), (960, .74), (1090, .4)]
def _sierra(p, y, h, col, hl, cls="sr", op=1.0, dx=0):
    pts = " L".join(f"{x + dx} {y - f*h:.0f}" for x, f in _SIERRA)
    return f'<g class="{p}-{cls}" opacity="{op}"><path d="M-60 {y + 30} L-60 {y - h*.3:.0f} L{pts} L1150 {y - h*.3:.0f} L1150 {y + 30}Z" fill="{col}"/><path d="M-60 {y - h*.3:.0f} L{pts} L1150 {y - h*.3:.0f}" stroke="{hl}" stroke-width="3.5" fill="none" opacity=".4" stroke-linejoin="round"/></g>'

_LAGOPT = {}
def LAGO(p, pal="cat_noche", hz=1180, seed=3, cloud=(540, 1150, 760, 640), lit=.22, strike=None, sierra=70, stars_n=110, moon_xy=None, sun_xy=None, k=0, water=True, fogs=True, ref=None, bolts=None, cols=None, cop=1.0, nk=None):
    """el sur del lago de Maracaibo: cielo, estrellas, la nube del Catatumbo sobre el horizonte, la sierra de Perijá muy baja, agua con ondas y la estela del relámpago. cloud=None: cielo vacío."""
    c = ORI[pal]; _LAGOPT[p] = dict(cloud=bool(cloud), water=water, fogs=fogs, sierra=bool(sierra), stars=bool(stars_n))
    s = defs(p, pal) + sky(p, pal) + (stars(p, seed, stars_n, hz - 220) if stars_n else "")
    if sun_xy: s += sun(p, *sun_xy)
    if moon_xy: s += moon(p, *moon_xy)
    s += wisps(p, seed + 9, [300, 520, 700], c["fog"], .14)
    if cloud:
        kw = dict(seed=seed, lit=lit, strike=strike, op=cop)
        if bolts is not None: kw["bolts"] = bolts
        if cols: kw["cols"] = cols
        kw.update(nk or {})
        s += NUBE(p, *cloud, k, **kw)
    if sierra: s += _sierra(p, hz + 6, sierra, c["far"], c["near"][1])
    if water: s += river(p, hz + 4, c["w"][0], c["w"][1], None, 200, c["rf"], c["wave"]) + f'<rect x="0" y="{hz + 2}" width="1080" height="4" fill="{c["wave"]}" opacity=".35"/>'
    if cloud and water: s += RESPL(p, cloud[0], hz + 8, (ref or cloud[2]*.9), 560, k)
    if fogs: s += fog(p, [hz + 4, hz + 80], .14, c["fog"])
    return s
def LAGOJS(p, d, par=8):
    o = _LAGOPT.get(p, {}); js = FT(f".{p}-wisp", {"x": -50}, {"x": 50, "duration": d, "ease": "none"}, 0)
    if o.get("cloud"): js += FT(f".{p}-nu0", {"x": -par}, {"x": par, "duration": d, "ease": "none"}, 0)
    if o.get("water"): js += FT(f".{p}-waves", {"x": -34}, {"x": 34, "duration": d, "ease": "sine.inOut"}, 0) + (FT(f".{p}-rw", {"x": -9}, {"x": 9, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .8)), "stagger": .06}, 0) if o.get("cloud") else "")
    if o.get("fogs"): js += FOG(p, 130)
    if o.get("stars"): js += FT(f".{p}-star:nth-child(3n)", {"opacity": .25}, {"opacity": .95, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.1)), "stagger": .05}, 0)
    return js

# ---------------- los palafitos (casas sobre el agua)
PCOL = [("#c8604a", "#8a3a34"), ("#4f9aa8", "#2f6070"), ("#d8a04a", "#96672c"), ("#7a8ac8", "#4a5690"), ("#6aa878", "#3c6e4c")]
def PALAF(p, x, y, s=1.0, k=0, lit=True, roof=("#8a7a78", "#584c54"), flip=1, porch=True, tint=None, win="win", refl=True, hang=False, pal="cat_noche"):
    """palafito visto de frente: (x,y) = línea de agua bajo el centro. Pilotes, plataforma, tablas de color (k = 0..4), techo de zinc, puerta y ventana (`.{p}-win` = luz de adentro) y porche a un lado"""
    a, b = PCOL[k % 5]; f = f' filter="url(#{p}-t-{tint})"' if tint else ""; W, H = 300, 190; g = f'<g transform="translate({x},{y}) scale({s*flip},{s})"{f}>'
    if refl: g += f'<g opacity=".4"><path d="M-190 6 L250 6 L236 70 L-176 70Z" fill="#000" opacity=".4"/><path d="M-176 70 L236 70 L220 130 L-160 130Z" fill="#000" opacity=".2"/>' + "".join(f'<path d="M{-160 + q*24} {24 + q*13} q40 -7 80 0 t80 0 t80 0" stroke="{ORI[pal]["wave"]}" stroke-width="4" fill="none" opacity=".4"/>' for q in range(6)) + '</g>'
    for px in (-160, -84, 0, 84, 160, 236): g += f'<rect x="{px - 7}" y="-96" width="14" height="{112}" fill="#2c1e1a"/><rect x="{px - 7}" y="-96" width="5" height="112" fill="#6a4a38" opacity=".7"/>'
    g += '<path d="M-160 -50 L-84 -20 M0 -50 L84 -20 M84 -50 L0 -20" stroke="#2c1e1a" stroke-width="6"/>'
    g += f'<rect x="-186" y="-108" width="440" height="18" rx="4" fill="#5a3f30"/><rect x="-186" y="-108" width="440" height="6" fill="#a87a56"/>'
    g += f'<rect x="{-W//2}" y="{-108 - H}" width="{W}" height="{H}" fill="{a}"/>' + "".join(f'<path d="M{-W//2} {-108 - H + q*21} L{W//2} {-108 - H + q*21}" stroke="{b}" stroke-width="3.4" opacity=".75"/>' for q in range(1, 9)) + f'<rect x="{-W//2}" y="{-108 - H}" width="{W}" height="26" fill="#000" opacity=".28"/><rect x="60" y="{-108 - H}" width="90" height="{H}" fill="#000" opacity=".1"/>'
    li, dk = ("#ffd27a", "#fff0b8") if lit else ("#12122a", "#1c1c3a")
    g += f'<rect x="34" y="-252" width="76" height="144" fill="{b}"/><rect x="42" y="-244" width="60" height="136" fill="#12122a"/><rect x="-116" y="-248" width="104" height="82" fill="{b}"/><rect x="-108" y="-240" width="88" height="66" fill="#12122a"/>'
    g += f'<g class="{p}-{win}" opacity="{1 if lit else 0}"><circle cx="-10" cy="-190" r="250" fill="url(#{p}-lamp)" opacity=".5"/><rect x="42" y="-244" width="60" height="136" fill="#ffd27a"/><rect x="-108" y="-240" width="88" height="66" fill="#ffd27a"/><rect x="-108" y="-240" width="88" height="22" fill="#fff0b8" opacity=".7"/>'
    if refl: g += "".join(f'<rect x="{-86 + (q % 2)*14}" y="{16 + q*20}" width="{60 - q*5}" height="7" rx="3" fill="#ffd27a" opacity="{.6 - q*.09:.2f}"/><rect x="{52 - (q % 2)*10}" y="{16 + q*20}" width="{46 - q*4}" height="7" rx="3" fill="#ffd27a" opacity="{.6 - q*.09:.2f}"/>' for q in range(6))
    g += f'</g><path d="M-64 -240 L-64 -174 M-108 -207 L-20 -207" stroke="{b}" stroke-width="5"/>'
    g += f'<path d="M-186 -282 L-120 -372 L120 -372 L186 -282Z" fill="{roof[0]}"/>' + "".join(f'<path d="M{-170 + q*31} -284 L{-112 + q*20.6:.0f} -370" stroke="{roof[1]}" stroke-width="5"/>' for q in range(12)) + f'<path d="M-186 -282 L186 -282 L182 -270 L-182 -270Z" fill="{roof[1]}"/><path d="M-120 -372 L120 -372" stroke="#fff" stroke-opacity=".35" stroke-width="5"/>'
    if porch:
        g += '<rect x="238" y="-262" width="10" height="156" fill="#4a3428"/><path d="M160 -288 L262 -256 L262 -244 L150 -272Z" fill="' + roof[1] + '"/><path d="M160 -160 L248 -160 M160 -136 L248 -136" stroke="#6a4a38" stroke-width="7"/>'
        if hang: g += '<path d="M156 -230 Q200 -140 244 -230 L244 -220 Q200 -116 156 -220Z" fill="#e8b84a"/>'
    return g + '</g>'
def PASAR(p, x0, x1, y, s=1.0, tint=None):
    """pasarela de tablas sobre pilotes entre casas (planchada)"""
    f = f' filter="url(#{p}-t-{tint})"' if tint else ""; n = int((x1 - x0) / (90*s)); g = f'<g{f}>'
    for q in range(n + 1): g += f'<rect x="{x0 + q*(x1 - x0)/max(1, n) - 5*s:.0f}" y="{y - 96*s:.0f}" width="{10*s:.0f}" height="{110*s:.0f}" fill="#241814"/>'
    return g + f'<rect x="{x0}" y="{y - 106*s:.0f}" width="{x1 - x0}" height="{14*s:.0f}" fill="#5a3f30"/><rect x="{x0}" y="{y - 106*s:.0f}" width="{x1 - x0}" height="{5*s:.0f}" fill="#a87a56"/></g>'
def MUELLE(p, y, pal="cat_apag", h=520, col=("#4a3428", "#7a563e", "#1c120e"), edge=True):
    """el borde de la casa en primer plano: tablas en fuga (de y hacia abajo) y, debajo del borde, el agua. (y = canto lejano)"""
    g = f'<path d="M-60 {y} L1140 {y} L1300 {y + h} L-220 {y + h}Z" fill="{col[0]}"/>'
    for q in range(-9, 10): g += f'<path d="M{540 + q*66} {y} L{540 + q*66*2.0:.0f} {y + h}" stroke="{col[2]}" stroke-width="6" opacity=".7"/><path d="M{545 + q*66} {y} L{549 + q*66*2.0:.0f} {y + h}" stroke="{col[1]}" stroke-width="3" opacity=".5"/>'
    return g + f'<rect x="-60" y="{y - 6}" width="1200" height="14" fill="{col[1]}"/><rect x="-60" y="{y - 6}" width="1200" height="5" fill="#fff" opacity=".16"/>' + "".join(f'<circle cx="{120 + q*140}" cy="{y + 26}" r="4" fill="{col[2]}"/>' for q in range(7))

# ---------------- los cocuyos
def _cug(p, col=CUYO, core=CUYO2, k=0): return f'<radialGradient id="{p}-cu{k}"><stop offset="0" stop-color="{core}"/><stop offset=".22" stop-color="{col}" stop-opacity=".95"/><stop offset=".5" stop-color="{col}" stop-opacity=".28"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
def CUYOS(p, pts, cls="cu", groups=5, col=CUYO, core=CUYO2, k=0, op=1.0):
    """enjambre de puntos de luz: pts = [(x, y, r)] (r = radio del núcleo; el halo mide 4,2·r). Se reparten en `groups` grupos `.{p}-{cls}g0…` que titilan y derivan por separado (CUYJS)"""
    G = [[] for _ in range(groups)]
    pts = [(x, y, min(r_, 5.4) if 800 < y < 1060 else r_) for x, y, r_ in pts]      # en la franja de subtítulos, luces pequeñas (lint W8)
    for j, (x, y, r_) in enumerate(pts): G[j % groups].append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r_*4.2:.1f}" fill="url(#{p}-cu{k})"/><circle cx="{x:.0f}" cy="{y:.0f}" r="{r_*.8:.1f}" fill="{core}"/>')
    return f'<defs>{_cug(p, col, core, k)}</defs><g class="{p}-{cls}" opacity="{op}">' + "".join(f'<g class="{p}-{cls}g{q}">{"".join(v)}</g>' for q, v in enumerate(G)) + '</g>'
def CUYJS(p, d, cls="cu", groups=5, lo=.35, amp=10, per=.9):
    js = ""
    for q in range(groups):
        pr = per * (1 + .17*q); js += FT(f".{p}-{cls}g{q}", {"opacity": lo if q % 2 else 1}, {"opacity": 1 if q % 2 else lo, "duration": pr, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / pr))}, 0)
        js += FT(f".{p}-{cls}g{q}", {"x": -amp*(1 - q*.3), "y": amp*(.6 - q*.3)}, {"x": amp*(1 - q*.35), "y": -amp*(1 - q*.25), "duration": d, "ease": "sine.inOut"}, 0)
    return js
def P_RECT(n, x0, x1, y0, y1, seed=1, r=(2.4, 5.2)): q = R(seed); return [(q.uniform(x0, x1), q.uniform(y0, y1), q.uniform(*r)) for _ in range(n)]
def P_NUBE(n, cx, cy, w, h, seed=1, r=(3, 7)):
    """puntos dentro de la silueta de NUBE (la nube hecha de cocuyos)"""
    q = R(seed); out = []
    while len(out) < n:
        a, b, z = q.choice(_NPUFF); t = q.uniform(0, 6.283); m = z*min(w, h*1.05)*math.sqrt(q.random()); out.append((cx + a*w + m*math.cos(t), min(cy, cy - b*h + m*math.sin(t)), q.uniform(*r)))
    return out
def P_LINEA(paths, step=20, seed=1, r=(3, 5.4), jit=5):
    """puntos a lo largo de polilíneas/curvas: paths = [[(x,y)…]…] (se suaviza con interpolación lineal densa)"""
    q = R(seed); out = []
    for P in paths:
        acc = 0.0
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            L = math.hypot(x1 - x0, y1 - y0); t = acc
            while t < L: f = t / L; out.append((x0 + (x1 - x0)*f + q.uniform(-jit, jit), y0 + (y1 - y0)*f + q.uniform(-jit, jit), q.uniform(*r))); t += step
            acc = t - L
    return out
def P_ESPIRAL(n, x0, y0, x1, y1, turns=2.2, w0=60, w1=360, seed=1, r=(2.6, 6.2), jit=26):
    """columna de luces que sube en espiral de (x0,y0) a (x1,y1), abriéndose de w0 a w1"""
    q = R(seed); out = []
    for k in range(n):
        f = (k + q.random()) / n; a = f*turns*6.283 + q.choice((0, 3.14)); w = w0 + (w1 - w0)*f
        out.append((x0 + (x1 - x0)*f + math.cos(a)*w*.5 + q.uniform(-jit, jit), y0 + (y1 - y0)*f + math.sin(a)*w*.13 + q.uniform(-jit, jit), q.uniform(*r)*(1.1 - .5*f)))
    return out

def COCUYO(i, p, x, y, s=1.0, rot=0, lit=1.0, glow_r=330):
    """el cocuyo de cerca, visto desde arriba (cabeza hacia arriba): cuerpo alargado pardo con estrías y las DOS luces verdes del tórax. ids {i} (mueve), {i}-gl (luces y halo), {i}-lg (patas), {i}-an (antenas). ≈ 300 px de alto a s=1"""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"><g class="{i}-hl">{glowc(p, 0, -76, glow_r, CUYO, .6, 70 + sum(map(ord, i)) % 25, "cg")}</g><ellipse cx="8" cy="20" rx="62" ry="150" fill="#000" opacity=".28"/><g id="{i}-lg" stroke="#2a1a12" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round">'
    for sx in (-1, 1): g += f'<path d="M{sx*40} -58 L{sx*82} -92 L{sx*98} -128"/><path d="M{sx*46} -4 L{sx*96} 2 L{sx*120} 34"/><path d="M{sx*44} 44 L{sx*88} 78 L{sx*98} 124"/>'
    g += f'</g><g id="{i}-an" stroke="#3a2418" stroke-width="6" fill="none" stroke-linecap="round"><path d="M-14 -146 Q-40 -172 -62 -170"/><path d="M14 -146 Q40 -172 62 -170"/></g>'
    g += '<ellipse cx="0" cy="-138" rx="25" ry="19" fill="#2a1a12"/><circle cx="-18" cy="-144" r="7" fill="#0c0806"/><circle cx="18" cy="-144" r="7" fill="#0c0806"/>'
    g += '<path d="M-36 -126 Q0 -142 36 -126 Q50 -98 52 -60 L38 -50 L-38 -50 L-52 -60 Q-50 -98 -36 -126Z" fill="#4a2f1e"/><path d="M-26 -118 Q0 -130 26 -118" stroke="#fff" stroke-opacity=".2" stroke-width="6" fill="none" stroke-linecap="round"/>'
    g += '<path d="M-46 -44 Q0 -54 46 -44 Q58 40 30 116 Q14 150 0 160 Q-14 150 -30 116 Q-58 40 -46 -44Z" fill="#5e3d26"/><path d="M0 -48 L0 158" stroke="#2a1a12" stroke-width="4"/>'
    for q in (-32, -20, -9, 9, 20, 32): g += f'<path d="M{q} -42 Q{q*1.15:.0f} 40 {q*.5:.0f} 124" stroke="#2a1a12" stroke-width="2.6" fill="none" opacity=".65"/>'
    g += '<path d="M-36 -34 Q-46 30 -26 92" stroke="#fff" stroke-opacity=".16" stroke-width="9" fill="none" stroke-linecap="round"/>'
    g += f'<g id="{i}-gl" opacity="{lit}">{glowc(p, -31, -78, 62, CUYO, .8, 20 + sum(map(ord, i)) % 9, "cg")}{glowc(p, 31, -78, 62, CUYO, .8, 20 + sum(map(ord, i)) % 9, "cg")}<path d="M-38 -48 Q0 -40 38 -48 L34 20 Q0 40 -34 20Z" fill="{CUYO}" opacity=".16"/>' + "".join(f'<ellipse cx="{sx*31}" cy="-78" rx="17" ry="21" fill="{CUYO}"/><ellipse cx="{sx*31}" cy="-80" rx="10" ry="13" fill="#fbffe0"/>' for sx in (-1, 1)) + '</g>'
    return g + '</g></g>'
def COCJS(i, d, per=.8, lo=.72): return FT(f".{i}-hl", {"opacity": lo}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0) + FT(f"#{i}-gl", {"opacity": lo}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0) + FT(f"#{i}-an", {"rotation": -4, "svgOrigin": "0 -140"}, {"rotation": 5, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0)

# ---------------- el frasco de la niña
_FJ = "M-62 -196 Q-84 -184 -84 -160 L-84 -20 Q-84 0 -62 0 L62 0 Q84 0 84 -20 L84 -160 Q84 -184 62 -196Z"
_FPOS = [(-42, -34, 20), (18, -24, -30), (48, -60, 60), (-14, -72, -60), (-52, -104, 10), (34, -112, -20), (0, -134, 40), (-34, -154, -40), (50, -154, 15), (6, -46, 80)]
def FRASCOC(i, p, x, y, s=1.0, n=9, lid=True, glow=1.0, k=0, bugs=True, rot=0, r_glow=360):
    """frasco de vidrio de boca ancha con cocuyos; (x,y) = base. ids {i}, {i}-gl (resplandor), {i}-lid (tapa); cada cocuyo `.{i}-ck` (luz) sobre su cuerpecito. 230 px de alto a s=1"""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"><g id="{i}-gl" opacity="{glow}">{glowc(p, 0, -96, r_glow, CUYO, .62, 40 + k, "fgl")}{glowc(p, 0, -96, 130, "#f4ffb0", .55, 41 + k, "fgl2")}</g><ellipse cx="0" cy="2" rx="86" ry="10" fill="#000" opacity=".35"/>'
    g += f'<path d="{_FJ}" fill="#dff4ff" opacity=".13"/><path d="M-70 -14 Q0 -30 70 -14 L66 -4 Q0 4 -66 -4Z" fill="#2c4a22"/><path d="M-30 -16 Q-6 -70 34 -92 M4 -58 Q-22 -84 -28 -110" stroke="#4a6a2c" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M34 -92 q22 -10 28 -30 q-26 0 -28 30Z M-28 -110 q-22 -6 -30 -24 q26 -4 30 24Z" fill="#4f8a3a"/>'
    if bugs:
        g += f'<defs>{_cug(p, k=80 + k)}</defs>'
        for a, b, q in _FPOS[:n]: g += f'<g transform="translate({a},{b}) rotate({q})"><ellipse cx="0" cy="3" rx="6.5" ry="15" fill="#3a2416"/><g class="{i}-ck"><circle cx="0" cy="-7" r="34" fill="url(#{p}-cu{80 + k})"/><circle cx="-4" cy="-7" r="4" fill="#fbffe0"/><circle cx="4" cy="-7" r="4" fill="#fbffe0"/></g></g>'
    g += f'<path d="{_FJ}" fill="none" stroke="#e6f6ff" stroke-width="5" opacity=".72"/><path d="M-66 -166 Q-72 -90 -66 -34" stroke="#fff" stroke-width="9" fill="none" opacity=".5" stroke-linecap="round"/><path d="M62 -150 L62 -110" stroke="#fff" stroke-width="5" opacity=".35" stroke-linecap="round"/><rect x="-60" y="-210" width="120" height="16" rx="6" fill="#dff4ff" opacity=".3"/><path d="M-60 -204 L60 -204" stroke="#fff" stroke-width="3" opacity=".6"/>'
    if lid: g += f'<g id="{i}-lid"><rect x="-68" y="-236" width="136" height="34" rx="7" fill="#9aa4b4"/><rect x="-68" y="-236" width="136" height="11" rx="5" fill="#dfe6f0"/>' + "".join(f'<path d="M{-58 + q*13} -224 L{-58 + q*13} -205" stroke="#5a6474" stroke-width="3"/>' for q in range(10)) + "".join(f'<ellipse cx="{-30 + q*20}" cy="-232" rx="4" ry="2" fill="#2a3040"/>' for q in range(4)) + '</g>'
    return g + '</g></g>'
def FRJS(i, d, lo=.45, per=.5): return FT(f".{i}-ck", {"opacity": lo}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "stagger": .13}, 0) + FT(f"#{i}-gl", {"scale": .95, "transformOrigin": "50% 50%"}, {"scale": 1.06, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9))}, 0)

def SOMBRA(p, cx, cy, r, op=.86, col="#02030c", mid=.45, cls="sb", k=0):
    """todo queda a oscuras menos el círculo de luz alrededor de (cx,cy): velo con un agujero suave (el frasco es la única luz)"""
    return f'<defs><radialGradient id="{p}-sb{k}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{r}"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{op*.32:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="{op}"/></radialGradient></defs><rect class="{p}-{cls}" x="-200" y="-200" width="1480" height="2320" fill="url(#{p}-sb{k})"/>'

# ---------------- los personajes (ropa sencilla de uso diario; sin adornos inventados)
def _VESTIDO(c, c2): return (f'<path d="M-34 -224 Q0 -238 34 -224 L40 -150 L66 -46 Q0 -26 -66 -46 L-40 -150Z" fill="{c}"/><path d="M16 -228 Q28 -228 34 -224 L40 -150 L66 -46 Q44 -38 26 -36 Q30 -130 16 -228Z" fill="#000" opacity=".12"/><path d="M-62 -62 Q0 -42 62 -62" stroke="{c2}" stroke-width="7" fill="none"/>'
                            f'<path d="M-38 -152 Q0 -142 38 -152" stroke="{c2}" stroke-width="7" fill="none"/><path d="M-20 -228 Q0 -210 20 -228" stroke="{c2}" stroke-width="5" fill="none"/><path d="M-16 -140 L-30 -44 M14 -140 L24 -42" stroke="#000" stroke-opacity=".12" stroke-width="4"/>')
NSK = "#b9805a"
def LUCIA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, jar=False, **kw):
    """la niña de los palafitos: dos trenzas y vestido amarillo. jar=True: abraza el frasco (ids {i}f)"""
    bx = _VESTIDO("#f0b83c", "#c8603a") + kw.pop("bext", ""); h = kw.pop("hold", "") or ""
    if jar: h += FRASCOC(f"{i}f", p, 0, -106, .56, 8, True, .5, kw.pop("jk", 0), r_glow=420) + f'<path d="M-44 -196 Q-70 -150 -46 -128 Q-20 -112 14 -120" stroke="{NSK}" stroke-width="19" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M44 -196 Q72 -160 52 -142 Q28 -128 -6 -142" stroke="{NSK}" stroke-width="19" fill="none" stroke-linecap="round" stroke-linejoin="round"/><circle cx="-43" cy="-200" r="14" fill="#f0b83c"/><circle cx="43" cy="-200" r="14" fill="#f0b83c"/>'
    g = person(i, p, x, y, s * .72, "kid", face, state, hat=False, skin=NSK, hair="#1c120e", shirt="#f0b83c", pants=NSK, skirt="#f0b83c", hairstyle="braid", kidk=True, flip=flip, tint=tint, bext=bx, hold=h or None, **kw)
    if jar: g = g.replace(f'<g id="{i}-aL">', f'<g id="{i}-aL" opacity="0">').replace(f'<g id="{i}-aR">', f'<g id="{i}-aR" opacity="0">')
    return g.replace("#e0457b", "#e85a4a")
def VECP(i, p, x, y, s=1.0, k=0, **kw): return VEC(i, p, x, y, s, k, **kw)
def BARI(i, p, x, y, s=1.0, woman=False, face="front", state="calm", tint=None, flip=1, old=False, **kw):
    """barí de hoy y de siempre: camisa de algodón lisa; ella, falda tejida color tierra"""
    h = "#d8d4cc" if old else "#15100c"
    if woman: return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#a46d49", hair=h, shirt="#dcc8a0", skirt="#8a4a34", hairstyle="long", tint=tint, flip=flip, old=old, **kw)
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#a9714c", hair=h, shirt="#cdb88c", pants="#5a4030", tint=tint, flip=flip, old=old, **kw)
def WAYUU(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, old=False, col="#c8402f", col2="#8e2a24", **kw):
    """mujer wayuu con su manta: vestido ancho y largo de un solo color, hasta los pies"""
    m = (f'<path d="M-36 -226 Q0 -240 36 -226 Q88 -196 98 -120 Q104 -60 98 -6 Q50 10 0 6 Q-50 10 -98 -6 Q-104 -60 -98 -120 Q-88 -196 -36 -226Z" fill="{col}"/><path d="M30 -228 Q88 -196 98 -120 Q104 -60 98 -6 Q74 4 52 6 Q66 -120 30 -228Z" fill="#000" opacity=".14"/>'
         f'<path d="M-24 -231 Q0 -204 24 -231" stroke="{col2}" stroke-width="9" fill="none"/><path d="M0 -212 L0 -150" stroke="{col2}" stroke-width="5"/><path d="M-97 -26 Q-50 -10 0 -14 Q50 -10 97 -26" stroke="{col2}" stroke-width="7" fill="none"/><path d="M-40 -190 Q-62 -100 -58 -12 M36 -190 Q46 -100 34 -10 M-6 -140 Q-14 -70 -12 -8" stroke="#000" stroke-opacity=".14" stroke-width="5" fill="none"/>')
    return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#a8704a", hair="#d8d4cc" if old else "#15100c", shirt=col, skirt=col, hairstyle="long", tint=tint, flip=flip, old=old, bext=m, **kw)
def YUKPA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, woman=False, **kw):
    """yukpa de la sierra de Perijá: manta de algodón crudo con franja parda"""
    return person(i, p, x, y, s, "woman" if woman else "man", face, state, hat=False, skin="#a26a46", hair="#15100c", shirt="#e2d6b8", pants="#5a4a3a", skirt="#e2d6b8", poncho=("#e2d6b8", "#8a5a3a"), tint=tint, flip=flip, **kw)
def MARINO(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    return person(i, p, x, y, s, "man", face, state, hat=True, skin="#b07a55", hair="#1a1410", shirt="#e0e4e0", pants="#2f3f5a", scarf="#b8402c", mustache=True, tint=tint, flip=flip, **kw)

# ---------------- la casa comunal barí, el cardón, la piragua, la tierra seca, el globo, el cuaderno
def BOHIO(p, x, y, s=1.0, lit=True, col=("#6a5030", "#3c2c1a", "#c8a05a")):
    """casa comunal barí: techo de palma largo y ovalado que baja hasta el suelo; una puerta baja con luz adentro"""
    g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="6" rx="420" ry="24" fill="#000" opacity=".35"/><path d="M-410 0 C-390 -170 -260 -300 -120 -318 L120 -318 C260 -300 390 -170 410 0Z" fill="{col[0]}"/><path d="M120 -318 C260 -300 390 -170 410 0 L230 0 C220 -160 180 -270 120 -318Z" fill="{col[1]}" opacity=".55"/>'
    for q in range(-11, 12): g += f'<path d="M{q*11} -314 Q{q*28} -190 {q*36} -4" stroke="{col[1]}" stroke-width="5" fill="none" opacity=".6"/>'
    for yy, w in ((-236, 300), (-160, 352), (-84, 388)): g += f'<path d="M{-w} {yy + 34} Q0 {yy - 16} {w} {yy + 34}" stroke="{col[2]}" stroke-width="5" fill="none" opacity=".4"/>'
    g += f'<path d="M-120 -318 L120 -318" stroke="{col[2]}" stroke-width="12" stroke-linecap="round"/><path d="M-62 0 L-62 -86 Q0 -140 62 -86 L62 0Z" fill="#120b08"/>'
    if lit: g += f'<g class="{p}-win"><circle cx="0" cy="-50" r="230" fill="url(#{p}-lamp)" opacity=".7"/><path d="M-48 0 L-48 -78 Q0 -122 48 -78 L48 0Z" fill="#ffc860"/></g>'
    return g + '</g>'
def CARDON(x, y, s=1.0, col="#2c4a3a", hl="#7aa07a"):
    """cardón de La Guajira (cacto columnar con brazos)"""
    A = [("M0 0 L0 -330", 46), ("M0 -130 Q-90 -130 -90 -190 L-90 -270", 34), ("M0 -176 Q82 -176 82 -230 L82 -318", 34)]; g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="4" rx="70" ry="10" fill="#000" opacity=".3"/>'
    for d_, w in A: g += f'<path d="{d_}" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round"/><path d="{d_}" stroke="{hl}" stroke-width="4" fill="none" stroke-linecap="round" opacity=".5" transform="translate({-w*.22:.0f},0)"/><path d="{d_}" stroke="#000" stroke-width="4" fill="none" stroke-linecap="round" opacity=".25" transform="translate({w*.2:.0f},0)"/>'
    return g + '</g>'
def PIRAGUA(i, p, crew="", tint=None, lamp=True, sail=("#e8dcc0", "#b8a480"), k=0):
    """piragua de vela del lago, de lado, proa a la derecha; (0,0) = línea de flotación. ids {i}-rk (cabeceo), {i}-sail, `.{p}-{i}lt` (luz del farol)"""
    f = f' filter="url(#{p}-t-{tint})"' if tint else ""; g = f'<g{f}><g id="{i}-rk"><ellipse cx="0" cy="34" rx="330" ry="16" fill="#000" opacity=".3"/><rect x="-14" y="-600" width="18" height="590" rx="6" fill="#4a3222"/>'
    g += f'<g id="{i}-sail"><path d="M8 -590 Q214 -430 236 -92 Q120 -70 8 -84Z" fill="{sail[0]}"/><path d="M8 -590 Q150 -400 150 -84 Q90 -76 8 -84Z" fill="#fff" opacity=".18"/><path d="M8 -420 Q110 -400 178 -372 M8 -250 Q130 -232 222 -222" stroke="{sail[1]}" stroke-width="5" fill="none"/><path d="M-20 -540 Q-130 -360 -196 -76 L-20 -84Z" fill="{sail[0]}" opacity=".9"/><path d="M-20 -300 Q-90 -280 -136 -232" stroke="{sail[1]}" stroke-width="4" fill="none"/></g>'
    g += f'<path d="M-5 -600 L-300 -60 M-5 -600 L292 -66" stroke="#2a1c14" stroke-width="3.4"/>{crew}<path d="M-306 -66 Q-290 16 -200 34 L190 34 Q276 18 316 -84 Q170 -52 0 -52 Q-170 -50 -306 -66Z" fill="#5a3826"/><path d="M-306 -66 Q-170 -50 0 -52 Q170 -52 316 -84 L306 -62 Q170 -32 0 -32 Q-170 -30 -302 -46Z" fill="#a8764a"/><path d="M-286 -14 Q0 14 284 -26" stroke="#2a180c" stroke-width="4" fill="none" opacity=".5"/>'
    if lamp: g += f'<g transform="translate(286,-120)">{glowc(p, 0, 0, 240, "#ffbf5a", .8, 30 + k, i + "lt")}<path d="M0 -30 L0 -52 M-6 34 L-2 60" stroke="#2a1c14" stroke-width="5"/><rect x="-13" y="-28" width="26" height="46" rx="5" fill="#ffd98a"/><rect x="-17" y="-36" width="34" height="9" rx="3" fill="#2a1c14"/><rect x="-17" y="16" width="34" height="8" rx="3" fill="#2a1c14"/></g>'
    return g + '</g></g>'
def PIRJS(i, d, deg=2.2, per=1.7): return FT(f"#{i}-rk", {"rotation": -deg, "svgOrigin": "0 0"}, {"rotation": deg, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0) + FT(f"#{i}-sail", {"scaleX": .95, "svgOrigin": "-5 0"}, {"scaleX": 1.03, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.1))}, 0)
def SEQUIA(p, y0=1180, seed=4, cols=("#c09258", "#a87a44", "#4a2e18", "#f0d098"), dens=9):
    """lecho seco y agrietado en perspectiva: placas de barro (celdas de Voronoi en planta, proyectadas) separadas por grietas que se abren hacia el primer plano"""
    from scipy.spatial import Voronoi
    r = R(seed); N, M = dens + 8, dens; pts = [((j + r.uniform(.12, .88) + (.5 if q % 2 else 0)) / N * 3.4 - 1.7, (q + r.uniform(.12, .88)) / M * 1.5 - .1) for q in range(M + 2) for j in range(N)]
    V = Voronoi(pts); H = 1960 - y0
    def pr(u, v): z = max(.0, min(1.35, v)); f = z*z*.72 + z*.28; return 540 + u*(300 + 860*f), y0 + H*f
    g = f'<rect x="-20" y="{y0}" width="1120" height="{H + 40}" fill="{cols[2]}"/>'
    for k, (u, v) in sorted(enumerate(pts), key=lambda t: t[1][1]):
        reg = V.regions[V.point_region[k]]
        if not reg or -1 in reg: continue
        P = [V.vertices[q] for q in reg]
        if any(abs(a) > 3 or b < -.4 or b > 2 for a, b in P): continue
        cu, cv = sum(a for a, _ in P)/len(P), sum(b for _, b in P)/len(P); m = .9 - .02*max(0, v)
        Q = [pr(cu + (a - cu)*m, cv + (b - cv)*m) for a, b in P]; d_ = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in Q) + "Z"; w = 4 + 10*max(0, min(1, v))
        c = cols[0] if r.random() > .4 else cols[1]; top = sorted(Q, key=lambda t: t[1])[:2]
        g += f'<path d="{d_}" fill="{cols[2]}" transform="translate(0,{w*.7:.0f})" opacity=".6"/><path d="{d_}" fill="{c}" stroke="{c}" stroke-width="{w:.0f}" stroke-linejoin="round"/><path d="M{top[0][0]:.0f} {top[0][1]:.0f} L{top[1][0]:.0f} {top[1][1]:.0f}" stroke="{cols[3]}" stroke-width="{w*.4:.1f}" opacity=".7" stroke-linecap="round"/>'
    return g
_AMER = ["M-190 -330 Q-120 -372 -40 -350 Q20 -340 30 -300 Q-4 -270 -30 -238 Q-60 -222 -72 -196 Q-104 -190 -118 -214 Q-150 -224 -166 -262Z", "M-96 -192 Q-66 -196 -58 -170 Q-44 -150 -26 -146 L-34 -134 Q-62 -140 -74 -158Z",
         "M-32 -140 Q10 -168 60 -150 Q90 -130 104 -100 Q164 -84 168 -40 Q150 6 118 40 Q104 92 62 116 Q44 160 24 196 Q12 240 20 262 Q-6 250 -14 206 Q-20 130 -14 78 Q-52 34 -62 -24 Q-62 -90 -32 -140Z"]
def GLOBOT(p, cx, cy, r=330, dots=26, seed=5):
    """la Tierra de noche con América de frente; destellos sueltos `.{p}-gd` y el del Catatumbo `.{p}-gm` en (gx,gy). -> (svg, (gx, gy)). El mapa gira con {p}-gl"""
    q = R(seed); k = r / 380; g = f'<defs><radialGradient id="{p}-gt" cx=".36" cy=".3" r=".85"><stop offset="0" stop-color="#3a6ab0"/><stop offset=".55" stop-color="#16356e"/><stop offset="1" stop-color="#050c24"/></radialGradient><radialGradient id="{p}-gsh" cx=".34" cy=".3" r=".78"><stop offset=".45" stop-color="#020614" stop-opacity="0"/><stop offset="1" stop-color="#020614" stop-opacity=".78"/></radialGradient><clipPath id="{p}-gcp"><circle cx="0" cy="0" r="{r}"/></clipPath></defs>'
    g += f'<g transform="translate({cx},{cy})">{glowc(p, 0, 0, round(r*1.5), "#6aa0ff", .5, 55, "ga")}<circle cx="0" cy="0" r="{r}" fill="url(#{p}-gt)"/><g clip-path="url(#{p}-gcp)"><g id="{p}-gl"><g transform="scale({k:.3f})">' + "".join(f'<path d="{d_}" fill="#2f6a5a" stroke="#8ad0b0" stroke-width="4" stroke-linejoin="round"/>' for d_ in _AMER)
    g += f'<path d="M330 -260 Q420 -240 400 -120 Q340 -80 330 20 Q360 120 420 160 L520 160 L520 -300Z" fill="#2f6a5a" opacity=".8"/></g>'
    pts = [(q.uniform(-.8, .8)*r, q.uniform(-.8, .8)*r) for _ in range(dots)]
    g += "".join(f'<circle class="{p}-gd" cx="{a:.0f}" cy="{b:.0f}" r="{q.uniform(4, 7):.1f}" fill="#ffe0a8" opacity=".2"/>' for a, b in pts if a*a + b*b < (.86*r)**2 and math.hypot(a - 8*k, b + 138*k) > 60)
    gx, gy = 6*k, -138*k; g += f'<g class="{p}-gm">{glowc(p, round(gx), round(gy), round(150*k), WARMC, .95, 56, "gmh")}<circle cx="{gx:.0f}" cy="{gy:.0f}" r="{15*k:.0f}" fill="#fffdf4"/></g></g><circle cx="0" cy="0" r="{r}" fill="url(#{p}-gsh)"/></g><circle cx="0" cy="0" r="{r}" fill="none" stroke="#a8d0ff" stroke-width="5" opacity=".55"/></g>'
    return g, (round(cx + gx), round(cy + gy))
def CUADERNO(p, cx, cy, s=1.0, rot=-4, cls="pa", n=23):
    """cuaderno abierto de quien midió el relámpago: rayitas de conteo de cinco en cinco (`.{p}-pa`, trazos ocultos que se dibujan) y el dibujo de la nube con su rayo"""
    g = f'<g transform="translate({cx},{cy}) rotate({rot}) scale({s})"><rect x="-430" y="-300" width="860" height="610" rx="16" fill="#4a2a1c"/><path d="M-410 -286 Q-200 -304 -4 -282 L-4 292 Q-200 274 -410 292Z" fill="#f2e6c8"/><path d="M410 -286 Q200 -304 4 -282 L4 292 Q200 274 410 292Z" fill="#ece0bf"/><path d="M-40 -286 Q-10 -290 -4 -282 L-4 292 Q-14 286 -40 284Z" fill="#000" opacity=".12"/>'
    for q in range(8): g += f'<path d="M-380 {-216 + q*60} Q-200 {-224 + q*60} -36 {-214 + q*60}" stroke="#9ab0c8" stroke-width="2.4" fill="none" opacity=".7"/>'
    tr = lambda d_, w=9: f'<path class="{p}-{cls}" d="{d_}" pathLength="1" stroke="#26304a" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/>'
    for q in range(n):
        gq, j = divmod(q, 5); x0 = -366 + (gq % 3)*114; y0 = -166 + (gq // 3)*150
        g += tr(f"M{x0 + j*17} {y0} l-3 -76") if j < 4 else tr(f"M{x0 - 14} {y0 - 14} L{x0 + 66} {y0 - 64}")
    g += '<path d="M120 -60 Q84 -70 96 -110 Q110 -146 152 -136 Q170 -190 226 -178 Q276 -196 300 -146 Q346 -146 344 -102 Q340 -62 300 -60Z" fill="#c8c0d8" stroke="#26304a" stroke-width="7" stroke-linejoin="round"/>' + tr("M224 -56 L196 14 L236 10 L204 92", 11) + '<path d="M70 176 q40 -16 80 0 t80 0 t80 0 t70 0 M90 214 q40 -16 80 0 t80 0 t80 0" stroke="#26304a" stroke-width="6" fill="none" stroke-linecap="round"/>'
    return g + '</g>'
def LAPIZ(i, x, y, s=1.0, rot=32): return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"><path d="M0 0 L-13 -36 L13 -36Z" fill="#f0d8a8"/><path d="M0 0 L-5 -14 L5 -14Z" fill="#26304a"/><rect x="-13" y="-300" width="26" height="266" fill="#e0a02c"/><rect x="-13" y="-300" width="9" height="266" fill="#fff" opacity=".25"/><rect x="-13" y="-322" width="26" height="24" fill="#b8c0cc"/><rect x="-12" y="-346" width="24" height="26" rx="6" fill="#d86a6a"/></g></g>'
def LUNAS(p, y=620, n=7, r=48, cls="lu", x0=110, x1=970):
    """fases de la luna en fila (`.{p}-{cls}`): el paso de las semanas"""
    g = ""
    for q in range(n):
        x = x0 + (x1 - x0)*q/(n - 1); f = q/(n - 1)*2 - 1; g += f'<g class="{p}-{cls}" opacity="0"><circle cx="{x:.0f}" cy="{y}" r="{r}" fill="#28305a"/>'
        w = r*(1 - 2*abs(f)); side = 0 if f < 0 else 1      # creciente a la derecha antes de la llena; a la izquierda después
        g += f'<path d="M{x:.0f} {y - r} A{r} {r} 0 0 {1 - side} {x:.0f} {y + r} A{max(1, abs(w)):.0f} {r} 0 0 {(1 - side) if w > 0 else side} {x:.0f} {y - r}Z" fill="#f2ecd8"/></g>'
    return g

def MANO_F(x, y, s=1.0, flip=1, skin=NSK, dk="#7a4c30", sleeve="#f0b83c", n=4):
    """mano que rodea el frasco: antebrazo que llega de fuera, palma detrás y cuatro dedos por delante (los dedos apuntan a +x)"""
    g = f'<g transform="translate({x},{y}) scale({s*flip},{s})"><path d="M-330 120 Q-190 90 -76 26 L-58 96 Q-170 190 -300 240Z" fill="{skin}"/><path d="M-400 130 L-262 76 L-226 218 L-380 290Z" fill="{sleeve}"/><path d="M-90 -40 Q-40 -76 0 -70 L10 90 Q-40 116 -86 90 Q-112 30 -90 -40Z" fill="{skin}"/>'
    for q in range(n): g += f'<rect x="-22" y="{-70 + q*40}" width="{104 - abs(q - 1.4)*14:.0f}" height="36" rx="18" fill="{skin}"/><path d="M4 {-36 + q*40} l{66 - abs(q - 1.4)*12:.0f} 0" stroke="{dk}" stroke-width="3.4" opacity=".45" stroke-linecap="round"/>'
    return g + '</g>'

def QUIETO(i, d, blink=(.9, 2.7), br=3):
    """respira y parpadea SIN balancear la cabeza: para figuras cuya cabeza lleva su propio giro (con VIVO los dos tweens de `-head` se pisan y la cabeza da un salto al terminar el segundo)"""
    return BLINK(i, [t for t in blink if t < d - .1]) + PBREATH(i, d, br, 1.4)
ALTO = ((-.12, .60, .34), (.14, .80, .30))      # luz en lo alto de la nube (queda por encima de la franja de subtítulos)
def PESCA(i, p, y0=62, tint="night", L=250):
    """pescador del lago en su curiara, de espaldas a cámara o de lado. ids {i}c casco, {i}m hombre, {i}pd canalete"""
    return MV(i, curiara(f"{i}c", p, VEC(f"{i}m", p, 0, y0, .95, 0, "side", "calm"), L, tint, canalete(f"{i}pd", 78, -130, .72, 12)))
def PESJS(i, d): return ROCK(f"{i}c", d, 1.6) + REMAR(f"{i}pd", d, -12, 14, 1.5) + BOGA(f"{i}m", d, -56, -38, 1.5, 3)
