"""Registro de páginas públicas.

Las páginas con contenido en contenido/ (servicios, proyectos, ciudades, artículos) se construyen
desde sus JSON. La portada, el estimado, gracias y las páginas legales siguen en Python:
están pendientes de migrar a datos (ver ARCHITECTURE.md).
"""
import os
from collections import OrderedDict

from ..config import RAIZ
from ..contenido import (Informe, construir_indice, validar_testimonios, validar_estadisticas,
                         validar_reconocimientos, validar_portada_servicios, revisar_publicacion)
from .. import proyectos
from ..negocio import VERIFICACION
from ..estimados import RUTAS as RUTAS_ESTIMADO
from . import inicio, sistema, legal
from .datos import entradas

CONTENIDO = os.path.join(RAIZ, "contenido")
FOTOS = os.path.join(RAIZ, "fotos")
PAGINA_404 = sistema.PAGINA_404
_NO_INDEXABLES_ESTATICAS = {"/thank-you"} | RUTAS_ESTIMADO  # formularios por división: no compiten con las páginas de servicio


def construir(carpeta=CONTENIDO):
    """Devuelve (registro, meta, informe). Si informe.errores no está vacío, no debe generarse el sitio."""
    informe = Informe()
    for dato, info in VERIFICACION.items():
        if info.get("estado") not in ("confirmada", "retirado"):  # "retirado": dato que se dejó de publicar a propósito
            informe.aviso("negocio.json", f"dato sin verificar: {dato} ({info.get('nota', info.get('estado'))})")
    publicables, por_id = construir_indice(carpeta, informe, FOTOS)
    # Fase 3.4.2: catálogo de servicios, zonas autorizadas y proyectos (privacidad y permiso de publicación).
    catalogo, zonas = proyectos.validar(list(por_id.values()), carpeta, informe, FOTOS)
    revisar_publicacion(publicables, informe, rutas_extra=RUTAS_ESTIMADO)
    # Fase 3.4.3-A: una comunidad solo puede enlazar a su página si esa página está publicada.
    rutas_publicadas = {r["ruta"] for r in publicables}
    for cid, c in zonas["comunidades"].items():
        if c.get("pagina") and "/" + c["pagina"].strip("/") not in rutas_publicadas:
            informe.error("zonas.json", f"comunidad {cid}: la página '{c['pagina']}' no está publicada")
    from .. import divisiones
    divisiones.validar(informe, rutas_publicadas | RUTAS_ESTIMADO)
    validar_testimonios(os.path.join(CONTENIDO, "resenas.json"), informe)
    validar_estadisticas(os.path.join(CONTENIDO, "estadisticas.json"), informe)
    validar_reconocimientos(os.path.join(CONTENIDO, "reconocimientos.json"), informe, FOTOS)
    from ..componentes import MASCOTA_DIM
    validar_portada_servicios(os.path.join(CONTENIDO, "portada-servicios.json"), informe, FOTOS, CONTENIDO, set(MASCOTA_DIM))
    registro, meta = OrderedDict(), {}
    for ruta, valor in inicio.PAGINAS.items():
        registro[ruta] = valor
        meta[ruta] = {"indexable": True, "nombre": None, "lastmod": None, "tipo": "estatica"}
    for ruta, valor, m in entradas(publicables, {"catalogo": catalogo, "zonas": zonas, "publicados": publicables}):
        registro[ruta] = valor
        meta[ruta] = m
    for modulo in (sistema, legal):
        for ruta, valor in modulo.PAGINAS.items():
            registro[ruta] = valor
            meta[ruta] = {"indexable": ruta not in _NO_INDEXABLES_ESTATICAS, "nombre": None,
                          "lastmod": None, "tipo": "estatica"}
    return registro, meta, informe
