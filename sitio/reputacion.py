"""Reputación y reconocimientos (Fase 2.3).

Una sola fuente por dato: las calificaciones y los totales salen de contenido/resenas.json;
los reconocimientos, de contenido/reconocimientos.json. Las calificaciones de cada plataforma
se muestran por separado: nunca se promedian. No se genera aggregateRating.
"""
import json
import os
from datetime import date

from .config import RAIZ, IMG
from .componentes import e, ic, ESTADO_VERIFICADA
from .negocio import PLATAFORMAS

RUTA_RECONOCIMIENTOS = os.path.join(RAIZ, "contenido", "reconocimientos.json")
UMBRAL_RESENAS = 50
ESTADOS_RECONOCIMIENTO_PUBLICOS = {"verificada", "confirmada_propietario"}
_MESES = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


def fecha_us(iso):
    """'2026-12-18' -> 'December 18, 2026'."""
    d = date.fromisoformat(iso)
    return f"{_MESES[d.month - 1]} {d.day}, {d.year}"


def plataformas_verificadas(plataformas=None):
    """Plataformas con calificación verificada, en el orden del archivo."""
    plataformas = PLATAFORMAS if plataformas is None else plataformas
    return [(clave, p) for clave, p in plataformas.items()
            if p.get("calificacion", {}).get("estado_verificacion") == ESTADO_VERIFICADA]


def total_resenas(plataformas=None):
    """Suma de reseñas de las plataformas verificadas."""
    return sum(int(p["calificacion"]["total"]) for _, p in plataformas_verificadas(plataformas))


def umbral_resenas(total, paso=UMBRAL_RESENAS):
    """Umbral conservador: hacia abajo al múltiplo de 50 (278 -> 250)."""
    return total // paso * paso


def texto_total(plataformas=None):
    """'250+ Customer Reviews Across Google & Thumbtack', o '' si no llega al primer umbral."""
    verif = plataformas_verificadas(plataformas)
    if len(verif) < 2:
        return ""
    u = umbral_resenas(total_resenas(plataformas))
    if u < UMBRAL_RESENAS:
        return ""
    nombres = " & ".join(p["etiqueta"] for _, p in verif)
    return f"{u:,}+ Customer Reviews Across {nombres}"


def botones(plataformas=None):
    """Botón por plataforma, solo si su destino está confirmado."""
    plataformas = PLATAFORMAS if plataformas is None else plataformas
    out = []
    for _, p in plataformas.items():
        dest = p.get("destino") or {}
        if dest.get("confirmado") and dest.get("url"):
            out.append(f'<a class="btn v" href="{e(dest["url"])}" rel="noopener">Read Our {e(p["etiqueta"])} Reviews</a>')
    return out


def reconocimientos_publicos(ruta=RUTA_RECONOCIMIENTOS):
    with open(ruta, encoding="utf-8") as f:
        datos = json.load(f)
    return sorted((r for r in datos["reconocimientos"]
                   if r.get("visibilidad") == "publica"
                   and r.get("estado_verificacion") in ESTADOS_RECONOCIMIENTO_PUBLICOS),
                  key=lambda r: r["orden"])


def _tarjeta_plataforma(p):
    c = p["calificacion"]
    return (f'<div class="card rep"><p class="rep-plat">{e(p["etiqueta"])}</p>'
            f'<p class="rep-n">{c["valor"]:.1f}<span class="rep-de">/5</span> <span class="rep-st" aria-hidden="true">★</span></p>'
            f'<p class="rep-t">{int(c["total"]):,} reviews</p>'
            f'<p class="rep-v">Verified {e(fecha_us(c["fecha_verificacion"]))}</p></div>')


def html_reputacion(titulo, subtitulo="", texto="", eyebrow="Reputation", plataformas=None):
    """Versión completa (About Us): una tarjeta por plataforma, total conservador y enlaces."""
    verif = plataformas_verificadas(plataformas)
    if not verif:
        return ""
    sub = f'<p class="lead">{e(subtitulo)}</p>' if subtitulo else ""
    txt = f"<p>{e(texto)}</p>" if texto else ""
    total = texto_total(plataformas)
    total_html = f'<p class="rep-total">{e(total)}</p>' if total else ""
    bts = botones(plataformas)
    bts_html = f'<p class="rep-btns">{"".join(bts)}</p>' if bts else ""
    tarjetas = "".join(_tarjeta_plataforma(p) for _, p in verif)
    return (f'<section class="s alt"><div class="wrap"><div class="center">'
            f'<span class="eyebrow">{e(eyebrow)}</span><h2>{e(titulo)}</h2>{sub}{txt}</div>'
            f'<div class="rep-grid">{tarjetas}</div>{total_html}{bts_html}</div></section>')


def _tarjeta_reconocimiento(r):
    if r.get("imagen_oficial"):
        im = r["imagen_oficial"]
        visual = (f'<img src="{IMG}{e(im["archivo"])}" alt="{e(im["alt"])}" width="{im["ancho"]}" '
                  f'height="{im["alto"]}" loading="lazy" class="aw-img">')
    else:
        visual = f'<span class="aw-ic">{ic("medalla")}</span>'
    enlace = (f'<a class="aw-link" href="{e(r["url_referencia"])}" rel="noopener">View on {e(r["plataforma"])}</a>'
              if r.get("url_referencia") else "")
    return (f'<li class="card aw">{visual}<p class="aw-anio">{r["anio"]}</p>'
            f'<h3>{e(r["nombre"])}</h3><p class="aw-plat">{e(r["plataforma"])}</p>{enlace}</li>')


def html_reconocimientos(titulo, eyebrow="Recognition", subtitulo="", ruta=RUTA_RECONOCIMIENTOS):
    recs = reconocimientos_publicos(ruta)
    if not recs:
        return ""
    sub = f'<p class="lead">{e(subtitulo)}</p>' if subtitulo else ""
    return (f'<section class="s"><div class="wrap"><div class="center"><span class="eyebrow">{e(eyebrow)}</span>'
            f'<h2>{e(titulo)}</h2>{sub}</div>'
            f'<ul class="aw-grid">{"".join(_tarjeta_reconocimiento(r) for r in recs)}</ul></div></section>')


def html_reputacion_compacta(plataformas=None, ruta=RUTA_RECONOCIMIENTOS):
    """Franja breve para la portada: calificaciones por plataforma, total y reconocimientos."""
    verif = plataformas_verificadas(plataformas)
    partes = [f'<li><b>{e(p["etiqueta"])}</b> {p["calificacion"]["valor"]:.1f}/5</li>' for _, p in verif]
    total = texto_total(plataformas)
    if total:
        partes.append(f"<li>{e(total)}</li>")
    recs = reconocimientos_publicos(ruta)
    premios = "".join(f'<li>{ic("medalla")} {e(r["plataforma"])} {e(r["nombre"])} {r["anio"]}</li>' for r in recs)
    if not partes and not premios:
        return ""
    return ('<div class="rep-mini">'
            + (f'<ul class="rep-datos">{"".join(partes)}</ul>' if partes else "")
            + (f'<ul class="rep-premios" aria-label="Awards and recognition">{premios}</ul>' if premios else "")
            + "</div>")
