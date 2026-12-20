"""Arquitectura de proyectos, catálogo de servicios y zonas (Fase 3.4.2).

Un proyecto publicado (contenido/proyectos/*.json) lleva un objeto "proyecto" con:
  servicio, subservicio (opcional), ciudad (comunidad autorizada de zonas.json), fecha (AAAA-MM o AAAA-MM-DD),
  descripcion, fotos (opcional), permiso_publicacion y servicios_relacionados (opcional).
Condado y estado se derivan de la ciudad; si se escriben, deben coincidir.

Privacidad: un proyecto nunca guarda dirección, cliente, teléfono, correo, precio, cuadrilla, camión,
coordenadas ni identificadores internos (Jobber/CrewDay). Si aparece uno de esos campos, el build se detiene.
La salida completa sigue pasando por sitio/privacidad.py antes de escribirse.

Este módulo no se conecta a CrewDay. El intercambio futuro se describe en
contenido/esquemas/crewday-intercambio.schema.json.
"""
import json
import os
import re

RE_FECHA_PROYECTO = re.compile(r"^\d{4}-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?$")
CAMPOS_PRIVADOS = {
    "direccion", "address", "street", "streetaddress", "calle", "numero_casa", "codigo_postal", "zip", "postalcode",
    "cliente", "nombre_cliente", "customer", "client", "telefono", "phone", "email", "correo",
    "precio", "price", "costo", "cost", "total", "factura", "invoice",
    "cuadrilla", "crew", "camion", "truck", "equipo_id", "empleado", "employee",
    "coordenadas", "coordinates", "lat", "lng", "lon", "latitud", "longitud", "geo",
    "notas_internas", "internal_notes", "jobber_id", "crewday_id", "job_id", "visit_id",
}
OBLIGATORIOS = ["servicio", "ciudad", "fecha", "descripcion", "permiso_publicacion"]


def _leer(ruta):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def cargar_catalogo(carpeta):
    ruta = os.path.join(carpeta, "catalogo-servicios.json")
    if not os.path.isfile(ruta):
        return {}
    return {s["id"]: s for s in _leer(ruta).get("servicios", [])}


def cargar_zonas(carpeta):
    ruta = os.path.join(carpeta, "zonas.json")
    if not os.path.isfile(ruta):
        return {"condados": {}, "comunidades": {}}
    d = _leer(ruta)
    return {"condados": {c["id"]: c for c in d.get("condados", [])},
            "comunidades": {c["id"]: c for c in d.get("comunidades", [])}}


def claves_privadas(obj, camino=""):
    """Devuelve las rutas de campos privados encontrados (sin sus valores)."""
    hallados = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if str(k).lower() in CAMPOS_PRIVADOS:
                hallados.append(f"{camino}{k}")
            hallados += claves_privadas(v, f"{camino}{k}.")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hallados += claves_privadas(v, f"{camino}{i}.")
    return hallados


def validar_zonas(zonas, informe):
    for cid, c in zonas["comunidades"].items():
        if c.get("condado") not in zonas["condados"]:
            informe.error("zonas.json", f"comunidad {cid}: condado desconocido '{c.get('condado')}'")
        if not isinstance(c.get("autorizada"), bool):
            informe.error("zonas.json", f"comunidad {cid}: 'autorizada' debe ser true o false")
    for k in claves_privadas(zonas):
        informe.error("zonas.json", f"campo privado no permitido: {k}")


def validar_catalogo(catalogo, paginas_servicio, informe):
    for sid, s in catalogo.items():
        pag = s.get("pagina")
        if pag is not None and pag not in paginas_servicio:
            informe.error("catalogo-servicios.json", f"{sid}: la página '{pag}' no existe en contenido/servicios")


def _validar_foto(origen, f, carpeta_fotos, informe):
    for campo in ("archivo", "alt", "ancho", "alto"):
        if f.get(campo) in (None, ""):
            informe.error(origen, f"foto de proyecto sin '{campo}'")
            return False
    if not all(isinstance(f[d], int) and f[d] > 0 for d in ("ancho", "alto")):
        informe.error(origen, "foto de proyecto: ancho y alto deben ser enteros positivos")
        return False
    if f.get("revisada_privacidad") is not True:
        informe.error(origen, f"foto {f['archivo']}: falta 'revisada_privacidad': true (sin placas, números de casa ni caras)")
        return False
    if carpeta_fotos and not os.path.isfile(os.path.join(carpeta_fotos, f["archivo"])):
        informe.error(origen, f"foto de proyecto inexistente en fotos/: {f['archivo']}")
        return False
    return True


def validar_proyecto(origen, rec, catalogo, zonas, informe, carpeta_fotos=None):
    """Valida el objeto 'proyecto'. Obligatorio para proyectos que no son borrador."""
    privados = claves_privadas(rec)
    for k in privados:
        informe.error(origen, f"campo privado no permitido en un proyecto: {k}")
    p = rec.get("proyecto")
    if rec.get("estado") == "draft" and not p:
        return not privados
    if not isinstance(p, dict):
        informe.error(origen, "falta el objeto 'proyecto' (servicio, ciudad, fecha, descripcion, permiso_publicacion)")
        return False
    ok = not privados
    faltan = [c for c in OBLIGATORIOS if p.get(c) in (None, "", [], {})]
    if faltan:
        informe.error(origen, f"proyecto incompleto, faltan: {', '.join(faltan)}")
        return False
    srv = catalogo.get(p["servicio"])
    if not srv:
        informe.error(origen, f"servicio desconocido '{p['servicio']}' (ver catalogo-servicios.json)")
        ok = False
    elif p.get("subservicio") and p["subservicio"] not in {x["id"] for x in srv.get("subservicios", [])}:
        informe.error(origen, f"subservicio '{p['subservicio']}' no pertenece a '{p['servicio']}'")
        ok = False
    ciudad = zonas["comunidades"].get(p["ciudad"])
    if not ciudad:
        informe.error(origen, f"ciudad desconocida '{p['ciudad']}' (ver zonas.json)")
        ok = False
    elif ciudad.get("autorizada") is not True:
        informe.error(origen, f"la ciudad '{p['ciudad']}' no está autorizada para publicarse")
        ok = False
    else:
        condado = zonas["condados"][ciudad["condado"]]
        if p.get("condado") and p["condado"] != condado["id"]:
            informe.error(origen, f"condado '{p['condado']}' no corresponde a {ciudad['nombre']}")
            ok = False
        if p.get("estado") and p["estado"] != condado["estado"]:
            informe.error(origen, f"estado '{p['estado']}' no corresponde a {ciudad['nombre']}")
            ok = False
    if not RE_FECHA_PROYECTO.match(str(p["fecha"])):
        informe.error(origen, "fecha del proyecto debe ser AAAA-MM o AAAA-MM-DD")
        ok = False
    permiso = p["permiso_publicacion"]
    if not isinstance(permiso, dict) or permiso.get("otorgado") is not True or not permiso.get("fecha") or not permiso.get("fuente"):
        if rec.get("estado") == "published":
            informe.error(origen, "proyecto publicado sin permiso de publicación (otorgado: true, fecha y fuente)")
            ok = False
        else:
            informe.aviso(origen, "proyecto sin permiso de publicación: no podrá publicarse")
    for sid in p.get("servicios_relacionados", []):
        if sid not in catalogo:
            informe.error(origen, f"servicio relacionado desconocido '{sid}'")
            ok = False
    for f in p.get("fotos", []):
        ok = _validar_foto(origen, f, carpeta_fotos, informe) and ok
    return ok


def validar(validos, carpeta, informe, carpeta_fotos):
    """Valida catálogo, zonas y todos los proyectos no borrador. Devuelve (catalogo, zonas)."""
    catalogo, zonas = cargar_catalogo(carpeta), cargar_zonas(carpeta)
    paginas = {r["slug"] for r in validos if r.get("tipo") == "servicio"}
    validar_catalogo(catalogo, paginas, informe)
    validar_zonas(zonas, informe)
    for rec in validos:
        if rec.get("tipo") == "proyecto":
            validar_proyecto(rec.get("_origen", rec.get("id")), rec, catalogo, zonas, informe, carpeta_fotos)
    return catalogo, zonas


# ---- Consultas usadas por los bloques ----

def ruta_servicio(sid, catalogo, publicados):
    """Ruta de la página del servicio si está publicada; None si no existe (así nunca se enlaza una página futura)."""
    srv = catalogo.get(sid) or {}
    pag = srv.get("pagina")
    for r in publicados:
        if r.get("tipo") == "servicio" and r.get("slug") == pag:
            return r["ruta"]
    return None


def ficha(rec, catalogo, zonas):
    """Datos públicos normalizados de un proyecto publicado (sin nada privado)."""
    p = rec.get("proyecto") or {}
    ciudad = zonas["comunidades"].get(p.get("ciudad"), {})
    condado = zonas["condados"].get(ciudad.get("condado"), {})
    srv = catalogo.get(p.get("servicio"), {})
    sub = next((x["nombre"] for x in srv.get("subservicios", []) if x["id"] == p.get("subservicio")), None)
    return {"ciudad": ciudad.get("nombre"), "condado": condado.get("nombre"), "estado": condado.get("estado"),
            "servicio": srv.get("nombre"), "servicio_id": p.get("servicio"), "subservicio": sub,
            "fecha": p.get("fecha"), "ciudad_id": p.get("ciudad")}


def proyectos_publicados(publicados):
    return [r for r in publicados if r.get("tipo") == "proyecto" and r.get("proyecto")]


def proyectos_de_servicio(sid, publicados):
    """Proyectos publicados cuyo servicio principal o relacionado es sid, del más reciente al más antiguo."""
    lista = [r for r in proyectos_publicados(publicados)
             if r["proyecto"].get("servicio") == sid or sid in r["proyecto"].get("servicios_relacionados", [])]
    return sorted(lista, key=lambda r: (r["proyecto"].get("servicio") != sid, _negativo(r["proyecto"]["fecha"])))


def _negativo(fecha):
    # Fechas inválidas ya generan un error de validación; aquí solo se evita que el orden falle.
    return tuple(-int(x) if x.isdigit() else 0 for x in str(fecha).split("-"))


def servicio_de_pagina(rec, catalogo):
    """Id del catálogo que corresponde a una página de servicio (por su slug)."""
    return next((sid for sid, s in catalogo.items() if s.get("pagina") == rec.get("slug")), None)
