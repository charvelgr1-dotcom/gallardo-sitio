// Pruebas funcionales en Chrome real, contra docs/ servido en localhost.
// Uso: node funcional.mjs [carpeta-docs]
// Cubre: enlaces de contacto, eventos GA4 (con gtag de prueba), y el mensaje de la forma de estimado
// (origen, ventana origen, valor estricto, una sola emisión y una sola redirección).
import puppeteer from 'puppeteer-core';
import path from 'node:path';
import fs from 'node:fs';
import { servir, rutasDelSitemap } from './servidor.mjs';

const dir = process.argv[2] || path.resolve('../../docs');
const chrome = process.env.CHROME_PATH || '/usr/bin/google-chrome';
const { url, cerrar } = await servir(dir);
const navegador = await puppeteer.launch({ executablePath: chrome, headless: true, args: ['--no-sandbox', '--disable-gpu'] });
console.log(`Chrome: ${await navegador.version()}`);
const resultados = [];
const comprobar = (nombre, ok, detalle = '') => { resultados.push({ nombre, ok }); console.log(`${ok ? 'OK  ' : 'FALLA'} ${nombre}${detalle ? ' · ' + detalle : ''}`); };
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));

// Página nueva con gtag de prueba: registra los eventos; "conCallback" simula que GA responde de inmediato.
async function nuevaPagina(ruta, { conCallback = false } = {}) {
  const p = await navegador.newPage();
  await p.setViewport({ width: 1280, height: 900 });
  const eventos = [];
  const detalles = [];
  await p.exposeFunction('registrarEvento', (nombre, params) => { eventos.push(nombre); detalles.push({ nombre, params: params ? JSON.parse(params) : {} }); });
  await p.evaluateOnNewDocument((cb) => {
    window.gtag = function (...args) {
      if (args[0] === 'event' || args[0] === 'config') {
        const nombre = args[0] === 'config' ? 'config:' + args[1] : args[1];
        const params = args[2] ? JSON.stringify(args[2], (k, v) => (typeof v === 'function' ? undefined : v)) : '';
        window.registrarEvento(nombre, params);
        if (cb && args[2] && args[2].event_callback) args[2].event_callback();
      }
    };
  }, conCallback);
  await p.setRequestInterception(true);
  p.on('request', (r) => (r.url().startsWith(url) ? r.continue() : r.abort()));
  const navegaciones = [];
  p.on('framenavigated', (f) => { if (f === p.mainFrame() && f.url().includes('/thank-you')) navegaciones.push(f.url()); });
  await p.goto(url + ruta, { waitUntil: 'load', timeout: 60000 });
  return { p, eventos: { filter: (f) => eventos.filter((e) => !e.startsWith('config:')).filter(f), get length() { return eventos.filter((e) => !e.startsWith('config:')).length; }, todos: eventos }, detalles, navegaciones };
}

// --- 1. Contacto y menú ---
{
  const { p } = await nuevaPagina('/');
  const tel = await p.$eval('a.tel', (a) => a.getAttribute('href'));
  comprobar('teléfono de cabecera apunta a tel:+14847536742', tel === 'tel:+14847536742', tel);
  const faq = await p.$$eval('details.faq p', (ps) => ps.map((x) => x.textContent).join(' '));
  comprobar('FAQ de contacto muestra el teléfono desde la configuración', faq.includes('(484) 753-6742'));
  const ga = await p.evaluate(() => [...document.scripts].filter((x) => (x.src || '').includes('googletagmanager.com/gtag/js')).map((x) => ({ src: x.src, async: x.async })));
  comprobar('GA4: una sola etiqueta, asíncrona, con el ID autorizado', ga.length === 1 && ga[0].async && ga[0].src.endsWith('id=G-6HK2N7MCYS'), JSON.stringify(ga));
  await p.close();
}

// --- 2. Eventos GA4 de contacto ---
{
  const { p, eventos } = await nuevaPagina('/');
  await p.click('a.tel');
  await esperar(200);
  comprobar('clic en teléfono envía click_to_call una vez', eventos.filter((e) => e === 'click_to_call').length === 1, JSON.stringify(eventos));
  await p.close();
}

// --- 3. Mensajes de la forma de estimado ---
{
  const { p, eventos, navegaciones } = await nuevaPagina('/get-an-estimate/');
  const enviar = (origen, desdeIframe, datos) => p.evaluate((origen, desdeIframe, datos) => {
    const forma = document.getElementById('forma');
    const fuente = desdeIframe && forma ? forma.contentWindow : window;
    window.dispatchEvent(new MessageEvent('message', { origin: origen, source: fuente, data: datos }));
  }, origen, desdeIframe, datos);
  const OK = 'https://gallardo-crewday.netlify.app';

  await enviar('https://otro-sitio.example', true, { crewday: 'solicitud', enviada: true });
  await esperar(1500);
  comprobar('origen incorrecto: no emite generate_lead ni redirige', eventos.length === 0 && navegaciones.length === 0);

  await enviar(OK, false, { crewday: 'solicitud', enviada: true });
  await esperar(1500);
  comprobar('ventana que no es el iframe: no emite generate_lead', eventos.length === 0 && navegaciones.length === 0);

  await enviar(OK, true, { crewday: 'solicitud', enviada: 'true' });
  await esperar(1500);
  comprobar('enviada no es booleano true: no emite', eventos.length === 0 && navegaciones.length === 0);

  await enviar(OK, true, { crewday: 'solicitud', alto: 700 });
  await esperar(200);
  const alto = await p.$eval('#forma', (f) => f.style.height);
  comprobar('altura válida se aplica al iframe', alto === '720px', alto);

  await enviar(OK, true, { crewday: 'otra-cosa', enviada: true });
  await esperar(1500);
  comprobar('mensaje de otro tipo: no emite', eventos.length === 0);

  // Envío válido dos veces seguidas: una sola emisión y una sola redirección.
  await enviar(OK, true, { crewday: 'solicitud', enviada: true });
  await enviar(OK, true, { crewday: 'solicitud', enviada: true });
  await esperar(1800);
  comprobar('envío válido repetido: generate_lead una sola vez', eventos.filter((e) => e === 'generate_lead').length === 1, JSON.stringify(eventos));
  comprobar('envío válido repetido: una sola redirección a gracias', navegaciones.length === 1, String(navegaciones.length));
  await p.close();
}

// --- 4. Callback de gtag antes del respaldo de 1 s: aun así una sola redirección ---
{
  const { p, eventos, navegaciones } = await nuevaPagina('/get-an-estimate/', { conCallback: true });
  await p.evaluate(() => window.dispatchEvent(new MessageEvent('message', {
    origin: 'https://gallardo-crewday.netlify.app', source: document.getElementById('forma').contentWindow,
    data: { crewday: 'solicitud', enviada: true } })));
  await esperar(1800);
  comprobar('con callback de gtag: generate_lead una vez', eventos.filter((e) => e === 'generate_lead').length === 1);
  comprobar('con callback de gtag: una sola redirección', navegaciones.length === 1, String(navegaciones.length));
  await p.close();
}

// Espera a que el navegador baje al ancla de la URL (puede tardar un instante después de 'load'). Si nunca baja, la prueba falla igual.
async function enAncla(p, id) {
  for (let i = 0; i < 50; i++) {
    const top = await p.evaluate((x) => document.getElementById(x).getBoundingClientRect().top, id);
    if (top > 0 && top < 140) return;
    await esperar(100);
  }
}

// --- 4b. Estimado por división (Fase 3.5.0) y general (Fase 3.9): el lead cuenta al llegar lo exprés; a gracias se va solo al terminar ---
for (const [ruta, conCallback] of [['/get-an-estimate/fencing/', true], ['/get-an-estimate/landscaping/', false], ['/get-an-estimate/', true]]) {
  const { p, eventos, navegaciones } = await nuevaPagina(ruta, { conCallback });
  const manda = (data) => p.evaluate((data) => window.dispatchEvent(new MessageEvent('message', {
    origin: 'https://gallardo-crewday.netlify.app', source: document.getElementById('forma').contentWindow, data: { crewday: 'solicitud', ...data } })), data);
  await manda({ expres: true }); await esperar(1500);
  comprobar(`${ruta}: lo exprés cuenta el lead y no interrumpe los detalles`, eventos.filter((e) => e === 'generate_lead').length === 1 && navegaciones.length === 0, JSON.stringify([eventos, navegaciones.length]));
  await p.evaluate(() => window.scrollTo(0, 900)); await manda({ paso: true }); await esperar(600);
  const top = await p.$eval('#forma', (f) => Math.round(f.getBoundingClientRect().top));
  comprobar(`${ruta}: al cambiar de paso se ve el inicio de la forma`, top >= 60 && top <= 130, String(top));
  await manda({ enviada: true }); await esperar(1500);
  comprobar(`${ruta}: al terminar va una vez a gracias, sin contar otro lead`, eventos.filter((e) => e === 'generate_lead').length === 1 && navegaciones.length === 1, JSON.stringify([eventos, navegaciones.length]));
  await p.close();
}

// --- 4c. Forma general (Fase 3.9): le dice a CrewDay de qué página y ciudad llegó; las de división no mandan nada ---
for (const [desde, destino, espera] of [['/service-areas/oxford-pa/', '/get-an-estimate/', { crewday: 'origen', pagina: '/service-areas/oxford-pa/', ciudad: 'Oxford, PA' }],
  ['/about-us/', '/get-an-estimate/', { crewday: 'origen', pagina: '/about-us/', ciudad: '' }], ['', '/get-an-estimate/', null], ['/service-areas/oxford-pa/', '/get-an-estimate/fencing/', null]]) {
  const p = await navegador.newPage(); await p.setRequestInterception(true);
  p.on('request', (r) => r.url().startsWith(url) ? r.continue() : r.url().startsWith('https://gallardo-crewday.netlify.app/solicitud/')
    ? r.respond({ contentType: 'text/html', body: '<script>window.M=[];addEventListener("message",function(e){M.push(e.data)});parent.postMessage({crewday:"solicitud",alto:500},"*")</script>' }) : r.abort());
  if (desde) { await p.goto(url + desde, { waitUntil: 'load' }); await Promise.all([p.waitForNavigation({ waitUntil: 'load' }), p.evaluate((d) => { const a = document.createElement('a'); a.href = d; document.body.append(a); a.click(); }, destino)]); }
  else await p.goto(url + destino, { waitUntil: 'load' });
  await esperar(500);
  const M = await p.frames().find((f) => f.url().includes('/solicitud/')).evaluate(() => window.M);
  comprobar(`${desde || 'entrada directa'} → ${destino}: ${espera ? 'manda el origen' : 'no manda origen'}`, espera ? M.length > 0 && M.every((m) => JSON.stringify(m) === JSON.stringify(espera)) : M.length === 0, JSON.stringify(M));
  await p.close();
}

// --- 4d. "Get a Similar Estimate": enseña el trabajo, se lo dice a CrewDay y se puede quitar (29 dic 2026) ---
for (const w of [390, 1280]) {
  const p = await navegador.newPage(); await p.setViewport({ width: w, height: 844 }); await p.setRequestInterception(true);
  p.on('request', (r) => r.url().startsWith(url) ? r.continue() : r.url().startsWith('https://gallardo-crewday.netlify.app/solicitud/')
    ? r.respond({ contentType: 'text/html', body: '<script>window.M=[];addEventListener("message",function(e){M.push(e.data)});parent.postMessage({crewday:"solicitud",alto:500},"*")</script>' }) : r.abort());
  const M = () => p.frames().find((f) => f.url().includes('/solicitud/')).evaluate(() => window.M);
  await p.goto(url + '/our-work/', { waitUntil: 'load' });
  await Promise.all([p.waitForNavigation({ waitUntil: 'load' }), p.evaluate(() => document.querySelector('#fencing-01 .ow-e .btn').click())]); await esperar(500);
  const v = await p.evaluate(() => { const d = document.querySelector('.est-p'); return d && { t: d.innerText, img: d.querySelector('img').naturalWidth > 0, r: location.pathname, ancho: document.documentElement.scrollWidth <= innerWidth }; });
  comprobar(`${w}: el estimado enseña el trabajo que le gustó`, !!v && /Double driveway gate/.test(v.t) && v.img && v.ancho && v.r === '/get-an-estimate/fencing/', JSON.stringify(v));
  const m = await M(), esperado = { crewday: 'origen', pagina: '/our-work/', ciudad: '', proyecto: { nombre: 'Double driveway gate', ruta: '/our-work/#fencing-01' } };
  comprobar(`${w}: se lo dice a CrewDay`, m.length > 0 && m.every((x) => JSON.stringify(x) === JSON.stringify(esperado)), JSON.stringify(m));
  await p.click('.est-p button'); await esperar(200); const u = (await M()).at(-1);
  comprobar(`${w}: al quitarlo ya no se manda`, !u.proyecto && await p.evaluate(() => !document.querySelector('.est-p') && !location.hash), JSON.stringify(u));
  await p.goto('about:blank'); await p.goto(url + '/get-an-estimate/fencing/#project=no-existe', { waitUntil: 'load' }); await esperar(300);
  comprobar(`${w}: un trabajo que no existe no hace nada`, (await M()).length === 0 && await p.evaluate(() => !document.querySelector('.est-p')));
  await p.close();
}

// --- 5. Navegación móvil: el menú abre y cierra con el botón ---
{
  const p = await navegador.newPage();
  await p.setViewport({ width: 390, height: 844, isMobile: true });
  await p.setRequestInterception(true);
  p.on('request', (r) => (r.url().startsWith(url) ? r.continue() : r.abort()));
  await p.goto(url + '/', { waitUntil: 'load', timeout: 60000 });
  const antes = await p.$eval('#menu', (m) => m.classList.contains('abierto'));
  await p.click('.burger');
  await esperar(200);
  const abre = await p.evaluate(() => ({
    abierto: document.getElementById('menu').classList.contains('abierto'),
    expandido: document.querySelector('.burger').getAttribute('aria-expanded'),
    enlacesVisibles: [...document.querySelectorAll('#menu a')].filter((a) => a.getBoundingClientRect().width > 0).length,
  }));
  comprobar('menú móvil: cerrado al cargar', antes === false);
  comprobar('menú móvil: el botón lo abre y anuncia aria-expanded=true',
    abre.abierto && abre.expandido === 'true', JSON.stringify(abre));
  comprobar('menú móvil: los enlaces son visibles al abrir', abre.enlacesVisibles >= 5, String(abre.enlacesVisibles));
  await p.click('.burger');
  await esperar(200);
  const cierra = await p.$eval('.burger', (b) => b.getAttribute('aria-expanded'));
  comprobar('menú móvil: el botón lo cierra', cierra === 'false', cierra);
  await p.close();
}

// --- 6. Desbordamiento horizontal en 390 px, en todas las URL del sitemap y gracias ---
// Una sola pestaña para todas las rutas: con Chrome 159 y puppeteer-core 23 (CI, dic. 2026), abrir una pestaña nueva
// justo después de cerrar una que tenía el iframe externo de CrewDay fallaba con "Session with given id not found".
// La última ruta (gracias) no tiene iframe, así que la pestaña se cierra sin marcos externos.
{
  const rutas = [...rutasDelSitemap(dir), '/thank-you/'];
  const malas = [];
  const p = await navegador.newPage();
  await p.setViewport({ width: 390, height: 844, isMobile: true });
  await p.setRequestInterception(true);
  p.on('request', (r) => (r.url().startsWith(url) ? r.continue() : r.abort()));
  for (const ruta of rutas) {
    await p.goto(url + ruta, { waitUntil: 'load', timeout: 60000 }).catch(() => {});
    const exceso = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    if (exceso > 0) malas.push(`${ruta} (+${exceso}px)`);
  }
  await p.close();
  comprobar(`sin desbordamiento horizontal en 390 px (${rutas.length} URL)`, malas.length === 0, malas.join(', '));
}

// --- 7. About Us (Fase 2.1): contenido visible sin JavaScript, revelado al desplazar, sin imágenes rotas ---
{
  // a) Con JavaScript desactivado todo el contenido debe verse (la animación nunca esconde texto).
  const sinJs = await navegador.newPage();
  await sinJs.setJavaScriptEnabled(false);
  await sinJs.setViewport({ width: 390, height: 844, isMobile: true });
  await sinJs.setRequestInterception(true);
  sinJs.on('request', (r) => (r.url().startsWith(url) ? r.continue() : r.abort()));
  await sinJs.goto(url + '/about-us/', { waitUntil: 'load', timeout: 60000 });
  const opacidadSinJs = await sinJs.$$eval('.tl-item', (els) => els.map((el) => getComputedStyle(el).opacity));
  comprobar('About Us sin JavaScript: las 5 estaciones son visibles',
    opacidadSinJs.length === 5 && opacidadSinJs.every((o) => o === '1'), opacidadSinJs.join(','));
  await sinJs.close();

  // b) Con JavaScript: la última estación empieza oculta y se revela al llegar a ella.
  const conJs = await navegador.newPage();
  await conJs.setViewport({ width: 390, height: 844, isMobile: true });
  await conJs.setRequestInterception(true);
  conJs.on('request', (r) => (r.url().startsWith(url) ? r.continue() : r.abort()));
  await conJs.goto(url + '/about-us/', { waitUntil: 'load', timeout: 60000 });
  const antesDeScroll = await conJs.$eval('.tl-item:last-child', (el) => el.classList.contains('in'));
  await conJs.$eval('.tl-item:last-child', (el) => el.scrollIntoView({ block: 'center' }));
  await esperar(900);
  const despuesDeScroll = await conJs.$eval('.tl-item:last-child', (el) => el.classList.contains('in'));
  comprobar('About Us con JavaScript: la estación final se revela al desplazarse',
    antesDeScroll === false && despuesDeScroll === true, `antes=${antesDeScroll} después=${despuesDeScroll}`);

  // c) Imágenes: ninguna rota ni provisional. Las únicas son logo y mascota.
  // Cada imagen se lleva a la pantalla y se espera su carga (las de carga diferida solo se piden al acercarse;
  // sin desplazamiento suave, un salto directo al final ya no pasa por ellas).
  const imgs = await conJs.$$eval('main img, header img, footer img', async (els) => {
    const res = [];
    for (const i of els) {
      i.scrollIntoView({ block: 'center' });
      if (!i.complete) await new Promise((ok) => { i.addEventListener('load', ok, { once: true }); i.addEventListener('error', ok, { once: true }); setTimeout(ok, 3000); });
      res.push({ src: i.getAttribute('src'), ok: i.complete && i.naturalWidth > 0 });
    }
    return res;
  });
  const rotas = imgs.filter((i) => !i.ok).map((i) => i.src);
  comprobar('About Us: ninguna imagen rota', rotas.length === 0, rotas.join(', '));
  comprobar('About Us: solo logo, mascota y las dos fotos de la historia',
    imgs.every((i) => /\/img\/(logo|mascota-home|historia-primeros-trabajos|historia-crecimiento)/.test(i.src || '')), imgs.map((i) => i.src).join(', '));

  // d) Menú: el enlace About Us existe y lleva a la página.
  const enlace = await conJs.$eval('#menu a[href="/about-us/"]', (a) => a.textContent.trim()).catch(() => null);
  comprobar('menú incluye About Us', enlace === 'About Us', String(enlace));
  await conJs.close();

  // e) Portada: enlace interno a About Us.
  const portada = await navegador.newPage();
  await portada.setViewport({ width: 1440, height: 900 });
  await portada.setRequestInterception(true);
  portada.on('request', (r) => (r.url().startsWith(url) ? r.continue() : r.abort()));
  await portada.goto(url + '/', { waitUntil: 'load', timeout: 60000 });
  const enlaces = await portada.$$eval('a[href="/about-us/"]', (els) => els.length);
  comprobar('portada enlaza a About Us', enlaces >= 2, String(enlaces));
  await portada.close();
}

// Fase 2.2: contadores de estadísticas (valores finales, animación una vez, movimiento reducido).
{
  const sinJsE = await navegador.newPage();
  await sinJsE.setJavaScriptEnabled(false);
  await sinJsE.goto(url + '/about-us/', { waitUntil: 'load', timeout: 60000 });
  const textoSinJs = await sinJsE.evaluate(() => [...document.querySelectorAll('.stats .cnt')].map((n) => n.textContent.trim()));
  comprobar('Estadísticas sin JavaScript: muestran los valores finales', textoSinJs.join('|') === '1,000+|10+|4.9 ★', textoSinJs.join(' | '));
  await sinJsE.close();

  const conJsE = await navegador.newPage();
  await conJsE.setViewport({ width: 1280, height: 900 });
  await conJsE.goto(url + '/about-us/', { waitUntil: 'load', timeout: 60000 });
  await conJsE.evaluate(() => document.querySelector('.stats').scrollIntoView());
  await esperar(400);
  const enMedio = await conJsE.evaluate(() => document.querySelector('.cnt').textContent);
  await esperar(2200);
  const alFinal = await conJsE.evaluate(() => [...document.querySelectorAll('.cnt')].map((n) => n.textContent.trim()));
  comprobar('Contadores: suben desde 0 y terminan en el valor final', alFinal.join('|') === '1,000+|10+|4.9 ★' && enMedio !== '10+', `medio=${enMedio} final=${alFinal.join('|')}`);
  const lectores = await conJsE.evaluate(() => [...document.querySelectorAll('.sr-only')].map((n) => n.textContent.trim()).filter((t) => /1,000\+|10\+|4\.9/.test(t)));
  comprobar('Contadores: lectores de pantalla reciben el valor final una vez', lectores.join('|') === '1,000+|10+|4.9 ★', lectores.join(' | '));
  await conJsE.close();

  const reducido = await navegador.newPage();
  await reducido.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]);
  await reducido.goto(url + '/', { waitUntil: 'load', timeout: 60000 });
  await reducido.evaluate(() => document.querySelector('.stats').scrollIntoView());
  await esperar(150);
  const sinMovimiento = await reducido.evaluate(() => [...document.querySelectorAll('.stats .cnt')].map((n) => n.textContent.trim()));
  comprobar('Movimiento reducido: la portada muestra el valor final sin animar', sinMovimiento.join('|') === '1,000+|10+|4.9 ★', sinMovimiento.join(' | '));
  await reducido.close();
}

// Fase 2.3: reputación y reconocimientos (teclado, móvil, sin JavaScript).
{
  const m = await navegador.newPage();
  await m.setViewport({ width: 390, height: 844 });
  await m.goto(url + '/about-us/', { waitUntil: 'load', timeout: 60000 });
  const anchos = await m.evaluate(() => [...document.querySelectorAll('.card.rep, .card.aw, .card.rev')].map((c) => Math.round(c.getBoundingClientRect().right)));
  comprobar('Reputación en móvil: tarjetas dentro de 390 px', anchos.length >= 6 && anchos.every((r) => r <= 390), anchos.join(','));
  let llego = false;
  for (let i = 0; i < 80 && !llego; i++) {
    await m.keyboard.press('Tab');
    llego = await m.evaluate(() => (document.activeElement && document.activeElement.textContent || '').includes('Read Our Thumbtack Reviews'));
  }
  comprobar('Reputación: el botón de Thumbtack se alcanza con el teclado', llego);
  await m.close();

  const s = await navegador.newPage();
  await s.setJavaScriptEnabled(false);
  await s.goto(url + '/about-us/', { waitUntil: 'load', timeout: 60000 });
  const aw = await s.evaluate(() => [...document.querySelectorAll('.card.aw h3')].map((h) => h.textContent));
  comprobar('Reconocimientos sin JavaScript: visibles', aw.join('|') === 'Top Pro|Neighborhood Fave|Top Pro', aw.join('|'));
  await s.close();
}

// Ajuste de iconos: una sola mascota en la portada; iconos cargados, cuadrados y dentro de la tarjeta.
for (const ancho of [1280, 390]) {
  const h = await navegador.newPage();
  await h.setViewport({ width: ancho, height: 900 });
  await h.goto(url + '/', { waitUntil: 'load', timeout: 60000 });
  await h.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 400) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); } });
  await esperar(500);
  const r = await h.evaluate(() => {
    const masc = [...document.images].filter((i) => /mascota-/.test(i.currentSrc || i.src));
    const ics = [...document.querySelectorAll('img.serv-ic')].map((i) => {
      const b = i.getBoundingClientRect(), c = i.closest('.card').getBoundingClientRect();
      return { ok: i.complete && i.naturalWidth > 0, cuadrado: Math.abs(b.width - b.height) < 1, dentro: b.left >= c.left && b.right <= c.right };
    });
    return { masc: masc.map((i) => (i.currentSrc || i.src).split('/').pop()), ics };
  });
  comprobar(`Portada ${ancho} px: una sola mascota visible`, r.masc.length === 1 && /mascota-home/.test(r.masc[0]), r.masc.join(','));
  comprobar(`Portada ${ancho} px: 6 iconos cargados, sin deformar y dentro de su tarjeta`, r.ics.length === 6 && r.ics.every((x) => x.ok && x.cuadrado && x.dentro));
  await h.close();
}

// Fase 3.2: eventos de GA4 (con gtag de prueba) y Global Privacy Control.
{
  const r1 = await nuevaPagina('/');
  comprobar('page_view: gtag config se llama una vez con el ID autorizado', r1.eventos.todos.filter((e) => e === 'config:G-6HK2N7MCYS').length === 1, JSON.stringify(r1.eventos.todos));
  await r1.p.click('a.card.serv[href="/lawn-mowing/"]');
  await esperar(300);
  const sc = r1.detalles.find((d) => d.nombre === 'service_click');
  comprobar('service_click desde tarjeta de la portada', sc && sc.params.service_name === 'lawn-mowing' && sc.params.link_location === 'content', JSON.stringify(sc));
  await r1.p.close();

  const r2 = await nuevaPagina('/');
  await r2.p.click('header a.btn[href="/get-an-estimate/"]');
  await esperar(300);
  const ec = r2.detalles.find((d) => d.nombre === 'estimate_click');
  comprobar('estimate_click con ubicación del enlace', ec && ec.params.link_location === 'header', JSON.stringify(ec));
  await r2.p.close();

  const r3 = await nuevaPagina('/lawn-mowing/');
  const sv = r3.detalles.find((d) => d.nombre === 'service_view');
  comprobar('service_view en página de servicio', sv && sv.params.service_name === 'lawn-mowing', JSON.stringify(sv));
  await r3.p.close();

  const r4 = await nuevaPagina('/about-us/');
  comprobar('about_us_view en About Us', r4.eventos.filter((e) => e === 'about_us_view').length === 1);
  await r4.p.evaluate(() => { const a = [...document.querySelectorAll('a')].find((x) => x.textContent.includes('Read Our Thumbtack Reviews')); a.addEventListener('click', (e) => e.preventDefault()); a.click(); });
  await esperar(300);
  const rp = r4.detalles.find((d) => d.nombre === 'review_platform_click');
  comprobar('review_platform_click en el botón de Thumbtack', rp && rp.params.platform === 'thumbtack', JSON.stringify(rp));
  await r4.p.close();

  const r5 = await nuevaPagina('/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting/');
  const pv = r5.detalles.find((d) => d.nombre === 'project_view');
  comprobar('project_view en el proyecto', pv && pv.params.project_slug === 'weekly-mowing-keeps-landenberg-lawn-neat-and-inviting', JSON.stringify(pv));
  await r5.p.close();

  const r6 = await nuevaPagina('/');
  await r6.p.click('a.tel');
  await esperar(200);
  const todos = JSON.stringify(r6.detalles) + JSON.stringify(r1.detalles) + JSON.stringify(r4.detalles);
  comprobar('eventos sin datos personales (sin nombre, correo, teléfono ni dirección)', !/@|\+1484|484\) 753|\b\d{1,6} [A-Z][a-z]+ (?:Road|Rd|Street|St|Avenue|Ave|Lane|Ln|Drive|Dr)\b|"name"|"email"|"phone"/.test(todos), todos.slice(0, 160));
  await r6.p.close();

  // Global Privacy Control: no se define gtag ni se carga GA4.
  const g = await navegador.newPage();
  await g.evaluateOnNewDocument(() => Object.defineProperty(Navigator.prototype, 'globalPrivacyControl', { get: () => true }));
  await g.setRequestInterception(true);
  g.on('request', (r) => (r.url().startsWith(url) ? r.continue() : r.abort()));
  await g.goto(url + '/', { waitUntil: 'load', timeout: 60000 });
  const estado = await g.evaluate(() => ({ gtag: typeof window.gtag, cargador: [...document.scripts].some((x) => (x.src || '').includes('googletagmanager')) }));
  comprobar('Global Privacy Control: GA4 no se carga', estado.gtag === 'undefined' && !estado.cargador, JSON.stringify(estado));
  await g.close();
}

// Fase 3.2 (revisión): URL limpia hacia GA4 y sitio funcional con Google Analytics bloqueado.
{
  const r = await nuevaPagina('/lawn-mowing/?email=cliente%40example.com&phone=4845550000&utm_source=google&utm_medium=cpc#contacto');
  const cfg = r.detalles.find((d) => d.nombre === 'config:G-6HK2N7MCYS');
  const loc = cfg && cfg.params.page_location;
  comprobar('page_location sin parámetros personales ni fragmento (conserva utm)', loc === url + '/lawn-mowing/?utm_source=google&utm_medium=cpc', loc);
  await r.p.close();

  // Sin gtag de prueba: el fragmento real crea gtag, y gtag.js queda bloqueado (como con un bloqueador de anuncios).
  const p = await navegador.newPage();
  await p.setRequestInterception(true);
  p.on('request', (q) => (q.url().startsWith(url) ? q.continue() : q.abort()));
  const navs = [];
  p.on('framenavigated', (f) => { if (f === p.mainFrame() && f.url().includes('/thank-you')) navs.push(f.url()); });
  await p.goto(url + '/get-an-estimate/', { waitUntil: 'load', timeout: 60000 });
  const iframe = await p.$('#forma');
  await p.evaluate(() => window.dispatchEvent(new MessageEvent('message', { origin: 'https://gallardo-crewday.netlify.app',
    source: document.getElementById('forma').contentWindow, data: { crewday: 'solicitud', enviada: true } })));
  await esperar(2000);
  comprobar('GA4 bloqueado: el formulario sigue visible y el envío lleva a gracias una vez', !!iframe && navs.length === 1, String(navs.length));
  await p.close();
}

// Fase 3.2 (ajustes finales): Cookie Preferences y filtrado de la URL.
{
  const r = await nuevaPagina('/');
  const p = r.p;
  // Filtrado con lista explícita: valores con correo o teléfono, parámetros desconocidos y rutas con datos se descartan.
  const casos = await p.evaluate(() => {
    const L = window.glAnalitica.limpiar, o = location.origin;
    return [
      L(o + '/lawn-mowing/?utm_source=google&utm_campaign=spring-2026&ref=x', true),
      L(o + '/lawn-mowing/?utm_source=jane%40example.com&utm_medium=cpc', true),
      L(o + '/lawn-mowing/?utm_term=call%20484-555-0000&utm_content=banner', true),
      L(o + '/lawn-mowing/?gclid=Cj0KCQiA_valid-Token_123&gbraid=bad%20value!', true),
      L(o + '/jane@example.com/', true),
      L(o + '/landscaping/?email=a%40b.com&name=Jane', true),
      L('https://www.google.com/search?q=jane+doe+4845550000', false),
    ];
  });
  const o = url;
  const esperado = [o + '/lawn-mowing/?utm_source=google&utm_campaign=spring-2026', o + '/lawn-mowing/?utm_medium=cpc',
    o + '/lawn-mowing/?utm_content=banner', o + '/lawn-mowing/?gclid=Cj0KCQiA_valid-Token_123', o + '/redacted/',
    o + '/landscaping/', 'https://www.google.com/search'];
  comprobar('URL hacia GA4: solo parámetros permitidos y sin datos personales', JSON.stringify(casos) === JSON.stringify(esperado), JSON.stringify(casos));

  // Botón discreto, accesible con teclado, abre el diálogo con la analítica activada por defecto.
  const boton = await p.$('#gl-cookies-b');
  const visible = await p.evaluate(() => !document.getElementById('gl-cookies-b').hidden);
  comprobar('Cookie Preferences: botón visible en el pie', !!boton && visible);
  await p.focus('#gl-cookies-b');
  await p.keyboard.press('Enter');
  const abierto = await p.evaluate(() => ({ open: document.getElementById('gl-cookies').open, marcado: document.getElementById('gl-cookies-a').checked }));
  comprobar('Cookie Preferences: se abre con el teclado y muestra la analítica activada', abierto.open && abierto.marcado, JSON.stringify(abierto));

  // Desactivar: guarda la preferencia, activa la señal de exclusión, borra cookies _ga y deja de enviar eventos.
  await p.evaluate(() => { document.cookie = '_ga=GA1.1.123.456; path=/'; document.cookie = '_ga_6HK2N7MCYS=GS1.1.1; path=/'; document.cookie = 'otra=1; path=/'; });
  await p.click('#gl-cookies-a');
  await p.click('#gl-cookies-g');
  const tras = await p.evaluate(() => ({ pref: localStorage.getItem('gl-analytics'), off: window['ga-disable-G-6HK2N7MCYS'], cookies: document.cookie, msg: document.querySelector('#gl-cookies .gl-ok').textContent }));
  comprobar('Desactivar: preferencia guardada, exclusión activa y cookies de Analytics borradas', tras.pref === 'denied' && tras.off === true && !/_ga/.test(tras.cookies) && /otra=1/.test(tras.cookies), JSON.stringify(tras));
  await p.keyboard.press('Escape');
  const antes = r.eventos.length;
  await p.evaluate(() => { const a = document.querySelector('a.card.serv'); a.addEventListener('click', (e) => e.preventDefault()); a.click(); });
  await esperar(200);
  comprobar('Desactivar: no se envían más eventos', r.eventos.length === antes, String(r.eventos.length - antes));

  // Visita siguiente: la preferencia se respeta (sin cargador ni config).
  await p.reload({ waitUntil: 'load' });
  const recarga = await p.evaluate(() => ({ cargador: [...document.scripts].some((x) => (x.src || '').includes('googletagmanager')), activa: window.glAnalitica.activa }));
  const configs = r.eventos.todos.filter((e) => e.startsWith('config:')).length;
  comprobar('Visita siguiente: GA4 no se carga con la preferencia desactivada', !recarga.cargador && recarga.activa === false && configs === 1, JSON.stringify(recarga) + ' configs=' + configs);

  // Reactivar: guarda la preferencia y carga GA4 en la misma visita.
  await p.click('#gl-cookies-b');
  await p.click('#gl-cookies-a');
  await p.click('#gl-cookies-g');
  await esperar(200);
  const re = await p.evaluate(() => ({ pref: localStorage.getItem('gl-analytics'), cargador: [...document.scripts].filter((x) => (x.src || '').includes('googletagmanager')).length, off: window['ga-disable-G-6HK2N7MCYS'] }));
  comprobar('Reactivar: preferencia guardada y GA4 cargado una sola vez', re.pref === 'granted' && re.cargador === 1 && re.off === false && r.eventos.todos.filter((e) => e.startsWith('config:')).length === 2, JSON.stringify(re));
  await p.close();

  // Con Global Privacy Control: la casilla queda desactivada y se explica por qué.
  const g = await navegador.newPage();
  await g.evaluateOnNewDocument(() => Object.defineProperty(Navigator.prototype, 'globalPrivacyControl', { get: () => true }));
  await g.setRequestInterception(true);
  g.on('request', (q) => (q.url().startsWith(url) ? q.continue() : q.abort()));
  await g.goto(url + '/', { waitUntil: 'load', timeout: 60000 });
  await g.click('#gl-cookies-b');
  const gp = await g.evaluate(() => ({ disabled: document.getElementById('gl-cookies-a').disabled, aviso: !document.querySelector('#gl-cookies .gl-gpc').hidden, gtag: typeof window.gtag }));
  comprobar('Global Privacy Control: Cookie Preferences no permite activar la analítica', gp.disabled && gp.aviso && gp.gtag === 'undefined', JSON.stringify(gp));
  await g.close();
}

// Fase 3.4.2: bloques de servicio y proyectos relacionados (enlaces, evento GA4, teclado y móvil).
{
  const r = await nuevaPagina('/lawn-mowing/');
  const p = r.p;
  const tarjeta = await p.$eval('a.card.proy', (a) => ({ href: a.getAttribute('href'), visible: a.getBoundingClientRect().height > 0 })).catch(() => null);
  comprobar('Lawn Mowing: tarjeta del proyecto de Landenberg visible', !!tarjeta && tarjeta.visible && tarjeta.href === '/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting/', JSON.stringify(tarjeta));
  const futuras = await p.$$eval('a[href]', (as) => as.map((a) => a.getAttribute('href')).filter((h) => /^\/(fertilization|weed-control|areas)\b/.test(h)));
  comprobar('Lawn Mowing: ningún enlace a páginas futuras', futuras.length === 0, futuras.join(', '));
  // Teclado: la tarjeta del proyecto recibe foco con Tab.
  let enfocada = false;
  for (let i = 0; i < 80 && !enfocada; i++) {
    await p.keyboard.press('Tab');
    enfocada = await p.evaluate(() => document.activeElement && document.activeElement.matches('a.card.proy'));
  }
  comprobar('Lawn Mowing: la tarjeta del proyecto es accesible con teclado', enfocada);
  // Servicio relacionado: envía service_click con ubicación "content".
  const enlace = await p.$('section a.card.serv[href="/property-cleanup/"]');
  await p.evaluate((a) => a.addEventListener('click', (e) => e.preventDefault(), { once: true }), enlace);
  await enlace.click();
  await esperar(200);
  const sc = r.detalles.filter((d) => d.nombre === 'service_click');
  comprobar('Servicio relacionado envía service_click (property-cleanup, content)', sc.length === 1 && sc[0].params.service_name === 'property-cleanup' && sc[0].params.link_location === 'content', JSON.stringify(sc));
  // El clic en la tarjeta lleva a la página del proyecto, que carga bien.
  await Promise.all([p.waitForNavigation({ waitUntil: 'load' }), p.click('a.card.proy')]);
  const h1 = await p.$eval('h1', (h) => h.textContent);
  comprobar('La tarjeta abre la página del proyecto', h1.includes('Landenberg'), h1);
  const vuelta = await p.$$eval('a.card.serv', (as) => as.map((a) => a.getAttribute('href')));
  comprobar('El proyecto enlaza de vuelta a Lawn Mowing y Property Cleanup', vuelta.includes('/lawn-mowing/') && vuelta.includes('/property-cleanup/'), vuelta.join(', '));
  await p.close();

  // Móvil: las tarjetas relacionadas quedan en una sola columna y dentro de la pantalla.
  const m = await navegador.newPage();
  await m.setViewport({ width: 390, height: 844, isMobile: true });
  await m.setRequestInterception(true);
  m.on('request', (q) => (q.url().startsWith(url) ? q.continue() : q.abort()));
  await m.goto(url + '/lawn-mowing/', { waitUntil: 'load', timeout: 60000 });
  const cols = await m.$$eval('section a.card.serv:not(.proy)', (as) => as.map((a) => { const b = a.getBoundingClientRect(); return { x: Math.round(b.left), d: Math.round(b.right) }; }));
  const unaColumna = cols.length >= 2 && new Set(cols.map((c) => c.x)).size === 1 && cols.every((c) => c.d <= 390);
  comprobar('Móvil 390 px: tarjetas relacionadas en una columna y dentro de la pantalla', unaColumna, JSON.stringify(cols));
  await m.close();
}

// Fase 3.4.3-A: Lawn Mowing (anchos de pantalla, acordeones, sin JavaScript, eventos GA4).
{
  // Sin desplazamiento horizontal y hero en orden correcto en todos los anchos pedidos.
  const malos = [];
  for (const w of [360, 390, 430, 768, 1024, 1440, 1920]) {
    const p = await navegador.newPage();
    await p.setViewport({ width: w, height: 900, isMobile: w < 768 });
    await p.setRequestInterception(true);
    p.on('request', (q) => (q.url().startsWith(url) ? q.continue() : q.abort()));
    await p.goto(url + '/lawn-mowing/', { waitUntil: 'load', timeout: 60000 });
    const r = await p.evaluate(() => {
      const h1 = document.querySelector('.hero h1').getBoundingClientRect(), btn = document.querySelector('.hero .acc').getBoundingClientRect(), m = document.querySelector('.hero .masc').getBoundingClientRect();
      return { exceso: document.documentElement.scrollWidth - document.documentElement.clientWidth, h1: h1.top, btn: btn.top, mascX: m.left, mascY: m.top, h1X: h1.left };
    });
    const orden = w <= 860 ? (r.h1 < r.btn && r.btn < r.mascY) : (r.mascX > r.h1X + 200);
    if (r.exceso > 0 || !orden) malos.push(`${w}px ${JSON.stringify(r)}`);
    await p.close();
  }
  comprobar('Lawn Mowing: sin desbordamiento y hero ordenado en 360–1920 px', malos.length === 0, malos.join(' | '));

  // Acordeones: se abren y cierran con teclado (Enter y Espacio).
  const r = await nuevaPagina('/lawn-mowing/');
  const p = r.p;
  const faq = await p.$('details.faq summary');
  await faq.focus();
  await p.keyboard.press('Enter');
  const abierto = await p.$eval('details.faq', (d) => d.open);
  await p.keyboard.press('Space');
  const cerrado = await p.$eval('details.faq', (d) => !d.open);
  comprobar('Lawn Mowing: acordeón de FAQ funciona con Enter y Espacio', abierto && cerrado);

  // Eventos GA4: service_view, estimate_click (hero), click_to_call y service_click.
  const sv = r.detalles.filter((d) => d.nombre === 'service_view');
  comprobar('Lawn Mowing: service_view una vez con service_name=lawn-mowing', sv.length === 1 && sv[0].params.service_name === 'lawn-mowing', JSON.stringify(sv));
  const evitar = (sel) => p.$eval(sel, (a) => a.addEventListener('click', (e) => e.preventDefault(), { once: true }));
  await evitar('.hero a[href="/get-an-estimate/lawn-care/"]'); await p.click('.hero a[href="/get-an-estimate/lawn-care/"]');
  await evitar('.hero a[href^="tel:"]'); await p.click('.hero a[href^="tel:"]');
  await evitar('section a.card.serv[href="/landscaping/"]'); await p.click('section a.card.serv[href="/landscaping/"]');
  await esperar(200);
  const ev = (n) => r.detalles.filter((d) => d.nombre === n);
  comprobar('Lawn Mowing: estimate_click desde el hero (content), una vez', ev('estimate_click').length === 1 && ev('estimate_click')[0].params.link_location === 'content', JSON.stringify(ev('estimate_click')));
  comprobar('Lawn Mowing: click_to_call desde el hero, una vez', ev('click_to_call').length === 1 && ev('click_to_call')[0].params.link_location === 'content');
  comprobar('Lawn Mowing: service_click a Landscaping con service_name', ev('service_click').length === 1 && ev('service_click')[0].params.service_name === 'landscaping', JSON.stringify(ev('service_click')));
  const datos = JSON.stringify(r.detalles);
  comprobar('Lawn Mowing: ningún evento lleva datos personales', !/@|\d{3}[\s.-]?\d{3}[\s.-]?\d{4}/.test(datos));
  await p.close();

  // El proyecto abre con project_view y su slug.
  const pr = await nuevaPagina('/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting/');
  const pv = pr.detalles.filter((d) => d.nombre === 'project_view');
  comprobar('Proyecto: project_view con project_slug', pv.length === 1 && pv[0].params.project_slug === 'weekly-mowing-keeps-landenberg-lawn-neat-and-inviting', JSON.stringify(pv));
  await pr.p.close();

  // Sin JavaScript: todo el contenido y las respuestas de las FAQ siguen en la página.
  const nj = await navegador.newPage();
  await nj.setJavaScriptEnabled(false);
  await nj.setRequestInterception(true);
  nj.on('request', (q) => (q.url().startsWith(url) ? q.continue() : q.abort()));
  await nj.goto(url + '/lawn-mowing/', { waitUntil: 'load', timeout: 60000 });
  const sinJs = await nj.evaluate(() => ({ h2: document.querySelectorAll('main h2').length, faqs: [...document.querySelectorAll('details.faq p')].filter((x) => x.textContent.trim()).length, temporada: document.body.textContent.includes('April 1 through November 15') }));
  comprobar('Lawn Mowing sin JavaScript: 13 secciones, 11 respuestas y temporada visibles en el HTML', sinJs.h2 === 13 && sinJs.faqs === 11 && sinJs.temporada, JSON.stringify(sinJs));
  await nj.close();
}

// Fase 3.4.3-B: Property Cleanup (accesos rápidos, anclas, botones de temporada, anchos y sin JavaScript).
{
  const malos = [];
  for (const w of [360, 390, 430, 768, 1024, 1440, 1920]) {
    const p = await navegador.newPage();
    await p.setViewport({ width: w, height: 900, isMobile: w < 768 });
    await p.setRequestInterception(true);
    p.on('request', (q) => (q.url().startsWith(url) ? q.continue() : q.abort()));
    await p.goto(url + '/property-cleanup/', { waitUntil: 'load', timeout: 60000 });
    const r = await p.evaluate(() => ({ exceso: document.documentElement.scrollWidth - document.documentElement.clientWidth,
      accesos: [...document.querySelectorAll('.accesos a')].every((a) => a.getBoundingClientRect().height >= 44) }));
    if (r.exceso > 0 || !r.accesos) malos.push(`${w}px ${JSON.stringify(r)}`);
    await p.close();
  }
  comprobar('Property Cleanup: sin desbordamiento y accesos de 44 px o más en 360–1920 px', malos.length === 0, malos.join(' | '));

  const r = await nuevaPagina('/property-cleanup/');
  const p = r.p;
  // Accesos rápidos: con teclado llevan directo a la sección (sin desplazamiento suave) y la sección queda bajo la cabecera.
  for (const [ancla, titulo] of [['#spring-cleanup', 'Spring Yard Cleanup Services'], ['#fall-cleanup', 'Fall Yard Cleanup & Leaf Removal']]) {
    await p.evaluate(() => window.scrollTo(0, 0));
    await p.focus(`.accesos a[href="${ancla}"]`);
    await p.keyboard.press('Enter');
    await esperar(150);
    const pos = await p.evaluate((a) => { const s = document.querySelector(a); const cab = document.querySelector('header.top').getBoundingClientRect().bottom;
      return { hash: location.hash, top: Math.round(s.getBoundingClientRect().top), cab: Math.round(cab), h2: s.querySelector('h2').textContent,
        suave: getComputedStyle(document.documentElement).scrollBehavior }; }, ancla);
    comprobar(`Acceso rápido ${ancla}: llega a la sección, visible bajo la cabecera, sin desplazamiento suave`,
      pos.hash === ancla && pos.h2 === titulo && pos.top >= pos.cab - 2 && pos.top < 140 && pos.suave !== 'smooth', JSON.stringify(pos));
  }
  // Botones de estimado: primavera y otoño se distinguen con link_location; el del hero sigue siendo "content".
  await p.evaluate(() => window.scrollTo(0, 0));
  for (const sel of ['.hero a[href="/get-an-estimate/landscaping/"]', '#spring-cleanup a[href="/get-an-estimate/landscaping/"]', '#fall-cleanup a[href="/get-an-estimate/landscaping/"]']) {
    await p.$eval(sel, (a) => a.addEventListener('click', (e) => e.preventDefault(), { once: true }));
    await p.$eval(sel, (a) => a.click());
  }
  await esperar(200);
  const ec = r.detalles.filter((d) => d.nombre === 'estimate_click').map((d) => d.params.link_location);
  comprobar('Property Cleanup: estimate_click con link_location content, spring_cleanup y fall_cleanup (sin duplicados)',
    JSON.stringify(ec) === JSON.stringify(['content', 'spring_cleanup', 'fall_cleanup']), JSON.stringify(ec));
  const sv = r.detalles.filter((d) => d.nombre === 'service_view');
  comprobar('Property Cleanup: service_view una vez con service_name=property-cleanup', sv.length === 1 && sv[0].params.service_name === 'property-cleanup');
  await p.close();

  // En otra página, la ubicación de los botones sigue siendo la de siempre.
  const o = await nuevaPagina('/about-us/');
  await o.p.$eval('a.btn[href="/get-an-estimate/"]', (a) => { a.addEventListener('click', (e) => e.preventDefault(), { once: true }); a.click(); });
  await esperar(150);
  const oe = o.detalles.filter((d) => d.nombre === 'estimate_click').map((d) => d.params.link_location);
  comprobar('About Us: estimate_click conserva link_location estándar', oe.length === 1 && ['content', 'header'].includes(oe[0]), JSON.stringify(oe));
  await o.p.close();

  // Sin JavaScript: secciones, anclas y respuestas presentes.
  const nj = await navegador.newPage();
  await nj.setJavaScriptEnabled(false);
  await nj.setRequestInterception(true);
  nj.on('request', (q) => (q.url().startsWith(url) ? q.continue() : q.abort()));
  await nj.goto(url + '/property-cleanup/#fall-cleanup', { waitUntil: 'load', timeout: 60000 });
  await enAncla(nj, 'fall-cleanup');
  const sj = await nj.evaluate(() => ({ h2: document.querySelectorAll('main h2').length, faqs: [...document.querySelectorAll('details.faq p')].filter((x) => x.textContent.trim()).length,
    top: Math.round(document.getElementById('fall-cleanup').getBoundingClientRect().top) }));
  comprobar('Property Cleanup sin JavaScript: 14 secciones, 12 respuestas y el ancla #fall-cleanup funciona', sj.h2 === 14 && sj.faqs === 12 && sj.top < 140 && sj.top > 0, JSON.stringify(sj));
  await nj.close();
}

// Fase 3.4.3-C: Landscaping (7 accesos rápidos, anclas, tabla comparativa en celular, botones por sección, anchos y sin JavaScript).
{
  const malos = [];
  for (const w of [360, 390, 430, 768, 1024, 1440, 1920]) {
    const p = await navegador.newPage();
    await p.setViewport({ width: w, height: 900, isMobile: w < 768 });
    await p.setRequestInterception(true);
    p.on('request', (q) => (q.url().startsWith(url) ? q.continue() : q.abort()));
    await p.goto(url + '/landscaping/', { waitUntil: 'load', timeout: 60000 });
    const r = await p.evaluate(() => {
      const anchoVista = document.documentElement.clientWidth;
      const fuera = [...document.querySelectorAll('main *')].filter((el) => { const b = el.getBoundingClientRect(); return b.width && (b.right > anchoVista + 1 || b.left < -1); })
        .map((el) => el.tagName + '.' + el.className).slice(0, 3);
      const tabla = document.querySelector('.comparativa table');
      return { exceso: document.documentElement.scrollWidth - anchoVista, fuera,
        accesos: [...document.querySelectorAll('.accesos a')].every((a) => a.getBoundingClientRect().height >= 44),
        tabla: tabla.getBoundingClientRect().width <= anchoVista };
    });
    if (r.exceso > 0 || r.fuera.length || !r.accesos || !r.tabla) malos.push(`${w}px ${JSON.stringify(r)}`);
    await p.close();
  }
  comprobar('Landscaping: sin desbordamiento horizontal, tabla dentro de la pantalla y accesos de 44 px o más en 360–1920 px', malos.length === 0, malos.join(' | '));

  // Tabla comparativa en celular: cada valor muestra su columna (Mulch / Decorative Stone).
  {
    const p = await navegador.newPage();
    await p.setViewport({ width: 390, height: 844, isMobile: true });
    await p.setRequestInterception(true);
    p.on('request', (q) => (q.url().startsWith(url) ? q.continue() : q.abort()));
    await p.goto(url + '/landscaping/', { waitUntil: 'load', timeout: 60000 });
    const m = await p.evaluate(() => {
      const td = document.querySelector('.comparativa td');
      return { etiqueta: getComputedStyle(td, '::before').content, cabecera: document.querySelector('.comparativa thead').getBoundingClientRect().height,
        accesosCols: getComputedStyle(document.querySelector('.accesos.con-titulo ul')).gridTemplateColumns.split(' ').length };
    });
    comprobar('Landscaping en celular: la tabla muestra la etiqueta de cada columna y los accesos van en 2 columnas',
      m.etiqueta === '"Mulch"' && m.cabecera <= 1 && m.accesosCols === 2, JSON.stringify(m));
    await p.close();
  }

  const r = await nuevaPagina('/landscaping/');
  const p = r.p;
  const anclas = [['#mulch', 'Professional Mulch Installation'], ['#decorative-stone', 'Decorative Stone & Gravel Installation'],
    ['#garden-beds', 'Flower Bed Installation & Landscape Maintenance'], ['#planting', 'Flower, Shrub & Tree Installation'],
    ['#shrub-trimming', 'Shrub Trimming, Hedge Maintenance & Pruning'], ['#sod-installation', 'Professional Sod Installation'],
    ['#grading-drainage', 'Yard Grading, Drainage & Topsoil Installation']];
  const malAnclas = [];
  for (const [ancla, titulo] of anclas) {
    await p.evaluate(() => window.scrollTo(0, 0));
    await p.focus(`.accesos a[href="${ancla}"]`);
    await p.keyboard.press('Enter');
    await esperar(120);
    const pos = await p.evaluate((a) => { const s = document.querySelector(a); const cab = document.querySelector('header.top').getBoundingClientRect().bottom;
      return { hash: location.hash, top: Math.round(s.getBoundingClientRect().top), cab: Math.round(cab), h2: s.querySelector('h2').textContent,
        suave: getComputedStyle(document.documentElement).scrollBehavior }; }, ancla);
    if (!(pos.hash === ancla && pos.h2 === titulo && pos.top >= pos.cab - 2 && pos.top < 140 && pos.suave !== 'smooth')) malAnclas.push(`${ancla} ${JSON.stringify(pos)}`);
  }
  comprobar('Landscaping: los 7 accesos rápidos llegan a su sección con teclado, bajo la cabecera y sin desplazamiento suave', malAnclas.length === 0, malAnclas.join(' | '));

  // Enlaces internos: todos responden 200.
  const enlaces = await p.evaluate(() => [...new Set([...document.querySelectorAll('main a[href^="/"]')].map((a) => a.getAttribute('href')))]);
  const estados = [];
  for (const e of enlaces) estados.push([e, (await p.evaluate(async (h) => (await fetch(h)).status, e))]);
  comprobar('Landscaping: enlaces internos responden 200', estados.every(([, s]) => s === 200), JSON.stringify(estados));

  // Botones de estimado: cada sección envía su link_location; el hero sigue siendo "content".
  await p.evaluate(() => window.scrollTo(0, 0));
  const sels = ['.hero a[href="/get-an-estimate/landscaping/"]', '#mulch a[href="/get-an-estimate/landscaping/"]', '#decorative-stone a[href="/get-an-estimate/landscaping/"]',
    '#planting a[href="/get-an-estimate/landscaping/"]', '#sod-installation a[href="/get-an-estimate/landscaping/"]', '#grading-drainage a[href="/get-an-estimate/landscaping/"]',
    '.cta a[href="/get-an-estimate/landscaping/"]'];
  for (const sel of sels) {
    await p.$eval(sel, (a) => a.addEventListener('click', (e) => e.preventDefault(), { once: true }));
    await p.$eval(sel, (a) => a.click());
  }
  await p.$eval('.cta a[href^="tel:"]', (a) => { a.addEventListener('click', (e) => e.preventDefault(), { once: true }); a.click(); });
  await esperar(200);
  const ec = r.detalles.filter((d) => d.nombre === 'estimate_click').map((d) => d.params.link_location);
  comprobar('Landscaping: estimate_click distingue content, mulch, decorative_stone, planting, sod, grading y landscaping_general',
    JSON.stringify(ec) === JSON.stringify(['content', 'mulch', 'decorative_stone', 'planting', 'sod', 'grading', 'landscaping_general']), JSON.stringify(ec));
  const ll = r.detalles.filter((d) => d.nombre === 'click_to_call');
  comprobar('Landscaping: click_to_call una vez', ll.length === 1, JSON.stringify(ll));
  const sv = r.detalles.filter((d) => d.nombre === 'service_view');
  comprobar('Landscaping: service_view una vez con service_name=landscaping', sv.length === 1 && sv[0].params.service_name === 'landscaping');
  await p.close();

  // Sin JavaScript: secciones, respuestas y anclas presentes.
  const nj = await navegador.newPage();
  await nj.setJavaScriptEnabled(false);
  await nj.setRequestInterception(true);
  nj.on('request', (q) => (q.url().startsWith(url) ? q.continue() : q.abort()));
  await nj.goto(url + '/landscaping/#grading-drainage', { waitUntil: 'load', timeout: 60000 });
  await enAncla(nj, 'grading-drainage');
  const sj = await nj.evaluate(() => ({ h2: document.querySelectorAll('main h2').length, faqs: [...document.querySelectorAll('details.faq p')].filter((x) => x.textContent.trim()).length,
    top: Math.round(document.getElementById('grading-drainage').getBoundingClientRect().top) }));
  comprobar('Landscaping sin JavaScript: 16 secciones, 12 respuestas y el ancla #grading-drainage funciona', sj.h2 === 16 && sj.faqs === 12 && sj.top < 140 && sj.top > 0, JSON.stringify(sj));
  await nj.close();
}

// Fase 3.4.3-D: Fence Solutions (8 accesos rápidos, anclas, tabla de 4 cercas en celular, botones por sección, anchos y sin JavaScript).
{
  const malos = [];
  for (const w of [360, 390, 430, 768, 1024, 1440, 1920]) {
    const p = await navegador.newPage();
    await p.setViewport({ width: w, height: 900, isMobile: w < 768 });
    await p.setRequestInterception(true);
    p.on('request', (q) => (q.url().startsWith(url) ? q.continue() : q.abort()));
    await p.goto(url + '/fence-solution/', { waitUntil: 'load', timeout: 60000 });
    const r = await p.evaluate(() => {
      const anchoVista = document.documentElement.clientWidth;
      const fuera = [...document.querySelectorAll('main *')].filter((el) => { const b = el.getBoundingClientRect(); return b.width && (b.right > anchoVista + 1 || b.left < -1); })
        .map((el) => el.tagName + '.' + el.className).slice(0, 3);
      const tabla = document.querySelector('.comparativa table');
      return { exceso: document.documentElement.scrollWidth - anchoVista, fuera,
        accesos: [...document.querySelectorAll('.accesos a')].every((a) => a.getBoundingClientRect().height >= 44),
        tabla: tabla.getBoundingClientRect().width <= anchoVista };
    });
    if (r.exceso > 0 || r.fuera.length || !r.accesos || !r.tabla) malos.push(`${w}px ${JSON.stringify(r)}`);
    await p.close();
  }
  comprobar('Fence Solutions: sin desbordamiento horizontal, tabla dentro de la pantalla y accesos de 44 px o más en 360–1920 px', malos.length === 0, malos.join(' | '));

  // Tabla comparativa en celular: cada valor muestra su columna (Mulch / Decorative Stone).
  {
    const p = await navegador.newPage();
    await p.setViewport({ width: 390, height: 844, isMobile: true });
    await p.setRequestInterception(true);
    p.on('request', (q) => (q.url().startsWith(url) ? q.continue() : q.abort()));
    await p.goto(url + '/fence-solution/', { waitUntil: 'load', timeout: 60000 });
    const m = await p.evaluate(() => {
      const td = document.querySelector('.comparativa td');
      return { etiqueta: getComputedStyle(td, '::before').content, cabecera: document.querySelector('.comparativa thead').getBoundingClientRect().height,
        accesosCols: getComputedStyle(document.querySelector('.accesos.con-titulo ul')).gridTemplateColumns.split(' ').length };
    });
    comprobar('Fence Solutions en celular: la tabla muestra la etiqueta de cada columna y los accesos van en 2 columnas',
      m.etiqueta === '"Wood Privacy"' && m.cabecera <= 1 && m.accesosCols === 2, JSON.stringify(m));
    await p.close();
  }

  const r = await nuevaPagina('/fence-solution/');
  const p = r.p;
  const anclas = [['#wood-privacy-fences', 'Custom-Built Wood Privacy Fences'], ['#split-rail-fences', 'Split Rail Fence Installation'],
    ['#vinyl-fences', 'White Vinyl Fence Installation'], ['#chain-link-fences', 'Galvanized Chain Link Fence Installation'],
    ['#aluminum-pool-agricultural', 'Additional Fencing Solutions'], ['#gates', 'Custom Fence Gates Built Around Your Needs'],
    ['#fence-repair', 'Professional Fence Repair Services'],
    ['#mailbox-installation', 'Mailbox Installation & Replacement in Chester County, PA and New Castle County, DE']];
  const malAnclas = [];
  for (const [ancla, titulo] of anclas) {
    await p.evaluate(() => window.scrollTo(0, 0));
    await p.focus(`.accesos a[href="${ancla}"]`);
    await p.keyboard.press('Enter');
    await esperar(120);
    const pos = await p.evaluate((a) => { const s = document.querySelector(a); const cab = document.querySelector('header.top').getBoundingClientRect().bottom;
      return { hash: location.hash, top: Math.round(s.getBoundingClientRect().top), cab: Math.round(cab), h2: s.querySelector('h2').textContent,
        suave: getComputedStyle(document.documentElement).scrollBehavior }; }, ancla);
    if (!(pos.hash === ancla && pos.h2 === titulo && pos.top >= pos.cab - 2 && pos.top < 140 && pos.suave !== 'smooth')) malAnclas.push(`${ancla} ${JSON.stringify(pos)}`);
  }
  comprobar('Fence Solutions: los 8 accesos rápidos llegan a su sección con teclado, bajo la cabecera y sin desplazamiento suave', malAnclas.length === 0, malAnclas.join(' | '));

  // Enlaces internos: todos responden 200.
  const enlaces = await p.evaluate(() => [...new Set([...document.querySelectorAll('main a[href^="/"]')].map((a) => a.getAttribute('href')))]);
  const estados = [];
  for (const e of enlaces) estados.push([e, (await p.evaluate(async (h) => (await fetch(h)).status, e))]);
  comprobar('Fence Solutions: enlaces internos responden 200', estados.every(([, s]) => s === 200), JSON.stringify(estados));

  // Botones de estimado: cada sección envía su link_location; el hero sigue siendo "content".
  await p.evaluate(() => window.scrollTo(0, 0));
  const sels = ['.hero a[href="/get-an-estimate/fencing/"]', '#wood-privacy-fences a[href="/get-an-estimate/fencing/"]', '#split-rail-fences a[href="/get-an-estimate/fencing/"]',
    'a[data-ga-ubicacion="fence_comparison"]', '#fence-repair a[href="/get-an-estimate/fencing/"]',
    '#mailbox-installation a[href="/get-an-estimate/fencing/"]', '.cta a[href="/get-an-estimate/fencing/"]'];
  for (const sel of sels) {
    await p.$eval(sel, (a) => a.addEventListener('click', (e) => e.preventDefault(), { once: true }));
    await p.$eval(sel, (a) => a.click());
  }
  await p.$eval('.cta a[href^="tel:"]', (a) => { a.addEventListener('click', (e) => e.preventDefault(), { once: true }); a.click(); });
  await esperar(200);
  const ec = r.detalles.filter((d) => d.nombre === 'estimate_click').map((d) => d.params.link_location);
  comprobar('Fence Solutions: estimate_click distingue content, wood_privacy, split_rail, fence_comparison, fence_repair, mailbox y fencing_general',
    JSON.stringify(ec) === JSON.stringify(['content', 'wood_privacy', 'split_rail', 'fence_comparison', 'fence_repair', 'mailbox', 'fencing_general']), JSON.stringify(ec));
  const ll = r.detalles.filter((d) => d.nombre === 'click_to_call');
  comprobar('Fence Solutions: click_to_call una vez', ll.length === 1, JSON.stringify(ll));
  const sv = r.detalles.filter((d) => d.nombre === 'service_view');
  comprobar('Fence Solutions: service_view una vez con service_name=fence-solution', sv.length === 1 && sv[0].params.service_name === 'fence-solution');
  await p.close();

  // Sin JavaScript: secciones, respuestas y anclas presentes.
  const nj = await navegador.newPage();
  await nj.setJavaScriptEnabled(false);
  await nj.setRequestInterception(true);
  nj.on('request', (q) => (q.url().startsWith(url) ? q.continue() : q.abort()));
  await nj.goto(url + '/fence-solution/#mailbox-installation', { waitUntil: 'load', timeout: 60000 });
  await enAncla(nj, 'mailbox-installation');
  const sj = await nj.evaluate(() => ({ h2: document.querySelectorAll('main h2').length, faqs: [...document.querySelectorAll('details.faq p')].filter((x) => x.textContent.trim()).length,
    top: Math.round(document.getElementById('mailbox-installation').getBoundingClientRect().top) }));
  comprobar('Fence Solutions sin JavaScript: 18 secciones, 15 respuestas y el ancla #mailbox-installation funciona', sj.h2 === 18 && sj.faqs === 15 && sj.top < 140 && sj.top > 0, JSON.stringify(sj));
  await nj.close();
}

await navegador.close();
await cerrar();
const fallos = resultados.filter((r) => !r.ok).length;
console.log(`\n${resultados.length - fallos}/${resultados.length} pruebas correctas.`);
process.exit(fallos ? 1 : 0);
