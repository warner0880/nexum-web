#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'La Madremonte' (9:16, episodio 5: ~98 s, con minihistoria).  Uso: python3 tools/build.py [--audio] [--force]"""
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
def AFT(l, off): return round(1 + off / D[l], 4)                 # fracción de la línea l que cae 'off' s después de que termina
SCENE_DEF = [("s01",0,0),("s02",0,W(0,8)),("s03",1,0),("s04",1,W(1,10)),("s05",2,0),("s06",2,W(2,6)),("s07",3,0),("s08",3,W(3,6)),
             ("s09",4,0),("s10",4,W(4,5)),("s11",5,0),("s12",5,W(5,7)),("s13",5,W(5,13)),("s14",6,0),("s15",6,W(6,5)),("s16",7,0),
             ("s17",8,0),("s18",8,W(8,2)),("s19",9,0),("s20",9,W(9,4)),("s21",9,W(9,11)),("s22",10,0),("s23",10,W(10,5)),
             ("s24",11,0),("s25",11,W(11,8)),("s26",12,0),("s27",13,0),("s28",13,AFT(13,.25)),
             ("s29",14,0),("s30",14,W(14,7)),("s31",15,0),("s32",15,W(15,3)),("s33",15,W(15,5)),("s34",16,0),("s35",16,W(16,8)),
             ("s36",17,0),("s37",17,W(17,7)),("s38",18,0),("s39",18,W(18,8)),("s40",19,0),("s41",19,W(19,9)),("s42",20,0)]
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


# =========================================================== ESCENAS · LA MADREMONTE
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

def SPARKS(p, pts, t0, t1, per=.22, n=4, spread=110, up=130, cls="sp", col="#fff3b8", col2="#ffb347"):
    """chispas en cada golpe de casco/cadena. pts = puntos (x,y) de impacto que se van alternando. Devuelve (svg, js)."""
    svg, js = "", ""; r = R(11); k = 0; t = t0; b = 0
    while t < t1 - .08:
        px, py = pts[b % len(pts)]
        for j in range(n):
            dx = r.uniform(-spread, spread); dy = r.uniform(.25, 1.0) * up
            nid = f"{p}-{cls}{k}"
            svg += f'<g id="{nid}" opacity="0"><circle r="{r.uniform(4.2, 8):.1f}" fill="{col}"/><circle r="17" fill="{col2}" opacity=".4"/></g>'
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

# ---------------------------------------------------------------- helpers propios de La Madremonte
BOS = dict(pal="bosque")
AMB = dict(pal="amber")

def BG_BOSQUE(p, seed=3, horizon=1280, moon_xy=None, dens=1.0, vines=True, frame=True, stars_n=70, mist=(1180, 1340), pal="bosque", nvines=11):
    """bosque nublado en 3 capas (.fz0 lejos, .fz1 medio, .fz2 troncos del borde) con bejucos (.vine), copas y niebla"""
    s = bosque(p, seed, pal, horizon, moon_xy, stars_n, True, dens) + fog(p, list(mist), .2, "#9fd0b0")
    if vines: s += bejucos(p, [40 + k * (1000 // nvines) + (k * 37) % 40 for k in range(nvines)], -20, seed + 5, (220, 520))
    if frame:
        s += canopy(p, "l", seed + 7, col="#02070a", rim="#2d6a3a") + canopy(p, "r", seed + 8, col="#02070a", rim="#2d6a3a", reach=360, drop=270)
        DECOR[p] = {"bats": 0, "owl": False, "shoot": None, "wisp": False}
    return s

def VINES(p, d=None, deg=3.2, per=2.8, sel=None):
    """los bejucos se mecen (cada uno desde su extremo de arriba)"""
    d = d or DUR[p]
    return FT(sel or f".{p}-vine", {"rotation": -deg, "transformOrigin": "50% 0%"}, {"rotation": deg, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "stagger": .21}, 0)

def VINES_STOP(p, t_stop, sel=None, deg=6, stag=.07):
    """los bejucos se mecen cada vez menos y quedan quietos en t_stop (viento que se detiene)"""
    kf = [{"rotation": deg, "duration": .34, "ease": "sine.inOut"}, {"rotation": -deg * .8, "duration": .34, "ease": "sine.inOut"}, {"rotation": deg * .45, "duration": .3, "ease": "sine.inOut"},
          {"rotation": -deg * .2, "duration": .3, "ease": "sine.inOut"}, {"rotation": 0, "duration": .3, "ease": "sine.out"}]
    return TO(sel or f".{p}-vine", {"keyframes": kf, "transformOrigin": "50% 0%", "stagger": stag}, round(max(0, t_stop - 1.5), 3))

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

def GROW(sel, t0, dur=.5, sc=(.4, 1), dy=0):
    """aparece creciendo (musgo, hojas)"""
    return FT(sel, {"opacity": 0, "scale": sc[0], "y": dy, "transformOrigin": "50% 100%"}, {"opacity": 1, "scale": sc[1], "y": 0, "duration": dur, "ease": "back.out(1.7)", "immediateRender": False}, round(t0, 3))

def EYES_ON(i, t0, blink=(), dur=.45):
    """los ojos de la Madremonte se encienden (y parpadean en los tiempos de 'blink')"""
    js = FT(f"#{i}", {"opacity": 0}, {"opacity": 1, "duration": dur, "ease": "power1.out"}, round(t0, 3))
    for tb in blink: js += FT(f"#{i}", {"scaleY": 1, "svgOrigin": "0 0"}, {"scaleY": .06, "duration": .08, "ease": "none", "yoyo": True, "repeat": 1, "immediateRender": False}, round(tb, 3))
    return js

def PULSE(sel, d, lo=.8, per=.9): return FT(sel, {"opacity": lo}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)

def WORDS_POP(p, l, ks, y=0, dy=26):
    """revela palabra a palabra los <i id=p-wK> de un título (K = k-ésima), al tiempo de las palabras ks de la línea l"""
    js = ""
    for q, k in enumerate(ks): js += FT(f"#{p}-w{q}", {"opacity": 0, "y": dy, "scale": 1.18}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.8)", "immediateRender": False}, lw(p, l, k))
    return js

def CHOP(i, t0, n, per=.9, a0=-30, a1=44, ox="-20 -120"):
    """hachazos: balancea el grupo #{i} (el hacha) n veces"""
    js = ""
    for k in range(n):
        t = t0 + k * per
        js += FT(f"#{i}", {"rotation": a0, "svgOrigin": ox}, {"rotation": a1, "duration": per * .22, "ease": "power3.in", "immediateRender": False}, round(t, 3)) + TO(f"#{i}", {"rotation": a0, "duration": per * .5, "ease": "sine.out"}, round(t + per * .3, 3))
    return js

# ==== ESCENAS ====

def SUELO(p, y0=1330, seed=3, trail=True, ferns=3, col="#061a0f", rim="#2d6a3a", trunks=()):
    """suelo del bosque con borde ondulado, sendero en fuga, hojarasca y helechos en 3 filas (clase .{p}-fern se mece). Rellena la mitad baja que antes quedaba vacía"""
    r = R(seed); top = y0
    d = f"M-20 {top + 30} " + "".join(f"Q{x + 70:.0f} {top - r.uniform(10, 50):.0f} {x + 140:.0f} {top + r.uniform(0, 36):.0f} " for x in range(-20, 1100, 140)) + f"L1100 1940 L-20 1940Z"
    o = f'<path d="{d}" fill="{col}"/><path d="{d.split(" L1100")[0]}" stroke="{rim}" stroke-width="4" fill="none" opacity=".4"/>'
    o += f'<rect x="0" y="{top + 40}" width="1080" height="{1940 - top}" fill="#020a06" opacity=".35"/>'
    if trail: o += f'<path d="M500 {top + 20} L580 {top + 20} L860 1940 L220 1940Z" fill="#0d2318" opacity=".85"/><path d="M500 {top + 20} L220 1940 M580 {top + 20} L860 1940" stroke="#1f4a30" stroke-width="3" opacity=".5"/>'
    for k in range(26):
        x = r.uniform(0, 1080); y = r.uniform(top + 60, 1880); o += hoja(x, y, r.uniform(18, 40), r.uniform(-90, 90), "#17402a" if k % 2 else "#0f2e1d")
    for q in range(ferns):
        yy = top + 120 + q * 190
        o += helechos(p, yy, seed + q * 7, 9 + q * 2, "#05140c" if q else "#07200f", rim, 0, 1080, 90 + q * 50, 170 + q * 90)
    for (tx, tw) in trunks: o += tronco(tx, top - 900, 1960, tw, "#040d08", "#3f7a48", seed + int(tx), True, mc=("#1a4a2a", "#2a6a3a"), mdens=.7)
    return o

def DEER(i, d, ph=0.0):
    return (FT(f"#{i}-head", {"rotation": -7, "svgOrigin": "0 0"}, {"rotation": 9, "duration": 2.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 2.1))}, ph)
            + FT(f"#{i}-tail", {"rotation": -10, "svgOrigin": "0 0"}, {"rotation": 14, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .6))}, ph))

def TITLE2(p, a, b, top, size=150, ca="#f6f1de", cb="#ffcf6e"):
    html = f'<div id="{p}-t"><span>{a}</span><span class="b">{b}</span></div>'
    css = TITLE_CSS(f"#{p}-t", top, size, ca) + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:{cb}; }}'
    return html, css

# ---------------------------------------------------------------- 1 · gancho: el bosque que se calla
def s01():
    p = "s01"; d = DUR[p]
    s = BG_BOSQUE(p, 3, 1300, (830, 470, 90), 1.0)
    s += mm_eyes(p, f"{p}e1", 300, 800, 1.15, 34) + mm_eyes(p, f"{p}e2", 780, 720, .8, 30) + birds(p, 7, 5, 640, 1.1, "#0a1a12") + SUELO(p, 1330, 4, True, 3, trunks=((40, 190), (1040, 210)))
    html, css = TITLE2(p, "SAL DEL", "MONTE", 292)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + PAR(p, "fz1", 0, -40) + PAR(p, "fz2", 0, -70) + VINES(p, d, 2.2, 2.4)
    js += FLOCK(p, lw(p, 0, 5), 2.4, 7, "flock", -420, 1500, 50) + EYES_ON(f"{p}e1", .2, [1.4]) + EYES_ON(f"{p}e2", 1.0)
    js += FT(f"#{p}-t", {"opacity": 0, "scale": .9, "y": 16}, {"opacity": 1, "scale": 1, "y": 0, "duration": .5, "ease": "back.out(1.6)"}, .15)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · truena sin nubes
def s02():
    p = "s02"; d = DUR[p]
    s = defs(p, "tormenta") + sky(p, "tormenta") + stars(p, 8, 150, 900) + wisps(p, 3, [380, 620], "#7d93cf", .08) + hills(p, 1240, "#020805", 5, 70) + palma_cera(p, 130, 1330, 1.0, "#020805", "#2d6a3a", h=900) + palma_cera(p, 960, 1330, .8, "#020805", "#2d6a3a", h=760)
    s += copas(p, 1300, 4, "#020805", "#2d6a3a", 14, 90, 190) + SUELO(p, 1330, 6, True, 3, "#04150c") + person(f"{p}a", p, 560, 1640, .85, "man", "back", "scared", True, shirt="#a89a74", pants="#3a322c", tint="night")
    ry, jr = RAYOS(p, [(lw(p, 0, 9), 700, -20, 600, 1250, 3), (lw(p, 0, 12) - .1, 330, -20, 400, 1240, 8)], "#cfe6ff", .5)
    html, css = TITLE2(p, "SAL DEL", "MONTE", 292)
    js = CAM(p, 1.04, 1.12, 0, 0, 0, -16) + jr + SHAKE(p, lw(p, 0, 9), 10, 6, .045)
    return wrap(p, s + ry, js, html, css)

# ---------------------------------------------------------------- 3 · montañas de Antioquia, Caldas y el Valle
def s03():
    p = "s03"; d = DUR[p]
    s = defs(p, "bosque") + sky(p, "bosque") + stars(p, 12, 110, 800) + moon(p, 810, 520, 100) + wisps(p, 4, [330, 520, 700], "#7ab08a", .13)
    s += f'<g class="{p}-far">' + mountains(p, 1050, [("#12382a", 330, "#4a9566"), ("#164532", 250, "#5fae7a")]) + '</g>' + hills(p, 1140, "#06160e", 5, 70)
    s += copas(p, 1360, 6, "#030a06", "#2d6a3a", 12, 100, 190) + fog(p, [1100, 1300], .22, "#9fd0b0") + SUELO(p, 1420, 9, False, 2, trunks=((60, 170),)) + palma_cera(p, 960, 1500, 1.1, "#020805", "#2d6a3a", h=1000) + fireflies(p, 10, 5, 1380, 1800)
    html = f'<div id="{p}-lab"><span id="{p}-l0">ANTIOQUIA</span><span id="{p}-l1">CALDAS</span><span id="{p}-l2">VALLE</span></div>'
    css = TITLE_CSS(f"#{p}-lab", 300, 104, "#ffcf6e") + f' #{p}-lab {{ line-height:1.2; }}'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + FOG(p, 120) + PAR(p, "far", -26, 26)
    for k, w in enumerate((4, 5, 8)): js += FT(f"#{p}-l{k}", {"opacity": 0, "y": 22}, {"opacity": 1, "y": 0, "duration": .4, "ease": "power2.out"}, round(lw(p, 1, w) - .05, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · LA MADREMONTE (silueta gigante tras la cordillera)
def s04():
    p = "s04"; d = DUR[p]
    s = defs(p, "bosque") + sky(p, "bosque") + stars(p, 13, 110, 800) + moon(p, 540, 560, 150, 2.4)
    s += MV(f"{p}m", madremonte(f"{p}m", p, 0, 0, 1.0, 1, "sil", True, 6, 9))
    s += f'<g class="{p}-far">' + mountains(p, 1330, [("#071a10", 300, "#2f6a46"), ("#05120b", 230, "#3d8058")]) + '</g>' + copas(p, 1480, 7, "#020805", "#2d6a3a", 12, 100, 190) + fog(p, [1280, 1430], .25, "#9fd0b0") + SUELO(p, 1560, 12, False, 2)
    html = f'<div id="{p}-t"><span>LA MADREMONTE</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 124, "#f6f1de")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FOG(p, 100) + MOVE(f"{p}m", 540, 540, 0, d, 1740, 1560, .8, .86, "power1.out") + EYES_ON(f"{p}m-eyes", lw(p, 1, 12) - .1, [], .5)
    js += FT(f"#{p}-t", {"opacity": 0, "scale": .9, "y": 16}, {"opacity": 1, "scale": 1, "y": 0, "duration": .55, "ease": "back.out(1.5)"}, round(lw(p, 1, 12) - .15, 3)) + VINES(p, d, 3, 2.6, f".{p}-{p}mv")
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · una mujer gigante (tilt de los pies a la cabeza)
def s05():
    p = "s05"; d = DUR[p]
    s = BG_BOSQUE(p, 5, 1290, (860, 420, 80), .8)
    s += madremonte(f"{p}m", p, 540, 1720, 1.6, 1, "bosque", True, 8, 7) + person(f"{p}a", p, 250, 1790, .62, "man", "back", "calm", True, shirt="#8a7a5a", pants="#2d2622", tint="bosque")
    js = CAM(p, 1.35, 1.28, 0, 0, -230, 330, "power2.inOut") + VINES(p, d, 3, 2.8, f".{p}-{p}mv") + EYES_ON(f"{p}m-eyes", lw(p, 2, 5), [lw(p, 2, 5) + 1.2], .5) + STEP(f"{p}a", 0, .01, .6, 0, ("aL",), 0)
    js += FT(f"#{p}m-aL", {"rotation": 8, "svgOrigin": "0 0"}, {"rotation": 22, "duration": d, "ease": "sine.inOut"}, 0) + FT(f"#{p}m-aR", {"rotation": -8, "svgOrigin": "0 0"}, {"rotation": -22, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 6 · cubierta de musgo, hojas y raíces
def s06():
    p = "s06"; d = DUR[p]; r = R(6)
    s = defs(p, "bosque") + f'<rect width="1080" height="1920" fill="#020906"/>' + fog(p, [500, 1400], .25, "#9fd0b0")
    s += f'<path d="M-160 1700 C100 1300 380 820 760 380 L1180 760 C900 1100 600 1560 360 1960Z" fill="#0f2f1d"/><path d="M-160 1700 C100 1300 380 820 760 380" stroke="{MM_RIM}" stroke-width="8" fill="none" opacity=".7"/>'
    pts = [(200 + 600 * (i / 9) + r.uniform(-90, 90), 1550 - 1050 * (i / 9) + r.uniform(-60, 60)) for i in range(10)]
    s += "".join(f'<g id="{p}-mg{k}">{clump(x, y, r.uniform(55, 95), MM_MOSS, MM_MOSS2, k)}</g>' for k, (x, y) in enumerate(pts))
    for k in range(12):
        x, y = pts[k % 10][0] + r.uniform(-150, 150), pts[k % 10][1] + r.uniform(-120, 120)
        s += f'<g id="{p}-lf{k}">{hoja(x, y, r.uniform(110, 190), r.uniform(-90, 90), MM_MOSS2 if k % 2 else MM_MOSS)}</g>'
    for k in range(6):
        x, y = pts[(k * 2) % 10]; sg = -1 if k % 2 else 1
        s += f'<path id="{p}-rt{k}" d="M{x:.0f} {y:.0f} C{x + sg*120:.0f} {y - 60:.0f} {x + sg*40:.0f} {y + 140:.0f} {x + sg*190:.0f} {y + 230:.0f}" stroke="{MM_BARK}" stroke-width="{r.uniform(14, 24):.0f}" fill="none" stroke-linecap="round" stroke-dasharray="900" stroke-dashoffset="900"/>'
    js = CAM(p, 1.0, 1.12, 0, -20, 0, 30)
    for k in range(10): js += GROW(f"#{p}-mg{k}", lw(p, 2, 8) - .25 + k * .07, .5, (.3, 1))
    for k in range(12): js += FT(f"#{p}-lf{k}", {"opacity": 0, "rotation": -30, "scale": .5, "transformOrigin": "50% 100%"}, {"opacity": 1, "rotation": 0, "scale": 1, "duration": .45, "ease": "back.out(1.6)", "immediateRender": False}, round(lw(p, 2, 9) - .05 + k * .05, 3))
    for k in range(6): js += FT(f"#{p}-rt{k}", {"strokeDashoffset": 900}, {"strokeDashoffset": 0, "duration": .9, "ease": "power2.out", "immediateRender": False}, round(lw(p, 2, 11) - .1 + k * .1, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · su cabello son bejucos
def s07():
    p = "s07"; d = DUR[p]
    s = BG_BOSQUE(p, 7, 1290, None, .6, False) + f'<rect width="1080" height="1920" fill="#000" opacity=".35"/>'
    s += madremonte(f"{p}m", p, 540, 3050, 2.6, 1, None, True, 6, 11)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 40) + VINES(p, d, 5, 2.4, f".{p}-{p}mv") + EYES_ON(f"{p}m-eyes", .2, [1.4], .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · sus ojos brillan entre las ramas
def s08():
    p = "s08"; d = DUR[p]
    s = BG_BOSQUE(p, 8, 1300, None, 1.2, True, True, 55) + f'<rect width="1080" height="1920" fill="#010402" opacity=".55"/>'
    s += mm_eyes(p, f"{p}e1", 540, 740, 2.4, 34) + mm_eyes(p, f"{p}e2", 220, 560, 1.0, 30) + mm_eyes(p, f"{p}e3", 880, 1090, 1.3, 30) + ramas_fg(p, 3)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + PAR(p, "fz1", 0, -50) + PAR(p, "fz2", 0, -90) + SWAY(f".{p}-ramas", 1.3, d, "540 960") + VINES(p, d, 2.5, 2.2)
    js += EYES_ON(f"{p}e1", lw(p, 3, 6) - .1, [lw(p, 3, 6) + 1.1]) + EYES_ON(f"{p}e2", lw(p, 3, 7) + .1) + EYES_ON(f"{p}e3", lw(p, 3, 9) - .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · la dueña del monte (los animales la rodean)
def s09():
    p = "s09"; d = DUR[p]
    s = BG_BOSQUE(p, 9, 1330, (200, 480, 80), .7, True, True, 60, (1230, 1400))
    s += madremonte(f"{p}m", p, 540, 1400, 1.15, 1, "bosque", True, 10, 7) + owl(p, 850, 520, 1.1, "#030a06", "#4a8a5a")
    s += venado(f"{p}d1", p, 230, 1580, 1.0, 1, None, "#5a4630", "#b09468") + venado(f"{p}d2", p, 850, 1640, .8, -1, None, "#5a4630", "#b09468") + fireflies(p, 14, 6, 1100, 1750)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + VINES(p, d, 3, 2.8, f".{p}-{p}mv") + DEER(f"{p}d1", d) + DEER(f"{p}d2", d, .5) + OWL(p, d) + EYES_ON(f"{p}m-eyes", .1, [1.0], .4)
    js += FT(f"#{p}m-aL", {"rotation": 8, "svgOrigin": "0 0"}, {"rotation": 30, "duration": d, "ease": "sine.out"}, 0) + FT(f"#{p}m-aR", {"rotation": -8, "svgOrigin": "0 0"}, {"rotation": -30, "duration": d, "ease": "sine.out"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · no perdona a quien lo daña (rostro)
def s10():
    p = "s10"; d = DUR[p]
    s = BG_BOSQUE(p, 10, 1300, None, .9, False) + f'<rect width="1080" height="1920" fill="#000" opacity=".5"/>'
    s += mm_face(f"{p}f", p, 540, 760, 1.4, 1, None, 3, True) + f'<rect id="{p}-red" width="1080" height="1920" fill="#ff5a20" opacity="0"/>'
    js = CAM(p, 1.0, 1.18, 0, 0, 0, -20) + VINES(p, d, 3, 2.2, f".{p}-{p}fv") + PULSE(f"#{p}f-eyes", d, .75, .5)
    js += FT(f"#{p}f-eyes", {"scale": 1, "svgOrigin": "0 0"}, {"scale": 1.16, "duration": .35, "ease": "power2.out", "yoyo": True, "repeat": 1, "immediateRender": False}, round(lw(p, 4, 7), 3)) + TO(f"#{p}-red", {"opacity": .2, "duration": .6, "ease": "power1.in"}, round(lw(p, 4, 9), 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- helpers del bloque 2
def AXE_HOLD(i):
    return (f'<g transform="translate(-44,-212)"><g id="{i}-axe"><g transform="translate(0,118) rotate(-20)">'
            '<rect x="-5" y="-96" width="10" height="130" rx="4" fill="#6a4a2a"/><path d="M-6 -96 Q-46 -108 -52 -66 Q-30 -60 -6 -72Z" fill="#aab6c4"/></g></g></g>')

def RIFLE_HOLD(): return escopeta(44, -188, .8, 0)

def ARMS(i, aL, aR): return SET(f"#{i}-aL", {"rotation": aL, "svgOrigin": "0 0"}, 0) + SET(f"#{i}-aR", {"rotation": aR, "svgOrigin": "0 0"}, 0)

def DARK(op=.4, col="#000"): return f'<rect width="1080" height="1920" fill="{col}" opacity="{op}"/>'

def LEAVES(p, n, seed, y0, y1, cls="lf", sz=(34, 60)):
    r = R(seed); return "".join(f'<g class="{p}-{cls}" id="{p}-{cls}{k}">{hoja(r.uniform(60, 1020), r.uniform(y0, y1), r.uniform(*sz), r.uniform(-90, 90), MM_MOSS2 if k % 2 else "#4f8a3a")}</g>' for k in range(n))

# ---------------------------------------------------------------- 11 · el cazador que mata por gusto
def s11():
    p = "s11"; d = DUR[p]
    s = BG_BOSQUE(p, 11, 1250, None, .9, True, True, 50) + DARK(.28) + SUELO(p, 1380, 13, False, 2)
    s += venado(f"{p}d", p, 810, 1560, .95, -1, None, "#6a5236", "#c0a478") + mm_eyes(p, f"{p}e", 560, 560, 2.2, 34)
    s += person(f"{p}h", p, 250, 1560, 1.4, "man", "side", "calm", True, shirt="#7a6a48", pants="#3a2e26", mustache=True, tint="bosque", hold=RIFLE_HOLD())
    js = CAM(p, 1.0, 1.14, 0, -40, 0, -10) + PAR(p, "fz1", 0, -40) + VINES(p, d, 2.4, 2.4) + ARMS(f"{p}h", -80, -68) + DEER(f"{p}d", d)
    js += EYES_ON(f"{p}e", lw(p, 5, 4), [lw(p, 5, 4) + 1.3], .5) + FT(f"#{p}h-body", {"rotation": -1.2, "svgOrigin": "0 0"}, {"rotation": 1.2, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.6))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 12 · el que tala sin pedir permiso
def s12():
    p = "s12"; d = DUR[p]
    s = BG_BOSQUE(p, 12, 1250, None, .9, True, False, 50) + DARK(.3) + tronco(800, -140, 1580, 230, "#0a1c12", "#4a8a5a", 41, True, mc=("#1a4a2a", "#2a6a3a"), mdens=1.2) + SUELO(p, 1450, 14, False, 2)
    sp, jsp = SPARKS(p, [(660, 1190), (655, 1215)], lw(p, 5, 9) + .3, d, .9, 5, 120, 150, "sp", "#d8b27a", "#a8743a")
    s += person(f"{p}l", p, 400, 1580, 1.35, "man", "side", "angry", True, shirt="#c9d6b4", vest="#6a3a2a", mustache=True, tint="bosque", hold=AXE_HOLD(f"{p}l")) + sp
    s += mm_eyes(p, f"{p}e", 800, 330, 1.3, 30) + ramas_fg(p, 12)
    js = CAM(p, 1.0, 1.14, 0, -60, 0, -10) + VINES(p, d, 2.4, 2.4) + ARMS(f"{p}l", -62, -50) + CHOP(f"{p}l-axe", lw(p, 5, 9) + .25, 3, .9, -30, 44, "-20 -120") + jsp
    js += EYES_ON(f"{p}e", lw(p, 5, 10), [lw(p, 5, 12) + .6], .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · el que envenena el río
def s13():
    p = "s13"; d = DUR[p]
    s = BG_BOSQUE(p, 13, 1180, None, .8, True, False, 50) + DARK(.25)
    s += f'<path d="M-20 1360 Q300 1330 540 1350 T1100 1340 L1100 1500 L-20 1500Z" fill="#06160e"/><rect x="0" y="1440" width="1080" height="500" fill="#0a2a30"/><rect x="0" y="1440" width="1080" height="500" fill="#000" opacity=".25"/>'
    s += f'<g class="{p}-waves">' + "".join(f'<path d="M{-80 + k*210} {1500 + (k % 4) * 90} q60 -16 120 0 t120 0" stroke="#7fb8b0" stroke-width="4" fill="none" opacity=".4"/>' for k in range(10)) + '</g>'
    s += f'<g id="{p}-stain" opacity="0"><ellipse cx="640" cy="1560" rx="420" ry="120" fill="#7a8a2a" opacity=".55"/><ellipse cx="640" cy="1560" rx="300" ry="80" fill="#4a2a5a" opacity=".6"/><ellipse cx="640" cy="1560" rx="160" ry="44" fill="#1a0c22" opacity=".7"/></g>'
    s += f'<path id="{p}-pour" d="M582 1262 Q590 1400 626 1556" stroke="#6a8a2a" stroke-width="10" fill="none" stroke-linecap="round" opacity="0"/>'
    pb = f'<g id="{p}-bk" transform="translate(98,-152)">' + balde(0, 0, .9, 0) + '</g>'
    s += person(f"{p}m", p, 320, 1400, 1.2, "man", "side", "calm", True, shirt="#8a7a5a", pants="#3a2e26", tint="bosque", hold=pb)
    for k, (fx, fy, fs, fr) in enumerate(((820, 1620, 1.3, 172), (360, 1720, 1.1, 188), (930, 1780, 1.0, 176), (560, 1690, 1.15, 184))): s += f'<g id="{p}-fi{k}" opacity="0">' + pez_muerto(fx, fy, fs, fr) + '</g>'
    js = CAM(p, 1.0, 1.12, 0, -30, 0, -10) + VINES(p, d, 2.4, 2.4) + FT(f".{p}-waves", {"x": -30}, {"x": 30, "duration": d, "ease": "sine.inOut"}, 0) + ARMS(f"{p}m", -42, -60)
    tp = lw(p, 5, 16)
    js += FT(f"#{p}-bk", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 62, "duration": .6, "ease": "power2.inOut", "immediateRender": False}, round(tp - .3, 3))
    js += FT(f"#{p}-pour", {"opacity": 0, "strokeDasharray": 400, "strokeDashoffset": 400}, {"opacity": 1, "strokeDashoffset": 0, "duration": .45, "ease": "none", "immediateRender": False}, round(tp + .25, 3))
    js += FT(f"#{p}-stain", {"opacity": 0, "scale": .2, "svgOrigin": "640 1560"}, {"opacity": 1, "scale": 1.15, "duration": 2.2, "ease": "power2.out", "immediateRender": False}, round(tp + .6, 3))
    for k in range(4): js += FT(f"#{p}-fi{k}", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": .5, "ease": "power1.out", "immediateRender": False}, round(tp + 1.0 + k * .4, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 14 · primero el viento se detiene
def s14():
    p = "s14"; d = DUR[p]; ts = lw(p, 6, 4)
    s = BG_BOSQUE(p, 14, 1280, (840, 470, 80), 1.0, True, True, 60) + SUELO(p, 1400, 15, True, 2) + LEAVES(p, 12, 3, 420, 1300)
    s += person(f"{p}m", p, 540, 1640, .9, "man", "back", "calm", True, shirt="#a89a74", pants="#3a322c", tint="bosque")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + VINES_STOP(p, ts, f".{p}-vine", 7) + FT(f".{p}-fern", {"rotation": -3, "svgOrigin": "540 1500"}, {"rotation": 3, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + TO(f".{p}-fern", {"rotation": 0, "duration": .3}, round(ts, 3))
    for k in range(12): js += FT(f"#{p}-lf{k}", {"x": -240 - k * 30, "y": 0, "rotation": -80, "svgOrigin": "0 0"}, {"x": 280 + (k % 4) * 60, "y": 80 + (k % 5) * 30, "rotation": 120, "duration": max(.6, ts + .2), "ease": "power3.out"}, 0)
    js += FT(f"#{p}m-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 4, "duration": 1.5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.5))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · un trueno sin nubes
def s15():
    p = "s15"; d = DUR[p]
    s = defs(p, "tormenta") + sky(p, "tormenta") + stars(p, 15, 170, 1000) + moon(p, 250, 420, 80) + hills(p, 1250, "#020805", 7, 70) + palma_cera(p, 90, 1360, 1.2, "#020805", "#2d6a3a", h=980) + palma_cera(p, 990, 1340, .9, "#020805", "#2d6a3a", h=820)
    s += copas(p, 1320, 8, "#020805", "#2d6a3a", 14, 90, 190) + SUELO(p, 1380, 16, False, 2, "#04150c") + person(f"{p}m", p, 540, 1660, 1.0, "man", "front", "scared", True, shirt="#a89a74", pants="#3a322c", tint="night")
    ry, jr = RAYOS(p, [(lw(p, 6, 7) - .05, 800, -20, 700, 1260, 5), (lw(p, 6, 8) + .5, 260, -20, 340, 1260, 12)], "#cfe6ff", .6)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -12) + jr + SHAKE(p, lw(p, 6, 7), 14, 8, .045) + FT(f"#{p}m-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -8, "duration": .4, "ease": "power2.out", "immediateRender": False}, round(lw(p, 6, 7) - .1, 3))
    return wrap(p, s + ry, js)

# ---------------------------------------------------------------- 16 · los árboles se cierran, los caminos desaparecen
def s16():
    p = "s16"; d = DUR[p]; t0 = lw(p, 7, 0) + .6; t1 = lw(p, 7, 3)
    s = BG_BOSQUE(p, 16, 1260, None, 1.0, True, False, 40) + SUELO(p, 1380, 17, True, 2)
    s += f'<rect id="{p}-sealed" x="0" y="1300" width="1080" height="700" fill="#03100a" opacity="0"/>'
    for k, (x, w) in enumerate(((-130, 210), (-20, 190), (1210, 210), (1100, 190))): s += f'<g id="{p}-cl{k}">' + tronco(x, -120, 1960, w, "#030c07", "#3f7a48", 50 + k, True, mc=("#1a4a2a", "#2a6a3a"), mdens=.8) + '</g>'
    s += person(f"{p}m", p, 540, 1620, .85, "man", "front", "scared", True, shirt="#a89a74", pants="#3a322c", tint="bosque")
    s += mm_eyes(p, f"{p}e", 540, 420, 1.2, 30)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + VINES(p, d, 2.8, 2.2)
    for k in range(4): js += FT(f"#{p}-cl{k}", {"x": 0}, {"x": (360 if k < 2 else -360) - (k % 2) * 80, "duration": max(.6, t1 - t0), "ease": "power2.inOut", "immediateRender": False}, round(t0 + (k % 2) * .25, 3))
    js += FT(f"#{p}-sealed", {"opacity": 0}, {"opacity": .85, "duration": 1.4, "ease": "power1.in", "immediateRender": False}, round(t0, 3)) + EYES_ON(f"{p}e", t1, [], .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · caminas, caminas…
def s17():
    p = "s17"; d = DUR[p]
    s = BG_BOSQUE(p, 17, 1270, (800, 480, 80), 1.1, True, True, 50) + SUELO(p, 1390, 18, True, 3)
    s += person(f"{p}m", p, 360, 1640, 1.15, "man", "side", "calm", True, shirt="#a89a74", pants="#3a322c", tint="bosque")
    for k, x in enumerate((1200, 1560, 1980)): s += f'<g class="{p}-run">' + tronco(x, -140, 1560, 150 + 30 * k, "#05120a", "#3f7a48", 60 + k, True, mc=("#1a4a2a", "#2a6a3a"), mdens=.7) + '</g>'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -8) + PAR(p, "fz0", 0, -180) + PAR(p, "fz1", 0, -420) + PAR(p, "fz2", 0, -820) + PAR(p, "run", 0, -1800) + PAR(p, "fern", 0, -700) + STEP(f"{p}m", 0, d, .6, 26, ("aL", "aR"), 8) + VINES(p, d, 2.2, 2.4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · … y siempre vuelves al mismo árbol
def s18():
    p = "s18"; d = DUR[p]
    s = BG_BOSQUE(p, 18, 1270, None, .8, True, False, 40) + DARK(.12) + SUELO(p, 1400, 19, False, 2) + arbol_marca(p, 560, 1760, .9)
    s += person(f"{p}m", p, 250, 1710, .75, "man", "back", "scared", True, shirt="#a89a74", pants="#3a322c", tint="bosque")
    js = CAM(p, 1.0, 1.22, 0, 0, 0, 60, "power1.in") + VINES(p, d, 2.2, 2.4) + SWAY(f"#{p}-cinta", 4, 1.1, "0 -380") + FT(f"#{p}m-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 10, "duration": .6, "ease": "power2.out", "immediateRender": False}, round(lw(p, 8, 5), 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · hasta que la ves (los ojos arriba)
def s19():
    p = "s19"; d = DUR[p]
    s = BG_BOSQUE(p, 19, 1270, None, 1.0, True, True, 40) + DARK(.5) + SUELO(p, 1420, 20, False, 2)
    s += mm_eyes(p, f"{p}e", 540, 430, 2.8, 36) + person(f"{p}m", p, 540, 1700, .85, "man", "back", "scared", True, shirt="#a89a74", pants="#3a322c", tint="bosque")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + VINES(p, d, 2.4, 2.4) + EYES_ON(f"{p}e", lw(p, 9, 3) - .15, [lw(p, 9, 3) + 1.2], .55) + FT(f"#{p}m-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -6, "duration": .8, "ease": "power2.out", "immediateRender": False}, round(lw(p, 9, 2), 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 20 · una sombra inmensa de musgo y hojas
def s20():
    p = "s20"; d = DUR[p]
    s = BG_BOSQUE(p, 20, 1280, (200, 430, 80), .9, True, False, 50)
    s += MV(f"{p}m", madremonte(f"{p}m", p, 0, 0, 1.0, 1, "bosque", True, 8, 7)) + SUELO(p, 1500, 21, False, 2)
    for k, x in enumerate((60, 330, 780, 1030)): s += tronco(x, -140, 1980, 120 + 25 * (k % 2), "#030c07", "#3f7a48", 70 + k, True, mc=("#1a4a2a", "#2a6a3a"), mdens=.7)
    s += person(f"{p}a", p, 540, 1780, .6, "man", "back", "scared", True, shirt="#a89a74", pants="#3a322c", tint="bosque")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + MOVE(f"{p}m", 540, 540, 0, d, 1960, 1560, 1.0, 1.1, "power2.out") + VINES(p, d, 3, 2.6, f".{p}-{p}mv") + EYES_ON(f"{p}m-eyes", lw(p, 9, 5), [], .5) + VINES(p, d, 2.2, 2.4)
    js += FT(f"#{p}m-aL", {"rotation": 4, "svgOrigin": "0 0"}, {"rotation": 24, "duration": d, "ease": "sine.out"}, 0) + FT(f"#{p}m-aR", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": -24, "duration": d, "ease": "sine.out"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · que te mira desde lo alto (rostro en contrapicado)
def s21():
    p = "s21"; d = DUR[p]
    s = BG_BOSQUE(p, 21, 1300, None, .8, False, False, 50) + DARK(.55)
    s += mm_face(f"{p}f", p, 540, 360, 1.5, 1, None, 5, False) + person(f"{p}m", p, 540, 1760, .7, "man", "back", "scared", True, shirt="#a89a74", pants="#3a322c", tint="bosque")
    js = CAM(p, 1.0, 1.2, 0, 0, 0, 120, "power1.inOut") + VINES(p, d, 3, 2.2, f".{p}-{p}fv") + PULSE(f"#{p}f-eyes", d, .8, .6) + FT(f"#{p}f-eyes", {"scale": .9, "svgOrigin": "0 0"}, {"scale": 1, "duration": .6, "ease": "power2.out"}, .15)
    js += FT(f"#{p}m-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -12, "duration": .9, "ease": "power2.out"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- helpers del bloque 3
def BG_ALBA(p, seed=3, sun=(790, 700, 120)):
    """valle al amanecer (luz tibia, cafetales, niebla): fondo de la aparición en otro valle"""
    s = defs(p, "dawn") + sky(p, "dawn") + wisps(p, seed, [300, 520, 700], "#fbe6c4", .28)
    s += f'<circle cx="{sun[0]}" cy="{sun[1]}" r="{sun[2] * 2.6}" fill="#ffe2a8" opacity=".18"/><circle cx="{sun[0]}" cy="{sun[1]}" r="{sun[2] * 1.6}" fill="#ffe6b4" opacity=".28"/><circle cx="{sun[0]}" cy="{sun[1]}" r="{sun[2]}" fill="#fff0cc"/>'
    s += f'<g class="{p}-far">' + mountains(p, 1010, [("#6a8a94", 320, "#b8d0d0"), ("#4a7a64", 240, "#9cc8a8")]) + '</g>' + terraces(p, 1040, 1420, "#3f7a46", "#7ab870", 6, seed) + fog(p, [1000, 1250], .32, "#f6d9b0")
    return s

# ---------------------------------------------------------------- 22 · el trueno parece hablar (relámpagos que revelan a la gigante)
def s22():
    p = "s22"; d = DUR[p]
    s = BG_BOSQUE(p, 22, 1300, (200, 430, 70), .9, True, True, 50)
    s += MV(f"{p}m", madremonte(f"{p}m", p, 0, 0, 1.0, 1, "bosque", True, 8, 7)) + SUELO(p, 1520, 23, False, 2) + f'<rect id="{p}-dk" width="1080" height="1920" fill="#000" opacity=".9"/>'
    t1, t2, t3 = lw(p, 10, 2) - .1, lw(p, 10, 3) + .55, lw(p, 10, 4) + .5
    ry, jr = RAYOS(p, [(t1, 780, -20, 640, 1180, 4), (t2, 260, -20, 360, 1180, 9), (t3, 560, -20, 520, 1200, 14)], "#cfe6ff", .55)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -14) + MOVE(f"{p}m", 540, 540, 0, d, 1640, 1580, 1.05, 1.1, "power1.out") + VINES(p, d, 3, 2.6, f".{p}-{p}mv") + jr
    for t in (t1, t2, t3): js += TO(f"#{p}-dk", {"opacity": .12, "duration": .05}, round(t, 3)) + TO(f"#{p}-dk", {"opacity": .9, "duration": .7, "ease": "power2.out"}, round(t + .22, 3)) + SHAKE(p, t, 12, 6, .045)
    js += EYES_ON(f"{p}m-eyes", t1 + .1, [], .4)
    return wrap(p, s + ry, js)

# ---------------------------------------------------------------- 23 · «ESTE ES MI MONTE»
def s23():
    p = "s23"; d = DUR[p]
    s = defs(p, "bosque") + sky(p, "bosque") + stars(p, 23, 110, 800) + moon(p, 250, 780, 105, 2.4)
    s += MV(f"{p}m", madremonte(f"{p}m", p, 0, 0, 1.0, 1, "bosque", True, 8, 7)) + f'<g class="{p}-far">' + mountains(p, 1420, [("#0a2418", 300, "#3a7a52"), ("#06160e", 220, "#4a9162")]) + '</g>' + fog(p, [1320, 1500], .3, "#9fd0b0") + SUELO(p, 1560, 24, False, 2)
    html = f'<div id="{p}-t"><span><i id="{p}-w0">ESTE</i> <i id="{p}-w1">ES</i></span><span class="b"><i id="{p}-w2">MI</i> <i id="{p}-w3">MONTE</i></span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 130, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#ffcf6e; }} #{p}-t i {{ font-style:normal; display:inline-block; margin:0 .14em; }}'
    ry, jr = RAYOS(p, [(lw(p, 10, 5) - .05, 160, -20, 220, 1300, 6), (lw(p, 10, 7) - .05, 920, -20, 860, 1300, 10)], "#cfe6ff", .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + MOVE(f"{p}m", 540, 540, 0, d, 1700, 1640, .86, .9, "power1.out") + VINES(p, d, 3, 2.6, f".{p}-{p}mv") + EYES_ON(f"{p}m-eyes", .05, [], .4) + WORDS_POP(p, 10, [5, 6, 7, 8]) + jr
    js += SHAKE(p, lw(p, 10, 5), 14, 7, .045) + SHAKE(p, lw(p, 10, 7), 18, 8, .045) + TO(f"#{p}-t", {"opacity": 0, "duration": .3}, round(d - .5, 3))
    return wrap(p, s + ry, js, html, css)

# ---------------------------------------------------------------- 24 · al amanecer algunos aparecen en otro valle
def s24():
    p = "s24"; d = DUR[p]
    s = BG_ALBA(p, 24) + SUELO(p, 1450, 25, False, 2, "#244a2a", "#7ab870") + f'<g transform="translate(700,1650) rotate(-90)">' + person(f"{p}m", p, 0, 0, 1.05, "man", "front", "calm", True, shirt="#a89a74", pants="#3a322c", tint="dawn") + '</g>'
    html = f'<div id="{p}-lab">AL AMANECER</div>'; css = TITLE_CSS(f"#{p}-lab", 300, 112, "#fff0cc")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FOG(p, 140) + PAR(p, "far", -20, 20) + FT(f"#{p}m-body", {"y": 0}, {"y": -5, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.3))}, 0) + FT(f"#{p}-lab", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": .5, "ease": "power2.out"}, .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 25 · sin saber cómo
def s25():
    p = "s25"; d = DUR[p]
    s = BG_ALBA(p, 25, (300, 700, 110)) + SUELO(p, 1450, 26, False, 2, "#244a2a", "#7ab870") + person(f"{p}m", p, 540, 1640, 1.2, "man", "front", "surprised", True, shirt="#a89a74", pants="#3a322c", tint="dawn")
    s += "".join(f'<text class="{p}-q" x="{500 + k * 70}" y="1180" font-family="Oswald" font-weight="700" font-size="{110 + k * 18}" fill="#fff0cc" opacity="0" stroke="#3a2a1a" stroke-width="3">?</text>' for k in range(3))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FOG(p, 140) + PAR(p, "far", -20, 20) + FT(f"#{p}m-head", {"rotation": -10, "svgOrigin": "0 40"}, {"rotation": 10, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9))}, 0)
    js += FT(f"#{p}m-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 148, "duration": .5, "ease": "power2.out", "immediateRender": False}, .3) + FLOATUP(f".{p}-q", round(lw(p, 11, 9), 3), -300, 30, 1.6, .35, 10)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 26 · otros… nunca aparecen
def s26():
    p = "s26"; d = DUR[p]
    s = BG_BOSQUE(p, 26, 1260, None, .8, True, False, 30) + f'<path d="M300 0 L560 0 L900 1500 L120 1500Z" fill="#cfe6d0" opacity=".07"/>' + fog(p, [1250, 1500], .3, "#cfe6d0") + SUELO(p, 1400, 27, False, 2)
    s += sombrero_paja(430, 1590, 1.5, -6) + machete(700, 1700, 1.2, 76) + footprint(560, 1780, 1.4, -8) + footprint(600, 1860, 1.4, 6) + fireflies(p, 10, 26, 1200, 1800)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -30, "power1.in") + VINES(p, d, 2.4, 2.4) + FOG(p, 120) + FIRE(p, 10)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 27 · solo queda un círculo de musgo
def s27():
    p = "s27"; d = DUR[p]
    s = BG_BOSQUE(p, 27, 1260, None, .8, True, False, 30) + f'<path d="M300 0 L560 0 L900 1500 L120 1500Z" fill="#cfe6d0" opacity=".08"/>' + fog(p, [1250, 1500], .28, "#cfe6d0") + SUELO(p, 1400, 28, False, 2)
    s += circulo_musgo(p, 540, 1650, 380, 120, 5, 28) + sombrero_paja(540, 1660, 1.3, 4)
    n = 28; t0 = lw(p, 13, 5)
    js = CAM(p, 1.0, 1.15, 0, 0, 0, -20, "power1.in") + VINES(p, d, 2.4, 2.4) + FOG(p, 120)
    for k in range(n): js += GROW(f"#{p}-cm{k}", t0 + k * .045, .4, (.3, 1))
    return wrap(p, s, js)

# ---------------------------------------------------------------- MINIHISTORIA (luz de farol, tonos cálidos)
def BG_FINCA(p, seed=5, moon_xy=(850, 500, 90)):
    """finca cafetera de noche con luz cálida: cielo ámbar, cordillera, cafetales, niebla"""
    s = defs(p, "amber") + sky(p, "amber") + stars(p, seed, 60, 800) + moon(p, *moon_xy)
    s += f'<g class="{p}-far">' + mountains(p, 1130, [("#2a1812", 300, "#8a5a32"), ("#1c100c", 230, "#9a6a3a")]) + '</g>' + terraces(p, 1160, 1460, "#2a2418", "#8a6a34", 6, seed) + fog(p, [1100, 1320], .2, "#e8c8a0")
    return s

def WARM(op=.13): return VEIL("#ff8a30", op)

# ---------------------------------------------------------------- 28 · tarjeta «MINIHISTORIA»
def s28():
    p = "s28"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + DARK(.25)
    s += f'<path d="M540 -60 L540 {820 - 150}" stroke="#2a1e14" stroke-width="7"/>' + lantern(f"{p}l", p, 540, 820, 5.4)
    s += fireflies(p, 12, 41, 900, 1700) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'
    css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FIRE(p, 12) + FT(f"#{p}l-lamp", {"opacity": .8}, {"opacity": 1, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .22)}, 0)
    js += FT(f"#{p}l-lamp", {"rotation": -3, "svgOrigin": "540 -60"}, {"rotation": 3, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "power2.out"}, .15)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .4, "ease": "back.out(1.5)"}, .05) + TO(f"#{p}-title", {"opacity": 0, "duration": .25}, d - .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · una finca de Caldas
def s29():
    p = "s29"; d = DUR[p]
    s = BG_FINCA(p, 5) + house(p, 540, 1470, 1.9, True, "#e8d8b8", "#8a3a22") + fence(-20, 1100, 1560, "#3a2616", 90, 52) + SUELO(p, 1540, 31, False, 2, "#1c120d", "#8a5a2a") + fireflies(p, 12, 7, 1300, 1800) + WARM(.1)
    html = f'<div id="{p}-lab">FINCA DE CALDAS</div>'; css = TITLE_CSS(f"#{p}-lab", 300, 104, "#ffd27a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + FOG(p, 120) + PAR(p, "far", -20, 20) + FIRE(p, 12) + FT(f"#{p}-lab", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": .5, "ease": "power2.out"}, .1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · el leñador se burla de pedirle permiso al monte
def s30():
    p = "s30"; d = DUR[p]; tm = lw(p, 14, 9)
    s = BG_FINCA(p, 6, (180, 480, 80)) + SUELO(p, 1450, 32, False, 2, "#1c120d", "#8a5a2a") + fence(560, 1100, 1480, "#3a2616", 80, 50)
    s += person(f"{p}l", p, 310, 1620, 1.35, "man", "side", "laugh", True, shirt="#c9d6b4", vest="#6a3a2a", mustache=True, tint="amber", hold=AXE_HOLD(f"{p}l"))
    s += person(f"{p}v", p, 800, 1620, 1.25, "woman", "side", "sad", False, old=True, hairstyle="bun", apron="#d9c9a8", skirt="#5a3a4a", flip=-1, tint="amber", hold=vela(p, 52, -92, .9, f"{p}-fl"))
    s += fireflies(p, 10, 8, 1300, 1800) + WARM(.1)
    js = CAM(p, 1.0, 1.12, 0, -20, 0, -10) + FOG(p, 100) + FIRE(p, 10) + ARMS(f"{p}l", -40, -34) + ARMS(f"{p}v", 0, -64) + PULSE(f"#{p}-fl", d, .7, .25)
    js += FT(f"#{p}l-head", {"rotation": -9, "svgOrigin": "0 40"}, {"rotation": 9, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - tm + .5) / .2)), "immediateRender": False}, round(max(0, tm - .2), 3))
    js += FT(f"#{p}l-body", {"y": 0}, {"y": -9, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .2))}, 0) + FT(f"#{p}v-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 4, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.1))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · derribó el árbol más viejo (hachazos)
def s31():
    p = "s31"; d = DUR[p]
    s = BG_BOSQUE(p, 31, 1250, None, .9, True, False, 50) + DARK(.28) + tronco(810, -140, 1580, 240, "#0f2a1a", "#6aa070", 43, True, mc=("#2a6a3a", "#4a8a4a"), mdens=1.4) + SUELO(p, 1450, 33, False, 2)
    sp, jsp = SPARKS(p, [(665, 1200), (660, 1228)], .3, d, .5, 5, 120, 150, "sp", "#d8b27a", "#a8743a")
    s += person(f"{p}l", p, 410, 1580, 1.35, "man", "side", "angry", True, shirt="#c9d6b4", vest="#6a3a2a", mustache=True, tint="amber", hold=AXE_HOLD(f"{p}l")) + sp + mm_eyes(p, f"{p}e", 810, 330, 1.3, 30) + WARM(.14)
    js = CAM(p, 1.0, 1.14, 0, -60, 0, -10) + VINES(p, d, 2.4, 2.4) + ARMS(f"{p}l", -62, -50) + CHOP(f"{p}l-axe", .25, max(2, int(d / .5)), .5, -30, 44, "-20 -120") + jsp + EYES_ON(f"{p}e", lw(p, 15, 2), [], .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 32 · el árbol cae
def s32():
    p = "s32"; d = DUR[p]; tf = .2; ti = tf + .8
    s = BG_BOSQUE(p, 32, 1250, None, .9, True, False, 50) + DARK(.28) + SUELO(p, 1450, 34, False, 2)
    s += f'<g id="{p}-tr">' + tronco(600, -240, 1580, 240, "#0f2a1a", "#6aa070", 43, True, mc=("#2a6a3a", "#4a8a4a"), mdens=1.4) + "".join(hoja(600 + (k - 3) * 50, -200 + (k % 2) * 60, 120, (k - 3) * 25, MM_MOSS2 if k % 2 else MM_MOSS) for k in range(7)) + '</g>'
    s += "".join(f'<ellipse id="{p}-du{k}" cx="{780 + k * 130}" cy="1610" rx="90" ry="46" fill="#9a7a50" opacity="0"/>' for k in range(5))
    s += person(f"{p}l", p, 250, 1600, 1.35, "man", "side", "scared", True, shirt="#c9d6b4", vest="#6a3a2a", mustache=True, tint="amber") + WARM(.14)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + ARMS(f"{p}l", 150, 150) + FT(f"#{p}-tr", {"rotation": 0, "svgOrigin": "600 1580"}, {"rotation": 86, "duration": .8, "ease": "power3.in", "immediateRender": False}, tf) + SHAKE(p, ti, 22, 9, .05)
    for k in range(5): js += FT(f"#{p}-du{k}", {"opacity": 0, "scale": .3, "svgOrigin": f"{780 + k * 130} 1610"}, {"opacity": .7, "scale": 1.5, "duration": .5, "ease": "power2.out", "immediateRender": False}, round(ti + k * .04, 3)) + TO(f"#{p}-du{k}", {"opacity": 0, "duration": .8}, round(ti + .5 + k * .04, 3))
    js += FT(f"#{p}l-body", {"x": 0}, {"x": -26, "duration": .3, "ease": "power2.out", "immediateRender": False}, round(ti, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 33 · esa noche tronó sin nubes
def s33():
    p = "s33"; d = DUR[p]
    s = defs(p, "tormenta") + sky(p, "tormenta") + stars(p, 33, 150, 1000) + hills(p, 1280, "#020805", 9, 70) + house(p, 780, 1470, 1.3, True, "#c8b898", "#6a2e1e") + SUELO(p, 1500, 35, False, 2, "#04150c")
    s += tocon(p, 230, 1740, .95) + fog(p, [1200, 1400], .18, "#9fb8d0") + rain(p, 33, 50)
    ry, jr = RAYOS(p, [(.35, 480, -20, 420, 1280, 21), (1.35, 250, -20, 330, 1280, 22)], "#cfe6ff", .6)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + jr + SHAKE(p, .35, 14, 8, .045) + SHAKE(p, 1.35, 14, 8, .045) + FOG(p, 100)
    return wrap(p, s + ry, js)

# ---------------------------------------------------------------- 34 · echó a correr: cada trocha lo devuelve
def s34():
    p = "s34"; d = DUR[p]
    s = BG_BOSQUE(p, 34, 1270, None, 1.1, True, True, 40) + DARK(.2) + SUELO(p, 1390, 36, True, 3)
    s += person(f"{p}m", p, 350, 1640, 1.2, "man", "side", "scared", True, shirt="#c9d6b4", vest="#6a3a2a", mustache=True, tint="amber", hold=lantern(f"{p}m", p, 58, -88, 1.1))
    for k, x in enumerate((1200, 1560, 1980)): s += f'<g class="{p}-run">' + tronco(x, -140, 1560, 150 + 30 * k, "#05120a", "#3f7a48", 60 + k, True, mc=("#1a4a2a", "#2a6a3a"), mdens=.7) + '</g>'
    s += WARM(.12)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + PAR(p, "fz0", 0, -260) + PAR(p, "fz1", 0, -620) + PAR(p, "fz2", 0, -1100) + PAR(p, "run", 0, -2300) + PAR(p, "fern", 0, -900) + STEP(f"{p}m", 0, d, .34, 38, ("aL", "aR"), 12) + VINES(p, d, 3.2, 1.6)
    js += FT(f"#{p}m-lamp", {"opacity": .75}, {"opacity": 1, "duration": .18, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .18)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 35 · … al mismo tocón
def s35():
    p = "s35"; d = DUR[p]; tf = lw(p, 16, 10) - .1
    s = BG_BOSQUE(p, 35, 1260, None, .9, True, False, 40) + DARK(.3) + SUELO(p, 1420, 37, False, 2) + tocon(p, 760, 1700, 1.45)
    s += f'<g id="{p}-fl">' + person(f"{p}m", p, 430, 1640, 1.2, "man", "side", "scared", True, shirt="#c9d6b4", vest="#6a3a2a", mustache=True, tint="amber", hold=lantern(f"{p}m", p, 58, -88, 1.1)) + '</g>' + WARM(.12)
    js = CAM(p, 1.0, 1.2, 0, -30, 0, -10, "power1.in") + VINES(p, d, 2.4, 2.4) + ARMS(f"{p}m", 120, 130)
    js += FT(f"#{p}-fl", {"rotation": 0, "svgOrigin": "430 1640"}, {"rotation": -78, "duration": .55, "ease": "power2.in", "immediateRender": False}, round(tf, 3)) + FT(f"#{p}m-lamp", {"opacity": .6}, {"opacity": 1, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .2)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · al amanecer lo hallaron sentado ahí, vivo…
def s36():
    p = "s36"; d = DUR[p]
    s = BG_ALBA(p, 36, (250, 700, 110)) + SUELO(p, 1450, 38, False, 2, "#244a2a", "#7ab870")
    s += person(f"{p}m", p, 560, 1760, 1.5, "man", "front", "blank", True, shirt="#c9d6b4", vest="#6a3a2a", mustache=True, tint="dawn") + tocon(p, 560, 1830, 1.55)
    s += person(f"{p}a", p, 170, 1680, 1.0, "woman", "side", "surprised", False, hairstyle="braid", apron="#d9c9a8", skirt="#5a3a4a", tint="dawn") + person(f"{p}b", p, 930, 1680, 1.05, "man", "side", "surprised", True, shirt="#a89a74", pants="#3a322c", flip=-1, tint="dawn")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -14) + FOG(p, 120) + PAR(p, "far", -20, 20) + FT(f"#{p}m-body", {"y": 0}, {"y": -4, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.4))}, 0)
    js += ARMS(f"{p}a", -40, -20) + ARMS(f"{p}b", -40, -20) + FT(f"#{p}a-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 4, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.2))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · con las manos cubiertas de musgo
def s37():
    p = "s37"; d = DUR[p]; t0 = lw(p, 17, 7)
    s = defs(p, "amber") + sky(p, "amber") + DARK(.35) + fireflies(p, 10, 12, 700, 1700)
    pts = [(-30, -60), (30, -120), (-20, -200), (36, -260), (-10, -330), (60, -190), (-60, -150), (4, -420)]
    s += mano_arriba(380, 1640, 1.5, 1) + mano_arriba(700, 1640, 1.5, -1)
    s += musgo_en(p, 0, [(380 + a * 1.5, 1640 + b * 1.0) for a, b in pts], 30, 3) + musgo_en(p, 8, [(700 - a * 1.5, 1640 + b * 1.0) for a, b in pts], 30, 5) + WARM(.1)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + FIRE(p, 10) + FT(f"#{p}-mg0", {"opacity": 0}, {"opacity": 0, "duration": .01}, 0)
    for k in range(16): js += GROW(f"#{p}-mg{k}", t0 + .1 + k * .09, .5, (.2, 1))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 38 · el musgo nunca se le quitó
def s38():
    p = "s38"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + DARK(.3) + fireflies(p, 8, 14, 800, 1700)
    s += palangana(p, 540, 1700, 1.5) + f'<g id="{p}-hd">' + mano_arriba(540, 1560, 1.35, 1) + musgo_en(p, 0, [(500, 1520), (570, 1450), (520, 1380), (580, 1320), (530, 1260), (470, 1440)], 30, 4) + '</g>'
    s += f'<g transform="translate(540,1700) scale(1.5)"><path d="M-170 -70 Q0 -20 170 -70 L130 0 L-130 0Z" fill="#7a8896"/><path d="M-170 -70 Q0 -20 170 -70" stroke="#aab6c6" stroke-width="5" fill="none"/></g>'
    s += "".join(f'<ellipse id="{p}-rp{k}" cx="540" cy="1596" rx="150" ry="30" fill="none" stroke="#cfe0ea" stroke-width="4" opacity="0"/>' for k in range(3)) + WARM(.1)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + FIRE(p, 8)
    js += FT(f"#{p}-hd", {"x": -26}, {"x": 26, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .22)), "immediateRender": False}, .15)
    for k in range(3): js += FT(f"#{p}-rp{k}", {"opacity": .6, "scale": .4, "svgOrigin": "540 1596"}, {"opacity": 0, "scale": 1.15, "duration": 1.1, "ease": "power1.out", "repeat": max(1, int(d / 1.1)), "immediateRender": False}, round(k * .35, 2))
    for k in range(6): js += GROW(f"#{p}-mg{k}", lw(p, 18, 3) + k * .1, .4, (.4, 1))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · y cada noche le sube más
def s39():
    p = "s39"; d = DUR[p]; t0 = lw(p, 18, 10)
    s = defs(p, "amber") + sky(p, "amber") + stars(p, 39, 70, 800) + f'<g id="{p}-mn">' + moon(p, 540, 520, 120, 2.6) + '</g>' + DARK(.2) + fireflies(p, 8, 15, 800, 1700)
    s += person(f"{p}m", p, 540, 1860, 2.0, "man", "front", "sad", False, shirt="#c9d6b4", vest="#6a3a2a", mustache=True, tint="amber")
    pts = [(540, 1412), (470, 1392), (610, 1388), (600, 1330), (470, 1320), (545, 1450), (620, 1440), (455, 1445), (590, 1270), (500, 1255)]
    s += musgo_en(p, 0, pts, 26, 6) + WARM(.1)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + FIRE(p, 8) + FT(f"#{p}-mn", {"x": -260}, {"x": 260, "duration": d, "ease": "none"}, 0) + FT(f"#{p}m-body", {"y": 0}, {"y": -6, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.6))}, 0)
    for k in range(10): js += GROW(f"#{p}-mg{k}", t0 + k * .22, .5, (.2, 1))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 40 · la próxima vez que entres al monte… (entrada al bosque, POV)
def s40():
    p = "s40"; d = DUR[p]
    s = BG_BOSQUE(p, 40, 1300, (820, 460, 80), 1.1, True, True, 60) + SUELO(p, 1380, 41, True, 3) + mm_eyes(p, f"{p}e", 540, 700, .8, 30)
    s += tronco(20, -140, 1960, 230, "#030c07", "#3f7a48", 80, True, mc=("#1a4a2a", "#2a6a3a"), mdens=.9) + tronco(1060, -140, 1960, 250, "#030c07", "#3f7a48", 81, True, mc=("#1a4a2a", "#2a6a3a"), mdens=.9)
    js = CAM(p, 1.0, 1.4, 0, 0, 0, 20, "power1.in") + VINES(p, d, 2.4, 2.4) + PAR(p, "fz1", 0, -20) + EYES_ON(f"{p}e", lw(p, 19, 7), [], .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · ¿le pedirías permiso? (velas al pie del árbol)
def s41():
    p = "s41"; d = DUR[p]
    s = BG_BOSQUE(p, 41, 1300, None, .9, True, False, 40) + DARK(.3) + SUELO(p, 1450, 42, False, 2) + tronco(540, -260, 1720, 360, "#0f2a1a", "#6aa070", 44, True, mc=("#2a6a3a", "#4a8a4a"), mdens=1.4)
    s += mm_eyes(p, f"{p}e", 540, 700, 1.6, 34) + vela(p, 410, 1700, 1.5, f"{p}-f0") + vela(p, 540, 1740, 1.8, f"{p}-f1") + vela(p, 670, 1700, 1.5, f"{p}-f2") + WARM(.08)
    html, css = TITLE2(p, "¿PEDIRÍAS", "PERMISO?", 292, 140)
    css += f' #{p}-t i {{ font-style:normal; display:inline-block; margin:0 .1em; }}'
    html = f'<div id="{p}-t"><span><i id="{p}-w0">¿PEDIRÍAS</i></span><span class="b"><i id="{p}-w1">PERMISO?</i></span></div>'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + VINES(p, d, 2.4, 2.4) + EYES_ON(f"{p}e", .3, [lw(p, 19, 10) + .5], .6) + WORDS_POP(p, 19, [10, 11])
    for k in range(3): js += FT(f"#{p}-f{k}", {"opacity": .75}, {"opacity": 1, "duration": .2 + k * .03, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (.2 + k * .03)))}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 42 · tarjeta final
def s42():
    p = "s42"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 42, 90, 1000) + hills(p, 1500, "#070b18", 5, 60) + f'<rect y="1500" width="1080" height="420" fill="#04060d"/>' + fog(p, [1500, 1680], .2)
    s += BADGE(p, 540, 654, .36)
    html = (f'<div id="{p}-top"><span>¿PEDIRÍAS PERMISO?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Colombia</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 76, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:38px; font-weight:400; letter-spacing:.24em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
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
import lint as _lint      # robustez (ep. 5): selectores sin elemento, texto fuera de zona segura, escenas estáticas…
_issues = _lint.run("compositions")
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

