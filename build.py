# Arma la página web de Gallardo Landscaping LLC (archivos estáticos en ./sitio).
# Cada página va en su carpeta (landscaping/index.html) para que las direcciones queden iguales que en Jobber.
import html, json, os, shutil

import sys as _s
OUT = os.path.join(os.path.dirname(__file__), "vista-previa" if "vista" in _s.argv else "docs")
IMG = "/img/"  # fotos y mascotas propias (carpeta fotos/, se copian a docs/img)
FORMA = "https://gallardo-crewday.netlify.app/solicitud/?c=gallardo-landscaping"
HUB = "https://clienthub.getjobber.com/client_hubs/3968ee96-796e-4eed-ac42-f329da7f7b46/login/new?source=share_login"
TEL, TEL_TXT = "+14847536742", "(484) 753-6742"
CORREO = "gallardoserviceL@gmail.com"
NOMBRE = "Gallardo Landscaping LLC"
SITIO = "https://www.gallardolandscape.com"

e = html.escape

MENU = [("Lawn Mowing", "/lawn-mowing"), ("Landscaping", "/landscaping"), ("Property Cleanup", "/property-cleanup"),
        ("Fence Solutions", "/fence-solution"), ("Our Work", "/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting")]

HORAS = [("Monday", "7:00 AM – 6:30 PM"), ("Tuesday", "7:00 AM – 6:30 PM"), ("Wednesday", "7:00 AM – 6:30 PM"),
         ("Thursday", "7:00 AM – 6:30 PM"), ("Friday", "6:30 AM – 7:00 PM"), ("Saturday", "8:00 AM – 1:00 PM"), ("Sunday", "Closed")]

RESENAS = [
    ("Kate Becker", "Gallardo stepped up after our previous lawn care service disappeared without explanation. Since finding Gallardo, they've been punctual each week with fantastic service. Also, if there are delays in their schedule due to weather, communication is clear and timely. It's just a bonus that they are were comparable to the previous price we had been paying. We would recommend them to any homeowner in the New Castle County area."),
    ("Joe Dirt", "Had a rather large job of trimming hedges and trimming bushes. The guys showed up early and did a wonderful job! Cleaned up after themselves and removed all of the brush and branches. Highly recommend!!"),
    ("Kimberly Basilio Ginsberg", "I highly recommend Gallardo Landscaping. We needed our mulch done within a week. He and his team did and FANTASTIC job. He went above and beyond. He even mulched areas that needed it because he had extra mulch. In addition, his quote was half of what other companies quoted us. You will not be disappointed!"),
]

CSS = """
:root{--g:#2f7a1f;--g2:#1f5714;--g3:#e9f3e4;--lime:#9bd32a;--t:#1d2a1f;--s:#56645a;--b:#dfe6df;--bg:#f6f8f5}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font:17px/1.6 "Inter",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--t);background:#fff}
h1,h2,h3{font-family:"Poppins",system-ui,sans-serif;line-height:1.15;margin:0 0 .5em;letter-spacing:-.01em}
h1{font-size:clamp(32px,5vw,54px);font-weight:700}h2{font-size:clamp(26px,3.4vw,38px);font-weight:700}h3{font-size:20px;font-weight:600}
p{margin:0 0 1em}a{color:var(--g)}img{max-width:100%;display:block}
.wrap{max-width:1160px;margin:0 auto;padding:0 20px}
.btn{display:inline-flex;align-items:center;gap:8px;background:var(--lime);color:#14300d;font-weight:700;text-decoration:none;padding:13px 22px;border-radius:999px;border:0;font-size:16px;transition:transform .15s,background .15s}
.btn:hover{background:#b0e04a;transform:translateY(-1px)}.btn.o{background:transparent;color:#fff;border:2px solid rgba(255,255,255,.7)}.btn.o:hover{background:rgba(255,255,255,.1)}
.btn.v{background:var(--g);color:#fff}.btn.v:hover{background:var(--g2)}
header.top{position:sticky;top:0;z-index:20;background:rgba(255,255,255,.96);backdrop-filter:blur(8px);border-bottom:1px solid var(--b)}
header.top .wrap{display:flex;align-items:center;gap:20px;height:74px}
.logo img{height:46px;width:auto}
nav.m{display:flex;gap:22px;margin-left:auto}nav.m a{color:var(--t);text-decoration:none;font-weight:500;font-size:15px}nav.m a:hover,nav.m a.on{color:var(--g)}
.tel{color:var(--t);text-decoration:none;font-weight:600;font-size:15px;white-space:nowrap}
.top .btn{padding:10px 18px;font-size:15px}
.burger{display:none;margin-left:auto;background:none;border:0;padding:8px;cursor:pointer}.burger span{display:block;width:24px;height:2px;background:var(--t);margin:5px 0}
@media (max-width:980px){nav.m{display:none;position:absolute;top:74px;left:0;right:0;background:#fff;flex-direction:column;gap:0;border-bottom:1px solid var(--b);padding:8px 20px 16px}
 nav.m a{padding:12px 0;border-bottom:1px solid var(--b)}nav.m.abierto{display:flex}.burger{display:block}.top .tel{display:none}}
@media (max-width:520px){.top .btn{display:none}}
.hero{position:relative;color:#fff;background:radial-gradient(120% 90% at 80% 40%,#2f7a1f 0%,#1d4f12 45%,#123409 100%);padding:70px 0 0;overflow:hidden}
.hero:after{content:"";position:absolute;left:0;right:0;bottom:0;height:70px;background:url(img/pasto.webp) center bottom/auto 160px repeat-x;opacity:.95}
.hero .wrap{position:relative;z-index:1;display:grid;grid-template-columns:1.25fr .75fr;gap:30px;align-items:center;padding-bottom:90px}
.hero .masc{width:100%;max-width:420px;height:auto;justify-self:center;filter:drop-shadow(0 18px 30px rgba(0,0,0,.35))}
@media (max-width:860px){.hero .wrap{grid-template-columns:1fr;padding-bottom:80px}.hero .masc{max-width:220px;margin-top:24px}}
.hero p.sub{font-size:20px;max-width:640px;color:#e6f0e2}
.hero .acc{display:flex;gap:12px;flex-wrap:wrap;margin-top:28px}
.chip{display:inline-flex;align-items:center;gap:8px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.25);padding:6px 14px;border-radius:999px;font-size:14px;margin-bottom:18px}
.chip b{color:#ffd54a}
section.s{padding:84px 0}section.alt{background:var(--bg)}
.eyebrow{display:inline-block;color:var(--g);font-weight:700;font-size:13px;letter-spacing:.12em;text-transform:uppercase;margin-bottom:10px}
.center{text-align:center}.lead{font-size:19px;color:var(--s);max-width:720px}.center .lead{margin-left:auto;margin-right:auto}
.grid{display:grid;gap:22px}.g2{grid-template-columns:repeat(2,1fr)}.g3{grid-template-columns:repeat(3,1fr)}.g4{grid-template-columns:repeat(4,1fr)}
@media (max-width:900px){.g3,.g4{grid-template-columns:repeat(2,1fr)}}@media (max-width:640px){.g2,.g3,.g4{grid-template-columns:1fr}}
.card{background:#fff;border:1px solid var(--b);border-radius:16px;padding:26px}
.card .ic{width:44px;height:44px;border-radius:12px;background:var(--g3);color:var(--g);display:flex;align-items:center;justify-content:center;margin-bottom:14px}
.card p{color:var(--s);margin:0}
.serv img{height:150px;width:auto;margin:0 auto 14px}.serv{text-align:center}
a.card{text-decoration:none;color:inherit;transition:border-color .15s,transform .15s}a.card:hover{border-color:var(--g);transform:translateY(-2px)}
.split{display:grid;grid-template-columns:1fr 1fr;gap:56px;align-items:center}@media (max-width:860px){.split{grid-template-columns:1fr;gap:28px}}
.split img{border-radius:18px;width:100%;aspect-ratio:4/3;object-fit:cover}
.gal{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.gal img{border-radius:12px;width:100%;aspect-ratio:1;object-fit:cover}
@media (max-width:760px){.gal{grid-template-columns:repeat(2,1fr)}}
.rev{display:flex;flex-direction:column}.rev .st{color:#f5b301;letter-spacing:2px;margin-bottom:10px}.rev p{color:var(--t)}.rev .who{margin-top:auto;font-weight:600}.rev .who small{display:block;color:var(--s);font-weight:400}
details.faq{background:#fff;border:1px solid var(--b);border-radius:14px;padding:4px 20px;margin-bottom:10px}
details.faq summary{cursor:pointer;font-weight:600;padding:14px 0;list-style:none;display:flex;justify-content:space-between;gap:16px}
details.faq summary::-webkit-details-marker{display:none}details.faq summary:after{content:"+";font-size:22px;color:var(--g);line-height:1}details.faq[open] summary:after{content:"–"}
details.faq p{color:var(--s);margin:0 0 16px}
.cta{background:var(--g2);color:#fff;border-radius:22px;padding:56px 40px;text-align:center}.cta p{color:#dbe9d4;font-size:19px}
ul.chk{list-style:none;padding:0;margin:0 0 1em}ul.chk li{padding-left:30px;position:relative;margin:0 0 10px}
ul.chk li:before{content:"";position:absolute;left:0;top:6px;width:18px;height:18px;border-radius:50%;background:var(--g3) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%232f7a1f' stroke-width='3'%3E%3Cpath d='M5 12l5 5 9-10'/%3E%3C/svg%3E") center/12px no-repeat}
.page-h{background:var(--g2);color:#fff;padding:70px 0 60px}.page-h p{color:#dbe9d4;font-size:19px;max-width:700px}
.legal{max-width:780px}.legal h2{font-size:24px;margin-top:1.6em}.legal ul{padding-left:22px}.legal li{margin-bottom:6px}
.forma-box{background:var(--bg);border-radius:20px;padding:10px}.forma-box iframe{width:100%;border:0;min-height:1400px;display:block;border-radius:14px}
footer{background:#132a0e;color:#cfdccb;padding:64px 0 28px;font-size:15px}footer a{color:#cfdccb;text-decoration:none}footer a:hover{color:#fff}
footer h2{color:#fff;font-size:16px;margin-bottom:14px}footer .grid{grid-template-columns:1.3fr 1fr 1fr 1fr}
@media (max-width:860px){footer .grid{grid-template-columns:1fr 1fr}}@media (max-width:520px){footer .grid{grid-template-columns:1fr}}
footer ul{list-style:none;padding:0;margin:0}footer li{margin-bottom:8px}.hrs td{padding:2px 14px 2px 0}
.bottom{border-top:1px solid rgba(255,255,255,.12);margin-top:44px;padding-top:20px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;font-size:14px}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*,*:before,*:after{transition:none!important;animation:none!important}}
"""

def ic(nombre):
    p = {"cal": "M7 3v3M17 3v3M4 9h16M5 6h14a1 1 0 011 1v12a1 1 0 01-1 1H5a1 1 0 01-1-1V7a1 1 0 011-1z",
         "rayo": "M13 2L4 14h7l-1 8 9-12h-7l1-8z",
         "chat": "M21 12a8 8 0 01-11.6 7.1L4 20l1-4.6A8 8 0 1121 12z",
         "esc": "M12 3l8 4v5c0 5-3.5 8-8 9-4.5-1-8-4-8-9V7l8-4z",
         "hoja": "M5 19c8 0 14-6 14-15C10 4 5 9 5 15v4zm0 0c2-4 5-7 9-9",
         "casa": "M3 11l9-7 9 7v9a1 1 0 01-1 1h-5v-6H9v6H4a1 1 0 01-1-1z",
         "pasto": "M4 20c1-5 2-8 4-11M10 20c0-6 1-10 3-14M16 20c0-4 1-7 4-10M2 20h20",
         "cerca": "M5 21V6l2-3 2 3v15M15 21V6l2-3 2 3v15M3 10h18M3 16h18",
         "nieve": "M12 2v20M4.9 6l14.2 12M19.1 6L4.9 18",
         "pala": "M14 4l6 6-3 3-6-6zM11 7l-7 7 6 6 7-7"}[nombre]
    return f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="{p}"/></svg>'

def pagina(ruta, titulo, desc, cuerpo, *, activa=""):
    nav = "".join(f'<a href="{h}/"{" class=on" if h == activa else ""}>{e(t)}</a>' for t, h in MENU)
    horas = "".join(f"<tr><td>{d}</td><td>{h}</td></tr>" for d, h in HORAS)
    canon = SITIO + (ruta if ruta == "/" else ruta + "/")
    # Gracias y 404 no se indexan; las demás páginas llevan canonical absoluta a su URL final.
    canon_tag = f'<link rel="canonical" href="{canon}">' if ruta not in ("/thank-you", "/404") else '<meta name="robots" content="noindex, nofollow">'
    ld = json.dumps({"@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "@id": SITIO + "/#business", "logo": SITIO + IMG + "logo.webp",
                     "name": NOMBRE, "telephone": TEL, "email": CORREO, "url": SITIO,
                     "address": {"@type": "PostalAddress", "streetAddress": "254 Waterway Road", "addressLocality": "Oxford", "addressRegion": "PA", "postalCode": "19363", "addressCountry": "US"},
                     "areaServed": ["Chester County, PA", "New Castle County, DE"]}) if ruta == "/" else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
{canon_tag}
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{canon}">
<link rel="icon" href="/img/favicon-48.png" type="image/png"><link rel="apple-touch-icon" href="/img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/estilo.css">
{f'<script type="application/ld+json">{ld}</script>' if ld else ''}
</head>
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
      <li>254 Waterway Road<br>Oxford, PA 19363</li><li><a href="https://www.facebook.com/Gallardoservice/" rel="noopener">Facebook</a> · <a href="https://maps.google.com/?cid=1721833662391659041" rel="noopener">Google</a></li></ul></div>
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

def resenas(titulo="What our clients are saying"):
    tarjetas = "".join(f'<div class="card rev"><div class="st">★★★★★</div><p>“{e(t)}”</p><div class="who">{e(n)}<small>Google review</small></div></div>' for n, t in RESENAS)
    return f"""<section class="s alt"><div class="wrap">
  <div class="center"><span class="eyebrow">Reviews</span><h2>{e(titulo)}</h2><p class="lead">Rated 4.9 out of 5 from 67 reviews on Google.</p></div>
  <div class="grid g3" style="margin-top:34px">{tarjetas}</div>
  <p class="center" style="margin-top:26px"><a href="https://maps.google.com/?cid=1721833662391659041" rel="noopener">See all reviews on Google</a></p>
</div></section>"""

def faqs(lista, titulo="Frequently asked questions", sub=""):
    items = "".join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in lista)
    return f"""<section class="s"><div class="wrap" style="max-width:860px">
  <div class="center"><span class="eyebrow">FAQs</span><h2>{e(titulo)}</h2>{f'<p class="lead">{e(sub)}</p>' if sub else ''}</div>
  <div style="margin-top:30px">{items}</div>
</div></section>"""

def cta(titulo, texto, boton="Get an Estimate"):
    return f"""<section class="s"><div class="wrap"><div class="cta"><h2>{e(titulo)}</h2><p>{e(texto)}</p>
  <a class="btn" href="/get-an-estimate/">{e(boton)}</a> <a class="btn o" href="tel:{TEL}">Call {TEL_TXT}</a></div></div></section>"""

# Tamaño original de cada mascota (px). Sirve para reservar el espacio y evitar corrimiento de diseño.
MASCOTA_DIM = {"home": (640, 604), "lawn-care": (640, 703), "lawn-mowing": (640, 538), "landscaping": (640, 525),
               "hardscaping": (640, 543), "fence-solutions": (640, 582), "snow-removal": (640, 703), "property-cleanup": (640, 490)}

def mascota_attrs(m, ancho):
    w, h = MASCOTA_DIM[m]
    return f'width="{ancho}" height="{round(ancho * h / w)}"'

def hero(mascota, titulo, sub, chip=True):
    return f"""<section class="hero"><div class="wrap"><div>
  {'<span class="chip"><b>★ 4.9</b> 67 Google reviews</span>' if chip else ''}
  <h1>{e(titulo)}</h1><p class="sub">{e(sub)}</p>
  <div class="acc"><a class="btn" href="/get-an-estimate/">Get an Estimate</a><a class="btn o" href="tel:{TEL}">Call {TEL_TXT}</a></div></div>
  <img class="masc" src="{IMG}mascota-{mascota}-480.webp" srcset="{IMG}mascota-{mascota}-480.webp 480w, {IMG}mascota-{mascota}.webp 640w" sizes="(max-width:860px) 220px, 420px" alt="Gallardo Landscaping mascot" {mascota_attrs(mascota, 420)}>
</div></section>"""

def beneficios(eyebrow, titulo, items, icons):
    t = "".join(f'<div class="card"><div class="ic">{ic(i)}</div><h3>{e(a)}</h3><p>{e(b)}</p></div>' for (a, b), i in zip(items, icons))
    return f"""<section class="s"><div class="wrap"><div class="center"><span class="eyebrow">{e(eyebrow)}</span><h2>{e(titulo)}</h2></div>
  <div class="grid g4" style="margin-top:34px">{t}</div></div></section>"""

PAGINAS = {}

# ---------- Home ----------
servicios = [("Lawn Maintenance", "Weekly and bi-weekly mowing, edging and trimming.", "lawn-mowing", "/lawn-mowing"),
             ("Landscaping", "Spring and fall clean-ups, mulch, plantings, ground cover and more.", "landscaping", "/landscaping"),
             ("Hardscaping", "Patios, pathways and retaining walls.", "hardscaping", "/get-an-estimate"),
             ("Lawn Care", "Aeration and overseeding for a thicker, greener lawn.", "lawn-care", "/lawn-mowing"),
             ("Fencing Solutions", "New installations and repairs: wood, vinyl, chain link and split rail.", "fence-solutions", "/fence-solution"),
             ("Snow Removal", "Residential and commercial snow plowing.", "snow-removal", "/get-an-estimate")]
serv_html = "".join(f'<a class="card serv" href="{h}/"><img src="{IMG}mascota-{m}-360.webp" srcset="{IMG}mascota-{m}-360.webp 360w, {IMG}mascota-{m}.webp 640w" sizes="180px" {mascota_attrs(m, 640)} alt="" loading="lazy"><h3>{e(t)}</h3><p>{e(d)}</p></a>' for t, d, m, h in servicios)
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
    + resenas()
    + f"""<section class="s"><div class="wrap"><div class="center"><span class="eyebrow">Our work</span><h2>Recent projects</h2></div>
  <div class="gal" style="margin-top:30px">{"".join(f'<img src="{IMG}{i}" alt="{e(a)}" loading="lazy">' for i, a in [("mulch.webp", "Fresh mulch beds along a mowed lawn"), ("limpieza-antes-despues.webp", "Front yard cleanup before and after"), ("cerca-madera.webp", "New wood privacy fence"), ("limpieza-antes-despues-2.webp", "Overgrown yard cleared, before and after")])}</div>
  <p class="center" style="margin-top:22px"><a href="/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting/">See a recent project</a></p></div></section>"""
    + faqs([("What are your service areas?", "We serve Chester County, PA and New Castle County, DE, including Oxford, Kennett Square, Avondale, Landenberg, Wilmington, Newark, Bear and surrounding communities. Not sure if we cover your area? Reach out and we'll let you know."),
            ("How do you determine pricing for your services?", "Our pricing is based on the type of service, materials required, and the scope of the job. We provide transparent, upfront pricing before any work begins, so there are no surprises. Reach out to us to discuss specifics for your project."),
            ("How do I get in contact with you?", "Fill out our estimate request form or call us at (484) 753-6742. Once we've received the details of what you're looking for, we'll reach out to discuss next steps.")])
    + cta("Quality service starts here", "Tell us about your project and we'll provide a clear, upfront quote."), "")

# ---------- Landscaping ----------
PAGINAS["/landscaping"] = ("Landscaping in Wilmington, Newark & Chester County · Gallardo",
    "Refresh your planting beds with mulch, plantings and ground cover. Gallardo serves Wilmington and Newark, DE and Chester County, PA.",
    hero("landscaping", "Landscaping in Wilmington and Newark, DE and Chester County, PA",
         "Enhance your outdoor space with professional landscaping tailored to your property.")
    + beneficios("Benefits", "Why choose our landscaping services", [
        ("Comprehensive landscape care", "From design to maintenance, we handle all aspects to keep your landscape stunning year-round."),
        ("Customized garden designs", "We create personalized garden plans that reflect your style and suit your outdoor environment."),
        ("Seasonal maintenance & clean-ups", "Our team provides regular upkeep and seasonal clean-ups to maintain your landscape's beauty."),
        ("Plant installations & renovations", "We specialize in planting and renovating landscapes to enhance curb appeal and functionality.")], ["hoja", "casa", "cal", "pala"])
    + f"""<section class="s alt"><div class="wrap split"><img src="{IMG}mulch.webp" alt="Fresh mulch beds along a mowed lawn" loading="lazy">
  <div><span class="eyebrow">Landscaping</span><h2>Ready to beautify your outdoor space?</h2><p class="lead">Contact Gallardo Landscaping today for a free quote and let us help transform your landscape into a stunning area.</p>
  <a class="btn v" href="/get-an-estimate/">Get an Estimate</a></div></div></section>"""
    + faqs([("What types of landscaping services do you offer?", "We offer softscape installation, landscape maintenance, garden design, plant installations, mulching, landscape renovation, and seasonal clean-ups throughout the local area."),
            ("How can landscaping improve my home's curb appeal?", "Well-designed and maintained landscapes add beauty and value to your property by creating inviting outdoor spaces."),
            ("Do you provide customized landscaping plans?", "Yes, we work with you to develop tailored landscape designs that match your preferences and the unique features of your property."),
            ("How often should I schedule landscape maintenance?", "Frequency depends on your landscape's needs; we recommend regular visits during growing seasons for optimal results."),
            ("Can you help with landscape renovations?", "Absolutely. We can update and transform existing landscapes to improve aesthetics and functionality.")],
           "Frequently asked questions about our landscaping services")
    + resenas(), "/landscaping")

# ---------- Lawn mowing ----------
PAGINAS["/lawn-mowing"] = ("Lawn Mowing in Chester County, PA & New Castle County, DE · Gallardo",
    "Choose weekly, biweekly or one-time mowing with trimming and edging. Request an estimate for your lawn in Chester County, PA or New Castle County, DE.",
    hero("lawn-mowing", "Lawn Mowing in Chester County, PA and New Castle County, DE",
         "Keeping your lawn healthy and beautifully manicured throughout the year.")
    + beneficios("Benefits", "Why choose our lawn mowing service", [
        ("Precise mowing and trimming", "We deliver clean cuts and detailed trimming to keep your lawn looking sharp and well-maintained."),
        ("Flexible scheduling", "Choose weekly, biweekly, or one-time services to fit your schedule and lawn care needs."),
        ("Dedicated local experts", "Our team is committed to serving the community with reliable and high-quality lawn care."),
        ("Healthy lawn maintenance", "Regular mowing promotes a healthy, lush lawn that enhances your home's curb appeal.")], ["pasto", "cal", "casa", "hoja"])
    + f"""<section class="s alt"><div class="wrap split"><img src="{IMG}podadora-equipo-800.webp" alt="Gallardo Landscaping mowing with a zero-turn mower" width="800" height="800" loading="lazy">
  <div><span class="eyebrow">Mowing plans</span><h2>A beautiful lawn, without the hassle</h2><p class="lead">Gallardo offers weekly, biweekly, and full-season mowing packages with dependable service from a trusted family-owned team.</p>
  <a class="btn v" href="/get-an-estimate/">Get an Estimate</a></div></div></section>"""
    + faqs([("How often should I have my lawn mowed in the summer?", "During peak growing seasons, weekly mowing helps keep your lawn neat and healthy."),
            ("Do you provide edging and trimming along sidewalks and flower beds?", "Yes, our service includes edging and trimming to give your yard a polished look."),
            ("Can I schedule a one-time mowing service?", "Absolutely. We offer flexible scheduling options including one-time services for special occasions or yard refreshes."),
            ("Are your lawn mowers safe for my children and pets?", "Yes, we use well-maintained equipment designed with safety in mind for all clients."),
            ("What areas do you serve for lawn mowing?", "We proudly serve Wilmington, Newark, Bear, Newport, New Castle County, and surrounding communities — including Kennett Square, Avondale, Oxford, and Chester County, PA.")],
           "Frequently asked questions about our lawn mowing service")
    + cta("Get your lawn on our schedule", "Tell us about your yard and we'll send you a clear, upfront quote."), "/lawn-mowing")

# ---------- Property cleanup ----------
PAGINAS["/property-cleanup"] = ("Spring & Fall Yard Cleanup in PA & DE · Gallardo Landscaping",
    "Plan a spring or fall yard cleanup in Chester County, PA or New Castle County, DE. Tell us what needs attention and request an estimate.",
    hero("property-cleanup", "Spring & Fall Yard Cleanup in Chester and New Castle Counties", "Seasonal yard cleaning to restore beauty and health to your outdoor space.")
    + f"""<section class="s"><div class="wrap split"><img src="{IMG}limpieza-antes-despues.webp" alt="Front yard cleanup before and after" loading="lazy" style="aspect-ratio:1">
  <div><span class="eyebrow">Yard revival</span><h2>Comprehensive property cleanup solutions</h2>
  <p>A well-maintained property enhances curb appeal and prevents damage. Our cleanup services address overgrown areas, remove leaves, weeds, branches, and manage organic and inorganic debris.</p>
  <ul class="chk"><li>Spring refresh and fall preparation</li><li>Leaf, weed and branch removal</li><li>Brush clearing and overgrown areas</li><li>Debris hauled away</li></ul>
  <a class="btn v" href="/get-an-estimate/">Get an Estimate</a></div></div></section>"""
    + f"""<section class="s" style="padding-top:0"><div class="wrap"><img src="{IMG}limpieza-antes-despues-2.webp" alt="Overgrown yard cleared, before and after" width="930" height="563" loading="lazy" style="border-radius:18px;width:100%;max-width:930px;margin:0 auto"></div></section>"""
    + resenas()
    + cta("Get your property looking its best", "Contact us today to schedule your property cleanup and enjoy a pristine outdoor space."), "/property-cleanup")

# ---------- Fence ----------
tipos = [("Wood privacy fences", "Built for durability, privacy, and a clean natural look"), ("Split rail fences", "Perfect for a classic, open, and decorative boundary"),
         ("Vinyl fences", "Low maintenance, long-lasting, and modern appearance"), ("Chain link fences", "Affordable, strong, and great for security")]
PAGINAS["/fence-solution"] = ("Fence Installation & Repair in PA & DE · Gallardo Landscaping",
    "Explore wood, vinyl, chain link and split rail fencing. Request an installation or repair estimate in Chester County, PA or New Castle County, DE.",
    hero("fence-solutions", "Fence Installation & Repair in Chester and New Castle Counties", "Professional installation & repair for durable, long-lasting fences.")
    + beneficios("Fence types", "Wood, vinyl, chain link and split rail", tipos, ["cerca", "cerca", "cerca", "esc"])
    + f"""<section class="s" style="padding-top:0"><div class="wrap gal" style="grid-template-columns:repeat(3,1fr)">{"".join(f'<img src="{IMG}{i}" alt="{e(t)}" loading="lazy" style="aspect-ratio:4/3">' for i, t in [("cerca-madera.webp", "Wood privacy fence"), ("cerca-split-rail.webp", "Split rail fence and gate"), ("cerca-chain-link.webp", "Chain link fence and gate")])}</div></section>"""
    + f"""<section class="s alt"><div class="wrap split"><img src="{IMG}cerca-split-rail.webp" alt="Split rail fence with gate" loading="lazy">
  <div><span class="eyebrow">Our promise</span><h2>Reliable fence service you can count on</h2>
  <p>With years of hands-on experience, we help homeowners protect and enhance their properties with high-quality fence installation and repair services.</p>
  <p>We work closely with you to find the right solution that matches your property, your goals, and your budget — without cutting corners on quality.</p></div></div></section>
<section class="s"><div class="wrap split"><div><span class="eyebrow">Installation &amp; repair</span><h2>Professional fence installation and repair services</h2>
  <p>Whether you need a brand-new fence or repairs to an existing one, we've got you covered — from fixing damaged sections to building complete new fences.</p>
  <a class="btn v" href="/get-an-estimate/">Schedule an on-site estimate</a></div><img src="{IMG}cerca-madera.webp" alt="New wood privacy fence" loading="lazy"></div></section>"""
    + resenas()
    + cta("Ready for a new fence?", "Request an estimate and we'll schedule your on-site visit."), "/fence-solution")

# ---------- Project showcase ----------
PAGINAS["/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting"] = ("Weekly mowing keeps Landenberg lawn neat and inviting | Gallardo Landscaping LLC",
    "A recent weekly lawn mowing project in Landenberg, PA by Gallardo Landscaping LLC.",
    f"""<section class="page-h"><div class="wrap"><span class="eyebrow" style="color:var(--lime)">Project showcase · November 2026 · Landenberg, PA</span>
  <h1>Weekly mowing keeps Landenberg lawn neat and inviting</h1></div></section>
<section class="s"><div class="wrap grid g3">
  <div class="card"><h2 style="font-size:20px;font-weight:600">Summary</h2><p>Even established lawns can get unruly without regular care. This Landenberg property needed a steady mowing schedule to stay healthy and look its best throughout the growing season.</p></div>
  <div class="card"><h2 style="font-size:20px;font-weight:600">The work</h2><ul class="chk" style="color:var(--s)"><li>Weekly lawn mowing, focusing on open yard areas</li><li>Consistent grass height for a uniform look</li><li>Skipped fenced and pool areas as requested</li></ul></div>
  <div class="card"><h2 style="font-size:20px;font-weight:600">The outcome</h2><p>The property now has a cleaner appearance and the grass is more manageable. Regular mowing also helps prevent overgrowth and supports a thicker, greener lawn over time.</p></div>
</div></section>
<section class="s alt"><div class="wrap split"><img src="{IMG}podadora-equipo-800.webp" alt="Gallardo Landscaping mowing with a zero-turn mower" width="800" height="800" loading="lazy"><div><span class="eyebrow">Weekly mowing</span><h2>Steady care, all season</h2><p class="lead">Weekly visits keep the grass at a consistent height and the yard looking its best from spring to fall.</p><a class="btn v" href="/get-an-estimate/">Get an Estimate</a></div></div></section>"""
    + cta("Could your yard use the same steady care?", "Tell us about your lawn and we'll send a clear, upfront quote."), MENU[4][1])

# ---------- Get an estimate (la forma de CrewDay dentro de la página) ----------
PAGINAS["/get-an-estimate"] = ("Get an Estimate | Gallardo Landscaping LLC",
    "Request a free estimate from Gallardo Landscaping LLC for lawn mowing, landscaping, hardscaping, fences or snow removal.",
    f"""<section class="page-h"><div class="wrap"><h1>Request an estimate</h1>
  <p>Tell us about your property and what you need. We'll get back to you with next steps, usually within one business day. Prefer to talk? Call <a href="tel:{TEL}" style="color:#fff">{TEL_TXT}</a>.</p></div></section>
<section class="s" style="padding-top:40px"><div class="wrap" style="max-width:760px"><div class="forma-box">
  <iframe id="forma" src="{FORMA}" title="Estimate request form" loading="eager"></iframe>
</div>
<p style="font-size:14px;color:var(--s);margin-top:14px">If the form doesn't load, <a href="{FORMA}">open it here</a>.</p></div></section>
<script>
// La forma avisa su altura y cuándo se mandó; aquí se ajusta el tamaño y se lleva al cliente a la página de gracias.
var enviada=false;
window.addEventListener("message",function(ev){{
  if(ev.origin!=="https://gallardo-crewday.netlify.app"||!ev.data||ev.data.crewday!=="solicitud")return;
  if(ev.data.alto)document.getElementById("forma").style.height=(ev.data.alto+20)+"px";
  if(ev.data.enviada&&!enviada){{enviada=true;var ir=function(){{location.href="/thank-you/";}};if(typeof window.gtag==="function"){{window.gtag("event","generate_lead",{{event_callback:ir}});setTimeout(ir,1000);}}else ir();}}
}});
</script>""", "")

# ---------- Thank you ----------
PAGINAS["/thank-you"] = ("Thank you | Gallardo Landscaping LLC", "We received your request. Gallardo Landscaping will contact you soon.",
    f"""<section class="page-h"><div class="wrap"><h1>Thanks for reaching out!</h1>
  <p>We received your request. Gallardo Landscaping will contact you shortly. In the meantime, explore our services and recent projects.</p>
  <p><a class="btn" href="/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting/">See our work</a></p></div></section>""" + resenas(), "")

# ---------- Privacy / Terms ----------
CONTACTO = f"<p>{NOMBRE}<br>254 Waterway Rd, Oxford, PA 19363<br>Phone: <a href=\"tel:{TEL}\">{TEL_TXT}</a><br>Email: <a href=\"mailto:{CORREO}\">{CORREO}</a></p>"
PAGINAS["/privacy-policy"] = ("Privacy Policy | Gallardo Landscaping LLC", "How Gallardo Landscaping LLC collects, uses and protects your personal information.",
    f"""<section class="page-h"><div class="wrap"><h1>Privacy Policy</h1><p>Last updated: December 18, 2026</p></div></section>
<section class="s"><div class="wrap legal">
<p>This Privacy Policy explains how {NOMBRE} ("Gallardo Landscaping," "we," "us") collects, uses and protects your personal information when you visit our website, request a quote, use our services or receive text messages from us.</p>
<h2>Information we collect</h2><ul><li>Contact details you give us: name, phone number, email address and service address.</li>
<li>Information about your property and the services you request, including notes and photos taken during estimates and service visits.</li>
<li>Records of quotes, appointments, invoices and payments.</li><li>Your text message preferences, including whether you agreed to receive texts and any opt-out requests.</li></ul>
<h2>How we use your information</h2><ul><li>To prepare quotes, schedule and perform services, and send invoices and receipts.</li>
<li>To contact you about appointments, schedule changes, quotes, invoices, payments and service updates.</li>
<li>To send occasional offers and seasonal service announcements, only if you agreed to receive them.</li><li>To improve our services and keep accurate business records.</li></ul>
<h2>Text messages (SMS)</h2><p>If you agree to receive text messages from Gallardo Landscaping, we use your phone number to send the messages described in our <a href="/terms-and-conditions/">Terms &amp; Conditions</a>. You can reply STOP at any time to stop receiving texts, or HELP for help. Message and data rates may apply.</p>
<p>We do not sell or share your SMS opt-in data or personal information with third parties for marketing purposes.</p>
<h2>How we share information</h2><p>We do not sell your personal information. We share it only with service providers that help us run our business, such as our scheduling software, payment processors and text message and email providers, and only so they can provide those services to us. We may also share information when required by law.</p>
<h2>How we protect your information</h2><p>We use reasonable safeguards to protect your information. Access is limited to our staff and service providers who need it to serve you.</p>
<h2>Your choices</h2><p>You can ask us to update or delete your contact information, or stop receiving texts or emails, at any time by contacting us.</p>
<h2>Contact us</h2>{CONTACTO}
</div></section>""", "")
PAGINAS["/terms-and-conditions"] = ("Terms & Conditions | Gallardo Landscaping LLC", "Terms & Conditions, including SMS terms, for Gallardo Landscaping LLC.",
    f"""<section class="page-h"><div class="wrap"><h1>Terms &amp; Conditions</h1><p>Last updated: December 18, 2026</p></div></section>
<section class="s"><div class="wrap legal">
<p>These Terms &amp; Conditions apply to the website, quotes, services and text messages of {NOMBRE} ("Gallardo Landscaping," "we," "us"), a landscaping and lawn care company serving Chester County, PA and New Castle County, DE.</p>
<h2>Quotes and services</h2><p>Quotes are valid for the period stated on each quote. Services are scheduled after you approve a quote and pay any required deposit. Schedules may change due to weather or other conditions; we will let you know when a visit moves.</p>
<h2>Payments</h2><p>Invoices are due as stated on each invoice. If you save a card with us for automatic payment, you authorize Gallardo Landscaping to charge that card for completed services.</p>
<h2>SMS Terms</h2><ul>
<li><b>Program:</b> Gallardo Landscaping sends text messages about appointments and schedule changes, quotes, invoices, payment reminders, service updates, and occasional offers and seasonal service announcements.</li>
<li><b>Consent:</b> You receive service texts only if you checked the service text message box on our estimate request form, and marketing texts only if you checked the separate marketing text message box. Each consent is optional and is not a condition of purchase.</li>
<li><b>Message frequency:</b> Message frequency varies.</li><li><b>Costs:</b> Message and data rates may apply.</li>
<li><b>Opt out:</b> Reply STOP to any message to stop receiving texts. You will receive one message confirming you have been unsubscribed.</li>
<li><b>Help:</b> Reply HELP for help, or contact us at {TEL_TXT} or {CORREO}.</li>
<li><b>Carriers:</b> Carriers are not liable for delayed or undelivered messages.</li>
<li><b>Privacy:</b> We do not sell or share your SMS opt-in data or personal information with third parties for marketing purposes. See our <a href="/privacy-policy/">Privacy Policy</a>.</li></ul>
<h2>Changes to these terms</h2><p>We may update these Terms &amp; Conditions. The date at the top shows the latest version.</p>
<h2>Contact us</h2>{CONTACTO}
</div></section>""", "")

if os.path.isdir(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)
with open(os.path.join(OUT, "estilo.css"), "w") as f: f.write(CSS.strip() + "\n")
shutil.copytree(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fotos"), os.path.join(OUT, "img"))
shutil.copy(os.path.join(OUT, "img", "favicon-48.png"), os.path.join(OUT, "favicon.ico"))
import re, sys
VISTA = "vista" in sys.argv  # para abrir en la computadora sin servidor: links relativos a .../index.html

def relativos(txt, ruta):
    if not VISTA: return txt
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

for ruta, (titulo, desc, cuerpo, activa) in PAGINAS.items():
    carpeta = OUT if ruta == "/" else os.path.join(OUT, ruta.strip("/"))
    os.makedirs(carpeta, exist_ok=True)
    with open(os.path.join(carpeta, "index.html"), "w") as f: f.write(relativos(pagina(ruta, titulo, desc, cuerpo, activa=activa), ruta))
urls = "".join(f"<url><loc>{SITIO}{r if r == '/' else r + '/'}</loc></url>" for r in PAGINAS if r != "/thank-you")
with open(os.path.join(OUT, "sitemap.xml"), "w") as f: f.write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
open(os.path.join(OUT, ".nojekyll"), "w").close()
if not VISTA:
    with open(os.path.join(OUT, "CNAME"), "w") as f: f.write("www.gallardolandscape.com\n")
with open(os.path.join(OUT, "robots.txt"), "w") as f: f.write(f"User-agent: *\nAllow: /\nSitemap: {SITIO}/sitemap.xml\n")
with open(os.path.join(OUT, "404.html"), "w") as f: f.write(pagina("/404", "Page not found | Gallardo Landscaping LLC", "Page not found",
    '<section class="page-h"><div class="wrap"><h1>Page not found</h1><p>The page you are looking for has moved.</p><p><a class="btn" href="/">Go to the home page</a></p></div></section>'))
print("ok", len(PAGINAS), "páginas")
