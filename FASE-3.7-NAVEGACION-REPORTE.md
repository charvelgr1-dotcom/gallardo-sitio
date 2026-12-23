# Fase 3.7 · Arquitectura SEO local y navegación entre divisiones

Estado: **vista previa en la rama `fase-3-7-navegacion-local`. No publicada ni fusionada.** Falta que Salvador revise y autorice.

La base de la Fase 3.7 (Service Areas y las tres ciudades) ya estaba publicada desde el 22/12/2026 (PR 21). Esta entrega la corrige y la amplía según el prompt "Fase 3.7 — Arquitectura SEO local y navegación entre divisiones". Llegó el paquete v2 (el prompt nombra v3); se usaron su maqueta, sus gráficos y el catálogo privado v14 que trae dentro.

## Rutas verificadas
- Ciudades: `/service-areas/newark-de/`, `/service-areas/wilmington-de/`, `/service-areas/west-chester-pa/` (existían; no se duplicó nada).
- Divisiones vigentes: `/lawn-care/`, `/landscaping/`, `/fence-solution/`, `/hardscaping/`. No se crearon páginas por ciudad y servicio.

## Implementado
1. **Tarjetas de división en cada ciudad.** Lawn Care, Landscaping, Fencing y Hardscaping, siempre en ese orden, con los gráficos originales del sitio (podadora, carretilla, cerca de madera, patio de piedra) y sin mascotas. Toda la tarjeta es un enlace `<a href>` real, en la misma pestaña, con texto "Explore Services", estados hover/focus/active y foco visible. 4 columnas en escritorio (más de 1024 px) y 2 en celular y tableta. Cada tarjeta lleva una frase propia de la ciudad.
2. **Botones de estimado separados.** Las tarjetas "What you can request" ya no tienen botones de forma; conservan sus enlaces a servicios específicos. El botón del encabezado y el de la llamada final siguen llevando directo a la forma. Newark va a la general. Wilmington ya iba a la de Fencing y West Chester a la de Landscaping desde la fase publicada: se dejaron así (ver amarillo).
3. **Trabajos locales antes de las divisiones** ("Our work in …"): tres destacados por ciudad, proyectos agrupados (Before/After e In progress/Finished solo donde el propietario lo confirmó) y "See all N photos" con galería, filtros por división y foto grande en un diálogo accesible (Escape, foco de regreso).
4. **Foto real en el encabezado** de cada ciudad cuando hay foto; si no, se queda la mascota como hoy.
5. **Service Areas**: tarjetas con foto por ciudad ("13 local photos") encima del mapa, solo cuando hay fotos.
6. **Mascotas en sus puntos estratégicos**: camioneta en Service Areas (igual que antes), perrito estimador en la llamada final de cada ciudad (nuevo), sobre en Thank You y las de división sin cambios.
7. **Por qué Gallardo**: tres razones tomadas de datos que el sitio ya publica (una sola solicitud para varios servicios, mowing sin contrato, respuesta en un día hábil).
8. **Catálogo central** `contenido/trabajos-locales.json`: 31 fotos con ciudad confirmada (Newark 13, Wilmington 8, West Chester 5, Chadds Ford 3, Oxford 1, Bear 1), GL-031 como Lawn Aeration en Lawn Care y los cinco grupos confirmados. Nada más agrupado.
9. **Ciudad de origen** en la sesión (`gl-origen`), con los seis campos del prompt. Va en `generate_lead` y se ofrece a la forma de CrewDay por `postMessage`. Detalle y propuesta para CrewDay: `ATRIBUCION-CREWDAY.md`.
10. **Eventos de GA4**: nuevos `service_area_view` y `division_click`, más `gallery_open` y `project_view` en la galería. `estimate_click` y `click_to_call` ahora llevan `origin_city`/`origin_state`. `service_click` y `generate_lead` se reutilizan. Sin datos personales y sin duplicados: un clic en una tarjeta de división envía solo `division_click`.
11. **Plantilla reutilizable** para más ciudades (orden de bloques documentado en `CONTENT-GUIDE.md`).

## Fotos y privacidad
- **Ninguna foto entra a git ni a `docs/`.** Siguen en `privado/fotos-v14/` (ignorada) y solo aparecen en la vista previa local, con el aviso "Private preview". El build de `docs/` falla si alguna foto sin autorización se colara.
- El build genera tamaños de 480, 800 y 1200 px (WebP, sin metadatos) y un recorte 4:3 para el encabezado. Los originales no se copian.
- Para publicar una foto: el propietario la autoriza, se revisa a tamaño completo (rostros, placas, números de casa), se copia a `fotos/locales/` y se cambia `"aprobada": true`.
- GL-034 y GL-160 son las copias con mosaico del paquete y GL-031 y GL-055 sus copias protegidas. Los clips 119 y 241 no se usaron.

## Comprobado
- Pruebas unitarias: **338 correctas** (12 nuevas en `pruebas/test_navegacion_local.py`, `test_cobertura` actualizado).
- Navegador, nueva `pruebas/navegador/navegacion-local.mjs`: **190/190 con fotos (vista previa) y 182/182 en `docs/`**.
  - Seis anchos: 375, 390, 430, 768, 1024 y 1440 px, sin desplazamiento horizontal ni errores.
  - Los 12 enlaces de división (clic en la esquina de la tarjeta, misma pestaña, ruta canónica).
  - Teclado: Tab llega a la tarjeta y Enter la abre.
  - Botones de estimado y teléfono.
  - Recorrido Newark → Lawn Care → Aeration → forma, con los seis campos exactos.
  - Cambio manual de ciudad, sin parámetros en la URL y nada en localStorage.
  - Galería y filtros.
  - 0 enlaces internos rotos.
  - Eventos sin datos personales y ninguna petición externa.
- Pruebas que ya existían, sin regresiones: funcional 99/99, divisiones 83/83, cobertura 268/268. Ninguna solicitud real enviada; la forma de CrewDay queda bloqueada en las pruebas.

## Rendimiento (Lighthouse móvil, mediana de 3, mismo servidor local)

| Página | Antes (publicado) | Después, sin fotos (lo que iría a docs/ hoy) | Después, con fotos (vista previa) |
|---|---|---|---|
| Service Areas | 97 · LCP 2.6 s | 97 · LCP 2.6 s | 94 · LCP 3.1 s |
| Newark | 98 · LCP 2.3 s | 98 · LCP 2.3 s | 90 · LCP 3.6 s |
| Wilmington | 99 · LCP 2.0 s | 98 · LCP 2.3 s | 95 · LCP 2.9 s |
| West Chester | 98 · LCP 2.3 s | 98 · LCP 2.3 s | 89 · LCP 3.7 s |

- Accesibilidad 100 y SEO 100 en todas. CLS 0 y TBT 0 en todas.
- Buenas prácticas: 96 en las versiones publicadas, por el intento de cargar GA4. La vista previa no carga GA4 y da 100.
- Con fotos el LCP pasa de 2.5 s. La foto del encabezado ya es la versión recortada y liviana (unos 40 a 125 KB); el resto es espera de render en la simulación de 4G.
- Datos de campo (Core Web Vitals reales): no se pueden medir sin publicar.

## Requiere acceso externo o decisión
- CrewDay: guardar la ciudad de origen con la solicitud. Cambio propuesto en `ATRIBUCION-CREWDAY.md`; se hace en el chat de CrewDay.
- Google Analytics: marcar los parámetros nuevos (`service_area`, `origin_city`, `destination_division`) como dimensiones personalizadas en GA4 para poder ver los informes por ciudad.
- Search Console y sitemap: las URLs no cambian. El sitemap se regenera solo al publicar.

## Pendientes

**Rojo (bloquea publicar las fotos)**
- Ninguna foto tiene autorización final. Sin ella, al publicar, las ciudades salen sin la sección de trabajos y con la mascota en el encabezado, como hoy.
- Revisión a tamaño completo de cada foto antes de autorizarla (rostros, placas, números de casa).

**Amarillo (decidir o mejorar)**
- Wilmington y West Chester mantienen su botón principal hacia la forma de Fencing y de Landscaping, como en la fase publicada. La forma general sigue sin ofrecer cercas. ¿Se pasan a la forma general?
- Con fotos, el LCP de laboratorio es de 2.9 a 3.7 s. Unas exportaciones finales más limpias de las fotos autorizadas lo bajarían.
- No hay reseñas verificadas por ciudad, así que la sección de reseñas no aparece en las páginas locales.
- La ciudad de origen se guarda en la pestaña aunque se rechace la analítica: es un dato funcional para la solicitud, sin datos personales, y no se envía a Google sin permiso. Si prefieres que tampoco se guarde, es un cambio de una línea.
- "Our Work" (`/our-work/` con filtros, que pide el paquete) no está en esta fase. El menú sigue llevando al caso de Landenberg.
- Lawn Care, Landscaping y Lawn Mowing no enlazan a West Chester en su sección de cobertura. Esa lista viene de una fase anterior y no se tocó.

**Verde (listo)**
- Las 12 tarjetas de división, los botones de estimado separados y las cuatro divisiones en orden y sin mascotas.
- La ciudad de origen, los eventos, la galería con filtros, la plantilla, el catálogo y las pruebas.
- Las páginas publicadas que no son de esta fase quedan iguales: solo ganan el script de ciudad de origen y el atributo `data-gl-ruta`.

## Archivos
- Nuevos:
  - `sitio/locales.py`, `contenido/trabajos-locales.json`
  - `ATRIBUCION-CREWDAY.md`, este reporte
  - `pruebas/test_navegacion_local.py`, `pruebas/navegador/navegacion-local.mjs`
- Modificados:
  - `build.py`
  - `sitio/cobertura.py`, `sitio/plantilla.py`, `sitio/salida.py`, `sitio/paginas/datos.py`, `sitio/paginas/sistema.py`, `sitio/recursos/estilo.css`
  - `contenido/ciudades/*.json`
  - `pruebas/test_analitica.py`, `pruebas/test_cobertura.py`, `pruebas/util_cobertura.py`
  - `ARCHITECTURE.md`, `CONTENT-GUIDE.md`, `.gitignore`
  - `docs/` generado: 25 páginas, sobre todo el script de ciudad de origen. Las tres ciudades cambian de contenido.

## Cómo revertir
Antes de publicar: borrar la rama. Después: revertir el commit de fusión y regenerar con `python3 build.py`.
