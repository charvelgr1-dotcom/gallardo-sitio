"""Fase 3.7: Service Areas y páginas de Newark, Wilmington y West Chester."""
import json
import os
import re
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from sitio.privacidad import revisar_texto  # noqa: E402

H1 = {"": "Where We Work in Pennsylvania and Delaware", "newark-de/": "Lawn Mowing &amp; Landscaping in Newark, DE",
      "wilmington-de/": "Lawn Care &amp; Fence Services in Wilmington, DE", "west-chester-pa/": "Landscaping &amp; Lawn Care in West Chester, PA"}
CIUDADES = [k for k in H1 if k]
SITIO = "https://www.gallardolandscape.com"


def leer(r):
    with open(os.path.join(RAIZ, "docs", r), encoding="utf-8") as f:
        return f.read()


def principal(h):
    return re.search(r"<main>(.*)</main>", h, re.S).group(1)


class Cobertura(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = {k: leer(f"service-areas/{k}index.html") for k in H1}

    def test_h1_titulo_y_descripcion_unicos(self):
        for k, h1 in H1.items():
            self.assertEqual(re.findall(r"<h1>(.*?)</h1>", self.p[k]), [h1])
        for patron in (r"<title>(.*?)</title>", r'<meta name="description" content="(.*?)"'):
            valores = [re.search(patron, h).group(1) for h in self.p.values()]
            self.assertEqual(len(set(valores)), 4)
        for h in self.p.values():
            self.assertLessEqual(len(re.search(r'<meta name="description" content="(.*?)"', h).group(1).replace("&#x27;", "'")), 165)

    def test_canonical_y_sitemap(self):
        mapa = leer("sitemap.xml")
        for k, h in self.p.items():
            u = f"{SITIO}/service-areas/{k}"
            self.assertIn(f'<link rel="canonical" href="{u}">', h)
            self.assertIn(f"<loc>{u}</loc>", mapa)

    def test_una_sola_empresa_y_migas(self):
        for k, h in self.p.items():
            ld = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)]
            self.assertEqual([x["@type"] for x in ld], ["BreadcrumbList"])  # sin sucursales ni negocios por ciudad
            self.assertEqual([i["item"] for i in ld[0]["itemListElement"]],
                             [SITIO + "/", SITIO + "/service-areas/"] + ([f"{SITIO}/service-areas/{k}"] if k else []))

    def test_privacidad(self):
        for h in self.p.values():
            self.assertEqual(revisar_texto(h), [])
            self.assertIsNone(re.search(r"-7[56]\.\d{3}|39\.\d{3}", h), "coordenadas en la página")
            self.assertNotIn("geolocation", h)

    def test_mapa_equivale_a_la_lista_y_no_carga_terceros(self):
        h = principal(self.p[""])
        pines = re.findall(r'<a class="pin" href="([^"]+)"', h)
        lista = re.findall(r'<a class="ciudad"[^>]* href="([^"]+)"', h)
        self.assertEqual(set(pines), {f"/service-areas/{c}" for c in CIUDADES})
        self.assertEqual(sorted(pines), sorted(lista))
        self.assertEqual(re.findall(r'<(?:script|iframe|img)[^>]+src="https?:', h), [])
        self.assertIn("U.S. Census Bureau", h)
        self.assertIn("GeoNames", h)
        self.assertIn("They don't mark the limits of our service", h.replace("&#x27;", "'"))
        de, pa = h.index("<h3>Delaware</h3>"), h.index("<h3>Pennsylvania</h3>")
        self.assertTrue(de < h.index("Newark, DE</b>") < h.index("Wilmington, DE</b>") < pa < h.index("West Chester, PA</b>"))

    def test_destinos(self):
        """Fase 3.7 (navegación local): las tarjetas de servicio llevan a las divisiones; los botones de estimado, a la forma."""
        divisiones = ["/lawn-care/", "/landscaping/", "/fence-solution/", "/hardscaping/"]
        for k in CIUDADES:
            h = principal(self.p[k])
            tarjetas = re.findall(r'<a class="dz dz-[a-z-]+" href="([^"]+)" data-division-click="[a-z-]+">(.*?)</a></li>', h, re.S)
            self.assertEqual([x[0] for x in tarjetas], divisiones, k)          # siempre las cuatro y en el mismo orden
            for _, dentro in tarjetas:
                self.assertIn("Explore Services", dentro)
                self.assertNotIn("<a ", dentro)                                   # toda la tarjeta es un solo enlace
            self.assertNotIn('target="_blank"', h)
            self.assertNotIn("mascota", h.split('dz-sec"')[1].split("</section>")[0])  # sin mascotas en las tarjetas
            for tarjeta in re.findall(r'<div class="card nec">.*?</div>', h, re.S):  # sin botones de forma dentro de las tarjetas
                self.assertNotIn("/get-an-estimate/", tarjeta)
        # Botón independiente de estimado. Wilmington: la general no ofrece cercas; el botón principal va a la forma de Fencing.
        self.assertIn('href="/get-an-estimate/fencing/">Get a Fence Estimate', self.p["wilmington-de/"])
        for k in ("newark-de/", "west-chester-pa/"):
            self.assertIn('<a class="btn" href="/get-an-estimate/">Get an Estimate</a>', self.p[k])

    def test_texto_propio_por_ciudad(self):
        t = {k: set(x for x in re.findall(r"<(?:p|li|h2|h3|summary)>([^<]{40,})</", principal(self.p[k]))) for k in CIUDADES}
        for a in CIUDADES:
            for b in CIUDADES:
                if a < b:
                    self.assertEqual(t[a] & t[b], set(), f"{a} y {b} repiten texto")

    def test_sin_afirmaciones_no_confirmadas(self):
        for k, h in self.p.items():
            m = re.sub(r"<[^>]+>", " ", principal(h)).lower()
            for x in ("our office", "branch", "same-day", "landenberg project", "fertiliz", "weed control", "warranty", "$"):
                if x == "branch":
                    self.assertIsNone(re.search(r"\bbranch\b", m), k)
                else:
                    self.assertNotIn(x, m, k)
            self.assertNotRegex(m, r"\b(?:de|pa)\s+\d{5}\b")
        # West Chester: Hardscaping solo aparece como tarjeta de división, sin afirmar proyectos locales en el texto.
        wc = principal(self.p["west-chester-pa/"])
        self.assertEqual(wc.count('href="/hardscaping/"'), 1)

    def test_navegacion(self):
        self.assertIn('<a class="za" href="/service-areas/">Service Areas</a>', leer("index.html"))
        self.assertIn('<li><a href="/service-areas/">Service Areas</a></li>', leer("index.html"))
        for d in ("lawn-care", "fence-solution", "hardscaping"):
            h = leer(f"{d}/index.html")
            self.assertIn('<p class="dv-volver"><a href="/service-areas/">Service Areas</a></p>', h)
            self.assertIn('href="/service-areas/wilmington-de/"', h)
        for c in CIUDADES:
            self.assertGreaterEqual(principal(self.p[c]).count('href="/service-areas/"'), 2)

    def test_imagen_de_la_camioneta(self):
        h = self.p[""]
        self.assertRegex(h, r'class="masc cam"[^>]+width="800" height="406" fetchpriority="high"')
        for c in CIUDADES:
            self.assertNotIn("camioneta", self.p[c])
        for h in self.p.values():
            self.assertNotIn("mascota-gracias", h)


if __name__ == "__main__":
    unittest.main()
