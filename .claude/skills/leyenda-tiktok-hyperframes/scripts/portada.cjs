#!/usr/bin/env node
/* Portada PNG 1080x1920 de un episodio a partir del SVG de una escena ya construida (ep. 11; en el ep. 10 se hizo a mano).
 * Uso, desde la carpeta del proyecto:
 *   NODE_PATH=$(npm root -g) node tools/portada.cjs --scene s05 --title "EL|DUENDE" --sub "UN AMIGO QUE NADIE VE" --ep 10 \
 *       --set "d5-mv=translate(540,1655)" --set "d5-sc=scale(2.1)" --out renders/portada-el-duende.png
 * --scene  id de la escena cuyo SVG sirve de fondo (compositions/<id>.html): la que muestre mejor al personaje
 * --title  título grande; "|" separa líneas (la última sale en dorado)
 * --sub    subtítulo dorado bajo el título       --ep  número de episodio
 * --set    id=transform (repetible): coloca la figura sin GSAP (translate en `{i}-mv`, scale en `{i}-sc`)
 * --show   id (repetible): muestra (opacity 1) un elemento que la escena revela con GSAP (ep. 16: la Virgen de s07 nace con opacity 0)
 * --hidecls  clase (repetible, ep. 19): oculta todos los elementos con esa clase (banderines `.ban`, nubes… que no tienen id y estorban al título)
 * --trazos   clase (repetible, ep. 22): muestra completos los trazos que la escena dibuja con GSAP (quita `stroke-dasharray/dashoffset`: el sol grabado de s15)
 * --opcls    clase=opacidad (repetible, ep. 24): fija la opacidad de una clase que la escena anima (la luz de la nube: `--opcls s46-nl0=1`)
 * --opid     id=opacidad (repetible, ep. 26): lo mismo para un id (aclarar el velo para que se adivine la calavera: `--opid s28a-vf=.8`)
 * --hide   id (repetible): oculta TODOS los elementos con ese id (opacity 0; ignora degradados con el mismo id, ep. 14)   --size  tamaño del título (196)   --scale 1|2  (2 = PNG 2160x3840)
 * Para ver la portada: Read del PNG. La fuente Oswald la cachea HyperFrames en ~/.cache/hyperframes/fonts/oswald (woff2). */
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), os = require('os');
const a = process.argv.slice(2); const SCALE = Number((a[a.indexOf('--scale') + 1]) || 1); /* --scale 2 = portada de 2160x3840 (serie en 4K desde el ep. 12) */
const get = k => { const r = []; a.forEach((v, i) => { if (v === '--' + k) r.push(a[i + 1]); }); return r; };
const scene = get('scene')[0] || 's05', title = (get('title')[0] || 'TÍTULO').split('|'), sub = get('sub')[0] || '', ep = get('ep')[0] || '', out = get('out')[0] || 'renders/portada.png', size = +(get('size')[0] || 196);
const src = fs.readFileSync(`compositions/${scene}.html`, 'utf8');
const m = src.match(new RegExp(`<div id="${scene}-cam">(<svg[\\s\\S]*?</svg>)`));
if (!m) { console.error('no encuentro el svg de la escena ' + scene); process.exit(1); }
const fdir = path.join(os.homedir(), '.cache/hyperframes/fonts/oswald');
const font = fs.existsSync(fdir) ? fs.readdirSync(fdir).filter(f => f.endsWith('.woff2')).sort()[0] : null;
const t1 = title.map((t, i) => (i === title.length - 1 && title.length > 1) ? `<b>${t}</b>` : t).join('<br>');
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
${font ? `@font-face{font-family:"Oswald";src:url("file://${fdir}/${font}") format("woff2");font-weight:200 700;}` : ''}
html,body{margin:0;background:#04060f}#c{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:"Oswald",sans-serif}
#c svg{position:absolute;left:0;top:0;display:block}
.t1{position:absolute;left:0;right:0;top:300px;text-align:center;font-weight:700;letter-spacing:.06em;color:#f6f1de;font-size:${size}px;line-height:1.05;text-shadow:0 8px 34px rgba(0,0,0,.9),0 0 34px rgba(255,207,110,.4)}
.t1 b{color:#ffcf6e;font-weight:700}
.t2{position:absolute;left:0;right:0;top:${300 + Math.round(size * 1.05 * title.length) + 50}px;text-align:center;font-weight:600;letter-spacing:.16em;color:#ffcf6e;font-size:54px;text-shadow:0 4px 20px rgba(0,0,0,.9)}
.t3{position:absolute;left:0;right:0;top:1745px;text-align:center;font-weight:500;letter-spacing:.2em;color:#f6f1de;font-size:42px;text-shadow:0 4px 18px rgba(0,0,0,.95)}
.t3 i{display:block;font-style:normal;font-weight:700;color:#ffcf6e;font-size:56px;letter-spacing:.14em;margin-bottom:8px}
</style></head><body><div id="c">${m[1]}<div class="t1">${t1}</div>${sub ? `<div class="t2">${sub}</div>` : ''}<div class="t3">${ep ? `<i>EPISODIO ${ep}</i>` : ''}SUSURROS DEL PUEBLO</div></div></body></html>`;
const tmp = path.join(os.tmpdir(), 'portada-' + process.pid + '.html'); fs.writeFileSync(tmp, html);
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: SCALE });
  await pg.goto('file://' + tmp); await pg.evaluate(() => document.fonts.ready);
  await pg.evaluate(([sets, hides, shows, hidecls, trazos, opcls, opids]) => {
    sets.forEach(s => { const [id, tr] = [s.slice(0, s.indexOf('=')), s.slice(s.indexOf('=') + 1)]; const es = document.querySelectorAll('[id="' + id + '"]'); if (es.length) es.forEach(e => e.setAttribute('transform', tr)); else console.log('sin id', id); });
    shows.forEach(id => { document.querySelectorAll('[id="' + id + '"]').forEach(e => { const t = e.tagName.toLowerCase(); if (t !== 'radialgradient' && t !== 'lineargradient') e.setAttribute('opacity', '1'); }); });
    hides.forEach(id => { document.querySelectorAll('[id="' + id + '"]').forEach(e => { if (e.tagName.toLowerCase() !== 'radialgradient' && e.tagName.toLowerCase() !== 'lineargradient') e.setAttribute('opacity', '0'); }); });
    opids.forEach(q => { const [i, o] = q.split('='); document.querySelectorAll('[id="' + i + '"]').forEach(e => e.setAttribute('opacity', o)); });
    opcls.forEach(q => { const [c, o] = q.split('='); document.querySelectorAll('.' + c).forEach(e => e.setAttribute('opacity', o)); });
    hidecls.forEach(c => document.querySelectorAll('.' + c).forEach(e => e.setAttribute('opacity', '0')));
    /* ep. 22: la portada no lleva subtítulos, así que se quita el velo `scrim` de su franja (y ≥ 600; el velo tras el título se queda) */
    document.querySelectorAll('rect[fill*="-scr"]').forEach(e => { if (+e.getAttribute('y') >= 600) e.setAttribute('opacity', '0'); });
    trazos.forEach(c => document.querySelectorAll('.' + c).forEach(e => { e.removeAttribute('stroke-dasharray'); e.removeAttribute('stroke-dashoffset'); e.setAttribute('opacity', '1'); }));
  }, [get('set'), get('hide'), get('show'), get('hidecls'), get('trazos'), get('opcls'), get('opid')]);
  await pg.waitForTimeout(400); fs.mkdirSync(path.dirname(out), { recursive: true }); await pg.screenshot({ path: out }); await b.close(); fs.unlinkSync(tmp); console.log('portada:', out);
})();
