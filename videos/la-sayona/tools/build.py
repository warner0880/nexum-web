#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'La Sayona' (9:16, episodio 13, primero de Venezuela: ~98 s, con minihistoria; se renderiza en 4K con tools/render.sh).  Uso: python3 tools/build.py [--audio] [--force]"""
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
SCENE_DEF = [("s01",0,0),("s02",0,W(0,6)),("s03",0,W(0,10)),                # gancho: el camino vacío · una mujer de blanco · no te acerques
             ("s04",1,0),("s05",1,W(1,7)),                                  # los llanos de Venezuela · Casilda
             ("s06",2,0),("s07",2,W(2,3)),                                  # hermosa · los celos le envenenaban el alma
             ("s08",3,0),("s09",3,W(3,5)),("s10",3,W(3,11)),("s11",3,W(3,17)),   # un día · esposo y madre · la traicionaban/rabia · los mató
             ("s12",4,0),("s13",4,W(4,6)),("s14",4,W(4,13)),                # su error · corrió por la sabana · se arrojó por un acantilado
             ("s15",5,0),("s16",5,W(5,2)),("s17",5,W(5,10)),("s18",5,W(5,15)),   # desde entonces · su espíritu vaga · saya blanca · LA SAYONA
             ("s19",6,0),("s20",6,W(6,10)),("s21",6,W(6,14)),               # alta y hermosa · cabello negro · esperando a los infieles
             ("s22",7,0),("s23",7,W(7,2)),("s24",7,W(7,8)),                 # los enamora · los lleva lejos · su rostro cambia
             ("s25",8,0),("s26",8,W(8,5)),("s27",8,W(8,8)),("s28",8,W(8,14)),   # grito · recorre la sabana · los golpea · hasta la muerte
             ("s29",9,0),("s30",9,W(9,5)),("s31",9,W(9,10)),                # castiga la infidelidad · recuerdo · lo que pueden hacer los celos
             ("s32",10,0),("s33",10,W(10,3)),("s34",10,W(10,9)),("s35",10,W(10,12)),   # MINIHISTORIA · hato de Apure · de madrugada · casa de otra mujer
             ("s36",11,0),("s37",11,W(11,7)),("s38",11,W(11,12)),           # bajo un samán · le pidió que la acompañara · la siguió, el camino largo
             ("s39",12,0),("s40",12,W(12,4)),                               # se volvió · el grito partió la noche
             ("s41",13,0),("s42",13,W(13,7)),("s43",13,W(13,10)),("s44",13,W(13,14)),("s45",13,W(13,19)),   # amanecer · sin voz · manos arañadas · nunca más de noche · su esposa
             ("s46",14,0),                                                  # ¿por qué camino vuelves a casa?
             ("s47",15,0)]                                                  # cierre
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

# =========================================================== ESCENAS 1–11 · gancho, Casilda, los celos y la tragedia
def LLROAD(p, seed, moon=(790, 520, 100), hz=1180, palms=((110, .85), (990, 1.0), (330, .5)), stars_n=120, **kw):
    """llano nocturno con el sendero en fuga (el camino de la Sayona)"""
    return BG_LLANO(p, seed, hz, moon, "llano", palms, stars_n, **kw) + sendero(p, hz, 540, 540, 20, 1500)

# ---------------------------------------------------------------- 1 · el camino vacío
def s01():
    p = "s01"; d = DUR[p]
    s = LLROAD(p, 1)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -22) + LLJS(p, d) + PAR(p, "far", 0, -26)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 2 · una mujer de blanco al final del camino
def s02():
    p = "s02"; d = DUR[p]
    s = LLROAD(p, 2, (895, 790, 80)) + SY(f"{p}s", p, "front")
    html, css = TITLE2(p, "LA MUJER", "DE BLANCO", 292, 128, "#f6f1de", "#dfe9ff")
    js = CAM(p, 1.0, 1.45, 0, 0, 0, 0, "power2.in") + LLJS(p, d) + PLACE(f"{p}s", 540, 1196, .3) + FT(f"#{p}s-mv", {"opacity": 0}, {"opacity": 1, "duration": .5, "ease": "power1.out"}, .2)
    js += SYIDLE(f"{p}s", d) + TIN(f"#{p}-t", T(p, 0, 7, -.15), d - .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · no te acerques
def s03():
    p = "s03"; d = DUR[p]
    s = LLROAD(p, 3, (170, 620, 80)) + SY(f"{p}s", p, "front") + HOMBRE(f"{p}m", p, 200, 1840, 1.7, "back", "calm", "night")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -16) + LLJS(p, d) + MOVE(f"{p}s", 540, 540, 0, d, 1300, 1340, 1.28, 1.6, "power1.in") + SYIDLE(f"{p}s", d, 2.6, 2.0) + FLOATBOB(f"{p}s", d, 8, 1.8)
    js += FT(f"#{p}m-body", {"y": 0}, {"y": -4, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0) + FT(f"#{p}m-pos", {"x": 200}, {"x": 150, "duration": d, "ease": "power1.in"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 4 · los llanos de Venezuela (atardecer)
def s04():
    p = "s04"; d = DUR[p]
    s = BG_LLANO(p, 4, 1250, None, "dusk", ((90, 1.0), (360, .55), (780, .7), (1010, 1.1)), 0, ("#4a2a3a", "#120a12"), "#2a1a2c", "#b0644a", 3, "#f6c89a", (1210, 1330), sun(p, 560, 1190, 80), "#f6c89a")
    s += rancho(p, 790, 1272, .5, True) + cow(f"{p}c0", p, 230, 1500, .6, 1, tint="dusk") + cow(f"{p}c1", p, 520, 1440, .45, -1, tint="dusk") + cow(f"{p}c2", p, 920, 1640, .8, -1, tint="dusk") + cow(f"{p}c3", p, 120, 1690, .9, 1, tint="dusk")
    s += scrim(p, 740, 1120, .42, "#1a0f24")
    html, css = TITLE2(p, "LOS LLANOS", "DE VENEZUELA", 292, 100, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.12, 0, -30, 0, -14) + LLJS(p, d) + PAR(p, "far", -20, 20) + COW(f"{p}c0", d) + COW(f"{p}c1", d, .7) + COW(f"{p}c2", d, 1.1) + COW(f"{p}c3", d, .3)
    js += TIN(f"#{p}-t", T(p, 1, 4, -.2), d - .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · Casilda
def s05():
    p = "s05"; d = DUR[p]
    s = BG_LLANO(p, 5, 1250, None, "dusk", ((90, 1.0), (1000, 1.2)), 0, ("#4a2a3a", "#120a12"), "#2a1a2c", "#b0644a", 3, "#f6c89a", (1210, 1330), sun(p, 300, 1190, 90), "#f6c89a")
    s += rancho(p, 700, 1330, .75, True) + CAS(f"{p}c", p, 330, 1560, 1.3, "front", "calm", "dusk", flower="#ffcf6e") + scrim(p, 740, 1120, .4, "#1a0f24")
    html, css, jn = NOMBRE(p, "CASILDA", 292, 140, "#ffcf6e", T(p, 1, 11, -.2), None)
    js = CAM(p, 1.0, 1.12, 0, -20, 0, -10) + LLJS(p, d) + jn + PBREATH(f"{p}c", d, 3) + IDLE(f"{p}c", d, 1.4, 3.0) + BLINK(f"{p}c", [1.0, 2.6])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · era hermosa
def s06():
    p = "s06"; d = DUR[p]
    s = BG_LLANO(p, 6, 1250, None, "dusk", ((90, 1.0), (1000, 1.2)), 0, ("#4a2a3a", "#120a12"), "#2a1a2c", "#b0644a", 3, "#f6c89a", (1210, 1330), sun(p, 800, 1160, 100), "#f6c89a")
    s += CAS(f"{p}c", p, 520, 1300, 1.9, "front", "calm", "dusk", flower="#ffcf6e") + scrim(p, 740, 1120, .4, "#1a0f24")
    js = CAM(p, 1.04, 1.16, 0, 0, 0, 10) + LLJS(p, d) + PBREATH(f"{p}c", d, 3) + IDLE(f"{p}c", d, 1.6, 2.6) + BLINK(f"{p}c", [.9, 2.2])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · los celos le envenenaban el alma
def s07():
    p = "s07"; d = DUR[p]
    s = BG_LLANO(p, 7, 1250, None, "dark", ((90, 1.0), (1000, 1.2)), 90, ("#10181c", "#040608"), "#06100c", "#2a5a40", 3, "#7da88d", (1210, 1330), "", "#9fd8b0")
    gm = GREEN_MIST(p, 520, 760, 520, .7, 0) + GREEN_MIST(p, 300, 1000, 300, .5, 1) + GREEN_MIST(p, 780, 1100, 320, .5, 2)
    s += gm + CAS(f"{p}c", p, 520, 1300, 1.9, "front", "angry", "night", flower="#ffcf6e") + DARK(.28, "#02140a") + scrim(p, 740, 1120, .35, "#02140a")
    js = CAM(p, 1.0, 1.18, 0, 0, 0, 14) + LLJS(p, d) + PBREATH(f"{p}c", d, 3) + IDLE(f"{p}c", d, 2.0, 2.0) + BLINK(f"{p}c", [1.2])
    js += FT(f".{p}-gm", {"scale": .85, "svgOrigin": "540 960"}, {"scale": 1.25, "duration": d, "ease": "sine.inOut"}, 0) + FLK(f".{p}-gm", d, .45, .85, .22, 5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · un día: la casa, Casilda mira por la ventana
def s08():
    p = "s08"; d = DUR[p]
    s = BG_LLANO(p, 8, 1250, (860, 560, 80), "llano", ((90, 1.0), (1000, 1.2)), 90)
    s += rancho(p, 690, 1330, .85, True) + CAS(f"{p}c", p, 150, 1800, 1.6, "back", "calm", "night") + DARK(.12)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -10) + LLJS(p, d) + FT(f"#{p}c-pos", {"x": 150}, {"x": 240, "duration": d, "ease": "power1.out"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · su esposo y su propia madre (por la ventana)
def s09():
    p = "s09"; d = DUR[p]
    s = f'<rect width="1080" height="1920" fill="#1b110e"/>' + "".join(f'<path d="M0 {y} L1080 {y}" stroke="#2a1a14" stroke-width="6" opacity=".7"/>' for y in range(90, 1920, 130))
    s += defs(p, "interior")
    s += CLIPR(f"{p}-win", 1100, 1660, 190, 890)
    s += f'<rect x="190" y="1100" width="700" height="560" fill="#ffb347" opacity=".92"/><circle cx="540" cy="1380" r="520" fill="url(#{p}-lamp)"/>'
    s += f'<g clip-path="url(#{p}-win)">' + ESPOSO(f"{p}e", p, 400, 1660, 1.0, "side", "calm", "amber") + MADRE(f"{p}m", p, 700, 1660, 1.0, "side", "calm", "amber", flip=-1)
    s += f'<rect x="190" y="1580" width="700" height="80" fill="#4a2e18"/>' + vela(p, 548, 1580, .9, f"{p}v") + '</g>'
    s += f'<rect x="180" y="1090" width="720" height="580" fill="none" stroke="#5a3a22" stroke-width="22"/><path d="M540 1100 L540 1660 M190 1380 L890 1380" stroke="#5a3a22" stroke-width="12"/>'
    s += CAS(f"{p}c", p, 60, 1960, 2.4, "back", "calm", "sil") + DARK(.1)
    js = CAM(p, 1.02, 1.14, 0, 0, 0, -10) + TALK(f"{p}e", d, 0, .3) + TALK(f"{p}m", d, .1, .34) + FLK(f"#{p}v", d, .7, 1, .12, 3) + FT(f"#{p}c-pos", {"x": 60}, {"x": 100, "duration": d, "ease": "power1.out"}, 0)
    js += FT(f"#{p}e-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 6, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.2))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · la traicionaban, cegada por la rabia
def s10():
    p = "s10"; d = DUR[p]
    s = f'<rect width="1080" height="1920" fill="#1a0707"/>' + defs(p, "dark")
    s += f'<circle cx="540" cy="900" r="640" fill="#c8201a" opacity=".45"/><circle cx="540" cy="860" r="360" fill="#ff5a2a" opacity=".25"/>'
    s += CAS(f"{p}c", p, 540, 1330, 2.1, "front", "angry", "fuego", flower="#ffcf6e") + VEIL("#c8201a", .22) + DARK(.22, "#200000")
    rf, jr = RED_FLASH(p, .05, .5, .35)
    js = CAM(p, 1.0, 1.22, 0, 0, 0, 20) + PBREATH(f"{p}c", d, 6, .4) + IDLE(f"{p}c", d, 2.4, 1.2) + SHAKE(p, .1, 9, 6, .05) + jr + SWING(f"#{p}c-aL", -6, 8, .2, d) + SWING(f"#{p}c-aR", 8, -6, .2, d)
    return wrap(p, s + rf, js)

# ---------------------------------------------------------------- 11 · los mató a los dos (sombras, sin sangre)
def s11():
    p = "s11"; d = DUR[p]
    s = (f'<defs><linearGradient id="{p}-wl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a0a0a"/><stop offset=".6" stop-color="#b8261a"/><stop offset="1" stop-color="#5a1008"/></linearGradient></defs>'
         f'<rect width="1080" height="1920" fill="url(#{p}-wl)"/>') + "".join(f'<path d="M0 {y} L1080 {y}" stroke="#2a0606" stroke-width="5" opacity=".35"/>' for y in range(120, 1920, 150))
    s += defs(p, "dark") + f'<circle cx="540" cy="1100" r="620" fill="#ffb060" opacity=".16"/>'
    s += person(f"{p}y", p, 520, 1600, 1.15, "woman", "side", "scared", False, old=True, hair="#1a1a1a", skirt="#2a0a0a", shirt="#2a0a0a", tint="sil", hairstyle="bun")
    s += person(f"{p}x", p, 760, 1800, 1.5, "man", "side", "scared", True, shirt="#2a0a0a", pants="#1a0505", tint="sil")
    k = person(f"{p}k", p, 880, 1780, 1.9, "woman", "side", "angry", False, hair="#05060a", shirt="#2a0a0a", skirt="#1a0505", tint="fuego", flip=-1, hairstyle="long")
    # el machete va dentro del grupo del brazo (-aR): sigue el golpe
    k = k.replace(f'<g id="{p}k-aR">', f'<g id="{p}k-aR"><g transform="translate(0,122) rotate(180) scale(.62)"><path d="M-6 0 L-6 -170 Q10 -214 32 -206 L14 0Z" fill="#e9eef5"/><path d="M-6 -170 Q10 -214 32 -206 Q14 -196 4 -170Z" fill="#fff" opacity=".55"/><rect x="-10" y="0" width="28" height="64" rx="6" fill="#1a0e08"/></g>', 1)
    # el brazo del machete se dibuja DESPUÉS de la cabeza (si no, la cabeza lo tapa y el machete parece salir del pelo)
    m = re.search(r'<g transform="translate\(-?[0-9.]+,-212\)"><g id="%sk-aR">.*?</g></g>' % p, k, re.S)
    if m and k.rstrip().endswith("</g></g>"):
        k = k.replace(m.group(0), "", 1); k = k.rstrip()[:-8] + m.group(0) + "</g></g>"
    s += k
    rf, jr = RED_FLASH(p, .05, .6, .55, "#ffddb0")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + jr + SHAKE(p, .08, 16, 8, .05) + ARMS(f"{p}k", 0, 0)
    js += FT(f"#{p}x", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -80, "duration": .6, "ease": "power2.in"}, .5) + FT(f"#{p}y", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -86, "duration": .7, "ease": "power2.in"}, .62)
    js += FT(f"#{p}k-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .28, "ease": "power2.out"}, .1) + FT(f"#{p}k-aR", {"rotation": -150, "svgOrigin": "0 0"}, {"rotation": -28, "duration": .24, "ease": "power3.in", "immediateRender": False}, .4)
    js += FT(f"#{p}k-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -8, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .4))}, 0)
    return wrap(p, s + rf, js)

# =========================================================== ESCENAS 12–24 · el error, el acantilado, la Sayona, el hombre infiel
# ---------------------------------------------------------------- 12 · al darse cuenta de su error
def s12():
    p = "s12"; d = DUR[p]
    s = LLROAD(p, 12, (160, 560, 70), 1180, ((990, 1.0), (330, .5)), 100)
    s += CAS(f"{p}c", p, 540, 1330, 1.9, "front", "scared", "night", flower="#ffcf6e") + DARK(.16, "#040814")
    s += f'<g id="{p}-mc" transform="translate(300,1560)"><g id="{p}-mq">{machete(0, 0, 1.0, 74, "#9fb1c6")}</g></g>'
    js = CAM(p, 1.0, 1.2, 0, 0, 0, 14) + LLJS(p, d) + PBREATH(f"{p}c", d, 6, .5) + IDLE(f"{p}c", d, 2.0, 1.6) + BLINK(f"{p}c", [.5])
    js += FT(f"#{p}c-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -9, "duration": 1.1, "ease": "power1.out", "immediateRender": False}, .4)
    js += FT(f"#{p}-mq", {"y": -520, "rotation": -40, "svgOrigin": "0 0"}, {"y": 0, "rotation": 0, "duration": .45, "ease": "bounce.out"}, .12)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · corrió sin rumbo por la sabana
def s13():
    p = "s13"; d = DUR[p]
    s = BG_LLANO(p, 13, 1230, (860, 520, 80), "llano", ((90, 1.0), (440, .6), (780, .8), (1010, 1.1)), 130) + FOGBANK(p, (1330, 1480), .22)
    s += CAS(f"{p}c", p, -160, 1690, 1.55, "side", "scared", "night", flip=1)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + LLJS(p, d, 3.0) + WALK(f"{p}c", -160, 1240, 0, d, .36, 44, ("aL", "aR"), 12)
    js += FT(f"#{p}c-hairb", {"rotation": 6, "svgOrigin": "0 -250"}, {"rotation": -10, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .3))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 14 · se arrojó por un acantilado
def s14():
    p = "s14"; d = DUR[p]
    s = defs(p, "llano") + sky(p, "llano") + stars(p, 14, 120, 900) + moon(p, 880, 500, 84) + wisps(p, 23, [300, 470, 650], "#7d93cf", .14)
    s += (f'<defs><linearGradient id="{p}-ab" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#16284a"/><stop offset=".45" stop-color="#070d1c"/><stop offset="1" stop-color="#010204"/></linearGradient></defs>'
          f'<rect x="0" y="980" width="1080" height="940" fill="url(#{p}-ab)"/>') + glowc(p, 800, 1500, 420, "#9fb8e8", .3, 0, "gb") + FOGBANK(p, (1180, 1400, 1640), .2)
    s += risco(p, 560, 1040, "#070b13", "#4a5c80", -1, 7)
    s += MV(f"{p}c", CAS(f"{p}c", p, 0, 0, 1.0, "side", "scared", "night", flower="#ffcf6e"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -30, "none") + FOG(p, 120) + FT(f".{p}-gb", {"opacity": .2}, {"opacity": .55, "duration": d, "ease": "sine.inOut"}, 0)
    t_edge = round(max(.45, T(p, 4, 14, .12)), 3)
    js += MOVE(f"{p}c", 110, 520, 0, t_edge, 1040, 1040, 1.25, 1.25, "power1.in") + MOVE(f"{p}c", 520, 760, t_edge, round(d - .1, 3), 1040, 1990, 1.25, .9, "power2.in", False)
    js += FT(f"#{p}c-lL", {"rotation": -42, "svgOrigin": "0 0"}, {"rotation": 42, "duration": .17, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(t_edge / .17))}, 0) + FT(f"#{p}c-lR", {"rotation": 42, "svgOrigin": "0 0"}, {"rotation": -42, "duration": .17, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(t_edge / .17))}, 0)
    js += FT(f"#{p}c", {"rotation": 0, "svgOrigin": "0 -150"}, {"rotation": 250, "duration": d - t_edge - .1, "ease": "power1.in", "immediateRender": False}, t_edge)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · desde entonces: el vaho blanco sube del abismo
def s15():
    p = "s15"; d = DUR[p]
    s = defs(p, "llano") + sky(p, "llano") + stars(p, 15, 120, 900) + moon(p, 200, 560, 80)
    s += (f'<defs><linearGradient id="{p}-ab" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#16284a"/><stop offset=".45" stop-color="#070d1c"/><stop offset="1" stop-color="#010204"/></linearGradient></defs>'
          f'<rect x="0" y="980" width="1080" height="940" fill="url(#{p}-ab)"/>') + risco(p, 360, 1040, "#070b13", "#4a5c80", -1, 7)
    s += FOGBANK(p, (1240, 1480, 1700), .34) + glowc(p, 760, 1700, 460, "#dfe9ff", .55, 0, "mist") + glowc(p, 700, 1560, 300, "#f2f6ff", .5, 1, "mist")
    s += SY(f"{p}s", p, "front", acol="#e6efff")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + FOG(p, 160) + FT(f".{p}-mist", {"y": 220, "opacity": 0}, {"y": -300, "opacity": .85, "duration": d, "ease": "power1.out"}, 0)
    js += MOVE(f"{p}s", 760, 740, 0, d, 2150, 1660, .9, 1.15, "power1.out") + FT(f"#{p}s-mv", {"opacity": 0}, {"opacity": .85, "duration": d * .9, "ease": "power1.in"}, 0) + SYIDLE(f"{p}s", d, 3, 1.4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · su espíritu vaga por los caminos del llano
def s16():
    p = "s16"; d = DUR[p]
    s = LLROAD(p, 16, (860, 610, 84), 1180, ((90, 1.0), (1010, 1.1), (360, .5)), 130) + FOGBANK(p, (1260, 1420, 1600), .26)
    s += SY(f"{p}s", p, "back")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -12) + LLJS(p, d) + MOVE(f"{p}s", 540, 560, 0, d, 1840, 1300, 1.5, .55, "power1.inOut") + SYIDLE(f"{p}s", d, 2.8, 2.2) + FLOATBOB(f"{p}s", d, 10, 1.8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · vestida con una saya blanca
def s17():
    p = "s17"; d = DUR[p]
    s = LLROAD(p, 17, (170, 600, 80), 1180, ((990, 1.0), (330, .5)), 120) + glowc(p, 540, 1380, 520, "#cfe0ff", .38, 0, "hl") + FOGBANK(p, (1300, 1560), .2)
    s += SY(f"{p}s", p, "front")
    html, css, jn = NOMBRE(p, "UNA SAYA BLANCA", 292, 96, "#dfe9ff", T(p, 5, 10, -.15), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 540, 1740, 1.7) + SYIDLE(f"{p}s", d, 2.0, 1.9, .06) + FLOATBOB(f"{p}s", d, 12, 2.0) + jn
    js += FT(f".{p}-hl", {"opacity": .25}, {"opacity": .6, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · la llaman: la Sayona (título)
def s18():
    p = "s18"; d = DUR[p]
    s = LLROAD(p, 18, (130, 720, 80), 1180, ((90, 1.0), (1010, 1.1), (330, .5)), 140) + glowc(p, 540, 1260, 420, "#9fb8ff", .3, 0, "hl")
    s += SY(f"{p}s", p, "front")
    html, css = TITLE2(p, "LA", "SAYONA", 292, 150, "#f6f1de", "#dfe9ff")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -8) + LLJS(p, d) + PLACE(f"{p}s", 540, 1700, 1.3) + SYIDLE(f"{p}s", d, 2.4, 2.2) + FLOATBOB(f"{p}s", d, 8, 2.0) + TIN(f"#{p}-t", T(p, 5, 17, -.2), d - .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 19 · una mujer alta y hermosa (junto a un hombre pequeño)
def s19():
    p = "s19"; d = DUR[p]
    s = LLROAD(p, 19, (170, 560, 76), 1180, ((990, 1.0), (330, .5)), 130) + FOGBANK(p, (1280, 1500), .2)
    s += SY(f"{p}s", p, "front") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "calm", "night"))
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 690, 1700, 1.3) + SYIDLE(f"{p}s", d, 2.2, 2.2) + FLOATBOB(f"{p}s", d, 9, 2.2)
    js += MOVE(f"{p}m", 250, 340, 0, d, 1760, 1760, 1.0, 1.0, "power1.out") + FT(f"#{p}m-body", {"y": 0}, {"y": -4, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 20 · de largo cabello negro
def s20():
    p = "s20"; d = DUR[p]
    s = LLROAD(p, 20, (850, 560, 70), 1180, ((990, 1.0), (330, .5)), 150)
    s += SY(f"{p}s", p, "back")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 12) + LLJS(p, d) + PLACE(f"{p}s", 540, 2080, 2.3) + SYIDLE(f"{p}s", d, 5.5, 1.3, .03) + FLOATBOB(f"{p}s", d, 8, 1.6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · esperando a los hombres infieles (bajo el samán)
def s21():
    p = "s21"; d = DUR[p]
    s = LLROAD(p, 21, (150, 520, 70), 1180, ((990, 1.0), (330, .5)), 120)
    s += saman(p, 520, 1480, .95, "#04080e", "#2d4a5c", "sm", 6) + FOGBANK(p, (1300, 1520), .22)
    s += SY(f"{p}s", p, "front") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "side", "calm", "night", flip=-1))
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + SWAY(f".{p}-sm", 0.6, d, "0 -440", 0) + PLACE(f"{p}s", 470, 1620, .95) + SYIDLE(f"{p}s", d, 2.0, 2.0) + FLOATBOB(f"{p}s", d, 7, 2.0)
    js += MOVE(f"{p}m", 1120, 790, 0, d, 1640, 1640, .8, .8, "power1.out") + LEGS(f"{p}m", d, .5, 16)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · los enamora
def s22():
    p = "s22"; d = DUR[p]
    s = LLROAD(p, 22, (880, 620, 76), 1180, ((90, 1.0), (330, .5)), 130) + FOGBANK(p, (1300, 1560), .2)
    hs, hj = HEARTS(p, 8, 380, 700, 1250, .15, d, 3)
    s += SY(f"{p}s", p, "front") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "side", "calm", "night", flip=-1)) + hs
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 380, 1660, 1.05) + SYIDLE(f"{p}s", d, 2.0, 1.6) + FLOATBOB(f"{p}s", d, 7, 1.6)
    js += MOVE(f"{p}m", 760, 640, 0, .9, 1680, 1680, 1.05, 1.05, "power1.out") + hj
    return wrap(p, s, js)

# ---------------------------------------------------------------- 23 · los lleva lejos…
def s23():
    p = "s23"; d = DUR[p]
    s = LLROAD(p, 23, (860, 600, 84), 1180, ((90, 1.0), (1010, 1.1), (360, .5)), 140) + FOGBANK(p, (1260, 1440, 1640), .26)
    s += SY(f"{p}s", p, "back") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "calm", "night"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LLJS(p, d) + MOVE(f"{p}s", 520, 548, 0, d, 1760, 1290, 1.25, .42, "power1.inOut") + SYIDLE(f"{p}s", d, 2.6, 2.0) + FLOATBOB(f"{p}s", d, 9, 1.8)
    js += MOVE(f"{p}m", 640, 580, 0, d, 1840, 1310, 1.25, .38, "power1.inOut") + LEGS(f"{p}m", d, .5, 18)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 24 · cuando se confían, su rostro cambia
def s24():
    p = "s24"; d = DUR[p]
    s = LLROAD(p, 24, (170, 540, 74), 1180, ((990, 1.0), (330, .5)), 140) + glowc(p, 540, 1260, 520, "#9fb8ff", .26, 0, "hl")
    s += SY(f"{p}s", p, "front", acol="#e6efff") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "scared", "night"))
    t_ch = T(p, 7, 11, -.12)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, 10, "power1.in") + LLJS(p, d) + PLACE(f"{p}s", 540, 2330, 2.8) + SYIDLE(f"{p}s", d, 1.2, 2.4, .02) + MOVE(f"{p}m", 220, 200, 0, d, 2090, 2090, 1.3, 1.3, "none")
    js += FACE_TURN(f"{p}s", t_ch, .3) + PUPILS(f"{p}s", t_ch + .1, d - t_ch, .14) + SHAKE(p, t_ch + .05, 12, 6, .045) + RED_FLASH(p, t_ch, .4, .18, "#9fc0ff")[1]
    return wrap(p, s + RED_FLASH(p, t_ch, .4, .18, "#9fc0ff")[0], js)

# =========================================================== ESCENAS 25–35 · el grito, los golpes, los celos y el comienzo de la minihistoria
# ---------------------------------------------------------------- 25 · suelta un grito
def s25():
    p = "s25"; d = DUR[p]
    s = LLROAD(p, 25, (170, 540, 74), 1180, ((990, 1.0), (330, .5)), 140) + glowc(p, 540, 1260, 560, "#9fb8ff", .3, 0, "hl")
    t0 = round(max(.2, T(p, 8, 3, -.28)), 3)
    ws, wj = WAVES(p, 540, 1330, t0, 5, 1, "wv", "#dfe9ff", 6, .5, 1.8, 7, .8, 70, 130)
    ws2, wj2 = WAVES(p, 540, 1330, t0 + .08, 5, -1, "wv2", "#dfe9ff", 6, .5, 1.8, 7, .8, 70, 130)
    rf, rj = RED_FLASH(p, t0, .45, .3, "#ffffff")
    s += SY(f"{p}s", p, "front", "monstruo", acol="#e6efff") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "scared", "night")) + ws + ws2 + rf
    js = CAM(p, 1.0, 1.3, 0, 0, 0, 10, "power1.in") + LLJS(p, d) + PLACE(f"{p}s", 540, 2330, 2.8) + SYIDLE(f"{p}s", d, 1.0, 1.4, .02) + MOVE(f"{p}m", 220, 200, 0, d, 2090, 2090, 1.3, 1.3)
    js += GRITO(f"{p}s", t0, d - t0, .13) + PUPILS(f"{p}s", 0, d, .13) + SHAKE(p, t0, 16, 10, .045) + wj + wj2 + rj
    return wrap(p, s, js)

# ---------------------------------------------------------------- 26 · que recorre la sabana
def s26():
    p = "s26"; d = DUR[p]
    s = LLROAD(p, 26, (850, 540, 84), 1180, ((90, 1.0), (1010, 1.1), (360, .5)), 150) + FOGBANK(p, (1260, 1440), .25)
    t0 = round(max(.1, T(p, 8, 5, -.2)), 3)
    ws, wj = WAVES(p, 540, 1215, 0.05, 6, 1, "wv", "#dfe9ff", 5, .4, 2.0, 13, .8, 60, 30)
    ws2, wj2 = WAVES(p, 540, 1215, .1, 6, -1, "wv2", "#dfe9ff", 5, .4, 2.0, 13, .8, 60, 30)
    s += SY(f"{p}s", p, "front", "monstruo", acol="#e6efff") + ws + ws2 + f'<g class="{p}-fk">' + birds(p, 9, 6, 520, 1.1) + '</g>' + f'<g class="{p}-fk2">' + birds(p, 7, 9, 700, .8, "#222c44", "flock2") + '</g>'
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -8) + LLJS(p, d, 3.0) + PLACE(f"{p}s", 540, 1330, .62) + GRITO(f"{p}s", 0, d, .15) + FLOATBOB(f"{p}s", d, 6, 1.4) + wj + wj2
    js += FT(f".{p}-fk", {"x": 120, "y": 0}, {"x": -620, "y": -240, "duration": d, "ease": "power1.in"}, .05) + FT(f".{p}-fk2", {"x": 900, "y": 0}, {"x": 80, "y": -260, "duration": d, "ease": "power1.in"}, .1)
    js += SHAKE(p, .1, 8, 6, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 27 · los golpea hasta dejarlos aterrados
def s27():
    p = "s27"; d = DUR[p]
    s = LLROAD(p, 27, (170, 520, 74), 1180, ((990, 1.0), (330, .5)), 120) + glowc(p, 540, 1100, 520, "#9fb8ff", .26, 0, "hl")
    s += SY(f"{p}s", p, "front", "monstruo", acol="#e6efff") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "front", "scared", "night"))
    slash = "".join(f'<path class="{p}-sl" d="M{x0} 1560 L{x0 + 150} 1790" stroke="#fff" stroke-width="12" stroke-linecap="round" opacity="0"/>' for x0 in (380, 470, 560))
    rf, rj = RED_FLASH(p, .3, .3, .25, "#ffffff")
    s += slash + rf
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 540, 1560, 2.2) + SYIDLE(f"{p}s", d, 1.0, 1.0, .03) + GRITO(f"{p}s", .2, d - .2, .15) + PUPILS(f"{p}s", 0, d, .13)
    js += MOVE(f"{p}m", 540, 540, 0, d, 1860, 1880, 1.25, 1.2) + FT(f"#{p}m", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -12, "duration": 1.0, "ease": "power1.out", "immediateRender": False}, .3) + TALK(f"{p}m", d, 0, .12)
    for k, tt in enumerate((.3, .9, 1.5, 2.1)):
        if tt < d - .3:
            js += SHAKE(p, tt, 14, 5, .04) + SWING(f"#{p}s-aL", 0, -60, .14, tt + .3, tt) + TO(f".{p}-sl", {"opacity": .9, "duration": .05, "stagger": .05}, round(tt, 3)) + TO(f".{p}-sl", {"opacity": 0, "duration": .2}, round(tt + .24, 3))
    js += rj
    return wrap(p, s, js)

# ---------------------------------------------------------------- 28 · a veces, hasta la muerte (el sombrero en el camino vacío)
def s28():
    p = "s28"; d = DUR[p]
    s = LLROAD(p, 28, (860, 560, 84), 1180, ((90, 1.0), (1010, 1.1), (360, .5)), 150) + FOGBANK(p, (1260, 1420, 1620), .3) + glowc(p, 540, 1560, 360, "#9fb8ff", .26, 0, "hl")
    s += MV(f"{p}h", sombrero_paja(0, 0, 1.0, 0)) + SY(f"{p}s", p, "back", acol="#e6efff")
    js = CAM(p, 1.0, 1.28, 0, 0, 0, -60, "power1.inOut") + LLJS(p, d) + MOVE(f"{p}h", 540, 540, 0, .01, 1600, 1600, 1.9, 1.9) + FT(f"#{p}h-sc", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += PLACE(f"{p}s", 540, 1240, .38) + SYIDLE(f"{p}s", d, 2.0, 1.8) + FT(f"#{p}s-mv", {"opacity": .9}, {"opacity": 0, "duration": d - .5, "ease": "power1.in"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 29 · para unos, castiga la infidelidad (las argollas se parten)
def s29():
    p = "s29"; d = DUR[p]
    s = LLROAD(p, 29, (170, 540, 74), 1180, ((990, 1.0), (330, .5)), 120) + DARK(.34, "#02040a") + glowc(p, 540, 1380, 460, "#ffcf6e", .45, 0, "gl")
    s += anillos(540, 1380, 2.5, True, f"{p}-rg")
    tb = round(max(.3, T(p, 9, 4, -.2)), 3)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -20, "power1.in") + LLJS(p, d) + FT(f".{p}-gl", {"opacity": .3}, {"opacity": .75, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += FT(f".{p}-rg-a", {"x": 0, "y": 0, "rotation": 0, "svgOrigin": "48 -46"}, {"x": -26, "y": 18, "rotation": -22, "duration": .5, "ease": "power2.out", "immediateRender": False}, tb)
    js += FT(f".{p}-rg-b", {"x": 0, "y": 0, "rotation": 0, "svgOrigin": "48 -46"}, {"x": 30, "y": 12, "rotation": 24, "duration": .5, "ease": "power2.out", "immediateRender": False}, tb) + SHAKE(p, tb, 10, 5, .045)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 30 · para otros, el recuerdo (el corazón con espinas)
def s30():
    p = "s30"; d = DUR[p]
    s = f'<rect width="1080" height="1920" fill="#040a07"/>' + defs(p, "dark") + GREEN_MIST(p, 540, 1380, 560, .55, 0) + GREEN_MIST(p, 300, 1100, 300, .35, 1) + GREEN_MIST(p, 800, 1620, 320, .35, 2)
    s += espinas(p, 540, 1380, 250, 22, 3, "th") + corazon_roto(f"{p}h", 540, 1380, 1.8, "#7fe05a")
    tb = round(max(.5, T(p, 9, 9, -.1)), 3)
    js = CAM(p, 1.0, 1.18, 0, 0, 0, -16) + FLK(f".{p}-gm", d, .45, .85, .22, 4) + FT(f".{p}-th", {"rotation": -6, "svgOrigin": "0 0"}, {"rotation": 6, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-th", {"opacity": 0}, {"opacity": 1, "duration": .6, "ease": "power2.out", "immediateRender": False}, 0)
    js += FT(f"#{p}h-hl", {"rotation": 0, "x": 0, "svgOrigin": "0 -20"}, {"rotation": -7, "x": -10, "duration": .5, "ease": "power2.out", "immediateRender": False}, tb) + FT(f"#{p}h-hr", {"rotation": 0, "x": 0, "svgOrigin": "0 -20"}, {"rotation": 7, "x": 10, "duration": .5, "ease": "power2.out", "immediateRender": False}, tb) + FT(f"#{p}h-cr", {"opacity": 0}, {"opacity": 1, "duration": .2}, tb) + SHAKE(p, tb, 9, 5, .045)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · lo que pueden hacer los celos (Casilda bajo la luna)
def s31():
    p = "s31"; d = DUR[p]
    s = BG_LLANO(p, 31, 1230, (900, 700, 86), "llano", ((90, 1.0), (1010, 1.1), (440, .5)), 140) + FOGBANK(p, (1320, 1500), .24)
    s += GREEN_MIST(p, 540, 1480, 420, .55, 0) + GREEN_MIST(p, 280, 1620, 300, .4, 1) + GREEN_MIST(p, 820, 1640, 300, .4, 2)
    s += CAS(f"{p}c", p, 540, 1700, 1.5, "back", "calm", "night")
    html, css, jn = NOMBRE(p, "LOS CELOS", 292, 116, "#9fe08a", T(p, 9, 13, -.1), d - .5)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -8) + LLJS(p, d) + PBREATH(f"{p}c", d, 4, .8) + IDLE(f"{p}c", d, 1.4, 2.4) + jn
    js += FT(f".{p}-gm", {"y": 0, "opacity": .55}, {"y": -90, "opacity": .9, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# =============================================================== MINIHISTORIA (luz ámbar)
# ---------------------------------------------------------------- 32 · tarjeta MINIHISTORIA
def s32():
    p = "s32"; d = DUR[p]
    s = BG_AMB(p, 32, (860, 520, 80)) + DARK(.18) + glowc(p, 540, 1300, 420, "#ffcf7a", .5, 1, "gl")
    s += RINGS_SVG(p, 540, 1380, 3, "#ffe0a0", "ring", 3) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LLJS(p, d) + RINGS_JS(p, 540, 1380, .2, 3, .5, 1.6, 6, .5, "ring", 1.8)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "power2.out"}, .15)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .4, "ease": "back.out(1.5)"}, .05) + TO(f"#{p}-title", {"opacity": 0, "duration": .25}, round(d - .3, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · un hombre de un hato de Apure
def s33():
    p = "s33"; d = DUR[p]
    s = BG_AMB(p, 33, (900, 650, 70), ((100, .9), (990, 1.0), (340, .5))) + rancho(p, 560, 1390, 1.25, True)
    s += cow(f"{p}c0", p, 190, 1650, .85, 1, tint="amber") + cow(f"{p}c1", p, 900, 1580, .62, -1, tint="amber") + cow(f"{p}c2", p, 800, 1780, .9, -1, tint="amber") + scrim(p, 740, 1120, .38, "#1a0c06")
    html, css, jn = NOMBRE(p, "HATO DE APURE", 292, 104, "#ffd27a", .1, d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + jn + COW(f"{p}c0", d) + COW(f"{p}c1", d, .7) + COW(f"{p}c2", d, 1.1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 34 · volvía de madrugada (con el farol)
def s34():
    p = "s34"; d = DUR[p]
    s = BG_AMB(p, 34, (140, 640, 70), ((990, 1.0), (330, .5))) + sendero(p, 1250, 540, 540, 22, 1500, "#3a2a1c", "#4a3822", "#8a6a3a") + FOGBANK(p, (1300, 1520), .2)
    hold = f'<g transform="translate(70,-112)"><g id="{p}l">{farol(p, 0, 0, .7, 1, "fa")}</g></g>'
    s += HOMBRE(f"{p}m", p, 140, 1720, 1.55, "side", "calm", "amber", hold=hold)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + WALK(f"{p}m", 140, 560, 0, d, .72, 18, ("aL", "aR"), 6) + SWING(f"#{p}l", -5, 5, .5, d, 0, "0 0") + FLK(f".{p}-fa", d, .7, 1, .13, 2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 35 · de casa de otra mujer
def s35():
    p = "s35"; d = DUR[p]
    s = BG_AMB(p, 35, (900, 640, 70), ((100, .9), (990, 1.0), (340, .5))) + rancho(p, 700, 1480, 1.5, True) + scrim(p, 740, 1120, .36, "#1a0c06")
    s += MUJER_HOGAR(f"{p}w", p, 700, 1480, .66, "front", "calm", "sil") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "calm", "amber", hold=f'<g transform="translate(-70,-112)">{farol(p, 0, 0, .7, 3, "fa")}</g>'))
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + MOVE(f"{p}m", 330, 230, 0, d, 1740, 1740, 1.3, 1.3, "power1.out") + LEGS(f"{p}m", d, .7, 14) + FLK(f".{p}-fa", d, .7, 1, .13, 4)
    js += SWING(f"#{p}w-aR", 0, -24, .55, d, .4) + TALK(f"{p}w", d, 0, .4)
    return wrap(p, s, js)

# =========================================================== ESCENAS 36–47 · el samán, el grito, el amanecer y el cierre
def AMBROAD(p, seed, moon=(140, 680, 70), palms=((990, 1.0), (330, .5))):
    """llanura ámbar con el sendero (minihistoria)"""
    return BG_AMB(p, seed, moon, palms) + sendero(p, 1250, 540, 540, 22, 1500, "#3a2a1c", "#4a3822", "#8a6a3a")

# ---------------------------------------------------------------- 36 · bajo un samán, una mujer de blanco
def s36():
    p = "s36"; d = DUR[p]
    s = BG_AMB(p, 36, (900, 640, 70), ((100, .9), (360, .5))) + saman(p, 480, 1500, .95, "#150b07", "#6a3a1a", "sm", 8) + FOGBANK(p, (1380, 1560), .2)
    s += SY(f"{p}s", p, "front", acol="#e6efff")
    hold = f'<g transform="translate(70,-112)"><g id="{p}l">{farol(p, 0, 0, .7, 1, "fa")}</g></g>'
    s += HOMBRE(f"{p}m", p, 1180, 1660, .85, "side", "calm", "amber", flip=-1, hold=hold)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + SWAY(f".{p}-sm", 0.6, d, "0 -440", 0) + PLACE(f"{p}s", 440, 1640, 1.0) + SYIDLE(f"{p}s", d, 2.0, 2.0) + FLOATBOB(f"{p}s", d, 7, 2.0)
    js += WALK(f"{p}m", 1180, 840, 0, d, .66, 16, ("aL", "aR"), 5) + SWING(f"#{p}l", -5, 5, .5, d, 0, "0 0") + FLK(f".{p}-fa", d, .7, 1, .13, 2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · le pidió que la acompañara (la mano extendida)
def s37():
    p = "s37"; d = DUR[p]
    s = AMBROAD(p, 37, (900, 660, 70)) + glowc(p, 640, 1300, 420, "#cfe0ff", .25, 0, "hl")
    s += SY(f"{p}s", p, "front", acol="#e6efff")
    hold = f'<g transform="translate(-70,-112)"><g id="{p}l">{farol(p, 0, 0, .7, 3, "fa")}</g></g>'
    s += MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "calm", "amber", hold=hold))
    te = round(max(.15, T(p, 11, 8, -.2)), 3)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 670, 1700, 1.5) + SYIDLE(f"{p}s", d, 2.0, 2.0) + FLOATBOB(f"{p}s", d, 8, 2.0) + MOVE(f"{p}m", 240, 260, 0, d, 1850, 1850, 1.35, 1.35, "power1.out") + FLK(f".{p}-fa", d, .7, 1, .13, 4)
    js += FT(f"#{p}s-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 78, "duration": .5, "ease": "power2.out", "immediateRender": False}, te) + SWING(f"#{p}s-aL", 78, 68, .6, d, te + .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 38 · él la siguió y el camino se hizo largo
def s38():
    p = "s38"; d = DUR[p]
    s = AMBROAD(p, 38, (870, 620, 76), ((90, 1.0), (1010, 1.1), (360, .5))) + FOGBANK(p, (1280, 1440, 1620), .26)
    hold = f'<g transform="translate(-70,-112)"><g id="{p}l">{farol(p, 0, 0, .7, 3, "fa")}</g></g>'
    s += SY(f"{p}s", p, "back", acol="#e6efff") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "calm", "amber", hold=hold))
    js = CAM(p, 1.3, 1.0, 0, 0, -50, 0, "power1.out") + LLJS(p, d) + MOVE(f"{p}s", 520, 548, 0, d, 1760, 1288, 1.25, .34, "power1.inOut") + SYIDLE(f"{p}s", d, 2.6, 2.0) + FLOATBOB(f"{p}s", d, 8, 1.8)
    js += MOVE(f"{p}m", 640, 578, 0, d, 1840, 1306, 1.25, .3, "power1.inOut") + LEGS(f"{p}m", d, .6, 16) + FLK(f".{p}-fa", d, .7, 1, .13, 5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · cuando ella se volvió
def s39():
    p = "s39"; d = DUR[p]
    s = AMBROAD(p, 39, (150, 660, 72)) + FOGBANK(p, (1300, 1520), .2) + glowc(p, 540, 1330, 440, "#cfe0ff", .22, 0, "hl")
    hold = f'<g transform="translate(-70,-112)"><g id="{p}l">{farol(p, 0, 0, .7, 3, "fa")}</g></g>'
    s += SY(f"{p}b", p, "back", acol="#e6efff") + SY(f"{p}f", p, "front", acol="#e6efff") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "scared", "amber", hold=hold))
    tt = round(max(.5, T(p, 12, 3, -.1)), 3)
    rf, rj = RED_FLASH(p, tt, .35, .22, "#cfe0ff")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}b", 600, 1620, 1.2) + PLACE(f"{p}f", 600, 1620, 1.2) + SYIDLE(f"{p}b", d, 2.0, 2.0) + SYIDLE(f"{p}f", d, 2.0, 2.0) + FLOATBOB(f"{p}b", d, 7, 2.0) + FLOATBOB(f"{p}f", d, 7, 2.0)
    js += FT(f"#{p}f-mv", {"opacity": 0}, {"opacity": 0, "duration": .01}, 0) + TO(f"#{p}f-mv", {"opacity": 1, "duration": .2}, tt) + TO(f"#{p}b-mv", {"opacity": 0, "duration": .2}, tt)
    js += MOVE(f"{p}m", 280, 270, 0, d, 1890, 1890, 1.35, 1.35) + FLK(f".{p}-fa", d, .7, 1, .13, 6) + rj
    return wrap(p, s + rf, js)

# ---------------------------------------------------------------- 40 · el grito partió la noche (el cielo se agrieta)
def s40():
    p = "s40"; d = DUR[p]
    s = AMBROAD(p, 40, (150, 660, 72)) + glowc(p, 540, 1260, 560, "#cfe0ff", .3, 0, "hl")
    t0 = round(max(.12, T(p, 12, 5, -.2)), 3); tc = round(max(.3, T(p, 12, 6, -.15)), 3)
    ws, wj = WAVES(p, 540, 1330, t0, 5, 1, "wv", "#fff3d0", 6, .5, 1.8, 7, .8, 70, 130)
    ws2, wj2 = WAVES(p, 540, 1330, t0 + .08, 5, -1, "wv2", "#fff3d0", 6, .5, 1.8, 7, .8, 70, 130)
    cracks = "".join(f'<path class="{p}-ck" d="{pt}" stroke="#ffffff" stroke-width="{w}" fill="none" stroke-linejoin="miter" stroke-linecap="round" stroke-dasharray="2400" stroke-dashoffset="2400" opacity=".92"/>' for pt, w in (
        ("M540 -20 L498 140 L566 252 L512 396 L588 520 L540 660 L610 800", 7), ("M498 140 L360 190 L300 300 L190 340", 5), ("M588 520 L720 560 L790 680 L900 720", 5), ("M540 660 L430 760 L380 900", 4), ("M566 252 L700 240 L790 150", 4)))
    rf, rj = RED_FLASH(p, tc, .4, .4, "#ffffff")
    s += SY(f"{p}s", p, "front", "monstruo", acol="#e6efff") + MV(f"{p}m", HOMBRE(f"{p}m", p, 0, 0, 1.0, "back", "scared", "amber")) + ws + ws2 + cracks + rf
    js = CAM(p, 1.0, 1.3, 0, 0, 0, 10, "power1.in") + LLJS(p, d) + PLACE(f"{p}s", 540, 2330, 2.8) + SYIDLE(f"{p}s", d, 1.0, 1.4, .02) + MOVE(f"{p}m", 220, 200, 0, d, 2090, 2090, 1.3, 1.3)
    js += GRITO(f"{p}s", t0, d - t0, .13) + PUPILS(f"{p}s", 0, d, .13) + SHAKE(p, tc, 18, 10, .045) + wj + wj2 + rj
    js += FT(f".{p}-ck", {"strokeDashoffset": 2400}, {"strokeDashoffset": 0, "duration": .55, "ease": "power2.out", "stagger": .06, "immediateRender": False}, tc)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · al amanecer, lo hallaron en su portón
def s41():
    p = "s41"; d = DUR[p]
    s = BG_LLANO(p, 41, 1230, None, "dawn", ((90, 1.0), (1010, 1.1), (330, .5)), 0, ("#3a4a52", "#161e22"), "#243038", "#8a9ab0", 3, "#f6d9b0", (1260, 1400), sun(p, 540, 1210, 84), "#f6d9b0")
    s += porton(f"{p}g", p, 560, 1580, 1.0) + HOMBRE(f"{p}m", p, 760, 1700, 1.3, "side", "scared", "dawn")
    s += f'<g class="{p}-fk">' + birds(p, 6, 5, 560, 1.0, "#46364a") + '</g>' + scrim(p, 740, 1120, .3, "#1a1018")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + FT(f"#{p}m", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -82, "duration": .01, "ease": "none", "immediateRender": True}, 0) + FT(f".{p}-fk", {"x": 820}, {"x": -700, "y": -40, "duration": d + .6, "ease": "none"}, 0)
    js += FT(f"#{p}m-body", {"y": 0}, {"y": -3, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.2))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · sin voz (el globo vacío)
def s42():
    p = "s42"; d = DUR[p]
    s = BG_LLANO(p, 42, 1230, None, "dawn", ((90, 1.0), (1010, 1.1), (330, .5)), 0, ("#3a4a52", "#161e22"), "#243038", "#8a9ab0", 3, "#f6d9b0", (1260, 1400), sun(p, 860, 1200, 70), "#f6d9b0")
    s += HOMBRE(f"{p}m", p, 480, 1860, 2.6, "front", "scared", "dawn", hat=False) + scrim(p, 740, 1120, .3, "#1a1018")
    gb = globo(690, 640, 330, 190, "…", (-1, 1), 130, "#f4efe6", "#2a2230", f"{p}gb") + f'<path id="{p}-x" d="M610 580 L770 700 M770 580 L610 700" stroke="#c8201a" stroke-width="14" stroke-linecap="round" opacity="0"/>'
    s += f'<g id="{p}-bub">' + gb + '</g>'
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LLJS(p, d) + PBREATH(f"{p}m", d, 5, .6) + TALK(f"{p}m", d, 0, .16) + SHAKE(p, .3, 6, 4, .06)
    js += FT(f"#{p}-bub", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0, "duration": .35, "ease": "back.out(1.6)"}, .1) + FT(f"#{p}-x", {"opacity": 0}, {"opacity": 1, "duration": .15}, .55)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · con las manos arañadas
def s43():
    p = "s43"; d = DUR[p]
    s = BG_LLANO(p, 43, 1230, None, "dawn", ((90, 1.0), (1010, 1.1), (330, .5)), 0, ("#3a4a52", "#161e22"), "#243038", "#8a9ab0", 3, "#f6d9b0", (1260, 1400), sun(p, 200, 1200, 70), "#f6d9b0") + DARK(.3, "#120a10")
    s += manos_ara(f"{p}h", 540, 1280, 2.3, "#b0764f", "#cdbf98")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -12) + LLJS(p, d) + SWING(f"#{p}h-hL", -10, -5, .09, d, 0, "0 0") + SWING(f"#{p}h-hR", 10, 6, .1, d, 0, "0 0")
    js += FT(f".{p}h-sc", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power2.out", "stagger": .08, "immediateRender": False}, .15)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 44 · nunca más salió de noche (la llave gira)
def s44():
    p = "s44"; d = DUR[p]
    s = (f'<defs><linearGradient id="{p}-bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a1210"/><stop offset="1" stop-color="#0a0604"/></linearGradient></defs>'
         f'<rect width="1080" height="1920" fill="url(#{p}-bg)"/>') + "".join(f'<path d="M{k} 0 L{k} 1920" stroke="#000" stroke-opacity=".3" stroke-width="5"/>' for k in range(0, 1080, 110))
    s += defs(p, "interior") + glowc(p, 140, 1000, 520, "#ffb347", .4, 0, "lamp") + glowc(p, 960, 480, 360, "#8aa8ff", .22, 1, "moonb")
    s += f'<rect x="250" y="620" width="580" height="1060" rx="10" fill="#2a1a10"/>'
    for k in range(5): s += f'<rect x="{262 + k * 112}" y="632" width="106" height="1036" fill="{"#5a3a22" if k % 2 else "#68442a"}"/>'
    s += '<rect x="262" y="930" width="556" height="34" fill="#3a2414"/><rect x="262" y="1330" width="556" height="34" fill="#3a2414"/>'
    s += '<circle cx="300" cy="946" r="9" fill="#1a0e08"/><circle cx="300" cy="1346" r="9" fill="#1a0e08"/><circle cx="780" cy="946" r="9" fill="#1a0e08"/><circle cx="780" cy="1346" r="9" fill="#1a0e08"/>'
    s += cerradura(690, 1190, 1.5) + f'<g id="{p}-k"><g transform="translate(690,1176)"><rect x="-8" y="0" width="16" height="118" rx="5" fill="#c9a24a"/><circle cx="0" cy="146" r="46" fill="none" stroke="#c9a24a" stroke-width="18"/><rect x="-28" y="104" width="56" height="10" rx="4" fill="#7a5a1a"/></g></g>'
    tk = round(max(.3, T(p, 13, 16, -.1)), 3)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -20) + FLK(f".{p}-lamp", d, .6, 1, .16, 3) + FT(f"#{p}-k", {"rotation": 0, "svgOrigin": "690 1176"}, {"rotation": -92, "duration": .5, "ease": "power2.inOut", "immediateRender": False}, tk) + SHAKE(p, tk + .5, 9, 4, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 45 · ni volvió a mentirle a su esposa
def s45():
    p = "s45"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#4a2e1c", "#2a1a10", "#1a2448", (780, 560, 220, 300)) + glowc(p, 540, 1380, 560, "#ffb347", .45, 0, "lamp")
    hs, hj = HEARTS(p, 6, 420, 660, 1220, .4, d, 7)
    s += mesita_vela(f"{p}v", p, 540, 1620, 1.2, True) + HOMBRE(f"{p}a", p, 300, 1700, 1.5, "front", "calm", "amber", hat=False) + MUJER_HOGAR(f"{p}b", p, 790, 1700, 1.5, "front", "calm", "amber") + hs
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + FLK(f"#{p}v-fl", d, .75, 1, .13, 4) + FLK(f".{p}-lamp", d, .7, 1, .16, 2) + PBREATH(f"{p}a", d, 4, 1.0) + PBREATH(f"{p}b", d, 4, 1.1) + IDLE(f"{p}a", d, 1.6, 2.4) + IDLE(f"{p}b", d, 1.6, 2.6) + BLINK(f"{p}a", [1.0]) + BLINK(f"{p}b", [1.6]) + hj
    return wrap(p, s, js)

# ---------------------------------------------------------------- 46 · ¿por qué camino vuelves a casa? (la bifurcación)
def s46():
    p = "s46"; d = DUR[p]
    s = BG_LLANO(p, 46, 1180, (140, 780, 80), "llano", ((990, 1.0), (330, .5)), 140) + sendero(p, 1180, 540, 160, 20, 560, cls="snd") + sendero(p, 1180, 540, 920, 20, 560, cls="snd2") + FOGBANK(p, (1260, 1450, 1650), .26)
    s += glowc(p, 540, 1230, 360, "#cfe0ff", .3, 0, "hl") + SY(f"{p}s", p, "front", acol="#e6efff")
    html, css = TITLE2(p, "¿POR QUÉ CAMINO", "VUELVES?", 292, 100, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 540, 1290, .6) + SYIDLE(f"{p}s", d, 2.0, 2.0) + FLOATBOB(f"{p}s", d, 6, 2.0) + TIN(f"#{p}-t", T(p, 14, 2, -.2), d - .55)
    js += FT(f".{p}-hl", {"opacity": .2}, {"opacity": .5, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 47 · sígueme para la próxima leyenda (tarjeta de marca)
def s47():
    p = "s47"; d = DUR[p]
    s = LLROAD(p, 47, (150, 1000, 70), 1250, ((990, 1.0), (330, .5)), 140) + glowc(p, 540, 1480, 420, "#cfe0ff", .25, 0, "hl") + BADGE(p, 540, 654, .36) + RINGS_SVG(p, 540, 1520, 3, "#dfe9ff", "ring", 3)
    s += SY(f"{p}s", p, "front", acol="#e6efff")
    html = (f'<div id="{p}-top"><span>¿POR QUÉ CAMINO VUELVES?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 58, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + LLJS(p, d) + PLACE(f"{p}s", 540, 1500, .5) + SYIDLE(f"{p}s", d, 2.0, 2.0) + FLOATBOB(f"{p}s", d, 6, 2.0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7)
    js += FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += RINGS_JS(p, 540, 1520, 1.0, 3, .8, 2.4, 6, .5, "ring", 2.0)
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



