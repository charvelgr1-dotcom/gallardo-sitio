"""Pruebas de la Fase 3.4.2: bloques de servicio configurables, arquitectura de proyectos y enlaces internos.

Ejecutar: python3 -m unittest discover -s pruebas -p "test_*.py"
Todas usan copias temporales de contenido/ y datos ficticios marcados. Nunca escriben en docs/.
"""
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sitio import proyectos  # noqa: E402
from sitio.bloques import renderizar, BLOQUES  # noqa: E402
from sitio.contenido import Informe, revisar_publicacion  # noqa: E402
from sitio.paginas import construir, CONTENIDO  # noqa: E402
from test_contenido import copia_contenido, escribir, leer_json, base_registro, generar  # noqa: E402

PROYECTO = "proyectos/landenberg-weekly-mowing.json"
NUEVOS = ["incluye", "opciones", "proceso", "antes_despues", "proyectos_relacionados", "servicios_relacionados", "zonas"]


def ctx_real():
    """Contexto de bloques construido con el contenido real (sin escribir nada)."""
    registro, meta, informe = construir(CONTENIDO)
    assert not informe.errores, informe.errores
    from sitio.contenido import construir_indice
    inf = Informe()
    publicables, _ = construir_indice(CONTENIDO, inf, os.path.join(RAIZ, "fotos"))
    sitio = {"catalogo": proyectos.cargar_catalogo(CONTENIDO), "zonas": proyectos.cargar_zonas(CONTENIDO),
             "publicados": publicables}
    ctx = {r["id"]: r for r in publicables}
    ctx["_sitio"] = sitio
    return ctx, {r["slug"]: r for r in publicables}


class TmpMixin:
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.cont = copia_contenido(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def errores(self):
        _, _, informe = construir(self.cont)
        return informe.errores

    def proyecto(self):
        return leer_json(os.path.join(self.cont, PROYECTO))

    def guardar_proyecto(self, d):
        escribir(self.cont, PROYECTO, d)


class BloquesVacios(unittest.TestCase):
    """Un bloque sin contenido real no genera nada (no hay secciones vacías ni placeholders)."""

    def test_registrados(self):
        for tipo in NUEVOS:
            self.assertIn(tipo, BLOQUES)

    def test_vacios_no_generan_html(self):
        ctx, _ = ctx_real()
        ctx["_sitio"]["catalogo"] = dict(ctx["_sitio"]["catalogo"], **{"servicio-futuro": {"id": "servicio-futuro", "nombre": "Servicio futuro", "pagina": None}})
        vacios = [{"tipo": "incluye", "titulo": "x", "items": []},
                  {"tipo": "opciones", "titulo": "x", "items": []},
                  {"tipo": "proceso", "titulo": "x", "pasos": []},
                  {"tipo": "antes_despues", "titulo": "x", "pares": []},
                  {"tipo": "proyectos_relacionados", "titulo": "x", "servicio": "hardscaping"},
                  {"tipo": "servicios_relacionados", "titulo": "x", "servicios": ["servicio-futuro"]},
                  {"tipo": "relacionados", "titulo": "x", "ids": ["no-existe"]}]
        for s in vacios:
            self.assertEqual(renderizar([s], ctx), "", s["tipo"])

    def test_zonas_sin_condados_no_genera(self):
        ctx = {"_sitio": {"catalogo": {}, "zonas": {"condados": {}, "comunidades": {}}, "publicados": []}}
        self.assertEqual(renderizar([{"tipo": "zonas"}], ctx), "")


class BloquesConContenido(unittest.TestCase):
    def setUp(self):
        self.ctx, self.por_slug = ctx_real()
        self.ctx["_sitio"]["catalogo"] = dict(self.ctx["_sitio"]["catalogo"], **{"servicio-futuro": {"id": "servicio-futuro", "nombre": "Servicio futuro", "pagina": None}})

    def test_incluye_lista_y_tarjetas(self):
        html = renderizar([{"tipo": "incluye", "titulo": "What's included", "items": ["Uno ficticio", "Dos ficticio"]}], self.ctx)
        self.assertIn('<ul class="chk incluye">', html)
        self.assertEqual(html.count("<li>"), 2)
        html = renderizar([{"tipo": "incluye", "titulo": "T", "items": [{"titulo": "A", "texto": "a"}, {"titulo": "B", "texto": "b"}]}], self.ctx)
        self.assertEqual(html.count('class="card"'), 2)
        self.assertIn("grid g2", html)

    def test_opciones_y_proceso(self):
        html = renderizar([{"tipo": "opciones", "titulo": "O", "items": [{"titulo": "Plan A", "lista": ["x"]}]}], self.ctx)
        self.assertIn("Plan A", html)
        html = renderizar([{"tipo": "proceso", "titulo": "P", "pasos": [{"titulo": "Uno"}, {"titulo": "Dos"}, {"titulo": "Tres"}]}], self.ctx)
        self.assertEqual(re.findall(r'class="paso-num"[^>]*>(\d)<', html), ["1", "2", "3"])
        self.assertIn("<ol ", html)

    def test_antes_despues(self):
        foto = {"archivo": "podadora-equipo-800.webp", "alt": "Foto ficticia", "ancho": 800, "alto": 800, "revisada_privacidad": True}
        html = renderizar([{"tipo": "antes_despues", "titulo": "B&A", "pares": [{"antes": foto, "despues": foto, "pie": "Pie"}]}], self.ctx)
        self.assertEqual(html.count("<figure>"), 2)
        self.assertIn("<figcaption>Before</figcaption>", html)
        self.assertIn('loading="lazy"', html)
        self.assertIn('width="800"', html)

    def test_cta_boton_configurable(self):
        html = renderizar([{"tipo": "cta", "titulo": "T", "texto": "x", "boton": "Request a quote"}], self.ctx)
        self.assertIn('href="/get-an-estimate/">Request a quote</a>', html)

    def test_servicios_relacionados_solo_paginas_publicadas(self):
        actual = self.por_slug["landscaping"]
        s = {"tipo": "servicios_relacionados", "titulo": "R", "servicios": ["servicio-futuro", "landscaping", "property-cleanup", "lawn-mowing"]}
        html = renderizar([s], dict(self.ctx, _actual=actual))
        self.assertEqual(re.findall(r'href="([^"]+)"', html), ["/property-cleanup/", "/lawn-mowing/"])
        self.assertNotIn("servicio-futuro", html)  # servicio sin página propia

    def test_proyectos_relacionados_por_servicio(self):
        s = {"tipo": "proyectos_relacionados", "titulo": "P"}
        html = renderizar([s], dict(self.ctx, _actual=self.por_slug["lawn-mowing"]))
        self.assertIn("/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting/", html)
        self.assertIn("Landenberg, PA", html)
        self.assertEqual(renderizar([s], dict(self.ctx, _actual=self.por_slug["fence-solution"])), "")
        # En la propia página del proyecto no se enlaza a sí mismo.
        proy = self.por_slug["weekly-mowing-keeps-landenberg-lawn-neat-and-inviting"]
        self.assertEqual(renderizar([s], dict(self.ctx, _actual=proy)), "")

    def test_zonas_solo_autorizadas_y_sin_direcciones(self):
        ctx = dict(self.ctx)
        sitio = dict(ctx["_sitio"])
        zonas = json.loads(json.dumps(sitio["zonas"]))
        zonas["comunidades"]["ficticia-pa"] = {"id": "ficticia-pa", "nombre": "Pueblo Ficticio", "condado": "chester-county-pa", "autorizada": False}
        sitio["zonas"] = zonas
        ctx["_sitio"] = sitio
        html = renderizar([{"tipo": "zonas"}], ctx)
        self.assertIn("Serving Chester County, PA &amp; New Castle County, DE", html)
        self.assertNotIn("Pueblo Ficticio", html)
        self.assertIn('href="/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting/"', html)
        self.assertIsNone(re.search(r"\b(PA|DE)\s+\d{5}\b", html))


class ModeloProyectos(TmpMixin, unittest.TestCase):
    def test_proyecto_real_valido(self):
        self.assertEqual(self.errores(), [])

    def test_publicado_sin_objeto_proyecto(self):
        d = self.proyecto()
        d.pop("proyecto")
        self.guardar_proyecto(d)
        self.assertTrue(any("falta el objeto 'proyecto'" in e for e in self.errores()))

    def test_borrador_sin_objeto_proyecto_permitido(self):
        escribir(self.cont, "proyectos/borrador.json", {"id": "prj-borrador-ficticio", "tipo": "proyecto", "slug": "borrador-ficticio", "estado": "draft"})
        self.assertEqual(self.errores(), [])

    def test_ciudad_no_autorizada(self):
        z = leer_json(os.path.join(self.cont, "zonas.json"))
        for c in z["comunidades"]:
            if c["id"] == "landenberg-pa":
                c["autorizada"] = False
        escribir(self.cont, "zonas.json", z)
        self.assertTrue(any("no está autorizada" in e for e in self.errores()))

    def test_ciudad_desconocida(self):
        d = self.proyecto()
        d["proyecto"]["ciudad"] = "ciudad-ficticia-pa"
        self.guardar_proyecto(d)
        self.assertTrue(any("ciudad desconocida" in e for e in self.errores()))

    def test_campos_privados_bloquean(self):
        for campo in ("direccion", "cliente", "telefono", "precio", "cuadrilla", "camion", "latitud", "jobber_id"):
            d = self.proyecto()
            d["proyecto"][campo] = "dato ficticio"
            self.guardar_proyecto(d)
            errores = self.errores()
            self.assertTrue(any("campo privado" in e and campo in e for e in errores), campo)
            self.assertFalse(any("dato ficticio" in e for e in errores), "el error no debe repetir el dato")

    def test_sin_permiso_de_publicacion(self):
        d = self.proyecto()
        d["proyecto"]["permiso_publicacion"] = {"otorgado": False, "fecha": "2026-12-19", "fuente": "x"}
        self.guardar_proyecto(d)
        self.assertTrue(any("sin permiso de publicación" in e for e in self.errores()))

    def test_servicio_y_subservicio(self):
        d = self.proyecto()
        d["proyecto"]["subservicio"] = "vinyl-fence"
        self.guardar_proyecto(d)
        self.assertTrue(any("no pertenece" in e for e in self.errores()))
        d["proyecto"]["servicio"] = "servicio-ficticio"
        self.guardar_proyecto(d)
        self.assertTrue(any("servicio desconocido" in e for e in self.errores()))

    def test_condado_estado_y_fecha(self):
        d = self.proyecto()
        d["proyecto"]["condado"] = "new-castle-county-de"
        self.guardar_proyecto(d)
        self.assertTrue(any("no corresponde" in e for e in self.errores()))
        d = self.proyecto()
        d["proyecto"]["fecha"] = "noviembre"
        self.guardar_proyecto(d)
        self.assertTrue(any("AAAA-MM" in e for e in self.errores()))

    def test_foto_sin_revision_de_privacidad(self):
        d = self.proyecto()
        d["proyecto"]["fotos"] = [{"archivo": "podadora-equipo-800.webp", "alt": "Foto ficticia", "ancho": 800, "alto": 800}]
        self.guardar_proyecto(d)
        self.assertTrue(any("revisada_privacidad" in e for e in self.errores()))
        d["proyecto"]["fotos"][0]["revisada_privacidad"] = True
        self.guardar_proyecto(d)
        self.assertEqual(self.errores(), [])

    def test_antes_despues_exige_revision(self):
        ruta = os.path.join(self.cont, "servicios", "lawn-mowing.json")
        d = leer_json(ruta)
        foto = {"archivo": "podadora-equipo-800.webp", "alt": "Foto ficticia", "ancho": 800, "alto": 800}
        d["secciones"].insert(2, {"tipo": "antes_despues", "titulo": "Before and after", "pares": [{"antes": foto, "despues": dict(foto)}]})
        escribir(self.cont, "servicios/lawn-mowing.json", d)
        self.assertTrue(any("revisada_privacidad" in e for e in self.errores()))

    def test_catalogo_con_pagina_inexistente(self):
        c = leer_json(os.path.join(self.cont, "catalogo-servicios.json"))
        c["servicios"][-1]["pagina"] = "pagina-inexistente"
        escribir(self.cont, "catalogo-servicios.json", c)
        self.assertTrue(any("no existe en contenido/servicios" in e for e in self.errores()))


class RevisionPublicacion(TmpMixin, unittest.TestCase):
    def _con_texto(self, texto):
        ruta = os.path.join(self.cont, "servicios", "landscaping.json")
        d = leer_json(ruta)
        d["secciones"].insert(1, {"tipo": "incluye", "titulo": "What's included", "items": [texto]})
        escribir(self.cont, "servicios/landscaping.json", d)
        return self.errores()

    def test_relleno_bloquea(self):
        for texto in ("Lorem ipsum dolor", "Pricing TBD", "Serving [City]", "Hello {{nombre}}", "Coming soon", "Dato por confirmar"):
            self.assertTrue(any("texto de relleno" in e for e in self._con_texto(texto)), texto)

    def test_texto_real_no_bloquea(self):
        self.assertEqual(self._con_texto("Edging along sidewalks and beds"), [])

    def test_enlace_a_pagina_inexistente_bloquea(self):
        ruta = os.path.join(self.cont, "servicios", "landscaping.json")
        d = leer_json(ruta)
        d["secciones"][2]["boton"] = {"texto": "See more", "href": "/pagina-futura/", "clase": "btn"}
        escribir(self.cont, "servicios/landscaping.json", d)
        self.assertTrue(any("página inexistente: /pagina-futura/" in e for e in self.errores()))
        d["secciones"][2]["boton"]["href"] = "/lawn-mowing/#faq"
        escribir(self.cont, "servicios/landscaping.json", d)
        self.assertEqual(self.errores(), [])

    def test_pagina_futura_aparece_al_publicarse(self):
        """Al publicar una página de servicio (con su catálogo), los enlaces aparecen solos; antes no existen."""
        # Hardscaping ya está publicada (Fase 3.4.6): para probar el mecanismo se retira primero en esta copia.
        c = leer_json(os.path.join(self.cont, "catalogo-servicios.json"))
        next(s for s in c["servicios"] if s["id"] == "hardscaping")["pagina"] = None
        escribir(self.cont, "catalogo-servicios.json", c)
        os.remove(os.path.join(self.cont, "servicios", "hardscaping.json"))
        p = leer_json(os.path.join(self.cont, "portada-servicios.json"))
        for t in p["tarjetas"]:
            if t["id"] == "hardscaping":
                t["enlace"] = "/get-an-estimate"; t.pop("pagina", None)
        escribir(self.cont, "portada-servicios.json", p)
        # Service Areas enlaza Hardscaping (Fase 3.7): también se retira en esta copia, con sus ciudades.
        shutil.rmtree(os.path.join(self.cont, "ciudades"))
        os.remove(os.path.join(self.cont, "paginas", "service-areas.json"))
        z = leer_json(os.path.join(self.cont, "zonas.json"))
        for com in z["comunidades"]:
            com["pagina"] = None
        escribir(self.cont, "zonas.json", z)
        # El menú principal (negocio.json del repositorio) ya enlaza Hardscaping: se retira durante esta prueba.
        from sitio import plantilla
        menu = plantilla.MENU
        plantilla.MENU = [m for m in menu if m[1] != "/hardscaping"]
        self.addCleanup(setattr, plantilla, "MENU", menu)
        # Las divisiones se leen del repositorio: se apagan durante esta prueba para que la división
        # Hardscaping no exija su página retirada.
        from sitio import divisiones
        divisiones.configurar(apagar=True)
        self.addCleanup(divisiones.configurar)
        salida = os.path.join(self.tmp, "out")
        generar(self.cont, salida)
        with open(os.path.join(salida, "landscaping", "index.html"), encoding="utf-8") as f:
            self.assertNotIn("/hardscaping/", f.read())
        c = leer_json(os.path.join(self.cont, "catalogo-servicios.json"))
        next(s for s in c["servicios"] if s["id"] == "hardscaping")["pagina"] = "hardscaping"
        escribir(self.cont, "catalogo-servicios.json", c)
        rec = base_registro("srv-hardscaping-ficticio", "hardscaping", ficticio=True)
        escribir(self.cont, "servicios/hardscaping.json", rec)
        salida2 = os.path.join(self.tmp, "out2")
        _, _, informe = generar(self.cont, salida2)
        self.assertEqual(informe.errores, [])
        with open(os.path.join(salida2, "landscaping", "index.html"), encoding="utf-8") as f:
            self.assertIn('href="/hardscaping/"', f.read())


class SitioReal(unittest.TestCase):
    """El sitio real no enlaza páginas futuras y la portada no usa los bloques nuevos."""

    @classmethod
    def setUpClass(cls):
        cls.registro, cls.meta, cls.informe = construir(CONTENIDO)

    def test_sin_errores(self):
        self.assertEqual(self.informe.errores, [])

    def test_sin_enlaces_a_paginas_futuras(self):
        for ruta, valor in self.registro.items():
            cuerpo = valor[2] if isinstance(valor, tuple) else str(valor)
            for futura in ("/fertilization", "/weed-control", "/areas/", "/our-work"):
                self.assertNotIn(f'href="{futura}', cuerpo, f"{ruta} enlaza {futura}")

    def test_portada_sin_bloques_nuevos(self):
        cuerpo = self.registro["/"][2]
        for clase in ("paso-num", "ad-par", "zonas-lista", "card serv proy"):
            self.assertNotIn(clase, cuerpo)

    def test_servicio_enlaza_proyecto_y_proyecto_enlaza_servicio(self):
        self.assertIn("/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting/", self.registro["/lawn-mowing"][2])
        proy = next(v for r, v in self.registro.items() if r.startswith("/project-showcases/"))
        self.assertIn('href="/lawn-mowing/"', proy[2])

    def test_urls_existentes_conservadas(self):
        esperadas = {"/", "/lawn-mowing", "/landscaping", "/property-cleanup", "/fence-solution", "/about-us",
                     "/get-an-estimate", "/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting"}
        self.assertTrue(esperadas <= set(self.registro))


if __name__ == "__main__":
    unittest.main()
