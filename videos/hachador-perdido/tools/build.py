#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'El Hachador Perdido' (9:16, episodio 20, octavo de Venezuela, registro TERROR: ~100,4 s, con minihistoria; se renderiza en FHD 1080x1920 con tools/render.sh). """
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
END = round(starts[-1] + D[-1] + 4.4, 2)     # cola de 4,4 s (ep. 20: la voz dura 95,97 s; la tarjeta final queda ≈ 100,4 s)
def at(l, f=0.0): return starts[l] + D[l] * f


# ------------------------------------------------------------ escenas: (id, línea, fracción)
def W(l, k): return round(WORDS[l][k][1] / D[l], 4)          # fracción de la línea l donde arranca la palabra k
def F(l, k, off=0.0): return round((WORDS[l][k][1] + off) / D[l], 4)   # ... con un desfase en segundos
def AFT(l, off): return round(1 + off / D[l], 4)                 # fracción de la línea l que cae 'off' s después de que termina
def wk(l, w): return next(k for k, x in enumerate(LINES[l].split()) if x.lower().strip('.,…¿?:;').startswith(w))   # índice de la palabra que empieza por w (primera coincidencia)
SCENE_DEF = [("s01",0,0),("s02",0,W(0,4)),("s03",0,W(0,10)),                # gancho: el monte en la niebla · el hacha clavada que suena · ojos de brasa y «NO VAYAS A VER»
             ("s04",1,0),("s05",1,W(1,7)),                                  # los llanos de Venezuela · el hachador que no creía en nada
             ("s06",2,0),("s07",2,W(2,5)),("s08",2,W(2,11)),                # los abuelos · Viernes Santo (la cruz) · herir el cuerpo de Dios
             ("s09",3,0),("s10",3,W(3,4)),("s11",3,W(3,12)),("s12",3,W(3,17)),   # él se reía · toma el hacha y va al monte · busca tronco · su propio ataúd
             ("s13",4,0),("s14",4,W(4,4)),("s15",4,W(4,7)),                 # el árbol enorme · levanta el hacha · nunca bajó el golpe
             ("s16",5,0),                                                   # murió ahí mismo, con el hacha en alto
             ("s17",6,0),("s18",6,W(6,8)),("s19",6,W(6,10)),("s20",6,W(6,14)),   # su alma vaga por el llano · alto, calvo · ojos de brasa · manos planas, de rana
             ("s21",7,0),("s22",7,W(7,5)),("s23",7,W(7,11)),                # no se anuncia con pasos · golpes de hacha · secos, largos, lejanos
             ("s24",8,0),("s25",8,W(8,8)),("s26",8,W(8,10)),("s27",8,W(8,13)),("s28",8,W(8,18)),("s29",8,W(8,21)),   # busca al que entra al monte · ambición · hambre · lo alcanza · paliza · muerte
             ("s30",9,0),("s31",9,W(9,6)),("s32",9,W(9,13)),("s33",9,W(9,15)),   # castigo · guardián · todos coinciden · el hacha sigue sonando
             ("s34",10,0),("s35",10,W(10,3)),("s36",10,W(10,9)),("s37",10,W(10,17)),   # MINIHISTORIA · un joven de un hato de Cojedes · sale a cortar palos · «Solo un rato»
             ("s38",11,0),("s39",11,W(11,4)),                               # el primer hachazo · desde el monte, llegó otro
             ("s40",12,0),("s41",12,W(12,8)),                               # el segundo, y otro más cerca · suelta el hacha y corre
             ("s42",13,0),("s43",13,W(13,9)),("s44",13,W(13,17)),           # amanece: el hacha clavada · el ataúd recién cortado · de su medida
             ("s45",14,0),("s46",14,W(14,5)),                               # esa finca · nadie corta nada en Semana Santa
             ("s47",15,0),                                                  # ¿qué harías si el monte te contestara?
             ("s48",16,0)]                                                  # cierre: Sígueme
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
# =========================================================== ESCENAS 1–12 · el gancho, los llanos, el hachador que no creía en nada, los abuelos, Viernes Santo, el ataúd propio
# ---------------------------------------------------------------- 1 · el monte en la niebla: un golpe de hacha llega de lejos (gancho)
def s01():
    p = "s01"; d = DUR[p]
    s = BG_MONTE(p, 1, "monte", 1300, (830, 660, 90), 1.0, 70)
    ws, wj = WAVES(p, 1130, 1120, .3, 4, -1, "wv", "#dfe9ff", 5, .5, 2.2, 8, .6, 62, 40)
    s += ws
    js = CAM(p, 1.0, 1.1, 0, -20, 0, 20) + MONTEJS(p, d) + wj
    return wrap(p, s, js)

# ---------------------------------------------------------------- 2 · un hacha clavada en el tronco, suena
def s02():
    p = "s02"; d = DUR[p]
    s = BG_MONTE(p, 2, "monte", 1300, (200, 700, 80), 1.0, 70, edge=False)
    s += tronco(520, -80, 1560, 420, "#0d1a2a", "#6a96c8", 5, False) + '<path d="M700 930 L760 1020 L690 1100Z" fill="#02060c" opacity=".8"/>'
    s += f'<g id="{p}-ax">' + hacha(1090, 1010, 2.0, -92) + '</g>' + astillas(p, 700, 1100, 12, 4, cls="ast", spread=120)
    s += ESTRELLA(p, 715, 1080, 1.0, cls="imp")
    ws, wj = WAVES(p, 1000, 1000, .5, 4, 1, "wv", "#dfe9ff", 6, .45, 2.0, 7, .6, 60, 60)
    s += ws
    th, tc, tj = TOC(p, f"{p}-toc", "¡TOC!", 700, 700, T(p, 0, 6, -.05), size=150, out=d - .4)
    js = CAM(p, 1.0, 1.1, 0, -20, 0, -10) + MONTEJS(p, d) + wj + tj + IMPACTO(p, T(p, 0, 6, -.05), svg_origin="715 1080") + CHIPS(p, T(p, 0, 6, -.05)) + SHAKE(p, T(p, 0, 6, -.05), 10, 6, .05)
    js += FT(f"#{p}-ax", {"rotation": 0, "svgOrigin": "1090 1010"}, {"rotation": 2.2, "duration": .12, "yoyo": True, "repeat": 3, "ease": "sine.inOut", "immediateRender": False}, T(p, 0, 6, -.05) + .05)
    return wrap(p, s, js, th, tc)

# ---------------------------------------------------------------- 3 · ojos de brasa entre los troncos: NO VAYAS A VER
def s03():
    p = "s03"; d = DUR[p]
    s = BG_MONTE(p, 3, "monte", 1300, None, 1.1, 40)
    s += glowc(p, 540, 1130, 380, "#ff6a14", .26, 5, "gl") + ojos_brasa(p, 540, 1130, 1.7, gap=40, cls="eb", k=7, op=.95)
    html, css = TITLE2(p, "NO VAYAS", "A VER", 292, 150, "#f6f1de", "#ff9a3a")
    js = CAM(p, 1.0, 1.16, 0, 0, 0, 40) + MONTEJS(p, d) + FLK(f".{p}-eb", d, .6, 1.0, .12, 3) + FLK(f".{p}-gl", d, .6, 1.0, .15, 5)
    js += FT(f".{p}-ebw", {"opacity": 0, "scale": .6, "svgOrigin": "540 1130"}, {"opacity": 1, "scale": 1, "duration": .35, "ease": "power2.out", "immediateRender": False}, .15) + TIN(f"#{p}-t", T(p, 0, 10, -.05), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · los llanos de Venezuela
def s04():
    p = "s04"; d = DUR[p]
    s = BG_LLANO(p, 4, 1240, (860, 720, 92)) + rancho(p, 210, 1250, .55, True)
    html, css = TITLE2(p, "LOS LLANOS", "DE VENEZUELA", 292, 112, "#f6f1de", "#ffe08a")
    js = CAM(p, 1.0, 1.1, 0, -20, 0, 10) + LLJS(p, d) + TIN(f"#{p}-t", T(p, 1, 0, -.05), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · vivía un hachador que no creía en nada
def s05():
    p = "s05"; d = DUR[p]
    s = BG_LLANO(p, 5, 1240, (180, 720, 80)) + rancho(p, 800, 1256, .7, True) + scrim(p, 780, 1120, .35)
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="front", state="calm", axe=180, tint="night"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + PLACE(f"{p}h", 540, 1690, 1.78) + PBREATH(f"{p}h", d, 4, 1.4) + BLINK(f"{p}h", [1.0, 2.4]) + IDLE(f"{p}h", d, 1.4, 3.0)
    js += ARMAX(f"{p}h", T(p, 1, 12, -.1), 0, 26, .35, "power2.out") + FT(f"#{p}h-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -26, "duration": .35, "ease": "power2.out", "immediateRender": False}, T(p, 1, 12, -.1))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 6 · los abuelos dicen…
def s06():
    p = "s06"; d = DUR[p]
    s = BG_LLANO(p, 6, 1240, (880, 700, 84)) + rancho(p, 300, 1258, .95, True, seed=4) + scrim(p, 780, 1120, .35)
    s += MV(f"{p}a", VIEJOS(f"{p}a", p, 0, 0, 1.0, who="abuela", tint="night")) + MV(f"{p}b", VIEJOS(f"{p}b", p, 0, 0, 1.0, who="abuelo", tint="night", flip=-1))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + PLACE(f"{p}a", 400, 1640, 1.5) + PLACE(f"{p}b", 700, 1650, 1.55) + TALK(f"{p}a", d, .2, .3) + BLINK(f"{p}a", [1.2, 2.8]) + BLINK(f"{p}b", [1.6, 3.0]) + PBREATH(f"{p}b", d, 4, 1.6)
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .5, "ease": "power2.out", "immediateRender": False}, .4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · en Viernes Santo no se corta nada (la cruz)
def s07():
    p = "s07"; d = DUR[p]
    s = BG_LLANO(p, 7, 1240, (540, 980, 130), stars_n=150) + f'<path d="M-40 1930 L-40 1500 Q300 1380 540 1360 Q800 1380 1120 1500 L1120 1930Z" fill="#050b14"/>' + scrim(p, 780, 1120, .3)
    s += glowc(p, 540, 900, 520, "#a87ac8", .28, 3, "gl") + cruz_morada(540, 1440, 1.35, cls=f"{p}-cr")
    html, css, jn = NOMBRE(p, "VIERNES SANTO", 292, 124, "#ffcf6e", T(p, 2, 5, -.1), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + LLJS(p, d) + jn + PULSE(f".{p}-gl", d, .55, 1.4) + FT(f".{p}-cr", {"opacity": 0}, {"opacity": 1, "duration": .6, "ease": "power1.out", "immediateRender": False}, .05)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · sería herir el cuerpo de Dios
def s08():
    p = "s08"; d = DUR[p]
    s = BG_MONTE(p, 8, "monte", 1300, None, 1.0, 40, edge=False)
    # un haz de luz en forma de cruz tras el tronco
    s += f'<g class="{p}-ray"><rect x="-80" y="760" width="1240" height="110" fill="#ffe9b0" opacity=".16" filter="url(#{p}-blur)"/><rect x="480" y="120" width="120" height="1500" fill="#ffe9b0" opacity=".14" filter="url(#{p}-blur)"/></g>'
    s += glowc(p, 540, 820, 480, "#ffe9b0", .35, 4, "gl")
    s += tronco(540, -80, 1600, 430, "#070e18", "#5a82b0", 5, False)
    # la herida del hachazo: corte en V con madera clara y savia roja que gotea
    s += f'<g class="{p}-wd"><path d="M400 1000 L700 1010 L548 1140Z" fill="#e0b880"/><path d="M426 1010 L676 1018 L548 1118Z" fill="#1a0a06"/><path d="M548 1118 L548 1140" stroke="#7a1a14" stroke-width="6"/>'
    s += f'<path class="{p}-sap" d="M548 1130 Q544 1200 550 1280 M470 1020 Q466 1070 472 1130" stroke="#9a1c14" stroke-width="11" stroke-linecap="round" fill="none"/><circle class="{p}-sap2" cx="550" cy="1292" r="10" fill="#9a1c14"/></g>'
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + MONTEJS(p, d) + PULSE(f".{p}-gl", d, .5, 1.3) + PULSE(f".{p}-ray", d, .6, 1.6)
    js += FT(f".{p}-sap", {"opacity": 0}, {"opacity": 1, "duration": .6, "ease": "power1.out", "immediateRender": False}, T(p, 2, 12, -.1)) + FT(f".{p}-sap2", {"y": -150, "opacity": 0}, {"y": 0, "opacity": 1, "duration": 1.0, "ease": "power2.in", "immediateRender": False}, T(p, 2, 12, 0))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · pero él se reía
def s09():
    p = "s09"; d = DUR[p]
    s = BG_LLANO(p, 9, 1240, (860, 700, 88)) + rancho(p, 220, 1252, .62, True, seed=3) + scrim(p, 780, 1120, .35)
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="front", state="laugh", axe=180, tint="night"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + PLACE(f"{p}h", 540, 1700, 1.9) + PBREATH(f"{p}h", d, 9, .5) + TALK(f"{p}h", d, 0, .24)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · tomó su hacha y se fue al monte
def s10():
    p = "s10"; d = DUR[p]
    s = BG_LLANO(p, 10, 1240, (830, 720, 88), palms=((90, .9), (990, 1.0))) + rancho(p, 150, 1258, .6, True, seed=5)
    s += '<g>' + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#050a12"/>' for x, y, rx, ry in ((850, 1215, 70, 46), (930, 1190, 80, 60), (1010, 1210, 90, 52), (1070, 1180, 70, 70), (780, 1232, 50, 30))) + '</g>'
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", axe=180, tint="night"))
    js = CAM(p, 1.0, 1.08, 0, -10, 0, 10) + LLJS(p, d) + MOVE(f"{p}h", 360, 800, .2, d - .1, 1640, 1560, 1.35, .95, "none") + LEGS(f"{p}h", d, .6, 20, .2, bob=6) + FT(f"#{p}h-ax", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": .3, "yoyo": True, "repeat": int(d / .3), "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 11 · a buscar tronco
def s11():
    p = "s11"; d = DUR[p]
    s = BG_MONTE(p, 11, "monte", 1300, (200, 720, 80), 1.0, 60)
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", axe=180, tint="night"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 60) + MONTEJS(p, d) + PLACE(f"{p}h", 540, 1680, 1.15) + FT(f"#{p}h-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -16, "duration": 1.0, "ease": "sine.inOut", "immediateRender": False}, .3) + PBREATH(f"{p}h", d, 3, 1.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 12 · su propio ataúd
def s12():
    p = "s12"; d = DUR[p]
    s = BG_MONTE(p, 12, "monte", 1300, None, 1.0, 40, edge=False)
    s += tronco(540, -80, 1600, 520, "#070e18", "#4a76a8", 8, False) + glowc(p, 540, 1130, 420, "#ffe9b0", .22, 4, "gl")
    s += f'<g class="{p}-ca">' + ataud(f"{p}k", 540, 1230, 1.55) + silueta_hombre(540, 1248, 1.26, cls=f"{p}-sh") + '</g>'
    html, css = TITLE2(p, "SU PROPIO", "ATAÚD", 292, 126, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + MONTEJS(p, d) + FT(f".{p}-ca", {"opacity": 0, "scale": .85, "svgOrigin": "540 1230"}, {"opacity": 1, "scale": 1, "duration": .45, "ease": "back.out(1.4)", "immediateRender": False}, .15) + TIN(f"#{p}-t", .1, d - .5)
    js += PULSE(f".{p}-sh", d, .5, .5)
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 13–23 · el árbol enorme, el hacha en alto, la muerte, el espectro (alto, calvo, ojos de brasa, manos de rana), los golpes de hacha
# ---------------------------------------------------------------- 13 · escogió un árbol enorme
def s13():
    p = "s13"; d = DUR[p]
    s = BG_MONTE(p, 13, "monte", 1300, (170, 640, 80), .8, 60, edge=False)
    s += tronco(560, -500, 1780, 700, "#0d1a2a", "#6a96c8", 13, False) + glowc(p, 300, 900, 300, "#9fb4d8", .12, 2, "gl")
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", axe=180, tint="night"))
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 130) + MONTEJS(p, d) + PLACE(f"{p}h", 170, 1790, .8) + FT(f"#{p}h-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -14, "duration": .9, "ease": "sine.inOut", "immediateRender": False}, .3) + PBREATH(f"{p}h", d, 2, 1.3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 14 · levantó el hacha…
def s14():
    p = "s14"; d = DUR[p]
    s = BG_MONTE(p, 14, "monte", 1300, None, 1.0, 50, edge=False)
    s += tronco(540, -300, 1800, 800, "#0d1a2a", "#6a96c8", 14, False) + glowc(p, 540, 1100, 400, "#9fb4d8", .3, 3, "gl")
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", axe=180, tint="night"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 40) + MONTEJS(p, d) + PLACE(f"{p}h", 540, 1800, 1.5) + ARMAX(f"{p}h", .35, 0, -165, 1.0, "power2.out") + PULSE(f".{p}-gl", d, .5, 1.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · y nunca bajó el golpe (todo se detiene)
def s15():
    p = "s15"; d = DUR[p]
    s = BG_MONTE(p, 14, "monte", 1300, None, 1.0, 50, edge=False)
    s += tronco(540, -300, 1800, 800, "#0d1a2a", "#6a96c8", 14, False) + glowc(p, 540, 1100, 400, "#9fb4d8", .3, 3, "gl")
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", axe=180, tint="night"))
    fs, fj = FLASH(p, T(p, 4, 9, -.1), .9, "#ffffff", .85)
    s += f'<rect class="{p}-vl" width="1080" height="1920" fill="#7f94b4" opacity="0"/>' + fs
    js = CAM(p, 1.08, 1.12, 0, 0, 20, 30) + PLACE(f"{p}h", 540, 1800, 1.5) + AXPOSE(f"{p}h", -165) + fj
    js += "".join(FT(f"#{p}h-{n}", {"rotation": -165, "svgOrigin": "0 0"}, {"rotation": -172, "duration": .16, "ease": "sine.inOut", "yoyo": True, "repeat": 3, "immediateRender": False}, .1) for n in ("aR", "ax"))
    js += TO(f".{p}-vl", {"opacity": .42, "duration": .5, "ease": "power1.out"}, T(p, 4, 9, -.05)) + TO(f".{p}-gl", {"opacity": .05, "duration": .4}, T(p, 4, 9, -.05))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · murió ahí mismo, con el hacha en alto
def s16():
    p = "s16"; d = DUR[p]
    s = BG_MONTE(p, 16, "monte", 1300, (540, 820, 120), .9, 80, edge=False) + glowc(p, 540, 900, 520, "#cfe0ff", .3, 4, "gl") + scrim(p, 740, 1130, .4)
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", axe=180, tint="sil")) + VAHO(p, 540, 1830, 5, 3, "#cfe0ff", .28, "vh", (70, 110))
    js = CAMAT(p, 540, 1300, 1.0, 1.3, 540, 1150, 540, 1080) + MONTEJS(p, d) + PLACE(f"{p}h", 540, 1800, 1.5) + AXPOSE(f"{p}h", -165) + VAHOJS(p, d, 260, "vh", 2.4) + PULSE(f".{p}-gl", d, .6, 1.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · desde entonces su alma vaga por el llano
def s17():
    p = "s17"; d = DUR[p]
    s = BG_LLANO(p, 17, 1240, (230, 700, 84), palms=((880, .9), (1040, 1.0), (360, .5)))
    s += tronco(150, 760, 1260, 90, "#050a12", "#2a4a66", 17, False, grietas=False) + VAHO(p, 150, 1230, 5, 2, "#cfe0ff", .5, "vh", (50, 90))
    s += MV(f"{p}e", espectro(f"{p}e", p, 0, 0, 1.0, eyes=True, axe=180, shadow=False))
    js = CAM(p, 1.0, 1.1, 0, -10, 0, 10) + LLJS(p, d) + VAHOJS(p, d, 300, "vh", 2.2) + MOVE(f"{p}e", 720, 650, 0, d, 1250, 1256, .3, .4) + FT(f"#{p}e-mv", {"opacity": 0}, {"opacity": 1, "duration": 1.0, "ease": "power1.in", "immediateRender": False}, .5)
    js += FLK(f".{p}e-eb", d, .6, 1.0, .12, 4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · alto, calvo,
def s18():
    p = "s18"; d = DUR[p]
    s = BG_MONTE(p, 18, "monte", 1300, (870, 700, 80), 1.0, 70, edge=False) + glowc(p, 540, 800, 420, "#cfe0ff", .16, 4, "gl")
    s += MV(f"{p}e", espectro(f"{p}e", p, 0, 0, 1.0, eyes=False, axe=180))
    js = CAMAT(p, 540, 640, 1.0, 1.75, 540, 640, 540, 760, .9, d, "power2.inOut")
    js += MONTEJS(p, d) + PLACE(f"{p}e", 540, 1340, .95) + SWAY(f"#{p}e-aL", 2.5, 2.4, "0 0") + SWAY(f"#{p}e-aR", -2.5, 2.4, "0 0")
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · de ojos como brasas
def s19():
    p = "s19"; d = DUR[p]
    s = BG_MONTE(p, 19, "monte", 1300, None, 1.0, 50, edge=False) + glowc(p, 540, 700, 520, "#ff6a14", .22, 5, "gl")
    s += MV(f"{p}b", espectro_busto(f"{p}b", p, 0, 0, 1.0, eyes=True))
    html, css, jn = NOMBRE(p, "OJOS DE BRASA", 292, 118, "#ff9a3a", T(p, 6, 10, -.05), d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + MONTEJS(p, d) + PLACE(f"{p}b", 540, 720, 1.9) + jn + FLK(f".{p}b-eb", d, .6, 1.0, .1, 5) + FLK(f".{p}-gl", d, .5, 1.0, .15, 7)
    js += FT(f"#{p}b-eyes", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power2.out", "immediateRender": False}, T(p, 6, 11, -.2))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · manos planas, como de rana
def s20():
    p = "s20"; d = DUR[p]
    s = BG_MONTE(p, 20, "monte", 1300, (200, 700, 80), 1.0, 60, edge=False)
    s += MV(f"{p}a", mano_rana(f"{p}a", 0, 0, 1.0, -7)) + MV(f"{p}b", mano_rana(f"{p}b", 0, 0, 1.0, 7, flip=-1)) + rana(540, 1840, 1.4, cls=f"{p}-fr")
    html, css, jn = NOMBRE(p, "MANOS DE RANA", 292, 118, "#cfe0ff", T(p, 6, 14, -.05), d - .5)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 10) + MONTEJS(p, d) + MOVE(f"{p}a", 250, 240, 0, .8, 2350, 1860, 1.7, 1.7, "power2.out") + MOVE(f"{p}b", 830, 840, 0, .8, 2350, 1860, 1.7, 1.7, "power2.out") + jn
    js += MOVE(f"{p}a", 240, 230, .8, d, 1860, 1840, 1.7, 1.7, "sine.inOut", False) + MOVE(f"{p}b", 840, 850, .8, d, 1860, 1840, 1.7, 1.7, "sine.inOut", False)
    js += FT(f".{p}-fr", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power2.out", "immediateRender": False}, T(p, 6, 17, -.1))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · no se anuncia con pasos (las huellas se borran)
def s21():
    p = "s21"; d = DUR[p]
    s = BG_LLANO(p, 21, 1240, (830, 700, 84)) + path_road(1236, "#1b2232", "#283044")
    fps = [(470 + (44 if k % 2 else -44) - k * 8, 1780 - k * 92, .95 - k * .09, (9 if k % 2 else -9)) for k in range(6)]
    s += "".join(f'<g class="{p}-fp{k}">' + footprint(x, y, sc, rot, "#0a0e18", "#3a4660") + '</g>' for k, (x, y, sc, rot) in enumerate(fps))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + LLJS(p, d)
    js += "".join(TO(f".{p}-fp{k}", {"opacity": 0, "duration": .45, "ease": "power1.in"}, round(.3 + k * .24, 2)) for k in range(6))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · se anuncia con golpes de hacha
def s22():
    p = "s22"; d = DUR[p]
    s = BG_LLANO(p, 22, 1240, (860, 700, 84)) + COPAS_L(-40, 330, 1240, seed=5)
    s += MV(f"{p}e", espectro(f"{p}e", p, 0, 0, 1.0, eyes=True, axe=180, shadow=False))
    ws1, wj1 = WAVES(p, 250, 1100, .9, 4, 1, "wv1", "#dfe9ff", 6, .45, 2.0, 7, .6, 60, 40); ws2, wj2 = WAVES(p, 250, 1100, 1.8, 4, 1, "wv2", "#dfe9ff", 6, .45, 2.0, 7, .6, 60, 40)
    h1, c1, j1 = TOC(p, f"{p}-ta", "¡TOC!", 430, 780, .9, size=120, out=1.55); h2, c2, j2 = TOC(p, f"{p}-tb", "¡TOC!", 690, 690, 1.8, size=140, out=d - .4, rot=7)
    html, css, jn = NOMBRE(p, "GOLPES DE HACHA", 292, 112, "#ffcf6e", T(p, 7, 5, -.05), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + PLACE(f"{p}e", 230, 1245, .32) + ESHACHAZOS(f"{p}e", [.3, 1.2]) + FLK(f".{p}e-eb", d, .6, 1.0, .12, 6) + wj1 + wj2 + j1 + j2 + jn + SHAKE(p, .9, 6, 6, .05) + SHAKE(p, 1.8, 8, 6, .05)
    return wrap(p, s + ws1 + ws2, js, html + h1 + h2, css + c1 + c2)

# ---------------------------------------------------------------- 23 · secos, largos, lejanos
def s23():
    p = "s23"; d = DUR[p]
    s = BG_LLANO(p, 23, 1240, (540, 640, 90)) + COPAS_L(-40, 1120, 1244, col="#04080f", seed=7, h=30)
    s += MV(f"{p}e", espectro(f"{p}e", p, 0, 0, 1.0, eyes=True, axe=180, shadow=False))
    rj = ""
    for k, (t, sc, op) in enumerate(((.75, 7, .7), (1.6, 11, .5), (2.6, 16, .3))):
        s += RINGS_SVG(p, 540, 1235, 2, "#dfe9ff", f"rg{k}", 4)
        rj += RINGS_JS(p, 540, 1235, t, 2, .35, 1.8 + k * .4, sc, op, f"rg{k}", sc * .38)
    js = CAMAT(p, 540, 1235, 1.0, 1.15, 540, 1235, 540, 1100) + LLJS(p, d) + PLACE(f"{p}e", 540, 1243, .2) + ESHACHAZOS(f"{p}e", [.15, 1.0, 2.0]) + FLK(f".{p}e-eb", d, .6, 1.0, .12, 8) + rj
    return wrap(p, s, js)
# =========================================================== ESCENAS 24–33 · a quién busca (ambición, hambre), la paliza, la muerte, castigo o guardián, el hacha sigue sonando
# ---------------------------------------------------------------- 24 · busca a quien entra al monte
def s24():
    p = "s24"; d = DUR[p]
    s = BG_MONTE(p, 24, "monte", 1300, None, 1.1, 40) + glowc(p, 300, 1130, 260, "#ff6a14", .18, 5, "gl") + ojos_brasa(p, 300, 1130, 1.0, gap=34, cls="eb", k=7, op=.9)
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", axe=180, tint="night"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + MONTEJS(p, d) + MOVE(f"{p}h", 800, 640, 0, d, 1800, 1790, .95, .9) + LEGS(f"{p}h", d, .62, 18, 0, bob=5) + FLK(f".{p}-eb", d, .6, 1.0, .12, 3) + FLK(f".{p}-gl", d, .6, 1.0, .15, 5)
    js += FT(f".{p}-ebw", {"opacity": 0}, {"opacity": 1, "duration": .5, "ease": "power1.in", "immediateRender": False}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · por ambición (troncos y monedas)
def s25():
    p = "s25"; d = DUR[p]
    s = BG_MONTE(p, 25, "monte", 1300, (850, 700, 80), 1.0, 60) + scrim(p, 780, 1120, .3)
    s += pila_troncos(770, 1790, .85, n=(4, 3, 2)) + bolsa_monedas(930, 1790, 1.1) + sparkle(p, 900, 1650, 1.4, "spk") + sparkle(p, 960, 1700, 1.0, "spk2")
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="front", state="laugh", axe=180, tint="night"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + MONTEJS(p, d) + PLACE(f"{p}h", 340, 1790, 1.3) + PBREATH(f"{p}h", d, 6, .45) + TALK(f"{p}h", d, 0, .25) + PULSE(f".{p}-spk", d, .3, .5) + PULSE(f".{p}-spk2", d, .3, .7)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 26 · no por hambre (leña y un fogón)
def s26():
    p = "s26"; d = DUR[p]
    s = BG_MONTE(p, 26, "monte", 1300, (850, 700, 80), 1.0, 60) + scrim(p, 780, 1120, .3)
    s += fogata(f"{p}f", p, 780, 1800, 1.0, True, 300)
    s += "".join(f'<path d="M{150 + k * 14} {1790 - k * 2} L{300 + k * 10} {1810 + k * 3}" stroke="#4a2e1c" stroke-width="{9 - k}" stroke-linecap="round"/>' for k in range(4))
    s += MV(f"{p}h", PAISANO(f"{p}h", p, 0, 0, 1.0, face="front", state="sad", tint="night", flip=-1))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + MONTEJS(p, d) + PLACE(f"{p}h", 450, 1790, 1.3) + PBREATH(f"{p}h", d, 3, 1.5) + FLAMES(f"{p}f", d, .2) + FGLOW(p, d) + BLINK(f"{p}h", [.8, 1.8])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 27 · y a ese lo alcanza: el espectro se acerca
def s27():
    p = "s27"; d = DUR[p]
    s = BG_MONTE(p, 27, "monte", 1300, None, 1.1, 40) + glowc(p, 540, 760, 420, "#ff6a14", .16, 5, "gl")
    s += MV(f"{p}e", espectro(f"{p}e", p, 0, 0, 1.0, eyes=True, axe=180)) + pila_troncos(260, 1820, .7, n=(3, 2))
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", axe=None, tint="night"))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + MONTEJS(p, d) + MOVE(f"{p}e", 540, 540, 0, d, 1490, 1560, .95, 1.3, "power1.in") + MOVE(f"{p}h", 600, 600, 0, d, 1830, 1830, 1.15, 1.15) + FLK(f".{p}e-eb", d, .6, 1.0, .12, 9) + FLK(f".{p}-gl", d, .5, 1.0, .12, 2)
    js += FT(f"#{p}h-body", {"x": -2}, {"x": 2, "duration": .06, "yoyo": True, "repeat": int(d / .06), "ease": "none"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 28 · con una paliza…
def s28():
    p = "s28"; d = DUR[p]
    s = BG_MONTE(p, 28, "monte", 1300, None, 1.1, 40)
    s += MV(f"{p}e", espectro(f"{p}e", p, 0, 0, 1.0, eyes=True, axe=180))
    s += MV(f"{p}h", HAC(f"{p}h", p, 0, 0, 1.0, face="front", state="scared", axe=None, tint="night"))
    rf, rj = RED_FLASH(p, .62, .6, .5)
    s += ESTRELLA(p, 540, 1560, 1.3, cls="imp") + rf
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 10) + MONTEJS(p, d) + PLACE(f"{p}e", 540, 1500, 1.15) + PLACE(f"{p}h", 540, 1850, 1.15) + ESHACHAZOS(f"{p}e", [-.1], up=-150, dn=40) + rj + IMPACTO(p, .62, svg_origin="540 1560", sc=1.4) + SHAKE(p, .62, 16, 8, .05)
    js += FT(f"#{p}h-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 150, "duration": .3, "ease": "power2.out", "immediateRender": False}, .1) + FT(f"#{p}h-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .3, "ease": "power2.out", "immediateRender": False}, .1)
    js += FT(f"#{p}h-body", {"x": -3}, {"x": 3, "duration": .05, "yoyo": True, "repeat": int(d / .05), "ease": "none"}, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 29 · o con la muerte (el sombrero y la cruz)
def s29():
    p = "s29"; d = DUR[p]
    s = BG_MONTE(p, 29, "monte", 1300, (850, 680, 84), 1.0, 70, edge=False) + glowc(p, 540, 1650, 420, "#cfe0ff", .08, 3, "gl")
    s += tumba_cruz(700, 1690, 1.7) + sombrero_paja(430, 1740, 1.5, -8) + VAHO(p, 540, 1760, 4, 6, "#cfe0ff", .15, "vh", (80, 130))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 40) + MONTEJS(p, d) + VAHOJS(p, d, 160, "vh", 2.6) + PULSE(f".{p}-gl", d, .5, 1.4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 30 · unos dicen que es un castigo (el rayo)
def s30():
    p = "s30"; d = DUR[p]
    s = BG_MONTE(p, 30, "monte", 1300, None, .9, 30, edge=False)
    s += tronco(540, 760, 1500, 220, "#0d1a2a", "#6a96c8", 30, False) + '<path d="M440 770 L500 700 L540 760 L590 690 L640 770Z" fill="#0d1a2a"/>'
    rs, rj = RAYOS(p, [(T(p, 9, 3, -.15), 430, -40, 540, 730, 4), (T(p, 9, 3, .35), 640, -40, 560, 730, 7)], "#d4e8ff", .45)
    html, css = TITLE2(p, "¿CASTIGO", "O GUARDIÁN?", 292, 112, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + MONTEJS(p, d) + rj + SHAKE(p, T(p, 9, 3, -.15), 10, 6, .05) + TIN(f"#{p}-t", T(p, 9, 0, -.05), d - .5)
    return wrap(p, s + rs, js, html, css)

# ---------------------------------------------------------------- 31 · el guardián del monte
def s31():
    p = "s31"; d = DUR[p]
    s = BG_MONTE(p, 31, "monte", 1300, (230, 700, 84), 1.0, 90) + glowc(p, 700, 900, 460, "#5fd0b0", .14, 6, "gl") + fireflies(p, 14, 31, 1180, 1760)
    s += MV(f"{p}d", venado(f"{p}d", p, 0, 0, 1.0, 1, "night")) + MV(f"{p}e", espectro(f"{p}e", p, 0, 0, 1.0, eyes=True, axe=180))
    js = CAM(p, 1.0, 1.1, 0, -10, 0, 20) + MONTEJS(p, d) + FIRE(p, 14, d, 50) + PLACE(f"{p}d", 270, 1640, 1.15) + PLACE(f"{p}e", 700, 1500, .95) + FLK(f".{p}e-eb", d, .7, 1.0, .15, 3) + PULSE(f".{p}-gl", d, .6, 1.6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 32 · todos coinciden
def s32():
    p = "s32"; d = DUR[p]
    s = BG_LLANO(p, 32, 1240, (860, 700, 84)) + COPAS_L(-40, 1120, 1244, col="#04080f", seed=9, h=24)
    s += MV(f"{p}a", HAC(f"{p}a", p, 0, 0, 1.0, face="back", state="calm", axe=180, tint="night")) + MV(f"{p}b", PAISANO(f"{p}b", p, 0, 0, 1.0, face="back", state="calm", tint="night"))
    s += MV(f"{p}c", PAISANA(f"{p}c", p, 0, 0, 1.0, face="back", state="calm", tint="night")) + MV(f"{p}d", VIEJOS(f"{p}d", p, 0, 0, 1.0, face="back", who="abuelo", tint="night"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + PLACE(f"{p}a", 230, 1790, 1.15) + PLACE(f"{p}b", 450, 1800, 1.2) + PLACE(f"{p}c", 650, 1790, 1.15) + PLACE(f"{p}d", 860, 1800, 1.2)
    for k, c in enumerate("abcd"): js += FT(f"#{p}{c}-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": (-9 if k % 2 else 9), "duration": .5, "ease": "sine.inOut", "immediateRender": False}, .2 + k * .18) + PBREATH(f"{p}{c}", d, 2, 1.4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 33 · el hacha sigue sonando
def s33():
    p = "s33"; d = DUR[p]
    s = BG_MONTE(p, 33, "monte", 1300, (200, 700, 80), 1.0, 70) + tocon(p, 540, 1620, 1.3, True)
    s += f'<g id="{p}-ax">' + hacha(540, 1120, 1.3, 180) + '</g>' + astillas(p, 540, 1380, 10, 6, cls="ast", spread=150)
    s += ojos_brasa(p, 880, 1090, .8, gap=34, cls="eb", k=7, op=.85) + ESTRELLA(p, 540, 1380, 1.0, cls="imp")
    ws, wj = WAVES(p, 540, 1380, .25, 5, 1, "wv", "#dfe9ff", 6, .5, 2.2, 8, .6, 70, 50); ws2, wj2 = WAVES(p, 540, 1380, .25, 5, -1, "wv2", "#dfe9ff", 6, .5, 2.2, 8, .6, 70, 50)
    th, tc, tj = TOC(p, f"{p}-toc", "¡TOC!", 540, 760, .3, size=150, out=d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + MONTEJS(p, d) + wj + wj2 + tj + IMPACTO(p, .3, svg_origin="540 1380") + CHIPS(p, .3) + SHAKE(p, .3, 10, 6, .05) + FLK(f".{p}-eb", d, .6, 1.0, .12, 7)
    js += FT(f".{p}-ebw", {"opacity": 0}, {"opacity": 1, "duration": .6, "ease": "power1.in", "immediateRender": False}, 1.2) + FT(f"#{p}-ax", {"rotation": 0, "svgOrigin": "540 1120"}, {"rotation": 2.5, "duration": .12, "yoyo": True, "repeat": 3, "ease": "sine.inOut", "immediateRender": False}, .35)
    return wrap(p, s + ws + ws2, js, th, tc)
# =========================================================== ESCENAS 34–48 · la minihistoria del joven de Cojedes (luz ámbar), el amanecer con el ataúd, el cierre
def GASH(p, x, y, s=1.0, cls="wd"):
    """herida del hachazo en un tronco: corte en V de madera clara con interior oscuro y un hilo de savia (solo se anima la opacidad)"""
    return (f'<g class="{p}-{cls}" transform="translate({x},{y}) scale({s})"><path d="M-130 -40 L130 -34 L4 84Z" fill="#e0b880"/><path d="M-100 -30 L102 -26 L2 58Z" fill="#1a0a06"/>'
            f'<path d="M2 84 Q-3 140 4 220" stroke="#7a1a14" stroke-width="9" stroke-linecap="round" fill="none"/></g>')

# ---------------------------------------------------------------- 34 · tarjeta MINIHISTORIA (ámbar)
def s34():
    p = "s34"; d = DUR[p]
    s = BG_MONTE(p, 34, "amber", 1300, None, 1.0, 0) + glowc(p, 540, 1300, 560, "#ffb347", .3, 1, "gl")
    s += BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + MONTEJS(p, d) + FLK(f".{p}-gl", d, .6, 1.0, .14, 29)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · un joven de un hato de Cojedes
def s35():
    p = "s35"; d = DUR[p]
    s = BG_AMB(p, 35, (860, 520, 80)) + rancho(p, 200, 1262, .7, True, seed=6) + glowc(p, 200, 1200, 260, "#ffcf7a", .3, 2, "gl")
    s += MV(f"{p}h", JOVEN(f"{p}h", p, 0, 0, 1.0, face="front", state="calm", tint="amber", axe=180))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + FIRE(p, 10, d, 50) + FLK(f".{p}-gl", d, .6, 1.0, .14, 5)
    js += MOVE(f"{p}h", 640, 560, 0, d, 1560, 1790, .9, 1.25, "none") + LEGS(f"{p}h", d, .55, 16, 0, bob=6) + BLINK(f"{p}h", [.7, 1.6])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · salió un Viernes Santo a cortar unos palos (de espaldas hacia el monte)
def s36():
    p = "s36"; d = DUR[p]
    s = BG_MONTE(p, 36, "amber", 1300, None, 1.0, 0, sun_xy=(240, 800, 84)) + glowc(p, 240, 800, 380, "#ffb347", .22, 1, "gl")
    s += MV(f"{p}h", JOVEN(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", tint="amber", axe=180))
    html, css, jn = NOMBRE(p, "VIERNES SANTO", 292, 112, "#ffcf6e", T(p, 10, 11, -.1), d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + MONTEJS(p, d) + FLK(f".{p}-gl", d, .6, 1.0, .15, 6) + jn
    js += MOVE(f"{p}h", 400, 700, 0, d, 1800, 1780, 1.3, 1.05, "none") + LEGS(f"{p}h", d, .6, 18, 0, bob=6) + FT(f"#{p}h-ax", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": .3, "yoyo": True, "repeat": int(d / .3), "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 37 · «Solo un rato», se dijo (busto del joven, rostro bajo los subtítulos)
def s37():
    p = "s37"; d = DUR[p]
    s = BG_MONTE(p, 37, "amber", 1300, None, 1.0, 0, edge=False) + glowc(p, 540, 1480, 460, "#ffb347", .26, 1, "gl")
    s += MV(f"{p}h", JOVEN(f"{p}h", p, 0, 0, 1.0, face="front", state="calm", tint="amber", axe=None))
    html, css, jn = NOMBRE(p, "«SOLO UN RATO»", 292, 104, "#ffcf6e", T(p, 10, 17, -.1), d - .5)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + MONTEJS(p, d) + FLK(f".{p}-gl", d, .6, 1.0, .15, 7) + jn + PLACE(f"{p}h", 540, 2230, 2.5) + BLINK(f"{p}h", [.6, 1.7]) + TALK(f"{p}h", d, T(p, 10, 20, -.1), .28) + PBREATH(f"{p}h", d, 4, 1.1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · dio el primer hachazo
def s38():
    p = "s38"; d = DUR[p]; ti = round(T(p, 11, 3, -.12), 3)
    s = BG_MONTE(p, 38, "amber", 1300, None, 1.0, 0, edge=False)
    s += tronco(780, -80, 1700, 420, "#3a2418", "#e0a860", 38, False) + glowc(p, 760, 1150, 420, "#ffb347", .22, 1, "gl")
    s += GASH(p, 665, 1495, .7, "wd") + astillas(p, 640, 1500, 10, 5, cls="ast", spread=120) + ESTRELLA(p, 625, 1500, 1.0, cls="imp")
    s += MV(f"{p}h", JOVEN(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", tint="amber", axe=180))
    th, tc, tj = TOC(p, f"{p}-toc", "¡TOC!", 700, 660, ti, size=130, out=d - .15)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 30) + MONTEJS(p, d) + PLACE(f"{p}h", 240, 1800, 1.4) + HACHAZOS(f"{p}h", [round(ti - .70, 3)], up=-150, dn=-100) + FLK(f".{p}-gl", d, .6, 1.0, .14, 4) + tj
    js += FT(f".{p}-wd", {"opacity": 0}, {"opacity": 1, "duration": .1, "ease": "none", "immediateRender": False}, ti) + IMPACTO(p, ti, svg_origin="625 1500") + CHIPS(p, ti) + SHAKE(p, ti, 10, 6, .05)
    return wrap(p, s, js, th, tc)

# ---------------------------------------------------------------- 39 · y desde el monte, llegó otro (el eco que no es eco)
def s39():
    p = "s39"; d = DUR[p]; te = T(p, 11, 8, -.35)
    s = BG_MONTE(p, 39, "amber", 1300, None, 1.0, 0) + glowc(p, 800, 700, 260, "#ff6a14", .18, 5, "gl")
    s += ojos_brasa(p, 800, 700, .8, gap=34, cls="eb", k=7, op=.9)
    ws, wj = WAVES(p, 800, 700, te, 5, -1, "wv", "#ffd9a0", 6, .5, 2.2, 8, .6, 70, 50)
    s += ws + MV(f"{p}h", JOVEN(f"{p}h", p, 0, 0, 1.0, face="front", state="scared", tint="amber", axe=180))
    th, tc, tj = TOC(p, f"{p}-toc", "¡TOC!", 640, 470, te, size=120, col="#ffb070", rot=7, out=d - .25)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + MONTEJS(p, d) + wj + tj + PLACE(f"{p}h", 330, 1790, 1.25) + PBREATH(f"{p}h", d, 3, .9) + FLK(f".{p}-eb", d, .6, 1.0, .12, 3) + FLK(f".{p}-gl", d, .6, 1.0, .15, 5)
    js += FT(f"#{p}h-body", {"x": -2}, {"x": 2, "duration": .06, "yoyo": True, "repeat": int(d / .06), "ease": "none"}, te)
    js += FT(f".{p}-ebw", {"opacity": 0, "scale": .5, "svgOrigin": "800 700"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "power2.out", "immediateRender": False}, round(te + .2, 3))
    js += SHAKE(p, te + .1, 8, 6, .05)
    return wrap(p, s, js, th, tc)

# ---------------------------------------------------------------- 40 · dio el segundo… y otro respondió, más cerca
def s40():
    p = "s40"; d = DUR[p]; ti = round(T(p, 12, 2, .3), 3); te = T(p, 12, 5, -.3); tm = T(p, 12, 6, -.4)
    s = BG_MONTE(p, 40, "amber", 1300, None, 1.0, 0, edge=False)
    s += tronco(780, -80, 1700, 420, "#3a2418", "#e0a860", 38, False) + glowc(p, 760, 1150, 420, "#ffb347", .2, 1, "gl")
    s += GASH(p, 665, 1495, .7, "wd0") + GASH(p, 660, 1600, .6, "wd") + astillas(p, 640, 1595, 10, 6, cls="ast", spread=120) + ESTRELLA(p, 612, 1590, 1.0, cls="imp")
    s += glowc(p, 210, 700, 300, "#ff6a14", .2, 5, "gl2") + ojos_brasa(p, 210, 700, .7, gap=34, cls="eb", k=7, op=.95)
    ws, wj = WAVES(p, 210, 700, te, 6, 1, "wv", "#ffd9a0", 7, .45, 2.2, 9, .7, 70, 50)
    s += ws + MV(f"{p}h", JOVEN(f"{p}h", p, 0, 0, 1.0, face="back", state="calm", tint="amber", axe=180))
    th, tc, tj = TOC(p, f"{p}-toc", "¡TOC!", 740, 700, ti, size=130, out=ti + .7)
    h2, c2, j2 = TOC(p, f"{p}-toc2", "¡TOC!", 430, 440, te, size=160, col="#ffb070", rot=-7, out=d - .4)
    js = CAM(p, 1.0, 1.14, 0, -30, 0, -20) + MONTEJS(p, d) + PLACE(f"{p}h", 240, 1780, 1.4) + HACHAZOS(f"{p}h", [round(ti - .70, 3)], up=-150, dn=-85) + FLK(f".{p}-eb", d, .6, 1.0, .12, 3) + FLK(f".{p}-gl2", d, .6, 1.0, .14, 5) + tj + j2 + wj
    js += FT(f".{p}-wd", {"opacity": 0}, {"opacity": 1, "duration": .1, "ease": "none", "immediateRender": False}, ti) + IMPACTO(p, ti, svg_origin="612 1590") + CHIPS(p, ti) + SHAKE(p, ti, 10, 6, .05)
    js += FT(f".{p}-ebw", {"opacity": 0, "scale": .45, "svgOrigin": "210 700"}, {"opacity": 1, "scale": .8, "duration": .5, "ease": "power2.out", "immediateRender": False}, round(te + .2, 3))
    js += TO(f".{p}-ebw", {"scale": 1.9, "duration": d - tm - .3, "ease": "power1.in"}, round(tm, 3)) + SHAKE(p, te + .1, 8, 6, .05)
    js += FT(f"#{p}h-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -9, "duration": .5, "ease": "sine.inOut", "immediateRender": False}, round(te, 3))
    return wrap(p, s, js, th + h2, tc + c2)

# ---------------------------------------------------------------- 41 · soltó el hacha y corrió sin mirar atrás
def s41():
    p = "s41"; d = DUR[p]
    s = BG_AMB(p, 41, (200, 640, 80)) + rancho(p, 870, 1262, .5, True, seed=7) + glowc(p, 870, 1210, 240, "#ffcf7a", .32, 2, "gl")
    s += MV(f"{p}e", espectro(f"{p}e", p, 0, 0, 1.0, eyes=True, axe=180, tint="sil", shadow=False))
    s += f'<g class="{p}-hx">' + hacha(360, 1830, 1.15, -74) + '</g>'
    s += MV(f"{p}h", JOVEN(f"{p}h", p, 0, 0, 1.0, face="back", state="scared", tint="amber", axe=None))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 10) + LLJS(p, d) + FIRE(p, 10, d, 50) + FLK(f".{p}-gl", d, .6, 1.0, .14, 5) + FLK(f".{p}e-eb", d, .6, 1.0, .12, 4)
    js += PLACE(f"{p}e", 160, 1330, .6) + FT(f"#{p}e-mv", {"opacity": 0}, {"opacity": 1, "duration": .9, "ease": "power1.in", "immediateRender": False}, round(T(p, 12, 14, -.4), 3))
    js += FT(f".{p}-hx", {"y": -260, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .3, "ease": "power2.in", "immediateRender": False}, .12)
    js += MOVE(f"{p}h", 360, 820, .3, d - .1, 1810, 1520, 1.3, .8, "power1.in", False) + LEGS(f"{p}h", d, .3, 28, .3, bob=8) + PLACE(f"{p}h", 360, 1810, 1.3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · al amanecer hallaron el hacha clavada en el tronco (los campesinos llegan)
def s42():
    p = "s42"; d = DUR[p]
    s = BG_MONTE(p, 42, "dawn", 1300, None, 1.0, 0, sun_xy=(860, 700, 96), edge=False) + scrim(p, 740, 1130, .5)
    s += tronco(520, -80, 1560, 420, "#1a2028", "#c8b498", 42, False) + '<path d="M700 930 L760 1020 L690 1100Z" fill="#10141a" opacity=".7"/>'
    s += f'<g id="{p}-ax">' + hacha(1090, 1010, 2.0, -92) + '</g>' + glowc(p, 860, 700, 360, "#ffe0aa", .3, 1, "gl")
    s += MV(f"{p}a", PAISANO(f"{p}a", p, 0, 0, 1.0, face="back", state="calm", tint="dawn")) + MV(f"{p}b", PAISANA(f"{p}b", p, 0, 0, 1.0, face="back", state="calm", tint="dawn")) + MV(f"{p}c", VIEJOS(f"{p}c", p, 0, 0, 1.0, face="back", who="abuelo", tint="dawn"))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + MONTEJS(p, d) + FLK(f".{p}-gl", d, .6, 1.0, .16, 4)
    js += MOVE(f"{p}a", -120, 190, 0, d - .2, 1800, 1800, 1.15, 1.15, "power1.out") + MOVE(f"{p}b", -330, 60, .3, d - .2, 1800, 1800, 1.1, 1.1, "power1.out") + MOVE(f"{p}c", -540, -60, .6, d - .2, 1800, 1800, 1.12, 1.12, "power1.out")
    js += LEGS(f"{p}a", d, .6, 16, 0, bob=5) + LEGS(f"{p}b", d, .6, 16, .3, bob=5) + LEGS(f"{p}c", d, .6, 14, .6, bob=4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · y a su lado, un ataúd recién cortado
def s43():
    p = "s43"; d = DUR[p]
    s = BG_MONTE(p, 43, "dawn", 1300, None, 1.0, 0, sun_xy=(250, 700, 96), edge=False) + scrim(p, 740, 1130, .5)
    s += tronco(520, -80, 1560, 420, "#1a2028", "#c8b498", 42, False) + '<path d="M700 930 L760 1020 L690 1100Z" fill="#10141a" opacity=".7"/>'
    s += f'<g id="{p}-ax">' + hacha(1090, 1010, 2.0, -92) + '</g>'
    s += f'<g class="{p}-ca">' + ataud(f"{p}k", 800, 1470, 1.3, -4) + '</g>' + astillas(p, 800, 1500, 12, 7, cls="ast", spread=200)
    js = CAM(p, 1.0, 1.1, 0, -30, 0, 10) + MONTEJS(p, d) + FT(f".{p}-ca", {"opacity": 0, "scale": .85, "svgOrigin": "800 1470"}, {"opacity": 1, "scale": 1, "duration": .45, "ease": "back.out(1.4)", "immediateRender": False}, T(p, 13, 13, -.15)) + CHIPS(p, T(p, 13, 13, -.1))
    js += FT(f"#{p}-ax", {"rotation": 0, "svgOrigin": "1090 1010"}, {"rotation": 2.2, "duration": .12, "yoyo": True, "repeat": 3, "ease": "sine.inOut", "immediateRender": False}, .15)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 44 · de su medida (la silueta cabe en el ataúd)
def s44():
    p = "s44"; d = DUR[p]
    s = BG_MONTE(p, 44, "dawn", 1300, None, 1.0, 0, sun_xy=(860, 720, 96), edge=False) + scrim(p, 740, 1130, .55)
    s += tronco(540, -80, 1600, 520, "#1a2028", "#c8b498", 8, False) + glowc(p, 540, 1130, 420, "#ffe9b0", .24, 4, "gl")
    s += f'<g class="{p}-ca">' + ataud(f"{p}k", 540, 1330, 1.9) + silueta_hombre(540, 1352, 1.54, cls=f"{p}-sh") + '</g>'
    html, css, jn = NOMBRE(p, "DE SU MEDIDA", 292, 120, "#ffcf6e", T(p, 13, 17, -.1), d - .2)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + MONTEJS(p, d) + jn + FT(f".{p}-ca", {"opacity": 0, "scale": .9, "svgOrigin": "540 1330"}, {"opacity": 1, "scale": 1, "duration": .3, "ease": "power2.out", "immediateRender": False}, 0)
    js += FT(f".{p}-sh", {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "power1.out", "immediateRender": False}, round(T(p, 13, 17, -.05), 3)) + PULSE(f".{p}-sh", d, .6, .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 45 · desde entonces, en esa finca…
def s45():
    p = "s45"; d = DUR[p]
    s = BG_LLANO(p, 45, 1240, None, "alba", palms=((100, .9), (990, 1.0), (340, .5)), stars_n=0, gnd=("#7a8a52", "#2e3a22"), col="#4a5a68", rim="#c8b898", wisp="#ffe9c8", fogy=(1200, 1330), fogc="#f0dcc0")
    s += sun(p, 760, 760, 96) + glowc(p, 760, 760, 420, "#ffe0aa", .3, 1, "gl") + rancho(p, 540, 1264, 1.0, False, seed=8) + scrim(p, 740, 1130, .55)
    s += MV(f"{p}a", VIEJOS(f"{p}a", p, 0, 0, 1.0, face="front", state="calm", tint="dawn", who="abuela")) + MV(f"{p}b", VIEJOS(f"{p}b", p, 0, 0, 1.0, face="front", state="calm", tint="dawn", who="abuelo", flip=-1))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + LLJS(p, d) + FLK(f".{p}-gl", d, .7, 1.0, .18, 3) + PLACE(f"{p}a", 360, 1800, 1.3) + PLACE(f"{p}b", 720, 1800, 1.35) + BLINK(f"{p}a", [.8, 2.0]) + BLINK(f"{p}b", [1.2, 2.4]) + PBREATH(f"{p}a", d, 3, 1.3) + PBREATH(f"{p}b", d, 3, 1.5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 46 · nadie corta nada en Semana Santa (el hacha colgada y la cruz de palma)
def s46():
    p = "s46"; d = DUR[p]
    s = defs(p, "interior") + '<rect width="1920" height="1920" x="-420" fill="#1c110b"/>' + glowc(p, 540, 950, 600, "#ffb347", .3, 1, "gl")
    s += f'<g class="{p}-wl">' + herramientas_pared(540, 950, 1.3) + '</g>'
    html, css, jn = NOMBRE(p, "NADIE CORTA NADA", 292, 100, "#ffcf6e", .2, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + FLK(f".{p}-gl", d, .6, 1.0, .14, 3) + jn + FT(f".{p}-wl", {"y": 0}, {"y": -8, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 47 · ¿si el monte te contestara? (ojos de brasa que se acercan)
def s47():
    p = "s47"; d = DUR[p]
    s = BG_MONTE(p, 47, "monte", 1300, None, 1.0, 50) + glowc(p, 540, 760, 360, "#ff6a14", .2, 5, "gl") + ojos_brasa(p, 540, 760, 1.0, gap=40, cls="eb", k=7, op=.95)
    ws, wj = WAVES(p, 540, 760, .6, 5, 1, "wv", "#dfe9ff", 6, .5, 2.2, 8, .5, 360, 60); ws2, wj2 = WAVES(p, 540, 760, .6, 5, -1, "wv2", "#dfe9ff", 6, .5, 2.2, 8, .5, 360, 60)
    html, css = TITLE2(p, "¿SI EL MONTE", "TE CONTESTA?", 292, 104, "#f6f1de", "#ff9a3a")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 20) + MONTEJS(p, d) + wj + wj2 + FLK(f".{p}-eb", d, .6, 1.0, .12, 3) + FLK(f".{p}-gl", d, .6, 1.0, .15, 5) + TIN(f"#{p}-t", .2, d - .5)
    js += FT(f".{p}-ebw", {"opacity": 0, "scale": .35, "svgOrigin": "540 760"}, {"opacity": 1, "scale": 1.0, "duration": d - .3, "ease": "power1.in", "immediateRender": False}, .1)
    return wrap(p, s + ws + ws2, js, html, css)

# ---------------------------------------------------------------- 48 · tarjeta final (insignia, el tronco con el hacha clavada, ojos de brasa; la pantalla se funde a negro)
def s48():
    p = "s48"; d = DUR[p]
    s = BG_MONTE(p, 48, "monte", 1300, None, 1.0, 40, edge=False) + glowc(p, 540, 1560, 520, "#9fb4d8", .16, 3, "gl")
    s += tronco(540, 1330, 1930, 340, "#0d1a2a", "#6a96c8", 48, False) + f'<g id="{p}-ax">' + hacha(1000, 1580, 1.5, -92) + '</g>'
    s += ojos_brasa(p, 190, 1500, .6, gap=34, cls="eb", k=7, op=.85)
    s += BADGE(p, 540, 654, .36)
    html = (f'<div id="{p}-top"><span>¿SI EL MONTE TE CONTESTARA?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 52, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + MONTEJS(p, d) + FLK(f".{p}-eb", d, .6, 1.0, .12, 3) + FLK(f".{p}-gl", d, .6, 1.0, .15, 5)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
    js += FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9)
    js += FT(f".{p}-ebw", {"opacity": 0}, {"opacity": 1, "duration": 1.2, "ease": "power1.in", "immediateRender": False}, 2.6)
    js += FT(f"#{p}-ax", {"rotation": 0, "svgOrigin": "1000 1580"}, {"rotation": 1.6, "duration": .14, "yoyo": True, "repeat": 3, "ease": "sine.inOut", "immediateRender": False}, .12)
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



