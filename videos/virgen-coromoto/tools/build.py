#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'La Virgen de Coromoto y el cacique' (9:16, episodio 16, cuarto de Venezuela, registro NO terror: ~95 s, con minihistoria; se renderiza en FHD 1080x1920 con tools/render.sh).  Uso: python3 tools/build.py [--audio] [--force]"""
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
END = round(starts[-1] + D[-1] + 6.8, 2)     # cola de 6,8 s (ep. 16: la voz dura 88,3 s; la tarjeta final se alarga para quedar ≈ 95 s)
def at(l, f=0.0): return starts[l] + D[l] * f


# ------------------------------------------------------------ escenas: (id, línea, fracción)
def W(l, k): return round(WORDS[l][k][1] / D[l], 4)          # fracción de la línea l donde arranca la palabra k
def F(l, k, off=0.0): return round((WORDS[l][k][1] + off) / D[l], 4)   # ... con un desfase en segundos
def AFT(l, off): return round(1 + off / D[l], 4)                 # fracción de la línea l que cae 'off' s después de que termina
def wk(l, w): return next(k for k, x in enumerate(LINES[l].split()) if x.lower().strip('.,…¿?:;').startswith(w))   # índice de la palabra que empieza por w (primera coincidencia)
SCENE_DEF = [("s01",0,0),("s02",0,W(0,6)),                                   # gancho: la Patrona de Venezuela · una imagen del tamaño de una moneda
             ("s03",1,0),("s04",1,W(1,9)),("s05",1,W(1,17)),                # Guanare, llanos de Portuguesa · hacia el año 1652 · vivía Coromoto, cacique cospe
             ("s06",2,0),("s07",2,W(2,10)),("s08",2,W(2,15)),               # cruzando una corriente con su esposa · vio a una mujer · belleza que nunca había visto
             ("s09",3,0),("s10",3,W(3,9)),                                  # les pidió recibir el bautismo · pero el cacique dudó
             ("s11",4,0),("s12",4,W(4,10)),                                 # volvió a su choza · un ocho de septiembre
             ("s13",5,0),("s14",5,W(5,2)),("s15",5,W(5,5)),                 # furioso · quiso agarrarla · desapareció
             ("s16",6,0),("s17",6,W(6,8)),                                  # en su mano, una imagen diminuta · la misma mujer con un niño en brazos
             ("s18",7,0),("s19",7,W(7,6)),                                  # pergamino · corteza
             ("s20",8,0),("s21",8,W(8,6)),("s22",8,W(8,11)),("s23",8,W(8,16)),   # finales distintos · la imagen, una sola · hoy se venera en Guanare · Virgen de Coromoto
             ("s24",9,0),("s25",9,W(9,8)),                                  # cada 8 de septiembre, peregrinos · flores, velas y promesas
             ("s26",10,0),("s27",10,W(10,3)),("s28",10,W(10,10)),("s29",10,W(10,19)),   # MINIHISTORIA · abuela y nieto · estampa del tamaño de una moneda · se fuera lejos
             ("s30",11,0),                                                  # «Abuela, es muy pequeña»
             ("s31",12,0),("s32",12,W(12,10)),                              # le cerró la mano sobre la estampa · «Así empezó todo»
             ("s33",13,0),("s34",13,W(13,7)),                               # años después, lejos de casa · billetera, la encontró
             ("s35",14,0),("s36",14,W(14,7)),("s37",14,W(14,10)),           # entendió · así empezó todo… · así se empieza de nuevo
             ("s38",15,0),                                                  # ¿qué llevarías tú en la mano?
             ("s39",16,0)]                                                  # cierre: Sígueme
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


# =========================================================== AYUDANTES · EP. 16 (La Virgen de Coromoto y el cacique, no terror, FHD)
SEL["alba"] = dict(mt=[("#7a8aa8", 300, "#f6d9b0"), ("#5a7a6a", 200, "#d8d8a0")], hill="#55743a", copa=("#2a4a2a", "#8aaa5a"), gnd=("#7a9444", "#33501f"), fern=("#2a4a22", "#8aaa4a"), wisp="#fff0d0", fog="#f6e8d0")
PAL["alba"] = dict(PAL["dawn"], ground="#6a8a3a")
SEL["dia"] = dict(mt=[("#8ab0c8", 300, "#e8f0e0"), ("#6a9a7a", 200, "#d8e8b8")], hill="#6a9a3a", copa=("#2f5a2a", "#9aca6a"), gnd=("#8aaa4a", "#3a5a24"), fern=("#2a5a22", "#9aca5a"), wisp="#ffffff", fog="#f6f0d8")
PAL["dia"] = PAL["day"]

def LLN(p, pal="alba", seed=3, hz=1180, sun_xy=None, palms=((110, 1400, 1.0), (980, 1420, .85)), grass=True):
    """llanos de Portuguesa: cielo, sol opcional, colinas bajas, suelo, palmas moriche y pasto de primer plano"""
    s = BGS(p, pal, seed, hz, sun_xy, rays_on=bool(sun_xy), canopy=False, ferns=False, mts=False); c = SEL[pal]
    for k, (x, y, sc_) in enumerate(palms): s += palma_moriche(p, x, y, sc_, c["copa"][0], c["copa"][1], "mor", 560, seed + k)
    if grass: s += pasto(p, 1935, seed + 3, 22, c["fern"][0], c["fern"][1], 70, 170)
    return s
def LLNJS(p, d, grass=True): return SJS(p, d, ferns=False, canopy=False, mts=False) + SWAY(f".{p}-mor", 1.3, d, "540 1500") + (SWAY(f".{p}-gr", 1.6, d, "540 1935") if grass else "")

MANTA = ("#efe6d2", "#a8452f")
def CAC(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw): return muisca(i, p, x, y, s, flip, tint, "man", face, state, MANTA, **kw)
def ESPO(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw): return muisca(i, p, x, y, s, flip, tint, "woman", face, state, ("#e8d8b0", "#8a3a2a"), **kw)
def ABU(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw): return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#c9966e", hair="#d8d4cc", shirt="#e8dcc0", skirt="#7a4a5a", flip=flip, tint=tint, old=True, hairstyle="bun", scarf="#a8452f", **kw)
def NIE(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw): return person(i, p, x, y, s, "man", face, state, hat=False, skin="#b07a55", hair="#16100c", shirt="#d9b45a", pants="#3a4a6a", flip=flip, tint=tint, **kw)
def HOM(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw): return person(i, p, x, y, s, "man", face, state, hat=False, skin="#b07a55", hair="#16100c", shirt="#34496e", pants="#25252c", flip=flip, tint=tint, scarf="#a8452f", **kw)

def AURA(p, cx, cy, r, col="#ffe8a0", op=.5, k=0, cls="au"): return glowc(p, cx, cy, r, col, op, k, cls)
def ROTJS(sel, d, deg=60, t0=0): return FT(sel, {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": deg, "duration": d, "ease": "none"}, t0)

def TWINK(p, pts, cls="tw", col="#fff6c0"):
    """destellos de 4 puntas (x, y, escala) con opacidad 0; anímalos con TWJS"""
    return "".join(f'<g transform="translate({x},{y})"><g class="{p}-{cls}" opacity="0"><path d="M0 {-22 * k:.0f} Q3 -3 {22 * k:.0f} 0 Q3 3 0 {22 * k:.0f} Q-3 3 {-22 * k:.0f} 0 Q-3 -3 0 {-22 * k:.0f}Z" fill="{col}"/></g></g>' for (x, y, k) in pts)
def TWJS(p, d, cls="tw", t0=.15, per=1.1, each=.27):
    return FT(f".{p}-{cls}", {"opacity": 0, "scale": .25, "svgOrigin": "0 0"}, {"opacity": 1, "scale": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * 2)) + 1), "stagger": each, "immediateRender": False}, t0)

def CIUDAD(p, seed=5, hz=1330, pal="noche", sun_xy=None):
    """ciudad lejos de casa: cielo nocturno o de amanecer, tres hileras de edificios con ventanas encendidas, calle mojada con reflejos y brillos desenfocados"""
    r = R(seed); noche = pal == "noche"
    s = defs(p, "night" if noche else "dawn") + sky(p, "night" if noche else "dawn")
    if noche: s += stars(p, seed, 40, 700)
    if sun_xy: s += sun(p, *sun_xy)
    lay = [("#1a2342", 150, 420, 90, 150, hz - 20, .35), ("#121a34", 220, 560, 110, 190, hz + 10, .55), ("#0b1126", 300, 720, 130, 220, hz + 50, .8)] if noche else \
          [("#7a6a8a", 150, 420, 90, 150, hz - 20, .2), ("#4a4468", 220, 560, 110, 190, hz + 10, .3), ("#2a2a48", 300, 720, 130, 220, hz + 50, .45)]
    for k, (col, hmin, hmax, wmin, wmax, yb, pw) in enumerate(lay):
        x = -40 + r.randint(-30, 0); g = f'<g class="{p}-bl{k}">'
        while x < 1100:
            w = r.randint(wmin, wmax); h = r.randint(hmin, hmax)
            g += f'<rect x="{x}" y="{yb - h}" width="{w}" height="{h + 60}" fill="{col}"/><rect x="{x}" y="{yb - h}" width="{w}" height="6" fill="#fff" opacity=".07"/>'
            for wy in range(yb - h + 24, yb - 10, 38):
                for wx in range(x + 14, x + w - 22, 30):
                    if r.random() < pw * (.55 if noche else .35): g += f'<rect x="{wx}" y="{wy}" width="14" height="20" fill="{r.choice(["#ffd98a", "#ffcf6e", "#ffe9b0", "#f2b05a"])}" opacity="{r.uniform(.55, .95):.2f}"/>'
            x += w + r.randint(-6, 14)
        s += g + '</g>'
    s += f'<defs><linearGradient id="{p}-st" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{"#1b2038" if noche else "#4a4468"}"/><stop offset="1" stop-color="{"#06080f" if noche else "#1a1a2a"}"/></linearGradient></defs><rect y="{hz + 50}" width="1080" height="{1980 - hz}" fill="url(#{p}-st)"/>'
    for k in range(9): s += f'<ellipse cx="{r.randint(40, 1040)}" cy="{r.randint(hz + 80, 1850)}" rx="{r.randint(30, 90)}" ry="7" fill="{r.choice(["#ffd98a", "#ffcf6e", "#8ab4ff"])}" opacity="{r.uniform(.12, .3):.2f}"/>'
    for k in range(6): s += glowc(p, r.randint(80, 1000), r.randint(hz + 30, hz + 280), r.randint(50, 110), r.choice(["#ffd27a", "#ffb870", "#9ac4ff"]), .3, k % 3, "bk")
    return s
def CIUDADJS(p, d): return FT(f".{p}-bl0", {"x": -14}, {"x": 14, "duration": d, "ease": "none"}, 0) + FT(f".{p}-bl2", {"x": 12}, {"x": -12, "duration": d, "ease": "none"}, 0) + PULSE(f".{p}-bk", d, .55, 1.0)

def CHOZAINT(p, door=True):
    """interior de la choza: paredes de palma, postes, techo en cono con vigas, suelo de tierra y un vano con el atardecer"""
    s = defs(p, "dusk") + f'<defs><linearGradient id="{p}-wl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a0f08"/><stop offset=".6" stop-color="#34200f"/><stop offset="1" stop-color="#4a2e18"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#{p}-wl)"/>'
    r = R(31)
    for row in range(14):
        yy = 330 + row * 78
        for x in range(-20, 1100, 46): s += f'<path d="M{x} {yy} l{r.randint(-8, 8)} 54" stroke="#6a4a24" stroke-width="5" stroke-linecap="round" opacity="{r.uniform(.25, .5):.2f}"/>'
        s += f'<path d="M0 {yy + 58} L1080 {yy + 58}" stroke="#120a05" stroke-width="5" opacity=".5"/>'
    for x in (60, 360, 720, 1020): s += f'<rect x="{x - 26}" y="240" width="52" height="1500" fill="#2a180c"/><rect x="{x - 26}" y="240" width="18" height="1500" fill="#4a2e18" opacity=".5"/>'
    s += '<path d="M0 240 L540 -40 L1080 240 L1080 330 L540 80 L0 330Z" fill="#241408"/>' + "".join(f'<path d="M{k * 135} 330 L540 60" stroke="#3a2412" stroke-width="10" opacity=".75"/>' for k in range(9))
    s += f'<rect y="1560" width="1080" height="400" fill="#2a1a0e"/><rect y="1560" width="1080" height="10" fill="#4a2e18"/>'
    if door: s += f'<path d="M760 1560 L760 900 Q900 800 1040 900 L1040 1560Z" fill="#e89a5a" opacity=".9"/><path d="M760 1560 L760 900 Q900 800 1040 900 L1040 1560Z" fill="none" stroke="#2a180c" stroke-width="14"/>'
    return s

def FLASH(p, t, d=.5, col="#fff6d0", op=.8): return f'<rect class="{p}-fl" width="1080" height="1920" fill="{col}" opacity="0"/>', FT(f".{p}-fl", {"opacity": 0}, {"opacity": op, "duration": .12, "ease": "power2.out", "immediateRender": False}, t) + TO(f".{p}-fl", {"opacity": 0, "duration": d, "ease": "power1.in"}, round(t + .12, 3))
def FLK9(sel, d, lo=.65, per=.13, seed=3): return FLK(sel, d, lo, 1.0, per, seed)

def BIRDJS(p, d, n=5): return FLOCK(p, 0.2, max(3.0, d * .9), n, "flock", -340, 1500, 30, .22)
def PERS(i, d, idle=1.2, per=3.0, blink=(1.0, 3.0), breath=3): return IDLE(i, d if False else d, idle, per) + BLINK(i, list(blink)) + PBREATH(i, d, breath)

# ---- velas (de candela(); ep. 15) y utilidades de este episodio
def CFLICK(i, d, h=70, seed=2, per=.13):
    """vela de candela(): la llama vibra y el brillo parpadea (llama {i}-fl con base en y=-h-6; brillo {i}-lg)"""
    return (FT(f"#{i}-fl", {"scaleY": .86, "scaleX": 1.06, "svgOrigin": f"0 {-h - 6}"}, {"scaleY": 1.16, "scaleX": .92, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "immediateRender": False}, 0)
            + FLK(f"#{i}-lg", d, .55, 1.0, per, seed))

def CON(i, t, h=70, op=1.0):
    """la vela se enciende a t"""
    return (FT(f"#{i}-fl", {"opacity": 0, "scaleY": .1, "svgOrigin": f"0 {-h - 6}"}, {"opacity": op, "scaleY": 1, "duration": .25, "ease": "back.out(2)", "immediateRender": False}, round(t, 3))
            + FT(f"#{i}-lg", {"opacity": 0}, {"opacity": .9, "duration": .4, "ease": "power1.out", "immediateRender": False}, round(t, 3)))

def FORK(p, hz=1290, col="#8a7a58", col2="#a8956a"):
    """bifurcación del camino vista de frente: tronco que sube desde abajo y dos ramales cónicos que se alejan hacia el horizonte (hz)"""
    g = (f'<path d="M300 1990 L410 1660 Q300 1480 184 {hz} L214 {hz} Q430 1470 540 1600 Q650 1470 866 {hz} L896 {hz} Q780 1480 670 1660 L780 1990Z" fill="{col}"/>'
         f'<path d="M430 1990 L470 1700 Q380 1540 214 {hz + 4} L222 {hz + 4} Q430 1520 500 1640 L540 1990Z" fill="{col2}" opacity=".28"/>'
         f'<path d="M540 1990 L560 1700 Q610 1560 780 {hz + 4} L862 {hz + 4} Q700 1540 640 1700 L680 1990Z" fill="#000" opacity=".12"/>')
    return g
# =========================================================== ESCENAS 1–10 · la Patrona, Guanare 1652, Coromoto, la mujer junto a la corriente
# ---------------------------------------------------------------- 1 · la Patrona de Venezuela (gancho)
def s01():
    p = "s01"; d = DUR[p]
    s = LLN(p, "alba", 1, 1200, (860, 760, 92), palms=((90, 1420, 1.0), (1000, 1440, .8)))
    s += AURA(p, 400, 1250, 520, "#ffe8a0", .5, 0, "au") + basilica(p, 400, 1480, .62) + birds(p, 5, 3, 540, .9, "#6a5a4a")
    html, css = TITLE2(p, "LA PATRONA", "DE VENEZUELA", 292, 118, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.16, 0, -30, 0, -40) + LLNJS(p, d) + PULSE(f".{p}-au", d, .6, 1.0) + BIRDJS(p, d, 5) + TIN(f"#{p}-t", .2, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · una imagen del tamaño de una moneda
def s02():
    p = "s02"; d = DUR[p]
    s = defs(p, "dawn") + sky(p, "dawn") + AURA(p, 540, 1500, 660, "#ffe8a0", .55, 0, "au") + rays(p, 540, 1500, 9, "#fff3c9", .2, 100, 1900)
    s += palma(f"{p}h", 470, 1570, 1.5, -4) + estampa(f"{p}e", 450, 1500, .44, 4) + moneda(640, 1560, 1.3) + glowc(p, 450, 1500, 120, "#ffe8a0", .7, 1, "eg")
    s += TWINK(p, [(380, 1380, 1.0), (560, 1420, .8), (660, 1470, 1.1), (330, 1560, .7)])
    html, css = TITLE2(p, "DEL TAMAÑO", "DE UNA MONEDA", 292, 112, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, .8) + TWJS(p, d) + FLOATBOB(f"{p}h", d, 10, 2.6) + TIN(f"#{p}-t", .2, d - .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · Guanare, llanos de Portuguesa
def s03():
    p = "s03"; d = DUR[p]
    s = LLN(p, "alba", 3, 1160, (200, 700, 80), palms=((70, 1380, 1.1), (1010, 1400, .9), (880, 1340, .5)))
    s += scrim(p, 740, 1130, .62, "#2a2440") + church(p, 700, 1290, .9, "#f3ead2", "#c4623c") + house(p, 430, 1300, .6, True, "#efe4cf", "#c4623c") + house(p, 920, 1290, .5, False, "#f3ead2", "#b8553a") + birds(p, 4, 7, 480, .9, "#6a5a4a")
    html, css, jn = NOMBRE(p, "GUANARE", 292, 150, "#ffe08a", T(p, 1, 3, -.15), d - .5)
    js = CAM(p, 1.0, 1.14, 0, -20, 0, -30) + LLNJS(p, d) + BIRDJS(p, d, 4) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · hacia el año 1652: el poblado cospe
def s04():
    p = "s04"; d = DUR[p]
    s = LLN(p, "alba", 4, 1180, (860, 680, 86), palms=((60, 1400, .9), (1020, 1410, .8)))
    s += rancho(p, 300, 1430, .85, True) + rancho(p, 770, 1400, .75, False) + fogata("fg", p, 540, 1650, .8) + AURA(p, 540, 1560, 300, "#ffb870", .4, 1, "fa")
    s += CAC(f"{p}c", p, 190, 1740, .95, "front", "calm", "dawn") + ESPO(f"{p}e", p, 890, 1730, .9, "front", "calm", "dawn", -1)
    html, css, jn = NOMBRE(p, "1652", 292, 190, "#ffe08a", T(p, 1, 11, -.2), d - .5)
    js = CAM(p, 1.0, 1.12, 0, -10, 0, -20) + LLNJS(p, d) + FLAMES("fg", d) + FLK9(f".{p}-fa", d, .6, .13, 4) + PERS(f"{p}c", d, 1.2, 3.0, (1.2, 3.0)) + PERS(f"{p}e", d, 1.4, 2.8, (.8, 2.6)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · vivía Coromoto, cacique del pueblo cospe
def s05():
    p = "s05"; d = DUR[p]
    s = LLN(p, "alba", 5, 1200, (190, 800, 70), palms=((70, 1420, 1.0), (1000, 1430, .9))) + AURA(p, 540, 1330, 420, "#ffe8a0", .45, 0, "au")
    s += CAC(f"{p}c", p, 540, 2010, 2.5, "front", "calm", "dawn")
    html, css = TITLE2(p, "COROMOTO", "CACIQUE COSPE", 292, 118, "#ffe08a", "#f6f1de")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + LLNJS(p, d) + PULSE(f".{p}-au", d, .6, 1.0) + IDLE(f"{p}c", d, 1.0, 3.2) + BLINK(f"{p}c", [1.3, 3.1]) + PBREATH(f"{p}c", d, 3) + TIN(f"#{p}-t", .25, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · cruzando una corriente con su esposa
def s06():
    p = "s06"; d = DUR[p]
    s = LLN(p, "alba", 6, 1130, (830, 650, 80), palms=((90, 1330, .8), (1000, 1340, .7)), grass=False) + river(p, 1250, "#3a7a8a", "#9ad8c8", 540, 300, "#fff3c9", "#e8f6e0")
    s += rocks(150, 1700, 1.6, "#6a7a6a", "#9aaa8a") + rocks(930, 1730, 1.4, "#6a7a6a", "#9aaa8a")
    s += MV(f"{p}c", CAC(f"{p}c", p, 0, 0, 1.0, "side", "calm", "dawn")) + MV(f"{p}e", ESPO(f"{p}e", p, 0, 0, 1.0, "side", "calm", "dawn"))
    s += f'<rect y="1600" width="1080" height="260" fill="#4a9aa8" opacity=".42"/><path d="M0 1640 Q270 1620 540 1640 T1080 1640" stroke="#e8f6e0" stroke-width="4" fill="none" opacity=".5" class="{p}-waves"/>'
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -16) + LLNJS(p, d, False) + SHIM(p) + MOVE(f"{p}c", 260, 700, .1, d, 1670, 1670, 1.3, 1.3) + STEP(f"{p}c", .1, d, .7, 14, ("aL", "aR"), 5)
    js += MOVE(f"{p}e", 90, 560, .1, d, 1690, 1690, 1.2, 1.2) + STEP(f"{p}e", .1, d, .7, 14, ("aL", "aR"), 5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · vio a una mujer (al otro lado del agua)
def s07():
    p = "s07"; d = DUR[p]
    s = LLN(p, "alba", 7, 1130, (200, 640, 80), palms=((90, 1330, .8), (1000, 1340, .7)), grass=False) + river(p, 1250, "#3a7a8a", "#9ad8c8", 540, 300, "#fff3c9", "#e8f6e0")
    s += AURA(p, 700, 1230, 330, "#ffe8a0", .7, 0, "au") + f'<g id="{p}-vg" opacity="0">' + virgen(f"{p}v", p, 700, 1330, .72, 1, None, "front", "calm", True, .5) + '</g>'
    s += CAC(f"{p}c", p, 230, 1770, 1.35, "side", "calm", "dawn") + ESPO(f"{p}e", p, 420, 1790, 1.25, "side", "calm", "dawn")
    s += TWINK(p, [(600, 1130, 1.1), (800, 1180, .9), (740, 1050, 1.0), (560, 1260, .7)])
    js = CAM(p, 1.0, 1.16, 0, -40, 0, -20) + LLNJS(p, d, False) + SHIM(p) + FT(f"#{p}-vg", {"opacity": 0}, {"opacity": .96, "duration": .9, "ease": "sine.inOut"}, .15) + FT(f".{p}-au", {"opacity": 0}, {"opacity": 1, "duration": .9}, .15) + PULSE(f".{p}-au", d, .6, 1.0)
    js += ROTJS(f"#{p}v-halo", d, 50) + TWJS(p, d) + PERS(f"{p}c", d, 1.0, 3.0, (1.0, 2.8)) + PERS(f"{p}e", d, 1.2, 2.8, (.7, 2.4))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · una belleza que nunca había visto
def s08():
    p = "s08"; d = DUR[p]
    s = defs(p, "dawn") + sky(p, "dawn") + AURA(p, 540, 1260, 700, "#ffe8a0", .6, 0, "au") + rays(p, 540, 1260, 11, "#fff3c9", .22, 110, 1900)
    s += virgen(f"{p}v", p, 540, 2020, 2.6, 1, None, "front", "calm", True, .5) + TWINK(p, [(200, 1180, 1.3), (880, 1100, 1.1), (160, 1500, .9), (930, 1480, 1.2), (330, 1000, .8), (760, 1020, 1.0)])
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .65, 1.0) + ROTJS(f"#{p}v-halo", d, 40) + TWJS(p, d) + IDLE(f"{p}v", d, .8, 3.4) + BLINK(f"{p}v", [1.4]) + PBREATH(f"{p}v", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · ella les pidió que fueran a recibir el bautismo
def s09():
    p = "s09"; d = DUR[p]
    s = LLN(p, "alba", 9, 1180, (870, 700, 78), palms=((60, 1390, .9), (1020, 1410, .8)))
    s += church(p, 770, 1290, .85, "#f3ead2", "#c4623c") + AURA(p, 300, 1450, 360, "#ffe8a0", .55, 0, "au")
    s += virgen(f"{p}v", p, 300, 1740, 1.6, 1, None, "front", "calm", True, .5) + CAC(f"{p}c", p, 740, 1780, 1.15, "side", "calm", "dawn", -1) + ESPO(f"{p}e", p, 900, 1790, 1.05, "side", "calm", "dawn", -1)
    html, css, jn = NOMBRE(p, "EL BAUTISMO", 292, 128, "#ffe08a", T(p, 3, 6, -.2), d - .5)
    js = CAM(p, 1.0, 1.12, 0, -20, 0, -20) + LLNJS(p, d) + PULSE(f".{p}-au", d, .6, 1.0) + ROTJS(f"#{p}v-halo", d, 40) + PERS(f"{p}v", d, .8, 3.0, (1.6,)) + PERS(f"{p}c", d, 1.0, 3.0, (1.1,)) + PERS(f"{p}e", d, 1.2, 2.8, (.8,))
    js += FT(f"#{p}v-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -70, "duration": .7, "ease": "power2.out"}, .3) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 10 · pero el cacique dudó
def s10():
    p = "s10"; d = DUR[p]
    s = LLN(p, "dusk", 10, 1200, (190, 800, 70), palms=((70, 1420, 1.0), (1000, 1430, .9))) + AURA(p, 840, 1350, 300, "#ffe8a0", .45, 0, "au")
    s += CAC(f"{p}c", p, 500, 2010, 2.5, "front", "calm", "dusk")
    html, css, jn = NOMBRE(p, "DUDÓ…", 292, 150, "#ffe08a", .3, d - .45)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + LLNJS(p, d) + FT(f".{p}-au", {"opacity": .9}, {"opacity": 0.15, "duration": d * .8, "ease": "sine.inOut"}, .2) + IDLE(f"{p}c", d, 2.2, 2.4) + BLINK(f"{p}c", [1.0, 2.2]) + PBREATH(f"{p}c", d, 3) + jn
    return wrap(p, s, js, html, css)

# =========================================================== ESCENAS 11–25 · la segunda aparición, la imagen, las versiones, Guanare hoy
# ---------------------------------------------------------------- 11 · la mujer volvió a presentarse en su choza
def s11():
    p = "s11"; d = DUR[p]
    s = LLN(p, "dusk", 11, 1190, (900, 800, 70), palms=((60, 1420, 1.0), (1020, 1430, .85)))
    s += scrim(p, 760, 1110, .3, "#1c1424")
    s += rancho(p, 300, 1460, 1.05, True) + fogata("fg", p, 700, 1810, .62, True, 220) + AURA(p, 700, 1710, 260, "#ffb870", .4, 1, "fa")
    s += CAC(f"{p}c", p, 500, 1760, 1.0, "front", "calm", "dusk") + ESPO(f"{p}e", p, 600, 1770, .95, "front", "calm", "dusk", -1)
    s += f'<g id="{p}-aw" opacity="0">' + AURA(p, 900, 1450, 400, "#ffe8a0", .8, 0, "au") + '</g>' + MV(f"{p}v", virgen(f"{p}v", p, 0, 0, 1.0, 1, None, "front", "calm", True, .5))
    html, css, jn = NOMBRE(p, "VOLVIÓ", 292, 160, "#ffe08a", max(.3, T(p, 4, 3, -.2)), d - .5)
    t0 = T(p, 4, 5, -.2)
    js = CAM(p, 1.0, 1.12, 0, -20, 0, -24) + LLNJS(p, d) + FLAMES("fg", d) + FLK9(f".{p}-fa", d, .6, .13, 4) + PERS(f"{p}c", d, 1.2, 3.0, (1.2, 3.0)) + PERS(f"{p}e", d, 1.4, 2.8, (.8, 2.6)) + jn
    js += MOVE(f"{p}v", 1010, 900, t0, t0 + 1.3, 1745, 1745, 1.3, 1.3, "power2.out") + FT(f"#{p}v-mv", {"opacity": 0}, {"opacity": 1, "duration": .9, "ease": "sine.inOut"}, t0)
    js += FT(f"#{p}-aw", {"opacity": 0}, {"opacity": 1, "duration": 1.0, "ease": "sine.inOut"}, t0) + PULSE(f".{p}-au", d, .7, 1.0) + ROTJS(f"#{p}v-halo", d, 40) + PERS(f"{p}v", d, .8, 3.0, (1.3,))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 12 · un ocho de septiembre (dentro de la choza)
def s12():
    p = "s12"; d = DUR[p]
    s = CHOZAINT(p, True) + glowc(p, 900, 1250, 460, "#ffe8a0", .85, 0, "au")
    s += virgen(f"{p}v", p, 900, 1575, 1.25, 1, None, "front", "calm", True, .5) + CAC(f"{p}c", p, 300, 1720, 1.45, "side", "calm", "dusk")
    html, css, jn = NOMBRE(p, "8 DE SEPTIEMBRE", 292, 104, "#ffe08a", .15, d - .45)
    js = CAM(p, 1.0, 1.12, 0, -20, 0, -24) + PULSE(f".{p}-au", d, .65, 1.0) + ROTJS(f"#{p}v-halo", d, 40) + PERS(f"{p}v", d, .8, 3.0, (1.2,)) + PERS(f"{p}c", d, 1.0, 3.0, (1.0,)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 13 · furioso
def s13():
    p = "s13"; d = DUR[p]
    s = CHOZAINT(p, False) + glowc(p, 540, 1350, 640, "#ff6a3a", .45, 0, "au") + DARK(.12)
    s += CAC(f"{p}c", p, 540, 2010, 2.5, "front", "angry", "dusk")
    html, css, jn = NOMBRE(p, "FURIOSO", 292, 170, "#ff9a6a", .1, d - .35)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + SHAKE(p, .3, 10, 8, .05) + PULSE(f".{p}-au", d, .6, 1.0) + IDLE(f"{p}c", d, 1.4, 1.2) + PBREATH(f"{p}c", d, 4, .5) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · él quiso agarrarla…
def s14():
    p = "s14"; d = DUR[p]
    s = CHOZAINT(p, True) + glowc(p, 900, 1250, 460, "#ffe8a0", .85, 0, "au") + virgen(f"{p}v", p, 900, 1575, 1.25, 1, None, "front", "calm", True, .5)
    s += MV(f"{p}c", CAC(f"{p}c", p, 0, 0, 1.0, "side", "angry", "dusk"))
    js = CAM(p, 1.0, 1.14, 0, -20, 0, -24) + PULSE(f".{p}-au", d, .65, 1.0) + ROTJS(f"#{p}v-halo", d, 40) + PERS(f"{p}v", d, .8, 3.0, (1.2,))
    js += MOVE(f"{p}c", 210, 470, .1, d - .15, 1720, 1720, 1.45, 1.45, "power2.in") + STEP(f"{p}c", .1, d - .15, .5, 14, ("aL",), 4)
    js += FT(f"#{p}c-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -95, "duration": .5, "ease": "power2.out"}, .15) + FT(f"#{p}v-body", {"x": 0}, {"x": 16, "duration": d - .4, "ease": "sine.inOut"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · y ella desapareció
def s15():
    p = "s15"; d = DUR[p]
    fl_svg, fl_js = FLASH(p, .15, .7, "#fff6d0", .9)
    s = CHOZAINT(p, True) + f'<g id="{p}-aw">' + glowc(p, 900, 1250, 460, "#ffe8a0", .85, 0, "au") + '</g>' + f'<g id="{p}-vg">' + virgen(f"{p}v", p, 900, 1575, 1.25, 1, None, "front", "calm", True, .5) + '</g>'
    s += CAC(f"{p}c", p, 470, 1720, 1.45, "side", "surprised", "dusk") + TWINK(p, [(850, 1380, 1.2), (930, 1270, 1.0), (880, 1500, .9), (960, 1450, 1.1), (820, 1260, .8)]) + fl_svg
    html, css, jn = NOMBRE(p, "DESAPARECIÓ", 292, 130, "#ffe08a", max(.3, T(p, 5, 6, -.2)), d - .5)
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -20) + ARMS(f"{p}c", 0, -95) + fl_js + jn
    js += FT(f"#{p}-vg", {"opacity": 1}, {"opacity": 0, "duration": .45, "ease": "power2.in"}, .2) + FT(f"#{p}-aw", {"opacity": 1}, {"opacity": 0, "duration": .8, "ease": "power1.in"}, .25)
    js += FT(f".{p}-tw", {"opacity": 0, "scale": .3, "y": 0, "svgOrigin": "0 0"}, {"opacity": 1, "scale": 1.2, "y": -90, "duration": .9, "ease": "sine.out", "stagger": .12, "immediateRender": False}, .3)
    js += IDLE(f"{p}c", d, 1.2, 2.4) + BLINK(f"{p}c", [1.2])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 16 · en su mano solo quedó una imagen diminuta
def s16():
    p = "s16"; d = DUR[p]
    s = CHOZAINT(p, False) + glowc(p, 540, 1540, 620, "#ffd98a", .5, 0, "au")
    s += palma(f"{p}h", 540, 1790, 2.3, -3, "#b9825a", "#8a5a3a") + estampa(f"{p}e", 508, 1680, .62, 3) + glowc(p, 508, 1680, 170, "#ffe8a0", .7, 1, "eg")
    s += TWINK(p, [(380, 1380, 1.0), (640, 1330, .9), (700, 1560, 1.0), (330, 1620, .7), (560, 1240, .8)])
    html, css = TITLE2(p, "UNA IMAGEN", "DIMINUTA", 292, 118, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, .8) + TWJS(p, d) + FLOATBOB(f"{p}h", d, 8, 2.6) + FLOATBOB(f"{p}e", d, 8, 2.6) + TIN(f"#{p}-t", .2, d - .5)
    js += FT(f"#{p}e", {"opacity": 0, "scale": .2, "svgOrigin": "0 0"}, {"opacity": 1, "scale": 1, "duration": .7, "ease": "back.out(1.6)", "immediateRender": True}, .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 17 · la misma mujer, con un niño en brazos
def s17():
    p = "s17"; d = DUR[p]
    s = defs(p, "dawn") + sky(p, "dawn") + glowc(p, 540, 1400, 700, "#ffe8a0", .55, 0, "au") + rays(p, 540, 1400, 11, "#fff3c9", .24, 110, 1900)
    s += f'<g transform="translate(540,1400)">{halo_rayos(f"{p}h", 330, 16, "#ffe8a0", .45)}</g>' + estampa(f"{p}e", 540, 1400, 3.0, 0) + glowc(p, 540, 1400, 300, "#ffe8a0", .45, 1, "eg")
    s += TWINK(p, [(210, 1180, 1.4), (880, 1130, 1.2), (160, 1560, 1.0), (940, 1600, 1.3), (330, 1000, .9), (780, 1030, 1.0)])
    html, css = TITLE2(p, "LA MISMA", "MUJER", 292, 130, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .65, 1.0) + PULSE(f".{p}-eg", d, .5, .9) + ROTJS(f"#{p}h-halo", d, 40) + TWJS(p, d) + TIN(f"#{p}-t", .25, d - .5)
    js += FT(f"#{p}e", {"opacity": 0, "scale": .55, "svgOrigin": "0 0"}, {"opacity": 1, "scale": 1, "duration": .8, "ease": "power2.out"}, .05) + FLOATBOB(f"{p}e", d, 8, 2.8, .8)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · unos dicen que en un pergamino
def s18():
    p = "s18"; d = DUR[p]
    s = LLN(p, "dusk", 18, 1220, (180, 700, 70), palms=((70, 1440, 1.0), (1010, 1450, .9))) + scrim(p, 760, 1100, .3, "#1c1424") + AURA(p, 540, 1440, 560, "#ffe8a0", .5, 0, "au")
    s += pergamino(f"{p}g", 540, 1450, 1.35, -3) + glowc(p, 540, 1450, 210, "#ffe8a0", .5, 1, "eg")
    html, css, jn = NOMBRE(p, "PERGAMINO", 292, 150, "#ffe08a", max(.3, T(p, 7, 5, -.25)), d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -18) + LLNJS(p, d) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, .9) + SWING(f"#{p}g", -3, 3, 2.4, d) + FLOATBOB(f"{p}g", d, 8, 2.4) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 19 · otros, en corteza
def s19():
    p = "s19"; d = DUR[p]
    s = BGS(p, "selva", 19, 1180) + DARK(.32) + scrim(p, 760, 1100, .3, "#0a1c10") + AURA(p, 540, 1450, 520, "#ffe8a0", .45, 0, "au")
    s += corteza(f"{p}g", 540, 1450, 1.5, 3) + glowc(p, 540, 1450, 210, "#ffe8a0", .45, 1, "eg")
    html, css, jn = NOMBRE(p, "CORTEZA", 292, 160, "#ffe08a", max(.6, T(p, 7, 8, -.2)), None)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -18) + SJS(p, d) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, .9) + SWING(f"#{p}g", 3, -3, 2.4, d) + FLOATBOB(f"{p}g", d, 8, 2.4) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · del cacique se cuentan finales distintos
def s20():
    p = "s20"; d = DUR[p]
    s = LLN(p, "dusk", 20, 1240, (190, 760, 70), palms=((70, 1400, 1.0), (1010, 1410, .9)), grass=False) + FORK(p, 1290)
    s += AURA(p, 200, 1290, 200, "#ffe8a0", .7, 0, "au") + AURA(p, 880, 1290, 200, "#9a8aff", .5, 1, "av")
    s += CAC(f"{p}c", p, 540, 1880, 1.25, "back", "calm", "dusk")
    html, css = TITLE2(p, "FINALES", "DISTINTOS", 292, 130, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + LLNJS(p, d, False) + PULSE(f".{p}-au", d, .5, 1.0) + PULSE(f".{p}-av", d, .4, 1.1) + IDLE(f"{p}c", d, 3.0, 2.6) + PBREATH(f"{p}c", d, 3) + TIN(f"#{p}-t", T(p, 8, 4, -.3), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · de la imagen, uno solo
def s21():
    p = "s21"; d = DUR[p]
    s = defs(p, "night") + sky(p) + stars(p, 21, 70, 900) + glowc(p, 540, 1400, 640, "#ffe8a0", .5, 0, "au")
    s += f'<g transform="translate(540,1400)">{halo_rayos(f"{p}h", 300, 16, "#ffe8a0", .4)}</g>'
    s += pergamino(f"{p}pg", 280, 1400, .7, -6) + corteza(f"{p}ct", 800, 1400, .55, 6) + estampa(f"{p}e", 540, 1400, 2.5, 0) + glowc(p, 540, 1400, 260, "#ffe8a0", .45, 1, "eg")
    s += TWINK(p, [(220, 1180, 1.3), (860, 1140, 1.1), (180, 1620, 1.0), (920, 1620, 1.2), (540, 1100, .9)])
    html, css, jn = NOMBRE(p, "UNO SOLO", 292, 150, "#ffe08a", max(.3, T(p, 8, 9, -.3)), d - .45)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .65, 1.0) + PULSE(f".{p}-eg", d, .5, .9) + ROTJS(f"#{p}h-halo", d, 40) + TWJS(p, d) + jn
    js += FT(f"#{p}pg", {"x": 0, "opacity": .85}, {"x": 190, "opacity": 0, "duration": 1.2, "ease": "power2.in"}, .2) + FT(f"#{p}ct", {"x": 0, "opacity": .85}, {"x": -190, "opacity": 0, "duration": 1.2, "ease": "power2.in"}, .2)
    js += FT(f"#{p}e", {"scale": .8, "svgOrigin": "0 0"}, {"scale": 1, "duration": 1.2, "ease": "power2.out"}, .2) + FLOATBOB(f"{p}e", d, 8, 2.6, 1.3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 22 · hoy se venera en Guanare
def s22():
    p = "s22"; d = DUR[p]
    s = LLN(p, "alba", 22, 1290, (880, 700, 78), palms=((60, 1500, 1.1), (1020, 1520, .95)))
    s += AURA(p, 540, 1380, 560, "#ffe8a0", .5, 0, "au") + basilica(p, 540, 1690, 1.05) + birds(p, 5, 9, 620, .9, "#6a5a4a")
    html, css, jn = NOMBRE(p, "EN GUANARE", 292, 140, "#ffe08a", .2, d - .45)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + LLNJS(p, d) + PULSE(f".{p}-au", d, .6, 1.0) + BIRDJS(p, d, 5) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 23 · como la Virgen de Coromoto
def s23():
    p = "s23"; d = DUR[p]
    s = defs(p, "dawn") + sky(p, "dawn") + glowc(p, 540, 1330, 720, "#ffe8a0", .6, 0, "au") + rays(p, 540, 1330, 11, "#fff3c9", .22, 110, 1900)
    s += virgen(f"{p}v", p, 540, 1900, 1.8, 1, None, "front", "calm", True, .5) + TWINK(p, [(210, 1180, 1.3), (870, 1120, 1.1), (150, 1520, .9), (940, 1480, 1.2), (330, 1020, .8), (760, 1040, 1.0)])
    html, css = TITLE2(p, "VIRGEN DE", "COROMOTO", 292, 130, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .65, 1.0) + ROTJS(f"#{p}v-halo", d, 40) + TWJS(p, d) + PERS(f"{p}v", d, .8, 3.0, (1.4,)) + TIN(f"#{p}-t", .15, d - .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · cada ocho de septiembre, miles de peregrinos llegan
def s24():
    p = "s24"; d = DUR[p]
    s = LLN(p, "alba", 24, 1210, (900, 800, 80), palms=((50, 1440, 1.0), (1030, 1450, .9)), grass=False)
    s += AURA(p, 540, 1300, 520, "#ffe8a0", .45, 0, "au") + basilica(p, 540, 1480, .66)
    s += '<g class="s24-pwa">' + peregrinos(p, 1590, 10, 24, .62, "#3a2a22", "#ffd9a0", "pl", -30, 1110, .15, 2) + '</g>'
    s += '<g class="s24-pwb">' + peregrinos(p, 1850, 7, 25, 1.15, "#2a1c16", "#ffd9a0", "pl", -30, 1110, .12, 2) + '</g>'
    html, css = TITLE2(p, "MILES DE", "PEREGRINOS", 292, 124, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.12, 0, -20, 0, -24) + LLNJS(p, d, False) + PULSE(f".{p}-au", d, .6, 1.0) + PEREGJS(p, d) + TIN(f"#{p}-t", max(.4, T(p, 9, 4, -.3)), d - .5)
    js += FT(f".{p}-pwa", {"x": -40}, {"x": 40, "duration": d, "ease": "none"}, 0) + FT(f".{p}-pwb", {"x": 60}, {"x": -60, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 25 · llegan con flores, velas y promesas
def s25():
    p = "s25"; d = DUR[p]
    s = defs(p, "dawn") + sky(p, "dawn") + AURA(p, 540, 1300, 700, "#ffb870", .5, 0, "au") + basilica(p, 540, 1400, .66, True, "#e8dcc0", "#b8553a") + DARK(.25)
    s += '<rect y="1400" width="1080" height="560" fill="#4a4036"/><rect y="1400" width="1080" height="14" fill="#8a7a62"/><rect y="1560" width="1080" height="10" fill="#2a2520" opacity=".6"/><rect y="1730" width="1080" height="12" fill="#2a2520" opacity=".6"/>'
    back = [(110, 1560, 1.2, 60), (300, 1575, 1.3, 70), (480, 1560, 1.1, 50), (660, 1578, 1.3, 70), (850, 1562, 1.2, 60), (990, 1575, 1.1, 60)]
    front = [(160, 1760, 2.0, 70), (380, 1790, 2.3, 90), (600, 1750, 1.9, 60), (800, 1795, 2.4, 100), (960, 1760, 1.9, 70)]
    cs = back + front
    for k, (x, y, sc_, h) in enumerate(cs): s += candela(f"{p}c{k}", p, x, y, sc_, True, h, "#efe3c0", True, 170)
    s += ramo(480, 1900, 1.6, 5, -8, 11) + ramo(700, 1905, 1.6, 7, 8, 11)
    s += glowc(p, 540, 1650, 520, "#ffb870", .35, 1, "wg")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .6, 1.0) + FLK(f".{p}-wg", d, .5, 1.0, .15, 6)
    for k, (x, y, sc_, h) in enumerate(cs): js += CFLICK(f"{p}c{k}", d, h, k + 2, .12 + k * .01) + FT(f"#{p}c{k}-fl", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power1.out"}, round(.2 + k * .28, 3))
    return wrap(p, s, js)
# =========================================================== ESCENAS 26–37 · MINIHISTORIA: la abuela de Portuguesa, el nieto y la estampa (luz ámbar)
# ---------------------------------------------------------------- 26 · tarjeta MINIHISTORIA
def s26():
    p = "s26"; d = DUR[p]
    s = BG_AMB(p, 26, (900, 760, 70), horizon=1250) + DARK(.18) + glowc(p, 540, 1300, 420, "#ffcf7a", .5, 1, "gl")
    s += RINGS_SVG(p, 540, 1380, 3, "#ffe0a0", "ring", 3) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LLJS(p, d) + FIRE(p, 10, d) + RINGS_JS(p, 540, 1380, .1, 3, .3, 1.0, 5, .5, "ring", 1.8)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · una abuela de Portuguesa le dio a su nieto…
def s27():
    p = "s27"; d = DUR[p]
    s = BG_AMB(p, 27, (880, 700, 70), palms=((60, .9), (1020, 1.0), (330, .45)), horizon=1260) + finca("fz", p, 780, 1440, 1.0, True, "#e4d4b2", "#7a3a22", "#4a6480", "#4a2e1c", 3, "#ffb347")
    s += ABU(f"{p}a", p, 330, 1740, 1.5, "side", "calm", "amber") + NIE(f"{p}n", p, 660, 1750, 1.5, "side", "calm", "amber", -1)
    s += glowc(p, 500, 1470, 200, "#ffe8a0", .7, 0, "eg") + estampa(f"{p}e", 500, 1470, .36, 4)
    html, css, jn = NOMBRE(p, "PORTUGUESA", 292, 140, "#ffd27a", max(.2, T(p, 10, 3, -.25)), d - .5)
    js = CAM(p, 1.0, 1.14, 0, -20, 0, -24) + LLJS(p, d) + FIRE(p, 10, d) + FLK("#fz-in", d, .5, 1.0, .15, 4) + PERS(f"{p}a", d, 1.0, 3.0, (1.2,)) + PERS(f"{p}n", d, 1.2, 2.8, (.8,)) + jn
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -75, "duration": .6, "ease": "power2.out"}, .45) + PULSE(f".{p}-eg", d, .5, .8)
    js += FT(f"#{p}e", {"opacity": 0, "scale": .3, "svgOrigin": "0 0"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "back.out(1.8)"}, .8)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · una estampa del tamaño de una moneda
def s28():
    p = "s28"; d = DUR[p]
    s = CHOZAINT(p, False) + glowc(p, 540, 1560, 620, "#ffb347", .5, 0, "au")
    s += palma(f"{p}h", 540, 1800, 2.3, 3, "#c9966e", "#a07050") + estampa(f"{p}e", 510, 1690, .55, 3) + glowc(p, 510, 1690, 160, "#ffe8a0", .7, 1, "eg") + f'<g class="{p}-co">' + moneda(830, 1640, 1.7, 14) + '</g>' + glowc(p, 830, 1640, 90, "#ffd27a", .5, 2, "cg")
    s += TWINK(p, [(400, 1400, 1.0), (680, 1360, .9), (760, 1560, 1.0), (330, 1650, .7)], "tw", "#ffe8a0")
    html, css, jn = NOMBRE(p, "UNA ESTAMPA", 292, 130, "#ffd27a", .2, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, .8) + TWJS(p, d) + FLOATBOB(f"{p}h", d, 8, 2.6) + FLOATBOB(f"{p}e", d, 8, 2.6) + jn
    js += FT(f".{p}-co", {"opacity": 0, "scale": .3, "svgOrigin": "830 1640"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "back.out(1.6)"}, max(.4, T(p, 10, 15, -.2)))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · antes de que se fuera lejos a trabajar
BUNDLE = ('<g transform="translate(0,-168)"><rect x="-46" y="-42" width="92" height="96" rx="20" fill="#7a4a2a"/><path d="M-46 -14 Q0 12 46 -14" stroke="#4a2a14" stroke-width="5" fill="none"/>'
          '<rect x="-12" y="-52" width="24" height="16" rx="6" fill="#4a2a14"/></g>')
def s29():
    p = "s29"; d = DUR[p]
    s = BG_AMB(p, 29, (900, 650, 70), horizon=1250) + sendero(p, 1250, 540, 540, 16, 1000, "#4a3320", "#5e4430", "#8a6a44")
    s += ABU(f"{p}a", p, 190, 1650, .9, "side", "calm", "amber") + MV(f"{p}n", NIE(f"{p}n", p, 0, 0, 1.0, "back", "calm", "amber", bext=BUNDLE))
    html, css, jn = NOMBRE(p, "LEJOS", 292, 170, "#ffd27a", max(.3, T(p, 10, 21, -.3)), None)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + LLJS(p, d) + FIRE(p, 10, d) + PERS(f"{p}a", d, .8, 3.0, (1.5,)) + SWING(f"#{p}a-aR", -150, -122, .45, d, 0) + jn
    js += MOVE(f"{p}n", 560, 560, .05, d, 1860, 1500, 1.45, .8, "none") + STEP(f"{p}n", .05, d, .6, 16, ("aL", "aR"), 5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · él sonrió: «Abuela, es muy pequeña.»
def s30():
    p = "s30"; d = DUR[p]
    s = BG_AMB(p, 30, (890, 780, 70), horizon=1250) + DARK(.12) + glowc(p, 540, 1330, 560, "#ffcf7a", .5, 1, "gl")
    s += NIE(f"{p}n", p, 540, 1990, 2.4, "front", "laugh", "amber")
    html, css, jn = NOMBRE(p, "MUY PEQUEÑA", 292, 140, "#ffd27a", max(.3, T(p, 11, 3, -.2)), d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + LLJS(p, d) + FIRE(p, 10, d) + FLK(f".{p}-gl", d, .6, 1.0, .16, 3) + IDLE(f"{p}n", d, 1.6, 2.4) + BLINK(f"{p}n", [1.2, 2.6]) + PBREATH(f"{p}n", d, 3) + TALK(f"{p}n", d, .6, .3) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · ella le cerró la mano sobre la estampa
def s31():
    p = "s31"; d = DUR[p]
    s = CHOZAINT(p, False) + glowc(p, 540, 1560, 620, "#ffb347", .5, 0, "au")
    s += palma(f"{p}h", 540, 1800, 2.3, 0, "#b07a55", "#8a5a3a") + glowc(p, 510, 1690, 170, "#ffe8a0", .7, 1, "eg") + estampa(f"{p}e", 510, 1690, .62, 3)
    s += palma(f"{p}o", 560, 1180, 2.3, 180, "#c9966e", "#a07050")
    s += TWINK(p, [(360, 1420, 1.0), (730, 1380, .9), (780, 1620, 1.0), (330, 1700, .7)], "tw", "#ffe8a0")
    html, css, jn = NOMBRE(p, "LE CERRÓ LA MANO", 292, 100, "#ffd27a", .25, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, .8) + TWJS(p, d) + jn
    js += FT(f"#{p}o", {"y": -700}, {"y": 0, "duration": 1.0, "ease": "power2.inOut"}, .35)
    js += FT(f"#{p}o-fing", {"scaleY": 1, "svgOrigin": "0 -108"}, {"scaleY": .55, "duration": .6, "ease": "power2.inOut"}, 1.5) + FT(f"#{p}o-thumb", {"rotation": -48, "svgOrigin": "-60 -60"}, {"rotation": -10, "duration": .6, "ease": "power2.inOut"}, 1.5)
    js += FT(f".{p}-eg", {"opacity": .7}, {"opacity": .15, "duration": .7, "ease": "power1.in"}, 1.3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 32 · y le dijo: «Así empezó todo.»
def s32():
    p = "s32"; d = DUR[p]
    s = BG_AMB(p, 32, (150, 760, 70), horizon=1250) + DARK(.12) + glowc(p, 540, 1330, 560, "#ffcf7a", .5, 1, "gl")
    s += ABU(f"{p}a", p, 540, 1990, 2.4, "front", "calm", "amber")
    html, css = TITLE2(p, "ASÍ EMPEZÓ", "TODO", 292, 130, "#f6f1de", "#ffd27a")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + LLJS(p, d) + FIRE(p, 10, d) + FLK(f".{p}-gl", d, .6, 1.0, .16, 5) + IDLE(f"{p}a", d, 1.4, 2.6) + BLINK(f"{p}a", [1.5, 2.8]) + PBREATH(f"{p}a", d, 3) + TALK(f"{p}a", d, 1.0, .3) + TIN(f"#{p}-t", max(.6, T(p, 12, 11, -.2)), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · años después, lejos de casa, una noche
def s33():
    p = "s33"; d = DUR[p]
    s = CIUDAD(p, 33, 1330, "noche") + MV(f"{p}h", HOM(f"{p}h", p, 0, 0, 1.0, "side", "sad", "night"))
    html, css, jn = NOMBRE(p, "AÑOS DESPUÉS", 292, 130, "#cfe0ff", .2, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + CIUDADJS(p, d) + MOVE(f"{p}h", 160, 640, .05, d, 1810, 1810, 1.3, 1.3, "none") + STEP(f"{p}h", .05, d, .62, 22, ("aL", "aR"), 6) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 34 · abrió su billetera y la encontró
def s34():
    p = "s34"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + DARK(.35) + glowc(p, 540, 1250, 760, "#ffb347", .45, 0, "au")
    s += billetera(f"{p}w", 540, 1500, 1.5, -3, True) + glowc(p, 330, 1455, 280, "#ffe8a0", .75, 1, "eg")
    s += TWINK(p, [(230, 1260, 1.2), (420, 1230, 1.0), (180, 1560, 1.0), (470, 1640, .8)], "tw", "#ffe8a0")
    html, css, jn = NOMBRE(p, "LA ENCONTRÓ", 292, 150, "#ffd27a", max(.3, T(p, 13, 11, -.3)), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, .9) + TWJS(p, d) + jn
    js += FT(f"#{p}w", {"y": 260, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .8, "ease": "power2.out"}, .05)
    js += FT(f"#{p}w-im", {"scale": .85, "svgOrigin": "0 0"}, {"scale": 1.2, "duration": .5, "ease": "back.out(2)", "yoyo": True, "repeat": 1}, T(p, 13, 11, -.2))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · y entendió lo que ella quiso decirle
def s35():
    p = "s35"; d = DUR[p]
    s = defs(p, "night") + sky(p) + DARK(.3) + glowc(p, 540, 1760, 640, "#ffcf7a", .6, 0, "au")
    s += HOM(f"{p}h", p, 540, 1990, 2.4, "front", "surprised", "amber") + glowc(p, 540, 1800, 200, "#ffe8a0", .8, 1, "eg") + estampa(f"{p}e", 540, 1800, 1.0, 0)
    html, css, jn = NOMBRE(p, "ENTENDIÓ", 292, 170, "#ffd27a", max(.3, T(p, 14, 1, -.2)), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .55, .9) + IDLE(f"{p}h", d, 1.4, 2.6) + BLINK(f"{p}h", [1.0, 2.4]) + PBREATH(f"{p}h", d, 3) + FLOATBOB(f"{p}e", d, 6, 2.2) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 36 · así empezó todo…
def s36():
    p = "s36"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + DARK(.2) + glowc(p, 540, 1500, 700, "#ffb347", .5, 0, "au")
    s += f'<g id="{p}-ag" opacity=".34">' + ABU(f"{p}a", p, 540, 2000, 2.6, "front", "calm", "amber") + '</g>'
    s += glowc(p, 540, 1640, 330, "#ffe8a0", .55, 1, "eg") + estampa(f"{p}e", 540, 1640, 2.0, 0)
    s += TWINK(p, [(210, 1300, 1.3), (880, 1260, 1.1), (170, 1700, 1.0), (930, 1700, 1.2)], "tw", "#ffe8a0")
    html, css = TITLE2(p, "ASÍ EMPEZÓ", "TODO", 292, 124, "#f6f1de", "#ffd27a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, .9) + TWJS(p, d) + FLOATBOB(f"{p}e", d, 7, 2.2) + TIN(f"#{p}-t", .15, d - .5)
    js += FT(f"#{p}-ag", {"opacity": 0}, {"opacity": .34, "duration": .9, "ease": "sine.inOut"}, 0) + FT(f"#{p}e", {"opacity": 0, "scale": .6, "svgOrigin": "0 0"}, {"opacity": 1, "scale": 1, "duration": .7, "ease": "power2.out"}, .1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 37 · y así se empieza de nuevo (amanece en la ciudad)
def s37():
    p = "s37"; d = DUR[p]
    s = CIUDAD(p, 37, 1330, "dawn", (770, 800, 80)) + glowc(p, 770, 900, 520, "#ffd9a0", .5, 0, "au") + MV(f"{p}h", HOM(f"{p}h", p, 0, 0, 1.0, "back", "calm", "dawn"))
    html, css, jn = NOMBRE(p, "DE NUEVO", 292, 160, "#ffe08a", max(.3, T(p, 14, 14, -.3)), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + CIUDADJS(p, d) + PULSE(f".{p}-au", d, .6, 1.0) + MOVE(f"{p}h", 500, 600, .05, d, 1880, 1560, 1.5, .95, "none") + STEP(f"{p}h", .05, d, .62, 18, ("aL", "aR"), 5) + jn
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 38–39 · la pregunta y la tarjeta de marca
# ---------------------------------------------------------------- 38 · ¿qué llevarías tú en la mano para empezar de nuevo?
def s38():
    p = "s38"; d = DUR[p]
    s = defs(p, "dawn") + sky(p, "dawn") + glowc(p, 540, 1500, 760, "#ffe8a0", .55, 0, "au") + rays(p, 540, 1500, 9, "#fff3c9", .2, 100, 1900)
    s += palma(f"{p}h", 540, 1800, 2.3, 0, "#c98f6a", "#a06a48") + glowc(p, 540, 1500, 130, "#ffe8a0", .55, 1, "eg")
    s += TWINK(p, [(360, 1380, 1.0), (700, 1340, 1.1), (780, 1600, .9), (320, 1620, .8), (540, 1180, 1.0)])
    html, css = TITLE2(p, "¿QUÉ LLEVARÍAS", "EN LA MANO?", 292, 116, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PULSE(f".{p}-au", d, .6, 1.0) + PULSE(f".{p}-eg", d, .35, 1.0) + TWJS(p, d) + FLOATBOB(f"{p}h", d, 8, 2.6) + TIN(f"#{p}-t", .2, None)
    js += FT(f".{p}-eg", {"scale": .5, "svgOrigin": "540 1500"}, {"scale": 1.6, "duration": d * .9, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 39 · sígueme para la próxima leyenda (tarjeta de marca: la palma y la luz)
def s39():
    p = "s39"; d = DUR[p]
    s = BG_LLANO(p, 39, 1250, (190, 980, 70), palms=((990, 1.0), (330, .5), (700, .4)), stars_n=90) + glowc(p, 540, 1560, 540, "#ffd27a", .5, 0, "cg")
    s += BADGE(p, 540, 654, .36) + palma(f"{p}h", 540, 1790, 1.5, 0, "#c98f6a", "#a06a48") + glowc(p, 520, 1720, 100, "#ffe8a0", .7, 1, "eg") + estampa(f"{p}e", 520, 1720, .5, 2)
    html = (f'<div id="{p}-top"><span>¿QUÉ LLEVARÍAS EN LA MANO?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 52, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + LLJS(p, d) + FLK(f".{p}-cg", d, .6, 1.0, .14, 39) + PULSE(f".{p}-eg", d, .5, 1.0) + FLOATBOB(f"{p}h", d, 8, 2.8) + FLOATBOB(f"{p}e", d, 8, 2.8)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += FT(f"#{p}e", {"scale": .7, "svgOrigin": "0 0"}, {"scale": 1, "duration": 1.2, "ease": "power2.out"}, .5)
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



