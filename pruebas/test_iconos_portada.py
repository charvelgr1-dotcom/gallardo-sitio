"""Pruebas del ajuste de iconos de servicios en la portada.

La portada muestra una sola mascota (la del hero) y un icono por tarjeta de servicio.
Las páginas individuales conservan la mascota de su servicio.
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

from sitio.contenido import Informe, validar_portada_servicios  # noqa: E402
from sitio.componentes import MASCOTA_DIM  # noqa: E402
from sitio.paginas import CONTENIDO, FOTOS  # noqa: E402
from test_contenido import generar  # noqa: E402

RUTA = os.path.join(CONTENIDO, "portada-servicios.json")
ESPERADO = {"Lawn Maintenance": "lawn-mowing", "Landscaping": "landscaping", "Hardscaping": "hardscaping",
            "Aeration & Overseeding": "lawn-care", "Fencing Solutions": "fence-solutions", "Snow Removal": "snow-removal"}


def leer(r):
    with open(r, encoding="utf-8") as f:
        return json.load(f)


class TestSalida(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.out = os.path.join(cls.tmp, "salida")
        generar(CONTENIDO, cls.out)
        with open(os.path.join(cls.out, "index.html"), encoding="utf-8") as f:
            cls.home = f.read()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def html(self, ruta):
        with open(os.path.join(self.out, ruta), encoding="utf-8") as f:
            return f.read()

    def test_portada_solo_carga_la_mascota_principal(self):
        mascotas = set(re.findall(r"mascota-([a-z-]+?)(?:-\d+)?\.webp", self.home))
        self.assertEqual(mascotas, {"home"})
        self.assertEqual(len(re.findall(r'<img class="masc"', self.home)), 1)

    def test_mascota_principal_sin_cambios(self):
        # Misma mascota, mismo texto alternativo y mismas dimensiones. La Fase 3.3 solo añadió una variante
        # de 400 px de la misma imagen al srcset y fetchpriority="high" (es el recurso LCP).
        self.assertIn('<img class="masc" src="/img/mascota-home-480.webp" srcset="/img/mascota-home-400.webp 400w, '
                      '/img/mascota-home-480.webp 480w, /img/mascota-home.webp 640w" sizes="(max-width:860px) 220px, 420px" '
                      'alt="Gallardo Landscaping mascot" width="420" height="396" fetchpriority="high">', self.home)
        self.assertEqual(self.home.count('class="masc"'), 1)

    def test_cada_tarjeta_usa_su_icono_y_su_enlace(self):
        tarjetas = re.findall(r'<a class="card serv" href="([^"]+)"><img class="serv-ic" src="/img/icono-([a-z-]+)-150\.webp"'
                              r'[^>]*><h3>([^<]+)</h3>', self.home)
        self.assertEqual({t[2].replace("&amp;", "&"): t[1] for t in tarjetas}, ESPERADO)
        enlaces = [t[0] for t in tarjetas]
        self.assertEqual(enlaces, ["/lawn-mowing/", "/landscaping/", "/hardscaping/", "/aeration-overseeding/",
                                   "/fence-solution/", "/snow-removal/"])
        for e in set(enlaces):
            self.assertTrue(os.path.isfile(os.path.join(self.out, e.strip("/"), "index.html")), e)

    def test_iconos_responsive_con_dimensiones_lazy_y_alt_decorativo(self):
        imgs = re.findall(r'<img class="serv-ic"[^>]+>', self.home)
        self.assertEqual(len(imgs), 6)
        for im in imgs:
            self.assertIn('width="150" height="150"', im)
            self.assertIn('loading="lazy"', im)
            self.assertIn('alt=""', im)
            self.assertRegex(im, r'srcset="/img/icono-[a-z-]+-150\.webp 150w, /img/icono-[a-z-]+-300\.webp 300w"')

    def test_iconos_existen_en_la_salida(self):
        for n in re.findall(r"/img/(icono-[a-z-]+-\d+\.webp)", self.home):
            self.assertTrue(os.path.isfile(os.path.join(self.out, "img", n)), n)

    def test_paginas_de_servicio_conservan_su_mascota(self):
        for ruta, masc in [("lawn-mowing", "lawn-mowing"), ("landscaping", "landscaping"),
                           ("fence-solution", "fence-solutions"), ("property-cleanup", "property-cleanup")]:
            t = self.html(f"{ruta}/index.html")
            self.assertIn(f'<img class="masc" src="/img/mascota-{masc}-480.webp"', t, ruta)
            self.assertNotIn("icono-", t, ruta)

    def test_seo_de_la_portada_sin_cambios(self):
        self.assertIn("<title>Lawn Care &amp; Landscaping in Chester &amp; New Castle Counties · Gallardo</title>", self.home)
        self.assertIn('<link rel="canonical" href="https://www.gallardolandscape.com/">', self.home)
        self.assertIn("<h1>Lawn Care &amp; Landscaping in Chester County, PA and New Castle County, DE</h1>", self.home)
        self.assertIn("<h2>Services offered</h2>", self.home)

    def test_originales_conservados_y_fuera_de_la_carpeta_publicada(self):
        originales = os.path.join(os.path.dirname(FOTOS), "fotos-originales", "iconos-servicios")
        self.assertEqual(len([f for f in os.listdir(originales) if f.endswith(".png")]), 8)
        self.assertFalse(any(f.endswith(".png") and f.startswith("gallardo-") for f in os.listdir(os.path.join(self.out, "img"))))
        for m in ESPERADO.values():  # las mascotas originales siguen existiendo
            self.assertTrue(os.path.isfile(os.path.join(FOTOS, f"mascota-{m}.webp")), m)


class TestValidacion(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.ruta = os.path.join(self.tmp, "portada-servicios.json")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def validar(self, d):
        with open(self.ruta, "w", encoding="utf-8") as f:
            json.dump(d, f)
        i = Informe()
        return validar_portada_servicios(self.ruta, i, FOTOS, CONTENIDO, set(MASCOTA_DIM)), i

    def test_real_sin_errores(self):
        ok, i = self.validar(leer(RUTA))
        self.assertTrue(ok, i.errores)

    def test_icono_inexistente(self):
        d = leer(RUTA)
        d["tarjetas"][0]["home_icon"]["archivo"] = "no-existe.webp"
        ok, i = self.validar(d)
        self.assertFalse(ok)
        self.assertTrue(any("icono inexistente" in e for e in i.errores))

    def test_mascota_como_icono_es_error(self):
        d = leer(RUTA)
        d["tarjetas"][0]["home_icon"]["archivo"] = "mascota-lawn-mowing.webp"
        ok, i = self.validar(d)
        self.assertFalse(ok)
        self.assertTrue(any("no puede ser una mascota" in e for e in i.errores))

    def test_mascota_de_servicio_debe_coincidir_con_su_pagina(self):
        d = leer(RUTA)
        d["tarjetas"][0]["service_mascot"] = "landscaping"
        ok, i = self.validar(d)
        self.assertFalse(ok)
        self.assertTrue(any("usa la mascota" in e for e in i.errores))

    def test_mascota_desconocida_y_id_duplicado(self):
        d = leer(RUTA)
        d["tarjetas"][2]["service_mascot"] = "dragon"
        d["tarjetas"][3]["id"] = d["tarjetas"][2]["id"]
        ok, i = self.validar(d)
        self.assertFalse(ok)
        t = " ".join(i.errores)
        self.assertIn("service_mascot desconocida", t)
        self.assertIn("id duplicado", t)

    def test_cambiar_icono_solo_con_json(self):
        d = leer(RUTA)
        d["tarjetas"][0]["home_icon"] = d["iconos_disponibles"]["property-cleanup"]
        ok, i = self.validar(d)
        self.assertTrue(ok, i.errores)


if __name__ == "__main__":
    unittest.main()
