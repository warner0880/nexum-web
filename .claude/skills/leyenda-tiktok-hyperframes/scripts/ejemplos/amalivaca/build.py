#!/usr/bin/env python3
"""Genera index.html y compositions/*.html de 'Amalivaca' (9:16, episodio 22, décimo de Venezuela, registro NO TERROR: ~95 s, con minihistoria; se renderiza en FHD 1080x1920 con tools/render.sh). """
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
END = round(starts[-1] + D[-1] + 4.8, 2)     # cola de 4,8 s: la voz termina en 90,41 s → el vídeo dura 95,21 s
def at(l, f=0.0): return starts[l] + D[l] * f


# ------------------------------------------------------------ escenas: (id, línea, fracción)
def W(l, k): return round(WORDS[l][k][1] / D[l], 4)          # fracción de la línea l donde arranca la palabra k
def F(l, k, off=0.0): return round((WORDS[l][k][1] + off) / D[l], 4)   # ... con un desfase en segundos
def AFT(l, off): return round(1 + off / D[l], 4)                 # fracción de la línea l que cae 'off' s después de que termina
def wk(l, w): return next(k for k, x in enumerate(LINES[l].split()) if x.lower().strip('.,…¿?:;').startswith(w))   # índice de la palabra que empieza por w (primera coincidencia)
SCENE_DEF = [("s01",0,0),("s02",0,W(0,6)),("s03",0,W(0,12)),                       # gancho: la roca del Orinoco · un sol y una luna dibujados · tan alto que nadie alcanza
             ("s04",1,0),("s05",1,W(1,7)),                                                # los tamanacos contaban · llegó en canoa
             ("s06",2,0),("s07",2,W(2,4)),("s08",2,W(2,9)),("s09",2,W(2,17)),             # una vez · el agua lo cubrió todo · un hombre y una mujer · en la cima de un monte
             ("s10",3,0),("s11",3,W(3,4)),("s12",3,W(3,6)),("s13",3,W(3,11)),             # apareció una canoa · Amalivaca · el padre de los tamanacos · su hermano Vochi
             ("s14",4,0),("s15",4,W(4,4)),("s16",4,W(4,8)),                               # entre las cumbres · dibujó en la roca · el sol y la luna
             ("s17",5,0),("s18",5,W(5,4)),("s19",5,W(5,9)),                               # bajó el agua · la pareja lanzó hacia atrás · los frutos del moriche
             ("s20",6,0),("s21",6,W(6,6)),                                                # de cada semilla se levantó alguien · la tierra volvió a tener gente
             ("s22",7,0),("s23",7,W(7,5)),("s24",7,W(7,11)),("s25",7,W(7,18)),            # los hermanos quisieron · el Orinoco en dos direcciones · que nadie se cansara · no pudieron
             ("s26",8,0),("s27",8,W(8,4)),("s28",8,W(8,7)),("s29",8,W(8,11)),("s30",8,W(8,14)),("s31",8,W(8,19)),   # al irse · nadie moriría · cambiar de piel · una anciana dudó · por esa duda · todos morimos
             ("s32",9,0),("s33",9,W(9,10)),                                               # la lengua ya no se habla · la roca sigue contando
             ("s34",10,0),("s35",10,W(10,5)),("s36",10,W(10,9)),                          # MINIHISTORIA · comía moriche mientras remaba · lanzaba las semillas hacia atrás
             ("s37",11,0),("s38",11,W(11,8)),                                             # se reían · «No son para mí»
             ("s39",12,0),("s40",12,W(12,4)),("s41",12,W(12,11)),                         # años después · el río se metió en las casas · huyeron en canoas
             ("s42",13,0),("s43",13,W(13,9)),                                             # las palmas asoman una tras otra · el camino al cerro
             ("s44",14,0),("s45",14,W(14,7)),                                             # la última canoa · lanzando semillas hacia atrás
             ("s46",15,0),                                                                # ¿qué estás sembrando…?
             ("s47",16,0)]                                                                # cierre: Sígueme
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
# =========================================================== ESCENAS 1–13 · el gancho, los tamanacos, el diluvio y la canoa de Amalivaca
# ---------------------------------------------------------------- 1 · una roca del Orinoco (amanecer)
def s01():
    p = "s01"; d = DUR[p]
    s = BG_ORI(p, "ori_alba", 1, 1140, sun_xy=(170, 800, 78), domes=((250, 420, 250),), birds_n=5)
    s += roca(p, 640, 1500, 860, 1130, "ori_alba", gs=.98, glow=.35) + AGUA(p, 1480, "ori_alba", amp=10)
    s += MV(f"{p}k", curiara(f"{p}c", p, TAM(f"{p}t", p, 20, 62, .95, "side", tint=None), 250, "dawn", canalete(f"{p}pd", 88, -130, .72, 12))) + ESTELA(p, 300, 1640, 340)
    js = CAMAT(p, 590, 760, 1.0, 1.2, 590, 760, 540, 600) + ORIJS(p, d) + AGUAJS(p, d) + BIRDJS(p, d, 5) + GLOWPULSE(f".{p}-gw", d, .22, .5, 1.1)
    js += MOVE(f"{p}k", 190, 300, 0, d, 1620, 1612, .8, .8) + ROCK(f"{p}c", d) + REMAR(f"{p}pd", d, -14, 20, 1.2) + BOGA(f"{p}t", d, -60, -36, 1.2) + FT(f".{p}-es", {"x": -60}, {"x": 50, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)

def _MURO(p, pal="ori_alba", sun=(330, 1350), lun=(770, 1430), gs=1.5, hid=False, glow=.4):
    """la roca de cerca: llena la pantalla, con el sol y la luna bajo la franja de subtítulos"""
    x, y, w, h = 540, 2440, 1560, 2350
    return defs(p, pal) + f'<rect width="1080" height="1920" fill="{ORI[pal]["rock"][1]}"/>' + roca(p, x, y, w, h, pal, True, gs, "rk", 6, hid, glow, False, ((sun[0] - x) / w, (y - sun[1]) / h), ((lun[0] - x) / w, (y - lun[1]) / h))

# ---------------------------------------------------------------- 2 · un sol y una luna dibujados (de cerca) · ¿QUIÉN LOS DIBUJÓ?
def s02():
    p = "s02"; d = DUR[p]
    s = _MURO(p) + scrim(p, 740, 1130, .45, "#1c1626") + glowc(p, 0, 1300, 620, "#ffe0b0", .3, 5, "sw")
    html, css = TITLE2(p, "¿QUIÉN LOS", "DIBUJÓ?", 292, 146, "#f6f1de", "#ffcf6e")
    js = CAMAT(p, 540, 1380, 1.0, 1.14, 540, 1380) + GLOWPULSE(f".{p}-gw", d, .3, .7, .9) + FT(f".{p}-sw", {"x": -200}, {"x": 1300, "duration": d, "ease": "sine.inOut"}, 0) + TIN(f"#{p}-t", .12, d - .75)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 3 · tan alto… que nadie alcanza a tocarlos (la cámara sube desde la gente hasta los dibujos)
def s03():
    p = "s03"; d = DUR[p]; tq = T(p, 0, 14, -.1)
    s = BG_ORI(p, "ori_alba", 3, 1240, sun_xy=(150, 900, 70), domes=((200, 380, 230),)) + roca(p, 580, 1640, 900, 1330, "ori_alba", gs=1.05, glow=.4)
    s += f'<g>{boulder(420, 1712, 1.5, "#4a4456", "#9a8a94")}{boulder(700, 1716, 1.3, "#3e3a4a", "#8a7c8a")}</g>' + AGUA(p, 1690, "ori_alba", amp=10)
    s += TAM(f"{p}a", p, 380, 1650, .82, "back", tint="dawn") + TNI(f"{p}b", p, 500, 1660, 1.0, tint="dawn", face="back") + TAW(f"{p}c", p, 650, 1668, .78, "back", tint="dawn", k=1)
    js = CAMAT(p, 520, 1560, 1.6, 1.42, 560, 690, 540, 600, .0, d, "power2.inOut") + ORIJS(p, d) + AGUAJS(p, d) + GLOWPULSE(f".{p}-gw", d, .3, .65, 1.0)
    for i, a, b in ((f"{p}a", -150, 1), (f"{p}b", -160, 1), (f"{p}c", -146, 1)):
        js += FT(f"#{i}-aR", {"rotation": -8, "svgOrigin": "0 0"}, {"rotation": a, "duration": .5, "ease": "back.out(1.6)"}, .15) + FT(f"#{i}", {"y": 0}, {"y": -16, "duration": .32, "ease": "sine.inOut", "yoyo": True, "repeat": 7}, .4)
    js += FT(f"#{p}a-aL", {"rotation": 8, "svgOrigin": "0 0"}, {"rotation": 150, "duration": .5, "ease": "back.out(1.6)"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 4 · los tamanacos contaban quién los dejó ahí (el anciano junto al fuego señala la roca)
def s04():
    p = "s04"; d = DUR[p]
    s = BG_ORI(p, "ori_ocaso", 4, 1130, sun_xy=(230, 820, 70), domes=((180, 380, 230),)) + roca(p, 800, 1200, 400, 620, "ori_ocaso", gs=.46, glow=.6) + AGUA(p, 1206, "ori_ocaso", "ag0", amp=5, k=2, h=300)
    s += PLAYA(p, 1420, "ori_ocaso", 4, 0) + glowc(p, 560, 1640, 520, "#ff9a3a", .5, 3, "fg2")
    s += TAM(f"{p}e", p, 300, 1660, 1.35, "front", "calm", old=True, k=1) + TAW(f"{p}b", p, 850, 1700, 1.2, "front", "calm", k=0, tint="dusk", flip=-1) + TNI(f"{p}n", p, 700, 1740, 1.5, tint="dusk", state="surprised")
    s += fogata(f"{p}f", p, 530, 1730, 1.0) + brasas(p, 8, 4, 430, 640, 1480, 1700)
    html, css, jn = NOMBRE(p, "LOS TAMANACOS", 292, 128, "#ffd98a", .15, d - .55)
    js = CAM(p, 1.0, 1.1, 0, -20, 0, -10) + ORIJS(p, d) + FLAMES(f"{p}f", d) + FLK(f".{p}-fg2", d, .35, .6, .13, 3) + EMBERS(p, d) + GLOWPULSE(f".{p}-gw", d, .3, .8, .8) + jn
    js += VIVO(f"{p}e", d) + VIVO(f"{p}b", d, 1.4, 2.6, (1.2,)) + VIVO(f"{p}n", d, 1.8, 2.2, (.7, 2.1)) + TALK(f"{p}e", d) + FT(f"#{p}e-aR", {"rotation": -6, "svgOrigin": "0 0"}, {"rotation": -128, "duration": .6, "ease": "back.out(1.4)"}, .35) + SWAY(f".{p}-gr", 1.5, d, "540 1935")
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 5 · y que llegó en canoa (silueta contra el sol)
def s05():
    p = "s05"; d = DUR[p]
    s = BG_ORI(p, "ori_oro", 5, 1240, sun_xy=(600, 1180, 132), domes=((150, 420, 300), (980, 380, 240))) + scrim(p, 740, 1090, .5, "#3a2430")
    s += ESTELA(p, 500, 1490, 560, col="#fff3cc") + AVCAN(f"{p}k", p, "side", "side", tint="sil")
    html, css = TITLE2(p, "LLEGÓ", "EN CANOA", 292, 146, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + ORIJS(p, d) + MOVE(f"{p}k", 400, 560, 0, d, 1470, 1462, 1.12, 1.16) + AVJS(f"{p}k", d) + FT(f".{p}-es", {"x": -80}, {"x": 70, "duration": d, "ease": "none"}, 0) + TIN(f"#{p}-t", .24, d - .46)
    return wrap(p, s, js, html, css)

def _RAYOLUZ(p): return ""

# ---------------------------------------------------------------- 6 · una vez el agua… (lluvia; el río sube hasta las casas)
def s06():
    p = "s06"; d = DUR[p]
    s = BG_ORI(p, "ori_diluvio", 6, 1150, domes=((230, 420, 330), (860, 460, 380)), fog_op=.3) + PLAYA(p, 1360, "ori_diluvio", 6, 0, grass=False)
    s += churuata(p, 300, 1500, 1.15, False) + churuata(p, 780, 1470, .95, False) + PAL_MOR(p, 990, 1560, .95, "ori_diluvio") + PAL_MOR(p, 70, 1600, 1.05, "ori_diluvio", seed=4)
    s += AGUA(p, 1560, "ori_diluvio", amp=22) + rain(p, 6, 110)
    js = CAM(p, 1.04, 1.12, 0, 0, 0, -10) + ORIJS(p, d) + AGUAJS(p, d, amp=90) + FT(f".{p}-ag", {"y": 90}, {"y": -130, "duration": d, "ease": "sine.in"}, 0) + LLUVIA(p, d) + MORJS(p, d, deg=5)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 7 · el agua lo cubrió todo (solo asoman las copas de las palmas y se hunden)
def s07():
    p = "s07"; d = DUR[p]
    s = BG_ORI(p, "ori_diluvio", 7, 1190, domes=((200, 460, 300), (800, 560, 420)), jungle=False, wat=False, fog_op=.3)
    s += AGUA(p, 1180, "ori_diluvio", "ag2", amp=16, k=1, seed=8)
    s += "".join(PAL_MOR(p, x, y, sc, "ori_diluvio", seed=k) for k, (x, y, sc) in enumerate(((170, 1820, .9), (470, 1900, 1.0), (760, 1840, .92), (980, 1930, 1.05))))
    s += churuata(p, 620, 1560, 1.0, False) + AGUA(p, 1420, "ori_diluvio", amp=34, seed=5) + rain(p, 9, 110)
    html, css = TITLE2(p, "EL AGUA LO", "CUBRIÓ TODO", 292, 132, "#f6f1de", "#9fe6dc")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, 0) + ORIJS(p, d) + AGUAJS(p, d, "ag2", 50) + AGUAJS(p, d, amp=100) + FT(f".{p}-ag2", {"y": 30}, {"y": -130, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-ag", {"y": 60}, {"y": -250, "duration": d * .92, "ease": "power1.inOut"}, 0)
    js += LLUVIA(p, d) + MORJS(p, d, deg=6) + TIN(f"#{p}-t", .2, d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 8 · solo un hombre y una mujer se salvaron (abrazados en lo alto, bajo la lluvia)
def s08():
    p = "s08"; d = DUR[p]
    s = BG_ORI(p, "ori_diluvio", 8, 1240, domes=((120, 360, 120), (960, 340, 100)), jungle=False, fog_op=.3) + AGUA(p, 1500, "ori_diluvio", amp=20)
    s += _dome(540, 1980, 1300, 330, "#2c474d", "#8ac0b8")
    s += TAM(f"{p}a", p, 440, 1720, 1.7, "front", "sad", tint="lluvia", k=0) + TAW(f"{p}b", p, 640, 1730, 1.62, "front", "scared", tint="lluvia", k=1) + rain(p, 12, 110)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -30) + ORIJS(p, d) + AGUAJS(p, d, amp=90) + FT(f".{p}-ag", {"y": 40}, {"y": -30, "duration": d, "ease": "sine.inOut"}, 0) + LLUVIA(p, d)
    js += VIVO(f"{p}a", d, 1.6, 1.4, (.7, 1.9)) + VIVO(f"{p}b", d, 2.0, 1.2, (1.1, 2.2)) + ARMS(f"{p}a", 0, -52) + ARMS(f"{p}b", 46, 0) + FT(f"#{p}b-hairb", {"x": 0}, {"x": 16, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .5)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 9 · en la cima de un monte (plano general: un punto en medio del agua)
def s09():
    p = "s09"; d = DUR[p]
    s = BG_ORI(p, "ori_diluvio", 9, 1080, domes=(), jungle=False, fog_op=.34) + glowc(p, 540, 1010, 460, "#e8f4d0", .3, 4, "cl2")
    s += _dome(540, 1440, 460, 190, "#3a5a5e", "#c8ece0") + TAM(f"{p}a", p, 515, 1262, .36, "back", tint="lluvia") + TAW(f"{p}b", p, 565, 1264, .34, "back", tint="lluvia", k=1)
    s += AGUA(p, 1420, "ori_diluvio", amp=14) + rain(p, 15, 80)
    js = CAMAT(p, 540, 1300, 1.75, 1.0, 540, 1300, 540, 1330, 0, None, "power1.out") + ORIJS(p, d) + AGUAJS(p, d, amp=70) + LLUVIA(p, d) + PULSE(f".{p}-cl2", d, .15, .7) + PBREATH(f"{p}a", d, 3, 1.0) + PBREATH(f"{p}b", d, 3, .9)
    js += FT(f"#{p}-rain", {"opacity": .5}, {"opacity": .12, "duration": d, "ease": "power1.in"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 10 · entonces apareció una canoa (sale de la bruma, con la luz detrás)
def s10():
    p = "s10"; d = DUR[p]
    s = BG_ORI(p, "ori_bruma", 10, 1120, sun_xy=(560, 700, 74), domes=((170, 360, 200), (940, 380, 260)), jungle=False, fog_op=.4) + glowc(p, 560, 1180, 520, "#fff4c8", .5, 4, "cl2")
    s += AVCAN(f"{p}k", p, "front", "side", tint="dawn")
    s += "".join(bruma(p, x, y, rx, 90, .7, 30 + k, "br2", "#f0f0d4") for k, (x, y, rx) in enumerate(((300, 1320, 420), (820, 1380, 460), (520, 1260, 380))))
    s += _dome(150, 1990, 760, 420, "#24464a", "#a8d0c0") + TAM(f"{p}a", p, 150, 1650, 1.0, "back", tint="lluvia") + TAW(f"{p}b", p, 290, 1690, .95, "back", tint="lluvia", k=1)
    js = CAM(p, 1.0, 1.1, 0, -10, 0, -10) + ORIJS(p, d) + PULSE(f".{p}-cl2", d, .5, 1.0) + MOVE(f"{p}k", 700, 640, 0, d, 1300, 1390, .5, .92, "power1.inOut") + AVJS(f"{p}k", d)
    js += FT(f"#{p}k-mv", {"opacity": 0}, {"opacity": 1, "duration": .9, "ease": "power1.in"}, .05) + FT(f".{p}-br2", {"opacity": .75, "x": 0}, {"opacity": .12, "x": 130, "duration": d, "ease": "power1.inOut", "stagger": .1}, 0)
    js += VIVO(f"{p}a", d, 1.0, 2.0, ()) + VIVO(f"{p}b", d, 1.2, 1.8, ()) + FT(f"#{p}b-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -140, "duration": .6, "ease": "back.out(1.5)"}, round(T(p, 3, 3, -.1), 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 11 · era Amalivaca (primer plano)
def s11():
    p = "s11"; d = DUR[p]
    s = BG_ORI(p, "ori_bruma", 11, 1180, sun_xy=(880, 720, 66), domes=((180, 420, 300),), jungle=False, fog_op=.35) + glowc(p, 540, 1330, 620, "#ffe08a", .55, 4, "au") + f'<g transform="translate(540,1290)"><g class="{p}-hr">{halo_rayos(p + "h", 200, 18, "#ffe8a0", .5)}</g></g>'
    s += AMA(f"{p}a", p, 540, 2010, 2.6, "front", "calm")
    html, css, jn = NOMBRE(p, "AMALIVACA", 292, 168, "#ffcf6e", .12, d - .5)
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + ORIJS(p, d) + GLOWPULSE(f".{p}-au", d, .35, .65, .8) + ROTJS(f".{p}-hr", d, 14) + VIVO(f"{p}a", d, 1.4, 1.5, (.75,)) + jn
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 12 · el padre de los tamanacos (su figura enorme y translúcida sobre su gente)
def s12():
    p = "s12"; d = DUR[p]
    s = BG_ORI(p, "ori_oro", 12, 1230, sun_xy=(540, 730, 120), rays_on=True, domes=((150, 420, 300), (960, 400, 260))) + glowc(p, 540, 820, 620, "#fff0b8", .5, 4, "au")
    s += f'<g id="{p}-big" opacity=".72">' + AMA(f"{p}a", p, 540, 1470, 2.75, "front", "calm", shadow=False) + '</g>' + scrim(p, 780, 1090, .42, "#2a1c28") + PLAYA(p, 1520, "ori_oro", 5, 0, grass=False)
    for k, (x, fn) in enumerate(((120, TAM), (290, TAW), (460, TAM), (630, TAW), (800, TAM), (960, TAW))): s += fn(f"{p}t{k}", p, x, 1720 + (k % 2) * 26, 1.0, "front", "calm", k=k, tint="dawn")
    s += TNI(f"{p}n", p, 545, 1800, 1.15, tint="dawn")
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d) + GLOWPULSE(f".{p}-au", d, .35, .6, .9) + FT(f"#{p}-big", {"opacity": 0}, {"opacity": .72, "duration": .6, "ease": "power1.out"}, .05) + VIVO(f"{p}a", d, 1.0, 2.0, (1.0,))
    js += FT(f"#{p}a-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 58, "duration": .9, "ease": "power2.out"}, .15) + FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -58, "duration": .9, "ease": "power2.out"}, .15)
    js += "".join(PBREATH(f"{p}t{k}", d, 4, .7 + k * .06) + BLINK(f"{p}t{k}", [.4 + k * .18]) for k in range(6)) + PBREATH(f"{p}n", d, 5, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 13 · con su hermano Vochi (los dos en la curiara)
def s13():
    p = "s13"; d = DUR[p]
    s = BG_ORI(p, "ori_bruma", 13, 1130, sun_xy=(200, 720, 70), domes=((900, 420, 330), (560, 300, 180)), jungle=False, fog_op=.35) + ESTELA(p, 520, 1640, 700, col="#fbf8dc")
    s += AVCAN(f"{p}k", p, "front", "front") + AGUA(p, 1700, "ori_bruma", amp=14)
    html, css, jn = NOMBRE(p, "VOCHI", 292, 168, "#bfe6f0", T(p, 3, 13, -.1), d - .5)
    js = CAMAT(p, 420, 1400, 1.0, 1.16, 420, 1400) + ORIJS(p, d) + AGUAJS(p, d) + MOVE(f"{p}k", 500, 580, 0, d, 1590, 1586, 1.5, 1.5) + AVJS(f"{p}k", d) + BLINK(f"{p}kv", [.5, 1.3]) + FT(f".{p}-es", {"x": -70}, {"x": 60, "duration": d, "ease": "none"}, 0) + jn
    return wrap(p, s, js, html, css)

# =========================================================== ESCENAS 14–25 · los dibujos, el moriche, la gente que nace de las semillas y el río en dos direcciones
# ---------------------------------------------------------------- 14 · navegando entre las cumbres
def s14():
    p = "s14"; d = DUR[p]
    s = BG_ORI(p, "ori_bruma", 14, 1160, sun_xy=(820, 660, 70), domes=((300, 300, 170), (640, 260, 130)), jungle=False, fog_op=.4)
    s += _dome(60, 1560, 620, 520, "#4a7478", "#dcecc8") + _dome(1010, 1620, 640, 600, "#3a6468", "#dcecc8") + AGUA(p, 1540, "ori_bruma", amp=8) + ESTELA(p, 480, 1500, 420, col="#fbf8dc") + AVCAN(f"{p}k", p, "side", "side", tint="dawn")
    s += _dome(170, 2060, 560, 330, "#24484c", "#a8d0c0") + "".join(bruma(p, x, y, rx, 80, .6, 30 + k, "br2", "#f0f0d4") for k, (x, y, rx) in enumerate(((180, 1560, 400), (880, 1610, 420))))
    s += birds(p, 5, 14, 640, .8, "#2a4a50")
    js = CAMAT(p, 540, 1380, 1.0, 1.14, 600, 1380) + ORIJS(p, d) + AGUAJS(p, d) + MOVE(f"{p}k", 330, 700, 0, d, 1470, 1462, .84, .84) + AVJS(f"{p}k", d) + FT(f".{p}-es", {"x": -170}, {"x": 190, "duration": d, "ease": "none"}, 0) + BIRDJS(p, d, 5) + FT(f".{p}-br2", {"x": -50}, {"x": 50, "duration": d, "ease": "sine.inOut"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 15 · dibujó en la roca (el agua está tan alta que la canoa llega hasta lo alto)
def s15():
    p = "s15"; d = DUR[p]
    s = BG_ORI(p, "ori_oro", 15, 1230, sun_xy=(170, 720, 74), domes=((230, 420, 160),), jungle=False)
    s += roca(p, 960, 1900, 960, 1330, "ori_oro", False) + glowc(p, 800, 1300, 330, "#ffe08a", .5, 6, "gw") + glifo_sol(p, 805, 1300, .84, hid=True) + scrim(p, 740, 1110, .42, "#2a1c28")
    s += AVCAN(f"{p}k", p, "side", "front") + AGUA(p, 1640, "ori_oro", amp=14)
    js = CAMAT(p, 640, 1330, 1.02, 1.2, 660, 1330, 540, 1330) + ORIJS(p, d) + AGUAJS(p, d) + PLACE(f"{p}k", 390, 1560, 1.25) + ROCK(f"{p}kc", d, 1.2) + REMAR(f"{p}kpd", d, 4, 12, 1.4) + VIVO(f"{p}kv", d, 1.0, 1.6, (.6,)) + GLOWPULSE(f".{p}-gw", d, .3, .75, .5)
    js += FT(f"#{p}ka-aR", {"rotation": -96, "svgOrigin": "0 0"}, {"rotation": -124, "duration": .26, "ease": "sine.inOut", "yoyo": True, "repeat": max(1, int(d / .26))}, 0) + TRAZA(f".{p}-gs", .08, .32, .05)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 16 · el sol y la luna (los trazos se dibujan solos)
def s16():
    p = "s16"; d = DUR[p]; tl_ = T(p, 4, 12, -.2)
    s = _MURO(p, "ori_oro", hid=True, glow=.5) + scrim(p, 740, 1130, .45, "#1c1626") + TWINK(p, [(170, 1180, 1.1), (520, 1240, 1.0), (640, 1330, .9), (930, 1300, 1.1), (330, 1620, .9)])
    js = CAMAT(p, 470, 1380, 1.12, 1.12, 570, 1400, 540, 1380, 0, None, "sine.inOut") + GLOWPULSE(f".{p}-gw", d, .25, .75, .6) + TRAZA(f".{p}-gs", .02, .4, .035) + TRAZA(f".{p}-gl2", tl_, .4, .07) + TWJS(p, d)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 17 · cuando bajó el agua (los dibujos se quedan arriba)
def s17():
    p = "s17"; d = DUR[p]
    s = BG_ORI(p, "ori_oro", 17, 1240, sun_xy=(150, 800, 72), domes=((190, 380, 240),)) + roca(p, 640, 1660, 860, 1290, "ori_oro", gs=.98, glow=.5, sol=(-.15, .79), luna=(.17, .71)) + PLAYA(p, 1640, "ori_oro", 17, 0, grass=False)
    s += AVCAN(f"{p}k", p, "front", "side") + AGUA(p, 1690, "ori_oro", amp=16)
    js = CAM(p, 1.0, 1.05, 0, 0, 0, 0) + ORIJS(p, d) + AGUAJS(p, d, amp=70) + FT(f".{p}-ag", {"y": -760}, {"y": 0, "duration": d * .95, "ease": "power1.inOut"}, 0) + MOVE(f"{p}k", 210, 250, 0, d * .95, 880, 1650, .72, .72, "power1.inOut") + AVJS(f"{p}k", d) + GLOWPULSE(f".{p}-gw", d, .3, .7, .6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 18 · la pareja lanzó hacia atrás (caminan hacia nosotros y tiran los frutos por encima del hombro)
def s18():
    p = "s18"; d = DUR[p]; t0 = max(.05, T(p, 5, 6, -.25))
    s = BG_ORI(p, "ori_oro", 18, 1180, sun_xy=(860, 760, 74), domes=((200, 420, 300), (700, 260, 140))) + PLAYA(p, 1330, "ori_oro", 18, 0, grass=False, sand="#6a5a34")
    s += TAM(f"{p}a", p, 340, 1770, 1.62, "front", "calm", k=0) + TAW(f"{p}b", p, 740, 1780, 1.56, "front", "calm", k=1)
    s += "".join(f'<g transform="translate({x},{y})"><g class="{p}-{c}">{moriche(0, 0, 1.15)}</g></g>' for x, y, c in ((470, 1310, "fa"), (470, 1310, "fa2"), (850, 1330, "fb"), (850, 1330, "fb2")))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 10) + ORIJS(p, d) + LEGS(f"{p}a", d, .8, 9, 0, (), 5) + LEGS(f"{p}b", d, .8, 9, .1, (), 5) + BLINK(f"{p}a", [.5, 1.3]) + BLINK(f"{p}b", [.8]) + IDLE(f"{p}a", d, 2, 1.2) + IDLE(f"{p}b", d, 2, 1.1)
    for i, c, t, dx in ((f"{p}a", "fa", t0, -330), (f"{p}b", "fb", t0 + .16, 250)):
        js += FT(f"#{i}-aR", {"rotation": -62, "svgOrigin": "0 0"}, {"rotation": -168, "duration": .3, "ease": "power2.in"}, round(t - .12, 3) if t > .15 else 0) + FT(f"#{i}-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 24, "duration": .3, "ease": "power2.out"}, .1)
        js += LANZA(f".{p}-{c}", t + .1, dx, 120, 470, .85) + LANZA(f".{p}-{c}2", t + .3, dx * .45, 90, 560, .95, -260)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 19 · los frutos del moriche (caen en primer plano; la palma cargada detrás)
def s19():
    p = "s19"; d = DUR[p]
    s = BG_ORI(p, "ori_oro", 19, 1200, sun_xy=(170, 760, 70), domes=((420, 420, 260),)) + PAL_MOR(p, 860, 1740, 1.55, "ori_oro", h=560, seed=3) + PLAYA(p, 1560, "ori_oro", 19, 0, grass=False, sand="#5a4a2a") + scrim(p, 740, 1130, .35, "#2a1c28")
    P = ((300, 1610, 2.7, -14), (560, 1690, 3.3, 10), (820, 1640, 2.4, 24))
    s += "".join(f'<g class="{p}-f{k}">{moriche(x, y, q, rt)}</g>' for k, (x, y, q, rt) in enumerate(P))
    html, css, jn = NOMBRE(p, "EL MORICHE", 292, 150, "#ffcf6e", .22, d - .5)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d) + MORJS(p, d) + jn + "".join(FT(f".{p}-f{k}", {"y": -1500}, {"y": 0, "duration": .62, "ease": "bounce.out"}, round(.02 + k * .16, 3)) for k in range(3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 20 · de cada semilla se levantó alguien
def s20():
    p = "s20"; d = DUR[p]
    s = BG_ORI(p, "ori_oro", 20, 1150, sun_xy=(540, 700, 84), domes=((170, 400, 280), (930, 420, 320))) + PLAYA(p, 1430, "ori_oro", 20, 0, grass=False, sand="#5a4a2a")
    P = ((230, 1690, 1.35, TAM, 0), (550, 1740, 1.4, TAW, 1), (860, 1690, 1.3, TAM, 2))
    for k, (x, y, q, fn, c) in enumerate(P):
        s += glowc(p, x, y - 170, 250, "#ffe28a", 0, 10 + k, f"gs{k}") + f'<g class="{p}-sm{k}">{semilla(x, y - 14, 1.7, 14 * (k - 1))}</g>' + MV(f"{p}w{k}", fn(f"{p}p{k}", p, 0, 0, 1.0, "front", "calm", k=c))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d)
    for k, (x, y, q, fn, c) in enumerate(P):
        t = round((.35, .8, 1.25)[k], 3)
        js += FT(f".{p}-sm{k}", {"opacity": 1}, {"opacity": 0, "duration": .2, "immediateRender": False}, t) + FT(f".{p}-gs{k}", {"opacity": 0}, {"opacity": .85, "duration": .28, "ease": "power2.out", "immediateRender": False}, t - .12) + TO(f".{p}-gs{k}", {"opacity": .25, "duration": .7}, t + .25)
        js += FT(f"#{p}w{k}-mv", {"x": x, "y": y}, {"x": x, "y": y, "duration": .01}, 0) + FT(f"#{p}w{k}-sc", {"scale": .01, "svgOrigin": "0 0"}, {"scale": q, "duration": .55, "ease": "back.out(1.5)"}, t) + BLINK(f"{p}p{k}", [round(t + .75, 2)]) + PBREATH(f"{p}p{k}", d, 4, 1.0)
        js += FT(f"#{p}p{k}-aL", {"rotation": 14, "svgOrigin": "0 0"}, {"rotation": 62, "duration": .5, "ease": "power2.out"}, round(t + .3, 3)) + FT(f"#{p}p{k}-aR", {"rotation": -14, "svgOrigin": "0 0"}, {"rotation": -62, "duration": .5, "ease": "power2.out"}, round(t + .3, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 21 · y la tierra volvió a tener gente (el poblado entero)
def s21():
    p = "s21"; d = DUR[p]
    s = BG_ORI(p, "ori_dia", 21, 1100, sun_xy=(200, 700, 78), domes=((820, 460, 340), (520, 280, 160)), birds_n=5) + scrim(p, 740, 1110, .5, "#1a3040") + PLAYA(p, 1270, "ori_dia", 21, 0, grass=False, sand="#4a8a3e")
    s += churuata(p, 220, 1420, .72) + churuata(p, 850, 1440, .8) + PAL_MOR(p, 1010, 1640, .95, "ori_dia") + PAL_MOR(p, 40, 1600, .85, "ori_dia", seed=5) + smoke(p, 220, 1150, 4, "smk", "#f4f4f4", 8, .5)
    P = [(430, 1450, .62, TAW, 0), (600, 1440, .6, TAM, 1), (330, 1540, .78, TAM, 2), (720, 1550, .8, TAW, 3), (150, 1700, 1.05, TAW, 1), (930, 1720, 1.05, TAM, 3), (540, 1600, .86, TAM, 0), (400, 1760, 1.12, TAM, 1), (690, 1780, 1.12, TAW, 2)]
    for k, (x, y, q, fn, c) in enumerate(P): s += MV(f"{p}w{k}", fn(f"{p}p{k}", p, 0, 0, 1.0, "front", "calm", k=c))
    s += TNI(f"{p}n1", p, 540, 1830, 1.35, state="laugh") + TNI(f"{p}n2", p, 270, 1820, 1.25, False, state="laugh")
    js = CAMAT(p, 540, 1480, 1.16, 1.0, 540, 1480, 540, 1400, 0, None, "power1.out") + ORIJS(p, d) + BIRDJS(p, d, 5) + MORJS(p, d) + FT(f".{p}-smk", {"y": 0, "opacity": 0, "scale": .6}, {"y": -150, "opacity": .5, "scale": 1.3, "duration": 2.2, "ease": "sine.out", "stagger": .5, "repeat": 1, "immediateRender": False}, 0)
    for k, (x, y, q, fn, c) in enumerate(P):
        js += FT(f"#{p}w{k}-mv", {"x": x, "y": y}, {"x": x, "y": y, "duration": .01}, 0) + FT(f"#{p}w{k}-sc", {"scale": .01, "svgOrigin": "0 0"}, {"scale": q, "duration": .45, "ease": "back.out(1.6)"}, round(.1 + k * .13, 3)) + PBREATH(f"{p}p{k}", d, 4, .8 + k * .05) + BLINK(f"{p}p{k}", [1.3 + k * .12])
    for i, t in ((f"{p}n1", .1), (f"{p}n2", .25)): js += FT(f"#{i}", {"y": 0}, {"y": -34, "duration": .26, "ease": "sine.out", "yoyo": True, "repeat": 9}, t) + ARMS(i, 140, -140)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 22 · los hermanos quisieron… (de espaldas, señalan los dos rumbos del río)
def s22():
    p = "s22"; d = DUR[p]
    s = BG_ORI(p, "ori_dia", 22, 1090, sun_xy=(860, 720, 72), domes=((210, 440, 320), (640, 280, 150))) + scrim(p, 740, 1110, .42, "#1a3040") + _dome(540, 2060, 1240, 420, "#6a6a74", "#e8ecec")
    s += VOC(f"{p}v", p, 360, 1720, 1.6, "back") + AMA(f"{p}a", p, 720, 1720, 1.66, "back")
    s += f'<g class="{p}-fi">{_chev2(140, 1290, -1)}</g><g class="{p}-fd">{_chev2(940, 1290, 1)}</g>'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + ORIJS(p, d) + PBREATH(f"{p}v", d, 3, 1.3) + PBREATH(f"{p}a", d, 3, 1.5) + IDLE(f"{p}v", d, 1.6, 1.5) + IDLE(f"{p}a", d, 1.6, 1.4)
    js += FT(f"#{p}v-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 100, "duration": .5, "ease": "back.out(1.5)"}, .1) + FT(f"#{p}a-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -100, "duration": .5, "ease": "back.out(1.5)"}, .3)
    js += FT(f".{p}-fi", {"x": 30, "opacity": 0}, {"x": -20, "opacity": 1, "duration": .5, "ease": "sine.out", "repeat": 2}, .15) + FT(f".{p}-fd", {"x": -30, "opacity": 0}, {"x": 20, "opacity": 1, "duration": .5, "ease": "sine.out", "repeat": 2}, .35)
    return wrap(p, s, js)
def _chev2(x, y, sg, col="#ffffff"): return "".join(f'<path d="M{x + sg*(k*46 - 40)} {y - 34} l{sg*36} 34 l{-sg*36} 34" stroke="{col}" stroke-width="13" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{.45 + k*.25:.2f}"/>' for k in range(3))

# ---------------------------------------------------------------- 23 · el Orinoco en las dos direcciones (visto desde arriba)
def s23():
    p = "s23"; d = DUR[p]
    s = RIO_CENIT(p, "ori_dia", 23) + scrim(p, 740, 1130, .5, "#0c2a34")
    s += MV(f"{p}k1", curiara_cenit(f"{p}c1", p, 0, 0, 1.0, 0, 2)) + MV(f"{p}k2", curiara_cenit(f"{p}c2", p, 0, 0, 1.0, 180, 2, ("#b8503a", "#eadcbc")))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + CARRIL(p, "up", d, True) + CARRIL(p, "dn", d, False) + FT(f".{p}-waves", {"x": -14}, {"x": 14, "duration": .9, "ease": "sine.inOut", "yoyo": True, "repeat": 2}, 0) + FT(f".{p}-cp", {"scale": 1.0, "svgOrigin": "540 960"}, {"scale": 1.02, "duration": d, "ease": "none"}, 0)
    js += MOVE(f"{p}k1", 415, 415, 0, d, 1780, 1160, .9, .9, "none") + MOVE(f"{p}k2", 665, 665, 0, d, 260, 1500, .9, .9, "none") + ROCK(f"{p}c1", d, 2, .8) + ROCK(f"{p}c2", d, 2, .9)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 24 · para que nadie se cansara de remar (río arriba, sudando)
def s24():
    p = "s24"; d = DUR[p]
    s = BG_ORI(p, "ori_dia", 24, 1130, sun_xy=(200, 690, 88), domes=((880, 420, 300),)) + scrim(p, 740, 1110, .45, "#1a3040")
    s += "".join(f'<path class="{p}-ct" d="M{1200 + k*170} {1440 + (k % 5)*88} q-60 -12 -120 0 t-120 0" stroke="#fff" stroke-width="7" stroke-opacity=".7" fill="none" stroke-linecap="round"/>' for k in range(9))
    s += MV(f"{p}k", curiara(f"{p}c", p, TAM(f"{p}t", p, 20, 66, 1.15, "front", "sad", k=0), 290, None, canalete(f"{p}pd", 96, -168, .82, 10))) + SUDOR(p, 548, 1200, 4) + AGUA(p, 1720, "ori_dia", amp=18)
    js = CAMAT(p, 540, 1380, 1.0, 1.14, 540, 1380) + ORIJS(p, d) + AGUAJS(p, d, amp=-90) + MOVE(f"{p}k", 560, 500, 0, d, 1590, 1590, 1.45, 1.45, "sine.inOut") + ROCK(f"{p}c", d, 2.4, .7) + REMAR(f"{p}pd", d, -18, 26, 1.1) + BOGA(f"{p}t", d, -74, -30, 1.1, 8) + BLINK(f"{p}t", [.7, 1.8]) + SUDORJS(p, d) + FT(f"#{p}t-head", {"rotation": -4, "svgOrigin": "0 40"}, {"rotation": 6, "duration": .55, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .55)}, 0)
    js += FT(f".{p}-ct", {"x": 200}, {"x": -1500, "duration": 1.5, "ease": "none", "stagger": .16, "repeat": 1}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 25 · no pudieron (el río sigue corriendo hacia un solo lado)
def s25():
    p = "s25"; d = DUR[p]
    s = BG_ORI(p, "ori_dia", 25, 1090, sun_xy=(985, 700, 54), domes=((190, 420, 300),)) + scrim(p, 740, 1110, .42, "#1a3040")
    s += "".join(f'<g class="{p}-fr">{_chev2(120 + k*280, 1160 + (k % 2)*70, 1)}</g>' for k in range(4))
    s += AMA(f"{p}a", p, 350, 1770, 1.66, "front", "sad") + VOC(f"{p}v", p, 740, 1780, 1.6, "front", "surprised") + AGUA(p, 1650, "ori_dia", amp=20)
    html, css = TITLE2(p, "NO", "PUDIERON", 292, 150, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + ORIJS(p, d) + AGUAJS(p, d, amp=100) + FT(f".{p}-fr", {"x": -60}, {"x": 60, "duration": .8, "ease": "none", "repeat": 2}, 0) + TIN(f"#{p}-t", T(p, 7, 18, -.12), d - .46)
    for i, t in ((f"{p}a", .2), (f"{p}v", .32)): js += FT(f"#{i}-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 58, "duration": .35, "ease": "back.out(1.8)"}, t) + FT(f"#{i}-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -58, "duration": .35, "ease": "back.out(1.8)"}, t) + FT(f"#{i}-body", {"y": 0}, {"y": -8, "duration": .3, "ease": "power2.out"}, t) + BLINK(i, [.9]) + IDLE(i, d, 2.4, .9)
    return wrap(p, s, js, html, css)

# =========================================================== ESCENAS 26–38 · la promesa, la anciana que dudó, la roca hoy y el viejo canoero
# ---------------------------------------------------------------- 26 · al irse, Amalivaca… (la curiara se aleja; la gente despide desde la orilla)
def s26():
    p = "s26"; d = DUR[p]
    s = BG_ORI(p, "ori_ocaso", 26, 1140, sun_xy=(700, 760, 84), domes=((190, 400, 280),)) + ESTELA(p, 560, 1380, 380, col="#ffe2b0") + AVCAN(f"{p}k", p, "front", "side", tint="dusk") + PLAYA(p, 1640, "ori_ocaso", 26, 0, grass=False)
    P = ((130, 1800, 1.2, TAM, 0), (330, 1850, 1.25, TAW, 1), (760, 1850, 1.25, TAM, 2), (950, 1800, 1.2, TAW, 3))
    for k, (x, y, q, fn, c) in enumerate(P): s += fn(f"{p}p{k}", p, x, y, q, "back", "calm", k=c, tint="dusk")
    s += TNI(f"{p}n", p, 545, 1880, 1.6, tint="dusk", face="back")
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + ORIJS(p, d) + MOVE(f"{p}k", 470, 640, 0, d, 1390, 1330, 1.0, .74, "none") + AVJS(f"{p}k", d) + FT(f".{p}-es", {"x": -70}, {"x": 80, "duration": d, "ease": "none"}, 0) + FT(f"#{p}ka-aR", {"rotation": -140, "svgOrigin": "0 0"}, {"rotation": -164, "duration": .3, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .3)}, 0)
    for k in range(4): js += FT(f"#{p}p{k}-a{'R' if k < 2 else 'L'}", {"rotation": -142 if k < 2 else 142, "svgOrigin": "0 0"}, {"rotation": -164 if k < 2 else 164, "duration": .3 + k * .03, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .3)}, 0) + PBREATH(f"{p}p{k}", d, 4, .9)
    js += FT(f"#{p}n-aR", {"rotation": -140, "svgOrigin": "0 0"}, {"rotation": -166, "duration": .2, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .2)}, 0) + FT(f"#{p}n", {"y": 0}, {"y": -18, "duration": .3, "ease": "sine.out", "yoyo": True, "repeat": int(d / .3)}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 27 · …prometió que nadie moriría (primer plano, la mano en alto y la luz)
def s27():
    p = "s27"; d = DUR[p]
    s = BG_ORI(p, "ori_ocaso", 27, 1180, domes=((180, 400, 280), (920, 380, 260))) + glowc(p, 540, 1310, 640, "#ffd070", .55, 4, "au") + f'<g transform="translate(540,1300)"><g class="{p}-hr">{halo_rayos(p + "h", 210, 18, "#ffe8a0", .55)}</g></g>'
    s += AMA(f"{p}a", p, 540, 2000, 2.55, "front", "calm") + TWINK(p, [(240, 1180, 1.2), (850, 1120, 1.4), (900, 1420, 1.0), (180, 1480, 1.1)])
    js = CAM(p, 1.0, 1.08, 0, 0, 0, -10) + ORIJS(p, d) + GLOWPULSE(f".{p}-au", d, .4, .75, .7) + ROTJS(f".{p}-hr", d, 18) + VIVO(f"{p}a", d, 1.2, 1.6, (.9,)) + TWJS(p, d)
    js += FT(f"#{p}a-aR", {"rotation": -20, "svgOrigin": "0 0"}, {"rotation": -152, "duration": .55, "ease": "back.out(1.4)"}, .02)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 28 · solo cambiarían de piel (una línea de luz baja por el anciano y lo deja joven)
def s28():
    p = "s28"; d = DUR[p]; X, Y, S = 540, 1780, 1.85; a, b = 1130, 1800
    s = BG_ORI(p, "ori_ocaso", 28, 1160, domes=((160, 400, 270), (930, 400, 300))) + PLAYA(p, 1660, "ori_ocaso", 28, 0, grass=False) + glowc(p, 540, 1440, 560, "#ffd070", .4, 4, "au")
    s += f'<clipPath id="{p}-cy"><rect id="{p}-ry" x="0" y="{a - 400}" width="1080" height="400"/></clipPath><clipPath id="{p}-co"><rect id="{p}-ro" x="0" y="{a}" width="1080" height="900"/></clipPath>'
    s += f'<g clip-path="url(#{p}-cy)">' + TAM(f"{p}y", p, X, Y, S, "front", "calm", k=1) + f'</g><g clip-path="url(#{p}-co)">' + TAM(f"{p}o", p, X, Y, S, "front", "calm", k=1, old=True) + '</g>'
    s += f'<g class="{p}-ln">' + glowc(p, 540, a, 210, "#fff0b0", .9, 6, "lg") + f'<rect x="300" y="{a - 4}" width="480" height="8" rx="4" fill="#fffbe0"/></g>' + TWINK(p, [(330, 1300, 1.2), (760, 1380, 1.3), (350, 1560, 1.0), (740, 1640, 1.1)])
    html, css = TITLE2(p, "CAMBIAR", "DE PIEL", 292, 150, "#f6f1de", "#ffcf6e")
    t0, du = .35, 1.0
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + ORIJS(p, d) + GLOWPULSE(f".{p}-au", d, .3, .6, .6) + TIN(f"#{p}-t", .12, d - .5) + TWJS(p, d, t0=.5)
    js += FT(f"#{p}-ro", {"attr": {"y": a, "height": 900}}, {"attr": {"y": b, "height": 200}, "duration": du, "ease": "sine.inOut"}, t0) + FT(f"#{p}-ry", {"attr": {"y": a - 400, "height": 400}}, {"attr": {"y": a - 400, "height": b - a + 400}, "duration": du, "ease": "sine.inOut"}, t0)
    js += FT(f".{p}-ln", {"y": 0}, {"y": b - a, "duration": du, "ease": "sine.inOut"}, t0) + FT(f".{p}-ln", {"opacity": 0}, {"opacity": 1, "duration": .15}, t0 - .1) + TO(f".{p}-ln", {"opacity": 0, "duration": .2}, t0 + du)
    js += "".join(ARMS(f"{p}{q}", 24, -24) for q in "yo")
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 29 · una anciana dudó (primer plano)
def s29():
    p = "s29"; d = DUR[p]
    s = BG_ORI(p, "ori_ocaso", 29, 1180, sun_xy=(880, 760, 70), domes=((200, 420, 280),)) + TAW(f"{p}w", p, 540, 2010, 2.55, "front", "blank", k=3, old=True)
    s += "".join(f'<g transform="translate({x},{y})"><g class="{p}-q"><text x="0" y="0" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="{z}" fill="#ffe2a4" stroke="#2a1430" stroke-width="10" paint-order="stroke" data-layout-ignore="true">?</text></g></g>' for x, y, z in ((250, 1330, 150), (860, 1300, 180)))
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + ORIJS(p, d) + BLINK(f"{p}w", [.5, 1.3]) + PBREATH(f"{p}w", d, 3, 1.4) + FT(f"#{p}w-head", {"rotation": -5, "svgOrigin": "0 40"}, {"rotation": 6, "duration": .5, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .5)}, .1)
    js += FT(f"#{p}w-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 158, "duration": .5, "ease": "power2.out"}, .1) + FT(f".{p}-q", {"opacity": 0, "y": 50, "scale": .5, "svgOrigin": "0 0"}, {"opacity": 1, "y": 0, "scale": 1, "duration": .4, "ease": "back.out(2)", "stagger": .22}, .35)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 30 · y por esa duda, dicen… (la luz se apaga y la curiara se pierde en la bruma)
def s30():
    p = "s30"; d = DUR[p]
    s = BG_ORI(p, "ori_ocaso", 30, 1150, sun_xy=(560, 960, 90), domes=((170, 420, 300), (940, 420, 330)), fog_op=.3) + glowc(p, 560, 1300, 480, "#ffd070", .7, 4, "au") + scrim(p, 740, 1110, .5, "#1a1028")
    s += AVCAN(f"{p}k", p, "back", "back", tint="dusk") + "".join(bruma(p, x, y, rx, 90, .5, 30 + k, "br2", "#c8a0b0") for k, (x, y, rx) in enumerate(((260, 1420, 420), (840, 1370, 440)))) + f'<rect class="{p}-dk" width="1080" height="1920" fill="#0c0a20" opacity="0"/>'
    js = CAM(p, 1.0, 1.04, 0, 0, 0, 0) + ORIJS(p, d) + MOVE(f"{p}k", 560, 600, 0, d, 1430, 1310, 1.0, .5, "power1.in") + AVJS(f"{p}k", d).replace(BLINK(f"{p}ka", [t for t in (.8, 2.4) if t < d - .1]), "") + FT(f".{p}-au", {"opacity": .7}, {"opacity": 0, "duration": d * .8, "ease": "power1.in"}, 0)
    js += FT(f".{p}-br2", {"x": -90, "opacity": .3}, {"x": 60, "opacity": .85, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-dk", {"opacity": 0}, {"opacity": .42, "duration": d * .9, "ease": "power1.in"}, .1)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 31 · todos morimos (una hoja seca cae sobre el agua quieta)
def s31():
    p = "s31"; d = DUR[p]
    s = BG_ORI(p, "ori_ocaso", 31, 1080, sun_xy=(540, 1010, 100), domes=((180, 380, 230), (920, 400, 270)), fog_op=.2) + scrim(p, 740, 1110, .55, "#1a1028") + DARK(.2, "#0c0a20")
    s += RINGS_SVG(p, 540, 1560, 3, "#ffe2b0", "rg3", 4) + f'<g class="{p}-hj"><g transform="translate(540,1555)"><g id="{p}-hr">' + hoja_grande(f"{p}h", 0, 0, 1.5, 74, "#c8843a", "#7a4418", glow=False) + '</g></g></g>'
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d) + FT(f".{p}-hj", {"y": -560, "x": -130}, {"y": 0, "x": 0, "duration": .95, "ease": "sine.in"}, 0) + FT(f"#{p}-hr", {"rotation": -46, "svgOrigin": "0 0"}, {"rotation": 0, "duration": .95, "ease": "sine.inOut"}, 0) + RINGS_JS(p, 540, 1560, .92, 3, .28, 1.3, 6, .7, "rg3", 1.8)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 32 · hoy la lengua de los tamanacos ya no se habla (la fogata apagada; los signos suben y se deshacen)
def s32():
    p = "s32"; d = DUR[p]
    s = BG_ORI(p, "ori_noche", 32, 1130, moon_xy=(830, 660, 70), stars_n=90, domes=((200, 420, 300),)) + PLAYA(p, 1390, "ori_noche", 32, 0) + churuata(p, 150, 1490, .8, roof="#2f3a58", roof2="#1a2440", wall="#1c2540", door="#070b18") + churuata(p, 950, 1470, .7, roof="#2f3a58", roof2="#1a2440", wall="#1c2540", door="#070b18") + DARK(.16, "#050a1c")
    s += glowc(p, 540, 1560, 420, "#ffd98a", .3, 4, "au") + smoke(p, 540, 1650, 4, "smk", "#a8b8d8", 10, .5) + lenos(540, 1690, 1.25)
    for x in (250, 830): s += f'<g transform="translate({x},1760)"><rect x="-92" y="-30" width="184" height="44" rx="20" fill="#2a2430"/><rect x="-92" y="-30" width="184" height="11" rx="5" fill="#5a5064"/><circle cx="92" cy="-8" r="21" fill="#4a4054"/><circle cx="92" cy="-8" r="11" fill="none" stroke="#2a2430" stroke-width="4"/></g>'
    s += simbolos(p, [(420, 1540, 1.25), (680, 1560, 1.15), (550, 1420, 1.3), (380, 1340, 1.05), (720, 1360, 1.15)])
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -10) + ORIJS(p, d) + GLOWPULSE(f".{p}-au", d, .1, .35, .9) + SWAY(f".{p}-gr", 1.4, d, "540 1935") + FT(f".{p}-smk", {"y": 0, "opacity": 0, "scale": .6}, {"y": -190, "opacity": .5, "scale": 1.4, "duration": 2.2, "ease": "sine.out", "stagger": .4, "repeat": 1, "immediateRender": False}, 0)
    js += FT(f".{p}-sy", {"y": 60, "opacity": 0, "scale": .8, "svgOrigin": "0 0"}, {"y": -20, "opacity": .95, "scale": 1, "duration": .8, "ease": "sine.out", "stagger": .16}, .05) + TO(f".{p}-sy", {"y": -170, "opacity": 0, "duration": 1.1, "ease": "power1.in", "stagger": .14}, 1.15)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 33 · pero la roca sigue contando (hoy, gente que llega a mirarla)
def s33():
    p = "s33"; d = DUR[p]
    s = BG_ORI(p, "ori_alba", 33, 1200, sun_xy=(140, 760, 74), domes=((180, 400, 250),), birds_n=5)
    s += roca(p, 640, 1560, 880, 1240, "ori_alba", gs=1.0, glow=.6, sol=(-.15, .79), luna=(.17, .72)) + RINGS_SVG(p, 508, 580, 3, "#ffe2a4", "r1", 4) + RINGS_SVG(p, 790, 667, 3, "#ffe2a4", "r2", 4) + AGUA(p, 1560, "ori_alba", amp=10)
    s += PLAYA(p, 1700, "ori_alba", 33, 1, grass=True) + VEC(f"{p}a", p, 760, 1770, 1.2, 1, "back", tint="dawn") + VEC(f"{p}b", p, 930, 1760, 1.25, 2, "back", tint="dawn") + VEC(f"{p}c", p, 600, 1810, 1.4, 4, "back", tint="dawn")
    js = CAMAT(p, 600, 800, 1.0, 1.1, 600, 760, 540, 640) + ORIJS(p, d) + AGUAJS(p, d) + BIRDJS(p, d, 5) + SWAY(f".{p}-gr", 1.4, d, "540 1935") + GLOWPULSE(f".{p}-gw", d, .25, .85, .7) + RINGS_JS(p, 508, 580, .3, 3, .5, 1.7, 5, .55, "r1") + RINGS_JS(p, 790, 667, .6, 3, .5, 1.7, 5, .5, "r2")
    js += FT(f"#{p}c-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 146, "duration": .45, "ease": "back.out(1.6)"}, .35) + "".join(PBREATH(f"{p}{q}", d, 4, 1.0) + IDLE(f"{p}{q}", d, 1.6, 1.5) for q in "abc")
    return wrap(p, s, js)

# ---------------------------------------------------------------- 34 · tarjeta MINIHISTORIA (luz ámbar)
def s34():
    p = "s34"; d = DUR[p]
    s = BG_ORI(p, "ori_amber", 34, 1380, sun_xy=(540, 1432, 118), domes=((160, 420, 290), (940, 400, 260))) + DARK(.16) + RINGS_SVG(p, 540, 1640, 3, "#ffe0a0", "ring", 3) + BADGE(p, 540, 480, .34) + VCAN(f"{p}k", p, "side", tint="sil")
    html = f'<div id="{p}-title"><span class="a">MINIHISTORIA</span></div>'; css = TITLE_CSS(f"#{p}-title", 1060, 118, "#ffd27a")
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + ORIJS(p, d) + RINGS_JS(p, 540, 1640, .1, 3, .3, 1.0, 5, .5, "ring", 1.8) + MOVE(f"{p}k", 500, 590, 0, d, 1660, 1656, .95, .95) + ROCK(f"{p}kc", d) + REMAR(f"{p}kpd", d) + BOGA(f"{p}kv", d)
    js += FT(f"#{p}-badge", {"opacity": 0, "scale": .8, "svgOrigin": "512 512"}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "power2.out"}, .04)
    js += FT(f"#{p}-title", {"opacity": 0, "y": 26, "scale": .94}, {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.5)"}, .03) + TO(f"#{p}-title", {"opacity": 0, "duration": .18}, round(d - .2, 3))
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 35 · comía moriche mientras remaba (de cerca)
def s35():
    p = "s35"; d = DUR[p]
    s = BG_ORI(p, "ori_amber", 35, 1130, sun_xy=(220, 720, 80), domes=((860, 440, 300),)) + scrim(p, 740, 1110, .4, "#1a0a06") + ESTELA(p, 520, 1650, 700, col="#ffd8a0")
    s += VCAN(f"{p}k", p, "front", "calm", eat=True) + AGUA(p, 1720, "ori_amber", amp=14)
    js = CAMAT(p, 560, 1400, 1.0, 1.12, 560, 1400) + ORIJS(p, d) + AGUAJS(p, d) + MOVE(f"{p}k", 480, 530, 0, d, 1600, 1596, 1.55, 1.55) + ROCK(f"{p}kc", d) + REMAR(f"{p}kpd", d, -8, 10, 1.4) + BLINK(f"{p}kv", [.4, 1.4]) + PBREATH(f"{p}kv", d, 3, 1.2)
    js += FT(f"#{p}kv-eat", {"rotation": -62, "svgOrigin": "0 0"}, {"rotation": 0, "duration": .42, "ease": "power2.inOut", "yoyo": True, "repeat": 3, "repeatDelay": .16}, .05) + FT(f"#{p}kv-mouth", {"scaleY": 1, "svgOrigin": "0 26"}, {"scaleY": 1.7, "duration": .16, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .16)}, .3) + FT(f".{p}-es", {"x": -70}, {"x": 60, "duration": d, "ease": "none"}, 0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 36 · y lanzaba las semillas hacia atrás, sin mirar
def s36():
    p = "s36"; d = DUR[p]
    s = BG_ORI(p, "ori_amber", 36, 1120, sun_xy=(860, 700, 76), domes=((560, 340, 200),)) + scrim(p, 740, 1110, .4, "#1a0a06") + PLAYA(p, 1520, "ori_amber", 36, 0, "py0", False, "#5a3418").replace("M-30 1550 Q540 1460 1110 1560", "M-30 1430 Q300 1440 430 1600 Q470 1700 380 1960") + ESTELA(p, 650, 1560, 460, col="#ffd8a0")
    s += "".join(f'<g transform="translate({x},{y})"><g class="{p}-rs{k}" opacity="0"><ellipse cx="0" cy="8" rx="34" ry="9" fill="#2a1408"/>{semilla(0, 0, .9, 70)}</g></g>' for k, (x, y) in enumerate(((150, 1620), (270, 1720), (110, 1790))))
    s += VCAN(f"{p}k", p, "side", "calm")
    T0 = [round(max(.2, T(p, 10, 10, -.1)) + k * .8, 3) for k in range(3)]; tg = ((150, 1620), (270, 1720), (110, 1790))
    s += "".join(f'<g class="{p}-sx{k}" opacity="0"><g transform="translate(610,1290)">{semilla(0, 0, 1.05)}</g></g>' for k in range(3))
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + ORIJS(p, d) + MOVE(f"{p}k", 610, 720, 0, d, 1540, 1536, 1.28, 1.28) + ROCK(f"{p}kc", d) + REMAR(f"{p}kpd", d, -14, 18, 1.2) + BLINK(f"{p}kv", [.6, 1.9], 26, -2) + PBREATH(f"{p}kv", d, 3, 1.3) + FT(f"#{p}kv-aR", {"rotation": -62, "svgOrigin": "0 0"}, {"rotation": -40, "duration": .6, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / .6)}, 0) + FT(f".{p}-es", {"x": -60}, {"x": 70, "duration": d, "ease": "none"}, 0)
    for k, t in enumerate(T0):
        gx, gy = tg[k][0] - 610, tg[k][1] - 1290
        js += FT(f"#{p}kv-aL", {"rotation": 20, "svgOrigin": "0 0"}, {"rotation": 160, "duration": .24, "ease": "power2.in", "immediateRender": k == 0}, round(t - .18, 3)) + TO(f"#{p}kv-aL", {"rotation": 20, "duration": .28, "ease": "sine.out"}, round(t + .16, 3))
        js += SET(f".{p}-sx{k}", {"opacity": 1}, t) + LANZA(f".{p}-sx{k}", t, gx, gy, 260, .62, 0).replace('"rotation": 0', '"rotation": 0') + SET(f".{p}-sx{k}", {"opacity": 0}, round(t + .63, 3)) + FT(f".{p}-rs{k}", {"opacity": 0}, {"opacity": 1, "duration": .05}, round(t + .61, 3))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 37 · «Nunca las vas a ver crecer», se reían (los vecinos desde la orilla)
def s37():
    p = "s37"; d = DUR[p]
    s = BG_ORI(p, "ori_amber", 37, 1110, sun_xy=(200, 700, 76), domes=((880, 420, 300),)) + scrim(p, 740, 1110, .42, "#1a0a06") + VCAN(f"{p}k", p, "side", tint="amber") + PLAYA(p, 1500, "ori_amber", 37, 0, grass=False, sand="#4a2a14")
    P = ((190, 1780, 1.42, 0), (450, 1810, 1.36, 1), (900, 1780, 1.42, 2))
    for k, (x, y, q, c) in enumerate(P): s += VEC(f"{p}p{k}", p, x, y, q, c, "front", "laugh", tint="amber")
    s += VEC(f"{p}n", p, 680, 1850, 1.7, 4, "front", "laugh", tint="amber")
    s += "".join(f'<g transform="translate({x},{y})"><text class="{p}-ja" x="0" y="0" text-anchor="middle" font-family="Oswald,sans-serif" font-weight="700" font-size="{z}" fill="#ffe2a4" stroke="#2a1008" stroke-width="9" paint-order="stroke" data-layout-ignore="true" opacity="0">¡JA!</text></g>' for x, y, z in ((170, 1200, 84), (450, 1250, 92), (900, 1250, 88), (690, 1200, 76)))
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d) + MOVE(f"{p}k", 200, 640, 0, d, 1330, 1326, .62, .62, "none") + ROCK(f"{p}kc", d) + REMAR(f"{p}kpd", d) + BOGA(f"{p}kv", d)
    for i, per in ((f"{p}p0", .16), (f"{p}p1", .18), (f"{p}p2", .15), (f"{p}n", .14)): js += FT(f"#{i}-body", {"y": 0}, {"y": -9, "duration": per, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / per)}, 0) + FT(f"#{i}-head", {"rotation": -6, "svgOrigin": "0 40", "y": 0}, {"rotation": 7, "y": -8, "duration": per * 2, "ease": "sine.inOut", "yoyo": True, "repeat": int(d / per / 2)}, 0)
    js += FT(f"#{p}p0-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -128, "duration": .4, "ease": "back.out(1.6)"}, .3) + FT(f"#{p}p2-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 126, "duration": .4, "ease": "back.out(1.6)"}, .5) + ARMS(f"{p}p1", -20, 20)
    js += FT(f".{p}-ja", {"opacity": 0, "scale": .4, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1, "duration": .3, "ease": "back.out(2)", "stagger": .3}, .4) + TO(f".{p}-ja", {"opacity": 0, "y": -50, "duration": .5, "stagger": .2}, 1.9)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 38 · «No son para mí»
def s38():
    p = "s38"; d = DUR[p]; tq = T(p, 11, 11, -.15)
    s = BG_ORI(p, "ori_amber", 38, 1160, sun_xy=(970, 700, 58), domes=((200, 420, 280),)) + scrim(p, 740, 1110, .4, "#1a0a06") + glowc(p, 540, 1380, 560, "#ffcf7a", .4, 4, "au") + VIEJO(f"{p}v", p, 540, 2030, 2.5, "front", "calm")
    s = s.replace(f'<g id="{p}v-aL">', f'<g id="{p}v-aL">{semilla(0, 128, .9)}') + TWINK(p, [(300, 1760, 1.0), (380, 1660, .8), (240, 1650, .9)])
    html, css = TITLE2(p, "NO SON", "PARA MÍ", 292, 150, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + ORIJS(p, d) + GLOWPULSE(f".{p}-au", d, .25, .5, .8) + VIVO(f"{p}v", d, 1.6, 1.7, (.5, 1.9)) + TALK(f"{p}v", d, max(.1, tq)) + TWJS(p, d) + TIN(f"#{p}-t", tq, d - .28)
    js += FT(f"#{p}v-aL", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": 26, "duration": .6, "ease": "power2.out"}, .15)
    return wrap(p, s, js, html, css)

# =========================================================== ESCENAS 39–47 · años después: la creciente, las palmas y el viejo en la última canoa
# ---------------------------------------------------------------- 39 · años después, una noche (las semillas se vuelven palmas mientras anochece)
def s39():
    p = "s39"; d = DUR[p]
    s = BG_ORI(p, "ori_amber", 39, 1130, sun_xy=(220, 760, 76), rays_on=False, domes=((860, 440, 300),)) + PLAYA(p, 1500, "ori_amber", 39, 0, grass=False, sand="#4a2a14")
    s += f'<g class="{p}-nt" opacity="0"><rect width="1080" height="1920" fill="#0a1638" opacity=".78"/>' + stars(p, 39, 90, 900) + '</g>' + f'<g class="{p}-mn" opacity="0">' + moon(p, 860, 640, 66) + '</g>'
    P = ((150, 1640, .92, 1), (390, 1580, .74, 4), (640, 1570, .7, 6), (900, 1650, .95, 2)); Q = ((270, 1800, .9), (760, 1790, .9), (520, 1700, .7))
    for k, (x, y, q, sd) in enumerate(P): s += f'<g transform="translate({x},{y})"><g class="{p}-g{k}">{PAL_MOR(p, 0, 0, q, "ori_noche", "mor", 620, sd)}</g></g>'
    for k, (x, y, q) in enumerate(Q): s += brote(f"{p}b{k}", x, y, q)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d) + MORJS(p, d, deg=2) + "".join(FT(f".{p}-g{k}", {"scale": .02, "svgOrigin": "0 0"}, {"scale": 1, "duration": 1.3, "ease": "power2.out"}, round(.05 + k * .12, 3)) for k in range(4)) + "".join(BROTA(f"{p}b{k}", .25 + k * .2, .8) for k in range(3))
    js += FT(f".{p}-nt", {"opacity": 0}, {"opacity": 1, "duration": 1.2, "ease": "sine.inOut"}, .45) + FT(f".{p}-mn", {"opacity": 0, "y": 160}, {"opacity": 1, "y": 0, "duration": 1.2, "ease": "sine.out"}, .55) + FT(f"#{p}-sun", {"y": 0}, {"y": 460, "opacity": 0, "duration": 1.0, "ease": "sine.in"}, .15)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 40 · el río se metió en las casas
def s40():
    p = "s40"; d = DUR[p]
    s = BG_ORI(p, "ori_noche", 40, 1120, stars_n=40, domes=((900, 420, 300),)) + CASA(p, 470, 1590, 1.35) + f'<g class="{p}-bk">' + '<g transform="translate(860,1660) rotate(12)"><path d="M-52 -62 L52 -62 L40 22 L-40 22Z" fill="#a8743a"/><path d="M-50 -40 L50 -40 M-46 -16 L46 -16" stroke="#6a4420" stroke-width="5"/></g></g>'
    s += VEC(f"{p}w", p, 400, 1800, 1.3, 3, "front", "scared", tint="night") + VEC(f"{p}n", p, 620, 1810, 1.5, 4, "front", "scared", tint="night") + LINT(p, 262, 1330, 1.1, 0)
    s += AGUA(p, 1720, "ori_noche", amp=26, op=.94) + rain(p, 40, 70)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d) + AGUAJS(p, d, amp=110) + FT(f".{p}-ag", {"y": 60}, {"y": -110, "duration": d, "ease": "sine.inOut"}, 0) + LLUVIA(p, d) + FLK(f".{p}-win", d, .72, 1.0, .14, 4) + FLK(f".{p}-lt", d, .5, .85, .13, 6) + FT(f".{p}-bk", {"x": 0, "y": 40}, {"x": 90, "y": -70, "duration": d, "ease": "sine.inOut"}, 0)
    js += VIVO(f"{p}w", d, 2.4, .8, (.7, 1.6)) + VIVO(f"{p}n", d, 2.6, .7, (1.1,)) + FT(f"#{p}w-aL", {"rotation": 60, "svgOrigin": "0 0"}, {"rotation": 146, "duration": .4, "ease": "back.out(1.4)"}, .02) + FT(f"#{p}n-aL", {"rotation": 10, "svgOrigin": "0 0"}, {"rotation": 70, "duration": .4, "ease": "power2.out"}, .3)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 41 · huyeron en canoas, sin ver la orilla (niebla y faroles)
def s41():
    p = "s41"; d = DUR[p]
    s = BG_ORI(p, "ori_noche", 41, 1100, stars_n=0, domes=(), jungle=False, fog_op=.4)
    G = (("a", [(2, -90, .92, "side"), (1, 90, .92, "front")], 330, 540, 1290, .72), ("b", [(0, -100, .95, "side"), (3, 70, .92, "front"), (4, 170, 1.1, "front")], 760, 620, 1540, 1.12))
    for k, (nm, who, x0, x1, y, q) in enumerate(G):
        sv, (lx, ly) = GCAN(f"{p}{nm}", p, who, 270, "night", True, k); s += sv.replace(f'<g id="{p}{nm}-sc">', f'<g id="{p}{nm}-sc">' + glowc(p, lx, ly, 300, "#ffbf5a", .5, 30 + k, "lt")) .replace('</g></g></g>', '</g></g></g>', 1)
        s = s[:-len('</g></g>')] + f'<path d="M{lx:.0f} {ly - 60:.0f} L{lx:.0f} -30" stroke="#3a2414" stroke-width="6"/>' + LINT(p, lx, ly, .9, k, "lz") + '</g></g>'
        if k == 0: s += "".join(bruma(p, x, y_, rx, 100, .55, 50 + j, "br2", "#8aa0c8") for j, (x, y_, rx) in enumerate(((240, 1330, 420), (820, 1300, 460))))
    s += "".join(bruma(p, x, y_, rx, 120, .5, 60 + j, "br3", "#8aa0c8") for j, (x, y_, rx) in enumerate(((160, 1700, 460), (900, 1740, 480)))) + rain(p, 41, 60)
    js = CAM(p, 1.0, 1.06, 0, 0, 0, 0) + ORIJS(p, d) + LLUVIA(p, d) + FT(f".{p}-br2", {"x": -90}, {"x": 110, "duration": d, "ease": "sine.inOut"}, 0) + FT(f".{p}-br3", {"x": 80}, {"x": -90, "duration": d, "ease": "sine.inOut"}, 0) + FLK(f".{p}-lt", d, .35, .6, .13, 3) + FLK(f".{p}-lz", d, .55, .85, .13, 5)
    for k, (nm, who, x0, x1, y, q) in enumerate(G):
        i = f"{p}{nm}"; js += MOVE(i, x1 - 90, x1, 0, d, y, y - 6, q, q) + ROCK(f"{i}c", d, 2.6, 1.1) + REMAR(f"{i}pd", d, -16, 24, .9) + BOGA(f"{i}w0", d, -64, -34, .9, 6) + "".join(VIVO(f"{i}w{n}", d, 3.0, .9, (.6 + n * .3, 2.0 + n * .2)) if n else BLINK(f"{i}w{n}", [.8, 2.1], 26 if who[0][3] == "side" else 0, -2) for n in range(len(who)))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 42 · y asomando del agua, una tras otra, las palmas
def s42():
    p = "s42"; d = DUR[p]
    s = BG_ORI(p, "ori_noche", 42, 1080, stars_n=50, domes=(), jungle=False, fog_op=.4)
    P = ((820, 1175, .30), (700, 1235, .46), (880, 1330, .70), (640, 1480, 1.0)); T4 = [T(p, 13, 1, -.05), T(p, 13, 4, -.1), T(p, 13, 6, -.1), T(p, 13, 8, -.1)]; order = (3, 2, 1, 0)
    for k, (x, y, q) in enumerate(P): s += EMERGE(p, k, x, y, q)
    s += "".join(bruma(p, x, y_, rx, 90, .45, 50 + j, "br2", "#8aa0c8") for j, (x, y_, rx) in enumerate(((880, 1240, 420), (400, 1400, 420))))
    s += MV(f"{p}k", curiara(f"{p}c", p, VEC(f"{p}w0", p, -110, 62, .95, 0, "side", "calm") + VEC(f"{p}w1", p, 70, 62, .92, 1, "back", "calm"), 290, "night", canalete(f"{p}pd", -30, -132, .7, 10)) + '<path d="M232 -170 L232 -40" stroke="#3a2414" stroke-width="7"/>' + LINT(p, 232, -110, 1.0, 0)) + AGUA(p, 1790, "ori_noche", amp=16)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d) + AGUAJS(p, d) + MORJS(p, d, deg=2) + MOVE(f"{p}k", 230, 330, 0, d, 1720, 1700, 1.15, 1.1) + ROCK(f"{p}c", d, 2) + REMAR(f"{p}pd", d, -14, 22, 1.0) + BOGA(f"{p}w0", d, -60, -34, 1.0) + BLINK(f"{p}w0", [.9, 2.4], 26, -2) + IDLE(f"{p}w1", d, 2, 1.2) + FLK(f".{p}-lt", d, .5, .85, .13, 6)
    js += FT(f"#{p}w1-aR", {"rotation": 0, "svgOrigin": "0 0"}, {"rotation": -122, "duration": .4, "ease": "back.out(1.6)"}, round(T4[0] + .25, 3)) + FT(f".{p}-br2", {"x": -80, "opacity": .55}, {"x": 90, "opacity": .2, "duration": d, "ease": "sine.inOut"}, 0) + "".join(ASOMA(p, order[k], t) for k, t in enumerate(T4))
    return wrap(p, s, js)

# ---------------------------------------------------------------- 43 · les marcaron el camino al cerro (la fila de palmas, vista desde lo alto, lleva a tierra firme)
def s43():
    p = "s43"; d = DUR[p]
    s = BG_ORI(p, "ori_madrug", 43, 1080, sun_xy=(560, 1010, 84), domes=((100, 340, 170), (1000, 320, 150)), jungle=False, fog_op=.26) + _dome(560, 1190, 660, 330, "#26304c", "#ffd0a0") + "".join(bruma(p, x, 1190, 330, 34, .55, 80 + j, "br2", "#d8a8b4") for j, x in enumerate((330, 790))) + scrim(p, 740, 1090, .5, "#141838")
    P = ((520, 1235, .22), (640, 1275, .27), (470, 1330, .33), (690, 1395, .42), (390, 1480, .54), (770, 1590, .70), (280, 1720, .88))
    pts = [(250, 1890), (430, 1740), (640, 1610), (500, 1500), (600, 1400), (560, 1320), (580, 1250), (560, 1190)]
    s += f'<path class="{p}-ca" d="M250 1890 C420 1760 720 1700 620 1570 C540 1470 660 1420 570 1330 C540 1290 590 1250 560 1190" pathLength="1" stroke="#ffe2a0" stroke-width="13" stroke-linecap="round" fill="none" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" opacity=".55"/>'
    for k, (x, y, q) in enumerate(P): s += EMERGE(p, k, x, y, q, "ori_madrug", 420, "#ffd98a")
    for k, (x, y, q) in enumerate(((560, 1560, .36), (590, 1390, .24))): s += MV(f"{p}k{k}", curiara(f"{p}c{k}", p, VEC(f"{p}w{k}a", p, -80, 62, .95, k, "back") + VEC(f"{p}w{k}b", p, 90, 62, .95, k + 1, "back"), 260, "dawn") + LINT(p, 200, -90, 1.2, k))
    js = CAMAT(p, 560, 1200, 1.0, 1.12, 560, 1200, 540, 1200) + ORIJS(p, d) + MORJS(p, d, deg=2) + "".join(ASOMA(p, 6 - k, .02 + k * .09, .3) for k in range(7)) + FT(f".{p}-ca", {"strokeDashoffset": 1.1}, {"strokeDashoffset": 0, "duration": 1.2, "ease": "sine.inOut"}, .25) + FLK(f".{p}-lt", d, .5, .85, .13, 6)
    js += MOVE(f"{p}k0", 640, 520, 0, d, 1620, 1490, .4, .32) + MOVE(f"{p}k1", 600, 570, 0, d, 1400, 1290, .24, .18) + ROCK(f"{p}c0", d, 2) + ROCK(f"{p}c1", d, 2)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 44 · el viejo iba en la última canoa
def s44():
    p = "s44"; d = DUR[p]
    s = BG_ORI(p, "ori_madrug", 44, 1120, sun_xy=(880, 1040, 86), domes=((900, 520, 260),), jungle=False) + scrim(p, 740, 1090, .5, "#141838")
    s += PAL_MOR(p, 130, 1420, .62, "ori_madrug", h=520, seed=3) + PAL_MOR(p, 560, 1300, .4, "ori_madrug", h=520, seed=5) + PAL_MOR(p, 760, 1240, .28, "ori_madrug", h=520, seed=7)
    for k, (x, y, q) in enumerate(((880, 1290, .34), (690, 1380, .5))): s += MV(f"{p}g{k}", curiara(f"{p}gc{k}", p, VEC(f"{p}g{k}a", p, -80, 62, .95, k + 2, "back") + VEC(f"{p}g{k}b", p, 90, 62, .95, k, "back"), 260, "dawn") + LINT(p, 200, -90, 1.1, 2 + k))
    s += ESTELA(p, 400, 1690, 560, col="#ffe0c8") + VCAN(f"{p}k", p, "front", "calm", tint="dawn", lamp=True, k=1) + AGUA(p, 1760, "ori_madrug", amp=14)
    js = CAM(p, 1.0, 1.08, 0, 0, 0, 0) + ORIJS(p, d) + AGUAJS(p, d) + MORJS(p, d) + MOVE(f"{p}g0", 850, 890, 0, d, 1290, 1274, .34, .3) + MOVE(f"{p}g1", 640, 730, 0, d, 1390, 1362, .52, .46) + ROCK(f"{p}gc0", d, 2) + ROCK(f"{p}gc1", d, 2)
    js += MOVE(f"{p}k", 330, 440, 0, d, 1650, 1642, 1.35, 1.35) + ROCK(f"{p}kc", d) + REMAR(f"{p}kpd", d, -14, 18, 1.3) + BOGA(f"{p}kv", d, -56, -30, 1.3, 4) + BLINK(f"{p}kv", [.7, 2.0]) + FT(f".{p}-es", {"x": -60}, {"x": 60, "duration": d, "ease": "none"}, 0) + FLK(f".{p}-lt", d, .5, .85, .13, 6)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 45 · lanzando semillas hacia atrás (de cerca, ya amanece)
def s45():
    p = "s45"; d = DUR[p]
    s = BG_ORI(p, "ori_oro", 45, 1140, sun_xy=(830, 760, 90), domes=((180, 420, 280),), jungle=True) + scrim(p, 740, 1110, .45, "#2a1c28") + PAL_MOR(p, 130, 1500, .62, "ori_oro", h=520, seed=3) + PAL_MOR(p, 960, 1480, .56, "ori_oro", h=520, seed=5)
    s += VCAN(f"{p}k", p, "front", "calm", basket=True) + AGUA(p, 1770, "ori_oro", amp=14)
    s += RINGS_SVG(p, 150, 1700, 2, "#fff3d0", "ra", 4) + RINGS_SVG(p, 260, 1640, 2, "#fff3d0", "rb", 4)
    s += "".join(f'<g class="{p}-sx{k}" opacity="0"><g transform="translate(420,1230)">{semilla(0, 0, 1.25)}</g></g>' for k in range(3))
    T0 = (.35, 1.05, 1.75); tg = ((150, 1700), (260, 1640), (90, 1650))
    js = CAMAT(p, 500, 1420, 1.0, 1.1, 500, 1420) + ORIJS(p, d) + AGUAJS(p, d) + MORJS(p, d) + MOVE(f"{p}k", 560, 610, 0, d, 1630, 1626, 1.62, 1.62) + ROCK(f"{p}kc", d) + REMAR(f"{p}kpd", d, -10, 12, 1.4) + VIVO(f"{p}kv", d, 1.6, 1.4, (.6, 1.9)) + ARMS(f"{p}kv", 20, -46)
    for k, t in enumerate(T0):
        js += FT(f"#{p}kv-aL", {"rotation": 20, "svgOrigin": "0 0"}, {"rotation": 162, "duration": .24, "ease": "power2.in", "immediateRender": k == 0}, round(t - .18, 3)) + TO(f"#{p}kv-aL", {"rotation": 20, "duration": .28, "ease": "sine.out"}, round(t + .18, 3))
        js += SET(f".{p}-sx{k}", {"opacity": 1}, t) + LANZA(f".{p}-sx{k}", t, tg[k][0] - 420, tg[k][1] - 1230, 240, .66, 0) + SET(f".{p}-sx{k}", {"opacity": 0}, round(t + .66, 3))
    js += RINGS_JS(p, 150, 1700, T0[0] + .64, 2, .25, 1.2, 3, .8, "ra", 1.0) + RINGS_JS(p, 260, 1640, T0[1] + .64, 2, .25, 1.2, 3, .8, "rb", 1.0)
    return wrap(p, s, js)

# ---------------------------------------------------------------- 46 · y tú… ¿qué estás sembrando para los que vienen detrás? (una semilla que brota en la mano abierta)
def s46():
    p = "s46"; d = DUR[p]
    s = BG_ORI(p, "ori_oro", 46, 1180, sun_xy=(190, 802, 76), domes=((860, 440, 300),)) + scrim(p, 740, 1110, .45, "#2a1c28") + glowc(p, 540, 1560, 520, "#ffe8a0", .6, 4, "au")
    s += palma(f"{p}m", 560, 1990, 1.75, 0, "#a06a45", "#6a4028") + brote(f"{p}b", 550, 1800, 2.3) + semilla(550, 1810, 2.0, 12) + TWINK(p, [(330, 1420, 1.1), (780, 1380, 1.3), (300, 1640, .9), (820, 1600, 1.0)])
    html, css = TITLE2(p, "¿QUÉ ESTÁS", "SEMBRANDO?", 292, 142, "#f6f1de", "#ffcf6e")
    js = CAM(p, 1.0, 1.1, 0, 0, 0, -20) + ORIJS(p, d) + GLOWPULSE(f".{p}-au", d, .35, .7, .9) + BROTA(f"{p}b", .7, 1.3) + TWJS(p, d, t0=.8) + FT(f"#{p}m", {"y": 40}, {"y": 0, "duration": .6, "ease": "power2.out"}, 0) + TIN(f"#{p}-t", T(p, 15, 2, -.1), d - .5)
    return wrap(p, s, js, html, css)

# ---------------------------------------------------------------- 47 · tarjeta final (insignia; cae una semilla de moriche y brota; la pantalla se funde a negro)
def s47():
    p = "s47"; d = DUR[p]
    s = BG_ORI(p, "ori_noche", 47, 1420, stars_n=140, domes=((160, 420, 230), (930, 420, 260))) + PLAYA(p, 1640, "ori_noche", 47, 0) + glowc(p, 540, 1600, 460, "#ffe08a", 0, 4, "au") + BADGE(p, 540, 654, .36)
    s += f'<g class="{p}-sm"><g transform="translate(540,1690)"><g id="{p}-sr">{semilla(0, 0, 1.6)}</g></g></g>' + brote(f"{p}b", 540, 1690, 1.75) + TWINK(p, [(390, 1500, 1.0), (700, 1460, 1.2), (430, 1390, .8), (660, 1600, .9)])
    html = (f'<div id="{p}-top"><span>¿QUÉ ESTÁS SEMBRANDO?</span></div><div id="{p}-name"><span class="n">SUSURROS DEL PUEBLO</span><span class="t">Leyendas y mitos de Latinoamérica</span></div><div id="{p}-black"></div>')
    css = (TITLE_CSS(f"#{p}-top", 330, 52, "#ffd98a") + TITLE_CSS(f"#{p}-name", 1110, 92) +
           f' #{p}-name {{ line-height:1.18; }} #{p}-name .t {{ font-size:34px; font-weight:400; letter-spacing:.2em; text-transform:uppercase; margin-top:12px; color:#c8d4ea; }} #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}')
    js = CAM(p, 1.0, 1.06, 0, 0, 0, -10) + ORIJS(p, d) + SWAY(f".{p}-gr", 1.4, d, "540 1935")
    js += FT(f".{p}-sm", {"y": -420, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .7, "ease": "bounce.out"}, 1.0) + FT(f"#{p}-sr", {"rotation": -200, "svgOrigin": "0 0"}, {"rotation": 14, "duration": .7, "ease": "power1.out"}, 1.0)
    js += BROTA(f"{p}b", 1.95, 1.6) + FT(f".{p}-au", {"opacity": 0}, {"opacity": .6, "duration": 1.0, "ease": "sine.out"}, 1.9) + TWJS(p, d, t0=2.3)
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



