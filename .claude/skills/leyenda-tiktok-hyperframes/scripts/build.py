#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'La Llorona' (9:16).  Uso: python3 tools/build.py [--audio]"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
from art import *

V = json.load(open("tools/voice.json", encoding="utf-8"))
LINES = [v["text"] for v in V]; D = [v["dur"] for v in V]
WORDS = json.load(open("tools/words.json", encoding="utf-8")) if os.path.exists("tools/words.json") else None
GAP = {0: .55, 6: .35, 7: .9, 14: .55, 15: .6, 18: .5}      # silencio extra tras la línea (índice base 0)
starts, t = [], 0.5
for i, d in enumerate(D):
    starts.append(round(t, 3)); t += d + 0.42 + GAP.get(i, 0)
EL = json.load(open("tools/el.json")) if os.path.exists("tools/el.json") else None   # narración continua importada (el_import.py)
if EL: starts = EL["starts"]
END = round(starts[-1] + D[-1] + 3.6, 2)
def at(l, f=0.0): return starts[l] + D[l] * f

# ------------------------------------------------------------ escenas: (id, línea, fracción)
SCENE_DEF = [("s01",0,0),("s02",0,.55),("s03",1,0),("s04",1,.5),("s05",2,0),("s06",3,0),("s07",3,.55),("s08",4,0),("s09",4,.55),
             ("s10",5,0),("s11",6,0),("s12",6,.62),("s13",7,0),("s14",8,0),("s15",9,0),("s16",10,0),("s17",10,.55),("s18",11,0),
             ("s19",12,0),("s20",12,.6),("s21",13,0),("s22",14,0),("s23",15,0),("s24",15,.5),("s25",16,0),("s26",17,0),("s27",17,.55),
             ("s28",18,0),("s29",19,0)]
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

# --- (ep. 4-5) mover/escalar un rig SIN el salto de origen de GSAP: el rig va en un <g id="{i}-mv"> sin transform
# --- MV/MOVE v2 (ep. 7): traslación en {i}-mv (sin origen) y escala en {i}-sc (svgOrigin 0 0): sin acoplamiento de origen entre x/y y scale
# (con un solo envoltorio, las cadenas de tweens x/y/scale con svgOrigin dejaban la figura en sitios equivocados)
def MV(i, rig):
    """envoltorio doble sin transform: {i}-mv (x,y) > {i}-sc (scale). Dibuja el rig en (0,0) a escala 1 y muévelo con MOVE/PLACE"""
    return f'<g id="{i}-mv"><g id="{i}-sc">{rig}</g></g>'

def MOVE(i, x0, x1, t0, t1, y0=0, y1=None, s0=None, s1=None, ease="none", imm=True):
    y1v = y0 if y1 is None else y1; du = round(max(.01, t1 - t0), 3)
    js = FT(f"#{i}-mv", {"x": x0, "y": y0}, {"x": x1, "y": y1v, "duration": du, "ease": ease, "immediateRender": imm}, round(t0, 3))
    if s0 is not None:
        js += FT(f"#{i}-sc", {"scale": s0, "svgOrigin": "0 0"}, {"scale": s0 if s1 is None else s1, "duration": du, "ease": ease, "immediateRender": imm}, round(t0, 3))
    return js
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

# =========================================================== ESCENAS
def s01():
    p = "s01"; d = DUR[p]
    s = BG_NIGHT(p, (790, 760, 105), 1190, seed=11, nbats=2, shoot_t=3.1, shoot_xy=(90, 95))
    s += llorona(f"{p}f", p, 300, 1205, .34, "back")
    s += fog(p, [1230, 1360, 1580], .2) + f'<g class="{p}-near">' + reeds(p, 1920, 26, 3, "#03060d", (430, 820)) + reeds(p, 1920, 9, 5, "#02040a", (820, 1100)) + '</g>' + fireflies(p, 10, 4, 1260, 1760)
    html = f'<div id="{p}-title"><span class="t1">LA LLORONA</span><span class="t2">Leyenda de Colombia</span></div>'
    css = f'''#{p}-title {{ position:absolute; left:0; right:0; top:330px; text-align:center; font-family:"Oswald",sans-serif; color:#f6f1de; text-shadow:0 6px 30px rgba(0,0,0,.8); }}
    #{p}-title .t1 {{ display:block; font-size:132px; font-weight:700; letter-spacing:.06em; }} #{p}-title .t2 {{ display:block; font-size:40px; font-weight:400; letter-spacing:.32em; text-transform:uppercase; margin-top:6px; color:#c8d4ea; }}'''
    js = CAM(p, 1.0, 1.12, 0, -26, 0, -30) + FOG(p) + SHIM(p) + REEDS(p) + FIRE(p, 10)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26}, {"opacity": 1, "y": 0, "duration": .55, "ease": "power2.out"}, .05) + TO(f"#{p}-title", {"opacity": 0, "duration": .5}, d - 1.1)
    js += FT(f"#{p}f-pos", {"opacity": 0}, {"opacity": 1, "duration": 1.4}, 1.2) + SWAY(f"#{p}f-hairb", 2, d, "0 -300")
    return wrap(p, s, js, html, css)

def s02():
    p = "s02"; d = DUR[p]
    s = defs(p, "night") + sky(p) + stars(p, 21, 70, 760) + moon(p, 540, 600, 130) + wisps(p, 31, [330, 520, 760, 900], "#7d93cf", .15) + shoot(p, 700, 120)
    s += river(p, 980, "#040a18", "#0f2244", 540, 220) + fishjump(p, 760, 1250)
    s += RINGS_SVG(p, 540, 1380, 5, "#bcd4ff") + fog(p, [1050, 1250, 1500], .2)
    s += f'<g class="{p}-near">' + reeds(p, 1920, 22, 8, "#02040a", (500, 980), 0, 380) + reeds(p, 1920, 22, 9, "#02040a", (500, 980), 700, 1080) + '</g>'
    s += fireflies(p, 8, 6, 1100, 1600)
    s += f'<g id="{p}-eyes" opacity="0"><circle cx="300" cy="1180" r="9" fill="#e8f2ff"/><circle cx="338" cy="1180" r="9" fill="#e8f2ff"/><circle cx="300" cy="1180" r="26" fill="#cfe0ff" opacity=".3" filter="url(#{p}-soft)"/><circle cx="338" cy="1180" r="26" fill="#cfe0ff" opacity=".3" filter="url(#{p}-soft)"/></g>'
    js = CAM(p, 1.0, 1.18, 0, 0, 0, 40) + FOG(p, 220) + SHIM(p) + REEDS(p, 2.4) + FIRE(p, 8) + FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0)
    js += FISH(p, 700, 1260, d*.28) + SHOOT(p, 1.0)
    js += RINGS_JS(p, 540, 1380, .3, 5, .6, 2.8, 7, .6, sy=2.4)
    js += FT(f"#{p}-eyes", {"opacity": 0}, {"opacity": .9, "duration": .5}, d*.55) + TO(f"#{p}-eyes", {"opacity": 0, "duration": .2}, d*.55 + 1.1)
    return wrap(p, s, js)

def s03():
    p = "s03"; d = DUR[p]
    s = defs(p, "day") + sky(p) + sun(p, 760, 840, 70) + rays(p, 760, 840, 8, "#fff3c9", .13, 96, 1900) + clouds(p, 5, [330, 470, 640, 780], "#fff", .55)
    s += birds(p, 7, 14, 360, 1.05, "#3b4b63") + birds(p, 5, 19, 560, .7, "#3b4b63", "flock2", 60)
    s += f'<g class="{p}-far">' + mountains(p, 1180, [("#8fb3c8", 420, "#cfe6ee"), ("#5f8f9c", 340, "#a7cfd0"), ("#3d7a62", 260, "#7fb48a")]) + '</g>'
    s += hills(p, 1320, "#4d8a52", 4, 90, "#8fcf8a")
    s += f'<g class="{p}-mid">' + church(p, 600, 1430, .8) + house(p, 400, 1455, .42, False, seed=1) + house(p, 780, 1450, .38, False, seed=2) + house(p, 250, 1440, .34, False, seed=3) + house(p, 900, 1465, .36, False, seed=4)
    s += tree(120, 1470, .7) + tree(980, 1480, .6) + palm_banana(60, 1490, .8) + '</g>'
    s += f'<g id="{p}-smoke" opacity=".5"><ellipse cx="420" cy="1260" rx="30" ry="46" fill="#fff" filter="url(#{p}-soft)"/><ellipse cx="438" cy="1190" rx="42" ry="56" fill="#fff" filter="url(#{p}-soft)"/></g>'
    s += hills(p, 1560, "#3d7a42", 8, 70, "#6fbf6a") + terraces(p, 1580, 1690, "#2c6a3a", "#79c46e", 5, 4) + hills(p, 1700, "#2f6636", 9, 50)
    s += person(f"{p}w1", p, 420, 1548, .2, "man", "front", "calm", True, shirt="#f3efe2", pants="#4a3a2a", shadow=False) + person(f"{p}w2", p, 740, 1552, .2, "woman", "front", "calm", False, skin="#c58a68", hair="#14100e", shirt="#f4ead6", skirt="#3a7ac9", shadow=False)
    s += cow(f"{p}c1", p, 240, 1670, .68) + cow(f"{p}c2", p, 700, 1745, .88, -1) + cow(f"{p}c3", p, 935, 1625, .46) + haystack(520, 1690, .55)
    s += f'<g class="{p}-near">' + palm_banana(150, 1920, 1.4, "#256a34", "#3a8c4a") + palm_banana(960, 1920, 1.5, "#256a34", "#3a8c4a") + '</g>'
    js = CAM(p, 1.0, 1.12, 40, -40, 0, -10) + CLOUDS(p, 220) + PAR(p, "far", 10, -14) + PAR(p, "mid", 30, -34) + PAR(p, "near", 60, -70)
    js += FLOCK(p, .2, d * .95, 7) + FLOCK(p, 1.2, d * .9, 5, "flock2", -300, 1450, 26, .24) + COW(f"{p}c1", d) + COW(f"{p}c2", d, .7) + COW(f"{p}c3", d, 1.3)
    js += WALK(f"{p}w1", 420, 500, 0, d, .5, 22, ("aL", "aR"), 2) + WALK(f"{p}w2", 740, 660, 0, d, .5, 22, ("aL", "aR"), 2)
    js += FT(f"#{p}-smoke", {"y": 0, "opacity": .5}, {"y": -90, "opacity": 0, "duration": 3.2, "ease": "sine.out", "repeat": 3}, 0)
    return wrap(p, s, js)

def s04():
    p = "s04"; d = DUR[p]
    s = defs(p, "day") + sky(p) + sun(p, 200, 700, 60) + rays(p, 200, 700, 7, "#fff3c9", .12, 70, 1900) + clouds(p, 6, [380, 560], "#fff", .5) + birds(p, 6, 23, 330, .9, "#3b4b63")
    s += hills(p, 1230, "#4d8a52", 4, 90, "#8fcf8a") + mountains(p, 1150, [("#8fb3c8", 300, "#cfe6ee")])
    s += f'<rect y="1380" width="1080" height="540" fill="#6a8f4a"/><path d="M0 1700 Q540 1560 1080 1700 L1080 1920 L0 1920Z" fill="#8a6c46"/>'
    s += f'<g class="{p}-mid">' + house(p, 540, 1620, 1.75, False, "#f2e8d4", "#b5532f", seed=7) + '</g>'
    jar = '<g transform="translate(-46,-90)"><path d="M-22 0 Q-30 -40 -14 -56 L14 -56 Q30 -40 22 0Z" fill="#b5532f"/><rect x="-10" y="-66" width="20" height="12" fill="#8a3a22"/><path d="M-26 -30 Q0 -22 26 -30" stroke="#f2c14e" stroke-width="4" fill="none"/></g>'
    s += person(f"{p}m", p, 310, 1740, 1.55, "woman", "front", "calm", hat=False, skin="#c58a68", hair="#14100e", shirt="#f4ead6", skirt="#c0392b", hold=jar)
    s += dog(f"{p}d", p, 610, 1890, 1.4, 1) + hen(f"{p}h1", p, 140, 1885, 1.1, 1) + hen(f"{p}h2", p, 290, 1912, .92, -1)
    s += f'<g class="{p}-near">' + palm_banana(990, 1920, 1.5, "#256a34", "#3a8c4a") + '</g>'
    js = CAM(p, 1.0, 1.1, 0, 20, 0, -30) + CLOUDS(p) + IDLE(f"{p}m", d) + BLINK(f"{p}m", [1.2, 3.4, 5.1]) + PAR(p, "mid", 0, -10)
    js += FLOCK(p, .1, d, 6) + DOG(f"{p}d", d) + HEN(f"{p}h1", d, .3) + HEN(f"{p}h2", d, .9)
    js += FT(f"#{p}m-aR", {"rotation": 4, "svgOrigin": "0 0"}, {"rotation": -4, "duration": 2.4, "ease": "sine.inOut", "repeat": 3, "yoyo": True}, 0)
    return wrap(p, s, js)

def s05():
    p = "s05"; d = DUR[p]
    s = defs(p, "day") + sky(p) + clouds(p, 9, [260, 420], "#fff", .5) + birds(p, 6, 31, 330, .85, "#3b4b63")
    s += mountains(p, 1180, [("#8fb3c8", 260, "#cfe6ee")]) + f'<rect y="1180" width="1080" height="740" fill="#d8c6a2"/>'
    s += f'<g class="{p}-far">' + house(p, 140, 1480, .9, False, "#f2e8d4", "#b5532f", seed=1) + house(p, 960, 1480, .9, False, "#f6dcc0", "#8a3a2a", seed=2) + stall(p, 300, 1520, .55) + well(660, 1520, .7) + '</g>'
    # banderines
    cols = ["#e0457b", "#f2c14e", "#3a9ad9", "#4ab870", "#e86f3c"]
    s += f'<path d="M-20 520 Q540 660 1100 500" stroke="#3a2a1c" stroke-width="4" fill="none"/><g id="{p}-flags">' + "".join(f'<path d="M{k*66-10} {540+ (k*66-540)**2/2500} l24 0 l-12 38Z" fill="{cols[k%5]}"/>' for k in range(0, 17)) + '</g>'
    s += f'<path d="M0 1500 Q540 1440 1080 1500 L1080 1920 L0 1920Z" fill="#bfa77c"/>'
    bk = '<g transform="translate(-48,-70)"><path d="M-24 0 L24 0 L30 -34 L-30 -34Z" fill="#a8742c"/><circle cx="-8" cy="-42" r="12" fill="#e0457b"/><circle cx="10" cy="-44" r="11" fill="#f2c14e"/><circle cx="2" cy="-54" r="10" fill="#4ab870"/></g>'
    s += hen(f"{p}h1", p, 760, 1610, .78, -1) + hen(f"{p}h2", p, 840, 1640, .64, 1) + dog(f"{p}d", p, 980, 1885, 1.15, -1)
    s += person(f"{p}a", p, 150, 1720, 1.35, "man", "front", "calm", True, shirt="#f3efe2", pants="#4a3a2a", flip=1, vest="#3a5a8a", mustache=True)
    s += person(f"{p}b", p, 930, 1700, 1.3, "woman", "front", "calm", False, skin="#b9795a", hair="#2a1a14", shirt="#efe6d2", skirt="#3a7ac9", flip=-1, hairstyle="bun", apron="#fff4e0", flower="#e0457b")
    s += person(f"{p}m", p, 540, 1790, 1.7, "woman", "front", "calm", False, skin="#c58a68", hair="#14100e", shirt="#f4ead6", skirt="#c0392b", hold=bk)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -26) + CLOUDS(p) + PAR(p, "far", 14, -16) + SWAY(f"#{p}-flags", 1.3, d, "540 520")
    js += FLOCK(p, .3, d, 6) + HEN(f"{p}h1", d, .2) + HEN(f"{p}h2", d, .8) + DOGRUN(f"{p}d", 1060, 80, 0, d, .4)
    js += WALK(f"{p}m", 420, 660, 0, d, .7, 12, ("aL",), 4)
    js += IDLE(f"{p}a", d) + IDLE(f"{p}b", d) + BLINK(f"{p}m", [1.0, 2.8]) + FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 150, "duration": .6, "ease": "back.out", "repeat": 5, "yoyo": True, "repeatDelay": .3}, .4)
    js += FT(f"#{p}b-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .6, "ease": "back.out", "repeat": 5, "yoyo": True, "repeatDelay": .3}, .9)
    return wrap(p, s, js)

def s06():
    p = "s06"; d = DUR[p]
    s = defs(p, "dusk") + sky(p) + sun(p, 300, 1000, 80) + rays(p, 300, 1000, 9, "#ffd9a0", .1, 110, 1900) + clouds(p, 4, [340, 520, 700], "#ffc9a0", .35) + birds(p, 7, 41, 470, 1.1, "#3a2a42") + birds(p, 4, 43, 720, .7, "#3a2a42", "flock2", 56)
    s += mountains(p, 1220, [("#4a2f4f", 300, "#d58a6a"), ("#2f2145", 230, "#a05a5a")]) + hills(p, 1330, "#2f2a3a", 5, 70)
    s += f'<path d="M0 1480 Q540 1400 1080 1480 L1080 1920 L0 1920Z" fill="#3a2a2a"/>'
    s += tree(820, 1640, 2.1, "#2a1c16", "#2f4a3a", "#3d6046") + fence(0, 330, 1530, "#2a1c16", 70, 46) + cow(f"{p}c", p, 140, 1505, .52, 1, tint="dusk")
    s += person(f"{p}a", p, 380, 1740, 1.6, "man", "side", "calm", True, shirt="#f3efe2", poncho=("#a8452f", "#f2c14e"), tint="dusk")
    s += person(f"{p}m", p, 660, 1740, 1.6, "woman", "side", "calm", False, skin="#c58a68", hair="#14100e", shirt="#f4ead6", skirt="#c0392b", flip=-1, tint="dusk")
    s += f'<g id="{p}-hearts">' + "".join(f'<path class="{p}-heart" d="M0 0 C-10 -12 -26 0 0 22 C26 0 10 -12 0 0Z" transform="translate({500+k*38},{1300-k*8}) scale({1+ (k%3)*.3})" fill="#ff6f8f" opacity="0"/>' for k in range(6)) + '</g>'
    js = CAM(p, 1.0, 1.14, 20, -20, 0, -20) + CLOUDS(p) + IDLE(f"{p}a", d) + IDLE(f"{p}m", d) + BLINK(f"{p}m", [1.4, 3.0]) + BLINK(f"{p}a", [2.0])
    js += FLOCK(p, .2, d, 7) + FLOCK(p, 1.0, d * .9, 4, "flock2", -300, 1450, 22, .26) + COW(f"{p}c", d)
    js += FT(f".{p}-heart", {"y": 0, "opacity": 0}, {"y": -260, "opacity": .9, "duration": 2.4, "stagger": .5, "ease": "power1.out"}, .4) + FT(f".{p}-heart", {"opacity": .9}, {"opacity": 0, "duration": .8, "stagger": .5}, 1.6)
    js += SWAY(f"#{p}m-hairb", 2.4, d, "0 -300")
    return wrap(p, s, js)

def s07():
    p = "s07"; d = DUR[p]
    s = defs(p, "dusk") + sky(p) + sun(p, 800, 1080, 90) + rays(p, 800, 1080, 9, "#ffd9a0", .1, 120, 1900) + clouds(p, 8, [340, 520, 780], "#ffd2a8", .4) + birds(p, 6, 47, 820, .8, "#3a2a42")
    s += mountains(p, 1260, [("#5a3a4f", 260, "#e29a70"), ("#3a2a45", 200, "#b0644e")]) + hills(p, 1380, "#4a6a3a", 6, 70, "#a6c860") + hills(p, 1540, "#3a5a32", 8, 60)
    s += house(p, 880, 1500, .7, True, "#f2e8d4", "#b5532f", seed=3) + tree(120, 1560, 1.3)
    s += f'<g id="{p}-kite" transform="translate(300,620)"><path d="M0 -60 L44 0 L0 80 L-44 0Z" fill="#e0457b"/><path d="M0 -60 L44 0 L0 80Z" fill="#f2c14e"/><path d="M0 -60 L0 80 M-44 0 L44 0" stroke="#fff" stroke-width="3"/><path d="M0 80 Q-30 130 10 180 Q40 230 0 280" stroke="#e0457b" stroke-width="6" fill="none"/></g>'
    s += f'<path d="M300 700 Q360 1000 560 1500" stroke="#fff" stroke-opacity=".6" stroke-width="2.5" fill="none"/>'
    s += f'<path d="M0 1640 Q540 1580 1080 1640 L1080 1920 L0 1920Z" fill="#2f4a2c"/>'
    s += child(f"{p}k1", p, 330, 1740, 2.1, True, "dusk", "calm", 1, "#d9a441") + child(f"{p}k2", p, 620, 1760, 2.0, False, "dusk", "calm", 1, "#e0457b")
    s += dog(f"{p}d", p, 470, 1885, 1.4, 1, tint="dusk")
    js = CAM(p, 1.0, 1.12, -20, 20, 0, -10) + CLOUDS(p) + FT(f"#{p}-kite", {"x": 0, "y": 0, "rotation": -6, "svgOrigin": "0 0"}, {"x": 40, "y": -30, "rotation": 6, "duration": d, "ease": "sine.inOut"}, 0)
    js += WALK(f"{p}k1", 330, 560, 0, d, .36, 30, ("aL", "aR"), 12) + WALK(f"{p}k2", 620, 850, 0, d, .36, 30, ("aL", "aR"), 12)
    js += FLOCK(p, .1, d, 6, "flock", -340, 1450, 30) + DOGRUN(f"{p}d", 430, 960, 0, d, .32)
    return wrap(p, s, js)

def s08():
    p = "s08"; d = DUR[p]
    s = defs(p, "dusk") + sky(p) + clouds(p, 12, [360, 560, 760], "#6a5a7a", .55) + sun(p, 540, 1130, 60)
    s += mountains(p, 1260, [("#4a3a56", 300, "#9a6a6a"), ("#2f2540", 220, "#7a4a5a")]) + hills(p, 1380, "#2f3a34", 4, 60)
    s += f'<g class="{p}-far">' + path_road(1380, "#3f332c", "#52443a") + '</g>'
    s += house(p, 200, 1620, 1.1, True, "#e8dcc4", "#8a3a2a", seed=5) + rain(p, 3, 60)
    s += person(f"{p}x", p, 560, 1620, .95, "man", "back", "calm", True, shirt="#e8e2d0", poncho=("#6a3a2a", "#c9a24a"), tint="dusk", hold='<path d="M52 -110 L88 -250" stroke="#4a3320" stroke-width="7"/><circle cx="92" cy="-262" r="26" fill="#a8452f"/>')
    s += person(f"{p}m", p, 190, 1790, 1.6, "woman", "front", "sad", False, skin="#c58a68", hair="#14100e", shirt="#f4ead6", skirt="#c0392b", tint="dusk")
    s += child(f"{p}k1", p, 80, 1800, 1.5, True, "dusk", "sad") + child(f"{p}k2", p, 330, 1800, 1.5, False, "dusk", "sad", -1, "#e0457b")
    s += dog(f"{p}d", p, 500, 1870, 1.3, 1, tint="dusk")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + CLOUDS(p) + FT(f"#{p}-rain", {"y": 0}, {"y": 400, "duration": .5, "ease": "none", "repeat": int(d/.5)}, 0)
    js += WALK(f"{p}x", 560, 650, 0, d, .7, 20, ("aL", "aR"), 3) + FT(f"#{p}x-pos", {"scale": 1.1}, {"scale": .42, "duration": d, "ease": "power1.in"}, 0)
    js += IDLE(f"{p}m", d) + BLINK(f"{p}m", [1.6, 3.2]) + DOG(f"{p}d", d, .9, 7)
    js += FT(f"#{p}d-head", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 22, "duration": 2.4, "ease": "sine.inOut"}, d * .5)
    return wrap(p, s, js)

def s09():
    p = "s09"; d = DUR[p]
    s = defs(p, "dark") + f'<rect width="1080" height="1920" fill="#120d14"/>'
    s += f'<rect x="90" y="360" width="900" height="760" fill="#1a2238"/><rect x="90" y="360" width="900" height="760" fill="none" stroke="#3a2a1c" stroke-width="26"/><path d="M540 360 L540 1120 M90 740 L990 740" stroke="#3a2a1c" stroke-width="18"/>' + rain(p, 5, 70).replace('id="s09-rain"', 'id="s09-rain" clip-path="inset(0)"')
    s += f'<g id="{p}-cand"><circle cx="740" cy="1260" r="260" fill="#ffb347" opacity=".22" filter="url(#{p}-glow)"/></g>'
    s += f'<g id="{p}-wall"><circle cx="190" cy="1235" r="62" fill="#3a2a1c"/><circle cx="190" cy="1235" r="52" fill="#efe4cf"/><path d="M190 1235 L190 1198 M190 1235 L216 1248" stroke="#2a1e14" stroke-width="5" stroke-linecap="round" id="{p}-hand"/><circle cx="190" cy="1235" r="5" fill="#2a1e14"/>'
    s += f'<rect x="330" y="1150" width="150" height="170" fill="#3a2a1c"/><rect x="344" y="1164" width="122" height="142" fill="#bfae8a"/><circle cx="380" cy="1220" r="16" fill="#7a5a44"/><rect x="364" y="1238" width="34" height="56" rx="8" fill="#a8452f"/><circle cx="430" cy="1232" r="12" fill="#7a5a44"/><rect x="418" y="1246" width="26" height="48" rx="8" fill="#3a6a9a"/></g>'
    s += f'<rect x="0" y="1360" width="1080" height="560" fill="#2a1c14"/><rect x="0" y="1350" width="1080" height="24" fill="#4a3320"/>'
    s += person(f"{p}m", p, 400, 2010, 2.6, "woman", "front", "sad", False, skin="#c58a68", hair="#14100e", shirt="#f4ead6", skirt="#6a3a3a", tint="dusk")
    s += f'<rect x="716" y="1270" width="46" height="90" rx="6" fill="#efe4cf"/><path d="M739 1270 L739 1250" stroke="#2a1e14" stroke-width="3"/><g id="{p}-flame"><ellipse cx="739" cy="1234" rx="11" ry="22" fill="#ffd27a"/><ellipse cx="739" cy="1240" rx="6" ry="12" fill="#fff4cc"/></g>'
    s += f'<rect id="{p}-tear" x="0" y="0" width="0" height="0"/>'
    js = CAM(p, 1.0, 1.18, 0, 30, 0, 20) + FT(f"#{p}-rain", {"y": 0}, {"y": 400, "duration": .5, "ease": "none", "repeat": int(d/.5)}, 0)
    js += FT(f"#{p}-flame", {"scaleY": 1, "scaleX": 1, "svgOrigin": "739 1256"}, {"scaleY": 1.18, "scaleX": .9, "duration": .18, "ease": "sine.inOut", "repeat": int(d/.18), "yoyo": True}, 0)
    js += FT(f"#{p}-cand", {"opacity": .8}, {"opacity": 1, "duration": .2, "repeat": int(d/.2), "yoyo": True}, 0) + IDLE(f"{p}m", d, 1.2, 3) + BLINK(f"{p}m", [1.4, 3.6, 5.0])
    return wrap(p, s, js)

def s10():
    p = "s10"; d = DUR[p]
    s = defs(p, "dark") + sky(p) + stars(p, 5, 60, 800) + moon(p, 540, 820, 330, 1.9)
    s += f'<rect width="1080" height="1920" fill="#06070e" opacity=".3"/>'
    s += person(f"{p}m", p, 540, 2250, 3.5, "woman", "front", "sad", False, skin="#c58a68", hair="#0e0a0a", shirt="#f4ead6", skirt="#6a3a3a", tint="night", look=0)
    js = CAM(p, 1.0, 1.25, 0, 0, 0, 10) + IDLE(f"{p}m", d, 1.0, 3.4) + BLINK(f"{p}m", [1.2, 3.0])
    return wrap(p, s, js)

def s11():
    p = "s11"; d = DUR[p]
    s = BG_NIGHT(p, (540, 640, 130), 1150, 540, 21, nbats=1, owl_xy=(900, 215, 1.05))
    s += f'<g class="{p}-mid">' + tree(120, 1400, 1.1, "#10131c", "#0f1a28", "#16273a") + tree(960, 1420, 1.2, "#10131c", "#0f1a28", "#16273a") + '</g>'
    s += f'<path d="M420 1150 L660 1150 L1180 1920 L-100 1920Z" fill="#1b1f2c"/><path d="M500 1150 L580 1150 L800 1920 L300 1920Z" fill="#262b3c" opacity=".7"/>'
    s += fog(p, [1200, 1380], .16) + fireflies(p, 12, 3, 1250, 1800)
    t0 = 0; t1 = d
    s += person(f"{p}k1", p, 450, 1500, .9, "kid", "back", "calm", False, shirt="#d9a441", pants="#4a3a30", hair="#08080c", skirt=None, tint="night", kidk=True, shadow=False)
    s += person(f"{p}m", p, 540, 1560, 1.15, "woman", "back", "calm", False, skin="#c58a68", hair="#08080c", shirt="#f4ead6", skirt="#7a3a3a", tint="night", shadow=False)
    s += person(f"{p}k2", p, 635, 1500, .85, "kid", "back", "calm", False, shirt="#e0457b", pants="#4a3a30", hair="#08080c", skirt=None, tint="night", kidk=True, shadow=False)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FOG(p) + SHIM(p) + FIRE(p, 12)
    for i, (x0, x1) in ((f"{p}k1", (450, 500)), (f"{p}m", (540, 545)), (f"{p}k2", (635, 600))):
        js += FT(f"#{i}-pos", {"scale": 1}, {"scale": .62, "duration": d, "ease": "none"}, 0)
        js += FT(f"#{i}-lL", {"rotation": -16, "svgOrigin": "0 0"}, {"rotation": 16, "duration": .4, "repeat": int(d/.4), "yoyo": True, "ease": "sine.inOut"}, 0) + FT(f"#{i}-lR", {"rotation": 16, "svgOrigin": "0 0"}, {"rotation": -16, "duration": .4, "repeat": int(d/.4), "yoyo": True, "ease": "sine.inOut"}, 0)
        js += FT(f"#{i}-pos", {"y": 1560 if i.endswith("m") else 1500}, {"y": 1380 if i.endswith("m") else 1340, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)

def s12():
    p = "s12"; d = DUR[p]
    s = BG_NIGHT(p, (540, 560, 120), 1200, 540, 31, shoot_t=2.4, shoot_xy=(150, 130))
    s += RINGS_SVG(p, 540, 1560, 4, "#b8cdf0") + f'<path d="M-100 1920 L-100 1420 Q300 1380 560 1470 Q300 1700 100 1920Z" fill="#0b0f18"/>'
    s += rocks(120, 1700, 1.4) + rocks(900, 1800, 1.2) + egret(p, 860, 1350, .72)
    s += person(f"{p}m", p, 280, 1580, 1.5, "woman", "back", "calm", False, skin="#c58a68", hair="#08080c", shirt="#f4ead6", skirt="#7a3a3a", tint="night", shadow=False)
    s += person(f"{p}k1", p, 410, 1610, 1.0, "kid", "back", "calm", False, shirt="#d9a441", pants="#4a3a30", hair="#08080c", skirt=None, tint="night", kidk=True, shadow=False)
    s += person(f"{p}k2", p, 490, 1620, .95, "kid", "back", "calm", False, shirt="#e0457b", pants="#4a3a30", hair="#08080c", skirt=None, tint="night", kidk=True, shadow=False)
    s += fog(p, [1260, 1500], .18) + f'<g class="{p}-near">' + reeds(p, 1920, 18, 41, "#02040a", (320, 700), 600, 1080) + '</g>'
    js = CAM(p, 1.0, 1.18, 30, -10, 0, -20, "power1.inOut") + FOG(p) + SHIM(p) + REEDS(p) + EGRET(p, d)
    for i in (f"{p}m", f"{p}k1", f"{p}k2"): js += IDLE(i, d, .8, 3.4)
    js += RINGS_JS(p, 540, 1560, d*.55, 4, .7, 2.6, 6, .55, sy=2.2) + SWAY(f"#{p}m-hairb", 2, d, "0 -300")
    return wrap(p, s, js)

def s13():
    p = "s13"; d = DUR[p]
    s = BG_NIGHT(p, (540, 520, 140), 1100, 540, 51, rv=("#040918", "#0f2145"))
    s += RINGS_SVG(p, 540, 1400, 6, "#bcd4ff") + fishjump(p, 300, 1330) + f'<path d="M-100 1920 L-100 1640 Q400 1560 900 1700 L1180 1920Z" fill="#0a0e17"/>'
    s += f'<g id="{p}-shoes"><path d="M330 1700 q-6 -34 22 -38 q22 0 28 16 q-2 12 -18 16Z" fill="#8a5a3a"/><path d="M420 1710 q-6 -34 22 -38 q22 0 28 16 q-2 12 -18 16Z" fill="#c9a46a"/></g>'
    s += fog(p, [1200, 1450], .2) + f'<g class="{p}-near">' + reeds(p, 1920, 16, 61, "#02040a", (260, 600), 0, 1080) + '</g>' + fireflies(p, 6, 8, 1300, 1700)
    js = CAM(p, 1.2, 1.0, 0, 0, -50, 40, "power1.inOut") + FOG(p) + SHIM(p) + REEDS(p) + FIRE(p, 6)
    js += RINGS_JS(p, 540, 1400, .2, 6, .9, 3.2, 8, .55, sy=2.6) + FISH(p, 320, 1340, d * .35, 150, 120)
    return wrap(p, s, js)

def s14():
    p = "s14"; d = DUR[p]
    s = defs(p, "dark") + sky(p) + stars(p, 7, 110, 1000)
    s += f'<ellipse cx="540" cy="260" rx="260" ry="640" fill="#cfe0ff" opacity=".35" filter="url(#{p}-glow)" id="{p}-shaft"/>'
    s += f'<path d="M420 0 L660 0 L880 1700 L200 1700Z" fill="#dfe9ff" opacity=".1" id="{p}-beam"/>'
    s += f'<g id="{p}-cL"><ellipse cx="-20" cy="900" rx="520" ry="260" fill="#1a2240"/><ellipse cx="200" cy="740" rx="380" ry="190" fill="#242e55"/><ellipse cx="60" cy="1060" rx="470" ry="200" fill="#10162e"/></g>'
    s += f'<g id="{p}-cR"><ellipse cx="1100" cy="880" rx="520" ry="250" fill="#1a2240"/><ellipse cx="880" cy="720" rx="380" ry="190" fill="#242e55"/><ellipse cx="1020" cy="1040" rx="470" ry="200" fill="#10162e"/></g>'
    s += f'<g id="{p}-spirit" opacity=".72">' + person(f"{p}m", p, 540, 1700, 1.5, "woman", "front", "sad", False, skin="#dfe6ef", hair="#0c0c14", shirt="#eef3fa", skirt="#cdd9ee", tint="night", shadow=False) + '</g>'
    s += fog(p, [1500, 1700], .24)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + FT(f"#{p}-cL", {"x": -560}, {"x": 0, "duration": d*.72, "ease": "power2.inOut"}, .1) + FT(f"#{p}-cR", {"x": 560}, {"x": 0, "duration": d*.72, "ease": "power2.inOut"}, .1)
    js += FT(f"#{p}-shaft", {"opacity": .6}, {"opacity": 0, "duration": d*.7, "ease": "power2.in"}, .2) + FT(f"#{p}-beam", {"opacity": .25}, {"opacity": 0, "duration": d*.7}, .2)
    js += FT(f"#{p}m-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 150, "duration": 1.2, "ease": "power2.out"}, .3) + FT(f"#{p}m-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": 1.2, "ease": "power2.out"}, .3)
    js += FT(f"#{p}-spirit", {"y": 0}, {"y": -40, "duration": d, "ease": "sine.inOut"}, 0) + BLINK(f"{p}m", [2.0]) + FOG(p)
    return wrap(p, s, js)

def s15():
    p = "s15"; d = DUR[p]
    s = BG_NIGHT(p, (260, 560, 110), 1220, 260, 77, owl_xy=(900, 215, 1.05))
    s += llorona(f"{p}l", p, 540, 1560, 1.55, "back", "out") + RINGS_SVG(p, 540, 1560, 4, "#cfe0ff")
    s += fog(p, [1250, 1420, 1650, 1800], .22) + f'<g class="{p}-near">' + reeds(p, 1920, 16, 71, "#02040a", (260, 560), 0, 1080) + '</g>' + fireflies(p, 8, 9, 1300, 1800)
    js = CAM(p, 1.0, 1.12, 40, -50, 0, -20) + FOG(p, 220) + SHIM(p) + REEDS(p) + PAR(p, "far", 0, 30) + FIRE(p, 8)
    js += FT(f"#{p}l-pos", {"x": 540 - 120, "y": 1560}, {"x": 540 + 120, "y": 1530, "duration": d, "ease": "sine.inOut"}, 0) + SWAY(f"#{p}l-hairb", 3, d, "0 -300") + SWAY(f"#{p}l-aL", 5, 3, "0 0") + SWAY(f"#{p}l-aR", 5, 3.4, "0 0")
    js += RINGS_JS(p, 540, 1570, .5, 4, .9, 3.0, 5, .5, sy=1.8)
    return wrap(p, s, js)

def s16():
    p = "s16"; d = DUR[p]
    s = BG_NIGHT(p, (820, 600, 110), 1230, 820, 87, nbats=2, owl_xy=(900, 215, 1.05), shoot_t=1.6, shoot_xy=(80, 160))
    s += f'<g class="{p}-mid">' + tree(100, 1420, 1.4, "#0e121b", "#0c1626", "#142238") + tree(940, 1440, 1.3, "#0e121b", "#0c1626", "#142238", "cypress") + '</g>'
    s += f'<path d="M-100 1560 Q500 1500 1180 1560 L1180 1920 L-100 1920Z" fill="#1b1f2a"/><path d="M-100 1700 Q500 1650 1180 1710" stroke="#2a3040" stroke-width="10" fill="none"/>'
    s += mule(f"{p}u", p, 280, 1700, 1.05, 1, "night") + person(f"{p}a", p, 640, 1700, 1.5, "man", "front", "calm", True, shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), tint="night", hold=lantern(f"{p}a", p, 56, -88, 1.1))
    s += fog(p, [1300, 1520], .15) + fireflies(p, 10, 11, 1300, 1800)
    js = CAM(p, 1.0, 1.1, 30, -30, 0, -10) + FOG(p) + SHIM(p) + FIRE(p, 10) + PAR(p, "mid", 0, -80)
    js += WALK(f"{p}a", 560, 760, 0, d, .66, 22, ("aL",), 5) + WALK(f"{p}u", 190, 400, 0, d, .66, 0, (), 6)
    js += SWAY(f"#{p}a-lamp", 5, 1.2, "56 -88", 0) + FT(f"#{p}a-lamp", {"opacity": .85}, {"opacity": 1, "duration": .16, "repeat": int(d/.16), "yoyo": True}, 0)
    js += "".join(FT(f"#{p}u-l{lx}", {"rotation": s_*20, "svgOrigin": "0 0"}, {"rotation": -s_*20, "duration": .33, "ease": "sine.inOut", "repeat": int(d/.33), "yoyo": True}, 0) for lx, s_ in ((-92, 1), (-60, -1), (70, -1), (100, 1)))
    return wrap(p, s, js)

def s17():
    p = "s17"; d = DUR[p]
    s = BG_NIGHT(p, (240, 520, 110), 1180, 240, 97)
    s += f'<g id="{p}-mist"><ellipse cx="620" cy="1230" rx="240" ry="130" fill="#e8f0ff" opacity=".4" filter="url(#{p}-blur)"/></g>'
    s += llorona(f"{p}l", p, 620, 1240, .5, "back", "up") + RINGS_SVG(p, 620, 1250, 5, "#cfe0ff") + fog(p, [1250, 1420, 1650], .2)
    s += f'<path d="M-100 1540 Q500 1500 1180 1560 L1180 1920 L-100 1920Z" fill="#12151f"/>'
    s += mule(f"{p}u", p, 800, 1730, 1.1, -1, "night") + person(f"{p}a", p, 300, 1730, 1.6, "man", "side", "scared", True, shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), tint="night", hold=lantern(f"{p}a", p, 56, -88, 1.1))
    js = CAM(p, 1.0, 1.2, 20, -20, 0, -40, "power1.inOut") + FOG(p) + SHIM(p) + FT(f"#{p}a-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 140, "duration": .8, "ease": "power2.out"}, .4)
    js += RINGS_JS(p, 620, 1250, .3, 5, .6, 3.0, 8, .6, sy=3.0) + FT(f"#{p}u-head", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -14, "duration": .5, "ease": "back.out"}, .4) + SWAY(f"#{p}l-hairb", 3, d, "0 -300")
    js += FT(f"#{p}-mist", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0, "duration": 1.6, "ease": "power1.out"}, .2) + FT(f"#{p}l-pos", {"opacity": 0}, {"opacity": 1, "duration": 1.6}, .6)
    return wrap(p, s, js)

def s18():
    p = "s18"; d = DUR[p]
    s = BG_NIGHT(p, (540, 640, 160), 1130, 540, 105, rv=("#05091a", "#14284a"), shoot_t=1.3, shoot_xy=(100, 90))
    s += f'<g class="{p}-mid">' + tree(60, 1360, 1.9, "#0a0d14", "#0a1220", "#101c2e", "cypress") + tree(1040, 1380, 1.7, "#0a0d14", "#0a1220", "#101c2e", "cypress") + '</g>'
    s += llorona(f"{p}l", p, 540, 1560, 1.35, "back", "out") + fog(p, [1220, 1380, 1560, 1760], .26)
    js = CAM(p, 1.2, 1.0, 0, 0, 30, -20) + FOG(p, 240) + SHIM(p) + FT(f"#{p}l-pos", {"y": 1560, "x": 540}, {"y": 1520, "x": 560, "duration": d, "ease": "sine.inOut"}, 0)
    js += SWAY(f"#{p}l-hairb", 4, 2.6, "0 -300") + SWAY(f"#{p}l-aL", 6, 3, "0 0") + SWAY(f"#{p}l-aR", 6, 3.4, "0 0") + PAR(p, "mid", 0, -30)
    return wrap(p, s, js)

def s19():
    p = "s19"; d = DUR[p]
    s = BG_NIGHT(p, (200, 540, 100), 1160, None, 111, rv=None, owl_xy=(900, 215, 1.05))
    s += f'<g class="{p}-far"><rect x="640" y="1040" width="200" height="130" fill="#10141f"/><path d="M620 1040 L740 960 L860 1040Z" fill="#0a0d16"/><rect x="800" y="900" width="34" height="140" fill="#10141f"/><ellipse cx="820" cy="880" rx="40" ry="26" fill="#e8f0ff" opacity=".18" filter="url(#{p}-blur)"/><rect x="690" y="1090" width="40" height="40" fill="#ffcf6b" opacity=".85"/></g>'
    s += f'<rect y="1160" width="1080" height="760" fill="#0b1118"/>'
    s += f'<g class="{p}-back">' + corn(p, 1000, 1500, 31, "#071a1a", 30, "#0a2624", 5) + '</g>'
    s += f'<path d="M0 1920 C300 1740 600 1660 1080 1620 L1080 1690 C700 1730 440 1810 360 1920Z" fill="#2a2420"/>'
    s += person(f"{p}a", p, 180, 1790, 1.5, "man", "front", "calm", True, hair="#e8e8e8", shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), tint="night", old=True, hold=lantern(f"{p}a", p, 56, -88, 1.15))
    s += f'<g class="{p}-front">' + corn(p, 1620, 1920, 41, "#030c0d", 12, "#05191a", 9, False) + '</g>' + fog(p, [1500, 1700], .13) + fireflies(p, 12, 13, 1250, 1800)
    js = CAM(p, 1.0, 1.1, 0, -20, 0, -10) + PAR(p, "back", 30, -50) + PAR(p, "front", 70, -150) + FIRE(p, 12) + FOG(p)
    js += WALK(f"{p}a", 160, 640, 0, d, .66, 24, ("aL",), 6) + SWAY(f"#{p}a-lamp", 5, 1.2, "56 -88") + FT(f"#{p}a-lamp", {"opacity": .85}, {"opacity": 1, "duration": .16, "repeat": int(d/.16), "yoyo": True}, 0)
    return wrap(p, s, js)

def s20():
    p = "s20"; d = DUR[p]
    s = defs(p, "dark") + f'<rect width="1080" height="1920" fill="#060b12"/>' + f'<g filter="url(#{p}-blur)">' + corn(p, 600, 1500, 9, "#0d3a34", 26, "#14544a", 20, False) + '</g>'
    s += f'<circle cx="320" cy="1520" r="520" fill="#ffcf6b" opacity=".22" filter="url(#{p}-blur)"/>'
    ear = f'<g transform="translate(0,0)"/>'
    s += person(f"{p}a", p, 540, 2290, 3.4, "man", "front", "surprised", True, hair="#e8e8e8", shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), tint="night", old=True, look=0)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, 30) + FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 170, "duration": .6, "ease": "back.out"}, .8) + BLINK(f"{p}a", [1.9, 3.3]) + IDLE(f"{p}a", d, 1.6, 2.4)
    js += FT(f"#{p}a-eyes", {"x": 0}, {"x": 6, "duration": .5, "ease": "power1.inOut"}, 1.0)
    return wrap(p, s, js)

def s21():
    p = "s21"; d = DUR[p]
    s = BG_NIGHT(p, (800, 560, 120), 1260, 800, 121, nbats=2, owl_xy=(900, 215, 1.05))
    s += f'<path d="M-100 1560 Q500 1500 1180 1580 L1180 1920 L-100 1920Z" fill="#12151f"/>' + reeds(p, 1640, 12, 17, "#05070d", (140, 300))
    s += llorona(f"{p}l", p, 850, 1590, .95, "back", "down") + RINGS_SVG(p, 850, 1600, 3, "#cfe0ff")
    s += person(f"{p}a", p, 150, 1760, 1.4, "man", "side", "scared", True, hair="#e8e8e8", shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), tint="night", old=True, hold=lantern(f"{p}a", p, 56, -88, 1.1))
    s += fog(p, [1300, 1480, 1700], .2)
    js = CAM(p, 1.0, 1.16, 0, -40, 0, -20) + FOG(p) + SHIM(p) + WALK(f"{p}a", 130, 560, 0, d, .74, 18, ("aL",), 4) + SWAY(f"#{p}l-hairb", 3, d, "0 -300") + RINGS_JS(p, 850, 1600, .4, 3, .9, 3, 5, .5, sy=2)
    js += FT(f"#{p}a-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 100, "duration": 1.0}, d*.5)
    return wrap(p, s, js)

def s22():
    p = "s22"; d = DUR[p]
    s = BG_NIGHT(p, (540, 470, 150), 1210, 540, 131)
    s += fog(p, [1260, 1500, 1720], .22)
    s += llorona(f"{p}l", p, 540, 1740, 2.0, "back", "down")
    s += llorona(f"{p}v", p, 540, 1740, 2.0, "void", "out").replace(f'id="{p}v-pos"', f'id="{p}v-pos" opacity="0"')
    s += person(f"{p}a", p, 230, 1860, 1.3, "man", "back", "scared", True, hair="#e8e8e8", shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), tint="night", old=True, shadow=False)
    tt = d * .45
    js = CAM(p, 1.0, 1.2, 0, 0, 0, 20, "power1.inOut") + FOG(p) + SHIM(p) + SWAY(f"#{p}l-hairb", 3, d, "0 -300")
    js += TO(f"#{p}l", {"scaleX": .04, "duration": .8, "ease": "power2.in", "svgOrigin": "0 0"}, tt) + SET(f"#{p}l-pos", {"opacity": 0}, tt + .8) + SET(f"#{p}v-pos", {"opacity": 1}, tt + .8)
    js += FT(f"#{p}v", {"scaleX": .04, "svgOrigin": "0 0"}, {"scaleX": 1, "duration": .8, "ease": "power2.out", "immediateRender": False}, tt + .8) + SWAY(f"#{p}v-hairb", 3, d, "0 -300", tt + .8)
    js += FT(f"#{p}a-lL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 10, "duration": 1.4}, tt)
    return wrap(p, s, js)

def s23():
    p = "s23"; d = DUR[p]
    s = defs(p, "dark") + f'<rect width="1080" height="1920" fill="#030409"/>' + f'<circle cx="540" cy="1050" r="560" fill="url(#{p}-mglow)" opacity=".5"/>'
    s += f'<g id="{p}-wisps">' + "".join(f'<path d="M{200+k*110} 2000 C{160+k*110} 1600 {260+k*100} 1300 {220+k*110} 900" stroke="#06060b" stroke-width="{30+k%3*12}" fill="none" stroke-linecap="round"/>' for k in range(8)) + '</g>'
    s += f'<path d="M110 1950 C60 1500 20 1100 220 740 C330 540 750 540 860 740 C1060 1100 1020 1500 970 1950Z" fill="#06060b"/><path d="M290 1950 C310 1760 420 1640 540 1640 C660 1640 770 1760 790 1950Z" fill="#dfe8f5"/>'
    s += f'<ellipse cx="540" cy="1080" rx="215" ry="290" fill="#d6dfe9"/><path d="M320 960 C330 660 750 660 760 960 C720 840 640 800 540 800 C440 800 360 840 320 960Z" fill="#06060b"/>'
    s += f'<g id="{p}-void"><ellipse cx="540" cy="1085" rx="198" ry="272" fill="#02020a"/><ellipse cx="540" cy="1085" rx="198" ry="272" fill="none" stroke="#cfe0ff" stroke-width="3" opacity=".3"/></g>' + RINGS_SVG(p, 540, 1090, 5, "#e8f0ff")
    js = CAM(p, 1.0, 1.2, 0, 0, 0, 30) + FT(f"#{p}-void", {"opacity": 0}, {"opacity": 1, "duration": 1.2, "ease": "power2.in"}, .1) + FT(f"#{p}-wisps", {"x": -20}, {"x": 20, "duration": d, "ease": "sine.inOut"}, 0)
    js += RINGS_JS(p, 540, 1090, d - 1.2, 3, .3, 1.6, 5, .5)
    return wrap(p, s, js)

def s24():
    p = "s24"; d = DUR[p]
    s = defs(p, "dark") + f'<rect width="1080" height="1920" fill="#030409"/>' + f'<circle cx="540" cy="1050" r="640" fill="url(#{p}-mglow)" opacity=".5"/>'
    s += f'<path d="M110 1950 C60 1500 20 1100 220 740 C330 540 750 540 860 740 C1060 1100 1020 1500 970 1950Z" fill="#06060b"/><path d="M290 1950 C310 1760 420 1640 540 1640 C660 1640 770 1760 790 1950Z" fill="#dfe8f5"/>'
    s += f'<ellipse cx="540" cy="1080" rx="215" ry="290" fill="#d6dfe9"/><path d="M320 960 C330 660 750 660 760 960 C720 840 640 800 540 800 C440 800 360 840 320 960Z" fill="#06060b"/><ellipse cx="540" cy="1085" rx="198" ry="272" fill="#02020a"/>'
    s += f'<ellipse id="{p}-mouth" cx="540" cy="1190" rx="80" ry="130" fill="#000" stroke="#cfe0ff" stroke-width="4" stroke-opacity=".4"/>' + RINGS_SVG(p, 540, 1190, 6, "#e8f0ff") + f'<rect id="{p}-flash" width="1080" height="1920" fill="#fff" opacity="0"/>'
    ts = .35
    js = CAM(p, 1.15, 1.35, 0, 0, 0, 40) + FT(f"#{p}-mouth", {"scaleY": .1, "scaleX": .4, "svgOrigin": "540 1100"}, {"scaleY": 1.25, "scaleX": 1.2, "duration": .35, "ease": "back.out(2)"}, ts)
    js += FT(f"#{p}-flash", {"opacity": 0}, {"opacity": .95, "duration": .05}, ts) + TO(f"#{p}-flash", {"opacity": 0, "duration": .55, "ease": "power2.out"}, ts + .05)
    js += RINGS_JS(p, 540, 1190, ts, 6, .22, 1.8, 8, .75)
    for k in range(14): js += TO(f"#{p}-cam", {"x": ((-1)**k)*(18 - k), "y": ((-1)**(k//2))*(11 - k//2), "duration": .045}, ts + .045*k)
    return wrap(p, s, js)

def s25():
    p = "s25"; d = DUR[p]
    s = BG_NIGHT(p, (860, 460, 90), 1170, None, 141, rv=None, owl_xy=(190, 335, 1.05))
    s += f'<rect y="1170" width="1080" height="750" fill="#0b1118"/>' + f'<g class="{p}-back">' + corn(p, 960, 1500, 51, "#071a1a", 30, "#0a2624", 5) + '</g>'
    s += f'<g id="{p}-spec" opacity=".7">' + llorona(f"{p}l", p, 160, 1400, .55, "void", "up") + '</g>'
    s += f'<path d="M0 1920 C300 1740 600 1660 1080 1620 L1080 1690 C700 1730 440 1810 360 1920Z" fill="#2a2420"/>'
    s += person(f"{p}a", p, 300, 1800, 1.5, "man", "front", "scared", True, hair="#e8e8e8", shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), tint="night", old=True, hold=lantern(f"{p}a", p, 56, -88, 1.1))
    s += f'<g class="{p}-front">' + corn(p, 1380, 1920, 61, "#030c0d", 18, "#05191a", 9, False) + '</g>'
    sp = "".join(f'<path class="{p}-spd" d="M{1000-k*160} {1200+k*70} l-260 0" stroke="#cfe0ff" stroke-width="3" opacity="0"/>' for k in range(6))
    s += sp
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + PAR(p, "back", 0, -300) + PAR(p, "front", 0, -700) + FIRE(p, 0)
    js += WALK(f"{p}a", 300, 800, 0, d, .36, 40, ("aL",), 12) + SWAY(f"#{p}a-lamp", 14, .36, "56 -88") + FT(f"#{p}-spec", {"x": 0}, {"x": 160, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-spd", {"opacity": 0, "x": 0}, {"opacity": .5, "x": -160, "duration": .3, "repeat": int(d/.3), "stagger": .05, "ease": "none"}, 0)
    for k in range(int(d/.18)): js += TO(f"#{p}-cam", {"x": ((-1)**k)*8, "y": ((-1)**(k//2))*6, "duration": .09}, .09*k)
    return wrap(p, s, js)

def s26():
    p = "s26"; d = DUR[p]
    s = defs(p, "dawn") + sky(p) + sun(p, 540, 1100, 90) + clouds(p, 15, [420, 600, 820], "#f8e4cc", .5)
    s += mountains(p, 1200, [("#6a7aa0", 300, "#e6c0a8"), ("#4a5a80", 220, "#c89a8a")]) + hills(p, 1230, "#3a4a52", 3, 50)
    s += river(p, 1230, "#6f86a8", "#c3cfdc", 540, 200, "#fff2d8", "#fff") + fog(p, [1280, 1440], .3, "#f5eee4")
    s += f'<path d="M-100 1920 L-100 1500 C220 1480 520 1560 700 1650 C560 1760 280 1840 0 1920Z" fill="#2b2a2e"/>'
    s += person(f"{p}x", p, 270, 1690, 1.45, "man", "side", "blank", False, hair="#f1f1f1", shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), tint="dawn", old=True)
    s += person(f"{p}a", p, 640, 1760, 1.45, "man", "side", "scared", True, skin="#b9795a", shirt="#f3efe2", pants="#4a3a2a", flip=-1, tint="dawn")
    s += person(f"{p}b", p, 820, 1780, 1.4, "woman", "side", "sad", False, skin="#b9795a", hair="#2a1a14", shirt="#efe6d2", skirt="#3a7ac9", flip=-1, tint="dawn", hairstyle="braid", apron="#fff4e0")
    s += person(f"{p}c", p, 980, 1770, 1.4, "man", "side", "scared", True, skin="#c98f6a", shirt="#d8d2c0", pants="#3a3a46", flip=-1, tint="dawn", vest="#3a5a8a", mustache=True)
    js = CAM(p, 1.0, 1.12, 20, -20, 0, -10) + FOG(p) + SHIM(p) + CLOUDS(p) + IDLE(f"{p}x", d, .6, 4) + BLINK(f"{p}x", [3.2]) + FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -60, "duration": 1.4}, 1.0)
    js += FT(f"#{p}b-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": 1.2, "ease": "back.out"}, 1.2)
    return wrap(p, s, js)

def s27():
    p = "s27"; d = DUR[p]
    s = defs(p, "dawn") + sky(p) + sun(p, 220, 760, 120) + f'<g filter="url(#{p}-blur)">' + mountains(p, 1260, [("#6a7aa0", 300, None), ("#4a5a80", 220, None)]) + river(p, 1260, "#7f93b0", "#c3cfdc", 220, 200) + '</g>'
    s += person(f"{p}a", p, 540, 2260, 3.5, "man", "front", "blank", False, hair="#f4f4f4", shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), tint="dawn", old=True, look=0)
    js = CAM(p, 1.0, 1.22, 0, 0, 0, 20) + BLINK(f"{p}a", [3.6]) + IDLE(f"{p}a", d, .5, 4)
    return wrap(p, s, js)

def s28():
    p = "s28"; d = DUR[p]
    s = BG_NIGHT(p, (230, 560, 100), 1230, None, 151, rv=None, owl_xy=(900, 215, 1.05))
    s += f'<rect y="1230" width="1080" height="690" fill="#0b1018"/><path d="M-100 1560 Q540 1500 1180 1580 L1180 1920 L-100 1920Z" fill="#161a24"/>'
    hs = [(180, 1520, .78), (540, 1500, .74), (900, 1530, .8)]; wins = []
    for k, (x, y, sc) in enumerate(hs):
        s += house(p, x, y, sc, True, "#cdbfa6", "#6a2a22", seed=k + 11, glow=True)
        wins.append(k)
    s += f'<g id="{p}-shut">' + "".join(f'<rect class="{p}-sh" x="{x-130*sc}" y="{y-190*sc}" width="{62*sc}" height="{86*sc}" fill="#050810" opacity="0"/>' for (x, y, sc) in hs) + '</g>'
    s += f'<g id="{p}-dog" transform="translate(760,1700)"><ellipse cx="0" cy="-30" rx="46" ry="22" fill="#05070c"/><circle cx="52" cy="-52" r="17" fill="#05070c"/><path d="M60 -66 l8 -20 l6 18Z" fill="#05070c"/><rect x="-34" y="-20" width="9" height="22" fill="#05070c"/><rect x="26" y="-20" width="9" height="22" fill="#05070c"/><path d="M-46 -34 q-24 -14 -30 -40" stroke="#05070c" stroke-width="8" fill="none" stroke-linecap="round"/></g>'
    s += fog(p, [1300, 1500], .18) + fireflies(p, 6, 15, 1350, 1800)
    js = CAM(p, 1.0, 1.1, 20, -20, 0, -10) + FOG(p) + FIRE(p, 6)
    for k in range(3):
        js += FT(f"#{p}-shut .{p}-sh:nth-child({k+1})", {"opacity": 0}, {"opacity": 1, "duration": .4}, 1.0 + k*1.5)
    js += FT(f"#{p}-dog", {"rotation": 0, "svgOrigin": "760 1700"}, {"rotation": -4, "duration": 1.8, "ease": "sine.inOut", "repeat": 3, "yoyo": True}, 0)
    return wrap(p, s, js)

def s29():
    p = "s29"; d = DUR[p]; tl_ = round(starts[19] + WORDS[19][-3][1] - ST[p] - 0.05, 3) if WORDS else lt(p, 19, .62)   # el título entra con la palabra «Ay,»
    s = BG_NIGHT(p, (540, 620, 150), 1150, 540, 161, rv=("#040918", "#0f2145"), shoot_t=.9, shoot_xy=(110, 110))
    s += llorona(f"{p}l", p, 800, 1160, .32, "back", "down") + RINGS_SVG(p, 540, 1480, 4, "#a9c4ee") + egret(p, 170, 1255, .72)
    s += fog(p, [1180, 1330, 1580], .22) + f'<g class="{p}-near">' + reeds(p, 1920, 26, 171, "#02040a", (300, 780)) + '</g>' + fireflies(p, 9, 17, 1300, 1800)
    html = f'<div id="{p}-end">Ay, mis hijos…</div><div id="{p}-black"></div>'
    css = f'''#{p}-end {{ position:absolute; left:0; right:0; top:420px; text-align:center; font-family:"Oswald",sans-serif; font-weight:600; font-size:128px; letter-spacing:.04em; color:#eaf0ff; text-shadow:0 0 36px rgba(160,190,255,.8), 0 6px 26px rgba(0,0,0,.9); opacity:0; }}
    #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}'''
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + FOG(p, 180) + SHIM(p) + REEDS(p) + FIRE(p, 9) + EGRET(p, d)
    js += FT(f"#{p}l-pos", {"opacity": 0}, {"opacity": .9, "duration": 2.2}, 1.0) + TO(f"#{p}l-pos", {"opacity": 0, "duration": 1.8}, tl_ + 1.2)
    js += FT(f"#{p}-end", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": 1.2, "ease": "power2.out"}, tl_)
    js += RINGS_JS(p, 540, 1480, .4, 4, .9, 3.2, 6, .5, sy=2.4) + TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, d - 2.0)
    return wrap(p, s, js, html, css)

MAKERS = {sid: globals()[sid] for sid, _, _ in SCENE_DEF}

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
        if li == len(LINES) - 1 and WORDS and len(timed) > 3: timed = timed[:-3]       # «Ay, mis hijos.» lo muestra el título final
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
      #vig {{ position:absolute; inset:0; z-index:140; pointer-events:none; background:radial-gradient(ellipse at 50% 52%, rgba(0,0,0,0) 48%, rgba(0,0,0,.55) 100%); }}
      #grain {{ position:absolute; left:-80px; top:-80px; width:1240px; height:2080px; z-index:141; pointer-events:none; opacity:.09; mix-blend-mode:overlay; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920">
{hosts}      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{END}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:150"></div>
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

# --- (ep. 5) verificador de errores conocidos: se corre solo; con ERRORES sale con código 2 (usa --force para seguir)
try:
    import lint as _lint
    if not _lint.capas("index.html"): sys.exit(2)
    _issues = _lint.run("compositions", DUR)
    if _lint.report(_issues) and "--force" not in sys.argv:
        print("lint: hay ERRORES (usa --force para continuar igualmente)"); sys.exit(2)
except ImportError:
    pass
json.dump({"starts": starts, "durs": D, "end": END, "scenes": {k: [ST[k], DUR[k]] for k in ST}}, open("tools/timing.json", "w"), indent=1)
print("OK end=", END, "scenes=", len(ST))
