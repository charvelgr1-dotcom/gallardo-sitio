"""Pruebas de la Fase 3.4.3-A: página comercial de Lawn Mowing.

Comprueban que la página publique exactamente las políticas confirmadas por el propietario, sin precios,
sin datos privados, sin contenido provisional y sin enlaces a páginas inexistentes, y que las demás páginas
no cambien. Ejecutar: python3 -m unittest discover -s pruebas -p "test_*.py"
"""
import html as htmlmod
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sitio.privacidad import revisar_texto  # noqa: E402
from test_contenido import copia_contenido, generar, leer_json  # noqa: E402

JSON_LM = os.path.join(RAIZ, "contenido", "servicios", "lawn-mowing.json")
PROYECTO = "/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting/"


def texto(h):
    sin = re.sub(r"<script.*?</script>|<style.*?</style>", " ", h, flags=re.S)
    return htmlmod.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", sin)))


class LawnMowing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cont = copia_contenido(cls.tmp)
        cls.out = os.path.join(cls.tmp, "out")
        _, _, informe = generar(cont, cls.out)
        assert not informe.errores, informe.errores
        with open(os.path.join(cls.out, "lawn-mowing", "index.html"), encoding="utf-8") as f:
            cls.h = f.read()
        cls.main = cls.h.split("<main>")[1].split("</main>")[0]
        cls.t = texto(cls.main)
        cls.datos = leer_json(JSON_LM)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # --- SEO ---
    def test_seo_title_descripcion_h1_canonical(self):
        self.assertIn("<title>Lawn Mowing in Chester &amp; New Castle Counties | Gallardo</title>", self.h)
        self.assertIn('content="Weekly, biweekly and one-time lawn mowing in Chester County, PA and New Castle County, DE. '
                      'Residential and commercial service. No contracts required."', self.h)
        h1 = re.findall(r"<h1[^>]*>(.*?)</h1>", self.h)
        self.assertEqual(h1, ["Lawn Mowing Services in Chester County, PA &amp; New Castle County, DE"])
        self.assertEqual(re.findall(r'<link rel="canonical" href="([^"]+)">', self.h), ["https://www.gallardolandscape.com/lawn-mowing/"])

    def test_schema_service_y_migas(self):
        nodos = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.h)]
        tipos = [n["@type"] for n in nodos]
        self.assertEqual(tipos, ["Service", "BreadcrumbList"])
        srv = nodos[0]
        self.assertEqual(srv["name"], "Lawn Mowing")
        self.assertEqual(srv["serviceType"], "Lawn Mowing Services")
        self.assertEqual(srv["provider"], {"@id": "https://www.gallardolandscape.com/#business"})
        self.assertEqual(srv["url"], "https://www.gallardolandscape.com/lawn-mowing/")
        self.assertTrue(srv["image"].endswith("podadora-equipo-800.webp"))
        self.assertEqual([a["name"] for a in srv["areaServed"]], ["Chester County, PA", "New Castle County, DE"])
        todo = json.dumps(nodos)
        for prohibido in ("aggregateRating", "Review", "FAQPage", "offers", "price", "address", "geo"):
            self.assertNotIn(f'"{prohibido}', todo)
        self.assertEqual(nodos[1]["itemListElement"][1]["name"], "Lawn Mowing")

    def test_secciones_en_orden(self):
        h2 = [htmlmod.unescape(x) for x in re.findall(r"<h2>(.*?)</h2>", self.main)]
        self.assertEqual(h2, ["What's Included in Every Lawn Mowing Visit", "Choose the Right Mowing Schedule",
                              "Getting Started Is Easy", "Reliable Communication, Even When It Rains",
                              "Residential & Commercial Lawn Mowing", "See Our Lawn Mowing Work",
                              "What Our Lawn Mowing Customers Say", "What to Know Before Your First Visit",
                              "Lawn Mowing Service Areas", "Frequently Asked Questions About Lawn Mowing",
                              "Complete Your Property Maintenance", "Ready for a Lawn You Can Enjoy?"])

    # --- Políticas confirmadas ---
    def test_politicas_autorizadas_presentes(self):
        for frase in ["April 1 through November 15", "No contracts required", "without requiring a contract",
                      "A credit card is required on file", "charged automatically after each completed mowing service",
                      "does not include bagging or collecting grass clippings",
                      "Garden bed maintenance is not included",
                      "we do not use string trimmers near air conditioning units or pool areas",
                      "does not move personal belongings or lawn decorations",
                      "two to three mowing visits",
                      "move your visit to the following day"]:
            self.assertIn(frase, self.t, frase)

    def test_temporada_coincide_con_politicas(self):
        p = self.datos["politicas"]["temporada"]
        self.assertIn(f'{p["inicio"]} through {p["fin"]}', self.t)
        self.assertEqual(len(re.findall(r"April 1 through November 15", self.t)), 1)

    def test_frecuencias_disponibles(self):
        tarjetas = re.findall(r'<div class="card[^"]*">(?:<span class="insignia">([^<]*)</span>)?<h3>([^<]*)</h3>', self.main)
        nombres = [n for _, n in tarjetas if "Lawn Mowing" in n and n.split()[0] in ("Weekly", "Biweekly", "One-Time")]
        self.assertEqual(nombres, ["Weekly Lawn Mowing", "Biweekly Lawn Mowing", "One-Time Lawn Mowing"])
        self.assertIn('<div class="card destacada mp"><span class="insignia">Recommended</span><h3>Weekly Lawn Mowing</h3>', self.main)
        self.assertEqual(self.main.count('class="insignia"'), 1)

    def test_sin_precios_ni_promociones(self):
        self.assertIsNone(re.search(r"\$\s?\d|\d+\s?%|per (visit|hour|acre|cut)|discount|% off|promo|limited time|today only", self.t, re.I))

    def test_sin_promesas_no_confirmadas(self):
        for frase in ["guarantee", "warranty", "certified", "licensed", "insured", "same day", "same-day", "within 24",
                      "immediately", "cancel"]:
            self.assertNotIn(frase, self.t.lower(), frase)

    def test_sin_informacion_privada_ni_operativa(self):
        self.assertEqual(revisar_texto(self.h), [])
        for palabra in [r"\bemployees?\b", r"\bcrews?\b", r"\btrucks?\b", r"\btrailers?\b", r"\broutes?\b", r"\bcapacity\b"]:
            self.assertIsNone(re.search(palabra, self.t, re.I), palabra)

    def test_sin_contenido_provisional(self):
        self.assertIsNone(re.search(r"lorem|ipsum|placeholder|\bTBD\b|\bTODO\b|coming soon|\{|\}|\[|\]", self.t, re.I))
        self.assertNotIn("Do I need to be home", self.h)  # pendiente editorial: no se publica

    # --- Componentes ---
    def test_hero(self):
        hero = self.main.split("</section>")[0]
        self.assertIn("Spend less time mowing and more time enjoying your yard.", hero)
        self.assertEqual(re.findall(r'<ul class="hero-ind">(.*?)</ul>', hero)[0].count("<li>"), 3)
        for i in ("Family-Owned Business", "No Contracts Required", "Residential &amp; Commercial"):
            self.assertIn(i, hero)
        self.assertIn('href="/get-an-estimate/">Get an Estimate</a>', hero)
        self.assertIn('href="tel:+14847536742">Call (484) 753-6742</a>', hero)
        self.assertIn('src="/img/mascota-lawn-mowing-480.webp"', hero)
        self.assertIn('fetchpriority="high"', hero)

    def test_acordeones_accesibles_con_respuestas_en_html(self):
        faqs = re.findall(r'<details class="faq"><summary>(.*?)</summary><p>(.*?)</p></details>', self.main)
        self.assertEqual(len(faqs), 11)
        self.assertTrue(all(q.strip() and a.strip() for q, a in faqs))
        self.assertNotIn("<details open", self.main)

    def test_resenas_solo_de_mowing_con_atribucion_correcta(self):
        sec = re.search(r"What Our Lawn Mowing Customers Say.*?</section>", self.main, re.S).group(0)
        self.assertEqual(sec.count('class="card rev"'), 1)
        self.assertIn("Cindy M.", sec)
        self.assertIn("Thumbtack review", sec)
        self.assertNotIn("Google review", sec)
        self.assertIn("Staff were efficient, completed the work as requested, and the owner responds quickly to text messages.", sec)
        self.assertNotIn("aerat", sec.lower())

    def test_proyecto_real_con_foto_real(self):
        sec = re.search(r"See Our Lawn Mowing Work.*?</section>", self.main, re.S).group(0)
        self.assertEqual(sec.count('class="card serv proy"'), 1)
        self.assertIn(f'href="{PROYECTO}"', sec)
        self.assertIn("proy-uno", sec)
        self.assertIn("View Project", sec)
        self.assertRegex(sec, r'<img class="proy-img" src="/img/podadora-equipo-800\.webp" alt="[^"]+" width="800" height="800" loading="lazy">')

    def test_zonas_por_condado_sin_enlaces_ni_direcciones(self):
        sec = re.search(r'<div class="zonas-condados">.*?</div></div>', self.main, re.S).group(0)
        self.assertIn("including Newark, Bear, Wilmington, New Castle, Hockessin, Claymont, Newport, Middletown, and surrounding communities.", sec)
        self.assertIn("We serve Oxford, West Grove, Avondale, Kennett Square, Landenberg, and other communities", sec)
        self.assertNotIn("href", sec)
        self.assertIsNone(re.search(r"\b\d{5}\b", sec))

    # --- Enlaces ---
    def test_enlaces_internos_exactos(self):
        enlaces = set(re.findall(r'href="([^"]+)"', self.main))
        self.assertEqual(enlaces, {"/get-an-estimate/", "tel:+14847536742", "/property-cleanup/", "/landscaping/", PROYECTO})
        self.assertNotIn("/lawn-care", self.h)

    def test_cta_en_puntos_estrategicos(self):
        # Hero, después de How It Works y cierre (más el botón fijo de la cabecera, fuera de <main>).
        self.assertEqual(self.main.count('href="/get-an-estimate/"'), 3)

    def test_proyecto_enlaza_a_lawn_mowing(self):
        with open(os.path.join(self.out, PROYECTO.strip("/"), "index.html"), encoding="utf-8") as f:
            self.assertIn('href="/lawn-mowing/"', f.read().split("<main>")[1])


class OtrasPaginasSinCambios(unittest.TestCase):
    """Solo cambian /lawn-mowing/ y la hoja de estilos (reglas agregadas al final). Requiere git con origin/main;
    si no está disponible (por ejemplo, en un checkout superficial), la prueba se omite."""

    def test_docs_iguales_a_main(self):
        try:
            base = subprocess.run(["git", "-C", RAIZ, "merge-base", "HEAD", "origin/main"], capture_output=True, text=True, check=True).stdout.strip()
            cambiados = subprocess.run(["git", "-C", RAIZ, "diff", "--name-only", base, "--", "docs"],
                                       capture_output=True, text=True, check=True).stdout.split()
        except (subprocess.CalledProcessError, FileNotFoundError):
            self.skipTest("sin historial de git para comparar")
        permitidos = {"docs/lawn-mowing/index.html", "docs/estilo.css", "docs/sitemap.xml"}
        self.assertTrue(set(cambiados) <= permitidos, set(cambiados) - permitidos)

    def test_estilo_solo_agrega_reglas(self):
        try:
            base = subprocess.run(["git", "-C", RAIZ, "merge-base", "HEAD", "origin/main"], capture_output=True, text=True, check=True).stdout.strip()
            antes = subprocess.run(["git", "-C", RAIZ, "show", f"{base}:docs/estilo.css"], capture_output=True, text=True, check=True).stdout
        except (subprocess.CalledProcessError, FileNotFoundError):
            self.skipTest("sin historial de git para comparar")
        with open(os.path.join(RAIZ, "docs", "estilo.css"), encoding="utf-8") as f:
            ahora = f.read()
        self.assertTrue(ahora.startswith(antes.rstrip("\n")), "se modificó una regla existente de estilo.css")


if __name__ == "__main__":
    unittest.main()
