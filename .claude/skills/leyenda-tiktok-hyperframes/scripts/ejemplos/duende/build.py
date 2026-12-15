#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'El Duende' (9:16, episodio 10: ~98 s, con minihistoria).  Uso: python3 tools/build.py [--audio] [--force]"""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
from art import *

V = json.load(open("tools/voice.json", encoding="utf-8"))
LINES = [v["text"] for v in V]; D = [v["dur"] for v in V]
WORDS = json.load(open("tools/words.json", encoding="utf-8")) if os.path.exists("tools/words.json") else None
GAP = {}      # silencio extra tras la línea (solo respaldo Piper; con ElevenLabs los tiempos vienen de la narración)
starts, t = [], 0.5
for i, d in enumerate(D):
    starts.append(round(t, 3)); t += d + 0.42 + GAP.get(i, 0)
EL = json.load(open("tools/el.json")) if os.path.exists("tools/el.json") else None   # narración continua importada (el_import.py)
if EL: starts = EL["starts"]
END = round(starts[-1] + D[-1] + 4.8, 2)
def at(l, f=0.0): return starts[l] + D[l] * f


# ------------------------------------------------------------ escenas: (id, línea, fracción)
def W(l, k): return round(WORDS[l][k][1] / D[l], 4)          # fracción de la línea l donde arranca la palabra k
def F(l, k, off=0.0): return round((WORDS[l][k][1] + off) / D[l], 4)   # ... con un desfase en segundos
def AFT(l, off): return round(1 + off / D[l], 4)                 # fracción de la línea l que cae 'off' s después de que termina
def wk(l, w): return next(k for k, x in enumerate(LINES[l].split()) if x.lower().strip('.,…¿?:;').startswith(w))   # índice de la palabra que empieza por w (primera coincidencia)
SCENE_DEF = [("s01",0,0),("s02",0,W(0,9)),
             ("s03",1,0),("s04",1,W(1,7)),
             ("s05",2,W(2,4)),("s06",2,W(2,13)),("s07",2,W(2,19)),
             ("s08",3,0),("s09",3,W(3,7)),
             ("s10",4,0),("s11",4,W(4,5)),
             ("s12",5,0),("s13",5,W(5,10)),("s14",5,W(5,17)),
             ("s15",6,0),("s16",6,W(6,8)),("s17",6,W(6,12)),
             ("s18",7,0),("s19",7,W(7,6)),
             ("s20",8,0),("s21",8,W(8,5)),
             ("s22",9,0),("s23",9,W(9,4)),("s24",9,W(9,8)),
             ("s25",10,0),("s26",10,W(10,7)),
             ("s27",11,0),("s28",11,W(11,4)),("s29",11,W(11,7)),
             ("s30",12,0),("s31",12,W(12,7)),("s32",12,W(12,11)),
             ("s33",13,0),("s34",13,W(13,6)),
             ("s35",14,0),("s36",14,W(14,7)),("s37",14,W(14,12)),
             ("s38",15,0),("s39",15,W(15,6)),
             ("s40",16,0),("s41",16,W(16,8)),
             ("s42",17,0)]
ST, DUR = {}, {}
for k, (sid, l, f) in enumerate(SCENE_DEF):
    ST[sid] = 0.0 if k == 0 else round(at(l, f) - 0.3, 3)
for k, (sid, l, f) in enumerate(SCENE_DEF):
    nxt = ST[SCENE_DEF[k+1][0]] if k + 1 < len(SCENE_DEF) else END
    DUR[sid] = round(nxt - ST[sid] + (0.45 if k + 1 < len(SCENE_DEF) else 0), 3)
def lt(sid, l, f=0.0): return round(at(l, f) - ST[sid], 3)

# ------------------------------------------------------------ helpers JS (GSAP) sin llaves
def J(o): return json.dumps(o)
def FT(sel, a, b, pos): return f"tl.fromTo({J(sel)},{J(a)},{J(b)},{pos:.3f});\n"
def TO(sel, b, pos): return f"tl.to({J(sel)},{J(b)},{pos:.3f});\n"
def SET(sel, b, pos): return f"tl.set({J(sel)},{J(b)},{pos:.3f});\n"
def CAM(sid, z0=1.0, z1=1.1, x0=0, x1=0, y0=0, y1=0, ease="none", t0=0, t1=None):
    t1 = DUR[sid] if t1 is None else t1
    return FT(f"#{sid}-cam", {"scale": z0, "x": x0, "y": y0}, {"scale": z1, "x": x1, "y": y1, "duration": t1 - t0, "ease": ease}, t0)
def PAR(p, cls, x0, x1, d=None, y0=0, y1=0): return FT(f".{p}-{cls}", {"x": x0, "y": y0}, {"x": x1, "y": y1, "duration": d or DUR[p], "ease": "none"}, 0)
def FOG(p, amp=160): return FT(f".{p}-fogb", {"x": -amp/2}, {"x": amp/2, "duration": DUR[p], "ease": "none"}, 0)
def SHIM(p): return FT(f".{p}-refl", {"x": -9}, {"x": 9, "duration": DUR[p], "ease": "sine.inOut"}, 0) + FT(f".{p}-waves", {"x": -30}, {"x": 30, "duration": DUR[p], "ease": "sine.inOut"}, 0)
def SWAY(sel, deg, dur, origin, pos=0, ease="sine.inOut"): return FT(sel, {"rotation": -deg, "svgOrigin": origin}, {"rotation": deg, "duration": dur, "ease": ease}, pos)
def REEDS(p, deg=1.6): return SWAY(f".{p}-reed", deg, DUR[p], "540 1920") + ""
def CLOUDS(p, amp=140): return FT(f".{p}-cl", {"x": -amp/2}, {"x": amp/2, "duration": DUR[p], "ease": "none"}, 0)
def FIRE(p, n=12, d=None, amp=40):
    d = d or DUR[p]; js = ""
    for k in range(n):
        js += FT(f".{p}-ff:nth-child({k+1})", {"x": -amp*((k*7)%5-2)/2, "y": 0, "opacity": .2}, {"x": amp*((k*3)%5-2)/2, "y": -30 - (k % 4)*14, "opacity": 1, "duration": 1.6 + (k % 3)*.5, "ease": "sine.inOut", "repeat": int(d/(1.6+(k%3)*.5)), "yoyo": True}, round((k*.37) % 1.5, 2))
    return js
def BLINK(i, times, ox=0, oy=-2):
    return "".join(FT(f"#{i}-eyes", {"scaleY": 1, "svgOrigin": f"{ox} {oy}"}, {"scaleY": .08, "duration": .07, "yoyo": True, "repeat": 1, "ease": "none", "immediateRender": False}, round(t, 3)) for t in times)
def IDLE(i, d, deg=1.6, per=3.2): return FT(f"#{i}-head", {"rotation": -deg, "svgOrigin": "0 40"}, {"rotation": deg, "duration": per, "ease": "sine.inOut", "repeat": max(1, int(d/per)), "yoyo": True}, 0)
def WALK(i, x0, x1, t0, t1, per=.62, amp=26, arms=("aL", "aR"), bob=7, y=None, flipdir=1):
    n = max(1, int((t1 - t0) / (per / 2)))
    js = FT(f"#{i}-pos", {"x": x0}, {"x": x1, "duration": t1 - t0, "ease": "none"}, t0)
    js += FT(f"#{i}-lL", {"rotation": -amp, "svgOrigin": "0 0"}, {"rotation": amp, "duration": per/2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, t0)
    js += FT(f"#{i}-lR", {"rotation": amp, "svgOrigin": "0 0"}, {"rotation": -amp, "duration": per/2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, t0)
    for a, s in (("aL", 1), ("aR", -1)):
        if a in arms: js += FT(f"#{i}-{a}", {"rotation": s*amp*.8, "svgOrigin": "0 0"}, {"rotation": -s*amp*.8, "duration": per/2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, t0)
    js += FT(f"#{i}-body", {"y": 0}, {"y": -bob, "duration": per/4, "ease": "sine.inOut", "repeat": n*2, "yoyo": True}, t0)
    return js
def RINGS_SVG(p, cx, cy, n, color="#dce8ff", cls="ring", w=4):
    return "".join(f'<circle class="{p}-{cls}" cx="{cx}" cy="{cy}" r="50" fill="none" stroke="{color}" stroke-width="{w}" vector-effect="non-scaling-stroke" opacity="0"/>' for _ in range(n))
def RINGS_JS(p, cx, cy, t0, n, gap=.7, dur=2.6, sc=6, op=.6, cls="ring", sy=None):
    sy = sy or sc
    return (FT(f".{p}-{cls}", {"scaleX": .2, "scaleY": .2*(sy/sc), "opacity": 0, "svgOrigin": f"{cx} {cy}"}, {"scaleX": sc, "scaleY": sy, "opacity": op, "duration": dur, "stagger": gap, "ease": "power1.out", "immediateRender": False}, t0)
          + FT(f".{p}-{cls}", {"opacity": op}, {"opacity": 0, "duration": dur*.4, "stagger": gap, "ease": "power1.in", "immediateRender": False}, t0 + dur*.6))

# ------------------------------------------------------------ fauna y cielo (JS)
def FLOCK(p, t0, dur, n, cls="flock", x0=-340, x1=1500, bob=36, flap=.2):
    js = FT(f"#{p}-{cls}", {"x": x0}, {"x": x1, "duration": dur, "ease": "none"}, t0)
    js += FT(f"#{p}-{cls}", {"y": 0}, {"y": -bob, "duration": dur / 2, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, t0)
    for k in range(n):
        for w, org in (("l", "100% 100%"), ("r", "0% 100%")):
            js += FT(f"#{p}-{cls}-w{w}{k}", {"scaleY": 1, "transformOrigin": org}, {"scaleY": -.55, "duration": flap + (k % 3) * .02, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(dur / flap))}, t0 + k * .03)
    return js
def COW(i, d, ph=0.0):
    return (FT(f"#{i}-head", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 24, "duration": 2.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 2.2))}, ph)
            + FT(f"#{i}-tail", {"rotation": -9, "svgOrigin": "0 0"}, {"rotation": 11, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9))}, ph))
def DOG(i, d, wag=.16, amp=24, ph=0.0):
    return (FT(f"#{i}-tail", {"rotation": -amp, "svgOrigin": "0 0"}, {"rotation": amp, "duration": wag, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / wag))}, ph)
            + FT(f"#{i}-head", {"rotation": -5, "svgOrigin": "0 0"}, {"rotation": 6, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.4))}, ph))
def DOGRUN(i, x0, x1, t0, t1, per=.34):
    n = max(1, int((t1 - t0) / (per / 2)))
    js = FT(f"#{i}-pos", {"x": x0}, {"x": x1, "duration": t1 - t0, "ease": "none"}, t0)
    js += FT(f"#{i}-lf", {"rotation": -32, "svgOrigin": "0 0"}, {"rotation": 32, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0)
    js += FT(f"#{i}-lb", {"rotation": 32, "svgOrigin": "0 0"}, {"rotation": -32, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0)
    js += FT(f"#{i}-body", {"y": 0}, {"y": -9, "duration": per / 4, "ease": "sine.inOut", "yoyo": True, "repeat": n * 2}, t0)
    js += FT(f"#{i}-tail", {"rotation": -16, "svgOrigin": "0 0"}, {"rotation": 16, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0)
    return js
def HEN(i, d, ph=0.0):
    return FT(f"#{i}-head", {"rotation": -6, "svgOrigin": "0 0"}, {"rotation": 46, "duration": .17, "ease": "power1.in", "yoyo": True, "repeat": max(1, int(d / 1.25)) * 2 - 1, "repeatDelay": .55 + (ph % .4)}, ph)
def OWL(p, d):
    js = FT(f"#{p}-owlh", {"rotation": -15, "svgOrigin": "0 0"}, {"rotation": 15, "duration": 2.6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 2.6))}, 0)
    js += "".join(FT(f"#{p}-owle", {"scaleY": 1, "svgOrigin": "0 -2"}, {"scaleY": .08, "duration": .09, "yoyo": True, "repeat": 1, "immediateRender": False}, round(1.1 + k * 2.3, 2)) for k in range(max(1, int(d / 2.3))))
    return js
def FISH(p, x, y, t0, dx=170, h=140):
    return (FT(f"#{p}-fish", {"x": x, "y": y, "opacity": 0, "rotation": -55}, {"x": x + dx / 2, "y": y - h, "opacity": 1, "rotation": -8, "duration": .5, "ease": "power2.out"}, t0)
            + TO(f"#{p}-fish", {"x": x + dx, "y": y, "rotation": 58, "duration": .5, "ease": "power2.in"}, t0 + .5) + TO(f"#{p}-fish", {"opacity": 0, "duration": .06}, t0 + 1.0))
def SHOOT(p, t0):
    return FT(f"#{p}-shoot", {"x": 0, "y": 0, "opacity": 0}, {"x": 520, "y": 235, "opacity": 1, "duration": .3, "ease": "power1.in"}, t0) + TO(f"#{p}-shoot", {"x": 980, "y": 445, "opacity": 0, "duration": .5, "ease": "none"}, t0 + .3)
def EGRET(p, d):
    return FT(f"#{p}-egn", {"rotation": -5, "svgOrigin": "0 0"}, {"rotation": 6, "duration": 3.4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 3.4))}, 0)
def LAUNDRY(p, d):
    return FT(f".{p}-cloth > g", {"rotation": -7, "svgOrigin": "0 0"}, {"rotation": 7, "duration": 1.7, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.7)), "stagger": .25}, 0)

# ------------------------------------------------------------ envoltorio de escena
DECOR = {}     # sid -> dict(bats=n)  (lo rellena BG_NIGHT)
def decor_js(sid):
    c = DECOR.get(sid)
    if not c: return ""
    d = DUR[sid]; js = FT(f".{sid}-wisp", {"x": -70}, {"x": 70, "duration": d, "ease": "none"}, 0) if c.get("wisp", True) else ""
    if c.get("owl"): js += OWL(sid, d)
    if c.get("shoot") is not None: js += SHOOT(sid, c["shoot"])
    js += SWAY(f".{sid}-canopy-l", 1.0, d, "-30 -30") + SWAY(f".{sid}-canopy-r", 1.0, d, "1110 -30", 0.0)
    js += SWAY(f".{sid}-fgrass-l", 2.2, d * .8, "130 1930") + SWAY(f".{sid}-fgrass-r", 2.2, d * .9, "950 1930")
    for k in range(c.get("bats", 0)):
        t0 = 0.3 + k * d * 0.17; dd = max(2.4, d * 0.78)
        js += FT(f"#{sid}-bat{k}", {"x": 0}, {"x": 1420 + k * 40, "duration": dd, "ease": "none"}, t0)
        js += FT(f"#{sid}-bat{k} .{sid}-batin", {"y": 0}, {"y": -46 - 14 * k, "duration": dd / 2, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, t0)
        for w, org in (("L", "100% 100%"), ("R", "0% 100%")):
            js += FT(f"#{sid}-bw{w}{k}", {"scaleY": 1, "transformOrigin": org}, {"scaleY": .28, "duration": .17, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(dd / .17))}, t0)
    return js

def wrap(sid, svg, js, html="", css="", fade=True, fade_dur=0.35):
    if sid in DECOR:
        svg += fgrass(sid, "l", 5) + fgrass(sid, "r", 6); js += decor_js(sid)
    fi = "" if (sid == "s01" or not fade) else FT(f"#{sid}-cam", {"opacity": 0}, {"opacity": 1, "duration": fade_dur, "ease": "power1.out"}, 0)
    return f'''<template>
  <style>
    #root {{ position:absolute; inset:0; overflow:hidden; background:transparent; }}
    #{sid}-cam {{ position:absolute; left:0; top:0; width:1080px; height:1920px; transform-origin:50% 62%; }}
    #{sid}-cam svg {{ display:block; overflow:visible; }}
    {css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920">
    <div id="{sid}-cam"><svg viewBox="0 0 1080 1920" width="1080" height="1920" xmlns="http://www.w3.org/2000/svg">{svg}</svg></div>
    {html}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {fi}{js}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
'''

def BG_NIGHT(p, moon_xy=(790, 760, 105), horizon=1180, mx=None, seed=3, pal="night", rv=("#050c1e", "#12274a"), frame=True, nbats=0, owl_xy=None, shoot_t=None, shoot_xy=(120, 110)):
    s = defs(p, pal) + sky(p) + stars(p, seed, 80, 900)
    if moon_xy: s += moon(p, *moon_xy)
    if frame: s += wisps(p, seed + 9, [300, 470, 700, 880], "#7d93cf", .13)
    if frame and shoot_t is not None: s += shoot(p, *shoot_xy)
    s += f'<g class="{p}-far">' + mountains(p, horizon - 30, [("#0c1433", 270, "#2a3a7a"), ("#101b3d", 190, "#34478a")]) + '</g>'
    s += hills(p, horizon, "#0b1330", seed + 2, 60)
    if mx is not None or rv: s += river(p, horizon, rv[0], rv[1], mx if mx else (moon_xy[0] if moon_xy else None), 170)
    if frame:
        s += bats(p, nbats, seed + 40) + canopy(p, "l", seed + 7) + canopy(p, "r", seed + 8, reach=360, drop=270)
        if owl_xy: s += owl(p, *owl_xy)
        DECOR[p] = {"bats": nbats, "owl": bool(owl_xy), "shoot": shoot_t}
    return s


# =========================================================== AYUDANTES · EP. 9
def wt(l, k): return round(starts[l] + WORDS[l][k][1], 3)                 # instante absoluto de la palabra k de la línea l
def lw(sid, l, k): return round(wt(l, k) - ST[sid], 3)                    # ... relativo al inicio de la escena

def TITLE_CSS(sel, top, size=140, color="#f6f1de"):
    return (f'{sel} {{ position:absolute; left:0; right:0; top:{top}px; text-align:center; font-family:"Oswald",sans-serif; font-weight:700; line-height:1.02; '
            f'letter-spacing:.05em; color:{color}; font-size:{size}px; text-shadow:0 6px 30px rgba(0,0,0,.85), 0 0 26px rgba(255,207,110,.32); }} {sel} span {{ display:block; }}')

def FLOATUP(sel, t0, dy=-380, dx=0, dur=2.2, stagger=.3, rot=12, sc=(.6, 1.15)):
    return (FT(sel, {"y": 0, "x": 0, "opacity": 0, "scale": sc[0], "rotation": -rot}, {"y": dy, "x": dx, "opacity": 1, "scale": sc[1], "rotation": rot, "duration": dur, "stagger": stagger, "ease": "sine.out", "immediateRender": False}, t0)
            + FT(sel, {"opacity": 1}, {"opacity": 0, "duration": dur * .35, "stagger": stagger, "ease": "power1.in", "immediateRender": False}, t0 + dur * .65))


def STEP(i, t0, t1, per=.62, amp=24, arms=("aL", "aR"), bob=7):
    """ciclo de caminar SIN desplazamiento (el desplazamiento se anima aparte)"""
    n = max(1, int((t1 - t0) / (per / 2)))
    js = FT(f"#{i}-lL", {"rotation": -amp, "svgOrigin": "0 0"}, {"rotation": amp, "duration": per/2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, t0)
    js += FT(f"#{i}-lR", {"rotation": amp, "svgOrigin": "0 0"}, {"rotation": -amp, "duration": per/2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, t0)
    for a, s_ in (("aL", 1), ("aR", -1)):
        if a in arms: js += FT(f"#{i}-{a}", {"rotation": s_*amp*.8, "svgOrigin": "0 0"}, {"rotation": -s_*amp*.8, "duration": per/2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, t0)
    js += FT(f"#{i}-body", {"y": 0}, {"y": -bob, "duration": per/4, "ease": "sine.inOut", "repeat": n*2, "yoyo": True}, t0)
    return js

def GLOW(i, d, lo=.75, per=.3):
    return FT(f"#{i}-eyes", {"opacity": lo}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / per)}, 0)

ICON = open(os.path.join(ROOT, "assets", "brand", "icono.svg"), encoding="utf-8").read() if os.path.exists("assets/brand/icono.svg") else ""
ICON_INNER = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", ICON, flags=re.S)
def BADGE(p, cx, cy, sc, bid=None):
    bid = bid or f"{p}-badge"
    return (f'<clipPath id="{p}-circ"><circle cx="512" cy="512" r="512"/></clipPath><g transform="translate({cx - 512*sc:.1f},{cy - 512*sc:.1f}) scale({sc})"><g id="{bid}">'
            f'<circle cx="512" cy="512" r="540" fill="#ffd9a0" opacity=".16" filter="url(#{p}-glow)"/><g clip-path="url(#{p}-circ)">{ICON_INNER}</g>'
            f'<circle cx="512" cy="512" r="508" fill="none" stroke="#f6f1de" stroke-opacity=".7" stroke-width="10"/></g></g>')

def VEIL(col="#ff8a30", op=.14): return f'<rect width="1080" height="1920" fill="{col}" opacity="{op}"/>'

def ZOOMFIG(p, fig, x, y): return f'<g transform="translate({x},{y})"><g id="{p}-sc">{fig}</g></g>'

AMBER = dict(pal="amber")

# ---------------------------------------------------------------- helpers propios del Sombrerón





def farol_poste(p, x, y, s=1.0, lit=True):
    o = f'<g transform="translate({x},{y}) scale({s})"><rect x="-6" y="-300" width="12" height="300" fill="#10151f"/><rect x="-26" y="-318" width="52" height="14" rx="3" fill="#10151f"/>'
    if lit: o += f'<circle cx="0" cy="-330" r="170" fill="url(#{p}-lamp)"/><rect x="-14" y="-346" width="28" height="30" rx="5" fill="#ffd77a"/><path d="M-18 -346 L0 -366 L18 -346Z" fill="#10151f"/>'
    else: o += '<rect x="-14" y="-346" width="28" height="30" rx="5" fill="#2a3042"/><path d="M-18 -346 L0 -366 L18 -346Z" fill="#10151f"/>'
    return o + '</g>'


def RAYOS(p, specs, flash_col="#d4e8ff", flash_op=.5):
    """rayos con destello de pantalla. specs = [(t, x0, y0, x1, y1, seed)] (t relativo a la escena) -> (svg, js). Pon el svg al final para que el destello cubra el arte"""
    svg = f'<rect id="{p}-fl" width="1080" height="1920" fill="{flash_col}" opacity="0"/>'; js = ""
    for k, (t, x0, y0, x1, y1, sd) in enumerate(specs):
        svg += rayo(p, k, x0, y0, x1, y1, sd)
        js += FT(f"#{p}-ry{k}", {"opacity": 0}, {"opacity": 1, "duration": .05, "ease": "none"}, round(t, 3)) + TO(f"#{p}-ry{k}", {"opacity": .3, "duration": .06}, round(t + .07, 3))
        js += TO(f"#{p}-ry{k}", {"opacity": 1, "duration": .04}, round(t + .14, 3)) + TO(f"#{p}-ry{k}", {"opacity": 0, "duration": .4, "ease": "power2.out"}, round(t + .2, 3))
        js += TO(f"#{p}-fl", {"opacity": flash_op, "duration": .05}, round(t, 3)) + TO(f"#{p}-fl", {"opacity": flash_op * .3, "duration": .07}, round(t + .07, 3)) + TO(f"#{p}-fl", {"opacity": flash_op * .8, "duration": .04}, round(t + .14, 3)) + TO(f"#{p}-fl", {"opacity": 0, "duration": .55, "ease": "power2.out"}, round(t + .2, 3))
    return svg, js

def SHAKE(p, t, amp=14, n=6, dur=.05, sel=None):
    """temblor de cámara (golpe, trueno)"""
    js = ""
    for k in range(n):
        a = amp * (1 - k / n) * (1 if k % 2 == 0 else -1)
        js += TO(sel or f"#{p}-cam", {"x": a, "y": -a * .5, "duration": dur, "ease": "none"}, round(t + k * dur, 3))
    return js + TO(sel or f"#{p}-cam", {"x": 0, "y": 0, "duration": dur}, round(t + n * dur, 3))

def PULSE(sel, d, lo=.8, per=.9): return FT(sel, {"opacity": lo}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)

def TITLE2(p, a, b, top, size=150, ca="#f6f1de", cb="#ffcf6e"):
    html = f'<div id="{p}-t"><span>{a}</span><span class="b">{b}</span></div>'
    css = TITLE_CSS(f"#{p}-t", top, size, ca) + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:{cb}; }}'
    return html, css

def ARMS(i, aL, aR): return SET(f"#{i}-aL", {"rotation": aL, "svgOrigin": "0 0"}, 0) + SET(f"#{i}-aR", {"rotation": aR, "svgOrigin": "0 0"}, 0)

def DARK(op=.4, col="#000"): return f'<rect width="1080" height="1920" fill="{col}" opacity="{op}"/>'

def WARM(op=.13): return VEIL("#ff8a30", op)

def TIN(sel, t=.15, out=None, dy=16):
    js = FT(sel, {"opacity": 0, "scale": .9, "y": dy}, {"opacity": 1, "scale": 1, "y": 0, "duration": .5, "ease": "back.out(1.6)"}, round(t, 3))
    if out is not None: js += TO(sel, {"opacity": 0, "duration": .3, "ease": "power1.in"}, round(out, 3))
    return js

def PBOX(p, cx, cy, w, h, col="#06101a", op=.5): return f'<rect x="{cx - w/2}" y="{cy - h/2}" width="{w}" height="{h}" fill="{col}" opacity="{op}"/>'

def T(p, l, k, off=0.0): return round(max(.05, lw(p, l, k) + off), 3)        # instante de la palabra k de la línea l, relativo a la escena (mínimo .05)

def FLK(sel, d, lo=.7, hi=1.0, per=.12, seed=1, t0=0.0):
    """parpadeo irregular (fuego, luz de vela): opacidad pseudo-aleatoria FIJA (sin random())"""
    r = R(seed); n = max(2, int(d / per))
    kf = [{"opacity": round(r.uniform(lo, hi), 2), "duration": per, "ease": "none"} for _ in range(n)]
    return TO(sel, {"keyframes": kf}, round(t0, 3))

def LIGHT(p, cx, cy, r, cls="fl", op=.35):
    """velo de luz de fuego sobre toda la escena (encima de personajes y fondo): calienta lo que toca"""
    return f'<circle class="{p}-{cls}" cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}-fire)" opacity="{op}"/>'

def EMBERS(p, d, cls="emb", rise=300, per=2.0, dx=60):
    """brasas que suben desde su sitio y se apagan (clase .{p}-emb de brasas())"""
    return (FT(f".{p}-{cls}", {"y": 0, "x": 0, "opacity": 0}, {"y": -rise, "x": dx, "opacity": 1, "duration": per * .45, "ease": "sine.out", "stagger": .17, "repeat": max(1, int(d / (per * .9))), "immediateRender": False}, 0)
            + FT(f".{p}-{cls}", {"opacity": 1}, {"opacity": 0, "duration": per * .5, "ease": "power1.in", "stagger": .17, "repeat": max(1, int(d / (per * .9))), "immediateRender": False}, per * .45))

def DOOR(i, t0, t1, a=.12, b=1.0, ease="power3.in", op_in=None):
    """la puerta de finca() gira sobre su bisagra (escala X con origen en el borde izquierdo); op_in=(t, valor) aclara/oscurece el interior"""
    js = FT(f"#{i}-door", {"scaleX": a, "transformOrigin": "0% 50%"}, {"scaleX": b, "duration": t1 - t0, "ease": ease}, round(t0, 3))
    return js

def MANO(i, p, x, y, s=1.0, state="calm", face="back", tint=None, flip=1, shirt="#a89a74", pants="#3a322c", hat=True):
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, shirt=shirt, pants=pants, flip=flip, tint=tint)

def PBREATH(i, d, amp=5, per=.9): return FT(f"#{i}-body", {"y": 0}, {"y": -amp, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per / 2)))}, 0)

def HEARTS(p, n, x0, x1, y0, t0, d, seed=5, cls="ht"):
    """corazones que flotan hacia arriba. -> (svg, js)"""
    r = R(seed); svg = ""
    for k in range(n): svg += corazon(r.randint(x0, x1), y0 + r.randint(-40, 40), r.uniform(.5, .9), "#ff6a86" if k % 2 else "#ffa0b4", f"{p}-{cls}", r.randint(-14, 14))
    return svg, FLOATUP(f".{p}-{cls}", t0, -460, 20, d, .22, 10, (.5, 1.1))

def CPJS(p, d, gr=1.6, y=1700):
    """movimiento de fondo del campo: cirros que derivan, pasto que se mece y niebla"""
    return FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + SWAY(f".{p}-gr", gr, d * .9, f"540 {y}") + FOG(p, 140)

# --- MV/MOVE v2 (ep. 7): traslación en {i}-mv (sin origen) y escala en {i}-sc (svgOrigin 0 0)
def MV(i, rig):
    """envoltorio doble sin transform: {i}-mv (x,y) > {i}-sc (scale). Dibuja el rig en (0,0) a escala 1 y muévelo con MOVE/PLACE/ORBIT"""
    return f'<g id="{i}-mv"><g id="{i}-sc">{rig}</g></g>'

def MOVE(i, x0, x1, t0, t1, y0=0, y1=None, s0=None, s1=None, ease="none", imm=True):
    y1v = y0 if y1 is None else y1; du = round(max(.01, t1 - t0), 3)
    js = FT(f"#{i}-mv", {"x": x0, "y": y0}, {"x": x1, "y": y1v, "duration": du, "ease": ease, "immediateRender": imm}, round(t0, 3))
    if s0 is not None:
        js += FT(f"#{i}-sc", {"scale": s0, "svgOrigin": "0 0"}, {"scale": s0 if s1 is None else s1, "duration": du, "ease": ease, "immediateRender": imm}, round(t0, 3))
    return js


# =========================================================== REPARTO Y AYUDANTES · EP. 10 (El Duende)
def man(i, p, x, y, s=1.0, face="front", state="calm", tint="night", hat=True, shirt="#d8d2c0", pants="#3b3029", **kw):
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, shirt=shirt, pants=pants, tint=tint, **kw)

def wom(i, p, x, y, s=1.0, face="front", state="calm", tint="night", skirt="#8a3a4a", shirt="#e8d8b8", hairstyle="bun", **kw):
    return person(i, p, x, y, s, kind="woman", face=face, state=state, hat=False, shirt=shirt, skirt=skirt, hairstyle=hairstyle, tint=tint, **kw)

def TALK(i, d, t0=0.0, per=.28):
    return FT(f"#{i}-head", {"y": 0}, {"y": -5, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / per))}, round(t0, 3))

def SWING(sel, a, b, per, d, t0=0.0, origin="0 0", ease="sine.inOut"):
    return FT(sel, {"rotation": a, "svgOrigin": origin}, {"rotation": b, "duration": per, "ease": ease, "yoyo": True, "repeat": max(1, int((d - t0) / per)), "immediateRender": False}, round(t0, 3))

def NOMBRE(p, txt, top=300, size=100, col="#ffcf6e", t=0.1, out=None):
    """etiqueta de una línea que entra a t y sale a `out`. -> (html, css, js)"""
    return (f'<div id="{p}-lab">{txt}</div>', TITLE_CSS(f"#{p}-lab", top, size, col), TIN(f"#{p}-lab", t, out))

def NINA(i, p, x, y, s=1.0, face="front", state="calm", tint="night", flip=1, shirt="#d96a8a", skirt="#7a3a8a", look=0):
    """la niña de la minihistoria (trenzas, blusa rosa, falda morada); como child(): escala s ≈ s·.62"""
    sk = f'<path d="M-40 -108 L40 -108 L62 -30 L-62 -30Z" fill="{skirt}"/><path d="M-30 -108 L-44 -34 M0 -108 L0 -32 M30 -108 L46 -34" stroke="#000" stroke-opacity=".15" stroke-width="3"/><path d="M-40 -108 L40 -108" stroke="#f2c14e" stroke-width="5"/>'
    return person(i, p, x, y, s * .62, "kid", face, state, hat=False, skin="#cf9672", hair="#1a1410", shirt=shirt, pants="#4a3a30", skirt=skirt, hairstyle="braid", tint=tint, flip=flip, kidk=True, ext=sk, look=look)

def NINO(i, p, x, y, s=1.0, state="calm", tint="night", flip=1, face="front", color="#7aa0b8", look=0):
    return person(i, p, x, y, s * .62, "kid", face, state, hat=False, skin="#cf9672", hair="#1a1410", shirt=color, pants="#4a3a30", skirt=None, tint=tint, flip=flip, kidk=True, look=look)

def MADRE(i, p, x, y, s=1.0, face="front", state="calm", tint="night", flip=1, **kw):
    return wom(i, p, x, y, s, face, state, tint, skirt="#4a6a4a", shirt="#e8d8b8", hairstyle="braid", scarf="#c0732a", flip=flip, **kw)

def PADRE(i, p, x, y, s=1.0, face="front", state="calm", tint="night", flip=1, **kw):
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=True, shirt="#b9a67a", pants="#3b3029", mustache=True, vest="#4a3a28", tint=tint, flip=flip, **kw)

def DSTEP(i, t0, t1, per=.5, amp=24, bob=8):
    """ciclo de caminar del Duende (sin desplazamiento): patas, brazos y balanceo de cuerpo + sombrero"""
    n = max(1, int((t1 - t0) / (per / 2)))
    js = STEP(i, t0, t1, per, amp, ("aL", "aR"), bob)
    for part in ("hat", "head", "eyes", "smile"):
        js += FT(f"#{i}-{part}", {"y": 0}, {"y": -bob, "duration": per / 4, "ease": "sine.inOut", "repeat": n * 2, "yoyo": True}, t0)
    return js

def DGLINT(i, t0, dur=.35, lo=0.0): return FT(f"#{i}-eyes", {"opacity": lo}, {"opacity": 1, "duration": dur, "ease": "power2.out"}, round(t0, 3))
def DBLINK(i, times): return "".join(FT(f"#{i}-eyes", {"scaleY": 1, "svgOrigin": "0 -199"}, {"scaleY": .08, "duration": .07, "yoyo": True, "repeat": 1, "ease": "none", "immediateRender": False}, round(t, 3)) for t in times)
def DLAUGH(i, d, t0=0.0, per=.2, amp=7):
    return FT(f"#{i}-hat", {"rotation": -3, "svgOrigin": "0 -240"}, {"rotation": 3, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / per))}, round(t0, 3))

def FEET(sel, a, b, per, d, t0=0.0): return SWING(sel, a, b, per, d, t0)

def BG_CAFETAL(p, pal="night", moon_xy=(850, 800, 88), horizon=1000, seed=3, fogy=(1010, 1200), stars_n=70, cafetos=True, path=True, sun_xy=None, rows=6, far=True):
    """cafetal de Antioquia en ladera: cielo, luna/sol, montañas, filas de matas con cerezas, camino de tierra y niebla. Clases: -far -cfl -cf (matas del frente) -fogb"""
    P = {"night": dict(m=(("#0c1433", "#2a3a7a"), ("#101b3d", "#34478a")), h="#0b1330", col="#0b2a20", hl="#1f5a40", gr="#06140e", gr2="#0a2016", pt=("#3a3428", "#4e4636"), fog="#a8c8d8", wis="#7d93cf"),
         "amber": dict(m=(("#2a160f", "#7a4a2a"), ("#341c12", "#8a5632")), h="#2a160e", col="#2a1a0e", hl="#6a4a22", gr="#150d08", gr2="#22150c", pt=("#5a3a22", "#7a5232"), fog="#e8c090", wis="#c08a5a"),
         "dawn": dict(m=(("#4a5a82", "#a8b4d0"), ("#5a6a8c", "#b8c0d8")), h="#2a4258", col="#1a4a38", hl="#4a8a62", gr="#163224", gr2="#1f4430", pt=("#6a5238", "#8a6c48"), fog="#f6dcc0", wis="#f0c8a8")}[pal]
    s = defs(p, pal) + sky(p, pal) + stars(p, seed, stars_n if pal == "night" else (18 if pal == "amber" else 0), 700)
    if moon_xy: s += moon(p, *moon_xy)
    if sun_xy: s += glowc(p, sun_xy[0], sun_xy[1], sun_xy[2] * 3.2, "#ffd9a0", .7, 7, "sun") + f'<circle cx="{sun_xy[0]}" cy="{sun_xy[1]}" r="{sun_xy[2]}" fill="#ffe9b0"/>'
    s += wisps(p, seed + 9, [300, 470, 700], P["wis"], .13)
    if far: s += f'<g class="{p}-far">' + mountains(p, horizon - 20, [(P["m"][0][0], 270, P["m"][0][1]), (P["m"][1][0], 190, P["m"][1][1])]) + '</g>'
    s += hills(p, horizon, P["h"], seed + 2, 60) + f'<rect y="{horizon}" width="1080" height="{1920 - horizon}" fill="{P["gr"]}"/>'
    s += cafetal_lejos(p, horizon + 20, horizon + 400, rows, P["col"], P["hl"], seed)
    s += f'<rect y="{horizon + 420}" width="1080" height="{1920 - horizon - 420}" fill="{P["gr2"]}"/>'
    if path: s += path_road(horizon + 420, P["pt"][0], P["pt"][1], 30)
    s += fog(p, list(fogy), .16, P["fog"])
    if cafetos: s += cafeto(p, -30, 1900, 1.5, seed + 1, "cf") + cafeto(p, 1130, 1930, 1.6, seed + 2, "cf", flip=-1)
    return s

def CFJS(p, d, deg=1.4):
    """matas del frente que se mecen + cirros + niebla + parallax del fondo"""
    return SWAY(f".{p}-cf", deg, d, "540 1900") + FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + FOG(p, 120) + PAR(p, "far", -14, 14)

def BG_DARK(p, pal="night", glow=None, seed=3, stars_n=40):
    """fondo liso de primer plano: cielo, estrellas y un resplandor suave detrás del personaje"""
    s = defs(p, pal) + sky(p, pal) + stars(p, seed, stars_n, 700)
    if glow: s += glowc(p, glow[0], glow[1], glow[2], glow[3] if len(glow) > 3 else "#ffd27a", .35, 5, "bgl")
    return s

def GROUND(p, y0, c1="#0a2016", c2="#0f2c1e"):
    return f'<rect y="{y0}" width="1080" height="{1920 - y0}" fill="{c1}"/><path d="M-40 {y0} Q300 {y0 - 26} 600 {y0} T1120 {y0} L1120 {y0 + 40} L-40 {y0 + 40}Z" fill="{c2}"/>'

def SIL_HAT(p, x, y, s=1.0, cls="sh", col="#06080f"):
    """silueta lejana de un sombrero grande con ojos (solo sombrero y destello de ojos); ids .{p}-{cls}-e para los ojos"""
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-110 0 C-80 24 80 24 110 0 C90 -24 -90 -24 -110 0Z" fill="{col}"/><path d="M-62 -4 C-66 -44 -48 -72 -14 -80 C20 -86 46 -76 62 -4Z" fill="{col}"/>'
            f'<g class="{p}-{cls}-e" opacity="0"><circle cx="-12" cy="22" r="9" fill="#ffd27a" opacity=".3"/><circle cx="12" cy="22" r="9" fill="#ffd27a" opacity=".3"/><ellipse cx="-12" cy="22" rx="4" ry="5" fill="#ffe9a0"/><ellipse cx="12" cy="22" rx="4" ry="5" fill="#ffe9a0"/></g></g>')

def OJOS(p, x, y, s=1.0, cls="oj", gap=14, op=0):
    """par de ojos amarillos que brillan en la oscuridad (clase .{p}-{cls})"""
    return (f'<g class="{p}-{cls}" transform="translate({x},{y}) scale({s})" opacity="{op}"><circle cx="{-gap}" cy="0" r="14" fill="#ffd27a" opacity=".28"/><circle cx="{gap}" cy="0" r="14" fill="#ffd27a" opacity=".28"/>'
            f'<ellipse cx="{-gap}" cy="0" rx="5" ry="7" fill="#ffe9a0"/><ellipse cx="{gap}" cy="0" rx="5" ry="7" fill="#ffe9a0"/></g>')

def JIJI(p, txt, x, y, size=70, col="#ffe27a", cls="jj"):
    return f'<text class="{p}-{cls}" x="{x}" y="{y}" font-family="Oswald,sans-serif" font-weight="700" font-size="{size}" fill="{col}" text-anchor="middle" stroke="#000" stroke-opacity=".5" stroke-width="2" paint-order="stroke" opacity="0">{txt}</text>'

def AMB(p, op=.13): return WARM(op)
# =========================================================== ESCENAS 1-11 · gancho, el Duende, sus huellas, el cafetal, las travesuras
# ---------------------------------------------------------------- 1 · si un niño habla de un amiguito pequeño que nadie más ve… (gancho)
def s01():
    p = "s01"; d = DUR[p]
    s = BG_CAFETAL(p, "night", (850, 800, 88), 1000, 3, cafetos=True)
    s += fireflies(p, 10, 5, 1100, 1750)
    s += MV("n1", NINO("n1", p, 0, 0, 1.0, "calm", "night")) + glowc(p, 760, 1500, 200, "#ffd27a", .28, 2, "gh")
    html, css = TITLE2(p, "UN AMIGO", "QUE NADIE VE", 292, 130, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.12, 0, -10, 0, -20) + CFJS(p, d) + FIRE(p, 10) + TIN(f"#{p}-t", .3, d - .45)
    js += MOVE("n1", 330, 380, 0, d, 1650, 1650, 1.95, 1.95, "none") + TALK("n1", d, .2, .3) + BLINK("n1", [1.0, 2.3]) + FT("#n1-aR", {"rotation": -10, "svgOrigin": "0 0"}, {"rotation": -70, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .4)
    js += FT(f".{p}-gh", {"opacity": .15}, {"opacity": .45, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · …que nadie más ve… créele (tras la mata asoma un sombrero y brillan unos ojos)
def s02():
    p = "s02"; d = DUR[p]
    s = BG_CAFETAL(p, "night", (200, 780, 86), 1000, 4, cafetos=False)
    s += fireflies(p, 8, 6, 1100, 1750)
    s += MV("n2", NINO("n2", p, 0, 0, 1.0, "calm", "night")) + MV("d2", duende("d2", p, 0, 0, 1.0, 1, "night", "front", "peek"))
    s += cafeto(p, 800, 1660, 1.15, 14, "cf") + cafeto(p, -30, 1900, 1.5, 3, "cf") + cafeto(p, 1130, 1930, 1.6, 4, "cf", flip=-1)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + CFJS(p, d) + FIRE(p, 8)
    js += MOVE("n2", 300, 300, 0, d, 1650, 1650, 1.95, 1.95, "none") + FT("#n2-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 7, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, .3) + BLINK("n2", [1.3, 2.6])
    js += MOVE("d2", 800, 800, 0, d, 1440, 1440, 1.15, 1.15, "none") + FT("#d2-eyes", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power2.out"}, round(lw(p, 0, 12) - .1, 3)) + FT("#d2-pos", {"opacity": 0}, {"opacity": 1, "duration": .5, "ease": "power1.out"}, round(lw(p, 0, 9) - .1, 3))
    js += DBLINK("d2", [round(lw(p, 0, 12) + .9, 3)])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 3 · en los montes de Colombia cuentan… (la ladera cafetera al anochecer)
def s03():
    p = "s03"; d = DUR[p]
    s = BG_CAFETAL(p, "night", (180, 820, 84), 940, 5, cafetos=True, rows=7)
    s += fireflies(p, 10, 7, 1000, 1750)
    html, css, tj = NOMBRE(p, "COLOMBIA", 300, 160, "#ffcf6e", .3, d - .45)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -28) + CFJS(p, d) + FIRE(p, 10) + tj
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · …del Duende (cruza el camino, de perfil, con los pies al revés)
def s04():
    p = "s04"; d = DUR[p]
    s = BG_CAFETAL(p, "night", (190, 800, 84), 1000, 6, cafetos=True)
    s += MV("d4", duende("d4", p, 0, 0, 1.0, -1, "night", "side", "calm"))
    html = f'<div id="{p}-t"><span>EL DUENDE</span></div>'; css = TITLE_CSS(f"#{p}-t", 292, 176, "#f6f1de") + f' #{p}-t span {{ color:#ffcf6e; }}'
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -14) + CFJS(p, d) + TIN(f"#{p}-t", .3, d - .45)
    js += MOVE("d4", 1060, 480, 0, d, 1580, 1580, 1.5, 1.5, "none") + DSTEP("d4", 0, d, .6, 22, 8) + FT("#d4-hat", {"rotation": -1.5, "svgOrigin": "0 -240"}, {"rotation": 1.5, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + DBLINK("d4", [1.4])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · un hombrecito con un sombrero enorme que le tapa la cara (primer plano del sombrero)
def s05():
    p = "s05"; d = DUR[p]
    s = BG_DARK(p, "night", (540, 1180, 640, "#ffb060"), 8, 40) + fireflies(p, 8, 9, 600, 1800)
    s += MV("d5", duende("d5", p, 0, 0, 1.0, 1, None, "front", "calm", eyes_on=True))
    html, css = TITLE2(p, "UN SOMBRERO", "ENORME", 292, 124, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FIRE(p, 8) + TIN(f"#{p}-t", lw(p, 2, 4) - .2, d - .45)
    js += MOVE("d5", 540, 540, 0, d, 1880, 1890, 2.1, 2.5, "power1.out") + FT("#d5-eyes", {"opacity": 0}, {"opacity": 1, "duration": .25, "ease": "power2.out"}, round(lw(p, 2, 10) - .1, 3)) + DBLINK("d5", [round(lw(p, 2, 10) + 1.0, 3)])
    js += FT("#d5-hat", {"rotation": -2, "svgOrigin": "0 -240"}, {"rotation": 2, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · …y los pies al revés (botas con la punta hacia atrás; las huellas quedan detrás)
def s06():
    p = "s06"; d = DUR[p]
    s = BG_DARK(p, "night", (540, 1500, 700, "#ffb060"), 9, 30) + GROUND(p, 1380, "#2a1c12", "#3a2818")
    s += '<path d="M-40 1440 Q300 1420 600 1440 T1120 1440 L1120 1920 L-40 1920Z" fill="#33231a"/>'
    s += huellas_rev(p, 20, 1690, 400, 1690, 4, 1.05, "hr", "#140c08", "#5a4430", 0)
    s += f'<clipPath id="{p}-cp"><rect x="-100" y="1380" width="1280" height="560"/></clipPath><g clip-path="url(#{p}-cp)">' + MV("d6", duende("d6", p, 0, 0, 1.0, 1, None, "side", "calm")) + '</g>'
    s += (f'<g id="{p}-arr" opacity="0"><path d="M60 1800 L400 1800" stroke="#ff8a6a" stroke-width="12" stroke-linecap="round" fill="none"/><path d="M88 1764 L40 1800 L88 1836" stroke="#ff8a6a" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
          f'<path d="M680 1800 L1020 1800" stroke="#9ff0c0" stroke-width="12" stroke-linecap="round" fill="none"/><path d="M992 1764 L1040 1800 L992 1836" stroke="#9ff0c0" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
          f'<text x="230" y="1880" font-family="Oswald,sans-serif" font-weight="700" font-size="52" fill="#ff8a6a" text-anchor="middle" stroke="#000" stroke-opacity=".5" stroke-width="3" paint-order="stroke">PUNTAS</text>'
          f'<text x="850" y="1880" font-family="Oswald,sans-serif" font-weight="700" font-size="52" fill="#9ff0c0" text-anchor="middle" stroke="#000" stroke-opacity=".5" stroke-width="3" paint-order="stroke">CAMINA</text></g>')
    html, css = TITLE2(p, "PIES", "AL REVÉS", 292, 150, "#f6f1de", "#ff8a6a")
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -8) + TIN(f"#{p}-t", .25, d - .45)
    js += MOVE("d6", 700, 700, 0, d, 1690, 1690, 3.2, 3.2, "none") + DSTEP("d6", 0, d, .8, 16, 3)
    js += FT(f".{p}-hr", {"opacity": 0}, {"opacity": .9, "duration": .3, "stagger": .22, "ease": "power1.out"}, .5) + FT(f"#{p}-arr", {"opacity": 0}, {"opacity": 1, "duration": .4, "ease": "power1.out"}, 1.2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · para que nadie siga sus huellas (rastro al revés que se pierde en el cafetal)
def s07():
    p = "s07"; d = DUR[p]
    s = BG_CAFETAL(p, "night", (180, 780, 80), 1000, 7, cafetos=False, rows=6)
    s += huellas_rev(p, 470, 1850, 520, 1650, 4, 1.0, "hr", "#140c08", "#5a4430", 20) + huellas_rev(p, 536, 1600, 566, 1490, 4, .72, "hr", "#140c08", "#5a4430", 13) + huellas_rev(p, 576, 1450, 588, 1400, 3, .5, "hr", "#140c08", "#5a4430", 8)
    s += MV("d7", duende("d7", p, 0, 0, 1.0, 1, "night", "front", "laugh")) + cafeto(p, -30, 1900, 1.5, 3, "cf") + cafeto(p, 1130, 1930, 1.6, 4, "cf", flip=-1)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + CFJS(p, d) + FT(f".{p}-hr", {"opacity": 0}, {"opacity": .95, "duration": .25, "stagger": .15, "ease": "power1.out"}, .1)
    js += MOVE("d7", 596, 596, 0, d, 1380, 1380, .34, .34, "none") + FT("#d7-pos", {"opacity": 0}, {"opacity": 1, "duration": .5}, 1.0) + DLAUGH("d7", d, 1.0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · vive en los cafetales (un sombrero asoma entre las matas)
def s08():
    p = "s08"; d = DUR[p]
    s = BG_CAFETAL(p, "night", (190, 800, 84), 940, 8, cafetos=False, rows=7)
    s += MV("d8", duende("d8", p, 0, 0, 1.0, 1, "night", "front", "peek"))
    s += cafeto(p, 540, 1560, 1.35, 21, "cf") + cafeto(p, -30, 1900, 1.5, 3, "cf") + cafeto(p, 1130, 1930, 1.6, 4, "cf", flip=-1) + fireflies(p, 10, 8, 1000, 1700)
    html, css, tj = NOMBRE(p, "CAFETALES", 300, 150, "#ffcf6e", lw(p, 3, 3) - .15, d - .45)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + CFJS(p, d) + FIRE(p, 10) + tj
    js += MOVE("d8", 540, 540, 0, d, 1290, 1290, .85, .85, "none") + FT("#d8-pos", {"opacity": 0}, {"opacity": 1, "duration": .45}, .5) + DGLINT("d8", .8) + DBLINK("d8", [1.6])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 9 · y en los rincones oscuros de las casas viejas (ojos tras el armario)
def s09():
    p = "s09"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#2a1a12", "#160e08", "#0a1430", (110, 430, 240, 330)) + glowc(p, 230, 600, 520, "#9fb8ff", .35, 3, "wg")
    s += '<path d="M110 760 L350 1380 L-60 1380Z" fill="#9fb8ff" opacity=".07"/>'
    s += MV("d9", duende("d9", p, 0, 0, 1.0, 1, "night", "front", "peek"))
    s += f'<rect x="700" y="760" width="320" height="640" rx="8" fill="#3a2414"/><rect x="716" y="778" width="130" height="600" fill="#2e1c10"/><rect x="862" y="778" width="142" height="600" fill="#2e1c10"/><circle cx="836" cy="1100" r="9" fill="#c9a24a"/><circle cx="872" cy="1100" r="9" fill="#c9a24a"/><rect x="700" y="760" width="320" height="30" fill="#4a2e1a"/>'
    s += fireflies(p, 8, 12, 700, 1600, "dust") + DARK(.3)
    html, css, tj = NOMBRE(p, "CASAS VIEJAS", 300, 140, "#ffcf6e", lw(p, 3, 11) - .15, d - .45)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + tj + FT(f".{p}-wg", {"opacity": .25}, {"opacity": .45, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT(f".{p}-dust", {"x": -20, "y": 0, "opacity": .2}, {"x": 20, "y": -40, "opacity": .8, "duration": 1.8, "ease": "sine.inOut", "yoyo": True, "repeat": 2, "stagger": .2}, 0)
    js += MOVE("d9", 700, 700, 0, d, 1500, 1500, 1.45, 1.45, "none") + FT("#d9-eyes", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power2.out"}, round(lw(p, 3, 7) - .1, 3)) + DBLINK("d9", [round(lw(p, 3, 7) + 1.2, 3)])
    js += FT("#d9-hat", {"rotation": -1.5, "svgOrigin": "0 -240"}, {"rotation": 1.5, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 10 · al principio solo hace travesuras (tira un jarrón del estante)
def s10():
    p = "s10"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#4a2e1c", "#2a1a10", "#0a1430", (780, 430, 220, 300)) + glowc(p, 880, 580, 460, "#9fb8ff", .25, 3, "wg") + WARM(.1)
    s += '<rect x="20" y="1290" width="500" height="26" fill="#6a4426"/><rect x="50" y="1316" width="22" height="64" fill="#4a2e1a"/><rect x="470" y="1316" width="22" height="64" fill="#4a2e1a"/>'
    s += jarra(100, 1290, 1.1, 0, False, "#6a8a9a", "#3a5a6a") + jarra(215, 1290, 1.1, 0, False, "#c9a24a", "#7a5a1a") + jarra(330, 1290, 1.1, 0, False, "#a8452f", "#6a2a1a")
    s += f'<g id="{p}-jar">' + jarra(0, 0, 1.3, 0, False, "#b5653a", "#7a3a1e") + '</g>' + f'<g id="{p}-jarb" opacity="0">' + jarra(0, 0, 1.3, 0, True, "#b5653a", "#7a3a1e") + '</g>'
    s += MV("d10", duende("d10", p, 0, 0, 1.0, -1, "amber", "front", "laugh"))
    html, css, tj = NOMBRE(p, "TRAVESURAS", 300, 150, "#ffcf6e", lw(p, 4, 4) - .15, d - .45)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + tj
    js += MOVE("d10", 880, 880, 0, d, 1640, 1640, 1.5, 1.5, "none") + DLAUGH("d10", d, .3) + FT("#d10-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -125, "duration": .5, "ease": "power2.out", "immediateRender": False}, .5) + TO("#d10-aL", {"rotation": -70, "duration": .3, "ease": "power2.in"}, 1.0)
    js += SET(f"#{p}-jar", {"x": 430, "y": 1290}, 0) + TO(f"#{p}-jar", {"x": 470, "y": 1290, "duration": .3, "ease": "power1.in"}, .95) + TO(f"#{p}-jar", {"x": 520, "y": 1360, "rotation": 50, "svgOrigin": "0 0", "duration": .25, "ease": "power1.in"}, 1.25) + TO(f"#{p}-jar", {"x": 540, "y": 1660, "rotation": 170, "duration": .45, "ease": "power2.in"}, 1.5)
    js += TO(f"#{p}-jar", {"opacity": 0, "duration": .05}, 1.95) + SET(f"#{p}-jarb", {"x": 540, "y": 1670}, 1.95) + FT(f"#{p}-jarb", {"opacity": 0, "scale": .6, "svgOrigin": "0 0"}, {"opacity": 1, "scale": 1, "duration": .12, "ease": "back.out(2)", "immediateRender": False}, 1.95) + SHAKE(p, 1.95, 8, 4, .04)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · esconde las llaves y se ríe bajito (se las lleva de puntillas)
def s11():
    p = "s11"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#4a2e1c", "#2a1a10", "#0a1430", (110, 430, 240, 330)) + glowc(p, 230, 600, 460, "#9fb8ff", .25, 3, "wg") + WARM(.1)
    s += '<rect x="640" y="780" width="360" height="22" fill="#6a4426"/>' + "".join(f'<path d="M{700 + k * 90} 802 L{700 + k * 90} 840" stroke="#2a1a10" stroke-width="5"/>' + llave(700 + k * 90, 880, .22, 90, f"{p}-lk{k}") for k in range(3))
    s += MV("d11", duende("d11", p, 0, 0, 1.0, 1, "amber", "side", "laugh") + llave(70, -90, .5, 0, f"{p}-key"))
    s += JIJI(p, "JI JI", 560, 1100, 84, "#ffe27a", "jj")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14)
    js += MOVE("d11", 120, 900, 0, d, 1640, 1640, 1.5, 1.5, "sine.inOut") + DSTEP("d11", 0, d, .6, 20, 7) + DLAUGH("d11", d, 1.0)
    js += FT(f".{p}-lk2", {"opacity": 1}, {"opacity": 0, "duration": .1}, 1.05) + FT(f".{p}-key", {"opacity": 0}, {"opacity": 1, "duration": .1}, 1.05)
    js += FT(f".{p}-jj", {"y": 0, "opacity": 0, "scale": .6}, {"y": -140, "opacity": 1, "scale": 1.1, "duration": 1.0, "ease": "sine.out", "immediateRender": False}, round(lw(p, 4, 10) - .1, 3)) + FT(f".{p}-jj", {"opacity": 1}, {"opacity": 0, "duration": .4, "immediateRender": False}, round(lw(p, 4, 10) + .75, 3))
    return wrap(p, s, js)
# =========================================================== ESCENAS 12-21 · jugar con los niños, aparece, silba, el sendero, la cueva, el tiempo, los padres
# ---------------------------------------------------------------- 12 · pero lo que más le gusta es jugar con los niños (ronda en el claro)
def s12():
    p = "s12"; d = DUR[p]
    s = BG_CAFETAL(p, "night", (860, 800, 84), 1000, 11, cafetos=True)
    s += fireflies(p, 12, 12, 1100, 1750) + glowc(p, 540, 1520, 440, "#ffd27a", .22, 3, "gh")
    s += MV("k1", NINA("k1", p, 0, 0, 1.0, "front", "laugh", "night")) + MV("k2", NINO("k2", p, 0, 0, 1.0, "laugh", "night")) + MV("d12", duende("d12", p, 0, 0, 1.0, 1, "night", "front", "laugh"))
    s += JIJI(p, "JI JI", 540, 760, 92, "#ffe27a", "jj")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + CFJS(p, d) + FIRE(p, 12)
    js += MOVE("k1", 230, 250, 0, d, 1630, 1630, 1.7, 1.7, "none") + MOVE("k2", 850, 830, 0, d, 1630, 1630, 1.7, 1.7, "none") + MOVE("d12", 540, 540, 0, d, 1640, 1640, .9, .9, "none")
    for i, ph in (("k1", 0), ("k2", .12), ("d12", .24)):
        js += FT(f"#{i}-body", {"y": 0}, {"y": -16, "duration": .26, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .26))}, ph)
    js += SWING("#k1-aL", 25, 75, .5, d) + SWING("#k1-aR", -25, -75, .5, d, .1) + SWING("#k2-aL", 25, 75, .5, d, .2) + SWING("#k2-aR", -25, -75, .5, d, .3)
    js += SWING("#d12-aL", 20, 70, .5, d, .05) + SWING("#d12-aR", -20, -70, .5, d, .15) + DLAUGH("d12", d, 0, .2)
    js += FLOATUP(f".{p}-jj", 1.0, -150, 30, 1.6, 0, 6, (.8, 1.1))
    js += FT(f".{p}-gh", {"opacity": .15}, {"opacity": .4, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · se les aparece cuando están solos (el niño solo; el Duende surge entre una nube de polvo)
def s13():
    p = "s13"; d = DUR[p]
    s = BG_CAFETAL(p, "night", (180, 800, 84), 1000, 13, cafetos=True)
    s += fireflies(p, 8, 13, 1100, 1750)
    s += MV("n13", NINO("n13", p, 0, 0, 1.0, "calm", "night", look=1)) + nube_p(p, 770, 1470, 9, 21, "#cdb98f", "np", 30, 72, 90) + MV("d13", duende("d13", p, 0, 0, 1.0, -1, "night", "front", "laugh"))
    ta = lw(p, 5, 13)
    html, css, tj = NOMBRE(p, "SOLOS", 300, 190, "#ffcf6e", lw(p, 5, 15) - .1, d - .35)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + CFJS(p, d) + FIRE(p, 8) + tj
    js += MOVE("n13", 330, 330, 0, d, 1650, 1650, 1.9, 1.9, "none") + PBREATH("n13", d, 4, 1.1) + BLINK("n13", [.8, 2.3])
    js += FT("#n13-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -7, "duration": .4, "ease": "power2.out"}, round(ta + .15, 3))
    js += MOVE("d13", 790, 790, 0, d, 1580, 1580, .95, .95, "none") + FT("#d13-pos", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power1.out"}, round(ta, 3)) + DGLINT("d13", ta + .1) + DLAUGH("d13", d, ta + .3, .22)
    js += FT(f".{p}-np", {"scale": .3, "opacity": 0, "svgOrigin": "0 0"}, {"scale": 1.5, "opacity": .75, "duration": .35, "stagger": .02, "ease": "power2.out", "immediateRender": False}, round(ta - .05, 3))
    js += FT(f".{p}-np", {"opacity": .75}, {"opacity": 0, "duration": .9, "stagger": .02, "ease": "power1.in", "immediateRender": False}, round(ta + .3, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · y les silba desde el monte (silueta de sombrero en la loma; arcos de sonido)
def s14():
    p = "s14"; d = DUR[p]
    s = BG_CAFETAL(p, "night", (200, 780, 80), 1000, 14, cafetos=True)
    s += SIL_HAT(p, 830, 1012, 1.7, "sh")
    s += arcos_silbido(p, 760, 1000, 4, "wv", "#dfe9ff", 5, 58, -1, 46) + JIJI(p, "FIUUU", 600, 780, 100, "#dfe9ff", "wh")
    s += MV("n14", NINO("n14", p, 0, 0, 1.0, "calm", "night", look=1)) + fireflies(p, 8, 14, 1100, 1750)
    tw = lw(p, 5, 19)
    js = CAM(p, 1.0, 1.12, 0, -10, 0, -14) + CFJS(p, d) + FIRE(p, 8)
    js += MOVE("n14", 270, 270, 0, d, 1700, 1700, 2.0, 2.0, "none") + PBREATH("n14", d, 4, 1.2)
    js += FT("#n14-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 8, "duration": .5, "ease": "power2.out"}, round(tw + .15, 3))
    js += FT(f".{p}-sh-e", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power2.out"}, round(tw - .1, 3))
    js += RINGS_JS(p, 760, 1000, round(tw, 3), 4, .32, 1.4, 4.2, .65, "wv")
    js += FLOATUP(f".{p}-wh", round(tw + .1, 3), -150, -30, 1.6, 0, 5, (.8, 1.1))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · si un niño lo sigue (el Duende guía, el niño detrás)
def s15():
    p = "s15"; d = DUR[p]
    s = BG_CAFETAL(p, "night", (900, 800, 84), 1000, 15, cafetos=True)
    s += fireflies(p, 8, 15, 1100, 1750)
    s += MV("d15", duende("d15", p, 0, 0, 1.0, 1, "night", "side", "calm")) + MV("n15", NINO("n15", p, 0, 0, 1.0, "calm", "night", face="side"))
    js = CAM(p, 1.0, 1.1, 0, -30, 0, -12) + CFJS(p, d) + FIRE(p, 8)
    js += MOVE("d15", 540, 880, 0, d, 1580, 1580, .95, .95, "none") + DSTEP("d15", 0, d, .55, 22, 8)
    js += MOVE("n15", 110, 450, 0, d, 1640, 1640, 1.75, 1.75, "none") + STEP("n15", 0, d, .55, 22, ("aL", "aR"), 7)
    js += FT("#d15-hat", {"rotation": -1.5, "svgOrigin": "0 -240"}, {"rotation": 1.5, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · lo lleva por senderos que no existen (piedras que se encienden en el bosque)
def s16():
    p = "s16"; d = DUR[p]
    s = bosque(p, 16, "bosque", 1180, None, 40)
    pts = [(540, 1800), (470, 1700), (560, 1600), (480, 1510), (550, 1430), (500, 1360), (545, 1300), (515, 1250)]
    s += piedras_luz(p, pts, "pl", "#ffd27a", 1.0) + glowc(p, 530, 1350, 300, "#ffd27a", .18, 4, "gl2")
    s += MV("n16", NINO("n16", p, 0, 0, 1.0, "calm", "night", face="back")) + fireflies(p, 10, 16, 1000, 1700)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -22) + PAR(p, "fz0", -10, 10) + PAR(p, "fz1", -18, 18) + FIRE(p, 10)
    js += FT(f".{p}-pl", {"opacity": 0}, {"opacity": 1, "duration": .35, "stagger": .22, "ease": "power2.out"}, .3)
    js += MOVE("n16", 500, 540, 0, d, 1740, 1420, 1.7, 1.0, "power1.inOut") + STEP("n16", 0, d, .6, 18, ("aL", "aR"), 6)
    js += FT(f".{p}-gl2", {"opacity": .1}, {"opacity": .32, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · hasta una cueva escondida (el Duende espera en la boca de la cueva)
def s17():
    p = "s17"; d = DUR[p]
    s = bosque(p, 17, "bosque", 1180, None, 40)
    s += cueva_d(p, "cv17", 540, 1290, 1.55) + glowc(p, 540, 1200, 360, "#ffd27a", .22, 4, "gl3")
    s += MV("d17", duende("d17", p, 0, 0, 1.0, 1, "night", "front", "calm")) + MV("n17", NINO("n17", p, 0, 0, 1.0, "calm", "night", face="back")) + fireflies(p, 8, 17, 1100, 1750)
    html, css = TITLE2(p, "CUEVA", "ESCONDIDA", 292, 140, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -26) + PAR(p, "fz0", -10, 10) + PAR(p, "fz1", -18, 18) + FIRE(p, 8) + TIN(f"#{p}-t", .75, d - .45)
    js += FT("#cv17-glow", {"opacity": .75}, {"opacity": 1, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + FT(f".{p}-cv17v", {"rotation": -2, "svgOrigin": "540 1090"}, {"rotation": 2, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    js += MOVE("d17", 540, 540, 0, d, 1330, 1330, .75, .75, "none") + SWING("#d17-aR", -20, -95, .45, d, .3) + DGLINT("d17", .1) + DBLINK("d17", [1.3])
    js += MOVE("n17", 330, 430, 0, d, 1780, 1700, 1.7, 1.55, "power1.out") + STEP("n17", 0, d, .6, 16, ("aL", "aR"), 5)
    js += FT(f".{p}-gl3", {"opacity": .15}, {"opacity": .3, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · allá el tiempo no pasa igual (la ventana del tiempo; juegan dentro de la cueva)
def s18():
    p = "s18"; d = DUR[p]
    s = BG_DARK(p, "night", (540, 700, 640, "#ffb060"), 18, 10) + GROUND(p, 1330, "#241810", "#33231a")
    s += f'<rect x="0" y="0" width="1080" height="1330" fill="#0c0a10" opacity=".55"/>'
    s += portal_dias(p, 540, 700, 270, "pd")
    s += MV("n18", NINO("n18", p, 0, 0, 1.0, "laugh", "night")) + MV("d18", duende("d18", p, 0, 0, 1.0, -1, "night", "front", "laugh")) + fireflies(p, 8, 18, 1250, 1750)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FIRE(p, 8)
    js += FT(f"#{p}-pd-orb", {"rotation": 0, "svgOrigin": "540 700"}, {"rotation": 1080, "duration": d, "ease": "power1.in"}, 0)
    js += FT(f"#{p}-pd-nt", {"opacity": 0}, {"opacity": .85, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, 0)
    js += MOVE("n18", 330, 330, 0, d, 1650, 1650, 1.7, 1.7, "none") + MOVE("d18", 740, 740, 0, d, 1640, 1640, .9, .9, "none")
    for i, ph in (("n18", 0), ("d18", .13)):
        js += FT(f"#{i}-body", {"y": 0}, {"y": -14, "duration": .24, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .24))}, ph)
    js += SWING("#n18-aL", 20, 80, .45, d) + SWING("#n18-aR", -20, -80, .45, d, .1) + SWING("#d18-aL", 20, 80, .45, d, .2) + SWING("#d18-aR", -20, -80, .45, d, .3) + DLAUGH("d18", d, 0, .2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · una tarde allá, son días acá (la ventana gira rápido; UNA TARDE → DÍAS)
def s19():
    p = "s19"; d = DUR[p]
    s = BG_DARK(p, "night", (540, 780, 640, "#ffb060"), 19, 10) + GROUND(p, 1420, "#241810", "#33231a")
    s += f'<rect x="0" y="0" width="1080" height="1420" fill="#0c0a10" opacity=".55"/>'
    s += portal_dias(p, 540, 800, 270, "pd")
    s += MV("n19", NINO("n19", p, 0, 0, 1.0, "laugh", "night")) + MV("d19", duende("d19", p, 0, 0, 1.0, -1, "night", "front", "laugh")) + fireflies(p, 8, 19, 1300, 1800)
    html = f'<div id="{p}-t1">UNA TARDE</div><div id="{p}-t2">DÍAS</div>'
    css = TITLE_CSS(f"#{p}-t1", 292, 150, "#f6f1de") + TITLE_CSS(f"#{p}-t2", 292, 190, "#ffcf6e")
    t1 = T(p, 7, 6, -.1); t2 = T(p, 7, 10, -.1)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FIRE(p, 8) + TIN(f"#{p}-t1", t1, round(t2 - .4, 3)) + TIN(f"#{p}-t2", t2, d - .45)
    js += FT(f"#{p}-pd-orb", {"rotation": 0, "svgOrigin": "540 800"}, {"rotation": 50, "duration": round(t2, 3), "ease": "sine.inOut"}, 0)
    js += FT(f"#{p}-pd-orb", {"rotation": 50, "svgOrigin": "540 800"}, {"rotation": 1500, "duration": round(d - t2, 3), "ease": "power2.in", "immediateRender": False}, round(t2, 3))
    js += FT(f"#{p}-pd-nt", {"opacity": 0}, {"opacity": .85, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": 9}, round(t2, 3))
    js += MOVE("n19", 330, 330, 0, d, 1740, 1740, 1.7, 1.7, "none") + MOVE("d19", 740, 740, 0, d, 1730, 1730, .9, .9, "none")
    for i, ph in (("n19", 0), ("d19", .13)):
        js += FT(f"#{i}-body", {"y": 0}, {"y": -14, "duration": .24, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .24))}, ph)
    js += SWING("#n19-aL", 20, 80, .45, d) + SWING("#n19-aR", -20, -80, .45, d, .1) + SWING("#d19-aL", 20, 80, .45, d, .2) + SWING("#d19-aR", -20, -80, .45, d, .3) + DLAUGH("d19", d, 0, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · los padres lo buscan gritando (faroles en el cafetal de noche)
def s20():
    p = "s20"; d = DUR[p]
    s = BG_CAFETAL(p, "night", (880, 800, 84), 1000, 20, cafetos=True)
    s += fireflies(p, 8, 20, 1100, 1750)
    s += MV("pa", PADRE("pa", p, 0, 0, 1.0, "front", "calm", "night", hold=lantern("pa", p, 56, -88, 1.1))) + MV("ma", MADRE("ma", p, 0, 0, 1.0, "front", "calm", "night", hold=lantern("ma", p, -56, -88, 1.1)))
    s += JIJI(p, "¡NIÑOOO!", 540, 760, 104, "#f6f1de", "gr")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + CFJS(p, d) + FIRE(p, 8)
    js += MOVE("pa", 280, 340, 0, d, 1660, 1660, 1.5, 1.5, "none") + STEP("pa", 0, d, .8, 14, ("aL",), 5)
    js += MOVE("ma", 740, 800, 0, d, 1660, 1660, 1.5, 1.5, "none") + STEP("ma", 0, d, .8, 14, ("aR",), 5)
    js += FT("#pa-lamp", {"opacity": .8}, {"opacity": 1, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 6}, 0) + FT("#ma-lamp", {"opacity": .8}, {"opacity": 1, "duration": .35, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, 0)
    js += FLOATUP(f".{p}-gr", round(lw(p, 8, 4) - .1, 3), -130, 0, 1.6, 0, 4, (.8, 1.1))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · y solo oyen de vuelta una risa pequeña (ojos y sombrero entre las matas)
def s21():
    p = "s21"; d = DUR[p]
    s = BG_CAFETAL(p, "night", (180, 800, 82), 1000, 21, cafetos=True)
    s += cafeto(p, 850, 1440, 1.1, 22, "cf") + SIL_HAT(p, 850, 1300, 1.4, "sh") + cafeto(p, 700, 1580, 1.0, 23, "cf") + fireflies(p, 6, 21, 1100, 1750)
    s += MV("pa", PADRE("pa", p, 0, 0, 1.0, "back", "calm", "night", hold=lantern("pa", p, 56, -88, 1.1)))
    s += JIJI(p, "JI JI JI", 700, 760, 100, "#ffe27a", "jj")
    tj = max(.3, lw(p, 8, 11) - .3)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + CFJS(p, d) + FIRE(p, 6)
    js += MOVE("pa", 240, 290, 0, d, 1680, 1680, 1.3, 1.3, "none") + FT("#pa-lamp", {"opacity": .8}, {"opacity": 1, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 6}, 0)
    js += FT(f".{p}-sh-e", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power2.out"}, round(tj - .2, 3))
    js += FLOATUP(f".{p}-jj", round(max(.3, tj - .2), 3), -140, 20, 2.0, 0, 5, (.8, 1.1))
    return wrap(p, s, js)
# =========================================================== ESCENAS 22-32 · los que vuelven, el secreto, el monte, la minihistoria (la niña de Antioquia)
# ---------------------------------------------------------------- 22 · los que vuelven (amanecer; el niño regresa caminando hacia la cámara)
def s22():
    p = "s22"; d = DUR[p]
    s = BG_CAFETAL(p, "dawn", None, 1000, 22, cafetos=True, sun_xy=(880, 800, 62))
    s += fireflies(p, 5, 22, 1200, 1700) + MV("n22", NINO("n22", p, 0, 0, 1.0, "calm", None))
    html, css = TITLE2(p, "LOS QUE", "VUELVEN", 292, 130, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + CFJS(p, d) + TIN(f"#{p}-t", .35, d - .5) + FIRE(p, 5)
    js += MOVE("n22", 560, 560, 0, d, 1290, 1680, .7, 1.8, "power1.in") + STEP("n22", 0, d, .55, 18, ("aL", "aR"), 7)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 23 · nunca cuentan lo que vieron (el niño, serio, con un «shhh»)
def s23():
    p = "s23"; d = DUR[p]
    s = BG_CAFETAL(p, "dawn", None, 1000, 23, cafetos=True, sun_xy=(200, 800, 62))
    s += MV("n23", NINO("n23", p, 0, 0, 1.0, "calm", None)) + JIJI(p, "SHHH", 820, 1250, 96, "#f6f1de", "sh")
    html, css = TITLE2(p, "NUNCA", "CUENTAN", 292, 130, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + CFJS(p, d) + TIN(f"#{p}-t", .25, d - .45)
    js += MOVE("n23", 540, 540, 0, d, 1670, 1670, 2.0, 2.2, "none") + PBREATH("n23", d, 3, 1.3) + BLINK("n23", [1.0]) + FT("#n23-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 5, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, .3)
    js += FLOATUP(f".{p}-sh", .7, -90, 20, 1.5, 0, 4, (.8, 1.1))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · solo dicen que jugaron mucho, y que quieren volver (desde la ventana, el monte llama)
def s24():
    p = "s24"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#2a1a12", "#160e08", "#0a1430", (290, 380, 500, 560)) + glowc(p, 540, 700, 520, "#9fb8ff", .28, 3, "wg")
    wc = f'<clipPath id="{p}-wc"><rect x="290" y="380" width="500" height="560"/></clipPath><g clip-path="url(#{p}-wc)">'
    wc += '<path d="M290 800 Q420 740 540 790 T790 760 L790 940 L290 940Z" fill="#050a18"/><path d="M290 870 Q430 820 560 860 T790 840 L790 940 L290 940Z" fill="#02050e"/>'
    wc += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity=".7"/>' for x, y, r in ((340, 440, 2.4), (420, 520, 2), (500, 430, 2.6), (610, 480, 2.2), (700, 420, 2.4), (740, 560, 2), (380, 610, 1.8), (650, 640, 2)))
    wc += SIL_HAT(p, 560, 770, .6, "sh") + '</g>'
    s += wc + MV("k24", NINA("k24", p, 0, 0, 1.0, "back", "calm", "night")) + fireflies(p, 8, 24, 1000, 1700, "dust") + DARK(.22)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FT(f".{p}-wg", {"opacity": .2}, {"opacity": .42, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT(f".{p}-dust", {"x": -20, "y": 0, "opacity": .2}, {"x": 20, "y": -40, "opacity": .8, "duration": 1.8, "ease": "sine.inOut", "yoyo": True, "repeat": 2, "stagger": .2}, 0)
    js += MOVE("k24", 540, 540, 0, d, 1790, 1790, 1.9, 1.9, "none") + PBREATH("k24", d, 3, 1.4)
    js += FT(f".{p}-sh-e", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power2.out"}, round(lw(p, 9, 15) - .1, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · por eso dicen: nunca dejes a un niño solo en el monte (la familia camina junta)
def s25():
    p = "s25"; d = DUR[p]
    s = BG_CAFETAL(p, "night", (860, 800, 84), 1000, 25, cafetos=True)
    s += fireflies(p, 10, 25, 1100, 1750)
    s += MV("pa", PADRE("pa", p, 0, 0, 1.0, "side", "calm", "night")) + MV("ni", NINA("ni", p, 0, 0, 1.0, "side", "calm", "night")) + MV("ma", MADRE("ma", p, 0, 0, 1.0, "side", "calm", "night"))
    js = CAM(p, 1.0, 1.1, 0, -20, 0, -12) + CFJS(p, d) + FIRE(p, 10)
    js += MOVE("pa", 120, 330, 0, d, 1660, 1660, 1.35, 1.35, "none") + STEP("pa", 0, d, .85, 14, ("aL", "aR"), 5)
    js += MOVE("ni", 430, 640, 0, d, 1660, 1660, 1.7, 1.7, "none") + STEP("ni", 0, d, .7, 16, ("aL", "aR"), 5)
    js += MOVE("ma", 770, 980, 0, d, 1660, 1660, 1.35, 1.35, "none") + STEP("ma", 0, d, .85, 14, ("aL", "aR"), 5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 26 · …solo en el monte (muchos ojos en la oscuridad)
def s26():
    p = "s26"; d = DUR[p]
    s = bosque(p, 26, "bosque", 1180, None, 40)
    pts = [(160, 1010, 1.1), (330, 1130, .9), (520, 980, 1.0), (700, 1160, .9), (880, 1020, 1.2), (980, 1240, .8), (250, 1300, .8), (800, 1330, .85), (580, 1260, .7)]
    s += "".join(OJOS(p, x, y, sc, f"oj{k}", 14, 0) for k, (x, y, sc) in enumerate(pts))
    s += MV("n26", NINO("n26", p, 0, 0, 1.0, "scared", "night")) + fireflies(p, 6, 26, 1100, 1700)
    html, css = TITLE2(p, "SOLO", "EN EL MONTE", 292, 124, "#f6f1de", "#ff8a6a")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + PAR(p, "fz0", -10, 10) + PAR(p, "fz1", -18, 18) + FIRE(p, 6) + TIN(f"#{p}-t", .65, d - .45)
    js += MOVE("n26", 540, 540, 0, d, 1720, 1720, 1.8, 1.9, "none") + PBREATH("n26", d, 3, .7) + BLINK("n26", [.9])
    for k in range(len(pts)):
        js += FT(f".{p}-oj{k}", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power2.out"}, round(.2 + k * .19, 3))
        js += FT(f".{p}-oj{k}", {"scaleY": 1}, {"scaleY": .1, "duration": .08, "yoyo": True, "repeat": 1, "ease": "none", "immediateRender": False}, round(1.4 + (k % 4) * .17, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · tarjeta «MINIHISTORIA»
def s27():
    p = "s27"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + DARK(.25)
    s += f'<path d="M540 -60 L540 {820 - 150}" stroke="#2a1e14" stroke-width="7"/>' + lantern(f"{p}l", p, 540, 820, 5.4)
    s += fireflies(p, 12, 41, 900, 1700) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FIRE(p, 12) + FT(f"#{p}l-lamp", {"opacity": .8}, {"opacity": 1, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .22)}, 0)
    js += FT(f"#{p}l-lamp", {"rotation": -3, "svgOrigin": "540 -60"}, {"rotation": 3, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "power2.out"}, .15)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .4, "ease": "back.out(1.5)"}, .05) + TO(f"#{p}-title", {"opacity": 0, "duration": .25}, round(d - .3, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · en una finca de Antioquia
def s28():
    p = "s28"; d = DUR[p]
    s = BG_CAFETAL(p, "amber", None, 1000, 28, cafetos=True, sun_xy=(880, 780, 60))
    s += finca(f"{p}f", p, 540, 1560, 1.5, True) + fireflies(p, 8, 28, 1100, 1750) + WARM(.08)
    html, css, tj = NOMBRE(p, "ANTIOQUIA", 300, 150, "#ffd27a", .25, d - .45)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + CFJS(p, d) + FIRE(p, 8) + tj
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · una niña jugaba cada tarde junto al cafetal (la pelota va sola al arbusto y vuelve)
def s29():
    p = "s29"; d = DUR[p]
    s = BG_CAFETAL(p, "amber", None, 1000, 29, cafetos=True, sun_xy=(200, 800, 60))
    s += MV("d29", duende("d29", p, 0, 0, 1.0, -1, "amber", "front", "peek")) + cafeto(p, 800, 1580, 1.3, 31, "cf")
    s += MV("k29", NINA("k29", p, 0, 0, 1.0, "front", "laugh", "amber")) + f'<g id="{p}-ball">' + pelota(0, 0, 36, f"{p}-bl") + '</g>' + fireflies(p, 8, 29, 1100, 1750) + WARM(.08)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + CFJS(p, d) + FIRE(p, 8)
    js += MOVE("k29", 330, 330, 0, d, 1650, 1650, 1.8, 1.8, "none") + PBREATH("k29", d, 3, 1.1)
    js += MOVE("d29", 800, 800, 0, d, 1500, 1500, .85, .85, "none") + FT("#d29-hat", {"rotation": -2, "svgOrigin": "0 -240"}, {"rotation": 2, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .3) + DGLINT("d29", 1.4)
    js += FT(f"#{p}-ball", {"x": 470, "y": 1700}, {"x": 780, "y": 1610, "duration": .95, "ease": "power1.out"}, .35)
    js += FT(f".{p}-bl", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 540, "duration": .95, "ease": "none"}, .35)
    js += FT(f"#{p}-ball", {"x": 780, "y": 1610}, {"x": 440, "y": 1710, "duration": 1.1, "ease": "power1.inOut", "immediateRender": False}, 1.9)
    js += FT(f".{p}-bl", {"rotation": 540}, {"rotation": -200, "duration": 1.1, "ease": "none", "immediateRender": False}, 1.9)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 30 · su madre le preguntó con quién hablaba
def s30():
    p = "s30"; d = DUR[p]
    s = BG_CAFETAL(p, "amber", None, 1000, 30, cafetos=True, sun_xy=(880, 800, 60))
    s += MV("ma", MADRE("ma", p, 0, 0, 1.0, "front", "calm", "amber")) + MV("k30", NINA("k30", p, 0, 0, 1.0, "front", "laugh", "amber", -1)) + fireflies(p, 8, 30, 1100, 1750) + WARM(.08)
    html, css, tj = NOMBRE(p, "¿CON QUIÉN?", 300, 140, "#ffd27a", 1.1, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + CFJS(p, d) + FIRE(p, 8) + tj
    js += MOVE("ma", 270, 270, 0, d, 1670, 1670, 1.55, 1.55, "none") + TALK("ma", d, .2, .3) + PBREATH("ma", d, 3, 1.1) + MOVE("k30", 720, 720, 0, d, 1670, 1670, 1.7, 1.7, "none") + PBREATH("k30", d, 4, .9)
    js += SWING("#ma-aR", -10, -40, .6, d, .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · con mi amiguito (la niña señala la mata; brillan unos ojos)
def s31():
    p = "s31"; d = DUR[p]
    s = BG_CAFETAL(p, "amber", None, 1000, 31, cafetos=True, sun_xy=(200, 800, 60))
    s += cafeto(p, 850, 1650, 1.3, 33, "cf") + SIL_HAT(p, 850, 1490, 1.0, "sh")
    s += MV("k31", NINA("k31", p, 0, 0, 1.0, "front", "laugh", "amber")) + fireflies(p, 8, 31, 1100, 1750) + WARM(.08)
    html, css = TITLE2(p, "MI", "AMIGUITO", 292, 140, "#f6f1de", "#ffd27a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + CFJS(p, d) + FIRE(p, 8) + TIN(f"#{p}-t", .45, d - .45)
    js += MOVE("k31", 330, 330, 0, d, 1660, 1660, 1.9, 1.9, "none") + PBREATH("k31", d, 3, 1.0)
    js += FT("#k31-aR", {"rotation": -10, "svgOrigin": "0 0"}, {"rotation": -95, "duration": .5, "ease": "power2.out"}, .35)
    js += FT(f".{p}-sh-e", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power2.out"}, round(lw(p, 12, 9) - .1, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 32 · tiene un sombrero muy grande (la niña abre los brazos; el sombrero crece sobre el cafetal)
def s32():
    p = "s32"; d = DUR[p]
    s = BG_CAFETAL(p, "amber", None, 1000, 32, cafetos=True, sun_xy=(200, 800, 60))
    s += cafeto(p, 800, 1640, 1.3, 34, "cf") + MV("h32", SIL_HAT(p, 0, 0, 1.0, "sh"))
    s += MV("k32", NINA("k32", p, 0, 0, 1.0, "front", "laugh", "amber")) + fireflies(p, 8, 32, 1100, 1750) + WARM(.08)
    html, css = TITLE2(p, "SOMBRERO", "MUY GRANDE", 292, 124, "#f6f1de", "#ffd27a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + CFJS(p, d) + FIRE(p, 8) + TIN(f"#{p}-t", .6, d - .45)
    js += MOVE("k32", 340, 340, 0, d, 1660, 1660, 1.9, 1.9, "none") + PBREATH("k32", d, 3, 1.0)
    js += FT("#k32-aL", {"rotation": 15, "svgOrigin": "0 0"}, {"rotation": 85, "duration": .6, "ease": "power2.out"}, .3) + FT("#k32-aR", {"rotation": -15, "svgOrigin": "0 0"}, {"rotation": -85, "duration": .6, "ease": "power2.out"}, .3)
    js += MOVE("h32", 790, 790, 0, d, 1420, 1330, .8, 2.3, "power2.out") + FT(f".{p}-sh-e", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power2.out"}, round(lw(p, 12, 13) - .1, 3))
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 33-42 · la risa se detiene, tres días, el portón, flores, "mañana me espera", el cierre
# ---------------------------------------------------------------- 33 · una tarde la risa se detuvo (la niña juega; al callar la risa, desaparece)
def s33():
    p = "s33"; d = DUR[p]
    s = BG_CAFETAL(p, "amber", None, 1000, 33, cafetos=True, sun_xy=(880, 800, 60))
    s += MV("k33", NINA("k33", p, 0, 0, 1.0, "front", "laugh", "amber")) + pelota(560, 1720, 36, f"{p}-bl") + JIJI(p, "JI JI JI", 540, 780, 92, "#ffd27a", "jj") + fireflies(p, 8, 33, 1100, 1750) + WARM(.08)
    s += f'<rect id="{p}-dk" width="1080" height="1920" fill="#02030a" opacity="0"/>'
    td = lw(p, 13, 5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + CFJS(p, d) + FIRE(p, 8)
    js += MOVE("k33", 330, 330, 0, d, 1650, 1650, 1.8, 1.8, "none") + FT("#k33-body", {"y": 0}, {"y": -14, "duration": .25, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(td / .25))}, 0)
    js += SWING("#k33-aL", 20, 75, .5, td) + SWING("#k33-aR", -20, -75, .5, td, .1)
    js += FLOATUP(f".{p}-jj", .15, -150, 30, 2.0, .0, 6, (.8, 1.1))
    js += FT("#k33-pos", {"opacity": 1}, {"opacity": 0, "duration": .5, "ease": "power1.in", "immediateRender": False}, round(td + .1, 3))
    js += FT(f"#{p}-dk", {"opacity": 0}, {"opacity": .6, "duration": 1.1, "ease": "power1.in"}, round(td, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · la niña no volvió, y la buscaron tres días (faroles; el cielo cambia de noche a día tres veces)
def s34():
    p = "s34"; d = DUR[p]
    s = BG_CAFETAL(p, "night", (880, 800, 84), 1000, 34, cafetos=True)
    s += fireflies(p, 8, 34, 1100, 1750)
    s += MV("pa", PADRE("pa", p, 0, 0, 1.0, "side", "calm", "night", hold=lantern("pa", p, 54, -88, 1.1))) + MV("ma", MADRE("ma", p, 0, 0, 1.0, "side", "calm", "night", hold=lantern("ma", p, 54, -88, 1.1))) + MV("vc", man("vc", p, 0, 0, 1.0, "side", "calm", "night", shirt="#b87a5a", hold=lantern("vc", p, 54, -88, 1.1)))
    s += f'<rect id="{p}-day" width="1080" height="1920" fill="#ffd9a0" opacity="0"/>'
    html, css, tj = NOMBRE(p, "TRES DÍAS", 300, 160, "#ffcf6e", round(lw(p, 13, 13) - .1, 3), d - .5)
    js = CAM(p, 1.0, 1.1, 0, -20, 0, -12) + CFJS(p, d) + FIRE(p, 8) + tj
    js += MOVE("pa", 90, 230, 0, d, 1660, 1660, 1.4, 1.4, "none") + STEP("pa", 0, d, .85, 14, ("aR",), 5)
    js += MOVE("ma", 410, 550, 0, d, 1660, 1660, 1.4, 1.4, "none") + STEP("ma", 0, d, .85, 14, ("aR",), 5)
    js += MOVE("vc", 730, 870, 0, d, 1660, 1660, 1.4, 1.4, "none") + STEP("vc", 0, d, .85, 14, ("aR",), 5)
    for i in ("pa", "ma", "vc"):
        js += FT(f"#{i}-lamp", {"opacity": .8}, {"opacity": 1, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 8}, 0)
    js += FT(f"#{p}-day", {"opacity": 0}, {"opacity": .32, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · al tercer amanecer apareció en el portón (amanecer; la niña llega por el camino)
def s35():
    p = "s35"; d = DUR[p]
    s = BG_CAFETAL(p, "dawn", None, 1000, 35, cafetos=True, sun_xy=(540, 900, 66))
    s += porton(f"{p}g", p, 540, 1400, .85) + fireflies(p, 4, 35, 1200, 1700)
    s += MV("k35", NINA("k35", p, 0, 0, 1.0, "front", "calm", None) + ramo(0, -64, .4, 3, 0, 9))
    html, css = TITLE2(p, "AL TERCER", "AMANECER", 292, 130, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + CFJS(p, d) + TIN(f"#{p}-t", .4, d - .5) + FIRE(p, 4)
    js += MOVE("k35", 540, 540, 0, d, 1440, 1700, .9, 1.7, "power1.out") + STEP("k35", .3, d, .6, 16, ("aL", "aR"), 6)
    js += FT(f"#{p}g-door", {"scaleX": 1, "transformOrigin": "0% 50%"}, {"scaleX": .3, "duration": 1.0, "ease": "power2.inOut"}, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 36 · con flores en las manos (primer plano)
def s36():
    p = "s36"; d = DUR[p]
    s = BG_CAFETAL(p, "dawn", None, 1000, 36, cafetos=True, sun_xy=(200, 800, 62))
    s += MV("k36", NINA("k36", p, 0, 0, 1.0, "front", "laugh", None) + ramo(0, -64, .4, 3, 0, 9)) + fireflies(p, 4, 36, 1200, 1700)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -8) + CFJS(p, d) + FIRE(p, 4)
    js += MOVE("k36", 540, 540, 0, d, 1820, 1820, 2.4, 2.6, "none") + PBREATH("k36", d, 3, 1.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · solo jugamos un ratico, mamá (corre a los brazos de su madre)
def s37():
    p = "s37"; d = DUR[p]
    s = BG_CAFETAL(p, "dawn", None, 1000, 37, cafetos=True, sun_xy=(880, 800, 62))
    hs, hj = HEARTS(p, 6, 330, 700, 1300, 0, 1.6, 5, "ht")
    s += MV("ma", MADRE("ma", p, 0, 0, 1.0, "front", "calm", None)) + MV("k37", NINA("k37", p, 0, 0, 1.0, "front", "laugh", None)) + hs + fireflies(p, 4, 37, 1200, 1700)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + CFJS(p, d) + FIRE(p, 4)
    js += MOVE("ma", 330, 340, 0, d, 1670, 1670, 1.55, 1.55, "none") + ARMS("ma", 70, -70) + PBREATH("ma", d, 3, 1.2)
    js += MOVE("k37", 800, 470, 0, 1.2, 1660, 1660, 1.7, 1.7, "power1.out") + STEP("k37", 0, 1.2, .5, 18, ("aL", "aR"), 6)
    js += FLOATUP(f".{p}-ht", 1.2, -460, 20, 1.6, .22, 10, (.5, 1.1))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 38 · y miró hacia el cafetal, sonriendo (el sombrero asoma entre las matas)
def s38():
    p = "s38"; d = DUR[p]
    s = BG_CAFETAL(p, "dawn", None, 1000, 38, cafetos=True, sun_xy=(200, 800, 62))
    s += cafeto(p, 830, 1600, 1.3, 38, "cf") + SIL_HAT(p, 830, 1440, 1.0, "sh")
    s += MV("ka", NINA("ka", p, 0, 0, 1.0, "side", "calm", None)) + MV("kb", NINA("kb", p, 0, 0, 1.0, "side", "laugh", None)) + fireflies(p, 4, 38, 1200, 1700)
    ts = lw(p, 15, 5)
    js = CAM(p, 1.0, 1.08, 0, -10, 0, -10) + CFJS(p, d) + FIRE(p, 4)
    js += MOVE("ka", 330, 330, 0, d, 1660, 1660, 1.9, 1.9, "none") + MOVE("kb", 330, 330, 0, d, 1660, 1660, 1.9, 1.9, "none") + PBREATH("ka", d, 3, 1.2) + PBREATH("kb", d, 3, 1.2)
    js += FT("#kb-pos", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power1.out"}, round(ts - .1, 3)) + FT("#ka-pos", {"opacity": 1}, {"opacity": 0, "duration": .3, "ease": "power1.out", "immediateRender": False}, round(ts - .05, 3))
    js += FT(f".{p}-sh-e", {"opacity": 0}, {"opacity": 1, "duration": .4, "ease": "power2.out"}, round(lw(p, 15, 3) - .1, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · mañana me espera otra vez (el Duende, de cerca, entre las hojas)
def s39():
    p = "s39"; d = DUR[p]
    s = BG_DARK(p, "dawn", (540, 1400, 600, "#ffd27a"), 39, 0) + GROUND(p, 1500, "#14301f", "#1f4430")
    s += MV("d39", duende("d39", p, 0, 0, 1.0, 1, None, "front", "laugh", eyes_on=True)) + cafeto(p, 160, 1800, 1.7, 40, "cf") + cafeto(p, 940, 1830, 1.7, 41, "cf", flip=-1) + cafeto(p, 540, 1960, 1.9, 42, "cf")
    html, css = TITLE2(p, "MAÑANA", "OTRA VEZ", 292, 130, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -8) + SWAY(f".{p}-cf", 1.8, d, "540 1960") + TIN(f"#{p}-t", .3, d - .5)
    js += MOVE("d39", 540, 540, 0, d, 1740, 1700, 2.0, 2.2, "power1.out") + FT("#d39-pos", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power1.out"}, 0) + DLAUGH("d39", d, .5, .25) + DBLINK("d39", [1.2])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 40 · y tú… ¿con quién crees que (el cafetal de noche, lleno de sombreros y ojos)
def s40():
    p = "s40"; d = DUR[p]
    s = BG_CAFETAL(p, "night", (900, 820, 84), 1000, 40, cafetos=True)
    hats = [(210, 1180, .9, "ha"), (540, 1130, .7, "hb"), (850, 1240, 1.1, "hc"), (400, 1420, 1.0, "hd"), (700, 1520, 1.2, "he")]
    s += "".join(cafeto(p, x, y + 130 * sc, 1.0 + .1 * k, 50 + k, "cf") + SIL_HAT(p, x, y, sc, c) for k, (x, y, sc, c) in enumerate(hats))
    s += fireflies(p, 8, 40, 1100, 1750)
    html, css = TITLE2(p, "¿CON QUIÉN", "JUEGAN?", 292, 130, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -16) + CFJS(p, d) + FIRE(p, 8) + TIN(f"#{p}-t", 1.0, d - .5)
    for k, (x, y, sc, c) in enumerate(hats):
        js += FT(f".{p}-{c}-e", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power2.out"}, round(.3 + k * .35, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 41 · …cuando nadie los ve (la niña juega sola; la pelota vuelve sola; el sombrero mira)
def s41():
    p = "s41"; d = DUR[p]
    s = BG_CAFETAL(p, "night", (200, 800, 84), 1000, 41, cafetos=True)
    s += cafeto(p, 860, 1600, 1.3, 61, "cf") + SIL_HAT(p, 860, 1440, 1.1, "sh")
    s += MV("k41", NINA("k41", p, 0, 0, 1.0, "front", "laugh", "night")) + f'<g id="{p}-ball">' + pelota(0, 0, 36, f"{p}-bl") + '</g>' + fireflies(p, 8, 41, 1100, 1750)
    tn = lw(p, 16, 10)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + CFJS(p, d) + FIRE(p, 8)
    js += MOVE("k41", 320, 320, 0, d, 1650, 1650, 1.8, 1.8, "none") + PBREATH("k41", d, 3, .9) + SWING("#k41-aL", 15, 55, .6, d) + SWING("#k41-aR", -15, -55, .6, d, .15)
    js += FT(f"#{p}-ball", {"x": 780, "y": 1700}, {"x": 470, "y": 1720, "duration": 1.3, "ease": "power1.out"}, .3) + FT(f".{p}-bl", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -540, "duration": 1.3, "ease": "none"}, .3)
    js += FT(f".{p}-sh-e", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power2.out"}, round(max(.2, tn - .1), 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · tarjeta final: insignia + huellas al revés que se alejan
def s42():
    p = "s42"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 47, 90, 1000) + hills(p, 1400, "#070b18", 5, 60) + f'<rect y="1400" width="1080" height="520" fill="#04060d"/>' + fog(p, [1400, 1600], .2)
    s += path_road(1380, "#1a140e", "#241b12", 0)
    s += BADGE(p, 540, 654, .36) + huellas_rev(p, 560, 1840, 690, 1390, 10, .78, "hr", "#0d0805", "#8a6e48", 16)
    s += OJOS(p, 700, 1372, .7, "oje", 12, 0)
    html = (f'<div id="{p}-top"><span>¿CON QUIÉN JUEGAN?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Colombia</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 66, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:38px; font-weight:400; letter-spacing:.24em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FOG(p)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7)
    js += FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += FT(f".{p}-hr", {"opacity": 0}, {"opacity": .95, "duration": .25, "stagger": .2, "ease": "power1.out"}, 1.3)
    js += FT(f".{p}-oje", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power2.out"}, 3.4) + FT(f".{p}-oje", {"scaleY": 1, "svgOrigin": "700 1372"}, {"scaleY": .1, "duration": .08, "yoyo": True, "repeat": 1, "ease": "none", "immediateRender": False}, 4.0)
    js += TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
    return wrap(p, s, js, html, css, fade=False)
# ==== FIN ESCENAS ====
def _stub(sid):
    def f():
        return wrap(sid, f'<rect width="1080" height="1920" fill="#101820"/><text x="540" y="900" fill="#fff" font-size="80" text-anchor="middle">{sid}</text>', "")
    return f
MAKERS = {sid: globals().get(sid) or _stub(sid) for sid, _, _ in SCENE_DEF}

# =========================================================== SUBTÍTULOS
def make_captions():
    groups = []
    for li, text in enumerate(LINES):
        words = text.split()
        if WORDS and len(WORDS[li]) == len(words):          # tiempos reales (tools/align.py)
            timed = [(w, starts[li] + a, starts[li] + b) for w, a, b in WORDS[li]]
        else:                                               # respaldo: estimación por letras
            wt = [len(w.strip('.…,')) + (5 if w.endswith(('…', '...')) else 4 if w.endswith('.') else 2.5 if w.endswith(',') else 0) + 1.2 for w in words]
            total = sum(wt); span = D[li] * .985; cur = starts[li]; timed = []
            for w, x in zip(words, wt):
                l = span * x / total; timed.append((w, cur, cur + l)); cur += l
        i = 0
        while i < len(timed):
            n = min(4, len(timed) - i)
            if len(timed) - i == 5: n = 3
            for k in range(1, n + 1):
                if timed[i + k - 1][0].endswith(('.', '…', '?', '!', ',')) and k >= 2: n = k; break
            groups.append(timed[i:i + n]); i += n
    html, js = "", ""
    for gi, g in enumerate(groups):
        gs = max(.12, g[0][1] - .06); ge = g[-1][2] + .2
        if gi + 1 < len(groups): ge = min(ge, max(groups[gi+1][0][1] - .06, gs + .3) - .02)
        ws = "".join(f'<span class="w" id="cw{gi}_{k}">{w[0]}</span> ' for k, w in enumerate(g))
        html += f'<div class="clip cg" id="cgc{gi}" data-start="{gs:.3f}" data-duration="{ge-gs:.3f}" data-track-index="0"><div id="cg{gi}" class="ci">{ws}</div></div>\n    '
        js += FT(f"#cg{gi}", {"opacity": 0, "y": 18}, {"opacity": 1, "y": 0, "duration": .12, "ease": "power2.out"}, gs)
        for k, w in enumerate(g): js += TO(f"#cw{gi}_{k}", {"color": "#ffffff", "scale": 1.05, "duration": .08, "ease": "power2.out"}, w[1])
        js += TO(f"#cg{gi}", {"opacity": 0, "duration": .1, "ease": "power2.in"}, max(gs, ge - .1)) + SET(f"#cg{gi}", {"opacity": 0}, ge)
    return f'''<template>
  <style>
    #root {{ position:absolute; inset:0; }}
    .cg {{ position:absolute; left:80px; width:920px; bottom:900px; text-align:center; font-family:"Oswald",sans-serif; font-weight:600; font-size:88px; line-height:1.1; text-shadow:0 4px 22px rgba(0,0,0,.95), 0 0 8px rgba(0,0,0,.9), 0 0 2px #000; }}
    .ci {{ width:100%; }} .cg .w {{ display:inline-block; margin:0 .16em; color:rgba(255,255,255,.55); }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
    {html}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {js}
    window.__timelines["captions"] = tl;
  </script>
</template>
'''

# =========================================================== ENSAMBLE
def write(path, s): open(os.path.join(ROOT, path), "w", encoding="utf-8").write(s)
if "--audio" in sys.argv or not os.path.exists("assets/audio/bed.wav"):
    import audio
    audio.make(starts, D, END, ST, DUR, SCENE_DEF)
os.makedirs("compositions", exist_ok=True)
for sid, f in MAKERS.items(): write(f"compositions/{sid}.html", f())
write("compositions/captions.html", make_captions())
import lint as _lint      # robustez (ep. 5): selectores sin elemento, texto fuera de zona segura, escenas estáticas…
_issues = _lint.run("compositions", DUR)
if _lint.report(_issues) and "--force" not in sys.argv:
    print("lint: hay ERRORES (usa --force para continuar igualmente)"); sys.exit(2)
hosts = "".join(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{ST[sid]}" data-duration="{DUR[sid]}" data-track-index="{1 if k % 2 == 0 else 5}" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:{k+1}"></div>\n' for k, (sid, _, _) in enumerate(SCENE_DEF))
index = f'''<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ margin:0; width:1080px; height:1920px; overflow:hidden; background:#000; }}
      #root {{ position:relative; width:1080px; height:1920px; background:#000; }}
      #root > div[data-composition-src] {{ position:absolute; left:0; top:0; width:1080px; height:1920px; }}
      #vig {{ position:absolute; inset:0; z-index:40; pointer-events:none; background:radial-gradient(ellipse at 50% 52%, rgba(0,0,0,0) 48%, rgba(0,0,0,.55) 100%); }}
      #grain {{ position:absolute; left:-80px; top:-80px; width:1240px; height:2080px; z-index:41; pointer-events:none; opacity:.09; mix-blend-mode:overlay; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920">
{hosts}      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{END}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:50"></div>
      <div id="vig"></div>
      <svg id="grain" viewBox="0 0 1240 2080" xmlns="http://www.w3.org/2000/svg"><filter id="gn"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="4"/><feColorMatrix type="saturate" values="0"/></filter><rect width="1240" height="2080" filter="url(#gn)"/></svg>
      <audio id="voice" src="assets/audio/voice.wav" data-start="0" data-duration="{END}" data-track-index="3" data-volume="0.92"></audio>
      <audio id="bed" src="assets/audio/bed.wav" data-start="0" data-duration="{END}" data-track-index="4" data-volume="0.78"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#grain", {{ x: 0, y: 0 }}, {{ x: -60, y: -50, duration: {END}, ease: "steps({int(END*12)})" }}, 0);
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''
write("index.html", index)
json.dump({"starts": starts, "durs": D, "end": END, "scenes": {k: [ST[k], DUR[k]] for k in ST}}, open("tools/timing.json", "w"), indent=1)
print("OK end=", END, "scenes=", len(ST))



