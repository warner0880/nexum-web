#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'La Marquesita de La Sierpe' (9:16, episodio 11: ~98 s, con minihistoria).  Uso: python3 tools/build.py [--audio] [--force]"""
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
             ("s03",1,0),("s04",1,W(1,10)),
             ("s05",2,0),("s06",2,W(2,7)),
             ("s07",3,0),("s08",3,W(3,7)),("s09",3,W(3,13)),
             ("s10",4,0),("s11",4,W(4,7)),("s12",4,W(4,15)),("s13",4,W(4,23)),
             ("s14",5,0),("s15",5,W(5,8)),
             ("s16",6,0),("s17",6,W(6,5)),("s18",6,W(6,9)),("s19",6,W(6,13)),
             ("s20",7,0),("s21",7,W(7,8)),
             ("s22",8,0),("s23",8,W(8,6)),
             ("s24",9,0),("s25",9,W(9,7)),("s26",9,W(9,11)),
             ("s27",10,0),("s28",10,W(10,4)),
             ("s29",11,0),("s30",11,W(11,4)),("s31",11,W(11,10)),("s32",11,W(11,16)),
             ("s33",12,0),("s34",12,W(12,7)),
             ("s35",13,0),("s36",13,W(13,5)),("s37",13,W(13,9)),("s38",13,W(13,14)),
             ("s39",14,0),
             ("s40",15,0)]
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


# =========================================================== AYUDANTES · EP. 11 (copiados de ejemplos anteriores)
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

def PES(i, p, x, y, s=1.0, face="front", state="calm", tint="night", hat=True, **kw):
    """el pescador (siempre igual: camisa clara, bigote, pañuelo rojo)"""
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, shirt="#efe6d2", pants="#3b3029", mustache=True, scarf="#c0392b", tint=tint, **kw)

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

def BG_CIENAGA(p, moon_xy=(800, 560, 96), horizon=1020, seed=3, pal="night", mx=None, stars_n=80, lilies=True, mangle=True, fogy=(1000, 1160), far=True, warm=False, sun_xy=None):
    """ciénaga del Magdalena de noche: cielo, luna, línea de árboles, agua verdosa con reflejo, buchones y mangle. Clases: -far -refl -waves -bu -mg"""
    s = defs(p, pal) + sky(p, pal) + stars(p, seed, stars_n, 760)
    if moon_xy: s += moon(p, *moon_xy)
    dw = (pal == "dawn")
    s += wisps(p, seed + 9, [300, 440, 640], "#c08a5a" if pal == "amber" else "#ffd0a8" if dw else "#7dc0b0", .22 if dw else .12)
    if sun_xy: s += sun(p, *sun_xy)
    am = (pal == "amber")
    if far: s += SILU_FAR(p, horizon, seed + 1, *(("#1c120d", "#5a3a22") if am else ("#2a3a3a", "#8a7a6a") if dw else ()))
    s += WATER(p, horizon, *(("#1b130f", "#5a3c26") if am else ("#30505a", "#d49a80") if dw else ("#041214", "#0f3a3e")), mx if mx is not None else (moon_xy[0] if moon_xy else None), 200)
    if lilies:
        r = R(seed + 5)
        for k in range(5): s += buchon(p, r.randint(80, 1000), horizon + 150 + k * 90 + r.randint(-20, 20), r.uniform(.8, 1.4) + k * .12)
    if mangle: s += manglar(p, -40, horizon + 90, 1.35) + manglar(p, 1120, horizon + 90, 1.15)
    s += fog(p, list(fogy), .2 if dw else .16, "#e8c090" if am else "#ffe0c0" if dw else "#a8d8d0")
    return s

def ORILLA(p, y=1500, col="#1b2417", hl="#33432b", seed=2):
    """orilla de barro en primer plano (borde ondulado en y, huellas de barro)"""
    r = R(seed); g = f'<path d="M-40 {y} Q200 {y - 30} 460 {y - 6} T900 {y - 18} T1120 {y - 4} L1120 1960 L-40 1960Z" fill="{col}"/>'
    g += f'<path d="M-40 {y} Q200 {y - 30} 460 {y - 6} T900 {y - 18} T1120 {y - 4}" stroke="{hl}" stroke-width="5" fill="none"/>'
    for k in range(14): g += f'<ellipse cx="{r.randint(0, 1080)}" cy="{r.randint(y + 40, 1900)}" rx="{r.randint(30, 90)}" ry="{r.randint(5, 12)}" fill="#000" opacity=".22"/>'
    return g

def BG_LLANO(p, seed=3, horizon=1240, moon_xy=(800, 540, 100), pal="llano", palms=((110, .85), (990, 1.05), (330, .5)), stars_n=120, gnd=("#12243a", "#050a12"),
             col="#06101a", rim="#2a4a66", rows=3, wisp="#7d93cf", fogy=(1200, 1330), sky_extra="", fogc="#9fb4d8"):
    """llanura: cielo enorme, horizonte plano con moriches (.far/.mor), pasto en filas (.gr), neblina (.fogb) y cirros (.wisp). El suelo llega hasta y=1920."""
    s = defs(p, pal) + sky(p, pal) + (stars(p, seed, stars_n, 930) if stars_n else "")
    if moon_xy: s += moon(p, *moon_xy)
    s += wisps(p, seed + 9, [260, 430, 610, 790], wisp, .14) + sky_extra
    s += f'<g class="{p}-far">' + hills(p, horizon - 8, col, seed + 2, 16) + "".join(palma_moriche(p, x, horizon + 6, sc, col, rim, "mor", 620, seed + k, 9) for k, (x, sc) in enumerate(palms)) + '</g>'
    s += (f'<defs><linearGradient id="{p}-gnd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{gnd[0]}"/><stop offset="1" stop-color="{gnd[1]}"/></linearGradient></defs>'
          f'<rect y="{horizon - 4}" width="1080" height="{1930 - horizon}" fill="url(#{p}-gnd)"/>') + fog(p, list(fogy), .2, fogc)
    for q in range(rows):
        yy = horizon + 50 + q * 150 + q * q * 20
        s += pasto(p, yy, seed + 20 + q, 18 + q * 4, col, rim, 40 + q * 36, 90 + q * 70, "gr")
    return s

def LLJS(p, d, gr=1.6, y=1700):
    """movimiento de fondo de la llanura: cirros que derivan, moriches y pasto que se mecen, neblina"""
    return (FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + SWAY(f".{p}-mor", 1.3, d, "0 0", 0)
            + SWAY(f".{p}-gr", gr, d * .9, f"540 {y}") + FOG(p, 140))

def PLACE(i, x, y, s): return MOVE(i, x, x, 0, .01, y, y, s, s)

def WAVES(p, cx, cy, t0, n=4, side=1, cls="wv", col="#dfe9ff", w=5, gap=.55, dur=2.0, sc=7, op=.7, ang=60, r0=40):
    """arcos de silbido que se abren desde (cx,cy) hacia la derecha (side=1) o la izquierda (side=-1). -> (svg, js). Una clase distinta por llamada"""
    return arcos_silbido(p, cx, cy, n, cls, col, w, ang, side, r0), RINGS_JS(p, cx, cy, t0, n, gap, dur, sc, op, cls)

# =========================================================== ESCENAS 1-9 · gancho, La Mojana, la Marquesita, comején y novillos, palomas
COWC = [("#f3eee4", "#2b2622"), ("#c9a074", "#5a3a20"), ("#7a4a2e", "#2e1c10"), ("#d8d0c0", "#6a4a2e"), ("#3a2a20", "#1a120c")]

def CIE(p, seed, moon=(840, 690, 88), mx=840, **kw):
    return BG_CIENAGA(p, moon, 1000, seed, mx=mx, **kw)

# ---------------------------------------------------------------- 1 · gancho: una ciénaga entera nació de un pacto (el agua se tiñe de rojo en el centro)
def s01():
    p = "s01"; d = DUR[p]
    s = CIE(p, 11)
    s += glowc(p, 540, 1390, 300, "#ff3a2a", .0, 1, "rg") + RINGS_SVG(p, 540, 1390, 3, "#ff7a5a", "ring", 4) + fireflies(p, 8, 5, 1100, 1750)
    html, css = TITLE2(p, "UNA CIÉNAGA", "NACIÓ DE UN PACTO", 292, 100, "#f6f1de", "#ff7a5a")
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -26) + FOG(p, 120) + SHIM(p) + PAR(p, "far", -16, 16) + FIRE(p, 8) + TIN(f"#{p}-t", .3, d - .6)
    js += FT(f".{p}-rg", {"opacity": 0}, {"opacity": .9, "duration": 1.3, "ease": "sine.inOut"}, T(p, 0, 7, -.4))
    js += RINGS_JS(p, 540, 1390, T(p, 0, 8, -.1), 3, .5, 2.2, 7, .65, "ring", 2.2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · …con el diablo (la silueta sube del agua)
def s02():
    p = "s02"; d = DUR[p]
    s = CIE(p, 12) + glowc(p, 540, 1380, 460, "#ff3a2a", .5, 1, "rg") + CLIPR(f"{p}-cl", 0, 1510)
    s += f'<g clip-path="url(#{p}-cl)">' + MV("dv", diablo("dv", p, 0, 0, 1.0, 1, None, True, False)) + '</g>'
    s += RINGS_SVG(p, 540, 1510, 3, "#ff7a5a", "ring", 4) + fireflies(p, 6, 6, 1100, 1750)
    html, css, tj = NOMBRE(p, "CON EL DIABLO", 300, 104, "#ff7a5a", .12, d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -22) + FOG(p, 100) + SHIM(p) + FIRE(p, 6) + tj
    js += MOVE("dv", 540, 540, 0, 1.0, 1900, 1520, 1.3, 1.3, "power2.out") + SWAY("#dv-cape", 1.2, d, "0 -400")
    js += FT("#dv-eyes", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power2.out"}, .75) + FT(f".{p}-rg", {"opacity": .3}, {"opacity": .75, "duration": .8, "yoyo": True, "repeat": 2, "ease": "sine.inOut"}, 0)
    js += RINGS_JS(p, 540, 1510, .35, 3, .4, 1.8, 7, .65, "ring", 2.2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · en La Mojana, al norte de Colombia (mapa con alfiler)
def s03():
    p = "s03"; d = DUR[p]
    m, (px, py) = mapa_col(p, 540, 920, 40)
    s = defs(p) + sky(p) + stars(p, 5, 70, 1200) + fog(p, [1300, 1500], .12, "#6fcfc0") + m
    html, css, tj = NOMBRE(p, "LA MOJANA", 300, 132, "#ffcf6e", .25, d - .6)
    js = CAM(p, 1.0, 1.42, 0, 120, 0, 270, "power1.inOut") + FOG(p, 100) + tj
    js += FT(f".{p}-mp", {"opacity": 0, "scale": .94, "svgOrigin": "540 920"}, {"opacity": 1, "scale": 1, "duration": .8, "ease": "power2.out"}, 0)
    js += FT(f".{p}-pin", {"opacity": 0, "scale": .2, "svgOrigin": f"{px:.0f} {py:.0f}"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "back.out(2)"}, .55)
    js += RINGS_JS(p, round(px), round(py), .7, 3, .5, 1.7, 4, .85, "pr")
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · …la Marquesita de La Sierpe (aparece ante su hacienda)
def s04():
    p = "s04"; d = DUR[p]
    s = BG_LLANO(p, 4, 1240, (180, 760, 86)) + finca(f"{p}f", p, 790, 1330, .8, True)
    s += glowc(p, 540, 1330, 420, "#ffd27a", .32, 2, "gh") + MV("mq", marquesita("mq", p, 0, 0, 1.0, 1, None, "front", "calm"))
    html, css = TITLE2(p, "LA MARQUESITA", "DE LA SIERPE", 292, 108, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LLJS(p, d) + TIN(f"#{p}-t", .15, d - .4)
    js += MOVE("mq", 540, 540, 0, 1.1, 1790, 1700, 1.65, 1.65, "power2.out") + BLINK("mq", [1.1]) + PBREATH("mq", d, 4, 1.0)
    js += FT(f".{p}-gh", {"opacity": .2}, {"opacity": .5, "duration": 1.2, "yoyo": True, "repeat": 1, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · una mujer rubia, que nunca se casó (sola ante el arco que da a la llanura)
def s05():
    p = "s05"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 9, 70, 800) + moon(p, 640, 880, 110)
    s += f'<g class="{p}-far">' + hills(p, 1280, "#07101c", 5, 22) + "".join(palma_moriche(p, x, 1288, sc_, "#06101a", "#2a4a66", "mor", 520, 5 + k, 8) for k, (x, sc_) in enumerate(((250, .7), (820, .85)))) + '</g>'
    s += f'<rect y="1272" width="1080" height="650" fill="#0a1522"/>' + pasto(p, 1330, 3, 16, "#0a1824", "#2a4a66", 40, 100, "gr")
    s += (f'<path fill-rule="evenodd" d="M-20 -20 H1100 V1940 H-20Z M170 1620 V860 Q170 600 540 600 Q910 600 910 860 V1620Z" fill="#2c1e22"/>'
          f'<path d="M170 1620 V860 Q170 600 540 600 Q910 600 910 860 V1620" stroke="#5a3a34" stroke-width="16" fill="none"/><rect x="120" y="1620" width="840" height="320" fill="#1c1216"/><rect x="120" y="1610" width="840" height="18" fill="#4a3228"/>')
    s += mesita_vela("cv", p, 870, 1800, .9) + MV("mq", marquesita("mq", p, 0, 0, 1.0, 1, None, "front", "sad"))
    html, css, tj = NOMBRE(p, "NUNCA SE CASÓ", 300, 108, "#ffcf6e", .9)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FT(f".{p}-far", {"x": -14}, {"x": 14, "duration": d, "ease": "none"}, 0) + SWAY(f".{p}-gr", 1.5, d, "540 1900") + tj
    js += MOVE("mq", 420, 470, 0, d, 1830, 1830, 1.7, 1.7, "none") + BLINK("mq", [1.3]) + PBREATH("mq", d, 4, 1.0) + FLK("#cv-fl", d + .5, .6, 1.0, .1, 3)
    js += FT("#mq-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 4, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · con más ganado del que nadie podía contar (el hato cubre la llanura)
def s06():
    p = "s06"; d = DUR[p]
    s = BG_LLANO(p, 6, 1130, (200, 640, 90), palms=((960, .8), (700, .45)))
    r = R(6); js_cows = ""; rows = ((1150, .26, 10), (1235, .4, 8), (1380, .62, 6), (1590, 1.0, 4))
    n = 0
    for (y, sc_, cnt) in rows:
        for k in range(cnt):
            x = 60 + k * (1000 / cnt) + r.randint(-30, 30) + (y % 40); c = COWC[(n + k) % 5]; fl = 1 if (n + k) % 3 else -1
            s += cow(f"c{n}", p, x, y + r.randint(-8, 8), sc_, fl, c[0], c[1], "night"); js_cows += COW(f"c{n}", d, (n % 5) * .3); n += 1
    html, css, tj = NOMBRE(p, "NADIE PODÍA CONTAR", 300, 100, "#ffcf6e", T(p, 2, 12, -.5), d - .2)
    js = CAM(p, 1.0, 1.1, 0, -14, 0, -18) + LLJS(p, d) + js_cows + tj
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · con una patada…  (la bota golpea el termitero)
def s07():
    p = "s07"; d = DUR[p]
    s = BG_LLANO(p, 7, 1180, (860, 620, 92)) + termitero("tm", p, 740, 1590, 1.3)
    s += "".join(comejenes(p, 740, 1400, 12, 7 + k, f"cj{k}", 120, 1.7) for k in range(3)) + nube_p(p, 700, 1380, 7, 5, "#8a6a44", "dp", 60, 120, 150) + bota("bt", 100, 1040, 1.12)
    tk = T(p, 3, 4, .05)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LLJS(p, d)
    js += FT("#bt", {"rotation": 28, "svgOrigin": "0 0"}, {"rotation": 34, "duration": tk - .35, "ease": "sine.out"}, 0) + TO("#bt", {"rotation": -66, "svgOrigin": "0 0", "duration": .24, "ease": "power3.in"}, round(tk - .24, 3))
    js += TO("#bt", {"rotation": -50, "svgOrigin": "0 0", "duration": .5, "ease": "power2.out"}, round(tk + .02, 3))
    js += SHAKE(p, tk, 18, 8, .045) + FT("#tm", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 4, "duration": .08, "yoyo": True, "repeat": 5, "ease": "sine.inOut", "immediateRender": False}, round(tk, 3))
    js += FT(f".{p}-dp", {"scale": .2, "opacity": 0, "svgOrigin": "0 0"}, {"scale": 1.3, "opacity": .7, "duration": .5, "ease": "power2.out", "stagger": .03, "immediateRender": False}, round(tk, 3))
    js += TO(f".{p}-dp", {"opacity": 0, "duration": .6, "stagger": .03}, round(tk + .45, 3))
    for k, (dx, dy) in enumerate(((-130, -330), (60, -420), (240, -300))):
        js += FT(f".{p}-cj{k}", {"opacity": 0, "x": 0, "y": 0}, {"opacity": 1, "x": dx, "y": dy, "duration": .9, "ease": "power2.out", "stagger": .03, "immediateRender": False}, round(tk + .02, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · …un comején en novillo (el enjambre se arremolina y de él sale un novillo)
def s08():
    p = "s08"; d = DUR[p]
    s = BG_LLANO(p, 8, 1180, (860, 620, 92)) + nube_p(p, 540, 1500, 7, 8, "#8a6a44", "dp", 60, 120, 170)
    s += MV("nv", cow("nv", p, 0, 0, 1.0, 1, "#7a4a2e", "#2e1c10", "night")) + f'<g class="{p}-sw">' + comejenes(p, 540, 1420, 40, 18, "cj", 210, 1.9) + '</g>'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d)
    js += FT(f".{p}-cj", {"opacity": 0}, {"opacity": 1, "duration": .15, "stagger": .015}, 0) + FT(f".{p}-sw", {"rotation": 0, "svgOrigin": "540 1420"}, {"rotation": 240, "duration": 1.3, "ease": "power1.inOut"}, 0)
    js += FT(f".{p}-sw", {"scale": 1}, {"scale": .5, "duration": 1.3, "ease": "power1.in", "svgOrigin": "540 1420", "immediateRender": False}, 0) + TO(f".{p}-cj", {"opacity": 0, "duration": .4, "stagger": .01}, .9)
    js += MOVE("nv", 540, 540, .6, 1.2, 1600, 1600, .3, 1.45, "back.out(1.5)") + FT("#nv-mv", {"opacity": 0}, {"opacity": 1, "duration": .2}, .6) + COW("nv", d, .9)
    js += FT(f".{p}-dp", {"scale": .2, "opacity": 0, "svgOrigin": "0 0"}, {"scale": 1.2, "opacity": .55, "duration": .7, "ease": "power2.out", "stagger": .04, "immediateRender": False}, .55) + TO(f".{p}-dp", {"opacity": 0, "duration": .6}, 1.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · y que sus palomas oscurecían el cielo
def s09():
    p = "s09"; d = DUR[p]
    s = BG_LLANO(p, 9, 1240, (880, 560, 96))
    flocks = ((18, "fa", 300, 2.6, -700), (18, "fb", 520, 3.0, -900), (18, "fc", 200, 2.2, -500), (18, "fd", 700, 3.2, -1100), (18, "fe", 420, 2.4, -300), (18, "fg", 640, 2.8, -1300))
    s += "".join(birds(p, n, 30 + k, y, sc_, "#f4f1e6", cls, 120) for k, (n, cls, y, sc_, _) in enumerate(flocks))
    s += f'<rect class="{p}-dk" width="1080" height="1920" fill="#000" opacity="0"/>' + MV("mq", marquesita("mq", p, 0, 0, 1.0, 1, "night", "back"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -12) + LLJS(p, d)
    for k, (n, cls, y, sc_, x0) in enumerate(flocks): js += FLOCK(p, k * .12, d + .6, n, cls, x0, 1500, 28 + 6 * k, .18)
    js += FT(f".{p}-dk", {"opacity": 0}, {"opacity": .62, "duration": d, "ease": "power1.in"}, 0) + MOVE("mq", 230, 230, 0, d, 1800, 1800, 1.4, 1.4, "none") + ARMS("mq", 125, -125) + PBREATH("mq", d, 4, 1.0)
    return wrap(p, s, js)

# =========================================================== ESCENAS 10-19 · riqueza, pacto, el don que no pudo repartir, señales de su muerte
def DARKBG(p, seed=3, ray=(540, 700), rc="#ffe08a", rop=.12, pal="night"):
    return defs(p, pal) + sky(p) + stars(p, seed, 70, 1000) + rays(p, ray[0], ray[1], 9, rc, rop, 80, 1800)

# ---------------------------------------------------------------- 10 · nadie sabía de dónde venía tanta riqueza (cofre rebosante y signos de interrogación)
def s10():
    p = "s10"; d = DUR[p]
    s = cuarto(p, "#3a2616", "#1c1008", "#0a1430", (120, 520, 200, 290)) + glowc(p, 540, 1450, 540, "#ffcf6e", .5, 1, "gl")
    s += coin_pile(p, 220, 1650, 1.3, 30, 4) + coin_pile(p, 870, 1670, 1.2, 28, 5) + chest(p, 540, 1710, 2.0)
    s += "".join(sparkle(p, x, y, z, "spk") for x, y, z in ((380, 1400, 1.4), (700, 1340, 1.8), (540, 1240, 1.2), (220, 1500, 1.0), (880, 1480, 1.3)))
    html = "".join(f'<div class="{p}-q" style="left:{x}px;top:{y}px">?</div>' for x, y in ((250, 600), (480, 540), (720, 620)))
    css = f'.{p}-q {{ position:absolute; font-family:"Oswald",sans-serif; font-weight:700; font-size:160px; color:#ffcf6e; text-shadow:0 6px 30px rgba(0,0,0,.85); opacity:0; }}'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + PULSE(f".{p}-gl", d, .5, 1.0)
    js += FT(f".{p}-spk", {"opacity": 0, "scale": .2}, {"opacity": 1, "scale": 1.2, "duration": .4, "stagger": .3, "ease": "back.out(2)", "yoyo": True, "repeat": 3}, .2)
    js += FLOATUP(f".{p}-q", T(p, 4, 3, -.3), -240, 0, 2.2, .35, 8, (.6, 1.1))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · se murmuraba que tenía pacto con el diablo (la silueta le susurra al oído)
def s11():
    p = "s11"; d = DUR[p]
    s = BG_LLANO(p, 11, 1240, None) + VEIL("#ff2a1a", .1) + glowc(p, 700, 1000, 560, "#ff3a2a", .45, 1, "rg")
    s += MV("dv", diablo("dv", p, 0, 0, 1.0, 1, None, True, True)) + MV("mq", marquesita("mq", p, 0, 0, 1.0, 1, None, "front", "sad"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + LLJS(p, d) + PULSE(f".{p}-rg", d, .5, 1.1)
    js += MOVE("dv", 700, 680, 0, d, 1560, 1520, 1.5, 1.5, "none") + SWAY("#dv-cape", 1.4, 1.6, "0 -400") + FT("#dv", {"rotation": -2, "svgOrigin": "0 0"}, {"rotation": 4, "duration": d, "ease": "sine.inOut"}, 0)
    js += FT("#dv-eyes", {"opacity": .6}, {"opacity": 1, "duration": .35, "yoyo": True, "repeat": int(d / .35), "ease": "sine.inOut"}, 0)
    js += MOVE("mq", 360, 360, 0, d, 1730, 1730, 1.5, 1.5, "none") + BLINK("mq", [1.2, 2.2]) + PBREATH("mq", d, 4, 1.0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 12 · estaba en varios lugares a la vez (tres Marquesitas)
def s12():
    p = "s12"; d = DUR[p]
    s = BG_LLANO(p, 12, 1200, (870, 560, 88)) + finca(f"{p}f", p, 800, 1290, .62, True)
    s += marquesita("ma", p, 190, 1430, .9, 1, None, "front", "calm") + marquesita("mc", p, 880, 1400, .75, -1, None, "front", "calm") + marquesita("mb", p, 540, 1690, 1.3, 1, None, "front", "calm", glow=.9)
    html, css, tj = NOMBRE(p, "EN VARIOS LUGARES", 300, 100, "#ffcf6e", .1, d - .6)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LLJS(p, d) + tj
    for k, (i, t) in enumerate((("ma", .1), ("mc", .55), ("mb", 1.0))):
        js += FT(f"#{i}-pos", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power2.out"}, t) + BLINK(i, [t + 1.0]) + PBREATH(i, d, 4, 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 13 · y que caminaba sobre las aguas
def s13():
    p = "s13"; d = DUR[p]
    s = CIE(p, 13, (250, 700, 88), 250)
    s += MV("sh", '<ellipse cx="0" cy="8" rx="170" ry="20" fill="#fff6d8" opacity=".3"/><ellipse class="s13-rp" cx="0" cy="8" rx="130" ry="15" fill="none" stroke="#dff0ff" stroke-width="3" opacity=".6"/>')
    s += MV("mq", marquesita("mq", p, 0, 0, 1.0, 1, None, "front", "calm", glow=0)) + glowc(p, 540, 1100, 420, "#ffe9b0", .18, 3, "ag") + fireflies(p, 8, 5, 1100, 1750)
    html, css, tj = NOMBRE(p, "SOBRE LAS AGUAS", 300, 104, "#cfeee0", T(p, 4, 25, -.3), d - .3)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + FOG(p, 120) + SHIM(p) + PAR(p, "far", -16, 16) + FIRE(p, 8) + tj
    js += MOVE("mq", 380, 700, 0, d, 1590, 1590, 1.55, 1.55, "none") + MOVE("sh", 380, 700, 0, d, 1598, 1598, 1.55, 1.55, "none") + STEP("mq", 0, d, .85, 8, ("aL", "aR"), 7)
    js += FT(".s13-rp", {"scaleX": .7, "opacity": .7, "svgOrigin": "0 8"}, {"scaleX": 1.5, "opacity": 0, "duration": .9, "ease": "power1.out", "repeat": int(d / .9)}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · pero hubo un poder que no pudo repartir (reparte monedas y no puede soltar la luz)
def s14():
    p = "s14"; d = DUR[p]
    s = DARKBG(p, 14, (540, 700)) + glowc(p, 540, 700, 300, "#ffd27a", .9, 1, "orb") + '<circle cx="540" cy="700" r="54" fill="#fff6c0"/>'
    s += "".join(f'<g class="{p}-mn">{moneda(x, 1530, 1.2)}</g>' for x in (230, 270, 310, 780, 820, 860, 250, 840))
    s += MV("mq", marquesita("mq", p, 0, 0, 1.0, 1, None, "front", "sad"))
    html, css, tj = NOMBRE(p, "NO PUDO REPARTIR", 300, 100, "#ffcf6e", T(p, 5, 4, -.2), d - .6)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + PULSE(f".{p}-orb", d, .55, 1.0) + tj
    js += MOVE("mq", 540, 540, 0, d, 1730, 1730, 1.5, 1.5, "none") + ARMS("mq", 60, -60) + BLINK("mq", [1.3]) + PBREATH("mq", d, 4, 1.0)
    js += FT(f".{p}-mn", {"y": 0, "opacity": 1}, {"y": 300, "opacity": 0, "duration": 1.3, "stagger": .22, "ease": "power1.in", "repeat": 1, "immediateRender": False}, .3)
    js += FT(f".{p}-rays", {"rotation": -4, "svgOrigin": "540 700"}, {"rotation": 4, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 15 · el de la vida eterna (el reloj de arena brilla)
def s15():
    p = "s15"; d = DUR[p]
    s = DARKBG(p, 15, (540, 1100), "#ffe08a", .1) + reloj_arena("rl", p, 540, 1560, 2.1) + fireflies(p, 10, 15, 700, 1500)
    html, css, tj = NOMBRE(p, "LA VIDA ETERNA", 300, 112, "#ffcf6e", .12)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FIRE(p, 10) + tj + PULSE("#rl-gl", d, .55, .9)
    js += FT("#rl-top", {"scaleY": 1, "svgOrigin": "0 -176"}, {"scaleY": .55, "duration": d, "ease": "none"}, 0) + FT("#rl-bot", {"scaleY": .25, "svgOrigin": "0 -26"}, {"scaleY": .8, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 16 · cuando sintió cerca su muerte (la vela se apaga y el reloj casi vacío)
def s16():
    p = "s16"; d = DUR[p]
    s = cuarto(p, "#2e1e22", "#160c10", "#0a1430", (780, 480, 220, 300)) + moon(p, 890, 600, 60, 2.2)
    s += mesita_vela("cv", p, 870, 1790, 1.1) + reloj_arena("rl", p, 200, 1780, .8, level=.12) + MV("mq", marquesita("mq", p, 0, 0, 1.0, 1, None, "front", "sad"))
    s += f'<rect id="{p}-dk" width="1080" height="1920" fill="#000" opacity="0"/>'
    tm = T(p, 6, 4, .0)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -12) + MOVE("mq", 520, 500, 0, d, 1810, 1810, 1.6, 1.6, "none") + BLINK("mq", [.8]) + PBREATH("mq", d, 3, 1.4) + FT("#mq", {"rotation": -1.5, "svgOrigin": "0 0"}, {"rotation": 2.5, "duration": d, "ease": "sine.inOut"}, 0)
    js += FLK("#cv-fl", tm, .6, 1.0, .1, 3) + TO("#cv-fl", {"opacity": 0, "duration": .2}, round(tm, 3)) + TO("#cv-lg", {"opacity": 0, "duration": .3}, round(tm, 3)) + TO(f"#{p}-dk", {"opacity": .55, "duration": .9, "ease": "power1.in"}, round(tm, 3))
    js += FT("#rl-top", {"scaleY": 1, "svgOrigin": "0 -176"}, {"scaleY": .3, "duration": d, "ease": "none"}, 0) + FT("#rl-bot", {"scaleY": .8, "svgOrigin": "0 -26"}, {"scaleY": 1, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · el cielo dio señales (cometa y luna roja)
def s17():
    p = "s17"; d = DUR[p]
    s = BG_LLANO(p, 17, 1240, None, stars_n=140) + moon(p, 290, 640, 96) + '<circle cx="290" cy="640" r="96" fill="#d8381a" opacity=".62"/>' + VEIL("#ff2a1a", .08)
    s += MV("cm", cometa(p, 0, 0, 1.0, 152)) + birds(p, 9, 21, 900, 1.6, "#0a0a14", "fl", 90)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + LLJS(p, d) + MOVE("cm", 1250, 250, 0, d + .3, 180, 820, 1.1, .8, "power1.in")
    js += FLOCK(p, .2, d + .4, 9, "fl", -500, 1500, 30, .18) + FT(f"#{p}-moon", {"scale": 1, "svgOrigin": "290 640"}, {"scale": 1.12, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · la tierra tembló (grietas, la casa sacudida)
def s18():
    p = "s18"; d = DUR[p]
    s = BG_LLANO(p, 18, 1140, (870, 560, 90)) + f'<g id="{p}-hw">' + finca(f"{p}f", p, 540, 1330, 1.35, True) + '</g>'
    s += cow("cw1", p, 190, 1580, .8, 1, "#f3eee4", "#2b2622", "night") + cow("cw2", p, 900, 1640, .9, -1, "#7a4a2e", "#2e1c10", "night")
    cr = ""
    for k, pts in enumerate(("540 1400 500 1480 540 1560 470 1650 520 1740 450 1840 400 1930", "540 1400 590 1480 560 1570 640 1650 600 1750 690 1850 720 1930", "520 1560 380 1580 300 1640 210 1650", "560 1580 700 1590 800 1650 900 1660")):
        cr += f'<polyline points="{pts}" stroke="#ff9a3a" stroke-opacity=".35" stroke-width="26" fill="none" stroke-linejoin="round"/><polyline points="{pts}" stroke="#ffd27a" stroke-width="9" fill="none" stroke-linejoin="round"/>'
    s += f'<g class="{p}-crk">{cr}</g>'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LLJS(p, d) + FT(f".{p}-crk", {"scaleY": 0, "opacity": 0, "svgOrigin": "540 1400"}, {"scaleY": 1, "opacity": 1, "duration": .5, "ease": "power2.out"}, .15)
    for t in (.1, .65, 1.15): js += SHAKE(p, t, 16, 8, .05)
    js += FT(f"#{p}-hw", {"x": -9}, {"x": 9, "duration": .06, "yoyo": True, "repeat": 20, "ease": "sine.inOut"}, .1)
    js += FT("#cw1-pos", {"y": 1580}, {"y": 1560, "duration": .12, "yoyo": True, "repeat": 6, "ease": "power1.out"}, .2) + FT("#cw2", {"y": 0}, {"y": -16, "duration": .12, "yoyo": True, "repeat": 6, "ease": "power1.out"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · y en La Sierpe todos tuvieron malos sueños (hamacas y pesadillas)
def s19():
    p = "s19"; d = DUR[p]
    s = cuarto(p, "#2a1a22", "#150c10", "#4a0a16", (110, 560, 220, 300)) + VEIL("#ff2a3a", .07)
    s += hamaca("h1", p, 300, 1520, .85, True) + hamaca("h2", p, 800, 1730, 1.0, True)
    s += pesadilla(p, 300, 1130, 1.15, "pd") + pesadilla(p, 800, 1210, 1.4, "pd") + pesadilla(p, 560, 780, 1.7, "pd")
    s += zzz(430, 1360, 1.0, f"{p}-zz") + zzz(930, 1520, 1.1, f"{p}-zz")
    html, css, tj = NOMBRE(p, "MALOS SUEÑOS", 300, 112, "#ff8a7a", T(p, 6, 17, -.2), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + tj
    js += FT(f".{p}-pd", {"y": 0, "rotation": -4, "svgOrigin": "0 0"}, {"y": -26, "rotation": 4, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": 3, "stagger": .25}, 0)
    js += FT(f".{p}-pd", {"scale": .9}, {"scale": 1.08, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 3, "stagger": .2, "immediateRender": False}, 0)
    js += FT("#h1-sw", {"rotation": -2, "transformOrigin": "50% 0%"}, {"rotation": 2, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + FT("#h2-sw", {"rotation": 2, "transformOrigin": "50% 0%"}, {"rotation": -2, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT(f".{p}-zz", {"y": 0, "opacity": 0}, {"y": -60, "opacity": .9, "duration": 1.2, "ease": "sine.out", "stagger": .3, "repeat": 2}, 0)
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 20-31 · los rebaños giran, nace la ciénaga, el tesoro, la minihistoria del pescador
def GROUND(p, seed=3, cx=540, cy=1280, c0="#566032", c1="#232b14", trail=None):
    """suelo de sabana visto desde arriba (para planos cenitales): degradado radial, matas de pasto y, opcional, el sendero pisoteado (trail = radio)"""
    r = R(seed)
    g = (f'<defs><radialGradient id="{p}-gd" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="1150"><stop offset="0" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/></radialGradient></defs>'
         f'<rect width="1080" height="1920" fill="url(#{p}-gd)"/>')
    for k in range(90):
        x, y = r.randint(0, 1080), r.randint(0, 1920); l = r.randint(10, 30)
        g += f'<path d="M{x} {y} l{r.randint(-6, 6)} {-l} M{x + 8} {y} l{r.randint(-6, 6)} {-l + 6}" stroke="{r.choice(["#7a8a46", "#3a4420", "#8a8a4e"])}" stroke-width="3" stroke-linecap="round" opacity=".55"/>'
    if trail: g += f'<circle cx="{cx}" cy="{cy}" r="{trail}" fill="none" stroke="#6a4c2a" stroke-opacity=".5" stroke-width="150"/><circle cx="{cx}" cy="{cy}" r="{trail}" fill="none" stroke="#a88050" stroke-opacity=".3" stroke-width="70"/>'
    return g

def UWJS(p, d, amp=40):
    """movimiento de fondo submarino: haces de luz que derivan, partículas que suben, algas que se mecen"""
    return (FT(f".{p}-sh", {"x": -amp}, {"x": amp, "duration": d, "ease": "sine.inOut"}, 0)
            + FT(f".{p}-pt", {"y": 0}, {"y": -90, "duration": d, "ease": "none"}, 0)
            + FT(f".{p}-al", {"x": -8}, {"x": 8, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.6))}, 0))

def BURB(p, d, cls="bb", rise=520, per=2.0):
    return (FT(f".{p}-{cls}", {"y": 0, "opacity": 0}, {"y": -rise, "opacity": .9, "duration": per, "stagger": .2, "ease": "none", "repeat": max(1, int(d / per)), "immediateRender": False}, 0))

def DUST(p, cx, cy, t0, n=8, seed=4, cls="dp", dur=1.1):
    return (nube_p(p, cx, cy, n, seed, "#8a6a44", cls, 40, 90, 200),
            FT(f".{p}-{cls}", {"scale": .2, "opacity": 0, "svgOrigin": "0 0"}, {"scale": 1.25, "opacity": .55, "duration": dur, "ease": "power2.out", "stagger": .05, "immediateRender": False}, round(t0, 3))
            + TO(f".{p}-{cls}", {"opacity": 0, "duration": .7, "stagger": .05}, round(t0 + dur * .7, 3)))

# ---------------------------------------------------------------- 20 · entonces reunió sus rebaños frente a su casa (los rebaños llegan de todas partes)
def s20():
    p = "s20"; d = DUR[p]
    s = BG_LLANO(p, 20, 1170, (880, 640, 90), palms=((90, .9), (640, .45))) + finca(f"{p}f", p, 800, 1310, .95, True)
    plan = [("c4", 1250, .45, 1, -150, 480, 0), ("c1", 1330, .55, -1, 1250, 880, .1), ("c5", 1335, .6, 1, -260, 590, .2), ("c2", 1410, .75, -1, 1350, 700, .15),
            ("c7", 1480, .85, 1, -300, 560, .3), ("c3", 1510, .95, -1, 1460, 860, .05), ("c6", 1590, 1.1, -1, 1500, 800, .25)]
    for k, (i, y, sc_, fl, x0, x1, dl) in enumerate(plan):
        c = COWC[k % 5]; s += MV(i, cow(i, p, 0, 0, 1.0, fl, c[0], c[1], "night"))
    dsv, djs = DUST(p, 700, 1580, .5, 9, 21)
    s += dsv + MV("mq", marquesita("mq", p, 0, 0, 1.0, 1, None, "front", "calm"))
    html, css, tj = NOMBRE(p, "REUNIÓ SUS REBAÑOS", 300, 100, "#ffcf6e", .4, d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + LLJS(p, d) + tj + djs + ARMS("mq", 125, -125)
    for k, (i, y, sc_, fl, x0, x1, dl) in enumerate(plan):
        js += MOVE(i, x0, x1, dl, d - .3, y, y, sc_, sc_, "power2.out") + COW(i, d, k * .3)
    js += MOVE("mq", 300, 300, 0, d, 1730, 1730, 1.55, 1.55, "none") + BLINK("mq", [1.1]) + PBREATH("mq", d, 4, 1.0) + TALK("mq", d, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · …y los hizo girar dos días enteros (desde el aire, el hato gira alrededor de la hacienda; el día y la noche pasan)
def s21():
    p = "s21"; d = DUR[p]
    s = GROUND(p, 21, 540, 1290, trail=400) + hacienda_cenit(p, 540, 1290, .85) + hato_cenit(p, 540, 1290, 400, 14, 2, "hz")
    s += f'<rect class="{p}-dk" width="1080" height="1920" fill="#02081a" opacity="0"/>'
    html, css, tj = NOMBRE(p, "DOS DÍAS", 300, 124, "#ffcf6e", T(p, 7, 12, -.15), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + tj
    js += FT(f".{p}-hz", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 250, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-dk", {"opacity": 0}, {"opacity": .72, "duration": .55, "ease": "sine.inOut"}, .35) + TO(f".{p}-dk", {"opacity": 0, "duration": .5, "ease": "sine.inOut"}, 1.2) + TO(f".{p}-dk", {"opacity": .72, "duration": .5, "ease": "sine.inOut"}, 1.9)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 22 · los animales dieron vueltas y vueltas (más cerca y más rápido, con polvo)
def s22():
    p = "s22"; d = DUR[p]
    s = GROUND(p, 22, 540, 1250, "#6a6a3a", "#2a3016", trail=470) + hacienda_cenit(p, 540, 1250, .62) + hato_cenit(p, 540, 1250, 470, 12, 3, "hz", sc=1.3) + hato_cenit(p, 540, 1250, 290, 7, 8, "hy", sc=1.05)
    s += f'<circle class="{p}-tr" cx="540" cy="1250" r="470" fill="none" stroke="#c9a074" stroke-opacity=".2" stroke-width="90" stroke-linecap="round" stroke-dasharray="1 150"/>'
    s += f'<rect width="1080" height="1920" fill="#02081a" opacity=".28"/>'
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -18)
    js += FT(f".{p}-hz", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 360, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-hy", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -420, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-tr", {"rotation": 0, "svgOrigin": "540 1250"}, {"rotation": -300, "duration": d, "ease": "none"}, 0) + PULSE(f".{p}-tr", d, .5, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 23 · …hasta que se formó la ciénaga de La Sierpe (el agua brota del centro y se traga la hacienda)
def s23():
    p = "s23"; d = DUR[p]
    s = GROUND(p, 23, 540, 1250, "#566032", "#232b14", trail=400) + hacienda_cenit(p, 540, 1250, .85) + hato_cenit(p, 540, 1250, 400, 14, 5, "hz")
    s += agua_crece(p, 540, 1250, 640, "aw") + glowc(p, 540, 1250, 520, "#bfe6f0", .0, 1, "gl")
    s += f'<rect width="1080" height="1920" fill="#02081a" opacity=".3"/>'
    html, css = TITLE2(p, "LA CIÉNAGA", "DE LA SIERPE", 292, 104, "#f6f1de", "#9fe0d8")
    tm = T(p, 8, 11, -.25)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + TIN(f"#{p}-t", tm, d - .6)
    js += FT(f".{p}-hz", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 170, "duration": d, "ease": "power1.out"}, 0)
    js += FT(f".{p}-aw", {"scale": .05, "opacity": 0, "svgOrigin": "0 0"}, {"scale": 1, "opacity": .97, "duration": 2.3, "ease": "power2.inOut"}, .3)
    js += FT(f".{p}-awr", {"scale": .3, "opacity": 0, "svgOrigin": "0 0"}, {"scale": 1.15, "opacity": .6, "duration": 1.7, "stagger": .32, "ease": "power1.out", "immediateRender": False}, .9) + TO(f".{p}-awr", {"opacity": 0, "duration": .9, "stagger": .2}, 2.4)
    js += FT(f".{p}-gl", {"opacity": 0}, {"opacity": .55, "duration": 1.6, "ease": "sine.inOut"}, 1.2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · dicen que en el centro del agua… (la ciénaga quieta guarda un brillo dorado)
def s24():
    p = "s24"; d = DUR[p]
    s = CIE(p, 24, (850, 640, 90), 540) + glowc(p, 540, 1330, 420, "#ffcf6e", .0, 1, "gd") + RINGS_SVG(p, 540, 1330, 3, "#ffe7a8", "ring", 3) + fireflies(p, 9, 24, 1100, 1750)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -22) + FOG(p, 120) + SHIM(p) + PAR(p, "far", -14, 14) + FIRE(p, 9)
    js += FT(f".{p}-gd", {"opacity": 0}, {"opacity": .75, "duration": 1.1, "ease": "sine.inOut"}, .25) + PULSE(f".{p}-gd", d, .55, .8)
    js += RINGS_JS(p, 540, 1330, .5, 3, .45, 1.8, 7, .55, "ring", 2.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · …quedaron enterrados su tesoro (el cofre y el oro en el fondo)
def s25():
    p = "s25"; d = DUR[p]
    s = agua_fondo(p, False, 25, 1580) + glowc(p, 540, 1380, 560, "#ffcf6e", .55, 1, "gl")
    s += coin_pile(p, 170, 1590, 1.6, 30, 4) + coin_pile(p, 900, 1600, 1.5, 28, 6) + chest(p, 540, 1590, 2.5)
    s += "".join(sparkle(p, x, y, z, "spk") for x, y, z in ((360, 1330, 1.4), (700, 1290, 1.7), (540, 1160, 1.2), (190, 1450, 1.0), (880, 1470, 1.3)))
    s += burbujas(p, 10, 80, 1000, 1000, 1500, 25, "bb")
    html, css, tj = NOMBRE(p, "EL TESORO", 300, 124, "#ffcf6e", T(p, 9, 10, -.25), d - .6)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -16) + UWJS(p, d) + BURB(p, d) + tj + PULSE(f".{p}-gl", d, .5, .9)
    js += FT(f".{p}-spk", {"opacity": 0, "scale": .2}, {"opacity": 1, "scale": 1.2, "duration": .4, "stagger": .25, "ease": "back.out(2)", "yoyo": True, "repeat": 3}, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · …y el secreto de la vida eterna (el reloj de arena que no se acaba, brillando bajo el agua)
def s26():
    p = "s26"; d = DUR[p]
    s = agua_fondo(p, False, 26, 1640) + glowc(p, 540, 1380, 620, "#ffe08a", .6, 1, "gl") + reloj_arena("rl", p, 540, 1650, 1.8, level=.95) + coin_pile(p, 190, 1650, 1.2, 22, 8) + coin_pile(p, 890, 1650, 1.1, 20, 9)
    s += burbujas(p, 10, 60, 1020, 900, 1500, 26, "bb") + "".join(sparkle(p, x, y, z, "spk") for x, y, z in ((360, 1260, 1.2), (730, 1180, 1.5), (540, 1050, 1.0)))
    html, css, tj = NOMBRE(p, "EL SECRETO", 300, 124, "#ffe08a", T(p, 9, 13, -.25), d - .6)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -16) + UWJS(p, d) + BURB(p, d) + tj + PULSE(f".{p}-gl", d, .5, .8) + PULSE("#rl-gl", d, .55, .9)
    js += FT("#rl-top", {"scaleY": 1, "svgOrigin": "0 -176"}, {"scaleY": .7, "duration": d, "ease": "none"}, 0) + FT("#rl-bot", {"scaleY": .3, "svgOrigin": "0 -26"}, {"scaleY": .62, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-spk", {"opacity": 0, "scale": .2}, {"opacity": 1, "scale": 1.2, "duration": .4, "stagger": .3, "ease": "back.out(2)", "yoyo": True, "repeat": 3}, .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · tarjeta MINIHISTORIA (ciénaga ámbar con una canoa lejana y su farol)
def s27():
    p = "s27"; d = DUR[p]
    s = CIE(p, 27, (800, 560, 96), 800, pal="amber") + DARK(.2) + MV("cn", canoe("cn", p, 0, 0, 1.0, 1, "amber", True, True, True, True))
    s += fireflies(p, 12, 41, 1100, 1750) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FOG(p, 110) + SHIM(p) + FIRE(p, 12) + MOVE("cn", 430, 520, 0, d, 1380, 1380, .9, .9, "none")
    js += FT("#cnl-lamp", {"opacity": .8}, {"opacity": 1, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .22)}, 0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "power2.out"}, .15)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .4, "ease": "back.out(1.5)"}, .05) + TO(f"#{p}-title", {"opacity": 0, "duration": .25}, round(d - .3, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · un pescador remó hasta el centro de la ciénaga
def s28():
    p = "s28"; d = DUR[p]
    s = CIE(p, 28, (830, 620, 96), 830, pal="amber") + fireflies(p, 9, 28, 1100, 1750)
    rip = f'<ellipse class="{p}-rp" cx="0" cy="34" rx="250" ry="20" fill="none" stroke="#ffe0a0" stroke-width="3" opacity=".6"/><ellipse class="{p}-rp" cx="0" cy="34" rx="200" ry="14" fill="none" stroke="#ffe0a0" stroke-width="3" opacity=".4"/>'
    s += MV("cn", rip + canoe("cn", p, 0, 0, 1.0, 1, "amber", True, True, True, True, look="side"))
    html, css, tj = NOMBRE(p, "UN PESCADOR", 300, 118, "#ffd27a", T(p, 10, 5, -.35), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FOG(p, 120) + SHIM(p) + PAR(p, "far", -14, 14) + FIRE(p, 9) + tj
    js += MOVE("cn", 90, 800, 0, d, 1500, 1470, 1.4, 1.4, "sine.inOut") + FT("#cn", {"rotation": -1.6, "svgOrigin": "0 0"}, {"rotation": 1.6, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / 1.3)}, 0)
    js += SWING("#cn-rod", -7, 9, .9, d, 0, "34 -44") + FT("#cnl-lamp", {"opacity": .75}, {"opacity": 1, "duration": .25, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .25)}, 0)
    js += FT(f".{p}-rp", {"scaleX": .8, "opacity": .7, "svgOrigin": "0 34"}, {"scaleX": 1.5, "opacity": 0, "duration": 1.0, "stagger": .5, "ease": "power1.out", "repeat": int(d / 1.0), "immediateRender": False}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · el agua estaba quieta (silencio; la canoa, diminuta, en un espejo)
def s29():
    p = "s29"; d = DUR[p]
    s = CIE(p, 29, (540, 640, 100), 540, pal="amber", fogy=(1000, 1200)) + MV("cn", canoe("cn", p, 0, 0, 1.0, 1, "amber", True, True, True, True, look="front"))
    s += glowc(p, 540, 1230, 400, "#ffd27a", .25, 1, "gl")
    html, css, tj = NOMBRE(p, "AGUA QUIETA", 300, 120, "#ffd27a", .12, d - .6)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -26, "power1.inOut") + FOG(p, 90) + FT(f".{p}-refl", {"x": -4}, {"x": 4, "duration": d, "ease": "sine.inOut"}, 0) + tj
    js += MOVE("cn", 540, 540, 0, d, 1180, 1180, .85, .85, "none") + FT("#cn", {"rotation": -.6, "svgOrigin": "0 0"}, {"rotation": .6, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    js += PULSE(f".{p}-gl", d, .6, 1.0) + FLK("#cnl-lamp", d, .8, 1.0, .18, 6)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · …y de pronto se oyeron bramidos (la canoa tiembla; ondas y mugidos)
def s30():
    p = "s30"; d = DUR[p]
    s = CIE(p, 30, (820, 600, 96), 820, pal="amber") + fireflies(p, 8, 30, 1100, 1750) + RINGS_SVG(p, 540, 1500, 4, "#ffd27a", "ring", 3) + MV("cn", canoe("cn", p, 0, 0, 1.0, 1, "amber", True, True, True, True, look="front"))
    html = "".join(f'<div class="{p}-mu" style="left:{x}px;top:{y}px;font-size:{sz}px">MUUU</div>' for x, y, sz in ((40, 560, 120), (330, 650, 150), (170, 770, 110)))
    css = f'.{p}-mu {{ position:absolute; font-family:"Oswald",sans-serif; font-weight:700; color:#ffcf6e; text-shadow:0 6px 30px rgba(0,0,0,.9); opacity:0; letter-spacing:.06em; }}'
    tm = T(p, 11, 9, -.15)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + FOG(p, 90) + SHIM(p) + FIRE(p, 8)
    js += MOVE("cn", 540, 540, 0, d, 1460, 1460, 1.5, 1.5, "none") + FT("#cn", {"rotation": -1.2, "svgOrigin": "0 0"}, {"rotation": 1.2, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / 1.1)}, 0)
    js += SHAKE(p, tm, 11, 8, .05, "#cn") + SHAKE(p, tm + .9, 9, 6, .05, "#cn") + FT("#cnl-lamp", {"opacity": .6}, {"opacity": 1, "duration": .1, "yoyo": True, "repeat": int(d / .1), "ease": "none"}, 0)
    js += RINGS_JS(p, 540, 1500, max(.1, tm - .1), 4, .38, 1.7, 7, .6, "ring", 2.2) + FLOATUP(f".{p}-mu", tm, -230, 0, 1.6, .38, 7, (.6, 1.1))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · la canoa empezó a girar, despacio (vista desde arriba, en el remolino)
def s31():
    p = "s31"; d = DUR[p]
    s = (f'<defs><radialGradient id="{p}-wt" gradientUnits="userSpaceOnUse" cx="540" cy="1230" r="1000"><stop offset="0" stop-color="#5a3c22"/><stop offset=".55" stop-color="#2a1a10"/><stop offset="1" stop-color="#0a0504"/></radialGradient></defs>'
         f'<rect width="1080" height="1920" fill="url(#{p}-wt)"/>' + whirl(p, 540, 1230, 460, 1.0, 4, "#ffd27a") + glowc(p, 540, 1230, 480, "#ffcf6e", .22, 1, "gl")
         + MV("cz", canoa_cenit("cz", p, 0, 0, 1.0, 1, True, "amber")))
    s += "".join(sparkle(p, x, y, z, "spk") for x, y, z in ((250, 960, 1.2), (850, 1480, 1.4), (330, 1500, 1.0)))
    html, css, tj = NOMBRE(p, "LA CANOA GIRA", 300, 112, "#ffd27a", .18, d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + tj + PULSE(f".{p}-gl", d, .5, .9)
    js += FT(f"#{p}-whirl", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -200, "duration": d, "ease": "power1.in"}, 0)
    js += MOVE("cz", 540, 540, 0, d, 1230, 1230, 1.15, 1.15, "none") + FT("#cz", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 150, "duration": d, "ease": "power1.in"}, 0)
    js += FT(f".{p}-spk", {"opacity": 0, "scale": .2}, {"opacity": 1, "scale": 1.1, "duration": .5, "stagger": .4, "ease": "back.out(2)", "yoyo": True, "repeat": 1}, .3)
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 32-40 · el rebaño invisible, el oro, el amanecer, el comején, el cierre
def PESM(i, p, face="front", state="calm", tint="amber"):
    """el pescador de la minihistoria dentro de un MV (a escala 1,0; la escala la pone MOVE)"""
    return MV(i, PES(i, p, 0, 0, 1.0, face, state, tint, True))

# ---------------------------------------------------------------- 32 · …rodeada por un rebaño invisible (los ojos y cuernos aparecen en la oscuridad alrededor de la canoa)
def s32():
    p = "s32"; d = DUR[p]
    s = CIE(p, 32, (830, 580, 96), 830, pal="amber") + fireflies(p, 8, 32, 1100, 1750)
    s += rebano_fantasma(p, 540, 1380, 440, 150, 11, 4, "gh", part="far")
    s += MV("cn", canoe("cn", p, 0, 0, 1.0, 1, "amber", True, True, True, True, look="front"))
    s += rebano_fantasma(p, 540, 1380, 440, 150, 11, 4, "gh", part="near")
    html, css, tj = NOMBRE(p, "REBAÑO INVISIBLE", 300, 112, "#ffd27a", T(p, 11, 19, -.15), d - .6)
    tm = T(p, 11, 16, -.2)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -14) + FOG(p, 100) + SHIM(p) + FIRE(p, 8) + tj
    js += MOVE("cn", 540, 540, 0, d, 1400, 1400, 1.25, 1.25, "none") + FT("#cn", {"rotation": -1.2, "svgOrigin": "0 0"}, {"rotation": 1.2, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / 1.2)}, 0)
    js += FT(f".{p}-gh", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": .55, "stagger": .18, "ease": "power2.out", "immediateRender": False}, round(tm, 3))
    js += PULSE(f".{p}-ghe", d, .55, .45) + FT("#cnl-lamp", {"opacity": .7}, {"opacity": 1, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .2)}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · y en el fondo brilló el oro (desde el fondo se ve el casco de la canoa y el oro que brilla)
def s33():
    p = "s33"; d = DUR[p]
    s = agua_fondo(p, True, 33, 1590) + glowc(p, 540, 1400, 640, "#ffcf6e", .65, 1, "gl")
    s += f'<g class="{p}-hull"><path d="M60 -40 L1020 -40 L1020 150 Q900 250 540 270 Q180 250 60 150Z" fill="#150c06"/><path d="M60 150 Q180 250 540 270 Q900 250 1020 150" stroke="#8f6038" stroke-width="7" fill="none"/><circle cx="540" cy="260" r="200" fill="url(#{p}-lamp)" opacity=".7"/></g>'
    s += coin_pile(p, 540, 1600, 3.0, 60, 33) + chest(p, 190, 1590, 1.6) + idol(p, 900, 1600, 2.2)
    s += "".join(sparkle(p, x, y, z, "spk") for x, y, z in ((380, 1330, 1.6), (700, 1280, 1.9), (540, 1180, 1.3), (190, 1330, 1.2), (900, 1300, 1.5), (630, 1450, 1.1)))
    s += burbujas(p, 8, 80, 1000, 1000, 1500, 33, "bb")
    html, css, tj = NOMBRE(p, "EL ORO", 300, 140, "#ffcf6e", T(p, 12, 6, -.35), d - .6)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -16) + UWJS(p, d) + BURB(p, d) + tj + PULSE(f".{p}-gl", d, .5, .7)
    js += FT(f".{p}-spk", {"opacity": 0, "scale": .2}, {"opacity": 1, "scale": 1.3, "duration": .35, "stagger": .22, "ease": "back.out(2)", "yoyo": True, "repeat": 3}, .15)
    js += FT(f".{p}-hull", {"y": 0}, {"y": -14, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 34 · llenó el bolsillo con las dos manos (el pescador se llena los bolsillos de oro)
def s34():
    p = "s34"; d = DUR[p]
    s = CIE(p, 34, (820, 560, 96), 820, pal="amber") + glowc(p, 540, 1500, 560, "#ffcf6e", .45, 1, "gl") + '<rect y="1690" width="1080" height="240" fill="#2a190d"/><path d="M0 1690 L1080 1690" stroke="#8f6038" stroke-width="10"/>'
    s += "".join(f'<path d="M0 {y} L1080 {y}" stroke="#1a0e06" stroke-opacity=".5" stroke-width="4"/>' for y in (1760, 1830, 1895))
    s += coin_pile(p, 150, 1760, 1.3, 26, 41) + coin_pile(p, 930, 1770, 1.2, 24, 42) + PESM("pq", p, "front", "surprised")
    cn = [(190, 1690, 520, 1620), (900, 1700, 580, 1620), (150, 1670, 500, 1580), (940, 1680, 600, 1590), (210, 1700, 530, 1640), (880, 1690, 560, 1630)]
    s += "".join(f'<g class="{p}-m{k}">{moneda(x0, y0, 1.1)}</g>' for k, (x0, y0, x1, y1) in enumerate(cn))
    html, css, tj = NOMBRE(p, "LLENÓ SUS BOLSILLOS", 300, 100, "#ffcf6e", .4, d - .6)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FOG(p, 90) + tj + PULSE(f".{p}-gl", d, .55, .5)
    js += MOVE("pq", 540, 540, 0, d, 1790, 1790, 1.9, 1.9, "none") + BLINK("pq", [1.0, 2.3]) + PBREATH("pq", d, 5, .7) + TALK("pq", d, 0, .2)
    js += SWING("#pq-aL", -6, 26, .36, d, 0, "0 0") + SWING("#pq-aR", 6, -26, .36, d, .18, "0 0")
    for k, (x0, y0, x1, y1) in enumerate(cn):
        js += FT(f".{p}-m{k}", {"x": 0, "y": 0, "opacity": 0}, {"x": x1 - x0, "y": y1 - y0 - 160, "opacity": 1, "duration": .35, "ease": "power2.out"}, round(.3 + k * .38, 3))
        js += TO(f".{p}-m{k}", {"y": y1 - y0, "opacity": 0, "duration": .22, "ease": "power2.in"}, round(.3 + k * .38 + .35, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · al amanecer, la corriente lo dejó… (amanece en la ciénaga; la canoa vacía va a la deriva)
def s35():
    p = "s35"; d = DUR[p]
    s = BG_CIENAGA(p, None, 1000, 35, "dawn", None, 0, True, True, (1000, 1160), True, False, (540, 1000, 86)) + glowc(p, 540, 1020, 620, "#ffd9a0", .5, 1, "sg")
    s += MV("cn", canoe("cn", p, 0, 0, 1.0, 1, "dawn", False, False, False, True)) + fireflies(p, 5, 35, 1100, 1750)
    html, css, tj = NOMBRE(p, "AL AMANECER", 300, 124, "#fff0c8", .35, d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FOG(p, 120) + PAR(p, "far", -14, 14) + FIRE(p, 5) + tj
    js += FT(f"#{p}-sun", {"y": 90}, {"y": 0, "duration": d, "ease": "power1.out"}, 0) + PULSE(f".{p}-sg", d, .6, 1.0)
    js += MOVE("cn", 700, 520, 0, d, 1420, 1450, 1.35, 1.35, "sine.inOut") + FT("#cn", {"rotation": -2.5, "svgOrigin": "0 0"}, {"rotation": 2.5, "duration": 1.5, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / 1.5)}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 36 · …la corriente lo dejó en la orilla (el pescador yace en la orilla de barro)
def s36():
    p = "s36"; d = DUR[p]
    s = BG_CIENAGA(p, None, 1000, 36, "dawn", None, 0, False, True, (1000, 1160), True, False, (800, 1000, 84)) + glowc(p, 800, 1020, 560, "#ffd9a0", .5, 1, "sg")
    s += ORILLA(p, 1420, "#2c2a1c", "#55503a", 36)
    s += f'<g transform="translate(860,1650) rotate(-90) scale(1.9)">' + PES("pl", p, 0, 0, 1.0, "front", "calm", "dawn", True) + '</g>'
    s += "".join(f'<ellipse class="{p}-lp" cx="{x}" cy="{y}" rx="{rx}" ry="16" fill="#e8f4ee" opacity="0"/>' for x, y, rx in ((190, 1440, 230), (620, 1430, 280), (940, 1440, 210)))
    html, css, tj = NOMBRE(p, "LA ORILLA", 300, 124, "#fff0c8", .35, d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 100) + PAR(p, "far", -12, 12) + tj + PULSE(f".{p}-sg", d, .6, 1.0)
    js += FT(f".{p}-lp", {"opacity": 0, "scaleX": .6, "svgOrigin": "540 1440"}, {"opacity": .45, "scaleX": 1.1, "duration": .9, "stagger": .3, "ease": "sine.out", "yoyo": True, "repeat": 2, "immediateRender": False}, 0)
    js += FT(f"#{p}-sun", {"y": 40}, {"y": 0, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 37 · metió la mano al bolsillo… (primer plano: la mano entra en el bolsillo abultado)
def s37():
    p = "s37"; d = DUR[p]
    s = defs(p, "dawn") + f'<rect width="1080" height="1920" fill="#2a2a1c"/>' + ORILLA(p, 560, "#3a3826", "#55503a", 37)
    s += (f'<path d="M80 760 Q300 690 540 700 Q780 690 1000 760 L1040 1040 L40 1040Z" fill="#a89f84"/><path d="M80 760 Q300 690 540 700 Q780 690 1000 760" stroke="#cfc6b0" stroke-width="8" fill="none"/><path d="M60 940 Q300 990 540 960 Q780 990 1020 940 L1040 1040 L40 1040Z" fill="#5a4a36" opacity=".55"/>'
          f'<path d="M180 800 Q220 900 200 1030 M440 740 Q470 880 450 1030 M760 740 Q740 880 780 1030 M900 800 Q880 900 920 1030" stroke="#a89f88" stroke-width="6" fill="none" opacity=".6"/>')
    s += (f'<rect x="20" y="1010" width="1040" height="76" fill="#4a3320"/><rect x="20" y="1010" width="1040" height="14" fill="#6a4a30"/><rect x="470" y="1004" width="140" height="88" rx="10" fill="#d8a82a"/><rect x="494" y="1026" width="92" height="44" rx="6" fill="#4a3320"/>'
          f'<path d="M20 1086 L1060 1086 L1100 1940 L-20 1940Z" fill="#3b3029"/><path d="M540 1086 L540 1940" stroke="#241c17" stroke-width="6"/><path d="M60 1100 Q40 1500 20 1900 M1020 1100 Q1040 1500 1060 1900" stroke="#4a3d33" stroke-width="5" fill="none" opacity=".6"/>')
    MH = mano_arriba(0, 0, 1.25, 1, "#b07a55", "#7a4e32").replace("#cfc8b8", "#a89f84")
    s += f'<g id="{p}-hand"><g transform="translate(760,0) rotate(172)"><path d="M-62 120 L-74 330 L74 330 L62 120Z" fill="#a89f84"/><path d="M-62 120 L-74 330" stroke="#8a8068" stroke-width="5"/>{MH}</g></g>'
    s += (f'<g class="{p}-pk"><path d="M610 1110 Q760 1080 920 1120 L930 1480 Q780 1540 600 1480Z" fill="#4a3d33"/><path d="M610 1110 Q760 1080 920 1120" stroke="#17110d" stroke-width="9" fill="none"/>'
          f'<path d="M626 1130 Q770 1100 906 1138 L914 1466 Q780 1518 616 1466Z" stroke="#7a6a58" stroke-width="3" fill="none" stroke-dasharray="10 9"/></g>'
          f'<g class="{p}-bg"><ellipse cx="700" cy="1380" rx="44" ry="26" fill="#d8a82a" opacity=".0"/></g>')
    html, css, tj = NOMBRE(p, "EL BOLSILLO", 300, 124, "#fff0c8", .35, d - .6)
    js = CAM(p, 1.0, 1.16, 0, -30, 0, -30, "power1.inOut") + tj
    js += FT(f"#{p}-hand", {"y": 760}, {"y": 1060, "duration": d - .35, "ease": "power2.inOut"}, 0)
    js += FT(f".{p}-pk", {"scaleY": 1, "svgOrigin": "760 1110"}, {"scaleY": 1.05, "duration": .35, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · …y sacó un puñado de comején (el oro de la mano se vuelve comején)
def s38():
    p = "s38"; d = DUR[p]
    s = (f'<defs><linearGradient id="{p}-bk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6a4a3a"/><stop offset=".6" stop-color="#2a1e18"/><stop offset="1" stop-color="#120c08"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#{p}-bk)"/>'
         + glowc(p, 540, 1100, 620, "#ffd9a0", .35, 1, "sg") + f'<g id="{p}-hd">' + mano_arriba(540, 1740, 2.1, 1, "#b07a55", "#7a4e32") + '</g>')
    s += f'<g class="{p}-mn">' + "".join(moneda(x, y, 1.6, r) for x, y, r in ((470, 1430, 10), (590, 1450, -14), (530, 1360, 30), (430, 1520, -20), (640, 1520, 18))) + '</g>'
    s += "".join(f'<g class="{p}-hz{k}">' + comejenes(p, 540, 1430, 14, 38 + k, f"cj{k}", 130, 2.3) + '</g>' for k in range(3))
    html, css, tj = NOMBRE(p, "COMEJÉN", 300, 150, "#ffcf6e", T(p, 13, 17, -.15), d - .55)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -14) + tj + PULSE(f".{p}-sg", d, .6, .8)
    js += FT(f".{p}-mn", {"opacity": 1, "scale": 1, "svgOrigin": "540 1440"}, {"opacity": 0, "scale": .6, "duration": .5, "ease": "power2.in", "immediateRender": False}, .55)
    for k, (dx, dy) in enumerate(((-330, -470), (260, -560), (40, -690))):
        js += FT(f".{p}-cj{k}", {"opacity": 0, "x": 0, "y": 0}, {"opacity": 1, "x": 0, "y": 0, "duration": .25, "stagger": .03}, round(.5 + k * .08, 3))
        js += FT(f".{p}-hz{k}", {"x": 0, "y": 0}, {"x": dx, "y": dy, "duration": d - .9, "ease": "power1.out"}, round(.9 + k * .1, 3))
    js += FT(f"#{p}-hd", {"rotation": -2, "svgOrigin": "540 1740"}, {"rotation": 2, "duration": .12, "ease": "sine.inOut", "yoyo": True, "repeat": 9}, .9)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 39 · y tú… ¿qué darías por no morir nunca? (el reloj de arena se vacía en la noche)
def s39():
    p = "s39"; d = DUR[p]
    s = DARKBG(p, 39, (540, 1250), "#ffe08a", .1) + glowc(p, 540, 1380, 560, "#ffd27a", .5, 1, "gl") + reloj_arena("rl", p, 540, 1660, 2.1, level=.95) + coin_pile(p, 190, 1670, 1.3, 20, 39) + coin_pile(p, 890, 1670, 1.2, 18, 40)
    s += comejenes(p, 380, 1700, 7, 8, "cj", 60, 1.5) + comejenes(p, 720, 1700, 7, 9, "cj", 60, 1.5) + fireflies(p, 10, 39, 800, 1500)
    html, css = TITLE2(p, "¿QUÉ DARÍAS", "POR NO MORIR?", 292, 104, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FIRE(p, 10) + TIN(f"#{p}-t", T(p, 14, 2, -.2), d - .6) + PULSE("#rl-gl", d, .5, .9)
    js += FT("#rl-top", {"scaleY": 1, "svgOrigin": "0 -176"}, {"scaleY": .1, "duration": d, "ease": "none"}, 0) + FT("#rl-bot", {"scaleY": .2, "svgOrigin": "0 -26"}, {"scaleY": 1, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-cj", {"x": -20}, {"x": 40, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.2))}, 0) + PULSE(f".{p}-gl", d, .4, 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 40 · cierre: «Sígueme para la próxima leyenda» (insignia, el último grano del reloj y el comején que pasa)
def s40():
    p = "s40"; d = DUR[p]
    s = CIE(p, 40, (880, 580, 90), 880) + fireflies(p, 6, 40, 1100, 1750) + BADGE(p, 540, 654, .36)
    s += glowc(p, 540, 1560, 420, "#ffd27a", .5, 1, "gl") + reloj_arena("rl", p, 540, 1800, 1.05, level=.22) + comejenes(p, 60, 1870, 9, 40, "cj", 110, 1.3)
    s += RINGS_SVG(p, 540, 1800, 3, "#ffe7a8", "ring", 3)
    html = (f'<div id="{p}-top"><span>¿QUÉ DARÍAS POR NO MORIR?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Colombia</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 62, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:38px; font-weight:400; letter-spacing:.24em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FOG(p) + SHIM(p) + FIRE(p, 6)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7)
    js += FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += FT("#rl-top", {"scaleY": 1, "svgOrigin": "0 -176"}, {"scaleY": .02, "duration": 4.6, "ease": "none"}, 0.4) + FT("#rl-bot", {"scaleY": .5, "svgOrigin": "0 -26"}, {"scaleY": 1, "duration": 4.6, "ease": "none"}, 0.4)
    js += FT("#rl-gl", {"opacity": 1}, {"opacity": .15, "duration": 1.0, "ease": "power1.in"}, 5.0) + FT(f".{p}-gl", {"opacity": .5}, {"opacity": .1, "duration": 1.0, "ease": "power1.in"}, 5.0)
    js += FT(f".{p}-cj", {"x": 0, "opacity": 0}, {"x": 1100, "opacity": 1, "duration": 5.6, "ease": "none", "stagger": .12}, 1.0)
    js += RINGS_JS(p, 540, 1800, 5.0, 3, .5, 1.8, 7, .5, "ring", 2.2)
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



