#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'Etsa y el silencio de la selva' (9:16, episodio 27, tercero de Ecuador, NO terror: ~99,8 s, con minihistoria; FHD 1080x1920 con tools/render.sh)."""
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
END = round(starts[-1] + D[-1] + 4.0, 2)     # cola de 4 s: la voz termina en 95,77 s → el vídeo dura 99,77 s
def at(l, f=0.0): return starts[l] + D[l] * f


# ------------------------------------------------------------ escenas: (id, línea, fracción)
def W(l, k): return round(WORDS[l][k][1] / D[l], 4)          # fracción de la línea l donde arranca la palabra k
def F(l, k, off=0.0): return round((WORDS[l][k][1] + off) / D[l], 4)   # ... con un desfase en segundos
def AFT(l, off): return round(1 + off / D[l], 4)                 # fracción de la línea l que cae 'off' s después de que termina
def wk(l, w): return next(k for k, x in enumerate(LINES[l].split()) if x.lower().strip('.,…¿?:;').startswith(w))   # índice de la palabra que empieza por w (primera coincidencia)
SCENE_DEF = [("s01",0,0),("s02",0,W(0,7)),("s03",0,W(0,11)),("s04",0,W(0,14)),              # gancho: la selva amaneció en silencio · ni un solo pájaro · y el culpable… · era un niño
             ("s05",1,0),("s06",1,W(1,9)),                                                # los shuar, en la Amazonía · ese niño era Etsa, el Sol
             ("s07",2,0),("s08",2,W(2,3)),("s09",3,0),("s10",3,W(3,8)),                  # vivía con Iwia · un gigante al que llamaba padre · cada amanecer le pedía · «Tráeme pájaros»
             ("s11",4,0),("s12",4,W(4,5)),("s13",4,W(4,10)),("s14",5,0),                  # salía con su cerbatana · un soplo · otro soplo · nunca se llenaba
             ("s15",6,0),("s16",6,W(6,7)),                                                # levantó la cerbatana… · y no había a quién apuntar
             ("s17",7,0),("s18",7,W(7,5)),("s19",7,W(7,10)),                              # una paloma · tan solos los dos · se hicieron amigos
             ("s20",8,0),("s21",8,W(8,10)),("s22",8,W(8,15)),                             # lo que toda la selva sabía · «Iwia no es tu padre» · «Se comió a tus padres»
             ("s23",9,0),("s24",9,W(9,4)),                                                # Etsa lloró, por ellos · y por todos los pájaros
             ("s25",10,0),("s26",10,W(10,9)),("s27",11,0),("s28",11,W(11,6)),             # a ellos no · a los pájaros, todavía sí · mete sus plumas · y sopla
             ("s29",12,0),("s30",12,W(12,9)),("s31",12,W(12,11)),("s32",12,W(12,14)),     # la misma caña · volvieron todos · rojos, azules, amarillos · cantando
             ("s33",13,0),("s34",13,W(13,9)),                                             # el Sol y el gigante son enemigos · cada amanecer, la selva canta
             ("s35",13,AFT(13,.45)),("s36",14,W(14,2)),("s37",14,W(14,9)),                # MINIHISTORIA · un pueblo junto a la selva · un viejo silbaba en su ventana
             ("s38",15,0),("s39",15,W(15,8)),                                             # el mejor con la resortera · en su calle ya no cantaba nadie
             ("s40",16,0),("s41",16,W(16,3)),                                             # no podía devolverlos · se acordaba de cada canto
             ("s42",17,0),("s43",17,W(17,7)),                                             # silbaba uno, y después otro · años, frente a un árbol vacío
             ("s44",18,0),("s45",18,W(18,4)),("s46",18,W(18,7)),                          # hasta que una mañana · desde el árbol… · alguien le contestó
             ("s47",19,0),("s48",19,W(19,4)),("s49",20,0)]                                # de lo que rompiste… · ¿qué puedes devolver todavía? · tarjeta final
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
# =========================================================== AYUDANTES · EP. 25 (Cantuña, no terror, primero de Ecuador)
# Quito colonial: Pichincha, San Francisco, atrio de piedra que se construye por filas, la piedra con luz propia, el diablo elegante, los diablillos, contrato, balanza, fragua, casa con el hueco
PAL["q_dia"] = dict(sky=("#2f7cc0", "#8cc6e8", "#fdeccb"), ground="#8f8a84", tint=None)
PAL["q_tarde"] = dict(sky=("#3b3f86", "#d8765f", "#ffce8c"), ground="#6a5660", tint="dusk")
PAL["q_noche"] = dict(sky=("#050920", "#12224e", "#35508a"), ground="#141c38", tint="night")
PAL["q_madrug"] = dict(sky=("#12163f", "#54468a", "#ea9f80"), ground="#3a3458", tint="dawn")
PAL["q_alba"] = dict(sky=("#4f74bc", "#f2b08c", "#ffe8ac"), ground="#a08a84", tint=None)
PAL["q_amb"] = dict(sky=("#8a4a34", "#e39a52", "#ffe2a4"), ground="#8a6440", tint="amber")
QC = {   # iglesia (muro, sombra, piedra, piedra oscura, teja, ventana, luz de borde) · cerro (color, filo, faldas) · sillares (4 tonos, junta, filo) · plaza (lejos, cerca, junta) · bruma
    "q_dia":    dict(ig=("#f7efe0", "#cdc6c8", "#96929a", "#5e5a66", "#b8593a", "#3a4a66", "#ffffff"), ce=("#5b7f86", "#dfe9d8", "#5f8f58"), bk=("#97939c", "#86828d", "#a6a2a9", "#7b7783"), jt="#55515e", fi="#e2dfe0", pz=("#a9a29c", "#7d7678", "#5f5960"), nb="#ffffff"),
    "q_tarde":  dict(ig=("#f3c9a6", "#9a6a80", "#8a6a7c", "#4e3a54", "#8a3c34", "#ffdf96", "#ffe3b4"), ce=("#4a3a62", "#f2a67c", "#4a4460"), bk=("#8a6a78", "#7a5c6e", "#9a7884", "#6c5066"), jt="#3a2a42", fi="#ffcf9a", pz=("#8a6670", "#4a3850", "#33263c"), nb="#ffd0a8"),
    "q_noche":  dict(ig=("#8b98cc", "#4d5890", "#4b5684", "#2b345e", "#3a3050", "#ffcf7a", "#c8d6ff"), ce=("#1a2752", "#5a74b4", "#16233f"), bk=("#46527e", "#3b4670", "#535f8c", "#323c64"), jt="#141a38", fi="#93a8e0", pz=("#303c68", "#141b38", "#0c1128"), nb="#a8bcf0"),
    "q_madrug": dict(ig=("#c8b0cc", "#6e5c94", "#6a5a86", "#3c3260", "#6a3a50", "#ffd08a", "#ffdcc8"), ce=("#352e64", "#d890a0", "#2e2a52"), bk=("#6c5c88", "#5e4e7a", "#7c6a96", "#50426c"), jt="#251c44", fi="#f0b4ac", pz=("#6a567e", "#30264c", "#1e1736"), nb="#f0c4c0"),
    "q_alba":   dict(ig=("#fde6c4", "#c99a98", "#a8888c", "#6a4e64", "#c0603c", "#ffe2a0", "#fff6dc"), ce=("#7a6a92", "#ffd6a4", "#6f7a6a"), bk=("#ab8f92", "#9a7e86", "#bda09e", "#8a6f7a"), jt="#5a4256", fi="#ffe6c0", pz=("#c09a90", "#8a6a70", "#6a4e5a"), nb="#fff0d0"),
    "q_amb":    dict(ig=("#f4d8a8", "#b8885e", "#9a7450", "#5e4230", "#a04a2a", "#ffe2a0", "#fff0c8"), ce=("#8a5c42", "#ffd08a", "#7a5a3a"), bk=("#c48a58", "#b57c4c", "#d29a66", "#a66e42"), jt="#6a4228", fi="#ffe0a8", pz=("#b08058", "#74502f", "#543820"), nb="#ffe0a8"),
}
def QS(p, pal): return defs(p, pal) + sky(p, pal)

def PICHI(p, hz=1180, pal="q_noche", cls="ce", h=1.0, dx=0, op=1.0):
    """el Pichincha detrás de Quito: macizo ancho con las dos cumbres (Rucu a la izquierda, Guagua a la derecha), filos de luz y faldas. Clase .{p}-{cls} (parallax en x)"""
    c, hl, g = QC[pal]["ce"]; Y = lambda v: round(hz - v*h, 1)
    pts = [(-140, 60), (-20, 150), (70, 214), (150, 300), (214, 352), (262, 430), (300, 470), (330, 440), (372, 452), (420, 380), (486, 330), (556, 300), (612, 322), (668, 384), (716, 452), (752, 500), (778, 482), (806, 512), (846, 452), (900, 380), (968, 306), (1050, 232), (1130, 168), (1240, 90)]
    d = f"M-140 {hz + 40} " + " ".join(f"L{x + dx} {Y(v)}" for x, v in pts) + f" L1240 {hz + 40}Z"
    s = f'<g class="{p}-{cls}" opacity="{op}"><path d="{d}" fill="{c}"/>'
    for a, b, q, w in (((300, 470), (262, 300), (330, 330), 1), ((752, 500), (690, 320), (790, 340), 1), ((806, 512), (846, 330), (900, 340), .8), ((214, 352), (170, 230), (250, 240), .7), ((556, 300), (520, 210), (600, 214), .6), ((900, 380), (930, 240), (990, 250), .6)):
        s += f'<path d="M{a[0] + dx} {Y(a[1])} L{b[0] + dx} {Y(b[1])} L{(b[0] + q[0])/2 + dx:.0f} {Y((b[1] + q[1])/2 + 36)} L{q[0] + dx} {Y(q[1])}Z" fill="{hl}" opacity="{.2*w:.2f}"/>'
    s += f'<path d="' + "M" + " L".join(f"{x + dx} {Y(v)}" for x, v in pts) + f'" stroke="{hl}" stroke-width="5" fill="none" opacity=".55" stroke-linejoin="round"/>'
    r = R(41); q = [(-140, 70)]
    while q[-1][0] < 1240: q.append((q[-1][0] + r.randint(70, 130), r.randint(70, 150)))
    s += f'<path d="M-140 {hz + 50} ' + " ".join(f"L{x + dx} {Y(v)}" for x, v in q) + f' L1300 {hz + 50}Z" fill="{g}"/></g>'
    return s

def CASITAS(p, y, pal="q_noche", seed=3, x0=-40, x1=1120, cls="cq", s=1.0, gap=None):
    """caserío bajo de Quito colonial (paredes blancas, tejas) en una fila; gap=(a, b) deja libre ese tramo. Ventanas encendidas .{p}-vq"""
    w_, sh, _, _, rf, win, _ = QC[pal]["ig"]; r = R(seed); g = f'<g class="{p}-{cls}">'; x = x0
    while x < x1:
        w = r.randint(90, 150)*s; h = r.randint(58, 104)*s
        if not (gap and x + w > gap[0] and x < gap[1]):
            g += f'<rect x="{x:.0f}" y="{y - h:.0f}" width="{w:.0f}" height="{h + 8:.0f}" fill="{w_ if r.random() > .4 else sh}"/><path d="M{x - 8:.0f} {y - h:.0f} L{x + w*.18:.0f} {y - h - 30*s:.0f} L{x + w*.82:.0f} {y - h - 30*s:.0f} L{x + w + 8:.0f} {y - h:.0f}Z" fill="{rf}"/>'
            for q in range(int(w//46)): g += f'<rect class="{p}-vq" x="{x + 16*s + q*42*s:.0f}" y="{y - h*.68:.0f}" width="{15*s:.0f}" height="{22*s:.0f}" rx="2" fill="{win if r.random() > .35 else sh}"/>'
        x += w + r.randint(-6, 16)
    return g + '</g>'

def SANFCO(p, x, y, s=1.0, pal="q_noche", side=700, lit=True, cls="sf", grow=1.0):
    """fachada de San Francisco de Quito (versión libre): muros blancos, dos torres con campanario y portada de piedra gris. Base (centro) en (x,y); ≈ 560 × 590 px a s=1, con el convento a los lados (side). Ventanas y puerta .{p}-{cls}w"""
    w, sh, st, sd, rf, win, hi = QC[pal]["ig"]; W = f'class="{p}-{cls}w"'
    g = f'<g class="{p}-{cls}"><g transform="translate({x},{y}) scale({s})">'
    if side:
        for sx in (-1, 1):
            a, b = (-side, -236) if sx < 0 else (236, side)
            g += f'<rect x="{a}" y="-214" width="{b - a}" height="216" fill="{w if sx < 0 else sh}"/><rect x="{a}" y="-222" width="{b - a}" height="14" fill="{hi}" opacity=".6"/><path d="M{a - 6} -222 L{a + 20} -262 L{b - 6} -262 L{b + 4} -222Z" fill="{rf}"/>'
            g += "".join(f'<path d="M{a + 26 + q*26} -224 L{a + 40 + q*26} -258" stroke="#000" stroke-width="4" opacity=".14"/>' for q in range(int((b - a - 40)//26)))
            g += "".join(f'<path {W} d="M{a + 54 + q*108} -80 L{a + 54 + q*108} -136 Q{a + 72 + q*108} -160 {a + 90 + q*108} -136 L{a + 90 + q*108} -80Z" fill="{win if lit and q % 2 == 0 else sd}"/>' for q in range(int((b - a - 60)//108)))
    # torres
    for sx in (-1, 1):
        cx = sx*182; f = w if sx < 0 else sh
        g += f'<rect x="{cx - 60}" y="-352" width="120" height="354" fill="{f}"/><rect x="{cx + (24 if sx < 0 else 26)}" y="-352" width="{36 if sx < 0 else 34}" height="354" fill="#000" opacity=".1"/><rect x="{cx - 68}" y="-362" width="136" height="16" fill="{st}"/><rect x="{cx - 68}" y="-362" width="136" height="5" fill="{hi}" opacity=".5"/>'
        g += f'<path {W} d="M{cx - 15} -196 L{cx - 15} -244 Q{cx} -266 {cx + 15} -244 L{cx + 15} -196Z" fill="{win if lit else sd}"/><circle cx="{cx}" cy="-304" r="15" fill="{sd}"/><rect x="{cx - 60}" y="-34" width="120" height="36" fill="{st}"/>'
        g += f'<rect x="{cx - 52}" y="-462" width="104" height="102" fill="{f}"/>' + "".join(f'<path d="M{cx + u - 16} -368 L{cx + u - 16} -424 Q{cx + u} -446 {cx + u + 16} -424 L{cx + u + 16} -368Z" fill="{sd}"/><path d="M{cx + u - 9} -384 Q{cx + u - 9} -410 {cx + u} -412 Q{cx + u + 9} -410 {cx + u + 9} -384Z" fill="#c9983e"/>' for u in (-25, 25))
        g += f'<rect x="{cx - 62}" y="-474" width="124" height="14" fill="{st}"/><path d="M{cx - 44} -474 L{cx - 34} -512 L{cx + 34} -512 L{cx + 44} -474Z" fill="{f}"/><path d="M{cx - 40} -512 L{cx} -572 L{cx + 40} -512Z" fill="{rf}"/><path d="M{cx - 40} -512 L{cx} -572 L{cx - 8} -512Z" fill="{hi}" opacity=".22"/><path d="M{cx} -572 L{cx} -606 M{cx - 11} -592 L{cx + 11} -592" stroke="{st}" stroke-width="5"/>'
        g += "".join(f'<circle cx="{cx + u}" cy="-480" r="7" fill="{st}"/>' for u in (-54, 54))
    # cuerpo central y portada
    g += f'<path d="M-124 2 L-124 -384 L-84 -384 Q-70 -426 -34 -430 L0 -458 L34 -430 Q70 -426 84 -384 L124 -384 L124 2Z" fill="{w}"/><path d="M-130 -384 L-84 -384 Q-70 -426 -34 -430 L0 -458 L34 -430 Q70 -426 84 -384 L130 -384" stroke="{st}" stroke-width="10" fill="none"/><path d="M0 -458 L0 -494 M-13 -480 L13 -480" stroke="{st}" stroke-width="6"/>'
    g += f'<rect x="-104" y="-196" width="208" height="198" fill="{st}"/><rect x="-116" y="-212" width="232" height="18" fill="{sd}"/><rect x="-116" y="-212" width="232" height="5" fill="{hi}" opacity=".5"/>'
    for cx in (-84, -54, 54, 84): g += f'<rect x="{cx - 10}" y="-190" width="20" height="190" fill="{sd}"/>' + "".join(f'<rect x="{cx - 13}" y="{-184 + q*30}" width="26" height="14" rx="3" fill="{st}" stroke="{sd}" stroke-width="2"/>' for q in range(6))
    g += f'<path {W} d="M-34 2 L-34 -110 Q0 -156 34 -110 L34 2Z" fill="{win if lit else "#2a1a1a"}"/><path d="M-34 2 L-34 -110 Q0 -156 34 -110 L34 2 M0 2 L0 -132" stroke="{sd}" stroke-width="7" fill="none"/>'
    g += f'<path d="M-92 -212 L-92 -330 L92 -330 L92 -212Z" fill="{st}"/><path d="M-104 -330 L-60 -330 Q-54 -366 -20 -368 L0 -386 L20 -368 Q54 -366 60 -330 L104 -330Z" fill="{sd}"/><path {W} d="M-30 -222 L-30 -286 Q0 -316 30 -286 L30 -222Z" fill="{win if lit else sd}"/><path d="M0 -222 L0 -300 M-30 -256 L30 -256" stroke="{sd}" stroke-width="5"/>'
    for cx in (-70, 70): g += f'<rect x="{cx - 9}" y="-322" width="18" height="108" fill="{sd}"/><path d="M{cx - 9} -330 L{cx} -372 L{cx + 9} -330Z" fill="{st}"/>'
    return g + '</g></g>'

def SILLARES(p, x, y, w, rows, bh=60, bw=(86, 150), seed=3, pal="q_noche", hole=None, cls="rw", detail=1, k0=0, tones=None, base=True):
    """muro de sillares: esquina superior izquierda (x,y), `rows` filas de alto bh. Cada fila es un grupo .{p}-{cls}{k} (k=0 = la de ABAJO) para levantar el muro con ALZA.
    hole=(hx, hw, fila_desde_abajo): deja sin poner ese bloque (dibuja el hueco con HUECO). -> svg"""
    c = QC[pal]; tn = tones or c["bk"]; r = R(seed); g = f'<rect x="{x}" y="{y}" width="{w}" height="{rows*bh}" fill="{c["jt"]}" class="{p}-{cls}b"/>' if base else ""; m = max(2.4, bh*.035)
    for q in range(rows):
        k = rows - 1 - q; yy = y + q*bh; g += f'<g class="{p}-{cls}{k + k0}">'
        spans = [(x, x + w)]
        if hole and hole[2] == k: spans = [(x, hole[0]), (hole[0] + hole[1], x + w)]
        for a, b in spans:
            xx = a - (r.randint(0, int(bw[0]*.6)) if a == x else 0)
            while xx < b - 1:
                ww = r.randint(*bw); e = min(b, xx + ww)
                if b - e < bw[0]*.55: e = b
                x0 = max(xx, a) + m; ww = e - m - x0
                if ww > 4:
                    f = tn[r.randint(0, len(tn) - 1)]; h = bh - 2*m
                    g += f'<rect x="{x0:.1f}" y="{yy + m:.1f}" width="{ww:.1f}" height="{h:.1f}" rx="{bh*.09:.1f}" fill="{f}"/>'
                    if detail: g += f'<path d="M{x0 + bh*.12:.1f} {yy + m + bh*.07:.1f} L{x0 + ww - bh*.12:.1f} {yy + m + bh*.07:.1f}" stroke="{c["fi"]}" stroke-width="{bh*.05:.1f}" stroke-linecap="round" opacity=".5"/><path d="M{x0 + bh*.14:.1f} {yy + bh - m - bh*.07:.1f} L{x0 + ww - bh*.1:.1f} {yy + bh - m - bh*.07:.1f}" stroke="#000" stroke-width="{bh*.07:.1f}" stroke-linecap="round" opacity=".18"/>'
                    if detail > 1:
                        for _ in range(int(ww//(bh*.5))): u, v = r.uniform(x0 + bh*.18, x0 + ww - bh*.2), r.uniform(yy + bh*.28, yy + bh*.74); g += f'<path d="M{u:.0f} {v:.0f} l{bh*.1:.0f} {-bh*.08:.0f}" stroke="#000" stroke-width="{bh*.026:.1f}" opacity=".22" stroke-linecap="round"/>'
                xx = e
        g += '</g>'
    return g

def HUECO(p, x, y, w, h, light="#ffd98a", op=0.0, k=0, cls="hu", r=1.7, deep="#0a0a14"):
    """el hueco de la piedra que falta: nicho hundido (cara superior e izquierda en sombra) y una luz que nace adentro `.{p}-{cls}` (opacidad inicial op). (x,y) = esquina superior izquierda"""
    d = min(w, h)*.16
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h*.07:.0f}" fill="{deep}"/><path d="M{x} {y} L{x + w} {y} L{x + w - d:.0f} {y + d:.0f} L{x + d:.0f} {y + d:.0f}Z" fill="#000" opacity=".55"/><path d="M{x} {y} L{x + d:.0f} {y + d:.0f} L{x + d:.0f} {y + h - d*.6:.0f} L{x} {y + h}Z" fill="#000" opacity=".35"/>'
            f'<path d="M{x} {y + h} L{x + d:.0f} {y + h - d*.6:.0f} L{x + w - d:.0f} {y + h - d*.6:.0f} L{x + w} {y + h}Z" fill="{light}" opacity=".22"/>'
            f'<radialGradient id="{p}-hq{k}{cls}" r=".62"><stop offset="0" stop-color="#fff6d4"/><stop offset=".38" stop-color="#ffe08a"/><stop offset="1" stop-color="#ff9e36"/></radialGradient><g class="{p}-{cls}" opacity="{op}"><rect x="{x + d*.7:.0f}" y="{y + d*.7:.0f}" width="{w - d*1.4:.0f}" height="{h - d*1.2:.0f}" rx="{h*.06:.0f}" fill="url(#{p}-hq{k}{cls})"/>' + glowc(p, x + w/2, y + h/2, max(w, h)*r, light, .85, 60 + k, f"{cls}g") + '</g>')

def PLAZA(p, y0, pal="q_noche", vx=540, y1=1930, cls="pz"):
    """piso de losas de la plaza en fuga (de y0 hacia abajo)"""
    a, b, l = QC[pal]["pz"]; g = f'<defs><linearGradient id="{p}-pzg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs><g class="{p}-{cls}"><rect y="{y0}" x="-60" width="1200" height="{y1 - y0 + 60}" fill="url(#{p}-pzg)"/>'
    ys = [y0 + (y1 - y0)*(q/7)**1.7 for q in range(1, 8)]; vy = y0 - (y1 - y0)*.55
    for yy in ys: g += f'<path d="M-60 {yy:.0f} L1140 {yy:.0f}" stroke="{l}" stroke-width="{1.5 + (yy - y0)/(y1 - y0)*5:.1f}" opacity=".55"/>'
    for q in range(-9, 10):
        x1_ = vx + q*230; x0_ = vx + (x1_ - vx)*(y0 - vy)/(y1 - vy); g += f'<path d="M{x0_:.0f} {y0} L{x1_:.0f} {y1}" stroke="{l}" stroke-width="3" opacity=".4"/>'
    return g + '</g>'

def ATRIO(p, pal="q_noche", hz=1180, rows=5, bh=60, seed=3, hole=None, church=1.0, cx=540, moon_xy=None, sun_xy=None, stars_n=70, lit=True, plaza=True, mts=1.0, dy=0, ball=True, casas=True, fogs=True, built=None, bank=False, detail=1):
    """la escena madre: cielo, Pichincha (.ce), caserío (.cq), San Francisco (.sf), el muro del atrio por filas (.rw0 abajo … ) y la plaza en fuga (.pz). hz = borde superior del muro terminado."""
    s = QS(p, pal) + (stars(p, seed, stars_n, 860) if stars_n and pal in ("q_noche", "q_madrug") else "")
    if moon_xy: s += moon(p, *moon_xy)
    if sun_xy: s += sun(p, *sun_xy)
    s += wisps(p, seed + 9, [300, 470, 640], QC[pal]["nb"], .16) + PICHI(p, hz - 20, pal, h=1.22*mts)
    if casas: s += CASITAS(p, hz - 4, pal, seed + 3, s=1.1, gap=(cx - 560*church*.9, cx + 560*church*.9) if church else None)
    if church: s += SANFCO(p, cx, hz + 4 + dy, church, pal, 700, lit)
    H = rows*bh; b = rows if built is None else built
    if bank or b < rows:      # talud de tierra que el muro va cubriendo
        t = {"q_dia": ("#a5805a", "#7a5a3e"), "q_alba": ("#a87c62", "#7a5648"), "q_tarde": ("#7a4e50", "#4e3040"), "q_madrug": ("#54406a", "#33264c"), "q_noche": ("#2a3050", "#161a36"), "q_amb": ("#94683e", "#6a4628")}[pal]; r = R(seed + 70)
        s += f'<path d="M-30 {hz + H + 4} L-30 {hz} Q200 {hz + 8} 420 {hz - 2} T1110 {hz + 4} L1110 {hz + H + 4}Z" fill="{t[1]}"/><path d="M-30 {hz + 26} Q240 {hz + 40} 520 {hz + 20} T1110 {hz + 30}" stroke="{t[0]}" stroke-width="30" fill="none" opacity=".6"/>' + "".join(f'<ellipse cx="{r.randint(0, 1080)}" cy="{r.randint(hz + 40, hz + H - 12)}" rx="{r.randint(8, 22)}" ry="{r.randint(5, 11)}" fill="{t[0]}" opacity=".7"/>' for _ in range(34))
    if b: s += SILLARES(p, -30, hz + (rows - b)*bh, 1140, b, bh, seed=seed, pal=pal, hole=hole, base=not bank, detail=detail)
    if ball and b == rows and not bank: s += f'<rect class="{p}-cor" x="-30" y="{hz - 12}" width="1140" height="18" rx="5" fill="{QC[pal]["fi"]}"/><rect class="{p}-cor" x="-30" y="{hz - 2}" width="1140" height="8" fill="#000" opacity=".2"/>'
    if plaza: s += PLAZA(p, hz + rows*bh, pal)
    if fogs: s += fog(p, [hz + rows*bh - 10], .12, QC[pal]["nb"])
    return s

def ATJS(p, d, par=8, fogs=True):
    """vida de fondo de ATRIO: cirros, Pichincha en parallax, estrellas que titilan y neblina"""
    return FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + FT(f".{p}-ce", {"x": -par}, {"x": par, "duration": d, "ease": "none"}, 0) + (FOG(p, 120) if fogs else "")

def ALZA(p, k, t, dur=.28, cls="rw", dy=-70):
    """la fila k del muro cae en su sitio"""
    return FT(f".{p}-{cls}{k}", {"y": dy, "opacity": 0}, {"y": 0, "opacity": 1, "duration": dur, "ease": "power2.in"}, round(t, 3))

PZ = {"n": ("#8f86b4", "#b9b0dc", "#5a5280"), "d": ("#a7a1a6", "#d6d0cf", "#6f6973"), "a": ("#b08a72", "#ecc49a", "#7a5a4a"), "w": ("#9a8a90", "#dccab8", "#5e4e5c")}
def PIEDRA(i, p, x=0, y=0, s=1.0, rot=0, tone="n", glow=.75, k=50, col="#ffcf7a", crack=True, gr=330):
    """LA piedra: sillar tallado en tres caras, con marcas de cincel y una luz cálida en sus grietas (`.{p}-pg{k}` halo, `.{p}-pk` grietas). Centro en (0,0), ≈ 310 × 210 a s=1"""
    f, t, sd = PZ[tone]
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}">'
    if glow: g += glowc(p, 0, 0, gr, col, glow, k, f"pg{k}")
    g += (f'<path d="M-152 -62 L122 -68 L128 88 Q-10 98 -148 92Z" fill="{f}"/><path d="M-152 -62 L-108 -112 L160 -116 L122 -68Z" fill="{t}"/><path d="M122 -68 L160 -116 L166 38 L128 88Z" fill="{sd}"/>'
          f'<path d="M-150 -60 L120 -66 L126 84" stroke="#fff" stroke-opacity=".5" stroke-width="5" fill="none" stroke-linejoin="round"/><path d="M-146 88 Q-10 94 126 84" stroke="#000" stroke-opacity=".3" stroke-width="7" fill="none"/>')
    r = R(9); g += "".join(f'<path d="M{r.randint(-130, 96)} {r.randint(-40, 66)} l{r.randint(12, 22)} {r.randint(-16, -9)}" stroke="#000" stroke-width="4" opacity=".18" stroke-linecap="round"/>' for _ in range(16))
    if crack: g += f'<g class="{p}-pk"><path d="M-84 -63 Q-70 -34 -82 -8 Q-60 6 -66 34 Q-52 52 -58 90 M-82 -8 Q-108 4 -120 26 M-66 34 Q-36 26 -22 40 M74 -66 Q62 -36 78 -14 Q62 10 72 34 M78 -14 Q98 -10 112 6" stroke="{col}" stroke-width="5.5" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity=".85"/><path d="M-84 -63 Q-70 -34 -82 -8 Q-60 6 -66 34 M74 -66 Q62 -36 78 -14" stroke="#fff6d6" stroke-width="2.2" fill="none" stroke-linecap="round"/></g>'
    return g + '</g></g>'
def PIEJS(p, d, k=50, lo=.45, hi=.95, per=.9):
    return FT(f".{p}-pg{k}", {"opacity": lo}, {"opacity": hi, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/per))}, 0) + FT(f".{p}-pk", {"opacity": .55}, {"opacity": 1, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/per))}, 0)

# ---------------- los personajes
CSK = "#b07650"
def _melena(col="#15100c", L=30): return f'<path d="M-47 -20 Q-58 8 -50 {L} Q-42 {L - 2} -40 4 Q-41 -8 -36 -24Z M47 -20 Q58 8 50 {L} Q42 {L - 2} 40 4 Q41 -8 36 -24Z" fill="{col}"/>'
PONCHO = ("#7a2f3a", "#d9a45a")
def CANT(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, poncho=True, delantal=False, **kw):
    """Cantuña: indígena quiteño, maestro de obra. Camisa de algodón, poncho corto granate con franja (o mandil de cuero en la fragua), pelo negro a la altura del cuello, sin sombrero"""
    hx = kw.pop("hext", ""); bx = kw.pop("bext", "")
    if face == "back": hx = '<path d="M-47 -8 Q-52 24 -40 42 Q0 54 40 42 Q52 24 47 -8Z" fill="#15100c"/><path d="M-20 -30 Q-26 10 -18 40 M16 -34 Q22 10 16 42" stroke="#fff" stroke-opacity=".07" stroke-width="6" fill="none"/>' + hx
    elif face == "side": hx = '<path d="M-47 -20 Q-57 16 -46 44 Q-32 50 -24 30 Q-30 0 -16 -34Z" fill="#15100c"/>' + hx
    else: hx = _melena() + hx
    if delantal: bx = '<path d="M-26 -206 L26 -206 L30 -150 L46 -140 L42 -22 Q0 -10 -42 -22 L-46 -140 L-30 -150Z" fill="#6a4228"/><path d="M-26 -206 L-14 -232 M26 -206 L14 -232" stroke="#4a2c18" stroke-width="7"/><path d="M-44 -128 Q0 -118 44 -128" stroke="#4a2c18" stroke-width="6" fill="none"/><path d="M-24 -96 L24 -96 L20 -58 L-20 -58Z" fill="#5a3620"/>' + bx
    return person(i, p, x, y, s, "man", face, state, hat=False, skin=CSK, hair="#15100c", shirt="#e9dfc8", pants="#4a4038", poncho=PONCHO if poncho else None, flip=flip, tint=tint, hext=hx, bext=bx, **kw)

def FRAILE(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, k=0, **kw):
    """fraile franciscano: hábito pardo hasta los pies, cordón blanco, capucha caída y tonsura"""
    c, c2 = ("#7a5238", "#5c3c28") if k % 2 == 0 else ("#6c4a36", "#4e3324"); hc = "#8a7a6a" if k % 2 else "#4a3626"
    bx = (f'<path d="M-44 -224 Q0 -242 44 -224 L62 -2 Q0 12 -62 -2Z" fill="{c}"/><path d="M14 -230 Q44 -224 44 -224 L62 -2 Q40 6 22 6Z" fill="{c2}" opacity=".7"/><path d="M-18 -120 L-24 0 M20 -118 L30 -4" stroke="#000" stroke-opacity=".16" stroke-width="5"/>'
          f'<path d="M-46 -124 Q0 -112 46 -124" stroke="#efe6d2" stroke-width="8" fill="none"/><path d="M18 -118 L24 -54 M10 -118 L12 -40" stroke="#efe6d2" stroke-width="5" stroke-linecap="round"/><circle cx="24" cy="-76" r="5" fill="#efe6d2"/><circle cx="12" cy="-62" r="5" fill="#efe6d2"/>'
          f'<path d="M-46 -222 Q0 -186 46 -222 Q34 -244 0 -240 Q-34 -244 -46 -222Z" fill="{c2}"/>')
    hx = f'<path d="M-48 -2 Q-54 -34 -36 -44 Q-40 -18 -36 4Z M48 -2 Q54 -34 36 -44 Q40 -18 36 4Z" fill="{hc}"/><path d="M-40 -34 Q0 -12 40 -34 Q30 -26 0 -24 Q-30 -26 -40 -34Z" fill="{hc}"/><path d="M-37 -44 Q-30 -66 0 -67 Q30 -66 37 -44Z" fill="#d0a07c"/><path d="M-20 -58 Q-2 -64 16 -59" stroke="#fff" stroke-opacity=".3" stroke-width="4" fill="none" stroke-linecap="round"/>' if face != "back" else f'<ellipse cx="0" cy="-24" rx="24" ry="17" fill="#c98f6a"/>'
    g = person(i, p, x, y, s, "man", face, state, hat=False, skin="#d0a07c", hair=hc, shirt=c, pants=c2, flip=flip, tint=tint, bext=bx + kw.pop("bext", ""), hext=hx + kw.pop("hext", ""), **kw)
    return g.replace(f'<path id="{i}-hairf" d="M-49 -6 Q-52 -62 0 -64 Q52 -62 49 -6 Q42 -34 0 -36 Q-42 -34 -49 -6Z"', f'<path id="{i}-hairf" d="M-49 -6 Q-54 -40 -34 -46 L34 -46 Q54 -40 49 -6 Q42 -34 0 -36 Q-42 -34 -49 -6Z"')

DB = dict(n=("#150a1c", "#251230", "#7a1f2a", "#c8463a"))      # diablo: silueta, luz, forro, filo
def _mano_d(col="#5a2030", up=False):
    """mano larga y fina del diablo (dedos hacia abajo; up: palma arriba)"""
    if up: return f'<path d="M-13 0 L13 0 L20 18 L46 26 Q52 32 44 36 L-34 36 Q-44 30 -36 22 L-18 16Z" fill="{col}"/><path d="M20 20 Q46 10 62 14 M-18 18 Q-40 6 -54 8 M8 18 Q22 2 38 0" stroke="{col}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    return f'<path d="M-12 -4 L12 -4 L14 24 Q0 34 -14 24Z" fill="{col}"/>' + "".join(f'<path d="M{a} 20 Q{a*1.5:.0f} 40 {b} {c_}" stroke="{col}" stroke-width="7" fill="none" stroke-linecap="round"/>' for a, b, c_ in ((-10, -15, 62), (-3, -4, 72), (4, 7, 70), (10, 17, 58))) + f'<path d="M12 6 Q26 14 28 34" stroke="{col}" stroke-width="7" fill="none" stroke-linecap="round"/>'
def _cabeza_d(i, s=1.0, face="front", eyes=True, smile=True):
    """cabeza del diablo (centro en 0,0; ≈ 90 × 140 sin cuernos): rostro afilado en sombra, dos brasas, sonrisa fina, cuernos esbeltos"""
    k, k2, f, r = DB["n"]
    g = f'<g transform="scale({s})">'
    for sx in (-1, 1):
        g += f'<path d="M{sx*18} -50 Q{sx*52} -72 {sx*56} -112 Q{sx*56} -146 {sx*34} -172 Q{sx*82} -148 {sx*82} -104 Q{sx*78} -62 {sx*40} -34Z" fill="#33202c"/><path d="M{sx*40} -36 Q{sx*74} -62 {sx*78} -104 Q{sx*76} -140 {sx*44} -164" stroke="{r}" stroke-width="3.4" fill="none" opacity=".8"/><path d="M{sx*42} -10 L{sx*68} -30 L{sx*44} 12Z" fill="#4a1a2a"/>'
    g += f'<path d="M-44 -30 Q-50 10 -28 42 L0 70 L28 42 Q50 10 44 -30 Q34 -62 0 -64 Q-34 -62 -44 -30Z" fill="#5a2032"/><path d="M6 -64 Q34 -62 44 -30 Q50 10 28 42 L0 70 Q26 20 6 -64Z" fill="#000" opacity=".25"/>'
    g += f'<path d="M-46 -20 Q-52 -66 0 -72 Q52 -66 46 -20 Q34 -44 16 -46 L0 -22 L-16 -46 Q-34 -44 -46 -20Z" fill="{k}"/><path d="M-13 50 Q0 58 13 50 L0 92Z" fill="{k}"/>'
    if face == "front":
        g += f'<path d="M-34 -12 L-9 -1 M34 -12 L9 -1" stroke="{k}" stroke-width="6" stroke-linecap="round"/><path d="M-3 2 L-6 20 L6 20" stroke="#2a0c16" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        g += f'<path d="M-24 28 Q-10 22 0 27 Q10 22 24 28 Q32 26 36 18 M-24 28 Q-32 26 -36 18" stroke="{k}" stroke-width="5" fill="none" stroke-linecap="round"/>'
        if smile: g += '<path d="M-15 38 Q2 47 19 34" stroke="#f2d8c0" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
        if eyes: g += f'<g id="{i}-eyes"><circle cx="-19" cy="4" r="22" fill="url(#{i}-eg)"/><circle cx="19" cy="4" r="22" fill="url(#{i}-eg)"/><path d="M-29 0 Q-18 -2 -10 7 Q-22 11 -29 0Z M29 0 Q18 -2 10 7 Q22 11 29 0Z" fill="#ffd27a"/><circle cx="-18" cy="4.5" r="2.4" fill="#8a1a10"/><circle cx="18" cy="4.5" r="2.4" fill="#8a1a10"/></g>'
    return g + '</g>'
def _eg(i): return f'<radialGradient id="{i}-eg"><stop offset="0" stop-color="#ff6a2a" stop-opacity=".95"/><stop offset=".45" stop-color="#ff3a14" stop-opacity=".35"/><stop offset="1" stop-color="#ff3a14" stop-opacity="0"/></radialGradient>'
def DIAB(i, p, x=0, y=0, s=1.0, flip=1, face="front", tint=None, up=(False, False), smile=True, shadow=True, eyes=True):
    """el diablo de Cantuña: caballero alto y elegante de capa larga con forro rojo. ≈ 690 px a s=1 (cuernos incluidos; cabeza en y≈-548). ids {i}-pos > {i} > {i}-cape, {i}-head, {i}-eyes, {i}-aL, {i}-aR (brazos: 0 = colgando; -90/90 = al frente)"""
    k, k2, f, r = DB["n"]; back = face == "back"
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">{_eg(i)}'
    if shadow: g += '<ellipse cx="0" cy="4" rx="150" ry="18" fill="#000" opacity=".35"/>'
    g += f'<g id="{i}-cape"><path d="M-62 -478 Q-128 -360 -150 -170 Q-166 -50 -186 0 Q-90 18 0 8 Q90 18 186 0 Q166 -50 150 -170 Q128 -360 62 -478Z" fill="{k}"/><path d="M62 -478 Q128 -360 150 -170 Q166 -50 186 0" stroke="{r}" stroke-width="5" fill="none" opacity=".8"/>'
    if not back: g += f'<path d="M-44 -470 Q-96 -330 -112 -150 Q-120 -40 -136 -4 Q-60 8 0 4 Q60 8 136 -4 Q120 -40 112 -150 Q96 -330 44 -470Z" fill="{f}"/><path d="M-70 -330 Q-92 -160 -100 -4 M70 -330 Q92 -160 100 -4" stroke="#4a0e18" stroke-width="9" fill="none" opacity=".6"/>'
    else: g += f'<path d="M-60 -400 Q-84 -200 -100 0 M0 -430 L0 4 M60 -400 Q84 -200 100 0" stroke="{k2}" stroke-width="9" fill="none"/>'
    g += '</g>'
    if not back:
        for sx in (-1, 1): g += f'<path d="M{sx*6} -262 L{sx*42} -262 Q{sx*40} -130 {sx*30} -14 L{sx*14} -14 Q{sx*16} -130 {sx*6} -262Z" fill="{k}"/><path d="M{sx*12} -20 L{sx*32} -20 Q{sx*36} -4 {sx*62} 2 L{sx*12} 4Z" fill="#0c0510"/>'
        g += f'<path d="M-50 -470 Q0 -490 50 -470 Q44 -380 38 -300 L46 -240 Q0 -226 -46 -240 L-38 -300 Q-44 -380 -50 -470Z" fill="{k2}"/><path d="M0 -476 L0 -236" stroke="{r}" stroke-width="3" opacity=".6"/>' + "".join(f'<circle cx="0" cy="{q}" r="5" fill="#d8a24a"/>' for q in (-446, -412, -378, -344)) + f'<path d="M-40 -302 Q0 -290 40 -302" stroke="{r}" stroke-width="6" fill="none" opacity=".8"/>'
    for nm, sx, u in (() if back else (("aL", -1, up[0]), ("aR", 1, up[1]))):
        g += f'<g transform="translate({sx*52},-452)"><g id="{i}-{nm}"><path d="M-18 -8 Q0 -24 18 -8 L15 96 L13 190 L-13 190 L-15 96Z" fill="{k2}"/><path d="M{sx*16} 0 L{sx*13} 186" stroke="{r}" stroke-width="3" opacity=".65"/><path d="M-17 180 L17 180 L15 202 L-15 202Z" fill="#efe6d6"/><g transform="translate(0,204)">{_mano_d(up=u)}</g></g></g>'
    if not back: g += f'<path d="M-62 -482 Q-90 -540 -92 -602 Q-62 -540 -20 -494 L0 -466 L20 -494 Q62 -540 92 -602 Q90 -540 62 -482 Q0 -446 -62 -482Z" fill="{f}"/><path d="M-62 -482 Q-90 -540 -92 -602 M92 -602 Q90 -540 62 -482" stroke="{k}" stroke-width="12" fill="none" stroke-linecap="round"/>'
    g += f'<g transform="translate(0,-548)"><g id="{i}-head">' + (_cabeza_d(i, 1, "front", eyes, smile) if not back else _cabeza_d(i, 1, "back", False, False) + f'<ellipse cx="0" cy="-6" rx="47" ry="58" fill="{k}"/>') + '</g></g>'
    if back: g += f'<path d="M-66 -470 Q-86 -530 -84 -584 Q0 -520 84 -584 Q86 -530 66 -470 Q0 -450 -66 -470Z" fill="{k}" stroke="{r}" stroke-width="4"/>'
    return g + '</g></g>'
def DIAJS(i, d, sway=1.1, per=1.6):
    """la capa respira y las brasas laten"""
    return FT(f"#{i}-cape", {"skewX": -sway, "svgOrigin": "0 -470"}, {"skewX": sway, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/per))}, 0) + FT(f"#{i}-eyes", {"opacity": .72}, {"opacity": 1, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/.5))}, 0)

DLC = [("#c8482e", "#f09a62", "#8a2a1c"), ("#9a3a62", "#d88aa0", "#642040"), ("#d8762e", "#f8c07a", "#9a4a18"), ("#7a4a9a", "#b898d0", "#4c2a68")]
def DLL(i, p, x, y, s=1.0, flip=1, k=0, pose="libre", load=True, mood="risa", tint=None, blk="n"):
    """diablillo de cuento: barrigón, cuernitos, orejas grandes, cola con punta y sonrisa. ≈ 200 px a s=1. pose: libre | carga (piedra sobre la cabeza). ids {i}-pos > {i}: -body -head -eyes -aL -aR -lL -lR -tail -ld"""
    a, b, c = DLC[k % len(DLC)]
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}"><ellipse cx="0" cy="3" rx="46" ry="8" fill="#000" opacity=".3"/>'
    g += f'<g transform="translate(-24,-44)"><g id="{i}-tail"><path d="M0 0 Q-44 14 -56 -20 Q-62 -52 -38 -58" stroke="{a}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M-44 -76 L-18 -62 L-40 -44Z" fill="{c}"/></g></g>'
    for nm, sx in (("lL", -1), ("lR", 1)): g += f'<g transform="translate({sx*17},-34)"><g id="{i}-{nm}"><rect x="-9" y="-4" width="18" height="34" rx="9" fill="{a}"/><path d="M-11 34 Q-12 22 2 22 Q20 24 20 34Z" fill="{c}"/></g></g>'
    g += f'<g id="{i}-body"><path d="M-36 -34 Q-46 -92 0 -100 Q46 -92 36 -34 Q0 -16 -36 -34Z" fill="{a}"/><path d="M-21 -34 Q-26 -76 0 -80 Q26 -76 21 -34 Q0 -24 -21 -34Z" fill="{b}"/><path d="M-9 -48 q3 5 6 0" stroke="{c}" stroke-width="3" fill="none"/>'
    if pose == "carga" and load: g += f'<g id="{i}-ld">' + PIEDRA(f"{i}pz", p, 0, -216, .4, tone=blk, glow=0, crack=False) + '</g>'
    ar = {"libre": (38, -38), "carga": (164, -164)}[pose]
    for nm, sx, r_ in (("aL", -1, ar[0]), ("aR", 1, ar[1])): g += f'<g transform="translate({sx*33},-82) rotate({r_})"><g id="{i}-{nm}"><rect x="-7" y="-4" width="14" height="50" rx="7" fill="{a}"/><path d="M-6 44 L-10 58 M0 46 L0 61 M6 44 L10 58" stroke="{c}" stroke-width="6" stroke-linecap="round"/></g></g>'
    g += f'<g transform="translate(0,-122)"><g id="{i}-head">' + "".join(f'<path d="M{sx*34} -8 Q{sx*70} -34 {sx*74} -52 Q{sx*78} -10 {sx*38} 14Z" fill="{a}"/><path d="M{sx*42} -8 Q{sx*62} -24 {sx*66} -36 Q{sx*66} -8 {sx*42} 6Z" fill="{b}"/><path d="M{sx*12} -36 Q{sx*18} -58 {sx*36} -64 Q{sx*36} -44 {sx*27} -30Z" fill="#f4e2c0"/>' for sx in (-1, 1))
    g += f'<ellipse cx="0" cy="0" rx="43" ry="39" fill="{a}"/><path d="M-28 -24 Q0 -40 26 -26" stroke="#fff" stroke-opacity=".28" stroke-width="6" fill="none" stroke-linecap="round"/>'
    g += f'<g id="{i}-eyes">' + "".join(f'<ellipse cx="{sx*16}" cy="-5" rx="12.5" ry="14.5" fill="#fff2a8"/><ellipse cx="{sx*16 + 3}" cy="-3" rx="4.6" ry="8" fill="#2a0e10"/><circle cx="{sx*16 + 5}" cy="-7" r="2.2" fill="#fff"/>' for sx in (-1, 1)) + '</g>'
    g += f'<path d="M-30 -24 L-8 -17 M30 -24 L8 -17" stroke="{c}" stroke-width="5" stroke-linecap="round"/>'
    g += {"risa": '<path d="M-22 13 Q0 38 24 11 Q2 21 -22 13Z" fill="#4a1216"/><path d="M-12 16 l5 8 l5 -6Z M9 16 l4 7 l5 -8Z" fill="#fff"/>', "susto": '<ellipse cx="0" cy="20" rx="8" ry="10" fill="#4a1216"/>', "esfuerzo": '<path d="M-14 18 L14 18" stroke="#4a1216" stroke-width="9" stroke-linecap="round"/><path d="M-8 18 L-8 22 M0 15 L0 22 M8 15 L8 22" stroke="#fff" stroke-width="3"/>'}[mood]
    return g + '</g></g></g></g></g>'
def DLRUN(i, d, per=.3, amp=34, t0=0.0, bob=9, arms=False):
    n = max(1, int(d/(per/2)))
    js = FT(f"#{i}-lL", {"rotation": -amp, "svgOrigin": "0 0"}, {"rotation": amp, "duration": per/2, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0) + FT(f"#{i}-lR", {"rotation": amp, "svgOrigin": "0 0"}, {"rotation": -amp, "duration": per/2, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0)
    js += FT(f"#{i}-body", {"y": 0}, {"y": -bob, "duration": per/4, "ease": "sine.inOut", "yoyo": True, "repeat": n*2}, t0) + FT(f"#{i}-tail", {"rotation": -16, "svgOrigin": "0 0"}, {"rotation": 18, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/per))}, t0)
    if arms: js += FT(f"#{i}-aL", {"rotation": -26, "svgOrigin": "0 0"}, {"rotation": 36, "duration": per/2, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0) + FT(f"#{i}-aR", {"rotation": -36, "svgOrigin": "0 0"}, {"rotation": 26, "duration": per/2, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0)
    return js

# la minihistoria: el viejo albañil, la nieta y ella, años después (misma cinta roja y misma trenza)
NSKN = "#b9825c"
def ALB(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, hat=True, **kw):
    """el viejo albañil: sombrero de paja, bigote blanco, camisa azul gastada y mandil claro con cal"""
    bx = '<path d="M-24 -190 L24 -190 L40 -110 L36 -34 Q0 -24 -36 -34 L-40 -110Z" fill="#e6d8ba"/><path d="M-24 -190 L-14 -230 M24 -190 L14 -230" stroke="#c8b48c" stroke-width="6"/><path d="M-22 -86 L22 -86 L19 -54 L-19 -54Z" fill="#d2c09a"/><circle cx="-26" cy="-60" r="5" fill="#fff" opacity=".6"/><circle cx="24" cy="-128" r="6" fill="#fff" opacity=".5"/>' if face != "back" else ""
    return person(i, p, x, y, s, "man", face, state, hat=hat, skin="#b47c58", shirt="#5d7f98", pants="#5a4a3c", old=True, flip=flip, tint=tint, bext=bx + kw.pop("bext", ""), **kw)
_CINTA = '<path d="M-50 -20 Q-44 -64 0 -66 Q44 -64 50 -20 L42 -24 Q36 -54 0 -55 Q-36 -54 -42 -24Z" fill="#d8392e"/><path d="M34 -52 L58 -70 L62 -44Z M34 -50 L52 -28 L28 -32Z" fill="#d8392e"/><circle cx="36" cy="-48" r="6" fill="#a8261e"/>'
def NIET(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """la nieta: trenzas con cinta roja y vestido verde azulado"""
    return person(i, p, x, y, s*.7, "kid", face, state, hat=False, skin=NSKN, hair="#1c120e", shirt="#2f8a86", pants=NSKN, skirt="#2f8a86", hairstyle="braid", kidk=True, flip=flip, tint=tint, bext=_VESTIDO("#2f8a86", "#f0d9a0") + kw.pop("bext", ""), hext=_CINTA + kw.pop("hext", ""), **kw).replace("#e0457b", "#d8392e")
def ELLA(i, p, x, y, s=1.0, face="front", state="calm", tint=None, flip=1, **kw):
    """la nieta ya adulta: la misma cinta roja en las trenzas, blusa clara y falda verde azulada"""
    return person(i, p, x, y, s, "woman", face, state, hat=False, skin=NSKN, hair="#1c120e", shirt="#f0e2c4", skirt="#2a7672", hairstyle="braid", flip=flip, tint=tint, hext=_CINTA + kw.pop("hext", ""), **kw).replace("#e0457b", "#d8392e")

# ---------------- atrezo
def BLQ(x, y, w=90, h=56, pal="q_noche", k=0, d=16, cls=None, rot=0):
    """sillar suelto en tres caras (barato, para pilas y manos). (x,y) = centro de la base"""
    c = QC[pal]; f = c["bk"][k % 4]
    return (f'<g transform="translate({x},{y}) rotate({rot})"' + (f' class="{cls}"' if cls else "") + f'><path d="M{-w/2} {-h} L{w/2} {-h} L{w/2} 0 L{-w/2} 0Z" fill="{f}"/><path d="M{-w/2} {-h} L{-w/2 + d} {-h - d*.8:.0f} L{w/2 + d} {-h - d*.8:.0f} L{w/2} {-h}Z" fill="{c["fi"]}" opacity=".75"/><path d="M{-w/2} {-h} L{-w/2 + d} {-h - d*.8:.0f} L{w/2 + d} {-h - d*.8:.0f} L{w/2} {-h}Z" fill="{f}" opacity=".35"/>'
            f'<path d="M{w/2} {-h} L{w/2 + d} {-h - d*.8:.0f} L{w/2 + d} {-d*.8:.0f} L{w/2} 0Z" fill="{c["jt"]}"/><path d="M{-w*.3:.0f} {-h*.6:.0f} l9 -7 M{w*.1:.0f} {-h*.35:.0f} l10 -7" stroke="#000" stroke-width="3" opacity=".2" stroke-linecap="round"/></g>')
def PILA_B(x, y, pal="q_noche", s=1.0, n=(3, 2, 1), k=0, w=92, h=54):
    """pila de sillares sueltos; (x,y) = centro de la base"""
    g = f'<g transform="translate({x},{y}) scale({s})">'; yy = 0
    for q, m in enumerate(n):
        for u in range(m): g += BLQ((u - (m - 1)/2)*(w + 6) + (q % 2)*8, yy, w, h, pal, k + q*2 + u)
        yy -= h
    return g + '</g>'
def ANDAMIO(x, y, w=260, h=420, col=("#5a4030", "#8a664a"), lv=2):
    """andamio de palos y tablas; base izquierda en (x,y)"""
    a, b = col; g = "".join(f'<path d="M{x + u} {y} L{x + u + 4} {y - h}" stroke="{a}" stroke-width="13" stroke-linecap="round"/>' for u in (0, w/2, w))
    for q in range(lv): yy = y - h*(q + 1)/lv + 26; g += f'<rect x="{x - 26}" y="{yy:.0f}" width="{w + 56}" height="16" rx="4" fill="{b}"/><path d="M{x} {yy + h/lv:.0f} L{x + w/2} {yy + 12:.0f}" stroke="{a}" stroke-width="8"/>'
    return g
FIRMA = "M52 -34 C20 -58 -16 -20 4 14 C16 32 44 22 56 6 C64 -12 92 -16 92 2 C92 20 66 24 66 8 C66 -8 92 -14 94 -8 L94 14 C100 20 108 4 114 -8 L114 16 C116 -4 130 -14 138 -6 C144 2 138 18 146 16 C156 10 164 -30 168 -46 L164 8 C166 20 178 14 188 -8 C186 14 196 22 208 8 L212 -8 L212 14 C218 18 224 0 230 -8 L230 16 C232 -4 246 -14 254 -6 C260 2 254 18 262 14 C272 -6 296 -18 300 -4 C300 16 276 22 276 6 C278 -8 300 -14 302 -8 L302 12 C308 20 330 12 352 -6 M146 -20 L190 -28 M234 -30 Q244 -42 252 -32 Q260 -22 268 -34"
def CONTRATO(p, cx, cy, s=1.0, rot=-3, n=8, signed=False, seal=True, ink="#2a1410", name=True):
    """el pacto: pergamino con renglones (.{p}-ln se dibujan), firma (.{p}-fi) y sello de cera (.{p}-se). ≈ 620 × 860 a s=1"""
    g = f'<g transform="translate({cx},{cy}) rotate({rot}) scale({s})"><path d="M-310 -400 Q-326 0 -304 400 Q-150 414 0 402 Q160 414 306 398 Q326 0 308 -402 Q150 -414 0 -402 Q-160 -414 -310 -400Z" fill="#000" opacity=".35" transform="translate(16,20)"/>'
    g += '<path d="M-310 -400 Q-326 0 -304 400 Q-150 414 0 402 Q160 414 306 398 Q326 0 308 -402 Q150 -414 0 -402 Q-160 -414 -310 -400Z" fill="#ecd9ae"/><path d="M-310 -400 Q-326 0 -304 400 L-262 402 Q-282 0 -266 -404Z M308 -402 Q326 0 306 398 L268 402 Q286 0 270 -404Z" fill="#b98c50" opacity=".28"/><path d="M-330 -410 Q0 -440 330 -412 Q344 -384 326 -372 Q0 -400 -326 -370 Q-344 -384 -330 -410Z" fill="#d8bd86"/><path d="M-326 -372 Q0 -402 326 -374" stroke="#8a6434" stroke-width="5" fill="none" opacity=".6"/>'
    r = R(6); g += f'<path class="{p}-ln" d="M-200 -300 Q-190 -350 -160 -330 Q-140 -300 -170 -286 Q-130 -290 -120 -320 M-104 -300 " stroke="#8a1a1a" stroke-width="9" fill="none" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/>'
    for k in range(n):
        y0 = -270 + k*56; ln = r.randint(330, 440); x0 = -228 + (110 if k == 0 else 0); ln -= 110 if k == 0 else 0
        g += f'<path class="{p}-ln" d="M{x0} {y0} ' + " ".join(f"q{ln/16:.0f} {r.choice([-12, 12])} {ln/8:.0f} 0" for _ in range(8)) + f'" stroke="{ink}" stroke-width="6" fill="none" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" opacity=".75"/>'
    g += '<path d="M-210 292 L170 292" stroke="#8a6434" stroke-width="4" opacity=".7"/><path d="M-236 262 l22 26 M-214 262 l-22 26" stroke="#8a6434" stroke-width="5" opacity=".7" stroke-linecap="round"/>'
    g += f'<g transform="translate(-180,262)"><path class="{p}-fi" d="{FIRMA}" stroke="#7a0f14" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="{0 if signed else 1.1}"/></g>'
    if seal: g += f'<g transform="translate(222,318)">{sello_cera(0, 0, 1.15, f"{p}-se")}</g>'
    return g + '</g>'
def BALANZA(i, p, x, y, s=1.0, L="", RR="", col=("#d8a94a", "#8a6420", "#ffe9ae")):
    """balanza de platillos; base en (x,y), ≈ 620 de ancho. L y RR = lo que va en cada platillo (base en (0,0)). Mueve con BALJS"""
    a, b, c = col
    g = f'<g transform="translate({x},{y}) scale({s})"><path d="M-110 0 Q-90 -34 -30 -40 L30 -40 Q90 -34 110 0Z" fill="{b}"/><rect x="-11" y="-520" width="22" height="490" rx="8" fill="{a}"/><rect x="-11" y="-520" width="7" height="490" fill="{c}" opacity=".7"/><path d="M-22 -520 L0 -572 L22 -520Z" fill="{a}"/><circle cx="0" cy="-300" r="17" fill="{b}"/>'
    for sx, q, inner in ((-1, "pL", L), (1, "pR", RR)):
        g += f'<g transform="translate({sx*236},-500)"><g id="{i}-{q}"><path d="M0 0 L-104 262 M0 0 L104 262 M0 0 L0 262" stroke="{b}" stroke-width="5"/><g transform="translate(0,262)">{inner}</g><path d="M-122 262 Q0 330 122 262Z" fill="{a}"/><path d="M-122 262 L122 262" stroke="{c}" stroke-width="8" stroke-linecap="round"/></g></g>'
    return g + f'<g transform="translate(0,-500)"><g id="{i}-bm"><path d="M-244 0 Q-120 -34 0 -18 Q120 -34 244 0 Q120 6 0 16 Q-120 6 -244 0Z" fill="{a}"/><path d="M-240 -2 Q-120 -34 0 -18 Q120 -34 240 -2" stroke="{c}" stroke-width="5" fill="none"/><circle cx="0" cy="0" r="22" fill="{b}"/><circle cx="0" cy="0" r="11" fill="{c}"/></g></g></g>'
def BALJS(i, seq):
    """seq = [(t, ángulo, dur)]: el brazo gira y los platillos suben/bajan (L=236)"""
    js = ""; a0 = seq[0][1]
    for q, (t, a, du) in enumerate(seq):
        dy = 236*math.sin(math.radians(a)); d0 = 236*math.sin(math.radians(a0)); e = "sine.inOut"
        js += FT(f"#{i}-bm", {"rotation": a0, "svgOrigin": "0 0"}, {"rotation": a, "duration": du, "ease": e, "immediateRender": q == 0}, t) + FT(f"#{i}-pL", {"y": -d0}, {"y": -dy, "duration": du, "ease": e, "immediateRender": q == 0}, t) + FT(f"#{i}-pR", {"y": d0}, {"y": dy, "duration": du, "ease": e, "immediateRender": q == 0}, t); a0 = a
    return js
def ALMAL(i, p, x, y, s=1.0, k=0, col="#cfe6ff"):
    """el alma: una luz pequeña y viva, sin rostro (lengua de luz que ondula, con dos volutas y chispas; halo `.{p}-al{k}`)"""
    return (f'<g transform="translate({x},{y}) scale({s})"><g id="{i}">' + glowc(p, 0, -30, 190, "#bcd8ff", .85, 80 + k, f"al{k}") + f'<path d="M6 -132 C-6 -104 26 -88 18 -58 C40 -66 44 -92 36 -108 C62 -74 58 -30 40 -6 C28 14 12 22 -4 20 C-34 18 -50 -6 -44 -34 C-40 -56 -24 -64 -26 -88 C-10 -80 -6 -70 -8 -56 C6 -76 -8 -104 6 -132Z" fill="{col}"/><path d="M2 -66 C-2 -50 18 -40 16 -20 C14 -2 6 8 -4 8 C-18 6 -26 -6 -22 -20 C-18 -34 -4 -42 2 -66Z" fill="#ffffff"/>'
            + "".join(f'<circle cx="{a}" cy="{b}" r="{c}" fill="#ffffff" opacity=".85"/>' for a, b, c in ((-58, -70, 4), (62, -46, 5), (-40, -124, 3.4), (50, -136, 4), (-70, -14, 3.4))) + '</g></g>')
def ALJS(i, p, d, k=0): return FT(f"#{i}", {"y": 8, "scaleY": .94, "svgOrigin": "0 20"}, {"y": -10, "scaleY": 1.08, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/.6))}, 0) + FT(f".{p}-al{k}", {"opacity": .5}, {"opacity": .95, "duration": .45, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/.45))}, 0)

def MANOPIE(i, p, s=1.0, tone="n", sleeve=PONCHO, skin=CSK, dk="#7a4c30", k=50, glow=.7, stone=True, band=True):
    """una mano que sostiene LA piedra desde abajo; origen = centro de la piedra. Va dentro de MV"""
    a, b = sleeve
    g = f'<g transform="scale({s})"><path d="M-60 70 L74 70 Q96 240 132 420 L-24 460 Q-40 240 -60 70Z" fill="{skin}"/><path d="M40 90 Q62 240 96 420 L132 420 Q96 240 74 70Z" fill="#000" opacity=".12"/><path d="M-52 330 L140 290 Q190 560 220 900 L-60 900 Q-40 560 -52 330Z" fill="{a}"/>' + (f'<path d="M-53 352 L146 310 L154 352 L-54 396Z" fill="{b}"/>' if band else '')
    g += f'<path d="M-104 0 Q-120 90 -60 124 L70 124 Q128 90 112 0Z" fill="{skin}"/>'
    if stone: g += PIEDRA(i, p, 0, 0, 1, 0, tone, glow, k)
    g += "".join(f'<g transform="translate({-92 + q*46},{112 - (6 if q in (1, 2) else 0)}) rotate({(q - 1.5)*3})"><rect x="-19" y="-66" width="38" height="92" rx="19" fill="{skin}"/><path d="M-10 -50 Q0 -60 10 -50 L9 -36 Q0 -30 -9 -36Z" fill="#fff" opacity=".28"/><path d="M-19 -8 Q0 0 19 -8" stroke="{dk}" stroke-width="3" fill="none" opacity=".5"/></g>' for q in range(4))
    g += f'<path d="M112 118 Q166 92 158 30 Q154 4 136 6 Q120 10 124 40 Q122 74 92 92Z" fill="{skin}"/><path d="M128 14 Q140 4 150 18" stroke="#fff" stroke-width="5" fill="none" opacity=".3" stroke-linecap="round"/>'
    return g + '</g>'
def BRAZOH(s=1.0, flip=1, skin=CSK, sleeve=PONCHO, dk="#7a4c30", point=False):
    """antebrazo horizontal que entra desde la derecha hacia -x (mano en el origen, dedos hacia -x)"""
    a, b = sleeve
    g = f'<g transform="scale({s*flip},{s})"><path d="M20 -44 Q240 -66 420 -92 L440 96 Q240 70 20 46Z" fill="{skin}"/><path d="M20 20 Q240 40 440 66 L440 96 Q240 70 20 46Z" fill="#000" opacity=".12"/><path d="M330 -128 L1200 -210 L1200 230 L346 128Z" fill="{a}"/><path d="M330 -128 L396 -134 L412 134 L346 128Z" fill="{b}"/><path d="M-20 -50 Q50 -66 60 0 Q50 62 -20 50 Q-50 0 -20 -50Z" fill="{skin}"/>'
    for q in range(4): L = (150, 168, 160, 128)[q] if not point or q == 0 else 60; g += f'<rect x="{-L}" y="{-52 + q*26}" width="{L + 10}" height="27" rx="13.5" fill="{skin}"/><path d="M{-L + 14} {-26 + q*26} L-10 {-26 + q*26}" stroke="{dk}" stroke-width="2.6" opacity=".45"/>'
    return g + f'<path d="M10 40 Q-40 92 -92 78 Q-104 60 -86 52 Q-50 50 -34 22Z" fill="{skin}"/></g>'
def RAYOL(p, hx, hy, w0, x1, y1, w1, col="#ffe6a8", op=.5, cls="ry", k=0, motes=16, seed=4):
    """haz de luz que entra por el hueco: de (hx,hy) ancho w0 a (x1,y1) ancho w1 + motas de polvo `.{p}-mo{k}`. Clase .{p}-{cls}"""
    L = math.hypot(x1 - hx, y1 - hy); nx, ny = -(y1 - hy)/L, (x1 - hx)/L; r = R(seed)
    q = [(hx + nx*w0/2, hy + ny*w0/2), (hx - nx*w0/2, hy - ny*w0/2), (x1 - nx*w1/2, y1 - ny*w1/2), (x1 + nx*w1/2, y1 + ny*w1/2)]
    g = f'<linearGradient id="{p}-rl{k}" gradientUnits="userSpaceOnUse" x1="{hx}" y1="{hy}" x2="{x1}" y2="{y1}"><stop offset="0" stop-color="{col}" stop-opacity=".95"/><stop offset="1" stop-color="{col}" stop-opacity=".12"/></linearGradient><g class="{p}-{cls}" opacity="{op}"><path d="M' + " L".join(f"{a:.0f} {b:.0f}" for a, b in q) + f'Z" fill="url(#{p}-rl{k})"/></g>'
    for _ in range(motes): u = r.random(); v = r.uniform(-.45, .45)*(w0 + (w1 - w0)*u); g += f'<circle class="{p}-mo{k}" cx="{hx + (x1 - hx)*u + nx*v:.0f}" cy="{hy + (y1 - hy)*u + ny*v:.0f}" r="{r.uniform(2, 4.6):.1f}" fill="#fff3cc" opacity=".6"/>'
    return g
def RAYJS(p, d, k=0, cls="ry", lo=.42, hi=.6): return FT(f".{p}-{cls}", {"opacity": lo}, {"opacity": hi, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/.9))}, 0) + FT(f".{p}-mo{k}", {"y": 16, "x": -8, "opacity": .2}, {"y": -22, "x": 10, "opacity": .9, "duration": 1.5, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d/1.5)), "stagger": .07}, 0)
ADO = dict(n=("#4a3428", "#3e2a20", "#563e30", "#35241c"), c=("#b8804e", "#a87244", "#c89060", "#98643a"), a=("#6e4c38", "#5e3f2e", "#7c5842", "#523628"))
def ADOBE(p, x, y, w, rows, bh=110, bw=(190, 280), seed=5, tone="n", hole=None, detail=2, cls="rw"):
    """pared de adobe de la casa (interior en penumbra n, cálido c, medio a)"""
    c = QC["q_amb"]; j0, f0 = c["jt"], c["fi"]; c["jt"], c["fi"] = {"n": ("#1c120e", "#a87a50"), "c": ("#6a4228", "#ffe0a8"), "a": ("#33211a", "#d8a878")}[tone]
    g = SILLARES(p, x, y, w, rows, bh, bw, seed, "q_amb", hole, cls, detail, tones=ADO[tone]); c["jt"], c["fi"] = j0, f0
    return g
def GENTE(i, p, x, y, s=1.0, k=0, face="back", state="calm", flip=1, tint=None, **kw):
    """visitantes de hoy en la plaza (k = 0..5)"""
    a = [dict(kind="man", shirt="#e8b23c", pants="#3a4a66", hat=False, skin="#b9825c", hair="#1a120e"), dict(kind="woman", shirt="#f2f2ee", skirt="#c84a3c", hat=False, skin="#c99068", hair="#2a1a12", hairstyle="long"), dict(kind="man", shirt="#3f8a7a", pants="#5a4a40", hat=True, skin="#a9714c", mustache=True),
         dict(kind="kid", shirt="#e0604a", pants="#3a4a66", skirt=None, hat=False, skin="#b07a55", hair="#15100c", kidk=True), dict(kind="kid", shirt="#5aa0d0", pants="#b9825c", skirt="#5aa0d0", hat=False, skin="#b9825c", hair="#15100c", hairstyle="braid", kidk=True), dict(kind="man", shirt="#d8dce4", pants="#2a2a34", hat=False, skin="#d8a884", hair="#6a4a2a")][k % 6]
    return person(i, p, x, y, s*(.64 if a["kind"] == "kid" else 1), face=face, state=state, flip=flip, tint=tint, **{**a, **kw})
def BUSTO_B(p, cx, cy, s=1.0, pal="q_noche", hole=(-10, 236, 150, 92), seed=11, tones=None):
    """una persona hecha de sillares a la que le falta una piedra en el pecho: silueta de busto recortada sobre un muro. Centro de la cabeza en (cx,cy); hueco (x,y,w,h) local"""
    hx, hy, hw, hh = hole; d = "M-350 640 Q-350 250 -160 196 L-72 164 L-72 96 Q-138 40 -138 -66 Q-138 -210 0 -210 Q138 -210 138 -66 Q138 40 72 96 L72 164 L160 196 Q350 250 350 640Z"
    top = hy - 5*hh; rows = 10
    return (f'<g transform="translate({cx},{cy}) scale({s})"><clipPath id="{p}-bsc"><path d="{d}"/></clipPath><g clip-path="url(#{p}-bsc)">' + SILLARES(p, -380, top, 760, rows, hh, (120, 190), seed, pal, (hx, hw, rows - 6), "bs", 2, tones=tones) + HUECO(p, hx, hy, hw, hh, "#ffd98a", 1, 5) + f'</g><path d="{d}" fill="none" stroke="{QC[pal]["fi"]}" stroke-width="7" opacity=".8"/></g>')

def BRAZOD(s=1.0, flip=1, up=True, pen=False, ink="#7a0f14"):
    """antebrazo del diablo que entra desde la derecha hacia -x: manga oscura, puño blanco y mano larga. up: palma arriba (origen = centro de la palma, para posar algo encima); pen: sostiene una pluma"""
    k, k2, f, r = DB["n"]; h = "#5a2032"; h2 = "#7a3244"
    g = f'<g transform="scale({s*flip},{s})">' + (f'<g transform="translate(-60,-8) rotate(-38)">' + pluma("x", 0, 104, 1.25, 0).replace('class="x" ', '') + '</g>' if pen else "")
    g += f'<path d="M250 -58 L1300 -170 L1300 300 L262 84Z" fill="{k}"/><path d="M250 -58 L1300 -170" stroke="{r}" stroke-width="7" opacity=".8"/><path d="M262 84 L1300 300" stroke="{f}" stroke-width="12" opacity=".7"/><path d="M196 -46 L262 -64 Q286 10 272 92 L204 66Z" fill="#f0e8da"/><path d="M204 -40 Q222 10 212 62 M232 -50 Q250 10 240 76" stroke="#b8aca0" stroke-width="5" fill="none"/>'
    if up:
        g += f'<path d="M210 -34 Q120 -26 70 -14 Q-20 0 -84 0 Q-110 30 -70 46 Q30 70 214 56Z" fill="{h}"/><path d="M200 44 Q60 60 -60 40" stroke="#2a0c18" stroke-width="7" fill="none" opacity=".5"/>'
        for q, (x1, y1, x2, y2) in enumerate(((-150, 14, -206, -46), (-160, 32, -236, -10), (-140, 46, -214, 26))): g += f'<path d="M-70 {14 + q*12} Q{x1} {y1} {x2} {y2}" stroke="{h if q else h2}" stroke-width="{25 - q*2}" fill="none" stroke-linecap="round"/><path d="M{x2 + 8} {y2 + 5} L{x2 - 16} {y2 - 20} L{x2 - 9} {y2 + 10}Z" fill="#1c0a12"/>'
        g += f'<path d="M80 -14 Q30 -70 -14 -92" stroke="{h2}" stroke-width="25" fill="none" stroke-linecap="round"/><path d="M-6 -84 L-34 -116 L-22 -84Z" fill="#1c0a12"/>'
    else:
        g += f'<path d="M210 -34 Q110 -50 30 -40 Q-20 -30 -30 6 Q-20 46 60 56 Q140 64 214 56Z" fill="{h}"/>'
        for q, (x2, y2) in enumerate(((-150, 58), (-138, 88), (-108, 108), (-66, 116))): g += f'<path d="M{10 + q*14} {-22 + q*18} Q{-84 + q*22} {-26 + q*22} {x2} {y2}" stroke="{h2 if q == 0 else h}" stroke-width="25" fill="none" stroke-linecap="round"/><path d="M{x2 + 11} {y2 + 2} L{x2 - 13} {y2 + 26} L{x2 - 11} {y2 - 6}Z" fill="#1c0a12"/>'
    return g + '</g>'
def LUNAS6(p, y=640, r=44, n=6, x0=190, x1=890, cls="lm"):
    """los seis meses: seis lunas llenas en fila, cada una `.{p}-{cls}{k}` sobre su hueco apagado"""
    g = ""
    for k in range(n):
        x = x0 + (x1 - x0)*k/(n - 1); g += f'<circle cx="{x:.0f}" cy="{y}" r="{r}" fill="#0c1230" opacity=".5"/><circle cx="{x:.0f}" cy="{y}" r="{r}" fill="none" stroke="#cfd8ff" stroke-width="3" opacity=".45"/><g class="{p}-{cls}{k}">{glowc(p, round(x), y, r*2.3, "#fff0c0", .55, 30 + k, "lmg")}<circle cx="{x:.0f}" cy="{y}" r="{r}" fill="#f8f0d4"/><circle cx="{x - r*.3:.0f}" cy="{y - r*.2:.0f}" r="{r*.2:.0f}" fill="#cfc4a0" opacity=".6"/><circle cx="{x + r*.34:.0f}" cy="{y + r*.26:.0f}" r="{r*.27:.0f}" fill="#cfc4a0" opacity=".5"/></g>'
    return g
def TINTE(p, col, op=0, cls="tn"): return f'<rect class="{p}-{cls}" x="-60" y="-60" width="1200" height="2040" fill="{col}" opacity="{op}"/>'
def CHISPAS(p, x, y, n=16, seed=3, cls="ch", col="#ffd27a", r0=90, r1=260, up=1.0):
    """chispas radiales de un golpe: `.{p}-{cls}` (líneas ya colocadas; CHJS las lanza)"""
    r = R(seed); g = ""
    for k in range(n):
        a = r.uniform(-math.pi*.98, -math.pi*.02) if up else r.uniform(0, 6.28); L = r.uniform(r0, r1); g += f'<path class="{p}-{cls}" d="M{x + math.cos(a)*L*.4:.0f} {y + math.sin(a)*L*.4:.0f} L{x + math.cos(a)*L:.0f} {y + math.sin(a)*L:.0f}" stroke="{col}" stroke-width="{r.uniform(4, 8):.1f}" stroke-linecap="round" opacity="0" pathLength="1" stroke-dasharray=".35 2"/>'
    return g
def CHJS(p, t, cls="ch"): return FT(f".{p}-{cls}", {"strokeDashoffset": .3, "opacity": 1}, {"strokeDashoffset": -1.0, "opacity": .9, "duration": .34, "ease": "power2.out", "stagger": .005, "immediateRender": False}, round(t, 3)) + TO(f".{p}-{cls}", {"opacity": 0, "duration": .06}, round(t + .47, 3))
def SOLB(p, x, y, r=90, cls="so"):
    """sol naciente en un grupo sin transform `.{p}-{cls}` (muévelo con y): disco + halo ancho"""
    return f'<g class="{p}-{cls}">{glowc(p, x, y, r*5.2, "#ffd88a", .85, 44, "sog")}<circle cx="{x}" cy="{y}" r="{r}" fill="#fff4cf"/></g>'
# =========================================================== AYUDANTES · EP. 26 (La Dama Tapada, terror, segundo de Ecuador)
# Guayaquil antiguo (casas de madera con soportal y chazas, cerro Santa Ana, calle de tierra con charcos), la dama de velo y sombrilla (de espaldas, de lado, de frente y en primer plano),
# el perfume como cinta de color que cambia, nardos y violetas, la calavera limpia, la puerta del cementerio con el puesto de flores, el ciego y sus tres amigos (cinta roja, azul y amarilla).
TINT["muer"] = "0.62 0.08 0 0 0.0  0.05 0.74 0 0 0.02  0 0.06 0.66 0 0.02  0 0 0 1 0"      # luz enferma cuando el perfume cambia
PAL["g_noche"] = dict(sky=("#070a1e", "#1b1d4a", "#4d3f80"), ground="#12122c", tint="night")
PAL["g_muer"] = dict(sky=("#0a1012", "#22302f", "#5d7060"), ground="#101614", tint="muer")
PAL["g_amb"] = dict(sky=("#2a1420", "#8a3f2c", "#f0a24e"), ground="#2a1710", tint="amber")
PAL["g_alba"] = dict(sky=("#4c5a80", "#a99bb4", "#f2d6b4"), ground="#8a7c78", tint=None)
PAL["g_hoy"] = dict(sky=("#0a0a22", "#2b1c58", "#8a3f86"), ground="#14122a", tint="night")
VIO, VIO2, CRE = "#7d4fd6", "#c9a2ff", "#fff1d6"            # colores del perfume (violeta, lila, crema de nardo)
MUE, MUE2, MUE3 = "#4f6152", "#8fa38c", "#cfd8c2"           # el mismo perfume, muerto
VES, VES2, VESD, ENC = "#4b2a58", "#74488a", "#2c1836", "#dccbef"      # vestido de la dama (ciruela, luz, sombra) y encaje

# ---------------------------------------------------------------- flores
def nardo(x, y, s=1.0, rot=0, cls=None, wilt=False):
    """flor de nardo (seis pétalos crema, centro verde claro). ≈ 60 px a s=1. wilt: marchita"""
    a, b, c = ("#fff6e2", "#e8d6b8", "#cfe0a0") if not wilt else ("#a39a80", "#7c745c", "#6a6a4a")
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g' + (f' class="{cls}"' if cls else "") + '>'
    for k in range(6): g += f'<path d="M0 0 C-13 -9 -11 -27 0 -33 C11 -27 13 -9 0 0Z" fill="{a if k % 2 else b}" transform="rotate({k * 60}){" scale(.86,.72)" if wilt and k % 2 else ""}"/>'
    return g + f'<circle r="6.5" fill="{c}"/><circle cx="-1.5" cy="-1.5" r="2.6" fill="#fffbe8" opacity=".8"/></g></g>'
def violeta(x, y, s=1.0, rot=0, cls=None, wilt=False):
    """violeta: cuatro pétalos arriba y uno grande abajo, centro amarillo"""
    a, b, c = ("#8a5ae0", "#6a3cc0", "#ffd24a") if not wilt else ("#5c5260", "#463e4c", "#7a7050")
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g' + (f' class="{cls}"' if cls else "") + '>'
    for r_, q in ((-118, .9), (118, .9), (-48, 1), (48, 1)): g += f'<path d="M0 0 C-15 -7 -15 -25 0 -28 C15 -25 15 -7 0 0Z" fill="{a if q == 1 else b}" transform="rotate({r_}) scale({q})"/>'
    g += f'<path d="M0 0 C-19 6 -18 27 0 31 C18 27 19 6 0 0Z" fill="{a}"/><path d="M0 4 L0 21 M-5 5 L-8 17 M5 5 L8 17" stroke="#2a1450" stroke-width="1.8" stroke-linecap="round" opacity=".6"/>'
    return g + f'<circle r="5" fill="{c}"/></g></g>'
def vara_nardo(x, y, s=1.0, rot=0, h=190, wilt=False, cls=None):
    """vara de nardos: tallo con flores que suben y botones en la punta. (x,y) = base del tallo"""
    st = "#5a8a48" if not wilt else "#5c5e3c"; bend = 0 if not wilt else 46
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g' + (f' class="{cls}"' if cls else "") + f'><path d="M0 0 Q{-4 + bend * .1} {-h * .6} {bend} {-h + bend * .5}" stroke="{st}" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M-1 {-h * .2} q-26 -16 -34 -52 q30 8 35 40Z M1 {-h * .12} q26 -14 36 -48 q-32 6 -37 38Z" fill="{st}"/>'
    for k, (dx, f, z) in enumerate(((-15, .5, .84), (16, .56, .84), (-13, .69, .76), (14, .76, .7), (-6, .87, .6))): g += nardo(dx + bend * f * f, -h * f + bend * .3 * f, z, k * 23, wilt=wilt)
    return g + f'<ellipse cx="{4 + bend}" cy="{-h + bend * .5 - 2}" rx="6" ry="11" fill="{"#e6efc4" if not wilt else "#7c7a58"}"/></g></g>'
def ramito(x, y, s=1.0, rot=0, wilt=False, cls=None, tie="#e8d6b8"):
    """ramito de violetas con hojas de corazón y lazo. (x,y) = lazo; las flores quedan arriba"""
    lf = "#3f7a44" if not wilt else "#4a4e34"
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g' + (f' class="{cls}"' if cls else "") + '>'
    g += "".join(f'<path d="M0 0 L{a} 52" stroke="{lf}" stroke-width="6" stroke-linecap="round"/>' for a in (-18, -6, 6, 18))
    for a in (-78, -40, 0, 40, 78): g += f'<path d="M0 -10 C-34 -30 -34 -74 0 -92 C34 -74 34 -30 0 -10Z" fill="{lf}" transform="rotate({a}) scale({1 if abs(a) < 60 else .86})"/>'
    for k, (fx, fy, z) in enumerate(((-44, -44, .9), (44, -46, .9), (0, -40, .95), (-22, -78, .95), (24, -80, .95), (0, -106, .8), (-58, -78, .7), (58, -80, .7))): g += violeta(fx, fy, z, (k * 37) % 50 - 25, wilt=wilt)
    return g + f'<rect x="-22" y="-10" width="44" height="17" rx="7" fill="{tie}"/><path d="M-2 6 q-22 22 -34 14 M4 6 q20 24 34 12" stroke="{tie}" stroke-width="6" fill="none" stroke-linecap="round"/></g></g>'

# ---------------------------------------------------------------- el perfume (cinta)
def _cr(pts, dy=0.0, ph=0.0, amp=0.0):
    """Catmull-Rom → Bézier; amp/ph desplazan cada punto para que las capas de la cinta no coincidan"""
    P = [(x, y + dy + amp * math.sin(ph + k * 1.7)) for k, (x, y) in enumerate(pts)]; P = [P[0]] + P + [P[-1]]
    d = f"M{P[1][0]:.0f} {P[1][1]:.0f}"
    for a, b, c, e in zip(P, P[1:], P[2:], P[3:]): d += f" C{b[0] + (c[0] - a[0]) / 6:.0f} {b[1] + (c[1] - a[1]) / 6:.0f} {c[0] - (e[0] - b[0]) / 6:.0f} {c[1] - (e[1] - b[1]) / 6:.0f} {c[0]:.0f} {c[1]:.0f}"
    return d
def _along(pts, f):
    n = len(pts) - 1; q = min(n - 1, int(f * n)); u = f * n - q; a, b = pts[q], pts[q + 1]; return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
def PERF(p, pts, w=70, cls="pf", dead=False, n=9, seed=3, fs=.62, op=1.0, hid=False, cols=None, amp=None):
    """el perfume visible: cinta de varias capas (.{p}-{cls} = trazos; .{p}-{cls}a/b/c = capas que ondulan) con florecitas sueltas .{p}-{cls}f. hid: nace oculta (revélala con PERFJS(t0=…)). dead: color y flores del perfume muerto"""
    c = cols or ((MUE, MUE2, MUE3) if dead else (VIO, VIO2, CRE)); am = w * .42 if amp is None else amp
    da = 'pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="' + ("1.1" if hid else "0") + '"'
    g = f'<g opacity="{op}">'
    for nm, dy, ph, ww, col, o in (("a", 0, 0.0, 1.0, c[0], .3), ("b", -w * .14, 1.3, .52, c[1], .42), ("c", w * .16, 2.6, .2, c[2], .72), ("c", -w * .3, 2.2, .06, c[2], .7)):
        g += f'<g class="{p}-{cls}{nm}"><path class="{p}-{cls}" d="{_cr(pts, dy, ph, am)}" {da} stroke="{col}" stroke-width="{w * ww:.0f}" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/></g>'
    r = R(seed)
    for k in range(n):
        x, y = _along(pts, (k + .5) / n); x += r.uniform(-w * .5, w * .5); y += r.uniform(-w * .75, w * .75); f = violeta if k % 2 else nardo
        g += f'<g class="{p}-{cls}f" opacity="{0 if hid else 1}">{f(round(x), round(y), round(fs * r.uniform(.75, 1.25), 2), r.randint(-60, 60), wilt=dead)}</g>'
    return g + '</g>'
def PERFJS(p, d, cls="pf", t0=None, dur=.8, amp=13, per=1.5, out=None, n=9, dx=26):
    """la cinta ondula (cada capa a su ritmo) y las flores flotan; con t0 se dibuja de principio a fin; con out se deshace hacia delante"""
    js = ""
    for k, nm in enumerate("abc"):
        q = per * (1 + .23 * k); js += FT(f".{p}-{cls}{nm}", {"y": -amp * (1 - .2 * k), "x": -5}, {"y": amp * (1 - .2 * k), "x": 5, "duration": q, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / q))}, 0)
    if n: js += FT(f".{p}-{cls}f", {"y": 10, "x": -dx / 2, "rotation": -14}, {"y": -12, "x": dx / 2, "rotation": 14, "duration": max(1.0, d), "ease": "sine.inOut", "stagger": .015}, 0)
    if t0 is not None:
        js += FT(f".{p}-{cls}", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": dur, "ease": "power1.inOut"}, t0)
        if n: js += FT(f".{p}-{cls}f", {"opacity": 0}, {"opacity": 1, "duration": .2, "stagger": round(dur * .75 / n, 3)}, t0 + dur * .2)
    if out is not None:
        js += TO(f".{p}-{cls}", {"strokeDashoffset": -1.1, "opacity": 0, "duration": .6, "ease": "power1.in"}, out) + (TO(f".{p}-{cls}f", {"opacity": 0, "duration": .3}, out + .2) if n else "")
    return js

# ---------------------------------------------------------------- la dama (cuerpo entero). ≈ 500 px de alto a s=1 (peineta incluida); con sombrilla ≈ 770
DAH = 500
def _volantes(w, y, n, col, op=.5, sw=3.4, dx=0):
    st = 2 * w / n; return f'<path d="M{-w + dx} {y} ' + "".join(f'q{st / 2:.1f} 13 {st:.1f} 0 ' for _ in range(n)) + f'" stroke="{col}" stroke-width="{sw}" fill="none" opacity="{op}" stroke-linecap="round"/>'
def sombrilla(i, x, y, s=1.0, rot=0, open_=1.0, L=300):
    """sombrilla de encaje: mango desde la mano (x,y) hacia arriba. ids {i} (gira en la mano), {i}-c (copa; scaleX abre y cierra desde la contera)"""
    n = 6; w = 205; st = 2 * w / n; ty = -L - 96; by = -L
    sc = "".join(f"q{-st / 2:.1f} -20 {-st:.1f} 0 " for _ in range(n))
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"><path d="M0 26 Q0 46 -14 44" stroke="#c9a86a" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M0 26 L0 {ty - 22}" stroke="#c9a86a" stroke-width="7" stroke-linecap="round"/>'
    g += f'<g id="{i}-c"' + (f' transform="scale({open_},1)"' if open_ != 1 else "") + f'><path d="M{-w} {by} C{-w * .8} {ty + 6} {-w * .3} {ty - 6} 0 {ty - 8} C{w * .3} {ty - 6} {w * .8} {ty + 6} {w} {by} {sc}Z" fill="{VES}"/>'
    for k, a in enumerate((-1, -.62, -.2, .2, .62)):
        b = (-.62, -.2, .2, .62, 1)[k]
        if k % 2 == 0: g += f'<path d="M0 {ty - 8} C{a * w * .5:.0f} {ty} {a * w * .86:.0f} {by - 40} {a * w:.0f} {by} Q{(a + b) / 2 * w:.0f} {by - 18} {b * w:.0f} {by} C{b * w * .86:.0f} {by - 40} {b * w * .5:.0f} {ty} 0 {ty - 8}Z" fill="{VES2}" opacity=".62"/>'
    g += f'<path d="M{-w} {by} C{-w * .8} {ty + 6} {-w * .3} {ty - 6} 0 {ty - 8}" stroke="{VIO2}" stroke-width="5" fill="none" opacity=".75"/>' + f'<path d="M{w} {by} {sc}" stroke="{ENC}" stroke-width="6" fill="none"/>' + "".join(f'<circle cx="{-w + st * (k + .5):.0f}" cy="{by - 2}" r="5" fill="{ENC}"/><circle cx="{-w + st * k:.0f}" cy="{by + 8}" r="6" fill="{ENC}"/>' for k in range(n)) + f'<circle cx="{w}" cy="{by + 8}" r="6" fill="{ENC}"/>'
    return g + f'<path d="M0 {ty - 6} L0 {ty - 34}" stroke="#e8c98a" stroke-width="8" stroke-linecap="round"/></g></g></g>'
def _encaje(pts_d, col=ENC, op=.55, sw=3): return f'<path d="{pts_d}" stroke="{col}" stroke-width="{sw}" fill="none" opacity="{op}" stroke-linecap="round" stroke-dasharray="1 9"/>'
def DAMA(i, p, x=0, y=0, s=1.0, face="back", flip=1, tint=None, par=True, shadow=True, rim=VIO2, veil=.96, prot=8, popen=1.0):
    """la Dama Tapada: saya ciruela de cola con volantes, peineta alta y mantilla negra de encaje que le tapa la cara, guantes y sombrilla. face: back | side (mira a +x) | front. No se le ven los pies: se desliza.
    ids {i}-pos > {i} > {i}-sk (falda), {i}-bd (cuerpo), {i}-vl (mantilla), {i}-hd (cabeza), {i}-um (sombrilla)"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip},{s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    if shadow: g += '<ellipse cx="0" cy="2" rx="150" ry="15" fill="#000" opacity=".38"/>'
    gl = "#cdbde6"
    if face == "side":
        g += (f'<g id="{i}-sk"><path d="M-20 -292 L26 -292 C44 -220 70 -110 92 -6 q-18 12 -36 0 q-18 12 -36 0 q-18 12 -36 0 q-18 12 -36 0 q-18 12 -36 0 q-18 12 -36 0 q-20 12 -44 2 C-170 -40 -110 -110 -78 -190 C-62 -236 -44 -270 -20 -292Z" fill="{VES}"/>'
              f'<path d="M26 -292 C44 -220 70 -110 92 -6 q-18 12 -36 0 C46 -100 20 -210 6 -292Z" fill="{VES2}" opacity=".55"/><path d="M-20 -292 C-58 -250 -84 -170 -120 -104 C-146 -62 -166 -34 -168 -4 q24 10 44 -2 C-104 -90 -50 -190 -20 -292Z" fill="{VESD}" opacity=".7"/>'
              f'<path d="M-118 -102 q30 26 62 8 q30 22 60 4 q34 18 62 -4" stroke="{ENC}" stroke-width="4" fill="none" opacity=".55"/><path d="M-148 -50 q34 26 66 8 q34 22 68 4 q42 18 94 -4" stroke="{ENC}" stroke-width="4" fill="none" opacity=".5"/>'
              f'<path d="M-168 -6 q22 12 44 2 q18 12 36 0 q18 12 36 0 q18 12 36 0 q18 12 36 0 q18 12 36 0 q18 12 36 0" stroke="{ENC}" stroke-width="4.4" fill="none" opacity=".75"/><path d="M-20 -292 C-58 -250 -84 -170 -120 -104 C-146 -62 -166 -34 -168 -6" stroke="{rim}" stroke-width="3.6" fill="none" opacity=".6"/></g>')
        g += f'<g id="{i}-bd"><path d="M-24 -384 Q4 -396 30 -380 Q40 -340 26 -288 L-20 -288 Q-34 -340 -24 -384Z" fill="{VES}"/><path d="M12 -392 Q34 -384 32 -350 Q32 -314 26 -288 L10 -288Z" fill="{VES2}" opacity=".5"/><path d="M-20 -290 Q4 -282 26 -290" stroke="{ENC}" stroke-width="5" fill="none" opacity=".7"/>'
        if par: g += sombrilla(f"{i}-um", 66, -318, 1.0, prot - 22, popen, 236)
        g += f'<path d="M4 -372 Q18 -322 66 -318" stroke="{VES2}" stroke-width="25" fill="none" stroke-linecap="round"/><path d="M42 -322 L66 -318" stroke="{gl}" stroke-width="20" fill="none" stroke-linecap="round"/><circle cx="68" cy="-320" r="12" fill="{gl}"/></g>'
        g += (f'<g id="{i}-hd"><path d="M-14 -480 Q2 -520 20 -510 L16 -468Z" fill="#c9a86a"/><g id="{i}-vl"><path d="M8 -500 C48 -500 62 -470 62 -436 C64 -404 66 -376 60 -346 Q46 -354 34 -340 Q20 -352 4 -336 Q-14 -350 -30 -318 Q-46 -330 -62 -262 Q-76 -274 -96 -230 C-104 -310 -74 -360 -60 -404 C-52 -462 -30 -500 8 -500Z" fill="#120c20" opacity="{veil}"/>'
              f'<path d="M20 -480 Q46 -458 46 -400 M-6 -490 Q-34 -420 -50 -300 M4 -494 Q-10 -420 -20 -330" stroke="#8a74b8" stroke-width="3" fill="none" opacity=".4"/><path d="M8 -500 C-30 -500 -52 -462 -60 -404 C-74 -360 -104 -310 -96 -230" stroke="{rim}" stroke-width="3.6" fill="none" opacity=".65"/>'
              f'<path d="M62 -436 C64 -404 66 -376 60 -346 Q46 -354 34 -340 Q20 -352 4 -336 Q-14 -350 -30 -318 Q-46 -330 -62 -262 Q-76 -274 -96 -230" stroke="{ENC}" stroke-width="4" fill="none" opacity=".75"/>{_encaje("M54 -358 Q34 -352 6 -348 Q-20 -350 -36 -330 Q-54 -320 -70 -274")}</g></g>')
        return g + '</g></g>'
    # de espaldas y de frente comparten la falda
    g += (f'<g id="{i}-sk"><path d="M-30 -292 L30 -292 C58 -214 104 -116 142 -6 q-24 14 -47 0 q-24 14 -47 0 q-24 14 -48 0 q-24 14 -47 0 q-24 14 -47 0 q-24 14 -48 0 C-104 -116 -58 -214 -30 -292Z" fill="{VES}"/>'
          f'<path d="M-30 -292 C-58 -214 -104 -116 -142 -6 q24 14 48 0 C-70 -110 -36 -210 -10 -292Z" fill="{VES2}" opacity=".6"/><path d="M30 -292 C58 -214 104 -116 142 -6 q-24 14 -47 0 C78 -110 40 -210 12 -292Z" fill="{VESD}" opacity=".75"/>'
          f'<path d="M-6 -284 Q-22 -150 -44 -8 M10 -284 Q20 -150 30 -4" stroke="{VESD}" stroke-width="6" fill="none" opacity=".5"/>{_volantes(94, -118, 6, ENC, .5)}{_volantes(120, -58, 7, ENC, .5)}{_volantes(142, -6, 8, ENC, .8, 4.4)}'
          f'<path d="M-30 -292 C-58 -214 -104 -116 -142 -8" stroke="{rim}" stroke-width="3.6" fill="none" opacity=".7"/></g>')
    g += f'<g id="{i}-bd"><path d="M-36 -384 Q0 -398 36 -384 L30 -290 Q0 -280 -30 -290Z" fill="{VES}"/><path d="M-36 -384 Q-20 -392 -8 -393 L-10 -286 L-30 -290Z" fill="{VES2}" opacity=".5"/>'
    if face == "back": g += f'<path d="M-9 -372 L9 -356 M9 -372 L-9 -356 M-8 -346 L8 -330 M8 -346 L-8 -330 M-7 -320 L7 -304 M7 -320 L-7 -304" stroke="{ENC}" stroke-width="2.6" opacity=".6"/><path d="M-26 -290 Q0 -264 26 -290 Q18 -252 34 -226 Q0 -246 -34 -226 Q-18 -252 -26 -290Z" fill="{VES2}"/>'
    else: g += f'<path d="M-20 -390 L0 -340 L20 -390" fill="#e7dcf2" opacity=".5"/><path d="M-22 -388 L0 -336 L22 -388" stroke="{ENC}" stroke-width="4" fill="none" stroke-dasharray="2 5" stroke-linecap="round"/><circle cx="0" cy="-332" r="8" fill="{VIO2}"/><circle cx="-2" cy="-334" r="3" fill="#fff" opacity=".8"/>'
    g += f'<path d="M-31 -290 Q0 -280 31 -290" stroke="{ENC}" stroke-width="5" fill="none" opacity=".7"/>'
    if par: g += sombrilla(f"{i}-um", 62, -334, 1.0, prot - 20, popen, 220)
    g += (f'<path d="M34 -374 Q78 -330 62 -334" stroke="{VES}" stroke-width="25" fill="none" stroke-linecap="round"/><path d="M34 -374 Q66 -336 62 -334" stroke="{VESD}" stroke-width="8" fill="none" opacity=".5"/><circle cx="62" cy="-336" r="13" fill="{gl}"/>'
          f'<path d="M-34 -374 Q-66 -330 -58 -268" stroke="{VES}" stroke-width="25" fill="none" stroke-linecap="round"/><path d="M-61 -300 Q-60 -280 -58 -262" stroke="{gl}" stroke-width="19" fill="none" stroke-linecap="round"/></g>')
    if face == "back":
        g += (f'<g id="{i}-hd"><path d="M-24 -478 Q-26 -516 0 -520 Q26 -516 24 -478Z" fill="#c9a86a"/><path d="M-14 -482 L-14 -508 M0 -482 L0 -512 M14 -482 L14 -508" stroke="#6a4e24" stroke-width="3"/><g id="{i}-vl"><path d="M0 -508 C-40 -508 -56 -474 -58 -436 C-66 -394 -98 -340 -94 -236 Q-80 -252 -64 -230 Q-48 -250 -32 -226 Q-16 -248 0 -224 Q16 -248 32 -226 Q48 -250 64 -230 Q80 -252 94 -236 C98 -340 66 -394 58 -436 C56 -474 40 -508 0 -508Z" fill="#120c20" opacity="{veil}"/>'
              f'<path d="M-20 -496 Q-44 -400 -60 -260 M0 -498 L0 -250 M20 -496 Q44 -400 60 -260 M-10 -470 Q-24 -380 -30 -250 M12 -470 Q26 -380 32 -252" stroke="#8a74b8" stroke-width="3" fill="none" opacity=".34"/>'
              f'<path d="M0 -508 C-40 -508 -56 -474 -58 -436 C-66 -394 -98 -340 -94 -236" stroke="{rim}" stroke-width="3.6" fill="none" opacity=".75"/><path d="M-94 -236 Q-80 -252 -64 -230 Q-48 -250 -32 -226 Q-16 -248 0 -224 Q16 -248 32 -226 Q48 -250 64 -230 Q80 -252 94 -236" stroke="{ENC}" stroke-width="4.4" fill="none" opacity=".85"/>{_encaje("M-86 -258 Q-62 -254 -46 -254 Q0 -246 46 -254 Q62 -254 86 -258")}{_encaje("M-84 -274 Q-60 -272 -44 -270 Q0 -264 44 -270 Q60 -272 84 -274", op=.35)}</g></g>')
    else:
        g += (f'<g id="{i}-hd"><path d="M-24 -478 Q-26 -516 0 -520 Q26 -516 24 -478Z" fill="#c9a86a"/><g id="{i}-vl"><path d="M0 -508 C-42 -508 -58 -472 -60 -436 C-66 -394 -94 -344 -90 -262 Q-74 -276 -62 -256 C-60 -300 -54 -340 -48 -352 Q0 -330 48 -352 C54 -340 60 -300 62 -256 Q74 -276 90 -262 C94 -344 66 -394 60 -436 C58 -472 42 -508 0 -508Z" fill="#120c20" opacity="{veil}"/>'
              f'<ellipse cx="0" cy="-430" rx="33" ry="42" fill="#4a3c66" opacity=".28"/><path d="M-22 -494 Q-40 -430 -38 -356 M0 -496 L0 -350 M22 -494 Q40 -430 38 -356" stroke="#8a74b8" stroke-width="3" fill="none" opacity=".4"/>'
              f'<path d="M0 -508 C-42 -508 -58 -472 -60 -436 C-66 -394 -94 -344 -90 -262" stroke="{rim}" stroke-width="3.6" fill="none" opacity=".75"/><path d="M-52 -356 Q-40 -342 -26 -346 Q-12 -330 0 -340 Q12 -330 26 -346 Q40 -342 52 -356" stroke="{ENC}" stroke-width="4.4" fill="none" opacity=".9"/>{_encaje("M-50 -370 Q0 -350 50 -370")}</g></g>')
    return g + '</g></g>'
def DAMJS(i, d, amp=9, per=1.6, um=3, sk=2.2):
    """no camina: se desliza. Falda y mantilla ondean, la sombrilla se mece"""
    js = FT(f"#{i}", {"y": 0}, {"y": -amp, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0) + FT(f"#{i}-sk", {"skewX": -sk, "svgOrigin": "0 -290"}, {"skewX": sk, "duration": per * .7, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * .7)))}, 0)
    js += FT(f"#{i}-vl", {"skewX": sk * .8, "svgOrigin": "0 -500"}, {"skewX": -sk * .8, "duration": per * .85, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * .85)))}, 0)
    if um: js += FT(f"#{i}-um", {"rotation": -um, "svgOrigin": "0 0"}, {"rotation": um, "duration": per * 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * 1.2)))}, 0)
    return js

# ---------------------------------------------------------------- la dama en primer plano
def CRANEO(i, x=0, y=0, s=1.0, rot=0, flower=True, col=("#efe8d2", "#c9c0a6", "#8d8672"), eye="#07060c"):
    """calavera limpia, sin crudeza (≈ 250 × 350 px a s=1; centro de la cara en (0,0)). ids {i}, {i}-jw (mandíbula: baja con y), {i}-ey (brillo hondo de las cuencas)"""
    a, b, c = col
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}">'
    g += f'<g id="{i}-jw"><path d="M-74 66 C-76 104 -58 148 -30 160 Q0 169 30 160 C58 148 76 104 74 66 L54 80 C54 104 46 118 30 122 L-30 122 C-46 118 -54 104 -54 80Z" fill="{b}"/><path d="M-30 160 Q0 169 30 160 C44 154 56 138 64 118 Q40 144 0 144 Q-40 144 -64 118 C-56 138 -44 154 -30 160Z" fill="{c}" opacity=".6"/>' + "".join(f'<rect x="{-34 + k * 11.6:.1f}" y="101" width="10" height="20" rx="4" fill="{a}"/>' for k in range(6)) + '</g>'
    g += f'<path d="M0 -168 C-82 -168 -122 -112 -118 -44 C-116 -10 -104 8 -100 30 C-96 54 -82 62 -66 68 C-56 74 -56 92 -44 96 L44 96 C56 92 56 74 66 68 C82 62 96 54 100 30 C104 8 116 -10 118 -44 C122 -112 82 -168 0 -168Z" fill="{a}"/>'
    g += f'<path d="M0 -168 C82 -168 122 -112 118 -44 C116 -10 104 8 100 30 C96 54 82 62 66 68 C56 74 56 92 44 96 L20 96 C44 60 84 20 84 -40 C84 -110 50 -150 0 -168Z" fill="{b}" opacity=".7"/><path d="M-100 30 C-92 20 -80 20 -62 30 Q-72 50 -66 68 C-82 62 -96 54 -100 30Z M100 30 C92 20 80 20 62 30 Q72 50 66 68 C82 62 96 54 100 30Z" fill="{c}" opacity=".55"/>'
    g += f'<path d="M-90 -30 C-92 -66 -66 -74 -48 -70 C-26 -66 -16 -44 -20 -18 C-24 6 -42 16 -60 14 C-80 10 -90 -8 -90 -30Z M90 -30 C92 -66 66 -74 48 -70 C26 -66 16 -44 20 -18 C24 6 42 16 60 14 C80 10 90 -8 90 -30Z" fill="{eye}"/><path d="M-90 -34 C-90 -66 -66 -74 -48 -70 C-34 -67 -24 -56 -21 -40 M90 -34 C90 -66 66 -74 48 -70 C34 -67 24 -56 21 -40" stroke="{c}" stroke-width="6" fill="none" opacity=".8"/>'
    g += f'<g id="{i}-ey" opacity="0"><circle cx="-54" cy="-26" r="9" fill="{VIO2}"/><circle cx="54" cy="-26" r="9" fill="{VIO2}"/><circle cx="-54" cy="-26" r="4" fill="#fff"/><circle cx="54" cy="-26" r="4" fill="#fff"/></g>'
    g += f'<path d="M0 8 C-8 14 -20 34 -16 46 Q-8 52 -2 40 L2 40 Q8 52 16 46 C20 34 8 14 0 8Z" fill="{eye}"/>' + "".join(f'<rect x="{-41 + k * 11.9:.1f}" y="76" width="10.6" height="25" rx="4" fill="{a}"/><path d="M{-30 + k * 11.9:.1f} 78 l0 20" stroke="{c}" stroke-width="2" opacity=".7"/>' for k in range(7))
    g += f'<path d="M34 -160 l-10 26 l14 14 l-8 24" stroke="{c}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity=".8"/><path d="M-84 -110 Q-54 -150 -6 -154" stroke="#fff" stroke-width="9" fill="none" stroke-linecap="round" opacity=".5"/>'
    if flower: g += violeta(-98, -96, 1.15, -20, wilt=True) + nardo(-78, -132, .95, 10, wilt=True)
    return g + '</g></g>'
def _red(i, col="#a48fd0", op=.3, st=17):
    """trama de tul con florecitas para la mantilla de primer plano"""
    return (f'<pattern id="{i}-tu" width="{st * 4}" height="{st * 4}" patternUnits="userSpaceOnUse"><path d="' + " ".join(f"M{a} 0 L{a + st * 4} {st * 4} M{a + st * 4} 0 L{a} {st * 4}" for a in (-st * 2, 0, st * 2)) + f'" stroke="{col}" stroke-width="1.3" opacity="{op}"/><g fill="{col}" opacity="{op + .22}">' + "".join(f'<circle cx="{st * 2 + 7 * math.cos(q * 1.257):.1f}" cy="{st * 2 + 7 * math.sin(q * 1.257):.1f}" r="3.6"/>' for q in range(5)) + '</g></pattern>')
def _festón(x0, x1, y, n, dy=0, h=22):
    st = (x1 - x0) / n; return "".join(f'q{st / 2:.1f} {h + dy / n:.1f} {st:.1f} {dy / n:.1f} ' for _ in range(n))
def guante(i, x, y, s=1.0, flip=1, rot=0, col=("#d8cbea", "#a996c6", "#7d6a9c")):
    """mano enguantada que pellizca el velo (dedos hacia arriba y adentro). origen = punta de los dedos"""
    a, b, c = col
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s * flip},{s})"><g id="{i}"><path d="M150 900 C110 600 20 300 -2 172 L70 140 C104 280 220 560 290 900Z" fill="{a}"/><path d="M236 900 C180 600 80 300 48 150 L70 140 C104 280 220 560 290 900Z" fill="{b}"/><path d="M52 372 Q96 372 138 344 M64 412 Q110 412 154 382" stroke="{c}" stroke-width="5" fill="none" opacity=".5"/><path d="M-4 176 Q34 172 72 142" stroke="{c}" stroke-width="5" fill="none" opacity=".6"/>'
    g += f'<path d="M-4 176 C-24 140 -30 104 -14 78 C6 58 48 66 62 92 C74 114 76 130 70 142 C50 160 20 176 -4 176Z" fill="{a}"/>'
    for (x0, y0, x1, y1, x2, y2, w) in ((50, 96, 40, 40, 6, 12, 27), (28, 86, 14, 36, -4, 6, 27), (4, 88, -12, 44, -10, 4, 25), (62, 112, 66, 60, 30, 30, 24)): g += f'<path d="M{x0} {y0} Q{x1} {y1} {x2} {y2}" stroke="{c}" stroke-width="{w + 4}" fill="none" stroke-linecap="round" opacity=".55"/><path d="M{x0} {y0} Q{x1} {y1} {x2} {y2}" stroke="{a}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'
    return g + f'<path d="M-14 120 Q-34 70 -6 8" stroke="{b}" stroke-width="25" fill="none" stroke-linecap="round"/><path d="M6 206 Q44 200 82 170" stroke="{ENC}" stroke-width="7" fill="none" stroke-dasharray="2 9" stroke-linecap="round"/></g></g>'
def DAMAB(i, p, x=540, y=700, s=1.0, tint=None, veil=.9, skull=0.0, void=True, comb=True, gem=VIO2, lift=0, eyes=False):
    """la Dama en primer plano, de frente. centro de la cara en (x,y); ≈ 760 px de ancho en los hombros a s=1. Capas de atrás hacia delante: {i}-bk (mantilla y hombros), el vacío, {i}-sg (calavera, opacidad = skull), {i}-vf (velo que tapa la cara: se levanta con LIFTV).
    lift=1: velo ya levantado"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><defs>{_red(i)}<radialGradient id="{i}-vd"><stop offset="0" stop-color="#000"/><stop offset=".72" stop-color="#04030a"/><stop offset="1" stop-color="#1a1230"/></radialGradient><linearGradient id="{i}-vg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c1430"/><stop offset="1" stop-color="#0d0918"/></linearGradient></defs><g id="{i}">'
    g += f'<g id="{i}-bk">'
    if comb: g += '<path d="M-74 -196 C-150 -250 -138 -336 -92 -330 Q-78 -356 -48 -344 Q-30 -370 0 -358 Q30 -370 48 -344 Q78 -356 92 -330 C138 -336 150 -250 74 -196Z" fill="#c9a86a"/><path d="M-74 -196 C-150 -250 -138 -336 -92 -330 Q-78 -356 -48 -344 Q-30 -370 0 -358 Q30 -370 48 -344 Q78 -356 92 -330 C138 -336 150 -250 74 -196" stroke="#f3dca4" stroke-width="6" fill="none"/>' + "".join(f'<path d="M{a} -206 C{a * 1.5:.0f} -240 {a * 1.7:.0f} -270 {a * 1.25:.0f} -300 C{a * .9:.0f} -276 {a * .8:.0f} -240 {a} -206Z" fill="#5a4220"/>' for a in (-62, -36, 36, 62)) + '<path d="M0 -206 C-16 -240 -16 -280 0 -312 C16 -280 16 -240 0 -206Z" fill="#5a4220"/>' + "".join(f'<circle cx="{a}" cy="{b_}" r="7" fill="#fff0c8"/>' for a, b_ in ((-94, -312), (-48, -326), (0, -338), (48, -326), (94, -312)))
    g += f'<path d="M-330 1400 L-330 900 C-350 620 -330 440 -210 368 C-150 336 -96 320 -80 260 L80 260 C96 320 150 336 210 368 C330 440 350 620 330 900 L330 1400Z" fill="{VES}"/><path d="M-330 1400 L-330 900 C-350 620 -330 440 -210 368 C-180 352 -150 340 -126 326 C-190 460 -210 700 -200 900 L-200 1400Z" fill="{VES2}" opacity=".5"/><path d="M330 1400 L330 900 C350 620 330 440 210 368 L150 340 C210 460 220 700 210 900 L210 1400Z" fill="{VESD}" opacity=".7"/>'
    g += f'<path d="M-84 200 L84 200 L92 320 Q0 372 -92 320Z" fill="{VESD}"/><path d="M-88 214 Q0 250 88 214 M-90 246 Q0 284 90 246 M-92 280 Q0 320 92 280" stroke="{ENC}" stroke-width="5" fill="none" opacity=".45" stroke-dasharray="3 8" stroke-linecap="round"/><path d="M-120 330 Q0 420 120 330 L60 520 L0 560 L-60 520Z" fill="{ENC}" opacity=".2"/><path d="M-120 330 Q0 420 120 330" stroke="{ENC}" stroke-width="7" fill="none" opacity=".8" stroke-dasharray="2 11" stroke-linecap="round"/><ellipse cx="0" cy="352" rx="24" ry="30" fill="#e8c98a"/><ellipse cx="0" cy="352" rx="17" ry="22" fill="{gem}"/><ellipse cx="-5" cy="344" rx="5" ry="7" fill="#fff" opacity=".8"/>'
    mant = "M0 -236 C-128 -236 -172 -140 -178 -30 C-186 90 -260 210 -300 330 C-340 470 -330 640 -318 760 Q-286 720 -258 760 C-252 600 -226 430 -168 300 C-140 236 -128 170 -126 60 C-126 -40 -110 -150 0 -150 C110 -150 126 -40 126 60 C128 170 140 236 168 300 C226 430 252 600 258 760 Q286 720 318 760 C330 640 340 470 300 330 C260 210 186 90 178 -30 C172 -140 128 -236 0 -236Z"
    g += f'<path d="{mant}" fill="url(#{i}-vg)"/><path d="{mant}" fill="url(#{i}-tu)"/><path d="M0 -236 C-128 -236 -172 -140 -178 -30 C-186 90 -260 210 -300 330 C-340 470 -330 640 -318 760" stroke="{VIO2}" stroke-width="7" stroke-linecap="round" fill="none" opacity=".7"/><path d="M-126 60 C-128 170 -140 236 -168 300 C-226 430 -252 600 -258 760 M126 60 C128 170 140 236 168 300 C226 430 252 600 258 760" stroke="{ENC}" stroke-width="6" fill="none" opacity=".7" stroke-dasharray="2 10" stroke-linecap="round"/></g>'
    if void: g += f'<path d="M0 -160 C-112 -160 -132 -50 -130 50 C-128 150 -70 226 0 232 C70 226 128 150 130 50 C132 -50 112 -160 0 -160Z" fill="url(#{i}-vd)"/>'
    g += f'<g id="{i}-sg" opacity="{skull}">{CRANEO(f"{i}-cr", 0, 18, .92)}</g>'
    vf = f"M0 -240 C-132 -240 -174 -140 -178 -30 C-180 70 -196 170 -214 268 " + _festón(-214, 214, 268, 9, 0, 30) + "C196 170 180 70 178 -30 C174 -140 132 -240 0 -240Z"
    g += f'<g id="{i}-vf"' + (' transform="translate(0,-232) scale(.82,.2) translate(0,232)"' if lift else "") + f'><path d="{vf}" fill="url(#{i}-vg)" opacity="{veil}"/><path d="{vf}" fill="url(#{i}-tu)"/><path d="M-96 -190 C-128 -60 -132 100 -140 268 M-34 -222 C-50 -60 -48 100 -52 276 M34 -222 C50 -60 48 100 52 276 M96 -190 C128 -60 132 100 140 268" stroke="#b9a2e2" stroke-width="5" fill="none" opacity=".2"/>'
    g += f'<path d="M-214 268 {_festón(-214, 214, 268, 9, 0, 30)}" stroke="{ENC}" stroke-width="8" fill="none" opacity=".95" stroke-linecap="round"/><path d="M-206 236 {_festón(-206, 206, 236, 9, 0, 26)}" stroke="{ENC}" stroke-width="5" fill="none" opacity=".6" stroke-dasharray="2 9" stroke-linecap="round"/>' + "".join(f'<g transform="translate({-190 + k * 47.6:.0f},{262})" fill="{ENC}" opacity=".8">' + "".join(f'<circle cx="{8 * math.cos(q * 1.257):.1f}" cy="{8 * math.sin(q * 1.257):.1f}" r="4.4"/>' for q in range(5)) + '</g>' for k in range(9))
    g += f'<path d="M0 -240 C-132 -240 -174 -140 -178 -30 C-180 70 -196 170 -214 268" stroke="{VIO2}" stroke-width="7" stroke-linecap="round" fill="none" opacity=".6"/></g>'
    return g + '</g></g>'
def LIFTV(i, t0, dur=1.0, a=1.0, b=.2, ease="power2.inOut"):
    """el velo se recoge hacia la frente"""
    return FT(f"#{i}-vf", {"scaleY": a, "scaleX": 1 - .18 * (1 - a) / .8, "svgOrigin": "0 -232"}, {"scaleY": b, "scaleX": 1 - .18 * (1 - b) / .8, "duration": dur, "ease": ease}, t0)
def DABJS(i, d, per=1.7, sway=1.4):
    """respira apenas y el velo ondea"""
    return FT(f"#{i}-bk", {"y": 0}, {"y": -6, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0) + FT(f"#{i}", {"rotation": -sway / 2, "svgOrigin": "0 400"}, {"rotation": sway / 2, "duration": per * 1.3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per * 1.3)))}, 0)

# ---------------------------------------------------------------- Guayaquil antiguo
GQ = {   # paredes de tabla (3) · sombra del soportal · madera de postes · chazas · teja · filo de teja · suelo (lejos, cerca, huella, brillo) · cerro (color, filo) · bruma
    "g_noche": dict(w=("#3b3f70", "#46406e", "#343d68"), so="#10122a", po="#6a5f8c", ch="#54709a", te="#2c2148", tf="#7d6aa8", su=("#25264c", "#0e0f24", "#1a1b3a", "#5f63a0"), ce=("#141740", "#5a5aa0"), nb="#a9a6e0", lz="#ffcf7a"),
    "g_muer":  dict(w=("#33403e", "#3c4642", "#2c3a3a"), so="#0c1212", po="#5f6b5e", ch="#4a6058", te="#222a28", tf="#6d7c68", su=("#26302c", "#0c1110", "#18201d", "#6c7c68"), ce=("#141d1c", "#5a6c5a"), nb="#a8b89c", lz="#c8d49a"),
    "g_amb":   dict(w=("#8a5a3e", "#96643e", "#7c5038"), so="#22120c", po="#b98654", ch="#6a7a5a", te="#5a2c1e", tf="#c88a4e", su=("#5a3824", "#22120b", "#402616", "#d09a58"), ce=("#3a1c1e", "#a8603a"), nb="#f0c890", lz="#ffd88a"),
    "g_alba":  dict(w=("#c9bfb8", "#bfc4c8", "#d2c0a8"), so="#5a5258", po="#8c7a6c", ch="#6e8a94", te="#8a5a4c", tf="#d8b09a", su=("#a89a92", "#6c6264", "#8a7e7a", "#f0e0d0"), ce=("#7a86a0", "#d8c4c0"), nb="#ffffff", lz="#ffe2a8"),
    "g_hoy":   dict(w=("#4a3a78", "#3a4a80", "#5a3a70"), so="#120f2a", po="#7a6aa8", ch="#5a8ab0", te="#2a1f4c", tf="#8a78c0", su=("#2a2654", "#100e26", "#1c1a3e", "#8a7ad0"), ce=("#1c1748", "#6a58b0"), nb="#c0a8f0", lz="#ffe0a0"),
}
def chaza(x, y, w, h, col, lit=0, light="#ffcf7a", i=None, open_=1.0):
    """ventana de chazas (persianas de madera): dos hojas con lamas; (x,y) = esquina superior izquierda. lit = opacidad de la luz de adentro ({i}-in)"""
    g = f'<rect x="{x - 8}" y="{y - 8}" width="{w + 16}" height="{h + 16}" fill="#000" opacity=".35"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0b0c1c"/><rect' + (f' id="{i}-in"' if i else "") + f' x="{x}" y="{y}" width="{w}" height="{h}" fill="{light}" opacity="{lit}"/>'
    hw = w / 2 - 3
    for sx in (x, x + w / 2 + 3):
        g += f'<rect x="{sx}" y="{y}" width="{hw}" height="{h}" fill="none" stroke="{col}" stroke-width="8"/>' + "".join(f'<path d="M{sx + 5} {y + q} L{sx + hw - 5} {y + q}" stroke="{col}" stroke-width="6" opacity=".9"/>' for q in range(14, int(h) - 6, 13))
    return g
def CASAG(i, p, x, y, w=460, pal="g_noche", v=0, lit=(), h1=330, h2=300, door=True, n=3, old=False, sign=None, glow=True, dop=0):
    """casa de madera guayaquileña en alzado (≈ 700 px de alto): soportal con postes, piso alto de tablas con chazas, balcón corrido y techo de teja. Base en (x..x+w, y).
    lit: índices de ventanas altas encendidas ({i}v{k}-in) y «d» = puerta con luz ({i}-dl). old: casa abandonada (tablas caídas, chazas rotas, hiedra). sign: letrero bajo el soportal"""
    c = GQ[pal]; wa = c["w"][v % 3]; r = R(v * 11 + int(x) % 17 + 3)
    g = f'<rect x="{x}" y="{y - h1}" width="{w}" height="{h1}" fill="{wa}"/><rect x="{x}" y="{y - h1}" width="{w}" height="{h1}" fill="{c["so"]}" opacity=".62"/><rect x="{x}" y="{y - h1}" width="{w}" height="70" fill="#000" opacity=".45"/>'
    g += "".join(f'<path d="M{x + q} {y - h1 + 30} L{x + q} {y}" stroke="#000" stroke-width="3" opacity=".22"/>' for q in range(26, int(w), 34))
    if door:
        dx = x + w * (.5 if n % 2 == 0 else .64); on = "d" in lit
        g += f'<rect x="{dx - 62}" y="{y - 246}" width="124" height="246" fill="{c["po"]}" opacity=".8"/><rect x="{dx - 52}" y="{y - 236}" width="104" height="236" fill="#0b0c1a"/><rect id="{i}-dl" x="{dx - 52}" y="{y - 236}" width="104" height="236" fill="{c["lz"]}" opacity="{.95 if on else 0}"/>'
        g += f'<g transform="translate({dx - 52},{y - 236})"><g id="{i}-dr"' + (' transform="scale(.16,1)"' if on and not dop else "") + f'><rect width="104" height="236" fill="{c["so"]}"/><rect x="8" y="8" width="88" height="100" fill="{c["po"]}" opacity=".45"/><rect x="8" y="122" width="88" height="104" fill="{c["po"]}" opacity=".45"/><circle cx="90" cy="124" r="6" fill="{c["tf"]}"/></g></g>'
        g += chaza(x + w * .16, y - 226, 96, 120, c["ch"], .75 if "w" in lit else 0, c["lz"], f"{i}w")
    # piso alto en voladizo
    X, W_, Y = x - 16, w + 32, y - h1
    g += f'<rect x="{X}" y="{Y - h2}" width="{W_}" height="{h2}" fill="{wa}"/>' + "".join(f'<path d="M{X} {Y - q} L{X + W_} {Y - q}" stroke="#000" stroke-width="3" opacity=".2"/>' for q in range(24, h2, 26)) + f'<rect x="{X}" y="{Y - h2}" width="{W_}" height="44" fill="#000" opacity=".28"/>'
    for k in range(n):
        wx = X + W_ * (k + .5) / n - 48; broken = old and k % 2 == 0
        g += (f'<g transform="rotate(4 {wx + 48:.0f} {Y - 200})">' if broken else "") + chaza(round(wx), Y - h2 + 62, 96, 150, c["ch"], .9 if k in lit else 0, c["lz"], f"{i}v{k}") + ("</g>" if broken else "")
        if broken: g += f'<path d="M{wx - 14:.0f} {Y - h2 + 90} L{wx + 112:.0f} {Y - h2 + 176} M{wx - 10:.0f} {Y - h2 + 186} L{wx + 110:.0f} {Y - h2 + 118}" stroke="{c["po"]}" stroke-width="17" stroke-linecap="round"/>'
    # balcón
    g += f'<rect x="{X - 8}" y="{Y - 84}" width="{W_ + 16}" height="11" rx="4" fill="{c["po"]}"/><rect x="{X - 8}" y="{Y - 8}" width="{W_ + 16}" height="20" fill="{c["po"]}"/><rect x="{X - 8}" y="{Y + 10}" width="{W_ + 16}" height="12" fill="#000" opacity=".4"/>'
    for q in range(int(W_ / 24) + 1):
        if old and q % 5 in (1, 2): continue
        g += f'<rect x="{X - 4 + q * (W_ / int(W_ / 24)) - 3:.0f}" y="{Y - 76}" width="7" height="70" fill="{c["po"]}" opacity=".85"/>'
    # teja
    ry = Y - h2; m = int(W_ / 34)
    g += f'<path d="M{X - 30} {ry + 14} L{X + W_ + 30} {ry + 14} L{X + W_ - 8} {ry - 84} L{X + 8} {ry - 84}Z" fill="{c["te"]}"/>' + "".join(f'<path d="M{X + 8 + (W_ - 16) * q / m:.0f} {ry - 82} L{X - 28 + (W_ + 56) * q / m:.0f} {ry + 14}" stroke="{c["tf"]}" stroke-width="9" stroke-linecap="round" opacity=".42"/>' for q in range(m + 1) if not (old and q % 6 in (2, 3))) + f'<path d="M{X - 30} {ry + 15} L{X + W_ + 30} {ry + 15}" stroke="{c["tf"]}" stroke-width="7" opacity=".7"/>'
    # postes del soportal
    pn = max(2, round(w / 180))
    for q in range(pn + 1):
        px = x + 4 + (w - 26) * q / pn
        g += f'<rect x="{px:.0f}" y="{y - h1 + 20}" width="22" height="{h1 - 20}" fill="{c["po"]}"/><rect x="{px + 14:.0f}" y="{y - h1 + 20}" width="8" height="{h1 - 20}" fill="#000" opacity=".25"/><path d="M{px - 34:.0f} {y - h1 + 22} Q{px:.0f} {y - h1 + 26} {px + 2:.0f} {y - h1 + 74} L{px + 20:.0f} {y - h1 + 74} Q{px + 22:.0f} {y - h1 + 26} {px + 56:.0f} {y - h1 + 22}Z" fill="{c["po"]}"/><rect x="{px - 6:.0f}" y="{y - 22}" width="34" height="22" fill="{c["so"]}"/>'
    if sign: g += f'<path d="M{x + w * .3:.0f} {y - h1 + 24} l0 26 M{x + w * .7:.0f} {y - h1 + 24} l0 26" stroke="{c["tf"]}" stroke-width="4"/><rect x="{x + w * .5 - 120:.0f}" y="{y - h1 + 48}" width="240" height="60" rx="6" fill="#3a2230"/><rect x="{x + w * .5 - 114:.0f}" y="{y - h1 + 54}" width="228" height="48" rx="4" fill="none" stroke="{c["tf"]}" stroke-width="3"/><text x="{x + w * .5:.0f}" y="{y - h1 + 92}" font-family="Oswald" font-weight="600" font-size="38" letter-spacing="5" text-anchor="middle" fill="{c["lz"]}" data-layout-ignore="">{sign}</text>'
    if old: g += "".join(f'<path d="M{x + q} {y - h1 - r.randint(0, 40)} q{r.randint(-30, 30)} {r.randint(60, 110)} {r.randint(-24, 24)} {r.randint(150, 240)}" stroke="#2c4438" stroke-width="{r.randint(6, 11)}" fill="none" stroke-linecap="round"/>' for q in (30, 66, w - 60, w - 24, int(w * .45))) + f'<path d="M{X + 30} {Y - 6} l120 130" stroke="{c["po"]}" stroke-width="16" stroke-linecap="round"/>'
    if "d" in lit and glow: g += f'<ellipse cx="{dx:.0f}" cy="{y + 22}" rx="190" ry="34" fill="{c["lz"]}" opacity=".3" class="{p}-dg"/>'
    return g
def CERRO(p, y, pal="g_noche", seed=4, dx=0, s=1.0, n=26, cls="ce", lit=True):
    """cerro Santa Ana con casitas y luces trepando. y = base"""
    c = GQ[pal]; r = R(seed); X = lambda q: 540 + dx + (q - 540) * s; Y_ = lambda q: y - q * s
    g = f'<g class="{p}-{cls}"><path d="M{X(-140):.0f} {y + 20} C{X(60):.0f} {Y_(60):.0f} {X(190):.0f} {Y_(270):.0f} {X(370):.0f} {Y_(318):.0f} C{X(500):.0f} {Y_(350):.0f} {X(600):.0f} {Y_(300):.0f} {X(740):.0f} {Y_(190):.0f} C{X(880):.0f} {Y_(96):.0f} {X(1040):.0f} {Y_(80):.0f} {X(1240):.0f} {y + 20}Z" fill="{c["ce"][0]}"/><path d="M{X(-140):.0f} {y + 20} C{X(60):.0f} {Y_(60):.0f} {X(190):.0f} {Y_(270):.0f} {X(370):.0f} {Y_(318):.0f} C{X(500):.0f} {Y_(350):.0f} {X(600):.0f} {Y_(300):.0f} {X(740):.0f} {Y_(190):.0f} C{X(880):.0f} {Y_(96):.0f} {X(1040):.0f} {Y_(80):.0f} {X(1240):.0f} {y + 20}" stroke="{c["ce"][1]}" stroke-width="4" fill="none" opacity=".6"/>'
    for k in range(n):
        f = r.random(); hx = 150 + f * 600; top = 318 * math.exp(-((hx - 410) / 270) ** 2); hy = top * r.uniform(.12, .86); z = r.uniform(.7, 1.15) * s; q = c["w"][k % 3]
        g += f'<g transform="translate({X(hx):.0f},{Y_(hy):.0f}) scale({z:.2f})"><rect x="-19" y="-24" width="38" height="24" fill="{q}"/><path d="M-24 -22 L0 -40 L24 -22Z" fill="{c["te"]}"/>' + (f'<rect class="{p}-vq" x="-6" y="-17" width="10" height="11" fill="{c["lz"]}" opacity=".9"/>' if lit and k % 3 else "") + '</g>'
    return g + f'<path d="M{X(404):.0f} {Y_(318):.0f} l0 {-46 * s:.0f} M{X(388):.0f} {Y_(350):.0f} l{32 * s:.0f} 0" stroke="{c["ce"][1]}" stroke-width="{5 * s:.0f}"/></g>'
def TIERRAG(p, y0, pal="g_noche", vx=540, seed=3, charcos=((250, 1690, 170), (800, 1830, 210)), y1=1930, refl=None):
    """calle de tierra apisonada: huellas de carreta que fugan a (vx, y0) y charcos que reflejan la luz (.{p}-ch)"""
    c = GQ[pal]; a, b, h, br = c["su"]; r = R(seed)
    g = f'<linearGradient id="{p}-su" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient><rect x="-60" y="{y0}" width="1200" height="{y1 - y0}" fill="url(#{p}-su)"/>'
    H = y1 - y0
    for k in range(34):
        f = r.random() ** .7; y = y0 + 14 + f * H; w = 16 + 80 * f; g += f'<ellipse cx="{r.randint(-40, 1120)}" cy="{y:.0f}" rx="{w * r.uniform(.6, 1.3):.0f}" ry="{2 + 6 * f:.1f}" fill="{h if k % 3 else br}" opacity="{.55 if k % 3 else .16}"/>'
    for x1 in (vx - 360, vx + 300): g += f'<path d="M{vx + (x1 - vx) * .16:.0f} {y0 + 6} Q{vx + (x1 - vx) * .4:.0f} {y0 + H * .4:.0f} {x1} {y1}" stroke="{h}" stroke-width="{H * .045:.0f}" fill="none" opacity=".6"/>'
    for k, (cx, cy, rx) in enumerate(charcos): g += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{rx * .15:.0f}" fill="#05060f" opacity=".55"/><g class="{p}-ch"><ellipse cx="{cx}" cy="{cy - 2}" rx="{rx * .95:.0f}" ry="{rx * .125:.0f}" fill="{refl or PAL[pal]["sky"][2]}" opacity=".5"/><path d="M{cx - rx * .6:.0f} {cy - 4} l{rx * .7:.0f} 0 M{cx - rx * .1:.0f} {cy + 5} l{rx * .5:.0f} 0" stroke="{br}" stroke-width="4" stroke-linecap="round" opacity=".7"/></g>'
    return g
def CALLE_G(p, pal="g_noche", seed=3, base=1480, casas=None, moon_xy=None, sun_xy=None, hill=(1.0, 0), stars_n=80, charcos=((250, 1690, 170), (800, 1830, 210)), fogs=True, ay=0):
    """calle de Guayaquil antiguo en alzado: cielo, cerro Santa Ana (.ce), casas de madera con soportal, calle de tierra. casas = [dict(x=, w=, v=, lit=…)] → ids {p}a, {p}b…"""
    c = GQ[pal]; s = defs(p, pal) + sky(p, pal) + (stars(p, seed, stars_n, 760) if stars_n and pal != "g_alba" else "")
    if moon_xy: s += moon(p, *moon_xy)
    if sun_xy: s += sun(p, *sun_xy)
    s += wisps(p, seed + 9, [240, 380, 520], c["nb"], .14)
    if hill: s += CERRO(p, base - 640, pal, seed + 1, hill[1], hill[0])
    for q, k in enumerate(casas if casas is not None else [dict(x=-120, w=520, v=0, lit=(1,)), dict(x=440, w=460, v=1, lit=()), dict(x=944, w=400, v=2, lit=(0,))]): k = dict(k); s += CASAG(f"{p}{'abcdef'[q]}", p, k.pop("x"), base, k.pop("w"), pal, **k)
    s += TIERRAG(p, base - 2, pal, 540, seed, charcos) + f'<path d="M-40 {base} L1120 {base}" stroke="{c["po"]}" stroke-width="12" opacity=".55"/>'
    return s + (fog(p, [base - 40, base + 120], .16, c["nb"]) if fogs else "")
def CGJS(p, d, fogs=True, hill=True): return FT(f".{p}-wisp", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + (PAR(p, "ce", -9, 9, d) if hill else "") + (FOG(p, 130) if fogs else "") + FT(f".{p}-ch", {"opacity": .6}, {"opacity": 1, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .8))}, 0)
def CALLEJON(p, pal="g_noche", vy=1120, cam=1.7, F=1000, half=2.5, seed=2, lit=((1, -1), (2, 1)), lamps=((1, 1),), zfar=26, moon_xy=None, stars_n=90, hill=True, fogs=True, charcos=((330, .2), (720, .42)), dark=0):
    """callejón en fuga: casas de madera con el piso alto volado sobre el soportal, postes a los dos lados, tierra con charcos y faroles colgados del alero. Punto de fuga (540, vy). Suelo a la profundidad Z: y = vy + F·cam/Z.
    lit = {(tramo, lado)} con ventanas altas encendidas (.{p}-vl{tramo}{L|R}); lamps = {(tramo, lado)} faroles (.{p}-fz)"""
    c = GQ[pal]; r = R(seed); vx = 540
    pr = lambda X, Y, Z: (vx + F * X / Z, vy + F * (cam - Y) / Z)
    def q(pts, fill, ex=""): return '<path d="M' + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts) + f'Z" fill="{fill}" {ex}/>'
    s = defs(p, pal) + sky(p, pal) + (stars(p, seed + 3, stars_n, vy - 200) if stars_n else "") + (moon(p, *moon_xy) if moon_xy else "")
    if hill: s += CERRO(p, vy + 30, pal, seed + 2, 0, .72, 18)
    s += TIERRAG(p, vy + F * cam / zfar - 3, pal, vx, seed, [(cx, vy + (1930 - vy) * (.25 + f), 60 + 260 * f) for cx, f in charcos])
    segs = []; z = 1.15
    while z < zfar: segs.append(z); z += 2.3 + z * .12
    for side in (-1, 1):
        X, Xi = side * half, side * (half + 1.1); L = "L" if side < 0 else "R"
        for k in range(len(segs) - 1, -1, -1):
            a = segs[k]; b = segs[k + 1] if k + 1 < len(segs) else zfar; h2 = 5.7 + r.uniform(-.3, .8); w = c["w"][(k + (side > 0)) % 3]
            fade = min(.62, .1 + b * .022)
            s += q([pr(Xi, 0, a), pr(Xi, 0, b), pr(Xi, 2.9, b), pr(Xi, 2.9, a)], c["so"]) + q([pr(Xi, 0, a), pr(Xi, 0, b), pr(Xi, 2.9, b), pr(Xi, 2.9, a)], w, 'opacity=".28"')
            za, zb = a + (b - a) * .36, a + (b - a) * .58; s += q([pr(Xi, 0, za), pr(Xi, 0, zb), pr(Xi, 2.1, zb), pr(Xi, 2.1, za)], "#080916")
            s += q([pr(X, 0, a), pr(X, 0, b), pr(Xi, 0, b), pr(Xi, 0, a)], c["so"], 'opacity=".55"') + q([pr(X, 2.9, a), pr(X, 2.9, b), pr(Xi, 2.9, b), pr(Xi, 2.9, a)], "#07081a")
            s += q([pr(X, 2.8, a), pr(X, 2.8, b), pr(X, h2, b), pr(X, h2, a)], w)
            for yy in (3.3, 3.8, 4.3, 4.8, 5.3): (x0, y0), (x1, y1) = pr(X, yy, a), pr(X, yy, b); s += f'<path d="M{x0:.0f} {y0:.0f} L{x1:.0f} {y1:.0f}" stroke="#000" stroke-width="{max(1, 8 / a):.1f}" opacity=".18"/>'
            on = (k, side) in lit
            for f0 in (.16, .58):
                z0, z1 = a + (b - a) * f0, a + (b - a) * (f0 + .24); wq = [pr(X, 3.5, z0), pr(X, 3.5, z1), pr(X, 4.9, z1), pr(X, 4.9, z0)]
                s += q(wq, "#0a0b1e") + (q(wq, c["lz"], f'class="{p}-vl{k}{L}" opacity=".92"') if on else "")
                for yy in range(1, 9): (x0, y0), (x1, y1) = pr(X, 3.5 + yy * .155, z0), pr(X, 3.5 + yy * .155, z1); s += f'<path d="M{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f}" stroke="{c["ch"]}" stroke-width="{max(1, 9 / z0):.1f}"/>'
            (x0, y0), (x1, y1) = pr(X, 2.86, a), pr(X, 2.86, b); s += f'<path d="M{x0:.0f} {y0:.0f} L{x1:.0f} {y1:.0f}" stroke="{c["po"]}" stroke-width="{max(2, 22 / a):.1f}"/>'
            s += q([pr(X, h2, a), pr(X, h2, b), pr(X - side * .5, h2 - .1, b), pr(X - side * .5, h2 - .1, a)], c["te"]) + q([pr(X, h2, a), pr(X, h2, b), pr(X + side * .3, h2 + .7, b), pr(X + side * .3, h2 + .7, a)], c["te"])
            (x0, y0), (x1, y1) = pr(X - side * .5, h2 - .1, a), pr(X - side * .5, h2 - .1, b); s += f'<path d="M{x0:.0f} {y0:.0f} L{x1:.0f} {y1:.0f}" stroke="{c["tf"]}" stroke-width="{max(1.5, 13 / a):.1f}" opacity=".6"/>'
            s += q([pr(X, 0, a), pr(X, 0, b), pr(X, h2, b), pr(X, h2, a)], c["nb"], f'opacity="{fade * .22:.3f}"')
            for f0 in (.04, .52):
                z0 = a + (b - a) * f0; (x0, y0), (_, y1) = pr(X, 0, z0), pr(X, 2.86, z0); wp = 190 / z0 * .62; s += f'<rect x="{x0 - wp / 2:.1f}" y="{y1:.1f}" width="{wp:.1f}" height="{y0 - y1:.1f}" fill="{c["po"]}"/><rect x="{x0 + (0 if side < 0 else -wp / 2):.1f}" y="{y1:.1f}" width="{wp / 2:.1f}" height="{y0 - y1:.1f}" fill="#000" opacity=".28"/>'
            if (k, side) in lamps:
                z0 = a + (b - a) * .3; x0, y0 = pr(X - side * .55, 2.8, z0); u = 3.2 / z0
                s += f'<path d="M{x0:.0f} {y0 - 40 * u:.0f} L{x0:.0f} {y0:.0f}" stroke="{c["po"]}" stroke-width="{3 * u:.1f}"/>' + glowc(p, round(x0), round(y0 + 26 * u), round(230 * u), c["lz"], .75, 30 + k * 2 + (side > 0), "fz") + f'<path d="M{x0 - 20 * u:.0f} {y0 + 6 * u:.0f} L{x0:.0f} {y0 - 12 * u:.0f} L{x0 + 20 * u:.0f} {y0 + 6 * u:.0f}Z" fill="{c["so"]}"/><rect x="{x0 - 14 * u:.0f}" y="{y0 + 6 * u:.0f}" width="{28 * u:.0f}" height="{38 * u:.0f}" fill="#fff0c0"/><rect x="{x0 - 17 * u:.0f}" y="{y0 + 43 * u:.0f}" width="{34 * u:.0f}" height="{7 * u:.0f}" fill="{c["so"]}"/>'
    if dark: s += DARK(dark, "#03040e")
    return s + (fog(p, [vy + 60, vy + 190], .22, c["nb"]) if fogs else "")
def CJJS(p, d, fogs=True, hill=True, lamp=True): return (PAR(p, "ce", -5, 5, d) if hill else "") + (FOG(p, 120) if fogs else "") + (FLK(f".{p}-fz", d, .55, .85, .16, 4) if lamp else "") + FT(f".{p}-ch", {"opacity": .6}, {"opacity": 1, "duration": .8, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .8))}, 0)
def ZY(z, vy=1120, cam=1.7, F=1000): return vy + F * cam / z

# ---------------------------------------------------------------- el cementerio y el puesto de flores
PIE = {"g_noche": ("#9a9ed2", "#5d6198", "#30335f"), "g_muer": ("#93a08c", "#5a6a5e", "#2b3530"), "g_amb": ("#e6b88c", "#a06c4a", "#4c2a20"), "g_alba": ("#f6f1ec", "#bcb6ba", "#7c7682"), "g_hoy": ("#a89ae0", "#6458a0", "#322a60")}
def tumba(x, y, s, k, pal="g_noche", cls=None):
    """k = 0 cruz de piedra · 1 lápida redonda · 2 mausoleo blanco con frontón · 3 cruz de palo · 4 obelisco. base en (x,y)"""
    a, b, c = PIE[pal]
    g = f'<g transform="translate({x},{y}) scale({s})"><g' + (f' class="{cls}"' if cls else "") + '><ellipse cx="0" cy="4" rx="86" ry="10" fill="#000" opacity=".35"/>'
    if k == 0: g += f'<rect x="-46" y="-34" width="92" height="36" fill="{b}"/><rect x="-14" y="-210" width="28" height="178" fill="{a}"/><rect x="-58" y="-166" width="116" height="28" fill="{a}"/><path d="M4 -210 h10 v178 h-10Z M14 -166 h44 v28 h-44Z" fill="{c}" opacity=".45"/>'
    elif k == 1: g += f'<path d="M-54 0 L-54 -106 C-54 -160 54 -160 54 -106 L54 0Z" fill="{a}"/><path d="M22 -142 C44 -134 54 -122 54 -106 L54 0 L26 0Z" fill="{c}" opacity=".4"/><path d="M-30 -86 L30 -86 M-30 -62 L18 -62" stroke="{c}" stroke-width="6" stroke-linecap="round"/><path d="M0 -132 l0 28 M-10 -122 l20 0" stroke="{c}" stroke-width="6"/>'
    elif k == 2: g += f'<rect x="-96" y="-190" width="192" height="192" fill="{a}"/><path d="M-114 -188 L0 -262 L114 -188Z" fill="{b}"/><path d="M-90 -194 L0 -250 L90 -194Z" fill="{a}"/><rect x="-32" y="-130" width="64" height="132" fill="{c}"/><path d="M-32 -130 Q0 -170 32 -130Z" fill="{c}"/><rect x="-84" y="-184" width="22" height="186" fill="{b}"/><rect x="62" y="-184" width="22" height="186" fill="{b}"/><path d="M0 -262 l0 -54 M-18 -298 l36 0" stroke="{a}" stroke-width="10"/><rect x="40" y="-186" width="56" height="188" fill="{c}" opacity=".25"/>'
    elif k == 3: g += f'<path d="M-70 4 Q0 -36 70 4Z" fill="{c}"/><rect x="-9" y="-176" width="18" height="168" fill="#7a5a44"/><rect x="-46" y="-136" width="92" height="16" fill="#7a5a44"/><path d="M3 -176 h6 v168 h-6Z" fill="#000" opacity=".3"/>'
    else: g += f'<rect x="-44" y="-40" width="88" height="42" fill="{b}"/><path d="M-26 -40 L-16 -236 L0 -262 L16 -236 L26 -40Z" fill="{a}"/><path d="M4 -258 L16 -236 L26 -40 L8 -40Z" fill="{c}" opacity=".45"/>'
    return g + '</g></g>'
def CAMPOS(p, y, pal="g_noche", seed=4, n=9, x0=-20, x1=1100, s=1.0, rows=2, cls="cmp"):
    """tumbas blancas en hileras (las de atrás, más chicas y más altas). Clase .{p}-{cls}{fila}"""
    r = R(seed); g = ""
    for row in range(rows):
        z = s * (.62 + .38 * row / max(1, rows - 1)) if rows > 1 else s; yy = y - (rows - 1 - row) * 92 * s; m = n + (rows - 1 - row) * 2
        g += f'<g class="{p}-{cls}{row}">' + "".join(tumba(round(x0 + (x1 - x0) * (k + .5) / m + r.randint(-22, 22)), round(yy + r.randint(-8, 8)), round(z * r.uniform(.85, 1.1), 2), r.choice((0, 1, 2, 0, 1, 4, 3)), pal) for k in range(m)) + '</g>'
        if row < rows - 1: g += f'<rect x="-60" y="{yy - 10:.0f}" width="1200" height="110" fill="{GQ[pal]["nb"]}" opacity=".07"/>'
    return g
def REJAC(p, x, y, s=1.0, pal="g_noche", open_=1.0, wall=700, urn=True, lamp=True, back=""):
    """la puerta del cementerio: dos pilares blancos con copa, arco de hierro con cruz y dos hojas de lanzas ({p}-gL/{p}-gR: scaleX 1 = cerradas, .14 = abiertas). `back` se pinta detrás de las hojas. base centro en (x,y); ≈ 560 × 800 a s=1"""
    a, b, c = PIE[pal]; ir = "#14142a" if pal != "g_amb" else "#2a140e"; hi = GQ[pal]["ce"][1]
    g = f'<g transform="translate({x},{y}) scale({s})">{back}'
    for sd in (-1, 1):
        x0 = sd * 190; g += f'<g transform="translate({x0},0)"><g id="{p}-g{"L" if sd < 0 else "R"}"' + (f' transform="scale({open_},1)"' if open_ != 1 else "") + '>'
        for k in range(8):
            bx = -sd * (10 + k * 24); h = 396 + 70 * math.sin(k / 7 * 1.5); g += f'<path d="M{bx} 0 L{bx} {-h:.0f}" stroke="{ir}" stroke-width="10"/><path d="M{bx - 9} {-h + 4:.0f} L{bx} {-h - 36:.0f} L{bx + 9} {-h + 4:.0f}Z" fill="{ir}"/><path d="M{bx - 4} 0 L{bx - 4} {-h:.0f}" stroke="{hi}" stroke-width="2" opacity=".7"/>'
        for yy in (-26, -210, -372): g += f'<rect x="{min(0, -sd * 186)}" y="{yy}" width="186" height="12" fill="{ir}"/><path d="M{min(0, -sd * 186)} {yy} l186 0" stroke="{hi}" stroke-width="2" opacity=".6"/>'
        g += "".join(f'<circle cx="{-sd * (34 + k * 48)}" cy="-290" r="20" stroke="{ir}" stroke-width="7" fill="none"/>' for k in range(3)) + '</g></g>'
    g += f'<path d="M-190 -520 C-150 -700 150 -700 190 -520" stroke="{ir}" stroke-width="14" fill="none"/><path d="M-190 -480 C-140 -640 140 -640 190 -480" stroke="{ir}" stroke-width="10" fill="none"/><path d="M-190 -526 C-150 -706 150 -706 190 -526" stroke="{hi}" stroke-width="3" fill="none" opacity=".7"/>' + "".join(f'<path d="M{q * 60} {-590 + abs(q) * 14} L{q * 66} {-650 + abs(q) * 20}" stroke="{ir}" stroke-width="7"/>' for q in (-2, -1, 0, 1, 2)) + f'<path d="M0 -650 l0 -118 M-36 -730 l72 0" stroke="{ir}" stroke-width="16"/><path d="M-6 -650 l0 -118" stroke="{hi}" stroke-width="3" opacity=".8"/>'
    for sd in (-1, 1):
        w0 = sd * 238; g += f'<rect x="{min(w0, w0 + sd * wall)}" y="-300" width="{wall}" height="300" fill="{b}"/><rect x="{min(w0, w0 + sd * wall)}" y="-322" width="{wall}" height="26" fill="{a}"/><rect x="{min(w0, w0 + sd * wall)}" y="-296" width="{wall}" height="14" fill="#000" opacity=".25"/><rect x="{min(w0, w0 + sd * wall)}" y="-46" width="{wall}" height="46" fill="{c}" opacity=".6"/>' + "".join(f'<path d="M{w0 + sd * q} {-280 + (q * 7) % 60} q{sd * 12} 60 {sd * -6} 130" stroke="{c}" stroke-width="5" fill="none" opacity=".35"/>' for q in range(90, wall, 130))
        g += f'<rect x="{w0 - 52}" y="-560" width="104" height="560" fill="{a}"/><rect x="{w0 + 14}" y="-560" width="38" height="560" fill="{c}" opacity=".38"/><rect x="{w0 - 66}" y="-592" width="132" height="36" fill="{a}"/><rect x="{w0 - 66}" y="-562" width="132" height="10" fill="#000" opacity=".25"/><rect x="{w0 - 64}" y="-50" width="128" height="50" fill="{b}"/><rect x="{w0 - 34}" y="-500" width="68" height="380" fill="none" stroke="{b}" stroke-width="6"/>'
        if urn: g += f'<path d="M{w0 - 24} -592 L{w0 + 24} -592 L{w0 + 14} -612 C{w0 + 48} -640 {w0 + 40} -672 {w0 + 24} -680 L{w0 - 24} -680 C{w0 - 40} -672 {w0 - 48} -640 {w0 - 14} -612Z" fill="{a}"/><path d="M{w0 + 4} -612 C{w0 + 48} -640 {w0 + 40} -672 {w0 + 24} -680 L{w0 + 6} -680Z" fill="{c}" opacity=".4"/><rect x="{w0 - 32}" y="-692" width="64" height="14" rx="5" fill="{a}"/>'
        if lamp: g += glowc(p, w0, -440, 210, GQ[pal]["lz"], .55, 60 + sd, "fz") + f'<path d="M{w0 - 20} -462 L{w0} -484 L{w0 + 20} -462Z" fill="{ir}"/><rect x="{w0 - 15}" y="-462" width="30" height="42" fill="#fff0c0"/><path d="M{w0 - 15} -462 v42 M{w0 + 15} -462 v42 M{w0 - 20} -418 h40" stroke="{ir}" stroke-width="5"/>'
    return g + '</g>'
def BALDE(p, k, x, y, s=1.0, kind="n", full=True, wilt=False, col=("#8a94a8", "#5c6478")):
    """balde de latón con flores: n = varas de nardo · v = violetas. Las flores van en .{p}-bk{k} (quítalas con opacity/y)"""
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if full:
        g += f'<g class="{p}-bk{k}">'
        if kind == "n": g += "".join(vara_nardo(dx, -66, z, rot, 170, wilt) for dx, z, rot in ((-26, .9, -16), (26, .92, 15), (-8, 1.05, -4), (12, .98, 6), (0, .8, 1)))
        else: g += "".join(ramito(dx, dy, z, rot, wilt) for dx, dy, z, rot in ((-34, -96, .62, -18), (34, -98, .62, 16), (0, -118, .7, 0), (-4, -76, .6, 4)))
        g += '</g>'
    return g + f'<path d="M-54 -88 L54 -88 L42 0 L-42 0Z" fill="{col[0]}"/><path d="M14 -88 L54 -88 L42 0 L12 0Z" fill="{col[1]}"/><ellipse cx="0" cy="-88" rx="54" ry="10" fill="{col[1]}"/>' + ("" if full else '<ellipse cx="0" cy="-87" rx="46" ry="7" fill="#1a1c28"/>') + f'<path d="M-50 -62 L50 -62 M-46 -26 L46 -26" stroke="#fff" stroke-width="3" opacity=".25"/></g>'
def PUESTO(p, x, y, s=1.0, pal="g_amb", full=(1, 1, 1, 1), toldo=("#efe0c4", "#7a4fa8"), lamp=True, front=""):
    """el puesto de flores del ciego: mesa con mantel y cuatro baldes, toldo de rayas y farol. Base centro en (x,y); ≈ 560 × 640. Devuelve (atrás, delante): pinta al ciego entre los dos"""
    dim = {"g_noche": .42, "g_muer": .5, "g_amb": .08, "g_alba": 0, "g_hoy": .3}[pal]
    b = f'<g transform="translate({x},{y}) scale({s})"><rect x="-272" y="-600" width="16" height="600" fill="#6a4a34"/><rect x="256" y="-600" width="16" height="600" fill="#6a4a34"/></g>'
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if lamp: g += glowc(p, 214, -430, 330, "#ffc46a", .6, 70, "fz") + '<path d="M214 -548 L214 -470" stroke="#3a2418" stroke-width="5"/><path d="M190 -462 L214 -486 L238 -462Z" fill="#3a2418"/><rect x="196" y="-462" width="36" height="50" fill="#fff0c0"/><path d="M196 -462 v50 M232 -462 v50 M190 -410 h48" stroke="#3a2418" stroke-width="6"/>'
    g += '<path d="M-280 -214 L280 -214 L262 0 L-262 0Z" fill="#e8dcc4"/><path d="M-280 -214 L280 -214 L278 -190 L-278 -190Z" fill="#000" opacity=".16"/>' + "".join(f'<path d="M{q} -200 Q{q + 12} -100 {q - 4} 0" stroke="#000" stroke-width="7" fill="none" opacity=".1"/>' for q in range(-220, 260, 74)) + '<path d="M-264 -40 ' + "q22 20 44 0 " * 12 + '" stroke="#7a4fa8" stroke-width="7" fill="none" opacity=".7"/><rect x="-290" y="-232" width="580" height="24" rx="6" fill="#7a5438"/>'
    for k, (bx, kd) in enumerate(((-202, "n"), (-72, "v"), (64, "n"), (198, "v"))): g += BALDE(p, k, bx, -230, .98, kd, bool(full[k]))
    n = 8; w = 600 / n; g += "".join(f'<path d="M{-300 + q * w:.0f} -560 L{-300 + (q + 1) * w:.0f} -560 L{-270 + (q + 1) * w * .9:.0f} -664 L{-270 + q * w * .9:.0f} -664Z" fill="{toldo[q % 2]}"/><path d="M{-300 + q * w:.0f} -562 h{w:.0f} v22 a{w / 2:.0f} 24 0 0 1 {-w:.0f} 0Z" fill="{toldo[q % 2]}"/>' for q in range(n)) + '<rect x="-300" y="-566" width="600" height="9" fill="#000" opacity=".22"/>'
    if dim: g += f'<path d="M-300 -664 L300 -664 L300 0 L-300 0Z" fill="#0a0c24" opacity="{dim * .5}"/>'
    return b, g + front + '</g>'

# ---------------------------------------------------------------- gente
def _parp(sk="#a8704c", dk="#5a3624"):
    """los ojos del ciego: párpados cerrados en calma (tapan los ojos del rig)"""
    return "".join(f'<ellipse cx="{sx * 17}" cy="-2" rx="15" ry="17.5" fill="{sk}"/><path d="M{sx * 17 - 13} 2 Q{sx * 17} 13 {sx * 17 + 13} 2" stroke="{dk}" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M{sx * 17 - 11} -9 Q{sx * 17} -15 {sx * 17 + 11} -9" stroke="{dk}" stroke-width="2" fill="none" opacity=".45"/>' for sx in (-1, 1))
CIK = "#a8704c"
def CIEGO(i, p, x=0, y=0, s=1.0, face="front", tint=None, flip=1, state="calm", **kw):
    """el ciego que vende flores: pelo y barba blancos, ojos cerrados, camisa cruda, chaleco verde oscuro y un ramito de violetas en el ojal. Sin sombrero (así se distingue de sus amigos)"""
    be = '<path d="M-44 6 C-46 44 -26 70 0 72 C26 70 46 44 44 6 C36 26 24 24 18 20 Q0 12 -18 20 C-24 24 -36 26 -44 6Z" fill="#f4f1ea"/><path d="M-10 32 Q0 38 10 32" stroke="#7a4030" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M-26 40 Q-20 56 -8 62 M26 40 Q20 56 8 62" stroke="#c8c2b8" stroke-width="3" fill="none"/>'
    hx = kw.pop("hext", "") if face == "front" else ""; bx = kw.pop("bext", "")
    k = dict(kind="man", face=face, state=state, hat=False, skin=CIK, hair="#f1efe9", shirt="#e8dcc4", pants="#4a4038", vest="#3e5a48", flip=flip, tint=tint, bext=(violeta(-26, -192, .42, -10) + violeta(-34, -182, .36, 20) if face == "front" else "") + bx, hext=(_parp(CIK) + be if face == "front" else "") + hx); k.update(kw); return person(i, p, x, y, s, **k)
CINTAS = ("#d8402f", "#2f86d8", "#f0b83a")
def _cinta_h(c): return f'<path d="M-49 -53 L49 -53 L48 -38 Q0 -30 -48 -38Z" fill="{c}"/><path d="M-49 -53 L49 -53" stroke="#fff" stroke-width="2.4" opacity=".4"/>'
def AMI(i, p, x=0, y=0, s=1.0, k=0, face="front", state="calm", flip=1, tint=None, **kw):
    """los tres amigos del ciego: sombrero de paja toquilla con cinta roja, azul o amarilla (k = 0, 1, 2)"""
    a = (dict(shirt="#f1e8d6", vest="#7a3a30", pants="#4a3a34", skin="#b5805c", mustache=True), dict(shirt="#dfe8ee", vest="#2f4a6e", pants="#3a3e4c", skin="#8d5c3e"), dict(shirt="#f4e6c8", scarf="#c8862a", pants="#5a4a3a", skin="#c08a62", mustache=True, hair="#3a2418"))[k % 3]
    d = dict(kind="man", face=face, state=state, hat=True, flip=flip, tint=tint, **a); d["hext"] = _cinta_h(CINTAS[k % 3]) + kw.pop("hext", ""); d.update(kw); return person(i, p, x, y, s, **d)
def TOQUILLA(x, y, s=1.0, rot=0, k=0, i=None):
    """sombrero de paja toquilla suelto (cinta de color k). centro del ala en (x,y)"""
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g' + (f' id="{i}"' if i else "") + f'><ellipse cx="0" cy="0" rx="86" ry="18" fill="#cdb07a"/><path d="M-48 -2 Q-50 -52 0 -54 Q50 -52 48 -2Z" fill="#e6cc9c"/><path d="M-30 -46 Q-4 -58 28 -48" stroke="#fff" stroke-opacity=".5" stroke-width="5" fill="none"/><path d="M-49 -19 L49 -19 L48 -3 Q0 6 -48 -3Z" fill="{CINTAS[k % 3]}"/><ellipse cx="0" cy="0" rx="86" ry="18" fill="none" stroke="#a8884e" stroke-width="3"/></g></g>'
CAPAS = (("#5a2430", "#8a3a44", "#d8402f"), ("#24405a", "#3a6284", "#e8e0d0"), ("#3e4a2a", "#64743e", "#f0b83a"))
def _chamb(k, back=False):
    c = CAPAS[k % 3]; f = f'<path d="M34 -62 C70 -110 112 -104 124 -76 C100 -84 76 -70 46 -50Z" fill="{c[2]}"/><path d="M42 -58 C70 -90 96 -96 116 -82" stroke="#fff" stroke-width="3" fill="none" opacity=".5"/>'
    return f + f'<path d="M-100 -30 Q-60 -52 0 -52 Q60 -52 100 -36 Q70 -14 0 -14 Q-70 -12 -100 -30Z" fill="#1c1626"/><path d="M-50 -40 Q-54 -92 0 -94 Q54 -92 50 -40Z" fill="#2a2236"/><path d="M-51 -54 Q0 -42 51 -54 L50 -40 Q0 -28 -50 -40Z" fill="{c[1]}"/><path d="M-100 -30 Q-60 -52 0 -52 Q60 -52 100 -36" stroke="#7a6a9c" stroke-width="3" fill="none" opacity=".6"/>'
def _capa(k, back=False):
    c = CAPAS[k % 3]
    if back: return f'<path d="M-46 -230 Q0 -246 46 -230 C70 -170 84 -90 88 -30 Q44 -14 0 -20 Q-44 -14 -88 -30 C-84 -90 -70 -170 -46 -230Z" fill="{c[0]}"/><path d="M-20 -232 Q-34 -120 -42 -22 M22 -232 Q36 -120 44 -22" stroke="#000" stroke-width="6" fill="none" opacity=".25"/><path d="M-46 -230 C-70 -170 -84 -90 -88 -30" stroke="{c[1]}" stroke-width="5" fill="none"/>'
    return f'<path d="M-46 -230 Q-20 -238 -10 -232 C-34 -170 -48 -90 -52 -18 Q-74 -18 -90 -30 C-84 -100 -70 -176 -46 -230Z" fill="{c[0]}"/><path d="M46 -230 Q20 -238 10 -232 C34 -170 48 -90 52 -18 Q74 -18 90 -30 C84 -100 70 -176 46 -230Z" fill="{c[0]}"/><path d="M-10 -232 C-34 -170 -48 -90 -52 -18 M10 -232 C34 -170 48 -90 52 -18" stroke="{c[1]}" stroke-width="5" fill="none"/><circle cx="0" cy="-226" r="7" fill="#e8c98a"/>'
def TUN(i, p, x=0, y=0, s=1.0, k=0, face="front", state="calm", flip=1, tint=None, hat=True, **kw):
    """los tunantes de hace tres siglos: capa y chambergo con pluma (k = 0, 1, 2)"""
    a = (dict(shirt="#efe6d6", pants="#2c2434", skin="#c08a62", mustache=True, hair="#1a1410"), dict(shirt="#e4dcd0", pants="#30303e", skin="#a8704c", mustache=True, hair="#3a2418"), dict(shirt="#f0e4cc", pants="#33302a", skin="#d0a07a", hair="#5a3418"))[k % 3]
    d = dict(kind="man", face=face, state=state, hat=False, flip=flip, tint=tint, **a); d["hext"] = kw.pop("hext", "") + (_chamb(k) if hat else ""); d["bext"] = _capa(k, face == "back") + kw.pop("bext", ""); d.update(kw); return person(i, p, x, y, s, **d)
def CHAMBERGO(x, y, s=1.0, rot=0, k=0, i=None): return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g' + (f' id="{i}"' if i else "") + f'><g transform="translate(0,32)">{_chamb(k)}</g></g></g>'
def BASTON(x, y, s=1.0, rot=0, L=330): return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><path d="M0 {L} L0 0 Q0 -26 24 -26 Q44 -24 40 -6" stroke="#8a5e3a" stroke-width="13" fill="none" stroke-linecap="round"/><path d="M-4 {L} L-4 6" stroke="#fff" stroke-width="3" opacity=".25"/></g>'
def LINTERNA(p, i, x, y, s=1.0, k=40, col="#ffc46a", cls="fz"):
    """farol de mano: cuelga de (x,y); {i} se mece"""
    return f'<g transform="translate({x},{y}) scale({s})"><g id="{i}">{glowc(p, 0, 58, 240, col, .7, k, cls)}<path d="M-14 26 Q0 -6 14 26" stroke="#2a1c18" stroke-width="5" fill="none"/><path d="M-24 34 L0 14 L24 34Z" fill="#2a1c18"/><rect x="-19" y="34" width="38" height="48" rx="3" fill="#fff0c0"/><path d="M-19 34 v48 M0 34 v48 M19 34 v48" stroke="#2a1c18" stroke-width="4"/><rect x="-24" y="80" width="48" height="10" rx="3" fill="#2a1c18"/></g></g>'

# ---------------------------------------------------------------- piezas sueltas
def TABERNA(p, seed=5, wall=("#3a2430", "#1e1220"), lampx=540):
    """la cantina por dentro: pared de tablas, repisa con botellas y farol de techo (.{p}-fz)"""
    r = R(seed); g = f'<linearGradient id="{p}-tw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{wall[1]}"/><stop offset=".6" stop-color="{wall[0]}"/><stop offset="1" stop-color="{wall[1]}"/></linearGradient><rect x="-40" width="1160" height="1920" fill="url(#{p}-tw)"/>' + "".join(f'<path d="M{q} 0 L{q} 1920" stroke="#000" stroke-width="5" opacity=".25"/>' for q in range(40, 1120, 92))
    for yy in (700, 980):
        g += f'<rect x="-40" y="{yy}" width="1160" height="22" fill="#6a4434"/><rect x="-40" y="{yy + 20}" width="1160" height="12" fill="#000" opacity=".35"/>'; x = 30
        while x < 1060:
            h = r.randint(90, 160); w = r.randint(34, 52); c = r.choice(("#3f6a58", "#7a4a34", "#5a4a7a", "#8a6a3a", "#3a5a7a")); g += f'<path d="M{x} {yy} L{x} {yy - h * .6:.0f} Q{x} {yy - h * .72:.0f} {x + w * .34:.0f} {yy - h * .78:.0f} L{x + w * .34:.0f} {yy - h} L{x + w * .66:.0f} {yy - h} L{x + w * .66:.0f} {yy - h * .78:.0f} Q{x + w} {yy - h * .72:.0f} {x + w} {yy - h * .6:.0f} L{x + w} {yy}Z" fill="{c}" opacity=".8"/><path d="M{x + 7} {yy - 8} L{x + 7} {yy - h * .56:.0f}" stroke="#fff" stroke-width="4" opacity=".25"/>'; x += w + r.randint(8, 60)
    return g + glowc(p, lampx, 520, 760, "#ffb35a", .55, 80, "fz") + f'<path d="M{lampx} 0 L{lampx} 440" stroke="#1a0f12" stroke-width="7"/><path d="M{lampx - 46} 470 L{lampx} 430 L{lampx + 46} 470Z" fill="#1a0f12"/><rect x="{lampx - 32}" y="470" width="64" height="84" rx="4" fill="#fff0c0"/><path d="M{lampx - 32} 470 v84 M{lampx} 470 v84 M{lampx + 32} 470 v84" stroke="#1a0f12" stroke-width="7"/><rect x="{lampx - 42}" y="552" width="84" height="14" rx="4" fill="#1a0f12"/>'
def JARRA(i, x, y, s=1.0, foam=True): return f'<g transform="translate({x},{y}) scale({s})"><g id="{i}"><path d="M40 -76 q44 0 40 36 q-4 30 -42 26" stroke="#a8b0c0" stroke-width="12" fill="none"/><path d="M-42 -92 L42 -92 L38 0 L-38 0Z" fill="#8a94a8"/><path d="M12 -92 L42 -92 L38 0 L12 0Z" fill="#5c6478"/><path d="M-34 -80 L-30 -10" stroke="#fff" stroke-width="6" opacity=".35"/>' + ('<path d="M-46 -90 q6 -26 24 -18 q10 -20 28 -6 q22 -12 34 6 q14 4 6 20Z" fill="#fff6e4"/>' if foam else '<ellipse cx="0" cy="-92" rx="42" ry="8" fill="#3a2a24"/>') + '</g></g>'
def RETICULA(p, route, w=92, seed=6, pal="g_noche"):
    """los callejones vistos desde el cielo: manzanas de techos de teja; route = [(x,y)…] camino por las calles"""
    c = GQ[pal]; r = R(seed); g = '<rect x="-60" y="-60" width="1200" height="2040" fill="#46487e"/>' + "".join(f'<ellipse cx="{r.randint(0, 1080)}" cy="{r.randint(0, 1920)}" rx="{r.randint(14, 60)}" ry="{r.randint(5, 14)}" fill="#5a5c96" opacity=".6"/>' for _ in range(60))
    xs = (-150, 118, 420, 700, 960, 1230); ys = (-190, 120, 430, 700, 1010, 1290, 1600, 1860, 2140)
    for a, b in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            X0, X1, Y0, Y1 = a + w / 2, b - w / 2, y0 + w / 2, y1 - w / 2; hor = r.random() < .5; t = c["te"]; n = 9
            g += f'<rect x="{X0 + 10}" y="{Y0 + 14}" width="{X1 - X0}" height="{Y1 - Y0}" fill="#000" opacity=".45"/><rect x="{X0}" y="{Y0}" width="{X1 - X0}" height="{Y1 - Y0}" fill="{t}"/>'
            if hor: g += f'<rect x="{X0}" y="{Y0}" width="{X1 - X0}" height="{(Y1 - Y0) / 2:.0f}" fill="{c["tf"]}" opacity=".22"/>' + "".join(f'<path d="M{X0 + (X1 - X0) * k / n:.0f} {Y0} V{Y1}" stroke="{c["tf"]}" stroke-width="6" opacity=".25"/>' for k in range(1, n)) + f'<path d="M{X0} {(Y0 + Y1) / 2:.0f} H{X1}" stroke="{c["tf"]}" stroke-width="9" opacity=".8"/>'
            else: g += f'<rect x="{X0}" y="{Y0}" width="{(X1 - X0) / 2:.0f}" height="{Y1 - Y0}" fill="{c["tf"]}" opacity=".22"/>' + "".join(f'<path d="M{X0} {Y0 + (Y1 - Y0) * k / n:.0f} H{X1}" stroke="{c["tf"]}" stroke-width="6" opacity=".25"/>' for k in range(1, n)) + f'<path d="M{(X0 + X1) / 2:.0f} {Y0} V{Y1}" stroke="{c["tf"]}" stroke-width="9" opacity=".8"/>'
    return g
def SOMBRI_C(i, s=1.0):
    """la sombrilla vista desde arriba (origen en el centro)"""
    n = 8; R0 = 62; P = [(R0 * math.cos(2 * math.pi * k / n), R0 * math.sin(2 * math.pi * k / n)) for k in range(n)]
    return f'<g transform="scale({s})"><g id="{i}"><circle r="{R0 + 9}" fill="#000" opacity=".35" cx="6" cy="8"/>' + "".join(f'<path d="M0 0 L{a[0]:.0f} {a[1]:.0f} Q{(a[0] + b[0]) * .55:.0f} {(a[1] + b[1]) * .55:.0f} {b[0]:.0f} {b[1]:.0f}Z" fill="{VES2 if k % 2 else VES}"/>' for k, (a, b) in enumerate(zip(P, P[1:] + P[:1]))) + "".join(f'<circle cx="{a[0] * 1.02:.0f}" cy="{a[1] * 1.02:.0f}" r="6" fill="{ENC}"/>' for a in P) + '<circle r="6" fill="#e8c98a"/></g></g>'
def SOMBRE_C(i, k=0, s=1.0, straw=False):
    a, b = ("#e6cc9c", "#cdb07a") if straw else ("#2a2236", "#1c1626"); return f'<g transform="scale({s})"><g id="{i}"><circle cx="5" cy="7" r="44" fill="#000" opacity=".35"/><circle r="43" fill="{b}" stroke="{"#a8884e" if straw else "#a99ad0"}" stroke-width="5"/><circle r="25" fill="{CINTAS[k % 3] if straw else CAPAS[k % 3][1]}"/><circle r="21" fill="{a}"/>' + ("" if straw else f'<path d="M18 -8 q30 -12 40 8 q-20 4 -36 4Z" fill="{CAPAS[k % 3][2]}"/>') + '</g></g>'
def RUTAM(i, pts, t0, t1, ease="none"):
    """mueve {i}-mv por la polilínea a velocidad constante"""
    L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; T_ = sum(L); js = FT(f"#{i}-mv", {"x": pts[0][0], "y": pts[0][1]}, {"x": pts[1][0], "y": pts[1][1], "duration": round((t1 - t0) * L[0] / T_, 3), "ease": ease}, round(t0, 3)); t = t0 + (t1 - t0) * L[0] / T_
    for (b, l) in zip(pts[2:], L[1:]): js += TO(f"#{i}-mv", {"x": b[0], "y": b[1], "duration": round((t1 - t0) * l / T_, 3), "ease": ease}, round(t, 3)); t += (t1 - t0) * l / T_
    return js
def LAMPARA3(p, k, x, y, s=1.0):
    """tres siglos de alumbrado: 0 candil de aceite colgado · 1 farol de gas · 2 bombilla en poste de cemento. Luz .{p}-lz{k}"""
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if k == 0: g += f'<path d="M-9 0 L-9 -520 L9 -520 L9 0Z" fill="#6a4a3a"/><path d="M0 -500 L74 -500 M0 -440 L56 -500" stroke="#6a4a3a" stroke-width="13" stroke-linecap="round"/><path d="M66 -498 l0 30" stroke="#2a1c18" stroke-width="5"/><g class="{p}-lz0">{glowc(p, 66, -430, 240, "#ff9a3a", .85, 90, "lq")}<path d="M66 -462 q14 20 0 36 q-14 -16 0 -36Z" fill="#fff0b0"/></g><path d="M42 -468 L66 -486 L90 -468Z" fill="#2a1c18"/><path d="M46 -468 v52 M86 -468 v52 M40 -414 h52" stroke="#2a1c18" stroke-width="6"/>'
    elif k == 1: g += f'<path d="M-8 0 L-8 -480 L8 -480 L8 0Z" fill="#23283e"/><rect x="-24" y="-46" width="48" height="46" fill="#23283e"/><path d="M-34 -430 h68 M-14 -300 h28" stroke="#23283e" stroke-width="10" stroke-linecap="round"/><g class="{p}-lz1">{glowc(p, 0, -530, 270, "#ffd98a", .85, 91, "lq")}<path d="M-34 -574 L34 -574 L24 -484 L-24 -484Z" fill="#fff2c4"/></g><path d="M-34 -574 L34 -574 L24 -484 L-24 -484Z" fill="none" stroke="#23283e" stroke-width="7"/><path d="M-42 -574 L0 -620 L42 -574Z" fill="#23283e"/><path d="M0 -620 v-20" stroke="#23283e" stroke-width="7"/>'
    else: g += f'<path d="M-12 0 L-8 -680 L8 -680 L12 0Z" fill="#6e7488"/><path d="M0 -668 Q10 -720 100 -706" stroke="#6e7488" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M-120 -600 h170 M-120 -570 h170" stroke="#3a3e52" stroke-width="5"/><g class="{p}-lz2">{glowc(p, 104, -680, 300, "#d8ecff", .9, 92, "lq")}<path d="M66 -704 L142 -700 L126 -680 L82 -684Z" fill="#fff"/></g><path d="M60 -712 Q104 -734 148 -706 L142 -698 L64 -702Z" fill="#9aa2b8"/>'
    return g + '</g>'

# ---------------------------------------------------------------- movimiento
def GIRO(a, b, t, dur=.44):
    """la figura a se da la vuelta y pasa a ser b (dos vistas del mismo rig en envoltorios {a}-gi / {b}-gi centrados en x=0): se estrecha, cambia y se abre"""
    h = dur / 2
    return (FT(f"#{a}-gi", {"scaleX": 1, "opacity": 1, "svgOrigin": "0 0"}, {"scaleX": .34, "opacity": 1, "duration": h, "ease": "sine.in"}, t) + SET(f"#{a}-gi", {"opacity": 0}, round(t + h, 3))
            + FT(f"#{b}-gi", {"opacity": 0}, {"opacity": 1, "duration": .02, "ease": "none"}, round(t + h - .01, 3)) + FT(f"#{b}-gi", {"scaleX": .34, "svgOrigin": "0 0"}, {"scaleX": 1, "duration": h, "ease": "sine.out"}, round(t + h, 3)))
def GI(i, rig, hid=False): return f'<g id="{i}-gi"' + (' opacity="0"' if hid else "") + f'>{rig}</g>'
def BOB(p, d, per=.62, amp=9, t0=0.0): return FT(f"#{p}-bob", {"y": 0, "x": -amp * .5}, {"y": amp, "x": amp * .5, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per / 2)))}, t0)
def OJOS_X(i, x0, x1, t0, dur=.5): return FT(f"#{i}-eyes", {"x": x0}, {"x": x1, "duration": dur, "ease": "sine.inOut"}, t0)
def JADEO(i, d, per=.42, amp=9): return FT(f"#{i}-body", {"y": 0}, {"y": -amp, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per / 2)))}, 0) + FT(f"#{i}-head", {"y": 0}, {"y": amp * .7, "duration": per / 2, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / (per / 2)))}, .04)
def BLINKG(sel, times, org): return "".join(FT(sel, {"scaleY": 1, "svgOrigin": org}, {"scaleY": .08, "duration": .08, "yoyo": True, "repeat": 1, "ease": "none", "immediateRender": False}, round(t, 3)) for t in times)
# =========================================================== AYUDANTES · EP. 27 (Etsa y el silencio de la selva, NO terror, tercero de Ecuador)
# Selva amazónica por capas con versión sin color (GRIS), aves con rig (posadas, en vuelo y de frente), el canto de cada una como notas de color, Etsa con su cerbatana, Iwia, la casa shuar,
# el viejo que silba, su calle y el árbol. El color de la selva depende de los pájaros: cada soplo apaga uno.
import colorsys
def _hx(c): c = c.lstrip("#"); c = "".join(q * 2 for q in c) if len(c) == 3 else c; return [int(c[k:k + 2], 16) / 255 for k in (0, 2, 4)]
def mez(a, b, t):
    """mezcla dos colores (t=0 → a, t=1 → b)"""
    return "#" + "".join(f"{round(255 * (x + (y - x) * t)):02x}" for x, y in zip(_hx(a), _hx(b)))
def GRIS(svg, k=.93, f=.74, c=(.95, 1.0, 1.05)):
    """la misma imagen sin color: pasa cada #rrggbb a gris azulado (k = cuánto color pierde, f = brillo). Sin filtros: no cuesta nada al renderizar"""
    def g(m):
        r, gg, b = _hx(m.group(0)); y = .3 * r + .59 * gg + .11 * b
        return "#" + "".join(f"{round(255 * max(0, min(1, (v + (y * q - v) * k) * f))):02x}" for v, q in zip((r, gg, b), c))
    return re.sub(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?=[\"; )])", g, svg)

PAL["sv_alba"] = dict(sky=("#2f86b4", "#8fd0be", "#ffeeb0"), ground="#0f4a35", tint=None)
PAL["sv_dia"] = dict(sky=("#2a90cc", "#93d8dc", "#f4f6c8"), ground="#0f4a35", tint=None)
PAL["sv_ocaso"] = dict(sky=("#2c2a5c", "#a8506a", "#ffb25e"), ground="#1c1c30", tint="dusk")
PAL["sv_noche"] = dict(sky=("#050a1c", "#0e2444", "#24507a"), ground="#07131c", tint="night")
PAL["sv_mini"] = dict(sky=("#8a4a4a", "#e2985a", "#ffe6a8"), ground="#6a4428", tint="amber")
PAL["sv_ayer"] = dict(sky=("#6a5030", "#c49a5c", "#f2deaa"), ground="#6a4c2a", tint=None)
SV = {   # capas de copas (lejos → cerca: color, filo) · bruma · tronco (lejos, medio, cerca, filo) · suelo (arriba, abajo) · hoja grande (color, envés, nervio) · luz
    "sv_alba":  dict(cp=(("#a4d8b4", "#cdeebc"), ("#62b48a", "#98daa0"), ("#2f9062", "#69c673"), ("#17684a", "#43a457")), nb="#fff6d2", tr=("#7fbf9c", "#3a7a5c", "#123f34", "#5fae74"), su=("#2f8a58", "#0b3a2c"), hj=("#1f7a48", "#0f5238", "#7fd070"), lz="#fff0b0"),
    "sv_dia":   dict(cp=(("#9cdcc4", "#c8f0cc"), ("#58bc92", "#92e0a4"), ("#28986a", "#5fce78"), ("#126e4c", "#3cac5a")), nb="#f2fff0", tr=("#7cc6a8", "#368062", "#0f4438", "#62b67c"), su=("#2c905e", "#0a3e2e"), hj=("#1c8450", "#0d583c", "#84da74"), lz="#fffad0"),
    "sv_ocaso": dict(cp=(("#8a4a6a", "#d07a70"), ("#5c3a62", "#a85a70"), ("#3a2c54", "#7a4a72"), ("#241f42", "#5a3f6a")), nb="#ffc08a", tr=("#6a3e62", "#3c2a50", "#1a1734", "#8a5478"), su=("#3a2a4a", "#14122a"), hj=("#2a2648", "#1a1836", "#8a5a84"), lz="#ffb870"),
    "sv_noche": dict(cp=(("#1f4a6a", "#3a6e8c"), ("#16385a", "#2c5a7a"), ("#0f2946", "#214a68"), ("#0a1c34", "#1a3c58")), nb="#8fb8dc", tr=("#1c4060", "#102a46", "#081626", "#2c5a7a"), su=("#0f2a40", "#050d18"), hj=("#0e2c44", "#081a2c", "#2f6a88"), lz="#bfe0ff"),
    "sv_mini":  dict(cp=(("#d8a064", "#f2c884"), ("#a8784c", "#d8a868"), ("#6e6a44", "#a89a5c"), ("#4a5234", "#86864a")), nb="#fff0c8", tr=("#b08050", "#7a5a3a", "#3a2c20", "#c89a60"), su=("#a87848", "#5a3c24"), hj=("#5a6a38", "#3a4a28", "#c0b860"), lz="#ffe8a8"),
}
SV["sv_ayer"] = {k: (tuple(tuple(mez(q, "#a8854e", .55) for q in v) for v in vs) if k == "cp" else mez(vs, "#d8b878", .5) if isinstance(vs, str) else tuple(mez(q, "#8a6a3a", .55) for q in vs)) for k, vs in SV["sv_mini"].items()}

# ---------------------------------------------------------------- vegetación
def _bump(x, y, w, h, n, seed):
    """copa: borde de n lóbulos sobre media elipse; base plana en y"""
    r = R(seed); P = [(x - w / 2, y)] + [(x - w / 2 * math.cos(math.pi * (k + r.uniform(-.18, .18)) / n), y - h * math.sin(math.pi * (k + r.uniform(-.18, .18)) / n) * r.uniform(.9, 1.08)) for k in range(1, n)] + [(x + w / 2, y)]
    d = f"M{P[0][0]:.0f} {P[0][1]:.0f}"
    for a, b in zip(P, P[1:]): q = math.hypot(b[0] - a[0], b[1] - a[1]) * .56; d += f" A{q:.0f} {q:.0f} 0 0 1 {b[0]:.0f} {b[1]:.0f}"
    return d + "Z", P
def copaj(x, y, w, h, col, hl, seed=1, n=7, op=.55):
    """una copa con volumen: masa, media luna de luz arriba a la izquierda y golpes de hoja"""
    d, P = _bump(x, y, w, h, n, seed); d2, _ = _bump(x - w * .13, y - h * .2, w * .6, h * .62, max(4, n - 2), seed + 5); r = R(seed + 9)
    g = f'<path d="{d}" fill="{col}"/><path d="{d2}" fill="{hl}" opacity="{op * .5:.2f}"/>'
    dd = ""
    for k in range(int(5 + w / 60)):
        a = r.uniform(.12, .88) * math.pi; q = r.uniform(.35, .86); xx, yy = x - w / 2 * q * math.cos(a), y - h * q * math.sin(a); z = r.uniform(.05, .09) * w
        dd += f"M{xx - z:.0f} {yy:.0f} q{z * .5:.0f} {-z * .7:.0f} {z:.0f} 0 q{z * .5:.0f} {-z * .7:.0f} {z:.0f} 0"
    return g + f'<path d="{dd}" stroke="{hl}" stroke-width="{max(2.5, w * .012):.1f}" fill="none" stroke-linecap="round" opacity="{op}"/>'
def DOSEL(p, pal="sv_alba", hz=1150, seed=3, sun_xy=None, layers=(0, 1, 2, 3), emerg=True, step=150, amp=1.0, op=1.0):
    """la selva vista desde arriba de las copas: cuatro capas (.{p}-c0 … .{p}-c3) con bruma entre ellas, ceibos que sobresalen y sol. hz = altura de la capa más lejana"""
    c = SV[pal]; r = R(seed); g = ""
    if sun_xy: x, y, q = sun_xy; g += f'<g class="{p}-sol"><circle cx="{x}" cy="{y}" r="{q * 4.2:.0f}" fill="url(#{p}-sun)"/><circle cx="{x}" cy="{y}" r="{q}" fill="#fffbe0"/></g>'
    for k in layers:
        y = hz + k * step * (1 + k * .18); sc = (.62, .85, 1.25, 1.9)[k] * amp; col, hl = c["cp"][k]; g += f'<g class="{p}-c{k}">'
        if emerg and k in (1, 2):
            for _ in range(2 if k == 1 else 1):
                ex = r.choice((r.randint(40, 330), r.randint(740, 1040))); eh = r.randint(150, 230) * sc
                g += f'<path d="M{ex - 9 * sc:.0f} {y + 30:.0f} L{ex - 5 * sc:.0f} {y - eh:.0f} L{ex + 5 * sc:.0f} {y - eh:.0f} L{ex + 9 * sc:.0f} {y + 30:.0f}Z" fill="{mez(col, "#e8e0c0", .25)}"/>' + copaj(ex, y - eh + 26 * sc, 250 * sc, 78 * sc, col, hl, seed + k * 7, 7) + copaj(ex + 60 * sc, y - eh - 8 * sc, 170 * sc, 60 * sc, mez(col, hl, .25), hl, seed + k * 7 + 1, 6)
        x = -60 - r.randint(0, 80); q = 0
        while x < 1160:
            w = r.randint(150, 240) * sc; h = r.randint(80, 130) * sc
            g += copaj(x + w * .4, y + 40 * sc, w, h, mez(col, "#000000", .05 * (q % 2)), hl, seed * 31 + k * 97 + q, 7); x += w * .62; q += 1
        g += f'<rect x="-80" y="{y + 36 * sc:.0f}" width="1240" height="{max(60, 2000 - y - 36 * sc):.0f}" fill="{col}"/></g>'
        if k < 3: g += f'<ellipse class="{p}-nb" cx="540" cy="{y + 60 * sc:.0f}" rx="820" ry="{70 + 26 * k}" fill="url(#{p}-nbg)" opacity="{(.8, .6, .4)[k] * op}"/>'
    return f'<radialGradient id="{p}-nbg"><stop offset="0" stop-color="{c["nb"]}" stop-opacity=".75"/><stop offset="1" stop-color="{c["nb"]}" stop-opacity="0"/></radialGradient>' + g
def DOSJS(p, d, a=12, layers=(0, 1, 2, 3)):
    return "".join(PAR(p, f"c{k}", (-1) ** k * a * (.4 + k * .3), -(-1) ** k * a * (.4 + k * .3), d) for k in layers) + FT(f".{p}-nb", {"x": -50}, {"x": 50, "duration": d, "ease": "none"}, 0)
def tronco_a(x, y0, y1, w, col, hl, seed=1, roots=True, vine=True):
    """tronco amazónico con raíces tablares, luz de lado y corteza"""
    r = R(seed); L = r.uniform(-14, 14); rw = w * (1.25 if roots else .62)
    g = f'<path d="M{x - w / 2 + L:.0f} {y0} C{x - w / 2:.0f} {(y0 + y1) / 2:.0f} {x - w * .52:.0f} {y1 - w * 1.6:.0f} {x - rw:.0f} {y1} Q{x - w * .55:.0f} {y1 - w * .3:.0f} {x - w * .32:.0f} {y1 + 8} Q{x:.0f} {y1 - w * .34:.0f} {x + w * .36:.0f} {y1 + 10} Q{x + w * .6:.0f} {y1 - w * .3:.0f} {x + rw:.0f} {y1 + 2} C{x + w * .52:.0f} {y1 - w * 1.6:.0f} {x + w / 2:.0f} {(y0 + y1) / 2:.0f} {x + w / 2 + L:.0f} {y0}Z" fill="{col}"/>'
    g += f'<path d="M{x - w / 2 + L + 4:.0f} {y0} C{x - w / 2 + 4:.0f} {(y0 + y1) / 2:.0f} {x - w * .46:.0f} {y1 - w * 1.6:.0f} {x - rw * .9:.0f} {y1 - 6}" stroke="{hl}" stroke-width="{w * .1:.0f}" fill="none" opacity=".55" stroke-linecap="round"/>'
    g += f'<path d="' + " ".join(f"M{x + w * f + L:.0f} {y0 + r.randint(20, 200)} Q{x + w * f + r.randint(-10, 10):.0f} {(y0 + y1) / 2:.0f} {x + w * f * 1.1:.0f} {y1 - r.randint(60, 260)}" for f in (-.18, .08, .28)) + f'" stroke="#000" stroke-width="{max(3, w * .045):.0f}" fill="none" opacity=".16" stroke-linecap="round"/>'
    if vine: vx = x + w * r.choice((-.75, .8)); g += f'<path d="M{vx:.0f} {y0} q{r.randint(-40, 40)} {(y1 - y0) * .35:.0f} {r.randint(-16, 16)} {(y1 - y0) * r.uniform(.55, .8):.0f}" stroke="{mez(col, hl, .3)}" stroke-width="{max(4, w * .07):.0f}" fill="none" stroke-linecap="round"/>'
    return g
def hoja_pl(x, y, L=300, rot=0, w=.26, cols=("#1f7a48", "#0f5238", "#7fd070"), cls=None, cortes=5, seed=1):
    """hoja grande de platanillo: (x,y) = base del pecíolo, crece hacia arriba y se gira con rot"""
    a, b, c = cols; W = L * w; r = R(seed); g = f'<g transform="translate({x},{y}) rotate({rot})"><g' + (f' class="{cls}"' if cls else "") + '>'
    g += f'<path d="M0 0 L0 {-L * .2:.0f}" stroke="{c}" stroke-width="{L * .028:.0f}" stroke-linecap="round"/><path d="M0 {-L * .1:.0f} C{-W * 1.25:.0f} {-L * .3:.0f} {-W * 1.1:.0f} {-L * .8:.0f} 0 {-L} C{W * 1.1:.0f} {-L * .8:.0f} {W * 1.25:.0f} {-L * .3:.0f} 0 {-L * .1:.0f}Z" fill="{a}"/><path d="M0 {-L * .1:.0f} C{W * 1.25:.0f} {-L * .3:.0f} {W * 1.1:.0f} {-L * .8:.0f} 0 {-L}Z" fill="{b}" opacity=".6"/>'
    g += f'<path d="M0 {-L * .1:.0f} L0 {-L * .97:.0f}" stroke="{c}" stroke-width="{L * .018:.0f}" stroke-linecap="round"/><path d="' + " ".join(f"M0 {-L * f:.0f} Q{sx * W * .5:.0f} {-L * (f + .05):.0f} {sx * W * (.86 - abs(f - .5) * .7):.0f} {-L * (f + .13):.0f}" for f in [.2 + k * .1 for k in range(7)] for sx in (-1, 1)) + f'" stroke="{c}" stroke-width="{L * .007:.1f}" fill="none" opacity=".45"/>'
    return g + '</g></g>'
def hoja_mo(x, y, L=300, rot=0, cols=("#1f7a48", "#0f5238", "#7fd070"), cls=None):
    """hoja calada (costilla de Adán): (x,y) = base del pecíolo"""
    a, b, c = cols; g = f'<g transform="translate({x},{y}) rotate({rot}) scale({L / 300:.2f})"><g' + (f' class="{cls}"' if cls else "") + '>'
    half = "M0 -60 C-50 -30 -118 -50 -132 -100 L-70 -108 L-140 -128 Q-146 -152 -138 -172 L-68 -148 L-128 -198 Q-116 -224 -98 -240 L-52 -182 L-78 -258 Q-44 -290 0 -300 "
    g += f'<path d="M0 0 L0 -70" stroke="{c}" stroke-width="8" stroke-linecap="round"/><path d="{half}L0 -60Z" fill="{a}"/><g transform="scale(-1,1)"><path d="{half}L0 -60Z" fill="{mez(a, b, .6)}"/></g><path d="M0 -60 L0 -290 M0 -92 L-96 -76 M0 -130 L-108 -140 M0 -168 L-92 -206 M0 -208 L-62 -254 M0 -92 L96 -76 M0 -130 L108 -140 M0 -168 L92 -206 M0 -208 L62 -254" stroke="{c}" stroke-width="4.5" fill="none" stroke-linecap="round" opacity=".6"/>'
    return g + '</g></g>'
def fronda(x, y, L=300, rot=0, cols=("#1f7a48", "#0f5238", "#7fd070"), cls=None, n=11):
    """fronda de palma/helecho arqueada"""
    a, b, c = cols; g = f'<g transform="translate({x},{y}) rotate({rot})"><g' + (f' class="{cls}"' if cls else "") + '>'; d1 = d2 = ""
    for k in range(n):
        f = .16 + .82 * k / (n - 1); px, py = L * .22 * f * f, -L * f + L * .1 * f * f; l = L * .36 * math.sin(math.pi * min(.98, f * .86 + .1)) + 8; t = .5 + f * .35
        d1 += f"M{px:.0f} {py:.0f} q{-l * .5:.0f} {-l * .12:.0f} {-l * math.cos(t - .3):.0f} {-l * math.sin(t - .5) + l * .22:.0f} q{l * .3:.0f} {-l * .3:.0f} {l * math.cos(t - .3):.0f} {l * math.sin(t - .5) - l * .22 - L * .03:.0f}Z"; d2 += f"M{px:.0f} {py:.0f} q{l * .5:.0f} {-l * .3:.0f} {l * .92:.0f} {-l * .1:.0f} q{-l * .5:.0f} {-l * .02 + 4:.0f} {-l * .92:.0f} {l * .1 + L * .03:.0f}Z"
    return g + f'<path d="{d1}" fill="{a}"/><path d="{d2}" fill="{mez(a, b, .55)}"/><path d="M0 0 Q{L * .02:.0f} {-L * .5:.0f} {L * .22:.0f} {-L * .9:.0f}" stroke="{c}" stroke-width="{L * .02:.0f}" fill="none" stroke-linecap="round" opacity=".8"/></g></g>'
def MARCOH(p, pal="sv_alba", seed=3, top=True, bot=True, dark=.35, s=1.0, left=True, right=True, col=None):
    """hojas grandes de primer plano en las esquinas: clases .{p}-hl / .{p}-hr (se mecen con MARJS)"""
    c = col or tuple(mez(q, "#02120e", dark) for q in SV[pal]["hj"]); r = R(seed); g = ""
    for side, on in (("l", left), ("r", right)):
        if not on: continue
        X = (lambda v: v) if side == "l" else (lambda v: 1080 - v); q = 1 if side == "l" else -1; g += f'<g class="{p}-h{side}">'
        if top: g += fronda(X(-40), 60, 420 * s, q * 118, c) + hoja_pl(X(-30), -30, 430 * s, q * 142, .24, c, seed=seed) + hoja_mo(X(60), -60, 300 * s, q * (168 + r.randint(-8, 8)), c)
        if bot: g += hoja_pl(X(-40), 1960, 520 * s, q * 34, .22, c, seed=seed + 1) + fronda(X(20), 1960, 470 * s, q * 12, c) + hoja_mo(X(-30), 1800, 330 * s, q * 62, c) + hoja_pl(X(150), 1990, 330 * s, q * 26, .28, c, seed=seed + 2)
        g += '</g>'
    return g
def MARJS(p, d, a=1.3, left=True, right=True):
    return (SWAY(f".{p}-hl", a, d, "0 960") if left else "") + (SWAY(f".{p}-hr", -a, d, "1080 960") if right else "")
def SOTO(p, pal="sv_alba", hz=1240, seed=3, rays_=True, near=True, path=True, glow=(540, 900, 760), trunks=((90, 150), (960, 170)), mid=6, luz=.5):
    """el interior de la selva a la altura del suelo: claro de luz al fondo, tres filas de troncos (.t0 lejos, .t1 medio, .t2 cerca), haces de luz (.hz), suelo, sendero y helechos (.fe)"""
    c = SV[pal]; r = R(seed); g = f'<linearGradient id="{p}-sb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["cp"][3][0]}"/><stop offset=".45" stop-color="{c["cp"][1][0]}"/><stop offset=".72" stop-color="{c["cp"][0][0]}"/><stop offset="1" stop-color="{c["cp"][2][0]}"/></linearGradient><rect x="-60" y="-60" width="1200" height="2040" fill="url(#{p}-sb)"/>' + glowc(p, *glow, c["lz"], .85, "sl", "sl")
    g += f'<g class="{p}-t0">' + "".join(tronco_a(x, -40, hz + r.randint(-20, 10), r.randint(26, 46), c["tr"][0], c["nb"], seed + k, True, False) for k, x in enumerate(range(20, 1080, 118))) + '</g>'
    g += f'<g class="{p}-cq">' + "".join(copaj(x, r.randint(150, 300), r.randint(260, 380), 210, mez(c["cp"][1][0], c["cp"][2][0], .5), c["cp"][1][1], seed + 50 + k, 7, .4) for k, x in enumerate(range(0, 1150, 190))) + '</g>'
    g += f'<ellipse cx="540" cy="{hz}" rx="760" ry="120" fill="{c["nb"]}" opacity=".3" filter="url(#{p}-blur)"/>'
    g += f'<g class="{p}-t1">' + "".join(tronco_a(x, -40, hz + r.randint(40, 80), r.randint(54, 84), c["tr"][1], c["tr"][3], seed + 20 + k) for k, x in enumerate([int(60 + q * 960 / max(1, mid - 1)) + r.randint(-30, 30) for q in range(mid)]) if not 380 < x < 700) + '</g>'
    g += f'<linearGradient id="{p}-su" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["su"][0]}"/><stop offset="1" stop-color="{c["su"][1]}"/></linearGradient><path d="M-60 {hz + 30} Q270 {hz + 4} 540 {hz + 20} T1140 {hz + 26} L1140 1990 L-60 1990Z" fill="url(#{p}-su)"/>'
    if path: g += f'<linearGradient id="{p}-pg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["lz"]}" stop-opacity=".5"/><stop offset="1" stop-color="{c["lz"]}" stop-opacity=".04"/></linearGradient><path d="M506 {hz + 22} C500 {hz + 120} 380 {hz + 190} 420 {hz + 330} C450 {hz + 440} 330 {hz + 560} 260 1980 L860 1980 C760 {hz + 560} 640 {hz + 470} 640 {hz + 340} C640 {hz + 210} 560 {hz + 130} 566 {hz + 20}Z" fill="url(#{p}-pg)"/>'
    g += "".join(f'<path d="M{x} {y} q{w * .5:.0f} {-w * .16:.0f} {w} 0" stroke="{c["cp"][2][1]}" stroke-width="5" fill="none" opacity=".35" stroke-linecap="round"/>' for x, y, w in [(r.randint(-20, 1000), r.randint(hz + 60, 1880), r.randint(50, 130)) for _ in range(16)])
    fc = (c["cp"][2][0], c["cp"][3][0], c["cp"][2][1]); g += f'<g class="{p}-fe">' + "".join(fronda(x, hz + r.randint(50, 100), r.randint(110, 190), a, fc, n=8) for x in range(10, 1090, 150) if not 400 < x < 680 for a in (-38, 4, 40)) + '</g>'
    if rays_: g += f'<linearGradient id="{p}-hzg" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{hz + 280}"><stop offset="0" stop-color="{c["lz"]}"/><stop offset=".6" stop-color="{c["lz"]}" stop-opacity=".7"/><stop offset="1" stop-color="{c["lz"]}" stop-opacity="0"/></linearGradient><g class="{p}-hz" opacity="{luz}">' + "".join(f'<path d="M{x} -60 L{x + w} -60 L{x + w * 2.4 - 420:.0f} {hz + 300} L{x - 420 - w:.0f} {hz + 300}Z" fill="url(#{p}-hzg)" opacity="{o}"/>' for x, w, o in ((420, 70, .26), (620, 120, .2), (860, 60, .24), (1060, 150, .16))) + '</g>'
    if near: g += f'<g class="{p}-t2">' + "".join(tronco_a(x, -60, 1800 + r.randint(-40, 60), w, c["tr"][2], c["tr"][3], seed + 40 + k) for k, (x, w) in enumerate(trunks)) + '</g>'
    return g
def SOTJS(p, d, a=10, rays_=True, near=True):
    js = PAR(p, "t0", -a * .5, a * .5, d) + PAR(p, "t1", a, -a, d) + SWAY(f".{p}-fe", 1.6, d * .95, "540 1500") + FT(f".{p}-sl", {"opacity": .7}, {"opacity": .95, "duration": max(.6, d / 2), "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0) + SWAY(f".{p}-cq", .5, d, "540 0")
    if near: js += PAR(p, "t2", a * 1.8, -a * 1.8, d)
    if rays_: js += FT(f".{p}-hz", {"x": -26}, {"x": 26, "duration": d, "ease": "sine.inOut"}, 0)
    return js
def RAMAG(x0, y0, x1, y1, w=54, pal="sv_alba", seed=3, moss=True, brom=True, cls=None):
    """rama gruesa de primer plano donde se posan las aves (musgo, bromelias, ramitas)"""
    c = SV[pal]; a, hl = mez(c["tr"][2], "#5a3a24", .45), c["cp"][2][1]; r = R(seed); mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + 26
    g = '<g' + (f' class="{cls}"' if cls else "") + f'><path d="M{x0} {y0 - w * .62:.0f} Q{mx} {my - w * .5:.0f} {x1} {y1 - w * .34:.0f} L{x1} {y1 + w * .3:.0f} Q{mx} {my + w * .56:.0f} {x0} {y0 + w * .7:.0f}Z" fill="{a}"/><path d="M{x0} {y0 + w * .2:.0f} Q{mx} {my + w * .3:.0f} {x1} {y1 + w * .12:.0f} L{x1} {y1 + w * .3:.0f} Q{mx} {my + w * .56:.0f} {x0} {y0 + w * .7:.0f}Z" fill="#000" opacity=".25"/>'
    if moss: g += f'<path d="M{x0} {y0 - w * .6:.0f} Q{mx} {my - w * .48:.0f} {x1} {y1 - w * .33:.0f}" stroke="{c["cp"][2][0]}" stroke-width="{w * .3:.0f}" fill="none" stroke-linecap="round"/><path d="M{x0} {y0 - w * .7:.0f} Q{mx} {my - w * .58:.0f} {x1} {y1 - w * .42:.0f}" stroke="{hl}" stroke-width="{w * .1:.0f}" fill="none" stroke-linecap="round" stroke-dasharray="26 18"/>'
    if brom:
        for f in (.12, .9):
            bx, by = x0 + (x1 - x0) * f, (1 - f) ** 2 * y0 + 2 * f * (1 - f) * my + f * f * y1 + w * .1; g += "".join(hoja_pl(round(bx), round(by), 120, q, .1, (c["cp"][2][0], c["cp"][3][0], hl)) for q in (-70, -40, 40, 70, -12, 14)) + f'<path d="M{bx:.0f} {by - 20:.0f} l-9 -46 l9 -22 l9 22Z" fill="#ff5a4a"/>'
    return g + '</g>'

# ---------------------------------------------------------------- las aves
CV = dict(tucan="#ffb52e", guacamayo="#ff4a3c", tangara="#38b6ff", loro="#7be04a", gallito="#ff7a2a", jilguero="#ffd92e", colibri="#c084ff", paloma="#ffa9a0")      # color del canto de cada ave
CANTO = dict(tucan=((0, 1), (.2, 1), (.4, 0)), guacamayo=((0, 2), (.16, 0), (.32, 2)), tangara=((0, 1), (.15, 3), (.3, 2), (.46, 1)), loro=((0, 0), (.14, 1), (.28, 2)), gallito=((0, 0), (.22, 2)), jilguero=((0, 3), (.11, 2), (.22, 3), (.33, 1)), colibri=((0, 3), (.09, 3), (.18, 3)), paloma=((0, 0), (.3, 1), (.6, 0)))   # (segundo, altura): la misma tabla suena en audio.py
AV = {    # espalda · vientre · cabeza · garganta · ala (cerca del hombro, medio, puntas) · cola · pata · anillo del ojo · pico · escala
    "tucan":     dict(e="#1b1d2b", v="#1b1d2b", c="#1b1d2b", g="#ffe37a", a=("#2b3044", "#232739", "#12141f"), q="#12141f", p="#5a86a8", o="#4cc0f0", pk="tucan", s=1.12, vt="#e8402e"),
    "guacamayo": dict(e="#e8352b", v="#d42a26", c="#e8352b", g="#e8352b", a=("#e8352b", "#ffc928", "#2478e0"), q="#e8352b", p="#4a4450", o="#fff4e6", pk="gancho", s=1.22, vt="#c0201f"),
    "tangara":   dict(e="#1c5fd8", v="#49c8ff", c="#27d6cf", g="#6a3ce0", a=("#1c5fd8", "#143f9a", "#0c2350"), q="#0f2f78", p="#2a3450", o="#0c2350", pk="cono", s=.82, vt="#ffb52e"),
    "loro":      dict(e="#38b344", v="#7ad64a", c="#38b344", g="#8fe04e", a=("#2f9a40", "#e8402e", "#2166c8"), q="#23803a", p="#6a7078", o="#fff4e6", pk="gancho2", s=1.0, vt="#d8e84a"),
    "gallito":   dict(e="#ff5a22", v="#ff7a34", c="#ff5a22", g="#ff6a2a", a=("#2c2f3e", "#9aa0b4", "#14161f"), q="#1b1d29", p="#ffc23a", o="#ffe0a0", pk="cresta", s=1.0, vt="#ff7a34"),
    "jilguero":  dict(e="#e8b812", v="#ffe23a", c="#ffd92e", g="#ffe85a", a=("#3c3a30", "#fff3c4", "#1f1e1a"), q="#26251f", p="#7a5a34", o="#1f1e1a", pk="cono", s=.76, vt="#fff3a0"),
    "colibri":   dict(e="#1fae74", v="#8ae6c0", c="#1fae74", g="#a63cf0", a=("#1a8a62", "#146a58", "#0e4644"), q="#0e4a5a", p="#26303a", o="#0e3a34", pk="aguja", s=.62, vt="#d8fff0"),
    "paloma":    dict(e="#a4524e", v="#e0958a", c="#d98a84", g="#f0b0a4", a=("#8e4644", "#74383a", "#54282e"), q="#5e2c32", p="#ff5a50", o="#ffd0a0", pk="fino", s=.94, vt="#f0c0b0"),
}
def _pico(k, i, c):
    """pico (dentro de la cabeza, que está centrada en 0,0 y mira a +x). La mandíbula de abajo ({i}-bk) se abre con rotación en (20, 8)"""
    lo = lambda s: f'<g id="{i}-bk">{s}</g>'
    if k == "tucan": return lo('<path d="M22 6 C60 12 100 16 132 40 C104 40 58 34 24 24Z" fill="#f08a1c"/><path d="M118 32 L134 41 L108 39Z" fill="#1b1d2b"/>') + '<path d="M20 -20 C58 -42 122 -32 140 34 C142 42 134 42 130 34 C118 16 70 10 22 10Z" fill="#ff9a24"/><path d="M24 -20 C62 -38 116 -28 134 18 C112 -10 68 -18 24 -8Z" fill="#ffe04e"/><path d="M122 4 C134 16 141 28 140 36 C139 42 133 40 130 34 C128 26 126 18 122 4Z" fill="#1b1d2b"/><path d="M20 -22 Q31 -4 23 20" stroke="#1b1d2b" stroke-width="7" fill="none" stroke-linecap="round"/>'
    if k in ("gancho", "gancho2"):
        a, b = ("#fff0d8", "#3a3440") if k == "gancho" else ("#d8d2c4", "#6a6468"); return lo(f'<path d="M20 10 C34 12 42 18 40 28 C32 34 22 30 18 22Z" fill="{b}"/>') + f'<path d="M18 -20 C46 -26 62 -8 58 18 C57 32 50 38 46 34 C46 20 38 10 18 8Z" fill="{a}"/><path d="M58 6 C60 22 54 38 47 34 C48 24 50 16 58 6Z" fill="{b}" opacity=".8"/><circle cx="30" cy="-10" r="3" fill="{b}" opacity=".7"/>'
    if k == "cresta": return lo('<path d="M26 8 L46 10 L26 16Z" fill="#e0a020"/>') + '<path d="M24 0 L50 8 L24 10Z" fill="#ffc83a"/>'
    if k == "aguja": return lo('<path d="M26 4 L112 6 L26 9Z" fill="#101820"/>') + '<path d="M24 -4 L116 4 L24 5Z" fill="#26303a"/>'
    if k == "fino": return lo('<path d="M26 6 L54 11 L27 14Z" fill="#3a2a30"/>') + '<path d="M26 -3 Q42 -4 57 9 Q42 9 27 8Z" fill="#54424a"/>'
    return lo('<path d="M24 6 L54 10 L25 17Z" fill="#3a3a44"/>') + '<path d="M22 -9 Q44 -8 58 8 L24 9Z" fill="#54545e"/>'
def _cabeza_av(i, k, ojo="abierto"):
    c = AV[k]; g = ""
    if c["pk"] == "cresta": g += f'<path d="M-32 6 C-52 -40 -14 -78 26 -62 C56 -50 58 -14 44 4 Q8 20 -32 6Z" fill="{c["e"]}"/><path d="M-24 -10 C-32 -44 0 -66 28 -52" stroke="#c23a12" stroke-width="6" fill="none" stroke-linecap="round"/>'
    g += f'<circle r="34" fill="{c["c"]}"/>'
    if k == "tucan": g += f'<path d="M4 34 C28 30 38 14 34 -8 C24 -14 10 -6 4 6 C-4 18 -6 28 4 34Z" fill="{c["g"]}"/>'
    if k == "guacamayo": g += '<path d="M2 -20 C20 -26 34 -16 34 4 C34 20 20 26 8 20 C-4 12 -6 -12 2 -20Z" fill="#fff4e6"/><path d="M6 8 l18 -2 M8 14 l16 -1" stroke="#e8352b" stroke-width="2.4" stroke-linecap="round"/>'
    if k == "loro": g += '<path d="M-10 -32 C10 -40 32 -28 33 -10 C18 -20 2 -20 -10 -32Z" fill="#ffd93a"/>'
    if k == "jilguero": g += '<path d="M-22 -26 C-4 -42 28 -36 33 -12 C16 -20 -4 -14 -22 -26Z" fill="#26251f"/>'
    if k == "tangara": g += '<path d="M12 -30 C28 -26 36 -10 33 6 C24 2 14 -12 12 -30Z" fill="#0c2350"/>'
    if k in ("colibri", "paloma"): g += f'<path d="M34 6 C32 26 14 38 -6 34 C6 22 20 12 34 6Z" fill="{c["g"]}"/>'
    g += _pico(c["pk"], i, c); ex, ey = (12, -8) if k != "gallito" else (14, -6)
    if ojo == "abierto": g += f'<g id="{i}-ey"><circle cx="{ex}" cy="{ey}" r="11.5" fill="{c["o"]}"/><circle cx="{ex + 1}" cy="{ey}" r="7.4" fill="#0c0c14"/><circle cx="{ex + 3.6}" cy="{ey - 3}" r="2.7" fill="#fff"/></g>'
    else: g += f'<g id="{i}-ey"><path d="M{ex - 11} {ey} Q{ex} {ey + 9} {ex + 11} {ey}" stroke="{"#fff4e6" if k == "tucan" else "#1b1d2b"}" stroke-width="4.5" fill="none" stroke-linecap="round"/></g>'
    return g + '<path d="M-22 -18 Q-10 -31 6 -30" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" opacity=".28"/>'
def AVE(i, k, x=0, y=0, s=1.0, flip=1, gris=False, ojo="abierto", patas=True, cls=None):
    """ave posada, de perfil, mirando a +x (flip=-1: a −x). (x,y) = las patas; ≈ 210 px de alto a s=1. ids {i} (cuerpo entero), {i}-hd (cabeza, pivote en 28 −150), {i}-bk (pico de abajo), {i}-wg (ala), {i}-tl (cola)"""
    c = AV[k]; z = s * c["s"]; a, b, d = c["a"]
    g = f'<g transform="translate({x},{y}) scale({z * flip:.3f},{z:.3f})"><g id="{i}"' + (f' class="{cls}"' if cls else "") + '>'
    # cola
    if k == "guacamayo": t = f'<path d="M-34 -52 C-62 10 -86 90 -98 190 C-80 178 -52 90 -14 -14Z" fill="{c["q"]}"/><path d="M-30 -30 C-52 40 -64 90 -70 158 C-54 140 -34 70 -10 0Z" fill="#2478e0"/><path d="M-36 -46 C-62 14 -84 90 -96 180" stroke="#ff8a5a" stroke-width="4" fill="none" opacity=".6"/>'
    elif k == "colibri": t = f'<path d="M-30 -40 C-54 -6 -74 30 -84 62 L-60 40 L-52 66 C-40 34 -24 10 -8 -16Z" fill="{c["q"]}"/>'
    else: L = dict(tucan=84, tangara=62, loro=58, gallito=44, jilguero=60, paloma=76)[k]; t = f'<path d="M-32 -54 L{-44 - L * .62:.0f} {L * .62:.0f} L{-20 - L * .5:.0f} {L * .84:.0f} L-6 -16Z" fill="{c["q"]}"/><path d="M-20 -34 L{-32 - L * .56:.0f} {L * .72:.0f}" stroke="#fff" stroke-width="3" opacity=".16"/>'
    g += f'<g id="{i}-tl">{t}</g>'
    if patas: g += f'<path d="M-2 -20 L0 2 M20 -24 L20 2" stroke="{c["p"]}" stroke-width="8" stroke-linecap="round"/><path d="M-14 4 L12 4 M8 4 L36 4" stroke="{c["p"]}" stroke-width="8" stroke-linecap="round"/>'
    g += f'<path d="M30 -156 C66 -132 72 -70 38 -32 C18 -10 -22 -8 -44 -34 C-64 -60 -42 -122 -12 -150 Z" fill="{c["e"]}"/><path d="M36 -146 C68 -122 68 -66 38 -34 C22 -16 2 -12 -14 -18 C24 -46 36 -96 16 -146Z" fill="{c["v"]}"/>'
    if k == "tucan": g += f'<path d="M30 -156 C60 -140 70 -112 62 -92 C44 -84 24 -96 14 -120 Q8 -142 12 -152Z" fill="{c["g"]}"/><path d="M62 -94 C46 -84 26 -94 15 -116" stroke="#e8402e" stroke-width="7" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M-14 -18 C-2 -12 16 -14 28 -24 Q10 -34 -6 -26Z" fill="{c["vt"]}"/>'
    # ala plegada
    g += f'<g id="{i}-wg"><path d="M2 -138 C-38 -126 -66 -70 -92 4 C-62 -2 -18 -30 8 -66 C24 -92 18 -124 2 -138Z" fill="{d}"/><path d="M2 -138 C-34 -126 -58 -84 -76 -26 C-46 -36 -12 -52 9 -76 C22 -98 16 -126 2 -138Z" fill="{b}"/><path d="M2 -138 C-26 -128 -44 -102 -54 -66 C-30 -70 -4 -76 12 -92 C18 -110 12 -130 2 -138Z" fill="{a}"/><path d="M-20 -70 Q-46 -40 -74 -12 M2 -72 Q-26 -36 -58 -8" stroke="#000" stroke-width="3" opacity=".22" fill="none" stroke-linecap="round"/><path d="M-6 -126 Q-32 -108 -44 -78" stroke="#fff" stroke-width="4" opacity=".25" fill="none" stroke-linecap="round"/></g>'
    g += f'<g transform="translate(26,-172)"><g id="{i}-hd">{_cabeza_av(i, k, ojo)}</g></g></g></g>'
    return GRIS(g, .96, .62) if gris else g
def CANTA(i, k, t0, n=1, gap=.9, tilt=-13):
    """abre el pico y alza la cabeza en cada nota de su canto (CANTO). Una sola vez por ave y escena: n = repeticiones"""
    js = ""
    for q in range(n):
        t = t0 + q * gap; T_ = [a for a, _ in CANTO[k]]
        js += TO(f"#{i}-hd", {"rotation": tilt, "svgOrigin": "-6 24", "duration": .12, "ease": "power2.out"}, t) + TO(f"#{i}-hd", {"rotation": 0, "svgOrigin": "-6 24", "duration": .2, "ease": "power1.inOut"}, t + T_[-1] + .16)
        for a in T_: js += FT(f"#{i}-bk", {"rotation": 3, "svgOrigin": "20 8"}, {"rotation": 24, "duration": .055, "ease": "power1.out", "yoyo": True, "repeat": 1, "immediateRender": False}, round(t + a, 3))
    return js
def AVEJS(i, d, ph=0.0, amp=4):
    """vida de un ave posada: respira y mueve la cola"""
    return FT(f"#{i}", {"y": 0}, {"y": -amp, "duration": .62, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .62))}, ph) + FT(f"#{i}-tl", {"rotation": -4, "svgOrigin": "-20 -34"}, {"rotation": 5, "duration": .85, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .85))}, ph)
def notasv(p, k, x, y, s=1.0, cls="nt", dx=62, dir=1, col=None):
    """el canto dibujado: una nota de luz por sonido, a la altura de su tono, unidas por un hilo. Clases .{p}-{cls}0, 1, 2… Aparecen con CANTAV"""
    c = col or CV[k]; P = [(x + dir * dx * s * (.6 + q), y - h * 38 * s - q * 14 * s) for q, (_, h) in enumerate(CANTO[k])]; g = ""
    for q, (a, b) in enumerate(P):
        if q: g += f'<g class="{p}-{cls}{q}" opacity="0"><path d="M{P[q - 1][0]:.0f} {P[q - 1][1]:.0f} L{a:.0f} {b:.0f}" stroke="{c}" stroke-width="{5 * s:.1f}" stroke-linecap="round" opacity=".55"/></g>'
        g += f'<g class="{p}-{cls}{q}" opacity="0"><circle cx="{a:.0f}" cy="{b:.0f}" r="{30 * s:.0f}" fill="{c}" opacity=".2"/><ellipse cx="{a:.0f}" cy="{b:.0f}" rx="{17 * s:.0f}" ry="{14 * s:.0f}" fill="{c}" transform="rotate(-18 {a:.0f} {b:.0f})"/><ellipse cx="{a - 5 * s:.0f}" cy="{b - 5 * s:.0f}" rx="{5 * s:.0f}" ry="{3.5 * s:.0f}" fill="#fff" opacity=".8"/></g>'
    return f'<g class="{p}-{cls}g">{g}</g>'
def CANTAV(p, k, t0, cls="nt", hold=.7, rise=26, out=True):
    """las notas aparecen al ritmo del canto y suben; out: se apagan al final"""
    js = "".join(FT(f".{p}-{cls}{q}", {"opacity": 0}, {"opacity": 1, "duration": .07, "ease": "none"}, round(t0 + a, 3)) for q, (a, _) in enumerate(CANTO[k])); T1 = CANTO[k][-1][0]
    js += FT(f".{p}-{cls}g", {"y": 0}, {"y": -rise, "duration": T1 + hold + .35, "ease": "sine.out"}, round(t0, 3))
    return js + (TO(f".{p}-{cls}g", {"opacity": 0, "duration": .3, "ease": "power1.in"}, round(t0 + T1 + hold, 3)) if out else "")
def pluma_c(x, y, s=1.0, rot=0, k="tangara", cls=None, col=None, glow=False, gris=False):
    """una pluma de color (≈ 150 px a s=1). (x,y) = centro"""
    c = AV[k]; a, b = col or ((c["v"], c["e"]) if k not in ("tucan", "gallito") else ("#ffe37a", "#ff9a24") if k == "tucan" else ("#ff8a3a", "#ff5a22"))
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g' + (f' class="{cls}"' if cls else "") + '>'
    if glow: g += "".join(f'<ellipse rx="{q}" ry="{q * 1.5}" fill="{a}" opacity="{o}"/>' for q, o in ((78, .08), (58, .1), (42, .12)))
    g += f'<path d="M0 84 C-6 60 -30 34 -30 -8 C-30 -46 -12 -72 4 -82 C20 -62 32 -36 28 0 C26 34 8 58 0 84Z" fill="{b}"/><path d="M0 84 C-6 60 -30 34 -30 -8 C-30 -46 -12 -72 4 -82 C2 -30 2 30 0 84Z" fill="{a}"/><path d="M0 96 C0 40 4 -20 4 -76" stroke="#fff" stroke-width="3.4" fill="none" stroke-linecap="round" opacity=".8"/><path d="M-26 14 L-10 4 M-29 -14 L-12 -22 M26 18 L10 8" stroke="#000" stroke-width="3" opacity=".22" stroke-linecap="round"/>'
    g += '</g></g>'; return GRIS(g, .96, .72) if gris else g
def AVEV(i, k, x=0, y=0, s=1.0, flip=1, gris=False, cls=None):
    """ave en vuelo, de perfil, hacia +x. (x,y) = centro del cuerpo; ≈ 300 px de largo a s=1. ids {i}, {i}-w1 (ala cercana), {i}-w2 (ala lejana): se baten con VUELA"""
    c = AV[k]; z = s * (.75 + c["s"] * .25); a, b, d = c["a"]; L = dict(guacamayo=190, colibri=60, tucan=96, paloma=86).get(k, 72)
    g = f'<g transform="translate({x},{y}) scale({z * flip:.3f},{z:.3f})"><g id="{i}"' + (f' class="{cls}"' if cls else "") + '>'
    al = lambda q: f'<path d="M34 -8 C20 -70 -30 -130 -92 -176 C-104 -150 -96 -126 -110 -118 C-104 -92 -96 -80 -104 -66 C-88 -44 -74 -36 -76 -22 C-50 -4 -10 6 18 4Z" fill="{d}"/><path d="M34 -8 C22 -60 -16 -104 -60 -136 C-74 -92 -70 -52 -52 -16 C-30 -2 -4 4 18 4Z" fill="{b}"/><path d="M34 -8 C26 -44 4 -72 -24 -94 C-38 -62 -36 -34 -24 -8 Q-4 4 18 4Z" fill="{a}"/><path d="M-20 -86 Q-50 -110 -86 -146 M-32 -50 Q-60 -70 -98 -92 M-28 -20 Q-54 -34 -84 -46" stroke="#000" stroke-width="3" opacity=".2" fill="none" stroke-linecap="round"/>'
    g += f'<g id="{i}-w2" opacity=".85"><g transform="translate(14,-2) scale(.9)">{al(1)}<path d="M34 -8 C20 -70 -30 -130 -92 -176 C-96 -100 -76 -40 18 4Z" fill="#000" opacity=".2"/></g></g>'
    g += f'<path d="M-44 -10 L{-60 - L} {8 + L * .12:.0f} L{-48 - L * .8:.0f} {26 + L * .1:.0f} L-34 22Z" fill="{c["q"]}"/>' + (f'<path d="M-44 4 L{-40 - L * .8:.0f} {24 + L * .1:.0f} L-34 20Z" fill="#2478e0"/>' if k == "guacamayo" else "")
    g += f'<path d="M66 -24 C40 -44 -20 -34 -58 0 C-40 26 10 38 48 24 C66 14 76 -6 66 -24Z" fill="{c["e"]}"/><path d="M70 -4 C62 18 20 40 -30 18 C0 20 40 10 66 -14Z" fill="{c["v"]}"/><g transform="translate(74,-16) scale(.8)"><g id="{i}-hd">{_cabeza_av(i, k)}</g></g><g id="{i}-w1">{al(0)}</g></g></g>'
    return GRIS(g, .96, .62) if gris else g
def VUELA(i, d, per=.17, t0=0.0, bob=10):
    n = max(1, int(d / per)); js = ""
    for w, lo in (("w1", -.62), ("w2", -.5)): js += FT(f"#{i}-{w}", {"scaleY": 1, "svgOrigin": "10 -4"}, {"scaleY": lo, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0)
    return js + FT(f"#{i}", {"y": bob}, {"y": -bob, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0)
def AVEF(i, k, x=0, y=0, s=1.0, rot=0, cls=None):
    """ave de frente con las alas abiertas (viene hacia nosotros). (x,y) = centro; ≈ 430 px de ancho a s=1. ids {i}, {i}-wl, {i}-wr: se baten con VIENEF"""
    c = AV[k]; a, b, d = c["a"]; w = f'<path d="M14 -10 C40 -74 110 -112 210 -120 C204 -98 212 -88 198 -76 C200 -58 188 -48 180 -44 C176 -26 160 -20 148 -20 C136 -4 110 4 90 0 C60 18 30 24 12 20Z" fill="{d}"/><path d="M14 -10 C38 -62 90 -92 158 -98 C156 -60 130 -30 96 -14 C60 10 30 22 12 18Z" fill="{b}"/><path d="M14 -10 C34 -48 64 -68 104 -74 C102 -46 74 -16 44 4 Q24 16 12 16Z" fill="{a}"/><path d="M96 -66 Q140 -90 190 -102 M80 -34 Q130 -52 178 -58 M56 -4 Q96 -18 140 -28" stroke="#000" stroke-width="3" fill="none" opacity=".2" stroke-linecap="round"/>'
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><g id="{i}"' + (f' class="{cls}"' if cls else "") + f'><path d="M-14 36 L-22 {120 if k == "guacamayo" else 84} L0 {150 if k == "guacamayo" else 92} L22 {120 if k == "guacamayo" else 84} L14 36Z" fill="{c["q"]}"/><g id="{i}-wr">{w}</g><g id="{i}-wl"><g transform="scale(-1,1)">{w}</g></g>'
    g += f'<path d="M0 -44 C34 -40 42 0 28 36 Q0 62 -28 36 C-42 0 -34 -40 0 -44Z" fill="{c["v"]}"/><circle cy="-44" r="33" fill="{c["c"]}"/>'
    if k == "guacamayo": g += '<path d="M-28 -52 Q-14 -66 -6 -44 Q-10 -28 -24 -32Z M28 -52 Q14 -66 6 -44 Q10 -28 24 -32Z" fill="#fff4e6"/>'
    if k == "tucan": g += '<path d="M-28 -30 Q0 -8 28 -30 Q24 4 0 10 Q-24 4 -28 -30Z" fill="#ffe37a"/>'
    if k == "gallito": g += f'<path d="M-10 -70 Q0 -104 10 -70 L8 -40 L-8 -40Z" fill="#c23a12"/>'
    if k == "loro": g += '<path d="M-20 -70 Q0 -82 20 -70 Q12 -54 0 -54 Q-12 -54 -20 -70Z" fill="#ffd93a"/>'
    pk = dict(tucan=("#ff9a24", 15, 30), guacamayo=("#fff0d8", 13, 24), loro=("#d8d2c4", 12, 20), gallito=("#ffc83a", 7, 12)).get(k, ("#3a3a44", 7, 14))
    g += "".join(f'<circle cx="{q * 17}" cy="-50" r="8.5" fill="{c["o"]}"/><circle cx="{q * 16}" cy="-50" r="5.6" fill="#0c0c14"/><circle cx="{q * 16 + 2}" cy="-52" r="2" fill="#fff"/>' for q in (-1, 1)) + f'<path d="M{-pk[1]} -42 Q0 {-42 - pk[1] * .7:.0f} {pk[1]} -42 Q{pk[1] * .7:.0f} {-42 + pk[2] * .6:.0f} 0 {-42 + pk[2]} Q{-pk[1] * .7:.0f} {-42 + pk[2] * .6:.0f} {-pk[1]} -42Z" fill="{pk[0]}"/><path d="M0 -44 L0 {-44 + pk[2]}" stroke="#000" stroke-width="2.4" opacity=".25"/>'
    return g + '</g></g>'
def ALETEA(i, d, per=.16, t0=0.0, baja=52):
    """aleteo de frente: las alas giran desde el hombro (con scaleY pasaban por cero y en la mitad de los fotogramas eran una raya). Aves grandes sobre fondo claro: per ≥ .6 y baja ≈ 38, o destellos.py falla (con .13 daban 7 destellos/s)"""
    n = max(1, int(d / per)); return "".join(FT(f"#{i}-{w}", {"rotation": -q * 20, "scaleY": 1.05, "svgOrigin": "0 0"}, {"rotation": q * baja, "scaleY": .78, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": n}, t0) for w, q in (("wl", -1), ("wr", 1)))

# ---------------------------------------------------------------- cabezas (Etsa, el niño de la resortera, el viejo)
def _ojosn(i, st, iris="#6a3a1c", s=1.0, look=0, ly=0, ceja="#241610", gc=5):
    """ojos grandes con iris y párpado. st: calm | sad | wow | cerr (cerrados) | risa | firme"""
    if st in ("cerr", "risa"): dy = 1 if st == "cerr" else -1; o = "".join(f'<path d="M{q * 21 - 13} {-1 - 5 * (dy < 0)} Q{q * 21} {-1 + 12 * dy} {q * 21 + 13} {-1 - 5 * (dy < 0)}" stroke="{ceja}" stroke-width="5" fill="none" stroke-linecap="round"/>' for q in (-1, 1))
    else:
        ry = dict(wow=19, firme=13).get(st, 16); o = "".join(f'<ellipse cx="{q * 21}" cy="-2" rx="14.5" ry="{ry}" fill="#fffaf0"/><circle cx="{q * 21 + look}" cy="{-1 + ly}" r="{9.6 if st != "wow" else 8.6}" fill="{iris}"/><circle cx="{q * 21 + look}" cy="{-1 + ly}" r="5.4" fill="#120a08"/><circle cx="{q * 21 + look + 3.6}" cy="{-5 + ly}" r="3" fill="#fff"/><circle cx="{q * 21 + look - 3}" cy="{3 + ly}" r="1.5" fill="#fff" opacity=".8"/><path d="M{q * 21 - 15} {-ry * .55 - 1 + (-5 * q if st == "sad" else 4 * q if st == "firme" else 0):.0f} Q{q * 21} {-ry - 6} {q * 21 + 15} {-ry * .55 - 1 + (5 * q if st == "sad" else -4 * q if st == "firme" else 0):.0f}" stroke="{ceja}" stroke-width="4" fill="none" stroke-linecap="round"/>' for q in (-1, 1))
    b = dict(sad=("M-40 -21 Q-25 -29 -9 -37", "M40 -21 Q25 -29 9 -37"), wow=("M-38 -36 Q-23 -46 -8 -40", "M38 -36 Q23 -46 8 -40"), firme=("M-38 -34 Q-23 -32 -8 -25", "M38 -34 Q23 -32 8 -25")).get(st, ("M-37 -29 Q-23 -37 -9 -31", "M37 -29 Q23 -37 9 -31"))
    return f'<g id="{i}-eyes">{o}</g>' + "".join(f'<path d="{q}" stroke="{ceja}" stroke-width="{gc}" fill="none" stroke-linecap="round"/>' for q in b)
def _bocan(i, st, lab="#8a3a2e"):
    m = {"calm": f'<path d="M-10 31 Q0 38 10 31" stroke="{lab}" stroke-width="4.4" fill="none" stroke-linecap="round"/>', "sad": f'<path d="M-11 36 Q0 26 11 36" stroke="{lab}" stroke-width="4.4" fill="none" stroke-linecap="round"/>', "firme": f'<path d="M-10 33 L10 33" stroke="{lab}" stroke-width="4.4" fill="none" stroke-linecap="round"/>',
         "wow": f'<ellipse cy="34" rx="8" ry="10" fill="#4a1a18"/><ellipse cy="39" rx="5" ry="4" fill="#d06a62"/>', "risa": '<path d="M-19 26 Q0 56 19 26 Q0 31 -19 26Z" fill="#4a1a18"/><path d="M-15 28 Q0 33 15 28 L13 33 Q0 37 -13 33Z" fill="#fffaf0"/><ellipse cy="43" rx="8" ry="4.5" fill="#d06a62"/>', "silba": f'<circle cy="33" r="8.5" fill="{lab}"/><circle cy="33" r="4.2" fill="#3a1210"/>'}
    return f'<g id="{i}-mouth">{m.get(st, m["calm"])}</g>'
PIEL, PIEL2 = "#b9794c", "#96593a"
def CABN(i, p, face="front", ojo="calm", boca=None, look=0, ly=0, quien="etsa"):
    """cabeza centrada en (0,0), radio ≈ 56. quien: etsa | nino | viejo. face: front | side (a +x) | back. ids {i}-eyes, {i}-mouth, {i}-ck (mejilla que se infla, solo side)"""
    boca = boca or (ojo if ojo in ("sad", "wow", "risa", "firme") else "calm"); vj = quien == "viejo"; sk, sk2 = (PIEL, PIEL2) if quien == "etsa" else ("#c08a60", "#9a6644"); h, hl = ("#f2efe8", "#ffffff") if vj else ("#1d1518", "#5a4650") if quien == "etsa" else ("#2c1c14", "#6a4a34")
    g = ""
    if quien == "etsa": g += f'<path d="M-54 -10 C-62 10 -58 28 -48 34 L48 34 C58 28 62 10 54 -10Z" fill="{mez(h, "#000000", .25)}"/>' if face != "side" else ""
    g += f'<rect x="-15" y="38" width="30" height="34" rx="9" fill="{sk2}"/>'
    if face == "back": return g + f'<ellipse rx="57" ry="60" fill="{sk}"/>' + (f'<path d="M-61 6 C-66 -78 66 -78 61 6 C60 22 54 30 46 34 Q0 46 -46 34 C-54 30 -60 22 -61 6Z" fill="{h}"/><path d="M-34 -44 C-46 0 -42 18 -32 36 M0 -56 L0 40 M34 -44 C46 0 42 18 32 36" stroke="{hl}" stroke-width="4" fill="none" opacity=".35" stroke-linecap="round"/>' if quien == "etsa" else f'<path d="M-58 4 C-62 -72 62 -72 58 4 C52 40 24 52 0 52 C-24 52 -52 40 -58 4Z" fill="{h}"/>')
    if face == "side":
        g += f'<path d="M-50 -4 C-50 -48 -20 -62 6 -61 C38 -59 52 -38 52 -14 C52 -8 54 -4 60 6 C66 14 60 19 53 19 C54 25 55 28 52 32 C52 42 44 56 22 57 C-24 58 -50 34 -50 -4Z" fill="{sk}"/><path d="M-50 -4 C-50 34 -24 58 22 57 C6 48 -24 36 -30 -10Z" fill="{sk2}" opacity=".5"/>'
        g += f'<g id="{i}-ck"><circle cx="33" cy="27" r="15" fill="{mez(sk, "#ffffff", .1)}"/><circle cx="33" cy="26" r="10" fill="#e0705a" opacity=".35"/></g>' if quien != "viejo" else '<circle cx="30" cy="24" r="11" fill="#e0705a" opacity=".28"/>'
        if ojo in ("cerr", "risa"): g += f'<g id="{i}-eyes"><path d="M18 -4 Q30 {6 if ojo == "cerr" else -16} 41 -5" stroke="#241610" stroke-width="5" fill="none" stroke-linecap="round"/></g>'
        else: g += f'<g id="{i}-eyes"><ellipse cx="29" cy="-6" rx="13" ry="{18 if ojo == "wow" else 15.5}" fill="#fffaf0"/><circle cx="{34 + look}" cy="{-5 + ly}" r="9" fill="#6a3a1c"/><circle cx="{35 + look}" cy="{-5 + ly}" r="5" fill="#120a08"/><circle cx="{37 + look}" cy="{-9 + ly}" r="2.8" fill="#fff"/><path d="M15 -15 Q28 -28 42 -17" stroke="#241610" stroke-width="4" fill="none" stroke-linecap="round"/></g>'
        g += f'<path d="M16 {-32 if ojo != "wow" else -40} Q30 {-41 if ojo != "wow" else -50} 43 {-33 if ojo != "sad" else -28}" stroke="{h if vj else "#241610"}" stroke-width="{8 if vj else 5}" fill="none" stroke-linecap="round"/>'
        g += f'<g id="{i}-mouth">' + (f'<ellipse cx="53" cy="31" rx="7" ry="6.5" fill="#8a3a2e"/><circle cx="56" cy="31" r="2.8" fill="#3a1210"/>' if boca == "silba" else '<path d="M34 28 Q46 44 54 28Z" fill="#4a1a18"/><path d="M36 29 L52 29 L50 33 L39 33Z" fill="#fffaf0"/>' if boca == "risa" else '<ellipse cx="46" cy="34" rx="6" ry="8" fill="#4a1a18"/>' if boca == "wow" else f'<path d="M36 {33 if boca != "sad" else 38} Q46 {38 if boca != "sad" else 31} 53 {31 if boca != "sad" else 37}" stroke="#8a3a2e" stroke-width="4.4" fill="none" stroke-linecap="round"/>') + '</g>'
        g += f'<ellipse cx="-8" cy="4" rx="9" ry="13" fill="{sk}"/><path d="M-11 -2 Q-3 4 -9 11" stroke="{sk2}" stroke-width="3" fill="none"/>'
        if quien == "etsa": g += f'<path d="M50 -32 C44 -68 6 -76 -22 -66 C-58 -52 -66 -10 -58 20 C-54 32 -48 36 -38 36 C-32 28 -30 22 -24 14 C-18 16 -12 14 -10 8 C-14 -4 -12 -16 -6 -30 Q12 -34 24 -40 Q38 -34 50 -32Z" fill="{h}"/><path d="M34 -52 C8 -62 -34 -56 -44 -4" stroke="{hl}" stroke-width="6" fill="none" opacity=".6" stroke-linecap="round"/>'
        elif vj: g += f'<path d="M4 -62 C-34 -66 -62 -38 -56 0 C-54 16 -46 26 -36 28 C-28 14 -26 0 -18 -10 C-10 -20 -8 -40 4 -62Z" fill="{h}"/><path d="M34 14 q8 8 3 16 M24 -2 l-7 4 M24 4 l-6 6" stroke="{sk2}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".8"/>'
        else: g += f'<path d="M48 -26 C40 -68 -20 -76 -46 -42 C-60 -22 -54 12 -42 24 C-34 6 -26 -10 -16 -18 Q10 -20 22 -34 Q34 -28 48 -26Z" fill="{h}"/>'
        return g
    g += f'<ellipse cx="-56" cy="6" rx="10" ry="14" fill="{sk}"/><ellipse cx="56" cy="6" rx="10" ry="14" fill="{sk}"/><ellipse rx="56" ry="60" fill="{sk}"/><path d="M12 -58 C60 -50 70 40 6 60 C40 40 44 -30 12 -58Z" fill="{sk2}" opacity=".35"/><circle cx="-34" cy="20" r="11" fill="#e0705a" opacity=".32"/><circle cx="34" cy="20" r="11" fill="#e0705a" opacity=".32"/>'
    g += f'<path d="M-5 13 Q0 {19 if not vj else 22} 6 13" stroke="{sk2}" stroke-width="4" fill="none" stroke-linecap="round"/>' + _ojosn(i, ojo, look=look, ly=ly, ceja="#241610" if not vj else "#5a4a40", gc=5) + _bocan(i, boca)
    if quien == "etsa": g += f'<path d="M-60 6 C-74 -40 -54 -76 0 -76 C54 -76 74 -40 60 6 Q52 6 49 -6 C50 -18 49 -28 46 -38 Q34 -46 22 -42 Q12 -50 2 -42 Q-10 -50 -20 -42 Q-34 -46 -46 -38 C-49 -28 -50 -18 -49 -6 Q-52 6 -60 6Z" fill="{h}"/><path d="M-40 -54 C-20 -68 14 -70 36 -58" stroke="{hl}" stroke-width="6" fill="none" opacity=".6" stroke-linecap="round"/>'
    elif vj: g += f'<path d="M-57 10 C-70 -30 -48 -62 -20 -62 C-34 -50 -44 -30 -47 -8Z M57 10 C70 -30 48 -62 20 -62 C34 -50 44 -30 47 -8Z" fill="{h}"/><path d="M-22 -60 Q0 -76 24 -60 Q0 -66 -22 -60Z" fill="{h}"/><path d="M-39 -31 Q-23 -42 -8 -33 M39 -31 Q23 -42 8 -33" stroke="{h}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M-22 -48 Q0 -53 22 -48 M-24 16 Q-26 28 -18 36 M24 16 Q26 28 18 36 M-44 -4 l-7 -4 M-44 2 l-8 1 M44 -4 l7 -4 M44 2 l8 1" stroke="{sk2}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".75"/>'
    else: g += f'<path d="M-58 -2 C-66 -54 -36 -74 2 -72 C40 -74 66 -50 58 -2 C52 -20 44 -30 30 -38 Q10 -26 -12 -36 Q-40 -32 -58 -2Z" fill="{h}"/><path d="M-34 -52 C-14 -64 16 -64 34 -52" stroke="{hl}" stroke-width="5" fill="none" opacity=".5" stroke-linecap="round"/>'
    return g

# ---------------------------------------------------------------- Etsa
TUN, TUN2, TUN3, FAJA = "#f3dfb2", "#9c5230", "#d99a3a", "#c93f2c"
def CERB(x0=0, y0=0, L=520, w=15, op_=True, i=None):
    """cerbatana horizontal: boquilla en (x0,y0), boca en x0+L. {i}-tb"""
    return f'<g' + (f' id="{i}-tb"' if i else "") + f'><path d="M{x0} {y0 - w * .62:.1f} L{x0 + L} {y0 - w * .42:.1f} L{x0 + L} {y0 + w * .42:.1f} L{x0} {y0 + w * .62:.1f}Z" fill="#5a3420"/><path d="M{x0} {y0 - w * .3:.1f} L{x0 + L} {y0 - w * .2:.1f}" stroke="#a8703e" stroke-width="{w * .24:.1f}"/><path d="' + " ".join(f"M{x0 + L * f:.0f} {y0 - w * .55:.1f} l0 {w * 1.1:.1f}" for f in (.24, .27, .52, .55, .8, .83)) + f'" stroke="#e0b060" stroke-width="{w * .3:.1f}"/><path d="M{x0 - 10} {y0 - w * .8:.1f} L{x0 + 12} {y0 - w * .62:.1f} L{x0 + 12} {y0 + w * .62:.1f} L{x0 - 10} {y0 + w * .8:.1f}Z" fill="#e8d2a0"/><ellipse cx="{x0 + L}" cy="{y0}" rx="{w * .22:.1f}" ry="{w * .42:.1f}" fill="#160a06"/></g>'
def _brazo(x0, y0, x1, y1, x2, y2, sk=PIEL, tela=TUN, w=23):
    """brazo doblado: hombro → codo → mano, con manga corta"""
    mx, my = x0 + (x1 - x0) * .55, y0 + (y1 - y0) * .55
    return f'<path d="M{x0} {y0} Q{x1} {y1} {x2} {y2}" stroke="{sk}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M{x0} {y0} L{mx:.0f} {my:.0f}" stroke="{tela}" stroke-width="{w + 9}" stroke-linecap="round"/><circle cx="{x2}" cy="{y2}" r="{w * .6:.1f}" fill="{sk}"/>'
def ETSA(i, p, x=0, y=0, s=1.0, flip=1, face="front", ojo="calm", boca=None, pose="normal", alfa=0, L=520, look=0, ly=0, sombra=True, sol=0.0, tint=None, quien="etsa"):
    """Etsa niño (≈ 345 px a s=1): túnica de algodón a rayas, faja roja y collar de semillas, sin corona de plumas. Pose «sopla» y «hombro» llevan la cerbatana y los dos brazos dentro del rig (nunca tres brazos).
    ids {i}-pos > {i} > {i}-lL/-lR, {i}-body, {i}-aL/-aR (pose normal), {i}-head, {i}-ar (pose sopla: brazos + tubo + cabeza, gira en 4 −206), {i}-tb. sol: brillo dorado detrás"""
    n = quien == "nino"; tu, t2, t3, fj = (TUN, TUN2, TUN3, FAJA) if not n else ("#e9e2cf", "#c8b890", "#c8b890", "#6a4a2c"); sk, sk2 = (PIEL, PIEL2) if not n else ("#c08a60", "#9a6644")
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip:.3f},{s:.3f})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    if sol: g += f'<g id="{i}-hal"><circle cy="-190" r="330" fill="url(#{p}-gold)" opacity="{sol * .7:.2f}"/></g>'
    if sombra: g += '<ellipse cx="0" cy="2" rx="62" ry="11" fill="#000" opacity=".28"/>'
    pn = "" if not n else f'<path d="M-13 -4 L13 -4 L12 50 L-12 50Z" fill="#5a6a80"/>'
    leg = f'<path d="M-11 0 L11 0 L9 92 L-9 92Z" fill="{sk}"/><path d="M-11 0 L-3 0 L-4 92 L-9 92Z" fill="{sk2}" opacity=".5"/>{pn}<path d="M-11 88 L10 88 Q26 94 26 104 Q26 108 18 108 L-10 108 Q-14 100 -11 88Z" fill="{sk}"/><path d="M14 104 l0 -5 M20 104 l0 -4" stroke="{sk2}" stroke-width="2.4" stroke-linecap="round"/>'
    leg2 = leg if face == "side" else leg.replace("M-11 88 L10 88 Q26 94 26 104 Q26 108 18 108 L-10 108 Q-14 100 -11 88Z", "M-10 86 L10 86 Q18 98 14 107 Q0 111 -14 107 Q-18 98 -10 86Z").replace("M14 104 l0 -5 M20 104 l0 -4", "M-5 108 l0 -6 M0 109 l0 -7 M5 108 l0 -6")
    g += limb(f"{i}-lL", -17 if face != "side" else -8, -108, leg2) + limb(f"{i}-lR", 17 if face != "side" else 8, -108, leg2)
    if face == "side": b = "M-24 -212 Q4 -226 28 -210 C38 -170 42 -120 44 -78 Q4 -66 -40 -78 C-36 -120 -32 -170 -24 -212Z"; xs = (-22, -4, 14, 32); m = .0
    else: b = "M-36 -212 Q0 -228 36 -212 C44 -170 50 -124 56 -78 Q0 -64 -56 -78 C-50 -124 -44 -170 -36 -212Z"; xs = (-38, -19, 0, 19, 38); m = .2
    if n: b = b.replace("-78", "-98").replace("-64", "-88").replace("-66", "-88")
    g += f'<g id="{i}-body"><path d="{b}" fill="{tu}"/>'
    if not n: g += (f'<path d="M-48 -142 Q0 -132 48 -142 L58 -72 Q0 -58 -58 -72Z" fill="{t2}"/>' if m else f'<path d="M-35 -142 Q2 -132 41 -142 L47 -72 Q2 -60 -43 -72Z" fill="{t2}"/>') + "".join(f'<path d="M{q * .98:.0f} -136 L{q * 1.14:.0f} -70" stroke="{t3 if k % 2 else "#f3dfb2"}" stroke-width="{6 if k % 2 else 4.5}"/>' for k, q in enumerate(xs))
    else: g += f'<path d="M0 -208 L0 -96" stroke="{t2}" stroke-width="3"/><circle cy="-180" r="3" fill="{fj}"/><circle cy="-150" r="3" fill="{fj}"/>'
    g += (f'<path d="M{-42 if m else -29} -146 Q0 -138 {42 if m else 35} -146 L{44 if m else 37} -130 Q0 -122 {-44 if m else -31} -130Z" fill="{fj}"/>' + (f'<path d="M{-40 if m else -28} -139 Q0 -131 {40 if m else 34} -139" stroke="#ffd98a" stroke-width="3" fill="none" stroke-dasharray="6 6"/>' if not n else ""))
    g += f'<path d="M8 -222 C40 -200 36 -110 48 -76 L56 -78 C50 -124 44 -170 36 -212Z" fill="#000" opacity=".12"/>' if m else ""
    if not n and face != "back": g += "".join(f'<circle cx="{q:.0f}" cy="{-206 + 20 * (1 - (q / 26) ** 2):.0f}" r="4.4" fill="{"#ffcf3a" if k % 2 else "#c93f2c"}"/>' for k, q in enumerate([-24 + 6 * v for v in range(9)]) if m or q > 2)
    g += '</g>'; hd = lambda dx=0, dy=0: f'<g transform="translate({dx},{-270 + dy}) scale(1.12)"><g id="{i}-head">{CABN(i, p, face, ojo, boca, look, ly, quien)}</g></g>'
    if pose == "sopla":
        g += f'<g transform="translate(4,-206) rotate({-alfa}) translate(-4,206)"><g id="{i}-ar">' + _brazo(18, -196, 90, -160, 176, -236, sk2, mez(tu, "#000000", .14)) + hd(4) + CERB(64, -235, L, i=i) + _brazo(-8, -196, 40, -146, 106, -230, sk, tu) + '</g></g>'
    elif pose == "hombro":
        g += hd(2) + f'<g transform="translate(34,-168) rotate(-152)">{CERB(-70, 0, L, i=i)}</g>' + _brazo(-4, -196, 6, -128, 48, -160, sk, tu)
    else:
        arm = f'<path d="M-10 -4 Q0 -14 10 -4 L9 100 Q0 108 -9 100Z" fill="{sk}"/><path d="M-15 -6 Q0 -18 15 -6 L15 42 Q0 50 -15 42Z" fill="{tu}"/>' + ("" if n else f'<path d="M-15 36 Q0 44 15 36" stroke="{t2}" stroke-width="5" fill="none"/>') + f'<circle cy="104" r="12" fill="{sk}"/><path d="M-6 112 l0 6 M0 114 l0 7 M6 112 l0 6" stroke="{sk}" stroke-width="7" stroke-linecap="round"/>'
        if face == "side": g += limb(f"{i}-aL", 6, -198, arm.replace(tu, mez(tu, "#000000", .14))) + hd(4) + limb(f"{i}-aR", -4, -198, arm)
        elif pose == "vara": g += limb(f"{i}-aL", -36, -200, arm) + f'<g transform="translate(72,2) rotate(-90)">{CERB(0, 0, L, i=i)}</g><g transform="translate(36,-200) rotate(-19)"><g id="{i}-aR">{arm}</g></g>' + hd()      # de pie, con la cerbatana apoyada en el suelo
        else: g += limb(f"{i}-aL", -36, -200, arm) + limb(f"{i}-aR", 36, -200, arm) + hd()
    return g + '</g></g>'
def SOPLO(i, t, back=.32):
    """el soplo: la mejilla se infla, la cabeza se echa atrás y el tubo da un golpe hacia delante"""
    return (FT(f"#{i}-ck", {"scale": .5, "svgOrigin": "33 27"}, {"scale": 1.35, "duration": back, "ease": "power2.in"}, round(t - back, 3)) + TO(f"#{i}-ck", {"scale": .55, "svgOrigin": "33 27", "duration": .16, "ease": "power2.out"}, t)
            + FT(f"#{i}-tb", {"x": -7}, {"x": 9, "duration": .07, "ease": "power2.out", "immediateRender": False}, t) + TO(f"#{i}-tb", {"x": 0, "duration": .3, "ease": "power1.out"}, round(t + .08, 3)))
def AIRE(p, x, y, t, dir=1, ang=0, cls="ar", col="#ffffff", L=420):
    """el soplo que sale de la caña: tres rizos de aire. -> (svg, js)"""
    g = f'<g transform="translate({x},{y}) rotate({ang}) scale({dir},1)">' + "".join(f'<path class="{p}-{cls}" d="M0 {dy} C{L * .3:.0f} {dy * 2.4:.0f} {L * .55:.0f} {dy * 1.4:.0f} {L * .8:.0f} {dy * 3:.0f} q{L * .12:.0f} {dy * .9 + (14 if dy >= 0 else -14):.0f} {L * .02:.0f} {dy * 1.2 + (24 if dy >= 0 else -24):.0f}" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round" opacity=".85"/>' for dy, w in ((-13, 6), (0, 9), (13, 6))) + '</g>'
    return g, FT(f".{p}-{cls}", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": .2, "ease": "power1.out", "stagger": .03}, t) + TO(f".{p}-{cls}", {"strokeDashoffset": -1.1, "opacity": 0, "duration": .32, "ease": "power1.in", "stagger": .03}, round(t + .26, 3))

# ---------------------------------------------------------------- Iwia (gigante de corteza y musgo: un ogro del monte, no una persona)
IWK, IWK2, IWL, IWM, IWM2 = "#6b5b48", "#4a3d32", "#8f7a5e", "#4e7a3c", "#86b354"
def SHIGRA(x, y, s=1.0, plumas=0, i=None):
    """bolsa tejida de fibra; plumas = cuántas plumas de color asoman"""
    ks = ("tangara", "guacamayo", "jilguero", "loro", "gallito", "tucan"); g = f'<g transform="translate({x},{y}) scale({s})"' + (f' id="{i}"' if i else "") + '>'
    g += "".join(pluma_c(-62 + 124 * (k + .5) / max(1, plumas), -66 - (k * 37) % 26, .62, -34 + 68 * (k + .5) / max(1, plumas), ks[k % 6]) for k in range(plumas))
    g += '<path d="M-86 -48 C-104 40 -84 122 0 126 C84 122 104 40 86 -48 Q0 -28 -86 -48Z" fill="#b98a4e"/>' + "".join(f'<path d="M{-92 + abs(q - 1) * 3} {-20 + q * 38} Q0 {2 + q * 38} {92 - abs(q - 1) * 3} {-20 + q * 38}" stroke="{c}" stroke-width="13" fill="none"/>' for q, c in enumerate(("#a43a2a", "#f0dcae", "#4a2c1c", "#a43a2a"))) + '<path d="M-86 -48 Q0 -28 86 -48 Q0 -66 -86 -48Z" fill="#3a2214"/><path d="M-86 -48 Q0 -28 86 -48" stroke="#e8c88a" stroke-width="7" fill="none"/>'
    return g + '</g>'
def _cabiw(i, ojo="hambre", boca="cerrada"):
    """cabeza de Iwia centrada en (0,0): ≈ 330 de ancho. ids {i}-jw (mandíbula, baja con y), {i}-oj (ojos)"""
    g = '<path d="M-150 -30 C-190 60 -190 190 -160 290 Q-130 250 -122 300 Q-96 240 -80 280 L-70 60Z M150 -30 C190 60 190 190 160 290 Q130 250 122 300 Q96 240 80 280 L70 60Z" fill="#2c3a24"/><path d="M-160 40 Q-176 150 -150 250 M160 40 Q176 150 150 250 M-124 70 Q-134 160 -114 240 M124 70 Q134 160 114 240" stroke="#5e8044" stroke-width="7" fill="none" stroke-linecap="round" opacity=".7"/>'
    g += f'<g id="{i}-jw"><path d="M-128 34 C-136 110 -78 158 0 158 C78 158 136 110 128 34Z" fill="{IWK2}"/><path d="M-112 60 C-108 116 -62 140 0 140 C62 140 108 116 112 60Z" fill="{IWK}"/>' + ("".join(f'<path d="M{q - 15} 66 L{q - 11} 34 Q{q} 24 {q + 11} 34 L{q + 15} 66Z" fill="#e8dcb8"/>' for q in (-70, -34, 34, 70)) if boca != "cerrada" else "") + '</g>'
    if boca != "cerrada": g += '<path d="M-112 26 Q0 0 112 26 L104 84 Q0 112 -104 84Z" fill="#1c0c0a"/><path d="M-60 78 Q0 54 60 78 Q30 98 0 98 Q-30 98 -60 78Z" fill="#8a3a34"/>'
    g += f'<path d="M-140 10 C-156 -90 -96 -140 0 -140 C96 -140 156 -90 140 10 C132 44 70 34 0 34 C-70 34 -132 44 -140 10Z" fill="{IWK}"/><path d="M-120 -40 C-104 -108 -50 -124 0 -124" stroke="{IWL}" stroke-width="14" fill="none" stroke-linecap="round" opacity=".6"/>'
    if boca != "cerrada": g += "".join(f'<path d="M{q - 17} 26 L{q - 12} 58 Q{q} 70 {q + 12} 58 L{q + 17} 26Z" fill="#f4e8c4"/>' for q in (-84, -50, -17, 17, 50, 84))
    else: g += '<path d="M-98 48 Q0 74 98 48" stroke="#2a1c14" stroke-width="11" fill="none" stroke-linecap="round"/>' + "".join(f'<path d="M{q - 13} 52 L{q - 8} 30 Q{q} 22 {q + 8} 30 L{q + 13} 54Z" fill="#f4e8c4"/>' for q in (-64, 64))
    g += f'<path d="M-46 14 C-50 -22 -20 -44 0 -44 C20 -44 50 -22 46 14 Q0 34 -46 14Z" fill="{IWL}"/><ellipse cx="-20" cy="10" rx="10" ry="7" fill="#2a1c14"/><ellipse cx="20" cy="10" rx="10" ry="7" fill="#2a1c14"/>'
    ey = {"hambre": (17, 0), "furia": (15, 0), "dormido": (0, 0)}[ojo]; g += f'<g id="{i}-oj">' + ("".join(f'<circle cx="{q * 72}" cy="-38" r="27" fill="#241a14"/><circle cx="{q * 72}" cy="-36" r="{ey[0] + 3}" fill="#ffb52e"/><circle cx="{q * 70}" cy="-34" r="8" fill="#1a0c06"/><circle cx="{q * 70 + 5}" cy="-40" r="4" fill="#fff4c8"/>' for q in (-1, 1))) + '</g>'
    g += f'<path d="M-122 {-58 if ojo == "furia" else -72} Q-76 {-86 if ojo != "furia" else -70} -30 {-60 if ojo != "furia" else -40} M122 {-58 if ojo == "furia" else -72} Q76 {-86 if ojo != "furia" else -70} 30 {-60 if ojo != "furia" else -40}" stroke="#2c3a24" stroke-width="22" fill="none" stroke-linecap="round"/>'
    g += "".join(f'<circle cx="{x}" cy="{y}" r="{r_}" fill="{c}"/>' for x, y, r_, c in ((-96, -116, 34, IWM), (-54, -138, 38, IWM), (0, -146, 40, IWM), (54, -138, 38, IWM), (96, -116, 34, IWM), (-74, -138, 24, IWM2), (-22, -156, 26, IWM2), (34, -156, 24, IWM2), (82, -134, 20, IWM2))) + '<path d="M56 -168 q-4 -30 2 -44" stroke="#f0e0c0" stroke-width="10" fill="none" stroke-linecap="round"/><path d="M32 -206 Q58 -240 86 -206 Q58 -196 32 -206Z" fill="#d8503a"/><circle cx="50" cy="-214" r="4" fill="#fff4dc"/><circle cx="66" cy="-212" r="3.4" fill="#fff4dc"/>'
    return g
def IWIA(i, p, x=0, y=0, s=1.0, flip=1, face="front", ojo="hambre", boca="cerrada", plumas=5, tint=None, bolsa=True, brazos=(8, -8), sombra=True):
    """Iwia de pie: ≈ 960 px de alto y 700 de ancho a s=1. ids {i}-pos > {i} > {i}-bl (panza, respira), {i}-aL/-aR (hombros en ±236, −640), {i}-head, {i}-jw, {i}-oj, {i}-sh (bolsa). brazos = ángulos iniciales"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip:.3f},{s:.3f})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    if sombra: g += '<ellipse cy="4" rx="310" ry="34" fill="#000" opacity=".32"/>'
    for q in (-1, 1): g += f'<g transform="translate({q * 118},0) scale({q},1)"><path d="M-78 -250 C-84 -150 -76 -80 -70 -40 L-86 -10 Q-88 6 -60 6 L96 6 Q112 2 100 -24 L72 -50 C80 -110 84 -180 80 -250Z" fill="{IWK2 if q > 0 else IWK}"/><path d="M-56 4 q0 -26 20 -26 q16 0 18 22 q4 -24 22 -24 q18 0 20 22 q4 -20 20 -20 q18 2 18 26" stroke="#2a2018" stroke-width="6" fill="none" opacity=".5"/><path d="M-60 -200 Q-66 -120 -56 -60" stroke="{IWL}" stroke-width="12" fill="none" opacity=".4" stroke-linecap="round"/></g>'
    g += '<path d="M-226 -330 C-240 -250 -226 -190 -214 -150 q22 26 44 0 q22 26 44 0 q22 26 42 0 q22 26 44 0 q22 26 42 0 q22 26 44 0 q22 26 44 0 q22 26 42 0 q22 26 44 0 q22 26 44 0 C226 -190 240 -250 226 -330Z" fill="#7a4a2c"/><path d="M-196 -320 L-190 -160 M-130 -300 L-126 -150 M-64 -290 L-62 -146 M0 -288 L0 -146 M64 -290 L62 -146 M130 -300 L126 -150 M196 -320 L190 -160" stroke="#4a2a18" stroke-width="12" opacity=".7"/>'
    arm = lambda q: f'<path d="M-58 -10 C-66 90 -60 190 -66 290 Q-70 380 0 392 Q70 380 60 290 C62 190 74 90 62 -10 Q0 -60 -58 -10Z" fill="{IWK if q < 0 else IWK2}"/><path d="M-40 20 Q-46 140 -44 270" stroke="{IWL}" stroke-width="14" fill="none" opacity=".45" stroke-linecap="round"/><path d="M-52 330 Q-66 400 -44 424 M-18 372 L-16 436 M18 372 L20 436 M50 340 Q62 400 46 424" stroke="{IWK if q < 0 else IWK2}" stroke-width="36" stroke-linecap="round" fill="none"/><path d="M-32 380 l2 40 M2 384 l1 44 M34 380 l0 40" stroke="#2a2018" stroke-width="5" opacity=".5"/>'
    if face == "back": g += f'<g id="{i}-head"><g transform="translate(0,-790)"><path d="M-140 10 C-156 -90 -96 -140 0 -140 C96 -140 156 -90 140 10 C150 120 160 220 140 290 Q100 250 80 290 Q40 250 0 294 Q-40 250 -80 290 Q-100 250 -140 290 C-160 220 -150 120 -140 10Z" fill="#2c3a24"/></g></g>'
    g += f'<g id="{i}-bl"><path d="M-190 -690 C-290 -640 -300 -500 -286 -420 C-276 -320 -160 -262 0 -262 C160 -262 276 -320 286 -420 C300 -500 290 -640 190 -690 Q0 -740 -190 -690Z" fill="{IWK}"/>' + (f'<path d="M-150 -590 C-230 -540 -240 -360 -120 -306 Q0 -274 120 -306 C240 -360 230 -540 150 -590 Q0 -640 -150 -590Z" fill="{IWL}" opacity=".75"/><circle cy="-390" r="13" fill="{IWK2}"/><path d="M-90 -560 Q-140 -500 -146 -430" stroke="#c4aa84" stroke-width="13" fill="none" opacity=".5" stroke-linecap="round"/><path d="M-110 -660 Q0 -600 110 -660" stroke="{IWK2}" stroke-width="10" fill="none" opacity=".6" stroke-linecap="round"/>' if face != "back" else f'<path d="M0 -690 L0 -330" stroke="{IWK2}" stroke-width="12" opacity=".6"/>') + '</g>'
    if bolsa and face != "back": g += f'<path d="M150 -690 C60 -560 -80 -420 -206 -330" stroke="#a43a2a" stroke-width="22" fill="none"/><path d="M150 -690 C60 -560 -80 -420 -206 -330" stroke="#f0dcae" stroke-width="6" fill="none" stroke-dasharray="16 14"/>'
    for q, nm, a in ((-1, "aL", brazos[0]), (1, "aR", brazos[1])): g += f'<g transform="translate({q * 240},-634) rotate({a})"><g id="{i}-{nm}">{arm(q)}</g></g>'
    g += "".join(f'<circle cx="{q * x}" cy="{y}" r="{r_}" fill="{c}"/>' for q in (-1, 1) for x, y, r_, c in ((196, -690, 46, IWM), (246, -676, 48, IWM), (288, -636, 36, IWM), (222, -712, 30, IWM2), (268, -694, 24, IWM2)))
    if bolsa and face != "back": g += f'<g id="{i}-sh">{SHIGRA(-226, -270, 1.15, plumas)}</g>'
    if face != "back": g += f'<g transform="translate(0,-776)"><g id="{i}-head">{_cabiw(i, ojo, boca)}</g></g>'
    return g + '</g></g>'
def IWJS(i, d, per=1.15, head=2.5):
    """Iwia respira y balancea la cabeza"""
    n = max(1, int(d / per)); return FT(f"#{i}-bl", {"scale": 1, "svgOrigin": "0 -300"}, {"scale": 1.03, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": n}, 0) + (FT(f"#{i}-head", {"rotation": -head, "svgOrigin": "0 100"}, {"rotation": head, "duration": per * 1.2, "ease": "sine.inOut", "yoyo": True, "repeat": n}, 0) if head else "")
def JEA(p, x, y, s=1.0, pal="sv_alba", luz=True, humo=True, cls="je"):
    """casa shuar: planta ovalada, paredes de chonta y techo alto de palma. ≈ 520 px de ancho a s=1. humo: .{p}-hu"""
    a, b, c = ("#c79a58", "#94683a", "#e8c684") if pal != "sv_noche" else ("#4a5a70", "#2c3c52", "#7a8ca4")
    g = f'<g transform="translate({x},{y}) scale({s})"><g class="{p}-{cls}"><ellipse cy="4" rx="280" ry="26" fill="#000" opacity=".25"/><path d="M-196 -120 Q0 -96 196 -120 L190 0 Q0 26 -190 0Z" fill="{mez(b, "#2a1a10", .45)}"/>' + "".join(f'<path d="M{q} {-112 + abs(q) * -.02:.0f} L{q * .98:.0f} {16 - abs(q) * .08:.0f}" stroke="{b}" stroke-width="12"/>' for q in range(-182, 190, 21))
    g += '<path d="M-40 -106 L40 -106 L38 18 L-38 18Z" fill="#1a0e08"/>' + ('<path d="M-32 -96 L32 -96 L30 16 L-30 16Z" fill="#ffb04a" opacity=".8"/>' if luz else "")
    g += f'<path d="M-268 -96 C-210 -190 -150 -300 -92 -330 Q0 -350 92 -330 C150 -300 210 -190 268 -96 q-26 22 -52 0 q-26 24 -54 2 q-26 24 -54 2 q-26 24 -54 0 q-26 24 -54 0 q-26 24 -54 0 q-26 24 -54 -2 q-26 22 -54 -2 q-26 22 -54 0Z" fill="{a}"/><path d="M92 -330 C150 -300 210 -190 268 -96 q-26 22 -52 0 q-26 24 -54 2 q-22 20 -44 8 C110 -180 80 -270 40 -338Z" fill="{b}" opacity=".6"/>' + '<path d="' + " ".join(f"M{q * .36:.0f} -330 Q{q * .8:.0f} -210 {q} -100" for q in range(-236, 240, 34)) + f'" stroke="{b}" stroke-width="5" fill="none" opacity=".6"/><path d="M-206 -178 Q0 -132 206 -178 M-150 -258 Q0 -222 150 -258" stroke="{c}" stroke-width="5" fill="none" opacity=".55"/><path d="M-100 -330 Q0 -360 100 -330 Q0 -318 -100 -330Z" fill="{c}"/>'
    if humo: g += "".join(f'<circle class="{p}-hu" cx="{(q % 3 - 1) * 16}" cy="{-350 - q * 34}" r="{20 + q * 7}" fill="#ffffff" opacity="{.34 - q * .05:.2f}"/>' for q in range(5))
    return g + '</g></g>'
def LAGR(p, x, y, s=1.0, cls="lg"): return f'<g transform="translate({x},{y}) scale({s})"><g class="{p}-{cls}"><path d="M0 -16 C8 -2 11 4 11 10 A11 11 0 0 1 -11 10 C-11 4 -8 -2 0 -16Z" fill="#a8e4ff"/><path d="M-5 8 A6 6 0 0 0 0 15" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/></g></g>'

# ---------------------------------------------------------------- minihistoria: el viejo, su casa, la calle y el árbol
def RESORT(x, y, s=1.0, rot=0, i=None, tira=0, vieja=False):
    """resortera: horqueta con ligas y badana. (x,y) = empuñadura; tira = cuánto se estira hacia abajo. ≈ 260 px de alto a s=1"""
    m, l = ("#8a5a34", "#c08a54") if not vieja else ("#7a6450", "#a8927a"); ty = -150 + tira
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"' + (f' id="{i}"' if i else "") + f'><path d="M0 60 L0 -70 M0 -66 C-8 -110 -64 -120 -72 -190 M0 -66 C8 -110 64 -120 72 -190" stroke="{m}" stroke-width="26" fill="none" stroke-linecap="round"/><path d="M-7 50 L-7 -66 M-12 -84 C-26 -114 -72 -128 -79 -186" stroke="{l}" stroke-width="6" fill="none" stroke-linecap="round" opacity=".8"/>'
    return g + f'<path d="M-72 -184 L-16 {ty} M72 -184 L16 {ty}" stroke="#7a2e2a" stroke-width="9" stroke-linecap="round"/><path d="M-22 {ty - 10} Q0 {ty + 10} 22 {ty - 10} L18 {ty + 14} Q0 {ty + 24} -18 {ty + 14}Z" fill="#4a3020"/><path d="M-84 -178 l24 -6 M60 -184 l24 6" stroke="#e8c88a" stroke-width="8" stroke-linecap="round"/></g>'
def VIEJO(i, p, x=0, y=0, s=1.0, flip=1, face="side", ojo="calm", boca=None, look=0, ly=0, tint=None, brazos=True):
    """el viejo de la ventana, de medio cuerpo (≈ 330 px de alto a s=1; (x,y) = borde de abajo). ids {i}, {i}-head, {i}-eyes, {i}-mouth"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s * flip:.3f},{s:.3f})"' + (f' filter="url(#{p}-t-{tint})"' if tint else "") + f'><g id="{i}">'
    if face == "side": g += '<path d="M-78 0 C-84 -90 -72 -170 -30 -196 Q0 -208 34 -194 C62 -170 70 -90 72 0Z" fill="#5f86a8"/><path d="M-78 0 C-84 -90 -72 -170 -30 -196 C-44 -140 -44 -70 -34 0Z" fill="#3f6280"/><path d="M-4 -198 Q22 -184 36 -194 L30 -168 L8 -172Z" fill="#e8e2d0"/>'
    else: g += '<path d="M-104 0 C-108 -90 -96 -166 -52 -192 Q0 -212 52 -192 C96 -166 108 -90 104 0Z" fill="#5f86a8"/><path d="M52 -192 C96 -166 108 -90 104 0 L56 0 C64 -80 66 -150 40 -196Z" fill="#3f6280"/><path d="M-26 -200 L0 -172 L26 -200 L30 -178 L0 -146 L-30 -178Z" fill="#e8e2d0"/><path d="M0 -150 L0 0" stroke="#3f6280" stroke-width="4"/><circle cy="-116" r="4.5" fill="#e8e2d0"/><circle cy="-70" r="4.5" fill="#e8e2d0"/>'
    g += f'<g transform="translate({6 if face == "side" else 0},-248) scale(1.12)"><g id="{i}-head">{CABN(i, p, face, ojo, boca, look, ly, "viejo")}</g></g>'
    if brazos: g += (_brazo(-6, -160, -30, -40, 66, -22, "#c08a60", "#6f97b8", 30) if face == "side" else _brazo(-76, -150, -128, -50, -44, -14, "#c08a60", "#6f97b8", 30) + _brazo(76, -150, 128, -50, 44, -14, "#c08a60", "#54789a", 30))
    return g + '</g></g>'
def ARBOLV(p, x, y, s=1.0, hojas=1, cols=("#4f7a34", "#86b04a"), tr=("#5a3e2a", "#8a6440"), cls="av"):
    """el árbol frente a la ventana (≈ 900 px de alto a s=1). hojas: 0 = pelado, 1 = con hojas (.{p}-{cls}h). (x,y) = base. Rama libre en (x−150·s, y−560·s)"""
    a, b = tr; g = f'<g transform="translate({x},{y}) scale({s})"><g class="{p}-{cls}"><ellipse cy="6" rx="150" ry="18" fill="#000" opacity=".22"/>'
    g += f'<path d="M-46 0 C-30 -120 -34 -240 -26 -330 L26 -330 C30 -240 34 -120 56 0 Q0 14 -46 0Z" fill="{a}"/><path d="M-30 -20 C-20 -140 -22 -240 -14 -320" stroke="{b}" stroke-width="10" fill="none" stroke-linecap="round" opacity=".7"/>'
    g += f'<path d="M0 -310 C-20 -420 -90 -470 -210 -550 M-6 -330 C-10 -470 -40 -560 -70 -700 M8 -320 C20 -450 100 -500 200 -590 M4 -340 C30 -500 60 -600 70 -740 M-110 -482 C-150 -480 -200 -470 -250 -440 M120 -500 C160 -490 210 -470 250 -430 M-46 -590 C-90 -640 -130 -660 -170 -690 M52 -610 C90 -660 130 -690 160 -720" stroke="{a}" stroke-width="26" fill="none" stroke-linecap="round"/><path d="M-250 -440 l-40 14 M250 -430 l36 18 M-210 -550 l-40 -18 M200 -590 l40 -20 M-70 -700 l-16 -44 M70 -740 l12 -40 M-170 -690 l-34 -20 M160 -720 l30 -24" stroke="{a}" stroke-width="12" stroke-linecap="round"/>'
    if hojas: g += f'<g class="{p}-{cls}h">' + "".join(copaj(cx, cy, w, h_, mez(cols[0], cols[1], q), mez(cols[1], "#ffffff", .15), 70 + k, 8) for k, (cx, cy, w, h_, q) in enumerate(((-230, -470, 260, 170, 0), (240, -460, 260, 170, 0), (0, -560, 380, 240, .12), (-190, -620, 290, 200, .2), (190, -650, 300, 200, .2), (0, -730, 360, 220, .32)))) + '</g>'
    return g + '</g></g>'
def CASITA(p, x, y, s=1.0, wall="#e2b46a", roof="#8a4a34", v=0, luz=False, cls="cs"):
    """casa de madera del pueblo (≈ 300 px de ancho), sobre pilotes bajos y con techo de zinc"""
    d = mez(wall, "#3a2214", .35); g = f'<g transform="translate({x},{y}) scale({s})"><g class="{p}-{cls}"><path d="M-130 -26 l0 28 M-44 -26 l0 28 M44 -26 l0 28 M130 -26 l0 28" stroke="#4a3020" stroke-width="13"/><rect x="-146" y="-220" width="292" height="196" fill="{wall}"/>' + "".join(f'<path d="M-146 {-196 + k * 24} l292 0" stroke="{d}" stroke-width="3" opacity=".5"/>' for k in range(8))
    g += f'<path d="M-176 -212 L-120 -306 L120 -306 L176 -212Z" fill="{roof}"/><path d="' + " ".join(f"M{q * .7:.0f} -304 L{q} -214" for q in range(-150, 160, 30)) + f'" stroke="#000" stroke-width="4" opacity=".18"/><rect x="{-104 if v % 2 else 34}" y="-150" width="66" height="126" fill="#5a3420"/><rect x="{20 if v % 2 else -112}" y="-160" width="96" height="78" fill="{"#ffe08a" if luz else "#4a5a5c"}"/><path d="M{68 if v % 2 else -64} -160 l0 78 M{20 if v % 2 else -112} -121 l96 0" stroke="{d}" stroke-width="7"/><rect x="{14 if v % 2 else -118}" y="-166" width="108" height="90" fill="none" stroke="{d}" stroke-width="9"/>'
    return g + '</g></g>'

# ---------------------------------------------------------------- color que se apaga y canto sincronizado con el audio
def GEMELO(p, svg, **kw):
    """copia sin color con ids propios (…_q) y las mismas clases: se mueve igual que la original y queda debajo"""
    g = GRIS(svg, **kw); return re.sub(rf'url\(#({p}[^)]*)\)', r'url(#\1_q)', re.sub(rf'id="({p}[^"]*)"', r'id="\1_q"', g))
def DOSCAPAS(p, svg, **kw):
    """fondo con y sin color: apágalo (o enciéndelo) animando la opacidad de #{p}-clr"""
    return f'{GEMELO(p, svg, **kw)}<g id="{p}-clr">{svg}</g>'
def COLOR(p, t, a, b, dur=.5, ease="power1.inOut"): return FT(f"#{p}-clr", {"opacity": a}, {"opacity": b, "duration": dur, "ease": ease}, round(t, 3))
_CANTOS = []      # (segundo absoluto, ave, volumen, panorama): build.py se lo pasa a audio.py, así cada pico que se abre suena
def TRINO(p, i, k, t, nt=None, g=1.0, x=540, hold=.6, out=True):
    """canta una vez: pico, cabeza, notas dibujadas (nt = clase de notasv) y sonido"""
    _CANTOS.append((round(ST[p] + t, 3), k, g, round((x - 540) / 700, 2))); return CANTA(i, k, t) + (CANTAV(p, k, t, nt, hold, out=out) if nt else "")
def MUDA(i, t, dur=.16):
    """el ave i se queda sin color: aparece su copia gris ({i}q) encima y ella se apaga"""
    return FT(f"#{i}q", {"opacity": 0}, {"opacity": 1, "duration": dur, "ease": "none"}, round(t, 3))
def AVEQ(i, k, x, y, s=1.0, flip=1, ojo2="cerr"):
    """ave + su copia gris encima (nace invisible)"""
    return AVE(i, k, x, y, s, flip) + f'<g id="{i}q" opacity="0">{AVE(i + "z", k, x, y, s, flip, gris=True, ojo=ojo2)}</g>'
def TIP(x, y, s, alfa, flip=1, L=520):
    """punto donde termina la cerbatana de ETSA(pose="sopla")"""
    a = math.radians(alfa); u, v = 60 + L, -29; return x + flip * s * (4 + u * math.cos(a) + v * math.sin(a)), y + s * (-206 - u * math.sin(a) + v * math.cos(a))
def CAEPL(sel, t, dur, y0, y1, amp=60, rot=50, n=3, fin=True):
    """una pluma que baja meciéndose"""
    js = FT(sel, {"y": y0, "opacity": 0}, {"y": y1, "duration": dur, "ease": "sine.in"}, round(t, 3)) + TO(sel, {"opacity": 1, "duration": .15}, round(t, 3)); q = dur / n
    return js + FT(sel, {"x": -amp, "rotation": -rot}, {"x": amp, "rotation": rot, "duration": q, "ease": "sine.inOut", "yoyo": True, "repeat": n - 1}, round(t, 3))
def MONOC(svg, c1="#fff3b8", c0="#e89a2a"):
    """toda la figura en un solo tono (de c0 en lo oscuro a c1 en lo claro): para recuerdos y siluetas de luz"""
    def g(m): r, gg, b = _hx(m.group(0)); return mez(c0, c1, min(1, .15 + 1.05 * (.3 * r + .59 * gg + .11 * b)))
    return re.sub(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?=[\"; )])", g, svg)
def MONTON(n=30, y=1800, w=1000, h=120, seed=4, gris=False, s=(.9, 1.3), x0=540, cls=None, ks=("tangara", "guacamayo", "jilguero", "loro", "gallito", "tucan")):
    """montón de plumas en el suelo"""
    r = R(seed); L = []
    for k in range(n): f = (k + .5) / n; L.append((r.uniform(-w / 2, w / 2), ks[k % len(ks)], r.uniform(*s), r.randint(-110, 110), r.uniform(0, 1)))
    return "".join(pluma_c(round(x0 + a), round(y - h * (1 - (2 * a / w) ** 2) * u), round(z, 2), q, k, cls, gris=gris) for a, k, z, q, u in sorted(L, key=lambda v: -v[4]))
def MANOP(i, x, y, s=1.0, flip=1, sk=PIEL, sk2=PIEL2, tela=TUN, vieja=False):
    """mano abierta de lado, palma hacia arriba, con el brazo que entra por abajo a la derecha (≈ 420 px de ancho a s=1; (x,y) = centro de la palma). Devuelve (detrás, delante): lo que sostiene va en medio"""
    T_ = lambda q: f'<g transform="translate({x},{y}) scale({s * flip:.3f},{s:.3f})">{q}</g>'; hi = mez(sk, "#ffffff", .16)
    det = f'<path d="M60 20 C0 24 -70 24 -120 -4 C-150 -26 -176 -62 -190 -84 C-200 -104 -170 -114 -158 -94 C-140 -62 -120 -40 -84 -26 C-30 -10 40 -10 90 -14Z" fill="{sk2}"/>'
    f = f'<path d="M196 96 L640 330 L520 560 L150 176Z" fill="{sk}"/><path d="M196 96 L640 330 L616 376 L186 138Z" fill="{hi}" opacity=".6"/><path d="M330 150 L720 350 L560 640 L236 280 Q262 200 330 150Z" fill="{tela}"/><path d="M330 150 Q262 200 236 280" stroke="{TUN2 if tela == TUN else mez(tela, "#000000", .3)}" stroke-width="16" fill="none"/>'
    f += f'<path d="M214 100 C150 40 90 14 20 16 C-50 18 -110 6 -152 -26 C-178 -48 -204 -84 -220 -76 C-242 -64 -222 -14 -190 24 C-150 74 -70 116 20 130 C80 140 120 156 156 184Z" fill="{sk}"/><path d="M-196 -62 C-170 -20 -120 26 -40 38 C30 48 100 40 160 76 C100 14 60 16 20 16 C-50 18 -110 6 -152 -26 C-172 -44 -190 -66 -204 -74Z" fill="{hi}"/>'
    f += f'<path d="M-196 6 C-176 -2 -166 -12 -160 -28 M-158 46 C-140 36 -128 22 -122 2 M-112 78 C-96 66 -86 50 -82 30" stroke="{sk2}" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M176 112 C120 92 84 50 66 -4 C56 -40 92 -56 108 -24 C124 12 160 34 200 60Z" fill="{sk}"/><path d="M70 -12 C66 -34 92 -46 104 -20 C96 -16 82 -10 72 -2Z" fill="{hi}"/><path d="M166 104 C124 84 98 50 84 10" stroke="{sk2}" stroke-width="5" fill="none" opacity=".7"/>'
    if vieja: f += f'<path d="M40 96 q40 -4 70 16 M20 74 q40 -2 64 10 M-60 70 q30 12 60 10 M230 160 q20 -20 44 -16 M210 190 q26 -24 56 -14" stroke="{sk2}" stroke-width="5" fill="none" stroke-linecap="round" opacity=".8"/>'
    return T_(det), f'<g transform="translate({x},{y}) scale({s * flip:.3f},{s:.3f})"><g id="{i}">{f}</g></g>'
CAMV, PIELV, PIELV2 = "#5f86ab", "#bd8860", "#99683f"
_SILBOS = []      # (segundo absoluto, ave a la que imita, volumen): lo que silba el viejo
def SILBA(p, k, t, nt, g=1.0, hold=.6, out=True): _SILBOS.append((round(ST[p] + t, 3), k, g)); return CANTAV(p, k, t, nt, hold, out=out)
def LUZAVE(i, p, k, x, y, s=1.0, flip=1, cls="lu"):
    """el recuerdo de un ave: silueta de luz (clase .{p}-{cls})"""
    return f'<g class="{p}-{cls}" opacity="0">{glowc(p, x, round(y - 110 * s), round(210 * s), CV[k], .5, "u" + i[-2:], "lug")}{MONOC(AVE(i, k, x, y, s, flip), "#fffbe6", mez(CV[k], "#ffd98a", .35))}</g>'
def PUEBLO(p, pal="sv_mini", arbol=(850, 1690, .95), hojas=1, casas=((190, 1690, 1.35, 0), (560, 1660, 1.0, 1)), sol=(250, 600, 74)):
    """la calle del pueblo junto a la selva: copas al fondo, casas de madera, el árbol y la calle de tierra"""
    w = (("#e2b46a", "#8a4a34"), ("#8fb8a0", "#6a4a3a"), ("#d98a6a", "#7a5a48"), ("#e8d4a0", "#8a4a34"))
    g = defs(p, pal) + sky(p) + DOSEL(p, pal, 1060, 4, sol, layers=(0, 1, 2), step=150); cs = mez(SV[pal]["cp"][3][0], "#8a5a34", .55)
    g += f'<path d="M-60 1610 Q540 1570 1140 1610 L1140 1980 L-60 1980Z" fill="{mez(cs, "#3a2a14", .25)}"/><path d="M-60 1730 Q540 1690 1140 1730 L1140 1980 L-60 1980Z" fill="{mez(cs, "#ffe0a0", .22)}"/><path d="M60 1800 h120 M330 1850 h160 M640 1790 h110 M820 1870 h150" stroke="{mez(cs, "#3a2a14", .2)}" stroke-width="9" stroke-linecap="round" opacity=".5"/>'
    return g + "".join(CASITA(p, x, y, z, *w[q], v=k % 2, luz=False, cls=f"cs{k}") for k, (x, y, z, q) in enumerate(casas)) + (ARBOLV(p, *arbol, hojas=hojas) if arbol else "")
def FUERA(p, pal="sv_mini", viejo="", detras=""):
    """la casa del viejo por fuera: pared de tablas, alero y ventana abierta con él adentro (hueco x 290–790, y 1040–1640)"""
    g = defs(p, pal) + sky(p) + DOSEL(p, pal, 620, 8, (860, 480, 66), layers=(0, 1, 2), step=140) + detras + '<rect x="-60" y="850" width="1200" height="1130" fill="#c98f4e"/>' + "".join(f'<path d="M-60 {y} H1140" stroke="#9a6232" stroke-width="7" opacity=".7"/><path d="M-60 {y + 7} H1140" stroke="#e2b070" stroke-width="4" opacity=".6"/>' for y in range(930, 1980, 86))
    g += '<path d="M-80 700 L1160 700 L1160 868 L-80 868Z" fill="#7a3f2e"/>' + "".join(f'<path d="M{x} 700 V868" stroke="#5a2c20" stroke-width="9"/><path d="M{x + 14} 700 V868" stroke="#a05a40" stroke-width="6"/>' for x in range(-60, 1160, 62)) + '<path d="M-80 868 H1160" stroke="#4a241a" stroke-width="18"/><rect x="-60" y="876" width="1200" height="70" fill="#5a3018" opacity=".35"/>'
    g += f'<clipPath id="{p}-vc"><rect x="290" y="1040" width="500" height="600"/></clipPath><rect x="290" y="1040" width="500" height="600" fill="#3a2016"/><radialGradient id="{p}-vg"><stop offset="0" stop-color="#ffb45a" stop-opacity=".5"/><stop offset="1" stop-color="#ffb45a" stop-opacity="0"/></radialGradient><rect x="290" y="1040" width="500" height="600" fill="url(#{p}-vg)"/><g clip-path="url(#{p}-vc)">{viejo}</g>'
    hj = lambda x, q: f'<g transform="translate({x},1030) scale({q},1)"><path d="M0 0 L196 -34 L196 654 L0 620Z" fill="#4f8a86"/><path d="M0 0 L196 -34 M0 620 L196 654 M196 -34 V654" stroke="#2f5a58" stroke-width="12"/>' + "".join(f'<path d="M24 {40 + k * 66} L172 {22 + k * 71}" stroke="#7ab4ac" stroke-width="9" opacity=".8"/><path d="M24 {52 + k * 66} L172 {34 + k * 71}" stroke="#2f5a58" stroke-width="8" opacity=".7"/>' for k in range(9)) + '</g>'
    g += hj(270, -1) + hj(810, 1) + '<path d="M276 1026 H804 V1654 H276Z" fill="none" stroke="#6a3c20" stroke-width="30"/><rect x="236" y="1640" width="608" height="44" rx="8" fill="#8a5430"/><rect x="236" y="1640" width="608" height="14" rx="7" fill="#c08850"/>'
    return g + "".join(f'<g transform="translate({x},1640)"><path d="M-34 -46 H34 L26 0 H-26Z" fill="#b8553a"/>' + "".join(f'<path d="M0 -46 q{q * 14} -30 {q * 26} -{52 + abs(q) * -6}" stroke="#4a8a4a" stroke-width="7" fill="none"/><circle cx="{q * 26}" cy="-{98 + abs(q) * -6}" r="12" fill="{c}"/>' for q in (-1, 0, 1)) + '</g>' for x, c in ((372, "#ffd04a"), (716, "#f06a8a")))
def DENTRO(p, pal="sv_mini", fuera="", arbol=(700, 1640, 1.15), hojas=1, sol=(860, 640, 60)):
    """la ventana vista desde adentro del cuarto (hueco x 380–1000, y 470–1560) con el árbol al otro lado; el viejo se pone delante, a la izquierda"""
    g = defs(p, pal) + f'<clipPath id="{p}-dc"><rect x="380" y="470" width="620" height="1090"/></clipPath><g clip-path="url(#{p}-dc)">' + sky(p) + DOSEL(p, pal, 1080, 4, sol, layers=(0, 1, 2), step=150) + (ARBOLV(p, *arbol, hojas=hojas) if arbol else "") + fuera + '</g>'
    g += f'<path fill-rule="evenodd" d="M-60 -60 H1140 V1980 H-60Z M380 470 V1560 H1000 V470Z" fill="#5a3020"/>' + "".join(f'<path d="M{x} -60 V{470 if 380 < x < 1000 else 1980}" stroke="#40200f" stroke-width="7" opacity=".7"/><path d="M{x + 8} -60 V{470 if 380 < x < 1000 else 1980}" stroke="#7a4a30" stroke-width="4" opacity=".6"/>' for x in range(-10, 1140, 92)) + f'<rect x="350" y="1600" width="680" height="380" fill="#5a3020"/>'
    return g + '<path d="M366 456 H1014 V1574 H366Z" fill="none" stroke="#8a5430" stroke-width="34"/><path d="M382 472 H998 V1558 H382Z" fill="none" stroke="#c08850" stroke-width="6"/><rect x="326" y="1558" width="728" height="50" rx="8" fill="#9a6236"/><rect x="326" y="1558" width="728" height="14" rx="7" fill="#d09a5c"/>' + f'<linearGradient id="{p}-lp" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd98a" stop-opacity=".34"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></linearGradient><path class="{p}-lp" d="M380 1608 L1014 1608 L800 1980 L-60 1980 L-60 1880Z" fill="url(#{p}-lp)"/>'
def VIENTO(sel, d, a=.5, per=1.1): return FT(sel, {"rotation": -a, "transformOrigin": "50% 100%"}, {"rotation": a, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / per))}, 0)      # copa que se mece
# =========================================================== ESCENAS 1–17 · el gancho, los shuar, Iwia, los dos soplos y la selva muda
FILA = (("tucan", 170, 1486, 1.3, 1), ("tangara", 420, 1476, 1.4, 1), ("loro", 668, 1468, 1.3, -1), ("gallito", 912, 1458, 1.3, -1))      # las aves de la rama (s01, s32, s49)
def FONDO_RAMA(p, pal="sv_alba", sol=(700, 700, 84)): return defs(p, pal) + sky(p) + DOSEL(p, pal, 1060, 3, sol)
# ---------------------------------------------------------------- 1 · una mañana, la selva amaneció en silencio (el coro se apaga ave por ave)
def s01():
    p = "s01"; d = DUR[p]; ts = T(p, 0, 6)
    alto = (("guacamayo", 905, 500, 1.2, -1), ("jilguero", 620, 540, 1.35, 1)); todas = FILA + alto
    s = DOSCAPAS(p, FONDO_RAMA(p) + RAMAG(1130, 462, 440, 566, 44, seed=4, brom=False) + RAMAG(-50, 1506, 1130, 1446, 62) + MARCOH(p, "sv_alba", 3, top=False)) + scrim(p, 780, 1080, .3, "#06302a")
    s += "".join(AVEQ(f"{p}a{k}", b, x, y, z, f) + notasv(p, b, x + f * 70 * z, y - 215 * z * AV[b]["s"], 1.15, f"n{k}", dir=f) for k, (b, x, y, z, f) in enumerate(todas))
    js = CAM(p, 1.06, 1.0, 0, 0, 0, 0, "sine.out") + DOSJS(p, d) + MARJS(p, d) + "".join(AVEJS(f"{p}a{k}", ts, .1 * k) for k in range(6))
    cor = ((0, .1), (4, .34), (2, .62), (5, .86), (1, 1.08), (3, 1.32), (0, 1.52), (4, 1.72), (2, 1.96), (5, 2.12)); ya = set()
    for k, t in cor: b, x = todas[k][:2]; js += TRINO(p, f"{p}a{k}", b, t, None if k in ya else f"n{k}", .8, x, .5); ya.add(k)
    js += "".join(MUDA(f"{p}a{k}", ts + .02 + q * .1, .12) for q, k in enumerate((1, 5, 0, 3, 4, 2))) + COLOR(p, ts + .05, 1, 0, .75)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 2 · ni un solo pájaro (la rama vacía; solo caen las plumas)
def s02():
    p = "s02"; d = DUR[p]
    s = GRIS(FONDO_RAMA(p, sol=None) + RAMAG(-50, 1506, 1130, 1446, 62) + MARCOH(p, "sv_alba", 3, top=False)) + scrim(p, 230, 700, .42, "#14181c") + scrim(p + "b", 800, 1080, .3, "#14181c")
    pl = (("tucan", 190, -30), ("tangara", 400, 16), ("jilguero", 560, -8), ("loro", 700, 30), ("gallito", 850, -20), ("guacamayo", 980, 12)); s += "".join(pluma_c(x, 0, 1.15, r_, k, f"{p}-p{q}", glow=True) for q, (k, x, r_) in enumerate(pl))
    html, css = TITLE2(p, "NI UN SOLO", "PÁJARO", 300, 158, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + DOSJS(p, d, 8) + MARJS(p, d) + "".join(CAEPL(f".{p}-p{q}", .02 + .05 * ((q * 5) % 6), d, 1090 + 60 * (q % 3), 1660 + 50 * ((q * 2) % 3), 34, 24, 2) for q in range(6)) + TIN(f"#{p}-t", .1, d - .47)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · y el culpable… (una sombra enorme con una caña larga)
def s03():
    p = "s03"; d = DUR[p]
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 11, luz=.3)) + DARK(.3, "#0a0e14") + glowc(p, 760, 1300, 700, "#ffdf9a", .4, 7, "bg") + f'<g class="{p}-so" opacity=".93">' + ETSA(f"{p}a", p, 330, 2000, 3.9, face="side", pose="sopla", alfa=24, L=250, sombra=False, tint="sil") + '</g>' + scrim(p, 790, 1080, .3)
    js = CAM(p, 1.0, 1.1, 0, -30, 0, 0) + SOTJS(p, d) + FT(f".{p}-so", {"x": -520}, {"x": 0, "duration": .75, "ease": "power2.out"}, 0) + FT(f"#{p}a-ar", {"rotation": 14, "svgOrigin": "4 -206"}, {"rotation": 0, "duration": 1.0, "ease": "power2.out"}, .1) + PULSE(f".{p}-bg", d, .6, .7)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 4 · …era un niño
def s04():
    p = "s04"; d = DUR[p]
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 11)) + glowc(p, 540, 1300, 620, "#ffd77a", .55, 7, "bg") + ETSA(f"{p}a", p, 540, 1840, 2.35, ojo="sad", pose="vara", L=560) + scrim(p, 780, 1060, .42)
    js = CAM(p, 1.12, 1.0, 0, 0, 0, 0, "power2.out") + SOTJS(p, d) + QUIETO(f"{p}a", d, (.75,)) + PULSE(f".{p}-bg", d, .6, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 5 · lo cuentan los shuar, en la Amazonía de Ecuador
def s05():
    p = "s05"; d = DUR[p]; c = SV["sv_alba"]
    s = defs(p, "sv_alba") + sky(p) + DOSEL(p, "sv_alba", 760, 9, (250, 660, 66), layers=(0, 1), step=130)
    s += f'<rect x="-60" y="1010" width="1200" height="960" fill="{c["cp"][2][0]}"/><linearGradient id="{p}-ri" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0c0"/><stop offset=".35" stop-color="#8fd6d8"/><stop offset="1" stop-color="#2f8fa8"/></linearGradient><path d="M560 968 C700 1010 760 1050 560 1110 C340 1176 130 1190 150 1290 C176 1400 460 1420 400 1560 C350 1690 120 1760 60 1960 L600 1960 C560 1800 700 1640 640 1510 C580 1390 330 1370 340 1290 C350 1220 640 1190 760 1120 C850 1060 800 1000 660 966Z" fill="url(#{p}-ri)"/>'
    s += f'<g class="{p}-rf">' + "".join(f'<path d="M{x} {y} q{w / 2:.0f} -8 {w} 0" stroke="#fff" stroke-width="5" fill="none" opacity=".55" stroke-linecap="round"/>' for x, y, w in ((590, 1052, 70), (420, 1172, 90), (190, 1290, 80), (330, 1420, 110), (450, 1540, 120), (330, 1690, 140), (230, 1820, 160), (420, 1880, 120))) + '</g>'
    r = R(5); s += "".join(copaj(x, y, w, w * .5, mez(c["cp"][2][0], c["cp"][3][0], q), c["cp"][2][1], 60 + k) for k, (x, y, w, q) in enumerate(((60, 1140, 230, .2), (230, 1110, 190, .1), (930, 1150, 260, .2), (1060, 1240, 260, .4), (30, 1420, 260, .5), (40, 1600, 230, .6), (560, 1290, 200, .3), (760, 1270, 230, .35), (980, 1390, 260, .5))))
    s += f'<ellipse cx="850" cy="1650" rx="300" ry="92" fill="#c9b26a" opacity=".75"/>' + JEA(p, 850, 1650, .98) + copaj(1080, 1880, 360, 200, c["cp"][3][0], c["cp"][3][1], 81) + copaj(700, 1960, 330, 170, c["cp"][3][0], c["cp"][3][1], 82) + MARCOH(p, "sv_alba", 5, top=False, right=False, s=.8) + scrim(p, 230, 640, .34, "#0a3a44") + scrim(p + "b", 790, 1080, .42, "#0a3a34")
    s += "".join(MV(f"{p}v{k}", AVEV(f"{p}v{k}a", b)) for k, b in enumerate(("guacamayo", "guacamayo", "loro")))
    html, css = TITLE2(p, "LOS SHUAR", "AMAZONÍA, ECUADOR", 296, 150, "#fff8e0", "#ffd45e"); css += f' #{p}-t .b {{ font-size:84px; }}'
    js = CAM(p, 1.0, 1.08, 0, 10, 0, 0) + DOSJS(p, d, 8, (0, 1)) + FT(f".{p}-rf", {"x": -12}, {"x": 14, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-hu", {"y": 14, "x": -4}, {"y": -22, "x": 12, "duration": d, "ease": "sine.out"}, 0) + MARJS(p, d, right=False) + TIN(f"#{p}-t", T(p, 1, 2, -.1), d - .47)
    js += "".join(MOVE(f"{p}v{k}", x0, x0 + 900, 0, d, y0, y0 - 130, z, z) + VUELA(f"{p}v{k}a", d, .19 + k * .02, k * .03) for k, (x0, y0, z) in enumerate(((-150, 1330, .62), (-330, 1390, .56), (-60, 1470, .46))))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 6 · y ese niño era Etsa, el Sol
def SOLR(p, x, y, r, n=18, col=("#ffb92e", "#ff8f1f", "#ffe07a")):
    """sol grande con rayos que giran (.{p}-ry); color hondo para que se lean los subtítulos encima"""
    return glowc(p, x, y, r * 3.0, "#ffc04a", .8, 60, "sg") + f'<g transform="translate({x},{y})"><g class="{p}-ry">' + "".join(f'<path d="M{-r * .085:.0f} {-r * 1.1:.0f} L0 {-r * (1.62 if k % 2 else 1.4):.0f} L{r * .085:.0f} {-r * 1.1:.0f}Z" fill="{col[2 if k % 2 else 0]}" transform="rotate({k * 360 / n:.0f})"/>' for k in range(n)) + f'</g><circle r="{r}" fill="{col[0]}"/><circle r="{r * .84:.0f}" fill="{col[1]}" opacity=".55"/></g>'
def s06():
    p = "s06"; d = DUR[p]
    s = defs(p, "sv_ocaso") + sky(p) + SOLR(p, 540, 1130, 330) + DOSEL(p, "sv_alba", 1430, 21, layers=(2, 3), step=100, emerg=False, amp=.8) + ETSA(f"{p}a", p, 540, 1880, 2.5, ojo="calm") + MARCOH(p, "sv_alba", 6, top=False, s=.8) + scrim(p, 790, 1070, .5, "#5a1c10")
    html, css, jn = TITLE_ONE(p, "ETSA, EL SOL", 300, 160, "#fff3c0", T(p, 1, 13, -.14), d - .47)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + FT(f".{p}-ry", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 24, "duration": d, "ease": "none"}, 0) + PULSE(f".{p}-sg", d, .75, .8) + VIVO(f"{p}a", d, 1.4, 1.4, (1.0,)) + PAR(p, "c2", -8, 8, d) + MARJS(p, d) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 7 · vivía con Iwia (de los pies del niño a la cara del gigante)
def s07():
    p = "s07"; d = DUR[p]
    s = defs(p, "sv_ocaso") + SOTO(p, "sv_ocaso", 1300, 7, near=False, luz=.35) + f'<g id="{p}-pan">' + IWIA(f"{p}i", p, 620, 1790, 2.0, -1, plumas=4) + ETSA(f"{p}a", p, 178, 1810, 1.25, face="side", look=2, ly=-3) + '</g>' + scrim(p, 780, 1080, .3)
    js = CAM(p, 1.0, 1.04, 0, 0, 0, 0) + SOTJS(p, d, near=False) + FT(f"#{p}-pan", {"y": -60}, {"y": 470, "duration": 1.15, "ease": "power2.inOut"}, .12) + IWJS(f"{p}i", d, .8) + BLINK(f"{p}a", (.35,))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 8 · un gigante al que llamaba padre (de la mano, de espaldas)
def s08():
    p = "s08"; d = DUR[p]
    s = defs(p, "sv_ocaso") + sky(p) + DOSEL(p, "sv_ocaso", 1150, 4, (300, 1000, 130), layers=(0, 1, 2), step=130) + f'<path d="M-60 1690 Q540 1610 1140 1700 L1140 1980 L-60 1980Z" fill="#14122a"/><path d="M-60 1690 Q540 1610 1140 1700" stroke="#c06a6a" stroke-width="6" fill="none" opacity=".6"/>' + scrim(p, 790, 1080, .4)
    s += f'<g id="{p}-gr">' + IWIA(f"{p}i", p, 690, 1690, 1.2, face="back", tint="sil", bolsa=False, brazos=(14, -8)) + ETSA(f"{p}a", p, 236, 1690, 1.3, face="back", tint="sil") + '</g>'
    html, css, jn = TITLE_ONE(p, "IWIA", 296, 190, "#ffd9a0", .1, d - .47)
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + DOSJS(p, d, 10, (0, 1, 2)) + SET(f"#{p}a-aR", {"rotation": -97, "svgOrigin": "0 0"}, 0) + FT(f"#{p}i", {"rotation": -.9, "svgOrigin": "0 0"}, {"rotation": .9, "duration": .95, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + FT(f"#{p}a-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 11, "duration": .7, "ease": "sine.inOut"}, .4) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 9 · cada amanecer, el gigante le pedía lo mismo
def s09():
    p = "s09"; d = DUR[p]; tk = T(p, 3, 3)
    s = defs(p, "sv_alba") + SOTO(p, "sv_alba", 1300, 14, near=False) + IWIA(f"{p}i", p, 620, 2010, 1.8, -1, boca="abierta", plumas=3) + ETSA(f"{p}a", p, 170, 1840, 1.2, face="side", look=2, ly=-3, L=300) + scrim(p, 800, 1080, .4)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + SOTJS(p, d, near=False) + IWJS(f"{p}i", d, 1.0, 0) + "".join(FT(f"#{p}i-jw", {"y": -26}, {"y": 14, "duration": .15, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "immediateRender": q == 0}, round(tk + q * .33, 3)) for q in range(5)) + FT(f"#{p}i-head", {"rotation": -3, "svgOrigin": "0 100"}, {"rotation": 6, "duration": 1.1, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, .3)
    js += FT(f"#{p}i-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -26, "duration": .7, "ease": "power2.out"}, tk) + QUIETO(f"{p}a", d, (.8, 2.1)) + FT(f"#{p}a-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": -14, "duration": .5, "ease": "power2.out"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · «Tráeme pájaros»
def s10():
    p = "s10"; d = DUR[p]
    s = defs(p, "sv_ocaso") + SOTO(p, "sv_ocaso", 1300, 14, near=False, luz=.3) + glowc(p, 540, 1400, 800, "#ff9a3a", .45, 7, "bg") + IWIA(f"{p}i", p, 540, 3230, 2.35, boca="abierta", sombra=False, bolsa=False) + scrim(p, 800, 1080, .4, "#1a0a14")
    html, css = TITLE2(p, "«TRÁEME", "PÁJAROS»", 296, 176, "#f6f1de", "#ffb52e")
    js = CAM(p, 1.0, 1.12, 0, 0, 0, -10, "power1.in") + SOTJS(p, d, near=False) + "".join(FT(f"#{p}i-jw", {"y": -24}, {"y": 18, "duration": .13, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "immediateRender": q == 0}, round(T(p, 3, 8) + t, 3)) for q, t in enumerate((0, .28, .56, .84, 1.12))) + PULSE(f".{p}-bg", d, .6, .6) + TIN(f"#{p}-t", .22, d - .47)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 11 · Etsa salía con su cerbatana (la selva está llena)
def s11():
    p = "s11"; d = DUR[p]
    s = defs(p, "sv_dia") + SOTO(p, "sv_dia", 1240, 17) + RAMAG(-40, 560, 470, 640, 40, "sv_dia", 6) + AVE(f"{p}b0", "tangara", 330, 612, 1.35, 1) + AVE(f"{p}b1", "jilguero", 130, 580, 1.3, 1) + notasv(p, "tangara", 420, 440, 1.1, "n0") + notasv(p, "jilguero", 180, 400, 1.0, "n1") + scrim(p, 790, 1080, .46, "#06302a")
    s += MV(f"{p}v0", AVEV(f"{p}v0a", "guacamayo", flip=-1)) + MV(f"{p}a", ETSA(f"{p}a", p, face="side", pose="hombro", L=420)) + MARCOH(p, "sv_dia", 8, top=False, s=.8) + MV(f"{p}v1", AVEV(f"{p}v1a", "colibri"))
    js = CAM(p, 1.0, 1.06, 0, -16, 0, 0) + SOTJS(p, d, 18) + MOVE(f"{p}a", 330, 650, 0, d, 1760, 1760, 1.9, 1.9) + LEGS(f"{p}a", d, .56, 24, arms=(), bob=6) + BLINK(f"{p}a", (.7, 1.7)) + MARJS(p, d) + MOVE(f"{p}v0", 1180, 700, 0, d, 380, 300, .85, .85) + VUELA(f"{p}v0a", d, .2) + MOVE(f"{p}v1", 900, 860, 0, d, 1330, 1290, 1.0, 1.0) + VUELA(f"{p}v1a", d, .06, 0, 5)
    js += AVEJS(f"{p}b0", d) + AVEJS(f"{p}b1", d, .2) + TRINO(p, f"{p}b0", "tangara", .12, "n0", .9, 330) + TRINO(p, f"{p}b1", "jilguero", .72, "n1", .7, 130) + TRINO(p, f"{p}b0", "tangara", 1.35, None, .7, 330)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 12 y 13 · un soplo, y callaba uno · otro soplo, y callaba otro
def SOPLOESC(p, k, wt_, wc, lado, antes, despues, seed, ang=50):
    """Etsa sopla, el ave deja de cantar a media nota, pierde el color y con ella se apaga un poco la selva. lado 1: Etsa a la izquierda"""
    d = DUR[p]; t = T(p, *wt_, .04); tc = T(p, *wc, -.05); X = (lambda v: v) if lado == 1 else (lambda v: 1080 - v)
    s = DOSCAPAS(p, defs(p, "sv_dia") + SOTO(p, "sv_dia", 1240, seed, trunks=((X(20), 120),)) + RAMAG(X(1130), 640, X(560), 742, 46, "sv_dia", seed)) + scrim(p, 800, 1080, .46, "#08262a")
    bz = 1.55 / AV[k]["s"]; bx, by = X(800), 694; hx, hy = bx - lado * 34 * bz, by - 215 * bz * AV[k]["s"]
    s += AVEQ(f"{p}b", k, bx, by, bz, -lado) + notasv(p, k, hx - lado * 60, hy + 6, 1.35, "n0", dir=-lado) + pluma_c(bx, 0, 1.5, 10, k, f"{p}-pl", glow=True)
    ex, ey, es = X(235), 1810, 1.75; tx, ty = TIP(ex, ey, es, ang, lado, 210); ad, aj = AIRE(p, tx, ty, t, 1, -58 if lado == 1 else -122, L=430)
    s += ETSA(f"{p}a", p, ex, ey, es, lado, face="side", pose="sopla", alfa=ang, L=210, ojo="firme") + ad + MARCOH(p, "sv_dia", seed, top=False, s=.75, left=lado != 1, right=lado == 1, col=tuple(mez(q, "#1a2024", .55) for q in SV["sv_dia"]["hj"]))
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + SOTJS(p, d) + (MARJS(p, d, left=lado != 1, right=lado == 1)) + AVEJS(f"{p}b", t) + TRINO(p, f"{p}b", k, .03, "n0", 1.0, bx, .1) + SOPLO(f"{p}a", t, .26) + aj + BLINK(f"{p}a", (1.5,))
    js += FT(f"#{p}b", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -7, "duration": .09, "ease": "power2.out", "yoyo": True, "repeat": 1, "immediateRender": False}, round(t + .2, 3)) + MUDA(f"{p}b", t + .24, .14) + COLOR(p, tc, antes, despues, .5) + TO(f"#{p}bq", {"opacity": 0, "duration": .3, "ease": "none"}, round(tc + .3, 3)) + SET(f"#{p}b", {"opacity": 0}, round(t + .42, 3)) + CAEPL(f".{p}-pl", tc + .1, max(.9, d - tc - .1), by - 110, by + 760, 46, 34, 2)
    return wrap(p, s, js)
def s12(): return SOPLOESC("s12", "tangara", (4, 6), (4, 8), 1, 1.0, .62, 23)
def s13(): return SOPLOESC("s13", "guacamayo", (4, 11), (4, 13), -1, .62, .28, 29)

# ---------------------------------------------------------------- 14 · Iwia nunca se llenaba
def s14():
    p = "s14"; d = DUR[p]; r = R(4); ks = ("tangara", "guacamayo", "jilguero", "loro", "gallito", "tucan")
    s = GRIS(defs(p, "sv_ocaso") + SOTO(p, "sv_ocaso", 1300, 31, near=False, luz=.3), .7, .8) + glowc(p, 560, 1300, 820, "#ff9a3a", .3, 7, "bg") + IWIA(f"{p}i", p, 600, 2030, 1.8, plumas=9, ojo="hambre", boca="abierta") + scrim(p, 800, 1080, .42, "#160c12")
    s += "".join(pluma_c(x, y, z, a, ks[k % 6]) for k, (x, y, z, a) in enumerate([(r.randint(-10, 1090), 1890 - int(70 * math.sin(q / 26 * 3.1)) + r.randint(-20, 40), r.uniform(.8, 1.15), r.randint(-100, 100)) for q in range(27)])) + "".join(pluma_c(r.randint(80, 1000), 0, .8, r.randint(-40, 40), ks[k % 6], f"{p}-p{k}") for k in range(6))
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + SOTJS(p, d, near=False) + FT(f"#{p}i-bl", {"scale": 1, "svgOrigin": "0 -300"}, {"scale": 1.07, "duration": .42, "ease": "sine.inOut", "yoyo": True, "repeat": 4}, 0) + FT(f"#{p}i-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -30, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, .1) + FT(f"#{p}i-jw", {"y": -20}, {"y": 16, "duration": .26, "ease": "sine.inOut", "yoyo": True, "repeat": 6}, 0)
    js += "".join(CAEPL(f".{p}-p{k}", .05 + k * .18, 1.2, 1050, 1780, 44, 40, 2) for k in range(6)) + PULSE(f".{p}-bg", d, .6, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · hasta que un día levantó la cerbatana…
def s15():
    p = "s15"; d = DUR[p]; t = T(p, 6, 4, -.08)
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 37)) + RAMAG(1130, 520, 560, 650, 46, "sv_alba", 9).replace("<g>", "<g>", 1) + scrim(p, 780, 1090, .56, "#10161c") + glowc(p, 400, 1400, 520, "#ffd77a", .3, 7, "bg") + ETSA(f"{p}a", p, 370, 1830, 2.05, face="side", pose="sopla", alfa=0, L=330, ojo="firme")
    s = s.replace(RAMAG(1130, 520, 560, 650, 46, "sv_alba", 9), GRIS(RAMAG(1130, 520, 560, 650, 46, "sv_alba", 9)))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + SOTJS(p, d) + FT(f"#{p}a-ar", {"rotation": 26, "svgOrigin": "4 -206"}, {"rotation": -54, "duration": .95, "ease": "power2.inOut"}, t) + PULSE(f".{p}-bg", d, .6, .8) + BLINK(f"{p}a", (.5, 2.1)) + PBREATH(f"{p}a", d, 3, 1.2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · …y no había a quién apuntar (lo que se ve por la caña: ramas vacías)
def s16():
    p = "s16"; d = DUR[p]; cx, cy, q = 540, 1420, 326
    s = f'<rect width="1080" height="1920" fill="#0c0a0c"/><clipPath id="{p}-oj"><circle cx="{cx}" cy="{cy}" r="{q}"/></clipPath><g clip-path="url(#{p}-oj)"><g class="{p}-mira">' + GRIS(defs(p, "sv_alba") + f'<rect x="-900" y="600" width="2900" height="1400" fill="url(#{p}-sky)"/>' + "".join(copaj(x, 1800, 420, 210, SV["sv_alba"]["cp"][1][0], SV["sv_alba"]["cp"][1][1], 40 + k) for k, x in enumerate(range(-760, 1900, 300))) + "".join(RAMAG(x0, y0, x1, y1, w, "sv_alba", 40 + k) for k, (x0, y0, x1, y1, w) in enumerate(((-900, 1330, 40, 1450, 60), (20, 1560, 1000, 1420, 66), (820, 1300, 1900, 1400, 58))))) + '</g></g>'
    s += "".join(f'<circle cx="{cx}" cy="{cy}" r="{q + a}" fill="none" stroke="{c}" stroke-width="{w}"/>' for a, c, w in ((26, "#4a2a18", 54), (8, "#8a5630", 14), (70, "#2a160c", 38), (52, "#a8703e", 5))) + f'<circle cx="{cx}" cy="{cy}" r="{q}" fill="none" stroke="#000" stroke-width="60" opacity=".28"/>'
    html, css = TITLE2(p, "¿A QUIÉN", "APUNTAR?", 296, 168, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.05, 0, 0, 0, 0) + FT(f".{p}-mira", {"x": 560, "y": 20}, {"x": -20, "y": -30, "duration": .62, "ease": "power2.inOut"}, 0) + TO(f".{p}-mira", {"x": -600, "y": 26, "duration": .62, "ease": "power2.inOut"}, .84) + TO(f".{p}-mira", {"x": -330, "y": 0, "duration": .5, "ease": "sine.inOut"}, 1.62) + TIN(f"#{p}-t", .12, d - .47)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 17 · solo quedaba una paloma, Yápankam (lo único con color)
def s17():
    p = "s17"; d = DUR[p]
    s = GRIS(defs(p, "sv_alba") + sky(p) + DOSEL(p, "sv_alba", 1240, 41, None, layers=(0, 1, 2), step=120) + RAMAG(-50, 1566, 1130, 1500, 66, "sv_alba", 12) + MARCOH(p, "sv_alba", 9, top=False, s=.75)) + scrim(p, 230, 560, .4, "#14181c") + scrim(p + "b", 800, 1070, .34, "#14181c") + glowc(p, 560, 1330, 430, "#ffb09a", .55, 7, "bg") + AVE(f"{p}b", "paloma", 540, 1530, 2.0) + notasv(p, "paloma", 660, 1150, 1.3, "n0")
    html, css, jn = TITLE_ONE(p, "YÁPANKAM", 300, 176, "#ffc2b4", T(p, 7, 4, -.62), d - .47)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 0) + DOSJS(p, d, 8, (0, 1, 2)) + MARJS(p, d) + AVEJS(f"{p}b", d, 0, 5) + BLINKG(f"#{p}b-ey", (.5, 1.9), "12 -8") + TRINO(p, f"{p}b", "paloma", .35, "n0", 1.0, 560, .5) + PULSE(f".{p}-bg", d, .6, .9) + jn
    return wrap(p, s, js, html, css)
# =========================================================== ESCENAS 18–34 · los dos solos, la verdad, el llanto, las plumas y el regreso de los pájaros
KS6 = ("tangara", "guacamayo", "jilguero", "loro", "gallito", "tucan")
def CIELOG(p, seed=41, hz=1240, sol=None, layers=(0, 1, 2)): return GRIS(defs(p, "sv_alba") + sky(p) + DOSEL(p, "sv_alba", hz, seed, sol, layers=layers, step=120))
# ---------------------------------------------------------------- 18 · estaban tan solos los dos… (diminutos en la selva enorme)
def s18():
    p = "s18"; d = DUR[p]
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1500, 43, trunks=((60, 210), (1010, 230)), mid=8)) + glowc(p, 560, 1600, 330, "#ffd9a0", .6, 7, "bg") + scrim(p, 780, 1090, .52, "#10161c")
    s += f'<g transform="translate(420,1716) rotate(4)">{CERB(-120, 0, 250, 9)}</g>' + ETSA(f"{p}a", p, 500, 1690, .82, face="side", ojo="sad", ly=3) + AVE(f"{p}b", "paloma", 668, 1690, .62, -1)
    js = CAM(p, 1.32, 1.0, 0, 0, -150, 0, "power2.out") + SOTJS(p, d, 8) + PULSE(f".{p}-bg", d, .6, .8) + AVEJS(f"{p}b", d, 0, 3) + QUIETO(f"{p}a", d, (.6, 1.6)) + FT(f"#{p}a-head", {"rotation": 0, "svgOrigin": "0 40"}, {"rotation": 9, "duration": .8, "ease": "sine.inOut"}, .4)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · …que se hicieron amigos (la paloma se posa en su mano)
def s19():
    p = "s19"; d = DUR[p]; ex, ey, z = 300, 1830, 2.25; hx, hy = ex + z * (-4 + 110), ey + z * (-198 + 6)
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 47)) + glowc(p, 560, 1330, 640, "#ffc58a", .6, 7, "bg") + scrim(p, 790, 1080, .42, "#1c1410") + ETSA(f"{p}a", p, ex, ey, z, face="side", ojo="calm", boca="risa", look=1)
    s += f'<g id="{p}-vu">{MV(f"{p}v", AVEV(f"{p}va", "paloma", flip=-1))}</g><g id="{p}-po" opacity="0">{AVE(f"{p}b", "paloma", hx + 6, hy - 22, 1.25, -1)}</g>' + notasv(p, "paloma", hx - 40, hy - 330, 1.2, "n0", dir=1)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + SOTJS(p, d) + SET(f"#{p}a-aR", {"rotation": -92, "svgOrigin": "0 0"}, 0) + SET(f"#{p}a-aL", {"rotation": -10, "svgOrigin": "0 0"}, 0) + MOVE(f"{p}v", 1120, hx + 40, 0, .52, 760, hy - 120, 1.15, 1.15, "sine.out") + VUELA(f"{p}va", .52, .1) + SET(f"#{p}-vu", {"opacity": 0}, .52) + SET(f"#{p}-po", {"opacity": 1}, .52)
    js += FT(f"#{p}b", {"y": -16}, {"y": 0, "duration": .22, "ease": "back.out(2)"}, .53) + FT(f"#{p}a-aR", {"rotation": -92, "svgOrigin": "0 0"}, {"rotation": -86, "duration": .12, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "immediateRender": False}, .53) + TRINO(p, f"{p}b", "paloma", .78, "n0", .55, 600, .5) + PULSE(f".{p}-bg", d, .55, .7) + FT(f"#{p}a-head", {"rotation": 3, "svgOrigin": "0 40"}, {"rotation": -7, "duration": .6, "ease": "sine.inOut"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 20 · y ella le contó lo que toda la selva sabía (los árboles abren los ojos)
def OJOA(p, k, x, y, s=1.0):
    return f'<g transform="translate({x},{y}) scale({s})"><path d="M-34 0 Q0 16 34 0 M42 0 Q76 16 110 0" stroke="#0c1012" stroke-width="7" fill="none" stroke-linecap="round" opacity=".7"/><g class="{p}-oa{k}" opacity="0">' + "".join(f'<ellipse cx="{q}" rx="34" ry="23" fill="#10181a"/><ellipse cx="{q}" rx="28" ry="18" fill="#ffe9a8"/><circle cx="{q + 5}" cy="4" r="11" fill="#3a2a14"/><circle cx="{q + 9}" cy="0" r="4" fill="#fff"/>' for q in (0, 76)) + '</g></g>'
def s20():
    p = "s20"; d = DUR[p]; z = 2.9; ex, ey = 430, 2150; t = T(p, 8, 5, -.1)
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 53, trunks=((60, 190), (1000, 220)))) + "".join(OJOA(p, k, x, y, q) for k, (x, y, q) in enumerate(((30, 560, 1.0), (940, 470, 1.15), (250, 400, .62), (770, 640, .66), (960, 1220, .9)))) + glowc(p, 560, 1350, 620, "#ffc58a", .5, 7, "bg") + scrim(p, 790, 1070, .44, "#141414")
    s += ETSA(f"{p}a", p, ex, ey, z, ojo="calm", boca="calm", look=7, ly=0) + AVE(f"{p}b", "paloma", 742, 1610, 1.75, -1) + f'<g class="{p}-su">' + "".join(f'<path class="{p}-sk" d="M{690 - k * 6} {1286 + k * 26} q-26 {-10 + k * 4} -40 {10 + k * 5}" stroke="#ffc2b4" stroke-width="7" fill="none" stroke-linecap="round" opacity="0"/>' for k in range(3)) + '</g>'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + SOTJS(p, d) + PULSE(f".{p}-bg", d, .6, .8) + QUIETO(f"{p}a", d, (.7, 2.3)) + AVEJS(f"{p}b", d, 0, 3) + "".join(FT(f".{p}-oa{k}", {"opacity": 0, "scaleY": .05, "transformOrigin": "50% 50%"}, {"opacity": 1, "scaleY": 1, "duration": .22, "ease": "power2.out"}, round(t + q, 3)) for k, q in enumerate((0, .16, .34, .5, .66)))
    js += "".join(FT(f"#{p}b-bk", {"rotation": 2, "svgOrigin": "20 8"}, {"rotation": 20, "duration": .1, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "immediateRender": False}, round(.3 + q * .27, 3)) for q in range(8)) + FT(f".{p}-sk", {"opacity": 0, "x": 8}, {"opacity": .9, "x": -8, "duration": .3, "ease": "sine.out", "stagger": .08, "yoyo": True, "repeat": 5}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · «Iwia no es tu padre» (las manos se sueltan; el mismo encuadre de s08, ya sin calor)
def s21():
    p = "s21"; d = DUR[p]; t = T(p, 8, 11, -.05)
    s = GRIS(defs(p, "sv_ocaso") + sky(p) + DOSEL(p, "sv_ocaso", 1150, 4, (300, 1000, 130), layers=(0, 1, 2), step=130), .8, .7) + '<path d="M-60 1690 Q540 1610 1140 1700 L1140 1980 L-60 1980Z" fill="#101218"/><path d="M-60 1690 Q540 1610 1140 1700" stroke="#6a7078" stroke-width="6" fill="none" opacity=".6"/>' + scrim(p, 790, 1080, .4, "#101218")
    s += IWIA(f"{p}i", p, 690, 1690, 1.2, face="back", tint="sil", bolsa=False, brazos=(14, -8)) + MV(f"{p}m", ETSA(f"{p}a", p, 236, 1690, 1.3, face="back", tint="sil")) + f'<path class="{p}-gr" d="M430 1290 L396 1372 L440 1430 L384 1512 L428 1590 L398 1680" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" stroke="#fff3d0" stroke-width="9" fill="none" stroke-linejoin="round" stroke-linecap="round"/>' + glowc(p, 410, 1480, 260, "#fff0c0", .55, 9, "lu").replace("<circle", '<circle opacity="0"', 0)
    js = CAM(p, 1.07, 1.0, 0, 0, 0, 0) + DOSJS(p, d, 10, (0, 1, 2)) + FT(f"#{p}a-aR", {"rotation": -97, "svgOrigin": "0 0"}, {"rotation": -6, "duration": .5, "ease": "power2.in"}, t) + FT(f"#{p}m-mv", {"x": 0}, {"x": -104, "duration": .8, "ease": "power2.out"}, round(t + .12, 3)) + FT(f".{p}-gr", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": .3, "ease": "power2.in"}, round(t + .05, 3)) + FT(f".{p}-lu", {"opacity": 0}, {"opacity": .8, "duration": .4}, round(t + .1, 3))
    js += FT(f"#{p}a-head", {"rotation": 11, "svgOrigin": "0 40"}, {"rotation": -9, "duration": .8, "ease": "sine.inOut"}, t) + FT(f"#{p}i", {"rotation": -.6, "svgOrigin": "0 0"}, {"rotation": .9, "duration": .95, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · «Se comió a tus padres» (dos luces frente a una sombra; quedan dos chispas)
def s22():
    p = "s22"; d = DUR[p]; t = T(p, 8, 16, .0)
    s = defs(p, "sv_noche") + f'<rect x="-60" y="-60" width="1200" height="2040" fill="#0c1016"/>' + glowc(p, 540, 1560, 620, "#ffcf6a", .5, 7, "bg") + f'<g id="{p}-sm">' + IWIA(f"{p}i", p, 540, 2380, 2.3, tint="sil", bolsa=False, sombra=False) + "".join(f'<circle cx="{540 + q * 166}" cy="510" r="{r_}" fill="{c}" opacity="{o}"/>' for q in (-1, 1) for r_, c, o in ((62, "#ffb52e", .18), (34, "#ffb52e", .95), (15, "#1a0c06", 1))) + '</g>' + scrim(p, 800, 1070, .3, "#05070a")
    pa = MONOC(person(f"{p}x", p, 420, 1740, 1.25, kind="man", hat=False, shadow=False) + person(f"{p}y", p, 660, 1740, 1.18, kind="woman", hat=False, shadow=False))
    s += f'<g id="{p}-pa">{pa}</g>' + "".join(f'<g class="{p}-ch{k}" opacity="0"><circle cx="{x}" cy="1520" r="60" fill="#ffe08a" opacity=".25"/><circle cx="{x}" cy="1520" r="24" fill="#ffe9a8"/><circle cx="{x}" cy="1520" r="12" fill="#fff"/></g>' for k, x in enumerate((430, 650)))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + FT(f"#{p}-sm", {"y": -170, "opacity": .4}, {"y": 60, "opacity": 1, "duration": 1.1, "ease": "power2.in"}, 0) + FT(f"#{p}-pa", {"opacity": 1}, {"opacity": 0, "duration": .5, "ease": "power1.in"}, round(t + .1, 3)) + "".join(FT(f".{p}-ch{k}", {"opacity": 0, "y": 0}, {"opacity": 1, "y": -40, "duration": .45, "ease": "power1.out"}, round(t + .3 + k * .1, 3)) + TO(f".{p}-ch{k}", {"y": -190, "duration": max(.3, d - t - .85), "ease": "sine.in"}, round(t + .76 + k * .1, 3)) for k in range(2)) + PULSE(f".{p}-bg", d, .6, .5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 23 · Etsa lloró. Por ellos…
def s23():
    p = "s23"; d = DUR[p]; z = 3.3; ex, ey = 540, 2240; hx, hy = ex, ey - 270 * z
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 59, luz=.3), .93, .55) + glowc(p, 540, 1340, 560, "#ffd08a", .34, 7, "bg") + "".join(f'<circle class="{p}-es" cx="{x}" cy="{y}" r="{q}" fill="#ffe9a8"/>' for x, y, q in ((400, 480, 11), (660, 430, 11))) + "".join(glowc(p, x, y, 120, "#ffe08a", .6, 20 + k, "es") for k, (x, y) in enumerate(((400, 480), (660, 430))))
    s += ETSA(f"{p}a", p, ex, ey, z, ojo="sad", ly=-2) + "".join(LAGR(p, hx + q * 90, hy + 52, 1.9, f"l{k}") for k, q in enumerate((-1, 1, -1, 1))) + scrim(p, 790, 1060, .36, "#0c1014")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + SOTJS(p, d, 8) + PULSE(f".{p}-es", d, .55, .6) + FT(f"#{p}a-head", {"rotation": -2, "svgOrigin": "0 40"}, {"rotation": 3, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0) + BLINK(f"{p}a", (.42, 1.4)) + JADEO_T(f"{p}a", d)
    js += "".join(FT(f".{p}-l{k}", {"y": -16, "opacity": 0, "scale": .3, "transformOrigin": "50% 0%"}, {"y": 0, "opacity": 1, "scale": 1, "duration": .25, "ease": "power1.out"}, t0) + TO(f".{p}-l{k}", {"y": 150, "duration": .55, "ease": "power1.in"}, round(t0 + .25, 3)) + TO(f".{p}-l{k}", {"opacity": 0, "duration": .12}, round(t0 + .72, 3)) for k, t0 in enumerate((.36, .62, 1.12, 1.34)))
    return wrap(p, s, js)
def JADEO_T(i, d): return FT(f"#{i}-body", {"y": 0}, {"y": -5, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .3))}, 0)

# ---------------------------------------------------------------- 24 · …y por todos los pájaros (los que ya no están; las lágrimas caen sobre sus plumas)
def s24():
    p = "s24"; d = DUR[p]
    s = CIELOG(p, 61, 1200) + DARK(.25, "#0a0e12") + GRIS(RAMAG(-50, 760, 1130, 700, 44, "sv_alba", 5, brom=False)) + "".join(f'<g class="{p}-fa{k}" opacity="0">{GRIS(AVE(f"{p}f{k}", b, x, y, z, f, ojo="cerr"), .8, 1.25)}</g>' for k, (b, x, y, z, f) in enumerate((("tucan", 170, 742, .95, 1), ("tangara", 360, 736, 1.0, 1), ("guacamayo", 560, 730, .9, 1), ("loro", 740, 722, .95, -1), ("gallito", 920, 714, .95, -1))))
    s += MONTON(44, 1800, 1240, 250, 7, gris=True, s=(1.2, 1.7)) + "".join(f'<g class="{p}-pc{k}" opacity="0">{pluma_c(x, y, 1.7, q, KS6[k], glow=True)}</g>' for k, (x, y, q) in enumerate(((330, 1560, -40), (560, 1530, 12), (780, 1580, 48)))) + "".join(LAGR(p, x, 1080, 2.0, f"g{k}") for k, x in enumerate((330, 560, 780))) + scrim(p, 800, 1080, .4, "#0c1014")
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + DOSJS(p, d, 8, (0, 1, 2)) + "".join(FT(f".{p}-fa{k}", {"opacity": 0, "y": 14}, {"opacity": .5, "y": 0, "duration": .35, "ease": "sine.out"}, round(.1 + k * .12, 3)) for k in range(5))
    js += "".join(SET(f".{p}-g{k}", {"opacity": 0}, 0) + SET(f".{p}-g{k}", {"opacity": 1}, t0) + FT(f".{p}-g{k}", {"y": -60}, {"y": 440, "duration": .5, "ease": "power2.in"}, t0) + TO(f".{p}-g{k}", {"opacity": 0, "duration": .06}, round(t0 + .48, 3)) + FT(f".{p}-pc{k}", {"opacity": 0}, {"opacity": 1, "duration": .3, "ease": "power1.out"}, round(t0 + .48, 3)) for k, t0 in enumerate((.12, .5, .88)))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · «A ellos no puedes devolverles la vida», le dijo (dos luces suben y se vuelven estrellas)
def s25():
    p = "s25"; d = DUR[p]
    s = defs(p, "sv_noche") + sky(p) + stars(p, 8, 70, 900) + DOSEL(p, "sv_noche", 1240, 63, None, layers=(0, 1, 2), step=120) + '<path d="M-60 1700 Q540 1630 1140 1700 L1140 1980 L-60 1980Z" fill="#070d18"/>' + scrim(p, 800, 1080, .4, "#050a16") + ETSA(f"{p}a", p, 300, 1850, 2.0, face="back") + AVE(f"{p}b", "paloma", 726, 1836, 1.75, -1) + glowc(p, 700, 1650, 330, "#ffb09a", .35, 9, "bg")
    s += "".join(f'<g class="{p}-lz{k}">{glowc(p, x, y, 130, "#ffe08a", .75, 20 + k, "lzg")}<circle cx="{x}" cy="{y}" r="15" fill="#fff6d0"/><path d="M{x} {y - 52} L{x} {y + 52} M{x - 52} {y} L{x + 52} {y}" stroke="#fff6d0" stroke-width="5" stroke-linecap="round" opacity=".7"/></g>' for k, (x, y) in enumerate(((440, 470), (610, 400))))
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + DOSJS(p, d, 8, (0, 1, 2)) + "".join(FT(f".{p}-lz{k}", {"y": 1000, "x": -60 + 90 * k, "scale": .7, "transformOrigin": "50% 50%"}, {"y": 0, "x": 0, "scale": 1, "duration": 1.9, "ease": "power2.out"}, k * .12) for k in range(2)) + PULSE(f".{p}-lzg", d, .6, .5) + AVEJS(f"{p}b", d) + FT(f"#{p}a-head", {"rotation": -6, "svgOrigin": "0 40"}, {"rotation": 4, "duration": 1.6, "ease": "sine.inOut"}, 0) + PBREATH(f"{p}a", d, 3, 1.3)
    js += "".join(FT(f"#{p}b-bk", {"rotation": 2, "svgOrigin": "20 8"}, {"rotation": 20, "duration": .11, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "immediateRender": False}, round(.32 + q * .28, 3)) for q in range(9)) + BLINKG(f"#{p}b-ey", (1.2,), "12 -8")
    return wrap(p, s, js)

# ---------------------------------------------------------------- 26 · «A los pájaros, todavía sí» (una pluma recupera el color entre sus manos)
def s26():
    p = "s26"; d = DUR[p]; t = T(p, 10, 11, .1); a, b = MANOP(f"{p}m", 520, 1600, 1.45)
    s = DOSCAPAS(p, defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 67, near=False)) + DARK(.22, "#0c1014") + glowc(p, 540, 1380, 620, "#6fc8ff", .75, 7, "bg") + scrim(p, 230, 640, .4, "#10161c") + a + f'<g class="{p}-pl">{pluma_c(540, 1390, 2.9, 14, "tangara", gris=True)}<g class="{p}-pc" opacity="0">{pluma_c(540, 1390, 2.9, 14, "tangara", glow=True)}</g></g>' + b + scrim(p + "b", 800, 1070, .5, "#10161c")
    s += "".join(sparkle(p, x, y, z, "spk") for x, y, z in ((330, 1240, 1.3), (760, 1210, 1.6), (420, 1130, 1.0), (680, 1480, 1.1)))
    html, css, jn = TITLE_ONE(p, "TODAVÍA SÍ", 300, 176, "#9fdcff", T(p, 10, 12, -.26), d - .47)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + SOTJS(p, d, near=False) + COLOR(p, t, 0, .32, .8) + FT(f".{p}-pc", {"opacity": 0}, {"opacity": 1, "duration": .55, "ease": "power1.inOut"}, t) + FT(f".{p}-bg", {"opacity": .1}, {"opacity": 1, "duration": .6}, t) + FT(f".{p}-pl", {"y": 14}, {"y": -18, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-spk", {"opacity": 0, "scale": .3, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1, "duration": .3, "stagger": .12, "yoyo": True, "repeat": 1}, round(t + .3, 3)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 27 · «Mete sus plumas en la cerbatana» (seis colores entran por la boquilla)
def s27():
    p = "s27"; d = DUR[p]; bx, by = 520, 1400
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 71, near=False)) + DARK(.25, "#0c1014") + glowc(p, bx, by, 520, "#ffe0a0", .6, 7, "bg") + scrim(p, 800, 1080, .4, "#10161c") + f'<g transform="translate({bx},{by}) rotate(-14)">{CERB(0, 0, 900, 96, i=f"{p}t")}</g>'
    s += "".join(f'<g class="{p}-f{k}">{pluma_c(0, 0, 1.55, 90 - 14, KS6[k], glow=True)}</g>' for k in range(6)) + f'<g transform="translate({bx + 330},{by - 40})"><path d="M-70 -60 Q-30 -104 30 -96 Q96 -84 92 -20 L230 560 L60 600 L-40 40Z" fill="{PIEL}"/><path d="M-74 -44 q30 -34 74 -30 M-70 -6 q32 -30 80 -24 M-60 32 q30 -26 74 -20" stroke="{PIEL2}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M116 262 L200 560 L250 640 L20 640 L-14 296Z" fill="{TUN}"/></g>'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + SOTJS(p, d, near=False) + PULSE(f".{p}-bg", d, .6, .4)
    for k in range(6):
        x0, y0 = ((-90, 640), (120, 1960), (-90, 1200), (420, 1990), (-90, 1620), (300, 560))[k]; t0 = .03 + k * .24
        js += FT(f".{p}-f{k}", {"x": x0, "y": y0, "scale": 1.0, "rotation": -40 + 25 * k, "opacity": 1, "svgOrigin": "0 0"}, {"x": bx - 120, "y": by + 30, "scale": .8, "rotation": 0, "duration": .42, "ease": "sine.inOut"}, round(t0, 3)) + TO(f".{p}-f{k}", {"x": bx + 60, "y": by - 14, "scale": .22, "duration": .15, "ease": "power2.in"}, round(t0 + .42, 3)) + TO(f".{p}-f{k}", {"opacity": 0, "duration": .03}, round(t0 + .56, 3)) + TO(f"#{p}t-tb", {"x": 8, "duration": .05, "yoyo": True, "repeat": 1}, round(t0 + .55, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 28 · «Y sopla»
def s28():
    p = "s28"; d = DUR[p]; z = 3.5; t = round(1.28 - .04, 3)
    s = GRIS(defs(p, "sv_alba") + SOTO(p, "sv_alba", 1240, 73, near=False)) + DARK(.2, "#0c1014") + glowc(p, 420, 1340, 700, "#ffd77a", .7, 7, "bg") + scrim(p, 800, 1070, .4, "#14100c") + ETSA(f"{p}a", p, 330, 2260, z, face="side", pose="sopla", alfa=10, L=300, ojo="firme")
    html, css, jn = TITLE_ONE(p, "SOPLA", 292, 250, "#fff3c0", .12, d - .47)
    js = CAM(p, 1.0, 1.12, 0, 0, 0, 0, "power1.in") + SOTJS(p, d, near=False) + FT(f".{p}-bg", {"opacity": .35}, {"opacity": 1, "duration": t, "ease": "power1.in"}, 0) + SOPLO(f"{p}a", t, .8) + FT(f"#{p}a-head", {"y": 0, "rotation": 0, "svgOrigin": "0 40"}, {"y": -4, "rotation": -5, "duration": .8, "ease": "sine.inOut"}, .4) + FT(f"#{p}a-body", {"y": 0}, {"y": -8, "duration": .9, "ease": "sine.inOut"}, .3) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · y por la misma caña que los había callado… (la cámara viaja por dentro)
def s29():
    p = "s29"; d = DUR[p]; r = R(8)
    s = defs(p, "sv_alba") + '<rect width="1080" height="1920" fill="#1a0d08"/>' + f'<linearGradient id="{p}-in" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#241008"/><stop offset=".6" stop-color="#5a2e14"/><stop offset="1" stop-color="#ffcf7a"/></linearGradient><rect x="-60" y="700" width="1200" height="860" fill="url(#{p}-in)"/>' + glowc(p, 1120, 1130, 760, "#fff0b0", .95, 7, "bg")
    wall = lambda y, q: f'<path d="M-900 {y} L2000 {y} L2000 {y - q * 900} L-900 {y - q * 900}Z" fill="#7a4524"/><path d="M-900 {y} L2000 {y}" stroke="#e0a45a" stroke-width="16"/><path d="M-900 {y - q * 60} L2000 {y - q * 60}" stroke="#4a2612" stroke-width="30" opacity=".6"/>' + "".join(f'<path d="M{x} {y - q * r.randint(110, 520)} l{r.randint(90, 300)} {r.randint(-6, 6)}" stroke="{"#5a3018" if k % 2 else "#9a5e34"}" stroke-width="{r.randint(6, 14)}" stroke-linecap="round" opacity=".7"/>' for k, x in enumerate(range(-880, 1900, 62))) + "".join(f'<path d="M{x} {y} l0 {-q * 900}" stroke="#e0b060" stroke-width="30"/><path d="M{x + 44} {y} l0 {-q * 900}" stroke="#c98a3a" stroke-width="14"/>' for x in (-600, 200, 1000, 1800))
    s += f'<g class="{p}-pr">' + wall(700, 1) + wall(1560, -1) + '</g>' + "".join(f'<path class="{p}-vl" d="M0 {y} l{w} 0" stroke="#fff3c8" stroke-width="{q}" stroke-linecap="round" opacity=".5"/>' for y, w, q in [(r.randint(740, 1520), r.randint(140, 420), r.randint(4, 9)) for _ in range(12)]) + scrim(p, 790, 1070, .5, "#1a0a06")
    pj = (("tangara", 1120), ("guacamayo", 1330), ("jilguero", 1210), ("loro", 1440), ("gallito", 1090), ("tucan", 1370)); s += "".join(f'<g class="{p}-a{k}"><g class="{p}-pm{k}">{pluma_c(0, 0, 1.9, 86, b, glow=True)}</g><g class="{p}-av{k}" opacity="0">{AVEV(f"{p}v{k}", b, 0, 0, 1.05)}</g></g>' for k, (b, y) in enumerate(pj))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + FT(f".{p}-pr", {"x": 560}, {"x": -760, "duration": d, "ease": "power1.in"}, 0) + PULSE(f".{p}-bg", d, .55, .3) + FT(f".{p}-vl", {"x": -460}, {"x": 1300, "duration": .5, "ease": "none", "stagger": .07, "repeat": 3}, 0)
    for k, (b, y) in enumerate(pj):
        du = d * .5; t0 = round(.02 + k * (d * .47) / 5, 3); js += FT(f".{p}-a{k}", {"x": -260, "y": y + 20}, {"x": 1420, "y": y - 30, "duration": du, "ease": "power1.in"}, t0) + FT(f".{p}-pm{k}", {"opacity": 1}, {"opacity": 0, "duration": .22}, round(t0 + du * .5, 3)) + FT(f".{p}-av{k}", {"opacity": 0}, {"opacity": 1, "duration": .2}, round(t0 + du * .5, 3)) + VUELA(f"{p}v{k}", du, .1, t0, 8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 30 · …volvieron todos (salen de la caña hacia nosotros)
def s30():
    p = "s30"; d = DUR[p]; cx, cy = 540, 1240
    s = DOSCAPAS(p, defs(p, "sv_dia") + SOTO(p, "sv_dia", 1300, 77, near=False)) + glowc(p, cx, cy, 900, "#fff0b0", .7, 7, "bg") + f'<g class="{p}-ry">' + "".join(f'<path d="M{cx} {cy} L{cx + 1500 * math.cos(a - .05):.0f} {cy + 1500 * math.sin(a - .05):.0f} L{cx + 1500 * math.cos(a + .05):.0f} {cy + 1500 * math.sin(a + .05):.0f}Z" fill="#fff6cc" opacity=".15"/>' for a in [k * math.pi / 8 for k in range(16)]) + '</g>' + scrim(p, 780, 1080, .44, "#0a3028")
    dest = ((150, 560, 1.7, "guacamayo"), (930, 640, 1.6, "tangara"), (180, 1560, 1.7, "jilguero"), (900, 1500, 1.75, "loro"), (540, 380, 1.45, "gallito"), (560, 1700, 2.0, "tucan"), (250, 1230, 1.0, "colibri"), (850, 1220, 1.0, "guacamayo"), (400, 720, .9, "loro"), (740, 480, .95, "jilguero"), (620, 1420, .8, "tangara"))
    s += "".join(MV(f"{p}b{k}", AVEF(f"{p}b{k}a", b, rot=round((x - cx) * .03))) for k, (x, y, z, b) in reversed(list(enumerate(dest))))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + SOTJS(p, d, near=False) + COLOR(p, .05, 0, 1, .7) + FT(f".{p}-ry", {"rotation": 0, "svgOrigin": f"{cx} {cy}"}, {"rotation": 7, "duration": d, "ease": "none"}, 0) + FT(f".{p}-bg", {"opacity": 1}, {"opacity": .55, "duration": d}, 0)
    js += "".join(MOVE(f"{p}b{k}", cx + (x - cx) * .62, x, .02 + k * .045, .75 + k * .045, cy + (y - cy) * .62, y, z * .5, z, "power2.out") + FT(f"#{p}b{k}-mv", {"opacity": 0}, {"opacity": 1, "duration": .22, "ease": "none"}, round(.02 + k * .045, 3)) + MOVE(f"{p}b{k}", x, cx + (x - cx) * 1.25, .75 + k * .045, d, y, cy + (y - cy) * 1.2, z, z * 1.16, "none", False) + ALETEA(f"{p}b{k}a", d - .6, (.62 if z > 1.3 else .4) + (k % 3) * .04, round(.5 + k * .03, 3), 38) for k, (x, y, z, b) in enumerate(dest))
    _CANTOS.extend((round(ST[p] + .12 + k * .09, 3), b, .55, round((x - 540) / 700, 2)) for k, (x, y, z, b) in enumerate(dest))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · rojos, azules, amarillos
def s31():
    p = "s31"; d = DUR[p]; c = SV["sv_dia"]
    s = defs(p, "sv_dia") + sky(p) + DOSEL(p, "sv_dia", 1000, 79, (860, 600, 80), step=170) + scrim(p, 780, 1080, .42, "#0a3a34")
    car = ((470, "guacamayo", 1.2, 1, "#ff3a30", 11), (1240, "tangara", 1.45, -1, "#2f8cff", 12), (1610, "jilguero", 1.7, 1, "#ffd21e", 13)); js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + DOSJS(p, d)
    for q, (y, b, z, f, col, w) in enumerate(car):
        t = T(p, 12, w, -.1); s += f'<g class="{p}-bd{q}"><path d="M-200 {y - 130} Q540 {y - 210} 1280 {y - 120} L1280 {y + 110} Q540 {y + 50} -200 {y + 140}Z" fill="{col}" opacity=".3"/></g>' + "".join(MV(f"{p}{q}b{k}", AVEV(f"{p}{q}b{k}a", b, flip=f)) for k in range(4))
        js += FT(f".{p}-bd{q}", {"x": -f * 1400, "opacity": 0}, {"x": 0, "opacity": 1, "duration": .4, "ease": "power2.out"}, t)
        for k in range(4):
            x0 = 540 - f * (760 + k * 235); y0 = y + (-1) ** k * 46; js += MOVE(f"{p}{q}b{k}", x0, x0 + f * 1330, t, t + 1.0, y0 + 40, y0, z * .92, z * .92, "power1.out") + MOVE(f"{p}{q}b{k}", x0 + f * 1330, x0 + f * (1330 + 260 * max(.2, d - t - 1.0)), t + 1.0, max(t + 1.05, d), y0, y0 - 12, z * .92, z * .92, "none", False) + VUELA(f"{p}{q}b{k}a", d, .27 + .015 * k, 0, 10)
        _CANTOS.extend((round(ST[p] + t + .1 + k * .24, 3), b, .8, f * (-.5 + k * .4)) for k in range(3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 32 · cantando (la misma rama del principio, otra vez llena, con Yápankam)
def s32():
    p = "s32"; d = DUR[p]; todas = FILA + (("guacamayo", 905, 500, 1.2, -1), ("jilguero", 700, 526, 1.3, 1), ("paloma", 500, 556, 1.25, 1))
    s = FONDO_RAMA(p) + RAMAG(1130, 462, 340, 586, 44, seed=4, brom=False) + RAMAG(-50, 1506, 1130, 1446, 62) + MARCOH(p, "sv_alba", 3, top=False) + scrim(p, 780, 1080, .36, "#06302a")
    s += "".join(AVE(f"{p}a{k}", b, x, y, z, f) + notasv(p, b, x + f * 70 * z, y - 215 * z * AV[b]["s"], 1.35, f"n{k}", dir=f) for k, (b, x, y, z, f) in enumerate(todas))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + DOSJS(p, d) + MARJS(p, d) + "".join(AVEJS(f"{p}a{k}", d, .05 * k, 7) + TRINO(p, f"{p}a{k}", todas[k][0], round(.02 + ((k * 3) % 7) * .1, 3), f"n{k}", .75, todas[k][1], .5, out=False) for k in range(7))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 33 · desde entonces, el Sol y el gigante son enemigos (la luz avanza, él retrocede)
def s33():
    p = "s33"; d = DUR[p]
    s = defs(p, "sv_ocaso") + sky(p) + DOSEL(p, "sv_ocaso", 1180, 83, None, layers=(0, 1, 2), step=130) + '<path d="M-60 1720 Q540 1650 1140 1720 L1140 1980 L-60 1980Z" fill="#1a1430"/>'
    s += f'<linearGradient id="{p}-lx" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffe9a0" stop-opacity=".95"/><stop offset=".62" stop-color="#ffb84a" stop-opacity=".55"/><stop offset="1" stop-color="#ffb84a" stop-opacity="0"/></linearGradient><g class="{p}-lx"><rect x="-1100" y="-60" width="1700" height="2040" fill="url(#{p}-lx)"/></g>' + f'<g class="{p}-so">{SOLR(p, 200, 1130, 250)}{ETSA(f"{p}a", p, 200, 1840, 1.9, face="side", ojo="firme", sol=0)}</g>'
    s += MV(f"{p}w", IWIA(f"{p}i", p, 0, 0, 1.55, -1, ojo="furia", boca="abierta", bolsa=False, tint="dusk")) + scrim(p, 790, 1080, .5, "#3a140c")
    js = CAM(p, 1.0, 1.05, 0, 0, 0, 0) + DOSJS(p, d, 10, (0, 1, 2)) + FT(f".{p}-lx", {"x": -240}, {"x": 330, "duration": 2.2, "ease": "sine.inOut"}, .2) + FT(f".{p}-ry", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 34, "duration": d, "ease": "none"}, 0) + PULSE(f".{p}-sg", d, .7, .6) + FT(f"#{p}w-mv", {"x": 905, "y": 1900}, {"x": 1010, "y": 1910, "duration": 1.9, "ease": "sine.inOut"}, .35)
    js += FT(f"#{p}i-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -152, "duration": .7, "ease": "power2.out"}, .12) + IWJS(f"{p}i", d, .6, 2) + FT(f"#{p}i-jw", {"y": -8}, {"y": 16, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 6}, 0) + QUIETO(f"{p}a", d, (1.0,)) + FT(f".{p}-so", {"x": -30}, {"x": 40, "duration": d, "ease": "sine.out"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · y cada amanecer, la selva canta
def s34():
    p = "s34"; d = DUR[p]
    s = defs(p, "sv_alba") + sky(p) + f'<g class="{p}-sa">{SOLR(p, 540, 640, 150, 16, ("#ffd24a", "#ffb02e", "#fff0a8"))}</g>' + DOSEL(p, "sv_alba", 960, 87, None, step=170) + JEA(p, 820, 1500, .5) + scrim(p, 780, 1080, .42, "#0a3a34") + MARCOH(p, "sv_alba", 13, top=False)
    ban = (("guacamayo", -200, 560, .62), ("guacamayo", -330, 640, .56), ("loro", -120, 1260, .8), ("tangara", -420, 1200, .8), ("jilguero", -260, 1350, .95), ("tucan", -520, 480, .6), ("paloma", -60, 1420, .9)); s += "".join(MV(f"{p}v{k}", AVEV(f"{p}v{k}a", b)) for k, (b, *_) in enumerate(ban)) + AVE(f"{p}t", "tucan", 250, 1690, 1.5, 1) + notasv(p, "tucan", 480, 1360, 1.3, "n0") + RAMAG(-50, 1712, 520, 1690, 46, seed=9, brom=False)
    js = CAM(p, 1.06, 1.0, 0, 0, 0, 0) + DOSJS(p, d) + MARJS(p, d) + FT(f".{p}-sa", {"y": 330}, {"y": 0, "duration": 1.9, "ease": "power2.out"}, 0) + FT(f".{p}-ry", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 26, "duration": d, "ease": "none"}, 0) + FT(f".{p}-hu", {"y": 10}, {"y": -18, "duration": d, "ease": "sine.out"}, 0) + AVEJS(f"{p}t", d) + TRINO(p, f"{p}t", "tucan", .5, "n0", .8, 250) + TRINO(p, f"{p}t", "tucan", 1.75, None, .5, 250)
    js += "".join(MOVE(f"{p}v{k}", x0, x0 + 1250, 0, d, y0, y0 - 150, z, z) + VUELA(f"{p}v{k}a", d, .16 + (k % 3) * .02, .03 * k) for k, (b, x0, y0, z) in enumerate(ban))
    _CANTOS.extend((round(ST[p] + t, 3), b, .5, x) for t, b, x in ((.15, "loro", -.5), (.9, "tangara", .4), (1.2, "jilguero", .1), (1.5, "guacamayo", -.3), (2.05, "tangara", .5), (2.3, "loro", 0)))
    return wrap(p, s, js)
# =========================================================== ESCENAS 35–49 · minihistoria del viejo que silbaba, pregunta y tarjeta final
# ---------------------------------------------------------------- 35 · tarjeta MINIHISTORIA
def s35():
    p = "s35"; d = DUR[p]
    s = PUEBLO(p, sol=None) + DARK(.5, "#2a1008") + BADGE(p, 540, 520, .34) + scrim(p, 780, 1260, .6, "#2a1008")
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1074, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + DOSJS(p, d, 10, (0, 1, 2)) + FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04) + VIENTO(f".{p}-avh", d, .5)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 36 · en un pueblo junto a la selva
def s36():
    p = "s36"; d = DUR[p]
    s = PUEBLO(p) + scrim(p, 790, 1080, .46, "#3a180c") + MARCOH(p, "sv_mini", 5, top=False, left=False, s=.8)
    js = CAM(p, 1.0, 1.1, 0, 40, 0, 0) + DOSJS(p, d, 14, (0, 1, 2)) + VIENTO(f".{p}-avh", d, .6) + MARJS(p, d, left=False)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · un viejo silbaba cada mañana en su ventana
def s37():
    p = "s37"; d = DUR[p]; t = T(p, 14, 11, -.02)
    s = FUERA(p, viejo=VIEJO(f"{p}v", p, 520, 1660, 1.72, boca="silba", ojo="calm")) + notasv(p, "tangara", 690, 1250, 1.5, "n0") + notasv(p, "tucan", 690, 1230, 1.4, "n1") + scrim(p, 790, 1040, .42, "#3a180c")
    js = CAM(p, 1.12, 1.0, 0, 0, 0, 0, "power2.out") + DOSJS(p, d, 8, (0, 1, 2)) + BLINK(f"{p}v", (.4, 1.9)) + FT(f"#{p}v-head", {"rotation": 0, "svgOrigin": "0 -170"}, {"rotation": -7, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": 3}, .5) + SILBA(p, "tangara", t, "n0", 1.0, .5) + SILBA(p, "tucan", 2.56, "n1", 1.0, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 38 · de niño fue el mejor con la resortera (tarros que caen uno tras otro)
def s38():
    p = "s38"; d = DUR[p]; z = 2.2; ex, ey = 250, 1800; hx, hy = ex + z * 108, ey - z * 194; tr = T(p, 15, 7, -.1); ts = (.42, round(tr, 3), round(min(d - .55, tr + .62), 3))
    s = PUEBLO(p, "sv_ayer", None, casas=((560, 1610, .8, 0), (900, 1600, .9, 3))) + scrim(p, 790, 1080, .5, "#2a1a08") + '<path d="M690 1560 V1840 M1000 1550 V1840" stroke="#5a3c20" stroke-width="34" stroke-linecap="round"/><path d="M620 1590 H1120" stroke="#7a5430" stroke-width="40" stroke-linecap="round"/><path d="M620 1580 H1120" stroke="#a87c4a" stroke-width="8" stroke-linecap="round"/>'
    s += "".join(f'<g transform="translate({x},1570)"><g class="{p}-ta{k}"><rect x="-38" y="-108" width="76" height="108" rx="8" fill="{c}"/><rect x="-38" y="-78" width="76" height="46" fill="#f0dca8"/><ellipse cy="-108" rx="38" ry="11" fill="#e8e0c8"/><ellipse cy="-108" rx="28" ry="7" fill="#6a5a40"/></g></g>' for k, (x, c) in enumerate(((730, "#a85a3a"), (870, "#7a7a4a"), (1000, "#9a4a3a"))))
    s += ETSA(f"{p}a", p, ex, ey, z, face="side", quien="nino", ojo="firme", boca="risa") + f'<g class="{p}-re">{RESORT(hx + 10, hy + 6, 1.05)}</g>' + "".join(f'<circle class="{p}-pi{k}" cx="0" cy="0" r="13" fill="#4a3a28" opacity="0"/>' for k in range(3)) + "".join(estrella_g(p, x, 1510, f"im{k}") for k, x in enumerate((730, 870, 1000)))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + DOSJS(p, d, 8, (0, 1, 2)) + SET(f"#{p}a-aR", {"rotation": -92, "svgOrigin": "0 0"}, 0) + FT(f"#{p}a-aL", {"rotation": -58, "svgOrigin": "0 0"}, {"rotation": -80, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": 5}, .1) + BLINK(f"{p}a", (.9,))
    for k, t in enumerate(ts):
        x = (730, 870, 1000)[k]; js += FT(f".{p}-pi{k}", {"x": hx + 20, "y": hy - 170, "opacity": 0}, {"x": x, "y": 1510, "opacity": 1, "duration": .13, "ease": "none"}, round(t - .13, 3)) + TO(f".{p}-pi{k}", {"opacity": 0, "duration": .04}, t) + FT(f".{p}-ta{k}", {"x": 0, "y": 0, "rotation": 0, "svgOrigin": "0 -54"}, {"x": 90 + 20 * k, "rotation": 260, "duration": .5, "ease": "power1.out"}, t) + TO(f".{p}-ta{k}", {"y": 420, "duration": .5, "ease": "power2.in"}, round(t + .02, 3)) + FT(f".{p}-im{k}", {"opacity": 0, "scale": .3, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1, "duration": .1, "yoyo": True, "repeat": 1}, t)
    _GOLPES.extend((round(ST[p] + t, 3), "tarro") for t in ts)
    return wrap(p, s, js)
_GOLPES = []
def estrella_g(p, x, y, cls): return f'<g transform="translate({x},{y})"><g class="{p}-{cls}" opacity="0"><path d="M0 -70 L14 -20 L64 -34 L26 6 L58 50 L10 30 L-14 72 L-20 24 L-68 30 L-30 0 L-60 -44 L-14 -22Z" fill="#fff0b0"/></g></g>'

# ---------------------------------------------------------------- 39 · tan bueno… que en su calle ya no cantaba nadie (el cable se vacía)
def s39():
    p = "s39"; d = DUR[p]; av = (("jilguero", 180, 1.2, 1), ("tangara", 370, 1.25, 1), ("loro", 560, 1.1, -1), ("gallito", 745, 1.1, -1), ("paloma", 920, 1.15, -1)); y0 = lambda x: 700 + 46 * math.sin((x + 40) / 1160 * math.pi)
    s = PUEBLO(p, "sv_ayer", None, casas=((170, 1640, 1.35, 0), (560, 1620, 1.15, 2), (930, 1640, 1.35, 3)), sol=None) + '<path d="M40 1640 V600 M1050 1640 V600" stroke="#4a3420" stroke-width="26"/><path d="M-10 690 H92 M1000 690 H1100" stroke="#4a3420" stroke-width="18"/>' + f'<path d="M-60 {y0(0) - 20:.0f} Q540 800 1140 {y0(0) - 20:.0f}" stroke="#2a1c10" stroke-width="7" fill="none"/>' + scrim(p, 800, 1080, .5, "#2a1a08") + scrim(p + "b", 230, 480, .34, "#2a1a08")
    yc = lambda x: (lambda t_: (1 - t_) ** 2 * (y0(0) - 20) + 2 * t_ * (1 - t_) * 800 + t_ ** 2 * (y0(0) - 20))((x + 60) / 1200)
    s += "".join(f'<g class="{p}-av{k}">{AVE(f"{p}a{k}", b, x, round(yc(x)), z, f)}</g>{pluma_c(x, 0, 1.0, 14 * (-1) ** k, b, f"{p}-p{k}")}' for k, (b, x, z, f) in enumerate(av)) + ETSA(f"{p}n", p, 540, 1860, 1.5, face="back", quien="nino") + f'<g class="{p}-re">{RESORT(540 + 62 * 1.5, 1860 - 230, .62, 20)}</g>'
    html, css, jn = TITLE_ONE(p, "SILENCIO", 292, 170, "#f6e6c0", T(p, 15, 14, -.05), d - .47)
    ts = (.3, .72, round(T(p, 15, 10, .05), 3), round(T(p, 15, 13, -.05), 3), round(T(p, 15, 15), 3)); js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + DOSJS(p, d, 8, (0, 1, 2)) + SET(f"#{p}n-aR", {"rotation": -30, "svgOrigin": "0 0"}, 0) + jn
    for k, t in enumerate(ts):
        b, x, z, f = av[k]; js += AVEJS(f"{p}a{k}", t, .07 * k) + TO(f".{p}-av{k}", {"opacity": 0, "duration": .14, "ease": "none"}, t) + CAEPL(f".{p}-p{k}", t, max(.7, d - t), round(yc(x)) - 90, round(yc(x)) + 560, 36, 40, 2)
        if k < 4: _CANTOS.append((round(ST[p] + max(0, t - .3), 3), b, .5, round((x - 540) / 700, 2)))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 40 · no podía devolverlos (la misma resortera, años después)
def s40():
    p = "s40"; d = DUR[p]; a, b = MANOP(f"{p}m", 500, 1540, 1.55, sk=PIELV, sk2=PIELV2, tela=CAMV, vieja=True)
    s = DENTRO(p, arbol=None) + DARK(.5, "#1c0a06") + glowc(p, 520, 1400, 560, "#ffb45a", .5, 7, "bg") + scrim(p, 800, 1080, .4, "#1c0a06") + a + f'<g class="{p}-re">{RESORT(470, 1480, 1.6, -64, vieja=True)}</g>' + b
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + PULSE(f".{p}-bg", d, .6, .7) + FT(f".{p}-re", {"y": -8}, {"y": 8, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0) + FT(f"#{p}m", {"y": -5}, {"y": 6, "duration": .7, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · pero se acordaba de cada canto (cierra los ojos y ahí están)
def s41():
    p = "s41"; d = DUR[p]; lz = (("jilguero", 170, 640, 1.1, 1), ("loro", 420, 500, 1.15, 1), ("gallito", 700, 540, 1.1, -1), ("tangara", 930, 690, 1.3, -1), ("tucan", 890, 1530, 1.15, -1))
    s = DENTRO(p, arbol=None) + DARK(.62, "#1c0a06") + glowc(p, 480, 1400, 760, "#ffb45a", .5, 7, "bg") + "".join(LUZAVE(f"{p}l{k}", p, b, x, y, z, f, f"lu{k}") + notasv(p, b, x + f * 60, y - 230, 1.1, f"n{k}", dir=f) for k, (b, x, y, z, f) in enumerate(lz)) + VIEJO(f"{p}v", p, 420, 2010, 2.55, ojo="cerr", boca="risa") + scrim(p, 800, 1080, .42, "#1c0a06")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + PULSE(f".{p}-bg", d, .6, .8) + FT(f"#{p}v-head", {"rotation": 2, "svgOrigin": "0 -170"}, {"rotation": -5, "duration": 1.3, "ease": "sine.inOut"}, .1)
    for k, (b, *_) in enumerate(lz): t = round(.2 + k * .3, 3); js += FT(f".{p}-lu{k}", {"opacity": 0, "y": 18}, {"opacity": .92, "y": 0, "duration": .35, "ease": "sine.out"}, t) + CANTAV(p, b, round(t + .1, 3), f"n{k}", .5, out=False); _CANTOS.append((round(ST[p] + t + .1, 3), b, .28, 0))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · así que silbaba uno. Y después otro
def s42():
    p = "s42"; d = DUR[p]; ta, tb = T(p, 17, 3, .26), T(p, 17, 6, .14)
    s = FUERA(p, viejo=VIEJO(f"{p}v", p, 470, 1660, 1.72, boca="silba", ojo="calm"), detras=RAMAG(-40, 560, 420, 640, 36, "sv_mini", 6, brom=False)) + LUZAVE(f"{p}l0", p, "tangara", 300, 622, 1.35, 1, "lu0") + LUZAVE(f"{p}l1", p, "tucan", 820, 1636, 1.0, -1, "lu1") + notasv(p, "tangara", 640, 1250, 1.5, "n0") + notasv(p, "tucan", 640, 1250, 1.5, "n1") + scrim(p, 790, 1040, .42, "#3a180c")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + DOSJS(p, d, 8, (0, 1, 2)) + BLINK(f"{p}v", (1.25,)) + SILBA(p, "tangara", ta, "n0", 1.0, .45) + SILBA(p, "tucan", tb, "n1", 1.0, .45) + "".join(FT(f"#{p}v-head", {"rotation": 0, "svgOrigin": "0 -170"}, {"rotation": -8, "duration": .4, "ease": "sine.inOut", "yoyo": True, "repeat": 1, "immediateRender": q == 0}, t) for q, t in enumerate((ta, tb))) + FT(f".{p}-lu0", {"opacity": 0}, {"opacity": .95, "duration": .25}, round(ta + .1, 3)) + TO(f".{p}-lu0", {"opacity": 0, "duration": .45}, round(tb - .05, 3)) + FT(f".{p}-lu1", {"opacity": 0}, {"opacity": .95, "duration": .22}, round(tb + .06, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · años, frente a un árbol vacío (hojas, flor amarilla, ramas peladas, hojas otra vez)
def s43():
    p = "s43"; d = DUR[p]; ar = (720, 1640, 1.12); est = (("#4f7a34", "#86b04a", 1), ("#e0a81e", "#ffdc4a", 1), ("#000000", "#000000", 0), ("#4f7a34", "#86b04a", 1)); q = (d - .5) / 3
    fu = "".join(f'<g class="{p}-e{k}">{ARBOLV(p, *ar, hojas=h, cols=(a, b), cls=f"av{k}")}</g>' for k, (a, b, h) in enumerate(est)); dia = "".join(f'<rect class="{p}-no{k}" x="370" y="460" width="640" height="1110" fill="#1a1238" opacity="0"/>' for k in range(3))
    s = DENTRO(p, arbol=None, fuera=fu + dia, sol=None) + VIEJO(f"{p}v", p, 250, 1990, 2.05, boca="silba") + scrim(p, 800, 1080, .46, "#2a1008")
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + DOSJS(p, d, 8, (0, 1, 2)) + "".join(FT(f".{p}-e{k}", {"opacity": 0}, {"opacity": 1, "duration": .22, "ease": "none"}, round(.12 + k * q, 3)) + TO(f".{p}-e{k - 1}", {"opacity": 0, "duration": .22, "ease": "none"}, round(.16 + k * q, 3)) + FT(f".{p}-no{k - 1}", {"opacity": 0}, {"opacity": .5, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, round(k * q - .15, 3)) for k in range(1, 4)) + BLINK(f"{p}v", (.7, 1.8)) + FT(f"#{p}v-head", {"rotation": 0, "svgOrigin": "0 -170"}, {"rotation": 5, "duration": d - .3, "ease": "sine.inOut"}, .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 44 · hasta que una mañana… (la ventana se abre)
def s44():
    p = "s44"; d = DUR[p]
    s = DENTRO(p, "sv_alba", arbol=(720, 1640, 1.12), sol=(860, 660, 70)) + f'<g class="{p}-os">{DARK(.55, "#140806")}</g>'
    hoja = lambda x, k: f'<g transform="translate({x},470)"><g class="{p}-h{k}"><rect x="{0 if k == 0 else -310}" y="0" width="310" height="1090" fill="#3f706c"/>' + "".join(f'<path d="M{(24 if k == 0 else -286)} {50 + q * 74} h262" stroke="#6aa49c" stroke-width="10"/><path d="M{(24 if k == 0 else -286)} {64 + q * 74} h262" stroke="#244644" stroke-width="10"/>' for q in range(14)) + f'<rect x="{0 if k == 0 else -310}" y="0" width="310" height="1090" fill="none" stroke="#244644" stroke-width="16"/></g></g>'
    s += hoja(380, 0) + hoja(1000, 1) + VIEJO(f"{p}v", p, 230, 1990, 2.05, ojo="calm") + scrim(p, 800, 1080, .46, "#1c1410")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + "".join(FT(f".{p}-h{k}", {"scaleX": 1, "svgOrigin": "0 0"}, {"scaleX": .1, "duration": .75, "ease": "power2.inOut"}, .12) for k in range(2)) + FT(f".{p}-os", {"opacity": 1}, {"opacity": 0, "duration": .8, "ease": "power1.inOut"}, .2) + FT(f".{p}-lp", {"opacity": 0}, {"opacity": 1, "duration": .8}, .3) + BLINK(f"{p}v", (1.1,)) + DOSJS(p, d, 6, (0, 1, 2))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 45 · …desde el árbol… (algo se mueve entre las hojas)
def s45():
    p = "s45"; d = DUR[p]; t = T(p, 18, 6, .06)
    s = defs(p, "sv_alba") + sky(p) + DOSEL(p, "sv_alba", 1300, 4, (190, 560, 80), layers=(0, 1, 2), step=150) + ARBOLV(p, 640, 2080, 1.95, hojas=1) + f'<g class="{p}-as" opacity="0">{AVE(f"{p}b", "tangara", 330, 1410, 1.7, -1)}</g><g class="{p}-hj">' + "".join(copaj(x, y, w, h, c, "#a4cc62", 90 + k, 7) for k, (x, y, w, h, c) in enumerate(((330, 1430, 440, 260, "#5f8f3c"), (590, 1470, 380, 210, "#55843a")))) + '</g>' + scrim(p, 790, 1080, .46, "#12301c")
    js = CAM(p, 1.0, 1.14, 0, 36, 0, -20, "power1.in") + DOSJS(p, d, 8, (0, 1, 2)) + VIENTO(f".{p}-avh", d, .6) + FT(f".{p}-as", {"y": 150}, {"y": 0, "duration": .4, "ease": "back.out(1.3)"}, t) + SET(f".{p}-as", {"opacity": 1}, t) + "".join(FT(f".{p}-hj", {"x": 0, "rotation": 0, "svgOrigin": "400 1360"}, {"x": 10, "rotation": 1.6, "duration": .08, "ease": "sine.inOut", "yoyo": True, "repeat": 3, "immediateRender": q == 0}, tt) for q, tt in enumerate((.22, round(max(.62, t - .1), 3)))) + LEAVESF(p, d)
    return wrap(p, s.replace(f'<g class="{p}-hj">', HOJF(p) + f'<g class="{p}-hj">'), js)
def HOJF(p, n=7): r = R(6); return "".join(f'<path class="{p}-hf{k}" d="M0 0 q14 -16 32 0 q-18 14 -32 0Z" fill="{"#a4cc62" if k % 2 else "#6f9f44"}" transform="translate(0,0)" opacity="0"/>' for k in range(n))
def LEAVESF(p, d, n=7, x0=330, y0=1330):
    r = R(9); return "".join(FT(f".{p}-hf{k}", {"x": x0 + r.randint(-160, 190), "y": y0 + r.randint(-60, 60), "rotation": r.randint(-90, 90), "opacity": 1}, {"x": x0 + r.randint(-240, 260), "y": 1900, "rotation": r.randint(100, 300), "duration": max(.6, d - .3 - .06 * k), "ease": "sine.in"}, round(.25 + .06 * k, 3)) for k in range(n))

# ---------------------------------------------------------------- 46 · …alguien le contestó (la misma frase, desde la rama)
def s46():
    p = "s46"; d = DUR[p]; t = T(p, 18, 7, -.12); t2 = round(90.33 - ST[p], 3)      # la segunda frase cae en el hueco de la voz, después de «contestó»
    s = DENTRO(p, "sv_alba", arbol=(860, 1700, 1.55), sol=None) + RAMAG(1010, 800, 560, 772, 34, "sv_alba", 7, brom=False) + glowc(p, 760, 640, 330, "#8fd6ff", .6, 7, "bg") + AVE(f"{p}b", "tangara", 780, 790, 1.55, -1) + notasv(p, "tangara", 690, 480, 1.4, "n0", dir=-1) + notasv(p, "tangara", 520, 330, 1.5, "n1", dir=-1) + VIEJO(f"{p}v", p, 260, 1990, 2.2, ojo="wow", boca="risa", look=3, ly=-3) + LAGR(p, 346, 1520, 1.3, "lg") + scrim(p, 806, 1080, .46, "#12201c")
    js = CAM(p, 1.0, 1.07, 0, 0, 0, 0) + DOSJS(p, d, 6, (0, 1, 2)) + AVEJS(f"{p}b", d, 0, 5) + PULSE(f".{p}-bg", d, .5, .8) + TRINO(p, f"{p}b", "tangara", t, "n0", .6, 780, .6, out=False) + TRINO(p, f"{p}b", "tangara", t2, "n1", 1.5, 780, .6, out=False) + FT(f"#{p}v-head", {"rotation": 4, "svgOrigin": "0 -170"}, {"rotation": -10, "duration": .4, "ease": "power2.out"}, round(t + .1, 3)) + FT(f".{p}-lg", {"opacity": 0, "y": -20}, {"opacity": 1, "y": 0, "duration": .3}, round(t + .5, 3)) + TO(f".{p}-lg", {"y": 70, "duration": .5, "ease": "sine.in"}, round(t + .8, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 47 · de lo que rompiste… (la resortera colgada; un pájaro se le posa encima)
def s47():
    p = "s47"; d = DUR[p]
    s = DENTRO(p, "sv_alba", arbol=(860, 1700, 1.3), sol=(560, 620, 60)) + glowc(p, 700, 1400, 520, "#ffd98a", .4, 7, "bg") + f'<g transform="translate(610,1532) rotate(78)">{RESORT(0, 0, 1.75, vieja=True)}</g>' + f'<g class="{p}-pl">{pluma_c(300, 1430, 2.0, 24, "tangara", glow=True)}</g>' + scrim(p, 800, 1080, .46, "#12201c")
    js = CAM(p, 1.0, 1.1, 0, -30, 0, -20) + DOSJS(p, d, 6, (0, 1, 2)) + VIENTO(f".{p}-avh", d, .6) + PULSE(f".{p}-bg", d, .6, .7) + FT(f".{p}-pl", {"y": -520, "x": 70, "rotation": 30, "svgOrigin": "300 1430"}, {"y": 0, "x": 0, "rotation": 0, "duration": d - .25, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 48 · ¿qué puedes devolver todavía? (la pluma sube y vuelve a ser pájaro)
def s48():
    p = "s48"; d = DUR[p]; t = .95; a, b = MANOP(f"{p}m", 470, 1690, 1.35)
    s = defs(p, "sv_alba") + sky(p) + DOSEL(p, "sv_alba", 1180, 91, None, layers=(0, 1, 2), step=130) + glowc(p, 540, 1340, 640, "#fff0b0", .8, 7, "bg") + a + f'<g class="{p}-pl">{pluma_c(480, 1540, 2.2, 10, "tangara", glow=True)}</g>' + b + f'<g class="{p}-vv" opacity="0">{MV(f"{p}v", AVEF(f"{p}va", "tangara"))}</g>' + "".join(sparkle(p, x, y, z, "spk") for x, y, z in ((330, 1240, 1.3), (760, 1200, 1.6), (400, 1120, 1.0), (700, 1420, 1.1))) + scrim(p + "b", 800, 1070, .46, "#0a3038")
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + DOSJS(p, d, 10, (0, 1, 2)) + FT(f".{p}-pl", {"y": 0, "opacity": 1}, {"y": -230, "duration": t, "ease": "sine.in"}, 0) + TO(f".{p}-pl", {"opacity": 0, "duration": .18}, round(t - .1, 3)) + FT(f".{p}-vv", {"opacity": 0}, {"opacity": 1, "duration": .16}, round(t - .08, 3)) + MOVE(f"{p}v", 480, 560, round(t - .1, 3), d, 1330, 620, .7, 1.9, "power1.out") + ALETEA(f"{p}va", d, .14) + PULSE(f".{p}-bg", d, .6, .6) + FT(f".{p}-spk", {"opacity": 0, "scale": .3, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1, "duration": .3, "stagger": .1, "yoyo": True, "repeat": 1}, t)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 49 · tarjeta final (una rama vacía a la que alguien vuelve)
def s49():
    p = "s49"; d = DUR[p]; tl = 1.75
    s = defs(p, "sv_noche") + sky(p) + stars(p, 5, 60, 900) + DOSEL(p, "sv_noche", 1430, 95, None, layers=(0, 1, 2), step=130) + DARK(.15, "#050a16") + glowc(p, 560, 1600, 330, "#8fd6ff", .5, 8, "bg") + RAMAG(-50, 1760, 1130, 1700, 54, "sv_noche", 12) + BADGE(p, 540, 654, .36)
    s += f'<g class="{p}-vu">{MV(f"{p}v", AVEV(f"{p}va", "tangara", flip=-1))}</g><g class="{p}-po" opacity="0"><g class="{p}-pr">{AVE(f"{p}b", "tangara", 560, 1728, 1.5, -1)}</g></g>' + notasv(p, "tangara", 470, 1460, 1.2, "n0", dir=-1)
    html = (f'<div id="{p}-top"><span>¿QUÉ PUEDES DEVOLVER?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 56, "#9fdcff") + TITLE_CSS(f"#{p}-name", 1110, 92) + f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + DOSJS(p, d, 8, (0, 1, 2)) + PULSE(f".{p}-bg", d, .45, .9) + MOVE(f"{p}v", 1200, 590, .6, tl, 1360, 1600, 1.3, 1.3, "sine.out") + VUELA(f"{p}va", tl, .1) + TO(f".{p}-vu", {"opacity": 0, "duration": .04}, tl) + FT(f".{p}-po", {"opacity": 0}, {"opacity": 1, "duration": .04}, tl) + FT(f".{p}-pr", {"y": -14}, {"y": 0, "duration": .25, "ease": "back.out(2)"}, tl) + AVEJS(f"{p}b", d) + TRINO(p, f"{p}b", "tangara", 2.35, "n0", 1.2, 560, 1.0)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .85, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .9, "ease": "power2.out"}, .2) + FT(f"#{p}-top", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, .7) + FT(f"#{p}-name", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .8, "ease": "power2.out"}, .9) + TO(f"#{p}-black", {"opacity": 1, "duration": 2.0, "ease": "power1.in"}, round(d - 2.0, 3))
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
os.makedirs("compositions", exist_ok=True)
for sid, f in MAKERS.items(): write(f"compositions/{sid}.html", f())
write("compositions/captions.html", make_captions())
if "--audio" in sys.argv or not os.path.exists("assets/audio/bed.wav"):      # después de las escenas (ep. 27): los cantos dibujados le dicen al audio cuándo sonar
    import audio
    audio.CANTOS, audio.SILBOS, audio.GOLPES, audio.CANTO = sorted(_CANTOS), sorted(_SILBOS), sorted(_GOLPES), CANTO; audio.make(starts, D, END, ST, DUR, SCENE_DEF)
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
      #vig {{ position:absolute; inset:0; z-index:140; pointer-events:none; background:radial-gradient(ellipse at 50% 52%, rgba(0,0,0,0) 48%, rgba(0,0,0,.55) 100%); }}
      #grain {{ position:absolute; left:-80px; top:-80px; width:1240px; height:2080px; z-index:141; pointer-events:none; opacity:.09; mix-blend-mode:overlay; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920">
{hosts}      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{END}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:150"></div>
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
if not _lint.capas("index.html"): sys.exit(2)
json.dump({"starts": starts, "durs": D, "end": END, "scenes": {k: [ST[k], DUR[k]] for k in ST}}, open("tools/timing.json", "w"), indent=1)
print("OK end=", END, "scenes=", len(ST))



