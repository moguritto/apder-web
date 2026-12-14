#!/usr/bin/env node
/*
 * Prueba de humo en navegador (Chromium con Playwright) de las páginas principales de docs/.
 *
 * Uso:   node scripts/prueba_navegador.js            (necesita el paquete «playwright»; la primera vez, en la
 *                                                    raíz del repositorio: npm i --no-save playwright
 *                                                    y npx playwright install chromium)
 *        node scripts/prueba_navegador.js ruta/ otra/ (solo esas páginas)
 *
 * Sirve docs/ en 127.0.0.1 (puerto libre al azar), abre cada página en escritorio (1366 px) y en móvil
 * (390 px) y comprueba:
 *   - que no haya errores de JavaScript ni mensajes de error en la consola,
 *   - que todos los recursos locales respondan (sin 404),
 *   - que en móvil la página no se salga por los lados (sin desplazamiento horizontal),
 *   - que en móvil el botón «Menú» abra y cierre el menú.
 * Sale con 0 si todo está bien y con 1 si algo falla. No toca nada de docs/.
 */
'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');

let chromium;
try {
  ({ chromium } = require('playwright'));
} catch (e) {
  console.error('Falta el paquete «playwright». En la raíz del repositorio: npm i --no-save playwright && npx playwright install chromium');
  process.exit(2);
}

const DOCS = path.resolve(__dirname, '..', 'docs');
const PAGINAS = process.argv.slice(2).length ? process.argv.slice(2) : [
  '', 'medicinas/', 'sustancias/mdma/', 'sustancias/psilocibina/', 'enciclopedia/', 'enciclopedia/peyote/',
  'experiencia/', 'psiconautica/', 'psiconautica/lsd/', 'terapia/', 'terapia/psilocibina/', 'camino-acompanado/',
  'investigacion-terapeutica/', 'formaciones/', 'biblioteca/', 'quien-es-quien/', 'buscar/?q=mdma',
  'creditos/', 'aviso-legal/', 'politica-de-privacidad/', 'no-existe/',
  'en/', 'en/medicinas/', 'en/biblioteca/',
];
const TIPOS = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp',
  '.gif': 'image/gif', '.ico': 'image/x-icon', '.woff2': 'font/woff2', '.woff': 'font/woff', '.xml': 'application/xml',
  '.txt': 'text/plain; charset=utf-8', '.pdf': 'application/pdf', '.mp4': 'video/mp4', '.webm': 'video/webm',
};

// Servidor estático parecido a GitHub Pages: carpeta -> index.html; lo que no existe -> 404.html con estado 404.
function servidor() {
  return http.createServer((req, res) => {
    let ruta = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    let f = path.normalize(path.join(DOCS, ruta));
    if (!f.startsWith(DOCS)) { res.writeHead(403); return res.end(); }
    if (fs.existsSync(f) && fs.statSync(f).isDirectory()) {
      if (!ruta.endsWith('/')) { res.writeHead(301, { Location: ruta + '/' }); return res.end(); }
      f = path.join(f, 'index.html');
    }
    if (!fs.existsSync(f) || !fs.statSync(f).isFile()) {
      res.writeHead(404, { 'Content-Type': TIPOS['.html'] });
      return res.end(fs.readFileSync(path.join(DOCS, '404.html')));
    }
    res.writeHead(200, { 'Content-Type': TIPOS[path.extname(f).toLowerCase()] || 'application/octet-stream' });
    fs.createReadStream(f).pipe(res);
  });
}

(async () => {
  const srv = servidor();
  await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
  const base = `http://127.0.0.1:${srv.address().port}/`;
  const nav = await chromium.launch();
  const fallos = [];
  const vistas = [
    { nombre: 'escritorio', viewport: { width: 1366, height: 900 } },
    { nombre: 'móvil', viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true },
  ];
  for (const v of vistas) {
    const ctx = await nav.newContext({ viewport: v.viewport, isMobile: !!v.isMobile, hasTouch: !!v.hasTouch });
    for (const p of PAGINAS) {
      const pg = await ctx.newPage();
      const mal = [];
      const esperado404 = p === 'no-existe/';
      pg.on('pageerror', (e) => mal.push(`error de JavaScript: ${e.message}`));
      pg.on('console', (m) => {
        if (m.type() === 'error' && !(esperado404 && /404/.test(m.text()))) mal.push(`consola: ${m.text()}`);
      });
      pg.on('response', (r) => {
        if (r.url().startsWith(base) && r.status() >= 400 && !(esperado404 && r.url() === base + p)) {
          mal.push(`${r.status()} ${r.url().slice(base.length - 1)}`);
        }
      });
      pg.on('requestfailed', (r) => {
        if (r.url().startsWith(base)) mal.push(`no carga ${r.url().slice(base.length - 1)}`);
      });
      try {
        await pg.goto(base + p, { waitUntil: 'networkidle', timeout: 30000 });
        if (v.isMobile) {
          const ancho = await pg.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
          if (ancho > 1) mal.push(`en móvil se sale ${ancho} px por la derecha (desplazamiento horizontal)`);
          const boton = await pg.$('.menu-toggle');
          if (boton && await boton.isVisible()) {
            await boton.click();
            if (await boton.getAttribute('aria-expanded') !== 'true') mal.push('el botón «Menú» no abre el menú');
            await boton.click();
            if (await boton.getAttribute('aria-expanded') !== 'false') mal.push('el botón «Menú» no cierra el menú');
          }
        }
      } catch (e) {
        mal.push(`no se pudo abrir: ${e.message.split('\n')[0]}`);
      }
      const nombre = `/${p}`;
      if (mal.length) {
        fallos.push(...[...new Set(mal)].map((m) => `${v.nombre} ${nombre} — ${m}`));
        console.log(`FALLA  ${v.nombre.padEnd(10)} ${nombre}`);
      } else {
        console.log(`bien   ${v.nombre.padEnd(10)} ${nombre}`);
      }
      await pg.close();
    }
    await ctx.close();
  }
  await nav.close();
  srv.close();
  console.log('');
  if (fallos.length) {
    console.log(`Resultado: FALLA (${fallos.length} problemas)`);
    for (const f of fallos) console.log('  ' + f);
    process.exit(1);
  }
  console.log(`Resultado: CORRECTO (${PAGINAS.length} páginas × ${vistas.length} tamaños)`);
})();
