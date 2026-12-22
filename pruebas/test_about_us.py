"""Pruebas de la página About Us (Fase 2.1): contenido, validación de fotos, SEO y enlaces.

Ejecutar junto con el resto: python3 -m unittest discover -s pruebas -p "test_*.py"
"""
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

from sitio.contenido import Informe, construir_indice  # noqa: E402
from sitio.paginas import construir, CONTENIDO, FOTOS  # noqa: E402
from test_contenido import copia_contenido, escribir, leer_json, generar  # noqa: E402

FOTO_EXISTENTE = "pasto.webp"  # archivo real de fotos/ para probar el render de fotos


def ruta_about(contenido):
    return os.path.join(contenido, "paginas", "about-us.json")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.contenido = copia_contenido(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def about(self):
        return leer_json(ruta_about(self.contenido))

    def guardar_about(self, rec):
        escribir(self.contenido, "paginas/about-us.json", rec)

    def html_about(self, carpeta=None):
        out = os.path.join(self.tmp, "salida")
        generar(carpeta or self.contenido, out)
        with open(os.path.join(out, "about-us", "index.html"), encoding="utf-8") as f:
            return f.read()

    def estacion(self, rec, numero):
        return next(e for e in next(x for x in rec["secciones"] if x["tipo"] == "linea_tiempo")["estaciones"] if e["numero"] == numero)


class TestContenidoReal(Base):
    def test_metadatos_exactos_del_brief(self):
        rec = leer_json(ruta_about(CONTENIDO))
        self.assertEqual(rec["slug"], "about-us")
        self.assertEqual(rec["seo"]["title"], "About Gallardo Landscaping, LLC | Family-Owned Landscapers in PA & DE")
        self.assertEqual(rec["seo"]["description"],
                         "Meet the family and team behind Gallardo Landscaping. Serving Chester County, PA and New Castle County, DE with landscaping experience since 2015.")
        self.assertTrue(rec["indexable"])
        self.assertEqual(rec["estado"], "published")

    def test_h1_y_subtitulo_exactos(self):
        rec = leer_json(ruta_about(CONTENIDO))
        cab = rec["secciones"][0]
        self.assertEqual(cab["tipo"], "cabecera")
        self.assertEqual(cab["titulo"], "Family-Owned. Built on Hard Work. Grown Through Trust.")
        self.assertEqual(cab["subtitulo"], "From a single push mower to a dedicated team serving communities across Pennsylvania and Delaware.")

    def test_cinco_estaciones_en_orden(self):
        rec = leer_json(ruta_about(CONTENIDO))
        titulos = [(e["numero"], e["titulo"]) for e in next(x for x in rec["secciones"] if x["tipo"] == "linea_tiempo")["estaciones"]]
        self.assertEqual(titulos, [("01", "Where It All Began"), ("02", "Growing One Lawn at a Time"),
                                   ("03", "Growing Together"), ("04", "The Gallardo Family Today"),
                                   ("05", "Our Story Continues")])

    def test_valores_exactos(self):
        rec = leer_json(ruta_about(CONTENIDO))
        valores = next(s for s in rec["secciones"] if s["tipo"] == "valores")
        self.assertEqual([i["titulo"] for i in valores["items"]],
                         ["Clear Communication", "Reliable Scheduling", "Quality Workmanship", "Teamwork", "Accountability"])

    def test_frases_de_cierre_literales(self):
        rec = leer_json(ruta_about(CONTENIDO))
        citas = next(s for s in rec["secciones"] if s["tipo"] == "citas")
        self.assertEqual(citas["items"][0], "We may have more equipment today, but we still remember what it was like to start with one push mower and an old pickup truck.")
        self.assertEqual(citas["items"][1], "From two brothers and a push mower to a team we're proud to call family.")
        self.assertEqual(citas["items"][2], "Thank you for being part of our story.")
        self.assertEqual(citas["firma"], "The Gallardo Landscaping Family")

    def test_fotos_publicadas_solo_en_estaciones_01_y_02(self):
        """Las dos fotos originales de la historia: 01 (primeros trabajos) y 02 (crecimiento). El resto no tiene foto."""
        rec = leer_json(ruta_about(CONTENIDO))
        con_foto = {e["numero"]: [f["archivo"] for f in e.get("fotos", [])] for e in next(x for x in rec["secciones"] if x["tipo"] == "linea_tiempo")["estaciones"]}
        self.assertEqual(con_foto, {"01": ["historia-primeros-trabajos.webp"], "02": ["historia-crecimiento.webp"],
                                    "03": [], "04": [], "05": []})
        for nombre in con_foto["01"] + con_foto["02"]:
            self.assertTrue(os.path.isfile(os.path.join(FOTOS, nombre)), nombre)

    def test_originales_guardados_fuera_de_la_carpeta_publicada(self):
        originales = os.path.join(os.path.dirname(FOTOS), "fotos-originales")
        self.assertTrue(os.path.isfile(os.path.join(originales, "historia-primeros-trabajos-original.jpg")))
        self.assertTrue(os.path.isfile(os.path.join(originales, "historia-crecimiento-original.jpg")))
        self.assertFalse(os.path.isfile(os.path.join(FOTOS, "historia-primeros-trabajos-original.jpg")))

    def test_construye_y_no_tiene_errores(self):
        registro, meta, informe = construir(CONTENIDO)
        self.assertEqual(informe.errores, [])
        self.assertIn("/about-us", registro)
        self.assertEqual(meta["/about-us"]["nombre"], "About Us")
        self.assertEqual(meta["/about-us"]["schema"], "AboutPage")


class TestSalidaAboutUs(Base):
    def test_canonical_absoluta_y_titulo(self):
        t = self.html_about()
        self.assertIn('<link rel="canonical" href="https://www.gallardolandscape.com/about-us/">', t)
        self.assertIn("<title>About Gallardo Landscaping, LLC | Family-Owned Landscapers in PA &amp; DE</title>", t)
        self.assertNotIn('name="robots"', t)

    def test_h1_unico(self):
        t = self.html_about()
        self.assertEqual(len(re.findall(r"<h1>", t)), 1)
        self.assertIn("<h1>Family-Owned. Built on Hard Work. Grown Through Trust.</h1>", t)

    def test_json_ld_aboutpage_vinculado_a_la_empresa(self):
        t = self.html_about()
        bloques = re.findall(r'<script type="application/ld\+json">(.*?)</script>', t)
        about = [json.loads(b) for b in bloques if '"AboutPage"' in b]
        self.assertEqual(len(about), 1)
        self.assertEqual(about[0]["about"], {"@id": "https://www.gallardolandscape.com/#business"})
        self.assertEqual(about[0]["url"], "https://www.gallardolandscape.com/about-us/")
        self.assertTrue(about[0]["dateModified"])

    def test_migas_con_nombre_about_us(self):
        t = self.html_about()
        bloques = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t) if "BreadcrumbList" in b]
        self.assertEqual(bloques[0]["itemListElement"][1]["name"], "About Us")

    def test_sin_aggregate_rating_propio(self):
        self.assertNotIn("aggregateRating", self.html_about())

    def test_script_de_revelado_una_sola_vez(self):
        self.assertEqual(self.html_about().count("classList.add('js')"), 1)

    def test_timeline_muestra_fotos_solo_donde_existen(self):
        t = self.html_about()
        self.assertEqual(t.count('<li class="tl-item">'), 5)
        self.assertEqual(t.count("<figure>"), 2)
        self.assertEqual(t.count('class="tl-fotos'), 2)
        self.assertIn('src="/img/historia-primeros-trabajos.webp" alt="Two workers', t)
        self.assertIn('src="/img/historia-crecimiento.webp" alt="White pickup towing', t)
        self.assertIn('width="960" height="720"', t)
        self.assertIn('width="1000" height="750"', t)

    def test_solo_imagenes_existentes(self):
        t = self.html_about()
        for src in re.findall(r'<img[^>]+src="/img/([^"]+)"', t):
            self.assertTrue(os.path.isfile(os.path.join(FOTOS, src)), src)

    def test_sitemap_incluye_about_us_con_lastmod(self):
        out = os.path.join(self.tmp, "salida")
        generar(self.contenido, out)
        with open(os.path.join(out, "sitemap.xml"), encoding="utf-8") as f:
            xml = f.read()
        self.assertRegex(xml, r"<loc>https://www\.gallardolandscape\.com/about-us/</loc>\s*<lastmod>2026-12-18</lastmod>")

    def test_menu_pie_y_portada_enlazan_a_about_us(self):
        out = os.path.join(self.tmp, "salida")
        generar(self.contenido, out)
        for rel in ("index.html", "lawn-mowing/index.html", "about-us/index.html"):
            with open(os.path.join(out, rel), encoding="utf-8") as f:
                t = f.read()
            self.assertIn('href="/about-us/"', t, rel)
            # Menú y pie; en las páginas de división (Fase 3.4.5) el menú es especializado y el enlace va en el pie.
            self.assertGreaterEqual(t.count('href="/about-us/"'), 1 if 'class="dv ' in t else 2, rel)


class TestFotosAboutUs(Base):
    def foto(self, **extra):
        base = {"archivo": FOTO_EXISTENTE, "alt": "Trabajo de jardinería de la familia Gallardo", "ancho": 800, "alto": 600}
        base.update(extra)
        return base

    def test_foto_valida_se_renderiza_con_dimensiones(self):
        rec = self.about()
        self.estacion(rec, "01")["fotos"] = [self.foto()]
        self.guardar_about(rec)
        t = self.html_about()
        self.assertIn(f'src="/img/{FOTO_EXISTENTE}"', t)
        self.assertIn('width="800" height="600"', t)
        self.assertIn('loading="lazy"', t)
        self.assertIn('class="tl-fotos"', t)

    def test_dos_fotos_usan_rejilla_de_dos_columnas(self):
        rec = self.about()
        self.estacion(rec, "02")["fotos"] = [self.foto(), self.foto(archivo="pasto.webp")]
        self.guardar_about(rec)
        self.assertIn('class="tl-fotos dos"', self.html_about())

    def test_foto_sin_dimensiones_es_error(self):
        rec = self.about()
        f = self.foto()
        del f["ancho"]
        self.estacion(rec, "01")["fotos"] = [f]
        self.guardar_about(rec)
        i = Informe()
        construir_indice(self.contenido, i, FOTOS)
        self.assertTrue(any("foto sin 'ancho'" in e for e in i.errores), i.errores)

    def test_foto_con_dimensiones_no_enteras_es_error(self):
        rec = self.about()
        self.estacion(rec, "01")["fotos"] = [self.foto(ancho="800")]
        self.guardar_about(rec)
        i = Informe()
        construir_indice(self.contenido, i, FOTOS)
        self.assertTrue(any("enteros positivos" in e for e in i.errores), i.errores)

    def test_foto_sin_alt_es_error(self):
        rec = self.about()
        self.estacion(rec, "01")["fotos"] = [self.foto(alt="")]
        self.guardar_about(rec)
        i = Informe()
        construir_indice(self.contenido, i, FOTOS)
        self.assertTrue(any("foto sin 'alt'" in e for e in i.errores), i.errores)

    def test_foto_inexistente_es_error(self):
        rec = self.about()
        self.estacion(rec, "03")["fotos"] = [self.foto(archivo="primeros-trabajos.webp")]
        self.guardar_about(rec)
        i = Informe()
        construir_indice(self.contenido, i, FOTOS)
        self.assertTrue(any("imagen inexistente" in e for e in i.errores), i.errores)

    def test_estacion_sin_titulo_es_error(self):
        rec = self.about()
        del self.estacion(rec, "04")["titulo"]
        self.guardar_about(rec)
        i = Informe()
        construir_indice(self.contenido, i, FOTOS)
        self.assertTrue(any("falta 'titulo'" in e for e in i.errores), i.errores)

    def test_agregar_foto_no_requiere_python(self):
        """Basta editar el JSON: la foto aparece en la estación indicada, en el orden del archivo."""
        rec = self.about()
        self.estacion(rec, "02")["fotos"] = [self.foto(alt="Segunda etapa del crecimiento")]
        self.guardar_about(rec)
        t = self.html_about()
        self.assertLess(t.index("Growing One Lawn at a Time"), t.index("Segunda etapa del crecimiento"))
        self.assertLess(t.index("Segunda etapa del crecimiento"), t.index("Growing Together"))


if __name__ == "__main__":
    unittest.main()
