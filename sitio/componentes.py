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
         "cuadrilla": "M16 11a4 4 0 10-8 0M4 21v-1a6 6 0 0112 0v1M17 21v-1a4 4 0 00-3-3.9",
         "medalla": "M8.5 13.5L7 22l5-3 5 3-1.5-8.5M12 15a6 6 0 100-12 6 6 0 000 12z",
         # Fase 3.4.3-A: mismo trazo que los demás
         "tijera": "M6 9a3 3 0 100-6 3 3 0 000 6zM6 21a3 3 0 100-6 3 3 0 000 6zM20 4L8.1 15.9M14.5 14.5L20 20M8.1 8.1L12 12",
         "viento": "M3 8h11a3 3 0 10-3-3M3 12h15a3 3 0 11-3 3M3 16h7",
         "nube": "M7 18a5 5 0 01-.6-9.96A6 6 0 0118 9a4 4 0 01-1 9H7zM8 21l1-2M12 21l1-2M16 21l1-2",
         # Fase 3.4.3-B
         "ajustes": "M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12M20 18h0M14 4v4M8 10v4M16 16v4",
         "documento": "M7 3h7l5 5v13H7zM14 3v5h5M10 13h6M10 17h6",
         "brote": "M12 21v-8M12 13c0-4 3-7 8-7 0 5-3 7-8 7zM12 15c0-3-2-6-7-6 0 4 2 6 7 6z",
         "otono": "M12 22v-7M12 15c-5 0-8-4-8-9 3 1 5 0 6-3 1 2 2 3 2 3s1-1 2-3c1 3 3 4 6 3 0 5-3 9-8 9zM12 15l-3-4M12 15l3-4",
         # Fase 3.4.3-C: mismo trazo que los demás
         "mantillo": "M2 19h20M4 19c1-3 3-5 5-5s3 1 4 1 3-2 5-2 3 3 4 6M8 14l1-2M13 15l1-3M17 13l1-2",
         "piedra": "M3 18c0-3 2-5 5-5s4 2 4 5H3zM12 18c0-2 1.5-3.5 3.5-3.5S19 16 19 18h-7zM8 11c0-2 1.5-4 4-4s4 2 4 4",
         "flor": "M12 22v-8M12 14a3 3 0 100-6 3 3 0 000 6zM12 8V5M15 11h3M9 11H6M8 18c2 0 4-1 4-4M16 18c-2 0-4-1-4-4",
         "gota": "M12 3s6 7 6 11a6 6 0 01-12 0c0-4 6-11 6-11zM9 15a3 3 0 003 3"}[nombre]
    return f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="{p}"/></svg>'

_MESES = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


def _fecha_resena(iso):
    a, m, d = (int(x) for x in iso.split("-"))
    return f"{_MESES[m - 1]} {d}, {a}"


def seleccionar_testimonios(ids=None, servicio=None, limite=None):
    """Testimonios verificados: por lista de ids (en ese orden), por servicio, o todos."""
    visibles = testimonios_visibles()
    if ids:
        por_id = {t["id"]: t for t in visibles}
        visibles = [por_id[i] for i in ids if i in por_id]
    elif servicio:
        visibles = [t for t in visibles if servicio in t.get("servicios", [])]
    return visibles[:limite] if limite else visibles


def tarjetas_testimonios(lista):
    out = []
    for t in lista:
        fecha = f'<span class="rev-f">{e(_fecha_resena(t["fecha_resena"]))}</span>' if t.get("fecha_resena") else ""
        out.append(
            f'<div class="card rev"><div class="st" aria-label="{int(t.get("estrellas", 5))} out of 5 stars">{"★" * int(t.get("estrellas", 5))}</div><p>“{e(t["texto"])}”</p>'
            f'<div class="who">{e(t["nombre"])}<small>{e(PLATAFORMAS[t["plataforma"]]["etiqueta"])} review{(" · " + e(t["servicio"])) if t.get("servicio") else ""}</small>{fecha}</div></div>')
    return "".join(out)


def resenas(titulo="What our clients are saying", ids=None, servicio=None, eyebrow="Reviews", con_calificacion=True, extra="", pie="", subtitulo=""):
    """Bloque de reseñas. Vacío si no hay reseñas verificadas que correspondan: nada no verificado llega a la página."""
    visibles = seleccionar_testimonios(ids=ids, servicio=servicio)
    if not visibles:
        return ""
    sub = f'<p class="lead">{e(subtitulo)}</p>' if subtitulo else ""
    # Con una o dos reseñas, la cuadrícula se ajusta para no dejar columnas vacías.
    cuadricula = {1: "grid rev-1", 2: "grid rev-2"}.get(len(visibles), "grid g3")
    cal = (f'<p class="lead">Rated {e(str(CALIFICACION["valor"]))} out of 5 from {CALIFICACION["total"]} reviews on Google.</p>'
           if con_calificacion and calificacion_visible() else "")
    enlace = (f'<p class="center" style="margin-top:26px"><a href="{e(DESTINO_GOOGLE["url"])}" rel="noopener">See all reviews on Google</a></p>'
              if con_calificacion and DESTINO_GOOGLE.get("confirmado") else "")
    return f"""<section class="s alt"><div class="wrap">
  <div class="center"><span class="eyebrow">{e(eyebrow)}</span><h2>{e(titulo)}</h2>{sub}{cal}</div>{extra}
  <div class="{cuadricula}" style="margin-top:34px">{tarjetas_testimonios(visibles)}</div>
  {enlace}{pie}
</div></section>"""

def faqs(lista, titulo="Frequently asked questions", sub=""):
    items = "".join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in lista)
    return f"""<section class="s"><div class="wrap" style="max-width:860px">
  <div class="center"><span class="eyebrow">FAQs</span><h2>{e(titulo)}</h2>{f'<p class="lead">{e(sub)}</p>' if sub else ''}</div>
  <div style="margin-top:30px">{items}</div>
</div></section>"""

def cta(titulo, texto, boton="Get an Estimate", ga=None):
    # ga (Fase 3.4.3-C, opcional): ubicación para estimate_click; sin él el HTML es idéntico al de antes.
    ga_attr = f' data-ga-ubicacion="{e(ga)}"' if ga else ""
    return f"""<section class="s"><div class="wrap"><div class="cta"><h2>{e(titulo)}</h2><p>{e(texto)}</p>
  <a class="btn" href="/get-an-estimate/"{ga_attr}>{e(boton)}</a> <a class="btn o" href="tel:{TEL}">Call {TEL_TXT}</a></div></div></section>"""


def mascota_attrs(m, ancho):
    w, h = MASCOTA_DIM[m]
    return f'width="{ancho}" height="{round(ancho * h / w)}"'

def hero(mascota, titulo, sub, chip=None, texto=None, indicadores=None):
    """Hero con mascota. texto (párrafos) e indicadores (lista corta) son opcionales (Fase 3.4.3-A);
    sin ellos el HTML es idéntico al de antes."""
    if chip is None:
        chip = calificacion_visible()
    chip_html = f'<span class="chip"><b>★ {e(str(CALIFICACION["valor"]))}</b> {CALIFICACION["total"]} Google reviews</span>' if chip else ""
    extra = "".join(f'<p class="hero-txt">{e(p)}</p>' for p in (texto or []))
    ind = ('<ul class="hero-ind">' + "".join(f"<li>{e(i)}</li>" for i in indicadores) + "</ul>") if indicadores else ""
    return f"""<section class="hero"><div class="wrap"><div>
  {chip_html}
  <h1>{e(titulo)}</h1><p class="sub">{e(sub)}</p>{extra}
  <div class="acc"><a class="btn" href="/get-an-estimate/">Get an Estimate</a><a class="btn o" href="tel:{TEL}">Call {TEL_TXT}</a></div>{ind}</div>
  <img class="masc" src="{IMG}mascota-{mascota}-480.webp" srcset="{IMG}mascota-{mascota}-400.webp 400w, {IMG}mascota-{mascota}-480.webp 480w, {IMG}mascota-{mascota}.webp 640w" sizes="(max-width:860px) 220px, 420px" alt="Gallardo Landscaping mascot" {mascota_attrs(mascota, 420)} fetchpriority="high">
</div></section>"""

def beneficios(eyebrow, titulo, items, icons):
    t = "".join(f'<div class="card"><div class="ic">{ic(i)}</div><h3>{e(a)}</h3><p>{e(b)}</p></div>' for (a, b), i in zip(items, icons))
    return f"""<section class="s"><div class="wrap"><div class="center"><span class="eyebrow">{e(eyebrow)}</span><h2>{e(titulo)}</h2></div>
  <div class="grid g4" style="margin-top:34px">{t}</div></div></section>"""
