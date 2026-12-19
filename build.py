"""Punto de entrada del generador del sitio. Ver ARQUITECTURA.md.

Uso:
  python3 build.py          # escribe docs/ (la versión publicada)
  python3 build.py vista    # escribe vista-previa/ (abre index.html sin servidor)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sitio.config import RAIZ  # noqa: E402
from sitio.paginas import PAGINA_404, REGISTRO  # noqa: E402
from sitio.salida import escribir_sitio  # noqa: E402

if __name__ == "__main__":
    VISTA = "vista" in sys.argv
    salida = os.path.join(RAIZ, "vista-previa" if VISTA else "docs")
    n = escribir_sitio(salida, REGISTRO, PAGINA_404, vista=VISTA)
    print("ok", n, "páginas")
