#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'El Relámpago del Catatumbo' (9:16, episodio 24, duodécimo y último de Venezuela, registro NO TERROR: ~99 s, con minihistoria; FHD 1080x1920 con tools/render.sh)."""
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
END = round(starts[-1] + D[-1] + 4.8, 2)     # cola de 4,8 s: la voz termina en 94,09 s → el vídeo dura 98,89 s
def at(l, f=0.0): return starts[l] + D[l] * f


# ------------------------------------------------------------ escenas: (id, línea, fracción)
def W(l, k): return round(WORDS[l][k][1] / D[l], 4)          # fracción de la línea l donde arranca la palabra k
def F(l, k, off=0.0): return round((WORDS[l][k][1] + off) / D[l], 4)   # ... con un desfase en segundos
def AFT(l, off): return round(1 + off / D[l], 4)                 # fracción de la línea l que cae 'off' s después de que termina
def wk(l, w): return next(k for k, x in enumerate(LINES[l].split()) if x.lower().strip('.,…¿?:;').startswith(w))   # índice de la palabra que empieza por w (primera coincidencia)
SCENE_DEF = [("s01",0,0),("s02",0,W(0,5)),("s03",0,W(0,9)),                       # gancho: la nube que parpadea · siempre al mismo lugar · una vez… no volvió
             ("s04",1,0),("s05",1,W(1,5)),("s06",1,W(1,13)),                              # el Catatumbo · al sur del lago (mapa) · ningún otro lugar del planeta
             ("s07",2,0),("s08",2,W(2,8)),                                                # se ve, pero no se oye · parpadea en silencio
             ("s09",3,0),("s10",3,W(3,7)),                                                # antes de que alguien lo midiera · los pueblos ya sabían contarlo
             ("s11",4,0),("s12",4,W(4,5)),("s13",4,W(4,9)),                               # para los barí · no es una tormenta · son cocuyos
             ("s14",5,0),("s15",5,W(5,8)),                                                # millones que se juntan · los padres de la creación
             ("s16",6,0),("s17",6,W(6,6)),                                                # uno solo, una hoja · todos juntos encienden el cielo
             ("s18",7,0),("s19",7,F(7,4,.2)),("s20",7,W(7,10)),("s21",7,W(7,16)),            # los wayuu · los yukpa · las almas · siguen brillando
             ("s22",8,0),("s23",8,W(8,3)),                                                # gratitud · a quienes ya se fueron
             ("s24",9,0),("s25",9,W(9,7)),("s26",9,W(9,10)),                              # los navegantes perdidos · veían un camino · el Faro de Maracaibo
             ("s27",10,0),("s28",10,W(10,6)),("s29",10,W(10,11)),                         # 2010, sequía · el faro dejó de verse · pasaron semanas
             ("s30",10,AFT(10,.18)),("s31",11,W(11,1)),("s32",11,W(11,10)),("s33",11,W(11,17)),   # MINIHISTORIA · el pueblo sobre el agua · la niña y su frasco · para no dormir a oscuras
             ("s34",12,0),("s35",12,W(12,5)),("s36",12,W(12,11)),("s37",12,W(12,14)),     # el cielo se apagó · la única luz · todos querían verlo · «Son míos»
             ("s38",13,0),("s39",13,W(13,6)),                                             # notó · que ellos también se estaban apagando
             ("s40",14,0),("s41",14,W(14,6)),("s42",14,W(14,10)),("s43",14,W(14,13)),     # al borde de su casa · abrió el frasco · subieron · uno por uno hacia el monte
             ("s44",15,0),("s45",15,W(15,6)),                                             # allá lejos, sin hacer ruido · el cielo… parpadeó
             ("s46",16,0),("s47",17,0)]                                                   # ¿qué luz tienes guardada? · tarjeta final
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
# =========================================================== AYUDANTES · EP. 22 (Amalivaca, no terror, FHD)
# ---------------- el Orinoco: paletas y fondo
TINT["lluvia"] = "0.78 0 0 0 0.0  0 0.85 0 0 0.02  0 0 0.90 0 0.05  0 0 0 1 0"      # luz fría del diluvio: la piel no se vuelve verde
PAL["ori_alba"] = dict(sky=("#46689e", "#e2a894", "#ffe2ae"), ground="#33553c", tint="dawn")
PAL["ori_dia"] = dict(sky=("#4f9fd6", "#a8d8e4", "#fff2d0"), ground="#3f7a3c", tint=None)
PAL["ori_oro"] = dict(sky=("#5b6aa0", "#f0b070", "#fff0b8"), ground="#4a6a34", tint="dawn")
PAL["ori_diluvio"] = dict(sky=("#0a222c", "#1f4c55", "#5f938f"), ground="#0c2a30", tint="lluvia")
PAL["ori_bruma"] = dict(sky=("#2c5562", "#7fb0ac", "#e8e2be"), ground="#1c444a", tint="dawn")
PAL["ori_noche"] = dict(sky=("#050a1c", "#0f2146", "#2a4878"), ground="#07131c", tint="night")
PAL["ori_ocaso"] = dict(sky=("#2f2450", "#b0566a", "#f6ac66"), ground="#2a2438", tint="dusk")
PAL["ori_amber"] = dict(sky=("#2a1420", "#8a4028", "#f0a044"), ground="#24120c", tint="amber")
ORI = {   # lejos, lomas de granito, selva (col, borde), cerca (col, borde), agua (abajo, arriba), ola, reflejo, niebla, roca (luz, sombra)
    "ori_alba":    dict(far="#8a8fae", dome=("#7a7a92", "#f4c8a8"), jg=("#33604a", "#8fb878"), near=("#17382a", "#5f9a5a"), w=("#24505e", "#dda892"), wave="#ffe9cc", rf="#fff0c8", fog="#ffe8cc", rock=("#8d8290", "#443f52")),
    "ori_dia":     dict(far="#8fb8c8", dome=("#7a8a94", "#e0ecec"), jg=("#3f8a4a", "#a8d878"), near=("#1f5a34", "#7ac06a"), w=("#1f6a7a", "#7ec4cc"), wave="#ffffff", rf="#fffbe0", fog="#f4fbf6", rock=("#8f8f98", "#4a4a56")),
    "ori_oro":     dict(far="#a894a0", dome=("#8a7a80", "#ffdca0"), jg=("#4a6e3c", "#c8c870"), near=("#22401f", "#98a850"), w=("#2c5a60", "#f0b878"), wave="#fff0cc", rf="#fff4c8", fog="#ffeec8", rock=("#9a8678", "#4c4048")),
    "ori_diluvio": dict(far="#2f5a62", dome=("#26484f", "#8ac0b8"), jg=("#17383c", "#4a8078"), near=("#0c2428", "#3a6a64"), w=("#072028", "#3a7478"), wave="#c8ece4", rf="#d8f4ec", fog="#a8d0c8", rock=("#4c6468", "#182c32")),
    "ori_bruma":   dict(far="#7aa4a4", dome=("#4f7a7e", "#e0ecc8"), jg=("#2f5f58", "#90b890"), near=("#173c3a", "#5f9080"), w=("#1a4c54", "#b0ccb4"), wave="#fbf8dc", rf="#fff6d0", fog="#f0f0d4", rock=("#7f8c8a", "#38484c")),
    "ori_noche":   dict(far="#16264a", dome=("#122042", "#4a68a8"), jg=("#0a1a24", "#2a5058"), near=("#050d14", "#1f404a"), w=("#040c18", "#1c3a60"), wave="#a8c0e8", rf="#f6f1de", fog="#8aa4cc", rock=("#33405a", "#0e1626")),
    "ori_ocaso":   dict(far="#5a3f68", dome=("#4a3558", "#f2a88a"), jg=("#2a2440", "#a86a6a"), near=("#160f24", "#7a4a5a"), w=("#1c1a38", "#d0806a"), wave="#ffd8b8", rf="#ffe2b0", fog="#f0b8a0", rock=("#6a566a", "#2a2036")),
    "ori_amber":   dict(far="#6a3426", dome=("#4a261c", "#e09a54"), jg=("#2e1a10", "#a0682c"), near=("#180c07", "#7a4a20"), w=("#1c0c08", "#c06a2c"), wave="#ffd8a0", rf="#ffe6a8", fog="#f0b878", rock=("#6e4a38", "#28160f")),
}
def _dome(x, y, w, h, col, hl, op=1.0, sh=None):
    """cerro de granito redondeado (inselberg del Orinoco): cúpula con luz arriba y vetas de agua"""
    g = f'<g opacity="{op}"><path d="M{x - w/2:.0f} {y} C{x - w*.46:.0f} {y - h*.62:.0f} {x - w*.26:.0f} {y - h:.0f} {x + w*.02:.0f} {y - h:.0f} C{x + w*.3:.0f} {y - h:.0f} {x + w*.44:.0f} {y - h*.52:.0f} {x + w/2:.0f} {y}Z" fill="{col}"/>'
    g += f'<path d="M{x - w*.4:.0f} {y - h*.5:.0f} C{x - w*.3:.0f} {y - h*.86:.0f} {x - w*.16:.0f} {y - h*.985:.0f} {x + w*.02:.0f} {y - h*.985:.0f} C{x + w*.17:.0f} {y - h*.985:.0f} {x + w*.27:.0f} {y - h*.88:.0f} {x + w*.34:.0f} {y - h*.68:.0f}" stroke="{hl}" stroke-width="5" fill="none" opacity=".6" stroke-linecap="round"/>'
    for k in range(4): g += f'<path d="M{x - w*.2 + k*w*.13:.0f} {y - h*(.86 - abs(k-1.5)*.05):.0f} q{(k-1)*6} {h*.3:.0f} {(k-1)*14} {h*.62:.0f}" stroke="#000" stroke-width="{7 - k}" opacity=".12" fill="none" stroke-linecap="round"/>'
    return g + '</g>'

_ORIOPT = {}
def BG_ORI(p, pal="ori_dia", seed=3, hz=1120, sun_xy=None, moon_xy=None, stars_n=0, domes=((210, 330, 250), (830, 420, 330)), jungle=True, rays_on=True, fogs=True, wat=True, fog_op=.22, birds_n=0, wav=True):
    """el Orinoco: cielo, sol/luna, cirros (.wisp), cerros de granito (.dm), selva en la otra orilla (.jg), río ancho (.waves/.refl) y neblina (.fogb). domes = (x, ancho, alto)."""
    c = ORI[pal]; _ORIOPT[p] = dict(jungle=jungle, fogs=fogs, wat=wat, refl=bool(sun_xy or moon_xy), domes=bool(domes))
    s = defs(p, pal) + sky(p, pal) + (stars(p, seed, stars_n, hz - 260) if stars_n else "")
    if sun_xy:
        if rays_on: s += rays(p, sun_xy[0], sun_xy[1], 7, "#fff3c9", .12, 80, 1800)
        s += sun(p, *sun_xy)
    if moon_xy: s += moon(p, *moon_xy)
    s += wisps(p, seed + 9, [300, 460, 620], c["fog"], .2)
    if birds_n: s += birds(p, birds_n, seed, 520, .8, c["near"][0])
    if domes: s += f'<g class="{p}-dm">' + "".join(_dome(x, hz + 20, w, h, c["dome"][0], c["dome"][1], .92) for x, w, h in domes) + '</g>'
    if jungle:
        r = R(seed + 1); g = f'<g class="{p}-jg">'
        for k in range(24): g += f'<ellipse cx="{-40 + k*50 + r.randint(-12, 12)}" cy="{hz - 6 - r.randint(0, 20)}" rx="{r.randint(38, 62)}" ry="{r.randint(28, 52)}" fill="{c["jg"][1]}" opacity=".5"/>'
        r = R(seed + 1)
        for k in range(24): g += f'<ellipse cx="{-40 + k*50 + r.randint(-12, 12)}" cy="{hz + 2 - r.randint(0, 20)}" rx="{r.randint(38, 62)}" ry="{r.randint(28, 52)}" fill="{c["jg"][0]}"/>'
        for k in range(5): xx = r.randint(20, 1060); hh = r.randint(70, 120); g += f'<path d="M{xx} {hz} l2 {-hh}" stroke="{c["jg"][0]}" stroke-width="6"/>' + "".join(f'<path d="M{xx + 2} {hz - hh} q{dx*.5:.0f} -26 {dx} {dy}" stroke="{c["jg"][0]}" stroke-width="8" fill="none" stroke-linecap="round"/>' for dx, dy in ((-42, 4), (42, 4), (-26, -22), (26, -22)))
        s += g + f'<rect x="-20" y="{hz - 4}" width="1120" height="30" fill="{c["jg"][0]}"/></g>'
    if wat: s += river(p, hz + 18, c["w"][0], c["w"][1], (sun_xy or moon_xy or (None,))[0], 210, c["rf"], c["wave"])
    if fogs: s += fog(p, [hz + 6, hz + 90], fog_op, c["fog"])
    return s

def ORIJS(p, d, par=10):
    """vida del río: cirros, cerros en parallax, ondas y reflejos, neblina (solo lo que BG_ORI dibujó)"""
    o = _ORIOPT.get(p, {}); js = FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0)
    if o.get("domes"): js += PAR(p, "dm", -par, par, d)
    if o.get("wat"): js += FT(f".{p}-waves", {"x": -36}, {"x": 36, "duration": d, "ease": "sine.inOut"}, 0) + (FT(f".{p}-refl", {"x": -10}, {"x": 10, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9)), "stagger": .07}, 0) if o.get("refl") else "")
    if o.get("fogs"): js += FOG(p, 140)
    return js

def AGUA(p, y, pal="ori_dia", cls="ag", op=1.0, seed=3, amp=14, h=1100, crest=True, k=0):
    """lámina de agua de primer plano con cresta ondulada (sube/baja animando `y` de .{p}-{cls}; el grupo no lleva transform)"""
    c = ORI[pal]; r = R(seed); gid = f"{p}-ag{k}"
    d_ = f"M-120 {y}" + "".join(f" q30 {-amp} 60 0 t60 0" for _ in range(11))
    g = (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["w"][1]}"/><stop offset=".22" stop-color="{c["w"][0]}"/><stop offset="1" stop-color="{c["w"][0]}"/></linearGradient></defs>'
         f'<g class="{p}-{cls}" opacity="{op}"><g class="{p}-{cls}x"><path d="{d_} L1210 {y + h} L-120 {y + h}Z" fill="url(#{gid})"/>')
    if crest: g += f'<path d="{d_}" stroke="{c["wave"]}" stroke-width="5" fill="none" opacity=".7"/>'
    for q in range(12): g += f'<path d="M{r.randint(-60, 900)} {y + 40 + q * 52} q{r.randint(30, 70)} -9 {r.randint(80, 150)} 0 t{r.randint(60, 110)} 0" stroke="{c["wave"]}" stroke-opacity=".28" stroke-width="3" fill="none" stroke-linecap="round"/>'
    return g + '</g></g>'
def AGUAJS(p, d, cls="ag", amp=50): return FT(f".{p}-{cls}x", {"x": -amp}, {"x": amp, "duration": d, "ease": "sine.inOut"}, 0)

def LLUVIA(p, d, per=.5): return FT(f"#{p}-rain", {"x": 0, "y": -400}, {"x": -70, "y": 0, "duration": per, "ease": "none", "repeat": max(1, int(d / per) + 1)}, 0)

# ---------------- los petroglifos: el sol y la luna (trazos con pathLength=1; `hid` los deja listos para dibujarse)
GLIF = "#ffe2a4"
def _tr(d_, w, cls, col, hid): return f'<path class="{cls}" d="{d_}" pathLength="1" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 1.2" stroke-dashoffset="{1.1 if hid else 0}"/>'
def glifo_sol(p, x, y, s=1.0, cls="gs", col=GLIF, hid=False, shadow=True, w=11):
    """sol grabado: dos círculos concéntricos, punto central, 12 rayos con remate curvo y carita sencilla. Trazos .{p}-{cls}"""
    c = f"{p}-{cls}"; o = ""
    P = ["M92 0 A92 92 0 1 1 91.9 -4", "M58 0 A58 58 0 1 1 57.9 -3"]
    for k in range(12):
        a = math.radians(k * 30 + 15); ca, sa = math.cos(a), math.sin(a); L = 158 if k % 2 else 142
        P.append(f"M{ca*108:.0f} {sa*108:.0f} L{ca*L:.0f} {sa*L:.0f}")
    P += ["M-22 -12 L-21 -12", "M22 -12 L21 -12", "M-20 18 Q0 34 20 18"]
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if shadow and not hid: g += '<g transform="translate(4,6)" opacity=".4">' + "".join(f'<path d="{q}" stroke="#120c10" stroke-width="{w}" fill="none" stroke-linecap="round"/>' for q in P) + '</g>'
    return g + "".join(_tr(q, w, c, col, hid) for q in P) + '</g>'
def glifo_luna(p, x, y, s=1.0, cls="gl2", col=GLIF, hid=False, shadow=True, w=11):
    """luna grabada: creciente de doble trazo con tres puntos y una espiral pequeña"""
    c = f"{p}-{cls}"
    P = ["M30 -88 A92 92 0 1 0 30 88 A70 70 0 1 1 30 -88", "M-8 -58 A62 62 0 0 0 -8 58", "M72 -34 L73 -34", "M92 0 L93 0", "M72 34 L73 34"]
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if shadow and not hid: g += '<g transform="translate(4,6)" opacity=".4">' + "".join(f'<path d="{q}" stroke="#120c10" stroke-width="{w}" fill="none" stroke-linecap="round"/>' for q in P) + '</g>'
    return g + "".join(_tr(q, w, c, col, hid) for q in P) + '</g>'
def TRAZA(sel, t0, dur=.5, stag=.06): return FT(sel, {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": dur, "ease": "power1.inOut", "stagger": stag}, round(t0, 3))

def roca(p, x, y, w, h, pal="ori_dia", glifos=True, gs=1.0, cls="rk", seed=4, hid=False, glow=0.0, moss=True, sol=(-.15, .74), luna=(.17, .6)):
    """la roca de los petroglifos: un muro de granito enorme (centro x, base y, ancho w, alto h) con grietas, vetas y, muy arriba, el sol y la luna. Devuelve svg; SOL/LUNA en coordenadas de escena con ROCA_XY"""
    c = ORI[pal]; r = R(seed); gid = f"{p}-{cls}g"
    g = (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["rock"][0]}"/><stop offset=".75" stop-color="{c["rock"][1]}"/><stop offset="1" stop-color="{c["rock"][1]}"/></linearGradient></defs><g class="{p}-{cls}">')
    X = lambda f: f"{x + w*f:.0f}"; Y = lambda f: f"{y - h*f:.0f}"
    body = f'M{X(-.5)} {Y(0)} C{X(-.53)} {Y(.3)} {X(-.46)} {Y(.62)} {X(-.36)} {Y(.86)} C{X(-.28)} {Y(1.0)} {X(-.08)} {Y(1.03)} {X(.1)} {Y(.99)} C{X(.3)} {Y(.95)} {X(.41)} {Y(.78)} {X(.44)} {Y(.56)} C{X(.47)} {Y(.34)} {X(.52)} {Y(.18)} {X(.54)} {Y(0)}Z'
    g += f'<path d="{body}" fill="url(#{gid})"/>'
    g += f'<path d="M{X(-.42)} {Y(.68)} C{X(-.37)} {Y(.88)} {X(-.28)} {Y(.985)} {X(-.06)} {Y(1.0)} C{X(.12)} {Y(1.0)} {X(.3)} {Y(.93)} {X(.38)} {Y(.76)}" stroke="{c["dome"][1]}" stroke-width="8" fill="none" opacity=".65" stroke-linecap="round"/>'
    for k in range(7):      # vetas de lluvia
        f = -.36 + k * .12 + r.uniform(-.02, .02); y0 = .93 - abs(f) * .5
        g += f'<path d="M{X(f)} {Y(y0)} C{X(f + .01)} {Y(y0*.7)} {X(f - .015)} {Y(y0*.4)} {X(f + .01)} {Y(.04)}" stroke="{"#000" if k % 2 else "#fff"}" stroke-width="{r.randint(8, 20)}" opacity="{.1 if k % 2 else .05}" fill="none" stroke-linecap="round"/>'
    for f0, y0, dx, dy in ((-.28, .5, .1, -.12), (.2, .36, .12, -.1), (-.1, .22, -.12, -.12), (.3, .7, -.05, -.14)):      # grietas
        g += f'<path d="M{X(f0)} {Y(y0)} l{w*dx*.4:.0f} {-h*dy*.4:.0f} l{w*dx*.2:.0f} {-h*dy*.5:.0f} l{w*dx*.5:.0f} {-h*dy*.3:.0f}" stroke="#000" stroke-width="5" opacity=".28" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
    if moss:
        for f in (-.44, -.3, .36, .47): g += f'<ellipse cx="{X(f)}" cy="{Y(.015)}" rx="{w*.09:.0f}" ry="{h*.035:.0f}" fill="{c["jg"][0]}"/><ellipse cx="{X(f)}" cy="{Y(.028)}" rx="{w*.06:.0f}" ry="{h*.018:.0f}" fill="{c["jg"][1]}" opacity=".6"/>'
    if glifos:
        sx, sy = x + w*sol[0], y - h*sol[1]; lx, ly = x + w*luna[0], y - h*luna[1]
        if glow: g += glowc(p, round(sx), round(sy), round(270*gs), "#ffd98a", glow, 8, "gw") + glowc(p, round(lx), round(ly), round(230*gs), "#ffe8b8", glow*.85, 9, "gw")
        g += glifo_sol(p, round(sx), round(sy), gs, hid=hid) + glifo_luna(p, round(lx), round(ly), gs*.92, hid=hid)
    return g + '</g>'

# ---------------- la curiara (canoa de un solo tronco) y el canalete
def curiara(i, p, crew="", L=300, tint=None, front="", deck=0, sh=True):
    """curiara de tronco vista de lado, dibujada en (0,0) = línea de flotación (proa a la derecha). `crew` = personas (se recortan en el casco), `front` = remos delante del casco.
    {i} gira/cabecea (ROCK). Colócala dentro de MV y muévela con MOVE/PLACE"""
    f = f' filter="url(#{p}-t-{tint})"' if tint else ""
    g = f'<g id="{i}"{f}>'
    if sh: g += f'<ellipse cx="0" cy="26" rx="{L*1.05:.0f}" ry="13" fill="#000" opacity=".28"/>'
    g += f'<path d="M{-L} -50 Q{-L*.72:.0f} -30 0 -30 Q{L*.72:.0f} -30 {L} -58 L{L*.86:.0f} -14 L{-L*.86:.0f} -14Z" fill="#24140a"/>'
    g += f'<clipPath id="{i}-cc"><rect x="-900" y="-1400" width="1800" height="1414"/></clipPath><g clip-path="url(#{i}-cc)">{crew}</g>'
    g += (f'<path d="M{-L} -52 Q{-L*.94:.0f} 14 {-L*.62:.0f} 26 L{L*.6:.0f} 26 Q{L*.93:.0f} 12 {L} -60 Q{L*.72:.0f} -30 0 -28 Q{-L*.72:.0f} -30 {-L} -52Z" fill="#6e4526"/>'
          f'<path d="M{-L} -52 Q{-L*.72:.0f} -30 0 -28 Q{L*.72:.0f} -30 {L} -60 L{L*.97:.0f} -46 Q{L*.7:.0f} -15 0 -14 Q{-L*.7:.0f} -15 {-L*.97:.0f} -40Z" fill="#96653a"/>'
          f'<path d="M{-L*.86:.0f} 0 Q0 14 {L*.86:.0f} -4 M{-L*.7:.0f} 14 Q0 24 {L*.7:.0f} 12" stroke="#2a180c" stroke-opacity=".45" stroke-width="3.4" fill="none"/>'
          f'<path d="M{-L*.62:.0f} 26 L{L*.6:.0f} 26" stroke="#000" stroke-opacity=".3" stroke-width="5"/>')
    for k in range(-4, 5): g += f'<path d="M{k*L*.15 - 9:.0f} 2 l9 -9 l9 9" stroke="#e8c88a" stroke-width="3.4" fill="none" opacity=".55" stroke-linejoin="round"/>'
    return g + front + '</g>'
def canalete(i, x, y, s=1.0, rot=0, L=270):
    """canalete (remo corto de pala ancha): pivota en (x,y) = mano de arriba. Anima #{i} con REMAR"""
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"><rect x="-6" y="-26" width="12" height="{L}" rx="6" fill="#a8743e"/><rect x="-20" y="-34" width="40" height="13" rx="6" fill="#8a5a2c"/>'
            f'<path d="M-9 {L - 46} Q-31 {L - 8} -25 {L + 54} Q-13 {L + 92} 0 {L + 94} Q13 {L + 92} 25 {L + 54} Q31 {L - 8} 9 {L - 46}Z" fill="#b8824a"/><path d="M0 {L - 30} L0 {L + 80}" stroke="#7a4c24" stroke-width="4" opacity=".6"/></g></g>')
def REMAR(i, d, a=-16, b=20, per=1.0, t0=0.0): return FT(f"#{i}", {"rotation": a, "svgOrigin": "0 0"}, {"rotation": b, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / (per / 2)))}, round(t0, 3))
def BOGA(i, d, a=-58, b=-34, per=1.0, sw=5, t0=0.0, arms=("aL", "aR")):
    """los brazos y el torso acompañan al canalete"""
    js = "".join(FT(f"#{i}-{n}", {"rotation": a + k*12, "svgOrigin": "0 0"}, {"rotation": b + k*12, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / (per / 2)))}, round(t0, 3)) for k, n in enumerate(arms))
    return js + FT(f"#{i}", {"rotation": -sw*.3, "svgOrigin": "0 0"}, {"rotation": sw, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int((d - t0) / (per / 2)))}, round(t0, 3))
def ROCK(i, d, deg=1.5, per=1.9): return FT(f"#{i}", {"rotation": -deg, "svgOrigin": "0 0"}, {"rotation": deg, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)
def ESTELA(p, x, y, w=420, cls="es", col="#ffffff", n=4): return f'<g class="{p}-{cls}">' + "".join(f'<path d="M{x - w/2 - k*26:.0f} {y + k*13} q{(w + k*52)/4:.0f} 11 {(w + k*52)/2:.0f} 0 t{(w + k*52)/2:.0f} 0" stroke="{col}" stroke-width="{5 - k}" fill="none" opacity="{.55 - k*.11:.2f}" stroke-linecap="round"/>' for k in range(n)) + '</g>'

# ---------------- el moriche: fruto, semilla, brote, racimo y palmas de color
def moriche(x, y, s=1.0, rot=0, cls=None):
    """fruto del moriche: óvalo rojizo cubierto de escamas"""
    c = f' class="{cls}"' if cls else ""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g{c}><ellipse cx="3" cy="4" rx="30" ry="36" fill="#000" opacity=".22"/><ellipse cx="0" cy="0" rx="30" ry="36" fill="#9c3f22"/>'
    for ry_, n in ((-24, 3), (-13, 4), (-2, 5), (9, 4), (20, 3)):
        for k in range(n):
            xx = (k - (n - 1) / 2) * 12.5; g += f'<path d="M{xx - 6.4:.1f} {ry_ - 4} L{xx:.1f} {ry_ + 6} L{xx + 6.4:.1f} {ry_ - 4}" fill="#b85a30" stroke="#5a1f10" stroke-width="1.8" stroke-linejoin="round"/>'
    return g + '<path d="M-17 -20 Q-4 -31 12 -26" stroke="#ffc890" stroke-width="4" fill="none" stroke-linecap="round" opacity=".75"/><path d="M-6 -35 L0 -43 L6 -35Z" fill="#5a3a1c"/></g></g>'
def semilla(x, y, s=1.0, rot=0, cls=None):
    c = f' class="{cls}"' if cls else ""
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g{c}><ellipse cx="0" cy="0" rx="19" ry="23" fill="#6a3a1c"/><path d="M-10 -12 Q-14 4 -4 16" stroke="#3a1c0c" stroke-width="3" fill="none"/><path d="M-6 -15 Q2 -19 9 -13" stroke="#e8b070" stroke-width="4" fill="none" stroke-linecap="round"/></g></g>'
def brote(i, x, y, s=1.0, col="#5fc04a", dk="#2f8a34"):
    """brote de moriche: tallo y tres hojas en abanico. Crece animando #{i} (scale desde la base, svgOrigin '0 0')"""
    return (f'<g transform="translate({x},{y}) scale({s})"><g id="{i}"><path d="M-5 4 Q-3 -60 0 -92 L6 -92 Q5 -50 7 4Z" fill="{dk}"/>'
            f'<path d="M2 -84 Q-46 -112 -78 -78 Q-40 -88 2 -66Z" fill="{col}"/><path d="M2 -84 Q50 -116 84 -84 Q44 -90 2 -66Z" fill="{col}"/><path d="M-3 -80 Q-14 -134 4 -166 Q20 -132 9 -80Z" fill="{col}"/>'
            f'<path d="M3 -84 L4 -150 M0 -76 Q-36 -98 -66 -82 M4 -76 Q40 -100 70 -86" stroke="{dk}" stroke-width="3" fill="none" opacity=".7"/></g></g>')
def BROTA(i, t0, dur=.7, s1=1.0): return FT(f"#{i}", {"scale": .02, "svgOrigin": "0 0"}, {"scale": s1, "duration": dur, "ease": "back.out(1.7)"}, round(t0, 3))
MORV = {"ori_alba": ("#23563a", "#8ac078"), "ori_dia": ("#2a7a3c", "#a0e078"), "ori_oro": ("#33602c", "#d0d070"), "ori_diluvio": ("#103034", "#5a9a8c"), "ori_bruma": ("#245048", "#a0c898"), "ori_noche": ("#0a1a24", "#4a88a0"), "ori_ocaso": ("#1f1630", "#c87a68"), "ori_amber": ("#24120a", "#c0803a")}
def PAL_MOR(p, x, y, s=1.0, pal="ori_dia", cls="mor", h=620, seed=1, fruta=True):
    """palma de moriche a color, con racimos de frutos rojizos colgando de la corona"""
    a, b = MORV[pal]; g = palma_moriche(p, x, y, s, a, b, cls, h, seed, 11)
    if fruta:
        g += f'<g transform="translate({x + 10*s:.0f},{y - h*s:.0f}) scale({s})">'
        for sx in (-1, 1):
            g += f'<path d="M0 6 Q{sx*34} 20 {sx*40} 92" stroke="{a}" stroke-width="7" fill="none"/>'
            for k in range(7): g += f'<ellipse cx="{sx*(36 + (k % 2)*13 - 5)}" cy="{34 + k*12}" rx="8.5" ry="10" fill="{"#a8482a" if k % 2 else "#c46a38"}"/>'
        g += '</g>'
    return g
def MORJS(p, d, cls="mor", deg=1.4): return SWAY(f".{p}-{cls}", deg, d, "0 0", 0)
def LANZA(sel, t0, dx, dy, up=260, dur=.9, rot=300, stag=0.0):
    """tiro parabólico: el objeto sale de su sitio, sube `up` y cae en (dx, dy) relativo (x lineal, y en dos tramos)"""
    return (FT(sel, {"x": 0, "rotation": 0}, {"x": dx, "rotation": rot, "duration": dur, "ease": "none", "stagger": stag}, round(t0, 3))
            + FT(sel, {"y": 0}, {"y": -up, "duration": dur*.42, "ease": "power2.out", "stagger": stag}, round(t0, 3)) + TO(sel, {"y": dy, "duration": dur*.58, "ease": "power2.in", "stagger": stag}, round(t0 + dur*.42, 3)))

# ---------------- los tamanacos (trato sobrio: túnica de algodón, falda tejida, collar de semillas y cinta; sin plumas ni disfraces)
TSK = "#a9714c"
def _falda(c1="#a8452f", c2="#efd9a0"):
    return (f'<path d="M-41 -124 Q0 -112 41 -124 L49 -40 Q0 -24 -49 -40Z" fill="{c1}"/><path d="M-45 -74 Q0 -60 45 -74 L47 -58 Q0 -44 -47 -58Z" fill="{c2}"/>'
            + "".join(f'<path d="M{k*13 - 6} {-62 + abs(k)*-1.6:.0f} l6 -8 l6 8" stroke="{c1}" stroke-width="3" fill="none"/>' for k in range(-3, 4)) + f'<path d="M-41 -124 Q0 -112 41 -124 L41 -114 Q0 -102 -41 -114Z" fill="#000" opacity=".22"/>')
def _collar(cols=("#7a2f1c", "#f0d9a0")): return "".join(f'<circle cx="{math.sin(math.radians(a))*33:.0f}" cy="{-226 + math.cos(math.radians(a))*22:.0f}" r="4.6" fill="{cols[k % 2]}"/>' for k, a in enumerate(range(-80, 81, 16)))
def _cinta(col="#a8452f", dot="#f0d9a0", side=True, hair="#15100c", emblem=""):
    g = ""
    if side: g += f'<path d="M-48 -14 Q-57 24 -46 52 Q-37 42 -39 8 Q-41 -8 -36 -22Z M48 -14 Q57 24 46 52 Q37 42 39 8 Q41 -8 36 -22Z" fill="{hair}"/>'      # melena a los lados
    g += f'<path d="M-49 -16 Q0 -40 49 -16 L49 -5 Q0 -29 -49 -5Z" fill="{col}"/>' + "".join(f'<circle cx="{k*12}" cy="{-22 + abs(k)*abs(k)*.75:.1f}" r="2.9" fill="{dot}"/>' for k in range(-3, 4))
    return g + emblem
def TAM(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, k=0, old=False, **kw):
    """hombre tamanaco"""
    f1, f2 = (("#a8452f", "#efd9a0"), ("#2f6a6a", "#efd9a0"), ("#7a5a2a", "#f0c868"), ("#7a3a5a", "#efd9a0"))[k % 4]; h = "#d8d4cc" if old else "#15100c"
    bx = kw.pop("bext", ""); hx = kw.pop("hext", "")
    return person(i, p, x, y, s, "man", face, state, hat=False, skin=TSK, hair=h, shirt="#eadcbc", pants=TSK, flip=flip, tint=tint, old=old, bext=_falda(f1, f2) + _collar() + bx, hext=_cinta(f1, f2, True, h) + hx, **kw)
def TAW(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, k=0, old=False, **kw):
    """mujer tamanaca"""
    f1 = ("#b8503a", "#2f7a6a", "#b07a2a", "#7a3a5a")[k % 4]; h = "#dcd8d0" if old else "#15100c"
    bx = kw.pop("bext", ""); hx = kw.pop("hext", "")
    return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#a46d49", hair=h, shirt="#eadcbc", skirt=f1, hairstyle="long", flip=flip, tint=tint, old=old, bext=_collar(("#f0c868", "#b8503a")) + bx, hext=_cinta(f1, "#f0d9a0", False) + hx, **kw)
def TNI(i, p, x, y, s=1.0, boy=True, tint=None, state="calm", flip=1, face="front"):
    """niño/niña tamanaco"""
    return person(i, p, x, y, s * .62, "kid", face, state, hat=False, skin=TSK, hair="#15100c", shirt="#eadcbc", pants=TSK, skirt=None if boy else "#b8503a", tint=tint, flip=flip, kidk=True, hext=_cinta("#a8452f", "#f0d9a0", False))
_SOLE = '<circle cx="0" cy="-34" r="13" fill="#ffd257" stroke="#a8761a" stroke-width="2.6"/>' + "".join(f'<path d="M{math.cos(math.radians(a))*17:.1f} {-34 + math.sin(math.radians(a))*17:.1f} L{math.cos(math.radians(a))*25:.1f} {-34 + math.sin(math.radians(a))*25:.1f}" stroke="#ffd257" stroke-width="4" stroke-linecap="round"/>' for a in range(0, 360, 45))
_LUNE = '<path d="M7 -52 A19 19 0 1 0 7 -16 A15 15 0 1 1 7 -52Z" fill="#dcecf4" stroke="#6a8aa0" stroke-width="2.4"/>'
def AMA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """Amalivaca: manto crema con bandas doradas y una cinta con el sol en la frente"""
    hx = kw.pop("hext", "")
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#a36a45", hair="#15100c", shirt="#f3e6c4", pants="#a36a45", poncho=("#f4e6c0", "#d99a2c"), flip=flip, tint=tint,
                  bext=_collar(("#ffd257", "#b8503a")), hext=_cinta("#c8862a", "#fff0b8", True, "#15100c", _SOLE if face != "back" else "") + hx, **kw)
def VOC(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """Vochi, su hermano: manto verde azulado y una cinta con la luna"""
    hx = kw.pop("hext", "")
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#a9714c", hair="#15100c", shirt="#cfe4dc", pants="#a9714c", poncho=("#2f7f84", "#cfe4dc"), flip=flip, tint=tint,
                  bext=_collar(("#dcecf4", "#2f6a6a")), hext=_cinta("#25606a", "#dcecf4", True, "#15100c", _LUNE if face != "back" else "") + hx, **kw)
def VIEJO(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, hat=True, **kw):
    """el viejo canoero de la minihistoria: sombrero de paja, bigote blanco, camisa de lino y pañuelo rojo"""
    return person(i, p, x, y, s, "man", face, state, hat=hat, old=True, skin="#a06a45", hair="#e4e0d8", shirt="#e6d8b4", pants="#4a4038", scarf="#b8402c", flip=flip, tint=tint, **kw)
def VEC(i, p, x, y, s=1.0, k=0, face="front", state="calm", tint=None, flip=1, **kw):
    """vecinos del caserío (k = 0..4): cada uno distinto"""
    if k % 5 == 0: return person(i, p, x, y, s, "man", face, state, hat=True, skin="#b07a55", shirt="#7a9ab0", pants="#3a3a44", mustache=True, flip=flip, tint=tint, **kw)
    if k % 5 == 1: return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#a97550", hair="#15100c", shirt="#f0d8a0", skirt="#b8503a", hairstyle="bun", flip=flip, tint=tint, **kw)
    if k % 5 == 2: return person(i, p, x, y, s, "man", face, state, hat=False, skin="#8f5f40", hair="#15100c", shirt="#d9a441", pants="#4a3a30", flip=flip, tint=tint, **kw)
    if k % 5 == 3: return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#b9825a", hair="#2a1a12", shirt="#e8e0d0", skirt="#2f7a6a", hairstyle="braid", flip=flip, tint=tint, **kw)
    return person(i, p, x, y, s * .62, "kid", face, state, hat=False, skin="#a97550", hair="#15100c", shirt="#e0705a", pants="#4a3a30", flip=flip, tint=tint, kidk=True, **kw)

def VIVO(i, d, idle=1.2, per=3.0, blink=(.9, 2.7), br=3): return IDLE(i, d, idle, per) + BLINK(i, [t for t in blink if t < d - .1]) + PBREATH(i, d, br, 1.4)
def LINT(p, x, y, s=1.0, k=0, cls="lt"):
    """farolito de la canoa (luz cálida con glowc)"""
    return f'<g transform="translate({x},{y}) scale({s})">' + glowc(p, 0, 0, 210, "#ffbf5a", .75, 20 + k, cls) + '<path d="M0 -34 L0 -58" stroke="#3a2414" stroke-width="5"/><rect x="-15" y="-34" width="30" height="8" rx="3" fill="#3a2414"/><rect x="-13" y="-26" width="26" height="40" rx="5" fill="#ffd98a"/><path d="M0 10 Q8 -4 0 -20 Q-8 -4 0 10Z" fill="#fff6d0"/><rect x="-16" y="14" width="32" height="7" rx="3" fill="#3a2414"/></g>'

def PLAYA(p, y, pal="ori_dia", seed=4, side=0, cls="py", grass=True, sand=None):
    """orilla de primer plano: loma de tierra con borde de luz y pasto (.{p}-gr). side: -1 baja hacia la derecha, 1 baja hacia la izquierda, 0 lomo suave"""
    c = ORI[pal]; a, b, m = {0: (y + 30, y + 40, y - 20), -1: (y - 60, y + 210, y + 10), 1: (y + 210, y - 60, y + 10)}[side]; f = sand or c["near"][0]
    g = f'<g class="{p}-{cls}"><path d="M-30 {a} Q540 {m - 40} 1110 {b} L1110 1960 L-30 1960Z" fill="{f}"/><path d="M-30 {a} Q540 {m - 40} 1110 {b}" stroke="{c["near"][1]}" stroke-width="7" fill="none" opacity=".7"/></g>'
    return g + (pasto(p, 1935, seed + 3, 20, c["near"][0] if sand else "#0a1c14" if pal in ("ori_noche",) else c["near"][0], c["near"][1], 70, 170) if grass else "")

def AVCAN(i, p, fA="front", fV="side", L=330, tint=None, sA="calm", sV="calm"):
    """la curiara con Amalivaca (delante) y Vochi remando (detrás). ids: {i}c casco, {i}a Amalivaca, {i}v Vochi, {i}pd canalete"""
    return MV(i, curiara(f"{i}c", p, VOC(f"{i}v", p, -150, 62, .95, fV, sV) + AMA(f"{i}a", p, 95, 62, 1.0, fA, sA), L, tint, canalete(f"{i}pd", -80, -138, .72, 12)))
def AVJS(i, d, per=1.3, deg=1.4):
    return ROCK(f"{i}c", d, deg) + REMAR(f"{i}pd", d, -14, 20, per) + BOGA(f"{i}v", d, -60, -36, per, 4) + IDLE(f"{i}a", d, 1.4, 2.6) + PBREATH(f"{i}a", d, 3, 1.5) + BLINK(f"{i}a", [t for t in (.8, 2.4) if t < d - .1])

def curiara_cenit(i, p, x, y, s=1.0, rot=0, n=2, cols=("#f4e6c0", "#2f7f84")):
    """curiara vista desde arriba (proa arriba). n = personas (cabello negro y túnica). {i} se mueve con MOVE si va dentro de MV"""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"><path d="M0 -250 Q62 -120 58 40 Q52 190 0 238 Q-52 190 -58 40 Q-62 -120 0 -250Z" fill="#6e4526"/><path d="M0 -216 Q44 -110 42 40 Q38 164 0 204 Q-38 164 -42 40 Q-44 -110 0 -216Z" fill="#2c180c"/><path d="M0 -250 Q-62 -120 -58 40 Q-52 190 0 238" stroke="#a87446" stroke-width="7" fill="none"/>'
    for k in range(n):
        yy = -70 + k * 150; c = cols[k % len(cols)]
        g += f'<ellipse cx="0" cy="{yy + 6}" rx="44" ry="30" fill="{c}"/><circle cx="0" cy="{yy}" r="25" fill="#15100c"/><path d="M-14 {yy - 12} Q0 {yy - 22} 14 {yy - 12}" stroke="#fff" stroke-opacity=".25" stroke-width="4" fill="none"/>'
    return g + f'<path d="M40 60 L118 {-6 + 40}" stroke="#a8743e" stroke-width="9" stroke-linecap="round"/><ellipse cx="128" cy="28" rx="30" ry="13" fill="#b8824a" transform="rotate(-24 128 28)"/></g></g>'
def _chev(x, y, up, col, w=12, sz=44): d_ = -1 if up else 1; return f'<path d="M{x - sz} {y - d_*sz*.7:.0f} L{x} {y} L{x + sz} {y - d_*sz*.7:.0f}" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
def RIO_CENIT(p, pal="ori_dia", seed=5, lanes=(("up", 415, True), ("dn", 665, False)), step=230, op=.75):
    """el Orinoco visto desde arriba: selva de copas redondas, río ancho vertical y carriles de flechas (.{p}-up / .{p}-dn) que se animan con CARRIL"""
    c = ORI[pal]; r = R(seed); s = defs(p, pal) + f'<rect width="1080" height="1920" fill="{c["near"][0]}"/>'
    cs = [(r.randint(-40, 1120), r.randint(-60, 1980), r.randint(50, 105)) for _ in range(150)]
    cs = [q for q in cs if q[0] < 270 or q[0] > 810]
    s += f'<g class="{p}-cp">' + "".join(f'<circle cx="{x + 6}" cy="{y + 9}" r="{q}" fill="#000" opacity=".22"/><circle cx="{x}" cy="{y}" r="{q}" fill="{c["jg"][0]}"/><circle cx="{x - q*.25:.0f}" cy="{y - q*.28:.0f}" r="{q*.62:.0f}" fill="{c["jg"][1]}" opacity=".35"/>' for x, y, q in cs) + '</g>'
    bank = "M250 -40 Q190 260 262 560 Q330 860 240 1180 Q180 1480 270 1960 L830 1960 Q900 1500 822 1180 Q752 860 842 560 Q900 260 820 -40Z"
    s += f'<path d="{bank}" fill="#e8d2a0"/><g transform="translate(540,960) scale(.94,1.02) translate(-540,-960)"><path d="{bank}" fill="{c["w"][0]}"/><path d="{bank}" fill="{c["w"][1]}" opacity=".35"/></g>'
    s += f'<g class="{p}-waves">' + "".join(f'<path d="M{r.randint(330, 640)} {60 + k*96} q{r.randint(20, 40)} -10 {r.randint(50, 80)} 0 t{r.randint(40, 70)} 0" stroke="{c["wave"]}" stroke-opacity=".35" stroke-width="4" fill="none" stroke-linecap="round"/>' for k in range(20)) + '</g>'
    for nm, x, up in lanes: s += f'<g class="{p}-{nm}" opacity="{op}">' + "".join(_chev(x, -500 + k * step, up, "#ffffff") for k in range(14)) + '</g>'
    return s
def CARRIL(p, nm, d, up, step=230, per=1.1): return FT(f".{p}-{nm}", {"y": 0 if up else -step}, {"y": -step if up else 0, "duration": per, "ease": "none", "repeat": max(1, int(d / per) + 1)}, 0)
def SUDOR(p, x, y, n=4, cls="sd"): return "".join(f'<g transform="translate({x + (k % 2) * 190 - 95},{y + k * 18})"><g class="{p}-{cls}" opacity="0"><path d="M0 -16 Q12 4 0 13 Q-12 4 0 -16Z" fill="#cfeeff" stroke="#7ab0cc" stroke-width="2"/></g></g>' for k in range(n))
def SUDORJS(p, d, cls="sd"): return FT(f".{p}-{cls}", {"y": 0, "opacity": 1}, {"y": 74, "opacity": 0, "duration": .8, "ease": "power1.in", "stagger": .2, "repeat": max(1, int(d / .8)), "immediateRender": False}, .1)

PAL["ori_madrug"] = dict(sky=("#0d1a40", "#46507e", "#f2b48c"), ground="#101c2c", tint="dawn")
ORI["ori_madrug"] = dict(far="#4a5078", dome=("#343c62", "#f2b898"), jg=("#1a2c40", "#6a8a90"), near=("#0c1a26", "#4a7080"), w=("#101e38", "#b88a88"), wave="#ffe0c8", rf="#ffe8c8", fog="#e8c0b0", rock=("#565a78", "#1c2238"))
MORV["ori_madrug"] = ("#142a34", "#6aa09a")
def lenos(x, y, s=1.0):
    """fogata apagada: leños cruzados y ceniza"""
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="8" rx="100" ry="18" fill="#3a4456" opacity=".7"/><g transform="rotate(-14)"><rect x="-76" y="-14" width="152" height="26" rx="12" fill="#1e1a20"/><rect x="-76" y="-14" width="152" height="7" rx="3" fill="#4a4a5a"/></g>'
            f'<g transform="rotate(14)"><rect x="-76" y="-14" width="152" height="26" rx="12" fill="#17141a"/><rect x="-76" y="-14" width="152" height="7" rx="3" fill="#3f3f50"/></g></g>')
def simbolos(p, pts, cls="sy", col=GLIF, w=8):
    """signos grabados sueltos (espiral, ondas, mano, puntos, rombo) que representan las palabras perdidas; cada uno .{p}-{cls}"""
    S = ["M0 0 q14 -10 20 6 q2 24 -22 24 q-32 -4 -30 -36 q8 -38 44 -36 q42 8 38 54", "M-44 -12 q22 -24 44 0 t44 0 M-44 14 q22 -24 44 0 t44 0", "M-40 0 L0 -44 L40 0 L0 44Z M0 -14 L0 14", "M-34 30 L-34 -20 M-12 36 L-12 -40 M12 36 L12 -40 M34 30 L34 -20 M-34 30 Q0 56 34 30", "M-36 0 a36 36 0 1 0 72 0 a36 36 0 1 0 -72 0 M-6 0 l12 0"]
    return "".join(f'<g transform="translate({x},{y}) scale({q})"><g class="{p}-{cls}" opacity="0"><path d="{S[k % 5]}" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g></g>' for k, (x, y, q) in enumerate(pts))
def VCAN(i, p, face="front", state="calm", L=300, tint=None, lamp=False, basket=True, eat=False, k=0):
    """la curiara del viejo canoero con su canasto de moriche. ids: {i}c casco, {i}v viejo, {i}pd canalete"""
    cr = ""
    if basket: cr += '<path d="M-196 -84 L-92 -84 L-104 4 L-184 4Z" fill="#a8743a"/><path d="M-196 -84 L-92 -84 M-192 -62 L-96 -62 M-189 -40 L-99 -40 M-186 -18 L-102 -18" stroke="#6a4420" stroke-width="5"/>' + "".join(moriche(xx, yy, .62, rt) for xx, yy, rt in ((-170, -92, 10), (-118, -92, -14), (-144, -104, 0)))
    v = VIEJO(f"{i}v", p, 36, 62, .98, face, state, ext=(f'<g transform="translate(46,-206)"><g id="{i}v-eat"><path d="M0 0 L22 48" stroke="#e6d8b4" stroke-width="25" stroke-linecap="round"/><path d="M24 50 Q-4 26 -36 -18" stroke="#a06a45" stroke-width="19" fill="none" stroke-linecap="round"/>{moriche(-46, -42, .62, -20)}<ellipse cx="-38" cy="-24" rx="15" ry="12" fill="#a06a45"/><path d="M-50 -26 q8 -7 20 -1" stroke="#6a4028" stroke-width="3" fill="none"/></g></g>' if eat else ""))
    if eat: v = v.replace(f'<g id="{i}v-aR">', f'<g id="{i}v-aR" opacity="0">')
    cr += v
    fr = canalete(f"{i}pd", 112, -138, .72, -10) + ('<path d="M232 -170 L232 -40" stroke="#3a2414" stroke-width="7"/>' + LINT(p, 232, -110, .9, k) if lamp else "")
    return MV(i, curiara(f"{i}c", p, cr, L, tint, fr))
def GCAN(i, p, who, L=260, tint=None, lamp=True, k=0, state="scared"):
    """curiara con vecinos: who = [(k, x, escala, cara)]; farolito en la proa. ids {i}c, {i}w{n}, {i}pd"""
    cr = "".join(VEC(f"{i}w{n}", p, x, 62, q, kk, fc, state) for n, (kk, x, q, fc) in enumerate(who))
    return MV(i, curiara(f"{i}c", p, cr, L, tint, canalete(f"{i}pd", -L*.52, -130, .68, 12))) , (L*.8, -96)

def CASA(p, x, y, s=1.0):
    """casa de la orilla (minihistoria), de noche: paredes de bahareque, techo de palma, puerta y ventana encendidas (.{p}-win)"""
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-250" y="-250" width="500" height="256" fill="#4a4a5e"/><rect x="-250" y="-250" width="500" height="30" fill="#000" opacity=".25"/>'
    g += f'<g class="{p}-win"><circle cx="0" cy="-110" r="330" fill="url(#{p}-lamp)" opacity=".6"/><rect x="-62" y="-190" width="124" height="196" fill="#ffc860"/><rect x="-206" y="-178" width="96" height="86" fill="#ffd77a"/><rect x="110" y="-178" width="96" height="86" fill="#ffd77a"/></g>'
    g += '<path d="M-158 -178 L-158 -92 M-206 -135 L-110 -135 M158 -178 L158 -92 M110 -135 L206 -135" stroke="#2a2430" stroke-width="6"/><rect x="-70" y="-196" width="12" height="204" fill="#2a2430"/><rect x="58" y="-196" width="12" height="204" fill="#2a2430"/>'
    g += '<path d="M-330 -224 L-190 -430 L190 -430 L330 -224 Q0 -200 -330 -224Z" fill="#33384e"/><path d="M-330 -224 Q0 -200 330 -224 L318 -204 Q0 -182 -318 -204Z" fill="#1c2034"/>' + "".join(f'<path d="M{-318 + k*36} -222 L{-182 + k*21} -424" stroke="#1c2034" stroke-width="4" opacity=".6"/>' for k in range(18))
    return g + '<path d="M-188 -428 L188 -428" stroke="#8aa4cc" stroke-width="4" opacity=".5"/></g>'
def EMERGE(p, k, x, yw, s, pal="ori_noche", h=420, glow="#ffcf7a"):
    """una palma de moriche que asoma del agua inundada (yw = línea de agua): se revela con ASOMA (grupo .{p}-em{k}, brillo .{p}-eg{k})"""
    return (glowc(p, x, round(yw - h*s*.8), round(300*s), glow, 0, 40 + k, f"eg{k}") + f'<g class="{p}-em{k}" opacity="0">' + PAL_MOR(p, x, yw + 40*s, s, pal, "mor", h, seed=k + 2)
            + f'<path d="M{x - 60*s:.0f} {yw + 40*s:.0f} q{30*s:.0f} -10 {60*s:.0f} 0 t{60*s:.0f} 0" stroke="{ORI[pal]["wave"]}" stroke-width="{max(3, 5*s):.1f}" fill="none" stroke-linecap="round" opacity=".8"/></g>')
def ASOMA(p, k, t, dur=.5): return FT(f".{p}-em{k}", {"opacity": 0, "y": 36}, {"opacity": 1, "y": 0, "duration": dur, "ease": "power2.out"}, round(t, 3)) + FT(f".{p}-eg{k}", {"opacity": 0}, {"opacity": .6, "duration": dur*.6, "ease": "power2.out"}, round(t, 3)) + TO(f".{p}-eg{k}", {"opacity": .22, "duration": .8}, round(t + dur, 3))
# =========================================================== AYUDANTES · EP. 24 (El Relámpago del Catatumbo, no terror, FHD)
# ---------------- paletas del lago (PAL = cielo; ORI = agua/orillas, para AGUA, PLAYA, MUELLE…)
def _pal(k, sky, tint, far, near, w, wave, rf, fog, rock=("#565a78", "#1c2238"), jg=("#101c30", "#33507a")):
    PAL[k] = dict(sky=sky, ground=near[0], tint=tint); ORI[k] = dict(far=far, dome=(far, near[1]), jg=jg, near=near, w=w, wave=wave, rf=rf, fog=fog, rock=rock); MORV[k] = (near[0], near[1])
_pal("cat_noche", ("#070a26", "#1c1c58", "#5a3d86"), "night", "#1b1a4a", ("#090c22", "#4a4a8c"), ("#060a20", "#3a2f6e"), "#c0b4f0", "#ffdcaa", "#8c7cc8")
_pal("cat_apag", ("#03050f", "#080d24", "#121a3a"), "night", "#0a0f26", ("#04060f", "#1e2a4e"), ("#03050e", "#101a36"), "#6a7cae", "#8a9ccc", "#3a4a78")
_pal("cat_tarde", ("#241a4c", "#8a3f6c", "#f59a5c"), "dusk", "#5a2f5e", ("#1c1230", "#a85a5a"), ("#1a1438", "#d87a5c"), "#ffd4b0", "#ffe6b8", "#f0a890")
_pal("cat_teal", ("#03101c", "#0a3046", "#2a6a72"), "night", "#0e3344", ("#04121a", "#2f6a70"), ("#03101a", "#1c5662"), "#a8e0e0", "#ffe6b0", "#6ab0b4")
_pal("cat_verde", ("#04140f", "#0f3a30", "#3f7a52"), "bosque", "#12382c", ("#04120c", "#2f6a46"), ("#04140f", "#1f5a46"), "#b8e8c0", "#e8ffa8", "#7ab08a", jg=("#0a2a1c", "#2f6a40"))
_pal("cat_rosa", ("#1c1444", "#7a3a72", "#f0956e"), "dusk", "#5a3568", ("#3a1f2c", "#c87a5a"), ("#241a44", "#c8708a"), "#ffd8d0", "#ffe6c0", "#f0b0a8")
_pal("cat_ambar", ("#160e2a", "#4c2440", "#b0603a"), "amber", "#3a1f38", ("#140a14", "#7a4630"), ("#120a1c", "#8a4a3a"), "#ffc890", "#ffe0a0", "#c88a68")
_pal("cat_seca", ("#b8742e", "#e6b060", "#fbe2a4"), None, "#c08a4a", ("#7a5228", "#e8c080"), ("#7a5a34", "#caa060"), "#fff0c8", "#fff6d8", "#f8e0b0", rock=("#a8804e", "#5a3f22"))
WARMC = "#ffd49a"; HOTC = "#fff3dc"          # luz del relámpago: durazno por fuera, crema por dentro
CUYO = "#d6ff72"; CUYO2 = "#f6ffc8"          # luz del cocuyo: verde lima

# ---------------- la nube del Catatumbo (un cúmulo enorme con el relámpago por dentro)
_NPUFF = [(-.40, .10, .15), (-.24, .13, .19), (-.05, .12, .21), (.15, .13, .20), (.33, .11, .17), (.45, .08, .11), (-.31, .33, .17), (-.13, .36, .21), (.08, .38, .22), (.26, .32, .18),
          (-.20, .57, .17), (-.02, .62, .20), (.17, .57, .17), (-.10, .80, .15), (.08, .84, .16), (.24, .74, .12), (-.30, .68, .10), (.0, .95, .10)]
def _bolt(x0, y0, x1, y1, seed, n=7, amp=.16):
    r = R(seed); L = math.hypot(x1 - x0, y1 - y0); pts = [(x0, y0)]
    for k in range(1, n): f = k / n; pts.append((x0 + (x1 - x0)*f + r.uniform(-1, 1)*L*amp, y0 + (y1 - y0)*f + r.uniform(-.4, .4)*L*amp*.5))
    pts.append((x1, y1)); d_ = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in pts); br = ""
    for q in (n // 3, n // 2 + 1):
        a, b = pts[q]; s_ = 1 if r.random() > .5 else -1; br += f"M{a:.0f} {b:.0f} l{s_*L*.1:.0f} {L*.09:.0f} l{s_*L*.05:.0f} {L*.1:.0f} l{s_*L*.09:.0f} {L*.05:.0f}"
    return d_, br
def NUBE(p, cx, cy, w, h, k=0, seed=3, lit=.22, cols=("#17153f", "#2a2560", "#4a3f88"), bolts=((-.16, .52, -.3, .16), (.12, .7, .24, .3)), strike=None, hot=((-.18, .34, .34), (.16, .55, .36)), warm=WARMC, op=1.0):
    """nube del Catatumbo: base plana en (cx,cy), ancho w, alto h. Capas: silueta (cols[0]) con volumen, luz interior `.{p}-nl{k}` (opacidad inicial = lit) recortada a la nube,
    rayos finos `.{p}-nb{k}` (opacity 0) y, si strike=(x0,y0,x1,y1) en coordenadas de escena, un rayo que baja al agua. Enciéndela con DESTELLO(p, k, [t…])."""
    r = R(seed); P = [(cx + (a + r.uniform(-.02, .02))*w, cy - (b + r.uniform(-.015, .015))*h, q*min(w, h*1.05)*r.uniform(.92, 1.08)) for a, b, q in _NPUFF]
    cid = f"{p}-nc{k}"; g = f'<g class="{p}-nu{k}" opacity="{op}"><defs><clipPath id="{cid}">' + "".join(f'<circle cx="{a:.0f}" cy="{b:.0f}" r="{q:.0f}"/>' for a, b, q in P) + f'<rect x="{cx - w*.46:.0f}" y="{cy - h*.12:.0f}" width="{w*.93:.0f}" height="{h*.12:.0f}" rx="{h*.05:.0f}"/></clipPath>'
    g += f'<radialGradient id="{cid}v" cx=".36" cy=".26" r=".8"><stop offset="0" stop-color="{cols[2]}"/><stop offset=".55" stop-color="{cols[1]}" stop-opacity=".75"/><stop offset="1" stop-color="{cols[0]}" stop-opacity="0"/></radialGradient>'
    g += f'<radialGradient id="{cid}h"><stop offset="0" stop-color="{HOTC}"/><stop offset=".28" stop-color="{warm}" stop-opacity=".95"/><stop offset=".68" stop-color="#ff8f7a" stop-opacity=".34"/><stop offset="1" stop-color="#b060c0" stop-opacity="0"/></radialGradient>'
    g += f'<linearGradient id="{cid}b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{cols[0]}" stop-opacity="0"/><stop offset="1" stop-color="{cols[0]}"/></linearGradient></defs>'
    g += f'<g clip-path="url(#{cid})"><rect x="{cx - w*.7:.0f}" y="{cy - h*1.2:.0f}" width="{w*1.4:.0f}" height="{h*1.25:.0f}" fill="{cols[0]}"/>'
    for a, b, q in sorted(P, key=lambda t: t[1]): g += f'<circle cx="{a:.0f}" cy="{b:.0f}" r="{q:.0f}" fill="url(#{cid}v)" opacity=".85"/>'
    g += f'<g class="{p}-nl{k}" opacity="{lit}">' + "".join(f'<circle cx="{cx + a*w:.0f}" cy="{cy - b*h:.0f}" r="{q*w:.0f}" fill="url(#{cid}h)"/>' for a, b, q in hot)
    for a, b, q in P[6:]: g += f'<path d="M{a - q*.86:.0f} {b - q*.42:.0f} A{q*.96:.0f} {q*.96:.0f} 0 0 1 {a + q*.5:.0f} {b - q*.8:.0f}" stroke="{HOTC}" stroke-width="{max(3, q*.05):.0f}" fill="none" opacity=".5" stroke-linecap="round"/>'
    g += '</g>'
    for j, (a, b, c, e) in enumerate(bolts):
        d_, br = _bolt(cx + a*w, cy - b*h, cx + c*w, cy - e*h, seed*7 + j)
        g += f'<g class="{p}-nb{k}" opacity="0"><path d="{d_}" stroke="{warm}" stroke-width="{max(8, w*.02):.0f}" fill="none" opacity=".45" stroke-linejoin="round" stroke-linecap="round"/><path d="{d_}" stroke="#fffdf4" stroke-width="{max(4, w*.0075):.1f}" fill="none" stroke-linejoin="round" stroke-linecap="round"/><path d="{br}" stroke="#fffdf4" stroke-width="{max(2.6, w*.0045):.1f}" fill="none" stroke-linejoin="round" stroke-linecap="round"/></g>'
    g += f'<rect x="{cx - w*.7:.0f}" y="{cy - h*.26:.0f}" width="{w*1.4:.0f}" height="{h*.27:.0f}" fill="url(#{cid}b)" opacity=".8"/></g>'
    if strike:
        d_, br = _bolt(*strike, seed*11 + 3, 9, .09)
        g += f'<g class="{p}-nb{k}" opacity="0"><path d="{d_}" stroke="{warm}" stroke-width="20" fill="none" opacity=".35" stroke-linejoin="round" stroke-linecap="round"/><path d="{d_}" stroke="#fffdf4" stroke-width="6.5" fill="none" stroke-linejoin="round" stroke-linecap="round"/><path d="{br}" stroke="#fffdf4" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>'
    return g + '</g>'

def RESPL(p, cx, y, w=700, h=620, k=0, col=WARMC, op0=.05, op=1.0):
    """el resplandor de la nube: halo en el cielo y estela temblorosa en el agua (`.{p}-nr{k}`, opacidad inicial op0); DESTELLO lo enciende a la vez"""
    g = f'<g class="{p}-nr{k}" opacity="{op0}">' + glowc(p, cx, y - 60, round(w*.95), col, .34*op, 60 + k*2, "rh")
    for q in range(13):
        f = q / 12; ww = w*(.62 - .34*f)*(1 if q % 2 else .72); g += f'<rect class="{p}-rw" x="{cx - ww/2 + (q % 3 - 1)*w*.03:.0f}" y="{y + 18 + f*h:.0f}" width="{ww:.0f}" height="{8 + 6*f:.0f}" rx="6" fill="{col}" opacity="{(.62 - .42*f)*op:.2f}"/>'
    return g + '</g>'

_DEST = []      # (instante absoluto, escena) de todos los destellos: la cola de build.py comprueba el espaciado entre escenas vecinas
def DESTELLO(p, k, times, lo=.22, hi=1.0, ref=True, lo_r=.05, echo=True, bolt=True, hold=.0):
    """relámpago SEGURO (sin riesgo para fotosensibles): la luz crece DENTRO de la nube, nunca a pantalla completa; cada destello = un pico y un eco suave.
    Regla dura: ≥ 1 s entre destellos (≤ 2 picos por segundo; el límite WCAG es 3). `times` relativos a la escena."""
    for a, b in zip(times, times[1:]):
        if b - a < 1.0 - 1e-6: raise ValueError(f"{p}: destellos a {b - a:.2f} s (mínimo 1 s)")
    js = ""; _DEST.extend((round(ST[p] + t, 2), p) for t in times if p in ST)
    for t in times:
        for cls, base, top in ((f".{p}-nl{k}", lo, hi),) + (((f".{p}-nr{k}", lo_r, .95*hi),) if ref else ()):
            js += TO(cls, {"opacity": top, "duration": .12, "ease": "power2.out"}, round(t, 3))
            if echo: js += TO(cls, {"opacity": base + (top - base)*.42, "duration": .22, "ease": "sine.inOut"}, round(t + .14 + hold, 3)) + TO(cls, {"opacity": base + (top - base)*.74, "duration": .12, "ease": "sine.out"}, round(t + .38 + hold, 3))
            js += TO(cls, {"opacity": base, "duration": .46, "ease": "power1.out"}, round(t + (.52 if echo else .16) + hold, 3))
        if bolt: js += TO(f".{p}-nb{k}", {"opacity": 1, "duration": .05, "ease": "none"}, round(t + .03, 3)) + TO(f".{p}-nb{k}", {"opacity": 0, "duration": .38, "ease": "power1.in"}, round(t + .16 + hold, 3))
    return js

_SIERRA = [(0, .35), (90, .62), (190, .44), (300, .86), (400, .58), (520, .98), (640, .64), (740, .8), (860, .5), (960, .74), (1090, .4)]
def _sierra(p, y, h, col, hl, cls="sr", op=1.0, dx=0):
    pts = " L".join(f"{x + dx} {y - f*h:.0f}" for x, f in _SIERRA)
    return f'<g class="{p}-{cls}" opacity="{op}"><path d="M-60 {y + 30} L-60 {y - h*.3:.0f} L{pts} L1150 {y - h*.3:.0f} L1150 {y + 30}Z" fill="{col}"/><path d="M-60 {y - h*.3:.0f} L{pts} L1150 {y - h*.3:.0f}" stroke="{hl}" stroke-width="3.5" fill="none" opacity=".4" stroke-linejoin="round"/></g>'

_LAGOPT = {}
def LAGO(p, pal="cat_noche", hz=1180, seed=3, cloud=(540, 1150, 760, 640), lit=.22, strike=None, sierra=70, stars_n=110, moon_xy=None, sun_xy=None, k=0, water=True, fogs=True, ref=None, bolts=None, cols=None, cop=1.0, nk=None):
    """el sur del lago de Maracaibo: cielo, estrellas, la nube del Catatumbo sobre el horizonte, la sierra de Perijá muy baja, agua con ondas y la estela del relámpago. cloud=None: cielo vacío."""
    c = ORI[pal]; _LAGOPT[p] = dict(cloud=bool(cloud), water=water, fogs=fogs, sierra=bool(sierra), stars=bool(stars_n))
    s = defs(p, pal) + sky(p, pal) + (stars(p, seed, stars_n, hz - 220) if stars_n else "")
    if sun_xy: s += sun(p, *sun_xy)
    if moon_xy: s += moon(p, *moon_xy)
    s += wisps(p, seed + 9, [300, 520, 700], c["fog"], .14)
    if cloud:
        kw = dict(seed=seed, lit=lit, strike=strike, op=cop)
        if bolts is not None: kw["bolts"] = bolts
        if cols: kw["cols"] = cols
        kw.update(nk or {})
        s += NUBE(p, *cloud, k, **kw)
    if sierra: s += _sierra(p, hz + 6, sierra, c["far"], c["near"][1])
    if water: s += river(p, hz + 4, c["w"][0], c["w"][1], None, 200, c["rf"], c["wave"]) + f'<rect x="0" y="{hz + 2}" width="1080" height="4" fill="{c["wave"]}" opacity=".35"/>'
    if cloud and water: s += RESPL(p, cloud[0], hz + 8, (ref or cloud[2]*.9), 560, k)
    if fogs: s += fog(p, [hz + 4, hz + 80], .14, c["fog"])
    return s
def LAGOJS(p, d, par=8):
    o = _LAGOPT.get(p, {}); js = FT(f".{p}-wisp", {"x": -50}, {"x": 50, "duration": d, "ease": "none"}, 0)
    if o.get("cloud"): js += FT(f".{p}-nu0", {"x": -par}, {"x": par, "duration": d, "ease": "none"}, 0)
    if o.get("water"): js += FT(f".{p}-waves", {"x": -34}, {"x": 34, "duration": d, "ease": "sine.inOut"}, 0) + (FT(f".{p}-rw", {"x": -9}, {"x": 9, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .8)), "stagger": .06}, 0) if o.get("cloud") else "")
    if o.get("fogs"): js += FOG(p, 130)
    if o.get("stars"): js += FT(f".{p}-star:nth-child(3n)", {"opacity": .25}, {"opacity": .95, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.1)), "stagger": .05}, 0)
    return js

# ---------------- los palafitos (casas sobre el agua)
PCOL = [("#c8604a", "#8a3a34"), ("#4f9aa8", "#2f6070"), ("#d8a04a", "#96672c"), ("#7a8ac8", "#4a5690"), ("#6aa878", "#3c6e4c")]
def PALAF(p, x, y, s=1.0, k=0, lit=True, roof=("#8a7a78", "#584c54"), flip=1, porch=True, tint=None, win="win", refl=True, hang=False, pal="cat_noche"):
    """palafito visto de frente: (x,y) = línea de agua bajo el centro. Pilotes, plataforma, tablas de color (k = 0..4), techo de zinc, puerta y ventana (`.{p}-win` = luz de adentro) y porche a un lado"""
    a, b = PCOL[k % 5]; f = f' filter="url(#{p}-t-{tint})"' if tint else ""; W, H = 300, 190; g = f'<g transform="translate({x},{y}) scale({s*flip},{s})"{f}>'
    if refl: g += f'<g opacity=".4"><path d="M-190 6 L250 6 L236 70 L-176 70Z" fill="#000" opacity=".4"/><path d="M-176 70 L236 70 L220 130 L-160 130Z" fill="#000" opacity=".2"/>' + "".join(f'<path d="M{-160 + q*24} {24 + q*13} q40 -7 80 0 t80 0 t80 0" stroke="{ORI[pal]["wave"]}" stroke-width="4" fill="none" opacity=".4"/>' for q in range(6)) + '</g>'
    for px in (-160, -84, 0, 84, 160, 236): g += f'<rect x="{px - 7}" y="-96" width="14" height="{112}" fill="#2c1e1a"/><rect x="{px - 7}" y="-96" width="5" height="112" fill="#6a4a38" opacity=".7"/>'
    g += '<path d="M-160 -50 L-84 -20 M0 -50 L84 -20 M84 -50 L0 -20" stroke="#2c1e1a" stroke-width="6"/>'
    g += f'<rect x="-186" y="-108" width="440" height="18" rx="4" fill="#5a3f30"/><rect x="-186" y="-108" width="440" height="6" fill="#a87a56"/>'
    g += f'<rect x="{-W//2}" y="{-108 - H}" width="{W}" height="{H}" fill="{a}"/>' + "".join(f'<path d="M{-W//2} {-108 - H + q*21} L{W//2} {-108 - H + q*21}" stroke="{b}" stroke-width="3.4" opacity=".75"/>' for q in range(1, 9)) + f'<rect x="{-W//2}" y="{-108 - H}" width="{W}" height="26" fill="#000" opacity=".28"/><rect x="60" y="{-108 - H}" width="90" height="{H}" fill="#000" opacity=".1"/>'
    li, dk = ("#ffd27a", "#fff0b8") if lit else ("#12122a", "#1c1c3a")
    g += f'<rect x="34" y="-252" width="76" height="144" fill="{b}"/><rect x="42" y="-244" width="60" height="136" fill="#12122a"/><rect x="-116" y="-248" width="104" height="82" fill="{b}"/><rect x="-108" y="-240" width="88" height="66" fill="#12122a"/>'
    g += f'<g class="{p}-{win}" opacity="{1 if lit else 0}"><circle cx="-10" cy="-190" r="250" fill="url(#{p}-lamp)" opacity=".5"/><rect x="42" y="-244" width="60" height="136" fill="#ffd27a"/><rect x="-108" y="-240" width="88" height="66" fill="#ffd27a"/><rect x="-108" y="-240" width="88" height="22" fill="#fff0b8" opacity=".7"/>'
    if refl: g += "".join(f'<rect x="{-86 + (q % 2)*14}" y="{16 + q*20}" width="{60 - q*5}" height="7" rx="3" fill="#ffd27a" opacity="{.6 - q*.09:.2f}"/><rect x="{52 - (q % 2)*10}" y="{16 + q*20}" width="{46 - q*4}" height="7" rx="3" fill="#ffd27a" opacity="{.6 - q*.09:.2f}"/>' for q in range(6))
    g += f'</g><path d="M-64 -240 L-64 -174 M-108 -207 L-20 -207" stroke="{b}" stroke-width="5"/>'
    g += f'<path d="M-186 -282 L-120 -372 L120 -372 L186 -282Z" fill="{roof[0]}"/>' + "".join(f'<path d="M{-170 + q*31} -284 L{-112 + q*20.6:.0f} -370" stroke="{roof[1]}" stroke-width="5"/>' for q in range(12)) + f'<path d="M-186 -282 L186 -282 L182 -270 L-182 -270Z" fill="{roof[1]}"/><path d="M-120 -372 L120 -372" stroke="#fff" stroke-opacity=".35" stroke-width="5"/>'
    if porch:
        g += '<rect x="238" y="-262" width="10" height="156" fill="#4a3428"/><path d="M160 -288 L262 -256 L262 -244 L150 -272Z" fill="' + roof[1] + '"/><path d="M160 -160 L248 -160 M160 -136 L248 -136" stroke="#6a4a38" stroke-width="7"/>'
        if hang: g += '<path d="M156 -230 Q200 -140 244 -230 L244 -220 Q200 -116 156 -220Z" fill="#e8b84a"/>'
    return g + '</g>'
def PASAR(p, x0, x1, y, s=1.0, tint=None):
    """pasarela de tablas sobre pilotes entre casas (planchada)"""
    f = f' filter="url(#{p}-t-{tint})"' if tint else ""; n = int((x1 - x0) / (90*s)); g = f'<g{f}>'
    for q in range(n + 1): g += f'<rect x="{x0 + q*(x1 - x0)/max(1, n) - 5*s:.0f}" y="{y - 96*s:.0f}" width="{10*s:.0f}" height="{110*s:.0f}" fill="#241814"/>'
    return g + f'<rect x="{x0}" y="{y - 106*s:.0f}" width="{x1 - x0}" height="{14*s:.0f}" fill="#5a3f30"/><rect x="{x0}" y="{y - 106*s:.0f}" width="{x1 - x0}" height="{5*s:.0f}" fill="#a87a56"/></g>'
def MUELLE(p, y, pal="cat_apag", h=520, col=("#4a3428", "#7a563e", "#1c120e"), edge=True):
    """el borde de la casa en primer plano: tablas en fuga (de y hacia abajo) y, debajo del borde, el agua. (y = canto lejano)"""
    g = f'<path d="M-60 {y} L1140 {y} L1300 {y + h} L-220 {y + h}Z" fill="{col[0]}"/>'
    for q in range(-9, 10): g += f'<path d="M{540 + q*66} {y} L{540 + q*66*2.0:.0f} {y + h}" stroke="{col[2]}" stroke-width="6" opacity=".7"/><path d="M{545 + q*66} {y} L{549 + q*66*2.0:.0f} {y + h}" stroke="{col[1]}" stroke-width="3" opacity=".5"/>'
    return g + f'<rect x="-60" y="{y - 6}" width="1200" height="14" fill="{col[1]}"/><rect x="-60" y="{y - 6}" width="1200" height="5" fill="#fff" opacity=".16"/>' + "".join(f'<circle cx="{120 + q*140}" cy="{y + 26}" r="4" fill="{col[2]}"/>' for q in range(7))

# ---------------- los cocuyos
def _cug(p, col=CUYO, core=CUYO2, k=0): return f'<radialGradient id="{p}-cu{k}"><stop offset="0" stop-color="{core}"/><stop offset=".22" stop-color="{col}" stop-opacity=".95"/><stop offset=".5" stop-color="{col}" stop-opacity=".28"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
def CUYOS(p, pts, cls="cu", groups=5, col=CUYO, core=CUYO2, k=0, op=1.0):
    """enjambre de puntos de luz: pts = [(x, y, r)] (r = radio del núcleo; el halo mide 4,2·r). Se reparten en `groups` grupos `.{p}-{cls}g0…` que titilan y derivan por separado (CUYJS)"""
    G = [[] for _ in range(groups)]
    pts = [(x, y, min(r_, 5.4) if 800 < y < 1060 else r_) for x, y, r_ in pts]      # en la franja de subtítulos, luces pequeñas (lint W8)
    for j, (x, y, r_) in enumerate(pts): G[j % groups].append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r_*4.2:.1f}" fill="url(#{p}-cu{k})"/><circle cx="{x:.0f}" cy="{y:.0f}" r="{r_*.8:.1f}" fill="{core}"/>')
    return f'<defs>{_cug(p, col, core, k)}</defs><g class="{p}-{cls}" opacity="{op}">' + "".join(f'<g class="{p}-{cls}g{q}">{"".join(v)}</g>' for q, v in enumerate(G)) + '</g>'
def CUYJS(p, d, cls="cu", groups=5, lo=.35, amp=10, per=.9):
    js = ""
    for q in range(groups):
        pr = per * (1 + .17*q); js += FT(f".{p}-{cls}g{q}", {"opacity": lo if q % 2 else 1}, {"opacity": 1 if q % 2 else lo, "duration": pr, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / pr))}, 0)
        js += FT(f".{p}-{cls}g{q}", {"x": -amp*(1 - q*.3), "y": amp*(.6 - q*.3)}, {"x": amp*(1 - q*.35), "y": -amp*(1 - q*.25), "duration": d, "ease": "sine.inOut"}, 0)
    return js
def P_RECT(n, x0, x1, y0, y1, seed=1, r=(2.4, 5.2)): q = R(seed); return [(q.uniform(x0, x1), q.uniform(y0, y1), q.uniform(*r)) for _ in range(n)]
def P_NUBE(n, cx, cy, w, h, seed=1, r=(3, 7)):
    """puntos dentro de la silueta de NUBE (la nube hecha de cocuyos)"""
    q = R(seed); out = []
    while len(out) < n:
        a, b, z = q.choice(_NPUFF); t = q.uniform(0, 6.283); m = z*min(w, h*1.05)*math.sqrt(q.random()); out.append((cx + a*w + m*math.cos(t), min(cy, cy - b*h + m*math.sin(t)), q.uniform(*r)))
    return out
def P_LINEA(paths, step=20, seed=1, r=(3, 5.4), jit=5):
    """puntos a lo largo de polilíneas/curvas: paths = [[(x,y)…]…] (se suaviza con interpolación lineal densa)"""
    q = R(seed); out = []
    for P in paths:
        acc = 0.0
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            L = math.hypot(x1 - x0, y1 - y0); t = acc
            while t < L: f = t / L; out.append((x0 + (x1 - x0)*f + q.uniform(-jit, jit), y0 + (y1 - y0)*f + q.uniform(-jit, jit), q.uniform(*r))); t += step
            acc = t - L
    return out
def P_ESPIRAL(n, x0, y0, x1, y1, turns=2.2, w0=60, w1=360, seed=1, r=(2.6, 6.2), jit=26):
    """columna de luces que sube en espiral de (x0,y0) a (x1,y1), abriéndose de w0 a w1"""
    q = R(seed); out = []
    for k in range(n):
        f = (k + q.random()) / n; a = f*turns*6.283 + q.choice((0, 3.14)); w = w0 + (w1 - w0)*f
        out.append((x0 + (x1 - x0)*f + math.cos(a)*w*.5 + q.uniform(-jit, jit), y0 + (y1 - y0)*f + math.sin(a)*w*.13 + q.uniform(-jit, jit), q.uniform(*r)*(1.1 - .5*f)))
    return out

def COCUYO(i, p, x, y, s=1.0, rot=0, lit=1.0, glow_r=330):
    """el cocuyo de cerca, visto desde arriba (cabeza hacia arriba): cuerpo alargado pardo con estrías y las DOS luces verdes del tórax. ids {i} (mueve), {i}-gl (luces y halo), {i}-lg (patas), {i}-an (antenas). ≈ 300 px de alto a s=1"""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"><g class="{i}-hl">{glowc(p, 0, -76, glow_r, CUYO, .6, 70 + sum(map(ord, i)) % 25, "cg")}</g><ellipse cx="8" cy="20" rx="62" ry="150" fill="#000" opacity=".28"/><g id="{i}-lg" stroke="#2a1a12" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round">'
    for sx in (-1, 1): g += f'<path d="M{sx*40} -58 L{sx*82} -92 L{sx*98} -128"/><path d="M{sx*46} -4 L{sx*96} 2 L{sx*120} 34"/><path d="M{sx*44} 44 L{sx*88} 78 L{sx*98} 124"/>'
    g += f'</g><g id="{i}-an" stroke="#3a2418" stroke-width="6" fill="none" stroke-linecap="round"><path d="M-14 -146 Q-40 -172 -62 -170"/><path d="M14 -146 Q40 -172 62 -170"/></g>'
    g += '<ellipse cx="0" cy="-138" rx="25" ry="19" fill="#2a1a12"/><circle cx="-18" cy="-144" r="7" fill="#0c0806"/><circle cx="18" cy="-144" r="7" fill="#0c0806"/>'
    g += '<path d="M-36 -126 Q0 -142 36 -126 Q50 -98 52 -60 L38 -50 L-38 -50 L-52 -60 Q-50 -98 -36 -126Z" fill="#4a2f1e"/><path d="M-26 -118 Q0 -130 26 -118" stroke="#fff" stroke-opacity=".2" stroke-width="6" fill="none" stroke-linecap="round"/>'
    g += '<path d="M-46 -44 Q0 -54 46 -44 Q58 40 30 116 Q14 150 0 160 Q-14 150 -30 116 Q-58 40 -46 -44Z" fill="#5e3d26"/><path d="M0 -48 L0 158" stroke="#2a1a12" stroke-width="4"/>'
    for q in (-32, -20, -9, 9, 20, 32): g += f'<path d="M{q} -42 Q{q*1.15:.0f} 40 {q*.5:.0f} 124" stroke="#2a1a12" stroke-width="2.6" fill="none" opacity=".65"/>'
    g += '<path d="M-36 -34 Q-46 30 -26 92" stroke="#fff" stroke-opacity=".16" stroke-width="9" fill="none" stroke-linecap="round"/>'
    g += f'<g id="{i}-gl" opacity="{lit}">{glowc(p, -31, -78, 62, CUYO, .8, 20 + sum(map(ord, i)) % 9, "cg")}{glowc(p, 31, -78, 62, CUYO, .8, 20 + sum(map(ord, i)) % 9, "cg")}<path d="M-38 -48 Q0 -40 38 -48 L34 20 Q0 40 -34 20Z" fill="{CUYO}" opacity=".16"/>' + "".join(f'<ellipse cx="{sx*31}" cy="-78" rx="17" ry="21" fill="{CUYO}"/><ellipse cx="{sx*31}" cy="-80" rx="10" ry="13" fill="#fbffe0"/>' for sx in (-1, 1)) + '</g>'
    return g + '</g></g>'
def COCJS(i, d, per=.8, lo=.72): return FT(f".{i}-hl", {"opacity": lo}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0) + FT(f"#{i}-gl", {"opacity": lo}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0) + FT(f"#{i}-an", {"rotation": -4, "svgOrigin": "0 -140"}, {"rotation": 5, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .5))}, 0)

# ---------------- el frasco de la niña
_FJ = "M-62 -196 Q-84 -184 -84 -160 L-84 -20 Q-84 0 -62 0 L62 0 Q84 0 84 -20 L84 -160 Q84 -184 62 -196Z"
_FPOS = [(-42, -34, 20), (18, -24, -30), (48, -60, 60), (-14, -72, -60), (-52, -104, 10), (34, -112, -20), (0, -134, 40), (-34, -154, -40), (50, -154, 15), (6, -46, 80)]
def FRASCOC(i, p, x, y, s=1.0, n=9, lid=True, glow=1.0, k=0, bugs=True, rot=0, r_glow=360):
    """frasco de vidrio de boca ancha con cocuyos; (x,y) = base. ids {i}, {i}-gl (resplandor), {i}-lid (tapa); cada cocuyo `.{i}-ck` (luz) sobre su cuerpecito. 230 px de alto a s=1"""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"><g id="{i}-gl" opacity="{glow}">{glowc(p, 0, -96, r_glow, CUYO, .62, 40 + k, "fgl")}{glowc(p, 0, -96, 130, "#f4ffb0", .55, 41 + k, "fgl2")}</g><ellipse cx="0" cy="2" rx="86" ry="10" fill="#000" opacity=".35"/>'
    g += f'<path d="{_FJ}" fill="#dff4ff" opacity=".13"/><path d="M-70 -14 Q0 -30 70 -14 L66 -4 Q0 4 -66 -4Z" fill="#2c4a22"/><path d="M-30 -16 Q-6 -70 34 -92 M4 -58 Q-22 -84 -28 -110" stroke="#4a6a2c" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M34 -92 q22 -10 28 -30 q-26 0 -28 30Z M-28 -110 q-22 -6 -30 -24 q26 -4 30 24Z" fill="#4f8a3a"/>'
    if bugs:
        g += f'<defs>{_cug(p, k=80 + k)}</defs>'
        for a, b, q in _FPOS[:n]: g += f'<g transform="translate({a},{b}) rotate({q})"><ellipse cx="0" cy="3" rx="6.5" ry="15" fill="#3a2416"/><g class="{i}-ck"><circle cx="0" cy="-7" r="34" fill="url(#{p}-cu{80 + k})"/><circle cx="-4" cy="-7" r="4" fill="#fbffe0"/><circle cx="4" cy="-7" r="4" fill="#fbffe0"/></g></g>'
    g += f'<path d="{_FJ}" fill="none" stroke="#e6f6ff" stroke-width="5" opacity=".72"/><path d="M-66 -166 Q-72 -90 -66 -34" stroke="#fff" stroke-width="9" fill="none" opacity=".5" stroke-linecap="round"/><path d="M62 -150 L62 -110" stroke="#fff" stroke-width="5" opacity=".35" stroke-linecap="round"/><rect x="-60" y="-210" width="120" height="16" rx="6" fill="#dff4ff" opacity=".3"/><path d="M-60 -204 L60 -204" stroke="#fff" stroke-width="3" opacity=".6"/>'
    if lid: g += f'<g id="{i}-lid"><rect x="-68" y="-236" width="136" height="34" rx="7" fill="#9aa4b4"/><rect x="-68" y="-236" width="136" height="11" rx="5" fill="#dfe6f0"/>' + "".join(f'<path d="M{-58 + q*13} -224 L{-58 + q*13} -205" stroke="#5a6474" stroke-width="3"/>' for q in range(10)) + "".join(f'<ellipse cx="{-30 + q*20}" cy="-232" rx="4" ry="2" fill="#2a3040"/>' for q in range(4)) + '</g>'
    return g + '</g></g>'
def FRJS(i, d, lo=.45, per=.5): return FT(f".{i}-ck", {"opacity": lo}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per)), "stagger": .13}, 0) + FT(f"#{i}-gl", {"scale": .95, "transformOrigin": "50% 50%"}, {"scale": 1.06, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .9))}, 0)

def SOMBRA(p, cx, cy, r, op=.86, col="#02030c", mid=.45, cls="sb", k=0):
    """todo queda a oscuras menos el círculo de luz alrededor de (cx,cy): velo con un agujero suave (el frasco es la única luz)"""
    return f'<defs><radialGradient id="{p}-sb{k}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{r}"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{op*.32:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="{op}"/></radialGradient></defs><rect class="{p}-{cls}" x="-200" y="-200" width="1480" height="2320" fill="url(#{p}-sb{k})"/>'

# ---------------- los personajes (ropa sencilla de uso diario; sin adornos inventados)
def _VESTIDO(c, c2): return (f'<path d="M-34 -224 Q0 -238 34 -224 L40 -150 L66 -46 Q0 -26 -66 -46 L-40 -150Z" fill="{c}"/><path d="M16 -228 Q28 -228 34 -224 L40 -150 L66 -46 Q44 -38 26 -36 Q30 -130 16 -228Z" fill="#000" opacity=".12"/><path d="M-62 -62 Q0 -42 62 -62" stroke="{c2}" stroke-width="7" fill="none"/>'
                            f'<path d="M-38 -152 Q0 -142 38 -152" stroke="{c2}" stroke-width="7" fill="none"/><path d="M-20 -228 Q0 -210 20 -228" stroke="{c2}" stroke-width="5" fill="none"/><path d="M-16 -140 L-30 -44 M14 -140 L24 -42" stroke="#000" stroke-opacity=".12" stroke-width="4"/>')
NSK = "#b9805a"
def LUCIA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, jar=False, **kw):
    """la niña de los palafitos: dos trenzas y vestido amarillo. jar=True: abraza el frasco (ids {i}f)"""
    bx = _VESTIDO("#f0b83c", "#c8603a") + kw.pop("bext", ""); h = kw.pop("hold", "") or ""
    if jar: h += FRASCOC(f"{i}f", p, 0, -106, .56, 8, True, .5, kw.pop("jk", 0), r_glow=420) + f'<path d="M-44 -196 Q-70 -150 -46 -128 Q-20 -112 14 -120" stroke="{NSK}" stroke-width="19" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M44 -196 Q72 -160 52 -142 Q28 -128 -6 -142" stroke="{NSK}" stroke-width="19" fill="none" stroke-linecap="round" stroke-linejoin="round"/><circle cx="-43" cy="-200" r="14" fill="#f0b83c"/><circle cx="43" cy="-200" r="14" fill="#f0b83c"/>'
    g = person(i, p, x, y, s * .72, "kid", face, state, hat=False, skin=NSK, hair="#1c120e", shirt="#f0b83c", pants=NSK, skirt="#f0b83c", hairstyle="braid", kidk=True, flip=flip, tint=tint, bext=bx, hold=h or None, **kw)
    if jar: g = g.replace(f'<g id="{i}-aL">', f'<g id="{i}-aL" opacity="0">').replace(f'<g id="{i}-aR">', f'<g id="{i}-aR" opacity="0">')
    return g.replace("#e0457b", "#e85a4a")
def VECP(i, p, x, y, s=1.0, k=0, **kw): return VEC(i, p, x, y, s, k, **kw)
def BARI(i, p, x, y, s=1.0, woman=False, face="front", state="calm", tint=None, flip=1, old=False, **kw):
    """barí de hoy y de siempre: camisa de algodón lisa; ella, falda tejida color tierra"""
    h = "#d8d4cc" if old else "#15100c"
    if woman: return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#a46d49", hair=h, shirt="#dcc8a0", skirt="#8a4a34", hairstyle="long", tint=tint, flip=flip, old=old, **kw)
    return person(i, p, x, y, s, "man", face, state, hat=False, skin="#a9714c", hair=h, shirt="#cdb88c", pants="#5a4030", tint=tint, flip=flip, old=old, **kw)
def WAYUU(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, old=False, col="#c8402f", col2="#8e2a24", **kw):
    """mujer wayuu con su manta: vestido ancho y largo de un solo color, hasta los pies"""
    m = (f'<path d="M-36 -226 Q0 -240 36 -226 Q88 -196 98 -120 Q104 -60 98 -6 Q50 10 0 6 Q-50 10 -98 -6 Q-104 -60 -98 -120 Q-88 -196 -36 -226Z" fill="{col}"/><path d="M30 -228 Q88 -196 98 -120 Q104 -60 98 -6 Q74 4 52 6 Q66 -120 30 -228Z" fill="#000" opacity=".14"/>'
         f'<path d="M-24 -231 Q0 -204 24 -231" stroke="{col2}" stroke-width="9" fill="none"/><path d="M0 -212 L0 -150" stroke="{col2}" stroke-width="5"/><path d="M-97 -26 Q-50 -10 0 -14 Q50 -10 97 -26" stroke="{col2}" stroke-width="7" fill="none"/><path d="M-40 -190 Q-62 -100 -58 -12 M36 -190 Q46 -100 34 -10 M-6 -140 Q-14 -70 -12 -8" stroke="#000" stroke-opacity=".14" stroke-width="5" fill="none"/>')
    return person(i, p, x, y, s, "woman", face, state, hat=False, skin="#a8704a", hair="#d8d4cc" if old else "#15100c", shirt=col, skirt=col, hairstyle="long", tint=tint, flip=flip, old=old, bext=m, **kw)
def YUKPA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, woman=False, **kw):
    """yukpa de la sierra de Perijá: manta de algodón crudo con franja parda"""
    return person(i, p, x, y, s, "woman" if woman else "man", face, state, hat=False, skin="#a26a46", hair="#15100c", shirt="#e2d6b8", pants="#5a4a3a", skirt="#e2d6b8", poncho=("#e2d6b8", "#8a5a3a"), tint=tint, flip=flip, **kw)
def MARINO(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    return person(i, p, x, y, s, "man", face, state, hat=True, skin="#b07a55", hair="#1a1410", shirt="#e0e4e0", pants="#2f3f5a", scarf="#b8402c", mustache=True, tint=tint, flip=flip, **kw)

# ---------------- la casa comunal barí, el cardón, la piragua, la tierra seca, el globo, el cuaderno
def BOHIO(p, x, y, s=1.0, lit=True, col=("#6a5030", "#3c2c1a", "#c8a05a")):
    """casa comunal barí: techo de palma largo y ovalado que baja hasta el suelo; una puerta baja con luz adentro"""
    g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="6" rx="420" ry="24" fill="#000" opacity=".35"/><path d="M-410 0 C-390 -170 -260 -300 -120 -318 L120 -318 C260 -300 390 -170 410 0Z" fill="{col[0]}"/><path d="M120 -318 C260 -300 390 -170 410 0 L230 0 C220 -160 180 -270 120 -318Z" fill="{col[1]}" opacity=".55"/>'
    for q in range(-11, 12): g += f'<path d="M{q*11} -314 Q{q*28} -190 {q*36} -4" stroke="{col[1]}" stroke-width="5" fill="none" opacity=".6"/>'
    for yy, w in ((-236, 300), (-160, 352), (-84, 388)): g += f'<path d="M{-w} {yy + 34} Q0 {yy - 16} {w} {yy + 34}" stroke="{col[2]}" stroke-width="5" fill="none" opacity=".4"/>'
    g += f'<path d="M-120 -318 L120 -318" stroke="{col[2]}" stroke-width="12" stroke-linecap="round"/><path d="M-62 0 L-62 -86 Q0 -140 62 -86 L62 0Z" fill="#120b08"/>'
    if lit: g += f'<g class="{p}-win"><circle cx="0" cy="-50" r="230" fill="url(#{p}-lamp)" opacity=".7"/><path d="M-48 0 L-48 -78 Q0 -122 48 -78 L48 0Z" fill="#ffc860"/></g>'
    return g + '</g>'
def CARDON(x, y, s=1.0, col="#2c4a3a", hl="#7aa07a"):
    """cardón de La Guajira (cacto columnar con brazos)"""
    A = [("M0 0 L0 -330", 46), ("M0 -130 Q-90 -130 -90 -190 L-90 -270", 34), ("M0 -176 Q82 -176 82 -230 L82 -318", 34)]; g = f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="4" rx="70" ry="10" fill="#000" opacity=".3"/>'
    for d_, w in A: g += f'<path d="{d_}" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round"/><path d="{d_}" stroke="{hl}" stroke-width="4" fill="none" stroke-linecap="round" opacity=".5" transform="translate({-w*.22:.0f},0)"/><path d="{d_}" stroke="#000" stroke-width="4" fill="none" stroke-linecap="round" opacity=".25" transform="translate({w*.2:.0f},0)"/>'
    return g + '</g>'
def PIRAGUA(i, p, crew="", tint=None, lamp=True, sail=("#e8dcc0", "#b8a480"), k=0):
    """piragua de vela del lago, de lado, proa a la derecha; (0,0) = línea de flotación. ids {i}-rk (cabeceo), {i}-sail, `.{p}-{i}lt` (luz del farol)"""
    f = f' filter="url(#{p}-t-{tint})"' if tint else ""; g = f'<g{f}><g id="{i}-rk"><ellipse cx="0" cy="34" rx="330" ry="16" fill="#000" opacity=".3"/><rect x="-14" y="-600" width="18" height="590" rx="6" fill="#4a3222"/>'
    g += f'<g id="{i}-sail"><path d="M8 -590 Q214 -430 236 -92 Q120 -70 8 -84Z" fill="{sail[0]}"/><path d="M8 -590 Q150 -400 150 -84 Q90 -76 8 -84Z" fill="#fff" opacity=".18"/><path d="M8 -420 Q110 -400 178 -372 M8 -250 Q130 -232 222 -222" stroke="{sail[1]}" stroke-width="5" fill="none"/><path d="M-20 -540 Q-130 -360 -196 -76 L-20 -84Z" fill="{sail[0]}" opacity=".9"/><path d="M-20 -300 Q-90 -280 -136 -232" stroke="{sail[1]}" stroke-width="4" fill="none"/></g>'
    g += f'<path d="M-5 -600 L-300 -60 M-5 -600 L292 -66" stroke="#2a1c14" stroke-width="3.4"/>{crew}<path d="M-306 -66 Q-290 16 -200 34 L190 34 Q276 18 316 -84 Q170 -52 0 -52 Q-170 -50 -306 -66Z" fill="#5a3826"/><path d="M-306 -66 Q-170 -50 0 -52 Q170 -52 316 -84 L306 -62 Q170 -32 0 -32 Q-170 -30 -302 -46Z" fill="#a8764a"/><path d="M-286 -14 Q0 14 284 -26" stroke="#2a180c" stroke-width="4" fill="none" opacity=".5"/>'
    if lamp: g += f'<g transform="translate(286,-120)">{glowc(p, 0, 0, 240, "#ffbf5a", .8, 30 + k, i + "lt")}<path d="M0 -30 L0 -52 M-6 34 L-2 60" stroke="#2a1c14" stroke-width="5"/><rect x="-13" y="-28" width="26" height="46" rx="5" fill="#ffd98a"/><rect x="-17" y="-36" width="34" height="9" rx="3" fill="#2a1c14"/><rect x="-17" y="16" width="34" height="8" rx="3" fill="#2a1c14"/></g>'
    return g + '</g></g>'
def PIRJS(i, d, deg=2.2, per=1.7): return FT(f"#{i}-rk", {"rotation": -deg, "svgOrigin": "0 0"}, {"rotation": deg, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0) + FT(f"#{i}-sail", {"scaleX": .95, "svgOrigin": "-5 0"}, {"scaleX": 1.03, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / 1.1))}, 0)
def SEQUIA(p, y0=1180, seed=4, cols=("#c09258", "#a87a44", "#4a2e18", "#f0d098"), dens=9):
    """lecho seco y agrietado en perspectiva: placas de barro (celdas de Voronoi en planta, proyectadas) separadas por grietas que se abren hacia el primer plano"""
    from scipy.spatial import Voronoi
    r = R(seed); N, M = dens + 8, dens; pts = [((j + r.uniform(.12, .88) + (.5 if q % 2 else 0)) / N * 3.4 - 1.7, (q + r.uniform(.12, .88)) / M * 1.5 - .1) for q in range(M + 2) for j in range(N)]
    V = Voronoi(pts); H = 1960 - y0
    def pr(u, v): z = max(.0, min(1.35, v)); f = z*z*.72 + z*.28; return 540 + u*(300 + 860*f), y0 + H*f
    g = f'<rect x="-20" y="{y0}" width="1120" height="{H + 40}" fill="{cols[2]}"/>'
    for k, (u, v) in sorted(enumerate(pts), key=lambda t: t[1][1]):
        reg = V.regions[V.point_region[k]]
        if not reg or -1 in reg: continue
        P = [V.vertices[q] for q in reg]
        if any(abs(a) > 3 or b < -.4 or b > 2 for a, b in P): continue
        cu, cv = sum(a for a, _ in P)/len(P), sum(b for _, b in P)/len(P); m = .9 - .02*max(0, v)
        Q = [pr(cu + (a - cu)*m, cv + (b - cv)*m) for a, b in P]; d_ = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in Q) + "Z"; w = 4 + 10*max(0, min(1, v))
        c = cols[0] if r.random() > .4 else cols[1]; top = sorted(Q, key=lambda t: t[1])[:2]
        g += f'<path d="{d_}" fill="{cols[2]}" transform="translate(0,{w*.7:.0f})" opacity=".6"/><path d="{d_}" fill="{c}" stroke="{c}" stroke-width="{w:.0f}" stroke-linejoin="round"/><path d="M{top[0][0]:.0f} {top[0][1]:.0f} L{top[1][0]:.0f} {top[1][1]:.0f}" stroke="{cols[3]}" stroke-width="{w*.4:.1f}" opacity=".7" stroke-linecap="round"/>'
    return g
_AMER = ["M-190 -330 Q-120 -372 -40 -350 Q20 -340 30 -300 Q-4 -270 -30 -238 Q-60 -222 -72 -196 Q-104 -190 -118 -214 Q-150 -224 -166 -262Z", "M-96 -192 Q-66 -196 -58 -170 Q-44 -150 -26 -146 L-34 -134 Q-62 -140 -74 -158Z",
         "M-32 -140 Q10 -168 60 -150 Q90 -130 104 -100 Q164 -84 168 -40 Q150 6 118 40 Q104 92 62 116 Q44 160 24 196 Q12 240 20 262 Q-6 250 -14 206 Q-20 130 -14 78 Q-52 34 -62 -24 Q-62 -90 -32 -140Z"]
def GLOBOT(p, cx, cy, r=330, dots=26, seed=5):
    """la Tierra de noche con América de frente; destellos sueltos `.{p}-gd` y el del Catatumbo `.{p}-gm` en (gx,gy). -> (svg, (gx, gy)). El mapa gira con {p}-gl"""
    q = R(seed); k = r / 380; g = f'<defs><radialGradient id="{p}-gt" cx=".36" cy=".3" r=".85"><stop offset="0" stop-color="#3a6ab0"/><stop offset=".55" stop-color="#16356e"/><stop offset="1" stop-color="#050c24"/></radialGradient><radialGradient id="{p}-gsh" cx=".34" cy=".3" r=".78"><stop offset=".45" stop-color="#020614" stop-opacity="0"/><stop offset="1" stop-color="#020614" stop-opacity=".78"/></radialGradient><clipPath id="{p}-gcp"><circle cx="0" cy="0" r="{r}"/></clipPath></defs>'
    g += f'<g transform="translate({cx},{cy})">{glowc(p, 0, 0, round(r*1.5), "#6aa0ff", .5, 55, "ga")}<circle cx="0" cy="0" r="{r}" fill="url(#{p}-gt)"/><g clip-path="url(#{p}-gcp)"><g id="{p}-gl"><g transform="scale({k:.3f})">' + "".join(f'<path d="{d_}" fill="#2f6a5a" stroke="#8ad0b0" stroke-width="4" stroke-linejoin="round"/>' for d_ in _AMER)
    g += f'<path d="M330 -260 Q420 -240 400 -120 Q340 -80 330 20 Q360 120 420 160 L520 160 L520 -300Z" fill="#2f6a5a" opacity=".8"/></g>'
    pts = [(q.uniform(-.8, .8)*r, q.uniform(-.8, .8)*r) for _ in range(dots)]
    g += "".join(f'<circle class="{p}-gd" cx="{a:.0f}" cy="{b:.0f}" r="{q.uniform(4, 7):.1f}" fill="#ffe0a8" opacity=".2"/>' for a, b in pts if a*a + b*b < (.86*r)**2 and math.hypot(a - 8*k, b + 138*k) > 60)
    gx, gy = 6*k, -138*k; g += f'<g class="{p}-gm">{glowc(p, round(gx), round(gy), round(150*k), WARMC, .95, 56, "gmh")}<circle cx="{gx:.0f}" cy="{gy:.0f}" r="{15*k:.0f}" fill="#fffdf4"/></g></g><circle cx="0" cy="0" r="{r}" fill="url(#{p}-gsh)"/></g><circle cx="0" cy="0" r="{r}" fill="none" stroke="#a8d0ff" stroke-width="5" opacity=".55"/></g>'
    return g, (round(cx + gx), round(cy + gy))
def CUADERNO(p, cx, cy, s=1.0, rot=-4, cls="pa", n=23):
    """cuaderno abierto de quien midió el relámpago: rayitas de conteo de cinco en cinco (`.{p}-pa`, trazos ocultos que se dibujan) y el dibujo de la nube con su rayo"""
    g = f'<g transform="translate({cx},{cy}) rotate({rot}) scale({s})"><rect x="-430" y="-300" width="860" height="610" rx="16" fill="#4a2a1c"/><path d="M-410 -286 Q-200 -304 -4 -282 L-4 292 Q-200 274 -410 292Z" fill="#f2e6c8"/><path d="M410 -286 Q200 -304 4 -282 L4 292 Q200 274 410 292Z" fill="#ece0bf"/><path d="M-40 -286 Q-10 -290 -4 -282 L-4 292 Q-14 286 -40 284Z" fill="#000" opacity=".12"/>'
    for q in range(8): g += f'<path d="M-380 {-216 + q*60} Q-200 {-224 + q*60} -36 {-214 + q*60}" stroke="#9ab0c8" stroke-width="2.4" fill="none" opacity=".7"/>'
    tr = lambda d_, w=9: f'<path class="{p}-{cls}" d="{d_}" pathLength="1" stroke="#26304a" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/>'
    for q in range(n):
        gq, j = divmod(q, 5); x0 = -366 + (gq % 3)*114; y0 = -166 + (gq // 3)*150
        g += tr(f"M{x0 + j*17} {y0} l-3 -76") if j < 4 else tr(f"M{x0 - 14} {y0 - 14} L{x0 + 66} {y0 - 64}")
    g += '<path d="M120 -60 Q84 -70 96 -110 Q110 -146 152 -136 Q170 -190 226 -178 Q276 -196 300 -146 Q346 -146 344 -102 Q340 -62 300 -60Z" fill="#c8c0d8" stroke="#26304a" stroke-width="7" stroke-linejoin="round"/>' + tr("M224 -56 L196 14 L236 10 L204 92", 11) + '<path d="M70 176 q40 -16 80 0 t80 0 t80 0 t70 0 M90 214 q40 -16 80 0 t80 0 t80 0" stroke="#26304a" stroke-width="6" fill="none" stroke-linecap="round"/>'
    return g + '</g>'
def LAPIZ(i, x, y, s=1.0, rot=32): return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"><path d="M0 0 L-13 -36 L13 -36Z" fill="#f0d8a8"/><path d="M0 0 L-5 -14 L5 -14Z" fill="#26304a"/><rect x="-13" y="-300" width="26" height="266" fill="#e0a02c"/><rect x="-13" y="-300" width="9" height="266" fill="#fff" opacity=".25"/><rect x="-13" y="-322" width="26" height="24" fill="#b8c0cc"/><rect x="-12" y="-346" width="24" height="26" rx="6" fill="#d86a6a"/></g></g>'
def LUNAS(p, y=620, n=7, r=48, cls="lu", x0=110, x1=970):
    """fases de la luna en fila (`.{p}-{cls}`): el paso de las semanas"""
    g = ""
    for q in range(n):
        x = x0 + (x1 - x0)*q/(n - 1); f = q/(n - 1)*2 - 1; g += f'<g class="{p}-{cls}" opacity="0"><circle cx="{x:.0f}" cy="{y}" r="{r}" fill="#28305a"/>'
        w = r*(1 - 2*abs(f)); side = 0 if f < 0 else 1      # creciente a la derecha antes de la llena; a la izquierda después
        g += f'<path d="M{x:.0f} {y - r} A{r} {r} 0 0 {1 - side} {x:.0f} {y + r} A{max(1, abs(w)):.0f} {r} 0 0 {(1 - side) if w > 0 else side} {x:.0f} {y - r}Z" fill="#f2ecd8"/></g>'
    return g

def MANO_F(x, y, s=1.0, flip=1, skin=NSK, dk="#7a4c30", sleeve="#f0b83c", n=4):
    """mano que rodea el frasco: antebrazo que llega de fuera, palma detrás y cuatro dedos por delante (los dedos apuntan a +x)"""
    g = f'<g transform="translate({x},{y}) scale({s*flip},{s})"><path d="M-330 120 Q-190 90 -76 26 L-58 96 Q-170 190 -300 240Z" fill="{skin}"/><path d="M-400 130 L-262 76 L-226 218 L-380 290Z" fill="{sleeve}"/><path d="M-90 -40 Q-40 -76 0 -70 L10 90 Q-40 116 -86 90 Q-112 30 -90 -40Z" fill="{skin}"/>'
    for q in range(n): g += f'<rect x="-22" y="{-70 + q*40}" width="{104 - abs(q - 1.4)*14:.0f}" height="36" rx="18" fill="{skin}"/><path d="M4 {-36 + q*40} l{66 - abs(q - 1.4)*12:.0f} 0" stroke="{dk}" stroke-width="3.4" opacity=".45" stroke-linecap="round"/>'
    return g + '</g>'

def QUIETO(i, d, blink=(.9, 2.7), br=3):
    """respira y parpadea SIN balancear la cabeza: para figuras cuya cabeza lleva su propio giro (con VIVO los dos tweens de `-head` se pisan y la cabeza da un salto al terminar el segundo)"""
    return BLINK(i, [t for t in blink if t < d - .1]) + PBREATH(i, d, br, 1.4)
ALTO = ((-.12, .60, .34), (.14, .80, .30))      # luz en lo alto de la nube (queda por encima de la franja de subtítulos)
def PESCA(i, p, y0=62, tint="night", L=250):
    """pescador del lago en su curiara, de espaldas a cámara o de lado. ids {i}c casco, {i}m hombre, {i}pd canalete"""
    return MV(i, curiara(f"{i}c", p, VEC(f"{i}m", p, 0, y0, .95, 0, "side", "calm"), L, tint, canalete(f"{i}pd", 78, -130, .72, 12)))
def PESJS(i, d): return ROCK(f"{i}c", d, 1.6) + REMAR(f"{i}pd", d, -12, 14, 1.5) + BOGA(f"{i}m", d, -56, -38, 1.5, 3)
# =========================================================== ESCENAS 1–13 · el gancho, el Catatumbo, el silencio y los barí
def _PUEBLO(p, pal="cat_noche", lit=True, y=1480):
    """el caserío del gancho: dos palafitos y su pasarela (mismo encuadre en s01 y s03)"""
    return PASAR(p, 430, 660, y + 6, .9) + PALAF(p, 250, y, 1.02, 0, lit, pal=pal) + PALAF(p, 846, y + 26, 1.12, 1, lit, flip=-1, pal=pal, hang=True)

# ---------------------------------------------------------------- 1 · hay un relámpago (la nube se enciende por dentro y un rayo baja al agua)
def s01():
    p = "s01"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1240, 1, (560, 1215, 980, 900), .26, (500, 900, 540, 1242), nk=dict(hot=ALTO)) + scrim(p, 760, 1110, .4, "#0c0a28") + _PUEBLO(p) + PESCA(f"{p}k", p, tint=None)
    js = CAMAT(p, 540, 900, 1.0, 1.12, 540, 880, 540, 900) + LAGOJS(p, d) + DESTELLO(p, 0, [.22, 1.24], .26) + MOVE(f"{p}k", 520, 570, 0, d, 1690, 1686, .92, .92) + PESJS(f"{p}k", d)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 2 · que vuelve siempre al mismo lugar (el rayo cae otra vez en el mismo punto: ondas en el agua)
def s02():
    p = "s02"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1240, 1, (560, 1215, 980, 900), .3, (500, 900, 540, 1300), nk=dict(hot=ALTO, bolts=((-.2, .7, -.1, .4), (.1, .9, .26, .56), (-.05, .5, .06, .3)))) + RINGS_SVG(p, 540, 1320, 4, "#ffe6bc", "ring", 5) + glowc(p, 540, 1310, 210, WARMC, .3, 7, "pt")
    js = CAMAT(p, 540, 1080, 1.3, 1.5, 540, 1100, 540, 980) + LAGOJS(p, d) + DESTELLO(p, 0, [.74], .3) + RINGS_JS(p, 540, 1320, .1, 4, .42, 1.2, 5, .8, "ring", 1.5) + FT(f".{p}-pt", {"opacity": .2}, {"opacity": .9, "duration": .3, "ease": "power2.out", "yoyo": True, "repeat": 5}, .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 3 · y una vez… no volvió (el mismo lugar, a oscuras)
def s03():
    p = "s03"; d = DUR[p]
    s = LAGO(p, "cat_apag", 1240, 1, None, stars_n=70) + _PUEBLO(p, "cat_apag") + PESCA(f"{p}k", p, tint=None)
    s += f'<rect class="{p}-dk" width="1080" height="1920" fill="#02030c" opacity="0"/>'
    html, css = TITLE2(p, "UNA VEZ…", "NO VOLVIÓ", 300, 158, "#d8dcf4", "#ffcf6e"); t2 = T(p, 0, 12, -.08)
    js = CAMAT(p, 540, 900, 1.12, 1.0, 540, 900, 540, 900) + LAGOJS(p, d) + MOVE(f"{p}k", 570, 580, 0, d, 1690, 1688, .92, .92) + ROCK(f"{p}kc", d, 1.0) + FT(f"#{p}km-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -14, "duration": .7, "ease": "power2.out"}, .5)
    js += FT(f".{p}-win", {"opacity": 1}, {"opacity": .28, "duration": 1.3, "ease": "power1.inOut", "stagger": .3}, .7) + FT(f".{p}-dk", {"opacity": 0}, {"opacity": .38, "duration": 1.6, "ease": "sine.inOut"}, .5)
    js += TIN(f"#{p}-t", T(p, 0, 9, -.02), d - .62) + FT(f"#{p}-t .b", {"opacity": 0, "y": 22}, {"opacity": 1, "y": 0, "duration": .4, "ease": "power2.out"}, t2)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 4 · es el relámpago del Catatumbo (la boca del río, la nube y el nombre)
def s04():
    p = "s04"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1420, 4, (540, 1400, 940, 780), .3, (560, 1180, 520, 1424), 60) + COPAS_L(-60, 300, 1470, col="#0a0f26", seed=4, h=110) + COPAS_L(800, 1150, 1480, col="#0a0f26", seed=7, h=130)
    s += palma_moriche(p, 120, 1520, .95, "#070a1c", "#3a3a78", "mor", 560, 2) + palma_moriche(p, 1000, 1540, 1.05, "#070a1c", "#3a3a78", "mor", 560, 5) + PESCA(f"{p}k", p, tint=None) + scrim(p, 760, 1100, .3, "#0c0a28")
    html, css, jn = TITLE_ONE(p, "CATATUMBO", 296, 188, "#ffcf6e", .28, d - .62)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + LAGOJS(p, d) + DESTELLO(p, 0, [.16, 1.24], .3) + jn + MORJS(p, d) + MOVE(f"{p}k", 470, 540, 0, d, 1740, 1734, .8, .8) + PESJS(f"{p}k", d)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · al sur del lago de Maracaibo, en Venezuela (mapa: la cámara baja al sur del lago)
def s05():
    p = "s05"; d = DUR[p]
    m, (px, py) = mapa_ve(p, 640, 1330, 72, (-71.75, 9.05), land="#1d2a5e", rim="#8c9af0")
    s = defs(p, "cat_noche") + sky(p, "cat_noche") + stars(p, 5, 60, 760) + m + NUBE(p, round(px) - 20, round(py) + 112, 190, 124, 0, 5, .4)
    html, css, jn = NOMBRE(p, "LAGO DE MARACAIBO", 300, 92, "#ffcf6e", .28, d - .55)
    js = CAMAT(p, 540, 1240, 1.0, 1.6, px + 90, py + 20, 540, 1300, 0, d, "power2.inOut") + DESTELLO(p, 0, [.45, 1.6], .4, ref=False) + jn
    js += FT(f".{p}-pr", {"scale": .3, "opacity": 0, "transformOrigin": "50% 50%"}, {"scale": 4.2, "opacity": .8, "duration": 1.0, "ease": "power1.out", "stagger": .5, "immediateRender": False}, .4) + FT(f".{p}-pr", {"opacity": .8}, {"opacity": 0, "duration": .5, "stagger": .5, "ease": "power1.in", "immediateRender": False}, .95) + FT(f".{p}-star:nth-child(2n)", {"opacity": .3}, {"opacity": .9, "duration": 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · ningún otro lugar del planeta tiene tantos (la Tierra de noche)
def s06():
    p = "s06"; d = DUR[p]; g, (gx, gy) = GLOBOT(p, 540, 1400, 520)
    s = defs(p, "cat_apag") + sky(p, "cat_apag") + stars(p, 6, 170, 1300) + g + RINGS_SVG(p, gx, gy, 4, "#ffe0a8", "ring", 5)
    js = CAMAT(p, 540, 1320, 1.0, 1.22, gx, gy + 60, 540, 1300, 0, d, "sine.inOut") + FT(f".{p}-gd", {"opacity": .1}, {"opacity": .95, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": 5, "stagger": .11}, 0) + FT(f".{p}-gm", {"opacity": .4}, {"opacity": 1, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .55))}, 0)
    js += RINGS_JS(p, gx, gy, T(p, 1, 18, -.3), 4, .4, 1.3, 6, .8) + FT(f"#{p}-gl", {"x": -26}, {"x": 10, "duration": d, "ease": "none"}, 0) + FT(f".{p}-star:nth-child(3n)", {"opacity": .25}, {"opacity": .95, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · de lejos se ve, pero no se oye (padre e hija en la orilla; él pone la mano en la oreja)
def s07():
    p = "s07"; d = DUR[p]
    s = LAGO(p, "cat_tarde", 1210, 7, (770, 1200, 420, 330), .35, None, 50, stars_n=40, ref=420) + scrim(p, 740, 1110, .3, "#2a1438") + PLAYA(p, 1560, "cat_tarde", 7, 0) + PAL_MOR(p, 96, 1620, 1.15, "cat_tarde", fruta=False)
    s += VEC(f"{p}a", p, 400, 1730, 1.5, 0, "front", "calm", tint="dusk", hold=None) + VEC(f"{p}b", p, 650, 1750, 1.7, 4, "front", "surprised", tint="dusk")
    js = CAM(p, 1.0, 1.09, 0, -20, 0, -20) + LAGOJS(p, d) + DESTELLO(p, 0, [.35, 1.5], .35) + VIVO(f"{p}a", d, 1.4, 2.4, (1.1,)) + VIVO(f"{p}b", d, 1.8, 2.0, (.8, 2.0)) + MORJS(p, d) + SWAY(f".{p}-gr", 1.5, d, "540 1935")
    js += FT(f"#{p}b-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -112, "duration": .45, "ease": "back.out(1.6)"}, .3) + "".join(FT(f"#{p}a-{a}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": r_, "duration": .45, "ease": "back.out(1.6)"}, T(p, 2, 4, -.1)) for a, r_ in (("aL", 64), ("aR", -64))) + FT(f"#{p}a-head", {"y": 0}, {"y": 4, "duration": .4}, T(p, 2, 5))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · el cielo parpadea… en silencio (agua quieta; una garza duerme en un pilote)
def s08():
    p = "s08"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1330, 8, (600, 1310, 860, 640), .24, None, 50, nk=dict(hot=((-.2, .3, .3), (.18, .2, .28)))) + scrim(p, 740, 1100, .3, "#0c0a28")
    s += f'<g>{"".join(f"""<rect x="{x}" y="{y}" width="26" height="420" rx="8" fill="#140f1c"/><rect x="{x}" y="{y}" width="8" height="420" rx="4" fill="#5a4a6a" opacity=".6"/>""" for x, y in ((186, 1560), (300, 1610), (96, 1640)))}</g>' + egret(p, 206, 1562, 1.25)
    html, css, jn = TITLE_ONE(p, "EN SILENCIO", 300, 156, "#f6f1de", T(p, 2, 11, -.12), d - .46)
    js = CAM(p, 1.0, 1.08, 0, 14, 0, -10) + LAGOJS(p, d) + DESTELLO(p, 0, [T(p, 2, 10, .05), T(p, 2, 12, 0)], .24, .9) + EGRET(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 9 · mucho antes de que alguien lo midiera (el cuaderno de conteo)
def s09():
    p = "s09"; d = DUR[p]
    s = defs(p, "interior") + '<rect width="1080" height="1920" fill="#3a2418"/>' + "".join(f'<path d="M-20 {y} L1100 {y + 8}" stroke="#24140c" stroke-width="7" opacity=".8"/><path d="M-20 {y + 7} L1100 {y + 15}" stroke="#6a4630" stroke-width="3" opacity=".4"/>' for y in range(60, 1920, 190))
    s += f'<rect class="{p}-wf" width="1080" height="1920" fill="{WARMC}" opacity="0"/>' + glowc(p, 860, 620, 640, "#ffbf6a", .6, 3, "lp") + CUADERNO(p, 540, 1440, 1.16) + f'<g class="{p}-lz">{LAPIZ(f"{p}l", 0, 0, 1.25, 30)}</g>'
    s += f'<g transform="translate(850,560)">{farol(p, 0, 0, 1.5, 6)}</g>' + scrim(p, 750, 1010, .35, "#1a0e08")
    n = 23; js = CAM(p, 1.06, 1.16, 0, -14, 0, -10) + FLK(f".{p}-lp", d, .45, .65, .14, 4) + FLK(f".{p}-fa", d, .7, 1.0, .13, 2) + FT(f".{p}-pa", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": .09, "ease": "none", "stagger": .062}, .05)
    pts = [(540 + (-366 + (k // 5 % 3)*114 + (k % 5)*17)*1.16, 1440 + (-190 + (k // 15)*150)*1.16) for k in range(0, n, 2)]
    js += FT(f".{p}-lz", {"x": pts[0][0], "y": pts[0][1]}, {"x": pts[1][0], "y": pts[1][1], "duration": .124, "ease": "none"}, .05) + "".join(TO(f".{p}-lz", {"x": a, "y": b, "duration": .124, "ease": "none"}, round(.05 + .124*(k + 1), 3)) for k, (a, b) in enumerate(pts[2:])) + TO(f".{p}-lz", {"x": 790, "y": 1450, "duration": .3, "ease": "power2.inOut"}, 1.45)
    js += FT(f"#{p}l", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 5, "duration": .062, "ease": "none", "yoyo": True, "repeat": 21}, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · los pueblos de esa tierra ya sabían contarlo (alrededor del fuego, con la nube al fondo)
def s10():
    p = "s10"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1220, 10, (560, 1195, 720, 760), .26, None, 80, nk=dict(hot=ALTO)) + scrim(p, 740, 1100, .3, "#0c0a28") + PLAYA(p, 1480, "cat_noche", 10, 0) + glowc(p, 540, 1690, 640, "#ff9a3a", .55, 3, "fg2")
    s += BARI(f"{p}a", p, 210, 1700, 1.4, old=True, tint=None) + WAYUU(f"{p}b", p, 868, 1720, 1.32, flip=-1) + YUKPA(f"{p}c", p, 690, 1660, 1.16, flip=-1, tint=None) + VEC(f"{p}n", p, 390, 1770, 1.5, 4, "front", "surprised")
    s += fogata(f"{p}f", p, 545, 1800, 1.15) + brasas(p, 8, 4, 440, 650, 1500, 1760)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + LAGOJS(p, d) + DESTELLO(p, 0, [.5, 1.9], .26, .9) + FLAMES(f"{p}f", d) + FLK(f".{p}-fg2", d, .4, .62, .13, 3) + EMBERS(p, d) + TALK(f"{p}a", d) + SWAY(f".{p}-gr", 1.5, d, "540 1935")
    js += "".join(VIVO(f"{p}{q}", d, 1.4, 2.0 + k*.3, (.7 + k*.4, 2.2 + k*.2)) for k, q in enumerate("abcn")) + FT(f"#{p}a-aR", {"rotation": -10, "svgOrigin": "0 0"}, {"rotation": -140, "duration": .7, "ease": "back.out(1.4)"}, .5) + FT(f"#{p}a-aL", {"rotation": 6, "svgOrigin": "0 0"}, {"rotation": 30, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 11 · dicen que, para los barí… (la casa comunal en el claro)
def _MONTEV(p, hz=1240, seed=11, cloud=(620, 1210, 700, 620), lit=.24, **k):
    return LAGO(p, "cat_verde", hz, seed, cloud, lit, None, 120, water=False, fogs=True, cols=("#0e2a2c", "#1f5048", "#4a8a68"), **k)
def s11():
    p = "s11"; d = DUR[p]
    s = _MONTEV(p, 1280, 11, (700, 1250, 640, 640), nk=dict(hot=ALTO)) + f'<rect y="1284" width="1080" height="660" fill="#0a2018"/>' + COPAS_L(-60, 1140, 1330, col="#0c2a1e", seed=3, h=120) + PLAYA(p, 1440, "cat_verde", 5, 0, sand="#14301f") + BOHIO(p, 640, 1540, 1.12) + scrim(p, 740, 1100, .3, "#04140f")
    s += BARI(f"{p}a", p, 160, 1740, 1.5) + BARI(f"{p}b", p, 430, 1764, 1.42, True) + helechos(p, 1950, 6, 12, "#061a10", "#2f6a40")
    html, css, jn = NOMBRE(p, "LOS BARÍ", 300, 150, "#d6ff8a", .16, d - .5)
    js = CAM(p, 1.0, 1.09, 0, -16, 0, -10) + LAGOJS(p, d) + DESTELLO(p, 0, [.4], .24, .8, ref=False) + VIVO(f"{p}a", d, 1.4, 2.0, (.9,)) + VIVO(f"{p}b", d, 1.6, 1.8, (1.2,)) + FLK(f".{p}-win", d, .75, 1.0, .16, 2) + SWAY(f".{p}-fern", 1.4, d, "540 1950") + SWAY(f".{p}-gr", 1.4, d, "540 1935") + jn
    js += "".join(FT(f"#{p}{q}-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": a, "duration": .5, "ease": "back.out(1.5)"}, t) for q, a, t in (("a", -146, .45), ))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 12 · no es una tormenta (la nube se deshace en puntos de luz)
def s12():
    p = "s12"; d = DUR[p]
    s = _MONTEV(p, 1420, 12, (540, 1390, 960, 940), .4, nk=dict(hot=ALTO)) + CUYOS(p, P_NUBE(420, 540, 1390, 960, 940, 12, (2.6, 6.4)), op=0) + f'<rect y="1424" width="1080" height="500" fill="#0a2018"/>' + COPAS_L(-60, 1140, 1500, col="#0c2a1e", seed=9, h=150) + COPAS_L(-60, 1140, 1640, col="#071a12", seed=5, h=170) + scrim(p, 740, 1090, .26, "#04140f")
    t0 = T(p, 4, 8, -.1); js = CAM(p, 1.0, 1.12, 0, 0, 0, -10) + LAGOJS(p, d) + DESTELLO(p, 0, [.1], .4, .9, ref=False) + CUYJS(p, d, amp=18, per=.5, lo=.55)
    js += FT(f".{p}-nu0", {"opacity": 1}, {"opacity": .1, "duration": .55, "ease": "power1.inOut"}, max(.05, t0 - .1)) + FT(f".{p}-cu", {"opacity": 0}, {"opacity": 1, "duration": .4, "ease": "power1.out"}, max(.05, t0 - .15))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · son cocuyos (de cerca, sobre la corteza)
def s13():
    p = "s13"; d = DUR[p]
    s = defs(p, "cat_verde") + '<rect width="1080" height="1920" fill="#0a1c14"/>' + CUYOS(p, P_RECT(34, 20, 1060, 560, 1880, 21, (4, 9)), "bk", 5, k=1, op=.45) + f'<g transform="translate(540,1430) rotate(-9)">' + tronco(0, -1900, 900, 520, "#2c2016", "#7a6a40", 6, True) + '</g>'
    s += COCUYO(f"{p}c", p, 0, 0, 1.0).join((f'<g id="{p}c-mv"><g id="{p}c-sc">', '</g></g>'))
    html, css, jn = TITLE_ONE(p, "COCUYOS", 296, 200, "#d6ff72", T(p, 4, 10, -.16), d - .45)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + MOVE(f"{p}c", 500, 560, 0, d, 1500, 1380, 2.3, 2.3) + FT(f"#{p}c", {"rotation": 10, "svgOrigin": "0 0"}, {"rotation": 22, "duration": d, "ease": "sine.inOut"}, 0) + COCJS(f"{p}c", d, .45, .45) + CUYJS(p, d, "bk", amp=26, per=.6) + jn
    js += FT(f"#{p}c-lg", {"rotation": -4, "svgOrigin": "0 0"}, {"rotation": 4, "duration": .16, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .16)}, 0)
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 14–29 · los cocuyos, las almas, el faro y la sequía de 2010
def _circ(cx, cy, rx, ry, a0=0, a1=360, n=26): return [(cx + rx*math.cos(math.radians(a0 + (a1 - a0)*k/n)), cy + ry*math.sin(math.radians(a0 + (a1 - a0)*k/n))) for k in range(n + 1)]
def _bz(*P, n=22): return [bez(*P, k/n) for k in range(n + 1)]
# ---------------------------------------------------------------- 14 · millones de cocuyos que se juntan cada noche (una columna de luz sale del monte)
def s14():
    p = "s14"; d = DUR[p]
    s = _MONTEV(p, 1500, 14, None) + '<rect y="1504" width="1080" height="440" fill="#0a2018"/>' + glowc(p, 540, 1480, 620, CUYO, .34, 4, "au") + COPAS_L(-60, 1140, 1560, col="#0c2a1e", seed=9, h=150)
    s += f'<g class="{p}-up">' + CUYOS(p, P_ESPIRAL(330, 540, 1600, 560, 180, 2.4, 110, 860, 14, (2.8, 7.4), 34), op=1) + '</g>' + f'<g class="{p}-u2">' + CUYOS(p, P_ESPIRAL(130, 540, 2100, 540, 900, 2.0, 200, 420, 15, (2.8, 6), 40), "cv", 4, k=1) + '</g>'
    s += COPAS_L(-60, 1140, 1700, col="#071a12", seed=5, h=150) + scrim(p, 740, 1090, .3, "#04140f") + BARI(f"{p}a", p, 420, 1800, 1.15, face="back") + BARI(f"{p}b", p, 600, 1806, 1.1, True, face="back") + helechos(p, 1960, 3, 12, "#061a10", "#2f6a40")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + LAGOJS(p, d) + CUYJS(p, d, amp=22, per=.7) + CUYJS(p, d, "cv", 4, amp=20, per=.6) + GLOWPULSE(f".{p}-au", d, .22, .5, .9) + SWAY(f".{p}-fern", 1.4, d, "540 1960")
    js += FT(f".{p}-up", {"y": 330, "opacity": .2}, {"y": -60, "opacity": 1, "duration": d, "ease": "power1.out"}, 0) + FT(f".{p}-u2", {"y": 300}, {"y": -520, "duration": d, "ease": "none"}, 0) + "".join(FT(f"#{p}{q}-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": r_, "duration": .8, "ease": "sine.inOut"}, .3) for q, r_ in (("a", 6), ("b", -7)))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · para honrar a los padres de la creación (dos figuras hechas de cocuyos sobre el monte)
def s15():
    p = "s15"; d = DUR[p]
    def fig(x, y, s_, lady):
        q = lambda a, b: (x + a*s_, y + b*s_); L = [[q(a, b) for a, b in _circ(0, 0, 62, 72)]]
        L += [[q(*t) for t in _bz((-26, 72), (-40, 110), (-130, 104), (-160, 190))], [q(*t) for t in _bz((26, 72), (40, 110), (130, 104), (160, 190))]]
        L += [[q(*t) for t in _bz((-160, 190), (-190, 380), (-210, 620), (-236, 860))], [q(*t) for t in _bz((160, 190), (190, 380), (210, 620), (236, 860))]]
        if lady: L += [[q(*t) for t in _bz((-60, -30), (-110, 60), (-104, 170), (-96, 260))], [q(*t) for t in _bz((60, -30), (110, 60), (104, 170), (96, 260))]]
        return L
    A, B = fig(372, 380, .98, False), fig(716, 424, .92, True)
    hands = [_bz((420, 640), (470, 720), (520, 760), (548, 772)), _bz((676, 650), (630, 730), (590, 764), (556, 772))]
    r = R(15); inside = [(372 + r.uniform(-1, 1)*(90 + .22*t), 540 + t, r.uniform(2, 3.8)) for t in (r.uniform(0, 640) for _ in range(90))] + [(716 + r.uniform(-1, 1)*(84 + .2*t), 580 + t, r.uniform(2, 3.8)) for t in (r.uniform(0, 600) for _ in range(90))]
    s = _MONTEV(p, 1380, 15, None) + glowc(p, 372, 620, 560, CUYO, .3, 4, "au") + glowc(p, 716, 660, 520, "#f0ffb0", .28, 5, "au") + CUYOS(p, inside, "cv", 4, k=1, op=.55) + CUYOS(p, P_LINEA(A + B + hands, 17, 15, (3.2, 6), 4))
    s += '<rect y="1384" width="1080" height="560" fill="#0a2018"/>' + _sierra(p, 1400, 190, "#0d2c22", "#4a8a60", "sr2") + COPAS_L(-60, 1140, 1500, col="#0c2a1e", seed=9, h=150) + COPAS_L(-60, 1140, 1660, col="#071a12", seed=5, h=170) + CUYOS(p, P_RECT(46, 20, 1060, 1360, 1860, 16, (3, 6)), "cw", 5, k=2) + scrim(p, 750, 1090, .34, "#04140f")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 20) + LAGOJS(p, d) + CUYJS(p, d, amp=7, lo=.62, per=.6) + CUYJS(p, d, "cv", 4, amp=10, per=.7) + CUYJS(p, d, "cw", 5, amp=24, per=.7) + GLOWPULSE(f".{p}-au", d, .2, .42, 1.0) + FT(f".{p}-cu", {"opacity": .1, "y": 40}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · uno solo apenas alumbra una hoja
def s16():
    p = "s16"; d = DUR[p]
    s = defs(p, "cat_verde") + '<rect width="1080" height="1920" fill="#0b2016"/>' + "".join(f'<g transform="translate({x},{y}) rotate({r_}) scale({q})"><path d="M0 0 Q-120 -150 0 -420 Q120 -150 0 0Z" fill="#12382a"/><path d="M0 0 L0 -400" stroke="#1f5a40" stroke-width="7"/></g>' for x, y, r_, q in ((120, 760, -30, 1.3), (900, 640, 24, 1.4), (980, 1800, 40, 1.5), (60, 1860, -46, 1.4), (520, 560, 6, 1.1)))
    lf = "M-470 60 Q-300 -290 60 -300 Q330 -290 500 -60 Q330 190 20 210 Q-290 220 -470 60Z"
    s += f'<g id="{p}-lf"><g transform="translate(540,1370)"><path d="M-470 60 Q-620 150 -760 170" stroke="#2a6a3a" stroke-width="26" fill="none" stroke-linecap="round"/><path d="{lf}" fill="#2f8a44"/><path d="M-470 60 Q-300 -290 60 -300 Q330 -290 500 -60 Q100 -110 -470 60Z" fill="#46a656"/><path d="M-470 60 Q20 -70 500 -60" stroke="#1f5a30" stroke-width="10" fill="none"/>' + "".join(f'<path d="M{a} {b} Q{a + 60} {b - 90} {a + 130} {c}" stroke="#1f5a30" stroke-width="5" fill="none" opacity=".7"/><path d="M{a} {b} Q{a + 70} {b + 60} {a + 150} {e}" stroke="#1f5a30" stroke-width="5" fill="none" opacity=".7"/>' for a, b, c, e in ((-330, 18, -206, 146), (-180, -14, -262, 180), (-20, -38, -274, 186), (140, -52, -244, 160))) + f'</g>{COCUYO(f"{p}c", p, 560, 1350, 1.05, 62, 1.0, 420)}</g>'
    s += SOMBRA(p, 580, 1340, 780, .95, "#020a07", .4)
    js = CAM(p, 1.0, 1.14, 0, 0, 0, -20) + COCJS(f"{p}c", d, .7, .55) + FT(f"#{p}-lf", {"rotation": -1.6, "svgOrigin": "-100 1540"}, {"rotation": 1.6, "duration": 1.4, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + PULSE(f".{p}-sb", d, .9, .7) + FT(f"#{p}c", {"rotation": -5, "svgOrigin": "0 0"}, {"rotation": 6, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · todos juntos encienden el cielo
def s17():
    p = "s17"; d = DUR[p]
    s = LAGO(p, "cat_verde", 1400, 17, (540, 1370, 1000, 900), .3, None, 130, stars_n=60, cols=("#12323a", "#2a5a5a", "#6aa07a"), nk=dict(hot=ALTO)) + CUYOS(p, P_NUBE(300, 540, 1370, 1000, 900, 17, (2.6, 6.4))) + CUYOS(p, P_RECT(120, 0, 1080, 560, 1460, 18, (2, 4.6)), "cv", 5, k=1)
    s += f'<g opacity=".5">{CUYOS(p, [(x, y, r_) for x, y, r_ in P_RECT(60, 160, 920, 1430, 1800, 19, (2, 4))], "cw", 4, k=2)}</g>' + scrim(p, 740, 1100, .34, "#04140f") + PALAF(p, 180, 1700, .8, 2, pal="cat_verde") + PALAF(p, 900, 1730, .86, 0, flip=-1, pal="cat_verde")
    html, css, jn = TITLE_ONE(p, "TODOS JUNTOS", 300, 148, "#d6ff8a", .16, d - .72)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + LAGOJS(p, d) + CUYJS(p, d, amp=16, per=.5) + CUYJS(p, d, "cv", 5, amp=26, per=.6) + CUYJS(p, d, "cw", 4, amp=8, per=.5) + DESTELLO(p, 0, [T(p, 6, 8, .0)], .3) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 18 · los wayuu (La Guajira, al anochecer)
def s18():
    p = "s18"; d = DUR[p]
    s = LAGO(p, "cat_rosa", 1250, 18, (790, 1236, 400, 320), .4, None, 40, water=False, stars_n=30) + '<rect y="1250" width="1080" height="700" fill="#8a4a44"/><path d="M-20 1320 Q300 1270 620 1330 T1100 1300 L1100 1960 L-20 1960Z" fill="#6a3438"/><path d="M-20 1560 Q360 1490 700 1570 T1100 1540 L1100 1960 L-20 1960Z" fill="#3f1f2a"/>' + CARDON(900, 1580, 1.15, "#1f2a30", "#c88a7a") + CARDON(740, 1420, .5, "#2a2a38", "#c88a7a")
    s += WAYUU(f"{p}a", p, 360, 1760, 1.95, tint="dusk")
    html, css, jn = NOMBRE(p, "LOS WAYUU", 300, 150, "#ffd9a0", .16, d - .5)
    js = CAM(p, 1.0, 1.07, 0, -12, 0, -10) + LAGOJS(p, d) + DESTELLO(p, 0, [.4], .4, ref=False) + VIVO(f"{p}a", d, 1.4, 1.4, (.8,)) + FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -104, "duration": .45, "ease": "back.out(1.5)"}, .18) + FT(f"#{p}a-hairb", {"x": 0}, {"x": 12, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 19 · y los yukpa lo cuentan de otra manera (la sierra de Perijá)
def s19():
    p = "s19"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1240, 19, (250, 1190, 520, 430), .3, None, 0, water=False, stars_n=90) + _sierra(p, 1300, 330, "#16204a", "#6a7ac8", "sa", dx=60) + _sierra(p, 1440, 290, "#0e1636", "#46569c", "sb", dx=-90) + scrim(p, 740, 1100, .26, "#0c0a28") + '<path d="M-20 1640 Q300 1500 640 1560 T1100 1500 L1100 1960 L-20 1960Z" fill="#0a1026"/><path d="M-20 1640 Q300 1500 640 1560 T1100 1500" stroke="#5a6ab0" stroke-width="6" fill="none" opacity=".6"/>'
    s += YUKPA(f"{p}a", p, 420, 1740, 1.55) + YUKPA(f"{p}b", p, 690, 1756, 1.48, woman=True)
    html, css, jn = NOMBRE(p, "LOS YUKPA", 300, 150, "#ffd9a0", .26, d - .6)
    js = CAM(p, 1.0, 1.08, 0, 14, 0, -10) + LAGOJS(p, d) + PAR(p, "sa", -10, 10, d) + PAR(p, "sb", 12, -12, d) + DESTELLO(p, 0, [.45], .3, ref=False) + VIVO(f"{p}a", d, 1.4, 2.0, (.7,)) + VIVO(f"{p}b", d, 1.6, 1.8, (1.3,)) + TALK(f"{p}a", d, .3) + jn
    js += FT(f"#{p}a-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 122, "duration": .55, "ease": "back.out(1.5)"}, .3) + FT(f"#{p}b-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 40, "duration": .5, "ease": "back.out(1.5)"}, .8)
    return wrap(p, s, js, html, css)

ALMA_C, ALMA_K = "#ffcf8a", "#fff8e6"
def P_ALMAS(n, x0, x1, y0, y1, seed, r=(7, 13)): return P_RECT(n, x0, x1, y0, y1, seed, r)
# ---------------------------------------------------------------- 20 · son las almas de los muertos (luces tibias que se levantan del agua)
def s20():
    p = "s20"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1240, 20, (540, 1215, 900, 700), .2, None, 60, nk=dict(hot=ALTO)) + f'<g class="{p}-up">' + CUYOS(p, P_ALMAS(30, 60, 1020, 1200, 1900, 20), "al", 5, ALMA_C, ALMA_K, 1) + CUYOS(p, P_ALMAS(22, 120, 960, 1500, 2200, 23, (9, 16)), "am", 4, ALMA_C, ALMA_K, 2) + '</g>' + scrim(p, 740, 1100, .3, "#0c0a28")
    s += "".join(f'<g class="{p}-rp"><ellipse cx="{x}" cy="{y}" rx="{w}" ry="{w*.2:.0f}" fill="none" stroke="{ALMA_C}" stroke-width="4" opacity=".5"/></g>' for x, y, w in ((230, 1640, 70), (720, 1560, 60), (500, 1760, 84), (890, 1720, 66)))
    html, css, jn = TITLE_ONE(p, "LAS ALMAS", 300, 176, "#ffd9a0", .28, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LAGOJS(p, d) + DESTELLO(p, 0, [.8], .2, .8) + CUYJS(p, d, "al", 5, amp=16, per=1.0, lo=.6) + CUYJS(p, d, "am", 4, amp=20, per=1.1, lo=.6) + FT(f".{p}-up", {"y": 120}, {"y": -260, "duration": d, "ease": "sine.out"}, 0) + jn
    js += FT(f".{p}-rp", {"opacity": 0, "scale": .5, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1.4, "duration": .8, "ease": "power1.out", "stagger": .16, "yoyo": True, "repeat": 1}, .1)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 21 · que siguen brillando (las luces entran en la nube)
def s21():
    p = "s21"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1420, 21, (540, 1390, 1020, 980), .3, None, 60, nk=dict(hot=ALTO, bolts=())) + CUYOS(p, P_NUBE(70, 540, 1390, 900, 900, 21, (6, 12)), "al", 5, ALMA_C, ALMA_K, 1) + f'<g class="{p}-up">' + CUYOS(p, P_ESPIRAL(26, 540, 1800, 540, 900, 1.2, 420, 200, 22, (7, 12), 30), "am", 4, ALMA_C, ALMA_K, 2) + '</g>' + scrim(p, 750, 1100, .34, "#0c0a28")
    js = CAM(p, 1.04, 1.16, 0, 0, 0, 0) + LAGOJS(p, d) + DESTELLO(p, 0, [.4], .3, .85, bolt=False) + CUYJS(p, d, "al", 5, amp=10, per=.7, lo=.5) + CUYJS(p, d, "am", 4, amp=14, per=.8, lo=.6) + FT(f".{p}-up", {"y": 160}, {"y": -320, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · unos ven gratitud (los barí, manos en alto bajo los cocuyos)
def s22():
    p = "s22"; d = DUR[p]
    s = _MONTEV(p, 1360, 22, None) + '<rect y="1364" width="1080" height="580" fill="#0a2018"/>' + COPAS_L(-60, 1140, 1430, col="#0c2a1e", seed=9, h=140) + PLAYA(p, 1640, "cat_verde", 5, 0, sand="#14301f") + glowc(p, 540, 620, 640, CUYO, .32, 4, "au") + CUYOS(p, P_RECT(130, 40, 1040, 240, 1000, 22, (3, 7.6))) + scrim(p, 750, 1090, .3, "#04140f")
    s += BARI(f"{p}a", p, 380, 1810, 2.0) + BARI(f"{p}b", p, 720, 1830, 1.92, True)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -20) + LAGOJS(p, d) + CUYJS(p, d, amp=26, per=.6) + GLOWPULSE(f".{p}-au", d, .2, .45, .8) + VIVO(f"{p}a", d, 1.2, 1.6, (1.1,)) + VIVO(f"{p}b", d, 1.4, 1.5, (.9,)) + SWAY(f".{p}-gr", 1.4, d, "540 1935") + FT(f".{p}-cu", {"y": -30}, {"y": 40, "duration": d, "ease": "sine.inOut"}, 0)
    js += "".join(FT(f"#{p}{q}-{a}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": r_, "duration": .6, "ease": "back.out(1.3)"}, .12 + .1*k) for k, q in enumerate("ab") for a, r_ in (("aL", 138), ("aR", -138)))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 23 · otros, a quienes ya se fueron (la abuela junto al chinchorro vacío, donde se posa una luz)
def CHINCHORRO(i, p, x, y, s=1.0, col="#c8604a", col2="#ffd9a0"):
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-330" y="-430" width="26" height="436" rx="8" fill="#2c1c18"/><rect x="304" y="-430" width="26" height="436" rx="8" fill="#2c1c18"/><path d="M-330 -430 L-330 6 M304 -430 L304 6" stroke="#7a5a48" stroke-width="6" opacity=".6"/><ellipse cx="0" cy="8" rx="260" ry="14" fill="#000" opacity=".3"/>'
    g += f'<g id="{i}"><path d="M-312 -392 L-232 -300 M308 -392 L232 -300" stroke="#e8d0a8" stroke-width="7"/><path d="M-240 -306 Q0 -30 240 -306 Q210 -250 170 -214 Q0 -80 -170 -214 Q-210 -250 -240 -306Z" fill="{col}"/><path d="M-240 -306 Q0 -100 240 -306 Q0 -30 -240 -306Z" fill="{col}" opacity=".75"/>' + "".join(f'<path d="M{-200 + q*36} {-262 + (1 - ((q - 5.5)/5.5)**2)*104:.0f} l0 46" stroke="{col2}" stroke-width="6" opacity=".8"/>' for q in range(12)) + f'<path d="M-240 -306 Q0 -30 240 -306" stroke="{col2}" stroke-width="6" fill="none" stroke-dasharray="4 14" stroke-linecap="round"/></g></g>'
    return g
def s23():
    p = "s23"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1210, 23, (760, 1190, 520, 420), .26, None, 50) + scrim(p, 740, 1100, .26, "#0c0a28") + MUELLE(p, 1600, h=360) + glowc(p, 640, 1430, 420, ALMA_C, .5, 5, "au") + CHINCHORRO(f"{p}h", p, 640, 1720, 1.15)
    s += f'<g class="{p}-lz">{glowc(p, 640, 1440, 170, ALMA_C, .95, 6, "lz2")}<circle cx="640" cy="1440" r="20" fill="{ALMA_K}"/></g>' + WAYUU(f"{p}a", p, 250, 1790, 1.72, old=True, col="#3a7a8a", col2="#245058")
    js = CAMAT(p, 540, 1200, 1.0, 1.14, 600, 1360, 560, 1240) + LAGOJS(p, d) + DESTELLO(p, 0, [1.35], .26, .8) + QUIETO(f"{p}a", d, (.9, 2.1)) + SWAY(f"#{p}h", 2.2, 1.3, "0 -420") + GLOWPULSE(f".{p}-au", d, .3, .6, .9) + GLOWPULSE(f".{p}-lz2", d, .6, 1.0, .7)
    js += FT(f".{p}-lz", {"y": -330, "x": 90, "opacity": 0}, {"y": 0, "x": 0, "opacity": 1, "duration": 1.1, "ease": "sine.inOut"}, .1) + FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -76, "duration": .8, "ease": "sine.inOut"}, .5) + FT(f"#{p}a-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 6, "duration": .8, "ease": "sine.inOut"}, .4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 24 · y los navegantes, perdidos en la noche (una piragua de vela entre la niebla)
def s24():
    p = "s24"; d = DUR[p]
    s = LAGO(p, "cat_teal", 1230, 24, None, stars_n=26, sierra=0) + MV(f"{p}k", PIRAGUA(f"{p}b", p, MARINO(f"{p}m", p, -196, 10, .72, "side"))) + AGUA(p, 1676, "cat_teal", amp=20, op=.96) + NIEBLAS(p, 6, 24, 1080, 1620, .34, "#7ab8bc") + scrim(p, 740, 1100, .24, "#021016")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LAGOJS(p, d) + AGUAJS(p, d, amp=80) + MOVE(f"{p}k", 500, 590, 0, d, 1650, 1642, .88, .88) + PIRJS(f"{p}b", d, 3.0, 1.2) + NIEBLASJS(p, d) + FLK(f".{p}-{p}blt", d, .6, .95, .15, 3) + BLINK(f"{p}m", [.9, 2.2])
    js += FT(f"#{p}m-head", {"rotation": -9, "svgOrigin": "0 40"}, {"rotation": 12, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, .2) + FT(f"#{p}m-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -138, "duration": .6, "ease": "back.out(1.4)"}, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · veían un camino (el relámpago tiende un sendero de luz hasta la proa)
def s25():
    p = "s25"; d = DUR[p]
    s = LAGO(p, "cat_teal", 1180, 25, (760, 1165, 560, 470), .3, None, 40, stars_n=60, cols=("#12243f", "#234a66", "#4a7f94"))
    W_ = "".join(f'<rect class="{p}-ph" x="{760 - 430*f - (40 + 210*f)/2:.0f}" y="{1196 + 440*f:.0f}" width="{40 + 210*f:.0f}" height="{9 + 13*f:.0f}" rx="8" fill="{WARMC}" opacity="0"/>' for f in (k/13 for k in range(14)))
    s += W_ + scrim(p, 740, 1090, .26, "#021016") + MV(f"{p}k", PIRAGUA(f"{p}b", p, MARINO(f"{p}m", p, -196, 10, .72, "side"))) + AGUA(p, 1790, "cat_teal", amp=16, op=.96)
    js = CAM(p, 1.0, 1.08, 0, -14, 0, -6) + LAGOJS(p, d) + AGUAJS(p, d, amp=60) + DESTELLO(p, 0, [.18], .3, hold=.1) + FT(f".{p}-ph", {"opacity": 0, "scaleX": .3, "transformOrigin": "50% 50%"}, {"opacity": .85, "scaleX": 1, "duration": .3, "ease": "power2.out", "stagger": .045}, .24) + MOVE(f"{p}k", 270, 320, 0, d, 1764, 1756, .82, .82) + PIRJS(f"{p}b", d, 2.0, 1.2)
    js += FT(f"#{p}m-aR", {"rotation": -20, "svgOrigin": "0 0"}, {"rotation": -112, "duration": .4, "ease": "back.out(1.6)"}, .4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 26 · lo llamaron el Faro de Maracaibo
def s26():
    p = "s26"; d = DUR[p]
    beam = lambda a, k: f'<g class="{p}-bm{k}"><path d="M0 0 L-1500 {-a} L-1500 {a}Z" fill="url(#{p}-bg)"/><path d="M0 0 L1500 {-a} L1500 {a}Z" fill="url(#{p}-bg)"/></g>'
    s = LAGO(p, "cat_teal", 1250, 26, (540, 1232, 700, 470), .4, None, 40, stars_n=80, cols=("#12243f", "#234a66", "#4a7f94"), nk=dict(hot=((-.1, .5, .36), (.12, .7, .3))))
    i0 = s.index(f'<g class="{p}-nu0"'); s = s[:i0] + f'<defs><radialGradient id="{p}-bg" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1200"><stop offset="0" stop-color="{HOTC}" stop-opacity=".6"/><stop offset="1" stop-color="{WARMC}" stop-opacity="0"/></radialGradient></defs><g transform="translate(540,960)">{beam(120, 0)}</g>' + s[i0:]
    s += scrim(p, 750, 1090, .3, "#021016") + MV(f"{p}k", PIRAGUA(f"{p}b", p, MARINO(f"{p}m", p, -196, 10, .72, "side"))) + AGUA(p, 1800, "cat_teal", amp=16, op=.96)
    html, css = TITLE2(p, "FARO DE", "MARACAIBO", 292, 150, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -6) + LAGOJS(p, d) + AGUAJS(p, d, amp=60) + DESTELLO(p, 0, [.35, 1.6], .4) + FT(f".{p}-bm0", {"rotation": -24, "svgOrigin": "0 0"}, {"rotation": 16, "duration": d, "ease": "sine.inOut"}, 0) + MOVE(f"{p}k", 260, 560, 0, d, 1772, 1758, .7, .7) + PIRJS(f"{p}b", d, 2.0, 1.2) + TIN(f"#{p}-t", .5, d - .62)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · pero en 2010, en plena sequía
def s27():
    p = "s27"; d = DUR[p]
    s = LAGO(p, "cat_seca", 1230, 27, None, stars_n=0, water=False, fogs=False, sierra=60, sun_xy=(880, 790, 84)) + rays(p, 880, 790, 7, "#fff3c9", .12, 80, 1800) + SEQUIA(p, 1230) + scrim(p, 740, 1120, .62, "#4a2a10") + scrim(p, 200, 540, .4, "#5a3210").replace(f"{p}-scr", f"{p}-scr2")
    s += f'<g transform="translate(330,1640) rotate(-9)">{curiara(f"{p}c", p, "", 300)}</g><path d="M860 1560 Q850 1400 880 1290 M872 1400 Q930 1350 960 1290 M866 1460 Q810 1410 790 1350 M930 1346 L980 1350" stroke="#4a2e18" stroke-width="20" fill="none" stroke-linecap="round"/><ellipse cx="870" cy="1566" rx="90" ry="12" fill="#000" opacity=".25"/>' + VEC(f"{p}m", p, 640, 1740, 1.4, 0, "front", "sad")
    s += "".join(f'<path class="{p}-ht" d="M{x} 1220 q18 -40 0 -80 t0 -80" stroke="#fff2c8" stroke-width="7" fill="none" opacity=".5" stroke-linecap="round"/>' for x in (140, 330, 520, 960))
    html, css, jn = TITLE_ONE(p, "2010", 292, 210, "#fff0c8", T(p, 10, 2, -.14), d - .5)
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -20) + LAGOJS(p, d) + FT(f".{p}-ht", {"y": 20, "opacity": 0}, {"y": -46, "opacity": .55, "duration": 1.1, "ease": "sine.inOut", "stagger": .2, "yoyo": True, "repeat": 1}, 0) + VIVO(f"{p}m", d, 1.4, 2.2, (.8, 2.0)) + FT(f"#{p}m-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 156, "duration": .7, "ease": "power2.out"}, .6) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 28 · el faro dejó de verse (la nube se borra; el marinero mira y no hay nada)
def s28():
    p = "s28"; d = DUR[p]
    s = LAGO(p, "cat_apag", 1230, 28, (560, 1212, 760, 620), .1, None, 50, stars_n=60, cols=("#0a0f26", "#141c40", "#2a3464"), nk=dict(hot=ALTO)) + MUELLE(p, 1580, h=380) + MARINO(f"{p}m", p, 380, 1800, 1.75, "back") + VEC(f"{p}n", p, 660, 1812, 1.95, 4, "back")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + LAGOJS(p, d) + FT(f".{p}-nu0", {"opacity": .9}, {"opacity": 0, "duration": 1.1, "ease": "sine.inOut"}, .35) + FT(f".{p}-nr0", {"opacity": .4}, {"opacity": 0, "duration": .7, "ease": "sine.out"}, .1) + FT(f".{p}-nl0", {"opacity": .75}, {"opacity": .03, "duration": .8, "ease": "sine.out"}, .1)
    js += FT(f"#{p}m-aR", {"rotation": -150, "svgOrigin": "0 0"}, {"rotation": -8, "duration": .7, "ease": "power1.inOut"}, .95) + PBREATH(f"{p}m", d, 4, 1.4) + FT(f"#{p}m-head", {"y": 0}, {"y": 9, "duration": .6, "ease": "sine.inOut"}, 1.0) + FT(f"#{p}n-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -14, "duration": .5, "ease": "sine.inOut"}, 1.1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 29 · pasaron semanas (las lunas pasan sobre el lago a oscuras)
def s29():
    p = "s29"; d = DUR[p]
    s = LAGO(p, "cat_apag", 1230, 29, None, stars_n=90, sierra=50) + LUNAS(p, 600, 7, 56) + PALAF(p, 760, 1560, 1.15, 3, True, pal="cat_apag") + PASAR(p, -20, 560, 1560, 1.1) + PESCA(f"{p}k", p, tint=None)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -6) + LAGOJS(p, d) + FT(f".{p}-lu", {"opacity": 0, "y": 26}, {"opacity": 1, "y": 0, "duration": .26, "ease": "power2.out", "stagger": .15}, .04) + FT(f".{p}-win", {"opacity": .9}, {"opacity": .3, "duration": .2, "ease": "none", "yoyo": True, "repeat": 5}, .1) + MOVE(f"{p}k", 330, 350, 0, d, 1770, 1766, .8, .8) + ROCK(f"{p}kc", d, 1.4, .8)
    return wrap(p, s, js)
# =========================================================== ESCENAS 30–39 · MINIHISTORIA: la niña del frasco
AMB_NU = dict(cols=("#4a2a3a", "#8a4a48", "#f0a868"))
def _CASAS(p, pal, y=1500, lit=True, ks=(0, 1, 2)): return PALAF(p, 150, y - 60, .7, ks[0], lit, pal=pal) + PASAR(p, 300, 780, y - 56, .7) + PALAF(p, 930, y - 50, .74, ks[1], lit, flip=-1, pal=pal) + (PALAF(p, 520, y + 130, 1.05, ks[2], lit, pal=pal, hang=True) if ks[2] is not None else "")
def CUARTO_P(p, amb="#ffb45a"):
    """la casa por dentro: tablas, ventana al lago ({p}-vn: cielo) y piso"""
    s = defs(p, "interior") + f'<rect width="1080" height="1920" fill="#4a2e2c"/>' + "".join(f'<rect x="{q*120}" y="0" width="114" height="1500" fill="{("#573633", "#523230", "#5b3a35")[q % 3]}"/><rect x="{q*120}" y="0" width="5" height="1500" fill="#7a5248" opacity=".5"/>' for q in range(9))
    s += '<path d="M0 1500 L1080 1500 L1080 1920 L0 1920Z" fill="#2e1c1a"/>' + "".join(f'<path d="M{540 + (q - 5)*110} 1500 L{540 + (q - 5)*210} 1920" stroke="#1c100f" stroke-width="6"/>' for q in range(11)) + '<rect x="0" y="1488" width="1080" height="16" fill="#7a5248"/>'
    return s
def VENTANA(p, x, y, w, h, cloud=True):
    g = f'<g><clipPath id="{p}-vc"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#{p}-vc)"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#141a4a"/>' + "".join(f'<circle cx="{x + 30 + (q*97) % (w - 40)}" cy="{y + 20 + (q*61) % (h*.5):.0f}" r="{2 + q % 2}" fill="#fff" opacity=".7"/>' for q in range(14))
    if cloud: g += NUBE(p, x + w*.5, y + h*.86, w*.86, h*.66, 0, 6, .3)
    return g + f'<rect x="{x}" y="{y + h*.84:.0f}" width="{w}" height="{h*.2:.0f}" fill="#2a3272"/></g><path d="M{x} {y} h{w} v{h} h{-w}Z M{x + w/2} {y} v{h}" fill="none" stroke="#2a1816" stroke-width="22"/><path d="M{x - 11} {y - 11} h{w + 22}" stroke="#8a6050" stroke-width="6"/><rect x="{x - 26}" y="{y + h}" width="{w + 52}" height="26" rx="6" fill="#6a4638"/></g>'

# ---------------------------------------------------------------- 30 · tarjeta MINIHISTORIA
def s30():
    p = "s30"; d = DUR[p]
    s = LAGO(p, "cat_ambar", 1330, 30, None, stars_n=50, sun_xy=None) + DARK(.12) + BADGE(p, 540, 480, .34) + _CASAS(p, "cat_ambar", 1560, ks=(0, 1, None)) + PESCA(f"{p}k", p, tint="sil") + CUYOS(p, P_RECT(26, 60, 1020, 1300, 1800, 30, (3, 6)))
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + LAGOJS(p, d) + CUYJS(p, d, amp=20, per=.6) + MOVE(f"{p}k", 500, 580, 0, d, 1740, 1736, .9, .9) + PESJS(f"{p}k", d)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 31 · en un pueblo de casas sobre el agua
def s31():
    p = "s31"; d = DUR[p]
    s = LAGO(p, "cat_ambar", 1210, 31, (690, 1195, 460, 380), .3, None, 50, stars_n=50, **AMB_NU) + scrim(p, 740, 1090, .4, "#2a1010") + _CASAS(p, "cat_ambar", 1470, ks=(2, 3, 0)) + LUCIA(f"{p}n", p, 676, 1504, .62) + PESCA(f"{p}k", p, tint=None)
    js = CAMAT(p, 540, 1300, 1.0, 1.16, 600, 1420, 540, 1300) + LAGOJS(p, d) + DESTELLO(p, 0, [.7], .28, .8, bolt=False) + MOVE(f"{p}k", 150, 260, 0, d, 1810, 1806, .95, .95) + PESJS(f"{p}k", d) + VIVO(f"{p}n", d, 1.4, 1.8, (1.2,)) + FT(f"#{p}n-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -150, "duration": .5, "ease": "back.out(1.5)"}, .9)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 32 · una niña guardaba cocuyos en un frasco
def s32():
    p = "s32"; d = DUR[p]
    s = LAGO(p, "cat_ambar", 1190, 32, (250, 1175, 420, 340), .26, None, 40, stars_n=40, **AMB_NU) + scrim(p, 740, 1090, .4, "#2a1010") + MUELLE(p, 1560, h=400) + PALAF(p, 940, 1580, 1.25, 1, True, pal="cat_ambar", refl=False, flip=-1)
    s += LUCIA(f"{p}n", p, 470, 1800, 2.25, state="calm") + FRASCOC(f"{p}f", p, 742, 1800, 1.25, 7, False, 1.0) + CUYOS(p, P_RECT(30, 60, 1020, 1120, 1640, 32, (3, 6.5)))
    s += f'<g class="{p}-uno">{glowc(p, 0, 0, 90, CUYO, .9, 9, "ug")}<circle r="9" fill="{CUYO2}"/></g>'
    js = CAMAT(p, 540, 1360, 1.0, 1.12, 590, 1440, 540, 1360) + LAGOJS(p, d) + CUYJS(p, d, amp=26, per=.6) + FRJS(f"{p}f", d) + QUIETO(f"{p}n", d, (.7, 2.0))
    js += FT(f".{p}-uno", {"x": 240, "y": 1180}, {"x": 470, "y": 1240, "duration": .7, "ease": "sine.inOut"}, 0) + TO(f".{p}-uno", {"x": 690, "y": 1320, "duration": .6, "ease": "sine.inOut"}, .7) + TO(f".{p}-uno", {"x": 742, "y": 1690, "duration": .5, "ease": "sine.in"}, 1.3)
    js += FT(f"#{p}n-aR", {"rotation": -20, "svgOrigin": "0 0"}, {"rotation": -128, "duration": .6, "ease": "power2.out"}, .3) + TO(f"#{p}n-aR", {"rotation": -52, "duration": .5, "ease": "sine.inOut"}, 1.35) + FT(f"#{p}n-head", {"rotation": -6, "svgOrigin": "0 40"}, {"rotation": 9, "duration": 1.4, "ease": "sine.inOut"}, .2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 33 · para no dormir a oscuras (el chinchorro y el frasco)
def s33():
    p = "s33"; d = DUR[p]
    s = CUARTO_P(p) + VENTANA(p, 330, 470, 420, 300) + scrim(p, 780, 1090, .3, "#1a0c0a")
    # la niña acostada: cabeza a la izquierda, manta en el chinchorro
    s += f'<g id="{p}-hm"><path d="M-40 1060 L150 1330 M1120 1060 L930 1330" stroke="#e8d0a8" stroke-width="12"/><path d="M130 1310 Q540 1720 950 1310 Q900 1480 760 1580 Q540 1690 320 1580 Q180 1480 130 1310Z" fill="#a84a3a"/>'
    s += f'<g transform="translate(330,1440) rotate(-62)">{LUCIA(f"{p}n", p, 0, 200, 1.55, state="calm")}</g>'
    s += f'<path d="M130 1310 Q200 1400 330 1480 Q560 1420 800 1420 Q900 1390 950 1310 Q910 1520 760 1610 Q540 1720 320 1610 Q170 1520 130 1310Z" fill="#c8604a"/><path d="M180 1430 Q540 1720 900 1430" stroke="#ffd9a0" stroke-width="9" fill="none" stroke-dasharray="5 18" stroke-linecap="round"/><path d="M230 1500 Q540 1760 850 1500" stroke="#f0b83c" stroke-width="12" fill="none" opacity=".8"/></g>'
    s += '<g><rect x="690" y="1700" width="300" height="24" rx="6" fill="#7a5240"/><rect x="716" y="1724" width="22" height="150" fill="#54362c"/><rect x="942" y="1724" width="22" height="150" fill="#54362c"/></g>' + FRASCOC(f"{p}f", p, 840, 1700, 1.05, 8, True, 1.0) + SOMBRA(p, 760, 1500, 1150, .72, "#0c0608", .5)
    js = CAM(p, 1.0, 1.07, 0, 0, 0, -10) + DESTELLO(p, 0, [.5], .3, .8, ref=False) + FRJS(f"{p}f", d) + FT(f"#{p}-hm", {"rotation": -1.6, "svgOrigin": "540 1000"}, {"rotation": 1.6, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0) + FT(f"#{p}n-eyes", {"scaleY": 1, "transformOrigin": "50% 50%"}, {"scaleY": .07, "duration": .3, "ease": "power1.inOut"}, .75)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · cuando el cielo se apagó
def s34():
    p = "s34"; d = DUR[p]
    s = LAGO(p, "cat_apag", 1210, 34, (560, 1195, 760, 640), .1, None, 40, stars_n=40, cols=("#0a0f26", "#141c40", "#2a3464"), nk=dict(hot=ALTO)) + _CASAS(p, "cat_apag", 1480, ks=(2, 3, 0))
    js = CAM(p, 1.0, 1.07, 0, 0, 0, -10) + LAGOJS(p, d) + FT(f".{p}-nl0", {"opacity": .85}, {"opacity": .02, "duration": .7, "ease": "sine.out"}, T(p, 12, 3, -.1)) + FT(f".{p}-nr0", {"opacity": .5}, {"opacity": 0, "duration": .6, "ease": "sine.out"}, T(p, 12, 3, -.1)) + FT(f".{p}-nu0", {"opacity": .95}, {"opacity": .12, "duration": .8, "ease": "sine.inOut"}, T(p, 12, 4, -.1))
    js += FT(f".{p}-win", {"opacity": 1}, {"opacity": .06, "duration": .3, "ease": "power1.in", "stagger": .1}, T(p, 12, 4, .05))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 35 · su frasco era la única luz
def s35():
    p = "s35"; d = DUR[p]
    s = LAGO(p, "cat_apag", 1210, 34, None, stars_n=50) + _CASAS(p, "cat_apag", 1480, False, ks=(2, 3, None)) + MUELLE(p, 1620, h=340) + LUCIA(f"{p}n", p, 540, 1840, 2.0, state="calm", jar=True) + SOMBRA(p, 540, 1560, 760, .9)
    js = CAMAT(p, 540, 1500, 1.0, 1.2, 540, 1520, 540, 1480) + LAGOJS(p, d) + FRJS(f"{p}nf", d) + VIVO(f"{p}n", d, 1.4, 1.8, (.8, 1.9)) + PULSE(f".{p}-sb", d, .88, .7)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · todos querían verlo (los vecinos se asoman)
def s36():
    p = "s36"; d = DUR[p]
    s = LAGO(p, "cat_apag", 1190, 34, None, stars_n=50) + _CASAS(p, "cat_apag", 1440, False, ks=(2, 3, None)) + MUELLE(p, 1500, h=460)
    s += VECP(f"{p}a", p, 180, 1700, 1.35, 0, face="front", state="surprised") + VECP(f"{p}b", p, 900, 1700, 1.32, 1, face="front", state="surprised", flip=-1) + VECP(f"{p}c", p, 340, 1790, 1.55, 4, face="front", state="surprised") + VECP(f"{p}e", p, 752, 1796, 1.4, 2, face="front", state="surprised", flip=-1)
    s += FRASCOC(f"{p}f", p, 546, 1800, 1.35, 9, True, 1.0) + SOMBRA(p, 546, 1600, 860, .88)
    js = CAMAT(p, 540, 1500, 1.0, 1.14, 546, 1600, 540, 1480) + LAGOJS(p, d) + FRJS(f"{p}f", d) + "".join(QUIETO(f"{p}{q}", d, (.5 + k*.22,)) for k, q in enumerate("abce"))
    js += "".join(FT(f"#{p}{q}-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": r_, "duration": .45, "ease": "back.out(1.4)"}, .15 + k*.1) for k, (q, r_) in enumerate((("a", 9), ("c", 11), ("e", -11), ("b", -9)))) + "".join(FT(f"#{p}{q}-{a}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": r_, "duration": .5, "ease": "back.out(1.4)"}, .3 + k*.12) for k, (q, a, r_) in enumerate((("c", "aR", -58), ("e", "aR", -58))))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · y ella lo abrazaba: «Son míos»
def s37():
    p = "s37"; d = DUR[p]
    s = LAGO(p, "cat_apag", 1190, 34, None, stars_n=50) + _CASAS(p, "cat_apag", 1440, False, ks=(2, 3, None)) + MUELLE(p, 1500, h=460) + VECP(f"{p}a", p, 120, 1700, 1.4, 0, face="front", state="sad") + VECP(f"{p}c", p, 950, 1720, 1.4, 1, face="front", state="sad", flip=-1)
    s += LUCIA(f"{p}n", p, 540, 1850, 2.7, state="angry", jar=True) + SOMBRA(p, 540, 1500, 800, .88)
    html, css, jn = TITLE_ONE(p, "SON MÍOS", 300, 180, "#d6ff8a", T(p, 12, 18, -.1), d - .4)
    js = CAMAT(p, 540, 1480, 1.0, 1.14, 540, 1500, 540, 1460) + LAGOJS(p, d) + FRJS(f"{p}nf", d, .35) + VIVO(f"{p}n", d, 1.4, 1.8, (.6, 2.6)) + VIVO(f"{p}a", d, 1.5, 2.2, (1.2,)) + VIVO(f"{p}c", d, 1.6, 2.0, (1.7,)) + TALK(f"{p}n", d, T(p, 12, 18))
    js += FT(f"#{p}n-body", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -4, "duration": .4, "ease": "back.out(1.6)"}, T(p, 12, 17)) + "".join(FT(f"#{p}{q}-head", {"y": 0}, {"y": 8, "duration": .5, "ease": "sine.inOut"}, T(p, 12, 19, .1)) for q in "ac") + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 38 · hasta que una noche notó… (mira el frasco)
def s38():
    p = "s38"; d = DUR[p]
    s = CUARTO_P(p) + VENTANA(p, 610, 480, 330, 290, False) + LUCIA(f"{p}n", p, 390, 1810, 2.6, state="surprised") + '<g><rect x="620" y="1600" width="380" height="28" rx="6" fill="#7a5240"/><rect x="650" y="1628" width="26" height="260" fill="#54362c"/><rect x="944" y="1628" width="26" height="260" fill="#54362c"/></g>' + FRASCOC(f"{p}f", p, 790, 1600, 1.6, 9, True, .8) + SOMBRA(p, 720, 1450, 900, .9, "#0c0608")
    js = CAMAT(p, 540, 1400, 1.0, 1.15, 640, 1440, 560, 1400) + FRJS(f"{p}f", d, .2, .42) + QUIETO(f"{p}n", d, (.5, 1.3)) + FT(f"#{p}n-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 12, "duration": .5, "ease": "sine.inOut"}, .4) + FT(f"#{p}n-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -70, "duration": .6, "ease": "back.out(1.3)"}, .5) + FT(f".{p}-sb", {"opacity": .85}, {"opacity": 1, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 39 · …que ellos también se estaban apagando
def s39():
    p = "s39"; d = DUR[p]
    s = CUARTO_P(p) + '<rect x="-20" y="1720" width="1120" height="40" fill="#8a6050"/><rect x="-20" y="1760" width="1120" height="200" fill="#4a2e28"/>' + FRASCOC(f"{p}f", p, 560, 1750, 2.6, 9, True, 1.0) + f'<g class="{p}-mi">{MANO_F(316, 1540, 1.45)}</g>' + SOMBRA(p, 540, 1480, 980, .92, "#0a0506")
    js = CAMAT(p, 540, 1380, 1.0, 1.14, 540, 1480) + FT(f".{p}-mi", {"x": -330}, {"x": 0, "duration": .7, "ease": "power2.out"}, .5) + "".join(FT(f"#{p}f", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 1.4, "duration": .09, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, 1.35) for _ in (0,))
    js += FT(f".{p}f-ck", {"opacity": .95}, {"opacity": .1, "duration": .6, "ease": "sine.inOut", "stagger": .2}, .35) + FT(f"#{p}f-gl", {"opacity": .95}, {"opacity": .22, "duration": d - .5, "ease": "sine.inOut"}, .3) + FT(f".{p}-sb", {"opacity": .82}, {"opacity": 1, "duration": d - .3, "ease": "sine.inOut"}, .2)
    return wrap(p, s, js)
# =========================================================== ESCENAS 40–47 · abre el frasco, el cielo parpadea y el cierre
# ---------------------------------------------------------------- 40 · salió al borde de su casa…
def s40():
    p = "s40"; d = DUR[p]
    s = LAGO(p, "cat_apag", 1190, 40, None, stars_n=90) + PALAF(p, 250, 1640, 1.75, 0, False, pal="cat_apag", refl=False) + MUELLE(p, 1620, h=340) + LUCIA(f"{p}n", p, 0, 0, 1.0, jar=True).join((f'<g id="{p}n-mv"><g id="{p}n-sc">', '</g></g>')) + f'<g class="{p}-shw">{SOMBRA(p, 540, 1560, 780, .86)}</g>'
    n = 4; js = CAMAT(p, 540, 1460, 1.0, 1.1, 640, 1480, 520, 1460) + LAGOJS(p, d) + MOVE(f"{p}n", 330, 690, 0, d - .5, 1800, 1840, 1.7, 1.9, "sine.inOut") + FT(f"#{p}n-body", {"y": 0}, {"y": -7, "duration": (d - .5) / (2*n), "ease": "sine.inOut", "yoyo": True, "repeat": 2*n - 1}, 0)
    js += "".join(FT(f"#{p}n-{a}", {"rotation": r_, "svgOrigin": "0 0"}, {"rotation": -r_, "duration": (d - .5) / n, "ease": "sine.inOut", "yoyo": True, "repeat": n - 1}, 0) for a, r_ in (("lL", 13), ("lR", -13))) + FRJS(f"{p}nf", d, .15, .6) + FT(f".{p}-shw", {"x": -180}, {"x": 160, "duration": d - .5, "ease": "sine.inOut"}, 0) + BLINK(f"{p}n", [.8])
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · y abrió el frasco (las manos quitan la tapa)
def s41():
    p = "s41"; d = DUR[p]; t0 = T(p, 14, 7, -.02)
    s = LAGO(p, "cat_apag", 1120, 41, None, stars_n=70) + MUELLE(p, 1700, h=300) + FRASCOC(f"{p}f", p, 540, 1720, 2.35, 9, True, .7) + f'<g class="{p}-mi">{MANO_F(300, 1500, 1.5)}</g><g class="{p}-md">{MANO_F(752, 1190, 1.35, -1)}</g>' + CUYOS(p, [(540 + dx, 1230 - dy, r_) for dx, dy, r_ in ((-60, 0, 7), (40, 30, 8), (0, 70, 6.6), (80, 90, 7), (-90, 110, 7.4))], "sal", 5, k=1, op=0) + SOMBRA(p, 540, 1430, 900, .8)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + LAGOJS(p, d) + FRJS(f"{p}f", d, .35, .4) + FT(f"#{p}f-lid", {"y": 0, "x": 0, "rotation": 0, "svgOrigin": "0 -200"}, {"y": -46, "x": 74, "rotation": 26, "duration": .55, "ease": "power2.inOut"}, t0) + FT(f".{p}-md", {"y": 0, "x": 0}, {"y": -108, "x": 174, "duration": .55, "ease": "power2.inOut"}, t0)
    js += FT(f".{p}-mi", {"x": -30}, {"x": 0, "duration": .35, "ease": "power2.out"}, 0) + FT(f".{p}-sal", {"opacity": 0, "y": 220}, {"opacity": 1, "y": -40, "duration": .8, "ease": "power1.out"}, t0 + .35) + CUYJS(p, d, "sal", 5, amp=18, per=.4, lo=.6) + FT(f"#{p}f-gl", {"opacity": .6}, {"opacity": 1, "duration": .5}, t0 + .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · los cocuyos subieron
def s42():
    p = "s42"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1190, 42, None, stars_n=110) + scrim(p, 740, 1090, .3, "#0c0a28") + MUELLE(p, 1640, h=320, pal="cat_noche") + LUCIA(f"{p}n", p, 540, 1860, 2.2, state="laugh") + FRASCOC(f"{p}f", p, 800, 1856, 1.0, 0, False, .3, bugs=False) + f'<g class="{p}-up">' + CUYOS(p, P_ESPIRAL(26, 560, 1500, 500, 260, 1.6, 90, 330, 42, (5, 9), 46), "cu", 5) + '</g>'
    js = CAM(p, 1.0, 1.07, 0, 0, 0, -20) + LAGOJS(p, d) + CUYJS(p, d, amp=20, per=.5, lo=.6) + FT(f".{p}-up", {"y": 380, "opacity": .4}, {"y": -40, "opacity": 1, "duration": d, "ease": "power1.out"}, 0) + VIVO(f"{p}n", d, 1.2, 1.5, (1.0,)) + "".join(FT(f"#{p}n-{a}", {"rotation": r_*.3, "svgOrigin": "0 0"}, {"rotation": r_, "duration": .6, "ease": "back.out(1.3)"}, .1) for a, r_ in (("aL", 148), ("aR", -148))) + FT(f"#{p}n-head", {"y": 0}, {"y": -8, "duration": .5, "ease": "power2.out"}, .15)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · uno por uno, hacia el monte
def s43():
    p = "s43"; d = DUR[p]; tr = [bez((250, 1500), (420, 1000), (660, 640), (850, 1120), t) for t in (k/9 for k in range(10))]
    s = LAGO(p, "cat_noche", 1240, 43, None, stars_n=120, sierra=150) + _sierra(p, 1262, 210, "#0e1238", "#5a62a8", "sa", dx=80) + scrim(p, 750, 1080, .2, "#0c0a28") + PALAF(p, 180, 1640, 1.15, 0, False, pal="cat_noche") + LUCIA(f"{p}n", p, 300, 1538, .8, face="back")
    s += "".join(f'<g class="{p}-v{k}" opacity="0">{glowc(p, 0, 0, 74 - k*4, CUYO, .9, k, "vg")}<circle r="{9 - k*.45:.1f}" fill="{CUYO2}"/></g>' for k in range(10))
    js = CAM(p, 1.0, 1.08, 0, -16, 0, -10) + LAGOJS(p, d) + PBREATH(f"{p}n", d, 3, 1.4)
    for k in range(10):
        t0 = .05 + k*.17; a, b, c = bez((320, 1420), (420, 1000), (640, 600), (850 + k*8, 1130), .30), bez((320, 1420), (420, 1000), (640, 600), (850 + k*8, 1130), .66), (820 + k*14, 1130 - (k % 3)*22)
        js += FT(f".{p}-v{k}", {"x": 320, "y": 1420, "opacity": 0}, {"x": round(a[0]), "y": round(a[1]), "opacity": 1, "duration": .5, "ease": "sine.in"}, round(t0, 3)) + TO(f".{p}-v{k}", {"x": round(b[0]), "y": round(b[1]), "duration": .5, "ease": "none"}, round(t0 + .5, 3)) + TO(f".{p}-v{k}", {"x": round(c[0]), "y": round(c[1]), "opacity": .75, "duration": .6, "ease": "sine.out"}, round(t0 + 1.0, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 44 · y allá lejos, sin hacer ruido… (a oscuras, esperando)
def _LEJOS(p, cloud, lit):
    return LAGO(p, "cat_noche", 1230, 44, cloud, lit, None, 110, stars_n=130, nk=dict(hot=ALTO)) + scrim(p, 750, 1090, .3, "#0c0a28") + MUELLE(p, 1600, h=360, pal="cat_noche")
def s44():
    p = "s44"; d = DUR[p]
    s = _LEJOS(p, None, .1) + LUCIA(f"{p}n", p, 540, 1770, 1.6, face="back") + FRASCOC(f"{p}f", p, 736, 1772, .8, 0, False, .0, bugs=False) + CUYOS(p, P_RECT(12, 420, 900, 1130, 1215, 44, (2.4, 4)), "lj", 4)
    js = CAMAT(p, 540, 1300, 1.0, 1.1, 560, 1240, 540, 1300) + LAGOJS(p, d) + PBREATH(f"{p}n", d, 4, 1.5) + CUYJS(p, d, "lj", 4, amp=8, per=.6) + FT(f".{p}-lj", {"opacity": 1}, {"opacity": 0, "duration": 1.5, "ease": "sine.inOut"}, .7) + FT(f"#{p}n-head", {"rotation": -5, "svgOrigin": "0 40"}, {"rotation": 6, "duration": 1.2, "ease": "sine.inOut"}, .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 45 · el cielo… parpadeó
def s45():
    p = "s45"; d = DUR[p]; t0 = T(p, 15, 8, .02)
    s = _LEJOS(p, (560, 1215, 860, 820), .02) + LUCIA(f"{p}n", p, 540, 1770, 1.6, face="back") + FRASCOC(f"{p}f", p, 736, 1772, .8, 0, False, .0, bugs=False)
    js = CAMAT(p, 540, 1240, 1.1, 1.0, 540, 1240, 540, 1240) + LAGOJS(p, d) + FT(f".{p}-nu0", {"opacity": 0}, {"opacity": 1, "duration": .5, "ease": "sine.out"}, t0 - .16) + DESTELLO(p, 0, [t0], .02, 1.0, hold=.5) + PBREATH(f"{p}n", d, 4, 1.5) + "".join(FT(f"#{p}n-{a}", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": r_, "duration": .5, "ease": "back.out(1.4)"}, t0 + .16) for a, r_ in (("aL", 128), ("aR", -128)))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 46 · ¿qué luz tienes guardada?
def s46():
    p = "s46"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1230, 46, (560, 1215, 860, 640), .34, None, 60, nk=dict(hot=((-.2, .34, .3), (.2, .3, .28)))) + scrim(p, 740, 1090, .4, "#0c0a28") + MUELLE(p, 1600, h=360, pal="cat_noche") + LUCIA(f"{p}n", p, 400, 1840, 2.1, state="calm") + FRASCOC(f"{p}f", p, 700, 1836, 1.35, 1, False, .8) + f'<g class="{p}-uno">{glowc(p, 0, 0, 100, CUYO, .9, 9, "ug")}<circle r="10" fill="{CUYO2}"/></g>'
    html, css = TITLE2(p, "¿QUÉ LUZ", "GUARDAS?", 296, 158, "#f6f1de", "#d6ff8a")
    js = CAMAT(p, 540, 1380, 1.0, 1.1, 540, 1420, 540, 1380) + LAGOJS(p, d) + DESTELLO(p, 0, [1.7], .3, .8, bolt=False) + QUIETO(f"{p}n", d, (.7, 1.9)) + FT(f".{p}-uno", {"x": 700, "y": 1700}, {"x": 640, "y": 1420, "duration": 1.1, "ease": "sine.inOut"}, .2) + TO(f".{p}-uno", {"x": 740, "y": 1240, "duration": 1.3, "ease": "sine.inOut"}, 1.3) + FT(f"#{p}n-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -96, "duration": .6, "ease": "back.out(1.4)"}, .4) + FT(f"#{p}n-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 7, "duration": .6, "ease": "sine.inOut"}, .4)
    js += TIN(f"#{p}-t", T(p, 16, 2, -.08), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 47 · tarjeta final: el frasco abierto, un cocuyo que se va y el cielo que contesta
def s47():
    p = "s47"; d = DUR[p]
    s = LAGO(p, "cat_noche", 1420, 47, (820, 1410, 330, 150), .06, None, 50, stars_n=140, nk=dict(hot=((0, .4, .4),))) + MUELLE(p, 1720, h=260, pal="cat_noche") + BADGE(p, 540, 654, .36) + FRASCOC(f"{p}f", p, 400, 1770, 1.25, 1, False, .8) + f'<g class="{p}-uno">{glowc(p, 0, 0, 110, CUYO, .95, 9, "ug")}<circle r="10" fill="{CUYO2}"/></g>'
    html = (f'<div id="{p}-top"><span>¿QUÉ LUZ GUARDAS?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 56, "#ffd98a") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + LAGOJS(p, d) + FT(f".{p}-uno", {"x": 400, "y": 1650}, {"x": 470, "y": 1500, "duration": 1.1, "ease": "sine.inOut"}, .8) + TO(f".{p}-uno", {"x": 640, "y": 1540, "duration": .9, "ease": "sine.inOut"}, 1.9) + TO(f".{p}-uno", {"x": 800, "y": 1390, "scale": .4, "duration": 1.0, "ease": "sine.in"}, 2.8)
    js += DESTELLO(p, 0, [3.9], .06, 1.0, bolt=False, hold=.4) + FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2)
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
if globals().get("_DEST"):      # ep. 24: destellos seguros también entre escenas (cada uno = 2 picos; el límite para fotosensibles es 3 por segundo)
    for (ta, a), (tb, b) in zip(sorted(_DEST), sorted(_DEST)[1:]):
        if tb - ta < .85: print(f"  ⚠ destellos a {tb - ta:.2f} s entre {a} ({ta}) y {b} ({tb}): sepáralos ≥ .85 s")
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



