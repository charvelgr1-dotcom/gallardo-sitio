// Medición por ciudad y ciudad de origen:  node medicion-ciudades.mjs ../../docs
// gtag es una función de prueba; toda petición fuera del servidor local se bloquea (no se envía nada real).
import puppeteer from 'puppeteer-core';
import { servir } from './servidor.mjs';
const { url, cerrar } = await servir(process.argv[2] || '../../docs');
const nav = await puppeteer.launch({ executablePath: process.env.CHROME_PATH || '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox', '--disable-gpu'] });
let mal = 0, n = 0;
const ok = (t, c, d = '') => { n++; if (!c) mal++; console.log(`${c ? 'OK   ' : 'FALLA'} ${t}${!c && d ? ' · ' + d : ''}`); };
const PERMITIDOS = new Set(['service_area', 'destination_division', 'link_location', 'origin_city', 'gallery_page', 'service_name',
  'division_name', 'project_slug', 'platform', 'source_division', 'entry_division', 'selected_service']);
const todos = [];
const ctx = await nav.createBrowserContext();
const p = await ctx.newPage();
const ev = [];
await p.exposeFunction('reg', (a, b) => { const x = [a, JSON.parse(b || '{}')]; ev.push(x); todos.push(x); });
await p.evaluateOnNewDocument(() => { window.gtag = (...a) => { if (a[0] === 'event') window.reg(a[1], JSON.stringify(a[2] || {}, (k, v) => (typeof v === 'function' ? undefined : v))); }; });
await p.setRequestInterception(true);
p.on('request', (r) => (r.url().startsWith(url) ? r.continue() : r.abort()));
// Evita navegar en los clics que solo miden.
const sinIr = () => p.evaluate(() => document.addEventListener('click', (e) => e.preventDefault()));
const quita = () => ev.splice(0);
const ir = (r) => p.goto(url + r, { waitUntil: 'load' });

await ir('/service-areas/newark-de/');
ok('Newark: service_area_view', ev.some(([e, x]) => e === 'service_area_view' && x.service_area === 'newark-de'));
let o = await p.evaluate(() => window.glOrigen());
ok('Newark: se guarda la ciudad de origen', o.ciudad === 'Newark, DE' && o.pagina === '/service-areas/newark-de/', JSON.stringify(o));
await sinIr(); quita();
const DIVS = [['/lawn-care/', 'lawn-care'], ['/landscaping/', 'landscaping'], ['/fence-solution/', 'fencing'], ['/hardscaping/', 'hardscaping']];
const hay = await p.$$eval('main a[href]', (as) => as.map((a) => a.getAttribute('href')));
ok('Newark enlaza al menos tres divisiones desde el contenido', DIVS.filter(([h]) => hay.includes(h)).length >= 3);
for (const [href, id] of DIVS.filter(([h]) => hay.includes(h))) {
  quita();
  await p.evaluate((h) => document.querySelector(`main a[href="${h}"]`).click(), href);
  ok(`Newark → ${id}: division_click y nada más`, ev.length === 1 && ev[0][0] === 'division_click' && ev[0][1].destination_division === id && ev[0][1].service_area === 'newark-de', JSON.stringify(ev));
}
quita();
await p.evaluate(() => document.querySelector('[data-luz] a').click());
ok('Galería de la ciudad: gallery_open', ev.length === 1 && ev[0][0] === 'gallery_open' && ev[0][1].gallery_page === '/service-areas/newark-de/', JSON.stringify(ev));
quita();
await p.evaluate(() => document.querySelector('main a[href^="tel:"]').click());
ok('Llamada desde la ciudad: click_to_call con origin_city', ev.some(([e, x]) => e === 'click_to_call' && x.origin_city === 'Newark, DE'));
quita();
await p.evaluate(() => document.querySelector('a[href^="/get-an-estimate"]').click());
ok('Botón de estimado: estimate_click con origin_city', ev.some(([e, x]) => e === 'estimate_click' && x.origin_city === 'Newark, DE'));

await ir('/lawn-mowing/');
o = await p.evaluate(() => window.glOrigen());
ok('Servicio visto: se conserva la ciudad y se guarda el servicio', o.ciudad === 'Newark, DE' && o.servicio === 'lawn-mowing', JSON.stringify(o));
await sinIr(); quita();
await p.evaluate(() => document.querySelector('main a[href="/landscaping/"], main a[href="/hardscaping/"]')?.click());
ok('Fuera de una ciudad no se manda division_click', !ev.some(([e]) => e === 'division_click'));

await ir('/get-an-estimate/');
ok('Forma: la ciudad de origen sigue disponible', (await p.evaluate(() => window.glOrigen().ciudad)) === 'Newark, DE');
ok('Forma: la URL no lleva parámetros', !new URL(p.url()).search);

await ir('/service-areas/wilmington-de/');
o = await p.evaluate(() => window.glOrigen());
ok('Otra ciudad: cambia la ciudad de origen', o.ciudad === 'Wilmington, DE', JSON.stringify(o));
ok('Nada en localStorage salvo la preferencia de cookies', (await p.evaluate(() => Object.keys(localStorage).filter((k) => k !== 'gl-analytics'))).length === 0);
await ctx.close();

// Sin pasar por una ciudad no se inventa ciudad.
const c2 = await nav.createBrowserContext(); const q = await c2.newPage();
await q.goto(url + '/get-an-estimate/', { waitUntil: 'load' });
ok('Visita directa a la forma: sin ciudad de origen', !(await q.evaluate(() => window.glOrigen().ciudad)));
await c2.close();

const raros = todos.flatMap(([e, x]) => Object.keys(x).filter((k) => !PERMITIDOS.has(k)).map((k) => `${e}.${k}`));
ok('Eventos sin parámetros desconocidos', !raros.length, [...new Set(raros)].join());
ok('Eventos sin correos ni teléfonos', !todos.some(([, x]) => /@|\d{3}\D?\d{3}\D?\d{4}/.test(JSON.stringify(x))));
await nav.close(); await cerrar();
console.log(`${n - mal} de ${n} comprobaciones correctas`);
process.exit(mal ? 1 : 0);
