"""Fase 3.5.0: Get an Estimate por división y casita junto al logo."""
import os
import re
import unittest

from sitio.estimados import ESTIMADOS
from sitio.negocio import FORMA

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def leer(ruta):
    with open(os.path.join(RAIZ, "docs", ruta.strip("/"), "index.html"), encoding="utf-8") as f:
        return f.read()


class Estimados(unittest.TestCase):
    def test_cada_pagina_abre_la_forma_de_su_division(self):
        self.assertEqual([x["slug"] for x in ESTIMADOS], ["landscaping", "lawn-care", "hardscaping", "fencing"])
        for x in ESTIMADOS:
            h = leer(x["ruta"])
            self.assertIn(f'<iframe id="forma" src="https://gallardo-crewday.netlify.app/solicitud/?c=gallardo-landscaping-{x["slug"]}"', h)
            self.assertEqual(h.count("<h1"), 1)
            self.assertIn('content="noindex', h)
            self.assertIn("mascota-estimate-480.webp", h)
            self.assertIn('<a href="/get-an-estimate/">Use our general form</a>', h)
            self.assertIn('division_name:"' + (x["slug"] if x["slug"] != "landscaping" else "gallardo-landscaping") + '"', h)
            if x["slug"] != "landscaping":
                self.assertIn(f'dv-{x["slug"]} ', h)
        with open(os.path.join(RAIZ, "docs", "sitemap.xml"), encoding="utf-8") as f:
            self.assertNotIn("get-an-estimate/", f.read().replace("/get-an-estimate/</loc>", ""))

    def test_los_botones_llevan_a_la_forma_de_su_division(self):
        for x in ESTIMADOS:
            for r in x["desde"]:
                h = leer(r)
                self.assertIn(f'href="{x["ruta"]}/"', h, r)
                self.assertNotIn('href="/get-an-estimate/"', h, r)
        for r in ("/", "/about-us", "/snow-removal"):  # sin división: la forma general
            h = leer(r)
            self.assertIn('href="/get-an-estimate/"', h)
            self.assertNotRegex(h, r'href="/get-an-estimate/[a-z]')
        self.assertIn(f'src="{FORMA}"', leer("/get-an-estimate"))

    def test_la_general_abre_la_forma_por_pasos_y_dice_de_donde_llego(self):
        """Fase 3.9: misma experiencia que las de división; el origen solo se manda desde la general."""
        h = leer("/get-an-estimate")
        self.assertIn('src="https://gallardo-crewday.netlify.app/solicitud/?c=gallardo-landscaping-general"', h)
        self.assertIn("<h1>Request an estimate</h1>", h)
        self.assertIn('crewday:"origen"', h)
        self.assertIn('"oxford-pa":"Oxford, PA"', h)
        for x in ESTIMADOS:
            self.assertIn("#project=", leer(x["ruta"]))  # en las de división solo se manda el trabajo que le gustó

    def test_cada_trabajo_llega_a_su_estimado(self):
        """Get a Similar Estimate: el id del enlace está en la página del estimado y en la galería (29 dic 2026)."""
        ligas = re.findall(r'href="(/get-an-estimate/[a-z-]+/)#project=([a-z0-9-]+)">Get a Similar Estimate', leer("/our-work"))
        self.assertGreaterEqual(len(ligas), 31)
        for ruta, k in ligas:
            self.assertIn(f'id="{k}"', leer("/our-work"))
            self.assertIn(f'"{k}":["', leer(ruta.rstrip("/")))

    def test_casita_en_todas_menos_la_portada(self):
        for carpeta, _, archivos in os.walk(os.path.join(RAIZ, "docs")):
            for a in archivos:
                if not a.endswith(".html"):
                    continue
                p = os.path.join(carpeta, a)
                with open(p, encoding="utf-8") as f:
                    h = f.read()
                n = len(re.findall(r'</a>\s*<a class="casita" href="/" [^>]*aria-label="Gallardo Landscaping home page"', h))
                self.assertEqual(n, 0 if p == os.path.join(RAIZ, "docs", "index.html") else 1, p)


if __name__ == "__main__":
    unittest.main()
