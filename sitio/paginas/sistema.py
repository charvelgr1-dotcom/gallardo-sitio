"""Páginas de sistema: solicitud de estimado y gracias."""
import glob
import json
import os
from html import escape as e

from ..config import IMG, RAIZ
from ..galeria import proyectos_de
from ..negocio import *
from ..componentes import *
from ..componentes import MASCOTA_DIM
from ..seo import *
from ..estimados import ESTIMADOS

PAGINAS = {}

_SCRIPT_FORMA = """<script>
// La forma avisa su altura, cuándo llegó la solicitud y cuándo terminó el cliente. Solo se acepta un mensaje del origen y de
// la ventana del iframe. generate_lead se envía una vez: al llegar la solicitud (expres, en las formas por división) o al
// terminar. A la página de gracias se va solo al terminar, para no cortar los detalles opcionales.
var enviada=false,fin=false,yaFue=false,forma=document.getElementById("forma");
var ir=function(){if(!fin||yaFue)return;yaFue=true;location.href="/thank-you/";};
window.addEventListener("message",function(ev){
  if(ev.origin!=="https://gallardo-crewday.netlify.app"||ev.source!==forma.contentWindow)return;
  if(!ev.data||ev.data.crewday!=="solicitud")return;
  if(typeof ev.data.alto==="number"&&ev.data.alto>0&&ev.data.alto<5000){forma.style.minHeight="0";forma.style.height=(ev.data.alto+20)+"px";}
  if(ev.data.paso===true&&forma.getBoundingClientRect().top<90)forma.scrollIntoView();
  var termino=ev.data.enviada===true;if(termino)fin=true;
  if((termino||ev.data.expres===true)&&!enviada){enviada=true;if(typeof window.gtag==="function"&&(!window.glAnalitica||window.glAnalitica.activa)){window.gtag("event","generate_lead",Object.assign({form_name:"crewday_estimate",event_callback:ir},(function(){var o=window.glOrigen?window.glOrigen():{},r={};if(o.ciudad)r.origin_city=o.ciudad;if(o.servicio)r.selected_service=o.servicio;return r;})()));if(termino)setTimeout(ir,1000);}else ir();}
  else if(termino)ir();
});
</script>"""


def _script_origen():
    """Solo la forma general (Fase 3.9): le dice a la forma de qué página del sitio llegó el cliente y de qué ciudad, si venía de
    una página de ciudad. La página sale de document.referrer del mismo sitio; la ciudad, de esa página o, si no era de ciudad,
    de la última ciudad visitada en la pestaña (gl-origen). Sin ninguna de las dos no manda nada. Va solo a CrewDay, no a la medición."""
    ciudades = {}
    for a in sorted(glob.glob(os.path.join(RAIZ, "contenido", "ciudades", "*.json"))):
        with open(a, encoding="utf-8") as f:
            c = json.load(f)
        if c.get("estado") == "published":
            ciudades[c["slug"]] = f'{c["nombre"]}, {c["region"]}'
    return """<script>
(function(){var C=""" + json.dumps(ciudades, separators=(",", ":")) + r""",f=document.getElementById("forma"),r=document.referrer,p="",listo=false;
  if(r.indexOf(location.origin+"/")===0)p=r.slice(location.origin.length).split(/[?#]/)[0].replace(/index\.html$/,"");
  // Si la página anterior no era de ciudad, se usa la última ciudad que visitó en esta pestaña (medición por ciudad, gl-origen).
  var s="";try{s=(JSON.parse(sessionStorage.getItem("gl-origen")||"{}")||{}).ciudad||"";}catch(x){}
  var m=/^\/service-areas\/([a-z-]+)\/?$/.exec(p),o={crewday:"origen",pagina:p,ciudad:(m&&C[m[1]])||String(s).slice(0,80)};
  if(!o.pagina&&!o.ciudad)return;
  var manda=function(){f.contentWindow.postMessage(o,"https://gallardo-crewday.netlify.app")};
  f.addEventListener("load",manda);
  window.addEventListener("message",function(ev){if(!listo&&ev.origin==="https://gallardo-crewday.netlify.app"&&ev.source===f.contentWindow){listo=true;manda()}});
})();
</script>"""


def _script_proyecto(ruta):
    """Páginas de estimado por división: si el cliente viene de "Get a Similar Estimate" (#project=<id>), enseña el trabajo que le
    gustó arriba de la forma y se lo dice a CrewDay. Puede quitarlo. Sin # la página queda igual y no se manda nada."""
    return """<script>
(function(){var P=""" + json.dumps(proyectos_de(ruta), separators=(",", ":"), ensure_ascii=False).replace("<", "\\u003c") + r""",f=document.getElementById("forma"),k=(/^#project=([a-z0-9-]+)$/.exec(location.hash)||[])[1],listo=false;
  if(!k||!Object.prototype.hasOwnProperty.call(P,k))return;
  var o={crewday:"origen",pagina:"/our-work/",ciudad:"",proyecto:{nombre:P[k][0],ruta:"/our-work/#"+k}};
  var d=document.createElement("div"),i=document.createElement("img"),p=document.createElement("p"),b=document.createElement("b"),q=document.createElement("button");
  d.className="est-p";i.src=P[k][1];i.alt="";i.width=72;i.height=72;p.textContent="You'd like something similar to:";b.textContent=P[k][0];p.appendChild(b);q.type="button";q.textContent="Remove";q.setAttribute("aria-label","Remove this project");
  d.appendChild(i);d.appendChild(p);d.appendChild(q);f.parentNode.insertBefore(d,f);
  var manda=function(){f.contentWindow.postMessage(o,"https://gallardo-crewday.netlify.app")};
  q.addEventListener("click",function(){o={crewday:"origen",pagina:"",ciudad:""};manda();d.remove();history.replaceState(null,"",location.pathname+location.search);});
  f.addEventListener("load",manda);
  window.addEventListener("message",function(ev){if(!listo&&ev.origin==="https://gallardo-crewday.netlify.app"&&ev.source===f.contentWindow){listo=true;manda();}
    if(ev.origin==="https://gallardo-crewday.netlify.app"&&ev.source===f.contentWindow&&ev.data&&(ev.data.expres===true||ev.data.enviada===true))q.remove();});
})();
</script>"""


def _estimado(h1, texto, forma, nota="", mascota=""):
    return f"""<section class="page-h{" est-h" if mascota else ""}"><div class="wrap">{"<div>" if mascota else ""}<h1>{h1}</h1>
  <p>{texto} Prefer to talk? Call <a href="tel:{TEL}" style="color:#fff;white-space:nowrap">{TEL_TXT}</a>.</p>{"</div>" if mascota else ""}{mascota}</div></section>
<section class="s" style="padding-top:40px"><div class="wrap" style="max-width:760px"><div class="forma-box">
  <iframe id="forma" src="{e(forma)}" title="Estimate request form" loading="eager"></iframe>
</div>
<p style="font-size:14px;color:var(--s);margin-top:14px">If the form doesn't load, <a href="{e(forma)}">open it here</a>.{nota}</p></div></section>
{_SCRIPT_FORMA}"""


_MASCOTA = (f'<img src="{IMG}mascota-estimate-480.webp" srcset="{IMG}mascota-estimate-400.webp 400w, {IMG}mascota-estimate-480.webp 480w, {IMG}mascota-estimate.webp 640w" '
            f'sizes="(max-width:640px) 140px, 230px" width="230" height="{round(230 * MASCOTA_DIM["estimate"][1] / 640)}" alt="Gallardo mascot with a tablet and a measuring wheel" fetchpriority="high">')

PAGINAS["/get-an-estimate"] = ("Get an Estimate | Gallardo Landscaping, LLC",
    "Request a free estimate from Gallardo Landscaping, LLC for lawn mowing, landscaping, hardscaping, fences or snow removal.",
    _estimado("Request an estimate", "Start with your contact information and the services you need. Extra details and photos are optional.", FORMA, mascota=_MASCOTA) + "\n" + _script_origen(), "")

# Una por división (Fase 3.5.0, contenido/estimados.json): misma plantilla con la forma de CrewDay de esa división.
for _x in ESTIMADOS:
    PAGINAS[_x["ruta"]] = (f'{_x["h1"]} | Gallardo Landscaping, LLC', _x["desc"],
        _estimado(e(_x["h1"]), "Start with your contact information and what you need. Extra details and photos are optional.",
                  _x["formulario"], ' Need a different service? <a href="/get-an-estimate/" data-general>Use our general form</a>.', _MASCOTA) + "\n" + _script_proyecto(_x["ruta"]), "")

_MASCOTA_GRACIAS = (f'<img src="{IMG}mascota-gracias-480.webp" srcset="{IMG}mascota-gracias-400.webp 400w, {IMG}mascota-gracias-480.webp 480w, {IMG}mascota-gracias.webp 640w" '
                    f'sizes="(max-width:640px) 230px, 300px" width="300" height="{round(300 * MASCOTA_DIM["gracias"][1] / 640)}" alt="Gallardo mascot giving a thumbs up and holding an envelope with a check mark" fetchpriority="high">')
PAGINAS["/thank-you"] = ("Thank you | Gallardo Landscaping, LLC", "We received your request. Gallardo Landscaping will contact you soon.",
    f"""<section class="page-h est-h gra-h"><div class="wrap"><div><h1>Thanks for reaching out!</h1>
  <p>We received your request. Gallardo Landscaping will contact you shortly. In the meantime, explore our services and recent projects.</p>
  <p><a class="btn" href="/our-work/">See our work</a></p></div>{_MASCOTA_GRACIAS}</div></section>""" + resenas(), "")

# Página 404: no forma parte del sitemap. Se escribe aparte, sin relativos (igual que antes).
PAGINA_404 = ("Page not found | Gallardo Landscaping, LLC", "Page not found",
    '<section class="page-h"><div class="wrap"><h1>Page not found</h1><p>The page you are looking for has moved.</p><p><a class="btn" href="/">Go to the home page</a></p></div></section>', "")
