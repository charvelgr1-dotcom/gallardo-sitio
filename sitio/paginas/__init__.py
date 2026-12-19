"""Registro de páginas públicas. El orden define el orden del sitemap."""
from collections import OrderedDict

from . import inicio, servicios, proyectos, sistema, legal

REGISTRO = OrderedDict()
for _modulo in (inicio, servicios, proyectos, sistema, legal):
    REGISTRO.update(_modulo.PAGINAS)

PAGINA_404 = sistema.PAGINA_404
