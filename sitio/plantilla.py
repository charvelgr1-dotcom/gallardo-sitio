"""Plantilla base de cada página: <head>, cabecera, pie y datos estructurados."""
import html, json, re
from .config import IMG, GA4_ID
from .negocio import *
from .componentes import *
from .seo import *

# Snippet de GA4 (vacío si no hay ID configurado). Sin consentimiento previo: revisar antes de activar.
GA4_HEAD = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>'
            f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}"
            f"gtag('js',new Date());gtag('config','{GA4_ID}');</script>\n") if GA4_ID else ""

def pagina(ruta, titulo, desc, cuerpo, *, activa="", meta=None):
    meta = meta or {"indexable": ruta not in ("/thank-you", "/404"), "nombre": None}
    indexable = meta["indexable"]
    nav = "".join(f'<a href="{h}/"{" class=on" if h == activa else ""}>{e(t)}</a>' for t, h in MENU)
    horas = "".join(f"<tr><td>{d}</td><td>{h}</td></tr>" for d, h in HORAS)
    canon = SITIO + (ruta if ruta == "/" else ruta + "/")
    # Gracias y 404 no se indexan; las demás páginas llevan canonical absoluta a su URL final.
    canon_tag = f'<link rel="canonical" href="{canon}">' if indexable else '<meta name="robots" content="noindex, nofollow">'
    ld = json.dumps({"@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "@id": SITIO + "/#business", "logo": SITIO + IMG + "logo.webp",
                     "name": NOMBRE, "telephone": TEL, "email": CORREO, "url": SITIO,
                     "address": {"@type": "PostalAddress", "streetAddress": DIRECCION["calle"], "addressLocality": DIRECCION["ciudad"], "addressRegion": DIRECCION["estado"], "postalCode": DIRECCION["codigo_postal"], "addressCountry": "US"},
                     "areaServed": ["Chester County, PA", "New Castle County, DE"]}) if ruta == "/" else ""
    # AboutPage vinculada a la identidad empresarial existente (@id de la portada), sin duplicar la entidad.
    if meta.get("schema") == "AboutPage":
        ld = json.dumps({"@context": "https://schema.org", "@type": "AboutPage", "@id": canon + "#aboutpage", "url": canon,
                         "name": titulo, "description": desc, "dateModified": meta.get("lastmod"),
                         "about": {"@id": SITIO + "/#business"}, "mainEntity": {"@id": SITIO + "/#business"}})
    migas = ""
    if indexable and ruta != "/":
        migas = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITIO + "/"},
            {"@type": "ListItem", "position": 2, "name": meta.get("nombre") or titulo, "item": canon}]})
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
{canon_tag}
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{canon}">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="/img/favicon-48.png" type="image/png"><link rel="apple-touch-icon" href="/img/favicon.png">
<meta property="og:site_name" content="{e(NOMBRE)}"><meta property="og:locale" content="en_US"><meta property="og:image" content="{SITIO}{IMG}compartir.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(NOMBRE)}: lawn care and landscaping in Chester County, PA and New Castle County, DE">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(titulo)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{SITIO}{IMG}compartir.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/estilo.css">
{f'<script type="application/ld+json">{ld}</script>' if ld else ''}
{f'<script type="application/ld+json">{migas}</script>' if migas else ''}
{GA4_HEAD}</head>
<body>
<header class="top"><div class="wrap">
  <a class="logo" href="/" aria-label="{e(NOMBRE)} home"><img src="{IMG}logo-242.webp" alt="{e(NOMBRE)} logo" width="121" height="46"></a>
  <nav class="m" id="menu">{nav}</nav>
  <a class="tel" href="tel:{TEL}">{TEL_TXT}</a>
  <a class="btn" href="/get-an-estimate/">Get an Estimate</a>
  <button class="burger" aria-label="Menu" aria-controls="menu" aria-expanded="false" onclick="var m=document.getElementById('menu');m.classList.toggle('abierto');this.setAttribute('aria-expanded',m.classList.contains('abierto'))"><span></span><span></span><span></span></button>
</div></header>
<main>
{cuerpo}
</main>
<footer><div class="wrap">
  <div class="grid">
    <div><h2>{e(NOMBRE)}</h2><p>Lawn care, landscaping, hardscaping, fences and snow removal for homes and businesses in Chester County, PA and New Castle County, DE.</p>
      <p><a class="btn" href="/get-an-estimate/">Get an Estimate</a></p></div>
    <div><h2>Contact</h2><ul><li><a href="tel:{TEL}">{TEL_TXT}</a></li><li><a href="mailto:{CORREO}">{CORREO}</a></li>
      <li>{DIRECCION['calle']}<br>{DIRECCION['ciudad']}, {DIRECCION['estado']} {DIRECCION['codigo_postal']}</li><li><a href="https://www.facebook.com/Gallardoservice/" rel="noopener">Facebook</a> · <a href="https://maps.google.com/?cid=1721833662391659041" rel="noopener">Google</a></li></ul></div>
    <div><h2>Business hours</h2><table class="hrs">{horas}</table></div>
    <div><h2>Links</h2><ul>{"".join(f'<li><a href="{h}/">{e(t)}</a></li>' for t, h in MENU)}<li><a href="{HUB}" rel="noopener">Client Login</a></li></ul></div>
  </div>
  <div class="bottom"><span>© 2026 {e(NOMBRE)}. All rights reserved.</span><span><a href="/privacy-policy/">Privacy Policy</a> · <a href="/terms-and-conditions/">Terms &amp; Conditions</a></span></div>
</div></footer>
<script>
// Eventos de GA4 sin datos personales: solo se envían si gtag ya está instalado en la página.
(function(){{document.addEventListener("click",function(ev){{var a=ev.target.closest&&ev.target.closest("a[href]");if(!a||typeof window.gtag!=="function")return;var h=a.getAttribute("href")||"";if(h.indexOf("tel:")===0)window.gtag("event","click_to_call");else if(h.indexOf("/get-an-estimate")===0)window.gtag("event","estimate_click");}});}})();
</script>
</body>
</html>
"""

def relativos(txt, ruta, vista):
    if not vista: return txt
    sube = "../" * (0 if ruta == "/" else ruta.strip("/").count("/") + 1)
    def r(m):
        at, p = m.group(1), m.group(2)
        if p.startswith("//"): return m.group(0)
        p = p.lstrip("/")
        if p == "" or p.endswith("/"): p += "index.html"
        elif "." not in p.split("/")[-1]: p += "/index.html"
        return f'{at}="{sube}{p}"'
    txt = re.sub(r'(href|src)="(/[^"]*)"', r, txt)
    return txt.replace('location.href="/thank-you/"', f'location.href="{sube}thank-you/index.html"')
