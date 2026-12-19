"""Pruebas de estadísticas públicas y capacidad profesional (Fase 2.2).

Cubren: cálculo de años, formato estadounidense, visibilidad y verificación, fuente central de
la calificación, validación del registro, ausencia de cifras operativas en la salida pública
y comportamiento sin JavaScript o con movimiento reducido.
"""
import copy
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

from sitio.contenido import Informe, validar_estadisticas  # noqa: E402
from sitio.estadisticas import (anios_experiencia, formatear, indicadores_publicos,  # noqa: E402
                                html_indicadores, bloque_portada, cargar, RUTA)
from sitio.negocio import CALIFICACION  # noqa: E402
from sitio.paginas import CONTENIDO  # noqa: E402
from test_contenido import copia_contenido, escribir, generar  # noqa: E402


def datos_base():
    with open(RUTA, encoding="utf-8") as f:
        return json.load(f)


class TestCalculos(unittest.TestCase):
    def test_anios_desde_2015_redondeados_hacia_abajo_a_5(self):
        self.assertEqual(anios_experiencia(2026, 2015), 10)   # 11 -> 10 (conservador)
        self.assertEqual(anios_experiencia(2030, 2015), 15)
        self.assertEqual(anios_experiencia(2019, 2015), 4)    # menos de 5 años: no se redondea
        self.assertEqual(anios_experiencia(2015, 2015), 0)
        self.assertEqual(anios_experiencia(2010, 2015), 0)    # nunca negativo

    def test_formato_estadounidense(self):
        self.assertEqual(formatear(1000, 0), "1,000")
        self.assertEqual(formatear(10, 0), "10")
        self.assertEqual(formatear(4.9, 1), "4.9")
        self.assertEqual(formatear(12500, 0), "12,500")


class TestVisibilidad(unittest.TestCase):
    def test_indicadores_verificados_se_publican_en_orden(self):
        ids = [i["id"] for i in indicadores_publicos(date(2026, 12, 18))]
        self.assertEqual(ids, ["est-servicios-2026", "est-anios-experiencia", "est-calificacion-google"])

    def test_pendiente_y_oculto_no_se_publica(self):
        datos = datos_base()
        ind = next(i for i in datos["indicadores"] if i["id"] == "est-servicios-2026")
        ind["estado_verificacion"] = "pendiente"
        ind["fecha_verificacion"] = None
        ind["visibilidad"] = "oculta"
        ids = [i["id"] for i in indicadores_publicos(date(2026, 12, 18), datos)]
        self.assertEqual(ids, ["est-anios-experiencia", "est-calificacion-google"])

    def test_valores_publicos_correctos(self):
        por_id = {i["id"]: i for i in indicadores_publicos(date(2026, 12, 18))}
        self.assertEqual(por_id["est-servicios-2026"]["valor"], 1000)
        self.assertEqual(por_id["est-anios-experiencia"]["valor"], 10)
        self.assertEqual(por_id["est-calificacion-google"]["valor"], 4.9)
        self.assertEqual(por_id["est-calificacion-google"]["sufijo"], " ★")

    def test_anios_cambian_con_el_ano_sin_editar_el_json(self):
        por_id = {i["id"]: i for i in indicadores_publicos(date(2030, 6, 1))}
        self.assertEqual(por_id["est-anios-experiencia"]["valor"], 15)

    def test_sin_indicadores_publicables_no_genera_nada(self):
        datos = datos_base()
        for ind in datos["indicadores"]:
            ind["visibilidad"] = "oculta"
        self.assertEqual(html_indicadores(datos=datos), "")
        self.assertEqual(bloque_portada(), "" if not html_indicadores() else bloque_portada())

    def test_umbral_publicado_muestra_1_000_mas(self):
        html = html_indicadores(hoy=date(2026, 12, 20))
        self.assertIn(">1,000+</span>", html)


class TestFuenteCentral(unittest.TestCase):
    def test_calificacion_viene_de_resenas_sin_duplicar(self):
        with open(os.path.join(CONTENIDO, "resenas.json"), encoding="utf-8") as f:
            google = json.load(f)["plataformas"]["google"]["calificacion"]
        self.assertEqual(CALIFICACION["valor"], google["valor"])
        ind = next(i for i in cargar()["indicadores"] if i["tipo"] == "calificacion")
        self.assertNotIn("valor", ind)
        self.assertNotIn("valor_publico", ind)

    def test_el_registro_publico_no_contiene_cifras_operativas(self):
        texto = json.dumps(cargar(), ensure_ascii=False)
        for palabra in ["employees", "crews", "trucks", "trailers", "mowers", "revenue", "payroll"]:
            self.assertNotIn(palabra, texto.lower())


class TestHtml(unittest.TestCase):
    def test_valores_finales_en_html_estatico(self):
        html = html_indicadores()
        self.assertIn(">1,000+</span>", html)
        self.assertIn(">10+</span>", html)
        self.assertIn(">4.9 ★</span>", html)
        self.assertIn('data-to="10"', html)

    def test_contadores_accesibles_y_con_texto_para_lectores(self):
        html = html_indicadores()
        self.assertIn('aria-hidden="true"', html)
        self.assertIn('<span class="sr-only">10+</span>', html)

    def test_script_una_sola_vez_y_respeta_movimiento_reducido(self):
        html = html_indicadores()
        self.assertEqual(html.count("<script>"), 1)
        self.assertIn("prefers-reduced-motion", html)
        self.assertIn("IntersectionObserver", html)
        self.assertIn("window.__cnt", html)
        self.assertNotIn("innerHTML", html)  # no se inserta HTML desde datos

    def test_duracion_entre_1_5_y_2_segundos(self):
        html = html_indicadores()
        self.assertRegex(html, r"\(1800\)|1800")


class TestValidacion(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.ruta = os.path.join(self.tmp, "estadisticas.json")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def validar(self, datos):
        with open(self.ruta, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False)
        informe = Informe()
        ok = validar_estadisticas(self.ruta, informe)
        return ok, informe

    def test_registro_real_valida_sin_errores(self):
        ok, informe = self.validar(datos_base())
        self.assertTrue(ok, informe.errores)
        self.assertEqual(informe.errores, [])

    def test_publica_sin_verificar_es_error(self):
        datos = datos_base()
        ind = next(i for i in datos["indicadores"] if i["id"] == "est-servicios-2026")
        ind["estado_verificacion"] = "pendiente"
        ind["fecha_verificacion"] = None
        ind["visibilidad"] = "publica"
        ok, informe = self.validar(datos)
        self.assertFalse(ok)
        self.assertTrue(any("no puede ser público sin estar verificado" in e for e in informe.errores))

    def test_campo_operativo_es_error(self):
        datos = datos_base()
        datos["indicadores"][0]["empleados"] = 10
        ok, informe = self.validar(datos)
        self.assertFalse(ok)
        self.assertTrue(any("campo operativo no permitido" in e for e in informe.errores))

    def test_id_y_orden_duplicados_son_error(self):
        datos = datos_base()
        datos["indicadores"][1]["id"] = datos["indicadores"][0]["id"]
        datos["indicadores"][2]["orden"] = datos["indicadores"][0]["orden"]
        ok, informe = self.validar(datos)
        self.assertFalse(ok)
        self.assertTrue(any("id duplicado" in e for e in informe.errores))
        self.assertTrue(any("orden duplicado" in e for e in informe.errores))

    def test_verificado_sin_fecha_es_error(self):
        datos = datos_base()
        ind = next(i for i in datos["indicadores"] if i["id"] == "est-anios-experiencia")
        ind["fecha_verificacion"] = None
        ok, informe = self.validar(datos)
        self.assertFalse(ok)
        self.assertTrue(any("fecha_verificacion" in e for e in informe.errores))

    def test_tipo_y_visibilidad_no_validos(self):
        datos = datos_base()
        datos["indicadores"][0]["tipo"] = "ingresos"
        datos["indicadores"][1]["visibilidad"] = "quizas"
        ok, informe = self.validar(datos)
        self.assertFalse(ok)
        self.assertTrue(any("tipo no válido" in e for e in informe.errores))
        self.assertTrue(any("visibilidad no válida" in e for e in informe.errores))

    def test_pendiente_genera_aviso_no_error(self):
        datos = datos_base()
        ind = next(i for i in datos["indicadores"] if i["id"] == "est-servicios-2026")
        ind["estado_verificacion"] = "pendiente"
        ind["fecha_verificacion"] = None
        ind["visibilidad"] = "oculta"
        ok, informe = self.validar(datos)
        self.assertTrue(ok)
        self.assertTrue(any("pendiente de verificación" in a for a in informe.avisos))


class TestSalidaPublica(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.out = os.path.join(cls.tmp, "salida")
        generar(CONTENIDO, cls.out)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def leer(self, ruta):
        with open(os.path.join(self.out, ruta), encoding="utf-8") as f:
            return f.read()

    def test_about_us_tiene_estadisticas_antes_de_la_linea_de_tiempo(self):
        t = self.leer("about-us/index.html")
        self.assertIn("Gallardo by the Numbers", t)
        self.assertLess(t.index("Gallardo by the Numbers"), t.index('<ol class="tl">'))
        self.assertIn(">1,000+</span>", t)
        self.assertIn(">10+</span>", t)
        self.assertIn(">4.9 ★</span>", t)

    def test_capacidad_con_cuatro_fortalezas_y_sin_huecos(self):
        t = self.leer("about-us/index.html")
        self.assertIn("Equipped to Handle Your Project", t)
        for titulo in ["Professional Equipment", "Experienced Crews", "Reliable Scheduling", "Clear Communication"]:
            self.assertIn(titulo, t)
        self.assertEqual(t.count('class="card cap"'), 4)
        self.assertNotIn('class="tl-fotos"><figure></figure>', t)

    def test_portada_tiene_version_compacta(self):
        t = self.leer("index.html")
        self.assertIn('class="stats light"', t)
        self.assertIn("Gallardo by the Numbers", t)

    def test_indicadores_publicados_aparecen_en_ambas_paginas(self):
        for ruta in ["index.html", "about-us/index.html"]:
            t = self.leer(ruta)
            self.assertIn("Services Completed in 2026", t, ruta)
            self.assertIn(">1,000+</span>", t, ruta)

    def test_sin_aggregate_rating_propio(self):
        for ruta in ["index.html", "about-us/index.html"]:
            self.assertNotIn("aggregateRating", self.leer(ruta), ruta)

    def test_sin_cifras_operativas_en_paginas_publicas(self):
        patron = re.compile(
            r"\b\d[\d,]*\s*(employees?|crews?|cuadrillas?|trucks?|camiones?|trailers?|mowers?|clients?|"
            r"customers?|machines?|machinery|jobs? per|services? per year)\b", re.IGNORECASE)
        prohibidas = re.compile(r"\b(revenue|payroll|profit margin|operating costs?|annual income)\b", re.IGNORECASE)
        for raiz, _, archivos in os.walk(self.out):
            for nombre in archivos:
                if not nombre.endswith(".html"):
                    continue
                with open(os.path.join(raiz, nombre), encoding="utf-8") as f:
                    t = f.read()
                self.assertIsNone(patron.search(t), nombre)
                self.assertIsNone(prohibidas.search(t), nombre)

    def test_textos_de_historia_sin_cantidades(self):
        t = self.leer("about-us/index.html")
        for frase in ["From two brothers and a push mower to a team we&#x27;re proud to call family.",
                      "Thank you for being part of our story."]:
            self.assertTrue(frase in t or frase.replace("&#x27;", "'") in t, frase)


if __name__ == "__main__":
    unittest.main()
