// Pruebas de navegador de la Fase 3.7 (navegación local):  node navegacion-local.mjs ../../vista-previa
// Sirve también para docs/ (sin fotos). No envía solicitudes reales: toda petición fuera del servidor local se bloquea,
// gtag es una función de prueba y la forma de CrewDay no se carga.
import puppeteer from 'puppeteer-core';
import { servir } from './servidor.mjs';
const dir = process.argv[2] || '../../vista-previa';
const { url, cerrar } = await servir(dir);
const nav = await puppeteer.launch({ executablePath: process.env.CHROME_PATH || '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox', '--disable-gpu'] });
let mal = 0, n = 0;
const ok = (t, c, d = '') => { n++; if (!c) mal++; if (!c || process.env.TODO) console.log(`${c ? 'OK   ' : 'FALLA'} ${t}${d ? ' · ' + d : ''}`); };
const CIUDADES = { 'newark-de': 'Newark', 'wilmington-de': 'Wilmington', 'west-chester-pa': 'West Chester' };
const DIV = [['lawn-care', '/lawn-care/'], ['landscaping', '/landscaping/'], ['fencing', '/fence-solution/'], ['hardscaping', '/hardscaping/']];
const PERMITIDOS = new Set(['service_area', 'destination_division', 'link_location', 'origin_city', 'origin_state', 'gallery_type', 'project_slug',
  'division_name', 'service_name', 'platform', 'source_division', 'entry_division']);
const externas = [], eventos = [];
// En la vista previa los enlaces son relativos ("../../lawn-care/index.html"); se comparan por la ruta pública.
const publica = (u) => new URL(u).pathname.replace(/index\.html$/, '');
async function abrir(ruta, w = 1440, ctx = nav) {
  const p = await ctx.newPage(), ev = [], err = [];
  await p.setViewport({ width: w, height: w < 700 ? 844 : 900, isMobile: w < 700, hasTouch: w < 700 });
  p.on('pageerror', (e) => err.push(e.message));
  await p.exposeFunction('reg', (a, b) => { const x = [a, JSON.parse(b || '{}')]; ev.push(x); eventos.push(x); });
  await p.evaluateOnNewDocument(() => { window.gtag = (...a) => { if (a[0] === 'event') window.reg(a[1], JSON.stringify(a[2] || {}, (k, v) => (typeof v === 'function' ? undefined : v))); }; });
  await p.setRequestInterception(true);
  p.on('request', (r) => { if (r.url().startsWith(url) || r.url().startsWith('data:')) return r.continue(); externas.push(r.url()); r.abort(); });
  await p.goto(url + ruta, { waitUntil: 'load' });
  return { p, ev, err };
}
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));
const conFotos = await (async () => { const { p } = await abrir('/service-areas/newark-de/'); const s = await p.$('#our-work'); await p.close(); return !!s; })();
console.log(`Carpeta: ${dir} · fotos locales: ${conFotos ? 'sí (vista previa)' : 'no'}`);

// 1. Diseño en los seis anchos pedidos.
for (const w of [375, 390, 430, 768, 1024, 1440]) for (const c of ['', ...Object.keys(CIUDADES)]) {
  const r = `/service-areas/${c ? c + '/' : ''}`;
  const { p, err } = await abrir(r, w);
  await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { scrollTo(0, y); await new Promise((z) => setTimeout(z, 30)); } });
  const m = await p.evaluate(() => {
    const dz = [...document.querySelectorAll('.dz')].map((a) => a.getBoundingClientRect());
    const filas = new Set(dz.map((b) => Math.round(b.top))).size;
    const chico = [...document.querySelectorAll('main a, main button, main summary')].filter((a) => a.offsetParent && a.closest('.dz,.tl-filtros,.tl-todas,.cz')).filter((a) => { const b = a.getBoundingClientRect(); return b.height < 24; }).length;
    return { sobra: document.documentElement.scrollWidth - innerWidth, filas, n: dz.length, chico,
      rotas: [...document.images].filter((i) => i.getAttribute('src') && i.complete && !i.naturalWidth).map((i) => i.src) };
  });
  ok(`${r} ${w}: sin errores de JavaScript`, !err.length, err.join());
  ok(`${r} ${w}: sin desplazamiento horizontal`, m.sobra <= 0, String(m.sobra));
  ok(`${r} ${w}: imágenes cargan`, !m.rotas.length, m.rotas.join());
  if (c) {
    ok(`${r} ${w}: cuatro divisiones`, m.n === 4);
    ok(`${r} ${w}: divisiones en ${w > 1024 ? '1 fila' : '2 filas (2 columnas)'}`, m.filas === (w > 1024 ? 1 : 2), String(m.filas));
    ok(`${r} ${w}: objetivos táctiles de 24 px o más`, m.chico === 0, String(m.chico));
  }
  await p.close();
}

// 2. Los 12 enlaces de división: clic en toda la tarjeta, misma pestaña, ruta canónica, evento division_click.
for (const [c, nombre] of Object.entries(CIUDADES)) for (const [id, ruta] of DIV) {
  const { p, ev } = await abrir(`/service-areas/${c}/`, 390);
  const antes = (await nav.pages()).length;
  const a = await p.$(`a.dz[data-division-click="${id}"]`);
  const txt = await a.evaluate((x) => x.textContent);
  await a.scrollIntoView(); await esperar(50);
  const b = await a.boundingBox();
  await Promise.all([p.waitForNavigation({ waitUntil: 'load' }), p.mouse.click(b.x + b.width - 18, b.y + 18)]); // esquina: toda la tarjeta enlaza
  ok(`${nombre} → ${id}: llega a ${ruta}`, publica(p.url()) === ruta, publica(p.url()));
  ok(`${nombre} → ${id}: misma pestaña y texto Explore Services`, (await nav.pages()).length === antes && txt.includes('Explore Services'));
  ok(`${nombre} → ${id}: division_click sin datos personales`, ev.some(([e, x]) => e === 'division_click' && x.destination_division === id && x.origin_city === nombre));
  await p.close();
}

// 3. Teclado: Tab hasta la primera tarjeta, foco visible y Enter navega.
{
  const { p } = await abrir('/service-areas/newark-de/', 1440);
  let foco = '';
  for (let i = 0; i < 80 && !foco; i++) { await p.keyboard.press('Tab'); foco = await p.evaluate(() => (document.activeElement.matches('a.dz') ? document.activeElement.getAttribute('data-division-click') : '')); }
  const anillo = await p.evaluate(() => getComputedStyle(document.activeElement).outlineStyle);
  ok('Teclado: se llega a la tarjeta Lawn Care con Tab', foco === 'lawn-care', foco);
  ok('Teclado: foco visible en la tarjeta', anillo !== 'none', anillo);
  await Promise.all([p.waitForNavigation({ waitUntil: 'load' }), p.keyboard.press('Enter')]);
  ok('Teclado: Enter abre Lawn Care', publica(p.url()) === '/lawn-care/');
  await p.close();
}

// 4. Botones independientes de estimado.
for (const [c, nombre] of Object.entries(CIUDADES)) {
  const { p } = await abrir(`/service-areas/${c}/`);
  const hrefs = await p.$$eval('.zona-h .acc a.btn:not(.o), .cta a.btn:not(.o)', (as) => as.map((a) => a.href));
  // Newark: forma general. Wilmington y West Chester ya iban a la forma de su trabajo principal (Fase 3.7 publicada).
  const esperado = { 'newark-de': '/get-an-estimate/', 'wilmington-de': '/get-an-estimate/fencing/', 'west-chester-pa': '/get-an-estimate/landscaping/' }[c];
  ok(`${nombre}: el encabezado y la llamada final llevan a la forma (${esperado})`, hrefs.length === 2 && hrefs.every((h) => publica(h) === esperado), hrefs.map(publica).join());
  const tel = await p.$$eval('a[href^="tel:"]', (as) => as.length);
  ok(`${nombre}: acceso directo al teléfono`, tel >= 2);
  await p.close();
}

// 5. Ciudad de origen: Newark → Lawn Care → Aeration & Overseeding → forma de Lawn Care; luego cambio manual de ciudad.
{
  const ctx = await nav.createBrowserContext();
  const { p } = await abrir('/service-areas/newark-de/', 1440, ctx);
  const ir = async (sel) => { await Promise.all([p.waitForNavigation({ waitUntil: 'load' }), p.click(sel)]); };
  await ir('a.dz[data-division-click="lawn-care"]');
  await ir('main a[href*="aeration-overseeding"]');
  // La forma real de CrewDay está bloqueada (petición externa): solo se revisa lo que el sitio le entregaría.
  await ir('main a[href*="get-an-estimate/lawn-care"]');
  const o = await p.evaluate(() => JSON.parse(sessionStorage.getItem('gl-origen')));
  const att = await p.evaluate(() => (typeof att === 'function' ? att() : null));
  const esperado = { origin_city: 'Newark', origin_state: 'DE', landing_page: '/service-areas/newark-de/', origin_division: 'Lawn Care',
    selected_service: 'Aeration & Overseeding', conversion_page: '/get-an-estimate/lawn-care/' };
  ok('Origen: se conserva el recorrido Newark → Lawn Care → Aeration → forma', JSON.stringify(o) === JSON.stringify(esperado), JSON.stringify(o));
  ok('Origen: la forma lo prepara para generate_lead y CrewDay', JSON.stringify(att) === JSON.stringify(esperado), JSON.stringify(att));
  ok('Origen: la URL no lleva parámetros', !new URL(p.url()).search);
  const ls = await p.evaluate(() => Object.keys(localStorage).filter((k) => k !== 'gl-analytics'));
  ok('Origen: no se guarda nada en localStorage', !ls.length, ls.join());
  await p.goto(url + '/service-areas/wilmington-de/', { waitUntil: 'load' });
  const o2 = await p.evaluate(() => JSON.parse(sessionStorage.getItem('gl-origen')));
  ok('Origen: visitar otra ciudad cambia la ciudad de origen', o2.origin_city === 'Wilmington' && o2.landing_page === '/service-areas/wilmington-de/', JSON.stringify(o2));
  await p.goto(url + '/hardscaping/', { waitUntil: 'load' });
  const o3 = await p.evaluate(() => JSON.parse(sessionStorage.getItem('gl-origen')));
  ok('Origen: cambiar de división se refleja sin perder la ciudad', o3.origin_division === 'Hardscaping' && o3.origin_city === 'Wilmington', JSON.stringify(o3));
  await ctx.close();
  // Visita directa a la forma sin pasar por una ciudad: no se inventa ciudad.
  const ctx2 = await nav.createBrowserContext();
  const { p: q } = await abrir('/get-an-estimate/', 1440, ctx2);
  ok('Origen: sin página local no hay ciudad de origen', await q.evaluate(() => !att().origin_city));
  await ctx2.close();
}

// 6. Galería: abrir, filtros, foto grande en diálogo, Escape y foco de regreso (solo con fotos).
if (conFotos) {
  const { p, ev } = await abrir('/service-areas/newark-de/', 390);
  ok('Galería: service_area_view al entrar', ev.some(([e, x]) => e === 'service_area_view' && x.service_area === 'newark-de'));
  await p.click('.tl-todas > summary');
  await esperar(100);
  ok('Galería: gallery_open al abrir todas las fotos', ev.filter(([e]) => e === 'gallery_open').length === 1);
  const todas = await p.$$eval('.tl-gal .tl-card', (x) => x.filter((c) => !c.hidden).length);
  await p.click('.tl-filtros button[data-filtro="fencing"]');
  const fil = await p.$$eval('.tl-gal .tl-card', (x) => x.filter((c) => !c.hidden).map((c) => c.getAttribute('data-division')));
  ok('Galería: el filtro Fencing deja solo cercas', fil.length > 0 && fil.length < todas && fil.every((d) => d.split(' ').includes('fencing')), fil.join());
  ok('Galería: el botón del filtro indica su estado', await p.$eval('.tl-filtros button[data-filtro="fencing"]', (b) => b.getAttribute('aria-pressed') === 'true'));
  await p.click('.tl-filtros button[data-filtro=""]');
  await p.click('.tl-gal [data-proyecto] .tl-f');
  await esperar(150);
  ok('Galería: la foto grande se abre en un diálogo', await p.$eval('dialog.tl-dl', (d) => d.open && !!d.querySelector('img').getAttribute('src')));
  ok('Galería: project_view para fotos de un proyecto', ev.some(([e, x]) => e === 'project_view' && x.project_slug));
  await p.keyboard.press('Escape');
  await esperar(100);
  ok('Galería: Escape cierra y el foco regresa a la miniatura', await p.evaluate(() => !document.querySelector('dialog.tl-dl').open && document.activeElement.classList.contains('tl-f')));
  await p.close();
  const { p: w } = await abrir('/service-areas/wilmington-de/', 1440);
  await w.click('a.tl-mas');
  ok('Galería: "+2 more photos" abre la galería', await w.$eval('.tl-todas', (d) => d.open));
  await w.close();
}

// 7. Enlaces internos rotos desde las páginas de esta fase y las divisiones.
{
  const vistos = new Set(), malos = [];
  for (const r of ['/service-areas/', ...Object.keys(CIUDADES).map((c) => `/service-areas/${c}/`), ...DIV.map((d) => d[1])]) {
    const { p } = await abrir(r);
    const hrefs = await p.$$eval('a[href]', (as) => as.map((a) => new URL(a.getAttribute('href'), location.href).href).filter((h) => h.startsWith(location.origin)));
    for (const h of hrefs) { const u = h.split('#')[0]; if (vistos.has(u)) continue; vistos.add(u); const res = await fetch(u); if (res.status !== 200) malos.push(`${res.status} ${publica(u)}`); }
    await p.close();
  }
  ok(`Sin enlaces internos rotos (${vistos.size} revisados)`, !malos.length, malos.join(', '));
}

// 8. Ningún evento lleva datos personales ni parámetros desconocidos; nada salió del servidor local.
const raros = eventos.flatMap(([e, x]) => Object.keys(x).filter((k) => !PERMITIDOS.has(k)).map((k) => `${e}.${k}`));
ok('Eventos sin datos personales ni parámetros desconocidos', !raros.length, [...new Set(raros)].join());
ok('Eventos sin correos ni teléfonos', !eventos.some(([, x]) => /@|\d{3}\D?\d{3}\D?\d{4}/.test(JSON.stringify(x))));
// En docs/ el cargador de GA4 intenta descargarse y se bloquea: la prueba nunca envía datos reales.
const fuera = externas.filter((u) => !u.includes('gallardo-crewday.netlify.app/solicitud') && !u.startsWith('https://www.googletagmanager.com/gtag/js'));
ok('Ninguna petición externa (la forma de CrewDay queda bloqueada a propósito)', !fuera.length, [...new Set(fuera)].slice(0, 5).join());

await nav.close(); await cerrar();
console.log(`${n - mal} de ${n} comprobaciones correctas`);
process.exit(mal ? 1 : 0);
