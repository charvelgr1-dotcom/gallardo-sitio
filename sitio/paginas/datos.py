"""Convierte los registros publicados en entradas del registro de páginas."""
from ..bloques import renderizar, BLOQUES
from .. import divisiones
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


def entradas(publicables, sitio=None):
    """Devuelve [(ruta, (titulo, descripcion, cuerpo, activa), meta)] en orden de sitio.

    sitio (Fase 3.4.2): catálogo, zonas y registros publicados, para los bloques de servicio y proyectos."""
    ctx = {r["id"]: r for r in publicables}
    ctx["_sitio"] = sitio or {"catalogo": {}, "zonas": {"condados": {}, "comunidades": {}}, "publicados": publicables}
    ordenados = sorted(publicables, key=lambda r: (_rango(r["tipo"]), r["orden"]))
    salida = []
    for rec in ordenados:
        # Fase 3.4.5: en una página de división activa se añaden anclas del menú y, si hay fotos suficientes, la galería.
        cuerpo = divisiones.cuerpo(rec, dict(ctx, _actual=rec), BLOQUES, renderizar)
        valor = (rec["seo"]["title"], rec["seo"]["description"], cuerpo, rec["ruta"])
        meta = {"indexable": rec["indexable"], "nombre": rec.get("migas") or rec["h1"],
                "lastmod": rec["fecha_modificacion"], "tipo": rec["tipo"], "padre": rec.get("padre"), "schema": rec.get("schema"),
                "servicio_schema": rec.get("servicio_schema"),
                "imagen": _primera_imagen(rec["secciones"]),
                "ciudad": [rec["nombre"], rec["region"], rec["slug"]] if rec["tipo"] == "ciudad" else None}
        salida.append((rec["ruta"], valor, meta))
    return salida
