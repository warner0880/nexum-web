#!/usr/bin/env python3
"""Banco de pruebas de arte (ep. 19; varios paneles y ejecuciones en paralelo desde el ep. 23): carga build.py hasta «FIN ESCENAS» y fotografía el SVG que devuelve cada expresión.
Uso: python3 tools/bench.py out.png "expr1 ;; expr2 ;; …" [viewBox='0 0 1080 1920'] [ancho=540] [pal=fiesta]
Cada panel (separado por «;;») se pinta al lado del anterior y recibe su propio prefijo en la variable `p` ('t', 'u', 'v'…), con sus `defs(p, pal)` ya puestos (salvo que la expresión traiga los suyos)."""
import os, sys, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
src = open("tools/build.py", encoding="utf-8").read().split("# ==== FIN ESCENAS ====")[0]
ns = {"__name__": "bench", "__file__": os.path.abspath("tools/build.py")}
out, exprs = sys.argv[1], [e.strip() for e in sys.argv[2].split(";;")]
vb = sys.argv[3] if len(sys.argv) > 3 else "0 0 1080 1920"; w = int(sys.argv[4]) if len(sys.argv) > 4 else 540; pal = sys.argv[5] if len(sys.argv) > 5 else "g_noche"
sys.argv = [sys.argv[0]]
exec(compile(src, "tools/build.py", "exec"), ns)
if pal not in ns["PAL"]: pal = "night"
x, y, vw, vh = [float(v) for v in vb.split()]; h = int(w * vh / vw); body = ""
for k, e in enumerate(exprs):
    ns["p"] = "tuvwxyzabcdefg"[k]; svg = eval(e, ns)
    if isinstance(svg, tuple): svg = svg[0]
    body += f'<svg viewBox="{vb}" width="{w}" height="{h}" style="display:block;float:left" xmlns="http://www.w3.org/2000/svg">{"" if f"id={chr(34)}{ns["p"]}-sky" in svg else ns["defs"](ns["p"], pal)}{svg}</svg>'
tmp = tempfile.mkdtemp(prefix="bench-"); W = w * len(exprs)
open(f"{tmp}/b.html", "w", encoding="utf-8").write(f'<!doctype html><html><body style="margin:0;background:#777;width:{W}px">{body}</body></html>')
open(f"{tmp}/b.cjs", "w").write("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:%d,height:%d}});await pg.goto('file://%s/b.html');await pg.screenshot({path:'%s'});await b.close();})();" % (W, h, tmp, os.path.abspath(out)))
env = dict(os.environ); env["NODE_PATH"] = subprocess.check_output(["npm", "root", "-g"], text=True).strip()
subprocess.run(["node", f"{tmp}/b.cjs"], check=True, env=env)
print("OK", out, len(exprs), "paneles")
