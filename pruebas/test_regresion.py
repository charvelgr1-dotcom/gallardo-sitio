"""Regresión: solo cambian las páginas autorizadas en las fases en revisión.

Cada fase que modifica una página la agrega a PAGINAS_AUTORIZADAS. Todo lo demás de docs/ debe ser idéntico
a main, y estilo.css solo puede crecer (reglas agregadas al final). Requiere git con origin/main; si no está
disponible (checkout superficial), las pruebas se omiten.
"""
import os
import subprocess
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAGINAS_AUTORIZADAS = {
    "docs/lawn-mowing/index.html": "Fase 3.4.3-A",
    "docs/property-cleanup/index.html": "Fase 3.4.3-B",
    "docs/landscaping/index.html": "Fase 3.4.3-C",
    "docs/fence-solution/index.html": "Fase 3.4.3-D",
}
SIEMPRE_PERMITIDOS = {"docs/estilo.css", "docs/sitemap.xml"}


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
        extra = cambiados - set(PAGINAS_AUTORIZADAS) - SIEMPRE_PERMITIDOS
        self.assertEqual(extra, set(), "páginas modificadas sin autorización")

    def test_estilo_solo_agrega_reglas(self):
        antes = _git("show", f"{self.base}:docs/estilo.css")
        with open(os.path.join(RAIZ, "docs", "estilo.css"), encoding="utf-8") as f:
            ahora = f.read()
        self.assertTrue(ahora.startswith(antes.rstrip("\n")), "se modificó una regla existente de estilo.css")


if __name__ == "__main__":
    unittest.main()
