# Fase 1.2 — Arquitectura escalable basada en datos

Rama: `fase-1-2-arquitectura-datos`, derivada de `ea3fed2` (último commit de la Fase 1.1).

Estado: **completada en local y en la rama. No publicada en producción. PR #1 sin fusionar. CrewDay no modificado. Fase 2 no iniciada.**

## Qué cambió

1. **Contenido separado del código.** Servicios, proyectos, ciudades, artículos, reseñas, datos del negocio y mascotas están en JSON dentro de `contenido/`. Cuatro servicios y un proyecto ya migrados; sus URL, textos y diseño no cambiaron.
2. **Motor de bloques.** Cada sección (hero, beneficios, galería, FAQs, CTA, reseñas, relacionados...) tiene un renderizador en `sitio/bloques.py`. Una página es una lista de secciones.
3. **Estados de publicación.** `draft`, `pending_review`, `approved`, `published`, `archived`. Solo `published` genera página; solo `published` e `indexable` entra al sitemap.
4. **Validación del contenido.** Campos obligatorios, slugs, estados, imágenes existentes, IDs únicos, slugs únicos por tipo, URL que no choquen con páginas fijas, referencias entre páginas.
5. **Detección de duplicados.** Título SEO repetido bloquea el build. Descripción repetida, párrafo idéntico entre páginas y contenido delgado generan avisos.
6. **Reseñas centralizadas y verificables.** Cada testimonio y la calificación tienen fuente, fecha de verificación y estado. Lo no verificado se conserva en el JSON pero no se muestra. El enlace a Google solo aparece con destino confirmado.
7. **Datos ficticios protegidos.** `build.py` rechaza cualquier registro con `"ficticio": true` si el destino es `docs/` o `vista-previa/`.
8. **Esquema de intercambio con CrewDay (solo diseño).** `contenido/esquemas/crewday-intercambio.schema.json`. Sin API, sin conexión, sin datos de clientes.
9. **Documentación.** `ARCHITECTURE.md` y `CONTENT-GUIDE.md`.

## Cambios visibles en el sitio

Los únicos cambios en la salida publicada son los previstos:

- Se ocultan la calificación (4.9) y los tres testimonios, porque no están verificados.
- Se agrega JSON-LD `BreadcrumbList` a las páginas indexables que no son inicio.
- El sitemap incluye `<lastmod>` para los registros.

Comparación con la línea base de la Fase 1.1: **42 archivos iguales, 11 distintos, ninguno solo en uno de los dos lados.** Los 11 distintos corresponden a esos tres cambios.

## Pruebas y resultados medidos

| Prueba | Resultado |
|---|---|
| Pruebas unitarias (`pruebas/test_contenido.py`) | **33 de 33** correctas (ver actualización) |
| Validación estructural (`pruebas/validar.py docs`) | Sin problemas (11 páginas revisadas, 9 URL en sitemap) |
| Pruebas funcionales en Chrome (`pruebas/navegador/funcional.mjs`) | **18 de 18** correctas (13 previas + menú móvil y desbordamiento) |
| Desbordamiento horizontal a 390 px | Cero desbordamientos en 10 URL (sitemap más gracias) |
| Menú móvil | Se abre, anuncia `aria-expanded=true`, muestra 5 enlaces y se cierra |

### Escalabilidad

`pruebas/escala.py` genera registros ficticios en una carpeta temporal fuera del repositorio, ejecuta el build en otro proceso y mide. Cada escala se ejecuta limpia y con cinco tipos de defecto inyectados.

| Páginas | Tiempo de build | Memoria máxima | Tamaño | Validación | Sitemap (URL, duplicadas, inexistentes) | Defectos detectados |
|---|---|---|---|---|---|---|
| Contenido real (10) | 0,03 s | 16,2 MB | 2,66 MB | Sin problemas | 9, 0, 0 | — |
| 100 | 0,04 s | 16,6 MB | 3,45 MB | Sin problemas | 109, 0, 0 | 5 de 5 |
| 500 | 0,08 s | 20,4 MB | 6,65 MB | Sin problemas | 509, 0, 0 | 5 de 5 |
| 1.000 | 0,14 s | 25,8 MB | 10,65 MB | Sin problemas | 1.009, 0, 0 | 5 de 5 |

Los defectos inyectados son título duplicado, slug duplicado, referencia inexistente, registro incompleto y párrafo repetido. Las versiones con defectos terminan con código 1 y no escriben salida.

Las cifras de tiempo son bajas porque el build genera texto en Python sin imágenes ni red. No miden el rendimiento en navegador. Ese dato sale de Lighthouse, que está pendiente (ver abajo).

Verificado después de la prueba: `docs/` no contiene ningún registro ficticio, y `contenido/` tampoco.

## Errores encontrados y corregidos durante la fase

- Un texto de FAQ tenía un subtítulo duplicado del título. Se quitó.
- Las imágenes de galería no tenían `loading="lazy"`. Se agregó.
- Una variable de bucle sombreaba la función de escape `t()`. Se renombró.
- Las comillas en `texto_imagen` se escapaban como `&#x27;`. Ahora coinciden con la salida anterior.
- `construir` no llamaba a la validación de reseñas. Se agregó la llamada.
- Una prueba daba falso positivo con el número "4.9" dentro de una ruta SVG. Las aserciones se ajustaron.
- El generador de datos de escala reutilizaba números entre colecciones y producía títulos duplicados reales. El detector lo señaló correctamente y el generador se corrigió.

## Pendiente (no ejecutado en esta fase)

- **Lighthouse mobile y desktop** para las páginas cambiadas, comparado con `fin_m` y `fin_d` de la Fase 1.1. No se ejecutó; no hay cifras nuevas que reportar.
- **Regresión visual** con `pruebas/navegador/capturas.mjs` contra la línea base. No se ejecutó. Las diferencias esperadas son el bloque de reseñas, la calificación y las migas de pan.
- **CI en GitHub.** El workflow ya incluye el paso de pruebas unitarias. No se ha ejecutado en GitHub porque no hay push a la rama ni PR nuevo para esta fase.
- **Migración de páginas restantes:** inicio, estimado, gracias, privacidad, términos y 404 siguen en código.

## Decisiones pendientes del dueño

1. Verificar los tres testimonios antiguos (Kate Becker, Joe Dirt, Kimberly Basilio Ginsberg) o retirarlos. Siguen ocultos. Ver la actualización de abajo para la calificación verificada.
2. Confirmar la fuente de horarios y teléfono. Ambos generan aviso.
3. Confirmar las zonas de cobertura antes de agregar ciudades.
4. Confirmar el destino de "See all reviews on Google" en `destino_google.url`.
5. Confirmar la capitalización del correo `gallardoserviceL@gmail.com`.
6. Aprobar la imagen para compartir en redes.

## Límites

- La escala se midió con contenido sintético. El contenido real tiene más texto y más imágenes, lo que aumentará el tamaño.
- El build no optimiza imágenes. Eso sigue siendo responsabilidad de la carpeta `fotos/`.
- Las ciudades y los artículos no tienen contenido real todavía; las carpetas están vacías.
- Los avisos de contenido delgado en `property-cleanup` y en el proyecto Landenberg siguen activos porque cada uno tiene un solo texto propio.

## Qué no se hizo, a propósito

- No se publicó en producción.
- No se fusionó el PR #1 ni ningún otro.
- No se modificó CrewDay.
- No se implementó ninguna conexión ni API.
- No se inició la Fase 2.
- No se inventaron reseñas, estadísticas ni métricas.


## Actualización: calificación y reseñas verificadas (2026-12-18)

Fuente: capturas del perfil administrado de Google Business Profile que entregó el dueño.

| Dato | Antes | Ahora |
|---|---|---|
| Calificación | 4.9 sin verificar, oculta | **4.9 / 5, verificada 2026-12-18** |
| Total de reseñas | 67, sin verificar | **79, verificada 2026-12-18** |
| Teléfono | Pendiente | Confirmado con la fuente del perfil. Coincide con el que usa el sitio. |
| Nombre legal | Sin registro | Registrado como "Gallardo Landscaping, LLC" (ver nota) |

**Reseñas verificadas incorporadas**, con el texto copiado literalmente (los saltos de línea del mensaje se unieron en un solo párrafo):

- UK Guru, 5 estrellas, Aeration: "They did a fantastic job aerating my lawn!!!"
- L S, 5 estrellas, Aeration and Overseeding: "These guys did a very, very thorough job of aerating our 3 acres and overseeding. Great price! We love their work ethic!"

**Pendiente:** John Watson, 5 estrellas, Fencing. Está en la lista `pendientes` sin texto y no se muestra hasta recibir el texto completo.

**Ocultas:** Kate Becker, Joe Dirt y Kimberly Basilio Ginsberg, porque no se han verificado individualmente.

**Reactivado:** la calificación aparece en la portada (chip del encabezado y encabezado de reseñas) y en las páginas que usan esa sección. Verificado en la salida: "★ 4.9", "79 Google reviews" y "Rated 4.9 out of 5 from 79 reviews on Google." aparecen en 6 páginas. Ningún archivo generado contiene "67" ni los nombres ocultos.

**Estructura preparada para más plataformas.** Las cifras viven en `plataformas.<plataforma>`; cada testimonio declara su `plataforma`. Thumbtack no está incorporada: no se agregaron cifras ni entradas.

**Aviso de 60 días.** Si una calificación verificada tiene más de 60 días, el build emite un `AVISO`. No bloquea. Probado con 60 días (sin aviso) y 61 días (aviso).

**Sin `aggregateRating`.** No aparece en ninguna salida. La calificación es texto visible, no dato estructurado propio.

**Horarios:** sin cambios. Siguen pendientes de confirmación.

**Nota sobre el nombre.** El perfil dice "Gallardo Landscaping, LLC" (con coma). El sitio público usa "Gallardo Landscaping LLC" en títulos, pie, JSON-LD y metadatos. No cambié el texto público porque no se pidió. Queda la decisión de unificarlo.

**Pruebas.** 33 pruebas unitarias (antes 25; se agregaron 8 para calificación, reseñas literales, 67 retirado, ausencia de `aggregateRating`, aviso de 60 días, pendientes y plataformas). Validación sin problemas. 18 de 18 en navegador.

**Pendiente de decisión:** unificar el nombre legal y confirmar el destino de "See all reviews on Google".
