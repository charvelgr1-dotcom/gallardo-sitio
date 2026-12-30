"""Fase 3.8: Our Work, la galería central de trabajos."""
import json
import os
import re
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from sitio.privacidad import revisar_texto  # noqa: E402


def leer(*r):
    with open(os.path.join(RAIZ, *r), encoding="utf-8") as f:
        return f.read()


class OurWork(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h = leer("docs", "our-work", "index.html")
        cls.g = json.loads(leer("contenido", "galeria.json"))
        cls.zonas = {c["id"]: c for c in json.loads(leer("contenido", "zonas.json"))["comunidades"]}
        cls.tarjetas = re.findall(r'<article class="ow-c" id="[a-z-]+-\d\d" data-s="([a-z-]+)"(?: data-t)?>(.*?)</article>', cls.h, re.S)

    def test_todos_los_trabajos_en_el_html(self):
        self.assertEqual(len(self.tarjetas), len([p for p in self.g["proyectos"] if p["aprobada"]]))
        self.assertEqual(self.h.count("<h1>"), 1)
        self.assertIn('<link rel="canonical" href="https://www.gallardolandscape.com/our-work/">', self.h)
        self.assertIn("https://www.gallardolandscape.com/our-work/</loc>", leer("docs", "sitemap.xml"))

    def test_filtros_del_plan_y_sin_categorias_vacias(self):
        self.assertEqual(re.findall(r'<button type="button" value="[a-z-]+" aria-pressed="\w+">([^<]+)</button>', self.h),
                         ["All Projects", "Lawn Care", "Landscaping", "Fencing", "Hardscaping", "Property Cleanup", "Transformations"])
        for s in self.g["servicios"]:
            self.assertGreaterEqual(sum(1 for x, _ in self.tarjetas if x == s["id"]), 4, s["id"])

    def test_primeros_seis_y_portada(self):
        self.assertEqual([p["titulo"] for p in self.g["proyectos"]][:6], ["Flagstone patio with a fire pit", "Double driveway gate", "Front bed with fresh mulch",
                                                                             "New backyard sod", "White vinyl privacy fence", "Stepping stone walkway"])
        portada = re.search(r'class="h-foto-i" src="/img/trabajos/(gl-\d+)-', self.h).group(1)
        self.assertNotIn(portada, [f["id"] for p in self.g["proyectos"][:12] for f in p["fotos"]])

    def test_transformaciones(self):
        dobles = [p for p in self.g["proyectos"] if len(p["fotos"]) == 2]
        self.assertEqual(len(dobles), 9)
        self.assertEqual(len(re.findall(r'<article class="ow-c" id="[a-z-]+-\d\d" data-s="[a-z-]+" data-t>', self.h)), 9)
        for p in dobles:
            self.assertIn(tuple(f["etiqueta"] for f in p["fotos"]), {("Before", "After"), ("In Progress", "Finished")}, p["titulo"])

    def test_foto_representativa_aclarada(self):
        t = next(t for _, t in self.tarjetas if "Weekly mowing in Landenberg" in t)
        self.assertIn("Photo shows our crew at work, not this property.", t)
        self.assertIn('class="arriba"', t)

    def test_formulario_por_servicio(self):
        destino = {s["id"]: s["estimado"] for s in self.g["servicios"]}
        for s, t in self.tarjetas:
            self.assertEqual(re.findall(r'href="(/get-an-estimate/[^"#]*)#project=[a-z0-9-]+"', t), [destino[s]])

    def test_ciudad_solo_si_esta_confirmada(self):
        """La ciudad de la galería coincide con la página de esa ciudad; las demás fotos van sin lugar."""
        lugar = {}
        for c in (x for x in os.listdir(os.path.join(RAIZ, "contenido", "ciudades")) if x.endswith(".json")):
            for s in (x for x in json.loads(leer("contenido", "ciudades", c))["secciones"] if x["tipo"] in ("proyectos_zona", "galeria_zona")):
                for p in s.get("proyectos", []):
                    for f in p["fotos"]:
                        lugar[f["id"]] = (c[:-5] if p.get("lugar") else None, " near " in p.get("lugar", ""))
                for g in s.get("grupos", []):
                    for f in g["fotos"]:
                        lugar[f["id"]] = (c[:-5], False)
        for p in self.g["proyectos"]:
            for f in p["fotos"]:
                if f["id"] in lugar:
                    self.assertEqual((p.get("ciudad"), p.get("cerca", False)), lugar[f["id"]], p["titulo"])
                elif f["id"].startswith("gl-") and f["id"] != "gl-194":  # Middletown, confirmada por el propietario
                    self.assertIsNone(p.get("ciudad"), p["titulo"])

    def test_privacidad_y_textos(self):
        self.assertEqual(revisar_texto(self.h), [])
        m = re.sub(r"<[^>]+>", " ", re.search(r"<main>(.*)</main>", self.h, re.S).group(1)).lower()
        for x in ("$", "warranty", "fertiliz", "snow", "deck construction"):
            self.assertNotIn(x, m)
        titulos = [p["titulo"] for p in self.g["proyectos"]]
        self.assertEqual(len(titulos), len(set(titulos)))
        for alt in re.findall(r'data-t="[^"]*"><img[^>]+alt="([^"]*)"', self.h):
            self.assertGreater(len(alt), 15)

    def test_enlaces_del_sitio(self):
        self.assertIn('href="/our-work/">Our Work</a>', leer("docs", "index.html"))
        self.assertIn('href="/our-work/">See all our projects</a>', leer("docs", "index.html"))
        self.assertIn('href="/our-work/">See our work</a>', leer("docs", "thank-you", "index.html"))
        self.assertIn("/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting/", self.h)


if __name__ == "__main__":
    unittest.main()
