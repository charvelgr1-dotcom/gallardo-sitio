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
# Privacidad (Fase 3.3): el domicilio particular no se publica. Con publicar_direccion=false se rechaza
# cualquier campo de dirección en negocio.json, para que ninguna plantilla pueda volver a mostrarlo.
PRIVACIDAD = _neg["privacidad"]
PUBLICAR_DIRECCION = PRIVACIDAD.get("publicar_direccion") is True
if not PUBLICAR_DIRECCION and ({"direccion", "direccion_publica"} & set(_neg)):
    raise SystemExit("ERROR de privacidad: negocio.json contiene una dirección y privacidad.publicar_direccion es false.")
AREA_TEXTO = _neg["area_servicio"]["texto"]
AREAS = _neg["area_servicio"]["zonas"]
PERFILES = _neg.get("perfiles", [])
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

# Registro de contratista de mejoras del hogar de Pennsylvania (Fase 3.4.5). Solo se publica con estado "confirmada"
# y formato oficial (PA seguido de 6 dígitos). Pendiente o vacío: no aparece en ninguna página.
import re as _re
_hic = VERIFICACION.get("registro_hic_pa") or {}
if _hic.get("estado") == "confirmada" and not _re.fullmatch(r"PA\d{6}", str(_hic.get("valor") or "")):
    raise SystemExit("ERROR: registro_hic_pa confirmado sin un número válido (PA seguido de 6 dígitos).")
HIC_PA = _hic["valor"] if _hic.get("estado") == "confirmada" else None
