#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'María Lionza' (9:16, episodio 14, segundo de Venezuela, registro NO terror: ~98 s, con minihistoria; se renderiza en 4K con tools/render.sh).  Uso: python3 tools/build.py [--audio] [--force]"""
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
SCENE_DEF = [("s01",0,0),("s02",0,W(0,6)),("s03",0,W(0,12)),                  # gancho: la montaña · roca y selva · «una reina»
             ("s04",1,0),("s05",1,W(1,6)),                                  # Yaracuy · nació la hija del cacique
             ("s06",2,0),("s07",2,W(2,6)),("s08",2,W(2,9)),                 # su padre la envió · al monte Sorte · entre ríos y cascadas
             ("s09",3,0),("s10",3,W(3,6)),("s11",3,W(3,9)),                 # al asomarse al río · una anaconda gigante · la atrapó
             ("s12",4,0),("s13",4,W(4,5)),("s14",4,W(4,10)),                # desde dentro de la serpiente · le prometió a la montaña · se fundiría con ella
             ("s15",5,0),("s16",5,W(5,3)),                                  # la montaña aceptó · uno solo
             ("s17",6,0),("s18",6,W(6,9)),("s19",6,W(6,12)),("s20",6,W(6,17)),("s21",6,W(6,22)),   # con los años · María Lionza · reina de la naturaleza · guardiana de los ríos · quien se pierde
             ("s22",7,0),("s23",7,W(7,6)),                                  # montada en una danta · la mirada en su monte
             ("s24",8,0),("s25",8,W(8,4)),("s26",8,W(8,11)),("s27",8,W(8,13)),("s28",8,W(8,15)),("s29",8,W(8,20)),   # 12 de octubre · miles suben · velas · tambores · bailan · protección
             ("s30",9,0),("s31",9,W(9,9)),                                  # la veneran · una madre
             ("s32",10,0),("s33",10,W(10,3)),("s34",10,W(10,11)),           # MINIHISTORIA · el joven de Nirgua · la noche lo sorprendió
             ("s35",11,0),("s36",11,W(11,8)),("s37",11,W(11,15)),("s38",11,W(11,18)),   # junto a un río · al otro lado · ojos verdes · montada en una danta
             ("s39",12,0),("s40",12,W(12,8)),                               # echó a andar, él la siguió · hasta el amanecer
             ("s41",13,0),("s42",13,W(13,6)),("s43",13,W(13,9)),            # miró atrás · no había nadie · la hoja verde
             ("s44",14,0),("s45",14,W(14,10)),                              # sube con una vela · dar las gracias
             ("s46",15,0),                                                  # ¿qué le pedirías a la reina del monte?
             ("s47",16,0)]                                                  # cierre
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


# =========================================================== AYUDANTES · EP. 13 (La Sayona)
def man(i, p, x, y, s=1.0, face="front", state="calm", tint="night", hat=True, shirt="#d8d2c0", pants="#3b3029", **kw):
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, shirt=shirt, pants=pants, tint=tint, **kw)

def TALK(i, d, t0=0.0, per=.28):
    return FT(f"#{i}-head", {"y": 0}, {"y": -5, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / per))}, round(t0, 3))

def SWING(sel, a, b, per, d, t0=0.0, origin="0 0", ease="sine.inOut"):
    return FT(sel, {"rotation": a, "svgOrigin": origin}, {"rotation": b, "duration": per, "ease": ease, "yoyo": True, "repeat": max(1, int((d - t0) / per)), "immediateRender": False}, round(t0, 3))

def NOMBRE(p, txt, top=300, size=100, col="#ffcf6e", t=0.1, out=None):
    """etiqueta de una línea que entra a t y sale a `out`. -> (html, css, js)"""
    return (f'<div id="{p}-lab">{txt}</div>', TITLE_CSS(f"#{p}-lab", top, size, col), TIN(f"#{p}-lab", t, out))

def CLIPR(i, y0, y1, x0=-300, x1=1400): return f'<clipPath id="{i}"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/></clipPath>'

def scrim(p, y0=740, y1=1120, op=.34, col="#0c1024"):
    """Velo oscuro suave tras la franja de subtítulos (y≈830-1030) para fondos claros (contraste de las palabras aún no dichas)."""
    return (f'<defs><linearGradient id="{p}-scr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset=".5" stop-color="{col}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient></defs><rect x="0" y="{y0}" width="1080" height="{y1 - y0}" fill="url(#{p}-scr)"/>')

# ---------------- el llano (de El Silbón, ep. 6)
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

def BG_AMB(p, seed=9, moon_xy=(860, 520, 80), palms=((100, .9), (990, 1.0), (340, .5)), horizon=1250):
    return BG_LLANO(p, seed, horizon, moon_xy, "amber", palms, 60, ("#3a2414", "#0f0806"), "#2a1810", "#8a5a2a", 3, "#e8c8a0", (horizon - 40, horizon + 90), "", "#e8c8a0") + fireflies(p, 10, seed, 1300, 1800)

def LLJS(p, d, gr=1.6, y=1700):
    """movimiento de fondo de la llanura: cirros que derivan, moriches y pasto que se mecen, neblina"""
    return (FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + SWAY(f".{p}-mor", 1.3, d, "0 0", 0)
            + SWAY(f".{p}-gr", gr, d * .9, f"540 {y}") + FOG(p, 140))

def WAVES(p, cx, cy, t0, n=4, side=1, cls="wv", col="#dfe9ff", w=5, gap=.55, dur=2.0, sc=7, op=.7, ang=60, r0=40):
    """arcos de sonido (grito) que se abren desde (cx,cy) hacia la derecha (side=1) o la izquierda (side=-1). -> (svg, js). Una clase distinta por llamada"""
    return arcos_silbido(p, cx, cy, n, cls, col, w, ang, side, r0), RINGS_JS(p, cx, cy, t0, n, gap, dur, sc, op, cls)

def PLACE(i, x, y, s): return MOVE(i, x, x, 0, .01, y, y, s, s)

# ---------------- la Sayona (rig de art.py: sayona())
def SY(i, p, face="front", mode="bella", flip=1, **kw):
    """La Sayona en un envoltorio movible (MV): dibujada en (0,0) a escala 1 (≈ 440 px de alto); colócala con MOVE/PLACE"""
    return MV(i, sayona(i, p, 0, 0, 1.0, flip, None, face, mode, **kw))

def SYIDLE(i, d, deg=2.2, per=2.4, skirt=.025):
    """aire: el cabello se mece, el vuelo de la saya respira y la cabeza se ladea apenas (todo con origen local)"""
    return (FT(f"#{i}-hairb", {"rotation": -deg, "svgOrigin": "0 -430"}, {"rotation": deg, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)
            + FT(f"#{i}-skirt", {"scaleX": 1 - skirt, "svgOrigin": "0 -262"}, {"scaleX": 1 + skirt, "duration": per * .8, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * .8)))}, 0)
            + FT(f"#{i}-head", {"rotation": -1.6, "svgOrigin": "0 40"}, {"rotation": 1.6, "duration": per * 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * 1.3)))}, 0))

def FLOATBOB(i, d, amp=14, per=2.0, t0=0.0):
    """la Sayona flota: sube y baja sin pisar el MOVE (se anima el grupo interno {i}, sin transform)"""
    return FT(f"#{i}", {"y": 0}, {"y": -amp, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per / 2)))}, round(t0, 3))

def FACE_TURN(i, t0, d=.35, back=False):
    """el rostro hermoso se funde con el espectral (back=True: al revés)"""
    a, b = (0, 1) if not back else (1, 0)
    return FT(f"#{i}-fb", {"opacity": 1 - a}, {"opacity": 1 - b, "duration": d, "ease": "power2.inOut", "immediateRender": False}, round(t0, 3)) + FT(f"#{i}-fm", {"opacity": a}, {"opacity": b, "duration": d, "ease": "power2.inOut", "immediateRender": False}, round(t0, 3))

def GRITO(i, t0, d, rate=.13, lo=.35, hi=1.25, tilt=-7):
    """la boca del rostro espectral se abre y cierra; la cabeza se echa atrás"""
    return (FT(f"#{i}-mouth", {"scaleY": lo, "svgOrigin": "0 42"}, {"scaleY": hi, "duration": rate, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / rate)), "immediateRender": False}, round(t0, 3))
            + FT(f"#{i}-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": tilt, "duration": .18, "ease": "power2.out", "immediateRender": False}, round(t0, 3)))

def PUPILS(i, t0, d, per=.12):
    return FT(f"#{i}-pul, #{i}-pur", {"scale": .8, "transformOrigin": "50% 50%"}, {"scale": 1.5, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "immediateRender": False}, round(t0, 3))

def CAS(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, skirt="#b3243b", **kw):
    """Casilda antes de ser la Sayona: mujer del llano de falda roja y pelo largo"""
    return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#d9a98a", hair="#06070c", shirt="#f1e8d6", skirt=skirt, hairstyle="long", flip=flip, tint=tint, **kw)

def ESPOSO(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, hat=True, **kw):
    return person(i, p, x, y, s, "man", face, state, hat=hat, skin="#b9825a", shirt="#cdbf98", pants="#3a322c", mustache=True, flip=flip, tint=tint, **kw)

def MADRE(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    return person(i, p, x, y, s, "woman", face, state, hat=False, old=True, skin="#c8987a", hair="#e8e8e8", shirt="#d8d0bc", skirt="#5a4a6a", hairstyle="bun", flip=flip, tint=tint, **kw)

def HOMBRE(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, hat=True, **kw):
    """el hombre del hato de Apure (minihistoria): sombrero de paja, camisa clara"""
    return person(i, p, x, y, s, "man", face, state, hat=hat, skin="#b0764f", shirt="#c9b88a", pants="#3a322c", flip=flip, tint=tint, **kw)

def MUJER_HOGAR(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """la esposa del hombre de Apure"""
    return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#c8987a", hair="#1a1410", shirt="#e8dcc0", skirt="#3f6a7a", hairstyle="braid", flip=flip, tint=tint, **kw)

def FOGBANK(p, ys, op=.3, col="#dfe9ff", seed=3):
    return fog(p, list(ys), op, col, "fogb", seed)

def GREEN_MIST(p, cx, cy, r, op=.55, k=0, cls="gm"):
    """vaho verde de los celos (resplandor suave)"""
    return glowc(p, cx, cy, r, "#6fe05a", op, k, cls)

def RED_FLASH(p, t, d=.5, op=.45, col="#c8201a"):
    """destello rojo de pantalla completa (golpe)"""
    return f'<rect id="{p}-rf" width="1080" height="1920" fill="{col}" opacity="0"/>', TO(f"#{p}-rf", {"opacity": op, "duration": .06}, round(t, 3)) + TO(f"#{p}-rf", {"opacity": 0, "duration": d, "ease": "power2.out"}, round(t + .06, 3))


def LEGS(i, d, per=.5, amp=22, t0=0.0, arms=("aL", "aR"), bob=4):
    """paso en el sitio (el desplazamiento lo da un MOVE aparte): piernas y brazos alternos durante d segundos"""
    n = max(1, int((d - t0) / (per / 2)))
    js = (FT(f"#{i}-lL", {"rotation": -amp, "svgOrigin": "0 0"}, {"rotation": amp, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, round(t0, 3))
          + FT(f"#{i}-lR", {"rotation": amp, "svgOrigin": "0 0"}, {"rotation": -amp, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, round(t0, 3)))
    for a, sg in (("aL", 1), ("aR", -1)):
        if a in arms: js += FT(f"#{i}-{a}", {"rotation": sg * amp * .7, "svgOrigin": "0 0"}, {"rotation": -sg * amp * .7, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, round(t0, 3))
    return js + FT(f"#{i}-body", {"y": 0}, {"y": -bob, "duration": per / 4, "ease": "sine.inOut", "repeat": n * 2, "yoyo": True}, round(t0, 3))

def farol(p, x, y, s=1.0, k=0, cls="fa", glow=True):
    """farol de queroseno: asa, marco oscuro, cristal ámbar y llama; el brillo es `glowc` (.{p}-{cls}). Cuelga de (x,y) = la mano"""
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if glow: g += glowc(p, 0, 52, 190, "#ffb347", .7, k, cls)
    g += ('<path d="M-16 6 Q0 -22 16 6" stroke="#2a1c12" stroke-width="5" fill="none"/><rect x="-22" y="4" width="44" height="9" rx="3" fill="#2a1c12"/>'
          '<rect x="-20" y="13" width="40" height="64" rx="5" fill="#ffd27a" opacity=".92"/><path d="M-20 13 L-20 77 M20 13 L20 77 M0 13 L0 77" stroke="#2a1c12" stroke-width="3.5"/>'
          '<path d="M0 66 Q10 50 0 28 Q-10 50 0 66Z" fill="#fff2c0"/><rect x="-24" y="77" width="48" height="9" rx="3" fill="#2a1c12"/></g>')
    return g

def espinas(p, cx, cy, r, n=22, seed=3, cls="th", col="#1c3a22", rim="#5fbf6a", w=7):
    """aro de zarzas con espinas alrededor de (cx,cy) radio r (los celos). Clase .{p}-{cls}"""
    rr = R(seed); g = f'<g transform="translate({cx},{cy})"><g class="{p}-{cls}"><circle r="{r}" fill="none" stroke="{col}" stroke-width="{w}" stroke-dasharray="24 9"/>'
    for k in range(n):
        a = 2 * math.pi * k / n + rr.uniform(-.08, .08); ca, sa = math.cos(a), math.sin(a); L = rr.uniform(26, 48); b = rr.uniform(-.5, .5)
        x0, y0 = ca * r, sa * r; x1, y1 = ca * (r + L), sa * (r + L)
        g += f'<path d="M{x0 - sa * 7:.0f} {y0 + ca * 7:.0f} L{x1 + sa * b * 12:.0f} {y1 - ca * b * 12:.0f} L{x0 + sa * 7:.0f} {y0 - ca * 7:.0f}Z" fill="{col}" stroke="{rim}" stroke-width="1.6" stroke-opacity=".6"/>'
    return g + '</g></g>'


# =========================================================== AYUDANTES · EP. 14 (María Lionza, no terror)
SEL = {
    "selva":       dict(mt=[("#5f9c7c", 300, "#c8e8b8"), ("#3a7a52", 200, "#8cc880")], hill="#2f6a44", copa=("#14391f", "#6ab25a"), gnd=("#2a6a3a", "#0f2e1a"), fern=("#0f3a1e", "#5fa85a"), wisp="#fff3c9", fog="#f3f0c0"),
    "selva_noche": dict(mt=[("#0f2f2a", 300, "#2f6a5a"), ("#0a2420", 200, "#245a48")], hill="#081c18", copa=("#020c09", "#1f5a44"), gnd=("#06130d", "#020805"), fern=("#04120c", "#2a7a54"), wisp="#7ad0b0", fog="#9fd8c0"),
    "amber":       dict(mt=[("#2a1810", 300, "#8a5a2a"), ("#1f110b", 200, "#6a4018")], hill="#1a0e08", copa=("#120a06", "#6a4018"), gnd=("#2a180e", "#0a0504"), fern=("#150b07", "#8a5a2a"), wisp="#e8c8a0", fog="#e8c8a0"),
    "dawn":        dict(mt=[("#4a7a8a", 300, "#f6d9b0"), ("#2f6a5a", 200, "#c9d8a0")], hill="#24533f", copa=("#14352a", "#8ac08a"), gnd=("#27543a", "#0f2a1a"), fern=("#10331f", "#6aaa6a"), wisp="#fff0d0", fog="#f6e8d0"),
    "dusk":        dict(mt=[("#5a3a5a", 300, "#f2b08a"), ("#3a2a44", 200, "#c97a6a")], hill="#2a1c30", copa=("#1c1424", "#a86a5a"), gnd=("#3a2a3a", "#120a14"), fern=("#150e1a", "#9a5a5a"), wisp="#ffd8b0", fog="#f2c8a0"),
}
def BGS(p, pal="selva", seed=3, hz=1160, sun_xy=None, moon_xy=None, stars_n=0, rays_on=False, canopy=True, ferns=True, fogs=True, ff=0, mts=True, gnd_y=None):
    """selva en capas (cielo, sol/luna, cirros, 2 cordilleras .mt0/.mt1, colinas, copas .copas, suelo, helechos .fern, niebla .fogb). El suelo llega hasta y=1920."""
    c = SEL[pal]; s = defs(p, pal) + sky(p, pal) + (stars(p, seed, stars_n, 800) if stars_n else "")
    if sun_xy: s += sun(p, *sun_xy)
    if moon_xy: s += moon(p, *moon_xy)
    if rays_on and sun_xy: s += rays(p, sun_xy[0], sun_xy[1], 7, "#fff3c9", .14, 80, 1800)
    s += wisps(p, seed + 9, [300, 470, 640], c["wisp"], .14)
    if mts: s += mountains(p, hz - 20, c["mt"])
    s += hills(p, hz, c["hill"], seed + 2, 60)
    if canopy: s += copas(p, hz + 20, seed + 5, c["copa"][0], c["copa"][1], 14, 70, 150)
    gy = gnd_y or hz + 70
    s += (f'<defs><linearGradient id="{p}-gnd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["gnd"][0]}"/><stop offset="1" stop-color="{c["gnd"][1]}"/></linearGradient></defs>'
          f'<rect y="{gy}" width="1080" height="{1940 - gy}" fill="url(#{p}-gnd)"/>')
    if fogs: s += fog(p, [hz - 20, hz + 90], .22, c["fog"])
    if ferns: s += helechos(p, hz + 130, seed + 6, 10, c["fern"][0], c["fern"][1], hmin=90, hmax=210)
    if ff: s += fireflies(p, ff, seed, hz + 80, 1700)
    return s

def SJS(p, d, ferns=True, canopy=True, fogs=True, mts=True, par=14):
    """vida de fondo de BGS: cirros que derivan, cordilleras en parallax, copas y helechos que se mecen, niebla"""
    js = FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0)
    if mts: js += PAR(p, "mt0", -par, par, d) + PAR(p, "mt1", par, -par, d)
    if canopy: js += SWAY(f".{p}-copas", .5, d, "540 1300")
    if ferns: js += SWAY(f".{p}-fern", 2.2, d * .9, "540 1500")
    if fogs: js += FOG(p, 140)
    return js

def CASC(p, d, per=.7, cls="fall"):
    """agua que cae: las rayas de cascada() bajan un paso (64 px) por ciclo; la bruma respira"""
    return FT(f".{p}-{cls} .fs", {"y": 0}, {"y": 64, "duration": per, "ease": "none", "repeat": max(1, int(d / per) + 1)}, 0) + PULSE(f".{p}-{cls}m", d, .4, .8)

def ANAWAVE(i, d, amp=14, per=1.1, stag=.05):
    """la anaconda ondula: cada segmento sube y baja con un desfase (onda que viaja); la lengua sale a ratos"""
    return (FT(f".{i}-sg", {"y": -amp}, {"y": amp, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "stagger": stag}, 0)
            + FT(f"#{i}-tg", {"scaleX": .2, "svgOrigin": "138 8"}, {"scaleX": 1, "duration": .22, "ease": "power1.out", "yoyo": True, "repeat": max(1, int(d / .9)), "repeatDelay": .55, "immediateRender": False}, .3))

def DANTAWALK(i, x0, x1, t0, t1, per=.9, amp=17, bob=6):
    """danta caminando: traslada {i}-pos (x absoluta) y alterna las patas (pivote en la cadera); {i}-body sube y baja"""
    n = max(1, int((t1 - t0) / (per / 2)))
    js = FT(f"#{i}-pos", {"x": x0}, {"x": x1, "duration": t1 - t0, "ease": "none"}, round(t0, 3))
    for sel, a in ((f"#{i}-lf", -amp), (f"#{i}-lb2", -amp), (f"#{i}-lb", amp), (f"#{i}-lf2", amp)):
        js += FT(sel, {"rotation": a, "svgOrigin": "0 0"}, {"rotation": -a, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, round(t0, 3))
    js += FT(f"#{i}-body", {"y": 0}, {"y": -bob, "duration": per / 4, "ease": "sine.inOut", "repeat": n * 2, "yoyo": True}, round(t0, 3))
    js += FT(f"#{i}-head", {"rotation": -3, "svgOrigin": "0 0"}, {"rotation": 4, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, round(t0, 3))
    return js

def DANTAIDLE(i, d, per=2.0):
    return (FT(f"#{i}-head", {"rotation": -3, "svgOrigin": "0 0"}, {"rotation": 6, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)
            + FT(f"#{i}-tail", {"rotation": -10, "svgOrigin": "-258 -180"}, {"rotation": 12, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .8))}, 0))

def GLOWPULSE(sel, d, lo=.55, hi=1.0, per=1.6): return FT(sel, {"opacity": lo}, {"opacity": hi, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)

def LEAVES(p, n, x0, x1, y0, y1, seed=4, cls="lv", cols=("#58b65a", "#f2c14e", "#2f8a4a")):
    """hojitas sueltas (para flotar/caer): <g class="{p}-{cls}">"""
    r = R(seed); o = ""
    for k in range(n):
        o += f'<g transform="translate({r.randint(x0, x1)},{r.randint(y0, y1)})"><g class="{p}-{cls}"><path transform="rotate({r.randint(-60, 60)}) scale({r.uniform(.5, 1.1):.2f})" d="M0 0 Q8 -14 0 -30 Q-8 -14 0 0Z" fill="{cols[k % len(cols)]}"/></g></g>'
    return o

def LEAFDRIFT(p, d, dy=520, dx=90, cls="lv", per=3.2, rot=70):
    return FT(f".{p}-{cls}", {"y": -dy * .3, "x": 0, "opacity": 0, "rotation": 0}, {"y": dy, "x": dx, "opacity": 1, "rotation": rot, "duration": per, "ease": "sine.inOut", "stagger": .35, "repeat": max(1, int(d / per)), "immediateRender": False}, 0)

def VIDA(p, d): return ""


# =========================================================== AYUDANTES · EP. 14 (2.ª parte: la ceremonia del 12 de octubre)
def peregrinos(p, y, n, seed=3, s=1.0, col="#0b1a14", rim=None, cls="pl", x0=-30, x1=1110, var=.2, candles=2, up_all=False, flame="#ffd77a"):
    """fila de peregrinos (siluetas con sombrero o cabello largo y un brazo en alto con una vela). Cada uno = <g class="{p}-{cls}">; llamas .{p}-pf, resplandor .{p}-pg.
    candles = una de cada N lleva vela; up_all = todos con vela en cada mano"""
    r = R(seed); g = ""
    for k in range(n):
        x = x0 + (x1 - x0) * (k + r.uniform(.15, .85)) / n; sc_ = s * r.uniform(1 - var, 1 + var * .6); yy = y + r.randint(-20, 20)
        up = r.choice((-1, 1)); lit = up_all or (candles and k % candles == 0)
        g += f'<g class="{p}-{cls}" transform="translate({x:.0f},{yy}) scale({sc_:.2f})">'
        g += f'<ellipse cx="0" cy="4" rx="40" ry="8" fill="#000" opacity=".3"/><path d="M-22 -122 Q0 -138 22 -122 L34 0 L-34 0Z" fill="{col}"/><circle cx="0" cy="-150" r="17" fill="{col}"/>'
        if k % 3 == 0: g += f'<ellipse cx="0" cy="-162" rx="30" ry="6" fill="{col}"/><path d="M-15 -164 Q0 -190 15 -164Z" fill="{col}"/>'          # sombrero
        elif k % 3 == 1: g += f'<path d="M-17 -152 Q-30 -120 -22 -96 Q-16 -130 -8 -150Z M17 -152 Q30 -120 22 -96 Q16 -130 8 -150Z" fill="{col}"/>'          # cabello largo
        if rim: g += f'<path d="M-22 -122 Q0 -138 22 -122" stroke="{rim}" stroke-width="3" fill="none" opacity=".7"/>'
        arms = (up, -up) if up_all else (up,)
        for a in arms:
            g += f'<path d="M{a*20} -118 Q{a*46} -150 {a*52} -190" stroke="{col}" stroke-width="12" fill="none" stroke-linecap="round"/>'
        if not up_all: g += f'<path d="M{-up*20} -112 Q{-up*34} -76 {-up*28} -48" stroke="{col}" stroke-width="12" fill="none" stroke-linecap="round"/>'
        if lit:
            for a in arms:
                g += (f'<circle class="{p}-pg" cx="{a*52}" cy="-222" r="40" fill="url(#{p}-lamp)" opacity=".8"/><rect x="{a*52-5}" y="-206" width="10" height="22" rx="3" fill="#efe3c0"/>'
                      f'<path class="{p}-pf" d="M{a*52-6} -208 C{a*52-9} -222 {a*52-1} -232 {a*52} -242 C{a*52+3} -232 {a*52+10} -222 {a*52+6} -208Z" fill="{flame}"/>')
        g += '</g>'
    return g

def PEREGJS(p, d, cls="pl", deg=1.3, per=1.0, seed=7):
    """balanceo de los peregrinos y parpadeo de sus velas"""
    return (FT(f".{p}-{cls}", {"rotation": -deg, "transformOrigin": "50% 100%"}, {"rotation": deg, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "stagger": .11}, 0)
            + FT(f".{p}-pf", {"scaleY": .85, "transformOrigin": "50% 100%"}, {"scaleY": 1.15, "duration": .16, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .16)), "stagger": .05}, 0)
            + FLK(f".{p}-pg", d, .5, .9, .13, seed))

def FLAMES(i, d, per=.2, ph=0.0):
    """parpadeo de las tres lenguas de llamas_svg(): ids {i}-f1/f2/f3 (bases en x=0, -34, 36)"""
    js = ""
    for k, (idn, ox, pr) in enumerate((("f1", 0, per), ("f2", -34, per * 1.3), ("f3", 36, per * .85))):
        js += FT(f"#{i}-{idn}", {"scaleY": .86, "scaleX": 1.06, "svgOrigin": f"{ox} 0"}, {"scaleY": 1.14, "scaleX": .9, "duration": pr, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / pr)), "immediateRender": True}, round(ph + k * .05, 3))
    return js

def FGLOW(p, d, lo=.45, hi=.8, per=.14, seed=2): return FLK(f".{p}-fg", d, lo, hi, per, seed)

def MANOS_TAMBOR(p, x, y, s=1.0, cls="hd"):
    """una mano con antebrazo y manga que golpea un tambor: origen (0,0) = punto de golpe; anímala con y relativo (clase .{p}-{cls})"""
    return (f'<g transform="translate({x},{y}) scale({s})"><g class="{p}-{cls}"><defs><linearGradient id="{p}-{cls}-slv{int(x)}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9ccb0" stop-opacity="0"/><stop offset=".55" stop-color="#d9ccb0" stop-opacity=".85"/><stop offset="1" stop-color="#d9ccb0"/></linearGradient></defs><rect x="-24" y="-1500" width="48" height="1360" rx="24" fill="url(#{p}-{cls}-slv{int(x)})"/><rect x="-20" y="-160" width="40" height="130" rx="20" fill="#b9825a"/>'
            f'<ellipse cx="0" cy="0" rx="34" ry="26" fill="#b9825a"/><path d="M-20 -6 Q0 6 20 -6" stroke="#7a4e32" stroke-width="3" fill="none" opacity=".6"/><path d="M-20 -150 L-20 -30" stroke="#fff" stroke-opacity=".12" stroke-width="5"/></g></g>')
# =========================================================== ESCENAS 1–12 · la montaña que es una reina, Yaracuy, la princesa y la anaconda
def MR(p, x0=-30, by=1330, sc=.74, **kw): return montana_reina(p, x0, by, sc, **kw)
def MRJS(p, d): return GLOWPULSE(f".{p}-crown", d, .6, 1.0, 1.8) + GLOWPULSE(f".{p}-meye", d, .5, 1.0, 1.2) + FT(f".{p}-mmist", {"x": -40}, {"x": 40, "duration": d, "ease": "sine.inOut"}, 0)
def FLK_BIRDS(p, d, n=5, x0=-340, x1=1500): return FLOCK(p, 0.2, max(3.0, d * .9), n, "flock", x0, x1, 30, .22)
def PRIN(i, p, x, y, s=1.0, face="front", state="calm", tint="selva", flip=1): return princesa(i, p, x, y, s, flip, tint, face, state)

# ---------------------------------------------------------------- 1 · la montaña (gancho)
def s01():
    p = "s01"; d = DUR[p]
    s = BGS(p, "selva", 1, 1180, (210, 780, 70), rays_on=True) + MR(p) + birds(p, 5, 3, 420, .9, "#2a5a3a")
    html, css = TITLE2(p, "LA MONTAÑA", "QUE ES UNA REINA", 292, 118, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.2, 0, -40, 0, -50) + SJS(p, d) + MRJS(p, d) + FLK_BIRDS(p, d) + TIN(f"#{p}-t", .25, d - .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · roca y selva
def s02():
    p = "s02"; d = DUR[p]
    s = BGS(p, "selva", 2, 1180, (800, 420, 80), rays_on=True, ferns=True) + bejucos(p, [180, 380, 640, 880], 160, 7, (260, 560), "#12351c", "vine", "#58b65a")
    s += tronco(60, -40, 1560, 210, "#0f2a16", "#5fa85a", 5, True, mc=("#1f5a2a", "#3a8a44"), mdens=.8) + tronco(1030, -40, 1580, 240, "#0f2a16", "#5fa85a", 6, True, mc=("#1f5a2a", "#3a8a44"), mdens=.8)
    s += rocks(300, 1620, 2.4, "#16301f", "#3f7a52") + rocks(780, 1700, 1.8, "#16301f", "#3f7a52") + LEAVES(p, 10, 120, 960, 500, 1100, 4) + birds(p, 4, 6, 380, .9, "#2a5a3a")
    js = CAM(p, 1.0, 1.28, 0, 0, 0, -30) + SJS(p, d) + SWAY(f".{p}-vine", 2.4, d, "540 0") + LEAFDRIFT(p, d, 600, 80) + FLK_BIRDS(p, d, 4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 3 · una reina (el cerro se vuelve ella)
def s03():
    p = "s03"; d = DUR[p]
    s = BGS(p, "selva", 3, 1180, (540, 640, 90), rays_on=True) + MR(p)
    s += f'<g id="{p}-gh" opacity="0">' + glowc(p, 540, 1220, 520, "#ffe8a0", .55, 0, "gha") + reina(f"{p}q", p, 540, 1960, 2.8, 1, None) + '</g>'
    html, css, jn = NOMBRE(p, "UNA REINA", 292, 150, "#ffe08a", T(p, 0, 15, -.1), d - .55)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + SJS(p, d) + MRJS(p, d) + jn + FT(f"#{p}-gh", {"opacity": 0}, {"opacity": .62, "duration": 1.3, "ease": "sine.inOut"}, round(T(p, 0, 14), 3))
    js += IDLE(f"{p}q", d, 1.2, 3.0) + BLINK(f"{p}q", [T(p, 0, 15) + .6]) + PBREATH(f"{p}q", d, 3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · Yaracuy
def s04():
    p = "s04"; d = DUR[p]
    s = BGS(p, "selva", 4, 1130, (820, 660, 80), rays_on=True, ferns=False, canopy=False) + river(p, 1250, "#2a7a8a", "#7ac8b8", 540, 200, "#fff3c9", "#e8f6e0")
    s += palm_banana(120, 1480, 1.5) + palm_banana(960, 1500, 1.7) + palm_banana(820, 1330, .9) + rancho(p, 260, 1290, .55, True) + MR(p, -30, 1130, .5, crown=True)
    html, css, jn = NOMBRE(p, "YARACUY", 292, 150, "#ffe08a", T(p, 1, 5, -.2), None)
    js = CAM(p, 1.0, 1.16, 0, -20, 0, -20) + SJS(p, d, ferns=False, canopy=False) + SHIM(p) + jn + SWAY(f"#{p}-flock", 0, 1, "0 0") if False else None
    js = CAM(p, 1.0, 1.16, 0, -20, 0, -20) + SJS(p, d, ferns=False, canopy=False) + SHIM(p) + jn + MRJS(p, d)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · nació la hija del cacique
def s05():
    p = "s05"; d = DUR[p]
    s = BGS(p, "selva", 5, 1140, (820, 440, 80), rays_on=True, ferns=False) + rancho(p, 760, 1320, .7, True) + palm_banana(110, 1500, 1.5)
    s += muisca(f"{p}c", p, 360, 1660, 1.5, 1, "selva", "man", "front", "calm", ("#efe6d2", "#a8452f")) + PRIN(f"{p}n", p, 740, 1660, 1.05, "front", "calm")
    s += glowc(p, 740, 1380, 260, "#ffe8a0", .45, 0, "gl")
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -16) + SJS(p, d, ferns=False) + IDLE(f"{p}c", d, 1.2, 3.2) + IDLE(f"{p}n", d, 1.6, 2.6) + BLINK(f"{p}c", [1.2, 3.0]) + BLINK(f"{p}n", [.8, 2.4]) + PBREATH(f"{p}c", d, 3) + PBREATH(f"{p}n", d, 3, 1.0) + GLOWPULSE(f".{p}-gl", d)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 6 · su padre la envió (ella camina hacia el monte)
def s06():
    p = "s06"; d = DUR[p]
    s = BGS(p, "selva", 6, 1160, (800, 500, 80), rays_on=True, canopy=True, ferns=False) + MR(p, 170, 1160, .5) + sendero(p, 1170, 540, 540, 16, 1500, "#6a5a3a", "#8a7648", "#c8b078")
    s += muisca(f"{p}f", p, 170, 1740, 1.3, 1, "selva", "man", "side", "calm", ("#efe6d2", "#a8452f")) + MV(f"{p}g", PRIN(f"{p}g", p, 0, 0, 1.0, "back", "calm"))
    js = CAM(p, 1.0, 1.12, 0, -10, 0, -14) + SJS(p, d, ferns=False) + MOVE(f"{p}g", 600, 548, .2, d, 1790, 1330, 1.5, .55, "power1.inOut") + STEP(f"{p}g", .2, d, .7, 18, ("aL", "aR"), 5)
    js += IDLE(f"{p}f", d, 1.0, 3.0) + PBREATH(f"{p}f", d, 3) + FT(f"#{p}f-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -80, "duration": .6, "ease": "power2.out"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · al monte Sorte
def s07():
    p = "s07"; d = DUR[p]
    s = BGS(p, "selva", 7, 1190, (820, 700, 70), rays_on=True, canopy=False, ferns=False) + MR(p, -30, 1330, .74) + cascada(p, 330, 1180, 1330, 46) + cascada(p, 640, 1170, 1330, 34) + birds(p, 4, 9, 520, .8, "#2a5a3a")
    s += LEAVES(p, 6, 100, 980, 1400, 1800, 6)
    html, css, jn = NOMBRE(p, "MONTE SORTE", 292, 128, "#ffe08a", T(p, 2, 7, -.2), d - .55)
    js = CAM(p, 1.0, 1.26, 0, -90, 0, -80) + SJS(p, d, ferns=False, canopy=False) + MRJS(p, d) + CASC(p, d) + jn + FLK_BIRDS(p, d, 4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · entre ríos y cascadas
def s08():
    p = "s08"; d = DUR[p]
    s = BGS(p, "selva", 8, 1000, (540, 360, 70), canopy=False, ferns=False, mts=True) + rocks(240, 1100, 3.6, "#2a5a3a", "#7ab88a") + rocks(860, 1090, 4.0, "#2a5a3a", "#7ab88a")
    s += cascada(p, 540, 760, 1400, 210, "fall", "#e8f8f4", 110) + river(p, 1400, "#2a7a8a", "#7ac8b8", 540, 120, "#fff3c9", "#e8f6e0") + bejucos(p, [150, 950], 100, 8, (300, 520), "#12351c", "vine", "#58b65a")
    s += PRIN(f"{p}g", p, 250, 1760, .85, "side", "calm") + LEAVES(p, 6, 100, 980, 600, 1200, 8)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, 30) + SJS(p, d, ferns=False, canopy=False) + CASC(p, d, .6) + SHIM(p) + SWAY(f".{p}-vine", 2.4, d, "540 0") + IDLE(f"{p}g", d, 1.4, 2.8) + PBREATH(f"{p}g", d, 3) + LEAFDRIFT(p, d, 500, 60)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · al asomarse al río
def s09():
    p = "s09"; d = DUR[p]
    s = BGS(p, "selva", 9, 1120, (800, 460, 70), canopy=True, ferns=False) + river(p, 1400, "#1f6a74", "#6ab8aa", 420, 160, "#fff3c9", "#e8f6e0")
    s += rocks(930, 1460, 2.2, "#2a5a3a", "#7ab88a") + PRIN(f"{p}g", p, 380, 1500, 1.4, "side", "calm") + RINGS_SVG(p, 540, 1640, 3, "#e8f6e0", "ring", 4)
    js = CAM(p, 1.0, 1.18, 0, 20, 0, -30) + SJS(p, d, ferns=False) + SHIM(p) + RINGS_JS(p, 540, 1640, .4, 3, .6, 2.2, 5, .6, "ring", 2) + IDLE(f"{p}g", d, 1.4, 2.4) + PBREATH(f"{p}g", d, 3) + FT(f"#{p}g-body", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 5, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · una anaconda gigante
def s10():
    p = "s10"; d = DUR[p]
    s = BGS(p, "selva", 10, 1120, (880, 660, 70), canopy=True, ferns=False) + river(p, 1240, "#1f6a74", "#6ab8aa", 420, 140, "#fff3c9", "#e8f6e0")
    s += PRIN(f"{p}g", p, 250, 1480, 1.2, "front", "scared") + anaconda(f"{p}a", p, 980, 1440, .95, -1, "selva", ANA_EMERGE, shadow=False) + RINGS_SVG(p, 700, 1440, 3, "#e8f6e0", "ring", 4)
    html, css, jn = NOMBRE(p, "ANACONDA", 292, 150, "#ffe08a", T(p, 3, 7, -.1), d - .55)
    js = CAM(p, 1.0, 1.22, 0, -60, 0, -20) + SJS(p, d, ferns=False) + SHIM(p) + ANAWAVE(f"{p}a", d) + jn + RINGS_JS(p, 700, 1440, .2, 3, .5, 2.2, 5, .55, "ring", 2)
    js += FT(f"#{p}a-mv", {"y": 0}, {"y": 0, "duration": .01}, 0) if False else ""
    js += IDLE(f"{p}g", d, 2.4, 1.0) + BLINK(f"{p}g", [1.0]) + SHAKE(p, T(p, 3, 7, .2), 8, 4, .05)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · la atrapó
def s11():
    p = "s11"; d = DUR[p]
    bk, fr = anaconda_coils(f"{p}k", p, 540, 1470, 190, 105, 3, 32, head_pos=(300, 1300), head_rot=8, head_s=1.25)
    s = BGS(p, "selva", 11, 1120, (800, 460, 70), canopy=True, ferns=False) + river(p, 1300, "#1f6a74", "#6ab8aa", 420, 140, "#fff3c9", "#e8f6e0")
    s += bk + PRIN(f"{p}g", p, 540, 1770, 1.25, "front", "scared") + fr
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -40) + SJS(p, d, ferns=False) + SHIM(p) + FT(f".{p}k-ring", {"scaleX": 1.0, "svgOrigin": "540 1560"}, {"scaleX": .93, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .45))}, 0)
    js += SHAKE(p, .1, 10, 6, .05) + IDLE(f"{p}g", d, 2.6, .9) + FT(f"#{p}k-tg", {"scaleX": .2, "svgOrigin": "138 8"}, {"scaleX": 1, "duration": .22, "yoyo": True, "repeat": max(1, int(d / .8)), "repeatDelay": .45, "immediateRender": False}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 12 · desde dentro de la serpiente
def s12():
    p = "s12"; d = DUR[p]
    bk, fr = anaconda_coils(f"{p}k", p, 540, 1560, 330, 150, 3, 46, head_pos=(900, 1100), head_rot=8, head_s=1.7)
    s = BGS(p, "selva_noche", 12, 1120, None, moon_xy=None, canopy=True, ferns=False, stars_n=0) + VEIL("#3a6a1a", .22) + glowc(p, 540, 1380, 520, "#b8f08a", .5, 0, "gl")
    s += bk + PRIN(f"{p}g", p, 540, 1930, 2.0, "front", "scared", None) + fr + DARK(.26, "#04140a")
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -50) + SJS(p, d, ferns=False) + GLOWPULSE(f".{p}-gl", d, .45, .9, 1.4) + FT(f".{p}k-ring", {"scaleX": 1.0, "svgOrigin": "540 1700"}, {"scaleX": .95, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .6))}, 0)
    js += IDLE(f"{p}g", d, 1.6, 1.6) + BLINK(f"{p}g", [1.0, 2.4]) + PBREATH(f"{p}g", d, 4, .8)
    return wrap(p, s, js)

# =========================================================== ESCENAS 13–23 · la promesa, la fusión, «uno solo», María Lionza y la danta
def DANTALEGS(i, t0, t1, per=.9, amp=17, bob=6):
    """danta caminando SIN mover {i}-pos (la traslación la pone MOVE sobre el envoltorio MV): solo patas, lomo y cabeza"""
    n = max(1, int((t1 - t0) / (per / 2)))
    js = ""
    for sel, a in ((f"#{i}-lf", -amp), (f"#{i}-lb2", -amp), (f"#{i}-lb", amp), (f"#{i}-lf2", amp)):
        js += FT(sel, {"rotation": a, "svgOrigin": "0 0"}, {"rotation": -a, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, round(t0, 3))
    js += FT(f"#{i}-body", {"y": 0}, {"y": -bob, "duration": per / 4, "ease": "sine.inOut", "repeat": n * 2, "yoyo": True}, round(t0, 3))
    js += FT(f"#{i}-head", {"rotation": -3, "svgOrigin": "0 0"}, {"rotation": 4, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, round(t0, 3))
    return js

def POLVO(p, cx, cy, n=9, seed=5, groups=4): return "".join(polvo_oro(p, cx, cy, n, seed + k * 3, f"po{k}") for k in range(groups))
def POLVOJS(p, t0, dxs, dy, dur=1.7):
    """el polvo de oro sube hacia (cx+dx, cy+dy): un grupo por dx (para abrir el abanico), con desfase"""
    js = ""
    for k, dx in enumerate(dxs):
        js += FT(f".{p}-po{k}", {"x": 0, "y": 0, "opacity": 0, "scale": .6}, {"x": dx, "y": dy, "opacity": 1, "scale": 1.25, "duration": dur, "ease": "power1.in", "stagger": .12}, round(t0 + k * .06, 3))
        js += TO(f".{p}-po{k}", {"opacity": 0, "duration": .35, "stagger": .12}, round(t0 + dur - .15 + k * .06, 3))
    return js

def PRAYBG(p, seed, dk=.2):
    """fondo de la promesa (s13–s14): selva a la hora dorada, el cerro con corona y un velo verde oscuro (la serpiente la tiene)"""
    return BGS(p, "selva", seed, 1180, (210, 800, 60), canopy=True, ferns=False) + MR(p) + DARK(dk, "#04140a") + glowc(p, 858, 960, 520, "#ffe8a0", .6, 0, "mg")

# ---------------------------------------------------------------- 13 · le prometió a la montaña
def s13():
    p = "s13"; d = DUR[p]
    bk, fr = anaconda_coils(f"{p}k", p, 540, 1560, 250, 100, 3, 36, head_pos=(900, 1380), head_rot=-10, head_s=1.2)
    s = PRAYBG(p, 13) + bk + PRIN(f"{p}g", p, 540, 1880, 1.15, "back", "calm") + fr
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -30) + SJS(p, d, ferns=False) + MRJS(p, d) + GLOWPULSE(f".{p}-mg", d, .5, 1.0, .9)
    js += FT(f"#{p}g-aL", {"rotation": 30, "svgOrigin": "0 0"}, {"rotation": 150, "duration": .8, "ease": "power2.out"}, .08) + FT(f"#{p}g-aR", {"rotation": -30, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .8, "ease": "power2.out"}, .08)
    js += FT(f".{p}k-ring", {"scaleX": 1.0, "svgOrigin": "540 1700"}, {"scaleX": .95, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0) + PBREATH(f"{p}g", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 14 · se fundiría con ella
def s14():
    p = "s14"; d = DUR[p]
    bk, fr = anaconda_coils(f"{p}k", p, 540, 1560, 250, 100, 3, 36, head_pos=(900, 1380), head_rot=-10, head_s=1.2)
    s = PRAYBG(p, 13, .16) + glowc(p, 540, 1560, 460, "#ffd45a", .0, 0, "pg") + f'<g id="{p}-kb">{bk}</g>' + PRIN(f"{p}g", p, 540, 1880, 1.15, "back", "calm") + f'<g id="{p}-kf">{fr}</g>' + POLVO(p, 540, 1520)
    js = CAM(p, 1.14, 1.3, -10, 0, -30, -60) + SJS(p, d, ferns=False) + MRJS(p, d) + GLOWPULSE(f".{p}-mg", d, .6, 1.0, .8)
    js += ARMS(f"{p}g", 150, -150) + FT(f"#{p}-kb", {"opacity": 1}, {"opacity": 0, "duration": 1.0, "ease": "power1.in"}, .5) + FT(f"#{p}-kf", {"opacity": 1}, {"opacity": 0, "duration": 1.0, "ease": "power1.in"}, .5)
    js += FT(f".{p}-pg", {"opacity": 0}, {"opacity": .95, "duration": 1.3, "ease": "sine.inOut"}, .6) + FT(f"#{p}g-pos", {"opacity": 1}, {"opacity": .0, "duration": 1.5, "ease": "power1.inOut"}, 1.3)
    js += POLVOJS(p, .8, (200, 270, 330, 390), -570, 1.5) + PBREATH(f"{p}g", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · la montaña aceptó
def s15():
    p = "s15"; d = DUR[p]
    s = BGS(p, "selva", 15, 1180, (210, 800, 60), canopy=True, ferns=False) + MR(p) + rays(p, 858, 953, 11, "#fff3c9", .3, 150, 2300) + glowc(p, 858, 953, 760, "#fff6c8", .0, 0, "bst")
    s += river(p, 1560, "#1f6a74", "#6ab8aa", 420, 160, "#fff3c9", "#e8f6e0") + MV(f"{p}a", anaconda(f"{p}a", p, 0, 0, .9, 1, "selva", ANA_SWIM, shadow=False))
    s += f'<rect id="{p}-fl" width="1080" height="1920" fill="#fffbe0" opacity="0"/>'
    ta = T(p, 5, 2, -.05)
    js = CAM(p, 1.0, 1.22, 0, -30, 0, -40) + SJS(p, d, ferns=False) + MRJS(p, d) + SHIM(p) + ANAWAVE(f"{p}a", d, 12, .9) + MOVE(f"{p}a", 300, 1950, .2, d, 1700, 1650, .8, .65, "power1.in")
    js += FT(f".{p}-rays", {"opacity": 0, "rotation": -6, "svgOrigin": "858 953"}, {"opacity": 1, "rotation": 6, "duration": 1.3, "ease": "power2.out"}, ta) + FT(f".{p}-bst", {"opacity": 0}, {"opacity": .9, "duration": .5, "ease": "power2.out"}, ta)
    js += FT(f"#{p}-fl", {"opacity": 0}, {"opacity": .85, "duration": .1, "ease": "power2.out"}, ta) + TO(f"#{p}-fl", {"opacity": 0, "duration": .7, "ease": "power1.in"}, round(ta + .1, 3)) + SHAKE(p, ta, 12, 8, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · desde entonces, uno solo (arco del sol y fantasma de la reina sobre el cerro)
def s16():
    p = "s16"; d = DUR[p]
    s = BGS(p, "selva", 16, 1180, (150, 900, 64), canopy=True, ferns=False) + MR(p)
    s += f'<g id="{p}-gh" opacity="0">' + glowc(p, 540, 1220, 520, "#ffe8a0", .55, 0, "gha") + reina(f"{p}q", p, 540, 1960, 2.8, 1, None) + '</g>'
    s += f'<rect id="{p}-nt" width="1080" height="1920" fill="#0a1a38" opacity="0"/><rect id="{p}-wm" width="1080" height="1920" fill="#ff8a30" opacity="0"/>'
    html, css, jn = NOMBRE(p, "UNO SOLO", 292, 150, "#ffe08a", T(p, 5, 11, -.2), d - .55)
    tg = T(p, 5, 10, -.1)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + SJS(p, d, ferns=False) + MRJS(p, d) + jn
    js += FT(f"#{p}-sun", {"x": 0, "y": 0}, {"x": 390, "y": -420, "duration": d * .5, "ease": "sine.out"}, 0) + FT(f"#{p}-sun", {"x": 390, "y": -420}, {"x": 780, "y": 0, "duration": d * .5, "ease": "sine.in", "immediateRender": False}, round(d * .5, 3))
    js += FT(f"#{p}-wm", {"opacity": 0}, {"opacity": .22, "duration": d * .3, "ease": "sine.inOut"}, round(d * .55, 3)) + FT(f"#{p}-nt", {"opacity": 0}, {"opacity": .35, "duration": d * .25, "ease": "sine.inOut"}, round(d * .75, 3))
    js += FT(f"#{p}-gh", {"opacity": 0}, {"opacity": .62, "duration": 1.3, "ease": "sine.inOut"}, round(tg, 3)) + IDLE(f"{p}q", d, 1.2, 3.0) + BLINK(f"{p}q", [tg + .9]) + PBREATH(f"{p}q", d, 3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 17 · con los años (noche que gira: estrellas y luna)
def s17():
    p = "s17"; d = DUR[p]
    s = BGS(p, "selva_noche", 17, 1180, None, moon_xy=(200, 700, 54), stars_n=80, canopy=True, ferns=False) + MR(p, col="#06140f", rim="#3a8a6a") + fireflies(p, 12, 17, 1250, 1700)
    s += f'<rect id="{p}-dw" width="1080" height="1920" fill="#ffb060" opacity="0"/>'
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + SJS(p, d, ferns=False) + MRJS(p, d) + FIRE(p, 12)
    js += FT(f".{p}-star", {"rotation": 0, "svgOrigin": "540 1000"}, {"rotation": 38, "duration": d, "ease": "none"}, 0)
    js += FT(f"#{p}-moon", {"x": 0, "y": 40}, {"x": 700, "y": -70, "duration": d, "ease": "sine.inOut"}, 0) + FT(f"#{p}-dw", {"opacity": 0}, {"opacity": .2, "duration": 1.0, "ease": "sine.in"}, round(d - 1.0, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · María Lionza
def s18():
    p = "s18"; d = DUR[p]
    s = BGS(p, "selva", 18, 1100, (880, 700, 70), rays_on=True, canopy=True, ferns=True) + scrim(p, 230, 520, .3, "#0a2a14")
    s += glowc(p, 540, 1250, 560, "#ffe8a0", .6, 0, "au") + reina(f"{p}q", p, 540, 1750, 2.0, 1, None) + LEAVES(p, 10, 100, 980, 500, 1500, 18)
    html, css, jn = NOMBRE(p, "MARÍA LIONZA", 292, 124, "#ffe08a", T(p, 6, 10, -.1), d - .55)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + SJS(p, d) + jn + GLOWPULSE(f".{p}-au", d, .6, 1.0, 1.2) + LEAFDRIFT(p, d, 520, 70)
    js += IDLE(f"{p}q", d, 1.2, 2.8) + BLINK(f"{p}q", [.7, 1.6]) + PBREATH(f"{p}q", d, 3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 19 · la reina de la naturaleza (con el venado)
def s19():
    p = "s19"; d = DUR[p]
    s = BGS(p, "selva", 19, 1140, (880, 720, 70), rays_on=True, canopy=True, ferns=True) + scrim(p, 230, 560, .3, "#0a2a14") + birds(p, 5, 19, 640, .9, "#2a5a3a")
    s += glowc(p, 400, 1330, 420, "#ffe8a0", .5, 0, "au") + reina(f"{p}q", p, 400, 1660, 1.55, 1, None) + venado(f"{p}v", p, 800, 1660, .85, -1, "selva") + LEAVES(p, 8, 100, 980, 600, 1500, 19)
    html, css = TITLE2(p, "LA REINA", "DE LA NATURALEZA", 292, 100, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + SJS(p, d) + FLK_BIRDS(p, d, 5) + GLOWPULSE(f".{p}-au", d, .6, 1.0, 1.2) + TIN(f"#{p}-t", T(p, 6, 12, .1), d - .55)
    js += IDLE(f"{p}q", d, 1.0, 2.6) + BLINK(f"{p}q", [.9, 1.9]) + PBREATH(f"{p}q", d, 3) + FT(f"#{p}v-head", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 6, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.1))}, 0) + FT(f"#{p}v-tail", {"rotation": -8, "svgOrigin": "0 0"}, {"rotation": 10, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0) + LEAFDRIFT(p, d, 500, 60)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · guardiana de los ríos
def s20():
    p = "s20"; d = DUR[p]
    s = BGS(p, "selva", 20, 1000, (540, 360, 70), canopy=False, ferns=False, mts=True) + rocks(220, 1100, 3.4, "#2a5a3a", "#7ab88a") + rocks(880, 1090, 3.8, "#2a5a3a", "#7ab88a")
    s += cascada(p, 540, 760, 1400, 210, "fall", "#e8f8f4", 110) + river(p, 1400, "#2a7a8a", "#7ac8b8", 540, 120, "#fff3c9", "#e8f6e0") + bejucos(p, [150, 950], 100, 8, (300, 520), "#12351c", "vine", "#58b65a")
    s += glowc(p, 540, 1360, 480, "#ffe8a0", .5, 0, "au") + reina(f"{p}q", p, 540, 1720, 1.7, 1, None) + LEAVES(p, 6, 100, 980, 600, 1200, 20)
    js = CAM(p, 1.0, 1.18, 0, 0, 0, 30) + SJS(p, d, ferns=False, canopy=False) + CASC(p, d, .6) + SHIM(p) + SWAY(f".{p}-vine", 2.4, d, "540 0") + GLOWPULSE(f".{p}-au", d, .6, 1.0, 1.0) + LEAFDRIFT(p, d, 500, 60)
    js += FT(f"#{p}q-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 70, "duration": .8, "ease": "power2.out"}, .1) + FT(f"#{p}q-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -70, "duration": .8, "ease": "power2.out"}, .1) + IDLE(f"{p}q", d, 1.0, 2.4) + BLINK(f"{p}q", [.9]) + PBREATH(f"{p}q", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · quien se pierde en el monte (hombre con farol y luces verdes que lo guían)
def s21():
    p = "s21"; d = DUR[p]
    lights = [(690, 1450, 100), (770, 1380, 90), (840, 1320, 80), (900, 1270, 72), (950, 1230, 64)]
    s = BGS(p, "selva_noche", 21, 1150, None, moon_xy=None, stars_n=0, canopy=True, ferns=True, ff=10)
    s += tronco(60, -40, 1700, 220, "#04120c", "#2f6a4a", 7, True, mc=("#0f3a22", "#2a7a44"), mdens=.7) + tronco(1010, -40, 1640, 190, "#04120c", "#2f6a4a", 8, True, mc=("#0f3a22", "#2a7a44"), mdens=.7)
    s += "".join(glowc(p, x, y, r, ML_EYE, .75, 0, "gl") for x, y, r in lights)
    s += person(f"{p}h", p, 330, 1710, 1.4, "man", "front", "scared", True, tint="bosque", hold=farol(p, 56, -106, .75, 0, "fa", True))
    js = CAM(p, 1.0, 1.18, 0, -20, 0, -30) + SJS(p, d, ferns=True) + FIRE(p, 10) + FLK(f".{p}-fa", d, .75, 1.0, .12, 21)
    js += FT(f".{p}-gl", {"opacity": .2}, {"opacity": 1, "duration": .5, "ease": "sine.inOut", "stagger": .22, "yoyo": True, "repeat": max(1, int(d / .5))}, 0)
    js += IDLE(f"{p}h", d, 2.4, 1.2) + BLINK(f"{p}h", [.8, 1.8]) + PBREATH(f"{p}h", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · montada en una danta
def s22():
    p = "s22"; d = DUR[p]
    s = BGS(p, "selva", 22, 1130, (800, 480, 70), rays_on=True, canopy=True, ferns=False) + MR(p, 380, 1130, .45, crown=True) + sendero(p, 1170, 540, 540, 16, 1500, "#6a5a3a", "#8a7648", "#c8b078")
    s += MV(f"{p}d", danta(f"{p}d", p, 0, 0, 1.0, 1, "selva", reina_rider(f"{p}r", p, 1.0))) + LEAVES(p, 6, 100, 980, 700, 1400, 22)
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -14) + SJS(p, d, ferns=False) + MRJS(p, d)
    js += MOVE(f"{p}d", 230, 500, .1, d, 1700, 1700, 1.1, 1.1) + DANTALEGS(f"{p}d", .1, d) + DANTAIDLE(f"{p}d", d, 1.8)
    js += GLOWPULSE(f".{p}-crown", d, .6, 1.0, 1.4) + LEAFDRIFT(p, d, 450, 60)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 23 · con la mirada puesta en su monte
def s23():
    p = "s23"; d = DUR[p]
    s = BGS(p, "dusk", 23, 1200, (700, 760, 80), rays_on=True, canopy=False, ferns=False) + MR(p, -110, 1300, .6, col="#2a1c30", rim="#f2b08a") + VEIL("#ff7a3a", .1)
    s += glowc(p, 700, 1300, 360, "#ffd88a", .5, 0, "au") + danta(f"{p}d", p, 690, 1690, 1.06, -1, "dusk", reina_rider(f"{p}r", p, 1.0)) + LEAVES(p, 6, 100, 980, 700, 1400, 23, "lv", ("#f2b08a", "#e8a03a", "#c97a6a"))
    js = CAM(p, 1.0, 1.2, 0, -30, 0, -10) + SJS(p, d, ferns=False, canopy=False) + MRJS(p, d) + DANTAIDLE(f"{p}d", d, 2.0) + GLOWPULSE(f".{p}-au", d, .6, 1.0, 1.2) + GLOWPULSE(f".{p}-crown", d, .6, 1.0, 1.4) + LEAFDRIFT(p, d, 400, 50)
    return wrap(p, s, js)

# =========================================================== ESCENAS 24–34 · el 12 de octubre en el cerro Sorte, «una madre», MINIHISTORIA: el joven de Nirgua
def JOVEN(i, p, tint="amber", face="side", state="calm"):
    """el joven de Nirgua con su haz de leña a la espalda (dibujado en (0,0) a escala 1 para envolverlo con MV)"""
    return person(i, p, 0, 0, 1.0, "man", face, state, True, skin="#c98f6a", shirt="#d8d0bc", pants="#4a3a2c", tint=tint, bext=lena_bext())
def RIVAM(p, y0=1450, mw=200): return river(p, y0, "#2a1810", "#5a3a1c", 540, mw, "#ffd27a", "#e8c8a0")

# ---------------------------------------------------------------- 24 · cada 12 de octubre
def s24():
    p = "s24"; d = DUR[p]
    s = BGS(p, "dusk", 24, 1200, (260, 780, 76), rays_on=True, canopy=False, ferns=False) + MR(p, -50, 1290, .68, col="#2a1c30", rim="#f2b08a") + sendero(p, 1230, 540, 540, 14, 1700, "#4a3a46", "#5a4658", "#c89a8a")
    s += peregrinos(p, 1330, 8, 24, .55, "#1c1226", "#f2b08a", "pl", 300, 1000, candles=1) + peregrinos(p, 1530, 6, 25, .95, "#140c1c", "#f2b08a", "pl", 40, 1040, candles=2) + peregrinos(p, 1800, 4, 26, 1.5, "#0c0712", "#f2b08a", "pl", 60, 1020, candles=2)
    html, css, jn = NOMBRE(p, "12 DE OCTUBRE", 292, 118, "#ffe08a", T(p, 8, 1, -.1), d - .5)
    js = CAM(p, 1.0, 1.12, 0, -10, 0, -20) + SJS(p, d, ferns=False, canopy=False) + MRJS(p, d) + PEREGJS(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 25 · miles suben al cerro Sorte, en Chivacoa
def s25():
    p = "s25"; d = DUR[p]
    pts = [(110, 1570, 1.3), (200, 1530, 1.2), (290, 1480, 1.15), (370, 1440, 1.1), (430, 1390, 1.05), (510, 1360, 1.0), (570, 1310, .95), (630, 1280, .9), (690, 1240, .88), (740, 1200, .85), (780, 1160, .8), (800, 1120, .8),
           (160, 1630, 1.4), (330, 1540, 1.2), (470, 1440, 1.0), (600, 1360, .95), (700, 1300, .9), (240, 1590, 1.3), (540, 1400, 1.0), (660, 1215, .85)]
    s = BGS(p, "selva_noche", 25, 1180, None, moon_xy=(900, 640, 46), stars_n=50, canopy=True, ferns=False) + MR(p, col="#06140f", rim="#3a8a6a") + sendero_luces(p, pts)
    s += peregrinos(p, 1850, 5, 27, 1.7, "#020806", "#3a8a6a", "pl", 100, 980, candles=1)
    html, css, jn = NOMBRE(p, "CHIVACOA", 292, 150, "#ffe08a", T(p, 8, 10, -.2), None)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -50) + SJS(p, d, ferns=False) + MRJS(p, d) + PEREGJS(p, d) + jn
    js += FT(f".{p}-tl", {"opacity": 0}, {"opacity": 1, "duration": .25, "ease": "power1.out", "stagger": .12}, .1) + FT(f".{p}-tlg", {"opacity": 0}, {"opacity": .8, "duration": .25, "ease": "power1.out", "stagger": .12}, .1)
    js += FLK(f".{p}-tlg", d, .5, .85, .17, 25, 1.8)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · encienden velas
def s26():
    p = "s26"; d = DUR[p]
    s = BGS(p, "selva_noche", 26, 1180, None, moon_xy=None, stars_n=0, canopy=True, ferns=True) + VEIL("#ff8a30", .1) + glowc(p, 540, 1480, 640, "#ffb347", .45, 0, "gl")
    xs = [(170, 1640, 2.1), (370, 1580, 2.4), (560, 1620, 2.6), (760, 1570, 2.3), (930, 1640, 2.0)]
    s += "".join(vela(p, x, y, sc, f"{p}-v{k}") for k, (x, y, sc) in enumerate(xs))
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + SJS(p, d, ferns=True) + FLK(f".{p}-gl", d, .6, 1.0, .14, 26)
    for k in range(5):
        js += FT(f"#{p}-v{k}", {"opacity": 0, "scale": .2, "svgOrigin": "0 -64"}, {"opacity": 1, "scale": 1, "duration": .28, "ease": "back.out(2)"}, round(.12 + k * .27, 3))
        js += FT(f"#{p}-v{k}", {"scaleY": .9, "svgOrigin": "0 -64"}, {"scaleY": 1.12, "duration": .17 + k * .02, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .17)), "immediateRender": False}, round(.5 + k * .27, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 27 · tocan tambores
def s27():
    p = "s27"; d = DUR[p]
    s = BGS(p, "selva_noche", 27, 1180, None, moon_xy=None, stars_n=0, canopy=True, ferns=True) + VEIL("#ff8a30", .1) + glowc(p, 540, 1400, 640, "#ffb347", .4, 0, "gl")
    s += tambor(300, 1600, 2.4, f"{p}-tb") + tambor(790, 1650, 1.9, f"{p}-tb") + MANOS_TAMBOR(p, 255, 1326, 1.0) + MANOS_TAMBOR(p, 355, 1326, 1.0) + MANOS_TAMBOR(p, 745, 1433, .85) + MANOS_TAMBOR(p, 835, 1433, .85)
    s += RINGS_SVG(p, 300, 1326, 3, "#ffe0a0", "ring", 3)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + SJS(p, d, ferns=True) + FLK(f".{p}-gl", d, .6, 1.0, .14, 27) + RINGS_JS(p, 300, 1326, .1, 3, .3, .8, 3.2, .5, "ring", 1.6)
    js += FT(f".{p}-hd", {"y": -110}, {"y": 0, "duration": .13, "ease": "power2.in", "yoyo": True, "repeat": max(2, int(d / .13)), "stagger": .065}, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 28 · bailan junto al fuego
def s28():
    p = "s28"; d = DUR[p]
    s = BGS(p, "selva_noche", 28, 1150, None, moon_xy=None, stars_n=40, canopy=True, ferns=False) + MR(p, col="#06140f", rim="#3a8a6a") + VEIL("#ff8a30", .1)
    s += bailarines(p, 540, 1540, 9, 340, 90, 5, "#16342a", "#ffb04a", "bl", 1.45) + fogata(f"{p}f", p, 540, 1560, 1.45) + brasas(p, 14, 3, 380, 700, 1380, 1520)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + SJS(p, d, ferns=False) + MRJS(p, d) + FLAMES(f"{p}f", d) + FGLOW(p, d, .5, .9, .14, 28) + EMBERS(p, d)
    js += FT(f".{p}-bl", {"rotation": -3, "transformOrigin": "50% 100%"}, {"rotation": 3, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .45)), "stagger": .07}, 0)
    js += FT(f".{p}-bla", {"rotation": -9, "svgOrigin": "0 -140"}, {"rotation": 9, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .3)), "stagger": .05}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 29 · pidiéndole protección (velas en alto hacia el cerro)
def s29():
    p = "s29"; d = DUR[p]
    s = BGS(p, "selva_noche", 29, 1180, None, moon_xy=None, stars_n=50, canopy=True, ferns=False) + MR(p, col="#06140f", rim="#3a8a6a") + rays(p, 858, 953, 9, "#fff3c9", .12, 120, 2000) + glowc(p, 858, 960, 700, "#ffe8a0", .6, 0, "mg")
    s += peregrinos(p, 1560, 7, 29, .9, "#020806", "#3a8a6a", "pl", 30, 1050, candles=1, up_all=True) + peregrinos(p, 1830, 4, 30, 1.6, "#010503", "#3a8a6a", "pl", 90, 990, candles=1, up_all=True)
    html, css, jn = NOMBRE(p, "PROTECCIÓN", 292, 128, "#ffe08a", T(p, 8, 20, -.3), None)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -30) + SJS(p, d, ferns=False) + MRJS(p, d) + PEREGJS(p, d, deg=1.0, per=1.1) + GLOWPULSE(f".{p}-mg", d, .6, 1.0, .9) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · para quienes la veneran no es solo una leyenda
def s30():
    p = "s30"; d = DUR[p]
    s = BGS(p, "selva_noche", 30, 1180, None, moon_xy=None, stars_n=40, canopy=True, ferns=True) + MR(p, col="#06140f", rim="#3a8a6a") + VEIL("#ff8a30", .12) + glowc(p, 640, 1560, 600, "#ffb347", .5, 0, "gl")
    s += ofrenda_ml(p, 720, 1820, 1.2) + person(f"{p}h", p, 330, 1760, 1.9, "woman", "side", "calm", False, old=True, shirt="#efe6d2", skirt="#7a2a3a", tint="bosque", hold=f'<g transform="translate(50,-100)">{vela(p, 0, 0, .5)}</g>')
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -20) + SJS(p, d, ferns=True) + MRJS(p, d) + FLK(f".{p}-gl", d, .6, 1.0, .14, 30) + FLK(f".{p}-off", d, .75, 1.1, .12, 31)
    js += IDLE(f"{p}h", d, 2.0, 2.2) + BLINK(f"{p}h", [1.0, 2.6]) + PBREATH(f"{p}h", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · es una madre (la reina como una madre: fantasma sobre el cerro)
def s31():
    p = "s31"; d = DUR[p]
    s = BGS(p, "selva_noche", 31, 1180, None, moon_xy=(190, 700, 44), stars_n=60, canopy=True, ferns=False) + MR(p, col="#06140f", rim="#3a8a6a") + glowc(p, 858, 960, 600, "#ffe8a0", .5, 0, "mg")
    s += f'<g id="{p}-gh" opacity="0">' + glowc(p, 540, 1240, 560, "#ffe8a0", .55, 0, "gha") + reina(f"{p}q", p, 540, 1960, 2.8, 1, None) + '</g>'
    html, css, jn = NOMBRE(p, "UNA MADRE", 292, 150, "#ffe08a", T(p, 9, 10, -.2), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + SJS(p, d, ferns=False) + MRJS(p, d) + jn + FT(f"#{p}-gh", {"opacity": 0}, {"opacity": .66, "duration": 1.0, "ease": "sine.inOut"}, .1)
    js += ARMS(f"{p}q", 62, -62) + IDLE(f"{p}q", d, 1.0, 3.0) + BLINK(f"{p}q", [.9]) + PBREATH(f"{p}q", d, 3)
    return wrap(p, s, js, html, css)

# =============================================================== MINIHISTORIA (luz ámbar)
# ---------------------------------------------------------------- 32 · tarjeta MINIHISTORIA
def s32():
    p = "s32"; d = DUR[p]
    s = BGS(p, "amber", 32, 1180, (860, 520, 80), None, 0, False, True, False) + DARK(.18) + glowc(p, 540, 1300, 420, "#ffcf7a", .5, 1, "gl")
    s += RINGS_SVG(p, 540, 1380, 3, "#ffe0a0", "ring", 3) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + SJS(p, d, ferns=False) + RINGS_JS(p, 540, 1380, .15, 3, .3, 1.0, 5, .5, "ring", 1.8)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "power2.out"}, .08)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .35, "ease": "back.out(1.5)"}, .04) + TO(f"#{p}-title", {"opacity": 0, "duration": .2}, round(d - .22, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · un joven de Nirgua subió al cerro por leña
def s33():
    p = "s33"; d = DUR[p]
    s = BGS(p, "amber", 33, 1150, (870, 710, 70), None, 0, True, True, True) + MR(p, 380, 1160, .5, col="#1a0e08", rim="#8a5a2a", crown=True)
    s += MV(f"{p}h", JOVEN(f"{p}h", p))
    html, css, jn = NOMBRE(p, "NIRGUA", 292, 150, "#ffd27a", T(p, 10, 5, -.2), None)
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -20) + SJS(p, d) + MRJS(p, d) + jn + MOVE(f"{p}h", 140, 760, .1, d, 1760, 1610, 1.5, 1.25) + STEP(f"{p}h", .1, d, .62, 22, ("aL", "aR"), 6) + BLINK(f"{p}h", [1.2, 2.4])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 34 · la noche lo sorprendió
def s34():
    p = "s34"; d = DUR[p]
    s = BGS(p, "amber", 34, 1150, (820, 640, 74), None, 0, False, True, True) + MR(p, 380, 1160, .5, col="#1a0e08", rim="#8a5a2a", crown=True)
    s += f'<rect id="{p}-nt" width="1080" height="1920" fill="#050a14" opacity="0"/><g id="{p}-st" opacity="0">' + stars(p, 34, 50, 800) + '</g>'
    s += MV(f"{p}h", JOVEN(f"{p}h", p, "amber", "front", "scared"))
    js = CAM(p, 1.0, 1.16, 0, -20, 0, -20) + SJS(p, d) + MRJS(p, d) + MOVE(f"{p}h", 700, 680, 0, d, 1640, 1640, 1.3, 1.3) + IDLE(f"{p}h", d, 2.2, 1.4) + BLINK(f"{p}h", [.8, 1.7]) + PBREATH(f"{p}h", d, 3)
    js += FT(f"#{p}-nt", {"opacity": 0}, {"opacity": .78, "duration": 1.5, "ease": "sine.inOut"}, .1) + FT(f"#{p}-st", {"opacity": 0}, {"opacity": 1, "duration": 1.2, "ease": "sine.inOut"}, .8) + FT(f"#{p}-sun", {"y": 0}, {"y": 380, "duration": 1.6, "ease": "sine.in"}, 0)
    return wrap(p, s, js)

# =========================================================== ESCENAS 35–47 · el joven junto al río, la mujer de ojos verdes, la hoja verde, cierre
def JV(i, p, x, y, s=1.0, face="side", state="calm", flip=1, tint="amber", bext=True, hold=None):
    """el joven de Nirgua (misma ropa que JOVEN) colocado directamente (sin MV)"""
    return person(i, p, x, y, s, "man", face, state, True, skin="#c98f6a", shirt="#d8d0bc", pants="#4a3a2c", flip=flip, tint=tint, bext=lena_bext() if bext else "", hold=hold)
def VELA_MANO(p): return f'<g transform="translate(50,-100)">{vela(p, 0, 0, .5)}</g>'

# ---------------------------------------------------------------- 35 · perdido, esperó el día junto a un río
def s35():
    p = "s35"; d = DUR[p]
    s = BGS(p, "amber", 35, 1150, None, moon_xy=(830, 640, 48), stars_n=50, canopy=True, ferns=False) + RIVAM(p, 1400, 180) + brasas(p, 12, 35, 520, 760, 1420, 1580)
    s += JV(f"{p}h", p, 320, 1690, 1.3, "side", "calm") + fogata(f"{p}f", p, 660, 1710, .85)
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -20) + SJS(p, d, ferns=False) + SHIM(p) + FLAMES(f"{p}f", d) + FGLOW(p, d, .5, .9, .14, 35) + EMBERS(p, d)
    js += IDLE(f"{p}h", d, 1.4, 3.0) + BLINK(f"{p}h", [1.0, 2.4]) + PBREATH(f"{p}h", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · al otro lado vio a una mujer (lejos, sobre la danta, con un resplandor verde)
def s36():
    p = "s36"; d = DUR[p]
    s = BGS(p, "amber", 36, 1100, None, moon_xy=(260, 600, 46), stars_n=50, canopy=True, ferns=False) + RIVAM(p, 1330, 140)
    s += glowc(p, 760, 1190, 300, ML_EYE, .55, 0, "gl") + danta(f"{p}d", p, 760, 1300, .42, -1, None, reina_rider(f"{p}r", p, 1.0)) + JV(f"{p}h", p, 230, 1800, 1.6, "back", "calm")
    js = CAM(p, 1.0, 1.18, 0, 0, 0, -20) + SJS(p, d, ferns=False) + SHIM(p) + GLOWPULSE(f".{p}-gl", d, .45, .9, 1.0) + DANTAIDLE(f"{p}d", d, 2.0) + IDLE(f"{p}h", d, 1.2, 2.6) + PBREATH(f"{p}h", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · de ojos verdes
def s37():
    p = "s37"; d = DUR[p]
    s = BGS(p, "selva_noche", 37, 1180, None, moon_xy=None, stars_n=0, canopy=True, ferns=True) + DARK(.35, "#020a06") + glowc(p, 540, 730, 520, ML_EYE, .35, 0, "gl") + ojos_ml(p, f"{p}e", 540, 730, 2.0) + LEAVES(p, 8, 100, 980, 400, 1500, 37)
    html, css, jn = NOMBRE(p, "OJOS VERDES", 292, 140, "#ffe08a", T(p, 11, 16, -.15), None)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + SJS(p, d, ferns=True) + GLOWPULSE(f".{p}-gl", d, .5, .9, .9) + LEAFDRIFT(p, d, 500, 60) + jn
    js += FT(f"#{p}e", {"opacity": 0}, {"opacity": 1, "duration": .4, "ease": "sine.out"}, .05)
    for nm, cx in (("L", -62), ("R", 62)): js += FT(f"#{p}e-eyes-{nm}", {"scaleY": 1, "svgOrigin": f"{cx} -2"}, {"scaleY": .08, "duration": .08, "ease": "power1.inOut", "yoyo": True, "repeat": 1, "immediateRender": False}, .95)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · montada en una danta
def s38():
    p = "s38"; d = DUR[p]
    s = BGS(p, "amber", 38, 1180, None, moon_xy=(220, 640, 46), stars_n=50, canopy=True, ferns=False) + RIVAM(p, 1690, 180) + fireflies(p, 10, 38, 1250, 1640)
    s += glowc(p, 560, 1190, 440, ML_EYE, .45, 0, "gl") + danta(f"{p}d", p, 620, 1610, 1.0, -1, None, reina_rider(f"{p}r", p, 1.0))
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -20) + SJS(p, d, ferns=False) + SHIM(p) + FIRE(p, 10) + GLOWPULSE(f".{p}-gl", d, .45, .9, 1.0) + DANTAIDLE(f"{p}d", d, 1.8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · ella echó a andar y él la siguió
def s39():
    p = "s39"; d = DUR[p]
    s = BGS(p, "amber", 39, 1160, None, moon_xy=(850, 620, 46), stars_n=40, canopy=True, ferns=True, ff=10)
    s += tronco(60, -40, 1700, 220, "#150b07", "#8a5a2a", 9, True, mc=("#2a1a0e", "#6a4018"), mdens=.5) + tronco(1010, -40, 1640, 190, "#150b07", "#8a5a2a", 10, True, mc=("#2a1a0e", "#6a4018"), mdens=.5) + glowc(p, 780, 1430, 380, ML_EYE, .4, 0, "gl")
    s += MV(f"{p}d", danta(f"{p}d", p, 0, 0, 1.0, 1, None, reina_rider(f"{p}r", p, 1.0))) + MV(f"{p}h", JOVEN(f"{p}h", p))
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -14) + SJS(p, d, ferns=True) + FIRE(p, 10) + GLOWPULSE(f".{p}-gl", d, .4, .8, 1.0)
    js += MOVE(f"{p}d", 500, 720, 0, d, 1560, 1560, .95, .95) + DANTALEGS(f"{p}d", 0, d) + MOVE(f"{p}h", 90, 260, 0, d, 1730, 1730, 1.25, 1.25) + STEP(f"{p}h", 0, d, .62, 22, ("aL", "aR"), 6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 40 · hasta el amanecer
def s40():
    p = "s40"; d = DUR[p]
    s = BGS(p, "dawn", 40, 1180, (700, 1100, 70), rays_on=True, canopy=True, ferns=False) + MR(p, -30, 1330, .74, col="#1a3a30", rim="#f6d9b0")
    s += MV(f"{p}d", danta(f"{p}d", p, 0, 0, 1.0, 1, "dawn", reina_rider(f"{p}r", p, 1.0))) + MV(f"{p}h", JOVEN(f"{p}h", p, "dawn"))
    s += f'<rect id="{p}-nt" width="1080" height="1920" fill="#050a14" opacity=".55"/>'
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -14) + SJS(p, d, ferns=False) + MRJS(p, d)
    js += FT(f"#{p}-sun", {"y": 140}, {"y": 0, "duration": d, "ease": "power1.out"}, 0) + FT(f"#{p}-nt", {"opacity": .55}, {"opacity": 0, "duration": d * .9, "ease": "sine.out"}, 0)
    js += MOVE(f"{p}d", 480, 640, 0, d, 1560, 1560, .95, .95) + DANTALEGS(f"{p}d", 0, d) + MOVE(f"{p}h", 80, 200, 0, d, 1730, 1730, 1.25, 1.25) + STEP(f"{p}h", 0, d, .62, 22, ("aL", "aR"), 6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · al pie del monte miró atrás
def s41():
    p = "s41"; d = DUR[p]
    s = BGS(p, "dawn", 41, 1160, (760, 820, 76), rays_on=True, canopy=True, ferns=True) + MR(p, -30, 1330, .74, col="#1a3a30", rim="#f6d9b0") + sendero(p, 1230, 700, 300, 14, 1500, "#6a5a3a", "#8a7648", "#c8b078")
    s += JV(f"{p}h", p, 700, 1740, 1.5, "side", "scared", -1, "dawn")
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -20) + SJS(p, d) + MRJS(p, d) + IDLE(f"{p}h", d, 3.0, 1.0) + BLINK(f"{p}h", [.7, 1.6]) + PBREATH(f"{p}h", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · no había nadie (el camino vacío)
def s42():
    p = "s42"; d = DUR[p]
    s = BGS(p, "dawn", 42, 1160, (540, 760, 80), rays_on=True, canopy=True, ferns=True) + sendero(p, 1210, 540, 540, 16, 1600, "#6a5a3a", "#8a7648", "#c8b078") + scrim(p, 230, 540, .4, "#1a2a20") + LEAVES(p, 8, 100, 980, 500, 1500, 42)
    html, css, jn = NOMBRE(p, "NO HABÍA NADIE", 292, 118, "#ffe08a", T(p, 13, 6, .0), d - .45)
    js = CAM(p, 1.0, 1.3, 0, 0, 0, 0) + SJS(p, d) + LEAFDRIFT(p, d, 500, 60) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 43 · una hoja verde en su mano
def s43():
    p = "s43"; d = DUR[p]
    s = defs(p, "selva") + sky(p, "selva") + VEIL("#0f3a1e", .22) + glowc(p, 540, 1300, 760, "#e6f6c0", .45, 0, "bg") + glowc(p, 540, 1380, 320, "#9ff08a", .6, "-lf", "lg")
    s += manos_copa(f"{p}m", p, 540, 1560, 1.5, "#c98f6a", "#8a5a38", 0.01) + hoja_grande(f"{p}lf", 540, 1640, .95, -6, glow=True, p=p) + LEAVES(p, 8, 100, 980, 500, 1500, 43)
    html, css, jn = NOMBRE(p, "UNA HOJA VERDE", 292, 124, "#ffe08a", T(p, 13, 11, -.2), None)
    js = CAM(p, 1.0, 1.22, 0, 0, 0, -40) + jn + GLOWPULSE(f".{p}-lg", d, .5, 1.0, 1.0) + GLOWPULSE(f".{p}-bg", d, .6, 1.0, 2.0) + LEAFDRIFT(p, d, 450, 50, per=3.6)
    js += FT(f"#{p}lf", {"opacity": 0, "scale": .5, "svgOrigin": "0 0"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "back.out(1.6)"}, T(p, 13, 11, -.3)) + FT(f"#{p}lf", {"rotation": -3, "svgOrigin": "0 0"}, {"rotation": 3, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.4)), "immediateRender": False}, round(T(p, 13, 11) + .6, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 44 · desde entonces, cada 12 de octubre sube con una vela
def s44():
    p = "s44"; d = DUR[p]
    pts = [(110, 1570, 1.3), (200, 1530, 1.2), (290, 1480, 1.15), (370, 1440, 1.1), (430, 1390, 1.05), (510, 1360, 1.0), (570, 1310, .95), (630, 1280, .9), (690, 1240, .88), (740, 1200, .85), (780, 1160, .8)]
    s = BGS(p, "amber", 44, 1180, None, moon_xy=(880, 640, 48), stars_n=50, canopy=True, ferns=False) + MR(p, col="#1a0e08", rim="#8a5a2a") + sendero_luces(p, pts)
    s += MV(f"{p}h", JV(f"{p}h", p, 0, 0, 1.0, "side", "calm", 1, "amber", False, VELA_MANO(p)))
    js = CAM(p, 1.0, 1.16, 0, -10, 0, -30) + SJS(p, d, ferns=False) + MRJS(p, d) + MOVE(f"{p}h", 150, 780, .2, d, 1800, 1640, 1.55, 1.25) + STEP(f"{p}h", .2, d, .62, 22, ("aL", "aR"), 6) + BLINK(f"{p}h", [1.2, 2.8, 3.6])
    js += FT(f".{p}-tl", {"opacity": 0}, {"opacity": 1, "duration": .3, "stagger": .2}, .3) + FT(f".{p}-tlg", {"opacity": 0}, {"opacity": .8, "duration": .3, "stagger": .2}, .3) + FLK(f".{p}-tlg", d, .5, .85, .17, 44, 2.5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 45 · no a pedir… a dar las gracias
def s45():
    p = "s45"; d = DUR[p]
    s = BGS(p, "amber", 45, 1180, None, moon_xy=None, stars_n=50, canopy=True, ferns=False) + MR(p, col="#1a0e08", rim="#8a5a2a") + rays(p, 858, 953, 9, "#ffe8a0", .12, 120, 2000) + glowc(p, 858, 960, 680, "#ffe8a0", .6, 0, "mg")
    s += f'<g id="{p}-gh" opacity="0">' + glowc(p, 760, 1250, 520, "#ffe8a0", .5, 1, "gha") + reina(f"{p}q", p, 760, 1960, 2.6, 1, None) + '</g>'
    s += glowc(p, 640, 1740, 320, "#9ff08a", .5, "-lf", "lg") + ofrenda_ml(p, 640, 1840, .9) + hoja_grande(f"{p}lf", 640, 1790, .5, 0, glow=True, p=p) + JV(f"{p}h", p, 330, 1780, 1.7, "back", "calm")
    html, css, jn = NOMBRE(p, "GRACIAS", 292, 150, "#ffe08a", T(p, 14, 16, -.25), None)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + SJS(p, d, ferns=False) + MRJS(p, d) + GLOWPULSE(f".{p}-mg", d, .6, 1.0, .9) + FLK(f".{p}-off", d, .75, 1.1, .12, 45) + GLOWPULSE(f".{p}-lg", d, .5, 1.0, 1.0) + jn
    js += FT(f"#{p}-gh", {"opacity": 0}, {"opacity": .34, "duration": 1.6, "ease": "sine.inOut"}, 1.0) + ARMS(f"{p}q", 62, -62) + IDLE(f"{p}h", d, 1.0, 2.8) + PBREATH(f"{p}h", d, 3) + IDLE(f"{p}q", d, 1.0, 3.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 46 · ¿qué le pedirías a la reina del monte?
def s46():
    p = "s46"; d = DUR[p]
    s = BGS(p, "selva_noche", 46, 1180, None, moon_xy=(910, 760, 44), stars_n=60, canopy=True, ferns=True) + MR(p, col="#06140f", rim="#3a8a6a") + glowc(p, 540, 1300, 560, "#ffe8a0", .5, 0, "au")
    s += reina(f"{p}q", p, 540, 1770, 2.0, 1, None) + LEAVES(p, 8, 100, 980, 600, 1500, 46)
    html, css = TITLE2(p, "¿QUÉ LE PEDIRÍAS", "A LA REINA?", 292, 108, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + SJS(p, d, ferns=True) + MRJS(p, d) + GLOWPULSE(f".{p}-au", d, .6, 1.0, 1.2) + LEAFDRIFT(p, d, 500, 60) + TIN(f"#{p}-t", T(p, 15, 2, .0), d - .5)
    js += ARMS(f"{p}q", 52, -52) + IDLE(f"{p}q", d, 1.0, 2.8) + BLINK(f"{p}q", [.9, 2.2]) + PBREATH(f"{p}q", d, 3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 47 · sígueme para la próxima leyenda (tarjeta de marca: la vela y la hoja)
def s47():
    p = "s47"; d = DUR[p]
    s = BGS(p, "selva_noche", 47, 1180, None, moon_xy=None, stars_n=60, canopy=True, ferns=True) + MR(p, col="#06140f", rim="#3a8a6a") + glowc(p, 540, 1560, 520, "#ffd27a", .5, 0, "cg") + glowc(p, 700, 1760, 260, "#9ff08a", .5, "-lf", "lg")
    s += BADGE(p, 540, 654, .36) + vela(p, 540, 1740, 2.2) + hoja_grande(f"{p}lf", 700, 1780, .55, 20, glow=True, p=p)
    html = (f'<div id="{p}-top"><span>¿QUÉ LE PEDIRÍAS?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 58, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + SJS(p, d, ferns=True) + MRJS(p, d) + FLK(f".{p}-cg", d, .6, 1.0, .14, 47) + GLOWPULSE(f".{p}-lg", d, .5, 1.0, 1.0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += FT(f"#{p}lf", {"y": -1100, "opacity": 0, "rotation": -50, "svgOrigin": "0 0"}, {"y": 0, "opacity": 1, "rotation": 0, "duration": 1.5, "ease": "sine.out"}, .5)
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



