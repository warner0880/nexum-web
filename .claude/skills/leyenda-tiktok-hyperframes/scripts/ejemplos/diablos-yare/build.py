#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'Los Diablos Danzantes de Yare' (9:16, episodio 19, séptimo de Venezuela, registro NO TERROR: ~99,6 s, con minihistoria; se renderiza en FHD 1080x1920 con tools/render.sh).  Uso: python3 tools/build.py [--audio] [--force]"""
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
END = round(starts[-1] + D[-1] + 4.8, 2)     # cola de 4,8 s (ep. 19: la voz dura 94,76 s; la tarjeta final queda ≈ 99,6 s)
def at(l, f=0.0): return starts[l] + D[l] * f


# ------------------------------------------------------------ escenas: (id, línea, fracción)
def W(l, k): return round(WORDS[l][k][1] / D[l], 4)          # fracción de la línea l donde arranca la palabra k
def F(l, k, off=0.0): return round((WORDS[l][k][1] + off) / D[l], 4)   # ... con un desfase en segundos
def AFT(l, off): return round(1 + off / D[l], 4)                 # fracción de la línea l que cae 'off' s después de que termina
def wk(l, w): return next(k for k, x in enumerate(LINES[l].split()) if x.lower().strip('.,…¿?:;').startswith(w))   # índice de la palabra que empieza por w (primera coincidencia)
SCENE_DEF = [("s01",0,0),("s02",0,W(0,6)),("s03",0,W(0,14)),                # gancho: máscara · los diablos salen a bailar por las calles · y terminan de rodillas
             ("s04",1,0),("s05",1,W(1,6)),                                  # jueves de Corpus Christi · en San Francisco de Yare, Miranda (mapa)
             ("s06",2,0),("s07",2,W(2,4)),("s08",2,W(2,7)),("s09",2,W(2,10)),   # hombres de rojo · máscaras de cuernos · cruces y rosarios · maracas y tambores
             ("s10",3,0),("s11",3,W(3,3)),("s12",3,W(3,11)),               # los promeseros · le pidió un favor al Santísimo · baila para cumplir su promesa
             ("s13",4,0),("s14",4,W(4,10)),("s15",4,W(4,18)),("s16",4,W(4,22)),   # promesa por la lluvia · cura sin fieles · «Si no hay creyentes…» · vendrán los diablos
             ("s17",5,0),("s18",5,W(5,7)),                                  # piden permiso al párroco · los rocía con agua bendita
             ("s19",6,0),("s20",6,W(6,4)),("s21",6,W(6,10)),("s22",6,W(6,16)),   # bailan hasta la iglesia · el sacerdote muestra el Santísimo · uno a uno · se arrodillan
             ("s23",7,0),("s24",7,W(7,8)),                                  # se postran boca abajo · el bien venciendo al mal
             ("s25",8,0),("s26",8,W(8,10)),                                 # siempre de frente al Santísimo · la espalda a la gente
             ("s27",9,0),("s28",9,W(9,8)),                                  # 2012 UNESCO · patrimonio de la humanidad
             ("s29",10,0),("s30",10,W(10,4)),("s31",10,W(10,12)),("s32",10,W(10,16)),   # MINIHISTORIA · el niño que les temía · siguió a su padre · lo perdió entre las máscaras
             ("s33",11,0),("s34",11,W(11,8)),("s35",11,W(11,14)),("s36",11,W(11,18)),("s37",11,W(11,20)),   # frente a la iglesia · el más grande se tiró · el niño vio · sus manos · las de su padre
             ("s38",12,0),("s39",12,W(12,4)),("s40",12,W(12,9)),("s41",12,W(12,15)),   # su madre le contó · cuando naciste · tu papá prometió · si te quedabas
             ("s42",13,0),("s43",13,W(13,6)),                               # el diablo más temido de Yare · bailaba por él
             ("s44",14,0),                                                  # ¿quién prometió algo por ti?
             ("s45",15,0)]                                                  # cierre: Sígueme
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


# =========================================================== AYUDANTES · EP. 19 (Diablos Danzantes de Yare, no terror, FHD)
# Kit: máscara de diablo con cuernos, diablo danzante (person con máscara), diablos arrodillados/postrados/en fila, custodia con rayos,
# iglesia colonial de Yare, casas de pueblo, banderines, sacerdote, agua bendita, niño/padre/madre, cuna, manos, globo de patrimonio.
PAL["fiesta"] = dict(sky=("#4f9fdc", "#a6d4ee", "#fff1d4"), ground="#9a8a70", tint=None)          # mañana de Corpus Christi
PAL["tarde"] = dict(sky=("#3d68a6", "#e6a070", "#ffd488"), ground="#8a6a4a", tint="dusk")         # tarde dorada
RED, RED_DK, RED_LT = "#c8201a", "#7e1210", "#e8453a"
GOLD2, CREAM = "#f2c14e", "#fff3d6"
MASKS = [("#c8201a", "#7e1210", "#f2c14e"), ("#d8541a", "#8a2a0a", "#fff3d6"), ("#b3181e", "#6a0c12", "#7fd06a"), ("#e03a28", "#8a1810", "#f2c14e"), ("#a8201a", "#5a0e0c", "#ff9a3a")]

def _b2(b, c, t, k): return ((1 - k) ** 2 * b[0] + 2 * (1 - k) * k * c[0] + k * k * t[0], (1 - k) ** 2 * b[1] + 2 * (1 - k) * k * c[1] + k * k * t[1])

def cuerno(b, c, t, w0=44, col=GOLD2, bands=(CREAM, "#1a1410"), nb=3):
    """cuerno curvo y afilado (de b a t con control c), con bandas de color"""
    def poly(k0, k1, n=8):
        L, Rr = [], []
        for j in range(n + 1):
            k = k0 + (k1 - k0) * j / n
            x, y = _b2(b, c, t, k); x2, y2 = _b2(b, c, t, min(1, k + .01)); x1, y1 = _b2(b, c, t, max(0, k - .01))
            dx, dy = x2 - x1, y2 - y1; ln = math.hypot(dx, dy) or 1; nx, ny = -dy / ln, dx / ln; w = w0 * (1 - k) ** .9 / 2
            L.append((x + nx * w, y + ny * w)); Rr.append((x - nx * w, y - ny * w))
        return "M" + " L".join(f"{a:.1f} {q:.1f}" for a, q in L + Rr[::-1]) + "Z"
    o = f'<path d="{poly(0, 1, 14)}" fill="{col}"/>'
    for k in range(nb):
        k0 = .18 + k * .24; o += f'<path d="{poly(k0, k0 + .09, 3)}" fill="{bands[k % len(bands)]}"/>'
    return o + f'<path d="{poly(0, 1, 14)}" fill="none" stroke="#000" stroke-opacity=".3" stroke-width="3" stroke-linejoin="round"/>'

def _mask(col=RED, dk=RED_DK, acc=GOLD2, nh=6, back=False, teeth=True, eyes_col="#fff6dc"):
    """interior de la máscara de frente (cara ±150 × ±200 centrada en 0,0; cuernos hasta y≈-400)"""
    g = ""
    HN = [((95, -150), (235, -190), (215, -340), 50), ((55, -182), (125, -262), (110, -385), 40), ((24, -196), (46, -292), (34, -405), 30)]
    for k, (b, c, t, w0) in enumerate(HN[:max(1, nh // 2)]):
        for sx in (-1, 1):
            g += cuerno((sx * b[0], b[1]), (sx * c[0], c[1]), (sx * t[0], t[1]), w0, acc if k % 2 == 0 else CREAM, (CREAM, "#1a1410") if k % 2 == 0 else (acc, dk))
    if nh % 2 == 1: g += cuerno((0, -198), (0, -300), (0, -400), 34, acc, (CREAM, dk))
    face = "M-150 -40 C-150 -170 -84 -204 0 -204 C84 -204 150 -170 150 -40 C150 84 102 194 0 204 C-102 194 -150 84 -150 -40Z"
    if back:
        g += f'<path d="{face}" fill="{dk}"/><path d="M0 -204 L0 204" stroke="#000" stroke-opacity=".3" stroke-width="6"/><path d="M-140 -10 Q0 40 140 -10" stroke="{acc}" stroke-width="10" fill="none" stroke-dasharray="14 12"/>'
        g += f'<path d="M-100 -120 Q0 -160 100 -120" stroke="{acc}" stroke-width="8" fill="none"/><path d="M-60 90 Q0 130 60 90" stroke="{acc}" stroke-width="8" fill="none"/>'
        return g + f'<path d="{face}" fill="none" stroke="#000" stroke-opacity=".3" stroke-width="7"/>'
    g += f'<path d="{face}" fill="{col}"/><path d="M-150 -40 C-150 84 -102 194 0 204 C60 196 100 150 120 90 C70 150 -60 140 -120 40Z" fill="#000" opacity=".16"/>'
    g += "".join(f'<path d="M{-140 + k * 40} -128 L{-120 + k * 40} -98 L{-100 + k * 40} -128Z" fill="{acc if k % 2 == 0 else CREAM}"/>' for k in range(7))
    g += f'<path d="M-124 -134 Q0 -164 124 -134" stroke="#1a1410" stroke-width="9" fill="none"/>'
    for sx in (-1, 1):
        g += f'<path d="M{sx * 118} -78 Q{sx * 74} -120 {sx * 18} -72" stroke="#1a1410" stroke-width="22" fill="none" stroke-linecap="round"/>'
        g += (f'<ellipse cx="{sx * 62}" cy="-44" rx="54" ry="48" fill="#2a0608"/><circle cx="{sx * 62}" cy="-44" r="40" fill="{eyes_col}"/><circle cx="{sx * 62}" cy="-44" r="40" fill="none" stroke="{acc}" stroke-width="8"/>'
              f'<circle cx="{sx * 56}" cy="-40" r="19" fill="#1a1410"/><circle cx="{sx * 49}" cy="-48" r="6" fill="#fff"/>')
        g += f'<circle cx="{sx * 98}" cy="44" r="26" fill="{acc}"/><circle cx="{sx * 98}" cy="44" r="14" fill="{dk}"/><circle cx="{sx * 98}" cy="44" r="6" fill="{acc}"/>'
    g += f'<ellipse cx="0" cy="22" rx="34" ry="40" fill="{RED_LT if col == RED else col}"/><ellipse cx="-9" cy="8" rx="11" ry="14" fill="#fff" opacity=".2"/><ellipse cx="-13" cy="52" rx="7" ry="5" fill="#2a0608"/><ellipse cx="13" cy="52" rx="7" ry="5" fill="#2a0608"/>'
    g += '<path d="M-106 100 Q0 170 106 100 Q64 192 0 194 Q-64 192 -106 100Z" fill="#2a0608"/>'
    if teeth:
        for k in range(-4, 5):
            xx = k * 21; yt = 100 + 35 * (1 - (xx / 106) ** 2)
            g += f'<path d="M{xx - 10} {yt - 2:.0f} L{xx + 10} {yt - 2:.0f} L{xx} {yt + (34 if abs(k) % 2 == 0 else 26):.0f}Z" fill="#fff6e0"/>'
        g += '<ellipse cx="0" cy="178" rx="34" ry="12" fill="#e0455a"/>'
    return g + f'<path d="{face}" fill="none" stroke="{dk}" stroke-width="7"/>'

def mascara(i, x=0, y=0, s=1.0, mi=0, flip=1, nh=6, back=False, cls=None):
    """máscara de diablo grande (primer plano): centrada en (x,y); id {i}; mi = índice de la paleta MASKS"""
    c, dk, acc = MASKS[mi % len(MASKS)]; k = f' class="{cls}"' if cls else ""
    return f'<g id="{i}"{k} transform="translate({x},{y}) scale({s * flip},{s})">{_mask(c, dk, acc, nh, back)}</g>'

def _dz_bext(face="front", col=RED, dk=RED_DK, acc=GOLD2):
    g = ""
    if face == "back":
        g += f'<path d="M-54 -230 Q0 -250 54 -230 L78 -26 Q0 -6 -78 -26Z" fill="{dk}"/><path d="M-54 -230 Q0 -250 54 -230 L78 -26 Q0 -6 -78 -26Z" fill="none" stroke="#000" stroke-opacity=".25" stroke-width="3"/>'
        g += f'<path d="M-76 -40 l12 -16 l12 16 l12 -16 l12 16 l12 -16 l12 16 l12 -16 l12 16 l12 -16 l12 16 l12 -16 l12 16" stroke="{acc}" stroke-width="7" fill="none"/>'
        g += f'<path d="M-9 -196 h18 v34 h34 v18 h-34 v62 h-18 v-62 h-34 v-18 h34z" fill="{CREAM}" opacity=".92"/><circle cx="0" cy="-153" r="22" fill="none" stroke="{acc}" stroke-width="6"/>'
        return g
    g += f'<path d="M-52 -230 Q0 -252 52 -230 L44 -188 Q0 -166 -44 -188Z" fill="{dk}"/>' + "".join(f'<path d="M{-40 + k * 16} -192 l8 14 l8 -14z" fill="{acc}"/>' for k in range(6))
    g += f'<rect x="-42" y="-130" width="84" height="18" fill="{acc}"/><path d="M-30 -112 l-4 34 M-10 -112 l0 38 M10 -112 l0 38 M30 -112 l4 34" stroke="{acc}" stroke-width="5" stroke-linecap="round"/>'
    for cx, cy, sc in ((-16, -168, 1.0), (14, -150, .8)):
        g += f'<path transform="translate({cx},{cy}) scale({sc})" d="M-4 -16 h8 v10 h10 v8 h-10 v22 h-8 v-22 h-10 v-8 h10z" fill="{CREAM}" stroke="#2a0e0a" stroke-width="2"/>'
    g += f'<path d="M-26 -214 Q-40 -150 -6 -118 Q34 -150 28 -214" stroke="#f6e8c8" stroke-width="7" fill="none" stroke-dasharray="0 11" stroke-linecap="round"/><path d="M-6 -118 l0 -2" stroke="#f6e8c8" stroke-width="3"/>'
    g += f'<rect x="18" y="-196" width="18" height="26" fill="{CREAM}" stroke="{acc}" stroke-width="3"/><path d="M27 -190 v14 M21 -183 h12" stroke="{col}" stroke-width="3"/>'
    return g

def _mask_head(mi=0, back=False, sc=.4, dy=8, nh=6):
    c, dk, acc = MASKS[mi % len(MASKS)]
    return f'<g transform="translate(0,{dy}) scale({sc})">{_mask(c, dk, acc, nh, back)}</g>'

def danzante(i, p, x, y, s=1.0, face="front", state="calm", flip=1, tint=None, mi=0, nh=6, col=RED, **kw):
    """diablo danzante con rig de person ({i}-pos, -body, -head, -aL/-aR, -lL/-lR): traje rojo, capa con cruz, rosarios, escapularios y máscara con cuernos (mi = máscara de MASKS)"""
    dk = RED_DK if col == RED else "#5a0e0c"; acc = MASKS[mi % len(MASKS)][2]
    return person(i, p, x, y, s, "man", "back" if face == "back" else "front", state, hat=False, skin="#b3231a", hair=dk, shirt=col, pants=col, flip=flip, tint=tint,
                  bext=_dz_bext(face, col, dk, acc), hext=_mask_head(mi, face == "back", .4, 8, nh), **kw)

def _dz_mini(mi=0, col=RED, dk=RED_DK, kneel=False, arms="down", back=False, nh=4):
    """diablo de multitud (de frente, pies en 0,0; ≈ 330 de alto)"""
    c, mdk, acc = MASKS[mi % len(MASKS)]
    if kneel:
        g = (f'<ellipse cx="0" cy="3" rx="96" ry="12" fill="#000" opacity=".28"/><path d="M-50 -176 L50 -176 L112 -4 Q0 12 -112 -4Z" fill="{col}"/><path d="M20 -176 L50 -176 L112 -4 Q70 6 40 8Z" fill="#000" opacity=".16"/>'
             f'<path d="M-100 -22 l12 -14 l12 14 l12 -14 l12 14 l12 -14 l12 14 l12 -14 l12 14 l12 -14 l12 14 l12 -14 l12 14 l12 -14 l12 14" stroke="{acc}" stroke-width="6" fill="none"/>'
             f'<path d="M-50 -176 Q0 -192 50 -176 L44 -128 Q0 -112 -44 -128Z" fill="{dk}"/><path d="M-14 -166 Q0 -100 14 -166" stroke="#f6e8c8" stroke-width="6" fill="none" stroke-dasharray="0 10" stroke-linecap="round"/>'
             f'<path d="M-30 -140 Q-6 -118 0 -112 Q6 -118 30 -140" stroke="{col}" stroke-width="22" fill="none" stroke-linecap="round"/><circle cx="0" cy="-114" r="13" fill="#b3231a"/>'
             f'<g transform="translate(0,-212) rotate(10) scale(.38)">{_mask(c, mdk, acc, nh)}</g>')
        return g
    g = f'<ellipse cx="0" cy="3" rx="66" ry="11" fill="#000" opacity=".28"/><rect x="-24" y="-112" width="20" height="112" rx="9" fill="{col}"/><rect x="4" y="-112" width="20" height="112" rx="9" fill="{col}"/>'
    if arms == "up":
        for sx in (-1, 1): g += f'<path d="M{sx * 40} -214 Q{sx * 88} -250 {sx * 80} -316" stroke="{col}" stroke-width="26" fill="none" stroke-linecap="round"/><circle cx="{sx * 80}" cy="-326" r="15" fill="#b3231a"/>'
    else:
        for sx in (-1, 1): g += f'<path d="M{sx * 40} -214 Q{sx * 64} -160 {sx * 52} -112" stroke="{col}" stroke-width="26" fill="none" stroke-linecap="round"/><circle cx="{sx * 52}" cy="-104" r="13" fill="#b3231a"/>'
    if back: g += f'<path d="M-50 -224 Q0 -244 50 -224 L74 -20 Q0 -2 -74 -20Z" fill="{dk}"/><path d="M-8 -190 h16 v30 h30 v16 h-30 v54 h-16 v-54 h-30 v-16 h30z" fill="{CREAM}" opacity=".9"/>'
    else: g += f'<path d="M-42 -224 Q0 -240 42 -224 L50 -104 Q0 -90 -50 -104Z" fill="{col}"/><path d="M-50 -226 Q0 -246 50 -226 L42 -190 Q0 -170 -42 -190Z" fill="{dk}"/><path d="M-9 -186 h18 v28 h26 v14 h-26 v30 h-18 v-30 h-26 v-14 h26z" fill="{CREAM}" opacity=".92"/><rect x="-46" y="-120" width="92" height="14" fill="{acc}"/>'
    g += f'<g transform="translate(0,-274) scale(.36)">{_mask(c, mdk, acc, nh, back)}</g>'
    return g

def diablos_fila(p, y, n, seed=3, s=1.0, cls="dz", x0=20, x1=1060, var=.14, kneel=False, arms="up", back=False, jit=26, nh=4):
    """fila de diablos de multitud. Cada uno = <g transform><g class="{p}-{cls}">…</g></g> (anima el interior con DZJS); se dibujan de atrás hacia delante por y"""
    r = R(seed); o = ""
    for k in range(n):
        xx = x0 + (x1 - x0) * (k + r.uniform(.2, .8)) / n; sc_ = s * r.uniform(1 - var, 1 + var * .6); yy = y + r.randint(-jit, jit)
        o += f'<g transform="translate({xx:.0f},{yy}) scale({sc_:.2f})"><g class="{p}-{cls}">{_dz_mini(r.randint(0, 4), kneel=kneel, arms=arms if k % 3 else "down", back=back, nh=nh)}</g></g>'
    return o

def DZJS(p, d, cls="dz", amp=14, per=.34, t0=0.0):
    """baile de la fila: rebote y balanceo escalonados"""
    return (FT(f".{p}-{cls}", {"y": 0}, {"y": -amp, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / per)), "stagger": .05}, t0)
            + FT(f".{p}-{cls}", {"rotation": -3, "svgOrigin": "0 0"}, {"rotation": 3, "duration": per * 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / (per * 2))), "stagger": .07}, t0))

def arrodillado(i, p, x, y, s=1.0, flip=1, tint=None, shirt="#f1e9d6", pants="#3a4458", skin="#b07a55", hair="#1a1410", mask=None, bow=0, hands="pray", state="calm"):
    """persona arrodillada de frente (pies en 0,0; ≈ 330 de alto): manos juntas, cabeza ligeramente inclinada ({i}-head); mask=índice de MASKS → lleva la máscara de diablo (traje rojo)"""
    if mask is not None: shirt = RED; pants = RED; skin = "#b3231a"
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    g += f'<ellipse cx="0" cy="3" rx="92" ry="12" fill="#000" opacity=".28"/>'
    g += f'<path d="M-46 -150 L46 -150 L96 -10 Q0 8 -96 -10Z" fill="{pants}"/><path d="M18 -150 L46 -150 L96 -10 Q60 2 36 4Z" fill="#000" opacity=".14"/>'
    g += f'<ellipse cx="-62" cy="-30" rx="34" ry="30" fill="{pants}"/><ellipse cx="62" cy="-30" rx="34" ry="30" fill="{pants}"/><ellipse cx="-62" cy="-8" rx="30" ry="9" fill="#2a1a12"/><ellipse cx="62" cy="-8" rx="30" ry="9" fill="#2a1a12"/>'
    g += f'<g id="{i}-body"><path d="M-40 -270 Q0 -286 40 -270 L44 -144 Q0 -132 -44 -144Z" fill="{shirt}"/><path d="M14 -274 Q40 -270 40 -270 L44 -144 Q24 -140 14 -142Z" fill="#000" opacity=".12"/>'
    g += f'<path d="M-46 -266 Q-62 -220 -34 -176 L-20 -196 Q-36 -224 -30 -258Z M46 -266 Q62 -220 34 -176 L20 -196 Q36 -224 30 -258Z" fill="{shirt}"/><path d="M-34 -176 Q0 -150 34 -176 L26 -156 Q0 -134 -26 -156Z" fill="{shirt}"/>'
    g += f'<ellipse cx="0" cy="-168" rx="22" ry="17" fill="{skin}"/><path d="M-12 -172 l24 0 M-8 -164 l16 0" stroke="#000" stroke-opacity=".25" stroke-width="3"/></g>'
    if mask is not None:
        c, mdk, acc = MASKS[mask % len(MASKS)]
        g += (f'<path d="M-40 -270 Q0 -286 40 -270 L30 -230 Q0 -214 -30 -230Z" fill="{RED_DK}"/><path d="M-26 -150 L-40 -270" stroke="{acc}" stroke-width="3" opacity="0"/>'
              f'<rect x="-40" y="-176" width="80" height="14" fill="{acc}"/><path d="M-9 -262 h18 v26 h26 v14 h-26 v26 h-18 v-26 h-26 v-14 h26z" fill="{CREAM}" opacity=".9"/>')
    g += f'<g transform="translate(0,-300)"><g id="{i}-head"><g transform="rotate({bow})">'
    if mask is not None:
        c, mdk, acc = MASKS[mask % len(MASKS)]; g += f'<g transform="translate(0,-40) scale(.36)">{_mask(c, mdk, acc, 4)}</g>'
    else:
        g += (f'<rect x="-13" y="26" width="26" height="22" rx="7" fill="{skin}"/><ellipse cx="0" cy="0" rx="42" ry="46" fill="{skin}"/><ellipse cx="0" cy="0" rx="42" ry="46" fill="url(#{p}-skin)"/>'
              f'<path d="M-46 -6 Q-52 -62 0 -60 Q52 -62 46 -6 Q40 -32 0 -34 Q-40 -32 -46 -6Z" fill="{hair}"/>'
              f'<path d="M-28 6 Q-18 14 -8 6 M8 6 Q18 14 28 6" stroke="#1a1410" stroke-width="4.5" fill="none" stroke-linecap="round"/><path d="M-9 28 Q0 33 9 28" stroke="#6a2a22" stroke-width="3.4" fill="none" stroke-linecap="round"/>')
    g += '</g></g></g>'
    if hands == "pray": g += f'<path d="M-30 -178 Q-34 -150 -4 -142 L4 -142 Q34 -150 30 -178" fill="{shirt}"/><ellipse cx="0" cy="-150" rx="13" ry="22" fill="{skin}"/><path d="M0 -168 L0 -134" stroke="#000" stroke-opacity=".3" stroke-width="2.4"/>'
    return g + '</g></g>'

def prono(i, p, x, y, s=1.0, flip=1, tint=None, mi=0, col=RED):
    """diablo tendido boca abajo, de perfil (mira a la derecha con flip=1; ≈ 520 de largo): brazos estirados hacia delante, capa abierta, máscara contra el suelo"""
    c, mdk, acc = MASKS[mi % len(MASKS)]
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    g += '<ellipse cx="0" cy="4" rx="300" ry="14" fill="#000" opacity=".26"/>'
    g += f'<rect x="-260" y="-50" width="190" height="34" rx="16" fill="{col}"/><ellipse cx="-262" cy="-30" rx="26" ry="14" fill="#2a1a12"/>'
    g += f'<path d="M-90 -118 Q40 -150 130 -96 L130 -34 Q20 -18 -90 -34Z" fill="{col}"/><path d="M-60 -112 Q40 -140 120 -92 L120 -80 Q30 -118 -60 -98Z" fill="#fff" opacity=".1"/>'
    g += f'<path d="M-100 -124 Q-30 -170 40 -130 Q110 -160 140 -100 L120 -40 Q0 -24 -100 -40Z" fill="{RED_DK}"/><path d="M-96 -48 l14 -20 l14 20 l14 -20 l14 20 l14 -20 l14 20 l14 -20 l14 20 l14 -20 l14 20" stroke="{acc}" stroke-width="6" fill="none"/>'
    g += f'<path d="M-6 -150 h18 v-24 h20 v-16 h-20 v-24 h-18 v24 h-20 v16 h20z" fill="{CREAM}" opacity=".9" transform="translate(10,52)"/>'
    g += f'<rect x="130" y="-54" width="160" height="26" rx="13" fill="{col}"/><circle cx="296" cy="-38" r="17" fill="#b3231a"/><rect x="110" y="-84" width="150" height="24" rx="12" fill="{col}" opacity=".0"/>'
    g += f'<g transform="translate(150,-68) rotate(80) scale(.3)">{_mask(c, mdk, acc, 4)}</g></g></g>'
    return g

def cenit_diablos(p, cx, cy, n_cols=4, n_rows=3, dx=190, dy=250, seed=3, cls="cz", col=RED):
    """vista cenital de diablos postrados boca abajo (capas rojas abiertas, cuernos hacia el altar = arriba): rejilla centrada en (cx,cy)"""
    r = R(seed); o = ""
    for a in range(n_rows):
        for b in range(n_cols):
            x = cx + (b - (n_cols - 1) / 2) * dx + r.randint(-18, 18); y = cy + (a - (n_rows - 1) / 2) * dy + r.randint(-14, 14); c, mdk, acc = MASKS[r.randint(0, 4)]
            o += (f'<g transform="translate({x:.0f},{y:.0f}) rotate({r.randint(-8, 8)})"><g class="{p}-{cls}"><ellipse cx="0" cy="14" rx="70" ry="104" fill="#000" opacity=".22"/>'
                  f'<path d="M-30 -30 Q-96 20 -64 100 Q0 118 64 100 Q96 20 30 -30Z" fill="{RED_DK}"/><path d="M-30 -30 Q0 -44 30 -30 L22 96 Q0 104 -22 96Z" fill="{col}"/>'
                  f'<path d="M-6 -8 h12 v18 h18 v12 h-18 v40 h-12 v-40 h-18 v-12 h18z" fill="{CREAM}" opacity=".9"/><rect x="-14" y="96" width="10" height="34" rx="5" fill="{col}"/><rect x="4" y="96" width="10" height="34" rx="5" fill="{col}"/>'
                  f'<rect x="-38" y="-62" width="16" height="42" rx="8" fill="{col}"/><rect x="22" y="-62" width="16" height="42" rx="8" fill="{col}"/><circle cx="-30" cy="-68" r="9" fill="#b3231a"/><circle cx="30" cy="-68" r="9" fill="#b3231a"/>'
                  f'<ellipse cx="0" cy="-52" rx="30" ry="28" fill="{c}"/><path d="M-30 -62 Q-62 -96 -40 -128 Q-34 -92 -18 -74Z M30 -62 Q62 -96 40 -128 Q34 -92 18 -74Z" fill="{acc}" stroke="#000" stroke-opacity=".25" stroke-width="2"/></g></g>')
    return o


# =========================================================== EP. 19 (2.ª parte): custodia, iglesia de Yare, pueblo en fiesta, sacerdote, familia
def custodia(i, x=0, y=0, s=1.0, rays=True, glow=True, p=None, gold="#f2c14e", dk="#b5873a"):
    """custodia (ostensorio): sol de oro con hostia blanca, tallo y base; el sol = (0,0). Rayos {i}-rays (giran), brillo {i}-gl, hostia {i}-host"""
    g = f'<g id="{i}-w"><g id="{i}" transform="translate({x},{y}) scale({s})">'
    if glow and p: g += f'<circle id="{i}-gl" cx="0" cy="0" r="300" fill="url(#{p}-gold)" opacity=".75"/>'
    if rays:
        g += f'<g id="{i}-rays">' + "".join(f'<path transform="rotate({k * 15})" d="M-{6 if k % 2 else 9} -70 L0 -{150 if k % 2 == 0 else 112} L{6 if k % 2 else 9} -70Z" fill="{gold}" stroke="{dk}" stroke-width="2"/>' for k in range(24)) + '</g>'
    g += (f'<circle r="72" fill="{gold}" stroke="{dk}" stroke-width="5"/><circle r="60" fill="none" stroke="#fff3c0" stroke-width="4" stroke-dasharray="2 9" stroke-linecap="round"/>'
          f'<circle id="{i}-host" r="42" fill="#fffdf4"/><circle r="42" fill="none" stroke="{dk}" stroke-width="4"/><path d="M-4 -26 h8 v14 h14 v8 h-14 v26 h-8 v-26 h-14 v-8 h14z" fill="{gold}" opacity=".85"/>'
          f'<rect x="-9" y="70" width="18" height="86" rx="5" fill="{gold}" stroke="{dk}" stroke-width="3"/><ellipse cx="0" cy="104" rx="22" ry="12" fill="{gold}" stroke="{dk}" stroke-width="3"/>'
          f'<path d="M-44 190 Q0 152 44 190 L52 202 Q0 208 -52 202Z" fill="{gold}" stroke="{dk}" stroke-width="3"/><circle cx="0" cy="-76" r="0" fill="{gold}"/></g></g>')
    return g

def _tile(x0, y0, x1, y1, col, dk, n=7):
    return f'<path d="M{x0} {y0} L{x1} {y0} L{x1 + 16} {y1} L{x0 - 16} {y1}Z" fill="{col}"/>' + "".join(f'<path d="M{x0 - 16 * k / n:.0f} {y0 + (y1 - y0) * k / n:.0f} L{x1 + 16 * k / n:.0f} {y0 + (y1 - y0) * k / n:.0f}" stroke="{dk}" stroke-opacity=".5" stroke-width="3"/>' for k in range(1, n))

def iglesia_yare(p, x, y, s=1.0, wall="#f6efdc", trim="#d9a441", roof="#b5522f", door="#5a3a22", open_=False, cls="ig"):
    """iglesia colonial de frente con espadaña y campana; (x,y) = centro del pie de la fachada (≈ 560 de ancho, 640 de alto)"""
    g = f'<g class="{p}-{cls}" transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="8" rx="330" ry="22" fill="#000" opacity=".22"/>'
    g += f'<rect x="-250" y="-300" width="500" height="300" fill="{wall}"/><rect x="-250" y="-300" width="40" height="300" fill="#000" opacity=".06"/><rect x="-250" y="-30" width="500" height="30" fill="{trim}" opacity=".55"/>'
    g += f'<path d="M-270 -296 L0 -388 L270 -296Z" fill="{wall}" stroke="{trim}" stroke-width="10" stroke-linejoin="round"/><path d="M0 -388 L270 -296 L270 -300 L12 -380Z" fill="#000" opacity=".1"/><circle cx="0" cy="-330" r="20" fill="#2a3a5a" stroke="{trim}" stroke-width="6"/>'
    g += f'<rect x="-100" y="-560" width="200" height="190" fill="{wall}" stroke="{trim}" stroke-width="6"/><path d="M-100 -560 L-70 -600 L70 -600 L100 -560Z" fill="{wall}" stroke="{trim}" stroke-width="6"/><path d="M-60 -600 L-34 -640 L34 -640 L60 -600Z" fill="{wall}" stroke="{trim}" stroke-width="6"/>'
    g += f'<path d="M-6 -690 h12 v34 h-12z M-22 -672 h44 v10 h-44z" fill="{trim}"/><rect x="-100" y="-380" width="200" height="14" fill="{trim}" opacity=".6"/>'
    for sx in (-1, 1):
        g += f'<path d="M{sx * 50 - 30} -430 L{sx * 50 - 30} -520 Q{sx * 50} -556 {sx * 50 + 30} -520 L{sx * 50 + 30} -430Z" fill="#241a2e"/>'
    g += f'<g id="{p}-bell"><path d="M-22 -440 Q-24 -480 0 -490 Q24 -480 22 -440Z" fill="#c8963a"/><circle cx="0" cy="-436" r="6" fill="#6a4814"/></g>'
    g += f'<path d="M-58 0 L-58 -140 Q0 -204 58 -140 L58 0Z" fill="{trim}"/>'
    g += f'<path d="M-46 0 L-46 -134 Q0 -188 46 -134 L46 0Z" fill="{"#ffcf7a" if open_ else door}"/>'
    if not open_: g += f'<path d="M0 -176 L0 0 M-46 -80 L46 -80" stroke="#2a1a10" stroke-width="4"/><circle cx="-12" cy="-60" r="4" fill="#d9a441"/><circle cx="12" cy="-60" r="4" fill="#d9a441"/>'
    for sx in (-1, 1):
        g += f'<path d="M{sx * 160 - 20} -100 L{sx * 160 - 20} -190 Q{sx * 160} -222 {sx * 160 + 20} -190 L{sx * 160 + 20} -100Z" fill="#2c4468" stroke="{trim}" stroke-width="6"/>'
    g += f'<path d="M-130 0 L130 0 L150 14 L-150 14Z" fill="#d8ccb2"/><path d="M-110 14 L110 14 L130 28 L-130 28Z" fill="#c8bca0"/>'
    return g + '</g>'

def casas(p, y, seed=3, x0=-60, x1=1140, hmin=150, hmax=250, wmin=170, wmax=270, op=1.0, cls="cas"):
    """hilera de casas coloniales de pueblo (de frente, pies en y): paredes de colores, tejado de teja, ventanas con postigos y puertas"""
    r = R(seed); WALLS = ["#f2e6c8", "#e8c27a", "#eab09a", "#8fc4bc", "#a9c8e8", "#f6efdc", "#d9a8b8", "#c8d890"]; o = ""; x = x0
    while x < x1:
        w = r.randint(wmin, wmax); h = r.randint(hmin, hmax); wc = r.choice(WALLS); ro = r.choice(["#b5522f", "#a8452f", "#c4623c"])
        o += f'<g class="{p}-{cls}" opacity="{op}"><rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="{wc}"/><rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="#000" opacity=".04"/><rect x="{x}" y="{y - 24}" width="{w}" height="24" fill="#000" opacity=".1"/>'
        o += _tile(x - 6, y - h - 4, x + w + 6, y - h - 52, ro, "#5a2a18", 5)
        nwin = 2 if w > 200 else 1; doorx = x + w * (.5 if nwin == 1 else .34)
        o += f'<rect x="{doorx - 24:.0f}" y="{y - 120}" width="48" height="120" rx="2" fill="#5a3a22"/><path d="M{doorx:.0f} {y - 120} L{doorx:.0f} {y}" stroke="#2a1a10" stroke-width="3"/>'
        for q in range(nwin):
            wx = x + w * (.78 if nwin == 2 else .2) if q == 0 else x + w * .12
            if nwin == 2 and q == 1: wx = x + w * .1
            o += f'<rect x="{wx:.0f}" y="{y - h + 40}" width="46" height="62" fill="#2c4468"/><rect x="{wx - 12:.0f}" y="{y - h + 40}" width="12" height="62" fill="#3a8a5a"/><rect x="{wx + 46:.0f}" y="{y - h + 40}" width="12" height="62" fill="#3a8a5a"/><rect x="{wx - 4:.0f}" y="{y - h + 102}" width="54" height="7" fill="#6a4426"/>'
        o += '</g>'; x += w + r.randint(-6, 8)
    return o

def banderines(p, x0, y0, x1, y1, n=14, sag=44, cls="ban", seed=2, cols=("#e8453a", "#f2c14e", "#3a7ad8", "#fff3d6", "#3aa86a"), size=46):
    """cuerda con banderines triangulares colgando entre (x0,y0) y (x1,y1): cada banderín = <g transform><g class=\"{p}-{cls}\">"""
    r = R(seed); o = f'<path d="M{x0} {y0} Q{(x0 + x1) / 2} {(y0 + y1) / 2 + sag * 2} {x1} {y1}" stroke="#4a3a2a" stroke-width="3" fill="none"/>'
    for k in range(n):
        t = (k + .5) / n; xx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * (x0 + x1) / 2 + t * t * x1; yy = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * ((y0 + y1) / 2 + sag * 2) + t * t * y1
        o += f'<g transform="translate({xx:.0f},{yy:.0f})"><g class="{p}-{cls}"><path d="M-{size * .5:.0f} 0 L{size * .5:.0f} 0 L0 {size * 1.1:.0f}Z" fill="{cols[k % len(cols)]}"/></g></g>'
    return o

def BG_YARE(p, pal="fiesta", seed=3, hz=1080, sun_xy=None, church=None, ban=True, scr=.5, houses=True, cob=True, far=True):
    """pueblo de Yare en día de fiesta: cielo, cerros, casas coloniales (.cas), iglesia opcional (church=(x,y,s)), plaza empedrada (.cob) y banderines (.ban); scrim tras los subtítulos.
    pal: fiesta|tarde|amber|dusk (los colores de casas/cerros toman el tinte de la paleta)"""
    c = PAL[pal]; tn = c["tint"]; r = R(seed)
    s = defs(p, pal) + sky(p, pal)
    if sun_xy: s += sun(p, *sun_xy)
    s += clouds(p, seed + 3, [250, 430, 600], "#ffffff", .5 if pal in ("fiesta", "tarde") else .12)
    hl = {"fiesta": [("#6fae8a", 250, "#cfe8c0"), ("#4a8f6a", 170, "#a8d49a")], "tarde": [("#5a8a6a", 250, "#e8d49a"), ("#3f7458", 170, "#c8b87a")],
          "amber": [("#3a2412", 250, "#a86a2a"), ("#2a180a", 170, "#8a5018")], "dusk": [("#5a3a5a", 250, "#f2b08a"), ("#3a2a44", 170, "#c97a6a")]}[pal]
    inner = mountains(p, hz - 90, hl) + hills(p, hz - 30, {"fiesta": "#3f7a52", "tarde": "#376a4a", "amber": "#1a0e08", "dusk": "#2a1c30"}[pal], seed + 2, 40)
    if houses:
        inner += casas(p, hz + 10, seed + 4, -60, 1140, 110, 170, 150, 220, .78, "cas0") + casas(p, hz + 74, seed + 5, -80, 1160, 150, 240, 170, 270, 1.0, "cas")
    if church: inner += iglesia_yare(p, *church, open_=False)
    s += f'<g filter="url(#{p}-t-{tn})">{inner}</g>' if tn and pal in ("tarde",) else inner
    gcol = {"fiesta": ("#b8a584", "#8a7a5c"), "tarde": ("#a8906a", "#6a5238"), "amber": ("#3a2412", "#150b06"), "dusk": ("#4a3848", "#1a1220")}[pal]
    s += f'<defs><linearGradient id="{p}-pl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{gcol[0]}"/><stop offset="1" stop-color="{gcol[1]}"/></linearGradient></defs><rect y="{hz + 74}" width="1080" height="{1946 - hz - 74}" fill="url(#{p}-pl)"/>'
    if cob:
        cc = {"fiesta": ("#c8b68e", "#b6a47c", "#a89570"), "tarde": ("#b89a6a", "#a8895a", "#987a4c"), "amber": ("#4a2c14", "#3a2210", "#2a180a"), "dusk": ("#5a4658", "#4a3848", "#3a2a38")}[pal]
        s += empedrado(p, hz + 120, 1940, seed, cc, {"fiesta": "#efe3c4", "tarde": "#e8cf9a", "amber": "#a86a2a", "dusk": "#a08aa0"}[pal], -40, 1120, gcol[1], 10, 40)
    if ban:
        bc = ("#e8453a", "#f2c14e", "#3a7ad8", "#fff3d6", "#3aa86a") if pal in ("fiesta", "tarde") else ("#c8602a", "#d9a441", "#8a4a2a", "#e8c8a0", "#9a5a2a")
        s += banderines(p, -20, 600, 1100, 640, 16, 52, "ban", seed, bc, 52) + banderines(p, -20, 700, 1100, 690, 16, 40, "ban", seed + 1, bc[::-1], 46)
    if scr: s += scrim(p, 740, 1130, scr, "#101830" if pal in ("fiesta", "tarde") else "#0c0806")
    return s

def BGYJS(p, d, ban=True, sway=5):
    """vida de fondo de BG_YARE: banderines al viento, nubes que derivan, cerros en parallax"""
    js = FT(f".{p}-cl", {"x": -50}, {"x": 50, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-mt0", {"x": -14}, {"x": 14, "duration": d, "ease": "none"}, 0) + FT(f".{p}-mt1", {"x": 10}, {"x": -10, "duration": d, "ease": "none"}, 0)
    if ban: js += FT(f".{p}-ban", {"rotation": -sway, "svgOrigin": "0 0"}, {"rotation": sway, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.2)), "stagger": .06}, 0)
    return js

def maraca(x, y, s=1.0, rot=0, cls=None, col="#d9a441", pat="#c8201a"):
    """maraca de calabaza con mango y flecos"""
    c = f' class="{cls}"' if cls else ""
    return (f'<g{c} transform="translate({x},{y}) rotate({rot}) scale({s})"><rect x="-6" y="0" width="12" height="70" rx="5" fill="#6a4426"/><ellipse cx="0" cy="-40" rx="38" ry="52" fill="{col}"/><ellipse cx="-10" cy="-52" rx="12" ry="22" fill="#fff" opacity=".22"/>'
            f'<path d="M-34 -52 Q0 -26 34 -52 M-36 -30 Q0 -4 36 -30" stroke="{pat}" stroke-width="7" fill="none"/><circle cx="0" cy="-70" r="7" fill="{pat}"/><path d="M-10 70 l-6 22 M0 70 l0 26 M10 70 l6 22" stroke="{pat}" stroke-width="4" stroke-linecap="round"/></g>')

def sacerdote(i, p, x, y, s=1.0, face="front", state="calm", flip=1, tint=None, **kw):
    """sacerdote con alba blanca y capa pluvial dorada (Corpus Christi); rig de person ({i}-aL/-aR para alzar los brazos)"""
    gold, gdk = "#e8c25a", "#b5873a"
    bx = (f'<path d="M-46 -226 L46 -226 L74 -6 Q0 14 -74 -6Z" fill="#f6f1e6"/><path d="M-46 -226 L-8 -226 L-24 -4 L-74 -6Z M46 -226 L8 -226 L24 -4 L74 -6Z" fill="{gold}"/>'
          f'<path d="M-46 -226 Q-60 -150 -74 -6 M46 -226 Q60 -150 74 -6" stroke="{gdk}" stroke-width="5" fill="none"/><path d="M-30 -220 Q-40 -120 -50 -12 M30 -220 Q40 -120 50 -12" stroke="#fff3c0" stroke-width="6" fill="none" stroke-dasharray="3 12" stroke-linecap="round"/>'
          f'<path d="M-9 -214 h18 v30 h28 v16 h-28 v70 h-18 v-70 h-28 v-16 h28z" fill="#fff3c0" opacity=".0"/><path d="M-16 -230 L0 -208 L16 -230" stroke="{gdk}" stroke-width="6" fill="none"/>')
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#d9b18f", hair="#e0ddd6", shirt=gold, pants="#f6f1e6", flip=flip, tint=tint, old=True, bext=bx, **kw)

def hisopo(x, y, s=1.0, rot=0, cls=None):
    """hisopo (aspersorio) de agua bendita: mango de plata con bola agujereada"""
    c = f' class="{cls}"' if cls else ""
    return f'<g{c} transform="translate({x},{y}) rotate({rot}) scale({s})"><rect x="-5" y="0" width="10" height="120" rx="4" fill="#c8ccd4" stroke="#7a808c" stroke-width="2"/><circle cx="0" cy="-8" r="22" fill="#d8dce4" stroke="#7a808c" stroke-width="3"/>' + "".join(f'<circle cx="{dx}" cy="{dy - 8}" r="2.6" fill="#7a808c"/>' for dx, dy in ((-9, -8), (8, -10), (0, 6), (-4, -18), (10, 4))) + '</g>'

def gotas_agua(p, x, y, n=12, seed=3, cls="gw", spread=180, rise=140, col="#bfe4ff"):
    """gotas de agua bendita que salen de (x,y) en abanico"""
    r = R(seed); o = ""
    for k in range(n):
        o += f'<g transform="translate({x + r.randint(-14, 14)},{y})"><g class="{p}-{cls}" opacity="0"><path d="M0 -10 Q8 2 0 10 Q-8 2 0 -10Z" fill="{col}" stroke="#fff" stroke-width="1.5"/></g></g>'
    return o

def GOTASJS(p, t0, cls="gw", dx=-190, dy=240, dur=1.0, stagger=.07):
    """vuelo de las gotas de gotas_agua(): salen de golpe, caen hacia (dx,dy) y se desvanecen"""
    return (FT(f".{p}-{cls}", {"opacity": 0, "x": 0, "y": 0}, {"opacity": 1, "duration": .1, "ease": "none", "stagger": stagger, "immediateRender": True}, round(t0, 3))
            + FT(f".{p}-{cls}", {"x": 0, "y": 0}, {"x": dx, "y": dy, "duration": dur, "ease": "power1.in", "stagger": stagger, "immediateRender": False}, round(t0, 3))
            + TO(f".{p}-{cls}", {"opacity": 0, "duration": .2, "stagger": stagger}, round(t0 + dur - .15, 3)))

def NINO(i, p, x, y, s=1.0, tint=None, state="calm", flip=1, face="front"):
    return person(i, p, x, y, s * .62, "kid", face, state, hat=False, skin="#c18a68", hair="#1a1410", shirt="#e8c25a", pants="#3a4a6a", skirt=None, tint=tint, flip=flip, kidk=True)

def PADRE(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#b07a55", hair="#16100c", shirt="#f1e9d6", pants="#3a4458", mustache=True, tint=tint, flip=flip, **kw)

def MAMA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#c18a68", hair="#1a1410", shirt="#f1e9d6", skirt="#3a6a8a", hairstyle="bun", apron="#e8d8b0", tint=tint, flip=flip, **kw)

def cuna(i, p, x, y, s=1.0, tint=None, pale=True):
    """cuna de madera con un bebé envuelto en una manta ({i}-baby sube y baja al respirar); (x,y) = centro del suelo"""
    skin = "#e8c4a8" if pale else "#d9a581"
    g = f'<g transform="translate({x},{y}) scale({s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + '><ellipse cx="0" cy="8" rx="190" ry="16" fill="#000" opacity=".3"/>'
    g += '<path d="M-150 -40 Q-120 28 -70 12 L70 12 Q120 28 150 -40Z" fill="#6a4426"/><path d="M-150 -40 Q-110 -14 -70 -14 L70 -14 Q110 -14 150 -40" fill="#7a5232"/>'
    g += f'<g id="{i}-baby"><ellipse cx="-20" cy="-44" rx="108" ry="44" fill="#f6f1e6"/><path d="M-100 -50 Q-20 -80 70 -52" stroke="#d8cdb4" stroke-width="5" fill="none"/><circle cx="-92" cy="-66" r="34" fill="{skin}"/><path d="M-110 -80 Q-92 -100 -72 -84" stroke="#2a1c14" stroke-width="5" fill="none"/><path d="M-106 -64 Q-98 -58 -90 -64 M-86 -64 Q-78 -58 -70 -64" stroke="#2a1c14" stroke-width="3.4" fill="none" stroke-linecap="round"/><path d="M-96 -48 Q-88 -42 -80 -48" stroke="#a8503a" stroke-width="3" fill="none" stroke-linecap="round"/></g>'
    g += '<path d="M-150 -40 L-150 -170 M-110 -34 L-110 -150 M-70 -30 L-70 -140 M-30 -28 L-30 -134 M30 -28 L30 -134 M70 -30 L70 -140 M110 -34 L110 -150 M150 -40 L150 -170" stroke="#8a5a30" stroke-width="9" stroke-linecap="round" opacity=".0"/>'
    g += '<path d="M-150 -170 Q0 -190 150 -170" stroke="#8a5a30" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M-150 -40 L-150 -170 M150 -40 L150 -170" stroke="#8a5a30" stroke-width="12" stroke-linecap="round"/>'
    g += '<path d="M-150 -40 Q-150 -30 -140 -22 M150 -40 Q150 -30 140 -22" stroke="#6a4426" stroke-width="10" fill="none"/>'
    return g + '</g>'

def manos_suelo(i, x, y, s=1.0, skin="#a96a48", dk="#7a4430", cuff="#c8201a", trim="#f2c14e"):
    """dos manos de hombre apoyadas en el suelo con las palmas hacia abajo, vistas de frente, con puños de traje rojo, cicatriz y una pulsera de cuentas con cruz (las manos del padre). Origen = centro entre ambas"""
    def mano(sx):
        g = f'<g transform="scale({sx},1)"><rect x="-70" y="-190" width="78" height="120" rx="14" fill="{cuff}"/><rect x="-70" y="-100" width="78" height="14" fill="{trim}"/><rect x="-66" y="-84" width="70" height="36" rx="10" fill="{skin}"/>'
        g += f'<path d="M-62 -46 Q-70 -4 -62 14 Q-40 24 -6 18 Q8 4 4 -46Z" fill="{skin}"/><path d="M-62 -46 Q-70 -4 -62 14 Q-40 24 -6 18 Q8 4 4 -46Z" fill="#000" opacity=".1"/>'
        g += "".join(f'<rect x="{-62 + k * 15}" y="{-2 + (3 if k in (0, 3) else 0)}" width="13" height="{44 - (6 if k in (0, 3) else 0)}" rx="6.5" fill="{skin}"/>' for k in range(4)) + f'<rect x="-76" y="-24" width="13" height="34" rx="6.5" fill="{skin}" transform="rotate(-20 -70 -10)"/>'
        g += f'<path d="M-40 -66 l14 18 M-34 -70 l12 14" stroke="#e8c4a8" stroke-width="4" stroke-linecap="round" opacity=".9"/><path d="M-30 -80 Q-34 -76 -34 -70" stroke="#e8c4a8" stroke-width="3" fill="none"/>'
        g += f'<path d="M-68 -78 Q-30 -66 6 -78" stroke="#6a4426" stroke-width="8" fill="none" stroke-dasharray="0 10" stroke-linecap="round"/><path d="M-60 -62 h6 v12 h-6z" fill="#f6e8c8"/></g>'
        return g
    return f'<g id="{i}" transform="translate({x},{y}) scale({s})"><g transform="translate(-96,0)">{mano(1)}</g><g transform="translate(96,0)">{mano(-1)}</g></g>'

def manos_unidas(i, x, y, s=1.0, skin="#a96a48", kid="#c18a68", cuff="#f1e9d6"):
    """la mano grande de un padre que envuelve la mano pequeña de su hijo (recuerdo cálido); origen = centro de las manos"""
    g = f'<g id="{i}" transform="translate({x},{y}) scale({s})">'
    g += f'<rect x="-250" y="-50" width="190" height="120" rx="20" fill="{cuff}"/><rect x="-80" y="-44" width="40" height="108" fill="{skin}"/>'
    g += f'<path d="M-70 -46 Q-20 -90 70 -66 Q120 -50 110 -10 Q104 40 40 56 Q-30 74 -70 62Z" fill="{skin}"/><path d="M-70 -46 Q-20 -90 70 -66 Q120 -50 110 -10 Q104 40 40 56 Q-30 74 -70 62Z" fill="#000" opacity=".1"/>'
    g += f'<path d="M-40 -38 Q10 -64 60 -48" stroke="#e8c4a8" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M-60 -72 Q-20 -96 20 -86" stroke="#6a4426" stroke-width="9" fill="none" stroke-dasharray="0 11" stroke-linecap="round"/>'
    g += f'<ellipse cx="120" cy="6" rx="30" ry="34" fill="{kid}"/><rect x="30" y="-6" width="104" height="26" rx="12" fill="{kid}"/>'
    g += "".join(f'<rect x="{40 + k * 3}" y="{-40 + k * 20}" width="86" height="24" rx="12" fill="{skin}"/>' for k in range(4)) + '</g>'
    return g

def globo_patrimonio(p, cx, cy, r=250, cls="gp"):
    """globo terráqueo dorado con ramas de laurel: patrimonio de la humanidad (genérico, sin logotipos)"""
    g = f'<g class="{p}-{cls}"><circle cx="{cx}" cy="{cy}" r="{r + 90}" fill="url(#{p}-gold)" opacity=".5"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="#2a64a8"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}-skin)"/>'
    for ex, ey, rx, ry, rot in ((-.28, -.2, .34, .2, -20), (.2, -.3, .3, .16, 12), (-.1, .22, .22, .3, 8), (.4, .18, .16, .2, -10)):
        g += f'<ellipse cx="{cx + ex * r:.0f}" cy="{cy + ey * r:.0f}" rx="{rx * r:.0f}" ry="{ry * r:.0f}" fill="#4aa86a" transform="rotate({rot} {cx + ex * r:.0f} {cy + ey * r:.0f})"/>'
    g += "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="{r * k:.0f}" ry="{r}" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="3"/>' for k in (.35, .7)) + "".join(f'<path d="M{cx - r} {cy + r * k:.0f} Q{cx} {cy + r * k + 30:.0f} {cx + r} {cy + r * k:.0f}" stroke="#fff" stroke-opacity=".25" stroke-width="3" fill="none"/>' for k in (-.5, 0, .5))
    g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#f2c14e" stroke-width="12"/>'
    for sx in (-1, 1):
        for k in range(11):
            a = math.radians(110 + k * 14.5); lx = cx + sx * (r + 52) * math.cos(a) * -1 * 1; ly = cy - (r + 52) * math.sin(a) * -1
            lx = cx + sx * (r + 54) * math.sin(math.radians(20 + k * 14)); ly = cy + (r + 54) * math.cos(math.radians(20 + k * 14))
            g += f'<ellipse cx="{lx:.0f}" cy="{ly:.0f}" rx="12" ry="28" fill="#f2c14e" stroke="#b5873a" stroke-width="3" transform="rotate({sx * (20 + k * 14 - 90) + 90 - 90} {lx:.0f} {ly:.0f})"/>'
    return g + '</g>'

def cruz_svg(x, y, s=1.0, col="#fff3d6", st="#2a0e0a", cls=None):
    c = f' class="{cls}"' if cls else ""
    return f'<g{c} transform="translate({x},{y}) scale({s})"><path d="M-14 -70 h28 v36 h36 v28 h-36 v100 h-28 v-100 h-36 v-28 h36z" fill="{col}" stroke="{st}" stroke-width="4" stroke-linejoin="round"/></g>'


# =========================================================== EP. 19 (3.ª parte): ayudantes de escena
def MAR(p, d, per=.14, deg=16):
    """maracas en las manos de un diablo con los brazos en alto (para person(hold=...)); devuelve (svg, js). Brazos en alto: ARMS(i, 158, -158)"""
    hold = "".join(f'<g class="{p}-mar{k}"><g transform="translate({sx * 93},-312) rotate({sx * 14}) scale(.56)">{maraca(0, 0, 1.0, 0)}</g></g>' for k, sx in ((0, -1), (1, 1)))
    js = "".join(FT(f".{p}-mar{k}", {"rotation": -deg, "svgOrigin": f"{sx * 93} -312"}, {"rotation": deg, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0) for k, sx in ((0, -1), (1, 1)))
    return hold, js

def ARMSUP(i): return ARMS(i, 158, -158)

def KNEELSEQ(p, k0, x, y, s, n, t0, gap=.3, mi0=0, cls="ks"):
    """n diablos de pie que se arrodillan uno a uno (cada hueco = de pie .{p}-{cls}s{k} → arrodillado .{p}-{cls}k{k}); x = lista de posiciones"""
    svg = ""; js = ""
    for k in range(n):
        svg += f'<g transform="translate({x[k]},{y}) scale({s})"><g class="{p}-{cls}s{k}">{_dz_mini((mi0 + k) % 5, arms="up")}</g><g class="{p}-{cls}k{k}" opacity="0">{_dz_mini((mi0 + k) % 5, kneel=True)}</g></g>'
        ta = round(t0 + k * gap, 3)
        js += TO(f".{p}-{cls}s{k}", {"opacity": 0, "duration": .08}, ta) + FT(f".{p}-{cls}k{k}", {"opacity": 0, "y": -50}, {"opacity": 1, "y": 0, "duration": .3, "ease": "bounce.out", "immediateRender": False}, ta)
    return svg, js

def adoquines(p, x0, y0, x1, y1, size=84, seed=3, cols=("#c8b68e", "#b6a47c", "#a89570"), hl="#efe3c4", base="#8a7a5c"):
    """suelo empedrado visto desde arriba (cenital): rejilla de adoquines redondeados"""
    r = R(seed); o = f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{base}"/>'; yy = y0; row = 0
    while yy < y1:
        xx = x0 - (size / 2 if row % 2 else 0)
        while xx < x1:
            w = size * r.uniform(.86, 1.0); h = size * r.uniform(.78, .92)
            o += f'<rect x="{xx + 3:.0f}" y="{yy + 3:.0f}" width="{w - 6:.0f}" height="{h - 6:.0f}" rx="{size * .22:.0f}" fill="{r.choice(cols)}"/><path d="M{xx + 10:.0f} {yy + 12:.0f} Q{xx + w / 2:.0f} {yy + 4:.0f} {xx + w - 12:.0f} {yy + 12:.0f}" stroke="{hl}" stroke-opacity=".4" stroke-width="3" fill="none" stroke-linecap="round"/>'
            xx += size
        yy += size * .86; row += 1
    return o

def LLUVIA(p, n=44, seed=4, col="#cfe6ff", cls="rn"):
    """gotas de lluvia diagonales (cada una = <g transform><g class=p-cls>)"""
    r = R(seed); o = ""
    for k in range(n): o += f'<g transform="translate({r.randint(-60, 1100)},{r.randint(-120, 1700)})"><g class="{p}-{cls}" opacity="0"><path d="M0 0 L-9 46" stroke="{col}" stroke-width="4" stroke-linecap="round" opacity=".8"/></g></g>'
    return o

def LLUVIAJS(p, t0, d, cls="rn", per=.8, fall=1900):
    n = max(1, int((d - t0) / per))
    return (FT(f".{p}-{cls}", {"opacity": 0, "y": -140}, {"opacity": 1, "duration": .01, "immediateRender": True}, t0)
            + FT(f".{p}-{cls}", {"y": -140, "x": 40}, {"y": fall, "x": -160, "duration": per, "ease": "none", "repeat": n, "stagger": {"each": .02, "from": "random"}}, t0))

def GLOWBOX(p, cx, cy, r, col="#ffd27a", op=.5, k=0, cls="gl"): return glowc(p, cx, cy, r, col, op, k, cls)
# =========================================================== ESCENAS 1–12 · el gancho, el jueves de Corpus en Yare, el traje y la máscara, los promeseros
# ---------------------------------------------------------------- 1 · la máscara en primer plano (gancho)
def s01():
    p = "s01"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 1, 1080, (900, 700, 56), (540, 1130, .78), scr=.45) + glowc(p, 540, 1350, 560, "#ffd27a", .55, 1, "gl")
    s += MV(f"{p}m", mascara(f"{p}mm", 0, 0, 1.0, 0))
    html, css = TITLE2(p, "LOS DIABLOS", "QUE SE ARRODILLAN", 292, 100, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + BGYJS(p, d) + MOVE(f"{p}m", 540, 540, 0, .55, 1390, 1390, .7, 1.4, "back.out(1.5)") + MOVE(f"{p}m", 540, 540, .55, d, 1390, 1390, 1.4, 1.52, "none", False)
    js += SWAY(f"#{p}mm", 3, d, "0 0") + FLK(f".{p}-gl", d, .6, 1.0, .14, 1) + TIN(f"#{p}-t", .15, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 2 · los diablos salen a bailar por las calles
def s02():
    p = "s02"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 2, 1080, (170, 690, 56), None, scr=.5)
    s += diablos_fila(p, 1380, 8, 5, .62, "dz", -10, 1090, .12, False, "up", False, 10) + diablos_fila(p, 1540, 6, 6, .86, "dza", 0, 1080, .12, False, "up", False, 12)
    s += MV(f"{p}a", danzante(f"{p}a", p, 0, 0, 1.0, "front", "calm", 1, None, 0)) + MV(f"{p}b", danzante(f"{p}b", p, 0, 0, 1.0, "front", "calm", 1, None, 1))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + BGYJS(p, d) + DZJS(p, d, "dz", 12, .32) + DZJS(p, d, "dza", 14, .36, .1)
    js += MOVE(f"{p}a", 250, 330, 0, d, 1800, 1800, 1.25, 1.25) + LEGS(f"{p}a", d, .5, 16, 0, bob=8) + MOVE(f"{p}b", 830, 760, 0, d, 1810, 1810, 1.3, 1.3) + LEGS(f"{p}b", d, .46, 16, .1, bob=8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 3 · y terminan de rodillas
def s03():
    p = "s03"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 3, 1080, None, (540, 1130, .8), scr=.62) + scrim(p, 230, 480, .5, "#101830")
    s += diablos_fila(p, 1440, 6, 7, .8, "kn", 0, 1080, .1, True, "up", False, 10) + arrodillado(f"{p}a", p, 540, 1830, 1.55, 1, None, mask=0, bow=0)
    html, css, jn = NOMBRE(p, "DE RODILLAS", 292, 130, "#ffcf6e", T(p, 0, 15, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + BGYJS(p, d, False) + FT(f".{p}-kn", {"opacity": 0, "y": -40}, {"opacity": 1, "y": 0, "duration": .35, "ease": "bounce.out", "stagger": .1, "immediateRender": False}, T(p, 0, 14, 0))
    js += FT(f"#{p}a-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 16, "duration": .7, "ease": "power2.inOut", "immediateRender": False}, T(p, 0, 16, 0)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · el jueves de Corpus Christi (la custodia)
def s04():
    p = "s04"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 4, 1080, (170, 700, 56), (540, 1130, .78), scr=.35) + glowc(p, 540, 1400, 560, "#ffd27a", .6, 2, "gl") + custodia(f"{p}c", 540, 1400, 1.7, True, True, p)
    html, css = TITLE2(p, "JUEVES DE", "CORPUS CHRISTI", 292, 104, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + BGYJS(p, d) + FT(f"#{p}c-rays", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 30, "duration": d, "ease": "none"}, 0) + FLK(f".{p}-gl", d, .7, 1.0, .14, 4)
    js += FT(f"#{p}c-w", {"opacity": 0, "scale": .8, "svgOrigin": "540 1400"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "back.out(1.5)", "immediateRender": False}, .1) + TIN(f"#{p}-t", .2, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · en San Francisco de Yare, Miranda (mapa)
def s05():
    p = "s05"; d = DUR[p]
    s = defs(p, "night") + sky(p, "night") + stars(p, 5, 60, 900) + glowc(p, 540, 1420, 700, "#2a8f8a", .3, 0, "mg")
    m, (px, py) = mapa_ve(p, 540, 1420, 70, pin=(-66.85, 10.18))
    s += m + f'<g class="{p}-pm">{mascara(f"{p}pm", px, py - 62, .2, 0)}</g>'
    html, css = TITLE2(p, "SAN FRANCISCO", "DE YARE", 292, 104, "#f6f1de", "#ffe08a")
    js = CAMAT(p, px, py, 1.0, 1.3, px, py, 540, 1190) + PULSE(f".{p}-mg", d, .5, 1.0) + RINGS_JS(p, px, py, .25, 3, .45, 1.6, 5, .8, "pr") + TIN(f"#{p}-t", .25, d - .5)
    js += FT(f".{p}-pin", {"scale": .2, "opacity": 0, "svgOrigin": f"{px:.0f} {py:.0f}"}, {"scale": 1, "opacity": 1, "duration": .5, "ease": "back.out(2)", "immediateRender": False}, .15)
    js += FT(f".{p}-pm", {"scale": .2, "opacity": 0, "svgOrigin": f"{px:.0f} {py - 40:.0f}"}, {"scale": 1, "opacity": 1, "duration": .5, "ease": "back.out(2)", "immediateRender": False}, .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · hombres de rojo
def s06():
    p = "s06"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 6, 1080, None, None, scr=.5)
    s += diablos_fila(p, 1300, 10, 11, .5, "dza", -20, 1100, .12, False, "up", False, 8) + diablos_fila(p, 1490, 7, 12, .78, "dzb", -10, 1090, .12, False, "up", False, 10) + diablos_fila(p, 1780, 4, 13, 1.1, "dzc", 20, 1060, .1, False, "up", False, 12)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + BGYJS(p, d) + DZJS(p, d, "dza", 10, .3) + DZJS(p, d, "dzb", 12, .34, .05) + DZJS(p, d, "dzc", 14, .38, .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · máscaras de cuernos (primer plano)
def s07():
    p = "s07"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 7, 1080, (900, 700, 56), None, scr=.4) + glowc(p, 540, 1360, 520, "#ffd27a", .5, 3, "gl") + MV(f"{p}m", mascara(f"{p}mm", 0, 0, 1.0, 1))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + BGYJS(p, d, False) + MOVE(f"{p}m", 540, 540, 0, .4, 1400, 1400, .8, 1.5, "back.out(1.4)") + MOVE(f"{p}m", 540, 540, .4, d, 1400, 1400, 1.5, 1.6, "none", False) + SWAY(f"#{p}mm", 4, d, "0 0")
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · cruces y rosarios (el pecho del diablo en primer plano)
def s08():
    p = "s08"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 8, 1080, None, None, scr=.4) + glowc(p, 540, 1500, 520, "#ffd27a", .4, 4, "gl")
    s += MV(f"{p}a", danzante(f"{p}a", p, 0, 0, 1.0, "front", "calm", 1, None, 0))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -20) + BGYJS(p, d, False) + MOVE(f"{p}a", 540, 540, 0, d, 2000, 2060, 3.2, 3.3, "none") + PBREATH(f"{p}a", d, 8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · bailan al son de maracas y tambores
def s09():
    p = "s09"; d = DUR[p]
    hold, hjs = MAR(p, d)
    s = BG_YARE(p, "fiesta", 9, 1080, (900, 700, 56), (540, 1150, .8), scr=.5) + f'<g class="{p}-tb">' + tambor(150, 1880, 1.9) + '</g><g class="{p}-tb">' + tambor(930, 1890, 1.7) + '</g>'
    for k, (x, mi) in enumerate(((330, 0), (540, 1), (750, 2))): s += MV(f"{p}{'abc'[k]}", danzante(f"{p}{'abc'[k]}", p, 0, 0, 1.0, "front", "calm", 1, None, mi, hold=hold))
    s += notes(p, 540, 1220, 6, "nt", "#ffe9a8", 1.2)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + BGYJS(p, d) + hjs + FLOATUP(f".{p}-nt", .1, -380, 20, 2.4, .35, 10, (.6, 1.1))
    for k, (x, y, sc) in enumerate(((290, 1780, 1.4), (540, 1830, 1.55), (790, 1780, 1.4))):
        i = f"{p}{'abc'[k]}"; js += ARMSUP(i) + MOVE(i, x, x + (14 if k % 2 else -14), 0, d, y, y, sc, sc) + LEGS(i, d, .46, 12, k * .05, arms=(), bob=9)
    js += FT(f".{p}-tb", {"y": 0}, {"y": -10, "duration": .23, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .23))}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · se llaman promeseros (un diablo camina hacia nosotros)
def s10():
    p = "s10"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 10, 1080, (170, 700, 56), (540, 1130, .78), scr=.5) + MV(f"{p}a", danzante(f"{p}a", p, 0, 0, 1.0, "front", "calm", 1, None, 0))
    html, css, jn = TITLE_ONE(p, "LOS PROMESEROS", 292, 112, "#f6f1de", T(p, 3, 2, -.1), d - .5)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + BGYJS(p, d) + MOVE(f"{p}a", 540, 540, 0, d, 1640, 1830, .95, 1.55, "power1.out") + LEGS(f"{p}a", d, .52, 16, 0, bob=8) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · cada uno le pidió un favor al Santísimo (reza arrodillado; la máscara a su lado)
def s11():
    p = "s11"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 11, 1080, None, None, scr=.5) + glowc(p, 540, 700, 420, "#ffd27a", .6, 5, "gl") + custodia(f"{p}c", 540, 700, .62, True, True, p)
    s += arrodillado(f"{p}a", p, 470, 1760, 1.55, 1, None, mask=None, bow=10) + mascara(f"{p}mk", 790, 1740, .42, 0, -1)
    html, css, jn = NOMBRE(p, "UN FAVOR", 292, 150, "#ffcf6e", T(p, 3, 8, -.15), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + BGYJS(p, d, False) + FT(f"#{p}c-rays", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 24, "duration": d, "ease": "none"}, 0) + FLK(f".{p}-gl", d, .7, 1.0, .14, 11)
    js += FT(f"#{p}c-w", {"opacity": 0, "y": -40}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out", "immediateRender": False}, .2) + FT(f"#{p}a-head", {"rotation": 10, "svgOrigin": "0 40"}, {"rotation": 4, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 12 · y baila para cumplir su promesa
def s12():
    p = "s12"; d = DUR[p]
    hold, hjs = MAR(p, d)
    s = BG_YARE(p, "fiesta", 12, 1080, (900, 700, 56), (540, 1130, .85), scr=.5) + MV(f"{p}a", danzante(f"{p}a", p, 0, 0, 1.0, "front", "calm", 1, None, 0, hold=hold)) + notes(p, 540, 1260, 6, "nt", "#ffe9a8", 1.2)
    html, css, jn = NOMBRE(p, "UNA PROMESA", 292, 130, "#ffcf6e", T(p, 3, 13, -.15), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + BGYJS(p, d) + hjs + ARMSUP(f"{p}a") + MOVE(f"{p}a", 520, 560, 0, d, 1790, 1790, 1.45, 1.5) + LEGS(f"{p}a", d, .46, 14, 0, arms=(), bob=10) + FLOATUP(f".{p}-nt", .1, -380, 20, 2.4, .35, 10, (.6, 1.1)) + jn
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 13–22 · la promesa por la lluvia, el cura sin fieles, el permiso, la iglesia, el Santísimo, los diablos se arrodillan
# ---------------------------------------------------------------- 13 · una promesa por la lluvia (tierra seca → nubes → lluvia)
def s13():
    p = "s13"; d = DUR[p]; r = R(13)
    s = defs(p, "fiesta") + sky(p, "fiesta") + f'<g class="{p}-sn">{sun(p, 880, 700, 64)}</g>' + clouds(p, 13, [330, 520], "#ffffff", .45)
    s += mountains(p, 1060, [("#9aa46a", 220, "#e8dca0"), ("#7a8a50", 150, "#c8c07a")]) + hills(p, 1090, "#8a7a48", 13, 30) + f'<rect y="1090" width="1080" height="860" fill="#b8905a"/>'
    for k in range(38):
        x, y = r.randint(-40, 1100), r.randint(1130, 1930); pts = [(x, y)]
        for _ in range(r.randint(3, 5)): x += r.randint(-70, 70); y += r.randint(15, 70); pts.append((x, y))
        s += f'<path d="M{" L".join(f"{a} {b}" for a, b in pts)}" stroke="#6a4a28" stroke-width="{r.randint(3, 7)}" fill="none" stroke-linejoin="round" opacity=".7"/>'
    s += '<path d="M180 1150 L186 1000 M186 1000 L130 930 M186 1000 L240 940 M186 1040 L120 1000 M150 960 L110 900" stroke="#4a3220" stroke-width="12" fill="none" stroke-linecap="round"/>'
    s += clouds(p, 23, [290, 420, 560], "#4a5876", 0.0, "dk") + f'<rect class="{p}-dkv" width="1080" height="1920" fill="#14223a" opacity="0"/>' + scrim(p, 740, 1130, .45, "#2a1a10")
    s += arrodillado(f"{p}a", p, 540, 1800, 1.5, 1, None, mask=None, bow=-6) + LLUVIA(p, 56, 7)
    tr = T(p, 4, 9, -.3)
    html, css, jn = NOMBRE(p, "POR LA LLUVIA", 292, 120, "#ffcf6e", T(p, 4, 6, -.1), d - .5)
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + FT(f".{p}-cl", {"x": -40}, {"x": 40, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-dk", {"opacity": 0, "x": -140}, {"opacity": .92, "x": 0, "duration": 1.2, "ease": "power1.out", "immediateRender": False}, round(max(.2, tr - .8), 3)) + FT(f".{p}-dkv", {"opacity": 0}, {"opacity": .4, "duration": 1.2, "immediateRender": False}, round(max(.2, tr - .6), 3))
    js += TO(f".{p}-sn", {"opacity": .15, "duration": 1.0}, round(max(.2, tr - .6), 3)) + LLUVIAJS(p, tr, d) + FT(f"#{p}a-head", {"rotation": -6, "svgOrigin": "0 40"}, {"rotation": -16, "duration": 1.0, "ease": "power2.inOut", "immediateRender": False}, round(max(.2, tr - .6), 3)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · otros, de un cura sin fieles (iglesia vacía)
def s14():
    p = "s14"; d = DUR[p]
    s = defs(p, "dawn") + iglesia_int(p, True, 4, "#6a5440", "#3a2412", True) + MV(f"{p}c", cura(f"{p}c", p, 0, 0, 1.0, 1, None, "front", True, "sad"))
    html, css = TITLE2(p, "UN CURA", "SIN FIELES", 292, 118, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 10) + FLK(f".{p}-cd", d, .6, 1.0, .14, 14) + MOVE(f"{p}c", 540, 540, 0, d, 1900, 1800, 1.55, 1.75, "power1.out") + IDLE(f"{p}c", d, 1.6, 3.0) + PBREATH(f"{p}c", d, 5) + TIN(f"#{p}-t", T(p, 4, 12, -.2), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 15 · «Si no hay creyentes…» (el cura habla en voz alta)
def s15():
    p = "s15"; d = DUR[p]
    s = defs(p, "dawn") + iglesia_int(p, True, 4, "#6a5440", "#3a2412", True) + MV(f"{p}c", cura(f"{p}c", p, 0, 0, 1.0, 1, None, "front", True, "calm"))
    gs, gj = GLOBOTXT(p, "gl", "SI NO HAY CREYENTES…", 540, 560, T(p, 4, 18, -.1), None, 50)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 0) + FLK(f".{p}-cd", d, .6, 1.0, .14, 15) + MOVE(f"{p}c", 540, 540, 0, d, 2010, 2010, 2.2, 2.35, "none") + TALK(f"{p}c", d, T(p, 4, 18, 0)) + PBREATH(f"{p}c", d, 6) + gj
    return wrap(p, s + gs, js)

# ---------------------------------------------------------------- 16 · «vendrán los diablos»: la puerta se abre y entran en silueta contra la luz
def s16():
    p = "s16"; d = DUR[p]
    arch = "M190 1560 L190 820 Q540 380 890 820 L890 1560Z"
    s = f'<clipPath id="{p}-arch"><path d="{arch}"/></clipPath><g clip-path="url(#{p}-arch)">' + BG_YARE(p, "fiesta", 16, 1080, (540, 900, 60), None, scr=0) + diablos_fila(p, 1520, 5, 21, .95, "dz", 200, 880, .1, False, "up", False, 8) + '</g>'
    s += f'<path d="M0 0H1080V1920H0Z {arch}" fill="#2a1a12" fill-rule="evenodd"/><path d="{arch}" fill="none" stroke="#6a4426" stroke-width="26"/><path d="M190 1560 L890 1560 L1080 1920 L0 1920Z" fill="#3a2412"/><path d="M200 1566 L880 1566 L1010 1920 L70 1920Z" fill="#ffe9b0" opacity=".26"/>'
    s += scrim(p, 740, 1130, .5, "#101830")
    js = CAMAT(p, 540, 1150, 1.0, 1.16, 540, 1150) + BGYJS(p, d, True, 4) + DZJS(p, d, "dz", 10, .3) + FT(f".{p}-cl", {"x": -40}, {"x": 40, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · antes de bailar, piden permiso al párroco
def s17():
    p = "s17"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 17, 1080, (170, 700, 56), (540, 1150, .9), scr=.5) + diablos_fila(p, 1440, 7, 17, .7, "dz", 0, 1080, .1, False, "up", False, 8)
    s += sacerdote(f"{p}s", p, 730, 1680, 1.35, "front", "calm") + arrodillado(f"{p}a", p, 320, 1760, 1.4, 1, None, mask=0, bow=6)
    html, css, jn = TITLE_ONE(p, "PIDEN PERMISO", 292, 118, "#f6f1de", T(p, 5, 3, -.2), d - .5)
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + BGYJS(p, d) + DZJS(p, d, "dz", 6, .5) + FT(f"#{p}a-head", {"rotation": 6, "svgOrigin": "0 40"}, {"rotation": 26, "duration": .8, "ease": "power2.inOut", "immediateRender": False}, T(p, 5, 4, 0))
    js += PERS(f"{p}s", d, 1.0, 3.0, (1.5,), 3) + FT(f"#{p}s-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -70, "duration": .6, "ease": "power2.out", "immediateRender": False}, T(p, 5, 5, 0)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · que los rocía con agua bendita
def s18():
    p = "s18"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 18, 1080, (900, 700, 56), (540, 1150, .9), scr=.5)
    s += arrodillado(f"{p}c", p, 250, 1650, 1.0, 1, None, mask=3, bow=16) + arrodillado(f"{p}a", p, 170, 1790, 1.2, 1, None, mask=0, bow=18) + arrodillado(f"{p}b", p, 400, 1780, 1.2, 1, None, mask=1, bow=18)
    s += sacerdote(f"{p}s", p, 760, 1700, 1.4, "front", "calm", hold=f'<g id="{p}s-hs">{hisopo(-169, -233, .9, -90)}</g>')
    s += gotas_agua(p, 520, 1360, 12, 3, "gw") + gotas_agua(p, 520, 1360, 12, 5, "gx") + glowc(p, 300, 1500, 300, "#bfe4ff", .16, 6, "gl")
    ta = T(p, 5, 9, -.1)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + BGYJS(p, d) + ARMS(f"{p}s", 100, 0) + PERS(f"{p}s", d, 1.0, 3.0, (1.5,), 3)
    js += FT(f"#{p}s-hs", {"rotation": 10, "svgOrigin": "-169 -233"}, {"rotation": -40, "duration": .22, "ease": "sine.inOut", "yoyo": True, "repeat": 7}, round(max(.1, ta - .1), 3))
    js += GOTASJS(p, ta, "gw", -300, 220, 1.0, .06) + GOTASJS(p, round(ta + .85, 3), "gx", -300, 260, 1.0, .06) + FLK(f".{p}-gl", d, .5, 1.0, .12, 18)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · bailan hasta la iglesia (de espaldas, camino de la fachada)
def s19():
    p = "s19"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 19, 1080, (170, 700, 56), (540, 1160, .95), scr=.5) + glowc(p, 540, 1000, 300, "#ffd27a", .4, 7, "gl")
    xs0 = (130, 330, 540, 750, 950); xs1 = (220, 380, 540, 700, 860)
    for k in range(5): s += MV(f"{p}{k}", danzante(f"{p}{k}", p, 0, 0, 1.0, "back", "calm", 1, None, k))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -20) + BGYJS(p, d)
    for k in range(5): js += MOVE(f"{p}{k}", xs0[k], xs1[k], 0, d, 1880 - (k % 2) * 40, 1600 - (k % 2) * 40, 1.55, .95, "power1.out") + LEGS(f"{p}{k}", d, .5, 14, k * .06, bob=8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 20 · allí el sacerdote muestra el Santísimo
def s20():
    p = "s20"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 20, 1080, (170, 700, 56), (540, 1250, 1.1), scr=.45)
    s += sacerdote(f"{p}s", p, 540, 1660, 1.35, "front", "calm") + glowc(p, 540, 1470, 440, "#ffd27a", .7, 8, "gl") + custodia(f"{p}c", 540, 1470, .8, True, True, p)
    s += diablos_fila(p, 2000, 2, 20, 1.3, "dz", -80, 330, .04, False, "down", True, 4) + diablos_fila(p, 2000, 2, 21, 1.3, "dz", 750, 1160, .04, False, "down", True, 4)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + BGYJS(p, d, False) + ARMS(f"{p}s", -55, 55) + PERS(f"{p}s", d, 1.0, 3.0, (1.5,), 3) + FT(f"#{p}c-rays", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 28, "duration": d, "ease": "none"}, 0) + FLK(f".{p}-gl", d, .7, 1.0, .14, 20)
    js += FT(f"#{p}c-w", {"opacity": 0, "y": 70, "scale": .85, "svgOrigin": "540 1470"}, {"opacity": 1, "y": 0, "scale": 1, "duration": .6, "ease": "back.out(1.5)", "immediateRender": False}, .15)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · y los diablos, uno a uno… (se arrodillan en cadena)
def s21():
    p = "s21"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 21, 1080, (900, 700, 56), (540, 1170, .85), scr=.5) + glowc(p, 540, 1040, 260, "#ffd27a", .5, 9, "gl")
    ks, kj = KNEELSEQ(p, 0, (130, 340, 540, 740, 950), 1650, 1.15, 5, .9, .32, 0)
    s += ks
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + BGYJS(p, d, False) + kj + FLK(f".{p}-gl", d, .6, 1.0, .14, 21)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · se arrodillan (todos, bajo la luz de la custodia)
def s22():
    p = "s22"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 22, 1080, None, None, scr=.5) + glowc(p, 540, 700, 520, "#ffd27a", .65, 10, "gl") + custodia(f"{p}c", 540, 700, .7, True, True, p)
    s += diablos_fila(p, 1330, 8, 22, .5, "kn", -10, 1090, .1, True, "up", False, 8) + diablos_fila(p, 1500, 6, 23, .75, "kn", 0, 1080, .1, True, "up", False, 10) + diablos_fila(p, 1790, 4, 24, 1.05, "kn", 30, 1050, .08, True, "up", False, 12)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + FT(f"#{p}c-rays", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 24, "duration": d, "ease": "none"}, 0) + FLK(f".{p}-gl", d, .7, 1.0, .14, 22) + FT(f".{p}-cl", {"x": -40}, {"x": 40, "duration": d, "ease": "none"}, 0)
    js += FT(f".{p}-kn", {"y": -30, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .3, "ease": "bounce.out", "stagger": .05, "immediateRender": False}, .05)
    return wrap(p, s, js)
# =========================================================== ESCENAS 23–32 · postrados, el bien y el mal, de frente al Santísimo, UNESCO y el inicio de la minihistoria
# ---------------------------------------------------------------- 23 · se postran boca abajo (vista desde arriba, el sacerdote bendice)
def s23():
    p = "s23"; d = DUR[p]
    s = adoquines(p, -40, -40, 1120, 1960, 84, 23) + cenit_diablos(p, 540, 1380, 4, 3, 230, 250, 23, "cz")
    s += (f'<g transform="translate(540,610)"><ellipse cy="14" rx="132" ry="110" fill="#000" opacity=".22"/><ellipse rx="120" ry="102" fill="#e8c25a" stroke="#b5873a" stroke-width="6"/>'
          f'<path d="M-118 4 Q0 70 118 4" stroke="#fff3c0" stroke-width="7" fill="none" stroke-dasharray="3 11" stroke-linecap="round"/><path d="M0 -102 L0 -30 M0 30 L0 102" stroke="#b5873a" stroke-width="8"/>'
          f'<rect x="-92" y="28" width="30" height="96" rx="15" fill="#f6f1e6" transform="rotate(14 -77 28)"/><rect x="62" y="28" width="30" height="96" rx="15" fill="#f6f1e6" transform="rotate(-14 77 28)"/>'
          f'<circle r="42" fill="#e0ddd6"/><ellipse cx="0" cy="12" rx="22" ry="16" fill="#d9b18f"/></g>')
    s += glowc(p, 540, 805, 340, "#ffd27a", .6, 12, "gl") + custodia(f"{p}c", 540, 805, .42, True, True, p) + RINGS_SVG(p, 540, 805, 3, "#ffe0a0", "ring", 3)
    js = CAM(p, 1.14, 1.0, 0, 0, 0, 0) + FT(f"#{p}c-rays", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 30, "duration": d, "ease": "none"}, 0) + FLK(f".{p}-gl", d, .7, 1.0, .14, 23) + RINGS_JS(p, 540, 805, .2, 3, .8, 2.6, 7, .6, "ring")
    js += FT(f".{p}-cz", {"opacity": 0, "y": -40, "scale": .9}, {"opacity": 1, "y": 0, "scale": 1, "duration": .45, "ease": "power2.out", "stagger": .16, "immediateRender": False}, .25)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 24 · el bien venciendo al mal (la luz de la custodia inclina la máscara)
def s24():
    p = "s24"; d = DUR[p]
    s = defs(p, "dusk") + sky(p, "dusk") + rays(p, 540, 1160, 9, "#fff3c9", .18, 80, 1800) + glowc(p, 540, 1160, 760, "#ffd27a", .6, 11, "gl")
    s += custodia(f"{p}c", 540, 1160, 1.5, True, True, p) + MV(f"{p}m", mascara(f"{p}mm", 0, 0, 1.0, 0)) + scrim(p, 740, 1130, .4, "#201028")
    html, css = TITLE2(p, "EL BIEN", "VENCE AL MAL", 292, 118, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + FT(f"#{p}c-rays", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 36, "duration": d, "ease": "none"}, 0) + FLK(f".{p}-gl", d, .7, 1.0, .14, 24)
    js += MOVE(f"{p}m", 540, 540, 0, d, 1620, 1740, .9, .75, "power1.inOut") + FT(f"#{p}mm", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -16, "duration": d, "ease": "power1.inOut"}, 0) + TIN(f"#{p}-t", T(p, 7, 12, -.2), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 25 · siempre de frente al Santísimo (de espaldas a nosotros)
def s25():
    p = "s25"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 25, 1080, (170, 700, 56), (540, 1140, .78), scr=.5) + glowc(p, 540, 1000, 300, "#ffd27a", .5, 13, "gl")
    s += diablos_fila(p, 1320, 8, 25, .6, "dza", -10, 1090, .1, False, "up", True, 8) + diablos_fila(p, 1500, 6, 26, .86, "dzb", 0, 1080, .1, False, "up", True, 10) + diablos_fila(p, 1790, 4, 27, 1.15, "dzc", 30, 1050, .08, False, "up", True, 12)
    html, css = TITLE2(p, "DE FRENTE", "AL SANTÍSIMO", 292, 112, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + BGYJS(p, d) + DZJS(p, d, "dza", 10, .3) + DZJS(p, d, "dzb", 12, .34, .05) + DZJS(p, d, "dzc", 14, .38, .1) + FLK(f".{p}-gl", d, .6, 1.0, .14, 25) + TIN(f"#{p}-t", T(p, 8, 3, -.2), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · darle la espalda a la gente (la espalda del diablo en primer plano)
def s26():
    p = "s26"; d = DUR[p]
    s = BG_YARE(p, "fiesta", 26, 1080, (900, 700, 56), (540, 1150, .78), scr=.5) + glowc(p, 540, 1000, 300, "#ffd27a", .5, 14, "gl") + MV(f"{p}a", danzante(f"{p}a", p, 0, 0, 1.0, "back", "calm", 1, None, 0))
    html, css = TITLE2(p, "LA ESPALDA", "A LA GENTE", 292, 112, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + BGYJS(p, d, False) + MOVE(f"{p}a", 540, 540, 0, d, 1960, 1990, 2.1, 2.2, "none") + PBREATH(f"{p}a", d, 8) + FLK(f".{p}-gl", d, .6, 1.0, .14, 26) + TIN(f"#{p}-t", T(p, 8, 10, -.2), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · en 2012, la UNESCO reconoció… (el documento con su sello)
def s27():
    p = "s27"; d = DUR[p]
    s = defs(p, "tarde") + sky(p, "tarde") + rays(p, 540, 1500, 9, "#fff3c9", .16, 80, 1800) + glowc(p, 540, 1500, 700, "#ffd27a", .45, 15, "gl")
    s += pliego(p, 540, 1470, 560, 700, 7, "ln", -2, 27) + mascara(f"{p}pm", 540, 1290, .2, 0)
    s += (f'<g class="{p}-seal" transform="translate(730,1690)"><path d="M-40 40 L-70 150 L-30 124 L0 160 L20 40Z" fill="#c8201a"/><path d="M40 40 L70 150 L30 124 L0 160 L-20 40Z" fill="#a8180f"/><circle r="84" fill="#f2c14e" stroke="#b5873a" stroke-width="8"/>'
          f'<circle r="64" fill="none" stroke="#fff3c0" stroke-width="5" stroke-dasharray="2 10" stroke-linecap="round"/><path d="M0 -44 L13 -14 L46 -12 L20 8 L29 40 L0 22 L-29 40 L-20 8 L-46 -12 L-13 -14Z" fill="#fff3c0"/></g>')
    html, css = TITLE2(p, "UNESCO", "2012", 292, 150, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + FLK(f".{p}-gl", d, .7, 1.0, .14, 27) + TIN(f"#{p}-t", T(p, 9, 1, -.1), d - .5)
    js += FT(f".{p}-ln", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": .5, "ease": "power1.inOut", "stagger": .18, "immediateRender": False}, .3)
    js += FT(f".{p}-seal", {"opacity": 0, "scale": 1.7, "svgOrigin": "730 1690"}, {"opacity": 1, "scale": 1, "duration": .35, "ease": "back.out(1.6)", "immediateRender": False}, round(min(d - 1.0, 1.7), 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · … como patrimonio de la humanidad (el globo y las máscaras que lo rodean)
def s28():
    p = "s28"; d = DUR[p]
    s = defs(p, "night") + sky(p, "night") + stars(p, 28, 70, 900) + glowc(p, 540, 1440, 700, "#ffd27a", .3, 16, "gl") + globo_patrimonio(p, 540, 1440, 230)
    s += f'<g class="{p}-orb">' + "".join(mascara(f"{p}om{k}", 540 + 345 * math.cos(math.radians(k * 120 - 90)), 1440 + 345 * math.sin(math.radians(k * 120 - 90)), .3, k) for k in range(3)) + '</g>'
    html, css = TITLE2(p, "PATRIMONIO", "DE LA HUMANIDAD", 292, 100, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + FLK(f".{p}-gl", d, .7, 1.0, .14, 28) + FT(f".{p}-orb", {"rotation": 0, "svgOrigin": "540 1440"}, {"rotation": 60, "duration": d, "ease": "power1.inOut"}, 0) + TIN(f"#{p}-t", T(p, 9, 12, -.2), d - .5)
    js += FT(f".{p}-gp", {"opacity": 0, "scale": .8, "svgOrigin": "540 1440"}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "back.out(1.4)", "immediateRender": False}, .1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · MINIHISTORIA (tarjeta ámbar)
def s29():
    p = "s29"; d = DUR[p]
    s = BG_YARE(p, "amber", 29, 1080, None, (540, 1150, .8), scr=.3) + glowc(p, 540, 1300, 460, "#ffcf7a", .5, 1, "gl") + MV(f"{p}a", danzante(f"{p}a", p, 0, 0, 1.0, "front", "calm", 1, "amber", 0))
    s += BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + BGYJS(p, d, True, 3) + MOVE(f"{p}a", 200, 420, 0, d, 1790, 1790, 1.1, 1.1) + LEGS(f"{p}a", d, .52, 14, 0, bob=8) + FLK(f".{p}-gl", d, .6, 1.0, .14, 29)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · un niño que les temía a los diablos (se asoma tras la esquina de la casa)
def s30():
    p = "s30"; d = DUR[p]
    s = BG_YARE(p, "amber", 30, 1080, None, None, scr=.3) + diablos_fila(p, 1500, 5, 30, .85, "dz", 360, 1100, .1, False, "up", False, 10)
    s += NINO(f"{p}n", p, 330, 1790, 1.8, "amber", "scared")
    s += (f'<rect x="-20" y="760" width="300" height="1200" fill="#5a3a22"/><rect x="250" y="760" width="30" height="1200" fill="#3a2412"/><rect x="-20" y="1450" width="300" height="500" fill="#4a2e1a"/>'
          + _tile(-60, 760, 300, 700, "#7a3a22", "#3a1a10", 5) + f'<rect x="40" y="960" width="130" height="170" fill="#ffcf7a" opacity=".85"/><rect x="40" y="960" width="130" height="170" fill="none" stroke="#2a1a10" stroke-width="10"/><path d="M105 960 L105 1130 M40 1045 L170 1045" stroke="#2a1a10" stroke-width="8"/>')
    html, css, jn = NOMBRE(p, "LES TEMÍA", 292, 130, "#ffcf6e", T(p, 10, 7, -.15), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + BGYJS(p, d, True, 3) + DZJS(p, d, "dz", 10, .34) + FT(f"#{p}n-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 6, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + BLINK(f"{p}n", [1.0, 2.2]) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · siguió a su padre (de espaldas, hacia las máscaras)
def s31():
    p = "s31"; d = DUR[p]
    s = BG_YARE(p, "amber", 31, 1080, None, (540, 1150, .8), scr=.3) + diablos_fila(p, 1390, 7, 31, .7, "dz", 0, 1080, .1, False, "up", False, 8)
    s += MV(f"{p}f", PADRE(f"{p}f", p, 0, 0, 1.0, "back", "calm", "amber")) + MV(f"{p}n", NINO(f"{p}n", p, 0, 0, 1.0, "amber", "calm", 1, "back"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + BGYJS(p, d, True, 3) + DZJS(p, d, "dz", 10, .34) + MOVE(f"{p}f", 430, 540, 0, d, 1880, 1640, 1.35, .95, "power1.out") + LEGS(f"{p}f", d, .55, 14, 0, bob=6) + MOVE(f"{p}n", 560, 620, 0, d, 1920, 1680, 1.3, .9, "power1.out") + LEGS(f"{p}n", d, .45, 14, .1, bob=5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 32 · y lo perdió entre las máscaras rojas
def s32():
    p = "s32"; d = DUR[p]
    s = BG_YARE(p, "amber", 32, 1080, None, None, scr=.3) + NINO(f"{p}n", p, 540, 1800, 1.7, "amber", "scared")
    for k, (x, mi) in enumerate(((100, 0), (300, 1), (790, 2), (980, 3))): s += MV(f"{p}d{k}", danzante(f"{p}d{k}", p, 0, 0, 1.0, "front", "calm", 1, "amber", mi))
    html, css = TITLE2(p, "ENTRE LAS", "MÁSCARAS ROJAS", 292, 104, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + BGYJS(p, d, True, 3) + FT(f"#{p}n-head", {"rotation": -10, "svgOrigin": "0 40"}, {"rotation": 10, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + TIN(f"#{p}-t", T(p, 10, 19, -.3), d - .5)
    for k, (x, y) in enumerate(((100, 1990), (300, 1960), (790, 1960), (980, 1990))): js += MOVE(f"{p}d{k}", x, x + (10 if k % 2 else -10), 0, d, y, y, 1.9, 1.9) + LEGS(f"{p}d{k}", d, .5 + k * .02, 8, k * .07, arms=("aL", "aR"), bob=8)
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 33–45 · el diablo más grande, las manos del padre, la promesa, la pregunta y la tarjeta final
# ---------------------------------------------------------------- 33 · frente a la iglesia, el diablo más grande
def s33():
    p = "s33"; d = DUR[p]
    s = BG_YARE(p, "amber", 33, 1080, None, (540, 1120, .86), scr=.55) + glowc(p, 540, 1500, 520, "#ffcf7a", .4, 1, "gl")
    s += diablos_fila(p, 1480, 7, 33, .68, "dza", 20, 1060, .1, False, "up", False, 8)
    s += MV(f"{p}b", danzante(f"{p}b", p, 0, 0, 1.0, "front", "calm", 1, "amber", mi=1, nh=7))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + BGYJS(p, d, True, 3) + DZJS(p, d, "dza", 10, .34) + FLK(f".{p}-gl", d, .6, 1.0, .14, 33)
    js += MOVE(f"{p}b", 540, 540, 0, d, 1900, 1900, 1.5, 1.7, "power1.out") + LEGS(f"{p}b", d, .55, 10, 0, arms=("aL", "aR"), bob=10)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · se tiró al suelo, boca abajo
def s34():
    p = "s34"; d = DUR[p]
    s = BG_YARE(p, "amber", 33, 1080, None, (540, 1120, .86), scr=.55) + diablos_fila(p, 1480, 7, 33, .68, "dza", 20, 1060, .1, False, "up", False, 8)
    s += f'<g id="{p}-fall">' + MV(f"{p}b", danzante(f"{p}b", p, 0, 0, 1.0, "front", "calm", 1, "amber", mi=1, nh=7)) + '</g>'
    s += f'<g id="{p}-pr" opacity="0">' + MV(f"{p}d", prono(f"{p}dd", p, 0, 0, 1.0, 1, "amber", 1)) + '</g>'
    s += "".join(glowc(p, 540 + dx, 1800, 110, "#c8a070", .55, 30 + k, f"dust{k}") for k, dx in enumerate((-250, 0, 250)))
    t0 = 1.0
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + BGYJS(p, d, True, 3) + DZJS(p, d, "dza", 8, .34, 0)
    js += MOVE(f"{p}b", 540, 540, 0, 0.01, 1900, 1900, 1.7, 1.7) + FT(f"#{p}-fall", {"rotation": 0, "svgOrigin": "540 1900"}, {"rotation": -86, "duration": .5, "ease": "power2.in"}, t0)
    js += TO(f"#{p}-fall", {"opacity": 0, "duration": .06}, round(t0 + .5, 3)) + MOVE(f"{p}d", 520, 520, 0, 0.01, 1860, 1860, 1.65, 1.65) + FT(f"#{p}-pr", {"opacity": 0}, {"opacity": 1, "duration": .06}, round(t0 + .48, 3))
    for k in range(3): js += FT(f".{p}-dust{k}", {"opacity": 0, "scale": .3, "svgOrigin": f"{540 + (-250, 0, 250)[k]} 1800"}, {"opacity": .8, "scale": 1.8, "duration": .5, "ease": "power2.out", "immediateRender": False}, round(t0 + .5, 3)) + TO(f".{p}-dust{k}", {"opacity": 0, "duration": .6}, round(t0 + 1.0, 3))
    js += SHAKE(p, round(t0 + .5, 3), 12, 5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 35 · entonces el niño vio… (primer plano del niño asustado)
def s35():
    p = "s35"; d = DUR[p]
    s = BG_YARE(p, "amber", 35, 1080, None, None, scr=.35) + glowc(p, 540, 1300, 480, "#ffcf7a", .45, 1, "gl")
    s += MV(f"{p}n", NINO(f"{p}n", p, 0, 0, 1.0, "amber", "scared"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + BGYJS(p, d, True, 3) + FLK(f".{p}-gl", d, .6, 1.0, .14, 35) + MOVE(f"{p}n", 540, 540, 0, d, 1960, 1950, 3.2, 3.5, "power1.out") + BLINK(f"{p}n", [.9]) + FT(f"#{p}n-head", {"rotation": -3, "svgOrigin": "0 40"}, {"rotation": 3, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · sus manos (primer plano de las manos apoyadas en el suelo)
def s36():
    p = "s36"; d = DUR[p]
    s = BG_YARE(p, "amber", 36, 1080, None, None, scr=.5, ban=False, houses=False) + glowc(p, 540, 1500, 520, "#ffcf7a", .4, 1, "gl")
    s += MV(f"{p}m", manos_suelo(f"{p}mm", 0, 0, 1.0))
    html, css, jn = NOMBRE(p, "SUS MANOS", 292, 130, "#ffcf6e", T(p, 11, 18, -.2), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 36) + MOVE(f"{p}m", 540, 540, 0, .45, 1540, 1660, 2.7, 2.6, "power3.in") + jn + SHAKE(p, .45, 10, 4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 37 · eran las de su padre (recuerdo cálido)
def s37():
    p = "s37"; d = DUR[p]
    s = defs(p, "interior") + sky(p, "interior") + glowc(p, 540, 1380, 760, "#ffcf7a", .5, 2, "gl") + glowc(p, 540, 1380, 420, "#fff3c9", .45, 3, "gl2")
    s += MV(f"{p}m", manos_unidas(f"{p}mm", 0, 0, 1.0)) + "".join(f'<circle class="{p}-pt" cx="{x}" cy="{y}" r="{r}" fill="#ffe7a8" opacity=".0"/>' for x, y, r in ((220, 1500, 7), (860, 1560, 9), (330, 1250, 6), (760, 1180, 8), (560, 1090, 5)))
    html, css, jn = NOMBRE(p, "DE SU PADRE", 292, 124, "#ffcf6e", T(p, 11, 22, -.4), d - .2)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 37) + MOVE(f"{p}m", 660, 620, 0, d, 1500, 1480, 2.0, 2.2, "power1.out") + jn
    js += FT(f".{p}-pt", {"opacity": 0, "y": 0}, {"opacity": .8, "y": -90, "duration": 1.4, "ease": "sine.out", "stagger": .18, "immediateRender": False}, .2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · su madre le contó… (la madre y el niño en el cuarto)
def s38():
    p = "s38"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#4a2e1c", "#2a1a10", "#0a1430", (760, 500, 220, 300)) + glowc(p, 540, 1450, 640, "#ffcf7a", .35, 1, "gl")
    s += MV(f"{p}a", MAMA(f"{p}a", p, 0, 0, 1.0, "front", "calm", "amber")) + MV(f"{p}n", NINO(f"{p}n", p, 0, 0, 1.0, "amber", "calm"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 38)
    js += MOVE(f"{p}a", 360, 360, 0, d, 1800, 1800, 1.55, 1.6, "power1.out") + TALK(f"{p}a", d, .1) + BLINK(f"{p}a", [1.1]) + MOVE(f"{p}n", 760, 760, 0, d, 1800, 1800, 1.75, 1.8, "power1.out") + BLINK(f"{p}n", [.6])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · cuando naciste casi no vives (la cuna, los padres preocupados)
def s39():
    p = "s39"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#3a2416", "#22160c", "#0a1430", (110, 520, 200, 280)) + glowc(p, 540, 1480, 560, "#ffcf7a", .4, 1, "gl")
    s += mesita_vela(f"{p}v", p, 540, 1470, .9) + cuna(f"{p}c", p, 540, 1690, 1.3, "amber")
    s += MV(f"{p}f", PADRE(f"{p}f", p, 0, 0, 1.0, "side", "calm", "amber")) + MV(f"{p}m", MAMA(f"{p}m", p, 0, 0, 1.0, "side", "calm", "amber", flip=-1))
    html, css, jn = NOMBRE(p, "CASI NO VIVES", 292, 124, "#ffcf6e", T(p, 12, 6, -.35), d - .35)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 39) + FLK(f"#{p}v-lg", d, .6, 1.0, .12, 40) + jn
    js += FT(f"#{p}c-baby", {"y": 0}, {"y": -7, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += MOVE(f"{p}f", 230, 250, 0, d, 1800, 1800, 1.4, 1.45, "power1.out") + FT(f"#{p}f-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 7, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    js += MOVE(f"{p}m", 850, 830, 0, d, 1800, 1800, 1.4, 1.45, "power1.out") + FT(f"#{p}m-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -7, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 40 · tu papá prometió bailar cada año (el padre reza junto a la cuna)
def s40():
    p = "s40"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#3a2416", "#22160c", "#0a1430", (780, 480, 220, 300)) + glowc(p, 540, 1500, 560, "#ffcf7a", .4, 1, "gl")
    s += cuna(f"{p}c", p, 800, 1700, 1.05, "amber") + arrodillado(f"{p}k", p, 340, 1780, 1.5, 1, "amber", mask=None, bow=6)
    s += glowc(p, 340, 1130, 260, "#ffd27a", .6, 4, "gm") + f'<g class="{p}-mk">' + mascara(f"{p}mm", 340, 1130, .4, 0) + '</g>'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 41) + FT(f"#{p}k-head", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 6, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    js += FT(f"#{p}c-baby", {"y": 0}, {"y": -6, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    js += FT(f".{p}-mk, .{p}-gm", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out", "immediateRender": False}, T(p, 12, 12, -.1))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · si te quedabas (la cuna, el bebé respira)
def s41():
    p = "s41"; d = DUR[p]
    s = defs(p, "interior") + cuarto(p, "#3a2416", "#22160c", "#0a1430", (110, 480, 200, 300)) + glowc(p, 700, 1450, 620, "#ffcf7a", .45, 1, "gl")
    s += mesita_vela(f"{p}v", p, 960, 1600, 1.6) + cuna(f"{p}c", p, 500, 1760, 2.2, "amber")
    s += "".join(f'<circle class="{p}-pt" cx="{x}" cy="{y}" r="{r}" fill="#ffe7a8" opacity="0"/>' for x, y, r in ((300, 1500, 7), (700, 1420, 9), (860, 1300, 6), (420, 1250, 8)))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 42) + FLK(f"#{p}v-lg", d, .6, 1.0, .12, 43) + FT(f"#{p}c-baby", {"y": 0}, {"y": -9, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    js += FT(f".{p}-pt", {"opacity": 0, "y": 0}, {"opacity": .7, "y": -80, "duration": 1.2, "ease": "sine.out", "stagger": .15, "immediateRender": False}, .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · el diablo más temido de Yare (la máscara en primer plano)
def s42():
    p = "s42"; d = DUR[p]
    s = defs(p, "interior") + sky(p, "interior") + rays(p, 540, 1380, 9, "#fff3c9", .16, 80, 1800) + glowc(p, 540, 1380, 760, "#ffcf7a", .5, 2, "gl") + MV(f"{p}m", mascara(f"{p}mm", 0, 0, 1.0, 0)) + scrim(p, 740, 1130, .5, "#1a0c08")
    html, css, jn = NOMBRE(p, "EL MÁS TEMIDO", 292, 124, "#ffcf6e", T(p, 13, 3, -.1), d - .4)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 44) + MOVE(f"{p}m", 540, 540, 0, d, 1580, 1560, 1.55, 1.75, "power1.out") + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 43 · bailaba por él (el diablo grande baila, el niño ríe frente a la iglesia)
def s43():
    p = "s43"; d = DUR[p]
    s = BG_YARE(p, "amber", 43, 1080, None, (540, 1120, .86), scr=.55) + glowc(p, 540, 1500, 560, "#ffcf7a", .5, 1, "gl")
    s += MV(f"{p}b", danzante(f"{p}b", p, 0, 0, 1.0, "front", "calm", 1, "amber", mi=1, nh=7)) + MV(f"{p}n", NINO(f"{p}n", p, 0, 0, 1.0, "amber", "laugh"))
    hs, hj = HEARTS(p, 5, 300, 800, 1250, .2, d - .3, 43)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + BGYJS(p, d, True, 3) + FLK(f".{p}-gl", d, .6, 1.0, .14, 45) + hj
    js += MOVE(f"{p}b", 330, 330, 0, d, 1900, 1900, 1.6, 1.7, "power1.out") + LEGS(f"{p}b", d, .5, 10, 0, arms=("aL", "aR"), bob=10) + MOVE(f"{p}n", 790, 790, 0, d, 1900, 1900, 1.7, 1.75, "power1.out") + FT(f"#{p}n-head", {"rotation": -5, "svgOrigin": "0 40"}, {"rotation": 5, "duration": .35, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0)
    return wrap(p, s + hs, js)

# ---------------------------------------------------------------- 44 · ¿quién prometió algo por ti, sin que lo sepas?
def s44():
    p = "s44"; d = DUR[p]
    s = BG_YARE(p, "dusk", 44, 1080, None, (540, 1180, .78), scr=.3, ban=True) + glowc(p, 540, 1690, 600, "#ffcf7a", .5, 1, "gl") + candela(f"{p}c", p, 540, 1860, 2.6, True, 90, "#efe3c0", True, 300)
    html, css = TITLE2(p, "¿QUIÉN PROMETIÓ", "ALGO POR TI?", 292, 104, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + BGYJS(p, d, True, 3) + FLK(f".{p}-gl", d, .6, 1.0, .14, 46) + FLK(f"#{p}c-lg", d, .6, 1.0, .12, 47) + FLK(f"#{p}c-fl", d, .8, 1.0, .09, 48) + TIN(f"#{p}-t", .2, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 45 · tarjeta final (insignia, máscara, vela encendida; la pantalla se funde a negro)
def s45():
    p = "s45"; d = DUR[p]
    s = BG_YARE(p, "dusk", 45, 1300, None, None, scr=.3, ban=False, houses=False) + glowc(p, 540, 1640, 560, "#ffcf7a", .35, 1, "gl")
    s += BADGE(p, 540, 654, .36) + MV(f"{p}m", mascara(f"{p}mm", 0, 0, 1.0, 0)) + candela(f"{p}c", p, 800, 1800, 1.5, True, 90, "#efe3c0", True, 220)
    html = (f'<div id="{p}-top"><span>¿QUIÉN PROMETIÓ POR TI?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 52, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 49) + FLK(f"#{p}c-lg", d, .6, 1.0, .12, 50) + FLK(f"#{p}c-fl", d, .8, 1.0, .09, 51)
    js += MOVE(f"{p}m", 470, 480, 0, d, 1640, 1630, .55, .6, "sine.inOut")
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



