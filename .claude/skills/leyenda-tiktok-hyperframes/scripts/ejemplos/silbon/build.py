#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'El Silbón' (9:16, episodio 6: ~98 s, con minihistoria).  Uso: python3 tools/build.py [--audio] [--force]"""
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
SCENE_DEF = [("s01",0,0),("s02",0,W(0,10)),("s03",1,0),("s04",1,W(1,8)),("s05",2,0),("s06",2,W(2,8)),("s07",3,0),("s08",3,W(3,6)),
             ("s09",4,0),("s10",5,0),("s11",5,W(5,6)),("s12",6,0),("s13",7,0),("s14",7,W(7,6)),("s15",7,W(7,12)),("s16",8,0),("s17",8,W(8,6)),
             ("s18",9,0),("s19",9,W(9,6)),("s20",10,0),("s21",10,W(10,7)),("s22",11,0),("s23",11,W(11,5)),("s24",12,0),("s25",12,W(12,4)),
             ("s26",13,0),("s27",13,W(13,5)),("s28",14,0),("s29",14,W(14,7)),("s30",14,W(14,10)),("s31",14,AFT(14,.25)),
             ("s32",15,0),("s33",15,W(15,7)),("s34",16,0),("s35",16,W(16,6)),("s36",17,0),("s37",18,0),("s38",18,W(18,5)),
             ("s39",19,0),("s40",19,W(19,6)),("s41",20,0),("s42",21,0)]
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

# ---------------------------------------------------------------- helpers propios de El Silbón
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


def AXE_HOLD(i):
    return (f'<g transform="translate(-44,-212)"><g id="{i}-axe"><g transform="translate(0,118) rotate(-20)">'
            '<rect x="-5" y="-96" width="10" height="130" rx="4" fill="#6a4a2a"/><path d="M-6 -96 Q-46 -108 -52 -66 Q-30 -60 -6 -72Z" fill="#aab6c4"/></g></g></g>')

def RIFLE_HOLD(): return escopeta(44, -188, .8, 0)

def ARMS(i, aL, aR): return SET(f"#{i}-aL", {"rotation": aL, "svgOrigin": "0 0"}, 0) + SET(f"#{i}-aR", {"rotation": aR, "svgOrigin": "0 0"}, 0)

def DARK(op=.4, col="#000"): return f'<rect width="1080" height="1920" fill="{col}" opacity="{op}"/>'

def LEAVES(p, n, seed, y0, y1, cls="lf", sz=(34, 60)):
    r = R(seed); return "".join(f'<g class="{p}-{cls}" id="{p}-{cls}{k}">{hoja(r.uniform(60, 1020), r.uniform(y0, y1), r.uniform(*sz), r.uniform(-90, 90), MM_MOSS2 if k % 2 else "#4f8a3a")}</g>' for k in range(n))

def BG_ALBA(p, seed=3, sun=(790, 700, 120)):
    """valle al amanecer (luz tibia, cafetales, niebla): fondo de la aparición en otro valle"""
    s = defs(p, "dawn") + sky(p, "dawn") + wisps(p, seed, [300, 520, 700], "#fbe6c4", .28)
    s += f'<circle cx="{sun[0]}" cy="{sun[1]}" r="{sun[2] * 2.6}" fill="#ffe2a8" opacity=".18"/><circle cx="{sun[0]}" cy="{sun[1]}" r="{sun[2] * 1.6}" fill="#ffe6b4" opacity=".28"/><circle cx="{sun[0]}" cy="{sun[1]}" r="{sun[2]}" fill="#fff0cc"/>'
    s += f'<g class="{p}-far">' + mountains(p, 1010, [("#6a8a94", 320, "#b8d0d0"), ("#4a7a64", 240, "#9cc8a8")]) + '</g>' + terraces(p, 1040, 1420, "#3f7a46", "#7ab870", 6, seed) + fog(p, [1000, 1250], .32, "#f6d9b0")
    return s

def BG_FINCA(p, seed=5, moon_xy=(850, 500, 90)):
    """finca cafetera de noche con luz cálida: cielo ámbar, cordillera, cafetales, niebla"""
    s = defs(p, "amber") + sky(p, "amber") + stars(p, seed, 60, 800) + moon(p, *moon_xy)
    s += f'<g class="{p}-far">' + mountains(p, 1130, [("#2a1812", 300, "#8a5a32"), ("#1c100c", 230, "#9a6a3a")]) + '</g>' + terraces(p, 1160, 1460, "#2a2418", "#8a6a34", 6, seed) + fog(p, [1100, 1320], .2, "#e8c8a0")
    return s

def WARM(op=.13): return VEIL("#ff8a30", op)

# ---------------------------------------------------------------- helpers propios de El Silbón (episodio 6)
LLA = dict(pal="llano")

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

def WAVES(p, cx, cy, t0, n=4, side=1, cls="wv", col="#dfe9ff", w=5, gap=.55, dur=2.0, sc=7, op=.7, ang=60, r0=40):
    """arcos de silbido que se abren desde (cx,cy) hacia la derecha (side=1) o la izquierda (side=-1). -> (svg, js). Una clase distinta por llamada"""
    return arcos_silbido(p, cx, cy, n, cls, col, w, ang, side, r0), RINGS_JS(p, cx, cy, t0, n, gap, dur, sc, op, cls)

def SILM(i, p, face="front", flip=1, **kw):
    """El Silbón en un envoltorio movible (MV): dibujado en (0,0) a escala 1; colócalo con MOVE/PLACE"""
    return MV(i, silbon(i, p, 0, 0, 1.0, flip, None, face, **kw))

def PLACE(i, x, y, s): return MOVE(i, x, x, 0, .01, y, y, s, s)

def SILIDLE(i, d, per=2.6, deg=2.5):
    return (FT(f"#{i}-head", {"rotation": -deg, "svgOrigin": "0 -540"}, {"rotation": deg, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)
            + FT(f"#{i}-sack", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": 1.9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.9))}, 0))

def TIN(sel, t=.15, out=None, dy=16):
    js = FT(sel, {"opacity": 0, "scale": .9, "y": dy}, {"opacity": 1, "scale": 1, "y": 0, "duration": .5, "ease": "back.out(1.6)"}, round(t, 3))
    if out is not None: js += TO(sel, {"opacity": 0, "duration": .3, "ease": "power1.in"}, round(out, 3))
    return js

def PBOX(p, cx, cy, w, h, col="#06101a", op=.5): return f'<rect x="{cx - w/2}" y="{cy - h/2}" width="{w}" height="{h}" fill="{col}" opacity="{op}"/>'



# =========================================================== ESCENAS · EL SILBÓN
# ---------------------------------------------------------------- 1 · gancho: «si suena lejos…»
def s01():
    p = "s01"; d = DUR[p]
    wv, jw = WAVES(p, 905, 1050, lw(p, 0, 3), 3, -1, "wv", "#dfe9ff", 4, .6, 2.4, 3.6, .5, 55, 30)
    s = BG_LLANO(p, 1, 1240, (780, 540, 100)) + wv + person(f"{p}a", p, 330, 1670, 1.1, "man", "back", "calm", True, shirt="#a89a74", pants="#3a322c", tint="night")
    html, css = TITLE2(p, "SI SUENA", "LEJOS…", 292, 150)
    js = CAM(p, 1.0, 1.13, 0, 0, 0, -10) + LLJS(p, d) + PAR(p, "far", 0, -30) + jw + TIN(f"#{p}-t", .15, d - .55)
    js += FT(f"#{p}a-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 6, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.6))}, 0) + STEP(f"{p}a", 0, .01, .6, 0, ("aL",), 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · «ya está muy cerca»: el Silbón crece a su espalda
def s02():
    p = "s02"; d = DUR[p]
    wv, jw = WAVES(p, 700, 1260, .1, 5, -1, "wv", "#e8f0ff", 6, .4, 1.8, 8, .75, 60, 40)
    s = BG_LLANO(p, 2, 1240, (780, 540, 100)) + SILM(f"{p}s", p, "front") + wv
    s += person(f"{p}a", p, 300, 1730, 1.25, "man", "back", "scared", True, shirt="#a89a74", pants="#3a322c", tint="night")
    html, css = TITLE2(p, "ESTÁ", "CERCA", 292, 170, "#f6f1de", "#ff6a4a")
    js = CAM(p, 1.04, 1.16, 0, 0, 0, -12) + LLJS(p, d) + MOVE(f"{p}s", 770, 690, 0, d, 1340, 1640, .4, 1.0, "power2.in") + GLOW(f"{p}s", d, .5, .25) + jw + SILIDLE(f"{p}s", d)
    js += TIN(f"#{p}-t", .3) + FT(f"#{p}a-body", {"y": 0}, {"y": -5, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .3))}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · los llanos de Colombia y Venezuela (atardecer)
def s03():
    p = "s03"; d = DUR[p]
    s = BG_LLANO(p, 3, 1250, None, "dusk", ((90, 1.0), (360, .55), (780, .7), (1010, 1.1)), 0, ("#4a2a3a", "#120a12"), "#2a1a2c", "#b0644a", 3, "#f6c89a", (1210, 1330), sun(p, 560, 1190, 80), "#f6c89a")
    s += rancho(p, 800, 1272, .5, True) + cow(f"{p}c0", p, 250, 1500, .6, 1, tint="dusk") + cow(f"{p}c1", p, 560, 1440, .45, -1, tint="dusk") + cow(f"{p}c2", p, 910, 1610, .78, -1, tint="dusk") + cow(f"{p}c3", p, 140, 1680, .9, 1, tint="dusk")
    html = f'<div id="{p}-lab"><span id="{p}-l0">COLOMBIA</span><span id="{p}-l1">VENEZUELA</span></div>'
    css = TITLE_CSS(f"#{p}-lab", 300, 112, "#ffcf6e") + f' #{p}-lab {{ line-height:1.2; }}'
    js = CAM(p, 1.0, 1.12, 0, -30, 0, -14) + LLJS(p, d) + PAR(p, "far", -20, 20) + COW(f"{p}c0", d) + COW(f"{p}c1", d, .7) + COW(f"{p}c2", d, 1.1) + COW(f"{p}c3", d, .3)
    for k, w in enumerate((4, 6)): js += FT(f"#{p}-l{k}", {"opacity": 0, "y": 22}, {"opacity": 1, "y": 0, "duration": .4, "ease": "power2.out"}, round(lw(p, 1, w) - .05, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · EL SILBÓN (silueta altísima contra la luna)
def s04():
    p = "s04"; d = DUR[p]
    wv, jw = WAVES(p, 540, 1010, lw(p, 1, 9), 4, 1, "wv", "#dfe9ff", 5, .5, 2.0, 7, .6, 60, 40)
    s = BG_LLANO(p, 4, 1280, (540, 770, 150), "llano", ((100, .9), (990, 1.0)), 150) + SILM(f"{p}s", p, "front") + wv
    html = f'<div id="{p}-t"><span>EL SILBÓN</span></div>'; css = TITLE_CSS(f"#{p}-t", 292, 150, "#f6f1de")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + MOVE(f"{p}s", 540, 540, 0, d, 1760, 1710, 1.22, 1.3, "power1.out") + GLOW(f"{p}s", d, .6, .35) + SILIDLE(f"{p}s", d) + jw
    js += FT(f"#{p}-t", {"opacity": 0, "scale": .9, "y": 16}, {"opacity": 1, "scale": 1, "y": 0, "duration": .55, "ease": "back.out(1.5)"}, round(lw(p, 1, 9) - .15, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · altísimo y flaco (tilt de los pies a la cabeza)
def s05():
    p = "s05"; d = DUR[p]
    s = BG_LLANO(p, 5, 1240, (820, 480, 90)) + SILM(f"{p}s", p, "front")
    js = CAM(p, 1.45, 1.45, 0, 0, -500, 250, "power2.inOut") + LLJS(p, d) + PLACE(f"{p}s", 540, 1750, 1.8) + GLOW(f"{p}s", d, .6, .4) + SILIDLE(f"{p}s", d, 3, 1.5)
    js += FT(f"#{p}s-aL", {"rotation": -3, "svgOrigin": "0 0"}, {"rotation": 3, "duration": 1.8, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.8))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 6 · arrastra un costal
def s06():
    p = "s06"; d = DUR[p]
    s = BG_LLANO(p, 6, 1240, (210, 560, 90))
    s += f'<path d="M-40 1688 Q300 1706 560 1682" stroke="#03070d" stroke-width="18" stroke-linecap="round" opacity=".65"/>'
    s += MV(f"{p}k", f'<g transform="translate(0,-36) rotate(78)">{costal(f"{p}kc", p, 0, 0, .95, 1)}</g>') + f'<path d="M418 1361 Q380 1480 345 1632" stroke="#2a2014" stroke-width="6" fill="none" stroke-linecap="round"/>'
    s += SILM(f"{p}s", p, "side", sack=False)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 620, 1650, 1.0) + PLACE(f"{p}k", 325, 1670, 1.0) + GLOW(f"{p}s", d, .6, .35)
    js += STEP(f"{p}s", 0, d, .8, 14, ("aR",), 9) + SET(f"#{p}s-aL", {"rotation": 35, "svgOrigin": "0 0"}, 0) + PAR(p, "gr", 0, -520) + PAR(p, "far", 0, -90)
    js += FT(f"#{p}kc", {"rotation": -2, "svgOrigin": "0 0"}, {"rotation": 2, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .4))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · en ese costal carga huesos
def s07():
    p = "s07"; d = DUR[p]
    s = BG_LLANO(p, 7, 1500, (820, 560, 90), "llano", ((90, 1.3), (1000, 1.5)), 100, ("#0d1a2a", "#03060c"), "#06101a", "#2a4a66", 2, "#7d93cf", (1480, 1620)) + SILM(f"{p}s", p, "back")
    js = CAM(p, 1.0, 1.3, 0, 0, 0, -110, "power1.inOut") + LLJS(p, d, 1.2, 1900) + PLACE(f"{p}s", 540, 2040, 2.7) + SILIDLE(f"{p}s", d, 3, 1)
    js += FT(f"#{p}s-sack", {"rotation": -3, "svgOrigin": "0 0"}, {"rotation": 5, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": max(2, int(d / .55))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · los de su propio padre
def s08():
    p = "s08"; d = DUR[p]; t0 = lw(p, 3, 6)
    s = defs(p, "dark") + sky(p, "dark") + stars(p, 8, 80, 900) + moon(p, 860, 560, 90, 3.0)
    s += f'<rect y="1380" width="1080" height="560" fill="#04080f"/>' + pasto(p, 1470, 31, 20, "#060d16", "#2a4a66", 70, 150, "gr") + pasto(p, 1620, 32, 22, "#050b13", "#2a4a66", 110, 220, "gr")
    s += f'<circle cx="540" cy="930" r="420" fill="url(#{p}-aura)" opacity=".5"/>'
    s += "".join(hueso(x, y, sc, rt) for x, y, sc, rt in ((300, 1300, 2.0, -20), (800, 1290, 2.1, 24), (540, 1420, 2.4, 4), (210, 1480, 1.6, 58), (880, 1500, 1.7, -50), (430, 1240, 1.5, 70), (660, 1250, 1.5, -66)))
    s += f'<g id="{p}-sk">' + calavera(540, 960, 3.0, 0) + '</g>'
    html = f'<div id="{p}-t"><span>SU PROPIO</span><span class="b">PADRE</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 130, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#ff6a4a; }}'
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + SWAY(f".{p}-gr", 1.4, d, "540 1800")
    js += FT(f"#{p}-sk", {"opacity": 0, "scale": .6, "svgOrigin": "540 960"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "back.out(1.5)", "immediateRender": False}, round(t0 - .3, 3)) + FT(f"#{p}-sk", {"y": 0}, {"y": -8, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.2))}, round(t0 + .3, 3))
    js += TIN(f"#{p}-t", t0 - .1)
    return wrap(p, s, js, html, css)



# ---- fondo ámbar de los recuerdos (la historia del hijo): llanura con luz cálida
def BG_AMB(p, seed=9, moon_xy=(860, 520, 80), palms=((100, .9), (990, 1.0), (340, .5)), horizon=1250):
    return BG_LLANO(p, seed, horizon, moon_xy, "amber", palms, 60, ("#3a2414", "#0f0806"), "#2a1810", "#8a5a2a", 3, "#e8c8a0", (horizon - 40, horizon + 90), "", "#e8c8a0") + fireflies(p, 10, seed, 1300, 1800)

# ---------------------------------------------------------------- 9 · de joven fue caprichoso y cruel
def s09():
    p = "s09"; d = DUR[p]
    s = BG_AMB(p, 9) + rancho(p, 810, 1285, .55, True)
    s += person(f"{p}f", p, 270, 1720, 1.25, "man", "side", "sad", True, old=True, shirt="#d8cfb4", pants="#4a3d30", mustache=True, tint="amber")
    s += person(f"{p}h", p, 690, 1760, 1.5, "man", "front", "laugh", False, shirt="#b8443a", pants="#2a2420", tint="amber") + WARM(.1)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + FIRE(p, 8) + ARMS(f"{p}h", -50, 50) + ARMS(f"{p}f", 8, -6)
    js += FT(f"#{p}h-body", {"y": 0}, {"y": -9, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .22))}, 0) + FT(f"#{p}h-head", {"rotation": -7, "svgOrigin": "0 40"}, {"rotation": 7, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .3))}, 0)
    js += FT(f"#{p}f-head", {"rotation": 2, "svgOrigin": "0 40"}, {"rotation": 9, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.4))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · exigió asadura de venado
def s10():
    p = "s10"; d = DUR[p]; t0 = lw(p, 5, 3)
    s = BG_AMB(p, 10, (200, 540, 80)) + rancho(p, 250, 1285, .5, True)
    s += person(f"{p}h", p, 790, 1770, 1.5, "man", "front", "angry", False, shirt="#b8443a", pants="#2a2420", tint="amber", flip=-1)
    s += person(f"{p}f", p, 520, 1720, 1.25, "man", "side", "sad", True, old=True, shirt="#d8cfb4", pants="#4a3d30", mustache=True, tint="amber", flip=-1, hold=RIFLE_HOLD()) + WARM(.1)
    html = f'<div id="{p}-t"><span>ASADURA</span><span class="b">DE VENADO</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 110, "#ffd27a") + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#ff8a5a; }}'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + FIRE(p, 8) + ARMS(f"{p}h", 20, 125) + WALK(f"{p}f", 520, 260, 1.2, d, .7, 20, ("aL",), 6) + TIN(f"#{p}-t", t0 - .1, d - .55)
    js += FT(f"#{p}h-body", {"y": 0}, {"y": -7, "duration": .25, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .25))}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · su padre volvió sin ella
def s11():
    p = "s11"; d = DUR[p]
    s = BG_AMB(p, 11, (240, 500, 80)) + venado(f"{p}v", p, 900, 1300, .4, -1, "amber")
    s += person(f"{p}h", p, 210, 1760, 1.45, "man", "side", "angry", False, shirt="#b8443a", pants="#2a2420", tint="amber") + WARM(.1)
    s += person(f"{p}f", p, 1250, 1720, 1.3, "man", "side", "sad", True, old=True, shirt="#d8cfb4", pants="#4a3d30", mustache=True, tint="amber", flip=-1, hold=RIFLE_HOLD())
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + FIRE(p, 8) + ARMS(f"{p}h", -45, 45) + WALK(f"{p}f", 1250, 760, 0, d, .8, 16, ("aL",), 6)
    js += FT(f"#{p}v-pos", {"x": 900}, {"x": 1330, "duration": d * .8, "ease": "power1.in"}, .2) + FT(f"#{p}v-pos", {"y": 1300}, {"y": 1270, "duration": .35, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .35))}, .2)
    js += FT(f"#{p}h-head", {"rotation": -5, "svgOrigin": "0 40"}, {"rotation": 5, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 12 · ciego de rabia, lo mató en el monte (implícito: silueta, cielo rojo, corte)
def s12():
    p = "s12"; d = DUR[p]
    s = BG_LLANO(p, 12, 1260, (540, 760, 190), "dark", ((70, 1.1), (1010, 1.2), (300, .6), (800, .55)), 60, ("#1a0808", "#050204"), "#0a0406", "#7a2a2a", 3, "#ff6a5a", (1230, 1350), "", "#ff8a7a")
    s += f'<rect id="{p}-red" width="1080" height="1920" fill="#c01810" opacity=".34"/>'
    s += person(f"{p}h", p, 540, 1760, 1.7, "man", "back", "angry", False, tint="sil") + f'<g id="{p}-mc">{machete(640, 1195, 1.3, 24, "#ffd8d0")}</g>'
    s += f'<rect id="{p}-fl" width="1080" height="1920" fill="#fff" opacity="0"/><rect id="{p}-blk" width="1080" height="1920" fill="#000" opacity="0"/>'
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -10) + LLJS(p, d) + PULSE(f"#{p}-red", d, .22, .5) + ARMS(f"{p}h", 20, 160)
    js += FT(f"#{p}-mc", {"rotation": -16, "svgOrigin": "640 1300"}, {"rotation": 14, "duration": d * .55, "ease": "sine.inOut", "immediateRender": False}, .1)
    js += TO(f"#{p}-fl", {"opacity": .9, "duration": .05}, d - .85) + TO(f"#{p}-fl", {"opacity": 0, "duration": .3}, d - .8) + SHAKE(p, d - .85, 18, 8, .05) + TO(f"#{p}-blk", {"opacity": 1, "duration": .35, "ease": "power2.in"}, d - .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · su abuelo lo ató y lo azotó (siluetas, latigazo)
def s13():
    p = "s13"; d = DUR[p]; tw = lw(p, 7, 5)
    s = BG_AMB(p, 13, (880, 480, 70))
    s += f'<rect x="300" y="880" width="30" height="860" fill="#3a2616"/><rect x="300" y="880" width="30" height="860" fill="#fff" opacity=".06"/><path d="M270 940 L360 940" stroke="#8a6a3a" stroke-width="12" stroke-linecap="round"/>'
    s += person(f"{p}h", p, 315, 1760, 1.35, "man", "front", "scared", False, shirt="#b8443a", pants="#2a2420", tint="amber")
    s += person(f"{p}f", p, 800, 1740, 1.3, "man", "side", "angry", True, old=True, shirt="#d8cfb4", pants="#4a3d30", mustache=True, tint="amber", flip=-1)
    s += f'<g id="{p}-wh">{latigo(690, 1360, 1.5, -40)}</g><path id="{p}-ck" d="M420 1280 l-70 -30 M420 1330 l-80 0 M424 1380 l-70 34" stroke="#fff3c8" stroke-width="8" stroke-linecap="round" opacity="0"/>' + WARM(.12)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + FIRE(p, 8) + ARMS(f"{p}h", 158, -158) + ARMS(f"{p}f", 0, 150)
    js += FT(f"#{p}-wh", {"rotation": -35, "svgOrigin": "790 1340"}, {"rotation": 30, "duration": .22, "ease": "power3.in", "immediateRender": False}, round(tw - .22, 3)) + TO(f"#{p}-wh", {"rotation": -35, "duration": .5, "ease": "sine.out"}, round(tw + .15, 3))
    js += FT(f"#{p}-ck", {"opacity": 0}, {"opacity": 1, "duration": .04, "immediateRender": False}, round(tw, 3)) + TO(f"#{p}-ck", {"opacity": 0, "duration": .25}, round(tw + .08, 3)) + SHAKE(p, tw, 14, 6, .045)
    js += FT(f"#{p}h-body", {"x": 0}, {"x": -10, "duration": .1, "ease": "power2.out", "immediateRender": False}, round(tw, 3)) + TO(f"#{p}h-body", {"x": 0, "duration": .4}, round(tw + .1, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 14 · le echó ají en las heridas (el ají: cuenco + escamas rojas)
def s14():
    p = "s14"; d = DUR[p]; tp = lw(p, 7, 8)
    s = defs(p, "amber") + sky(p, "amber") + f'<rect y="1300" width="1080" height="640" fill="#1c0f0a"/>' + DARK(.2) + fireflies(p, 10, 14, 1000, 1700)
    s += f'<g id="{p}-bowl"><g transform="translate(540,900)"><path d="M-230 -70 Q0 250 230 -70Z" fill="#8a4a24"/><path d="M-230 -70 Q0 -110 230 -70" stroke="#c98a52" stroke-width="10" fill="none"/><ellipse cx="0" cy="-70" rx="230" ry="26" fill="#d8321c"/>'
    s += "".join(aji(x, -88, .9, r) for x, r in ((-150, -50), (-70, 20), (10, -20), (90, 40), (160, -30), (-20, 70))) + '</g></g>'
    r_ = R(14); s += "".join(f'<circle id="{p}-pt{k}" cx="{r_.randint(300, 780)}" cy="1000" r="{r_.randint(6, 13)}" fill="{"#ff5a3a" if k % 2 else "#d8321c"}" opacity="0"/>' for k in range(26))
    html = f'<div id="{p}-t"><span>AJÍ</span></div>'; css = TITLE_CSS(f"#{p}-t", 292, 190, "#ff6a4a")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + FIRE(p, 10) + FT(f"#{p}-bowl", {"rotation": 0, "svgOrigin": "540 900"}, {"rotation": -38, "duration": .5, "ease": "power2.inOut"}, round(max(.1, tp - .3), 3)) + TIN(f"#{p}-t", tp, d - .5)
    for k in range(26): js += FT(f"#{p}-pt{k}", {"y": 0, "opacity": 0}, {"y": 520 + (k % 5) * 40, "x": -60 + (k % 7) * 20, "opacity": .95, "duration": .9, "ease": "power1.in", "immediateRender": False}, round(tp + (k % 13) * .05, 3))
    return wrap(p, s + WARM(.12), js, html, css)

# ---------------------------------------------------------------- 15 · soltó dos perros tras él
def s15():
    p = "s15"; d = DUR[p]
    sp, jp = SPEED(p, [1380, 1500, 1620, 1740], 0, d, 3)
    s = BG_AMB(p, 15, (860, 540, 80)) + sp
    s += person(f"{p}h", p, 120, 1740, 1.35, "man", "side", "scared", False, shirt="#b8443a", pants="#2a2420", tint="amber") + dog(f"{p}d0", p, -150, 1760, 1.5, 1, tint="amber") + dog(f"{p}d1", p, -420, 1710, 1.35, 1, tint="amber") + WARM(.1)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + jp + WALK(f"{p}h", 120, 800, 0, d, .38, 40, ("aL", "aR"), 14) + DOGRUN(f"{p}d0", -150, 580, .25, d, .3) + DOGRUN(f"{p}d1", -420, 330, .25, d, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · desde entonces vaga por la llanura (camino en fuga)
def s16():
    p = "s16"; d = DUR[p]
    s = BG_LLANO(p, 16, 1210, (540, 640, 130)) + path_road(1210, "#141a2a", "#232c44") + pasto(p, 1330, 61, 14, "#050c14", "#2a4a66", 90, 190, "gr2", 0, 330) + pasto(p, 1330, 62, 14, "#050c14", "#2a4a66", 90, 190, "gr3", 750, 1100)
    s += SILM(f"{p}s", p, "back")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + LLJS(p, d) + MOVE(f"{p}s", 540, 560, 0, d, 1760, 1380, 1.05, .45, "power1.out") + STEP(f"{p}s", 0, d, .8, 14, ("aL", "aR"), 9) + SILIDLE(f"{p}s", d, 3, 0)
    js += SWAY(f".{p}-gr2", 1.5, d, "200 1700") + SWAY(f".{p}-gr3", 1.5, d, "900 1700")
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · condenado a cargar esos huesos
def s17():
    p = "s17"; d = DUR[p]; tc = lw(p, 8, 8)
    s = BG_LLANO(p, 17, 1300, (200, 560, 90), "llano", ((1000, 1.2), (500, .6)), 110, ("#0d1a2a", "#03060c"), "#06101a", "#2a4a66", 2, "#7d93cf", (1280, 1400)) + SILM(f"{p}s", p, "side")
    s += "".join(f'<g id="{p}-bn{k}">{hueso(0, 0, 1.1, 40 * k - 70)}</g>' for k in range(3))
    js = CAM(p, 1.0, 1.15, 0, 0, 0, -10) + LLJS(p, d, 1.3, 1900) + PLACE(f"{p}s", 700, 1930, 1.75) + GLOW(f"{p}s", d, .6, .4) + SILIDLE(f"{p}s", d, 3, 1) + STEP(f"{p}s", 0, d, 1.0, 5, (), 5)
    js += FT(f"#{p}s-sack", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 6, "duration": .36, "ease": "sine.inOut", "yoyo": True, "repeat": max(2, int(d / .36))}, 0)
    for k in range(3): js += FT(f"#{p}-bn{k}", {"x": 380 - k * 40, "y": 1250, "opacity": 1, "rotation": 0}, {"x": 330 - k * 90, "y": 1850 + k * 25, "opacity": 0, "rotation": 160, "duration": .8, "ease": "power1.in", "immediateRender": False}, round(tc + k * .25, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · su silbido sube y baja (primer plano de la cara, arcos, FIUUU)
def s18():
    p = "s18"; d = DUR[p]; t1 = lw(p, 9, 3); t2 = lw(p, 9, 5)
    wa, ja = WAVES(p, 560, 905, lw(p, 9, 2), 5, 1, "wa", "#dfe9ff", 6, .5, 2.2, 6, .75, 62, 50)
    wb, jb = WAVES(p, 520, 905, lw(p, 9, 2) + .25, 5, -1, "wb", "#dfe9ff", 6, .5, 2.2, 6, .75, 62, 50)
    s = defs(p, "llano") + sky(p, "llano") + stars(p, 18, 110, 900) + moon(p, 860, 520, 90) + f'<rect y="1500" width="1080" height="420" fill="#04080f"/>'
    s += SILM(f"{p}s", p, "front", sack=False, shadow=False) + wa + wb
    html = f'<div id="{p}-t"><span id="{p}-w0">FIUUU…</span></div>'
    css = TITLE_CSS(f"#{p}-t", 1090, 130, "#dfe9ff") + f' #{p}-t span {{ position:absolute; left:0; right:0; }} #{p}-t {{ line-height:1.18; }}'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + PLACE(f"{p}s", 540, 2750, 3.4) + GLOW(f"{p}s", d, .6, .4) + ja + jb
    js += FT(f"#{p}-w0", {"opacity": 0, "y": 20, "scale": .8}, {"opacity": 1, "y": 0, "scale": 1.1, "duration": .25, "ease": "back.out(1.6)", "immediateRender": False}, round(t1, 3))
    js += FT(f"#{p}-w0", {"scale": 1.1}, {"scale": 1.32, "duration": .22, "ease": "back.out(2)", "yoyo": True, "repeat": 1, "immediateRender": False}, round(t2, 3)) + TO(f"#{p}-w0", {"opacity": 0, "duration": .3}, round(d - .5, 3))
    js += FT(f"#{p}s-mouth", {"scale": 1, "svgOrigin": "0 -544"}, {"scale": 1.5, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": 3, "immediateRender": False}, round(t1, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 19 · como un lamento que no termina (cintas de sonido sobre la llanura)
def s19():
    p = "s19"; d = DUR[p]
    def rib(y, amp, ph):
        d_ = f"M-200 {y} " + "".join(f"Q{-120 + k * 160} {y + (amp if (k + ph) % 2 else -amp)} {-40 + k * 160} {y} " for k in range(9))
        return f'<path class="{p}-rb" d="{d_}" fill="none" stroke="#dfe9ff" stroke-width="7" stroke-linecap="round" opacity=".55"/>'
    s = BG_LLANO(p, 19, 1260, (200, 560, 100)) + "".join(rib(700 + k * 95, 30 + k * 26, k) for k in range(3))
    s += MV(f"{p}s", silbon(f"{p}s", p, 0, 0, 1.0, -1, None, "side", 124, False, True, True, True))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -8) + LLJS(p, d) + PLACE(f"{p}s", 880, 1330, .42) + GLOW(f"{p}s", d, .6, .4)
    js += FT(f".{p}-rb", {"x": -160, "opacity": .2}, {"x": 160, "opacity": .75, "duration": d, "ease": "sine.inOut", "stagger": .15}, 0) + FT(f".{p}-rb", {"scaleY": .55, "svgOrigin": "540 800"}, {"scaleY": 1.5, "duration": d / 2, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "stagger": .1}, 0)
    return wrap(p, s, js)


# ---------------------------------------------------------------- 20 · cuando suena lejos, el Silbón está cerca
def s20():
    p = "s20"; d = DUR[p]; tl = lw(p, 10, 2); tc = lw(p, 10, 5)
    wv, jw = WAVES(p, 830, 1245, tl - .2, 4, -1, "wv", "#dfe9ff", 4, .6, 2.2, 3.4, .5, 55, 30)
    s = BG_LLANO(p, 20, 1240, (200, 800, 100)) + SILM(f"{p}s", p, "front") + wv
    s += person(f"{p}a", p, 290, 1740, 1.25, "man", "back", "calm", True, shirt="#a89a74", pants="#3a322c", tint="night")
    html = f'<div id="{p}-t"><span id="{p}-w0">SUENA LEJOS</span><span id="{p}-w1" class="b">ESTÁ CERCA</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 112, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-w1 {{ color:#ff6a4a; }}'
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 830, 1290, .3) + MOVE(f"{p}s", 830, 650, tc, tc + .9, 1290, 1700, .3, 1.0, "power3.in") + jw + SILIDLE(f"{p}s", d) + GLOW(f"{p}s", d, .5, .3)
    js += FT(f"#{p}-w0", {"opacity": 0, "y": 18}, {"opacity": 1, "y": 0, "duration": .4, "ease": "power2.out", "immediateRender": False}, round(tl, 3)) + FT(f"#{p}-w1", {"opacity": 0, "scale": .8, "y": 18}, {"opacity": 1, "scale": 1, "y": 0, "duration": .35, "ease": "back.out(1.7)", "immediateRender": False}, round(tc, 3)) + TO(f"#{p}-t", {"opacity": 0, "duration": .3}, d - .5)
    js += FT(f"#{p}a-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 6, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.6))}, 0) + SHAKE(p, tc + .8, 10, 6, .045)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · y cuando suena cerca, está lejos
def s21():
    p = "s21"; d = DUR[p]; tn = lw(p, 10, 9); tf = lw(p, 10, 11)
    wv, jw = WAVES(p, 560, 1180, .05, 5, 1, "wv", "#e8f0ff", 7, .35, 1.8, 9, .8, 60, 40)
    s = BG_LLANO(p, 21, 1240, (880, 800, 100)) + SILM(f"{p}s", p, "front") + wv
    s += person(f"{p}a", p, 260, 1740, 1.25, "man", "back", "scared", True, shirt="#a89a74", pants="#3a322c", tint="night")
    html = f'<div id="{p}-t"><span id="{p}-w0">SUENA CERCA</span><span id="{p}-w1" class="b">ESTÁ LEJOS</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 112, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-w1 {{ color:#8ec0ff; }}'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 690, 1760, 1.25) + MOVE(f"{p}s", 690, 850, tf - .1, tf + .8, 1760, 1295, 1.25, .26, "power2.inOut") + jw + SILIDLE(f"{p}s", d) + GLOW(f"{p}s", d, .5, .3)
    js += FT(f"#{p}-w0", {"opacity": 0, "y": 18}, {"opacity": 1, "y": 0, "duration": .4, "ease": "power2.out", "immediateRender": False}, round(max(.55, tn), 3)) + FT(f"#{p}-w1", {"opacity": 0, "scale": .8, "y": 18}, {"opacity": 1, "scale": 1, "y": 0, "duration": .35, "ease": "back.out(1.7)", "immediateRender": False}, round(tf, 3))
    js += FT(f"#{p}a-body", {"y": 0}, {"y": -5, "duration": .28, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(tf / .28))}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 22 · busca a borrachos y mujeriegos
def s22():
    p = "s22"; d = DUR[p]
    s = BG_LLANO(p, 22, 1240, (200, 820, 90)) + rancho(p, 790, 1262, .5, True)
    s += person(f"{p}a", p, 520, 1760, 1.4, "man", "side", "laugh", True, shirt="#c9a46a", pants="#3a322c", tint="night", hold=botella(56, -176, .8, -30))
    html = f'<div id="{p}-t"><span id="{p}-w0">BORRACHOS</span><span id="{p}-w1" class="b">MUJERIEGOS</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 112, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-w1 {{ color:#ffcf6e; }}'
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + WALK(f"{p}a", 400, 620, 0, d, .9, 12, ("aL",), 8) + ARMS(f"{p}a", 0, 0)
    js += FT(f"#{p}a-body", {"rotation": -9, "svgOrigin": "0 0"}, {"rotation": 9, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9))}, 0)
    js += FT(f"#{p}-w0", {"opacity": 0, "y": 18}, {"opacity": 1, "y": 0, "duration": .4, "ease": "power2.out", "immediateRender": False}, round(lw(p, 11, 2), 3)) + FT(f"#{p}-w1", {"opacity": 0, "scale": .8, "y": 18}, {"opacity": 1, "scale": 1, "y": 0, "duration": .35, "ease": "back.out(1.7)", "immediateRender": False}, round(lw(p, 11, 3), 3)) + TO(f"#{p}-t", {"opacity": 0, "duration": .3}, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 23 · y a quien camina solo de noche
def s23():
    p = "s23"; d = DUR[p]
    s = BG_LLANO(p, 23, 1210, (540, 640, 130)) + path_road(1210, "#141a2a", "#232c44")
    s += f'<g id="{p}-ey"><circle cx="840" cy="1232" r="14" fill="#dfe9ff" opacity=".3"/><circle cx="868" cy="1232" r="14" fill="#dfe9ff" opacity=".3"/><ellipse cx="840" cy="1232" rx="6" ry="3.4" fill="#eef6ff"/><ellipse cx="868" cy="1232" rx="6" ry="3.4" fill="#eef6ff"/></g>'
    s += MV(f"{p}a", person(f"{p}a", p, 0, 0, 1.0, "man", "back", "calm", True, shirt="#a89a74", pants="#3a322c", tint="night", hold=lantern(f"{p}a", p, 56, -92, 1.1)))
    html = f'<div id="{p}-t"><span>SOLO DE NOCHE</span></div>'; css = TITLE_CSS(f"#{p}-t", 292, 104, "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + LLJS(p, d) + MOVE(f"{p}a", 520, 555, 0, d, 1760, 1380, 1.2, .55, "power1.out") + STEP(f"{p}a", 0, d, .8, 14, ("aL", "aR"), 8) + FT(f"#{p}a-lamp", {"opacity": .75}, {"opacity": 1, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .2)}, 0)
    js += FT(f"#{p}-ey", {"opacity": 0}, {"opacity": 1, "duration": .3}, round(d * .5, 3)) + FT(f"#{p}-t", {"opacity": 0, "scale": .9, "y": 16}, {"opacity": 1, "scale": 1, "y": 0, "duration": .5, "ease": "back.out(1.6)"}, round(lw(p, 11, 7) - .1 + .3, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · primero los perros aúllan
def s24():
    p = "s24"; d = DUR[p]; th = lw(p, 12, 3)
    DK = dict(col="#0b0e17", dk="#05070c", belly="#161c2e")
    s = BG_LLANO(p, 24, 1250, (540, 1120, 190), "llano", ((90, 1.0), (1000, 1.1)), 130, ("#0d1a2a", "#03060c"), "#06101a", "#2a4a66", 2) + dog(f"{p}d0", p, 330, 1330, 1.9, 1, **DK) + dog(f"{p}d1", p, 770, 1300, 1.6, -1, **DK) + dog(f"{p}d2", p, 540, 1480, 2.3, 1, **DK)
    html = f'<div id="{p}-t"><span>AUUUU…</span></div>'; css = TITLE_CSS(f"#{p}-t", 292, 130, "#dfe9ff")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d)
    for k in range(3):
        js += SET(f"#{p}d{k}-head", {"rotation": 0, "svgOrigin": "0 0"}, 0) + FT(f"#{p}d{k}-head", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -58, "duration": .35, "ease": "back.out(1.4)", "immediateRender": False}, round(th - .2 + k * .12, 3))
        js += FT(f"#{p}d{k}-head", {"y": 0}, {"y": -8, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, round(th + .3, 3)) + FT(f"#{p}d{k}-tail", {"rotation": -6, "svgOrigin": "0 0"}, {"rotation": 6, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0)
    js += TIN(f"#{p}-t", th, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 25 · luego los caballos se encabritan
def s25():
    p = "s25"; d = DUR[p]; tr = lw(p, 12, 8)
    s = BG_LLANO(p, 25, 1250, (560, 1150, 170), "llano", ((1000, 1.1), (520, .55)), 120, ("#0d1a2a", "#03060c"), "#06101a", "#2a4a66", 2)
    s += MV(f"{p}h0", caballo(f"{p}h0", p, 0, 0, 1.0, 1, None, hat=False, eye="#ffffff")) + MV(f"{p}h1", caballo(f"{p}h1", p, 0, 0, .8, -1, None, hat=False, eye="#ffffff"))
    html = f'<div id="{p}-t"><span>¡SE ENCABRITAN!</span></div>'; css = TITLE_CSS(f"#{p}-t", 292, 100, "#f6f1de")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}h0", 400, 1700, 1.0) + PLACE(f"{p}h1", 800, 1620, .85)
    for k, t in ((0, tr - .3), (1, tr + .1)):
        js += FT(f"#{p}h{k}-bob", {"rotation": 0, "svgOrigin": "-110 -140"}, {"rotation": -34, "duration": .4, "ease": "power2.out", "immediateRender": False}, round(t, 3)) + TO(f"#{p}h{k}-bob", {"rotation": -26, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, round(t + .4, 3))
        for leg in ("lf1", "lf2"): js += FT(f"#{p}h{k}-{leg}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 58 if leg == "lf1" else 36, "duration": .4, "ease": "power2.out", "immediateRender": False}, round(t, 3))
        js += FT(f"#{p}h{k}-tail", {"rotation": -10, "svgOrigin": "0 0"}, {"rotation": 14, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, round(t, 3))
    js += TIN(f"#{p}-t", tr - .2, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · y entre silbidos… (arcos y la silueta que se acerca)
def s26():
    p = "s26"; d = DUR[p]
    wa, ja = WAVES(p, 560, 1180, .05, 5, 1, "wa", "#dfe9ff", 6, .45, 2.0, 8, .75, 60, 40)
    wb, jb = WAVES(p, 520, 1180, .25, 5, -1, "wb", "#dfe9ff", 6, .45, 2.0, 8, .75, 60, 40)
    s = BG_LLANO(p, 26, 1240, (800, 520, 90)) + SILM(f"{p}s", p, "front") + wa + wb
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + LLJS(p, d) + MOVE(f"{p}s", 540, 540, 0, d, 1320, 1700, .3, 1.0, "power2.in") + SILIDLE(f"{p}s", d) + GLOW(f"{p}s", d, .5, .3) + ja + jb
    return wrap(p, s, js)

# ---------------------------------------------------------------- 27 · el golpeteo seco de los huesos (CLAC… CLAC…)
def s27():
    p = "s27"; d = DUR[p]; t1 = lw(p, 13, 6); t2 = lw(p, 13, 10)
    s = defs(p, "dark") + sky(p, "dark") + stars(p, 27, 90, 900) + moon(p, 840, 520, 90) + f'<rect y="1500" width="1080" height="420" fill="#04080f"/>'
    s += f'<path d="M540 -80 L540 790" stroke="#2a2014" stroke-width="16"/>' + costal(f"{p}k", p, 540, 790, 3.0, 1)
    s += "".join(f'<g id="{p}-im{k}" opacity="0"><path d="M{x} {y} l{dx} {dy} M{x} {y + 30} l{dx} {dy + 30} M{x} {y - 30} l{dx} {dy - 30}" stroke="#fff3c8" stroke-width="9" stroke-linecap="round"/></g>' for k, (x, y, dx, dy) in enumerate(((330, 700, -70, -20), (790, 740, 70, -20), (360, 640, -60, -40), (760, 600, 60, -40))))
    html = f'<div id="{p}-t"><span id="{p}-w0">CLAC…</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 150, "#f6f1de") + f' #{p}-t span {{ position:absolute; left:0; right:0; }} #{p}-t {{ line-height:1.18; }}'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FT(f"#{p}k", {"rotation": -2, "svgOrigin": "0 0"}, {"rotation": 2, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0)
    for k, t in enumerate((t1, t1 + .3, t2, t2 + .3)):
        js += FT(f"#{p}k", {"x": 0}, {"x": -14 if k % 2 else 14, "duration": .06, "ease": "none", "yoyo": True, "repeat": 3, "immediateRender": False}, round(t, 3))
        js += FT(f"#{p}-im{k}", {"opacity": 0}, {"opacity": 1, "duration": .04, "immediateRender": False}, round(t, 3)) + TO(f"#{p}-im{k}", {"opacity": 0, "duration": .2}, round(t + .07, 3))
    js += FT(f"#{p}-w0", {"opacity": 0, "scale": .8}, {"opacity": 1, "scale": 1.05, "duration": .25, "ease": "back.out(1.8)", "immediateRender": False}, round(t1, 3)) + TO(f"#{p}-w0", {"opacity": 0, "duration": .15}, round(t2 - .3, 3))
    js += FT(f"#{p}-w0", {"opacity": 0, "scale": .8}, {"opacity": 1, "scale": 1.12, "duration": .25, "ease": "back.out(1.8)", "immediateRender": False}, round(t2, 3)) + TO(f"#{p}-w0", {"opacity": 0, "duration": .3}, round(d - .5, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · solo teme a dos cosas (el Silbón se encoge; dos íconos)
def s28():
    p = "s28"; d = DUR[p]; ti = lw(p, 14, 5)
    ic = lambda k, x, inner: f'<g id="{p}-ic{k}" opacity="0"><g transform="translate({x},560)"><circle r="130" fill="#0b1426" stroke="#dfe9ff" stroke-width="6" opacity=".95"/>{inner}</g></g>'
    s = BG_LLANO(p, 28, 1240, (540, 700, 110)) + SILM(f"{p}s", p, "front") + ic(0, 280, aji(0, -10, 1.7, -30)) + ic(1, 800, dog(f"{p}ic", p, -50, 56, 1.15, 1))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 540, 1750, 1.15) + MOVE(f"{p}s", 540, 540, .5, d, 1750, 1790, 1.15, .95, "power2.out") + GLOW(f"{p}s", d, .5, .3) + SILIDLE(f"{p}s", d, 1.2, 3)
    js += SET(f"#{p}s-aL", {"rotation": 0, "svgOrigin": "0 0"}, 0) + FT(f"#{p}s-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -140, "duration": .35, "ease": "power2.out", "immediateRender": False}, round(ti, 3)) + FT(f"#{p}s-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 140, "duration": .35, "ease": "power2.out", "immediateRender": False}, round(ti, 3))
    for k in range(2): js += FT(f"#{p}-ic{k}", {"opacity": 0, "scale": .6, "svgOrigin": f"{280 + 520 * k} 560"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "back.out(1.6)", "immediateRender": False}, round(ti + k * .28, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 29 · el ají picante
def s29():
    p = "s29"; d = DUR[p]; ta = lw(p, 14, 8)
    s = BG_LLANO(p, 29, 1240, (200, 560, 90)) + f'<circle id="{p}-gl" cx="540" cy="1120" r="420" fill="#d8321c" opacity=".25" filter="url(#{p}-blur)"/>' + f'<g id="{p}-aj">{aji(540, 1150, 3.6, -22)}</g>'
    s += SILM(f"{p}s", p, "front", flip=1)
    html = f'<div id="{p}-t"><span>EL AJÍ</span><span class="b">PICANTE</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 130, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#ff5a3a; }}'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 880, 1740, .9) + MOVE(f"{p}s", 880, 1010, ta, d, 1740, 1760, .9, .7, "power2.out") + PULSE(f"#{p}-gl", d, .12, .5)
    js += SET(f"#{p}s-aL", {"rotation": 0, "svgOrigin": "0 0"}, 0) + FT(f"#{p}s-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -145, "duration": .3, "ease": "power2.out", "immediateRender": False}, round(ta, 3)) + FT(f"#{p}s-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 145, "duration": .3, "ease": "power2.out", "immediateRender": False}, round(ta, 3))
    js += FT(f"#{p}-aj", {"opacity": 0, "scale": .5, "svgOrigin": "540 1150"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "back.out(1.6)", "immediateRender": False}, round(ta - .15, 3)) + FT(f"#{p}-aj", {"rotation": -4, "svgOrigin": "540 1150"}, {"rotation": 4, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .7))}, round(ta + .4, 3)) + GLOW(f"{p}s", d, .6, .3) + TIN(f"#{p}-t", max(.5, ta - .1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · y los perros
def s30():
    p = "s30"; d = DUR[p]
    DK = dict(col="#b98550", dk="#6f4a2a", belly="#e8cfa4")
    s = BG_LLANO(p, 30, 1240, (200, 560, 90)) + dog(f"{p}d", p, 260, 1700, 2.1, 1, **DK, tint="night") + SILM(f"{p}s", p, "front")
    html = f'<div id="{p}-t"><span>Y LOS PERROS</span></div>'; css = TITLE_CSS(f"#{p}-t", 292, 110, "#f6f1de")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 800, 1720, 1.0) + MOVE(f"{p}s", 800, 1120, 0, d, 1720, 1560, 1.0, .5, "power2.in") + GLOW(f"{p}s", d, .5, .3) + DOG(f"{p}d", d, .1, 12) + TIN(f"#{p}-t", 0, d - .4)
    js += FT(f"#{p}d-head", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -16, "duration": .18, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .18))}, 0) + SET(f"#{p}s-aL", {"rotation": 0, "svgOrigin": "0 0"}, 0) + FT(f"#{p}s-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -140, "duration": .3, "ease": "power2.out", "immediateRender": False}, .3) + FT(f"#{p}s-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 140, "duration": .3, "ease": "power2.out", "immediateRender": False}, .3)
    return wrap(p, s, js, html, css)


# ---------------------------------------------------------------- 31 · tarjeta «MINIHISTORIA»
def s31():
    p = "s31"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + DARK(.25)
    s += f'<path d="M540 -60 L540 {820 - 150}" stroke="#2a1e14" stroke-width="7"/>' + lantern(f"{p}l", p, 540, 820, 5.4)
    s += fireflies(p, 12, 41, 900, 1700) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'
    css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FIRE(p, 12) + FT(f"#{p}l-lamp", {"opacity": .8}, {"opacity": 1, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .22)}, 0)
    js += FT(f"#{p}l-lamp", {"rotation": -3, "svgOrigin": "540 -60"}, {"rotation": 3, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "power2.out"}, .15)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .4, "ease": "back.out(1.5)"}, .05) + TO(f"#{p}-title", {"opacity": 0, "duration": .25}, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 32 · un hato de Casanare
def s32():
    p = "s32"; d = DUR[p]
    s = BG_AMB(p, 32, (880, 500, 80), ((70, .8), (1010, .9))) + rancho(p, 540, 1430, 1.25, True) + fence(-20, 1100, 1585, "#3a2616", 90, 52)
    s += cow(f"{p}c0", p, 230, 1700, .75, 1, tint="amber") + cow(f"{p}c1", p, 870, 1740, .8, -1, tint="amber") + WARM(.1)
    html = f'<div id="{p}-lab">HATO DE CASANARE</div>'; css = TITLE_CSS(f"#{p}-lab", 300, 100, "#ffd27a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + LLJS(p, d) + FIRE(p, 12) + COW(f"{p}c0", d) + COW(f"{p}c1", d, .8) + FT(f"#{p}-lab", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": .5, "ease": "power2.out"}, .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · un vaquero se burlaba del Silbón
def s33():
    p = "s33"; d = DUR[p]; tm = lw(p, 15, 10)
    s = BG_AMB(p, 33, (200, 520, 80), ((1000, 1.0), (540, .5))) + rancho(p, 800, 1285, .55, True)
    s += person(f"{p}v", p, 480, 1780, 1.6, "man", "front", "laugh", True, shirt="#e8dcc0", vest="#6a3a2a", mustache=True, tint="amber") + WARM(.1)
    s += "".join(f'<text class="{p}-ja" x="{x}" y="{y}" font-family="Oswald" font-weight="700" font-size="{sz}" fill="#ffd27a" text-anchor="middle" opacity="0">JA</text>' for x, y, sz in ((250, 1180, 96), (760, 1100, 120), (880, 1290, 84)))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + FIRE(p, 8) + ARMS(f"{p}v", 55, -150) + FLOATUP(f".{p}-ja", max(.1, tm - .3), -240, 0, 1.6, .25, 10, (.7, 1.1))
    js += FT(f"#{p}v-body", {"y": 0}, {"y": -10, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .22))}, 0) + FT(f"#{p}v-head", {"rotation": -9, "svgOrigin": "0 40"}, {"rotation": 9, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .3))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · volviendo de una fiesta (a caballo, con música a lo lejos)
def s34():
    p = "s34"; d = DUR[p]
    HC = dict(col="#3a2412", rim="#c98a4a")
    s = BG_AMB(p, 34, (860, 540, 80), ((100, .8), (1010, .9))) + rancho(p, 190, 1275, .45, True) + notes(p, 190, 1060, 5, "nt", "#ffe9a8", .8)
    s += MV(f"{p}h", caballo(f"{p}h", p, 0, 0, 1.05, 1, "amber", hat=False, extra=vaquero_jinete(i=f"{p}h"), **HC)) + WARM(.1)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + FIRE(p, 8) + PLACE(f"{p}h", 560, 1700, 1.0) + GALLOP(f"{p}h", 560, 560, 0, d, .7, 22, 0, 8, 6, "none", True, False) + PAR(p, "gr", 0, -420) + PAR(p, "far", 0, -80)
    js += FLOATUP(f".{p}-nt", 0, -170, 0, 2.2, .35, 6, (.7, 1.1))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 35 · oyó un silbido muy lejano
def s35():
    p = "s35"; d = DUR[p]
    wv, jw = WAVES(p, 960, 1245, lw(p, 16, 8), 4, -1, "wv", "#ffd9a0", 4, .6, 2.4, 3.4, .55, 55, 30)
    s = BG_AMB(p, 35, (200, 520, 80)) + wv + person(f"{p}v", p, 400, 1340, 2.0, "man", "side", "surprised", True, shirt="#e8dcc0", vest="#6a3a2a", mustache=True, tint="amber") + WARM(.1)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + FIRE(p, 8) + ARMS(f"{p}v", 4, -8) + jw + FT(f"#{p}v-head", {"rotation": -3, "svgOrigin": "0 40"}, {"rotation": 6, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.0))}, 0)
    js += BLINK(f"{p}v", [lw(p, 16, 9), lw(p, 16, 10) + .6], 0, -2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · se rió y le silbó de vuelta
def s36():
    p = "s36"; d = DUR[p]; ts = lw(p, 17, 4)
    wv, jw = WAVES(p, 620, 800, ts, 5, 1, "wv", "#ffd9a0", 6, .4, 1.8, 7, .8, 60, 40)
    s = BG_AMB(p, 36, (860, 540, 80)) + person(f"{p}v", p, 480, 1340, 2.0, "man", "side", "laugh", True, shirt="#e8dcc0", vest="#6a3a2a", mustache=True, tint="amber") + wv + WARM(.1)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + FIRE(p, 8) + ARMS(f"{p}v", 4, -8) + jw
    js += FT(f"#{p}v-body", {"y": 0}, {"y": -10, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(ts / .2))}, 0) + FT(f"#{p}v-head", {"rotation": -7, "svgOrigin": "0 40"}, {"rotation": 7, "duration": .24, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .24))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · el caballo se paró temblando
def s37():
    p = "s37"; d = DUR[p]; tp = lw(p, 18, 3)
    HC = dict(col="#3a2412", rim="#c98a4a")
    s = BG_AMB(p, 37, (860, 540, 80), ((100, .8), (1010, .9)))
    s += MV(f"{p}h", caballo(f"{p}h", p, 0, 0, 1.15, 1, "amber", hat=False, eye="#ffffff", extra=vaquero_jinete(i=f"{p}h"), **HC)) + WARM(.1)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + FIRE(p, 8) + PLACE(f"{p}h", 540, 1700, 1.0) + GALLOP(f"{p}h", 540, 540, 0, tp, .7, 22, 0, 8, 6, "none", True, False)
    js += FT(f"#{p}h-bob", {"x": -5}, {"x": 5, "duration": .05, "ease": "none", "yoyo": True, "repeat": int((d - tp) / .05), "immediateRender": False}, round(tp, 3))
    js += FT(f"#{p}h-head", {"rotation": -3, "svgOrigin": "0 0"}, {"rotation": 3, "duration": .08, "yoyo": True, "repeat": int((d - tp) / .08), "immediateRender": False}, round(tp, 3)) + FT(f"#{p}h-vh", {"rotation": 0, "svgOrigin": "14 -440"}, {"rotation": 10, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9))}, round(tp, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 38 · y el silbido sonó junto a su oreja
def s38():
    p = "s38"; d = DUR[p]; tj = lw(p, 18, 9); ts_ = lw(p, 18, 7)
    wv, jw = WAVES(p, 760, 790, ts_, 5, -1, "wv", "#ffd9a0", 7, .35, 1.6, 9, .85, 62, 50)
    s = defs(p, "amber") + sky(p, "amber") + stars(p, 38, 80, 900) + DARK(.3)
    s += person(f"{p}v", p, 330, 1340, 2.0, "man", "side", "scared", True, shirt="#e8dcc0", vest="#6a3a2a", mustache=True, tint="amber")
    s += f'<g id="{p}-sb">' + sombrero(f"{p}hs", p, 880, 600, 1.0, 1, None, "#06080e", SB_RIM, SB_BAND, 190) + f'<g id="{p}-eyes">' + "".join(f'<circle cx="{x}" cy="710" r="24" fill="#cfe3ff" opacity=".28"/><ellipse cx="{x}" cy="710" rx="14" ry="8" fill="#eef6ff"/>' for x in (840, 920)) + '</g></g>'
    s += wv + WARM(.08)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + ARMS(f"{p}v", 4, -8) + jw
    js += FT(f"#{p}-sb", {"x": 90, "opacity": 0}, {"x": 0, "opacity": 1, "duration": .6, "ease": "power2.out", "immediateRender": False}, round(max(.1, ts_ - .3), 3)) + FT(f"#{p}-eyes", {"opacity": .6}, {"opacity": 1, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .3)}, 0)
    js += SHAKE(p, tj, 18, 8, .05) + FT(f"#{p}v-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 4, "duration": .1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .1))}, round(tj, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · al amanecer, el caballo llegó solo
def s39():
    p = "s39"; d = DUR[p]
    HC = dict(col="#3a2412", rim="#c98a4a")
    s = BG_LLANO(p, 39, 1250, None, "dawn", ((1010, .9), (560, .5), (110, .7)), 0, ("#6a7a60", "#243020"), "#3a4a50", "#e8c090", 3, "#fbe6c4", (1220, 1340), sun(p, 360, 1195, 90), "#f6d9b0")
    s += rancho(p, 230, 1300, .75, True, "#e8d8b8", "#8a6a3a") + person(f"{p}w", p, 400, 1730, 1.25, "woman", "side", "surprised", False, old=True, hairstyle="bun", apron="#d9c9a8", skirt="#5a3a4a", tint="dawn")
    s += MV(f"{p}h", caballo(f"{p}h", p, 0, 0, 1.0, -1, "dawn", hat=False, extra=silla(8, -282), **HC))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + GALLOP(f"{p}h", 1400, 760, 0, d, .95, 16, 1700, 6, 5, "power1.out", True, False) + FT(f"#{p}w-head", {"rotation": -3, "svgOrigin": "0 40"}, {"rotation": 4, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.2))}, 0)
    js += ARMS(f"{p}w", -10, 14)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 40 · con un hueso tibio en la silla
def s40():
    p = "s40"; d = DUR[p]
    s = defs(p, "dawn") + sky(p, "dawn") + wisps(p, 40, [300, 480], "#fbe6c4", .25) + f'<rect y="1360" width="1080" height="560" fill="#3a2412"/><rect y="1360" width="1080" height="14" fill="#c98a4a" opacity=".5"/>'
    s += f'<g transform="translate(540,1420) scale(3.4)">{silla(0, 0, 1.0)}</g>' + hueso(540, 1190, 2.2, -6, "#f4ecd2") + smoke(p, 540, 1130, 6, "smk", "#fff3d8", 10, .6)
    html = f'<div id="{p}-t"><span>HUESO</span><span class="b">TIBIO</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 130, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#ffb36a; }}'
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + FLOATUP(f".{p}-smk", .2, -260, 0, 2.2, .4, 5, (.8, 1.3)) + TIN(f"#{p}-t", .6, d - .5) + FT(f".{p}-wisp", {"x": -40}, {"x": 40, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 41 · ¿qué tan lejos crees que está? (POV)
def s41():
    p = "s41"; d = DUR[p]; tt = lw(p, 20, 9)
    wv, jw = WAVES(p, 700, 1235, .6, 7, -1, "wv", "#dfe9ff", 5, .7, 3.2, 14, .6, 55, 30)
    s = BG_LLANO(p, 41, 1230, (300, 800, 110)) + path_road(1230, "#141a2a", "#232c44") + SILM(f"{p}s", p, "front") + wv
    s += person(f"{p}a", p, 330, 1780, 1.3, "man", "back", "calm", True, shirt="#a89a74", pants="#3a322c", tint="night")
    html = f'<div id="{p}-t"><span>¿QUÉ TAN LEJOS</span><span class="b">ESTÁ?</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 112, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#ff6a4a; }}'
    js = CAM(p, 1.0, 1.18, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 700, 1262, .22) + GLOW(f"{p}s", d, .5, .3) + jw + TIN(f"#{p}-t", max(.6, tt + .2), d - .5)
    js += FT(f"#{p}a-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 6, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.6))}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 42 · tarjeta final
def s42():
    p = "s42"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 42, 90, 1000) + hills(p, 1500, "#070b18", 5, 60) + f'<rect y="1500" width="1080" height="420" fill="#04060d"/>' + fog(p, [1500, 1680], .2)
    s += BADGE(p, 540, 654, .36)
    html = (f'<div id="{p}-top"><span>¿QUÉ TAN LEJOS ESTÁ?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Colombia</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 76, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:38px; font-weight:400; letter-spacing:.24em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FOG(p)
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


