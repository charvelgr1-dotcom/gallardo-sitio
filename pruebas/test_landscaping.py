"""Pruebas de la Fase 3.4.3-C: página comercial de Landscaping.

Comprueban el SEO, las secciones y sus anclas, las políticas confirmadas por el propietario (estimado regular
gratuito, excepción de estimados para terceros, requisitos de acceso, deshierbe por separado, sin garantía de
plantas, diferencias entre extracción, trituración y corte), la ausencia de precios no autorizados, de
proveedores y de datos privados, la tabla comparativa, los enlaces y la medición por sección. Ejecutar:
python3 -m unittest discover -s pruebas -p "test_*.py"

Proveedores: sus nombres son privados y NUNCA se escriben en este repositorio público. Si la variable de
entorno GALLARDO_PROVEEDORES apunta a un archivo privado (un nombre por línea, fuera del repositorio), la
prueba confirma que ninguno aparece en la página, el JSON ni el catálogo. Sin ese archivo se aplican solo las
comprobaciones genéricas (sin enlaces externos ni marcas comerciales de terceros).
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

JSON_LS = os.path.join(RAIZ, "contenido", "servicios", "landscaping.json")
ANCLAS = ["mulch", "decorative-stone", "garden-beds", "planting", "shrub-trimming", "sod-installation", "grading-drainage"]


def texto(h):
    sin = re.sub(r"<script.*?</script>|<style.*?</style>", " ", h, flags=re.S)
    return htmlmod.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", sin)))


class Landscaping(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.cont = copia_contenido(cls.tmp)
        cls.out = os.path.join(cls.tmp, "out")
        _, _, informe = generar(cls.cont, cls.out)
        assert not informe.errores, informe.errores
        with open(os.path.join(cls.out, "landscaping", "index.html"), encoding="utf-8") as f:
            cls.h = f.read()
        cls.main = cls.h.split("<main>")[1].split("</main>")[0]
        cls.t = texto(cls.main)
        cls.datos = leer_json(JSON_LS)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def seccion(self, ident):
        return re.search(rf'<section [^>]*id="{ident}".*?</section>', self.main, re.S).group(0)

    def seccion_con(self, titulo):
        return next(s for s in re.findall(r"<section .*?</section>", self.main, re.S) if f"<h2>{titulo}</h2>" in s)

    # --- SEO ---
    def test_seo(self):
        self.assertIn("<title>Landscaping in Chester &amp; New Castle Counties | Gallardo</title>", self.h)
        self.assertIn('<meta name="description" content="Mulch installation, decorative stone, garden beds, planting, sod and grading '
                      'in Chester County, PA and New Castle County, DE. Request an estimate.">', self.h)
        self.assertIn('<link rel="canonical" href="https://www.gallardolandscape.com/landscaping/">', self.h)
        self.assertIn('<meta property="og:title" content="Landscaping in Chester &amp; New Castle Counties | Gallardo">', self.h)
        self.assertEqual(re.findall(r"<h1[^>]*>(.*?)</h1>", self.h),
                         ["Landscaping Services in Chester County, PA &amp; New Castle County, DE"])

    def test_schema_service_y_migas(self):
        nodos = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.h, re.S)]
        srv = next(n for n in nodos if n["@type"] == "Service")
        self.assertEqual(srv["name"], "Landscaping Services")
        self.assertEqual(srv["serviceType"], "Residential and Commercial Landscaping")
        self.assertEqual(srv["provider"], {"@id": "https://www.gallardolandscape.com/#business"})
        self.assertEqual([a["name"] for a in srv["areaServed"]], ["Chester County, PA", "New Castle County, DE"])
        tipos = {n["@type"] for n in nodos}
        self.assertIn("BreadcrumbList", tipos)
        for prohibido in ("FAQPage", "AggregateRating", "Review", "Offer"):
            self.assertNotIn(prohibido, json.dumps(nodos))

    def test_jerarquia_de_encabezados(self):
        niveles = [int(n) for n in re.findall(r"<h([1-6])[ >]", self.main)]
        self.assertEqual(niveles.count(1), 1)
        for a, b in zip(niveles, niveles[1:]):
            self.assertLessEqual(b - a, 1, "un encabezado salta un nivel")

    # --- Estructura y navegación ---
    def test_accesos_rapidos_y_anclas(self):
        nav = re.search(r'<nav class="accesos con-titulo".*?</nav>', self.main, re.S).group(0)
        self.assertIn("<h2>Explore Our Landscaping Services</h2>", nav)
        self.assertEqual(re.findall(r'href="#([^"]+)"', nav), ANCLAS)
        ids = re.findall(r'<section [^>]*id="([^"]+)"', self.main)
        for a in ANCLAS:
            self.assertIn(a, ids)
        for a in re.findall(r'href="#([^"]+)"', self.main):
            self.assertIn(a, ids, f"ancla sin sección: #{a}")

    def test_sin_desplazamiento_suave(self):
        with open(os.path.join(self.out, "estilo.css"), encoding="utf-8") as f:
            css = re.sub(r"/\*.*?\*/", "", f.read(), flags=re.S)
        self.assertNotIn("scroll-behavior:smooth", css)
        self.assertNotIn("scrollIntoView", self.h)

    def test_categorias_prioritarias_primero(self):
        orden = re.findall(r'<section class="([^"]*)" id="([^"]+)"', self.main)
        self.assertEqual([i for _, i in orden][:3], ["mulch", "decorative-stone", "garden-beds"])
        for clase, ident in orden[:3]:
            self.assertIn("prioridad", clase, ident)
        self.assertNotIn("prioridad", dict((i, c) for c, i in orden)["planting"])

    def test_mascota_solo_en_hero(self):
        self.assertEqual(self.main.count("mascota-"), self.main.split("</section>")[0].count("mascota-"))
        self.assertIn("mascota-landscaping-480.webp", self.main)

    def test_imagen_existente_con_dimensiones(self):
        archivos = re.findall(r'<img [^>]*src="/img/([^"]+)"', sin_fotos(self.main))
        self.assertEqual(archivos, ["mascota-landscaping-480.webp", "mulch.webp"])
        self.assertIn('src="/img/mulch.webp" alt="Fresh mulch beds with clean edges along a mowed lawn" width="1024" height="538" loading="lazy"',
                      sin_fotos(self.main))

    def test_tabla_comparativa_accesible(self):
        tabla = re.search(r"<table>.*?</table>", self.main, re.S).group(0)
        self.assertIn('<caption class="sr-only">', tabla)
        self.assertEqual(re.findall(r'<th scope="col">([^<]+)</th>', tabla), ["Mulch", "Decorative Stone"])
        self.assertEqual(re.findall(r'<th scope="row">([^<]+)</th>', tabla), ["Appearance", "Maintenance", "Material", "Initial Investment"])
        self.assertEqual(tabla.count('data-col="Mulch"'), 4)
        t = texto(tabla).lower()
        for promesa in ("weed-free", "maintenance-free", "no maintenance", "permanently", "eliminate"):
            self.assertNotIn(promesa, t)

    # --- Políticas comerciales confirmadas ---
    def test_estimado_regular_gratuito_y_excepcion_para_terceros(self):
        self.assertIn("Standard landscaping estimates are free.", self.t)
        self.assertIn("Estimates prepared for submission to third parties, including insurance companies, start at $100. "
                      "The final fee depends on the time required to prepare the estimate.", self.t)
        self.assertEqual(self.datos["politicas"]["estimado_terceros_desde"], "$100")

    def test_unica_cifra_de_precio_autorizada(self):
        self.assertEqual(set(re.findall(r"\$\s?\d[\d,]*(?:\.\d+)?", self.t)), {"$100"})
        self.assertEqual(set(re.findall(r"\$\s?\d[\d,]*(?:\.\d+)?", json.dumps(self.datos["secciones"]))), {"$100"})
        t = self.t.lower()
        for patron in (r"per (hour|yard|square|foot|bag|ton)\b", r"/\s?(hr|hour|yd|sq)", r"\d+\s?%", r"discount", r"promotion", r"coupon"):
            self.assertIsNone(re.search(patron, t), patron)

    def test_requisitos_de_acceso_sin_cargar_documentos(self):
        for req in self.datos["politicas"]["acceso"]:
            self.assertIn(req, self.t)
        self.assertIn("All landscaping estimates require an on-site evaluation.", self.t)
        self.assertNotRegex(self.t.lower(), r"upload|attach (a|your) (document|id)")
        self.assertNotIn('type="file"', self.main)

    def test_deshierbe_facturado_por_separado(self):
        self.assertIn("Garden bed weeding is a separate service charged by the hour.", texto(self.seccion("mulch")))
        self.assertIn("We provide garden bed weeding as a separate hourly service", texto(self.seccion("garden-beds")))
        self.assertIn("Garden bed maintenance is billed by the hour.", self.t)

    def test_sin_metodos_de_control_de_maleza(self):
        t = self.t.lower()
        for palabra in ("herbicide", "pre-emergent", "preemergent", "weed killer", "chemical", "spray"):
            self.assertNotIn(palabra, t)

    def test_sin_garantia_de_plantas_y_sin_diseno(self):
        aviso = re.search(r'<div class="card aviso det-aviso">.*?</div></div>', self.seccion("planting"), re.S).group(0)
        self.assertIn("<h3>Important Information About Plant Survival</h3>", aviso)
        self.assertIn("does not provide a warranty on installed plants or guarantee the survival of transplanted plants", texto(aviso))
        t = self.t.lower()
        self.assertNotRegex(t, r"(we|our team) (offer|provide)s? (landscape |garden )?design")
        for palabra in ("3d", "rendering", "blueprint"):
            self.assertNotIn(palabra, t)
        self.assertIn("Formal landscape design services are not available at this time.", self.t)
        self.assertNotIn("garden-design", json.dumps(leer_json(os.path.join(RAIZ, "contenido", "catalogo-servicios.json"))))

    def test_remocion_corte_y_trituracion_diferenciados(self):
        sec = self.seccion_con("Shrub Removal &amp; Stump Grinding")
        tarjetas = re.findall(r'<div class="card">(.*?)</div>', sec, re.S)
        self.assertEqual(len(tarjetas), 3)
        raiz, triturado, corte = (texto(x) for x in tarjetas)
        self.assertIn("Shrub & Root Removal", raiz)
        self.assertIn("root ball", raiz)
        self.assertIn("Stump Grinding", triturado)
        self.assertIn("approximately 6–8 inches below ground level", triturado)
        self.assertNotIn("root", triturado.lower())
        self.assertIn("Cutting Above Ground", corte)
        self.assertIn("approximately 2–4 inches above ground level while leaving the remaining stump and roots in place", corte)
        self.assertEqual(sec.count('class="diagrama"'), 3)
        self.assertNotRegex(self.t.lower(), r"tree (removal|felling|cutting)|arborist")

    def test_experiencia_de_grading_es_de_los_tecnicos(self):
        self.assertIn("Our grading team includes specialized technicians with more than 15 years of experience.", self.t)
        self.assertNotRegex(self.t, r"(Gallardo|company|we have been)[^.]{0,40}15 years")
        t = self.t.lower()
        for palabra in ("civil engineer", "engineering services", "certified", "licensed", "guarantee dry", "eliminate"):
            self.assertNotIn(palabra, t)

    def test_materiales_del_cliente_no_es_prohibicion(self):
        self.assertIn("We generally recommend allowing our team to coordinate landscaping materials", self.t)
        t = self.t.lower()
        for palabra in ("not allowed", "do not accept", "prohibited", "never install"):
            self.assertNotIn(palabra, t)

    def test_sod_sin_variedades_ni_garantias(self):
        sec = texto(self.seccion("sod-installation")).lower()
        for palabra in ("guarantee", "warranty", "fescue", "bluegrass", "zoysia", "bermuda", "ryegrass", "weeks"):
            self.assertNotIn(palabra, sec)

    def test_mulch_de_juegos_sin_afirmaciones_de_seguridad(self):
        t = self.t.lower()
        for palabra in ("fall protection", "astm", "safety-certified", "certified playground", "impact"):
            self.assertNotIn(palabra, t)

    # --- Proveedores y privacidad ---
    def test_sin_proveedores_ni_enlaces_externos(self):
        externos = [h for h in re.findall(r'href="([^"]+)"', self.main) if not h.startswith(("/", "#", "tel:"))]
        self.assertEqual(externos, [])
        for marca in ("®", "™", "supplier", "wholesale", "distributor"):
            self.assertNotIn(marca, self.t.lower() if marca.isalpha() else self.t)
        ruta = os.environ.get("GALLARDO_PROVEEDORES")
        if ruta and os.path.isfile(ruta):
            with open(ruta, encoding="utf-8") as f:
                nombres = [x.strip().lower() for x in f if x.strip()]
            fuentes = [self.h.lower(), json.dumps(self.datos).lower(),
                       open(os.path.join(RAIZ, "contenido", "catalogo-servicios.json"), encoding="utf-8").read().lower()]
            for n in nombres:
                for fuente in fuentes:
                    self.assertNotIn(n, fuente, "nombre de proveedor publicado")

    def test_privacidad(self):
        self.assertEqual(revisar_texto(self.h), [])
        t = self.t.lower()
        for palabra in ("employees", "crew of", "trucks", "trailers", "mowers", "skid steer", "excavator", "customers served", "revenue"):
            self.assertNotIn(palabra, t)

    # --- Enlaces y medición ---
    def test_enlaces_internos_exactos(self):
        enlaces = set(re.findall(r'href="([^"#][^"]*)"', sin_fotos(self.main)))
        self.assertEqual(enlaces, {"/get-an-estimate/landscaping/", "tel:+14847536742", "/lawn-mowing/", "/property-cleanup/", "/fence-solution/", "/hardscaping/"} | (ZONAS_37 & enlaces))  # Hardscaping: Fase 3.4.6

    def test_botones_por_seccion_con_medicion(self):
        esperado = {"mulch": "mulch", "decorative-stone": "decorative_stone", "planting": "planting",
                    "sod-installation": "sod", "grading-drainage": "grading"}
        for ident, ga in esperado.items():
            self.assertIn(f'href="/get-an-estimate/landscaping/" data-ga-ubicacion="{ga}"', self.seccion(ident))
        self.assertIn('data-ga-ubicacion="landscaping_general"', self.main)
        self.assertEqual(self.main.count("data-ga-ubicacion="), 6)
        self.assertIn('function donde(a){return a.getAttribute("data-ga-ubicacion")||(', self.h)
        self.assertIn('data-ga-vista="service_view" data-ga-valor="landscaping"', self.h)

    def test_faq_sin_repeticion_y_politicas_visibles(self):
        preguntas = re.findall(r"<summary>(.*?)</summary>", self.main)
        self.assertEqual(len(preguntas), 12)
        self.assertEqual(len(set(preguntas)), 12)

    def test_zonas(self):
        sec = texto(sin_cobertura(self.seccion_con("Landscaping Services in Pennsylvania &amp; Delaware")))
        self.assertIn("We serve communities including Oxford, West Grove, Avondale, Kennett Square, Landenberg, West Chester, and nearby areas.", sec)
        self.assertIn("throughout New Castle County, including Wilmington, Newark, Bear, Hockessin, Claymont, Newport, Middletown, "
                      "and surrounding communities.", sec)

    def test_ancla_inexistente_bloquea_la_publicacion(self):
        tmp = tempfile.mkdtemp()
        try:
            cont = copia_contenido(tmp)
            d = leer_json(os.path.join(cont, "servicios", "landscaping.json"))
            d["secciones"][1]["items"][0]["href"] = "#no-existe"
            escribir(cont, "servicios/landscaping.json", d)
            _, _, informe = generar(cont, os.path.join(tmp, "out"))
            self.assertTrue(any("no-existe" in str(x) for x in informe.errores))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class OtrasPaginasIntactas(unittest.TestCase):
    """El texto de la tarjeta de Landscaping en otras páginas no cambia con la nueva descripción SEO."""

    def test_tarjeta_del_catalogo_conserva_el_texto_anterior(self):
        cat = leer_json(os.path.join(RAIZ, "contenido", "catalogo-servicios.json"))
        ls = next(s for s in cat["servicios"] if s["id"] == "landscaping")
        self.assertEqual(ls["tarjeta"], "Refresh your planting beds with mulch, plantings and ground cover. "
                                         "Gallardo serves Wilmington and Newark, DE and Chester County, PA.")
        self.assertEqual([x["ancla"] for x in ls["subservicios"]],
                         ["#mulch", "#decorative-stone", "#garden-beds", "#planting", "#shrub-trimming",
                          "#sod-installation", "#grading-drainage", "#grading-drainage"])


if __name__ == "__main__":
    unittest.main()
