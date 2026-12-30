"""Our Work (Fase 3.8): galería central de trabajos, con filtros por servicio.

Los trabajos salen de contenido/galeria.json (catálogo único). Sin JavaScript se ven todos; el script solo agrega los
filtros, el botón para ver más y el enlace directo a un servicio (/our-work/#fencing).
"Transformations" reúne los trabajos con dos fotos (antes y después, o en proceso y terminado). La última tarjeta se centra
cuando queda sola en la fila de tres (clase "sola"). 'nota' aclara una foto que no es de esa propiedad.
Cada tarjeta tiene su enlace (/our-work/#fencing-01), y "Get a Similar Estimate" abre el estimado con #project=<id>: la página
del estimado enseña cuál le gustó y se lo dice a CrewDay. Va en el # para no crear direcciones repetidas ni tocar la medición.
Un trabajo solo lleva ciudad cuando está confirmada: "en" (hecho ahí) o "cerca" (hecho cerca).
"""
import json
import os

from .cobertura import _LUZ, _enc, t
from .componentes import e
from .config import IMG, RAIZ

with open(os.path.join(RAIZ, "contenido", "galeria.json"), encoding="utf-8") as _f:
    GALERIA = json.load(_f)


def _lugar(p, zonas):
    if not p.get("ciudad"):
        return ""
    c = zonas["comunidades"][p["ciudad"]]
    nombre = f'{c["nombre"]}, {zonas["condados"][c["condado"]]["estado"]}'
    if c.get("pagina"):
        nombre = f'<a href="/{e(c["pagina"])}/">{t(nombre)}</a>'
    return f'<p class="ow-l">{"Near " if p.get("cerca") else ""}{nombre}</p>'


def _foto(f, p):
    b = f"{IMG}trabajos/{f['id']}" if f["id"].startswith("gl-") else None
    et = f'<span class="gal-et">{t(f["etiqueta"])}</span>' if f.get("etiqueta") else ""
    if not b:
        return f'<a href="{IMG}{e(f["id"])}" data-t="{e(p["titulo"])}"><img src="{IMG}{e(f["id"])}" alt="{e(f["alt"])}" width="{f["sm"][0]}" height="{f["sm"][1]}" loading="lazy"{' class="arriba"' if f.get("arriba") else ""}>{et}</a>'
    return (f'<a href="{b}-lg.webp" data-t="{e(p["titulo"])}"><img src="{b}-sm.webp" alt="{e(f["alt"])}" width="{f["sm"][0]}" height="{f["sm"][1]}" loading="lazy">{et}</a>')


_SCRIPT = """<script>(function(){var s=document.querySelector('.ow');if(!s)return;var f=s.querySelector('.ow-f'),c=[].slice.call(s.querySelectorAll('.ow-c')),n=s.querySelector('.ow-n'),m=s.querySelector('.ow-m'),k='all',todo=false,T=12;
function v(){var i=0,x=0;c.forEach(function(a){var ok=k==='all'||(k==='transformations'?a.hasAttribute('data-t'):a.getAttribute('data-s')===k);if(ok)x++;a.hidden=!ok||(!todo&&++i>T);a.classList.remove('sola');});var w=c.filter(function(a){return !a.hidden;});if(w.length%3===1)w[w.length-1].classList.add('sola');
[].forEach.call(f.children,function(b){b.setAttribute('aria-pressed',String(b.value===k));});m.hidden=todo||x<=T;n.textContent=(todo||x<=T?x:T)+' of '+x+' projects shown';}
function h(){var q=location.hash.slice(1),y=q&&document.getElementById(q);if(y&&y.classList.contains('ow-c')){k='all';todo=true;v();y.classList.add('ow-aqui');y.scrollIntoView({block:'center'});return;}if(q&&f.querySelector('[value="'+q.replace(/[^a-z-]/g,'')+'"]')){k=q;todo=false;v();s.scrollIntoView();}}
f.hidden=false;f.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;k=b.value;todo=false;history.replaceState(null,'',k==='all'?location.pathname:'#'+k);v();});
m.addEventListener('click',function(){todo=true;v();var a=c.filter(function(x){return !x.hidden;})[T];if(a){a.tabIndex=-1;a.focus({preventScroll:true});}});window.addEventListener('hashchange',h);v();h();})();</script>"""


def b_our_work(s, ctx=None):
    zonas = ((ctx or {}).get("_sitio") or {}).get("zonas") or {"condados": {}, "comunidades": {}}
    servicios = [x for x in GALERIA["servicios"] if any(p["servicio"] == x["id"] and p.get("aprobada") for p in GALERIA["proyectos"])]
    por = {x["id"]: x for x in servicios}
    items = [p for p in GALERIA["proyectos"] if p.get("aprobada") and p["servicio"] in por]
    botones = '<button type="button" value="all" aria-pressed="true">All Projects</button>' + "".join(
        f'<button type="button" value="{e(x["id"])}" aria-pressed="false">{t(x["nombre"])}</button>' for x in servicios) + '<button type="button" value="transformations" aria-pressed="false">Transformations</button>'
    tarjetas = "".join(
        f'<article class="ow-c" id="{e(p["id"])}" data-s="{e(p["servicio"])}"{" data-t" if len(p["fotos"]) == 2 else ""}><div class="ow-i{" dos" if len(p["fotos"]) == 2 else ""}">{"".join(_foto(f, p) for f in p["fotos"])}</div>'
        f'<div class="ow-t"><span class="ow-s">{t(por[p["servicio"]]["nombre"])}</span><h3>{t(p["titulo"])}</h3>{_lugar(p, zonas)}<p>{t(p["texto"])}</p>'
        + (f'<p class="ow-nota">{t(p["nota"])}</p>' if p.get("nota") else "") +
        f'<p class="ow-e"><a href="{e(p["enlace"]["href"])}">{t(p["enlace"]["texto"])}</a><a class="btn v" href="{e(por[p["servicio"]]["estimado"])}#project={e(p["id"])}">Get a Similar Estimate</a></p></div></article>' for p in items)
    return (f'<section class="s ow" id="projects"><div class="wrap">{_enc(s)}<div class="ow-f" role="group" aria-label="Filter projects by service" hidden>{botones}</div>'
            f'<p class="ow-n" role="status"></p><div class="ow-g" data-luz>{tarjetas}</div>'
            f'<p class="center"><button type="button" class="btn v ow-m" hidden>Show all projects</button></p></div></section>{_LUZ}{_SCRIPT}')


def proyectos_de(estimado):
    """Los trabajos aprobados que llevan a esta página de estimado: {id: [título, foto chica]}."""
    serv = {x["id"] for x in GALERIA["servicios"] if x["estimado"].rstrip("/") == estimado.rstrip("/")}
    def foto(p):
        i = p["fotos"][-1]["id"]
        return f"{IMG}trabajos/{i}-sm.webp" if i.startswith("gl-") else IMG + i
    return {p["id"]: [p["titulo"], foto(p)] for p in GALERIA["proyectos"] if p.get("aprobada") and p["servicio"] in serv}


BLOQUES = {"our_work": b_our_work}
CAMPOS = {"our_work": ["titulo"]}
