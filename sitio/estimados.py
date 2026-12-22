"""Páginas de Get an Estimate por división (Fase 3.5.0). Configuración: contenido/estimados.json."""
import json
import os

from .config import RAIZ
from .negocio import FORMA

with open(os.path.join(RAIZ, "contenido", "estimados.json"), encoding="utf-8") as _f:
    ESTIMADOS = json.load(_f)["paginas"]
for _x in ESTIMADOS:
    _x["ruta"] = "/get-an-estimate/" + _x["slug"]
    _x["formulario"] = FORMA.split("?")[0] + "?c=" + _x["clave"]
RUTAS = {x["ruta"] for x in ESTIMADOS}
_DESDE = {r: x["ruta"] for x in ESTIMADOS for r in [x["ruta"], *x["desde"]]}


def enlazar(ruta, html):
    """Los botones Get an Estimate de una página llevan a la forma de su división; el enlace data-general, a la general."""
    destino = _DESDE.get(ruta.rstrip("/") or "/")
    if destino:
        html = html.replace('href="/get-an-estimate/"', f'href="{destino}/"').replace(f'href="{destino}/" data-general', 'href="/get-an-estimate/"')
    return html
