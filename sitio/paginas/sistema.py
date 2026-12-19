"""Páginas de sistema: solicitud de estimado y gracias."""
from ..config import IMG
from ..negocio import *
from ..componentes import *
from ..seo import *

PAGINAS = {}

PAGINAS["/get-an-estimate"] = ("Get an Estimate | Gallardo Landscaping, LLC",
    "Request a free estimate from Gallardo Landscaping, LLC for lawn mowing, landscaping, hardscaping, fences or snow removal.",
    f"""<section class="page-h"><div class="wrap"><h1>Request an estimate</h1>
  <p>Tell us about your property and what you need. We'll get back to you with next steps, usually within one business day. Prefer to talk? Call <a href="tel:{TEL}" style="color:#fff">{TEL_TXT}</a>.</p></div></section>
<section class="s" style="padding-top:40px"><div class="wrap" style="max-width:760px"><div class="forma-box">
  <iframe id="forma" src="{FORMA}" title="Estimate request form" loading="eager"></iframe>
</div>
<p style="font-size:14px;color:var(--s);margin-top:14px">If the form doesn't load, <a href="{FORMA}">open it here</a>.</p></div></section>
<script>
// La forma avisa su altura y cuándo se mandó; aquí se ajusta el tamaño y se lleva al cliente a la página de gracias.
// Solo se acepta un mensaje del origen y de la ventana del iframe. generate_lead se envía una vez.
var enviada=false,yaFue=false,forma=document.getElementById("forma");
var ir=function(){{if(yaFue)return;yaFue=true;location.href="/thank-you/";}};
window.addEventListener("message",function(ev){{
  if(ev.origin!=="https://gallardo-crewday.netlify.app"||ev.source!==forma.contentWindow)return;
  if(!ev.data||ev.data.crewday!=="solicitud")return;
  if(typeof ev.data.alto==="number"&&ev.data.alto>0&&ev.data.alto<5000)forma.style.height=(ev.data.alto+20)+"px";
  if(ev.data.enviada===true&&!enviada){{enviada=true;if(typeof window.gtag==="function"&&(!window.glAnalitica||window.glAnalitica.activa)){{window.gtag("event","generate_lead",{{form_name:"crewday_estimate",event_callback:ir}});setTimeout(ir,1000);}}else ir();}}
}});
</script>""", "")

PAGINAS["/thank-you"] = ("Thank you | Gallardo Landscaping, LLC", "We received your request. Gallardo Landscaping will contact you soon.",
    f"""<section class="page-h"><div class="wrap"><h1>Thanks for reaching out!</h1>
  <p>We received your request. Gallardo Landscaping will contact you shortly. In the meantime, explore our services and recent projects.</p>
  <p><a class="btn" href="/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting/">See our work</a></p></div></section>""" + resenas(), "")

# Página 404: no forma parte del sitemap. Se escribe aparte, sin relativos (igual que antes).
PAGINA_404 = ("Page not found | Gallardo Landscaping, LLC", "Page not found",
    '<section class="page-h"><div class="wrap"><h1>Page not found</h1><p>The page you are looking for has moved.</p><p><a class="btn" href="/">Go to the home page</a></p></div></section>', "")
