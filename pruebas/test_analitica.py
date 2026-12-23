"""Pruebas de Google Analytics 4 (Fase 3.2): ID central, una etiqueta por página, privacidad y eventos."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, RAIZ)

from sitio.config import GA4_ID  # noqa: E402
from sitio.paginas import CONTENIDO, PAGINA_404, construir  # noqa: E402
from sitio.salida import escribir_sitio  # noqa: E402
from test_contenido import generar  # noqa: E402

ID = "G-6HK2N7MCYS"


def leer_config():
    with open(os.path.join(CONTENIDO, "analitica.json"), encoding="utf-8") as f:
        return json.load(f)


def id_con_entorno(valor):
    env = dict(os.environ)
    if valor is None:
        env.pop("GA4_MEASUREMENT_ID", None)
    else:
        env["GA4_MEASUREMENT_ID"] = valor
    r = subprocess.run([sys.executable, "-c", "from sitio.config import GA4_ID; print(repr(GA4_ID))"],
                       cwd=RAIZ, env=env, capture_output=True, text=True)
    return r.stdout.strip(), r.returncode, r.stderr


class TestConfiguracion(unittest.TestCase):
    def test_id_central_en_analitica_json(self):
        self.assertEqual(leer_config()["ga4"]["measurement_id"], ID)
        self.assertEqual(id_con_entorno(None)[0], repr(ID))

    def test_variable_de_entorno_sustituye_o_desactiva(self):
        self.assertEqual(id_con_entorno("G-ABC1234567")[0], repr("G-ABC1234567"))
        self.assertEqual(id_con_entorno("off")[0], repr(""))
        _, codigo, err = id_con_entorno("UA-12345-1")
        self.assertNotEqual(codigo, 0)
        self.assertIn("formato inválido", err)

    def test_privacidad_configurada(self):
        p = leer_config()["privacidad"]
        self.assertTrue(p["respetar_gpc"])
        self.assertFalse(p["google_signals"])
        self.assertFalse(p["personalizacion_anuncios"])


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
                        cls.paginas[os.path.relpath(os.path.join(raiz, n), cls.out)] = f.read()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_una_sola_etiqueta_por_pagina_con_el_id_autorizado(self):
        self.assertGreaterEqual(len(self.paginas), 12)
        for n, t in self.paginas.items():
            self.assertEqual(t.count("googletagmanager.com/gtag/js"), 1, n)
            self.assertEqual(set(re.findall(r"G-[A-Z0-9]{6,12}", t)), {ID}, n)
            self.assertEqual(t.count("gtag('config'"), 1, n)

    def test_carga_asincrona_consentimiento_y_gpc(self):
        t = self.paginas["index.html"]
        head = t.split("</head>")[0]
        self.assertIn("s.async=true", head)
        self.assertIn("navigator.globalPrivacyControl===true", head)
        self.assertIn("ad_storage:'denied'", head)
        self.assertIn("ad_user_data:'denied'", head)
        self.assertIn("ad_personalization:'denied'", head)
        self.assertIn("allow_google_signals:false", head)
        self.assertIn("allow_ad_personalization_signals:false", head)
        self.assertIn("window.gtag=window.gtag||", head)
        self.assertIn("page_location:L(location.href,true)", head)
        self.assertIn("page_referrer:document.referrer?L(document.referrer,false):undefined", head)
        self.assertIn("'utm_source'", head)

    def test_vistas_de_pagina_por_tipo(self):
        # Fase 3.4.5: la página de la división lleva además su clase y data-ga-division.
        self.assertRegex(self.paginas["lawn-mowing/index.html"], r'<body[^>]* data-ga-vista="service_view" data-ga-valor="lawn-mowing">')
        self.assertIn('<body data-gl-ruta="/about-us/" data-ga-vista="about_us_view">', self.paginas["about-us/index.html"])  # Fase 3.7: data-gl-ruta
        proy = next(t for n, t in self.paginas.items() if n.startswith("project-showcases/"))
        self.assertIn('data-ga-vista="project_view"', proy)
        self.assertIn('<body data-gl-ruta="/">', self.paginas["index.html"])
        # Fase 3.7: visita a una página local
        self.assertIn('data-gl-ciudad="Newark|DE" data-ga-vista="service_area_view" data-ga-valor="newark-de"', self.paginas["service-areas/newark-de/index.html"])

    def test_lista_de_servicios_para_service_click(self):
        m = re.search(r"var S=(\[[^\]]*\])", self.paginas["index.html"])
        self.assertEqual(json.loads(m.group(1)), ["/aeration-overseeding/", "/fence-solution/", "/hardscaping/", "/landscaping/", "/lawn-care/", "/lawn-mowing/", "/property-cleanup/", "/snow-removal/"])

    def test_eventos_definidos_sin_datos_personales(self):
        t = self.paginas["index.html"] + self.paginas["get-an-estimate/index.html"]
        for evento in ["click_to_call", "estimate_click", "service_click", "review_platform_click",
                       "service_view", "project_view", "about_us_view", "generate_lead"]:
            self.assertIn(f'"{evento}"', t, evento)
        llamadas = re.findall(r'gtag\("event","[a-z_]+",(\{[^}]*\})', t) + re.findall(r'g\("[a-z_]+",(\{[^}]*\})', t)
        self.assertTrue(llamadas)
        for params in llamadas:
            for prohibido in ["name:", "email", "phone", "address", "value", "message"]:
                if prohibido == "name:" and ("service_name" in params or "form_name" in params):
                    continue
                self.assertNotIn(prohibido, params.lower(), params)
        # Fase 3.4.5: generate_lead lleva la división de la sesión (sin datos personales).
        self.assertRegex(self.paginas["get-an-estimate/index.html"], r'generate_lead",Object\.assign\(\{form_name:"crewday_estimate",(division_name:.*?,entry_division:.*?,)?event_callback:ir\},att\(\)\)')

    def test_politica_de_privacidad_actualizada_sin_tocar_sms(self):
        t = self.paginas["privacy-policy/index.html"]
        self.assertIn("Website analytics and cookies", t)
        self.assertIn("We do not send your name, phone number, email address, street address or the contents of any form to Google Analytics.", t)
        self.assertIn("Global Privacy Control", t)
        self.assertIn("Last updated: December 19, 2026", t)
        self.assertIn("You can reply STOP at any time to stop receiving texts, or HELP for help.", t)
        self.assertIn("We do not sell or share your SMS opt-in data or personal information with third parties for marketing purposes.", t)


class TestPreferencias(unittest.TestCase):
    """Cookie Preferences y coherencia entre la política y el código."""
    setUpClass = classmethod(TestSalida.setUpClass.__func__)
    tearDownClass = classmethod(TestSalida.tearDownClass.__func__)

    def test_boton_y_dialogo_en_todas_las_paginas(self):
        for n, t in self.paginas.items():
            self.assertEqual(t.count('id="gl-cookies-b"'), 1, n)
            self.assertIn('<button type="button" class="link-btn" id="gl-cookies-b" hidden>Cookie Preferences</button>', t, n)
            self.assertEqual(t.count('<dialog id="gl-cookies"'), 1, n)

    def test_controlador_desactiva_borra_y_recuerda(self):
        head = self.paginas["index.html"].split("</head>")[0]
        for fragmento in ["K='gl-analytics'", "localStorage.getItem(K)", "guardar('denied')", "guardar('granted')",
                          "window['ga-disable-'+ID]=true", "analytics_storage:'denied'", "/^(_ga|_gid|_gat)/",
                          "expires=Thu, 01 Jan 1970 00:00:00 GMT", "pref==='denied'"]:
            self.assertIn(fragmento, head, fragmento)

    def test_lista_explicita_de_parametros_y_filtros(self):
        head = self.paginas["index.html"].split("</head>")[0]
        self.assertIn("P=['utm_source','utm_medium','utm_campaign','utm_term','utm_content']", head)
        self.assertIn("T=['gclid','gbraid','wbraid']", head)
        self.assertIn("/^[A-Za-z0-9_-]{10,200}$/", head)
        self.assertIn("'/redacted/'", head)

    def test_eventos_y_lead_respetan_la_preferencia(self):
        self.assertIn("if(A&&!A.activa)return;", self.paginas["index.html"])
        self.assertIn('(!window.glAnalitica||window.glAnalitica.activa)', self.paginas["get-an-estimate/index.html"])

    def test_politica_coincide_con_la_implementacion(self):
        t = self.paginas["privacy-policy/index.html"]
        for frase in ['"Cookie Preferences" link at the bottom of every page',
                      "cookies whose names begin with _ga, _gid or _gat",
                      "saved in your browser&#x27;s local storage" if "&#x27;" in t else "saved in your browser's local storage",
                      "Google Analytics is on by default",
                      "analytics stay off and cannot be turned on from Cookie Preferences",
                      "We only keep standard campaign tags, such as utm_source"]:
            self.assertIn(frase, t, frase)


class TestVistaPrevia(unittest.TestCase):
    def test_vista_previa_no_carga_ga4(self):
        tmp = tempfile.mkdtemp()
        try:
            registro, meta, informe = construir(CONTENIDO)
            escribir_sitio(os.path.join(tmp, "vista"), registro, PAGINA_404, meta, vista=True)
            for raiz, _, archivos in os.walk(os.path.join(tmp, "vista")):
                for n in archivos:
                    if n.endswith(".html"):
                        with open(os.path.join(raiz, n), encoding="utf-8") as f:
                            t = f.read()
                            self.assertNotIn("googletagmanager", t, n)
                            self.assertNotIn("gl-cookies", t, n)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
