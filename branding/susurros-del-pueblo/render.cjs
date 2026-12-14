// Renderiza los PNG del logo con el Chromium preinstalado (node render.js)
const { chromium } = require('playwright');
const path = require('path');
const here = __dirname;

(async () => {
  const browser = await chromium.launch();
  // 1) Foto de perfil: ícono cuadrado 1024x1024 (TikTok lo recorta en círculo)
  let page = await browser.newPage({ viewport: { width: 1024, height: 1024 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(here, 'icono.svg'));
  await page.screenshot({ path: path.join(here, 'susurros-del-pueblo-perfil-1024.png') });
  await page.close();
  // 2) Logo con nombre 1080x1080
  page = await browser.newPage({ viewport: { width: 1080, height: 1080 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(here, 'logo-texto.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: path.join(here, 'susurros-del-pueblo-logo-texto-1080.png') });
  await page.close();
  // 3) Vista previa de cómo se verá en el perfil (círculo a 200 px y a 88 px)
  page = await browser.newPage({ viewport: { width: 520, height: 260 }, deviceScaleFactor: 2 });
  const svg = require('fs').readFileSync(path.join(here, 'icono.svg'), 'utf8').replace(/width="1024" height="1024"/, 'width="100%" height="100%"');
  await page.setContent(`<body style="margin:0;background:#111;display:flex;align-items:center;gap:40px;padding:30px">
    <div style="width:200px;height:200px;border-radius:50%;overflow:hidden">${svg}</div>
    <div style="width:88px;height:88px;border-radius:50%;overflow:hidden">${svg}</div>
    <div style="width:44px;height:44px;border-radius:50%;overflow:hidden">${svg}</div></body>`);
  await page.screenshot({ path: path.join(process.env.PREVIEW_DIR || here, 'preview-circulo.png') });
  await browser.close();
})();
