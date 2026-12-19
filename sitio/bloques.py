"""Bloques de contenido: convierten una sección de datos (JSON) en HTML.

Cada tipo de sección de contenido/*.json tiene una función aquí. Los bloques que ya
existían en componentes.py se reutilizan tal cual. Para añadir un tipo nuevo, escribe
su función y regístrala en BLOQUES.
"""
import html

from .config import IMG
from .estadisticas import html_indicadores
from .reputacion import html_reputacion, html_reconocimientos
from .componentes import ic
from .componentes import e, hero, beneficios, faqs, cta, resenas, mascota_attrs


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


def _srcset_galeria(i, columnas):
    # Opcional (Fase 3.3): variantes más pequeñas para que el celular no descargue la foto completa.
    if not i.get("srcset"):
        return ""
    cand = ", ".join(f"{IMG}{a} {w}w" for a, w in i["srcset"])
    return f' srcset="{cand}" sizes="(max-width:860px) calc((100vw - 40px) / {columnas}), {round(1120 / columnas)}px"'


def b_galeria(s, ctx=None):
    imgs = "".join(f'<img src="{IMG}{i["archivo"]}"{_srcset_galeria(i, s["columnas"])} alt="{e(i["alt"])}" loading="{i.get("loading", "lazy")}"'
                   + (f' style="{e(i["estilo"])}"' if i.get("estilo") else "") + ">" for i in s["imagenes"])
    return (f'<section {_seccion_attrs(s, "s")}><div class="wrap gal" '
            f'style="grid-template-columns:repeat({s["columnas"]},1fr)">{imgs}</div></section>')


def b_imagen_ancha(s, ctx=None):
    # height:auto (Fase 3.3): al angostarse en el celular, la foto conserva su proporción en vez de deformarse.
    im = dict(s["imagen"])
    if "ancho" in im and "height:" not in im.get("estilo", ""):
        im["estilo"] = (im.get("estilo", "").rstrip(";") + ";height:auto").lstrip(";")
    return f'<section {_seccion_attrs(s, "s")}><div class="wrap">{_img(im)}</div></section>'


def b_cabecera(s, ctx=None):
    color = f' style="color:{s["eyebrow_color"]}"' if s.get("eyebrow_color") else ""
    sub = f'\n  <p class="lead">{e(s["subtitulo"])}</p>' if s.get("subtitulo") else ""
    return (f'<section class="page-h"><div class="wrap"><span class="eyebrow"{color}>{e(s["eyebrow"])}</span>\n'
            f'  <h1>{e(s["titulo"])}</h1>{sub}</div></section>')


# Script de revelado: una sola vez por página (solo hay una línea de tiempo por página).
# Sin JavaScript, o sin IntersectionObserver, todo el contenido queda visible.
_SCRIPT_REVELADO = ("<script>(function(){if(!('IntersectionObserver' in window))return;"
                    "document.documentElement.classList.add('js');"
                    "var io=new IntersectionObserver(function(es){es.forEach(function(en){"
                    "if(en.isIntersecting){en.target.classList.add('in');io.unobserve(en.target);}});},{threshold:0.15});"
                    "document.querySelectorAll('.tl-item').forEach(function(el){io.observe(el);});})();</script>")


def b_linea_tiempo(s, ctx=None):
    items = []
    for est in s["estaciones"]:
        parrafos = "".join(f"<p>{t(p)}</p>" for p in est["parrafos"])
        fotos = est.get("fotos", [])
        galeria = ""
        if fotos:
            cls = "tl-fotos dos" if len(fotos) > 1 else "tl-fotos"
            galeria = f'<div class="{cls}">' + "".join(f"<figure>{_img(dict(f, loading='lazy'))}</figure>" for f in fotos) + "</div>"
        items.append(f'<li class="tl-item"><span class="tl-num">{e(est["numero"])}</span>'
                     f'<div class="tl-body"><h2>{t(est["titulo"])}</h2>{parrafos}{galeria}</div></li>')
    return (f'<section {_seccion_attrs(s, "s tl-sec")}><div class="wrap">'
            f'<ol class="tl">{"".join(items)}</ol></div></section>{_SCRIPT_REVELADO}')


def b_valores(s, ctx=None):
    eyebrow = f'<span class="eyebrow">{e(s["eyebrow"])}</span>' if s.get("eyebrow") else ""
    cards = "".join(f'<div class="card val"><h3>{t(i["titulo"])}</h3><p>{t(i["texto"])}</p></div>' for i in s["items"])
    return (f'<section {_seccion_attrs(s, "s")}><div class="wrap">'
            f'<div class="center">{eyebrow}<h2>{e(s["titulo"])}</h2></div>'
            f'<div class="vals" style="margin-top:34px">{cards}</div></div></section>')


def b_citas(s, ctx=None):
    quotes = "".join(f"<blockquote class=\"quote\"><p>{t(q)}</p></blockquote>" for q in s["items"])
    masc = ""
    if s.get("mascota"):
        m = s["mascota"]
        masc = f'<img class="citas-masc" src="{IMG}mascota-{m}-480.webp" {mascota_attrs(m, 180)} alt="" loading="lazy">'
    return (f'<section {_seccion_attrs(s, "s alt")}><div class="wrap citas">{masc}<div>{quotes}'
            f'<p class="firma">{t(s["firma"])}</p></div></div></section>')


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
    """Reseñas verificadas. Con 'servicio' muestra solo las de ese servicio; con 'ids', las elegidas.
    Si no hay ninguna que corresponda, la sección no se genera."""
    if s.get("servicio") or s.get("ids"):
        return resenas(s.get("titulo", "What our clients are saying"), ids=s.get("ids"),
                       servicio=s.get("servicio"), eyebrow=s.get("eyebrow", "Reviews"), con_calificacion=False)
    return resenas()


def b_reputacion(s, ctx=None):
    return html_reputacion(s["titulo"], s.get("subtitulo", ""), s.get("texto", ""), s.get("eyebrow", "Reputation"))


def b_reconocimientos(s, ctx=None):
    return html_reconocimientos(s["titulo"], s.get("eyebrow", "Recognition"), s.get("subtitulo", ""))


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


def b_estadisticas(s, ctx=None):
    """Indicadores públicos. Si ninguno es publicable, la sección no se genera."""
    compacta = bool(s.get("compacta"))
    cuerpo = html_indicadores(compacta=compacta)
    if not cuerpo:
        return ""
    eyebrow = f'<span class="eyebrow">{e(s["eyebrow"])}</span>' if s.get("eyebrow") else ""
    sub = f'<p class="lead">{e(s["subtitulo"])}</p>' if s.get("subtitulo") else ""
    texto = f'<p class="lead">{e(s["texto"])}</p>' if s.get("texto") else ""
    clase = "s alt" if compacta else "s stats-sec"
    return (f'<section class="{clase}"><div class="wrap"><div class="center">{eyebrow}'
            f'<h2>{e(s["titulo"])}</h2>{sub}{texto}</div>'
            f'<div style="margin-top:40px">{cuerpo}</div></div></section>')


def b_capacidad(s, ctx=None):
    """Capacidad profesional: párrafos, cuatro fortalezas y, cuando existan, fotos reales."""
    eyebrow = f'<span class="eyebrow">{e(s["eyebrow"])}</span>' if s.get("eyebrow") else ""
    parrafos = "".join(f"<p>{t(p)}</p>" for p in s["parrafos"])
    tarjetas = "".join(f'<div class="card cap"><span class="cap-ic">{ic(f["icono"])}</span>'
                       f'<h3>{t(f["titulo"])}</h3></div>' for f in s["fortalezas"])
    fotos = s.get("fotos", [])
    galeria = ""
    if fotos:
        cls = "tl-fotos dos" if len(fotos) > 1 else "tl-fotos"
        galeria = (f'<div class="{cls}" style="margin-top:40px">'
                   + "".join(f"<figure>{_img(dict(f, loading='lazy'))}</figure>" for f in fotos) + "</div>")
    return (f'<section {_seccion_attrs(s, "s")}><div class="wrap">'
            f'<div class="center">{eyebrow}<h2>{t(s["titulo"])}</h2></div>'
            f'<div class="cap-txt">{parrafos}</div>'
            f'<div class="cap-grid">{tarjetas}</div>{galeria}</div></section>')


BLOQUES = {
    "hero": b_hero, "beneficios": b_beneficios, "texto_imagen": b_texto_imagen, "galeria": b_galeria,
    "imagen_ancha": b_imagen_ancha, "cabecera": b_cabecera, "tres_tarjetas": b_tres_tarjetas,
    "faqs": b_faqs, "cta": b_cta, "resenas": b_resenas,
    "relacionados": b_relacionados, "texto": b_texto,
    "linea_tiempo": b_linea_tiempo, "valores": b_valores, "citas": b_citas,
    "estadisticas": b_estadisticas, "capacidad": b_capacidad,
    "reputacion": b_reputacion, "reconocimientos": b_reconocimientos,
}

# Campos obligatorios por tipo de sección (los valida contenido.py antes de construir).
CAMPOS_SECCION = {
    "hero": ["mascota", "titulo", "subtitulo"], "beneficios": ["eyebrow", "titulo", "items"],
    "texto_imagen": ["imagen", "eyebrow", "titulo"], "galeria": ["imagenes", "columnas"],
    "imagen_ancha": ["imagen"], "cabecera": ["eyebrow", "titulo"], "tres_tarjetas": ["tarjetas"],
    "faqs": ["titulo", "items"], "cta": ["titulo", "texto"], "resenas": [],
    "linea_tiempo": ["estaciones"], "valores": ["titulo", "items"], "citas": ["items", "firma"],
    "relacionados": ["titulo", "ids"], "texto": ["parrafos"],
    "estadisticas": [], "capacidad": ["titulo", "parrafos", "fortalezas"],
    "reputacion": ["titulo"], "reconocimientos": ["titulo"],
}


def renderizar(secciones, ctx=None):
    """Une las secciones de un registro en el HTML del cuerpo de la página."""
    partes = []
    for s in secciones:
        if s["tipo"] not in BLOQUES:
            raise ValueError(f"tipo de sección desconocido: {s['tipo']}")
        partes.append(BLOQUES[s["tipo"]](s, ctx))
    return "".join(partes)
