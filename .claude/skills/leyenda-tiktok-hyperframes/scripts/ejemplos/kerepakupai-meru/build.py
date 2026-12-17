#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'Kerepakupai Merú / Salto Ángel' (9:16, episodio 17, quinto de Venezuela, registro NO terror: ~95 s, con minihistoria; se renderiza en FHD 1080x1920 con tools/render.sh).  Uso: python3 tools/build.py [--audio] [--force]"""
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
END = round(starts[-1] + D[-1] + 4.8, 2)     # cola de 4,8 s (ep. 17: la voz dura 90,45 s; la tarjeta final queda ≈ 95,25 s)
def at(l, f=0.0): return starts[l] + D[l] * f


# ------------------------------------------------------------ escenas: (id, línea, fracción)
def W(l, k): return round(WORDS[l][k][1] / D[l], 4)          # fracción de la línea l donde arranca la palabra k
def F(l, k, off=0.0): return round((WORDS[l][k][1] + off) / D[l], 4)   # ... con un desfase en segundos
def AFT(l, off): return round(1 + off / D[l], 4)                 # fracción de la línea l que cae 'off' s después de que termina
def wk(l, w): return next(k for k, x in enumerate(LINES[l].split()) if x.lower().strip('.,…¿?:;').startswith(w))   # índice de la palabra que empieza por w (primera coincidencia)
SCENE_DEF = [("s01",0,0),("s02",0,W(0,6)),                                   # gancho: la cascada más alta del mundo · ya tenía nombre… y no era Ángel
             ("s03",1,0),("s04",1,W(1,8)),("s05",1,W(1,12)),("s06",1,W(1,14)),   # los pemón, Gran Sabana · en Venezuela · Kerepakupai Merú · el salto del lugar más profundo
             ("s07",2,0),("s08",2,W(2,9)),("s09",2,W(2,19)),               # montañas de cima plana, los tepuyes · casa de los dioses y los espíritus · por eso los tratan con respeto
             ("s10",3,0),("s11",3,W(3,4)),                                  # Auyán-tepui · un hilo de agua de casi mil metros
             ("s12",4,0),("s13",4,W(4,7)),                                  # el viento · lo deshace en neblina antes de tocar el suelo
             ("s14",5,0),("s15",5,W(5,9)),                                  # varias historias · no todas coinciden
             ("s16",6,0),("s17",6,W(6,5)),("s18",6,W(6,10)),               # un espíritu · huyó de su gente · trepó hasta la cima
             ("s19",7,0),("s20",7,W(7,6)),("s21",7,W(7,11)),("s22",7,W(7,13)),   # 1933 · piloto Jimmy Angel · la sobrevoló · el mundo la llama Salto Ángel
             ("s23",8,0),("s24",8,W(8,5)),                                  # hoy los dos nombres conviven · los pemón ya la nombraban desde antes
             ("s25",9,0),                                                   # a sus pies, nunca necesitó ser descubierta
             ("s26",10,0),("s27",10,W(10,3)),("s28",10,W(10,6)),("s29",10,W(10,11)),("s30",10,W(10,17)),   # MINIHISTORIA · Canaima, una niña · le preguntó a su abuelo · por qué el agua del salto · se deshacía
             ("s31",11,0),("s32",11,W(11,5)),                               # «Mira bien, hija.» · «Ahí no cae.»
             ("s33",12,0),("s34",12,W(12,4)),                               # creció viendo la neblina · subir pegada a la roca
             ("s35",13,0),("s36",13,W(13,4)),                               # años después, un visitante · «¿Cómo se llama ese salto tan alto?»
             ("s37",14,0),("s38",14,W(14,4)),("s39",14,W(14,11)),("s40",14,W(14,13)),   # «Kerepakupai Merú.» · como le enseñó su abuelo · «No cae.» · «Sube.»
             ("s41",15,0),                                                  # ¿cómo se llamaba tu tierra?
             ("s42",16,0)]                                                  # cierre: Sígueme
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
# =========================================================== ESCENAS 1–11 · el gancho, los pemón, Kerepakupai Merú, los tepuyes, el Auyán-tepui
# ---------------------------------------------------------------- 1 · la cascada más alta del mundo (amanecer sobre el tepuy)
def s01():
    p = "s01"; d = DUR[p]
    s = TEP(p, "tepui_alba", 1, TP_STD, FX_STD, sun_xy=(190, 760, 78), churu=((230, 1650, .7, False),), palms=((985, 1560, 1.0), (50, 1580, .8)))
    s += birds(p, 5, 3, 360, .9, "#5a4a5a")
    js = CAMAT(p, 650, 880, 1.0, 1.22, 650, 760) + TEPJS(p, d) + BIRDJS(p, d, 5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 2 · ya tenía nombre… y no era Ángel (el salto de cerca; dos títulos seguidos)
def s02():
    p = "s02"; d = DUR[p]
    s = TEP(p, "tepui_alba", 1, TP_STD, FX_STD, sun_xy=(190, 760, 78), palms=((985, 1560, 1.0), (50, 1580, .8))) + scrim(p, 740, 1130, .5, "#2a2440")
    s += TWINK(p, [(640, 700, 1.0), (690, 900, .8), (610, 1100, 1.1)])
    ta = T(p, 0, 9, -.1)
    html = (f'<div id="{p}-t"><span>YA TENÍA NOMBRE</span></div><div id="{p}-lab"><span>Y NO ERA ÁNGEL</span></div>')
    css = TITLE_CSS(f"#{p}-t", 292, 112, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }}' + TITLE_CSS(f"#{p}-lab", 292, 112, "#ffd27a") + f' #{p}-lab {{ line-height:1.18; }}'
    js = CAMAT(p, 650, 800, 1.55, 1.8, 650, 920) + TEPJS(p, d) + TWJS(p, d) + TIN(f"#{p}-t", .1, round(ta - .3, 3)) + TIN(f"#{p}-lab", ta, round(d - .5, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · los pemón, el pueblo de la Gran Sabana
def s03():
    p = "s03"; d = DUR[p]
    s = TEP(p, "tepui_dia", 3, (760, 1420, 520, 760), 70, fw=22, far=True, churu=((250, 1640, 1.0, False), (900, 1560, .6, False)), palms=((985, 1500, .9), (70, 1520, .8)), sun_xy=(180, 640, 70)) + scrim(p, 740, 1130, .5, "#2a2440")
    s += smoke(p, 250, 1290, 4, "smk", "#e6e6e6", 9, .5)
    s += PM(f"{p}a", p, 560, 1800, 1.25, "front", "calm") + PW(f"{p}b", p, 700, 1810, 1.2, "front", "calm") + PN(f"{p}c", p, 820, 1830, 1.5, True)
    html, css, jn = NOMBRE(p, "LOS PEMÓN", 292, 150, "#ffe08a", T(p, 1, 0, .1), d - .55)
    js = CAM(p, 1.0, 1.12, 0, -10, 0, -20) + TEPJS(p, d) + FT(f".{p}-smk", {"y": 0, "opacity": 0, "scale": .6}, {"y": -150, "opacity": .55, "scale": 1.3, "duration": 2.2, "ease": "sine.out", "stagger": .5, "repeat": 2, "immediateRender": False}, 0)
    js += PERS(f"{p}a", d, 1.0, 3.0, (1.1, 2.9)) + PERS(f"{p}b", d, 1.2, 2.8, (.8, 2.6)) + PERS(f"{p}c", d, 1.4, 2.6, (1.5,)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · en Venezuela (mapa con alfiler en Canaima)
def s04():
    p = "s04"; d = DUR[p]
    s = defs(p, "night") + sky(p, "night") + stars(p, 4, 60, 900) + glowc(p, 540, 1340, 640, "#2a8f8a", .28, 0, "mg")
    m, (px, py) = mapa_ve(p, 540, 1340, 64)
    s += m + RINGS_SVG(p, px, py, 3, "#ffcf6e", "pr", 4)
    html, css, jn = NOMBRE(p, "VENEZUELA", 292, 150, "#ffe08a", T(p, 1, 9, -.05), d - .55)
    js = CAMAT(p, px, py, 1.0, 1.3, px, py) + PULSE(f".{p}-mg", d, .5, 1.0) + RINGS_JS(p, px, py, .2, 3, .45, 1.6, 5, .8, "pr") + jn
    js += FT(f".{p}-pin", {"scale": .2, "opacity": 0, "svgOrigin": f"{px:.0f} {py:.0f}"}, {"scale": 1, "opacity": 1, "duration": .5, "ease": "back.out(2)", "immediateRender": False}, .15)
    js += FT(f".{p}-mp", {"opacity": 0, "scale": .94, "svgOrigin": "540 1340"}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "power2.out"}, .0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · Kerepakupai Merú
def s05():
    p = "s05"; d = DUR[p]
    s = TEP(p, "tepui_alba", 5, TP_STD, FX_STD, sun_xy=(930, 790, 70), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .55, "#2a2440")
    s += TWINK(p, [(600, 1000, 1.1), (700, 1150, .9), (610, 1240, 1.0), (680, 800, .8)]) + glowc(p, 650, 1230, 260, "#ffe8a0", .45, 1, "sg")
    html, css = TITLE2(p, "KEREPAKUPAI", "MERÚ", 292, 128, "#ffe08a", "#f6f1de")
    js = CAMAT(p, 650, 1250, 1.5, 1.7, 650, 1000) + TEPJS(p, d) + TWJS(p, d) + PULSE(f".{p}-sg", d, .5, 1.0) + TIN(f"#{p}-t", T(p, 1, 12, -.15), d - .55)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · el salto del lugar más profundo (visto hacia el abismo)
def s06():
    p = "s06"; d = DUR[p]
    s = ABISMO(p, "tepui_dia") + scrim(p, 740, 1130, .5, "#10243a")
    html = f'<div id="{p}-t"><span>EL SALTO DEL</span><span class="b">LUGAR MÁS PROFUNDO</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 100, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#ffe08a; }}'
    js = CAM(p, 1.0, 1.3, 0, 0, 0, -120) + ABISMOJS(p, d) + TIN(f"#{p}-t", T(p, 1, 14, -.1), d - .35)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · montañas de cima plana, los tepuyes
def s07():
    p = "s07"; d = DUR[p]
    c = TPC["tepui_alba"]
    s = defs(p, "tepui_alba") + sky(p, "tepui_alba") + sun(p, 900, 700, 70) + rays(p, 900, 700, 7, "#fff3c9", .14, 80, 1800) + wisps(p, 7, [260, 420, 600], c["fog"], .16)
    s += tepui(p, 120, 1380, 400, 600, (c["haze"], c["haze"]), c["haze"], "tpd", 11, strata=False, lit=False, talus=(c["haze"], c["haze"]), green="#7a9a8a", green2="#8aaa9a")
    s += tepui(p, 960, 1380, 380, 520, (c["haze"], c["haze"]), c["haze"], "tpd2", 12, strata=False, lit=False, talus=(c["haze"], c["haze"]), green="#7a9a8a", green2="#8aaa9a")
    s += f'<defs><linearGradient id="{p}-gnd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["gnd"][0]}"/><stop offset="1" stop-color="{c["gnd"][1]}"/></linearGradient></defs><rect y="1300" width="1080" height="640" fill="url(#{p}-gnd)"/>'
    s += tepui(p, 330, 1560, 640, 900, c["rock"], c["rim"], "tp", 5, notch=None) + tepui(p, 780, 1520, 560, 760, c["rock"], c["rim"], "tp2", 8, notch=None)
    s += nubes_cima(p, 330, 660, 520, 4, 3, "nc", c["cap"], .6) + nubes_cima(p, 780, 760, 440, 4, 6, "nc", c["cap"], .55)
    s += hills(p, 1560, c["gnd"][0], 4, 44) + hills(p, 1680, c["gnd"][1], 6, 30) + palma_moriche(p, 990, 1640, 1.0, c["palm"][0], c["palm"][1], "mor", 560, 3) + palma_moriche(p, 60, 1660, .8, c["palm"][0], c["palm"][1], "mor", 560, 4) + pasto(p, 1935, 8, 22, c["palm"][0], c["palm"][1], 70, 170)
    s += scrim(p, 740, 1130, .5, "#2a2440")
    html, css, jn = NOMBRE(p, "LOS TEPUYES", 292, 140, "#ffe08a", T(p, 2, 5, -.1), d - .3)
    js = CAMAT(p, 540, 1000, 1.0, 1.14, 520, 900) + FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + PAR(p, "tpd", -14, 14, d) + PAR(p, "tpd2", 14, -14, d) + PAR(p, "nc", -40, 40, d) + SWAY(f".{p}-mor", 1.3, d, "0 0", 0) + SWAY(f".{p}-gr", 1.6, d, "540 1935") + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · la casa de los dioses y de los espíritus (la cima, luz dorada)
def s08():
    p = "s08"; d = DUR[p]
    c = TPC["tepui_alba"]
    s = defs(p, "tepui_alba") + sky(p, "tepui_alba") + glowc(p, 540, 700, 700, "#ffe8a0", .6, 0, "au") + rays(p, 540, 500, 11, "#fff3c9", .22, 110, 1900) + wisps(p, 9, [300, 520], c["fog"], .2)
    s += tepui(p, 540, 1700, 900, 1000, c["rock"], c["rim"], "tp", 5, notch=None)
    s += nubes_cima(p, 540, 706, 760, 6, 5, "nc", c["cap"], .75)
    for k, (x, y, sc_) in enumerate(((330, 520, .34), (560, 440, .42), (760, 540, .32))): s += espiritu(f"{p}e{k}", p, x, y, sc_, "#cfeeff", "#ffffff", "calm", .9)
    s += TWINK(p, [(200, 520, 1.1), (880, 480, .9), (460, 330, .8), (700, 340, 1.0), (140, 760, .7)])
    s += scrim(p, 740, 1130, .5, "#2a2440")
    js = CAMAT(p, 540, 700, 1.0, 1.18, 540, 620) + PULSE(f".{p}-au", d, .6, 1.0) + PAR(p, "nc", -50, 50, d) + TWJS(p, d) + FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0)
    for k in range(3):
        t0 = T(p, 2, 15, .1 + k * .25)
        js += FT(f"#{p}e{k}", {"opacity": 0, "y": 40}, {"opacity": 1, "y": -30, "duration": 1.0, "ease": "sine.out", "immediateRender": False}, t0) + FT(f"#{p}e{k}", {"y": -30}, {"y": -70, "duration": 1.6, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "immediateRender": False}, round(t0 + 1.0, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · por eso los tratan con mucho respeto
def s09():
    p = "s09"; d = DUR[p]
    s = TEP(p, "tepui_alba", 9, (540, 1560, 860, 1120), 120, fw=38, far=False, palms=((60, 1640, .8), (1000, 1620, .9)), sun_xy=(900, 760, 60)) + scrim(p, 740, 1130, .5, "#2a2440")
    s += PA(f"{p}a", p, 440, 1840, 1.5, "back", "calm", "dawn") + PW(f"{p}b", p, 650, 1860, 1.4, "back", "calm", "dawn") + PN(f"{p}c", p, 780, 1880, 1.6, False, "dawn", "calm", 1, "back")
    html, css, jn = NOMBRE(p, "CON RESPETO", 292, 140, "#ffe08a", T(p, 2, 24, -.5), d - .3)
    js = CAMAT(p, 540, 1150, 1.0, 1.16, 540, 900) + TEPJS(p, d) + PBREATH(f"{p}a", d, 3) + PBREATH(f"{p}b", d, 3) + PBREATH(f"{p}c", d, 2) + jn
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -28, "duration": .8, "ease": "power2.out", "immediateRender": False}, T(p, 2, 22, 0))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 10 · Auyán-tepui
def s10():
    p = "s10"; d = DUR[p]
    s = TEP(p, "tepui_dia", 10, TP_STD, FX_STD, sun_xy=(880, 620, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .5, "#1a2a44")
    html, css, jn = NOMBRE(p, "AUYÁN-TEPUI", 292, 130, "#ffe08a", T(p, 3, 3, -.35), d - .3)
    js = CAMAT(p, 540, 1000, 1.0, 1.1, 560, 760) + TEPJS(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · un hilo de agua de casi mil metros (regla de altura)
def s11():
    p = "s11"; d = DUR[p]
    s = TEP(p, "tepui_dia", 11, TP_STD, FX_STD, sun_xy=(880, 620, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .5, "#1a2a44")
    s += regla(p, 850, 486, 1290, "rg", "#ffe08a", 10) + f'<g id="{p}-km" opacity="0"><text x="876" y="700" font-family="Oswald,sans-serif" font-weight="700" font-size="42" fill="#ffe08a" paint-order="stroke" stroke="#000" stroke-width="6" stroke-opacity=".6">≈ 1 000 m</text></g>'
    html, css, jn = NOMBRE(p, "CASI MIL METROS", 292, 112, "#ffe08a", T(p, 3, 10, -.25), d - .3)
    js = CAMAT(p, 600, 900, 1.0, 1.08, 600, 860) + TEPJS(p, d) + FT(f".{p}-rg", {"scaleY": 0, "svgOrigin": "850 486"}, {"scaleY": 1, "duration": 1.7, "ease": "power2.inOut", "immediateRender": False}, .15)
    js += FT(f"#{p}-km", {"opacity": 0}, {"opacity": 1, "duration": .4}, round(T(p, 3, 10, 0) + .3, 3)) + jn
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 12–22 · el viento y la neblina, varias historias, el espíritu, 1933, Jimmy Angel, el mundo
# ---------------------------------------------------------------- 12 · el viento lo…
def s12():
    p = "s12"; d = DUR[p]
    s = TEP(p, "tepui_dia", 12, TP_STD, FX_STD, sun_xy=(880, 620, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .5, "#1a2a44")
    s += viento(p, 560, 1250, 9, 6, "wn", "#ffffff", .45)
    js = CAMAT(p, 650, 860, 1.5, 1.7, 650, 1000) + TEPJS(p, d) + FT(f".{p}-wn", {"x": -200, "opacity": 0}, {"x": 900, "opacity": .8, "duration": 1.5, "ease": "sine.inOut", "stagger": .16, "repeat": max(1, int(d / 1.6)), "immediateRender": False}, 0)
    js += FT(f".{p}-swg", {"skewX": 0, "svgOrigin": f"{TP_STD[0] + FX_STD} 486"}, {"skewX": -8, "duration": d * .9, "ease": "sine.inOut", "immediateRender": False}, .2)
    js += SWAY(f".{p}-mor", 3.5, d, "0 0", 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · …lo deshace en neblina antes de tocar el suelo
def s13():
    p = "s13"; d = DUR[p]
    s = TEP(p, "tepui_dia", 13, TP_STD, FX_STD, fade=(.35, .86), fw=36, sun_xy=(880, 620, 66), churu=((230, 1670, .8, True), (880, 1640, .6, False)), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .5, "#1a2a44")
    s += smoke(p, 230, 1380, 3, "smk", "#e6e6e6", 9, .5) + MISTRISE(p, d, 5, 500, 820, 1160, 600, (120, 200), 3.0, "mr2", 4, "#ffffff", .5)
    js = CAMAT(p, 620, 1130, 1.28, 1.42, 620, 1190) + TEPJS(p, d) + FT(f".{p}-sam", {"scale": 1}, {"scale": 1.55, "duration": d, "ease": "sine.inOut", "transformOrigin": "50% 50%"}, 0)
    js += FT(f".{p}-smk", {"y": 0, "opacity": 0, "scale": .6}, {"y": -150, "opacity": .55, "scale": 1.3, "duration": 2.2, "ease": "sine.out", "stagger": .5, "repeat": 2, "immediateRender": False}, 0) + MISTRISEJS(p, d, 520, 2.6, "mr2", 1.6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 14 · varias historias (el abuelo cuenta junto al fuego)
def s14():
    p = "s14"; d = DUR[p]
    s = TEP(p, "dusk", 14, (700, 1420, 640, 880), 80, fw=24, sun_xy=(200, 920, 64), churu=((880, 1640, .85, True), (150, 1580, .6, False)), palms=((990, 1500, .8),)) + scrim(p, 740, 1130, .45, "#2a1c30")
    s += fogata(f"{p}f", p, 520, 1760, .9) + glowc(p, 520, 1640, 360, "#ffb347", .5, 1, "fg2")
    s += PA(f"{p}a", p, 290, 1790, 1.4, "side", "calm", "dusk", 1) + PN(f"{p}b", p, 770, 1830, 1.7, True, "dusk", "calm", -1, "side") + PN(f"{p}c", p, 900, 1840, 1.5, False, "dusk", "calm", -1, "side")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + TEPJS(p, d) + FLAMES(f"{p}f", d) + FLK(f".{p}-fg", d, .5, .9, .13, 3) + FLK(f".{p}-fg2", d, .4, .7, .13, 5) + PERS(f"{p}b", d, 1.4, 2.6, (1.2,)) + PERS(f"{p}c", d, 1.2, 2.8, (2.0,))
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -55, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9)), "immediateRender": False}, .3) + TALK(f"{p}a", d, .2, .26)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · …y no todas coinciden (tres burbujas de relato que se separan)
def s15():
    p = "s15"; d = DUR[p]
    s = TEP(p, "dusk", 15, TP_STD, FX_STD, fade=(.45, .95), sun_xy=(880, 980, 60), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .45, "#2a1c30")
    def bub(k, cx, cy, icon):
        return (f'<g transform="translate({cx},{cy})"><g class="{p}-bb">' + f'<circle r="118" fill="#fff" opacity=".1"/><circle r="118" fill="url(#{p}-aura)" opacity=".9"/><circle r="112" fill="none" stroke="#fff4d8" stroke-width="5" opacity=".8"/>' + icon + '</g></g>')
    ic1 = f'<g transform="scale(.5) translate(0,60)"><path d="M-40 20 C-44 -40 -20 -70 0 -70 C20 -70 44 -40 40 20 C26 10 16 30 0 14 C-16 30 -26 10 -40 20Z" fill="#cfeeff"/><circle cx="0" cy="-92" r="24" fill="#cfeeff"/></g>'
    ic2 = '<path d="M-52 0 C-52 -46 52 -46 52 0 C52 46 -28 46 -28 6 C-28 -22 22 -22 22 2" stroke="#cfeeff" stroke-width="9" fill="none" stroke-linecap="round"/>'
    ic3 = '<path d="M-60 40 L-38 -30 L-16 -30 L-6 -48 L18 -48 L30 -30 L56 -30 L66 40Z" fill="#cfeeff"/><path d="M-6 -48 L4 -20 L10 -48Z" fill="#7a4a34"/>'
    s += bub(0, 250, 600, ic1) + bub(1, 560, 470, ic2) + bub(2, 850, 640, ic3)
    js = CAMAT(p, 540, 800, 1.0, 1.1, 540, 760) + TEPJS(p, d)
    js += FT(f".{p}-bb", {"opacity": 0, "scale": .6}, {"opacity": 1, "scale": 1, "duration": .5, "ease": "back.out(1.6)", "stagger": .18, "immediateRender": False}, .05)
    js += FT(f".{p}-bb", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.4)), "stagger": .2, "immediateRender": False}, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · un espíritu (noche azul)
def s16():
    p = "s16"; d = DUR[p]
    s = TEP(p, "tepui_noche", 16, TP_STD, FX_STD, fade=(.45, .95), palms=((60, 1580, .9), (990, 1560, 1.0))) + glowc(p, 330, 1500, 380, "#9fd8ff", .5, 1, "eg")
    s += MV(f"{p}w", espiritu(f"{p}e", p, 0, 0, 1.0, "#bfeeff", "#ffffff", "calm", .95))
    js = CAMAT(p, 400, 1250, 1.0, 1.22, 380, 1160) + TEPJS(p, d) + MOVE(f"{p}w", 330, 330, 0, .01, 1620, 1620, 1.5, 1.5) + FT(f"#{p}e", {"opacity": 0}, {"opacity": 1, "duration": .7, "ease": "sine.inOut", "immediateRender": False}, .25)
    js += FT(f"#{p}e", {"y": 0}, {"y": -18, "duration": 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.3))}, 0) + PULSE(f"#{p}e-halo", d, .6, 1.0) + PULSE(f".{p}-eg", d, .5, 1.0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · que huyó de su gente
def s17():
    p = "s17"; d = DUR[p]
    s = TEP(p, "tepui_noche", 17, TP_STD, FX_STD, fade=(.45, .95), palms=((990, 1560, 1.0),), churu=((150, 1660, .7, True),)) + fogata(f"{p}f", p, 200, 1790, .7) + glowc(p, 200, 1700, 300, "#ff9a30", .4, 2, "fg2")
    for k, (x, y, sc_, fl) in enumerate(((90, 1830, 1.1, 1), (300, 1840, 1.0, -1), (390, 1850, 1.1, -1))): s += person(f"{p}g{k}", p, x, y, sc_, "man" if k != 1 else "woman", "side", "calm", hat=False, flip=fl, tint="sil")
    s += glowc(p, 700, 1500, 380, "#9fd8ff", .45, 1, "eg") + MV(f"{p}w", espiritu(f"{p}e", p, 0, 0, 1.0, "#bfeeff", "#ffffff", "calm", .95))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + TEPJS(p, d) + FLAMES(f"{p}f", d) + FLK(f".{p}-fg", d, .5, .9, .13, 3) + FLK(f".{p}-fg2", d, .4, .7, .13, 5) + PULSE(f".{p}-eg", d, .5, 1.0)
    js += MOVE(f"{p}w", 520, 960, 0, d, 1640, 1560, 1.3, 1.0, "power1.in") + FT(f"#{p}e", {"y": 0}, {"y": -22, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0)
    for k in range(3): js += PBREATH(f"{p}g{k}", d, 3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · y trepó hasta la cima de la montaña
def s18():
    p = "s18"; d = DUR[p]
    s = TEP(p, "tepui_noche", 18, TP_STD, FX_STD, fade=(.45, .95), palms=((60, 1580, .9), (990, 1560, 1.0))) + glowc(p, 480, 700, 420, "#9fd8ff", .45, 1, "eg")
    s += MV(f"{p}w", espiritu(f"{p}e", p, 0, 0, 1.0, "#bfeeff", "#ffffff", "up", .97))
    s += TWINK(p, [(330, 480, 1.4), (620, 420, 1.1), (440, 360, 1.2), (700, 520, 1.0)], "tw", "#e8f6ff")
    js = CAMAT(p, 480, 1440, 1.5, 1.4, 480, 620, 540, 900) + TEPJS(p, d)
    js += MOVE(f"{p}w", 480, 480, 0, d - .9, 1500, 560, 1.15, .85, "sine.inOut") + FT(f"#{p}e-aL", {"rotation": -14, "svgOrigin": "0 0"}, {"rotation": 14, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .45))}, 0)
    js += FT(f"#{p}e-aR", {"rotation": 14, "svgOrigin": "0 0"}, {"rotation": -14, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .45))}, 0)
    js += FT(f".{p}-eg", {"scale": .5, "opacity": .3, "svgOrigin": "480 700"}, {"scale": 1.4, "opacity": .85, "duration": d - .3, "ease": "sine.in"}, 0)
    js += FT(f"#{p}e-halo", {"scale": 1, "svgOrigin": "0 -170"}, {"scale": 1.8, "duration": .9, "ease": "power2.out", "immediateRender": False}, round(d - 1.0, 3)) + TWJS(p, d, "tw", d * .5, .9, .25)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · en mil novecientos treinta y tres (tarjeta sepia)
def s19():
    p = "s19"; d = DUR[p]
    s = defs(p, "dusk") + (f'<defs><linearGradient id="{p}-sp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a281a"/><stop offset=".55" stop-color="#8a6a44"/><stop offset="1" stop-color="#d8b886"/></linearGradient></defs>'
                           f'<rect width="1080" height="1920" fill="url(#{p}-sp)"/>')
    s += f'<g class="{p}-gr1">' + "".join(f'<circle cx="{(k * 137) % 1080}" cy="{(k * 251) % 1920}" r="{1 + k % 3}" fill="#fff" opacity=".12"/>' for k in range(90)) + '</g>'
    s += f'<rect x="40" y="40" width="1000" height="1840" fill="none" stroke="#f2e2bc" stroke-opacity=".5" stroke-width="8"/><rect x="62" y="62" width="956" height="1796" fill="none" stroke="#f2e2bc" stroke-opacity=".3" stroke-width="3"/>'
    s += sun(p, 820, 1300, 70) + mountains(p, 1560, [("#3a2a1c", 240, "#8a6a44"), ("#2a1c12", 170, "#6a4a2a")]) + f'<rect y="1560" width="1080" height="400" fill="#1c120a"/>'
    s += MV(f"{p}w", avioneta(f"{p}a", p, 0, 0, 1.0, 1, "amber"))
    html = f'<div id="{p}-t"><span>1933</span></div>'; css = TITLE_CSS(f"#{p}-t", 292, 300, "#f2e2bc") + f' #{p}-t {{ line-height:1.18; }}'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + MOVE(f"{p}w", -260, 1300, .0, d, 1180, 1100, .6, .6) + PROP(f"{p}a", d) + FT(f".{p}-gr1", {"x": 0, "y": 0}, {"x": -40, "y": -30, "duration": d, "ease": "steps(8)"}, 0) + TIN(f"#{p}-t", .15, d - .4)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · un piloto estadounidense, Jimmy Angel
def s20():
    p = "s20"; d = DUR[p]
    s = TEP(p, "tepui_alba", 20, TP_STD, FX_STD, sun_xy=(200, 760, 70), palms=((985, 1560, 1.0),)) + scrim(p, 740, 1130, .5, "#2a2440")
    s += MV(f"{p}w", avioneta(f"{p}a", p, 0, 0, 1.0, 1))
    s += PILOTO(f"{p}p", p, 540, 2060, 2.45, "front", "calm")
    html, css, jn = NOMBRE(p, "JIMMY ANGEL", 292, 140, "#ffe08a", T(p, 7, 8, -.1), d - .3)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + TEPJS(p, d) + MOVE(f"{p}w", -240, 1300, .1, d, 700, 640, 1.0, 1.0) + PROP(f"{p}a", d) + PERS(f"{p}p", d, 1.0, 3.0, (1.4,)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · la sobrevoló
def s21():
    p = "s21"; d = DUR[p]
    s = TEP(p, "tepui_alba", 21, TP_STD, FX_STD, sun_xy=(200, 760, 70), palms=((60, 1580, .9), (985, 1560, 1.0)))
    s += MV(f"{p}w", avioneta(f"{p}a", p, 0, 0, 1.0, 1))
    js = CAMAT(p, 560, 560, 1.3, 1.45, 700, 520) + TEPJS(p, d) + MOVE(f"{p}w", 120, 1000, 0, d, 470, 420, .8, .8) + PROP(f"{p}a", d) + FT(f"#{p}a", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -4, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · y el mundo la llama Salto Ángel (mapa, nombres, sello)
def s22():
    p = "s22"; d = DUR[p]
    s = defs(p, "night") + sky(p, "night") + stars(p, 22, 70, 900) + glowc(p, 540, 1330, 640, "#2a8f8a", .3, 0, "mg")
    m, (px, py) = mapa_ve(p, 540, 1370, 60)
    s += m + RINGS_SVG(p, px, py, 3, "#ffcf6e", "pr", 4)
    sv1, j1 = GLOBOTXT(p, "g1", "ANGEL FALLS", 300, 600, T(p, 7, 15, 0), None, 50, w=420, h=98)
    sv2, j2 = GLOBOTXT(p, "g2", "CHUTES ANGEL", 790, 665, T(p, 7, 17, 0), None, 50, w=460, h=98)
    sv3, j3 = GLOBOTXT(p, "g3", "SALTO ÁNGEL", 430, 740, T(p, 7, 19, .25), None, 50, w=430, h=98)
    s += sv1 + sv2 + sv3
    ts = T(p, 7, 22, -.12)
    html = f'<div id="{p}-lab"><span class="st">SALTO ÁNGEL</span></div>'
    css = TITLE_CSS(f"#{p}-lab", 292, 120, "#ffd27a") + f' #{p}-lab {{ line-height:1.18; }} #{p}-lab .st {{ display:inline-block; border:10px solid #e0453a; border-radius:16px; padding:0 36px; transform:rotate(-4deg); background:rgba(40,12,12,.35); }}'
    js = CAMAT(p, 540, 1100, 1.0, 1.1, 540, 1150) + PULSE(f".{p}-mg", d, .5, 1.0) + RINGS_JS(p, px, py, .3, 3, .5, 1.8, 5, .8, "pr") + j1 + j2 + j3
    js += FT(f".{p}-pin", {"scale": .2, "opacity": 0, "svgOrigin": f"{px:.0f} {py:.0f}"}, {"scale": 1, "opacity": 1, "duration": .5, "ease": "back.out(2)", "immediateRender": False}, .15)
    js += FT(f"#{p}-lab", {"opacity": 0, "scale": 2.2, "y": -20}, {"opacity": 1, "scale": 1, "y": 0, "duration": .32, "ease": "power4.in", "immediateRender": False}, round(ts, 3)) + SHAKE(p, round(ts + .32, 3), 10, 5, .04, f"#{p}-cam") + TO(f"#{p}-lab", {"opacity": 0, "duration": .2}, round(d - .25, 3))
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 23–34 · los dos nombres, los pemón, la minihistoria de Canaima (luz ámbar)
# ---------------------------------------------------------------- 23 · hoy los dos nombres conviven
def s23():
    p = "s23"; d = DUR[p]
    s = TEP(p, "tepui_alba", 23, TP_STD, FX_STD, sun_xy=(190, 760, 70), palms=((985, 1560, 1.0), (50, 1580, .8))) + scrim(p, 740, 1130, .55, "#2a2440")
    s += TWINK(p, [(640, 760, 1.0), (700, 960, .9), (610, 1120, 1.1)])
    html = f'<div id="{p}-t"><span>KEREPAKUPAI MERÚ</span></div><div id="{p}-lab"><span>SALTO ÁNGEL</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 100, "#ffe08a") + f' #{p}-t {{ line-height:1.18; }}' + TITLE_CSS(f"#{p}-lab", 420, 120, "#f6f1de") + f' #{p}-lab {{ line-height:1.18; }}'
    js = CAMAT(p, 650, 820, 1.35, 1.5, 650, 900) + TEPJS(p, d) + TWJS(p, d) + TIN(f"#{p}-t", .5, round(d - .5, 3)) + TIN(f"#{p}-lab", 1.05, round(d - .5, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 24 · pero los pemón ya la nombraban desde antes
def s24():
    p = "s24"; d = DUR[p]
    s = TEP(p, "tepui_alba", 24, TP_STD, FX_STD, sun_xy=(520, 880, 90), churu=((880, 1630, .8, True),), palms=((985, 1520, .9),)) + scrim(p, 740, 1130, .5, "#2a2440")
    s += smoke(p, 880, 1340, 3, "smk", "#e6e6e6", 9, .5)
    s += PA(f"{p}a", p, 170, 1800, 1.4, "side", "calm", "dawn", 1) + PW(f"{p}b", p, 340, 1810, 1.3, "side", "calm", "dawn", 1) + PN(f"{p}c", p, 470, 1830, 1.6, False, "dawn", "calm", 1, "side")
    html, css, jn = NOMBRE(p, "DESDE ANTES", 292, 150, "#ffe08a", T(p, 8, 10, -.2), d - .3)
    js = CAMAT(p, 560, 1100, 1.0, 1.14, 600, 1000) + TEPJS(p, d) + PERS(f"{p}a", d, 1.0, 3.0, (1.1,)) + PERS(f"{p}b", d, 1.2, 2.8, (.8,)) + PERS(f"{p}c", d, 1.4, 2.6, (1.5,)) + jn
    js += FT(f".{p}-smk", {"y": 0, "opacity": 0, "scale": .6}, {"y": -150, "opacity": .55, "scale": 1.3, "duration": 2.2, "ease": "sine.out", "stagger": .5, "repeat": 2, "immediateRender": False}, 0)
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -120, "duration": .7, "ease": "power2.out", "immediateRender": False}, T(p, 8, 7, 0))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 25 · para quien vive a sus pies, nunca necesitó ser descubierta
def s25():
    p = "s25"; d = DUR[p]
    s = TEP(p, "tepui_dia", 25, (540, 1480, 860, 1100), 110, fw=36, sun_xy=(940, 730, 66), churu=((250, 1660, 1.0, False), (870, 1620, .8, False), (560, 1600, .55, False)), palms=((60, 1560, .9), (1000, 1540, 1.0))) + scrim(p, 740, 1130, .5, "#1a2a44")
    s += smoke(p, 250, 1310, 4, "smk", "#e6e6e6", 9, .5) + smoke(p, 870, 1300, 3, "smk", "#e6e6e6", 9, .5)
    s += PW(f"{p}b", p, 520, 1830, 1.3, "front", "calm") + PM(f"{p}a", p, 700, 1840, 1.25, "front", "calm") + PN(f"{p}c", p, 410, 1850, 1.5, True)
    html = f'<div id="{p}-t"><span>NUNCA NECESITÓ</span><span class="b">SER DESCUBIERTA</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 96, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#ffe08a; }}'
    js = CAMAT(p, 540, 1650, 1.2, 1.2, 640, 820, 540, 960, 0, None, "sine.inOut") + TEPJS(p, d) + TIN(f"#{p}-t", T(p, 9, 6, -.1), d - .35)
    js += FT(f".{p}-smk", {"y": 0, "opacity": 0, "scale": .6}, {"y": -150, "opacity": .55, "scale": 1.3, "duration": 2.2, "ease": "sine.out", "stagger": .5, "repeat": 3, "immediateRender": False}, 0)
    js += PERS(f"{p}a", d, 1.0, 3.0, (1.1, 2.9)) + PERS(f"{p}b", d, 1.2, 2.8, (.8, 2.6)) + PERS(f"{p}c", d, 1.4, 2.6, (1.5,))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 26 · tarjeta MINIHISTORIA (luz ámbar)
def s26():
    p = "s26"; d = DUR[p]
    s = TEP(p, "amber", 26, TP_STD, FX_STD, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + DARK(.18) + glowc(p, 540, 1300, 420, "#ffcf7a", .5, 1, "gl")
    s += RINGS_SVG(p, 540, 1380, 3, "#ffe0a0", "ring", 3) + BADGE(p, 540, 330, .3)
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + TEPJS(p, d) + RINGS_JS(p, 540, 1380, .1, 3, .3, 1.0, 5, .5, "ring", 1.8)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · en Canaima
def s27():
    p = "s27"; d = DUR[p]
    c = TPC["amber"]
    s = TEP(p, "amber", 27, TP_STD, FX_STD, sun_xy=(880, 640, 66), gnd_extra=river(p, 1590, "#2a1208", "#8a4a22", 540, 260, "#ffe0a0", "#ffd0a0"), churu=((200, 1610, .7, True),), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .4, "#2a1408")
    html, css, jn = NOMBRE(p, "CANAIMA", 292, 160, "#ffe08a", T(p, 10, 3, -.2), d - .3)
    js = CAM(p, 1.0, 1.14, 0, -10, 0, -20) + TEPJS(p, d) + SHIM(p) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · una niña le preguntó a su abuelo
def s28():
    p = "s28"; d = DUR[p]
    s = TEP(p, "amber", 28, (700, 1460, 640, 860), 80, fw=24, sun_xy=(200, 760, 60), churu=((240, 1600, .75, True),), palms=((990, 1520, .8),)) + scrim(p, 740, 1130, .4, "#2a1408")
    s += PA(f"{p}a", p, 760, 1800, 1.55, "side", "calm", "amber", -1) + PN(f"{p}c", p, 400, 1830, 2.1, False, "amber", "calm", 1, "side")
    s += "".join(f'<text class="{p}-q" x="{480 + k * 60}" y="1250" font-family="Oswald,sans-serif" font-weight="700" font-size="{80 - k * 12}" fill="#ffe08a" paint-order="stroke" stroke="#2a1408" stroke-width="8" opacity="0">?</text>' for k in range(3))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + TEPJS(p, d) + PERS(f"{p}a", d, 1.0, 3.0, (1.1,)) + PERS(f"{p}c", d, 1.4, 2.6, (1.5,)) + FLOATUP(f".{p}-q", .45, -110, 12, 1.6, .25, 10, (.7, 1.1))
    js += FT(f"#{p}c-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -125, "duration": .5, "ease": "power2.out", "immediateRender": False}, .25)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 29 · por qué el agua del salto…
def s29():
    p = "s29"; d = DUR[p]
    s = TEP(p, "amber", 29, TP_STD, FX_STD, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .4, "#2a1408")
    s += PN(f"{p}c", p, 330, 1850, 2.0, False, "amber", "calm", 1, "back") + PA(f"{p}a", p, 560, 1860, 1.5, "back", "calm", "amber")
    js = CAMAT(p, 620, 1180, 1.28, 1.42, 650, 1000) + TEPJS(p, d) + PBREATH(f"{p}c", d, 3) + PBREATH(f"{p}a", d, 3)
    js += FT(f"#{p}c-aR", {"rotation": -125, "svgOrigin": "0 0"}, {"rotation": -140, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.2)), "immediateRender": False}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 30 · …se deshacía antes de llegar al suelo
def s30():
    p = "s30"; d = DUR[p]
    s = TEP(p, "amber", 30, TP_STD, FX_STD, fade=(.3, .8), fw=38, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .4, "#2a1408")
    s += MISTRISE(p, d, 5, 500, 820, 1130, 600, (120, 200), 3.0, "mr2", 6, "#ffe8c8", .5)
    js = CAMAT(p, 640, 1100, 1.45, 1.6, 650, 1180) + TEPJS(p, d) + FT(f".{p}-sam", {"scale": 1}, {"scale": 1.7, "duration": d, "ease": "sine.inOut", "transformOrigin": "50% 50%"}, 0) + MISTRISEJS(p, d, 480, 2.6, "mr2", 1.6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · él sonrió: «Mira bien, hija.»
def s31():
    p = "s31"; d = DUR[p]
    s = TEP(p, "amber", 31, TP_STD, FX_STD, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + DARK(.35) + scrim(p, 740, 1130, .5, "#2a1408")
    s += PA(f"{p}a", p, 540, 2070, 2.7, "front", "laugh", "amber")
    html, css, jn = NOMBRE(p, "MIRA BIEN", 292, 150, "#ffe08a", T(p, 11, 2, -.1), d - .55)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + TEPJS(p, d, .7, True, 14, True, False) + PERS(f"{p}a", d, 1.0, 3.0, (1.4, 2.8)) + jn
    js += FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -160, "duration": .7, "ease": "power2.out", "immediateRender": False}, T(p, 11, 3, 0))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 32 · «Ahí no cae.»
def s32():
    p = "s32"; d = DUR[p]
    s = TEP(p, "amber", 32, TP_STD, FX_STD, fade=(.3, .8), fw=38, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .4, "#2a1408")
    s += MISTRISE(p, d, 5, 500, 820, 1170, 600, (120, 200), 2.6, "mr2", 7, "#ffe8c8", .55)
    html, css, jn = NOMBRE(p, "AHÍ NO CAE", 292, 160, "#ffe08a", .1, d - .45)
    js = CAMAT(p, 640, 1150, 1.5, 1.7, 650, 820) + TEPJS(p, d) + CASCUP(p, d) + MISTRISEJS(p, d, 560, 2.2, "mr2", 1.6) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 33 · ella creció viendo la neblina
def s33():
    p = "s33"; d = DUR[p]
    s = TEP(p, "amber", 33, TP_STD, FX_STD, fade=(.3, .8), fw=36, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .4, "#2a1408")
    s += MISTRISE(p, d, 4, 520, 800, 1180, 600, (120, 200), 3.0, "mr2", 8, "#ffe8c8", .5)
    s += PN(f"{p}c", p, 420, 1850, 1.9, False, "amber", "calm", 1, "back") + PMJ(f"{p}m", p, 420, 1860, 1.5, "back", "calm", "amber")
    js = CAMAT(p, 600, 1150, 1.2, 1.3, 640, 1000) + TEPJS(p, d) + MISTRISEJS(p, d, 480, 2.8, "mr2", 1.5) + PBREATH(f"{p}c", d, 3) + PBREATH(f"{p}m", d, 3)
    js += FT(f"#{p}c-pos", {"opacity": 1}, {"opacity": 0, "duration": .6, "ease": "power1.inOut", "immediateRender": False}, round(d * .35, 3)) + FT(f"#{p}m-pos", {"opacity": 0}, {"opacity": 1, "duration": .6, "ease": "power1.inOut", "immediateRender": False}, round(d * .35, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · subir pegada a la roca, hasta perderse en la cima
def s34():
    p = "s34"; d = DUR[p]
    s = TEP(p, "amber", 34, TP_STD, FX_STD, fade=(.3, .8), fw=34, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .4, "#2a1408")
    s += MISTRISE(p, d, 6, 560, 760, 1150, 600, (110, 190), 3.4, "mr2", 9, "#ffe8c8", .55)
    js = CAMAT(p, 650, 1300, 1.4, 1.4, 640, 560, 540, 960, 0, None, "sine.inOut") + TEPJS(p, d) + MISTRISEJS(p, d, 700, 3.2, "mr2", 1.5)
    js += FT(f".{p}-nc", {"opacity": .62}, {"opacity": 1, "duration": d * .8, "ease": "sine.in"}, 0)
    return wrap(p, s, js)
# =========================================================== ESCENAS 35–42 · años después, «No cae. Sube.», la pregunta y la tarjeta de marca
# ---------------------------------------------------------------- 35 · años después, un visitante
def s35():
    p = "s35"; d = DUR[p]
    s = TEP(p, "tepui_alba", 35, TP_STD, FX_STD, sun_xy=(190, 760, 70), churu=((880, 1640, .8, False),), palms=((60, 1580, .9), (985, 1560, 1.0))) + scrim(p, 740, 1130, .5, "#2a2440")
    s += PMJ(f"{p}m", p, 340, 1810, 1.5, "side", "calm", "dawn", 1) + MV(f"{p}v", VIS(f"{p}vi", p, 0, 0, 1.0, "side", "calm", "dawn", -1))
    html, css, jn = NOMBRE(p, "AÑOS DESPUÉS", 292, 140, "#ffe08a", .1, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + TEPJS(p, d) + PERS(f"{p}m", d, 1.0, 3.0, (1.2,)) + MOVE(f"{p}v", 1250, 760, 0, 1.7, 1820, 1820, 1.5, 1.5, "sine.out") + STEP(f"{p}vi", 0, 1.7, .6, 20, ("aL", "aR"), 5) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 36 · le preguntó: «¿Cómo se llama ese salto tan alto?»
def s36():
    p = "s36"; d = DUR[p]
    s = TEP(p, "tepui_alba", 36, TP_STD, FX_STD, sun_xy=(190, 760, 70), palms=((985, 1560, 1.0),)) + scrim(p, 740, 1130, .5, "#2a2440")
    s += PMJ(f"{p}m", p, 330, 1850, 1.85, "side", "calm", "dawn", 1) + VIS(f"{p}v", p, 770, 1860, 1.8, "side", "calm", "dawn", -1)
    sv, jg = GLOBOTXT(p, "gb", "¿CÓMO SE LLAMA?", 700, 1190, T(p, 13, 6, -.15), round(d - .4, 3), 50, w=500, h=98, tail=(0.3, 1))
    s += sv
    js = CAMAT(p, 540, 1300, 1.05, 1.25, 600, 1000) + TEPJS(p, d) + PERS(f"{p}m", d, 1.0, 3.0, (1.2,)) + PERS(f"{p}v", d, 1.2, 2.8, (.9,)) + jg
    js += FT(f"#{p}v-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .6, "ease": "power2.out", "immediateRender": False}, T(p, 13, 5, 0))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · ella respondió: «Kerepakupai Merú.»
def s37():
    p = "s37"; d = DUR[p]
    s = TEP(p, "tepui_alba", 37, TP_STD, FX_STD, sun_xy=(190, 760, 70), palms=((985, 1560, 1.0),)) + DARK(.22) + scrim(p, 740, 1130, .5, "#2a2440") + glowc(p, 650, 1000, 500, "#ffe8a0", .4, 1, "sg")
    s += PMJ(f"{p}m", p, 540, 2070, 2.6, "front", "calm", "dawn")
    html, css = TITLE2(p, "KEREPAKUPAI", "MERÚ", 292, 128, "#ffe08a", "#f6f1de")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -16) + TEPJS(p, d) + PULSE(f".{p}-sg", d, .5, 1.0) + PERS(f"{p}m", d, 1.0, 3.0, (1.3, 2.6)) + TALK(f"{p}m", d, T(p, 14, 2, -.05), .24) + TIN(f"#{p}-t", T(p, 14, 2, -.15), d - .45)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · y añadió, como le enseñó su abuelo (el abuelo, en recuerdo)
def s38():
    p = "s38"; d = DUR[p]
    s = TEP(p, "amber", 38, TP_STD, FX_STD, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .45, "#2a1408") + VEIL("#ff9a40", .12)
    s += PMJ(f"{p}m", p, 300, 1850, 1.8, "back", "calm", "amber")
    s += glowc(p, 700, 1450, 420, "#ffd8a0", .55, 1, "gh") + f'<g id="{p}-gh" opacity="0">' + PA(f"{p}a", p, 710, 1850, 1.8, "side", "calm", "amber", -1) + '</g>'
    js = CAMAT(p, 560, 1250, 1.15, 1.3, 620, 1100) + TEPJS(p, d) + PBREATH(f"{p}m", d, 3) + PBREATH(f"{p}a", d, 3) + PULSE(f".{p}-gh", d, .5, 1.0)
    js += FT(f"#{p}-gh", {"opacity": 0}, {"opacity": .62, "duration": 1.0, "ease": "sine.inOut", "immediateRender": False}, T(p, 14, 6, 0)) + FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .7, "ease": "power2.out", "immediateRender": False}, T(p, 14, 8, 0))
    js += FT(f"#{p}m-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -140, "duration": .7, "ease": "power2.out", "immediateRender": False}, T(p, 14, 4, 0))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · «No cae.»
def s39():
    p = "s39"; d = DUR[p]
    s = TEP(p, "tepui_alba", 39, TP_STD, FX_STD, sun_xy=(880, 640, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .55, "#2a2440")
    s += TWINK(p, [(640, 700, 1.0), (690, 930, .8), (620, 1100, 1.1)])
    html, css, jn = NOMBRE(p, "NO CAE.", 292, 200, "#f6f1de", .1, d - .55)
    js = CAMAT(p, 650, 900, 1.5, 1.65, 650, 980) + TEPJS(p, d) + TWJS(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 40 · «Sube.» (el agua sube)
def s40():
    p = "s40"; d = DUR[p]
    s = TEP(p, "tepui_alba", 40, TP_STD, FX_STD, fade=(.3, .85), fw=40, sun_xy=(950, 780, 66), palms=((60, 1580, .9), (990, 1560, 1.0))) + scrim(p, 740, 1130, .55, "#2a2440")
    s += MISTRISE(p, d, 6, 540, 780, 1150, 600, (110, 190), 2.0, "mr2", 11, "#ffffff", .6) + glowc(p, 650, 700, 420, "#ffe8a0", .5, 1, "sg")
    s += TWINK(p, [(600, 1100, 1.2), (700, 900, 1.0), (640, 700, .9), (580, 520, 1.1)])
    html, css, jn = NOMBRE(p, "SUBE.", 292, 250, "#ffe08a", .05, d - .5)
    js = CAMAT(p, 650, 1250, 1.4, 1.7, 650, 560, 540, 960, 0, None, "power2.in") + TEPJS(p, d) + CASCUP(p, d, .5) + MISTRISEJS(p, d, 620, 1.8, "mr2", 1.5) + PULSE(f".{p}-sg", d, .5, 1.0) + TWJS(p, d, "tw", .1, .7, .2) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 41 · ¿cómo se llamaba tu tierra antes de llamarse como hoy?
def s41():
    p = "s41"; d = DUR[p]
    s = TEP(p, "tepui_alba", 41, (700, 1440, 640, 760), 70, fw=24, sun_xy=(220, 900, 70), palms=((985, 1520, 1.0),)) + scrim(p, 740, 1130, .5, "#2a2440")
    s += (f'<g transform="translate(290,1830)"><rect x="-13" y="-330" width="26" height="330" fill="#5a3a22"/><rect x="-13" y="-330" width="9" height="330" fill="#fff" opacity=".1"/>'
          f'<g class="{p}-pl"><path d="M-190 -360 L130 -360 L200 -310 L130 -260 L-190 -260Z" fill="#9a7440" stroke="#3a2412" stroke-width="7" stroke-linejoin="round"/>'
          f'<path d="M-170 -350 L120 -350" stroke="#fff" stroke-opacity=".2" stroke-width="4"/><text x="-10" y="-290" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="84" fill="#fff3d0" paint-order="stroke" stroke="#3a2412" stroke-width="6">?</text></g></g>')
    html = f'<div id="{p}-t"><span>¿CÓMO SE LLAMABA</span><span class="b">TU TIERRA?</span></div>'
    css = TITLE_CSS(f"#{p}-t", 292, 100, "#f6f1de") + f' #{p}-t {{ line-height:1.18; }} #{p}-t .b {{ color:#ffe08a; }}'
    js = CAM(p, 1.0, 1.14, 0, -20, 0, -20) + TEPJS(p, d) + SWAY(f".{p}-pl", 2.2, 2.4, "-170 -300") + TIN(f"#{p}-t", .75, round(d - .5, 3)) + PULSE(f".{p}-pl", d, .85, 1.0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 42 · sígueme para la próxima leyenda (tarjeta de marca: el salto que sube)
def s42():
    p = "s42"; d = DUR[p]
    s = TEP(p, "tepui_noche", 42, (540, 1800, 700, 880), 70, fw=26, fade=(.3, .85), palms=((60, 1620, .8), (990, 1600, .9)), far=False, cap=True) + glowc(p, 540, 1560, 540, "#ffd27a", .3, 0, "cg")
    s += MISTRISE(p, d, 4, 420, 700, 1520, 500, (100, 160), 3.0, "mr2", 12, "#bcd2ff", .45)
    s += BADGE(p, 540, 654, .36)
    html = (f'<div id="{p}-top"><span>¿CÓMO SE LLAMABA TU TIERRA?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 52, "#ffcf6e") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + TEPJS(p, d, .6, True, 14, True, True) + CASCUP(p, d, .6) + MISTRISEJS(p, d, 460, 3.0, "mr2", 1.4) + FLK(f".{p}-cg", d, .6, 1.0, .14, 39)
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



