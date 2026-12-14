#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'La Patasola' (9:16, episodio 3: ~98 s, con minihistoria).  Uso: python3 tools/build.py [--audio]"""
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
SCENE_DEF = [("s01",0,0),("s02",0,W(0,9)),("s03",1,0),("s04",1,W(1,7)),("s05",2,0),("s06",2,W(2,8)),("s07",3,0),("s08",3,W(3,5)),
             ("s09",4,0),("s10",4,W(4,3)),("s11",4,W(4,11)),("s12",5,0),("s13",5,W(5,8)),("s14",5,W(5,10)),("s15",6,0),("s16",6,W(6,6)),
             ("s17",7,0),("s18",7,W(7,3)),("s19",7,W(7,6)),("s20",8,0),("s21",8,W(8,4)),("s22",9,0),("s23",10,0),("s24",10,W(10,4)),
             ("s25",10,W(10,7)),("s26",10,W(10,10)),("s27",11,0),("s28",11,W(11,6)),("s29",11,1.0),("s30",12,0),("s31",12,W(12,6)),
             ("s32",13,0),("s33",14,0),("s34",14,W(14,2)),("s35",14,W(14,10)),("s36",15,0),("s37",15,W(15,6)),("s38",15,W(15,12)),
             ("s39",16,0),("s40",16,W(16,9)),("s41",17,0),("s42",18,0)]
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

# =========================================================== ESCENAS · LA PATASOLA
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


# ------------------------------------------------------------ helpers propios de la Patasola
HAS = {"gua": set(), "palma": set()}
def STEP(i, t0, t1, per=.62, amp=24, arms=("aL", "aR"), bob=7):
    """ciclo de caminar SIN desplazamiento (el desplazamiento se anima aparte)"""
    n = max(1, int((t1 - t0) / (per / 2)))
    js = FT(f"#{i}-lL", {"rotation": -amp, "svgOrigin": "0 0"}, {"rotation": amp, "duration": per/2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, t0)
    js += FT(f"#{i}-lR", {"rotation": amp, "svgOrigin": "0 0"}, {"rotation": -amp, "duration": per/2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, t0)
    for a, s_ in (("aL", 1), ("aR", -1)):
        if a in arms: js += FT(f"#{i}-{a}", {"rotation": s_*amp*.8, "svgOrigin": "0 0"}, {"rotation": -s_*amp*.8, "duration": per/2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, t0)
    js += FT(f"#{i}-body", {"y": 0}, {"y": -bob, "duration": per/4, "ease": "sine.inOut", "repeat": n*2, "yoyo": True}, t0)
    return js

def HOP(i, x0, x1, t0, t1, n=3, h=80):
    """la Patasola avanza a saltos sobre su única pierna"""
    T = (t1 - t0) / n
    js = FT(f"#{i}-pos", {"x": x0}, {"x": x1, "duration": t1 - t0, "ease": "none"}, t0)
    for k in range(n):
        js += FT(f"#{i}", {"y": 0}, {"y": -h, "duration": T*.5, "ease": "power2.out", "immediateRender": False}, t0 + k*T) + TO(f"#{i}", {"y": 0, "duration": T*.5, "ease": "power2.in"}, t0 + k*T + T*.5)
    js += FT(f"#{i}-aL", {"rotation": 22, "svgOrigin": "0 0"}, {"rotation": -38, "duration": T*.5, "ease": "sine.inOut", "yoyo": True, "repeat": 2*n - 1}, t0)
    js += FT(f"#{i}-aR", {"rotation": -22, "svgOrigin": "0 0"}, {"rotation": 38, "duration": T*.5, "ease": "sine.inOut", "yoyo": True, "repeat": 2*n - 1}, t0)
    js += FT(f"#{i}-hair", {"rotation": -4, "svgOrigin": "0 -300"}, {"rotation": 7, "duration": T*.5, "ease": "sine.inOut", "yoyo": True, "repeat": 2*n - 1}, t0)
    return js

def GLOW(i, d, lo=.75, per=.3):
    return FT(f"#{i}-eyes", {"opacity": lo}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / per)}, 0)

def BUSH(x, y, s=1.0, col="#03060c", seed=1):
    r = R(seed); o = f'<g transform="translate({x},{y}) scale({s})">'
    for k in range(9):
        o += f'<ellipse cx="{r.uniform(-170,170):.0f}" cy="{r.uniform(-120,40):.0f}" rx="{r.uniform(60,120):.0f}" ry="{r.uniform(44,80):.0f}" fill="{col}"/>'
    return o + '</g>'

def BG_MONTE(p, moon_xy=(790, 540, 105), horizon=1130, seed=3, pal="night", frame=True, nbats=0, owl_xy=None, shoot_t=None, shoot_xy=(120, 110),
             palms=(), cafe=True, mt=("#0c1433", "#101b3d"), mh=("#2a3a7a", "#34478a"), hill="#0b1330", ground="#0a121a", terr=("#0b2a2a", "#1d5a46"), star_n=80):
    """fondo de montaña cafetera: cielo, luna, cordilleras, lomas con cafetales, palmas de cera y suelo"""
    s = defs(p, pal) + sky(p)
    if star_n: s += stars(p, seed, star_n, 880)
    if moon_xy: s += moon(p, *moon_xy)
    if frame: s += wisps(p, seed + 9, [300, 470, 700], "#7d93cf", .13)
    if frame and shoot_t is not None: s += shoot(p, *shoot_xy)
    s += f'<g class="{p}-far">' + mountains(p, horizon - 30, [(mt[0], 300, mh[0]), (mt[1], 210, mh[1])]) + '</g>'
    s += hills(p, horizon, hill, seed + 2, 70)
    if cafe: s += terraces(p, horizon + 6, horizon + 360, terr[0], terr[1], 6, seed + 4)
    for px, py, ps in palms: s += palma_cera(p, px, py, ps)
    if palms: HAS["palma"].add(p)
    s += f'<rect x="0" y="{horizon+360}" width="1080" height="{1920-horizon-360}" fill="{ground}"/>'
    if frame:
        s += bats(p, nbats, seed + 40) + canopy(p, "l", seed + 7) + canopy(p, "r", seed + 8, reach=360, drop=270)
        if owl_xy: s += owl(p, *owl_xy)
        DECOR[p] = {"bats": nbats, "owl": bool(owl_xy), "shoot": shoot_t}
    return s

def GUA(p, xs=(30, 110, 990, 1060), seed=5, hmin=820, hmax=1200, cls="gua"):
    HAS["gua"].add(p); return guadual(p, xs, 1960, seed, hmin, hmax, cls=cls)
def GUA_JS(p, d, deg=1.4):
    js = SWAY(f".{p}-gua", deg, d, "540 1920") if p in HAS["gua"] else ""
    return js + (SWAY(f".{p}-palma", .8, d, "540 1920") if p in HAS["palma"] else "")

def LANT(i, x, y, s=1.0): return lantern(i, "", x, y, s)       # (se redefine por escena con el prefijo p)

def MACHETE_HOLD(i):
    return f'<g transform="translate(46,-212)"><g id="{i}-mc"><g transform="translate(0,104) rotate(180)">{machete(0, 0, 1.0, 0)}</g></g></g>'

# ---------------------------------------------------------------- 1 · gancho
def s01():
    p = "s01"; d = DUR[p]
    s = BG_MONTE(p, (790, 520, 118), 1110, 3, nbats=2, shoot_t=1.3, shoot_xy=(90, 120), palms=[(150, 1190, .95), (940, 1180, 1.05), (70, 1200, .7)])
    s += fog(p, [1160, 1330], .18) + path_road(1110, "#101c26", "#1b2c3a", 0) + f'<ellipse cx="540" cy="1150" rx="250" ry="340" fill="url(#{p}-aura)"/>'
    s += patasola_bella(f"{p}w", p, 540, 1300, .82, 1, "night") + GUA(p) + fireflies(p, 8, 4, 1250, 1750)
    html = f'<div id="{p}-title"><span class="a">NO SIGAS</span><span class="b">ESA VOZ</span></div>'
    css = TITLE_CSS(f"#{p}-title", 300, 160) + f' #{p}-title .b {{ color:#ffcf6e; }}'
    js = CAM(p, 1.0, 1.12, 0, -10, 0, -30) + FOG(p) + FIRE(p, 8) + GUA_JS(p, d)
    js += FT(f"#{p}w-aR", {"rotation": -140, "svgOrigin": "0 0"}, {"rotation": -112, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .5)}, 0)
    js += BLINK(f"{p}w", [1.3, 2.4], 0, -2) + IDLE(f"{p}w", d, 2.0, 2.4)
    js += FT(f"#{p}-title", {"opacity": 0, "scale": .9}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "back.out(1.6)"}, .1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · un hombre sube hacia ella
def s02():
    p = "s02"; d = DUR[p]
    s = BG_MONTE(p, (790, 520, 118), 1110, 3, nbats=1, palms=[(150, 1190, .95), (940, 1180, 1.05), (70, 1200, .7)])
    s += fog(p, [1160, 1330], .18) + path_road(1110, "#101c26", "#1b2c3a", 0) + f'<ellipse cx="540" cy="1150" rx="250" ry="340" fill="url(#{p}-aura)"/>'
    s += patasola_bella(f"{p}w", p, 540, 1300, .82, 1, "night")
    s += person(f"{p}a", p, 540, 1700, 1.35, "man", "back", "calm", True, shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), tint="night", hold=lantern(f"{p}a", p, 56, -88, 1.1))
    s += GUA(p) + fireflies(p, 8, 4, 1250, 1750)
    html = f'<div id="{p}-title"><span class="a">NO SIGAS</span><span class="b">ESA VOZ</span></div>'
    css = TITLE_CSS(f"#{p}-title", 300, 160) + f' #{p}-title .b {{ color:#ffcf6e; }}'
    js = CAM(p, 1.04, 1.16, 0, -10, 0, -50) + FOG(p) + FIRE(p, 8) + GUA_JS(p, d)
    js += FT(f"#{p}w-aR", {"rotation": -112, "svgOrigin": "0 0"}, {"rotation": -138, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .5)}, 0)
    js += BLINK(f"{p}w", [.9, 2.8], 0, -2) + IDLE(f"{p}w", d, 2.0, 2.4)
    js += FT(f"#{p}a-pos", {"y": 1700, "scale": 1.35}, {"y": 1500, "scale": 1.0, "duration": d, "ease": "none"}, 0) + STEP(f"{p}a", 0, d, .7, 18, ("aL",), 6)
    js += TO(f"#{p}-title", {"opacity": 0, "duration": .4}, d - .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · los abuelos del Eje Cafetero
def s03():
    p = "s03"; d = DUR[p]
    s = BG_MONTE(p, (200, 500, 95), 980, 11, nbats=1, palms=[(880, 1090, 1.1), (980, 1080, .8)])
    s += fog(p, [1100, 1300], .18) + house(p, 760, 1470, .8, lit=True) + f'<rect x="-10" y="1480" width="1100" height="500" fill="#0a121a" opacity=".0"/>'
    s += f'<rect x="466" y="1540" width="12" height="260" fill="#3a2a1c"/>' + lantern(f"{p}l", p, 472, 1530, 1.7)
    s += person(f"{p}a", p, 300, 1810, 1.5, "man", "front", "calm", True, shirt="#e8e2d0", poncho=("#5a3a2a", "#c8a24a"), old=True, tint="night")
    s += person(f"{p}b", p, 640, 1810, 1.5, "woman", "front", "calm", False, old=True, hairstyle="bun", skirt="#5a4a8a", scarf="#c9a24a", apron="#efe6d2", tint="night")
    s += fireflies(p, 10, 6, 1250, 1750)
    js = CAM(p, 1.0, 1.12, 0, -20, 0, -40) + FOG(p) + FIRE(p, 10) + GUA_JS(p, d)
    js += IDLE(f"{p}a", d, 2.0, 2.6) + IDLE(f"{p}b", d, 1.4, 3.0) + BLINK(f"{p}a", [1.0, 2.6], 0, -2) + BLINK(f"{p}b", [1.7], 0, -2)
    js += FT(f"#{p}a-aR", {"rotation": -28, "svgOrigin": "0 0"}, {"rotation": -52, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .8)}, 0)
    js += FT(f"#{p}l-lamp", {"opacity": .85}, {"opacity": 1, "duration": .24, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .24)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 4 · «LA PATASOLA»
def s04():
    p = "s04"; d = DUR[p]
    s = BG_MONTE(p, (540, 1040, 178), 1260, 23, nbats=3, palms=[(110, 1330, 1.25), (970, 1330, 1.25)])
    s += f'<ellipse cx="540" cy="1040" rx="520" ry="520" fill="url(#{p}-aura)" opacity=".55"/>' + fog(p, [1320, 1520], .2)
    s += f'<path d="M-40 1580 Q300 1520 540 1540 Q800 1520 1120 1580 L1120 1960 L-40 1960Z" fill="#05080f"/>'
    s += patasola(f"{p}m", p, 540, 1560, 1.7, 1, "sil") + GUA(p, (30, 100, 985, 1050), 7) + fireflies(p, 6, 8, 1300, 1800)
    html = f'<div id="{p}-title"><span class="a">LA PATASOLA</span><span class="s">Eje Cafetero · Antioquia</span></div>'
    css = TITLE_CSS(f"#{p}-title", 300, 150) + f' #{p}-title .s {{ font-size:40px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:14px; color:#c8d4ea; }}'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + FOG(p) + FIRE(p, 6) + GUA_JS(p, d)
    js += GLOW(f"{p}m", d) + SWAY(f"#{p}m-hair", 4, d, "0 -300") + SWAY(f"#{p}m-aR", 3, d, "0 0")
    js += FT(f"#{p}-title", {"opacity": 0, "y": 22}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .15) + TO(f"#{p}-title", {"opacity": 0, "duration": .45}, d - .8)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · «fue una mujer…»
def s05():
    p = "s05"; d = DUR[p]
    s = BG_MONTE(p, (200, 540, 95), 1000, 31, nbats=1, palms=[(900, 1110, 1.0)])
    s += fog(p, [1100, 1320], .16) + house(p, 540, 1530, 1.15, lit=True, balcony=False)
    s += patasola_bella(f"{p}w", p, 540, 1840, 1.85, 1, "night", state="sad") + fireflies(p, 8, 5, 1300, 1800)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -60) + FOG(p) + FIRE(p, 8) + GUA_JS(p, d)
    js += IDLE(f"{p}w", d, 1.6, 3.0) + BLINK(f"{p}w", [1.0, 2.2], 0, -2) + SWAY(f"#{p}w-hairb", 1.4, d, "0 -268")
    return wrap(p, s, js)

# ---------------------------------------------------------------- 6 · su esposo la sorprendió con otro hombre
def s06():
    p = "s06"; d = DUR[p]
    s = BG_MONTE(p, (200, 540, 95), 1000, 41, nbats=1)
    s += fog(p, [1100, 1320], .16) + house(p, 560, 1450, 1.0, lit=True, balcony=False)
    s += f'<defs><linearGradient id="{p}-lc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd27a" stop-opacity=".55"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></linearGradient></defs><path d="M526 1450 L594 1450 L960 1960 L160 1960Z" fill="url(#{p}-lc)"/>'
    s += person(f"{p}x", p, 230, 1700, 1.15, "man", "back", "scared", True, shirt="#d8c8a8", tint="night")
    s += patasola_bella(f"{p}w", p, 380, 1790, 1.45, 1, "night", state="scared")
    s += person(f"{p}h", p, 790, 1810, 1.7, "man", "side", "angry", True, shirt="#2a2a30", pants="#1a1a22", mustache=True, flip=-1, tint="sil")
    s += fireflies(p, 6, 3, 1300, 1800)
    js = CAM(p, 1.0, 1.1, 0, -20, 0, -30) + FOG(p) + FIRE(p, 6) + GUA_JS(p, d)
    js += WALK(f"{p}x", 300, -140, .1, 1.8, .38, 38, ("aL", "aR"), 10) + IDLE(f"{p}w", d, 1.2, 1.6)
    js += FT(f"#{p}h-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -50, "duration": .5, "ease": "power2.out"}, .4) + SWAY(f"#{p}h-body", .8, d, "0 0")
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · «Furioso, le cortó una pierna»
def s07():
    p = "s07"; d = DUR[p]
    s = BG_MONTE(p, (540, 900, 200), 1230, 53, nbats=2, star_n=40)
    s += f'<circle cx="540" cy="900" r="206" fill="#d63a2a" opacity=".42"/><rect width="1080" height="1920" fill="#7a0e18" opacity=".22"/>' + fog(p, [1260, 1480], .2)
    s += f'<path d="M-40 1640 Q300 1590 540 1610 Q800 1590 1120 1640 L1120 1960 L-40 1960Z" fill="#05080f"/>'
    s += person(f"{p}h", p, 520, 1700, 2.1, "man", "front", "angry", True, shirt="#2a2a30", pants="#1a1a22", mustache=True, tint="sil", hold=MACHETE_HOLD(f"{p}h"))
    s += f'<path id="{p}-slash" d="M250 700 Q560 1050 880 1390" stroke="#ffffff" stroke-width="22" fill="none" stroke-linecap="round" stroke-dasharray="1300" stroke-dashoffset="1300" opacity="0"/>'
    html = f'<div id="{p}-flash"></div>'
    css = f'#{p}-flash {{ position:absolute; inset:0; background:#fff; opacity:0; }}'
    tc = lw(p, 3, 2)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + FOG(p) + GUA_JS(p, d)
    js += FT(f"#{p}h-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -168, "duration": max(.3, tc - .15), "ease": "power2.inOut"}, 0) + FT(f"#{p}h-mc", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -168, "duration": max(.3, tc - .15), "ease": "power2.inOut"}, 0)
    js += TO(f"#{p}h-aR", {"rotation": 24, "duration": .14, "ease": "power4.in"}, tc - .05) + TO(f"#{p}h-mc", {"rotation": 24, "duration": .14, "ease": "power4.in"}, tc - .05)
    js += FT(f"#{p}-slash", {"opacity": 1, "strokeDashoffset": 1300}, {"strokeDashoffset": 0, "duration": .16, "ease": "power3.out"}, tc) + TO(f"#{p}-slash", {"opacity": 0, "duration": .25}, tc + .18)
    js += FT(f"#{p}-flash", {"opacity": 0}, {"opacity": .85, "duration": .05}, tc + .02) + TO(f"#{p}-flash", {"opacity": 0, "duration": .3}, tc + .08)
    js += FT(f"#{p}-cam", {"x": 0}, {"x": 14, "duration": .05, "yoyo": True, "repeat": 5, "ease": "none", "immediateRender": False}, tc + .05)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · la dejó morir sola, entre la maleza
def s08():
    p = "s08"; d = DUR[p]
    s = BG_MONTE(p, (240, 520, 100), 1050, 61, nbats=1, palms=[(900, 1150, 1.0)])
    s += fog(p, [1150, 1400], .22)
    s += person(f"{p}h", p, 860, 1250, .62, "man", "back", "calm", True, shirt="#2a2a30", pants="#1a1a22", tint="sil")
    s += f'<g transform="rotate(84 330 1700)">' + patasola_bella(f"{p}w", p, 330, 1700, 1.35, 1, "night", state="sad") + '</g>'
    s += reeds(p, 1920, 44, 63, "#03060c", (240, 560)) + fireflies(p, 6, 8, 1300, 1800)
    js = CAM(p, 1.12, 1.0, 0, 0, -30, 0) + FOG(p) + GUA_JS(p, d) + REEDS(p, 2.2)
    js += WALK(f"{p}h", 780, 980, 0, d, .9, 14, ("aL", "aR"), 4) + FT(f"#{p}w-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -26, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    return wrap(p, s, js)


# ---------------------------------------------------------------- utilidades de la 2.ª tanda
def FOREST(p, seed, y=1560, col="#0b2a28", rim="#1f5a48", cls="gub", step=76):
    """bosque de guaduas (capa de fondo): tallos finos y juntos"""
    xs = [20 + step * k + (k * 37) % 29 for k in range(int(1100 / step) + 1)]
    return guadual(p, xs, y, seed, 640, 1180, col, rim, cls=cls, w=(9, 17))
def FOREST_JS(p, d, cls="gub", deg=1.0): return SWAY(f".{p}-{cls}", deg, d, "540 1920")

def EMBER_PAIR(p, i, x, y, s=1.0):
    return f'<g id="{i}" transform="translate({x},{y}) scale({s})">{pat_eyes(p)}</g>'

def AXE_HOLD():
    return ('<g transform="translate(-44,-212)"><g id="axe"><g transform="translate(0,118) rotate(-20)">'
            '<rect x="-5" y="-96" width="10" height="130" rx="4" fill="#6a4a2a"/><path d="M-6 -96 Q-46 -108 -52 -66 Q-30 -60 -6 -72Z" fill="#aab6c4"/></g></g></g>')
def WOOD_HOLD():
    o = '<g transform="translate(-6,-196) rotate(-8)">'
    for k, (xx, yy) in enumerate(((-30, 0), (0, -8), (30, 0), (-14, -24), (16, -26))):
        o += f'<rect x="{xx-11}" y="{yy-70}" width="22" height="150" rx="9" fill="{["#8a5a32","#6e4526","#9a6a3a"][k%3]}"/><ellipse cx="{xx}" cy="{yy-70}" rx="11" ry="5" fill="#d9b27a"/>'
    return o + '<path d="M-48 20 L48 20" stroke="#c9a46a" stroke-width="6"/></g>'

def RING_JEWEL(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><circle cx="0" cy="0" r="86" fill="none" stroke="#c9871a" stroke-width="24"/><circle cx="0" cy="0" r="86" fill="none" stroke="#ffd966" stroke-width="14"/>'
            f'<path d="M-72 -34 A86 86 0 0 1 20 -84" stroke="#fff6c0" stroke-width="5" fill="none" stroke-linecap="round"/>'
            f'<path d="M-30 -92 L0 -138 L30 -92Z" fill="#ff5a7a"/><path d="M-30 -92 L0 -78 L30 -92Z" fill="#c9304e"/><path d="M-12 -108 L-2 -126" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".8"/></g>')

# ---------------------------------------------------------------- 9 · «Pero no descansó» (surge de la maleza)
def s09():
    p = "s09"; d = DUR[p]
    s = BG_MONTE(p, (540, 760, 190), 1230, 71, nbats=0, star_n=50)
    s += f'<ellipse cx="540" cy="760" rx="520" ry="520" fill="url(#{p}-aura)" opacity=".5"/>' + fog(p, [1330, 1520], .22)
    s += patasola(f"{p}m", p, 540, 1780, 1.6, 1, "sil")
    s += NEAR(p, 73, 18, (300, 620)) + fireflies(p, 6, 9, 1300, 1800)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -40) + FOG(p) + REEDS(p, 2.0) + FIRE(p, 6) + GUA_JS(p, d)
    js += FT(f"#{p}m-pos", {"y": 2000}, {"y": 1780, "duration": 1.3, "ease": "power2.out"}, .1)
    js += GLOW(f"{p}m", d) + SWAY(f"#{p}m-hair", 3, d, "0 -300") + SWAY(f"#{p}m-aR", 4, d, "0 0") + SWAY(f"#{p}m-aL", 4, d, "0 0")
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · vaga por el monte con una sola pierna
def s10():
    p = "s10"; d = DUR[p]
    s = BG_MONTE(p, (780, 560, 100), 1130, 81, nbats=1, star_n=60, cafe=False)
    s += fog(p, [1200, 1420], .2) + FOREST(p, 83, 1560) + f'<rect x="0" y="1560" width="1080" height="500" fill="#08121a"/>'
    s += patasola(f"{p}m", p, -150, 1780, 1.25, 1, "night")
    s += GUA(p, (30, 120, 985, 1060), 85, 900, 1400) + fireflies(p, 8, 11, 1300, 1800)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + FOG(p) + FIRE(p, 8) + GUA_JS(p, d) + FOREST_JS(p, d)
    js += HOP(f"{p}m", -150, 1240, .05, d - .05, 3, 110) + GLOW(f"{p}m", d)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 11 · «y una sed que nunca se acaba»
def s11():
    p = "s11"; d = DUR[p]
    s = BG_MONTE(p, (540, 520, 170), 1250, 91, nbats=0, star_n=60, frame=False) + fog(p, [1330, 1520], .2)
    s += f'<ellipse cx="540" cy="820" rx="470" ry="540" fill="url(#{p}-aura)" opacity=".5"/>'
    s += patasola(f"{p}m", p, 540, 1720, 3.3, 1, "night")
    s += fireflies(p, 6, 13, 1300, 1800)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -70) + FOG(p) + FIRE(p, 6)
    js += GLOW(f"{p}m", d, .7, .26) + SWAY(f"#{p}m-hair", 1.6, d, "0 -300") + FT(f"#{p}m-head", {"rotation": -2, "svgOrigin": "0 40"}, {"rotation": 2.5, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 12 · va tras los que caminan solos de noche
def s12():
    p = "s12"; d = DUR[p]
    s = BG_MONTE(p, (250, 540, 100), 1100, 101, nbats=1, palms=[(900, 1170, 1.0)])
    s += fog(p, [1160, 1340], .18) + path_road(1100, "#101c26", "#1b2c3a", 120)
    s += BUSH(150, 1340, 1.35, "#02050a", 5) + EMBER_PAIR(p, f"{p}be", 160, 1285, .85) + BUSH(70, 1380, .9, "#02050a", 9)
    s += person(f"{p}a", p, 650, 1680, 1.25, "man", "back", "calm", True, shirt="#e8e2d0", poncho=("#3a5a7a", "#e0b24a"), tint="night", hold=lantern(f"{p}a", p, 56, -88, 1.1))
    s += GUA(p, (985, 1050), 103, 900, 1300) + fireflies(p, 8, 15, 1250, 1750)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + FOG(p) + FIRE(p, 8) + GUA_JS(p, d)
    js += FT(f"#{p}be", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power2.out"}, .5) + FT(f"#{p}be", {"scale": .85, "svgOrigin": "160 1285"}, {"scale": .95, "duration": .5, "yoyo": True, "repeat": 6, "ease": "sine.inOut", "immediateRender": False}, .9)
    js += FT(f"#{p}a-pos", {"y": 1680, "scale": 1.25, "x": 650}, {"y": 1530, "scale": 1.0, "x": 610, "duration": d, "ease": "none"}, 0) + STEP(f"{p}a", 0, d, .7, 18, ("aL",), 6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · arrieros, leñadores
def s13():
    p = "s13"; d = DUR[p]
    s = BG_MONTE(p, (820, 520, 100), 1090, 111, nbats=0, palms=[(120, 1160, 1.0), (960, 1150, .8)])
    s += fog(p, [1150, 1340], .18) + path_road(1090, "#101c26", "#1b2c3a", -60)
    s += mule(f"{p}u", p, 90, 1580, .78, 1, "night")
    s += person(f"{p}a", p, 330, 1610, 1.05, "man", "side", "calm", True, shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), tint="night", hold=lantern(f"{p}a", p, 56, -88, 1.1))
    s += person(f"{p}l", p, 1120, 1680, 1.25, "man", "side", "calm", True, shirt="#c9d6b4", vest="#6a3a2a", mustache=True, flip=-1, tint="night", hold=AXE_HOLD() + WOOD_HOLD())
    s += GUA(p, (30, 100), 113, 900, 1300) + fireflies(p, 8, 17, 1250, 1750)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + FOG(p) + FIRE(p, 8) + GUA_JS(p, d)
    js += FT(f"#{p}u-pos", {"x": 90}, {"x": 260, "duration": d, "ease": "none"}, 0) + FT(f"#{p}u-body", {"y": 0}, {"y": -6, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .3)}, 0)
    js += WALK(f"{p}a", 330, 500, 0, d, .7, 20, ("aL",), 6) + STEP(f"{p}l", 0, d, .66, 18, ("aL",), 6) + FT(f"#{p}l-pos", {"x": 1110, "svgOrigin": "0 0"}, {"x": 850, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 14 · y hombres infieles
def s14():
    p = "s14"; d = DUR[p]
    s = BG_MONTE(p, (240, 520, 100), 1050, 121, nbats=1, palms=[(930, 1120, 1.0)])
    s += fog(p, [1120, 1320], .16) + house(p, 800, 1420, .8, lit=True)
    s += f'<ellipse cx="560" cy="860" rx="330" ry="330" fill="url(#{p}-lamp)" opacity=".85"/><g id="{p}-ring">{RING_JEWEL(560, 860, 1.45)}<path d="M470 800 L520 860 L498 900 L560 950" stroke="#0a0f1c" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>'
    s += sparkle(p, 640, 760, 1.4) + sparkle(p, 470, 940, 1.0)
    s += person(f"{p}a", p, 430, 1800, 1.55, "man", "front", "calm", False, shirt="#d8c8a8", mustache=True, tint="night")
    s += fireflies(p, 8, 19, 1300, 1800)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + FOG(p) + FIRE(p, 8) + GUA_JS(p, d)
    js += FT(f"#{p}-ring", {"rotation": -5, "svgOrigin": "560 860", "opacity": 0}, {"rotation": 5, "opacity": 1, "duration": d, "ease": "sine.inOut"}, 0) + SWAY(f".{p}-spk", 8, 1.3, "0 0")
    js += IDLE(f"{p}a", d, 1.6, 2.2) + BLINK(f"{p}a", [.8, 1.7], 0, -2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · «Primero se oye un silbido largo»
def s15():
    p = "s15"; d = DUR[p]
    s = BG_MONTE(p, (540, 560, 125), 1180, 131, nbats=0, star_n=70, cafe=False, frame=False)
    s += fog(p, [1200, 1400], .2) + FOREST(p, 133, 1700) + f'<rect x="0" y="1700" width="1080" height="300" fill="#08121a"/>'
    s += EMBER_PAIR(p, f"{p}be", 300, 1420, .5) + EMBER_PAIR(p, f"{p}bf", 790, 1380, .42)
    s += RINGS_SVG(p, 540, 900, 4, "#dce8ff", "ring", 5)
    for k, y0 in enumerate((780, 900, 1020)):
        s += f'<path id="{p}-wv{k}" d="M-40 {y0} q60 -70 120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0" stroke="{["#ffffff","#dce8ff","#b9cff5"][k]}" stroke-width="{9 - k}" fill="none" stroke-linecap="round" stroke-dasharray="1500" stroke-dashoffset="1500" opacity="0"/>'
    s += fireflies(p, 6, 21, 1300, 1800)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + FOG(p) + FIRE(p, 6) + FOREST_JS(p, d)
    for k in range(3):
        js += FT(f"#{p}-wv{k}", {"strokeDashoffset": 1500, "opacity": 0}, {"strokeDashoffset": 0, "opacity": .95, "duration": 1.1, "ease": "power1.inOut"}, .1 + k * .25)
        js += TO(f"#{p}-wv{k}", {"opacity": 0, "duration": .6}, 1.5 + k * .2) + FT(f"#{p}-wv{k}", {"x": 0}, {"x": 60, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "immediateRender": False}, .1 + k * .25)
    js += RINGS_JS(p, 540, 900, .2, 4, .5, 2.2, 7, .45) + FT(f"#{p}be", {"opacity": 0}, {"opacity": 1, "duration": .4}, 1.1) + FT(f"#{p}bf", {"opacity": 0}, {"opacity": 1, "duration": .4}, 1.5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · «que viene de todas partes»
def s16():
    p = "s16"; d = DUR[p]
    s = BG_MONTE(p, (540, 520, 105), 1100, 141, nbats=1, star_n=70, cafe=False)
    s += fog(p, [1160, 1360], .2) + FOREST(p, 143, 1620) + f'<rect x="0" y="1620" width="1080" height="400" fill="#08121a"/>'
    for k, (cx, cy) in enumerate(((140, 760), (940, 860), (170, 1380), (920, 1330))):
        s += RINGS_SVG(p, cx, cy, 3, "#dce8ff", f"ring{k}", 5)
    s += person(f"{p}a", p, 540, 1780, 1.55, "man", "front", "scared", True, shirt="#e8e2d0", poncho=("#3a5a7a", "#e0b24a"), tint="night", hold=lantern(f"{p}a", p, 56, -88, 1.1))
    s += fireflies(p, 6, 23, 1300, 1800)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + FOG(p) + FIRE(p, 6) + FOREST_JS(p, d)
    for k, (cx, cy) in enumerate(((140, 760), (940, 860), (170, 1380), (920, 1330))):
        js += RINGS_JS(p, cx, cy, .1 + k * .35, 3, .5, 1.6, 5, .5, f"ring{k}")
    js += FT(f"#{p}a-head", {"rotation": -9, "svgOrigin": "0 40"}, {"rotation": 9, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .8)}, 0) + BLINK(f"{p}a", [.7, 1.6], 0, -2)
    js += FT(f"#{p}a-body", {"x": -3}, {"x": 3, "duration": .12, "yoyo": True, "repeat": int(d / .12)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · «Luego aparece ella»
def s17():
    p = "s17"; d = DUR[p]
    s = BG_MONTE(p, (540, 560, 120), 1130, 151, nbats=0, star_n=70)
    s += f'<ellipse cx="540" cy="1250" rx="360" ry="520" fill="url(#{p}-aura)" opacity=".7"/>' + FOREST(p, 153, 1600) + f'<rect x="0" y="1600" width="1080" height="400" fill="#08121a"/>'
    s += path_road(1160, "#101c26", "#1b2c3a", 0)
    s += f'<g id="{p}-wm">' + patasola_bella(f"{p}w", p, 540, 1560, 1.55, 1, "night") + '</g>'
    s += fog(p, [1300, 1500, 1700], .3) + GUA(p, (30, 110, 985, 1055), 155, 900, 1300) + fireflies(p, 10, 25, 1250, 1750)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + FOG(p, 220) + FIRE(p, 10) + GUA_JS(p, d) + FOREST_JS(p, d)
    js += FT(f"#{p}-wm", {"opacity": 0}, {"opacity": 1, "duration": 1.1, "ease": "power1.in"}, .15) + IDLE(f"{p}w", d, 1.4, 2.4) + BLINK(f"{p}w", [1.3], 0, -2)
    js += FT(f"#{p}w-hairb", {"rotation": -1.6, "svgOrigin": "0 -268"}, {"rotation": 1.6, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · «una mujer hermosa que te sonríe» (primer plano)
def s18():
    p = "s18"; d = DUR[p]
    s = BG_MONTE(p, (540, 520, 150), 1250, 161, nbats=0, star_n=60, frame=False) + fog(p, [1340, 1540], .2)
    s += f'<ellipse cx="540" cy="860" rx="470" ry="540" fill="url(#{p}-aura)" opacity=".6"/>'
    s += patasola_bella(f"{p}w", p, 540, 1720, 3.1, 1, "night", state="calm")
    s += fireflies(p, 6, 27, 1300, 1800)
    js = CAM(p, 1.0, 1.15, 0, 0, 0, -50) + FOG(p) + FIRE(p, 6) + BLINK(f"{p}w", [.5, 1.2], 0, -2) + IDLE(f"{p}w", d, 1.2, 1.5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · «y te pide que la sigas»
def s19():
    p = "s19"; d = DUR[p]
    s = BG_MONTE(p, (240, 540, 100), 1120, 171, nbats=0, star_n=60, palms=[(900, 1190, 1.0)])
    s += fog(p, [1180, 1380], .2) + path_road(1120, "#101c26", "#1b2c3a", 60)
    s += f'<ellipse cx="540" cy="1010" rx="360" ry="470" fill="url(#{p}-aura)" opacity=".55"/>'
    s += patasola_bella(f"{p}w", p, 540, 1620, 2.1, 1, "night", state="calm")
    s += GUA(p, (30, 110, 985, 1055), 173, 900, 1300) + fireflies(p, 8, 29, 1250, 1750)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + FOG(p) + FIRE(p, 8) + GUA_JS(p, d)
    js += FT(f"#{p}w-aR", {"rotation": -112, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .45)}, 0)
    js += IDLE(f"{p}w", d, 1.6, 2.0) + BLINK(f"{p}w", [.9, 2.1], 0, -2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 20 · «Y mientras la sigues»
def s20():
    p = "s20"; d = DUR[p]
    s = BG_MONTE(p, (790, 520, 100), 1100, 181, nbats=0, star_n=60, palms=[(120, 1170, 1.0)])
    s += fog(p, [1150, 1350], .2) + path_road(1100, "#101c26", "#1b2c3a", 0)
    s += patasola_bella(f"{p}w", p, 540, 1330, .75, 1, "night", face="back")
    s += person(f"{p}a", p, 540, 1780, 1.5, "man", "back", "calm", True, shirt="#e8e2d0", poncho=("#3a5a7a", "#e0b24a"), tint="night", hold=lantern(f"{p}a", p, 56, -88, 1.1))
    s += GUA(p, (30, 110, 985, 1055), 183, 900, 1300) + fireflies(p, 8, 31, 1250, 1750)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + FOG(p) + FIRE(p, 8) + GUA_JS(p, d)
    js += FT(f"#{p}w-pos", {"y": 1330, "scale": .75}, {"y": 1230, "scale": .6, "duration": d, "ease": "none"}, 0) + STEP(f"{p}w", 0, d, .8, 14, ("aL", "aR"), 4)
    js += FT(f"#{p}a-pos", {"y": 1780, "scale": 1.5}, {"y": 1620, "scale": 1.2, "duration": d, "ease": "none"}, 0) + STEP(f"{p}a", 0, d, .7, 18, ("aL",), 6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · «el monte se va cerrando a tus espaldas»
def s21():
    p = "s21"; d = DUR[p]
    s = BG_MONTE(p, (540, 520, 100), 1100, 191, nbats=0, star_n=60, cafe=False, frame=False)
    s += fog(p, [1150, 1350], .2) + path_road(1100, "#101c26", "#1b2c3a", 0)
    s += patasola_bella(f"{p}w", p, 540, 1260, .55, 1, "night", face="back")
    s += person(f"{p}a", p, 540, 1700, 1.3, "man", "back", "calm", True, shirt="#e8e2d0", poncho=("#3a5a7a", "#e0b24a"), tint="night", hold=lantern(f"{p}a", p, 56, -88, 1.1))
    s += guadual(p, [-30, 40, 110, 190, 270, 340], 1960, 193, 900, 1500, cls="guaL") + guadual(p, [740, 810, 890, 970, 1050, 1120], 1960, 195, 900, 1500, cls="guaR")
    for k, (ex, ey, es) in enumerate(((190, 1120, .4), (880, 1060, .36), (330, 1480, .3))):
        s += EMBER_PAIR(p, f"{p}be{k}", ex, ey, es)
    s += fireflies(p, 6, 33, 1250, 1750)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + FOG(p) + FIRE(p, 6)
    js += PAR(p, "guaL", 0, 190) + PAR(p, "guaR", 0, -190) + SWAY(f".{p}-guaL", 1.0, d, "540 1920") + SWAY(f".{p}-guaR", 1.0, d, "540 1920")
    js += FT(f"#{p}w-pos", {"y": 1260, "scale": .55}, {"y": 1200, "scale": .48, "duration": d, "ease": "none"}, 0) + STEP(f"{p}w", 0, d, .8, 12, ("aL", "aR"), 3)
    js += FT(f"#{p}a-pos", {"y": 1700, "scale": 1.3}, {"y": 1560, "scale": 1.12, "duration": d, "ease": "none"}, 0) + STEP(f"{p}a", 0, d, .7, 18, ("aL",), 6)
    for k in range(3): js += FT(f"#{p}be{k}", {"opacity": 0}, {"opacity": 1, "duration": .4}, .9 + k * .8)
    return wrap(p, s, js)



# ---------------------------------------------------------------- utilidades de la 3.ª tanda
ICON = open(os.path.join(ROOT, "assets", "brand", "icono.svg"), encoding="utf-8").read() if os.path.exists("assets/brand/icono.svg") else ""
ICON_INNER = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", ICON, flags=re.S)
def BADGE(p, cx, cy, sc, bid=None):
    bid = bid or f"{p}-badge"
    return (f'<clipPath id="{p}-circ"><circle cx="512" cy="512" r="512"/></clipPath><g transform="translate({cx - 512*sc:.1f},{cy - 512*sc:.1f}) scale({sc})"><g id="{bid}">'
            f'<circle cx="512" cy="512" r="540" fill="#ffd9a0" opacity=".16" filter="url(#{p}-glow)"/><g clip-path="url(#{p}-circ)">{ICON_INNER}</g>'
            f'<circle cx="512" cy="512" r="508" fill="none" stroke="#f6f1de" stroke-opacity=".7" stroke-width="10"/></g></g>')

def VEIL(col="#ff8a30", op=.14): return f'<rect width="1080" height="1920" fill="{col}" opacity="{op}"/>'

def ZOOMFIG(p, fig, x, y): return f'<g transform="translate({x},{y})"><g id="{p}-sc">{fig}</g></g>'

def BG_DAWN(p, sun_xy=(300, 900, 92), horizon=1150, seed=3, palms=(), ground="#5a5a48", cloud_y=(380, 560)):
    s = defs(p, "dawn") + sky(p) + sun(p, *sun_xy) + rays(p, sun_xy[0], sun_xy[1], 7, "#fff3c9", .14, 70, 1800)
    s += clouds(p, seed, list(cloud_y), "#f8d9d0", .5)
    s += f'<g class="{p}-far">' + mountains(p, horizon - 30, [("#6f7fb0", 280, "#9aa8d0"), ("#586a9a", 190, "#8090c0")]) + '</g>'
    s += hills(p, horizon, "#4a6a58", seed + 2, 70) + terraces(p, horizon + 6, horizon + 360, "#3a6a48", "#78b068", 6, seed + 4)
    for px, py, ps in palms: s += palma_cera(p, px, py, ps, col="#2a4036", rim="#6a8a70")
    return s + f'<rect x="0" y="{horizon + 360}" width="1080" height="{1920 - horizon - 360}" fill="{ground}"/>'

AMBER = dict(pal="amber", mt=("#2a1214", "#3a1a1a"), mh=("#6a3a2a", "#8a4a2a"), hill="#2a1612", ground="#1a0e0c", terr=("#2a1a14", "#6a4a2a"))

# ---------------------------------------------------------------- 22 · «Y ella se da la vuelta»
def s22():
    p = "s22"; d = DUR[p]; ts = lw(p, 9, 3); tw = lw(p, 9, 6)
    s = BG_MONTE(p, (790, 520, 100), 1100, 201, nbats=0, star_n=60, palms=[(120, 1170, 1.0)])
    s += fog(p, [1150, 1350], .2) + path_road(1100, "#101c26", "#1b2c3a", 0)
    s += f'<g id="{p}-wb">' + patasola_bella(f"{p}w", p, 540, 1290, .85, 1, "night", face="back") + '</g>'
    s += f'<g id="{p}-wf" opacity="0">' + patasola_bella(f"{p}v", p, 540, 1290, .85, 1, "night") + '</g>'
    s += person(f"{p}a", p, 540, 1780, 1.4, "man", "back", "calm", True, shirt="#e8e2d0", poncho=("#3a5a7a", "#e0b24a"), tint="night", hold=lantern(f"{p}a", p, 56, -88, 1.1))
    s += GUA(p, (30, 110, 985, 1055), 203, 900, 1300) + fireflies(p, 8, 35, 1250, 1750)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -70) + FOG(p) + FIRE(p, 8) + GUA_JS(p, d)
    js += FT(f"#{p}a-pos", {"y": 1780, "scale": 1.4}, {"y": 1680, "scale": 1.25, "duration": ts, "ease": "power1.out"}, 0) + STEP(f"{p}a", 0, ts, .7, 18, ("aL",), 6)
    js += FT(f"#{p}-wb", {"scaleX": 1, "svgOrigin": "540 0"}, {"scaleX": .02, "duration": .16, "ease": "power1.in"}, tw) + TO(f"#{p}-wb", {"opacity": 0, "duration": .01}, tw + .16)
    js += FT(f"#{p}-wf", {"scaleX": .02, "opacity": 0, "svgOrigin": "540 0"}, {"scaleX": 1, "opacity": 1, "duration": .22, "ease": "power2.out"}, tw + .16)
    js += IDLE(f"{p}v", d, 1.4, 2.0) + FT(f"#{p}v-aR", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, tw)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 23 · «Ya no es hermosa» (transformación)
def s23():
    p = "s23"; d = DUR[p]; tc = .55
    s = BG_MONTE(p, (540, 640, 150), 1220, 211, nbats=0, star_n=60, frame=False) + fog(p, [1330, 1520], .22)
    s += f'<ellipse cx="540" cy="1000" rx="470" ry="560" fill="url(#{p}-aura)" opacity=".5"/><rect width="1080" height="1920" fill="#7a0e18" opacity="0" id="{p}-red"/>'
    s += f'<g id="{p}-wb">' + patasola_bella(f"{p}w", p, 540, 1680, 2.1, 1, "night", state="calm") + '</g>'
    s += f'<g id="{p}-wm" opacity="0">' + patasola(f"{p}m", p, 540, 1680, 2.1, 1, "night") + '</g>'
    html = f'<div id="{p}-flash"></div>'
    css = f'#{p}-flash {{ position:absolute; inset:0; background:#fff; opacity:0; }}'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + FOG(p)
    for k, (a, b) in enumerate(((.0, tc), (.3, tc + .07), (.0, tc + .15), (.2, tc + .22), (.0, tc + .3))):
        js += TO(f"#{p}-wb", {"opacity": 1 - a if k % 2 == 0 else a, "duration": .05}, b) + TO(f"#{p}-wm", {"opacity": a if k % 2 == 0 else 1 - a, "duration": .05}, b)
    js += TO(f"#{p}-wb", {"opacity": 0, "duration": .02}, tc + .38) + TO(f"#{p}-wm", {"opacity": 1, "duration": .02}, tc + .38)
    js += FT(f"#{p}-flash", {"opacity": 0}, {"opacity": .75, "duration": .06}, tc + .02) + TO(f"#{p}-flash", {"opacity": 0, "duration": .4}, tc + .1)
    js += FT(f"#{p}-red", {"opacity": 0}, {"opacity": .28, "duration": .5}, tc) + FT(f"#{p}-cam", {"x": 0}, {"x": 12, "duration": .05, "yoyo": True, "repeat": 7, "ease": "none", "immediateRender": False}, tc + .05)
    js += GLOW(f"{p}m", d, .7, .22) + SWAY(f"#{p}m-hair", 2.5, d, "0 -300")
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · colmillos (primerísimo plano)
def s24():
    p = "s24"; d = DUR[p]
    s = BG_MONTE(p, None, 1300, 221, pal="dark", frame=False, star_n=0, cafe=False) + f'<ellipse cx="540" cy="860" rx="520" ry="520" fill="#7a1a10" opacity=".28" filter="url(#{p}-glow)"/>'
    s += patasola(f"{p}m", p, 540, 2330, 6, 1, "night")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + GLOW(f"{p}m", d, .75, .2)
    js += FT(f"#{p}m-head", {"rotation": -1.4, "svgOrigin": "0 0"}, {"rotation": 1.6, "duration": .25, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .25)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · ojos de brasa (primerísimo plano)
def s25():
    p = "s25"; d = DUR[p]
    s = BG_MONTE(p, None, 1300, 231, pal="dark", frame=False, star_n=0, cafe=False)
    s += patasola(f"{p}m", p, 540, 3330, 9, 1, "night")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + GLOW(f"{p}m", d, .6, .16)
    js += FT(f"#{p}m-head", {"rotation": -1, "svgOrigin": "0 0"}, {"rotation": 1.2, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .3)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 26 · «y una sola pata» (salta hacia la cámara)
def s26():
    p = "s26"; d = DUR[p]
    s = BG_MONTE(p, (540, 560, 120), 1150, 241, nbats=0, star_n=60, cafe=False) + fog(p, [1200, 1420], .2) + path_road(1130, "#101c26", "#1b2c3a", 0)
    s += ZOOMFIG(p, patasola(f"{p}m", p, 0, 0, 1.6, 1, "night"), 540, 1900)
    s += GUA(p, (30, 110, 985, 1055), 243, 900, 1300) + fireflies(p, 8, 37, 1250, 1750)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + FOG(p) + FIRE(p, 8) + GUA_JS(p, d)
    js += FT(f"#{p}-sc", {"scale": .2, "y": -690, "svgOrigin": "0 0"}, {"scale": 1.0, "y": 0, "duration": d - .35, "ease": "power1.in"}, 0)
    js += HOP(f"{p}m", 0, 0, 0, d - .3, 4, 90) + GLOW(f"{p}m", d)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 27 · amanecer: los campesinos encuentran el rastro
def s27():
    p = "s27"; d = DUR[p]
    s = BG_DAWN(p, (300, 900, 92), 1150, 251, palms=[(900, 1230, 1.05)]) + path_road(1150, "#8a6a48", "#a8825a", 0)
    s += footprint(560, 1800, 1.5, 6) + footprint(525, 1640, 1.1, -4) + footprint(560, 1510, .82, 5) + footprint(530, 1410, .62, -3) + footprint(552, 1335, .46, 3)
    s += person(f"{p}a", p, 230, 1700, 1.25, "man", "front", "surprised", True, shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), tint="dawn")
    s += person(f"{p}b", p, 860, 1720, 1.3, "woman", "front", "scared", False, hairstyle="braid", skirt="#3a5a8a", scarf="#e0b24a", apron="#efe6d2", tint="dawn")
    s += fog(p, [1300, 1500], .12, "#fff0dc")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + CLOUDS(p, 120) + FOG(p, 100) + GUA_JS(p, d)
    js += IDLE(f"{p}a", d, 1.8, 2.4) + IDLE(f"{p}b", d, 1.4, 2.0) + BLINK(f"{p}a", [1.1], 0, -2) + BLINK(f"{p}b", [.7, 1.9], 0, -2)
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 24, "duration": .8, "ease": "power2.out"}, .5) + FT(f"#{p}b-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -26, "duration": .8, "ease": "power2.out"}, .7)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 28 · rastro de huellas «de un solo pie»
def s28():
    p = "s28"; d = DUR[p]
    s = BG_DAWN(p, (760, 760, 78), 980, 261, ground="#6a4a34", cloud_y=(300, 470)) + path_road(980, "#8a6a48", "#a8825a", 0)
    prints = [(560, 1850, 2.1, 5), (520, 1700, 1.7, -4), (562, 1570, 1.4, 6), (524, 1460, 1.15, -5), (558, 1370, .96, 4), (530, 1295, .8, -3), (552, 1235, .66, 3), (540, 1190, .55, 0)]
    for k, (x, y, sc, r) in enumerate(prints): s += f'<g id="{p}-pr{k}">' + footprint(x, y, sc, r, "#3a2a1c", "#a8825a") + '</g>'
    s += fog(p, [1100, 1250], .14, "#fff0dc")
    js = CAM(p, 1.0, 1.9, 0, 0, 0, 0, "power1.in") + CLOUDS(p, 100)
    for k in range(len(prints)): js += FT(f"#{p}-pr{k}", {"opacity": 0, "scale": 1.15, "svgOrigin": f"{prints[k][0]} {prints[k][1]}"}, {"opacity": 1, "scale": 1, "duration": .22, "ease": "power2.out"}, .15 + k * .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 29 · tarjeta «MINIHISTORIA»
def s29():
    p = "s29"; d = DUR[p]
    s = defs(p, "amber") + sky(p) + f'<rect width="1080" height="1920" fill="#000" opacity=".25"/>'
    s += f'<path d="M540 -60 L540 {820 - 150}" stroke="#2a1e14" stroke-width="7"/>' + lantern(f"{p}l", p, 540, 820, 5.4)
    s += fireflies(p, 12, 41, 900, 1700) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'
    css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FIRE(p, 12) + FT(f"#{p}l-lamp", {"opacity": .8}, {"opacity": 1, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .22)}, 0)
    js += FT(f"#{p}l-lamp", {"rotation": -3, "svgOrigin": "540 -60"}, {"rotation": 3, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "power2.out"}, .15)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .55, "ease": "back.out(1.5)"}, .25) + TO(f"#{p}-title", {"opacity": 0, "duration": .35}, d - .85)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · el arriero y su mula (tono cálido)
def s30():
    p = "s30"; d = DUR[p]
    s = BG_MONTE(p, (200, 600, 90), 1100, 271, nbats=0, star_n=30, palms=[(900, 1170, 1.0)], **AMBER) + VEIL() + fog(p, [1150, 1340], .16, "#e8c8a0")
    s += path_road(1100, "#2a1a14", "#3a261c", 0)
    s += mule(f"{p}u", p, 150, 1600, .9, 1, "amber")
    s += person(f"{p}a", p, 470, 1640, 1.2, "man", "side", "calm", True, shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), tint="amber", hold=lantern(f"{p}a", p, 56, -88, 1.1))
    s += GUA(p, (30, 100, 985, 1055), 273, 900, 1300) + fireflies(p, 8, 43, 1250, 1750)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + FOG(p) + FIRE(p, 8) + GUA_JS(p, d)
    js += FT(f"#{p}u-pos", {"x": 150}, {"x": 340, "duration": d, "ease": "none"}, 0) + FT(f"#{p}u-body", {"y": 0}, {"y": -6, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .3)}, 0)
    js += WALK(f"{p}a", 470, 660, 0, d, .7, 20, ("aL",), 6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · oye a su esposa llamándolo
def s31():
    p = "s31"; d = DUR[p]
    s = BG_MONTE(p, (820, 600, 90), 1100, 281, nbats=0, star_n=30, **AMBER) + VEIL() + fog(p, [1150, 1340], .16, "#e8c8a0")
    s += FOREST(p, 283, 1560, "#1a1210", "#4a3220") + f'<rect x="0" y="1560" width="1080" height="400" fill="#150c08"/>' + path_road(1180, "#2a1a14", "#3a261c", -60)
    s += RINGS_SVG(p, 250, 1190, 4, "#ffd9a0", "ring", 5)
    s += person(f"{p}w", p, 250, 1440, .8, "woman", "front", "calm", False, hairstyle="braid", skirt="#3a5a8a", apron="#efe6d2", scarf="#e0b24a", tint="amber")
    s += EMBER_PAIR(p, f"{p}be", 250, 1226, .3)
    s += person(f"{p}a", p, 780, 1760, 1.55, "man", "side", "surprised", True, shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), flip=-1, tint="amber", hold=lantern(f"{p}a", p, 56, -88, 1.1))
    s += fireflies(p, 6, 45, 1250, 1750)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + FOG(p) + FIRE(p, 6) + FOREST_JS(p, d)
    js += RINGS_JS(p, 250, 1190, .3, 4, .55, 2.0, 5, .55) + IDLE(f"{p}w", d, 1.2, 1.6) + FT(f"#{p}be", {"opacity": 0}, {"opacity": .55, "duration": .5}, 1.0)
    js += FT(f"#{p}a-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 8, "duration": .5, "ease": "power2.out"}, .2) + FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 24, "duration": .6, "ease": "power2.out"}, .3) + BLINK(f"{p}a", [1.4], 0, -2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 32 · «Pero ella estaba en casa» (interior, vela y fogón)
def s32():
    p = "s32"; d = DUR[p]
    s = defs(p, "amber")
    s += f'<defs><linearGradient id="{p}-wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a1710"/><stop offset="1" stop-color="#5a3320"/></linearGradient></defs>'
    s += f'<rect width="1080" height="1920" fill="url(#{p}-wall)"/><rect x="0" y="1520" width="1080" height="400" fill="#2a170f"/><path d="M0 1520 L1080 1520" stroke="#6a4028" stroke-width="8"/>'
    s += "".join(f'<path d="M{x} 0 L{x} 1520" stroke="#000" stroke-opacity=".18" stroke-width="5"/>' for x in range(90, 1080, 130))
    s += f'<g transform="translate(820,560)"><rect x="-140" y="-190" width="280" height="380" rx="8" fill="#1a0e08"/><rect x="-122" y="-172" width="244" height="344" fill="#0b1536"/><circle cx="46" cy="-90" r="34" fill="#f6f1de"/><path d="M0 -172 L0 172 M-122 0 L122 0" stroke="#3a2214" stroke-width="12"/></g>'
    s += f'<rect x="60" y="1180" width="380" height="340" fill="#4a2a1c"/><path d="M60 1180 L440 1180" stroke="#2a170f" stroke-width="14"/><rect x="110" y="1300" width="280" height="220" rx="120" fill="#120905"/>'
    s += f'<g id="{p}-fire"><ellipse cx="250" cy="1420" rx="170" ry="120" fill="url(#{p}-lamp)"/><path d="M200 1500 Q190 1420 230 1380 Q232 1430 262 1400 Q300 1440 292 1500Z" fill="#ff7a1a"/><path d="M226 1500 Q222 1450 250 1430 Q272 1460 268 1500Z" fill="#ffd27a"/></g>'
    s += f'<g transform="translate(250,1130)"><path d="M-64 0 L64 0 L56 -70 L-56 -70Z" fill="#2a2a30"/><ellipse cx="0" cy="-70" rx="56" ry="12" fill="#1a1a20"/></g>'
    s += f'<rect x="560" y="1400" width="420" height="26" fill="#6a4028"/><rect x="590" y="1426" width="22" height="110" fill="#5a3320"/><rect x="930" y="1426" width="22" height="110" fill="#5a3320"/>'
    s += f'<g id="{p}-candle"><circle cx="760" cy="1300" r="230" fill="url(#{p}-lamp)"/><rect x="748" y="1330" width="24" height="70" fill="#f2e6c9"/><ellipse cx="760" cy="1316" rx="9" ry="19" fill="#ffd27a"/><ellipse cx="760" cy="1322" rx="4.5" ry="10" fill="#fff6c0"/></g>'
    s += person(f"{p}w", p, 470, 1800, 1.75, "woman", "front", "calm", False, hairstyle="braid", skirt="#3a5a8a", apron="#efe6d2", scarf="#e0b24a", tint="amber")
    s += fireflies(p, 10, 47, 1000, 1500, "ff")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + FIRE(p, 10) + IDLE(f"{p}w", d, 1.4, 2.4) + BLINK(f"{p}w", [1.0, 2.4], 0, -2)
    js += FT(f"#{p}w-aR", {"rotation": -10, "svgOrigin": "0 0"}, {"rotation": -52, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .7)}, 0)
    js += FT(f"#{p}-candle", {"opacity": .82}, {"opacity": 1, "duration": .17, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .17)}, 0) + FT(f"#{p}-fire", {"opacity": .8}, {"opacity": 1, "duration": .21, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .21)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 33 · «No contestó» (mano en la boca)
def s33():
    p = "s33"; d = DUR[p]
    hand = ('<path d="M46 -204 L92 -152" stroke="#7a3a2a" stroke-width="32" stroke-linecap="round" fill="none"/><path d="M92 -152 L30 -228" stroke="#c98f6a" stroke-width="26" stroke-linecap="round" fill="none"/>'
            '<g transform="translate(6,-238)"><ellipse cx="0" cy="0" rx="46" ry="22" fill="#c98f6a"/><path d="M-32 -12 l-3 -12 M-12 -17 l-1 -13 M10 -17 l2 -13 M30 -11 l5 -12" stroke="#c98f6a" stroke-width="15" stroke-linecap="round" fill="none"/>'
            '<path d="M-36 6 Q0 18 40 4" stroke="#000" stroke-opacity=".16" stroke-width="4" fill="none"/></g>')
    s = BG_MONTE(p, (540, 520, 130), 1250, 291, nbats=0, star_n=60, frame=False, **AMBER) + VEIL() + fog(p, [1340, 1540], .2, "#e8c8a0")
    s += person(f"{p}a", p, 540, 1780, 3.3, "man", "front", "scared", True, shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), tint="amber", ext=hand)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -50) + FOG(p) + BLINK(f"{p}a", [.5, 1.1], 0, -2) + SET(f"#{p}a-aR", {"opacity": 0}, 0)
    js += FT(f"#{p}a-body", {"x": -3}, {"x": 3, "duration": .1, "yoyo": True, "repeat": int(d / .1)}, 0)
    return wrap(p, s, js)



# ---------------------------------------------------------------- 34 · «Corrió con esa voz pegada a su espalda»
def s34():
    p = "s34"; d = DUR[p]
    s = BG_MONTE(p, (820, 600, 90), 1100, 301, nbats=0, star_n=30, **AMBER) + VEIL(.12) + fog(p, [1150, 1340], .16, "#e8c8a0")
    s += FOREST(p, 303, 1560, "#1a1210", "#4a3220") + f'<rect x="0" y="1560" width="1080" height="400" fill="#150c08"/>' + path_road(1180, "#2a1a14", "#3a261c", 0)
    ht = "".join(f'<path d="M-640 {y} C-520 {y - 70} -400 {y + 70} -280 {y} S-90 {y - 40} 0 {y + (k - 2) * 8}" stroke="#05070c" stroke-width="{18 - k * 1.5:.1f}" fill="none" stroke-linecap="round"/>' for k, y in enumerate((1500, 1545, 1590, 1635, 1680)))
    s += f'<g id="{p}-hg">{ht}</g>'
    s += person(f"{p}a", p, -100, 1700, 1.5, "man", "side", "scared", True, shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), tint="amber", hold=lantern(f"{p}a", p, 56, -88, 1.1))
    s += fireflies(p, 6, 51, 1250, 1750)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -20) + FOG(p) + FIRE(p, 6) + FOREST_JS(p, d)
    js += WALK(f"{p}a", -100, 1130, 0, d, .36, 40, ("aL", "aR"), 14) + FT(f"#{p}-hg", {"x": -200}, {"x": 1030, "duration": d, "ease": "none"}, 0)
    js += FT(f"#{p}-hg", {"rotation": -1.6, "svgOrigin": "0 1600"}, {"rotation": 1.6, "duration": .28, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .28)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 35 · «hasta ver las luces de la vereda»
def s35():
    p = "s35"; d = DUR[p]
    s = BG_MONTE(p, (760, 560, 90), 1000, 311, nbats=0, star_n=40, cafe=False, **{k: v for k, v in AMBER.items() if k != "terr"}) + VEIL(.10)
    s += f'<path d="M-40 1000 Q300 960 540 1010 Q820 1060 1120 1000 L1120 1500 L-40 1500Z" fill="#241410"/>'
    for hx, hy, hs in ((560, 1160, .28), (200, 1250, .38), (430, 1300, .44), (700, 1240, .36), (910, 1330, .42), (820, 1170, .26), (330, 1170, .22)):
        s += house(p, hx, hy, hs, lit=True, balcony=False, glow=True, seed=hx)
    s += church(p, 600, 1150, .3)
    for lx, ly in ((150, 1330), (520, 1380), (840, 1400), (320, 1420)):
        s += f'<rect x="{lx-3}" y="{ly}" width="6" height="70" fill="#2a1e14"/><circle cx="{lx}" cy="{ly}" r="70" fill="url(#{p}-lamp)"/><circle cx="{lx}" cy="{ly}" r="7" fill="#ffd27a"/>'
    s += fog(p, [1150, 1330], .14, "#e8c8a0")
    s += f'<path d="M-40 1920 L-40 1650 Q260 1590 560 1660 Q860 1730 1120 1790 L1120 1920Z" fill="#0c0806"/>'
    s += person(f"{p}a", p, -80, 1700, 1.2, "man", "side", "scared", True, shirt="#e8e2d0", poncho=("#7a3a2a", "#e0b24a"), tint="amber", hold=lantern(f"{p}a", p, 56, -88, 1.1))
    s += fireflies(p, 8, 53, 1200, 1700)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + FOG(p) + FIRE(p, 8)
    js += WALK(f"{p}a", -80, 980, 0, d, .4, 34, ("aL", "aR"), 12) + FT(f"#{p}a-pos", {"y": 1690}, {"y": 1760, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · amanecer junto a la ventana (+ gallina)
def s36():
    p = "s36"; d = DUR[p]
    s = BG_DAWN(p, (860, 700, 80), 900, 321, ground="#6a4a34")
    s += f'<rect x="-20" y="560" width="1120" height="1240" fill="#efe4cf"/><rect x="-20" y="1500" width="1120" height="300" fill="#2f7a8c"/><rect x="-20" y="1490" width="1120" height="14" fill="#1f5a68"/>'
    s += f'<path d="M-40 560 L1120 560 L1120 440 L-40 440Z" fill="#a8452f"/>' + "".join(f'<path d="M{k*60} 440 L{k*60-20} 560" stroke="#000" stroke-opacity=".16" stroke-width="4"/>' for k in range(0, 20))
    s += f'<rect x="-20" y="540" width="1120" height="26" fill="#6a4a30"/>'
    s += f'<g id="{p}-win"><rect x="330" y="820" width="420" height="520" fill="#4a3320"/><rect x="354" y="844" width="372" height="472" fill="#1a1612"/><rect x="354" y="844" width="372" height="472" fill="#ffd27a" opacity=".16"/><path d="M540 844 L540 1316 M354 1080 L726 1080" stroke="#4a3320" stroke-width="12"/>'
    s += f'<path d="M354 844 Q420 940 400 1080 L354 1080Z" fill="#e8e0d0" opacity=".85"/><path d="M726 844 Q660 940 680 1080 L726 1080Z" fill="#e8e0d0" opacity=".85"/>'
    s += f'<rect x="250" y="820" width="80" height="520" fill="#2f7a8c"/><rect x="750" y="820" width="80" height="520" fill="#2f7a8c"/><rect x="300" y="1340" width="480" height="30" fill="#6a4a30"/>'
    s += "".join(f'<rect x="{x}" y="1296" width="64" height="44" fill="#b5532f"/><circle cx="{x+16}" cy="1284" r="15" fill="#e0457b"/><circle cx="{x+40}" cy="1280" r="13" fill="#e0457b"/><circle cx="{x+30}" cy="1268" r="12" fill="#e86f3c"/>' for x in (360, 660)) + '</g>'
    s += f'<rect x="-20" y="1790" width="1120" height="260" fill="#7a5a40"/><rect x="-20" y="1790" width="1120" height="12" fill="#5a3f2a"/>'
    s += hen(f"{p}h", p, 210, 1880, 1.6, 1, tint="dawn") + hen(f"{p}g", p, 860, 1900, 1.3, -1, tint="dawn")
    s += fog(p, [1700, 1850], .12, "#fff0dc")
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -10) + CLOUDS(p, 100) + HEN(f"{p}h", d, 0) + HEN(f"{p}g", d, .5)
    js += FT(f"#{p}h-pos", {"x": 210}, {"x": 330, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · la huella en el barro
def s37():
    p = "s37"; d = DUR[p]
    s = defs(p, "dawn") + f'<defs><linearGradient id="{p}-mud" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6a4a34"/><stop offset="1" stop-color="#3a2618"/></linearGradient></defs>'
    s += f'<rect width="1080" height="1920" fill="#e9d9b8"/><rect x="0" y="0" width="1080" height="560" fill="#efe4cf"/><rect x="0" y="470" width="1080" height="90" fill="#2f7a8c"/><rect x="0" y="540" width="1080" height="24" fill="#6a4a30"/>'
    s += f'<rect x="0" y="560" width="1080" height="1400" fill="url(#{p}-mud)"/>'
    r = R(331)
    for k in range(16): s += f'<ellipse cx="{r.randint(40,1040)}" cy="{r.randint(640,1880)}" rx="{r.randint(40,120)}" ry="{r.randint(12,30)}" fill="#2a180e" opacity=".35"/>'
    for k in range(22): s += f'<circle cx="{r.randint(30,1050)}" cy="{r.randint(620,1900)}" r="{r.randint(5,13)}" fill="{r.choice(["#8a7a68","#5a4a3a","#a89a84"])}"/>'
    s += f'<ellipse cx="540" cy="1250" rx="300" ry="190" fill="#2a1a10" opacity=".55"/>' + footprint(540, 1260, 2.9, -6, "#1e120a", "#7a5f40")
    s += f'<path d="M420 1170 Q540 1120 660 1170" stroke="#fff" stroke-opacity=".12" stroke-width="12" fill="none"/>' + fog(p, [700, 900], .1, "#fff0dc")
    js = CAM(p, 1.0, 1.4, 0, 0, 0, -40, "power1.in") + FOG(p, 90)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 38 · «De un solo pie» (reflejo de brasas en la huella)
def s38():
    p = "s38"; d = DUR[p]
    s = defs(p, "dark") + f'<rect width="1080" height="1920" fill="#120a06"/>'
    s += f'<ellipse cx="540" cy="1050" rx="520" ry="620" fill="#2a180e" opacity=".8"/>' + footprint(540, 1090, 6.4, -6, "#1a1c24", "#7a5f40")
    s += f'<ellipse cx="540" cy="1000" rx="170" ry="300" fill="#2a3a58" opacity=".5"/><path d="M450 800 Q520 760 600 800" stroke="#9fb7d9" stroke-opacity=".35" stroke-width="10" fill="none"/>'
    s += f'<g id="{p}-re1" transform="translate(500,930) scale(1.1,-1.1)">{pat_eyes(p)}</g><g id="{p}-re2" transform="translate(590,1130) scale(.8,-.8)">{pat_eyes(p)}</g>'
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + FT(f"#{p}-re1", {"opacity": 0}, {"opacity": .9, "duration": .9, "ease": "power2.in"}, .8) + FT(f"#{p}-re2", {"opacity": 0}, {"opacity": .85, "duration": .9, "ease": "power2.in"}, 1.4)
    js += FT(f"#{p}-re1", {"opacity": .9}, {"opacity": .55, "duration": .35, "ease": "sine.inOut", "yoyo": True, "repeat": 6, "immediateRender": False}, 1.8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · desde la puerta: una figura pálida en el monte
def s39():
    p = "s39"; d = DUR[p]
    s = BG_MONTE(p, (790, 520, 100), 1100, 341, nbats=0, star_n=70, cafe=False, frame=False)
    s += fog(p, [1150, 1350], .2) + FOREST(p, 343, 1560) + f'<rect x="0" y="1560" width="1080" height="400" fill="#08121a"/>' + path_road(1180, "#101c26", "#1b2c3a", 0)
    s += RINGS_SVG(p, 540, 1130, 4, "#dce8ff", "ring", 4)
    s += f'<g id="{p}-wm">' + patasola_bella(f"{p}w", p, 540, 1380, .6, 1, "night") + '</g>'
    s += fog(p, [1500, 1650], .22) + f'<rect x="0" y="0" width="110" height="1920" fill="#0a0604"/><rect x="970" y="0" width="110" height="1920" fill="#0a0604"/><rect x="0" y="0" width="1080" height="150" fill="#0a0604"/>'
    s += f'<rect x="100" y="140" width="10" height="1780" fill="#2a1a10"/><rect x="970" y="140" width="10" height="1780" fill="#2a1a10"/>' + fireflies(p, 6, 55, 1250, 1750)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + FOG(p) + FIRE(p, 6) + FOREST_JS(p, d)
    js += FT(f"#{p}-wm", {"opacity": 0}, {"opacity": 1, "duration": 1.0, "ease": "power1.in"}, .5) + RINGS_JS(p, 540, 1130, 1.0, 4, .5, 1.8, 6, .5) + IDLE(f"{p}w", d, 1.2, 2.0)
    js += FT(f"#{p}w-aR", {"rotation": -112, "svgOrigin": "0 0"}, {"rotation": -140, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .5)}, .8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 40 · «…no contestes»: ojos en la oscuridad
def s40():
    p = "s40"; d = DUR[p]
    s = BG_MONTE(p, None, 1300, 351, pal="dark", frame=False, star_n=0, cafe=False) + f'<rect width="1080" height="1920" fill="#000" opacity=".72"/>' + fog(p, [1350, 1600], .14)
    eyes = ((180, 830, .75), (890, 770, .65), (300, 1500, .9), (770, 1560, .8), (120, 1250, .6), (950, 1170, .7), (540, 940, 1.5))
    for k, (x, y, sc) in enumerate(eyes): s += EMBER_PAIR(p, f"{p}e{k}", x, y, sc)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FOG(p)
    for k in range(len(eyes)):
        js += FT(f"#{p}e{k}", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power2.out"}, .25 + k * .36)
        js += FT(f"#{p}e{k}", {"scaleY": eyes[k][2]}, {"scaleY": eyes[k][2] * .1, "duration": .08, "yoyo": True, "repeat": 1, "ease": "none", "immediateRender": False}, 1.7 + k * .33)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · «¿Sabrías distinguir su voz…?» (esposa y Patasola, iguales)
def s41():
    p = "s41"; d = DUR[p]
    s = BG_MONTE(p, (540, 640, 120), 1130, 361, nbats=0, star_n=70, cafe=False) + fog(p, [1250, 1450], .2)
    s += FOREST(p, 363, 1640) + f'<rect x="0" y="1640" width="1080" height="400" fill="#08121a"/>'
    s += RINGS_SVG(p, 540, 1380, 4, "#dce8ff", "ring", 4)
    s += person(f"{p}a", p, 290, 1840, 1.5, "woman", "front", "calm", False, hairstyle="braid", skirt="#3a5a8a", apron="#efe6d2", scarf="#e0b24a", tint="night")
    s += patasola_bella(f"{p}w", p, 790, 1840, 1.5, 1, "night") + fireflies(p, 8, 57, 1300, 1800)
    html = f'<div id="{p}-title"><span class="a">¿SABRÍAS</span><span class="b">DISTINGUIRLA?</span></div>'
    css = TITLE_CSS(f"#{p}-title", 300, 124) + f' #{p}-title .b {{ color:#ffcf6e; }}'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + FOG(p, 200) + FIRE(p, 8) + FOREST_JS(p, d)
    js += RINGS_JS(p, 540, 1380, .4, 4, .8, 2.6, 7, .5) + IDLE(f"{p}a", d, 1.4, 2.2) + IDLE(f"{p}w", d, 1.4, 2.2) + BLINK(f"{p}a", [1.2, 2.9], 0, -2) + BLINK(f"{p}w", [1.2, 2.9], 0, -2)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 22, "scale": .95}, {"opacity": 1, "y": 0, "scale": 1, "duration": .6, "ease": "back.out(1.5)"}, .15)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 42 · tarjeta final de marca
def s42():
    p = "s42"; d = DUR[p]
    s = BG_MONTE(p, None, 1500, 371, nbats=0, star_n=80, frame=False, cafe=False) + fog(p, [1500, 1680], .2)
    s += BADGE(p, 540, 654, .36)
    html = (f'<div id="{p}-top"><span>¿LA SEGUIRÍAS?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Colombia</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 310, 120, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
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
