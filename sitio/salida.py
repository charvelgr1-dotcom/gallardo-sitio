"""Escribe el sitio estático en docs/ (publicación) o vista-previa/ (uso local sin servidor)."""
import os
import re
import shutil

from .config import RAIZ
from . import plantilla
from .plantilla import pagina, relativos
from .seo import robots_txt, sitemap_xml


def escribir_sitio(salida, registro, pagina_404, meta, vista=False):
    if os.path.isdir(salida):
        shutil.rmtree(salida)
    os.makedirs(salida)
    shutil.copy(os.path.join(RAIZ, "sitio", "recursos", "estilo.css"), os.path.join(salida, "estilo.css"))
    shutil.copytree(os.path.join(RAIZ, "fotos"), os.path.join(salida, "img"))
    shutil.copy(os.path.join(salida, "img", "favicon.ico"), os.path.join(salida, "favicon.ico"))

    # Rutas de servicio para el evento service_click de GA4.
    plantilla.RUTAS_SERVICIO = sorted(r for r in registro if (meta.get(r) or {}).get("tipo") == "servicio")
    for ruta, (titulo, desc, cuerpo, activa) in registro.items():
        carpeta = salida if ruta == "/" else os.path.join(salida, ruta.strip("/"))
        os.makedirs(carpeta, exist_ok=True)
        with open(os.path.join(carpeta, "index.html"), "w") as f:
            f.write(relativos(pagina(ruta, titulo, desc, cuerpo, activa=activa, meta=meta[ruta], con_analitica=not vista), ruta, vista))

    indexables = [(r, meta[r]["lastmod"]) for r in registro if meta[r]["indexable"]]
    with open(os.path.join(salida, "sitemap.xml"), "w") as f:
        f.write(sitemap_xml(indexables))
    open(os.path.join(salida, ".nojekyll"), "w").close()
    if not vista:
        with open(os.path.join(salida, "CNAME"), "w") as f:
            f.write("www.gallardolandscape.com\n")
    with open(os.path.join(salida, "robots.txt"), "w") as f:
        f.write(robots_txt())
    titulo, desc, cuerpo, activa = pagina_404
    with open(os.path.join(salida, "404.html"), "w") as f:
        f.write(pagina("/404", titulo, desc, cuerpo, activa=activa, meta={"indexable": False, "nombre": None}, con_analitica=not vista))
    return len(registro)
