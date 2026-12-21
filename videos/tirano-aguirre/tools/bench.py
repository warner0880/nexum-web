#!/usr/bin/env python3
"""Banco de pruebas de arte (ep. 19): carga build.py hasta «FIN ESCENAS» y fotografía el SVG que devuelve una expresión.
Uso: python3 tools/bench.py out.png "expresión (p='t')" [viewBox='0 0 1080 1920'] [ancho=540] [pal=fiesta]"""
import os, sys, subprocess, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
src = open("tools/build.py", encoding="utf-8").read().split("# ==== FIN ESCENAS ====")[0]
ns = {"__name__": "bench", "__file__": os.path.abspath("tools/build.py")}
sys.argv = [sys.argv[0]] + sys.argv[1:]
out, expr = sys.argv[1], sys.argv[2]
vb = sys.argv[3] if len(sys.argv) > 3 else "0 0 1080 1920"; w = int(sys.argv[4]) if len(sys.argv) > 4 else 540; pal = sys.argv[5] if len(sys.argv) > 5 else "fiesta"
sys.argv = [sys.argv[0]]
exec(compile(src, "tools/build.py", "exec"), ns)
svg = eval(expr, ns)
x, y, vw, vh = [float(v) for v in vb.split()]; h = int(w * vh / vw)
html = f'<!doctype html><html><body style="margin:0;background:#777"><svg viewBox="{vb}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">{ns["defs"]("t", pal)}{svg}</svg></body></html>'
open("/tmp/bench.html", "w", encoding="utf-8").write(html)
node = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:%d,height:%d}});await pg.goto('file:///tmp/bench.html');await pg.screenshot({path:'%s'});await b.close();})();" % (w, h, os.path.abspath(out))
open("/tmp/bench.cjs", "w").write(node)
env = dict(os.environ); env["NODE_PATH"] = subprocess.check_output(["npm", "root", "-g"], text=True).strip()
subprocess.run(["node", "/tmp/bench.cjs"], check=True, env=env)
print("OK", out)
