"""Medición por ciudad y ciudad de origen de la sesión (rama medicion-ciudades)."""
import glob
import json
import os
import re
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def leer(*p):
    with open(os.path.join(RAIZ, *p), encoding="utf-8") as f:
        return f.read()


class MedicionCiudades(unittest.TestCase):
    def test_cada_ciudad_publicada_se_mide(self):
        n = 0
        for a in glob.glob(os.path.join(RAIZ, "contenido", "ciudades", "*.json")):
            c = json.load(open(a, encoding="utf-8"))
            if c.get("estado") != "published":
                continue
            n += 1
            h = leer("docs", "service-areas", c["slug"], "index.html")
            self.assertIn(f'<body data-gl-ciudad="{c["nombre"]}, {c["region"]}" data-ga-vista="service_area_view" '
                          f'data-ga-valor="{c["slug"]}">', h)
        self.assertGreaterEqual(n, 3)

    def test_eventos_nuevos_y_sin_datos_personales(self):
        h = leer("docs", "service-areas", "newark-de", "index.html")
        for x in ('g("service_area_view",{service_area:', 'g("division_click",{service_area:', 'g("gallery_open",{gallery_page:',
                  'g("click_to_call",OP({link_location:l}))', 'g("estimate_click",OP({link_location:l}))'):
            self.assertIn(x, h)
        s = re.search(r"function O\(\).*?window\.glOrigen=O;", h, re.S).group(0)
        for x in ("localStorage", "email", "phone", "location.search", "document.cookie"):
            self.assertNotIn(x, s)

    def test_generate_lead_lleva_ciudad_y_servicio(self):
        h = leer("docs", "get-an-estimate", "index.html")
        self.assertIn("r.origin_city=o.ciudad", h)
        self.assertIn("r.selected_service=o.servicio", h)

    def test_otras_paginas_no_cambian_su_cuerpo(self):
        self.assertIn("<body>", leer("docs", "index.html"))
        self.assertNotIn("data-gl-ciudad", re.search(r"<body[^>]*>", leer("docs", "lawn-care", "index.html")).group(0))
