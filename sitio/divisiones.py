"""Divisiones comerciales (Fase 3.4.5): Gallardo Lawn Care, Gallardo Fencing y Gallardo Hardscaping.

Una división es una capa de presentación sobre una página de servicio que ya existe: cabecera, menú
especializado, selector "All Services", pie y tarjeta social propios. No crea páginas, URLs ni entidades:
el contenido, las reseñas, el JSON-LD (#business), GA4 y el formulario de CrewDay siguen siendo los mismos.

Configuración: contenido/divisiones/*.json. Una división solo se aplica si "activa" es true, o si el build
se ejecuta en modo prototipo (`build.py vista --divisiones`) y la división tiene "prototipo": true.
Con todas apagadas, el sitio generado es idéntico al de antes (lo comprueban las pruebas).
"""
import html
import json
import os
import re

from .config import RAIZ, IMG

e = html.escape
CARPETA = os.path.join(RAIZ, "contenido", "divisiones")
RECURSOS = os.path.join(RAIZ, "sitio", "recursos", "divisiones")
IMG_DIV = IMG + "div/"
PRINCIPAL = "gallardo-landscaping"  # grupo de contenido de las páginas que no son de una división

ESTADO = {"forzar_prototipo": False, "barra_superior": None, "integracion": None, "apagar": False}


def configurar(forzar_prototipo=False, barra_superior=None, integracion=None, apagar=False):
    """forzar_prototipo: activa las divisiones marcadas "prototipo" (solo vistas previas, nunca docs/).
    integracion: "a" (textura como separador) o "b" (mascota sobre la textura); sin valor, la del JSON."""
    ESTADO["forzar_prototipo"] = bool(forzar_prototipo)
    ESTADO["barra_superior"] = barra_superior
    ESTADO["integracion"] = integracion
    ESTADO["apagar"] = bool(apagar)  # reversión y pruebas: genera el sitio como si ninguna división estuviera activa


def integracion(d):
    return ESTADO["integracion"] or d.get("integracion", "b")


def todas(carpeta=CARPETA):
    if not os.path.isdir(carpeta):
        return []
    out = []
    for a in sorted(os.listdir(carpeta)):
        if a.endswith(".json"):
            with open(os.path.join(carpeta, a), encoding="utf-8") as f:
                out.append(json.load(f))
    return sorted(out, key=lambda d: d.get("orden", 99))


def activas():
    if ESTADO["apagar"]:
        return []
    return [d for d in todas() if d.get("activa") is True or (ESTADO["forzar_prototipo"] and d.get("prototipo") is True)]


def hay_activas():
    return bool(activas())


def de_ruta(ruta):
    """División de una página. Una división puede tener varias (Fase 3.4.8): "pagina" es la principal y "paginas"
    lista las demás, con su propio menú, anclas y tarjeta social (lo que no indiquen se toma de la división)."""
    r = ruta.rstrip("/") or "/"
    for d in activas():
        if d["pagina"] == r or r in (d.get("paginas") or {}):
            return dict(d, **(d.get("paginas") or {}).get(r, {}), _ruta=r)
    return None


def grupo(ruta):
    d = de_ruta(ruta)
    return d["id"] if d else PRINCIPAL


def validar(informe, rutas_publicadas):
    """Errores de configuración. Solo se revisan las divisiones activas (las apagadas no afectan el sitio)."""
    for d in activas():
        o = f"divisiones/{d['id']}.json"
        if d["pagina"] not in rutas_publicadas:
            informe.error(o, f"la página {d['pagina']} no está publicada: una división no puede apuntar a una página inexistente")
        for extra in d.get("paginas") or {}:
            if extra not in rutas_publicadas:
                informe.error(o, f"la página {extra} no está publicada: una división no puede apuntar a una página inexistente")
        for w in (320, 480, 640):
            if not os.path.isfile(os.path.join(RECURSOS, f"{d['logo']['archivo']}-{w}.webp")):
                informe.error(o, f"falta el logo {d['logo']['archivo']}-{w}.webp")
        if not os.path.isfile(os.path.join(RECURSOS, d["social"]["imagen"])):
            informe.error(o, f"falta la imagen social {d['social']['imagen']}")
        registrado = all((d.get("registro_nombre_comercial") or {}).values())
        excepcion = (d.get("excepcion_propietario") or {}).get("fecha")
        if d.get("activa") is True and not registrado:
            if excepcion:
                informe.aviso(o, f"publicada sin registro de nombre comercial por excepción del propietario ({excepcion}): pendiente registrar en PA y DE")
            else:
                informe.error(o, "el nombre comercial no puede publicarse sin registro confirmado en PA y DE")


# --- Secciones: anclas para el menú y galería que se oculta sola --------------------------------------

def _con_id(fragmento, ident):
    if not fragmento.startswith("<section") or re.match(r"<section[^>]*\sid=", fragmento):
        return fragmento
    return fragmento.replace("<section", f'<section id="{ident}"', 1)


def _galeria(d):
    g = d.get("galeria") or {}
    fotos = [f for f in g.get("fotos", []) if f.get("autorizada") is True]
    if len(fotos) < g.get("minimo", 6):
        return ""  # sin material suficiente la galería no existe (y el menú no muestra "Our Work" si no hay otra)
    imgs = "".join(f'<img src="{IMG}{e(f["archivo"])}" alt="{e(f["alt"])}" loading="lazy">' for f in fotos)
    return (f'<section class="s" id="our-work"><div class="wrap"><div class="center"><span class="eyebrow">Our work</span>'
            f'<h2>{e(g.get("titulo", "Our Work"))}</h2></div><div class="gal" style="margin-top:30px">{imgs}</div></div></section>')


def hero_compacto(h):
    """Fase 3.4.5.1: en el hero quedan reseñas, H1, frase, botones y mascota. Los párrafos descriptivos y los
    indicadores se mueven, sin cambiar una palabra, a una sección inmediatamente después (mismo orden en el HTML)."""
    textos = re.findall(r'<p class="hero-txt">.*?</p>', h, re.S)
    ind = re.findall(r'<ul class="hero-ind">.*?</ul>', h, re.S)
    if not textos and not ind:
        return h
    for t in textos + ind:
        h = h.replace(t, "", 1)
    intro = (f'<section class="s dv-intro"><div class="wrap">{"".join(textos)}{"".join(ind)}</div></section>')
    return h + intro


def cuerpo(rec, ctx, bloques, renderizar):
    """Cuerpo de una página de división: mismas secciones, con ids para las anclas del menú y la galería."""
    d = de_ruta(rec["ruta"])
    if not d:
        return renderizar(rec["secciones"], ctx)
    vistos, partes = {}, []
    galeria = _galeria(d)
    for s in rec["secciones"]:
        vistos[s["tipo"]] = vistos.get(s["tipo"], 0) + 1
        h = bloques[s["tipo"]](s, ctx)
        if s["tipo"] == "hero":
            h = hero_compacto(h)
        for a in d.get("anclas", []):
            if a["tipo"] == s["tipo"] and a.get("n", 1) == vistos[s["tipo"]]:
                if not (a["id"] == "our-work" and galeria):
                    h = _con_id(h, a["id"])
        if galeria and s["tipo"] in ("proyectos_relacionados", "faqs") and galeria not in partes:
            partes.append(galeria)
        partes.append(h)
    from .bloques import con_visor
    return con_visor("".join(partes))


# --- Piezas de HTML --------------------------------------------------------------------------------------

def _logo(d, ancho, carga="eager", clase=""):
    a = d["logo"]["archivo"]
    alto = round(ancho * 773 / 2034)
    return (f'<img{f" class={chr(34)}{clase}{chr(34)}" if clase else ""} src="{IMG_DIV}{a}-320.webp" '
            f'srcset="{IMG_DIV}{a}-320.webp 320w, {IMG_DIV}{a}-480.webp 480w, {IMG_DIV}{a}-640.webp 640w" '
            f'sizes="{ancho}px" width="{ancho}" height="{alto}" alt="{e(d["logo"]["alt"])}"'
            + (' loading="lazy"' if carga == "lazy" else "") + ">")


def _logo_principal(ancho):
    alto = round(ancho * 228 / 600)
    return (f'<img src="{IMG}logo-242.webp" srcset="{IMG}logo-242.webp 242w, {IMG}logo.webp 600w" sizes="{ancho}px" '
            f'width="{ancho}" height="{alto}" alt="Gallardo Landscaping logo" loading="lazy">')


def casita():
    """Icono de casa junto al logo: vuelve a la portada de Gallardo Landscaping (Fase 3.5.0)."""
    return (f'<a class="casita" href="/" data-dv-destino="{PRINCIPAL}" aria-label="Gallardo Landscaping home page" title="Gallardo Landscaping home page">'
            '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-8 9 8"/><path d="M5 9.5V21h5v-6h4v6h5V9.5"/></svg></a>')


def _menu_ids(cuerpo_html):
    return set(re.findall(r'\sid="([^"]+)"', cuerpo_html))


def _nav(d, ids):
    partes, n = [], 0
    for it in d["navegacion"]:
        if it.get("ruta"):  # otra página de la misma división
            aqui = ' class="on" aria-current="page"' if it["ruta"] == d.get("_ruta") else ""
            partes.append(f'<a href="{it["ruta"]}/"{aqui}>{e(it["texto"])}</a>')
        elif it.get("hijos"):
            hijos = [h for h in it["hijos"] if h["ancla"] in ids]
            if not hijos:
                continue
            n += 1
            enl = "".join(f'<a href="#{e(h["ancla"])}">{e(h["texto"])}</a>' for h in hijos)
            partes.append(f'<div class="dv-dd"><button type="button" class="dv-dd-b" aria-expanded="false" aria-controls="dv-dd-{n}">'
                          f'{e(it["texto"])}</button><div class="dv-dd-p dv-lista" id="dv-dd-{n}" hidden>{enl}</div></div>')
        elif it["ancla"] in ids:
            partes.append(f'<a href="#{e(it["ancla"])}">{e(it["texto"])}</a>')
    return "".join(partes)


def selector(actual):
    """Panel "All Services": sitio principal, divisiones publicadas y enlace final a los servicios de la portada."""
    fuente = actual["id"]
    tarjetas = [(f'<a class="dv-op" href="/" data-dv-destino="{PRINCIPAL}">{_logo_principal(150)}'
                 f'<span class="dv-op-t">Gallardo Landscaping</span><span class="dv-op-s">Main Website</span>'
                 f'<span class="dv-op-d">Explore all our landscaping services.</span></a>')]
    for d in activas():
        es = d["id"] == fuente
        # En una página interior de la división se marca la división, no la página actual.
        marca = f' aria-current="{"page" if actual.get("_ruta", d["pagina"]) == d["pagina"] else "true"}"' if es else ""
        aqui = '<span class="dv-aqui">You are here</span>' if es else ""
        tarjetas.append(f'<a class="dv-op{" dv-op-on" if es else ""}" href="{d["pagina"]}/" data-dv-destino="{d["id"]}"{marca}>'
                        f'{_logo(d, 150, "lazy")}<span class="dv-op-t">{e(d["nombre"])}</span>'
                        f'<span class="dv-op-d">{e(d["resumen"])}</span>{aqui}</a>')
    return (f'<div class="dv-dd dv-todos"><button type="button" class="dv-dd-b" aria-expanded="false" aria-controls="dv-sel">All Services</button>'
            f'<div class="dv-dd-p dv-sel" id="dv-sel" hidden><p class="dv-sel-t">The Gallardo family of services</p>'
            f'<div class="dv-ops">{"".join(tarjetas)}</div>'
            f'<a class="dv-todo" href="/#services" data-dv-destino="{PRINCIPAL}">Explore All Gallardo Services <span aria-hidden="true">→</span></a></div></div>')


def barra_superior(d):
    activa = ESTADO["barra_superior"] if ESTADO["barra_superior"] is not None else d.get("barra_superior")
    if not activa:
        return ""
    return (f'<div class="dv-barra"><div class="wrap"><span>{e(d["nombre"])} is a division of Gallardo Landscaping, LLC</span>'
            f'<a href="/" data-dv-destino="{PRINCIPAL}"><span aria-hidden="true">←</span> Back to Gallardo Landscaping</a></div></div>\n')


def cabecera(d, cuerpo_html, tel, tel_txt):
    ids = _menu_ids(cuerpo_html)
    return (barra_superior(d)
            + f'<header class="top dv-top"><div class="wrap">\n'
            f'  <a class="dv-logo" href="{d["pagina"]}/" aria-label="{e(d["nombre"])} home">{_logo(d, 183, clase="dv-logo-img")}</a>\n  {casita()}\n'
            f'  <nav class="m dv-nav" id="menu" aria-label="{e(d["nombre"])}">{_nav(d, ids)}{selector(d)}'
            f'<a class="dv-tel-m" href="tel:{tel}">Call {tel_txt}</a></nav>\n'
            f'  <a class="tel" href="tel:{tel}">{tel_txt}</a>\n'
            f'  <a class="dv-tel-ic" href="tel:{tel}" aria-label="Call {tel_txt}"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 01-2.2 2 19.8 19.8 0 01-8.6-3.1 19.5 19.5 0 01-6-6A19.8 19.8 0 012.1 4.2 2 2 0 014.1 2h3a2 2 0 012 1.7c.1 1 .4 1.9.7 2.8a2 2 0 01-.5 2.1L8 9.9a16 16 0 006 6l1.3-1.3a2 2 0 012.1-.4c.9.3 1.8.6 2.8.7a2 2 0 011.7 2z"/></svg></a>\n'
            f'  <a class="btn" href="/get-an-estimate/" data-ga-ubicacion="division_header">Get an Estimate</a>\n'
            f'  <button class="burger" aria-label="Menu" aria-controls="menu" aria-expanded="false" onclick="var m=document.getElementById(\'menu\');m.classList.toggle(\'abierto\');this.setAttribute(\'aria-expanded\',m.classList.contains(\'abierto\'))"><span></span><span></span><span></span></button>\n'
            f'</div></header>')


def pie(d, contacto_html, horas_html, cierre_html):
    familia = ['<li><a href="/" data-dv-destino="gallardo-landscaping">Gallardo Landscaping</a></li>']
    # Solo divisiones activas: una división en prototipo (Hardscaping) no se nombra en páginas públicas.
    for x in activas():
        if x["id"] == d["id"]:
            familia.append(f'<li><span class="dv-fam-on">{e(x["nombre"])}</span></li>')
        else:
            familia.append(f'<li><a href="{x["pagina"]}/" data-dv-destino="{x["id"]}">{e(x["nombre"])}</a></li>')
    return (f'<footer class="dv-pie"><div class="wrap">\n  <div class="grid">\n'
            f'    <div><a class="dv-pie-logo" href="{d["pagina"]}/" aria-label="{e(d["nombre"])} home">{_logo(d, 220, "lazy")}</a>'
            f'<p>{e(d["pie"])}</p>\n      <p><a class="btn" href="/get-an-estimate/" data-ga-ubicacion="division_footer">Get an Estimate</a></p></div>\n'
            f'    {contacto_html}\n    <div><h2>Business hours</h2><table class="hrs">{horas_html}</table></div>\n'
            f'    <div><h2>Part of the Gallardo Family of Services</h2><ul>{"".join(familia)}</ul>'
            f'<p class="dv-volver"><a href="/" data-dv-destino="gallardo-landscaping"><span aria-hidden="true">←</span> Back to Gallardo Landscaping</a></p>'
            f'<p class="dv-volver"><a href="/about-us/">About Us</a></p><p class="dv-volver"><a href="/service-areas/">Service Areas</a></p></div>\n'
            f'  </div>\n{cierre_html}\n</div></footer>')


def social(d, sitio):
    s = d["social"]
    img = f'{sitio}{IMG_DIV}{s["imagen"]}'
    return {"titulo": s["titulo"], "descripcion": s["descripcion"], "imagen": img, "alt": s["alt"]}


def estilos(d):
    with open(os.path.join(RECURSOS, "divisiones.css"), encoding="utf-8") as f:
        css = f.read()
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s*\n\s*", "", css)
    return f"<style>{css}</style>"


SCRIPT_MENU = ("<script>(function(){var bs=[].slice.call(document.querySelectorAll('.dv-dd-b'));"
               "function panel(b){return document.getElementById(b.getAttribute('aria-controls'));}"
               "function cerrar(x){bs.forEach(function(b){if(b!==x){b.setAttribute('aria-expanded','false');panel(b).hidden=true;}});}"
               "bs.forEach(function(b){b.addEventListener('click',function(){var ab=b.getAttribute('aria-expanded')!=='true';cerrar(b);"
               "b.setAttribute('aria-expanded',ab?'true':'false');panel(b).hidden=!ab;});});"
               "document.addEventListener('keydown',function(ev){if(ev.key!=='Escape')return;var a=bs.filter(function(b){return b.getAttribute('aria-expanded')==='true';})[0];"
               "if(a){cerrar(null);a.focus();}});"
               "document.addEventListener('click',function(ev){if(!ev.target.closest('.dv-dd'))cerrar(null);});"
               "[].forEach.call(document.querySelectorAll('.dv-nav a[href^=\"#\"]'),function(a){a.addEventListener('click',function(){cerrar(null);"
               "var m=document.getElementById('menu'),bu=document.querySelector('.burger');if(m.classList.contains('abierto')){m.classList.remove('abierto');bu.setAttribute('aria-expanded','false');}});});"
               "})();</script>")


TEXTURAS = {"fencing": "textura-cerca.webp", "hardscaping": "textura-adoquines.webp"}


def recursos_publicos():
    """Archivos de sitio/recursos/divisiones que se copian a la salida: solo los de divisiones activas."""
    nombres = set()
    for d in activas():
        nombres |= {f'{d["logo"]["archivo"]}-{w}.webp' for w in (320, 480, 640)}
        nombres.add(d["social"]["imagen"])
        if d["id"] in TEXTURAS:
            nombres.add(TEXTURAS[d["id"]])
    return sorted(nombres)
