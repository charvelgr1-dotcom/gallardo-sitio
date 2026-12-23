"""Plantilla base de cada página: <head>, cabecera, pie y datos estructurados."""
import html, json, re
from .config import IMG, GA4_ID, GA4_RESPETAR_GPC, GA4_SIGNALS, GA4_ANUNCIOS
from .negocio import *
from .componentes import *
from .seo import *
from . import esquema
from . import divisiones
from . import estimados
from . import locales
from .config import RAIZ as _RAIZ
import os as _os

# Fase 3.7: nombre público (migas) de cada página de servicio, para selected_service (sin datos personales).
_SERV = {}
for _a in sorted(_os.listdir(_os.path.join(_RAIZ, "contenido", "servicios"))):
    with open(_os.path.join(_RAIZ, "contenido", "servicios", _a), encoding="utf-8") as _f:
        _x = json.load(_f)
    _SERV["/" + _x["slug"] + "/"] = _x.get("migas") or _x["slug"]
# Las páginas principales de división no son un "servicio elegido": esas cuentan como origin_division.
# Solo rutas publicadas: salida.escribir_sitio fija RUTAS_PUBLICADAS antes de generar.
RUTAS_PUBLICADAS = set()


def _script_origen():
    pub = {r.rstrip("/") + "/" for r in RUTAS_PUBLICADAS}
    return locales.script_origen({r: n for r, n in _SERV.items() if r in pub and r not in {d["href"] for d in locales.DIVISIONES}}, pub)

# Snippet de GA4 (Fase 3.2). Una sola etiqueta por página, carga asíncrona.
# - Respeta Global Privacy Control: si el navegador lo envía, GA4 no se carga.
# - Consent Mode: almacenamiento de anuncios denegado; solo analítica.
# - Sin Google Signals ni personalización de anuncios.
# - window.gtag||: no sustituye un gtag que ya exista (evita duplicados y permite las pruebas).
def ga4_head(gid=None):
    gid = GA4_ID if gid is None else gid
    if not gid:
        return ""
    js = _GA4_CONTROL.replace("__ID__", gid).replace("__GPC__", "true" if GA4_RESPETAR_GPC else "false")
    js = js.replace("__SIGNALS__", "true" if GA4_SIGNALS else "false").replace("__ANUNCIOS__", "true" if GA4_ANUNCIOS else "false")
    return "<script>" + js + "</script>\n"


# Controlador de GA4 (Fase 3.2). Decide al cargar si se mide y ofrece activar/desactivar desde Cookie Preferences.
# - Global Privacy Control: no se carga nunca (si respetar_gpc es verdadero).
# - Preferencia del visitante en localStorage ("gl-analytics" = "granted" | "denied"); sin preferencia, se mide.
# - Al desactivar: preferencia "denied", señal oficial window['ga-disable-ID'], consentimiento denegado y borrado de
#   las cookies _ga, _ga_*, _gid y _gat accesibles desde el sitio.
# - URL hacia GA4: ruta sin parámetros salvo una lista explícita; valores con correo o teléfono se descartan;
#   rutas con correo o números largos se sustituyen por /redacted/. Procedencia: solo sitio y ruta.
_GA4_CONTROL = r"""window.glAnalitica=(function(){var ID='__ID__',K='gl-analytics',A={id:ID,gpc:__GPC__&&navigator.globalPrivacyControl===true,activa:false,cargada:false};
var P=['utm_source','utm_medium','utm_campaign','utm_term','utm_content'],T=['gclid','gbraid','wbraid'];
function dec(v){try{return decodeURIComponent(v);}catch(e){return v;}}
function personal(v){v=dec(v);return /@/.test(v)||/\d[\d\s().+-]{5,}\d/.test(v);}
function ruta(p){return personal(p)?'/redacted/':p;}
function L(u,c){try{var x=new URL(u),q=new URLSearchParams();if(c){P.forEach(function(k){var v=x.searchParams.get(k);if(v&&v.length<=100&&!personal(v))q.set(k,v);});
T.forEach(function(k){var v=x.searchParams.get(k);if(v&&/^[A-Za-z0-9_-]{10,200}$/.test(v))q.set(k,v);});}
var t=q.toString();return x.origin+ruta(x.pathname)+(t?'?'+t:'');}catch(e){return undefined;}}
function guardar(v){try{localStorage.setItem(K,v);}catch(e){}}
function borrar(){var h=location.hostname,pa=h.split('.'),d=['',h,'.'+h];if(pa.length>2)d.push('.'+pa.slice(-2).join('.'));
document.cookie.split(';').forEach(function(c){var n=c.split('=')[0].trim();if(/^(_ga|_gid|_gat)/.test(n))d.forEach(function(x){document.cookie=n+'=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/'+(x?'; domain='+x:'');});});}
A.limpiar=L;
A.cargar=function(){if(A.gpc)return;window['ga-disable-'+ID]=false;A.activa=true;
if(A.cargada){if(window.gtag)window.gtag('consent','update',{analytics_storage:'granted'});return;}
window.dataLayer=window.dataLayer||[];window.gtag=window.gtag||function(){dataLayer.push(arguments);};
gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'granted'});
gtag('js',new Date());
gtag('config',ID,{allow_google_signals:__SIGNALS__,allow_ad_personalization_signals:__ANUNCIOS__,page_location:L(location.href,true),page_referrer:document.referrer?L(document.referrer,false):undefined});
var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+ID;document.head.appendChild(s);A.cargada=true;};
A.activar=function(){if(A.gpc)return false;guardar('granted');A.cargar();return true;};
A.desactivar=function(){guardar('denied');A.activa=false;window['ga-disable-'+ID]=true;if(A.cargada&&window.gtag)window.gtag('consent','update',{analytics_storage:'denied'});borrar();return true;};
var pref=null;try{pref=localStorage.getItem(K);}catch(e){}
if(A.gpc||pref==='denied'){window['ga-disable-'+ID]=true;if(pref==='denied')borrar();}else A.cargar();
return A;})();"""


# Cookie Preferences: botón discreto en el pie y cuadro de diálogo nativo (accesible con teclado).
# El botón está oculto hasta que el script confirma que hay controlador de GA4.
_PREFERENCIAS_HTML = """<dialog id="gl-cookies" aria-labelledby="gl-cookies-t"><form method="dialog">
<h2 id="gl-cookies-t">Cookie Preferences</h2>
<p>We use Google Analytics cookies to understand how visitors use our website. We do not use cookies for advertising.</p>
<p class="gl-gpc" hidden>Your browser is sending a Global Privacy Control signal, so analytics stay off on this website.</p>
<label class="gl-op"><input type="checkbox" id="gl-cookies-a"> Allow analytics cookies</label>
<p class="gl-ok" role="status" aria-live="polite"></p>
<p class="gl-bt"><button type="button" class="btn" id="gl-cookies-g">Save preferences</button> <button value="cerrar" class="btn o">Close</button></p>
</form></dialog>
<script>(function(){var A=window.glAnalitica,b=document.getElementById('gl-cookies-b'),d=document.getElementById('gl-cookies');if(!A||!b||!d||!d.showModal)return;
var c=document.getElementById('gl-cookies-a'),ok=d.querySelector('.gl-ok');b.hidden=false;
b.addEventListener('click',function(){c.checked=A.activa;c.disabled=A.gpc;d.querySelector('.gl-gpc').hidden=!A.gpc;ok.textContent='';d.showModal();});
document.getElementById('gl-cookies-g').addEventListener('click',function(){if(A.gpc){ok.textContent='Analytics stay off because of your Global Privacy Control signal.';return;}
if(c.checked)A.activar();else A.desactivar();ok.textContent=c.checked?'Saved. Analytics are on.':'Saved. Analytics are off and analytics cookies were removed.';});})();</script>"""


GA4_HEAD = ga4_head()
ZONAS = ("Service Areas", "/service-areas")  # Fase 3.7

# Rutas de páginas de servicio, para el evento service_click. salida.escribir_sitio las fija antes de generar.
RUTAS_SERVICIO = []

# Eventos sin datos personales: solo nombres de servicio, plataforma, ubicación del enlace y slug del proyecto.
_SCRIPT_EVENTOS = r"""<script>
// Eventos de GA4 sin datos personales. Solo se envían si gtag existe (no existe con Global Privacy Control).
(function(){var S=__SERVICIOS__;
function g(n,p){var A=window.glAnalitica;if(A&&!A.activa)return;if(typeof window.gtag==="function")window.gtag("event",n,p||{});}
function donde(a){return a.closest("header")?"header":a.closest("footer")?"footer":"content";}
function plataforma(h){if(/thumbtack\.com/.test(h))return "thumbtack";if(/nextdoor\.com/.test(h))return "nextdoor";if(/(maps\.google\.|google\.com\/maps|g\.page)/.test(h))return "google";return "";}
var b=document.body,v=b.getAttribute("data-ga-vista");
if(v==="service_view")g("service_view",{service_name:b.getAttribute("data-ga-valor")});
else if(v==="project_view")g("project_view",{project_slug:b.getAttribute("data-ga-valor")});
else if(v==="about_us_view")g("about_us_view");
else if(v==="service_area_view")g("service_area_view",{service_area:b.getAttribute("data-ga-valor")});
function O(){var o=window.glOrigen?window.glOrigen():{};return o.origin_city?{origin_city:o.origin_city,origin_state:o.origin_state}:{};}
document.addEventListener("click",function(ev){var a=ev.target.closest&&ev.target.closest("a[href]");if(!a)return;var h=a.getAttribute("href")||"",l=donde(a);
var dc=a.getAttribute("data-division-click");
if(dc){g("division_click",Object.assign({destination_division:dc,link_location:"service_area_cards"},O()));return;}
if(h.indexOf("tel:")===0)g("click_to_call",Object.assign({link_location:l},O()));
else if(h.indexOf("/get-an-estimate")===0)g("estimate_click",Object.assign({link_location:l},O()));
else if(S.indexOf(h.replace(/\/?$/,"/"))!==-1)g("service_click",{service_name:h.replace(/\//g,""),link_location:l});
else{var pf=plataforma(h);if(pf)g("review_platform_click",{platform:pf,link_location:l});}});})();
</script>"""


def _vista_ga(ruta, meta):
    tipo = (meta or {}).get("tipo")
    if tipo == "servicio":
        return ("service_view", ruta.strip("/"))
    if tipo == "proyecto":
        return ("project_view", ruta.strip("/").split("/")[-1])
    if tipo == "ciudad":  # Fase 3.7: visita a una página local
        return ("service_area_view", ruta.strip("/").split("/")[-1])
    if ruta.rstrip("/") == "/about-us":
        return ("about_us_view", "")
    return ("", "")

def _con_divisiones(ruta, cuerpo, ga_head, eventos):
    """Fase 3.4.5: medición por división (solo cuando hay alguna división activa)."""
    grupo = divisiones.grupo(ruta)
    ga_head = ga_head.replace("gtag('config',ID,{", f"gtag('config',ID,{{content_group:'{grupo}',", 1)
    # Todos los eventos llevan division_name; los enlaces del selector envían division_switch (y no service_click).
    eventos = eventos.replace('function g(n,p){var A=window.glAnalitica;if(A&&!A.activa)return;',
        'var DV=document.body.getAttribute("data-ga-division")||"' + divisiones.PRINCIPAL + '";'
        'function g(n,p){var A=window.glAnalitica;if(A&&!A.activa)return;p=p||{};p.division_name=DV;', 1)
    eventos = eventos.replace('var b=document.body,v=b.getAttribute("data-ga-vista");',
        'var b=document.body,v=b.getAttribute("data-ga-vista");'
        # Atribución de la sesión (solo con analítica permitida; sin datos personales): "gl-div" es el grupo de la última
        # página vista antes del formulario (último toque) y "gl-div-entrada" el de la primera página de la sesión.
        # El formulario y la página de gracias no cuentan: no pisan la división que llevó al visitante hasta ahí.
        'if(!/^\\/(get-an-estimate|thank-you)(\\/|$)/.test(location.pathname.replace(/\\/index\\.html$/,"/"))){var A0=window.glAnalitica;if(A0&&A0.activa){try{'
        'sessionStorage.setItem("gl-div",DV);if(!sessionStorage.getItem("gl-div-entrada"))sessionStorage.setItem("gl-div-entrada",DV);}catch(x){}}}', 1)
    eventos = eventos.replace('var h=a.getAttribute("href")||"",l=donde(a);',
        'var h=a.getAttribute("href")||"",l=donde(a);var dd=a.getAttribute("data-dv-destino");'
        'if(dd){g("division_switch",{source_division:DV,destination_division:dd,link_location:a.closest(".dv-sel")?"all_services":a.closest("header")?"home_icon":a.closest(".dv-barra")?"top_bar":"footer"});return;}', 1)
    if 'data-ga-ubicacion="' in cuerpo or divisiones.de_ruta(ruta):
        if 'a.getAttribute("data-ga-ubicacion")' not in eventos:
            eventos = eventos.replace('function donde(a){return ', 'function donde(a){return a.getAttribute("data-ga-ubicacion")||(', 1).replace(
                '"footer":"content";}', '"footer":"content");}', 1)
    if ruta == "/":
        cuerpo = cuerpo.replace('<section class="s"><div class="wrap"><div class="center"><span class="eyebrow">Services</span>',
                                '<section class="s" id="services"><div class="wrap"><div class="center"><span class="eyebrow">Services</span>', 1)
    # Atribución hasta el formulario compartido: generate_lead lleva la última división visitada en la sesión.
    leer = lambda k: ('(function(){try{return sessionStorage.getItem("' + k + '")||"' + divisiones.PRINCIPAL
                      + '";}catch(x){return "' + divisiones.PRINCIPAL + '";}})()')
    cuerpo = cuerpo.replace('{form_name:"crewday_estimate",',
        '{form_name:"crewday_estimate",division_name:' + (json.dumps(grupo) if ruta in estimados.RUTAS else leer("gl-div")) + ',entry_division:' + leer("gl-div-entrada") + ',', 1)
    return cuerpo, ga_head, eventos

def pagina(ruta, titulo, desc, cuerpo, *, activa="", meta=None, con_analitica=True):
    meta = meta or {"indexable": ruta not in ("/thank-you", "/404"), "nombre": None}
    indexable = meta["indexable"]
    nav = "".join(f'<a href="{h}/"{" class=on" if h == activa else ""}>{e(t)}</a>' for t, h in MENU)
    # Fase 3.7: Service Areas va en el menú del celular y, en computadora, solo cuando la pantalla tiene espacio (clase "za").
    zonas_nav = f'<a class="za{" on" if activa.startswith(ZONAS[1]) else ""}" href="{ZONAS[1]}/">{ZONAS[0]}</a>'
    nav = nav.replace('<a href="/about-us/"', zonas_nav + '<a href="/about-us/"', 1)
    horas = "".join(f"<tr><td>{d}</td><td>{h}</td></tr>" for d, h in HORAS)
    canon = SITIO + (ruta if ruta == "/" else ruta + "/")
    # Gracias y 404 no se indexan; las demás páginas llevan canonical absoluta a su URL final.
    canon_tag = f'<link rel="canonical" href="{canon}">' if indexable else '<meta name="robots" content="noindex, nofollow">'
    # Datos estructurados (Fase 3.3): una entidad #business en la portada; el resto la referencia por @id.
    ld_html = esquema.html(esquema.bloques(ruta, titulo, desc, canon, meta))
    vista_ga, valor_ga = _vista_ga(ruta, meta)
    cuerpo_attrs = (f' data-ga-vista="{vista_ga}"' + (f' data-ga-valor="{e(valor_ga)}"' if valor_ga else "")) if vista_ga else ""
    # Fase 3.7: ruta pública (la vista previa usa rutas de disco) y ciudad de la página local, para la ciudad de origen.
    gl = f' data-gl-ruta="{"/" if ruta == "/" else ruta + "/"}"'
    if (meta or {}).get("ciudad"):
        gl += f' data-gl-ciudad="{e(meta["ciudad"][0])}|{e(meta["ciudad"][1])}"'
    cuerpo_attrs = gl + cuerpo_attrs
    con_ga = bool(GA4_ID) and con_analitica
    boton_cookies = ' · <button type="button" class="link-btn" id="gl-cookies-b" hidden>Cookie Preferences</button>' if con_ga else ""
    dialogo_cookies = _PREFERENCIAS_HTML if con_ga else ""
    eventos = _SCRIPT_EVENTOS.replace("__SERVICIOS__", json.dumps([r + "/" for r in RUTAS_SERVICIO]))
    # Fase 3.4.3-B: un botón puede declarar su ubicación (data-ga-ubicacion, por ejemplo spring_cleanup) y se envía
    # como link_location. Solo cambia el script de las páginas que lo usan; las demás quedan idénticas.
    if 'data-ga-ubicacion="' in cuerpo:
        eventos = eventos.replace('function donde(a){return ', 'function donde(a){return a.getAttribute("data-ga-ubicacion")||(', 1).replace(
            '"footer":"content";}', '"footer":"content");}', 1)
    # Partes comunes (Fase 3.4.5): sin división activa quedan exactamente como antes.
    hic_txt = f" PA Home Improvement Contractor Registration {HIC_PA}." if HIC_PA else ""
    og_html = f"""<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{canon}">"""
    img_html = f"""<meta property="og:site_name" content="{e(NOMBRE)}"><meta property="og:locale" content="en_US"><meta property="og:image" content="{SITIO}{IMG}compartir.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(NOMBRE)}: lawn care and landscaping in Chester County, PA and New Castle County, DE">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(titulo)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{SITIO}{IMG}compartir.png">"""
    casa = "" if ruta == "/" else "\n  " + divisiones.casita()  # en la portada no hace falta: ya se está ahí
    cabecera_html = f"""<header class="top"><div class="wrap">
  <a class="logo" href="/" aria-label="{e(NOMBRE)} home"><img src="{IMG}logo-242.webp" alt="{e(NOMBRE)} logo" width="121" height="46"></a>{casa}
  <nav class="m" id="menu">{nav}</nav>
  <a class="tel" href="tel:{TEL}">{TEL_TXT}</a>
  <a class="btn" href="/get-an-estimate/">Get an Estimate</a>
  <button class="burger" aria-label="Menu" aria-controls="menu" aria-expanded="false" onclick="var m=document.getElementById('menu');m.classList.toggle('abierto');this.setAttribute('aria-expanded',m.classList.contains('abierto'))"><span></span><span></span><span></span></button>
</div></header>"""
    pie_html = f"""<footer><div class="wrap">
  <div class="grid">
    <div><h2>{e(NOMBRE)}</h2><p>Lawn care, landscaping, hardscaping, fences and snow removal for homes and businesses in Chester County, PA and New Castle County, DE.</p>
      <p><a class="btn" href="/get-an-estimate/">Get an Estimate</a></p></div>
    <div><h2>Contact</h2><ul><li><a href="tel:{TEL}">{TEL_TXT}</a></li><li><a href="mailto:{CORREO}">{CORREO}</a></li>
      <li class="area">{e(AREA_TEXTO)}</li><li><a href="https://www.facebook.com/Gallardoservice/" rel="noopener">Facebook</a> · <a href="https://maps.google.com/?cid=1721833662391659041" rel="noopener">Google</a></li></ul></div>
    <div><h2>Business hours</h2><table class="hrs">{horas}</table></div>
    <div><h2>Links</h2><ul>{"".join(f'<li><a href="{h}/">{e(t)}</a></li>' for t, h in MENU)}<li><a href="{ZONAS[1]}/">{ZONAS[0]}</a></li><li><a href="{HUB}" rel="noopener">Client Login</a></li></ul></div>
  </div>
  <div class="bottom"><span>© 2026 {e(NOMBRE)}. All rights reserved.{hic_txt}</span><span><a href="/privacy-policy/">Privacy Policy</a> · <a href="/terms-and-conditions/">Terms &amp; Conditions</a>{boton_cookies}</span></div>
</div></footer>"""
    estilo_div = script_div = ""
    ga_head = GA4_HEAD if con_analitica else ''
    if divisiones.hay_activas():
        cuerpo, ga_head, eventos = _con_divisiones(ruta, cuerpo, ga_head, eventos)
        dv = divisiones.de_ruta(ruta)
        if dv:
            so = divisiones.social(dv, SITIO)
            og_html = (f'<meta property="og:title" content="{e(so["titulo"])}"><meta property="og:description" content="{e(so["descripcion"])}">'
                       f'<meta property="og:type" content="website"><meta property="og:url" content="{canon}">')
            img_html = (f'<meta property="og:site_name" content="{e(NOMBRE)}"><meta property="og:locale" content="en_US"><meta property="og:image" content="{so["imagen"]}">'
                        f'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(so["alt"])}">\n'
                        f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(so["titulo"])}"><meta name="twitter:description" content="{e(so["descripcion"])}"><meta name="twitter:image" content="{so["imagen"]}">')
            cabecera_html = divisiones.cabecera(dv, cuerpo, TEL, TEL_TXT)
            contacto = f"""<div><h2>Contact</h2><ul><li><a href="tel:{TEL}">{TEL_TXT}</a></li><li><a href="mailto:{CORREO}">{CORREO}</a></li>
      <li class="area">{e(AREA_TEXTO)}</li><li><a href="https://www.facebook.com/Gallardoservice/" rel="noopener">Facebook</a> · <a href="https://maps.google.com/?cid=1721833662391659041" rel="noopener">Google</a></li></ul></div>""".replace('</ul></div>', f'<li><a href="{HUB}" rel="noopener">Client Login</a></li></ul></div>')
            cierre = f"""  <div class="bottom"><span>© 2026 {e(NOMBRE)}. All rights reserved.{hic_txt}</span><span><a href="/privacy-policy/">Privacy Policy</a> · <a href="/terms-and-conditions/">Terms &amp; Conditions</a>{boton_cookies}</span></div>""".replace(f'All rights reserved.', f'All rights reserved. {e(dv["nombre"])} is a division of {e(NOMBRE)}.')
            pie_html = divisiones.pie(dv, contacto, horas, cierre)
            estilo_div = divisiones.estilos(dv) + "\n"
            script_div = "\n" + divisiones.SCRIPT_MENU
            cuerpo_attrs = f' class="dv dv-{dv["id"]} dv-int-{divisiones.integracion(dv)}" data-ga-division="{dv["id"]}"' + cuerpo_attrs
    return estimados.enlazar(ruta, f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
{canon_tag}
{og_html}
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="/img/favicon-48.png" type="image/png"><link rel="apple-touch-icon" href="/img/favicon.png">
{img_html}
<link rel="preload" href="/fuentes/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fuentes/poppins-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/estilo.css">
{ld_html}
{estilo_div}{ga_head}</head>
<body{cuerpo_attrs}>
{cabecera_html}
<main>
{cuerpo}
</main>
{pie_html}
{dialogo_cookies}{_script_origen()}{eventos}{script_div}{locales.SCRIPT_GALERIA if 'class="s alt tl-sec"' in cuerpo else ""}
</body>
</html>
""")

def relativos(txt, ruta, vista):
    if not vista: return txt
    sube = "../" * (0 if ruta == "/" else ruta.strip("/").count("/") + 1)
    def rel(p):
        # Fase 3.4.5: conserva el fragmento (#ancla) al convertir la ruta.
        p, _, frag = p.partition("#")
        p = p.lstrip("/")
        if p == "" or p.endswith("/"): p += "index.html"
        elif "." not in p.split("/")[-1]: p += "/index.html"
        return sube + p + ("#" + frag if frag else "")
    def r(m):
        at, p = m.group(1), m.group(2)
        if p.startswith("//"): return m.group(0)
        return f'{at}="{rel(p)}"'
    txt = re.sub(r'(href|src)="(/[^"]*)"', r, txt)
    # srcset: cada candidato con ruta absoluta del sitio también se vuelve relativo (vista previa sin servidor).
    txt = re.sub(r'srcset="([^"]*)"', lambda m: 'srcset="' + re.sub(r'(?<![\w/])/(?!/)([^\s,]+)', lambda x: rel("/" + x.group(1)), m.group(1)) + '"', txt)
    # Fase 3.4.5.1: fondos de los estilos incrustados (texturas de división) también relativos.
    txt = txt.replace("url(/img/", f"url({sube}img/")
    return txt.replace('location.href="/thank-you/"', f'location.href="{sube}thank-you/index.html"')
