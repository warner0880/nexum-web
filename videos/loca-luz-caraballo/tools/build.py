#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'La Loca Luz Caraballo' (9:16, episodio 18, sexto de Venezuela, registro TERROR trágico: ~99 s, con minihistoria; se renderiza en FHD 1080x1920 con tools/render.sh).  Uso: python3 tools/build.py [--audio] [--force]"""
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
END = round(starts[-1] + D[-1] + 4.8, 2)     # cola de 4,8 s (ep. 18: la voz dura 93,9 s; la tarjeta final queda ≈ 98,8 s)
def at(l, f=0.0): return starts[l] + D[l] * f


# ------------------------------------------------------------ escenas: (id, línea, fracción)
def W(l, k): return round(WORDS[l][k][1] / D[l], 4)          # fracción de la línea l donde arranca la palabra k
def F(l, k, off=0.0): return round((WORDS[l][k][1] + off) / D[l], 4)   # ... con un desfase en segundos
def AFT(l, off): return round(1 + off / D[l], 4)                 # fracción de la línea l que cae 'off' s después de que termina
def wk(l, w): return next(k for k, x in enumerate(LINES[l].split()) if x.lower().strip('.,…¿?:;').startswith(w))   # índice de la palabra que empieza por w (primera coincidencia)
SCENE_DEF = [("s01",0,0),("s02",0,W(0,11)),                                  # gancho: en el páramo una mujer te pregunta por sus hijos · piensa bien qué respondes
             ("s03",1,0),("s04",1,W(1,7)),("s05",1,W(1,11)),               # los páramos de Mérida (mapa) · entre Timotes y Apartaderos · vivió Luz Caraballo
             ("s06",2,0),("s07",2,W(2,9)),("s08",2,W(2,12)),               # su marido y sus hijos se fueron · a la guerra de independencia · ella se quedó esperando
             ("s09",3,0),("s10",3,W(3,7)),("s11",3,W(3,10)),               # llegaron los soldados del rey · persiguiendo a Bolívar · «¿Por dónde se fue?»
             ("s12",4,0),("s13",4,W(4,4)),                                  # Luz levantó el brazo · y señaló el camino equivocado
             ("s14",5,0),("s15",5,W(5,3)),                                  # Bolívar se salvó · pero a ella nadie le devolvió a los suyos
             ("s16",6,0),("s17",6,W(6,3)),("s18",6,W(6,6)),               # esperó tanto · perdió la razón · la gente empezó a llamarla «la loca»
             ("s19",7,0),("s20",7,W(7,6)),("s21",7,W(7,10)),               # aún camina el páramo · de Chachopo a Apartaderos · llamando a sus hijos entre la niebla
             ("s22",8,0),("s23",8,W(8,3)),                                  # si te acercas · te mira como si buscara en tu cara la de ellos
             ("s24",9,0),("s25",9,W(9,8)),("s26",9,W(9,14)),               # el poeta Andrés Eloy Blanco la volvió poema · en Apartaderos una estatua · alza el brazo señalando el horizonte
             ("s27",10,0),("s28",10,W(10,4)),                               # nadie sabe si existió · pero en el páramo todavía se oye su voz
             ("s29",11,0),("s30",11,W(11,6)),("s31",11,W(11,10)),         # MINIHISTORIA · un arriero cruzaba el páramo · cayó la niebla
             ("s32",12,0),("s33",12,W(12,6)),("s34",12,W(12,15)),         # una voz llamaba nombres de hombre · de la niebla salió una anciana · «¿Ha visto a mis hijos?»
             ("s35",13,0),("s36",13,W(13,6)),                               # «No, señora.» ella lo miró largo · «¿Y a usted alguien lo espera?»
             ("s37",14,0),("s38",14,W(14,2)),("s39",14,W(14,6)),         # «Mi madre.» · «Entonces vuelva…» · que a mí ya no me espera nadie
             ("s40",15,0),("s41",15,W(15,5)),("s42",15,W(15,13)),         # al amanecer lo hallaron vivo · envuelto en una ruana que no era suya · todavía tibia
             ("s43",16,0),                                                  # ¿quién te espera en casa?
             ("s44",17,0)]                                                  # cierre: Sígueme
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
# =========================================================== ESCENAS 1–11 · el gancho, el páramo, Luz, la guerra, los soldados, «¿Por dónde se fue?»
# ---------------------------------------------------------------- 1 · en el páramo, una mujer entre la niebla (gancho)
def s01():
    p = "s01"; d = DUR[p]
    s = BGP(p, "night", 1, 1180, (830, 640, 78), fogs=(1160, 1290), fog_op=.3) + sendero(p, 1180, 540, 540, 16, 1100, "#16222c", "#1f2f3c", "#3a5266")
    s += MV(f"{p}a", LOCA(f"{p}a", p, 0, 0, 1.0, "front", "sad", "night")) + HAZE(p, 1080, 1940, .55) + NIEBLAS(p, 5, 3, 1150, 1500, .4)
    t0 = T(p, 0, 5, .1)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, 40) + BGPJS(p, d) + NIEBLASJS(p, d)
    js += MOVE(f"{p}a", 540, 540, t0, d, 1320, 1500, .6, .95, "power1.out") + FT(f"#{p}a-mv", {"opacity": 0}, {"opacity": 1, "duration": 1.0, "ease": "power1.in", "immediateRender": False}, round(t0, 3))
    js += LEGS(f"{p}a", d - t0, .9, 10, t0, bob=2) + PERS(f"{p}a", d, 1.0, 3.0, (2.2,), 2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 2 · «piensa bien qué respondes» (primer plano de la mujer)
def s02():
    p = "s02"; d = DUR[p]
    s = BGP(p, "night", 2, 1180, None, stars_n=70, fogs=(1150, 1300), fog_op=.4)
    s += LOCA(f"{p}a", p, 540, 1790, 2.4, "front", "sad", "night") + HAZE(p, 1000, 1940, .5) + NIEBLAS(p, 4, 6, 1300, 1800, .4)
    html, css = TITLE2(p, "PIENSA BIEN", "QUÉ RESPONDES", 292, 118, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -40) + BGPJS(p, d) + NIEBLASJS(p, d) + PERS(f"{p}a", d, 1.2, 3.0, (1.3, 2.3), 4) + TIN(f"#{p}-t", T(p, 0, 11, -.1), d - .4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · en los páramos de Mérida (mapa con alfiler)
def s03():
    p = "s03"; d = DUR[p]
    s = defs(p, "night") + sky(p, "night") + stars(p, 4, 60, 900) + glowc(p, 540, 1340, 640, "#2a8f8a", .28, 0, "mg")
    m, (px, py) = mapa_ve(p, 540, 1340, 64, pin=(-71.0, 8.7))
    s += m
    html, css = TITLE2(p, "LOS PÁRAMOS", "DE MÉRIDA", 292, 104, "#f6f1de", "#ffe08a")
    js = CAMAT(p, px, py, 1.0, 1.25, px, py) + PULSE(f".{p}-mg", d, .5, 1.0) + RINGS_JS(p, px, py, .25, 3, .45, 1.6, 5, .8, "pr") + TIN(f"#{p}-t", T(p, 1, 4, -.15), d - .5)
    js += FT(f".{p}-pin", {"scale": .2, "opacity": 0, "svgOrigin": f"{px:.0f} {py:.0f}"}, {"scale": 1, "opacity": 1, "duration": .5, "ease": "back.out(2)", "immediateRender": False}, .15)
    js += FT(f".{p}-mp", {"opacity": 0, "scale": .94, "svgOrigin": "540 1340"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "power2.out"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · entre Timotes y Apartaderos (dos pueblos con luces)
def s04():
    p = "s04"; d = DUR[p]
    s = BGP(p, "night", 4, 1180, (540, 420, 66), fogs=(1170, 1290), fog_op=.25)
    for (x, y, sc_, sd) in ((150, 1262, .32, 1), (290, 1290, .24, 2), (60, 1310, .27, 3), (850, 1256, .34, 4), (980, 1290, .26, 5), (730, 1290, .22, 6)):
        s += f'<g filter="url(#{p}-t-night)">' + house(p, x, y, sc_, True, "#b9b0a0", "#7a4a3a", "#5a3a22", False, True, sd) + '</g>'
    s += glowc(p, 170, 1180, 150, "#ffb347", .45, 0, "vg") + glowc(p, 860, 1170, 150, "#ffb347", .45, 0, "vg")
    html = f'<div id="{p}-la">TIMOTES</div><div id="{p}-lb">APARTADEROS</div>'
    css = (f'#{p}-la, #{p}-lb {{ position:absolute; font-family:"Oswald",sans-serif; font-weight:700; line-height:1.18; letter-spacing:.05em; color:#ffe08a; text-shadow:0 6px 30px rgba(0,0,0,.85), 0 0 26px rgba(255,207,110,.32); }}'
           f' #{p}-la {{ left:0; width:540px; top:560px; text-align:center; font-size:84px; }} #{p}-lb {{ left:540px; width:540px; top:700px; text-align:center; font-size:72px; }}')
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d) + PULSE(f".{p}-vg", d, .55, 1.0) + TIN(f"#{p}-la", T(p, 1, 8, -.1), d - .35) + TIN(f"#{p}-lb", T(p, 1, 10, -.1), d - .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · vivió Luz Caraballo (Luz joven ante su casa de piedra, atardecer)
def s05():
    p = "s05"; d = DUR[p]
    s = BGP(p, "dusk", 5, 1180, None, (860, 800, 70), fogs=(1170, 1280), fog_op=.2) + scrim(p, 740, 1130, .5, "#2a2440")
    s += house(p, 730, 1500, .95, True, "#cfc4ae", "#8a4a3a", "#5a3a22", True, True, 3) + LUZ(f"{p}a", p, 300, 1720, 1.3, "front", "calm", "dusk") + glowc(p, 700, 1380, 260, "#ffb347", .35, 2, "gc")
    html, css = TITLE2(p, "LUZ", "CARABALLO", 292, 140, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d) + PERS(f"{p}a", d, 1.4, 2.8, (.9, 1.8), 3) + TIN(f"#{p}-t", T(p, 1, 12, -.1), d - .55)
    js += FLK(f".{p}-gc", d, .6, 1.0, .14, 4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · su marido y sus hijos se fueron (de espaldas, camino arriba, atardecer)
def s06():
    p = "s06"; d = DUR[p]
    s = BGP(p, "dusk", 6, 1180, None, (540, 1050, 90), fogs=(1170, 1280), fog_op=.18) + scrim(p, 740, 1130, .5, "#2a2440") + sendero(p, 1180, 540, 540, 20, 1200, "#3a2a34", "#4a3642", "#7a5a66")
    figs = [("a", MARIDO, 470, 540, 1.2, 0), ("b", None, 585, 575, 1.0, 0), ("c", None, 640, 600, .95, 1), ("d", None, 700, 560, .9, 2)]
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d)
    for (k, fn, x0, x1, s0, hk) in figs:
        i = f"{p}{k}"; rig = MARIDO(i, p, 0, 0, 1.0, "back", "calm", "dusk") if fn else HIJO(i, p, 0, 0, 1.0, hk, "back", "dusk")
        s += MV(i, rig); y0 = {"a": 1620, "b": 1600, "c": 1585, "d": 1610}[k]; js += MOVE(i, x0, x1, 0, d, y0, 1320, s0, s0 * .55, "power1.inOut") + LEGS(i, d, .7, 14, 0, bob=3)
    s += LUZ(f"{p}l", p, 170, 1860, 1.35, "back", "calm", "dusk")
    html, css, jn = NOMBRE(p, "MARIDO E HIJOS", 292, 100, "#f6f1de", T(p, 2, 1, -.1), d - .5)
    js += PERS(f"{p}l", d, .6, 3.0, (), 3) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · a la guerra de independencia (columna con bandera sobre la cresta)
def s07():
    p = "s07"; d = DUR[p]
    s = BGP(p, "dusk", 7, 1180, None, (700, 960, 110), fogs=(1170, 1280), fog_op=.18) + scrim(p, 740, 1130, .55, "#2a2440")
    s += hills(p, 1480, "#0c0812", 8, 40) + f'<g id="{p}-mch">' + marcha(p, 40, 1484, 6, .85, "#0a0710", "mc", 105, True, "#6a4a5a") + '</g>'
    s += f'<rect y="1484" width="1080" height="500" fill="#0c0812"/>' + fog(p, [1440, 1520], .22, "#f2c8a0")
    html, css = TITLE2(p, "GUERRA DE", "INDEPENDENCIA", 292, 100, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 30) + BGPJS(p, d) + MARCHAJS(p, d, -520, 140) + TIN(f"#{p}-t", T(p, 2, 9, -.15), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · ella se quedó esperando (sola ante la puerta, cae la noche)
def s08():
    p = "s08"; d = DUR[p]
    s = BGP(p, "night", 8, 1180, (830, 700, 70), fogs=(1170, 1290), fog_op=.3) + house(p, 640, 1560, 1.1, True, "#bdb4a2", "#6a3a32", "#4a2e1c", True, True, 4)
    s += LUZ(f"{p}a", p, 250, 1760, 1.4, "side", "sad", "night") + glowc(p, 640, 1400, 330, "#ffb347", .35, 2, "dg") + HAZE(p, 1300, 1940, .3)
    html, css, jn = NOMBRE(p, "ESPERANDO", 292, 130, "#ffcf6e", T(p, 2, 15, -.15), d - .5)
    js = CAM(p, 1.12, 1.0, 0, 0, 40, 0) + BGPJS(p, d) + PERS(f"{p}a", d, 1.0, 3.2, (1.2, 2.0), 3) + FLK(f".{p}-dg", d, .55, 1.0, .15, 5) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 9 · llegaron los soldados del rey (de noche, con un farol)
def s09():
    p = "s09"; d = DUR[p]
    s = BGP(p, "night", 9, 1180, (200, 660, 66), fogs=(1170, 1290), fog_op=.3) + house(p, 330, 1500, .95, True, "#bdb4a2", "#6a3a32", "#4a2e1c", True, True, 5)
    sv, sj = SOLDS(p, [(f"{p}a", 600, 1690, 1.12, "front"), (f"{p}b", 770, 1710, 1.05, "front"), (f"{p}c", 940, 1680, 1.12, "front")], T(p, 3, 2, -.3), .9)
    s += sv + farol(p, 580, 1360, 1.0, 1, "fa") + HAZE(p, 1350, 1940, .28)
    html, css = TITLE2(p, "LOS SOLDADOS", "DEL REY", 292, 112, "#f6f1de", "#ff9a8a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d) + sj + FLK(f".{p}-fa", d, .6, 1.0, .13, 3) + TIN(f"#{p}-t", T(p, 3, 2, -.1), d - .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 10 · persiguiendo a Bolívar (jinete en silueta galopando por la cresta, bajo la luna)
def s10():
    p = "s10"; d = DUR[p]
    s = BGP(p, "night", 10, 1180, (640, 700, 90), fogs=(1170, 1290), fog_op=.26) + hills(p, 1420, "#04060d", 11, 46)
    s += MV(f"{p}h", caballo(f"{p}h", p, 0, 0, 1.0, 1, "sil", rider=True, hat=False)) + f'<rect y="1420" width="1080" height="560" fill="#04060d"/>' + "".join(frailejon(x, 1900 - k * 30, 2.4 - k * .3, "#03050a", "#1a2a3a", f"{p}-fr", 70) for k, x in enumerate((90, 960, 520)))
    html, css, jn = NOMBRE(p, "BOLÍVAR", 292, 150, "#ffcf6e", T(p, 3, 9, -.1), d - .4)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d) + GALLOP(f"{p}h", -380, 1500, .1, d, .42, 36, 1420, 16, 10, "none", True, .85) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · «¿Por dónde se fue?» (el oficial, primer plano)
def s11():
    p = "s11"; d = DUR[p]
    s = BGP(p, "night", 11, 1180, (180, 700, 62), fogs=(1170, 1290), fog_op=.3)
    s += SOLD(f"{p}b", p, 230, 1700, 1.3, "front", "calm", "night") + SOLD(f"{p}a", p, 640, 1800, 1.9, "front", "sad", "night") + HAZE(p, 1300, 1940, .22)
    gs, gj = GLOBOTXT(p, "gl", "¿POR DÓNDE SE FUE?", 540, 560, T(p, 3, 10, -.1), None, 62)
    s += gs
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + BGPJS(p, d) + PERS(f"{p}a", d, 1.4, 2.4, (1.0,), 3) + PERS(f"{p}b", d, 1.0, 3.0, (1.5,), 3) + TALK(f"{p}a", d, T(p, 3, 10, -.1), .26) + gj
    return wrap(p, s, js)
# =========================================================== ESCENAS 12–22 · el brazo, el camino equivocado, la espera, la loca, el páramo, «si te acercas»
# ---------------------------------------------------------------- 12 · Luz levantó el brazo… (ella y el oficial)
def s12():
    p = "s12"; d = DUR[p]
    s = BGP(p, "night", 12, 1180, (860, 700, 66), fogs=(1170, 1290), fog_op=.3)
    s += SOLD(f"{p}b", p, 900, 1780, 1.7, "back", "calm", "night") + LUZ(f"{p}a", p, 380, 1800, 1.55, "front", "sad", "night") + HAZE(p, 1300, 1940, .22)
    ta = T(p, 4, 1, -.1)
    js = CAMAT(p, 540, 1300, 1.0, 1.18, 460, 1290) + BGPJS(p, d) + PERS(f"{p}a", d, 1.0, 3.0, (1.2,), 3) + PERS(f"{p}b", d, 1.0, 3.0, (), 3)
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -112, "duration": .9, "ease": "power2.inOut", "immediateRender": False}, ta)
    js += FT(f"#{p}a-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 5, "duration": .9, "ease": "sine.inOut", "immediateRender": False}, ta)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · … y señaló el camino equivocado (bifurcación: ella señala a la derecha)
def s13():
    p = "s13"; d = DUR[p]
    s = BGP(p, "night", 13, 1180, (150, 720, 62), fogs=(1170, 1290), fog_op=.3) + FORK(p, 1190, "#1c2832", "#2a3c4a")
    s += MV(f"{p}h", caballo(f"{p}h", p, 0, 0, 1.0, -1, "sil", rider=True, hat=False))
    s += f'<g id="{p}-mch">' + marcha(p, 760, 1250, 3, .26, "#060a14", "mc", 46, False, "#2a3a5a") + '</g>'
    s += LUZ(f"{p}a", p, 380, 1860, 1.6, "back", "sad", "night") + HAZE(p, 1350, 1940, .22)
    html, css = TITLE2(p, "EL CAMINO", "EQUIVOCADO", 292, 118, "#f6f1de", "#ff9a8a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d) + PERS(f"{p}a", d, .8, 3.0, (), 3) + SET(f"#{p}a-aR", {"rotation": -112, "svgOrigin": "0 0"}, 0)
    js += GALLOP(f"{p}h", 360, 250, 0, d, .5, 28, 1240, 8, 8, "none", True, .3) + MARCHAJS(p, d, 0, 120, 0, 4, .5, "mc", False) + TIN(f"#{p}-t", T(p, 4, 7, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 14 · Bolívar se salvó (amanecer, jinete sereno en la cresta)
def s14():
    p = "s14"; d = DUR[p]
    s = BGP(p, "dawn", 14, 1180, None, (560, 980, 100), fogs=(1170, 1290), fog_op=.2) + scrim(p, 740, 1130, .5, "#2a3a48")
    s += hills(p, 1420, "#0f1a24", 15, 40) + MV(f"{p}h", caballo(f"{p}h", p, 0, 0, 1.0, -1, "sil", rider=True, hat=False)) + f'<rect y="1420" width="1080" height="560" fill="#0f1a24"/>'
    s += "".join(frailejon(x, 1900 - k * 30, 2.4 - k * .3, "#0a121a", "#2a4a52", f"{p}-fr", 70) for k, x in enumerate((90, 960, 520)))
    html, css, jn = NOMBRE(p, "BOLÍVAR SE SALVÓ", 292, 100, "#f6f1de", .15, d - .45)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + BGPJS(p, d) + PLACE(f"{p}h", 640, 1420, .85) + FT(f"#{p}h-tail", {"rotation": -6, "svgOrigin": "0 0"}, {"rotation": 6, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .8))}, 0) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 15 · pero a ella nadie le devolvió a los suyos (los tres se pierden en el horizonte)
def s15():
    p = "s15"; d = DUR[p]
    s = BGP(p, "dusk", 15, 1180, None, (540, 1060, 90), fogs=(1170, 1290), fog_op=.2) + scrim(p, 740, 1130, .5, "#2a2440") + sendero(p, 1180, 540, 540, 20, 1200, "#3a2a34", "#4a3642", "#7a5a66")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d)
    for k, (fn, x0, hk) in enumerate((("m", 500, 0), ("a", 560, 0), ("b", 610, 1), ("c", 660, 2))):
        i = f"{p}{fn}"; rig = MARIDO(i, p, 0, 0, 1.0, "back", "calm", "dusk") if fn == "m" else HIJO(i, p, 0, 0, 1.0, hk, "back", "dusk")
        s += MV(i, rig); js += MOVE(i, x0, 540 + (k - 1.5) * 8, 0, d, 1380, 1250, .5 - .05 * (fn != "m"), .22, "power1.out") + LEGS(i, d, .8, 10, 0, bob=2) + TO(f"#{i}-mv", {"opacity": 0, "duration": d * .6}, round(d * .35, 3))
    s += LUZ(f"{p}l", p, 270, 1860, 1.45, "back", "sad", "dusk")
    html, css = TITLE2(p, "NADIE", "LOS DEVOLVIÓ", 292, 130, "#f6f1de", "#ff9a8a")
    js += PERS(f"{p}l", d, .6, 3.4, (), 3) + TIN(f"#{p}-t", T(p, 5, 6, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 16 · esperó tanto (el tiempo pasa: la luna cruza el cielo y el día parpadea)
def s16():
    p = "s16"; d = DUR[p]
    s = BGP(p, "night", 16, 1180, (150, 760, 66), fogs=(1170, 1290), fog_op=.24) + f'<rect id="{p}-day" width="1080" height="1920" fill="#f2c8a0" opacity="0"/>'
    s += LUZ(f"{p}a", p, 300, 1800, 1.5, "back", "sad", "night") + house(p, 780, 1500, .8, True, "#bdb4a2", "#6a3a32", "#4a2e1c", True, True, 4)
    html, css, jn = NOMBRE(p, "ESPERÓ", 292, 150, "#ffcf6e", .15, d - .55)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 20) + BGPJS(p, d) + FT(f"#{p}-moon", {"x": 0}, {"x": 800, "duration": d, "ease": "none"}, 0) + FT(f"#{p}-moon", {"y": 0}, {"y": -150, "duration": d / 2, "ease": "sine.out", "yoyo": True, "repeat": 1}, 0)
    js += FT(f"#{p}-day", {"opacity": 0}, {"opacity": .4, "duration": d / 6, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0) + PERS(f"{p}a", d, .6, 3.0, (), 3) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 17 · perdió la razón (el rostro y la espiral)
def s17():
    p = "s17"; d = DUR[p]
    s = BGP(p, "night", 17, 1180, None, stars_n=60, fogs=(1150, 1300), fog_op=.4)
    s += ESPIRAL(p, 540, 620, 190, "spi", "#cfd8f0", 3.4, 8, .8) + LOCA(f"{p}a", p, 540, 1840, 2.5, "front", "scared", "night") + HAZE(p, 1000, 1940, .45)
    html, css, jn = NOMBRE(p, "LA RAZÓN", 292, 140, "#ff9a8a", .15, d - .3)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -30) + BGPJS(p, d) + ROTJS(f".{p}-spi", d, 220) + PERS(f"{p}a", d, 2.2, 1.0, (.5, 1.2), 4) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · la gente empezó a llamarla «la loca» (aldeanos murmurando)
def s18():
    p = "s18"; d = DUR[p]
    s = BGP(p, "dusk", 18, 1180, None, (880, 800, 70), fogs=(1170, 1290), fog_op=.2) + scrim(p, 740, 1130, .5, "#2a2440")
    s += sendero(p, 1180, 540, 540, 20, 700, "#3a2a34", "#4a3642", "#7a5a66") + LOCA(f"{p}l", p, 540, 1480, .72, "front", "sad", "dusk")
    s += PAISANO(f"{p}a", p, 170, 1760, 1.2, "front", "calm", "dusk", 1) + PAISANA(f"{p}b", p, 330, 1780, 1.2, "front", "calm", "dusk", -1) + PAISANO(f"{p}c", p, 910, 1770, 1.2, "front", "calm", "dusk", -1)
    g1, j1 = GLOBOTXT(p, "ga", "LA LOCA", 250, 1190, T(p, 6, 12, -.1), None, 54)
    g2, j2 = GLOBOTXT(p, "gb", "¡LA LOCA!", 840, 1230, T(p, 6, 13, -.05), None, 54)
    s += g1 + g2
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + BGPJS(p, d) + PERS(f"{p}l", d, 1.0, 3.2, (1.0,), 2) + TALK(f"{p}a", d, .3, .24) + TALK(f"{p}b", d, .4, .26) + TALK(f"{p}c", d, .6, .24) + j1 + j2
    for k in "abc": js += PBREATH(f"{p}{k}", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · aún camina el páramo (la anciana cruza la cresta bajo la luna)
def s19():
    p = "s19"; d = DUR[p]
    s = BGP(p, "night", 19, 1180, (700, 640, 84), fogs=(1170, 1290), fog_op=.3) + hills(p, 1440, "#05080f", 19, 36)
    s += MV(f"{p}a", LOCA(f"{p}a", p, 0, 0, 1.0, "side", "sad", "night")) + f'<rect y="1440" width="1080" height="540" fill="#05080f"/>' + glowc(p, 540, 1300, 360, "#bcd0ff", .18, 3, "hg") + HAZE(p, 1380, 1940, .28)
    s += "".join(frailejon(x, 1900 - k * 30, 2.4 - k * .3, "#03050a", "#1a2a3a", f"{p}-fr", 70) for k, x in enumerate((90, 960, 520)))
    html, css, jn = NOMBRE(p, "AÚN CAMINA", 292, 130, "#f6f1de", T(p, 7, 2, -.1), d - .4)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d) + MOVE(f"{p}a", 130, 960, 0, d, 1440, 1440, 1.0, 1.0) + LEGS(f"{p}a", d, .8, 14, 0, bob=3) + PERS(f"{p}a", d, 1.0, 3.0, (1.4,), 2) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · de Chachopo a Apartaderos (la ruta)
def s20():
    p = "s20"; d = DUR[p]
    s = BGP(p, "night", 20, 1180, (840, 560, 64), fogs=(1170, 1290), fog_op=.25)
    rs, P = RUTA(p, [(150, 1520), (540, 1180), (930, 1480)], "ru", "#ffd27a", 9, True)
    s += rs + glowc(p, 150, 1520, 120, "#ffb347", .6, 7, "pg") + glowc(p, 930, 1480, 120, "#ffb347", .6, 7, "pg")
    html = f'<div id="{p}-la">CHACHOPO</div><div id="{p}-lb">APARTADEROS</div>'
    css = (f'#{p}-la, #{p}-lb {{ position:absolute; font-family:"Oswald",sans-serif; font-weight:700; line-height:1.18; letter-spacing:.05em; color:#ffe08a; text-shadow:0 6px 30px rgba(0,0,0,.85), 0 0 26px rgba(255,207,110,.32); font-size:68px; top:1590px; text-align:center; }}'
           f' #{p}-la {{ left:0; width:420px; }} #{p}-lb {{ left:600px; width:480px; }}')
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + BGPJS(p, d) + RUTAJS(p, P, .15, d - .6) + PULSE(f".{p}-pg", d, .5, 1.0) + TIN(f"#{p}-la", T(p, 7, 7, -.1), d - .3) + TIN(f"#{p}-lb", T(p, 7, 9, -.1), d - .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · llamando a sus hijos entre la niebla
def s21():
    p = "s21"; d = DUR[p]
    s = BGP(p, "night", 21, 1180, (840, 600, 70), fogs=(1160, 1280), fog_op=.4)
    s += "".join(MV(f"{p}k{k}", HIJO(f"{p}k{k}", p, 0, 0, 1.0, k, "front", "night")) for k in range(3)) + HAZE(p, 1180, 1940, .6)
    s += LOCA(f"{p}a", p, 380, 1760, 1.4, "front", "sad", "night")
    ws, wj = WAVES(p, 470, 1395, T(p, 7, 10, 0), 4, 1, "wv", "#dfe9ff", 5, .5, 2.0, 7, .7, 70, 40)
    s += ws + NIEBLAS(p, 4, 9, 1300, 1700, .35)
    html, css, jn = TITLE_ONE(p, "¡HIJOS!", 292, 160, "#ffcf6e", T(p, 7, 13, -.15), d - .55)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + BGPJS(p, d) + PERS(f"{p}a", d, 1.0, 2.6, (1.0, 2.2), 3) + LLAMAR(f"{p}a", T(p, 7, 10, 0), d - 1.0) + wj + NIEBLASJS(p, d) + jn
    for k, (x, y) in enumerate(((720, 1330), (830, 1360), (930, 1320))):
        js += PLACE(f"{p}k{k}", x, y, .46 + .03 * k) + SET(f"#{p}k{k}-mv", {"opacity": 0}, 0) + FT(f"#{p}k{k}-mv", {"opacity": 0}, {"opacity": .5, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 2, "immediateRender": False}, round(T(p, 7, 12) + k * .35, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 22 · si te acercas (sale de la niebla hacia la cámara)
def s22():
    p = "s22"; d = DUR[p]
    s = BGP(p, "night", 22, 1180, None, stars_n=70, fogs=(1150, 1290), fog_op=.4) + sendero(p, 1180, 540, 540, 16, 900, "#16222c", "#1f2f3c", "#3a5266")
    s += MV(f"{p}a", LOCA(f"{p}a", p, 0, 0, 1.0, "front", "sad", "night")) + HAZE(p, 1050, 1940, .5)
    html, css, jn = NOMBRE(p, "SI TE ACERCAS", 292, 120, "#f6f1de", .12, d - .3)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + BGPJS(p, d) + MOVE(f"{p}a", 540, 540, 0, d, 1320, 1840, .55, 2.4, "power2.in") + LEGS(f"{p}a", d, .7, 10, 0, bob=2) + PERS(f"{p}a", d, 1.0, 3.0, (1.0,), 2) + jn
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 23–33 · «si te acercas», el poema, la estatua, MINIHISTORIA, el arriero y la niebla
# ---------------------------------------------------------------- 23 · te mira como si buscara, en tu cara, la de ellos (los ojos y tres caritas en la niebla)
def s23():
    p = "s23"; d = DUR[p]
    s = BGP(p, "night", 23, 1180, None, stars_n=60, fogs=(1150, 1300), fog_op=.45)
    s += CARITA(p, 270, 690, 1.0, "ck", 0) + CARITA(p, 540, 620, 1.15, "ck", 1) + CARITA(p, 810, 690, 1.0, "ck", 2) + NIEBLAS(p, 3, 8, 640, 960, .3)
    s += LOCA(f"{p}a", p, 540, 1900, 3.0, "front", "sad", "night") + HAZE(p, 1180, 1940, .3)
    t3 = T(p, 8, 11, 0)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -20) + BGPJS(p, d) + NIEBLASJS(p, d) + PERS(f"{p}a", d, .8, 3.4, (2.1, 3.6), 3)
    js += FT(f"#{p}a-eyes", {"x": -7}, {"x": 7, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .7))}, 0)
    js += FT(f".{p}-ck", {"opacity": 0, "scale": .6, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1, "duration": .6, "stagger": .22, "ease": "power2.out", "immediateRender": False}, t3)
    js += FT(f".{p}-ck", {"y": 0}, {"y": -16, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.4)), "stagger": .3}, t3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 24 · el poeta Andrés Eloy Blanco la volvió poema
def s24():
    p = "s24"; d = DUR[p]
    s = cuarto(p, "#4a2e1c", "#2a1a10", "#0a1430", (760, 420, 220, 300), True, False) + glowc(p, 880, 1660, 340, "#ffb347", .45, 1, "dg")
    s += POETA(f"{p}a", p, 250, 1800, 1.35, "side", "calm", "amber")
    s += '<rect x="380" y="1700" width="650" height="36" fill="#6a4426"/><rect x="380" y="1736" width="650" height="190" fill="#3a2412"/>'
    s += pliego(p, 690, 1390, 560, 640, 6, "ln", -2, 3, top=190)
    s += (f'<g transform="translate(690,1390) rotate(-2)"><g class="{p}-pt"><text x="0" y="-248" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="40" fill="#2a1c14">PALABREO DE LA</text>'
          f'<text x="0" y="-202" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="40" fill="#2a1c14">LOCA LUZ CARABALLO</text></g></g>')
    s += f'<g class="{p}-pw">' + pluma(f"{p}-pl", 520, 1580, .55, -35) + '</g>' + candela(f"{p}c", p, 985, 1700, 1.0, True, 70)
    html, css, jn = NOMBRE(p, "ANDRÉS ELOY BLANCO", 292, 84, "#ffe08a", T(p, 9, 2, -.1), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + PERS(f"{p}a", d, .8, 3.4, (1.6,), 3) + CFLICK(f"{p}c", d, 70, 3) + FLK(f".{p}-dg", d, .6, 1.0, .14, 4) + jn
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -75, "duration": .4, "ease": "power2.out", "immediateRender": False}, .1)
    js += FT(f".{p}-pt", {"opacity": 0}, {"opacity": 1, "duration": .5, "ease": "power1.out"}, .1)
    js += FT(f".{p}-ln", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": .5, "stagger": .4, "ease": "none", "immediateRender": False}, .5)
    js += FT(f".{p}-pw", {"x": 0, "y": 0}, {"x": 40, "y": -6, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .2))}, .3)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 25 · y en Apartaderos, una estatua suya (plano general)
def s25():
    p = "s25"; d = DUR[p]
    s = BGP(p, "dusk", 25, 1180, None, (180, 820, 70), fogs=(1170, 1290), fog_op=.2) + scrim(p, 740, 1130, .5, "#2a2440")
    s += estatua(f"{p}e", p, 420, 1880, 1.15, "dusk") + frailejon(960, 1900, 2.2, "#1c1418", "#e0a070", f"{p}-fr", 70) + frailejon(90, 1920, 2.0, "#1c1418", "#e0a070", f"{p}-fr", 70)
    html, css, jn = NOMBRE(p, "EN APARTADEROS", 292, 100, "#f6f1de", T(p, 9, 9, -.1), d - .4)
    js = CAMAT(p, 520, 1500, 1.0, 1.2, 580, 1400) + BGPJS(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · alza el brazo, señalando el horizonte (el brazo y el sol naciente)
def s26():
    p = "s26"; d = DUR[p]
    s = BGP(p, "dawn", 26, 1180, None, (880, 1150, 90), fogs=(1170, 1290), fog_op=.2) + rays(p, 880, 1150, 7, "#fff3c9", .14, 80, 1800) + scrim(p, 740, 1130, .5, "#2a3a48")
    s += estatua(f"{p}e", p, 380, 2010, 1.5, "dawn")
    html, css, jn = NOMBRE(p, "EL HORIZONTE", 292, 130, "#ffe08a", T(p, 9, 18, -.1), d - .4)
    js = CAMAT(p, 450, 1400, 1.12, 1.32, 560, 1350) + BGPJS(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · nadie sabe si existió (la hoja que se borra y la pregunta)
def s27():
    p = "s27"; d = DUR[p]
    s = BGP(p, "night", 27, 1180, None, stars_n=60, fogs=(1150, 1300), fog_op=.45) + HAZE(p, 1000, 1940, .4)
    s += pliego(p, 540, 1440, 640, 720, 6, "ln", 0, 5, top=150) + f'<text id="{p}-q" x="540" y="1600" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="420" fill="#8a1c1c" opacity="0">?</text>'
    html, css, jn = NOMBRE(p, "¿EXISTIÓ?", 292, 150, "#ff9a8a", T(p, 10, 3, -.2), d - .3)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 20) + BGPJS(p, d) + jn
    js += FT(f".{p}-ln", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": .35, "stagger": .1, "ease": "none", "immediateRender": False}, .1)
    js += TO(f".{p}-ln", {"strokeDashoffset": -1.1, "opacity": 0, "duration": .5, "stagger": .12, "ease": "power1.in"}, round(T(p, 10, 1, 0), 3))
    js += FT(f"#{p}-q", {"opacity": 0, "scale": .8, "svgOrigin": "540 1440"}, {"opacity": .9, "scale": 1, "duration": .6, "ease": "power2.out", "immediateRender": False}, round(T(p, 10, 3, -.3), 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · pero en el páramo, dicen, todavía se oye su voz (la voz sin dueña)
def s28():
    p = "s28"; d = DUR[p]
    s = BGP(p, "night", 28, 1180, (260, 720, 68), fogs=(1150, 1290), fog_op=.4)
    s += MV(f"{p}a", LOCA(f"{p}a", p, 0, 0, 1.0, "front", "sad", "night")) + HAZE(p, 1100, 1940, .5)
    ws, wj = WAVES(p, 700, 1230, T(p, 10, 11, -.3), 4, -1, "wv", "#dfe9ff", 5, .5, 2.0, 7, .7, 70, 40)
    s += ws
    html = f'<div id="{p}-fl">¡HIJOS!</div>'
    css = f'#{p}-fl {{ position:absolute; left:560px; top:1110px; font-family:"Oswald",sans-serif; font-weight:700; font-size:96px; letter-spacing:.05em; color:#dfe9ff; text-shadow:0 6px 30px rgba(0,0,0,.85); opacity:0; }}'
    h2, c2, j2 = NOMBRE(p, "SU VOZ", 292, 150, "#f6f1de", T(p, 10, 12, -.1), d - .55)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + BGPJS(p, d) + PLACE(f"{p}a", 720, 1500, .62) + SET(f"#{p}a-mv", {"opacity": .5}, 0) + wj + FLOATUP(f"#{p}-fl", T(p, 10, 12, 0), -110, -40, 2.4, .3, 8, (.7, 1.1)) + j2
    return wrap(p, s, js, html + h2, css + c2)

# ---------------------------------------------------------------- 29 · tarjeta MINIHISTORIA (luz ámbar) con el arriero y su mula
def s29():
    p = "s29"; d = DUR[p]
    s = BGP(p, "amber", 29, 1180, None, (840, 760, 70), fogs=(1170, 1290), fog_op=.2) + DARK(.16) + glowc(p, 540, 1300, 420, "#ffcf7a", .5, 1, "gl")
    s += MV(f"{p}m", mule(f"{p}m", p, 0, 0, 1.0, 1, "amber")) + MV(f"{p}a", ARRIERO(f"{p}a", p, 0, 0, 1.0, "side", "calm", "amber"))
    s += RINGS_SVG(p, 540, 1380, 3, "#ffe0a0", "ring", 3) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + BGPJS(p, d) + RINGS_JS(p, 540, 1380, .1, 3, .3, 1.0, 5, .5, "ring", 1.8)
    js += MOVE(f"{p}m", 130, 380, 0, d, 1740, 1740, .85, .85) + MULEWALK(f"{p}m", d, .8, 14) + MOVE(f"{p}a", 520, 770, 0, d, 1740, 1740, 1.15, 1.15) + LEGS(f"{p}a", d, .7, 16, 0, bob=3)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 30 · un arriero de Timotes cruzaba el páramo
def s30():
    p = "s30"; d = DUR[p]
    s = BGP(p, "amber", 30, 1180, None, (860, 820, 70), fogs=(1170, 1290), fog_op=.2) + scrim(p, 740, 1130, .4, "#2a1408") + sendero(p, 1180, 540, 540, 20, 900, "#2a1a10", "#3a2616", "#7a5a2a")
    s += MV(f"{p}m", mule(f"{p}m", p, 0, 0, 1.0, 1, "amber")) + MV(f"{p}a", ARRIERO(f"{p}a", p, 0, 0, 1.0, "side", "calm", "amber"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + BGPJS(p, d) + MOVE(f"{p}m", -60, 520, 0, d, 1700, 1700, 1.0, 1.0) + MULEWALK(f"{p}m", d, .7, 14) + MOVE(f"{p}a", 330, 900, 0, d, 1700, 1700, 1.2, 1.2) + LEGS(f"{p}a", d, .6, 16, 0, bob=3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · cayó la niebla (el azul frío se la traga)
def s31():
    p = "s31"; d = DUR[p]
    s = BGP(p, "night", 31, 1180, (820, 700, 70), fogs=(1150, 1290), fog_op=.3)
    s += MV(f"{p}m", mule(f"{p}m", p, 0, 0, 1.0, 1, "night")) + MV(f"{p}a", ARRIERO(f"{p}a", p, 0, 0, 1.0, "side", "calm", "night")) + HAZE(p, 900, 1940, .85) + NIEBLAS(p, 5, 11, 1000, 1700, .55)
    html, css, jn = NOMBRE(p, "CAYÓ LA NIEBLA", 292, 110, "#f6f1de", T(p, 11, 10, -.1), d - .55)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + BGPJS(p, d) + MOVE(f"{p}m", 120, 470, 0, d, 1700, 1700, 1.0, 1.0) + MULEWALK(f"{p}m", d, .8, 12) + MOVE(f"{p}a", 560, 840, 0, d, 1700, 1700, 1.2, 1.2) + LEGS(f"{p}a", d, .7, 14, 0, bob=3)
    js += FT(f".{p}-hz", {"opacity": 0}, {"opacity": 1, "duration": d * .85, "ease": "power1.in"}, 0) + FT(f".{p}-nb", {"opacity": 0}, {"opacity": 1, "duration": d * .8, "stagger": .15, "ease": "power1.in"}, 0) + NIEBLASJS(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 32 · una voz llamaba nombres de hombre
def s32():
    p = "s32"; d = DUR[p]
    s = BGP(p, "night", 32, 1180, (860, 640, 66), fogs=(1150, 1290), fog_op=.4)
    s += ARRIERO(f"{p}a", p, 620, 1800, 1.8, "front", "scared", "night") + HAZE(p, 1000, 1940, .45)
    ws, wj = WAVES(p, 40, 1300, T(p, 12, 2, -.2), 5, 1, "wv", "#dfe9ff", 5, .45, 2.2, 8, .6, 80, 40)
    s += ws
    names = "".join(f'<div class="{p}-nm" style="left:{x}px; top:{y}px">¡{n}!</div>' for n, x, y in (("JOSÉ", 90, 640), ("PEDRO", 400, 560), ("MIGUEL", 690, 650)))
    css = f'.{p}-nm {{ position:absolute; font-family:"Oswald",sans-serif; font-weight:700; font-size:80px; letter-spacing:.05em; color:#dfe9ff; text-shadow:0 6px 30px rgba(0,0,0,.85); opacity:0; }}'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + BGPJS(p, d) + PERS(f"{p}a", d, 1.6, 2.2, (1.4,), 3) + wj + FLOATUP(f".{p}-nm", T(p, 12, 3, -.2), -110, 0, 1.4, .3, 8, (.7, 1.1))
    return wrap(p, s, js, names, css)

# ---------------------------------------------------------------- 33 · de la niebla salió una anciana vestida de gris (golpe de terror)
def s33():
    p = "s33"; d = DUR[p]
    s = BGP(p, "night", 33, 1180, (200, 700, 66), fogs=(1150, 1290), fog_op=.4)
    s += MV(f"{p}b", LOCA(f"{p}b", p, 0, 0, 1.0, "front", "sad", "night")) + HAZE(p, 1050, 1940, .5) + ARRIERO(f"{p}a", p, 230, 1880, 1.6, "back", "scared", "night") + NIEBLAS(p, 3, 12, 1100, 1700, .3)
    html, css = TITLE2(p, "UNA ANCIANA", "DE GRIS", 292, 112, "#f6f1de", "#c8ccd8")
    t0 = T(p, 12, 8, 0)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + BGPJS(p, d) + NIEBLASJS(p, d) + SET(f"#{p}b-mv", {"opacity": 0}, 0) + MOVE(f"{p}b", 700, 700, t0, d - .1, 1500, 1640, .5, 1.3, "power2.in") + FT(f"#{p}b-mv", {"opacity": 0}, {"opacity": 1, "duration": 1.4, "ease": "power1.in", "immediateRender": False}, round(t0, 3))
    js += LEGS(f"{p}b", d - t0, .9, 8, t0, bob=2) + PERS(f"{p}b", d, 1.0, 3.0, (2.2,), 2) + PERS(f"{p}a", d, 1.2, 2.2, (), 4) + TIN(f"#{p}-t", T(p, 12, 11, -.1), d - .5)
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 34–44 · «¿Ha visto a mis hijos?», «¿alguien lo espera?», el amanecer, la ruana tibia y el cierre
MADRE = lambda i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw: PAISANA(i, p, x, y, s, face, state, tint, flip, old=True, **kw)

# ---------------------------------------------------------------- 34 · «¿Ha visto a mis hijos?» (la anciana, de frente, en la niebla)
def s34():
    p = "s34"; d = DUR[p]
    s = BGP(p, "night", 34, 1180, (180, 720, 66), fogs=(1150, 1290), fog_op=.4)
    s += ARRIERO(f"{p}a", p, 150, 1900, 1.5, "back", "scared", "night") + HAZE(p, 1050, 1940, .4) + LOCA(f"{p}b", p, 700, 1830, 1.7, "front", "sad", "night") + NIEBLAS(p, 3, 13, 1200, 1750, .28)
    gs, gj = GLOBOTXT(p, "gl", "¿HA VISTO A MIS HIJOS?", 620, 520, T(p, 12, 15, -.1), None, 52)
    ta = T(p, 12, 15, 0)
    js = CAM(p, 1.0, 1.12, 0, -20, 0, 20) + BGPJS(p, d) + NIEBLASJS(p, d) + PERS(f"{p}b", d, 1.6, 2.6, (1.0,), 3) + PERS(f"{p}a", d, 1.0, 3.0, (), 3) + LLAMAR(f"{p}b", ta, d - ta, .36) + gj
    return wrap(p, s + gs, js)

# ---------------------------------------------------------------- 35 · «No, señora.» Ella lo miró largo (dos planos; zoom lento al rostro)
def s35():
    p = "s35"; d = DUR[p]
    s = BGP(p, "night", 35, 1180, (900, 700, 66), fogs=(1150, 1290), fog_op=.4)
    s += ARRIERO(f"{p}a", p, 280, 1800, 1.5, "side", "scared", "night") + LOCA(f"{p}b", p, 790, 1800, 1.5, "front", "sad", "night", flip=1) + HAZE(p, 1100, 1940, .38)
    g1, j1 = GLOBOTXT(p, "ga", "NO, SEÑORA", 300, 560, T(p, 13, 0, 0), T(p, 13, 1, .55), 56)
    js = CAMAT(p, 700, 1450, 1.0, 1.34, 780, 1420) + BGPJS(p, d) + PERS(f"{p}a", d, 1.0, 3.0, (), 3) + PERS(f"{p}b", d, 1.2, 3.4, (2.4,), 2) + TALK(f"{p}a", T(p, 13, 1, .5), T(p, 13, 0, 0)) + j1
    return wrap(p, s + g1, js)

# ---------------------------------------------------------------- 36 · «¿Y a usted… alguien lo espera?» (primer plano de la anciana)
def s36():
    p = "s36"; d = DUR[p]
    s = BGP(p, "night", 36, 1180, None, stars_n=70, fogs=(1150, 1290), fog_op=.45) + HAZE(p, 1000, 1940, .45)
    s += LOCA(f"{p}b", p, 540, 1900, 2.35, "front", "sad", "night") + glowc(p, 540, 1300, 360, "#cfd8ee", .22, 2, "ag")
    g1, j1 = GLOBOTXT(p, "ga", "¿Y A USTED…?", 540, 520, T(p, 13, 6, -.5), T(p, 13, 9, -.2), 58)
    g2, j2 = GLOBOTXT(p, "gb", "¿ALGUIEN LO ESPERA?", 540, 520, T(p, 13, 9, 0), None, 54)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 10) + BGPJS(p, d) + PERS(f"{p}b", d, 1.2, 3.4, (1.4,), 2) + LLAMAR(f"{p}b", T(p, 13, 6, 0), d - T(p, 13, 6, 0), .42) + j1 + j2
    return wrap(p, s + g1 + g2, js)

# ---------------------------------------------------------------- 37 · «Mi madre.» (la visión cálida de su madre)
def s37():
    p = "s37"; d = DUR[p]
    s = BGP(p, "night", 37, 1180, None, stars_n=60, fogs=(1150, 1290), fog_op=.4) + HAZE(p, 1050, 1940, .4)
    s += glowc(p, 770, 1380, 470, "#ffb347", .55, 3, "vg")
    s += MADRE(f"{p}m", p, 770, 1640, 1.15, "front", "calm", "amber") + farol(p, 900, 1420, .9, 4, "fa")
    s += ARRIERO(f"{p}a", p, 280, 1850, 1.5, "front", "calm", "night")
    html, css, jn = NOMBRE(p, "MI MADRE", 292, 130, "#ffcf6e", T(p, 14, 0, -.15), d - .55)
    t0 = T(p, 14, 0, 0)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 10) + BGPJS(p, d) + PERS(f"{p}a", d, 1.0, 3.0, (1.0,), 3) + PERS(f"{p}m", d, .8, 3.0, (), 3)
    js += FT(f".{p}-vg", {"opacity": 0}, {"opacity": 1, "duration": .5, "ease": "power2.out", "immediateRender": False}, t0)
    js += FT(f"#{p}m-pos", {"opacity": 0}, {"opacity": 1, "duration": .5, "ease": "power2.out", "immediateRender": False}, t0) + FLK(f".{p}-fa", d, .7, 1.0, .14, 37) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · «Entonces vuelva…» (señala hacia una casa lejana con luz)
def s38():
    p = "s38"; d = DUR[p]
    s = BGP(p, "night", 38, 1180, (180, 740, 66), fogs=(1150, 1290), fog_op=.34)
    s += glowc(p, 820, 1250, 300, "#ffb347", .45, 5, "hg") + house(p, 820, 1300, .5, True, "#bdb4a2", "#6a3a32", "#4a2e1c", True, True, 5) + HAZE(p, 1250, 1940, .3)
    s += LOCA(f"{p}b", p, 260, 1830, 1.6, "front", "sad", "night")
    html, css, jn = NOMBRE(p, "VUELVA", 292, 150, "#f6f1de", T(p, 14, 3, -.15), d - .55)
    ta = T(p, 14, 2, 0)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 10) + BGPJS(p, d) + PERS(f"{p}b", d, 1.0, 3.0, (), 3) + FLK(f".{p}-hg", d, .7, 1.0, .14, 38)
    js += FT(f"#{p}b-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -96, "duration": .7, "ease": "power2.out", "immediateRender": False}, ta) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 39 · «… que a mí ya no me espera nadie.» (se aleja de espaldas y la niebla se la traga)
def s39():
    p = "s39"; d = DUR[p]
    s = BGP(p, "night", 39, 1180, (860, 660, 66), fogs=(1150, 1290), fog_op=.4) + sendero(p, 1180, 540, 540, 20, 900, "#101c26", "#1a2a38", "#3a4a66")
    s += MV(f"{p}b", LOCA(f"{p}b", p, 0, 0, 1.0, "back", "sad", "night")) + HAZE(p, 950, 1940, .55) + NIEBLAS(p, 4, 14, 1100, 1700, .42)
    html, css, jn = NOMBRE(p, "NADIE", 292, 160, "#f6f1de", T(p, 14, 11, -.35), d - .55)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + BGPJS(p, d) + NIEBLASJS(p, d) + MOVE(f"{p}b", 540, 560, 0, d, 1680, 1350, 1.05, .42, "power1.out") + LEGS(f"{p}b", d, .9, 10, 0, bob=2)
    js += TO(f"#{p}b-mv", {"opacity": .12, "duration": d * .7, "ease": "power1.in"}, round(d * .3, 3)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 40 · «Al amanecer lo hallaron vivo» (valle claro, el arriero tendido y dos vecinos)
def s40():
    p = "s40"; d = DUR[p]
    s = BGP(p, "dawn", 40, 1180, None, (230, 980, 96), fogs=(1170, 1290), fog_op=.2) + scrim(p, 740, 1130, .5, "#2a3a48") + rays(p, 230, 980, 6, "#fff3c9", .12, 70, 1800)
    s += YACE(f"{p}a", p, 1010, 1740, 1.25, GRIS, "dawn") + PAISANO(f"{p}b", p, 140, 1830, 1.3, "side", "calm", "dawn") + PAISANA(f"{p}c", p, 350, 1790, 1.2, "side", "scared", "dawn")
    html, css, jn = NOMBRE(p, "AL AMANECER", 292, 130, "#ffe08a", T(p, 15, 0, -.1), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + BGPJS(p, d) + PERS(f"{p}b", d, 1.0, 3.0, (), 3) + PERS(f"{p}c", d, 1.0, 3.0, (1.2,), 3) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 41 · «envuelto en una ruana que no era suya…» (primer plano del arriero y la ruana gris)
def s41():
    p = "s41"; d = DUR[p]
    s = BGP(p, "dawn", 41, 1180, None, (900, 960, 90), fogs=(1170, 1290), fog_op=.2) + scrim(p, 740, 1130, .5, "#2a3a48")
    s += YACE(f"{p}a", p, 960, 1700, 2.0, GRIS, "dawn") + glowc(p, 560, 1640, 260, "#fff0d0", .3, 6, "rg")
    html, css, jn = NOMBRE(p, "NO ERA SUYA", 292, 130, "#f6f1de", T(p, 15, 10, -.1), d - .55)
    js = CAMAT(p, 600, 1600, 1.0, 1.2, 540, 1600) + BGPJS(p, d) + PERS(f"{p}a", d, .8, 3.4, (1.6,), 3) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 42 · «todavía tibia» (la ruana humea)
def s42():
    p = "s42"; d = DUR[p]
    s = BGP(p, "dawn", 42, 1180, None, (180, 1000, 90), fogs=(1170, 1290), fog_op=.2) + scrim(p, 740, 1130, .5, "#2a3a48")
    s += YACE(f"{p}a", p, 880, 1740, 2.0, GRIS, "dawn") + glowc(p, 560, 1730, 320, "#ffb347", .4, 7, "wg") + VAHO(p, 560, 1640, 5, 7, "#fff6e2", .7, "vh", (70, 120))
    html, css, jn = NOMBRE(p, "TIBIA", 292, 170, "#ffcf6e", T(p, 15, 14, -.25), d - .55)
    js = CAMAT(p, 580, 1650, 1.1, 1.3, 600, 1620) + BGPJS(p, d) + VAHOJS(p, d, 260, "vh", 1.4) + FLK(f".{p}-wg", d, .7, 1.0, .16, 42) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 43 · «¿Quién te espera en casa?» (la ventana encendida en la noche)
def s43():
    p = "s43"; d = DUR[p]
    s = BGP(p, "night", 43, 1180, (880, 700, 64), fogs=(1170, 1290), fog_op=.3) + sendero(p, 1180, 540, 540, 20, 900, "#101c26", "#1a2a38", "#3a4a66")
    s += glowc(p, 540, 1380, 520, "#ffb347", .4, 8, "hg") + house(p, 540, 1500, .95, True, "#bdb4a2", "#6a3a32", "#4a2e1c", True, True, 8) + HAZE(p, 1500, 1940, .25)
    html, css = TITLE2(p, "¿QUIÉN TE", "ESPERA?", 292, 130, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + BGPJS(p, d) + FLK(f".{p}-hg", d, .7, 1.0, .14, 43) + TIN(f"#{p}-t", T(p, 16, 0, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 44 · tarjeta final: insignia, la pregunta, la casa con la luz encendida
def s44():
    p = "s44"; d = DUR[p]
    s = BGP(p, "night", 44, 1180, None, fogs=(1170, 1290), fog_op=.3) + glowc(p, 540, 1560, 560, "#ffd27a", .3, 9, "cg") + house(p, 540, 1650, .8, True, "#bdb4a2", "#6a3a32", "#4a2e1c", True, True, 9)
    s += BADGE(p, 540, 654, .36)
    html = (f'<div id="{p}-top"><span>¿QUIÉN TE ESPERA EN CASA?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 52, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + BGPJS(p, d) + FLK(f".{p}-cg", d, .6, 1.0, .14, 44)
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



