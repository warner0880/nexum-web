"""Verificador de errores conocidos de la serie «Susurros del Pueblo». Se ejecuta solo al final de build.py (o a mano: python3 tools/lint.py).
Revisa compositions/*.html ya generadas y avisa de lo que en episodios anteriores costó una revisión de fotogramas:
  E1  selector de GSAP sin elemento (ni id ni clase) -> «GSAP target … not found» y animaciones que no hacen nada.
  E2  tween de x/y/scale con svgOrigin sobre un grupo con scale≠1 en su transform -> la figura salta cientos de px
      (usa MV()/MOVE(): envoltorio sin transform).
  W3  título de varias líneas con line-height < 1.12 -> `check` puede dar content_overlap (error) si lleva tildes en mayúscula.
  W1  escena casi estática (menos de 4 tweens aparte de cámara/entrada).
  W2  texto fijo (no subtítulo) fuera de la zona segura vertical y 288-1248.
Devuelve la lista de problemas; build.py imprime y, si hay errores E*, termina con código 2 (salvo --force)."""
import glob, os, re

TWEEN = re.compile(r'tl\.(fromTo|to|set)\((\"(?:[^\"\\]|\\.)*\"|\[[^\]]*\]),(\{.*?\})(?:,(\{.*?\}))?,([0-9.]+)\);', re.S)


def _ids_and_classes(html):
    ids = set(re.findall(r'\bid="([^"]+)"', html))
    classes = set()
    for m in re.findall(r'\bclass="([^"]+)"', html): classes.update(m.split())
    return ids, classes


def _transform_scale(html, el_id):
    m = re.search(r'<(?:g|path|rect|circle|ellipse|text|div)\b[^>]*\bid="%s"[^>]*>' % re.escape(el_id), html)
    if not m: return None
    tr = re.search(r'transform="([^"]*)"', m.group(0))
    if not tr: return None
    s = re.search(r'scale\(\s*(-?[0-9.]+)(?:[ ,]+(-?[0-9.]+))?\s*\)', tr.group(1))
    if not s: return None
    sx = float(s.group(1)); sy = float(s.group(2)) if s.group(2) else sx
    return sx, sy


def run(folder="compositions"):
    issues = []
    for path in sorted(glob.glob(os.path.join(folder, "s*.html"))):
        sid = os.path.basename(path)[:-5]
        html = open(path, encoding="utf-8").read()
        ids, classes = _ids_and_classes(html)
        tweens = TWEEN.findall(html)
        motion = 0
        for kind, sel, a, b, pos in tweens:
            sel = sel.strip('"') if sel.startswith('"') else sel
            targets = [t.strip() for t in re.split(r',(?![^(]*\))', sel)] if not sel.startswith("[") else []
            if sel == "" or sel.strip() == "":
                issues.append(("E", sid, "E1", "selector GSAP vacío en tween «%s»" % kind)); continue
            for t in targets:
                t = re.sub(r':[\w-]+(\([^)]*\))?', '', t).strip()
                if not t: continue
                if t.startswith("#") and t[1:].split(" ")[0] not in ids:
                    issues.append(("E", sid, "E1", "no existe el elemento %s" % t))
                elif t.startswith(".") and t[1:].split(" ")[0] not in classes:
                    issues.append(("E", sid, "E1", "no existe la clase %s" % t))
                elif t.startswith("#") and "svgOrigin" in (a or "") + (b or "") and re.search(r'"(x|y|scale|scaleX|scaleY)"', (a or "") + (b or "")):
                    sc = _transform_scale(html, t[1:])
                    if sc and (abs(abs(sc[0]) - 1) > .01 or abs(abs(sc[1]) - 1) > .01):
                        issues.append(("E", sid, "E2", "%s: tween x/y/scale con svgOrigin sobre un grupo con scale(%s,%s): usa MV()/MOVE()" % (t, sc[0], sc[1])))
            if not any(("-cam" in t) for t in targets) and kind != "set": motion += 1
        if motion < 4: issues.append(("W", sid, "W1", "escena casi estática (%d tweens)" % motion))
        # títulos de dos líneas: line-height efectivo (último declarado) y nº de <span> del contenedor
        for cid in set(re.findall(r'<div id="([\w-]+)">\s*<span', html)):
            body = re.search(r'<div id="%s">(.*?)</div>' % re.escape(cid), html, re.S)
            if not body or body.group(1).count("<span") < 2: continue
            lh = re.findall(r'#%s\s*\{[^}]*line-height:\s*([0-9.]+)' % re.escape(cid), html)
            if lh and float(lh[-1]) < 1.12:
                issues.append(("W", sid, "W3", "#%s tiene 2+ líneas con line-height %s: sube a 1.18" % (cid, lh[-1])))
        # zona segura de texto fijo
        for m in re.finditer(r'(#[\w-]+)\s*\{[^}]*position:\s*absolute[^}]*top:\s*(-?\d+)px[^}]*font-size:\s*(\d+)px', html):
            sel, top, fs = m.group(1), int(m.group(2)), int(m.group(3))
            if (top < 288 and top > -999) or top + fs > 1250:
                issues.append(("W", sid, "W2", "%s en top=%dpx (zona segura y 288-1248)" % (sel, top)))
    return issues


def report(issues):
    for lvl, sid, code, msg in issues:
        print(("  ✗ " if lvl == "E" else "  ⚠ ") + "%s %s %s" % (sid, code, msg))
    errs = sum(1 for i in issues if i[0] == "E")
    print("lint: %d error(es), %d aviso(s)" % (errs, len(issues) - errs))
    return errs


if __name__ == "__main__":
    import sys
    sys.exit(2 if report(run()) else 0)
