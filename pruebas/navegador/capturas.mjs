// Capturas de página completa (móvil 390 px y escritorio 1440 px) para regresión visual.
// Uso: node capturas.mjs <carpeta-docs> <carpeta-salida>
// Las fuentes externas y el iframe de CrewDay se bloquean para que el resultado sea igual en cualquier entorno.
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
import path from 'node:path';
import { servir, rutasDelSitemap } from './servidor.mjs';

const dir = process.argv[2] || path.resolve('../../docs');
const salida = process.argv[3] || path.resolve('.capturas/actual');
const chrome = process.env.CHROME_PATH || '/usr/bin/google-chrome';
const anchos = [390, 1440];

fs.mkdirSync(salida, { recursive: true });
const { url, cerrar } = await servir(dir);
const rutas = [...rutasDelSitemap(dir), '/thank-you/'];
const navegador = await puppeteer.launch({ executablePath: chrome, headless: true, args: ['--no-sandbox', '--disable-gpu'] });
const nombres = [];
try {
  for (const ancho of anchos) {
    for (const ruta of rutas) {
      const p = await navegador.newPage();
      await p.setViewport({ width: ancho, height: 900, deviceScaleFactor: 1 });
      await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]);
      await p.setRequestInterception(true);
      p.on('request', (r) => {
        const u = r.url();
        if (u.startsWith(url)) r.continue(); else r.abort();   // fuera de localhost: bloqueado
      });
      await p.goto(url + ruta, { waitUntil: 'load', timeout: 60000 }).catch(() => {});
      await p.evaluate(() => document.fonts && document.fonts.ready).catch(() => {});
      await new Promise((r) => setTimeout(r, 300));
      const nombre = `${ruta.replace(/^\/|\/$/g, '').replace(/\//g, '_') || 'inicio'}__${ancho}.png`;
      await p.screenshot({ path: path.join(salida, nombre), fullPage: true });
      nombres.push(nombre);
      await p.close();
    }
  }
} finally {
  await navegador.close();
  await cerrar();
}
console.log(`capturas: ${nombres.length} en ${salida}`);
