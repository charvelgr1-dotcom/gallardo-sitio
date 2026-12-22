"""Datos estructurados (JSON-LD) del sitio. Fase 3.3.

Una sola entidad de empresa con identificador permanente SITIO + "/#business" (HomeAndConstructionBusiness),
publicada en la portada junto con WebSite. Las demás páginas solo la referencian por @id:
- servicios: Service con provider -> #business
- About Us: AboutPage con about/mainEntity -> #business
- todas las indexables menos la portada: BreadcrumbList

Negocio de área de servicio: sin address, geo ni hasMap (decisión del propietario; ver contenido/negocio.json,
"privacidad"). areaServed sale solo de area_servicio.zonas. sameAs solo con perfiles verificados y marcados
en_schema. Nunca aggregateRating ni Review propios, ni precios.
"""
import json
import re

from .config import IMG
from .negocio import NOMBRE, SITIO, TEL, CORREO, HORAS, AREAS, PERFILES, MENU, PUBLICAR_DIRECCION

ID_NEGOCIO = SITIO + "/#business"
ID_WEB = SITIO + "/#website"
_DIAS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _hora24(txt):
    m = re.fullmatch(r"\s*(\d{1,2}):(\d{2})\s*(AM|PM)\s*", txt, re.I)
    if not m:
        raise ValueError(f"hora no reconocida: {txt!r}")
    h, mi, ap = int(m.group(1)), m.group(2), m.group(3).upper()
    h = (0 if h == 12 else h) + (12 if ap == "PM" else 0)
    return f"{h:02d}:{mi}"


def horario():
    """openingHoursSpecification desde negocio.json, agrupando días con el mismo horario. Los días cerrados se omiten."""
    grupos = {}
    for dia, horas in HORAS:
        if dia not in _DIAS:
            raise ValueError(f"día no reconocido: {dia!r}")
        if horas.strip().lower() == "closed":
            continue
        abre, cierra = re.split(r"\s*[–-]\s*", horas.strip())
        grupos.setdefault((_hora24(abre), _hora24(cierra)), []).append(dia)
    return [{"@type": "OpeningHoursSpecification", "dayOfWeek": [f"https://schema.org/{d}" for d in dias],
             "opens": a, "closes": c} for (a, c), dias in grupos.items()]


def zonas():
    return [{"@type": "AdministrativeArea", "name": f'{z["nombre"]}, {z["region"]}',
             "containedInPlace": {"@type": "State", "name": z["estado_nombre"]}} for z in AREAS]


def perfiles_schema():
    return [p["url"] for p in PERFILES if p.get("verificado") is True and p.get("en_schema") is True and p.get("url")]


def negocio():
    nodo = {
        "@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "@id": ID_NEGOCIO,
        "name": NOMBRE, "legalName": NOMBRE, "url": SITIO + "/", "telephone": TEL, "email": CORREO,
        "logo": {"@type": "ImageObject", "url": SITIO + IMG + "logo.webp", "width": 600, "height": 228},
        "image": [SITIO + IMG + "compartir.png", SITIO + IMG + "podadora.webp"],
        "description": ("Family-owned lawn care, landscaping, hardscaping, fence and snow removal company serving "
                        "homes and businesses in Chester County, PA and New Castle County, DE."),
        "areaServed": zonas(),
        "openingHoursSpecification": horario(),
    }
    sp = perfiles_schema()
    if sp:
        nodo["sameAs"] = sp
    if PUBLICAR_DIRECCION:  # nunca con el domicilio particular; solo una dirección comercial futura y verificada
        raise ValueError("publicar_direccion=true no está implementado: requiere una dirección comercial verificada.")
    return nodo


def sitio_web():
    return {"@context": "https://schema.org", "@type": "WebSite", "@id": ID_WEB, "url": SITIO + "/",
            "name": NOMBRE, "inLanguage": "en-US", "publisher": {"@id": ID_NEGOCIO}}


def _nombre_servicio(ruta):
    return next((t for t, h in MENU if h == ruta), None)


def servicio(ruta, canon, desc, imagen=None, respaldo=None, extra=None):
    # Nombre visible del menú; si el servicio no está en el menú, el nombre de su página.
    # extra (Fase 3.4.3-A, opcional desde el JSON "servicio_schema"): name, serviceType y description propios.
    extra = extra or {}
    nombre = extra.get("name") or _nombre_servicio(ruta) or respaldo
    nodo = {"@context": "https://schema.org", "@type": "Service", "@id": canon + "#service", "name": nombre,
            "serviceType": extra.get("serviceType") or nombre, "description": extra.get("description") or desc,
            "url": canon, "provider": {"@id": ID_NEGOCIO}, "areaServed": zonas()}
    if imagen:
        nodo["image"] = SITIO + IMG + imagen
    return nodo


def pagina_acerca(canon, titulo, desc, lastmod):
    return {"@context": "https://schema.org", "@type": "AboutPage", "@id": canon + "#aboutpage", "url": canon,
            "name": titulo, "description": desc, "dateModified": lastmod, "isPartOf": {"@id": ID_WEB},
            "about": {"@id": ID_NEGOCIO}, "mainEntity": {"@id": ID_NEGOCIO}}


def migas(canon, nombre, padre=None):
    # padre (Fase 3.7, opcional): {"nombre", "ruta"} de la página intermedia, por ejemplo Service Areas.
    pasos = [("Home", SITIO + "/")] + ([(padre["nombre"], SITIO + padre["ruta"])] if padre else []) + [(nombre, canon)]
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(pasos, 1)]}


def bloques(ruta, titulo, desc, canon, meta):
    """Lista de nodos JSON-LD de una página (cada uno va en su propio <script>)."""
    nodos = []
    if ruta == "/":
        nodos += [sitio_web(), negocio()]
    if meta.get("tipo") == "servicio":
        nodos.append(servicio(ruta, canon, desc, meta.get("imagen"), meta.get("nombre") or titulo, meta.get("servicio_schema")))
    if meta.get("schema") == "AboutPage":
        nodos.append(pagina_acerca(canon, titulo, desc, meta.get("lastmod")))
    if meta.get("indexable") and ruta != "/":
        nodos.append(migas(canon, meta.get("nombre") or titulo, meta.get("padre")))
    return nodos


def html(nodos):
    # "</" escapado para que ningún texto cierre el <script>.
    return "\n".join('<script type="application/ld+json">' + json.dumps(n, ensure_ascii=False).replace("</", "<\\/") + "</script>"
                     for n in nodos)
