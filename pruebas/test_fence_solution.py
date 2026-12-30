"""Pruebas de la Fase 3.4.3-D: página comercial de Fence Solutions (cercas, reparaciones, portones y buzones).

Comprueban el SEO, el orden de prioridad, las anclas, la tabla comparativa de cuatro cercas, las fotos autorizadas
sin repetir, las políticas confirmadas (estimados gratis, terceros desde $100, depósito del 50 %) y lo que NO se
ofrece en público: tarifa interna de reparación, garantías, pintura o staining, otros colores de vinilo, chain link
negro, materiales del cliente, condiciones de concreto y portones automáticos. También que la sección de servicios
subterráneos no traslade al cliente la llamada al 811 (en PA y DE la hace quien excava). Ejecutar:
python3 -m unittest discover -s pruebas -p "test_*.py"
"""
import html as htmlmod
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sitio.privacidad import revisar_texto  # noqa: E402
from test_contenido import copia_contenido, escribir, generar, leer_json  # noqa: E402
from util_cobertura import RUTAS as ZONAS_37, sin_cobertura, sin_fotos  # Fase 3.7

JSON_FS = os.path.join(RAIZ, "contenido", "servicios", "fence-solution.json")
ANCLAS = ["wood-privacy-fences", "split-rail-fences", "vinyl-fences", "chain-link-fences", "aluminum-pool-agricultural", "gates", "fence-repair", "mailbox-installation"]


def texto(h):
    sin = re.sub(r"<script.*?</script>|<style.*?</style>", " ", h, flags=re.S)
    return htmlmod.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", sin)))


class FenceSolutions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.cont = copia_contenido(cls.tmp)
        cls.out = os.path.join(cls.tmp, "out")
        _, _, informe = generar(cls.cont, cls.out)
        assert not informe.errores, informe.errores
        with open(os.path.join(cls.out, "fence-solution", "index.html"), encoding="utf-8") as f:
            cls.h = f.read()
        cls.main = cls.h.split("<main>")[1].split("</main>")[0]
        cls.t = texto(cls.main)
        cls.datos = leer_json(JSON_FS)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def seccion(self, ident):
        return re.search(rf'<section [^>]*id="{ident}".*?</section>', self.main, re.S).group(0)

    def seccion_con(self, titulo):
        return next(s for s in re.findall(r"<section .*?</section>", self.main, re.S) if f"<h2>{titulo}</h2>" in s)

    # --- SEO ---
    def test_seo(self):
        self.assertIn("<title>Fence Installation &amp; Repair in Chester &amp; New Castle Counties</title>", self.h)
        self.assertIn('<meta name="description" content="Wood, vinyl, split rail and chain link fence installation, repairs, gates and '
                      'mailbox installation in Chester County, PA and New Castle County, DE.">', self.h)
        self.assertIn('<link rel="canonical" href="https://www.gallardolandscape.com/fence-solution/">', self.h)
        # Fase 3.4.5: og:title comercial de la división; el <title> de buscadores no cambia.
        self.assertIn('<meta property="og:title" content="Gallardo Fencing | Fence Installation &amp; Repair">', self.h)
        self.assertEqual(re.findall(r"<h1[^>]*>(.*?)</h1>", self.h),
                         ["Fence Installation &amp; Repair in Chester County, PA &amp; New Castle County, DE"])

    def test_schema_service_y_migas(self):
        nodos = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.h, re.S)]
        srv = next(n for n in nodos if n["@type"] == "Service")
        self.assertEqual(srv["name"], "Fence Installation & Repair")
        self.assertEqual(srv["serviceType"], "Residential Fence Installation and Repair")
        self.assertEqual(srv["provider"], {"@id": "https://www.gallardolandscape.com/#business"})
        self.assertEqual([a["name"] for a in srv["areaServed"]], ["Chester County, PA", "New Castle County, DE"])
        self.assertIn("BreadcrumbList", {n["@type"] for n in nodos})
        for prohibido in ("FAQPage", "AggregateRating", "aggregateRating", "Review", "Offer", "Organization\", \"name"):
            self.assertNotIn(prohibido, json.dumps(nodos))

    def test_jerarquia_de_encabezados_con_h4(self):
        niveles = [int(n) for n in re.findall(r"<h([1-6])[ >]", self.main)]
        self.assertEqual(niveles.count(1), 1)
        self.assertIn(4, niveles)
        for a, b in zip(niveles, niveles[1:]):
            self.assertLessEqual(b - a, 1, "un encabezado salta un nivel")

    # --- Estructura y navegación ---
    def test_accesos_rapidos_y_anclas(self):
        nav = re.search(r'<nav class="accesos con-titulo".*?</nav>', self.main, re.S).group(0)
        self.assertIn("<h2>Explore Our Fencing Services</h2>", nav)
        self.assertIn("From a single damaged fence post to a complete property enclosure, we&#x27;re here to help.", nav)
        self.assertEqual(re.findall(r'href="#([^"]+)"', nav), ANCLAS)
        ids = re.findall(r'<section [^>]*id="([^"]+)"', self.main)
        for a in re.findall(r'href="#([^"]+)"', self.main):
            self.assertIn(a, ids, f"ancla sin sección: #{a}")

    def test_prioridad_de_servicios(self):
        ids = re.findall(r'<section class="[^"]*" id="([^"]+)"', self.main)
        self.assertEqual(ids[:4], ["wood-privacy-fences", "split-rail-fences", "vinyl-fences", "chain-link-fences"])
        self.assertLess(ids.index("fence-repair"), ids.index("mailbox-installation"))
        clases = dict((i, c) for c, i in re.findall(r'<section class="([^"]*)" id="([^"]+)"', self.main))
        for ident in ("wood-privacy-fences", "split-rail-fences", "fence-repair", "mailbox-installation"):
            self.assertIn("prioridad", clases[ident], ident)

    def test_sin_desplazamiento_suave(self):
        with open(os.path.join(self.out, "estilo.css"), encoding="utf-8") as f:
            css = re.sub(r"/\*.*?\*/", "", f.read(), flags=re.S)
        self.assertNotIn("scroll-behavior:smooth", css)

    def test_fotos_autorizadas_sin_repetir_y_mascota_solo_en_hero(self):
        archivos = re.findall(r'<img [^>]*src="/img/([^"]+)"', sin_fotos(self.main))
        self.assertEqual(archivos, ["mascota-fence-solutions-480.webp", "cerca-madera.webp", "cerca-split-rail.webp", "cerca-chain-link.webp"])
        for nombre, ancho, alto in (("cerca-madera", 508, 338), ("cerca-split-rail", 600, 449), ("cerca-chain-link", 600, 383)):
            img = re.search(rf'<img src="/img/{nombre}.webp"[^>]*>', sin_fotos(self.main)).group(0)
            self.assertIn(f'srcset="/img/{nombre}-300.webp 300w, /img/{nombre}.webp {ancho}w"', img)
            self.assertIn(f'width="{ancho}" height="{alto}" loading="lazy"', img)
            self.assertRegex(img, r'alt="[^"]{15,}"')
        self.assertEqual(sin_fotos(self.main).count("mascota-"), sin_fotos(self.main).split("</section>")[0].count("mascota-"))

    def test_tabla_comparativa(self):
        sec = self.seccion_con("Which Fence Is Right for Your Property?")
        tabla = re.search(r"<table>.*?</table>", sec, re.S).group(0)
        self.assertIn('<div class="comparativa ancha">', sec)
        self.assertEqual(re.findall(r'<th scope="col">([^<]+)</th>', tabla), ["Wood Privacy", "Split Rail", "Vinyl", "Chain Link"])
        self.assertEqual(re.findall(r'<th scope="row">([^<]+)</th>', tabla),
                         ["Privacy", "Maintenance", "Natural appearance", "Open visibility", "Pet enclosure", "Custom gates", "Best suited for"])
        self.assertEqual(tabla.count('data-col="Chain Link"'), 7)
        self.assertIn("Still deciding? We can walk your property with you and help you compare fencing options.", texto(sec))
        self.assertIn('data-ga-ubicacion="fence_comparison"', sec)

    # --- Políticas y restricciones comerciales ---
    def test_estimados_y_deposito(self):
        self.assertIn("Standard fence installation and repair estimates are free.", self.t)
        self.assertIn("start at $100 and vary based on the time required", self.t)
        self.assertIn("a 50% deposit is required to move forward with your fencing installation", self.t)
        self.assertIn("A 50% deposit is required for fence installation projects after estimate approval.", self.t)

    def test_sin_tarifa_interna_de_reparacion_ni_otros_precios(self):
        self.assertEqual(set(re.findall(r"\$\s?\d[\d,]*(?:\.\d+)?", self.t)), {"$100"})
        self.assertEqual(set(re.findall(r"\$\s?\d[\d,]*(?:\.\d+)?", json.dumps(self.datos["secciones"]))), {"$100"})
        self.assertEqual(set(re.findall(r"\d+\s?%", self.t)), {"50%"})
        t = self.t.lower()
        for patron in (r"140", r"minimum (charge|fee|repair)", r"per (foot|linear|post|hour)", r"discount", r"promotion", r"coupon"):
            self.assertIsNone(re.search(patron, t), patron)

    def test_sin_garantias_ni_promesas(self):
        t = self.t.lower()
        for palabra in ("warranty", "guarantee", "lifetime", "certified", "licensed", "escape-proof", "keeps all", "code-compliant",
                        "meets all", "best in", "#1", "number one"):
            self.assertNotIn(palabra, t)

    def test_sin_pintura_ni_staining_como_servicio(self):
        self.assertNotRegex(self.t.lower(), r"(we|our team) (offer|provide|apply|do)[^.]*(paint|stain)")
        self.assertNotRegex(self.t.lower(), r"(painting|staining) (service|option)s?")

    def test_vinilo_solo_blanco_y_chain_link_solo_galvanizado(self):
        vin = texto(self.seccion("vinyl-fences")).lower()
        for color in ("tan", "gray", "grey", "black", "clay", "almond", "khaki", "brown", "beige"):
            self.assertNotRegex(vin, rf"\b{color}\b", color)
        self.assertIn("white", vin)
        cl = texto(self.seccion("chain-link-fences")).lower()
        self.assertIn("galvanized", cl)
        for x in ("black", "vinyl-coated", "coated", "green"):
            self.assertNotIn(x, cl)
        self.assertNotRegex(self.t.lower(), r"black chain link|black vinyl|vinyl (is )?available in")

    def test_sin_materiales_del_cliente_ni_condiciones_de_concreto(self):
        t = self.t.lower()
        self.assertNotRegex(t, r"(your|customer|customer-supplied|client)[- ](own |supplied )?materials")
        self.assertEqual(t.count("concrete"), 1)
        self.assertIn("posts installed with concrete footings", t)
        for x in ("bag of concrete", "concrete is extra", "concrete charge", "concrete fee"):
            self.assertNotIn(x, t)

    def test_portones_sin_automatizacion(self):
        sec = texto(self.seccion("gates")).lower()
        for x in ("automatic", "electric", "motor", "opener", "keypad"):
            self.assertNotIn(x, sec)
        for x in ("single walk-through gates", "double gates", "sagging gate adjustments", "hinge and latch repairs"):
            self.assertIn(x, sec)

    def test_malla_split_rail_sin_garantizar_contencion(self):
        sec = texto(self.seccion("split-rail-fences"))
        self.assertIn("We offer black and green wire mesh options", sec)
        self.assertIn("Agricultural and animal enclosures, depending on project requirements", sec)
        self.assertNotRegex(sec.lower(), r"(keep|contain)s? (all|any|every) (animal|pet|dog)")

    def test_reparacion_con_comparacion_reparar_o_reemplazar(self):
        sec = self.seccion("fence-repair")
        self.assertIn('<h3 class="det-h3">Repair or Replace Your Fence?</h3>', sec)
        self.assertIn("<h4>Repair may be appropriate when</h4>", sec)
        self.assertIn("<h4>Replacement may be appropriate when</h4>", sec)
        self.assertIn('data-ga-ubicacion="fence_repair"', sec)
        self.assertIn("Transportation and disposal of old fencing materials are quoted separately.", self.t)

    def test_buzones_con_preguntas_propias_y_sin_normas_inventadas(self):
        sec = self.seccion("mailbox-installation")
        self.assertIn("<h2>Mailbox Installation &amp; Replacement in Chester County, PA and New Castle County, DE</h2>", sec)
        self.assertEqual(len(re.findall(r'<details class="faq">', sec)), 3)
        self.assertIn('href="/get-an-estimate/fencing/" data-ga-ubicacion="mailbox"', sec)
        st = texto(sec).lower()
        for x in ("usps", "postal regulation", "inches", "feet from", "height of"):
            self.assertNotIn(x, st)

    def test_servicios_publicos_sin_trasladar_obligaciones_del_contratista(self):
        sec = texto(self.seccion("before-installation"))
        self.assertIn("Underground utilities must be appropriately located before excavation begins.", sec)
        self.assertIn("invisible dog fences", sec)
        t = self.t.lower()
        self.assertNotRegex(t, r"(you|customer|homeowner)s? (must|are required to|need to) (call|contact) (811|pa one call|miss utility)")
        self.assertNotIn("liable", t)
        self.assertNotIn("hold harmless", t)

    def test_experiencia_y_temporada(self):
        self.assertIn("With over 10 years of hands-on fencing experience, our team handles", self.t)
        self.assertNotRegex(self.t, r"(company|business|Gallardo Landscaping) (has|have) (been )?[^.]{0,30}10 years")
        self.assertIn("Frozen ground may require rescheduling.", self.t)
        self.assertNotRegex(self.t.lower(), r"within \d+ (days|weeks)|guaranteed (date|schedule)")

    def test_resenas_y_proveedores(self):
        self.assertNotIn("John Watson", self.h)
        externos = [h for h in re.findall(r'href="([^"]+)"', self.main) if not h.startswith(("/", "#", "tel:"))]
        self.assertEqual(externos, [])
        for marca in ("®", "™"):
            self.assertNotIn(marca, self.t)

    def test_privacidad(self):
        self.assertEqual(revisar_texto(self.h), [])
        t = self.t.lower()
        for palabra in ("employees", "crew of", "trucks", "trailers", "skid steer", "auger", "customers served", "revenue"):
            self.assertNotIn(palabra, t)

    # --- Enlaces, zonas y medición ---
    def test_enlaces_internos_exactos(self):
        enlaces = set(re.findall(r'href="([^"#][^"]*)"', sin_fotos(self.main)))
        self.assertEqual(enlaces, {"/get-an-estimate/fencing/", "tel:+14847536742", "/landscaping/", "/property-cleanup/", "/lawn-mowing/", "/about-us/", "/hardscaping/"} | (ZONAS_37 & enlaces))  # Hardscaping: Fase 3.4.6

    def test_botones_por_seccion_con_medicion(self):
        esperado = {"wood-privacy-fences": "wood_privacy", "split-rail-fences": "split_rail", "fence-repair": "fence_repair", "mailbox-installation": "mailbox"}
        for ident, ga in esperado.items():
            self.assertIn(f'data-ga-ubicacion="{ga}"', self.seccion(ident))
        self.assertIn('data-ga-ubicacion="fencing_general"', self.main)
        self.assertEqual(self.main.count("data-ga-ubicacion="), 6)
        self.assertIn('data-ga-vista="service_view" data-ga-valor="fence-solution"', self.h)

    def test_faq_sin_repetir_la_de_buzones(self):
        sec = self.seccion_con("Frequently Asked Questions About Fence Installation")
        preguntas = re.findall(r"<summary>(.*?)</summary>", sec)
        self.assertEqual(len(preguntas), 12)
        self.assertEqual(len(set(preguntas)), 12)
        self.assertFalse(any("mailbox" in p.lower() for p in preguntas))
        self.assertIn("Fence posts are typically installed approximately three feet below ground level", self.t)

    def test_zonas(self):
        sec = texto(sin_cobertura(self.seccion_con("Local Fence Installation in Pennsylvania &amp; Delaware")))
        self.assertIn("Oxford, West Grove, Avondale, Kennett Square, Landenberg, and West Chester.", sec)
        self.assertIn("Wilmington, Newark, Bear, Newport, Claymont, and other communities throughout New Castle County.", sec)
        z = leer_json(os.path.join(RAIZ, "contenido", "zonas.json"))
        wc = next(c for c in z["comunidades"] if c["id"] == "west-chester-pa")
        self.assertEqual((wc["condado"], wc["autorizada"], wc["pagina"]), ("chester-county-pa", True, "service-areas/west-chester-pa"))


class CatalogoFence(unittest.TestCase):
    def test_subservicios_con_ancla_y_tarjeta_anterior(self):
        cat = leer_json(os.path.join(RAIZ, "contenido", "catalogo-servicios.json"))
        fs = next(s for s in cat["servicios"] if s["id"] == "fence-solution")
        self.assertTrue(fs["tarjeta"].startswith("Explore wood, vinyl, chain link and split rail fencing."))
        anclas = {x["id"]: x["ancla"] for x in fs["subservicios"]}
        self.assertEqual(anclas["mailbox-installation"], "#mailbox-installation")
        self.assertEqual(anclas["fence-repair"], "#fence-repair")
        self.assertEqual(anclas["wood-fence"], "#wood-privacy-fences")


if __name__ == "__main__":
    unittest.main()
