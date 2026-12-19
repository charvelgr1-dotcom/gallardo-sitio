"""Sistema central de estadísticas públicas (Fase 2.2).

Lee contenido/estadisticas.json. Un indicador se publica solo si su visibilidad es
"publica" y está verificado. La calificación de Google se toma de contenido/resenas.json
(vía sitio.negocio) y no se copia. Los contadores animados conservan el valor final en el HTML,
así que sin JavaScript el sitio muestra las cifras completas.
"""
import json
import os
from datetime import date

from .config import RAIZ
from .componentes import e, ic, calificacion_visible
from .negocio import CALIFICACION

RUTA = os.path.join(RAIZ, "contenido", "estadisticas.json")

# Contadores: una sola vez por carga, con IntersectionObserver. Respeta prefers-reduced-motion
# (en ese caso se queda el valor final). Sin IntersectionObserver tampoco hay animación.
_SCRIPT_CONTADORES = ("<script>(function(){if(window.__cnt)return;window.__cnt=1;"
    "var rm=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;"
    "if(rm||!('IntersectionObserver' in window))return;"
    "function fmt(v,d){return v.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});}"
    "function corre(el){var to=parseFloat(el.getAttribute('data-to')),d=+el.getAttribute('data-dec')||0,"
    "pre=el.getAttribute('data-pre')||'',suf=el.getAttribute('data-suf')||'',t0=null;"
    "el.textContent=pre+fmt(0,d)+suf;"
    "function paso(ts){if(t0===null)t0=ts;var p=Math.min((ts-t0)/1800,1),k=1-Math.pow(1-p,3);"
    "el.textContent=pre+fmt(to*k,d)+suf;if(p<1)requestAnimationFrame(paso);}"
    "requestAnimationFrame(paso);}"
    "var io=new IntersectionObserver(function(es){es.forEach(function(en){"
    "if(en.isIntersecting){io.unobserve(en.target);corre(en.target);}});},{threshold:0.5});"
    "document.querySelectorAll('.cnt').forEach(function(el){io.observe(el);});})();</script>")


def cargar(ruta=RUTA):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def anios_experiencia(anio_actual, anio_inicio):
    """Años desde anio_inicio, redondeados hacia abajo a múltiplos de 5 (umbral conservador)."""
    n = max(anio_actual - anio_inicio, 0)
    return n // 5 * 5 if n >= 5 else n


def formatear(valor, decimales):
    """Formato estadounidense: separador de miles y decimales fijos."""
    return f"{valor:,.{decimales}f}"


def indicadores_publicos(hoy=None, datos=None):
    """Indicadores que pueden mostrarse ahora, en orden de presentación."""
    datos = datos if datos is not None else cargar()
    hoy = hoy or date.today()
    salida = []
    for ind in sorted(datos["indicadores"], key=lambda i: i["orden"]):
        if ind.get("visibilidad") != "publica":
            continue
        tipo = ind["tipo"]
        if tipo == "calificacion":
            if not calificacion_visible():
                continue
            valor = float(CALIFICACION["valor"])
        else:
            if ind.get("estado_verificacion") != "verificada":
                continue
            valor = anios_experiencia(hoy.year, ind["anio_inicio"]) if tipo == "anios_experiencia" else ind["valor_publico"]
        salida.append({"id": ind["id"], "valor": valor, "prefijo": ind.get("prefijo", ""),
                       "sufijo": ind.get("sufijo", ""), "decimales": ind.get("decimales", 0),
                       "etiqueta": ind["etiqueta"], "icono": ind["icono"],
                       "animacion": ind.get("animacion", True)})
    return salida


def html_indicadores(compacta=False, hoy=None, datos=None):
    """Lista de indicadores. Vacía si no hay ninguno publicable (no deja huecos)."""
    indicadores = indicadores_publicos(hoy, datos)
    if not indicadores:
        return ""
    items, anima = [], False
    for i in indicadores:
        texto = i["prefijo"] + formatear(i["valor"], i["decimales"]) + i["sufijo"]
        clase = "cnt" if i["animacion"] else ""
        anima = anima or bool(clase)
        datos_cnt = (f' data-to="{i["valor"]}" data-dec="{i["decimales"]}" data-pre="{e(i["prefijo"])}"'
                     f' data-suf="{e(i["sufijo"])}"') if clase else ""
        items.append(
            f'<li class="stat"><span class="stat-ic">{ic(i["icono"])}</span>'
            f'<p class="stat-n"><span class="{clase}" aria-hidden="true"{datos_cnt}>{e(texto)}</span>'
            f'<span class="sr-only">{e(texto)}</span></p>'
            f'<p class="stat-l">{e(i["etiqueta"])}</p></li>')
    clase_lista = "stats light" if compacta else "stats"
    return f'<ul class="{clase_lista}">{"".join(items)}</ul>' + (_SCRIPT_CONTADORES if anima else "")


def bloque_portada(hoy=None):
    """Versión compacta para la portada. Cadena vacía si no hay indicadores publicables."""
    cuerpo = html_indicadores(compacta=True, hoy=hoy)
    if not cuerpo:
        return ""
    return ('<section class="s alt"><div class="wrap"><div class="center"><span class="eyebrow">By the numbers</span>'
            '<h2>Gallardo by the Numbers</h2></div>' + f'<div style="margin-top:34px">{cuerpo}</div></div></section>')
