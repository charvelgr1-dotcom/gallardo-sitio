"""Piezas SEO compartidas: sitemap y robots.txt. Las metaetiquetas por página viven en plantilla.py."""
from .negocio import SITIO


def sitemap_xml(entradas):
    """entradas: lista de (ruta, fecha_modificacion o None). Solo debe recibir URLs indexables."""
    urls = []
    for ruta, lastmod in entradas:
        loc = f"{SITIO}{ruta if ruta == '/' else ruta + '/'}"
        fecha = f"<lastmod>{lastmod}</lastmod>" if lastmod else ""
        urls.append(f"<url><loc>{loc}</loc>{fecha}</url>")
    return '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(urls) + "</urlset>\n"


def robots_txt():
    return f"User-agent: *\nAllow: /\nSitemap: {SITIO}/sitemap.xml\n"
