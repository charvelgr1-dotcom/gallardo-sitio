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
    """Estimate CTA. El texto del botón es configurable; el destino siempre es /get-an-estimate/."""
    if s.get("boton"):
        return cta(s["titulo"], s["texto"], s["boton"])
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
    """Enlaces internos a otros registros publicados (servicios, ciudades, proyectos o artículos).
    Si ninguno está publicado, la sección no se genera (Fase 3.4.2: nada de bloques vacíos)."""
    ctx = ctx or {}
    tarjetas = "".join(
        f'<a class="card serv" href="{ctx[i]["ruta"]}/"><h3>{e(ctx[i]["h1"])}</h3><p>{e(ctx[i]["resumen"])}</p></a>'
        for i in s["ids"] if i in ctx)
    if not tarjetas:
        return ""
    return (f'<section class="s"><div class="wrap"><div class="center"><span class="eyebrow">{e(s.get("eyebrow", "Related"))}</span>'
            f'<h2>{e(s["titulo"])}</h2></div><div class="grid g3" style="margin-top:34px">{tarjetas}</div></div></section>')


# ---- Bloques de páginas de servicio (Fase 3.4.2) ----
# Todos son opcionales y configurables desde el JSON de cada servicio. Si no tienen contenido real,
# devuelven "" y la sección no aparece. Los enlaces solo apuntan a páginas publicadas.

def _encabezado(s, eyebrow_defecto):
    eyebrow = s.get("eyebrow", eyebrow_defecto)
    eb = f'<span class="eyebrow">{e(eyebrow)}</span>' if eyebrow else ""
    sub = f'<p class="lead">{e(s["subtitulo"])}</p>' if s.get("subtitulo") else ""
    return f'<div class="center">{eb}<h2>{e(s["titulo"])}</h2>{sub}</div>'


def _columnas(n, maximo=3):
    return {1: "grid rev-1", 2: "grid g2"}.get(n, "grid g4" if maximo == 4 and n >= 4 else "grid g3")


def _sitio(ctx):
    return (ctx or {}).get("_sitio") or {"catalogo": {}, "zonas": {"condados": {}, "comunidades": {}}, "publicados": []}


def b_incluye(s, ctx=None):
    """What's Included: lista de lo que incluye el servicio (texto) o tarjetas con título y texto."""
    items = [i for i in s.get("items", []) if i]
    if not items:
        return ""
    if all(isinstance(i, str) for i in items):
        cuerpo = ('<ul class="chk incluye">' + "".join(f"<li>{t(i)}</li>" for i in items) + "</ul>")
        enc = _encabezado(s, "What's included")
        return (f'<section {_seccion_attrs(s, "s")}><div class="wrap" style="max-width:860px">{enc}'
                f'<div style="margin-top:30px">{cuerpo}</div></div></section>')
    tarjetas = "".join(f'<div class="card"><h3>{t(i["titulo"])}</h3><p>{t(i["texto"])}</p></div>' for i in items)
    enc = _encabezado(s, "What's included")
    return (f'<section {_seccion_attrs(s, "s")}><div class="wrap">{enc}'
            f'<div class="{_columnas(len(items), 4)}" style="margin-top:34px">{tarjetas}</div></div></section>')


def b_opciones(s, ctx=None):
    """Service Options: frecuencias, materiales o niveles de servicio."""
    items = [i for i in s.get("items", []) if i and i.get("titulo")]
    if not items:
        return ""
    tarjetas = []
    for i in items:
        texto = f'<p>{t(i["texto"])}</p>' if i.get("texto") else ""
        lista = ('<ul class="chk" style="color:var(--s);margin-top:12px">' + "".join(f"<li>{t(x)}</li>" for x in i["lista"]) + "</ul>"
                 if i.get("lista") else "")
        tarjetas.append(f'<div class="card"><h3>{t(i["titulo"])}</h3>{texto}{lista}</div>')
    return (f'<section {_seccion_attrs(s, "s alt")}><div class="wrap">{_encabezado(s, "Options")}'
            f'<div class="{_columnas(len(items))}" style="margin-top:34px">{"".join(tarjetas)}</div></div></section>')


def b_proceso(s, ctx=None):
    """How It Works: pasos numerados del proceso real."""
    pasos = [p for p in s.get("pasos", []) if p and p.get("titulo")]
    if not pasos:
        return ""
    items = "".join(f'<li class="card"><span class="paso-num" aria-hidden="true">{n}</span><h3>{t(p["titulo"])}</h3>'
                    + (f'<p>{t(p["texto"])}</p>' if p.get("texto") else "") + "</li>"
                    for n, p in enumerate(pasos, 1))
    return (f'<section {_seccion_attrs(s, "s")}><div class="wrap">{_encabezado(s, "How it works")}'
            f'<ol class="{_columnas(len(pasos), 4)} pasos">{items}</ol></div></section>')


def b_antes_despues(s, ctx=None):
    """Before & After: pares de fotos reales revisadas por privacidad."""
    etiquetas = s.get("etiquetas", ["Before", "After"])
    pares = [p for p in s.get("pares", []) if p.get("antes") and p.get("despues")]
    if not pares:
        return ""
    bloques = []
    for p in pares:
        figs = "".join(f'<figure>{_img(dict(p[k], loading="lazy"))}<figcaption>{e(et)}</figcaption></figure>'
                       for k, et in (("antes", etiquetas[0]), ("despues", etiquetas[1])))
        pie = f'<p class="ad-pie">{t(p["pie"])}</p>' if p.get("pie") else ""
        bloques.append(f'<div class="ad-item"><div class="ad-par">{figs}</div>{pie}</div>')
    return (f'<section {_seccion_attrs(s, "s alt")}><div class="wrap" style="max-width:980px">{_encabezado(s, "Before & after")}'
            f'<div class="ad-lista">{"".join(bloques)}</div></div></section>')


def _tarjeta_proyecto(r, sitio):
    from .proyectos import ficha
    f = ficha(r, sitio["catalogo"], sitio["zonas"])
    lugar = ", ".join(x for x in (f["ciudad"], f["estado"]) if x)
    detalle = " · ".join(x for x in (lugar, f["subservicio"] or f["servicio"]) if x)
    return (f'<a class="card serv proy" href="{r["ruta"]}/"><span class="eyebrow">Project</span>'
            f'<h3>{e(r["h1"])}</h3><p>{e(detalle)}</p></a>')


def b_proyectos_relacionados(s, ctx=None):
    """Related Projects: proyectos publicados del servicio de la página (o los ids indicados)."""
    from .proyectos import proyectos_de_servicio, servicio_de_pagina
    sitio, actual = _sitio(ctx), (ctx or {}).get("_actual") or {}
    if s.get("ids"):
        por_id = {r["id"]: r for r in sitio["publicados"] if r.get("tipo") == "proyecto"}
        lista = [por_id[i] for i in s["ids"] if i in por_id]
    else:
        sid = s.get("servicio") or servicio_de_pagina(actual, sitio["catalogo"]) or (actual.get("proyecto") or {}).get("servicio")
        lista = proyectos_de_servicio(sid, sitio["publicados"]) if sid else []
    lista = [r for r in lista if r.get("id") != actual.get("id")][: s.get("limite", 3)]
    if not lista:
        return ""
    tarjetas = "".join(_tarjeta_proyecto(r, sitio) for r in lista)
    return (f'<section {_seccion_attrs(s, "s")}><div class="wrap">{_encabezado(s, "Our work")}'
            f'<div class="{_columnas(len(lista))}" style="margin-top:34px">{tarjetas}</div></div></section>')


def b_servicios_relacionados(s, ctx=None):
    """Related Services: solo servicios con página publicada; los futuros no se enlazan."""
    from .proyectos import ruta_servicio
    sitio, actual = _sitio(ctx), (ctx or {}).get("_actual") or {}
    por_ruta = {r["ruta"]: r for r in sitio["publicados"]}
    tarjetas = []
    for sid in s.get("servicios", []):
        ruta = ruta_servicio(sid, sitio["catalogo"], sitio["publicados"])
        if not ruta or ruta == actual.get("ruta"):
            continue
        r = por_ruta[ruta]
        tarjetas.append(f'<a class="card serv" href="{ruta}/"><h3>{e(sitio["catalogo"][sid]["nombre"])}</h3><p>{e(r["resumen"])}</p></a>')
    if not tarjetas:
        return ""
    return (f'<section {_seccion_attrs(s, "s")}><div class="wrap">{_encabezado(s, "Related services")}'
            f'<div class="{_columnas(len(tarjetas))}" style="margin-top:34px">{"".join(tarjetas)}</div></div></section>')


def b_zonas(s, ctx=None):
    """Service Areas: condados y comunidades autorizadas (sin direcciones). Una comunidad con un proyecto
    publicado enlaza a ese proyecto; no existen páginas por ciudad."""
    from .proyectos import proyectos_publicados
    sitio = _sitio(ctx)
    zonas = sitio["zonas"]
    condados = list(zonas["condados"].values())
    if not condados:
        return ""
    area = "Serving " + " & ".join(f'{c["nombre"]}, {c["estado"]}' for c in condados)
    comunidades = [c for c in zonas["comunidades"].values() if c.get("autorizada") is True]
    if s.get("comunidades"):
        por_id = {c["id"]: c for c in comunidades}
        comunidades = [por_id[i] for i in s["comunidades"] if i in por_id]
    lista = ""
    if comunidades and s.get("mostrar_comunidades", True):
        proyecto_en = {}
        for r in sorted(proyectos_publicados(sitio["publicados"]), key=lambda r: str(r["proyecto"]["fecha"])):
            proyecto_en[r["proyecto"]["ciudad"]] = r
        estado = {c["id"]: c["estado"] for c in condados}
        items = []
        for c in comunidades:
            nombre = f'{c["nombre"]}, {estado.get(c["condado"], "")}'.rstrip(", ")
            r = proyecto_en.get(c["id"])
            items.append(f'<li><a href="{r["ruta"]}/" aria-label="{e(nombre)}: {e(r["h1"])}">{e(nombre)}</a></li>' if r
                         else f"<li>{e(nombre)}</li>")
        lista = f'<ul class="zonas-lista">{"".join(items)}</ul>'
    texto = f'<p class="lead">{e(s["texto"])}</p>' if s.get("texto") else ""
    return (f'<section {_seccion_attrs(s, "s alt")}><div class="wrap"><div class="center">'
            f'<span class="eyebrow">{e(s.get("eyebrow", "Service area"))}</span><h2>{e(s.get("titulo", area))}</h2>'
            f'{texto}<p class="zonas-area">{e(area)}</p>{lista}</div></div></section>')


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
    # Fase 3.4.2: bloques de servicio
    "incluye": b_incluye, "opciones": b_opciones, "proceso": b_proceso, "antes_despues": b_antes_despues,
    "proyectos_relacionados": b_proyectos_relacionados, "servicios_relacionados": b_servicios_relacionados,
    "zonas": b_zonas,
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
    "incluye": ["titulo", "items"], "opciones": ["titulo", "items"], "proceso": ["titulo", "pasos"],
    "antes_despues": ["titulo", "pares"], "proyectos_relacionados": ["titulo"],
    "servicios_relacionados": ["titulo", "servicios"], "zonas": [],
}


def renderizar(secciones, ctx=None):
    """Une las secciones de un registro en el HTML del cuerpo de la página."""
    partes = []
    for s in secciones:
        if s["tipo"] not in BLOQUES:
            raise ValueError(f"tipo de sección desconocido: {s['tipo']}")
        partes.append(BLOQUES[s["tipo"]](s, ctx))
    return "".join(partes)
