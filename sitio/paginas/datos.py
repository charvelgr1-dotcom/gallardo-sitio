"""Convierte los registros publicados en entradas del registro de páginas."""
from ..bloques import renderizar
from ..contenido import COLECCIONES


def _rango(tipo):
    return next(v["rango"] for v in COLECCIONES.values() if v["tipo"] == tipo)


def _primera_imagen(o):
    """Primera foto del contenido de la página (imagen representativa para el JSON-LD)."""
    if isinstance(o, dict):
        if isinstance(o.get("archivo"), str):
            return o["archivo"]
        o = list(o.values())
    if isinstance(o, list):
        for v in o:
            r = _primera_imagen(v)
            if r:
                return r
    return None


def entradas(publicables):
    """Devuelve [(ruta, (titulo, descripcion, cuerpo, activa), meta)] en orden de sitio."""
    ctx = {r["id"]: r for r in publicables}
    ordenados = sorted(publicables, key=lambda r: (_rango(r["tipo"]), r["orden"]))
    salida = []
    for rec in ordenados:
        cuerpo = renderizar(rec["secciones"], ctx)
        valor = (rec["seo"]["title"], rec["seo"]["description"], cuerpo, rec["ruta"])
        meta = {"indexable": rec["indexable"], "nombre": rec.get("migas") or rec["h1"],
                "lastmod": rec["fecha_modificacion"], "tipo": rec["tipo"], "schema": rec.get("schema"),
                "imagen": _primera_imagen(rec["secciones"])}
        salida.append((rec["ruta"], valor, meta))
    return salida
