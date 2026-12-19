# Fase 2.2: Experiencia, capacidad y reputación

Rama: `fase-2-2-experiencia-capacidad`, derivada de `7f8b449` (Fase 2.1).

Estado: **completada en la rama, lista para revisión. No publicada en producción. No fusionada. CrewDay sin cambios. Fase 2.3 no iniciada.**

## Pendientes antes de publicar

1. **Indicador de 1,000+ servicios completados en 2026: oculto.** El brief pide verificar que existan al menos 1,000 servicios antes de publicarlo. No hay forma de comprobarlo desde el repositorio, así que el indicador está en `contenido/estadisticas.json` con `estado_verificacion: pendiente` y `visibilidad: oculta`. Por eso la sección muestra dos indicadores (10+ y 4.9 ★) y no tres. Para mostrarlo: confirmar el dato, marcarlo `verificada` con fecha y pasarlo a `publica` (ver `CONTENT-GUIDE.md`).
2. **Fotos de la capacidad profesional.** El propietario las enviará después. La estructura está lista (`fotos` en la sección `capacidad`) y, mientras no haya fotos, la galería no aparece y no queda hueco.
3. **Autorización para publicar** (sigue pendiente desde la Fase 2.1). No se publicó nada.

## Qué se hizo

- **Estadísticas centrales** en `contenido/estadisticas.json`: tres indicadores con valor, etiqueta, fuente, fecha y estado de verificación. Los años se calculan desde 2015 con umbral conservador (2026: 10+). La calificación se lee de `contenido/resenas.json` y no se duplica.
- **Gallardo by the Numbers** en About Us (versión completa) y en la portada (versión compacta, fondo claro).
- **Contadores animados**: 0 a 10+ y 0 a 4.9, una sola vez por carga, con `IntersectionObserver`. El valor final queda en el HTML, así que funciona sin JavaScript. Con movimiento reducido se muestra el valor final sin animar.
- **Capacidad profesional** en About Us: el texto del brief y cuatro fortalezas con iconos SVG (Professional Equipment, Experienced Crews, Reliable Scheduling, Clear Communication).
- **Continuidad**: la línea de tiempo de la Fase 2.1 se conserva. Las tres frases pedidas ya estaban en las citas. No se cambió la historia.
- **Privacidad**: regla permanente en `CLAUDE.md`, documentada en `CONTENT-GUIDE.md`, y validación que rechaza campos operativos en el archivo de estadísticas.
- **Sin aggregateRating propio** en el JSON-LD ni en el HTML.

## Privacidad empresarial (reporte)

| Dato del brief | Estado en el sitio |
|---|---|
| Empleados, cuadrillas, camiones, trailers, mowers, maquinaria, modelos | No aparecen en ninguna página pública. Verificado con una búsqueda automática de cifras seguidas de estas palabras. |
| Clientes recurrentes, volumen exacto de servicios, ingresos, costos, márgenes, finanzas, metas | No aparecen. El archivo de estadísticas no tiene estos campos y el validador los rechaza. |
| 1,000+ servicios | Guardado como umbral comercial y oculto hasta verificarlo. No es el volumen real. |
| Calificación de Google | Un solo origen (`resenas.json`). |
| Clientes, CrewDay | No se incluyó información privada ni interna. |
| Textos previos con cantidades | Se revisó About Us y la portada: no había cantidades de empleados, vehículos ni cuadrillas. |

## Pruebas

- Unitarias: **86 de 86 correctas** (59 de antes, más 27 nuevas de `pruebas/test_estadisticas.py`). Cubren cálculo de años, formato, visibilidad, fuente central, validación (publicar sin verificar, campos operativos, duplicados, fechas), ausencia de cifras privadas en todo el HTML público, ausencia de aggregateRating, y comportamiento con y sin JavaScript.
- Validación del sitio: "Sin problemas".
- Navegador: **28 de 28 correctas**. Se añadieron cuatro comprobaciones: valores finales sin JavaScript, animación que sube desde un valor intermedio (5+ a los 400 ms) hasta el final, lectores de pantalla con el valor final una vez, y movimiento reducido sin animación.
- Desbordamiento horizontal: sin cambios, las 11 URL siguen pasando a 390 px.

## Lighthouse (mediana de 3 ejecuciones, base = Fase 2.1)

| Página | Dispositivo | Base (P / A / BP / SEO) | Nueva (P / A / BP / SEO) | LCP base | LCP nueva | CLS nueva |
|---|---|---|---|---|---|---|
| / | móvil | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 | 1,51 s | 1,54 s | 0,000 |
| /about-us/ | móvil | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 | 1,45 s | 1,39 s | 0,000 |
| / | escritorio | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 | 0,46 s | 0,50 s | 0,000 |
| /about-us/ | escritorio | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 | 0,56 s | 0,43 s | 0,000 |

Todas las páginas cumplen los objetivos (móvil 90+ en rendimiento; 95+ en accesibilidad y buenas prácticas; 100 en SEO) y LCP ≤ 2.5 s. Las cifras son de laboratorio: no hay datos de campo (CrUX) para estas páginas, así que quedan como pendientes en ese punto. TBT es 0 ms en todas las mediciones. La diferencia de LCP entre versiones está dentro del ruido de la medición.

## Capturas

En `/home/claude/fase22/capturas/` (no se incluyen en el repositorio):
- `inicio__1440.png`, `inicio__390.png` (portada, escritorio y móvil).
- `about-us__1440.png`, `about-us__390.png` (About Us, escritorio y móvil).
- Vista previa de los contadores: la animación se verificó con la prueba de navegador (valor intermedio 5+ y final 10+), no con imágenes. Los valores finales están en las capturas.

## Archivos

- Nuevos: `contenido/estadisticas.json`, `sitio/estadisticas.py`, `pruebas/test_estadisticas.py`, `FASE-2.2-REPORTE.md`.
- Modificados: `sitio/bloques.py` (bloques `estadisticas` y `capacidad`), `sitio/componentes.py` (dos iconos), `sitio/contenido.py` (validación de estadísticas y de fotos de capacidad), `sitio/paginas/__init__.py`, `sitio/paginas/inicio.py` (versión compacta), `sitio/recursos/estilo.css`, `contenido/paginas/about-us.json` (secciones nuevas), `pruebas/test_about_us.py` (busca la línea de tiempo por tipo, sin depender del orden), `pruebas/navegador/funcional.mjs`, `CLAUDE.md`, `CONTENT-GUIDE.md`, `ARCHITECTURE.md`.
- `docs/` se regeneró con `build.py`. No se editó a mano.

## Qué no se hizo

- No se publicó en producción ni se fusionó ningún PR.
- No se modificó CrewDay ni el estimador.
- No se usaron fotos de stock ni fotos ficticias.
- No se inventaron cifras: el 1,000+ queda oculto.
- No se inició la Fase 2.3.
