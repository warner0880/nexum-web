# =========================================================== AYUDANTES · EP. 22 (Amalivaca, no terror, FHD)
# ---------------- el Orinoco: paletas y fondo
TINT["lluvia"] = "0.78 0 0 0 0.0  0 0.85 0 0 0.02  0 0 0.90 0 0.05  0 0 0 1 0"      # luz fría del diluvio: la piel no se vuelve verde
PAL["ori_alba"] = dict(sky=("#46689e", "#e2a894", "#ffe2ae"), ground="#33553c", tint="dawn")
PAL["ori_dia"] = dict(sky=("#4f9fd6", "#a8d8e4", "#fff2d0"), ground="#3f7a3c", tint=None)
PAL["ori_oro"] = dict(sky=("#5b6aa0", "#f0b070", "#fff0b8"), ground="#4a6a34", tint="dawn")
PAL["ori_diluvio"] = dict(sky=("#0a222c", "#1f4c55", "#5f938f"), ground="#0c2a30", tint="lluvia")
PAL["ori_bruma"] = dict(sky=("#2c5562", "#7fb0ac", "#e8e2be"), ground="#1c444a", tint="dawn")
PAL["ori_noche"] = dict(sky=("#050a1c", "#0f2146", "#2a4878"), ground="#07131c", tint="night")
PAL["ori_ocaso"] = dict(sky=("#2f2450", "#b0566a", "#f6ac66"), ground="#2a2438", tint="dusk")
PAL["ori_amber"] = dict(sky=("#2a1420", "#8a4028", "#f0a044"), ground="#24120c", tint="amber")
ORI = {   # lejos, lomas de granito, selva (col, borde), cerca (col, borde), agua (abajo, arriba), ola, reflejo, niebla, roca (luz, sombra)
    "ori_alba":    dict(far="#8a8fae", dome=("#7a7a92", "#f4c8a8"), jg=("#33604a", "#8fb878"), near=("#17382a", "#5f9a5a"), w=("#24505e", "#dda892"), wave="#ffe9cc", rf="#fff0c8", fog="#ffe8cc", rock=("#8d8290", "#443f52")),
    "ori_dia":     dict(far="#8fb8c8", dome=("#7a8a94", "#e0ecec"), jg=("#3f8a4a", "#a8d878"), near=("#1f5a34", "#7ac06a"), w=("#1f6a7a", "#7ec4cc"), wave="#ffffff", rf="#fffbe0", fog="#f4fbf6", rock=("#8f8f98", "#4a4a56")),
    "ori_oro":     dict(far="#a894a0", dome=("#8a7a80", "#ffdca0"), jg=("#4a6e3c", "#c8c870"), near=("#22401f", "#98a850"), w=("#2c5a60", "#f0b878"), wave="#fff0cc", rf="#fff4c8", fog="#ffeec8", rock=("#9a8678", "#4c4048")),
    "ori_diluvio": dict(far="#2f5a62", dome=("#26484f", "#8ac0b8"), jg=("#17383c", "#4a8078"), near=("#0c2428", "#3a6a64"), w=("#072028", "#3a7478"), wave="#c8ece4", rf="#d8f4ec", fog="#a8d0c8", rock=("#4c6468", "#182c32")),
    "ori_bruma":   dict(far="#7aa4a4", dome=("#4f7a7e", "#e0ecc8"), jg=("#2f5f58", "#90b890"), near=("#173c3a", "#5f9080"), w=("#1a4c54", "#b0ccb4"), wave="#fbf8dc", rf="#fff6d0", fog="#f0f0d4", rock=("#7f8c8a", "#38484c")),
    "ori_noche":   dict(far="#16264a", dome=("#122042", "#4a68a8"), jg=("#0a1a24", "#2a5058"), near=("#050d14", "#1f404a"), w=("#040c18", "#1c3a60"), wave="#a8c0e8", rf="#f6f1de", fog="#8aa4cc", rock=("#33405a", "#0e1626")),
    "ori_ocaso":   dict(far="#5a3f68", dome=("#4a3558", "#f2a88a"), jg=("#2a2440", "#a86a6a"), near=("#160f24", "#7a4a5a"), w=("#1c1a38", "#d0806a"), wave="#ffd8b8", rf="#ffe2b0", fog="#f0b8a0", rock=("#6a566a", "#2a2036")),
    "ori_amber":   dict(far="#6a3426", dome=("#4a261c", "#e09a54"), jg=("#2e1a10", "#a0682c"), near=("#180c07", "#7a4a20"), w=("#1c0c08", "#c06a2c"), wave="#ffd8a0", rf="#ffe6a8", fog="#f0b878", rock=("#6e4a38", "#28160f")),
}
def _dome(x, y, w, h, col, hl, op=1.0, sh=None):
    """cerro de granito redondeado (inselberg del Orinoco): cúpula con luz arriba y vetas de agua"""
    g = f'<g opacity="{op}"><path d="M{x - w/2:.0f} {y} C{x - w*.46:.0f} {y - h*.62:.0f} {x - w*.26:.0f} {y - h:.0f} {x + w*.02:.0f} {y - h:.0f} C{x + w*.3:.0f} {y - h:.0f} {x + w*.44:.0f} {y - h*.52:.0f} {x + w/2:.0f} {y}Z" fill="{col}"/>'
    g += f'<path d="M{x - w*.4:.0f} {y - h*.5:.0f} C{x - w*.3:.0f} {y - h*.86:.0f} {x - w*.16:.0f} {y - h*.985:.0f} {x + w*.02:.0f} {y - h*.985:.0f} C{x + w*.17:.0f} {y - h*.985:.0f} {x + w*.27:.0f} {y - h*.88:.0f} {x + w*.34:.0f} {y - h*.68:.0f}" stroke="{hl}" stroke-width="5" fill="none" opacity=".6" stroke-linecap="round"/>'
    for k in range(4): g += f'<path d="M{x - w*.2 + k*w*.13:.0f} {y - h*(.86 - abs(k-1.5)*.05):.0f} q{(k-1)*6} {h*.3:.0f} {(k-1)*14} {h*.62:.0f}" stroke="#000" stroke-width="{7 - k}" opacity=".12" fill="none" stroke-linecap="round"/>'
    return g + '</g>'

_ORIOPT = {}
def BG_ORI(p, pal="ori_dia", seed=3, hz=1120, sun_xy=None, moon_xy=None, stars_n=0, domes=((210, 330, 250), (830, 420, 330)), jungle=True, rays_on=True, fogs=True, wat=True, fog_op=.22, birds_n=0, wav=True):
    """el Orinoco: cielo, sol/luna, cirros (.wisp), cerros de granito (.dm), selva en la otra orilla (.jg), río ancho (.waves/.refl) y neblina (.fogb). domes = (x, ancho, alto)."""
    c = ORI[pal]; _ORIOPT[p] = dict(jungle=jungle, fogs=fogs, wat=wat, refl=bool(sun_xy or moon_xy), domes=bool(domes))
    s = defs(p, pal) + sky(p, pal) + (stars(p, seed, stars_n, hz - 260) if stars_n else "")
    if sun_xy:
        if rays_on: s += rays(p, sun_xy[0], sun_xy[1], 7, "#fff3c9", .12, 80, 1800)
        s += sun(p, *sun_xy)
    if moon_xy: s += moon(p, *moon_xy)
    s += wisps(p, seed + 9, [300, 460, 620], c["fog"], .2)
    if birds_n: s += birds(p, birds_n, seed, 520, .8, c["near"][0])
    if domes: s += f'<g class="{p}-dm">' + "".join(_dome(x, hz + 20, w, h, c["dome"][0], c["dome"][1], .92) for x, w, h in domes) + '</g>'
    if jungle:
        r = R(seed + 1); g = f'<g class="{p}-jg">'
        for k in range(24): g += f'<ellipse cx="{-40 + k*50 + r.randint(-12, 12)}" cy="{hz - 6 - r.randint(0, 20)}" rx="{r.randint(38, 62)}" ry="{r.randint(28, 52)}" fill="{c["jg"][1]}" opacity=".5"/>'
        r = R(seed + 1)
        for k in range(24): g += f'<ellipse cx="{-40 + k*50 + r.randint(-12, 12)}" cy="{hz + 2 - r.randint(0, 20)}" rx="{r.randint(38, 62)}" ry="{r.randint(28, 52)}" fill="{c["jg"][0]}"/>'
        for k in range(5): xx = r.randint(20, 1060); hh = r.randint(70, 120); g += f'<path d="M{xx} {hz} l2 {-hh}" stroke="{c["jg"][0]}" stroke-width="6"/>' + "".join(f'<path d="M{xx + 2} {hz - hh} q{dx*.5:.0f} -26 {dx} {dy}" stroke="{c["jg"][0]}" stroke-width="8" fill="none" stroke-linecap="round"/>' for dx, dy in ((-42, 4), (42, 4), (-26, -22), (26, -22)))
        s += g + f'<rect x="-20" y="{hz - 4}" width="1120" height="30" fill="{c["jg"][0]}"/></g>'
    if wat: s += river(p, hz + 18, c["w"][0], c["w"][1], (sun_xy or moon_xy or (None,))[0], 210, c["rf"], c["wave"])
    if fogs: s += fog(p, [hz + 6, hz + 90], fog_op, c["fog"])
    return s

def ORIJS(p, d, par=10):
    """vida del río: cirros, cerros en parallax, ondas y reflejos, neblina (solo lo que BG_ORI dibujó)"""
    o = _ORIOPT.get(p, {}); js = FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0)
    if o.get("domes"): js += PAR(p, "dm", -par, par, d)
    if o.get("wat"): js += FT(f".{p}-waves", {"x": -36}, {"x": 36, "duration": d, "ease": "sine.inOut"}, 0) + (FT(f".{p}-refl", {"x": -10}, {"x": 10, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9)), "stagger": .07}, 0) if o.get("refl") else "")
    if o.get("fogs"): js += FOG(p, 140)
    return js

def AGUA(p, y, pal="ori_dia", cls="ag", op=1.0, seed=3, amp=14, h=1100, crest=True, k=0):
    """lámina de agua de primer plano con cresta ondulada (sube/baja animando `y` de .{p}-{cls}; el grupo no lleva transform)"""
    c = ORI[pal]; r = R(seed); gid = f"{p}-ag{k}"
    d_ = f"M-120 {y}" + "".join(f" q30 {-amp} 60 0 t60 0" for _ in range(11))
    g = (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["w"][1]}"/><stop offset=".22" stop-color="{c["w"][0]}"/><stop offset="1" stop-color="{c["w"][0]}"/></linearGradient></defs>'
         f'<g class="{p}-{cls}" opacity="{op}"><g class="{p}-{cls}x"><path d="{d_} L1210 {y + h} L-120 {y + h}Z" fill="url(#{gid})"/>')
    if crest: g += f'<path d="{d_}" stroke="{c["wave"]}" stroke-width="5" fill="none" opacity=".7"/>'
    for q in range(12): g += f'<path d="M{r.randint(-60, 900)} {y + 40 + q * 52} q{r.randint(30, 70)} -9 {r.randint(80, 150)} 0 t{r.randint(60, 110)} 0" stroke="{c["wave"]}" stroke-opacity=".28" stroke-width="3" fill="none" stroke-linecap="round"/>'
    return g + '</g></g>'
def AGUAJS(p, d, cls="ag", amp=50): return FT(f".{p}-{cls}x", {"x": -amp}, {"x": amp, "duration": d, "ease": "sine.inOut"}, 0)

def LLUVIA(p, d, per=.5): return FT(f"#{p}-rain", {"x": 0, "y": -400}, {"x": -70, "y": 0, "duration": per, "ease": "none", "repeat": max(1, int(d / per) + 1)}, 0)

# ---------------- los petroglifos: el sol y la luna (trazos con pathLength=1; `hid` los deja listos para dibujarse)
GLIF = "#ffe2a4"
def _tr(d_, w, cls, col, hid): return f'<path class="{cls}" d="{d_}" pathLength="1" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 1.2" stroke-dashoffset="{1.1 if hid else 0}"/>'
def glifo_sol(p, x, y, s=1.0, cls="gs", col=GLIF, hid=False, shadow=True, w=11):
    """sol grabado: dos círculos concéntricos, punto central, 12 rayos con remate curvo y carita sencilla. Trazos .{p}-{cls}"""
    c = f"{p}-{cls}"; o = ""
    P = ["M92 0 A92 92 0 1 1 91.9 -4", "M58 0 A58 58 0 1 1 57.9 -3"]
    for k in range(12):
        a = math.radians(k * 30 + 15); ca, sa = math.cos(a), math.sin(a); L = 158 if k % 2 else 142
        P.append(f"M{ca*108:.0f} {sa*108:.0f} L{ca*L:.0f} {sa*L:.0f}")
    P += ["M-22 -12 L-21 -12", "M22 -12 L21 -12", "M-20 18 Q0 34 20 18"]
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if shadow and not hid: g += '<g transform="translate(4,6)" opacity=".4">' + "".join(f'<path d="{q}" stroke="#120c10" stroke-width="{w}" fill="none" stroke-linecap="round"/>' for q in P) + '</g>'
    return g + "".join(_tr(q, w, c, col, hid) for q in P) + '</g>'
def glifo_luna(p, x, y, s=1.0, cls="gl2", col=GLIF, hid=False, shadow=True, w=11):
    """luna grabada: creciente de doble trazo con tres puntos y una espiral pequeña"""
    c = f"{p}-{cls}"
    P = ["M30 -88 A92 92 0 1 0 30 88 A70 70 0 1 1 30 -88", "M-8 -58 A62 62 0 0 0 -8 58", "M72 -34 L73 -34", "M92 0 L93 0", "M72 34 L73 34"]
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if shadow and not hid: g += '<g transform="translate(4,6)" opacity=".4">' + "".join(f'<path d="{q}" stroke="#120c10" stroke-width="{w}" fill="none" stroke-linecap="round"/>' for q in P) + '</g>'
    return g + "".join(_tr(q, w, c, col, hid) for q in P) + '</g>'
def TRAZA(sel, t0, dur=.5, stag=.06): return FT(sel, {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": dur, "ease": "power1.inOut", "stagger": stag}, round(t0, 3))

def roca(p, x, y, w, h, pal="ori_dia", glifos=True, gs=1.0, cls="rk", seed=4, hid=False, glow=0.0, moss=True, sol=(-.15, .74), luna=(.17, .6)):
    """la roca de los petroglifos: un muro de granito enorme (centro x, base y, ancho w, alto h) con grietas, vetas y, muy arriba, el sol y la luna. Devuelve svg; SOL/LUNA en coordenadas de escena con ROCA_XY"""
    c = ORI[pal]; r = R(seed); gid = f"{p}-{cls}g"
    g = (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["rock"][0]}"/><stop offset=".75" stop-color="{c["rock"][1]}"/><stop offset="1" stop-color="{c["rock"][1]}"/></linearGradient></defs><g class="{p}-{cls}">')
    X = lambda f: f"{x + w*f:.0f}"; Y = lambda f: f"{y - h*f:.0f}"
    body = f'M{X(-.5)} {Y(0)} C{X(-.53)} {Y(.3)} {X(-.46)} {Y(.62)} {X(-.36)} {Y(.86)} C{X(-.28)} {Y(1.0)} {X(-.08)} {Y(1.03)} {X(.1)} {Y(.99)} C{X(.3)} {Y(.95)} {X(.41)} {Y(.78)} {X(.44)} {Y(.56)} C{X(.47)} {Y(.34)} {X(.52)} {Y(.18)} {X(.54)} {Y(0)}Z'
    g += f'<path d="{body}" fill="url(#{gid})"/>'
    g += f'<path d="M{X(-.42)} {Y(.68)} C{X(-.37)} {Y(.88)} {X(-.28)} {Y(.985)} {X(-.06)} {Y(1.0)} C{X(.12)} {Y(1.0)} {X(.3)} {Y(.93)} {X(.38)} {Y(.76)}" stroke="{c["dome"][1]}" stroke-width="8" fill="none" opacity=".65" stroke-linecap="round"/>'
    for k in range(7):      # vetas de lluvia
        f = -.36 + k * .12 + r.uniform(-.02, .02); y0 = .93 - abs(f) * .5
        g += f'<path d="M{X(f)} {Y(y0)} C{X(f + .01)} {Y(y0*.7)} {X(f - .015)} {Y(y0*.4)} {X(f + .01)} {Y(.04)}" stroke="{"#000" if k % 2 else "#fff"}" stroke-width="{r.randint(8, 20)}" opacity="{.1 if k % 2 else .05}" fill="none" stroke-linecap="round"/>'
    for f0, y0, dx, dy in ((-.28, .5, .1, -.12), (.2, .36, .12, -.1), (-.1, .22, -.12, -.12), (.3, .7, -.05, -.14)):      # grietas
        g += f'<path d="M{X(f0)} {Y(y0)} l{w*dx*.4:.0f} {-h*dy*.4:.0f} l{w*dx*.2:.0f} {-h*dy*.5:.0f} l{w*dx*.5:.0f} {-h*dy*.3:.0f}" stroke="#000" stroke-width="5" opacity=".28" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
    if moss:
        for f in (-.44, -.3, .36, .47): g += f'<ellipse cx="{X(f)}" cy="{Y(.015)}" rx="{w*.09:.0f}" ry="{h*.035:.0f}" fill="{c["jg"][0]}"/><ellipse cx="{X(f)}" cy="{Y(.028)}" rx="{w*.06:.0f}" ry="{h*.018:.0f}" fill="{c["jg"][1]}" opacity=".6"/>'
    if glifos:
        sx, sy = x + w*sol[0], y - h*sol[1]; lx, ly = x + w*luna[0], y - h*luna[1]
        if glow: g += glowc(p, round(sx), round(sy), round(270*gs), "#ffd98a", glow, 8, "gw") + glowc(p, round(lx), round(ly), round(230*gs), "#ffe8b8", glow*.85, 9, "gw")
        g += glifo_sol(p, round(sx), round(sy), gs, hid=hid) + glifo_luna(p, round(lx), round(ly), gs*.92, hid=hid)
    return g + '</g>'

# ---------------- la curiara (canoa de un solo tronco) y el canalete
def curiara(i, p, crew="", L=300, tint=None, front="", deck=0, sh=True):
    """curiara de tronco vista de lado, dibujada en (0,0) = línea de flotación (proa a la derecha). `crew` = personas (se recortan en el casco), `front` = remos delante del casco.
    {i} gira/cabecea (ROCK). Colócala dentro de MV y muévela con MOVE/PLACE"""
    f = f' filter="url(#{p}-t-{tint})"' if tint else ""
    g = f'<g id="{i}"{f}>'
    if sh: g += f'<ellipse cx="0" cy="26" rx="{L*1.05:.0f}" ry="13" fill="#000" opacity=".28"/>'
    g += f'<path d="M{-L} -50 Q{-L*.72:.0f} -30 0 -30 Q{L*.72:.0f} -30 {L} -58 L{L*.86:.0f} -14 L{-L*.86:.0f} -14Z" fill="#24140a"/>'
    g += f'<clipPath id="{i}-cc"><rect x="-900" y="-1400" width="1800" height="1414"/></clipPath><g clip-path="url(#{i}-cc)">{crew}</g>'
    g += (f'<path d="M{-L} -52 Q{-L*.94:.0f} 14 {-L*.62:.0f} 26 L{L*.6:.0f} 26 Q{L*.93:.0f} 12 {L} -60 Q{L*.72:.0f} -30 0 -28 Q{-L*.72:.0f} -30 {-L} -52Z" fill="#6e4526"/>'
          f'<path d="M{-L} -52 Q{-L*.72:.0f} -30 0 -28 Q{L*.72:.0f} -30 {L} -60 L{L*.97:.0f} -46 Q{L*.7:.0f} -15 0 -14 Q{-L*.7:.0f} -15 {-L*.97:.0f} -40Z" fill="#96653a"/>'
          f'<path d="M{-L*.86:.0f} 0 Q0 14 {L*.86:.0f} -4 M{-L*.7:.0f} 14 Q0 24 {L*.7:.0f} 12" stroke="#2a180c" stroke-opacity=".45" stroke-width="3.4" fill="none"/>'
          f'<path d="M{-L*.62:.0f} 26 L{L*.6:.0f} 26" stroke="#000" stroke-opacity=".3" stroke-width="5"/>')
    for k in range(-4, 5): g += f'<path d="M{k*L*.15 - 9:.0f} 2 l9 -9 l9 9" stroke="#e8c88a" stroke-width="3.4" fill="none" opacity=".55" stroke-linejoin="round"/>'
    return g + front + '</g>'
def canalete(i, x, y, s=1.0, rot=0, L=270):
    """canalete (remo corto de pala ancha): pivota en (x,y) = mano de arriba. Anima #{i} con REMAR"""
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"><rect x="-6" y="-26" width="12" height="{L}" rx="6" fill="#a8743e"/><rect x="-20" y="-34" width="40" height="13" rx="6" fill="#8a5a2c"/>'
            f'<path d="M-9 {L - 46} Q-31 {L - 8} -25 {L + 54} Q-13 {L + 92} 0 {L + 94} Q13 {L + 92} 25 {L + 54} Q31 {L - 8} 9 {L - 46}Z" fill="#b8824a"/><path d="M0 {L - 30} L0 {L + 80}" stroke="#7a4c24" stroke-width="4" opacity=".6"/></g></g>')
def REMAR(i, d, a=-16, b=20, per=1.0, t0=0.0): return FT(f"#{i}", {"rotation": a, "svgOrigin": "0 0"}, {"rotation": b, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / (per / 2)))}, round(t0, 3))
def BOGA(i, d, a=-58, b=-34, per=1.0, sw=5, t0=0.0, arms=("aL", "aR")):
    """los brazos y el torso acompañan al canalete"""
    js = "".join(FT(f"#{i}-{n}", {"rotation": a + k*12, "svgOrigin": "0 0"}, {"rotation": b + k*12, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / (per / 2)))}, round(t0, 3)) for k, n in enumerate(arms))
    return js + FT(f"#{i}", {"rotation": -sw*.3, "svgOrigin": "0 0"}, {"rotation": sw, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / (per / 2)))}, round(t0, 3))
def ROCK(i, d, deg=1.5, per=1.9): return FT(f"#{i}", {"rotation": -deg, "svgOrigin": "0 0"}, {"rotation": deg, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)
def ESTELA(p, x, y, w=420, cls="es", col="#ffffff", n=4): return f'<g class="{p}-{cls}">' + "".join(f'<path d="M{x - w/2 - k*26:.0f} {y + k*13} q{(w + k*52)/4:.0f} 11 {(w + k*52)/2:.0f} 0 t{(w + k*52)/2:.0f} 0" stroke="{col}" stroke-width="{5 - k}" fill="none" opacity="{.55 - k*.11:.2f}" stroke-linecap="round"/>' for k in range(n)) + '</g>'

# ---------------- el moriche: fruto, semilla, brote, racimo y palmas de color
def moriche(x, y, s=1.0, rot=0, cls=None):
    """fruto del moriche: óvalo rojizo cubierto de escamas"""
    c = f' class="{cls}"' if cls else ""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g{c}><ellipse cx="3" cy="4" rx="30" ry="36" fill="#000" opacity=".22"/><ellipse cx="0" cy="0" rx="30" ry="36" fill="#9c3f22"/>'
    for ry_, n in ((-24, 3), (-13, 4), (-2, 5), (9, 4), (20, 3)):
        for k in range(n):
            xx = (k - (n - 1) / 2) * 12.5; g += f'<path d="M{xx - 6.4:.1f} {ry_ - 4} L{xx:.1f} {ry_ + 6} L{xx + 6.4:.1f} {ry_ - 4}" fill="#b85a30" stroke="#5a1f10" stroke-width="1.8" stroke-linejoin="round"/>'
    return g + '<path d="M-17 -20 Q-4 -31 12 -26" stroke="#ffc890" stroke-width="4" fill="none" stroke-linecap="round" opacity=".75"/><path d="M-6 -35 L0 -43 L6 -35Z" fill="#5a3a1c"/></g></g>'
def semilla(x, y, s=1.0, rot=0, cls=None):
    c = f' class="{cls}"' if cls else ""
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g{c}><ellipse cx="0" cy="0" rx="19" ry="23" fill="#6a3a1c"/><path d="M-10 -12 Q-14 4 -4 16" stroke="#3a1c0c" stroke-width="3" fill="none"/><path d="M-6 -15 Q2 -19 9 -13" stroke="#e8b070" stroke-width="4" fill="none" stroke-linecap="round"/></g></g>'
def brote(i, x, y, s=1.0, col="#5fc04a", dk="#2f8a34"):
    """brote de moriche: tallo y tres hojas en abanico. Crece animando #{i} (scale desde la base, svgOrigin '0 0')"""
    return (f'<g transform="translate({x},{y}) scale({s})"><g id="{i}"><path d="M-5 4 Q-3 -60 0 -92 L6 -92 Q5 -50 7 4Z" fill="{dk}"/>'
            f'<path d="M2 -84 Q-46 -112 -78 -78 Q-40 -88 2 -66Z" fill="{col}"/><path d="M2 -84 Q50 -116 84 -84 Q44 -90 2 -66Z" fill="{col}"/><path d="M-3 -80 Q-14 -134 4 -166 Q20 -132 9 -80Z" fill="{col}"/>'
            f'<path d="M3 -84 L4 -150 M0 -76 Q-36 -98 -66 -82 M4 -76 Q40 -100 70 -86" stroke="{dk}" stroke-width="3" fill="none" opacity=".7"/></g></g>')
def BROTA(i, t0, dur=.7, s1=1.0): return FT(f"#{i}", {"scale": .02, "svgOrigin": "0 0"}, {"scale": s1, "duration": dur, "ease": "back.out(1.7)"}, round(t0, 3))
MORV = {"ori_alba": ("#23563a", "#8ac078"), "ori_dia": ("#2a7a3c", "#a0e078"), "ori_oro": ("#33602c", "#d0d070"), "ori_diluvio": ("#103034", "#5a9a8c"), "ori_bruma": ("#245048", "#a0c898"), "ori_noche": ("#0a1a24", "#4a88a0"), "ori_ocaso": ("#1f1630", "#c87a68"), "ori_amber": ("#24120a", "#c0803a")}
def PAL_MOR(p, x, y, s=1.0, pal="ori_dia", cls="mor", h=620, seed=1, fruta=True):
    """palma de moriche a color, con racimos de frutos rojizos colgando de la corona"""
    a, b = MORV[pal]; g = palma_moriche(p, x, y, s, a, b, cls, h, seed, 11)
    if fruta:
        g += f'<g transform="translate({x + 10*s:.0f},{y - h*s:.0f}) scale({s})">'
        for sx in (-1, 1):
            g += f'<path d="M0 6 Q{sx*34} 20 {sx*40} 92" stroke="{a}" stroke-width="7" fill="none"/>'
            for k in range(7): g += f'<ellipse cx="{sx*(36 + (k % 2)*13 - 5)}" cy="{34 + k*12}" rx="8.5" ry="10" fill="{"#a8482a" if k % 2 else "#c46a38"}"/>'
        g += '</g>'
    return g
def MORJS(p, d, cls="mor", deg=1.4): return SWAY(f".{p}-{cls}", deg, d, "0 0", 0)
def LANZA(sel, t0, dx, dy, up=260, dur=.9, rot=300, stag=0.0):
    """tiro parabólico: el objeto sale de su sitio, sube `up` y cae en (dx, dy) relativo (x lineal, y en dos tramos)"""
    return (FT(sel, {"x": 0, "rotation": 0}, {"x": dx, "rotation": rot, "duration": dur, "ease": "none", "stagger": stag}, round(t0, 3))
            + FT(sel, {"y": 0}, {"y": -up, "duration": dur*.42, "ease": "power2.out", "stagger": stag}, round(t0, 3)) + TO(sel, {"y": dy, "duration": dur*.58, "ease": "power2.in", "stagger": stag}, round(t0 + dur*.42, 3)))

# ---------------- los tamanacos (trato sobrio: túnica de algodón, falda tejida, collar de semillas y cinta; sin plumas ni disfraces)
TSK = "#a9714c"
def _falda(c1="#a8452f", c2="#efd9a0"):
    return (f'<path d="M-41 -124 Q0 -112 41 -124 L49 -40 Q0 -24 -49 -40Z" fill="{c1}"/><path d="M-45 -74 Q0 -60 45 -74 L47 -58 Q0 -44 -47 -58Z" fill="{c2}"/>'
            + "".join(f'<path d="M{k*13 - 6} {-62 + abs(k)*-1.6:.0f} l6 -8 l6 8" stroke="{c1}" stroke-width="3" fill="none"/>' for k in range(-3, 4)) + f'<path d="M-41 -124 Q0 -112 41 -124 L41 -114 Q0 -102 -41 -114Z" fill="#000" opacity=".22"/>')
def _collar(cols=("#7a2f1c", "#f0d9a0")): return "".join(f'<circle cx="{math.sin(math.radians(a))*33:.0f}" cy="{-226 + math.cos(math.radians(a))*22:.0f}" r="4.6" fill="{cols[k % 2]}"/>' for k, a in enumerate(range(-80, 81, 16)))
def _cinta(col="#a8452f", dot="#f0d9a0", side=True, hair="#15100c", emblem=""):
    g = ""
    if side: g += f'<path d="M-48 -14 Q-57 24 -46 52 Q-37 42 -39 8 Q-41 -8 -36 -22Z M48 -14 Q57 24 46 52 Q37 42 39 8 Q41 -8 36 -22Z" fill="{hair}"/>'      # melena a los lados
    g += f'<path d="M-49 -16 Q0 -40 49 -16 L49 -5 Q0 -29 -49 -5Z" fill="{col}"/>' + "".join(f'<circle cx="{k*12}" cy="{-22 + abs(k)*abs(k)*.75:.1f}" r="2.9" fill="{dot}"/>' for k in range(-3, 4))
    return g + emblem
def TAM(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, k=0, old=False, **kw):
    """hombre tamanaco"""
    f1, f2 = (("#a8452f", "#efd9a0"), ("#2f6a6a", "#efd9a0"), ("#7a5a2a", "#f0c868"), ("#7a3a5a", "#efd9a0"))[k % 4]; h = "#d8d4cc" if old else "#15100c"
    bx = kw.pop("bext", ""); hx = kw.pop("hext", "")
    return person(i, p, x, y, s, "man", face, state, hat=False, skin=TSK, hair=h, shirt="#eadcbc", pants=TSK, flip=flip, tint=tint, old=old, bext=_falda(f1, f2) + _collar() + bx, hext=_cinta(f1, f2, True, h) + hx, **kw)
def TAW(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, k=0, old=False, **kw):
    """mujer tamanaca"""
    f1 = ("#b8503a", "#2f7a6a", "#b07a2a", "#7a3a5a")[k % 4]; h = "#dcd8d0" if old else "#15100c"
    bx = kw.pop("bext", ""); hx = kw.pop("hext", "")
    return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#a46d49", hair=h, shirt="#eadcbc", skirt=f1, hairstyle="long", flip=flip, tint=tint, old=old, bext=_collar(("#f0c868", "#b8503a")) + bx, hext=_cinta(f1, "#f0d9a0", False) + hx, **kw)
def TNI(i, p, x, y, s=1.0, boy=True, tint=None, state="calm", flip=1, face="front"):
    """niño/niña tamanaco"""
    return person(i, p, x, y, s * .62, "kid", face, state, hat=False, skin=TSK, hair="#15100c", shirt="#eadcbc", pants=TSK, skirt=None if boy else "#b8503a", tint=tint, flip=flip, kidk=True, hext=_cinta("#a8452f", "#f0d9a0", False))
_SOLE = '<circle cx="0" cy="-34" r="13" fill="#ffd257" stroke="#a8761a" stroke-width="2.6"/>' + "".join(f'<path d="M{math.cos(math.radians(a))*17:.1f} {-34 + math.sin(math.radians(a))*17:.1f} L{math.cos(math.radians(a))*25:.1f} {-34 + math.sin(math.radians(a))*25:.1f}" stroke="#ffd257" stroke-width="4" stroke-linecap="round"/>' for a in range(0, 360, 45))
_LUNE = '<path d="M7 -52 A19 19 0 1 0 7 -16 A15 15 0 1 1 7 -52Z" fill="#dcecf4" stroke="#6a8aa0" stroke-width="2.4"/>'
def AMA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """Amalivaca: manto crema con bandas doradas y una cinta con el sol en la frente"""
    hx = kw.pop("hext", "")
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#a36a45", hair="#15100c", shirt="#f3e6c4", pants="#a36a45", poncho=("#f4e6c0", "#d99a2c"), flip=flip, tint=tint,
                  bext=_collar(("#ffd257", "#b8503a")), hext=_cinta("#c8862a", "#fff0b8", True, "#15100c", _SOLE if face != "back" else "") + hx, **kw)
def VOC(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """Vochi, su hermano: manto verde azulado y una cinta con la luna"""
    hx = kw.pop("hext", "")
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#a9714c", hair="#15100c", shirt="#cfe4dc", pants="#a9714c", poncho=("#2f7f84", "#cfe4dc"), flip=flip, tint=tint,
                  bext=_collar(("#dcecf4", "#2f6a6a")), hext=_cinta("#25606a", "#dcecf4", True, "#15100c", _LUNE if face != "back" else "") + hx, **kw)
def VIEJO(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, hat=True, **kw):
    """el viejo canoero de la minihistoria: sombrero de paja, bigote blanco, camisa de lino y pañuelo rojo"""
    return person(i, p, x, y, s, "man", face, state, hat=hat, old=True, skin="#a06a45", hair="#e4e0d8", shirt="#e6d8b4", pants="#4a4038", scarf="#b8402c", flip=flip, tint=tint, **kw)
def VEC(i, p, x, y, s=1.0, k=0, face="front", state="calm", tint=None, flip=1, **kw):
    """vecinos del caserío (k = 0..4): cada uno distinto"""
    if k % 5 == 0: return person(i, p, x, y, s, "man", face, state, hat=True, skin="#b07a55", shirt="#7a9ab0", pants="#3a3a44", mustache=True, flip=flip, tint=tint, **kw)
    if k % 5 == 1: return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#a97550", hair="#15100c", shirt="#f0d8a0", skirt="#b8503a", hairstyle="bun", flip=flip, tint=tint, **kw)
    if k % 5 == 2: return person(i, p, x, y, s, "man", face, state, hat=False, skin="#8f5f40", hair="#15100c", shirt="#d9a441", pants="#4a3a30", flip=flip, tint=tint, **kw)
    if k % 5 == 3: return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#b9825a", hair="#2a1a12", shirt="#e8e0d0", skirt="#2f7a6a", hairstyle="braid", flip=flip, tint=tint, **kw)
    return person(i, p, x, y, s * .62, "kid", face, state, hat=False, skin="#a97550", hair="#15100c", shirt="#e0705a", pants="#4a3a30", flip=flip, tint=tint, kidk=True, **kw)

def VIVO(i, d, idle=1.2, per=3.0, blink=(.9, 2.7), br=3): return IDLE(i, d, idle, per) + BLINK(i, [t for t in blink if t < d - .1]) + PBREATH(i, d, br, 1.4)
def LINT(p, x, y, s=1.0, k=0, cls="lt"):
    """farolito de la canoa (luz cálida con glowc)"""
    return f'<g transform="translate({x},{y}) scale({s})">' + glowc(p, 0, 0, 210, "#ffbf5a", .75, 20 + k, cls) + '<path d="M0 -34 L0 -58" stroke="#3a2414" stroke-width="5"/><rect x="-15" y="-34" width="30" height="8" rx="3" fill="#3a2414"/><rect x="-13" y="-26" width="26" height="40" rx="5" fill="#ffd98a"/><path d="M0 10 Q8 -4 0 -20 Q-8 -4 0 10Z" fill="#fff6d0"/><rect x="-16" y="14" width="32" height="7" rx="3" fill="#3a2414"/></g>'

def PLAYA(p, y, pal="ori_dia", seed=4, side=0, cls="py", grass=True, sand=None):
    """orilla de primer plano: loma de tierra con borde de luz y pasto (.{p}-gr). side: -1 baja hacia la derecha, 1 baja hacia la izquierda, 0 lomo suave"""
    c = ORI[pal]; a, b, m = {0: (y + 30, y + 40, y - 20), -1: (y - 60, y + 210, y + 10), 1: (y + 210, y - 60, y + 10)}[side]; f = sand or c["near"][0]
    g = f'<g class="{p}-{cls}"><path d="M-30 {a} Q540 {m - 40} 1110 {b} L1110 1960 L-30 1960Z" fill="{f}"/><path d="M-30 {a} Q540 {m - 40} 1110 {b}" stroke="{c["near"][1]}" stroke-width="7" fill="none" opacity=".7"/></g>'
    return g + (pasto(p, 1935, seed + 3, 20, c["near"][0] if sand else "#0a1c14" if pal in ("ori_noche",) else c["near"][0], c["near"][1], 70, 170) if grass else "")

def AVCAN(i, p, fA="front", fV="side", L=330, tint=None, sA="calm", sV="calm"):
    """la curiara con Amalivaca (delante) y Vochi remando (detrás). ids: {i}c casco, {i}a Amalivaca, {i}v Vochi, {i}pd canalete"""
    return MV(i, curiara(f"{i}c", p, VOC(f"{i}v", p, -150, 62, .95, fV, sV) + AMA(f"{i}a", p, 95, 62, 1.0, fA, sA), L, tint, canalete(f"{i}pd", -80, -138, .72, 12)))
def AVJS(i, d, per=1.3, deg=1.4):
    return ROCK(f"{i}c", d, deg) + REMAR(f"{i}pd", d, -14, 20, per) + BOGA(f"{i}v", d, -60, -36, per, 4) + IDLE(f"{i}a", d, 1.4, 2.6) + PBREATH(f"{i}a", d, 3, 1.5) + BLINK(f"{i}a", [t for t in (.8, 2.4) if t < d - .1])

def curiara_cenit(i, p, x, y, s=1.0, rot=0, n=2, cols=("#f4e6c0", "#2f7f84")):
    """curiara vista desde arriba (proa arriba). n = personas (cabello negro y túnica). {i} se mueve con MOVE si va dentro de MV"""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"><path d="M0 -250 Q62 -120 58 40 Q52 190 0 238 Q-52 190 -58 40 Q-62 -120 0 -250Z" fill="#6e4526"/><path d="M0 -216 Q44 -110 42 40 Q38 164 0 204 Q-38 164 -42 40 Q-44 -110 0 -216Z" fill="#2c180c"/><path d="M0 -250 Q-62 -120 -58 40 Q-52 190 0 238" stroke="#a87446" stroke-width="7" fill="none"/>'
    for k in range(n):
        yy = -70 + k * 150; c = cols[k % len(cols)]
        g += f'<ellipse cx="0" cy="{yy + 6}" rx="44" ry="30" fill="{c}"/><circle cx="0" cy="{yy}" r="25" fill="#15100c"/><path d="M-14 {yy - 12} Q0 {yy - 22} 14 {yy - 12}" stroke="#fff" stroke-opacity=".25" stroke-width="4" fill="none"/>'
    return g + f'<path d="M40 60 L118 {-6 + 40}" stroke="#a8743e" stroke-width="9" stroke-linecap="round"/><ellipse cx="128" cy="28" rx="30" ry="13" fill="#b8824a" transform="rotate(-24 128 28)"/></g></g>'
def _chev(x, y, up, col, w=12, sz=44): d_ = -1 if up else 1; return f'<path d="M{x - sz} {y - d_*sz*.7:.0f} L{x} {y} L{x + sz} {y - d_*sz*.7:.0f}" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
def RIO_CENIT(p, pal="ori_dia", seed=5, lanes=(("up", 415, True), ("dn", 665, False)), step=230, op=.75):
    """el Orinoco visto desde arriba: selva de copas redondas, río ancho vertical y carriles de flechas (.{p}-up / .{p}-dn) que se animan con CARRIL"""
    c = ORI[pal]; r = R(seed); s = defs(p, pal) + f'<rect width="1080" height="1920" fill="{c["near"][0]}"/>'
    cs = [(r.randint(-40, 1120), r.randint(-60, 1980), r.randint(50, 105)) for _ in range(150)]
    cs = [q for q in cs if q[0] < 270 or q[0] > 810]
    s += f'<g class="{p}-cp">' + "".join(f'<circle cx="{x + 6}" cy="{y + 9}" r="{q}" fill="#000" opacity=".22"/><circle cx="{x}" cy="{y}" r="{q}" fill="{c["jg"][0]}"/><circle cx="{x - q*.25:.0f}" cy="{y - q*.28:.0f}" r="{q*.62:.0f}" fill="{c["jg"][1]}" opacity=".35"/>' for x, y, q in cs) + '</g>'
    bank = "M250 -40 Q190 260 262 560 Q330 860 240 1180 Q180 1480 270 1960 L830 1960 Q900 1500 822 1180 Q752 860 842 560 Q900 260 820 -40Z"
    s += f'<path d="{bank}" fill="#e8d2a0"/><g transform="translate(540,960) scale(.94,1.02) translate(-540,-960)"><path d="{bank}" fill="{c["w"][0]}"/><path d="{bank}" fill="{c["w"][1]}" opacity=".35"/></g>'
    s += f'<g class="{p}-waves">' + "".join(f'<path d="M{r.randint(330, 640)} {60 + k*96} q{r.randint(20, 40)} -10 {r.randint(50, 80)} 0 t{r.randint(40, 70)} 0" stroke="{c["wave"]}" stroke-opacity=".35" stroke-width="4" fill="none" stroke-linecap="round"/>' for k in range(20)) + '</g>'
    for nm, x, up in lanes: s += f'<g class="{p}-{nm}" opacity="{op}">' + "".join(_chev(x, -500 + k * step, up, "#ffffff") for k in range(14)) + '</g>'
    return s
def CARRIL(p, nm, d, up, step=230, per=1.1): return FT(f".{p}-{nm}", {"y": 0 if up else -step}, {"y": -step if up else 0, "duration": per, "ease": "none", "repeat": max(1, int(d / per) + 1)}, 0)
def SUDOR(p, x, y, n=4, cls="sd"): return "".join(f'<g transform="translate({x + (k % 2) * 190 - 95},{y + k * 18})"><g class="{p}-{cls}" opacity="0"><path d="M0 -16 Q12 4 0 13 Q-12 4 0 -16Z" fill="#cfeeff" stroke="#7ab0cc" stroke-width="2"/></g></g>' for k in range(n))
def SUDORJS(p, d, cls="sd"): return FT(f".{p}-{cls}", {"y": 0, "opacity": 1}, {"y": 74, "opacity": 0, "duration": .8, "ease": "power1.in", "stagger": .2, "repeat": max(1, int(d / .8)), "immediateRender": False}, .1)

PAL["ori_madrug"] = dict(sky=("#0d1a40", "#46507e", "#f2b48c"), ground="#101c2c", tint="dawn")
ORI["ori_madrug"] = dict(far="#4a5078", dome=("#343c62", "#f2b898"), jg=("#1a2c40", "#6a8a90"), near=("#0c1a26", "#4a7080"), w=("#101e38", "#b88a88"), wave="#ffe0c8", rf="#ffe8c8", fog="#e8c0b0", rock=("#565a78", "#1c2238"))
MORV["ori_madrug"] = ("#142a34", "#6aa09a")
def lenos(x, y, s=1.0):
    """fogata apagada: leños cruzados y ceniza"""
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="8" rx="100" ry="18" fill="#3a4456" opacity=".7"/><g transform="rotate(-14)"><rect x="-76" y="-14" width="152" height="26" rx="12" fill="#1e1a20"/><rect x="-76" y="-14" width="152" height="7" rx="3" fill="#4a4a5a"/></g>'
            f'<g transform="rotate(14)"><rect x="-76" y="-14" width="152" height="26" rx="12" fill="#17141a"/><rect x="-76" y="-14" width="152" height="7" rx="3" fill="#3f3f50"/></g></g>')
def simbolos(p, pts, cls="sy", col=GLIF, w=8):
    """signos grabados sueltos (espiral, ondas, mano, puntos, rombo) que representan las palabras perdidas; cada uno .{p}-{cls}"""
    S = ["M0 0 q14 -10 20 6 q2 24 -22 24 q-32 -4 -30 -36 q8 -38 44 -36 q42 8 38 54", "M-44 -12 q22 -24 44 0 t44 0 M-44 14 q22 -24 44 0 t44 0", "M-40 0 L0 -44 L40 0 L0 44Z M0 -14 L0 14", "M-34 30 L-34 -20 M-12 36 L-12 -40 M12 36 L12 -40 M34 30 L34 -20 M-34 30 Q0 56 34 30", "M-36 0 a36 36 0 1 0 72 0 a36 36 0 1 0 -72 0 M-6 0 l12 0"]
    return "".join(f'<g transform="translate({x},{y}) scale({q})"><g class="{p}-{cls}" opacity="0"><path d="{S[k % 5]}" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g></g>' for k, (x, y, q) in enumerate(pts))
def VCAN(i, p, face="front", state="calm", L=300, tint=None, lamp=False, basket=True, eat=False, k=0):
    """la curiara del viejo canoero con su canasto de moriche. ids: {i}c casco, {i}v viejo, {i}pd canalete"""
    cr = ""
    if basket: cr += '<path d="M-196 -84 L-92 -84 L-104 4 L-184 4Z" fill="#a8743a"/><path d="M-196 -84 L-92 -84 M-192 -62 L-96 -62 M-189 -40 L-99 -40 M-186 -18 L-102 -18" stroke="#6a4420" stroke-width="5"/>' + "".join(moriche(xx, yy, .62, rt) for xx, yy, rt in ((-170, -92, 10), (-118, -92, -14), (-144, -104, 0)))
    v = VIEJO(f"{i}v", p, 36, 62, .98, face, state, ext=(f'<g transform="translate(46,-206)"><g id="{i}v-eat"><path d="M0 0 L22 48" stroke="#e6d8b4" stroke-width="25" stroke-linecap="round"/><path d="M24 50 Q-4 26 -36 -18" stroke="#a06a45" stroke-width="19" fill="none" stroke-linecap="round"/>{moriche(-46, -42, .62, -20)}<ellipse cx="-38" cy="-24" rx="15" ry="12" fill="#a06a45"/><path d="M-50 -26 q8 -7 20 -1" stroke="#6a4028" stroke-width="3" fill="none"/></g></g>' if eat else ""))
    if eat: v = v.replace(f'<g id="{i}v-aR">', f'<g id="{i}v-aR" opacity="0">')
    cr += v
    fr = canalete(f"{i}pd", 112, -138, .72, -10) + ('<path d="M232 -170 L232 -40" stroke="#3a2414" stroke-width="7"/>' + LINT(p, 232, -110, .9, k) if lamp else "")
    return MV(i, curiara(f"{i}c", p, cr, L, tint, fr))
def GCAN(i, p, who, L=260, tint=None, lamp=True, k=0, state="scared"):
    """curiara con vecinos: who = [(k, x, escala, cara)]; farolito en la proa. ids {i}c, {i}w{n}, {i}pd"""
    cr = "".join(VEC(f"{i}w{n}", p, x, 62, q, kk, fc, state) for n, (kk, x, q, fc) in enumerate(who))
    return MV(i, curiara(f"{i}c", p, cr, L, tint, canalete(f"{i}pd", -L*.52, -130, .68, 12))) , (L*.8, -96)

def CASA(p, x, y, s=1.0):
    """casa de la orilla (minihistoria), de noche: paredes de bahareque, techo de palma, puerta y ventana encendidas (.{p}-win)"""
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-250" y="-250" width="500" height="256" fill="#4a4a5e"/><rect x="-250" y="-250" width="500" height="30" fill="#000" opacity=".25"/>'
    g += f'<g class="{p}-win"><circle cx="0" cy="-110" r="330" fill="url(#{p}-lamp)" opacity=".6"/><rect x="-62" y="-190" width="124" height="196" fill="#ffc860"/><rect x="-206" y="-178" width="96" height="86" fill="#ffd77a"/><rect x="110" y="-178" width="96" height="86" fill="#ffd77a"/></g>'
    g += '<path d="M-158 -178 L-158 -92 M-206 -135 L-110 -135 M158 -178 L158 -92 M110 -135 L206 -135" stroke="#2a2430" stroke-width="6"/><rect x="-70" y="-196" width="12" height="204" fill="#2a2430"/><rect x="58" y="-196" width="12" height="204" fill="#2a2430"/>'
    g += '<path d="M-330 -224 L-190 -430 L190 -430 L330 -224 Q0 -200 -330 -224Z" fill="#33384e"/><path d="M-330 -224 Q0 -200 330 -224 L318 -204 Q0 -182 -318 -204Z" fill="#1c2034"/>' + "".join(f'<path d="M{-318 + k*36} -222 L{-182 + k*21} -424" stroke="#1c2034" stroke-width="4" opacity=".6"/>' for k in range(18))
    return g + '<path d="M-188 -428 L188 -428" stroke="#8aa4cc" stroke-width="4" opacity=".5"/></g>'
def EMERGE(p, k, x, yw, s, pal="ori_noche", h=420, glow="#ffcf7a"):
    """una palma de moriche que asoma del agua inundada (yw = línea de agua): se revela con ASOMA (grupo .{p}-em{k}, brillo .{p}-eg{k})"""
    return (glowc(p, x, round(yw - h*s*.8), round(300*s), glow, 0, 40 + k, f"eg{k}") + f'<g class="{p}-em{k}" opacity="0">' + PAL_MOR(p, x, yw + 40*s, s, pal, "mor", h, seed=k + 2)
            + f'<path d="M{x - 60*s:.0f} {yw + 40*s:.0f} q{30*s:.0f} -10 {60*s:.0f} 0 t{60*s:.0f} 0" stroke="{ORI[pal]["wave"]}" stroke-width="{max(3, 5*s):.1f}" fill="none" stroke-linecap="round" opacity=".8"/></g>')
def ASOMA(p, k, t, dur=.5): return FT(f".{p}-em{k}", {"opacity": 0, "y": 36}, {"opacity": 1, "y": 0, "duration": dur, "ease": "power2.out"}, round(t, 3)) + FT(f".{p}-eg{k}", {"opacity": 0}, {"opacity": .6, "duration": dur*.6, "ease": "power2.out"}, round(t, 3)) + TO(f".{p}-eg{k}", {"opacity": .22, "duration": .8}, round(t + dur, 3))
