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
        forma = {"/lawn-care/": "lawn-care", "/landscaping/": "landscaping", "/fence-solution/": "fencing", "/hardscaping/": "hardscaping"}
        for k, h in self.p.items():
            for tarjeta in re.findall(r'<div class="card nec">.*?</a></div>', h, re.S):
                enlaces = re.findall(r'href="([^"]+)"', tarjeta)
                for servicio, f in forma.items():
                    if servicio in enlaces and enlaces[-1] != "/get-an-estimate/":
                        self.assertEqual(enlaces[-1], f"/get-an-estimate/{f}/", k)
        # Las tres ciudades hablan de todos los servicios: su botón va a la forma general.
        for c in CIUDADES:
            self.assertEqual(set(re.findall(r'href="(/get-an-estimate/[^"]*)"', principal(self.p[c]))), {"/get-an-estimate/"})

    def test_texto_propio_por_ciudad(self):
        t = {k: set(x for x in re.findall(r"<(?:p|li|h2|h3|summary)>([^<]{40,})</", principal(self.p[k])) if not x.startswith("“")) for k in CIUDADES}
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

    def test_navegacion(self):
        self.assertIn('<a class="za" href="/service-areas/">Service Areas</a>', leer("index.html"))
        self.assertIn('<li><a href="/service-areas/">Service Areas</a></li>', leer("index.html"))
        for d in ("lawn-care", "fence-solution", "hardscaping"):
            h = leer(f"{d}/index.html")
            self.assertIn('<p class="dv-volver"><a href="/service-areas/">Service Areas</a></p>', h)
            self.assertIn('href="/service-areas/wilmington-de/"', h)
        for c in CIUDADES:
            self.assertGreaterEqual(principal(self.p[c]).count('href="/service-areas/"'), 2)

    def test_fotos_autorizadas_por_ciudad(self):
        """24 fotos aprobadas por el propietario (23/12/2026), cada una solo en su ciudad."""
        permitidas = {"newark-de/": "204 003 078 247 163 121 055 087 192 127 038", "wilmington-de/": "117 094 024 212 034 035 080 198",
                      "west-chester-pa/": "149 160 136 054 221"}
        for c, ids in permitidas.items():
            h = principal(self.p[c])
            self.assertEqual(set(re.findall(r"trabajos/gl-(\d+)-", h)), set(ids.split()), c)
            self.assertRegex(h, rf'class="h-foto-i" src="/img/trabajos/gl-{ids[:3]}-')
            for alt in re.findall(r'<img[^>]+trabajos/[^>]+alt="([^"]*)"', h):
                self.assertGreater(len(alt), 15)
        archivos = os.listdir(os.path.join(RAIZ, "docs", "img", "trabajos"))
        self.assertEqual(len({a[:6] for a in archivos}), 24)
        self.assertFalse([a for a in archivos if a[:6] in ("gl-105", "gl-031")])  # apartadas
        for a in archivos:  # sin metadatos (ubicación, cámara)
            with open(os.path.join(RAIZ, "docs", "img", "trabajos", a), "rb") as f:
                b = f.read()
            self.assertFalse(b"EXIF" in b[:64] or b"XMP " in b[-4096:], a)

    def test_cada_ciudad_muestra_servicios_y_proyectos(self):
        for c, lugar, n in (("newark-de/", "Newark, DE", 5), ("wilmington-de/", "Wilmington, DE", 5), ("west-chester-pa/", "West Chester, PA", 4)):
            h = principal(self.p[c])
            self.assertEqual(re.findall(r'<a class="card serv" href="([^"]+)"', h),
                             ["/lawn-mowing/", "/landscaping/", "/hardscaping/", "/aeration-overseeding/", "/fence-solution/", "/property-cleanup/"], c)
            self.assertNotIn("snow", h.lower())  # nieve: solo clientes comerciales y recurrentes
            self.assertIn("mascota-home-480.webp", h)
            self.assertEqual(h.count('<article class="proy-z">'), n)
            self.assertEqual(h.count(f"This project was done in {lugar}."), n)
            self.assertEqual(h.count('<dialog class="luz"'), 1)

    def test_imagen_de_la_camioneta(self):
        h = self.p[""]
        self.assertRegex(h, r'class="masc cam"[^>]+width="800" height="406" fetchpriority="high"')
        for c in CIUDADES:
            self.assertNotIn("camioneta", self.p[c])
        for h in self.p.values():
            self.assertNotIn("mascota-gracias", h)


if __name__ == "__main__":
    unittest.main()
