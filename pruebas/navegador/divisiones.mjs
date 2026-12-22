// Pruebas de navegador de la Fase 3.4.5 (divisiones), contra un build de prototipo:
//   python3 build.py --divisiones --salida /tmp/div && node divisiones.mjs /tmp/div
// Cubre: menú All Services y desplegables (clic, teclado, Escape, clic afuera), menú móvil, logo de la división,
// eventos de GA4 (content_group, division_name, division_switch sin service_click, link_location) y atribución
// hasta generate_lead en el formulario compartido. También desbordamiento horizontal de 320 a 1920 px.
import puppeteer from 'puppeteer-core';
import { servir } from './servidor.mjs';

const dir = process.argv[2];
if (!dir) { console.error('Uso: node divisiones.mjs <carpeta-build-con-divisiones>'); process.exit(2); }
const { url, cerrar } = await servir(dir);
const nav = await puppeteer.launch({ executablePath: process.env.CHROME_PATH || '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox', '--disable-gpu'] });
const res = [];
const ok = (n, c, d = '') => { res.push(c); console.log(`${c ? 'OK  ' : 'FALLA'} ${n}${d ? ' · ' + d : ''}`); };
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));
const DIV = { '/fence-solution/': 'fencing', '/lawn-mowing/': 'lawn-care', '/hardscaping/': 'hardscaping' };

async function pagina(ruta, ancho = 1280, pagina = null) {
  const p = pagina || await nav.newPage();
  await p.setViewport({ width: ancho, height: ancho < 700 ? 844 : 900, isMobile: ancho < 700, hasTouch: ancho < 700 });
  const ev = [];
  if (!pagina) {
    await p.exposeFunction('reg', (n, x) => ev.push({ n, p: x ? JSON.parse(x) : {} }));
    await p.evaluateOnNewDocument(() => {
      window.gtag = function (...a) { if (a[0] === 'event' || a[0] === 'config') window.reg(a[0] === 'config' ? 'config' : a[1], a[2] ? JSON.stringify(a[2], (k, v) => (typeof v === 'function' ? undefined : v)) : ''); };
    });
    await p.setRequestInterception(true);
    p.on('request', (r) => (r.url().startsWith(url) ? r.continue() : r.abort()));
  }
  await p.goto(url + ruta, { waitUntil: 'load' });
  return { p, ev };
}
const sinNav = (p) => p.evaluate(() => { document.addEventListener('click', (e) => { const a = e.target.closest('a[href]'); if (a && !a.getAttribute('href').startsWith('#')) e.preventDefault(); }, true); });

for (const [ruta, did] of Object.entries(DIV)) {
  // Escritorio: selector con clic, teclado y Escape.
  {
    const { p, ev } = await pagina(ruta);
    const cfg = ev.find((e) => e.n === 'config');
    ok(`${did}: content_group en config`, cfg && cfg.p.content_group === did, JSON.stringify(cfg && cfg.p.content_group));
    const sv = ev.filter((e) => e.n === 'service_view');
    ok(`${did}: service_view una vez con division_name`, sv.length === 1 && sv[0].p.division_name === did);
    const abierto = () => p.$eval('#dv-sel', (x) => !x.hidden && x.getBoundingClientRect().height > 50);
    ok(`${did}: All Services empieza cerrado`, !(await abierto()));
    await p.click('button[aria-controls=dv-sel]');
    ok(`${did}: clic abre All Services`, await abierto() && await p.$eval('button[aria-controls=dv-sel]', (b) => b.getAttribute('aria-expanded') === 'true'));
    const ops = await p.$$eval('#dv-sel a', (as) => as.map((a) => [a.getAttribute('href'), a.getAttribute('aria-current')]));
    ok(`${did}: primero el sitio principal y último Explore All`, ops[0][0] === '/' && ops[ops.length - 1][0] === '/#services', JSON.stringify(ops.map((o) => o[0])));
    ok(`${did}: marca la división actual`, ops.some((o) => o[0] === ruta && o[1] === 'page'));
    ok(`${did}: All Services enlaza Hardscaping (Fase 3.4.6)`, ops.some((o) => o[0] === '/hardscaping/'));
    await p.keyboard.press('Escape');
    ok(`${did}: Escape cierra y devuelve el foco`, !(await abierto()) && await p.evaluate(() => document.activeElement.getAttribute('aria-controls') === 'dv-sel'));
    await p.keyboard.press('Enter');
    await p.keyboard.press('Tab');
    const foco = await p.evaluate(() => document.activeElement.closest('#dv-sel') !== null);
    ok(`${did}: teclado abre y el Tab entra al panel`, (await abierto()) && foco);
    await p.mouse.click(30, 600);
    ok(`${did}: clic afuera cierra`, !(await abierto()));
    // division_switch sin service_click.
    await sinNav(p);
    await p.click('button[aria-controls=dv-sel]');
    ev.length = 0;
    const otra = ruta === '/fence-solution/' ? '/lawn-mowing/' : '/fence-solution/';
    await p.click(`#dv-sel a[href="${otra}"]`);
    await esperar(150);
    const sw = ev.filter((e) => e.n === 'division_switch');
    ok(`${did}: division_switch con origen y destino`, sw.length === 1 && sw[0].p.source_division === did && sw[0].p.destination_division === DIV[otra] && sw[0].p.link_location === 'all_services', JSON.stringify(ev));
    ok(`${did}: sin service_click duplicado`, !ev.some((e) => e.n === 'service_click'));
    ev.length = 0;
    await p.click('.dv-top a.btn');
    await esperar(100);
    const est = ev.filter((e) => e.n === 'estimate_click');
    ok(`${did}: estimate_click de cabecera`, est.length === 1 && est[0].p.link_location === 'division_header' && est[0].p.division_name === did, JSON.stringify(est));
    ok(`${did}: logo vuelve al inicio de la división`, await p.$eval('.dv-logo', (a) => a.getAttribute('href')) === ruta);
    const gl = await p.evaluate(() => sessionStorage.getItem('gl-div'));
    ok(`${did}: guarda la división de la sesión (sin datos personales)`, gl === did, gl);
    // Atribución hasta el formulario compartido (misma pestaña: misma sesión).
    const r2 = await pagina('/get-an-estimate/', 1280, p);
    ev.length = 0;
    await p.evaluate(() => window.dispatchEvent(new MessageEvent('message', { origin: 'https://gallardo-crewday.netlify.app', source: document.getElementById('forma').contentWindow, data: { crewday: 'solicitud', enviada: true } })));
    await esperar(300);
    const gen = ev.filter((e) => e.n === 'generate_lead');
    ok(`${did}: generate_lead una vez con division_name`, gen.length === 1 && gen[0].p.division_name === did, JSON.stringify(gen));
    await p.close();
  }
  // Móvil: menú hamburguesa, selector dentro del menú, ancla cierra el menú.
  {
    const { p } = await pagina(ruta, 390);
    const vis = (s) => p.$eval(s, (x) => { const r = x.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(x).display !== 'none'; });
    ok(`${did} móvil: Get an Estimate visible sin abrir el menú`, await vis('.dv-top a.btn'));
    ok(`${did} móvil: menú cerrado al cargar`, !(await vis('#menu')));
    await p.click('.burger');
    ok(`${did} móvil: hamburguesa abre el menú`, await vis('#menu') && await p.$eval('.burger', (b) => b.getAttribute('aria-expanded') === 'true'));
    await p.click('button[aria-controls=dv-sel]');
    ok(`${did} móvil: All Services se despliega dentro del menú`, await vis('#dv-sel'));
    ok(`${did} móvil: llamada visible en el menú`, await vis('.dv-tel-m'));
    await p.click('button[aria-controls=dv-sel]');
    await p.click('#menu > a[href^="#"]');
    await esperar(300);
    ok(`${did} móvil: elegir una sección cierra el menú`, !(await vis('#menu')));
    await p.close();
  }
}

// Atribución de generate_lead al navegar entre divisiones (misma pestaña = misma sesión).
async function recorrido(rutas) {
  const { p, ev } = await pagina(rutas[0]);
  for (const r of rutas.slice(1)) await pagina(r, 1280, p);
  ev.length = 0;
  await p.evaluate(() => window.dispatchEvent(new MessageEvent('message', { origin: 'https://gallardo-crewday.netlify.app', source: document.getElementById('forma').contentWindow, data: { crewday: 'solicitud', enviada: true } })));
  await esperar(300);
  const g = ev.filter((e) => e.n === 'generate_lead');
  await p.close();
  return g;
}
for (const [rutas, ultima, entrada] of [
  [['/fence-solution/', '/lawn-mowing/', '/get-an-estimate/'], 'lawn-care', 'fencing'],
  [['/lawn-mowing/', '/fence-solution/', '/get-an-estimate/'], 'fencing', 'lawn-care'],
  [['/fence-solution/', '/', '/get-an-estimate/'], 'gallardo-landscaping', 'fencing'],
  [['/', '/lawn-mowing/', '/get-an-estimate/', '/get-an-estimate/'], 'lawn-care', 'gallardo-landscaping'],
  [['/get-an-estimate/'], 'gallardo-landscaping', 'gallardo-landscaping'],
]) {
  const g = await recorrido(rutas);
  ok(`generate_lead ${rutas.join(' → ')}: última ${ultima}, entrada ${entrada}, una sola vez`,
    g.length === 1 && g[0].p.division_name === ultima && g[0].p.entry_division === entrada, JSON.stringify(g.map((x) => x.p)));
}

// Primera pantalla en celular: H1, botón principal y mascota visibles sin desplazarse.
for (const [w, h] of [[375, 812], [390, 844], [430, 932]]) {
  for (const ruta of Object.keys(DIV)) {
    const p = await nav.newPage();
    await p.setRequestInterception(true);
    p.on('request', (r) => (r.url().startsWith(url) ? r.continue() : r.abort()));
    await p.setViewport({ width: w, height: h, isMobile: true, hasTouch: true });
    await p.goto(url + ruta, { waitUntil: 'load' });
    const d = await p.evaluate(() => { const r = (s) => document.querySelector(s).getBoundingClientRect();
      return { h1: r('.hero h1').bottom, btn: r('.hero .acc .btn').bottom, masc: r('.hero .masc').bottom, mascW: r('.hero .masc').width, vh: innerHeight }; });
    ok(`${ruta} ${w}×${h}: título, botón y mascota en la primera pantalla`, d.h1 <= d.vh && d.btn <= d.vh && d.masc <= d.vh && d.mascW >= 200, JSON.stringify(d));
    await p.close();
  }
}

// Fence Types: desplegable con anclas.
{
  const { p } = await pagina('/fence-solution/');
  await p.click('button[aria-controls=dv-dd-1]');
  const n = await p.$$eval('#dv-dd-1 a', (as) => as.length);
  await p.click('#dv-dd-1 a[href="#gates"], #dv-dd-1 a[href="#compare-fences"]');
  await esperar(300);
  const y = await p.evaluate(() => document.getElementById('compare-fences').getBoundingClientRect().top);
  ok('Fence Types: 6 tipos y el ancla queda visible bajo la cabecera', n === 6 && y >= 60 && y < 200, `${n} · ${Math.round(y)}`);
  ok('Fence Types: se cierra al elegir', await p.$eval('#dv-dd-1', (x) => x.hidden));
  await p.close();
}

// Desbordamiento horizontal, con el menú cerrado y abierto.
{
  const p = await nav.newPage();
  await p.setRequestInterception(true);
  p.on('request', (r) => (r.url().startsWith(url) ? r.continue() : r.abort()));
  const fallas = [];
  for (const ruta of Object.keys(DIV)) {
    for (const w of [320, 360, 375, 390, 414, 430, 768, 1024, 1160, 1161, 1280, 1440, 1920]) {
      await p.setViewport({ width: w, height: 800, isMobile: w < 700, hasTouch: w < 700 });
      await p.goto(url + ruta, { waitUntil: 'load' });
      for (const estado of ['cerrado', 'abierto']) {
        if (estado === 'abierto') {
          if (w <= 1160) await p.click('.burger');
          await p.click('button[aria-controls=dv-sel]');
        }
        const d = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
          fuera: [...document.querySelectorAll('.dv-top *')].filter((x) => { const r = x.getBoundingClientRect(); return r.width && (r.right > document.documentElement.clientWidth + 1 || r.left < -1); }).length }));
        if (d.sw > d.cw + 1 || d.fuera) fallas.push(`${ruta} ${w} ${estado} ${JSON.stringify(d)}`);
      }
    }
  }
  ok('sin desbordamiento horizontal de 320 a 1920 px (menú cerrado y abierto)', fallas.length === 0, fallas.slice(0, 4).join(' | '));
  await p.close();
}

await nav.close();
await cerrar();
const malas = res.filter((x) => !x).length;
console.log(`\n${res.length - malas}/${res.length} pruebas correctas.`);
process.exit(malas ? 1 : 0);
