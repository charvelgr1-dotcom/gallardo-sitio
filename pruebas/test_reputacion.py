"""Pruebas de reputación, reconocimientos y testimonios (Fase 2.3)."""
import copy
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

from sitio.contenido import Informe, validar_reconocimientos, validar_testimonios  # noqa: E402
from sitio.negocio import PLATAFORMAS  # noqa: E402
from sitio.paginas import CONTENIDO, FOTOS  # noqa: E402
from sitio.reputacion import (umbral_resenas, total_resenas, texto_total, botones,  # noqa: E402
                              reconocimientos_publicos, html_reconocimientos, RUTA_RECONOCIMIENTOS)
from sitio.componentes import seleccionar_testimonios  # noqa: E402
from test_contenido import generar  # noqa: E402

RUTA_RESENAS = os.path.join(CONTENIDO, "resenas.json")


def leer(ruta):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


class TestTotales(unittest.TestCase):
    def test_suma_y_umbral_conservador(self):
        self.assertEqual(total_resenas(), 80 + 199)
        self.assertEqual(umbral_resenas(278), 250)
        self.assertEqual(umbral_resenas(300), 300)
        self.assertEqual(umbral_resenas(49), 0)
        self.assertEqual(texto_total(), "250+ Customer Reviews Across Google & Thumbtack")

    def test_total_cambia_solo_con_los_datos(self):
        p = copy.deepcopy(PLATAFORMAS)
        p["thumbtack"]["calificacion"]["total"] = 230
        self.assertEqual(texto_total(p), "300+ Customer Reviews Across Google & Thumbtack")

    def test_plataforma_sin_verificar_no_suma(self):
        p = copy.deepcopy(PLATAFORMAS)
        p["thumbtack"]["calificacion"]["estado_verificacion"] = "no_verificada"
        self.assertEqual(total_resenas(p), 80)
        self.assertEqual(texto_total(p), "")  # con una sola plataforma no se muestra el total combinado


class TestCalificacionesIndependientes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.out = os.path.join(cls.tmp, "salida")
        generar(CONTENIDO, cls.out)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def html(self, ruta):
        with open(os.path.join(self.out, ruta), encoding="utf-8") as f:
            return f.read()

    def test_cada_plataforma_por_separado_sin_promedio(self):
        for ruta in ["index.html", "about-us/index.html"]:
            t = self.html(ruta)
            self.assertIn("4.9", t)
            self.assertIn("4.6", t)
            for promedio in ["4.75", "4.8/5", "4.7/5"]:
                self.assertNotIn(promedio, t, ruta)

    def test_about_us_tarjetas_completas(self):
        t = self.html("about-us/index.html")
        self.assertIn("Trusted by Our Community", t)
        self.assertIn("Recognized for our work. Recommended by our neighbors.", t)
        self.assertIn("Our reputation is built on the experiences of the families and communities we proudly serve.", t)
        self.assertEqual(t.count('class="card rep"'), 2)
        self.assertIn("80 reviews", t)
        self.assertIn("199 reviews", t)
        self.assertEqual(t.count("Verified December 19, 2026"), 1)  # Google (Fase 3.3)
        self.assertEqual(t.count("Verified December 18, 2026"), 1)  # Thumbtack
        self.assertIn("250+ Customer Reviews Across Google &amp; Thumbtack", t)

    def test_tres_reconocimientos_verificados_visibles(self):
        t = self.html("about-us/index.html")
        self.assertIn("Awards &amp; Recognition", t)
        self.assertEqual(t.count('class="card aw"'), 3)
        self.assertIn("Neighborhood Fave", t)
        self.assertIn('<p class="aw-anio">2024</p>', t)
        portada = self.html("index.html")
        for premio in ["Thumbtack Top Pro 2025", "Nextdoor Neighborhood Fave 2025", "Thumbtack Top Pro 2024"]:
            self.assertIn(premio, portada)

    def test_sin_insignias_oficiales_mientras_no_existan(self):
        t = self.html("about-us/index.html")
        self.assertNotIn('class="aw-img"', t)
        self.assertEqual(t.count('class="aw-ic"'), 3)

    def test_testimonios_sin_verificar_y_pendientes_ocultos(self):
        for raiz, _, archivos in os.walk(self.out):
            for n in archivos:
                if n.endswith(".html"):
                    with open(os.path.join(raiz, n), encoding="utf-8") as f:
                        t = f.read()
                    for nombre in ["Kate Becker", "Joe Dirt", "Kimberly Basilio Ginsberg", "Amber P.", "John Watson"]:
                        self.assertNotIn(nombre, t, n)

    def test_texto_original_de_cindy(self):
        t = self.html("index.html")
        self.assertIn("Staff were efficient, completed the work as requested, and the owner responds quickly to "
                      "text messages. My lawn looked very pretty when they left. Very easy to navigate from the "
                      "first contact to the finished product.", t)
        self.assertIn("Cindy M.", t)
        self.assertIn("June 12, 2026", t)
        self.assertIn("Thumbtack review · Lawn Mowing and Trimming", t)

    def test_enlaces_solo_con_destino_confirmado(self):
        for ruta in ["index.html", "about-us/index.html"]:
            t = self.html(ruta)
            self.assertIn("Read Our Thumbtack Reviews", t)
            self.assertNotIn("Read Our Google Reviews", t)  # destino de Google sin confirmar
            for url in re.findall(r'href="(https?://[^"]+)"', t):
                self.assertTrue(url.startswith("https://"), url)

    def test_sin_datos_estructurados_de_resenas(self):
        for raiz, _, archivos in os.walk(self.out):
            for n in archivos:
                if n.endswith(".html"):
                    with open(os.path.join(raiz, n), encoding="utf-8") as f:
                        t = f.read()
                    self.assertNotIn("aggregateRating", t, n)
                    self.assertNotIn('"Review"', t, n)

    def test_sin_datos_privados_de_clientes(self):
        correo = re.compile(r"[\w.+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}")
        for raiz, _, archivos in os.walk(self.out):
            for n in archivos:
                if n.endswith(".html"):
                    with open(os.path.join(raiz, n), encoding="utf-8") as f:
                        t = f.read()
                    self.assertEqual(set(correo.findall(t)) - {"gallardoserviceL@gmail.com"}, set(), n)

    def test_cada_testimonio_una_vez_por_pagina(self):
        for raiz, _, archivos in os.walk(self.out):
            for n in archivos:
                if n.endswith(".html"):
                    with open(os.path.join(raiz, n), encoding="utf-8") as f:
                        t = f.read()
                    for frase in ["They did a fantastic job aerating", "very, very thorough job", "Staff were efficient"]:
                        self.assertLessEqual(t.count(frase), 1, f"{n}: {frase}")

    def test_servicios_muestran_solo_testimonios_relacionados(self):
        mow = self.html("lawn-mowing/index.html")
        # Fase 3.4.3-A: Lawn Mowing muestra solo la reseña de mowing (Cindy M., Thumbtack); las de aeración no.
        self.assertEqual(mow.count('class="card rev"'), 1)
        self.assertIn("Staff were efficient", mow)
        self.assertIn("Thumbtack review", mow)
        self.assertNotIn("fantastic job aerating", mow)
        for ruta in ["landscaping/index.html", "fence-solution/index.html", "property-cleanup/index.html"]:
            t = self.html(ruta)
            self.assertEqual(t.count('class="card rev"'), 0, ruta)  # sin reseñas apropiadas: sin sección
            self.assertNotIn("What our clients are saying", t, ruta)

    def test_about_us_testimonios_seleccionados(self):
        t = self.html("about-us/index.html")
        self.assertEqual(t.count('class="card rev"'), 2)
        self.assertIn("Cindy M.", t)
        self.assertIn("L S", t)


class TestSeleccion(unittest.TestCase):
    def test_por_servicio_y_por_ids(self):
        self.assertEqual([t["nombre"] for t in seleccionar_testimonios(servicio="lawn-mowing")], ["Cindy M."])
        self.assertEqual([t["nombre"] for t in seleccionar_testimonios(servicio="aeration-overseeding")], ["UK Guru", "L S"])
        self.assertEqual(seleccionar_testimonios(servicio="fence-solution"), [])
        self.assertEqual([t["nombre"] for t in seleccionar_testimonios(ids=["tst-cindy-m-lawn-mowing", "tst-kate-becker"])],
                         ["Cindy M."])  # una reseña sin verificar nunca se selecciona


class TestValidacionReconocimientos(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.ruta = os.path.join(self.tmp, "reconocimientos.json")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def validar(self, datos):
        with open(self.ruta, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False)
        i = Informe()
        return validar_reconocimientos(self.ruta, i, FOTOS), i

    def test_real_sin_errores_y_con_avisos(self):
        ok, i = self.validar(leer(RUTA_RECONOCIMIENTOS))
        self.assertTrue(ok, i.errores)
        self.assertTrue(any("insignia oficial pendiente" in a for a in i.avisos))

    def test_pendiente_publico_es_error(self):
        d = leer(RUTA_RECONOCIMIENTOS)
        r = next(r for r in d["reconocimientos"] if r["anio"] == 2024)
        r["estado_verificacion"], r["fecha_verificacion"] = "pendiente", None
        ok, i = self.validar(d)
        self.assertFalse(ok)
        self.assertTrue(any("pendiente de verificación" in e for e in i.errores))

    def test_imagen_oficial_inexistente_o_incompleta(self):
        d = leer(RUTA_RECONOCIMIENTOS)
        d["reconocimientos"][0]["imagen_oficial"] = {"archivo": "no-existe.webp", "alt": "x", "ancho": 10, "alto": 10}
        ok, i = self.validar(d)
        self.assertFalse(ok)
        d["reconocimientos"][0]["imagen_oficial"] = {"archivo": "pasto.webp"}
        ok, i = self.validar(d)
        self.assertFalse(ok)

    def test_ids_orden_y_url(self):
        d = leer(RUTA_RECONOCIMIENTOS)
        d["reconocimientos"][1]["id"] = d["reconocimientos"][0]["id"]
        d["reconocimientos"][2]["orden"] = d["reconocimientos"][0]["orden"]
        d["reconocimientos"][0]["url_referencia"] = "http://inseguro.example"
        ok, i = self.validar(d)
        self.assertFalse(ok)
        texto = " ".join(i.errores)
        for msg in ["id duplicado", "orden duplicado", "https://"]:
            self.assertIn(msg, texto)

    def test_nuevo_premio_solo_con_json(self):
        d = leer(RUTA_RECONOCIMIENTOS)
        d["reconocimientos"].append({"id": "rec-prueba", "plataforma": "Thumbtack", "nombre": "Top Pro", "anio": 2026,
                                     "imagen_oficial": None, "fuente": "prueba", "url_referencia": None,
                                     "fecha_verificacion": "2026-12-18", "estado_verificacion": "verificada",
                                     "visibilidad": "publica", "orden": 9})
        ok, i = self.validar(d)
        self.assertTrue(ok, i.errores)
        html = html_reconocimientos("Awards & Recognition", ruta=self.ruta)
        self.assertEqual(html.count('class="card aw"'), 4)


class TestValidacionResenas(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.tmp, "servicios"))
        shutil.copy(os.path.join(CONTENIDO, "servicios", "lawn-mowing.json"), os.path.join(self.tmp, "servicios"))
        self.ruta = os.path.join(self.tmp, "resenas.json")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def validar(self, d):
        with open(self.ruta, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False)
        i = Informe()
        validar_testimonios(self.ruta, i)
        return i

    def test_servicio_relacionado_desconocido_es_error(self):
        d = leer(RUTA_RESENAS)
        d["testimonios"][0]["servicios"] = ["no-existe"]
        i = self.validar(d)
        self.assertTrue(any("servicio relacionado desconocido 'no-existe'" in e for e in i.errores))

    def test_fecha_resena_invalida(self):
        d = leer(RUTA_RESENAS)
        d["testimonios"][0]["fecha_resena"] = "June 12"
        i = self.validar(d)
        self.assertTrue(any("fecha_resena" in e for e in i.errores))

    def test_pendiente_con_texto_es_error(self):
        d = leer(RUTA_RESENAS)
        next(p for p in d["pendientes"] if p["nombre"] == "Amber P.")["texto"] = "inventado"
        i = self.validar(d)
        self.assertTrue(any("no debe tener texto" in e for e in i.errores))

    def test_aviso_de_60_dias_para_thumbtack(self):
        from datetime import date
        i = Informe()
        validar_testimonios(RUTA_RESENAS, i, hoy=date(2027, 3, 1))
        self.assertTrue(any("thumbtack sin actualizar" in a for a in i.avisos))


if __name__ == "__main__":
    unittest.main()
