#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'La Candileja' (9:16, episodio 7: ~95 s, con minihistoria).  Uso: python3 tools/build.py [--audio] [--force]"""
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
SCENE_DEF = [("s01",0,0),("s02",0,W(0,14)),("s03",1,0),("s04",2,0),("s05",2,W(2,6)),("s06",3,0),("s07",4,0),("s08",4,W(4,5)),("s09",4,W(4,10)),
             ("s10",5,W(5,3)),("s11",5,W(5,4)),("s12",5,W(5,6)),("s13",6,0),("s14",6,W(6,5)),("s15",7,0),("s16",7,W(7,6)),("s17",8,0),("s18",8,W(8,5)),("s19",8,W(8,10)),
             ("s20",9,0),("s21",9,W(9,5)),("s22",10,0),("s23",11,0),("s24",11,W(11,4)),("s25",11,W(11,11)),("s26",12,0),("s27",12,W(12,4)),("s28",13,0),("s29",13,W(13,8)),
             ("s30",13,AFT(13,.45)),("s31",14,W(14,4)),("s32",14,W(14,7)),("s33",15,0),("s34",15,W(15,9)),("s35",15,W(15,12)),("s36",16,0),("s37",17,0),("s38",17,W(17,5)),
             ("s39",18,0),("s40",18,W(18,6)),("s41",19,0),("s42",20,0)]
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





# ---------------------------------------------------------------- helpers propios de La Candileja (episodio 7)
def T(p, l, k, off=0.0): return round(max(.05, lw(p, l, k) + off), 3)        # instante de la palabra k de la línea l, relativo a la escena (mínimo .05)

def BG_CAMPO(p, seed=3, horizon=1190, moon_xy=(820, 520, 92), pal="night", stars_n=110, fogy=(1160, 1310), mount=("#0a1228", "#27407a", "#0e1a38", "#32508f"), hills_col="#08122a",
             gnd=("#0e1d2c", "#04080e"), col="#06101a", rim="#2a4a66", rows=3, wisp="#7d93cf", fogc="#9fb4d8", extra=""):
    """campo colombiano de noche: cordillera (.far), colinas, suelo en degradado hasta y=1920, niebla y pasto en filas (.gr). Para dusk/amber/dawn cambia las paletas."""
    s = defs(p, pal) + sky(p, pal) + (stars(p, seed, stars_n, 920) if stars_n else "")
    if moon_xy: s += moon(p, *moon_xy)
    s += wisps(p, seed + 9, [260, 430, 610, 790], wisp, .14) + extra
    s += f'<g class="{p}-far">' + mountains(p, horizon - 40, [(mount[0], 300, mount[1]), (mount[2], 210, mount[3])]) + hills(p, horizon, hills_col, seed + 2, 50) + '</g>'
    s += (f'<defs><linearGradient id="{p}-gnd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{gnd[0]}"/><stop offset="1" stop-color="{gnd[1]}"/></linearGradient></defs>'
          f'<rect y="{horizon - 4}" width="1080" height="{1930 - horizon}" fill="url(#{p}-gnd)"/>') + fog(p, list(fogy), .2, fogc)
    for q in range(rows):
        yy = horizon + 50 + q * 150 + q * q * 20
        s += pasto(p, yy, seed + 20 + q, 18 + q * 4, col, rim, 40 + q * 36, 90 + q * 70, "gr")
    return s

DUSK = dict(pal="dusk", mount=("#4a2a4a", "#c06a5a", "#5a3050", "#d98a60"), hills_col="#2a1a30", gnd=("#3a2438", "#120a12"), col="#2a1a2c", rim="#b0644a", wisp="#f6c89a", fogc="#f6c89a")
AMBR = dict(pal="amber", mount=("#2a1812", "#8a5a32", "#1c100c", "#9a6a3a"), hills_col="#1c100c", gnd=("#2a1a10", "#0c0604"), col="#140a06", rim="#b5753a", wisp="#e8c8a0", fogc="#e8c8a0")
DAWN = dict(pal="dawn", mount=("#6a8a94", "#b8d0d0", "#4a7a64", "#9cc8a8"), hills_col="#3a6a54", gnd=("#6a7a60", "#243020"), col="#2a4a38", rim="#e8c090", wisp="#fbe6c4", fogc="#f6d9b0")

def CPJS(p, d, gr=1.6, y=1700):
    """movimiento de fondo del campo: cirros que derivan, pasto que se mece y niebla"""
    return FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + SWAY(f".{p}-gr", gr, d * .9, f"540 {y}") + FOG(p, 140)

def FLK(sel, d, lo=.7, hi=1.0, per=.12, seed=1, t0=0.0):
    """parpadeo irregular (fuego, luz de vela): opacidad pseudo-aleatoria FIJA (sin random())"""
    r = R(seed); n = max(2, int(d / per))
    kf = [{"opacity": round(r.uniform(lo, hi), 2), "duration": per, "ease": "none"} for _ in range(n)]
    return TO(sel, {"keyframes": kf}, round(t0, 3))

def LLM(i, p, face=None, eyes="closed", mouth="calm", r_glow=340, glow=True, pool=None):
    """la Candileja en un envoltorio movible (MV): dibujada en (0,0) a escala 1; colócala con MOVE/PLACE. pool=(dy, rx, ry): charco de luz sobre el suelo, dentro del envoltorio"""
    pl = luz_suelo(p, 0, pool[0], pool[1], pool[2], f"{i}lz") if pool else ""
    return MV(i, pl + llama(i, p, 0, 0, 1.0, 1, face, eyes, mouth, glow, r_glow))

def FLAME(i, d, t0=0.0, amp=1.0, per=.27, glow_lo=.78):
    """las capas de la llama oscilan (alto/ancho), las lenguas se mecen y el resplandor titila"""
    n = lambda q: max(1, int(d / q))
    js = FT(f"#{i}-fa", {"scaleY": 1, "scaleX": 1, "transformOrigin": "50% 100%"}, {"scaleY": 1 + .08 * amp, "scaleX": 1 - .04 * amp, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": n(per)}, t0)
    js += FT(f"#{i}-fb", {"scaleY": 1, "scaleX": 1, "transformOrigin": "50% 100%"}, {"scaleY": 1 + .1 * amp, "scaleX": 1 - .05 * amp, "duration": per * .8, "ease": "sine.inOut", "yoyo": True, "repeat": n(per * .8)}, t0 + .06)
    js += FT(f"#{i}-fc", {"scaleY": 1, "scaleX": 1, "transformOrigin": "50% 100%"}, {"scaleY": 1 + .12 * amp, "scaleX": 1 - .06 * amp, "duration": per * .62, "ease": "sine.inOut", "yoyo": True, "repeat": n(per * .62)}, t0 + .1)
    js += FT(f"#{i}-tl", {"rotation": -6 * amp, "transformOrigin": "100% 100%"}, {"rotation": 7 * amp, "duration": per * 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": n(per * 1.3)}, t0)
    js += FT(f"#{i}-tr", {"rotation": 6 * amp, "transformOrigin": "0% 100%"}, {"rotation": -7 * amp, "duration": per * 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": n(per * 1.1)}, t0 + .05)
    js += FT(f"#{i}-glow", {"opacity": glow_lo}, {"opacity": 1, "duration": per * .6, "ease": "sine.inOut", "yoyo": True, "repeat": n(per * .6)}, t0)
    return js

def LIGHT(p, cx, cy, r, cls="fl", op=.35):
    """velo de luz de fuego sobre toda la escena (encima de personajes y fondo): calienta lo que toca"""
    return f'<circle class="{p}-{cls}" cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}-fire)" opacity="{op}"/>'

def EMBERS(p, d, cls="emb", rise=300, per=2.0, dx=60):
    """brasas que suben desde su sitio y se apagan (clase .{p}-emb de brasas())"""
    return (FT(f".{p}-{cls}", {"y": 0, "x": 0, "opacity": 0}, {"y": -rise, "x": dx, "opacity": 1, "duration": per * .45, "ease": "sine.out", "stagger": .17, "repeat": max(1, int(d / (per * .9))), "immediateRender": False}, 0)
            + FT(f".{p}-{cls}", {"opacity": 1}, {"opacity": 0, "duration": per * .5, "ease": "power1.in", "stagger": .17, "repeat": max(1, int(d / (per * .9))), "immediateRender": False}, per * .45))

# --- MV/MOVE v2 (ep. 7): traslación en {i}-mv (sin origen) y escala en {i}-sc (svgOrigin 0 0): así no hay acoplamiento de origen entre x/y y scale
def MV(i, rig):
    """envoltorio doble sin transform: {i}-mv (x,y) > {i}-sc (scale). Dibuja el rig en (0,0) a escala 1 y muévelo con MOVE/PLACE/ORBIT"""
    return f'<g id="{i}-mv"><g id="{i}-sc">{rig}</g></g>'

def MOVE(i, x0, x1, t0, t1, y0=0, y1=None, s0=None, s1=None, ease="none", imm=True):
    y1v = y0 if y1 is None else y1; du = round(max(.01, t1 - t0), 3)
    js = FT(f"#{i}-mv", {"x": x0, "y": y0}, {"x": x1, "y": y1v, "duration": du, "ease": ease, "immediateRender": imm}, round(t0, 3))
    if s0 is not None:
        js += FT(f"#{i}-sc", {"scale": s0, "svgOrigin": "0 0"}, {"scale": s0 if s1 is None else s1, "duration": du, "ease": ease, "immediateRender": imm}, round(t0, 3))
    return js

def ORBIT(i, cx, cy, rx, ry, t0, t1, s_far, s_near, turns=1.0, ph=0.0, steps=18):
    """la bola da vueltas alrededor de (cx,cy): elipse rx×ry, más grande cuando pasa por delante (sin>0). Cada tramo es un MOVE (v2)"""
    pts = []
    for k in range(steps + 1):
        a = ph + 2 * math.pi * turns * k / steps
        pts.append((round(cx + rx * math.cos(a), 1), round(cy + ry * math.sin(a), 1), round(s_far + (s_near - s_far) * (math.sin(a) + 1) / 2, 3)))
    js = ""; dt = (t1 - t0) / steps
    for k in range(steps):
        (xa, ya, sa), (xb, yb, sb) = pts[k], pts[k + 1]
        js += MOVE(i, xa, xb, t0 + k * dt, t0 + (k + 1) * dt, ya, yb, sa, sb, "none", k == 0)
    return js

def OUT(i, t, dur=.25):
    """la bola se apaga (todo el grupo a casi nada)"""
    return TO(f"#{i}", {"opacity": .04, "duration": dur, "ease": "power2.in"}, round(t, 3))

def ON(i, t, dur=.3, pop=1.12):
    """la bola se enciende de golpe con un pequeño estallido"""
    return TO(f"#{i}", {"opacity": 1, "duration": dur, "ease": "power3.out"}, round(t, 3)) + FT(f"#{i}-fa", {"scale": 1, "transformOrigin": "50% 100%"}, {"scale": pop, "duration": .18, "ease": "power2.out", "yoyo": True, "repeat": 1, "immediateRender": False}, round(t, 3))

def EYES_OPEN(i, t, dur=.35):
    """la anciana de la llama abre los ojos"""
    return TO(f"#{i}-ec", {"opacity": 0, "duration": .08}, round(t, 3)) + FT(f"#{i}-eo", {"opacity": 0}, {"opacity": 1, "duration": dur, "ease": "power2.out", "immediateRender": False}, round(t, 3))

def DOOR(i, t0, t1, a=.12, b=1.0, ease="power3.in", op_in=None):
    """la puerta de finca() gira sobre su bisagra (escala X con origen en el borde izquierdo); op_in=(t, valor) aclara/oscurece el interior"""
    js = FT(f"#{i}-door", {"scaleX": a, "transformOrigin": "0% 50%"}, {"scaleX": b, "duration": t1 - t0, "ease": ease}, round(t0, 3))
    return js

def ABU(i, p, x, y, s=1.0, state="calm", face="front", tint=None, flip=1, **kw):
    """la abuela: anciana con moño blanco, delantal y pañuelo"""
    return person(i, p, x, y, s, kind="woman", face=face, state=state, hat=False, skin="#c98f6a", hair="#d8d4cc", shirt="#e8dcc0", pants="#3b3029", skirt="#6a4a5a", flip=flip,
                  tint=tint, old=True, hairstyle="bun", apron="#d9c9a8", scarf="#3a6a8a", **kw)

def NIETO(i, p, x, y, s=1.0, boy=True, state="calm", face="front", tint=None, flip=1, color="#d9a441"):
    """un nieto (niño o niña) a escala s (s=1 equivale a child(s=1.6))"""
    return person(i, p, x, y, s * .62, kind="kid", face=face, state=state, hat=False, skin="#cf9672", hair="#1a1410", shirt=color, pants="#4a3a30",
                  skirt=None if boy else color, tint=tint, flip=flip, kidk=True)

def MANO(i, p, x, y, s=1.0, state="calm", face="back", tint=None, flip=1, shirt="#a89a74", pants="#3a322c", hat=True):
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, shirt=shirt, pants=pants, flip=flip, tint=tint)

def PBREATH(i, d, amp=5, per=.9): return FT(f"#{i}-body", {"y": 0}, {"y": -amp, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per / 2)))}, 0)

def HEARTS(p, n, x0, x1, y0, t0, d, seed=5, cls="ht"):
    """corazones que flotan hacia arriba. -> (svg, js)"""
    r = R(seed); svg = ""
    for k in range(n): svg += corazon(r.randint(x0, x1), y0 + r.randint(-40, 40), r.uniform(.5, .9), "#ff6a86" if k % 2 else "#ffa0b4", f"{p}-{cls}", r.randint(-14, 14))
    return svg, FLOATUP(f".{p}-{cls}", t0, -460, 20, d, .22, 10, (.5, 1.1))



# =========================================================== ESCENAS · LA CANDILEJA
# ---------------------------------------------------------------- 1 · gancho: una bola de fuego, sin nadie que la lleve
def s01():
    p = "s01"; d = DUR[p]
    s = BG_CAMPO(p, 1, 1190, None) + LLM(f"{p}b", p, r_glow=380, pool=(250, 420, 80)) + LIGHT(p, 430, 1200, 700, "fl", .24)
    s += MANO(f"{p}a", p, 800, 1720, 1.2, tint="night") + brasas(p, 14, 11, 150, 700, 1050, 1250)
    html, css = TITLE2(p, "BOLA DE", "FUEGO", 292, 150, "#f6f1de", "#ff9a30")
    js = CAM(p, 1.0, 1.13, 0, 0, 0, -10) + CPJS(p, d) + PAR(p, "far", 0, -30) + MOVE(f"{p}b", 330, 460, 0, d, 1195, 1225, .4, .8, "power1.in") + FLAME(f"{p}b", d) + FLK(f".{p}-fl", d, .5, 1, .13, 1)
    js += EMBERS(p, d, "emb", 220, 1.8, 50) + TIN(f"#{p}-t", T(p, 0, 3, -.05), d - .55) + IDLE(f"{p}a", d, 1.4, 2.6) + PBREATH(f"{p}a", d, 3, 1.4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · cierra la puerta (la puerta de la finca se cierra de golpe)
def s02():
    p = "s02"; d = DUR[p]; tc = T(p, 0, 16, -.05)
    s = BG_CAMPO(p, 2, 1200, None) + LLM(f"{p}b", p, r_glow=380, pool=(250, 420, 80)) + finca(f"{p}f", p, 540, 1470, 1.55, True)
    s += person(f"{p}a", p, 540, 1468, .74, kind="man", face="back", state="calm", hat=True, tint="sil") + LIGHT(p, 900, 1230, 560, "fl", .2)
    html, css = TITLE2(p, "CIERRA", "LA PUERTA", 292, 130, "#f6f1de", "#ff9a30")
    js = CAM(p, 1.02, 1.12, 0, 0, 0, -10) + CPJS(p, d) + MOVE(f"{p}b", 960, 830, 0, d, 1230, 1236, .2, .3, "power1.in") + FLAME(f"{p}b", d) + FLK(f".{p}-fl", d, .5, 1, .13, 2)
    js += SET(f"#{p}f-in", {"opacity": 1}, 0) + SET(f"#{p}f-spill", {"opacity": .85}, 0) + DOOR(f"{p}f", tc - .28, tc, .12, 1.0)
    js += TO(f"#{p}f-in", {"opacity": 0, "duration": .12}, round(tc - .08, 3)) + TO(f"#{p}f-spill", {"opacity": 0, "duration": .15}, round(tc - .05, 3)) + TO(f"#{p}a", {"opacity": 0, "duration": .1}, round(tc - .2, 3))
    js += SHAKE(p, tc, 10, 5, .045) + TIN(f"#{p}-t", T(p, 0, 14, -.15), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · en los campos de Colombia cuentan de la Candileja (atardecer, vacas, título)
def s03():
    p = "s03"; d = DUR[p]
    s = BG_CAMPO(p, 3, 1200, None, stars_n=0, extra=sun(p, 560, 1160, 74), **DUSK) + finca(f"{p}f", p, 230, 1290, .55, True, wall="#e8d6bc")
    s += cow(f"{p}c0", p, 700, 1400, .62, -1, tint="dusk") + cow(f"{p}c1", p, 900, 1460, .5, -1, tint="dusk") + cow(f"{p}c2", p, 150, 1690, .95, 1, tint="dusk")
    s += LLM(f"{p}b", p, r_glow=300) + fireflies(p, 8, 31, 1200, 1700)
    html, css = TITLE2(p, "LA", "CANDILEJA", 292, 160, "#f6f1de", "#ff9a30")
    js = CAM(p, 1.0, 1.12, 0, -30, 0, -14) + CPJS(p, d) + PAR(p, "far", -20, 20) + COW(f"{p}c0", d) + COW(f"{p}c1", d, .7) + COW(f"{p}c2", d, 1.1)
    js += PLACE(f"{p}b", 940, 1250, .1) + FLAME(f"{p}b", d, 0, .6) + FIRE(p, 8) + TIN(f"#{p}-t", T(p, 1, 7, -.2), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · dicen que fue una abuela (retrato cálido)
def s04():
    p = "s04"; d = DUR[p]
    s = BG_CAMPO(p, 4, 1290, (200, 560, 70), stars_n=60, rows=2, **AMBR) + finca(f"{p}f", p, 540, 1370, 1.5, True, wall="#e8d6bc") + LIGHT(p, 540, 900, 700, "fl", .18)
    s += ABU(f"{p}a", p, 540, 1290, 2.0, "calm") + fireflies(p, 10, 41, 900, 1500)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + CPJS(p, d) + FIRE(p, 10) + BLINK(f"{p}a", [.8, 1.7]) + IDLE(f"{p}a", d, 1.4, 2.4) + PBREATH(f"{p}a", d, 3, 1.5) + ARMS(f"{p}a", 6, -6)
    js += FLK(f".{p}-fl", d, .6, 1, .14, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 5 · crió a sus nietos con todo su amor (abrazo, corazones)
def s05():
    p = "s05"; d = DUR[p]; th = T(p, 2, 10, -.1)
    hs, hj = HEARTS(p, 9, 240, 840, 1060, th, 2.2, 5)
    s = BG_CAMPO(p, 5, 1290, (200, 560, 70), stars_n=60, rows=2, **AMBR) + finca(f"{p}f", p, 540, 1350, 1.25, True, wall="#e8d6bc") + ABU(f"{p}a", p, 540, 1560, 1.3, "calm")
    s += NIETO(f"{p}n0", p, 300, 1640, 1.25, True, "laugh", color="#c0443a") + NIETO(f"{p}n1", p, 790, 1650, 1.25, False, "laugh", color="#d9a441") + NIETO(f"{p}n2", p, 430, 1750, 1.1, True, "calm", color="#3a8a6a")
    s += hs + fireflies(p, 8, 51, 1000, 1500)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + CPJS(p, d) + hj + FIRE(p, 8) + ARMS(f"{p}a", -34, 34) + PBREATH(f"{p}a", d, 3, 1.4) + PBREATH(f"{p}n0", d, 5, .7) + PBREATH(f"{p}n1", d, 5, .8) + PBREATH(f"{p}n2", d, 4, .9)
    js += BLINK(f"{p}a", [1.0, 2.1]) + IDLE(f"{p}a", d, 1.2, 2.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 6 · les perdonaba todo, hasta lo malo (el niño rompe la jarra y la abuela sonríe)
def s06():
    p = "s06"; d = DUR[p]; th = T(p, 3, 6, .1)
    s = cuarto(p, "#5a3a24", "#34200f", "#16264a", (730, 380, 240, 320)) + DARK(.12) + f'<rect x="60" y="1460" width="640" height="34" fill="#6a4426"/><rect x="100" y="1494" width="26" height="230" fill="#4a2e1c"/><rect x="636" y="1494" width="26" height="230" fill="#4a2e1c"/>'
    s += f'<g id="{p}-jar">{jarra(420, 1460, 1.8)}</g><g id="{p}-shards" opacity="0">{jarra(470, 1760, 1.8, 0, True)}</g>'
    s += NIETO(f"{p}n", p, 190, 1740, 2.0, True, "laugh", color="#c0443a") + ABU(f"{p}a", p, 880, 1740, 1.85, "calm", "front", None, flip=-1)
    s += f'<g id="{p}-stick"><rect x="-9" y="-210" width="18" height="224" rx="8" fill="#7a5230"/></g>' + LIGHT(p, 600, 1100, 900, "fl", .16)
    s += "".join(f'<circle class="{p}-dust" cx="{x}" cy="1740" r="{r}" fill="#d9c6a0" opacity="0"/>' for x, r in ((380, 36), (470, 28), (560, 40), (430, 24)))
    html, css = TITLE2(p, "SE LO", "PERDONABA", 292, 120, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -10) + FLK(f".{p}-fl", d, .6, 1, .14, 4) + ARMS(f"{p}n", 150, -20) + ARMS(f"{p}a", 10, -30) + PBREATH(f"{p}a", d, 3, 1.4) + PBREATH(f"{p}n", d, 4, .6)
    js += FT(f"#{p}-stick", {"x": 300, "y": 1560, "rotation": 40, "svgOrigin": "0 0", "opacity": 1}, {"rotation": -70, "duration": .26, "ease": "power3.in", "immediateRender": False}, round(th - .26, 3)) + TO(f"#{p}-stick", {"opacity": 0, "duration": .2}, round(th + .6, 3))
    js += FT(f"#{p}-jar", {"rotation": 0, "svgOrigin": "420 1460", "opacity": 1}, {"rotation": 24, "x": 40, "duration": .22, "ease": "power2.in", "immediateRender": False}, round(th, 3)) + TO(f"#{p}-jar", {"opacity": 0, "duration": .06}, round(th + .22, 3))
    js += FT(f"#{p}-shards", {"opacity": 0, "y": -40}, {"opacity": 1, "y": 0, "duration": .22, "ease": "bounce.out", "immediateRender": False}, round(th + .2, 3)) + SHAKE(p, th + .1, 10, 5, .04)
    js += FT(f".{p}-dust", {"opacity": .7, "scale": .5, "y": 0, "svgOrigin": "470 1740"}, {"opacity": 0, "scale": 2.4, "y": -50, "duration": .8, "ease": "power1.out", "stagger": .05, "immediateRender": False}, round(th + .25, 3))
    js += FT(f"#{p}a-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 6, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 3, "immediateRender": False}, round(th + .4, 3)) + TIN(f"#{p}-t", T(p, 3, 6, -.2), d - .5)
    return wrap(p, s, js, html, css)



# ---------------------------------------------------------------- helpers de las escenas 7-14
def XMARK(p, cx, cy, w, t, col="#e0343a", cls="xm", th=24):
    """una X roja que se traza de golpe sobre algo (dos barras que crecen desde su extremo)"""
    svg = "".join(f'<g transform="translate({cx},{cy}) rotate({a})"><rect class="{p}-{cls}{k}" x="{-w / 2}" y="{-th / 2}" width="{w}" height="{th}" rx="{th / 2}" fill="{col}" opacity="0"/></g>' for k, a in enumerate((45, -45)))
    js = "".join(FT(f".{p}-{cls}{k}", {"opacity": 1, "scaleX": 0, "transformOrigin": "0% 50%"}, {"scaleX": 1, "duration": .16, "ease": "power3.out", "immediateRender": False}, round(t + k * .12, 3)) for k in range(2))
    return svg, js

def HOE_HOLD(i):
    return (f'<g transform="translate(-44,-196)"><g id="{i}-hoe"><g transform="translate(0,120) rotate(-10)"><rect x="-5" y="-120" width="10" height="170" rx="4" fill="#6a4a2a"/>'
            '<path d="M-5 -122 L-62 -134 L-70 -104 L-5 -96Z" fill="#8a96a6"/></g></g></g>')

def GHOST(i, d, amp=14, per=2.2):
    """fantasma que flota: sube y baja despacio"""
    return FT(f"#{i}", {"y": 0}, {"y": -amp, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)

# ---------------------------------------------------------------- 7 · nunca les dijo que no (globo «NO» tachado)
def s07():
    p = "s07"; d = DUR[p]; tb = T(p, 4, 2, -.05); tn = T(p, 4, 4, -.02)
    xs, xj = XMARK(p, 812, 750, 210, tn)
    s = BG_CAMPO(p, 7, 1290, None, stars_n=0, rows=2, extra=sun(p, 200, 1200, 70), **DUSK) + finca(f"{p}f", p, 540, 1430, 1.5, True, wall="#e8d6bc") + LIGHT(p, 540, 950, 700, "fl", .12) + fireflies(p, 8, 71, 1000, 1500)
    s += ABU(f"{p}a", p, 540, 1345, 2.0, "calm") + f'<g id="{p}-bub">' + globo(812, 750, 300, 190, "NO", (-1, 1), 120, i=f"{p}g") + xs + '</g>'
    html, css = TITLE2(p, "NUNCA LES", "DIJO NO", 288, 104, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + CPJS(p, d) + FIRE(p, 8) + BLINK(f"{p}a", [.5, 1.3]) + IDLE(f"{p}a", d, 2.2, 1.0) + PBREATH(f"{p}a", d, 3, 1.4) + ARMS(f"{p}a", 6, -6) + FLK(f".{p}-fl", d, .6, 1, .14, 5)
    js += FT(f"#{p}-bub", {"opacity": 0, "scale": .4, "svgOrigin": "700 830"}, {"opacity": 1, "scale": 1, "duration": .3, "ease": "back.out(2)", "immediateRender": False}, round(tb, 3)) + xj
    js += TO(f"#{p}-bub", {"y": 340, "rotation": 18, "opacity": 0, "svgOrigin": "812 750", "duration": .5, "ease": "power2.in"}, round(tn + .5, 3)) + TIN(f"#{p}-t", T(p, 4, 0, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · nunca les enseñó a trabajar (ella con el azadón, el nieto en la hamaca)
def s08():
    p = "s08"; d = DUR[p]
    s = BG_CAMPO(p, 8, 1250, None, stars_n=0, rows=2, extra=sun(p, 860, 1190, 66), **DUSK) + fence(-20, 1100, 1345, "#3a2616", 90, 52) + haystack(930, 1400, 1.1) + fireflies(p, 8, 81, 1000, 1500)
    s += hamaca(f"{p}h", p, 370, 1790, 1.15) + zzz(370, 1390, 1.2, f"{p}-zz") + ABU(f"{p}a", p, 860, 1790, 1.8, "calm", "side", None, -1, hold=HOE_HOLD(f"{p}a"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + CPJS(p, d) + FIRE(p, 8) + ARMS(f"{p}a", -40, -40) + FT(f"#{p}a-hoe", {"rotation": -30, "svgOrigin": "0 0"}, {"rotation": 30, "duration": .55, "ease": "power2.in", "yoyo": True, "repeat": max(1, int(d / .55))}, 0)
    js += FT(f"#{p}h-sw", {"rotation": -2.5, "transformOrigin": "50% 0%"}, {"rotation": 2.5, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.3))}, 0) + FLOATUP(f".{p}-zz", .2, -260, 20, 1.7, .35, 8, (.6, 1.1)) + PBREATH(f"{p}a", d, 3, 1.1)
    html, css = TITLE2(p, "A TRABAJAR", "", 292, 140, "#f6f1de", "#ffcf6e")
    js += TIN(f"#{p}-t", T(p, 4, 9, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 9 · ni a respetar (se burlan de ella a la espalda y crecen)
def s09():
    p = "s09"; d = DUR[p]; tg = T(p, 5, 2, -.05)
    k0 = MV(f"{p}n0", NIETO(f"{p}n0", p, 0, 0, 1.0, True, "laugh", color="#c0443a")); k1 = MV(f"{p}n1", NIETO(f"{p}n1", p, 0, 0, 1.0, False, "laugh", color="#d9a441")); k2 = MV(f"{p}n2", NIETO(f"{p}n2", p, 0, 0, 1.0, True, "laugh", color="#3a8a6a"))
    s = BG_CAMPO(p, 9, 1250, None, stars_n=0, rows=2, extra=sun(p, 220, 1190, 66), **DUSK) + finca(f"{p}f", p, 760, 1330, .8, True, wall="#e8d6bc") + fireflies(p, 8, 91, 1000, 1500)
    s += ABU(f"{p}a", p, 250, 1730, 1.6, "calm", "side", None, -1) + k0 + k1 + k2
    html, css = TITLE2(p, "NI A", "RESPETAR", 292, 140, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + CPJS(p, d) + FIRE(p, 8) + IDLE(f"{p}a", d, 1.5, 2.4) + PBREATH(f"{p}a", d, 3, 1.4) + ARMS(f"{p}a", 4, -4)
    for q, (x, y) in enumerate(((560, 1720), (720, 1750), (890, 1730))):
        js += MOVE(f"{p}n{q}", x, x, 0, tg, y, y, 1.55, 1.55) + MOVE(f"{p}n{q}", x, x - 18 + q * 18, tg, tg + .55, y, y + 20, 1.55, 2.2, "back.out(1.7)") + ARMS(f"{p}n{q}", 140 - q * 20, -150 + q * 30)
        js += FT(f"#{p}n{q}-body", {"y": 0}, {"y": -12, "duration": .2 + q * .02, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (.2 + q * .02)))}, 0)
    js += TIN(f"#{p}-t", T(p, 4, 10, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 10 · perezosos (hamaca, zzz)
def s10():
    p = "s10"; d = DUR[p]
    s = BG_CAMPO(p, 10, 1250, None, stars_n=0, rows=2, extra=sun(p, 780, 1190, 66), **DUSK) + hamaca(f"{p}h", p, 540, 1740, 1.5) + zzz(520, 1330, 1.6, f"{p}-zz") + LIGHT(p, 540, 1100, 800, "fl", .1) + fireflies(p, 8, 101, 1000, 1500)
    html, css = TITLE2(p, "PEREZOSOS", "", 292, 150, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -8) + CPJS(p, d) + FIRE(p, 8) + FT(f"#{p}h-sw", {"rotation": -3, "transformOrigin": "50% 0%"}, {"rotation": 3, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.1))}, 0)
    js += FLOATUP(f".{p}-zz", .1, -300, 30, 1.4, .3, 8, (.6, 1.2)) + TIN(f"#{p}-t", .08, d - .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · mentirosos (¡yo no fui!)
def s11():
    p = "s11"; d = DUR[p]
    s = cuarto(p, "#5a3a24", "#34200f", "#16264a", (80, 380, 200, 280)) + DARK(.1) + f'<rect x="560" y="1640" width="460" height="30" fill="#6a4426"/><rect x="600" y="1670" width="22" height="200" fill="#4a2e1c"/>' + f'<g id="{p}-jar">{jarra(840, 1640, 1.6, 0, True)}</g>'
    s += NIETO(f"{p}n", p, 380, 1800, 2.3, True, "scared", color="#c0443a") + f'<g id="{p}-bub">' + globo(520, 1180, 600, 170, "¡YO NO FUI!", (-1, 1), 82, i=f"{p}g") + '</g>' + LIGHT(p, 540, 1100, 800, "fl", .12)
    html, css = TITLE2(p, "MENTIROSOS", "", 292, 140, "#f6f1de", "#ff7a5a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + FLK(f".{p}-fl", d, .6, 1, .14, 6) + ARMS(f"{p}n", 30, -20) + PBREATH(f"{p}n", d, 4, .5) + BLINK(f"{p}n", [.4, 1.0])
    js += FT(f"#{p}-bub", {"opacity": 0, "scale": .5, "svgOrigin": "420 1260"}, {"opacity": 1, "scale": 1, "duration": .3, "ease": "back.out(2)", "immediateRender": False}, .25) + FT(f"#{p}n-head", {"rotation": -5, "svgOrigin": "0 40"}, {"rotation": 5, "duration": .15, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .15))}, .25)
    js += TIN(f"#{p}-t", .08, d - .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 12 · ladrones (corre con la bolsa de monedas)
def s12():
    p = "s12"; d = DUR[p]
    kid = NIETO(f"{p}k", p, 0, 0, 1.0, True, "laugh", color="#3a3a4a") + f'<g transform="translate(46,-112)">{bolsa_monedas(0, 0, .62)}</g>'
    s = BG_CAMPO(p, 12, 1250, (150, 740, 62), stars_n=60, rows=3, **AMBR) + fence(-20, 1100, 1360, "#2a1810", 90, 52) + MV(f"{p}k", kid)
    s += "".join(f'<g class="{p}-co" opacity="0">{moneda(x, 1760, .7)}</g>' for x in (330, 480, 640))
    html, css = TITLE2(p, "LADRONES", "", 292, 150, "#f6f1de", "#ff7a5a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + CPJS(p, d) + MOVE(f"{p}k", -160, 1240, 0, d, 1740, 1740, 2.2, 2.2, "power1.in") + STEP(f"{p}k", 0, d, .3, 40, ("aL", "aR"), 14) + ARMS(f"{p}k", 30, 80)
    js += FT(f".{p}-co", {"opacity": 0, "y": -60, "scale": .6}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "bounce.out", "stagger": .22, "immediateRender": False}, .35) + TIN(f"#{p}-t", .06, d - .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 13 · y cuando la abuela murió (la vela se apaga)
def s13():
    p = "s13"; d = DUR[p]; tm = T(p, 6, 4, -.05)
    s = cuarto(p, "#4a2e1c", "#2a1a10", "#0e1a3a", (90, 330, 240, 340)) + cama(f"{p}c", p, 450, 1600, 1.6, "abuela") + mesita_vela(f"{p}v", p, 985, 1600, 1.6, True)
    s += f'<g id="{p}-sm">' + "".join(f'<path class="{p}-sk" d="M985 1230 q{10 - 20 * (k % 2)} -40 0 -80" stroke="#cfc9bd" stroke-width="{9 - k}" fill="none" stroke-linecap="round" opacity="0"/>' for k in range(3)) + '</g>'
    s += f'<path class="{p}-mb" d="M90 330 L330 330 L800 1620 L360 1620Z" fill="#9fb4ff" opacity="0"/>' + LIGHT(p, 960, 1260, 700, "fl", .3) + f'<g id="{p}-dk"><rect width="1080" height="1920" fill="#02040a" opacity="0"/></g>'
    html, css = TITLE2(p, "MURIÓ", "", 292, 160, "#f6f1de", "#c8d4ea")
    js = CAM(p, 1.0, 1.1, -10, 0, 0, -10) + FLK(f".{p}-fl", tm, .6, 1, .12, 7) + FLK(f"#{p}v-fl", tm, .7, 1, .1, 8) + FT(f"#{p}c-cov", {"y": 0}, {"y": -4, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(tm / .8))}, 0)
    js += TO(f"#{p}v-fl", {"opacity": 0, "scale": .3, "svgOrigin": "985 1250", "duration": .2}, round(tm, 3)) + TO(f"#{p}v-lg", {"opacity": 0, "duration": .35}, round(tm, 3)) + TO(f".{p}-fl", {"opacity": 0, "duration": .4}, round(tm, 3))
    js += TO(f"#{p}-dk rect", {"opacity": .62, "duration": .8, "ease": "power2.in"}, round(tm, 3)) + TO(f".{p}-mb", {"opacity": .2, "duration": .9, "ease": "power1.in"}, round(tm + .1, 3)) + FLOATUP(f".{p}-sk", tm + .05, -150, 12, 1.6, .2, 8, (.6, 1.3)) + TIN(f"#{p}-t", T(p, 6, 4, -.2), d - .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · tuvo que pagar por cada daño (fantasma entre llamas)
def s14():
    p = "s14"; d = DUR[p]; tp = T(p, 6, 7, -.1)
    fl = "".join(f'<g class="{p}-ff" opacity="0">{llama_chica(x, 1650 + dy, sc)}</g>' for x, dy, sc in ((220, 90, 1.5), (400, 140, 1.9), (700, 130, 2.0), (880, 80, 1.4), (540, 180, 1.3)))
    s = BG_CAMPO(p, 14, 1260, (930, 780, 80), stars_n=100, rows=3) + f'<g id="{p}-gh" opacity=".62">' + ABU(f"{p}a", p, 540, 1660, 1.7, "sad", "front", "night") + '</g>' + fl + brasas(p, 18, 21, 150, 930, 1250, 1700) + LIGHT(p, 540, 1560, 760, "fl", .3)
    html, css = TITLE2(p, "TUVO QUE", "PAGAR", 292, 140, "#f6f1de", "#ff9a30")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -12) + CPJS(p, d) + GHOST(f"{p}-gh", d, 16, 1.8) + FLK(f".{p}-fl", d, .5, 1, .13, 9) + EMBERS(p, d, "emb", 260, 1.8, 40) + ARMS(f"{p}a", 18, -18)
    js += FT(f".{p}-ff", {"opacity": 0, "scale": .3, "transformOrigin": "50% 100%"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "back.out(1.8)", "stagger": .18, "immediateRender": False}, round(max(.2, tp - .4), 3)) + TIN(f"#{p}-t", tp, d - .5)
    return wrap(p, s, js, html, css)



# ---------------------------------------------------------------- helpers de las escenas 15-29
def BOB(i, d, amp=14, per=1.1):
    """la bola flota: sube y baja suave (anima el -pos interno; la posición va en el envoltorio -mv)"""
    return FT(f"#{i}-pos", {"y": 0}, {"y": -amp, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)

def NOCHE(p, seed, horizon=1230, moon=(180, 560, 80), **kw):
    return BG_CAMPO(p, seed, horizon, moon, **kw)

# ---------------------------------------------------------------- 15 · desde entonces vaga por los campos
def s15():
    p = "s15"; d = DUR[p]
    s = NOCHE(p, 15, 1230, (160, 780, 80), stars_n=110) + fence(-20, 1100, 1400, "#0a1420", 80, 50)
    s += cow(f"{p}c0", p, 860, 1500, .62, -1, tint="night") + cow(f"{p}c1", p, 250, 1620, .85, 1, tint="night") + LLM(f"{p}b", p, r_glow=430, pool=(250, 460, 80)) + LIGHT(p, 540, 1340, 800, "fl", .16)
    html, css = TITLE2(p, "VAGA POR", "LOS CAMPOS", 292, 116, "#f6f1de", "#ff9a30")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + CPJS(p, d) + PAR(p, "far", -16, 16) + COW(f"{p}c0", d) + COW(f"{p}c1", d, .8) + MOVE(f"{p}b", 140, 900, 0, d, 1330, 1380, .42, .55, "sine.inOut") + BOB(f"{p}b", d, 14, 1.2)
    js += FLAME(f"{p}b", d) + FLK(f".{p}-fl", d, .5, 1, .13, 12) + TIN(f"#{p}-t", T(p, 7, 2, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 16 · convertida en una bola de fuego (el fantasma se hace llama)
def s16():
    p = "s16"; d = DUR[p]; tb = T(p, 7, 9, -.1); tg = T(p, 7, 6, .0)
    fl = "".join(f'<g class="{p}-ff" opacity="0">{llama_chica(x, 1700 + dy, sc)}</g>' for x, dy, sc in ((230, 60, 1.4), (400, 100, 1.8), (700, 90, 1.9), (860, 50, 1.3)))
    s = NOCHE(p, 16, 1260, (180, 600, 80), stars_n=100, rows=3) + f'<g id="{p}-gh" opacity=".62">' + ABU(f"{p}a", p, 540, 1650, 1.7, "sad", "front", "night") + '</g>' + fl
    s += LLM(f"{p}b", p, r_glow=440, pool=(250, 460, 80)) + LIGHT(p, 540, 1450, 800, "fl", .24)
    html, css = TITLE2(p, "BOLA DE", "FUEGO", 292, 130, "#f6f1de", "#ff9a30")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -12) + CPJS(p, d) + GHOST(f"{p}-gh", tb, 12, 1.2) + ARMS(f"{p}a", 18, -18) + SET(f"#{p}b", {"opacity": 0}, 0) + FLAME(f"{p}b", d)
    js += FT(f".{p}-ff", {"opacity": 0, "scale": .3, "transformOrigin": "50% 100%"}, {"opacity": 1, "scale": 1, "duration": .35, "ease": "back.out(1.8)", "stagger": .1, "immediateRender": False}, round(tg, 3)) + TO(f".{p}-ff", {"opacity": 0, "duration": .25}, round(tb + .1, 3))
    js += TO(f"#{p}-gh", {"scale": .08, "y": -120, "opacity": 0, "svgOrigin": "540 1560", "duration": .5, "ease": "power3.in"}, round(tb - .4, 3))
    js += MOVE(f"{p}b", 540, 540, tb, tb + .55, 1480, 1480, .12, 1.1, "back.out(1.9)") + ON(f"{p}b", tb, .2, 1.18) + SHAKE(p, tb + .05, 12, 5, .045) + TIN(f"#{p}-t", tb + .15, d - .45) + FLK(f".{p}-fl", d, .5, 1, .13, 13)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 17 · flota a ras del suelo
def s17():
    p = "s17"; d = DUR[p]
    s = NOCHE(p, 17, 1250, (860, 600, 80), stars_n=100, rows=3) + LLM(f"{p}b", p, r_glow=420, pool=(240, 560, 96)) + LIGHT(p, 540, 1560, 800, "fl", .2)
    s += brasas(p, 14, 31, 150, 930, 1300, 1550) + pasto(p, 1620, 77, 26, "#06101a", "#2a4a66", 60, 150, "gr") + pasto(p, 1740, 78, 30, "#040a12", "#1c3548", 90, 200, "gr")
    html, css = TITLE2(p, "A RAS DEL", "SUELO", 292, 130, "#f6f1de", "#ff9a30")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + CPJS(p, d) + MOVE(f"{p}b", 330, 760, 0, d, 1500, 1500, .9, .95, "sine.inOut") + BOB(f"{p}b", d, 10, 1.0) + FLAME(f"{p}b", d) + FLK(f".{p}-fl", d, .5, 1, .13, 14) + EMBERS(p, d, "emb", 160, 1.6, 30) + TIN(f"#{p}-t", T(p, 8, 2, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · se apaga, se enciende
def s18():
    p = "s18"; d = DUR[p]; to = T(p, 8, 6, -.05); te = T(p, 8, 8, -.05)
    s = NOCHE(p, 18, 1250, (860, 600, 80), stars_n=100, rows=3) + LLM(f"{p}b", p, r_glow=440, pool=(240, 560, 96)) + f'<circle class="{p}-lz" cx="540" cy="1450" r="700" fill="url(#{p}-fire)" opacity=".24"/>' + f'<rect id="{p}-dk" width="1080" height="1920" fill="#02040a" opacity="0"/>'
    html = f'<div id="{p}-t"><span id="{p}-w0">SE APAGA</span><span class="b" id="{p}-w1">SE ENCIENDE</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 118, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#ffb347; }}'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + CPJS(p, d) + PLACE(f"{p}b", 540, 1500, 1.5) + FLAME(f"{p}b", d, 0, 1.2) + BOB(f"{p}b", d, 8, 1.0)
    js += OUT(f"{p}b", to, .22) + TO(f".{p}-lz", {"opacity": 0, "duration": .22}, round(to, 3)) + TO(f"#{p}-dk", {"opacity": .78, "duration": .3}, round(to, 3))
    js += ON(f"{p}b", te, .25, 1.25) + TO(f".{p}-lz", {"opacity": .3, "duration": .25}, round(te, 3)) + TO(f"#{p}-dk", {"opacity": 0, "duration": .2}, round(te, 3)) + SHAKE(p, te, 8, 4, .04)
    js += FT(f"#{p}-w0", {"opacity": 0, "y": 18}, {"opacity": 1, "y": 0, "duration": .3, "ease": "back.out(1.6)", "immediateRender": False}, round(to - .1, 3)) + FT(f"#{p}-w1", {"opacity": 0, "y": 18}, {"opacity": 1, "y": 0, "duration": .3, "ease": "back.out(1.6)", "immediateRender": False}, round(te - .1, 3)) + TO(f"#{p}-t", {"opacity": 0, "duration": .3}, round(d - .5, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 19 · avanza sin hacer ruido (cruza el campo ante las vacas)
def s19():
    p = "s19"; d = DUR[p]
    s = NOCHE(p, 19, 1230, (180, 600, 80), stars_n=100, rows=3) + fence(-20, 1100, 1390, "#0a1420", 80, 50) + cow(f"{p}c0", p, 800, 1520, .7, -1, tint="night") + cow(f"{p}c1", p, 240, 1650, 1.0, 1, tint="night")
    s += LLM(f"{p}b", p, r_glow=430, pool=(250, 480, 86)) + LIGHT(p, 540, 1450, 800, "fl", .18)
    html, css = TITLE2(p, "SIN HACER", "RUIDO", 292, 120, "#f6f1de", "#ff9a30")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + CPJS(p, d) + COW(f"{p}c0", d) + COW(f"{p}c1", d, .8) + MOVE(f"{p}b", -140, 1220, 0, d, 1470, 1470, .8, .8, "none") + BOB(f"{p}b", d, 10, 1.0) + FLAME(f"{p}b", d) + FLK(f".{p}-fl", d, .5, 1, .13, 15) + TIN(f"#{p}-t", T(p, 8, 11, -.1), d - .5)
    js += FT(f"#{p}c1-head", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -10, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .6)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · dentro de la llama (primerísimo plano)
def s20():
    p = "s20"; d = DUR[p]
    s = NOCHE(p, 20, 1250, None, stars_n=60, rows=2) + LLM(f"{p}b", p, r_glow=520) + LIGHT(p, 540, 1250, 900, "fl", .3)
    html, css = TITLE2(p, "DENTRO DE", "LA LLAMA", 292, 120, "#f6f1de", "#ff9a30")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + MOVE(f"{p}b", 540, 540, 0, d, 1330, 1300, 1.7, 2.3, "power1.in") + FLAME(f"{p}b", d, 0, 1.3, .22) + FLK(f".{p}-fl", d, .55, 1, .11, 16) + EMBERS(p, d, "emb", 300, 1.5, 40) + TIN(f"#{p}-t", .08, d - .5)
    s += brasas(p, 22, 17, 80, 1000, 900, 1700)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · se ve el rostro de una anciana (el rostro abre los ojos)
def s21():
    p = "s21"; d = DUR[p]; ta = T(p, 9, 11, -.12)
    s = NOCHE(p, 21, 1250, None, stars_n=60, rows=2) + LLM(f"{p}b", p, face="abuela", eyes="closed", mouth="calm", r_glow=540) + LIGHT(p, 540, 1300, 900, "fl", .3) + brasas(p, 22, 18, 80, 1000, 900, 1700)
    html, css = TITLE2(p, "EL ROSTRO DE", "UNA ANCIANA", 292, 104, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + MOVE(f"{p}b", 540, 540, 0, d, 1290, 1270, 2.8, 3.0, "none") + FLAME(f"{p}b", d, 0, .8, .3) + FLK(f".{p}-fl", d, .6, 1, .12, 17) + EYES_OPEN(f"{p}b", ta, .4) + SHAKE(p, ta, 8, 4, .05) + TIN(f"#{p}-t", T(p, 9, 8, -.2), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 22 · ronda las casas donde se consiente de más (da vueltas alrededor de la finca)
def s22():
    p = "s22"; d = DUR[p]
    s = NOCHE(p, 22, 1230, (860, 560, 80), stars_n=110) + finca(f"{p}f", p, 540, 1400, 1.25, True, wall="#cfc3ac") + LLM(f"{p}b", p, r_glow=400) + LIGHT(p, 540, 1300, 800, "fl", .2) + fireflies(p, 6, 61, 1100, 1650)
    html, css = TITLE2(p, "RONDA LAS", "CASAS", 292, 128, "#f6f1de", "#ff9a30")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + CPJS(p, d) + FIRE(p, 6) + ORBIT(f"{p}b", 540, 1370, 440, 110, 0, d, .38, .8, 1.15, 3.4, 22) + FLAME(f"{p}b", d) + FLK(f".{p}-fl", d, .5, 1, .13, 18) + TIN(f"#{p}-t", T(p, 10, 0, -.05), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 23 · y si la sigues (el hombre camina tras la luz)
def s23():
    p = "s23"; d = DUR[p]
    s = NOCHE(p, 23, 1230, (860, 520, 90), stars_n=110) + path_road(1230, "#141a2a", "#232c44") + LLM(f"{p}b", p, r_glow=380) + MANO(f"{p}m", p, 430, 1790, 1.5, "calm", "back", "night") + LIGHT(p, 700, 1260, 600, "fl", .18)
    html, css = TITLE2(p, "NO LA", "SIGAS", 292, 150, "#f6f1de", "#ff7a3a")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + CPJS(p, d) + PLACE(f"{p}b", 690, 1270, .34) + BOB(f"{p}b", d, 8, .9) + FLAME(f"{p}b", d) + FLK(f".{p}-fl", d, .5, 1, .13, 19) + WALK(f"{p}m", 400, 520, 0, d, .66, 22, ("aL", "aR"), 8) + TIN(f"#{p}-t", .05, d - .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · te aleja del camino (se sale del sendero hacia los árboles)
def s24():
    p = "s24"; d = DUR[p]
    man = MV(f"{p}m", MANO(f"{p}m", p, 0, 0, 1.0, "calm", "back", "night"))
    s = NOCHE(p, 24, 1230, None, stars_n=110) + path_road(1230, "#141a2a", "#232c44") + tree(900, 1330, 1.6, "#0a1218", "#0e2418", "#143222") + tree(1010, 1300, 1.2, "#0a1218", "#0e2418", "#143222") + tree(700, 1290, .9, "#0a1218", "#0e2418", "#143222")
    s += LLM(f"{p}b", p, r_glow=380) + man + LIGHT(p, 800, 1280, 600, "fl", .18)
    html, css = TITLE2(p, "TE ALEJA DEL", "CAMINO", 292, 104, "#f6f1de", "#ff9a30")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + CPJS(p, d) + MOVE(f"{p}b", 760, 980, 0, d, 1290, 1250, .38, .26, "none") + BOB(f"{p}b", d, 8, .9) + FLAME(f"{p}b", d) + FLK(f".{p}-fl", d, .5, 1, .13, 20)
    js += MOVE(f"{p}m", 430, 820, 0, d, 1800, 1520, 1.5, .8, "power1.out") + STEP(f"{p}m", 0, d, .62, 22, ("aL", "aR"), 7) + TIN(f"#{p}-t", .15, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 25 · te pierdes en el monte (bosque cerrado, él perdido)
def s25():
    p = "s25"; d = DUR[p]
    s = BG_BOSQUE(p, 25, 1280, None, 1.0, True, True, 70) + SUELO(p, 1330, 25, False, 3, "#061a0f", "#2d6a3a") + LLM(f"{p}b", p, r_glow=380) + LIGHT(p, 820, 1150, 500, "fl", .16)
    s += MANO(f"{p}m", p, 360, 1760, 1.9, "scared", "front", "bosque")
    html, css = TITLE2(p, "TE PIERDES", "EN EL MONTE", 292, 112, "#f6f1de", "#9fe0a8")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + VINES(p, d) + PLACE(f"{p}b", 840, 1210, .3) + BOB(f"{p}b", d, 8, .9) + FLAME(f"{p}b", d) + FLK(f".{p}-fl", d, .5, 1, .13, 21) + ARMS(f"{p}m", 30, -30) + PBREATH(f"{p}m", d, 4, .6)
    js += FT(f"#{p}m-head", {"rotation": -10, "svgOrigin": "0 40"}, {"rotation": 10, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .6))}, 0) + OUT(f"{p}b", d - .7, .5) + TIN(f"#{p}-t", .25, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · si le gritas, crece
def s26():
    p = "s26"; d = DUR[p]; tg = T(p, 12, 3, -.05); tr = T(p, 12, 2, -.1)
    s = NOCHE(p, 26, 1230, None, stars_n=100, rows=3) + RINGS_SVG(p, 790, 1480, 3, "#ffb347", "rg", 6) + LLM(f"{p}b", p, r_glow=480, pool=(250, 520, 90)) + LIGHT(p, 790, 1480, 700, "fl", .22)
    s += MANO(f"{p}m", p, 230, 1760, 1.5, "scared", "side", "night") + f'<g id="{p}-bub">' + globo(330, 1130, 360, 150, "¡FUERA!", (0, 1), 84, i=f"{p}g") + '</g>'
    html, css = TITLE2(p, "¡CRECE!", "", 292, 200, "#ffcf6e", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + CPJS(p, d) + MOVE(f"{p}b", 790, 790, 0, tg, 1480, 1480, .6, .65, "none") + MOVE(f"{p}b", 790, 790, tg, tg + .6, 1480, 1480, .65, 2.0, "back.out(1.6)") + FLAME(f"{p}b", d, 0, 1.4, .2) + FLK(f".{p}-fl", d, .5, 1, .11, 22)
    js += RINGS_JS(p, 790, 1480, tg, 3, .16, .9, 6, .7, "rg") + SHAKE(p, tg, 14, 6, .045) + ARMS(f"{p}m", 30, -140) + PBREATH(f"{p}m", d, 4, .4)
    js += FT(f"#{p}-bub", {"opacity": 0, "scale": .4, "svgOrigin": "330 1200"}, {"opacity": 1, "scale": 1, "duration": .25, "ease": "back.out(2)", "immediateRender": False}, round(tr, 3)) + TO(f"#{p}-bub", {"opacity": 0, "duration": .2}, round(tg + .5, 3)) + TIN(f"#{p}-t", tg, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · si la ignoras, te acompaña hasta la puerta de tu casa
def s27():
    p = "s27"; d = DUR[p]
    s = NOCHE(p, 27, 1230, None, stars_n=110) + path_road(1230, "#141a2a", "#232c44") + finca(f"{p}f", p, 850, 1470, 1.05, True, wall="#cfc3ac") + LLM(f"{p}b", p, r_glow=400, pool=(250, 420, 80))
    s += MANO(f"{p}m", p, 110, 1790, 1.4, "calm", "side", "night") + LIGHT(p, 700, 1500, 700, "fl", .18)
    html, css = TITLE2(p, "IGNÓRALA", "", 292, 160, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + CPJS(p, d) + WALK(f"{p}m", 110, 700, 0, d, .7, 20, ("aL", "aR"), 7) + MOVE(f"{p}b", -60, 530, 0, d, 1560, 1520, .5, .5, "none") + BOB(f"{p}b", d, 10, 1.0) + FLAME(f"{p}b", d) + FLK(f".{p}-fl", d, .5, 1, .13, 23)
    js += TIN(f"#{p}-t", T(p, 12, 6, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · por eso, al verla, dicen que hay que... (corre a casa)
def s28():
    p = "s28"; d = DUR[p]
    man = MV(f"{p}m", MANO(f"{p}m", p, 0, 0, 1.0, "scared", "back", "night"))
    s = NOCHE(p, 28, 1230, None, stars_n=110) + path_road(1230, "#141a2a", "#232c44") + finca(f"{p}f", p, 540, 1430, 1.5, True, wall="#cfc3ac") + LLM(f"{p}b", p, r_glow=380, pool=(250, 420, 80)) + man + LIGHT(p, 540, 1300, 700, "fl", .22)
    html, css = TITLE2(p, "AL VERLA", "", 292, 150, "#f6f1de", "#ff9a30")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + CPJS(p, d) + SET(f"#{p}f-in", {"opacity": 1}, 0) + FT(f"#{p}f-door", {"scaleX": 1, "transformOrigin": "0% 50%"}, {"scaleX": .3, "duration": .4, "ease": "power2.out", "immediateRender": False}, .3) + TO(f"#{p}f-spill", {"opacity": .8, "duration": .4}, .3)
    js += MOVE(f"{p}b", -60, 260, 0, d, 1560, 1500, .45, .5, "none") + BOB(f"{p}b", d, 10, .8) + FLAME(f"{p}b", d, 0, 1.2) + FLK(f".{p}-fl", d, .5, 1, .13, 24)
    js += MOVE(f"{p}m", 220, 540, 0, d, 1830, 1480, 1.7, .72, "power1.in") + STEP(f"{p}m", 0, d, .34, 34, ("aL", "aR"), 12) + TIN(f"#{p}-t", T(p, 13, 2, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · entrar y cerrar con llave (la puerta por dentro, la llave gira)
def s29():
    p = "s29"; d = DUR[p]; tk = T(p, 13, 10, -.25); tt = T(p, 13, 12, -.1)
    pl = "".join(f'<path d="M{x} 440 L{x} 1790" stroke="#000" stroke-opacity=".28" stroke-width="5"/>' for x in range(260, 900, 160))
    door = (f'<rect x="120" y="440" width="840" height="1380" fill="#5a3a22"/>{pl}<rect x="120" y="440" width="840" height="1380" fill="none" stroke="#2a1a10" stroke-width="16"/>'
            f'<rect x="150" y="470" width="780" height="1320" fill="none" stroke="#000" stroke-opacity=".18" stroke-width="5"/>'
            f'<rect x="120" y="640" width="60" height="64" fill="#2a2018"/><rect x="120" y="1500" width="60" height="64" fill="#2a2018"/>')
    s = f'<rect width="1080" height="1920" fill="#2a1a10"/><rect y="1800" width="1080" height="120" fill="#1a0e08"/>' + door
    s = defs(p, "interior") + s + f'<path class="{p}-gl" d="M120 1790 L960 1790 L1040 1920 L40 1920Z" fill="url(#{p}-fire)" opacity=".2"/><rect class="{p}-gl" x="120" y="1782" width="840" height="14" fill="#ffb347" opacity=".5"/>'
    s += cerradura(780, 1290, 1.25) + f'<g id="{p}-ki"><g id="{p}-kr">{llave(780 - 120 * 1.1, 1278, 1.1)}</g></g>' + LIGHT(p, 540, 1800, 800, "fl", .2) + DARK(.18)
    html, css = TITLE2(p, "CIERRA", "CON LLAVE", 292, 130, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .3, 1, .12, 25) + FLK(f".{p}-fl", d, .6, 1, .13, 26)
    js += FT(f"#{p}-ki", {"x": -520, "opacity": 0}, {"x": 0, "opacity": 1, "duration": .4, "ease": "power2.out", "immediateRender": False}, round(max(.1, tk), 3)) + FT(f"#{p}-kr", {"rotation": 0, "svgOrigin": "780 1278"}, {"rotation": -90, "duration": .35, "ease": "power2.inOut", "immediateRender": False}, round(tt, 3))
    js += SHAKE(p, tt + .3, 8, 4, .04) + TIN(f"#{p}-t", T(p, 13, 8, -.1), d - .5)
    return wrap(p, s, js, html, css)



# ---------------------------------------------------------------- helpers de la minihistoria (escenas 30-42)
def GIFT(x, y, w, h, col, rib="#ffd27a", cls=None):
    c = f' class="{cls}"' if cls else ""
    return (f'<g{c}><rect x="{x - w / 2}" y="{y - h}" width="{w}" height="{h}" rx="6" fill="{col}"/><rect x="{x - 7}" y="{y - h}" width="14" height="{h}" fill="{rib}"/><rect x="{x - w / 2}" y="{y - h / 2 - 7}" width="{w}" height="14" fill="{rib}"/>'
            f'<path d="M{x} {y - h} q-26 -34 -38 -8 q22 14 38 8 q16 6 38 -8 q-12 -26 -38 8z" fill="{rib}"/></g>')

def VENTANA_BOLA(p, i, wx, wy, ww, wh, r_glow=360):
    """la bola vista a través de una ventana (recortada al marco); devuelve el svg y deja los travesaños encima"""
    return (f'<clipPath id="{p}-wc"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}"/></clipPath><g clip-path="url(#{p}-wc)">' + LLM(i, p, r_glow=r_glow) + '</g>'
            f'<path d="M{wx + ww / 2} {wy} L{wx + ww / 2} {wy + wh} M{wx} {wy + wh / 2} L{wx + ww} {wy + wh / 2}" stroke="#2a1a10" stroke-width="8"/>')

# ---------------------------------------------------------------- 30 · tarjeta «MINIHISTORIA»
def s30():
    p = "s30"; d = DUR[p]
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

# ---------------------------------------------------------------- 31 · una finca de Santander (ámbar)
def s31():
    p = "s31"; d = DUR[p]
    s = BG_CAMPO(p, 31, 1290, (860, 560, 80), stars_n=70, rows=2, **AMBR) + finca(f"{p}f", p, 540, 1470, 1.35, True, wall="#e8d6bc") + cow(f"{p}c", p, 150, 1720, .8, 1, tint="amber") + fireflies(p, 10, 311, 1000, 1600) + WARM(.1) + LIGHT(p, 540, 1150, 700, "fl", .16)
    html = f'<div id="{p}-lab">FINCA EN SANTANDER</div>'; css = TITLE_CSS(f"#{p}-lab", 300, 92, "#ffd27a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + CPJS(p, d) + FIRE(p, 10) + COW(f"{p}c", d) + FLK(f".{p}-fl", d, .6, 1, .14, 31) + FT(f"#{p}-lab", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": .4, "ease": "power2.out"}, .08) + TO(f"#{p}-lab", {"opacity": 0, "duration": .3}, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 32 · una abuela le daba todo a su nieto (regalos)
def s32():
    p = "s32"; d = DUR[p]; tt = T(p, 14, 11, -.1)
    gifts = GIFT(480, 1760, 140, 110, "#c0443a", cls=f"{p}-gf") + GIFT(620, 1760, 120, 150, "#3a8a6a", cls=f"{p}-gf") + GIFT(550, 1650, 110, 90, "#5a78c0", "#ffe8a0", cls=f"{p}-gf") + f'<g class="{p}-gf">{bolsa_monedas(430, 1760, 1.3)}</g>'
    hs, hj = HEARTS(p, 7, 200, 900, 1250, tt, 2.0, 7)
    s = cuarto(p, "#6a4426", "#3a2412", "#2a1a3a", (80, 360, 220, 300)) + WARM(.12) + ABU(f"{p}a", p, 250, 1760, 1.75, "calm") + NIETO(f"{p}n", p, 830, 1760, 2.6, True, "laugh", color="#c0443a") + gifts + hs + LIGHT(p, 540, 1200, 800, "fl", .14)
    html, css = TITLE2(p, "LE DABA", "TODO", 292, 140, "#ffe6b0", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FLK(f".{p}-fl", d, .6, 1, .14, 32) + hj + ARMS(f"{p}a", -40, 40) + ARMS(f"{p}n", 150, -150) + PBREATH(f"{p}a", d, 3, 1.4) + PBREATH(f"{p}n", d, 5, .5)
    js += GROW(f".{p}-gf", max(.3, tt - .1), .5, (.3, 1)) + TIN(f"#{p}-t", T(p, 14, 11, -.15), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · una noche, él vio una luz rondando la casa (por la ventana)
def s33():
    p = "s33"; d = DUR[p]
    wx, wy, ww, wh = 200, 560, 680, 640
    s = cuarto(p, "#4a2e1c", "#241408", "#0a1430", (wx, wy, ww, wh))
    s += VENTANA_BOLA(p, f"{p}b", wx, wy, ww, wh) + LIGHT(p, 540, 1000, 800, "fl", .16) + NIETO(f"{p}n", p, 540, 1900, 3.6, True, "calm", "back")
    html, css = TITLE2(p, "UNA NOCHE", "", 292, 140, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + MOVE(f"{p}b", 300, 780, 0, d, 1150, 1090, .5, .4, "sine.inOut") + BOB(f"{p}b", d, 10, .9) + FLAME(f"{p}b", d) + FLK(f".{p}-fl", d, .5, 1, .13, 33) + PBREATH(f"{p}n", d, 4, 1.6) + FT(f"#{p}n-head", {"rotation": -3, "svgOrigin": "0 40"}, {"rotation": 3, "duration": 1.8, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.8))}, 0) + TIN(f"#{p}-t", T(p, 15, 1, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 34 · y se burló (se ríe)
def s34():
    p = "s34"; d = DUR[p]; tm = T(p, 15, 11, -.2)
    s = cuarto(p, "#6a4426", "#3a2412", "#0a1430", (740, 360, 230, 330)) + WARM(.1) + NIETO(f"{p}n", p, 430, 1850, 2.9, True, "laugh") + LIGHT(p, 540, 1100, 800, "fl", .12)
    s += "".join(f'<text class="{p}-ja" x="{x}" y="{y}" font-family="Oswald" font-weight="700" font-size="{sz}" fill="#ffd27a" text-anchor="middle" opacity="0">JA</text>' for x, y, sz in ((760, 1250, 120), (230, 1180, 96), (900, 1420, 84)))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FLK(f".{p}-fl", d, .6, 1, .14, 34) + ARMS(f"{p}n", 55, -150) + FLOATUP(f".{p}-ja", max(.1, tm - .2), -240, 0, 1.4, .22, 10, (.7, 1.1))
    js += FT(f"#{p}n-body", {"y": 0}, {"y": -12, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .2))}, 0) + FT(f"#{p}n-head", {"rotation": -9, "svgOrigin": "0 40"}, {"rotation": 9, "duration": .26, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .26))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 35 · eso son cuentos de viejas
def s35():
    p = "s35"; d = DUR[p]; tc = T(p, 15, 14, -.15)
    s = cuarto(p, "#6a4426", "#3a2412", "#0a1430", (700, 520, 280, 420)) + WARM(.1) + VENTANA_BOLA(p, f"{p}b", 700, 520, 280, 420, 300) + NIETO(f"{p}n", p, 340, 1850, 2.9, True, "laugh") + LIGHT(p, 540, 1100, 800, "fl", .12)
    html, css = TITLE2(p, "CUENTOS", "DE VIEJAS", 292, 130, "#ffe6b0", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + MOVE(f"{p}b", 760, 920, 0, d, 840, 800, .22, .3, "sine.inOut") + FLAME(f"{p}b", d) + FLK(f".{p}-fl", d, .6, 1, .14, 35) + ARMS(f"{p}n", 30, -20) + FT(f"#{p}n-aR", {"rotation": -80, "svgOrigin": "0 0"}, {"rotation": -140, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .3))}, round(tc, 3))
    js += FT(f"#{p}n-head", {"rotation": -5, "svgOrigin": "0 40"}, {"rotation": 5, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .3))}, 0) + FT(f"#{p}n-body", {"y": 0}, {"y": -8, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .2))}, 0) + TIN(f"#{p}-t", T(p, 15, 12, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 36 · dejó la puerta abierta, y la luz entró
def s36():
    p = "s36"; d = DUR[p]; ta = T(p, 16, 3, -.25); te = T(p, 16, 6, -.05)
    h1, c1 = TITLE2(f"{p}x", "PUERTA", "ABIERTA", 292, 130, "#f6f1de", "#ffcf6e"); h2, c2 = TITLE2(f"{p}y", "LA LUZ", "ENTRÓ", 292, 130, "#f6f1de", "#ff9a30")
    s = BG_CAMPO(p, 36, 1290, (160, 560, 80), stars_n=100, rows=2) + finca(f"{p}f", p, 540, 1540, 1.7, True, wall="#d8cbb4") + LLM(f"{p}b", p, r_glow=400) + LIGHT(p, 540, 1400, 800, "fl", .18)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + CPJS(p, d) + SET(f"#{p}b", {"opacity": 1}, 0) + DOOR(f"{p}f", ta, ta + .45, 1.0, .1, "power2.out") + FT(f"#{p}f-in", {"opacity": 0}, {"opacity": 1, "duration": .4, "immediateRender": False}, round(ta, 3)) + FT(f"#{p}f-spill", {"opacity": 0}, {"opacity": .9, "duration": .4, "immediateRender": False}, round(ta, 3))
    js += MOVE(f"{p}b", -140, 380, ta + .3, te, 1470, 1420, .6, .5, "power1.inOut") + MOVE(f"{p}b", 380, 548, te, te + .55, 1420, 1390, .5, .16, "power2.in") + TO(f"#{p}b", {"opacity": 0, "duration": .2}, round(te + .45, 3)) + FLAME(f"{p}b", d) + FLK(f".{p}-fl", d, .5, 1, .13, 36)
    js += TIN(f"#{p}x-t", max(.1, ta - .1), te - .55) + TIN(f"#{p}y-t", te - .1, d - .5)
    return wrap(p, s, js, h1 + h2, c1 + c2)

# ---------------------------------------------------------------- 37 · no lo buscó a él (pasa junto a su cama sin detenerse)
def s37():
    p = "s37"; d = DUR[p]
    s = cuarto(p, "#4a2e1c", "#241408", "#0a1430", (110, 330, 240, 340)) + cama(f"{p}c", p, 540, 1640, 1.7, "nieto", "#3a5a8a") + LLM(f"{p}b", p, r_glow=420) + LIGHT(p, 540, 1200, 800, "fl", .16)
    html, css = TITLE2(p, "NO LO", "BUSCÓ", 292, 140, "#ffe6b0", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + MOVE(f"{p}b", -160, 1240, .1, d, 1230, 1190, .7, .6, "power1.inOut") + BOB(f"{p}b", d, 10, .7) + FLAME(f"{p}b", d) + FLK(f".{p}-fl", d, .5, 1, .13, 37) + FT(f"#{p}c-cov", {"y": 0}, {"y": -4, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .8))}, 0) + TIN(f"#{p}-t", .1, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · se quedó junto a la cama de la abuela hasta el amanecer
def s38():
    p = "s38"; d = DUR[p]; tw = T(p, 17, 16, -.2)
    s = cuarto(p, "#4a2e1c", "#241408", "#16264a", (90, 330, 240, 340)) + f'<path class="{p}-mb" d="M90 330 L330 330 L820 1650 L380 1650Z" fill="#ffd9a0" opacity="0"/>'
    s += cama(f"{p}c", p, 520, 1650, 1.6, "abuela") + LLM(f"{p}b", p, face="abuela", eyes="closed", r_glow=420) + LIGHT(p, 520, 1300, 800, "fl", .2)
    html, css = TITLE2(p, "HASTA EL", "AMANECER", 292, 130, "#ffe6b0", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + PLACE(f"{p}b", 540, 1330, 1.1) + BOB(f"{p}b", d, 12, 1.3) + FLAME(f"{p}b", d, 0, .7, .32) + FLK(f".{p}-fl", tw, .5, 1, .13, 38) + FT(f"#{p}c-cov", {"y": 0}, {"y": -4, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9))}, 0)
    js += TO(f"#{p}-win", {"fill": "#f4b878", "duration": .9, "ease": "power1.in"}, round(tw, 3)) + TO(f".{p}-mb", {"opacity": .28, "duration": .9, "ease": "power1.in"}, round(tw, 3)) + OUT(f"{p}b", tw + .35, .6) + TO(f".{p}-fl", {"opacity": 0, "duration": .6}, round(tw + .3, 3)) + TIN(f"#{p}-t", T(p, 17, 14, -.2), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 39 · y esa mañana, por primera vez (amanecer en la finca)
def s39():
    p = "s39"; d = DUR[p]
    s = BG_CAMPO(p, 39, 1280, None, stars_n=0, rows=2, extra=sun(p, 540, 1240, 100), **DAWN) + finca(f"{p}f", p, 540, 1480, 1.45, True, wall="#f0e4cc") + hen(f"{p}h0", p, 200, 1720, 1.1, 1) + hen(f"{p}h1", p, 860, 1760, 1.0, -1)
    s += NIETO(f"{p}n", p, 540, 1800, 2.2, True, "calm", "front") + smoke(p, 700, 1170, 5, "smk", "#fff3d8", 10, .5)
    html, css = TITLE2(p, "POR PRIMERA", "VEZ", 292, 120, "#2a1a10", "#8a3a14")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + CPJS(p, d) + HEN(f"{p}h0", d) + HEN(f"{p}h1", d, .6) + FLOATUP(f".{p}-smk", .1, -230, 0, 2.2, .4, 5, (.8, 1.3)) + BLINK(f"{p}n", [.4, 1.3]) + PBREATH(f"{p}n", d, 4, 1.4) + ARMS(f"{p}n", 8, -8) + TIN(f"#{p}-t", T(p, 18, 3, -.2), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 40 · la abuela le dijo: «no.»
def s40():
    p = "s40"; d = DUR[p]; tn = T(p, 18, 10, -.08); tg = T(p, 18, 9, -.1)
    s = cuarto(p, "#8a6a44", "#5a3a22", "#f4b878", (80, 760, 220, 300)) + WARM(.1) + ABU(f"{p}a", p, 710, 1650, 1.5, "calm", "front") + NIETO(f"{p}n", p, 220, 1770, 2.4, True, "calm", "back")
    s += f'<g id="{p}-bub" opacity="0">' + globo(540, 640, 560, 320, "NO.", (1, 1), 240, i=f"{p}g") + '</g>'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + BLINK(f"{p}a", [.5, 1.4]) + PBREATH(f"{p}a", d, 3, 1.4) + PBREATH(f"{p}n", d, 4, 1.4) + ARMS(f"{p}a", 8, -8) + ARMS(f"{p}n", 8, -8)
    js += FT(f"#{p}a-aR", {"rotation": -10, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .3, "ease": "back.out(1.6)", "immediateRender": False}, round(tg, 3))
    js += FT(f"#{p}-bub", {"opacity": 0, "scale": .3, "svgOrigin": "640 790"}, {"opacity": 1, "scale": 1, "duration": .3, "ease": "back.out(2.2)", "immediateRender": False}, round(tn, 3)) + SHAKE(p, tn + .05, 14, 6, .045)
    js += FT(f"#{p}n-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -10, "duration": .4, "ease": "power2.out", "immediateRender": False}, round(tn + .1, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · ¿ya cerraste la puerta? (la puerta entreabierta, la luz al fondo)
def s41():
    p = "s41"; d = DUR[p]; tc = T(p, 19, 3, -.15)
    s = cuarto(p, "#22150c", "#120a05", "#0a1430", (-500, -500, 10, 10)) + f'<clipPath id="{p}-dc"><rect x="300" y="520" width="480" height="1280"/></clipPath>'
    s += f'<rect x="284" y="504" width="512" height="1296" fill="#0c0602"/><g clip-path="url(#{p}-dc)"><rect x="300" y="520" width="480" height="1280" fill="#2a1408"/><circle class="{p}-fl" cx="540" cy="1250" r="620" fill="url(#{p}-fire)"/>' + LLM(f"{p}b", p, r_glow=420) + '</g>'
    s += f'<g id="{p}-dl"><rect x="300" y="520" width="480" height="1280" fill="#5a3a22"/><path d="M420 520 L420 1800 M540 520 L540 1800 M660 520 L660 1800" stroke="#000" stroke-opacity=".25" stroke-width="5"/><rect x="300" y="520" width="480" height="1280" fill="none" stroke="#2a1a10" stroke-width="10"/><circle cx="730" cy="1180" r="12" fill="#d8b36a"/></g>'
    s += f'<path class="{p}-fl" d="M300 1800 L780 1800 L1120 1930 L-40 1930Z" fill="url(#{p}-fire)" opacity=".5"/>' + DARK(.2)
    html, css = TITLE2(p, "¿CERRASTE", "LA PUERTA?", 292, 112, "#f6f1de", "#ff9a30")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + FLK(f".{p}-fl", d, .5, 1, .13, 41) + FT(f"#{p}-dl", {"scaleX": .42, "transformOrigin": "0% 50%"}, {"scaleX": .2, "duration": d, "ease": "power1.inOut", "immediateRender": False}, 0)
    js += MOVE(f"{p}b", 600, 560, 0, d, 1380, 1330, .2, .62, "power1.in") + FLAME(f"{p}b", d, 0, 1.1) + SHAKE(p, tc + .1, 6, 4, .05) + TIN(f"#{p}-t", tc, d - .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 42 · tarjeta final (cierra la puerta)
def s42():
    p = "s42"; d = DUR[p]
    s = defs(p) + sky(p) + stars(p, 42, 90, 1000) + hills(p, 1500, "#070b18", 5, 60) + f'<rect y="1500" width="1080" height="420" fill="#04060d"/>' + fog(p, [1500, 1680], .2)
    s += BADGE(p, 540, 654, .36) + finca(f"{p}f", p, 540, 1700, .85, True, wall="#cfc3ac")
    html = (f'<div id="{p}-top"><span>¿CERRASTE LA PUERTA?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Colombia</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 76, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:38px; font-weight:400; letter-spacing:.24em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FOG(p)
    js += SET(f"#{p}f-in", {"opacity": 1}, 0) + SET(f"#{p}f-spill", {"opacity": .85}, 0) + DOOR(f"{p}f", 1.7, 1.98, .12, 1.0) + TO(f"#{p}f-in", {"opacity": 0, "duration": .12}, 1.88) + TO(f"#{p}f-spill", {"opacity": 0, "duration": .15}, 1.9) + SHAKE(p, 1.98, 6, 4, .04)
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


