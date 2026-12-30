"""Fase 3.7: quita de una página los enlaces a las zonas de servicio, para comparar el resto con la versión anterior."""
import re

RUTAS = {"/service-areas/", "/service-areas/newark-de/", "/service-areas/wilmington-de/", "/service-areas/west-chester-pa/",
         "/service-areas/oxford-pa/", "/service-areas/chadds-ford-pa/", "/service-areas/west-grove-pa/", "/service-areas/landenberg-pa/", "/service-areas/kennett-square-pa/", "/service-areas/hockessin-de/", "/service-areas/greenville-de/", "/service-areas/bear-de/", "/service-areas/elsmere-de/"}


def sin_cobertura(h):
    h = h.replace("img/compartir-2027.png", "img/compartir.png")   # imagen para compartir en redes (29 dic 2026)
    # Fase 3.8: los enlaces a los trabajos pasan de la página de Landenberg a la galería /our-work/
    h = re.sub(r'<a([^>]*) href="[^"]*(?:project-showcases/[a-z-]+|our-work)/(?:index.html)?"([^>]*)>(?:Our Work|See our work|See a recent project|See all our projects)</a>', r"<a\1\2>Our Work</a>", h)
    h = re.sub(r'<a class="za[^"]*" href="[^"]*service-areas/">Service Areas</a>', "", h)       # menú
    h = h.replace('<li><a href="/service-areas/">Service Areas</a></li>', "")                    # pie principal
    h = h.replace('<p class="dv-volver"><a href="/service-areas/">Service Areas</a></p>', "")    # pie de divisiones
    h = re.sub(r'<p class="center ver-zonas">.*?</p>', "", h)                                    # sección de zonas
    return re.sub(r'<a href="/service-areas/[a-z-]+/">([^<]+)</a>', r"\1", h)                    # ciudades en el texto
