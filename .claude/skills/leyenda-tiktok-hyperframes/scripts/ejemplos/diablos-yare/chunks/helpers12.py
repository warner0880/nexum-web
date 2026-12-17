

# =========================================================== AYUDANTES · EP. 19 (Diablos Danzantes de Yare, no terror, FHD)
# Kit: máscara de diablo con cuernos, diablo danzante (person con máscara), diablos arrodillados/postrados/en fila, custodia con rayos,
# iglesia colonial de Yare, casas de pueblo, banderines, sacerdote, agua bendita, niño/padre/madre, cuna, manos, globo de patrimonio.
PAL["fiesta"] = dict(sky=("#4f9fdc", "#a6d4ee", "#fff1d4"), ground="#9a8a70", tint=None)          # mañana de Corpus Christi
PAL["tarde"] = dict(sky=("#3d68a6", "#e6a070", "#ffd488"), ground="#8a6a4a", tint="dusk")         # tarde dorada
RED, RED_DK, RED_LT = "#c8201a", "#7e1210", "#e8453a"
GOLD2, CREAM = "#f2c14e", "#fff3d6"
MASKS = [("#c8201a", "#7e1210", "#f2c14e"), ("#d8541a", "#8a2a0a", "#fff3d6"), ("#b3181e", "#6a0c12", "#7fd06a"), ("#e03a28", "#8a1810", "#f2c14e"), ("#a8201a", "#5a0e0c", "#ff9a3a")]

def _b2(b, c, t, k): return ((1 - k) ** 2 * b[0] + 2 * (1 - k) * k * c[0] + k * k * t[0], (1 - k) ** 2 * b[1] + 2 * (1 - k) * k * c[1] + k * k * t[1])

def cuerno(b, c, t, w0=44, col=GOLD2, bands=(CREAM, "#1a1410"), nb=3):
    """cuerno curvo y afilado (de b a t con control c), con bandas de color"""
    def poly(k0, k1, n=8):
        L, Rr = [], []
        for j in range(n + 1):
            k = k0 + (k1 - k0) * j / n
            x, y = _b2(b, c, t, k); x2, y2 = _b2(b, c, t, min(1, k + .01)); x1, y1 = _b2(b, c, t, max(0, k - .01))
            dx, dy = x2 - x1, y2 - y1; ln = math.hypot(dx, dy) or 1; nx, ny = -dy / ln, dx / ln; w = w0 * (1 - k) ** .9 / 2
            L.append((x + nx * w, y + ny * w)); Rr.append((x - nx * w, y - ny * w))
        return "M" + " L".join(f"{a:.1f} {q:.1f}" for a, q in L + Rr[::-1]) + "Z"
    o = f'<path d="{poly(0, 1, 14)}" fill="{col}"/>'
    for k in range(nb):
        k0 = .18 + k * .24; o += f'<path d="{poly(k0, k0 + .09, 3)}" fill="{bands[k % len(bands)]}"/>'
    return o + f'<path d="{poly(0, 1, 14)}" fill="none" stroke="#000" stroke-opacity=".3" stroke-width="3" stroke-linejoin="round"/>'

def _mask(col=RED, dk=RED_DK, acc=GOLD2, nh=6, back=False, teeth=True, eyes_col="#fff6dc"):
    """interior de la máscara de frente (cara ±150 × ±200 centrada en 0,0; cuernos hasta y≈-400)"""
    g = ""
    HN = [((95, -150), (235, -190), (215, -340), 50), ((55, -182), (125, -262), (110, -385), 40), ((24, -196), (46, -292), (34, -405), 30)]
    for k, (b, c, t, w0) in enumerate(HN[:max(1, nh // 2)]):
        for sx in (-1, 1):
            g += cuerno((sx * b[0], b[1]), (sx * c[0], c[1]), (sx * t[0], t[1]), w0, acc if k % 2 == 0 else CREAM, (CREAM, "#1a1410") if k % 2 == 0 else (acc, dk))
    if nh % 2 == 1: g += cuerno((0, -198), (0, -300), (0, -400), 34, acc, (CREAM, dk))
    face = "M-150 -40 C-150 -170 -84 -204 0 -204 C84 -204 150 -170 150 -40 C150 84 102 194 0 204 C-102 194 -150 84 -150 -40Z"
    if back:
        g += f'<path d="{face}" fill="{dk}"/><path d="M0 -204 L0 204" stroke="#000" stroke-opacity=".3" stroke-width="6"/><path d="M-140 -10 Q0 40 140 -10" stroke="{acc}" stroke-width="10" fill="none" stroke-dasharray="14 12"/>'
        g += f'<path d="M-100 -120 Q0 -160 100 -120" stroke="{acc}" stroke-width="8" fill="none"/><path d="M-60 90 Q0 130 60 90" stroke="{acc}" stroke-width="8" fill="none"/>'
        return g + f'<path d="{face}" fill="none" stroke="#000" stroke-opacity=".3" stroke-width="7"/>'
    g += f'<path d="{face}" fill="{col}"/><path d="M-150 -40 C-150 84 -102 194 0 204 C60 196 100 150 120 90 C70 150 -60 140 -120 40Z" fill="#000" opacity=".16"/>'
    g += "".join(f'<path d="M{-140 + k * 40} -128 L{-120 + k * 40} -98 L{-100 + k * 40} -128Z" fill="{acc if k % 2 == 0 else CREAM}"/>' for k in range(7))
    g += f'<path d="M-124 -134 Q0 -164 124 -134" stroke="#1a1410" stroke-width="9" fill="none"/>'
    for sx in (-1, 1):
        g += f'<path d="M{sx * 118} -78 Q{sx * 74} -120 {sx * 18} -72" stroke="#1a1410" stroke-width="22" fill="none" stroke-linecap="round"/>'
        g += (f'<ellipse cx="{sx * 62}" cy="-44" rx="54" ry="48" fill="#2a0608"/><circle cx="{sx * 62}" cy="-44" r="40" fill="{eyes_col}"/><circle cx="{sx * 62}" cy="-44" r="40" fill="none" stroke="{acc}" stroke-width="8"/>'
              f'<circle cx="{sx * 56}" cy="-40" r="19" fill="#1a1410"/><circle cx="{sx * 49}" cy="-48" r="6" fill="#fff"/>')
        g += f'<circle cx="{sx * 98}" cy="44" r="26" fill="{acc}"/><circle cx="{sx * 98}" cy="44" r="14" fill="{dk}"/><circle cx="{sx * 98}" cy="44" r="6" fill="{acc}"/>'
    g += f'<ellipse cx="0" cy="22" rx="34" ry="40" fill="{RED_LT if col == RED else col}"/><ellipse cx="-9" cy="8" rx="11" ry="14" fill="#fff" opacity=".2"/><ellipse cx="-13" cy="52" rx="7" ry="5" fill="#2a0608"/><ellipse cx="13" cy="52" rx="7" ry="5" fill="#2a0608"/>'
    g += '<path d="M-106 100 Q0 170 106 100 Q64 192 0 194 Q-64 192 -106 100Z" fill="#2a0608"/>'
    if teeth:
        for k in range(-4, 5):
            xx = k * 21; yt = 100 + 35 * (1 - (xx / 106) ** 2)
            g += f'<path d="M{xx - 10} {yt - 2:.0f} L{xx + 10} {yt - 2:.0f} L{xx} {yt + (34 if abs(k) % 2 == 0 else 26):.0f}Z" fill="#fff6e0"/>'
        g += '<ellipse cx="0" cy="178" rx="34" ry="12" fill="#e0455a"/>'
    return g + f'<path d="{face}" fill="none" stroke="{dk}" stroke-width="7"/>'

def mascara(i, x=0, y=0, s=1.0, mi=0, flip=1, nh=6, back=False, cls=None):
    """máscara de diablo grande (primer plano): centrada en (x,y); id {i}; mi = índice de la paleta MASKS"""
    c, dk, acc = MASKS[mi % len(MASKS)]; k = f' class="{cls}"' if cls else ""
    return f'<g id="{i}"{k} transform="translate({x},{y}) scale({s * flip},{s})">{_mask(c, dk, acc, nh, back)}</g>'

def _dz_bext(face="front", col=RED, dk=RED_DK, acc=GOLD2):
    g = ""
    if face == "back":
        g += f'<path d="M-54 -230 Q0 -250 54 -230 L78 -26 Q0 -6 -78 -26Z" fill="{dk}"/><path d="M-54 -230 Q0 -250 54 -230 L78 -26 Q0 -6 -78 -26Z" fill="none" stroke="#000" stroke-opacity=".25" stroke-width="3"/>'
        g += f'<path d="M-76 -40 l12 -16 l12 16 l12 -16 l12 16 l12 -16 l12 16 l12 -16 l12 16 l12 -16 l12 16 l12 -16 l12 16" stroke="{acc}" stroke-width="7" fill="none"/>'
        g += f'<path d="M-9 -196 h18 v34 h34 v18 h-34 v62 h-18 v-62 h-34 v-18 h34z" fill="{CREAM}" opacity=".92"/><circle cx="0" cy="-153" r="22" fill="none" stroke="{acc}" stroke-width="6"/>'
        return g
    g += f'<path d="M-52 -230 Q0 -252 52 -230 L44 -188 Q0 -166 -44 -188Z" fill="{dk}"/>' + "".join(f'<path d="M{-40 + k * 16} -192 l8 14 l8 -14z" fill="{acc}"/>' for k in range(6))
    g += f'<rect x="-42" y="-130" width="84" height="18" fill="{acc}"/><path d="M-30 -112 l-4 34 M-10 -112 l0 38 M10 -112 l0 38 M30 -112 l4 34" stroke="{acc}" stroke-width="5" stroke-linecap="round"/>'
    for cx, cy, sc in ((-16, -168, 1.0), (14, -150, .8)):
        g += f'<path transform="translate({cx},{cy}) scale({sc})" d="M-4 -16 h8 v10 h10 v8 h-10 v22 h-8 v-22 h-10 v-8 h10z" fill="{CREAM}" stroke="#2a0e0a" stroke-width="2"/>'
    g += f'<path d="M-26 -214 Q-40 -150 -6 -118 Q34 -150 28 -214" stroke="#f6e8c8" stroke-width="7" fill="none" stroke-dasharray="0 11" stroke-linecap="round"/><path d="M-6 -118 l0 -2" stroke="#f6e8c8" stroke-width="3"/>'
    g += f'<rect x="18" y="-196" width="18" height="26" fill="{CREAM}" stroke="{acc}" stroke-width="3"/><path d="M27 -190 v14 M21 -183 h12" stroke="{col}" stroke-width="3"/>'
    return g

def _mask_head(mi=0, back=False, sc=.4, dy=8, nh=6):
    c, dk, acc = MASKS[mi % len(MASKS)]
    return f'<g transform="translate(0,{dy}) scale({sc})">{_mask(c, dk, acc, nh, back)}</g>'

def danzante(i, p, x, y, s=1.0, face="front", state="calm", flip=1, tint=None, mi=0, nh=6, col=RED, **kw):
    """diablo danzante con rig de person ({i}-pos, -body, -head, -aL/-aR, -lL/-lR): traje rojo, capa con cruz, rosarios, escapularios y máscara con cuernos (mi = máscara de MASKS)"""
    dk = RED_DK if col == RED else "#5a0e0c"; acc = MASKS[mi % len(MASKS)][2]
    return person(i, p, x, y, s, "man", "back" if face == "back" else "front", state, hat=False, skin="#b3231a", hair=dk, shirt=col, pants=col, flip=flip, tint=tint,
                  bext=_dz_bext(face, col, dk, acc), hext=_mask_head(mi, face == "back", .4, 8, nh), **kw)

def _dz_mini(mi=0, col=RED, dk=RED_DK, kneel=False, arms="down", back=False, nh=4):
    """diablo de multitud (de frente, pies en 0,0; ≈ 330 de alto)"""
    c, mdk, acc = MASKS[mi % len(MASKS)]
    if kneel:
        g = (f'<ellipse cx="0" cy="3" rx="96" ry="12" fill="#000" opacity=".28"/><path d="M-50 -176 L50 -176 L112 -4 Q0 12 -112 -4Z" fill="{col}"/><path d="M20 -176 L50 -176 L112 -4 Q70 6 40 8Z" fill="#000" opacity=".16"/>'
             f'<path d="M-100 -22 l12 -14 l12 14 l12 -14 l12 14 l12 -14 l12 14 l12 -14 l12 14 l12 -14 l12 14 l12 -14 l12 14 l12 -14 l12 14" stroke="{acc}" stroke-width="6" fill="none"/>'
             f'<path d="M-50 -176 Q0 -192 50 -176 L44 -128 Q0 -112 -44 -128Z" fill="{dk}"/><path d="M-14 -166 Q0 -100 14 -166" stroke="#f6e8c8" stroke-width="6" fill="none" stroke-dasharray="0 10" stroke-linecap="round"/>'
             f'<path d="M-30 -140 Q-6 -118 0 -112 Q6 -118 30 -140" stroke="{col}" stroke-width="22" fill="none" stroke-linecap="round"/><circle cx="0" cy="-114" r="13" fill="#b3231a"/>'
             f'<g transform="translate(0,-212) rotate(10) scale(.38)">{_mask(c, mdk, acc, nh)}</g>')
        return g
    g = f'<ellipse cx="0" cy="3" rx="66" ry="11" fill="#000" opacity=".28"/><rect x="-24" y="-112" width="20" height="112" rx="9" fill="{col}"/><rect x="4" y="-112" width="20" height="112" rx="9" fill="{col}"/>'
    if arms == "up":
        for sx in (-1, 1): g += f'<path d="M{sx * 40} -214 Q{sx * 88} -250 {sx * 80} -316" stroke="{col}" stroke-width="26" fill="none" stroke-linecap="round"/><circle cx="{sx * 80}" cy="-326" r="15" fill="#b3231a"/>'
    else:
        for sx in (-1, 1): g += f'<path d="M{sx * 40} -214 Q{sx * 64} -160 {sx * 52} -112" stroke="{col}" stroke-width="26" fill="none" stroke-linecap="round"/><circle cx="{sx * 52}" cy="-104" r="13" fill="#b3231a"/>'
    if back: g += f'<path d="M-50 -224 Q0 -244 50 -224 L74 -20 Q0 -2 -74 -20Z" fill="{dk}"/><path d="M-8 -190 h16 v30 h30 v16 h-30 v54 h-16 v-54 h-30 v-16 h30z" fill="{CREAM}" opacity=".9"/>'
    else: g += f'<path d="M-42 -224 Q0 -240 42 -224 L50 -104 Q0 -90 -50 -104Z" fill="{col}"/><path d="M-50 -226 Q0 -246 50 -226 L42 -190 Q0 -170 -42 -190Z" fill="{dk}"/><path d="M-9 -186 h18 v28 h26 v14 h-26 v30 h-18 v-30 h-26 v-14 h26z" fill="{CREAM}" opacity=".92"/><rect x="-46" y="-120" width="92" height="14" fill="{acc}"/>'
    g += f'<g transform="translate(0,-274) scale(.36)">{_mask(c, mdk, acc, nh, back)}</g>'
    return g

def diablos_fila(p, y, n, seed=3, s=1.0, cls="dz", x0=20, x1=1060, var=.14, kneel=False, arms="up", back=False, jit=26, nh=4):
    """fila de diablos de multitud. Cada uno = <g transform><g class="{p}-{cls}">…</g></g> (anima el interior con DZJS); se dibujan de atrás hacia delante por y"""
    r = R(seed); o = ""
    for k in range(n):
        xx = x0 + (x1 - x0) * (k + r.uniform(.2, .8)) / n; sc_ = s * r.uniform(1 - var, 1 + var * .6); yy = y + r.randint(-jit, jit)
        o += f'<g transform="translate({xx:.0f},{yy}) scale({sc_:.2f})"><g class="{p}-{cls}">{_dz_mini(r.randint(0, 4), kneel=kneel, arms=arms if k % 3 else "down", back=back, nh=nh)}</g></g>'
    return o

def DZJS(p, d, cls="dz", amp=14, per=.34, t0=0.0):
    """baile de la fila: rebote y balanceo escalonados"""
    return (FT(f".{p}-{cls}", {"y": 0}, {"y": -amp, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / per)), "stagger": .05}, t0)
            + FT(f".{p}-{cls}", {"rotation": -3, "svgOrigin": "0 0"}, {"rotation": 3, "duration": per * 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / (per * 2))), "stagger": .07}, t0))

def arrodillado(i, p, x, y, s=1.0, flip=1, tint=None, shirt="#f1e9d6", pants="#3a4458", skin="#b07a55", hair="#1a1410", mask=None, bow=0, hands="pray", state="calm"):
    """persona arrodillada de frente (pies en 0,0; ≈ 330 de alto): manos juntas, cabeza ligeramente inclinada ({i}-head); mask=índice de MASKS → lleva la máscara de diablo (traje rojo)"""
    if mask is not None: shirt = RED; pants = RED; skin = "#b3231a"
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    g += f'<ellipse cx="0" cy="3" rx="92" ry="12" fill="#000" opacity=".28"/>'
    g += f'<path d="M-46 -150 L46 -150 L96 -10 Q0 8 -96 -10Z" fill="{pants}"/><path d="M18 -150 L46 -150 L96 -10 Q60 2 36 4Z" fill="#000" opacity=".14"/>'
    g += f'<ellipse cx="-62" cy="-30" rx="34" ry="30" fill="{pants}"/><ellipse cx="62" cy="-30" rx="34" ry="30" fill="{pants}"/><ellipse cx="-62" cy="-8" rx="30" ry="9" fill="#2a1a12"/><ellipse cx="62" cy="-8" rx="30" ry="9" fill="#2a1a12"/>'
    g += f'<g id="{i}-body"><path d="M-40 -270 Q0 -286 40 -270 L44 -144 Q0 -132 -44 -144Z" fill="{shirt}"/><path d="M14 -274 Q40 -270 40 -270 L44 -144 Q24 -140 14 -142Z" fill="#000" opacity=".12"/>'
    g += f'<path d="M-46 -266 Q-62 -220 -34 -176 L-20 -196 Q-36 -224 -30 -258Z M46 -266 Q62 -220 34 -176 L20 -196 Q36 -224 30 -258Z" fill="{shirt}"/><path d="M-34 -176 Q0 -150 34 -176 L26 -156 Q0 -134 -26 -156Z" fill="{shirt}"/>'
    g += f'<ellipse cx="0" cy="-168" rx="22" ry="17" fill="{skin}"/><path d="M-12 -172 l24 0 M-8 -164 l16 0" stroke="#000" stroke-opacity=".25" stroke-width="3"/></g>'
    if mask is not None:
        c, mdk, acc = MASKS[mask % len(MASKS)]
        g += (f'<path d="M-40 -270 Q0 -286 40 -270 L30 -230 Q0 -214 -30 -230Z" fill="{RED_DK}"/><path d="M-26 -150 L-40 -270" stroke="{acc}" stroke-width="3" opacity="0"/>'
              f'<rect x="-40" y="-176" width="80" height="14" fill="{acc}"/><path d="M-9 -262 h18 v26 h26 v14 h-26 v26 h-18 v-26 h-26 v-14 h26z" fill="{CREAM}" opacity=".9"/>')
    g += f'<g transform="translate(0,-300)"><g id="{i}-head"><g transform="rotate({bow})">'
    if mask is not None:
        c, mdk, acc = MASKS[mask % len(MASKS)]; g += f'<g transform="translate(0,-40) scale(.36)">{_mask(c, mdk, acc, 4)}</g>'
    else:
        g += (f'<rect x="-13" y="26" width="26" height="22" rx="7" fill="{skin}"/><ellipse cx="0" cy="0" rx="42" ry="46" fill="{skin}"/><ellipse cx="0" cy="0" rx="42" ry="46" fill="url(#{p}-skin)"/>'
              f'<path d="M-46 -6 Q-52 -62 0 -60 Q52 -62 46 -6 Q40 -32 0 -34 Q-40 -32 -46 -6Z" fill="{hair}"/>'
              f'<path d="M-28 6 Q-18 14 -8 6 M8 6 Q18 14 28 6" stroke="#1a1410" stroke-width="4.5" fill="none" stroke-linecap="round"/><path d="M-9 28 Q0 33 9 28" stroke="#6a2a22" stroke-width="3.4" fill="none" stroke-linecap="round"/>')
    g += '</g></g></g>'
    if hands == "pray": g += f'<path d="M-30 -178 Q-34 -150 -4 -142 L4 -142 Q34 -150 30 -178" fill="{shirt}"/><ellipse cx="0" cy="-150" rx="13" ry="22" fill="{skin}"/><path d="M0 -168 L0 -134" stroke="#000" stroke-opacity=".3" stroke-width="2.4"/>'
    return g + '</g></g>'

def prono(i, p, x, y, s=1.0, flip=1, tint=None, mi=0, col=RED):
    """diablo tendido boca abajo, de perfil (mira a la derecha con flip=1; ≈ 520 de largo): brazos estirados hacia delante, capa abierta, máscara contra el suelo"""
    c, mdk, acc = MASKS[mi % len(MASKS)]
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    g += '<ellipse cx="0" cy="4" rx="300" ry="14" fill="#000" opacity=".26"/>'
    g += f'<rect x="-260" y="-50" width="190" height="34" rx="16" fill="{col}"/><ellipse cx="-262" cy="-30" rx="26" ry="14" fill="#2a1a12"/>'
    g += f'<path d="M-90 -118 Q40 -150 130 -96 L130 -34 Q20 -18 -90 -34Z" fill="{col}"/><path d="M-60 -112 Q40 -140 120 -92 L120 -80 Q30 -118 -60 -98Z" fill="#fff" opacity=".1"/>'
    g += f'<path d="M-100 -124 Q-30 -170 40 -130 Q110 -160 140 -100 L120 -40 Q0 -24 -100 -40Z" fill="{RED_DK}"/><path d="M-96 -48 l14 -20 l14 20 l14 -20 l14 20 l14 -20 l14 20 l14 -20 l14 20 l14 -20 l14 20" stroke="{acc}" stroke-width="6" fill="none"/>'
    g += f'<path d="M-6 -150 h18 v-24 h20 v-16 h-20 v-24 h-18 v24 h-20 v16 h20z" fill="{CREAM}" opacity=".9" transform="translate(10,52)"/>'
    g += f'<rect x="130" y="-54" width="160" height="26" rx="13" fill="{col}"/><circle cx="296" cy="-38" r="17" fill="#b3231a"/><rect x="110" y="-84" width="150" height="24" rx="12" fill="{col}" opacity=".0"/>'
    g += f'<g transform="translate(150,-68) rotate(80) scale(.3)">{_mask(c, mdk, acc, 4)}</g></g></g>'
    return g

def cenit_diablos(p, cx, cy, n_cols=4, n_rows=3, dx=190, dy=250, seed=3, cls="cz", col=RED):
    """vista cenital de diablos postrados boca abajo (capas rojas abiertas, cuernos hacia el altar = arriba): rejilla centrada en (cx,cy)"""
    r = R(seed); o = ""
    for a in range(n_rows):
        for b in range(n_cols):
            x = cx + (b - (n_cols - 1) / 2) * dx + r.randint(-18, 18); y = cy + (a - (n_rows - 1) / 2) * dy + r.randint(-14, 14); c, mdk, acc = MASKS[r.randint(0, 4)]
            o += (f'<g transform="translate({x:.0f},{y:.0f}) rotate({r.randint(-8, 8)})"><g class="{p}-{cls}"><ellipse cx="0" cy="14" rx="70" ry="104" fill="#000" opacity=".22"/>'
                  f'<path d="M-30 -30 Q-96 20 -64 100 Q0 118 64 100 Q96 20 30 -30Z" fill="{RED_DK}"/><path d="M-30 -30 Q0 -44 30 -30 L22 96 Q0 104 -22 96Z" fill="{col}"/>'
                  f'<path d="M-6 -8 h12 v18 h18 v12 h-18 v40 h-12 v-40 h-18 v-12 h18z" fill="{CREAM}" opacity=".9"/><rect x="-14" y="96" width="10" height="34" rx="5" fill="{col}"/><rect x="4" y="96" width="10" height="34" rx="5" fill="{col}"/>'
                  f'<rect x="-38" y="-62" width="16" height="42" rx="8" fill="{col}"/><rect x="22" y="-62" width="16" height="42" rx="8" fill="{col}"/><circle cx="-30" cy="-68" r="9" fill="#b3231a"/><circle cx="30" cy="-68" r="9" fill="#b3231a"/>'
                  f'<ellipse cx="0" cy="-52" rx="30" ry="28" fill="{c}"/><path d="M-30 -62 Q-62 -96 -40 -128 Q-34 -92 -18 -74Z M30 -62 Q62 -96 40 -128 Q34 -92 18 -74Z" fill="{acc}" stroke="#000" stroke-opacity=".25" stroke-width="2"/></g></g>')
    return o
