"""Datos empresariales de Gallardo Landscaping, LLC.

Se leen de contenido/negocio.json (y de contenido/resenas.json para la calificación).
Para cambiar un dato, edita ese archivo y regenera con `python3 build.py`.
Los nombres exportados se mantienen para no cambiar las plantillas.
"""
import json
import os

from .config import RAIZ

_CARPETA = os.path.join(RAIZ, "contenido")


def _leer(nombre):
    with open(os.path.join(_CARPETA, nombre), encoding="utf-8") as f:
        return json.load(f)


_neg = _leer("negocio.json")
_res = _leer("resenas.json")

NOMBRE = _neg["nombre"]
SITIO = _neg["sitio"]
TEL = _neg["telefono"]["internacional"]
TEL_TXT = _neg["telefono"]["visible"]
CORREO = _neg["correo"]
DIRECCION = _neg["direccion"]
FORMA = _neg["enlaces"]["formulario"]
FORMA_ORIGEN = _neg["enlaces"]["formulario_origen"]
HUB = _neg["enlaces"]["cliente"]
FACEBOOK = _neg["enlaces"]["facebook"]
GOOGLE_MAPS = _neg["enlaces"]["google_maps"]
VERIFICACION = _neg["verificacion"]
PLATAFORMAS = _res["plataformas"]  # una sola fuente para todas las cifras de reseñas
CALIFICACION = PLATAFORMAS["google"]["calificacion"]
DESTINO_GOOGLE = PLATAFORMAS["google"]["destino"]
MENU = [(m["etiqueta"], m["ruta"]) for m in _neg["menu"]]
HORAS = [(h["dia"], h["horas"]) for h in _neg["horarios"]]
