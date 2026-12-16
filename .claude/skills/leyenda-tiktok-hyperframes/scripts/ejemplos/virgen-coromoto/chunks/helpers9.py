

# =========================================================== AYUDANTES · EP. 16 (La Virgen de Coromoto y el cacique, no terror, FHD)
SEL["alba"] = dict(mt=[("#7a8aa8", 300, "#f6d9b0"), ("#5a7a6a", 200, "#d8d8a0")], hill="#55743a", copa=("#2a4a2a", "#8aaa5a"), gnd=("#7a9444", "#33501f"), fern=("#2a4a22", "#8aaa4a"), wisp="#fff0d0", fog="#f6e8d0")
PAL["alba"] = dict(PAL["dawn"], ground="#6a8a3a")
SEL["dia"] = dict(mt=[("#8ab0c8", 300, "#e8f0e0"), ("#6a9a7a", 200, "#d8e8b8")], hill="#6a9a3a", copa=("#2f5a2a", "#9aca6a"), gnd=("#8aaa4a", "#3a5a24"), fern=("#2a5a22", "#9aca5a"), wisp="#ffffff", fog="#f6f0d8")
PAL["dia"] = PAL["day"]

def LLN(p, pal="alba", seed=3, hz=1180, sun_xy=None, palms=((110, 1400, 1.0), (980, 1420, .85)), grass=True):
    """llanos de Portuguesa: cielo, sol opcional, colinas bajas, suelo, palmas moriche y pasto de primer plano"""
    s = BGS(p, pal, seed, hz, sun_xy, rays_on=bool(sun_xy), canopy=False, ferns=False, mts=False); c = SEL[pal]
    for k, (x, y, sc_) in enumerate(palms): s += palma_moriche(p, x, y, sc_, c["copa"][0], c["copa"][1], "mor", 560, seed + k)
    if grass: s += pasto(p, 1935, seed + 3, 22, c["fern"][0], c["fern"][1], 70, 170)
    return s
def LLNJS(p, d, grass=True): return SJS(p, d, ferns=False, canopy=False, mts=False) + SWAY(f".{p}-mor", 1.3, d, "540 1500") + (SWAY(f".{p}-gr", 1.6, d, "540 1935") if grass else "")

MANTA = ("#efe6d2", "#a8452f")
def CAC(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw): return muisca(i, p, x, y, s, flip, tint, "man", face, state, MANTA, **kw)
def ESPO(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw): return muisca(i, p, x, y, s, flip, tint, "woman", face, state, ("#e8d8b0", "#8a3a2a"), **kw)
def ABU(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw): return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#c9966e", hair="#d8d4cc", shirt="#e8dcc0", skirt="#7a4a5a", flip=flip, tint=tint, old=True, hairstyle="bun", scarf="#a8452f", **kw)
def NIE(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw): return person(i, p, x, y, s, "man", face, state, hat=False, skin="#b07a55", hair="#16100c", shirt="#d9b45a", pants="#3a4a6a", flip=flip, tint=tint, **kw)
def HOM(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw): return person(i, p, x, y, s, "man", face, state, hat=False, skin="#b07a55", hair="#16100c", shirt="#34496e", pants="#25252c", flip=flip, tint=tint, scarf="#a8452f", **kw)

def AURA(p, cx, cy, r, col="#ffe8a0", op=.5, k=0, cls="au"): return glowc(p, cx, cy, r, col, op, k, cls)
def ROTJS(sel, d, deg=60, t0=0): return FT(sel, {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": deg, "duration": d, "ease": "none"}, t0)

def TWINK(p, pts, cls="tw", col="#fff6c0"):
    """destellos de 4 puntas (x, y, escala) con opacidad 0; anímalos con TWJS"""
    return "".join(f'<g transform="translate({x},{y})"><g class="{p}-{cls}" opacity="0"><path d="M0 {-22 * k:.0f} Q3 -3 {22 * k:.0f} 0 Q3 3 0 {22 * k:.0f} Q-3 3 {-22 * k:.0f} 0 Q-3 -3 0 {-22 * k:.0f}Z" fill="{col}"/></g></g>' for (x, y, k) in pts)
def TWJS(p, d, cls="tw", t0=.15, per=1.1, each=.27):
    return FT(f".{p}-{cls}", {"opacity": 0, "scale": .25, "svgOrigin": "0 0"}, {"opacity": 1, "scale": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * 2)) + 1), "stagger": each, "immediateRender": False}, t0)

def CIUDAD(p, seed=5, hz=1330, pal="noche", sun_xy=None):
    """ciudad lejos de casa: cielo nocturno o de amanecer, tres hileras de edificios con ventanas encendidas, calle mojada con reflejos y brillos desenfocados"""
    r = R(seed); noche = pal == "noche"
    s = defs(p, "night" if noche else "dawn") + sky(p, "night" if noche else "dawn")
    if noche: s += stars(p, seed, 40, 700)
    if sun_xy: s += sun(p, *sun_xy)
    lay = [("#1a2342", 150, 420, 90, 150, hz - 20, .35), ("#121a34", 220, 560, 110, 190, hz + 10, .55), ("#0b1126", 300, 720, 130, 220, hz + 50, .8)] if noche else \
          [("#7a6a8a", 150, 420, 90, 150, hz - 20, .2), ("#4a4468", 220, 560, 110, 190, hz + 10, .3), ("#2a2a48", 300, 720, 130, 220, hz + 50, .45)]
    for k, (col, hmin, hmax, wmin, wmax, yb, pw) in enumerate(lay):
        x = -40 + r.randint(-30, 0); g = f'<g class="{p}-bl{k}">'
        while x < 1100:
            w = r.randint(wmin, wmax); h = r.randint(hmin, hmax)
            g += f'<rect x="{x}" y="{yb - h}" width="{w}" height="{h + 60}" fill="{col}"/><rect x="{x}" y="{yb - h}" width="{w}" height="6" fill="#fff" opacity=".07"/>'
            for wy in range(yb - h + 24, yb - 10, 38):
                for wx in range(x + 14, x + w - 22, 30):
                    if r.random() < pw * (.55 if noche else .35): g += f'<rect x="{wx}" y="{wy}" width="14" height="20" fill="{r.choice(["#ffd98a", "#ffcf6e", "#ffe9b0", "#f2b05a"])}" opacity="{r.uniform(.55, .95):.2f}"/>'
            x += w + r.randint(-6, 14)
        s += g + '</g>'
    s += f'<defs><linearGradient id="{p}-st" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{"#1b2038" if noche else "#4a4468"}"/><stop offset="1" stop-color="{"#06080f" if noche else "#1a1a2a"}"/></linearGradient></defs><rect y="{hz + 50}" width="1080" height="{1980 - hz}" fill="url(#{p}-st)"/>'
    for k in range(9): s += f'<ellipse cx="{r.randint(40, 1040)}" cy="{r.randint(hz + 80, 1850)}" rx="{r.randint(30, 90)}" ry="7" fill="{r.choice(["#ffd98a", "#ffcf6e", "#8ab4ff"])}" opacity="{r.uniform(.12, .3):.2f}"/>'
    for k in range(6): s += glowc(p, r.randint(80, 1000), r.randint(hz + 30, hz + 280), r.randint(50, 110), r.choice(["#ffd27a", "#ffb870", "#9ac4ff"]), .3, k % 3, "bk")
    return s
def CIUDADJS(p, d): return FT(f".{p}-bl0", {"x": -14}, {"x": 14, "duration": d, "ease": "none"}, 0) + FT(f".{p}-bl2", {"x": 12}, {"x": -12, "duration": d, "ease": "none"}, 0) + PULSE(f".{p}-bk", d, .55, 1.0)

def CHOZAINT(p, door=True):
    """interior de la choza: paredes de palma, postes, techo en cono con vigas, suelo de tierra y un vano con el atardecer"""
    s = defs(p, "dusk") + f'<defs><linearGradient id="{p}-wl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a0f08"/><stop offset=".6" stop-color="#34200f"/><stop offset="1" stop-color="#4a2e18"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#{p}-wl)"/>'
    r = R(31)
    for row in range(14):
        yy = 330 + row * 78
        for x in range(-20, 1100, 46): s += f'<path d="M{x} {yy} l{r.randint(-8, 8)} 54" stroke="#6a4a24" stroke-width="5" stroke-linecap="round" opacity="{r.uniform(.25, .5):.2f}"/>'
        s += f'<path d="M0 {yy + 58} L1080 {yy + 58}" stroke="#120a05" stroke-width="5" opacity=".5"/>'
    for x in (60, 360, 720, 1020): s += f'<rect x="{x - 26}" y="240" width="52" height="1500" fill="#2a180c"/><rect x="{x - 26}" y="240" width="18" height="1500" fill="#4a2e18" opacity=".5"/>'
    s += '<path d="M0 240 L540 -40 L1080 240 L1080 330 L540 80 L0 330Z" fill="#241408"/>' + "".join(f'<path d="M{k * 135} 330 L540 60" stroke="#3a2412" stroke-width="10" opacity=".75"/>' for k in range(9))
    s += f'<rect y="1560" width="1080" height="400" fill="#2a1a0e"/><rect y="1560" width="1080" height="10" fill="#4a2e18"/>'
    if door: s += f'<path d="M760 1560 L760 900 Q900 800 1040 900 L1040 1560Z" fill="#e89a5a" opacity=".9"/><path d="M760 1560 L760 900 Q900 800 1040 900 L1040 1560Z" fill="none" stroke="#2a180c" stroke-width="14"/>'
    return s

def FLASH(p, t, d=.5, col="#fff6d0", op=.8): return f'<rect class="{p}-fl" width="1080" height="1920" fill="{col}" opacity="0"/>', FT(f".{p}-fl", {"opacity": 0}, {"opacity": op, "duration": .12, "ease": "power2.out", "immediateRender": False}, t) + TO(f".{p}-fl", {"opacity": 0, "duration": d, "ease": "power1.in"}, round(t + .12, 3))
def FLK9(sel, d, lo=.65, per=.13, seed=3): return FLK(sel, d, lo, 1.0, per, seed)

def BIRDJS(p, d, n=5): return FLOCK(p, 0.2, max(3.0, d * .9), n, "flock", -340, 1500, 30, .22)
def PERS(i, d, idle=1.2, per=3.0, blink=(1.0, 3.0), breath=3): return IDLE(i, d if False else d, idle, per) + BLINK(i, list(blink)) + PBREATH(i, d, breath)

# ---- velas (de candela(); ep. 15) y utilidades de este episodio
def CFLICK(i, d, h=70, seed=2, per=.13):
    """vela de candela(): la llama vibra y el brillo parpadea (llama {i}-fl con base en y=-h-6; brillo {i}-lg)"""
    return (FT(f"#{i}-fl", {"scaleY": .86, "scaleX": 1.06, "svgOrigin": f"0 {-h - 6}"}, {"scaleY": 1.16, "scaleX": .92, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "immediateRender": False}, 0)
            + FLK(f"#{i}-lg", d, .55, 1.0, per, seed))

def CON(i, t, h=70, op=1.0):
    """la vela se enciende a t"""
    return (FT(f"#{i}-fl", {"opacity": 0, "scaleY": .1, "svgOrigin": f"0 {-h - 6}"}, {"opacity": op, "scaleY": 1, "duration": .25, "ease": "back.out(2)", "immediateRender": False}, round(t, 3))
            + FT(f"#{i}-lg", {"opacity": 0}, {"opacity": .9, "duration": .4, "ease": "power1.out", "immediateRender": False}, round(t, 3)))

def FORK(p, hz=1290, col="#8a7a58", col2="#a8956a"):
    """bifurcación del camino vista de frente: tronco que sube desde abajo y dos ramales cónicos que se alejan hacia el horizonte (hz)"""
    g = (f'<path d="M300 1990 L410 1660 Q300 1480 184 {hz} L214 {hz} Q430 1470 540 1600 Q650 1470 866 {hz} L896 {hz} Q780 1480 670 1660 L780 1990Z" fill="{col}"/>'
         f'<path d="M430 1990 L470 1700 Q380 1540 214 {hz + 4} L222 {hz + 4} Q430 1520 500 1640 L540 1990Z" fill="{col2}" opacity=".28"/>'
         f'<path d="M540 1990 L560 1700 Q610 1560 780 {hz + 4} L862 {hz + 4} Q700 1540 640 1700 L680 1990Z" fill="#000" opacity=".12"/>')
    return g
