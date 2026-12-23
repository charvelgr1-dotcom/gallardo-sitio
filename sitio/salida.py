"""Escribe el sitio estático en docs/ (publicación) o vista-previa/ (uso local sin servidor)."""
import os
import re
import shutil

from .config import RAIZ
from . import plantilla
from .plantilla import pagina, relativos
from .seo import robots_txt, sitemap_xml
from .negocio import PUBLICAR_DIRECCION
from .privacidad import revisar_carpeta


class ErrorPrivacidad(Exception):
    """La salida contiene una dirección, coordenadas o el domicilio retirado: no se publica nada."""


def escribir_sitio(salida, registro, pagina_404, meta, vista=False):
    # Se genera en una carpeta temporal y se revisa la privacidad antes de reemplazar la salida.
    tmp = salida.rstrip("/") + ".tmp-build"
    if os.path.isdir(tmp):
        shutil.rmtree(tmp)
    try:
        n = _escribir(tmp, registro, pagina_404, meta, vista)
        hallazgos = revisar_carpeta(tmp, PUBLICAR_DIRECCION)
        if hallazgos:
            raise ErrorPrivacidad("; ".join(f"{a}: {h}" for a, h in hallazgos[:20]))
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    if os.path.isdir(salida):
        shutil.rmtree(salida)
    os.rename(tmp, salida)
    return n


def _escribir(salida, registro, pagina_404, meta, vista=False):
    os.makedirs(salida)
    shutil.copy(os.path.join(RAIZ, "sitio", "recursos", "estilo.css"), os.path.join(salida, "estilo.css"))
    shutil.copytree(os.path.join(RAIZ, "fotos"), os.path.join(salida, "img"))
    shutil.copytree(os.path.join(RAIZ, "sitio", "recursos", "fuentes"), os.path.join(salida, "fuentes"))
    shutil.copy(os.path.join(salida, "img", "favicon.ico"), os.path.join(salida, "favicon.ico"))
    # Fase 3.4.5: logos y tarjetas sociales de divisiones, solo si alguna división está activa.
    from . import divisiones
    if divisiones.hay_activas():
        os.makedirs(os.path.join(salida, "img", "div"))
        for a in divisiones.recursos_publicos():
            shutil.copy(os.path.join(divisiones.RECURSOS, a), os.path.join(salida, "img", "div", a))

    # Fase 3.7: fotos locales. Las aprobadas salen de fotos/locales/ (ya copiadas arriba); las privadas solo en la vista previa.
    from . import locales
    if locales.archivos_privados_usados() and not vista:
        raise RuntimeError("fotos locales sin autorización fuera de la vista previa")
    if locales.usadas():
        # Solo los tamaños generados; los originales (aprobados o privados) no se copian.
        if os.path.isdir(os.path.join(salida, "img", "locales")):
            shutil.rmtree(os.path.join(salida, "img", "locales"))
        locales.generar_variantes(os.path.join(salida, "img", "locales"))
    # Rutas de servicio para el evento service_click de GA4.
    plantilla.RUTAS_PUBLICADAS = set(registro)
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
