#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'El Cura sin Cabeza' (9:16, episodio 8: ~98 s, con minihistoria).  Uso: python3 tools/build.py [--audio] [--force]"""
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
SCENE_DEF = [("s01",0,0),("s02",0,W(0,11)),("s03",1,0),("s04",1,W(1,6)),("s05",2,0),("s06",2,W(2,8)),("s07",3,0),("s08",3,W(3,6)),("s09",4,W(4,4)),
             ("s10",5,0),("s11",5,W(5,6)),("s12",6,0),("s13",6,W(6,7)),("s14",7,0),("s15",7,W(7,8)),("s16",7,W(7,13)),("s17",7,W(7,16)),("s18",7,W(7,18)),
             ("s19",8,0),("s20",8,W(8,7)),("s21",9,0),("s22",9,W(9,7)),("s23",10,0),("s24",10,W(10,7)),("s25",11,0),("s26",11,W(11,4)),("s27",12,0),("s28",12,W(12,6)),
             ("s29",13,0),("s30",13,W(13,2)),("s31",13,W(13,7)),("s32",14,0),("s33",14,W(14,6)),("s34",15,0),("s35",15,W(15,3)),("s36",16,0),("s37",16,W(16,6)),
             ("s38",16,W(16,8)),("s39",17,0),("s40",17,W(17,10)),("s41",18,0),("s42",19,0)]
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


# =========================================================== AYUDANTES · EP. 8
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


def BG_PUEBLO(p, moon_xy=(800, 470, 110), horizon=1000, seed=3, pal="night", lit=(0, 3), nbats=1, shoot_t=None, star_n=90, ground=True,
              wall="#2b3552", roof="#241a22", cobbles=True, frame=False, owl_xy=None, church=True, far=True):
    """pueblo andino de noche: cielo, luna, cordilleras, casas con ventanas y calle empedrada. Clases: -far -hs (casas) -cob (adoquines)"""
    s = defs(p, pal) + sky(p, pal) + stars(p, seed, star_n, 820)
    if moon_xy: s += moon(p, *moon_xy)
    s += wisps(p, seed + 9, [300, 470, 700], "#7d93cf", .13)
    if shoot_t is not None: s += shoot(p, 120, 110)
    if far: s += f'<g class="{p}-far">' + mountains(p, horizon - 20, [("#0c1433", 300, "#2a3a7a"), ("#101b3d", 210, "#34478a")]) + '</g>' + hills(p, horizon + 20, "#0b1330", seed + 2, 60)
    by = horizon + 175
    s += f'<g class="{p}-hs">'
    if church: s += church_(p, 560, by - 10)
    for k, (hx, hs_) in enumerate(((120, .84), (420, .5), (700, .52), (980, .84))):
        s += house(p, hx, by, hs_, lit=k in lit, wall=wall, roof=roof, door="#16100c", balcony=True, glow=True, seed=k)
    s += '</g>'
    if ground:
        s += f'<rect x="-40" y="{by}" width="1160" height="{1960-by}" fill="#0a1018"/>'
        if cobbles: s += empedrado(p, by, 1920, seed + 20, rows=12)
    if frame:
        s += bats(p, nbats, seed + 40) + canopy(p, "l", seed + 7) + canopy(p, "r", seed + 8, reach=360, drop=270)
        if owl_xy: s += owl(p, *owl_xy)
        DECOR[p] = {"bats": nbats, "owl": bool(owl_xy), "shoot": shoot_t}
    return s

def church_(p, x, y): return church(p, x, y, 1.0, wall="#2e3856", roof="#2a1a24")

def STREET(p, seed=2, lit=((3, -1), (5, 1)), pal="night", moon_xy=(800, 420, 95), star_n=70, fogy=(900, 990), **kw):
    """calle recta con punto de fuga (POV). Devuelve (svg, proy)"""
    st, pr = calle_fuga(p, 540, 860, 640, 1.7, 2.7, 30, seed, lit=lit, **kw)
    s = defs(p, pal) + sky(p, pal) + stars(p, seed + 3, star_n, 700) + (moon(p, *moon_xy) if moon_xy else "")
    s += f'<g class="{p}-far">' + mountains(p, 880, [("#0c1433", 220, "#2a3a7a"), ("#101b3d", 150, "#34478a")]) + '</g>' + st
    s += fog(p, list(fogy), .22)
    return s, pr


# =========================================================== REPARTO Y AYUDANTES · EP. 8 (Cura sin Cabeza)
def man(i, p, x, y, s=1.0, face="front", state="calm", tint="night", hat=True, shirt="#d8d2c0", pants="#3b3029", **kw):
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, shirt=shirt, pants=pants, tint=tint, **kw)

def wom(i, p, x, y, s=1.0, face="front", state="calm", tint="night", skirt="#8a3a4a", shirt="#e8d8b8", hairstyle="bun", **kw):
    return person(i, p, x, y, s, kind="woman", face=face, state=state, hat=False, shirt=shirt, skirt=skirt, hairstyle=hairstyle, tint=tint, **kw)

def MUJER(i, p, x, y, s=1.0, face="front", state="calm", tint="amber", **kw):
    """la mujer de la minihistoria (siempre igual: moño, delantal, falda vino)"""
    return wom(i, p, x, y, s, face, state, tint, skirt="#7a2e44", shirt="#e8d8b8", hairstyle="bun", apron="#cfc3a8", **kw)

def BUB(x, y, cls, s=1.0, tail=-1, rot=0, dots=True, col="#fff7e6"):
    """globo de chisme colocado con un <g translate> externo (así GSAP puede animar el interior sin perder la posición)"""
    return f'<g transform="translate({x},{y})">' + chisme(0, 0, s, cls, col, "#2a1c14", rot, dots, tail) + '</g>'

def BUBS(p, cls, dx, dy, t0, dur=1.0, stagger=.35, sc=(.5, 1.0), rot=0, fade=.3):
    """los globos de clase .{p}-{cls} viajan (dx,dy) desde donde están y se apagan"""
    return (FT(f".{p}-{cls}", {"x": 0, "y": 0, "opacity": 0, "scale": sc[0]}, {"x": dx, "y": dy, "opacity": 1, "scale": sc[1], "rotation": rot, "duration": dur, "stagger": stagger, "ease": "power1.out", "immediateRender": False}, round(t0, 3))
            + FT(f".{p}-{cls}", {"opacity": 1}, {"opacity": 0, "duration": fade, "stagger": stagger, "ease": "power1.in", "immediateRender": False}, round(t0 + dur * .75, 3)))

def WAVE(i, t0, d, side="aR", up=100, ext=135, per=.35):
    """saluda con el brazo (aR/aL): sube a `up` grados y agita hasta `ext`"""
    sg = 1 if side == "aL" else -1
    return (FT(f"#{i}-{side}", {"rotation": sg * 10, "svgOrigin": "0 0"}, {"rotation": sg * up, "duration": .3, "ease": "power2.out", "immediateRender": False}, round(t0, 3))
            + FT(f"#{i}-{side}", {"rotation": sg * up, "svgOrigin": "0 0"}, {"rotation": sg * ext, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0 - .3) / per)), "immediateRender": False}, round(t0 + .3, 3)))

def HRT(p, n, x0, x1, y0, t0, d, seed=5, cls="ht"):
    """corazones que flotan (cada uno en su <g translate>). -> (svg, js)"""
    r = R(seed); svg = ""
    for k in range(n):
        svg += f'<g transform="translate({r.randint(x0, x1)},{y0 + r.randint(-40, 40)})">' + corazon(0, 0, r.uniform(.5, .9), "#ff6a86" if k % 2 else "#ffa0b4", f"{p}-{cls}", r.randint(-14, 14)) + '</g>'
    return svg, FLOATUP(f".{p}-{cls}", t0, -460, 20, d, .22, 10, (.5, 1.1))

def TALK(i, d, t0=0.0, per=.28):
    """la boca habla: la cabeza cabecea apenas"""
    return FT(f"#{i}-head", {"y": 0}, {"y": -5, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / per))}, round(t0, 3))

def SWING(sel, a, b, per, d, t0=0.0, origin="0 0", ease="sine.inOut"):
    """péndulo continuo entre a y b grados"""
    return FT(sel, {"rotation": a, "svgOrigin": origin}, {"rotation": b, "duration": per, "ease": ease, "yoyo": True, "repeat": max(1, int((d - t0) / per)), "immediateRender": False}, round(t0, 3))

def PLAZA(p, seed=5, pal="dusk", lit=(1, 3), moon_xy=None, **kw):
    """el pueblo en el recuerdo (atardecer cálido) o de noche. Ground oscuro; con pal='dusk' no hay estrellas"""
    return BG_PUEBLO(p, moon_xy, 1000, seed, pal=pal, lit=lit, star_n=(0 if pal == "dusk" else 90), **kw)

def NOMBRE(p, txt, top=300, size=100, col="#ffcf6e", t=0.1, out=None):
    """etiqueta de una línea que entra a t y sale a `out`. -> (html, css, js)"""
    return (f'<div id="{p}-lab">{txt}</div>', TITLE_CSS(f"#{p}-lab", top, size, col), TIN(f"#{p}-lab", t, out))


# =========================================================== ESCENAS 1-11
# ---------------------------------------------------------------- 1 · si a medianoche suena una campana y nadie la está tocando… (la campana se mece sola)
def s01():
    p = "s01"; d = DUR[p]; cx, cy = 540, 1176; t0 = 1.4
    s = defs(p) + sky(p) + stars(p, 1, 90, 900) + moon(p, 880, 750, 78) + wisps(p, 12, [330, 520, 700], "#7d93cf", .13)
    s += f'<g class="{p}-far">' + mountains(p, 1560, [("#0c1433", 260, "#2a3a7a"), ("#101b3d", 180, "#34478a")]) + '</g>' + hills(p, 1600, "#0b1330", 3, 50)
    s += f'<rect x="-40" y="1692" width="1160" height="260" fill="#0a1018"/>' + empedrado(p, 1692, 1920, 23, rows=6)
    s += house(p, 130, 1692, .56, lit=False, wall="#2b3552", roof="#241a22", door="#16100c", balcony=False, glow=False, seed=1)
    s += house(p, 950, 1692, .56, lit=True, wall="#2b3552", roof="#241a22", door="#16100c", balcony=False, seed=2) + fog(p, [1520, 1690], .2)
    s += campanario(f"{p}t", p, 540, 1700, 1.0) + "".join(RINGS_SVG(p, cx, cy, 2, "#dce8ff", f"ring{k}", 4) for k in range(3))
    html, css = TITLE2(p, "SI LA CAMPANA", "SUENA SOLA…", 292, 122, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -14) + FOG(p, 120) + PAR(p, "far", -14, 14) + FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0)
    js += FT(f"#{p}t-b", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -12, "duration": .25, "ease": "power1.out"}, t0 - .3)
    js += SWING(f"#{p}t-b", -12, 20, .55, d, t0)
    js += FT(f"#{p}t-b-cl", {"rotation": 14, "svgOrigin": "0 120"}, {"rotation": -14, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": int((d - t0) / .55), "immediateRender": False}, t0 + .1)
    for k in range(3): js += RINGS_JS(p, cx, cy, round(t0 + .55 + k * 1.1, 2), 2, .18, 1.8, 6, .55, f"ring{k}")
    js += TIN(f"#{p}-t", .35, d - .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · no salgas a ver (el hombre asoma y cierra la puerta)
def s02():
    p = "s02"; d = DUR[p]; tc = T(p, 0, 14, -.08)
    s = defs(p) + sky(p) + stars(p, 2, 70, 700) + moon(p, 960, 430, 60)
    s += '<rect x="-40" y="680" width="1160" height="1280" fill="#2a3350"/><path d="M-60 560 L1140 560 L1140 690 L-60 690Z" fill="#241a22"/>'
    s += "".join(f'<path d="M{x} 560 L{x - 14} 690" stroke="#000" stroke-opacity=".2" stroke-width="3"/>' for x in range(0, 1140, 44))
    s += "".join(f'<path d="M-40 {y} L1120 {y}" stroke="#000" stroke-opacity=".12" stroke-width="3"/>' for y in range(760, 1700, 80))
    s += '<rect x="-40" y="1700" width="1160" height="260" fill="#0a1018"/>' + empedrado(p, 1700, 1920, 24, rows=5)
    s += puerta_c(f"{p}d", p, 540, 1700, 1.25, lit=True, inner=man(f"{p}a", p, 0, -8, 1.18, "front", "scared", tint="amber", hat=False)) + fog(p, [1650, 1790], .18)
    html = f'<div id="{p}-title"><span>NO SALGAS</span></div>'; css = TITLE_CSS(f"#{p}-title", 292, 156, "#ff7a4a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 90) + DOOR(f"{p}d", tc - .3, tc, .12, 1.0) + SHAKE(p, tc, 11, 5, .045) + FT(f"#{p}d-dlt", {"opacity": 0}, {"opacity": .85, "duration": .1}, tc)
    js += SWING(f"#{p}a-head", -4, 4, .4, d, 0, "0 40") + BLINK(f"{p}a", [.3, .8]) + PBREATH(f"{p}a", d, 3, .5) + TIN(f"#{p}-title", .1, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · en los pueblos viejos de Colombia (pueblo nocturno, iglesia)
def s03():
    p = "s03"; d = DUR[p]
    s = BG_PUEBLO(p, (860, 660, 95), 1000, 11, lit=(0, 2), shoot_t=.8)
    s += man(f"{p}a", p, 160, 1400, .55, "side", "calm", tint="night") + fog(p, [1040, 1200], .2) + fireflies(p, 8, 5, 1300, 1800) + farol_poste(p, 90, 1420, 1.5) + farol_poste(p, 990, 1480, 1.8)
    html, css, tj = NOMBRE(p, "PUEBLOS VIEJOS", 300, 100, "#ffcf6e", T(p, 1, 2, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -18) + FOG(p) + FIRE(p, 8) + PAR(p, "far", -20, 20) + SHOOT(p, .8) + WALK(f"{p}a", 160, 520, 0, d, .8, 14, ("aL", "aR"), 4) + tj
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · cuentan del Cura sin Cabeza (la sotana avanza sin cabeza por la calle)
def s04():
    p = "s04"; d = DUR[p]
    s, pr = STREET(p, seed=4, moon_xy=(540, 760, 72))
    x0, y0, k0 = pr(4.6, 0); x1, y1, k1 = pr(2.8, 0)
    s += MV(f"{p}c", f'<circle cx="0" cy="-150" r="230" fill="url(#{p}-aura)"/>' + cura(f"{p}c", p, 0, 0, 1.0, tint="night", face="front"))
    html, css = TITLE2(p, "EL CURA", "SIN CABEZA", 292, 146, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FOG(p, 100) + MOVE(f"{p}c", x0, x1, 0, d, y0, y1, k0, k1, "power1.in") + STEP(f"{p}c", 0, d, .8, 14, ("aL", "aR"), 5)
    js += FT(f"#{p}c-mist", {"y": 0, "opacity": .6}, {"y": -16, "opacity": 1, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + TIN(f"#{p}-t", T(p, 1, 8, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · fue un párroco muy querido (atardecer, saluda al pueblo)
def s05():
    p = "s05"; d = DUR[p]
    s = PLAZA(p, 21, lit=(1, 2)) + fog(p, [1100, 1300], .12)
    s += cura(f"{p}c", p, 470, 1640, 1.25, tint="dusk", head=True, state="calm")
    s += wom(f"{p}a", p, 760, 1640, 1.15, "side", "calm", tint="dusk", flip=-1, shirt="#e8d8b8", skirt="#7a3a5a", scarf="#c0392b")
    s += man(f"{p}b", p, 930, 1650, 1.15, "side", "calm", tint="dusk", flip=-1)
    hs, hj = HRT(p, 5, 640, 960, 1330, T(p, 2, 6, -.1), 1.8, 7)
    html, css, tj = NOMBRE(p, "MUY QUERIDO", 300, 108, "#ffcf6e", T(p, 2, 5, -.05), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 80) + PAR(p, "far", -14, 14) + WAVE(f"{p}c", .2, d) + TALK(f"{p}c", d, 0, .4) + BLINK(f"{p}c", [.7, 1.8]) + PBREATH(f"{p}a", d, 3, 1.3) + PBREATH(f"{p}b", d, 3, 1.5) + hj + tj
    return wrap(p, s + hs, js, html, css)

# ---------------------------------------------------------------- 6 · oía las confesiones de todo el pueblo (el confesionario)
def s06():
    p = "s06"; d = DUR[p]
    s = defs(p) + iglesia_int(p) + DARK(.22)
    s += confesionario(f"{p}k", p, 540, 1560, 1.3) + penitente(f"{p}n", p, 250, 1640, 1.05, 1, "night") + penitente(f"{p}m", p, 900, 1650, 1.0, -1, "night")
    s += BUB(330, 1290, f"{p}-wh", .8, -1) + BUB(300, 1290, f"{p}-wh", .7, -1)
    html, css, tj = NOMBRE(p, "CONFESIONES", 300, 104, "#ffcf6e", T(p, 2, 10, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FLK(f".{p}-cd", d, .6, 1, .13, 6) + BUBS(p, "wh", 96, -80, .5, 1.2, .5, (.4, .9)) + SWING(f"#{p}n-head", -3, 3, .6, d, 0, "28 -246") + tj
    js += FT(f"#{p}k-cur", {"scaleX": 1, "transformOrigin": "50% 0%"}, {"scaleX": .93, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · la gente le contaba sus secretos (susurran al cura)
def s07():
    p = "s07"; d = DUR[p]
    s = PLAZA(p, 31, lit=(0, 3)) + fog(p, [1100, 1300], .12)
    s += man(f"{p}b", p, 120, 1650, 1.2, "side", "sad", tint="dusk") + wom(f"{p}a", p, 380, 1640, 1.2, "side", "sad", tint="dusk", shirt="#e8d8b8", skirt="#7a3a5a", scarf="#c0392b")
    s += cura(f"{p}c", p, 780, 1650, 1.3, tint="dusk", head=True, state="calm", flip=-1)
    s += BUB(470, 1290, f"{p}-wh", .8, -1) + BUB(440, 1290, f"{p}-wh", .7, -1) + BUB(210, 1300, f"{p}-wh", .7, -1)
    html, css, tj = NOMBRE(p, "SECRETOS", 300, 112, "#ffcf6e", T(p, 3, 5, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 80) + PAR(p, "far", -14, 14) + BUBS(p, "wh", 200, -30, .3, 1.1, .35, (.4, .95)) + TALK(f"{p}a", d, 0, .3) + TALK(f"{p}b", d, .15, .34) + BLINK(f"{p}c", [.6, 1.6]) + PBREATH(f"{p}c", d, 3, 1.4) + tj
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · seguros de que él los guardaría (el candado se cierra… y se rompe en «Pero»)
def s08():
    p = "s08"; d = DUR[p]; tg = T(p, 3, 11, -.12); tp = T(p, 4, 0, -.1)
    pos = ((140, 1240), (150, 1420), (940, 1250), (930, 1430), (180, 1580), (900, 1600))
    s = defs(p, "dark") + sky(p, "dark") + f'<circle cx="540" cy="1360" r="640" fill="url(#{p}-lamp)" opacity=".5"/>'
    s += "".join(BUB(x, y, f"{p}-b{k}", .75, 1 if x < 540 else -1) for k, (x, y) in enumerate(pos))
    s += candado(f"{p}k", p, 540, 1380, 1.3, open_=True)
    s += f'<path id="{p}-cr" d="M520 1310 L498 1368 L546 1408 L506 1470 L540 1540" stroke="#ff4a3a" stroke-width="10" fill="none" stroke-linejoin="round" opacity="0"/>'
    s += f'<rect id="{p}-red" width="1080" height="1920" fill="#c0201a" opacity="0"/><rect id="{p}-gl" width="1080" height="1920" fill="#ffd77a" opacity="0"/>'
    html, css = TITLE2(p, "SEGUROS", "DE GUARDARLOS", 292, 124, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10)
    for k, (bx, by) in enumerate(pos):
        t1 = round(.2 + k * .22, 2)
        js += FT(f".{p}-b{k}", {"x": 0, "y": 0, "opacity": 0, "scale": .95}, {"x": 540 - bx, "y": 1380 - by, "opacity": 1, "scale": .3, "duration": .9, "ease": "power2.in", "immediateRender": False}, t1) + TO(f".{p}-b{k}", {"opacity": 0, "duration": .15}, round(t1 + .78, 2))
    js += FT(f"#{p}k-sh", {"y": 0}, {"y": 54, "duration": .22, "ease": "power3.in", "immediateRender": False}, round(tg - .1, 3)) + TO(f"#{p}-gl", {"opacity": .35, "duration": .06}, round(tg + .1, 3)) + TO(f"#{p}-gl", {"opacity": 0, "duration": .4}, round(tg + .16, 3))
    js += SHAKE(p, tg + .1, 12, 5, .045) + SWING(f"#{p}k-bd", -1.2, 1.2, .5, d, 0, "0 40")
    js += TO(f"#{p}-cr", {"opacity": 1, "duration": .08}, tp) + TO(f"#{p}-red", {"opacity": .28, "duration": .1}, tp) + TO(f"#{p}-red", {"opacity": 0, "duration": .6}, round(tp + .15, 3))
    js += TO(f"#{p}k-sh", {"y": -70, "rotation": 16, "svgOrigin": "0 -40", "duration": .28, "ease": "back.out(2)"}, tp) + SHAKE(p, tp, 18, 7, .04) + TIN(f"#{p}-t", .2, tp - .15)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 9 · pero el cura tenía la lengua suelta (primer plano, burbujas de chisme)
def s09():
    p = "s09"; d = DUR[p]; tl_ = T(p, 4, 5, -.1)
    s = defs(p, "amber") + sky(p, "amber") + DARK(.3) + f'<circle cx="540" cy="1300" r="560" fill="url(#{p}-lamp)" opacity=".6"/>'
    s += cura(f"{p}c", p, 540, 1760, 2.1, tint="amber", head=True, state="calm", tongue=True) + WARM(.1)
    s += "".join(BUB(540 + dx, 1090, f"{p}-ch", .8, -1 if k % 2 else 1) for k, dx in enumerate((-120, 40, 160, -40, 90)))
    html, css = TITLE2(p, "LENGUA", "SUELTA", 292, 150, "#f6f1de", "#ff7a4a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FLOATUP(f".{p}-ch", .2, -400, 0, 1.5, .26, 12, (.5, 1.0)) + TALK(f"{p}c", d, 0, .24) + BLINK(f"{p}c", [.9, 1.7], 0, -270)
    js += FT(f"#{p}c-tg", {"rotation": -9, "svgOrigin": "0 32"}, {"rotation": 9, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .2)}, 0) + TIN(f"#{p}-t", tl_, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 10 · lo que oía en el confesionario (la rejilla, el cura escucha)
def s10():
    p = "s10"; d = DUR[p]
    s = defs(p, "amber") + '<rect width="1080" height="1920" fill="#2a1a10"/>'
    s += "".join(f'<path d="M0 {y} L1080 {y}" stroke="#000" stroke-opacity=".18" stroke-width="4"/>' for y in range(60, 1920, 90))
    s += f'<clipPath id="{p}-wc"><rect x="250" y="470" width="580" height="520"/></clipPath><rect x="250" y="470" width="580" height="520" fill="#07050a"/>'
    s += f'<g clip-path="url(#{p}-wc)"><circle cx="540" cy="740" r="320" fill="url(#{p}-lamp)" opacity=".5"/>' + cura(f"{p}c", p, 540, 1200, 1.7, tint="amber", head=True, state="calm", face="front") + '</g>'
    lat = "".join(f'<path d="M{250 + k * 72.5} 470 L{250 + k * 72.5} 990" stroke="#4a2e1c" stroke-width="10"/>' for k in range(1, 8)) + "".join(f'<path d="M250 {470 + k * 74} L830 {470 + k * 74}" stroke="#4a2e1c" stroke-width="10"/>' for k in range(1, 7))
    s += lat + '<rect x="238" y="458" width="604" height="544" fill="none" stroke="#6a4426" stroke-width="26"/><rect x="238" y="458" width="604" height="544" fill="none" stroke="#2a1a0e" stroke-width="6"/>'
    s += penitente(f"{p}n", p, 210, 1640, 1.6, 1, "amber") + BUB(330, 1250, f"{p}-wh", .85, -1) + BUB(300, 1250, f"{p}-wh", .7, -1) + WARM(.12)
    html = f'<div id="{p}-lab">LO QUE OÍA</div>'; css = TITLE_CSS(f"#{p}-lab", 296, 100, "#ffcf6e")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + BUBS(p, "wh", 150, -400, .3, 1.5, .6, (.4, .9)) + SWING(f"#{p}c-head", -3, 3, .9, d, 0, "0 40") + BLINK(f"{p}c", [.6, 1.5]) + SWING(f"#{p}n-head", -2.5, 2.5, .5, d, 0, "28 -246") + TIN(f"#{p}-lab", .1, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · lo repetía en las calles (cuenta lo que oyó a los vecinos)
def s11():
    p = "s11"; d = DUR[p]
    s = PLAZA(p, 41, lit=(1, 2)) + fog(p, [1100, 1300], .12)
    s += cura(f"{p}c", p, 250, 1650, 1.3, tint="dusk", head=True, state="laugh") + wom(f"{p}a", p, 690, 1640, 1.15, "side", "surprised", tint="dusk", flip=-1, shirt="#e8d8b8", skirt="#7a3a5a", scarf="#c0392b")
    s += man(f"{p}b", p, 930, 1650, 1.15, "side", "surprised", tint="dusk", flip=-1)
    s += BUB(410, 1270, f"{p}-wh", .85, -1) + BUB(380, 1270, f"{p}-wh", .75, -1) + BUB(350, 1270, f"{p}-wh", .7, -1)
    html, css, tj = NOMBRE(p, "EN LAS CALLES", 300, 104, "#ffcf6e", T(p, 5, 6, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 80) + PAR(p, "far", -14, 14) + BUBS(p, "wh", 330, -20, .2, 1.1, .3, (.4, .95)) + TALK(f"{p}c", d, 0, .26) + PBREATH(f"{p}a", d, 3, 1.2) + PBREATH(f"{p}b", d, 3, 1.4) + tj
    js += SWING(f"#{p}a-head", -4, 4, .5, d, 0, "0 40") + SWING(f"#{p}b-head", -3, 3, .6, d, .1, "0 40")
    return wrap(p, s, js, html, css)


# =========================================================== ESCENAS 12-22
# ---------------------------------------------------------------- 12 · los secretos corrían de casa en casa (globos que saltan de casa en casa)
def s12():
    p = "s12"; d = DUR[p]
    s = PLAZA(p, 51, pal="night", lit=(0, 1, 2, 3), moon_xy=(880, 640, 85)) + fog(p, [1100, 1300], .14)
    s += man(f"{p}a", p, 300, 1490, .85, "side", "calm", tint="night") + wom(f"{p}b", p, 780, 1500, .85, "side", "calm", tint="night", flip=-1, scarf="#c0392b")
    s += "".join(BUB(120, 960, f"{p}-b{k}", .9, 1) for k in range(3))
    html, css, tj = NOMBRE(p, "DE CASA EN CASA", 300, 100, "#ffcf6e", T(p, 6, 2, -.1), d - .45)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 80) + PAR(p, "far", -14, 14) + PBREATH(f"{p}a", d, 3, 1.2) + PBREATH(f"{p}b", d, 3, 1.4)
    for k in range(3):
        t1 = round(.15 + k * .5, 2)
        js += FT(f".{p}-b{k}", {"x": 0, "opacity": 0}, {"x": 840, "opacity": 1, "duration": 1.9, "ease": "none", "immediateRender": False}, t1) + TO(f".{p}-b{k}", {"opacity": 0, "duration": .3}, round(t1 + 1.7, 2))
        js += FT(f".{p}-b{k}", {"y": 0}, {"y": -110, "duration": .26, "ease": "power2.out", "yoyo": True, "repeat": 7, "immediateRender": False}, t1)
    return wrap(p, s, js + tj, html, css)

# ---------------------------------------------------------------- 13 · las familias se rompían (el corazón se parte, padre y madre se separan)
def s13():
    p = "s13"; d = DUR[p]; tb = T(p, 6, 11, -.15)
    s = cuarto(p, "#4a2e1c", "#2a1a10", "#0a1430", (800, 440, 200, 280)) + WARM(.1) + f'<circle cx="540" cy="1250" r="720" fill="url(#{p}-lamp)" opacity=".35"/>'
    s = defs(p, "amber") + s
    s += MV(f"{p}a", man(f"{p}a", p, 0, 0, 1.0, "side", "angry", tint="amber", hat=False)) + MV(f"{p}b", wom(f"{p}b", p, 0, 0, 1.0, "side", "sad", tint="amber", flip=-1, apron="#cfc3a8"))
    s += child(f"{p}k", p, 540, 1680, 1.05, True, "amber", "sad") + corazon_roto(f"{p}h", 540, 730, 1.3)
    html, css = TITLE2(p, "SE ROMPÍAN", "LAS FAMILIAS", 292, 100, "#f6f1de", "#ff7a4a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + MOVE(f"{p}a", 280, 280, 0, .1, 1650, 1650, 1.25, 1.25) + MOVE(f"{p}b", 800, 800, 0, .1, 1650, 1650, 1.25, 1.25)
    js += MOVE(f"{p}a", 280, 190, round(tb, 2), round(tb + .8, 2), 1650, 1650, 1.25, 1.25, "power2.out", False) + MOVE(f"{p}b", 800, 890, round(tb, 2), round(tb + .8, 2), 1650, 1650, 1.25, 1.25, "power2.out", False)
    js += FT(f"#{p}h-hl", {"x": 0, "rotation": 0, "svgOrigin": "0 90"}, {"x": -48, "rotation": -22, "duration": .5, "ease": "back.out(1.6)", "immediateRender": False}, round(tb + .08, 3))
    js += FT(f"#{p}h-hr", {"x": 0, "rotation": 0, "svgOrigin": "0 90"}, {"x": 48, "rotation": 22, "duration": .5, "ease": "back.out(1.6)", "immediateRender": False}, round(tb + .08, 3))
    js += FT(f"#{p}h-cr", {"opacity": 0}, {"opacity": 1, "duration": .05}, round(tb, 3)) + SHAKE(p, tb, 12, 5, .045)
    js += SWING(f"#{p}h-hl", -2, 2, .3, tb - .1, 0, "0 90") + PBREATH(f"{p}k", d, 3, 1.2) + TIN(f"#{p}-t", .1, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · una noche de tormenta la campana sonó sola (tormenta, rayos, la campana loca)
def s14():
    p = "s14"; d = DUR[p]; cx, cy = 540, 1176
    ry_s, ry_j = RAYOS(p, [(.55, 300, 300, 250, 900, 3), (1.7, 840, 300, 790, 880, 5)])
    s = defs(p, "tormenta") + sky(p, "tormenta") + clouds(p, 7, [300, 520, 760], "#0a1020", .85)
    s += f'<g class="{p}-far">' + mountains(p, 1560, [("#080e22", 260, "#1c2a5a"), ("#0a1230", 180, "#22346a")]) + '</g>' + hills(p, 1600, "#080e22", 3, 50)
    s += '<rect x="-40" y="1692" width="1160" height="260" fill="#070c14"/>' + empedrado(p, 1692, 1920, 23, rows=6)
    s += house(p, 130, 1692, .56, lit=True, wall="#222a44", roof="#1a1218", door="#16100c", balcony=False, seed=1) + house(p, 950, 1692, .56, lit=False, wall="#222a44", roof="#1a1218", door="#16100c", balcony=False, glow=False, seed=2)
    s += fog(p, [1520, 1690], .2) + campanario(f"{p}t", p, 540, 1700, 1.0) + "".join(RINGS_SVG(p, cx, cy, 2, "#dce8ff", f"ring{k}", 4) for k in range(4)) + rain(p, 4, 90) + ry_s
    html, css, tj = NOMBRE(p, "TORMENTA", 300, 150, "#f6f1de", T(p, 7, 3, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FOG(p, 140) + CLOUDS(p, 160) + PAR(p, "far", -14, 14) + ry_j + FT(f"#{p}-rain", {"y": 0}, {"y": 80, "duration": .25, "ease": "none", "repeat": int(d / .25)}, 0)
    js += SWING(f"#{p}t-b", -26, 26, .45, d, T(p, 7, 5, -.1)) + FT(f"#{p}t-b-cl", {"rotation": 18, "svgOrigin": "0 120"}, {"rotation": -18, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .45)}, 0)
    for k in range(4): js += RINGS_JS(p, cx, cy, round(T(p, 7, 5, -.05) + k * .9, 2), 2, .16, 1.6, 6, .55, f"ring{k}")
    return wrap(p, s, js + tj, html, css)

# ---------------------------------------------------------------- 15 · al amanecer (el pueblo corre a la iglesia)
def s15():
    p = "s15"; d = DUR[p]
    s = BG_PUEBLO(p, None, 1000, 71, pal="dawn", lit=(), star_n=0, wall="#4a4a62", roof="#3a2a34") + fog(p, [1100, 1300], .16)
    s += man(f"{p}a", p, 100, 1560, 1.0, "side", "scared", tint="dawn") + wom(f"{p}b", p, 980, 1580, 1.0, "side", "scared", tint="dawn", flip=-1, scarf="#c0392b") + man(f"{p}c", p, 40, 1700, 1.2, "side", "surprised", tint="dawn", hat=False)
    html, css, tj = NOMBRE(p, "AL AMANECER", 300, 108, "#ffcf6e", T(p, 7, 9, -.1), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -8) + FOG(p, 80) + PAR(p, "far", -10, 10) + WALK(f"{p}a", 100, 430, 0, d - .2, .42, 26, ("aL", "aR"), 8) + WALK(f"{p}b", 980, 700, 0, d - .2, .42, 26, ("aL", "aR"), 8) + WALK(f"{p}c", 40, 380, .1, d - .2, .4, 28, ("aL", "aR"), 9) + tj
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 16 · lo hallaron en el altar (interior al amanecer, gente entrando)
def s16():
    p = "s16"; d = DUR[p]
    s = defs(p, "dawn") + iglesia_int(p, True) + DARK(.12)
    s += f'<circle cx="540" cy="1020" r="260" fill="url(#{p}-aura)" opacity=".8"/>' + cura(f"{p}c", p, 540, 1130, .62, tint="dawn")
    s += man(f"{p}a", p, 330, 1580, .95, "back", "calm", tint="dawn", hat=False) + wom(f"{p}b", p, 540, 1610, 1.0, "back", "calm", tint="dawn") + man(f"{p}d", p, 760, 1580, .95, "back", "calm", tint="dawn", hat=False)
    html, css, tj = NOMBRE(p, "EL ALTAR", 300, 120, "#ffcf6e", .08, d - .45)
    js = CAM(p, 1.0, 1.18, 0, 0, 0, -30) + PULSE(f".{p}-ray", d, .6, .9) + FLK(f".{p}-cd", d, .6, 1, .13, 16) + PBREATH(f"{p}a", d, 3, 1.2) + PBREATH(f"{p}b", d, 3, 1.3) + PBREATH(f"{p}d", d, 3, 1.1)
    js += FT(f"#{p}c-mist", {"y": 0, "opacity": .6}, {"y": -12, "opacity": 1, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    return wrap(p, s, js + tj, html, css)

# ---------------------------------------------------------------- 17 · sin cabeza (revelación: el cuello vacío)
def s17():
    p = "s17"; d = DUR[p]
    s = defs(p, "dawn") + iglesia_int(p, True) + DARK(.5) + f'<circle cx="540" cy="1180" r="560" fill="url(#{p}-aura)" opacity=".7"/>'
    s += cura(f"{p}c", p, 540, 1900, 2.1, tint="dawn")
    html = f'<div id="{p}-title"><span>SIN CABEZA</span></div>'; css = TITLE_CSS(f"#{p}-title", 292, 170, "#ff5a4a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + FT(f"#{p}c-mist", {"y": 0, "opacity": .5}, {"y": -28, "opacity": 1, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + FT(f"#{p}c", {"rotation": -.8, "svgOrigin": "0 0"}, {"rotation": .8, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    js += TO(f"#{p}c-aL", {"rotation": 6, "svgOrigin": "0 0", "duration": .8, "ease": "sine.inOut"}, 0) + TO(f"#{p}c-aR", {"rotation": -6, "svgOrigin": "0 0", "duration": .8, "ease": "sine.inOut"}, 0) + SHAKE(p, T(p, 7, 16, -.05), 8, 4, .05) + TIN(f"#{p}-title", T(p, 7, 16, -.12), d - .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · nunca la encontraron (la buscan con faroles en la iglesia)
def s18():
    p = "s18"; d = DUR[p]
    s = defs(p, "night") + iglesia_int(p, False) + DARK(.2)
    xs = (250, 560, 850)
    s += man(f"{p}a", p, xs[0], 1600, 1.05, "back", "calm", tint="night", hat=False) + wom(f"{p}b", p, xs[1], 1620, 1.1, "back", "calm", tint="night") + man(f"{p}d", p, xs[2], 1600, 1.05, "back", "calm", tint="night", hat=False)
    s += "".join(lantern(f"{p}l{k}", p, x + (-100 if k < 2 else 100), 1500, .95) for k, x in enumerate(xs))
    html, css = TITLE2(p, "NUNCA LA", "ENCONTRARON", 292, 112, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FLK(f".{p}-cd", d, .6, 1, .13, 18)
    for k, (nm, ph) in enumerate((("a", 0), ("b", .3), ("d", .6))):
        js += SWING(f"#{p}{nm}-head", -14, 14, .9, d, ph, "0 40") + PBREATH(f"{p}{nm}", d, 3, 1.2) + SWING(f"#{p}l{k}-lamp", -4, 4, .8, d, ph, "0 -80")
    js += TIN(f"#{p}-t", T(p, 7, 18, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 19 · desde entonces camina por las calles empedradas (el cura cruza la plaza)
def s19():
    p = "s19"; d = DUR[p]
    s = BG_PUEBLO(p, (900, 800, 78), 1000, 61, lit=(1,)) + farol_poste(p, 780, 1420, 1.6) + fog(p, [1100, 1300], .2)
    s += MV(f"{p}c", f'<circle cx="0" cy="-150" r="260" fill="url(#{p}-aura)"/>' + cura(f"{p}c", p, 0, 0, 1.0, tint="night", face="front"))
    html, css = TITLE2(p, "CALLES", "EMPEDRADAS", 292, 126, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FOG(p, 90) + PAR(p, "far", -14, 14)
    js += MOVE(f"{p}c", -140, 1220, 0, d + .2, 1640, 1640, 1.5, 1.5) + STEP(f"{p}c", 0, d, .9, 14, ("aL", "aR"), 6) + FT(f"#{p}c-mist", {"y": 0, "opacity": .6}, {"y": -16, "opacity": 1, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += TIN(f"#{p}-t", T(p, 8, 5, -.15), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · con su sotana negra, buscando su cabeza (a tientas)
def s20():
    p = "s20"; d = DUR[p]
    s, pr = STREET(p, seed=6, moon_xy=(540, 700, 70), fogy=(1000, 1200))
    s += f'<circle cx="540" cy="1380" r="520" fill="url(#{p}-aura)" opacity=".8"/>' + cura(f"{p}c", p, 540, 1740, 1.75, tint="night", face="front")
    html, css = TITLE2(p, "BUSCANDO", "SU CABEZA", 292, 130, "#f6f1de", "#ff7a4a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -8) + FOG(p, 100)
    js += FT(f"#{p}c-aL", {"rotation": 50, "svgOrigin": "0 0"}, {"rotation": 105, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .8), "immediateRender": False}, 0)
    js += FT(f"#{p}c-aR", {"rotation": -105, "svgOrigin": "0 0"}, {"rotation": -50, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .9), "immediateRender": False}, 0)
    js += FT(f"#{p}c-body", {"rotation": -2.5, "svgOrigin": "0 0"}, {"rotation": 2.5, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / 1.1)}, 0) + FT(f"#{p}c-mist", {"y": 0, "opacity": .6}, {"y": -20, "opacity": 1, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .9)}, 0)
    js += TIN(f"#{p}-t", T(p, 8, 11, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · antes de verlo, se oye la campana (calle con niebla, la torre al fondo)
def s21():
    p = "s21"; d = DUR[p]; cx, cy = 540, 668
    s, pr = STREET(p, seed=8, moon_xy=(160, 520, 58), fogy=(900, 1000, 1120))
    s += campanario(f"{p}t", p, 540, 900, .45) + fog(p, [900, 1040, 1200], .22) + "".join(RINGS_SVG(p, cx, cy, 2, "#dce8ff", f"ring{k}", 4) for k in range(3))
    html, css, tj = NOMBRE(p, "LA CAMPANA", 292, 140, "#f6f1de", T(p, 9, 5, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FOG(p, 140) + SWING(f"#{p}t-b", -16, 16, .6, d, .1) + FT(f"#{p}t-b-cl", {"rotation": 12, "svgOrigin": "0 120"}, {"rotation": -12, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .6)}, 0)
    for k in range(3): js += RINGS_JS(p, cx, cy, round(T(p, 9, 5, -.05) + k * .9, 2), 2, .18, 1.9, 7, .5, f"ring{k}")
    return wrap(p, s, js + tj, html, css)

# ---------------------------------------------------------------- 22 · y sus pasos sobre las piedras (la sotana avanza; ondas en cada pisada)
def s22():
    p = "s22"; d = DUR[p]; per = .8
    s = defs(p, "night") + sky(p, "night") + stars(p, 22, 80, 900) + f'<rect y="1000" width="1080" height="920" fill="#0a1018"/>' + empedrado(p, 1000, 1920, 22, rows=12) + fog(p, [1200, 1500], .2)
    s += "".join(RINGS_SVG(p, 540 + (-70 if k % 2 == 0 else 70), 1730, 1, "#9fb4e8", f"st{k}", 5) for k in range(6)) + f'<circle cx="540" cy="1360" r="560" fill="url(#{p}-aura)" opacity=".8"/>'
    s += cura(f"{p}c", p, 540, 1740, 2.4, tint="night", face="front", mist=False)
    html, css, tj = NOMBRE(p, "SUS PASOS", 300, 130, "#f6f1de", T(p, 9, 8, -.1), d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -12) + FOG(p, 90) + STEP(f"{p}c", 0, d, per, 16, ("aL", "aR"), 8)
    for k in range(6):
        tk = round(.2 + k * per / 2, 2)
        if tk < d - .5:
            js += FT(f".{p}-st{k}", {"scaleX": .2, "scaleY": .08, "opacity": 0, "svgOrigin": f"{540 + (-70 if k % 2 == 0 else 70)} 1730"}, {"scaleX": 6, "scaleY": 1.8, "opacity": .7, "duration": 1.2, "ease": "power1.out", "immediateRender": False}, tk)
            js += TO(f".{p}-st{k}", {"opacity": 0, "duration": .5}, round(tk + .6, 2)) + SHAKE(p, tk, 5, 3, .04)
    return wrap(p, s, js + tj, html, css)


# =========================================================== ESCENAS 23-33
def WALLBG(p, seed=2, moon_xy=(960, 430, 60), roof_y=560):
    """muro de casa nocturno con alero, sobre adoquines (para puertas en primer plano)"""
    s = defs(p) + sky(p) + stars(p, seed, 70, 700) + (moon(p, *moon_xy) if moon_xy else "")
    s += f'<rect x="-40" y="{roof_y + 120}" width="1160" height="1300" fill="#2a3350"/><path d="M-60 {roof_y} L1140 {roof_y} L1140 {roof_y + 130} L-60 {roof_y + 130}Z" fill="#241a22"/>'
    s += "".join(f'<path d="M{x} {roof_y} L{x - 14} {roof_y + 130}" stroke="#000" stroke-opacity=".2" stroke-width="3"/>' for x in range(0, 1140, 44))
    s += "".join(f'<path d="M-40 {y} L1120 {y}" stroke="#000" stroke-opacity=".12" stroke-width="3"/>' for y in range(roof_y + 200, 1700, 80))
    return s + '<rect x="-40" y="1700" width="1160" height="260" fill="#0a1018"/>' + empedrado(p, 1700, 1920, seed + 22, rows=5)

# ---------------------------------------------------------------- 23 · busca a los que hablan de más (chismosas; el cura al fondo)
def s23():
    p = "s23"; d = DUR[p]
    s = PLAZA(p, 81, pal="night", lit=(0, 2), moon_xy=(880, 650, 85)) + fog(p, [1100, 1300], .16)
    s += f'<circle cx="840" cy="1300" r="330" fill="url(#{p}-aura)" opacity=".6"/>' + cura(f"{p}c", p, 840, 1400, .75, tint="night", flip=-1)
    s += wom(f"{p}a", p, 250, 1660, 1.3, "side", "laugh", tint="night", scarf="#c0392b") + wom(f"{p}b", p, 520, 1670, 1.3, "side", "laugh", tint="night", flip=-1, skirt="#2e5a4a", hairstyle="braid")
    s += BUB(330, 1270, f"{p}-wh", .85, -1) + BUB(430, 1230, f"{p}-wh", .75, 1)
    html, css = TITLE2(p, "HABLAN", "DE MÁS", 292, 150, "#f6f1de", "#ff7a4a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 80) + PAR(p, "far", -14, 14) + BUBS(p, "wh", 0, -90, .2, 1.0, .5, (.5, 1.0)) + TALK(f"{p}a", d, 0, .26) + TALK(f"{p}b", d, .13, .3)
    js += FT(f"#{p}c-mist", {"y": 0, "opacity": .6}, {"y": -14, "opacity": 1, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + FT(f"#{p}c-pos", {"opacity": .75}, {"opacity": 1, "duration": 1.2, "ease": "sine.inOut"}, 0) + TIN(f"#{p}-t", T(p, 10, 3, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · al chismoso, al traidor (dos viñetas)
def s24():
    p = "s24"; d = DUR[p]; ta = T(p, 10, 8, -.1); tb = T(p, 10, 10, -.1)
    s = PLAZA(p, 91, pal="night", lit=(1, 2), moon_xy=(160, 650, 80)) + fog(p, [1100, 1300], .16)
    A = man(f"{p}a", p, 300, 1650, 1.3, "side", "laugh", tint="night") + man(f"{p}b", p, 700, 1650, 1.3, "side", "surprised", tint="night", flip=-1, hat=False, shirt="#9a7a54") + BUB(500, 1280, f"{p}-wh", .8, -1) + BUB(470, 1260, f"{p}-wh", .7, 1)
    B = man(f"{p}c", p, 500, 1660, 1.35, "front", "laugh", tint="night", shirt="#7a2e2e", mustache=True) + f'<g id="{p}-pur">' + bolsa_monedas(760, 1480, 1.9, 8) + '</g>' + f'<circle cx="760" cy="1450" r="180" fill="url(#{p}-gold)" opacity=".5"/>'
    s += f'<g id="{p}-A">{A}</g><g id="{p}-B" opacity="0">{B}</g>'
    html = f'<div id="{p}-la">CHISMOSO</div><div id="{p}-lb">TRAIDOR</div>'
    css = TITLE_CSS(f"#{p}-la", 300, 150, "#ffcf6e") + TITLE_CSS(f"#{p}-lb", 300, 150, "#ff5a4a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 80) + PAR(p, "far", -14, 14) + BUBS(p, "wh", 0, -80, .15, 1.0, .45, (.5, 1.0)) + TALK(f"{p}a", d, 0, .26) + PBREATH(f"{p}b", d, 3, 1.1)
    js += TO(f"#{p}-A", {"opacity": 0, "duration": .25}, round(tb - .12, 3)) + FT(f"#{p}-B", {"opacity": 0}, {"opacity": 1, "duration": .3}, round(tb - .1, 3))
    js += FT(f"#{p}-pur", {"y": 0, "rotation": -6, "svgOrigin": "760 1480"}, {"y": -14, "rotation": 6, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, 0) + BLINK(f"{p}c", [1.4, 2.1], 0, -270)
    js += TIN(f"#{p}-la", ta, round(tb - .25, 3)) + TIN(f"#{p}-lb", tb, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 25 · no dice una palabra (el cura calla)
def s25():
    p = "s25"; d = DUR[p]
    s, pr = STREET(p, seed=10, moon_xy=(160, 560, 64), fogy=(1000, 1200))
    s += f'<circle cx="540" cy="1400" r="500" fill="url(#{p}-aura)" opacity=".7"/>' + cura(f"{p}c", p, 540, 1720, 1.5, tint="night", face="front") + BUB(540, 1120, f"{p}-wh", 1.2, -1, 0, True, "#cfd9ee")
    html, css = TITLE2(p, "NO DICE", "UNA PALABRA", 292, 126, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + FOG(p, 90) + FT(f"#{p}c-mist", {"y": 0, "opacity": .6}, {"y": -18, "opacity": 1, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += FT(f".{p}-wh", {"scale": .6, "opacity": 0}, {"scale": 1.2, "opacity": 1, "duration": .5, "ease": "back.out(1.8)", "immediateRender": False}, T(p, 11, 2, -.1)) + FT(f"#{p}c-body", {"rotation": -1.5, "svgOrigin": "0 0"}, {"rotation": 1.5, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += TIN(f"#{p}-t", T(p, 11, 0, -.05), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · se detiene frente a la puerta, y espera
def s26():
    p = "s26"; d = DUR[p]; ts = round(T(p, 11, 6, -.2), 2)
    s = WALLBG(p, 12, (160, 440, 60)) + puerta_c(f"{p}d", p, 540, 1700, 1.25, lit=False) + f'<circle cx="540" cy="1500" r="460" fill="url(#{p}-aura)" opacity=".6"/>'
    s += MV(f"{p}c", cura(f"{p}c", p, 0, 0, 1.0, tint="night", face="front")) + fog(p, [1650, 1790], .2)
    html = f'<div id="{p}-lab">ESPERA</div>'; css = TITLE_CSS(f"#{p}-lab", 292, 160, "#ff7a4a")
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -20) + FOG(p, 80) + MOVE(f"{p}c", -160, 540, 0, ts, 1740, 1740, 1.35, 1.35, "power2.out") + STEP(f"{p}c", 0, ts, .9, 14, ("aL", "aR"), 6)
    js += FT(f"#{p}d-dlt", {"opacity": 0}, {"opacity": .9, "duration": .4}, .2) + FT(f"#{p}c-mist", {"y": 0, "opacity": .6}, {"y": -16, "opacity": 1, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0)
    js += FT(f"#{p}c-body", {"rotation": -1.2, "svgOrigin": "0 0"}, {"rotation": 1.2, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, ts) + TIN(f"#{p}-lab", T(p, 11, 12, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · cuando suena la campana (la familia escucha, asustada)
def s27():
    p = "s27"; d = DUR[p]; tb = T(p, 12, 3, -.15); cx, cy = 190, 670
    s = defs(p, "amber") + cuarto(p, "#4a2e1c", "#2a1a10", "#0a1430", (70, 520, 240, 300)) + WARM(.08) + DARK(.18)
    s += "".join(RINGS_SVG(p, cx, cy, 2, "#cfe0ff", f"ring{k}", 5) for k in range(3))
    s += man(f"{p}a", p, 560, 1650, 1.25, "front", "scared", tint="amber", hat=False) + wom(f"{p}b", p, 800, 1660, 1.25, "front", "scared", tint="amber", apron="#cfc3a8") + child(f"{p}k", p, 680, 1700, 1.15, True, "amber", "scared")
    html, css = TITLE2(p, "SUENA LA", "CAMPANA", 292, 140, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + PBREATH(f"{p}a", d, 3, .8) + PBREATH(f"{p}b", d, 3, .7) + PBREATH(f"{p}k", d, 3, .6) + SWING(f"#{p}a-head", -5, 5, .5, d, 0, "0 40") + SWING(f"#{p}b-head", -5, 5, .45, d, 0, "0 40")
    for k in range(3): js += RINGS_JS(p, cx, cy, round(tb + k * .9, 2), 2, .16, 1.6, 6, .5, f"ring{k}")
    js += SHAKE(p, tb, 7, 4, .05) + TIN(f"#{p}-t", tb, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · quedarse adentro, en silencio (la vela se apaga)
def s28():
    p = "s28"; d = DUR[p]; tb = T(p, 12, 12, -.2)
    s = defs(p, "amber") + cuarto(p, "#4a2e1c", "#2a1a10", "#0a1430", (780, 520, 220, 300)) + f'<circle cx="640" cy="1400" r="640" fill="url(#{p}-lamp)" opacity=".6"/>'
    s += man(f"{p}a", p, 170, 1660, 1.25, "side", "scared", tint="amber", hat=False) + child(f"{p}k", p, 400, 1700, 1.15, True, "amber", "scared", -1) + wom(f"{p}b", p, 900, 1660, 1.25, "side", "scared", tint="amber", flip=-1, apron="#cfc3a8")
    s += mesita_vela(f"{p}v", p, 650, 1700, 1.55, True) + f'<rect id="{p}-dk" width="1080" height="1920" fill="#02030a" opacity="0"/>'
    html = f'<div id="{p}-lab">EN SILENCIO</div>'; css = TITLE_CSS(f"#{p}-lab", 292, 150, "#f6f1de")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + PBREATH(f"{p}a", d, 3, .9) + PBREATH(f"{p}k", d, 3, .8) + PBREATH(f"{p}b", d, 3, 1.0) + FLK(f"#{p}v-fl", tb, .7, 1, .12, 28) + FLK(f"#{p}v-lg", tb, .6, 1, .12, 29)
    js += TO(f"#{p}v-fl", {"opacity": 0, "duration": .08}, round(tb, 3)) + TO(f"#{p}v-lg", {"opacity": 0, "duration": .2}, round(tb, 3)) + TO(f"#{p}-dk", {"opacity": .86, "duration": .35}, round(tb + .02, 3)) + TIN(f"#{p}-lab", round(tb + .35, 3), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · tarjeta «MINIHISTORIA»
def s29():
    p = "s29"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + DARK(.25)
    s += f'<path d="M540 -60 L540 {820 - 150}" stroke="#2a1e14" stroke-width="7"/>' + lantern(f"{p}l", p, 540, 820, 5.4)
    s += fireflies(p, 12, 41, 900, 1700) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FIRE(p, 12) + FT(f"#{p}l-lamp", {"opacity": .8}, {"opacity": 1, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .22)}, 0)
    js += FT(f"#{p}l-lamp", {"rotation": -3, "svgOrigin": "540 -60"}, {"rotation": 3, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "power2.out"}, .15)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .4, "ease": "back.out(1.5)"}, .05) + TO(f"#{p}-title", {"opacity": 0, "duration": .25}, d - .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · en un pueblo de Boyacá (ámbar)
def s30():
    p = "s30"; d = DUR[p]
    s = BG_PUEBLO(p, (850, 560, 70), 1000, 101, pal="amber", lit=(0, 1, 2, 3), star_n=50, wall="#6a4630", roof="#3a2218") + WARM(.1) + fog(p, [1100, 1300], .14) + fireflies(p, 10, 9, 1300, 1800) + farol_poste(p, 110, 1440, 1.5)
    s += man(f"{p}a", p, 160, 1420, .6, "side", "calm", tint="amber") + wom(f"{p}b", p, 940, 1440, .6, "side", "calm", tint="amber", flip=-1, scarf="#c0392b")
    html, css, tj = NOMBRE(p, "PUEBLO DE BOYACÁ", 300, 100, "#ffd27a", .1, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FOG(p, 90) + FIRE(p, 10) + PAR(p, "far", -14, 14) + WALK(f"{p}a", 160, 380, 0, d, .8, 14, ("aL", "aR"), 4) + WALK(f"{p}b", 940, 760, 0, d, .8, 14, ("aL", "aR"), 4) + tj
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · una mujer contaba todos los secretos del barrio
def s31():
    p = "s31"; d = DUR[p]
    s = PLAZA(p, 111, pal="amber", lit=(0, 1, 2, 3), wall="#6a4630", roof="#3a2218") + WARM(.1) + fog(p, [1100, 1300], .12)
    s += MUJER(f"{p}a", p, 540, 1660, 1.35, "front", "laugh", "amber")
    s += "".join(BUB(540 + dx, 1230, f"{p}-w{'l' if dx < 0 else 'r'}", .75, -1 if dx < 0 else 1) for dx in (-140, 140, -60, 60, -190, 190))
    html, css = TITLE2(p, "SECRETOS", "DEL BARRIO", 292, 120, "#f6f1de", "#ffd27a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 80) + PAR(p, "far", -14, 14) + TALK(f"{p}a", d, 0, .24) + BUBS(p, "wl", -220, -170, .3, 1.2, .3, (.4, 1.0)) + BUBS(p, "wr", 220, -170, .4, 1.2, .3, (.4, 1.0)) + SWING(f"#{p}a-aR", -8, 14, .4, d, 0)
    js += TIN(f"#{p}-t", T(p, 13, 12, -.15), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 32 · una noche, asomada a la ventana (aparece en la ventana alta)
def s32():
    p = "s32"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 32, 90, 760) + moon(p, 905, 700, 72) + f'<g class="{p}-far">' + mountains(p, 1560, [("#0c1433", 260, "#2a3a7a"), ("#101b3d", 180, "#34478a")]) + '</g>'
    s += hills(p, 1600, "#0b1330", 3, 50) + '<rect x="-40" y="1690" width="1160" height="260" fill="#0a1018"/>' + empedrado(p, 1690, 1920, 32, rows=6)
    s += house(p, 90, 1690, .56, lit=False, wall="#2b3552", roof="#241a22", door="#16100c", balcony=False, glow=False, seed=1) + house(p, 1000, 1690, .56, lit=False, wall="#2b3552", roof="#241a22", door="#16100c", balcony=False, glow=False, seed=2)
    s += fachada(f"{p}f", p, 540, 1700, 1.0, lit=True, inner=MV(f"{p}a", MUJER(f"{p}a", p, 0, 0, 1.0, "front", "calm", "amber")), door="#4a2e1c") + fog(p, [1560, 1720], .18)
    html, css, tj = NOMBRE(p, "UNA NOCHE", 300, 140, "#f6f1de", T(p, 14, 0, .0) + .1, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FOG(p, 90) + MOVE(f"{p}a", 0, 0, .15, .9, -250, -344, .8, .8, "power2.out") + SWING(f"#{p}a-head", -4, 4, .6, d, .8, "0 40") + BLINK(f"{p}a", [1.2, 2.0], 0, -270) + FT(f"#{p}f-in", {"opacity": .6}, {"opacity": .9, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .3)}, 0) + tj
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · en pleno chisme, sonó la campana (primer plano de la ventana; se paraliza)
def s33():
    p = "s33"; d = DUR[p]; tb = round(lw(p, 14, 9), 2); cx, cy = 540, 1230
    inner = MUJER(f"{p}a", p, 0, -344, .8, "front", "laugh", "amber") + MUJER(f"{p}b", p, 0, -344, .8, "front", "scared", "amber")
    s = defs(p) + f'<rect width="1080" height="1920" fill="#10182c"/>' + fachada(f"{p}f", p, 540, 2320, 2.0, lit=True, inner=inner)
    s += "".join(BUB(450, 1180, f"{p}-wh", .9, 1) for _ in range(3)) + "".join(RINGS_SVG(p, cx, cy, 2, "#cfe0ff", f"ring{k}", 6) for k in range(2)) + f'<rect id="{p}-fl" width="1080" height="1920" fill="#cfe0ff" opacity="0"/>'
    html, css = TITLE2(p, "EN PLENO", "CHISME", 292, 140, "#f6f1de", "#ff7a4a")
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -8) + TALK(f"{p}a", tb, 0, .22) + BUBS(p, "wh", -330, -150, .1, 1.1, .35, (.5, 1.0)) + FT(f"#{p}b-pos", {"opacity": 0}, {"opacity": 1, "duration": .05}, tb) + TO(f"#{p}a-pos", {"opacity": 0, "duration": .05}, tb)
    js += TO(f".{p}-wh", {"opacity": 0, "duration": .1}, tb) + TO(f"#{p}-fl", {"opacity": .4, "duration": .06}, tb) + TO(f"#{p}-fl", {"opacity": 0, "duration": .5}, round(tb + .08, 3)) + SHAKE(p, tb, 14, 6, .045)
    for k in range(2): js += RINGS_JS(p, cx, cy, round(tb + k * .9, 2), 2, .18, 1.8, 7, .6, f"ring{k}")
    js += TIN(f"#{p}-t", .15, tb - .2)
    return wrap(p, s, js, html, css)


# =========================================================== ESCENAS 34-42
def NOCHE_FACHADA(p, seed, inner, fy=1700, fs=1.0):
    """calle nocturna con la fachada de la mujer al centro (para s32 y s36)"""
    s = defs(p) + sky(p) + stars(p, seed, 90, 760) + moon(p, 905, 700, 72) + f'<g class="{p}-far">' + mountains(p, 1560, [("#0c1433", 260, "#2a3a7a"), ("#101b3d", 180, "#34478a")]) + '</g>'
    s += hills(p, 1600, "#0b1330", 3, 50) + f'<rect x="-40" y="{fy - 10}" width="1160" height="400" fill="#0a1018"/>' + empedrado(p, fy - 10, 1920, seed + 2, rows=6)
    s += house(p, 90, fy - 10, .56, lit=False, wall="#2b3552", roof="#241a22", door="#16100c", balcony=False, glow=False, seed=1) + house(p, 1000, fy - 10, .56, lit=False, wall="#2b3552", roof="#241a22", door="#16100c", balcony=False, glow=False, seed=2)
    return s + fachada(f"{p}f", p, 540, fy, fs, lit=True, inner=inner, door="#4a2e1c")

# ---------------------------------------------------------------- 34 · ella siguió hablando (desde la calle, mirando hacia la ventana)
def s34():
    p = "s34"; d = DUR[p]
    inner = MUJER(f"{p}a", p, 0, -344, .8, "front", "angry", "amber")
    s = defs(p) + f'<rect width="1080" height="1920" fill="#10182c"/>' + stars(p, 34, 60, 700) + fachada(f"{p}f", p, 540, 2190, 1.5, lit=True, inner=inner) + fog(p, [1700, 1850], .2)
    s += "".join(BUB(450, 1330, f"{p}-wh", .95, 1) for _ in range(3))
    html, css = TITLE2(p, "SIGUIÓ", "HABLANDO", 292, 140, "#f6f1de", "#ff7a4a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FOG(p, 80) + TALK(f"{p}a", d, 0, .2) + BUBS(p, "wh", -330, -200, .1, 1.1, .3, (.5, 1.0)) + BLINK(f"{p}a", [.8, 1.4], 0, -270) + FT(f"#{p}f-in", {"opacity": .7}, {"opacity": .95, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .3)}, 0) + TIN(f"#{p}-t", .1, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · los pasos se acercaron por la calle de piedra (el cura avanza por la niebla)
def s35():
    p = "s35"; d = DUR[p]
    s, pr = STREET(p, seed=14, moon_xy=(900, 600, 70), fogy=(950, 1100, 1250))
    x0, y0, k0 = pr(11, 0); x1, y1, k1 = pr(3.2, 0)
    s += MV(f"{p}c", f'<circle cx="0" cy="-150" r="230" fill="url(#{p}-aura)"/>' + cura(f"{p}c", p, 0, 0, 1.0, tint="night", face="front")) + fog(p, [1000, 1200], .2)
    html, css, tj = NOMBRE(p, "SE ACERCAN", 292, 130, "#ff7a4a", T(p, 15, 7, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FOG(p, 120) + MOVE(f"{p}c", x0, x1, 0, d, y0, y1, k0, k1, "power1.in") + STEP(f"{p}c", 0, d, .8, 14, ("aL", "aR"), 5) + FT(f"#{p}c-mist", {"y": 0, "opacity": .6}, {"y": -16, "opacity": 1, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + tj
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 36 · se detuvieron frente a su puerta (la mujer arriba, el cura abajo)
def s36():
    p = "s36"; d = DUR[p]
    inner = MUJER(f"{p}a", p, 0, -344, .8, "front", "scared", "amber")
    s = NOCHE_FACHADA(p, 36, inner, 1640, .95) + MV(f"{p}c", f'<circle cx="0" cy="-150" r="260" fill="url(#{p}-aura)"/>' + cura(f"{p}c", p, 0, 0, 1.0, tint="night", face="front")) + fog(p, [1580, 1740], .18)
    html, css, tj = NOMBRE(p, "SU PUERTA", 292, 140, "#f6f1de", T(p, 16, 4, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FOG(p, 80) + MOVE(f"{p}c", 540, 540, 0, .9, 1600, 1710, .6, .98, "power2.out") + STEP(f"{p}c", 0, .9, .7, 12, ("aL", "aR"), 4)
    js += PBREATH(f"{p}a", d, 3, .5) + SWING(f"#{p}a-head", -3, 3, .45, d, 0, "0 40") + FT(f"#{p}c-mist", {"y": 0, "opacity": .6}, {"y": -16, "opacity": 1, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + tj
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 37 · nadie tocó (la mano del cura se detiene ante la aldaba)
def s37():
    p = "s37"; d = DUR[p]
    hand = (f'<g id="{p}-hand"><path d="M-420 1385 L360 1405 L360 1490 L-420 1520Z" fill="#191b29"/><path d="M-420 1385 L360 1405" stroke="#6a7aaa" stroke-width="5" opacity=".5"/><path d="M-420 1520 L360 1490" stroke="#000" stroke-opacity=".4" stroke-width="5"/>'
            f'<rect x="340" y="1412" width="44" height="76" rx="16" fill="#d9c3a5"/><ellipse cx="396" cy="1450" rx="40" ry="34" fill="#d9c3a5"/>' + "".join(f'<ellipse cx="{436 + (k % 2) * 6}" cy="{1424 + k * 17}" rx="32" ry="9" fill="#d9c3a5"/>' for k in range(4)) + '<ellipse cx="410" cy="1488" rx="12" ry="26" fill="#d9c3a5" transform="rotate(-20 410 1488)"/></g>')
    s = WALLBG(p, 16, None) + puerta_c(f"{p}d", p, 540, 1700, 1.25, lit=False) + f'<circle cx="540" cy="1450" r="420" fill="url(#{p}-aura)" opacity=".5"/>' + hand + fog(p, [1650, 1790], .18)
    html = f'<div id="{p}-title"><span>NADIE TOCÓ</span></div>'; css = TITLE_CSS(f"#{p}-title", 292, 150, "#ff7a4a")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + FOG(p, 70) + FT(f"#{p}d-dlt", {"opacity": 0}, {"opacity": .9, "duration": .3}, .1)
    js += FT(f"#{p}-hand", {"x": -300}, {"x": 0, "duration": .7, "ease": "power2.out"}, .1) + FT(f"#{p}-hand", {"x": 0}, {"x": 8, "duration": .08, "ease": "none", "yoyo": True, "repeat": int((d - .9) / .08), "immediateRender": False}, .8)
    js += TIN(f"#{p}-title", T(p, 16, 6, -.1), d - .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · nadie habló (la mujer, con la mano en la boca)
def s38():
    p = "s38"; d = DUR[p]
    hand = ('<g id="%s-hand">' % p + '<ellipse cx="596" cy="1304" rx="40" ry="46" fill="#c98f6a"/>' + "".join(f'<rect x="{500 + (k % 2) * 6}" y="{1268 + k * 18}" width="86" height="17" rx="8.5" fill="#c98f6a" stroke="#a8704e" stroke-width="2.5"/>' for k in range(4)) + '<ellipse cx="620" cy="1360" rx="13" ry="26" fill="#c98f6a" transform="rotate(25 620 1360)"/></g>')
    s = defs(p, "amber") + cuarto(p, "#22150c", "#120a05", "#0a1430", (-500, -500, 10, 10)) + DARK(.35) + f'<rect x="990" y="520" width="14" height="1000" fill="#ffd27a" opacity=".55"/><circle cx="997" cy="960" r="360" fill="url(#{p}-lamp)" opacity=".35"/>'
    s += MUJER(f"{p}a", p, 540, 1840, 2.2, "front", "scared", "amber") + hand
    html = f'<div id="{p}-title"><span>NADIE HABLÓ</span></div>'; css = TITLE_CSS(f"#{p}-title", 292, 150, "#f6f1de")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + PBREATH(f"{p}a", d, 4, .8) + BLINK(f"{p}a", [.9, 1.5], 0, -270) + FT(f"#{p}-hand", {"opacity": 0, "x": 40}, {"opacity": 1, "x": 0, "duration": .25, "ease": "power2.out"}, .05) + SWING(f"#{p}a-head", -2, 2, .5, d, 0, "0 40") + TIN(f"#{p}-title", T(p, 16, 8, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 39 · desde esa noche, la mujer no volvió a contar (los vecinos hablan; ella calla)
def s39():
    p = "s39"; d = DUR[p]
    s = PLAZA(p, 121, pal="amber", lit=(0, 1, 2, 3), wall="#6a4630", roof="#3a2218") + WARM(.1) + fog(p, [1100, 1300], .12)
    s += MUJER(f"{p}a", p, 540, 1660, 1.35, "front", "sad", "amber") + man(f"{p}b", p, 200, 1650, 1.2, "side", "laugh", tint="amber") + wom(f"{p}c", p, 880, 1650, 1.2, "side", "laugh", tint="amber", flip=-1, scarf="#c0392b")
    s += BUB(290, 1260, f"{p}-wl", .7, 1) + BUB(790, 1260, f"{p}-wr", .7, -1)
    html, css, tj = NOMBRE(p, "DESDE ESA NOCHE", 300, 100, "#ffd27a", T(p, 17, 1, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 80) + PAR(p, "far", -14, 14) + PBREATH(f"{p}a", d, 3, 1.6) + BLINK(f"{p}a", [1.0, 2.2], 0, -270) + TALK(f"{p}b", d, 0, .26) + TALK(f"{p}c", d, .1, .3)
    js += BUBS(p, "wl", 120, -60, .3, 1.1, .5, (.5, 1.0)) + BUBS(p, "wr", -120, -60, .4, 1.1, .5, (.5, 1.0)) + FT(f"#{p}a-head", {"y": 0}, {"y": 4, "duration": 1.4, "ease": "sine.inOut"}, 0) + tj
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 40 · un solo secreto (el candado se cierra con un clic)
def s40():
    p = "s40"; d = DUR[p]; tg = T(p, 17, 11, -.12)
    s = defs(p, "amber") + sky(p, "amber") + DARK(.2) + f'<circle cx="540" cy="1360" r="640" fill="url(#{p}-lamp)" opacity=".55"/>' + candado(f"{p}k", p, 540, 1380, 1.3, open_=True)
    s += f'<rect id="{p}-gl" width="1080" height="1920" fill="#ffd77a" opacity="0"/>' + fireflies(p, 10, 40, 1100, 1800)
    html, css = TITLE2(p, "UN SOLO", "SECRETO", 292, 136, "#f6f1de", "#ffd27a")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + FIRE(p, 10) + FT(f"#{p}k-sh", {"y": 0}, {"y": 54, "duration": .2, "ease": "power3.in", "immediateRender": False}, round(tg - .08, 3))
    js += TO(f"#{p}-gl", {"opacity": .4, "duration": .06}, round(tg + .1, 3)) + TO(f"#{p}-gl", {"opacity": 0, "duration": .5}, round(tg + .16, 3)) + SHAKE(p, tg + .1, 12, 5, .045) + SWING(f"#{p}k-bd", -1.2, 1.2, .5, tg, 0, "0 40") + TIN(f"#{p}-t", .1, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 41 · y tú… ¿sabes guardar un secreto? (de nuevo la noche azul; el cura espera al fondo)
def s41():
    p = "s41"; d = DUR[p]
    s, pr = STREET(p, seed=17, moon_xy=(540, 760, 70), fogy=(1000, 1150))
    x1, y1, k1 = pr(3.4, 0)
    s += f'<circle cx="{x1:.0f}" cy="{y1 - 160 * k1:.0f}" r="{260 * k1:.0f}" fill="url(#{p}-aura)"/>' + cura(f"{p}c", p, x1, y1, k1, tint="night", face="front") + fog(p, [1150, 1300], .16)
    html = f'<div id="{p}-ty"><span>Y TÚ…</span></div>'
    html2, css2 = TITLE2(p + "q", "¿SABES GUARDAR", "UN SECRETO?", 292, 112, "#f6f1de", "#ffcf6e")
    html2 = html2.replace(f'id="{p}q-t"', f'id="{p}-t"'); css2 = css2.replace(f"#{p}q-t", f"#{p}-t")
    css = TITLE_CSS(f"#{p}-ty", 330, 170, "#ffcf6e") + css2
    js = CAM(p, 1.0, 1.15, 0, 0, 0, 0) + FOG(p, 100) + FT(f"#{p}c-mist", {"y": 0, "opacity": .6}, {"y": -10, "opacity": 1, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + FT(f"#{p}c-body", {"rotation": -1, "svgOrigin": "0 0"}, {"rotation": 1, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += TIN(f"#{p}-ty", .3, 1.2) + TIN(f"#{p}-t", T(p, 18, 2, -.1), d)
    return wrap(p, s, js, html + html2, css)

# ---------------------------------------------------------------- 42 · tarjeta final (el candado se cierra)
def s42():
    p = "s42"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 42, 90, 1000) + hills(p, 1500, "#070b18", 5, 60) + f'<rect y="1500" width="1080" height="420" fill="#04060d"/>' + fog(p, [1500, 1680], .2)
    s += BADGE(p, 540, 654, .36) + candado(f"{p}k", p, 540, 1560, .8, open_=True) + f'<rect id="{p}-gl" width="1080" height="1920" fill="#ffd77a" opacity="0"/>'
    html = (f'<div id="{p}-top"><span>¿SABES GUARDAR UN SECRETO?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Colombia</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 66, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:38px; font-weight:400; letter-spacing:.24em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FOG(p)
    js += FT(f"#{p}k-sh", {"y": 0}, {"y": 54, "duration": .22, "ease": "power3.in", "immediateRender": False}, 1.7) + TO(f"#{p}-gl", {"opacity": .35, "duration": .06}, 1.92) + TO(f"#{p}-gl", {"opacity": 0, "duration": .5}, 1.98) + SHAKE(p, 1.92, 6, 4, .04)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7)
    js += FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9) + TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, d - 2.0)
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



