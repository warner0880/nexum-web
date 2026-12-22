#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'El Carretón de la Muerte' (9:16, episodio 23, undécimo de Venezuela, registro TERROR: ~98 s, con minihistoria; FHD 1080x1920 con tools/render.sh)."""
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
END = round(starts[-1] + D[-1] + 4.8, 2)     # cola de 4,8 s: la voz termina en 93,78 s → el vídeo dura 98,58 s
def at(l, f=0.0): return starts[l] + D[l] * f


# ------------------------------------------------------------ escenas: (id, línea, fracción)
def W(l, k): return round(WORDS[l][k][1] / D[l], 4)          # fracción de la línea l donde arranca la palabra k
def F(l, k, off=0.0): return round((WORDS[l][k][1] + off) / D[l], 4)   # ... con un desfase en segundos
def AFT(l, off): return round(1 + off / D[l], 4)                 # fracción de la línea l que cae 'off' s después de que termina
def wk(l, w): return next(k for k, x in enumerate(LINES[l].split()) if x.lower().strip('.,…¿?:;').startswith(w))   # índice de la palabra que empieza por w (primera coincidencia)
SCENE_DEF = [("s01",0,0),("s02",0,W(0,6)),("s03",0,W(0,11)),                      # gancho: la carreta sin caballos · se detiene · NO TE ASOMES
             ("s04",1,0),("s05",1,W(1,9)),                                                # el Carretón de la Muerte · nadie la guía
             ("s06",2,0),("s07",2,W(2,7)),("s08",2,W(2,12)),                              # Puerto Cabello · la colonia · la peste en las calles
             ("s09",3,0),("s10",3,W(3,7)),("s11",3,W(3,10)),                              # recogía los cuerpos · Eustaquio · lo obligaban
             ("s12",4,0),("s13",4,F(4,5,-.12)),                                                # las manchas en las manos · en su propia piel
             ("s14",5,0),("s15",5,W(5,7)),("s16",5,W(5,11)),                              # al borde de la fosa · cayó · entre los mismos que había llevado
             ("s17",6,0),("s18",6,W(6,4)),("s19",6,W(6,7)),                               # nadie bajó · quemaron la fosa · quemaron la carreta
             ("s20",7,0),("s21",7,W(7,5)),                                                # las ruedas entre la ceniza · volvieron a sonar
             ("s22",8,0),("s23",8,W(8,5)),("s24",8,W(8,8)),("s25",8,W(8,9)),              # pasa de madrugada · madera que cruje · quejidos · un olor
             ("s26",9,0),("s27",9,W(9,5)),("s28",9,W(9,12)),                              # si pasa, respira · si se detiene · no verá el amanecer
             ("s29",10,0),("s30",10,W(10,7)),("s31",10,W(10,11)),                         # apagaban la luz · rezaban · nadie miraba
             ("s32",10,AFT(10,.45)),("s33",11,W(11,5)),("s34",11,W(11,9)),                # MINIHISTORIA · La Candelaria · sí miró
             ("s35",12,F(12,0,.28)),("s36",12,W(12,8)),("s37",12,W(12,11)),               # oyó que paraba · se asomó · a quién le tocaba
             ("s38",13,0),("s39",13,W(13,6)),("s40",13,W(13,8)),                          # frente a la casa · el vecino enfermo · respiró tranquilo
             ("s41",14,0),("s42",14,W(14,4)),("s43",14,W(14,8)),                          # entre los cuerpos · levantó la cara · lo miró a él
             ("s44",15,0),("s45",15,W(15,7)),("s46",15,W(15,13)),                         # el vecino despertó · la casa de enfrente · la ventana abierta
             ("s47",16,0),("s48",16,W(16,8)),                                             # si se detiene en tu calle · ¿te asomas?
             ("s49",17,0)]                                                                # cierre: Sígueme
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
# =========================================================== AYUDANTES · EP. 17 (Kerepakupai Merú / Salto Ángel, no terror, FHD)
SEL["tepui_dia"] = SEL["dia"]; SEL["tepui_alba"] = SEL["alba"]
TP_STD = (540, 1500, 780, 1020)          # tepuy principal: centro, pie, ancho, alto  → cima en y=480 (bajo el título)
FX_STD = 110                             # el salto cae a x = cx + FX

def CAMAT(sid, px, py, z0=1.0, z1=1.12, px1=None, py1=None, qx=540, qy=960, t0=0, t1=None, ease="none"):
    """Cámara que mantiene el punto (px,py) de la escena en (qx,qy) de la pantalla mientras hace zoom z0→z1 (y, si se da, se desplaza hacia (px1,py1)).
    El encuadre se recorta SIEMPRE a los límites seguros (|x| ≤ 540·(z−1), −730·(z−1) ≤ y ≤ 1190·(z−1): origen 540,1190) → nunca asoma una franja negra (ep. 16, s07)."""
    px1 = px if px1 is None else px1; py1 = py if py1 is None else py1
    def tr(z, a, b):
        tx = qx - 540 - (a - 540) * z; ty = qy - 1190 - (b - 1190) * z
        lim = 540 * (z - 1); tx = max(-lim, min(lim, tx)); ty = max(-730 * (z - 1), min(1190 * (z - 1), ty))
        return round(tx, 1), round(ty, 1)
    x0, y0 = tr(z0, px, py); x1, y1 = tr(z1, px1, py1)
    return CAM(sid, z0, z1, x0, x1, y0, y1, ease, t0, t1)

_TEPOPT = {}
def TEP(p, pal="tepui_dia", seed=3, tp=TP_STD, fx=FX_STD, fall=True, fade=(.45, .95), fw=34, sun_xy=None, far=True, palms=((985, 1560, 1.0),), grass=True, cap=True, churu=(), hz=1250, gnd_extra=""):
    """El tepuy y su salto: cielo, cirros, sol opcional, dos tepuyes lejanos en bruma (.{p}-tpd/.{p}-tpd2), suelo, tepuy principal (.{p}-tp) con el salto (.{p}-sa) y su bruma (.{p}-sam),
    nubes en la cima (.{p}-nc), lomas de primer plano, churuatas, palmas moriche (.{p}-mor) y pasto (.{p}-gr). El pie del tepuy queda oculto por las lomas."""
    c = TPC[pal]; cx, base, w, h = tp; yt = base - h
    _TEPOPT[p] = dict(far=far, fall=fall, cap=cap, grass=grass, palms=bool(palms))
    s = defs(p, pal) + sky(p, pal)
    if pal == "tepui_noche": s += stars(p, seed, 90, 800)
    if sun_xy: s += sun(p, *sun_xy) + rays(p, sun_xy[0], sun_xy[1], 7, "#fff3c9", .14, 80, 1800)
    s += wisps(p, seed + 9, [260, 420, 600], c["fog"], .16)
    if far:
        s += tepui(p, cx - 430, hz + 40, 430, 540, (c["haze"], c["haze"]), c["haze"], "tpd", seed + 8, strata=False, lit=False, green="#7a9a8a", green2="#8aaa9a", talus=(c["haze"], c["haze"]))
        s += tepui(p, cx + 440, hz + 40, 400, 440, (c["haze"], c["haze"]), c["haze"], "tpd2", seed + 9, strata=False, lit=False, green="#7a9a8a", green2="#8aaa9a", talus=(c["haze"], c["haze"]))
    s += (f'<defs><linearGradient id="{p}-gnd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["gnd"][0]}"/><stop offset="1" stop-color="{c["gnd"][1]}"/></linearGradient></defs>'
          f'<rect y="{hz}" width="1080" height="{1940 - hz}" fill="url(#{p}-gnd)"/>')
    s += tepui(p, cx, base, w, h, c["rock"], c["rim"], "tp", seed, notch=(cx + fx) if fall else None)
    if fall: s += f'<g class="{p}-swg">' + salto(p, cx + fx, yt + 6, base - h * .22, fw, "sa", c["sub"], fade) + '</g>'
    if cap: s += nubes_cima(p, cx, yt + 4, w * .8, 5, seed + 4, "nc", c["cap"], .62)
    s += hills(p, base + 6, c["gnd"][0], seed + 2, 44) + hills(p, base + 120, c["gnd"][1], seed + 5, 30)
    s += gnd_extra
    for (x, y, sc_, lit) in churu: s += churuata(p, x, y, sc_, lit)
    for k, (x, y, sc_) in enumerate(palms): s += palma_moriche(p, x, y, sc_, c["palm"][0], c["palm"][1], "mor", 560, seed + k)
    if grass: s += pasto(p, 1935, seed + 3, 22, c["palm"][0], c["palm"][1], 70, 170)
    return s

def TEPJS(p, d, per=.7, fall=True, par=14, cap=True, gr=True):
    """vida de TEP(): el agua baja, la bruma respira, nubes de la cima y tepuyes lejanos en parallax, cirros, palmas y pasto (solo lo que TEP dibujó en esa escena)"""
    o = _TEPOPT.get(p, {}); js = FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0)
    if o.get("far", True): js += PAR(p, "tpd", -par, par, d) + PAR(p, "tpd2", par, -par, d)
    if fall and o.get("fall", True): js += CASC(p, d, per, "sa")
    if cap and o.get("cap", True): js += PAR(p, "nc", -40, 40, d)
    if o.get("palms", True): js += SWAY(f".{p}-mor", 1.3, d, "0 0", 0)
    if gr and o.get("grass", True): js += SWAY(f".{p}-gr", 1.6, d, "540 1935")
    return js

def CASCUP(p, d, per=.7, cls="sa"):
    """el agua SUBE: las rayas del salto suben un paso (64 px) por ciclo (la inversa de CASC)"""
    return FT(f".{p}-{cls} .fs", {"y": 64}, {"y": 0, "duration": per, "ease": "none", "repeat": max(1, int(d / per) + 1)}, 0) + PULSE(f".{p}-{cls}m", d, .4, .8)

def PROP(i, d, per=.06):
    """hélice de la avioneta: gira (escala Y que oscila muy rápido)"""
    return FT(f"#{i}-prop", {"scaleY": .2, "svgOrigin": "196 -1"}, {"scaleY": 1, "duration": per, "ease": "none", "yoyo": True, "repeat": max(1, int(d / per))}, 0)

def MISTRISE(p, d, n=5, x0=300, x1=800, y0=1300, rise=700, rx=(120, 220), per=3.0, cls="mr2", seed=3, col="#ffffff", op=.5):
    """neblina que sube: n nubes suaves que nacen abajo y suben pegadas a la pared, se ensanchan y se desvanecen (clase .{p}-{cls})"""
    r = R(seed); sv = ""
    for k in range(n): sv += bruma(p, r.randint(x0, x1), y0 + r.randint(-40, 40), r.randint(*rx), r.randint(70, 120), op, 70 + k, cls, col)
    return sv

def MISTRISEJS(p, d, rise=700, per=3.0, cls="mr2", sc=1.5, up=True):
    sg = -1 if up else 1
    return (FT(f".{p}-{cls}", {"y": 0, "opacity": 0, "scale": .7, "transformOrigin": "50% 50%"}, {"y": sg * rise, "opacity": .55, "scale": sc, "duration": per * .6, "ease": "sine.out", "stagger": .35, "repeat": max(1, int(d / (per * .8))), "immediateRender": False}, 0)
            + FT(f".{p}-{cls}", {"opacity": .55}, {"opacity": 0, "duration": per * .4, "ease": "power1.in", "stagger": .35, "repeat": max(1, int(d / (per * .8))), "immediateRender": False}, per * .6))

# ---------------- los pemón y los demás (colores propios; trato sobrio y respetuoso: ropa cotidiana, sin disfraces)
PSKIN = "#b07a55"
def PM(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """hombre pemón: camisa clara, pantalón oscuro, pelo negro, sin sombrero"""
    return person(i, p, x, y, s, "man", face, state, hat=False, skin=PSKIN, hair="#14100c", shirt="#e6dec8", pants="#33414f", flip=flip, tint=tint, **kw)
def PW(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """mujer pemón: vestido de colores, pelo largo negro"""
    return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#a97550", hair="#120e0b", shirt="#e8d8b0", skirt="#b8443a", hairstyle="long", flip=flip, tint=tint, **kw)
def PN(i, p, x, y, s=1.0, boy=True, tint=None, state="calm", flip=1, face="front"):
    """niña/niño pemón"""
    return person(i, p, x * 1, y, s * 0.62, "kid", face, state, hat=False, skin="#a97550", hair="#120e0b", shirt="#f2c14e" if boy else "#e8d8b0", pants="#4a3a30", skirt=None if boy else "#c84a5a", tint=tint, flip=flip, kidk=True, hairstyle="braid" if not boy else "long")
def PA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """el abuelo: anciano de pelo blanco, camisa de lino"""
    return person(i, p, x, y, s, "man", face, state, hat=True, old=True, skin="#9a6b48", hair="#6a6862", shirt="#d8d0b8", pants="#3a3a44", flip=flip, tint=tint, **kw)
def PMJ(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """la mujer ya adulta (la niña de la minihistoria, años después)"""
    return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#a97550", hair="#120e0b", shirt="#f0e4c8", skirt="#2f7a6a", hairstyle="braid", flip=flip, tint=tint, **kw)
def VIS(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """el visitante: sombrero de ala ancha, chaleco, pañuelo"""
    return person(i, p, x, y, s, "man", face, state, hat=True, skin="#d9a98a", hair="#3a2a1a", shirt="#c8d2b0", pants="#6a5a3a", vest="#7a8a4a", scarf="#c8452f", flip=flip, tint=tint, **kw)
def PILOTO(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """Jimmy Angel: gorro de aviador de cuero con orejeras, gafas sobre la frente y bufanda blanca"""
    cap = ('<path d="M-47 -6 Q-52 -56 0 -62 Q52 -56 47 -6 L42 8 Q32 -14 0 -18 Q-32 -14 -42 8Z" fill="#6a4426"/>'
           '<path d="M-47 -6 L-52 34 Q-38 38 -34 12Z M47 -6 L52 34 Q38 38 34 12Z" fill="#5a3a22"/>'
           '<rect x="-40" y="-32" width="80" height="9" rx="4.5" fill="#3a2414"/><circle cx="-18" cy="-28" r="13" fill="#c9a24a"/><circle cx="18" cy="-28" r="13" fill="#c9a24a"/>'
           '<circle cx="-18" cy="-28" r="9" fill="#bfe3f0" opacity=".85"/><circle cx="18" cy="-28" r="9" fill="#bfe3f0" opacity=".85"/><path d="M-22 -33 L-14 -26" stroke="#fff" stroke-opacity=".6" stroke-width="2.5"/>')
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#d9a98a", hair="#4a3220", shirt="#8a6a42", pants="#4a3f33", scarf="#f2efe4", flip=flip, tint=tint, hext=cap if face != "back" else "", **kw)

def POINT(i, t0, up=-150, side=1, dur=.5, hold=True):
    """el brazo (aR por defecto) se alza señalando; side=1 → aR, -1 → aL"""
    nm = "aR" if side == 1 else "aL"
    return FT(f"#{i}-{nm}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": up * side * -1 if False else up, "duration": dur, "ease": "power2.out", "immediateRender": False}, round(t0, 3))

def TITLE_ONE(p, txt, top=292, size=140, col="#f6f1de", t=.15, out=None, sub=None):
    """título de una línea (html, css, js) que entra a t y sale a `out`"""
    html = f'<div id="{p}-t"><span>{txt}</span></div>'; css = TITLE_CSS(f"#{p}-t", top, size, col) + f' #{p}-t {{ line-height:1.18; }}'
    return html, css, TIN(f"#{p}-t", t, out)

def ABISMO(p, pal="tepui_dia"):
    """vista desde el borde del tepuy hacia abajo: dos paredes de roca a los lados, un abismo verde envuelto en bruma y el salto que cae al centro"""
    c = TPC[pal]; sky_ = PAL[pal]["sky"]
    s = defs(p, pal) + f'<defs><linearGradient id="{p}-ab" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky_[1]}"/><stop offset=".45" stop-color="#9fc8c0"/><stop offset=".8" stop-color="#3a7a52"/><stop offset="1" stop-color="#1e4a30"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#{p}-ab)"/>'
    for k, (xx, yy, rr) in enumerate(((300, 1500, 280), (740, 1580, 260), (540, 1380, 320), (160, 1650, 240), (900, 1680, 230))): s += f'<ellipse class="{p}-tf" cx="{xx}" cy="{yy}" rx="{rr}" ry="{rr * .5:.0f}" fill="{"#1f5a34" if k % 2 else "#2a6a3c"}"/>'
    s += f'<g class="{p}-wl"><path d="M-40 -40 L330 -40 L250 300 Q300 640 210 980 Q160 1400 120 1960 L-40 1960Z" fill="{c["rock"][1]}"/><path d="M330 -40 L250 300 Q300 640 210 980 Q160 1400 120 1960 L170 1960 Q230 1400 280 980 Q360 640 300 300Z" fill="{c["rock"][0]}" opacity=".55"/>'
    s += f'<path d="M1120 -40 L760 -40 L850 300 Q800 640 880 980 Q930 1400 960 1960 L1120 1960Z" fill="{c["rock"][1]}"/><path d="M760 -40 L850 300 Q800 640 880 980 Q930 1400 960 1960 L920 1960 Q880 1400 840 980 Q740 640 800 300Z" fill="#000" opacity=".25"/></g>'
    s += salto(p, 545, -20, 1500, 52, "sa", c["sub"], (.55, .98), True, 3)
    s += bruma(p, 540, 1450, 520, 220, .85, 80, "abm", "#ffffff") + bruma(p, 300, 1300, 300, 140, .55, 81, "abm", "#ffffff") + bruma(p, 800, 1250, 300, 130, .5, 82, "abm", "#ffffff")
    return s
def ABISMOJS(p, d): return CASC(p, d, .6, "sa") + PULSE(f".{p}-abm", d, .6, 1.0) + FT(f".{p}-tf", {"x": -20}, {"x": 20, "duration": d, "ease": "sine.inOut"}, 0)

def GLOBOTXT(p, cid, txt, cx, cy, t0, out=None, size=58, col="#fff7e6", w=None, h=None, ink="#2a1c14", tail=(0, 1)):
    """globo de diálogo con texto (Oswald) que sale a t0: -> (svg, js)"""
    w = w or int(len(txt) * size * .52 + 90); h = h or int(size * 1.9)
    sv = f'<g id="{p}-{cid}" opacity="0">' + globo(cx, cy, w, h, "", tail, 40, col, ink, None, 36, ink) + f'<text x="{cx}" y="{cy + size * .34:.0f}" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="{size}" fill="{ink}">{txt}</text></g>'
    js = FT(f"#{p}-{cid}", {"opacity": 0, "scale": .6, "svgOrigin": f"{cx} {cy + h / 2:.0f}"}, {"opacity": 1, "scale": 1, "duration": .35, "ease": "back.out(1.8)"}, round(t0, 3))
    if out is not None: js += TO(f"#{p}-{cid}", {"opacity": 0, "duration": .25}, round(out, 3))
    return sv, js


# =========================================================== AYUDANTES · EP. 18 (La Loca Luz Caraballo, terror trágico, FHD)
# El páramo andino de Mérida: frailejones en filas (.fr), cordilleras (.mt0/.mt1), neblina (.fogb), suelo de turba, rocas.
PC = {
    "night": dict(mt=[("#0b1428", 400, "#2a3a68"), ("#0f1b36", 270, "#34487a")], hill="#0b1630", gnd=("#0e1c26", "#050b10"), fr=("#0b140f", "#7aa08a"), rock=("#0a1018", "#34466a"), fog="#a8bce0", wisp="#7d93cf"),
    "dusk":  dict(mt=[("#4a3550", 400, "#f2b08a"), ("#3a2a44", 270, "#c97a6a")], hill="#2a1c30", gnd=("#3a2a3a", "#120a14"), fr=("#1c1418", "#e0a070"), rock=("#2a1c26", "#c8805a"), fog="#f2c8a0", wisp="#ffd8b0"),
    "dawn":  dict(mt=[("#5a7a98", 400, "#f6d9b0"), ("#3f6a7a", 270, "#e8d8a0")], hill="#2c4a4a", gnd=("#3a5a52", "#14261f"), fr=("#18281a", "#e8e0a8"), rock=("#2a3a40", "#e0c898"), fog="#f6e8d0", wisp="#fff0d0"),
    "amber": dict(mt=[("#2a1810", 400, "#8a5a2a"), ("#1f110b", 270, "#6a4018")], hill="#1a0e08", gnd=("#2a180e", "#0a0504"), fr=("#120a06", "#c8903a"), rock=("#1a0e08", "#8a5a2a"), fog="#e8c8a0", wisp="#e8c8a0"),
}

def BGP(p, pal="night", seed=3, hz=1180, moon_xy=None, sun_xy=None, stars_n=90, fogs=(1170, 1290), fog_op=.22, rows=None, rocks=2, mts=True):
    """páramo en capas: cielo, luna/sol, cirros, 2 cordilleras (.mt0/.mt1), colinas, suelo de turba, niebla (.fogb), frailejones en 4 filas (.fr, de lejos a cerca) y rocas.
    rows = [(y, escala, n)]; por defecto 4 filas hasta y≈1700. El suelo llega hasta y=1940."""
    c = PC[pal]; r = R(seed)
    s = defs(p, pal) + sky(p, pal) + (stars(p, seed, stars_n, 820) if (pal == "night" and stars_n) else "")
    if moon_xy: s += moon(p, *moon_xy)
    if sun_xy: s += sun(p, *sun_xy)
    s += wisps(p, seed + 9, [300, 470, 650], c["wisp"], .13)
    if mts: s += mountains(p, hz - 20, c["mt"])
    s += hills(p, hz, c["hill"], seed + 2, 54)
    s += (f'<defs><linearGradient id="{p}-gnd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["gnd"][0]}"/><stop offset="1" stop-color="{c["gnd"][1]}"/></linearGradient></defs>'
          f'<rect y="{hz - 6}" width="1080" height="{1946 - hz}" fill="url(#{p}-gnd)"/>')
    for q in range(5): s += f'<ellipse cx="{r.randint(60, 1020)}" cy="{hz + r.randint(40, 600)}" rx="{r.randint(120, 300)}" ry="{r.randint(10, 26)}" fill="#000" opacity="{r.uniform(.08, .2):.2f}"/>'
    if fogs: s += fog(p, list(fogs), fog_op, c["fog"])
    rows = rows or ((hz + 36, .5, 9), (hz + 140, .85, 7), (hz + 290, 1.3, 5), (hz + 500, 2.0, 3))
    for k, (yy, sc_, n) in enumerate(rows):
        for j in range(n):
            x = (j + r.uniform(.1, .9)) * 1080 / n; z = sc_ * r.uniform(.8, 1.2)
            s += frailejon(round(x), yy + r.randint(-14, 14), round(z, 2), c["fr"][0], c["fr"][1], f"{p}-fr", 70)
        if k == 1 and rocks:
            for j in range(rocks): s += boulder(r.randint(80, 1000), yy + 56, r.uniform(.4, .75), c["rock"][0], c["rock"][1])
    return s

def BGPJS(p, d, fr=1.4, par=12):
    """vida del páramo: cirros que derivan, cordilleras en parallax, frailejones que se mecen, niebla"""
    return (FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + PAR(p, "mt0", -par, par, d) + PAR(p, "mt1", par, -par, d)
            + FT(f".{p}-fr", {"rotation": -fr, "transformOrigin": "50% 100%"}, {"rotation": fr, "duration": 2.6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 2.6)), "stagger": .13}, 0) + FOG(p, 150))

def HAZE(p, y0=860, y1=1940, op=.5, col="#c8d4ec", cls="hz"):
    """velo de neblina densa que sube desde el suelo (degradado vertical)"""
    return (f'<defs><linearGradient id="{p}-hz" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset=".55" stop-color="{col}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{col}" stop-opacity="{op * .85:.2f}"/></linearGradient></defs><rect class="{p}-{cls}" y="{y0}" width="1080" height="{y1 - y0}" fill="url(#{p}-hz)"/>')

def NIEBLAS(p, n=6, seed=5, y0=1000, y1=1800, op=.5, col="#d4deee", rx=(200, 380), cls="nb"):
    """manchas de niebla suaves (bruma) repartidas a distintas alturas; anímalas con NIEBLASJS"""
    r = R(seed); s = ""
    for k in range(n): s += bruma(p, r.randint(60, 1020), r.randint(y0, y1), r.randint(*rx), r.randint(90, 160), op, 90 + k, cls, col)
    return s
def NIEBLASJS(p, d, cls="nb", amp=120): return FT(f".{p}-{cls}", {"x": -amp}, {"x": amp, "duration": d, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "stagger": .2}, 0)

# ---------------- los personajes (colores propios; la ruana es la prenda de los Andes)
LSK = "#c49272"
def LUZ(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """Luz Caraballo joven (trenzas oscuras, ruana vino con ribete dorado). Las trenzas oscuras desaparecen sobre fondo oscuro: ya llevan trazo blanco fino"""
    return person(i, p, x, y, s, "woman", face, state, hat=False, skin=LSK, hair="#120e0c", shirt="#e8dcc0", skirt="#5a2a34", hairstyle="braid", poncho=("#8a3a3a", "#e0b050"), flip=flip, tint=tint, **kw)

def LOCA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """la Luz de la leyenda, anciana y enloquecida: pelo largo y blanco, ruana gris (ruana que luego envuelve al arriero)"""
    return person(i, p, x, y, s, "woman", face, state, hat=False, old=True, skin="#b48a6c", hair="#d6d8de", shirt="#c8c4b8", skirt="#3c3c48", hairstyle="long", poncho=("#8b8e96", "#5a5d66"), flip=flip, tint=tint, **kw)

_SHAKO = ('<rect x="-35" y="-124" width="70" height="72" rx="6" fill="#1c2a54"/><rect x="-35" y="-124" width="70" height="8" fill="#e8e0c0"/><rect x="-35" y="-60" width="70" height="9" fill="#10183a"/>'
          '<path d="M-46 -50 L46 -50 L40 -38 L-40 -38Z" fill="#0a0f24"/><circle cx="0" cy="-90" r="10" fill="#e0b24a"/><circle cx="0" cy="-90" r="5" fill="#fff3c0" opacity=".7"/>'
          '<path d="M24 -124 Q40 -164 22 -180" stroke="#c2302b" stroke-width="9" fill="none" stroke-linecap="round"/>')
_BELTS = ('<path d="M-36 -226 L-16 -228 L38 -108 L18 -106Z" fill="#e8e4d4"/><path d="M36 -226 L16 -228 L-38 -108 L-18 -106Z" fill="#dcd8c6"/>'
          '<rect x="-9" y="-176" width="18" height="16" rx="2" fill="#c9a24a"/><rect x="-54" y="-232" width="26" height="9" rx="3" fill="#c9a24a"/><rect x="28" y="-232" width="26" height="9" rx="3" fill="#c9a24a"/>')
_FUSIL = ('<g transform="translate(78,-40)"><rect x="-4" y="-300" width="9" height="330" rx="3" fill="#4a3220"/><rect x="-3" y="-350" width="6" height="56" fill="#aab4c4"/>'
          '<path d="M-3 -350 L0 -378 L3 -350Z" fill="#dce4f0"/><rect x="-6" y="-230" width="12" height="7" fill="#c9a24a"/></g>')
def SOLD(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, rifle=True, **kw):
    """soldado del rey: chaqué azul, cruzados blancos, pantalón claro y chacó con plumero; fusil con bayoneta (rifle=False lo quita)"""
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#c28a64", hair="#2a1c14", shirt="#2a4a8a", pants="#d6d2c2", mustache=True, flip=flip, tint=tint, bext=_BELTS,
                  hext=_SHAKO, hold=(_FUSIL if rifle else None), **kw)

def ARRIERO(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, ruana=("#8a4a2a", "#e0b24a"), **kw):
    """arriero de Timotes: sombrero, bigote, ruana (de la casa: óxido; la ajena: gris)"""
    return person(i, p, x, y, s, "man", face, state, hat=True, skin="#b07a55", hair="#1a1410", shirt="#d8cfb4", pants="#4a3a2c", mustache=True, poncho=ruana, flip=flip, tint=tint, **kw)

def POETA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """el poeta: bigote, chaleco, pañuelo rojo; sin sombrero"""
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#c8967a", hair="#1a1410", shirt="#ebe6d8", pants="#2a2a34", mustache=True, vest="#2f3a52", scarf="#a8452f", flip=flip, tint=tint, **kw)

def PAISANO(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, hat=True, **kw):
    """aldeano del páramo: ruana de colores"""
    return person(i, p, x, y, s, "man", face, state, hat=hat, skin="#b88460", hair="#1a1410", shirt="#c9c0a4", pants="#3a3a46", poncho=("#5a6a8a", "#c8a050"), flip=flip, tint=tint, **kw)

def PAISANA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#bf8d6c", hair="#2a1c18", shirt="#e0d4b8", skirt="#7a5a3a", hairstyle="bun", poncho=("#6a4a5a", "#d8b060"), flip=flip, tint=tint, **kw)

def MARIDO(i, p, x, y, s=1.0, face="back", state="calm", tint=None, flip=1, **kw):
    return person(i, p, x, y, s, "man", face, state, hat=True, skin="#b07a55", hair="#1a1410", shirt="#cfc6a8", pants="#3a322c", mustache=True, poncho=("#5a6a58", "#c8a050"), flip=flip, tint=tint, **kw)

def HIJO(i, p, x, y, s=1.0, k=0, face="back", tint=None, flip=1, state="calm"):
    """los tres hijos de Luz (cada k, una ropa distinta)"""
    col = ("#d9a441", "#7aa0c8", "#c8604a")[k % 3]
    return person(i, p, x, y, s * .62, "kid", face, state, hat=False, skin="#bf8d6a", hair="#1a1410", shirt=col, pants="#4a3a30", skirt=None, tint=tint, flip=flip, kidk=True)

def LYING(i, p, x, y, s=1.0, rot=-90, **kw):
    """persona tendida: la figura de `person` girada ±90° sobre su base (x,y). Devuelve el grupo completo; pasa la figura ya construida en `fig`"""
    fig = kw.pop("fig")
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">{fig}</g>'

def VAHO(p, cx, cy, n=4, seed=3, col="#fff2d8", op=.5, cls="vh", rx=(60, 110)):
    """vaho tibio (nubecillas suaves que suben desde (cx,cy))"""
    r = R(seed); s = ""
    for k in range(n): s += bruma(p, cx + r.randint(-60, 60), cy + r.randint(-20, 20), r.randint(*rx), r.randint(50, 80), op, 60 + k, cls, col)
    return s
def VAHOJS(p, d, rise=240, cls="vh", per=2.6):
    return (FT(f".{p}-{cls}", {"y": 0, "opacity": 0, "scale": .6, "transformOrigin": "50% 50%"}, {"y": -rise, "opacity": .75, "scale": 1.5, "duration": per * .6, "ease": "sine.out", "stagger": .4, "repeat": max(1, int(d / (per * .8))), "immediateRender": False}, 0)
            + FT(f".{p}-{cls}", {"opacity": .75}, {"opacity": 0, "duration": per * .4, "ease": "power1.in", "stagger": .4, "repeat": max(1, int(d / (per * .8))), "immediateRender": False}, per * .6))

def PASO(i, x0, x1, t0, t1, per=.7, amp=22, bob=6): return MOVE(i, x0, x1, t0, t1) + LEGS(i, t1 - t0, per, amp, t0, bob=bob)

def LLAMAR(i, t0, d, rate=.34):
    """Luz llama: la cabeza se echa un poco atrás y la boca se abre y cierra"""
    return (FT(f"#{i}-mouth", {"scaleY": .5, "svgOrigin": "0 22"}, {"scaleY": 1.5, "duration": rate, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / rate)), "immediateRender": False}, round(t0, 3))
            + FT(f"#{i}-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -4, "duration": .4, "ease": "power2.out", "immediateRender": False}, round(t0, 3)))

def TITLE_NOM(p, txt, top=292, size=140, col="#f6f1de", t=.15, out=None):
    """título de una línea (html, css, js) con sombra fuerte; alias de TITLE_ONE"""
    return TITLE_ONE(p, txt, top, size, col, t, out)

def GALLOP(i, x0, x1, t0, t1, per=.44, amp=40, y=0, bob=16, tail=10, ease="none", legs=True, sc=None):
    """galope de un caballo() envuelto en MV (i = id del caballo): desplazamiento con MOVE, patas alternas, rebote, cola y crin"""
    n = max(1, int((t1 - t0) / (per / 2)))
    js = MOVE(i, x0, x1, t0, t1, y, y, sc, sc, ease) if (x1 != x0 or sc) else ""
    if legs:
        for pair, sg in ((("lf1", "lb2"), 1), (("lf2", "lb1"), -1)):
            for nm in pair:
                js += FT(f"#{i}-{nm}", {"rotation": -sg * amp, "svgOrigin": "0 0"}, {"rotation": sg * amp, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, t0)
    js += FT(f"#{i}-bob", {"y": 0}, {"y": -bob, "duration": per / 4, "ease": "sine.inOut", "repeat": n * 2 + 1, "yoyo": True}, t0)
    js += FT(f"#{i}-tail", {"rotation": -tail, "svgOrigin": "0 0"}, {"rotation": tail, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, t0)
    js += FT(f"#{i}-mane", {"rotation": -3, "svgOrigin": "92 -290"}, {"rotation": 4, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, t0)
    return js

def MARCHAJS(p, d, x0=-300, x1=200, t0=0.0, bob=9, per=.42, cls="mc", flag=True):
    """la columna de marcha() avanza (el envoltorio {p}-mch, sin transform) mientras cada hombre rebota y la bandera ondea"""
    return (FT(f"#{p}-mch", {"x": x0}, {"x": x1, "duration": d - t0, "ease": "none"}, t0)
            + FT(f".{p}-{cls}", {"y": 0}, {"y": -bob, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "stagger": .09}, t0)
            + (FT(f".{p}-flg", {"skewY": -5, "transformOrigin": "0% 50%"}, {"skewY": 5, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, t0) if flag else ""))

def SOLDS(p, specs, t0=0.0, d=1.0, dx=520, ease="power2.out"):
    """grupo de soldados que llegan: specs = [(id, x, y, s, face)]; cada uno entra desde la derecha (dx px) con paso. -> (svg, js)"""
    svg, js = "", ""
    for k, (i_, x, y, s_, face) in enumerate(specs):
        svg += MV(i_, SOLD(i_, p, 0, 0, 1.0, face, "calm", "night")); js += MOVE(i_, x + dx, x, t0 + k * .12, t0 + d, y, y, s_, s_, ease) + LEGS(i_, d, .6, 18, t0 + k * .12, bob=4)
    return svg, js

def CARITA(p, cx, cy, s=1.0, cls="ck", k=0, col="#dfeaff", op=.8):
    """carita fantasmal de un niño: disco suave translúcido con ojos y boca redondos (clase .{p}-{cls}); halo con glowc (k distinto por color)"""
    return (f'<g transform="translate({cx},{cy}) scale({s})"><g class="{p}-{cls}" opacity="0">{glowc(p, 0, 0, 120, col, .5, 40 + k, cls + "g")}'
            f'<ellipse cx="0" cy="0" rx="52" ry="58" fill="{col}" opacity="{op}"/><ellipse cx="-18" cy="-6" rx="7.5" ry="12" fill="#1a2438"/><ellipse cx="18" cy="-6" rx="7.5" ry="12" fill="#1a2438"/>'
            f'<ellipse cx="0" cy="26" rx="9" ry="12" fill="#1a2438"/></g></g>')

def ESPIRAL(p, cx, cy, r=120, cls="spi", col="#dfe6ff", turns=3.2, w=7, op=.8):
    """espiral (la razón que se pierde): trazo que gira sobre su centro (clase .{p}-{cls}; svgOrigin 0 0 dentro del grupo trasladado)"""
    pts = []; n = 90
    for k in range(n + 1):
        t = k / n; a = t * turns * 2 * math.pi; rr = r * t
        pts.append(f"{rr * math.cos(a):.1f} {rr * math.sin(a):.1f}")
    d_ = "M" + " L".join(pts)
    return f'<g transform="translate({cx},{cy})"><g class="{p}-{cls}"><path d="{d_}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/></g></g>'

def RUTA(p, pts, cls="ru", col="#ffd27a", w=9, dot=True):
    """ruta punteada (curva cuadrática por 3 puntos) que se dibuja con strokeDashoffset y un punto luminoso `#{p}-dot` que la recorre. -> (svg, js, fn_puntos)"""
    (x0, y0), (x1, y1), (x2, y2) = pts
    d_ = f"M{x0} {y0} Q{x1} {y1} {x2} {y2}"
    svg = (f'<path d="{d_}" fill="none" stroke="{col}" stroke-opacity=".28" stroke-width="{w}" stroke-linecap="round" stroke-dasharray="2 26"/>'
           f'<path class="{p}-{cls}" d="{d_}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/>')
    P = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * x1 + t * t * x2, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * y1 + t * t * y2) for t in [k / 10 for k in range(11)]]
    if dot: svg += f'<g id="{p}-dot">{glowc(p, x0, y0, 70, col, .8, 50, "dg")}<circle cx="{x0}" cy="{y0}" r="15" fill="#fff6d0"/></g>'
    return svg, P

def RUTAJS(p, P, t0, d, cls="ru"):
    kfx = [{"x": round(x - P[0][0], 1), "y": round(y - P[0][1], 1), "duration": d / 10, "ease": "none"} for x, y in P[1:]]
    return (FT(f".{p}-{cls}", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": d, "ease": "none", "immediateRender": False}, t0)
            + FT(f"#{p}-dot", {"opacity": 0}, {"opacity": 1, "duration": .2, "ease": "none", "immediateRender": False}, t0) + TO(f"#{p}-dot", {"keyframes": kfx}, t0))

def MULEWALK(i, d, per=.8, amp=16, t0=0.0):
    """la mula camina en el sitio (el desplazamiento va aparte): patas alternas con pivote en la cadera (ids {i}-l-92/-60/70/100) y cuerpo que sube y baja"""
    n = max(1, int((d - t0) / (per / 2))); js = ""
    for lx, sg in ((-92, 1), (-60, -1), (70, -1), (100, 1)):
        js += FT(f"#{i}-l{lx}", {"rotation": sg * amp, "svgOrigin": f"{lx} -96"}, {"rotation": -sg * amp, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True}, round(t0, 3))
    return js + FT(f"#{i}-body", {"y": 0}, {"y": -5, "duration": per / 4, "ease": "sine.inOut", "repeat": n * 2, "yoyo": True}, round(t0, 3))

GRIS = ("#8b8e96", "#5a5d66")
def YACE(i, p, x, y, s=1.5, ruana=GRIS, tint=None, rot=-90):
    """el arriero tendido (cabeza a la izquierda, boca arriba) envuelto en la ruana; (x,y) = los pies"""
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">{ARRIERO(i, p, 0, 0, 1.0, "front", "calm", tint, ruana=ruana)}</g>'
# =========================================================== AYUDANTES · EP. 20 (El Hachador Perdido)
# Kit nuevo: monte nocturno/ámbar/alba, hachador (persona con hacha en el brazo), espectro (alto, calvo, ojos de brasa, manos de rana),
# manos de rana, rana, ataúd, silueta de hombre, astillas, troncos, cruz de Viernes Santo, herramientas en la pared, golpes y palabras de sonido.
# Las figuras NUEVAS llevan los argumentos de estilo SOLO por nombre (tras «*»): así no se repite el fallo del ep. 19 (arrodillado(...) posicional = figura negra y calva).

PAL["monte"] = dict(sky=("#02050e", "#0a1832", "#27415f"), ground="#050a10", tint="night")
EMB, EMB2 = "#ff6a14", "#ffd27a"
# (tronco lejano, borde lejano, tronco medio, borde medio, tronco de borde, borde, suelo, neblina)
MT = {"monte": ("#0b1624", "#2f4a68", "#070e18", "#35567a", "#04080f", "#3f6890", "#050a10", "#9fb4d8"),
      "amber": ("#2a1710", "#8a5a2a", "#1a0e09", "#9a6a34", "#0e0705", "#b07a3e", "#0f0806", "#e8c8a0"),
      "dawn":  ("#2a323c", "#a89a88", "#1a2028", "#b8a890", "#10141a", "#c8b498", "#10161c", "#f0dcc0")}

def BG_MONTE(p, seed=3, pal="monte", horizon=1300, moon_xy=(820, 640, 90), dens=1.0, stars_n=70, fogy=(1190, 1330), sun_xy=None, rows=2, edge=True):
    """monte de galería: cielo + troncos lejanos (.fz0) + troncos medios (.fz1) + suelo con pasto (.gr) + neblina (.fogb) + troncos de borde (.fz2)."""
    c = MT[pal]; r = R(seed)
    s = defs(p, pal) + sky(p, pal) + (stars(p, seed + 1, stars_n, 700) if stars_n else "")
    if moon_xy: s += moon(p, *moon_xy)
    if sun_xy: s += sun(p, *sun_xy)
    s += f'<g class="{p}-fz0">' + "".join(tronco(r.uniform(-30, 1110), 140, horizon, r.uniform(26, 46), c[0], c[1], seed + k, False, grietas=False) for k in range(int(16 * dens))) + '</g>'
    s += f'<rect y="{horizon - 170}" width="1080" height="280" fill="{c[7]}" opacity=".13" filter="url(#{p}-blur)"/>'
    s += f'<g class="{p}-fz1">' + "".join(tronco(r.uniform(-30, 1110), 40, horizon + 40, r.uniform(64, 104), c[2], c[3], seed + 30 + k, False, grietas=True) for k in range(int(7 * dens))) + '</g>'
    s += f'<rect y="{horizon}" width="1080" height="{1940 - horizon}" fill="{c[6]}"/><path d="M-40 {horizon + 8} Q540 {horizon - 30} 1120 {horizon + 8} L1120 {horizon + 80} L-40 {horizon + 80}Z" fill="{c[6]}"/>'
    s += fog(p, list(fogy), .2, c[7])
    for q in range(rows):
        s += pasto(p, horizon + 70 + q * 150, seed + 20 + q, 20 + q * 4, c[6], c[1], 40 + q * 30, 90 + q * 60, "gr")
    s += f'<g class="{p}-fz2">' + (tronco(50, -40, horizon + 120, 210, c[4], c[5], seed + 60, False) + tronco(1030, -40, horizon + 140, 240, c[4], c[5], seed + 61, False) if edge else "") + '</g>'
    return s

def MONTEJS(p, d, par=10, gr=1.5):
    return PAR(p, "fz0", -par * .5, par * .5) + PAR(p, "fz1", -par, par) + PAR(p, "fz2", -par * 1.6, par * 1.6) + FOG(p, 120) + SWAY(f".{p}-gr", gr, d * .9, "540 1700")

# ---------------------------------------------------------------- el hachador (persona viva con el hacha en la mano derecha)
def HAC(i, p, x, y, s=1.0, *, face="front", state="calm", tint=None, flip=1, axe=180, axs=.62, hat=True, shirt="#a8442c", pants="#3e3228", mustache=True, **kw):
    """leñador llanero. `axe` = giro del hacha dentro del brazo (180 = cabeza hacia abajo, 0 = hacia arriba; None = sin hacha). El hacha {i}-ax gira con el brazo {i}-aR: usa ARMAX."""
    ext = ""
    if axe is not None:
        ext = f'<g transform="translate(46,-212)"><g id="{i}-ax"><g transform="translate(0,104)">' + hacha(0, 0, axs, axe) + '</g></g></g>'
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, skin="#b07a55", hair="#16100c", shirt=shirt, pants=pants, flip=flip, tint=tint, mustache=mustache, ext=ext, **kw)

def ARMAX(i, t0, a0, a1, dur, ease="power2.in", imm=False):
    """brazo derecho + hacha a la vez (rotación sobre el hombro; −165 = hacha en alto)"""
    return "".join(FT(f"#{i}-{n}", {"rotation": a0, "svgOrigin": "0 0"}, {"rotation": a1, "duration": dur, "ease": ease, "immediateRender": imm}, round(t0, 3)) for n in ("aR", "ax"))

def AXPOSE(i, a): return "".join(SET(f"#{i}-{n}", {"rotation": a, "svgOrigin": "0 0"}, 0) for n in ("aR", "ax"))

def HACHAZOS(i, times, up=-150, dn=18, tup=.45, tdn=.13, hold=.12):
    """una serie de hachazos: sube (tup), baja de golpe (tdn) y vuelve a la pose de reposo. times = inicios"""
    js = ""
    for t in times:
        js += ARMAX(i, t, 0, up, tup, "power2.out", False) + ARMAX(i, t + tup + hold, up, dn, tdn, "power3.in", False) + ARMAX(i, t + tup + hold + tdn, dn, 0, .3, "power2.out", False)
    return js

# ---------------------------------------------------------------- ojos de brasa, manos de rana, rana
def ojos_brasa(p, cx, cy, s=1.0, *, gap=34, cls="eb", k=7, op=.9, rot=9, halo=64):
    """par de ojos como brasas: brillo suave + dos rendijas. Brillo = .{p}-{cls} (parpadeo), todo el par = .{p}-{cls}w"""
    o = f'<g class="{p}-{cls}w">' + "".join(glowc(p, cx + sx * gap * s, cy, halo * s, EMB, op, k, cls) for sx in (-1, 1))
    for sx in (-1, 1):
        o += (f'<g transform="translate({cx + sx * gap * s:.0f},{cy}) scale({s}) rotate({-sx * rot})"><path d="M-19 0 Q0 -12 19 0 Q0 10 -19 0Z" fill="{EMB2}"/>'
              f'<path d="M-10 0 Q0 -5 10 0 Q0 4 -10 0Z" fill="#fff6d0"/></g>')
    return o + '</g>'

def mano_rana(i, x, y, s=1.0, rot=0, *, skin="#8f9c8a", dk="#4a5748", pad="#b4c2ae", flip=1):
    """mano plana y larga de rana, dedos hacia arriba, muñeca en (x,y): palma ancha, cuatro dedos con almohadillas redondas y membrana entre ellos"""
    fing = ((-58, 150, -21), (-20, 186, -7), (20, 186, 7), (58, 150, 21))
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s * flip},{s})"' + (f' id="{i}"' if i else "") + '>'
    # membrana
    for (fx0, L0, a0), (fx1, L1, a1) in zip(fing, fing[1:]):
        b0 = (fx0, -120); d0 = (math.sin(math.radians(a0)), -math.cos(math.radians(a0))); b1 = (fx1, -120); d1 = (math.sin(math.radians(a1)), -math.cos(math.radians(a1)))
        pts = [(b0[0] + d0[0] * L0 * .1, b0[1] + d0[1] * L0 * .1), (b0[0] + d0[0] * L0 * .64, b0[1] + d0[1] * L0 * .64), (b1[0] + d1[0] * L1 * .64, b1[1] + d1[1] * L1 * .64), (b1[0] + d1[0] * L1 * .1, b1[1] + d1[1] * L1 * .1)]
        mx = (pts[1][0] + pts[2][0]) / 2; my = (pts[1][1] + pts[2][1]) / 2 + 20
        g += f'<path d="M{pts[0][0]:.0f} {pts[0][1]:.0f} L{pts[1][0]:.0f} {pts[1][1]:.0f} Q{mx:.0f} {my:.0f} {pts[2][0]:.0f} {pts[2][1]:.0f} L{pts[3][0]:.0f} {pts[3][1]:.0f}Z" fill="{dk}" opacity=".55"/>'
    # pulgar
    g += f'<g transform="translate(-60,-60) rotate(-62)"><path d="M-14 0 L-10 -92 L10 -92 L14 0Z" fill="{skin}"/><circle cx="0" cy="-96" r="17" fill="{pad}"/><circle cx="0" cy="-96" r="7" fill="{dk}" opacity=".5"/></g>'
    # palma
    g += f'<path d="M-54 6 C-76 -36 -84 -92 -74 -128 L74 -128 C84 -92 76 -36 54 6 Q0 20 -54 6Z" fill="{skin}"/><path d="M26 6 C58 -40 70 -92 62 -128 L74 -128 C84 -92 76 -36 54 6Z" fill="#000" opacity=".13"/>'
    g += f'<path d="M-30 -20 Q-4 -60 -26 -100 M12 -14 Q34 -60 16 -104" stroke="{dk}" stroke-width="3.4" fill="none" stroke-linecap="round" opacity=".5"/>'
    # dedos
    for fx, L, a in fing:
        g += (f'<g transform="translate({fx},-120) rotate({a})"><path d="M-17 0 L-11 {-L} L11 {-L} L17 0Z" fill="{skin}"/><path d="M5 0 L8 {-L} L11 {-L} L17 0Z" fill="#000" opacity=".12"/>'
              f'<path d="M-8 {-L * .35:.0f} l16 0 M-8 {-L * .62:.0f} l16 0" stroke="{dk}" stroke-width="3" opacity=".5"/><circle cx="0" cy="{-L - 4}" r="21" fill="{pad}"/><circle cx="0" cy="{-L - 4}" r="9" fill="{dk}" opacity=".45"/><circle cx="-7" cy="{-L - 11}" r="5" fill="#fff" opacity=".35"/></g>')
    return g + '</g>'

def rana(x, y, s=1.0, *, flip=1, col="#3f6040", belly="#b8c8a0", cls=None, eye="#f2c14e"):
    """rana sentada (≈ 190 px de ancho), mira a +x"""
    g = f'<g transform="translate({x},{y}) scale({s * flip},{s})"' + (f' class="{cls}"' if cls else "") + '>'
    g += '<ellipse cx="0" cy="4" rx="92" ry="12" fill="#000" opacity=".3"/>'
    g += f'<path d="M-82 0 C-96 -30 -78 -86 -22 -92 C30 -98 82 -76 84 -20 C84 -4 70 2 52 2 Z" fill="{col}"/>'      # cuerpo
    g += f'<path d="M-82 0 C-86 -20 -78 -40 -56 -46 C-40 -20 -30 -6 -30 0Z" fill="#000" opacity=".2"/>'              # muslo trasero
    g += f'<path d="M-20 -88 C20 -104 74 -100 86 -62 C70 -66 40 -72 -6 -64Z" fill="#fff" opacity=".12"/>'
    g += f'<path d="M30 -2 C52 -12 78 -10 90 -2 L88 4 L28 4Z" fill="{belly}" opacity=".7"/>'
    g += f'<path d="M52 -28 Q66 -4 82 0 L96 0 L96 8 L76 8 Q58 4 46 -22Z" fill="{col}"/>'                              # pata delantera
    for ex in (48, 70):
        g += f'<circle cx="{ex}" cy="-96" r="17" fill="{col}"/><circle cx="{ex + 2}" cy="-97" r="10" fill="{eye}"/><ellipse cx="{ex + 2}" cy="-97" rx="3.2" ry="8" fill="#10140c"/><circle cx="{ex - 2}" cy="-102" r="2.6" fill="#fff" opacity=".8"/>'
    g += '<path d="M54 -62 Q76 -52 92 -60" stroke="#10200f" stroke-width="3.2" fill="none" stroke-linecap="round"/><ellipse cx="22" cy="-80" rx="6" ry="4" fill="#fff" opacity=".18"/>'
    return g + '</g>'

# ---------------------------------------------------------------- espectro del hachador (alto, calvo, ojos de brasa, manos de rana)
ES_CLO, ES_CLO2, ES_RIM, ES_SK = "#14161d", "#1d2029", "#7a94b8", "#98a392"

def _esp_head(i, p, eyes=True, mouth=True):
    """cabeza calva y larga centrada en (0,0): ≈ 80 de ancho × 112 de alto"""
    g = f'<g id="{i}-head">'
    g += f'<ellipse cx="-39" cy="8" rx="8" ry="17" fill="{ES_SK}" transform="rotate(8 -39 8)"/><ellipse cx="39" cy="8" rx="8" ry="17" fill="{ES_SK}" transform="rotate(-8 39 8)"/>'
    g += f'<path d="M-38 -10 C-40 -66 -20 -90 0 -90 C20 -90 40 -66 38 -10 C38 30 22 56 0 62 C-22 56 -38 30 -38 -10Z" fill="{ES_SK}"/>'
    g += f'<path d="M-38 -10 C-40 -66 -20 -90 0 -90" stroke="{ES_RIM}" stroke-width="3" fill="none" opacity=".55"/>'
    g += '<path d="M14 -86 C34 -70 40 -40 38 -10 C38 30 22 56 0 62 C16 30 20 -30 14 -86Z" fill="#000" opacity=".16"/>'
    g += '<path d="M-24 -66 Q-8 -84 16 -82" stroke="#fff" stroke-width="6" fill="none" opacity=".28" stroke-linecap="round"/>'
    g += '<path d="M-34 -4 Q-24 18 -14 30 M34 -4 Q24 18 14 30" stroke="#000" stroke-width="8" fill="none" opacity=".2" stroke-linecap="round"/>'          # mejillas hundidas
    g += '<path d="M-30 -18 Q-18 -26 -6 -16 M30 -18 Q18 -26 6 -16" stroke="#000" stroke-width="9" fill="none" opacity=".4" stroke-linecap="round"/>'        # cejas
    for sx in (-1, 1): g += f'<ellipse cx="{sx * 17}" cy="-6" rx="13" ry="9" fill="#0a0a10" transform="rotate({-sx * 12} {sx * 17} -6)"/>'
    if eyes: g += f'<g id="{i}-eyes">' + ojos_brasa(i, 0, -6, .62, gap=27.4, cls="eb", k=9, op=.85, rot=9, halo=70) + '</g>'
    g += '<path d="M-5 14 L-3 24 M5 14 L3 24" stroke="#000" stroke-width="3.4" opacity=".5" stroke-linecap="round"/>'
    if mouth: g += '<path d="M-17 40 Q0 47 17 40" stroke="#1a1214" stroke-width="3.6" fill="none" stroke-linecap="round"/>' + "".join(f'<path d="M{mx} 41 l1 7" stroke="#d8d8c0" stroke-width="2.6" opacity=".8"/>' for mx in (-10, -4, 3, 9))
    return g + '</g>'

def espectro(i, p, x, y, s=1.0, *, flip=1, tint=None, face="front", eyes=True, axe=None, axs=1.2, shadow=True, arms="down"):
    """el Hachador Perdido: ≈ 830 px de alto a s=1 (pies en (0,0), cabeza en y≈−770). Rig: {i}-pos > {i} > {i}-body {i}-head {i}-eyes {i}-aL {i}-aR {i}-ax {i}-lL {i}-lR.
    axe = giro del hacha en la mano derecha (180 = cabeza abajo, 0 = arriba; None = sin hacha)."""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    if shadow: g += '<ellipse cx="0" cy="4" rx="80" ry="12" fill="#000" opacity=".4"/>'
    leg = (f'<path d="M-15 0 Q-18 190 -11 366 L-13 380 L13 380 L11 366 Q16 190 15 0Z" fill="{ES_CLO}"/><path d="M-15 0 Q-18 190 -11 366" stroke="{ES_RIM}" stroke-width="2.4" fill="none" opacity=".5"/>'
           f'<path d="M-13 330 l5 22 l5 -16 l6 24 l6 -20" stroke="{ES_CLO2}" stroke-width="4" fill="none"/><ellipse cx="2" cy="378" rx="25" ry="8" fill="{ES_SK}"/><path d="M-20 376 q-3 6 0 8 M-6 380 q-1 6 2 8 M8 380 q1 6 4 8" stroke="#000" stroke-width="2" opacity=".3"/>')
    g += limb(f"{i}-lL", -22, -380, leg) + limb(f"{i}-lR", 22, -380, leg)
    # torso
    g += f'<g id="{i}-body"><path d="M-48 -690 Q0 -708 48 -690 L36 -396 Q0 -386 -36 -396Z" fill="{ES_CLO}"/><path d="M-48 -690 L-36 -396" stroke="{ES_RIM}" stroke-width="2.6" opacity=".5" fill="none"/>'
    g += f'<path d="M14 -690 Q40 -690 48 -690 L36 -396 Q18 -392 10 -394Z" fill="#000" opacity=".25"/>'
    g += f'<path d="M-20 -640 l16 6 l-8 26 Z M12 -560 l20 4 l-10 30 Z M-26 -500 l14 3 l-6 24Z" fill="{ES_SK}" opacity=".55"/><path d="M-22 -600 Q0 -590 22 -600 M-24 -570 Q0 -560 24 -570" stroke="#000" stroke-width="3.6" opacity=".25" fill="none"/>'
    g += f'<path d="M-36 -404 Q0 -394 36 -404 L38 -388 Q0 -378 -38 -388Z" fill="#3a2a1a"/><path d="M-30 -396 q4 20 0 40 M-12 -394 q-3 24 -6 44 M10 -394 q4 24 8 40" stroke="{ES_CLO2}" stroke-width="5" fill="none"/>'
    g += f'<rect x="-10" y="-724" width="20" height="40" rx="9" fill="{ES_SK}"/></g>'
    # brazos largos con manos de rana
    sleeve = f'<path d="M-16 0 Q-19 70 -14 150 L14 150 Q19 70 16 0Z" fill="{ES_CLO}"/><path d="M-14 148 l4 16 l5 -12 l5 16 l5 -14 l5 12 l4 -18Z" fill="{ES_CLO}"/>'
    forearm = f'<path d="M-9 150 Q-12 240 -7 372 L7 372 Q12 240 9 150Z" fill="{ES_SK}"/><path d="M4 150 Q8 240 5 372 L7 372 Q12 240 9 150Z" fill="#000" opacity=".14"/>'
    hand = mano_rana(None, 0, 372, .5, 180, skin="#8f9c8a", dk="#4a5748")
    axe_svg = ""
    if axe is not None: axe_svg = f'<g id="{i}-ax"><g transform="translate(0,382)">' + hacha(0, 0, axs, axe) + '</g></g>'
    g += limb(f"{i}-aL", -50, -684, sleeve + forearm + hand) + limb(f"{i}-aR", 50, -684, sleeve + forearm + hand + axe_svg)
    g += f'<g transform="translate(0,-770)">{_esp_head(i, p, eyes)}</g>'
    return g + '</g></g>'

def espectro_busto(i, p, x, y, s=1.0, *, eyes=True, tint=None, mouth=True):
    """cabeza y hombros del espectro para el primer plano; cabeza centrada en (x,y)"""
    g = f'<g transform="translate({x},{y}) scale({s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    g += f'<path d="M-36 84 C-100 100 -152 142 -178 232 L-192 340 L192 340 L178 232 C152 142 100 100 36 84Z" fill="{ES_CLO}"/>'
    g += f'<path d="M-36 84 C-100 100 -152 142 -178 232 L-192 340" stroke="{ES_RIM}" stroke-width="4" fill="none" opacity=".55"/><path d="M40 90 C104 106 156 150 180 236 L192 340 L120 340 C130 220 100 130 40 90Z" fill="#000" opacity=".22"/>'
    g += f'<path d="M-34 90 Q0 200 34 90Z" fill="{ES_SK}" opacity=".75"/><path d="M-62 98 L-34 152 L-12 96Z M62 98 L34 152 L12 96Z" fill="#232733"/>'
    g += '<path d="M-20 130 Q0 138 20 130 M-24 152 Q0 160 24 152 M-26 174 Q0 182 26 174" stroke="#000" stroke-width="3.4" opacity=".25" fill="none"/>'
    g += f'<path d="M-130 190 l30 18 l-8 40 Z M96 210 l34 -8 l-2 36Z" fill="{ES_SK}" opacity=".35"/>'
    g += f'<rect x="-20" y="38" width="40" height="64" rx="14" fill="{ES_SK}"/><path d="M-20 70 Q0 82 20 70" stroke="#000" stroke-width="5" opacity=".2" fill="none"/>'
    g += _esp_head(i, p, eyes, mouth) + '</g></g>'
    return g

# ---------------------------------------------------------------- ataúd, silueta de hombre, astillas, troncos, cruz, herramientas
def ataud(i, x, y, s=1.0, rot=0, *, wood="#dcb47c", edge="#a8794a", dark="#7a5530", cross=True, cls=None):
    """ataúd de madera recién cortada visto desde arriba con un poco de grosor (≈ 150 × 380 a s=1), cabecera arriba"""
    pts = [(-40, -190), (40, -190), (76, -70), (54, 190), (-54, 190), (-76, -70)]; off = 24
    po = lambda dy=0: " ".join(f"{a},{b + dy}" for a, b in pts)
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"' + (f' class="{cls}"' if cls else "") + f'><g id="{i}">'
    g += f'<ellipse cx="0" cy="{190 + off + 10}" rx="104" ry="15" fill="#000" opacity=".35"/>'
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
        g += f'<polygon points="{a},{b} {c},{d} {c},{d + off} {a},{b + off}" fill="{dark}"/>'
    g += f'<polygon points="{po(off)}" fill="{dark}"/><polygon points="{po()}" fill="{wood}"/>'
    g += f'<polygon points="{po()}" fill="none" stroke="{edge}" stroke-width="5" stroke-linejoin="round"/>'
    g += f'<polygon points="-26,-166 26,-166 56,-66 40,166 -40,166 -56,-66" fill="none" stroke="{edge}" stroke-width="3.4" stroke-linejoin="round" opacity=".8"/>'
    g += "".join(f'<path d="M{gx} -150 Q{gx + 6} 0 {gx - 3} 160" stroke="{edge}" stroke-width="2.6" fill="none" opacity=".42"/>' for gx in (-30, -12, 8, 28))
    g += '<path d="M-60 -60 L-44 160" stroke="#fff" stroke-width="7" opacity=".28" stroke-linecap="round"/>'
    if cross: g += f'<path d="M0 -118 L0 -40 M-24 -92 L24 -92" stroke="{dark}" stroke-width="12" stroke-linecap="round" opacity=".8"/><path d="M0 -118 L0 -40 M-24 -92 L24 -92" stroke="{edge}" stroke-width="4" stroke-linecap="round" opacity=".9"/>'
    g += "".join(f'<circle cx="{cx}" cy="{cy}" r="4.4" fill="{dark}"/>' for cx, cy in ((-34, -150), (34, -150), (-48, 156), (48, 156)))
    return g + '</g></g>'

def silueta_hombre(x, y, s=1.0, *, col="#ffe9a8", cls="sh", rot=0):
    """contorno de un hombre tendido (cabeza arriba) para mostrar «su medida»: ≈ 340 de alto a s=1"""
    d = ("M0 -170 a30 32 0 1 1 .1 0Z M-34 -126 L34 -126 Q46 -126 48 -100 L50 -20 L36 -20 L34 -80 L30 40 L30 168 L6 168 L4 40 L-4 40 L-6 168 L-30 168 L-30 40 L-34 -80 L-36 -20 L-50 -20 L-48 -100 Q-46 -126 -34 -126Z")
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})" class="{cls}"><path d="{d}" fill="{col}" opacity=".16"/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="5" stroke-linejoin="round" stroke-dasharray="14 9" opacity=".95"/></g>')

def astillas(p, x, y, n=14, seed=3, *, cls="ast", spread=150, col="#e8c88a", col2="#c89a5a"):
    """astillas de madera repartidas alrededor de (x,y); clase .{p}-{cls} (CHIPS las lanza)"""
    r = R(seed); o = ""
    for k in range(n):
        a = r.uniform(0, 2 * math.pi); d = r.uniform(.25, 1) * spread; px = x + math.cos(a) * d; py = y + math.sin(a) * d * .55
        L = r.uniform(12, 30); w = r.uniform(4, 8); rot = r.uniform(0, 180)
        o += f'<g class="{p}-{cls}" transform="translate({px:.0f},{py:.0f}) rotate({rot:.0f})"><path d="M{-L} 0 L{L} {-w * .5:.1f} L{L * .8:.0f} {w * .5:.1f}Z" fill="{col if k % 3 else col2}"/></g>'
    return o

def CHIPS(p, t, *, cls="ast", up=70, dur=.9):
    """las astillas saltan hacia arriba y se desvanecen; ojo: el <g> trae su translate, así que se anima solo la opacidad y se mueve un <g> hijo vacío no existe → solo opacidad + escala"""
    return FT(f".{p}-{cls}", {"opacity": 0, "scale": .4}, {"opacity": 1, "scale": 1, "duration": .12, "ease": "power2.out", "stagger": .015, "immediateRender": False}, round(t, 3)) + TO(f".{p}-{cls}", {"opacity": 0, "duration": dur, "ease": "power1.in", "stagger": .015}, round(t + .25, 3))

def pila_troncos(x, y, s=1.0, *, n=(4, 3, 2), col="#5a3a24", end="#d8b27a", cls=None):
    """pila de troncos cortados vistos de frente (por las puntas); pies en (x,y)"""
    g = f'<g transform="translate({x},{y}) scale({s})"' + (f' class="{cls}"' if cls else "") + '><ellipse cx="0" cy="6" rx="250" ry="16" fill="#000" opacity=".35"/>'
    for row, cnt in enumerate(n):
        for k in range(cnt):
            cx = (k - (cnt - 1) / 2) * 112; cy = -46 - row * 96
            g += (f'<circle cx="{cx}" cy="{cy}" r="52" fill="{col}"/><circle cx="{cx}" cy="{cy}" r="43" fill="{end}"/><circle cx="{cx}" cy="{cy}" r="31" fill="none" stroke="#a8844e" stroke-width="3"/>'
                  f'<circle cx="{cx}" cy="{cy}" r="17" fill="none" stroke="#a8844e" stroke-width="3"/><circle cx="{cx}" cy="{cy}" r="5" fill="#8a6a3a"/>')
    return g + '</g>'

def cruz_morada(x, y, s=1.0, *, cls=None, cloth="#5a2a78", wood="#3a2a1e"):
    """cruz de madera con el paño morado de Viernes Santo; pie en (x,y), alto ≈ 640·s"""
    return (f'<g transform="translate({x},{y}) scale({s})"' + (f' class="{cls}"' if cls else "") + f'><rect x="-18" y="-640" width="36" height="640" rx="5" fill="{wood}"/><rect x="-150" y="-520" width="300" height="34" rx="5" fill="{wood}"/>'
            f'<path d="M-18 -560 L-90 -486 Q-100 -420 -70 -330 Q-44 -400 -18 -330 Q0 -250 18 -330 Q44 -420 70 -330 Q100 -420 90 -486 L18 -560Z" fill="{cloth}"/>'
            f'<path d="M-18 -560 L-90 -486 Q-100 -420 -70 -330" stroke="#a87ac8" stroke-width="4" fill="none" opacity=".6"/><rect x="-18" y="-640" width="9" height="640" fill="#fff" opacity=".08"/></g>')

def herramientas_pared(x, y, s=1.0, *, cls=None):
    """pared de tablas con el hacha, el machete y el serrucho colgados de clavos; centro del hacha ≈ (x, y)"""
    g = f'<g transform="translate({x},{y}) scale({s})"' + (f' class="{cls}"' if cls else "") + '><rect x="-330" y="-420" width="660" height="780" fill="#4a2e1c"/>'
    g += "".join(f'<path d="M{-330 + k * 110} -420 L{-330 + k * 110} 360" stroke="#1a0e08" stroke-width="4" opacity=".6"/>' for k in range(1, 6))
    g += '<rect x="-330" y="-420" width="660" height="780" fill="none" stroke="#2a1a10" stroke-width="10"/>'
    g += "".join(f'<circle cx="{cx}" cy="{cy}" r="7" fill="#aab6c6"/>' for cx, cy in ((-110, -300), (150, -300), (-230, -250)))
    g += hacha(-110, -150, .92, 0) + machete(150, -120, .9, 180) + f'<g transform="translate(-230,-90)"><path d="M0 -60 L0 90 L86 90 Z" fill="#aab6c6"/><path d="M0 -60 L0 90" stroke="#fff" stroke-width="3" opacity=".5"/><rect x="-26" y="-70" width="40" height="22" rx="6" fill="#6a4426"/></g>'
    g += cruz_palma(0, 130, 1.0)
    return g + '</g>'

def cruz_palma(x, y, s=1.0):
    """cruz tejida con hojas de palma (Semana Santa)"""
    g = f'<g transform="translate({x},{y}) scale({s})"><path d="M0 -150 L0 120 M-80 -70 L80 -70" stroke="#8aa04a" stroke-width="22" stroke-linecap="round"/><path d="M0 -150 L0 120 M-80 -70 L80 -70" stroke="#c8d27a" stroke-width="7" stroke-linecap="round" opacity=".7"/>'
    g += "".join(f'<path d="M-10 {yy} L10 {yy + 10}" stroke="#4a5a22" stroke-width="3" opacity=".6"/>' for yy in range(-130, 110, 24))
    return g + '</g>'

def ESTRELLA(p, cx, cy, s=1.0, *, cls="imp", col="#fff1b0", n=11, r0=44, r1=120, seed=2):
    """destello de impacto (estrella de puntas) con la clase .{p}-{cls}"""
    r = R(seed); pts = []
    for k in range(n * 2):
        a = math.pi * k / n; rr = (r1 if k % 2 == 0 else r0) * (r.uniform(.78, 1.1) if k % 2 == 0 else 1)
        pts.append(f"{cx + math.cos(a) * rr * s:.0f},{cy + math.sin(a) * rr * s:.0f}")
    return f'<g class="{p}-{cls}" opacity="0"><polygon points="{" ".join(pts)}" fill="{col}" opacity=".92"/><circle cx="{cx}" cy="{cy}" r="{r0 * .9 * s:.0f}" fill="#fff"/></g>'

def IMPACTO(p, t, *, cls="imp", sc=1.25, hold=.07, out=.3, svg_origin=None):
    """pop del destello: aparece, crece y se apaga"""
    return (FT(f".{p}-{cls}", {"opacity": 0, "scale": .3, "svgOrigin": svg_origin or "0 0"} if svg_origin else {"opacity": 0, "scale": .3}, {"opacity": 1, "scale": sc, "duration": .07, "ease": "power2.out", "immediateRender": False}, round(t, 3))
            + TO(f".{p}-{cls}", {"opacity": 0, "scale": sc * 1.2, "duration": out, "ease": "power2.in"}, round(t + hold, 3)))

def TOC(p, cid, txt, x, y, t0, *, size=130, col="#ffe9b0", rot=-8, out=None, stroke="#1a0e08"):
    """palabra de sonido grande («¡TOC!») centrada en (x,y). Va dentro de un <div> fijo: solo se anima escala/rotación/opacidad. -> (html, css, js)"""
    html = f'<div id="{cid}-w" class="toc-w"><div id="{cid}" class="toc">{txt}</div></div>'
    css = (f'#{cid}-w {{ position:absolute; left:{x}px; top:{int(y - size * .6)}px; width:0; height:0; }} #{cid} {{ position:absolute; left:-420px; width:840px; top:0; text-align:center; font-family:"Oswald",sans-serif; font-weight:700; '
           f'font-size:{size}px; line-height:1.1; letter-spacing:.04em; color:{col}; -webkit-text-stroke:5px {stroke}; paint-order:stroke fill; text-shadow:0 6px 24px rgba(0,0,0,.8); opacity:0; }}')
    js = FT(f"#{cid}", {"opacity": 0, "scale": .3, "rotation": rot - 8}, {"opacity": 1, "scale": 1, "rotation": rot, "duration": .22, "ease": "back.out(2.4)", "immediateRender": False}, round(t0, 3))
    if out is not None: js += TO(f"#{cid}", {"opacity": 0, "scale": 1.2, "duration": .25, "ease": "power1.in"}, round(out, 3))
    return html, css, js

def GOLPE(p, t, *, cx=None, shake=10, flash=None):
    """temblor de cámara sincronizado con un golpe + (opcional) destello de pantalla"""
    return SHAKE(p, t, shake, 6, .05)

# ---------------------------------------------------------------- personajes de la minihistoria y de la leyenda
def JOVEN(i, p, x, y, s=1.0, *, face="front", state="calm", tint=None, flip=1, axe=180, **kw):
    """el joven del hato de Cojedes: más claro de ropa que el hachador, sombrero de paja y hacha"""
    return HAC(i, p, x, y, s, face=face, state=state, tint=tint, flip=flip, axe=axe, shirt="#d8cfae", pants="#4a4a56", mustache=False, **kw)

def VIEJOS(i, p, x, y, s=1.0, *, face="front", state="calm", tint=None, flip=1, who="abuela", **kw):
    if who == "abuela": return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#c9966e", hair="#d8d4cc", shirt="#e8dcc0", skirt="#6a3a4a", flip=flip, tint=tint, old=True, hairstyle="bun", **kw)
    return person(i, p, x, y, s, "man", face, state, hat=True, skin="#b07a55", hair="#d8d4cc", shirt="#d8d2c0", pants="#3b3029", flip=flip, tint=tint, old=True, **kw)

def LARGA(p, i, t0, t1, *, rot=-160):
    """sube el brazo del espectro con el hacha: aR + ax a la vez"""
    return "".join(FT(f"#{i}-{n}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": rot, "duration": t1 - t0, "ease": "power2.out", "immediateRender": False}, round(t0, 3)) for n in ("aR", "ax"))

def ESHACHAZOS(i, times, *, up=-150, dn=18, tup=.5, tdn=.14, hold=.1):
    """hachazos del espectro (el hacha va dentro de su brazo {i}-aR): sube, cae de golpe y vuelve. `times` = inicio de cada tanda (el impacto cae en t + tup + hold)"""
    js = ""
    for t in times:
        for a0, a1, du, e, tt in ((0, up, tup, "power2.out", t), (up, dn, tdn, "power3.in", t + tup + hold), (dn, 0, .3, "power2.out", t + tup + hold + tdn)):
            js += FT(f"#{i}-aR", {"rotation": a0, "svgOrigin": "0 0"}, {"rotation": a1, "duration": du, "ease": e, "immediateRender": False}, round(tt, 3))
    return js

def COPAS_L(x0, x1, y, *, col="#050a12", seed=4, h=60):
    """franja baja de monte (copas oscuras) en el horizonte, entre x0 y x1"""
    r = R(seed); o = ""; x = x0
    while x < x1:
        rx = r.randint(46, 92); o += f'<ellipse cx="{x}" cy="{y - r.randint(0, h)}" rx="{rx}" ry="{r.randint(34, 62)}" fill="{col}"/>'; x += int(rx * .8)
    return f'<g>{o}</g>'


# =========================================================== AYUDANTES · EP. 21 (El Tirano Aguirre)
# arte propio del episodio: fuego fatuo, busto de Aguirre, morrión, retrato del rey, bergantín, sello de cera, hombre sentado, pueblo de 1561, llanura sin luna

def _morrion(dark=False, w=1.0):
    """morrión español (casco de ala curva con cresta) centrado en (0,0): cúpula arriba, ala abajo. Ancho ≈ 250·w"""
    a, b, c = ("#2c333f", "#161a22", "#5d6879") if dark else ("#9aa6b8", "#4d586b", "#e4ecf8")
    return (f'<g transform="scale({w})"><path d="M-128 -4 Q-70 40 0 34 Q70 40 128 -4 Q96 18 0 22 Q-96 18 -128 -4Z" fill="{b}"/>'
            f'<path d="M-96 -6 Q-98 -92 0 -110 Q98 -92 96 -6 Q60 14 0 14 Q-60 14 -96 -6Z" fill="{a}" stroke="{b}" stroke-width="3"/>'
            f'<path d="M-6 -118 Q0 -150 6 -118 Q4 -60 8 -10 L-8 -10 Q-4 -60 -6 -118Z" fill="{c}" opacity=".85"/>'
            f'<path d="M-70 -64 Q-40 -96 -14 -100" stroke="#fff" stroke-width="6" fill="none" opacity=".35" stroke-linecap="round"/>'
            f'<circle cx="-78" cy="-14" r="5" fill="#d8b24a"/><circle cx="78" cy="-14" r="5" fill="#d8b24a"/><circle cx="0" cy="-2" r="5" fill="#d8b24a"/></g>')

def morrion(x, y, s=1.0, rot=0, dark=False, cls=None):
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"' + (f' class="{cls}"' if cls else "") + f'>{_morrion(dark)}</g>'

def espada_suelo(x, y, s=1.0, rot=0, cls=None):
    """espada clavada en la tierra: la punta está en (x,y) y la empuñadura arriba"""
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"' + (f' class="{cls}"' if cls else "") +
            '><path d="M0 0 L-9 -40 L-9 -330 L9 -330 L9 -40Z" fill="#aeb8c8"/><path d="M-9 -40 L-9 -330 L-2 -330 L-2 -40Z" fill="#fff" opacity=".4"/>'
            '<rect x="-52" y="-352" width="104" height="16" rx="6" fill="#8a6a2a"/><rect x="-9" y="-436" width="18" height="86" rx="6" fill="#4a2e1c"/><circle cx="0" cy="-446" r="16" fill="#c9a24a"/></g>')

def fuego_fatuo(i, p, x, y, s=1.0, *, cold=True, eyes=False, helm=False, tail=True, glow_r=260, sparks=8):
    """fuego fatuo: llama blanco-azulada sin cuerpo que flota. Base de la llama en (0, 90)·s, centro en (0,0). ids {i}-pos > {i}: -gl (brillo), -fl (llama), -cr (núcleo), -wp (estelas), -sp (chispas), -eyes (ojos rojos), -helm (casco dentro de la llama)"""
    c = ("#f2fbff", "#a8d8ff", "#4a86e0", "#cfeaff") if cold else ("#fff6d8", "#ffd27a", "#e8761e", "#ffe6b0")
    g = (f'<g id="{i}-pos" transform="translate({x},{y}) scale({s})"><g id="{i}">'
         f'<defs><radialGradient id="{i}-g1"><stop offset="0" stop-color="{c[3]}" stop-opacity=".95"/><stop offset=".3" stop-color="{c[1]}" stop-opacity=".42"/><stop offset="1" stop-color="{c[2]}" stop-opacity="0"/></radialGradient>'
         f'<linearGradient id="{i}-g2" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{c[2]}"/><stop offset=".45" stop-color="{c[1]}"/><stop offset="1" stop-color="{c[0]}"/></linearGradient></defs>'
         f'<g id="{i}-gl"><circle cx="0" cy="0" r="{glow_r}" fill="url(#{i}-g1)"/></g>')
    if tail:
        g += (f'<g id="{i}-wp"><path d="M-24 70 Q-70 150 -40 250 Q-30 170 -8 96Z" fill="{c[1]}" opacity=".32"/><path d="M26 74 Q76 140 52 238 Q36 160 12 96Z" fill="{c[1]}" opacity=".26"/>'
              f'<path d="M0 84 Q-14 170 6 280 Q22 170 8 90Z" fill="{c[3]}" opacity=".22"/></g>')
    g += (f'<g id="{i}-fl"><path d="M0 92 C-74 92 -92 22 -58 -42 C-40 -74 -14 -96 -6 -158 C22 -108 42 -86 60 -34 C92 26 74 92 0 92Z" fill="url(#{i}-g2)"/>'
          f'<path d="M0 82 C-46 82 -58 30 -34 -18 C-20 -44 -6 -58 0 -96 C14 -60 30 -42 38 -10 C58 32 46 82 0 82Z" fill="{c[3]}" opacity=".85"/></g>'
          f'<g id="{i}-cr"><ellipse cx="0" cy="34" rx="22" ry="34" fill="#fff" opacity=".9"/></g>')
    if helm:
        g += f'<g id="{i}-helm" opacity=".0"><g transform="translate(0,6) scale(.5)" opacity=".62">{_morrion(True)}</g><path d="M-30 12 Q0 80 30 12 Q10 40 0 44 Q-10 40 -30 12Z" fill="#06101c" opacity=".55"/></g>'
    if eyes:
        g += (f'<g id="{i}-eyes" opacity="0"><ellipse cx="-27" cy="22" rx="11" ry="4.6" fill="#ff2a14"/><ellipse cx="27" cy="22" rx="11" ry="4.6" fill="#ff2a14"/>'
              f'<ellipse cx="-27" cy="22" rx="19" ry="10" fill="#ff3a1c" opacity=".3"/><ellipse cx="27" cy="22" rx="19" ry="10" fill="#ff3a1c" opacity=".3"/></g>')
    r = R(sum(map(ord, i)) % 97 + 3)
    for k in range(sparks):
        a = r.uniform(0, 6.28); d = r.uniform(70, 150)
        g += f'<circle class="{i}-sp" cx="{d * math.cos(a):.0f}" cy="{d * math.sin(a) - 20:.0f}" r="{r.uniform(2.4, 5):.1f}" fill="{c[3]}" opacity=".0"/>'
    return g + '</g></g>'

def FFJS(i, d, per=.7, seed=2):
    """parpadeo del fuego fatuo: la llama se estira, el brillo vacila, las chispas suben"""
    js = FT(f"#{i}-fl", {"scaleY": .93, "scaleX": 1.04, "svgOrigin": "0 92"}, {"scaleY": 1.08, "scaleX": .94, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)
    js += FLK(f"#{i}-gl", d, .62, 1.0, .13, seed) + FT(f"#{i}-wp", {"y": 0, "opacity": .75}, {"y": 14, "opacity": 1, "duration": per * 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * 1.3)))}, 0)
    js += FT(f".{i}-sp", {"y": 0, "opacity": 0}, {"y": -90, "opacity": .9, "duration": 1.3, "ease": "power1.out", "stagger": .21, "repeat": max(1, int(d / 1.6)), "immediateRender": False}, 0)
    return js

def aguirre_busto(i, p, x, y, s=1.0, *, tint=None, hard=True, flip=1, eyes_glow=True):
    """Lope de Aguirre: busto con morrión oscuro, gorguera blanca, barba entrecana y mirada dura. Centro de la cara en (0,0); gorguera en y≈150; hombros hasta y≈330. Ids {i}-pos > {i}: -eyes (brillo de los ojos)"""
    g = (f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">')
    g += (f'<defs><linearGradient id="{i}-sk" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#e0b690"/><stop offset=".55" stop-color="#c79a78"/><stop offset="1" stop-color="#8a5f46"/></linearGradient></defs>')
    # hombros y coraza oscura con forro rojo
    g += ('<path d="M-250 340 Q-240 190 -120 160 L120 160 Q240 190 250 340Z" fill="#171b24"/><path d="M-250 340 Q-240 190 -120 160 L-96 190 Q-190 230 -196 340Z" fill="#2a3040"/>'
          '<path d="M-110 168 L0 250 L110 168" stroke="#3a4254" stroke-width="5" fill="none"/><path d="M-196 340 Q-190 230 -96 190" stroke="#6a1818" stroke-width="10" fill="none" opacity=".8"/>')
    # gorguera
    g += '<ellipse cx="0" cy="150" rx="118" ry="38" fill="#cfc8b4"/>'
    for k in range(13): g += f'<ellipse cx="{-108 + k * 18}" cy="{158 + 8 * math.sin(k)}" rx="14" ry="22" fill="#efe9d8" stroke="#bdb59c" stroke-width="2"/>'
    # cuello y cara
    g += ('<rect x="-40" y="86" width="80" height="80" rx="20" fill="#b08868"/>'
          '<path d="M-74 -40 Q-84 40 -52 96 Q-24 150 0 152 Q24 150 52 96 Q84 40 74 -40 Q60 -86 0 -88 Q-60 -86 -74 -40Z" fill="url(#' + i + '-sk)"/>')
    # barba entrecana y bigote
    g += ('<path d="M-70 20 Q-76 110 -26 150 Q0 168 26 150 Q76 110 70 20 Q50 70 24 76 Q0 66 -24 76 Q-50 70 -70 20Z" fill="#3a302a"/>'
          '<path d="M-52 60 Q-40 120 -16 146 M52 60 Q40 120 16 146 M0 100 L0 150" stroke="#b8b0a2" stroke-width="5" fill="none" opacity=".55" stroke-linecap="round"/>'
          '<path d="M-52 46 Q-30 22 0 38 Q30 22 52 46 Q30 62 0 54 Q-30 62 -52 46Z" fill="#2a221e"/>')
    # boca (dura), nariz, mejillas
    g += ('<path d="M-22 68 Q0 62 22 68" stroke="#2a1410" stroke-width="5" fill="none" stroke-linecap="round"/>'
          '<path d="M-6 -14 Q-20 24 -8 36 Q4 40 14 34" stroke="#7a4f38" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M12 -8 Q24 22 14 34" stroke="#fff" stroke-width="3" fill="none" opacity=".18"/>'
          '<path d="M-62 30 Q-48 56 -36 40" stroke="#6a4430" stroke-width="4" fill="none" opacity=".5"/><path d="M62 30 Q48 56 36 40" stroke="#6a4430" stroke-width="4" fill="none" opacity=".5"/>')
    # cejas, ojos hundidos
    g += ('<path d="M-60 -22 Q-34 -44 -8 -26" stroke="#241812" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M60 -22 Q34 -44 8 -26" stroke="#241812" stroke-width="12" fill="none" stroke-linecap="round"/>'
          '<ellipse cx="-34" cy="-6" rx="22" ry="12" fill="#2a1a14" opacity=".55"/><ellipse cx="34" cy="-6" rx="22" ry="12" fill="#2a1a14" opacity=".55"/>'
          '<ellipse cx="-34" cy="-5" rx="14" ry="7.5" fill="#efe6d0"/><ellipse cx="34" cy="-5" rx="14" ry="7.5" fill="#efe6d0"/>'
          '<circle cx="-32" cy="-5" r="6.4" fill="#16100c"/><circle cx="36" cy="-5" r="6.4" fill="#16100c"/><circle cx="-30" cy="-7" r="2" fill="#fff"/><circle cx="38" cy="-7" r="2" fill="#fff"/>'
          '<path d="M36 -40 L48 -2" stroke="#9a5a48" stroke-width="3" fill="none" opacity=".65"/>')
    if eyes_glow: g += f'<g id="{i}-eyes" opacity="0"><ellipse cx="-33" cy="-5" rx="22" ry="12" fill="#ff3a1c" opacity=".6"/><ellipse cx="35" cy="-5" rx="22" ry="12" fill="#ff3a1c" opacity=".6"/><ellipse cx="-33" cy="-5" rx="9" ry="5" fill="#ffb09a"/><ellipse cx="35" cy="-5" rx="9" ry="5" fill="#ffb09a"/></g>'
    # morrión encima
    g += f'<g transform="translate(0,-74) scale(1.28)">{_morrion(True)}</g>'
    return g + '</g></g>'

def retrato_rey(i, x, y, s=1.0, *, w=300, h=400, crack=True):
    """retrato enmarcado del rey Felipe II (traje negro, gorguera, barba rubia, collar del Toisón): centro del cuadro en (0,0). Ids {i}-pos > {i}: -cr (grieta, opacity 0), -fr (marco)"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s})"><g id="{i}"><rect x="{-w/2 - 30}" y="{-h/2 - 30}" width="{w + 60}" height="{h + 60}" rx="10" fill="#000" opacity=".35" transform="translate(12,16)"/>'
    g += (f'<g id="{i}-fr"><rect x="{-w/2 - 30}" y="{-h/2 - 30}" width="{w + 60}" height="{h + 60}" rx="10" fill="#8a6a22"/><rect x="{-w/2 - 20}" y="{-h/2 - 20}" width="{w + 40}" height="{h + 40}" rx="6" fill="#d8b24a"/>'
          f'<rect x="{-w/2 - 8}" y="{-h/2 - 8}" width="{w + 16}" height="{h + 16}" rx="3" fill="#6a4a16"/></g><rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" fill="#1a1612"/>')
    g += (f'<path d="M{-w/2} {h/2} L{-w/2} {h/2 - 120} Q{-w/2 + 30} {h/2 - 190} -70 {h/2 - 200} L70 {h/2 - 200} Q{w/2 - 30} {h/2 - 190} {w/2} {h/2 - 120} L{w/2} {h/2}Z" fill="#0c0b0a"/>'
          f'<ellipse cx="0" cy="{h/2 - 186}" rx="86" ry="26" fill="#e9e3d2"/>')
    for k in range(9): g += f'<ellipse cx="{-72 + k * 18}" cy="{h/2 - 178}" rx="10" ry="15" fill="#f6f1e2" stroke="#c8c0aa" stroke-width="1.6"/>'
    g += (f'<g transform="translate(0,{-h/2 + 150})"><path d="M-48 -30 Q-52 40 -24 80 Q0 96 24 80 Q52 40 48 -30 Q36 -70 0 -72 Q-36 -70 -48 -30Z" fill="#e4c4a6"/>'
          '<path d="M-44 20 Q-40 90 0 104 Q40 90 44 20 Q24 56 0 54 Q-24 56 -44 20Z" fill="#c8a35e"/><path d="M-26 40 Q0 28 26 40 Q0 50 -26 40Z" fill="#b8924a"/>'
          '<path d="M-34 -10 Q-20 -22 -8 -12 M34 -10 Q20 -22 8 -12" stroke="#5a4030" stroke-width="5" fill="none" stroke-linecap="round"/>'
          '<circle cx="-20" cy="2" r="5" fill="#2a1a10"/><circle cx="20" cy="2" r="5" fill="#2a1a10"/><path d="M0 4 Q-8 24 2 30" stroke="#a87a60" stroke-width="3.4" fill="none"/>'
          '<path d="M-60 -50 Q0 -120 60 -50 Q0 -64 -60 -50Z" fill="#0c0b0a"/><path d="M-34 -74 Q0 -92 34 -74 L28 -60 Q0 -70 -28 -60Z" fill="#161412"/></g>')
    g += f'<path d="M-60 {h/2 - 162} Q0 {h/2 - 120} 60 {h/2 - 162}" stroke="#d8b24a" stroke-width="8" fill="none"/><circle cx="0" cy="{h/2 - 118}" r="11" fill="#d8b24a"/>'
    if crack: g += f'<path id="{i}-cr" d="M{-w/2 + 20} {-h/2 + 10} L-30 -80 L10 -30 L-46 40 L20 100 L-10 {h/2 - 30}" stroke="#f6f1de" stroke-width="5" fill="none" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" opacity=".95"/>'
    return g + '</g></g>'

def sello_cera(x, y, s=1.0, cls=None, col="#a8201c"):
    """sello de cera roja (círculo irregular con un escudo)"""
    return (f'<g transform="translate({x},{y}) scale({s})"' + (f' class="{cls}"' if cls else "") + f'><path d="M0 -50 Q30 -58 46 -30 Q64 0 40 34 Q10 62 -30 44 Q-62 20 -48 -22 Q-36 -50 0 -50Z" fill="{col}"/>'
            '<path d="M0 -50 Q30 -58 46 -30" stroke="#fff" stroke-width="5" fill="none" opacity=".3" stroke-linecap="round"/>'
            '<circle cx="0" cy="0" r="30" fill="none" stroke="#5a0e0c" stroke-width="4" opacity=".7"/><path d="M-14 -16 L14 -16 L14 6 Q0 24 -14 6Z" fill="none" stroke="#5a0e0c" stroke-width="4" opacity=".7"/></g>')

def barco(i, p, x, y, s=1.0, flip=1, tint=None, seed=3):
    """bergantín del siglo XVI: casco oscuro, mástil con vela cuadrada y cruz roja, bandera. ids {i}-pos > {i}: -rk (balanceo), -sail (vela), -flag (bandera)"""
    g = (f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}"><g id="{i}-rk">')
    g += ('<path d="M-210 -40 Q-190 60 -120 70 L150 70 Q220 56 250 -60 L216 -44 L-176 -44Z" fill="#2a1a10"/><path d="M-210 -40 L-176 -44 L216 -44 L250 -60 Q222 -30 150 -26 L-130 -26 Q-190 -28 -210 -40Z" fill="#4a2e1c"/>'
          '<path d="M-150 -6 L220 -6" stroke="#7a5230" stroke-width="5" opacity=".7"/><rect x="-6" y="-300" width="12" height="260" rx="4" fill="#2a1a10"/><rect x="-116" y="-290" width="232" height="9" rx="4" fill="#2a1a10"/>')
    g += (f'<g id="{i}-sail"><path d="M-112 -282 Q0 -250 112 -282 L100 -92 Q0 -66 -100 -92Z" fill="#efe6d0"/><path d="M-112 -282 Q0 -250 112 -282" stroke="#c8b890" stroke-width="3" fill="none"/>'
          '<path d="M-14 -246 L14 -246 L14 -214 L46 -214 L46 -186 L14 -186 L14 -126 L-14 -126 L-14 -186 L-46 -186 L-46 -214 L-14 -214Z" fill="#a8201c"/></g>')
    g += (f'<g id="{i}-flag"><path d="M6 -300 L-74 -318 Q-50 -300 -74 -280 L6 -290Z" fill="#c4302b"/></g>'
          '<path d="M-6 -300 L-190 -48 M6 -300 L196 -48 M0 -296 L-110 -90 M0 -296 L120 -90" stroke="#1a100a" stroke-width="2" opacity=".6"/></g></g></g>')
    return g

def sentado(i, p, x, y, s=1.0, *, flip=1, tint=None, hat=True, hair="#1a1410", shirt="#8a2a2a", pants="#3b3029", skin="#b98563", face="back"):
    """hombre sentado en el suelo visto de espaldas (o de frente con face='front'): ids {i}-pos > {i}: -body, -head, -hairf (pelo), -aL/-aR (manos sobre las rodillas)"""
    g = (f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
         '<ellipse cx="0" cy="6" rx="130" ry="18" fill="#000" opacity=".3"/>'
         f'<path d="M-110 0 Q-130 -60 -70 -86 L70 -86 Q130 -60 110 0Z" fill="{pants}"/><path d="M-100 -20 Q0 -4 100 -20" stroke="#000" stroke-opacity=".2" stroke-width="5" fill="none"/>'
         f'<g id="{i}-body"><path d="M-70 -80 Q-80 -190 -52 -240 L52 -240 Q80 -190 70 -80Z" fill="{shirt}"/><path d="M-60 -150 Q0 -136 60 -150" stroke="#000" stroke-opacity=".18" stroke-width="5" fill="none"/>'
         f'<path d="M-52 -240 Q0 -256 52 -240 L44 -216 Q0 -228 -44 -216Z" fill="#000" opacity=".12"/></g>'
         f'<path d="M-92 -128 Q-118 -84 -104 -40" stroke="{shirt}" stroke-width="30" fill="none" stroke-linecap="round" id="{i}-aL"/><path d="M92 -128 Q118 -84 104 -40" stroke="{shirt}" stroke-width="30" fill="none" stroke-linecap="round" id="{i}-aR"/>'
         f'<circle cx="-104" cy="-34" r="15" fill="{skin}"/><circle cx="104" cy="-34" r="15" fill="{skin}"/>'
         f'<g id="{i}-head"><rect x="-18" y="-262" width="36" height="30" rx="10" fill="{skin}"/><ellipse cx="0" cy="-300" rx="46" ry="52" fill="{skin}"/>')
    if face == "front":
        g += ('<ellipse cx="-17" cy="-300" rx="7" ry="9" fill="#16100c"/><ellipse cx="17" cy="-300" rx="7" ry="9" fill="#16100c"/><path d="M-14 -268 Q0 -262 14 -268" stroke="#4a2a1c" stroke-width="4" fill="none" stroke-linecap="round"/>'
              '<path d="M-34 -312 Q-18 -326 -6 -314 M34 -312 Q18 -326 6 -314" stroke="#2a1c14" stroke-width="5" fill="none" stroke-linecap="round"/>')
    if face != "front": g += f'<ellipse cx="0" cy="-298" rx="48" ry="51" fill="{hair}"/>'      # de espaldas: el pelo cubre la nuca
    g += f'<path id="{i}-hairf" d="M-48 -300 Q-52 -362 0 -366 Q52 -362 48 -300 Q40 -330 0 -334 Q-40 -330 -48 -300Z" fill="{hair}"/>'
    if hat: g += '<ellipse cx="0" cy="-342" rx="104" ry="22" fill="#d8c08a"/><path d="M-52 -344 Q-52 -402 0 -404 Q52 -402 52 -344Z" fill="#e6d3a0"/><rect x="-52" y="-360" width="104" height="12" fill="#5a3a22"/>'
    return g + '</g></g></g>'

# --- fondos
def BG_PB(p, pal="dusk", seed=5, hz=1260, lit=True, church_x=760, sun_xy=None, moon_xy=None, stars_n=0, rows=2):
    """pueblo colonial de 1561 en la llanura: casas bajas de adobe con ventanas encendidas, una iglesita, suelo de tierra y pasto. Clases .{p}-far .{p}-gr .{p}-fogb"""
    r = R(seed); s = defs(p, pal) + sky(p, pal) + (stars(p, seed, stars_n, 800) if stars_n else "")
    if sun_xy: s += sun(p, *sun_xy)
    if moon_xy: s += moon(p, *moon_xy)
    s += wisps(p, seed + 9, [260, 430, 600], "#c8a0a0" if pal == "dusk" else "#7d93cf", .16)
    s += f'<g class="{p}-far">' + hills(p, hz - 16, "#2a1c28" if pal == "dusk" else "#0b1626", seed + 2, 20) + '</g>'
    s += f'<defs><linearGradient id="{p}-gnd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{"#3a2a26" if pal == "dusk" else "#12202e"}"/><stop offset="1" stop-color="{"#0f0a0c" if pal == "dusk" else "#050a12"}"/></linearGradient></defs><rect y="{hz - 6}" width="1080" height="{1930 - hz}" fill="url(#{p}-gnd)"/>'
    xs = [60, 230, 400, 580, 920, 1040]
    for k, xx in enumerate(xs):
        if abs(xx - church_x) < 130: continue
        s += house(p, xx + r.randint(-20, 20), hz + 24 + (k % 2) * 6, .62 + (k % 3) * .06, lit and k % 2 == 0, "#d9c7a4" if pal == "dusk" else "#b8ad94", "#7a3a2a" if pal == "dusk" else "#3a2a26", "#4a2e1c", False)
    s += church(p, church_x, hz + 28, .82, "#e0d2b4" if pal == "dusk" else "#bdb298", "#6a2e22")
    s += fog(p, [hz - 20, hz + 80], .2, "#e8c8b8" if pal == "dusk" else "#9fb4d8")
    for q in range(rows):
        s += pasto(p, hz + 120 + q * 160, seed + 20 + q, 16 + q * 4, "#2a2018" if pal == "dusk" else "#06101a", "#6a5030" if pal == "dusk" else "#2a4a66", 40 + q * 30, 90 + q * 60, "gr")
    return s

def BG_OSCURO(p, seed=3, hz=1250, stars_n=170, gnd=("#070d16", "#03060b"), col="#04070d"):
    """llano en la noche más oscura: sin luna, estrellas, horizonte casi negro y pasto apenas visible (.{p}-gr)"""
    s = defs(p, "llano") + sky(p, "llano") + stars(p, seed, stars_n, 1000)
    s += f'<g class="{p}-far">' + hills(p, hz - 8, col, seed + 2, 12) + '</g>'
    s += f'<defs><linearGradient id="{p}-gnd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{gnd[0]}"/><stop offset="1" stop-color="{gnd[1]}"/></linearGradient></defs><rect y="{hz - 4}" width="1080" height="{1930 - hz}" fill="url(#{p}-gnd)"/>'
    for q in range(3):
        s += pasto(p, hz + 60 + q * 150 + q * q * 20, seed + 20 + q, 18 + q * 4, "#04080f", "#1c3048", 40 + q * 36, 90 + q * 70, "gr")
    return s + fog(p, [hz - 30, hz + 60], .12, "#6a80a8")

def LUZ_SUELO(p, cx, cy, rx=300, ry=60, col="#9fd0ff", op=.34, cls="fz"):
    """charco de luz fría que el fuego fatuo deja sobre el pasto"""
    return glowc(p, cx, cy, rx, col, op, 9, cls) + f'<ellipse class="{p}-{cls}e" cx="{cx}" cy="{cy}" rx="{rx * .8}" ry="{ry}" fill="{col}" opacity="{op * .5}"/>'

def CAPATAZ(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, hat=True, whip=True, hair="#1a1410", **kw):
    """capataz de una hacienda de Lara: sombrero de ala ancha, camisa roja, chaleco, bigote y látigo en la mano"""
    hold = f'<g transform="translate(-50,-60) rotate(-24)">{latigo(0, 0, .9)}</g>' if whip else None
    return person(i, p, x, y, s, "man", face, state, hat=hat, skin="#b98563", hair=hair, shirt="#a8362c", pants="#3a2e26", flip=flip, tint=tint, hold=hold, vest="#3a2a1c", mustache=True, **kw)

def VOZ(p, cx, cy, t0, n=3, side=1, cls="vz", col="#bfe0ff", op=.55, ang=48, gap=.5, dur=1.8, sc=5):
    """ondas suaves de un susurro. -> (svg, js)"""
    return arcos_silbido(p, cx, cy, n, cls, col, 4, ang, side, 34), RINGS_JS(p, cx, cy, t0, n, gap, dur, sc, op, cls)

def AGUIRRE(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, cape="#2a0e10"):
    """Aguirre de cuerpo entero: el conquistador del kit con acero ennegrecido y capa oscura"""
    g = conquistador(i, p, x, y, s, flip, tint, face, state, True, cape)
    return g.replace(STEEL_HI, "#7a869c").replace(STEEL_DK, "#171b25").replace(STEEL, "#3b4455")

def BG_HIST(p, seed=3, horizon=1240, sun_xy=(250, 700, 92), palms=((110, .85), (990, 1.0)), stars_n=0):
    """llanura al atardecer (escenas de 1561): cielo de ocaso, sol bajo, suelo de tierra y moriches lejanos"""
    s = BG_LLANO(p, seed, horizon, None, "dusk", palms, stars_n, ("#3a2a26", "#0f0a0c"), "#2a1c28", "#8a5a4a", 3, "#c8a0a0", (horizon - 40, horizon + 90), "", "#e8c8b8")
    return s.replace("</defs>", "</defs>", 1) + (sun(p, *sun_xy) if sun_xy else "")

SHOUT_MOUTH = '<ellipse cx="0" cy="30" rx="12" ry="13" fill="#4a1a1a"/><ellipse cx="0" cy="37" rx="7" ry="5" fill="#c4545a"/>'   # boca abierta para el grito (va en hext de un rostro de frente con state="angry")

def BG_RC(p, seed=3, moon=(200, 640, 70), vx=600, bx=560, wn=1300):
    """camino de la hacienda en la noche de la minihistoria (luz ámbar): llanura ámbar + sendero en fuga + velo tras los subtítulos"""
    return BG_AMB(p, seed, moon, ((100, .9), (990, 1.0), (340, .5))) + sendero(p, 1240, vx, bx, 14, wn, "#3a2a1a", "#4a3620", "#8a6a3a") + scrim(p, 780, 1120, .3, "#1a0e06")
# =========================================================== AYUDANTES · EP. 23 (El Carretón de la Muerte)
# Kit nuevo: el carretón (de perfil, de frente) con ruedas que giran, bultos envueltos en mantas (sin crudeza), Eustaquio el carretero, soldados de la colonia con tricornio,
# casonas coloniales con ventana de reja y postigos, la alcoba vista desde adentro con luz enfermiza por las rendijas, la fosa, Puerto Cabello, La Candelaria y la cara que se levanta.
ENF, ENF2 = "#d9e36a", "#f3f7b0"          # la luz enferma del Carretón (amarillo verdoso): color propio del episodio
TINT["peste"] = "0.92 0 0 0 0.02  0 0.86 0 0 0.015  0 0 0.62 0 0.0  0 0 0 1 0"
PAL["peste"] = dict(sky=("#1f1c14", "#5e5230", "#c0a05a"), ground="#1a160c", tint="peste")
PAL["madrug"] = dict(sky=("#03050d", "#0a1628", "#24405a"), ground="#060a12", tint="night")
PAL["colonia"] = dict(sky=("#4d9ad2", "#a6d3ea", "#ffeccb"), ground="#b59a6a", tint=None)
PAL["sol"] = dict(sky=("#6d9cc8", "#f0c9a0", "#ffe9bf"), ground="#a8946a", tint=None)
MANTAS = ("#8d8468", "#6d756c", "#9a8663", "#625d6a", "#7d6f58", "#747a80")
WOOD, WOOD2, WOODK = "#5a3d26", "#7a5636", "#2c1c11"

def bulto(x, y, s=1.0, rot=0, c=0, cls=None, i=None, tone=1.0):
    """cuerpo envuelto en una manta, de lado (≈ 320 × 84 px a s=1), centro en (0,0), cabeza hacia −x. Solo tela y cuerdas."""
    m = MANTAS[c % len(MANTAS)]
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g' + (f' id="{i}"' if i else "") + (f' class="{cls}"' if cls else "") + '>'
    g += (f'<path d="M-160 4 C-162 -30 -132 -44 -108 -34 C-96 -30 -92 -26 -84 -32 C-52 -52 -6 -48 34 -36 C84 -24 124 -22 150 -26 C168 -22 168 20 150 26 C110 34 40 42 -20 42 C-84 44 -156 40 -160 4Z" fill="{m}"/>'
          f'<path d="M-160 4 C-150 34 -84 42 -20 42 C40 42 110 34 150 26 C160 22 164 10 163 0 C110 16 20 22 -50 18 C-100 16 -140 14 -160 4Z" fill="#000" opacity=".28"/>'
          '<path d="M-146 -14 Q-124 -34 -102 -26 M-70 -30 Q-20 -44 30 -30" stroke="#fff" stroke-opacity=".2" stroke-width="5" fill="none" stroke-linecap="round"/>'
          '<path d="M-58 -38 Q-40 0 -52 42 M-46 -40 Q-28 0 -40 42 M36 -36 Q50 0 40 40 M104 -26 Q114 4 106 34" stroke="#d6c69a" stroke-width="5" fill="none" opacity=".75"/>'
          '<path d="M-20 -40 Q-6 -10 -14 20 M70 -30 Q80 -6 72 16 M128 -24 Q134 0 130 18" stroke="#000" stroke-opacity=".2" stroke-width="4" fill="none"/>')
    return g + '</g></g>'

def bulto_pie(x, y, r=46, c=0, cls=None):
    """el mismo bulto visto por los pies (para el carretón de frente)"""
    m = MANTAS[c % len(MANTAS)]
    return (f'<g transform="translate({x},{y})"' + (f' class="{cls}"' if cls else "") + f'><ellipse rx="{r}" ry="{r * .8:.0f}" fill="{m}"/><path d="M{-r} 0 A{r} {r * .8:.0f} 0 0 0 {r} 0 Q0 {r * .5:.0f} {-r} 0Z" fill="#000" opacity=".3"/>'
            f'<path d="M{-r * .6:.0f} {-r * .4:.0f} Q0 {-r * .75:.0f} {r * .6:.0f} {-r * .4:.0f}" stroke="#fff" stroke-opacity=".2" stroke-width="4" fill="none"/>'
            f'<path d="M{-r * .2:.0f} {-r * .78:.0f} Q{r * .15:.0f} 0 {-r * .15:.0f} {r * .78:.0f} M{-r * .7:.0f} 0 Q0 {r * .22:.0f} {r * .7:.0f} 0" stroke="#d6c69a" stroke-width="5" fill="none" opacity=".7"/></g>')

def rueda(i, cx, cy, r=150, dark=False, iron="#8a8f98", spokes=12, broken=False):
    """rueda de carreta con radios; gira {i} (svgOrigin '0 0' porque el grupo exterior ya la traslada). Un radio lleva hierro claro: así se nota que gira"""
    a, b, k = ("#2e1f14", "#3c2a1c", "#150d08") if dark else (WOOD, WOOD2, WOODK)
    g = f'<g transform="translate({cx},{cy})"><g id="{i}">'
    for q in range(spokes):
        if broken and q in (2, 3, 7): continue
        an = 360 / spokes * q
        g += f'<g transform="rotate({an:.0f})"><path d="M{-r * .058:.1f} {-r * .14:.1f} L{-r * .04:.1f} {-r * .86:.1f} L{r * .04:.1f} {-r * .86:.1f} L{r * .058:.1f} {-r * .14:.1f}Z" fill="{b}"/><path d="M{r * .012:.1f} {-r * .14:.1f} L{r * .008:.1f} {-r * .86:.1f} L{r * .04:.1f} {-r * .86:.1f} L{r * .058:.1f} {-r * .14:.1f}Z" fill="#000" opacity=".25"/>'
        if q == 0 and not dark: g += f'<rect x="{-r * .07:.1f}" y="{-r * .62:.1f}" width="{r * .14:.1f}" height="{r * .12:.1f}" rx="3" fill="{iron}" opacity=".8"/>'
        g += '</g>'
    dash = f' stroke-dasharray="{r * 3.4:.0f} {r * .5:.0f}"' if broken else ""
    g += (f'<circle r="{r * .9:.1f}" fill="none" stroke="{a}" stroke-width="{r * .14:.1f}"{dash}/><circle r="{r * .975:.1f}" fill="none" stroke="{k}" stroke-width="{r * .055:.1f}"{dash}/>'
          f'<circle r="{r * .83:.1f}" fill="none" stroke="#000" stroke-opacity=".3" stroke-width="{r * .02:.1f}"/>')
    for q in range(6): g += f'<path transform="rotate({q * 60 + 15})" d="M0 {-r * .83:.1f} L0 {-r * .97:.1f}" stroke="#000" stroke-opacity=".35" stroke-width="3"/>'
    g += f'<circle r="{r * .19:.1f}" fill="{a}"/><circle r="{r * .19:.1f}" fill="none" stroke="{k}" stroke-width="{r * .035:.1f}"/><circle r="{r * .075:.1f}" fill="{k}"/><circle cx="{-r * .02:.1f}" cy="{-r * .025:.1f}" r="{r * .03:.1f}" fill="{iron}" opacity=".7"/>'
    return g + '</g></g>'

def farolito(p, i, x, y, s=1.0, col=ENF, k=40, cls="fl", glow=True, core=ENF2):
    """farol colgante del carretón: se mece {i} (cuelga de (0,0)); brillo .{p}-{cls}"""
    g = f'<g transform="translate({x},{y}) scale({s})"><g id="{i}">'
    if glow: g += glowc(p, 0, 52, 210, col, .6, k, cls)
    g += (f'<path d="M0 -4 L0 14" stroke="{WOODK}" stroke-width="5"/><path d="M-16 22 Q0 2 16 22" stroke="{WOODK}" stroke-width="5" fill="none"/><path d="M-24 28 L0 12 L24 28Z" fill="{WOODK}"/>'
          f'<rect x="-19" y="28" width="38" height="52" rx="3" fill="{core}"/><path d="M-19 28 L-19 80 M0 28 L0 80 M19 28 L19 80" stroke="{WOODK}" stroke-width="4"/><rect x="-23" y="78" width="46" height="9" rx="3" fill="{WOODK}"/>')
    return g + '</g></g>'

def carreton(i, p, *, load=True, lamp=True, glow=True, shafts=True, straps=True, col=ENF, k=30, burnt=False):
    """el Carretón de perfil mirando a +x, dibujado en (0,0) = suelo bajo el eje, a escala 1 (≈ 880 px de largo con varas, 440 de alto): colócalo con MV + PLACE/ROLL.
    ids: {i}-w1 rueda cercana, {i}-w2 lejana, {i}-bed (caja+carga+varas: rebota), {i}-ld (carga), {i}-lm (farol), {i}-st (correas vacías). Brillo .{p}-gw"""
    a, b, kk = ("#1c1410", "#2c2019", "#0a0705") if burnt else (WOOD, WOOD2, WOODK)
    g = glowc(p, 40, -250, 560, col, .34, k, "gw") if glow else ""
    g += '<ellipse cx="60" cy="6" rx="330" ry="20" fill="#000" opacity=".4"/>'
    g += rueda(f"{i}-w2", 40, -164, 142, True)
    g += f'<g id="{i}-bed">'
    if shafts: g += f'<path d="M230 -232 L596 -204 L596 -192 L230 -212Z" fill="#23170e"/>'
    g += f'<rect x="-262" y="-338" width="506" height="22" fill="#2a1c12"/><rect x="-262" y="-286" width="506" height="22" fill="#2a1c12"/>' + "".join(f'<rect x="{x}" y="-368" width="18" height="180" fill="#23170e"/>' for x in (-258, -90, 80, 226))
    if load:
        g += (f'<g id="{i}-ld">' + bulto(-40, -300, 1.28, 3, 0) + bulto(60, -342, 1.18, -4, 3) + bulto(-70, -372, 1.14, 5, 1) + bulto(70, -404, 1.05, -6, 4) + bulto(-50, -436, .98, 3, 2) + '</g>')
    # caja cercana
    g += f'<path d="M-280 -214 L262 -214 L262 -184 L-280 -184Z" fill="{a}"/><path d="M-280 -192 L262 -192 L262 -184 L-280 -184Z" fill="#000" opacity=".3"/>'
    for yy in (-268, -322): g += f'<rect x="-276" y="{yy}" width="534" height="26" rx="3" fill="{b}"/><rect x="-276" y="{yy + 18}" width="534" height="8" fill="#000" opacity=".22"/><path d="M-250 {yy + 8} L-120 {yy + 10} M-60 {yy + 7} L90 {yy + 9} M130 {yy + 8} L230 {yy + 7}" stroke="#000" stroke-opacity=".22" stroke-width="2.6"/>'
    for x in (-270, -110, 70, 232): g += f'<rect x="{x}" y="-366" width="24" height="182" rx="3" fill="{a}"/><path d="M{x + 5} -362 L{x + 5} -190" stroke="#fff" stroke-opacity=".12" stroke-width="3"/><circle cx="{x + 12}" cy="-308" r="4.5" fill="#8a8f98"/><circle cx="{x + 12}" cy="-254" r="4.5" fill="#8a8f98"/>'
    if shafts:
        g += f'<path d="M236 -210 L612 -178 L612 -162 L236 -184Z" fill="{b}"/><path d="M236 -192 L612 -168 L612 -162 L236 -184Z" fill="#000" opacity=".3"/><path d="M592 -208 L604 -206 L620 -160 L606 -158Z" fill="{a}"/>'
        if straps: g += (f'<g transform="translate(560,-172)"><g id="{i}-st"><path d="M-30 0 Q-34 56 0 74 Q34 56 28 2" stroke="#3a2415" stroke-width="9" fill="none"/><path d="M-6 72 L-10 128 M10 70 L16 112" stroke="#3a2415" stroke-width="7" fill="none" stroke-linecap="round"/><circle cx="0" cy="74" r="9" fill="none" stroke="#a8874a" stroke-width="5"/></g></g>')
    if lamp: g += f'<path d="M244 -366 L244 -420 L300 -420" stroke="{a}" stroke-width="11" fill="none" stroke-linejoin="round"/>' + farolito(p, f"{i}-lm", 298, -418, .95, col, k + 1)
    g += '</g>'
    return g + rueda(f"{i}-w1", 0, -150, 150, burnt)

def carreton_f(i, p, *, load=True, lamp=True, shafts=True, glow=True, col=ENF, k=34):
    """el Carretón de frente (viene hacia nosotros), suelo en (0,0), ≈ 520 × 560 px a s=1. ids {i}-bed (rebote), {i}-ld, {i}-lm, {i}-ch (cadena entre las varas vacías)"""
    g = glowc(p, 0, -300, 560, col, .42, k, "gw") if glow else ""
    g += '<ellipse cx="0" cy="8" rx="270" ry="24" fill="#000" opacity=".45"/>'
    for sg in (-1, 1): g += (f'<ellipse cx="{sg * 214}" cy="-152" rx="34" ry="154" fill="{WOODK}"/><ellipse cx="{sg * 206}" cy="-152" rx="24" ry="140" fill="{WOOD}"/><ellipse cx="{sg * 202}" cy="-152" rx="13" ry="120" fill="#0d0805"/>'
                              f'<path d="M{sg * 202} -270 L{sg * 202} -34 M{sg * 193} -210 L{sg * 211} -94 M{sg * 211} -210 L{sg * 193} -94" stroke="{WOOD2}" stroke-width="6"/><ellipse cx="{sg * 212}" cy="-152" rx="16" ry="24" fill="{WOOD}"/>')
    g += f'<rect x="-200" y="-166" width="400" height="26" rx="8" fill="{WOODK}"/><g id="{i}-bed">'
    if load:
        g += f'<g id="{i}-ld">'
        for row, (y, xs, r) in enumerate(((-356, (-126, -42, 42, 126), 50), (-424, (-92, 0, 92), 52), (-492, (-46, 48), 50))):
            for q, x in enumerate(xs): g += bulto_pie(x, y, r, row * 2 + q)
        g += '</g>'
    g += f'<path d="M-168 -186 L168 -186 L190 -350 L-190 -350Z" fill="{WOOD}"/>' + "".join(f'<path d="M{x * 1.13:.0f} -350 L{x} -186" stroke="#000" stroke-opacity=".32" stroke-width="5"/>' for x in range(-130, 150, 44))
    g += f'<path d="M-190 -350 L190 -350 L187 -326 L-187 -326Z" fill="{WOOD2}"/><path d="M-172 -214 L172 -214 L168 -186 L-168 -186Z" fill="{WOOD2}"/><path d="M-196 -408 L-176 -408 L-160 -186 L-178 -186Z M196 -408 L176 -408 L160 -186 L178 -186Z" fill="{WOOD}"/>'
    if shafts:
        g += (f'<path d="M-132 -214 L-104 -214 L-150 30 L-206 30Z" fill="{WOOD2}"/><path d="M132 -214 L104 -214 L150 30 L206 30Z" fill="{WOOD2}"/><path d="M-132 -214 L-122 -214 L-188 30 L-206 30Z M132 -214 L122 -214 L188 30 L206 30Z" fill="#fff" opacity=".1"/>'
              f'<ellipse cx="-178" cy="30" rx="28" ry="13" fill="{WOOD}"/><ellipse cx="178" cy="30" rx="28" ry="13" fill="{WOOD}"/>'
              f'<g id="{i}-ch"><path d="M-160 -20 Q0 74 160 -20" stroke="#3a2415" stroke-width="11" fill="none"/><path d="M-60 18 L-66 66 M54 20 L62 74" stroke="#3a2415" stroke-width="8" stroke-linecap="round"/><circle cx="0" cy="28" r="13" fill="none" stroke="#a8874a" stroke-width="6"/></g>')
    if lamp: g += f'<path d="M-186 -404 L-190 -470 L-236 -470" stroke="{WOOD}" stroke-width="11" fill="none" stroke-linejoin="round"/>' + farolito(p, f"{i}-lm", -234, -468, 1.0, col, k + 1)
    return g + '</g>'

def BUMP(i, d, amp=5, per=.34, t0=0.0, lamp=10):
    """traqueteo de la caja, la carga y el farol mientras rueda"""
    return (FT(f"#{i}-bed", {"y": 0}, {"y": -amp, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / (per / 2)))}, round(t0, 3))
            + (FT(f"#{i}-lm", {"rotation": -lamp, "svgOrigin": "0 0"}, {"rotation": lamp, "duration": .62, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / .62))}, round(t0, 3)) if lamp else ""))

def STRAPS(i, d, deg=9, per=.8, t0=0.0): return FT(f"#{i}-st", {"rotation": -deg, "svgOrigin": "0 0"}, {"rotation": deg, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / per))}, round(t0, 3))

def ROLL(i, x0, x1, t0, t1, y, s, ease="none", flip=1):
    """el Carretón rueda sin patinar: traslada el MV y gira las dos ruedas lo que corresponde a la distancia (mismo ease)"""
    deg = round(math.degrees((x1 - x0) * flip / (150 * s)), 1); du = round(t1 - t0, 3)
    js = MOVE(i, x0, x1, t0, t1, y, y, s, s, ease)
    for w in ("w1", "w2"): js += FT(f"#{i}-{w}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": deg, "duration": du, "ease": ease}, round(t0, 3))
    return js

def GWFLK(p, d, lo=.22, hi=.42, seed=4): return FLK(f".{p}-gw", d, lo, hi, .16, seed)

# ---------------- personajes
_PANO = '<path d="M-45 10 Q0 0 45 10 L38 42 Q0 66 -38 42Z" fill="#a8322a"/><path d="M-45 10 Q0 0 45 10" stroke="#000" stroke-opacity=".25" stroke-width="4" fill="none"/><path d="M-20 26 Q0 34 22 24 M-14 42 Q0 48 16 40" stroke="#000" stroke-opacity=".18" stroke-width="3" fill="none"/>'
def _mch(pts, cls): return "".join(f'<path class="{cls}" transform="translate({x},{y}) rotate({r}) scale({s})" d="M-10 -2 C-12 -12 -2 -15 5 -11 C14 -9 13 4 8 9 C2 15 -9 9 -10 -2Z" fill="#241a2c" opacity=".82"/>' for x, y, s, r in pts)
def EUS(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, *, mask=False, hat=True, stains=False, **kw):
    """Eustaquio, el carretero: camisa cruda, pañuelo rojo (mask=True: le tapa la boca; si no, al cuello). stains=True: manchas .{i}-mc en cara y cuello (anímalas con MANCHAS)"""
    hx = (f'<g id="{i}-pn">{_PANO}</g>' if mask and face == "front" else "") + (_mch([(-32, 22, .9, 20), (34, 18, 1.1, 10), (-6, -31, .6, 30), (18, 38, .6, 70)], f"{i}-mc") if stains else "") + f'<g id="{i}-lid" opacity="0">{_LIDS}</g>'
    return person(i, p, x, y, s, "man", face, state, hat=hat, skin="#8d5c3e", hair="#15100c", shirt="#cbbf9f", pants="#5f533e", flip=flip, tint=tint, scarf=(None if mask else "#a8322a"), hext=hx, **kw)
def MANCHAS(cls, t0, stag=.12, dur=.5): return FT(cls, {"opacity": 0}, {"opacity": .85, "duration": dur, "stagger": stag, "ease": "power2.out"}, round(t0, 3))

_TRIC = ('<path d="M-66 -36 Q-40 -78 0 -84 Q40 -78 66 -36 Q30 -52 0 -50 Q-30 -52 -66 -36Z" fill="#171a26"/><path d="M-66 -36 Q-30 -52 0 -50 Q30 -52 66 -36" stroke="#c9a24a" stroke-width="5" fill="none"/><circle cx="-26" cy="-58" r="8" fill="#a8322a"/><path d="M-30 -44 L30 -44 L34 -30 Q0 -40 -34 -30Z" fill="#171a26"/>')
def SOLC(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, rifle=True, **kw):
    """soldado de la guarnición (siglo XVIII): casaca azul, correaje blanco y tricornio"""
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#c28a64", hair="#e0dccf", shirt="#2f4a86", pants="#d6d2c2", mustache=True, flip=flip, tint=tint, bext=_BELTS, hext=_TRIC, hold=(_FUSIL if rifle else None), **kw)

def CUR(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """el hombre de La Candelaria (minihistoria): camisa de dormir blanca, chaleco oscuro, bigote, sin sombrero"""
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#c99470", hair="#2a1c14", shirt="#ece2cc", pants="#4a4036", vest="#5a3040", mustache=True, flip=flip, tint=tint, **kw)

def VIEJA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    return person(i, p, x, y, s, "woman", face, state, hat=False, old=True, skin="#c8987a", hair="#d8d8d8", shirt="#cfc6b0", skirt="#3a3448", hairstyle="bun", flip=flip, tint=tint, scarf="#4a4458", **kw)
def VIEJOC(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    return person(i, p, x, y, s, "man", face, state, hat=False, old=True, skin="#b98563", hair="#d8d8d8", shirt="#d6cbb0", pants="#4a4038", mustache=False, flip=flip, tint=tint, **kw)

def cara_manta(i, p, x, y, s=1.0, *, eyes=True, k=60, skin="#a3a884", stain=True):
    """la cara que se levanta entre los bultos (rostro pálido, manta como capucha y el pañuelo rojo de Eustaquio). Centro de la cara en (0,0), ≈ 200 × 260 px.
    ids {i}-hd (cabeza: súbela/gírala), {i}-lid (párpados: opacity 1→0 abre), {i}-pu (pupilas: x para dirigir la mirada), brillo .{p}-ey"""
    g = f'<g transform="translate({x},{y}) scale({s})"><g id="{i}-hd">'
    g += '<path d="M-150 170 C-168 20 -128 -128 0 -140 C128 -128 168 20 150 170 Q0 214 -150 170Z" fill="#5d5a4a"/><path d="M-150 170 C-168 20 -128 -128 0 -140 C-92 -112 -118 0 -104 176Z" fill="#fff" opacity=".07"/><path d="M-104 160 C-118 10 -84 -98 0 -104 C84 -98 118 10 104 160Z" fill="#191610"/>'
    g += '<path d="M-92 128 Q0 100 92 128 L80 188 Q0 214 -80 188Z" fill="#8a2a24"/><path d="M-92 128 Q0 100 92 128" stroke="#000" stroke-opacity=".3" stroke-width="6" fill="none"/><path d="M-20 122 L-6 172 L14 122Z" fill="#6a1e1a"/>'
    g += f'<path d="M-72 -10 C-74 -66 -40 -92 0 -92 C40 -92 74 -66 72 -10 C70 48 40 104 0 108 C-40 104 -70 48 -72 -10Z" fill="{skin}"/><path d="M8 -92 C44 -90 74 -64 72 -10 C70 48 40 104 0 108 C30 80 48 40 44 -10 C42 -52 30 -80 8 -92Z" fill="#000" opacity=".2"/>'
    g += '<path d="M-64 36 Q-40 46 -34 82 M64 36 Q40 46 34 82" stroke="#5a5c44" stroke-width="8" fill="none" opacity=".6" stroke-linecap="round"/><path d="M-6 -4 L-12 34 Q0 44 12 34 L6 -4" fill="#000" opacity=".16"/>'
    for sg in (-1, 1): g += f'<ellipse cx="{sg * 31}" cy="-12" rx="25" ry="22" fill="#221d18"/><path d="M{sg * 58} -40 Q{sg * 32} -52 {sg * 8} -36" stroke="#3a3426" stroke-width="7" fill="none" stroke-linecap="round"/>'
    if eyes:
        g += glowc(p, -31, -12, 46, ENF, .5, k, "ey") + glowc(p, 31, -12, 46, ENF, .5, k, "ey")
        g += '<ellipse cx="-31" cy="-12" rx="17" ry="13" fill="#eef0c8"/><ellipse cx="31" cy="-12" rx="17" ry="13" fill="#eef0c8"/>' + f'<g id="{i}-pu"><circle cx="-31" cy="-12" r="6" fill="#16120c"/><circle cx="31" cy="-12" r="6" fill="#16120c"/></g>'
        g += f'<g id="{i}-lid" opacity="0"><ellipse cx="-31" cy="-12" rx="22" ry="18" fill="{skin}"/><ellipse cx="31" cy="-12" rx="22" ry="18" fill="{skin}"/><path d="M-50 -8 Q-31 2 -12 -8 M12 -8 Q31 2 50 -8" stroke="#4a4a36" stroke-width="5" fill="none"/></g>'
    g += '<path d="M-22 72 Q0 64 22 72" stroke="#3a2a22" stroke-width="7" fill="none" stroke-linecap="round"/>'
    if stain: g += _mch([(-46, 50, 1.4, 20), (54, 30, 1.1, 70), (24, -72, 1.2, 10), (32, 86, .9, 0), (-14, -76, .7, 40)], f"{i}-mc")
    return g + '</g></g>'

# ---------------- arquitectura colonial
def reja(i, x, y, w=190, h=360, lit=0, glow="#ffb347", inner="", frame="#e6dcc6", wood="#3a2a1c", closed=1.0, bars=6, leaf="#4a6a5a", tone=1.0):
    """ventana colonial de reja: hueco de w×h con la base en (x,y) al centro; postigos por dentro ({i}-pL/{i}-pR: scaleX 1 = cerrados, .12 = abiertos), luz {i}-in, `inner` se ve al fondo"""
    x0 = x - w / 2; y0 = y - h; hw = w / 2
    g = f'<rect x="{x0 - 22}" y="{y0 - 20}" width="{w + 44}" height="{h + 32}" rx="4" fill="{frame}"/><rect x="{x0 - 22}" y="{y0 - 20}" width="{w + 44}" height="{h + 32}" rx="4" fill="none" stroke="#000" stroke-opacity=".25" stroke-width="4"/><rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="#0a0b10"/>'
    g += f'<rect id="{i}-in" x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{glow}" opacity="{lit}"/><clipPath id="{i}-cp"><rect x="{x0}" y="{y0}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#{i}-cp)">{inner}'
    for sd, nm, tx in ((-1, "pL", x0), (1, "pR", x0 + w)):
        g += (f'<g transform="translate({tx},{y0})"><g id="{i}-{nm}"{f' transform="scale({closed},1)"' if closed != 1 else ""}><rect x="{0 if sd < 0 else -hw}" y="0" width="{hw}" height="{h}" fill="{leaf}"/>'
              + "".join(f'<rect x="{(12 if sd < 0 else -hw + 12)}" y="{q}" width="{hw - 24}" height="{(h - 60) / 3:.0f}" fill="#000" opacity=".16"/>' for q in (14, 28 + (h - 60) / 3, 42 + 2 * (h - 60) / 3))
              + f'<rect x="{(hw - 5) if sd < 0 else -hw}" y="0" width="5" height="{h}" fill="#000" opacity=".4"/></g></g>')
    g += '</g>' + "".join(f'<rect x="{x0 + w * (q + 1) / (bars + 1) - 3:.0f}" y="{y0 - 6}" width="6" height="{h + 10}" rx="3" fill="{wood}"/>' for q in range(bars)) + "".join(f'<rect x="{x0 - 6}" y="{y0 + h * f:.0f}" width="{w + 12}" height="8" rx="3" fill="{wood}"/>' for f in (.16, .5, .84))
    g += f'<path d="M{x0 - 40} {y0 - 22} L{x0 + w + 40} {y0 - 22} L{x0 + w + 24} {y0 - 48} L{x0 - 24} {y0 - 48}Z" fill="{frame}"/><path d="M{x0 - 34} {y + 10} L{x0 + w + 34} {y + 10} L{x0 + w + 20} {y + 44} L{x0 - 20} {y + 44}Z" fill="{frame}"/><path d="M{x0 - 20} {y + 44} L{x0 + w + 20} {y + 44} L{x0 + w + 24} {y + 34} L{x0 - 24} {y + 34}Z" fill="#000" opacity=".25"/>'
    return g

def porton_c(i, x, y, w=200, h=430, col="#4a3020", frame="#e6dcc6", mark=False):
    """portón de dos hojas con clavos; mark=True: cruz blanca de la peste {i}-mk"""
    x0 = x - w / 2
    g = f'<path d="M{x0 - 26} {y} L{x0 - 26} {y - h - 26} L{x0 + w + 26} {y - h - 26} L{x0 + w + 26} {y}Z" fill="{frame}"/><path d="M{x0 - 44} {y - h - 26} L{x0 + w + 44} {y - h - 26} L{x0 + w + 30} {y - h - 54} L{x0 - 30} {y - h - 54}Z" fill="{frame}"/><rect x="{x0}" y="{y - h}" width="{w}" height="{h}" fill="{col}"/>'
    g += f'<path d="M{x} {y - h} L{x} {y}" stroke="#000" stroke-opacity=".5" stroke-width="6"/>' + "".join(f'<path d="M{x0 + 12} {y - h * f:.0f} L{x0 + w - 12} {y - h * f:.0f}" stroke="#000" stroke-opacity=".3" stroke-width="10"/>' + "".join(f'<circle cx="{x0 + w * q / 8:.0f}" cy="{y - h * f:.0f}" r="4.5" fill="#b8a070"/>' for q in (1, 2, 3, 5, 6, 7)) for f in (.14, .38, .62, .86))
    g += f'<circle cx="{x - 22}" cy="{y - h * .5:.0f}" r="13" fill="none" stroke="#b8a070" stroke-width="6"/><circle cx="{x + 22}" cy="{y - h * .5:.0f}" r="13" fill="none" stroke="#b8a070" stroke-width="6"/>'
    if mark: g += f'<g id="{i}-mk"><path d="M{x} {y - h * .92:.0f} L{x + 3} {y - h * .3:.0f} M{x - w * .32:.0f} {y - h * .7:.0f} L{x + w * .32:.0f} {y - h * .71:.0f}" stroke="#f3efe0" stroke-width="22" stroke-linecap="round" fill="none"/><path d="M{x - 6} {y - h * .3:.0f} l-3 46 M{x + 8} {y - h * .34:.0f} l2 30" stroke="#f3efe0" stroke-width="6" stroke-linecap="round" opacity=".8"/></g>'
    return g

CAS = {   # paletas de pared: (pared, zócalo, marco, techo, teja, portón, postigo, hierro)
    "dia":    [("#f0e2c4", "#b5633a", "#fff6e2", "#a8452f", "#c4623c", "#5a3a22", "#3f7a68", "#2a2420"), ("#e7b86a", "#8a4a2a", "#fbeccb", "#9a3f2a", "#b85a38", "#4a2e1c", "#4a6a8a", "#2a2420"), ("#cfe0d8", "#4f7a72", "#ffffff", "#a8452f", "#c4623c", "#5a3a22", "#7a4a2a", "#2a2420")],
    "peste":  [("#b8aa82", "#6a4a30", "#cfc4a0", "#5e3526", "#7a4a34", "#3a2618", "#3f4a3c", "#1c1814"), ("#a8925e", "#5a3a24", "#c8b98c", "#553024", "#6e4230", "#33211a", "#3c4448", "#1c1814"), ("#9ea48c", "#47554c", "#c2c4a8", "#5e3526", "#7a4a34", "#3a2618", "#4a3a2a", "#1c1814")],
    "noche":  [("#39435f", "#232b42", "#5a6688", "#2a1c24", "#3c2a34", "#1d1512", "#26343c", "#10131c"), ("#444762", "#2a2a40", "#606888", "#2c1d22", "#3f2c32", "#1d1512", "#2c3040", "#10131c"), ("#324058", "#1f293c", "#546284", "#2a1c24", "#3c2a34", "#1d1512", "#26343c", "#10131c")],
    "amber":  [("#6a4a34", "#3a2418", "#9a7650", "#2e1610", "#4a2618", "#1f120b", "#3a3a28", "#140c08"), ("#745038", "#40281a", "#a27c54", "#301810", "#4c281a", "#1f120b", "#33302a", "#140c08"), ("#5e4636", "#352218", "#8f7050", "#2e1610", "#4a2618", "#1f120b", "#3a3a28", "#140c08")],
    "alba":   [("#d8c0a0", "#8a5a44", "#f2e2c4", "#8a4434", "#a85a44", "#4a3020", "#4f7a6c", "#2a2420"), ("#d0a878", "#7a4a34", "#ecd8b4", "#84402e", "#a2563e", "#452c1c", "#506a80", "#2a2420"), ("#b9c4bc", "#587068", "#e4e6d8", "#8a4434", "#a85a44", "#4a3020", "#7a5236", "#2a2420")],
}
def casona(i, p, x, y, w=620, h=640, pal="noche", v=0, plan="VP", lit=(), closed=1.0, inner="", mark=False, glow="#ffb347", wh=360, ww=180):
    """casa colonial de una planta en alzado, base en (x..x+w, y): `plan` = letras de izquierda a derecha (V = ventana de reja, P = portón). ids de ventana {i}v0, {i}v1…; portón {i}p. lit = índices de ventanas encendidas"""
    wall, zoc, frame, roof, tile, door, leaf, iron = CAS[pal][v % 3]
    g = f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="{wall}"/><rect x="{x}" y="{y - 120}" width="{w}" height="120" fill="{zoc}"/><rect x="{x}" y="{y - 126}" width="{w}" height="8" fill="#000" opacity=".2"/><rect x="{x}" y="{y - h}" width="{w}" height="46" fill="#000" opacity=".22"/>'
    r = R(v * 7 + int(x) % 13 + 5)
    for _ in range(5): g += f'<path d="M{x + r.randint(30, w - 60)} {y - r.randint(150, h - 90)} q{r.randint(14, 40)} {r.randint(-14, 14)} {r.randint(40, 80)} {r.randint(-8, 8)}" stroke="#000" stroke-opacity=".1" stroke-width="{r.randint(3, 7)}" fill="none" stroke-linecap="round"/>'
    n = len(plan); vi = 0
    for q, c in enumerate(plan):
        cx = x + w * (q + .5) / n
        if c == "V":
            g += reja(f"{i}v{vi}", cx, y - 150, ww, wh, .85 if vi in lit else 0, glow, inner if vi == 0 else "", frame, iron, closed, 6, leaf); vi += 1
        elif c == "P": g += porton_c(f"{i}p", cx, y, 190, 450, door, frame, mark)
    g += f'<path d="M{x - 26} {y - h + 14} L{x + w + 26} {y - h + 14} L{x + w + 4} {y - h - 92} L{x - 4} {y - h - 92}Z" fill="{roof}"/>'
    m = int(w / 38)
    for q in range(m + 1): g += f'<path d="M{x - 4 + (w + 8) * q / m:.0f} {y - h - 90} L{x - 24 + (w + 48) * q / m:.0f} {y - h + 14}" stroke="{tile}" stroke-width="13" stroke-linecap="round" opacity=".8"/>'
    return g + f'<rect x="{x - 26}" y="{y - h + 10}" width="{w + 52}" height="12" fill="#000" opacity=".35"/>'

CIE = {"noche": "madrug", "amber": "amber", "dia": "colonia", "peste": "peste", "alba": "dawn"}
def CALLE_F(p, pal="noche", seed=3, base=1500, casas=None, moon_xy=None, sun_xy=None, stars_n=70, h=600, hills_=True, cobg=None, fogs=True):
    """calle colonial de frente (alzado): cielo, luna/sol, el cerro (Ávila) al fondo .{p}-far, casonas con la base en `base`, acera de losa y empedrado hasta y=1920.
    casas = [dict(x=, w=, v=, plan=, lit=, closed=, inner=, mark=…)] → ids {p}a, {p}b, {p}c…"""
    cp = CIE[pal]; s = defs(p, cp) + sky(p, cp) + (stars(p, seed, stars_n, 700) if pal in ("noche", "amber") and stars_n else "")
    if moon_xy: s += moon(p, *moon_xy)
    if sun_xy: s += sun(p, *sun_xy)
    s += wisps(p, seed + 9, [240, 380, 520], {"noche": "#7d93cf", "amber": "#e8c8a0", "peste": "#e8dca0"}.get(pal, "#ffffff"), .15)
    if hills_:
        c = {"noche": ("#0d1a30", "#2a4468"), "amber": ("#2a1510", "#7a4a2a"), "dia": ("#5f9a7a", "#a8d0a0"), "peste": ("#4a4024", "#8a7a44"), "alba": ("#5a7a86", "#d8c8a8")}[pal]
        s += f'<g class="{p}-far"><path d="M-80 {base - h + 60} C40 {base - h - 150} 180 {base - h - 235} 340 {base - h - 240} C480 {base - h - 245} 540 {base - h - 330} 700 {base - h - 325} C880 {base - h - 318} 960 {base - h - 170} 1080 {base - h - 110} C1130 {base - h - 80} 1160 {base - h} 1180 {base - h + 60}Z" fill="{c[0]}"/><path d="M-80 {base - h + 60} C40 {base - h - 150} 180 {base - h - 235} 340 {base - h - 240} C480 {base - h - 245} 540 {base - h - 330} 700 {base - h - 325} C880 {base - h - 318} 960 {base - h - 170} 1080 {base - h - 110} C1130 {base - h - 80} 1160 {base - h} 1180 {base - h + 60}" stroke="{c[1]}" stroke-width="5" fill="none" opacity=".5"/></g>'
    casas = casas or [dict(x=-60, w=600, v=0, plan="VP"), dict(x=540, w=640, v=1, plan="VV")]
    for q, c in enumerate(casas):
        c = dict(c); x = c.pop("x"); w = c.pop("w"); s += casona(f"{p}{'abcd'[q]}", p, x, base + c.pop("dy", 0), w, c.pop("h", h), pal, **c)
    g = {"noche": ("#1a2338", "#0c111d", ("#161d2f", "#1d2740", "#101626"), "#3a4c74"), "amber": ("#3a2418", "#160d08", ("#2c1b12", "#3a2417", "#20130c"), "#8a5a34"), "dia": ("#d8c49a", "#a08a62", ("#b8a47c", "#c8b48c", "#a8946c"), "#f0e2c0"),
         "peste": ("#6e6040", "#3a3220", ("#4e452e", "#5c5236", "#423a26"), "#9a8a5a"), "alba": ("#b8a07c", "#6e5e4c", ("#8a7862", "#9a8870", "#786854"), "#e0cca8")}[pal]
    s += f'<rect x="-40" y="{base - 2}" width="1160" height="46" fill="{g[0]}"/>' + "".join(f'<path d="M{x} {base} L{x - 8} {base + 44}" stroke="#000" stroke-opacity=".25" stroke-width="4"/>' for x in range(20, 1100, 150)) + f'<rect x="-40" y="{base + 40}" width="1160" height="10" fill="#000" opacity=".35"/>'
    s += empedrado(p, base + 48, 1930, seed + 20, g[2], g[3], base=g[1], rows=8)
    if fogs and pal in ("noche", "peste", "amber"): s += fog(p, [base - 60, base + 80], .16, {"noche": "#9fb4d8", "peste": "#d8cc90", "amber": "#e8c8a0"}[pal])
    return s
def CALLEJS(p, d, fogs=True, far=True): return FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + (PAR(p, "far", -10, 10, d) if far else "") + (FOG(p, 120) if fogs else "")

def POSTIGOS(i, t0, dur=.4, a=1.0, b=.12, ease="power2.inOut", imm=True):
    """los postigos de una reja pasan de escala a → b (1 cerrado, .12 abierto)"""
    return (FT(f"#{i}-pL", {"scaleX": a, "svgOrigin": "0 0"}, {"scaleX": b, "duration": dur, "ease": ease, "immediateRender": imm}, round(t0, 3)) + FT(f"#{i}-pR", {"scaleX": a, "svgOrigin": "0 0"}, {"scaleX": b, "duration": dur, "ease": ease, "immediateRender": imm}, round(t0, 3)))

# ---------------- interior: la alcoba con la ventana
def ALCOBA(p, *, wall=("#2c2a34", "#17161e"), wx=540, wy=1650, ww=430, wh=560, view="", closed=1.0, light=ENF, floor="#1a1512", cross=True, slits=True, k=70, wood="#4a3524", lop=.75, rayop=.4):
    """la alcoba vista desde adentro: muro encalado en sombra, ventana con dos postigos de tabla ({p}-psL/{p}-psR, scaleX 1 = cerrados), luz por las rendijas .{p}-sl, charco de luz en el piso .{p}-ry y `view` = lo que se ve afuera (tras la reja)"""
    x0, y0 = wx - ww / 2, wy - wh; hw = ww / 2
    s = (f'<defs><linearGradient id="{p}-mur" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{wall[1]}"/><stop offset=".6" stop-color="{wall[0]}"/><stop offset="1" stop-color="{wall[1]}"/></linearGradient></defs>'
         f'<rect width="1080" height="1920" fill="url(#{p}-mur)"/><rect y="1740" width="1080" height="200" fill="{floor}"/><rect y="1732" width="1080" height="12" fill="#000" opacity=".4"/>')
    s += "".join(f'<path d="M0 {y} L1080 {y + 10}" stroke="#000" stroke-opacity=".25" stroke-width="4"/>' for y in (1790, 1850)) + '<path d="M-20 150 L1100 150 L1100 96 L-20 96Z M-20 40 L1100 40 L1100 -20 L-20 -20Z" fill="#0f0b09"/>'
    if cross: s += '<path d="M540 520 L540 740 M476 588 L604 588" stroke="#0c0907" stroke-width="20" stroke-linecap="round"/><path d="M536 522 L536 738" stroke="#fff" stroke-opacity=".06" stroke-width="5"/>'
    s += glowc(p, wx, wy - wh / 2, ww * 1.25, light, .28, k, "wg") + f'<rect x="{x0 - 34}" y="{y0 - 34}" width="{ww + 68}" height="{wh + 60}" fill="#0f0b09"/><rect x="{x0 - 20}" y="{y0 - 20}" width="{ww + 40}" height="{wh + 32}" fill="#241a12"/>'
    s += f'<clipPath id="{p}-wcp"><rect x="{x0}" y="{y0}" width="{ww}" height="{wh}"/></clipPath><g clip-path="url(#{p}-wcp)"><rect x="{x0}" y="{y0}" width="{ww}" height="{wh}" fill="#0a1424"/>{view}<rect class="{p}-sl" x="{x0}" y="{y0}" width="{ww}" height="{wh}" fill="{light}" opacity="{lop if not view else 0}"/></g>'
    s += "".join(f'<rect x="{x0 + ww * (q + 1) / 8 - 4:.0f}" y="{y0}" width="8" height="{wh}" fill="#0c0907"/>' for q in range(7)) + f'<rect x="{x0}" y="{y0 + wh * .3:.0f}" width="{ww}" height="9" fill="#0c0907"/><rect x="{x0}" y="{y0 + wh * .68:.0f}" width="{ww}" height="9" fill="#0c0907"/>'
    for sd, nm, tx in ((-1, "psL", x0), (1, "psR", x0 + ww)):
        a = 0 if sd < 0 else -hw; pw = (hw - 9) / 3; g = ""
        for q in range(3): g += f'<rect x="{a + 2 + q * (pw + 3):.1f}" y="4" width="{pw - 1:.1f}" height="{wh - 8}" fill="{wood}"/><path d="M{a + 10 + q * (pw + 3):.1f} 40 q8 {wh / 3:.0f} -2 {wh - 90}" stroke="#000" stroke-opacity=".22" stroke-width="3" fill="none"/>'
        g += "".join(f'<rect x="{a + 4}" y="{wh * f:.0f}" width="{hw - 8}" height="34" fill="#38271a"/>' for f in (.14, .76)) + f'<circle cx="{(a + hw - 24) if sd < 0 else (a + 24)}" cy="{wh * .5:.0f}" r="10" fill="#8a7a50"/>'
        s += f'<g transform="translate({tx},{y0})"><g id="{p}-{nm}"{f' transform="scale({closed},1)"' if closed != 1 else ""}>{g}</g></g>'
    if slits: s += f'<path class="{p}-ry" d="M{x0 + 40} 1744 L{x0 + ww - 40} 1744 L{x0 + ww + 90} 1920 L{x0 - 90} 1920Z" fill="{light}" opacity="{rayop}" filter="url(#{p}-soft)"/>'
    return s
def ALCJS(p, d, lo=.5, hi=.85, seed=5): return FLK(f".{p}-sl", d, lo, hi, .15, seed) + FLK(f".{p}-ry", d, .18, .42, .15, seed) + FLK(f".{p}-wg", d, .16, .32, .15, seed + 1)
def PSOPEN(p, t0, dur=.5, a=1.0, b=.14, ease="power2.inOut"):
    return (FT(f"#{p}-psL", {"scaleX": a, "svgOrigin": "0 0"}, {"scaleX": b, "duration": dur, "ease": ease}, round(t0, 3)) + FT(f"#{p}-psR", {"scaleX": a, "svgOrigin": "0 0"}, {"scaleX": b, "duration": dur, "ease": ease}, round(t0, 3)))

# ---------------- la fosa
def CAMPO_N(p, hz=1180, seed=5, pal="madrug", moon_xy=None, stars_n=80):
    """campo santo improvisado, de noche: horizonte con lomas, cruces de palo y niebla. .{p}-far .{p}-gr .{p}-fogb .{p}-wisp"""
    s = defs(p, pal) + sky(p, pal) + stars(p, seed, stars_n, 800) + (moon(p, *moon_xy) if moon_xy else "") + wisps(p, seed + 9, [260, 420, 600], "#7d93cf", .14)
    s += f'<g class="{p}-far">' + hills(p, hz, "#0a1424", seed + 2, 40, "#22384e") + '</g>' + f'<rect y="{hz + 40}" width="1080" height="{1900 - hz}" fill="#141a20"/>'
    r = R(seed)
    for q in range(9): x = 60 + q * 122 + r.randint(-26, 26); yy = hz + 60 + r.randint(0, 90); k = .5 + (yy - hz) / 260; s += f'<g transform="translate({x},{yy}) scale({k:.2f}) rotate({r.randint(-9, 9)})"><path d="M0 0 L0 -130 M-38 -90 L38 -90" stroke="#070b12" stroke-width="15" stroke-linecap="round"/><path d="M-4 0 L-4 -128" stroke="#4a6488" stroke-opacity=".5" stroke-width="3"/><ellipse cx="0" cy="4" rx="46" ry="11" fill="#0c1016"/></g>'
    return s + fog(p, [hz + 40, hz + 150], .18, "#9fb4d8")
def CAMPOJS(p, d): return FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + PAR(p, "far", -8, 8, d) + FOG(p, 120)
def FOSA(p, hz=1180, seed=5, pal="madrug", bodies=True, glow=None, moon_xy=None):
    """la fosa abierta en primer plano (borde lejano y≈1420, borde cercano y≈1700), con bultos adentro. `glow` = svg que se pinta dentro o en el borde lejano (fuego, el carretero que cae…), antes del borde cercano"""
    s = CAMPO_N(p, hz, seed, pal, moon_xy)
    s += '<path d="M-60 1440 C40 1330 190 1330 250 1420 L210 1500 L-60 1520Z" fill="#2c241c"/><path d="M840 1430 C900 1330 1040 1320 1140 1420 L1140 1530 L870 1500Z" fill="#2c241c"/><path d="M-60 1440 C40 1330 190 1330 250 1420 M840 1430 C900 1330 1040 1320 1140 1420" stroke="#6a5a44" stroke-width="5" fill="none" opacity=".5"/>'
    s += '<path d="M150 1420 L930 1420 L1090 1712 L-10 1712Z" fill="#050406"/><path d="M150 1420 L930 1420 L960 1476 L120 1476Z" fill="#241c16"/><path d="M150 1420 L930 1420" stroke="#6a5a44" stroke-width="6" opacity=".7"/>'
    if bodies: s += "".join(bulto(x, y, sc, ro, c) for x, y, sc, ro, c in ((300, 1560, .95, 4, 1), (640, 1550, .95, -6, 3), (850, 1590, .9, 8, 0), (460, 1610, 1.1, -3, 4), (760, 1650, 1.15, 5, 2), (180, 1650, 1.1, -5, 5)))
    s += '<path d="M150 1476 L930 1476 L1090 1712 L-10 1712Z" fill="#000" opacity=".35"/>'
    if glow: s += glow
    s += '<path d="M-40 1690 Q160 1650 330 1700 Q520 1740 700 1698 Q900 1652 1120 1700 L1120 1930 L-40 1930Z" fill="#1d1812"/><path d="M-40 1690 Q160 1650 330 1700 Q520 1740 700 1698 Q900 1652 1120 1700" stroke="#7a6a50" stroke-width="6" fill="none" opacity=".55"/>'
    return s + pasto(p, 1935, seed + 3, 20, "#0a0d10", "#3a4a4a", 50, 120)

# ---------------- lugares
def castillo(x, y, s=1.0, wall="#c9b07e", dk="#8a7450", cls=None):
    """el fortín del puerto: baluartes en talud, garitas y bandera; base en (x,y), ≈ 620 px de ancho"""
    g = f'<g transform="translate({x},{y}) scale({s})"' + (f' class="{cls}"' if cls else "") + '>'
    g += f'<path d="M-310 0 L-270 -150 L270 -150 L310 0Z" fill="{wall}"/><path d="M60 -150 L270 -150 L310 0 L90 0Z" fill="{dk}" opacity=".55"/><path d="M-274 -138 L274 -138" stroke="{dk}" stroke-width="9"/>'
    g += "".join(f'<rect x="{xx}" y="-176" width="34" height="30" fill="{wall}"/>' for xx in range(-250, 250, 62)) + "".join(f'<path d="M{xx} -62 a16 16 0 0 1 32 0 l0 24 l-32 0Z" fill="#3a2e1e"/>' for xx in (-200, -110, -20, 70, 160))
    for xx in (-286, 262): g += f'<rect x="{xx - 4}" y="-214" width="44" height="76" fill="{wall}"/><path d="M{xx - 10} -214 Q{xx + 18} -262 {xx + 46} -214Z" fill="{dk}"/><rect x="{xx + 12}" y="-196" width="10" height="26" fill="#3a2e1e"/>'
    return g + f'<rect x="-6" y="-330" width="9" height="180" fill="{dk}"/><g id="cst-fl"><path d="M3 -328 L104 -318 L92 -290 L104 -262 L3 -272Z" fill="#f3ead2"/><path d="M12 -322 L92 -270 M12 -278 L94 -316" stroke="#b8322a" stroke-width="10"/></g></g>'

def BG_PUERTO(p, pal="colonia", seed=4, hz=1180, sun_xy=None):
    """Puerto Cabello en la colonia: bahía, fortín, bergantines y muelle con casas a la derecha. .{p}-far .{p}-wv (olas)"""
    d = pal == "colonia"; s = defs(p, pal) + sky(p, pal) + (sun(p, *sun_xy) if sun_xy else "") + clouds(p, seed, [300, 470, 640], "#ffffff", .5 if d else .14)
    s += f'<g class="{p}-far"><path d="M-60 {hz} L-60 {hz - 150} Q120 {hz - 260} 300 {hz - 200} Q520 {hz - 330} 760 {hz - 230} Q940 {hz - 290} 1140 {hz - 170} L1140 {hz}Z" fill="#7fb09a"/><path d="M-60 {hz - 60} Q200 {hz - 130} 460 {hz - 90} Q760 {hz - 150} 1140 {hz - 70} L1140 {hz}Z" fill="#5f9a7c"/></g>'
    s += f'<defs><linearGradient id="{p}-mar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5fb4c4"/><stop offset="1" stop-color="#1f6a86"/></linearGradient></defs><rect y="{hz - 4}" width="1080" height="{1930 - hz}" fill="url(#{p}-mar)"/>'
    r = R(seed); s += f'<g class="{p}-wv">' + "".join(f'<path d="M{r.randint(-40, 1000)} {hz + 20 + q * 17} q{20 + q} -8 {40 + q * 2} 0" stroke="#e6fbff" stroke-width="{2 + q * .09:.1f}" fill="none" opacity="{r.uniform(.2, .5):.2f}" stroke-linecap="round"/>' for q in range(34)) + '</g>'
    return s

def iglesia_cand(p, x, y, s=1.0, wall="#8a6a4c", lite="#b08c62", dk="#2a1710", roof="#3a1f16", lit=True, cls="igl"):
    """la iglesia de La Candelaria (versión libre): fachada con frontón curvo y dos torres; base en (x,y), ≈ 560 × 900 px"""
    g = f'<g class="{p}-{cls}" transform="translate({x},{y}) scale({s})"><rect x="-190" y="-470" width="380" height="470" fill="{wall}"/><path d="M-190 -470 Q-110 -480 -80 -560 Q0 -640 80 -560 Q110 -480 190 -470Z" fill="{wall}"/><path d="M-190 -470 Q-110 -480 -80 -560 Q0 -640 80 -560 Q110 -480 190 -470" stroke="{lite}" stroke-width="10" fill="none"/>'
    for sg in (-1, 1):
        g += f'<rect x="{sg * 235 - 65}" y="-640" width="130" height="640" fill="{wall}"/><rect x="{sg * 235 - 65}" y="-640" width="18" height="640" fill="{lite}" opacity=".35"/><rect x="{sg * 235 - 76}" y="-650" width="152" height="18" fill="{lite}"/><rect x="{sg * 235 - 76}" y="-470" width="152" height="14" fill="{lite}" opacity=".7"/>'
        g += f'<path d="M{sg * 235 - 28} -500 L{sg * 235 - 28} -580 A28 28 0 0 1 {sg * 235 + 28} -580 L{sg * 235 + 28} -500Z" fill="{dk}"/><path d="M{sg * 235 - 13} -520 Q{sg * 235 - 13} -552 {sg * 235} -554 Q{sg * 235 + 13} -552 {sg * 235 + 13} -520Z" fill="#c9a24a" opacity=".85"/><path d="M{sg * 235 - 60} -650 Q{sg * 235} -770 {sg * 235 + 60} -650Z" fill="{roof}"/><path d="M{sg * 235} -716 L{sg * 235} -780 M{sg * 235 - 16} -758 L{sg * 235 + 16} -758" stroke="{lite}" stroke-width="7"/>'
    g += f'<path d="M0 -600 L0 -690 M-24 -660 L24 -660" stroke="{lite}" stroke-width="10"/><path d="M-62 0 L-62 -200 A62 62 0 0 1 62 -200 L62 0Z" fill="{dk}"/><path d="M-62 0 L-62 -200 A62 62 0 0 1 62 -200 L62 0" stroke="{lite}" stroke-width="12" fill="none"/><circle cx="0" cy="-380" r="42" fill="{"#ffcf7a" if lit else dk}"/><circle cx="0" cy="-380" r="42" fill="none" stroke="{lite}" stroke-width="10"/><path d="M0 -422 L0 -338 M-42 -380 L42 -380" stroke="{dk}" stroke-width="6"/>'
    for xx in (-130, 130): g += f'<rect x="{xx - 26}" y="-300" width="52" height="150" rx="26" fill="{dk}"/><rect x="{xx - 26}" y="-300" width="52" height="150" rx="26" fill="none" stroke="{lite}" stroke-opacity=".6" stroke-width="7"/>'
    return g + '</g>'

def COLA_VAPOR(p, pts, w=60, col="#b9cf5a", cls="vp", op=.4):
    """hilo de vapor (el olor): trazo ancho y suave que serpentea por los puntos; anímalo con strokeDashoffset 1,1→0"""
    d = f"M{pts[0][0]} {pts[0][1]} " + " ".join(f"S{(a[0] + b[0]) / 2 + 40:.0f} {(a[1] + b[1]) / 2 - 30:.0f} {b[0]} {b[1]}" for a, b in zip(pts, pts[1:]))
    return f'<g filter="url(#{p}-soft)"><path class="{p}-{cls}" d="{d}" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round" opacity="{op}"/><path class="{p}-{cls}" d="{d}" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" stroke="#eef2b0" stroke-width="{w * .3:.0f}" fill="none" stroke-linecap="round" opacity="{op * .8:.2f}"/></g>'

def ETI(p, txt, top=292, size=120, col="#f6f1de", t=.12, out=None): return NOMBRE(p, txt, top, size, col, t, out)

def mula(i, p, x, y, s=1.0, flip=1, tint=None):
    """mula de tiro: la del kit sin la carga del lomo, con collera y retranca"""
    g = mule(i, p, x, y, s, flip, tint); a = g.index('<path d="M-90 -214'); b = g.index('</g><g id="' + i + '-head"')
    return g[:a] + '<path d="M96 -196 Q132 -150 100 -84" stroke="#3a2415" stroke-width="22" fill="none" stroke-linecap="round"/><path d="M-120 -140 L104 -134 M-60 -188 L-52 -84" stroke="#2c1c11" stroke-width="9" fill="none"/><path d="M-128 -170 Q-160 -130 -148 -84" stroke="#4a382a" stroke-width="13" fill="none" stroke-linecap="round"/>' + g[b:]
def MULEIDLE(i, d): return FT(f"#{i}-head", {"rotation": -3, "svgOrigin": "132 -176"}, {"rotation": 4, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.1))}, 0)

def CALLE_P(p, seed=2, lit=(), pal="madrug", moon_xy=None, star_n=70, tones=None, fogy=(900, 1010)):
    """la calle en fuga (de frente): punto de fuga (540, 860). El Carretón que viene: suelo y = 860 + 622·s"""
    st, pr = calle_fuga(p, 540, 860, 640, 1.7, 2.7, 30, seed, lit=lit, **(tones or {}))
    s = defs(p, pal) + sky(p, pal) + stars(p, seed + 3, star_n, 700) + (moon(p, *moon_xy) if moon_xy else "")
    s += f'<g class="{p}-far"><path d="M-60 900 L-60 760 C120 690 300 700 420 660 C600 600 780 640 900 700 C1000 740 1100 760 1140 780 L1140 900Z" fill="#0d1a30"/></g>' + st
    return s + (fog(p, list(fogy), .24) if fogy else "")
def VIENE(i, s0, s1, t0, t1, ease="none", x=540): return MOVE(i, x, x, t0, t1, round(860 + 622 * s0), round(860 + 622 * s1), s0, s1, ease)

def POLVO(p, cx, cy, n=5, col="#b8ac90", cls="pv", k=80, seed=3, op=.5):
    r = R(seed); return "".join(bruma(p, cx + r.randint(-130, 130), cy + r.randint(-20, 14), r.randint(70, 130), r.randint(26, 48), op, k + q, cls, col) for q in range(n))
def POLVOJS(p, t0, cls="pv", d=1.3): return FT(f".{p}-{cls}", {"opacity": 0, "scale": .4, "transformOrigin": "50% 100%"}, {"opacity": .55, "scale": 1.0, "duration": .22, "stagger": .03, "ease": "power2.out"}, round(t0, 3)) + TO(f".{p}-{cls}", {"opacity": 0, "scale": 1.7, "duration": d, "ease": "power1.out"}, round(t0 + .3, 3))

def TIERRA(p, seed=4, col=("#241a13", "#150e0a", "#2e2219", "#1c130d"), cx=540, cy=1150):
    """el fondo de la fosa visto desde arriba: tierra removida con piedras y raíces, luz de luna al centro"""
    r = R(seed); s = defs(p, "madrug") + f'<rect width="1080" height="1920" fill="{col[1]}"/>' + glowc(p, cx, cy, 900, "#7a93b8", .3, 90, "tl")
    s += "".join(f'<ellipse cx="{r.randint(0, 1080)}" cy="{r.randint(120, 1900)}" rx="{r.randint(20, 90)}" ry="{r.randint(10, 34)}" fill="{r.choice((col[0], col[2], col[3]))}" transform="rotate({r.randint(-20, 20)} 540 960)"/>' for _ in range(70))
    return s + "".join(f'<circle cx="{r.randint(0, 1080)}" cy="{r.randint(120, 1900)}" r="{r.randint(5, 13)}" fill="#4a4038" opacity=".6"/>' for _ in range(46))

def manos_lavar(i, p, x, y, s=1.0, skin="#8d5c3e", dk="#5a3622", cuff="#a89c80"):
    """las dos manos del carretero vistas por él mismo (dorsos); manchas .{i}-mc (opacity .82: anímalas con MANCHAS); {i}-hL / {i}-hR para temblar"""
    g = ""
    for sg, nm, pts in ((-1, "hL", [(-30, -60, 2.4, 20), (16, -130, 1.9, 60), (-6, -20, 1.6, 0), (30, -230, 1.2, 80)]), (1, "hR", [(18, -96, 2.6, 40), (-22, -150, 1.7, 10), (-10, -36, 1.8, 70), (-42, -240, 1.1, 0), (24, -270, 1.0, 40)])):
        g += f'<g transform="translate({x + sg * 175 * s:.0f},{y}) scale({s * -sg},{s}) rotate(-6)"><g id="{i}-{nm}">' + mano_arriba(0, 0, 1, 1, skin, dk).replace("#cfc8b8", cuff) + _mch(pts, f"{i}-mc") + '</g></g>'
    return g

def maceta(p, x, y, s=1.0, cols=("#e85a4a", "#f2c14e", "#e88ab0"), cls="mt"):
    """maceta de barro con tres flores: cada flor es .{p}-{cls}{k} (gírala con svgOrigin '0 0' para marchitarla)"""
    g = f'<g transform="translate({x},{y}) scale({s})">'
    for k, (dx, h, c) in enumerate(((-34, 130, cols[0]), (0, 172, cols[1]), (34, 118, cols[2]))):
        g += (f'<g transform="translate({dx * .5:.0f},-60)"><g class="{p}-{cls}{k}"><path d="M0 0 Q{dx * .3:.0f} {-h * .5:.0f} {dx} {-h}" stroke="#3f7a3a" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M{dx * .2:.0f} {-h * .4:.0f} q30 -22 44 -6 q-16 20 -44 6Z" fill="#4a8a40"/>'
              + "".join(f'<ellipse cx="{dx + 17 * math.cos(q * 1.257):.0f}" cy="{-h + 17 * math.sin(q * 1.257):.0f}" rx="13" ry="13" fill="{c}"/>' for q in range(5)) + f'<circle cx="{dx}" cy="{-h}" r="10" fill="#6a3a1a"/><g class="{p}-{cls}g" opacity="0"><circle cx="{dx}" cy="{-h}" r="33" fill="#4a4630" opacity=".72"/></g></g></g>')
    return g + '<path d="M-60 -66 L60 -66 L44 14 L-44 14Z" fill="#a8562f"/><rect x="-68" y="-82" width="136" height="26" rx="5" fill="#c06a3c"/><path d="M20 -56 L60 -56 L44 14 L16 14Z" fill="#000" opacity=".16"/></g>'

_LIDS = '<path d="M-31 -2 Q-19 8 -7 -2 M7 -2 Q19 8 31 -2" stroke="#1a100a" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
def ONDAS(p, cx, cy, t0, n=4, col=None, w=7, gap=.3, dur=1.3, sc=7, op=.8, ang=70, r0=70):
    """ondas de sonido hacia los dos lados desde (cx,cy) → (svg, js)"""
    a, ja = WAVES(p, cx, cy, t0, n, 1, "wv", col or ENF, w, gap, dur, sc, op, ang, r0); b, jb = WAVES(p, cx, cy, t0, n, -1, "wx", col or ENF, w, gap, dur, sc, op, ang, r0)
    return a + b, ja + jb

def VEC(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """el vecino enfermo (y luego sano): camisa de dormir gris verdosa, sin bigote"""
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#b9825f", hair="#3a261a", shirt="#c3cfc4", pants="#7a8478", mustache=False, flip=flip, tint=tint, **kw)

def cama_vacia(i, p, x, y, s=1.0, **kw):
    """la cama del kit sin nadie (la cobija corrida)"""
    g = cama(i, p, x, y, s, **kw); a = g.index(f'<g id="{i}-head">'); b = g.index(f'<g id="{i}-cov">'); return g[:a] + g[b:]

def cortina(p, x, y, w, h, cls="cu", col="#f3ecdc", flip=1, k=5):
    """cortina de tela clara colgada en (x,y) (esquina superior); .{p}-{cls} se mece con skewX desde arriba"""
    d = f"M0 0 L{w} 0 " + f"C{w * 1.08:.0f} {h * .35:.0f} {w * .86:.0f} {h * .7:.0f} {w * 1.02:.0f} {h} " + " ".join(f"Q{w * (1 - (q + .5) / k):.0f} {h + (26 if q % 2 else -10)} {w * (1 - (q + 1) / k):.0f} {h}" for q in range(k)) + f" C{-w * .12:.0f} {h * .66:.0f} {w * .08:.0f} {h * .3:.0f} 0 0Z"
    return (f'<g transform="translate({x},{y}) scale({flip},1)"><g class="{p}-{cls}"><path d="{d}" fill="{col}"/>' + "".join(f'<path d="M{w * (q + .7) / k:.0f} 6 C{w * (q + .9) / k:.0f} {h * .35:.0f} {w * (q + .5) / k:.0f} {h * .7:.0f} {w * (q + .8) / k:.0f} {h - 6}" stroke="#000" stroke-opacity=".12" stroke-width="{max(6, w // 16)}" fill="none"/>' for q in range(k)) + '</g></g>')
def CORTJS(p, d, cls="cu", a=-3, b=14, per=.9): return FT(f".{p}-{cls}", {"skewX": a, "scaleX": 1, "svgOrigin": "0 0"}, {"skewX": b, "scaleX": 1.1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)

def SOPLO(p, x, y, col="#e6ecf6", cls="so", n=3, flip=1, op=.6):
    """aliento o soplo: volutas que salen de la boca hacia el lado `flip` (.{p}-{cls})"""
    return "".join(f'<path class="{p}-{cls}" d="M{x} {y + q * 16 - 14} q{flip * 50} {-16 + q * 10} {flip * 96} {-4 + q * 12} q{flip * 30} 8 {flip * 26} 24" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" stroke="{col}" stroke-width="{11 - q * 2}" fill="none" stroke-linecap="round" opacity="{op}"/>' for q in range(n))
def SOPLOJS(p, t, cls="so", dur=.5, hold=.25): return FT(f".{p}-{cls}", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": dur, "stagger": .07, "ease": "power2.out"}, round(t, 3)) + TO(f".{p}-{cls}", {"opacity": 0, "x": 50, "duration": .45, "ease": "power1.in"}, round(t + dur + hold, 3))

_ROSARIO = '<g transform="translate(0,-122)"><path d="M-12 0 C-26 44 -8 74 0 84 C8 74 26 44 12 0" stroke="#e8d8a0" stroke-width="5" stroke-dasharray="1 9" stroke-linecap="round" fill="none"/><path d="M0 84 L0 118 M-11 96 L11 96" stroke="#e8d8a0" stroke-width="6" stroke-linecap="round"/></g>'
AMURO = ("#4c3423", "#24160e")       # muro ámbar de la alcoba de la minihistoria

def VENTANA_FUERA(p, i, state="calm", pal="amber", closed=.14, face="front", w=430, h=660, by=1590, look=0, fy=1880, s=2.25, enf=.2, k=20):
    """la ventana del hombre de La Candelaria vista desde la calle, en primer plano, con él adentro (rig {i}), y la luz enferma del Carretón en la cara"""
    wall, zoc, frame, roof, tile, door, leaf, iron = CAS[pal][1]
    g = defs(p, "amber") + f'<rect width="1080" height="1920" fill="{wall}"/><rect y="1700" width="1080" height="230" fill="{zoc}"/><rect y="1692" width="1080" height="10" fill="#000" opacity=".25"/>'
    r = R(31); g += "".join(f'<path d="M{r.randint(0, 1000)} {r.randint(120, 1600)} q{r.randint(14, 40)} {r.randint(-14, 14)} {r.randint(50, 110)} {r.randint(-8, 8)}" stroke="#000" stroke-opacity=".12" stroke-width="{r.randint(3, 7)}" fill="none" stroke-linecap="round"/>' for _ in range(24))
    g += f'<path d="M-30 150 L1110 150 L1110 -20 L-30 -20Z" fill="{roof}"/>' + "".join(f'<path d="M{x} -20 L{x} 150" stroke="{tile}" stroke-width="22" stroke-linecap="round" opacity=".8"/>' for x in range(6, 1090, 48)) + '<rect y="148" width="1080" height="34" fill="#000" opacity=".35"/>'
    inner = f'<rect x="{540 - w / 2}" y="{by - h}" width="{w}" height="{h}" fill="#7a5234"/>' + glowc(p, 620, by - h * .62, 330, "#ffc46a", .5, k + 1, "vl") + MV(i, CUR(i, p, 0, 0, 1.0, face, state, None, look=look, shadow=False)) + f'<rect class="{p}-en" x="{540 - w / 2}" y="{by - h}" width="{w}" height="{h}" fill="{ENF}" opacity="{enf}"/>'
    g += reja(f"{i}w", 540, by, w, h, 0, "#ffb347", inner, frame, iron, closed, 5, leaf)
    return g + glowc(p, 60, 1700, 820, ENF, .4, k, "gf"), PLACE(i, 540, fy, s) + FLK(f".{p}-en", DUR[p], enf * .6, enf * 1.25, .15, 4) + FLK(f".{p}-gf", DUR[p], .26, .46, .15, 6)
# =========================================================== ESCENAS 1–11 · el gancho, el nombre, Puerto Cabello y Eustaquio
# ---------------------------------------------------------------- 1 · una carreta sin caballos acaba de… (rueda sola y frena)
def s01():
    p = "s01"; d = DUR[p]
    s = CALLE_F(p, "noche", 3, 1480, [dict(x=-60, w=600, v=0, plan="VP"), dict(x=540, w=640, v=1, plan="VV", lit=(0,), closed=.5)], None)
    s += MV(f"{p}c", carreton(f"{p}c", p))
    html, css = TITLE2(p, "UNA CARRETA", "SIN CABALLOS", 292, 138, "#f6f1de", ENF)
    js = CAM(p, 1.04, 1.12, 0, 0, 0, -30) + CALLEJS(p, d) + ROLL(f"{p}c", -760, 350, 0, 2.05, 1770, 1.12, "power1.out") + BUMP(f"{p}c", 1.9, 6, .3) + STRAPS(f"{p}c", d, 12, .5) + GWFLK(p, d) + TIN(f"#{p}-t", .12, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · …detenerse frente a tu casa (la rueda, en primer plano, se frena y levanta polvo)
def s02():
    p = "s02"; d = DUR[p]; ts = .85
    s = CALLE_F(p, "noche", 3, 1480, [dict(x=-300, w=760, v=0, plan="VP"), dict(x=460, w=760, v=1, plan="VV", lit=(0,), closed=.5)], None)
    s += DARK(.25, "#04070f") + MV(f"{p}c", carreton(f"{p}c", p, lamp=False)) + POLVO(p, 560, 1800, 6)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -20) + CALLEJS(p, d) + ROLL(f"{p}c", 180, 470, 0, ts, 1800, 2.7, "power2.out") + BUMP(f"{p}c", ts, 3, .24, lamp=0) + POLVOJS(p, ts - .12) + SHAKE(p, ts, 9, 5, .05) + GWFLK(p, d, .2, .4, 6)
    js += TO(f"#{p}c-w1", {"rotation": "-=7", "duration": .22, "ease": "sine.inOut"}, ts + .04) + TO(f"#{p}c-w1", {"rotation": "+=5", "duration": .3, "ease": "sine.inOut"}, ts + .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 3 · NO TE ASOMES (desde adentro: la luz enferma por las rendijas y una mano que se arrepiente)
def s03():
    p = "s03"; d = DUR[p]
    s = ALCOBA(p, cross=False) + f'<g id="{p}-mn">' + mano_arriba(560, 1890, 1.25, 1, "#7a5a44", "#4a3222").replace("#cfc8b8", "#3a3844") + '</g>'
    html, css = TITLE2(p, "NO TE", "ASOMES", 290, 186, "#f6f1de", ENF)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -26) + ALCJS(p, d) + FT(f"#{p}-mn", {"y": 220}, {"y": 0, "duration": .5, "ease": "power2.out"}, .05) + TO(f"#{p}-mn", {"y": 300, "duration": .5, "ease": "power2.in"}, .85) + TIN(f"#{p}-t", T(p, 0, 11, -.12), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · en Venezuela la llaman el Carretón de la Muerte (viene de frente, entre la niebla)
def s04():
    p = "s04"; d = DUR[p]
    s = CALLE_P(p, 4, (), "madrug") + MV(f"{p}c", carreton_f(f"{p}c", p)) + NIEBLAS(p, 5, 6, 1240, 1760, .34, "#c8d49a", (240, 420))
    html, css = TITLE2(p, "EL CARRETÓN", "DE LA MUERTE", 290, 142, "#f6f1de", ENF)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + VIENE(f"{p}c", .42, 1.12, 0, d) + BUMP(f"{p}c", d, 7, .34, lamp=12) + GWFLK(p, d, .28, .5) + NIEBLASJS(p, d) + FOG(p, 120) + TIN(f"#{p}-t", T(p, 1, 4, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · y dicen que nadie la guía (las varas vacías y las correas colgando)
def s05():
    p = "s05"; d = DUR[p]
    s = CALLE_F(p, "noche", 8, 1420, [dict(x=-200, w=640, v=2, plan="PV"), dict(x=440, w=700, v=0, plan="VP")], None) + DARK(.22, "#04070f")
    s += MV(f"{p}c", carreton(f"{p}c", p))
    html, css, jn = ETI(p, "NADIE LA GUÍA", 292, 140, "#f6f1de", T(p, 1, 12, -.15), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + CALLEJS(p, d) + ROLL(f"{p}c", -640, -390, 0, d, 1880, 2.0) + BUMP(f"{p}c", d, 5, .34, lamp=14) + STRAPS(f"{p}c", d, 13, .62) + GWFLK(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · Puerto Cabello (la bahía, el fortín y los barcos)
def s06():
    p = "s06"; d = DUR[p]
    s = BG_PUERTO(p, "colonia", 4, 1200, (190, 640, 74)) + castillo(330, 1214, .86) + barco(f"{p}b", p, 800, 1330, .72, -1) + barco(f"{p}a", p, 640, 1640, 1.35)
    s += '<path d="M-20 1800 L420 1760 L420 1790 L-20 1840Z M-20 1840 L420 1790 L420 1930 L-20 1930Z" fill="#7a5a38"/><path d="M-20 1800 L420 1760 L420 1776 L-20 1818Z" fill="#a87e50"/>' + "".join(f'<rect x="{x}" y="{1716 - x * .09:.0f}" width="26" height="220" rx="6" fill="#5a3f26"/>' for x in (40, 190, 340))
    s += scrim(p, 740, 1130, .5, "#0c2436")
    html, css, jn = ETI(p, "PUERTO CABELLO", 292, 126, "#fff6e0", .5, d - .5)
    js = CAM(p, 1.0, 1.08, 0, -10, 0, 0) + CLOUDS(p, 90) + PAR(p, "wv", -26, 26, d) + PAR(p, "far", -8, 8, d) + jn
    for i, a, per in ((f"{p}a", 2.2, 1.5), (f"{p}b", 1.5, 1.2)): js += FT(f"#{i}-rk", {"rotation": -a, "svgOrigin": "0 40"}, {"rotation": a, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    return wrap(p, s, js, html, css.replace("text-shadow:0 6px 30px rgba(0,0,0,.85)", "text-shadow:0 4px 14px rgba(8,30,50,.95), 0 6px 30px rgba(0,0,0,.85)"))

# ---------------------------------------------------------------- 7 · en tiempos de la colonia (la calle viva, de día)
def s07():
    p = "s07"; d = DUR[p]
    s = CALLE_F(p, "dia", 7, 1500, [dict(x=-60, w=560, v=0, plan="PV", closed=.12), dict(x=500, w=640, v=1, plan="VP", closed=.12)])
    s += scrim(p, 230, 480, .34, "#123a5a") + scrim(p, 740, 1130, .55, "#1c1a12")
    s += MV(f"{p}s", SOLC(f"{p}s", p, 0, 0, 1.0, "front", "calm")) + MV(f"{p}w", person(f"{p}w", p, 0, 0, 1.0, "woman", "side", "calm", hat=False, skin="#b9825a", hair="#1a1410", shirt="#f2e8d2", skirt="#3f7a8a", hairstyle="bun", scarf="#d8a441"))
    s += MV(f"{p}m", person(f"{p}m", p, 0, 0, 1.0, "man", "side", "calm", hat=True, skin="#8d5c3e", hair="#15100c", shirt="#e8dcc0", pants="#6a5a44", flip=-1)) + dog(f"{p}g", p, 640, 1800, 1.15, -1)
    html, css, jn = ETI(p, "LA COLONIA", 292, 150, "#fff6e0", .28, d - .5)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + CALLEJS(p, d, fogs=False) + jn + DOG(f"{p}g", d)
    js += PLACE(f"{p}s", 890, 1680, 1.35) + BLINK(f"{p}s", [.6]) + MOVE(f"{p}w", 170, 330, 0, d, 1700, 1700, 1.4, 1.4) + LEGS(f"{p}w", d, .7, 14) + MOVE(f"{p}m", 760, 560, 0, d, 1660, 1660, 1.3, 1.3) + LEGS(f"{p}m", d, .7, 18)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · cuando la peste llenó las calles de muertos (cruces blancas en las puertas y bultos en la acera)
def s08():
    p = "s08"; d = DUR[p]
    s = CALLE_F(p, "peste", 4, 1470, [dict(x=-60, w=580, v=0, plan="PV", mark=True), dict(x=520, w=640, v=1, plan="VP", mark=True)])
    B = ((250, 1545, 1.0, 2, 0), (700, 1560, 1.05, -2, 3), (430, 1650, 1.2, 3, 1), (860, 1680, 1.2, -3, 4), (190, 1760, 1.4, -2, 2), (620, 1800, 1.5, 2, 5))
    s += "".join(f'<g class="{p}-b">{bulto(x, y, sc, ro, c)}</g>' for x, y, sc, ro, c in B) + NIEBLAS(p, 5, 4, 1300, 1800, .3, "#d8cc90", (240, 400)) + scrim(p, 740, 1130, .5, "#161206")
    html, css, jn = ETI(p, "LA PESTE", 288, 180, "#f3ecc8", T(p, 2, 13, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + CALLEJS(p, d) + NIEBLASJS(p, d, amp=80) + jn
    for q, i in enumerate((f"{p}ap", f"{p}bp")): js += FT(f"#{i}-mk", {"opacity": 0, "y": -26}, {"opacity": 1, "y": 0, "duration": .3, "ease": "power2.out"}, .15 + q * .3)
    js += FT(f".{p}-b", {"opacity": 0}, {"opacity": 1, "duration": .35, "stagger": .2, "ease": "power1.out"}, round(T(p, 2, 15), 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 9 · cada noche, un carretero recogía los cuerpos (con su mula, a la luz de un farol)
FAR = dict(col="#ffb347")
def s09():
    p = "s09"; d = DUR[p]
    s = CALLE_F(p, "noche", 9, 1460, [dict(x=-60, w=600, v=2, plan="VP", mark=True), dict(x=540, w=640, v=0, plan="PV", mark=True)], (170, 620, 58))
    s += MV(f"{p}c", carreton(f"{p}c", p, straps=False, **FAR)) + mula(f"{p}m", p, 0, 0, 1.0).replace('id="s09m-pos" transform="translate(0,0) scale(1.0,1.0)"', f'id="{p}m-pos" transform="translate(748,1706) scale(1.12,1.12)" filter="url(#{p}-t-night)"')
    s += MV(f"{p}b", bulto(0, 0, 1.15, 0, 2)) + MV(f"{p}e", EUS(f"{p}e", p, 0, 0, 1.0, "back", "calm", "night", mask=False))
    s += f'<circle class="{p}-lz" cx="520" cy="1420" r="620" fill="url(#{p}-lamp)" opacity=".22"/>'
    html, css, jn = ETI(p, "CADA NOCHE", 292, 150, "#ffd9a0", .28, 1.75)
    js = CAM(p, 1.0, 1.09, 0, 0, 0, -10) + CALLEJS(p, d) + jn + PLACE(f"{p}c", 332, 1700, .9) + MULEIDLE(f"{p}m", d) + FLK(f".{p}-lz", d, .15, .26, .16, 3) + GWFLK(p, d, .2, .34)
    js += FT(f"#{p}c-lm", {"rotation": -5, "svgOrigin": "0 0"}, {"rotation": 5, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    t = T(p, 3, 4, -.35)
    js += PLACE(f"{p}e", 250, 1850, 1.5) + MOVE(f"{p}b", 280, 262, t, t + .85, 1700, 1330, 1, .95, "power2.inOut") + FT(f"#{p}e-aL", {"rotation": 8, "svgOrigin": "0 0"}, {"rotation": 146, "duration": .85, "ease": "power2.inOut"}, t) + FT(f"#{p}e-aR", {"rotation": -8, "svgOrigin": "0 0"}, {"rotation": -146, "duration": .85, "ease": "power2.inOut"}, t)
    js += TO(f"#{p}e-aL", {"rotation": 14, "duration": .5, "ease": "sine.inOut"}, t + 1.25) + TO(f"#{p}e-aR", {"rotation": -14, "duration": .5, "ease": "sine.inOut"}, t + 1.25) + FT(f"#{p}e-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 9, "duration": .5, "ease": "sine.inOut"}, t + 1.4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 10 · se llamaba Eustaquio (se baja el pañuelo)
def s10():
    p = "s10"; d = DUR[p]
    s = CALLE_F(p, "noche", 10, 1400, [dict(x=-260, w=700, v=1, plan="PV"), dict(x=440, w=760, v=2, plan="VP")], None) + DARK(.3, "#05080f")
    s += glowc(p, 880, 1250, 520, "#ffb347", .34, 1, "gl") + MV(f"{p}e", EUS(f"{p}e", p, 0, 0, 1.0, "front", "sad", "night", mask=True)) + farolito(p, f"{p}f", 900, 1330, 1.7, "#ffb347", 5, "fg", True, "#ffe0a0")
    html, css, jn = ETI(p, "EUSTAQUIO", 288, 178, "#ffd9a0", .4, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -16) + CALLEJS(p, d) + jn + PLACE(f"{p}e", 480, 2080, 2.7) + PBREATH(f"{p}e", d, 4, 1.4) + BLINK(f"{p}e", [.5, 1.5]) + FLK(f".{p}-gl", d, .22, .38, .15, 4) + FLK(f".{p}-fg", d, .45, .65, .15, 5)
    js += FT(f"#{p}e-pn", {"y": 0}, {"y": 50, "duration": .45, "ease": "power2.inOut"}, .3) + FT(f"#{p}f", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · no lo hacía por gusto: lo obligaban (los soldados del rey)
def s11():
    p = "s11"; d = DUR[p]
    s = CALLE_F(p, "noche", 11, 1450, [dict(x=-60, w=620, v=0, plan="PV", mark=True), dict(x=560, w=620, v=1, plan="VP")], (210, 535, 56))
    s += "".join(bulto(x, y, sc, ro, c) for x, y, sc, ro, c in ((560, 1580, .9, 3, 1), (420, 1620, .95, -4, 4)))
    s += MV(f"{p}e", EUS(f"{p}e", p, 0, 0, 1.0, "front", "sad", "night", look=0)) + MV(f"{p}a", SOLC(f"{p}a", p, 0, 0, 1.0, "side", "angry", "night")) + MV(f"{p}b", SOLC(f"{p}b", p, 0, 0, 1.0, "side", "angry", "night", flip=-1, rifle=False))
    html, css, jn = ETI(p, "LO OBLIGABAN", 292, 140, "#ff9a7a", T(p, 3, 16, -.15), d - .5)
    t = T(p, 3, 13)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + CALLEJS(p, d) + jn + PLACE(f"{p}e", 530, 1770, 1.45) + PBREATH(f"{p}e", d, 4, 1.4) + BLINK(f"{p}e", [.8, 2.1]) + FT(f"#{p}e-head", {"rotation": 0, "y": 0, "svgOrigin": "0 40"}, {"rotation": -7, "y": 7, "duration": .7, "ease": "power2.inOut"}, t)
    js += MOVE(f"{p}a", 40, 190, 0, .9, 1800, 1800, 1.6, 1.6, "power2.out") + LEGS(f"{p}a", .9, .5, 16) + MOVE(f"{p}b", 1040, 890, 0, .9, 1800, 1800, 1.6, 1.6, "power2.out") + LEGS(f"{p}b", .9, .5, 16, 0, ("aL",))
    js += FT(f"#{p}b-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -86, "duration": .35, "ease": "back.out(1.6)", "immediateRender": False}, .95) + FT(f"#{p}b-aR", {"rotation": -86, "svgOrigin": "0 0"}, {"rotation": -72, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 5, "immediateRender": False}, 1.32)
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 12–25 · las manchas, la fosa, el fuego y el regreso
# ---------------------------------------------------------------- 12 · hasta que un día… (se lava las manos al amanecer)
def s12():
    p = "s12"; d = DUR[p]
    s = CALLE_F(p, "alba", 12, 1440, [dict(x=-60, w=600, v=1, plan="VP"), dict(x=540, w=640, v=2, plan="PV")], None, (190, 610, 70)) + scrim(p, 740, 1130, .55, "#241a18")
    s += f'<rect x="560" y="1560" width="330" height="26" rx="6" fill="#5a3f26"/><path d="M590 1584 L574 1800 M860 1584 L876 1800" stroke="#4a321e" stroke-width="22" stroke-linecap="round"/>' + palangana(p, 725, 1560, 1.3)
    s += MV(f"{p}e", EUS(f"{p}e", p, 0, 0, 1.0, "side", "calm", None))
    js = CAM(p, 1.0, 1.08, 0, -14, 0, 0) + CALLEJS(p, d, fogs=False) + PLACE(f"{p}e", 440, 1800, 1.7) + PBREATH(f"{p}e", d, 5, 1.0) + FT(f"#{p}e-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 13, "duration": .7, "ease": "power2.inOut"}, .15)
    for a, sg in (("aL", 1), ("aR", 1)): js += FT(f"#{p}e-{a}", {"rotation": -58 * sg, "svgOrigin": "0 0"}, {"rotation": -72 * sg, "duration": .24, "ease": "sine.inOut", "yoyo": True, "repeat": 7}, 0 if a == "aL" else .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · las manchas aparecieron en su propia piel (sus manos, vistas por él)
def s13():
    p = "s13"; d = DUR[p]
    s = TIERRA(p, 13, ("#8a7858", "#6e5e44", "#7c6b4e", "#645439"), 540, 1300).replace('fill="#4a4038"', 'fill="#a8946c"') + DARK(.12, "#1a1208") + f'<g transform="translate(540,1770) scale(2.9,3.2)">' + palangana(p, 0, 0, 1.0) + '</g>'
    s += manos_lavar(f"{p}m", p, 540, 1690, 1.36) + scrim(p, 740, 1130, .5, "#140e08")
    html, css, jn = ETI(p, "LAS MANCHAS", 292, 146, "#e8dcff", .3, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + jn + MANCHAS(f".{p}m-mc", .25, .16, .55) + "".join(FT(f"#{p}m-{h}", {"y": 0}, {"y": a, "duration": .09, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .09)}, 0) for h, a in (("hL", 5), ("hR", -5)))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · una noche, al borde de la fosa (tambalea junto a su carreta)
def s14():
    p = "s14"; d = DUR[p]
    IN = f'<g transform="translate(196,1412) scale(.78)">{carreton(f"{p}c", p, straps=False, load=False, shafts=False, **FAR)}</g>' + MV(f"{p}e", EUS(f"{p}e", p, 0, 0, 1.0, "front", "sad", "night", stains=True, mask=False))
    s = FOSA(p, 1160, 14, glow=IN, moon_xy=(860, 600, 64))
    html, css, jn = ETI(p, "LA FOSA", 292, 170, "#cfd8ea", T(p, 5, 4, .1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -16) + CAMPOJS(p, d) + jn + GWFLK(p, d, .18, .32) + FT(f"#{p}c-lm", {"rotation": -5, "svgOrigin": "0 0"}, {"rotation": 5, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += MOVE(f"{p}e", 470, 600, 0, 1.5, 1440, 1440, 1.2, 1.2, "power1.out") + LEGS(f"{p}e", 1.5, .75, 10, 0, ("aL",), 5) + FT(f"#{p}e", {"rotation": -5, "svgOrigin": "0 0"}, {"rotation": 6, "duration": .62, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0)
    js += FT(f"#{p}e-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -128, "duration": .7, "ease": "power2.out"}, .9) + BLINK(f"{p}e", [.9, 1.7])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 15 · cayó
def s15():
    p = "s15"; d = DUR[p]
    IN = f'<g id="{p}-ro">' + MV(f"{p}e", EUS(f"{p}e", p, 0, 0, 1.0, "front", "surprised", "night", stains=True, hat=False)) + '</g>' + MV(f"{p}h", sombrero_paja(0, 0, 1.5))
    s = FOSA(p, 1120, 14, glow=IN, moon_xy=(200, 600, 60)) + POLVO(p, 600, 1690, 5, "#6a5a48", "pv", 80, 6)
    js = CAM(p, 1.12, 1.24, -20, -20, 20, -20) + CAMPOJS(p, d) + MOVE(f"{p}e", 600, 620, .1, .75, 1440, 1700, 1.3, 1.3, "power2.in") + FT(f"#{p}-ro", {"rotation": 0, "svgOrigin": "600 1440"}, {"rotation": 34, "duration": .65, "ease": "power2.in"}, .1)
    js += "".join(FT(f"#{p}e-{a}", {"rotation": r0, "svgOrigin": "0 0"}, {"rotation": r1, "duration": .4, "ease": "power2.out"}, .08) for a, r0, r1 in (("aL", 30, 140), ("aR", -30, -140)))
    js += MOVE(f"{p}h", 600, 850, .16, 1.3, 1040, 1600, 1.0, 1.0, "power1.in") + FT(f"#{p}h-sc", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 150, "duration": 1.1, "ease": "none"}, .16) + POLVOJS(p, .7) + SHAKE(p, .74, 10, 5, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · entre los mismos muertos que había llevado (desde arriba, cierra los ojos)
def s16():
    p = "s16"; d = DUR[p]
    s = TIERRA(p, 16) + "".join(bulto(x, y, sc, ro, c) for x, y, sc, ro, c in ((250, 330, 1.7, -14, 3), (840, 300, 1.7, 12, 0), (560, 500, 1.8, -4, 4), (130, 620, 1.7, 24, 1), (950, 620, 1.7, -28, 5), (500, 760, 1.8, 7, 2), (120, 1050, 1.8, -66, 5), (985, 1040, 1.8, 72, 3), (170, 1560, 1.9, -98, 4), (930, 1580, 1.9, 82, 0)))
    s += f'<g transform="rotate(-9 540 1300)">' + MV(f"{p}e", EUS(f"{p}e", p, 0, 0, 1.0, "front", "sad", "night", stains=True, hat=False, shadow=False, ext="")) + '</g>' + sombrero_paja(770, 1220, 1.7, 24) + DARK(.16, "#04070f") + scrim(p, 740, 1110, .3)
    js = CAM(p, 1.16, 1.0, 0, 0, 30, 0) + FLK(f".{p}-tl", d, .24, .34, .3, 6) + PLACE(f"{p}e", 540, 1800, 2.1) + PBREATH(f"{p}e", d * .6, 3, 1.4) + FT(f"#{p}e-eyes", {"scaleY": 1, "opacity": 1, "transformOrigin": "50% 50%"}, {"scaleY": .1, "opacity": 0, "duration": .6, "ease": "power2.in"}, .7) + FT(f"#{p}e-lid", {"opacity": 0}, {"opacity": 1, "duration": .2}, 1.15)
    js += FT(f"#{p}e-aL", {"rotation": 34, "svgOrigin": "0 0"}, {"rotation": 26, "duration": 1.2, "ease": "sine.out"}, 0) + FT(f"#{p}e-aR", {"rotation": -52, "svgOrigin": "0 0"}, {"rotation": -40, "duration": 1.2, "ease": "sine.out"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · nadie bajó por él (desde el fondo de la fosa: los de arriba se van)
def s17():
    p = "s17"; d = DUR[p]
    s = defs(p, "madrug") + sky(p, "madrug") + stars(p, 17, 90, 1100) + wisps(p, 8, [520, 700], "#7d93cf", .16)
    s += glowc(p, 620, 860, 700, "#ff9a3a", .55, 1, "gl")
    figs = (("a", 330, 1.45, 1), ("b", 560, 1.5, 1), ("c", 790, 1.45, -1))
    for k, x, sc, fl in figs: s += MV(f"{p}{k}", SOLC(f"{p}{k}", p, 0, 0, 1.0, "front", "calm", "sil", fl, rifle=(k != "b"), shadow=False))
    s += antorcha(f"{p}t", p, 960, 1150, 1.15)
    r = R(17); s += '<g transform="translate(0,-120)"><path d="M-20 1250 Q120 1210 300 1246 Q520 1280 760 1240 Q940 1214 1100 1250 L1100 2060 L-20 2060Z" fill="#150f0b"/><path d="M-20 1250 Q120 1210 300 1246 Q520 1280 760 1240 Q940 1214 1100 1250" stroke="#8a6a48" stroke-width="7" fill="none" opacity=".6"/>'
    s += "".join(f'<path d="M{x} {1262 + r.randint(0, 20)} q{r.randint(-40, 40)} {r.randint(60, 120)} {r.randint(-30, 30)} {r.randint(140, 260)}" stroke="#2c1f15" stroke-width="{r.randint(6, 13)}" fill="none" stroke-linecap="round"/>' for x in range(60, 1060, 96)) + "".join(f'<ellipse cx="{r.randint(0, 1080)}" cy="{r.randint(1320, 1900)}" rx="{r.randint(14, 50)}" ry="{r.randint(9, 26)}" fill="#241a13"/>' for _ in range(34)) + '</g>'
    s += f'<g id="{p}-mn">' + mano_arriba(540, 1910, 1.3, 1, "#7a5038", "#3f2618").replace("#cfc8b8", "#a89c80") + '</g>'
    html, css, jn = ETI(p, "NADIE BAJÓ", 292, 156, "#cfd8ea", .15, d - .5)
    js = CAM(p, 1.0, 1.05, 0, 0, 0, 20) + FT(f".{p}-wisp", {"x": -40}, {"x": 40, "duration": d, "ease": "none"}, 0) + jn + FLAMES(f"{p}t", d) + FLK(f".{p}-gl", d, .25, .45, .14, 4) + FGLOW(p, d)
    for q, (k, x, sc, fl) in enumerate(figs): js += MOVE(f"{p}{k}", x, x + (-50, 10, 70)[q], .5 + q * .1, 1.9, 1142, 1142, sc, sc * .8, "power1.in") + TO(f"#{p}{k}-mv", {"opacity": 0, "duration": .5, "ease": "power1.in"}, 1.15 + q * .1)
    js += FT(f"#{p}-mn", {"y": 260}, {"y": 0, "duration": .7, "ease": "power2.out"}, 0) + TO(f"#{p}-mn", {"y": 320, "duration": .6, "ease": "power2.in"}, 1.15)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · quemaron la fosa
def s18():
    p = "s18"; d = DUR[p]
    FL = ((210, 1715, 2.2), (400, 1735, 2.9), (610, 1745, 3.4), (800, 1735, 2.7), (940, 1715, 2.0))
    IN = MV(f"{p}a", SOLC(f"{p}a", p, 0, 0, 1.0, "side", "calm", "sil", 1, rifle=False)) + MV(f"{p}b", SOLC(f"{p}b", p, 0, 0, 1.0, "side", "calm", "sil", -1, rifle=False)) + antorcha(f"{p}t", p, 190, 1420, .95) + antorcha(f"{p}u", p, 890, 1420, .95) + glowc(p, 540, 1500, 700, "#ff7a2a", .7, 2, "gf") + "".join(llamas_svg(f"{p}l{k}", x, y, sc) for k, (x, y, sc) in enumerate(FL))
    s = FOSA(p, 1160, 18, glow=IN) + brasas(p, 22, 18, 120, 960, 900, 1560) + LIGHT(p, 540, 1500, 900, "fl", .3)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + CAMPOJS(p, d) + PLACE(f"{p}a", 100, 1420, 1.15) + PLACE(f"{p}b", 980, 1420, 1.15) + FLAMES(f"{p}t", d) + FLAMES(f"{p}u", d, .22) + FLK(f".{p}-gf", d, .45, .8, .12, 3) + FLK(f".{p}-fl", d, .2, .4, .13, 5) + FGLOW(p, d) + EMBERS(p, d, rise=360, per=1.2)
    for k, (x, y, sc) in enumerate(FL): js += FLAMES(f"{p}l{k}", d, .18 + .02 * k, .03 * k)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · y quemaron la carreta
def s19():
    p = "s19"; d = DUR[p]
    FL = ((300, 1490, 2.6), (470, 1490, 3.7), (660, 1490, 3.0), (380, 1706, 1.5), (700, 1706, 1.7))
    s = CAMPO_N(p, 1150, 19) + glowc(p, 540, 1400, 760, "#ff7a2a", .62, 2, "gf") + "".join(llamas_svg(f"{p}l{k}", x, y, sc) for k, (x, y, sc) in enumerate(FL)) + f'<g id="{p}-ct"><g transform="translate(520,1700) scale(1.12)">{carreton(f"{p}c", p, load=False, lamp=False, glow=False, straps=False, burnt=True)}</g></g>'
    s += MV(f"{p}h", sombrero_paja(0, 0, 1.5)) + brasas(p, 24, 19, 160, 940, 760, 1560) + LIGHT(p, 540, 1450, 900, "fl", .3)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + CAMPOJS(p, d) + FLK(f".{p}-gf", d, .42, .74, .12, 3) + FLK(f".{p}-fl", d, .2, .4, .13, 5) + EMBERS(p, d, rise=420, per=1.3) + FT(f"#{p}-ct", {"rotation": 0, "svgOrigin": "520 1700"}, {"rotation": -3.5, "duration": .5, "ease": "power3.in"}, .85)
    js += MOVE(f"{p}h", 600, 760, .1, d, 1240, 700, .9, .62, "sine.inOut") + FT(f"#{p}h-sc", {"rotation": -14, "svgOrigin": "0 0"}, {"rotation": 22, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    for k, (x, y, sc) in enumerate(FL): js += FLAMES(f"{p}l{k}", d, .17 + .02 * k, .03 * k)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 20 · pero dicen que las ruedas… (la ceniza y la rueda quemada)
def _CENIZA(x=540, y=1690, s=1.0):
    r = R(20); g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="20" rx="440" ry="66" fill="#0a0a0c"/><path d="M-400 20 Q-300 -50 -150 -46 Q-30 -92 110 -60 Q280 -66 410 20 Q200 60 0 58 Q-220 60 -400 20Z" fill="#3a3a40"/><path d="M-300 -4 Q-160 -40 -40 -40 Q90 -64 220 -28" stroke="#6a6a74" stroke-width="9" fill="none" opacity=".6" stroke-linecap="round"/>'
    for q in range(9): g += f'<rect x="{r.randint(-300, 200)}" y="{r.randint(-60, 10)}" width="{r.randint(90, 200)}" height="{r.randint(16, 26)}" rx="5" fill="{r.choice(("#17120f", "#221a15", "#0d0a09"))}" transform="rotate({r.randint(-28, 28)})"/>'
    return g + '</g>'
def s20():
    p = "s20"; d = DUR[p]
    s = CAMPO_N(p, 1150, 20, moon_xy=(850, 580, 66)) + _CENIZA(540, 1700, 1.05) + f'<g transform="translate(560,1560) scale(1,.96) rotate(-12)">{rueda(f"{p}w", 0, 0, 230, True, broken=True)}</g>' + _CENIZA(560, 1790, .8)
    s += "".join(f'<circle class="{p}-bz{k % 3}" cx="{x}" cy="{y}" r="{r}" fill="#ff8a3a"/>' for k, (x, y, r) in enumerate(((360, 1700, 8), (450, 1740, 6), (610, 1760, 9), (720, 1710, 7), (820, 1742, 6), (270, 1752, 6), (540, 1700, 5)))) + NIEBLAS(p, 4, 20, 1380, 1640, .3, "#8a90a0", (160, 280))
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + CAMPOJS(p, d) + NIEBLASJS(p, d, amp=70) + "".join(FLK(f".{p}-bz{k}", d, .2, .9, .16, 3 + k) for k in range(3)) + FT(f"#{p}w", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 5, "duration": .3, "ease": "back.out(3)"}, T(p, 7, 4, .15)) + TO(f"#{p}w", {"rotation": 2, "duration": .4, "ease": "sine.inOut"}, T(p, 7, 4, .5))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · volvieron a sonar (la rueda se levanta entera, sola, con luz enferma)
def s21():
    p = "s21"; d = DUR[p]
    s = CAMPO_N(p, 1150, 20) + glowc(p, 540, 1420, 760, ENF, .5, 2, "gf") + _CENIZA(540, 1750, 1.1)
    ws, wj = ONDAS(p, 540, 1430, .1, 4, None, 7, .3, 1.3, 7, .8, 60, 70)
    s += ws + f'<g id="{p}-up">{rueda(f"{p}w", 540, 1430, 300)}</g>' + _CENIZA(560, 1840, .8) + brasas(p, 16, 21, 200, 900, 1300, 1700, "emb", ENF)
    html, css, jn = ETI(p, "VOLVIERON", 292, 168, ENF, .28, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + CAMPOJS(p, d) + jn + wj + FLK(f".{p}-gf", d, .35, .6, .13, 4) + FT(f"#{p}w", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 230, "duration": d, "ease": "power2.in"}, 0) + FT(f"#{p}-up", {"y": 130}, {"y": 0, "duration": .7, "ease": "power2.out"}, 0) + EMBERS(p, d, rise=420, per=1.3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 22 · desde entonces, pasa de madrugada (las ventanas se apagan a su paso)
def s22():
    p = "s22"; d = DUR[p]
    s = CALLE_F(p, "noche", 22, 1460, [dict(x=-60, w=600, v=1, plan="VV", lit=(0, 1)), dict(x=540, w=640, v=2, plan="VV", lit=(0, 1))])
    s += MV(f"{p}c", carreton(f"{p}c", p)) + NIEBLAS(p, 4, 22, 1640, 1860, .3, "#b8c890", (240, 400))
    html, css, jn = ETI(p, "DE MADRUGADA", 292, 136, "#f6f1de", .35, d - .5)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + CALLEJS(p, d) + NIEBLASJS(p, d, amp=90) + jn + ROLL(f"{p}c", -560, 620, 0, d, 1770, 1.0) + BUMP(f"{p}c", d, 6, .32) + STRAPS(f"{p}c", d, 12, .55) + GWFLK(p, d)
    for q, i in enumerate((f"{p}av0", f"{p}av1", f"{p}bv0", f"{p}bv1")): js += TO(f"#{i}-in", {"opacity": 0, "duration": .22, "ease": "power2.in"}, .35 + q * .42) + POSTIGOS(i, .25 + q * .42, .3, .3, 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 23 · madera que cruje (el eje, muy cerca)
def s23():
    p = "s23"; d = DUR[p]
    s = CALLE_F(p, "noche", 23, 1700, [dict(x=-300, w=860, v=2, plan="V", h=1100), dict(x=560, w=860, v=1, plan="V", h=1100)], None, hills_=False) + DARK(.42, "#04070f") + MV(f"{p}c", carreton(f"{p}c", p, lamp=False, shafts=False)) + scrim(p, 740, 1130, .34, "#120b06")
    ws, wj = ONDAS(p, 540, 1330, .05, 4, None, 8, .26, 1.1, 7, .85, 60, 80)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + CALLEJS(p, d, far=False) + wj + ROLL(f"{p}c", 480, 600, 0, d, 1930, 4.0) + BUMP(f"{p}c", d, 3, .22, lamp=0) + GWFLK(p, d, .2, .4, 7) + SHAKE(p, .5, 5, 6, .06)
    return wrap(p, s + ws, js)

# ---------------------------------------------------------------- 24 · quejidos (la carga respira)
def s24():
    p = "s24"; d = DUR[p]
    s = defs(p, "madrug") + sky(p, "madrug") + stars(p, 24, 60, 700) + glowc(p, 540, 1250, 860, ENF, .5, 2, "gf")
    B = ((230, 1660, 2.3, 2, 3), (890, 1665, 2.3, -3, 5), (560, 1500, 2.4, 3, 1), (60, 1440, 2.2, -5, 4), (1040, 1430, 2.2, 5, 0), (300, 1270, 2.3, 4, 2), (850, 1250, 2.3, -6, 3), (560, 1100, 2.2, 3, 4))
    s += "".join(bulto(x, y, sc, ro, c, None, f"{p}b{k}") for k, (x, y, sc, ro, c) in enumerate(B)) + f'<rect x="-20" y="1690" width="1120" height="250" fill="#0c0805"/><rect x="-20" y="1700" width="1120" height="90" fill="{WOOD2}"/><rect x="-20" y="1810" width="1120" height="120" fill="{WOOD}"/><rect x="-20" y="1770" width="1120" height="20" fill="#000" opacity=".3"/><rect x="70" y="1560" width="70" height="380" fill="{WOOD}"/><rect x="930" y="1560" width="70" height="380" fill="{WOOD}"/>'
    s += scrim(p, 740, 1110, .5, "#0c0a06") + POLVO(p, 520, 900, 4, "#d8e0a8", "va", 60, 9, .3)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + FLK(f".{p}-gf", d, .34, .6, .14, 5) + FT(f".{p}-va", {"opacity": 0, "y": 40}, {"opacity": .45, "y": -90, "duration": 1.2, "stagger": .1, "ease": "sine.out"}, .1)
    for k in range(len(B)): js += FT(f"#{p}b{k}", {"scaleY": 1, "y": 0, "transformOrigin": "50% 100%"}, {"scaleY": 1.09, "y": -5, "duration": .42, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, round(k * .09, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · y un olor que nadie quiere nombrar (el vaho, las flores que se marchitan, el perro que huye)
def s25():
    p = "s25"; d = DUR[p]
    s = CALLE_F(p, "noche", 25, 1560, [dict(x=-120, w=640, v=1, plan="P"), dict(x=520, w=700, v=0, plan="V", lit=(0,), closed=.8, wh=460, ww=260)], None, h=720)
    s += maceta(p, 740, 1408, 1.0) + maceta(p, 890, 1408, .9, ("#f2c14e", "#f3ead2", "#e85a4a"), "mu") + MV(f"{p}g", dog(f"{p}g", p, 0, 0, 1.0, 1, tint="night"))
    s += glowc(p, -40, 1500, 620, ENF, .5, 2, "gf") + COLA_VAPOR(p, [(-120, 1640), (180, 1540), (430, 1640), (700, 1480), (1000, 1380), (1180, 1420)], 74, "#b9cf5a", "vp", .5) + COLA_VAPOR(p, [(-120, 1420), (160, 1330), (420, 1420), (720, 1260), (1160, 1200)], 54, "#a8bf50", "vq", .36)
    html, css, jn = ETI(p, "Y UN OLOR…", 292, 150, "#dfe88a", .28, d - .5)
    js = CAM(p, 1.0, 1.08, 0, -14, 0, 0) + CALLEJS(p, d) + jn + FLK(f".{p}-gf", d, .3, .55, .14, 5) + FT(f".{p}-vp", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": 1.5, "ease": "power1.out"}, .1) + FT(f".{p}-vq", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": 1.6, "ease": "power1.out"}, .3)
    js += PLACE(f"{p}g", 330, 1760, 1.35) + TO(f"#{p}g-mv", {"x": 1240, "duration": 1.0, "ease": "power2.in"}, 1.05) + "".join(FT(f"#{p}g-{l}", {"rotation": a, "svgOrigin": "0 0"}, {"rotation": -a, "duration": .15, "ease": "sine.inOut", "yoyo": True, "repeat": 8}, 1.05) for l, a in (("lf", -30), ("lb", 30))) + FT(f"#{p}g-head", {"rotation": -6, "svgOrigin": "0 0"}, {"rotation": 10, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    for c in ("mt", "mu"): js += "".join(FT(f".{p}-{c}{k}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": (-62, 48, 74)[k], "duration": .9, "ease": "power2.in"}, .95 + k * .1 + (.15 if c == "mu" else 0)) for k in range(3)) + FT(f".{p}-{c}g", {"opacity": 0}, {"opacity": 1, "duration": .8}, 1.0)
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 26–37 · cómo se le teme, y la minihistoria de La Candelaria (hasta que se asoma)
# ---------------------------------------------------------------- 26 · si pasa de largo, respira (la luz enferma barre el cuarto y sigue)
def s26():
    p = "s26"; d = DUR[p]
    s = ALCOBA(p, wx=740, wy=1590, ww=380, wh=520, cross=False)
    s += "".join(f'<path class="{p}-bx{k}" d="M{x} 1744 L{x + 34} 1744 L{x + 60} 1920 L{x - 30} 1920Z" fill="{ENF2}" opacity="0" filter="url(#{p}-soft)"/>' for k, x in enumerate((620, 700, 780, 860)))
    s += MV(f"{p}e", person(f"{p}e", p, 0, 0, 1.0, "woman", "front", "scared", hat=False, skin="#b9825a", hair="#1a1410", shirt="#e8dcc6", skirt="#4a5a6a", hairstyle="braid", tint="night")) + SOPLO(p, 330, 1420, "#dfe8f4", "so", 3, 1, .6)
    ts = T(p, 9, 4, -.05)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + PLACE(f"{p}e", 290, 1800, 1.75) + FT(f".{p}-sl", {"opacity": .3}, {"opacity": .95, "duration": .55, "ease": "sine.in"}, 0) + TO(f".{p}-sl", {"opacity": .06, "duration": .8, "ease": "sine.out"}, .75) + FT(f".{p}-ry", {"opacity": .1, "x": -160}, {"opacity": .55, "x": 0, "duration": .55, "ease": "none"}, 0) + TO(f".{p}-ry", {"opacity": .02, "x": 200, "duration": .8, "ease": "none"}, .58) + FT(f".{p}-wg", {"opacity": .3}, {"opacity": .1, "duration": .9}, .7)
    for k in range(4): js += FT(f".{p}-bx{k}", {"opacity": 0, "x": -120}, {"opacity": .5, "x": 60, "duration": .5, "ease": "none", "yoyo": True, "repeat": 1}, round(.05 + k * .12, 3))
    js += FT(f"#{p}e-body", {"y": 0}, {"y": -9, "duration": .4, "ease": "sine.out"}, round(ts - .4, 3)) + TO(f"#{p}e-body", {"y": 7, "duration": .6, "ease": "sine.inOut"}, ts) + SOPLOJS(p, ts) + BLINK(f"{p}e", [.4, ts + .1])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 27 · si se detiene frente a una casa…
def s27():
    p = "s27"; d = DUR[p]; ts = 1.25
    s = CALLE_F(p, "noche", 27, 1480, [dict(x=-220, w=560, v=2, plan="VV"), dict(x=340, w=460, v=0, plan="P"), dict(x=800, w=560, v=1, plan="VV")], None)
    s += MV(f"{p}c", carreton(f"{p}c", p)) + POLVO(p, 420, 1770, 4)
    html, css, jn = ETI(p, "SI SE DETIENE…", 292, 134, ENF, T(p, 9, 5, .1), d - .5)
    js = CAM(p, 1.0, 1.12, 0, -10, 0, -10) + CALLEJS(p, d) + jn + ROLL(f"{p}c", -300, 330, 0, ts, 1780, 1.05, "power2.out") + BUMP(f"{p}c", ts, 5, .3) + STRAPS(f"{p}c", d, 14, .5) + GWFLK(p, d, .24, .46) + POLVOJS(p, ts - .2) + SHAKE(p, ts, 7, 4, .05)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · alguien ahí adentro no verá el amanecer (la vela se apaga sola)
def s28():
    p = "s28"; d = DUR[p]; to = T(p, 9, 18, .05)
    s = ALCOBA(p, wx=560, wy=1420, ww=360, wh=340, cross=False, rayop=0) + cama(f"{p}b", p, 420, 1800, 1.2, "otro", "#4a5a52", "#cfc8b4") + f'<rect x="830" y="1640" width="170" height="24" rx="5" fill="#3a2617"/><path d="M850 1660 L840 1810 M980 1660 L990 1810" stroke="#2c1c11" stroke-width="18" stroke-linecap="round"/>' + candela(f"{p}v", p, 915, 1640, 1.4)
    s += f'<rect id="{p}-dk" width="1080" height="1920" fill="#02040a" opacity="0"/>'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + ALCJS(p, d, .55, .95) + CFLICK(f"{p}v", to - .1) + FT(f"#{p}b-cov", {"scaleY": 1, "transformOrigin": "50% 100%"}, {"scaleY": 1.05, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    js += TO(f"#{p}v-fl", {"opacity": 0, "scaleY": .2, "duration": .16, "ease": "power2.in"}, to) + TO(f"#{p}v-lg", {"opacity": 0, "duration": .22}, to) + FT(f"#{p}v-sm", {"opacity": 0, "y": 0}, {"opacity": .7, "y": -26, "duration": .5, "ease": "power1.out"}, to + .08) + TO(f"#{p}-dk", {"opacity": .55, "duration": .45, "ease": "power2.out"}, to)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 29 · por eso los viejos apagaban la luz
def s29():
    p = "s29"; d = DUR[p]; to = T(p, 10, 4, .12)
    s = ALCOBA(p, wall=("#40321f", "#1e150c"), wx=820, wy=1330, ww=300, wh=300, cross=False, slits=False, lop=.12) + f'<rect x="540" y="1540" width="420" height="30" rx="6" fill="#4a321e"/><path d="M580 1566 L566 1820 M920 1566 L934 1820" stroke="#33210f" stroke-width="24" stroke-linecap="round"/>' + candela(f"{p}v", p, 640, 1540, 1.7)
    s += MV(f"{p}e", VIEJOC(f"{p}e", p, 0, 0, 1.0, "side", "calm")) + SOPLO(p, 470, 1352, "#e6ecf6", "so", 3, 1, .7) + f'<circle class="{p}-lz" cx="640" cy="1400" r="720" fill="url(#{p}-lamp)" opacity=".32"/><rect id="{p}-dk" width="1080" height="1920" fill="#02040c" opacity="0"/>'
    html, css, jn = ETI(p, "APAGABAN LA LUZ", 292, 118, "#ffe0a8", .1, d - .5)
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + jn + PLACE(f"{p}e", 340, 1820, 1.75) + CFLICK(f"{p}v", to) + FT(f"#{p}e-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 9, "duration": .3, "ease": "power2.out"}, to - .3) + SOPLOJS(p, to - .16, dur=.3, hold=.1)
    js += TO(f"#{p}v-fl", {"opacity": 0, "scaleX": 1.6, "duration": .14, "ease": "power2.in"}, to + .06) + TO(f"#{p}v-lg", {"opacity": 0, "duration": .2}, to + .06) + TO(f".{p}-lz", {"opacity": 0, "duration": .25}, to + .06) + FT(f"#{p}v-sm", {"opacity": 0, "y": 0}, {"opacity": .7, "y": -26, "duration": .5, "ease": "power1.out"}, to + .14) + TO(f"#{p}-dk", {"opacity": .6, "duration": .35, "ease": "power2.out"}, to + .06)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · se persignaban y rezaban
def s30():
    p = "s30"; d = DUR[p]
    s = ALCOBA(p, wx=540, wy=1330, ww=320, wh=300, cross=False, lop=.4, rayop=.2) + '<path d="M540 470 L540 760 M446 566 L634 566" stroke="#5a4430" stroke-width="26" stroke-linecap="round"/>'
    s += MV(f"{p}a", VIEJOC(f"{p}a", p, 0, 0, 1.0, "front", "scared", "night")) + MV(f"{p}b", VIEJA(f"{p}b", p, 0, 0, 1.0, "front", "scared", "night", bext=_ROSARIO)) + MV(f"{p}k", person(f"{p}k", p, 0, 0, 1.0, "kid", "front", "scared", hat=False, skin="#b9825a", hair="#1a1410", shirt="#d8cdb0", pants="#4a4a58", tint="night"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ALCJS(p, d, .2, .5) + PLACE(f"{p}a", 270, 1800, 1.65) + PLACE(f"{p}b", 800, 1800, 1.6) + PLACE(f"{p}k", 540, 1830, 1.35) + BLINK(f"{p}a", [.5, 1.5]) + BLINK(f"{p}b", [.9]) + BLINK(f"{p}k", [1.2])
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 158, "duration": .3, "ease": "power2.out"}, .05) + "".join(TO(f"#{p}a-aR", {"rotation": r, "duration": .24, "ease": "sine.inOut"}, round(.42 + q * .28, 3)) for q, r in enumerate((40, 96, 62, 34)))
    js += FT(f"#{p}b-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -34, "duration": .4, "ease": "power2.out"}, .1) + FT(f"#{p}b-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 34, "duration": .4, "ease": "power2.out"}, .1) + FT(f"#{p}b-head", {"rotation": 0, "y": 0, "svgOrigin": "0 40"}, {"rotation": 4, "y": 6, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .3)
    js += FT(f"#{p}k-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -30, "duration": .4, "ease": "power2.out"}, .2) + FT(f"#{p}k-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 30, "duration": .4, "ease": "power2.out"}, .2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · y nadie miraba (la calle entera se cierra)
def s31():
    p = "s31"; d = DUR[p]
    s = CALLE_F(p, "noche", 31, 1500, [dict(x=-60, w=600, v=0, plan="VV", lit=(0, 1), wh=400, ww=210), dict(x=540, w=640, v=2, plan="VV", lit=(0, 1), wh=400, ww=210)], None) + glowc(p, -60, 1700, 700, ENF, .5, 2, "gf") + NIEBLAS(p, 4, 31, 1600, 1860, .32, "#b8c890", (260, 420))
    html, css, jn = ETI(p, "NADIE MIRABA", 292, 140, "#f6f1de", .28, d - .5)
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + CALLEJS(p, d) + NIEBLASJS(p, d, amp=80) + jn + FLK(f".{p}-gf", d, .3, .55, .14, 5)
    for q, i in enumerate((f"{p}av0", f"{p}av1", f"{p}bv0", f"{p}bv1")): js += POSTIGOS(i, .05 + q * .13, .24, .16, 1.0, "power3.in") + TO(f"#{i}-in", {"opacity": 0, "duration": .1}, round(.24 + q * .13, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 32 · tarjeta MINIHISTORIA (ámbar)
def s32():
    p = "s32"; d = DUR[p]
    s = CALLE_F(p, "amber", 32, 1500, [dict(x=-60, w=600, v=0, plan="VP", lit=(0,), closed=.4), dict(x=540, w=640, v=1, plan="PV")], None) + DARK(.3, "#120a05") + glowc(p, 540, 1200, 620, "#ffb347", .34, 1, "gl")
    s += BADGE(p, 540, 560, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + CALLEJS(p, d) + FLK(f".{p}-gl", d, .24, .4, .14, 29)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .35, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .25, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · un hombre de La Candelaria, en Caracas (vuelve a su casa con un farol)
def s33():
    p = "s33"; d = DUR[p]
    s = CALLE_F(p, "amber", 33, 1500, [dict(x=-300, w=560, v=0, plan="VV", lit=(1,), closed=.5), dict(x=820, w=560, v=1, plan="VV", lit=(0,), closed=.5)], (170, 600, 56), h=560) + iglesia_cand(p, 540, 1506, .84)
    s += "".join(f'<g transform="translate({x},1512)"><path d="M0 0 L0 -250" stroke="#160d08" stroke-width="13"/><path d="M-22 -250 L22 -250 L16 -316 L-16 -316Z" fill="#ffd98a"/><path d="M-26 -316 L0 -346 L26 -316Z" fill="#160d08"/></g>' + glowc(p, x, 1230, 190, "#ffb347", .5, k, "fa") for k, x in ((3, 250), (4, 830)))
    s += MV(f"{p}e", CUR(f"{p}e", p, 0, 0, 1.0, "side", "calm", "amber", hold=f'<g transform="translate(46,-116) scale(.58)">{farolito(p, f"{p}f", 0, 0, 1.0, "#ffb347", 6, "fg", True, "#ffe0a0")}</g>'))
    html, css, jn = ETI(p, "LA CANDELARIA", 292, 136, "#ffd27a", .3, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + CALLEJS(p, d) + jn + MOVE(f"{p}e", 200, 420, 0, d, 1760, 1760, 1.45, 1.45) + LEGS(f"{p}e", d, .62, 18, 0, ("aL",)) + FLK(f".{p}-fa", d, .4, .6, .16, 5) + FLK(f".{p}-fg", d, .45, .65, .15, 7) + FT(f"#{p}f", {"rotation": -8, "svgOrigin": "0 0"}, {"rotation": 8, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 34 · sí miró (un ojo en la rendija)
def s34():
    p = "s34"; d = DUR[p]
    s = defs(p, "amber") + '<rect width="1080" height="1920" fill="#3a2616"/>' + "".join(f'<rect x="{x}" y="-20" width="186" height="1960" fill="{c}"/><path d="M{x + 40} 60 q22 {h} -6 1700 M{x + 120} 20 q-18 900 10 1840" stroke="#000" stroke-opacity=".2" stroke-width="5" fill="none"/>' for x, c, h in ((-20, "#5a3c24", 700), (172, "#4e3420", 900), (690, "#543822", 800), (882, "#5a3c24", 600)))
    s += '<rect x="360" y="-20" width="326" height="1960" fill="#120a06"/><rect x="336" y="-20" width="30" height="1960" fill="#24160c"/><rect x="684" y="-20" width="26" height="1960" fill="#24160c"/>' + f'<clipPath id="{p}-cp"><rect x="366" y="-20" width="320" height="1960"/></clipPath><g clip-path="url(#{p}-cp)"><path d="M250 900 C330 720 720 720 820 900 L820 1960 L250 1960Z" fill="#c99470"/><path d="M250 1040 C340 1000 720 1000 820 1040 L820 900 L250 900Z" fill="#000" opacity=".1"/><path d="M640 860 Q600 1400 650 1960 L820 1960 L820 860Z" fill="#000" opacity=".1"/><path d="M250 900 C330 640 720 640 820 900 C720 790 340 790 250 900Z" fill="#2a1c14"/>'
    s += f'<g id="{p}-br"><path d="M388 1180 Q520 1100 670 1170" stroke="#2a1c14" stroke-width="36" fill="none" stroke-linecap="round"/></g><ellipse cx="530" cy="1350" rx="150" ry="112" fill="#a06a4a" opacity=".6"/><g id="{p}-ey"><path d="M392 1350 Q530 1220 668 1350 Q530 1466 392 1350Z" fill="#fbf4e2"/><g id="{p}-pu"><circle cx="530" cy="1346" r="56" fill="#5a3a1c"/><circle cx="530" cy="1346" r="30" fill="#140c06"/><circle cx="512" cy="1326" r="12" fill="{ENF2}"/><circle cx="546" cy="1362" r="6" fill="{ENF2}" opacity=".8"/></g><path d="M392 1350 Q530 1220 668 1350" stroke="#2a1a10" stroke-width="15" fill="none" stroke-linecap="round"/><path d="M392 1350 Q530 1466 668 1350" stroke="#7a4a30" stroke-width="7" fill="none"/></g></g>'
    s += glowc(p, 540, 1420, 620, ENF, .45, 2, "gf") + "".join(f'<rect x="-20" y="{y}" width="{w}" height="90" fill="#33200f"/><rect x="{700}" y="{y}" width="400" height="90" fill="#33200f"/>' for y, w in ((560, 372), (1650, 372)))
    html, css, jn = ETI(p, "SÍ MIRÓ", 292, 186, ENF, T(p, 11, 9, .02), d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + jn + FLK(f".{p}-gf", d, .26, .5, .14, 5) + FT(f"#{p}-ey", {"scaleY": .12, "svgOrigin": "530 1350"}, {"scaleY": 1, "duration": .26, "ease": "back.out(1.8)"}, .12) + FT(f"#{p}-pu", {"x": -34}, {"x": 30, "duration": .3, "ease": "power2.inOut"}, .6) + FT(f"#{p}-br", {"y": 24}, {"y": -8, "duration": .3, "ease": "power2.out"}, .12)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · oyó que la carreta paraba (se despierta: la luz enferma en las rendijas)
def s35():
    p = "s35"; d = DUR[p]
    s = ALCOBA(p, wall=AMURO, wx=780, wy=1480, ww=360, wh=430, cross=False, k=70) + cama_vacia(f"{p}b", p, 300, 1840, 1.15, who="otro", cover="#7a4a3a")
    ws, wj = WAVES(p, 640, 1270, .1, 4, -1, "wv", ENF, 7, .3, 1.3, 6, .8, 60, 60)
    s += ws + MV(f"{p}e", CUR(f"{p}e", p, 0, 0, 1.0, "side", "scared", "amber"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ALCJS(p, d, .5, .95) + wj + PLACE(f"{p}e", 330, 1840, 1.8) + PBREATH(f"{p}e", d, 6, .7) + FT(f"#{p}e-head", {"rotation": 12, "y": 10, "svgOrigin": "0 40"}, {"rotation": -5, "y": 0, "duration": .3, "ease": "back.out(2)"}, .2) + BLINK(f"{p}e", [.75])
    js += FT(f"#{p}e-aR", {"rotation": -10, "svgOrigin": "0 0"}, {"rotation": -132, "duration": .4, "ease": "power2.out"}, .45)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · y se asomó (abre los postigos de par en par)
def s36():
    p = "s36"; d = DUR[p]
    s = ALCOBA(p, wall=AMURO, wx=540, wy=1600, ww=560, wh=640, cross=False, lop=.95, rayop=.6) + MV(f"{p}e", CUR(f"{p}e", p, 0, 0, 1.0, "back", "calm", "sil", shadow=False)) + f'<rect id="{p}-fl" width="1080" height="1920" fill="{ENF}" opacity="0"/>'
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + ALCJS(p, d, .75, 1.0) + PSOPEN(p, .12, .4, 1.0, .12, "power2.out") + PLACE(f"{p}e", 540, 1890, 1.85) + PBREATH(f"{p}e", d, 5, .8) + FT(f"#{p}-fl", {"opacity": 0}, {"opacity": .26, "duration": .16, "ease": "power2.out"}, .16) + TO(f"#{p}-fl", {"opacity": .07, "duration": .5}, .34)
    js += FT(f"#{p}e-aL", {"rotation": 172, "svgOrigin": "0 0"}, {"rotation": 122, "duration": .4, "ease": "power2.out"}, .12) + FT(f"#{p}e-aR", {"rotation": -172, "svgOrigin": "0 0"}, {"rotation": -122, "duration": .4, "ease": "power2.out"}, .12)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · para ver a quién le tocaba (su cara en la reja, desde la calle)
def s37():
    p = "s37"; d = DUR[p]
    s, jv = VENTANA_FUERA(p, f"{p}e", "surprised")
    s += scrim(p, 740, 1130, .4, "#1a0e06")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + jv + BLINK(f"{p}e", [.7]) + PBREATH(f"{p}e", d, 4, .8) + FT(f"#{p}e-head", {"rotation": -6, "x": -10, "svgOrigin": "0 40"}, {"rotation": 6, "x": 12, "duration": .6, "ease": "power2.inOut"}, .45)
    return wrap(p, s, js)
# =========================================================== ESCENAS 38–49 · el vecino, la cara entre los bultos, el amanecer y el cierre
def MARCO(op=1.0):
    """el marco y los barrotes de su ventana en primer plano (miramos por sus ojos)"""
    return (f'<g opacity="{op}"><path fill-rule="evenodd" d="M-20 -20 L1100 -20 L1100 1940 L-20 1940Z M70 110 L70 1800 L1010 1800 L1010 110Z" fill="#1a100a"/><path d="M70 110 L1010 110 L1010 1800 L70 1800Z" fill="none" stroke="#4a3020" stroke-width="12"/>'
            + "".join(f'<rect x="{x}" y="100" width="17" height="1710" fill="#0e0805"/><rect x="{x + 3}" y="100" width="4" height="1710" fill="#7a5a3a" opacity=".45"/>' for x in (218, 376, 690, 848)) + '<rect x="60" y="640" width="960" height="20" fill="#0e0805"/><rect x="60" y="1560" width="960" height="20" fill="#0e0805"/></g>')

# ---------------------------------------------------------------- 38 · estaba frente a la casa del… (por la reja: el Carretón en la acera de enfrente)
def s38():
    p = "s38"; d = DUR[p]
    s = CALLE_F(p, "amber", 38, 1360, [dict(x=-60, w=620, v=0, plan="PV", lit=(0,), closed=.5), dict(x=560, w=620, v=2, plan="VP")], (850, 420, 50), h=560) + MV(f"{p}c", carreton(f"{p}c", p)) + NIEBLAS(p, 4, 38, 1480, 1700, .3, "#c8d08a", (240, 380)) + MARCO()
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + CALLEJS(p, d) + NIEBLASJS(p, d, amp=70) + PLACE(f"{p}c", 420, 1560, .95) + STRAPS(f"{p}c", d, 10, .7) + GWFLK(p, d, .28, .5) + FT(f"#{p}c-lm", {"rotation": -9, "svgOrigin": "0 0"}, {"rotation": 9, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · …vecino enfermo
def s39():
    p = "s39"; d = DUR[p]
    s = ALCOBA(p, wall=("#4a3626", "#22150d"), wx=700, wy=1400, ww=340, wh=340, cross=False, k=70) + cama(f"{p}b", p, 520, 1800, 1.5, "vecino", "#6a4a5a", "#d8ccb4") + f'<g transform="translate(264,1436) rotate(-10)"><rect x="-60" y="-24" width="120" height="44" rx="14" fill="#e6eef0"/><path d="M-46 -4 L46 -6" stroke="#000" stroke-opacity=".14" stroke-width="5"/></g>'
    s += "".join(f'<ellipse class="{p}-sw" cx="{x}" cy="{y}" rx="7" ry="10" fill="#cfe6f2" opacity=".9"/>' for x, y in ((330, 1470), (214, 1500), (340, 1512))) + candela(f"{p}v", p, 930, 1700, 1.3) + '<rect x="850" y="1700" width="170" height="24" rx="5" fill="#3a2617"/><path d="M870 1720 L860 1830 M1000 1720 L1010 1830" stroke="#2c1c11" stroke-width="18" stroke-linecap="round"/>'
    js = CAM(p, 1.0, 1.1, 0, 14, 0, -10) + ALCJS(p, d, .5, .95) + CFLICK(f"{p}v", d) + FT(f"#{p}b-cov", {"scaleY": 1, "transformOrigin": "50% 100%"}, {"scaleY": 1.06, "duration": .32, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + FT(f"#{p}b-head", {"rotation": -3, "svgOrigin": "-168 -180"}, {"rotation": 4, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + FT(f".{p}-sw", {"y": 0, "opacity": .9}, {"y": 26, "opacity": 0, "duration": .8, "stagger": .2, "ease": "power1.in"}, .2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 40 · el hombre respiró, tranquilo
def s40():
    p = "s40"; d = DUR[p]; ts = T(p, 13, 10, .05)
    s, jv = VENTANA_FUERA(p, f"{p}e", "calm")
    s += SOPLO(p, 590, 1318, "#fdf6e4", "so", 3, 1, .75) + scrim(p, 740, 1130, .4, "#1a0e06")
    html, css, jn = ETI(p, "NO ERA POR ÉL", 292, 136, "#ffd27a", T(p, 13, 11, -.2), d - .5)
    js = CAM(p, 1.04, 1.14, 0, 0, 0, -10) + jv + jn + FT(f"#{p}e-body", {"y": 0}, {"y": -8, "duration": .45, "ease": "sine.out"}, round(ts - .45, 3)) + TO(f"#{p}e-body", {"y": 9, "duration": .7, "ease": "sine.inOut"}, ts) + SOPLOJS(p, ts) + BLINK(f"{p}e", [.3, ts + .1, ts + .9]) + FT(f"#{p}e-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 5, "duration": .6, "ease": "sine.inOut"}, ts)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 41 · entonces, entre los cuerpos… (algo se mueve en la carga)
def s41():
    p = "s41"; d = DUR[p]
    s = CALLE_F(p, "amber", 41, 1240, [dict(x=-60, w=620, v=0, plan="VP"), dict(x=560, w=620, v=2, plan="PV")], None, h=600) + DARK(.34, "#0c0703") + MV(f"{p}c", carreton(f"{p}c", p, shafts=False)) + f'<g id="{p}-x">' + MV(f"{p}b", bulto(0, 0, 1.0, 0, 2)) + '</g>' + scrim(p, 740, 1090, .4, "#120a05")
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -10) + CALLEJS(p, d) + PLACE(f"{p}c", 500, 2060, 1.9) + GWFLK(p, d, .28, .5) + FT(f"#{p}c-lm", {"rotation": -7, "svgOrigin": "0 0"}, {"rotation": 7, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + PLACE(f"{p}b", 470, 1180, 1.95)
    t = T(p, 14, 1); js += FT(f"#{p}-x", {"rotation": 0, "svgOrigin": "700 1200"}, {"rotation": 3, "duration": .16, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, t) + TO(f"#{p}-x", {"rotation": 9, "duration": .7, "ease": "power2.inOut"}, t + .72)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · alguien levantó la cara
def _BULTOS(p, base=0): return "".join(bulto(x, y + base, sc, ro, c) for x, y, sc, ro, c in ((150, 1660, 2.2, -5, 5), (930, 1650, 2.2, 6, 4), (560, 1740, 2.4, 2, 1), (60, 1850, 2.3, 4, 3), (1000, 1860, 2.3, -4, 0)))
def s42():
    p = "s42"; d = DUR[p]
    s = defs(p, "amber") + sky(p, "amber") + stars(p, 42, 50, 700) + glowc(p, 540, 1300, 900, ENF, .62, 2, "gf") + '<rect x="-20" y="1440" width="1120" height="500" fill="#17100a"/>' + "".join(bulto(x, y, sc, ro, c) for x, y, sc, ro, c in ((200, 1440, 2.1, 5, 0), (900, 1430, 2.1, -6, 2)))
    s += f'<g id="{p}-up">' + cara_manta(f"{p}f", p, 540, 1350, 1.95) + '</g>' + _BULTOS(p) + scrim(p, 740, 1080, .4, "#0c0a04")
    to = T(p, 14, 7, .1)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + FLK(f".{p}-gf", d, .42, .7, .14, 5) + FT(f"#{p}-up", {"y": 430}, {"y": 0, "duration": 1.15, "ease": "power2.out"}, .05) + FT(f"#{p}f-hd", {"rotation": 14, "svgOrigin": "0 160"}, {"rotation": 0, "duration": 1.15, "ease": "power2.out"}, .05) + FT(f"#{p}f-lid", {"opacity": 1}, {"opacity": 0, "duration": .12, "ease": "none"}, to) + FT(f".{p}-ey", {"opacity": 0}, {"opacity": .55, "duration": .3}, to) + FT(f"#{p}f-pu", {"x": -7}, {"x": -7, "duration": .1}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · y lo miró a él (los ojos)
def s43():
    p = "s43"; d = DUR[p]
    s = defs(p, "amber") + '<rect width="1080" height="1920" fill="#14110a"/>' + glowc(p, 540, 1300, 1000, ENF, .4, 2, "gf") + cara_manta(f"{p}f", p, 540, 1420, 5.0) + scrim(p, 700, 1120, .62, "#0c0a04")
    t = T(p, 14, 10, -.1)
    html, css, jn = ETI(p, "A ÉL", 292, 220, ENF, T(p, 14, 11, .05), d - .45)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -30) + jn + FLK(f".{p}-gf", d, .26, .46, .12, 5) + FLK(f".{p}-ey", d, .4, .7, .12, 3) + FT(f"#{p}f-pu", {"x": -8, "y": 2}, {"x": 0, "y": 0, "duration": .22, "ease": "power4.inOut"}, t) + FT(f"#{p}f-lid", {"opacity": 0}, {"opacity": 0, "duration": .1}, 0) + FT(f"#{p}f-hd", {"rotation": -4, "svgOrigin": "0 100"}, {"rotation": 0, "duration": .3, "ease": "power3.out"}, t) + SHAKE(p, t + .16, 7, 5, .05)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 44 · al amanecer, el vecino despertó sin fiebre
def s44():
    p = "s44"; d = DUR[p]
    s = ALCOBA(p, wall=("#e0c49a", "#b8946a"), wx=740, wy=1330, ww=400, wh=520, cross=False, slits=False, light="#ffe9b0", floor="#8a6240", view=f'<rect x="500" y="780" width="480" height="560" fill="#ffd9a0"/><circle cx="800" cy="1010" r="70" fill="#fff6d8"/><path d="M500 1230 Q640 1170 760 1220 Q880 1180 980 1240 L980 1340 L500 1340Z" fill="#7a9a7a"/>', closed=1.0)
    s = s.replace('fill="#0f0b09"', 'fill="#6a4630"') + f'<path class="{p}-sol" d="M560 830 L930 830 L520 1920 L-160 1920Z" fill="#fff2c0" opacity=".28"/>' + cama_vacia(f"{p}b", p, 360, 1760, 1.35, who="otro", cover="#6a4a5a", sheet="#f2e8d2") + MV(f"{p}e", VEC(f"{p}e", p, 0, 0, 1.0, "front", "laugh")) + scrim(p, 740, 1130, .55, "#2a1a0e")
    html, css, jn = ETI(p, "SIN FIEBRE", 292, 160, "#fff6e0", T(p, 15, 5, -.05), d - .5)
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + jn + PSOPEN(p, 0, .5, .6, .12, "power2.out") + FLK(f".{p}-sol", d, .22, .34, .3, 4) + FLK(f".{p}-wg", d, .2, .3, .3, 5) + MOVE(f"{p}e", 560, 560, .2, 1.1, 1960, 1840, 1.7, 1.7, "back.out(1.2)")
    js += FT(f"#{p}e-aL", {"rotation": 10, "svgOrigin": "0 0"}, {"rotation": 150, "duration": .7, "ease": "power2.out"}, .7) + FT(f"#{p}e-aR", {"rotation": -10, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .7, "ease": "power2.out"}, .7) + TO(f"#{p}e-aL", {"rotation": 24, "duration": .5, "ease": "sine.inOut"}, 1.9) + TO(f"#{p}e-aR", {"rotation": -24, "duration": .5, "ease": "sine.inOut"}, 1.9)
    return wrap(p, s, js, html, css.replace("text-shadow:0 6px 30px rgba(0,0,0,.85)", "text-shadow:0 4px 14px rgba(40,22,8,.95), 0 6px 30px rgba(0,0,0,.85)"))

# ---------------------------------------------------------------- 45 · y en la casa de enfrente…
def s45():
    p = "s45"; d = DUR[p]
    s = CALLE_F(p, "alba", 45, 1470, [dict(x=-80, w=520, v=2, plan="P"), dict(x=440, w=640, v=1, plan="V", closed=.14, inner=cortina(p, 615, 860, 190, 400), wh=440, ww=300)], None, (190, 640, 66), h=640)
    s += scrim(p, 740, 1130, .5, "#241810") + MV(f"{p}e", VEC(f"{p}e", p, 0, 0, 1.0, "back", "calm"))
    js = CAM(p, 1.0, 1.14, 0, -36, 0, -10) + CALLEJS(p, d, fogs=False) + CORTJS(p, d) + MOVE(f"{p}e", 180, 250, 0, .8, 1880, 1880, 1.7, 1.7, "power1.out") + LEGS(f"{p}e", .8, .5, 10) + FT(f"#{p}e-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 6, "duration": .4, "ease": "sine.inOut"}, .7)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 46 · la ventana seguía abierta (y un pañuelo rojo en la reja)
def s46():
    p = "s46"; d = DUR[p]
    wall, zoc, frame, roof, tile, door, leaf, iron = CAS["alba"][1]
    s = defs(p, "dawn") + f'<rect width="1080" height="1920" fill="{wall}"/><rect y="1760" width="1080" height="180" fill="{zoc}"/><path d="M-30 150 L1110 150 L1110 -20 L-30 -20Z" fill="{roof}"/>' + "".join(f'<path d="M{x} -20 L{x} 150" stroke="{tile}" stroke-width="22" stroke-linecap="round" opacity=".8"/>' for x in range(6, 1090, 48)) + '<rect y="148" width="1080" height="34" fill="#000" opacity=".25"/>'
    inn = '<rect x="250" y="700" width="580" height="960" fill="#17100c"/><rect x="250" y="700" width="580" height="960" fill="#3a2a20" opacity=".5"/>' + f'<g transform="translate(610,1650) rotate(-78)"><path d="M-60 0 L-60 -250 M60 0 L60 -130 M-60 -130 L60 -130 M-60 -240 L-60 -130" stroke="#6a4a30" stroke-width="24" stroke-linecap="round"/><path d="M-60 -170 L-60 -230" stroke="#8a6440" stroke-width="34"/></g>' + candela(f"{p}v", p, 700, 1650, 1.5, lit=False) + cortina(p, 268, 690, 300, 760, "cu") + cortina(p, 812, 690, 190, 800, "cv", flip=-1)
    s += reja(f"{p}w", 540, 1660, 560, 960, 0, "#ffb347", inn, frame, iron, .1, 5, leaf)
    s += f'<g transform="translate(633,1290)"><g class="{p}-pn"><path d="M-16 -10 L16 -10 L118 74 Q70 92 52 150 Q20 96 -6 82Z" fill="#a8322a"/><path d="M-16 -10 L16 -10 L118 74 Q60 60 -6 82Z" fill="#000" opacity=".14"/><path d="M8 20 Q30 60 52 130" stroke="#000" stroke-opacity=".2" stroke-width="4" fill="none"/><ellipse cx="0" cy="-8" rx="24" ry="17" fill="#8a241e"/></g></g>' + f'<path class="{p}-sol" d="M-40 300 L420 -20 L1120 1100 L700 1920 L300 1920Z" fill="#fff2c0" opacity=".12"/>' + scrim(p, 650, 1220, .5, "#1c120a")
    html, css, jn = ETI(p, "ABIERTA", 292, 190, "#fff1d8", T(p, 15, 16, -.1), d - .5)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + jn + CORTJS(p, d, "cu", -4, 12, .9) + CORTJS(p, d, "cv", -3, 9, 1.05) + FT(f".{p}-pn", {"rotation": -16, "skewX": -5, "svgOrigin": "0 0"}, {"rotation": 12, "skewX": 9, "duration": .62, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + FLK(f".{p}-sol", d, .08, .16, .3, 4) + FT(f"#{p}v-sm", {"opacity": .5, "y": 0}, {"opacity": 0, "y": -50, "duration": 1.6, "ease": "power1.out"}, .1)
    return wrap(p, s, js, html, css.replace("text-shadow:0 6px 30px rgba(0,0,0,.85)", "text-shadow:0 4px 14px rgba(40,22,8,.95), 0 6px 30px rgba(0,0,0,.85)"))

# ---------------------------------------------------------------- 47 · y tú… si se detiene en tu calle
def s47():
    p = "s47"; d = DUR[p]
    s = CALLE_P(p, 47, (), "madrug") + MV(f"{p}c", carreton_f(f"{p}c", p)) + NIEBLAS(p, 6, 47, 1240, 1800, .34, "#c8d49a", (260, 440))
    html, css, jn = ETI(p, "¿Y TÚ?", 292, 210, "#f6f1de", .28, 1.5)
    js = CAM(p, 1.0, 1.05, 0, 0, 0, 0) + VIENE(f"{p}c", .34, 1.32, 0, 1.95, "power1.out") + BUMP(f"{p}c", 1.9, 7, .32, lamp=0) + FT(f"#{p}c-lm", {"rotation": -12, "svgOrigin": "0 0"}, {"rotation": 12, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + GWFLK(p, d, .3, .52) + NIEBLASJS(p, d) + FOG(p, 120) + jn + SHAKE(p, 1.95, 7, 4, .05)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 48 · ¿te asomas? (tu mano, tu postigo)
def s48():
    p = "s48"; d = DUR[p]
    s = ALCOBA(p, wx=540, wy=1660, ww=520, wh=600, cross=False, lop=1.0, rayop=.6) + f'<g id="{p}-mn">' + mano_arriba(610, 1880, 1.35, 1, "#7a5a44", "#4a3222").replace("#cfc8b8", "#3a3844") + '</g>'
    html, css, jn = ETI(p, "¿TE ASOMAS?", 292, 158, ENF, .1, d - .35)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + jn + ALCJS(p, d, .7, 1.0) + FT(f"#{p}-mn", {"y": 330}, {"y": 0, "duration": .6, "ease": "power2.out"}, 0) + PSOPEN(p, .65, .5, 1.0, .9, "power1.inOut")
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 49 · tarjeta final (la ventana que se cierra sola)
def s49():
    p = "s49"; d = DUR[p]
    s = ALCOBA(p, wx=540, wy=1700, ww=340, wh=330, cross=False, lop=.9, rayop=.5, wall=("#1a1c28", "#0a0c14"), closed=1.0) + BADGE(p, 540, 690, .36)
    html = (f'<div id="{p}-top"><span>¿TE ASOMARÍAS?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 60, ENF) + TITLE_CSS(f"#{p}-name", 1090, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FLK(f".{p}-sl", 2.6, .6, .95, .15, 5) + FLK(f".{p}-ry", 2.6, .25, .5, .15, 5) + PSOPEN(p, 2.1, .38, .14, 1.0, "power3.in") + TO(f".{p}-ry", {"opacity": .06, "duration": .5}, 2.64) + TO(f".{p}-sl", {"opacity": .5, "duration": .4}, 2.64) + TO(f".{p}-wg", {"opacity": .08, "duration": .5}, 2.5)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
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



