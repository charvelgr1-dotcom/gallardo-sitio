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
      "wilmington-de/": "Lawn Care &amp; Fence Services in Wilmington, DE", "west-chester-pa/": "Landscaping &amp; Lawn Care in West Chester, PA",
      "oxford-pa/": "Fencing, Landscaping &amp; Lawn Care in Oxford, PA",
      "chadds-ford-pa/": "Landscaping &amp; Garden Beds in Chadds Ford, PA",
      "west-grove-pa/": "Lawn Care &amp; Landscaping in West Grove, PA",
      "landenberg-pa/": "Lawn Mowing &amp; Yard Work in Landenberg, PA",
      "kennett-square-pa/": "Landscaping &amp; Fence Services in Kennett Square, PA",
      "hockessin-de/": "Landscaping &amp; Lawn Care in Hockessin, DE",
      "greenville-de/": "Landscaping &amp; Property Care in Greenville, DE",
      "bear-de/": "Fence Installation &amp; Lawn Care in Bear, DE",
      "elsmere-de/": "Patios, Lawn Care &amp; Fences in Elsmere, DE"}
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
            self.assertEqual(len(set(valores)), len(H1))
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
        # Las ciudades hablan de todos los servicios: su botón va a la forma general.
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
        """Cada foto en una sola ciudad: 24 aprobadas el 23/12/2026 y 40 de las nueve ciudades nuevas."""
        permitidas = {"newark-de/": "204 003 078 247 163 121 055 087 192 127 038", "wilmington-de/": "117 094 024 212 034 035 080 198",
                      "west-chester-pa/": "149 160 136 054 221",
                      "oxford-pa/": "187 118 196 159 217 123",
                      "chadds-ford-pa/": "246 245 108 177 166",
                      "west-grove-pa/": "133 130 020 025 021",
                      "landenberg-pa/": "057 202 134 033 045",
                      "kennett-square-pa/": "248 222 026 023",
                      "hockessin-de/": "225 249 164 019 002",
                      "greenville-de/": "131 135 006 018",
                      "bear-de/": "215 122 154",
                      "elsmere-de/": "243 027 037"}
        self.assertEqual(len(set(" ".join(permitidas.values()).split())), len(" ".join(permitidas.values()).split()))
        for c, ids in permitidas.items():
            h = principal(self.p[c])
            self.assertEqual(set(re.findall(r"trabajos/gl-(\d+)-", h)), set(ids.split()), c)
            self.assertRegex(h, rf'class="h-foto-i" src="/img/trabajos/gl-{ids[:3]}-')
            for alt in re.findall(r'<img[^>]+trabajos/[^>]+alt="([^"]*)"', h):
                self.assertGreater(len(alt), 15)
        archivos = os.listdir(os.path.join(RAIZ, "docs", "img", "trabajos"))
        self.assertEqual(len({a[:6] for a in archivos}), 78)  # 30/12/2026: 031, 074 y 105 en páginas de servicio
        self.assertFalse([a for a in archivos if a[:6] in ("gl-128", "gl-143", "gl-171", "gl-205")])  # apartadas
        for a in archivos:  # sin metadatos (ubicación, cámara)
            with open(os.path.join(RAIZ, "docs", "img", "trabajos", a), "rb") as f:
                b = f.read()
            self.assertFalse(b"EXIF" in b[:64] or b"XMP " in b[-4096:], a)

    def test_cada_ciudad_muestra_servicios_y_proyectos(self):
        # (proyectos, hechos en la ciudad, hechos cerca). Sin ubicación confirmada no se dice que fue en la ciudad.
        for c, lugar, n, en, cerca in (("newark-de/", "Newark, DE", 5, 5, 0), ("wilmington-de/", "Wilmington, DE", 5, 5, 0), ("west-chester-pa/", "West Chester, PA", 4, 4, 0),
                                       ("oxford-pa/", "Oxford, PA", 3, 3, 0), ("chadds-ford-pa/", "Chadds Ford, PA", 4, 4, 0), ("bear-de/", "Bear, DE", 2, 1, 1), ("elsmere-de/", "Elsmere, DE", 3, 0, 1),
                                       ("west-grove-pa/", "West Grove, PA", 4, 0, 0), ("landenberg-pa/", "Landenberg, PA", 4, 0, 0), ("kennett-square-pa/", "Kennett Square, PA", 4, 0, 0),
                                       ("hockessin-de/", "Hockessin, DE", 3, 0, 0), ("greenville-de/", "Greenville, DE", 4, 0, 0)):
            h = principal(self.p[c])
            self.assertEqual(re.findall(r'<a class="card serv" href="([^"]+)"', h),
                             ["/lawn-mowing/", "/landscaping/", "/hardscaping/", "/aeration-overseeding/", "/fence-solution/", "/property-cleanup/"], c)
            self.assertNotIn("snow", h.lower())  # nieve: solo clientes comerciales y recurrentes
            self.assertIn("mascota-home-480.webp", h)
            self.assertEqual(h.count('<article class="proy-z">'), n)
            self.assertEqual(h.count(f"This project was done in {lugar}."), en)
            self.assertEqual(h.count(f"This project was done near {lugar}."), cerca)
            self.assertEqual(h.count("This project was done"), en + cerca)
            if not en + cerca:
                self.assertRegex(h, r"other jobs in our service area|another job in our service area")
            self.assertEqual(h.count('<dialog class="luz"'), 1)

    def test_pueblos_vecinos(self):
        """Cada ciudad nombra 3 o 4 vecinos sin página propia, en una frase; ningún vecino se repite en otra ciudad."""
        with open(os.path.join(RAIZ, "contenido", "zonas.json"), encoding="utf-8") as f:
            con_pagina = {c["nombre"] for c in json.load(f)["comunidades"] if c.get("pagina")}
        vecinos = {"newark-de": "Glasgow|Christiana|Brookside", "wilmington-de": "Claymont|Talleyville|Edgemoor", "west-chester-pa": "Exton|Downingtown|Malvern|West Goshen",
                   "oxford-pa": "Nottingham|Lincoln University|Cochranville", "chadds-ford-pa": "Birmingham Township|Pennsbury Township|Pocopson", "west-grove-pa": "Avondale|Jennersville|Kelton",
                   "landenberg-pa": "Kemblesville|Strickersville|New London", "kennett-square-pa": "Toughkenamon|Unionville|Longwood", "hockessin-de": "Pike Creek|North Star|Yorklyn",
                   "greenville-de": "Centreville|Montchanin|Westover Hills", "bear-de": "New Castle|Delaware City|Middletown", "elsmere-de": "Newport|Stanton|Marshallton"}
        todos = [v for x in vecinos.values() for v in x.split("|")]
        self.assertEqual(len(todos), len(set(todos)))
        self.assertEqual(set(todos) & con_pagina, set())
        for c, x in vecinos.items():
            sec = re.search(r'<section class="s vecinas">.*?</section>', self.p[c + "/"], re.S).group(0)
            for v in x.split("|"):
                self.assertIn(v, sec)

    def test_imagen_de_la_camioneta(self):
        h = self.p[""]
        self.assertRegex(h, r'class="masc cam"[^>]+width="800" height="406" fetchpriority="high"')
        for c in CIUDADES:
            self.assertNotIn("camioneta", self.p[c])
        for h in self.p.values():
            self.assertNotIn("mascota-gracias", h)


if __name__ == "__main__":
    unittest.main()
