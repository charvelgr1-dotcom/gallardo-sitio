"""Carga y valida el contenido de contenido/ antes de generar el sitio.

Reglas principales (detalle en CONTENT-GUIDE.md):
- Cada registro tiene un estado: draft, pending_review, approved, published o archived.
  Solo published aparece en el sitio público y en el sitemap (si es indexable).
- Los registros draft pueden estar incompletos. Los demás deben cumplir los campos obligatorios.
- Los errores bloquean el build. Los avisos (por ejemplo, datos pendientes de verificar) no lo bloquean.
- Los registros con "ficticio": true son datos de prueba. Nunca se generan en docs/ ni en vista-previa/.
"""
import glob
import json
from datetime import date
import os
import re

from .bloques import CAMPOS_SECCION, BLOQUES

ESTADOS = {"draft", "pending_review", "approved", "published", "archived"}
ESTADOS_COMPLETOS = {"pending_review", "approved", "published"}  # exigen registro completo
ESTADO_VERIFICADA = "verificada"
ESTADOS_VERIFICACION = {"verificada", "no_verificada"}

# Carpeta -> tipo de registro, con su prefijo de ruta pública y su orden en el sitio.
COLECCIONES = {
    "servicios": {"tipo": "servicio", "prefijo": "/", "rango": 1},
    "proyectos": {"tipo": "proyecto", "prefijo": "/project-showcases/", "rango": 2},
    "ciudades": {"tipo": "ciudad", "prefijo": "/areas/", "rango": 3},
    "articulos": {"tipo": "articulo", "prefijo": "/articles/", "rango": 4},
    "paginas": {"tipo": "pagina", "prefijo": "/", "rango": 5},
}
CAMPOS_TIPO = {
    "servicio": [],
    "proyecto": [],
    "ciudad": ["nombre", "condado", "region"],
    "articulo": ["fecha_publicacion"],
    "pagina": [],
}
CAMPOS_BASE = ["id", "tipo", "slug", "estado", "indexable", "fecha_modificacion", "seo", "secciones", "orden"]
RE_SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
RE_FECHA = re.compile(r"^\d{4}-\d{2}-\d{2}$")
RUTAS_FIJAS = {"/": "inicio", "/get-an-estimate": "estimado", "/thank-you": "gracias",
               "/privacy-policy": "privacidad", "/terms-and-conditions": "terminos"}


class Informe:
    def __init__(self):
        self.errores = []
        self.avisos = []

    def error(self, origen, msg):
        self.errores.append(f"{origen}: {msg}")

    def aviso(self, origen, msg):
        self.avisos.append(f"{origen}: {msg}")


def _leer_json(ruta):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def cargar_registros(carpeta, informe):
    """Lee todos los JSON de las colecciones. Devuelve lista de (origen, registro)."""
    registros = []
    for nombre, meta in COLECCIONES.items():
        dirc = os.path.join(carpeta, nombre)
        if not os.path.isdir(dirc):
            continue
        for archivo in sorted(os.listdir(dirc)):
            if not archivo.endswith(".json"):
                continue
            origen = f"{nombre}/{archivo}"
            try:
                registros.append((origen, _leer_json(os.path.join(dirc, archivo))))
            except ValueError as ex:
                informe.error(origen, f"JSON no válido ({ex})")
    return registros


def ruta_de(rec):
    if rec.get("ruta"):
        return rec["ruta"]
    return COLECCIONES[next(k for k, v in COLECCIONES.items() if v["tipo"] == rec["tipo"])]["prefijo"] + rec.get("slug", "")


def _campos_obligatorios(rec):
    return CAMPOS_BASE + CAMPOS_TIPO.get(rec.get("tipo"), [])


def _imagenes_de(s):
    """Todas las imágenes que usa una sección, incluidas las fotos de cada estación de la línea de tiempo."""
    imgs = ([s["imagen"]] if "imagen" in s else []) + list(s.get("imagenes", []))
    for est in s.get("estaciones", []):
        imgs += list(est.get("fotos", []))
    return imgs


def _validar_linea_tiempo(origen, s, numero, informe):
    """Estructura de cada estación y dimensiones de cada foto (para reservar espacio y evitar saltos)."""
    if not s["estaciones"]:
        informe.error(origen, f"sección {numero} (linea_tiempo): sin estaciones")
        return False
    for j, est in enumerate(s["estaciones"], 1):
        for campo in ("numero", "titulo", "parrafos"):
            if not est.get(campo):
                informe.error(origen, f"sección {numero}, estación {j}: falta '{campo}'")
                return False
        for f in est.get("fotos", []):
            for campo in ("archivo", "alt", "ancho", "alto"):
                if f.get(campo) in (None, ""):
                    informe.error(origen, f"sección {numero}, estación {j}: foto sin '{campo}'")
                    return False
            if not (isinstance(f["ancho"], int) and isinstance(f["alto"], int) and f["ancho"] > 0 and f["alto"] > 0):
                informe.error(origen, f"sección {numero}, estación {j}: ancho y alto deben ser enteros positivos")
                return False
    return True


def _validar_fotos(origen, fotos, numero, informe):
    """Fotos de una sección de capacidad: alt y dimensiones enteros positivos."""
    for f in fotos:
        for campo in ("archivo", "alt", "ancho", "alto"):
            if campo not in f or f[campo] in (None, ""):
                informe.error(origen, f"sección {numero} (capacidad): foto sin '{campo}'")
                return False
        if not all(isinstance(f[d], int) and f[d] > 0 for d in ("ancho", "alto")):
            informe.error(origen, f"sección {numero} (capacidad): ancho y alto deben ser enteros positivos")
            return False
    return True


def validar_registro(origen, rec, informe, carpeta_fotos):
    """Valida un registro individual. Devuelve True si puede publicarse."""
    if not isinstance(rec, dict):
        informe.error(origen, "el registro no es un objeto JSON")
        return False
    for campo in ["id", "tipo", "slug", "estado"]:
        if not rec.get(campo):
            informe.error(origen, f"falta el campo obligatorio '{campo}'")
            return False
    if rec["estado"] not in ESTADOS:
        informe.error(origen, f"estado no válido '{rec['estado']}'")
        return False
    if not RE_SLUG.match(rec["slug"]):
        informe.error(origen, f"slug no válido '{rec['slug']}' (usa minúsculas, números y guiones)")
        return False
    completo = rec["estado"] != "draft"
    if completo:
        faltan = [c for c in _campos_obligatorios(rec) if c not in rec or rec[c] in (None, "", [], {})]
        if faltan:
            informe.error(origen, f"registro incompleto, faltan: {', '.join(faltan)}")
            return False
    if rec.get("fecha_modificacion") and not RE_FECHA.match(str(rec["fecha_modificacion"])):
        informe.error(origen, "fecha_modificacion debe tener formato AAAA-MM-DD")
        return False
    if completo:
        if not isinstance(rec["secciones"], list) or not rec["secciones"]:
            informe.error(origen, "secciones debe ser una lista no vacía")
            return False
        for i, s in enumerate(rec["secciones"]):
            tipo = s.get("tipo") if isinstance(s, dict) else None
            if tipo not in BLOQUES:
                informe.error(origen, f"sección {i + 1}: tipo desconocido '{tipo}'")
                return False
            faltan = [c for c in CAMPOS_SECCION.get(tipo, []) if c not in s]
            if faltan:
                informe.error(origen, f"sección {i + 1} ({tipo}): faltan campos {', '.join(faltan)}")
                return False
            if tipo == "linea_tiempo" and not _validar_linea_tiempo(origen, s, i + 1, informe):
                return False
            if tipo == "capacidad" and not _validar_fotos(origen, s.get("fotos", []), i + 1, informe):
                return False
            for img in _imagenes_de(s) + (s.get("fotos", []) if tipo == "capacidad" else []):
                if not os.path.isfile(os.path.join(carpeta_fotos, img["archivo"])):
                    informe.error(origen, f"imagen inexistente en fotos/: {img['archivo']}")
                    return False
        if not isinstance(rec["indexable"], bool):
            informe.error(origen, "indexable debe ser true o false")
            return False
    # Datos pendientes de verificar: aviso, no bloquea.
    for dato, info in (rec.get("verificacion") or {}).items():
        if info.get("estado") != "confirmada":
            informe.aviso(origen, f"dato sin verificar: {dato} ({info.get('nota', 'pendiente')})")
    return True


DIAS_AVISO_CALIFICACION = 60


def _slugs_servicios(carpeta_contenido):
    slugs = set()
    for ruta in glob.glob(os.path.join(carpeta_contenido, "servicios", "*.json")):
        try:
            slugs.add(_leer_json(ruta).get("slug"))
        except (OSError, ValueError):
            pass
    return slugs


def _validar_relacion_resena(t, tid, servicios_validos, informe):
    """Servicios relacionados existentes y fecha de reseña con formato AAAA-MM-DD."""
    rel = t.get("servicios", [])
    if not servicios_validos:
        return  # sin carpeta de servicios (pruebas aisladas): no hay contra qué comprobar
    if not isinstance(rel, list):
        informe.error("resenas.json", f"{tid}: servicios debe ser una lista")
        return
    for slug in rel:
        if slug not in servicios_validos:
            informe.error("resenas.json", f"{tid}: servicio relacionado desconocido '{slug}'")
    if t.get("fecha_resena") and not RE_FECHA.match(str(t["fecha_resena"])):
        informe.error("resenas.json", f"{tid}: fecha_resena con formato inválido")


def validar_testimonios(ruta_resenas, informe, hoy=None):
    """Valida reseñas y calificaciones. Las no verificadas se conservan pero no se muestran.

    Una calificación verificada con más de DIAS_AVISO_CALIFICACION días desde su verificación
    genera un aviso interno. No bloquea el build.
    """
    try:
        datos = _leer_json(ruta_resenas)
    except (OSError, ValueError) as ex:
        informe.error("resenas.json", f"no se puede leer ({ex})")
        return
    hoy = hoy or date.today()
    plataformas = datos.get("plataformas", {})
    for nombre_p, p in plataformas.items():
        cal = p.get("calificacion", {})
        if cal.get("estado_verificacion") not in ESTADOS_VERIFICACION:
            informe.error("resenas.json", f"plataforma {nombre_p}: estado_verificacion no válido")
        if cal.get("estado_verificacion") == ESTADO_VERIFICADA:
            fecha = cal.get("fecha_verificacion")
            if not fecha:
                informe.error("resenas.json", f"calificación de {nombre_p} verificada sin fecha_verificacion")
            elif not RE_FECHA.match(fecha):
                informe.error("resenas.json", f"calificación de {nombre_p}: fecha_verificacion con formato inválido")
            else:
                dias = (hoy - date.fromisoformat(fecha)).days
                if dias > DIAS_AVISO_CALIFICACION:
                    informe.aviso("resenas.json", f"calificación de {nombre_p} sin actualizar desde hace {dias} días "
                                  f"(verificada {fecha}); revisar Google Business Profile")
        else:
            informe.aviso("resenas.json", f"calificación de {nombre_p} no verificada: oculta")
    servicios_validos = _slugs_servicios(os.path.dirname(ruta_resenas))
    ids = set()
    for t in datos.get("testimonios", []):
        tid = t.get("id", "(sin id)")
        if tid in ids:
            informe.error("resenas.json", f"id de testimonio duplicado: {tid}")
        ids.add(tid)
        faltan = [c for c in ["id", "nombre", "texto", "fuente", "estado_verificacion", "plataforma"] if not t.get(c)]
        if faltan:
            informe.error("resenas.json", f"testimonio {tid}: faltan {', '.join(faltan)}")
        if t.get("plataforma") and t["plataforma"] not in plataformas:
            informe.error("resenas.json", f"testimonio {tid}: plataforma desconocida '{t['plataforma']}'")
        if t.get("estado_verificacion") not in ESTADOS_VERIFICACION:
            informe.error("resenas.json", f"testimonio {tid}: estado_verificacion no válido")
        if t.get("estado_verificacion") == ESTADO_VERIFICADA and not t.get("fecha_verificacion"):
            informe.error("resenas.json", f"testimonio {tid} verificado sin fecha_verificacion")
        if t.get("estado_verificacion") != ESTADO_VERIFICADA:
            informe.aviso("resenas.json", f"testimonio {tid} no verificado: oculto hasta verificarse")
        _validar_relacion_resena(t, tid, servicios_validos, informe)
    for pend in datos.get("pendientes", []):
        if pend.get("estado") != "pendiente_texto":
            informe.error("resenas.json", f"pendiente {pend.get('id')}: estado no válido")
        if "texto" in pend:
            informe.error("resenas.json", f"pendiente {pend.get('id')}: no debe tener texto hasta verificarse")
        if pend.get("plataforma") and pend["plataforma"] not in plataformas:
            informe.error("resenas.json", f"pendiente {pend.get('id')}: plataforma desconocida '{pend['plataforma']}'")
        _validar_relacion_resena(pend, pend.get("id"), servicios_validos, informe)


def construir_indice(carpeta, informe, carpeta_fotos, rutas_fijas=RUTAS_FIJAS):
    """Valida todos los registros y devuelve los publicables.

    Devuelve (publicables, todos_por_id). publicables es una lista de registros con estado published,
    ya normalizados (con 'ruta', 'h1' y 'resumen'), en el orden de colección.
    """
    registros = cargar_registros(carpeta, informe)
    validos = []
    ids, slugs, rutas = {}, {}, dict(rutas_fijas)
    for origen, rec in registros:
        if not validar_registro(origen, rec, informe, carpeta_fotos):
            continue
        if rec.get("id") in ids:
            informe.error(origen, f"id duplicado '{rec['id']}' (también en {ids[rec['id']]})")
            continue
        clave_slug = (rec["tipo"], rec["slug"])
        if clave_slug in slugs:
            informe.error(origen, f"slug duplicado '{rec['slug']}' para {rec['tipo']} (también en {slugs[clave_slug]})")
            continue
        ruta = ruta_de(rec)
        if ruta in rutas and rec["estado"] != "draft":
            informe.error(origen, f"URL duplicada {ruta} (también en {rutas[ruta]})")
            continue
        ids[rec["id"]] = origen
        slugs[clave_slug] = origen
        if rec["estado"] != "draft":
            rutas[ruta] = origen
        rec["_origen"] = origen
        rec["_ruta"] = ruta
        validos.append(rec)

    publicables = []
    for rec in validos:
        if rec["estado"] != "published":
            continue
        rec["ruta"] = rec["_ruta"]
        rec["h1"] = _h1(rec)
        rec["resumen"] = rec["seo"]["description"]
        publicables.append(rec)
    revisar_duplicados(publicables, informe)
    por_id = {r["id"]: r for r in validos}
    # Integridad de referencias: relacionados deben existir; si no están publicados, aviso.
    for rec in validos:
        for s in rec.get("secciones", []):
            if s.get("tipo") == "relacionados":
                for ref in s.get("ids", []):
                    if ref not in por_id:
                        informe.error(rec["_origen"], f"referencia inexistente: {ref}")
                    elif por_id[ref]["estado"] != "published":
                        informe.aviso(rec["_origen"], f"referencia a contenido no publicado: {ref}")
    return publicables, por_id


def _textos_de(rec):
    """Textos propios de una página (párrafos, respuestas de FAQ) para detectar repetición."""
    textos = []
    for sec in rec.get("secciones", []):
        if sec.get("tipo") in ("texto_imagen", "texto"):
            textos += [p["texto"] if isinstance(p, dict) else p for p in sec.get("parrafos", [])]
        if sec.get("tipo") == "faqs":
            textos += [i["respuesta"] for i in sec.get("items", [])]
    return [t.strip() for t in textos if len(t.strip()) >= 80]


def revisar_duplicados(publicables, informe, umbral_parrafos=2):
    """Detecta contenido repetido entre páginas publicadas.

    - Título SEO repetido: error (bloquea).
    - Descripción repetida: aviso.
    - Párrafo idéntico (80+ caracteres) en varias páginas: aviso con el número de páginas.
    - Página con menos de `umbral_parrafos` textos propios: aviso de contenido delgado.
    """
    titulos, descripciones = {}, {}
    parrafos = {}
    for rec in publicables:
        origen = rec["_origen"]
        titulos.setdefault(rec["seo"]["title"], []).append(origen)
        descripciones.setdefault(rec["seo"]["description"], []).append(origen)
        propios = _textos_de(rec)
        for t in set(propios):
            parrafos.setdefault(t, []).append(origen)
        if len(set(propios)) < umbral_parrafos:
            informe.aviso(origen, f"contenido delgado: {len(set(propios))} texto(s) propio(s)")
    for titulo, origenes in titulos.items():
        if len(origenes) > 1:
            informe.error(origenes[0], f"título SEO duplicado en {len(origenes)} páginas: {titulo!r}")
    for desc, origenes in descripciones.items():
        if len(origenes) > 1:
            informe.aviso(origenes[0], f"descripción repetida en {len(origenes)} páginas")
    repetidos = {t: o for t, o in parrafos.items() if len(o) > 1}
    if repetidos:
        informe.aviso("contenido", f"{len(repetidos)} párrafo(s) repetido(s) entre páginas")
    return len(repetidos)


def _h1(rec):
    for s in rec.get("secciones", []):
        if s.get("tipo") in ("hero", "cabecera"):
            return s["titulo"]
    return rec["seo"]["title"]


# ---- Estadísticas públicas (Fase 2.2) ----
TIPOS_INDICADOR = {"umbral", "anios_experiencia", "calificacion"}
ICONOS_INDICADOR = {"pasto", "cal", "chat", "hoja", "equipo", "cuadrilla", "esc", "casa", "rayo"}
CAMPOS_BASE_INDICADOR = ["id", "tipo", "etiqueta", "icono", "orden", "visibilidad", "prefijo", "sufijo", "decimales", "animacion"]
# Privacidad empresarial: estos campos nunca pueden existir en el registro público.
CAMPOS_PROHIBIDOS_INDICADOR = {"empleados", "cuadrillas", "camiones", "trailers", "mowers", "maquinaria",
                               "clientes", "clientes_recurrentes", "servicios_reales", "volumen", "ingresos",
                               "costos", "margen", "utilidad", "facturas", "metas"}


def validar_estadisticas(ruta, informe, hoy=None):
    """Valida contenido/estadisticas.json. Un indicador publicado exige estar verificado."""
    try:
        datos = _leer_json(ruta)
    except (OSError, ValueError) as err:
        informe.error(ruta, f"no se pudo leer: {err}")
        return False
    indicadores = datos.get("indicadores") if isinstance(datos, dict) else None
    if not isinstance(indicadores, list):
        informe.error(ruta, "indicadores debe ser una lista")
        return False
    ok, ids, ordenes = True, set(), set()
    for ind in indicadores:
        origen = f"estadisticas:{ind.get('id', '?')}"
        faltan = [c for c in CAMPOS_BASE_INDICADOR if c not in ind]
        if faltan:
            informe.error(origen, f"faltan campos {', '.join(faltan)}")
            ok = False
            continue
        prohibidos = sorted(set(ind) & CAMPOS_PROHIBIDOS_INDICADOR)
        if prohibidos:
            informe.error(origen, f"campo operativo no permitido en el sitio público: {', '.join(prohibidos)}")
            ok = False
        if ind["id"] in ids:
            informe.error(origen, "id duplicado")
            ok = False
        ids.add(ind["id"])
        if ind["orden"] in ordenes:
            informe.error(origen, f"orden duplicado: {ind['orden']}")
            ok = False
        ordenes.add(ind["orden"])
        if ind["tipo"] not in TIPOS_INDICADOR:
            informe.error(origen, f"tipo no válido '{ind['tipo']}'")
            ok = False
            continue
        if ind["visibilidad"] not in {"publica", "oculta"}:
            informe.error(origen, f"visibilidad no válida '{ind['visibilidad']}'")
            ok = False
        if ind["icono"] not in ICONOS_INDICADOR:
            informe.error(origen, f"icono no válido '{ind['icono']}'")
            ok = False
        if ind["tipo"] == "calificacion":
            continue  # su valor viene de resenas.json; su verificación también
        estado = ind.get("estado_verificacion")
        if estado not in {"pendiente", "verificada"}:
            informe.error(origen, "estado_verificacion debe ser 'pendiente' o 'verificada'")
            ok = False
            continue
        if estado == "verificada" and not (ind.get("fecha_verificacion") and RE_FECHA.match(str(ind["fecha_verificacion"]))):
            informe.error(origen, "un indicador verificado necesita fecha_verificacion AAAA-MM-DD")
            ok = False
        if estado == "pendiente":
            informe.aviso(origen, "pendiente de verificación: no se publica mientras esté oculto")
        if ind["visibilidad"] == "publica" and estado != "verificada":
            informe.error(origen, "no puede ser público sin estar verificado")
            ok = False
        if ind["tipo"] == "umbral" and not isinstance(ind.get("valor_publico"), int):
            informe.error(origen, "un indicador de umbral necesita valor_publico entero")
            ok = False
        if ind["tipo"] == "anios_experiencia" and not isinstance(ind.get("anio_inicio"), int):
            informe.error(origen, "anios_experiencia necesita anio_inicio entero")
            ok = False
    return ok


# ---- Reconocimientos (Fase 2.3) ----
ESTADOS_RECONOCIMIENTO = {"verificada", "confirmada_propietario", "pendiente"}
CAMPOS_RECONOCIMIENTO = ["id", "plataforma", "nombre", "anio", "imagen_oficial", "fuente", "url_referencia",
                         "fecha_verificacion", "estado_verificacion", "visibilidad", "orden"]


def validar_reconocimientos(ruta, informe, carpeta_fotos=None):
    """Un reconocimiento público debe estar verificado o confirmado por el propietario, con fecha.
    Una imagen oficial debe existir y tener alt y dimensiones."""
    try:
        datos = _leer_json(ruta)
    except (OSError, ValueError) as err:
        informe.error(ruta, f"no se pudo leer: {err}")
        return False
    lista = datos.get("reconocimientos") if isinstance(datos, dict) else None
    if not isinstance(lista, list):
        informe.error(ruta, "reconocimientos debe ser una lista")
        return False
    ok, ids, ordenes = True, set(), set()
    for r in lista:
        origen = f"reconocimientos:{r.get('id', '?')}"
        faltan = [c for c in CAMPOS_RECONOCIMIENTO if c not in r]
        if faltan:
            informe.error(origen, f"faltan campos {', '.join(faltan)}")
            ok = False
            continue
        if r["id"] in ids:
            informe.error(origen, "id duplicado"); ok = False
        ids.add(r["id"])
        if r["orden"] in ordenes:
            informe.error(origen, f"orden duplicado: {r['orden']}"); ok = False
        ordenes.add(r["orden"])
        if r["estado_verificacion"] not in ESTADOS_RECONOCIMIENTO:
            informe.error(origen, f"estado_verificacion no válido '{r['estado_verificacion']}'"); ok = False
        if r["visibilidad"] not in {"publica", "oculta"}:
            informe.error(origen, f"visibilidad no válida '{r['visibilidad']}'"); ok = False
        if not isinstance(r["anio"], int):
            informe.error(origen, "anio debe ser entero"); ok = False
        if r["visibilidad"] == "publica":
            if r["estado_verificacion"] == "pendiente":
                informe.error(origen, "no puede ser público mientras esté pendiente de verificación"); ok = False
            elif not (r["fecha_verificacion"] and RE_FECHA.match(str(r["fecha_verificacion"]))):
                informe.error(origen, "un reconocimiento público necesita fecha_verificacion AAAA-MM-DD"); ok = False
        if r["estado_verificacion"] == "pendiente":
            informe.aviso(origen, "pendiente de verificación: oculto")
        if r["url_referencia"] and not str(r["url_referencia"]).startswith("https://"):
            informe.error(origen, "url_referencia debe empezar por https://"); ok = False
        im = r["imagen_oficial"]
        if im is None:
            if r["visibilidad"] == "publica":
                informe.aviso(origen, "insignia oficial pendiente: se muestra tarjeta tipográfica")
        else:
            if not all(im.get(c) for c in ("archivo", "alt", "ancho", "alto")):
                informe.error(origen, "imagen_oficial necesita archivo, alt, ancho y alto"); ok = False
            elif carpeta_fotos and not os.path.isfile(os.path.join(carpeta_fotos, im["archivo"])):
                informe.error(origen, f"imagen oficial inexistente en fotos/: {im['archivo']}"); ok = False
    return ok


# ---- Tarjetas de servicios de la portada (ajuste de iconos) ----
def validar_portada_servicios(ruta, informe, carpeta_fotos, carpeta_contenido=None, mascotas=None):
    """Cada tarjeta necesita un icono existente con dimensiones, una mascota de servicio conocida y,
    si tiene página propia, que esa página siga usando la misma mascota en su hero."""
    try:
        datos = _leer_json(ruta)
    except (OSError, ValueError) as err:
        informe.error(ruta, f"no se pudo leer: {err}")
        return False
    ok, ids = True, set()
    paginas = {}
    if carpeta_contenido:
        for r in glob.glob(os.path.join(carpeta_contenido, "servicios", "*.json")):
            try:
                rec = _leer_json(r)
            except (OSError, ValueError):
                continue
            heroes = [x.get("mascota") for x in rec.get("secciones", []) if x.get("tipo") == "hero"]
            paginas[rec.get("slug")] = heroes[0] if heroes else None
    iconos = [(t.get("id", "?"), t.get("home_icon")) for t in datos.get("tarjetas", [])]
    iconos += [(f"disponible:{k}", v) for k, v in datos.get("iconos_disponibles", {}).items()]
    for origen, ic in iconos:
        if not isinstance(ic, dict) or not all(ic.get(c) for c in ("archivo", "archivo_1x", "ancho", "alto")):
            informe.error(f"portada-servicios:{origen}", "home_icon necesita archivo, archivo_1x, ancho y alto")
            ok = False
            continue
        for campo in ("archivo", "archivo_1x"):
            if not os.path.isfile(os.path.join(carpeta_fotos, ic[campo])):
                informe.error(f"portada-servicios:{origen}", f"icono inexistente en fotos/: {ic[campo]}")
                ok = False
    for t in datos.get("tarjetas", []):
        origen = f"portada-servicios:{t.get('id', '?')}"
        faltan = [c for c in ("id", "titulo", "texto", "enlace", "home_icon", "service_mascot") if not t.get(c)]
        if faltan:
            informe.error(origen, f"faltan campos {', '.join(faltan)}")
            ok = False
            continue
        if t["id"] in ids:
            informe.error(origen, "id duplicado")
            ok = False
        ids.add(t["id"])
        if not t["enlace"].startswith("/"):
            informe.error(origen, "el enlace debe ser una ruta interna que empiece por /")
            ok = False
        if "mascota" in t["home_icon"]["archivo"]:
            informe.error(origen, "home_icon no puede ser una mascota")
            ok = False
        if mascotas is not None and t["service_mascot"] not in mascotas:
            informe.error(origen, f"service_mascot desconocida '{t['service_mascot']}'")
            ok = False
        pag = t.get("pagina")
        if pag and paginas:
            if pag not in paginas:
                informe.error(origen, f"página de servicio inexistente '{pag}'")
                ok = False
            elif paginas[pag] != t["service_mascot"]:
                informe.error(origen, f"la página '{pag}' usa la mascota '{paginas[pag]}' y no '{t['service_mascot']}'")
                ok = False
    return ok


# ---- Credenciales y confianza (Fase 2.4) ----
ESTADOS_CREDENCIAL = {"pending", "verified", "expired", "hidden"}
CAMPOS_CREDENCIAL = ["id", "tipo", "nombre", "descripcion", "icono", "estado", "fecha_verificacion", "visibilidad", "orden"]
# Nunca en el archivo público (privacidad empresarial de la Fase 2.4).
CAMPOS_PROHIBIDOS_CREDENCIAL = {"numero", "numero_poliza", "poliza", "limite", "limites", "costo", "prima", "deducible",
                                "documento", "archivo", "vence", "fecha_vencimiento", "vencimiento", "ein", "tax_id",
                                "banco", "cuenta", "beneficiario", "aseguradora_contacto"}
FRASES_PROHIBIDAS_CONFIANZA = ("fully insured", "licensed & bonded", "licensed and bonded", "bonded",
                               "certified professionals", "certified professional", "guaranteed")
ICONOS_CONFIANZA = {"esc", "casa", "doc", "pin", "medalla", "cal", "chat"}
DIAS_AVISO_CREDENCIAL = (60, 30, 7)


def validar_credenciales(ruta, informe, privada=None, hoy=None):
    """Valida contenido/credenciales.json. Con fuente privada, avisa a 60, 30 y 7 días del vencimiento
    sin escribir la fecha en ningún archivo público."""
    try:
        datos = _leer_json(ruta)
    except (OSError, ValueError) as err:
        informe.error(ruta, f"no se pudo leer: {err}")
        return False
    hoy = hoy or date.today()
    privada = privada or {}
    ok, ids, ordenes = True, set(), set()
    tipos = set(datos.get("tipos_admitidos", []))
    for c in datos.get("credenciales", []):
        origen = f"credenciales:{c.get('id', '?')}"
        faltan = [k for k in CAMPOS_CREDENCIAL if k not in c]
        if faltan:
            informe.error(origen, f"faltan campos {', '.join(faltan)}"); ok = False; continue
        prohibidos = sorted(set(c) & CAMPOS_PROHIBIDOS_CREDENCIAL)
        if prohibidos:
            informe.error(origen, f"campo privado no permitido en el archivo público: {', '.join(prohibidos)}"); ok = False
        if c["id"] in ids:
            informe.error(origen, "id duplicado"); ok = False
        ids.add(c["id"])
        if c["orden"] in ordenes:
            informe.error(origen, f"orden duplicado: {c['orden']}"); ok = False
        ordenes.add(c["orden"])
        if c["tipo"] not in tipos:
            informe.error(origen, f"tipo no admitido '{c['tipo']}'"); ok = False
        if c["estado"] not in ESTADOS_CREDENCIAL:
            informe.error(origen, f"estado no válido '{c['estado']}'"); ok = False
        if c["visibilidad"] not in {"publica", "oculta"}:
            informe.error(origen, f"visibilidad no válida '{c['visibilidad']}'"); ok = False
        if c["icono"] not in ICONOS_CONFIANZA:
            informe.error(origen, f"icono no válido '{c['icono']}'"); ok = False
        if c["estado"] == "verified" and not (c["fecha_verificacion"] and RE_FECHA.match(str(c["fecha_verificacion"]))):
            informe.error(origen, "una credencial verificada necesita fecha_verificacion AAAA-MM-DD"); ok = False
        if c["estado"] == "pending":
            informe.aviso(origen, "pendiente de verificación: oculta")
        texto = f"{c['nombre']} {c['descripcion']}".lower()
        for frase in FRASES_PROHIBIDAS_CONFIANZA:
            if frase in texto:
                informe.error(origen, f"afirmación no permitida sin respaldo documental: '{frase}'"); ok = False
        venc = (privada.get(c["id"]) or {}).get("vence")
        if venc:
            dias = (date.fromisoformat(venc) - hoy).days
            if dias < 0:
                informe.aviso(origen, "vencida según la fuente privada: oculta hasta renovarse")
            else:
                umbral = next((d for d in sorted(DIAS_AVISO_CREDENCIAL) if dias <= d), None)
                if umbral is not None:
                    informe.aviso(origen, f"vence en {dias} días (aviso de {umbral} días)")
    for i in datos.get("indicadores", []):
        origen = f"credenciales:indicador:{i.get('id', '?')}"
        if not all(i.get(k) for k in ("id", "titulo", "texto", "icono", "orden")):
            informe.error(origen, "indicador incompleto (id, titulo, texto, icono, orden)"); ok = False; continue
        if i["icono"] not in ICONOS_CONFIANZA:
            informe.error(origen, f"icono no válido '{i['icono']}'"); ok = False
        if i.get("requiere_credencial") and i["requiere_credencial"] not in ids:
            informe.error(origen, f"credencial inexistente '{i['requiere_credencial']}'"); ok = False
        texto = f"{i['titulo']} {i['texto']}".lower()
        for frase in FRASES_PROHIBIDAS_CONFIANZA:
            if frase in texto:
                informe.error(origen, f"afirmación no permitida sin respaldo documental: '{frase}'"); ok = False
    cert = datos.get("certificado")
    if cert:
        if not all(cert.get(k) for k in ("titulo", "texto", "boton", "asunto")):
            informe.error("credenciales:certificado", "faltan titulo, texto, boton o asunto"); ok = False
        if cert.get("requiere_credencial") and cert["requiere_credencial"] not in ids:
            informe.error("credenciales:certificado", f"credencial inexistente '{cert['requiere_credencial']}'"); ok = False
    return ok
