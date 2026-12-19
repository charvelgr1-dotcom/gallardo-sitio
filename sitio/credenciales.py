"""Credenciales y confianza (Fase 2.4).

Una credencial se muestra solo si está 'verified', es pública y no está vencida según la fuente
privada. Los indicadores y la sección del certificado que dependen de una credencial se ocultan
mientras esa credencial no se pueda mostrar. Nunca se publican fechas de vencimiento.

Fuente privada opcional: la variable de entorno GALLARDO_CREDENCIALES_PRIVADAS con la ruta de un
JSON fuera del repositorio, con la forma {"cred-id": {"vence": "AAAA-MM-DD"}}.
"""
import json
import os
from datetime import date
from urllib.parse import quote

from .config import RAIZ
from .componentes import e, ic
from .negocio import CORREO

RUTA = os.path.join(RAIZ, "contenido", "credenciales.json")
VARIABLE_PRIVADA = "GALLARDO_CREDENCIALES_PRIVADAS"
AVISOS_DIAS = (60, 30, 7)


def cargar(ruta=RUTA):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def cargar_privada(ruta=None):
    """Vencimientos privados. Devuelve {} si no hay fuente configurada. Rechaza rutas dentro del repositorio."""
    ruta = ruta if ruta is not None else os.environ.get(VARIABLE_PRIVADA, "").strip()
    if not ruta:
        return {}
    real = os.path.realpath(ruta)
    if real == os.path.realpath(RAIZ) or real.startswith(os.path.realpath(RAIZ) + os.sep):
        raise ValueError(f"{VARIABLE_PRIVADA} no puede apuntar dentro del repositorio público")
    if not os.path.isfile(real):
        return {}
    with open(real, encoding="utf-8") as f:
        return json.load(f)


def vencida(cred_id, privada, hoy):
    v = (privada.get(cred_id) or {}).get("vence")
    return bool(v) and date.fromisoformat(v) < hoy


def credenciales_visibles(datos=None, privada=None, hoy=None):
    datos = datos if datos is not None else cargar()
    privada = privada if privada is not None else cargar_privada()
    hoy = hoy or date.today()
    return sorted((c for c in datos["credenciales"]
                   if c.get("estado") == "verified" and c.get("visibilidad") == "publica"
                   and not vencida(c["id"], privada, hoy)), key=lambda c: c["orden"])


def _ids_visibles(datos, privada, hoy):
    return {c["id"] for c in credenciales_visibles(datos, privada, hoy)}


def indicadores_visibles(datos=None, privada=None, hoy=None):
    datos = datos if datos is not None else cargar()
    ids = _ids_visibles(datos, privada, hoy)
    return sorted((i for i in datos["indicadores"]
                   if not i.get("requiere_credencial") or i["requiere_credencial"] in ids), key=lambda i: i["orden"])


def certificado_visible(datos=None, privada=None, hoy=None):
    datos = datos if datos is not None else cargar()
    cert = datos.get("certificado")
    if not cert:
        return None
    req = cert.get("requiere_credencial")
    return cert if (not req or req in _ids_visibles(datos, privada, hoy)) else None


def mailto_certificado(cert):
    return f"mailto:{CORREO}?subject={quote(cert['asunto'])}"


def html_confianza(variante="completa", titulo="Your Property. Our Responsibility.", texto="", eyebrow="Our commitment",
                   datos=None, privada=None, hoy=None):
    """Sección de confianza. 'completa' (About Us) incluye textos y, si procede, el certificado;
    'compacta' (portada y servicios) muestra iconos y títulos."""
    inds = indicadores_visibles(datos, privada, hoy)
    if not inds:
        return ""
    if variante == "compacta":
        items = "".join(f'<li><span class="tr-ic">{ic(i["icono"])}</span><span>{e(i["titulo"])}</span></li>' for i in inds)
        return (f'<section class="s tr-mini-sec" aria-label="{e(titulo)}"><div class="wrap">'
                f'<ul class="tr-mini">{items}</ul></div></section>')
    tarjetas = "".join(f'<li class="card tr"><span class="tr-ic">{ic(i["icono"])}</span><h3>{e(i["titulo"])}</h3>'
                       f'<p>{e(i["texto"])}</p></li>' for i in inds)
    intro = f'<p class="lead">{e(texto)}</p>' if texto else ""
    cert = certificado_visible(datos, privada, hoy)
    cert_html = ""
    if cert:
        cert_html = (f'<div class="coi"><h3>{e(cert["titulo"])}</h3><p>{e(cert["texto"])}</p>'
                     f'<p><a class="btn v" href="{e(mailto_certificado(cert))}">{e(cert["boton"])}</a></p></div>')
    return (f'<section class="s"><div class="wrap"><div class="center"><span class="eyebrow">{e(eyebrow)}</span>'
            f'<h2>{e(titulo)}</h2>{intro}</div><ul class="tr-grid">{tarjetas}</ul>{cert_html}</div></section>')
