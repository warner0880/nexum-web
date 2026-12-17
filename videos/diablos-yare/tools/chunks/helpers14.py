

# =========================================================== EP. 19 (3.ª parte): ayudantes de escena
def MAR(p, d, per=.14, deg=16):
    """maracas en las manos de un diablo con los brazos en alto (para person(hold=...)); devuelve (svg, js). Brazos en alto: ARMS(i, 158, -158)"""
    hold = "".join(f'<g class="{p}-mar{k}"><g transform="translate({sx * 93},-312) rotate({sx * 14}) scale(.56)">{maraca(0, 0, 1.0, 0)}</g></g>' for k, sx in ((0, -1), (1, 1)))
    js = "".join(FT(f".{p}-mar{k}", {"rotation": -deg, "svgOrigin": f"{sx * 93} -312"}, {"rotation": deg, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0) for k, sx in ((0, -1), (1, 1)))
    return hold, js

def ARMSUP(i): return ARMS(i, 158, -158)

def KNEELSEQ(p, k0, x, y, s, n, t0, gap=.3, mi0=0, cls="ks"):
    """n diablos de pie que se arrodillan uno a uno (cada hueco = de pie .{p}-{cls}s{k} → arrodillado .{p}-{cls}k{k}); x = lista de posiciones"""
    svg = ""; js = ""
    for k in range(n):
        svg += f'<g transform="translate({x[k]},{y}) scale({s})"><g class="{p}-{cls}s{k}">{_dz_mini((mi0 + k) % 5, arms="up")}</g><g class="{p}-{cls}k{k}" opacity="0">{_dz_mini((mi0 + k) % 5, kneel=True)}</g></g>'
        ta = round(t0 + k * gap, 3)
        js += TO(f".{p}-{cls}s{k}", {"opacity": 0, "duration": .08}, ta) + FT(f".{p}-{cls}k{k}", {"opacity": 0, "y": -50}, {"opacity": 1, "y": 0, "duration": .3, "ease": "bounce.out", "immediateRender": False}, ta)
    return svg, js

def adoquines(p, x0, y0, x1, y1, size=84, seed=3, cols=("#c8b68e", "#b6a47c", "#a89570"), hl="#efe3c4", base="#8a7a5c"):
    """suelo empedrado visto desde arriba (cenital): rejilla de adoquines redondeados"""
    r = R(seed); o = f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{base}"/>'; yy = y0; row = 0
    while yy < y1:
        xx = x0 - (size / 2 if row % 2 else 0)
        while xx < x1:
            w = size * r.uniform(.86, 1.0); h = size * r.uniform(.78, .92)
            o += f'<rect x="{xx + 3:.0f}" y="{yy + 3:.0f}" width="{w - 6:.0f}" height="{h - 6:.0f}" rx="{size * .22:.0f}" fill="{r.choice(cols)}"/><path d="M{xx + 10:.0f} {yy + 12:.0f} Q{xx + w / 2:.0f} {yy + 4:.0f} {xx + w - 12:.0f} {yy + 12:.0f}" stroke="{hl}" stroke-opacity=".4" stroke-width="3" fill="none" stroke-linecap="round"/>'
            xx += size
        yy += size * .86; row += 1
    return o

def LLUVIA(p, n=44, seed=4, col="#cfe6ff", cls="rn"):
    """gotas de lluvia diagonales (cada una = <g transform><g class=p-cls>)"""
    r = R(seed); o = ""
    for k in range(n): o += f'<g transform="translate({r.randint(-60, 1100)},{r.randint(-120, 1700)})"><g class="{p}-{cls}" opacity="0"><path d="M0 0 L-9 46" stroke="{col}" stroke-width="4" stroke-linecap="round" opacity=".8"/></g></g>'
    return o

def LLUVIAJS(p, t0, d, cls="rn", per=.8, fall=1900):
    n = max(1, int((d - t0) / per))
    return (FT(f".{p}-{cls}", {"opacity": 0, "y": -140}, {"opacity": 1, "duration": .01, "immediateRender": True}, t0)
            + FT(f".{p}-{cls}", {"y": -140, "x": 40}, {"y": fall, "x": -160, "duration": per, "ease": "none", "repeat": n, "stagger": {"each": .02, "from": "random"}}, t0))

def GLOWBOX(p, cx, cy, r, col="#ffd27a", op=.5, k=0, cls="gl"): return glowc(p, cx, cy, r, col, op, k, cls)
