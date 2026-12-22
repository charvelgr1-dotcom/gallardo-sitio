"""Validación estructural del sitio generado (solo biblioteca estándar).

Uso: python3 pruebas/validar.py [carpeta]   (por defecto: docs/)
Termina con código 1 si encuentra algún problema; imprime cada hallazgo.
"""
import json
import os
import re
import struct
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from sitio.negocio import SITIO  # noqa: E402

from sitio.estimados import RUTAS as RUTAS_ESTIMADO  # noqa: E402

NO_INDEXAR = {"/thank-you", "/404"} | RUTAS_ESTIMADO


class Pagina(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.h1 = 0
        self.title = ""
        self._en_titulo = False
        self.meta = {}
        self.canonical = None
        self.enlaces = []      # href internos
        self.recursos = []     # src internos
        self.imagenes = []     # (src, attrs)
        self.jsonld = []
        self._en_jsonld = False
        self._buf = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self._en_titulo = True
        elif tag == "h1":
            self.h1 += 1
        elif tag == "meta":
            k = a.get("name") or a.get("property")
            if k:
                self.meta[k] = a.get("content", "")
        elif tag == "link":
            rel = a.get("rel", "")
            if rel == "canonical":
                self.canonical = a.get("href")
            elif "icon" in rel or "stylesheet" in rel or "preload" in rel:
                if a.get("href", "").startswith("/"):
                    self.recursos.append(a["href"])
        elif tag == "a" and a.get("href", "").startswith("/"):
            self.enlaces.append(a["href"])
        elif tag == "img":
            self.imagenes.append((a.get("src", ""), a))
            if a.get("src", "").startswith("/"):
                self.recursos.append(a["src"])
            for cand in (a.get("srcset") or "").split(","):  # cada variante del srcset debe existir
                url = cand.strip().split(" ")[0]
                if url.startswith("/"):
                    self.recursos.append(url)
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._en_jsonld = True
            self._buf = ""

    def handle_endtag(self, tag):
        if tag == "title":
            self._en_titulo = False
        elif tag == "script" and self._en_jsonld:
            self.jsonld.append(self._buf)
            self._en_jsonld = False

    def handle_data(self, data):
        if self._en_titulo:
            self.title += data
        if self._en_jsonld:
            self._buf += data


def ruta_de_archivo(raiz, ruta):
    """Convierte /a/b (o /a/b/) en su archivo real dentro de la carpeta generada."""
    limpia = unquote(urlsplit(ruta).path)
    if limpia.endswith("/"):
        return os.path.join(raiz, limpia.lstrip("/"), "index.html")
    candidato = os.path.join(raiz, limpia.lstrip("/"))
    if os.path.isfile(candidato):
        return candidato
    return os.path.join(raiz, limpia.lstrip("/"), "index.html")


def dimensiones_png(ruta):
    if not os.path.isfile(ruta):
        return None
    with open(ruta, "rb") as f:
        cab = f.read(24)
    if cab[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", cab[16:24])


def validar(raiz):
    errores = []
    def err(msg):
        errores.append(msg)

    paginas = {}
    for dirpath, _, files in os.walk(raiz):
        for nombre in files:
            if not nombre.endswith(".html"):
                continue
            ruta_abs = os.path.join(dirpath, nombre)
            rel = os.path.relpath(ruta_abs, raiz)
            if rel == "404.html":
                clave = "/404"
            else:
                carpeta = os.path.dirname(rel)
                clave = "/" + carpeta.replace(os.sep, "/") if carpeta else "/"
            p = Pagina()
            with open(ruta_abs, encoding="utf-8") as f:
                p.feed(f.read())
            paginas[clave] = (ruta_abs, p)

    # Títulos y H1 por página
    titulos = {}
    for clave, (ruta_abs, p) in paginas.items():
        if not p.title.strip():
            err(f"{clave}: falta <title>")
        titulos.setdefault(p.title.strip(), []).append(clave)
        if p.h1 != 1:
            err(f"{clave}: H1 encontrados = {p.h1} (se espera 1)")
        if not p.meta.get("description"):
            err(f"{clave}: falta meta description")
        if not p.meta.get("og:image", "").startswith("https://"):
            err(f"{clave}: og:image debe ser URL absoluta")
        if p.meta.get("og:image:width") != "1200" or p.meta.get("og:image:height") != "630":
            err(f"{clave}: og:image debe declarar 1200x630")
        if p.meta.get("twitter:card") != "summary_large_image":
            err(f"{clave}: twitter:card ausente o distinto de summary_large_image")

        # Canonical: indexables con URL absoluta propia; las de gracias y 404 no se indexan
        if clave in NO_INDEXAR:
            if p.canonical is not None:
                err(f"{clave}: no indexable no debe llevar canonical")
        else:
            esperado = SITIO + clave if clave == "/" else SITIO + clave + "/"
            if p.canonical != esperado:
                err(f"{clave}: canonical {p.canonical!r} (se espera {esperado!r})")

        for href in p.enlaces:
            if href.startswith("//"):
                continue
            destino = ruta_de_archivo(raiz, href)
            if not os.path.isfile(destino):
                err(f"{clave}: enlace roto {href}")
        for rec in p.recursos:
            if not os.path.isfile(ruta_de_archivo(raiz, rec)):
                err(f"{clave}: recurso inexistente {rec}")
        for src, a in p.imagenes:
            if "alt" not in a:
                err(f"{clave}: imagen sin alt ({src})")
            if src and not src.startswith("data:") and not src.startswith("http"):
                if not os.path.isfile(ruta_de_archivo(raiz, src)):
                    err(f"{clave}: imagen inexistente {src}")

        for bloque in p.jsonld:
            try:
                json.loads(bloque)
            except ValueError as ex:
                err(f"{clave}: JSON-LD inválido ({ex})")

    for titulo, claves in titulos.items():
        if len(claves) > 1:
            err(f"título duplicado {titulo!r} en {claves}")

    # Sitemap: solo indexables, todas existen y coinciden con canonical
    try:
        arbol = ET.parse(os.path.join(raiz, "sitemap.xml"))
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [u.text.strip() for u in arbol.getroot().findall("s:url/s:loc", ns)]
    except (OSError, ET.ParseError) as ex:
        urls = []
        err(f"sitemap.xml no se puede leer ({ex})")
    for url in urls:
        ruta = url[len(SITIO):] or "/"
        clave = ruta if ruta == "/" else ruta.rstrip("/")
        if clave in NO_INDEXAR:
            err(f"sitemap incluye página no indexable {url}")
        if clave not in paginas:
            err(f"sitemap apunta a una página que no existe {url}")
    esperadas = {c for c in paginas if c not in NO_INDEXAR and c != "/404"}
    for clave in esperadas:
        url = SITIO + clave if clave == "/" else SITIO + clave.rstrip("/") + "/"
        if url not in urls:
            err(f"página indexable fuera del sitemap: {url}")

    # robots.txt y favicon
    robots = os.path.join(raiz, "robots.txt")
    if not os.path.isfile(robots) or f"Sitemap: {SITIO}/sitemap.xml" not in open(robots, encoding="utf-8").read():
        err("robots.txt no declara el sitemap")
    if not os.path.isfile(os.path.join(raiz, "favicon.ico")):
        err("falta favicon.ico en la raíz")
    compartir = os.path.join(raiz, "img", "compartir.png")
    if dimensiones_png(compartir) != (1200, 630):
        err("img/compartir.png no existe o no mide 1200x630")

    # Ningún ID de medición escrito en el código fuente generado
    # GA4 (Fase 3.2): solo el ID autorizado en contenido/analitica.json y un único cargador por página.
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "contenido", "analitica.json"),
              encoding="utf-8") as f:
        id_autorizado = json.load(f)["ga4"]["measurement_id"]
    for clave, (ruta_abs, _) in paginas.items():
        with open(ruta_abs, encoding="utf-8") as f:
            html = f.read()
        ids = set(re.findall(r"G-[A-Z0-9]{6,12}", html))
        if ids - {id_autorizado}:
            err(f"{clave}: ID de GA4 no autorizado: {', '.join(sorted(ids - {id_autorizado}))}")
        cargadores = html.count("googletagmanager.com/gtag/js")
        if cargadores > 1:
            err(f"{clave}: etiqueta de GA4 duplicada ({cargadores} cargadores)")
        if ids and cargadores == 0:
            err(f"{clave}: hay un ID de GA4 sin cargador")

    # Privacidad (Fase 3.3): ninguna dirección postal, coordenada ni huella del domicilio retirado en la salida.
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from sitio.privacidad import revisar_carpeta
    for archivo, hallazgo in revisar_carpeta(raiz):
        err(f"{archivo}: privacidad: {hallazgo}")

    # Datos estructurados (Fase 3.3): una sola entidad de empresa con @id permanente; servicios enlazados por provider.
    definiciones = 0
    for clave, (ruta_abs, _) in paginas.items():
        with open(ruta_abs, encoding="utf-8") as f:
            html = f.read()
        for bloque in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
            try:
                nodo = json.loads(bloque)
            except ValueError:
                continue
            if nodo.get("@type") == "HomeAndConstructionBusiness":
                definiciones += 1
                if nodo.get("@id") != SITIO + "/#business":
                    err(f"{clave}: la empresa no usa el @id permanente")
            if nodo.get("@type") == "Service" and nodo.get("provider") != {"@id": SITIO + "/#business"}:
                err(f"{clave}: Service sin provider -> #business")
            if "aggregateRating" in bloque:
                err(f"{clave}: aggregateRating en JSON-LD")
    if definiciones != 1:
        err(f"debe haber exactamente una definición de la empresa en JSON-LD (hay {definiciones})")

    return errores, len(paginas), len(urls)


if __name__ == "__main__":
    carpeta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, "docs")
    errores, n_pag, n_urls = validar(carpeta)
    print(f"Páginas revisadas: {n_pag}. URLs en sitemap: {n_urls}.")
    for e in errores:
        print("ERROR:", e)
    print("Sin problemas." if not errores else f"{len(errores)} problema(s).")
    sys.exit(1 if errores else 0)
