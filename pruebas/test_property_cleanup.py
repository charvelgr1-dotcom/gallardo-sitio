"""Pruebas de la Fase 3.4.3-B: página comercial de Property Cleanup (Spring & Fall Yard Cleanup).

Comprueban las temporadas, la recomendación de tres visitas, el último corte por separado, las opciones de
disposición, que el servicio sea personalizable, la ausencia de precios, de gutter cleaning y de datos
privados, los accesos rápidos y sus anclas, y los enlaces. Ejecutar:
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
from sitio.paginas import construir  # noqa: E402
from test_contenido import copia_contenido, escribir, generar, leer_json  # noqa: E402
from util_cobertura import RUTAS as ZONAS_37, sin_cobertura, sin_fotos  # Fase 3.7

JSON_PC = os.path.join(RAIZ, "contenido", "servicios", "property-cleanup.json")


def texto(h):
    sin = re.sub(r"<script.*?</script>|<style.*?</style>", " ", h, flags=re.S)
    return htmlmod.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", sin)))


class PropertyCleanup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.cont = copia_contenido(cls.tmp)
        cls.out = os.path.join(cls.tmp, "out")
        _, _, informe = generar(cls.cont, cls.out)
        assert not informe.errores, informe.errores
        with open(os.path.join(cls.out, "property-cleanup", "index.html"), encoding="utf-8") as f:
            cls.h = f.read()
        cls.main = cls.h.split("<main>")[1].split("</main>")[0]
        cls.t = texto(cls.main)
        cls.datos = leer_json(JSON_PC)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def seccion(self, ident):
        return re.search(rf'<section [^>]*id="{ident}".*?</section>', self.main, re.S).group(0)

    # --- SEO ---
    def test_seo(self):
        self.assertIn("<title>Spring &amp; Fall Yard Cleanup in PA &amp; DE | Gallardo</title>", self.h)
        self.assertIn('<meta name="description" content="Spring and fall yard cleanup, leaf removal, garden bed cleanup and mulching '
                      'in Chester County, PA and New Castle County, DE. Request an estimate.">', self.h)
        self.assertIn('<meta property="og:title" content="Spring &amp; Fall Yard Cleanup in PA &amp; DE | Gallardo">', self.h)
        self.assertEqual(re.findall(r"<h1[^>]*>(.*?)</h1>", self.h),
                         ["Spring &amp; Fall Yard Cleanup Services in Chester County, PA &amp; New Castle County, DE"])
        self.assertEqual(re.findall(r'<link rel="canonical" href="([^"]+)">', self.h), ["https://www.gallardolandscape.com/property-cleanup/"])

    def test_schema(self):
        nodos = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.h)]
        self.assertEqual([n["@type"] for n in nodos], ["Service", "BreadcrumbList"])
        srv = nodos[0]
        self.assertEqual(srv["name"], "Spring & Fall Yard Cleanup")
        self.assertEqual(srv["serviceType"], "Seasonal Yard Cleanup and Leaf Removal")
        self.assertEqual(srv["provider"], {"@id": "https://www.gallardolandscape.com/#business"})
        self.assertEqual([a["containedInPlace"]["name"] for a in srv["areaServed"]], ["Pennsylvania", "Delaware"])
        self.assertTrue(srv["image"].endswith("limpieza-antes-despues.webp"))
        todo = json.dumps(nodos)
        for prohibido in ("aggregateRating", "Review", "FAQPage", "offers", "price", "address", "geo"):
            self.assertNotIn(f'"{prohibido}', todo)
        self.assertEqual(nodos[1]["itemListElement"][1]["name"], "Property Cleanup")

    def test_secciones_en_orden(self):
        h2 = [htmlmod.unescape(x) for x in re.findall(r"<h2>(.*?)</h2>", sin_fotos(self.main))]
        self.assertEqual(h2, ["Your Property. Your Priorities. Your Cleanup Plan.", "Spring Yard Cleanup Services",
                              "Fall Yard Cleanup & Leaf Removal", "How Many Fall Cleanup Visits Do You Need?",
                              "Choose What Happens to Your Leaves", "More Than Seasonal Yard Cleanup",
                              "A Simple Cleanup Process", "Why Choose Gallardo Landscaping?",
                              "How Much Does Yard Cleanup Cost?", "Spring & Fall Cleanup Service Areas",
                              "Frequently Asked Questions About Yard Cleanup", "Keep Your Property Looking Its Best",
                              "Ready to Refresh Your Property?"])

    # --- Políticas ---
    def test_temporadas(self):
        p = self.datos["politicas"]
        self.assertIn(f'Beginning in {p["primavera_inicio"]}', self.seccion("spring-cleanup"))
        self.assertIn(p["otono"], texto(self.seccion("fall-cleanup")))
        self.assertIn("Our spring cleanup services begin in March.", self.t)
        self.assertIn("scheduled from late November through December.", self.t)

    def test_tres_visitas_como_recomendacion(self):
        self.assertEqual(self.datos["politicas"]["visitas_recomendadas_otono"], 3)
        self.assertIn("we recommend three cleanup visits", self.t)
        self.assertIn("Three visits are a recommendation, not a mandatory service package.", self.t)
        self.assertIsNone(re.search(r"three visits (are )?included|package price|one price", self.t, re.I))

    def test_ultimo_corte_por_separado(self):
        self.assertIn("Final mowing is estimated and charged separately from your fall cleanup.", self.t)
        self.assertIn("Final lawn mowing is highly recommended but is estimated and charged separately.", self.t)

    def test_opciones_de_disposicion(self):
        for frase in ["Leaf Hauling & Removal", "Designated Wooded Areas", "Curbside Leaf Collection Preparation",
                      "designated wooded areas on your own property", "according to applicable local guidelines"]:
            self.assertIn(frase, self.t)
        self.assertIsNone(re.search(r"neighbor|storm drain|\bdrains?\b|public land|into the street", self.t, re.I))

    def test_servicio_personalizable_y_sin_presencia(self):
        for frase in ["Choose the services that make sense for your property and your budget",
                      "select the services that best fit your needs and budget",
                      "can include the following services",
                      "You do not need to be home during your scheduled cleanup."]:
            self.assertIn(frase, self.t)

    # --- Restricciones ---
    def test_sin_precios_ni_tarifas(self):
        self.assertIsNone(re.search(r"\$\s?\d|\d+\s?%|per (hour|visit|bag|yard)|hourly rate|/hr\b|minimum (charge|price)|discount|promo",
                                    self.t, re.I))

    def test_sin_servicios_no_autorizados(self):
        for patron in [r"gutter", r"hazardous", r"tree removal", r"stump", r"arborist", r"demolition", r"interior",
                       r"junk removal", r"guarantee", r"warranty", r"same.day", r"within \d+"]:
            self.assertIsNone(re.search(patron, self.t, re.I), patron)

    def test_sin_informacion_privada(self):
        self.assertEqual(revisar_texto(self.h), [])
        for palabra in [r"\bemployees?\b", r"\bcrews?\b", r"\btrucks?\b", r"\btrailers?\b", r"\broutes?\b", r"\bcapacity\b"]:
            self.assertIsNone(re.search(palabra, self.t, re.I), palabra)

    def test_sin_contenido_provisional(self):
        self.assertIsNone(re.search(r"lorem|ipsum|placeholder|\bTBD\b|\bTODO\b|coming soon|\{|\}|\[|\]", self.t, re.I))

    # --- Accesos rápidos, anclas y enlaces ---
    def test_accesos_rapidos_y_anclas(self):
        nav = re.search(r'<nav class="accesos" aria-label="[^"]+">.*?</nav>', self.main, re.S).group(0)
        self.assertEqual(re.findall(r'href="([^"]+)"', nav), ["#spring-cleanup", "#fall-cleanup"])
        self.assertIn("Spring Cleanup", nav)
        self.assertIn("Fall Cleanup", nav)
        for ident in ("spring-cleanup", "fall-cleanup"):
            self.assertEqual(self.main.count(f'id="{ident}"'), 1)
        # Los accesos van justo debajo del hero.
        self.assertLess(self.main.index('<nav class="accesos"'), self.main.index("<h2>"))
        self.assertGreater(self.main.index('<nav class="accesos"'), self.main.index("</h1>"))

    def test_sin_desplazamiento_suave_global(self):
        with open(os.path.join(self.out, "estilo.css"), encoding="utf-8") as f:
            reglas = re.sub(r"/\*.*?\*/", "", f.read(), flags=re.S).replace(" ", "")
        self.assertNotIn("scroll-behavior:smooth", reglas)

    def test_enlaces_internos_exactos(self):
        enlaces = set(re.findall(r'href="([^"]+)"', sin_fotos(self.main)))
        self.assertEqual(enlaces, {"#spring-cleanup", "#fall-cleanup", "/get-an-estimate/landscaping/", "tel:+14847536742",
                                   "/lawn-mowing/", "/landscaping/"} | (ZONAS_37 & enlaces))

    def test_botones_de_temporada_con_medicion(self):
        self.assertIn('href="/get-an-estimate/landscaping/" data-ga-ubicacion="spring_cleanup">Request a Spring Cleanup Estimate</a>', self.seccion("spring-cleanup"))
        self.assertIn('href="/get-an-estimate/landscaping/" data-ga-ubicacion="fall_cleanup">Request a Fall Cleanup Estimate</a>', self.seccion("fall-cleanup"))
        self.assertIn('function donde(a){return a.getAttribute("data-ga-ubicacion")||(', self.h)
        with open(os.path.join(self.out, "about-us", "index.html"), encoding="utf-8") as f:
            self.assertNotIn("data-ga-ubicacion", f.read())  # las páginas sin botones medidos conservan su script original

    def test_imagenes_existentes_con_proporcion_correcta(self):
        imgs = re.findall(r"<img [^>]+>", sin_fotos(self.main))
        archivos = [re.search(r'src="/img/([^"]+)"', i).group(1) for i in imgs]
        self.assertEqual(archivos, ["mascota-property-cleanup-480.webp", "limpieza-antes-despues.webp", "limpieza-antes-despues-2.webp"])
        self.assertIn('src="/img/limpieza-antes-despues.webp" alt="Front yard cleanup before and after" width="600" height="600" loading="lazy"', sin_fotos(self.main))
        self.assertIn('src="/img/limpieza-antes-despues-2.webp" alt="Overgrown yard cleared, before and after" width="930" height="563" loading="lazy"', sin_fotos(self.main))

    def test_faq_accesibles(self):
        faqs = re.findall(r'<details class="faq"><summary>(.*?)</summary><p>(.*?)</p></details>', self.main)
        self.assertEqual(len(faqs), 12)
        self.assertTrue(all(q.strip() and a.strip() for q, a in faqs))

    def test_zonas(self):
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", sin_cobertura(self.main)))
        self.assertIn("We serve communities including Oxford, West Grove, Avondale, Kennett Square, Landenberg, and West Chester.", t)
        self.assertIn("including Newark, Bear, Wilmington, Hockessin, Middletown, Claymont, and nearby communities.", t)

    def test_ancla_inexistente_bloquea_el_build(self):
        tmp = tempfile.mkdtemp()
        try:
            cont = copia_contenido(tmp)
            d = leer_json(os.path.join(cont, "servicios", "property-cleanup.json"))
            d["secciones"][1]["items"][0]["href"] = "#winter-cleanup"
            escribir(cont, "servicios/property-cleanup.json", d)
            _, _, informe = construir(cont)
            self.assertTrue(any("ancla sin sección" in e for e in informe.errores))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
