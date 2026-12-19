"""Página de inicio (/)."""
from ..config import IMG
from ..negocio import *
from ..componentes import *
from ..seo import *
from ..estadisticas import bloque_portada
from ..reputacion import html_reputacion_compacta, botones
from ..credenciales import html_confianza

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

PAGINAS["/"] = ("Lawn Care & Landscaping in Chester & New Castle Counties · Gallardo",
    "Get a local estimate for lawn mowing, landscaping, yard cleanups or fencing in Chester County, PA or New Castle County, DE.",
    hero("home", "Lawn Care & Landscaping in Chester County, PA and New Castle County, DE",
         "From weekly mowing to mulch installation and fence repairs, our family-owned team keeps you informed from the first estimate to the final cleanup.")
    + f"""<section class="s"><div class="wrap"><div class="center"><span class="eyebrow">Services</span><h2>Services offered</h2>
  <p class="lead">One local, family-owned team for your lawn, landscape, fence and snow.</p></div>
  <div class="grid g3" style="margin-top:34px">{serv_html}</div></div></section>"""
    + f"""<section class="s alt"><div class="wrap split">
  <img src="{IMG}podadora.webp" alt="Mowing a lawn" loading="lazy">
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
    + html_confianza("compacta")
    + f"""<section class="s"><div class="wrap"><div class="center"><span class="eyebrow">Our work</span><h2>Recent projects</h2></div>
  <div class="gal" style="margin-top:30px">{"".join(f'<img src="{IMG}{i}" alt="{e(a)}" loading="lazy">' for i, a in [("mulch.webp", "Fresh mulch beds along a mowed lawn"), ("limpieza-antes-despues.webp", "Front yard cleanup before and after"), ("cerca-madera.webp", "New wood privacy fence"), ("limpieza-antes-despues-2.webp", "Overgrown yard cleared, before and after")])}</div>
  <p class="center" style="margin-top:22px"><a href="/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting/">See a recent project</a></p></div></section>"""
    + faqs([("What are your service areas?", "We serve Chester County, PA and New Castle County, DE, including Oxford, Kennett Square, Avondale, Landenberg, Wilmington, Newark, Bear and surrounding communities. Not sure if we cover your area? Reach out and we'll let you know."),
            ("How do you determine pricing for your services?", "Our pricing is based on the type of service, materials required, and the scope of the job. We provide transparent, upfront pricing before any work begins, so there are no surprises. Reach out to us to discuss specifics for your project."),
            ("How do I get in contact with you?", "Fill out our estimate request form or call us at " + TEL_TXT + ". Once we've received the details of what you're looking for, we'll reach out to discuss next steps.")])
    + cta("Quality service starts here", "Tell us about your project and we'll provide a clear, upfront quote."), "")
