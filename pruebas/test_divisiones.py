"""Pruebas de la Fase 3.4.5: divisiones comerciales integradas (Gallardo Lawn Care, Fencing y Hardscaping).

Comprueban que con todas las divisiones apagadas el sitio sea idéntico al publicado, y que en el prototipo:
- la cabecera, el menú especializado, "All Services" y el pie solo enlacen a destinos publicados;
- el SEO no cambie (title, canonical, H1, JSON-LD con una sola entidad #business, sitemap y robots);
- cada página de división tenga su tarjeta social completa;
- la medición use content_group, division_name y division_switch sin datos personales;
- la galería se oculte sin fotos suficientes.
Fase 3.4.6: Hardscaping se publicó; frente al sitio anterior solo se permiten sus cambios autorizados.
Ejecutar: python3 -m unittest discover -s pruebas -p "test_*.py"
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

DOCS = os.path.join(RAIZ, "docs")
_PUBLICADO = {}


def publicado():
    """docs/ de la rama main (el sitio antes de las divisiones), para comparar SEO y la reversión.
    Si main ya incluye las divisiones (después de fusionar), se usa el commit anterior a la fusión."""
    if "dir" not in _PUBLICADO:
        tmp = tempfile.mkdtemp()
        ref = os.environ.get("GALLARDO_REF_PUBLICADO", "9e5afe7")
        r = subprocess.run(f"set -o pipefail; git archive {ref} docs | tar -x -C {tmp}", shell=True, executable="/bin/bash", cwd=RAIZ, capture_output=True)
        ok = r.returncode == 0 and os.path.isfile(os.path.join(tmp, "docs", "index.html"))
        _PUBLICADO["dir"] = os.path.join(tmp, "docs") if ok else None
    return _PUBLICADO["dir"]


def publicado_o_docs():
    return publicado() or DOCS


def exigir_publicado(test):
    """Las comparaciones contra el sitio anterior necesitan el historial de git (en CI el checkout es superficial)."""
    if publicado() is None:
        test.skipTest("sin historial de git para comparar con el sitio anterior")
    return publicado()
DIVISIONES = {"fencing": "/fence-solution", "lawn-care": "/lawn-mowing", "hardscaping": "/hardscaping"}

# Fase 3.4.6: cambios autorizados por la publicación de Hardscaping frente al sitio anterior a las divisiones.
NUEVOS_HARDSCAPING = {"hardscaping/index.html", "img/mascota-hardscaping-400.webp", "img/mascota-hardscaping-480.webp",
                      # Fase 3.4.7: página corta de nieve
                      "snow-removal/index.html", "img/mascota-snow-removal-400.webp", "img/mascota-snow-removal-480.webp"}
TARJETA_HS = '<a class="card serv" href="/hardscaping/"><h3>Hardscaping</h3><p>Patios, walkways and retaining walls.</p></a>'


MENU_HS = '<a href="/hardscaping/">Hardscaping</a>'  # menú principal
PIE_HS = '<li><a href="/hardscaping/">Hardscaping</a></li>'  # lista Links del pie


def sin_hardscaping(nombre, datos):
    """Normaliza un archivo quitando solo los cambios autorizados de Hardscaping (Fase 3.4.6):
    el enlace de la tarjeta de la portada, las tarjetas "More services" que aparecen solas al publicarse,
    la URL del sitemap y la lista de servicios de los scripts de medición."""
    if nombre.endswith(".html"):
        t = re.sub(r"<script.*?</script>", "", datos.decode("utf-8"), flags=re.S)
        t = t.replace(TARJETA_HS, "").replace(PIE_HS, "", 1).replace(MENU_HS, "", 1)
        if nombre == "index.html":
            t = t.replace('<a class="card serv" href="/hardscaping/"><img class="serv-ic" src="/img/icono-hardscaping-150.webp"',
                          '<a class="card serv" href="/get-an-estimate/"><img class="serv-ic" src="/img/icono-hardscaping-150.webp"')
            # Fase 3.4.7: la tarjeta de nieve lleva a su página y dice que el servicio es exclusivo.
            t = t.replace('<a class="card serv" href="/snow-removal/">', '<a class="card serv" href="/get-an-estimate/">').replace(
                "Reserved for commercial and recurring customers.", "Residential and commercial snow plowing.")
        return t
    if nombre == "sitemap.xml":
        return re.sub(r"<url><loc>https://www\.gallardolandscape\.com/(?:hardscaping|snow-removal)/</loc>.*?</url>\s*", "", datos.decode("utf-8"), flags=re.S)
    return datos


def comparar_sin_hardscaping(test, a_dir, b_dir):
    a, b = hashes(a_dir), hashes(b_dir)
    a.pop("CNAME", None); b.pop("CNAME", None)
    test.assertEqual(set(a) - set(b), NUEVOS_HARDSCAPING, "archivos nuevos no autorizados")
    test.assertEqual(set(b) - set(a), set(), "faltan archivos")
    for k in sorted(set(a) & set(b)):
        if a[k] == b[k]:
            continue
        with open(os.path.join(a_dir, k), "rb") as fa, open(os.path.join(b_dir, k), "rb") as fb:
            if k == "estilo.css":  # solo puede crecer: reglas del menú de siete opciones al final
                test.assertTrue(fa.read().startswith(fb.read().rstrip(b"\n")), "se modificó una regla existente de estilo.css")
                continue
            test.assertEqual(sin_hardscaping(k, fa.read()), sin_hardscaping(k, fb.read()), f"{k}: cambio no autorizado")


def build(*args, salida):
    r = subprocess.run([sys.executable, os.path.join(RAIZ, "build.py"), *args, "--salida", salida],
                       capture_output=True, text=True, cwd=RAIZ)
    return r


def hashes(carpeta):
    out = {}
    for raiz, _, archivos in os.walk(carpeta):
        for a in archivos:
            p = os.path.join(raiz, a)
            with open(p, "rb") as f:
                out[os.path.relpath(p, carpeta)] = hashlib.sha256(f.read()).hexdigest()
    return out


def leer(carpeta, ruta):
    with open(os.path.join(carpeta, ruta.strip("/"), "index.html") if ruta != "/" else os.path.join(carpeta, "index.html"), encoding="utf-8") as f:
        return f.read()


def jsonld(h):
    return re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)


class DivisionesApagadas(unittest.TestCase):
    def test_reversion_identica_al_sitio_anterior(self):
        """build.py --sin-divisiones genera exactamente el sitio que había antes de las divisiones (reversión rápida)."""
        tmp = tempfile.mkdtemp()
        try:
            salida = os.path.join(tmp, "out")
            r = build("--sin-divisiones", salida=salida)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            comparar_sin_hardscaping(self, salida, exigir_publicado(self))
        finally:
            shutil.rmtree(tmp)

    def test_docs_coincide_con_el_build(self):
        tmp = tempfile.mkdtemp()
        try:
            salida = os.path.join(tmp, "out")
            r = build(salida=salida)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            a, b = hashes(salida), hashes(DOCS)
            a.pop("CNAME", None); b.pop("CNAME", None)
            self.assertEqual(a, b)
        finally:
            shutil.rmtree(tmp)

    def test_activaciones_autorizadas(self):
        from sitio import divisiones
        por_id = {d["id"]: d for d in divisiones.todas()}
        for i in ("fencing", "lawn-care", "hardscaping"):
            d = por_id[i]
            self.assertTrue(d["activa"])
            self.assertTrue(all(d["registro_nombre_comercial"].values()) or d["excepcion_propietario"]["fecha"])

    def test_menu_principal_enlaza_hardscaping(self):
        for pagina in ("index.html", "landscaping/index.html", "about-us/index.html", "get-an-estimate/index.html"):
            with open(os.path.join(DOCS, pagina), encoding="utf-8") as f:
                nav = f.read().split('id="menu"')[1].split("</nav>")[0]
            self.assertIn('href="/hardscaping/"', nav, pagina)

    def test_hardscaping_publicado_sin_material_conceptual(self):
        """Fase 3.4.6: /hardscaping/ está publicada con su tarjeta social definitiva, sin la imagen conceptual."""
        self.assertTrue(os.path.isfile(os.path.join(DOCS, "hardscaping", "index.html")))
        self.assertTrue(os.path.isfile(os.path.join(DOCS, "img", "div", "og-hardscaping.jpg")))
        for raiz, _, archivos in os.walk(DOCS):
            for a in archivos:
                self.assertNotIn("concepto", a)
                if a.endswith(".html"):
                    with open(os.path.join(raiz, a), encoding="utf-8") as f:
                        t = f.read()
                    self.assertNotIn("Concept layout", t, a)
                    self.assertNotIn("og-hardscaping-concepto", t, a)

    def test_prototipo_no_puede_ir_a_docs(self):
        r = subprocess.run([sys.executable, os.path.join(RAIZ, "build.py"), "--divisiones"], capture_output=True, text=True, cwd=RAIZ)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no puede generarse en docs", r.stdout)


class DivisionesPrototipo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.out = os.path.join(cls.tmp, "out")
        r = build("--divisiones", salida=cls.out)
        assert r.returncode == 0, r.stdout + r.stderr
        cls.paginas = {}
        for raiz, _, archivos in os.walk(cls.out):
            for a in archivos:
                if a == "index.html":
                    ruta = "/" + os.path.relpath(raiz, cls.out).replace(".", "").strip("/")
                    cls.paginas[ruta.rstrip("/") or "/"] = open(os.path.join(raiz, a), encoding="utf-8").read()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_seo_igual_que_publicado(self):
        for ruta, h in self.paginas.items():
            if ruta in ("/hardscaping", "/snow-removal"):
                continue  # páginas nuevas (Fases 3.4.6 y 3.4.7): no existen en el sitio anterior
            pub = leer(publicado_o_docs(), ruta)
            for patron in (r"<title>.*?</title>", r'<link rel="canonical"[^>]*>', r'<meta name="description"[^>]*>', r'<meta name="robots"[^>]*>'):
                self.assertEqual(re.findall(patron, h), re.findall(patron, pub), f"{ruta}: {patron}")
            self.assertEqual(re.findall(r"<h1[^>]*>.*?</h1>", h, re.S), re.findall(r"<h1[^>]*>.*?</h1>", pub, re.S), ruta)
            self.assertEqual(jsonld(h), jsonld(pub), f"{ruta}: el JSON-LD no debe cambiar")
            self.assertNotIn("aggregateRating", h)
        for a in ("sitemap.xml", "robots.txt"):
            with open(os.path.join(self.out, a), "rb") as x, open(os.path.join(publicado_o_docs(), a), "rb") as y:
                self.assertEqual(sin_hardscaping(a, x.read()), sin_hardscaping(a, y.read()))

    def test_una_sola_entidad(self):
        for ruta, h in self.paginas.items():
            tipos = re.findall(r'"@type":\s*"(LocalBusiness|Organization|HomeAndConstructionBusiness|LandscapingBusiness)"', "".join(jsonld(h)))
            self.assertLessEqual(len(tipos), 1, ruta)
            self.assertNotIn("Gallardo Fencing", "".join(jsonld(h)))
            self.assertNotIn("Gallardo Lawn Care", "".join(jsonld(h)))

    def test_cabecera_menu_y_pie_de_division(self):
        for did, ruta in DIVISIONES.items():
            h = self.paginas[ruta]
            self.assertIn(f'class="dv dv-{did} dv-int-', h)
            self.assertIn('class="top dv-top"', h)
            self.assertIn(f'class="dv-logo" href="{ruta}/"', h, "el logo vuelve al inicio de la división")
            self.assertIn('aria-controls="dv-sel"', h)
            self.assertIn('href="/#services"', h)
            self.assertIn("Part of the Gallardo Family of Services", h)
            self.assertIn("Back to Gallardo Landscaping", h)
            for x in ("/privacy-policy/", "/terms-and-conditions/", 'id="gl-cookies-b"', "tel:+14847536742", "mailto:"):
                self.assertIn(x, h)
            # Cada ancla del menú existe en la página.
            nav = h.split('id="menu"')[1].split("</nav>")[0]
            for a in re.findall(r'href="#([^"]+)"', nav):
                self.assertIn(f'id="{a}"', h, f"{ruta}: falta el ancla #{a}")
            # El selector marca la división actual.
            self.assertRegex(h, rf'href="{ruta}/" data-dv-destino="{did}" aria-current="page"')

    def test_solo_enlaces_a_destinos_publicados(self):
        rutas = set(self.paginas)
        for ruta, h in self.paginas.items():
            for href in re.findall(r'href="(/[^"#]*)', h):
                if href.startswith(("/img/", "/estilo.css", "/fuentes/", "/favicon")):
                    continue
                self.assertIn(href.rstrip("/") or "/", rutas, f"{ruta}: enlace a {href} sin página")

    def test_tarjeta_social_por_division(self):
        for did, ruta in DIVISIONES.items():
            h = self.paginas[ruta]
            img = re.search(r'<meta property="og:image" content="([^"]+)"', h).group(1)
            self.assertTrue(img.startswith("https://www.gallardolandscape.com/img/div/og-"), img)
            self.assertTrue(os.path.isfile(os.path.join(self.out, img.split(".com/")[1])))
            for p in ('og:image:width" content="1200"', 'og:image:height" content="630"', "og:image:alt", "twitter:image", 'twitter:card" content="summary_large_image"', "og:url"):
                self.assertIn(p, h)
            self.assertNotIn("lawn care and landscaping in Chester", h if did == "fencing" else "")
            self.assertEqual(h.count('property="og:image"'), 1)

    def test_medicion(self):
        for ruta, h in self.paginas.items():
            if 'gtag(' not in h:
                continue
            self.assertRegex(h, r"content_group:'(gallardo-landscaping|fencing|lawn-care|hardscaping)'")
        for did, ruta in DIVISIONES.items():
            h = self.paginas[ruta]
            self.assertIn(f"content_group:'{did}'", h)
            self.assertIn('"division_switch"', h)
            self.assertIn("p.division_name=DV", h)
            self.assertIn('data-ga-ubicacion="division_header"', h)
        est = self.paginas["/get-an-estimate"]
        self.assertEqual(est.count('"generate_lead"'), 1, "generate_lead una sola vez")
        self.assertIn('division_name:(function(){try{return sessionStorage.getItem("gl-div")', est)
        self.assertIn('entry_division:(function(){try{return sessionStorage.getItem("gl-div-entrada")', est)
        self.assertIn('id="services"', self.paginas["/"])

    def test_portada_original(self):
        """Fase 3.4.5.2: la portada conserva su diseño original (sin sellos ni sección de divisiones)."""
        h = self.paginas["/"]
        self.assertNotIn("serv-dv", h)
        self.assertNotIn("Specialized Divisions", h)
        self.assertNotIn("textura-", h)
        # Frente a lo publicado solo cambian el ancla #services (destino de "Explore All Gallardo Services") y la medición.
        pub = leer(exigir_publicado(self), "/")
        limpio = h.replace(' id="services"', "", 1)
        limpio = re.sub(r"content_group:'[a-z-]+',", "", limpio)
        self.assertEqual(sin_hardscaping("index.html", limpio.encode()), sin_hardscaping("index.html", pub.encode()))

    def test_sin_barra_superior(self):
        for ruta in DIVISIONES.values():
            self.assertNotIn('class="dv-barra"', self.paginas[ruta])

    def test_galeria_se_oculta_sin_fotos_suficientes(self):
        f = self.paginas["/fence-solution"]
        self.assertNotIn('id="our-work"', f)
        self.assertNotIn(">Our Work<", f.split('id="menu"')[1].split("</nav>")[0])
        l = self.paginas["/lawn-mowing"]
        self.assertIn('id="our-work"', l)  # sección de proyectos real (Landenberg)

    def test_activar_sin_registro_falla(self):
        from sitio import divisiones
        from sitio.contenido import Informe
        d = json.load(open(os.path.join(RAIZ, "contenido", "divisiones", "fencing.json")))
        original = divisiones.activas
        try:
            divisiones.activas = lambda: [dict(d, activa=True, excepcion_propietario=None)]
            inf = Informe()
            divisiones.validar(inf, {"/fence-solution"})
            self.assertTrue(any("nombre comercial" in x for x in inf.errores))
            inf = Informe()
            divisiones.activas = lambda: [dict(d, activa=True)]
            divisiones.validar(inf, {"/fence-solution"})
            self.assertFalse(inf.errores)
            self.assertTrue(any("excepción del propietario" in x for x in inf.avisos))
            inf = Informe()
            divisiones.activas = lambda: [dict(d, pagina="/hardscaping", prototipo=True)]
            divisiones.validar(inf, {"/fence-solution"})
            self.assertTrue(any("no está publicada" in x for x in inf.errores))
        finally:
            divisiones.activas = original

    def test_privacidad(self):
        from sitio.privacidad import revisar_carpeta
        self.assertEqual(revisar_carpeta(self.out, False), [])
        todo = " ".join(self.paginas.values()).lower()
        for prohibido in ("lazer", "exmark", "crew size", "employees"):
            self.assertNotIn(prohibido, todo)

    def test_contraste_de_colores(self):
        def lum(h):
            c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
            return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
        def ratio(a, b):
            la, lb = sorted((lum(a), lum(b)), reverse=True)
            return (la + 0.05) / (lb + 0.05)
        pares = [("#0a2f55", "#ffb134"), ("#0a2f55", "#ffffff"), ("#012d18", "#86df04"), ("#ffffff", "#014627"),
                 ("#0b5a33", "#ffffff"), ("#333333", "#ffffff"), ("#14300d", "#9bd32a"), ("#d6e0ec", "#0a2f55"), ("#d3e8d9", "#014627")]
        for t, f in pares:
            self.assertGreaterEqual(ratio(t, f), 4.5, f"{t} sobre {f}")


if __name__ == "__main__":
    unittest.main()


class RegistroHIC(unittest.TestCase):
    """El número HIC de Pennsylvania solo se publica confirmado y con formato oficial; hoy está pendiente."""

    def test_pendiente_no_aparece(self):
        from sitio import negocio
        self.assertIsNone(negocio.HIC_PA)
        for raiz, _, archivos in os.walk(DOCS):
            for a in archivos:
                if a.endswith(".html"):
                    with open(os.path.join(raiz, a), encoding="utf-8") as f:
                        self.assertNotIn("Home Improvement Contractor Registration", f.read())

    def test_confirmado_aparece_en_el_pie(self):
        from sitio import plantilla
        ficticio = "PA" + "0" * 6  # valor de prueba en memoria; nunca se escribe en contenido/
        original = plantilla.HIC_PA
        try:
            plantilla.HIC_PA = ficticio
            h = plantilla.pagina("/about-us", "T", "D", "<p>x</p>", meta={"indexable": True, "nombre": None, "tipo": "estatica"}, con_analitica=False)
            pie = h.split("<footer")[1]
            self.assertIn(f"PA Home Improvement Contractor Registration {ficticio}.", pie)
        finally:
            plantilla.HIC_PA = original

    def test_confirmado_sin_formato_valido_detiene_el_build(self):
        tmp = tempfile.mkdtemp()
        try:
            shutil.copytree(os.path.join(RAIZ, "sitio"), os.path.join(tmp, "sitio"))
            shutil.copytree(os.path.join(RAIZ, "contenido"), os.path.join(tmp, "contenido"))
            p = os.path.join(tmp, "contenido", "negocio.json")
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
            d["verificacion"]["registro_hic_pa"].update(estado="confirmada", valor="12345")
            with open(p, "w", encoding="utf-8") as f:
                json.dump(d, f)
            r = subprocess.run([sys.executable, "-c", "import sitio.negocio"], cwd=tmp, capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("registro_hic_pa", r.stdout + r.stderr)
        finally:
            shutil.rmtree(tmp)
