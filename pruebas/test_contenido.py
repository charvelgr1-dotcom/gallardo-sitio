"""Pruebas del modelo de contenido: estados, registros, slugs, URLs, referencias, reseñas,
metadatos, plantillas y protección de datos ficticios.

Ejecutar: python3 -m unittest discover -s pruebas -p "test_*.py"
Todas las pruebas usan copias temporales de contenido/. Nunca escriben en docs/.
"""
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from html.parser import HTMLParser

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

import build  # noqa: E402
from sitio.config import RAIZ as R  # noqa: E402
from sitio.contenido import Informe, construir_indice  # noqa: E402
from sitio.paginas import PAGINA_404, construir, CONTENIDO  # noqa: E402
from sitio.salida import escribir_sitio  # noqa: E402

FOTOS = os.path.join(RAIZ, "fotos")


def copia_contenido(tmp):
    dst = os.path.join(tmp, "contenido")
    shutil.copytree(CONTENIDO, dst)
    return dst


def escribir(carpeta, rel, datos):
    ruta = os.path.join(carpeta, rel)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)


def leer_json(ruta):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def generar(carpeta_contenido, salida):
    registro, meta, informe = construir(carpeta_contenido)
    if not informe.errores:
        escribir_sitio(salida, registro, PAGINA_404, meta)
    return registro, meta, informe


def base_registro(id_, slug, tipo="servicio", estado="published", **extra):
    d = {"id": id_, "tipo": tipo, "slug": slug, "estado": estado, "indexable": True, "orden": 50,
         "fecha_modificacion": "2026-12-18", "seo": {"title": f"{slug} title", "description": f"{slug} desc"},
         "secciones": [{"tipo": "hero", "mascota": "home", "titulo": f"{slug} H1", "subtitulo": "sub"}]}
    d.update(extra)
    return d


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="gallardo-test-")
        self.contenido = copia_contenido(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def informe(self, carpeta=None):
        i = Informe()
        construir_indice(carpeta or self.contenido, i, FOTOS)
        return i


class ParseHead(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta, self.links, self.ld, self.titulo, self.h1 = {}, {}, [], "", 0
        self._t = self._ld = False
        self._buf = ""

    def handle_starttag(self, tag, a):
        a = dict(a)
        if tag == "title": self._t = True
        if tag == "h1": self.h1 += 1
        if tag == "meta":
            self.meta[a.get("name") or a.get("property")] = a.get("content", "")
        if tag == "link": self.links[a.get("rel", "")] = a.get("href")
        if tag == "script" and a.get("type") == "application/ld+json":
            self._ld = True; self._buf = ""

    def handle_endtag(self, tag):
        if tag == "title": self._t = False
        if tag == "script" and self._ld:
            self.ld.append(json.loads(self._buf)); self._ld = False

    def handle_data(self, d):
        if self._t: self.titulo += d
        if self._ld: self._buf += d


class TestEstados(Base):
    def test_draft_incompleto_no_bloquea_ni_se_publica(self):
        escribir(self.contenido, "servicios/borrador.json", {"id": "srv-borrador", "tipo": "servicio", "slug": "borrador", "estado": "draft"})
        i = self.informe()
        self.assertEqual(i.errores, [])
        registro, meta, _ = construir(self.contenido)
        self.assertNotIn("/borrador", registro)

    def test_pending_review_incompleto_bloquea(self):
        escribir(self.contenido, "servicios/pendiente.json", {"id": "srv-p", "tipo": "servicio", "slug": "pendiente", "estado": "pending_review"})
        i = self.informe()
        self.assertTrue(any("registro incompleto" in e for e in i.errores), i.errores)

    def test_archived_no_aparece_en_sitio_ni_sitemap(self):
        escribir(self.contenido, "servicios/viejo.json", base_registro("srv-viejo", "viejo", estado="archived"))
        registro, meta, informe = construir(self.contenido)
        self.assertEqual(informe.errores, [])
        self.assertNotIn("/viejo", registro)

    def test_published_se_publica_y_entra_al_sitemap(self):
        escribir(self.contenido, "servicios/nuevo.json", base_registro("srv-nuevo", "nuevo", orden=9))
        out = os.path.join(self.tmp, "salida")
        registro, meta, informe = generar(self.contenido, out)
        self.assertEqual(informe.errores, [])
        self.assertIn("/nuevo", registro)
        with open(os.path.join(out, "sitemap.xml"), encoding="utf-8") as f:
            self.assertIn("https://www.gallardolandscape.com/nuevo/", f.read())


class TestRegistros(Base):
    def test_registro_incompleto_publicado_es_error(self):
        malo = base_registro("srv-malo", "malo")
        del malo["seo"]
        escribir(self.contenido, "servicios/malo.json", malo)
        i = self.informe()
        self.assertTrue(any("registro incompleto" in e and "seo" in e for e in i.errores), i.errores)

    def test_estado_no_valido_es_error(self):
        escribir(self.contenido, "servicios/raro.json", base_registro("srv-raro", "raro", estado="publicado"))
        i = self.informe()
        self.assertTrue(any("estado no válido" in e for e in i.errores))

    def test_seccion_desconocida_es_error(self):
        escribir(self.contenido, "servicios/x.json", base_registro("srv-x", "x", secciones=[{"tipo": "video"}]))
        i = self.informe()
        self.assertTrue(any("tipo desconocido" in e for e in i.errores))

    def test_slug_duplicado_es_error(self):
        copia = leer_json(os.path.join(self.contenido, "servicios", "landscaping.json"))
        copia["id"] = "srv-otro"
        escribir(self.contenido, "servicios/otro.json", copia)
        i = self.informe()
        self.assertTrue(any("slug duplicado" in e for e in i.errores), i.errores)

    def test_id_duplicado_es_error(self):
        copia = leer_json(os.path.join(self.contenido, "servicios", "landscaping.json"))
        copia["slug"] = "otro-slug"
        escribir(self.contenido, "servicios/otro.json", copia)
        i = self.informe()
        self.assertTrue(any("id duplicado" in e for e in i.errores), i.errores)

    def test_url_duplicada_es_error(self):
        escribir(self.contenido, "servicios/choque.json", base_registro("srv-choque", "choque", ruta="/landscaping"))
        i = self.informe()
        self.assertTrue(any("URL duplicada" in e for e in i.errores), i.errores)

    def test_slug_con_formato_invalido_es_error(self):
        escribir(self.contenido, "servicios/mayus.json", base_registro("srv-mayus", "Mal Slug"))
        i = self.informe()
        self.assertTrue(any("slug no válido" in e for e in i.errores))


class TestReferencias(Base):
    def test_referencia_inexistente_es_error(self):
        escribir(self.contenido, "ciudades/x.json", base_registro("cty-x", "x", tipo="ciudad", nombre="X", condado="Y", region="PA", orden=1,
                 secciones=[{"tipo": "relacionados", "titulo": "Más", "ids": ["srv-no-existe"]}]))
        i = self.informe()
        self.assertTrue(any("referencia inexistente" in e for e in i.errores), i.errores)

    def test_imagen_inexistente_es_error(self):
        escribir(self.contenido, "servicios/img.json", base_registro("srv-img", "img", secciones=[
            {"tipo": "texto_imagen", "imagen": {"archivo": "no-existe.webp", "alt": "x"}, "eyebrow": "e", "titulo": "t"}]))
        i = self.informe()
        self.assertTrue(any("imagen inexistente" in e for e in i.errores), i.errores)

    def test_referencia_a_no_publicado_es_aviso(self):
        escribir(self.contenido, "servicios/borr.json", {"id": "srv-borr", "tipo": "servicio", "slug": "borr", "estado": "draft"})
        escribir(self.contenido, "ciudades/y.json", base_registro("cty-y", "y", tipo="ciudad", nombre="Y", condado="Z", region="PA", orden=1,
                 secciones=[{"tipo": "relacionados", "titulo": "Más", "ids": ["srv-borr"]}]))
        i = self.informe()
        self.assertEqual(i.errores, [])
        self.assertTrue(any("no publicado" in a for a in i.avisos), i.avisos)


class TestNoVerificado(Base):
    def test_resenas_no_verificadas_no_aparecen_en_el_sitio(self):
        out = os.path.join(self.tmp, "salida")
        generar(self.contenido, out)
        for dirpath, _, files in os.walk(out):
            for f in files:
                if f.endswith((".html", ".xml")):
                    with open(os.path.join(dirpath, f), encoding="utf-8") as fh:
                        t = fh.read()
                    self.assertNotIn("Kate Becker", t, f)
                    self.assertNotIn("Joe Dirt", t, f)
                    self.assertNotIn("Kimberly Basilio", t, f)
                    self.assertNotIn("John Watson", t, f)  # pendiente, sin texto

    def test_datos_pendientes_generan_aviso(self):
        registro, meta, informe = construir(self.contenido)
        # Los horarios se confirmaron en la Fase 3.3; el correo sigue confirmado solo temporalmente.
        self.assertTrue(any("correo" in a for a in informe.avisos), informe.avisos)
        self.assertFalse(any("horarios" in a for a in informe.avisos), informe.avisos)
        self.assertTrue(any("resenas.json" in a and "no verificado" in a for a in informe.avisos), informe.avisos)

    def test_testimonio_verificado_sin_fecha_es_error(self):
        res = leer_json(os.path.join(self.contenido, "resenas.json"))
        res["testimonios"][0]["estado_verificacion"] = "verificada"
        res["testimonios"][0]["fecha_verificacion"] = None
        escribir(self.tmp, "resenas.json", res)
        i = Informe()
        from sitio.contenido import validar_testimonios
        validar_testimonios(os.path.join(self.tmp, "resenas.json"), i)
        self.assertTrue(any("sin fecha_verificacion" in e for e in i.errores), i.errores)


class TestMetadatos(Base):
    def test_metadatos_de_cada_pagina(self):
        out = os.path.join(self.tmp, "salida")
        generar(self.contenido, out)
        paginas = []
        for dirpath, _, files in os.walk(out):
            for f in files:
                if f == "index.html":
                    paginas.append(os.path.relpath(os.path.join(dirpath, f), out))
        self.assertGreaterEqual(len(paginas), 9)
        for rel in paginas:
            with open(os.path.join(out, rel), encoding="utf-8") as fh:
                p = ParseHead()
                p.feed(fh.read())
            self.assertTrue(p.titulo.strip(), rel)
            self.assertTrue(p.meta.get("description"), rel)
            self.assertEqual(p.h1, 1, rel)
            self.assertEqual(p.meta.get("og:image", "")[:8], "https://", rel)
            self.assertEqual(p.meta.get("twitter:card"), "summary_large_image", rel)
            if "thank-you" in rel or rel.startswith("404") or rel.startswith("get-an-estimate") and rel.count(os.sep) > 1:  # Fase 3.5.0: formularios por división
                self.assertIn("noindex", p.meta.get("robots", ""), rel)
                self.assertNotIn("canonical", p.links, rel)
            else:
                self.assertTrue(p.links.get("canonical", "").startswith("https://www.gallardolandscape.com/"), rel)
            if rel != "index.html" and "thank-you" not in rel and not (rel.startswith("get-an-estimate") and rel.count(os.sep) > 1):
                tipos = [x.get("@type") for x in p.ld]
                self.assertIn("BreadcrumbList", tipos, rel)


class TestPlantillas(Base):
    def test_plantilla_de_ciudad_genera_pagina_con_enlaces_internos(self):
        escribir(self.contenido, "ciudades/oxford.json", base_registro("cty-oxford", "oxford", tipo="ciudad",
                 nombre="Oxford", condado="Chester County", region="PA", orden=1, fecha_modificacion="2026-12-18",
                 secciones=[{"tipo": "hero", "mascota": "landscaping", "titulo": "Lawn care in Oxford, PA", "subtitulo": "Local service."},
                            {"tipo": "texto", "titulo": "About Oxford", "parrafos": ["Texto propio de prueba."]},
                            {"tipo": "relacionados", "titulo": "Services in Oxford", "ids": ["srv-landscaping", "srv-lawn-mowing"]}]))
        out = os.path.join(self.tmp, "salida")
        registro, meta, informe = generar(self.contenido, out)
        self.assertEqual(informe.errores, [])
        ruta = os.path.join(out, "service-areas", "oxford", "index.html")
        self.assertTrue(os.path.isfile(ruta))
        with open(ruta, encoding="utf-8") as fh:
            t = fh.read()
        # Fase 3.4.2: los enlaces internos usan la URL canónica con barra final (sin redirección).
        self.assertIn('href="/landscaping/"', t)
        self.assertIn('href="/lawn-mowing/"', t)
        self.assertIn("Lawn care in Oxford, PA", t)

    def test_plantilla_de_articulo(self):
        escribir(self.contenido, "articulos/regar.json", base_registro("art-regar", "regar", tipo="articulo",
                 fecha_publicacion="2026-12-18", orden=1,
                 secciones=[{"tipo": "cabecera", "eyebrow": "Article · December 18, 2026", "titulo": "Cuándo regar el césped"},
                            {"tipo": "texto", "parrafos": ["Párrafo de prueba."]}]))
        out = os.path.join(self.tmp, "salida")
        registro, meta, informe = generar(self.contenido, out)
        self.assertEqual(informe.errores, [])
        self.assertTrue(os.path.isfile(os.path.join(out, "articles", "regar", "index.html")))

    def test_articulo_sin_fecha_publicacion_es_error(self):
        escribir(self.contenido, "articulos/sinfecha.json", base_registro("art-sf", "sinfecha", tipo="articulo", orden=1,
                 secciones=[{"tipo": "texto", "parrafos": ["x"]}]))
        i = self.informe()
        self.assertTrue(any("fecha_publicacion" in e for e in i.errores), i.errores)


class TestFicticios(Base):
    def test_ficticios_no_se_generan_en_docs(self):
        escribir(self.contenido, "servicios/ficticio.json", base_registro("srv-ficticio", "ficticio", ficticio=True))
        docs = os.path.join(RAIZ, "docs")
        antes = self._huella(docs)
        codigo = build.main(["--contenido", self.contenido, "--salida", docs])
        self.assertEqual(codigo, 1)
        self.assertEqual(antes, self._huella(docs), "docs/ cambió")

    def test_ficticios_si_se_generan_fuera_del_sitio(self):
        escribir(self.contenido, "servicios/ficticio.json", base_registro("srv-ficticio", "ficticio", ficticio=True))
        out = os.path.join(self.tmp, "salida")
        codigo = build.main(["--contenido", self.contenido, "--salida", out])
        self.assertEqual(codigo, 0)
        self.assertTrue(os.path.isfile(os.path.join(out, "ficticio", "index.html")))

    @staticmethod
    def _huella(carpeta):
        h = hashlib.sha256()
        for dp, _, fs in sorted(os.walk(carpeta)):
            for f in sorted(fs):
                p = os.path.join(dp, f)
                h.update(p.encode())
                with open(p, "rb") as fh:
                    h.update(fh.read())
        return h.hexdigest()


class TestConstruccionReal(Base):
    def test_contenido_real_no_tiene_errores(self):
        registro, meta, informe = construir(CONTENIDO)
        self.assertEqual(informe.errores, [])
        self.assertEqual(sum(1 for r in meta.values() if r["indexable"]), 28)  # 9 + About Us (Fase 2.1) + Hardscaping (Fase 3.4.6) + Snow Removal (Fase 3.4.7) + Lawn Care y Aeration (Fase 3.4.8) + Service Areas y doce ciudades (Fase 3.7) + Our Work (Fase 3.8)

    def test_build_real_sin_ficticios(self):
        from sitio.contenido import cargar_registros
        for origen, rec in cargar_registros(CONTENIDO, Informe()):
            self.assertFalse(rec.get("ficticio"), origen)


if __name__ == "__main__":
    unittest.main()


class TestResenas(Base):
    def salida_inicio(self):
        out = os.path.join(self.tmp, "salida")
        generar(self.contenido, out)
        with open(os.path.join(out, "index.html"), encoding="utf-8") as fh:
            return out, fh.read()

    def test_calificacion_verificada_aparece_en_portada(self):
        _, t = self.salida_inicio()
        self.assertIn("★ 4.9", t)
        self.assertIn("80 Google reviews", t)
        # Fase 2.3: la portada muestra cada plataforma por separado, sin repetir la frase de Google.
        self.assertIn("<b>Google</b> 4.9/5", t)

    def test_resenas_verificadas_con_texto_literal(self):
        _, t = self.salida_inicio()
        self.assertIn("They did a fantastic job aerating my lawn!!!", t)
        self.assertIn("These guys did a very, very thorough job of aerating our 3 acres and overseeding. Great price! We love their work ethic!", t)
        self.assertIn("UK Guru", t)
        self.assertIn("L S", t)

    def test_no_quedan_referencias_a_67_resenas(self):
        out, _ = self.salida_inicio()
        for dirpath, _, files in os.walk(out):
            for f in files:
                if f.endswith((".html", ".xml")):
                    with open(os.path.join(dirpath, f), encoding="utf-8") as fh:
                        t = fh.read()
                    self.assertIsNone(re.search(r"\b67\b", t), f)

    def test_no_hay_aggregate_rating_propio(self):
        out, _ = self.salida_inicio()
        for dirpath, _, files in os.walk(out):
            for f in files:
                if f.endswith((".html", ".xml", ".json")):
                    with open(os.path.join(dirpath, f), encoding="utf-8") as fh:
                        self.assertNotIn("aggregateRating", fh.read(), f)

    def test_aviso_calificacion_antigua_a_los_60_dias(self):
        from datetime import date, timedelta
        from sitio.contenido import validar_testimonios
        ruta = os.path.join(self.contenido, "resenas.json")
        base = date(2026, 12, 18)
        i = Informe()
        validar_testimonios(ruta, i, hoy=base + timedelta(days=60))
        self.assertFalse(any("sin actualizar" in a for a in i.avisos), i.avisos)
        self.assertEqual(i.errores, [])
        i = Informe()
        validar_testimonios(ruta, i, hoy=base + timedelta(days=61))
        self.assertTrue(any("sin actualizar desde hace 61 días" in a for a in i.avisos), i.avisos)
        self.assertEqual(i.errores, [])  # el aviso no bloquea

    def test_pendiente_con_texto_es_error(self):
        res = leer_json(os.path.join(self.contenido, "resenas.json"))
        res["pendientes"][0]["texto"] = "Texto inventado"
        escribir(self.tmp, "resenas.json", res)
        from sitio.contenido import validar_testimonios
        i = Informe()
        validar_testimonios(os.path.join(self.tmp, "resenas.json"), i)
        self.assertTrue(any("no debe tener texto" in e for e in i.errores), i.errores)

    def test_plataforma_desconocida_es_error(self):
        res = leer_json(os.path.join(self.contenido, "resenas.json"))
        res["testimonios"][0]["plataforma"] = "yelp"  # plataforma no registrada
        escribir(self.tmp, "resenas.json", res)
        from sitio.contenido import validar_testimonios
        i = Informe()
        validar_testimonios(os.path.join(self.tmp, "resenas.json"), i)
        self.assertTrue(any("plataforma desconocida" in e for e in i.errores), i.errores)

    def test_contenido_real_tiene_las_dos_resenas_y_ningun_error(self):
        res = leer_json(os.path.join(CONTENIDO, "resenas.json"))
        verificadas = [t["nombre"] for t in res["testimonios"] if t["estado_verificacion"] == "verificada"]
        self.assertEqual(verificadas, ["UK Guru", "L S", "Cindy M."])
        self.assertEqual(res["plataformas"]["google"]["calificacion"]["total"], 80)
