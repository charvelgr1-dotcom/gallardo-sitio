// Fase 3.8, Our Work:  node galeria.mjs ../../docs   (no envía nada; todo lo externo se bloquea)
import puppeteer from 'puppeteer-core';
import { servir } from './servidor.mjs';
const { url, cerrar } = await servir(process.argv[2] || '../../docs');
const nav = await puppeteer.launch({ executablePath: process.env.CHROME_PATH || '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox', '--disable-gpu'] });
let n = 0, mal = 0; const ok = (t, c, d = '') => { n++; if (!c) { mal++; console.log('FALLA', t, d); } };
async function abrir(r, w, js = true) { const p = await nav.newPage(); p.err = []; p.on('pageerror', (e) => p.err.push(e.message)); await p.setJavaScriptEnabled(js); await p.setViewport({ width: w, height: 844, isMobile: w < 700, hasTouch: w < 700 });
  await p.setRequestInterception(true); p.on('request', (q) => (q.url().startsWith(url) ? q.continue() : q.abort())); await p.goto(url + r, { waitUntil: 'load' }); return p; }
const vis = (p) => p.$$eval('.ow-c', (x) => x.filter((a) => a.offsetParent).map((a) => a.dataset.s));
for (const w of [375, 390, 768, 1024, 1440]) {
  const p = await abrir('/our-work/', w), total = (await p.$$('.ow-c')).length;
  ok(`${w}: sin desplazamiento horizontal`, await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  ok(`${w}: 12 al inicio`, (await vis(p)).length === 12);
  ok(`${w}: zonas táctiles`, await p.$$eval('.ow-f button, .ow-m, .ow-c .btn', (x) => x.filter((b) => b.offsetParent).every((b) => b.getBoundingClientRect().height >= 44)));
  for (const s of ['lawn-care', 'landscaping', 'fencing', 'hardscaping', 'property-cleanup']) {
    await p.$eval(`.ow-f [value=${s}]`, (b) => b.click()); const v = await vis(p);
    ok(`${w}: filtro ${s}`, v.length >= 4 && v.every((x) => x === s) && (await p.$eval(`.ow-f [value=${s}]`, (b) => b.getAttribute('aria-pressed'))) === 'true' && (await p.$eval('.ow-n', (x) => x.textContent)).startsWith(`${v.length} of ${v.length}`), v.join());
  }
  await p.$eval('.ow-f [value=all]', (b) => b.click()); await p.$eval('.ow-m', (b) => b.click());
  ok(`${w}: ver todos`, (await vis(p)).length === total && await p.$eval('.ow-m', (b) => b.hidden));
  ok(`${w}: sin errores`, !p.err.length, p.err.join());
  if (w === 1440 || w === 390) { const f = await p.$$('.ow-i a'); let a = 0; for (const x of f) { await x.click(); await p.waitForFunction(() => { const d = document.querySelector('.luz'); return d.open && d.querySelector('img').naturalWidth > 0; }, { timeout: 5000 }).then(() => a++).catch(() => 0); await p.keyboard.press('Escape'); await p.waitForFunction(() => !document.querySelector('.luz').open); } ok(`${w}: visor`, a === f.length, `${a}/${f.length}`);
    for (const h of new Set(await p.$$eval('main a[href^="/"]', (x) => x.map((q) => q.getAttribute('href'))))) { const [r, k] = h.split('#'); const s = await p.evaluate(async (u) => { const q = await fetch(u); return [q.status, await q.text()]; }, r); ok(`enlace ${h}`, s[0] === 200 && (!k || s[1].includes(`id="${k}"`))); } }
  await p.close();
}
{ const p = await abrir('/our-work/#fencing', 390); const v = await vis(p); ok('enlace directo a un servicio', v.length >= 4 && v.every((x) => x === 'fencing')); await p.close(); }
{ const p = await abrir('/our-work/', 390, false); ok('sin JavaScript se ven todos', (await vis(p)).length === (await p.$$('.ow-c')).length && !(await p.$eval('.ow-f', (x) => x.offsetParent))); await p.close(); }
await nav.close(); cerrar(); console.log(`${n - mal} de ${n} comprobaciones correctas`); process.exit(mal ? 1 : 0);
