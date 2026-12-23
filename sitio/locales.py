"""Fase 3.7 (navegación local): trabajos locales, tarjetas de las cuatro divisiones y ciudad de origen.

- Catálogo central: contenido/trabajos-locales.json (solo datos; las fotos nunca se guardan en git).
- Una foto se muestra si está aprobada y su archivo está en fotos/locales/ (publicable), o si el build es la vista
  previa local y el archivo está en la carpeta privada (privado/, ignorada por git). El build de docs/ nunca la usa.
- Las tarjetas de división son enlaces reales (<a href>) a la página principal de cada división, en la misma pestaña.
- La ciudad de origen se guarda en sessionStorage (se borra al cerrar la pestaña), sin datos personales ni parámetros
  en la URL. Ver ATRIBUCION-CREWDAY.md.
"""
import html
import json
import os

from .componentes import e
from .config import IMG, RAIZ

with open(os.path.join(RAIZ, "contenido", "trabajos-locales.json"), encoding="utf-8") as _f:
    CATALOGO = json.load(_f)

FOTOS = {f["id"]: f for f in CATALOGO["fotos"]}
PROYECTOS = {p["id"]: p for p in CATALOGO["proyectos"]}
PRIVADA = os.path.join(RAIZ, CATALOGO["carpeta_privada"])
PUBLICA = os.path.join(RAIZ, "fotos", "locales")
RUTA_IMG = IMG + "locales/"

# Las cuatro divisiones, siempre en este orden (decisión del propietario). Gráficos originales del sitio, sin mascotas.
DIVISIONES = [
    {"id": "lawn-care", "nombre": "Lawn Care", "href": "/lawn-care/", "icono": "lawn-mowing", "alt": "Red lawn mower on fresh grass"},
    {"id": "landscaping", "nombre": "Landscaping", "href": "/landscaping/", "icono": "landscaping", "alt": "Wheelbarrow with mulch, flowers and a shovel"},
    {"id": "fencing", "nombre": "Fencing", "href": "/fence-solution/", "icono": "fence-solutions", "alt": "Wood rail fence with shrubs"},
    {"id": "hardscaping", "nombre": "Hardscaping", "href": "/hardscaping/", "icono": "hardscaping", "alt": "Stone patio with a low wall and steps"},
]
NOMBRE_DIVISION = {d["id"]: d["nombre"] for d in DIVISIONES}

# Página → división, para la atribución (origin_division). Snow Removal no pertenece a ninguna de las cuatro.
PAGINA_DIVISION = {"/lawn-care/": "Lawn Care", "/lawn-mowing/": "Lawn Care", "/aeration-overseeding/": "Lawn Care",
                   "/landscaping/": "Landscaping", "/property-cleanup/": "Landscaping", "/fence-solution/": "Fencing",
                   "/hardscaping/": "Hardscaping"}

_VISTA = False


def configurar(vista=False):
    """Solo la vista previa local puede usar la carpeta privada."""
    global _VISTA
    _VISTA = bool(vista)


def _archivo(f, tam):
    return f[tam]["archivo"]


def visible(fid):
    """La foto se puede mostrar en esta salida."""
    f = FOTOS.get(fid)
    if not f:
        return False
    if f.get("aprobada") is True and all(os.path.exists(os.path.join(PUBLICA, _archivo(f, t))) for t in ("sm", "lg")):
        return True
    return _VISTA and all(os.path.exists(os.path.join(PRIVADA, _archivo(f, t))) for t in ("sm", "lg"))


def de_ciudad(ciudad):
    return [f for f in CATALOGO["fotos"] if f.get("ciudad") == ciudad and visible(f["id"])]


def usadas():
    """Fotos con ciudad que esta salida muestra."""
    return [f for f in CATALOGO["fotos"] if f.get("ciudad") in CATALOGO["ciudades"] and visible(f["id"])]


def archivos_privados_usados():
    """Originales de la carpeta privada que la salida necesita (solo en la vista previa)."""
    return [os.path.join(PRIVADA, _archivo(f, "lg")) for f in usadas() if f.get("aprobada") is not True]


def generar_variantes(destino):
    """Escribe en destino/ los tamaños de cada foto mostrada, desde su original grande. Pillow no copia metadatos."""
    from PIL import Image
    os.makedirs(destino, exist_ok=True)
    for f in usadas():
        origen = os.path.join(PUBLICA if f.get("aprobada") is True else PRIVADA, _archivo(f, "lg"))
        portada = any(c.get("portada") == f["id"] for c in CATALOGO["ciudades"].values())
        with Image.open(origen) as im:
            im = im.convert("RGB")
            for nombre, w, h in variantes(f):
                im.resize((w, h), Image.LANCZOS).save(os.path.join(destino, nombre), "WEBP", quality=CALIDAD, method=4)
            if portada:
                W, H = im.size
                alto = min(H, round(W * 3 / 4))
                arriba = (H - alto) // 2
                c = im.crop((0, arriba, W, arriba + alto))
                for nombre, w, h in variantes(f, recorte=True):
                    c.resize((w, h), Image.LANCZOS).save(os.path.join(destino, nombre), "WEBP", quality=CALIDAD, method=4)


def t(x):
    return html.escape(str(x), quote=False)


# Tamaños que el build genera para cada foto local (WebP, calidad 60, sin metadatos): el navegador baja el más chico que le sirve.
ANCHOS = (480, 800, 1200)
CALIDAD = 60


def variantes(f, recorte=False):
    """[(archivo, ancho, alto)] de una foto, sin pasar del ancho del original grande.
    recorte: versión 4:3 centrada para el encabezado (allí la foto siempre se ve en 4:3)."""
    w, h = f["lg"]["ancho"], f["lg"]["alto"]
    base = f["lg"]["archivo"].rsplit(".", 1)[0].replace("-lg-private", "").replace("-lg", "")
    if recorte:
        h = min(h, round(w * 3 / 4))
        base += "-4x3"
    salida = []
    for a in ANCHOS:
        a2 = min(a, w)
        salida.append((f"{base}-{a2}.webp", a2, round(h * a2 / w)))
        if a2 == w:
            break
    return salida


def _img(f, clase="", sizes="(max-width:640px) 100vw, 380px", carga="lazy", prioridad=False, recorte=False):
    v = variantes(f, recorte)
    extra = ' fetchpriority="high"' if prioridad else f' loading="{carga}"'
    cl = f' class="{clase}"' if clase else ""
    return (f'<img{cl} src="{RUTA_IMG}{e(v[0][0])}" srcset="{", ".join(f"{RUTA_IMG}{e(a)} {w}w" for a, w, _ in v)}" sizes="{sizes}" '
            f'width="{v[0][1]}" height="{v[0][2]}" alt="{e(f["alt"])}" decoding="async"{extra}>')


def foto_portada(ciudad):
    """Foto real para el encabezado de la ciudad, o None (entonces se queda la mascota)."""
    fid = (CATALOGO["ciudades"].get(ciudad) or {}).get("portada")
    if not fid or not visible(fid):
        return ""
    return _img(FOTOS[fid], "foto-h", "(max-width:860px) calc(100vw - 40px), 520px", prioridad=True, recorte=True)


def _boton_foto(f, etiqueta=""):
    """Miniatura que abre la foto grande. Es un botón; sin JavaScript la miniatura se ve igual."""
    pie = f'<span class="tl-et">{t(etiqueta)}</span>' if etiqueta else ""
    g = variantes(f)[-1]
    return (f'<button type="button" class="tl-f" data-grande="{RUTA_IMG}{e(g[0])}" data-ancho="{g[1]}" '
            f'data-alto="{g[2]}" data-alt="{e(f["alt"])}" aria-label="View larger photo: {e(f["titulo"])}">{_img(f)}{pie}</button>')


def _tarjeta_foto(f):
    sub = f["servicio"] if f["servicio"] != f["titulo"] else NOMBRE_DIVISION.get(f["division"], "")
    return (f'<figure class="tl-card" data-division="{e(f["division"])}">{_boton_foto(f)}'
            f'<figcaption><b>{t(f["titulo"])}</b><span>{t(sub)}</span></figcaption></figure>')


def _tarjeta_proyecto(p, completo=False):
    ids = (p["comparacion"] or {}).get("fotos", []) + p.get("mas", [])
    ids = [i for i in dict.fromkeys(ids) if visible(i)]
    if not ids:
        return ""
    etiquetas = dict(zip(p["comparacion"]["fotos"], p["comparacion"]["etiquetas"])) if p.get("comparacion") else {}
    divs = sorted({FOTOS[i]["division"] for i in ids})
    principal = [i for i in ids[:2]]
    resto = len(ids) - len(principal)
    fotos = "".join(_boton_foto(FOTOS[i], etiquetas.get(i, "")) for i in principal)
    serv = " · ".join(dict.fromkeys(FOTOS[i]["servicio"] for i in ids))
    if completo and resto > 0:  # galería: las vistas adicionales del mismo proyecto, en miniatura
        fotos += '<div class="tl-mini">' + "".join(_boton_foto(FOTOS[i]) for i in ids[2:]) + "</div>"
        mas = ""
    else:
        mas = f'<a class="tl-mas" href="#photos">+{resto} more {"photo" if resto == 1 else "photos"} in the gallery</a>' if resto > 0 else ""
    return (f'<figure class="tl-card tl-proy" data-division="{" ".join(divs)}" data-proyecto="{e(p["id"])}">'
            f'<div class="tl-par n{len(principal)}">{fotos}</div>'
            f'<figcaption><b>{t(p["titulo"])}</b><span>{t(serv)}</span><small>{t(p["texto"])}</small>{mas}</figcaption></figure>')


def _destacado(x):
    if x in PROYECTOS:
        return _tarjeta_proyecto(PROYECTOS[x])
    return _tarjeta_foto(FOTOS[x]) if visible(x) else ""


def _agrupar(fotos):
    """Galería: las fotos de un proyecto confirmado van juntas; no se inventan relaciones."""
    usadas, salida = set(), []
    for f in fotos:
        if f["id"] in usadas:
            continue
        p = next((p for p in CATALOGO["proyectos"] if p["ciudad"] == f["ciudad"]
                  and f["id"] in (p["comparacion"] or {}).get("fotos", []) + p.get("mas", [])), None)
        if p:
            ids = (p["comparacion"] or {}).get("fotos", []) + p.get("mas", [])
            usadas.update(ids)
            salida.append(("p", p))
        else:
            usadas.add(f["id"])
            salida.append(("f", f))
    return salida


def b_trabajos_locales(s, ctx=None):
    """Trabajos reales de la ciudad antes de las tarjetas de división. Sin fotos visibles, la sección no existe."""
    ciudad = s["ciudad"]
    fotos = de_ciudad(ciudad)
    if not fotos:
        return ""
    destacados = "".join(_destacado(x) for x in (CATALOGO["ciudades"].get(ciudad) or {}).get("destacados", []))
    nombre = s["nombre"]
    grupos = _agrupar(fotos)
    galeria = "".join(_tarjeta_proyecto(x, completo=True) if k == "p" else _tarjeta_foto(x) for k, x in grupos)
    divs = [d for d in DIVISIONES if any(f["division"] == d["id"] for f in fotos)]
    filtros = ('<div class="tl-filtros" role="group" aria-label="Filter photos by service" hidden>'
               '<button type="button" aria-pressed="true" data-filtro="">All</button>'
               + "".join(f'<button type="button" aria-pressed="false" data-filtro="{d["id"]}">{t(d["nombre"])}</button>' for d in divs) + "</div>")
    intro = f'<p class="lead">{t(s["intro"])}</p>' if s.get("intro") else ""
    aviso = ('<p class="tl-aviso">Private preview: these photos are not approved for publication yet.</p>'
             if any(f.get("aprobada") is not True for f in fotos) else "")
    return (f'<section class="s alt tl-sec" id="our-work" data-ciudad="{e(ciudad)}"><div class="wrap"><h2>{t(s.get("titulo") or "Our work in " + nombre)}</h2>'
            f'{intro}{aviso}'
            f'<div class="tl-grid">{destacados}</div>'
            f'<details class="tl-todas" id="photos"><summary>See all {len(fotos)} photos in {t(nombre)}</summary>'
            f'{filtros}<div class="tl-grid tl-gal">{galeria}</div></details></div></section>')


def b_divisiones_zona(s, ctx=None):
    """Las cuatro divisiones, siempre en el mismo orden, con un texto propio de la ciudad. Toda la tarjeta es un enlace."""
    textos = s["textos"]
    tarjetas = "".join(
        f'<li><a class="dz dz-{d["id"]}" href="{d["href"]}" data-division-click="{d["id"]}">'
        f'<img src="{IMG}icono-{d["icono"]}-150.webp" srcset="{IMG}icono-{d["icono"]}-150.webp 150w, {IMG}icono-{d["icono"]}-300.webp 300w" '
        f'sizes="88px" width="88" height="88" alt="" loading="lazy" decoding="async">'
        f'<span class="dz-t"><b>{t(d["nombre"])}</b><span class="dz-d">{t(textos[d["id"]])}</span>'
        f'<span class="dz-e">Explore Services <span aria-hidden="true">›</span></span></span></a></li>'
        for d in DIVISIONES)
    return (f'<section class="s dz-sec"><div class="wrap"><h2>{t(s["titulo"])}</h2>'
            + (f'<p class="lead">{t(s["intro"])}</p>' if s.get("intro") else "")
            + f'<ul class="dz-grid">{tarjetas}</ul></div></section>')


def b_por_que(s, ctx=None):
    """Por qué Gallardo: pocas razones, todas tomadas de datos que el sitio ya publica."""
    items = "".join(f'<li><b>{t(i["titulo"])}</b> {t(i["texto"])}</li>' for i in s["items"])
    return f'<section class="s porque"><div class="wrap"><h2>{t(s["titulo"])}</h2><ul class="pq">{items}</ul></div></section>'


def tarjetas_ciudades(ciudades):
    """Service Areas: tarjeta con foto por ciudad, solo cuando hay foto visible."""
    items = []
    for c in ciudades:
        fid = (CATALOGO["ciudades"].get(c["id"]) or {}).get("portada")
        if not fid or not visible(fid):
            return ""
        n = len(de_ciudad(c["id"]))
        items.append(f'<li><a class="cz" href="/{e(c["pagina"])}/" data-ciudad="{e(c["id"])}">{_img(FOTOS[fid], sizes="(max-width:860px) calc(100vw - 40px), 360px", recorte=True)}'
                     f'<span><b>{t(c["nombre"])}, {e(c["estado"])} <span aria-hidden="true">›</span></b>'
                     f'<small>{n} local {"photo" if n == 1 else "photos"}</small></span></a></li>')
    return f'<ul class="cz-grid">{"".join(items)}</ul>'


# Galería: filtros por división y foto grande en un <dialog>. Eventos gallery_open y project_view (sin datos personales).
SCRIPT_GALERIA = """<script>(function(){var s=document.querySelector('.tl-sec');if(!s)return;var c=s.getAttribute('data-ciudad');
function g(n,p){var A=window.glAnalitica;if(A&&!A.activa)return;if(typeof window.gtag==='function')window.gtag('event',n,p);}
var d=s.querySelector('.tl-todas'),f=s.querySelector('.tl-filtros');if(f)f.hidden=false;
s.addEventListener('click',function(ev){if(ev.target.closest('a[href="#photos"]')&&d)d.open=true;});if(d&&location.hash==='#photos')d.open=true;
if(d)d.addEventListener('toggle',function(){if(d.open)g('gallery_open',{service_area:c,gallery_type:'city_photos'});});
if(f)f.addEventListener('click',function(ev){var b=ev.target.closest('button');if(!b)return;var v=b.getAttribute('data-filtro');
[].forEach.call(f.querySelectorAll('button'),function(x){x.setAttribute('aria-pressed',x===b?'true':'false');});
[].forEach.call(s.querySelectorAll('.tl-gal .tl-card'),function(x){x.hidden=!!v&&(' '+x.getAttribute('data-division')+' ').indexOf(' '+v+' ')<0;});});
var dl=document.createElement('dialog');dl.className='tl-dl';dl.setAttribute('aria-label','Photo');
dl.innerHTML='<button type="button" class="tl-x" aria-label="Close photo">×</button><img alt="">';document.body.appendChild(dl);
var im=dl.querySelector('img'),ab=null;dl.querySelector('.tl-x').addEventListener('click',function(){dl.close();});
dl.addEventListener('click',function(ev){if(ev.target===dl)dl.close();});dl.addEventListener('close',function(){im.removeAttribute('src');if(ab)ab.focus();});
s.addEventListener('click',function(ev){var b=ev.target.closest('.tl-f');if(!b||typeof dl.showModal!=='function')return;ab=b;
im.src=b.getAttribute('data-grande');im.width=+b.getAttribute('data-ancho');im.height=+b.getAttribute('data-alto');im.alt=b.getAttribute('data-alt');dl.showModal();
var p=b.closest('[data-proyecto]');if(p)g('project_view',{project_slug:p.getAttribute('data-proyecto'),service_area:c});
else g('gallery_open',{service_area:c,gallery_type:'photo'});});})();</script>"""


def script_origen(servicios, publicadas=None):
    """Ciudad de origen y recorrido de la sesión (una sola copia por página, sin datos personales).
    servicios: ruta → nombre público del servicio (catálogo)."""
    div = {r: n for r, n in PAGINA_DIVISION.items() if publicadas is None or r in publicadas}
    datos = json.dumps({"d": div, "s": servicios}, ensure_ascii=False, separators=(",", ":"))
    return ("<script>(function(){var K='gl-origen',M=" + datos + ",p=location.pathname.replace(/index\\.html$/,'');"
            # En la vista previa las rutas son relativas al disco: se normalizan con el atributo data-gl-ruta del body.
            "p=document.body.getAttribute('data-gl-ruta')||p;"
            "function L(){try{return JSON.parse(sessionStorage.getItem(K)||'{}')||{};}catch(x){return {};}}"
            "function G(o){try{sessionStorage.setItem(K,JSON.stringify(o));}catch(x){}}"
            "var o=L(),b=document.body,c=b.getAttribute('data-gl-ciudad');"
            # Visitar otra página local cambia la ciudad de origen (cambio manual de ciudad).
            "if(c){var x=c.split('|');o.origin_city=x[0];o.origin_state=x[1];o.landing_page=p;}"
            "if(M.d[p])o.origin_division=M.d[p];if(M.s[p])o.selected_service=M.s[p];"
            "if(/^\\/get-an-estimate\\//.test(p))o.conversion_page=p;"
            "if(o.origin_city||o.origin_division||o.selected_service)G(o);"
            "window.glOrigen=function(){return L();};})();</script>")
