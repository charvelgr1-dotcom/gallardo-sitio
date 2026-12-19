"""Pruebas de credenciales y confianza (Fase 2.4)."""
import copy
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from datetime import date
from urllib.parse import unquote

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

from sitio.contenido import Informe, validar_credenciales  # noqa: E402
from sitio.credenciales import (cargar, cargar_privada, credenciales_visibles, indicadores_visibles,  # noqa: E402
                                certificado_visible, html_confianza, mailto_certificado, RUTA)
from sitio.config import RAIZ  # noqa: E402
from sitio.negocio import CORREO  # noqa: E402
from sitio.paginas import CONTENIDO  # noqa: E402
from test_contenido import generar  # noqa: E402

HOY = date(2026, 12, 19)


def verificada(datos):
    d = copy.deepcopy(datos)
    c = d["credenciales"][0]
    c["estado"], c["fecha_verificacion"] = "verified", "2026-12-19"
    return d


class TestVisibilidad(unittest.TestCase):
    def test_pendiente_oculta_y_dependientes_ocultos(self):
        d = cargar()
        self.assertEqual(credenciales_visibles(d, {}, HOY), [])
        self.assertEqual([i["id"] for i in indicadores_visibles(d, {}, HOY)], ["ind-family", "ind-estimates", "ind-local"])
        self.assertIsNone(certificado_visible(d, {}, HOY))

    def test_verificada_visible_con_indicador_y_certificado(self):
        d = verificada(cargar())
        self.assertEqual([c["id"] for c in credenciales_visibles(d, {}, HOY)], ["cred-general-liability"])
        self.assertEqual(indicadores_visibles(d, {}, HOY)[0]["id"], "ind-insured")
        self.assertIsNotNone(certificado_visible(d, {}, HOY))

    def test_vencida_por_estado_o_por_fuente_privada_queda_oculta(self):
        d = verificada(cargar())
        d2 = copy.deepcopy(d)
        d2["credenciales"][0]["estado"] = "expired"
        self.assertEqual(credenciales_visibles(d2, {}, HOY), [])
        privada = {"cred-general-liability": {"vence": "2026-12-01"}}
        self.assertEqual(credenciales_visibles(d, privada, HOY), [])
        self.assertIsNone(certificado_visible(d, privada, HOY))

    def test_hidden_y_oculta_no_se_muestran(self):
        d = verificada(cargar())
        d["credenciales"][0]["estado"] = "hidden"
        self.assertEqual(credenciales_visibles(d, {}, HOY), [])
        d = verificada(cargar())
        d["credenciales"][0]["visibilidad"] = "oculta"
        self.assertEqual(credenciales_visibles(d, {}, HOY), [])


class TestHtml(unittest.TestCase):
    def test_completa_sin_seguro_mientras_este_pendiente(self):
        h = html_confianza("completa", datos=cargar(), privada={}, hoy=HOY)
        self.assertEqual(h.count('class="card tr"'), 3)
        self.assertNotIn("Insured Business", h)
        self.assertNotIn("Certificate of Insurance", h)

    def test_completa_con_seguro_verificado_y_boton_mailto(self):
        d = verificada(cargar())
        h = html_confianza("completa", datos=d, privada={}, hoy=HOY)
        self.assertEqual(h.count('class="card tr"'), 4)
        self.assertIn("Insured Business", h)
        m = re.search(r'href="(mailto:[^"]+)"', h)
        self.assertIsNotNone(m)
        enlace = m.group(1).replace("&amp;", "&")
        self.assertTrue(enlace.startswith(f"mailto:{CORREO}?subject="))
        self.assertEqual(unquote(enlace.split("subject=")[1]), "Certificate of Insurance Request")
        self.assertEqual(enlace, mailto_certificado(certificado_visible(d, {}, HOY)))

    def test_compacta_solo_iconos_y_titulos(self):
        h = html_confianza("compacta", datos=cargar(), privada={}, hoy=HOY)
        self.assertIn('class="tr-mini"', h)
        self.assertEqual(h.count("<li>"), 3)
        self.assertNotIn("Built on family values", h)


class TestValidacion(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.ruta = os.path.join(self.tmp, "credenciales.json")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def validar(self, d, privada=None, hoy=HOY):
        with open(self.ruta, "w", encoding="utf-8") as f:
            json.dump(d, f)
        i = Informe()
        return validar_credenciales(self.ruta, i, privada, hoy), i

    def test_real_valido_con_aviso_de_pendiente(self):
        ok, i = self.validar(cargar())
        self.assertTrue(ok, i.errores)
        self.assertTrue(any("pendiente" in a for a in i.avisos))

    def test_campos_privados_rechazados(self):
        for campo in ["numero_poliza", "limite", "prima", "deducible", "fecha_vencimiento", "ein", "banco", "documento"]:
            d = cargar()
            d["credenciales"][0][campo] = "x"
            ok, i = self.validar(d)
            self.assertFalse(ok, campo)
            self.assertTrue(any("campo privado" in e for e in i.errores), campo)

    def test_frases_sin_respaldo_rechazadas(self):
        for frase in ["Fully insured", "Licensed & Bonded", "Certified Professionals"]:
            d = cargar()
            d["indicadores"][1]["texto"] = f"We are {frase}."
            ok, i = self.validar(d)
            self.assertFalse(ok, frase)

    def test_verificada_sin_fecha_y_estado_invalido(self):
        d = cargar()
        d["credenciales"][0]["estado"] = "verified"
        ok, i = self.validar(d)
        self.assertFalse(ok)
        d["credenciales"][0]["estado"] = "active"
        ok, i = self.validar(d)
        self.assertTrue(any("estado no válido" in e for e in i.errores))

    def test_referencias_a_credenciales_inexistentes(self):
        d = cargar()
        d["indicadores"][0]["requiere_credencial"] = "cred-no-existe"
        d["certificado"]["requiere_credencial"] = "cred-no-existe"
        ok, i = self.validar(d)
        self.assertFalse(ok)
        self.assertEqual(sum("credencial inexistente" in e for e in i.errores), 2)

    def test_avisos_de_vencimiento_60_30_7_sin_fecha(self):
        d = verificada(cargar())
        for dias, umbral in [(55, 60), (25, 30), (5, 7)]:
            vence = date.fromordinal(HOY.toordinal() + dias).isoformat()
            ok, i = self.validar(d, {"cred-general-liability": {"vence": vence}})
            aviso = next(a for a in i.avisos if "vence en" in a)
            self.assertIn(f"aviso de {umbral} días", aviso)
            self.assertNotIn(vence, aviso)  # la fecha nunca aparece en los avisos
        ok, i = self.validar(d, {"cred-general-liability": {"vence": "2026-12-01"}})
        self.assertTrue(any("vencida" in a for a in i.avisos))

    def test_fuente_privada_no_puede_estar_en_el_repositorio(self):
        with self.assertRaises(ValueError):
            cargar_privada(os.path.join(RAIZ, "contenido", "credenciales-privadas.json"))
        self.assertEqual(cargar_privada(""), {})
        self.assertEqual(cargar_privada(os.path.join(self.tmp, "no-existe.json")), {})


class TestSalidaPublica(unittest.TestCase):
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

    def test_distribucion(self):
        self.assertIn('class="tr-mini"', self.html("index.html"))
        a = self.html("about-us/index.html")
        self.assertIn("Your Property. Our Responsibility.", a)
        self.assertIn("Your peace of mind matters to us.", a)
        self.assertEqual(a.count('class="card tr"'), 3)
        for r in ["fence-solution", "landscaping"]:
            self.assertIn('class="tr-mini"', self.html(f"{r}/index.html"), r)
        for r in ["lawn-mowing", "property-cleanup"]:
            self.assertNotIn('class="tr-mini"', self.html(f"{r}/index.html"), r)

    def test_seguro_y_certificado_ocultos_mientras_esten_pendientes(self):
        for raiz, _, archivos in os.walk(self.out):
            for n in archivos:
                if n.endswith(".html"):
                    with open(os.path.join(raiz, n), encoding="utf-8") as f:
                        t = f.read()
                    self.assertNotIn("Insured Business", t, n)
                    self.assertNotIn("Certificate of Insurance", t, n)

    def test_sin_afirmaciones_ni_datos_privados(self):
        prohibido = re.compile(r"fully insured|licensed\s*(&amp;|&|and)\s*bonded|certified professionals|policy (number|no\.)|"
                               r"deductible|premium|\bEIN\b|routing number|account number", re.IGNORECASE)
        for raiz, _, archivos in os.walk(self.out):
            for n in archivos:
                if n.endswith(".html"):
                    with open(os.path.join(raiz, n), encoding="utf-8") as f:
                        self.assertIsNone(prohibido.search(f.read()), n)

    def test_archivo_publico_sin_fechas_de_vencimiento(self):
        for c in cargar()["credenciales"]:
            self.assertFalse({"vence", "vencimiento", "fecha_vencimiento"} & set(c), c["id"])


if __name__ == "__main__":
    unittest.main()
