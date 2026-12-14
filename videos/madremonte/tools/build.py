#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'El Sombrerón' (9:16, episodio 4: ~97 s, con minihistoria).  Uso: python3 tools/build.py [--audio]"""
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
END = round(starts[-1] + D[-1] + 3.6, 2)
def at(l, f=0.0): return starts[l] + D[l] * f


# ------------------------------------------------------------ escenas: (id, línea, fracción)
def W(l, k): return round(WORDS[l][k][1] / D[l], 4)          # fracción de la línea l donde arranca la palabra k
def F(l, k, off=0.0): return round((WORDS[l][k][1] + off) / D[l], 4)   # ... con un desfase en segundos
SCENE_DEF = [("s01",0,0),("s02",0,W(0,9)),("s03",1,0),("s04",1,W(1,8)),("s05",2,0),("s06",2,W(2,6)),("s07",3,0),("s08",3,W(3,6)),
             ("s09",4,0),("s10",4,W(4,5)),("s11",5,0),("s12",7,0),("s13",8,0),("s14",8,W(8,9)),("s15",9,0),("s16",10,0),
             ("s17",10,W(10,6)),("s18",11,0),("s19",11,W(11,6)),("s20",11,W(11,9)),("s21",12,0),("s22",12,W(12,4)),("s23",13,0),
             ("s24",13,W(13,5)),("s25",14,0),("s26",15,0),("s27",16,0),("s28",16,W(16,6)),("s29",16,1.077),("s30",17,W(17,4)),
             ("s31",17,W(17,8)),("s32",17,W(17,17)),("s33",18,0),("s34",19,0),("s35",19,W(19,5)),("s36",19,W(19,12)),("s37",20,0),
             ("s38",20,W(20,6)),("s39",20,W(20,10)),("s40",21,0),("s41",21,W(21,11)),("s42",22,0)]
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
    d = DUR[sid]; js = FT(f".{sid}-wisp", {"x": -70}, {"x": 70, "duration": d, "ease": "none"}, 0)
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


# =========================================================== ESCENAS · EL SOMBRERÓN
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
def MV(i, rig):
    """envoltorio sin transform para mover/escalar un rig con MOVE (animar -pos con escala != 1 hace saltar el origen en GSAP)"""
    return f'<g id="{i}-mv">{rig}</g>'

def MOVE(i, x0, x1, t0, t1, y0=0, y1=None, s0=None, s1=None, ease="none"):
    """anima el envoltorio {i}-mv (ver MV): posición de los pies (x,y) y, opcional, escala"""
    a = {"smoothOrigin": False, "svgOrigin": "0 0", "x": x0, "y": y0}; b = {"smoothOrigin": False, "x": x1, "y": y0 if y1 is None else y1, "duration": t1 - t0, "ease": ease}
    if s0 is not None: a["scale"] = s0; b["scale"] = s0 if s1 is None else s1
    return FT(f"#{i}-mv", a, b, t0)

def GALLOP(i, x0, x1, t0, t1, per=.44, amp=40, y=0, bob=16, tail=10, ease="none", legs=True, cape=True):
    n = max(1, int((t1 - t0) / (per / 2)))
    js = MOVE(i, x0, x1, t0, t1, y, y, None, None, ease) if x1 != x0 else ""
    if legs:
        for pair, sg in ((("lf1", "lb2"), 1), (("lf2", "lb1"), -1)):
            for nm in pair:
                js += FT(f"#{i}-{nm}", {"rotation": -sg * amp, "svgOrigin": "0 0"}, {"rotation": sg * amp, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, t0)
    js += FT(f"#{i}-bob", {"y": 0}, {"y": -bob, "duration": per / 4, "ease": "sine.inOut", "repeat": n * 2 + 1, "yoyo": True}, t0)
    js += FT(f"#{i}-tail", {"rotation": -tail, "svgOrigin": "0 0"}, {"rotation": tail, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, t0)
    js += FT(f"#{i}-mane", {"rotation": -3, "svgOrigin": "92 -290"}, {"rotation": 4, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, t0)
    if cape: js += FT(f"#{i}-cape", {"rotation": -3, "svgOrigin": "18 -434"}, {"rotation": 5, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, t0)
    return js

def SPARKS(p, pts, t0, t1, per=.22, n=4, spread=110, up=130, cls="sp"):
    """chispas en cada golpe de casco/cadena. pts = puntos (x,y) de impacto que se van alternando. Devuelve (svg, js)."""
    svg, js = "", ""; r = R(11); k = 0; t = t0; b = 0
    while t < t1 - .08:
        px, py = pts[b % len(pts)]
        for j in range(n):
            dx = r.uniform(-spread, spread); dy = r.uniform(.25, 1.0) * up
            nid = f"{p}-{cls}{k}"
            svg += f'<g id="{nid}" opacity="0"><circle r="{r.uniform(4.2, 8):.1f}" fill="#fff3b8"/><circle r="17" fill="#ffb347" opacity=".4"/></g>'
            js += FT(f"#{nid}", {"x": px, "y": py, "opacity": 0, "scale": 1, "svgOrigin": "0 0"}, {"x": px + dx * .45, "y": py - dy * .8, "opacity": 1, "duration": .06, "ease": "none"}, round(t, 3))
            js += TO(f"#{nid}", {"x": px + dx, "y": py - dy * .2 + 50, "opacity": 0, "scale": .3, "duration": .36, "ease": "power2.out"}, round(t + .06, 3))
            k += 1
        t += per; b += 1
    return svg, js

def SPEED(p, ys, t0, dur, n=1, cls="spd", col="#cfd9f0", op=.28):
    """rayas de velocidad horizontales (de derecha a izquierda)"""
    svg = "".join(f'<rect id="{p}-{cls}{k}" x="0" y="{y}" width="{260 + (k % 3) * 120}" height="{3 + k % 2}" rx="2" fill="{col}" opacity="0"/>' for k, y in enumerate(ys))
    js = ""
    for k, y in enumerate(ys):
        for m in range(n):
            js += FT(f"#{p}-{cls}{k}", {"x": 1300, "opacity": 0}, {"x": -500, "opacity": op, "duration": .55 + (k % 3) * .08, "ease": "none", "immediateRender": False}, round(t0 + m * .62 + (k * .13) % .5, 3))
    return svg, js

def farol_poste(p, x, y, s=1.0, lit=True):
    o = f'<g transform="translate({x},{y}) scale({s})"><rect x="-6" y="-300" width="12" height="300" fill="#10151f"/><rect x="-26" y="-318" width="52" height="14" rx="3" fill="#10151f"/>'
    if lit: o += f'<circle cx="0" cy="-330" r="170" fill="url(#{p}-lamp)"/><rect x="-14" y="-346" width="28" height="30" rx="5" fill="#ffd77a"/><path d="M-18 -346 L0 -366 L18 -346Z" fill="#10151f"/>'
    else: o += '<rect x="-14" y="-346" width="28" height="30" rx="5" fill="#2a3042"/><path d="M-18 -346 L0 -366 L18 -346Z" fill="#10151f"/>'
    return o + '</g>'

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

def NOMIRES(p, top=300, size=160):
    html = f'<div id="{p}-title"><span class="a">NO MIRES</span><span class="b">ATRÁS</span></div>'
    css = TITLE_CSS(f"#{p}-title", top, size) + f' #{p}-title .b {{ color:#ffcf6e; }}'
    return html, css

# ---------------------------------------------------------------- 1 · gancho: la calle vacía
def s01():
    p = "s01"; d = DUR[p]
    s, pr = STREET(p)
    s += jinete(f"{p}j", p, 540, 905, .12, 1) + RINGS_SVG(p, 540, 880, 3, "#cfe0ff", "ring", 3)
    sx, sy, sc = pr(3.4); sx2, sy2, sc2 = pr(5.3)
    s += MV(f"{p}a", person(f"{p}a", p, 0, 0, 1.0, "man", "back", "calm", True, shirt="#d8d2c0", pants="#3b3029", poncho=("#6a3a2a", "#d9a441"), tint="night"))
    html, css = NOMIRES(p)
    js = CAM(p, 1.0, 1.1, 0, -6, 0, -24) + FOG(p, 120) + RINGS_JS(p, 540, 880, lw(p, 0, 2), 3, .7, 2.2, 5, .5)
    js += MOVE(f"{p}a", sx, sx2, 0, d, sy, sy2, sc, sc2) + STEP(f"{p}a", 0, d, .72, 18, ("aL",), 5)
    js += FT(f"#{p}j-pos", {"opacity": 0}, {"opacity": .95, "duration": .6}, lw(p, 0, 3)) + FT(f"#{p}-title", {"opacity": 0, "scale": .9}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "back.out(1.6)"}, .15)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · no mires atrás: la sombra del sombrero
def s02():
    p = "s02"; d = DUR[p]
    s, pr = STREET(p, seed=3)
    s += f'<g id="{p}-hat">{sombrero(f"{p}h", p, 540, 760, 2.55, 1)}</g>'
    sx, sy, sc = pr(2.5)
    s += person(f"{p}a", p, sx, sy, sc, "man", "back", "calm", True, shirt="#d8d2c0", pants="#3b3029", poncho=("#6a3a2a", "#d9a441"), tint="night")
    s += RINGS_SVG(p, 540, 1100, 3, "#cfe0ff", "ring", 3)
    html, css = NOMIRES(p)
    js = CAM(p, 1.04, 1.16, 0, 0, 0, -30) + FOG(p, 100) + RINGS_JS(p, 540, 1100, .2, 3, .6, 2.0, 5, .5)
    js += FT(f"#{p}-hat", {"y": 220, "opacity": 0}, {"y": 0, "opacity": .96, "duration": 1.4, "ease": "power2.out"}, .15)
    js += FT(f"#{p}a", {"x": -2}, {"x": 2, "duration": .09, "ease": "none", "yoyo": True, "repeat": int(d / .09)}, 0) + IDLE(f"{p}a", d, 1.2, 1.4)
    js += FT(f"#{p}-title", {"opacity": 1, "scale": 1}, {"opacity": 1, "scale": 1.04, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · los pueblos de Antioquia
def s03():
    p = "s03"; d = DUR[p]
    s = BG_PUEBLO(p, (150, 430, 100), 1000, 11, lit=(0, 2), shoot_t=.8)
    s += fog(p, [1040, 1200], .2) + fireflies(p, 8, 5, 1300, 1800) + farol_poste(p, 90, 1420, 1.5) + farol_poste(p, 990, 1480, 1.8)
    s += jinete(f"{p}j", p, 540, 1010, .1, 1)
    html = f'<div id="{p}-lab">ANTIOQUIA</div>'
    css = TITLE_CSS(f"#{p}-lab", 320, 112, "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -18) + FOG(p) + FIRE(p, 8) + PAR(p, "far", -20, 20)
    js += FT(f"#{p}-lab", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, lw(p, 1, 4) - .1)
    js += FT(f"#{p}j-pos", {"opacity": 0}, {"opacity": .9, "duration": .5}, lw(p, 1, 7))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · cierran las cantinas
def s04():
    p = "s04"; d = DUR[p]
    s = BG_PUEBLO(p, (200, 430, 90), 960, 13, lit=(), church=False)
    s += f'<g id="{p}-cl">' + cantina(p, 560, 1330, 1.35, True) + '</g>' + f'<g id="{p}-cd" opacity="0">' + cantina(p, 560, 1330, 1.35, False) + '</g>'
    s += jinete(f"{p}j", p, 140, 1180, .2, 1) + farol_poste(p, 960, 1500, 1.7)
    s += person(f"{p}a", p, 250, 1520, 1.12, "man", "side", "calm", True, shirt="#d8d2c0", pants="#3b3029", tint="night")
    s += person(f"{p}b", p, 840, 1560, 1.2, "man", "front", "calm", True, shirt="#9a7a54", pants="#2d2622", mustache=True, tint="night", flip=-1)
    s += fog(p, [1340, 1500], .14)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -16) + FOG(p, 90) + PAR(p, "far", -14, 14)
    t = lw(p, 1, 12)
    js += TO(f"#{p}-cl", {"opacity": 0, "duration": .5}, t) + TO(f"#{p}-cd", {"opacity": 1, "duration": .5}, t)
    js += WALK(f"{p}a", 300, 100, 0, d - .3, .86, 12, ("aL", "aR"), 4) + FT(f"#{p}a-body", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .5)}, 0)
    js += FT(f"#{p}b", {"rotation": -2, "svgOrigin": "0 0"}, {"rotation": 3, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .9)}, 0) + IDLE(f"{p}b", d, 3, 1.2) + BLINK(f"{p}b", [.6, 2.0], 0, -2)
    js += FT(f"#{p}j-pos", {"opacity": 0}, {"opacity": .95, "duration": .5}, lw(p, 1, 10))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 5 · el caballo negro (galope)
def s05():
    p = "s05"; d = DUR[p]
    s = BG_PUEBLO(p, (780, 440, 110), 960, 17, lit=(1,), church=False)
    ssp, jsp = SPEED(p, [1290, 1360, 1440, 1520, 1590, 1660], .1, d, 3)
    s += fog(p, [1300, 1500], .15) + jinete(f"{p}j", p, 540, 1560, .98, 1) + ssp
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FOG(p, 110) + FT(f".{p}-hs", {"x": 0}, {"x": -420, "duration": d, "ease": "none"}, 0) + PAR(p, "far", 0, -80) + jsp
    js += GALLOP(f"{p}j", 540, 540, 0, d, .42, 40)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 6 · chispas del empedrado
def s06():
    p = "s06"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 6, 60, 700) + moon(p, 860, 430, 100) + empedrado(p, 1180, 1920, 31, rows=11) + fog(p, [1160, 1260], .2)
    ssp, jsp = SPARKS(p, [(792, 1556), (402, 1556), (718, 1556), (476, 1556)], .05, d, .17, 5, 120, 150)
    s += caballo(f"{p}j", p, 600, 1580, 1.9, 1, None) + ssp
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -8) + GALLOP(f"{p}j", 600, 600, 0, d, .36, 32, bob=8, cape=False) + jsp
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · un sombrero enorme
def s07():
    p = "s07"; d = DUR[p]
    s = BG_PUEBLO(p, (780, 520, 120), 1000, 19, lit=(3,), church=False) + fog(p, [1300, 1500], .14)
    s += jinete(f"{p}j", p, 480, 1590, 1.42, 1)
    js = CAM(p, 1.0, 1.14, 0, -10, 0, 40) + FOG(p, 80) + GALLOP(f"{p}j", 480, 480, 0, d, .5, 22, bob=8, tail=6) + FT(f"#{p}j-hatin", {"rotation": -1.4, "svgOrigin": "0 0"}, {"rotation": 1.6, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .7)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · nadie le ha visto la cara
def s08():
    p = "s08"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 8, 90, 700) + moon(p, 540, 520, 150, 1.9)
    s += f'<g id="{p}-g">' + f'<path d="M80 1500 C100 1180 330 1080 540 1070 C750 1080 980 1180 1000 1500 L1000 1920 L80 1920Z" fill="#05070c"/>'
    s += f'<path d="M80 1500 C100 1180 330 1080 540 1070 C750 1080 980 1180 1000 1500" stroke="{SB_RIM}" stroke-width="5" fill="none" opacity=".6"/>'
    s += f'<ellipse cx="540" cy="900" rx="205" ry="240" fill="#010207"/><ellipse cx="540" cy="900" rx="205" ry="240" fill="none" stroke="{SB_RIM}" stroke-width="3" opacity=".25"/>'
    s += sombrero(f"{p}h", p, 540, 700, 2.4, 1) + '</g>'
    js = CAM(p, 1.0, 1.45, 0, 0, 0, 120, "power1.in") + FT(f"#{p}h", {"rotation": -.6, "svgOrigin": "0 0"}, {"rotation": .6, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    js += FT(f"#{p}-g", {"opacity": .0}, {"opacity": 1, "duration": .01}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · dos perros negros con cadenas
def s09():
    p = "s09"; d = DUR[p]
    s = BG_PUEBLO(p, (230, 450, 100), 960, 23, lit=(), church=False) + fog(p, [1300, 1480], .14)
    s += perro_negro(f"{p}b", p, -300, 1420, 1.4, 1) + perro_negro(f"{p}a", p, -300, 1520, 1.7, 1)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -8) + FOG(p, 90) + FT(f".{p}-hs", {"x": 0}, {"x": -160, "duration": d, "ease": "none"}, 0)
    js += DOGRUN(f"{p}a", -480, 1650, 0, d, .34) + DOGRUN(f"{p}b", -700, 1500, .25, d, .36)
    for i_ in ("a", "b"): js += FT(f"#{p}{i_}-chain", {"rotation": -7, "svgOrigin": "54 -74"}, {"rotation": 7, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .3)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · arrastrando cadenas de hierro
def s10():
    p = "s10"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 10, 60, 700) + empedrado(p, 1060, 1920, 37, rows=12) + fog(p, [1040, 1160], .2)
    ssp, jsp = SPARKS(p, [(200, 1420), (360, 1428), (80, 1416)], .05, d, .15, 4, 90, 110)
    s += cadena_suelo(p, 275, 1406, -420, 1470, 22, 24, 13, 7, 40) + perro_negro(f"{p}a", p, 700, 1426, 1.7, 1) + ssp
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FOG(p, 90) + DOGRUN(f"{p}a", 700, 700, 0, d, .34) + jsp
    js += FT(f".{p}-chain", {"x": -26}, {"x": 26, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .2)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 11 · título: EL SOMBRERÓN
def s11():
    p = "s11"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 11, 100, 700) + wisps(p, 4, [300, 470], "#7d93cf", .13) + moon(p, 540, 900, 200, 2.2)
    s += f'<g class="{p}-far">' + mountains(p, 1220, [("#0a1030", 240, "#2a3a7a"), ("#070b1e", 170, "#34478a")]) + '</g>' + hills(p, 1230, "#060a18", 3, 50) + f'<rect y="1240" width="1080" height="700" fill="#04060d"/>'
    s += MV(f"{p}j", jinete(f"{p}j", p, 0, 0, .78, 1)) + fog(p, [1230, 1330], .16)
    html = f'<div id="{p}-t"><span>EL SOMBRERÓN</span></div><div id="{p}-sub">ANTIOQUIA · VIEJO CALDAS</div>'
    css = TITLE_CSS(f"#{p}-t", 290, 124, "#f6f1de") + TITLE_CSS(f"#{p}-sub", 450, 44, "#c8d4ea") + f' #{p}-sub {{ font-weight:400; letter-spacing:.28em; }}'
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FOG(p, 90) + GALLOP(f"{p}j", 120, 960, 0, d, .54, 26, 1250, 10)
    js += FT(f"#{p}-t", {"opacity": 0, "scale": .9, "y": 16}, {"opacity": 1, "scale": 1, "y": 0, "duration": .6, "ease": "back.out(1.5)"}, .15) + FT(f"#{p}-sub", {"opacity": 0}, {"opacity": 1, "duration": .6}, .7)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- interior de cantina (ancho para panear)
def INT_CANTINA(p, w=3000):
    s = defs(p, "amber") + f'<rect width="{w}" height="1920" fill="#1a0f0a"/><rect x="0" y="240" width="{w}" height="1080" fill="#3a2316"/>'
    s += "".join(f'<rect x="{x}" y="240" width="5" height="1080" fill="#000" opacity=".2"/>' for x in range(0, w, 72))
    cols = ("#2c5a3a", "#7a4a22", "#2a4a7a", "#8a2a2a", "#c9a24a")
    for k, sx in enumerate(range(60, w, 430)):
        s += f'<rect x="{sx}" y="560" width="350" height="12" fill="#2a1a10"/><rect x="{sx}" y="760" width="350" height="12" fill="#2a1a10"/>'
        s += "".join(botella(sx + 40 + j * 60, 560, .68, 0, cols[(k + j) % 5]) + botella(sx + 40 + j * 60, 760, .68, 0, cols[(k + j + 2) % 5]) for j in range(5))
    for k, lx in enumerate((540, 1500, 2460)):
        s += f'<path d="M{lx} 240 L{lx} 420" stroke="#2a1e14" stroke-width="5"/>' + lantern(f"{p}l{k}", p, lx, 470, 2.6)
    s += f'<rect x="0" y="1300" width="{w}" height="620" fill="#24150d"/>' + "".join(f'<path d="M0 {y} L{w} {y}" stroke="#000" stroke-opacity=".28" stroke-width="3"/>' for y in (1360, 1440, 1540, 1660, 1800))
    s += f'<rect width="{w}" height="1920" fill="#ff8a30" opacity=".09"/>'
    return s

# ---------------------------------------------------------------- 12 · borrachos, tahúres y pendencieros
def s12():
    p = "s12"; d = DUR[p]
    s = INT_CANTINA(p)
    # A: el borracho
    s += person(f"{p}a", p, 540, 1520, 1.25, "man", "front", "calm", True, shirt="#b8a888", pants="#3b3029", mustache=True, tint="amber") + mesa(540, 1420, 1.0, 400)
    s += botella(430, 1396, 1.25, -8) + botella(660, 1400, 1.1, 12, "#7a4a22") + vaso(560, 1398, 1.5)
    # B: los tahúres
    s += person(f"{p}b", p, 1330, 1520, 1.2, "man", "front", "calm", False, shirt="#6a3a2a", pants="#2d2622", hair="#1a1410", tint="amber") + person(f"{p}c", p, 1670, 1520, 1.2, "man", "front", "calm", True, shirt="#4a5a6a", pants="#2d2622", mustache=True, tint="amber", flip=-1)
    s += mesa(1500, 1420, 1.0, 560) + dado(1450, 1392, 1.25, 14, 5) + dado(1528, 1398, 1.25, -22, 6) + "".join(f'<ellipse cx="{1590+k*16}" cy="{1398-(k%2)*4}" rx="14" ry="5" fill="#e0b24a"/>' for k in range(4)) + vaso(1380, 1398, 1.3)
    # C: los pendencieros
    s += person(f"{p}d", p, 2300, 1520, 1.25, "man", "side", "angry", True, shirt="#7a3a2a", pants="#3b3029", tint="amber") + person(f"{p}e", p, 2620, 1520, 1.25, "man", "side", "angry", True, shirt="#3a5a4a", pants="#2d2622", mustache=True, tint="amber", flip=-1)
    s += f'<g transform="translate(2470,1500) rotate(-80)"><rect x="-8" y="-150" width="16" height="150" fill="#5a3a22"/><rect x="-40" y="-150" width="80" height="12" fill="#5a3a22"/></g>'
    js = FT(f"#{p}-cam", {"x": 0}, {"x": -960, "duration": 1.0, "ease": "sine.inOut"}, .45) + TO(f"#{p}-cam", {"x": -1920, "duration": 1.0, "ease": "sine.inOut"}, 2.15)
    js += FT(f"#{p}a-body", {"rotation": -5, "svgOrigin": "0 0"}, {"rotation": 5, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + IDLE(f"{p}a", d, 4, 1.1) + BLINK(f"{p}a", [.7, 2.4], 0, -2)
    js += FT(f"#{p}b-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -40, "duration": .35, "ease": "sine.inOut", "yoyo": True, "repeat": 7}, .8) + FT(f"#{p}c-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 40, "duration": .35, "ease": "sine.inOut", "yoyo": True, "repeat": 7}, 1.0)
    js += IDLE(f"{p}b", d, 2, 1.0) + IDLE(f"{p}c", d, 2, 1.2) + BLINK(f"{p}b", [1.2, 2.6], 0, -2) + BLINK(f"{p}c", [1.6], 0, -2)
    for nm, sg in (("d", 1), ("e", -1)):
        js += FT(f"#{p}{nm}-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -105, "duration": .3, "ease": "power2.out"}, 2.5) + FT(f"#{p}{nm}-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -95, "duration": .3, "ease": "power2.out"}, 2.6)
        js += FT(f"#{p}{nm}-body", {"x": 0}, {"x": sg * 8, "duration": .18, "ease": "sine.inOut", "yoyo": True, "repeat": 9}, 2.7)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · sombras en la ventana (sin violencia explícita)
def s13():
    p = "s13"; d = DUR[p]
    s = defs(p, "amber") + f'<rect width="1080" height="1920" fill="#0e121e"/>' + "".join(f'<rect x="0" y="{y}" width="1080" height="3" fill="#000" opacity=".25"/>' for y in range(240, 1920, 60))
    s += f'<rect x="300" y="470" width="480" height="640" fill="#4a3320"/><rect x="326" y="496" width="428" height="588" fill="#ffc86a"/><rect x="326" y="496" width="428" height="588" fill="#ffb347" opacity=".55" filter="url(#{p}-glow)"/>'
    s += f'<clipPath id="{p}-wc"><rect x="326" y="496" width="428" height="588"/></clipPath><g clip-path="url(#{p}-wc)">'
    s += person(f"{p}a", p, 620, 1190, 1.75, "man", "front", "angry", False, tint="sil") + person(f"{p}b", p, 440, 1170, 1.05, "woman", "front", "sad", False, tint="sil") + '</g>'
    s += f'<path d="M540 496 L540 1084 M326 790 L754 790" stroke="#4a3320" stroke-width="14"/><rect x="290" y="1096" width="500" height="26" fill="#3a2616"/>'
    s += f'<rect x="-40" y="1500" width="1160" height="420" fill="#07090f"/>' + fog(p, [1400, 1560], .18)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + FOG(p, 70)
    js += FT(f"#{p}a-aR", {"rotation": -20, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .5, "ease": "power2.out"}, .5) + FT(f"#{p}a-aL", {"rotation": 10, "svgOrigin": "0 0"}, {"rotation": -30, "duration": .5, "ease": "power2.out"}, .6)
    js += FT(f"#{p}a", {"x": -5}, {"x": 5, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, 0) + FT(f"#{p}b", {"y": 0}, {"y": 14, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 14 · los hijos sin comer
def s14():
    p = "s14"; d = DUR[p]
    s = defs(p, "amber") + f'<rect width="1080" height="1920" fill="#1a0f0a"/><rect y="300" width="1080" height="1000" fill="#33201a"/>' + "".join(f'<rect x="{x}" y="300" width="5" height="1000" fill="#000" opacity=".2"/>' for x in range(0, 1080, 72))
    s += f'<rect x="740" y="520" width="230" height="300" fill="#2a1a10"/><rect x="752" y="532" width="206" height="276" fill="#16213a"/><path d="M855 532 L855 808 M752 670 L958 670" stroke="#2a1a10" stroke-width="8"/><circle cx="880" cy="640" r="20" fill="#f6f1de" opacity=".7"/>'
    s += f'<rect y="1300" width="1080" height="620" fill="#24150d"/><rect width="1080" height="1920" fill="#ff8a30" opacity=".07"/>'
    s += child(f"{p}a", p, 380, 1560, 1.9, True, "amber", "sad", 1, "#d9a441") + child(f"{p}b", p, 700, 1560, 1.9, False, "amber", "sad", -1, "#c4545a")
    s += mesa(540, 1420, 1.0, 640)
    s += "".join(f'<ellipse cx="{x}" cy="1400" rx="62" ry="14" fill="#cfc9bb"/><ellipse cx="{x}" cy="1398" rx="44" ry="8" fill="#a8a294"/>' for x in (370, 710)) + f'<path d="M520 1394 l30 -2 M512 1400 l40 0" stroke="#aaa" stroke-width="5"/>'
    s += f'<rect x="520" y="1316" width="26" height="80" fill="#e8d8b0"/><ellipse cx="533" cy="1296" rx="14" ry="26" fill="#ffd27a" id="{p}-fl"/><circle cx="533" cy="1300" r="140" fill="url(#{p}-lamp)"/>'
    js = CAM(p, 1.04, 1.22, 0, 0, 0, -30) + FT(f"#{p}-fl", {"scaleY": .86, "svgOrigin": "533 1320"}, {"scaleY": 1.1, "duration": .17, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .17)}, 0)
    js += IDLE(f"{p}a", d, 3, 2.2) + IDLE(f"{p}b", d, 3, 2.0) + BLINK(f"{p}a", [1.1, 2.2], 0, -2) + BLINK(f"{p}b", [1.6], 0, -2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · primero se oye el galope
def s15():
    p = "s15"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 15, 70, 700) + moon(p, 840, 420, 95) + hills(p, 1160, "#0b1330", 4, 60) + f'<rect y="1160" width="1080" height="800" fill="#0a1018"/>' + empedrado(p, 1160, 1920, 41, rows=11)
    s += person(f"{p}a", p, 380, 1360, 1.9, "man", "side", "surprised", True, shirt="#d8d2c0", pants="#3b3029", tint="night", flip=-1)
    s += RINGS_SVG(p, 1120, 860, 5, "#cfe0ff", "ring", 5) + fog(p, [1180, 1320], .2)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -8) + FOG(p, 90) + RINGS_JS(p, 1120, 860, .1, 5, .35, 1.8, 6, .6) + IDLE(f"{p}a", d, 2, .5) + BLINK(f"{p}a", [.9], 0, -2)
    js += FT(f"#{p}a-body", {"y": 0}, {"y": -4, "duration": .1, "ease": "none", "yoyo": True, "repeat": int(d / .1)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · la voz ronca
def s16():
    p = "s16"; d = DUR[p]
    s = BG_PUEBLO(p, (230, 450, 100), 960, 29, lit=(1,), church=False) + fog(p, [1320, 1500], .16)
    s += person(f"{p}a", p, 300, 1560, 1.5, "man", "front", "scared", True, shirt="#d8d2c0", pants="#3b3029", tint="night")
    s += MV(f"{p}j", jinete(f"{p}j", p, 0, 0, 1.12, -1)) + RINGS_SVG(p, 700, 800, 4, "#9fb4d8", "ring", 4)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FOG(p, 80) + MOVE(f"{p}j", 1500, 790, 0, 1.3, 1590, 1590, None, None, "power2.out")
    js += GALLOP(f"{p}j", 790, 790, 0, d, .4, 30)
    js += RINGS_JS(p, 700, 800, 1.2, 4, .5, 1.6, 6, .6) + IDLE(f"{p}a", d, 2, .5) + BLINK(f"{p}a", [1.0], 0, -2) + FT(f"#{p}a-body", {"x": -3}, {"x": 3, "duration": .08, "ease": "none", "yoyo": True, "repeat": int(d / .08)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · ¿ME LO PONGO?
def MELOPONGO(p, top=300, size=150):
    html = f'<div id="{p}-title"><span class="a">¿ME LO</span><span class="b">PONGO?</span></div>'
    css = TITLE_CSS(f"#{p}-title", top, size) + f' #{p}-title .b {{ color:#ffcf6e; }}'
    return html, css

def s17():
    p = "s17"; d = DUR[p]
    s = defs(p) + f'<rect width="1080" height="1920" fill="#02030a"/><ellipse cx="540" cy="1250" rx="620" ry="420" fill="url(#{p}-aura)" opacity=".5"/>'
    s += f'<g id="{p}-hw">' + sombrero(f"{p}h", p, 540, 1450, 2.3, 1) + '</g>' + RINGS_SVG(p, 540, 1200, 4, "#9fb4d8", "ring", 4)
    html, css = MELOPONGO(p)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + RINGS_JS(p, 540, 1200, .1, 4, .3, 1.4, 5, .6) + FT(f"#{p}-hw", {"y": 90, "rotation": -4, "svgOrigin": "540 1450"}, {"y": 0, "rotation": 3, "duration": d, "ease": "sine.out"}, 0)
    js += FT(f"#{p}-title", {"opacity": 0, "scale": .85}, {"opacity": 1, "scale": 1, "duration": .35, "ease": "back.out(2)"}, .05) + FT(f"#{p}-title", {"x": -3}, {"x": 3, "duration": .06, "ease": "none", "yoyo": True, "repeat": int(d / .06)}, .4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · antes de que alcances a correr
def s18():
    p = "s18"; d = DUR[p]
    s = BG_PUEBLO(p, (860, 450, 100), 960, 31, lit=(2,), church=False) + fog(p, [1320, 1500], .14)
    s += MV(f"{p}j", jinete(f"{p}j", p, 0, 0, .95, 1))
    s += MV(f"{p}a", person(f"{p}a", p, 0, 0, 1.0, "man", "side", "scared", True, shirt="#d8d2c0", pants="#3b3029", tint="night"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FOG(p, 80) + FT(f".{p}-hs", {"x": 0}, {"x": -200, "duration": d, "ease": "none"}, 0)
    js += GALLOP(f"{p}j", -260, 330, 0, d, .38, 36, 1360) + MOVE(f"{p}a", 560, 900, 0, d, 1500, 1500) + STEP(f"{p}a", 0, d, .34, 48, ("aL", "aR"), 12)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · el sombrero vuela
def s19():
    p = "s19"; d = DUR[p]
    s = BG_PUEBLO(p, (860, 450, 100), 960, 33, lit=(2,), church=False) + fog(p, [1320, 1500], .14)
    s += jinete(f"{p}j", p, 250, 1500, 1.0, 1, None, 190, False)
    s += person(f"{p}a", p, 860, 1560, 1.2, "man", "side", "scared", True, shirt="#d8d2c0", pants="#3b3029", tint="night")
    s += MV(f"{p}hh", sombrero(f"{p}hx", p, 0, 0, 1.0, 1)) + RINGS_SVG(p, 260, 960, 3, "#9fb4d8", "ring", 4)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FOG(p, 70) + GALLOP(f"{p}j", 250, 250, 0, d, .5, 14, bob=6) + WALK(f"{p}a", 860, 760, 0, d, .4, 40, ("aL", "aR"), 8)
    js += MOVE(f"{p}hh", 250, 760, 0, d, 1000, 1300, .55, 1.1, "power1.inOut") + FT(f"#{p}hx-pos", {"rotation": -20, "svgOrigin": "0 0"}, {"rotation": 340, "duration": d, "ease": "power1.inOut"}, 0)
    js += FT(f"#{p}hx", {"y": 0}, {"y": -380, "duration": d * .5, "ease": "power2.out"}, 0) + TO(f"#{p}hx", {"y": 0, "duration": d * .5, "ease": "power2.in"}, d * .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 20 · empieza a crecer
def s20():
    p = "s20"; d = DUR[p]
    s = BG_PUEBLO(p, (230, 450, 100), 960, 35, lit=(0,), church=False) + fog(p, [1320, 1500], .14)
    s += f'<ellipse id="{p}-sh" cx="540" cy="1590" rx="300" ry="60" fill="#000" opacity="0"/>'
    s += person(f"{p}a", p, 540, 1590, 1.25, "man", "front", "scared", True, shirt="#d8d2c0", pants="#3b3029", tint="night")
    s += MV(f"{p}hh", sombrero(f"{p}hx", p, 0, 0, 1.0, 1))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -8) + FOG(p, 70) + MOVE(f"{p}hh", 540, 540, 0, d, 760, 600, .45, 3.0, "power2.in")
    js += FT(f"#{p}-sh", {"opacity": 0, "scaleX": .4, "svgOrigin": "540 1590"}, {"opacity": .85, "scaleX": 4.2, "duration": d, "ease": "power2.in"}, 0)
    js += IDLE(f"{p}a", d, 3, .4) + FT(f"#{p}a-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 150, "duration": .5, "ease": "power2.out"}, .3) + FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .5, "ease": "power2.out"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · te cubre entero
def s21():
    p = "s21"; d = DUR[p]
    s = BG_PUEBLO(p, (230, 450, 100), 960, 37, lit=(), church=False) + fog(p, [1320, 1500], .14)
    s += person(f"{p}a", p, 540, 1620, 1.1, "man", "front", "scared", True, shirt="#d8d2c0", pants="#3b3029", tint="night")
    s += MV(f"{p}hh", sombrero_bajo(f"{p}hx", p, 0, 0, 1.0, 214))
    js = MOVE(f"{p}hh", 540, 540, 0, d - .45, 560, 1000, .4, 8.0, "power2.in") + IDLE(f"{p}a", d, 3, .4) + FT(f"#{p}a-aL", {"rotation": 100}, {"rotation": 160, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · todo se vuelve oscuro
def s22():
    p = "s22"; d = DUR[p]
    def eyes(i, x, y, sc):
        return (f'<g transform="translate({x},{y}) scale({sc})"><g id="{p}-{i}" opacity="0"><circle cx="-34" cy="0" r="26" fill="#ffd86a" opacity=".3"/><circle cx="34" cy="0" r="26" fill="#ffd86a" opacity=".3"/>'
                f'<ellipse cx="-34" cy="0" rx="13" ry="9" fill="#ffe9a0"/><ellipse cx="34" cy="0" rx="13" ry="9" fill="#ffe9a0"/><ellipse cx="-34" cy="0" rx="3.5" ry="8" fill="#2a1500"/><ellipse cx="34" cy="0" rx="3.5" ry="8" fill="#2a1500"/></g></g>')
    s = defs(p) + f'<rect width="1080" height="1920" fill="#010207"/>' + f'<ellipse cx="540" cy="1000" rx="520" ry="260" fill="none" stroke="{SB_RIM}" stroke-width="5" opacity=".18"/>'
    s += eyes("e1", 330, 1100, 1.5) + eyes("e2", 760, 1010, 1.0) + eyes("e3", 560, 1250, .7)
    js = ""
    for k, (t0, ph) in enumerate(((.5, 0), (.9, .1), (1.4, .2))):
        js += FT(f"#{p}-e{k+1}", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power1.out"}, t0) + FT(f"#{p}-e{k+1}", {"scaleY": 1, "svgOrigin": "0 0"}, {"scaleY": .1, "duration": .08, "ease": "none", "yoyo": True, "repeat": 1, "immediateRender": False}, t0 + 1.0 + ph)
    js += FT(f"#{p}-cam", {"scale": 1.0}, {"scale": 1.05, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- amanecer (calle del pueblo)
def BG_ALBA(p, seed=3, sun_xy=(300, 920, 90), lit=()):
    s = defs(p, "dawn") + sky(p, "dawn") + f'<circle cx="{sun_xy[0]}" cy="{sun_xy[1]}" r="300" fill="url(#{p}-sun)"/><circle cx="{sun_xy[0]}" cy="{sun_xy[1]}" r="{sun_xy[2]}" fill="#ffe2a8"/>'
    s += wisps(p, seed + 9, [300, 460, 640], "#e9c7c0", .22) + f'<g class="{p}-far">' + mountains(p, 980, [("#46598a", 300, "#7d8fb8"), ("#3a4a76", 210, "#6a7ca8")]) + '</g>' + hills(p, 1020, "#2e3a5c", seed + 2, 60)
    by = 1175
    s += f'<g class="{p}-hs">' + church(p, 560, by - 10, 1.0, "#8a8aa0", "#6a4a4a")
    for k, (hx, hs_) in enumerate(((120, .84), (420, .5), (700, .52), (980, .84))): s += house(p, hx, by, hs_, lit=k in lit, wall="#8e93ae", roof="#6a4a4a", door="#2a1c18", balcony=True, glow=False, seed=k)
    s += '</g>' + f'<rect x="-40" y="{by}" width="1160" height="800" fill="#3a3f52"/>' + empedrado(p, by, 1920, seed + 20, cols=("#4a5068", "#555b74", "#3d4258"), hl="#8b92b0", base="#3a3f52", rows=12)
    return s + f'<rect width="1080" height="1920" fill="#ffb888" opacity=".07"/>'

# ---------------------------------------------------------------- 23 · al amanecer
def s23():
    p = "s23"; d = DUR[p]
    s = BG_ALBA(p, 3, (300, 940, 90)) + fog(p, [1100, 1300], .3, "#f0d8c8") + hen(f"{p}n", p, 780, 1500, 1.1, -1, "#c9733a", None)
    html = f'<div id="{p}-lab">AL AMANECER</div>'
    css = TITLE_CSS(f"#{p}-lab", 330, 100, "#fff0d6")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -14) + FOG(p, 120) + PAR(p, "far", -16, 16) + HEN(f"{p}n", d) + FT(f"#{p}-lab", {"opacity": 0, "y": 18}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .1) + TO(f"#{p}-lab", {"opacity": 0, "duration": .4}, d - .7)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · el hombre tirado en la calle
def s24():
    p = "s24"; d = DUR[p]
    s = BG_ALBA(p, 5, (820, 960, 90)) + fog(p, [1150, 1320], .25, "#f0d8c8")
    s += f'<g id="{p}-lie"><g transform="translate(700,1500) rotate(-90)">' + person(f"{p}a", p, 0, 0, 1.3, "man", "front", "scared", False, skin="#d9c9bb", shirt="#cfc8b8", pants="#3b3029", tint="dawn") + '</g></g>'
    s += MV(f"{p}b", person(f"{p}b", p, 0, 0, 1.15, "woman", "front", "sad", False, shirt="#efe6d2", skirt="#5a6a8a", hairstyle="braid", scarf="#a8452f", tint="dawn", flip=-1))
    s += MV(f"{p}c", person(f"{p}c", p, 0, 0, 1.1, "man", "front", "sad", True, old=True, shirt="#cfc8b8", pants="#3b3029", tint="dawn", flip=-1))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 100) + FT(f"#{p}-lie", {"x": -3, "y": 0}, {"x": 3, "y": 0, "duration": .07, "ease": "none", "yoyo": True, "repeat": int(d / .07)}, 0)
    js += MOVE(f"{p}b", 1180, 830, .2, 1.6, 1580, 1580, None, None, "power2.out") + STEP(f"{p}b", .2, 1.6, .8, 14, ("aL",), 4) + MOVE(f"{p}c", 1260, 960, .4, 2.0, 1560, 1560, None, None, "power2.out") + STEP(f"{p}c", .4, 2.0, .9, 12, ("aL",), 4)
    js += IDLE(f"{p}b", d, 2, 1.2) + BLINK(f"{p}b", [1.8], 0, -2) + BLINK(f"{p}c", [2.2], 0, -2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · no vuelven a probar un trago
def s25():
    p = "s25"; d = DUR[p]
    s = defs(p, "dawn") + sky(p, "dawn") + f'<rect y="300" width="1080" height="1000" fill="#4a3a38"/>' + "".join(f'<rect x="{x}" y="300" width="5" height="1000" fill="#000" opacity=".15"/>' for x in range(0, 1080, 72))
    s += f'<rect x="90" y="470" width="260" height="340" fill="#2a1a10"/><rect x="104" y="484" width="232" height="312" fill="#f2c890"/><path d="M220 484 L220 796 M104 640 L336 640" stroke="#2a1a10" stroke-width="8"/>'
    s += f'<rect y="1300" width="1080" height="620" fill="#2e211a"/><rect width="1080" height="1920" fill="#ffb888" opacity=".07"/>'
    s += person(f"{p}a", p, 600, 1520, 1.45, "man", "front", "sad", False, shirt="#cfc8b8", pants="#3b3029", tint="dawn") + mesa(600, 1420, 1.0, 560)
    s += f'<g id="{p}-g">' + vaso(740, 1396, 1.7) + '</g>' + f'<g id="{p}-bt">' + botella(850, 1392, 1.5, 0) + '</g>'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + IDLE(f"{p}a", d, 3, 1.5) + BLINK(f"{p}a", [.8, 2.4], 0, -2)
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -75, "duration": .5, "ease": "power2.out"}, .8) + TO(f"#{p}a-aR", {"rotation": 0, "duration": .7, "ease": "sine.inOut"}, 2.0)
    js += FT(f"#{p}-g", {"x": 0, "opacity": 1}, {"x": 330, "opacity": 0, "duration": .9, "ease": "power2.in"}, 1.1) + FT(f"#{p}-bt", {"x": 0, "opacity": 1}, {"x": 300, "opacity": 0, "duration": .9, "ease": "power2.in"}, 1.4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 26 · otros no despiertan
def s26():
    p = "s26"; d = DUR[p]
    s = BG_ALBA(p, 7, (200, 980, 80)) + f'<rect width="1080" height="1920" fill="#6a7aa0" opacity=".12"/>' + fog(p, [1150, 1320], .3, "#d8dce8")
    s += f'<g id="{p}-sheet"><path d="M180 1560 Q240 1470 360 1480 Q620 1452 840 1490 Q930 1500 920 1560 Q760 1590 540 1588 Q300 1590 180 1560Z" fill="#e6e1d4"/><path d="M360 1480 Q420 1500 400 1580 M560 1470 Q600 1500 580 1585 M740 1480 Q780 1500 770 1580" stroke="#a8a290" stroke-width="5" fill="none"/><ellipse cx="260" cy="1500" rx="62" ry="40" fill="#d8d3c4"/></g>'
    s += f'<rect x="120" y="1500" width="16" height="70" fill="#e8d8b0"/><ellipse cx="128" cy="1486" rx="10" ry="22" fill="#ffd27a" id="{p}-fl"/><circle cx="128" cy="1490" r="130" fill="url(#{p}-lamp)"/>'
    s += person(f"{p}b", p, 480, 1360, 1.0, "woman", "front", "sad", False, shirt="#efe6d2", skirt="#4a5a7a", hairstyle="braid", scarf="#a8452f", tint="dawn") + person(f"{p}c", p, 760, 1350, 1.05, "man", "front", "sad", False, shirt="#cfc8b8", pants="#3b3029", tint="dawn")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FOG(p, 90) + FT(f"#{p}-fl", {"scaleY": .86, "svgOrigin": "128 1508"}, {"scaleY": 1.12, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .2)}, 0)
    js += IDLE(f"{p}b", d, 2, 2.0) + IDLE(f"{p}c", d, 2, 2.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- barro con huellas
def MUD(p, seed=3):
    r = R(seed)
    s = defs(p, "dawn") + sky(p, "dawn") + f'<circle cx="760" cy="820" r="300" fill="url(#{p}-sun)"/><circle cx="760" cy="820" r="80" fill="#ffe2a8"/>' + wisps(p, seed, [300, 460], "#e9c7c0", .22)
    s += f'<g class="{p}-far">' + mountains(p, 900, [("#46598a", 280, "#7d8fb8"), ("#3a4a76", 200, "#6a7ca8")]) + '</g>' + hills(p, 940, "#2e3a5c", seed + 2, 50)
    s += f'<rect y="940" width="1080" height="1000" fill="#3a2a1e"/>'
    for k in range(40):
        y = 960 + (k / 40) ** 1.5 * 900; x = r.uniform(-60, 1100); w = 60 + (y - 940) * .35 * r.uniform(.4, 1)
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{w:.0f}" ry="{w*.16:.0f}" fill="{r.choice(["#2a1d14", "#4a3828", "#33261a"])}" opacity=".8"/>'
    s += f'<ellipse cx="320" cy="1560" rx="260" ry="46" fill="#7d8fb8" opacity=".55"/><ellipse cx="840" cy="1250" rx="150" ry="22" fill="#9fb0d0" opacity=".5"/><ellipse cx="760" cy="1010" rx="70" ry="9" fill="#e9c7c0" opacity=".5"/>'
    return s + f'<rect width="1080" height="1920" fill="#ffb888" opacity=".06"/>'

TRAIL = [(250, 1700, 1.5, -8), (460, 1560, 1.25, -4), (330, 1470, 1.05, -6), (560, 1385, .88, -2), (450, 1325, .74, -4), (630, 1275, .62, 0), (560, 1235, .52, -2), (680, 1200, .44, 2)]
def s27():
    p = "s27"; d = DUR[p]
    s = MUD(p, 3) + fog(p, [980, 1100], .28, "#f0d8c8")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FOG(p, 90) + PAR(p, "far", -10, 10)
    return wrap(p, s, js)

def s28():
    p = "s28"; d = DUR[p]
    s = MUD(p, 3) + fog(p, [980, 1100], .28, "#f0d8c8")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -22) + FOG(p, 90)
    for k, (x, y, sc, rot) in enumerate(TRAIL):
        s += f'<g id="{p}-hf{k}" opacity="0">{huella_casco(x, y, sc, rot)}</g>'
        s += f'<g id="{p}-pf{k}" opacity="0">{huella_perro(x + (190 if k % 2 == 0 else -190) * sc, y + 14 * sc, sc * .95, rot + 6)}</g>'
        js += FT(f"#{p}-hf{k}", {"opacity": 0}, {"opacity": 1, "duration": .16, "ease": "power1.out"}, round(lw(p, 16, 8) + k * .1, 3))
        js += FT(f"#{p}-pf{k}", {"opacity": 0}, {"opacity": 1, "duration": .16, "ease": "power1.out"}, round(lw(p, 16, 11) + k * .09, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- MINIHISTORIA (luz de farol, tonos cálidos)
AMB = dict(pal="amber", wall="#6a4630", roof="#3a2218")

# ---------------------------------------------------------------- 29 · tarjeta «MINIHISTORIA»
def s29():
    p = "s29"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + f'<rect width="1080" height="1920" fill="#000" opacity=".25"/>'
    s += f'<path d="M540 -60 L540 {820 - 150}" stroke="#2a1e14" stroke-width="7"/>' + lantern(f"{p}l", p, 540, 820, 5.4)
    s += fireflies(p, 12, 41, 900, 1700) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'
    css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FIRE(p, 12) + FT(f"#{p}l-lamp", {"opacity": .8}, {"opacity": 1, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .22)}, 0)
    js += FT(f"#{p}l-lamp", {"rotation": -3, "svgOrigin": "540 -60"}, {"rotation": 3, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "power2.out"}, .15)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .55, "ease": "back.out(1.5)"}, .25) + TO(f"#{p}-title", {"opacity": 0, "duration": .35}, d - .85)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · un pueblo del Viejo Caldas
def s30():
    p = "s30"; d = DUR[p]
    s = BG_PUEBLO(p, (90, 420, 85), 1000, 41, lit=(0, 2, 3), **AMB) + VEIL() + fog(p, [1040, 1200], .2, "#e8c8a0") + fireflies(p, 8, 5, 1300, 1800) + farol_poste(p, 90, 1420, 1.5) + farol_poste(p, 990, 1480, 1.8)
    html = f'<div id="{p}-lab">VIEJO CALDAS</div>'
    css = TITLE_CSS(f"#{p}-lab", 330, 108, "#ffd27a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -18) + FOG(p) + FIRE(p, 8) + PAR(p, "far", -20, 20) + FT(f"#{p}-lab", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": .5, "ease": "power2.out"}, .1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · el mercado de la semana
def s31():
    p = "s31"; d = DUR[p]
    s = BG_PUEBLO(p, (860, 430, 100), 1000, 43, lit=(1, 3), church=False, **AMB) + VEIL() + fog(p, [1240, 1400], .16, "#e8c8a0")
    s += stall(p, 250, 1370, 1.5)
    s += person(f"{p}a", p, 600, 1560, 1.5, "man", "front", "calm", True, shirt="#d8d2c0", pants="#3b3029", mustache=True, tint="amber")
    sack = lambda x, y, sc, col: f'<g transform="translate({x},{y}) scale({sc})"><path d="M-60 0 Q-74 -80 -34 -118 L34 -118 Q74 -80 60 0Z" fill="{col}"/><path d="M-34 -118 Q0 -140 34 -118 L26 -104 Q0 -116 -26 -104Z" fill="#a8803a"/><path d="M-36 -60 Q0 -48 36 -60" stroke="#000" stroke-opacity=".2" stroke-width="4" fill="none"/></g>'
    s += sack(820, 1580, 1.3, "#b89a62") + sack(930, 1600, 1.0, "#a8803a")
    s += f'<g transform="translate(330,1590)"><path d="M-110 0 L-90 -60 L90 -60 L110 0Z" fill="#6a4426"/><path d="M-100 -34 L100 -34" stroke="#3a2616" stroke-width="5"/>' + "".join(f'<circle cx="{-70+k*35}" cy="{-72-(k%2)*10}" r="22" fill="{c}"/>' for k, c in enumerate(("#e8a02a", "#d0452a", "#e8c02a", "#8aa83a", "#d0452a", "#e8a02a"))) + '</g>'
    s += hen(f"{p}n", p, 860, 1700, 1.2, -1, "#c9733a", "amber")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FOG(p, 70) + IDLE(f"{p}a", d, 2, 1.6) + BLINK(f"{p}a", [.8, 1.7], 0, -2) + HEN(f"{p}n", d)
    js += FT(f"#{p}a-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -16, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 32 · la mesa de dados
def s32():
    p = "s32"; d = DUR[p]
    s = defs(p, "amber") + f'<rect width="1080" height="1920" fill="#150d0b"/><rect y="260" width="1080" height="800" fill="#2a1a12"/>' + "".join(f'<rect x="{x}" y="260" width="5" height="800" fill="#000" opacity=".2"/>' for x in range(0, 1080, 72))
    s += person(f"{p}a", p, 160, 1160, 1.5, "man", "front", "calm", True, tint="sil") + person(f"{p}b", p, 920, 1160, 1.5, "man", "front", "angry", True, tint="sil", flip=-1)
    s += f'<path d="M-80 1100 L1160 1100 L1280 1920 L-200 1920Z" fill="#6a4426"/><path d="M-80 1100 L1160 1100 L1170 1130 L-90 1130Z" fill="#8a5a32"/>' + "".join(f'<path d="M{x} 1130 L{x*1.3-160:.0f} 1920" stroke="#3a2616" stroke-width="3" opacity=".5"/>' for x in range(0, 1100, 180))
    s += lantern(f"{p}l", p, 540, 640, 3.4) + f'<path d="M540 240 L540 600" stroke="#2a1e14" stroke-width="6"/>'
    s += coin_pile(p, 220, 1420, 2.2) + coin_pile(p, 880, 1460, 1.8, 18, 9)
    s += f'<g id="{p}-d1">' + dado(0, 0, 4.4, 0, 5) + '</g>' + f'<g id="{p}-d2">' + dado(0, 0, 4.4, 0, 6) + '</g>'
    s += f'<rect width="1080" height="1920" fill="#ff8a30" opacity=".08"/>'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FT(f"#{p}l-lamp", {"opacity": .8}, {"opacity": 1, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .2)}, 0)
    for nm, x0, x1, y1, r1 in (("d1", 40, 450, 1370, 380), ("d2", 1120, 640, 1400, -330)):
        js += FT(f"#{p}-{nm}", {"x": x0, "y": 980, "rotation": 0, "svgOrigin": "0 0"}, {"x": x1, "y": y1, "rotation": r1, "duration": .55, "ease": "power2.out"}, .1)
        js += TO(f"#{p}-{nm}", {"y": y1 - 70, "duration": .12, "ease": "power1.out"}, .65) + TO(f"#{p}-{nm}", {"y": y1, "duration": .12, "ease": "power1.in"}, .77)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 33 · sale de la cantina riéndose
def s33():
    p = "s33"; d = DUR[p]
    s = BG_PUEBLO(p, (860, 430, 100), 960, 47, lit=(), church=False, **AMB) + VEIL(op=.1)
    s += cantina(p, 420, 1330, 1.4, True) + farol_poste(p, 980, 1500, 1.7) + fog(p, [1340, 1500], .14, "#e8c8a0")
    s += MV(f"{p}a", person(f"{p}a", p, 0, 0, 1.0, "man", "front", "calm", True, shirt="#d8d2c0", pants="#3b3029", mustache=True, tint="amber"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -12) + FOG(p, 70) + MOVE(f"{p}a", 430, 720, .2, d - .3, 1330, 1560, .55, 1.3, "sine.inOut") + STEP(f"{p}a", .3, d - .3, .6, 14, ("aL", "aR"), 8)
    js += FT(f"#{p}a-head", {"rotation": -8, "svgOrigin": "0 40"}, {"rotation": 8, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .22)}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · en la esquina oyó cadenas
def s34():
    p = "s34"; d = DUR[p]
    s = BG_PUEBLO(p, (200, 430, 100), 960, 51, lit=(1,), church=False, **AMB) + VEIL(op=.07)
    s += f'<g id="{p}-cn">' + cadena_suelo(p, 1300, 1530, 900, 1590, 14, 24, 13, 7, 30) + '</g>'
    s += f'<rect x="780" y="380" width="420" height="1180" fill="#0c101c"/><rect x="780" y="380" width="14" height="1180" fill="#34466e" opacity=".6"/><rect x="900" y="640" width="150" height="190" fill="#16213a"/>' + farol_poste(p, 720, 1560, 1.6)
    s += person(f"{p}a", p, 380, 1580, 1.5, "man", "side", "scared", True, shirt="#d8d2c0", pants="#3b3029", tint="amber") + RINGS_SVG(p, 880, 1400, 4, "#cfe0ff", "ring", 4) + fog(p, [1400, 1560], .14, "#e8c8a0")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 70) + FT(f"#{p}-cn", {"x": 420}, {"x": 0, "duration": 1.3, "ease": "power2.out"}, .2) + RINGS_JS(p, 880, 1400, .3, 4, .45, 1.5, 6, .6)
    js += IDLE(f"{p}a", d, 2, .8) + BLINK(f"{p}a", [1.1], 0, -2) + FT(f"#{p}a-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -35, "duration": .5, "ease": "power2.out"}, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 35 · la voz al oído
def s35():
    p = "s35"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + f'<rect width="1080" height="1920" fill="#06080e" opacity=".7"/><circle cx="300" cy="900" r="520" fill="url(#{p}-lamp)" opacity=".55"/>'
    s += person(f"{p}a", p, 400, 1380, 1.95, "man", "side", "scared", True, shirt="#d8d2c0", pants="#3b3029", tint="amber")
    s += f'<g id="{p}-hw">' + sombrero(f"{p}h", p, 1050, 640, 2.6, 1) + '</g>' + RINGS_SVG(p, 560, 840, 4, "#cfe0ff", "ring", 4)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FT(f"#{p}-hw", {"x": 260, "y": -60, "opacity": 0}, {"x": 0, "y": 0, "opacity": 1, "duration": .9, "ease": "power2.out"}, 0) + RINGS_JS(p, 560, 840, .6, 4, .4, 1.4, 5, .6)
    js += IDLE(f"{p}a", d, 2, .7) + FT(f"#{p}a-body", {"x": -3}, {"x": 3, "duration": .08, "ease": "none", "yoyo": True, "repeat": int(d / .08)}, 0) + BLINK(f"{p}a", [1.4], 0, -2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · ¿ME LO PONGO? (otra vez, al oído)
def s36():
    p = "s36"; d = DUR[p]
    s = defs(p, "amber") + f'<rect width="1080" height="1920" fill="#02030a"/><ellipse cx="540" cy="1300" rx="600" ry="380" fill="url(#{p}-lamp)" opacity=".4"/>'
    s += person(f"{p}a", p, 540, 1700, .9, "man", "back", "scared", True, shirt="#d8d2c0", pants="#3b3029", tint="amber")
    s += MV(f"{p}hh", sombrero(f"{p}hx", p, 0, 0, 1.0, 1)) + RINGS_SVG(p, 540, 1200, 3, "#9fb4d8", "ring", 4)
    html, css = MELOPONGO(p)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + MOVE(f"{p}hh", 540, 540, 0, d, 760, 1180, 2.0, 3.0, "power2.in") + RINGS_JS(p, 540, 1200, .2, 3, .4, 1.3, 5, .6)
    js += FT(f"#{p}-title", {"opacity": 0, "scale": .85}, {"opacity": 1, "scale": 1, "duration": .3, "ease": "back.out(2)"}, .05) + FT(f"#{p}-title", {"x": -3}, {"x": 3, "duration": .06, "ease": "none", "yoyo": True, "repeat": int(d / .06)}, .35)
    js += FT(f"#{p}a", {"x": -2}, {"x": 2, "duration": .08, "ease": "none", "yoyo": True, "repeat": int(d / .08)}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 37 · llega a su casa
def s37():
    p = "s37"; d = DUR[p]
    s = BG_PUEBLO(p, (860, 430, 100), 960, 53, lit=(), church=False, **AMB) + VEIL(op=.08)
    s += house(p, 540, 1330, 1.55, lit=True, wall="#5a4a50", roof="#3a2228", door="#2a1a12", glow=True, seed=5) + fog(p, [1340, 1500], .14, "#e8c8a0")
    s += MV(f"{p}a", person(f"{p}a", p, 0, 0, 1.0, "man", "back", "sad", True, shirt="#d8d2c0", pants="#3b3029", tint="amber"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + FOG(p, 60) + MOVE(f"{p}a", 300, 540, .1, d - .15, 1620, 1360, 1.3, .62, "sine.inOut") + STEP(f"{p}a", .1, d - .15, .8, 12, ("aL", "aR"), 6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 38 · sin una sola moneda
def s38():
    p = "s38"; d = DUR[p]
    pk = lambda sx: f'<path d="M{sx*40} -118 q{sx*30} 6 {sx*26} 52 q{sx*-18} 12 {sx*-36} -2 q{sx*4} -28 {sx*10} -50Z" fill="#f4f1e8"/><path d="M{sx*52} -112 q{sx*12} 20 {sx*6} 44" stroke="#c8c2b0" stroke-width="3" fill="none"/>'
    s = defs(p, "amber") + f'<rect width="1080" height="1920" fill="#1a0f0a"/><rect y="300" width="1080" height="1000" fill="#33201a"/>' + "".join(f'<rect x="{x}" y="300" width="5" height="1000" fill="#000" opacity=".2"/>' for x in range(0, 1080, 72))
    s += f'<rect y="1300" width="1080" height="620" fill="#24150d"/><circle cx="540" cy="900" r="620" fill="url(#{p}-lamp)" opacity=".5"/>'
    s += person(f"{p}a", p, 540, 1600, 1.7, "man", "front", "sad", True, shirt="#d8d2c0", pants="#3b3029", mustache=True, tint="amber", ext=pk(-1) + pk(1))
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -16) + IDLE(f"{p}a", d, 3, 1.2) + BLINK(f"{p}a", [.9, 1.6], 0, -2)
    js += FT(f"#{p}a-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 14, "duration": .5, "ease": "power2.out"}, .3) + FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -14, "duration": .5, "ease": "power2.out"}, .3)
    js += FT(f"#{p}a-body", {"y": 0}, {"y": 6, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · el pelo completamente blanco
def s39():
    p = "s39"; d = DUR[p]
    s = defs(p, "amber") + f'<rect width="1080" height="1920" fill="#120a0a"/><circle cx="540" cy="700" r="640" fill="url(#{p}-lamp)" opacity=".6"/>'
    s += person(f"{p}a", p, 540, 1380, 2.6, "man", "front", "scared", False, shirt="#d8d2c0", pants="#3b3029", mustache=True, tint="amber")
    s += f'<circle id="{p}-fl" cx="540" cy="540" r="260" fill="#ffffff" opacity="0" filter="url(#{p}-blur)"/>'
    t0, t1 = lw(p, 20, 13), lw(p, 20, 15)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 24) + TO(f"#{p}a-hairf", {"fill": "#f4f4f4", "duration": t1 - t0, "ease": "power1.inOut"}, t0)
    js += FT(f"#{p}-fl", {"opacity": 0}, {"opacity": .55, "duration": .35, "ease": "power2.out", "yoyo": True, "repeat": 1}, t1 - .2)
    js += FT(f"#{p}a", {"x": -3}, {"x": 3, "duration": .07, "ease": "none", "yoyo": True, "repeat": int(d / .07)}, 0) + BLINK(f"{p}a", [1.2, 2.8], 0, -2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 40 · la sombra que sube detrás de ti (vuelve el azul)
def s40():
    p = "s40"; d = DUR[p]
    s, pr = STREET(p, seed=6, lit=((2, -1),))
    s += f'<g id="{p}-hw">' + sombrero(f"{p}h", p, 540, 2250, 3.4, 1) + '</g>' + RINGS_SVG(p, 540, 880, 3, "#cfe0ff", "ring", 3)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + FOG(p, 120) + RINGS_JS(p, 540, 880, lw(p, 21, 3), 3, .8, 2.4, 5, .5)
    js += FT(f"#{p}-hw", {"y": 0}, {"y": -470, "duration": d, "ease": "power1.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · ¿LE CONTESTARÍAS? (eclipse)
def s41():
    p = "s41"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 41, 100, 800) + moon(p, 540, 1000, 210, 2.6)
    s += f'<g id="{p}-ec"><ellipse cx="0" cy="0" rx="250" ry="250" fill="#010207"/><ellipse cx="0" cy="0" rx="250" ry="250" fill="none" stroke="{SB_RIM}" stroke-width="5" opacity=".6"/></g>'
    html = f'<div id="{p}-t"><span>¿LE</span><span class="b">CONTESTARÍAS?</span></div>'
    css = TITLE_CSS(f"#{p}-t", 280, 112) + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#ffcf6e; }}'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FT(f"#{p}-ec", {"x": 940, "y": 1140, "svgOrigin": "0 0"}, {"x": 540, "y": 1000, "duration": d - .3, "ease": "power2.inOut"}, 0)
    js += FT(f"#{p}-t", {"opacity": 0, "scale": .9}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "back.out(1.6)"}, lw(p, 21, 11) - .35)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 42 · tarjeta final de marca
def s42():
    p = "s42"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 42, 90, 1000) + hills(p, 1500, "#070b18", 5, 60) + f'<rect y="1500" width="1080" height="420" fill="#04060d"/>' + fog(p, [1500, 1680], .2)
    s += BADGE(p, 540, 654, .36)
    html = (f'<div id="{p}-top"><span>¿LE CONTESTARÍAS?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Colombia</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 310, 84, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name .t {{ font-size:38px; font-weight:400; letter-spacing:.24em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FOG(p)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .6) + TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, d - 2.0)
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

