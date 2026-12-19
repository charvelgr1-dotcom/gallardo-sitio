"""Pruebas de privacidad e identidad (Fase 3.3).

El domicilio particular no se publica. Estas pruebas detectan su reaparición sin contenerlo:
usan patrones genéricos, direcciones inventadas y las huellas de sitio/privacidad.py.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, RAIZ)

from sitio import privacidad, esquema  # noqa: E402
from sitio.negocio import HORAS, AREA_TEXTO, PERFILES  # noqa: E402
from sitio.paginas import CONTENIDO, PAGINA_404, construir  # noqa: E402
from sitio.salida import escribir_sitio, ErrorPrivacidad  # noqa: E402
from test_contenido import generar  # noqa: E402

RE_LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
NEGOCIO = os.path.join(RAIZ, "contenido", "negocio.json")
FALSA = "123 Maple Street, Springfield, PA 19000"  # inventada, solo para probar el detector


def leer_negocio():
    with open(NEGOCIO, encoding="utf-8") as f:
        return json.load(f)


class TestConfiguracion(unittest.TestCase):
    def test_negocio_sin_campos_de_direccion(self):
        d = leer_negocio()
        self.assertNotIn("direccion", d)
        self.assertNotIn("direccion_publica", d)
        self.assertIs(d["privacidad"]["publicar_direccion"], False)
        self.assertEqual(d["privacidad"]["modelo"], "service_area_business")

    def test_area_de_servicio_solo_zonas_confirmadas(self):
        d = leer_negocio()
        self.assertEqual(d["area_servicio"]["texto"], "Serving Chester County, PA & New Castle County, DE")
        self.assertEqual([(z["nombre"], z["region"]) for z in d["area_servicio"]["zonas"]],
                         [("Chester County", "PA"), ("New Castle County", "DE")])

    def test_horarios_autorizados(self):
        self.assertEqual(HORAS, [
            ("Monday", "7:00 AM – 6:30 PM"), ("Tuesday", "7:00 AM – 6:30 PM"), ("Wednesday", "7:00 AM – 6:30 PM"),
            ("Thursday", "7:00 AM – 6:30 PM"), ("Friday", "6:30 AM – 7:00 PM"), ("Saturday", "8:00 AM – 1:00 PM"),
            ("Sunday", "Closed")])

    def test_negocio_json_no_tiene_direccion_ni_huella(self):
        with open(NEGOCIO, encoding="utf-8") as f:
            self.assertEqual(privacidad.revisar_texto(f.read()), [])


class TestDetector(unittest.TestCase):
    def test_detecta_direccion_inventada(self):
        h = privacidad.revisar_texto(f"<footer><li>{FALSA}</li></footer>")
        self.assertIn("dirección postal (número + calle)", h)
        self.assertIn("estado + código postal", h)

    def test_detecta_coordenadas(self):
        self.assertIn("coordenadas geográficas", privacidad.revisar_texto('<a href="https://maps.google.com/?q=39.123456,-75.654321">x</a>'))

    def test_detecta_jsonld_con_direccion_o_geo(self):
        for nodo in ({"@type": "LocalBusiness", "address": {"@type": "PostalAddress", "addressRegion": "PA"}},
                     {"@type": "LocalBusiness", "geo": {"@type": "GeoCoordinates"}}):
            txt = '<script type="application/ld+json">' + json.dumps(nodo) + "</script>"
            self.assertTrue(any(x.startswith("JSON-LD con") for x in privacidad.revisar_texto(txt)), nodo)

    def test_huellas_funcionan_sin_guardar_el_texto(self):
        with mock.patch.object(privacidad, "HUELLAS", frozenset({privacidad.huella("100 ejemplo")})):
            self.assertIn("domicilio retirado (huella)", privacidad.revisar_texto("Visit us at 100 Ejemplo!"))
            self.assertEqual(privacidad.revisar_texto("Visit us at 100 other"), [])

    def test_comprobacion_privada_por_variable_de_entorno(self):
        with mock.patch.dict(os.environ, {"GALLARDO_DOMICILIO_PRIVADO": "7 Inventada Lane"}):
            self.assertIn("domicilio retirado (comprobación privada)", privacidad.revisar_texto("x 7 inventada lane x"))

    def test_hay_tres_huellas_y_no_hay_texto_plano(self):
        self.assertEqual(len(privacidad.HUELLAS), 3)
        for h in privacidad.HUELLAS:
            self.assertRegex(h, r"^[0-9a-f]{64}$")

    def test_texto_de_area_no_es_falso_positivo(self):
        self.assertEqual(privacidad.revisar_texto(AREA_TEXTO), [])


class TestBuildBloqueado(unittest.TestCase):
    def test_build_rechaza_salida_con_direccion_y_no_escribe_nada(self):
        registro, meta, informe = construir(CONTENIDO)
        self.assertEqual(informe.errores, [])
        ruta = next(r for r in registro if meta[r]["tipo"] == "servicio")
        t, d, cuerpo, a = registro[ruta]
        registro[ruta] = (t, d, cuerpo + f"<p>{FALSA}</p>", a)
        tmp = tempfile.mkdtemp()
        try:
            salida = os.path.join(tmp, "salida")
            with self.assertRaises(ErrorPrivacidad):
                escribir_sitio(salida, registro, PAGINA_404, meta)
            self.assertFalse(os.path.exists(salida))
            self.assertEqual(os.listdir(tmp), [])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TestSalida(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.out = os.path.join(cls.tmp, "salida")
        generar(CONTENIDO, cls.out)
        cls.paginas = {}
        for raiz, _, archivos in os.walk(cls.out):
            for n in archivos:
                if n.endswith(".html"):
                    with open(os.path.join(raiz, n), encoding="utf-8") as f:
                        cls.paginas[os.path.relpath(os.path.join(raiz, n), cls.out).replace(os.sep, "/")] = f.read()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def ld(self, n):
        return [json.loads(b) for b in RE_LD.findall(self.paginas[n])]

    def test_salida_completa_sin_datos_de_domicilio(self):
        self.assertEqual(privacidad.revisar_carpeta(self.out), [])

    def test_pie_muestra_area_de_servicio(self):
        for n, t in self.paginas.items():
            self.assertIn('<li class="area">Serving Chester County, PA &amp; New Castle County, DE</li>', t, n)

    def test_paginas_legales_conservan_contacto_y_sms(self):
        for n in ("privacy-policy/index.html", "terms-and-conditions/index.html"):
            t = self.paginas[n]
            self.assertIn("Serving Chester County, PA &amp; New Castle County, DE", t, n)
            self.assertIn("tel:+14847536742", t, n)
            self.assertIn("mailto:gallardoserviceL@gmail.com", t, n)
            self.assertIn("STOP", t, n)
            self.assertIn("HELP", t, n)

    def test_una_sola_entidad_de_empresa(self):
        definiciones = [(n, x) for n in self.paginas for x in self.ld(n) if x.get("@type") == "HomeAndConstructionBusiness"]
        self.assertEqual(len(definiciones), 1)
        n, neg = definiciones[0]
        self.assertEqual(n, "index.html")
        self.assertEqual(neg["@id"], "https://www.gallardolandscape.com/#business")
        for clave in ("address", "geo", "hasMap", "aggregateRating", "review", "priceRange"):
            self.assertNotIn(clave, neg)

    def test_horario_y_zonas_en_jsonld(self):
        neg = next(x for x in self.ld("index.html") if x.get("@type") == "HomeAndConstructionBusiness")
        self.assertEqual([z["name"] for z in neg["areaServed"]], ["Chester County, PA", "New Castle County, DE"])
        esperado = {("07:00", "18:30"): 4, ("06:30", "19:00"): 1, ("08:00", "13:00"): 1}
        self.assertEqual({(h["opens"], h["closes"]): len(h["dayOfWeek"]) for h in neg["openingHoursSpecification"]}, esperado)
        self.assertNotIn("https://schema.org/Sunday", json.dumps(neg["openingHoursSpecification"]))

    def test_same_as_solo_perfiles_verificados(self):
        neg = next(x for x in self.ld("index.html") if x.get("@type") == "HomeAndConstructionBusiness")
        permitidos = {p["url"] for p in PERFILES if p.get("verificado") and p.get("en_schema") and p.get("url")}
        self.assertEqual(set(neg["sameAs"]), permitidos)
        self.assertFalse(any("nextdoor" in u or "instagram" in u for u in neg["sameAs"]))

    def test_website_en_portada(self):
        web = [x for x in self.ld("index.html") if x.get("@type") == "WebSite"]
        self.assertEqual(len(web), 1)
        self.assertEqual(web[0]["publisher"], {"@id": "https://www.gallardolandscape.com/#business"})

    def test_cada_servicio_tiene_service_con_provider(self):
        servicios = ["lawn-mowing", "landscaping", "property-cleanup", "fence-solution"]
        for s in servicios:
            nodos = [x for x in self.ld(f"{s}/index.html") if x.get("@type") == "Service"]
            self.assertEqual(len(nodos), 1, s)
            self.assertEqual(nodos[0]["provider"], {"@id": "https://www.gallardolandscape.com/#business"}, s)
            self.assertEqual(nodos[0]["url"], f"https://www.gallardolandscape.com/{s}/", s)
            self.assertNotIn("offers", nodos[0], s)

    def test_about_page_parte_del_sitio(self):
        about = next(x for x in self.ld("about-us/index.html") if x.get("@type") == "AboutPage")
        self.assertEqual(about["isPartOf"], {"@id": "https://www.gallardolandscape.com/#website"})

    def test_ninguna_pagina_con_resenas_propias_en_jsonld(self):
        for n in self.paginas:
            for x in self.ld(n):
                self.assertNotIn("aggregateRating", json.dumps(x), n)
                self.assertNotIn('"Review"', json.dumps(x), n)


class TestRepositorio(unittest.TestCase):
    def test_archivos_del_repositorio_sin_el_domicilio(self):
        """Ningún archivo rastreado por git (código, contenido, reportes, docs/) contiene la huella del domicilio."""
        try:
            archivos = subprocess.check_output(["git", "ls-files"], cwd=RAIZ, text=True).split("\n")
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git no disponible")
        malos = []
        for a in filter(None, archivos):
            ruta = os.path.join(RAIZ, a)
            if not os.path.isfile(ruta) or os.path.splitext(a)[1].lower() in (".webp", ".png", ".jpg", ".jpeg", ".ico", ".woff2", ".woff", ".gif"):
                continue
            with open(ruta, encoding="utf-8", errors="replace") as f:
                if privacidad._huellas_presentes(f.read()):
                    malos.append(a)
        self.assertEqual(malos, [])


if __name__ == "__main__":
    unittest.main()
