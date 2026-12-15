#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'El Dorado' (9:16, episodio 12: ~95 s, con minihistoria; se renderiza en 4K con tools/render.sh).  Uso: python3 tools/build.py [--audio] [--force]"""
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
SCENE_DEF = [("s01",0,0),("s02",0,W(0,6)),                                  # gancho: «El Dorado no era una ciudad. Era un hombre.»
             ("s03",1,0),("s04",1,W(1,7)),("s05",1,W(1,10)),                # montañas · los muiscas · la laguna sagrada Guatavita
             ("s06",2,0),("s07",2,W(2,7)),("s08",2,W(2,12)),                # nuevo cacique · el pueblo entero · orilla antes del amanecer
             ("s09",3,0),("s10",3,W(3,7)),("s11",3,W(3,12)),                # resina · polvo de oro · brillaba de pies a cabeza
             ("s12",4,0),("s13",4,W(4,9)),("s14",4,W(4,13)),                # sube a la balsa · remaba · centro de la laguna (cenital)
             ("s15",5,0),("s16",5,W(5,6)),("s17",5,W(5,11)),                # orilla ardía en fogatas · arrojaba ofrendas · se sumergía
             ("s18",6,0),("s19",6,W(6,3)),                                  # no era riqueza · ofrenda a los dioses del agua
             ("s20",7,0),("s21",7,W(7,5)),("s22",7,W(7,9)),                 # los españoles · una palabra · DORADO
             ("s23",8,0),("s24",8,W(8,2)),("s25",8,W(8,5)),("s26",8,W(8,10)),  # expediciones · se perdieron · ciudad de oro · nunca encontraron
             ("s27",9,0),("s28",9,W(9,9)),("s29",9,W(9,13)),                # tajo · vaciar la laguna · derrumbe
             ("s30",10,0),("s31",10,W(10,6)),                               # en el fondo · aún duerme el oro
             ("s32",11,0),("s33",11,W(11,4)),("s34",11,W(11,7)),("s35",11,W(11,12)),   # MINIHISTORIA · campesinos · vieron salir · hombre cubierto de oro
             ("s36",12,0),("s37",12,W(12,4)),("s38",12,W(12,11)),           # caminó entre ellos · polvo en sus manos · volvió al agua
             ("s39",13,0),("s40",13,W(13,7)),("s41",13,W(13,9)),("s42",13,W(13,19)),("s43",13,W(13,25)),   # se miró las manos · brillando · lavó · a lo lejos · tambores
             ("s44",14,0),                                                  # ¿qué le ofrecerías a la laguna?
             ("s45",15,0)]                                                  # cierre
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


# =========================================================== AYUDANTES · EP. 12 (El Dorado)
def man(i, p, x, y, s=1.0, face="front", state="calm", tint="night", hat=True, shirt="#d8d2c0", pants="#3b3029", **kw):
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, shirt=shirt, pants=pants, tint=tint, **kw)

def TALK(i, d, t0=0.0, per=.28):
    return FT(f"#{i}-head", {"y": 0}, {"y": -5, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / per))}, round(t0, 3))

def SWING(sel, a, b, per, d, t0=0.0, origin="0 0", ease="sine.inOut"):
    return FT(sel, {"rotation": a, "svgOrigin": origin}, {"rotation": b, "duration": per, "ease": ease, "yoyo": True, "repeat": max(1, int((d - t0) / per)), "immediateRender": False}, round(t0, 3))

def NOMBRE(p, txt, top=300, size=100, col="#ffcf6e", t=0.1, out=None):
    """etiqueta de una línea que entra a t y sale a `out`. -> (html, css, js)"""
    return (f'<div id="{p}-lab">{txt}</div>', TITLE_CSS(f"#{p}-lab", top, size, col), TIN(f"#{p}-lab", t, out))

def LABELS(p, specs, top=300, size=100, col="#ffcf6e"):
    """varias etiquetas de una línea en la misma escena, una tras otra. specs = [(texto, t_in, t_out)] -> (html, css, js). ids {p}-lb0, {p}-lb1…"""
    html, css, js = "", "", ""
    for k, (txt, t0, t1) in enumerate(specs):
        html += f'<div id="{p}-lb{k}">{txt}</div>'; css += TITLE_CSS(f"#{p}-lb{k}", top, size, col) + " "; js += TIN(f"#{p}-lb{k}", t0, t1)
    return html, css, js

def CLIPR(i, y0, y1, x0=-300, x1=1400): return f'<clipPath id="{i}"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/></clipPath>'

def CAMP(i, p, x, y, s=1.0, face="front", state="calm", tint="night", flip=1, ruana=("#7a4a2a", "#e0c070"), hat=True, **kw):
    """campesino de la sabana de Bogotá / Cundinamarca: sombrero y ruana de lana"""
    return person(i, p, x, y, s, kind="man", face=face, state=state, hat=hat, skin="#b9825a", shirt="#d8d0bc", pants="#4a3a2c", poncho=ruana, flip=flip, tint=tint, **kw)

# ---------------- JS del episodio
def FLAMES(i, d, per=.2, ph=0.0):
    """parpadeo de las tres lenguas de llamas_svg(): ids {i}-f1/f2/f3 (bases en x=0, -34, 36)"""
    js = ""
    for k, (idn, ox, pr) in enumerate((("f1", 0, per), ("f2", -34, per * 1.3), ("f3", 36, per * .85))):
        js += FT(f"#{i}-{idn}", {"scaleY": .86, "scaleX": 1.06, "svgOrigin": f"{ox} 0"}, {"scaleY": 1.14, "scaleX": .9, "duration": pr, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / pr)), "immediateRender": True}, round(ph + k * .05, 3))
    return js

def FGLOW(p, d, lo=.45, hi=.8, per=.14, seed=2):
    """resplandor de las fogatas/antorchas (.{p}-fg) con parpadeo irregular"""
    return FLK(f".{p}-fg", d, lo, hi, per, seed)

def CROWD(p, cls, d, deg=1.5, per=.9):
    """balanceo de una multitud de multitud() (origen en la base de cada silueta)"""
    return FT(f".{p}-{cls}", {"rotation": -deg, "transformOrigin": "50% 100%"}, {"rotation": deg, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "stagger": .09}, 0)

def TORCHES(p, d, per=.16):
    """llamas e iluminación de las antorchas de multitud()"""
    return (FT(f".{p}-tf", {"scaleY": .85, "transformOrigin": "50% 100%"}, {"scaleY": 1.15, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "stagger": .05}, 0)
            + FLK(f".{p}-tg", d, .5, .85, .13, 4))

def SHINE(i, d, per=.34, t0=0.0, stag=.21):
    """destellos del cacique dorado (.{i}-sh path, solo opacidad)"""
    return FT(f".{i}-sh path", {"opacity": 0}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * 2))), "stagger": stag}, round(t0, 3))

def GLINT(p, cls, d, per=.34, stag=.25, t0=0.0):
    """destellos de 4 puntas (estrellitas) con la clase .{p}-{cls}: solo opacidad"""
    return FT(f".{p}-{cls}", {"opacity": 0}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * 2))), "stagger": stag}, round(t0, 3))

def TWINKLE(p, cls, d, lo=.72, per=.5, stag=.13):
    """las piezas de oro de pila_oro() pulsan de brillo"""
    return FT(f".{p}-{cls}", {"opacity": lo}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "stagger": stag}, 0)

def POLVO(p, cls, t0, dur=1.6, dx=(-40, 140), dy=(-30, 120), stagger=.05):
    """el polvo de oro (polvo_oro) sale disparado y cae: x/y relativos, sale y se desvanece"""
    return (FT(f".{p}-{cls}", {"x": 0, "y": 0, "opacity": 0}, {"x": dx[1], "y": dy[1], "opacity": 1, "duration": dur, "stagger": stagger, "ease": "power2.out", "immediateRender": False}, round(t0, 3))
            + FT(f".{p}-{cls}", {"opacity": 1}, {"opacity": 0, "duration": dur * .45, "stagger": stagger, "ease": "power1.in", "immediateRender": False}, round(t0 + dur * .55, 3)))

# ---------------- fondos
LAGO_PAL = {
    "dawn":  dict(far="#8a92b0", mid="#55658a", near="#1f2c3a", w1="#2a3652", w2="#c98a6c", mist="#ffd9b8", hl="#f6c9a0", wave="#ffe2c0", sk="dawn"),
    "night": dict(far="#1a2650", mid="#101a3c", near="#070d1e", w1="#050c1e", w2="#12274a", mist="#9fb4d8", hl="#3a4e9a", wave="#9fb7d9", sk="night"),
    "amber": dict(far="#8a5a34", mid="#52301c", near="#1e1008", w1="#2a1a10", w2="#9a6a38", mist="#e8c090", hl="#d09a5a", wave="#ffd9a0", sk="amber"),
    "gold":  dict(far="#c28a52", mid="#7a4e2c", near="#241408", w1="#5a3a22", w2="#ffd27a", mist="#ffe2a8", hl="#ffd27a", wave="#fff0c0", sk="dawn"),
}

def BG_LAGO(p, pal="dawn", horizon=1000, sun_xy=None, moon_xy=None, seed=3, stars_n=70, frail=True, mist=True, notch=None, mx=None, flank=True, wisp=True):
    """la laguna de Guatavita vista desde su orilla: cielo, cordilleras lejanas (.far), borde del cráter con dos filas de lomas, lago con reflejo (.refl/.waves),
    orillas oscuras a los lados, barro en primer plano, frailejones y neblina (.fogb). notch = x del tajo del borde (None = sin tajo)."""
    c = LAGO_PAL[pal]; sk = c["sk"]
    s = defs(p, sk) + sky(p)
    if pal in ("night", "dawn") and stars_n: s += stars(p, seed, stars_n if pal == "night" else 24, horizon - 260)
    if moon_xy: s += moon(p, *moon_xy)
    if sun_xy: s += sun(p, *sun_xy)
    if wisp: s += wisps(p, seed + 9, [300, 470, 650], c["mist"], .16)
    s += f'<g class="{p}-far">' + mountains(p, horizon - 80, [(c["far"], 250, c["hl"]), (c["mid"], 190, c["hl"])]) + '</g>'
    def rim(pts, fill, hl, base):
        d = f"M{pts[0][0]} {pts[0][1]}"
        for k in range(1, len(pts)):
            x0, y0 = pts[k - 1]; x1, y1 = pts[k]; d += f" Q{(x0 + x1) / 2:.0f} {min(y0, y1) - 26} {x1} {y1}"
        o = f'<path d="{d} L{pts[-1][0]} {base} L{pts[0][0]} {base}Z" fill="{fill}"/><path d="{d}" fill="none" stroke="{hl}" stroke-width="4" opacity=".5"/>'
        return o
    hz = horizon
    pts1 = [(-60, hz - 150), (140, hz - 250), (330, hz - 170), (520, hz - 215), (720, hz - 150), (900, hz - 245), (1140, hz - 160)]
    if notch is not None:      # el tajo: una V profunda en el borde
        pts1 = [pt for pt in pts1 if abs(pt[0] - notch) > 110] + [(notch - 70, hz - 175), (notch, hz - 60), (notch + 70, hz - 175)]; pts1.sort()
    s += f'<g class="{p}-mid">' + rim(pts1, c["mid"], c["hl"], hz + 40) + '</g>'
    s += rim([(-60, hz - 60), (170, hz - 120), (420, hz - 60), (700, hz - 105), (960, hz - 55), (1140, hz - 90)], c["near"], c["hl"], hz + 40)
    s += river(p, hz, c["w1"], c["w2"], mx if mx is not None else (sun_xy[0] if sun_xy else (moon_xy[0] if moon_xy else None)), 230, "#fff3d4" if pal in ("dawn", "gold") else "#f6f1de", c["wave"])
    if mist: s += fog(p, [hz - 10, hz + 120], .22 if pal in ("dawn", "gold") else .16, c["mist"])
    if flank:
        s += (f'<path d="M-60 {hz - 70} Q150 {hz - 40} 240 {hz + 70} Q310 {hz + 190} 210 {hz + 360} Q140 {hz + 500} -60 {hz + 560}Z" fill="{c["near"]}"/>'
              f'<path d="M-60 {hz - 70} Q150 {hz - 40} 240 {hz + 70} Q310 {hz + 190} 210 {hz + 360} Q140 {hz + 500} -60 {hz + 560}" fill="none" stroke="{c["hl"]}" stroke-width="4" opacity=".45"/>'
              f'<path d="M1140 {hz - 50} Q930 {hz - 20} 850 {hz + 90} Q790 {hz + 210} 880 {hz + 380} Q950 {hz + 500} 1140 {hz + 540}Z" fill="{c["near"]}"/>'
              f'<path d="M1140 {hz - 50} Q930 {hz - 20} 850 {hz + 90} Q790 {hz + 210} 880 {hz + 380} Q950 {hz + 500} 1140 {hz + 540}" fill="none" stroke="{c["hl"]}" stroke-width="4" opacity=".45"/>')
    s += f'<path d="M-60 {hz + 600} Q260 {hz + 540} 540 {hz + 575} T1140 {hz + 560} L1140 1960 L-60 1960Z" fill="{c["near"]}"/>'
    if frail:
        fc, fr = c["near"], c["hl"]
        s += "".join(frailejon(x, hz + dy, sc, fc, fr, f"{p}-fr") for x, dy, sc in ((90, 470, 1.55), (180, 520, 1.1), (980, 430, 1.35), (900, 500, 1.0), (560, 595, .9)))
        s += "".join(frailejon(x, hz - 52 + k * 7, .5, c["mid"], fr) for k, x in enumerate((130, 260, 790, 940)))
    return s

def PARAMO_JS(p, d, amp=70):
    """movimiento de fondo de BG_LAGO: lejanías en parallax, cirros que derivan, neblina y reflejos"""
    return PAR(p, "far", -amp * .3, amp * .3, d) + PAR(p, "mid", -amp * .6, amp * .6, d) + FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + FOG(p, 120) + SHIM(p)

def BG_CENIT(p, cx=540, cy=1000, r=340, pal="night", seed=3, fires=14, crowd=22, ring=None):
    """la laguna vista desde arriba: terreno, muros del cráter en anillos, disco de agua (.{p}-lake), orilla con fogatas (.{p}-fg) y gente (puntos).
    Clases: -wr (anillos de agua, usa RINGS_SVG), -fg (fogatas)."""
    pc = {"night": ("#0b1612", "#12261c", "#1b3a28", "#082a30", "#0f5a64", "#9ab4a0"), "dawn": ("#2a3a2c", "#3b5238", "#5a7a48", "#3a6a76", "#e8b890", "#d8c8a0"),
          "amber": ("#1a100a", "#2c1a10", "#4a2c18", "#3a2414", "#a8703a", "#c8a070")}[pal]
    rr = R(seed); s = defs(p, "night" if pal != "amber" else "amber") + f'<rect width="1080" height="1920" fill="{pc[0]}"/>'
    for k in range(70):
        a = rr.uniform(0, 6.283); d_ = rr.uniform(r * 1.2, r * 3.2); x = cx + math.cos(a) * d_; y = cy + math.sin(a) * d_
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rr.randint(30, 90)}" ry="{rr.randint(14, 36)}" fill="{pc[1]}" opacity=".45"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r * 1.85}" fill="{pc[1]}"/><circle cx="{cx}" cy="{cy}" r="{r * 1.5}" fill="{pc[2]}"/>'
    for k in range(48):      # estrías del muro del cráter
        a = k * 6.283 / 48 + rr.uniform(-.04, .04); r0 = r * 1.08; r1 = r * rr.uniform(1.4, 1.62)
        s += f'<path d="M{cx + math.cos(a) * r0:.0f} {cy + math.sin(a) * r0:.0f} L{cx + math.cos(a) * r1:.0f} {cy + math.sin(a) * r1:.0f}" stroke="#000" stroke-opacity=".16" stroke-width="{rr.randint(5, 12)}" stroke-linecap="round"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r * 1.12}" fill="#2a2418"/>'
    s += (f'<defs><radialGradient id="{p}-lk" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{pc[4]}"/><stop offset=".55" stop-color="{pc[3]}"/><stop offset="1" stop-color="#021014"/></radialGradient></defs>'
          f'<circle class="{p}-lake" cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}-lk)"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{pc[5]}" stroke-width="5" opacity=".35"/>')
    for k in range(7):
        a = rr.uniform(0, 6.283); d_ = rr.uniform(r * .2, r * .85); s += f'<path d="M{cx + math.cos(a) * d_ - 60:.0f} {cy + math.sin(a) * d_:.0f} q30 -10 60 0 t60 0" stroke="#fff" stroke-opacity=".16" stroke-width="3" fill="none" class="{p}-wv"/>'
    if crowd:
        for k in range(crowd):
            a = k * 6.283 / crowd + rr.uniform(-.1, .1); d_ = r * rr.uniform(1.08, 1.2)
            s += f'<circle cx="{cx + math.cos(a) * d_:.0f}" cy="{cy + math.sin(a) * d_:.0f}" r="{rr.uniform(5, 8):.1f}" fill="#05080c"/><path d="M{cx + math.cos(a) * d_:.0f} {cy + math.sin(a) * d_ - 5:.0f} l1 -9 l3 9z" fill="#c8a040"/>'
    for k in range(fires):
        a = k * 6.283 / fires + .2; d_ = r * 1.07
        s += f'<circle class="{p}-fg" cx="{cx + math.cos(a) * d_:.0f}" cy="{cy + math.sin(a) * d_:.0f}" r="{rr.randint(36, 52)}" fill="url(#{p}-fire)" opacity=".8"/><circle cx="{cx + math.cos(a) * d_:.0f}" cy="{cy + math.sin(a) * d_:.0f}" r="7" fill="#ffe08a"/>'
    return s


def ROW(p, cls, svg): return f'<g class="{p}-{cls}">{svg}</g>'

def BG_ANDES(p, pal="dawn", seed=3, sun_xy=(540, 760, 70), bases=(1000, 1130, 1280, 1450, 1640), flock=True):
    """cordillera andina en capas con neblina entre ellas (clases .mt0…mt4 para parallax, .fogb, .wisp) y una bandada de aves"""
    c = LAGO_PAL[pal]; sk = c["sk"]
    cols = {"dawn": ("#9aa0be", "#7a86a8", "#55658a", "#33445e", "#1c2836"), "night": ("#223062", "#1a2650", "#131d40", "#0d1530", "#070c1c"),
            "amber": ("#a8703c", "#80502c", "#5a3820", "#3a2414", "#1e1008"), "gold": ("#d8a064", "#b27a48", "#7c5230", "#4a301a", "#241408")}[pal]
    s = defs(p, sk) + sky(p) + (stars(p, seed, 60, 700) if pal == "night" else "")
    if sun_xy: s += sun(p, *sun_xy)
    s += wisps(p, seed + 9, [320, 470, 620, 760], c["mist"], .2)
    for k, (b, col) in enumerate(zip(bases, cols)):
        s += mountains(p, b, [(col, 280 - k * 24, c["hl"])]).replace(f'class="{p}-mt0"', f'class="{p}-mt{k}"')
        s += fog(p, [b - 30], .2 if k < 4 else .1, c["mist"], "fogb", seed + k)
    if flock: s += birds(p, 9, seed + 30, 560, 1.1, "#2a3550" if pal != "night" else "#9fb4d8", "flock", 70)
    return s

def ANDES_JS(p, d, amp=60):
    js = FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + FOG(p, 120)
    for k in range(5): js += PAR(p, f"mt{k}", -amp * (.2 + k * .25) * .5, amp * (.2 + k * .25) * .5, d)
    return js

def scrim(p, y0=740, y1=1120, op=.34, col="#0c1024"):
    """Velo oscuro suave tras la franja de subtítulos (y≈830-1030) para fondos claros (contraste de las palabras aún no dichas)."""
    return (f'<defs><linearGradient id="{p}-scr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset=".5" stop-color="{col}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient></defs><rect x="0" y="{y0}" width="1080" height="{y1 - y0}" fill="url(#{p}-scr)"/>')

# =========================================================== ESCENAS 1-11 · gancho, Guatavita, la ceremonia (cacique, pueblo, resina, polvo de oro)
def LG(p, pal="dawn", hz=1010, seed=3, **kw):
    return BG_LAGO(p, pal, hz, seed=seed, **kw)

# ---------------------------------------------------------------- 1 · «El Dorado no era una ciudad»: el espejismo de oro sobre la laguna
def s01():
    p = "s01"; d = DUR[p]
    s = LG(p, "dawn", 1010, 1, sun_xy=(540, 930, 60), stars_n=0) + glowc(p, 540, 770, 380, "#ffd27a", .55, 1, "gl") + ciudad_oro(p, 540, 915, .66, "cd")
    s += estrellitas(p, [(330, 720, 1.2), (780, 690, 1.0), (560, 650, 1.1), (430, 840, .9), (700, 830, .9)], "gt")
    html, css = TITLE2(p, "EL DORADO", "NO ERA UNA CIUDAD", 292, 94, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + PARAMO_JS(p, d) + TIN(f"#{p}-t", .25, d - .4)
    js += FT(f".{p}-cd", {"opacity": 0}, {"opacity": 1, "duration": .7, "ease": "power2.out"}, .15) + TO(f".{p}-cd", {"opacity": 0, "duration": .55, "ease": "power1.in"}, T(p, 0, 5, -.05))
    js += FT(f".{p}-gl", {"opacity": .25}, {"opacity": .7, "duration": 1.0, "yoyo": True, "repeat": 2, "ease": "sine.inOut"}, 0) + TO(f".{p}-gl", {"opacity": 0, "duration": .6}, T(p, 0, 5, -.05))
    js += GLINT(p, "gt", T(p, 0, 5, 0), .3, .2, .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · «Era un hombre»: el cacique dorado ante la laguna
def s02():
    p = "s02"; d = DUR[p]
    s = LG(p, "dawn", 1010, 2, sun_xy=(540, 900, 64), stars_n=0) + glowc(p, 540, 1330, 470, "#ffd27a", .6, 1, "gl")
    s += MV("cq", cacique("cq", p, 0, 0, 1.0, 1, None, "front", "calm"))
    s += estrellitas(p, [(380, 1130, 1.1), (700, 1210, 1.0), (450, 1500, .9), (650, 1020, .8), (420, 1010, .7), (730, 1450, .8)], "gt")
    html, css = TITLE2(p, "ERA", "UN HOMBRE", 292, 132, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -12) + PARAMO_JS(p, d) + TIN(f"#{p}-t", .5, d - .6)
    js += MOVE("cq", 540, 540, 0, 1.3, 1990, 1710, 1.85, 1.85, "power2.out") + SHINE("cq", d, .34, .8) + GLINT(p, "gt", d, .32, .2, .6) + PBREATH("cq", d, 4, 1.0) + BLINK("cq", [1.6])
    js += FT(f".{p}-gl", {"opacity": .3}, {"opacity": .75, "duration": 1.2, "yoyo": True, "repeat": 2, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · «en las montañas de Colombia»
def s03():
    p = "s03"; d = DUR[p]
    s = BG_ANDES(p, "dawn", 3, (540, 760, 70)) + scrim(p)
    html, css = TITLE2(p, "EN LAS MONTAÑAS", "DE COLOMBIA", 292, 104, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20, "power1.inOut") + ANDES_JS(p, d) + TIN(f"#{p}-t", .2, d - .6) + FLOCK(p, .2, d + .4, 9, "flock", -300, 1500, 24, .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · «los muiscas»: tres figuras miran la laguna desde el borde del cráter
def s04():
    p = "s04"; d = DUR[p]
    s = LG(p, "dawn", 1010, 4, sun_xy=(560, 900, 62), stars_n=0)
    s += muisca("m1", p, 250, 1760, 1.35, 1, "dawn", "man", "back") + muisca("m2", p, 540, 1800, 1.55, 1, "dawn", "man", "back", manta=("#2d5a7a", "#e8c06a")) + muisca("m3", p, 840, 1760, 1.3, -1, "dawn", "man", "back", manta=("#7a3a2a", "#e0c070"))
    html, css, tj = NOMBRE(p, "LOS MUISCAS", 300, 118, "#ffcf6e", .45, d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -16) + PARAMO_JS(p, d) + tj
    for k, i in enumerate(("m1", "m2", "m3")): js += PBREATH(i, d, 3, 1.1 + k * .1)
    js += FT("#m3-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -4, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · «una laguna sagrada: Guatavita» (el lago, con rayos de sol)
def s05():
    p = "s05"; d = DUR[p]
    s = LG(p, "dawn", 1010, 5, sun_xy=(540, 880, 74), stars_n=0) + rays(p, 540, 900, 9, "#ffe2b0", .13, 66, 1700)
    s += RINGS_SVG(p, 540, 1260, 4, "#ffe9c0", "ring", 3) + birds(p, 7, 55, 520, 1.0, "#2a3550", "bd", 60)
    html, css, tj = LABELS(p, [("LA LAGUNA SAGRADA", .12, T(p, 1, 13, -.2)), ("GUATAVITA", T(p, 1, 13, .0), d - .45)], 300, 112, "#ffcf6e")
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -30, "power1.inOut") + PARAMO_JS(p, d) + tj + FLOCK(p, .1, d + .3, 7, "bd", -300, 1500, 22, .3)
    js += RINGS_JS(p, 540, 1260, .5, 4, .7, 2.6, 6, .5, "ring", 2.2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · «un nuevo cacique tomaba el mando»: el joven cacique entre los ancianos, a la luz de dos fogatas
def s06():
    p = "s06"; d = DUR[p]
    s = LG(p, "night", 1000, 6, moon_xy=(800, 560, 90))
    s += '<ellipse cx="540" cy="1700" rx="330" ry="46" fill="#1c212e"/><ellipse cx="540" cy="1686" rx="300" ry="36" fill="#3a4156"/>'
    s += muisca("e1", p, 290, 1690, 1.2, 1, "night", "man", "front", manta=("#2d5a7a", "#e8c06a")) + muisca("e2", p, 790, 1690, 1.2, -1, "night", "man", "front", manta=("#7a3a2a", "#e0c070"))
    s += cacique("cq", p, 540, 1682, 1.4, 1, "night", "front", "calm", gold=False) + fogata("fa", p, 90, 1830, 1.15) + fogata("fb", p, 990, 1830, 1.15)
    html, css, tj = NOMBRE(p, "UN NUEVO CACIQUE", 300, 108, "#ffcf6e", .15, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + PARAMO_JS(p, d) + tj + FLAMES("fa", d, .2) + FLAMES("fb", d, .23, .07) + FGLOW(p, d)
    js += ARMS("e1", 125, -20) + ARMS("e2", 20, -125) + PBREATH("cq", d, 4, 1.0) + BLINK("cq", [1.3, 2.9])
    js += FT("#e1-aL", {"rotation": 110, "svgOrigin": "0 0"}, {"rotation": 132, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9)), "immediateRender": False}, 0)
    js += FT("#e2-aR", {"rotation": -110, "svgOrigin": "0 0"}, {"rotation": -132, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9)), "immediateRender": False}, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · «el pueblo entero»: la multitud baja con antorchas
def s07():
    p = "s07"; d = DUR[p]
    s = LG(p, "night", 1010, 7, moon_xy=(230, 720, 90))
    s += ROW(p, "ra", multitud(p, 1290, 10, 71, .5, "#0b101c", "#3a4e9a", "cr", torches=2)) + ROW(p, "rb", multitud(p, 1470, 8, 72, .85, "#080c16", "#3a4e9a", "cr", torches=3)) + ROW(p, "rc", multitud(p, 1690, 6, 73, 1.3, "#05080f", "#3a4e9a", "cr", torches=3))
    html, css, tj = NOMBRE(p, "EL PUEBLO ENTERO", 300, 112, "#ffcf6e", .12, d - .5)
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -24, "power1.inOut") + PARAMO_JS(p, d) + tj + CROWD(p, "cr", d, 1.4, .9) + TORCHES(p, d)
    js += PAR(p, "ra", 40, -40, d) + PAR(p, "rb", 70, -70, d) + PAR(p, "rc", 110, -110, d)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · «a su orilla, antes del amanecer»: la gente reunida junto a las fogatas
def s08():
    p = "s08"; d = DUR[p]
    s = LG(p, "dawn", 1010, 8, sun_xy=(540, 1010, 50), stars_n=30) + fogata("fa", p, 230, 1640, .9) + fogata("fb", p, 840, 1620, .85)
    s += ROW(p, "ra", multitud(p, 1480, 9, 81, .7, "#0b101c", "#7a86a8", "cr", torches=3)) + ROW(p, "rb", multitud(p, 1760, 7, 82, 1.35, "#05080f", "#7a86a8", "cr", torches=3))
    html, css, tj = NOMBRE(p, "ANTES DEL AMANECER", 300, 96, "#ffcf6e", .12, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PARAMO_JS(p, d) + tj + CROWD(p, "cr", d, 1.2, 1.0) + TORCHES(p, d) + FLAMES("fa", d, .2) + FLAMES("fb", d, .22, .1) + FGLOW(p, d)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 9 · «le cubrían el cuerpo con resina»: el cacique desnudo se va oscureciendo de arriba abajo mientras dos ayudantes lo untan
def s09():
    p = "s09"; d = DUR[p]
    s = LG(p, "night", 1010, 9, moon_xy=(850, 650, 90)) + fogata("fa", p, 70, 1860, 1.0) + fogata("fb", p, 1010, 1860, .95)
    s += ('<defs><filter id="s09-fs" x="-60%" y="-60%" width="220%" height="220%" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0.80 0 0 0 0  0 0.72 0 0 0  0.36 0 0 0 0  0 0 0 1 0"/></filter>'
          '<filter id="s09-fr" x="-60%" y="-60%" width="220%" height="220%" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0.26 0 0 0 0.03  0 0.17 0 0 0.01  0 0 0.26 0 0  0 0 0 1 0"/></filter>'
          '<clipPath id="s09-rc"><rect id="s09-rcr" x="0" y="1000" width="1080" height="0"/></clipPath></defs>')
    s += '<g filter="url(#s09-fs)">' + cacique("ca", p, 540, 1770, 1.55, 1, None, "front", "calm", crown=False) + '</g>'
    s += '<g clip-path="url(#s09-rc)"><g filter="url(#s09-fr)">' + cacique("cb", p, 540, 1770, 1.55, 1, None, "front", "calm", crown=False) + '</g></g>'
    s += muisca("a1", p, 190, 1790, 1.25, 1, "night", "man", "front", manta=("#2d5a7a", "#e8c06a")) + muisca("a2", p, 890, 1790, 1.25, -1, "night", "man", "front", manta=("#7a3a2a", "#e0c070"))
    html, css, tj = NOMBRE(p, "RESINA", 300, 128, "#ffcf6e", .15, d - .5)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + PARAMO_JS(p, d) + tj + FLAMES("fa", d, .2) + FLAMES("fb", d, .23, .07) + FGLOW(p, d)
    js += FT("#s09-rcr", {"attr": {"height": 0}}, {"attr": {"height": 900}, "duration": d - 1.0, "ease": "power1.inOut", "immediateRender": True}, .45)
    js += PBREATH("ca", d, 4, 1.0) + PBREATH("cb", d, 4, 1.0) + BLINK("ca", [1.6]) + BLINK("cb", [1.6])
    js += FT("#a1-aR", {"rotation": -95, "svgOrigin": "0 0"}, {"rotation": -125, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .55)), "immediateRender": False}, .3)
    js += FT("#a2-aL", {"rotation": 95, "svgOrigin": "0 0"}, {"rotation": 125, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .55)), "immediateRender": False}, .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 10 · «le soplaban polvo de oro»: un ayudante sopla por una caña y el cacique se vuelve dorado
def s10():
    p = "s10"; d = DUR[p]
    s = LG(p, "dawn", 1010, 10, sun_xy=(540, 960, 52), stars_n=20) + fogata("fa", p, 110, 1840, 1.0)
    s += cacique("cn", p, 730, 1690, 1.35, 1, None, "front", "calm", gold=False) + f'<g id="{p}-gw">' + cacique("cg", p, 730, 1690, 1.35, 1, None, "front", "calm") + '</g>'
    s += muisca("bl", p, 250, 1690, 1.3, 1, "dawn", "man", "side", manta=("#2d5a7a", "#e8c06a"))
    s += '<path d="M300 1368 L590 1428" stroke="#4a3418" stroke-width="16" stroke-linecap="round"/><path d="M300 1368 L590 1428" stroke="#b08a4a" stroke-width="9" stroke-linecap="round"/><circle cx="592" cy="1429" r="9" fill="#4a3418"/>'
    s += glowc(p, 700, 1450, 360, "#ffd27a", .0, 1, "gl") + polvo_oro(p, 596, 1430, 34, 5, "po", 130, 2.0, 5.5)
    html, css, tj = NOMBRE(p, "POLVO DE ORO", 300, 120, "#ffcf6e", .15, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + PARAMO_JS(p, d) + tj + FLAMES("fa", d, .2) + FGLOW(p, d) + SHINE("cg", d, .34, .8)
    js += FT(f"#{p}-gw", {"opacity": 0}, {"opacity": 1, "duration": d - .9, "ease": "power1.in"}, .45) + FT(f".{p}-gl", {"opacity": 0}, {"opacity": .75, "duration": d - .6, "ease": "power1.in"}, .45)
    for k in range(4): js += POLVO(p, "po", .3 + k * .45, 1.1, (-20, 130), (-26, 40 + k * 8), .035)
    js += BLINK("cn", [1.1]) + PBREATH("cn", d, 4, 1.0) + PBREATH("cg", d, 4, 1.0) + PBREATH("bl", d, 3, 1.1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · «hasta que brillaba de pies a cabeza»: el cacique dorado, de los pies a la cabeza
def s11():
    p = "s11"; d = DUR[p]
    s = LG(p, "gold", 1010, 11, sun_xy=(540, 900, 66), stars_n=0) + rays(p, 540, 1180, 11, "#ffe9a0", .2, 74, 1900) + glowc(p, 540, 1330, 520, "#ffd27a", .7, 1, "gl")
    s += MV("cq", cacique("cq", p, 0, 0, 1.0, 1, None, "front", "calm")) + estrellitas(p, [(330, 1180, 1.2), (780, 1250, 1.1), (420, 1520, 1.0), (700, 1560, 1.0), (560, 1010, .9), (300, 1400, .8), (800, 1400, .9)], "gt")
    html, css, tj = NOMBRE(p, "DE PIES A CABEZA", 300, 112, "#ffcf6e", T(p, 3, 16, -.2), d - .4)
    js = CAM(p, 2.0, 1.15, 0, 0, -780, -120, "power2.inOut") + PARAMO_JS(p, d) + tj + MOVE("cq", 540, 540, 0, .01, 1760, 1760, 1.5, 1.5, "none") + SHINE("cq", d, .3, .1, .15) + GLINT(p, "gt", d, .3, .17, .2) + PBREATH("cq", d, 4, 1.0) + BLINK("cq", [2.2])
    js += FT(f".{p}-gl", {"opacity": .5}, {"opacity": .95, "duration": .9, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# =========================================================== ESCENAS 12-22 · la balsa, el centro de la laguna, las ofrendas, los españoles, «dorado»
def throw_item(p, kind, x, y, s, cls, rot=0):
    return f'<g class="{p}-{cls}" opacity="0">{oro_item(kind, x, y, s, rot, None)}</g>'

# ---------------------------------------------------------------- 12 · «Subía a una balsa cargada de oro y esmeraldas»
def s12():
    p = "s12"; d = DUR[p]
    s = LG(p, "dawn", 1010, 12, sun_xy=(540, 940, 58), stars_n=0)
    s += RINGS_SVG(p, 540, 1610, 2, "#ffe9c0", "rg", 3)
    s += balsa("bl", p, 540, 1560, 1.0, 1, None, True, True, 5)
    s += cacique("cq", p, 600, 1526, .72, 1, None, "front", "calm", crown=True)
    html, css, tj = NOMBRE(p, "BALSA DE ORO", 300, 120, "#ffcf6e", T(p, 4, 3, -.1), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + PARAMO_JS(p, d) + tj + SHIM(p) + SHINE("cq", d, .34, .6)
    js += FT("#bl", {"y": 0}, {"y": -6, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.0))}, 0)
    js += FT("#bl-oarA", {"rotation": -10, "svgOrigin": "-220 -34"}, {"rotation": 10, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9)), "immediateRender": False}, 0)
    js += FT("#bl-oarB", {"rotation": -10, "svgOrigin": "-90 -34"}, {"rotation": 10, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9)), "immediateRender": False}, .3)
    js += TWINKLE(p, "blc", d) + PBREATH("cq", d, 4, 1.0) + RINGS_JS(p, 540, 1610, .3, 2, .8, 2.4, 3, .5, "rg", 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 13 · «y remaba hasta»: plano cercano de la balsa y los remeros
def s13():
    p = "s13"; d = DUR[p]
    s = LG(p, "dawn", 1010, 13, sun_xy=(540, 930, 56), stars_n=0)
    s += RINGS_SVG(p, 540, 1720, 2, "#ffe9c0", "rg", 3)
    s += balsa("bl", p, 540, 1690, 1.55, 1, None, True, True, 6)
    s += cacique("cq", p, 640, 1690 - 52, 1.14, 1, None, "front", "calm")
    html, css = "", ""
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + PARAMO_JS(p, d) + SHIM(p) + SHINE("cq", d, .3, .3)
    js += FT("#bl", {"y": 0, "x": -24}, {"y": -8, "x": 24, "duration": d, "ease": "sine.inOut"}, 0)
    js += FT("#bl-oarA", {"rotation": -16, "svgOrigin": "-220 -34"}, {"rotation": 16, "duration": .62, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .62)), "immediateRender": False}, 0)
    js += FT("#bl-oarB", {"rotation": -16, "svgOrigin": "-90 -34"}, {"rotation": 16, "duration": .62, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .62)), "immediateRender": False}, .2)
    js += TWINKLE(p, "blc", d) + RINGS_JS(p, 540, 1720, 0, 2, .6, 1.6, 3, .5, "rg", 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · «el centro de la laguna»: la balsa, un punto de oro en medio del agua (vista cenital)
def s14():
    p = "s14"; d = DUR[p]
    s = BG_CENIT(p, 540, 1290, 330, "dawn", 14, 12, 18) + RINGS_SVG(p, 540, 1290, 3, "#ffe9c0", "wr", 3) + balsa_cenit("bz", p, 540, 1290, 1.0, -18, True)
    s += estrellitas(p, [(470, 1230, 1.0), (620, 1340, .9), (560, 1220, .8)], "gt")
    html, css, tj = NOMBRE(p, "EL CENTRO", 300, 128, "#ffcf6e", T(p, 4, 14, -.2), d - .5)
    js = CAM(p, 1.0, 1.3, 0, 0, 0, -50, "power1.inOut") + tj + FGLOW(p, d) + TWINKLE(p, "lake", d, .88, 1.0, .1) + GLINT(p, "gt", d, .3, .2, .1)
    js += RINGS_JS(p, 540, 1290, 0, 3, .5, 1.6, 4, .55, "wr", 1.0) + FT("#bz", {"x": -30, "y": 14}, {"x": 0, "y": 0, "duration": d - .3, "ease": "power1.out"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 15 · «Mientras la orilla ardía en fogatas»
def s15():
    p = "s15"; d = DUR[p]
    s = LG(p, "night", 1010, 15, moon_xy=(860, 700, 88))
    s += fogata("fa", p, 160, 1530, 1.15) + fogata("fb", p, 560, 1580, 1.0) + fogata("fc", p, 930, 1520, 1.2)
    s += ROW(p, "ra", multitud(p, 1450, 8, 151, .7, "#0b101c", "#7a86a8", "cr", torches=3)) + ROW(p, "rb", multitud(p, 1770, 7, 152, 1.35, "#05080f", "#7a86a8", "cr", torches=3))
    html, css, tj = NOMBRE(p, "LA ORILLA ARDÍA", 300, 112, "#ffcf6e", T(p, 5, 1, 0), d - .6)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -14) + PARAMO_JS(p, d) + tj + CROWD(p, "cr", d, 1.3, .9) + TORCHES(p, d)
    js += FLAMES("fa", d, .2) + FLAMES("fb", d, .23, .07) + FLAMES("fc", d, .18, .12) + FGLOW(p, d)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 16 · «arrojaba las ofrendas al agua»: el cacique lanza tunjos, copas y esmeraldas
def s16():
    p = "s16"; d = DUR[p]
    s = LG(p, "dawn", 1010, 16, sun_xy=(540, 940, 58), stars_n=0)
    s += RINGS_SVG(p, 250, 1650, 2, "#ffe9c0", "ra", 3) + RINGS_SVG(p, 860, 1620, 2, "#ffe9c0", "rb", 3) + RINGS_SVG(p, 140, 1590, 2, "#ffe9c0", "rc", 3)
    s += balsa("bl", p, 540, 1600, 1.0, 1, None, True, True, 7)
    s += cacique("cq", p, 560, 1566, .72, 1, None, "front", "calm")
    items = [("tunjo", 540, 1380, .9, "i1", 0), ("copa", 560, 1380, .8, "i2", 0), ("esmeralda", 540, 1380, .9, "i3", 0), ("disco", 570, 1380, .8, "i4", 0)]
    for kd, x, y, sc_, cl, rt in items: s += throw_item(p, kd, x, y, sc_, cl, rt)
    html, css, tj = NOMBRE(p, "LAS OFRENDAS", 300, 124, "#ffcf6e", T(p, 5, 7, -.1), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + PARAMO_JS(p, d) + tj + SHIM(p) + SHINE("cq", d, .34, .2) + PBREATH("cq", d, 4, 1.0)
    js += FT("#cq-aR", {"rotation": -150, "svgOrigin": "0 0"}, {"rotation": -20, "duration": .45, "ease": "power2.out", "repeat": 3, "repeatDelay": .0, "immediateRender": False}, .2)
    tgt = [(-330, 190, "ra", 250, 1650), (330, 220, "rb", 860, 1620), (-440, 150, "rc", 140, 1590), (260, 250, "rb", 860, 1620)]
    for k, (cl, (dx, dy, rg, lx, ly)) in enumerate(zip(("i1", "i2", "i3", "i4"), tgt)):
        t0 = .25 + k * .5
        js += FT(f".{p}-{cl}", {"x": 0, "y": 0, "opacity": 0}, {"opacity": 1, "duration": .05, "immediateRender": False}, t0)
        js += FT(f".{p}-{cl}", {"x": 0}, {"x": dx, "duration": .62, "ease": "none", "immediateRender": False}, t0)
        js += FT(f".{p}-{cl}", {"y": 0}, {"y": -190, "duration": .26, "ease": "power2.out", "immediateRender": False}, t0)
        js += FT(f".{p}-{cl}", {"y": -190}, {"y": dy, "duration": .36, "ease": "power2.in", "immediateRender": False}, t0 + .26)
        js += TO(f".{p}-{cl}", {"opacity": 0, "duration": .1}, t0 + .62)
    js += RINGS_JS(p, 250, 1650, .85, 2, .3, 1.2, 4, .6, "ra", 1.0) + RINGS_JS(p, 860, 1620, 1.35, 2, .3, 1.2, 4, .6, "rb", 1.0) + RINGS_JS(p, 140, 1590, 1.85, 2, .3, 1.2, 4, .6, "rc", 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 17 · «y se sumergía tras ellas»: bajo el agua, el cacique dorado se hunde entre las ofrendas
def s17():
    p = "s17"; d = DUR[p]
    s = defs(p, "night") + agua_fondo(p, False, 17, 1600)
    s += pila_oro(p, 540, 1640, 1.0, 17, "gd", 12, True)
    s += "".join(f'<g class="{p}-fi" opacity="0">{oro_item(kd, x, y, sc_, rt, None)}</g>' for kd, x, y, sc_, rt in (("tunjo", 250, 700, .9, 20), ("copa", 820, 600, .8, -20), ("esmeralda", 360, 400, .9, 0), ("disco", 700, 360, .8, 10)))
    s += MV("cq", cacique("cq", p, 0, 0, 1.0, 1, None, "front", "calm", crown=True))
    html, css, tj = NOMBRE(p, "SE SUMERGÍA", 300, 124, "#ffcf6e", T(p, 5, 12, -.1), d - .6)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -16) + tj + FT(f".{p}-sh", {"x": -30}, {"x": 30, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-al", {"rotation": -3, "transformOrigin": "50% 100%"}, {"rotation": 3, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.1)), "stagger": .12}, 0)
    js += FT(f".{p}-pt", {"y": 0}, {"y": -240, "duration": d, "ease": "none", "stagger": .03}, 0) + SHINE("cq", d, .3, .1) + TWINKLE(p, "gd", d)
    js += MOVE("cq", 540, 520, 0, d - .3, 520, 1500, 1.15, 1.2, "power1.in") + SWING("#cq-aL", 10, 40, .8, d) + SWING("#cq-aR", -10, -40, .8, d, .2)
    for k, cl in enumerate(("fi",)):
        js += FT(f".{p}-fi", {"y": 0, "opacity": 0}, {"y": 900, "opacity": .9, "duration": d, "stagger": .35, "ease": "none", "immediateRender": False}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · «No era riqueza.»: el oro de las ofrendas en el lecho
def s18():
    p = "s18"; d = DUR[p]
    s = defs(p, "night") + agua_fondo(p, False, 18, 1560)
    s += pila_oro(p, 540, 1560, 1.35, 18, "gd", 16, True) + pila_oro(p, 220, 1620, .8, 19, "ge", 8, False) + pila_oro(p, 880, 1610, .85, 20, "ge", 8, False)
    s += estrellitas(p, [(380, 1380, 1.2), (690, 1330, 1.1), (540, 1260, 1.0), (260, 1450, .9), (830, 1440, .9)], "gt")
    html, css, tj = NOMBRE(p, "NO ERA RIQUEZA", 300, 112, "#ffcf6e", .12, d - .45)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + tj + FT(f".{p}-sh", {"x": -30}, {"x": 30, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-pt", {"y": 0}, {"y": -200, "duration": d, "ease": "none", "stagger": .03}, 0)
    js += TWINKLE(p, "gd", d, .7, .4, .1) + TWINKLE(p, "ge", d, .72, .5, .12) + GLINT(p, "gt", d, .3, .2, .15)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 19 · «Era una ofrenda a los dioses del agua.»: amanecer sobre la laguna, ondas doradas
def s19():
    p = "s19"; d = DUR[p]
    s = LG(p, "gold", 1010, 19, sun_xy=(540, 900, 72), stars_n=0) + rays(p, 540, 900, 11, "#ffe9a0", .17, 72, 1800) + glowc(p, 540, 1290, 460, "#ffd27a", .5, 1, "gl")
    s += RINGS_SVG(p, 540, 1330, 4, "#fff0c0", "ring", 3) + birds(p, 6, 19, 540, 1.0, "#3a2a1c", "bd", 60)
    s += estrellitas(p, [(380, 1250, 1.1), (700, 1300, 1.0), (540, 1450, 1.2), (300, 1500, .9), (820, 1480, .9), (460, 1380, .8)], "gt")
    html, css, tj = NOMBRE(p, "OFRENDA A LOS DIOSES", 300, 88, "#ffcf6e", .25, d - .6)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -22, "power1.inOut") + PARAMO_JS(p, d) + tj + SHIM(p) + RINGS_JS(p, 540, 1330, .2, 4, .55, 2.4, 6, .55, "ring", 2.4) + GLINT(p, "gt", d, .34, .2, .2)
    js += FLOCK(p, .1, d + .3, 6, "bd", -300, 1500, 22, .3) + FT(f".{p}-gl", {"opacity": .3}, {"opacity": .75, "duration": 1.0, "yoyo": True, "repeat": 2, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- campamento español (s20-s21)
def tienda(x, y, s=1.0, col="#d8c8a0", dk="#8a7a52"):
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="6" rx="150" ry="16" fill="#000" opacity=".3"/><path d="M-140 0 L0 -190 L140 0Z" fill="{col}"/><path d="M0 -190 L140 0 L40 0Z" fill="{dk}" opacity=".35"/>'
            f'<path d="M0 -190 L-30 0 L30 0Z" fill="#2a1e12"/><path d="M0 -190 L0 -230" stroke="#4a3418" stroke-width="6"/><path d="M0 -226 L46 -214 L0 -202Z" fill="#a8301f"/></g>')

def CAMPO_ES(p, seed=20, fire=True):
    s = LG(p, "night", 1010, seed, moon_xy=(850, 700, 84), flank=False)
    s += tienda(220, 1330, 1.0) + tienda(860, 1350, .9, "#cfc09a", "#7a6a44")
    if fire: s += fogata("fa", p, 540, 1620, 1.2)
    return s

# ---------------------------------------------------------------- 20 · «Cuando los españoles lo oyeron,»
def s20():
    p = "s20"; d = DUR[p]
    s = CAMPO_ES(p, 20)
    s += conquistador("c1", p, 270, 1760, 1.2, 1, "night", "side", "calm") + conquistador("c2", p, 820, 1760, 1.2, -1, "night", "side", "calm") + conquistador("c3", p, 540, 1480, .8, 1, "night", "front", "calm")
    html, css, tj = NOMBRE(p, "LOS ESPAÑOLES", 300, 120, "#ffcf6e", .15, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + PARAMO_JS(p, d) + tj + FLAMES("fa", d, .2) + FGLOW(p, d)
    js += TALK("c1", d, .2) + TALK("c2", d, .4) + PBREATH("c3", d, 3, 1.1) + BLINK("c3", [.8, 1.6])
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · «solo escucharon una palabra:»: primer plano del conquistador que escucha
def s21():
    p = "s21"; d = DUR[p]
    s = CAMPO_ES(p, 21, False) + glowc(p, 540, 1000, 520, "#ff9a3a", .3, 1, "gl")
    s += MV("cc", conquistador("cc", p, 0, 0, 1.0, 1, "night", "front", "calm"))
    s += estrellitas(p, [(150, 700, 1.1), (930, 640, 1.0), (880, 900, .9), (190, 940, .8)], "gt")
    html, css, tj = NOMBRE(p, "UNA PALABRA", 300, 124, "#ffcf6e", T(p, 7, 5, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + PARAMO_JS(p, d) + tj + MOVE("cc", 540, 540, 0, d, 1310, 1300, 2.0, 2.1, "none") + BLINK("cc", [.7, 1.9]) + PBREATH("cc", d, 3, 1.1)
    js += GLINT(p, "gt", d, .34, .3, T(p, 7, 5, 0)) + FT("#cc-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 5, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 22 · «dorado.»: la palabra
def s22():
    p = "s22"; d = DUR[p]
    s = LG(p, "gold", 1010, 22, sun_xy=(540, 800, 80), stars_n=0, flank=False) + rays(p, 540, 800, 13, "#ffe9a0", .22, 80, 1900) + glowc(p, 540, 760, 560, "#ffd27a", .8, 1, "gl")
    s += ciudad_oro(p, 540, 1150, 1.15, "cd", .75) + estrellitas(p, [(220, 560, 1.4), (880, 600, 1.2), (330, 960, 1.0), (760, 980, 1.1), (540, 480, 1.3), (160, 800, .9), (930, 820, .9)], "gt")
    html = f'<div id="{p}-big">DORADO</div>'
    css = (f'#{p}-big {{ position:absolute; left:0; right:0; top:560px; text-align:center; font-family:"Oswald",sans-serif; font-weight:700; letter-spacing:.06em; font-size:230px; line-height:1; '
           f'background:linear-gradient(180deg,#fff7c4 0%,#ffd45a 45%,#c98a14 100%); -webkit-background-clip:text; background-clip:text; color:transparent; '
           f'filter:drop-shadow(0 8px 26px rgba(0,0,0,.75)) drop-shadow(0 0 40px rgba(255,205,90,.7)); }}')
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -16, "power2.out") + PARAMO_JS(p, d)
    js += FT(f"#{p}-big", {"opacity": 0, "scale": .6, "y": 30}, {"opacity": 1, "scale": 1, "y": 0, "duration": .45, "ease": "back.out(2)"}, T(p, 7, 9, -.1)) + TO(f"#{p}-big", {"opacity": 0, "duration": .25, "ease": "power1.in"}, d - .3)
    js += FT(f".{p}-cd", {"opacity": 0}, {"opacity": .75, "duration": .6, "ease": "power2.out"}, .1) + GLINT(p, "gt", d, .3, .15, .2) + FT(f".{p}-gl", {"opacity": .4}, {"opacity": .95, "duration": .7, "yoyo": True, "repeat": 2, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# =========================================================== ESCENAS 23-35 · los españoles lo buscan, el tajo, el derrumbe, el oro dormido y el comienzo de la minihistoria
def STEPS(i, t0, t1, per=.6, amp=24, bob=6):
    """pasos sin mover la figura (la traslación va aparte con MOVE): piernas, brazos y balanceo del cuerpo"""
    n = max(1, int((t1 - t0) / (per / 2)))
    js = FT(f"#{i}-lL", {"rotation": -amp, "svgOrigin": "0 0"}, {"rotation": amp, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True, "immediateRender": False}, round(t0, 3))
    js += FT(f"#{i}-lR", {"rotation": amp, "svgOrigin": "0 0"}, {"rotation": -amp, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True, "immediateRender": False}, round(t0, 3))
    js += FT(f"#{i}-aL", {"rotation": amp * .7, "svgOrigin": "0 0"}, {"rotation": -amp * .7, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True, "immediateRender": False}, round(t0, 3))
    js += FT(f"#{i}-aR", {"rotation": -amp * .7, "svgOrigin": "0 0"}, {"rotation": amp * .7, "duration": per / 2, "ease": "sine.inOut", "repeat": n, "yoyo": True, "immediateRender": False}, round(t0, 3))
    js += FT(f"#{i}-body", {"y": 0}, {"y": -bob, "duration": per / 4, "ease": "sine.inOut", "repeat": n * 2, "yoyo": True, "immediateRender": False}, round(t0, 3))
    return js

# ---------------------------------------------------------------- 23 · «Expediciones enteras»: una columna de soldados cruza el páramo
def s23():
    p = "s23"; d = DUR[p]
    s = BG_ANDES(p, "dawn", 23, (700, 740, 66)) + '<rect y="1640" width="1080" height="280" fill="#0f1a24"/><path d="M-40 1640 Q300 1600 560 1640 T1120 1630 L1120 1700 L-40 1700Z" fill="#1c2a36"/>'
    s += frailejon(110, 1800, 1.6, cls=f"{p}-fr") + frailejon(960, 1830, 1.9, cls=f"{p}-fr") + frailejon(520, 1880, 2.2, cls=f"{p}-fr")
    spec = [("m1", -150, 1230, 1540, .8), ("m2", -420, 1020, 1590, .92), ("m3", -690, 820, 1650, 1.04), ("m4", -960, 600, 1710, 1.16)]
    for i, x0, x1, y, sc_ in spec: s += MV(i, conquistador(i, p, 0, 0, 1.0, 1, "dusk", "side", "calm", beard=True))
    html, css, tj = NOMBRE(p, "EXPEDICIONES", 300, 124, "#ffcf6e", .12, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + ANDES_JS(p, d) + tj
    for i, x0, x1, y, sc_ in spec: js += MOVE(i, x0, x1, 0, d, y, y, sc_, sc_, "none") + STEPS(i, 0, d, .66, 22, 6)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · «se perdieron buscando»: la niebla se los traga
def s24():
    p = "s24"; d = DUR[p]
    s = BG_ANDES(p, "dawn", 24, (540, 800, 60), flock=False) + scrim(p, 700, 1120, .42) + '<rect y="1620" width="1080" height="300" fill="#0f1a24"/>'
    s += MV("a1", conquistador("a1", p, 0, 0, 1.0, 1, "dusk", "front", "scared")) + MV("a2", conquistador("a2", p, 0, 0, 1.0, -1, "dusk", "side", "calm")) + MV("a3", conquistador("a3", p, 0, 0, 1.0, 1, "dusk", "back", "calm"))
    s += fog(p, [1250, 1400, 1550, 1700], .45, "#e8dcd0", "fogc", 24)
    s += "".join(f'<text class="{p}-q" x="{x}" y="{y}" font-family="Oswald,sans-serif" font-weight="700" font-size="{sz}" fill="#ffe08a" stroke="#3a2a10" stroke-width="5" paint-order="stroke" text-anchor="middle" opacity="0">?</text>' for x, y, sz in ((300, 1235, 110), (560, 1215, 130), (800, 1245, 100)))
    html, css, tj = NOMBRE(p, "SE PERDIERON", 300, 124, "#ffcf6e", .1, d - .45)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + ANDES_JS(p, d) + tj + FT(f".{p}-fogc", {"x": -90, "opacity": .2}, {"x": 90, "opacity": .75, "duration": d, "ease": "none"}, 0)
    js += MOVE("a1", 300, 300, 0, d, 1680, 1680, 1.2, 1.2, "none") + MOVE("a2", 800, 800, 0, d, 1660, 1660, 1.15, 1.15, "none") + MOVE("a3", 560, 560, 0, d, 1560, 1560, .9, .9, "none")
    js += SWING("#a1-head", -12, 12, .8, d) + SWING("#a2-head", 14, -14, .9, d, .2) + SWING("#a3-head", -16, 16, .7, d, .1) + PBREATH("a1", d, 3, 1.1)
    js += FT(f".{p}-q", {"opacity": 0, "y": 20}, {"opacity": 1, "y": -30, "duration": .5, "stagger": .3, "ease": "power2.out", "immediateRender": False}, .35)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 25 · «una ciudad de oro»: el espejismo
def s25():
    p = "s25"; d = DUR[p]
    s = BG_ANDES(p, "gold", 25, (540, 880, 70), flock=False) + glowc(p, 540, 700, 420, "#ffd27a", .5, 1, "gl")
    s += ciudad_oro(p, 540, 830, .62, "cd", 0) + '<rect y="1640" width="1080" height="280" fill="#241408"/>'
    s += MV("b1", conquistador("b1", p, 0, 0, 1.0, 1, None, "back", "calm")) + MV("b2", conquistador("b2", p, 0, 0, 1.0, 1, None, "back", "calm"))
    s += estrellitas(p, [(330, 640, 1.1), (760, 620, 1.0), (540, 520, 1.2)], "gt")
    html, css, tj = NOMBRE(p, "CIUDAD DE ORO", 300, 120, "#ffcf6e", T(p, 8, 5, -.05), d - .45)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -14) + ANDES_JS(p, d) + tj + FT(f".{p}-cd", {"opacity": 0}, {"opacity": .95, "duration": .8, "ease": "power2.out"}, .1) + FT(f".{p}-gl", {"opacity": .2}, {"opacity": .8, "duration": .8, "yoyo": True, "repeat": 2, "ease": "sine.inOut"}, 0)
    js += MOVE("b1", 300, 300, 0, d, 1780, 1780, 1.3, 1.3, "none") + MOVE("b2", 800, 800, 0, d, 1800, 1800, 1.4, 1.4, "none") + PBREATH("b1", d, 3, 1.0) + PBREATH("b2", d, 3, 1.1) + GLINT(p, "gt", d, .34, .2, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · «que nunca encontraron»: un morrión abandonado en el barro
def morrion(x, y, s=1.0, rot=0, cls=None):
    c = f' class="{cls}"' if cls else ""
    gid = f"mr{int(x)}{int(y)}"
    return (f'<g{c} transform="translate({x},{y}) rotate({rot}) scale({s})"><defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{STEEL_HI}"/><stop offset=".5" stop-color="{STEEL}"/><stop offset="1" stop-color="{STEEL_DK}"/></linearGradient></defs>'
            f'<ellipse cx="0" cy="6" rx="110" ry="18" fill="#000" opacity=".4"/><path d="M-70 0 Q-74 -80 0 -92 Q74 -80 70 0Z" fill="url(#{gid})" stroke="{STEEL_DK}" stroke-width="3"/>'
            f'<path d="M-118 -4 Q-70 24 0 16 Q70 24 118 -4 Q70 -14 0 -16 Q-70 -14 -118 -4Z" fill="url(#{gid})" stroke="{STEEL_DK}" stroke-width="3"/><path d="M0 -92 Q8 -120 0 -134 Q-8 -120 0 -92Z" fill="{STEEL_DK}"/>'
            f'<path d="M-52 -62 Q-30 -78 -6 -78" stroke="#fff" stroke-width="5" fill="none" opacity=".45" stroke-linecap="round"/><path d="M-30 -40 L-20 -10 M20 -50 L34 -14" stroke="#7a4a2a" stroke-width="4" opacity=".6"/></g>')

def s26():
    p = "s26"; d = DUR[p]
    s = LG(p, "night", 1010, 26, moon_xy=(830, 700, 84), flank=False) + '<path d="M-40 1380 Q300 1340 560 1380 T1120 1370 L1120 1920 L-40 1920Z" fill="#1a1410"/><path d="M-40 1380 Q300 1340 560 1380 T1120 1370" stroke="#3a2a1e" stroke-width="6" fill="none"/>'
    s += '<ellipse cx="540" cy="1640" rx="420" ry="60" fill="#0e0a07" opacity=".7"/>' + morrion(500, 1640, 2.3, -8, f"{p}-mo")
    s += '<g class="s26-sw"><path d="M760 1700 L770 1380" stroke="#7a8696" stroke-width="12" stroke-linecap="round"/><rect x="730" y="1380" width="80" height="10" rx="4" fill="#8a6a2a"/><circle cx="770" cy="1362" r="14" fill="#8a6a2a"/></g>'
    s += fog(p, [1500, 1700], .4, "#9fb4d8", "fogb", 26)
    html, css, tj = NOMBRE(p, "NUNCA LA ENCONTRARON", 300, 82, "#ffcf6e", .15, d - .45)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -14) + PARAMO_JS(p, d) + tj + FOG(p, 120) + FT(f".{p}-mo", {"rotation": -8, "svgOrigin": "500 1640"}, {"rotation": -4, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- el tajo (s27-s29)
def pico(x, y, s=1.0, rot=0, cls=None):
    c = f' class="{cls}"' if cls else ""
    return f'<g{c} transform="translate({x},{y}) rotate({rot}) scale({s})"><rect x="-5" y="-130" width="10" height="150" rx="4" fill="#6a4426"/><path d="M-66 -128 Q0 -170 66 -128 Q0 -146 -66 -128Z" fill="{STEEL}" stroke="{STEEL_DK}" stroke-width="3"/></g>'

def TAJO(p, pal="dawn", seed=27, op=0.0):
    """colina del borde del cráter con un tajo en V por el que se ve la laguna; el tajo es .{p}-cut (escala Y), la colina .{p}-hill"""
    s = LG(p, pal, 1010, seed, sun_xy=(540, 930, 60) if pal == "dawn" else None, moon_xy=(840, 640, 84) if pal == "night" else None, flank=False, stars_n=0 if pal == "dawn" else 60)
    s += (f'<path class="{p}-hill" d="M-40 1280 Q200 1250 440 1290 L500 1300 L580 1300 L640 1290 Q880 1250 1120 1280 L1120 1920 L-40 1920Z" fill="#4a3424"/>'
          f'<path class="{p}-hill" d="M-40 1280 Q200 1250 440 1290 L500 1300 L580 1300 L640 1290 Q880 1250 1120 1280" stroke="#8a6a44" stroke-width="8" fill="none"/>'
          f'<g class="{p}-cut" opacity="{op}"><defs><linearGradient id="{p}-cg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9ad0e0"/><stop offset="1" stop-color="#2a6a86"/></linearGradient></defs>'
          f'<path d="M430 1290 L650 1290 L600 1860 L480 1860Z" fill="url(#{p}-cg)"/><path d="M430 1290 L480 1860 M650 1290 L600 1860" stroke="#2a1a10" stroke-width="10" fill="none"/></g>')
    return s

# ---------------------------------------------------------------- 27 · «abrieron un tajo en la montaña»
def s27():
    p = "s27"; d = DUR[p]
    s = TAJO(p, "dawn", 27, 1) + ''.join(f'<g id="{p}-hole{k}"></g>' for k in range(0))
    s += MV("w1", man("w1", p, 0, 0, 1.0, "side", "calm", "dusk", True, "#d8d2c0", "#3b3029")) + MV("w2", man("w2", p, 0, 0, 1.0, "side", "calm", "dusk", True, "#cfc09a", "#3b3029", flip=-1))
    s += pico(0, 0, 1.0, 0, f"{p}-pk1") + pico(0, 0, 1.0, 0, f"{p}-pk2")
    s += "".join(f'<ellipse class="{p}-ds" cx="{x}" cy="1300" rx="40" ry="28" fill="#d8c0a0" opacity="0"/>' for x in (420, 470, 610, 660, 520, 580))
    html, css, tj = NOMBRE(p, "UN TAJO", 300, 128, "#ffcf6e", T(p, 9, 3, -.1), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + PARAMO_JS(p, d) + tj
    js += FT(f".{p}-cut", {"scaleY": .02, "scaleX": .3, "svgOrigin": "540 1290"}, {"scaleY": 1, "scaleX": 1, "duration": d - .5, "ease": "power1.inOut", "immediateRender": True}, .3)
    js += MOVE("w1", 250, 250, 0, d, 1340, 1340, 1.0, 1.0, "none") + MOVE("w2", 830, 830, 0, d, 1340, 1340, 1.0, 1.0, "none")
    js += FT(f".{p}-pk1", {"x": 300, "y": 1130, "rotation": -50}, {"rotation": 20, "duration": .45, "ease": "power2.in", "yoyo": True, "repeat": max(1, int(d / .45)), "immediateRender": True}, 0)
    js += FT(f".{p}-pk2", {"x": 780, "y": 1130, "rotation": 50}, {"rotation": -20, "duration": .45, "ease": "power2.in", "yoyo": True, "repeat": max(1, int(d / .45)), "immediateRender": True}, .2)
    js += FT(f".{p}-ds", {"opacity": 0, "y": 0, "scale": .4}, {"opacity": .7, "y": -60, "scale": 1.3, "duration": .7, "stagger": .22, "ease": "power1.out", "yoyo": True, "repeat": 2, "immediateRender": False}, .6)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · «para vaciar la laguna»: el agua se derrama por el tajo
def s28():
    p = "s28"; d = DUR[p]
    s = TAJO(p, "dawn", 28, 1)
    s += "".join(f'<path class="{p}-st" d="M{x} 1290 L{x - dx} 1870" stroke="#e8f6ff" stroke-width="{w}" stroke-linecap="round" stroke-dasharray="70 80" opacity=".8"/>' for x, dx, w in ((510, 8, 26), (545, 0, 34), (580, -8, 26)))
    s += "".join(f'<ellipse class="{p}-fm" cx="{x}" cy="1880" rx="{r}" ry="{r*.5:.0f}" fill="#fff" opacity=".7"/>' for x, r in ((470, 60), (540, 90), (610, 60)))
    html, css, tj = NOMBRE(p, "VACIAR LA LAGUNA", 300, 104, "#ffcf6e", .12, d - .45)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -16) + PARAMO_JS(p, d) + tj + FT(f".{p}-st", {"strokeDashoffset": 0}, {"strokeDashoffset": -450, "duration": d, "ease": "none", "stagger": .05}, 0)
    js += FT(f".{p}-fm", {"scale": .8, "opacity": .5}, {"scale": 1.25, "opacity": .85, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .3)), "stagger": .06}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · «pero un derrumbe lo tapó»
def s29():
    p = "s29"; d = DUR[p]
    s = TAJO(p, "dawn", 29, 1)
    rocks = [(440, 1380, 1.0), (640, 1420, 1.1), (540, 1500, 1.3), (470, 1640, 1.0), (610, 1700, 1.2), (540, 1800, 1.1)]
    for k, (x, y, sc_) in enumerate(rocks): s += f'<g class="{p}-rk" opacity="0">{boulder(x, y, sc_, "#5a4230", "#b08a5a")}</g>'
    s += "".join(glowc(p, x, y, 190, "#e8d0b0", 0, 30 + k, "ds") for k, (x, y) in enumerate(((420, 1360), (660, 1400), (540, 1560), (540, 1760))))
    html, css, tj = NOMBRE(p, "UN DERRUMBE", 300, 124, "#ffcf6e", .12, d - .45)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + PARAMO_JS(p, d) + tj + SHAKE(p, .35, 16, 10, .05)
    js += FT(f".{p}-rk", {"y": -900, "opacity": 1}, {"y": 0, "duration": .5, "ease": "power2.in", "stagger": .17, "immediateRender": True}, .2)
    js += FT(f".{p}-ds", {"opacity": 0, "scale": .5, "svgOrigin": "540 1550"}, {"opacity": .8, "scale": 1.5, "duration": .9, "ease": "power1.out", "stagger": .17, "immediateRender": False}, .6)
    js += FT(f".{p}-ds", {"opacity": .8}, {"opacity": 0, "duration": .7, "ease": "power1.in", "stagger": .17, "immediateRender": False}, 1.3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · «Y dicen que, en el fondo,»: la laguna, quieta, bajo la luna
def s30():
    p = "s30"; d = DUR[p]
    s = LG(p, "night", 1010, 30, moon_xy=(900, 770, 90)) + RINGS_SVG(p, 540, 1380, 4, "#9fb7d9", "ring", 3) + glowc(p, 540, 1400, 380, "#ffd27a", .0, 1, "gl")
    html, css, tj = NOMBRE(p, "EN EL FONDO", 300, 124, "#ffcf6e", .15, d - .5)
    js = CAM(p, 1.0, 1.25, 0, 0, 0, -50, "power1.inOut") + PARAMO_JS(p, d) + tj + SHIM(p) + RINGS_JS(p, 540, 1380, .2, 4, .6, 2.2, 6, .5, "ring", 2.0) + FT(f".{p}-gl", {"opacity": 0}, {"opacity": .6, "duration": d - .3, "ease": "power1.in"}, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · «aún duerme el oro de los caciques.»: el lecho con el oro y un cacique dormido
def s31():
    p = "s31"; d = DUR[p]
    s = defs(p, "night") + agua_fondo(p, False, 31, 1620)
    s += pila_oro(p, 540, 1640, 1.45, 31, "gd", 18, True) + pila_oro(p, 170, 1690, .8, 32, "ge", 8, False) + pila_oro(p, 920, 1690, .85, 33, "ge", 8, False)
    s += '<g id="s31-sl" opacity=".8"><g transform="translate(540,1450) rotate(-84) scale(.82)">' + cacique("sl", p, 0, 0, 1.0, 1, None, "front", "calm", crown=True) + '</g></g>'
    s += "".join(f'<text class="{p}-z" x="{x}" y="{y}" font-family="Oswald,sans-serif" font-weight="700" font-size="{sz}" fill="#ffe9a0" opacity="0">z</text>' for x, y, sz in ((760, 1280, 70), (830, 1200, 96), (900, 1100, 120)))
    html, css, tj = NOMBRE(p, "EL ORO DUERME", 300, 120, "#ffcf6e", T(p, 10, 8, -.2), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -14) + tj + FT(f".{p}-sh", {"x": -30}, {"x": 30, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-pt", {"y": 0}, {"y": -160, "duration": d, "ease": "none", "stagger": .03}, 0)
    js += TWINKLE(p, "gd", d, .7, .6, .1) + TWINKLE(p, "ge", d, .72, .6, .12) + SHINE("sl", d, .5, .1) + FT("#s31-sl", {"y": 0}, {"y": -10, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.4))}, 0)
    js += FT(f".{p}-z", {"opacity": 0, "y": 20}, {"opacity": .9, "y": -50, "duration": 1.0, "stagger": .5, "ease": "sine.out", "immediateRender": False}, .7)
    return wrap(p, s, js, html, css)

# =============================================================== MINIHISTORIA (luz ámbar)
# ---------------------------------------------------------------- 32 · tarjeta MINIHISTORIA
def s32():
    p = "s32"; d = DUR[p]
    s = LG(p, "amber", 1010, 32, sun_xy=(540, 960, 60), stars_n=0) + DARK(.18) + glowc(p, 540, 1300, 420, "#ffcf7a", .5, 1, "gl")
    s += RINGS_SVG(p, 540, 1380, 3, "#ffe0a0", "ring", 3) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + PARAMO_JS(p, d) + SHIM(p) + RINGS_JS(p, 540, 1380, .2, 3, .5, 1.6, 6, .5, "ring", 1.8)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "power2.out"}, .15)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .4, "ease": "back.out(1.5)"}, .05) + TO(f"#{p}-title", {"opacity": 0, "duration": .25}, round(d - .3, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · «unos campesinos vieron»
def s33():
    p = "s33"; d = DUR[p]
    s = LG(p, "amber", 1010, 33, sun_xy=(540, 960, 56), stars_n=0)
    s += CAMP("k1", p, 230, 1740, 1.3, "back", "calm", "amber", 1) + CAMP("k2", p, 560, 1780, 1.5, "back", "calm", "amber", 1, ("#2d5a7a", "#e8c06a")) + CAMP("k3", p, 880, 1740, 1.3, "back", "calm", "amber", 1, ("#8a3a2a", "#e0c070"))
    html, css, tj = NOMBRE(p, "UNOS CAMPESINOS", 300, 112, "#ffd27a", .3, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + PARAMO_JS(p, d) + tj + SHIM(p)
    for k, i in enumerate(("k1", "k2", "k3")): js += PBREATH(i, d, 3, 1.1 + k * .1)
    js += FT("#k2-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -4, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 34 · «salir de la laguna a»: la superficie se abomba y brilla
def s34():
    p = "s34"; d = DUR[p]
    s = LG(p, "amber", 1010, 34, sun_xy=(540, 960, 52), stars_n=0) + glowc(p, 540, 1400, 440, "#ffd27a", .0, 1, "gl") + RINGS_SVG(p, 540, 1420, 4, "#ffe9c0", "ring", 3)
    s += estrellitas(p, [(470, 1330, 1.2), (620, 1380, 1.1), (540, 1260, 1.3)], "gt")
    html, css, tj = NOMBRE(p, "SALÍA DEL AGUA", 300, 112, "#ffd27a", .2, d - .5)
    js = CAM(p, 1.0, 1.18, 0, 0, 0, -26, "power1.inOut") + PARAMO_JS(p, d) + tj + SHIM(p) + RINGS_JS(p, 540, 1420, 0, 4, .35, 1.6, 6, .6, "ring", 2.0)
    js += FT(f".{p}-gl", {"opacity": 0}, {"opacity": .85, "duration": d - .2, "ease": "power1.in"}, 0) + GLINT(p, "gt", d, .3, .2, .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · «un hombre cubierto de oro.»
def s35():
    p = "s35"; d = DUR[p]
    s = LG(p, "amber", 1010, 35, sun_xy=(540, 960, 52), stars_n=0) + glowc(p, 540, 1380, 480, "#ffd27a", .6, 1, "gl")
    s += f'<defs>{CLIPR("s35-cl", 0, 1590)}</defs><g clip-path="url(#s35-cl)">' + MV("cq", cacique("cq", p, 0, 0, 1.0, 1, None, "front", "calm")) + '</g>'
    s += RINGS_SVG(p, 540, 1600, 3, "#ffe9c0", "ring", 3) + CAMP("k1", p, 120, 1840, 1.3, "back", "calm", "amber", 1) + CAMP("k3", p, 960, 1840, 1.3, "back", "calm", "amber", 1, ("#8a3a2a", "#e0c070"))
    s += estrellitas(p, [(380, 1300, 1.1), (700, 1280, 1.1), (420, 1480, .9), (660, 1500, .9)], "gt")
    html, css, tj = NOMBRE(p, "CUBIERTO DE ORO", 300, 112, "#ffd27a", T(p, 11, 12, -.15), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + PARAMO_JS(p, d) + tj + SHIM(p) + MOVE("cq", 540, 540, 0, d - .3, 2060, 1640, 1.5, 1.5, "power2.out") + SHINE("cq", d, .34, .5) + GLINT(p, "gt", d, .3, .2, .4)
    js += RINGS_JS(p, 540, 1600, 0, 3, .45, 1.8, 6, .6, "ring", 2.0) + PBREATH("cq", d, 4, 1.0) + FT(f".{p}-gl", {"opacity": .3}, {"opacity": .85, "duration": .8, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# =========================================================== ESCENAS 36-45 · la minihistoria (el hombre de oro entre los campesinos, el polvo, las manos que no se limpian, los tambores) y el cierre
# ---------------------------------------------------------------- 36 · «Caminó despacio entre ellos,»
def s36():
    p = "s36"; d = DUR[p]
    s = LG(p, "amber", 1010, 36, sun_xy=(540, 960, 52), stars_n=0) + glowc(p, 540, 1450, 460, "#ffd27a", .5, 1, "gl")
    s += CAMP("k1", p, 170, 1800, 1.25, "side", "calm", "amber", 1) + CAMP("k3", p, 910, 1800, 1.25, "side", "calm", "amber", -1, ("#8a3a2a", "#e0c070"))
    s += MV("cq", cacique("cq", p, 0, 0, 1.0, 1, None, "front", "calm")) + estrellitas(p, [(400, 1380, 1.0), (690, 1360, 1.0), (330, 1560, .9), (760, 1580, .9)], "gt")
    html, css, tj = NOMBRE(p, "DESPACIO", 300, 128, "#ffd27a", .2, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + PARAMO_JS(p, d) + tj + SHIM(p) + MOVE("cq", 540, 540, 0, d, 1360, 1730, .9, 1.5, "power1.inOut") + STEPS("cq", 0, d, .8, 10, 8)
    js += SHINE("cq", d, .34, .3) + GLINT(p, "gt", d, .3, .2, .2) + PBREATH("k1", d, 3, 1.1) + PBREATH("k3", d, 3, 1.2) + FT(f".{p}-gl", {"opacity": .3}, {"opacity": .8, "duration": .9, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 37 · «dejando caer polvo dorado sobre sus manos,»
def s37():
    p = "s37"; d = DUR[p]
    s = LG(p, "amber", 1010, 37, sun_xy=(540, 960, 52), stars_n=0) + DARK(.5, "#120a06") + glowc(p, 540, 1450, 520, "#ffd27a", .6, 1, "gl")
    s += manos_copa("mc", p, 540, 1480, 2.1, "#b9825a", "#7a4e32", 0.01)
    s += polvo_oro(p, 470, 1160, 20, 37, "po", 60, 3.0, 7.0) + polvo_oro(p, 610, 1160, 20, 38, "pb", 60, 3.0, 7.0)
    s += estrellitas(p, [(380, 1340, 1.2), (700, 1320, 1.1), (540, 1260, 1.3), (300, 1500, .9), (790, 1510, .9)], "gt")
    html, css, tj = NOMBRE(p, "POLVO DORADO", 300, 128, "#ffd27a", T(p, 12, 4, -.2), d - .6)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -16) + tj + FT(f".mc-gl", {"opacity": 0}, {"opacity": .85, "duration": d - .6, "ease": "power1.in"}, .6)
    for k in range(5): js += POLVO(p, "po", .2 + k * .5, 1.5, (-20, -10), (0, 300), .06) + POLVO(p, "pb", .4 + k * .5, 1.5, (20, 10), (0, 300), .06)
    js += GLINT(p, "gt", d, .3, .22, .5) + FT(f".{p}-gl", {"opacity": .4}, {"opacity": .9, "duration": .8, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · «y volvió al agua sin decir nada.»
def s38():
    p = "s38"; d = DUR[p]
    s = LG(p, "amber", 1010, 38, sun_xy=(540, 960, 52), stars_n=0) + glowc(p, 540, 1350, 460, "#ffd27a", .5, 1, "gl")
    s += f'<defs><clipPath id="s38-cl"><rect id="s38-clr" x="-100" y="0" width="1300" height="1960"/></clipPath></defs><g clip-path="url(#s38-cl)">' + MV("cq", cacique("cq", p, 0, 0, 1.0, 1, None, "back", "calm")) + '</g>'
    s += RINGS_SVG(p, 540, 1470, 3, "#ffe9c0", "ring", 3) + CAMP("k1", p, 120, 1850, 1.3, "back", "calm", "amber", 1) + CAMP("k3", p, 960, 1850, 1.3, "back", "calm", "amber", 1, ("#8a3a2a", "#e0c070"))
    html, css, tj = NOMBRE(p, "SIN DECIR NADA", 300, 112, "#ffd27a", T(p, 12, 14, -.2), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + PARAMO_JS(p, d) + tj + SHIM(p) + MOVE("cq", 540, 540, 0, d - .2, 1840, 1560, 1.5, .95, "power1.inOut") + STEPS("cq", 0, d - .6, .8, 10, 8) + SHINE("cq", d, .34, .2)
    js += FT("#s38-clr", {"attr": {"height": 1960}}, {"attr": {"height": 1500}, "duration": 1.3, "ease": "power1.inOut", "immediateRender": True}, 1.4)
    js += RINGS_JS(p, 540, 1470, 1.8, 3, .45, 1.8, 6, .6, "ring", 2.0) + PBREATH("k1", d, 3, 1.1) + PBREATH("k3", d, 3, 1.2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 39 · «Esa noche, uno se miró…»: un campesino en su cuarto, a la luz de una vela
def s39():
    p = "s39"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#4a2e1c", "#2a1a10", "#0a1430", (760, 420, 220, 300)) + DARK(.25, "#120804")
    s += mesita_vela("mv", p, 880, 1560, 1.25) + CAMP("pz", p, 400, 1780, 1.5, "front", "calm", "fuego", 1, hat=False)
    html, css, tj = NOMBRE(p, "ESA NOCHE", 300, 128, "#ffd27a", .15, d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + tj + FT("#mv-fl", {"scaleY": .86, "svgOrigin": "880 1290"}, {"scaleY": 1.12, "duration": .18, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .18)), "immediateRender": True}, 0) + FLK("#mv-lg", d, .55, .9, .13, 3)
    js += PBREATH("pz", d, 3, 1.1) + BLINK("pz", [.8, 2.1]) + FT("#pz-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 10, "duration": 1.2, "ease": "power1.inOut"}, .6) + ARMS("pz", 16, -16)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 40 · «Seguían brillando.»: las manos, doradas, bajo la luz de la vela
def s40():
    p = "s40"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#4a2e1c", "#2a1a10", "#0a1430", (760, 420, 220, 300)) + DARK(.5, "#120804") + glowc(p, 540, 1500, 560, "#ffd27a", .7, 1, "gl") + rays(p, 540, 1500, 9, "#ffe9a0", .16, 60, 1200)
    s += manos_copa("mc", p, 540, 1560, 2.4, "#b9825a", "#7a4e32", .9)
    s += estrellitas(p, [(330, 1330, 1.3), (760, 1310, 1.2), (540, 1220, 1.4), (260, 1520, 1.0), (840, 1540, 1.0)], "gt")
    html, css, tj = NOMBRE(p, "SEGUÍAN BRILLANDO", 300, 104, "#ffd27a", .12, d - .45)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -12) + tj + GLINT(p, "gt", d, .26, .16, .1) + FT(f".{p}-gl", {"opacity": .45}, {"opacity": .95, "duration": .6, "yoyo": True, "repeat": 4, "ease": "sine.inOut"}, 0) + FT(".mc-gl", {"opacity": .6}, {"opacity": 1, "duration": .5, "yoyo": True, "repeat": 4, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 41 · «Se las lavó mil veces, pero el oro no salía…»
def s41():
    p = "s41"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#4a2e1c", "#2a1a10", "#0a1430", (760, 420, 220, 300)) + DARK(.35, "#120804") + glowc(p, 540, 1500, 520, "#ffd27a", .5, 1, "gl")
    s += MV("mh", manos_copa("mc", p, 0, 0, 1.0, "#b9825a", "#7a4e32", .85)) + palangana(p, 540, 1720, 1.9)
    s += "".join(f'<circle class="{p}-dp" cx="{x}" cy="1560" r="{r}" fill="#cfe6f0" opacity="0"/>' for x, r in ((380, 9), (450, 7), (630, 8), (700, 10), (540, 6), (590, 7), (490, 8), (660, 6)))
    s += estrellitas(p, [(380, 1420, 1.0), (700, 1400, 1.0), (540, 1340, 1.2)], "gt")
    html, css, tj = NOMBRE(p, "MIL VECES", 300, 140, "#ffd27a", T(p, 13, 12, -.2), d - .6)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + tj + GLINT(p, "gt", d, .3, .2, .2) + FT(f".{p}-gl", {"opacity": .4}, {"opacity": .85, "duration": .7, "yoyo": True, "repeat": 5, "ease": "sine.inOut"}, 0)
    n = max(4, int((d - .3) / .55))
    for k in range(n):
        a = .2 + k * .55
        js += MOVE("mh", 540, 540, a, a + .27, 1380, 1530, 1.7, 1.7, "power1.in", imm=(k == 0)) + MOVE("mh", 540, 540, a + .27, a + .55, 1530, 1380, 1.7, 1.7, "power1.out", imm=False)
    js += FT(f".{p}-dp", {"y": 0, "x": 0, "opacity": 0}, {"y": -150, "opacity": .9, "duration": .35, "ease": "power2.out", "stagger": .5 / 8, "repeat": 4, "repeatDelay": .8, "immediateRender": False}, .4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 42 · «y a lo lejos,»: por la ventana se ven antorchas en la colina
def s42():
    p = "s42"; d = DUR[p]
    wx, wy, ww, wh = 190, 520, 700, 760
    s = defs(p, "interior") + cuarto(p, "#4a2e1c", "#2a1a10", "#050a1c", (wx, wy, ww, wh))
    s += (f'<defs><clipPath id="s42-wc"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}"/></clipPath><linearGradient id="s42-wsk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#020510"/><stop offset="1" stop-color="#16284a"/></linearGradient></defs>'
          f'<g clip-path="url(#s42-wc)"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="url(#s42-wsk)"/>'
          + stars(p, 42, 40, 700).replace('<g ', '<g ', 1) +
          f'<g id="s42-wfar"><path d="M{wx - 20} 1000 Q{wx + 200} 880 {wx + 380} 960 T{wx + ww + 20} 930 L{wx + ww + 20} {wy + wh} L{wx - 20} {wy + wh}Z" fill="#0b1630"/>'
          f'<path d="M{wx - 20} 1100 Q{wx + 260} 1020 {wx + 520} 1090 T{wx + ww + 20} 1060 L{wx + ww + 20} {wy + wh} L{wx - 20} {wy + wh}Z" fill="#070e22"/></g>')
    for k in range(9):
        tx = wx + 70 + k * 72 + (k % 3) * 8; ty = 1030 + (k % 4) * 22 - k * 3
        s += f'<g class="{p}-tt" opacity="0"><circle cx="{tx}" cy="{ty}" r="26" fill="url(#{p}-fire)" opacity=".85"/><path d="M{tx} {ty + 6} Q{tx - 7} {ty - 8} {tx} {ty - 20} Q{tx + 7} {ty - 8} {tx} {ty + 6}Z" fill="#ffd27a"/></g>'
    s += '</g>'
    s += f'<path d="M{wx + ww / 2} {wy} L{wx + ww / 2} {wy + wh} M{wx} {wy + wh / 2} L{wx + ww} {wy + wh / 2}" stroke="#2a1a10" stroke-width="10"/>' + DARK(.2, "#120804")
    s += mesita_vela("mv", p, 940, 1560, 1.05) + CAMP("pz", p, 200, 1880, 1.7, "back", "calm", "fuego", 1, hat=False)
    html, css, tj = NOMBRE(p, "A LO LEJOS", 300, 128, "#ffd27a", .15, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + tj + FT(f".{p}-tt", {"opacity": 0, "scale": .6, "transformOrigin": "50% 100%"}, {"opacity": 1, "scale": 1, "duration": .3, "stagger": .11, "ease": "power2.out", "immediateRender": False}, .35)
    js += FLK(f".{p}-tt", d, .7, 1.0, .15, 5, .9) + FT("#mv-fl", {"scaleY": .86, "svgOrigin": "940 1330"}, {"scaleY": 1.12, "duration": .18, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .18)), "immediateRender": True}, 0)
    js += PBREATH("pz", d, 3, 1.1) + FT("#pz-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -6, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 43 · «sonar tambores.»: en la colina, a oscuras, suenan los tambores muiscas
def s43():
    p = "s43"; d = DUR[p]
    s = LG(p, "night", 1010, 43, moon_xy=(850, 740, 88), flank=False)
    s += ROW(p, "ra", multitud(p, 1330, 14, 431, .45, "#05080f", "#3a4e9a", "cr", torches=3)) + ROW(p, "rb", multitud(p, 1450, 12, 432, .62, "#05080f", "#3a4e9a", "cr", torches=2))
    s += RINGS_SVG(p, 300, 1650, 3, "#ffe9c0", "wa", 4) + RINGS_SVG(p, 780, 1660, 3, "#ffe9c0", "wb", 4)
    s += '<g class="s43-ta">' + tambor(300, 1790, 2.0) + '</g><g class="s43-tb">' + tambor(780, 1800, 2.2) + '</g>'
    html, css, tj = NOMBRE(p, "SUENAN TAMBORES", 300, 112, "#ffcf6e", .15, d - .45)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -12) + PARAMO_JS(p, d) + tj + CROWD(p, "cr", d, 1.3, .9) + TORCHES(p, d)
    per = .42
    js += FT(".s43-ta", {"scaleY": 1, "scaleX": 1, "svgOrigin": "300 1790"}, {"scaleY": .93, "scaleX": 1.04, "duration": per / 2, "ease": "power2.out", "yoyo": True, "repeat": max(1, int(d / per))}, 0)
    js += FT(".s43-tb", {"scaleY": 1, "scaleX": 1, "svgOrigin": "780 1800"}, {"scaleY": .93, "scaleX": 1.04, "duration": per / 2, "ease": "power2.out", "yoyo": True, "repeat": max(1, int(d / per))}, per / 2)
    js += RINGS_JS(p, 300, 1650, .1, 3, per * 2, 1.4, 5, .55, "wa", 1.0) + RINGS_JS(p, 780, 1660, .3, 3, per * 2, 1.4, 5, .55, "wb", 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 44 · «Y tú… ¿qué le ofrecerías a la laguna?»
def s44():
    p = "s44"; d = DUR[p]
    s = LG(p, "dawn", 1010, 44, sun_xy=(540, 960, 66), stars_n=0) + glowc(p, 540, 1300, 420, "#ffd27a", .6, 1, "gl") + RINGS_SVG(p, 540, 1560, 4, "#ffe9c0", "ring", 3)
    s += f'<g id="{p}-of">{tunjo(540, 1370, 2.2, 0, None)}</g>' + manos_copa("mc", p, 540, 1680, 1.7, "#b9825a", "#7a4e32", 0.0)
    s += estrellitas(p, [(380, 1180, 1.2), (700, 1150, 1.2), (540, 1020, 1.3), (330, 1360, 1.0), (760, 1340, 1.0)], "gt")
    html, css, tj = NOMBRE(p, "¿QUÉ LE OFRECERÍAS?", 300, 100, "#ffcf6e", T(p, 14, 2, -.15), d - .45)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -14) + PARAMO_JS(p, d) + tj + SHIM(p) + RINGS_JS(p, 540, 1560, .2, 4, .6, 2.2, 6, .5, "ring", 2.0) + GLINT(p, "gt", d, .34, .2, .2)
    js += FT(f"#{p}-of", {"y": 20}, {"y": -16, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.6))}, 0) + FT(f".{p}-gl", {"opacity": .3}, {"opacity": .85, "duration": 1.0, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 45 · tarjeta final: insignia + balsa dorada que se aleja + pregunta
def s45():
    p = "s45"; d = DUR[p]
    s = LG(p, "dawn", 1010, 45, sun_xy=(540, 960, 66), stars_n=0) + BADGE(p, 540, 654, .36) + glowc(p, 540, 1500, 420, "#ffd27a", .45, 1, "gl")
    s += MV("bl", balsa("bl", p, 0, 0, 1.0, 1, None, True, False, 9)) + RINGS_SVG(p, 540, 1560, 3, "#ffe9c0", "ring", 3)
    html = (f'<div id="{p}-top"><span>¿QUÉ LE OFRECERÍAS A LA LAGUNA?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Colombia</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 58, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:38px; font-weight:400; letter-spacing:.24em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + PARAMO_JS(p, d) + SHIM(p) + FT("#bl-mv", {"x": 380, "y": 1720}, {"x": 640, "y": 1420, "duration": d - 1.2, "ease": "power1.inOut", "immediateRender": True}, 0) + FT("#bl-sc", {"scale": .62, "svgOrigin": "0 0"}, {"scale": .3, "duration": d - 1.2, "ease": "power1.inOut", "immediateRender": True}, 0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7)
    js += FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += TWINKLE(p, "blc", d) + RINGS_JS(p, 540, 1560, 1.0, 3, .8, 2.4, 6, .5, "ring", 2.0)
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



