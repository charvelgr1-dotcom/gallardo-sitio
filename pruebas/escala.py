"""Prueba de escalabilidad con datos ficticios temporales.

Genera en una carpeta temporal (fuera del repositorio) N páginas ficticias, ejecuta build.py en un
proceso aparte y mide: tiempo de generación, memoria máxima, tamaño del sitio, integridad del sitemap,
enlaces internos y errores de validación. Después repite el build con defectos conocidos inyectados
para comprobar que cada uno se detecta.

Uso: python3 pruebas/escala.py [--n 100 --n 500 --n 1000] [--real] [--json salida.json]

Los registros son ficticios ("ficticio": true). El build se hace con --salida en una carpeta temporal:
build.py se niega a escribir datos ficticios en docs/ o vista-previa/.
"""
import argparse
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from sitio.paginas import CONTENIDO  # noqa: E402

PALABRAS = ("lawn mulch fence trim edge mow seed aerate prune garden patio drainage soil sod hedge leaf "
            "weed season spring fall schedule estimate crew yard property route fertilizer shade sun water "
            "design plant bed gravel stone wall gate cleanup debris haul brush tree root grass blade mower").split()


def texto_unico(rng, n=34):
    return " ".join(rng.choice(PALABRAS) for _ in range(n)).capitalize() + "."


def registro(tipo, i, rng, ids_previos, comun=None):
    """i es un número global único: así títulos, slugs e ids no colisionan entre colecciones."""
    slug = f"{tipo}-ficticio-{i:05d}"
    nombre = f"Ciudad Ficticia {i:05d}"
    secciones = [
        {"tipo": "hero", "mascota": "landscaping", "titulo": f"Servicio en {nombre}", "subtitulo": "Registro de prueba."},
        {"tipo": "texto_imagen", "clase": "s alt", "orden": "imagen-izq",
         "imagen": {"archivo": "mulch.webp", "alt": f"Imagen de prueba {i}", "loading": "lazy"},
         "eyebrow": "Prueba", "titulo": f"Trabajo en {nombre}",
         "parrafos": [{"texto": comun or texto_unico(rng)}, {"texto": texto_unico(rng)}]},
        {"tipo": "faqs", "titulo": f"Preguntas sobre {nombre}",
         "items": [{"pregunta": f"Pregunta {i} A", "respuesta": texto_unico(rng)},
                   {"pregunta": f"Pregunta {i} B", "respuesta": texto_unico(rng)}]},
    ]
    if ids_previos:
        secciones.append({"tipo": "relacionados", "titulo": "Relacionados",
                          "ids": rng.sample(ids_previos, min(3, len(ids_previos)))})
    rec = {"id": f"{tipo[:3]}-ficticio-{i:05d}", "tipo": tipo, "slug": slug, "estado": "published",
           "indexable": True, "orden": i, "fecha_modificacion": "2026-12-18", "ficticio": True,
           "seo": {"title": f"{nombre} · prueba", "description": f"Descripción de prueba {i} para {nombre}."},
           "secciones": secciones}
    if tipo == "ciudad":
        rec.update({"nombre": nombre, "condado": "Condado ficticio", "region": "PA"})
    if tipo == "articulo":
        rec.update({"fecha_publicacion": "2026-12-18"})
    return rec


def generar_contenido(tmp, n, defectos=False, seed=7):
    """Crea contenido/ temporal con n páginas ficticias y, si defectos=True, errores conocidos."""
    dst = os.path.join(tmp, "contenido")
    shutil.copytree(CONTENIDO, dst)
    rng = random.Random(seed)
    cuentas = {"ciudades": int(n * 0.60), "articulos": int(n * 0.25), "proyectos": n - int(n * 0.60) - int(n * 0.25)}
    ids = []
    esperados = {"titulo_duplicado": 0, "slug_duplicado": 0, "referencia_inexistente": 0, "incompleto": 0, "parrafo_repetido": 0}
    comun = "Párrafo compartido idéntico que aparece en varias páginas de prueba del escenario."
    k = 0  # contador global
    for col, cantidad in cuentas.items():
        tipo = {"ciudades": "ciudad", "articulos": "articulo", "proyectos": "proyecto"}[col]
        os.makedirs(os.path.join(dst, col), exist_ok=True)
        for _ in range(cantidad):
            k += 1
            defecto_p = defectos and k <= 5           # 5 páginas con el mismo párrafo
            rec = registro(tipo, k, rng, ids, comun if defecto_p else None)
            if defecto_p:
                esperados["parrafo_repetido"] += 1
            if defectos and 6 <= k <= 10:
                rec["seo"]["title"] = "Título repetido de prueba"  # 5 páginas con el mismo título
                esperados["titulo_duplicado"] += 1
            if defectos and 11 <= k <= 15:
                rec["slug"] = f"{tipo}-ficticio-dup"  # 5 intentos de slug duplicado
                esperados["slug_duplicado"] += 1
            if defectos and 16 <= k <= 18:
                rec["secciones"].append({"tipo": "relacionados", "titulo": "Roto", "ids": ["srv-no-existe"]})
                esperados["referencia_inexistente"] += 1
            if defectos and 19 <= k <= 20:
                del rec["seo"]  # registro incompleto
                esperados["incompleto"] += 1
            with open(os.path.join(dst, col, f"{rec['id']}.json"), "w", encoding="utf-8") as f:
                json.dump(rec, f, ensure_ascii=False)
            if "seo" in rec and rec["secciones"] and not (defectos and 11 <= k <= 15):
                ids.append(rec["id"])
    return dst, esperados, cuentas


def ejecutar_build(contenido, salida):
    """Ejecuta build.py en un proceso aparte y devuelve (código, segundos, memoria máxima MB, salida)."""
    cmd = [sys.executable, os.path.join(RAIZ, "build.py"), "--contenido", contenido, "--salida", salida]
    inicio = time.perf_counter()
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    out = p.stdout.read()
    _, status, ru = os.wait4(p.pid, 0)
    dur = time.perf_counter() - inicio
    return os.waitstatus_to_exitcode(status), dur, ru.ru_maxrss / 1024, out


def tamano(carpeta):
    total, n = 0, 0
    for dp, _, fs in os.walk(carpeta):
        for f in fs:
            total += os.path.getsize(os.path.join(dp, f)); n += 1
    return total, n


def sitemap_integridad(salida):
    xml = open(os.path.join(salida, "sitemap.xml"), encoding="utf-8").read()
    locs = re.findall(r"<loc>([^<]+)</loc>", xml)
    duplicadas = len(locs) - len(set(locs))
    inexistentes = 0
    for loc in locs:
        ruta = loc.replace("https://www.gallardolandscape.com", "").strip("/")
        if not os.path.isfile(os.path.join(salida, ruta, "index.html") if ruta else os.path.join(salida, "index.html")):
            inexistentes += 1
    return {"urls": len(locs), "duplicadas": duplicadas, "inexistentes": inexistentes,
            "sin_lastmod": len(locs) - len(re.findall(r"<lastmod>", xml))}


def medir(n, real=False, defectos=False):
    tmp = tempfile.mkdtemp(prefix=f"escala-{n}-")
    try:
        if real:
            contenido, esperados, cuentas = CONTENIDO, {}, {}
        else:
            contenido, esperados, cuentas = generar_contenido(tmp, n, defectos=defectos)
        salida = os.path.join(tmp, "salida")
        codigo, dur, mem, out = ejecutar_build(contenido, salida)
        resultado = {"n": n, "real": real, "defectos": defectos, "cuentas": cuentas,
                     "codigo": codigo, "segundos_build": round(dur, 2), "memoria_max_mb": round(mem, 1)}
        resultado["errores_detectados"] = sum(1 for l in out.splitlines() if l.startswith("ERROR:"))
        resultado["avisos_detectados"] = sum(1 for l in out.splitlines() if l.startswith("AVISO:"))
        resultado["esperados"] = esperados
        categorias = {"titulo_duplicado": "título SEO duplicado", "slug_duplicado": "slug duplicado",
                      "referencia_inexistente": "referencia inexistente", "incompleto": "registro incompleto",
                      "parrafo_repetido": "párrafo(s) repetido(s)"}
        if defectos:
            resultado["detectados"] = {k: any(txt in l for l in out.splitlines()) for k, txt in categorias.items()}
        if codigo == 0:
            tam, archivos = tamano(salida)
            resultado["paginas_html"] = sum(1 for dp, _, fs in os.walk(salida) for f in fs if f == "index.html")
            resultado["tamano_mb"] = round(tam / 1048576, 2)
            resultado["archivos"] = archivos
            resultado["sitemap"] = sitemap_integridad(salida)
            inicio = time.perf_counter()
            v = subprocess.run([sys.executable, os.path.join(RAIZ, "pruebas", "validar.py"), salida],
                               capture_output=True, text=True)
            resultado["segundos_validar"] = round(time.perf_counter() - inicio, 2)
            resultado["validacion_codigo"] = v.returncode
            resultado["validacion_resumen"] = v.stdout.strip().splitlines()[-1]
        return resultado
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, action="append")
    p.add_argument("--real", action="store_true", help="mide el contenido real del repositorio")
    p.add_argument("--json")
    a = p.parse_args()
    resultados = []
    if a.real:
        resultados.append(medir(0, real=True))
    for n in (a.n or [100, 500, 1000]):
        resultados.append(medir(n))
        resultados.append(medir(n, defectos=True))
    for r in resultados:
        print(json.dumps(r, ensure_ascii=False))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(resultados, f, ensure_ascii=False, indent=2)
