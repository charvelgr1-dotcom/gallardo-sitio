"""Protección del domicilio (Fase 3.3).

Decisión del propietario: el domicilio particular no se publica. Este módulo revisa la salida pública
antes de escribirla y la rechaza si encuentra una dirección postal, coordenadas o el domicilio retirado.

Importante: este archivo NO contiene el domicilio. Lo reconoce de tres maneras:
1. Patrones genéricos de direcciones de EE. UU. (número + calle + tipo de vía, estado + código postal)
   y de coordenadas, en todo el texto de la salida (HTML, atributos, JSON-LD, XML y texto plano).
2. Huellas: SHA-256 con sal de pares de palabras normalizados del domicilio retirado. Se guardan solo
   los resúmenes, nunca el texto.
3. Opcional: la variable de entorno GALLARDO_DOMICILIO_PRIVADO (fuera del repositorio) con el texto exacto,
   para una comprobación literal en un equipo de confianza.
"""
import hashlib
import json
import os
import re

SAL = "gallardo-fase-3.3"

# Resúmenes de pares de palabras del domicilio retirado (número + calle, calle + tipo de vía, forma corta).
HUELLAS = frozenset({
    "67a97bc40201f4cdd8a2f6b4b2490113605bdae9e6236e27324bafd8899dd7f3",
    "76be5c8295d4f58b1130bbddc2a2302ef0d3ae0bae559a3b0fed91cc3b6157dd",
    "c12b7b4aa0fbd5e6e905b82405b91f1becf3e29a60a43a04aac76cebdae5f2a3",
})

_VIAS = (r"Road|Rd|Street|St|Avenue|Ave|Lane|Ln|Drive|Dr|Way|Pike|Court|Ct|Boulevard|Blvd|Circle|Cir|"
         r"Place|Pl|Highway|Hwy|Terrace|Ter|Trail|Trl|Parkway|Pkwy|Run|Hollow|Ridge")
RE_CALLE = re.compile(r"\b\d{1,6}\s+(?:[A-Z][A-Za-z'.-]*\s+){1,3}(?:" + _VIAS + r")\b\.?")
RE_ESTADO_ZIP = re.compile(r"\b(?:PA|DE|MD|NJ|Pennsylvania|Delaware)\s*,?\s+\d{5}(?:-\d{4})?\b")
RE_COORD = re.compile(r"(?:@|ll=|q=|query=|center=)-?\d{1,3}\.\d{3,},\s*-?\d{1,3}\.\d{3,}")
RE_LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
CLAVES_LD_PROHIBIDAS = {"address", "streetAddress", "postalCode", "geo", "latitude", "longitude", "hasMap", "GeoCoordinates", "PostalAddress"}
EXTENSIONES = (".html", ".xml", ".txt", ".json", ".css", ".js", ".webmanifest", ".svg")


def normalizar(txt):
    return " ".join(re.sub(r"[^a-z0-9]+", " ", txt.lower()).split())


def huella(par):
    return hashlib.sha256((SAL + "|" + normalizar(par)).encode()).hexdigest()


def _huellas_presentes(txt):
    t = normalizar(txt).split()
    return any(huella(a + " " + b) in HUELLAS for a, b in zip(t, t[1:]))


def _claves(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            if k == "@type":
                for t in (v if isinstance(v, list) else [v]):
                    yield t
            yield from _claves(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _claves(v)


def revisar_texto(txt, publicar_direccion=False):
    """Devuelve una lista de hallazgos (sin repetir el dato encontrado)."""
    if publicar_direccion:
        return []
    hallazgos = []
    if RE_CALLE.search(txt):
        hallazgos.append("dirección postal (número + calle)")
    if RE_ESTADO_ZIP.search(txt):
        hallazgos.append("estado + código postal")
    if RE_COORD.search(txt):
        hallazgos.append("coordenadas geográficas")
    if _huellas_presentes(txt):
        hallazgos.append("domicilio retirado (huella)")
    privado = os.environ.get("GALLARDO_DOMICILIO_PRIVADO", "").strip()
    if privado and normalizar(privado) in normalizar(txt):
        hallazgos.append("domicilio retirado (comprobación privada)")
    for bloque in RE_LD.findall(txt):
        try:
            datos = json.loads(bloque)
        except ValueError:
            hallazgos.append("JSON-LD inválido")
            continue
        malas = sorted(set(_claves(datos)) & CLAVES_LD_PROHIBIDAS)
        if malas:
            hallazgos.append("JSON-LD con " + ", ".join(malas))
    return hallazgos


def revisar_carpeta(carpeta, publicar_direccion=False):
    """Revisa todos los archivos de texto de una salida. Devuelve [(ruta relativa, hallazgo)]."""
    res = []
    for raiz, _, archivos in os.walk(carpeta):
        for a in archivos:
            if not a.endswith(EXTENSIONES) and a not in ("CNAME",):
                continue
            ruta = os.path.join(raiz, a)
            with open(ruta, encoding="utf-8", errors="replace") as f:
                txt = f.read()
            for h in revisar_texto(txt, publicar_direccion):
                res.append((os.path.relpath(ruta, carpeta), h))
    return res
