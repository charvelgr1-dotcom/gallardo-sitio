// Servidor estático mínimo para las pruebas: sirve una carpeta (por defecto docs/) en localhost.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';

const TIPOS = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.webp': 'image/webp',
  '.png': 'image/png', '.ico': 'image/x-icon', '.xml': 'application/xml', '.txt': 'text/plain', '.svg': 'image/svg+xml', '.jpg': 'image/jpeg', '.woff2': 'font/woff2' };

export function servir(dir) {
  const raiz = path.resolve(dir);
  const srv = http.createServer((req, res) => {
    let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    let f = path.join(raiz, p);
    if (!f.startsWith(raiz)) { res.writeHead(403).end(); return; }
    if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
    if (!fs.existsSync(f)) {
      const nf = path.join(raiz, '404.html');
      res.writeHead(404, { 'content-type': TIPOS['.html'] }).end(fs.existsSync(nf) ? fs.readFileSync(nf) : 'Not found');
      return;
    }
    res.writeHead(200, { 'content-type': TIPOS[path.extname(f)] || 'application/octet-stream' });
    fs.createReadStream(f).pipe(res);
  });
  return new Promise((ok) => srv.listen(0, '127.0.0.1', () => ok({
    url: `http://127.0.0.1:${srv.address().port}`,
    cerrar: () => new Promise((r) => srv.close(r)),
  })));
}

// Rutas públicas indexables según el sitemap, más la página de gracias (noindex, pero debe funcionar).
export function rutasDelSitemap(dir) {
  const xml = fs.readFileSync(path.join(path.resolve(dir), 'sitemap.xml'), 'utf8');
  return [...xml.matchAll(/<loc>https:\/\/www\.gallardolandscape\.com([^<]*)<\/loc>/g)].map((m) => m[1]);
}
