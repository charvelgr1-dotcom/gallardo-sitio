"""Bloques de contenido: convierten una sección de datos (JSON) en HTML.

Cada tipo de sección de contenido/*.json tiene una función aquí. Los bloques que ya
existían en componentes.py se reutilizan tal cual. Para añadir un tipo nuevo, escribe
su función y regístrala en BLOQUES.
"""
import html

from .config import IMG
from .componentes import e, hero, beneficios, faqs, cta, resenas


def t(texto):
    """Escapa texto de nodo (no atributos): mantiene apóstrofos literales, como el HTML original."""
    return html.escape(str(texto), quote=False)


def _img(im):
    """Imagen con atributos en orden fijo: src, alt, width, height, loading, style."""
    partes = [f'src="{IMG}{im["archivo"]}"', f'alt="{e(im["alt"])}"']
    if "ancho" in im:
        partes += [f'width="{im["ancho"]}"', f'height="{im["alto"]}"']
    if "loading" in im:
        partes.append(f'loading="{im["loading"]}"')
    if "estilo" in im:
        partes.append(f'style="{e(im["estilo"])}"')
    return "<img " + " ".join(partes) + ">"


def _seccion_attrs(s, clase_defecto):
    clase = s.get("clase", clase_defecto)
    estilo = f' style="{e(s["estilo"])}"' if s.get("estilo") else ""
    return f'class="{clase}"{estilo}'


def b_hero(s, ctx=None):
    return hero(s["mascota"], s["titulo"], s["subtitulo"])


def b_beneficios(s, ctx=None):
    items = [(i["titulo"], i["texto"]) for i in s["items"]]
    return beneficios(s["eyebrow"], s["titulo"], items, [i["icono"] for i in s["items"]])


def b_texto_imagen(s, ctx=None):
    img = _img(s["imagen"])
    parrafos = "".join(f'<p class="{p["clase"]}">{t(p["texto"])}</p>' if p.get("clase") else f'<p>{t(p["texto"])}</p>'
                       for p in s.get("parrafos", []))
    lista = ""
    if s.get("lista"):
        lista = '<ul class="chk">' + "".join(f"<li>{t(x)}</li>" for x in s["lista"]) + "</ul>"
    boton = (f'<a class="{s["boton"]["clase"]}" href="{s["boton"]["href"]}">{e(s["boton"]["texto"])}</a>' if s.get("boton") else "")
    bloque = (f'<div><span class="eyebrow">{t(s["eyebrow"])}</span><h2>{t(s["titulo"])}</h2>{parrafos}{lista}{boton}</div>')
    cuerpo = img + bloque if s.get("orden", "imagen-izq") == "imagen-izq" else bloque + img
    return f'<section {_seccion_attrs(s, "s")}><div class="wrap split">{cuerpo}</div></section>'


def b_galeria(s, ctx=None):
    imgs = "".join(f'<img src="{IMG}{i["archivo"]}" alt="{e(i["alt"])}" loading="{i.get("loading", "lazy")}"'
                   + (f' style="{e(i["estilo"])}"' if i.get("estilo") else "") + ">" for i in s["imagenes"])
    return (f'<section {_seccion_attrs(s, "s")}><div class="wrap gal" '
            f'style="grid-template-columns:repeat({s["columnas"]},1fr)">{imgs}</div></section>')


def b_imagen_ancha(s, ctx=None):
    return f'<section {_seccion_attrs(s, "s")}><div class="wrap">{_img(s["imagen"])}</div></section>'


def b_cabecera(s, ctx=None):
    color = f' style="color:{s["eyebrow_color"]}"' if s.get("eyebrow_color") else ""
    return (f'<section class="page-h"><div class="wrap"><span class="eyebrow"{color}>{e(s["eyebrow"])}</span>\n'
            f'  <h1>{e(s["titulo"])}</h1></div></section>')


def b_tres_tarjetas(s, ctx=None):
    tarjetas = []
    for tj in s["tarjetas"]:
        if tj.get("lista"):
            cuerpo = '<ul class="chk" style="color:var(--s)">' + "".join(f"<li>{t(x)}</li>" for x in tj["lista"]) + "</ul>"
        else:
            cuerpo = f'<p>{t(tj["parrafo"])}</p>'
        tarjetas.append(f'<div class="card"><h2 style="font-size:20px;font-weight:600">{t(tj["titulo"])}</h2>{cuerpo}</div>')
    return f'<section class="s"><div class="wrap grid g3">{"".join(tarjetas)}</div></section>'


def b_faqs(s, ctx=None):
    lista = [(i["pregunta"], i["respuesta"]) for i in s["items"]]
    return faqs(lista, s["titulo"], s.get("subtitulo", ""))


def b_cta(s, ctx=None):
    return cta(s["titulo"], s["texto"])


def b_resenas(s, ctx=None):
    return resenas()


def b_relacionados(s, ctx=None):
    """Enlaces internos a otros registros publicados (servicios, ciudades, proyectos o artículos)."""
    ctx = ctx or {}
    tarjetas = "".join(
        f'<a class="card serv" href="{ctx[i]["ruta"]}"><h3>{e(ctx[i]["h1"])}</h3><p>{e(ctx[i]["resumen"])}</p></a>'
        for i in s["ids"] if i in ctx)
    return (f'<section class="s"><div class="wrap"><div class="center"><span class="eyebrow">{e(s.get("eyebrow", "Related"))}</span>'
            f'<h2>{e(s["titulo"])}</h2></div><div class="grid g3" style="margin-top:34px">{tarjetas}</div></div></section>')


def b_texto(s, ctx=None):
    """Texto de artículo o de página: título opcional y párrafos."""
    titulo = f'<h2>{e(s["titulo"])}</h2>' if s.get("titulo") else ""
    parrafos = "".join(f"<p>{e(p)}</p>" for p in s["parrafos"])
    return f'<section class="s"><div class="wrap" style="max-width:860px">{titulo}{parrafos}</div></section>'


BLOQUES = {
    "hero": b_hero, "beneficios": b_beneficios, "texto_imagen": b_texto_imagen, "galeria": b_galeria,
    "imagen_ancha": b_imagen_ancha, "cabecera": b_cabecera, "tres_tarjetas": b_tres_tarjetas,
    "faqs": b_faqs, "cta": b_cta, "resenas": b_resenas,
    "relacionados": b_relacionados, "texto": b_texto,
}

# Campos obligatorios por tipo de sección (los valida contenido.py antes de construir).
CAMPOS_SECCION = {
    "hero": ["mascota", "titulo", "subtitulo"], "beneficios": ["eyebrow", "titulo", "items"],
    "texto_imagen": ["imagen", "eyebrow", "titulo"], "galeria": ["imagenes", "columnas"],
    "imagen_ancha": ["imagen"], "cabecera": ["eyebrow", "titulo"], "tres_tarjetas": ["tarjetas"],
    "faqs": ["titulo", "items"], "cta": ["titulo", "texto"], "resenas": [],
    "relacionados": ["titulo", "ids"], "texto": ["parrafos"],
}


def renderizar(secciones, ctx=None):
    """Une las secciones de un registro en el HTML del cuerpo de la página."""
    partes = []
    for s in secciones:
        if s["tipo"] not in BLOQUES:
            raise ValueError(f"tipo de sección desconocido: {s['tipo']}")
        partes.append(BLOQUES[s["tipo"]](s, ctx))
    return "".join(partes)
