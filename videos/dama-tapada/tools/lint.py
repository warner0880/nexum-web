"""Verificador de errores conocidos de la serie «Susurros del Pueblo». Se ejecuta solo al final de build.py (o a mano: python3 tools/lint.py).
Revisa compositions/*.html ya generadas y avisa de lo que en episodios anteriores costó una revisión de fotogramas:
  E1  selector de GSAP sin elemento (ni id ni clase) -> «GSAP target … not found» y animaciones que no hacen nada.
  E2  tween de x/y/scale con svgOrigin sobre un grupo con scale≠1 en su transform -> la figura salta cientos de px
      (usa MV()/MOVE(): envoltorio sin transform).
  W3  título de varias líneas con line-height < 1.12 -> `check` puede dar content_overlap (error) si lleva tildes en mayúscula.
  W1  escena casi estática (menos de 4 tweens aparte de cámara/entrada).
  W2  texto fijo (no subtítulo) fuera de la zona segura vertical y 288-1248.
  W5  (ep. 7) cabeza/rostro de un personaje dentro de la franja de subtítulos (centro de la cabeza en y≈830-1060; los subtítulos `.cg` tapan
      y≈830-1030). Se calcula con el `translate/scale` de `{i}-pos` (cabeza ≈ y − 270·escala) y, si la figura va en un envoltorio MV(),
      con los valores y/scale de los tweens `#{i}-mv`/`#{i}-sc`. Solo avisa de figuras con `{i}-head` en la escena.
  W6  (ep. 9; ep. 14 también el sol `sNN-sun`) la luna (disco de moon()) choca con el título/etiqueta de la escena: el título ocupa ≈ y 290-450 y su ancho depende del texto;
      pon la luna por debajo de y≈520 o a un lado (el aviso calcula la caja del texto: nº de letras × tamaño × .52).
  E4  (ep. 26) los subtítulos quedan detrás de alguna escena (z-index): `capas("index.html")`, lo llama build.py al final.
  E3  (ep. 9) la escena usa BADGE (insignia) pero falta `assets/brand/icono.svg` -> la insignia sale como un círculo vacío.
  W8  (ep. 12) pieza CLARA y pequeña (círculo/elipse (r 6-45; el sol y la luna quedan fuera) con relleno de luminancia > .78, opacidad ≥ .6) con el centro en la franja de subtítulos
      (y≈830-1030), fuera de cualquier grupo trasladado: el subtítulo blanco la tapa o se confunde con ella (en el ep. 11 la hebilla amarilla de un
      cinturón quedó justo detrás de la palabra «y»). Solo ve coordenadas de escena; las piezas dentro de personajes (grupos con translate) se revisan a ojo.
  W4  (ep. 6) títulos de escenas contiguas que se pisan en el fundido cruzado de 0,45 s: la escena saliente no apaga su título
      (opacity 0) ≥ 0,45 s antes de su final y la entrante muestra el suyo en los primeros 0,5 s. Necesita las duraciones (`run(folder, DUR)`).
      Desde el ep. 22 también compara el FINAL del apagado (salida + duración del tween) con la entrada real del siguiente: en el ep. 21 el título de s30
      empezó a apagarse a tiempo (1,71 s) pero terminó a 2,01 s, cuando el de s31 ya entraba (1,96 s).
  W7  (ep. 10) tween con svgOrigin sobre un elemento que vive DENTRO de un <g transform="translate(..)">: svgOrigin va en coordenadas del
      PADRE (locales), no de la escena. Si el origen coincide con la traslación acumulada de los ancestros (≈ el ancla del grupo en la escena)
      casi seguro debía ser "0 0" (en el ep. 10 un «puff» con svgOrigin "770 1470" dentro de un grupo trasladado a (770,1470) dibujó una mancha
      amarilla gigante).
  W9  (ep. 17) cámara `#sNN-cam` que se sale del encuadre: con zoom z (origen 540,1190) el desplazamiento debe cumplir |x| ≤ 540·(z−1) y
      −730·(z−1) ≤ y ≤ 1190·(z−1); si no, queda una franja negra (ep. 16, s07: x 0→−40 con z 1,0→1,16). `CAMAT()` ya lo recorta solo.
  W10 (ep. 17) tween de x/y sobre un `<g id=… transform="translate(tx,ty)">` con valores muy lejos de esa traslación: GSAP pisa el translate y el grupo salta
      (ep. 12 el cacique dormido, ep. 16 la moneda de s28). Envuélvelo en un <g> exterior sin transform (o usa MV/MOVE).
  W11 (ep. 18) trazo que se dibuja con `pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"`: el extremo redondo del guion de longitud 0 deja un punto visible
      (el `check` avisa `svg_round_cap_hidden_dash`; en la hoja del poeta quedaban puntitos tras borrar los renglones). Usa `stroke-dasharray="1 1.2"` con
      `stroke-dashoffset="1.1"` (y anima 1,1→0; para borrar, −1,1 y `opacity:0`).
  W12 (ep. 24) texto que vive poco en pantalla: el `check` da `line_unread` si una línea de n palabras se ve menos de .75·(.5 + .3·n) s (3 palabras 1,05 s; 4 palabras 1,28 s;
      1–2 palabras .4 s; aquí se piden .85 s desde el ep. 25: «EXISTIÓ» cumplía con el `check` y casi no se veía). Aquí se calcula ANTES, con la entrada y la salida del título y el fundido de la escena siguiente (ep. 23: s40 se descubrió tras 4 min de `check`).
  W13 (ep. 24) dos tweens de `rotation` sobre la misma cabeza (`-head`) que se solapan: el balanceo de VIVO()/IDLE() sigue vivo cuando termina el giro propio y la cabeza da un salto
      (6 figuras del ep. 24). Usa QUIETO() (respira y parpadea, sin balanceo) en las figuras con giro propio.
  W14 (ep. 25) un tween con `stagger` que termina DESPUÉS del fundido de salida de la misma clase: los últimos elementos recuperan la opacidad y se quedan pintados
      (las chispas de la fragua; el `check` da `gsap_tween_tail`). Empieza la salida cuando acabe el último: t + duración + stagger·(n−1).
Devuelve la lista de problemas; build.py imprime y, si hay errores E*, termina con código 2 (salvo --force)."""
import glob, os, re
from html.parser import HTMLParser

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


class _Anc(HTMLParser):
    """Traslación acumulada de los ANCESTROS de cada elemento (por id y por clase), para W7."""
    def __init__(self):
        super().__init__(convert_charrefs=True); self.stack = []; self.by_id = {}; self.by_cls = {}
    def _own(self, a):
        m = re.search(r'translate\(\s*(-?[0-9.]+)[ ,]+(-?[0-9.]+)', a.get("transform", "") or "")
        return (float(m.group(1)), float(m.group(2))) if m else (0.0, 0.0)
    def _reg(self, a):
        tx = sum(t[0] for _, t in self.stack); ty = sum(t[1] for _, t in self.stack)
        if a.get("id"): self.by_id[a["id"]] = [(tx, ty)]
        for c in (a.get("class") or "").split(): self.by_cls.setdefault(c, []).append((tx, ty))
    def handle_starttag(self, tag, attrs):
        a = dict(attrs); self._reg(a); self.stack.append((tag, self._own(a)))
    def handle_startendtag(self, tag, attrs): self._reg(dict(attrs))
    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag: del self.stack[i:]; break


def _w7(html, tweens, sid, issues):
    if "svgOrigin" not in html: return
    P = _Anc()
    try: P.feed(html)
    except Exception: return
    seen = set()
    for kind, sel, a, b, pos in tweens:
        txt = (a or "") + (b or "")
        mo = re.search(r'"svgOrigin":\s*"(-?[0-9.]+)\s+(-?[0-9.]+)"', txt)
        if not mo or not sel.startswith('"'): continue
        ox, oy = float(mo.group(1)), float(mo.group(2))
        for t in [t.strip() for t in re.split(r',(?![^(]*\))', sel.strip('"'))]:
            t = re.sub(r':[\w-]+(\([^)]*\))?', '', t).strip()
            anc = P.by_id.get(t[1:].split(" ")[0]) if t.startswith("#") else P.by_cls.get(t[1:].split(" ")[0]) if t.startswith(".") else None
            for tx, ty in anc or []:
                if (abs(tx) > 100 or abs(ty) > 100) and abs(ox - tx) < 60 and abs(oy - ty) < 60 and (t, ox, oy) not in seen:
                    seen.add((t, ox, oy))
                    issues.append(("W", sid, "W7", "%s: svgOrigin \"%d %d\" parece estar en coordenadas de escena, pero el elemento vive dentro de un grupo trasladado a (%d,%d): svgOrigin va en coordenadas del padre (¿\"0 0\"?)" % (t, ox, oy, tx, ty)))


def _num(txt, key):
    m = re.search(r'"%s":\s*(-?[0-9.]+)' % key, txt or "")
    return float(m.group(1)) if m else None


def _w9(html, tweens, sid, issues):
    """W9: cámara fuera del encuadre (franja negra). Revisa los dos extremos de cada tween de escala sobre #sNN-cam."""
    for kind, sel, a, b, pos in tweens:
        if sel.strip('"') != "#%s-cam" % sid: continue
        for part in (a, b):
            z = _num(part, "scale")
            if z is None or z <= 1.0001: continue
            x, y = _num(part, "x") or 0.0, _num(part, "y") or 0.0
            if abs(x) > 540 * (z - 1) + 3 or y > 1190 * (z - 1) + 3 or y < -730 * (z - 1) - 3:
                issues.append(("W", sid, "W9", "cámara z=%.2f con x=%d y=%d se sale del encuadre (|x| ≤ %d, %d ≤ y ≤ %d): usa CAMAT() o ajusta" % (z, x, y, 540 * (z - 1), -730 * (z - 1), 1190 * (z - 1))))
                return


def _w10(html, tweens, sid, issues):
    """W10: tween de x/y sobre un <g transform=translate(tx,ty)> con valores lejos de esa traslación (GSAP pisa el translate y el grupo salta)."""
    seen = set()
    for kind, sel, a, b, pos in tweens:
        sel = sel.strip('"')
        if not sel.startswith("#") or sel.endswith("-cam") or sel in seen: continue
        el = sel[1:]
        if el.endswith("-mv") or el.endswith("-sc"): continue
        m = re.search(r'<g id="%s" transform="translate\(\s*(-?[0-9.]+)[ ,]+(-?[0-9.]+)\s*\)' % re.escape(el), html)
        if not m: continue
        tx, ty = float(m.group(1)), float(m.group(2))
        for part in (a, b):
            x, y = _num(part, "x"), _num(part, "y")
            if (x is not None and abs(tx) > 250 and abs(x - tx) > 250 and abs(x) < abs(tx) * .5) or (y is not None and abs(ty) > 250 and abs(y - ty) > 250 and abs(y) < abs(ty) * .5):
                seen.add(sel); issues.append(("W", sid, "W10", "%s lleva translate(%d,%d) y se le tweenea x/y cerca de 0: GSAP pisa el translate (envuélvelo en un <g> sin transform)" % (sel, tx, ty))); break


def _title_times(html, sid):
    """(entrada, salida, fin de la salida) del título de la escena: entrada = primer tween con opacity 0 de partida sobre #sid-t / #sid-w* / #sid-title / #sid-lab;
    salida = primer tween que lleva ese contenedor a opacity 0 (None si nunca se apaga); fin = salida + duración de ese tween (ep. 22). (None, None, None) si la escena no tiene título."""
    cont = None
    for c in ("%s-t" % sid, "%s-title" % sid, "%s-lab" % sid):
        if re.search(r'\bid="%s"' % re.escape(c), html): cont = c; break
    if not cont: return None, None, None
    t_in, t_out, t_end = None, None, None
    for kind, sel, a, b, pos in TWEEN.findall(html):
        sel = sel.strip('"')
        if not (sel == "#" + cont or sel.startswith("#%s-w" % sid) or sel.startswith("#" + cont + " ")): continue
        pos = float(pos)
        if kind == "fromTo" and re.search(r'"opacity":\s*0[,}]', a or ""): t_in = pos if t_in is None else min(t_in, pos)
        if kind == "to" and sel == "#" + cont and re.search(r'"opacity":\s*0[,}]', a or ""):
            if t_out is None or pos < t_out:
                du = re.search(r'"duration":\s*([\d.]+)', a or ""); t_out, t_end = pos, pos + (float(du.group(1)) if du else .5)
    return t_in, t_out, t_end


def _title_words(html, sid):
    for c in ("%s-t" % sid, "%s-title" % sid, "%s-lab" % sid):
        m = re.search(r'<div id="%s"[^>]*>(.*?)</div>' % re.escape(c), html, re.S)
        if m: return re.findall(r"[\wáéíóúüñÁÉÍÓÚÜÑ]+", re.sub(r"<[^>]+>", " ", m.group(1)))
    return []


def _w12(words, t_in, t_out, t_end, dur, last=False):
    """(visible, mínimo) en segundos: visible = con opacidad ≥ .5 y antes de que la escena siguiente la tape (dur − .45 + ≈ .25)"""
    a = t_in + .06; b = dur if last else dur - .2
    if t_out is not None: b = min(b, t_out + .7 * (t_end - t_out))
    n = len(words); return b - a, (.85 if n <= 2 else .75 * (.5 + .3 * n))


def _title_top(html, sid):
    m = re.search(r'#%s-(?:t|title|lab)\s*\{[^}]*?top:\s*(-?\d+)px' % re.escape(sid), html)
    return int(m.group(1)) if m else None


def _w13(tweens, sid, issues):
    """W13: dos rotaciones a la vez sobre la misma cabeza; la que dura más recupera el mando al acabar la otra y la cabeza salta."""
    T = {}
    for kind, sel, a, b, pos in tweens:
        t = sel.strip('"'); v = b or a
        if kind == "set" or not (t.startswith("#") and t.endswith("-head")) or '"rotation"' not in v: continue
        T.setdefault(t, []).append((float(pos), float(pos) + (_num(v, "duration") or .5) * ((_num(v, "repeat") or 0) + 1)))
    for t, L in T.items():
        L.sort()
        for i, (a0, a1) in enumerate(L):
            hit = next((q for q in L[i + 1:] if q[0] < a1 - .12), None)
            if hit: issues.append(("W", sid, "W13", "%s: dos giros a la vez (%.2f–%.2f y %.2f–%.2f s), la cabeza salta: usa QUIETO() en vez de VIVO()/IDLE()" % (t, a0, a1, hit[0], hit[1]))); break


def _w14(html, tweens, sid, issues):
    """W14: un tween escalonado sobre la opacidad de una clase acaba más tarde que el siguiente de la misma clase."""
    T = {}
    for kind, sel, a, b, pos in tweens:
        t = sel.strip('"'); v = b or a
        if kind == "set" or not re.fullmatch(r"\.[\w-]+", t) or '"opacity"' not in v or _num(v, "repeat"): continue
        n = len(re.findall(r'class="(?:[^"]* )?%s(?: [^"]*)?"' % re.escape(t[1:]), html))
        T.setdefault(t, []).append((float(pos), float(pos) + (_num(v, "duration") or .5) + (_num(v, "stagger") or 0) * max(0, n - 1)))
    for t, L in T.items():
        L.sort()
        for (a0, a1), (b0, b1) in zip(L, L[1:]):
            if b0 > a0 and a1 > b1 + .004: issues.append(("W", sid, "W14", "%s: el tween de %.2f s acaba en %.2f, después de la salida (%.2f): los últimos elementos se quedan pintados" % (t, a0, a1, b1))); break


def capas(index="index.html"):
    """E4 (ep. 26): los subtítulos, la viñeta y el grano deben quedar por ENCIMA de todas las escenas. Con > 50 escenas y `z-index:50` fijo, las últimas tapaban los subtítulos (pasó en el ep. 25)"""
    h = open(index, encoding="utf-8").read(); zs = [int(z) for z in re.findall(r'data-composition-src="compositions/s\d+\.html"[^>]*z-index:(\d+)', h)]
    m = re.search(r'id="captions"[^>]*z-index:(\d+)', h); z = int(m.group(1)) if m else 0
    if zs and z <= max(zs): print(f"  ✗ index E4 los subtítulos (z-index {z}) quedan detrás de la escena {max(zs)}: súbelos"); return False
    return True

def run(folder="compositions", durs=None):
    issues = []
    titles = {}
    for path in sorted(glob.glob(os.path.join(folder, "s*.html"))):
        sid = os.path.basename(path)[:-5]
        html = open(path, encoding="utf-8").read()
        ids, classes = _ids_and_classes(html)
        titles[sid] = _title_times(html, sid) + (_title_top(html, sid),)
        words = _title_words(html, sid)
        if durs and sid in durs and words and titles[sid][0] is not None:
            vis, need = _w12(words, titles[sid][0], titles[sid][1], titles[sid][2], durs[sid], sid == max(durs))
            if vis < need: issues.append(("W", sid, "W12", "«%s» (%d palabras) se ve %.2f s y necesita %.2f s: adelanta la entrada, retrasa la salida o acorta el texto" % (" ".join(words), len(words), vis, need)))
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
        _w7(html, tweens, sid, issues)
        _w9(html, tweens, sid, issues)
        _w10(html, tweens, sid, issues)
        _w13(tweens, sid, issues)
        _w14(html, tweens, sid, issues)
        # títulos de dos líneas: line-height efectivo (último declarado) y nº de <span> del contenedor
        for cid in set(re.findall(r'<div id="([\w-]+)">\s*<span', html)):
            body = re.search(r'<div id="%s">(.*?)</div>' % re.escape(cid), html, re.S)
            if not body or body.group(1).count("<span") < 2: continue
            lh = re.findall(r'#%s\s*\{[^}]*line-height:\s*([0-9.]+)' % re.escape(cid), html)
            if lh and float(lh[-1]) < 1.12:
                issues.append(("W", sid, "W3", "#%s tiene 2+ líneas con line-height %s: sube a 1.18" % (cid, lh[-1])))
        # W5: cabezas dentro de la franja de subtítulos
        BAND = (830, 1060)
        for m in re.finditer(r'<g id="([\w-]+)-pos" transform="translate\(\s*(-?[0-9.]+)[ ,]+(-?[0-9.]+)\)\s*scale\(\s*(-?[0-9.]+)', html):
            pid, ty, sc = m.group(1), float(m.group(3)), abs(float(m.group(4)))
            if ('id="%s-head"' % pid) not in html: continue
            pairs = [(ty, 1.0)]                                   # (y, escala) que se dan a la vez
            if ('id="%s-mv"' % pid) in html:
                mv = [(pos, (a or "") + " " + (b or "")) for k, sel, a, b, pos in TWEEN.findall(html) if sel.strip('"') == "#%s-mv" % pid]
                sc_t = {pos: (a or "") + " " + (b or "") for k, sel, a, b, pos in TWEEN.findall(html) if sel.strip('"') == "#%s-sc" % pid}
                pairs = []
                for pos, txt in mv:
                    yv = [float(v) for v in re.findall(r'"y":\s*(-?[0-9.]+)', txt)]
                    sv = [float(v) for v in re.findall(r'"scale":\s*(-?[0-9.]+)', sc_t.get(pos, ""))] or [1.0] * len(yv)
                    if len(sv) < len(yv): sv = (sv * 2)[:len(yv)]
                    pairs += list(zip(yv, sv))
            HF = 372 if ('id="%s-fb"' % pid) in html else 270   # la Sayona (alta) lleva la cabeza a -372·s; el resto a -270·s
            hit = [(y, k) for y, k in pairs if BAND[0] <= y - HF * sc * k <= BAND[1]]
            if hit and (ty != 0 or ('id="%s-mv"' % pid) in html):
                y, k = hit[0]
                issues.append(("W", sid, "W5", "la cabeza de %s queda en y≈%d (franja de subtítulos 830-1060): bájala o súbela" % (pid, y - HF * sc * k)))
        # W6: la luna contra el título de la escena
        mm = re.search(r'<g id="%s-moon"><circle cx="(-?[0-9.]+)" cy="(-?[0-9.]+)" r="([0-9.]+)"' % re.escape(sid), html)
        astro = "la luna"
        if not mm:   # ep. 14: el SOL de BGS/sun (un grupo `sNN-sun` con halo y disco) también se pegaba a los títulos (s04, s10, s33)
            sm = re.search(r'<g id="%s-sun"><circle cx="(-?[0-9.]+)" cy="(-?[0-9.]+)" r="[0-9.]+"[^>]*/><circle cx="-?[0-9.]+" cy="-?[0-9.]+" r="([0-9.]+)"' % re.escape(sid), html)
            if sm: mm, astro = sm, "el sol"
        tm = re.search(r'<div id="(%s-(?:t|title|lab))">(.*?)</div>' % re.escape(sid), html, re.S)
        if mm and tm:
            mx, my, mr = float(mm.group(1)), float(mm.group(2)), (float(mm.group(3)) * 1.6 if astro == "el sol" else float(mm.group(3)) / 2.8)
            css = re.search(r'#%s\s*\{[^}]*?top:\s*(-?\d+)px[^}]*?font-size:\s*(\d+)px' % re.escape(tm.group(1)), html)
            if css:
                top, fs = int(css.group(1)), int(css.group(2))
                lines = [re.sub(r'<[^>]+>', '', t) for t in re.findall(r'<span[^>]*>(.*?)</span>', tm.group(2), re.S)] or [re.sub(r'<[^>]+>', '', tm.group(2))]
                lh = re.findall(r'#%s\s*\{[^}]*line-height:\s*([0-9.]+)' % re.escape(tm.group(1)), html)
                lh = float(lh[-1]) if lh else 1.02
                w = max(len(t) for t in lines) * fs * .52; x0, x1 = 540 - w / 2, 540 + w / 2
                y0, y1 = top, top + len(lines) * fs * lh
                dx = max(x0 - mx, 0, mx - x1); dy = max(y0 - my, 0, my - y1)
                if (dx * dx + dy * dy) ** .5 < mr * 1.25:
                    issues.append(("W", sid, "W6", "%s (%d,%d) choca con el título (caja x %d-%d, y %d-%d): bájalo por debajo de y≈%d o muévelo a un lado" % (astro, mx, my, x0, x1, y0, y1, y1 + mr * 1.3)))
        # W8: piezas claras y pequeñas bajo los subtítulos (solo elementos fuera de <g transform=translate>)
        flat = re.sub(r'<defs>.*?</defs>', '', html, flags=re.S)
        depth_free = re.sub(r'<g[^>]*transform="[^"]*"[^>]*>.*?</g>', '', flat, flags=re.S)
        for m in re.finditer(r'<(circle|ellipse)\b[^>]*>', depth_free):
            tag = m.group(0)
            g = lambda k: (re.search(r'\b%s="(-?[0-9.]+)"' % k, tag) or [None, None])[1]
            cy, r_ = g("cy"), (g("r") or g("rx"))
            fill = re.search(r'fill="#([0-9a-fA-F]{6})"', tag)
            op = g("opacity")
            if cy is None or r_ is None or not fill: continue
            cy, r_ = float(cy), float(r_); op = float(op) if op else 1.0
            lum = (int(fill.group(1)[0:2], 16) * .299 + int(fill.group(1)[2:4], 16) * .587 + int(fill.group(1)[4:6], 16) * .114) / 255
            if 6 <= r_ <= 45 and 830 <= cy <= 1030 and lum > .78 and op >= .6:
                issues.append(("W", sid, "W8", "pieza clara (r=%g, y=%d, relleno #%s) bajo los subtítulos: muévela o atenúala" % (r_, cy, fill.group(1)))); break
        # W11: trazo oculto con dasharray 1 / dashoffset 1 (pathLength=1): su extremo redondo pinta un punto
        if re.search(r'<path\b[^>]*pathLength="1"[^>]*stroke-dasharray="1"[^>]*stroke-dashoffset="1"', html) or re.search(r'<path\b[^>]*stroke-dasharray="1"[^>]*stroke-dashoffset="1"[^>]*pathLength="1"', html):
            issues.append(("W", sid, "W11", "trazo oculto con stroke-dasharray=1/dashoffset=1: el extremo redondo pinta un punto; usa dasharray «1 1.2» y dashoffset 1.1"))
        # zona segura de texto fijo
        for m in re.finditer(r'(#[\w-]+)\s*\{[^}]*position:\s*absolute[^}]*top:\s*(-?\d+)px[^}]*font-size:\s*(\d+)px', html):
            sel, top, fs = m.group(1), int(m.group(2)), int(m.group(3))
            if (top < 288 and top > -999) or top + fs > 1250:
                issues.append(("W", sid, "W2", "%s en top=%dpx (zona segura y 288-1248)" % (sel, top)))
    if any('-badge"' in open(p_, encoding="utf-8").read() for p_ in glob.glob(os.path.join(folder, "s*.html"))):
        ic = os.path.join(os.path.dirname(os.path.abspath(folder)), "assets", "brand", "icono.svg")
        if not os.path.exists(ic) or os.path.getsize(ic) < 200:
            issues.append(("E", "s42", "E3", "falta assets/brand/icono.svg (o está vacío): la insignia saldría como un círculo vacío; scaffold.sh lo copia"))
    if durs:
        ids_sorted = sorted(titles)
        for a, b in zip(ids_sorted, ids_sorted[1:]):
            (ina, outa, enda, topa), (inb, outb, endb, topb) = titles[a], titles[b]
            if ina is None or inb is None or a not in durs: continue
            if topa is not None and topb is not None and abs(topa - topb) > 250: continue      # en otra zona de la pantalla no se pisan
            if inb < .5 and (outa is None or outa > durs[a] - .45):
                issues.append(("W", b, "W4", "su título entra a %.2fs y el de %s sigue visible en el fundido (apágalo a %.2fs)" % (inb, a, durs[a] - .5)))
            elif outa is not None and enda > durs[a] - .45 + inb + .02:      # ep. 22: empezó a apagarse a tiempo, pero TERMINA cuando el siguiente ya entró
                issues.append(("W", b, "W4", "su título entra a %.2fs (%.2fs de %s) y el de %s termina de apagarse a %.2fs: adelanta su salida a %.2fs o retrasa la entrada a %.2fs" % (inb, durs[a] - .45 + inb, a, a, enda, durs[a] - .45 + inb - (enda - outa), inb + enda - (durs[a] - .45 + inb) + .02)))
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
