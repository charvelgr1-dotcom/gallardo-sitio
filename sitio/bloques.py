"""Bloques de contenido: convierten una sección de datos (JSON) en HTML.

Cada tipo de sección de contenido/*.json tiene una función aquí. Los bloques que ya
existían en componentes.py se reutilizan tal cual. Para añadir un tipo nuevo, escribe
su función y regístrala en BLOQUES.
"""
import html

from . import cobertura, galeria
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
    partes = [f'src="{IMG}{im["archivo"]}"']
    if im.get("srcset"):
        # Fase 3.4.3-D (opcional): versiones por ancho, p. ej. [["foto-300.webp", 300], ["foto.webp", 600]].
        partes.append('srcset="' + ", ".join(f"{IMG}{a} {w}w" for a, w in im["srcset"]) + '"')
        partes.append(f'sizes="{e(im.get("sizes", "(max-width:860px) calc(100vw - 40px), 560px"))}"')
    partes.append(f'alt="{e(im["alt"])}"')
    if "ancho" in im:
        partes += [f'width="{im["ancho"]}"', f'height="{im["alto"]}"']
    if "loading" in im:
        partes.append(f'loading="{im["loading"]}"')
    if "estilo" in im:
        partes.append(f'style="{e(im["estilo"])}"')
    return "<img " + " ".join(partes) + ">"


def _seccion_attrs(s, clase_defecto):
    clase = s.get("clase", clase_defecto)
    # Fase 3.4.3-B (opcional): "tono" de temporada (primavera/otono) y "id" para anclas internas.
    if s.get("tono"):
        clase += f' tono-{s["tono"]}'
    estilo = f' style="{e(s["estilo"])}"' if s.get("estilo") else ""
    ident = f' id="{e(s["id"])}"' if s.get("id") else ""
    return f'class="{clase}"{ident}{estilo}'


def b_hero(s, ctx=None):
    # texto e indicadores son opcionales (Fase 3.4.3-A): sin ellos el hero queda igual que antes.
    return hero(s["mascota"], s["titulo"], s["subtitulo"], texto=s.get("texto"), indicadores=s.get("indicadores"))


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
    # subsecciones (Fase 3.4.3-A, opcional): subtítulos H3 con su párrafo dentro del mismo bloque.
    subs = "".join(f'<h3>{t(x["titulo"])}</h3>' + "".join(f"<p>{t(p)}</p>" for p in _parrafos(x.get("texto")))
                   for x in s.get("subsecciones", []))
    if subs:
        subs = f'<div class="subsec">{subs}</div>'
    bloque = (f'<div><span class="eyebrow">{t(s["eyebrow"])}</span><h2>{t(s["titulo"])}</h2>{parrafos}{subs}{lista}{boton}</div>')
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
        return cta(s["titulo"], s["texto"], s["boton"], ga=s.get("ga"))
    return cta(s["titulo"], s["texto"], ga=s.get("ga"))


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


# ---- Bloques de páginas de servicio (Fase 3.4.2, ampliados en 3.4.3-A) ----
# Todos son opcionales y configurables desde el JSON de cada servicio. Si no tienen contenido real,
# devuelven "" y la sección no aparece. Los enlaces solo apuntan a páginas publicadas.
# Las opciones agregadas en 3.4.3-A (intro, icono, insignia, destacado, cierre, boton, presentacion,
# imagen de proyecto, textos por condado) no cambian el HTML de quien no las usa.

def _parrafos(x):
    """Un texto puede ser una cadena o una lista de párrafos."""
    if not x:
        return []
    return [x] if isinstance(x, str) else list(x)


def _encabezado(s, eyebrow_defecto):
    eyebrow = s.get("eyebrow", eyebrow_defecto)
    eb = f'<span class="eyebrow">{e(eyebrow)}</span>' if eyebrow else ""
    sub = f'<p class="lead">{e(s["subtitulo"])}</p>' if s.get("subtitulo") else ""
    intro = "".join(f'<p class="lead">{e(p)}</p>' for p in _parrafos(s.get("intro")))
    return f'<div class="center">{eb}<h2>{e(s["titulo"])}</h2>{sub}{intro}</div>'


def _cierre(s):
    return f'<p class="cierre center">{t(s["cierre"])}</p>' if s.get("cierre") else ""


def _boton(s):
    """Botón opcional de una sección. Su href lo revisa revisar_publicacion (solo páginas publicadas)."""
    b = s.get("boton")
    if not b:
        return ""
    ga = f' data-ga-ubicacion="{e(b["ga"])}"' if b.get("ga") else ""
    return f'<p class="center sec-cta"><a class="btn" href="{e(b.get("href", "/get-an-estimate/"))}"{ga}>{e(b["texto"])}</a></p>'


def _columnas(n, maximo=3):
    # 4 columnas solo cuando las filas quedan completas (4 u 8); con 5, 6 o 7 se usan 3 para no dejar huecos.
    return {1: "grid rev-1", 2: "grid g2"}.get(n, "grid g4" if maximo == 4 and n in (4, 8) else "grid g3")


def _sitio(ctx):
    return (ctx or {}).get("_sitio") or {"catalogo": {}, "zonas": {"condados": {}, "comunidades": {}}, "publicados": []}


def _item_tarjeta(i, clase="card"):
    icono = f'<div class="ic" aria-hidden="true">{ic(i["icono"])}</div>' if i.get("icono") else ""
    ps = _parrafos(i.get("texto"))
    texto = "".join(f"<p>{t(p)}</p>" for p in ps)
    if len(ps) > 1 and clase == "card":
        clase = "card mp"
    return f'<div class="{clase}">{icono}<h3>{t(i["titulo"])}</h3>{texto}</div>'


def b_incluye(s, ctx=None):
    """What's Included: lista de lo que incluye el servicio (texto) o tarjetas con título, texto e icono.
    presentacion "lista": los elementos se muestran en dos columnas sin tarjetas (guías, indicaciones)."""
    items = [i for i in s.get("items", []) if i]
    if not items:
        return ""
    enc = _encabezado(s, "What's included")
    if all(isinstance(i, str) for i in items):
        cuerpo = ('<ul class="chk incluye">' + "".join(f"<li>{t(i)}</li>" for i in items) + "</ul>")
        return (f'<section {_seccion_attrs(s, "s")}><div class="wrap" style="max-width:860px">{enc}'
                f'<div style="margin-top:30px">{cuerpo}</div>{_cierre(s)}{_boton(s)}</div></section>')
    if s.get("presentacion") == "lista":
        cuerpo = "".join(_item_tarjeta(i, "guia") for i in items)
        return (f'<section {_seccion_attrs(s, "s")}><div class="wrap">{enc}'
                f'<div class="guias">{cuerpo}</div>{_cierre(s)}{_boton(s)}</div></section>')
    tarjetas = "".join(_item_tarjeta(i) for i in items)
    return (f'<section {_seccion_attrs(s, "s")}><div class="wrap">{enc}'
            f'<div class="{_columnas(len(items), 4)}" style="margin-top:34px">{tarjetas}</div>{_cierre(s)}{_boton(s)}</div></section>')


def b_opciones(s, ctx=None):
    """Service Options: frecuencias, materiales o niveles de servicio. Una opción puede llevar
    'insignia' (por ejemplo, Recommended) y 'destacado': true para resaltarla con sobriedad."""
    items = [i for i in s.get("items", []) if i and i.get("titulo")]
    if not items:
        return ""
    tarjetas = []
    for i in items:
        insignia = f'<span class="insignia">{e(i["insignia"])}</span>' if i.get("insignia") else ""
        ps = _parrafos(i.get("texto"))
        texto = "".join(f"<p>{t(p)}</p>" for p in ps)
        lista = ('<ul class="chk" style="color:var(--s);margin-top:12px">' + "".join(f"<li>{t(x)}</li>" for x in i["lista"]) + "</ul>"
                 if i.get("lista") else "")
        clase = ("card destacada" if i.get("destacado") else "card") + (" mp" if len(ps) > 1 else "")
        icono = f'<div class="ic" aria-hidden="true">{ic(i["icono"])}</div>' if i.get("icono") else ""
        tarjetas.append(f'<div class="{clase}">{icono}{insignia}<h3>{t(i["titulo"])}</h3>{texto}{lista}</div>')
    return (f'<section {_seccion_attrs(s, "s alt")}><div class="wrap">{_encabezado(s, "Options")}'
            f'<div class="{_columnas(len(items))}" style="margin-top:34px">{"".join(tarjetas)}</div>{_cierre(s)}</div></section>')


def b_proceso(s, ctx=None):
    """How It Works: pasos numerados del proceso real, con botón opcional al final."""
    pasos = [p for p in s.get("pasos", []) if p and p.get("titulo")]
    if not pasos:
        return ""
    # "etiqueta" (Fase 3.4.3-B, opcional): texto corto sobre el título, por ejemplo "Visit 1".
    items = "".join(f'<li class="card"><span class="paso-num" aria-hidden="true">{n}</span>'
                    + (f'<span class="eyebrow">{e(p["etiqueta"])}</span>' if p.get("etiqueta") else "")
                    + f'<h3>{t(p["titulo"])}</h3>'
                    + "".join(f"<p>{t(x)}</p>" for x in _parrafos(p.get("texto"))) + "</li>"
                    for n, p in enumerate(pasos, 1))
    # "notas" (Fase 3.4.3-C, opcional): tarjetas con políticas del proceso (H3 + texto o lista) bajo los pasos.
    notas = [n for n in s.get("notas", []) if n and n.get("titulo")]
    notas_html = (f'<div class="{_columnas(len(notas))} notas">' + "".join(_panel(n, "card nota") for n in notas) + "</div>") if notas else ""
    return (f'<section {_seccion_attrs(s, "s")}><div class="wrap">{_encabezado(s, "How it works")}'
            f'<ol class="{_columnas(len(pasos), 4)} pasos">{items}</ol>{notas_html}{_cierre(s)}{_boton(s)}</div></section>')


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


def _imagen_proyecto(r):
    """Primera foto real del proyecto: sus fotos aprobadas o, si no tiene, la primera imagen de su página."""
    fotos = (r.get("proyecto") or {}).get("fotos") or []
    if fotos:
        return fotos[0]
    for sec in r.get("secciones", []):
        if isinstance(sec.get("imagen"), dict) and sec["imagen"].get("archivo"):
            return sec["imagen"]
    return None


def _tarjeta_proyecto(r, sitio, s=None):
    from .proyectos import ficha
    s = s or {}
    f = ficha(r, sitio["catalogo"], sitio["zonas"])
    lugar = ", ".join(x for x in (f["ciudad"], f["estado"]) if x)
    detalle = " · ".join(x for x in (lugar, f["subservicio"] or f["servicio"]) if x)
    img = ""
    if s.get("con_imagen"):
        im = _imagen_proyecto(r)
        if im and im.get("ancho"):
            img = (f'<img class="proy-img" src="{IMG}{im["archivo"]}" alt="{e(im["alt"])}" width="{im["ancho"]}" '
                   f'height="{im["alto"]}" loading="lazy">')
    boton = f'<span class="proy-ver" aria-hidden="true">{e(s["boton"])} →</span>' if s.get("boton") else ""
    return (f'<a class="card serv proy" href="{r["ruta"]}/">{img}<div class="proy-cuerpo"><span class="eyebrow">Project</span>'
            f'<h3>{e(r["h1"])}</h3><p>{e(detalle)}</p>{boton}</div></a>')


def b_proyectos_relacionados(s, ctx=None):
    """Related Projects: proyectos publicados del servicio de la página (o los ids indicados).
    Con un solo proyecto y con_imagen, la tarjeta se muestra horizontal y centrada (se ve intencional)."""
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
    tarjetas = "".join(_tarjeta_proyecto(r, sitio, s) for r in lista)
    cuadricula = "proy-uno" if len(lista) == 1 and s.get("con_imagen") else _columnas(len(lista))
    return (f'<section {_seccion_attrs(s, "s")}><div class="wrap">{_encabezado(s, "Our work")}'
            f'<div class="{cuadricula}" style="margin-top:34px">{tarjetas}</div></div></section>')


def b_servicios_relacionados(s, ctx=None):
    """Related Services: solo servicios con página publicada; los futuros no se enlazan.
    Cada servicio puede ser un id del catálogo o {id, titulo, texto} para un texto propio de esta página."""
    from .proyectos import ruta_servicio
    sitio, actual = _sitio(ctx), (ctx or {}).get("_actual") or {}
    por_ruta = {r["ruta"]: r for r in sitio["publicados"]}
    tarjetas = []
    for x in s.get("servicios", []):
        item = x if isinstance(x, dict) else {"id": x}
        if item.get("ruta"):
            # Página publicada que no es un servicio (About Us, Get an Estimate), Fase 3.4.3-D.
            # /get-an-estimate es una página fija del sitio (plantilla propia), siempre publicada.
            if (item["ruta"] in por_ruta or item["ruta"] == "/get-an-estimate") and item["ruta"] != actual.get("ruta"):
                tarjetas.append(f'<a class="card serv" href="{item["ruta"]}/"><h3>{e(item["titulo"])}</h3><p>{e(item["texto"])}</p></a>')
            continue
        sid = item["id"]
        ruta = ruta_servicio(sid, sitio["catalogo"], sitio["publicados"])
        if not ruta or ruta == actual.get("ruta"):
            continue
        titulo = item.get("titulo") or sitio["catalogo"][sid]["nombre"]
        # Texto: el propio de esta sección, el de la tarjeta del catálogo o, si no hay, la descripción de la página.
        texto = item.get("texto") or sitio["catalogo"][sid].get("tarjeta") or por_ruta[ruta]["resumen"]
        tarjetas.append(f'<a class="card serv" href="{ruta}/"><h3>{e(titulo)}</h3><p>{e(texto)}</p></a>')
    if not tarjetas:
        return ""
    return (f'<section {_seccion_attrs(s, "s")}><div class="wrap">{_encabezado(s, "Related services")}'
            f'<div class="{_columnas(len(tarjetas))}" style="margin-top:34px">{"".join(tarjetas)}</div></div></section>')


def _nombre_comunidad(c):
    """Nombre de la comunidad; con enlace solo si existe su página (Fase 3.7)."""
    if c.get("pagina"):
        return f'<a href="/{e(c["pagina"])}/">{e(c["nombre"])}</a>'
    return e(c["nombre"])


def _ver_zonas(sitio):
    """Enlace a Service Areas, solo si la página está publicada (Fase 3.7)."""
    if not any(r.get("ruta") == cobertura.RUTA for r in sitio.get("publicados", [])):
        return ""
    return f'<p class="center ver-zonas"><a href="{cobertura.RUTA}/">See our service area map</a></p>'


def b_zonas(s, ctx=None):
    """Service Areas: condados y comunidades autorizadas (sin direcciones). Solo enlazan las que tienen página.
    - Por defecto: lista de comunidades; una con proyecto publicado enlaza a ese proyecto.
    - Con "condados" (Fase 3.4.3-A): un H3 por condado y su texto; "{comunidades}" se reemplaza por los
      nombres autorizados indicados, en ese orden."""
    from .proyectos import proyectos_publicados
    sitio = _sitio(ctx)
    zonas = sitio["zonas"]
    condados = list(zonas["condados"].values())
    if not condados:
        return ""
    area = "Serving " + " & ".join(f'{c["nombre"]}, {c["estado"]}' for c in condados)
    autorizadas = {c["id"]: c for c in zonas["comunidades"].values() if c.get("autorizada") is True}
    if s.get("condados"):
        bloques = []
        for cfg in s["condados"]:
            cond = zonas["condados"].get(cfg["id"])
            if not cond:
                continue
            nombres = [_nombre_comunidad(autorizadas[i]) for i in cfg.get("comunidades", [])
                       if i in autorizadas and autorizadas[i]["condado"] == cfg["id"]]
            union = ", ".join(nombres)
            if cfg.get("y_final") and len(nombres) > 1:  # Fase 3.4.3-B: "A, B, and C"
                union = ", ".join(nombres[:-1]) + ", and " + nombres[-1]
            texto = e(cfg["texto"]).replace("{comunidades}", union)
            bloques.append(f'<div class="zona"><h3>{e(cfg.get("titulo") or cond["nombre"] + ", " + cond["estado_nombre"])}</h3>'
                           f'<p>{texto}</p></div>')
        if not bloques:
            return ""
        return (f'<section {_seccion_attrs(s, "s alt")}><div class="wrap">{_encabezado(s, "Service area")}'
                f'<div class="zonas-condados">{"".join(bloques)}</div>{_cierre(s)}{_ver_zonas(sitio)}</div></section>')
    comunidades = list(autorizadas.values())
    if s.get("comunidades"):
        comunidades = [autorizadas[i] for i in s["comunidades"] if i in autorizadas]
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


def b_accesos(s, ctx=None):
    """Accesos rápidos a secciones de la misma página (anclas #id). Sin desplazamiento suave global:
    el navegador salta directo. revisar_publicacion comprueba que cada ancla exista en la página."""
    items = [i for i in s.get("items", []) if i.get("texto") and str(i.get("href", "")).startswith("#")]
    if not items:
        return ""
    enlaces = "".join(
        f'<li><a class="acceso{" tono-" + e(i["tono"]) if i.get("tono") else ""}" href="{e(i["href"])}">'
        + (f'<span class="ic" aria-hidden="true">{ic(i["icono"])}</span>' if i.get("icono") else "")
        + f'<span>{e(i["texto"])}</span></a></li>' for i in items)
    etiqueta = e(s.get("etiqueta", "Jump to a section"))
    # "titulo" e "intro" (Fase 3.4.3-C, opcionales): encabezado H2 sobre los accesos; sin ellos, igual que antes.
    enc = ""
    if s.get("titulo"):
        enc = f'<h2>{e(s["titulo"])}</h2>' + "".join(f'<p class="lead">{e(p)}</p>' for p in _parrafos(s.get("intro")))
        enc = f'<div class="center accesos-enc">{enc}</div>'
    clase = "accesos con-titulo" if enc else "accesos"
    return (f'<nav class="{clase}" aria-label="{etiqueta}"><div class="wrap">{enc}<ul>{enlaces}</ul></div></nav>')


def b_texto(s, ctx=None):
    """Texto de artículo o de página: título opcional y párrafos.
    Con 'icono' (Fase 3.4.3-A) se muestra como aviso destacado y centrado, con eyebrow opcional."""
    titulo = f'<h2>{e(s["titulo"])}</h2>' if s.get("titulo") else ""
    parrafos = "".join(f"<p>{e(p)}</p>" for p in s["parrafos"])
    if s.get("icono"):
        eb = f'<span class="eyebrow">{e(s["eyebrow"])}</span>' if s.get("eyebrow") else ""
        return (f'<section {_seccion_attrs(s, "s")}><div class="wrap"><div class="card aviso">'
                f'<div class="ic" aria-hidden="true">{ic(s["icono"])}</div><div>{eb}{titulo}{parrafos}</div></div></div></section>')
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


# ---- Fase 3.4.3-C: secciones de servicio con subtemas, tablas comparativas y diagramas ----

def _lista(items, clase="chk"):
    items = [x for x in (items or []) if x]
    return (f'<ul class="{clase}">' + "".join(f"<li>{t(x)}</li>" for x in items) + "</ul>") if items else ""


def _muestras(colores):
    """Puntos de color decorativos que orientan sobre el tono de un material (no son fotos de producto)."""
    if not colores:
        return ""
    return '<span class="muestras" aria-hidden="true">' + "".join(f'<i style="background:{e(c)}"></i>' for c in colores) + "</span>"


# Diagramas sencillos (SVG en línea, decorativos) para distinguir resultados de remoción.
_DIAGRAMAS = {
    # Arbusto y raíz retirados: suelo nivelado, sin tocón.
    "remocion": '<path d="M8 52h104v14H8z" class="dg-tierra"/><path d="M8 52h104" class="dg-suelo"/>'
                '<path d="M46 53c2 8 26 8 28 0" class="dg-relleno"/>',
    # Tocón triturado por debajo del suelo.
    "triturado": '<path d="M8 52h104v14H8z" class="dg-tierra"/><path d="M8 52h104" class="dg-suelo"/>'
                 '<rect x="50" y="58" width="20" height="8" rx="2" class="dg-tocon"/><path d="M76 52v6" class="dg-medida"/>'
                 '<path d="M73 52h6M73 58h6" class="dg-medida"/>',
    # Corte sobre el suelo: queda el tocón y la raíz.
    "corte": '<path d="M8 52h104v14H8z" class="dg-tierra"/><path d="M8 52h104" class="dg-suelo"/>'
             '<rect x="50" y="44" width="20" height="22" rx="2" class="dg-tocon"/><path d="M76 44v8" class="dg-medida"/>'
             '<path d="M73 44h6M73 52h6" class="dg-medida"/>',
}


def _diagrama(nombre):
    if not nombre:
        return ""
    return (f'<svg class="diagrama" viewBox="0 0 120 70" aria-hidden="true" focusable="false">{_DIAGRAMAS[nombre]}</svg>')


def _panel(x, clase="panel", nivel=3):
    """Subtema con H3 (o H4 si su grupo ya tiene título H3): texto, lista y, opcionalmente, icono, muestras o diagrama."""
    icono = f'<div class="ic" aria-hidden="true">{ic(x["icono"])}</div>' if x.get("icono") else ""
    textos = "".join(f"<p>{t(p)}</p>" for p in _parrafos(x.get("texto")))
    nota = f'<p class="nota-pie">{t(x["nota"])}</p>' if x.get("nota") else ""
    return (f'<div class="{clase}">{_diagrama(x.get("diagrama"))}{icono}{_muestras(x.get("muestras"))}<h{nivel}>{t(x["titulo"])}</h{nivel}>'
            f'{textos}{_lista(x.get("lista"))}{nota}</div>')


def _foto_trabajo(f, grande=False):
    """Foto de un trabajo real (fotos/trabajos/<id>-sm|lg.webp) con su pie. Se amplía con el visor; sin JavaScript abre el archivo."""
    b = f"{IMG}trabajos/{f['id']}"
    et = f'<span class="gal-et">{t(f["etiqueta"])}</span>' if f.get("etiqueta") else ""
    srcset = (f' srcset="{b}-sm.webp {f["sm"][0]}w, {b}-md.webp {f["md"][0]}w" sizes="(max-width:860px) calc(100vw - 40px), 560px"'
              if grande and f.get("md") else "")
    return (f'<figure><a href="{b}-lg.webp" data-t="{e(f["pie"])}"><img src="{b}-sm.webp"{srcset} alt="{e(f["alt"])}" '
            f'width="{f["sm"][0]}" height="{f["sm"][1]}" loading="lazy">{et}</a><figcaption>{t(f["pie"])}</figcaption></figure>')


def _fotos_trabajo(fotos):
    """Fila de 1 a 4 fotos de trabajos dentro de una sección de servicio."""
    if not fotos:
        return ""
    return f'<div class="fts n{len(fotos)}" data-luz>' + "".join(_foto_trabajo(f, len(fotos) == 1) for f in fotos) + "</div>"


def b_fotos_trabajo(s, ctx=None):
    """Sección propia de fotos de trabajos (páginas sin secciones 'detalle')."""
    en = s.get("enlace")
    pie = f'<p class="center fts-mas"><a href="{e(en["href"])}">{t(en["texto"])}</a></p>' if en else ""
    return f'<section {_seccion_attrs(s, "s")}><div class="wrap">{_encabezado(s, "Our work")}{_fotos_trabajo(s["fotos"])}{pie}</div></section>'


def b_detalle(s, ctx=None):
    """Sección de un servicio dentro de una página con varios servicios (Landscaping).
    Campos: id (ancla), eyebrow, titulo (H2), subtitulo, intro (párrafos), imagen (opcional), lista,
    grupos (cada uno con titulo H3, intro y tarjetas o paneles), aviso (recuadro destacado), cierre y boton.
    'prioridad': true da más presencia visual a las categorías comerciales principales."""
    eb = f'<span class="eyebrow">{e(s["eyebrow"])}</span>' if s.get("eyebrow") else ""
    sub = f'<p class="det-sub">{e(s["subtitulo"])}</p>' if s.get("subtitulo") else ""
    intro = "".join(f"<p>{t(p)}</p>" for p in _parrafos(s.get("intro")))
    cabeza = f'<div class="det-cab">{eb}<h2>{e(s["titulo"])}</h2>{sub}{intro}{_lista(s.get("lista"))}</div>'
    if s.get("imagen"):
        cabeza = f'<div class="split det-split">{_img(s["imagen"])}{cabeza}</div>'
    # "fotos" (dic 2026): una sola foto acompaña al texto; dos o más van en fila debajo.
    if s.get("fotos"):
        if len(s["fotos"]) == 1 and not s.get("imagen"):
            cabeza = f'<div class="split det-split">{_fotos_trabajo(s["fotos"])}{cabeza}</div>'
        else:
            cabeza += _fotos_trabajo(s["fotos"])
    grupos = []
    for g in s.get("grupos", []):
        piezas = [x for x in g.get("items", []) if x and x.get("titulo")]
        titulo = f'<h3 class="det-h3">{t(g["titulo"])}</h3>' if g.get("titulo") else ""
        gintro = "".join(f'<p class="det-gintro">{t(p)}</p>' for p in _parrafos(g.get("intro")))
        cuerpo = ""
        # "nivel_items": 4 (Fase 3.4.3-D, opcional) pone los títulos de los elementos en H4 bajo el H3 del grupo.
        nivel = g.get("nivel_items", 3)
        if piezas and g.get("presentacion") == "preguntas":
            # Preguntas frecuentes propias de un servicio (Fase 3.4.3-D), con el mismo acordeón de la página.
            cuerpo = '<div class="det-faq">' + "".join(
                f'<details class="faq"><summary>{e(x["titulo"])}</summary><p>{e(x.get("texto", ""))}</p></details>' for x in piezas) + "</div>"
        elif piezas:
            clase = "card" if g.get("presentacion") == "tarjetas" else "panel"
            cuerpo = (f'<div class="{_columnas(len(piezas), g.get("columnas", 3))} det-grid">'
                      + "".join(_panel(x, clase, nivel) for x in piezas) + "</div>")
        glista = _lista(g.get("lista"))
        gnota = "".join(f'<p class="det-gnota">{t(p)}</p>' for p in _parrafos(g.get("nota")))
        if piezas or gintro or glista:
            grupos.append(f'<div class="det-grupo">{titulo}{gintro}{cuerpo}{glista}{gnota}</div>')
    aviso = ""
    if s.get("aviso"):
        a = s["aviso"]
        aviso = (f'<div class="card aviso det-aviso"><div class="ic" aria-hidden="true">{ic(a.get("icono", "documento"))}</div>'
                 f'<div><h3>{t(a["titulo"])}</h3>' + "".join(f"<p>{t(p)}</p>" for p in _parrafos(a.get("texto"))) + "</div></div>")
    # La clase propia de la sección (por ejemplo "s alt") se conserva y se le suman detalle y prioridad.
    attrs = dict(s, clase=s.get("clase", "s") + " detalle" + (" prioridad" if s.get("prioridad") else ""))
    return (f'<section {_seccion_attrs(attrs, "s")}><div class="wrap">{cabeza}{"".join(grupos)}{aviso}'
            f'{_cierre(s)}{_boton(s)}</div></section>')


def b_comparativa(s, ctx=None):
    """Tabla comparativa accesible (encabezados de fila y columna). En celular cada fila se muestra
    como una tarjeta con la etiqueta de su columna, sin desplazamiento horizontal."""
    columnas, filas = s.get("columnas", []), [f for f in s.get("filas", []) if f.get("aspecto")]
    if len(columnas) < 2 or not filas:
        return ""
    cab = '<tr><th scope="col"><span class="sr-only">' + e(s.get("etiqueta_aspecto", "Feature")) + "</span></th>" + "".join(
        f'<th scope="col">{e(c)}</th>' for c in columnas) + "</tr>"
    cuerpo = "".join("<tr>" + f'<th scope="row">{e(f["aspecto"])}</th>' + "".join(
        f'<td data-col="{e(c)}">{t(v)}</td>' for c, v in zip(columnas, f["valores"])) + "</tr>" for f in filas)
    caption = f'<caption class="sr-only">{e(s["titulo"])}</caption>'
    # Con más de dos opciones la tabla se ensancha (Fase 3.4.3-D); con dos queda igual que en Landscaping.
    clase_tabla = "comparativa ancha" if len(columnas) > 2 else "comparativa"
    return (f'<section {_seccion_attrs(s, "s alt")}><div class="wrap">{_encabezado(s, "")}'
            f'<div class="{clase_tabla}"><table>{caption}<thead>{cab}</thead><tbody>{cuerpo}</tbody></table></div>'
            f'{_cierre(s)}{_boton(s)}</div></section>')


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
    "zonas": b_zonas, "accesos": b_accesos,
    # Fase 3.4.3-C
    "detalle": b_detalle, "comparativa": b_comparativa, "fotos_trabajo": b_fotos_trabajo,
    # Fase 3.7: zonas de servicio
    **cobertura.BLOQUES,
    # Fase 3.8: Our Work
    **galeria.BLOQUES,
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
    "servicios_relacionados": ["titulo", "servicios"], "zonas": [], "accesos": ["items"],
    "fotos_trabajo": ["titulo", "fotos"], "detalle": ["titulo"], "comparativa": ["titulo", "columnas", "filas"],
    **cobertura.CAMPOS,
    **galeria.CAMPOS,
}


def renderizar(secciones, ctx=None):
    """Une las secciones de un registro en el HTML del cuerpo de la página."""
    partes = []
    for s in secciones:
        if s["tipo"] not in BLOQUES:
            raise ValueError(f"tipo de sección desconocido: {s['tipo']}")
        partes.append(BLOQUES[s["tipo"]](s, ctx))
    return con_visor("".join(partes))


def con_visor(h):
    """Agrega el visor de fotos una sola vez cuando la página tiene fotos ampliables."""
    return h + cobertura._LUZ if "data-luz" in h and 'class="luz"' not in h else h
