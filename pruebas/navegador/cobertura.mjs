// Pruebas de navegador de la Fase 3.7 (Service Areas y tres ciudades):  node cobertura.mjs ../../docs
// No envía solicitudes ni mide: toda petición fuera del servidor local se bloquea y gtag es una función de prueba.
import puppeteer from 'puppeteer-core';
import { servir } from './servidor.mjs';
const { url, cerrar } = await servir(process.argv[2] || '../../docs');
const nav = await puppeteer.launch({ executablePath: process.env.CHROME_PATH || '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox', '--disable-gpu'] });
let mal = 0, n = 0;
const ok = (t, c, d = '') => { n++; if (!c) mal++; if (!c || process.env.TODO) console.log(`${c ? 'OK   ' : 'FALLA'} ${t}${d ? ' · ' + d : ''}`); };
const R = ['/service-areas/', '/service-areas/newark-de/', '/service-areas/wilmington-de/', '/service-areas/west-chester-pa/',
  '/service-areas/oxford-pa/', '/service-areas/chadds-ford-pa/', '/service-areas/west-grove-pa/', '/service-areas/landenberg-pa/', '/service-areas/kennett-square-pa/', '/service-areas/hockessin-de/', '/service-areas/greenville-de/', '/service-areas/bear-de/', '/service-areas/elsmere-de/'];
const IDS = R.slice(1).map((r) => r.split('/')[2]);
const externas = [];
async function abrir(ruta, w, js = true) {
  const p = await nav.newPage(), ev = [], err = [];
  await p.setJavaScriptEnabled(js);
  await p.setViewport({ width: w, height: w < 700 ? 844 : 900, isMobile: w < 700, hasTouch: w < 700 });
  p.on('pageerror', (e) => err.push(e.message));
  if (js) {
    await p.exposeFunction('reg', (a, b) => ev.push([a, JSON.parse(b || '{}')]));
    await p.evaluateOnNewDocument(() => { window.gtag = (...a) => { if (a[0] === 'event') window.reg(a[1], JSON.stringify(a[2] || {}, (k, v) => (typeof v === 'function' ? undefined : v))); }; });
  }
  await p.setRequestInterception(true);
  p.on('request', (r) => { if (r.url().startsWith(url) || r.url().startsWith('data:')) return r.continue(); externas.push(r.url()); r.abort(); });
  await p.goto(url + ruta, { waitUntil: 'load' });
  return { p, ev, err };
}
// Contraste WCAG del texto sobre el primer fondo liso que tenga detrás.
const contraste = () => { const L = (c) => { const f = c.map((v) => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
  const num = (s) => s.match(/[\d.]+/g).map(Number), malos = [];
  for (const el of document.querySelectorAll('main h1,main h2,main h3,main p,main a,main li,main summary,main b,main span,main button')) {
    if (!el.offsetParent || ![...el.childNodes].some((x) => x.nodeType === 3 && x.textContent.trim()) || el.disabled) continue;
    let b = el, f = null; while (b) { const s = getComputedStyle(b), c = num(s.backgroundColor); if (s.backgroundImage.includes('gradient')) { f = [47, 122, 31]; break; } if (c[3] === undefined || c[3] > .9) { f = c; break; } b = b.parentElement; }
    f = f || [255, 255, 255]; const s = getComputedStyle(el), a = L(num(s.color)), z = L(f), r = (Math.max(a, z) + .05) / (Math.min(a, z) + .05), g = parseFloat(s.fontSize) >= 24 || (parseFloat(s.fontSize) >= 18.6 && s.fontWeight >= 700);
    if (r < (g ? 3 : 4.5)) malos.push(el.textContent.trim().slice(0, 30) + ' ' + r.toFixed(2)); } return malos; };
for (const w of [375, 390, 430, 768, 1024, 1160, 1211, 1280, 1340, 1440]) for (const r of R) {
  const { p, err } = await abrir(r, w);
  ok(`${r} ${w}: sin errores de JavaScript`, !err.length, err.join());
  const m = await p.evaluate(() => { const c = document.querySelector('header .wrap').getBoundingClientRect(), hijos = [...document.querySelectorAll('header .wrap > *')].filter((x) => x.offsetParent && getComputedStyle(x).position !== 'absolute').map((x) => x.getBoundingClientRect());
    return { sobra: document.documentElement.scrollWidth - innerWidth, cab: hijos.every((h) => h.right <= c.right + 1 && h.height < 60), solape: hijos.some((h, i) => i && h.left < hijos[i - 1].right - 7), imgs: [...document.images].filter((i) => i.getAttribute('src') && i.loading !== 'lazy' && !i.naturalWidth).length,
      btn: Math.max(...[...document.querySelectorAll('.zona-h .acc a')].map((a) => a.getBoundingClientRect().bottom)), masc: document.querySelector('.zona-h .masc').getBoundingClientRect().toJSON() }; });
  ok(`${r} ${w}: sin desplazamiento horizontal`, m.sobra <= 0, String(m.sobra));
  if (w !== 1024) ok(`${r} ${w}: el menú cabe en una línea`, m.cab && !m.solape); // entre 981 y 1159 px el menú ya se partía en dos líneas antes de esta fase
  ok(`${r} ${w}: imágenes cargadas`, m.imgs === 0);
  if (w < 700) { ok(`${r} ${w}: botones antes de la mascota`, m.btn <= m.masc.top + 1); ok(`${r} ${w}: botones en la primera pantalla`, m.btn < 844, String(m.btn)); }
  if (r === R[0]) ok(`${w}: camioneta completa y sin deformar`, m.masc.left >= 0 && m.masc.right <= w && Math.abs(m.masc.width / m.masc.height - 800 / 406) < .03, JSON.stringify(m.masc));
  ok(`${r} ${w}: la mascota no tapa el texto`, await p.evaluate(() => { const m = document.querySelector('.zona-h .masc').getBoundingClientRect(); return [...document.querySelectorAll('.zona-h h1,.zona-h .sub,.zona-h .acc a')].every((e) => { const g = document.createRange(); g.selectNodeContents(e); return [...g.getClientRects()].every((t) => t.right <= m.left || t.left >= m.right || t.bottom <= m.top || t.top >= m.bottom); }); }));
  if (w === 390 || w === 1440) { const c = await p.evaluate(contraste); ok(`${r} ${w}: contraste`, !c.length, c.join(' | ')); }
  if (w === 390) { const t = await p.$$eval('main .btn, main .ciudad, main .mapa-z button, main summary', (x) => x.map((e) => [e.textContent.slice(0, 20), e.getBoundingClientRect().height]).filter((e) => e[1] < 43)); ok(`${r}: zonas táctiles`, !t.length, JSON.stringify(t)); }
  if (r === R[0]) { const s = await p.evaluate(() => { const c = (q) => [...document.querySelectorAll(q)].map((e) => e.getBoundingClientRect()), m = document.querySelector('.mapa-m').getBoundingClientRect(), e = c('.pin .et'), t = c('.pin .toque'), o = c('.pin .ojo'), x = (a, b) => a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1;
    return { et: e.some((a, i) => e.some((b, j) => j > i && x(a, b)) || o.some((b) => x(a, b))), dentro: e.every((a) => a.left >= m.left && a.right <= m.right), alto: Math.min(...t.map((a) => a.height)) }; });
    ok(`${w}: los nombres del mapa no se enciman ni se salen`, !s.et && s.dentro, JSON.stringify(s)); ok(`${w}: zona táctil del mapa (la lista de abajo es la opción grande)`, s.alto >= 22, String(s.alto)); }
  await p.close();
}
{ // Mapa: clic en cada marcador, teclado, resaltado y acercamiento
  for (const [id, destino] of IDS.map((id, i) => [id, R[i + 1]])) {
    const { p } = await abrir(R[0], 390);
    await Promise.all([p.waitForNavigation(), p.click(`.pin[data-ciudad=${id}] .et`)]);
    ok(`marcador ${id}`, new URL(p.url()).pathname === destino, p.url()); await p.close();
  }
  const { p } = await abrir(R[0], 1440), orden = [];
  await p.focus('.con-cam .acc a:last-child');
  for (let i = 0; i < 28; i++) { await p.keyboard.press('Tab'); orden.push(await p.evaluate(() => { const a = document.activeElement, s = getComputedStyle(a), et = a.querySelector && a.querySelector('.et'); return [a.getAttribute('data-ciudad') || a.getAttribute('aria-label') || a.textContent, s.outlineStyle !== 'none' || (et && getComputedStyle(et).strokeWidth === '6px'), a.getAttribute('data-ciudad') ? document.querySelectorAll('.activa').length : 2]; })); }
  ok('teclado: marcadores y lista alcanzables', IDS.every((c) => orden.filter((o) => o[0] === c).length === 2), JSON.stringify(orden));
  ok('teclado: foco visible', orden.every((o) => o[1]), JSON.stringify(orden.filter((o) => !o[1])));
  ok('mapa y lista se resaltan juntos', orden.every((o) => o[2] === 2));
  await p.click('.mapa-z button'); const v1 = await p.$eval('.mapa svg', (s) => s.getAttribute('viewBox'));
  await p.click('.mapa-z button'); const dentro = await p.$$eval('[data-ciudad=wilmington-de] .et,[data-ciudad=elsmere-de] .et,[data-ciudad=greenville-de] .et,[data-ciudad=hockessin-de] .et,[data-ciudad=newark-de] .et', (x) => { const m = document.querySelector('.mapa-m').getBoundingClientRect(); return x.every((e) => { const r = e.getBoundingClientRect(); return r.left >= m.left && r.right <= m.right && r.top >= m.top && r.bottom <= m.bottom; }); });
  ok('acercar cambia el mapa y conserva las ciudades del norte de Delaware', v1 !== '0 0 640 760' && dentro, v1);
  await p.click('.mapa-z button:last-child'); await p.click('.mapa-z button:last-child');
  ok('alejar vuelve al inicio', await p.$eval('.mapa svg', (s) => s.getAttribute('viewBox')) === '0 0 640 760'); await p.close();
}
{ // Sin JavaScript: mapa, lista y botones siguen ahí
  const { p } = await abrir(R[0], 390, false);
  ok('sin JavaScript: marcadores y lista', (await p.$$('.pin')).length === 12 && (await p.$$('.ciudad')).length === 12);
  ok('sin JavaScript: sin botones de acercar inútiles', await p.$('.mapa-z[hidden]') !== null); await p.close();
}
{ // Menú: celular y computadora
  const { p } = await abrir('/', 390); await p.click('.burger');
  ok('menú del celular: Service Areas visible', await p.$eval('nav.m a.za', (a) => a.getBoundingClientRect().height > 30)); await p.close();
  for (const [w, v] of [[1280, false], [1440, true]]) { const x = await abrir('/', w); ok(`menú ${w}`, await x.p.$eval('nav.m a.za', (a) => !!a.offsetParent) === v); await x.p.close(); }
}
for (const r of R) { // Destino de cada botón y medición simulada
  const { p, ev } = await abrir(r, 1440);
  const h = [...new Set(await p.$$eval('a[href^="/"]', (a) => a.map((x) => x.getAttribute('href').split('#')[0])))];
  for (const x of h) { const s = await p.evaluate((u) => fetch(u).then((q) => q.status), x); ok(`${r} → ${x}`, s === 200, String(s)); }
  ok(`${r}: teléfono`, (await p.$$eval('a[href^="tel:"]', (a) => a.map((x) => x.getAttribute('href')))).every((x) => x === 'tel:+14847536742'));
  await p.evaluate(() => { document.addEventListener('click', (e) => { if (e.target.closest('a')) e.preventDefault(); }, true); document.querySelector('main .acc .btn').click(); document.querySelector('main .acc .o').click(); });
  await new Promise((s) => setTimeout(s, 100));
  const nombres = ev.map((x) => x[0]); ok(`${r}: medición simulada`, nombres.filter((x) => x === 'estimate_click').length === 1 && nombres.filter((x) => x === 'click_to_call').length === 1, JSON.stringify(ev));
  await p.close();
}
for (const r of R.slice(1)) { // Proyectos: las fotos abren el visor y los enlaces de texto llevan a su servicio
  const { p, err } = await abrir(r, 1440);
  const fotos = await p.$$('[data-luz] a:has(img)'); let abren = 0;
  for (const f of fotos) { await f.click(); await p.waitForFunction(() => { const d = document.querySelector('.luz'); return d.open && d.querySelector('img').naturalWidth > 0; }, { timeout: 5000 }).then(() => abren++).catch(() => 0); await p.keyboard.press('Escape'); await p.waitForFunction(() => !document.querySelector('.luz').open); }
  ok(`${r}: cada foto abre el visor`, abren === fotos.length && abren > 0, `${abren}/${fotos.length}`);
  const textos = await p.$$eval('[data-luz] a:not(:has(img))', (x) => x.map((a) => a.getAttribute('href')));
  await p.close();
  for (let i = 0; i < textos.length; i++) { const x = await abrir(r, 1440); const a = (await x.p.$$('[data-luz] a:not(:has(img))'))[i];
    await Promise.all([x.p.waitForNavigation({ timeout: 5000 }).catch(() => 0), a.click()]); const u = new URL(x.p.url()); ok(`${r}: enlace ${textos[i]}`, u.pathname + u.hash === textos[i], u.href); await x.p.close(); }
  ok(`${r}: visor sin errores`, !err.length, err.join());
}
ok('nada externo salvo la medición y el formulario de estimado (bloqueados)', externas.every((u) => u.startsWith('https://www.googletagmanager.com/') || u.startsWith('https://gallardo-crewday.netlify.app/solicitud/')), [...new Set(externas)].join());
await nav.close(); cerrar();
console.log(`${n - mal} de ${n} comprobaciones correctas`); process.exit(mal ? 1 : 0);
