# =========================================================== AYUDANTES · EP. 25 (Cantuña, no terror, primero de Ecuador)
# Quito colonial: Pichincha, San Francisco, atrio de piedra que se construye por filas, la piedra con luz propia, el diablo elegante, los diablillos, contrato, balanza, fragua, casa con el hueco
PAL["q_dia"] = dict(sky=("#2f7cc0", "#8cc6e8", "#fdeccb"), ground="#8f8a84", tint=None)
PAL["q_tarde"] = dict(sky=("#3b3f86", "#d8765f", "#ffce8c"), ground="#6a5660", tint="dusk")
PAL["q_noche"] = dict(sky=("#050920", "#12224e", "#35508a"), ground="#141c38", tint="night")
PAL["q_madrug"] = dict(sky=("#12163f", "#54468a", "#ea9f80"), ground="#3a3458", tint="dawn")
PAL["q_alba"] = dict(sky=("#4f74bc", "#f2b08c", "#ffe8ac"), ground="#a08a84", tint=None)
PAL["q_amb"] = dict(sky=("#8a4a34", "#e39a52", "#ffe2a4"), ground="#8a6440", tint="amber")
QC = {   # iglesia (muro, sombra, piedra, piedra oscura, teja, ventana, luz de borde) · cerro (color, filo, faldas) · sillares (4 tonos, junta, filo) · plaza (lejos, cerca, junta) · bruma
    "q_dia":    dict(ig=("#f7efe0", "#cdc6c8", "#96929a", "#5e5a66", "#b8593a", "#3a4a66", "#ffffff"), ce=("#5b7f86", "#dfe9d8", "#5f8f58"), bk=("#97939c", "#86828d", "#a6a2a9", "#7b7783"), jt="#55515e", fi="#e2dfe0", pz=("#a9a29c", "#7d7678", "#5f5960"), nb="#ffffff"),
    "q_tarde":  dict(ig=("#f3c9a6", "#9a6a80", "#8a6a7c", "#4e3a54", "#8a3c34", "#ffdf96", "#ffe3b4"), ce=("#4a3a62", "#f2a67c", "#4a4460"), bk=("#8a6a78", "#7a5c6e", "#9a7884", "#6c5066"), jt="#3a2a42", fi="#ffcf9a", pz=("#8a6670", "#4a3850", "#33263c"), nb="#ffd0a8"),
    "q_noche":  dict(ig=("#8b98cc", "#4d5890", "#4b5684", "#2b345e", "#3a3050", "#ffcf7a", "#c8d6ff"), ce=("#1a2752", "#5a74b4", "#16233f"), bk=("#46527e", "#3b4670", "#535f8c", "#323c64"), jt="#141a38", fi="#93a8e0", pz=("#303c68", "#141b38", "#0c1128"), nb="#a8bcf0"),
    "q_madrug": dict(ig=("#c8b0cc", "#6e5c94", "#6a5a86", "#3c3260", "#6a3a50", "#ffd08a", "#ffdcc8"), ce=("#352e64", "#d890a0", "#2e2a52"), bk=("#6c5c88", "#5e4e7a", "#7c6a96", "#50426c"), jt="#251c44", fi="#f0b4ac", pz=("#6a567e", "#30264c", "#1e1736"), nb="#f0c4c0"),
    "q_alba":   dict(ig=("#fde6c4", "#c99a98", "#a8888c", "#6a4e64", "#c0603c", "#ffe2a0", "#fff6dc"), ce=("#7a6a92", "#ffd6a4", "#6f7a6a"), bk=("#ab8f92", "#9a7e86", "#bda09e", "#8a6f7a"), jt="#5a4256", fi="#ffe6c0", pz=("#c09a90", "#8a6a70", "#6a4e5a"), nb="#fff0d0"),
    "q_amb":    dict(ig=("#f4d8a8", "#b8885e", "#9a7450", "#5e4230", "#a04a2a", "#ffe2a0", "#fff0c8"), ce=("#8a5c42", "#ffd08a", "#7a5a3a"), bk=("#c48a58", "#b57c4c", "#d29a66", "#a66e42"), jt="#6a4228", fi="#ffe0a8", pz=("#b08058", "#74502f", "#543820"), nb="#ffe0a8"),
}
def QS(p, pal): return defs(p, pal) + sky(p, pal)

def PICHI(p, hz=1180, pal="q_noche", cls="ce", h=1.0, dx=0, op=1.0):
    """el Pichincha detrás de Quito: macizo ancho con las dos cumbres (Rucu a la izquierda, Guagua a la derecha), filos de luz y faldas. Clase .{p}-{cls} (parallax en x)"""
    c, hl, g = QC[pal]["ce"]; Y = lambda v: round(hz - v*h, 1)
    pts = [(-140, 60), (-20, 150), (70, 214), (150, 300), (214, 352), (262, 430), (300, 470), (330, 440), (372, 452), (420, 380), (486, 330), (556, 300), (612, 322), (668, 384), (716, 452), (752, 500), (778, 482), (806, 512), (846, 452), (900, 380), (968, 306), (1050, 232), (1130, 168), (1240, 90)]
    d = f"M-140 {hz + 40} " + " ".join(f"L{x + dx} {Y(v)}" for x, v in pts) + f" L1240 {hz + 40}Z"
    s = f'<g class="{p}-{cls}" opacity="{op}"><path d="{d}" fill="{c}"/>'
    for a, b, q, w in (((300, 470), (262, 300), (330, 330), 1), ((752, 500), (690, 320), (790, 340), 1), ((806, 512), (846, 330), (900, 340), .8), ((214, 352), (170, 230), (250, 240), .7), ((556, 300), (520, 210), (600, 214), .6), ((900, 380), (930, 240), (990, 250), .6)):
        s += f'<path d="M{a[0] + dx} {Y(a[1])} L{b[0] + dx} {Y(b[1])} L{(b[0] + q[0])/2 + dx:.0f} {Y((b[1] + q[1])/2 + 36)} L{q[0] + dx} {Y(q[1])}Z" fill="{hl}" opacity="{.2*w:.2f}"/>'
    s += f'<path d="' + "M" + " L".join(f"{x + dx} {Y(v)}" for x, v in pts) + f'" stroke="{hl}" stroke-width="5" fill="none" opacity=".55" stroke-linejoin="round"/>'
    r = R(41); q = [(-140, 70)]
    while q[-1][0] < 1240: q.append((q[-1][0] + r.randint(70, 130), r.randint(70, 150)))
    s += f'<path d="M-140 {hz + 50} ' + " ".join(f"L{x + dx} {Y(v)}" for x, v in q) + f' L1300 {hz + 50}Z" fill="{g}"/></g>'
    return s

def CASITAS(p, y, pal="q_noche", seed=3, x0=-40, x1=1120, cls="cq", s=1.0, gap=None):
    """caserío bajo de Quito colonial (paredes blancas, tejas) en una fila; gap=(a, b) deja libre ese tramo. Ventanas encendidas .{p}-vq"""
    w_, sh, _, _, rf, win, _ = QC[pal]["ig"]; r = R(seed); g = f'<g class="{p}-{cls}">'; x = x0
    while x < x1:
        w = r.randint(90, 150)*s; h = r.randint(58, 104)*s
        if not (gap and x + w > gap[0] and x < gap[1]):
            g += f'<rect x="{x:.0f}" y="{y - h:.0f}" width="{w:.0f}" height="{h + 8:.0f}" fill="{w_ if r.random() > .4 else sh}"/><path d="M{x - 8:.0f} {y - h:.0f} L{x + w*.18:.0f} {y - h - 30*s:.0f} L{x + w*.82:.0f} {y - h - 30*s:.0f} L{x + w + 8:.0f} {y - h:.0f}Z" fill="{rf}"/>'
            for q in range(int(w//46)): g += f'<rect class="{p}-vq" x="{x + 16*s + q*42*s:.0f}" y="{y - h*.68:.0f}" width="{15*s:.0f}" height="{22*s:.0f}" rx="2" fill="{win if r.random() > .35 else sh}"/>'
        x += w + r.randint(-6, 16)
    return g + '</g>'

def SANFCO(p, x, y, s=1.0, pal="q_noche", side=700, lit=True, cls="sf", grow=1.0):
    """fachada de San Francisco de Quito (versión libre): muros blancos, dos torres con campanario y portada de piedra gris. Base (centro) en (x,y); ≈ 560 × 590 px a s=1, con el convento a los lados (side). Ventanas y puerta .{p}-{cls}w"""
    w, sh, st, sd, rf, win, hi = QC[pal]["ig"]; W = f'class="{p}-{cls}w"'
    g = f'<g class="{p}-{cls}"><g transform="translate({x},{y}) scale({s})">'
    if side:
        for sx in (-1, 1):
            a, b = (-side, -236) if sx < 0 else (236, side)
            g += f'<rect x="{a}" y="-214" width="{b - a}" height="216" fill="{w if sx < 0 else sh}"/><rect x="{a}" y="-222" width="{b - a}" height="14" fill="{hi}" opacity=".6"/><path d="M{a - 6} -222 L{a + 20} -262 L{b - 6} -262 L{b + 4} -222Z" fill="{rf}"/>'
            g += "".join(f'<path d="M{a + 26 + q*26} -224 L{a + 40 + q*26} -258" stroke="#000" stroke-width="4" opacity=".14"/>' for q in range(int((b - a - 40)//26)))
            g += "".join(f'<path {W} d="M{a + 54 + q*108} -80 L{a + 54 + q*108} -136 Q{a + 72 + q*108} -160 {a + 90 + q*108} -136 L{a + 90 + q*108} -80Z" fill="{win if lit and q % 2 == 0 else sd}"/>' for q in range(int((b - a - 60)//108)))
    # torres
    for sx in (-1, 1):
        cx = sx*182; f = w if sx < 0 else sh
        g += f'<rect x="{cx - 60}" y="-352" width="120" height="354" fill="{f}"/><rect x="{cx + (24 if sx < 0 else 26)}" y="-352" width="{36 if sx < 0 else 34}" height="354" fill="#000" opacity=".1"/><rect x="{cx - 68}" y="-362" width="136" height="16" fill="{st}"/><rect x="{cx - 68}" y="-362" width="136" height="5" fill="{hi}" opacity=".5"/>'
        g += f'<path {W} d="M{cx - 15} -196 L{cx - 15} -244 Q{cx} -266 {cx + 15} -244 L{cx + 15} -196Z" fill="{win if lit else sd}"/><circle cx="{cx}" cy="-304" r="15" fill="{sd}"/><rect x="{cx - 60}" y="-34" width="120" height="36" fill="{st}"/>'
        g += f'<rect x="{cx - 52}" y="-462" width="104" height="102" fill="{f}"/>' + "".join(f'<path d="M{cx + u - 16} -368 L{cx + u - 16} -424 Q{cx + u} -446 {cx + u + 16} -424 L{cx + u + 16} -368Z" fill="{sd}"/><path d="M{cx + u - 9} -384 Q{cx + u - 9} -410 {cx + u} -412 Q{cx + u + 9} -410 {cx + u + 9} -384Z" fill="#c9983e"/>' for u in (-25, 25))
        g += f'<rect x="{cx - 62}" y="-474" width="124" height="14" fill="{st}"/><path d="M{cx - 44} -474 L{cx - 34} -512 L{cx + 34} -512 L{cx + 44} -474Z" fill="{f}"/><path d="M{cx - 40} -512 L{cx} -572 L{cx + 40} -512Z" fill="{rf}"/><path d="M{cx - 40} -512 L{cx} -572 L{cx - 8} -512Z" fill="{hi}" opacity=".22"/><path d="M{cx} -572 L{cx} -606 M{cx - 11} -592 L{cx + 11} -592" stroke="{st}" stroke-width="5"/>'
        g += "".join(f'<circle cx="{cx + u}" cy="-480" r="7" fill="{st}"/>' for u in (-54, 54))
    # cuerpo central y portada
    g += f'<path d="M-124 2 L-124 -384 L-84 -384 Q-70 -426 -34 -430 L0 -458 L34 -430 Q70 -426 84 -384 L124 -384 L124 2Z" fill="{w}"/><path d="M-130 -384 L-84 -384 Q-70 -426 -34 -430 L0 -458 L34 -430 Q70 -426 84 -384 L130 -384" stroke="{st}" stroke-width="10" fill="none"/><path d="M0 -458 L0 -494 M-13 -480 L13 -480" stroke="{st}" stroke-width="6"/>'
    g += f'<rect x="-104" y="-196" width="208" height="198" fill="{st}"/><rect x="-116" y="-212" width="232" height="18" fill="{sd}"/><rect x="-116" y="-212" width="232" height="5" fill="{hi}" opacity=".5"/>'
    for cx in (-84, -54, 54, 84): g += f'<rect x="{cx - 10}" y="-190" width="20" height="190" fill="{sd}"/>' + "".join(f'<rect x="{cx - 13}" y="{-184 + q*30}" width="26" height="14" rx="3" fill="{st}" stroke="{sd}" stroke-width="2"/>' for q in range(6))
    g += f'<path {W} d="M-34 2 L-34 -110 Q0 -156 34 -110 L34 2Z" fill="{win if lit else "#2a1a1a"}"/><path d="M-34 2 L-34 -110 Q0 -156 34 -110 L34 2 M0 2 L0 -132" stroke="{sd}" stroke-width="7" fill="none"/>'
    g += f'<path d="M-92 -212 L-92 -330 L92 -330 L92 -212Z" fill="{st}"/><path d="M-104 -330 L-60 -330 Q-54 -366 -20 -368 L0 -386 L20 -368 Q54 -366 60 -330 L104 -330Z" fill="{sd}"/><path {W} d="M-30 -222 L-30 -286 Q0 -316 30 -286 L30 -222Z" fill="{win if lit else sd}"/><path d="M0 -222 L0 -300 M-30 -256 L30 -256" stroke="{sd}" stroke-width="5"/>'
    for cx in (-70, 70): g += f'<rect x="{cx - 9}" y="-322" width="18" height="108" fill="{sd}"/><path d="M{cx - 9} -330 L{cx} -372 L{cx + 9} -330Z" fill="{st}"/>'
    return g + '</g></g>'

def SILLARES(p, x, y, w, rows, bh=60, bw=(86, 150), seed=3, pal="q_noche", hole=None, cls="rw", detail=1, k0=0, tones=None, base=True):
    """muro de sillares: esquina superior izquierda (x,y), `rows` filas de alto bh. Cada fila es un grupo .{p}-{cls}{k} (k=0 = la de ABAJO) para levantar el muro con ALZA.
    hole=(hx, hw, fila_desde_abajo): deja sin poner ese bloque (dibuja el hueco con HUECO). -> svg"""
    c = QC[pal]; tn = tones or c["bk"]; r = R(seed); g = f'<rect x="{x}" y="{y}" width="{w}" height="{rows*bh}" fill="{c["jt"]}" class="{p}-{cls}b"/>' if base else ""; m = max(2.4, bh*.035)
    for q in range(rows):
        k = rows - 1 - q; yy = y + q*bh; g += f'<g class="{p}-{cls}{k + k0}">'
        spans = [(x, x + w)]
        if hole and hole[2] == k: spans = [(x, hole[0]), (hole[0] + hole[1], x + w)]
        for a, b in spans:
            xx = a - (r.randint(0, int(bw[0]*.6)) if a == x else 0)
            while xx < b - 1:
                ww = r.randint(*bw); e = min(b, xx + ww)
                if b - e < bw[0]*.55: e = b
                x0 = max(xx, a) + m; ww = e - m - x0
                if ww > 4:
                    f = tn[r.randint(0, len(tn) - 1)]; h = bh - 2*m
                    g += f'<rect x="{x0:.1f}" y="{yy + m:.1f}" width="{ww:.1f}" height="{h:.1f}" rx="{bh*.09:.1f}" fill="{f}"/>'
                    if detail: g += f'<path d="M{x0 + bh*.12:.1f} {yy + m + bh*.07:.1f} L{x0 + ww - bh*.12:.1f} {yy + m + bh*.07:.1f}" stroke="{c["fi"]}" stroke-width="{bh*.05:.1f}" stroke-linecap="round" opacity=".5"/><path d="M{x0 + bh*.14:.1f} {yy + bh - m - bh*.07:.1f} L{x0 + ww - bh*.1:.1f} {yy + bh - m - bh*.07:.1f}" stroke="#000" stroke-width="{bh*.07:.1f}" stroke-linecap="round" opacity=".18"/>'
                    if detail > 1:
                        for _ in range(int(ww//(bh*.5))): u, v = r.uniform(x0 + bh*.18, x0 + ww - bh*.2), r.uniform(yy + bh*.28, yy + bh*.74); g += f'<path d="M{u:.0f} {v:.0f} l{bh*.1:.0f} {-bh*.08:.0f}" stroke="#000" stroke-width="{bh*.026:.1f}" opacity=".22" stroke-linecap="round"/>'
                xx = e
        g += '</g>'
    return g

def HUECO(p, x, y, w, h, light="#ffd98a", op=0.0, k=0, cls="hu", r=1.7, deep="#0a0a14"):
    """el hueco de la piedra que falta: nicho hundido (cara superior e izquierda en sombra) y una luz que nace adentro `.{p}-{cls}` (opacidad inicial op). (x,y) = esquina superior izquierda"""
    d = min(w, h)*.16
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h*.07:.0f}" fill="{deep}"/><path d="M{x} {y} L{x + w} {y} L{x + w - d:.0f} {y + d:.0f} L{x + d:.0f} {y + d:.0f}Z" fill="#000" opacity=".55"/><path d="M{x} {y} L{x + d:.0f} {y + d:.0f} L{x + d:.0f} {y + h - d*.6:.0f} L{x} {y + h}Z" fill="#000" opacity=".35"/>'
            f'<path d="M{x} {y + h} L{x + d:.0f} {y + h - d*.6:.0f} L{x + w - d:.0f} {y + h - d*.6:.0f} L{x + w} {y + h}Z" fill="{light}" opacity=".22"/>'
            f'<radialGradient id="{p}-hq{k}{cls}" r=".62"><stop offset="0" stop-color="#fff6d4"/><stop offset=".38" stop-color="#ffe08a"/><stop offset="1" stop-color="#ff9e36"/></radialGradient><g class="{p}-{cls}" opacity="{op}"><rect x="{x + d*.7:.0f}" y="{y + d*.7:.0f}" width="{w - d*1.4:.0f}" height="{h - d*1.2:.0f}" rx="{h*.06:.0f}" fill="url(#{p}-hq{k}{cls})"/>' + glowc(p, x + w/2, y + h/2, max(w, h)*r, light, .85, 60 + k, f"{cls}g") + '</g>')

def PLAZA(p, y0, pal="q_noche", vx=540, y1=1930, cls="pz"):
    """piso de losas de la plaza en fuga (de y0 hacia abajo)"""
    a, b, l = QC[pal]["pz"]; g = f'<defs><linearGradient id="{p}-pzg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs><g class="{p}-{cls}"><rect y="{y0}" x="-60" width="1200" height="{y1 - y0 + 60}" fill="url(#{p}-pzg)"/>'
    ys = [y0 + (y1 - y0)*(q/7)**1.7 for q in range(1, 8)]; vy = y0 - (y1 - y0)*.55
    for yy in ys: g += f'<path d="M-60 {yy:.0f} L1140 {yy:.0f}" stroke="{l}" stroke-width="{1.5 + (yy - y0)/(y1 - y0)*5:.1f}" opacity=".55"/>'
    for q in range(-9, 10):
        x1_ = vx + q*230; x0_ = vx + (x1_ - vx)*(y0 - vy)/(y1 - vy); g += f'<path d="M{x0_:.0f} {y0} L{x1_:.0f} {y1}" stroke="{l}" stroke-width="3" opacity=".4"/>'
    return g + '</g>'

def ATRIO(p, pal="q_noche", hz=1180, rows=5, bh=60, seed=3, hole=None, church=1.0, cx=540, moon_xy=None, sun_xy=None, stars_n=70, lit=True, plaza=True, mts=1.0, dy=0, ball=True, casas=True, fogs=True, built=None, bank=False, detail=1):
    """la escena madre: cielo, Pichincha (.ce), caserío (.cq), San Francisco (.sf), el muro del atrio por filas (.rw0 abajo … ) y la plaza en fuga (.pz). hz = borde superior del muro terminado."""
    s = QS(p, pal) + (stars(p, seed, stars_n, 860) if stars_n and pal in ("q_noche", "q_madrug") else "")
    if moon_xy: s += moon(p, *moon_xy)
    if sun_xy: s += sun(p, *sun_xy)
    s += wisps(p, seed + 9, [300, 470, 640], QC[pal]["nb"], .16) + PICHI(p, hz - 20, pal, h=1.22*mts)
    if casas: s += CASITAS(p, hz - 4, pal, seed + 3, s=1.1, gap=(cx - 560*church*.9, cx + 560*church*.9) if church else None)
    if church: s += SANFCO(p, cx, hz + 4 + dy, church, pal, 700, lit)
    H = rows*bh; b = rows if built is None else built
    if bank or b < rows:      # talud de tierra que el muro va cubriendo
        t = {"q_dia": ("#a5805a", "#7a5a3e"), "q_alba": ("#a87c62", "#7a5648"), "q_tarde": ("#7a4e50", "#4e3040"), "q_madrug": ("#54406a", "#33264c"), "q_noche": ("#2a3050", "#161a36"), "q_amb": ("#94683e", "#6a4628")}[pal]; r = R(seed + 70)
        s += f'<path d="M-30 {hz + H + 4} L-30 {hz} Q200 {hz + 8} 420 {hz - 2} T1110 {hz + 4} L1110 {hz + H + 4}Z" fill="{t[1]}"/><path d="M-30 {hz + 26} Q240 {hz + 40} 520 {hz + 20} T1110 {hz + 30}" stroke="{t[0]}" stroke-width="30" fill="none" opacity=".6"/>' + "".join(f'<ellipse cx="{r.randint(0, 1080)}" cy="{r.randint(hz + 40, hz + H - 12)}" rx="{r.randint(8, 22)}" ry="{r.randint(5, 11)}" fill="{t[0]}" opacity=".7"/>' for _ in range(34))
    if b: s += SILLARES(p, -30, hz + (rows - b)*bh, 1140, b, bh, seed=seed, pal=pal, hole=hole, base=not bank, detail=detail)
    if ball and b == rows and not bank: s += f'<rect class="{p}-cor" x="-30" y="{hz - 12}" width="1140" height="18" rx="5" fill="{QC[pal]["fi"]}"/><rect class="{p}-cor" x="-30" y="{hz - 2}" width="1140" height="8" fill="#000" opacity=".2"/>'
    if plaza: s += PLAZA(p, hz + rows*bh, pal)
    if fogs: s += fog(p, [hz + rows*bh - 10], .12, QC[pal]["nb"])
    return s

def ATJS(p, d, par=8, fogs=True):
    """vida de fondo de ATRIO: cirros, Pichincha en parallax, estrellas que titilan y neblina"""
    return FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + FT(f".{p}-ce", {"x": -par}, {"x": par, "duration": d, "ease": "none"}, 0) + (FOG(p, 120) if fogs else "")

def ALZA(p, k, t, dur=.28, cls="rw", dy=-70):
    """la fila k del muro cae en su sitio"""
    return FT(f".{p}-{cls}{k}", {"y": dy, "opacity": 0}, {"y": 0, "opacity": 1, "duration": dur, "ease": "power2.in"}, round(t, 3))

PZ = {"n": ("#8f86b4", "#b9b0dc", "#5a5280"), "d": ("#a7a1a6", "#d6d0cf", "#6f6973"), "a": ("#b08a72", "#ecc49a", "#7a5a4a"), "w": ("#9a8a90", "#dccab8", "#5e4e5c")}
def PIEDRA(i, p, x=0, y=0, s=1.0, rot=0, tone="n", glow=.75, k=50, col="#ffcf7a", crack=True, gr=330):
    """LA piedra: sillar tallado en tres caras, con marcas de cincel y una luz cálida en sus grietas (`.{p}-pg{k}` halo, `.{p}-pk` grietas). Centro en (0,0), ≈ 310 × 210 a s=1"""
    f, t, sd = PZ[tone]
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}">'
    if glow: g += glowc(p, 0, 0, gr, col, glow, k, f"pg{k}")
    g += (f'<path d="M-152 -62 L122 -68 L128 88 Q-10 98 -148 92Z" fill="{f}"/><path d="M-152 -62 L-108 -112 L160 -116 L122 -68Z" fill="{t}"/><path d="M122 -68 L160 -116 L166 38 L128 88Z" fill="{sd}"/>'
          f'<path d="M-150 -60 L120 -66 L126 84" stroke="#fff" stroke-opacity=".5" stroke-width="5" fill="none" stroke-linejoin="round"/><path d="M-146 88 Q-10 94 126 84" stroke="#000" stroke-opacity=".3" stroke-width="7" fill="none"/>')
    r = R(9); g += "".join(f'<path d="M{r.randint(-130, 96)} {r.randint(-40, 66)} l{r.randint(12, 22)} {r.randint(-16, -9)}" stroke="#000" stroke-width="4" opacity=".18" stroke-linecap="round"/>' for _ in range(16))
    if crack: g += f'<g class="{p}-pk"><path d="M-84 -63 Q-70 -34 -82 -8 Q-60 6 -66 34 Q-52 52 -58 90 M-82 -8 Q-108 4 -120 26 M-66 34 Q-36 26 -22 40 M74 -66 Q62 -36 78 -14 Q62 10 72 34 M78 -14 Q98 -10 112 6" stroke="{col}" stroke-width="5.5" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity=".85"/><path d="M-84 -63 Q-70 -34 -82 -8 Q-60 6 -66 34 M74 -66 Q62 -36 78 -14" stroke="#fff6d6" stroke-width="2.2" fill="none" stroke-linecap="round"/></g>'
    return g + '</g></g>'
def PIEJS(p, d, k=50, lo=.45, hi=.95, per=.9):
    return FT(f".{p}-pg{k}", {"opacity": lo}, {"opacity": hi, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/per))}, 0) + FT(f".{p}-pk", {"opacity": .55}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/per))}, 0)

# ---------------- los personajes
CSK = "#b07650"
def _melena(col="#15100c", L=30): return f'<path d="M-47 -20 Q-58 8 -50 {L} Q-42 {L - 2} -40 4 Q-41 -8 -36 -24Z M47 -20 Q58 8 50 {L} Q42 {L - 2} 40 4 Q41 -8 36 -24Z" fill="{col}"/>'
PONCHO = ("#7a2f3a", "#d9a45a")
def CANT(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, poncho=True, delantal=False, **kw):
    """Cantuña: indígena quiteño, maestro de obra. Camisa de algodón, poncho corto granate con franja (o mandil de cuero en la fragua), pelo negro a la altura del cuello, sin sombrero"""
    hx = kw.pop("hext", ""); bx = kw.pop("bext", "")
    if face == "back": hx = '<path d="M-47 -8 Q-52 24 -40 42 Q0 54 40 42 Q52 24 47 -8Z" fill="#15100c"/><path d="M-20 -30 Q-26 10 -18 40 M16 -34 Q22 10 16 42" stroke="#fff" stroke-opacity=".07" stroke-width="6" fill="none"/>' + hx
    elif face == "side": hx = '<path d="M-47 -20 Q-57 16 -46 44 Q-32 50 -24 30 Q-30 0 -16 -34Z" fill="#15100c"/>' + hx
    else: hx = _melena() + hx
    if delantal: bx = '<path d="M-26 -206 L26 -206 L30 -150 L46 -140 L42 -22 Q0 -10 -42 -22 L-46 -140 L-30 -150Z" fill="#6a4228"/><path d="M-26 -206 L-14 -232 M26 -206 L14 -232" stroke="#4a2c18" stroke-width="7"/><path d="M-44 -128 Q0 -118 44 -128" stroke="#4a2c18" stroke-width="6" fill="none"/><path d="M-24 -96 L24 -96 L20 -58 L-20 -58Z" fill="#5a3620"/>' + bx
    return person(i, p, x, y, s, "man", face, state, hat=False, skin=CSK, hair="#15100c", shirt="#e9dfc8", pants="#4a4038", poncho=PONCHO if poncho else None, flip=flip, tint=tint, hext=hx, bext=bx, **kw)

def FRAILE(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, k=0, **kw):
    """fraile franciscano: hábito pardo hasta los pies, cordón blanco, capucha caída y tonsura"""
    c, c2 = ("#7a5238", "#5c3c28") if k % 2 == 0 else ("#6c4a36", "#4e3324"); hc = "#8a7a6a" if k % 2 else "#4a3626"
    bx = (f'<path d="M-44 -224 Q0 -242 44 -224 L62 -2 Q0 12 -62 -2Z" fill="{c}"/><path d="M14 -230 Q44 -224 44 -224 L62 -2 Q40 6 22 6Z" fill="{c2}" opacity=".7"/><path d="M-18 -120 L-24 0 M20 -118 L30 -4" stroke="#000" stroke-opacity=".16" stroke-width="5"/>'
          f'<path d="M-46 -124 Q0 -112 46 -124" stroke="#efe6d2" stroke-width="8" fill="none"/><path d="M18 -118 L24 -54 M10 -118 L12 -40" stroke="#efe6d2" stroke-width="5" stroke-linecap="round"/><circle cx="24" cy="-76" r="5" fill="#efe6d2"/><circle cx="12" cy="-62" r="5" fill="#efe6d2"/>'
          f'<path d="M-46 -222 Q0 -186 46 -222 Q34 -244 0 -240 Q-34 -244 -46 -222Z" fill="{c2}"/>')
    hx = f'<path d="M-48 -2 Q-54 -34 -36 -44 Q-40 -18 -36 4Z M48 -2 Q54 -34 36 -44 Q40 -18 36 4Z" fill="{hc}"/><path d="M-40 -34 Q0 -12 40 -34 Q30 -26 0 -24 Q-30 -26 -40 -34Z" fill="{hc}"/><path d="M-37 -44 Q-30 -66 0 -67 Q30 -66 37 -44Z" fill="#d0a07c"/><path d="M-20 -58 Q-2 -64 16 -59" stroke="#fff" stroke-opacity=".3" stroke-width="4" fill="none" stroke-linecap="round"/>' if face != "back" else f'<ellipse cx="0" cy="-24" rx="24" ry="17" fill="#c98f6a"/>'
    g = person(i, p, x, y, s, "man", face, state, hat=False, skin="#d0a07c", hair=hc, shirt=c, pants=c2, flip=flip, tint=tint, bext=bx + kw.pop("bext", ""), hext=hx + kw.pop("hext", ""), **kw)
    return g.replace(f'<path id="{i}-hairf" d="M-49 -6 Q-52 -62 0 -64 Q52 -62 49 -6 Q42 -34 0 -36 Q-42 -34 -49 -6Z"', f'<path id="{i}-hairf" d="M-49 -6 Q-54 -40 -34 -46 L34 -46 Q54 -40 49 -6 Q42 -34 0 -36 Q-42 -34 -49 -6Z"')

DB = dict(n=("#150a1c", "#251230", "#7a1f2a", "#c8463a"))      # diablo: silueta, luz, forro, filo
def _mano_d(col="#5a2030", up=False):
    """mano larga y fina del diablo (dedos hacia abajo; up: palma arriba)"""
    if up: return f'<path d="M-13 0 L13 0 L20 18 L46 26 Q52 32 44 36 L-34 36 Q-44 30 -36 22 L-18 16Z" fill="{col}"/><path d="M20 20 Q46 10 62 14 M-18 18 Q-40 6 -54 8 M8 18 Q22 2 38 0" stroke="{col}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    return f'<path d="M-12 -4 L12 -4 L14 24 Q0 34 -14 24Z" fill="{col}"/>' + "".join(f'<path d="M{a} 20 Q{a*1.5:.0f} 40 {b} {c_}" stroke="{col}" stroke-width="7" fill="none" stroke-linecap="round"/>' for a, b, c_ in ((-10, -15, 62), (-3, -4, 72), (4, 7, 70), (10, 17, 58))) + f'<path d="M12 6 Q26 14 28 34" stroke="{col}" stroke-width="7" fill="none" stroke-linecap="round"/>'
def _cabeza_d(i, s=1.0, face="front", eyes=True, smile=True):
    """cabeza del diablo (centro en 0,0; ≈ 90 × 140 sin cuernos): rostro afilado en sombra, dos brasas, sonrisa fina, cuernos esbeltos"""
    k, k2, f, r = DB["n"]
    g = f'<g transform="scale({s})">'
    for sx in (-1, 1):
        g += f'<path d="M{sx*18} -50 Q{sx*52} -72 {sx*56} -112 Q{sx*56} -146 {sx*34} -172 Q{sx*82} -148 {sx*82} -104 Q{sx*78} -62 {sx*40} -34Z" fill="#33202c"/><path d="M{sx*40} -36 Q{sx*74} -62 {sx*78} -104 Q{sx*76} -140 {sx*44} -164" stroke="{r}" stroke-width="3.4" fill="none" opacity=".8"/><path d="M{sx*42} -10 L{sx*68} -30 L{sx*44} 12Z" fill="#4a1a2a"/>'
    g += f'<path d="M-44 -30 Q-50 10 -28 42 L0 70 L28 42 Q50 10 44 -30 Q34 -62 0 -64 Q-34 -62 -44 -30Z" fill="#5a2032"/><path d="M6 -64 Q34 -62 44 -30 Q50 10 28 42 L0 70 Q26 20 6 -64Z" fill="#000" opacity=".25"/>'
    g += f'<path d="M-46 -20 Q-52 -66 0 -72 Q52 -66 46 -20 Q34 -44 16 -46 L0 -22 L-16 -46 Q-34 -44 -46 -20Z" fill="{k}"/><path d="M-13 50 Q0 58 13 50 L0 92Z" fill="{k}"/>'
    if face == "front":
        g += f'<path d="M-34 -12 L-9 -1 M34 -12 L9 -1" stroke="{k}" stroke-width="6" stroke-linecap="round"/><path d="M-3 2 L-6 20 L6 20" stroke="#2a0c16" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        g += f'<path d="M-24 28 Q-10 22 0 27 Q10 22 24 28 Q32 26 36 18 M-24 28 Q-32 26 -36 18" stroke="{k}" stroke-width="5" fill="none" stroke-linecap="round"/>'
        if smile: g += '<path d="M-15 38 Q2 47 19 34" stroke="#f2d8c0" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
        if eyes: g += f'<g id="{i}-eyes"><circle cx="-19" cy="4" r="22" fill="url(#{i}-eg)"/><circle cx="19" cy="4" r="22" fill="url(#{i}-eg)"/><path d="M-29 0 Q-18 -2 -10 7 Q-22 11 -29 0Z M29 0 Q18 -2 10 7 Q22 11 29 0Z" fill="#ffd27a"/><circle cx="-18" cy="4.5" r="2.4" fill="#8a1a10"/><circle cx="18" cy="4.5" r="2.4" fill="#8a1a10"/></g>'
    return g + '</g>'
def _eg(i): return f'<radialGradient id="{i}-eg"><stop offset="0" stop-color="#ff6a2a" stop-opacity=".95"/><stop offset=".45" stop-color="#ff3a14" stop-opacity=".35"/><stop offset="1" stop-color="#ff3a14" stop-opacity="0"/></radialGradient>'
def DIAB(i, p, x=0, y=0, s=1.0, flip=1, face="front", tint=None, up=(False, False), smile=True, shadow=True, eyes=True):
    """el diablo de Cantuña: caballero alto y elegante de capa larga con forro rojo. ≈ 690 px a s=1 (cuernos incluidos; cabeza en y≈-548). ids {i}-pos > {i} > {i}-cape, {i}-head, {i}-eyes, {i}-aL, {i}-aR (brazos: 0 = colgando; -90/90 = al frente)"""
    k, k2, f, r = DB["n"]; back = face == "back"
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">{_eg(i)}'
    if shadow: g += '<ellipse cx="0" cy="4" rx="150" ry="18" fill="#000" opacity=".35"/>'
    g += f'<g id="{i}-cape"><path d="M-62 -478 Q-128 -360 -150 -170 Q-166 -50 -186 0 Q-90 18 0 8 Q90 18 186 0 Q166 -50 150 -170 Q128 -360 62 -478Z" fill="{k}"/><path d="M62 -478 Q128 -360 150 -170 Q166 -50 186 0" stroke="{r}" stroke-width="5" fill="none" opacity=".8"/>'
    if not back: g += f'<path d="M-44 -470 Q-96 -330 -112 -150 Q-120 -40 -136 -4 Q-60 8 0 4 Q60 8 136 -4 Q120 -40 112 -150 Q96 -330 44 -470Z" fill="{f}"/><path d="M-70 -330 Q-92 -160 -100 -4 M70 -330 Q92 -160 100 -4" stroke="#4a0e18" stroke-width="9" fill="none" opacity=".6"/>'
    else: g += f'<path d="M-60 -400 Q-84 -200 -100 0 M0 -430 L0 4 M60 -400 Q84 -200 100 0" stroke="{k2}" stroke-width="9" fill="none"/>'
    g += '</g>'
    if not back:
        for sx in (-1, 1): g += f'<path d="M{sx*6} -262 L{sx*42} -262 Q{sx*40} -130 {sx*30} -14 L{sx*14} -14 Q{sx*16} -130 {sx*6} -262Z" fill="{k}"/><path d="M{sx*12} -20 L{sx*32} -20 Q{sx*36} -4 {sx*62} 2 L{sx*12} 4Z" fill="#0c0510"/>'
        g += f'<path d="M-50 -470 Q0 -490 50 -470 Q44 -380 38 -300 L46 -240 Q0 -226 -46 -240 L-38 -300 Q-44 -380 -50 -470Z" fill="{k2}"/><path d="M0 -476 L0 -236" stroke="{r}" stroke-width="3" opacity=".6"/>' + "".join(f'<circle cx="0" cy="{q}" r="5" fill="#d8a24a"/>' for q in (-446, -412, -378, -344)) + f'<path d="M-40 -302 Q0 -290 40 -302" stroke="{r}" stroke-width="6" fill="none" opacity=".8"/>'
    for nm, sx, u in (() if back else (("aL", -1, up[0]), ("aR", 1, up[1]))):
        g += f'<g transform="translate({sx*52},-452)"><g id="{i}-{nm}"><path d="M-18 -8 Q0 -24 18 -8 L15 96 L13 190 L-13 190 L-15 96Z" fill="{k2}"/><path d="M{sx*16} 0 L{sx*13} 186" stroke="{r}" stroke-width="3" opacity=".65"/><path d="M-17 180 L17 180 L15 202 L-15 202Z" fill="#efe6d6"/><g transform="translate(0,204)">{_mano_d(up=u)}</g></g></g>'
    if not back: g += f'<path d="M-62 -482 Q-90 -540 -92 -602 Q-62 -540 -20 -494 L0 -466 L20 -494 Q62 -540 92 -602 Q90 -540 62 -482 Q0 -446 -62 -482Z" fill="{f}"/><path d="M-62 -482 Q-90 -540 -92 -602 M92 -602 Q90 -540 62 -482" stroke="{k}" stroke-width="12" fill="none" stroke-linecap="round"/>'
    g += f'<g transform="translate(0,-548)"><g id="{i}-head">' + (_cabeza_d(i, 1, "front", eyes, smile) if not back else _cabeza_d(i, 1, "back", False, False) + f'<ellipse cx="0" cy="-6" rx="47" ry="58" fill="{k}"/>') + '</g></g>'
    if back: g += f'<path d="M-66 -470 Q-86 -530 -84 -584 Q0 -520 84 -584 Q86 -530 66 -470 Q0 -450 -66 -470Z" fill="{k}" stroke="{r}" stroke-width="4"/>'
    return g + '</g></g>'
def DIAJS(i, d, sway=1.1, per=1.6):
    """la capa respira y las brasas laten"""
    return FT(f"#{i}-cape", {"skewX": -sway, "svgOrigin": "0 -470"}, {"skewX": sway, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/per))}, 0) + FT(f"#{i}-eyes", {"opacity": .72}, {"opacity": 1, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/.5))}, 0)

DLC = [("#c8482e", "#f09a62", "#8a2a1c"), ("#9a3a62", "#d88aa0", "#642040"), ("#d8762e", "#f8c07a", "#9a4a18"), ("#7a4a9a", "#b898d0", "#4c2a68")]
def DLL(i, p, x, y, s=1.0, flip=1, k=0, pose="libre", load=True, mood="risa", tint=None, blk="n"):
    """diablillo de cuento: barrigón, cuernitos, orejas grandes, cola con punta y sonrisa. ≈ 200 px a s=1. pose: libre | carga (piedra sobre la cabeza). ids {i}-pos > {i}: -body -head -eyes -aL -aR -lL -lR -tail -ld"""
    a, b, c = DLC[k % len(DLC)]
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}"><ellipse cx="0" cy="3" rx="46" ry="8" fill="#000" opacity=".3"/>'
    g += f'<g transform="translate(-24,-44)"><g id="{i}-tail"><path d="M0 0 Q-44 14 -56 -20 Q-62 -52 -38 -58" stroke="{a}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M-44 -76 L-18 -62 L-40 -44Z" fill="{c}"/></g></g>'
    for nm, sx in (("lL", -1), ("lR", 1)): g += f'<g transform="translate({sx*17},-34)"><g id="{i}-{nm}"><rect x="-9" y="-4" width="18" height="34" rx="9" fill="{a}"/><path d="M-11 34 Q-12 22 2 22 Q20 24 20 34Z" fill="{c}"/></g></g>'
    g += f'<g id="{i}-body"><path d="M-36 -34 Q-46 -92 0 -100 Q46 -92 36 -34 Q0 -16 -36 -34Z" fill="{a}"/><path d="M-21 -34 Q-26 -76 0 -80 Q26 -76 21 -34 Q0 -24 -21 -34Z" fill="{b}"/><path d="M-9 -48 q3 5 6 0" stroke="{c}" stroke-width="3" fill="none"/>'
    if pose == "carga" and load: g += f'<g id="{i}-ld">' + PIEDRA(f"{i}pz", p, 0, -216, .4, tone=blk, glow=0, crack=False) + '</g>'
    ar = {"libre": (38, -38), "carga": (164, -164)}[pose]
    for nm, sx, r_ in (("aL", -1, ar[0]), ("aR", 1, ar[1])): g += f'<g transform="translate({sx*33},-82) rotate({r_})"><g id="{i}-{nm}"><rect x="-7" y="-4" width="14" height="50" rx="7" fill="{a}"/><path d="M-6 44 L-10 58 M0 46 L0 61 M6 44 L10 58" stroke="{c}" stroke-width="6" stroke-linecap="round"/></g></g>'
    g += f'<g transform="translate(0,-122)"><g id="{i}-head">' + "".join(f'<path d="M{sx*34} -8 Q{sx*70} -34 {sx*74} -52 Q{sx*78} -10 {sx*38} 14Z" fill="{a}"/><path d="M{sx*42} -8 Q{sx*62} -24 {sx*66} -36 Q{sx*66} -8 {sx*42} 6Z" fill="{b}"/><path d="M{sx*12} -36 Q{sx*18} -58 {sx*36} -64 Q{sx*36} -44 {sx*27} -30Z" fill="#f4e2c0"/>' for sx in (-1, 1))
    g += f'<ellipse cx="0" cy="0" rx="43" ry="39" fill="{a}"/><path d="M-28 -24 Q0 -40 26 -26" stroke="#fff" stroke-opacity=".28" stroke-width="6" fill="none" stroke-linecap="round"/>'
    g += f'<g id="{i}-eyes">' + "".join(f'<ellipse cx="{sx*16}" cy="-5" rx="12.5" ry="14.5" fill="#fff2a8"/><ellipse cx="{sx*16 + 3}" cy="-3" rx="4.6" ry="8" fill="#2a0e10"/><circle cx="{sx*16 + 5}" cy="-7" r="2.2" fill="#fff"/>' for sx in (-1, 1)) + '</g>'
    g += f'<path d="M-30 -24 L-8 -17 M30 -24 L8 -17" stroke="{c}" stroke-width="5" stroke-linecap="round"/>'
    g += {"risa": '<path d="M-22 13 Q0 38 24 11 Q2 21 -22 13Z" fill="#4a1216"/><path d="M-12 16 l5 8 l5 -6Z M9 16 l4 7 l5 -8Z" fill="#fff"/>', "susto": '<ellipse cx="0" cy="20" rx="8" ry="10" fill="#4a1216"/>', "esfuerzo": '<path d="M-14 18 L14 18" stroke="#4a1216" stroke-width="9" stroke-linecap="round"/><path d="M-8 18 L-8 22 M0 15 L0 22 M8 15 L8 22" stroke="#fff" stroke-width="3"/>'}[mood]
    return g + '</g></g></g></g></g>'
def DLRUN(i, d, per=.3, amp=34, t0=0.0, bob=9, arms=False):
    n = max(1, int(d/(per/2)))
    js = FT(f"#{i}-lL", {"rotation": -amp, "svgOrigin": "0 0"}, {"rotation": amp, "duration": per/2, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0) + FT(f"#{i}-lR", {"rotation": amp, "svgOrigin": "0 0"}, {"rotation": -amp, "duration": per/2, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0)
    js += FT(f"#{i}-body", {"y": 0}, {"y": -bob, "duration": per/4, "ease": "sine.inOut", "yoyo": True, "repeat": n*2}, t0) + FT(f"#{i}-tail", {"rotation": -16, "svgOrigin": "0 0"}, {"rotation": 18, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/per))}, t0)
    if arms: js += FT(f"#{i}-aL", {"rotation": -26, "svgOrigin": "0 0"}, {"rotation": 36, "duration": per/2, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0) + FT(f"#{i}-aR", {"rotation": -36, "svgOrigin": "0 0"}, {"rotation": 26, "duration": per/2, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0)
    return js

# la minihistoria: el viejo albañil, la nieta y ella, años después (misma cinta roja y misma trenza)
NSKN = "#b9825c"
def ALB(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, hat=True, **kw):
    """el viejo albañil: sombrero de paja, bigote blanco, camisa azul gastada y mandil claro con cal"""
    bx = '<path d="M-24 -190 L24 -190 L40 -110 L36 -34 Q0 -24 -36 -34 L-40 -110Z" fill="#e6d8ba"/><path d="M-24 -190 L-14 -230 M24 -190 L14 -230" stroke="#c8b48c" stroke-width="6"/><path d="M-22 -86 L22 -86 L19 -54 L-19 -54Z" fill="#d2c09a"/><circle cx="-26" cy="-60" r="5" fill="#fff" opacity=".6"/><circle cx="24" cy="-128" r="6" fill="#fff" opacity=".5"/>' if face != "back" else ""
    return person(i, p, x, y, s, "man", face, state, hat=hat, skin="#b47c58", shirt="#5d7f98", pants="#5a4a3c", old=True, flip=flip, tint=tint, bext=bx + kw.pop("bext", ""), **kw)
_CINTA = '<path d="M-50 -20 Q-44 -64 0 -66 Q44 -64 50 -20 L42 -24 Q36 -54 0 -55 Q-36 -54 -42 -24Z" fill="#d8392e"/><path d="M34 -52 L58 -70 L62 -44Z M34 -50 L52 -28 L28 -32Z" fill="#d8392e"/><circle cx="36" cy="-48" r="6" fill="#a8261e"/>'
def NIET(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """la nieta: trenzas con cinta roja y vestido verde azulado"""
    return person(i, p, x, y, s*.7, "kid", face, state, hat=False, skin=NSKN, hair="#1c120e", shirt="#2f8a86", pants=NSKN, skirt="#2f8a86", hairstyle="braid", kidk=True, flip=flip, tint=tint, bext=_VESTIDO("#2f8a86", "#f0d9a0") + kw.pop("bext", ""), hext=_CINTA + kw.pop("hext", ""), **kw).replace("#e0457b", "#d8392e")
def ELLA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """la nieta ya adulta: la misma cinta roja en las trenzas, blusa clara y falda verde azulada"""
    return person(i, p, x, y, s, "woman", face, state, hat=False, skin=NSKN, hair="#1c120e", shirt="#f0e2c4", skirt="#2a7672", hairstyle="braid", flip=flip, tint=tint, hext=_CINTA + kw.pop("hext", ""), **kw).replace("#e0457b", "#d8392e")

# ---------------- atrezo
def BLQ(x, y, w=90, h=56, pal="q_noche", k=0, d=16, cls=None, rot=0):
    """sillar suelto en tres caras (barato, para pilas y manos). (x,y) = centro de la base"""
    c = QC[pal]; f = c["bk"][k % 4]
    return (f'<g transform="translate({x},{y}) rotate({rot})"' + (f' class="{cls}"' if cls else "") + f'><path d="M{-w/2} {-h} L{w/2} {-h} L{w/2} 0 L{-w/2} 0Z" fill="{f}"/><path d="M{-w/2} {-h} L{-w/2 + d} {-h - d*.8:.0f} L{w/2 + d} {-h - d*.8:.0f} L{w/2} {-h}Z" fill="{c["fi"]}" opacity=".75"/><path d="M{-w/2} {-h} L{-w/2 + d} {-h - d*.8:.0f} L{w/2 + d} {-h - d*.8:.0f} L{w/2} {-h}Z" fill="{f}" opacity=".35"/>'
            f'<path d="M{w/2} {-h} L{w/2 + d} {-h - d*.8:.0f} L{w/2 + d} {-d*.8:.0f} L{w/2} 0Z" fill="{c["jt"]}"/><path d="M{-w*.3:.0f} {-h*.6:.0f} l9 -7 M{w*.1:.0f} {-h*.35:.0f} l10 -7" stroke="#000" stroke-width="3" opacity=".2" stroke-linecap="round"/></g>')
def PILA_B(x, y, pal="q_noche", s=1.0, n=(3, 2, 1), k=0, w=92, h=54):
    """pila de sillares sueltos; (x,y) = centro de la base"""
    g = f'<g transform="translate({x},{y}) scale({s})">'; yy = 0
    for q, m in enumerate(n):
        for u in range(m): g += BLQ((u - (m - 1)/2)*(w + 6) + (q % 2)*8, yy, w, h, pal, k + q*2 + u)
        yy -= h
    return g + '</g>'
def ANDAMIO(x, y, w=260, h=420, col=("#5a4030", "#8a664a"), lv=2):
    """andamio de palos y tablas; base izquierda en (x,y)"""
    a, b = col; g = "".join(f'<path d="M{x + u} {y} L{x + u + 4} {y - h}" stroke="{a}" stroke-width="13" stroke-linecap="round"/>' for u in (0, w/2, w))
    for q in range(lv): yy = y - h*(q + 1)/lv + 26; g += f'<rect x="{x - 26}" y="{yy:.0f}" width="{w + 56}" height="16" rx="4" fill="{b}"/><path d="M{x} {yy + h/lv:.0f} L{x + w/2} {yy + 12:.0f}" stroke="{a}" stroke-width="8"/>'
    return g
FIRMA = "M52 -34 C20 -58 -16 -20 4 14 C16 32 44 22 56 6 C64 -12 92 -16 92 2 C92 20 66 24 66 8 C66 -8 92 -14 94 -8 L94 14 C100 20 108 4 114 -8 L114 16 C116 -4 130 -14 138 -6 C144 2 138 18 146 16 C156 10 164 -30 168 -46 L164 8 C166 20 178 14 188 -8 C186 14 196 22 208 8 L212 -8 L212 14 C218 18 224 0 230 -8 L230 16 C232 -4 246 -14 254 -6 C260 2 254 18 262 14 C272 -6 296 -18 300 -4 C300 16 276 22 276 6 C278 -8 300 -14 302 -8 L302 12 C308 20 330 12 352 -6 M146 -20 L190 -28 M234 -30 Q244 -42 252 -32 Q260 -22 268 -34"
def CONTRATO(p, cx, cy, s=1.0, rot=-3, n=8, signed=False, seal=True, ink="#2a1410", name=True):
    """el pacto: pergamino con renglones (.{p}-ln se dibujan), firma (.{p}-fi) y sello de cera (.{p}-se). ≈ 620 × 860 a s=1"""
    g = f'<g transform="translate({cx},{cy}) rotate({rot}) scale({s})"><path d="M-310 -400 Q-326 0 -304 400 Q-150 414 0 402 Q160 414 306 398 Q326 0 308 -402 Q150 -414 0 -402 Q-160 -414 -310 -400Z" fill="#000" opacity=".35" transform="translate(16,20)"/>'
    g += '<path d="M-310 -400 Q-326 0 -304 400 Q-150 414 0 402 Q160 414 306 398 Q326 0 308 -402 Q150 -414 0 -402 Q-160 -414 -310 -400Z" fill="#ecd9ae"/><path d="M-310 -400 Q-326 0 -304 400 L-262 402 Q-282 0 -266 -404Z M308 -402 Q326 0 306 398 L268 402 Q286 0 270 -404Z" fill="#b98c50" opacity=".28"/><path d="M-330 -410 Q0 -440 330 -412 Q344 -384 326 -372 Q0 -400 -326 -370 Q-344 -384 -330 -410Z" fill="#d8bd86"/><path d="M-326 -372 Q0 -402 326 -374" stroke="#8a6434" stroke-width="5" fill="none" opacity=".6"/>'
    r = R(6); g += f'<path class="{p}-ln" d="M-200 -300 Q-190 -350 -160 -330 Q-140 -300 -170 -286 Q-130 -290 -120 -320 M-104 -300 " stroke="#8a1a1a" stroke-width="9" fill="none" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/>'
    for k in range(n):
        y0 = -270 + k*56; ln = r.randint(330, 440); x0 = -228 + (110 if k == 0 else 0); ln -= 110 if k == 0 else 0
        g += f'<path class="{p}-ln" d="M{x0} {y0} ' + " ".join(f"q{ln/16:.0f} {r.choice([-12, 12])} {ln/8:.0f} 0" for _ in range(8)) + f'" stroke="{ink}" stroke-width="6" fill="none" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" opacity=".75"/>'
    g += '<path d="M-210 292 L170 292" stroke="#8a6434" stroke-width="4" opacity=".7"/><path d="M-236 262 l22 26 M-214 262 l-22 26" stroke="#8a6434" stroke-width="5" opacity=".7" stroke-linecap="round"/>'
    g += f'<g transform="translate(-180,262)"><path class="{p}-fi" d="{FIRMA}" stroke="#7a0f14" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="{0 if signed else 1.1}"/></g>'
    if seal: g += f'<g transform="translate(222,318)">{sello_cera(0, 0, 1.15, f"{p}-se")}</g>'
    return g + '</g>'
def BALANZA(i, p, x, y, s=1.0, L="", RR="", col=("#d8a94a", "#8a6420", "#ffe9ae")):
    """balanza de platillos; base en (x,y), ≈ 620 de ancho. L y RR = lo que va en cada platillo (base en (0,0)). Mueve con BALJS"""
    a, b, c = col
    g = f'<g transform="translate({x},{y}) scale({s})"><path d="M-110 0 Q-90 -34 -30 -40 L30 -40 Q90 -34 110 0Z" fill="{b}"/><rect x="-11" y="-520" width="22" height="490" rx="8" fill="{a}"/><rect x="-11" y="-520" width="7" height="490" fill="{c}" opacity=".7"/><path d="M-22 -520 L0 -572 L22 -520Z" fill="{a}"/><circle cx="0" cy="-300" r="17" fill="{b}"/>'
    for sx, q, inner in ((-1, "pL", L), (1, "pR", RR)):
        g += f'<g transform="translate({sx*236},-500)"><g id="{i}-{q}"><path d="M0 0 L-104 262 M0 0 L104 262 M0 0 L0 262" stroke="{b}" stroke-width="5"/><g transform="translate(0,262)">{inner}</g><path d="M-122 262 Q0 330 122 262Z" fill="{a}"/><path d="M-122 262 L122 262" stroke="{c}" stroke-width="8" stroke-linecap="round"/></g></g>'
    return g + f'<g transform="translate(0,-500)"><g id="{i}-bm"><path d="M-244 0 Q-120 -34 0 -18 Q120 -34 244 0 Q120 6 0 16 Q-120 6 -244 0Z" fill="{a}"/><path d="M-240 -2 Q-120 -34 0 -18 Q120 -34 240 -2" stroke="{c}" stroke-width="5" fill="none"/><circle cx="0" cy="0" r="22" fill="{b}"/><circle cx="0" cy="0" r="11" fill="{c}"/></g></g></g>'
def BALJS(i, seq):
    """seq = [(t, ángulo, dur)]: el brazo gira y los platillos suben/bajan (L=236)"""
    js = ""; a0 = seq[0][1]
    for q, (t, a, du) in enumerate(seq):
        dy = 236*math.sin(math.radians(a)); d0 = 236*math.sin(math.radians(a0)); e = "sine.inOut"
        js += FT(f"#{i}-bm", {"rotation": a0, "svgOrigin": "0 0"}, {"rotation": a, "duration": du, "ease": e, "immediateRender": q == 0}, t) + FT(f"#{i}-pL", {"y": -d0}, {"y": -dy, "duration": du, "ease": e, "immediateRender": q == 0}, t) + FT(f"#{i}-pR", {"y": d0}, {"y": dy, "duration": du, "ease": e, "immediateRender": q == 0}, t); a0 = a
    return js
def ALMAL(i, p, x, y, s=1.0, k=0, col="#cfe6ff"):
    """el alma: una luz pequeña y viva, sin rostro (lengua de luz que ondula, con dos volutas y chispas; halo `.{p}-al{k}`)"""
    return (f'<g transform="translate({x},{y}) scale({s})"><g id="{i}">' + glowc(p, 0, -30, 190, "#bcd8ff", .85, 80 + k, f"al{k}") + f'<path d="M6 -132 C-6 -104 26 -88 18 -58 C40 -66 44 -92 36 -108 C62 -74 58 -30 40 -6 C28 14 12 22 -4 20 C-34 18 -50 -6 -44 -34 C-40 -56 -24 -64 -26 -88 C-10 -80 -6 -70 -8 -56 C6 -76 -8 -104 6 -132Z" fill="{col}"/><path d="M2 -66 C-2 -50 18 -40 16 -20 C14 -2 6 8 -4 8 C-18 6 -26 -6 -22 -20 C-18 -34 -4 -42 2 -66Z" fill="#ffffff"/>'
            + "".join(f'<circle cx="{a}" cy="{b}" r="{c}" fill="#ffffff" opacity=".85"/>' for a, b, c in ((-58, -70, 4), (62, -46, 5), (-40, -124, 3.4), (50, -136, 4), (-70, -14, 3.4))) + '</g></g>')
def ALJS(i, p, d, k=0): return FT(f"#{i}", {"y": 8, "scaleY": .94, "svgOrigin": "0 20"}, {"y": -10, "scaleY": 1.08, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/.6))}, 0) + FT(f".{p}-al{k}", {"opacity": .5}, {"opacity": .95, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/.45))}, 0)

def MANOPIE(i, p, s=1.0, tone="n", sleeve=PONCHO, skin=CSK, dk="#7a4c30", k=50, glow=.7, stone=True, band=True):
    """una mano que sostiene LA piedra desde abajo; origen = centro de la piedra. Va dentro de MV"""
    a, b = sleeve
    g = f'<g transform="scale({s})"><path d="M-60 70 L74 70 Q96 240 132 420 L-24 460 Q-40 240 -60 70Z" fill="{skin}"/><path d="M40 90 Q62 240 96 420 L132 420 Q96 240 74 70Z" fill="#000" opacity=".12"/><path d="M-52 330 L140 290 Q190 560 220 900 L-60 900 Q-40 560 -52 330Z" fill="{a}"/>' + (f'<path d="M-53 352 L146 310 L154 352 L-54 396Z" fill="{b}"/>' if band else '')
    g += f'<path d="M-104 0 Q-120 90 -60 124 L70 124 Q128 90 112 0Z" fill="{skin}"/>'
    if stone: g += PIEDRA(i, p, 0, 0, 1, 0, tone, glow, k)
    g += "".join(f'<g transform="translate({-92 + q*46},{112 - (6 if q in (1, 2) else 0)}) rotate({(q - 1.5)*3})"><rect x="-19" y="-66" width="38" height="92" rx="19" fill="{skin}"/><path d="M-10 -50 Q0 -60 10 -50 L9 -36 Q0 -30 -9 -36Z" fill="#fff" opacity=".28"/><path d="M-19 -8 Q0 0 19 -8" stroke="{dk}" stroke-width="3" fill="none" opacity=".5"/></g>' for q in range(4))
    g += f'<path d="M112 118 Q166 92 158 30 Q154 4 136 6 Q120 10 124 40 Q122 74 92 92Z" fill="{skin}"/><path d="M128 14 Q140 4 150 18" stroke="#fff" stroke-width="5" fill="none" opacity=".3" stroke-linecap="round"/>'
    return g + '</g>'
def BRAZOH(s=1.0, flip=1, skin=CSK, sleeve=PONCHO, dk="#7a4c30", point=False):
    """antebrazo horizontal que entra desde la derecha hacia -x (mano en el origen, dedos hacia -x)"""
    a, b = sleeve
    g = f'<g transform="scale({s*flip},{s})"><path d="M20 -44 Q240 -66 420 -92 L440 96 Q240 70 20 46Z" fill="{skin}"/><path d="M20 20 Q240 40 440 66 L440 96 Q240 70 20 46Z" fill="#000" opacity=".12"/><path d="M330 -128 L1200 -210 L1200 230 L346 128Z" fill="{a}"/><path d="M330 -128 L396 -134 L412 134 L346 128Z" fill="{b}"/><path d="M-20 -50 Q50 -66 60 0 Q50 62 -20 50 Q-50 0 -20 -50Z" fill="{skin}"/>'
    for q in range(4): L = (150, 168, 160, 128)[q] if not point or q == 0 else 60; g += f'<rect x="{-L}" y="{-52 + q*26}" width="{L + 10}" height="27" rx="13.5" fill="{skin}"/><path d="M{-L + 14} {-26 + q*26} L-10 {-26 + q*26}" stroke="{dk}" stroke-width="2.6" opacity=".45"/>'
    return g + f'<path d="M10 40 Q-40 92 -92 78 Q-104 60 -86 52 Q-50 50 -34 22Z" fill="{skin}"/></g>'
def RAYOL(p, hx, hy, w0, x1, y1, w1, col="#ffe6a8", op=.5, cls="ry", k=0, motes=16, seed=4):
    """haz de luz que entra por el hueco: de (hx,hy) ancho w0 a (x1,y1) ancho w1 + motas de polvo `.{p}-mo{k}`. Clase .{p}-{cls}"""
    L = math.hypot(x1 - hx, y1 - hy); nx, ny = -(y1 - hy)/L, (x1 - hx)/L; r = R(seed)
    q = [(hx + nx*w0/2, hy + ny*w0/2), (hx - nx*w0/2, hy - ny*w0/2), (x1 - nx*w1/2, y1 - ny*w1/2), (x1 + nx*w1/2, y1 + ny*w1/2)]
    g = f'<linearGradient id="{p}-rl{k}" gradientUnits="userSpaceOnUse" x1="{hx}" y1="{hy}" x2="{x1}" y2="{y1}"><stop offset="0" stop-color="{col}" stop-opacity=".95"/><stop offset="1" stop-color="{col}" stop-opacity=".12"/></linearGradient><g class="{p}-{cls}" opacity="{op}"><path d="M' + " L".join(f"{a:.0f} {b:.0f}" for a, b in q) + f'Z" fill="url(#{p}-rl{k})"/></g>'
    for _ in range(motes): u = r.random(); v = r.uniform(-.45, .45)*(w0 + (w1 - w0)*u); g += f'<circle class="{p}-mo{k}" cx="{hx + (x1 - hx)*u + nx*v:.0f}" cy="{hy + (y1 - hy)*u + ny*v:.0f}" r="{r.uniform(2, 4.6):.1f}" fill="#fff3cc" opacity=".6"/>'
    return g
def RAYJS(p, d, k=0, cls="ry", lo=.42, hi=.6): return FT(f".{p}-{cls}", {"opacity": lo}, {"opacity": hi, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/.9))}, 0) + FT(f".{p}-mo{k}", {"y": 16, "x": -8, "opacity": .2}, {"y": -22, "x": 10, "opacity": .9, "duration": 1.5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/1.5)), "stagger": .07}, 0)
ADO = dict(n=("#4a3428", "#3e2a20", "#563e30", "#35241c"), c=("#b8804e", "#a87244", "#c89060", "#98643a"), a=("#6e4c38", "#5e3f2e", "#7c5842", "#523628"))
def ADOBE(p, x, y, w, rows, bh=110, bw=(190, 280), seed=5, tone="n", hole=None, detail=2, cls="rw"):
    """pared de adobe de la casa (interior en penumbra n, cálido c, medio a)"""
    c = QC["q_amb"]; j0, f0 = c["jt"], c["fi"]; c["jt"], c["fi"] = {"n": ("#1c120e", "#a87a50"), "c": ("#6a4228", "#ffe0a8"), "a": ("#33211a", "#d8a878")}[tone]
    g = SILLARES(p, x, y, w, rows, bh, bw, seed, "q_amb", hole, cls, detail, tones=ADO[tone]); c["jt"], c["fi"] = j0, f0
    return g
def GENTE(i, p, x, y, s=1.0, k=0, face="back", state="calm", flip=1, tint=None, **kw):
    """visitantes de hoy en la plaza (k = 0..5)"""
    a = [dict(kind="man", shirt="#e8b23c", pants="#3a4a66", hat=False, skin="#b9825c", hair="#1a120e"), dict(kind="woman", shirt="#f2f2ee", skirt="#c84a3c", hat=False, skin="#c99068", hair="#2a1a12", hairstyle="long"), dict(kind="man", shirt="#3f8a7a", pants="#5a4a40", hat=True, skin="#a9714c", mustache=True),
         dict(kind="kid", shirt="#e0604a", pants="#3a4a66", skirt=None, hat=False, skin="#b07a55", hair="#15100c", kidk=True), dict(kind="kid", shirt="#5aa0d0", pants="#b9825c", skirt="#5aa0d0", hat=False, skin="#b9825c", hair="#15100c", hairstyle="braid", kidk=True), dict(kind="man", shirt="#d8dce4", pants="#2a2a34", hat=False, skin="#d8a884", hair="#6a4a2a")][k % 6]
    return person(i, p, x, y, s*(.64 if a["kind"] == "kid" else 1), face=face, state=state, flip=flip, tint=tint, **{**a, **kw})
def BUSTO_B(p, cx, cy, s=1.0, pal="q_noche", hole=(-10, 236, 150, 92), seed=11, tones=None):
    """una persona hecha de sillares a la que le falta una piedra en el pecho: silueta de busto recortada sobre un muro. Centro de la cabeza en (cx,cy); hueco (x,y,w,h) local"""
    hx, hy, hw, hh = hole; d = "M-350 640 Q-350 250 -160 196 L-72 164 L-72 96 Q-138 40 -138 -66 Q-138 -210 0 -210 Q138 -210 138 -66 Q138 40 72 96 L72 164 L160 196 Q350 250 350 640Z"
    top = hy - 5*hh; rows = 10
    return (f'<g transform="translate({cx},{cy}) scale({s})"><clipPath id="{p}-bsc"><path d="{d}"/></clipPath><g clip-path="url(#{p}-bsc)">' + SILLARES(p, -380, top, 760, rows, hh, (120, 190), seed, pal, (hx, hw, rows - 6), "bs", 2, tones=tones) + HUECO(p, hx, hy, hw, hh, "#ffd98a", 1, 5) + f'</g><path d="{d}" fill="none" stroke="{QC[pal]["fi"]}" stroke-width="7" opacity=".8"/></g>')

def BRAZOD(s=1.0, flip=1, up=True, pen=False, ink="#7a0f14"):
    """antebrazo del diablo que entra desde la derecha hacia -x: manga oscura, puño blanco y mano larga. up: palma arriba (origen = centro de la palma, para posar algo encima); pen: sostiene una pluma"""
    k, k2, f, r = DB["n"]; h = "#5a2032"; h2 = "#7a3244"
    g = f'<g transform="scale({s*flip},{s})">' + (f'<g transform="translate(-60,-8) rotate(-38)">' + pluma("x", 0, 104, 1.25, 0).replace('class="x" ', '') + '</g>' if pen else "")
    g += f'<path d="M250 -58 L1300 -170 L1300 300 L262 84Z" fill="{k}"/><path d="M250 -58 L1300 -170" stroke="{r}" stroke-width="7" opacity=".8"/><path d="M262 84 L1300 300" stroke="{f}" stroke-width="12" opacity=".7"/><path d="M196 -46 L262 -64 Q286 10 272 92 L204 66Z" fill="#f0e8da"/><path d="M204 -40 Q222 10 212 62 M232 -50 Q250 10 240 76" stroke="#b8aca0" stroke-width="5" fill="none"/>'
    if up:
        g += f'<path d="M210 -34 Q120 -26 70 -14 Q-20 0 -84 0 Q-110 30 -70 46 Q30 70 214 56Z" fill="{h}"/><path d="M200 44 Q60 60 -60 40" stroke="#2a0c18" stroke-width="7" fill="none" opacity=".5"/>'
        for q, (x1, y1, x2, y2) in enumerate(((-150, 14, -206, -46), (-160, 32, -236, -10), (-140, 46, -214, 26))): g += f'<path d="M-70 {14 + q*12} Q{x1} {y1} {x2} {y2}" stroke="{h if q else h2}" stroke-width="{25 - q*2}" fill="none" stroke-linecap="round"/><path d="M{x2 + 8} {y2 + 5} L{x2 - 16} {y2 - 20} L{x2 - 9} {y2 + 10}Z" fill="#1c0a12"/>'
        g += f'<path d="M80 -14 Q30 -70 -14 -92" stroke="{h2}" stroke-width="25" fill="none" stroke-linecap="round"/><path d="M-6 -84 L-34 -116 L-22 -84Z" fill="#1c0a12"/>'
    else:
        g += f'<path d="M210 -34 Q110 -50 30 -40 Q-20 -30 -30 6 Q-20 46 60 56 Q140 64 214 56Z" fill="{h}"/>'
        for q, (x2, y2) in enumerate(((-150, 58), (-138, 88), (-108, 108), (-66, 116))): g += f'<path d="M{10 + q*14} {-22 + q*18} Q{-84 + q*22} {-26 + q*22} {x2} {y2}" stroke="{h2 if q == 0 else h}" stroke-width="25" fill="none" stroke-linecap="round"/><path d="M{x2 + 11} {y2 + 2} L{x2 - 13} {y2 + 26} L{x2 - 11} {y2 - 6}Z" fill="#1c0a12"/>'
    return g + '</g>'
def LUNAS6(p, y=640, r=44, n=6, x0=190, x1=890, cls="lm"):
    """los seis meses: seis lunas llenas en fila, cada una `.{p}-{cls}{k}` sobre su hueco apagado"""
    g = ""
    for k in range(n):
        x = x0 + (x1 - x0)*k/(n - 1); g += f'<circle cx="{x:.0f}" cy="{y}" r="{r}" fill="#0c1230" opacity=".5"/><circle cx="{x:.0f}" cy="{y}" r="{r}" fill="none" stroke="#cfd8ff" stroke-width="3" opacity=".45"/><g class="{p}-{cls}{k}">{glowc(p, round(x), y, r*2.3, "#fff0c0", .55, 30 + k, "lmg")}<circle cx="{x:.0f}" cy="{y}" r="{r}" fill="#f8f0d4"/><circle cx="{x - r*.3:.0f}" cy="{y - r*.2:.0f}" r="{r*.2:.0f}" fill="#cfc4a0" opacity=".6"/><circle cx="{x + r*.34:.0f}" cy="{y + r*.26:.0f}" r="{r*.27:.0f}" fill="#cfc4a0" opacity=".5"/></g>'
    return g
def TINTE(p, col, op=0, cls="tn"): return f'<rect class="{p}-{cls}" x="-60" y="-60" width="1200" height="2040" fill="{col}" opacity="{op}"/>'
def CHISPAS(p, x, y, n=16, seed=3, cls="ch", col="#ffd27a", r0=90, r1=260, up=1.0):
    """chispas radiales de un golpe: `.{p}-{cls}` (líneas ya colocadas; CHJS las lanza)"""
    r = R(seed); g = ""
    for k in range(n):
        a = r.uniform(-math.pi*.98, -math.pi*.02) if up else r.uniform(0, 6.28); L = r.uniform(r0, r1); g += f'<path class="{p}-{cls}" d="M{x + math.cos(a)*L*.4:.0f} {y + math.sin(a)*L*.4:.0f} L{x + math.cos(a)*L:.0f} {y + math.sin(a)*L:.0f}" stroke="{col}" stroke-width="{r.uniform(4, 8):.1f}" stroke-linecap="round" opacity="0" pathLength="1" stroke-dasharray=".35 2"/>'
    return g
def CHJS(p, t, cls="ch"): return FT(f".{p}-{cls}", {"strokeDashoffset": .3, "opacity": 1}, {"strokeDashoffset": -1.0, "opacity": .9, "duration": .34, "ease": "power2.out", "stagger": .005, "immediateRender": False}, round(t, 3)) + TO(f".{p}-{cls}", {"opacity": 0, "duration": .06}, round(t + .47, 3))
def SOLB(p, x, y, r=90, cls="so"):
    """sol naciente en un grupo sin transform `.{p}-{cls}` (muévelo con y): disco + halo ancho"""
    return f'<g class="{p}-{cls}">{glowc(p, x, y, r*5.2, "#ffd88a", .85, 44, "sog")}<circle cx="{x}" cy="{y}" r="{r}" fill="#fff4cf"/></g>'
