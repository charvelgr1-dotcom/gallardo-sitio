"""Regresión: solo cambian las páginas autorizadas en las fases en revisión.

Cada fase que modifica una página la agrega a PAGINAS_AUTORIZADAS. Todo lo demás de docs/ debe ser idéntico
a main, y estilo.css solo puede crecer (reglas agregadas al final). Requiere git con origin/main; si no está
disponible (checkout superficial), las pruebas se omiten.
"""
import os
import subprocess
import unittest
from util_cobertura import RUTAS as ZONAS_37, sin_cobertura  # Fase 3.7

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAGINAS_AUTORIZADAS = {
    "docs/lawn-mowing/index.html": "Fase 3.4.3-A",
    "docs/property-cleanup/index.html": "Fase 3.4.3-B",
    "docs/landscaping/index.html": "Fase 3.4.3-C",
    "docs/fence-solution/index.html": "Fase 3.4.3-D",
    "docs/hardscaping/index.html": "Fase 3.4.6 (página nueva)",
    "docs/snow-removal/index.html": "Fase 3.4.7 (página corta nueva)",
    "docs/lawn-care/index.html": "Fase 3.4.8 (página nueva)",
    "docs/aeration-overseeding/index.html": "Fase 3.4.8 (página nueva)",
    "docs/hardscaping/index.html": "Fase 3.4.8 (menú All Services)",
    "docs/index.html": "Fase 3.4.6 (la tarjeta Hardscaping de la portada lleva a /hardscaping/)",
}
PAGINAS_AUTORIZADAS.update({f"docs/get-an-estimate/{x}index.html": "Fase 3.5.0 (estimado por división)" for x in ("", "landscaping/", "lawn-care/", "hardscaping/", "fencing/")})
PAGINAS_AUTORIZADAS["docs/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting/index.html"] = "Fase 3.5.0 (el botón lleva a la forma de Lawn Care)"
PAGINAS_AUTORIZADAS["docs/thank-you/index.html"] = "Fase 3.5.1 (mascota en la página de gracias)"
PAGINAS_AUTORIZADAS.update({f"docs/service-areas/{x}index.html": "Fase 3.7 (páginas nuevas)" for x in ("", "newark-de/", "wilmington-de/", "west-chester-pa/", "oxford-pa/", "chadds-ford-pa/", "west-grove-pa/", "landenberg-pa/", "kennett-square-pa/", "hockessin-de/", "greenville-de/", "bear-de/", "elsmere-de/")})
PAGINAS_AUTORIZADAS["docs/our-work/index.html"] = "Fase 3.8 (galería de trabajos)"
SIEMPRE_PERMITIDOS = {"docs/img/compartir.png", "docs/img/compartir-2027.png", "docs/img/podadora-equipo-galeria.webp", "docs/img/podadora-equipo.webp", "docs/img/podadora-equipo-800.webp", "docs/estilo.css", "docs/sitemap.xml"}
# Fase 3.4.5: divisiones Fencing y Lawn Care (sus páginas ya están autorizadas arriba) y sus recursos en docs/img/div/.
# En las demás páginas solo puede cambiar la medición (scripts) y el ancla id="services" de la portada.
PREFIJOS_PERMITIDOS = ("docs/img/div/", "docs/img/mascota-hardscaping-", "docs/img/mascota-snow-removal-", "docs/img/mascota-lawn-care-", "docs/img/mascota-lawn-trimming", "docs/img/mascota-estimate", "docs/img/mascota-gracias", "docs/img/camioneta-gallardo", "docs/img/trabajos/")  # Fase 3.4.6: tamaños de la mascota


def _git(*args):
    return subprocess.run(["git", "-C", RAIZ, *args], capture_output=True, text=True, check=True).stdout


def _base():
    return _git("merge-base", "HEAD", "origin/main").strip()


class Regresion(unittest.TestCase):
    def setUp(self):
        try:
            self.base = _base()
        except (subprocess.CalledProcessError, FileNotFoundError):
            self.skipTest("sin historial de git para comparar")

    def test_solo_cambian_paginas_autorizadas(self):
        cambiados = set(_git("diff", "--name-only", self.base, "--", "docs").split())
        extra = {c for c in cambiados - set(PAGINAS_AUTORIZADAS) - SIEMPRE_PERMITIDOS if not c.startswith(PREFIJOS_PERMITIDOS)}
        import re
        for c in sorted(extra):
            if not c.endswith(".html"):
                continue
            antes = _git("show", f"{self.base}:{c}")
            with open(os.path.join(RAIZ, c), encoding="utf-8") as f:
                ahora = f.read()
            limpio = lambda t: re.sub(r"<script>.*?</script>", "", t, flags=re.S).replace(' id="services"', "", 1).replace(
                '<li><a href="/hardscaping/">Hardscaping</a></li>', "", 1).replace('<a href="/hardscaping/">Hardscaping</a>', "", 1)  # menú y pie, Fase 3.4.6
            _l = limpio
            limpio = lambda t: _l(t).replace('<a href="/lawn-mowing/">Lawn Mowing</a>', '<a href="/lawn-care/">Lawn Care</a>', 2)  # menú y pie, Fase 3.4.8
            sin_casa = lambda t: re.sub(r'\n  <a class="casita".*?</a>', "", limpio(t), flags=re.S)  # casita junto al logo, Fase 3.5.0
            self.assertEqual(sin_cobertura(sin_casa(antes)), sin_cobertura(sin_casa(ahora)), f"{c}: solo puede cambiar la medición")
        extra = {c for c in extra if not c.endswith(".html")}
        self.assertEqual(extra, set(), "archivos modificados sin autorización")

    def test_estilo_solo_agrega_reglas(self):
        antes = _git("show", f"{self.base}:docs/estilo.css")
        with open(os.path.join(RAIZ, "docs", "estilo.css"), encoding="utf-8") as f:
            ahora = f.read()
        self.assertTrue(ahora.startswith(antes.rstrip("\n")), "se modificó una regla existente de estilo.css")


if __name__ == "__main__":
    unittest.main()
