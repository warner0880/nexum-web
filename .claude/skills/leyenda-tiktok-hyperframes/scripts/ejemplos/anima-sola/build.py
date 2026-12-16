#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'El Ánima Sola' (9:16, episodio 15, tercero de Venezuela, registro TERROR: ~99 s, con minihistoria; se renderiza en 4K con tools/render.sh).  Uso: python3 tools/build.py [--audio] [--force]"""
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
SCENE_DEF = [("s01",0,0),("s02",0,W(0,5)),("s03",0,W(0,7)),                # gancho: la vela sola · el ánima sola · si no piensas cumplir
             ("s04",1,0),("s05",1,W(1,9)),("s06",1,W(1,15)),("s07",1,W(1,19)),   # Venezuela, purgatorio · un alma que nadie recuerda · una mujer entre llamas · rompiendo sus cadenas
             ("s08",2,0),("s09",2,W(2,4)),("s10",2,W(2,13)),                # sin nombre · cambió su salvación por un amor · la condenó una traición
             ("s11",3,0),("s12",3,W(3,4)),("s13",3,W(3,9)),                 # nadie reza · nadie le enciende una vela · por eso la llaman Sola
             ("s14",4,0),("s15",4,W(4,6)),("s16",4,W(4,13)),                # acuden los desesperados · sin dinero ni amor · a quién más pedirle
             ("s17",5,0),                                                   # ella escucha y concede
             ("s18",6,0),("s19",6,W(6,5)),("s20",6,W(6,8)),                 # el trato es exacto · la vela prometida · el día prometido
             ("s21",7,0),("s22",7,W(7,3)),("s23",7,W(7,9)),("s24",7,W(7,15)),   # si le fallas · se apagan las velas · viento caliente · casa cerrada
             ("s25",8,0),("s26",8,W(8,5)),                                  # arrastrar cadenas · lamento que se acerca
             ("s27",9,0),("s28",9,W(9,5)),("s29",9,W(9,8)),                 # no te mata · algo peor · tan solo como ella
             ("s30",10,0),("s31",10,W(10,3)),("s32",10,W(10,9)),            # MINIHISTORIA · una viuda de Miranda · perder su casa
             ("s33",11,0),("s34",11,W(11,6)),("s35",11,W(11,9)),            # le encendió una vela · Ayúdame · cada lunes
             ("s36",12,0),("s37",12,W(12,3)),                               # la deuda desapareció · cumplió tres años
             ("s38",13,0),("s39",13,W(13,6)),                               # hasta un lunes · una noche no importa
             ("s40",14,0),("s41",14,W(14,4)),("s42",14,W(14,11)),           # las velas se apagaron · la oscuridad, una voz · nadie encendió una vela por mí
             ("s43",15,0),("s44",15,W(15,6)),("s45",15,W(15,10)),           # temblando encendió la suya · ardió hasta el amanecer · no durmió sola
             ("s46",16,0),                                                  # ¿a quién le debes una promesa?
             ("s47",17,0)]                                                  # cierre: Sígueme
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

# =========================================================== AYUDANTES · EP. 15 (El Ánima Sola)
def ANI(i, p, face="front", flip=1, sil=False, eyes_on=False, flames=True, tint=None, tears=True, glow=True, r_glow=380, chains=True):
    """el Ánima Sola dibujada en (0,0) a escala 1 dentro de un envoltorio MV (muévela con MOVE/PLACE)"""
    return MV(i, anima(i, p, 0, 0, 1.0, flip, face, tint, sil, eyes_on, flames, chains, glow, r_glow, tears))

def AFL(i, d, per=.22, ph=0.0, front=True):
    """parpadeo de las llamas del ánima: traseras (-fa/-fb/-fc, base en y=-18) y delanteras (-ga/-gb, base en y=-4)"""
    js = ""
    for k, (idn, pr) in enumerate((("fa", per * 1.25), ("fb", per), ("fc", per * .8))):
        js += FT(f"#{i}-{idn}", {"scaleY": .88, "scaleX": 1.05, "svgOrigin": "0 -18"}, {"scaleY": 1.14, "scaleX": .93, "duration": pr, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / pr)), "immediateRender": True}, round(ph + k * .06, 3))
    if front:
        for k, (idn, pr) in enumerate((("ga", per * .9), ("gb", per * .7))):
            js += FT(f"#{i}-{idn}", {"scaleY": .86, "scaleX": 1.05, "svgOrigin": "0 -4"}, {"scaleY": 1.16, "scaleX": .94, "duration": pr, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / pr)), "immediateRender": True}, round(ph + k * .05, 3))
    return js

def AIDLE(i, d, arms=True, hair=True, per=2.6):
    """el ánima en reposo: respira, el cabello se mece y las cadenas rotas cuelgan y se balancean"""
    js = FT(f"#{i}-chL", {"rotation": -9, "svgOrigin": "-132 -438"}, {"rotation": 9, "duration": per * .45, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * .45)))}, 0)
    js += FT(f"#{i}-chR", {"rotation": 9, "svgOrigin": "132 -438"}, {"rotation": -9, "duration": per * .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * .5)))}, 0)
    if hair: js += FT(f"#{i}-hairb", {"skewX": -2.2, "svgOrigin": "0 -404"}, {"skewX": 2.2, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)
    if arms:
        js += FT(f"#{i}-aL", {"rotation": -2.4, "svgOrigin": "-40 -312"}, {"rotation": 2.4, "duration": per * 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * 1.1)))}, 0)
        js += FT(f"#{i}-aR", {"rotation": 2.4, "svgOrigin": "40 -312"}, {"rotation": -2.4, "duration": per * 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * 1.2)))}, 0)
    return js

def AGLOW(i, d, lo=.7, hi=1.0, per=.5, seed=3): return FLK(f"#{i}-glow", d, lo, hi, per, seed)

def CFLICK(i, d, h=70, seed=2, per=.13):
    """vela de candela(): la llama vibra y el brillo parpadea (llama {i}-fl con base en y=-h-6; brillo {i}-lg)"""
    return (FT(f"#{i}-fl", {"scaleY": .86, "scaleX": 1.06, "svgOrigin": f"0 {-h - 6}"}, {"scaleY": 1.16, "scaleX": .92, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "immediateRender": False}, 0)
            + FLK(f"#{i}-lg", d, .55, 1.0, per, seed))

def COUT(i, t, h=70, smoke=True):
    """la vela se apaga a t: la llama y el brillo caen, sube un hilo de humo"""
    js = TO(f"#{i}-fl", {"opacity": 0, "scaleY": .2, "svgOrigin": f"0 {-h - 6}", "duration": .14, "ease": "power2.in"}, round(t, 3)) + TO(f"#{i}-lg", {"opacity": 0, "duration": .25}, round(t, 3))
    if smoke: js += FT(f"#{i}-sm", {"opacity": 0, "y": 0}, {"opacity": .75, "y": -34, "duration": .45, "ease": "power1.out", "immediateRender": False}, round(t + .05, 3)) + TO(f"#{i}-sm", {"opacity": 0, "y": -90, "duration": 1.0, "ease": "power1.in"}, round(t + .5, 3))
    return js

def CON(i, t, h=70, op=1.0):
    """la vela se enciende a t"""
    return (FT(f"#{i}-fl", {"opacity": 0, "scaleY": .1, "svgOrigin": f"0 {-h - 6}"}, {"opacity": op, "scaleY": 1, "duration": .25, "ease": "back.out(2)", "immediateRender": False}, round(t, 3))
            + FT(f"#{i}-lg", {"opacity": 0}, {"opacity": .9, "duration": .4, "ease": "power1.out", "immediateRender": False}, round(t, 3)))

def TORB(p, d, cls="tb", sp=300, wob=10):
    """remolino: los aros giran (corren las rayas) y tiemblan de lado a lado"""
    return (FT(f".{p}-{cls}", {"strokeDashoffset": 0}, {"strokeDashoffset": -sp, "duration": d, "ease": "none", "stagger": .06}, 0)
            + FT(f".{p}-{cls}", {"x": -wob}, {"x": wob, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .7)), "stagger": .08}, 0))

def VIUDA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """la viuda de Miranda: anciana de luto, pañuelo oscuro y moño canoso"""
    return person(i, p, x, y, s, kind="woman", face=face, state=state, hat=False, skin="#c08f70", hair="#9d9a98", shirt="#2c2832", skirt="#17151d", hairstyle="bun", scarf="#1d1a24", old=True, tint=tint, flip=flip, **kw)

def PURGJS(p, d):
    """movimiento del purgatorio: llamas rastreras que arden y brasas que suben"""
    return (FT(f".{p}-fw", {"scaleY": .8, "scaleX": 1.04, "svgOrigin": "540 1920"}, {"scaleY": 1.2, "scaleX": .94, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5)), "stagger": .07}, 0) + EMBERS(p, d, "emb", 420, 2.4, 70))

def HOTWIND(p, t0, d, n=6, y0=1500, cls="hw", col="#ffb870"):
    """rachas de aire caliente: curvas que cruzan la escena (svg, js)"""
    r = R(7); svg = ""
    for k in range(n):
        yy = y0 - k * 120 + r.randint(-30, 30); x0 = r.randint(-200, 100)
        svg += f'<path class="{p}-{cls}" d="M{x0} {yy} q120 -60 240 0 t240 0 t240 0" stroke="{col}" stroke-width="{5 + k % 3}" fill="none" stroke-linecap="round" opacity="0"/>'
    js = FT(f".{p}-{cls}", {"x": -240, "opacity": 0}, {"x": 520, "opacity": .55, "duration": d, "ease": "power1.inOut", "stagger": .18, "immediateRender": False}, t0)
    js += FT(f".{p}-{cls}", {"opacity": .55}, {"opacity": 0, "duration": d * .4, "ease": "power1.in", "stagger": .18, "immediateRender": False}, t0 + d * .6)
    return svg, js

def BG_VOID(p, seed=2, n=14, y0=1060, y1=1800, pal="dark", top="#020104", bot="#16070a"):
    """vacío oscuro (el lugar donde nadie reza): degradado casi negro con un fondo rojizo muy tenue y unas brasas. Trae defs(p)"""
    return (defs(p, pal) + f'<defs><linearGradient id="{p}-vd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient></defs>'
            + f'<rect width="1080" height="1920" fill="url(#{p}-vd)"/>' + (brasas(p, n, seed, 60, 1020, y0, y1) if n else ""))

def cono_luz(p, cx, y0, y1, w0, w1, col="#fff3c0", op=.55, cls="cn"):
    """haz de luz (la salvación) que cae de y0 a y1 ensanchándose de w0 a w1; clase .{p}-{cls}"""
    return (f'<defs><linearGradient id="{p}-{cls}g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient></defs>'
            f'<path class="{p}-{cls}" d="M{cx - w0 / 2} {y0} L{cx + w0 / 2} {y0} L{cx + w1 / 2} {y1} L{cx - w1 / 2} {y1}Z" fill="url(#{p}-{cls}g)"/>')

def punal(i, x, y, s=1.0, rot=0):
    """puñal de traición: hoja, guarda y empuñadura. Punta en (0,0) apuntando hacia abajo antes de rotar; id {i}"""
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"><path d="M-22 -250 L22 -250 L0 0Z" fill="#c9d3e6"/><path d="M0 -250 L0 0 L22 -250Z" fill="#8a97b0"/>'
            f'<rect x="-70" y="-276" width="140" height="28" rx="8" fill="#6a4a1a"/><rect x="-16" y="-420" width="32" height="150" rx="10" fill="#3a1a12"/><circle cx="0" cy="-430" r="24" fill="#6a4a1a"/></g></g>')

def CHISPAS(p, cx, cy, t0, n=8, r=260, cls="sp", dur=.7, seed=4, col="#ffd27a"):
    """chispas que salen disparadas de (cx,cy) (svg, js). Cada chispa lleva su propia clase .{p}-{cls}{k}"""
    rr = R(seed); svg = ""; js = ""
    for k in range(n):
        a = k / n * 6.283 + rr.uniform(-.3, .3); rad = rr.uniform(.6, 1.0) * r
        svg += f'<circle class="{p}-{cls}{k}" cx="{cx}" cy="{cy}" r="{rr.uniform(5, 11):.1f}" fill="{col}" opacity="0"/>'
        js += FT(f".{p}-{cls}{k}", {"x": 0, "y": 0, "opacity": 0}, {"x": math.cos(a) * rad, "y": math.sin(a) * rad + 40, "opacity": 1, "duration": dur * .5, "ease": "power2.out", "immediateRender": False}, round(t0, 3))
        js += TO(f".{p}-{cls}{k}", {"opacity": 0, "duration": dur * .5, "ease": "power1.in"}, round(t0 + dur * .5, 3))
    return svg, js

def MANO_H(i, x, y, rot, s=1.0, skin="#b07a55", dk="#7a4e32", chain=False):
    """mano horizontal (dedos hacia la derecha si rot=90, hacia la izquierda si rot=-90) dentro de MV: {i}-mv > {i}-sc. Muñeca en (0,0) antes de rotar. chain=True: grillete con cadena rota en la muñeca"""
    rig = f'<g transform="rotate({rot})">' + mano_arriba(0, 0, 1.0, 1, skin, dk) + (f'<ellipse cx="0" cy="-8" rx="70" ry="22" fill="#aeb9cf" stroke="#51586a" stroke-width="5"/><path d="M-66 8 Q-80 60 -52 96 M66 8 Q84 56 56 100" stroke="#aeb9cf" stroke-width="7" fill="none" stroke-dasharray="14 8" stroke-linecap="round"/>' if chain else "") + '</g>'
    return MV(i, rig)

def MESA(x, y, w=700, h=70, col="#3a2412"):
    """mesa/repisa de madera vista de frente: tablero con el borde de luz, y patas cortas. (x,y) = centro del borde superior"""
    return (f'<g><rect x="{x - w / 2}" y="{y}" width="{w}" height="{h}" rx="8" fill="{col}"/><rect x="{x - w / 2}" y="{y}" width="{w}" height="10" rx="5" fill="#fff" opacity=".14"/>'
            f'<rect x="{x - w / 2 + 30}" y="{y + h}" width="26" height="240" fill="{col}"/><rect x="{x + w / 2 - 56}" y="{y + h}" width="26" height="240" fill="{col}"/></g>')

def ojos_fuego(p, cx, cy, s=1.0, gap=260, cls="oj"):
    """dos ojos enormes de brasa en la oscuridad (el ánima mirando). Grupo .{p}-{cls}; las pupilas .{p}-{cls}p laten"""
    g = f'<g class="{p}-{cls}" transform="translate({cx},{cy}) scale({s})">'
    for sx in (-1, 1):
        g += (f'<g transform="translate({sx * gap / 2},0)"><circle r="150" fill="url(#{p}-fire)" opacity=".85"/><path d="M-100 0 Q0 -66 100 0 Q0 56 -100 0Z" fill="#12070a" stroke="#ff7a2a" stroke-width="7"/>'
              f'<circle class="{p}-{cls}p" r="36" fill="#ffd27a"/><ellipse rx="9" ry="30" fill="#1a0806"/></g>')
    return g + '</g>'

def MESITA_ON(i, t, op=1.0):
    """enciende la llama de mesita_vela() (base de la llama en y=-206): arranca oculta con SET en t=0"""
    return (SET(f"#{i}-fl", {"opacity": 0}, 0) + SET(f"#{i}-lg", {"opacity": 0}, 0)
            + FT(f"#{i}-fl", {"opacity": 0, "scaleY": .1, "svgOrigin": "0 -206"}, {"opacity": op, "scaleY": 1, "duration": .3, "ease": "back.out(2)", "immediateRender": False}, round(t, 3))
            + FT(f"#{i}-lg", {"opacity": 0}, {"opacity": .8, "duration": .5, "ease": "power1.out", "immediateRender": False}, round(t, 3)))

def MESITA_OUT(i, t):
    return TO(f"#{i}-fl", {"opacity": 0, "scaleY": .2, "svgOrigin": "0 -206", "duration": .14, "ease": "power2.in"}, round(t, 3)) + TO(f"#{i}-lg", {"opacity": 0, "duration": .3}, round(t, 3))

def ALTAR(p, x=250, y=1600, s=1.0, lit=True, ids=("al1", "al2", "al3")):
    """altar del ánima: mesa baja con la estampa (marco con el ánima pintada) y tres velas (ids al1..al3, h=70, s=1.0). Devuelve el svg; las velas son candela(...)"""
    g = ""
    g += MESA(x, y, 440 * s, 60 * s, "#3a2412")
    g += (f'<g transform="translate({x},{y - 330 * s}) scale({s})"><rect x="-120" y="-150" width="240" height="320" rx="10" fill="#2a1a10"/><rect x="-104" y="-134" width="208" height="288" fill="#1a0a06"/>'
          f'<circle cx="0" cy="40" r="110" fill="url(#{p}-fire)" opacity=".8"/></g>')
    g += anima(f"{ids[0]}p", p, x, y - 200 * s, .26 * s, 1, "front", None, True, True, True, False, False, 0, False)
    for k, i in enumerate(ids):
        g += candela(i, p, x + (k - 1) * 150 * s, y, 1.0 * s, lit, 70, "#efe3c0", True, 190)
    return g
# =========================================================== ESCENAS 1–13 · la vela sola, el ánima en el purgatorio, nadie reza por ella
# ---------------------------------------------------------------- 1 · gancho: una vela sola
def s01():
    p = "s01"; d = DUR[p]
    s = BG_VOID(p, 4, 16, 1060, 1800) + glowc(p, 540, 1330, 560, "#ffb060", .5, 0, "gl")
    s += candela("c1", p, 540, 1600, 2.5, True, 90, "#efe3c0", True, 260)
    html, css = TITLE2(p, "NO LE PROMETAS", "NADA", 292, 112, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.22, 0, 0, 0, -50) + CFLICK("c1", d, 90, 3) + PULSE(f".{p}-gl", d, .6, .7) + EMBERS(p, d, "emb", 380, 2.0, 50) + TIN(f"#{p}-t", .1, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · el ánima sola (silueta entre llamas)
def s02():
    p = "s02"; d = DUR[p]
    s = BG_PURG(p, 5, 1480) + anima("a1", p, 540, 1800, 1.7, 1, "front", None, True, True, True, True, True, 420, False)
    html, css, jn = NOMBRE(p, "ÁNIMA SOLA", 292, 130, "#ffb070", .05, d - .5)
    js = CAM(p, 1.0, 1.28, 0, 0, 0, -70) + PURGJS(p, d) + AFL("a1", d) + AIDLE("a1", d) + AGLOW("a1", d) + GLOW("a1", d, .6, .22) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · si no piensas cumplir (la mano que promete)
def s03():
    p = "s03"; d = DUR[p]
    s = BG_VOID(p, 6, 14, 1060, 1800) + glowc(p, 540, 1100, 520, "#ff7a2a", .45, 0, "gl")
    s += anima("a1", p, 540, 1050, .7, 1, "front", None, True, True, True, True, True, 330, False)
    s += mano_arriba(540, 1870, 1.9, 1, "#b07a55", "#7a4e32") + candela("c1", p, 540, 1380, 1.7, True, 80, "#efe3c0", True, 200)
    html, css, jn = NOMBRE(p, "SI NO CUMPLES…", 292, 112, "#ff8a50", max(.6, T(p, 0, 7, -.1)), d - .5)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -30) + AFL("a1", d) + AIDLE("a1", d) + CFLICK("c1", d, 80, 5) + PULSE(f".{p}-gl", d, .55, .7) + EMBERS(p, d, "emb", 320, 2.0, 40) + jn
    js += FT("#a1-eg", {"opacity": .3}, {"opacity": 1, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .8))}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · en Venezuela cuentan…
def s04():
    p = "s04"; d = DUR[p]
    s = BG_LLANO(p, 4, 1260, (900, 800, 80), palms=((110, .9), (990, 1.05), (350, .5))) + glowc(p, 540, 1250, 640, "#ff6a2a", .38, 0, "hz")
    s += rancho(p, 300, 1330, .62, True) + rancho(p, 760, 1300, .45, False) + scrim(p, 760, 1100, .3, "#060912")
    html, css, jn = NOMBRE(p, "VENEZUELA", 292, 150, "#ffe08a", max(.6, T(p, 1, 1, -.1)), d - .55)
    js = CAM(p, 1.0, 1.18, 0, -20, 0, -30) + LLJS(p, d) + PULSE(f".{p}-hz", d, .6, .9) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · un alma que nadie recuerda
def s05():
    p = "s05"; d = DUR[p]
    s = BG_VOID(p, 8, 18, 1060, 1800) + glowc(p, 540, 1460, 420, "#9fc4ff", .35, 0, "gl")
    s += alma("al", p, 540, 1560, 2.2, "#cfe4ff")
    html, css, jn = NOMBRE(p, "NADIE LA RECUERDA", 292, 104, "#cfe4ff", T(p, 1, 12, -.15), None)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -40) + FLOATBOB("al", d, 18, 2.4) + FT("#al-halo", {"opacity": .6}, {"opacity": 1, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.1))}, 0) + PULSE(f".{p}-gl", d, .6, .9) + EMBERS(p, d, "emb", 300, 2.2, 40) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · una mujer entre llamas
def s06():
    p = "s06"; d = DUR[p]
    s = BG_PURG(p, 6, 1500) + anima("a1", p, 540, 1760, 1.35, 1, "front", None, False, False, True, True, True, 420, True)
    js = CAM(p, 1.0, 1.24, 0, 0, 0, -60) + PURGJS(p, d) + AFL("a1", d) + AIDLE("a1", d) + AGLOW("a1", d) + BLINK("a1", [.9], 0, -380)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · rompiendo sus cadenas
def s07():
    p = "s07"; d = DUR[p]
    s = BG_PURG(p, 7, 1500) + anima("a1", p, 540, 1560, 2.4, 1, "front", None, False, False, True, True, True, 420, False)
    sk, sj = CHISPAS(p, 288, 700, T(p, 1, 20, -.3), 9, 300, "spL", .8, 3) ; sk2, sj2 = CHISPAS(p, 792, 700, T(p, 1, 20, -.3), 9, 300, "spR", .8, 5)
    s += sk + sk2 + glowc(p, 288, 700, 150, "#ffe08a", 0, 0, "fl1") + glowc(p, 792, 700, 150, "#ffe08a", 0, 0, "fl2")
    t = T(p, 1, 20, -.3)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + PURGJS(p, d) + AFL("a1", d) + AGLOW("a1", d) + sj + sj2
    js += FT("#a1-aL", {"rotation": -2, "svgOrigin": "-40 -312"}, {"rotation": 2, "duration": .06, "ease": "none", "yoyo": True, "repeat": 14}, .1) + FT("#a1-aR", {"rotation": 2, "svgOrigin": "40 -312"}, {"rotation": -2, "duration": .06, "ease": "none", "yoyo": True, "repeat": 14}, .1)
    js += TO("#a1-chL", {"y": 260, "x": -70, "rotation": 60, "opacity": 0, "svgOrigin": "-132 -438", "duration": .9, "ease": "power2.in"}, round(t, 3)) + TO("#a1-chR", {"y": 260, "x": 70, "rotation": -60, "opacity": 0, "svgOrigin": "132 -438", "duration": .9, "ease": "power2.in"}, round(t + .08, 3))
    js += FT(f".{p}-fl1", {"opacity": 0}, {"opacity": .9, "duration": .1, "yoyo": True, "repeat": 1, "immediateRender": False}, round(t, 3)) + FT(f".{p}-fl2", {"opacity": 0}, {"opacity": .9, "duration": .1, "yoyo": True, "repeat": 1, "immediateRender": False}, round(t + .08, 3)) + SHAKE(p, round(t, 3), 10, 6, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · nadie sabe su nombre
def s08():
    p = "s08"; d = DUR[p]
    s = BG_PURG(p, 8, 1560) + tumba_cruz(540, 1640, 2.6, "#5a3a22") + '<rect x="456" y="1330" width="168" height="108" rx="10" fill="#d9c9a0" opacity=".85"/><text x="540" y="1410" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="84" fill="#4a3220">?</text>'
    s += "".join(f'<text class="{p}-q" x="{300 + k * 230}" y="1000" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="{150 + k * 30}" fill="#ffcf6e" stroke="#2a1008" stroke-width="6" paint-order="stroke" opacity="0">?</text>' for k in range(3))
    html, css, jn = NOMBRE(p, "SIN NOMBRE", 292, 140, "#ffcf6e", T(p, 2, 1, -.15), d - .5)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + PURGJS(p, d) + FLOATUP(f".{p}-q", .3, -420, 0, 2.2, .35, 8, (.6, 1.05)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 9 · cambió su salvación por un amor
def s09():
    p = "s09"; d = DUR[p]
    s = BG_VOID(p, 9, 12, 1060, 1800, "dark", "#04030a", "#160610") + cono_luz(p, 380, 0, 1500, 260, 760, "#fff3c0", .6, "cn")
    s += glowc(p, 700, 1100, 420, "#ff6a86", .5, 0, "hg") + f'<g id="{p}-ht">' + corazon(700, 1100, 3.4, "#ff6a86", None, 0) + '</g>'
    s += anima("a1", p, 380, 1760, 1.2, 1, "front", None, False, False, True, True, True, 360, True)
    html, css, jn = NOMBRE(p, "UN AMOR", 292, 150, "#ff9ab0", T(p, 2, 10, -.1), None)
    js = CAM(p, 1.0, 1.14, 0, -20, 0, -30) + AFL("a1", d) + AIDLE("a1", d) + jn
    js += FT(f".{p}-cn", {"opacity": 1}, {"opacity": .12, "duration": d * .9, "ease": "sine.inOut"}, 0) + FT(f"#{p}-ht", {"scale": .6, "svgOrigin": "700 1100"}, {"scale": 1.12, "duration": d * .9, "ease": "sine.inOut"}, 0)
    js += FT(f".{p}-hg", {"opacity": .3}, {"opacity": .9, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .6))}, 0) + EMBERS(p, d, "emb", 300, 2.0, 40)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 10 · la condenó una traición
def s10():
    p = "s10"; d = DUR[p]
    s = BG_VOID(p, 10, 12, 1060, 1800, "dark", "#0a0204", "#240608") + glowc(p, 540, 1250, 520, "#c8201a", .5, 0, "hg")
    s += corazon_roto("hr1", 540, 1300, 2.6, "#e84a66") + punal("pn", 540, 1230, 1.25, 0) + f'<rect id="{p}-fl" width="1080" height="1920" fill="#c8201a" opacity="0"/>'
    html, css, jn = NOMBRE(p, "UNA TRAICIÓN", 292, 126, "#ff8a8a", T(p, 2, 17, -.15), None)
    t = round(max(.6, T(p, 2, 17, -.4)), 3)
    js = CAM(p, 1.0, 1.15, 0, 0, 0, -30) + jn + PULSE(f".{p}-hg", d, .6, .5)
    js += FT("#pn", {"y": -520, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .35, "ease": "power3.in", "immediateRender": False}, t - .35)
    js += FT("#hr1-hl", {"x": 0, "rotation": 0, "svgOrigin": "0 90"}, {"x": -44, "rotation": -11, "duration": .5, "ease": "power2.out", "immediateRender": False}, t) + FT("#hr1-hr", {"x": 0, "rotation": 0, "svgOrigin": "0 90"}, {"x": 44, "rotation": 11, "duration": .5, "ease": "power2.out", "immediateRender": False}, t)
    js += FT(f"#{p}-fl", {"opacity": 0}, {"opacity": .4, "duration": .06, "yoyo": True, "repeat": 1, "immediateRender": False}, t) + SHAKE(p, t, 12, 6, .05)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · nadie reza por ella
def s11():
    p = "s11"; d = DUR[p]
    s = BG_LLANO(p, 11, 1250, (870, 760, 78), palms=((90, .8), (1000, .9), (300, .4)), stars_n=90) + fog(p, [1330, 1500], .26, "#9fb4d8")
    s += tumba_cruz(250, 1500, 1.5, "#4a3a2a") + tumba_cruz(560, 1420, 1.1, "#4a3a2a") + tumba_cruz(860, 1560, 1.8, "#4a3a2a")
    s += candela("c1", p, 360, 1650, 1.0, False, 60, "#cfc7aa", False) + candela("c2", p, 700, 1700, 1.2, False, 60, "#cfc7aa", False) + candela("c3", p, 980, 1750, 1.0, False, 60, "#cfc7aa", False)
    html, css, jn = NOMBRE(p, "NADIE REZA", 292, 150, "#cfd9ee", .55, d - .5)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + LLJS(p, d) + jn + FOG(p, 120) + FT("#c1-sm", {"opacity": 0, "y": 0}, {"opacity": .55, "y": -24, "duration": 1.4, "ease": "power1.out"}, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 12 · nadie le enciende una vela
def s12():
    p = "s12"; d = DUR[p]
    s = BG_VOID(p, 12, 10, 1060, 1800) + glowc(p, 540, 1350, 380, "#7a8cb8", .22, 0, "gl")
    s += candela("c1", p, 540, 1640, 2.8, False, 90, "#cfc7aa", False)
    html, css, jn = NOMBRE(p, "NI UNA VELA", 292, 140, "#cfd9ee", .6, None)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -40) + jn + PULSE(f".{p}-gl", d, .5, 1.1) + FT("#c1-sm", {"opacity": 0, "y": 0}, {"opacity": .6, "y": -22, "duration": 1.4, "ease": "power1.out"}, .2) + EMBERS(p, d, "emb", 220, 2.6, 30)
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 13–24 · Sola, los desesperados, el trato, si le fallas
# ---------------------------------------------------------------- 13 · por eso la llaman Sola
def s13():
    p = "s13"; d = DUR[p]
    s = BG_VOID(p, 13, 10, 1060, 1800) + glowc(p, 540, 1480, 480, "#ff7a2a", .35, 0, "gl")
    s += anima("a1", p, 540, 1700, .85, 1, "front", None, True, True, True, True, True, 320, False)
    html, css, jn = NOMBRE(p, "SOLA", 300, 280, "#ffcf6e", max(.45, T(p, 3, 13, -.4)), None)
    js = CAM(p, 1.34, 1.0, 0, 0, 0, 0, "power1.out") + AFL("a1", d) + AIDLE("a1", d) + AGLOW("a1", d) + PULSE(f".{p}-gl", d, .5, .8) + EMBERS(p, d, "emb", 300, 2.2, 40) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · a ella acuden los desesperados
def s14():
    p = "s14"; d = DUR[p]
    s = BG_LLANO(p, 14, 1230, (180, 780, 70), palms=((1000, 1.0), (300, .5), (700, .4)), stars_n=100) + glowc(p, 760, 1230, 760, "#ff6a2a", .5, 0, "hz")
    s += peregrinos(p, 1700, 6, 5, 2.0, "#08080f", "#ff9a3a", "pl", -30, 1110, .15, 1, False)
    html, css, jn = NOMBRE(p, "LOS DESESPERADOS", 292, 100, "#ffcf9a", .5, d - .5)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + LLJS(p, d) + PEREGJS(p, d, "pl", 1.3, 1.0, 7) + PULSE(f".{p}-hz", d, .6, .8) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 15 · sin dinero, ni amor
def s15():
    p = "s15"; d = DUR[p]
    s = BG_VOID(p, 15, 8, 1060, 1800, "dark", "#050309", "#160a0c") + glowc(p, 540, 1380, 560, "#ff8a40", .28, 0, "gl")
    s += bolsa_monedas(300, 1480, 3.0, 0) + corazon(790, 1330, 3.6, "#e84a66", None, 0)
    s += "".join(moneda(300 + (k - 1) * 40, 1400, 1.6, k * 20, f"{p}-cn") for k in range(3))
    s += ('<g transform="translate(300,1400)"><path class="%s-x1" pathLength="100" d="M-110 -110 L110 110" stroke="#d3261a" stroke-width="26" stroke-linecap="round" fill="none" stroke-dasharray="100" stroke-dashoffset="100"/>'
          '<path class="%s-x1" pathLength="100" d="M110 -110 L-110 110" stroke="#d3261a" stroke-width="26" stroke-linecap="round" fill="none" stroke-dasharray="100" stroke-dashoffset="100"/></g>' % (p, p))
    s += ('<g transform="translate(790,1330)"><path class="%s-x2" pathLength="100" d="M-120 -120 L120 120" stroke="#d3261a" stroke-width="28" stroke-linecap="round" fill="none" stroke-dasharray="100" stroke-dashoffset="100"/>'
          '<path class="%s-x2" pathLength="100" d="M120 -120 L-120 120" stroke="#d3261a" stroke-width="28" stroke-linecap="round" fill="none" stroke-dasharray="100" stroke-dashoffset="100"/></g>' % (p, p))
    html, css, jn = NOMBRE(p, "NI DINERO NI AMOR", 292, 96, "#ffb8a0", .5, d - .5)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + PULSE(f".{p}-gl", d, .55, .8) + jn
    js += FT(f".{p}-cn", {"y": 0, "opacity": 1}, {"y": 760, "opacity": 0, "duration": 1.2, "ease": "power2.in", "stagger": .18, "immediateRender": False}, round(T(p, 4, 10, -.3), 3))
    js += FT(f".{p}-x1", {"strokeDashoffset": 100}, {"strokeDashoffset": 0, "duration": .22, "ease": "power2.out", "stagger": .18, "immediateRender": False}, round(T(p, 4, 10, .1), 3))
    js += FT(f".{p}-x2", {"strokeDashoffset": 100}, {"strokeDashoffset": 0, "duration": .22, "ease": "power2.out", "stagger": .18, "immediateRender": False}, round(T(p, 4, 12, .1), 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 16 · a quién más pedirle
def s16():
    p = "s16"; d = DUR[p]
    s = defs(p, "dark") + cuarto(p, "#2a1a12", "#140a06", "#0a0f22", (780, 480, 220, 300)) + glowc(p, 880, 640, 340, "#ff7a2a", .35, 1, "wg")
    s += anima("a1", p, 890, 770, .45, 1, "front", None, True, True, True, False, True, 260, False) + '<rect x="764" y="464" width="252" height="332" fill="none" stroke="#2a1a10" stroke-width="16"/>'
    s += glowc(p, 720, 1700, 360, "#ffb060", .55, 2, "cg") + candela("c1", p, 720, 1740, 1.5, True, 80, "#efe3c0", True, 220)
    s += man("m1", p, 380, 1730, 1.7, "side", "scared", None, True, "#8a7a5a", "#2a2018") + DARK(.28, "#000")
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -30) + CFLICK("c1", d, 80, 4) + PULSE(f".{p}-cg", d, .6, .7) + PULSE(f".{p}-wg", d, .4, 1.0) + ARMS("m1", -62, -78) + IDLE("m1", d, 2.2, 1.4) + PBREATH("m1", d, 4) + BLINK("m1", [.8, 1.7]) + GLOW("a1", d, .5, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · ella escucha y concede
def s17():
    p = "s17"; d = DUR[p]
    s = BG_PURG(p, 17, 1500) + glowc(p, 540, 860, 560, "#ffd27a", .3, 0, "gd") + anima("a1", p, 540, 1650, 2.6, 1, "front", None, False, True, True, True, True, 520, False)
    s += f'<rect id="{p}-gf" width="1080" height="1920" fill="#ffd98a" opacity="0"/>'
    t = round(max(.7, T(p, 5, 3, -.1)), 3)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -40) + PURGJS(p, d) + AFL("a1", d) + AIDLE("a1", d) + AGLOW("a1", d) + BLINK("a1", [1.1], 0, -380)
    js += FT("#a1-head", {"rotation": 0, "svgOrigin": "0 -340"}, {"rotation": 7, "duration": .9, "ease": "sine.inOut"}, .2)
    js += FT(f"#{p}-gf", {"opacity": 0}, {"opacity": .35, "duration": .15, "yoyo": True, "repeat": 1, "immediateRender": False}, t) + FT(f".{p}-gd", {"opacity": .3}, {"opacity": 1, "duration": .5, "ease": "sine.out", "immediateRender": False}, t)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · el trato es exacto
def s18():
    p = "s18"; d = DUR[p]
    s = BG_VOID(p, 18, 10, 1060, 1800, "dark", "#04030a", "#14060a") + glowc(p, 540, 1350, 340, "#ffd27a", 0, 0, "gm")
    s += MANO_H("h1", 0, 0, 90, 1.5, "#b07a55", "#7a4e32", False) + MANO_H("h2", 0, 0, -90, 1.5, "#cfc4d6", "#8a7a96", True)
    sk, sj = CHISPAS(p, 540, 1350, 1.75, 10, 260, "sp", .8, 6)
    s += sk
    html, css, jn = NOMBRE(p, "EL TRATO", 292, 160, "#ffcf6e", max(.5, T(p, 6, 2, -.3)), d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + MOVE("h1", -330, -52, .1, 1.75, 1350, 1350, 1.5, 1.5, "power2.out") + MOVE("h2", 1410, 1132, .1, 1.75, 1350, 1350, 1.5, 1.5, "power2.out") + jn + sj
    js += FT(f".{p}-gm", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power2.out", "immediateRender": False}, 1.75) + SHAKE(p, 1.75, 8, 4, .05)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 19 · la vela prometida
def s19():
    p = "s19"; d = DUR[p]
    s = BG_VOID(p, 19, 14, 1060, 1800, "dark", "#050309", "#170a08") + glowc(p, 540, 1300, 620, "#ffb060", .55, 0, "gl")
    s += candela("c1", p, 540, 1600, 2.6, True, 100, "#efe3c0", True, 300)
    html, css, jn = NOMBRE(p, "LA VELA", 292, 170, "#ffd27a", .4, d - .5)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, -40) + CFLICK("c1", d, 100, 6) + PULSE(f".{p}-gl", d, .65, .7) + EMBERS(p, d, "emb", 360, 2.0, 50) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · el día prometido
def s20():
    p = "s20"; d = DUR[p]
    s = BG_VOID(p, 20, 8, 1060, 1800, "dark", "#050309", "#170a08") + glowc(p, 540, 1380, 560, "#ffb060", .3, 0, "gl")
    s += calendario("cl", 540, 700, .94, (0, 0)) + candela("c1", p, 540, 1700, 1.3, True, 80, "#efe3c0", True, 220)
    html, css, jn = NOMBRE(p, "EL DÍA PROMETIDO", 292, 104, "#ffd27a", .5, None)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + CFLICK("c1", d, 80, 7) + PULSE(f".{p}-gl", d, .6, .8) + jn
    js += FT("#cl-ci", {"strokeDashoffset": 196}, {"strokeDashoffset": 0, "duration": .5, "ease": "power2.out", "immediateRender": False}, round(max(.4, T(p, 6, 9, -.1)), 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · si le fallas
def s21():
    p = "s21"; d = DUR[p]
    s = BG_PURG(p, 21, 1500) + anima("a1", p, 540, 1650, 2.6, 1, "front", None, False, True, True, True, True, 560, False)
    rs, rj = RED_FLASH(p, .05, .6, .5)
    js = CAM(p, 1.0, 1.26, 0, 0, 0, -50) + PURGJS(p, d) + AIDLE("a1", d) + AGLOW("a1", d, .8, 1.0, .25) + rj + SHAKE(p, .05, 14, 8, .05)
    js += FT("#a1-fa", {"scaleY": 1.0, "scaleX": 1.0, "svgOrigin": "0 -18"}, {"scaleY": 1.28, "scaleX": 1.1, "duration": .5, "ease": "power2.out", "immediateRender": False}, .05)
    js += FT("#a1-fb", {"scaleY": 1.0, "svgOrigin": "0 -18"}, {"scaleY": 1.24, "duration": .5, "ease": "power2.out", "immediateRender": False}, .08)
    return wrap(p, s + rs, js)

# ---------------------------------------------------------------- 22 · primero se apagan las velas solas
def s22():
    p = "s22"; d = DUR[p]
    s = defs(p, "dark") + cuarto(p, "#2a1a12", "#140a06", "#0a0f22", (780, 460, 220, 300)) + MESA(540, 1560, 800, 70)
    s += glowc(p, 540, 1380, 700, "#ffb060", .45, 0, "gl")
    s += "".join(candela(f"c{k + 1}", p, 540 + (k - 1) * 250, 1560, 1.6, True, 80, "#efe3c0", True, 230) for k in range(3))
    s += f'<rect id="{p}-dk" width="1080" height="1920" fill="#000" opacity="0"/>'
    html, css, jn = NOMBRE(p, "SE APAGAN LAS VELAS", 292, 90, "#ffcf9a", .15, d - .5)
    t0 = round(max(.5, T(p, 7, 5, .1)), 3)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + jn + PULSE(f".{p}-gl", d, .6, .6)
    for k in range(3): js += CFLICK(f"c{k + 1}", d, 80, 3 + k) + COUT(f"c{k + 1}", t0 + k * .55, 80)
    js += FT(f".{p}-gl", {"opacity": .45}, {"opacity": 0, "duration": 1.6, "ease": "power1.in", "immediateRender": False}, t0 + .4) + FT(f"#{p}-dk", {"opacity": 0}, {"opacity": .55, "duration": 1.4, "ease": "power1.in", "immediateRender": False}, t0 + .6)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 23 · un viento caliente da vueltas
def s23():
    p = "s23"; d = DUR[p]
    hs, hj = HOTWIND(p, 0, d, 6, 1500, "hw", "#ffb870")
    s = defs(p, "dark") + cuarto(p, "#241610", "#120a06", "#0a0f22", (780, 440, 220, 300)) + glowc(p, 540, 1500, 640, "#ff6a2a", .4, 0, "gl")
    s += torbellino(p, 540, 1740, 1.9, 8, "tb", "#ff9a3a", "#ffe0a8") + hs + MESA(160, 1560, 300, 60)
    html, css, jn = NOMBRE(p, "VIENTO CALIENTE", 292, 124, "#ffb070", .15, None)
    js = CAM(p, 1.0, 1.18, 0, 0, 0, -40) + TORB(p, d, "tb", 360, 14) + hj + PULSE(f".{p}-gl", d, .5, .5) + SHAKE(p, .2, 10, 6, .05) + SHAKE(p, 1.4, 8, 6, .05) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · en la casa cerrada
def s24():
    p = "s24"; d = DUR[p]
    s = BG_LLANO(p, 24, 1260, (880, 720, 70), palms=((100, .9), (1000, 1.0), (330, .5)), stars_n=100) + finca("fz", p, 540, 1560, 1.7, False, "#d8c8a8", "#6a3a2a", "#3a5470", "#3a2412", 3, "#ff8a30")
    s += glowc(p, 540, 1380, 420, "#ff7a2a", .5, 0, "gl") + scrim(p, 780, 1100, .3, "#05070f")
    html, css, jn = NOMBRE(p, "CASA CERRADA", 292, 130, "#ffb070", .55, None)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + LLJS(p, d) + jn + SHAKE(p, .15, 9, 10, .05) + PULSE(f".{p}-gl", d, .4, .35)
    js += SET("#fz-win0", {"fill": "#ff7a2a"}, 0) + SET("#fz-win1", {"fill": "#ff7a2a"}, 0) + FLK("#fz-win0", d, .35, 1.0, .1, 2) + FLK("#fz-win1", d, .35, 1.0, .1, 5)
    js += FT("#fz-spill", {"opacity": 0}, {"opacity": .7, "duration": .3}, 0) + FLK("#fz-spill", d, .3, .8, .12, 8)
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 25–37 · cadenas, lamento, «algo peor» · MINIHISTORIA: la viuda de Miranda (luz ámbar)
# ---------------------------------------------------------------- 25 · se oye arrastrar cadenas
def s25():
    p = "s25"; d = DUR[p]
    s = defs(p, "dark") + cuarto(p, "#1c120e", "#0c0705", "#0a0f22", (780, 440, 220, 300)) + glowc(p, 120, 1560, 480, "#ff7a2a", .32, 0, "gl")
    s += cadena_suelo(p, -420, 1540, 1500, 1610, 30, 34, 19, 9, 64)
    k1, j1 = CHISPAS(p, 300, 1590, .35, 7, 200, "spa", .6, 3); k2, j2 = CHISPAS(p, 380, 1600, 1.25, 7, 200, "spb", .6, 8)
    s += k1 + k2 + DARK(.2)
    html, css, jn = NOMBRE(p, "ARRASTRAR CADENAS", 292, 98, "#ffb070", .55, d - .5)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + FT(f".{p}-chain", {"x": 260, "y": 0}, {"x": -260, "y": 6, "duration": d, "ease": "none"}, 0) + SHAKE(p, .35, 7, 6, .05) + SHAKE(p, 1.25, 7, 6, .05) + FLK(f".{p}-gl", d, .5, 1.0, .18, 3) + j1 + j2 + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · un lamento de mujer que se acerca
def s26():
    p = "s26"; d = DUR[p]
    w1, j1 = WAVES(p, 540, 1280, .2, 4, 1, "wvR", "#ffb070", 6, .6, 2.2, 6, .6, 60, 60); w2, j2 = WAVES(p, 540, 1280, .2, 4, -1, "wvL", "#ffb070", 6, .6, 2.2, 6, .6, 60, 60)
    s = defs(p, "dark") + cuarto(p, "#1c120e", "#0c0705", "#0a0f22", (780, 440, 220, 300)) + glowc(p, 540, 1200, 460, "#ff6a2a", .5, 0, "gl")
    s += '<rect x="372" y="700" width="336" height="740" rx="10" fill="#2a1810"/><rect x="392" y="720" width="296" height="720" fill="#150806"/>' + glowc(p, 540, 1260, 260, "#ff8a30", .7, 1, "dg")
    s += MV("a1", anima("a1", p, 0, 0, 1.0, 1, "front", None, True, True, True, True, True, 360, False)) + w1 + w2 + DARK(.15)
    html, css, jn = NOMBRE(p, "LAMENTO DE MUJER", 292, 100, "#ffb070", .55, None)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + MOVE("a1", 540, 540, .05, d, 1440, 1790, .42, 1.45, "power2.in") + AFL("a1", d) + AGLOW("a1", d) + GLOW("a1", d, .6, .2) + FLK(f".{p}-gl", d, .5, 1.0, .15, 5) + j1 + j2 + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · dicen que no te mata
def s27():
    p = "s27"; d = DUR[p]
    s = defs(p, "dark") + cuarto(p, "#1c120e", "#0c0705", "#0a0f22", (780, 440, 220, 300)) + glowc(p, 540, 1000, 600, "#ff6a2a", .38, 0, "gl")
    s += anima("a1", p, 540, 1480, 1.9, 1, "front", None, True, True, True, True, True, 460, False) + man("m1", p, 540, 1740, 1.7, "front", "scared", None, True, "#8a7a5a", "#2a2018") + DARK(.18)
    html, css, jn = NOMBRE(p, "NO TE MATA", 292, 150, "#ffb070", max(.15, T(p, 9, 2, -.1)), d - .5)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -40) + AFL("a1", d) + AIDLE("a1", d) + AGLOW("a1", d) + GLOW("a1", d, .6, .2) + IDLE("m1", d, 2.2, 1.0) + BLINK("m1", [.8, 1.6]) + PBREATH("m1", d, 4, .8) + FLK(f".{p}-gl", d, .5, 1.0, .16, 7) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · hace algo peor
def s28():
    p = "s28"; d = DUR[p]
    s = BG_VOID(p, 28, 10, 1060, 1800, "dark", "#030104", "#120406") + ojos_fuego(p, 540, 760, 1.35, 270, "oj")
    html, css, jn = NOMBRE(p, "ALGO PEOR", 292, 150, "#ff8a50", .1, d - .5)
    js = CAM(p, 1.0, 1.2, 0, 0, 0, 0) + jn + FT(f".{p}-ojp", {"scale": 1, "svgOrigin": "0 0"}, {"scale": 1.25, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0) + FT(f".{p}-oj", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power2.out"}, .05) + EMBERS(p, d, "emb", 300, 2.0, 40)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · te deja tan solo como ella
def s29():
    p = "s29"; d = DUR[p]
    s = BG_VOID(p, 29, 10, 1060, 1800, "dark", "#040208", "#12060a") + glowc(p, 790, 1450, 380, "#ff7a2a", .3, 0, "gl") + glowc(p, 290, 1500, 340, "#9fb4d8", .22, 1, "gm")
    s += f'<g id="{p}-gh">' + anima("a1", p, 790, 1640, 1.1, 1, "front", None, False, False, True, True, True, 360, True) + '</g>'
    s += man("m1", p, 290, 1700, 1.5, "front", "sad", None, True, "#8a7a5a", "#2a2018")
    html, css, jn = NOMBRE(p, "TAN SOLO", 292, 160, "#cfd9ee", max(.2, T(p, 9, 10, -.1)), None)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + AFL("a1", d) + AIDLE("a1", d) + IDLE("m1", d, 1.8, 2.4) + PBREATH("m1", d, 3, 1.1) + BLINK("m1", [.9, 2.0]) + jn + FLK(f".{p}-gl", d, .5, 1.0, .16, 9)
    js += FT(f"#{p}-gh", {"opacity": 1}, {"opacity": .18, "duration": d * .85, "ease": "sine.inOut"}, .3) + EMBERS(p, d, "emb", 260, 2.4, 30)
    return wrap(p, s, js, html, css)

# =============================================================== MINIHISTORIA (luz ámbar)
# ---------------------------------------------------------------- 30 · tarjeta MINIHISTORIA
def s30():
    p = "s30"; d = DUR[p]
    s = BG_AMB(p, 30, (900, 760, 70), horizon=1250) + DARK(.18) + glowc(p, 540, 1300, 420, "#ffcf7a", .5, 1, "gl")
    s += RINGS_SVG(p, 540, 1380, 3, "#ffe0a0", "ring", 3) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LLJS(p, d) + FIRE(p, 10, d) + RINGS_JS(p, 540, 1380, .15, 3, .3, 1.0, 5, .5, "ring", 1.8)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "power2.out"}, .08)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .35, "ease": "back.out(1.5)"}, .04) + TO(f"#{p}-title", {"opacity": 0, "duration": .2}, round(d - .22, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · una viuda de un pueblo de Miranda
def s31():
    p = "s31"; d = DUR[p]
    s = BG_AMB(p, 31, (880, 800, 70), palms=((100, .9), (990, 1.0), (330, .45)), horizon=1260) + finca("fz", p, 700, 1480, 1.25, True, "#e4d4b2", "#7a3a22", "#4a6480", "#4a2e1c", 3, "#ffb347")
    s += VIUDA("v1", p, 250, 1740, 1.6, "side", "sad", "amber")
    html, css, jn = NOMBRE(p, "MIRANDA", 292, 150, "#ffd27a", max(.55, T(p, 10, 8, -.1)), None)
    js = CAM(p, 1.0, 1.14, 0, -20, 0, -30) + LLJS(p, d) + FIRE(p, 10, d) + IDLE("v1", d, 1.6, 2.6) + PBREATH("v1", d, 3) + BLINK("v1", [1.0, 2.0]) + jn + FLK("#fz-in", d, .5, 1.0, .15, 4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 32 · iba a perder su casa por una deuda
def s32():
    p = "s32"; d = DUR[p]
    s = BG_VOID(p, 32, 8, 1060, 1800, "amber", "#1a0c08", "#2a140a") + glowc(p, 540, 760, 620, "#ffb347", .4, 0, "gl")
    s += papel_deuda("pd", 540, 720, 1.4, -4) + VIUDA("v1", p, 540, 1760, 1.5, "front", "scared", "amber")
    t = round(max(.3, T(p, 10, 15, -.25)), 3)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + IDLE("v1", d, 2.0, 1.2) + PBREATH("v1", d, 3, .8) + BLINK("v1", [.9, 1.9]) + FLK(f".{p}-gl", d, .55, 1.0, .16, 6)
    js += FT("#pd-st", {"opacity": 0, "scale": 2.6, "svgOrigin": "20 80"}, {"opacity": 1, "scale": 1, "duration": .22, "ease": "power3.in", "immediateRender": False}, t) + SHAKE(p, t + .2, 10, 5, .05)
    js += FT("#pd", {"y": -300, "opacity": 0, "rotation": -10, "svgOrigin": "0 0"}, {"y": 0, "opacity": 1, "rotation": 0, "duration": .5, "ease": "back.out(1.4)", "immediateRender": False}, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 33 · le encendió una vela al ánima
def s33():
    p = "s33"; d = DUR[p]
    s = defs(p, "amber") + cuarto(p, "#4a2e1c", "#2a1a10", "#1a1430", (780, 460, 220, 300)) + glowc(p, 700, 1380, 500, "#ffb347", .3, 0, "gl")
    s += ALTAR(p, 700, 1560, 1.15, False, ("al1", "al2", "al3")) + VIUDA("v1", p, 280, 1720, 1.7, "side", "sad", "amber") + WARM(.1)
    t = round(max(.4, T(p, 11, 1, -.1)), 3)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + FLK(f".{p}-gl", d, .5, 1.0, .18, 3) + IDLE("v1", d, 1.6, 2.2) + PBREATH("v1", d, 3, 1.0) + BLINK("v1", [1.0, 2.0]) + ARMS("v1", 8, -70)
    js += SET("#al2-fl", {"opacity": 0}, 0) + SET("#al2-lg", {"opacity": 0}, 0) + CON("al2", t, 70, 1.0) + CFLICK("al2", d, 70, 5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · «Ayúdame,
def s34():
    p = "s34"; d = DUR[p]
    s = BG_VOID(p, 34, 8, 1060, 1800, "amber", "#1a0c08", "#2a140a") + glowc(p, 540, 1500, 560, "#ffb347", .5, 0, "gl")
    s += VIUDA("v1", p, 540, 1860, 2.2, "front", "sad", "amber") + candela("c1", p, 540, 1900, 1.8, True, 80, "#efe3c0", True, 240)
    html, css, jn = NOMBRE(p, "AYÚDAME", 292, 170, "#ffd27a", .12, d - .5)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + IDLE("v1", d, 1.4, 1.8) + PBREATH("v1", d, 3, 1.0) + BLINK("v1", [.9]) + CFLICK("c1", d, 80, 5) + FLK(f".{p}-gl", d, .55, 1.0, .16, 8) + jn + EMBERS(p, d, "emb", 280, 2.2, 30)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · y cada lunes te enciendo otra
def s35():
    p = "s35"; d = DUR[p]
    s = BG_VOID(p, 35, 8, 1060, 1800, "amber", "#1a0c08", "#2a140a") + glowc(p, 540, 1380, 560, "#ffb347", .3, 0, "gl")
    s += calendario("cl", 540, 640, 1.1, (0, 0))
    s += f'<g transform="translate(540,640) scale(1.1)">' + "".join(f'<circle class="{p}-ci2" cx="-174" cy="{-78 + r * 74}" r="31" fill="none" stroke="#d3261a" stroke-width="7" stroke-linecap="round" stroke-dasharray="196" stroke-dashoffset="196" transform="rotate(-90 -174 {-78 + r * 74})"/>' for r in range(1, 5)) + '</g>'
    s += "".join(candela(f"c{k + 1}", p, 300 + k * 160, 1680, 1.0, True, 70, "#efe3c0", True, 170) for k in range(4))
    t0 = round(max(.3, T(p, 11, 9, -.1)), 3)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + FLK(f".{p}-gl", d, .55, 1.0, .16, 8)
    js += FT(f".{p}-ci2", {"strokeDashoffset": 196}, {"strokeDashoffset": 0, "duration": .32, "ease": "power2.out", "stagger": .18, "immediateRender": False}, t0)
    for k in range(4): js += SET(f"#c{k + 1}-fl", {"opacity": 0}, 0) + SET(f"#c{k + 1}-lg", {"opacity": 0}, 0) + CON(f"c{k + 1}", t0 + .25 + k * .3, 70) + CFLICK(f"c{k + 1}", d, 70, 3 + k)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · la deuda desapareció
def s36():
    p = "s36"; d = DUR[p]
    s = BG_VOID(p, 36, 12, 1060, 1800, "amber", "#1a0c08", "#2a140a") + glowc(p, 540, 790, 640, "#ffb347", .45, 0, "gl") + papel_deuda("pd", 540, 790, 1.15, -3)
    ks, kj = CHISPAS(p, 540, 880, T(p, 12, 2, -.1), 12, 360, "sp", 1.0, 4, "#ffd27a")
    s += ks + f'<rect id="{p}-fl" width="1080" height="1920" fill="#ffd27a" opacity="0"/>'
    html, css, jn = NOMBRE(p, "DESAPARECIÓ", 292, 130, "#ffd27a", max(.3, T(p, 12, 2, -.2)), d - .45)
    t = round(max(.5, T(p, 12, 2, -.1)), 3)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -20) + FLK(f".{p}-gl", d, .55, 1.0, .16, 9) + jn + kj + EMBERS(p, d, "emb", 300, 2.0, 30)
    js += TO("#pd", {"opacity": 0, "y": -60, "scale": .7, "rotation": 8, "svgOrigin": "0 0", "duration": .8, "ease": "power2.in"}, t) + FT(f"#{p}-fl", {"opacity": 0}, {"opacity": .35, "duration": .12, "yoyo": True, "repeat": 1, "immediateRender": False}, t)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 37 · y ella cumplió… tres años
def s37():
    p = "s37"; d = DUR[p]
    s = BG_VOID(p, 37, 8, 1060, 1800, "amber", "#1a0c08", "#2a140a") + glowc(p, 540, 1500, 700, "#ffb347", .4, 0, "gl")
    for r in range(3):
        for k in range(5): s += f'<g class="{p}-cd">' + candela(f"q{r}{k}", p, 140 + k * 200 + (r % 2) * 40, 1260 + r * 190, 1.0 - r * .0, True, 70, "#efe3c0", True, 170) + '</g>'
    html, css, jn = NOMBRE(p, "TRES AÑOS", 292, 170, "#ffd27a", max(.3, T(p, 12, 6, -.35)), None)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + FLK(f".{p}-gl", d, .55, 1.0, .16, 10) + jn
    js += FT(f".{p}-cd", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0, "duration": .3, "ease": "power2.out", "stagger": .1, "immediateRender": False}, .15)
    for r in range(3):
        for k in range(5): js += CFLICK(f"q{r}{k}", d, 70, 2 + r * 5 + k)
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 38–47 · «Una noche no importa», las velas se apagan, «Nadie encendió una vela por mí», la viuda cumple · cierre
def ROOM(p, pal="amber", lit=True, wall="#4a2e1c", floor="#2a1a10", win="#1a1430", bed=True):
    """cuarto de la viuda: pared de tablas, altar del ánima a la izquierda (velas al1..al3) y cama a la derecha (cabeza bd-head, cobija bd-cov)"""
    s = defs(p, pal) + cuarto(p, wall, floor, win, (780, 420, 220, 300)) + ALTAR(p, 240, 1560, .95, lit, ("al1", "al2", "al3"))
    if bed: s += cama("bd", p, 730, 1700, 1.0, "abuela", "#5a2a3a", "#d8ccb0", "#3a2412", True, 1)
    return s

# ---------------------------------------------------------------- 38 · hasta un lunes en que pensó
def s38():
    p = "s38"; d = DUR[p]
    s = ROOM(p) + glowc(p, 240, 1380, 460, "#ffb347", .35, 0, "gl") + calendario("cl", 300, 720, .55, (0, 0)).replace("<g transform", "<g data-layout-ignore transform", 1) + WARM(.1)
    html, css, jn = NOMBRE(p, "UN LUNES", 292, 150, "#ffd27a", .55, d - .5)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + FLK(f".{p}-gl", d, .55, 1.0, .16, 3) + jn + FT("#bd-cov", {"y": 0}, {"y": -4, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d))}, 0)
    for k in range(3): js += CFLICK(f"al{k + 1}", d, 70, 2 + k)
    js += FT("#cl-ci", {"strokeDashoffset": 196}, {"strokeDashoffset": 0, "duration": .5, "ease": "power2.out", "immediateRender": False}, .7) + FT("#bd-head", {"rotation": 0, "svgOrigin": "-168 -222"}, {"rotation": -8, "duration": 1.2, "ease": "sine.inOut"}, .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 39 · «Una noche no importa»
def s39():
    p = "s39"; d = DUR[p]
    s = ROOM(p) + glowc(p, 240, 1380, 460, "#ffb347", .35, 0, "gl") + globo(540, 700, 860, 150, "Una noche no importa", (0, 1), 66, "#fff7e6", "#2a1c14", "gb", 40) + WARM(.1)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + FLK(f".{p}-gl", d, .55, 1.0, .16, 4) + FT("#bd-cov", {"y": 0}, {"y": -4, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d))}, 0)
    for k in range(3): js += CFLICK(f"al{k + 1}", d, 70, 5 + k)
    js += FT("#gb", {"opacity": 0, "scale": .8, "svgOrigin": "540 700"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "back.out(1.6)"}, round(max(.2, T(p, 13, 6, -.1)), 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 40 · las velas se apagaron
def s40():
    p = "s40"; d = DUR[p]
    s = ROOM(p) + glowc(p, 240, 1380, 520, "#ffb347", .4, 0, "gl") + WARM(.1) + f'<rect id="{p}-dk" width="1080" height="1920" fill="#02040c" opacity="0"/>'
    t0 = round(max(.35, T(p, 14, 1, -.15)), 3)
    rs, rj = RED_FLASH(p, t0, .5, .2, "#8a1a10")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + rj + FT("#bd-cov", {"y": 0}, {"y": -4, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d))}, 0)
    for k in range(3): js += CFLICK(f"al{k + 1}", d, 70, 5 + k) + COUT(f"al{k + 1}", t0 + k * .22, 70)
    js += FT(f".{p}-gl", {"opacity": .4}, {"opacity": 0, "duration": .9, "ease": "power1.in", "immediateRender": False}, t0 + .1) + FT(f"#{p}-dk", {"opacity": 0}, {"opacity": .6, "duration": .9, "ease": "power1.in", "immediateRender": False}, t0 + .1) + SHAKE(p, t0, 8, 6, .05)
    return wrap(p, s + rs, js)

# ---------------------------------------------------------------- 41 · y en la oscuridad, una voz susurró
def s41():
    p = "s41"; d = DUR[p]
    w1, j1 = WAVES(p, 250, 700, 1.0, 4, 1, "wvR", "#ffb070", 5, .6, 2.2, 6, .5, 55, 50)
    s = ROOM(p, "dark", False, "#1c120e", "#0a0605", "#0a0f22") + DARK(.45, "#02040c") + ojos_fuego(p, 250, 700, .5, 250, "oj") + w1
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -30) + j1 + FT("#bd-cov", {"y": 0}, {"y": -3, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d))}, 0)
    js += FT(f".{p}-oj", {"opacity": 0}, {"opacity": 1, "duration": .8, "ease": "power2.out"}, round(max(.4, T(p, 14, 8, -.3)), 3)) + FT(f".{p}-ojp", {"scale": 1, "svgOrigin": "0 0"}, {"scale": 1.25, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .55))}, 0)
    js += "".join(FT(f"#al{k + 1}-sm", {"opacity": .5, "y": 0}, {"opacity": 0, "y": -40, "duration": 1.6, "ease": "power1.out", "immediateRender": True}, 0) for k in range(3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · «Nadie encendió una vela por mí.»
def s42():
    p = "s42"; d = DUR[p]
    s = defs(p, "dark") + cuarto(p, "#1c120e", "#0a0605", "#0a0f22", (780, 420, 220, 300)) + glowc(p, 330, 1300, 560, "#ff7a2a", .45, 0, "gl")
    s += cama("bd", p, 800, 1760, .9, "abuela", "#4a2230", "#c8bca0", "#2a1a10", True, 1) + anima("a1", p, 330, 1520, 1.9, 1, "front", None, False, False, True, True, True, 420, True) + DARK(.3, "#02040c")
    t = round(max(.3, T(p, 14, 11, -.2)), 3)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + AFL("a1", d) + AIDLE("a1", d) + AGLOW("a1", d, .75, 1.0, .3) + FLK(f".{p}-gl", d, .5, 1.0, .16, 6) + BLINK("a1", [1.2, 2.4], 0, -380)
    js += FT("#a1-head", {"rotation": 0, "svgOrigin": "0 -340"}, {"rotation": -8, "duration": 1.2, "ease": "sine.inOut"}, t) + FT("#a1-tear", {"y": 0}, {"y": 36, "duration": 1.1, "ease": "sine.in", "repeat": 2, "immediateRender": False}, t)
    js += FT("#bd-cov", {"y": 0}, {"y": -3, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · temblando, la viuda encendió la suya
def s43():
    p = "s43"; d = DUR[p]
    s = defs(p, "amber") + cuarto(p, "#3a2418", "#1c1008", "#0c1030", (780, 460, 220, 300)) + glowc(p, 700, 1380, 520, "#ffb347", .45, 0, "gl")
    s += ALTAR(p, 700, 1560, 1.15, False, ("al1", "al2", "al3")) + VIUDA("v1", p, 280, 1720, 1.7, "side", "scared", "amber") + WARM(.1)
    t = round(max(.9, T(p, 15, 3, -.1)), 3)
    js = CAM(p, 1.0, 1.16, 0, 0, 0, -30) + FLK(f".{p}-gl", d, .5, 1.0, .16, 4) + IDLE("v1", d, 1.2, 1.6) + BLINK("v1", [.8, 1.8]) + ARMS("v1", 8, -70)
    js += FT("#v1-body", {"x": -3}, {"x": 3, "duration": .06, "ease": "none", "yoyo": True, "repeat": int(t / .06)}, 0)
    js += SET("#al2-fl", {"opacity": 0}, 0) + SET("#al2-lg", {"opacity": 0}, 0) + CON("al2", t, 70, 1.0) + CFLICK("al2", d, 70, 5)
    js += FT(f".{p}-gl", {"opacity": .2}, {"opacity": .6, "duration": .7, "ease": "power2.out", "immediateRender": False}, t)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 44 · ardió hasta el amanecer
def s44():
    p = "s44"; d = DUR[p]
    s = defs(p, "amber") + cuarto(p, "#3a2418", "#1c1008", "#0c1030", (760, 420, 240, 320)) + glowc(p, 880, 580, 360, "#ffd9a0", 0, 0, "dw") + glowc(p, 540, 1380, 620, "#ffb347", .5, 1, "gl")
    s += candela("c1", p, 540, 1700, 2.4, True, 100, "#efe3c0", True, 280) + WARM(.08)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + CFLICK("c1", d, 100, 6) + FLK(f".{p}-gl", d, .55, 1.0, .16, 5)
    js += TO(f"#{p}-win", {"fill": "#f8c890", "duration": d * .9, "ease": "sine.inOut"}, .1) + FT(f".{p}-dw", {"opacity": 0}, {"opacity": .85, "duration": d * .9, "ease": "sine.inOut"}, .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 45 · por primera vez en años, no durmió sola
def s45():
    p = "s45"; d = DUR[p]
    s = defs(p, "amber") + cuarto(p, "#4a2e1c", "#2a1a10", "#f8c890", (780, 420, 220, 300)) + glowc(p, 890, 570, 420, "#ffe0b0", .7, 0, "dw") + glowc(p, 130, 1500, 360, "#ffb347", .4, 1, "gl")
    s += mesita_vela("mv", p, 130, 1700, 1.2, True) + cama("bd", p, 520, 1700, 1.1, "abuela", "#5a2a3a", "#d8ccb0", "#3a2412", True, 1)
    s += f'<g id="{p}-gh" opacity=".5">' + anima("a1", p, 880, 1700, .95, 1, "front", None, False, False, True, True, False, 0, False) + '</g>' + WARM(.12)
    js = CAM(p, 1.12, 1.0, 0, 0, 0, 0, "sine.inOut") + FLK("#mv-lg", d, .5, .9, .16, 4) + FLK(f".{p}-gl", d, .55, 1.0, .16, 5) + AFL("a1", d, .3) + AIDLE("a1", d, True, True, 3.2)
    js += FT("#bd-cov", {"y": 0}, {"y": -4, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.3))}, 0) + FT(f"#{p}-gh", {"opacity": .2}, {"opacity": .55, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.4))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 46 · ¿a quién le debes una promesa?
def s46():
    p = "s46"; d = DUR[p]
    s = BG_VOID(p, 46, 12, 1060, 1800, "dark", "#030208", "#14080a") + ojos_fuego(p, 540, 760, .6, 270, "oj") + glowc(p, 540, 1400, 560, "#ffb060", .5, 0, "gl")
    s += candela("c1", p, 540, 1700, 2.2, True, 90, "#efe3c0", True, 260)
    html, css = TITLE2(p, "¿A QUIÉN LE DEBES", "UNA PROMESA?", 292, 98, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -30) + CFLICK("c1", d, 90, 6) + FLK(f".{p}-gl", d, .55, 1.0, .16, 7) + TIN(f"#{p}-t", .15, None) + EMBERS(p, d, "emb", 300, 2.0, 40)
    js += FT(f".{p}-ojp", {"scale": 1, "svgOrigin": "0 0"}, {"scale": 1.25, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .6))}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 47 · sígueme para la próxima leyenda (tarjeta de marca: la vela y el alma)
def s47():
    p = "s47"; d = DUR[p]
    s = BG_LLANO(p, 47, 1250, (190, 980, 70), palms=((990, 1.0), (330, .5), (700, .4)), stars_n=90) + glowc(p, 540, 1560, 540, "#ffd27a", .5, 0, "cg") + glowc(p, 800, 1640, 280, "#cfe4ff", .45, 1, "ag")
    s += BADGE(p, 540, 654, .36) + vela(p, 540, 1740, 2.2) + MV("al", alma("al", p, 0, 0, 1.0, "#cfe4ff"))
    html = (f'<div id="{p}-top"><span>¿A QUIÉN LE DEBES?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 58, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + LLJS(p, d) + FLK(f".{p}-cg", d, .6, 1.0, .14, 47) + PULSE(f".{p}-ag", d, .5, 1.0)
    js += MOVE("al", 880, 640, .5, 3.4, 1500, 1640, 1.0, .85, "power2.inOut") + FLOATBOB("al", d, 12, 2.4)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += FT(f".{p}-ag", {"opacity": .1}, {"opacity": .75, "duration": 1.4, "ease": "sine.inOut"}, 3.0)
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



