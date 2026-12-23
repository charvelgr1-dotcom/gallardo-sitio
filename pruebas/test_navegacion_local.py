"""Fase 3.7 (navegación local): trabajos locales, cuatro divisiones, ciudad de origen y fotos solo en vista previa."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections import Counter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
CIUDADES = {"newark-de": 13, "wilmington-de": 8, "west-chester-pa": 5}


def leer(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return f.read()


class Catalogo(unittest.TestCase):
    def setUp(self):
        self.c = json.loads(leer(RAIZ, "contenido", "trabajos-locales.json"))

    def test_ciudades_confirmadas(self):
        n = Counter(f["ciudad"] for f in self.c["fotos"])
        self.assertEqual(len(self.c["fotos"]), 31)
        self.assertEqual(dict(n), {**CIUDADES, "chadds-ford-pa": 3, "oxford-pa": 1, "bear-de": 1})

    def test_gl031_es_aireacion(self):
        f = next(f for f in self.c["fotos"] if f["id"] == "GL-031")
        self.assertEqual((f["servicio"], f["division"], f["ciudad"]), ("Lawn Aeration", "lawn-care", "newark-de"))
        self.assertNotIn("mow", (f["titulo"] + f["alt"]).lower())

    def test_ninguna_aprobada_y_proyectos_confirmados(self):
        self.assertTrue(all(f["aprobada"] is False for f in self.c["fotos"]))
        grupos = {p["id"]: sorted((p["comparacion"] or {}).get("fotos", []) + p["mas"]) for p in self.c["proyectos"]}
        self.assertEqual(grupos, {"under-deck-patio": ["GL-024", "GL-094", "GL-117", "GL-212"], "garden-cleanup": ["GL-034", "GL-035"],
                                  "backyard-sod": ["GL-136", "GL-160"], "newark-fence-gate": ["GL-163", "GL-247"],
                                  "newark-gardens": ["GL-078", "GL-204"]})
        ids = {f["id"]: f["ciudad"] for f in self.c["fotos"]}
        for p in self.c["proyectos"]:
            for i in (p["comparacion"] or {}).get("fotos", []) + p["mas"]:
                self.assertEqual(ids[i], p["ciudad"])

    def test_fotos_fuera_de_git(self):
        self.assertIn("privado/", leer(RAIZ, ".gitignore"))
        self.assertFalse(os.path.isdir(os.path.join(RAIZ, "fotos", "locales")), "no hay fotos locales autorizadas todavía")


class Produccion(unittest.TestCase):
    """docs/ nunca lleva fotos sin autorización ni el aviso de vista previa."""

    def test_sin_fotos_privadas(self):
        for raiz, _, archivos in os.walk(os.path.join(RAIZ, "docs")):
            self.assertNotIn("locales", os.path.relpath(raiz, os.path.join(RAIZ, "docs")).split(os.sep))
            for a in archivos:
                if a.endswith(".html"):
                    h = leer(raiz, a)
                    self.assertNotIn("img/locales/", h)
                    self.assertNotIn("Private preview", h)
                    self.assertNotIn("privado", h)

    def test_ciudades_sin_fotos_conservan_mascota(self):
        for c in CIUDADES:
            h = leer(RAIZ, "docs", "service-areas", c, "index.html")
            self.assertNotIn('id="our-work"', h)
            self.assertIn('class="masc"', h)
            self.assertIn("mascota-estimate-400.webp", h)  # perrito estimador en la llamada final

    def test_atribucion_una_vez_y_sin_datos_personales(self):
        for r in ("index.html", "service-areas/newark-de/index.html", "lawn-care/index.html", "get-an-estimate/lawn-care/index.html"):
            h = leer(RAIZ, "docs", r)
            self.assertEqual(h.count("var K='gl-origen'"), 1, r)
            s = re.search(r"<script>\(function\(\)\{var K='gl-origen'.*?</script>", h, re.S).group(0)
            for x in ("localStorage", "email", "phone", "name=", "location.search", "history.replaceState", "document.cookie"):
                self.assertNotIn(x, s, r)
        f = leer(RAIZ, "docs", "get-an-estimate", "lawn-care", "index.html")
        for k in ("origin_city", "origin_state", "landing_page", "origin_division", "selected_service", "conversion_page"):
            self.assertIn(k, f)
        self.assertIn('postMessage({crewday:"atribucion"', f)
        self.assertIn('"https://gallardo-crewday.netlify.app")', f)  # solo al origen de CrewDay

    def test_eventos_nuevos(self):
        h = leer(RAIZ, "docs", "service-areas", "newark-de", "index.html")
        self.assertIn('g("service_area_view",{service_area:', h)
        self.assertIn('g("division_click"', h)
        self.assertIn('Object.assign({link_location:l},O())', h)

    def test_imagenes_con_dimensiones_y_alt(self):
        for c in CIUDADES:
            for img in re.findall(r"<img [^>]+>", leer(RAIZ, "docs", "service-areas", c, "index.html")):
                self.assertRegex(img, r'width="\d+"', img)
                self.assertRegex(img, r'height="\d+"', img)
                self.assertIn("alt=", img)


@unittest.skipUnless(os.path.isdir(os.path.join(RAIZ, "privado", "fotos-v14")), "sin la carpeta privada de fotos")
class VistaPrevia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.out = os.path.join(cls.tmp, "vista")
        r = subprocess.run([sys.executable, "build.py", "vista", "--salida", cls.out], cwd=RAIZ, capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def pag(self, c):
        return leer(self.out, "service-areas", c, "index.html")

    def test_fotos_por_ciudad(self):
        catalogo = json.loads(leer(RAIZ, "contenido", "trabajos-locales.json"))
        from sitio import locales
        archivo = {locales.variantes(f)[0][0]: f["ciudad"] for f in catalogo["fotos"]}
        for c, n in CIUDADES.items():
            h = self.pag(c)
            gal = h.split('class="tl-grid tl-gal"')[1].split("</details>")[0]
            usados = set(re.findall(r'src="[^"]*img/locales/([^" ]+-480\.webp)"', gal))
            self.assertEqual(len(usados), n, c)
            self.assertEqual({archivo[u] for u in usados}, {c})  # ninguna foto de otra ciudad
            self.assertIn(f"See all {n} photos in", h)
            self.assertIn("Private preview", h)
            self.assertIn('class="foto-h"', h)  # foto real en el encabezado
            self.assertLess(h.index('id="our-work"'), h.index('class="s dz-sec"'))  # trabajos antes de las divisiones

    def test_parejas_y_destacados(self):
        w = self.pag("wilmington-de")
        p = w.split('data-proyecto="under-deck-patio"')[1].split("</figure>")[0]
        self.assertLess(p.index("Before"), p.index("After"))
        self.assertIn("+2 more photos in the gallery", p)
        self.assertIn("In progress", w.split('data-proyecto="garden-cleanup"')[1].split("</figure>")[0])
        n = self.pag("newark-de")
        self.assertIn("<b>Lawn Aeration</b><span>Lawn Care</span>", n)
        self.assertIn("stepping-stone-walkway", self.pag("west-chester-pa").split("<main>")[1].split("our-work")[0])  # GL-149 en el encabezado

    def test_solo_se_copian_fotos_de_la_carpeta_privada(self):
        self.assertTrue(os.path.isdir(os.path.join(self.out, "img", "locales")))
        self.assertIn("cz-grid", leer(self.out, "service-areas", "index.html"))  # tarjetas con foto en Service Areas
