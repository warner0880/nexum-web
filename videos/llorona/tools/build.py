#!/usr/bin/env python3
"""Genera index.html, compositions/*.html y assets/audio/{voice,bed}.wav de La Llorona."""
import json, math, os, random, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

LINES = [l.strip() for l in open(os.path.join(ROOT, "tools/guion.txt"), encoding="utf-8") if l.strip()]
def dur(path):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",path]).decode())
D = [dur(f"assets/audio/seg/{i+1:02d}.wav") for i in range(len(LINES))]
GAP = {4: 1.0, 9: 0.8, 10: 0.7}   # pausa extra DESPUÉS de la línea (índice base 0 -> 4 = línea 5)
starts, t = [], 0.45
for i, d in enumerate(D):
    starts.append(round(t, 3)); t += d + 0.5 + GAP.get(i, 0)
END = round(starts[-1] + D[-1] + 3.4, 2)
LAST_SPEECH_END = starts[-1] + D[-1]

# ---------------- audio ----------------
def build_audio():
    ins, fl, labels = [], [], []
    for i, s in enumerate(starts):
        ins += ["-i", f"assets/audio/seg/{i+1:02d}.wav"]
        fl.append(f"[{i}:a]adelay={int(s*1000)}|{int(s*1000)}[a{i}]"); labels.append(f"[a{i}]")
    fl.append("".join(labels) + f"amix=inputs={len(LINES)}:normalize=0,aecho=0.85:0.5:70|140:0.22|0.10,volume=1.6,apad=whole_dur={END}[v]")
    subprocess.check_call(["ffmpeg","-y","-loglevel","error",*ins,"-filter_complex",";".join(fl),"-map","[v]","-t",str(END),"-ar","44100","assets/audio/voice.wav"])
    # cama ambiente: viento (ruido marrón filtrado) + drone grave + golpe de susto
    scream = starts[10] + 1.3
    cmd = ["ffmpeg","-y","-loglevel","error",
      "-f","lavfi","-i",f"anoisesrc=d={END}:c=brown:r=44100:a=0.5",
      "-f","lavfi","-i",f"sine=f=55:d={END}:r=44100",
      "-f","lavfi","-i",f"sine=f=82.4:d={END}:r=44100",
      "-f","lavfi","-i","anoisesrc=d=1.6:c=pink:r=44100:a=0.9",
      "-filter_complex",
      f"[0:a]lowpass=f=520,highpass=f=80,tremolo=f=0.2:d=0.6,volume=0.9[w];"
      f"[1:a]volume=0.22[d1];[2:a]tremolo=f=0.1:d=0.8,volume=0.10[d2];"
      f"[3:a]highpass=f=1200,afade=t=in:d=0.05,afade=t=out:st=0.2:d=1.3,aecho=0.8:0.6:90:0.4,volume=0.55,adelay={int(scream*1000)}|{int(scream*1000)},apad=whole_dur={END}[s];"
      f"[w][d1][d2][s]amix=inputs=4:normalize=0,afade=t=in:d=2,afade=t=out:st={END-2.5}:d=2.5[o]",
      "-map","[o]","-t",str(END),"-ar","44100","assets/audio/bed.wav"]
    subprocess.check_call(cmd)

# ---------------- svg helpers ----------------
def rnd(seed): return random.Random(seed)

def stars(p, seed, n, ymax):
    r = rnd(seed); out = []
    for i in range(n):
        out.append(f'<circle cx="{r.randint(10,1070)}" cy="{r.randint(20,ymax)}" r="{r.choice([1.2,1.6,2.2,2.8])}" fill="#fff" opacity="{r.uniform(.35,.9):.2f}"/>')
    return f'<g id="{p}-stars">' + "".join(out) + "</g>"

def mount(pts, fill, base=1920):
    d = "M" + " L".join(f"{x} {y}" for x, y in pts) + f" L{pts[-1][0]} {base} L{pts[0][0]} {base}Z"
    return f'<path d="{d}" fill="{fill}"/>'

def moon(p, cx, cy, r):
    return (f'<g id="{p}-moon"><circle cx="{cx}" cy="{cy}" r="{r*2.6}" fill="url(#{p}-mglow)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#f6f1de"/>'
            f'<circle cx="{cx-r*.3}" cy="{cy-r*.2}" r="{r*.18}" fill="#000" opacity=".06"/>'
            f'<circle cx="{cx+r*.35}" cy="{cy+r*.25}" r="{r*.26}" fill="#000" opacity=".05"/>'
            f'<circle cx="{cx+r*.1}" cy="{cy-r*.5}" r="{r*.12}" fill="#000" opacity=".05"/></g>')

def defs(p, sky=("#070b1a","#16224a"), moonc="#f6f1de"):
    return (f'<defs><linearGradient id="{p}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky[0]}"/><stop offset="1" stop-color="{sky[1]}"/></linearGradient>'
            f'<radialGradient id="{p}-mglow"><stop offset="0" stop-color="{moonc}" stop-opacity=".55"/><stop offset="1" stop-color="{moonc}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="{p}-dress" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#b9c8de"/></linearGradient>'
            f'<filter id="{p}-glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9"/></filter>'
            f'<filter id="{p}-blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="28"/></filter></defs>')

def river(p, y0, c1="#0b1a33", c2="#12294a", mx=None):
    out = [f'<defs><linearGradient id="{p}-rv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c2}"/><stop offset="1" stop-color="{c1}"/></linearGradient></defs>',
           f'<rect id="{p}-river" x="0" y="{y0}" width="1080" height="{1920-y0}" fill="url(#{p}-rv)"/>']
    if mx is not None:
        for i in range(9):
            w = 150 - i*14
            out.append(f'<rect class="{p}-refl" x="{mx-w/2}" y="{y0+18+i*30}" width="{w}" height="9" rx="4" fill="#f6f1de" opacity="{0.5-i*.04:.2f}"/>')
    r = rnd(y0)
    out.append(f'<g id="{p}-waves">')
    for i in range(14):
        y = y0 + 40 + i*(1920-y0-60)/14; x = r.randint(-40, 900); w = r.randint(120, 320)
        out.append(f'<path d="M{x} {y:.0f} q{w/4} -9 {w/2} 0 t{w/2} 0" stroke="#9fb7d9" stroke-opacity=".22" stroke-width="3" fill="none" stroke-linecap="round"/>')
    out.append("</g>")
    return "".join(out)

def fog(p, ys, op=.16, color="#cfd9e8"):
    r = rnd(len(p)*7); out = [f'<g id="{p}-fog" filter="url(#{p}-blur)">']
    for i, y in enumerate(ys):
        out.append(f'<ellipse class="{p}-fogb" cx="{r.randint(100,980)}" cy="{y}" rx="{r.randint(300,460)}" ry="{r.randint(60,95)}" fill="{color}" opacity="{op}"/>')
    out.append("</g>")
    return "".join(out)

def reeds(p, y, n, seed, color="#04070f", h=(200, 420), x0=0, x1=1080):
    r = rnd(seed); out = [f'<g id="{p}-reeds">']
    for i in range(n):
        x = r.randint(x0, x1); hh = r.randint(*h); lean = r.randint(-30, 30)
        out.append(f'<path class="{p}-reed" d="M{x} {y} Q{x+lean/2} {y-hh/2} {x+lean} {y-hh}" stroke="{color}" stroke-width="{r.randint(5,9)}" fill="none" stroke-linecap="round"/>')
    out.append("</g>")
    return "".join(out)

def corn(p, y0, y1, seed, color="#0c2a26", n=26, leaf="#103833", w=6):
    r = rnd(seed); out = [f'<g class="{p}-corn">']
    for i in range(n):
        x = r.randint(-20, 1100); top = y0 + r.randint(0, 120)
        out.append(f'<path d="M{x} {y1} L{x} {top}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="round"/>')
        for k in range(4):
            yy = top + 30 + k*((y1-top)/5); s = 1 if k % 2 == 0 else -1
            out.append(f'<path d="M{x} {yy:.0f} q{s*45} -34 {s*85} {r.randint(-6,28)}" stroke="{leaf}" stroke-width="{w-1}" fill="none" stroke-linecap="round"/>')
        out.append(f'<ellipse cx="{x+8}" cy="{top+r.randint(50,90)}" rx="7" ry="22" fill="#c9b36a" opacity=".55"/>')
    out.append("</g>")
    return "".join(out)

def rancho(p, x, y, s=1, lit=True):
    return (f'<g id="{p}-rancho" transform="translate({x},{y}) scale({s})"><rect x="-150" y="-150" width="300" height="150" fill="#d8c3a0"/>'
            f'<path d="M-185 -150 L0 -270 L185 -150Z" fill="#7a3b2a"/><rect x="-30" y="-95" width="60" height="95" fill="#5a3a22"/>'
            f'<rect id="{p}-win" x="70" y="-110" width="50" height="50" fill="{"#ffcf6b" if lit else "#3a3a44"}"/>'
            f'<rect x="-110" y="-110" width="50" height="50" fill="{"#ffcf6b" if lit else "#3a3a44"}" opacity=".9"/>'
            + (f'<ellipse cx="95" cy="-85" rx="90" ry="70" fill="#ffcf6b" opacity=".22" filter="url(#{p}-glow)"/>' if lit else "") + '</g>')

def eyes(dx, y, r=10, pr=4.5, look=0):
    return (f'<circle cx="{-dx}" cy="{y}" r="{r}" fill="#fff"/><circle cx="{dx}" cy="{y}" r="{r}" fill="#fff"/>'
            f'<circle cx="{-dx+look}" cy="{y}" r="{pr}" fill="#1a1410"/><circle cx="{dx+look}" cy="{y}" r="{pr}" fill="#1a1410"/>')

def campesino(i, x, y, s=1, hat=True, hair="#2b2420", shirt="#e9e3d3", lantern=False, flip=1, look=2, scared=False):
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s*flip},{s})"><g id="{i}">'
    g += '<rect x="-25" y="-98" width="21" height="98" rx="9" fill="#3a2f2a"/><rect x="4" y="-98" width="21" height="98" rx="9" fill="#3a2f2a"/>'
    g += '<ellipse cx="-17" cy="0" rx="19" ry="8" fill="#1d1612"/><ellipse cx="17" cy="0" rx="19" ry="8" fill="#1d1612"/>'
    g += f'<rect x="-37" y="-208" width="74" height="122" rx="28" fill="{shirt}"/>'
    g += f'<path d="M-35 -190 q-20 55 -8 105" stroke="{shirt}" stroke-width="19" fill="none" stroke-linecap="round"/><path d="M35 -190 q20 55 8 105" stroke="{shirt}" stroke-width="19" fill="none" stroke-linecap="round"/>'
    g += '<circle cx="-43" cy="-84" r="11" fill="#b9795a"/><circle cx="43" cy="-84" r="11" fill="#b9795a"/>'
    g += '<circle cx="0" cy="-243" r="37" fill="#b9795a"/>'
    if not hat:
        g += f'<path d="M-38 -246 q0 -44 38 -44 q38 0 38 44 q-19 -18 -38 -18 q-19 0 -38 18z" fill="{hair}"/>'
    g += eyes(14, -242, 11 if scared else 10, 3.6 if scared else 4.6, look)
    g += ('<ellipse cx="0" cy="-218" rx="7" ry="9" fill="#5a2a22"/>' if scared else '<path d="M-9 -219 q9 6 18 0" stroke="#5a2a22" stroke-width="3.5" fill="none" stroke-linecap="round"/>')
    if hat:
        g += '<ellipse cx="0" cy="-268" rx="68" ry="13" fill="#c9a46a"/><path d="M-39 -268 q2 -44 39 -44 q37 0 39 44z" fill="#d8b47a"/><rect x="-39" y="-279" width="78" height="10" fill="#5a3b22"/>'
    if lantern:
        g += (f'<path d="M43 -86 L58 -60" stroke="#3a2f2a" stroke-width="4"/><g id="{i}-lamp"><circle cx="60" cy="-48" r="70" fill="#ffcf6b" opacity=".25" filter="url(#{i[:2]}-glow)"/>'
              '<rect x="48" y="-62" width="24" height="30" rx="4" fill="#ffd77a"/><rect x="46" y="-66" width="28" height="5" fill="#3a2f2a"/><rect x="46" y="-33" width="28" height="5" fill="#3a2f2a"/></g>')
    return g + "</g></g>"

HAIR = "#08080d"
def llorona(i, x, y, s=1, mode="back", p="x"):
    """mode: back (de espaldas) | void (rostro vacío)"""
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s})"><g id="{i}">'
    g += f'<path d="M-34 -235 L34 -235 C44 -170 70 -90 90 -6 q-15 14 -30 0 q-15 14 -30 0 q-15 14 -30 0 q-15 14 -30 0 q-15 14 -30 0 q-15 14 -30 0 C-70 -90 -44 -170 -34 -235Z" fill="#dce8ff" opacity=".55" filter="url(#{p}-glow)"/>'
    g += f'<path d="M-46 -300 C-72 -240 -82 -120 -62 -4 L62 -4 C82 -120 72 -240 46 -300Z" fill="{HAIR}"/>'
    g += f'<path d="M-34 -235 L34 -235 C44 -170 70 -90 90 -6 q-15 14 -30 0 q-15 14 -30 0 q-15 14 -30 0 q-15 14 -30 0 q-15 14 -30 0 q-15 14 -30 0 C-70 -90 -44 -170 -34 -235Z" fill="url(#{p}-dress)"/>'
    if mode == "back":
        g += f'<path d="M-40 -270 C-44 -330 44 -330 40 -270 C46 -170 34 -100 0 -86 C-34 -100 -46 -170 -40 -270Z" fill="{HAIR}"/>'
    else:
        g += '<path d="M-34 -222 q-30 80 -14 150" stroke="#e7edf5" stroke-width="15" fill="none" stroke-linecap="round"/><path d="M34 -222 q30 80 14 150" stroke="#e7edf5" stroke-width="15" fill="none" stroke-linecap="round"/>'
        g += f'<circle cx="0" cy="-262" r="33" fill="#d9e1ea"/><path d="M-40 -270 C-44 -336 44 -336 40 -270 C34 -300 20 -306 0 -306 C-20 -306 -34 -300 -40 -270Z" fill="{HAIR}"/>'
        g += '<ellipse cx="0" cy="-258" rx="23" ry="28" fill="#030308"/>'
    return g + "</g></g>"

def maria(i, x, y, s=1, look=0):
    g = f'<g id="{i}-pos" transform="translate({x},{y}) scale({s})"><g id="{i}">'
    g += f'<path d="M-44 -290 C-70 -230 -76 -130 -58 -70 L58 -70 C76 -130 70 -230 44 -290Z" fill="{HAIR}"/>'
    g += '<path d="M-32 -205 L32 -205 C40 -150 62 -70 82 -4 q-14 12 -28 0 q-14 12 -28 0 q-14 12 -28 0 q-14 12 -28 0 q-14 12 -28 0 q-14 12 -28 0 C-62 -70 -40 -150 -32 -205Z" fill="#a8452f"/>'
    g += '<rect x="-30" y="-215" width="60" height="55" rx="18" fill="#efe4cf"/>'
    g += '<path d="M-30 -200 q-22 50 -10 100" stroke="#efe4cf" stroke-width="16" fill="none" stroke-linecap="round"/><path d="M30 -200 q22 50 10 100" stroke="#efe4cf" stroke-width="16" fill="none" stroke-linecap="round"/>'
    g += '<circle cx="0" cy="-248" r="33" fill="#c58a68"/>'
    g += f'<path d="M-38 -250 C-40 -296 40 -296 38 -250 C28 -276 14 -280 0 -280 C-14 -280 -28 -276 -38 -250Z" fill="{HAIR}"/>'
    g += f'<circle cx="-12" cy="-246" r="4.2" fill="#1a1410" transform="translate({look},0)"/><circle cx="12" cy="-246" r="4.2" fill="#1a1410" transform="translate({look},0)"/>'
    g += '<path d="M-19 -256 q7 -5 13 -1 M19 -256 q-7 -5 -13 -1" stroke="#1a1410" stroke-width="2.5" fill="none"/><path d="M-8 -228 q8 -5 16 0" stroke="#6a2a22" stroke-width="3" fill="none" stroke-linecap="round"/>'
    return g + "</g></g>"

def kid(i, x, y, s=1, color="#c9a46a"):
    return (f'<g id="{i}-pos" transform="translate({x},{y}) scale({s})"><g id="{i}"><path d="M-22 -110 L22 -110 L32 0 L-32 0Z" fill="{color}"/>'
            f'<circle cx="0" cy="-138" r="26" fill="#c58a68"/><path d="M-27 -140 q0 -34 27 -34 q27 0 27 34 q-14 -12 -27 -12 q-13 0 -27 12z" fill="{HAIR}"/></g></g>')

def rings(p, cx, cy, n, color="#dce8ff"):
    return "".join(f'<circle class="{p}-ring" id="{p}-ring{k}" cx="{cx}" cy="{cy}" r="60" fill="none" stroke="{color}" stroke-width="4" vector-effect="non-scaling-stroke" opacity="0"/>' for k in range(n))

# ---------------- escenas ----------------
SCENES = []   # (id, first_line, last_line)
SCENE_DEF = [("s1",0,0),("s2",1,2),("s3",3,4),("s4",5,7),("s5",8,9),("s6",10,10),("s7",11,11),("s8",12,12)]
sc_start = {}; sc_dur = {}
for k,(sid,a,b) in enumerate(SCENE_DEF):
    st = 0.0 if k == 0 else round(starts[a] - 0.35, 3)
    nxt = round(starts[SCENE_DEF[k+1][1]] - 0.35, 3) if k+1 < len(SCENE_DEF) else END
    sc_start[sid] = st
    sc_dur[sid] = round((nxt - st) + (0.45 if k+1 < len(SCENE_DEF) else 0), 3)

def wrap(sid, svg, js, extra_html="", extra_css=""):
    d = sc_dur[sid]
    fade_in = "" if sid == "s1" else f'tl.fromTo("#{sid}-cam", {{opacity:0}}, {{opacity:1, duration:0.45, ease:"power1.out"}}, 0);'
    return f'''<template>
  <style>
    #root {{ position:absolute; inset:0; overflow:hidden; background:#04060d; }}
    #{sid}-cam {{ position:absolute; left:0; top:0; width:1080px; height:1920px; transform-origin:50% 55%; }}
    #{sid}-cam svg {{ display:block; }}
    {extra_css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920">
    <div id="{sid}-cam">{svg}</div>
    {extra_html}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {fade_in}
    {js}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
'''

def svgw(inner): return f'<svg viewBox="0 0 1080 1920" width="1080" height="1920" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'

def cam(sid, z0=1.0, z1=1.1, x0=0, x1=0, y0=0, y1=0):
    return f'tl.fromTo("#{sid}-cam",{{scale:{z0},x:{x0},y:{y0}}},{{scale:{z1},x:{x1},y:{y1},duration:{sc_dur[sid]},ease:"none"}},0);'

def fogjs(p, d, amp=140):
    return f'tl.fromTo(".{p}-fogb", {{x:-{amp//2}}}, {{x:{amp//2}, duration:{d}, ease:"none"}}, 0);'

def make_s1():
    p="s1"; d=sc_dur[p]
    svg = defs(p) + f'<rect width="1080" height="1920" fill="url(#{p}-sky)"/>' + stars(p, 11, 70, 900)
    svg += moon(p, 790, 800, 105)
    svg += mount([(0,1020),(160,930),(300,990),(470,880),(640,980),(820,900),(1080,1000)], "#0d1430")
    svg += mount([(0,1110),(200,1040),(380,1090),(600,1020),(860,1090),(1080,1040)], "#10193a")
    svg += river(p, 1110, "#07122a", "#13294d", 760)
    svg += f'<g id="{p}-far" opacity="0"><path d="M-9 0 L9 0 L16 -62 L-16 -62Z" fill="#e8eef8" transform="translate(330 1110) scale(.9)"/><circle cx="330" cy="1045" r="9" fill="#e8eef8"/><path d="M322 1038 q-6 36 -2 56 M338 1038 q6 36 2 56" stroke="{HAIR}" stroke-width="6" fill="none"/></g>'
    svg += fog(p, [1130, 1250, 1500], .18)
    svg += reeds(p, 1920, 22, 3, "#03060d", (380, 760), 0, 1080)
    svg += reeds(p, 1920, 8, 5, "#02040a", (700, 1000), 0, 1080)
    html = f'<div id="{p}-title"><span class="t1">LA LLORONA</span><span class="t2">Leyenda de Colombia</span></div>'
    css = f'''#{p}-title {{ position:absolute; left:0; right:0; top:330px; text-align:center; font-family:"Oswald",sans-serif; color:#f6f1de; text-shadow:0 6px 30px rgba(0,0,0,.8); }}
    #{p}-title .t1 {{ display:block; font-size:128px; font-weight:700; letter-spacing:.06em; }}
    #{p}-title .t2 {{ display:block; font-size:42px; font-weight:400; letter-spacing:.32em; text-transform:uppercase; margin-top:6px; color:#c8d4ea; }}'''
    js = cam(p, 1.0, 1.1, 0, -20) + fogjs(p, d)
    js += f'tl.fromTo("#{p}-title", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.5, ease:"power2.out"}}, 0.05);'
    js += f'tl.to("#{p}-title", {{opacity:0, duration:0.5, ease:"power1.in"}}, {d-0.9});'
    js += f'tl.fromTo("#{p}-far", {{opacity:0}}, {{opacity:.95, duration:1.2, ease:"power1.inOut"}}, 1.4);'
    js += f'tl.fromTo("#{p}-moon", {{opacity:.8}}, {{opacity:1, duration:{d}, ease:"sine.inOut"}}, 0);'
    js += f'tl.fromTo(".{p}-refl", {{x:-8}}, {{x:8, duration:{d}, ease:"sine.inOut"}}, 0);'
    js += f'tl.to("#{p}-reeds", {{rotation:1.4, svgOrigin:"540 1920", duration:{d}, ease:"sine.inOut"}}, 0);'
    return wrap(p, svgw(svg), js, html, css)

def make_s2():
    p="s2"; d=sc_dur[p]
    svg = defs(p, ("#2a1d4a","#e08a4a")) + f'<rect width="1080" height="1920" fill="url(#{p}-sky)"/>'
    svg += f'<circle cx="300" cy="900" r="110" fill="#ffd9a0" opacity=".9"/><circle cx="300" cy="900" r="230" fill="#ffd9a0" opacity=".16"/>'
    svg += mount([(0,980),(180,760),(330,900),(520,700),(700,880),(900,740),(1080,900)], "#4a2f4f")
    svg += mount([(0,1080),(240,900),(430,1020),(640,860),(860,1000),(1080,930)], "#2f2145")
    svg += f'<rect y="1180" width="1080" height="740" fill="#2b2231"/><path d="M0 1240 Q540 1180 1080 1250 L1080 1920 L0 1920Z" fill="#3a2a2a"/>'
    svg += corn(p, 1220, 1500, 21, "#1d2a1e", 16, "#243628") + rancho(p, 760, 1500, 1.35)
    svg += f'<path d="M0 1920 C250 1760 500 1700 700 1500 L840 1500 C660 1740 420 1840 380 1920Z" fill="#5a4332"/>'
    svg += maria("s2m", 400, 1760, 1.7)
    svg += f'<rect id="{p}-vig" width="1080" height="1920" fill="#000" opacity="0"/>'
    js = cam(p, 1.0, 1.12, 0, -30, 0, -20)
    js += f'tl.fromTo("#s2m", {{x:-30}}, {{x:60, duration:{d}, ease:"sine.inOut"}}, 0);'
    js += f'tl.fromTo("#{p}-win", {{opacity:1}}, {{opacity:.7, duration:.6, ease:"sine.inOut"}}, 1.5);tl.to("#{p}-win", {{opacity:1, duration:.6}}, 2.2);'
    js += f'tl.to("#{p}-vig", {{opacity:.35, duration:{d}, ease:"none"}}, 0);'
    return wrap(p, svgw(svg), js)

def make_s3():
    p="s3"; d=sc_dur[p]
    svg = defs(p, ("#05070f","#101b3c")) + f'<rect width="1080" height="1920" fill="url(#{p}-sky)"/>' + stars(p, 5, 80, 800)
    svg += moon(p, 540, 640, 170)
    svg += mount([(0,1180),(220,1100),(460,1160),(720,1090),(1080,1170)], "#0b1230")
    svg += river(p, 1160, "#050c1c", "#10234a", 540)
    svg += '<path d="M0 1920 L0 1560 C200 1520 400 1560 520 1600 C380 1700 200 1800 0 1920Z" fill="#0a0e18"/>'
    svg += rings(p, 600, 1500, 4, "#a9c4ee")
    svg += maria("s3m", 170, 1590, 1.35)
    svg += kid("s3k1", 290, 1620, 1.1, "#c9a46a") + kid("s3k2", 350, 1640, 0.95, "#8a5a3a")
    svg += fog(p, [1250, 1420], .14)
    svg += reeds(p, 1920, 18, 9, "#02040a", (300, 650), 560, 1080)
    js = cam(p, 1.0, 1.13, 0, 0, 0, -40) + fogjs(p, d, 100)
    t5 = starts[4] - sc_start[p]
    js += f'tl.fromTo("#s3m", {{x:0}}, {{x:70, duration:{t5}, ease:"sine.inOut"}}, 0);'
    js += f'tl.fromTo("#s3k1", {{x:0}}, {{x:120, duration:{t5}, ease:"sine.inOut"}}, 0.4);tl.fromTo("#s3k2", {{x:0}}, {{x:120, duration:{t5}, ease:"sine.inOut"}}, 0.4);'
    js += f'tl.to(["#s3k1","#s3k2"], {{opacity:0, y:30, duration:1.1, ease:"power1.in"}}, {t5-0.2});'
    js += f'tl.to("#s3m", {{opacity:0, duration:1.4, ease:"power1.inOut"}}, {t5+0.6});'
    js += f'tl.fromTo(".{p}-ring", {{scale:.3, opacity:0, svgOrigin:"600 1500"}}, {{scale:5, opacity:.6, duration:2.4, stagger:.7, ease:"power1.out", immediateRender:false}}, {t5-0.1});'
    js += f'tl.to(".{p}-ring", {{opacity:0, duration:.8, stagger:.7, ease:"power1.in"}}, {t5+1.3});'
    return wrap(p, svgw(svg), js)

def make_s4():
    p="s4"; d=sc_dur[p]
    svg = defs(p, ("#04060e","#0e1a3a")) + f'<rect width="1080" height="1920" fill="url(#{p}-sky)"/>' + stars(p, 8, 90, 900)
    svg += moon(p, 220, 380, 90)
    svg += mount([(0,1130),(260,1050),(520,1110),(780,1040),(1080,1120)], "#09112a")
    svg += river(p, 1120, "#050b1a", "#0e2146", 220)
    svg += rings(p, 540, 1130, 5, "#cfe0ff")
    svg += llorona("s4l", 540, 1500, 2.15, "back", p)
    svg += fog(p, [1180, 1330, 1520, 1700], .2)
    svg += reeds(p, 1920, 20, 13, "#02040a", (300, 720))
    js = cam(p, 1.0, 1.16, 0, 0, 0, -30) + fogjs(p, d, 180)
    js += f'tl.fromTo("#s4l", {{y:90, opacity:0}}, {{y:0, opacity:1, duration:1.8, ease:"power2.out"}}, 0.6);'
    js += f'tl.fromTo("#s4l", {{rotation:-1.6, svgOrigin:"0 -4"}}, {{rotation:1.6, duration:{d-0.6}, ease:"sine.inOut"}}, 0.6);'
    js += f'tl.fromTo(".{p}-ring", {{scale:.3, opacity:0, svgOrigin:"540 1130"}}, {{scale:7, opacity:.55, duration:3.2, stagger:1.1, ease:"power1.out", immediateRender:false}}, 1.2);'
    js += f'tl.to(".{p}-ring", {{opacity:0, duration:1.0, stagger:1.1, ease:"power1.in"}}, 3.0);'
    js += f'tl.to("#{p}-reeds", {{rotation:2, svgOrigin:"540 1920", duration:{d}, ease:"sine.inOut"}}, 0);'
    return wrap(p, svgw(svg), js)

def make_s5():
    p="s5"; d=sc_dur[p]
    tturn = starts[9] + D[9]*0.55 - sc_start[p]
    svg = defs(p, ("#03050c","#0f1b3a")) + f'<rect width="1080" height="1920" fill="url(#{p}-sky)"/>' + stars(p, 17, 60, 760)
    svg += moon(p, 860, 420, 100)
    svg += mount([(0,1080),(250,1000),(520,1060),(800,980),(1080,1050)], "#09112a")
    svg += f'<g id="{p}-back">' + corn(p, 960, 1500, 31, "#071a1a", 30, "#0a2624", 5) + '</g>'
    svg += f'<rect y="1480" width="1080" height="440" fill="#0c0f16"/><path d="M0 1920 C300 1720 600 1640 1080 1600 L1080 1650 C700 1700 420 1780 340 1920Z" fill="#2a2420"/>'
    svg += llorona("s5l", 820, 1630, 1.55, "back", p)
    svg += campesino("s5a", 260, 1790, 1.55, True, lantern=True, look=3)
    svg += f'<g id="{p}-front">' + corn(p, 1250, 1920, 41, "#030c0d", 16, "#05191a", 9) + '</g>'
    svg += fog(p, [1450, 1650], .14)
    js = cam(p, 1.0, 1.1, 0, -30, 0, -20)
    js += f'tl.fromTo("#{p}-back", {{x:30}}, {{x:-40, duration:{d}, ease:"none"}}, 0);tl.fromTo("#{p}-front", {{x:60}}, {{x:-120, duration:{d}, ease:"none"}}, 0);'
    nsteps = int(tturn/0.55)
    js += f'tl.fromTo("#s5a", {{x:0}}, {{x:300, duration:{tturn}, ease:"none"}}, 0);'
    js += f'tl.fromTo("#s5a", {{y:0}}, {{y:-9, duration:0.275, ease:"sine.inOut", repeat:{nsteps*2-1}, yoyo:true}}, 0);'
    js += f'tl.fromTo("#s5a-lamp", {{opacity:.8}}, {{opacity:1, duration:.14, ease:"none", repeat:{int(d/.14)}, yoyo:true}}, 0);'
    # giro de la llorona: se aplasta, cambia a vacío, se ensancha
    front = llorona("s5f", 820, 1630, 1.55, "void", p)
    js += f'tl.to("#s5l", {{scaleX:0.02, duration:0.9, ease:"power2.in", transformOrigin:"0px 0px"}}, {tturn});'
    js += f'tl.set("#s5l-pos", {{opacity:0}}, {tturn+0.9});tl.set("#s5f-pos", {{opacity:1}}, {tturn+0.9});'
    js += f'tl.fromTo("#s5f", {{scaleX:0.02}}, {{scaleX:1, duration:0.9, ease:"power2.out", transformOrigin:"0px 0px", immediateRender:false}}, {tturn+0.9});'
    js += f'tl.to("#s5a", {{x:"+=0"}}, {tturn});'
    svg_final = svg.replace(f'<g id="{p}-front">', front.replace('id="s5f-pos"', 'id="s5f-pos" opacity="0"') + f'<g id="{p}-front">', 1)
    return wrap(p, svgw(svg_final), js)

def make_s6():
    p="s6"; d=sc_dur[p]
    svg = defs(p, ("#020309","#0a1228")) + f'<rect width="1080" height="1920" fill="url(#{p}-sky)"/>'
    svg += f'<circle cx="540" cy="860" r="520" fill="url(#{p}-mglow)" opacity=".5"/>'
    svg += rings(p, 540, 880, 5, "#e8f0ff")
    svg += f'<path d="M110 1920 C60 1500 20 1000 220 640 C330 440 750 440 860 640 C1060 1000 1020 1500 970 1920Z" fill="{HAIR}"/>'
    svg += '<path d="M300 1920 C320 1700 420 1560 540 1560 C660 1560 760 1700 780 1920Z" fill="#dfe8f5"/>'
    svg += '<ellipse cx="540" cy="1000" rx="215" ry="300" fill="#d6dfe9"/>'
    svg += f'<path d="M320 880 C330 560 750 560 760 880 C720 760 640 720 540 720 C440 720 360 760 320 880Z" fill="{HAIR}"/>'
    svg += f'<g id="{p}-void"><ellipse cx="540" cy="1000" rx="170" ry="245" fill="#02020a"/><ellipse id="{p}-mouth" cx="540" cy="1110" rx="70" ry="120" fill="#000"/></g>'
    svg += f'<rect id="{p}-flash" width="1080" height="1920" fill="#fff" opacity="0"/>'
    js = cam(p, 1.0, 1.22, 0, 0, 0, 30)
    js += f'tl.fromTo("#{p}-void", {{opacity:0}}, {{opacity:1, duration:1.2, ease:"power2.in"}}, 0.2);'
    ts = 1.3
    js += f'tl.fromTo("#{p}-mouth", {{scaleY:.15, scaleX:.5, svgOrigin:"540 1030"}}, {{scaleY:1.15, scaleX:1.15, duration:.35, ease:"back.out(2)"}}, {ts});'
    js += f'tl.fromTo("#{p}-flash", {{opacity:0}}, {{opacity:.9, duration:.06}}, {ts}); tl.to("#{p}-flash", {{opacity:0, duration:.5, ease:"power2.out"}}, {ts+.06});'
    js += f'tl.fromTo(".{p}-ring", {{scale:.4, opacity:0, svgOrigin:"540 1030"}}, {{scale:6, opacity:.7, duration:1.8, stagger:.25, ease:"power1.out", immediateRender:false}}, {ts});'
    js += f'tl.to(".{p}-ring", {{opacity:0, duration:.6, stagger:.25}}, {ts+.9});'
    for k in range(10):
        js += f'tl.to("#{p}-cam", {{x:{(-1)**k*14}, y:{(-1)**(k//2)*9}, duration:.05}}, {ts+.05*k});'
    return wrap(p, svgw(svg), js)

def make_s7():
    p="s7"; d=sc_dur[p]
    svg = defs(p, ("#53658a","#f0d0b0")) + f'<rect width="1080" height="1920" fill="url(#{p}-sky)"/>'
    svg += f'<circle cx="540" cy="1080" r="120" fill="#fff2d8" opacity=".85"/><circle cx="540" cy="1080" r="300" fill="#fff2d8" opacity=".15"/>'
    svg += mount([(0,1160),(260,1020),(520,1110),(780,1000),(1080,1100)], "#5c6b8a")
    svg += river(p, 1180, "#6f86a8", "#c3cfdc", 540)
    svg += '<path d="M0 1920 L0 1500 C220 1480 520 1560 700 1650 C560 1760 280 1840 0 1920Z" fill="#2b2a2e"/><ellipse cx="250" cy="1620" rx="150" ry="70" fill="#3b3a40"/>'
    svg += campesino("s7a", 250, 1690, 1.5, False, hair="#f2f2f2", scared=True, look=4)
    svg += fog(p, [1260, 1420], .3, "#f5eee4")
    svg += reeds(p, 1920, 16, 29, "#1c1d22", (260, 560), 600, 1080)
    js = cam(p, 1.12, 1.0, 0, 0, -30, 0) + fogjs(p, d, 140)
    js += f'tl.fromTo("#s7a", {{y:6}}, {{y:-2, duration:{d}, ease:"sine.inOut"}}, 0);'
    js += f'tl.fromTo(".{p}-refl", {{x:-8}}, {{x:8, duration:{d}, ease:"sine.inOut"}}, 0);'
    return wrap(p, svgw(svg), js)

def make_s8():
    p="s8"; d=sc_dur[p]
    tl_ = starts[12] + D[12]*0.62 - sc_start[p]
    svg = defs(p, ("#04060f","#101c3e")) + f'<rect width="1080" height="1920" fill="url(#{p}-sky)"/>' + stars(p, 41, 90, 900)
    svg += moon(p, 540, 560, 150)
    svg += mount([(0,1100),(240,1030),(520,1090),(800,1020),(1080,1090)], "#0a1230")
    svg += river(p, 1100, "#050b1a", "#102248", 540)
    svg += f'<g id="{p}-far" opacity="0"><path d="M-9 0 L9 0 L16 -62 L-16 -62Z" fill="#e8eef8" transform="translate(760 1100) scale(1.1)"/><circle cx="760" cy="1025" r="10" fill="#e8eef8"/><path d="M751 1017 q-7 42 -2 66 M769 1017 q7 42 2 66" stroke="{HAIR}" stroke-width="7" fill="none"/></g>'
    svg += rings(p, 540, 1340, 4, "#a9c4ee")
    svg += fog(p, [1150, 1300, 1560], .2)
    svg += reeds(p, 1920, 24, 51, "#02040a", (300, 760))
    html = f'<div id="{p}-end">Ay, mis hijos…</div><div id="{p}-black"></div>'
    css = f'''#{p}-end {{ position:absolute; left:0; right:0; top:700px; text-align:center; font-family:"Oswald",sans-serif; font-weight:600; font-size:120px; letter-spacing:.04em; color:#eaf0ff; text-shadow:0 0 36px rgba(160,190,255,.8), 0 6px 26px rgba(0,0,0,.9); opacity:0; }}
    #{p}-black {{ position:absolute; inset:0; background:#000; opacity:0; }}'''
    js = cam(p, 1.0, 1.1, 0, 0, 0, -20) + fogjs(p, d, 160)
    js += f'tl.fromTo("#{p}-far", {{opacity:0}}, {{opacity:.9, duration:2.2, ease:"power1.inOut"}}, 1.0);tl.to("#{p}-far", {{opacity:0, duration:1.6}}, {tl_+1.0});'
    js += f'tl.fromTo("#{p}-end", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:1.2, ease:"power2.out"}}, {tl_});'
    js += f'tl.fromTo(".{p}-ring", {{scale:.3, opacity:0, svgOrigin:"540 1340"}}, {{scale:5, opacity:.5, duration:3, stagger:.9, ease:"power1.out", immediateRender:false}}, 0.5);'
    js += f'tl.to(".{p}-ring", {{opacity:0, duration:1, stagger:.9}}, 2.5);'
    js += f'tl.to("#{p}-black", {{opacity:1, duration:1.6, ease:"power1.in"}}, {d-1.6});'
    return wrap(p, svgw(svg), js, html, css)

# ---------------- subtítulos ----------------
def make_captions():
    groups = []
    for li, text in enumerate(LINES):
        words = text.split()
        weights = [len(w.strip('.…,')) + (4 if w.endswith(('...', '…')) else 3 if w.endswith('.') else 2 if w.endswith(',') else 0) + 1.5 for w in words]
        total = sum(weights); span = D[li] * 0.96; cur = starts[li]
        timed = []
        for w, wt in zip(words, weights):
            l = span * wt / total; timed.append((w, cur, cur + l)); cur += l
        # grupos de 3-4 palabras
        i = 0
        while i < len(timed):
            n = min(4, len(timed) - i)
            if len(timed) - i == 5: n = 3
            for k in range(1, n + 1):
                if timed[i + k - 1][0].endswith(('.', '…', '?', '!')) and k >= 2: n = k; break
            groups.append(timed[i:i + n]); i += n
    html, js = "", ""
    for gi, g in enumerate(groups):
        gs = max(0.12, g[0][1] - 0.06)
        ge = g[-1][2] + 0.18
        if gi + 1 < len(groups): ge = min(ge, max(groups[gi + 1][0][1] - 0.06, gs + 0.3) - 0.02)
        words = "".join(f'<span class="w" id="cw{gi}_{k}">{w[0]}</span> ' for k, w in enumerate(g))
        html += f'<div class="clip cg" id="cgc{gi}" data-start="{gs:.3f}" data-duration="{ge-gs:.3f}" data-track-index="0"><div id="cg{gi}" class="ci">{words}</div></div>\n    '
        js += f'tl.fromTo("#cg{gi}", {{opacity:0, y:16}}, {{opacity:1, y:0, duration:0.12, ease:"power2.out"}}, {gs:.3f});'
        for k, w in enumerate(g):
            js += f'tl.to("#cw{gi}_{k}", {{color:"#ffffff", scale:1.05, duration:0.08, ease:"power2.out"}}, {w[1]:.3f});'
        js += f'tl.to("#cg{gi}", {{opacity:0, duration:0.1, ease:"power2.in"}}, {max(gs, ge-0.1):.3f});tl.set("#cg{gi}", {{opacity:0}}, {ge:.3f});\n    '
    return f'''<template>
  <style>
    #root {{ position:absolute; inset:0; }}
    .cg {{ position:absolute; left:90px; width:900px; bottom:690px; text-align:center; font-family:"Oswald",sans-serif; font-weight:600; font-size:86px; line-height:1.12; text-shadow:0 4px 22px rgba(0,0,0,.95), 0 0 6px rgba(0,0,0,.9); }}
    .ci {{ width:100%; }}
    .cg .w {{ display:inline-block; margin:0 .16em; color:rgba(255,255,255,.5); }}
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

# ---------------- ensamblado ----------------
def write(path, s): open(os.path.join(ROOT, path), "w", encoding="utf-8").write(s)
if "--audio" in sys.argv or not os.path.exists("assets/audio/voice.wav"): build_audio()
makers = {"s1":make_s1,"s2":make_s2,"s3":make_s3,"s4":make_s4,"s5":make_s5,"s6":make_s6,"s7":make_s7,"s8":make_s8}
for sid, f in makers.items(): write(f"compositions/{sid}.html", f())
write("compositions/captions.html", make_captions())
hosts = ""
for k, (sid, a, b) in enumerate(SCENE_DEF):
    hosts += f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{sc_start[sid]}" data-duration="{sc_dur[sid]}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:{k+1}"></div>\n'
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
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920">
{hosts}      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{END}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:50"></div>
      <audio id="voice" src="assets/audio/voice.wav" data-start="0" data-duration="{END}" data-track-index="3" data-volume="1"></audio>
      <audio id="bed" src="assets/audio/bed.wav" data-start="0" data-duration="{END}" data-track-index="4" data-volume="0.5"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''
write("index.html", index)
json.dump({"starts": starts, "durs": D, "end": END, "scenes": {k:[sc_start[k], sc_dur[k]] for k in sc_start}}, open(os.path.join(ROOT, "tools/timing.json"), "w"), indent=1)
print("OK end=", END, "scenes=", {k:(sc_start[k], sc_dur[k]) for k in sc_start})
