"""Componentes HTML reutilizables: cabecera, hero, tarjetas, FAQ, reseñas, llamadas a la acción."""
import html, json
from .config import IMG
from .negocio import *

e = html.escape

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
         "pala": "M14 4l6 6-3 3-6-6zM11 7l-7 7 6 6 7-7"}[nombre]
    return f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="{p}"/></svg>'

def resenas(titulo="What our clients are saying"):
    tarjetas = "".join(f'<div class="card rev"><div class="st">★★★★★</div><p>“{e(t)}”</p><div class="who">{e(n)}<small>Google review</small></div></div>' for n, t in RESENAS)
    return f"""<section class="s alt"><div class="wrap">
  <div class="center"><span class="eyebrow">Reviews</span><h2>{e(titulo)}</h2><p class="lead">Rated 4.9 out of 5 from 67 reviews on Google.</p></div>
  <div class="grid g3" style="margin-top:34px">{tarjetas}</div>
  <p class="center" style="margin-top:26px"><a href="https://maps.google.com/?cid=1721833662391659041" rel="noopener">See all reviews on Google</a></p>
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

MASCOTA_DIM = {"home": (640, 604), "lawn-care": (640, 703), "lawn-mowing": (640, 538), "landscaping": (640, 525),
               "hardscaping": (640, 543), "fence-solutions": (640, 582), "snow-removal": (640, 703), "property-cleanup": (640, 490)}

def mascota_attrs(m, ancho):
    w, h = MASCOTA_DIM[m]
    return f'width="{ancho}" height="{round(ancho * h / w)}"'

def hero(mascota, titulo, sub, chip=True):
    return f"""<section class="hero"><div class="wrap"><div>
  {'<span class="chip"><b>★ 4.9</b> 67 Google reviews</span>' if chip else ''}
  <h1>{e(titulo)}</h1><p class="sub">{e(sub)}</p>
  <div class="acc"><a class="btn" href="/get-an-estimate/">Get an Estimate</a><a class="btn o" href="tel:{TEL}">Call {TEL_TXT}</a></div></div>
  <img class="masc" src="{IMG}mascota-{mascota}-480.webp" srcset="{IMG}mascota-{mascota}-480.webp 480w, {IMG}mascota-{mascota}.webp 640w" sizes="(max-width:860px) 220px, 420px" alt="Gallardo Landscaping mascot" {mascota_attrs(mascota, 420)}>
</div></section>"""

def beneficios(eyebrow, titulo, items, icons):
    t = "".join(f'<div class="card"><div class="ic">{ic(i)}</div><h3>{e(a)}</h3><p>{e(b)}</p></div>' for (a, b), i in zip(items, icons))
    return f"""<section class="s"><div class="wrap"><div class="center"><span class="eyebrow">{e(eyebrow)}</span><h2>{e(titulo)}</h2></div>
  <div class="grid g4" style="margin-top:34px">{t}</div></div></section>"""
