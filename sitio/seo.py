"""Piezas SEO compartidas: sitemap y robots.txt. Las metaetiquetas por página viven en plantilla.py."""
from .config import RAIZ  # noqa: F401  (reservado para lectura de archivos SEO)
from .negocio import SITIO


def sitemap_xml(rutas):
    urls = "".join(f"<url><loc>{SITIO}{r if r == '/' else r + '/'}</loc></url>" for r in rutas)
    return f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n'


def robots_txt():
    return f"User-agent: *\nAllow: /\nSitemap: {SITIO}/sitemap.xml\n"
