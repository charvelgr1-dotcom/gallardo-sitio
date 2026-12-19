"""Registro de páginas públicas.

Las páginas con contenido en contenido/ (servicios, proyectos, ciudades, artículos) se construyen
desde sus JSON. La portada, el estimado, gracias y las páginas legales siguen en Python:
están pendientes de migrar a datos (ver ARCHITECTURE.md).
"""
import os
from collections import OrderedDict

from ..config import RAIZ
from ..contenido import (Informe, construir_indice, validar_testimonios, validar_estadisticas,
                         validar_reconocimientos, validar_portada_servicios,
                         validar_credenciales)
from ..negocio import VERIFICACION
from . import inicio, sistema, legal
from .datos import entradas

CONTENIDO = os.path.join(RAIZ, "contenido")
FOTOS = os.path.join(RAIZ, "fotos")
PAGINA_404 = sistema.PAGINA_404
_NO_INDEXABLES_ESTATICAS = {"/thank-you"}


def construir(carpeta=CONTENIDO):
    """Devuelve (registro, meta, informe). Si informe.errores no está vacío, no debe generarse el sitio."""
    informe = Informe()
    for dato, info in VERIFICACION.items():
        if info.get("estado") != "confirmada":
            informe.aviso("negocio.json", f"dato sin verificar: {dato} ({info.get('nota', info.get('estado'))})")
    publicables, _ = construir_indice(carpeta, informe, FOTOS)
    validar_testimonios(os.path.join(CONTENIDO, "resenas.json"), informe)
    validar_estadisticas(os.path.join(CONTENIDO, "estadisticas.json"), informe)
    validar_reconocimientos(os.path.join(CONTENIDO, "reconocimientos.json"), informe, FOTOS)
    from ..credenciales import cargar_privada
    validar_credenciales(os.path.join(CONTENIDO, "credenciales.json"), informe, cargar_privada())
    from ..componentes import MASCOTA_DIM
    validar_portada_servicios(os.path.join(CONTENIDO, "portada-servicios.json"), informe, FOTOS, CONTENIDO, set(MASCOTA_DIM))
    registro, meta = OrderedDict(), {}
    for ruta, valor in inicio.PAGINAS.items():
        registro[ruta] = valor
        meta[ruta] = {"indexable": True, "nombre": None, "lastmod": None, "tipo": "estatica"}
    for ruta, valor, m in entradas(publicables):
        registro[ruta] = valor
        meta[ruta] = m
    for modulo in (sistema, legal):
        for ruta, valor in modulo.PAGINAS.items():
            registro[ruta] = valor
            meta[ruta] = {"indexable": ruta not in _NO_INDEXABLES_ESTATICAS, "nombre": None,
                          "lastmod": None, "tipo": "estatica"}
    return registro, meta, informe
