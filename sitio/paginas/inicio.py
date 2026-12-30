"""Página de inicio (/)."""
from ..config import IMG
from ..negocio import *
from ..componentes import *
from ..bloques import _fotos_trabajo
from ..cobertura import _LUZ
from ..seo import *
from ..estadisticas import bloque_portada
from ..reputacion import html_reputacion_compacta, botones

PAGINAS = {}

# Tarjetas de servicios: datos en contenido/portada-servicios.json (icono de portada, sin mascota).
# La mascota de cada servicio (service_mascot) se usa solo en su página individual.
import json as _json, os as _os
from ..config import RAIZ as _RAIZ

with open(_os.path.join(_RAIZ, "contenido", "portada-servicios.json"), encoding="utf-8") as _f:
    TARJETAS_SERVICIOS = _json.load(_f)["tarjetas"]


def _tarjeta(t):
    ic = t["home_icon"]
    # alt vacío: el icono es decorativo; el nombre del servicio ya está en el título de la tarjeta.
    return (f'<a class="card serv" href="{t["enlace"]}/"><img class="serv-ic" src="{IMG}{ic["archivo_1x"]}" '
            f'srcset="{IMG}{ic["archivo_1x"]} 150w, {IMG}{ic["archivo"]} 300w" sizes="150px" '
            f'width="150" height="150" alt="" loading="lazy"><h3>{e(t["titulo"])}</h3><p>{e(t["texto"])}</p></a>')


serv_html = "".join(_tarjeta(t) for t in TARJETAS_SERVICIOS)

# Trabajos de la portada (dic 2026): selección comercial del propietario, con visor.
FOTOS_PORTADA = _fotos_trabajo([
    {"id": "gl-246", "pie": "Fresh mulch in Chadds Ford, PA", "alt": "Curved front bed with black mulch beside a paver walk and a red door", "sm": [720, 540]},
    {"id": "gl-187", "pie": "Double gate in Oxford, PA", "alt": "Finished double wood gate across a driveway", "sm": [720, 540]},
    {"id": "gl-149", "pie": "Stone walkway in West Chester, PA", "alt": "Curved stepping stone walkway through gravel with a paver border", "sm": [720, 540]},
    {"id": "gl-035", "pie": "Garden cleanup in Wilmington, DE", "alt": "Front garden bed with fresh dark mulch along the walkway", "sm": [720, 540]},
])

PAGINAS["/"] = ("Lawn Care & Landscaping in Chester & New Castle Counties · Gallardo",
    "Get a local estimate for lawn mowing, landscaping, yard cleanups or fencing in Chester County, PA or New Castle County, DE.",
    hero("home", "Lawn Care & Landscaping in Chester County, PA and New Castle County, DE",
         "From weekly mowing to mulch installation and fence repairs, our family-owned team keeps you informed from the first estimate to the final cleanup.")
    + f"""<section class="s"><div class="wrap"><div class="center"><span class="eyebrow">Services</span><h2>Services offered</h2>
  <p class="lead">One local, family-owned team for your lawn, landscape, fence and snow.</p></div>
  <div class="grid g3" style="margin-top:34px">{serv_html}</div></div></section>"""
    + f"""<section class="s alt"><div class="wrap split">
  <img src="{IMG}trabajos/gl-057-sm.webp" srcset="{IMG}trabajos/gl-057-sm.webp 720w, {IMG}trabajos/gl-057-md.webp 1000w" sizes="(max-width:860px) calc(100vw - 40px), 560px" width="720" height="540" alt="Gallardo crew member mowing a front lawn on a riding mower" loading="lazy">
  <div><span class="eyebrow">Why Gallardo</span><h2>Our specialties</h2>
  <ul class="chk"><li><b>Reliable scheduling.</b> We show up when we say we will. Dependable crews and on-time arrivals for every project.</li>
  <li><b>Fast turnaround.</b> Quick response times and efficient work that keeps your project moving without delays.</li>
  <li><b>Clear communication.</b> Straightforward updates, honest expectations, and smooth coordination from start to finish.</li>
  <li><b>Quality materials &amp; workmanship.</b> Durable materials and clean, professional installations built to last.</li></ul>
  <a class="btn v" href="/get-an-estimate/">Get an Estimate</a></div></div></section>"""
    + bloque_portada()
    + """<section class="s"><div class="wrap" style="max-width:820px"><div class="center"><span class="eyebrow">Our story</span>
  <h2>Two brothers, a push mower and a pickup truck</h2>
  <p class="lead">Gallardo Landscaping started during the 2020 pandemic. Today, the whole family and every crew member are part of how we have grown.</p>
  <p style="margin-top:26px"><a class="btn o" href="/about-us/" style="color:var(--t);border-color:var(--g)">Read our story</a></p></div></div></section>"""
    + resenas("Trusted by Our Community", eyebrow="Reputation", con_calificacion=False,
              subtitulo="Recognized for our work. Recommended by our neighbors.",
              extra=html_reputacion_compacta(),
              pie=(f'<p class="rep-btns">{"".join(botones())}</p>' if botones() else ""))
    + f"""<section class="s"><div class="wrap"><div class="center"><span class="eyebrow">Our work</span><h2>Recent projects</h2></div>
  {FOTOS_PORTADA}
  <p class="center" style="margin-top:22px"><a href="/our-work/">See all our projects</a></p></div></section>"""
    + faqs([("What are your service areas?", "We serve Chester County, PA and New Castle County, DE, including Oxford, Kennett Square, Avondale, Landenberg, Wilmington, Newark, Bear and surrounding communities. Not sure if we cover your area? Reach out and we'll let you know."),
            ("How do you determine pricing for your services?", "Our pricing is based on the type of service, materials required, and the scope of the job. We provide transparent, upfront pricing before any work begins, so there are no surprises. Reach out to us to discuss specifics for your project."),
            ("How do I get in contact with you?", "Fill out our estimate request form or call us at " + TEL_TXT + ". Once we've received the details of what you're looking for, we'll reach out to discuss next steps.")])
    + cta("Quality service starts here", "Tell us about your project and we'll provide a clear, upfront quote.") + _LUZ, "")
