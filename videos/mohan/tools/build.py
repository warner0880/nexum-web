#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'El Mohán' (9:16, episodio 2).  Uso: python3 tools/build.py [--audio]"""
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
SCENE_DEF = [("s01",0,0),("s02",0,.55),("s03",1,0),("s04",1,.4),("s05",1,.8),("s06",2,0),("s07",2,.42),("s08",2,.6),
             ("s09",3,0),("s10",3,.55),("s11",3,.775),("s12",4,0),("s13",4,.58),("s14",5,0),("s15",5,.32),("s16",5,.635),
             ("s17",6,0),("s18",6,.49),("s19",6,.79),("s20",7,0),("s21",7,.77),("s22",8,0),("s23",9,0)]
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

# =========================================================== ESCENAS · EL MOHÁN
def wt(l, k): return round(starts[l] + WORDS[l][k][1], 3)                 # instante absoluto de la palabra k de la línea l
def lw(sid, l, k): return round(wt(l, k) - ST[sid], 3)                    # ... relativo al inicio de la escena
def wk(l, w): return next(k for k, x in enumerate(LINES[l].split()) if x.lower().strip('.,…¿?').startswith(w))

def NEAR(p, seed, n=16, h=(380, 760)):
    return f'<g class="{p}-near">' + reeds(p, 1920, n, seed, "#02040a", h, 0, 330) + reeds(p, 1920, n, seed + 1, "#02040a", h, 750, 1080) + '</g>'

def TITLE_CSS(sel, top, size=140, color="#f6f1de"):
    return (f'{sel} {{ position:absolute; left:0; right:0; top:{top}px; text-align:center; font-family:"Oswald",sans-serif; font-weight:700; line-height:1.02; '
            f'letter-spacing:.05em; color:{color}; font-size:{size}px; text-shadow:0 6px 30px rgba(0,0,0,.85), 0 0 26px rgba(255,207,110,.32); }} {sel} span {{ display:block; }}')

def FLOATUP(sel, t0, dy=-380, dx=0, dur=2.2, stagger=.3, rot=12, sc=(.6, 1.15)):
    return (FT(sel, {"y": 0, "x": 0, "opacity": 0, "scale": sc[0], "rotation": -rot}, {"y": dy, "x": dx, "opacity": 1, "scale": sc[1], "rotation": rot, "duration": dur, "stagger": stagger, "ease": "sine.out", "immediateRender": False}, t0)
            + FT(sel, {"opacity": 1}, {"opacity": 0, "duration": dur * .35, "stagger": stagger, "ease": "power1.in", "immediateRender": False}, t0 + dur * .65))

def WATER_TOP(y, col="#050c1e", op=.94, x0=-40, x1=1120):
    """lámina de agua delante de algo que asoma (cubre su base)"""
    return (f'<path d="M{x0} {y} Q{(x0+x1)*.25:.0f} {y-14} {(x0+x1)/2:.0f} {y} T{x1} {y} L{x1} 1960 L{x0} 1960Z" fill="{col}" opacity="{op}"/>'
            f'<path d="M{x0} {y} Q{(x0+x1)*.25:.0f} {y-14} {(x0+x1)/2:.0f} {y} T{x1} {y}" stroke="#9fb7d9" stroke-opacity=".35" stroke-width="4" fill="none"/>')

def EYES_AT(p, i, x, y, s, flip=1, hs=.9):
    """ojos brillantes superpuestos a una silueta del Mohán sentado (mohan_sit(..., eyes=False))"""
    return f'<g id="{i}" opacity="0"><g transform="translate({x + 4*s*flip:.1f},{y - 303.6*s:.1f}) scale({s*hs:.3f})">{mo_eyes(p)}</g></g>'

def EMBER_AT(p, i, x, y, s, flip=1):
    ex, ey = x + MO_TIP[0] * s * flip, y + MO_TIP[1] * s
    return (f'<g id="{i}"><circle cx="{ex:.1f}" cy="{ey:.1f}" r="{26*s:.1f}" fill="#ff7a2a" opacity=".45" filter="url(#{p}-soft)"/><circle cx="{ex:.1f}" cy="{ey:.1f}" r="{7*s:.1f}" fill="#ff5a1a"/>'
            f'<circle cx="{ex-1:.1f}" cy="{ey-1:.1f}" r="{3.2*s:.1f}" fill="#ffe08a"/></g>'), (ex, ey)

BANK = lambda col="#0b1020": (f'<path d="M-40 1580 Q260 1540 520 1600 L660 1960 L-40 1960Z" fill="{col}"/>'
                              f'<path d="M-40 1580 Q260 1540 520 1600" stroke="#2a3f86" stroke-opacity=".5" stroke-width="5" fill="none"/>')

# ---------------------------------------------------------------- 1 · gancho
def s01():
    p = "s01"; d = DUR[p]
    s = BG_NIGHT(p, (800, 600, 120), 1120, 800, 31, nbats=2, shoot_t=1.5, shoot_xy=(80, 100))
    s += fog(p, [1160, 1330], .16)
    s += f'<rect class="{p}-lref" x="645" y="1556" width="90" height="12" rx="6" fill="#ffcf6e" opacity=".5"/><rect class="{p}-lref" x="660" y="1588" width="60" height="9" rx="4" fill="#ffcf6e" opacity=".35"/>'
    s += RINGS_SVG(p, 450, 1480, 3, "#bcd4ff") + canoe(f"{p}c", p, 450, 1450, 1.5, 1, "night")
    s += NEAR(p, 7, 14, (400, 760)) + fireflies(p, 8, 4, 1250, 1750)
    html = f'<div id="{p}-title"><span class="a">NO PESQUES</span><span class="b">DE NOCHE</span></div>'
    css = TITLE_CSS(f"#{p}-title", 300, 150) + f' #{p}-title .b {{ color:#ffcf6e; }}'
    js = CAM(p, 1.0, 1.12, 0, -20, 0, -40) + FOG(p) + SHIM(p) + REEDS(p) + FIRE(p, 8)
    js += FT(f"#{p}-title", {"opacity": 0, "scale": .9}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "back.out(1.6)"}, .1) + TO(f"#{p}-title", {"opacity": 0, "duration": .35}, d - .8)
    js += FT(f"#{p}c-pos", {"y": 1450}, {"y": 1464, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    js += SWAY(f"#{p}c-rod", 1.6, d, "34 -44") + FT(f"#{p}cl-lamp", {"opacity": .85}, {"opacity": 1, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .22)}, 0)
    js += RINGS_JS(p, 450, 1480, .2, 3, .8, 2.6, 5, .5, sy=1.6) + FT(f".{p}-lref", {"scaleX": .8, "svgOrigin": "690 1560"}, {"scaleX": 1.15, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .9)}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · los ojos bajo el agua
def s02():
    p = "s02"; d = DUR[p]
    s = BG_NIGHT(p, (250, 560, 105), 880, 250, 37, nbats=1)
    s += RINGS_SVG(p, 700, 1470, 5, "#bcd4ff") + fog(p, [1000, 1250, 1500], .2)
    s += canoe(f"{p}c", p, 150, 1180, 1.35, 1, "night", rod=False)
    s += water_eyes(p, f"{p}e", 700, 1450, 1.35)
    s += NEAR(p, 12, 12, (300, 640)) + fireflies(p, 6, 9, 1100, 1700)
    tm = max(.5, lw(p, 0, wk(0, "mirando")) - .15)
    js = CAM(p, 1.0, 1.35, 0, -216, 0, -291, "power1.inOut") + FOG(p, 220) + SHIM(p) + REEDS(p, 2.0) + FIRE(p, 6)
    js += FT(f"#{p}e", {"opacity": 0}, {"opacity": .95, "duration": .5}, tm) + BLINK(f"{p}e", [tm + 1.1, tm + 2.0], 0, 0) + FT(f"#{p}e", {"scale": 1.35}, {"scale": 1.55, "duration": 1.6, "ease": "sine.inOut", "svgOrigin": "700 1450"}, tm + .6)
    js += RINGS_JS(p, 700, 1470, tm, 5, .7, 2.6, 6, .6, sy=2)
    js += FT(f"#{p}c-pos", {"y": 1180}, {"y": 1192, "duration": 1.7, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0) + FT(f"#{p}cl-lamp", {"opacity": .85}, {"opacity": 1, "duration": .25, "yoyo": True, "repeat": int(d / .25)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 3 · las cuevas del río
def s03():
    p = "s03"; d = DUR[p]
    s = BG_NIGHT(p, (250, 600, 105), 1120, 250, 41, nbats=3)
    s += cave(p, f"{p}cv", 780, 1170, 1.2) + rocks(560, 1190, 1.1, "#0c1224", "#2a3f86") + water_eyes(p, f"{p}e", 780, 1090, .9, 30)
    s += fog(p, [1150, 1300, 1560], .2) + RINGS_SVG(p, 780, 1240, 4, "#bcd4ff")
    s += NEAR(p, 14, 16, (420, 800)) + fireflies(p, 8, 5, 1250, 1750)
    te = lw(p, 1, wk(1, "cuevas")) + .35
    js = CAM(p, 1.0, 1.3, 0, -250, 0, 60) + FOG(p) + SHIM(p) + REEDS(p) + FIRE(p, 8)
    js += FT(f"#{p}e", {"opacity": 0}, {"opacity": .95, "duration": .5}, te) + BLINK(f"{p}e", [te + 1.0, te + 1.9], 0, 0)
    js += RINGS_JS(p, 780, 1240, .4, 4, .9, 2.8, 6, .5, sy=2.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 4 · viejo, peludo, de barba larga
def s04():
    p = "s04"; d = DUR[p]
    s = BG_NIGHT(p, (540, 560, 118), 980, 540, 53, nbats=1)
    s += fog(p, [1000, 1200], .18)
    s += mohan_bust(f"{p}m", p, 540, 1650, 2.05, 1, "night") + WATER_TOP(1650)
    s += RINGS_SVG(p, 540, 1658, 4, "#bcd4ff") + NEAR(p, 22, 10, (300, 520)) + fireflies(p, 6, 8, 1300, 1800)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -50) + FOG(p) + SHIM(p) + REEDS(p) + FIRE(p, 6)
    js += FT(f"#{p}m-pos", {"y": 1850}, {"y": 1650, "duration": 1.1, "ease": "power2.out"}, .15) + IDLE(f"{p}m", d, 2.0, 3.4) + BLINK(f"{p}m", [1.6, 2.9], 0, -4)
    js += RINGS_JS(p, 540, 1658, .3, 4, .6, 2.4, 6, .6, sy=1.8) + SWAY(f"#{p}m-body", 1.0, d, "0 0")
    return wrap(p, s, js)

# ---------------------------------------------------------------- 5 · uñas como garras
def s05():
    p = "s05"; d = DUR[p]
    s = BG_NIGHT(p, (820, 600, 120), 1260, 820, 61, rv=("#040918", "#0f2145"), nbats=1)
    s += rocks(120, 1390, 2.1, "#0c1224", "#2a3f86") + rocks(1020, 1400, 1.9, "#0c1224", "#2a3f86") + fog(p, [1280, 1480], .16)
    s += hand_rising(p, f"{p}h", 540, 1790, 2.3, 1, "night", up=200) + WATER_TOP(1790) + RINGS_SVG(p, 540, 1796, 4, "#bcd4ff")
    s += "".join(f'<circle id="{p}-dr{k}" cx="{x}" cy="{y}" r="{r}" fill="#dfeaff" opacity="0"/>' for k, (x, y, r) in enumerate(((380, 1520, 7), (470, 1470, 6), (610, 1470, 6), (700, 1520, 7), (540, 1440, 5))))
    s += NEAR(p, 31, 10, (300, 560))
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -60) + FOG(p) + SHIM(p) + REEDS(p)
    js += FT(f"#{p}h-pos", {"y": 2300}, {"y": 1790, "duration": .9, "ease": "power3.out"}, .15) + SWAY(f"#{p}h", 3.5, d, "0 300", .9)
    js += RINGS_JS(p, 540, 1796, .35, 4, .6, 2.2, 6, .6, sy=1.8)
    for k in range(5): js += FT(f"#{p}-dr{k}", {"y": 0, "opacity": 0}, {"y": 120, "opacity": .85, "duration": .8, "ease": "power2.in"}, .9 + k * .22) + TO(f"#{p}-dr{k}", {"opacity": 0, "duration": .15}, 1.7 + k * .22)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 6 · «Es el Mohán. Fuma tabaco»
def s06():
    p = "s06"; d = DUR[p]
    s = BG_NIGHT(p, (850, 720, 105), 1180, 850, 71, nbats=2)
    s += fog(p, [1200, 1340, 1560], .22)
    s += f'<ellipse cx="540" cy="1190" rx="430" ry="380" fill="url(#{p}-aura)"/>'
    s += boulder(540, 1740, 1.7, "#0c1224", "#2a3f86") + mohan_sit(f"{p}m", p, 540, 1570, 1.4, 1, "sil", eyes=False)
    ember, (ex, ey) = EMBER_AT(p, f"{p}ember", 540, 1570, 1.4)
    s += EYES_AT(p, f"{p}eyes", 540, 1570, 1.4) + ember + smoke(p, ex, ey, 5) + NEAR(p, 41, 12, (300, 620)) + fireflies(p, 6, 3, 1300, 1800)
    html = f'<div id="{p}-title"><span class="a">EL MOHÁN</span><span class="s">Tolima y Huila · Río Magdalena</span></div>'
    css = TITLE_CSS(f"#{p}-title", 300, 150) + f' #{p}-title .s {{ font-size:40px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:14px; color:#c8d4ea; }}'
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + FOG(p) + SHIM(p) + REEDS(p) + FIRE(p, 6)
    js += FT(f"#{p}eyes", {"opacity": 0}, {"opacity": 1, "duration": .45}, .35) + FT(f"#{p}ember", {"opacity": .7}, {"opacity": 1, "duration": .35, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .35)}, 0)
    js += FT(f".{p}-smk", {"y": 0, "x": 0, "opacity": 0, "scale": .5}, {"y": -230, "x": 30, "opacity": .9, "scale": 1.3, "duration": 2.4, "stagger": .5, "ease": "sine.out", "immediateRender": False}, .3)
    js += FT(f".{p}-smk", {"opacity": .9}, {"opacity": 0, "duration": .9, "stagger": .5, "ease": "power1.in", "immediateRender": False}, 1.8)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 22}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .15) + TO(f"#{p}-title", {"opacity": 0, "duration": .45}, d - 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · toca tiple
def s07():
    p = "s07"; d = DUR[p]
    s = BG_NIGHT(p, (190, 520, 90), 1180, 190, 83, frame=False)
    s += fog(p, [1100, 1300, 1560], .2)
    s += mohan_sit(f"{p}m", p, 500, 1430, 2.6, 1, "night") + notes(p, 613, 1142, 8) + NEAR(p, 51, 8, (300, 520))
    js = CAM(p, 1.0, 1.1, 0, -10, 0, 20) + FOG(p) + SHIM(p) + REEDS(p)
    js += FT(f"#{p}m-aR", {"rotation": -13, "svgOrigin": "0 0"}, {"rotation": 13, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .2)}, 0)
    js += FT(f"#{p}m-tiple", {"rotation": -53, "svgOrigin": "34 -118"}, {"rotation": -50, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .4)}, 0) + IDLE(f"{p}m", d, 1.2, 2.6) + BLINK(f"{p}m", [1.2], 0, -4)
    js += FLOATUP(f".{p}-nt", .25, -520, 160, 2.2, .24, 14)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · cada remolino
def s08():
    p = "s08"; d = DUR[p]
    s = BG_NIGHT(p, (230, 520, 100), 760, 230, 91, nbats=1)
    leaves = "".join(f'<ellipse cx="{r_*math.cos(a):.0f}" cy="{r_*math.sin(a):.0f}" rx="30" ry="12" fill="#1c3a28" transform="rotate({a*57.3:.0f} {r_*math.cos(a):.0f} {r_*math.sin(a):.0f})"/>' for r_, a in ((300, .6), (210, 2.5), (360, 4.0), (150, 5.3)))
    s += whirl(p, 540, 1350, 420, .34, 3, "#bcd0f0", leaves) + whirl(f"{p}b", 170, 1050, 130, .3, 2, "#9fb7d9") + whirl(f"{p}c", 900, 1090, 150, .3, 2, "#9fb7d9")
    s += fog(p, [820, 1000], .18) + rocks(860, 800, 1.2, "#0c1224", "#2a3f86") + water_eyes(p, f"{p}e", 860, 690, .5, 30) + RINGS_SVG(p, 540, 1350, 3, "#bcd4ff") + NEAR(p, 61, 8, (260, 460))
    js = CAM(p, 1.0, 1.15, 0, -10, 0, -40) + FOG(p) + SHIM(p) + REEDS(p)
    js += FT(f"#{p}-whirl", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -420, "duration": d, "ease": "none"}, 0) + FT(f"#{p}b-whirl", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -360, "duration": d, "ease": "none"}, 0) + FT(f"#{p}c-whirl", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -360, "duration": d, "ease": "none"}, 0)
    tk = lw(p, 2, wk(2, "conoce")) + .1
    js += FT(f"#{p}e", {"opacity": 0}, {"opacity": .9, "duration": .5}, tk) + BLINK(f"{p}e", [tk + 1.2], 0, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · le roba la carnada
def s09():
    p = "s09"; d = DUR[p]
    s = BG_NIGHT(p, (230, 560, 100), 1100, 230, 101, nbats=1)
    s += fog(p, [1150, 1350], .16) + RINGS_SVG(p, 670, 1550, 4, "#bcd4ff") + BANK()
    rod = '<g id="s09f-rod"><path d="M46 -110 L270 -340" stroke="#4a3320" stroke-width="7" stroke-linecap="round"/><path d="M270 -340 L300 -46" stroke="#e8f0ff" stroke-opacity=".75" stroke-width="2"/><ellipse id="s09-bob" cx="300" cy="-40" rx="9" ry="13" fill="#e0457b"/></g>'
    s += person(f"{p}f", p, 280, 1600, 1.3, "man", "side", "calm", True, skin="#b9795a", shirt="#e8e0cc", mustache=True, vest="#3a5a8a", scarf="#c0392b", hold=rod, tint="night")
    worm = '<path d="M-24 0 q8 -14 16 0 t16 0 t16 0" stroke="#e0786a" stroke-width="8" fill="none" stroke-linecap="round"/>'
    s += f'<clipPath id="{p}-hc"><rect x="560" y="0" width="520" height="1592"/></clipPath><g clip-path="url(#{p}-hc)"><g id="{p}-hh">' + hand_rising(p, f"{p}hd", 720, 1592, .8, -1, "night", up=130) + f'<g transform="translate(716,1432)">{worm}</g></g></g>'
    s += RINGS_SVG(p, 720, 1596, 3, "#bcd4ff", "ring2") + NEAR(p, 71, 10, (300, 520)) + fireflies(p, 6, 7, 1250, 1750)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + FOG(p) + SHIM(p) + REEDS(p) + FIRE(p, 6)
    tj = lw(p, 3, wk(3, "carnada")) - .2
    js += FT(f"#{p}-hh", {"y": 360}, {"y": 0, "duration": .45, "ease": "power2.out"}, tj - .15) + TO(f"#{p}-hh", {"y": 360, "duration": .5, "ease": "power2.in"}, tj + 1.2) + RINGS_JS(p, 720, 1596, tj - .1, 3, .5, 2.0, 5, .6, "ring2", sy=1.6)
    js += FT("#s09f-rod", {"rotation": 0, "svgOrigin": "46 -110"}, {"rotation": -7, "duration": .1, "ease": "power2.out", "yoyo": True, "repeat": 5}, tj) + FT("#s09-bob", {"y": 0}, {"y": 40, "duration": .15, "yoyo": True, "repeat": 3}, tj)
    js += RINGS_JS(p, 670, 1550, tj, 4, .5, 2.2, 6, .6, sy=1.8) + IDLE(f"{p}f", d, 2.2, 2.6) + FT(f"#{p}f-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -30, "duration": .3, "ease": "back.out"}, tj + .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · les enreda las redes
def s10():
    p = "s10"; d = DUR[p]
    s = BG_NIGHT(p, (800, 560, 105), 1050, 800, 111, nbats=0)
    s += fog(p, [1100, 1300, 1600], .16) + RINGS_SVG(p, 540, 1440, 4, "#bcd4ff") + net(p, f"{p}n", 540, 1420, 330, 150)
    s += water_eyes(p, f"{p}e", 880, 1180, .8) + BANK()
    s += person(f"{p}f", p, 190, 1780, 1.5, "man", "side", "surprised", True, skin="#b9795a", shirt="#e8e0cc", mustache=True, vest="#3a5a8a", scarf="#c0392b", tint="night")
    s += NEAR(p, 81, 10, (320, 560))
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + FOG(p) + SHIM(p) + REEDS(p)
    js += FT(f"#{p}n-n1", {"rotation": 0, "scaleX": 1, "scaleY": 1, "svgOrigin": "0 0"}, {"rotation": 230, "scaleX": .42, "scaleY": .8, "duration": 1.0, "ease": "power2.inOut"}, .15)
    js += FT(f"#{p}n-n2", {"rotation": 0, "scaleX": 1, "scaleY": 1, "svgOrigin": "0 0"}, {"rotation": -200, "scaleX": .5, "scaleY": .9, "duration": 1.1, "ease": "power2.inOut"}, .1)
    js += FT(f"#{p}n-knot", {"opacity": 0}, {"opacity": .95, "duration": .4}, .9) + RINGS_JS(p, 540, 1440, .2, 4, .4, 1.8, 7, .55, sy=2.2)
    js += FT(f"#{p}e", {"opacity": 0}, {"opacity": .9, "duration": .4}, .5) + BLINK(f"{p}e", [1.1], 0, 0) + IDLE(f"{p}f", d, 2.0, 2.4) + BLINK(f"{p}f", [.8, 1.8], 0, -2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 11 · voltea las canoas
def s11():
    p = "s11"; d = DUR[p]
    s = BG_NIGHT(p, (260, 560, 105), 1100, 260, 121, nbats=1)
    s += fog(p, [1150, 1350], .15) + RINGS_SVG(p, 540, 1470, 5, "#cfe0ff") + hat_float(f"{p}hat", p, 780, 1510, .9)
    s += water_eyes(p, f"{p}e", 840, 1330, .7) + canoe(f"{p}c", p, 540, 1440, 1.35, 1, "night", rod=True)
    s += "".join(f'<circle id="{p}-dr{k}" cx="{540 + (k - 7.5) * 14:.0f}" cy="1440" r="{6 + (k % 3) * 3}" fill="#dfeaff" opacity="0"/>' for k in range(16))
    s += NEAR(p, 91, 8, (300, 520))
    ts = .4
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + FOG(p) + SHIM(p) + REEDS(p)
    js += FT(f"#{p}c", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 13, "duration": .3, "ease": "sine.inOut"}, .0) + TO(f"#{p}c", {"rotation": 188, "duration": .8, "ease": "power2.in"}, .3)
    js += TO(f"#{p}c-pos", {"y": 1385, "duration": .4, "ease": "power2.out"}, .3) + TO(f"#{p}c-pos", {"y": 1448, "duration": .6, "ease": "bounce.out"}, .7)
    js += TO(f"#{p}c-fish", {"opacity": 0, "y": 140, "duration": .3}, .5) + TO(f"#{p}cl-lamp", {"opacity": 0, "duration": .25}, .55) + TO(f"#{p}c-rod", {"opacity": 0, "duration": .2}, .5)
    js += RINGS_JS(p, 540, 1470, ts + .3, 5, .35, 2.0, 7, .65, sy=2.2)
    for k in range(16):
        dx = (k - 7.5) * 24; up = -170 - (k * 37 % 130)
        js += FT(f"#{p}-dr{k}", {"x": 0, "y": 0, "opacity": 0}, {"x": dx, "y": up, "opacity": .9, "duration": .8, "ease": "power2.out"}, ts + .45 + (k % 4) * .04)
        js += TO(f"#{p}-dr{k}", {"x": dx * 1.25, "y": 40, "opacity": 0, "duration": .8, "ease": "power2.in"}, ts + 1.2 + (k % 4) * .04)
    js += FT(f"#{p}hat", {"opacity": 0, "y": 1470}, {"opacity": 1, "y": 1510, "duration": .5, "ease": "bounce.out"}, 1.0) + FT(f"#{p}e", {"opacity": 0}, {"opacity": .9, "duration": .4}, 1.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 12 · las muchachas que lavan ropa
def s12():
    p = "s12"; d = DUR[p]
    s = BG_NIGHT(p, (800, 600, 110), 1130, 800, 131, nbats=1)
    s += fog(p, [1180, 1380], .16)
    s += (f'<path d="M-40 1620 Q300 1580 600 1620 Q860 1580 1120 1620 L1120 1960 L-40 1960Z" fill="#101626"/><path d="M-40 1620 Q300 1580 600 1620 Q860 1580 1120 1620" stroke="#2a3f86" stroke-opacity=".5" stroke-width="5" fill="none"/>')
    s += rocks(540, 1700, 1.2, "#171f33", "#34498f")
    s += (f'<g transform="translate(540,1676)"><ellipse cx="0" cy="8" rx="150" ry="30" fill="#000" opacity=".35"/><path d="M-130 -4 Q-110 40 0 44 Q110 40 130 -4Z" fill="#7a4a22"/><ellipse cx="0" cy="-4" rx="130" ry="26" fill="#a9753a"/>'
          f'<ellipse cx="0" cy="-8" rx="104" ry="18" fill="#dfeaff" opacity=".7"/><path d="M-70 -14 Q-30 -34 20 -20 Q60 -30 90 -12 Q40 -4 -20 -6Z" fill="#f4efe2"/><path d="M30 -16 Q60 -36 84 -14Z" fill="#c0392b"/></g>')
    s += person(f"{p}a", p, 290, 1730, 1.45, "woman", "front", "calm", False, skin="#c58a68", hair="#14100e", shirt="#f4ead6", skirt="#c0392b", hairstyle="braid", apron="#fff4e0", tint="night")
    s += person(f"{p}b", p, 800, 1740, 1.4, "woman", "front", "calm", False, skin="#b9795a", hair="#2a1a14", shirt="#efe6d2", skirt="#3a7ac9", hairstyle="bun", flip=-1, flower="#e0457b", tint="night")
    s += NEAR(p, 101, 8, (260, 460)) + fireflies(p, 7, 6, 1250, 1750)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + FOG(p) + SHIM(p) + REEDS(p) + FIRE(p, 7)
    for i, ph in ((f"{p}a", 0), (f"{p}b", .25)):
        js += FT(f"#{i}-aL", {"rotation": -14, "svgOrigin": "0 0"}, {"rotation": -38, "duration": .35, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .35)}, ph)
        js += FT(f"#{i}-aR", {"rotation": -38, "svgOrigin": "0 0"}, {"rotation": -14, "duration": .35, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .35)}, ph + .05)
        js += FT(f"#{i}-body", {"y": 0}, {"y": 6, "duration": .35, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .35)}, ph) + IDLE(i, d, 1.4, 2.8) + BLINK(i, [1.0 + ph * 2, 2.2], 0, -2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · ropa flotando y la mano peluda
def s13():
    p = "s13"; d = DUR[p]
    s = BG_NIGHT(p, (300, 600, 110), 1000, 300, 141, nbats=0)
    s += fog(p, [1080, 1300], .16) + RINGS_SVG(p, 780, 1650, 4, "#bcd4ff") + clothes(p, 540, 1400)
    s += hand_rising(p, f"{p}h", 780, 1640, 1.5, 1, "night", up=190) + WATER_TOP(1640) + NEAR(p, 111, 8, (260, 480))
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -40) + FOG(p) + SHIM(p) + REEDS(p)
    js += FT(f".{p}-clo", {"x": -520}, {"x": 1500, "duration": d + 1.5, "ease": "none", "stagger": .35}, -.2) + FT(f".{p}-clo", {"rotation": -6}, {"rotation": 6, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / 1.3), "stagger": .25}, 0)
    th = lw(p, 4, wk(4, "lavar")) - .3
    js += FT(f"#{p}h-pos", {"y": 2100}, {"y": 1640, "duration": .9, "ease": "power3.out"}, th) + FT(f"#{p}h", {"rotation": 6, "svgOrigin": "0 300"}, {"rotation": -6, "duration": 1.6, "ease": "sine.inOut"}, th + .9)
    js += RINGS_JS(p, 780, 1650, th, 4, .5, 2.2, 6, .6, sy=1.8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 14 · su música las encanta
def s14():
    p = "s14"; d = DUR[p]
    s = BG_NIGHT(p, (840, 520, 100), 1250, 840, 151, nbats=1)
    s += f'<g opacity=".5">' + whirl(p, 540, 1300, 520, 1.0, 3, "#ffe9a8") + '</g>'
    s += boulder(960, 1340, .5, "#0c1224", "#2a3f86") + mohan_sit(f"{p}m", p, 960, 1300, .42, -1, "sil", eyes=False) + EYES_AT(p, f"{p}eyes", 960, 1300, .42, -1)
    s += person(f"{p}g", p, 540, 2010, 2.7, "woman", "front", "blank", False, skin="#c58a68", hair="#14100e", shirt="#f4ead6", skirt="#c0392b", hairstyle="long", tint="night")
    s += notes(p, 220, 1500, 5) + notes(p, 860, 1480, 5, "nt2") + RINGS_SVG(p, 960, 1180, 4, "#ffe9a8") + NEAR(p, 121, 6, (260, 420))
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + SHIM(p) + REEDS(p)
    js += FT(f"#{p}-whirl", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 360, "duration": d + 1, "ease": "none"}, 0) + FT(f"#{p}eyes", {"opacity": 0}, {"opacity": 1, "duration": .4}, .3)
    js += RINGS_JS(p, 960, 1180, .3, 4, .6, 2.2, 7, .55, sy=7) + FLOATUP(f".{p}-nt", .2, -300, -30, 2.4, .3, 16) + FLOATUP(f".{p}-nt2", .4, -300, 30, 2.4, .3, 16)
    js += IDLE(f"{p}g", d, 3.0, 3.6) + SWAY(f"#{p}g-hairb", 1.8, d, "0 -300") + BLINK(f"{p}g", [1.6, 3.4], 0, -2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · se las lleva a su cueva
def s15():
    p = "s15"; d = DUR[p]
    s = BG_NIGHT(p, (230, 520, 100), 1180, 230, 161, nbats=2)
    s += cave(p, f"{p}cv", 540, 1250, 1.5, True) + RINGS_SVG(p, 540, 1130, 5, "#ffe28a") + fog(p, [1260, 1420], .16)
    cols = ((430, "#c0392b"), (560, "#3a7ac9"), (650, "#7a3a6a"))
    for k, (x, c) in enumerate(cols):
        s += person(f"{p}w{k}", p, x, 1700, 1.15, "woman", "back", "calm", False, skin="#c58a68", hair="#08080c", shirt="#f4ead6", skirt=c, tint="night", shadow=False)
    s += NEAR(p, 131, 6, (260, 420)) + fireflies(p, 6, 2, 1350, 1800) + notes(p, 300, 1500, 4) + notes(p, 800, 1500, 4, "nt2")
    js = CAM(p, 1.0, 1.28, 0, -30, 0, -90) + FOG(p) + SHIM(p) + REEDS(p) + FT(f"#{p}cv-glow", {"opacity": .75}, {"opacity": 1, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .4)}, 0)
    for k, (x, c) in enumerate(cols):
        ph = k * .22; xe = 540 + (k - 1) * 22
        js += FT(f"#{p}w{k}-pos", {"x": x, "y": 1700, "scale": 1.15, "opacity": 1}, {"x": xe, "y": 1270, "scale": .5, "duration": d - ph, "ease": "none"}, ph)
        js += FT(f"#{p}w{k}-lL", {"rotation": -16, "svgOrigin": "0 0"}, {"rotation": 16, "duration": .4, "repeat": int(d / .4), "yoyo": True, "ease": "sine.inOut"}, ph) + FT(f"#{p}w{k}-lR", {"rotation": 16, "svgOrigin": "0 0"}, {"rotation": -16, "duration": .4, "repeat": int(d / .4), "yoyo": True, "ease": "sine.inOut"}, ph)
        js += TO(f"#{p}w{k}-pos", {"opacity": 0, "duration": .35}, d - .4)
    js += RINGS_JS(p, 540, 1130, .2, 5, .5, 2.2, 7, .6, sy=7) + FLOATUP(f".{p}-nt", .3, -260, 40, 2.2, .3, 14) + FLOATUP(f".{p}-nt2", .5, -260, -40, 2.2, .3, 14)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · guarda oro y tesoros
def s16():
    p = "s16"; d = DUR[p]
    st = "".join(f'<path d="M{x} -20 L{x+30} {70 + (k*53)%150} L{x+60} -20Z" fill="#070a14"/>' for k, x in enumerate(range(-60, 1100, 90)))
    s = defs(p, "dark") + '<rect width="1080" height="1920" fill="#06070e"/>'
    s += f'<path d="M-40 -20 L1120 -20 L1120 120 Q540 240 -40 120Z" fill="#090c18"/><g>{st}</g>'
    s += '<path d="M0 300 Q120 700 0 1500 L0 1920 L90 1920 Q40 1100 160 560 Z" fill="#0a0e1c"/><path d="M1080 300 Q960 700 1080 1500 L1080 1920 L990 1920 Q1040 1100 920 560 Z" fill="#0a0e1c"/>'
    s += f'<ellipse id="{p}-halo" cx="540" cy="1420" rx="700" ry="560" fill="url(#{p}-gold)" opacity=".6"/><ellipse cx="540" cy="1760" rx="620" ry="170" fill="#7a5214" opacity=".6"/>'
    s += f'<g class="{p}-far">' + coin_pile(p, 170, 1640, 1.6, 36, 5) + coin_pile(p, 930, 1660, 1.5, 34, 6) + idol(p, 760, 1530, 1.9) + chest(p, 400, 1580, 2.2) + '</g>'
    s += f'<g class="{p}-near">' + coin_pile(p, 540, 1860, 1.9, 40, 7) + '</g>'
    pts = ((300, 1250), (470, 1180), (640, 1300), (820, 1220), (200, 1500), (560, 1420), (900, 1450), (400, 1700), (700, 1640), (130, 1380), (980, 1330), (520, 1090))
    s += "".join(sparkle(p, x, y, 1.1 + (k % 3) * .35, "spk") for k, (x, y) in enumerate(pts))
    js = CAM(p, 1.0, 1.18, 0, 0, 0, -40) + PAR(p, "far", 20, -20) + PAR(p, "near", 50, -50) + FT(f"#{p}-halo", {"opacity": .45}, {"opacity": .75, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .6)}, 0)
    js += FT(f".{p}-spk", {"opacity": 0, "scale": .2, "rotation": 0}, {"opacity": 1, "scale": 1.2, "rotation": 45, "duration": .35, "ease": "power2.out", "stagger": .17, "yoyo": True, "repeat": 3, "repeatDelay": .35}, .2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · el pescador deja el tabaco
def s17():
    p = "s17"; d = DUR[p]
    s = BG_NIGHT(p, (820, 600, 105), 1150, 820, 171, nbats=1)
    s += fog(p, [1200, 1380], .16) + '<path d="M-40 1520 Q540 1470 1120 1540 L1120 1960 L-40 1960Z" fill="#232b47"/><path d="M-40 1520 Q540 1470 1120 1540" stroke="#4a5fa8" stroke-opacity=".5" stroke-width="5" fill="none"/>'
    s += offerings(p, f"{p}o", 760, 1760, .8)
    s += person(f"{p}f", p, 380, 1780, 1.6, "man", "side", "calm", True, skin="#b9795a", shirt="#e8e0cc", mustache=True, vest="#3a5a8a", scarf="#c0392b", tint="night")
    s += NEAR(p, 181, 6, (260, 420)) + fireflies(p, 6, 8, 1300, 1800)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + FOG(p) + SHIM(p) + REEDS(p) + FIRE(p, 6)
    tt_ = max(.4, lw(p, 6, wk(6, "tabaco")) - .45)
    js += FT(f"#{p}o-tab", {"y": -220, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .6, "ease": "bounce.out"}, tt_)
    js += FT(f"#{p}o-sal", {"opacity": 0}, {"opacity": 0, "duration": .01}, 0) + FT(f"#{p}o-bot", {"opacity": 0}, {"opacity": 0, "duration": .01}, 0)
    js += FT(f"#{p}f-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -42, "duration": .5, "ease": "power2.out"}, tt_ - .3) + TO(f"#{p}f-aR", {"rotation": 0, "duration": .6}, tt_ + 1.0)
    js += FT(f"#{p}f-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 14, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, .3) + BLINK(f"{p}f", [1.6], 0, -2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · sal, aguardiente
def s18():
    p = "s18"; d = DUR[p]
    s = BG_NIGHT(p, (200, 540, 95), 820, 200, 191, nbats=0)
    s += fog(p, [880, 1060], .16) + '<path d="M-40 1180 Q540 1120 1120 1190 L1120 1960 L-40 1960Z" fill="#232b47"/><path d="M-40 1180 Q540 1120 1120 1190" stroke="#4a5fa8" stroke-opacity=".5" stroke-width="5" fill="none"/>'
    s += "".join(f'<circle cx="{(k*173)%1080}" cy="{1240+(k*97)%640}" r="{2+k%3}" fill="#3a4672" opacity=".7"/>' for k in range(40))
    s += offerings(p, f"{p}o", 540, 1560, 1.5) + sparkle(p, 700, 1330, 1.4, "spk") + sparkle(p, 560, 1380, 1.0, "spk") + NEAR(p, 201, 4, (240, 380))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + FOG(p) + SHIM(p) + REEDS(p)
    ts, tb = lw(p, 6, wk(6, "sal")) - .15, lw(p, 6, wk(6, "aguardiente")) - .15
    js += FT(f"#{p}o-sal", {"y": -240, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .55, "ease": "bounce.out"}, max(.1, ts)) + FT(f"#{p}o-bot", {"y": -260, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .55, "ease": "bounce.out"}, max(.4, tb))
    js += FT(f".{p}-spk", {"opacity": 0, "scale": .2}, {"opacity": 1, "scale": 1.2, "duration": .4, "stagger": .3, "yoyo": True, "repeat": 3}, tb + .4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · la marea se las lleva
def s19():
    p = "s19"; d = DUR[p]
    s = BG_NIGHT(p, (820, 560, 100), 900, 820, 211, nbats=0)
    s += fog(p, [960, 1140], .16) + '<path d="M-40 1300 Q540 1250 1120 1310 L1120 1960 L-40 1960Z" fill="#232b47"/>'
    s += offerings(p, f"{p}o", 540, 1580, 1.3)
    wave = ('<g id="s19-wave"><path d="M-80 0 Q80 -34 230 0 T540 0 T850 0 T1160 0 L1160 800 L-80 800Z" fill="#0e1f44" opacity=".93"/>'
            '<path d="M-80 0 Q80 -34 230 0 T540 0 T850 0 T1160 0" stroke="#dfeaff" stroke-opacity=".75" stroke-width="9" fill="none" stroke-linecap="round"/>'
            '<path d="M-80 30 Q80 0 230 30 T540 30 T850 30 T1160 30" stroke="#9fb7d9" stroke-opacity=".4" stroke-width="5" fill="none"/></g>')
    s += wave + water_eyes(p, f"{p}e", 540, 1060, .8) + NEAR(p, 221, 4, (240, 380))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -20) + FOG(p) + SHIM(p) + REEDS(p)
    js += FT("#s19-wave", {"y": 1960}, {"y": 1470, "duration": 1.1, "ease": "power2.out"}, .25) + TO("#s19-wave", {"y": 1700, "duration": 1.4, "ease": "sine.inOut"}, 2.0)
    for k, (suf, dx, dy, rot) in enumerate((("tab", 420, -90, 40), ("sal", 360, -40, -30), ("bot", 300, -120, 70))):
        js += TO(f"#{p}o-{suf}", {"x": dx, "y": dy, "rotation": rot, "opacity": 0, "duration": 1.6, "ease": "sine.in"}, .9 + k * .12)
    js += FT(f"#{p}e", {"opacity": 0}, {"opacity": .9, "duration": .5}, d - 1.4) + BLINK(f"{p}e", [d - .5], 0, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 20 · se oye un tiple en medio del río
def s20():
    p = "s20"; d = DUR[p]
    s = BG_NIGHT(p, (260, 600, 100), 1050, 260, 231, nbats=1)
    s += boulder(900, 1090, .55, "#0c1224", "#2a3f86") + mohan_sit(f"{p}m", p, 900, 1050, .4, -1, "sil", eyes=False) + EYES_AT(p, f"{p}eyes", 900, 1050, .4, -1) + RINGS_SVG(p, 900, 1100, 4, "#ffe9a8")
    s += fog(p, [1100, 1260, 1440], .26) + canoe(f"{p}c", p, 520, 1520, 1.35, 1, "night", rod=False, look="side") + notes(p, 860, 1040, 7)
    s += NEAR(p, 241, 10, (300, 560)) + fireflies(p, 6, 5, 1250, 1750)
    js = CAM(p, 1.0, 1.15, 0, 0, 0, -30) + FOG(p, 220) + SHIM(p) + REEDS(p) + FIRE(p, 6)
    js += FT(f"#{p}eyes", {"opacity": 0}, {"opacity": 1, "duration": .6}, .8) + FLOATUP(f".{p}-nt", .3, -60, -520, 3.0, .4, 10) + RINGS_JS(p, 900, 1100, .4, 4, .8, 2.6, 8, .5, sy=3)
    js += FT(f"#{p}c-pos", {"y": 1520}, {"y": 1532, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0) + FT(f"#{p}cl-lamp", {"opacity": .85}, {"opacity": 1, "duration": .25, "yoyo": True, "repeat": int(d / .25)}, 0)
    js += IDLE(f"{p}cf", d, 1.5, 2.4) + BLINK(f"{p}cf", [1.4, 2.6], 0, -2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · no te acerques
def s21():
    p = "s21"; d = DUR[p]
    s = BG_NIGHT(p, (260, 560, 100), 980, 260, 251, nbats=0)
    s += water_eyes(p, f"{p}e", 820, 1330, 1.7) + fog(p, [1040, 1240, 1500], .2)
    s += person(f"{p}f", p, 480, 2060, 2.7, "man", "front", "scared", True, skin="#b9795a", shirt="#e8e0cc", mustache=True, vest="#3a5a8a", scarf="#c0392b", tint="night")
    s += NEAR(p, 261, 4, (260, 380))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + FOG(p) + SHIM(p) + REEDS(p)
    js += FT(f"#{p}e", {"opacity": 0}, {"opacity": .95, "duration": .4}, .2) + BLINK(f"{p}e", [1.2], 0, 0) + FT(f"#{p}e", {"scale": 1.7}, {"scale": 2.1, "duration": d, "ease": "sine.inOut", "svgOrigin": "820 1330"}, 0)
    js += FT(f"#{p}f", {"x": -3}, {"x": 3, "duration": .06, "yoyo": True, "repeat": int(d / .06)}, 0) + BLINK(f"{p}f", [1.0], 0, -2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · ¿Tú le dejarías ofrenda?
def s22():
    p = "s22"; d = DUR[p]
    s = BG_NIGHT(p, (830, 780, 95), 1100, 830, 271, nbats=1)
    s += '<path d="M-40 1560 Q540 1500 1120 1570 L1120 1960 L-40 1960Z" fill="#232b47"/><path d="M-40 1560 Q540 1500 1120 1570" stroke="#4a5fa8" stroke-opacity=".5" stroke-width="5" fill="none"/>'
    s += water_eyes(p, f"{p}e", 540, 1250, 1.3) + fog(p, [1180, 1380], .2) + offerings(p, f"{p}o", 540, 1730, 1.1) + sparkle(p, 650, 1560, 1.2, "spk") + NEAR(p, 281, 6, (260, 420))
    html = f'<div id="{p}-title"><span>¿TE ATREVERÍAS?</span></div>'
    css = TITLE_CSS(f"#{p}-title", 310, 120, "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + FOG(p) + SHIM(p) + REEDS(p)
    js += FT(f"#{p}-title", {"opacity": 0, "scale": .85}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "back.out(1.7)"}, .15) + FT(f"#{p}-title", {"scale": 1}, {"scale": 1.05, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .8)
    js += FT(f"#{p}e", {"opacity": 0}, {"opacity": .95, "duration": .5}, .3) + BLINK(f"{p}e", [1.3], 0, 0) + FT(f".{p}-spk", {"opacity": 0, "scale": .2}, {"opacity": 1, "scale": 1.2, "duration": .4, "yoyo": True, "repeat": 3}, .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 23 · tarjeta final del canal
ICON = open(os.path.join(ROOT, "assets", "brand", "icono.svg"), encoding="utf-8").read() if os.path.exists("assets/brand/icono.svg") else ""
ICON_INNER = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", ICON, flags=re.S)
def s23():
    p = "s23"; d = DUR[p]
    s = BG_NIGHT(p, None, 1500, None, 291, nbats=0, frame=False)
    s += fog(p, [1500, 1680], .2)
    s += (f'<clipPath id="{p}-circ"><circle cx="512" cy="512" r="512"/></clipPath><g transform="translate(356,470) scale(.36)"><g id="{p}-badge"><circle cx="512" cy="512" r="540" fill="#bcd0ff" opacity=".16" filter="url(#{p}-glow)"/>'
          f'<g clip-path="url(#{p}-circ)">{ICON_INNER}</g><circle cx="512" cy="512" r="508" fill="none" stroke="#f6f1de" stroke-opacity=".7" stroke-width="10"/></g></g>')
    html = (f'<div id="{p}-top"><span>¿TE ATREVERÍAS?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Colombia</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 310, 120, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name .t {{ font-size:38px; font-weight:400; letter-spacing:.24em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FOG(p)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .6) + TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, d - 2.0)
    return wrap(p, s, js, html, css, fade=False)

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
