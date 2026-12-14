#!/usr/bin/env python3
"""Genera el logo de «Susurros del Pueblo» (SVG vectorial, estilo plano de los videos).

Salida (en esta carpeta):
  icono.svg          ícono cuadrado 1024x1024 (foto de perfil: TikTok lo recorta en círculo)
  logo-texto.html    versión con nombre, usada solo para renderizar el PNG
Render a PNG: ver render.cjs
"""
import math
import pathlib
import random

HERE = pathlib.Path(__file__).parent

# Paleta tomada de videos/llorona/tools/art.py (noche) para que marca y videos combinen.
NIGHT = ("#050818", "#0e1a45", "#2b4488")
MOON = "#f6f1de"
LAMP = "#ffcf6e"
INK = "#060a1c"       # siluetas del pueblo
GROUND = "#05070f"
HILL_BACK = "#122056"
HILL_MID = "#0b1334"
WISP = "#dbe7ff"


def stars(p, seed=7):
    r = random.Random(seed)
    out = []
    cx = cy = 512
    placed = []
    while len(placed) < 46:
        x, y = r.uniform(70, 954), r.uniform(60, 600)
        if math.hypot(x - cx, y - cy) > 440:          # dentro del recorte circular
            continue
        if math.hypot(x - 668, y - 318) < 190:        # lejos de la luna
            continue
        if any(math.hypot(x - a, y - b) < 60 for a, b in placed):
            continue
        placed.append((x, y))
        rad = r.choice([1.6, 2.0, 2.4, 3.0])
        op = r.choice([.55, .7, .85])
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rad}" fill="{MOON}" opacity="{op}"/>')
    return "\n".join(out)


def lamp(x, y, rr=34):
    return f'<circle cx="{x}" cy="{y}" r="{rr}" fill="url(#{{p}}-lamp)"/>'


def house(x, yb, w, h, rh, lit=True, chimney=None, door=True):
    """Casita de pueblo: cuerpo + techo a dos aguas + ventana encendida."""
    o = []
    if chimney is not None:
        cxh = x + chimney
        o.append(f'<rect x="{cxh - 9}" y="{yb - h - rh + 6}" width="18" height="{rh * .8:.0f}" fill="{INK}"/>')
    o.append(f'<rect x="{x - w / 2}" y="{yb - h}" width="{w}" height="{h + 70}" fill="{INK}"/>')
    o.append(f'<polygon points="{x - w / 2 - 10},{yb - h + 2} {x},{yb - h - rh} {x + w / 2 + 10},{yb - h + 2}" fill="{INK}"/>')
    if lit:
        wx, wy = x - w * .18, yb - h * .62
        o.append(lamp(wx + 8, wy + 9, 30))
        o.append(f'<rect x="{wx}" y="{wy}" width="16" height="18" rx="2" fill="{LAMP}"/>')
    if door:
        o.append(f'<rect x="{x + w * .14}" y="{yb - h * .52}" width="15" height="{h * .52 + 6:.0f}" rx="2" fill="#03050c"/>')
    return "\n".join(o)


def church(x, yb):
    o = []
    # nave
    o.append(f'<rect x="{x - 8}" y="{yb - 64}" width="118" height="{64 + 70}" fill="{INK}"/>')
    o.append(f'<polygon points="{x - 14},{yb - 62} {x + 51},{yb - 112} {x + 116},{yb - 62}" fill="{INK}"/>')
    # torre
    o.append(f'<rect x="{x - 44}" y="{yb - 168}" width="46" height="{168 + 70}" fill="{INK}"/>')
    o.append(f'<polygon points="{x - 52},{yb - 166} {x - 21},{yb - 232} {x + 10},{yb - 166}" fill="{INK}"/>')
    # cruz
    o.append(f'<rect x="{x - 23}" y="{yb - 268}" width="4" height="38" fill="{INK}"/>')
    o.append(f'<rect x="{x - 33}" y="{yb - 256}" width="24" height="4" fill="{INK}"/>')
    # campanario encendido y puerta
    o.append(lamp(x - 21, yb - 134, 36))
    o.append(f'<path d="M{x - 31},{yb - 118} v-24 a10,10 0 0 1 20,0 v24 z" fill="{LAMP}"/>')
    o.append(lamp(x + 51, yb - 22, 38))
    o.append(f'<path d="M{x + 41},{yb} v-30 a10,10 0 0 1 20,0 v30 z" fill="{LAMP}"/>')
    o.append(f'<rect x="{x + 82}" y="{yb - 44}" width="14" height="16" rx="2" fill="{LAMP}" opacity=".9"/>')
    return "\n".join(o)


def cypress(x, yb, h, w=26):
    return (f'<path d="M{x},{yb - h} C{x + w},{yb - h * .55} {x + w * .8},{yb - 8} {x},{yb} '
            f'C{x - w * .8},{yb - 8} {x - w},{yb - h * .55} {x},{yb - h} Z" fill="{INK}"/>')


def _bez(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d
                 for a, b, c, d in zip(p0, p1, p2, p3))


def ribbon(segs, wmax, n=40):
    """Cinta de humo: sigue una cadena de curvas Bézier y se afina en las dos puntas
    (ancho = wmax * sin(pi*s)^.7), así parece un susurro y no un cable."""
    pts = []
    for seg in segs:
        pts += [_bez(*seg, i / n) for i in range(n)]
    pts.append(segs[-1][3])
    N = len(pts)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, N - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        w = wmax * max(math.sin(math.pi * i / (N - 1)), 0) ** .7 / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    poly = left + right[::-1]
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in poly) + " Z"


# Humo principal (sale de la chimenea de la casa izquierda) en forma de «S» de Susurros,
# y un hilito más corto que sale de la casa derecha.
WISP_MAIN = [((331, 808), (255, 722), (440, 664), (405, 568)),
             ((405, 568), (372, 480), (214, 472), (262, 368)),
             ((262, 368), (300, 294), (420, 298), (452, 214))]
WISP_SIDE = [((792, 792), (760, 742), (842, 714), (814, 652)),
             ((814, 652), (792, 602), (852, 580), (838, 522))]


def icon_body(p):
    """Contenido del ícono en un lienzo de 1024x1024 (sin <svg> envolvente)."""
    def smoke(segs, w, op):
        return "\n".join(
            f'<path d="{ribbon(segs, w * k)}" fill="url(#{p}-wf)" opacity="{o * op:.2f}"/>'
            for k, o in ((3.6, .16), (1.9, .32), (1.0, 1.0)))
    parts = [
        f'''<defs>
  <linearGradient id="{p}-sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{NIGHT[0]}"/><stop offset=".52" stop-color="{NIGHT[1]}"/><stop offset=".9" stop-color="{NIGHT[2]}"/>
  </linearGradient>
  <radialGradient id="{p}-mglow"><stop offset="0" stop-color="{MOON}" stop-opacity=".55"/><stop offset=".45" stop-color="#bcd0ff" stop-opacity=".16"/><stop offset="1" stop-color="#bcd0ff" stop-opacity="0"/></radialGradient>
  <radialGradient id="{p}-lamp"><stop offset="0" stop-color="#ffd27a" stop-opacity=".75"/><stop offset=".5" stop-color="#ffb347" stop-opacity=".22"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>
  <linearGradient id="{p}-wf" x1="0" y1="1" x2="0" y2="0">
    <stop offset="0" stop-color="{WISP}" stop-opacity=".25"/><stop offset=".3" stop-color="{WISP}" stop-opacity=".7"/><stop offset="1" stop-color="{WISP}" stop-opacity="1"/>
  </linearGradient>
</defs>''',
        f'<rect width="1024" height="1024" fill="url(#{p}-sky)"/>',
        stars(p),
        # luna
        f'<circle cx="668" cy="318" r="330" fill="url(#{p}-mglow)"/>',
        f'<circle cx="668" cy="318" r="118" fill="{MOON}"/>',
        '<circle cx="636" cy="292" r="26" fill="#e2dabb" opacity=".7"/>',
        '<circle cx="700" cy="356" r="19" fill="#e2dabb" opacity=".7"/>',
        '<circle cx="684" cy="270" r="11" fill="#e2dabb" opacity=".6"/>',
        '<circle cx="628" cy="362" r="12" fill="#e2dabb" opacity=".55"/>',
        # colinas + pueblo, agrandados 12 % para que llenen el círculo
        '<g transform="matrix(1.12 0 0 1.12 -61.4 -12)">',
        f'<path d="M-60 720 C170 650 340 706 520 664 C700 622 860 690 1090 640 V1100 H-60 Z" fill="{HILL_BACK}"/>',
        f'<path d="M-60 792 C200 742 380 790 560 754 C760 714 900 776 1090 738 V1100 H-60 Z" fill="{HILL_MID}"/>',
        '</g>',
        # humo / susurro en S (tres capas = suave) + puntitos de aliento
        smoke(WISP_MAIN, 15, 1.0),
        smoke(WISP_SIDE, 9, .75),
        f'<circle cx="482" cy="184" r="9" fill="{WISP}" opacity=".9"/>',
        f'<circle cx="512" cy="156" r="6" fill="{WISP}" opacity=".65"/>',
        f'<circle cx="536" cy="134" r="4" fill="{WISP}" opacity=".45"/>',
        '<g transform="matrix(1.12 0 0 1.12 -61.4 -12)">',
        cypress(150, 800, 150),
        cypress(912, 790, 130),
        house(246, 796, 78, 54, 34, chimney=None),
        house(372, 812, 84, 58, 36, chimney=-22),
        church(520, 790),
        house(738, 796, 90, 60, 38, chimney=24),
        house(834, 806, 62, 46, 30, lit=False, door=False),
        '</g>',
        # suelo
        f'<path d="M0 940 C250 908 520 942 1024 914 V1024 H0 Z" fill="{GROUND}"/>',
    ]
    return "\n".join(x.replace("{p}", p) for x in parts)


def icon_svg(size=1024):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="{size}" height="{size}">\n'
            + icon_body("sp") + "\n</svg>\n")


def logo_texto_html(font_path):
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family:"Oswald"; src:url("file://{font_path}") format("woff2"); font-weight:200 700; }}
html,body {{ margin:0; background:#050818; }}
#c {{ position:relative; width:1080px; height:1080px; overflow:hidden;
  background:radial-gradient(circle at 50% 36%, #1b2c66 0%, #0b1536 52%, #050818 100%); }}
#ic {{ position:absolute; left:290px; top:145px; width:500px; height:500px; border-radius:50%; overflow:hidden;
  box-shadow:0 0 0 6px #ffcf6e, 0 0 0 16px #050818, 0 0 0 20px rgba(255,207,110,.45), 0 24px 90px rgba(0,0,0,.65); }}
#ic svg {{ width:500px; height:500px; display:block; }}
.t {{ position:absolute; left:0; right:0; text-align:center; font-family:"Oswald",sans-serif; color:#f6f1de; text-transform:uppercase; }}
#t1 {{ top:715px; font-weight:600; font-size:150px; letter-spacing:.07em; line-height:1; text-shadow:0 0 40px rgba(160,190,255,.55), 0 6px 24px rgba(0,0,0,.8); }}
#t2 {{ top:898px; font-weight:400; font-size:62px; letter-spacing:.62em; padding-left:.62em; line-height:1; color:#ffcf6e; }}
#rule {{ position:absolute; left:50%; top:881px; width:150px; margin-left:-75px; height:3px; background:#ffcf6e; opacity:.7; border-radius:2px; }}
</style></head><body><div id="c">
<div id="ic"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">{icon_body("lt")}</svg></div>
<div class="t" id="t1">Susurros</div><div id="rule"></div><div class="t" id="t2">del pueblo</div>
</div></body></html>'''


if __name__ == "__main__":
    (HERE / "icono.svg").write_text(icon_svg(), encoding="utf-8")
    font = pathlib.Path.home() / ".cache/hyperframes/fonts/oswald/6ed3bc441171.woff2"
    (HERE / "logo-texto.html").write_text(logo_texto_html(font), encoding="utf-8")
    print("ok: icono.svg, logo-texto.html")
