#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'El Hombre Caimán' (9:16, episodio 9: ~96,5 s, con minihistoria).  Uso: python3 tools/build.py [--audio] [--force]"""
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
SCENE_DEF = [("s01",0,0),("s02",0,W(0,11)),("s03",1,0),("s04",1,W(1,5)),("s05",2,0),("s06",2,W(2,5)),("s07",3,0),("s08",3,W(3,5)),("s09",4,0),
             ("s10",5,0),("s11",5,W(5,6)),("s12",5,W(5,10)),("s13",6,0),("s14",6,W(6,5)),("s15",6,W(6,8)),("s16",6,W(6,14)),
             ("s17",7,0),("s18",7,W(7,4)),("s19",7,W(7,9)),("s20",7,W(7,13)),("s21",8,0),("s22",8,W(8,4)),("s23",8,W(8,7)),("s24",8,W(8,12)),
             ("s25",9,0),("s26",9,W(9,7)),("s27",10,0),("s28",10,W(10,8)),("s29",11,0),("s30",11,W(11,7)),("s31",12,0),
             ("s32",13,0),("s33",13,W(13,4)),("s34",14,0),("s35",15,0),("s36",15,W(15,2)),("s37",15,W(15,9)),("s38",16,0),("s39",17,0),("s40",17,W(17,4)),
             ("s41",18,0),("s42",19,0)]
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
def wk(l, w): return next(k for k, x in enumerate(LINES[l].split()) if x.lower().strip('.,…¿?').startswith(w))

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


# =========================================================== REPARTO Y AYUDANTES · EP. 9 (Hombre Caimán)
def man(i, p, x, y, s=1.0, face="front", state="calm", tint="night", hat=True, shirt="#d8d2c0", pants="#3b3029", **kw):
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, shirt=shirt, pants=pants, tint=tint, **kw)

def wom(i, p, x, y, s=1.0, face="front", state="calm", tint="night", skirt="#8a3a4a", shirt="#e8d8b8", hairstyle="bun", **kw):
    return person(i, p, x, y, s, kind="woman", face=face, state=state, hat=False, shirt=shirt, skirt=skirt, hairstyle=hairstyle, tint=tint, **kw)

def WAVE(i, t0, d, side="aR", up=100, ext=135, per=.35):
    """saluda con el brazo (aR/aL): sube a `up` grados y agita hasta `ext`"""
    sg = 1 if side == "aL" else -1
    return (FT(f"#{i}-{side}", {"rotation": sg * 10, "svgOrigin": "0 0"}, {"rotation": sg * up, "duration": .3, "ease": "power2.out", "immediateRender": False}, round(t0, 3))
            + FT(f"#{i}-{side}", {"rotation": sg * up, "svgOrigin": "0 0"}, {"rotation": sg * ext, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0 - .3) / per)), "immediateRender": False}, round(t0 + .3, 3)))

def TALK(i, d, t0=0.0, per=.28):
    """la boca habla: la cabeza cabecea apenas"""
    return FT(f"#{i}-head", {"y": 0}, {"y": -5, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / per))}, round(t0, 3))

def SWING(sel, a, b, per, d, t0=0.0, origin="0 0", ease="sine.inOut"):
    """péndulo continuo entre a y b grados"""
    return FT(sel, {"rotation": a, "svgOrigin": origin}, {"rotation": b, "duration": per, "ease": ease, "yoyo": True, "repeat": max(1, int((d - t0) / per)), "immediateRender": False}, round(t0, 3))

def NOMBRE(p, txt, top=300, size=100, col="#ffcf6e", t=0.1, out=None):
    """etiqueta de una línea que entra a t y sale a `out`. -> (html, css, js)"""
    return (f'<div id="{p}-lab">{txt}</div>', TITLE_CSS(f"#{p}-lab", top, size, col), TIN(f"#{p}-lab", t, out))

def PES(i, p, x, y, s=1.0, face="front", state="calm", tint="night", hat=True, **kw):
    """el pescador (siempre igual: camisa clara, bigote, pañuelo rojo)"""
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, shirt="#efe6d2", pants="#3b3029", mustache=True, scarf="#c0392b", tint=tint, **kw)

def AMI(i, p, x, y, s=1.0, face="front", state="calm", tint="night", hat=True, **kw):
    """el amigo del pescador (camisa azul grisácea, chaleco, sombrero)"""
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, shirt="#6f8a9a", pants="#2f2a24", skin="#b57f5a", vest="#3a2a1c", tint=tint, **kw)

def MUCHA(i, p, x, y, s=1.0, state="calm", tint="amber", face="front", flip=1, **kw):
    """el muchacho de la minihistoria (camisa celeste, pelo negro)"""
    return child(i, p, x, y, s, True, tint, state, flip, "#7aa0b8")

def MADRE(i, p, x, y, s=1.0, face="front", state="calm", tint="amber", **kw):
    """la madre del muchacho (trenzas, pañolón, falda verde)"""
    return wom(i, p, x, y, s, face, state, tint, skirt="#4a6a4a", shirt="#e8d8b8", hairstyle="braid", scarf="#c0732a", **kw)

def CLIPR(i, y0, y1, x0=-300, x1=1400): return f'<clipPath id="{i}"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/></clipPath>'

def WATER(p, y0, c1="#06161a", c2="#124046", mx=None, mw=190, seed=0):
    """agua de ciénaga/río con reflejo de luna (mx), olas y brillo. Clases: -river -refl -waves"""
    return river(p, y0, c1, c2, mx, mw, "#f6f1de", "#a8d8d0")

def SILU_FAR(p, y, seed=3, col="#071813", rim="#1e4a3a", palmas=True):
    """línea de árboles lejana (ceibas y palmas) sobre el horizonte; clase -far para parallax"""
    r = R(seed); g = f'<g class="{p}-far"><path d="M-40 {y} Q200 {y - 70} 420 {y - 24} T820 {y - 40} T1120 {y - 16} L1120 {y + 60} L-40 {y + 60}Z" fill="{col}"/>'
    for k in range(5):
        cx = 80 + k * 230 + r.randint(-40, 40); h = r.randint(70, 130)
        g += f'<ellipse cx="{cx}" cy="{y - 40 - h * .4:.0f}" rx="{r.randint(90, 150)}" ry="{h * .5:.0f}" fill="{col}"/><path d="M{cx - 8} {y} L{cx - 4} {y - h * .5:.0f} L{cx + 6} {y - h * .5:.0f} L{cx + 10} {y}Z" fill="{col}"/>'
    if palmas:
        for cx in (150, 640, 940):
            g += f'<path d="M{cx} {y} L{cx + 3} {y - 150}" stroke="{col}" stroke-width="7"/>' + "".join(f'<path d="M{cx + 3} {y - 150} q{a * 1.2:.0f} {-34 + abs(a) * .3:.0f} {a * 2:.0f} {abs(a) * .5 + 12:.0f}" stroke="{col}" stroke-width="9" fill="none" stroke-linecap="round"/>' for a in (-52, -28, 0, 28, 52))
    return g + '</g>'

def BG_CIENAGA(p, moon_xy=(800, 560, 96), horizon=1020, seed=3, pal="night", mx=None, stars_n=80, lilies=True, mangle=True, fogy=(1000, 1160), far=True, warm=False):
    """ciénaga del Magdalena de noche: cielo, luna, línea de árboles, agua verdosa con reflejo, buchones y mangle. Clases: -far -refl -waves -bu -mg"""
    s = defs(p, pal) + sky(p, pal) + stars(p, seed, stars_n, 760)
    if moon_xy: s += moon(p, *moon_xy)
    s += wisps(p, seed + 9, [300, 440, 640], "#c08a5a" if pal == "amber" else "#7dc0b0", .12)
    am = (pal == "amber")
    if far: s += SILU_FAR(p, horizon, seed + 1, *(("#1c120d", "#5a3a22") if am else ()))
    s += WATER(p, horizon, *(("#1b130f", "#5a3c26") if am else ("#041214", "#0f3a3e")), mx if mx is not None else (moon_xy[0] if moon_xy else None), 200)
    if lilies:
        r = R(seed + 5)
        for k in range(5): s += buchon(p, r.randint(80, 1000), horizon + 150 + k * 90 + r.randint(-20, 20), r.uniform(.8, 1.4) + k * .12)
    if mangle: s += manglar(p, -40, horizon + 90, 1.35) + manglar(p, 1120, horizon + 90, 1.15)
    s += fog(p, list(fogy), .16, "#e8c090" if am else "#a8d8d0")
    return s
# =========================================================== ESCENAS 1-9 · gancho, el pueblo, el pescador
# ---------------------------------------------------------------- 1 · si en el río ves un caimán con cabeza de hombre… (cruza el río de noche)
def s01():
    p = "s01"; d = DUR[p]
    s = BG_CIENAGA(p, (790, 600, 96), 1000, 3, mx=790)
    rig = (f'<ellipse cx="-30" cy="-34" rx="450" ry="11" fill="none" stroke="#dff0ff" stroke-opacity=".35" stroke-width="3"/>'
           + caiman("c1", p, 0, 0, 1.25, 1, "night", head="human", state="calm", sub=-28) + estela(p, 370, -32, 1.25, "wk1"))
    s += MV("c1", rig) + fireflies(p, 8, 5, 1100, 1750)
    js = CAM(p, 1.0, 1.12, 0, -10, 0, -26) + FOG(p, 120) + SHIM(p) + PAR(p, "far", -16, 16)
    js += MOVE("c1", -20, 600, 0, d, 1470, 1462, ease="sine.inOut") + FT("#c1-tail", {"rotation": -3, "svgOrigin": "0 0"}, {"rotation": 3, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += BLINK("c1-hh", [1.1, 2.6]) + FT(f".{p}-wk1", {"opacity": .2}, {"opacity": .8, "duration": 1.2, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, 0)
    js += FIRE(p, 8) + FT(f".{p}-bu", {"x": -8}, {"x": 8, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 2 · no te acerques a la orilla (el Hombre Caimán asoma de frente)
def s02():
    p = "s02"; d = DUR[p]
    s = BG_CIENAGA(p, (830, 670, 82), 1000, 4, mx=830)
    s += MV("h2", hc_busto("h2", p, 0, 0, 1, 1, "night", "blank"))
    s += '<path d="M-40 1640 Q140 1622 320 1640 T680 1640 T1040 1640 L1120 1640 L1120 1960 L-40 1960Z" fill="#05181b"/><path d="M-40 1640 Q140 1622 320 1640 T680 1640 T1040 1640" stroke="#bfe8e0" stroke-opacity=".4" stroke-width="4" fill="none"/>'
    s += RINGS_SVG(p, 540, 1646, 3, "#cfe8e8", "ring", 3)
    html, css = TITLE2(p, "NO TE ACERQUES", "AL RÍO", 292, 112, "#f6f1de", "#9ff0c0")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -22) + FOG(p, 100) + SHIM(p) + MOVE("h2", 540, 540, 0, 1.0, 1700, 1640, 1.5, 1.5, "power2.out") + BLINK("h2-hh", [1.5])
    js += RINGS_JS(p, 540, 1646, .2, 3, .5, 2.2, 2.6, .4, "ring", 1.0) + TIN(f"#{p}-t", T(p, 0, 11, -.15), d - .5)
    js += FT("#h2-hh-head", {"rotation": -2, "svgOrigin": "0 40"}, {"rotation": 2, "duration": 2.4, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · en los pueblos del Magdalena (caserío ribereño de noche)
def s03():
    p = "s03"; d = DUR[p]
    s = BG_CIENAGA(p, (250, 640, 88), 1000, 5, mx=250, mangle=False, fogy=(1010, 1200))
    for x, sc_, lit in ((250, .46, False), (600, .38, True), (870, .5, True)):
        s += rancho(p, x, 1040, sc_, lit, "#3a4a3e", "#1f2f27", "#16231d", int(x))
    s += smoke(p, 600, 905, 3, "smk", "#9fb8b0", 9, .5)
    s += manglar(p, 1130, 1130, 1.1) + manglar(p, -50, 1160, 1.2)
    s += MV("k1", canoe("k1", p, 0, 0, 1.0, 1, "night", fisher=False, lamp=True, rod=False)) + MV("k2", canoe("k2", p, 0, 0, 1.0, 1, "night", fisher=True, lamp=True, rod=True, hat=True))
    s += '<ellipse cx="540" cy="1560" rx="300" ry="26" fill="#ffd77a" opacity=".1"/>' + fireflies(p, 8, 5, 1100, 1750)
    html, css, tj = NOMBRE(p, "RÍO MAGDALENA", 300, 108, "#cfeee0", .15, d - .5)
    js = CAM(p, 1.0, 1.1, 0, -12, 0, -24) + FOG(p, 120) + SHIM(p) + PAR(p, "far", -14, 14) + FIRE(p, 8) + tj
    js += MOVE("k1", 280, 360, 0, d, 1490, 1490, .8, .8) + MOVE("k2", 800, 740, 0, d, 1620, 1620, 1.0, 1.0)
    js += FT(f".{p}-smk", {"y": 0, "opacity": 0}, {"y": -90, "opacity": .8, "duration": 1.3, "stagger": .4, "ease": "sine.out", "repeat": 1}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · cuentan del Hombre Caimán (cruza el río, de izquierda a derecha en el reflejo de la luna)
def s04():
    p = "s04"; d = DUR[p]
    s = BG_CIENAGA(p, (860, 800, 90), 1000, 6, mx=860)
    rig = (f'<ellipse cx="30" cy="-34" rx="450" ry="11" fill="none" stroke="#dff0ff" stroke-opacity=".35" stroke-width="3"/>'
           + caiman("c4", p, 0, 0, 1.25, -1, "night", head="human", state="calm", sub=-28) + estela(p, -370, -32, 1.25, "wk4", "#dff0ff", -1))
    s += MV("c4", rig)
    html, css = TITLE2(p, "EL HOMBRE", "CAIMÁN", 292, 150, "#f6f1de", "#9ff0c0")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + FOG(p, 120) + SHIM(p) + MOVE("c4", 1180, 560, 0, d, 1500, 1494, ease="sine.inOut") + FT("#c4-tail", {"rotation": 4, "svgOrigin": "0 0"}, {"rotation": -4, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += BLINK("c4-hh", [.7, 1.8]) + TIN(f"#{p}-t", .15, d - .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · fue un pescador de Plato (la canoa con farol)
def s05():
    p = "s05"; d = DUR[p]
    s = BG_CIENAGA(p, (240, 640, 86), 1000, 7, mx=240, lilies=True)
    s += f'<ellipse cx="560" cy="1570" rx="330" ry="30" fill="#ffd77a" opacity=".16"/><ellipse cx="640" cy="1590" rx="150" ry="14" fill="#ffd77a" opacity=".22"/>'
    s += fireflies(p, 8, 7, 1100, 1750) + MV("k5", canoe("k5", p, 0, 0, 1.0, 1, "night", fisher=True, lamp=True, rod=True, hat=True, look="front"))
    html, css, tj = NOMBRE(p, "PLATO", 300, 150, "#ffcf6e", .5, d - .45)
    js = CAM(p, 1.05, 1.15, 0, 0, 0, -24) + FOG(p, 100) + SHIM(p) + PAR(p, "far", -12, 12) + tj + FIRE(p, 8)
    js += MOVE("k5", 520, 560, 0, d, 1590, 1586, 1.65, 1.65) + FT("#k5", {"rotation": -1.4, "svgOrigin": "0 0"}, {"rotation": 1.4, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT("#k5-rod", {"rotation": -2, "svgOrigin": "34 -44"}, {"rotation": 3, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + BLINK("k5f", [.9])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · de esos que siempre quieren ver de más (primer plano: ojos curiosos)
def s06():
    p = "s06"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 8, 60, 700) + f'<rect x="-40" y="700" width="1160" height="1300" fill="#071a1c"/>' + reeds(p, 1920, 22, 9, "#030a0c", (500, 900))
    s += f'<circle cx="540" cy="900" r="520" fill="url(#{p}-lamp)" opacity=".55"/>'
    s += MV("g6", PES("g6", p, 0, 0, 1.0, "front", "surprised", "amber", hat=True, look=0))
    s += reeds(p, 1920, 10, 12, "#02070a", (300, 520), 0, 300) + reeds(p, 1920, 10, 14, "#02070a", (300, 520), 780, 1080)
    html, css, tj = NOMBRE(p, "CURIOSO", 300, 150, "#ffcf6e", T(p, 2, 8, -.2), d - .45)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -14) + REEDS(p, 1.2) + tj + MOVE("g6", 540, 540, 0, d, 1350, 1350, 2.0, 2.0)
    js += FT("#g6-eyes", {"x": -8}, {"x": 8, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + FT("#g6-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 4, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + BLINK("g6", [1.2])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · le gustaba espiar (asoma entre los juncos)
def s07():
    p = "s07"; d = DUR[p]
    s = BG_CIENAGA(p, (860, 700, 80), 1000, 9, mx=860, mangle=False, lilies=False)
    s += ojos_h(p, "o7", 540, 1480, 1.45, "calm", 0) + f'<rect x="-40" y="1530" width="1160" height="700" fill="#050f0c"/>' + reeds(p, 1960, 18, 3, "#040b09", (540, 980))
    s += reeds(p, 1960, 14, 5, "#02070a", (420, 860), 0, 460) + reeds(p, 1960, 14, 6, "#02070a", (420, 860), 620, 1080)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -18) + FOG(p, 90) + SHIM(p) + REEDS(p, 1.4)
    js += FT("#o7-pos", {"y": 1480 + 150}, {"y": 1480, "duration": .7, "ease": "power2.out"}, 0) + FT("#o7-eyes", {"x": -7}, {"x": 9, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, .4) + BLINK("o7", [1.1], 0, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · las mujeres que se bañaban en el río (lo que ve entre los juncos)
def s08():
    p = "s08"; d = DUR[p]
    s = BG_CIENAGA(p, (540, 640, 100), 1000, 10, mx=540, mangle=False, lilies=False, fogy=(1000, 1100))
    mu = [("w1", 290, 1290, 1.35, "long"), ("w2", 560, 1230, 1.1, "bun"), ("w3", 810, 1330, 1.5, "braid")]
    for i, x, y, sc_, hs in mu: s += banista(i, p, x, y, sc_, 1, "night", "#1a1410", hs)
    s += batea(160, 1360, .9, -8) + batea(930, 1420, .8, 5)
    s += f'<path d="M0 0 H1080 V1920 H0Z M540 1010 m-470 0 a470 470 0 1 0 940 0 a470 470 0 1 0 -940 0Z" fill="#010605" fill-rule="evenodd" opacity=".92"/>'
    s += reeds(p, 1960, 12, 15, "#010504", (700, 1100), 0, 260) + reeds(p, 1960, 12, 16, "#010504", (700, 1100), 820, 1080)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FOG(p, 80) + SHIM(p) + REEDS(p, 1.2)
    for k, (i, x, y, sc_, hs) in enumerate(mu):
        js += FT(f"#{i}b-aR", {"rotation": 40, "svgOrigin": "0 0"}, {"rotation": 160, "duration": .7 + k * .12, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, k * .15)
        js += FT(f"#{i}b-aL", {"rotation": -30, "svgOrigin": "0 0"}, {"rotation": -120, "duration": .9 + k * .1, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, k * .1) + FT(f"#{i}b-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 4, "duration": 1.0 + k * .2, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
        js += BLINK(f"{i}b", [.5 + k * .4])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · para que nadie lo viera, buscó a un brujo (camino al rancho del brujo)
def s09():
    p = "s09"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 11, 70, 800) + moon(p, 180, 660, 70)
    s += SILU_FAR(p, 1060, 12) + f'<rect x="-40" y="1060" width="1160" height="900" fill="#06140f"/>' + path_road(1060, "#1a2a1c", "#243a26", 60)
    s += manglar(p, 60, 1180, 1.4) + manglar(p, 1060, 1230, 1.3) + rancho(p, 770, 1210, .8, True, "#3a4a3e", "#1f2f27", "#16231d", 3) + smoke(p, 800, 930, 3, "smk", "#cfd8d0", 10, .6)
    s += "".join(calavera(x, y, sc_, r) for x, y, sc_, r in ((660, 1010, .5, 8), (905, 1030, .42, -10))) + hueso(560, 1020, .6, 70)
    s += MV("g9", PES("g9", p, 0, 0, 1.0, "side", "scared", "night", hat=True)) + fog(p, [1100, 1300], .16, "#a8d8d0") + fireflies(p, 10, 6, 1000, 1700)
    html, css, tj = NOMBRE(p, "EL BRUJO", 300, 130, "#ffcf6e", T(p, 4, 5, -.1), d - .5)
    js = CAM(p, 1.0, 1.14, 0, -40, 0, -40) + FOG(p, 120) + PAR(p, "far", -14, 14) + FIRE(p, 10) + tj + SWAY(f".{p}-mg", .8, d, "540 1700")
    js += MOVE("g9", 140, 470, 0, d, 1700, 1680, 1.05, .85) + STEP("g9", 0, d, .8, 14, ("aL", "aR"), 4)
    js += FT(f".{p}-smk", {"y": 0, "opacity": 0}, {"y": -90, "opacity": .8, "duration": 1.3, "stagger": .4, "ease": "sine.out", "repeat": 1}, 0)
    return wrap(p, s, js, html, css)

# =========================================================== ESCENAS 10-24 · el brujo, la transformación, las gotas
def ORILLA(p, y=1500, col="#1b2417", hl="#33432b", seed=2):
    """orilla de barro en primer plano (borde ondulado en y, huellas de barro)"""
    r = R(seed); g = f'<path d="M-40 {y} Q200 {y - 30} 460 {y - 6} T900 {y - 18} T1120 {y - 4} L1120 1960 L-40 1960Z" fill="{col}"/>'
    g += f'<path d="M-40 {y} Q200 {y - 30} 460 {y - 6} T900 {y - 18} T1120 {y - 4}" stroke="{hl}" stroke-width="5" fill="none"/>'
    for k in range(14): g += f'<ellipse cx="{r.randint(0, 1080)}" cy="{r.randint(y + 40, 1900)}" rx="{r.randint(30, 90)}" ry="{r.randint(5, 12)}" fill="#000" opacity=".22"/>'
    return g

def CHOZA(p, seed=3):
    """interior de la choza del brujo: tablas, estante con frascos, calaveras y hierbas colgadas"""
    s = defs(p, "amber") + '<rect width="1080" height="1920" fill="#2a1a10"/>' + "".join(f'<rect x="{x}" y="0" width="3" height="1920" fill="#000" opacity=".3"/>' for x in range(0, 1080, 90))
    s += '<rect x="0" y="1580" width="1080" height="340" fill="#160d07"/><rect x="0" y="1576" width="1080" height="8" fill="#000" opacity=".35"/>'
    s += '<rect x="40" y="800" width="470" height="14" fill="#4a2e1c"/><rect x="600" y="930" width="440" height="14" fill="#4a2e1c"/>'
    for k, (x, col) in enumerate(((95, "#7fe05a"), (180, "#d84a4a"), (265, "#6ac8ff"), (350, "#e8c84a"), (435, "#b48ae0"))): s += frasco(f"{p}sh{k}", p, x, 800, .4, 0, col, False, None)
    s += calavera(690, 912, .75, 0) + calavera(930, 902, .55, 6) + hueso(800, 925, .6, 20) + frasco(f"{p}sh9", p, 860, 930, .38, 0, "#7fe05a", False)
    for k, x in enumerate((120, 330, 560, 780, 990)): s += f'<path d="M{x} 280 q{(-1) ** k * 14} 70 0 150" stroke="#5a7a3a" stroke-width="4" fill="none"/>' + "".join(f'<ellipse cx="{x + (-1) ** k * 8 * (j % 2)}" cy="{330 + j * 28}" rx="11" ry="5" fill="#4a6a2a" opacity=".85"/>' for j in range(4))
    return s

def AMBIENTE_BRUJO(p, d, fx=(250, 620)):
    """luz de vela parpadeante sobre la choza"""
    return LIGHT(p, fx[0], fx[1], 640, "fl", .5), FLK(f".{p}-fl", d, .55, 1.0, .11, 4)

# ---------------------------------------------------------------- 10 · el brujo le dio dos frascos
def s10():
    p = "s10"; d = DUR[p]
    s = CHOZA(p, 3) + MV("g10", PES("g10", p, 0, 0, 1.0, "back", "calm", "amber", hat=True)) + MV("b10", brujo("b10", p, 0, 0, 1.0, 1, "amber", "front", "calm", True))
    s += MV("fx1", frasco("fx1b", p, 0, 0, 1.0, 0, "#7fe05a", True, "caiman")) + MV("fx2", frasco("fx2b", p, 0, 0, 1.0, 0, "#6ac8ff", True, "hombre"))
    lg, lk = AMBIENTE_BRUJO(p, d); s += lg
    html, css, tj = NOMBRE(p, "DOS FRASCOS", 300, 124, "#ffcf6e", T(p, 5, 4, -.12), d - .5)
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -16) + lk + tj + MOVE("g10", 230, 250, 0, d, 1720, 1720, 1.55, 1.55) + MOVE("b10", 760, 740, 0, d, 1730, 1730, 1.8, 1.8)
    js += BLINK("b10", [1.0]) + TALK("b10", d, .2) + FT("#b10-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 78, "duration": .7, "ease": "power2.out", "immediateRender": False}, T(p, 5, 3, -.5))
    js += MOVE("fx1", 450, 430, T(p, 5, 4, -.05), d, 1410, 1380, .3, .9, "back.out(2)") + MOVE("fx2", 600, 600, T(p, 5, 4, .1), d, 1410, 1380, .3, .9, "back.out(2)")
    js += FT("#fx1-mv", {"opacity": 0}, {"opacity": 1, "duration": .2}, T(p, 5, 4, -.05)) + FT("#fx2-mv", {"opacity": 0}, {"opacity": 1, "duration": .2}, T(p, 5, 4, .1))
    js += FT("#fx1b-gl", {"opacity": .2}, {"opacity": .5, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + FT("#fx2b-gl", {"opacity": .2}, {"opacity": .5, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · uno lo volvía caimán (el frasco verde)
def s11():
    p = "s11"; d = DUR[p]
    s = CHOZA(p, 3) + glowc(p, 540, 1300, 560, "#7fe05a", .55, 1) + MV("fz", frasco("fz1", p, 0, 0, 1.0, 0, "#7fe05a", True, "caiman", .66))
    s += "".join(f'<circle class="{p}-bub" cx="{300 + k * 90}" cy="1500" r="{9 + (k % 3) * 4}" fill="#e8ffd0" opacity="0"/>' for k in range(7))
    lg, lk = AMBIENTE_BRUJO(p, d, (540, 1250)); s += lg
    html, css, tj = NOMBRE(p, "CAIMÁN", 300, 150, "#9ff0c0", .8, d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + lk + tj + MOVE("fz", 540, 540, 0, d, 1590, 1590, 2.6, 2.75, "none") + FT("#fz1-liq", {"y": -4}, {"y": 4, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0)
    js += FT("#fz1-gl", {"opacity": .25}, {"opacity": .6, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, 0) + FT(f".{p}-bub", {"y": 0, "opacity": 0}, {"y": -330, "opacity": .85, "duration": 1.1, "stagger": .18, "ease": "sine.out", "immediateRender": False}, .2)
    js += FT("#fz1", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 12 · y el otro, hombre (los dos frascos; el azul se enciende)
def s12():
    p = "s12"; d = DUR[p]
    s = CHOZA(p, 3) + glowc(p, 700, 1330, 520, "#6ac8ff", .5, 1)
    s += MV("fz", frasco("fz1", p, 0, 0, 1.0, 0, "#7fe05a", True, "caiman", .66)) + MV("fw", frasco("fw1", p, 0, 0, 1.0, 0, "#6ac8ff", True, "hombre", .66))
    lg, lk = AMBIENTE_BRUJO(p, d, (700, 1300)); s += lg
    html, css, tj = NOMBRE(p, "HOMBRE", 300, 150, "#9fd8ff", .8, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + lk + tj + MOVE("fz", 330, 300, 0, d, 1560, 1560, 1.9, 1.7) + MOVE("fw", 740, 760, 0, d, 1580, 1580, 2.1, 2.5)
    js += FT("#fw1-gl", {"opacity": .2}, {"opacity": .75, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, 0) + FT("#fz1-gl", {"opacity": .4}, {"opacity": .12, "duration": 1.2, "ease": "none"}, 0)
    js += FT("#fw1-liq", {"y": -4}, {"y": 4, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 13 · una noche, un amigo le… (los dos hombres en la orilla)
def DUO(p, seed, moon=(890, 820, 80)):
    s = BG_CIENAGA(p, moon, 1000, seed, mx=moon[0], mangle=False, lilies=True, fogy=(1000, 1120)) + ORILLA(p, 1500, seed=seed)
    return s

def s13():
    p = "s13"; d = DUR[p]
    s = DUO(p, 13)
    s += MV("pe", PES("pe", p, 0, 0, 1.0, "side", "calm", "night", hat=True, flip=-1)) + MV("am", AMI("am", p, 0, 0, 1.0, "side", "calm", "night", hat=True))
    s += MV("fr", frasco("fr1", p, 0, 0, 1.0, 0, "#7fe05a", True, "caiman", .66))
    html, css = TITLE2(p, "UNA", "NOCHE", 292, 150, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -14) + FOG(p, 100) + SHIM(p) + PAR(p, "far", -12, 12) + TIN(f"#{p}-t", .1, d - .5)
    js += MOVE("pe", 730, 730, 0, d, 1690, 1690, 1.35, 1.35) + MOVE("am", 330, 330, 0, d, 1690, 1690, 1.35, 1.35) + MOVE("fr", 480, 480, 0, d, 1500, 1500, .55, .55)
    js += PBREATH("pe", d, 4) + PBREATH("am", d, 4) + BLINK("pe", [.8]) + BLINK("am", [1.1]) + FT("#fr1-gl", {"opacity": .25}, {"opacity": .5, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT("#am-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -35, "duration": .6, "ease": "power2.out", "immediateRender": False}, .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · le roció el primero (la poción en el aire)
def s14():
    p = "s14"; d = DUR[p]
    s = DUO(p, 13)
    s += MV("pe", PES("pe", p, 0, 0, 1.0, "side", "surprised", "night", hat=True, flip=-1)) + MV("am", AMI("am", p, 0, 0, 1.0, "side", "calm", "night", hat=True))
    s += MV("fr", frasco("fr1", p, 0, 0, 1.0, 0, "#7fe05a", True, "caiman", .5)) + rastro_gotas(p, 14, 460, 700, 1240, 1420, 21, "#7fe05a", "gt") + nube_p(p, 700, 1330, 10, 5, "#8fe86a", "np", 40, 110, 130)
    js = CAM(p, 1.15, 1.0, 40, 0, 0, 0) + FOG(p, 80) + SHIM(p) + MOVE("pe", 730, 730, 0, d, 1690, 1690, 1.35, 1.35) + MOVE("am", 330, 330, 0, d, 1690, 1690, 1.35, 1.35) + BLINK("pe", [1.0])
    js += MOVE("fr", 500, 520, 0, d, 1470, 1440, .65, .65) + FT("#fr1", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 75, "duration": .35, "ease": "power2.out"}, .15)
    js += FT("#am-aR", {"rotation": -40, "svgOrigin": "0 0"}, {"rotation": -78, "duration": .3, "ease": "power2.out", "immediateRender": False}, .1)
    js += FT(f".{p}-gt", {"x": 0, "y": 0, "opacity": 0, "scale": .5}, {"x": 190, "y": 40, "opacity": 1, "scale": 1.1, "duration": .55, "stagger": .035, "ease": "power1.out", "immediateRender": False}, .3)
    js += FT(f".{p}-gt", {"opacity": 1}, {"opacity": 0, "duration": .3, "stagger": .035, "immediateRender": False}, .75)
    js += FT(f".{p}-np", {"scale": .3, "opacity": 0}, {"scale": 1.5, "opacity": .55, "duration": .9, "stagger": .05, "ease": "power2.out", "immediateRender": False}, .65) + SHAKE(p, .65, 6, 4, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · y el pescador se volvió… (la bruma lo envuelve y crece el caimán)
def s15():
    p = "s15"; d = DUR[p]
    s = DUO(p, 13) + MV("am", AMI("am", p, 0, 0, 1.0, "side", "scared", "night", hat=True))
    s += MV("pe", PES("pe", p, 0, 0, 1.0, "side", "scared", "night", hat=True, flip=-1)) + MV("cc", caiman("cc", p, 0, 0, 1.0, -1, "night", head="caiman", sub=None))
    s += nube_p(p, 700, 1450, 12, 8, "#8fe86a", "np", 70, 150, 190) + nube_p(p, 700, 1560, 7, 9, "#c8ffb0", "nq", 50, 110, 160) + rastro_gotas(p, 10, 560, 860, 1300, 1560, 31, "#c8ffb0", "gt")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FOG(p, 80) + SHIM(p) + MOVE("am", 330, 300, 0, d, 1690, 1690, 1.35, 1.35) + MOVE("pe", 730, 730, 0, d, 1690, 1740, 1.35, .9) + SHAKE(p, .1, 8, 6, .05)
    js += FT("#pe", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 10, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + FT("#pe-mv", {"opacity": 1}, {"opacity": 0, "duration": .5, "ease": "power1.in", "immediateRender": False}, .6)
    js += MOVE("cc", 790, 800, 0, d, 1690, 1690, .25, .85, "power2.out") + FT("#cc-mv", {"opacity": 0}, {"opacity": 1, "duration": .6, "ease": "power1.out", "immediateRender": False}, .65)
    js += FT(f".{p}-np", {"scale": .3, "opacity": 0}, {"scale": 1.7, "opacity": .6, "duration": .8, "stagger": .06, "ease": "power2.out", "immediateRender": False}, .1) + FT(f".{p}-np", {"opacity": .6}, {"opacity": 0, "duration": .7, "stagger": .05, "immediateRender": False}, 1.0)
    js += FT(f".{p}-nq", {"scale": .3, "opacity": 0}, {"scale": 1.4, "opacity": .5, "duration": .7, "stagger": .08, "ease": "power2.out", "immediateRender": False}, .5) + FT(f".{p}-nq", {"opacity": .5}, {"opacity": 0, "duration": .6, "stagger": .06, "immediateRender": False}, 1.2)
    js += FT(f".{p}-gt", {"y": 0, "opacity": 0}, {"y": -300, "opacity": 1, "duration": 1.0, "stagger": .07, "ease": "sine.out", "immediateRender": False}, .15)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · un enorme caimán (ruge ante el amigo)
def s16():
    p = "s16"; d = DUR[p]
    s = BG_CIENAGA(p, (880, 800, 84), 1000, 14, mx=880, mangle=False) + ORILLA(p, 1500, seed=14)
    s += MV("cc", caiman("cc", p, 0, 0, 1.0, -1, "night", head="caiman")) + MV("am", AMI("am", p, 0, 0, 1.0, "side", "scared", "night", hat=True))
    html, css = TITLE2(p, "ENORME", "CAIMÁN", 292, 150, "#f6f1de", "#ff6a4a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 90) + SHIM(p) + SHAKE(p, .1, 12, 8, .05) + TIN(f"#{p}-t", .15, d - .45)
    js += MOVE("cc", 900, 820, 0, d, 1650, 1650, 1.3, 1.4, "power1.out") + FT("#cc-jaw", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 22, "duration": .35, "ease": "power2.out", "yoyo": True, "repeat": 3}, .35)
    js += MOVE("am", 190, 110, 0, d, 1690, 1690, 1.15, 1.15) + FT("#am-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 130, "duration": .3, "ease": "power2.out", "immediateRender": False}, .2) + BLINK("am", [.9])
    js += FT("#cc-tail", {"rotation": -3, "svgOrigin": "0 0"}, {"rotation": 3, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 17 · debía rociarle el segundo (el amigo con el frasco azul; el monstruo detrás)
def s17():
    p = "s17"; d = DUR[p]
    s = BG_CIENAGA(p, (200, 700, 78), 1000, 15, mx=200, mangle=False) + ORILLA(p, 1540, seed=15)
    s += MV("cc", caiman("cc", p, 0, 0, 1.0, -1, "night", head="caiman")) + MV("am", AMI("am", p, 0, 0, 1.0, "front", "scared", "night", hat=True))
    s += MV("fb", frasco("fb1", p, 0, 0, 1.0, 0, "#6ac8ff", True, "hombre", .66))
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -16) + FOG(p, 90) + SHIM(p) + MOVE("cc", 1010, 960, 0, d, 1640, 1640, 1.5, 1.6) + FT("#cc-eyes", {"opacity": .5}, {"opacity": 1, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0)
    js += MOVE("am", 470, 470, 0, d, 1720, 1720, 1.55, 1.55) + BLINK("am", [1.1, 2.1]) + PBREATH("am", d, 4, .5) + ARMS("am", -38, 38)
    js += MOVE("fb", 540, 540, 0, d, 1520, 1520, .85, .85) + FT("#fb1", {"x": -3}, {"x": 3, "duration": .06, "ease": "none", "yoyo": True, "repeat": 40}, .3) + FT("#fb1-gl", {"opacity": .25}, {"opacity": .6, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · pero al ver al monstruo… (el rostro del amigo, aterrado)
def s18():
    p = "s18"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 16, 60, 800) + '<rect x="-40" y="1000" width="1160" height="1000" fill="#0a1a1e"/>'
    s += MV("cc", caiman("cc", p, 0, 0, 1.0, -1, "night", head="caiman", shadow=False)) + MV("am", AMI("am", p, 0, 0, 1.0, "front", "scared", "night", hat=True))
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + MOVE("cc", 1100, 960, 0, d, 1520, 1520, 2.6, 2.9, "power1.in") + FT("#cc-jaw", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 26, "duration": d, "ease": "power1.in"}, 0)
    js += MOVE("am", 440, 440, 0, d, 1400, 1400, 2.2, 2.2) + BLINK("am", [.8]) + FT("#am-eyes", {"x": -2}, {"x": 2, "duration": .05, "ease": "none", "yoyo": True, "repeat": 20}, 0) + SHAKE(p, .2, 6, 6, .04)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · se asustó (tropieza hacia atrás, se le resbala el frasco)
def s19():
    p = "s19"; d = DUR[p]
    s = BG_CIENAGA(p, (200, 700, 78), 1000, 15, mx=200, mangle=False) + ORILLA(p, 1540, seed=15)
    s += MV("cc", caiman("cc", p, 0, 0, 1.0, -1, "night", head="caiman")) + MV("am", AMI("am", p, 0, 0, 1.0, "front", "scared", "night", hat=True)) + MV("fb", frasco("fb1", p, 0, 0, 1.0, 0, "#6ac8ff", True, "hombre", .66))
    js = CAM(p, 1.1, 1.0, 0, 0, 0, 0) + FOG(p, 90) + SHIM(p) + MOVE("cc", 960, 900, 0, d, 1640, 1640, 1.6, 1.7) + FT("#cc-jaw", {"rotation": 24, "svgOrigin": "0 0"}, {"rotation": 4, "duration": .5, "ease": "power2.out", "yoyo": True, "repeat": 2}, 0)
    js += MOVE("am", 470, 300, 0, d, 1720, 1740, 1.55, 1.55, "power2.out") + FT("#am-sc", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -16, "duration": .5, "ease": "power2.out", "immediateRender": False}, 0)
    js += FT("#am-aL", {"rotation": 20, "svgOrigin": "0 0"}, {"rotation": 130, "duration": .3, "ease": "power2.out", "immediateRender": False}, 0) + FT("#am-aR", {"rotation": -20, "svgOrigin": "0 0"}, {"rotation": -140, "duration": .3, "ease": "power2.out", "immediateRender": False}, 0)
    js += MOVE("fb", 520, 400, 0, d, 1520, 1600, .85, .85, "power1.in") + FT("#fb1", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -50, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 20 · el frasco cayó al agua (chapoteo y anillos; queda flotando con su brillo)
def s20():
    p = "s20"; d = DUR[p]
    s = BG_CIENAGA(p, (330, 700, 86), 1000, 17, mx=330, mangle=False, lilies=False)
    s += MV("fl", frasco("fl1", p, 0, 0, 1.0, 0, "#6ac8ff", True, "hombre", .66)) + RINGS_SVG(p, 640, 1470, 4, "#dff0ff", "ring", 4)
    s += '<path d="M-40 1474 Q140 1456 320 1474 T680 1474 T1040 1474 L1120 1474 L1120 1960 L-40 1960Z" fill="#05181b" opacity=".92"/><path d="M-40 1474 Q140 1456 320 1474 T680 1474 T1040 1474" stroke="#bfe8e0" stroke-opacity=".45" stroke-width="4" fill="none"/>'
    s += rastro_gotas(p, 10, 600, 690, 1400, 1470, 41, "#9fe4ff", "gt")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -24) + FOG(p, 100) + SHIM(p) + MOVE("fl", 640, 640, 0, .5, 1090, 1458, 1.1, 1.1, "power2.in") + FT("#fl1", {"rotation": -80, "svgOrigin": "0 0"}, {"rotation": 140, "duration": .5, "ease": "none"}, 0)
    js += FT("#fl-mv", {"y": 1458}, {"y": 1472, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 3, "immediateRender": False}, .5) + FT("#fl1-gl", {"opacity": .35}, {"opacity": .8, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, .5)
    js += RINGS_JS(p, 640, 1474, .5, 4, .22, 1.6, 4.5, .6, "ring", 1.0) + FT(f".{p}-gt", {"y": 0, "opacity": 0}, {"y": -140, "opacity": 1, "duration": .5, "stagger": .02, "ease": "power2.out", "immediateRender": False}, .5) + FT(f".{p}-gt", {"opacity": 1}, {"opacity": 0, "duration": .4, "stagger": .02, "immediateRender": False}, .85) + SHAKE(p, .5, 8, 4, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · solo unas gotas… (salpican hacia la cabeza del caimán)
def s21():
    p = "s21"; d = DUR[p]
    s = BG_CIENAGA(p, (840, 700, 80), 1000, 18, mx=840, mangle=False) + ORILLA(p, 1560, seed=18)
    s += MV("cc", caiman("cc", p, 0, 0, 1.0, 1, "night", head="caiman")) + rastro_gotas(p, 9, 120, 300, 1380, 1540, 51, "#9fe4ff", "gt") + nube_p(p, 220, 1440, 5, 6, "#bfe8ff", "np", 40, 80, 100)
    js = CAM(p, 1.05, 1.15, 0, -14, 0, -14) + FOG(p, 90) + SHIM(p) + MOVE("cc", -10, 10, 0, d, 1600, 1600, 1.7, 1.75) + FT("#cc-eyes", {"opacity": .6}, {"opacity": 1, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0)
    for k in range(9): js += FT(f".{p}-gt:nth-child({k + 1})", {"x": 0, "y": 0, "opacity": 0, "scale": .5}, {"x": 250 + k * 22, "y": -150 - (k % 3) * 60, "opacity": 1, "scale": 1.0, "duration": .7, "ease": "sine.out", "immediateRender": False}, .15 + k * .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · …le tocaron la cabeza (la cabeza cambia: del caimán al hombre)
def s22():
    p = "s22"; d = DUR[p]
    s = BG_CIENAGA(p, (840, 700, 80), 1000, 18, mx=840, mangle=False) + ORILLA(p, 1560, seed=18)
    s += MV("ca", caiman("ca", p, 0, 0, 1.0, 1, "night", head="caiman", shadow=False)) + MV("cb", caiman("cb", p, 0, 0, 1.0, 1, "night", head="human", state="surprised"))
    s += glowc(p, 560, 1330, 300, "#9fe4ff", 0, 1, "pf") + nube_p(p, 560, 1340, 8, 7, "#9fe4ff", "np", 50, 110, 120) + rastro_gotas(p, 7, 480, 660, 1260, 1340, 61, "#9fe4ff", "gt")
    js = CAM(p, 1.15, 1.2, 0, -14, 0, -10) + FOG(p, 90) + SHIM(p) + MOVE("ca", -10, -10, 0, d, 1600, 1600, 1.7, 1.7) + MOVE("cb", -10, -10, 0, d, 1600, 1600, 1.7, 1.7) + FT("#cb-mv", {"opacity": 0}, {"opacity": 1, "duration": .55, "ease": "power1.inOut", "immediateRender": False}, 1.1)
    js += FT("#ca-mv", {"opacity": 1}, {"opacity": 0, "duration": .45, "ease": "power1.in", "immediateRender": False}, 1.25) + FT(f".{p}-pf", {"opacity": 0}, {"opacity": .45, "duration": .5, "ease": "power2.out", "yoyo": True, "repeat": 1, "immediateRender": False}, .7)
    js += FT(f".{p}-np", {"scale": .3, "opacity": 0}, {"scale": 1.5, "opacity": .28, "duration": .9, "stagger": .05, "ease": "power2.out", "immediateRender": False}, .7) + FT(f".{p}-np", {"opacity": .28}, {"opacity": 0, "duration": .6, "stagger": .05, "immediateRender": False}, 1.5)
    js += FT(f".{p}-gt", {"x": -80, "y": -20, "opacity": 0}, {"x": 0, "y": 40, "opacity": 1, "duration": .35, "stagger": .05, "ease": "power1.in", "immediateRender": False}, .1) + FT(f".{p}-gt", {"opacity": 1}, {"opacity": 0, "duration": .2, "stagger": .05, "immediateRender": False}, .6) + SHAKE(p, .75, 8, 6, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 23 · quedó con cuerpo de caimán (el cuerpo entero con cabeza de hombre)
def s23():
    p = "s23"; d = DUR[p]
    s = BG_CIENAGA(p, (230, 760, 80), 1000, 19, mx=230, mangle=False) + ORILLA(p, 1540, seed=19)
    s += MV("cm", caiman("cm", p, 0, 0, 1.0, 1, "night", head="human", state="sad"))
    html, css = TITLE2(p, "CUERPO DE", "CAIMÁN", 292, 124, "#f6f1de", "#9ff0c0")
    js = CAM(p, 1.0, 1.1, -10, 20, 0, -12) + FOG(p, 90) + SHIM(p) + TIN(f"#{p}-t", .12, d - .45) + MOVE("cm", 40, 120, 0, d, 1690, 1690, 1.15, 1.2, "sine.inOut")
    js += FT("#cm-tail", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + BLINK("cm-hh", [.9]) + FT("#cm-hh-head", {"rotation": -3, "svgOrigin": "0 40"}, {"rotation": 3, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · y cabeza de hombre (primer plano del rostro, triste)
def s24():
    p = "s24"; d = DUR[p]
    s = BG_CIENAGA(p, (860, 760, 78), 1000, 20, mx=860, mangle=False) + ORILLA(p, 1580, seed=20)
    s += MV("h24", hc_busto("h24", p, 0, 0, 1, 1, "night", "sad"))
    s += reeds(p, 1960, 12, 22, "#02070a", (360, 700), 0, 260) + reeds(p, 1960, 12, 23, "#02070a", (360, 700), 840, 1080)
    html, css = TITLE2(p, "CABEZA", "DE HOMBRE", 292, 150, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -12) + FOG(p, 90) + REEDS(p, 1.2) + TIN(f"#{p}-t", .1, d - .45) + MOVE("h24", 540, 540, 0, d, 1770, 1770, 1.55, 1.6) + BLINK("h24-hh", [.7]) + FT("#h24-hh-head", {"rotation": -2, "svgOrigin": "0 40"}, {"rotation": 2, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js, html, css)

# =========================================================== ESCENAS 25-31 · las mujeres se van, él se va al mar, el frasco flota, la moraleja
# ---------------------------------------------------------------- 25 · las mujeres dejaron de bañarse (se van por la orilla con sus bateas)
def s25():
    p = "s25"; d = DUR[p]
    s = BG_CIENAGA(p, (840, 780, 84), 1000, 21, mx=840, mangle=False) + ORILLA(p, 1530, seed=21)
    xs = [(1.5, "#8a3a4a", "bun"), (1.3, "#4a6a4a", "braid"), (1.4, "#a8752f", "long")]
    for k, (sc_, sk, hs) in enumerate(xs):
        s += MV(f"m{k}", wom(f"m{k}", p, 0, 0, 1.0, "side", "calm", "night", skirt=sk, hairstyle=hs, flip=-1) + batea(-4, -352, .8, -4, "#6a4426"))
    s += reeds(p, 1960, 10, 25, "#02070a", (300, 520), 0, 240)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FOG(p, 90) + SHIM(p) + REEDS(p, 1.1)
    for k, (sc_, sk, hs) in enumerate(xs):
        js += MOVE(f"m{k}", 880 - k * 250, 560 - k * 250, 0, d + .3, 1650 + k * 36, 1640 + k * 36, sc_, sc_, "none") + STEP(f"m{k}", 0, d + .3, .95 + k * .06, 14, ("aL", "aR"), 4)
    js += BLINK("m0", [1.2]) + BLINK("m1", [.6])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 26 · y él se fue con la corriente, hacia el mar (se aleja río abajo)
def s26():
    p = "s26"; d = DUR[p]
    s = BG_CIENAGA(p, (540, 640, 110), 920, 22, mx=540, mangle=False, lilies=True, fogy=(930, 1060))
    s += glowc(p, 540, 930, 420, "#9fd8e8", .25, 1)
    rig = caiman("c26", p, 0, 0, 1.0, 1, "night", head="human", state="calm", sub=-28) + estela(p, -300, -32, 1.0, "wk26", "#dff0ff", 1)
    s += MV("c26", rig)
    html, css, tj = NOMBRE(p, "HACIA EL MAR", 300, 120, "#9fd8ff", T(p, 9, 15, -.3), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + FOG(p, 100) + SHIM(p) + PAR(p, "far", -10, 10) + tj
    js += MOVE("c26", 820, 480, 0, d, 1640, 1050, 1.35, .3, "sine.inOut") + FT("#c26-tail", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += FT(f".{p}-wk26", {"opacity": .2}, {"opacity": .8, "duration": 1.0, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · sale a la orilla cuando hay luna (sube a la orilla bajo una luna enorme)
def s27():
    p = "s27"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 23, 70, 760) + moon(p, 540, 840, 170) + SILU_FAR(p, 1090, 24) + WATER(p, 1090, "#041214", "#0f3a3e", 540, 220) + fog(p, [1080, 1200], .16, "#a8d8d0")
    s += ORILLA(p, 1470, seed=23) + MV("c27", caiman("c27", p, 0, 0, 1.0, 1, "night", head="human", state="calm", shadow=True))
    s += reeds(p, 1960, 12, 27, "#02070a", (320, 600), 0, 300) + reeds(p, 1960, 12, 28, "#02070a", (320, 600), 780, 1080)
    html, css, tj = NOMBRE(p, "CUANDO HAY LUNA", 300, 100, "#f6f1de", .35, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FOG(p, 90) + SHIM(p) + REEDS(p, 1.1) + tj
    js += MOVE("c27", 140, 520, 0, d, 1700, 1600, 1.35, 1.4, "power1.out") + FT("#c27-tail", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += FT("#c27-lf", {"rotation": -10, "svgOrigin": "0 0"}, {"rotation": 14, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + BLINK("c27-hh", [1.3])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · y mira, sin hundirse (primer plano de la cabeza que mira desde la orilla)
def s28():
    p = "s28"; d = DUR[p]
    s = BG_CIENAGA(p, (210, 640, 90), 1000, 25, mx=210, mangle=False, lilies=False) + ORILLA(p, 1700, seed=25)
    s += MV("h28", hc_busto("h28", p, 0, 0, 1, 1, "night", "scared"))
    s += reeds(p, 1960, 12, 29, "#02070a", (360, 700), 0, 220) + reeds(p, 1960, 12, 30, "#02070a", (360, 700), 860, 1080)
    html, css, tj = NOMBRE(p, "SIN HUNDIRSE", 300, 120, "#9ff0c0", .45, d - .45)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 90) + SHIM(p) + REEDS(p, 1.1) + tj + MOVE("h28", 540, 540, 0, d, 1800, 1780, 1.5, 1.6, "power1.out") + BLINK("h28-hh", [1.2])
    js += FT("#h28-hh-eyes", {"x": -6}, {"x": 7, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · el frasco del brujo todavía flota (el frasco meciéndose en el agua)
def s29():
    p = "s29"; d = DUR[p]
    s = BG_CIENAGA(p, (780, 780, 90), 1000, 26, mx=780, mangle=False, lilies=True)
    s += '<path d="M-40 1474 Q140 1456 320 1474 T680 1474 T1040 1474 L1120 1474 L1120 1960 L-40 1960Z" fill="#05181b" opacity=".92"/>' + glowc(p, 540, 1460, 340, "#6ac8ff", .55, 1, "gf")
    s += MV("f29", frasco("f29", p, 0, 0, 1.0, 0, "#6ac8ff", True, "hombre", .66)) + RINGS_SVG(p, 540, 1478, 3, "#dff0ff", "ring", 3)
    s += '<path d="M-40 1478 Q140 1462 320 1478 T680 1478 T1040 1478" stroke="#bfe8e0" stroke-opacity=".45" stroke-width="4" fill="none"/>'
    js = CAM(p, 1.0, 1.15, 0, 0, 0, -20) + FOG(p, 100) + SHIM(p) + MOVE("f29", 540, 560, 0, d, 1500, 1500, 1.9, 2.0, "none") + FT("#f29", {"rotation": -9, "svgOrigin": "0 0"}, {"rotation": 9, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT("#f29-gl", {"opacity": .4}, {"opacity": .9, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + FT(f".{p}-gf", {"opacity": .35}, {"opacity": .7, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += RINGS_JS(p, 540, 1478, .2, 3, .6, 1.8, 3.5, .5, "ring", 1.0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 30 · esperando a otro curioso (ojos de caimán bajo el agua; otro curioso asoma entre los juncos)
def s30():
    p = "s30"; d = DUR[p]
    s = BG_CIENAGA(p, (230, 780, 86), 1000, 27, mx=230, mangle=False, lilies=False) + ORILLA(p, 1640, seed=27)
    s += glowc(p, 400, 1500, 300, "#6ac8ff", .5, 1, "gf") + MV("f30", frasco("f30", p, 0, 0, 1.0, 0, "#6ac8ff", True, "hombre", .66)) + water_eyes(p, "we30", 740, 1420, 1.6, 40)
    s += ojos_h(p, "o30", 860, 1700, 1.2, "calm", 0) + f'<rect x="-40" y="1730" width="1160" height="300" fill="#050f0c"/>' + reeds(p, 1960, 14, 31, "#02070a", (380, 760), 0, 1080)
    html, css, tj = NOMBRE(p, "OTRO CURIOSO", 300, 120, "#ffcf6e", .55, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FOG(p, 90) + SHIM(p) + REEDS(p, 1.2) + tj
    js += MOVE("f30", 300, 470, 0, d, 1480, 1500, 1.3, 1.3, "sine.inOut") + FT("#f30", {"rotation": -7, "svgOrigin": "0 0"}, {"rotation": 7, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + FT(f".{p}-gf", {"opacity": .3}, {"opacity": .65, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += FT("#we30", {"opacity": 0}, {"opacity": 1, "duration": .5, "ease": "power1.out"}, .5) + FT("#o30-pos", {"y": 1700 + 120}, {"y": 1700, "duration": .8, "ease": "power2.out"}, 1.0) + FT("#o30-eyes", {"x": -6}, {"x": 8, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 1.4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · el que mira lo que no debe, termina pagándolo (la moraleja, con los ojos en el agua)
def s31():
    p = "s31"; d = DUR[p]
    s = BG_CIENAGA(p, None, 1000, 28, mx=None, mangle=True, lilies=False, stars_n=60) + '<rect x="-40" y="1000" width="1160" height="920" fill="#031012" opacity=".55"/>'
    s += glowc(p, 540, 1390, 520, "#7fe05a", .3, 1, "ge") + water_eyes(p, "we31", 540, 1390, 3.4, 52)
    lines = [("EL QUE MIRA", T(p, 12, 3, -.1), "#f6f1de"), ("LO QUE NO DEBE", T(p, 12, 6, -.1), "#f6f1de"), ("TERMINA PAGÁNDOLO", T(p, 12, 10, -.1), "#ff8a6a")]
    html = '<div id="s31-t">' + "".join(f'<span class="ln ln{k}">{t}</span>' for k, (t, _, _) in enumerate(lines)) + '</div>'
    css = TITLE_CSS("#s31-t", 300, 104, "#f6f1de") + ' #s31-t { line-height:1.18; } #s31-t .ln { display:block; } #s31-t .ln2 { color:#ff8a6a; font-size:.86em; }'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + FOG(p, 100) + FT("#we31", {"opacity": 0}, {"opacity": 1, "duration": .6, "ease": "power1.out"}, .2)
    js += FT(f".{p}-ge", {"opacity": .2}, {"opacity": .55, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0)
    for k, (t, tt, _) in enumerate(lines): js += FT(f"#s31-t .ln{k}", {"opacity": 0, "y": 22, "scale": .92}, {"opacity": 1, "y": 0, "scale": 1, "duration": .45, "ease": "back.out(1.6)"}, tt)
    js += TO("#s31-t", {"opacity": 0, "duration": .35, "ease": "power1.in"}, round(d - .5, 3))
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 32-42 · minihistoria (ámbar) y cierre
def AMBFX(p, hl="#e8c090"): return ""

def BG_A(p, moon_xy=None, horizon=1000, seed=40, mx=None, **kw):
    """ciénaga al caer la tarde/noche con luz de farol (ámbar) para la minihistoria"""
    return BG_CIENAGA(p, moon_xy, horizon, seed, "amber", mx, **kw) + WARM(.13)

# ---------------------------------------------------------------- 32 · tarjeta «MINIHISTORIA»
def s32():
    p = "s32"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + DARK(.25)
    s += f'<path d="M540 -60 L540 {820 - 150}" stroke="#2a1e14" stroke-width="7"/>' + lantern(f"{p}l", p, 540, 820, 5.4)
    s += fireflies(p, 12, 41, 900, 1700) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FIRE(p, 12) + FT(f"#{p}l-lamp", {"opacity": .8}, {"opacity": 1, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .22)}, 0)
    js += FT(f"#{p}l-lamp", {"rotation": -3, "svgOrigin": "540 -60"}, {"rotation": 3, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "power2.out"}, .15)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .4, "ease": "back.out(1.5)"}, .05) + TO(f"#{p}-title", {"opacity": 0, "duration": .25}, round(d - .3, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · un muchacho encontró un frasco flotando en el río
def s33():
    p = "s33"; d = DUR[p]
    s = BG_A(p, (840, 800, 80), 1000, 41, mx=840, mangle=False, lilies=True) + ORILLA(p, 1560, "#2a1b10", "#5a3c22", 41)
    s += glowc(p, 700, 1500, 330, "#6ac8ff", .5, 1, "gf") + MV("f33", frasco("f33", p, 0, 0, 1.0, 0, "#6ac8ff", True, "hombre", .66)) + RINGS_SVG(p, 700, 1506, 3, "#ffe2b0", "ring", 3)
    s += MV("b33", MUCHA("b33", p, 0, 0, 1.0, "surprised", "amber")) + fireflies(p, 8, 41, 1100, 1750)
    html, css, tj = NOMBRE(p, "UN FRASCO", 300, 140, "#ffd27a", .25, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FOG(p, 90) + SHIM(p) + FIRE(p, 8) + tj + RINGS_JS(p, 700, 1506, .2, 3, .6, 1.8, 3.2, .5, "ring", 1.0)
    js += MOVE("f33", 700, 650, 0, d, 1500, 1500, 1.3, 1.3, "none") + FT("#f33", {"rotation": -8, "svgOrigin": "0 0"}, {"rotation": 8, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + FT("#f33-gl", {"opacity": .4}, {"opacity": .9, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0)
    js += MOVE("b33", 230, 330, 0, d, 1740, 1730, 3.0, 3.0, "sine.out") + BLINK("b33", [1.3]) + FT("#b33-eyes", {"x": 0}, {"x": 7, "duration": .4, "ease": "power2.out"}, .3) + FT("#b33-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 6, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 34 · le dijeron que lo dejara; pero era curioso (los mayores advierten, él mira el frasco)
def s34():
    p = "s34"; d = DUR[p]
    s = BG_A(p, (200, 760, 84), 1000, 42, mx=200, mangle=False, lilies=False) + ORILLA(p, 1540, "#2a1b10", "#5a3c22", 42)
    s += rancho(p, 760, 1100, .8, True, "#6a4630", "#3a2218", "#2a160e", 7)
    s += MV("e1", man("e1", p, 0, 0, 1.0, "front", "scared", "amber", hat=True, old=True, shirt="#a88a64")) + MV("e2", wom("e2", p, 0, 0, 1.0, "front", "scared", "amber", skirt="#6a3a2a", shirt="#d8c8a0", hairstyle="bun", old=True, scarf="#c0732a"))
    s += MV("b34", MUCHA("b34", p, 0, 0, 1.0, "calm", "amber")) + MV("f34", frasco("f34", p, 0, 0, 1.0, 0, "#6ac8ff", True, "hombre", .66)) + fireflies(p, 8, 42, 1100, 1750)
    html, css, tj = NOMBRE(p, "ERA CURIOSO", 300, 130, "#ffd27a", T(p, 14, 7, -.15), d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -12) + FOG(p, 90) + SHIM(p) + FIRE(p, 8) + tj
    js += MOVE("e1", 200, 180, 0, d, 1700, 1700, 1.5, 1.5) + MOVE("e2", 880, 900, 0, d, 1700, 1700, 1.4, 1.4) + MOVE("b34", 540, 540, 0, d, 1830, 1830, 2.9, 2.9)
    js += SWING("#e1-aR", -50, -120, .45, 2.4, 0) + SWING("#e2-aL", 50, 120, .5, 2.4, .1) + SWING("#e1-head", -7, 7, .45, 2.4, 0, "0 40") + SWING("#e2-head", -7, 7, .5, 2.4, .1, "0 40")
    js += MOVE("f34", 540, 540, 0, d, 1560, 1540, .85, .95, "sine.inOut") + FT("#f34-gl", {"opacity": .35}, {"opacity": .85, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 8}, 0)
    js += FT("#b34-eyes", {"x": 0}, {"x": -6, "duration": .5, "ease": "power2.out"}, T(p, 14, 5, -.1)) + BLINK("b34", [1.0, 3.5]) + FT("#b34-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 7, "duration": .8, "ease": "sine.inOut"}, T(p, 14, 5, -.1))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · lo destapó (primer plano del frasco y el corcho que sale)
def s35():
    p = "s35"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + '<rect x="-40" y="1500" width="1160" height="500" fill="#150d0b"/>' + WARM(.12)
    s += glowc(p, 540, 1560, 640, "#6ac8ff", .5, 1, "gf") + MV("f35", frasco("f35", p, 0, 0, 1.0, 0, "#6ac8ff", True, "hombre", .7, False))
    s += (f'<g transform="translate(540,1760) scale(2.7)"><g id="k35"><rect x="-17" y="-182" width="34" height="34" rx="6" fill="#a8743a"/><path d="M-12 -176 l24 0 M-13 -166 l26 0 M-12 -156 l24 0" stroke="#5a3a1a" stroke-width="2.4" opacity=".6"/></g></g>')
    s += nube_p(p, 540, 1260, 7, 12, "#8fe86a", "np", 30, 70, 90) + RINGS_SVG(p, 540, 1760, 2, "#ffe2b0", "ring", 3)
    html, css, tj = NOMBRE(p, "LO DESTAPÓ", 300, 150, "#ffd27a", .3, d - .45)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + tj + MOVE("f35", 540, 540, 0, d, 1760, 1760, 2.7, 2.8, "none")
    js += FT("#k35", {"y": 0, "x": 0, "rotation": 0, "svgOrigin": "0 -165"}, {"y": -150, "x": 30, "rotation": 40, "duration": .35, "ease": "power2.out", "immediateRender": False}, .35) + FT("#k35", {"opacity": 1}, {"opacity": 0, "duration": .2, "ease": "power1.in", "immediateRender": False}, .65)
    js += FT(f".{p}-np", {"y": 0, "scale": .4, "opacity": 0}, {"y": -240, "scale": 1.5, "opacity": .55, "duration": 1.0, "stagger": .07, "ease": "power1.out", "immediateRender": False}, .4) + FT("#f35-gl", {"opacity": .45}, {"opacity": .9, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + SHAKE(p, .35, 7, 4, .04)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 36 · olía a barro y a agua vieja (huele el frasco)
def s36():
    p = "s36"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + '<rect x="-40" y="1700" width="1160" height="300" fill="#150d0b"/>' + WARM(.12)
    s += MV("b36", MUCHA("b36", p, 0, 0, 1.0, "calm", "amber")) + glowc(p, 760, 1480, 360, "#6ac8ff", .45, 1, "gf") + MV("f36", frasco("f36", p, 0, 0, 1.0, 0, "#6ac8ff", True, "hombre", .7, False))
    s += nube_p(p, 700, 1330, 8, 13, "#8fe86a", "np", 22, 60, 80)
    html, css, tj = NOMBRE(p, "OLÍA A BARRO", 300, 140, "#ffd27a", T(p, 15, 4, -.15), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + tj + MOVE("b36", 400, 380, 0, d, 2010, 2010, 3.5, 3.6, "none") + MOVE("f36", 740, 700, 0, d, 1640, 1620, 1.7, 1.7, "none")
    js += FT("#f36", {"rotation": 8, "svgOrigin": "0 0"}, {"rotation": -14, "duration": 1.2, "ease": "sine.inOut"}, 0) + FT("#f36-gl", {"opacity": .4}, {"opacity": .85, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, 0)
    js += FT(f".{p}-np", {"x": 0, "y": 0, "scale": .4, "opacity": 0}, {"x": -150, "y": -90, "scale": 1.4, "opacity": .5, "duration": 1.4, "stagger": .15, "ease": "sine.out", "immediateRender": False}, .15)
    js += FT("#b36-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -9, "duration": .9, "ease": "sine.inOut"}, .2) + BLINK("b36", [1.4, 2.2])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 37 · dudó… y lo bebió (inclina el frasco hacia la boca)
def s37():
    p = "s37"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + '<rect x="-40" y="1700" width="1160" height="300" fill="#150d0b"/>' + WARM(.12)
    s += MV("b37", MUCHA("b37", p, 0, 0, 1.0, "scared", "amber")) + glowc(p, 640, 1480, 340, "#6ac8ff", .45, 1, "gf") + MV("f37", frasco("f37", p, 0, 0, 1.0, 0, "#6ac8ff", True, "hombre", .7, False))
    s += f'<rect id="{p}-dk" width="1080" height="1920" fill="#000" opacity="0"/>'
    html, css, tj = NOMBRE(p, "BEBIÓ", 300, 170, "#ff8a6a", 1.15, d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + tj + MOVE("b37", 400, 400, 0, d, 2010, 2010, 3.5, 3.5, "none")
    js += MOVE("f37", 760, 560, 0, 1.6, 1640, 1530, 1.7, 1.7, "power2.inOut") + FT("#f37", {"rotation": 0, "svgOrigin": "0 -70"}, {"rotation": -105, "duration": 1.6, "ease": "power2.inOut", "immediateRender": False}, 0)
    js += FT("#f37-liq", {"y": 0}, {"y": 70, "duration": .9, "ease": "power1.in", "immediateRender": False}, 1.3) + FT("#f37-gl", {"opacity": .9}, {"opacity": .2, "duration": 1.0, "ease": "power1.in"}, 1.3)
    js += FT("#b37-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 10, "duration": 1.2, "ease": "sine.inOut"}, 1.2) + BLINK("b37", [.4]) + TO(f"#{p}-dk", {"opacity": .55, "duration": .9, "ease": "power1.in"}, round(d - 1.0, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · esa noche no volvió; su madre lo buscó en la orilla hasta el amanecer
def s38():
    p = "s38"; d = DUR[p]
    s = BG_CIENAGA(p, (230, 800, 80), 1000, 43, mx=230, mangle=False, lilies=True) + ORILLA(p, 1560, "#16200f", "#2a3a22", 43)
    s += f'<linearGradient id="{p}-dawn" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ffb060" stop-opacity=".95"/><stop offset=".55" stop-color="#ff8a50" stop-opacity=".35"/><stop offset="1" stop-color="#ff8a50" stop-opacity="0"/></linearGradient><rect class="{p}-dawn" width="1080" height="1920" fill="url(#{p}-dawn)" opacity="0"/>'
    s += MV("ma", MADRE("ma", p, 0, 0, 1.0, "side", "sad", "night", flip=-1) + lantern("ma-l", p, -66, -170, .5))
    html, css = TITLE2(p, "ESA NOCHE", "NO VOLVIÓ", 292, 118, "#f6f1de", "#ffd27a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 100) + SHIM(p) + TIN(f"#{p}-t", .55, T(p, 16, 4, -.45))
    js += MOVE("ma", 1280, 260, T(p, 16, 4, -.4), d + .3, 1650, 1640, 1.5, 1.5, "sine.inOut") + STEP("ma", T(p, 16, 4, -.4), d + .3, .8, 16, ("aL",), 4)
    js += FT("#ma-l-lamp", {"opacity": .8}, {"opacity": 1, "duration": .25, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .25)}, 0)
    js += FT(f".{p}-dawn", {"opacity": 0}, {"opacity": .75, "duration": 2.0, "ease": "power1.inOut"}, round(d - 2.4, 3)) + BLINK("ma", [4.2])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 39 · solo halló sus sandalias (amanecer en la orilla)
def s39():
    p = "s39"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + stars(p, 44, 20, 500) + f'<circle cx="760" cy="980" r="120" fill="#ffd27a"/>' + glowc(p, 760, 980, 520, "#ffb060", .6, 1, "sun")
    s += SILU_FAR(p, 1060, 44, "#26140e", "#6a4a2a") + WATER(p, 1060, "#2a1a12", "#7a4a2a", 760, 220) + fog(p, [1070, 1200], .16, "#ffd9a0")
    s += ORILLA(p, 1380, "#3a2616", "#7a5632", 44) + sandalias(500, 1580, 3.2, 0, "#8a5a30") + f'<ellipse cx="520" cy="1700" rx="360" ry="40" fill="#000" opacity=".18"/>'
    js = CAM(p, 1.0, 1.15, 0, 0, 0, -30) + FOG(p, 100) + SHIM(p) + FT(f".{p}-sun", {"opacity": .4}, {"opacity": .75, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 40 · y un caimán pequeño que la miraba, con la cara de su hijo (revelación)
def s40():
    p = "s40"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + stars(p, 45, 20, 500) + f'<circle cx="840" cy="900" r="100" fill="#ffd27a"/>' + glowc(p, 840, 900, 480, "#ffb060", .6, 1, "sun")
    s += SILU_FAR(p, 1060, 45, "#26140e", "#6a4a2a") + WATER(p, 1060, "#2a1a12", "#7a4a2a", 840, 220) + fog(p, [1070, 1200], .16, "#ffd9a0") + ORILLA(p, 1440, "#3a2616", "#7a5632", 45)
    s += MV("k40", caiman("k40", p, 0, 0, 1.0, -1, "amber", head="human", state="sad", kid=True, skin="#cf9672")) + sandalias(300, 1740, 1.4, 0, "#8a5a30")
    s += MV("md", MADRE("md", p, 0, 0, 1.0, "back", "calm", "amber"))
    js = CAM(p, 1.0, 1.0, 0, 0, 0, 0, "none", 0, 1.7) + CAM(p, 1.0, 2.0, 0, 190, 0, -270, "power2.inOut", 1.7, 3.5) + FOG(p, 100) + SHIM(p) + FT(f".{p}-sun", {"opacity": .45}, {"opacity": .75, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    js += MOVE("k40", 760, 760, 0, d, 1610, 1610, 1.1, 1.1, "none") + FT("#k40-tail", {"rotation": -3, "svgOrigin": "0 0"}, {"rotation": 3, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + BLINK("k40-hh", [2.4, 3.6])
    js += MOVE("md", 150, 190, 0, d, 1760, 1760, 1.6, 1.6, "none") + FT("#md-body", {"y": 0}, {"y": -3, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · y tú… ¿te habrías bebido el frasco? (la pregunta, de vuelta al azul nocturno)
def s41():
    p = "s41"; d = DUR[p]
    s = BG_CIENAGA(p, (860, 850, 80), 1000, 46, mx=860, mangle=False, lilies=True)
    s += '<path d="M-40 1474 Q140 1456 320 1474 T680 1474 T1040 1474 L1120 1474 L1120 1960 L-40 1960Z" fill="#05181b" opacity=".92"/>' + water_eyes(p, "we41", 540, 1700, 1.5, 64) + glowc(p, 540, 1450, 360, "#6ac8ff", .5, 1, "gf")
    s += MV("f41", frasco("f41", p, 0, 0, 1.0, 0, "#6ac8ff", True, "hombre", .66)) + RINGS_SVG(p, 540, 1478, 3, "#dff0ff", "ring", 3)
    html, css = TITLE2(p, "¿LO HABRÍAS", "BEBIDO?", 292, 130, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + FOG(p, 100) + SHIM(p) + TIN(f"#{p}-t", T(p, 18, 3, -.3), d - .5) + MOVE("f41", 540, 560, 0, d, 1500, 1500, 1.8, 1.9, "none")
    js += FT("#f41", {"rotation": -8, "svgOrigin": "0 0"}, {"rotation": 8, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + FT("#f41-gl", {"opacity": .4}, {"opacity": .9, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, 0)
    js += FT("#we41", {"opacity": 0}, {"opacity": 1, "duration": .8, "ease": "power1.out"}, .8) + RINGS_JS(p, 540, 1478, .3, 3, .7, 2.0, 3.6, .5, "ring", 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 42 · tarjeta final: insignia + frasco que se vuelve a tapar
def s42():
    p = "s42"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 47, 90, 1000) + hills(p, 1500, "#070b18", 5, 60) + f'<rect y="1500" width="1080" height="420" fill="#04060d"/>' + fog(p, [1500, 1680], .2)
    s += BADGE(p, 540, 654, .36) + glowc(p, 540, 1480, 300, "#6ac8ff", .45, 1, "gf") + frasco("f42", p, 540, 1620, 1.5, 0, "#6ac8ff", True, "hombre", .66, False)
    s += (f'<g transform="translate(540,1620) scale(1.5)"><g id="k42"><rect x="-17" y="-182" width="34" height="34" rx="6" fill="#a8743a"/><path d="M-12 -176 l24 0 M-13 -166 l26 0 M-12 -156 l24 0" stroke="#5a3a1a" stroke-width="2.4" opacity=".6"/></g></g>')
    s += f'<rect id="{p}-gl" width="1080" height="1920" fill="#ffd77a" opacity="0"/>'
    html = (f'<div id="{p}-top"><span>¿LO HABRÍAS BEBIDO?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Colombia</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 66, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:38px; font-weight:400; letter-spacing:.24em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FOG(p)
    js += FT("#k42", {"y": -90, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .3, "ease": "power3.in", "immediateRender": False}, 1.65) + TO(f"#{p}-gl", {"opacity": .35, "duration": .06}, 1.92) + TO(f"#{p}-gl", {"opacity": 0, "duration": .5}, 1.98) + SHAKE(p, 1.92, 6, 4, .04)
    js += FT("#f42-gl", {"opacity": .4}, {"opacity": .9, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7)
    js += FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9) + TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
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



