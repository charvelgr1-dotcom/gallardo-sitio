// Pruebas funcionales en Chrome real, contra docs/ servido en localhost.
// Uso: node funcional.mjs [carpeta-docs]
// Cubre: enlaces de contacto, eventos GA4 (con gtag de prueba), y el mensaje de la forma de estimado
// (origen, ventana origen, valor estricto, una sola emisión y una sola redirección).
import puppeteer from 'puppeteer-core';
import path from 'node:path';
import { servir } from './servidor.mjs';

const dir = process.argv[2] || path.resolve('../../docs');
const chrome = process.env.CHROME_PATH || '/usr/bin/google-chrome';
const { url, cerrar } = await servir(dir);
const navegador = await puppeteer.launch({ executablePath: chrome, headless: true, args: ['--no-sandbox', '--disable-gpu'] });
const resultados = [];
const comprobar = (nombre, ok, detalle = '') => { resultados.push({ nombre, ok }); console.log(`${ok ? 'OK  ' : 'FALLA'} ${nombre}${detalle ? ' · ' + detalle : ''}`); };
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));

// Página nueva con gtag de prueba: registra los eventos; "conCallback" simula que GA responde de inmediato.
async function nuevaPagina(ruta, { conCallback = false } = {}) {
  const p = await navegador.newPage();
  await p.setViewport({ width: 1280, height: 900 });
  const eventos = [];
  await p.exposeFunction('registrarEvento', (nombre) => eventos.push(nombre));
  await p.evaluateOnNewDocument((cb) => {
    window.gtag = function (...args) {
      if (args[0] === 'event') {
        window.registrarEvento(args[1]);
        if (cb && args[2] && args[2].event_callback) args[2].event_callback();
      }
    };
  }, conCallback);
  await p.setRequestInterception(true);
  p.on('request', (r) => (r.url().startsWith(url) ? r.continue() : r.abort()));
  const navegaciones = [];
  p.on('framenavigated', (f) => { if (f === p.mainFrame() && f.url().includes('/thank-you')) navegaciones.push(f.url()); });
  await p.goto(url + ruta, { waitUntil: 'load', timeout: 60000 });
  return { p, eventos, navegaciones };
}

// --- 1. Contacto y menú ---
{
  const { p } = await nuevaPagina('/');
  const tel = await p.$eval('a.tel', (a) => a.getAttribute('href'));
  comprobar('teléfono de cabecera apunta a tel:+14847536742', tel === 'tel:+14847536742', tel);
  const faq = await p.$$eval('details.faq p', (ps) => ps.map((x) => x.textContent).join(' '));
  comprobar('FAQ de contacto muestra el teléfono desde la configuración', faq.includes('(484) 753-6742'));
  const ga = await p.$eval('head', (h) => h.innerHTML.includes('googletagmanager'));
  comprobar('sin ID de GA4 configurado no se carga gtag externo', ga === false);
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

await navegador.close();
await cerrar();
const fallos = resultados.filter((r) => !r.ok).length;
console.log(`\n${resultados.length - fallos}/${resultados.length} pruebas correctas.`);
process.exit(fallos ? 1 : 0);
