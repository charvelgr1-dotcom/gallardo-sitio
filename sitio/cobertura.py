"""Páginas de zonas de servicio (Fase 3.7): encabezado, mapa, necesidades y contenido local con fuentes.

El mapa es un SVG propio generado al construir (contenido/mapa-cobertura.json). No carga nada de terceros, no usa
claves ni pide la ubicación del visitante, y los marcadores son enlaces normales: funciona sin JavaScript.
El script solo agrega el acercamiento y resalta la ciudad equivalente en la lista.
"""
import html
import json
import os

from .componentes import e, ic, mascota_attrs, calificacion_visible, CALIFICACION
from .config import IMG, RAIZ
from .negocio import TEL, TEL_TXT

RUTA = "/service-areas"
GENERAL = "/get-an-estimate/"

with open(os.path.join(RAIZ, "contenido", "mapa-cobertura.json"), encoding="utf-8") as _f:
    MAPA = json.load(_f)
with open(os.path.join(RAIZ, "contenido", "portada-servicios.json"), encoding="utf-8") as _f:
    PORTADA = json.load(_f)


def t(x):
    return html.escape(str(x), quote=False)


def _ps(x):
    return [x] if isinstance(x, str) else list(x or [])


def _enc(s):
    eb = f'<span class="eyebrow">{e(s["eyebrow"])}</span>' if s.get("eyebrow") else ""
    return f'<div class="center">{eb}<h2>{t(s["titulo"])}</h2>' + "".join(f'<p class="lead">{t(p)}</p>' for p in _ps(s.get("intro"))) + "</div>"


def _enlaces(items, clase):
    if not items:
        return ""
    return f'<ul class="{clase}">' + "".join(f'<li><a href="{e(i["href"])}">{t(i["texto"])}</a></li>' for i in items) + "</ul>"


def _fuentes(items):
    """Fuente oficial de un dato local: enlace visible junto al texto."""
    if not items:
        return ""
    return ('<p class="fuente">' + ("Source: " if len(items) == 1 else "Sources: ")
            + " · ".join(f'<a href="{e(f["url"])}" rel="noopener">{t(f["texto"])}</a>' for f in items) + "</p>")


def b_hero_zona(s, ctx=None):
    """Encabezado de Service Areas (camioneta) y de cada ciudad (mascota de servicio). Mismo fondo y botones del sitio."""
    migas = s.get("migas") or []
    ruta = ""
    if migas:
        ruta = ('<nav class="migas-v" aria-label="Breadcrumb"><ol>'
                + "".join(f'<li><a href="{e(m["href"])}">{t(m["texto"])}</a></li>' if m.get("href")
                          else f'<li aria-current="page">{t(m["texto"])}</li>' for m in migas) + "</ol></nav>")
    b = s.get("boton") or {"texto": "Get an Estimate", "href": GENERAL}
    if s["mascota"] == "camioneta":
        img = (f'<img class="masc cam" src="{IMG}camioneta-gallardo-800.webp" srcset="{IMG}camioneta-gallardo-480.webp 480w, '
               f'{IMG}camioneta-gallardo-800.webp 800w, {IMG}camioneta-gallardo-1200.webp 1200w" '
               'sizes="(max-width:860px) calc(100vw - 40px), 600px" alt="Gallardo Landscaping dog mascot waving from the company truck" '
               'width="800" height="406" fetchpriority="high">')
    else:
        m = s["mascota"]
        img = (f'<img class="masc" src="{IMG}mascota-{m}-480.webp" srcset="{IMG}mascota-{m}-400.webp 400w, {IMG}mascota-{m}-480.webp 480w, '
               f'{IMG}mascota-{m}.webp 640w" sizes="(max-width:860px) 220px, 420px" alt="Gallardo Landscaping mascot" {mascota_attrs(m, 420)} fetchpriority="high">')
    f = s.get("foto")
    if f:  # foto de un trabajo de la ciudad como imagen principal; el dibujo se conserva delante
        img = img.replace(' fetchpriority="high"', ' fetchpriority="low"').replace("(max-width:860px) 220px, 420px", "(max-width:860px) 130px, 190px")
        base = f"{IMG}trabajos/{f['id']}"
        if f.get("cuadrada"):  # recortes cuadrados y ligeros: la foto principal es lo primero que carga en el celular
            fuente = f'src="{base}-c660.webp" srcset="{base}-c480.webp 480w, {base}-c660.webp 660w, {base}-c920.webp 920w"'
            medidas = 'width="660" height="660"'
        else:
            fuente = f'src="{base}-md.webp" srcset="{base}-sm.webp {f["sm"][0]}w, {base}-md.webp {f["md"][0]}w"'
            medidas = f'width="{f["md"][0]}" height="{f["md"][1]}"'
        img = (f'<div class="h-foto{" saluda" if s["mascota"] == "home" else ""}"><img class="h-foto-i" {fuente} '
               f'sizes="(max-width:860px) calc(100vw - 40px), 460px" alt="{e(f["alt"])}" {medidas} fetchpriority="high">{img}</div>')
    chip = (f'<span class="chip"><b>★ {e(str(CALIFICACION["valor"]))}</b> {CALIFICACION["total"]} Google reviews</span>'
            if s.get("chip") and calificacion_visible() else "")
    clase = "hero zona-h con-cam" if s["mascota"] == "camioneta" else "hero zona-h"
    return (f'<section class="{clase}"><div class="wrap"><div>{ruta}{chip}\n  <h1>{t(s["titulo"])}</h1><p class="sub">{t(s["subtitulo"])}</p>\n'
            f'  <div class="acc"><a class="btn" href="{e(b["href"])}">{t(b["texto"])}</a><a class="btn o" href="tel:{TEL}">Call {TEL_TXT}</a></div></div>\n'
            f'  {img}\n</div></section>')


# Lugar de la etiqueta de cada marcador: borde izquierdo ("x") o derecho ("fin") y altura del centro, en el dibujo.
# Doce ciudades en poco espacio: las del norte de Delaware van en una columna a la derecha, unidas con una línea.
_ETIQ = {"newark-de": {"fin": 296, "y": 445}, "wilmington-de": {"x": 494, "y": 392}, "west-chester-pa": {"x": 418, "y": 214},
         "oxford-pa": {"fin": 166, "y": 350}, "west-grove-pa": {"fin": 250, "y": 304}, "landenberg-pa": {"fin": 284, "y": 398},
         "kennett-square-pa": {"fin": 366, "y": 258}, "chadds-ford-pa": {"x": 428, "y": 276}, "hockessin-de": {"x": 368, "y": 317},
         "greenville-de": {"x": 494, "y": 348}, "elsmere-de": {"x": 494, "y": 436}, "bear-de": {"x": 390, "y": 482}}


def _svg(ciudades):
    m = MAPA
    w, h = m["ancho"], m["alto"]
    c = m["condados"]
    pines = []
    for x in ciudades:
        px, py = m["ciudades"][x["id"]]
        ancho = 22 + 11.4 * len(x["nombre"])
        et = _ETIQ[x["id"]]
        tx = et["fin"] - ancho if "fin" in et else et["x"]
        cy = et["y"]
        cerca = min(max(px, tx), tx + ancho)  # punto de la etiqueta más próximo al marcador
        linea = f'<path class="guia" d="M{px} {py - 18:.0f}L{cerca:.0f} {cy}"/>' if abs(cerca - px) > 30 or abs(cy - py) > 34 else ""
        pines.append(
            f'<a class="pin" href="/{e(x["pagina"])}/" data-ciudad="{e(x["id"])}" aria-label="{e(x["nombre"])}, {e(x["estado"])}: see services">{linea}'
            f'<rect class="toque" x="{tx:.0f}" y="{cy - 22:.0f}" width="{ancho:.0f}" height="44" fill="transparent"/>'
            f'<path class="gota" d="M{px} {py}c-4-10-13-15-13-26a13 13 0 0 1 26 0c0 11-9 16-13 26z"/><circle class="ojo" cx="{px}" cy="{py - 26:.1f}" r="5"/>'
            f'<rect class="et" x="{tx:.0f}" y="{cy - 18:.0f}" width="{ancho:.0f}" height="36" rx="18"/>'
            f'<text class="et-t" x="{tx + ancho / 2:.0f}" y="{cy + 7:.0f}">{t(x["nombre"])}</text></a>')
    che, ncc = c["chester"]["centro"], c["newcastle"]["centro"]
    return (f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="group" aria-label="Map of Chester County, Pennsylvania and New Castle County, Delaware">'
            f'<rect class="fondo" x="-220" y="-220" width="{w + 440}" height="{h + 440}"/><g aria-hidden="true">'
            f'<path class="vecino" d="{"".join(m["vecinos"])}"/><path class="cond" d="{c["chester"]["d"]}"/><path class="cond de" d="{c["newcastle"]["d"]}"/>'
            f'<path class="lim" d="{m["estados"]}"/>'
            f'<text class="edo" x="{che[0] - 70}" y="{che[1] - 60}">Chester County</text><text class="edo sub" x="{che[0] - 70}" y="{che[1] - 34}">Pennsylvania</text>'
            f'<text class="edo" x="{ncc[0] - 2}" y="{ncc[1] + 18}">New Castle</text><text class="edo" x="{ncc[0] - 2}" y="{ncc[1] + 44}">County</text><text class="edo sub" x="{ncc[0] - 2}" y="{ncc[1] + 70}">Delaware</text>'
            f'<text class="edo sub" x="105" y="560">Maryland</text><text class="edo sub" x="560" y="560">New Jersey</text></g>{"".join(pines)}</svg>')


_SCRIPT = """<script>(function(){var c=document.querySelector('.mapa');if(!c)return;var s=c.querySelector('svg'),z=c.querySelector('.mapa-z'),b=s.viewBox.baseVal,W=b.width,H=b.height,n=1;
function v(){var w=W/n,h=H/n,x=n===1?0:Math.min(Math.max(385-w/2,0),W-w),y=n===1?0:Math.min(Math.max(345-h/2,0),H-h);s.setAttribute('viewBox',[x,y,w,h].join(' '));
z.children[0].disabled=n>=1.29;z.children[1].disabled=n<=1;}
z.hidden=false;z.addEventListener('click',function(e){var t=e.target.closest('button');if(!t)return;n=t===z.children[0]?Math.min(n+.15,1.3):Math.max(n-.15,1);v();});v();
var r=document.querySelector('.mapa-sec');function m(e,on){var a=e.target.closest&&e.target.closest('[data-ciudad]');if(!a)return;
r.querySelectorAll('[data-ciudad="'+a.getAttribute('data-ciudad')+'"]').forEach(function(x){x.classList.toggle('activa',on);});}
[['mouseover',1],['mouseout',0],['focusin',1],['focusout',0]].forEach(function(p){r.addEventListener(p[0],function(e){m(e,!!p[1]);});});})();</script>"""


def _mini(s, cid):
    f = (s.get("fotos") or {}).get(cid)
    return (f'<img src="{IMG}trabajos/{f["id"]}-sm.webp" alt="" width="{f["sm"][0]}" height="{f["sm"][1]}" loading="lazy">') if f else ""


def b_mapa(s, ctx=None):
    """Mapa y lista equivalente por estado. Las ciudades con página enlazan; las demás solo se nombran."""
    zonas = ((ctx or {}).get("_sitio") or {}).get("zonas") or {"condados": {}, "comunidades": {}}
    condados = zonas["condados"]
    todas = [dict(c, estado=condados[c["condado"]]["estado"]) for c in zonas["comunidades"].values() if c.get("autorizada") is True]
    con = {c["id"]: c for c in todas if c.get("pagina") and c["id"] in MAPA["ciudades"]}
    ciudades = [con[i] for i in s["textos"] if i in con]
    if not ciudades:
        return ""
    grupos = []
    for cid in s["orden_condados"]:
        cond = condados[cid]
        propias = [c for c in ciudades if c["condado"] == cid]
        otras = [c["nombre"] for c in todas if c["condado"] == cid and c["id"] not in con]
        tarjetas = "".join(f'<li><a class="ciudad" data-ciudad="{e(c["id"])}" href="/{e(c["pagina"])}/">{_mini(s, c["id"])}<b>{t(c["nombre"])}, {e(c["estado"])}</b>'
                           f'<span>{t(s["textos"][c["id"]])}</span></a></li>' for c in propias)
        tambien = f'<p class="tambien">We also take requests from {t(", ".join(otras[:-1]) + " and " + otras[-1] if len(otras) > 1 else otras[0])}.</p>' if otras else ""
        grupos.append(f'<div class="edo-g"><h3>{t(cond["estado_nombre"])}</h3><ul>{tarjetas}</ul>{tambien}</div>')
    return (f'<section class="s mapa-sec" id="map"><div class="wrap">{_enc(s)}<div class="mapa-g"><div class="mapa"><div class="mapa-m">{_svg(ciudades)}'
            '<div class="mapa-z" hidden><button type="button" aria-label="Zoom in">+</button><button type="button" aria-label="Zoom out">−</button></div></div>'
            f'<p class="mapa-n">{t(s["nota"])} {t(s["credito"]["antes"])} '
            + " ".join(f'<a href="{e(f["url"])}" rel="noopener">{t(f["texto"])}</a>{f.get("despues", "")}' for f in s["credito"]["fuentes"])
            + f'</p></div><div class="mapa-l">{"".join(grupos)}'
            f'<div class="falta"><p><b>{t(s["falta"]["pregunta"])}</b> <a href="{GENERAL}">{t(s["falta"]["enlace"])}</a> {t(s["falta"]["texto"])}</p></div>'
            f'</div></div></div></section>{_SCRIPT}')


def b_necesidades(s, ctx=None):
    """Lo que el cliente puede pedir: texto, enlaces a las páginas del servicio y botón a la forma que corresponde."""
    n = len(s["items"])
    tarjetas = "".join(
        f'<div class="card nec"><div class="ic" aria-hidden="true">{ic(i["icono"])}</div><h3>{t(i["titulo"])}</h3>'
        + "".join(f"<p>{t(p)}</p>" for p in _ps(i["texto"])) + _enlaces(i.get("enlaces"), "nec-e")
        + f'<a class="btn v" href="{e(i["boton"]["href"])}">{t(i["boton"]["texto"])}</a></div>' for i in s["items"])
    pie = s.get("pie")
    pie_html = f'<p class="cierre center">{t(pie["texto"])} <a href="{e(pie["href"])}">{t(pie["enlace"])}</a></p>' if pie else ""
    clase = "s alt" if s.get("fondo") else "s"
    return (f'<section class="{clase}"><div class="wrap">{_enc(s)}<div class="grid {"g3" if n == 3 else "g2" if n == 2 else "g4"} necs">{tarjetas}</div>{pie_html}</div></section>')


def b_servicios_zona(s, ctx=None):
    """Todos los servicios con los mismos iconos y tarjetas de la portada (contenido/portada-servicios.json)."""
    iconos = {x["id"]: x["home_icon"] for x in PORTADA["tarjetas"]}
    iconos.update(PORTADA["iconos_disponibles"])
    def tarjeta(i):
        ico = iconos[i["icono"]]
        return (f'<a class="card serv" href="{e(i["href"])}"><img class="serv-ic" src="{IMG}{ico["archivo_1x"]}" srcset="{IMG}{ico["archivo_1x"]} {ico["ancho"] // 2}w, {IMG}{ico["archivo"]} {ico["ancho"]}w" '
                f'sizes="150px" width="150" height="150" alt="" loading="lazy"><h3>{t(i["titulo"])}</h3><p>{t(i["texto"])}</p></a>')
    return f'<section class="s"><div class="wrap">{_enc(s)}<div class="grid g3 servs-z">{"".join(tarjeta(i) for i in s["items"])}</div></div></section>'


def b_local(s, ctx=None):
    """Contenido propio de la ciudad: temas con párrafos o lista y su fuente oficial cuando el dato no es del negocio."""
    temas = "".join(
        f'<div class="tema"><h3>{t(i["titulo"])}</h3>' + "".join(f"<p>{t(p)}</p>" for p in _ps(i.get("texto")))
        + ('<ul class="chk">' + "".join(f"<li>{t(x)}</li>" for x in i["lista"]) + "</ul>" if i.get("lista") else "")
        + _enlaces(i.get("enlaces"), "nec-e") + _fuentes(i.get("fuentes")) + "</div>" for i in s["items"])
    clase = "s alt" if s.get("fondo") else "s"
    return f'<section class="{clase}"><div class="wrap">{_enc(s)}<div class="temas t{len(s["items"])}">{temas}</div></div></section>'


def b_vecinas(s, ctx=None):
    """Pueblos vecinos sin página propia, en texto normal (nunca una lista larga: Google la toma como relleno de palabras)."""
    return f'<section class="s vecinas"><div class="wrap"><div class="center"><h2>{t(s["titulo"])}</h2><p class="lead">{t(s["texto"])}</p></div></div></section>'


def b_cta_zona(s, ctx=None):
    b = s["boton"]
    return (f'<section class="s"><div class="wrap"><div class="cta"><h2>{t(s["titulo"])}</h2><p>{t(s["texto"])}</p>\n'
            f'  <div class="cta-b"><a class="btn" href="{e(b["href"])}">{t(b["texto"])}</a><a class="btn o" href="tel:{TEL}">Call {TEL_TXT}</a></div></div>'
            + (f'<p class="center volver-z"><a href="{RUTA}/">See all service areas</a></p>' if s.get("volver") else "") + "</div></section>")


_LUZ = """<dialog class="luz" aria-label="Photo"><img alt=""><p></p><button type="button">Close</button></dialog><script>(function(){var d=document.querySelector('.luz');if(!d||!d.showModal)return;
var i=d.querySelector('img'),p=d.querySelector('p');document.addEventListener('click',function(e){var a=e.target.closest('[data-luz] a'),m=a&&a.querySelector('img');if(!m)return;e.preventDefault();i.src=a.getAttribute('href');i.alt=m.alt;p.textContent=a.getAttribute('data-t');d.showModal();});
d.addEventListener('click',function(e){if(e.target!==i&&e.target!==p)d.close();});d.addEventListener('close',function(){i.removeAttribute('src');});})();</script>"""


def b_galeria(s, ctx=None):
    """Trabajos de la ciudad. Un grupo con dos fotos muestra el mismo trabajo en dos momentos. Sin JavaScript, cada foto abre su archivo."""
    def foto(f, titulo):
        et = f'<span class="gal-et">{t(f["etiqueta"])}</span>' if f.get("etiqueta") else ""
        return (f'<a href="{IMG}trabajos/{f["id"]}-lg.webp" data-t="{e(titulo + (": " + f["etiqueta"].lower() if f.get("etiqueta") else ""))}">'
                f'<img src="{IMG}trabajos/{f["id"]}-sm.webp" alt="{e(f["alt"])}" width="{f["sm"][0]}" height="{f["sm"][1]}" loading="lazy">{et}</a>')
    figs = "".join(f'<figure class="{"par" if len(g["fotos"]) == 2 else "una"}"><div>{"".join(foto(f, g["titulo"]) for f in g["fotos"])}</div><figcaption>{t(g["titulo"])}</figcaption></figure>' for g in s["grupos"])
    en = " · ".join(f'<a href="{e(i["href"])}">{t(i["texto"])}</a>' for i in s.get("enlaces", []))
    pie = f'<p class="cierre center">{t(s["pie"])} {en}</p>' if en else ""
    return f'<section class="s alt"><div class="wrap">{_enc(s)}<div class="gal g-{s.get("columnas", 4)}" data-luz>{figs}</div>{pie}</div></section>{"" if s.get("sin_visor") else _LUZ}'


def b_proyectos_zona(s, ctx=None):
    """Trabajos de la ciudad explicados: foto (o dos momentos del mismo trabajo), qué se está haciendo, dónde y enlace al servicio."""
    def foto(f, titulo, sola):
        et = f'<span class="gal-et">{t(f["etiqueta"])}</span>' if f.get("etiqueta") else ""
        b = f"{IMG}trabajos/{f['id']}"
        grande = f' srcset="{b}-sm.webp {f["sm"][0]}w, {b}-md.webp {f["md"][0]}w" sizes="(max-width:860px) calc(100vw - 40px), 540px"' if sola and f.get("md") else ""
        return (f'<a href="{b}-lg.webp" data-t="{e(titulo)}"><img src="{b}-sm.webp"{grande} alt="{e(f["alt"])}" width="{f["sm"][0]}" height="{f["sm"][1]}" loading="lazy">{et}</a>')
    arts = "".join(f'<article class="proy-z"><div class="proy-f{" dos" if len(p["fotos"]) == 2 else ""}">{"".join(foto(f, p["titulo"], len(p["fotos"]) == 1) for f in p["fotos"])}</div>'
                   f'<div><h3>{t(p["titulo"])}</h3>{"".join(f"<p>{t(x)}</p>" for x in _ps(p["texto"]))}'
                   + (f'<p class="lugar">{t(p["lugar"])}</p>'  if p.get("lugar") else "")
                   +                    f'<p><a href="{e(p["enlace"]["href"])}">{t(p["enlace"]["texto"])}</a></p></div></article>' for p in s["proyectos"])
    return f'<section class="s alt"><div class="wrap">{_enc(s)}<div class="proys-z" data-luz>{arts}</div></div></section>{_LUZ}'


BLOQUES = {"vecinas": b_vecinas, "proyectos_zona": b_proyectos_zona, "servicios_zona": b_servicios_zona, "galeria_zona": b_galeria, "hero_zona": b_hero_zona, "mapa": b_mapa, "necesidades": b_necesidades, "local": b_local, "cta_zona": b_cta_zona}
CAMPOS = {"vecinas": ["titulo", "texto"], "proyectos_zona": ["titulo", "proyectos"], "servicios_zona": ["titulo", "items"], "galeria_zona": ["titulo", "grupos"], "hero_zona": ["mascota", "titulo", "subtitulo"], "mapa": ["titulo", "textos", "orden_condados", "nota", "credito", "falta"],
          "necesidades": ["titulo", "items"], "local": ["titulo", "items"], "cta_zona": ["titulo", "texto", "boton"]}
