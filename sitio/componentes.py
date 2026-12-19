"""Componentes HTML reutilizables: cabecera, hero, tarjetas, FAQ, reseñas, llamadas a la acción."""
import html, json, os
from .config import IMG, RAIZ
from .negocio import *

e = html.escape

with open(os.path.join(RAIZ, "contenido", "recursos.json"), encoding="utf-8") as _f:
    MASCOTA_DIM = {k: tuple(v) for k, v in json.load(_f)["mascotas"].items()}

ESTADO_VERIFICADA = "verificada"

def calificacion_visible():
    """La calificación solo se muestra si está verificada (regla: no publicar cifras no verificadas)."""
    return CALIFICACION.get("estado_verificacion") == ESTADO_VERIFICADA

def testimonios_visibles():
    """Testimonios verificados, en el orden del archivo. Un testimonio sin verificar nunca se devuelve."""
    with open(os.path.join(RAIZ, "contenido", "resenas.json"), encoding="utf-8") as f:
        todos = json.load(f)["testimonios"]
    return [t for t in todos if t.get("estado_verificacion") == ESTADO_VERIFICADA]

def ic(nombre):
    p = {"cal": "M7 3v3M17 3v3M4 9h16M5 6h14a1 1 0 011 1v12a1 1 0 01-1 1H5a1 1 0 01-1-1V7a1 1 0 011-1z",
         "rayo": "M13 2L4 14h7l-1 8 9-12h-7l1-8z",
         "chat": "M21 12a8 8 0 01-11.6 7.1L4 20l1-4.6A8 8 0 1121 12z",
         "esc": "M12 3l8 4v5c0 5-3.5 8-8 9-4.5-1-8-4-8-9V7l8-4z",
         "hoja": "M5 19c8 0 14-6 14-15C10 4 5 9 5 15v4zm0 0c2-4 5-7 9-9",
         "casa": "M3 11l9-7 9 7v9a1 1 0 01-1 1h-5v-6H9v6H4a1 1 0 01-1-1z",
         "pasto": "M4 20c1-5 2-8 4-11M10 20c0-6 1-10 3-14M16 20c0-4 1-7 4-10M2 20h20",
         "cerca": "M5 21V6l2-3 2 3v15M15 21V6l2-3 2 3v15M3 10h18M3 16h18",
         "nieve": "M12 2v20M4.9 6l14.2 12M19.1 6L4.9 18",
         "pala": "M14 4l6 6-3 3-6-6zM11 7l-7 7 6 6 7-7",
         "equipo": "M14.7 6.3a4 4 0 00-5.4 5.4L3 18v3h3l6.3-6.3a4 4 0 005.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z",
         "cuadrilla": "M16 11a4 4 0 10-8 0M4 21v-1a6 6 0 0112 0v1M17 21v-1a4 4 0 00-3-3.9"}[nombre]
    return f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="{p}"/></svg>'

def resenas(titulo="What our clients are saying"):
    """Bloque de reseñas. Vacío mientras no haya reseñas verificadas: nada no verificado llega a la página."""
    visibles = testimonios_visibles()
    if not visibles:
        return ""
    tarjetas = "".join(
        f'<div class="card rev"><div class="st">{"★" * int(t.get("estrellas", 5))}</div><p>“{e(t["texto"])}”</p>'
        f'<div class="who">{e(t["nombre"])}<small>{e(PLATAFORMAS[t["plataforma"]]["etiqueta"])} review{(" · " + e(t["servicio"])) if t.get("servicio") else ""}</small></div></div>'
        for t in visibles)
    cal = (f'<p class="lead">Rated {e(str(CALIFICACION["valor"]))} out of 5 from {CALIFICACION["total"]} reviews on Google.</p>' if calificacion_visible() else "")
    enlace = (f'<p class="center" style="margin-top:26px"><a href="{e(DESTINO_GOOGLE["url"])}" rel="noopener">See all reviews on Google</a></p>' if DESTINO_GOOGLE.get("confirmado") else "")
    return f"""<section class="s alt"><div class="wrap">
  <div class="center"><span class="eyebrow">Reviews</span><h2>{e(titulo)}</h2>{cal}</div>
  <div class="grid g3" style="margin-top:34px">{tarjetas}</div>
  {enlace}
</div></section>"""

def faqs(lista, titulo="Frequently asked questions", sub=""):
    items = "".join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in lista)
    return f"""<section class="s"><div class="wrap" style="max-width:860px">
  <div class="center"><span class="eyebrow">FAQs</span><h2>{e(titulo)}</h2>{f'<p class="lead">{e(sub)}</p>' if sub else ''}</div>
  <div style="margin-top:30px">{items}</div>
</div></section>"""

def cta(titulo, texto, boton="Get an Estimate"):
    return f"""<section class="s"><div class="wrap"><div class="cta"><h2>{e(titulo)}</h2><p>{e(texto)}</p>
  <a class="btn" href="/get-an-estimate/">{e(boton)}</a> <a class="btn o" href="tel:{TEL}">Call {TEL_TXT}</a></div></div></section>"""


def mascota_attrs(m, ancho):
    w, h = MASCOTA_DIM[m]
    return f'width="{ancho}" height="{round(ancho * h / w)}"'

def hero(mascota, titulo, sub, chip=None):
    if chip is None:
        chip = calificacion_visible()
    chip_html = f'<span class="chip"><b>★ {e(str(CALIFICACION["valor"]))}</b> {CALIFICACION["total"]} Google reviews</span>' if chip else ""
    return f"""<section class="hero"><div class="wrap"><div>
  {chip_html}
  <h1>{e(titulo)}</h1><p class="sub">{e(sub)}</p>
  <div class="acc"><a class="btn" href="/get-an-estimate/">Get an Estimate</a><a class="btn o" href="tel:{TEL}">Call {TEL_TXT}</a></div></div>
  <img class="masc" src="{IMG}mascota-{mascota}-480.webp" srcset="{IMG}mascota-{mascota}-480.webp 480w, {IMG}mascota-{mascota}.webp 640w" sizes="(max-width:860px) 220px, 420px" alt="Gallardo Landscaping mascot" {mascota_attrs(mascota, 420)}>
</div></section>"""

def beneficios(eyebrow, titulo, items, icons):
    t = "".join(f'<div class="card"><div class="ic">{ic(i)}</div><h3>{e(a)}</h3><p>{e(b)}</p></div>' for (a, b), i in zip(items, icons))
    return f"""<section class="s"><div class="wrap"><div class="center"><span class="eyebrow">{e(eyebrow)}</span><h2>{e(titulo)}</h2></div>
  <div class="grid g4" style="margin-top:34px">{t}</div></div></section>"""
