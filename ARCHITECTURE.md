# Arquitectura del sitio

Este documento describe cómo está organizado el sitio después de la Fase 1.2: qué es contenido, qué es programación, cómo se decide qué se publica y qué falta por migrar.

## Principios

- **Páginas de tipo `pagina`.** Además de servicios, proyectos, ciudades y artículos, existe `contenido/paginas/` para páginas únicas como About Us (`/about-us/`). Usan los mismos bloques y reglas de publicación.
- **Contenido separado de programación.** Los textos, servicios, ciudades, proyectos, artículos, reseñas y recursos gráficos viven en JSON dentro de `contenido/`. El código en `sitio/` solo los convierte en HTML.
- **Un solo generador.** `build.py` produce todo. No se edita `docs/` a mano.
- **Sin dependencias nuevas.** Python 3.13 con biblioteca estándar. No hay frameworks ni gestores de contenido externos.
- **Publicar es una decisión explícita.** Un registro solo aparece en el sitio si su `estado` es `published`.

## Estructura de carpetas

```
build.py                  Punto de entrada: genera docs/ o vista-previa/
contenido/                Datos del sitio (JSON)
  negocio.json            Nombre, teléfono, correo, área de servicio, privacidad, horarios, enlaces, perfiles, menú
  resenas.json            Calificación, destino de Google y testimonios, con su verificación
  recursos.json           Dimensiones de las mascotas (evitan saltos de diseño)
  servicios/              Una página por servicio
  proyectos/              Una página por proyecto (vitrina de trabajos)
  ciudades/               Una página por ciudad o zona de cobertura
  articulos/              Artículos educativos
  paginas/                Páginas únicas con contenido propio (About Us: /about-us/)
  esquemas/               Esquemas de intercambio futuro (no se usan al construir)
sitio/                    Generador
  config.py               Rutas y configuración (ID de GA4 desde variable de entorno)
  negocio.py              Carga negocio.json y resenas.json
  componentes.py          Piezas reutilizables: cabecera, pie, reseñas, FAQs, CTA
  bloques.py              Un renderizador por tipo de sección (hero, galeria, faqs...)
  contenido.py            Validación, estados, referencias, duplicados, índice de rutas y revisión de publicación
  proyectos.py            Catálogo de servicios, zonas autorizadas y modelo de proyectos (Fase 3.4.2)
  plantilla.py            Envoltura HTML de cada página: SEO, Open Graph, JSON-LD, migas
  seo.py                  sitemap.xml y robots.txt
  salida.py               Escritura de los archivos finales
  paginas/                Páginas: inicio, estimado, gracias, legales (aún en código)
    datos.py              Convierte los registros publicables en páginas
    inicio.py, sistema.py, legal.py
pruebas/
  validar.py              Validación del sitio generado (enlaces, canonical, sitemap, JSON-LD...)
  test_contenido.py       Pruebas unitarias del contenido (25)
  comparar_salida.py      Compara dos salidas para detectar cambios no deseados
  escala.py               Prueba de escalabilidad con datos ficticios temporales
  navegador/funcional.mjs Pruebas en Chrome: formulario, eventos, menú móvil, desbordamiento
```

## Flujo de generación

1. `sitio/contenido.cargar_registros` lee todos los JSON de las colecciones.
2. `validar_registro` revisa campos obligatorios, estado, slug, secciones, imágenes y referencias.
3. `construir_indice` detecta IDs, slugs y URL duplicadas. Asigna la ruta pública a cada registro publicable y valida que las referencias entre páginas (`relacionados`) apunten a registros publicados.
4. `revisar_duplicados` busca títulos SEO repetidos (error), descripciones repetidas, párrafos idénticos entre páginas y páginas con poco texto propio (avisos).
5. Si hay errores, `build.py` termina con código 1 y **no escribe nada**. Si solo hay avisos, continúa.
6. `datos.entradas` renderiza cada registro usando `bloques.py`. `plantilla.pagina` envuelve el resultado con su metadata.
7. `salida.escribir_sitio` escribe las páginas y el `sitemap.xml`, que incluye solo las páginas indexables.

## Estados de publicación

| Estado | ¿Genera página? | ¿Aparece en el sitemap? | ¿Exige registro completo? |
|---|---|---|---|
| `draft` | No | No | No (solo id, tipo, slug y estado) |
| `pending_review` | No | No | Sí |
| `approved` | No | No | Sí |
| `published` | Sí | Solo si `indexable` es `true` | Sí |
| `archived` | No | No | No |

Un registro `published` con `indexable: false` se genera, pero lleva `noindex`, no tiene canonical y queda fuera del sitemap.

## Reglas de seguridad del contenido

- **Datos ficticios.** Un registro con `"ficticio": true` no puede escribirse en `docs/` ni en `vista-previa/`. `build.py` lo rechaza con un error. Las pruebas de escala usan carpetas temporales fuera del repositorio.
- **Una sola fuente de cifras de reseñas.** `contenido/resenas.json` guarda la calificación y el total dentro de `plataformas.<plataforma>.calificacion`. Cada testimonio declara su `plataforma`. Para agregar otra plataforma (por ejemplo, Thumbtack) se añade una entrada en `plataformas` y se da de alta la plataforma en el código; no hay que reescribir los datos existentes. Thumbtack aún no está incorporada.
- **Reseñas no verificadas.** Un testimonio o una calificación solo se muestra si tiene `estado_verificacion: "verificada"` y una `fecha_verificacion`. Lo no verificado se conserva en el JSON, pero no aparece en el sitio. Las reseñas sin texto completo van en `pendientes` y nunca se renderizan.
- **Aviso de calificación antigua.** Si la calificación verificada tiene más de 60 días desde `fecha_verificacion`, el build emite un `AVISO` interno. No bloquea el build.
- **Enlace a reseñas de Google.** Solo se muestra si `plataformas.google.destino.confirmado` es `true`.
- **Sin `aggregateRating` propio.** La calificación se muestra como texto visible. No se incluye en el JSON-LD de la empresa.
- **Datos del negocio pendientes.** `negocio.json` indica para cada dato (teléfono, horarios, correo, dirección) si está confirmado. Los pendientes generan un aviso en cada build.

## Resultados de escala (medidos)

Medido con `pruebas/escala.py`, en el equipo de pruebas, con datos ficticios en carpeta temporal. Las cifras incluyen el arranque del intérprete.

| Páginas (ficticias + reales) | Tiempo de build | Memoria máxima | Tamaño del sitio | Validación | Defectos inyectados detectados |
|---|---|---|---|---|---|
| Solo contenido real (10) | 0,03 s | 16,2 MB | 2,66 MB | Sin problemas | — |
| 100 | 0,04 s | 16,6 MB | 3,45 MB | Sin problemas | 5 de 5 tipos |
| 500 | 0,08 s | 20,4 MB | 6,65 MB | Sin problemas | 5 de 5 tipos |
| 1.000 | 0,14 s | 25,8 MB | 10,65 MB | Sin problemas | 5 de 5 tipos |

Los defectos inyectados son: título SEO duplicado, slug duplicado, referencia a un registro inexistente, registro incompleto y párrafo repetido. En las versiones con defectos el build termina con código 1 y no escribe salida.

En las tres escalas el sitemap no tiene URL duplicadas ni URL que apunten a un archivo inexistente.

## Pendiente de migrar

Estas páginas siguen en código Python (`sitio/paginas/inicio.py`, `sistema.py`, `legal.py`) porque su estructura es única:

- Inicio (`/`)
- Solicitud de estimado (`/get-an-estimate`) y su formulario CrewDay
- Gracias (`/thank-you`)
- Privacidad y términos
- Página 404

Migrarlas no cambiaría sus URL ni su diseño y se puede hacer por partes.

## Integración futura con CrewDay

Existe un diseño del formato de intercambio en `contenido/esquemas/crewday-intercambio.schema.json`. **No está implementado.** No hay API, conexión ni importación automática. El esquema excluye datos privados de clientes y solo admite trabajos con estado `aprobado`. Cualquier integración requiere una fase propia y aprobación explícita.

## Estadísticas públicas (Fase 2.2)

- `contenido/estadisticas.json`: registro central de indicadores (ver `CONTENT-GUIDE.md`).
- `sitio/estadisticas.py`: calcula años, da formato estadounidense, filtra por visibilidad y verificación, y genera la lista HTML. El valor final queda en el HTML, así que sin JavaScript se leen las cifras completas.
- Contadores: un solo script por página, `IntersectionObserver`, una animación por carga de 1.8 s, y sin animación con `prefers-reduced-motion`.
- Bloques `estadisticas` (About Us completo; portada compacta desde `sitio/paginas/inicio.py`) y `capacidad` (About Us).
- `validar_estadisticas` en `sitio/contenido.py` impide publicar un indicador sin verificar y rechaza campos operativos.

## Reputación y reconocimientos (Fase 2.3)

- `contenido/resenas.json` amplía `plataformas` (Google, Thumbtack) y los testimonios con `servicios` y `fecha_resena`.
- `contenido/reconocimientos.json`: premios con estado y visibilidad.
- `sitio/reputacion.py`: total combinado con umbral de 50, tarjetas por plataforma (sin promedio), botones solo con destino confirmado, reconocimientos públicos y franja compacta de la portada.
- `sitio/componentes.py`: `seleccionar_testimonios` (por servicio o por ids) y cuadrícula que se adapta a 1, 2 o 3 reseñas.
- Bloques `reputacion` y `reconocimientos`; el bloque `resenas` acepta `servicio` e `ids`.
- `validar_reconocimientos` y la validación ampliada de testimonios (servicios existentes, fechas) en `sitio/contenido.py`.

## Google Analytics 4 (Fase 3.2)

- `contenido/analitica.json`: Measurement ID (`G-6HK2N7MCYS`), activación y privacidad. La variable `GA4_MEASUREMENT_ID` lo sustituye; `off` lo desactiva.
- `sitio/config.py` lee el archivo; `sitio/plantilla.py` genera una sola etiqueta asíncrona por página, con Consent Mode (anuncios denegados), sin Google Signals ni personalización de anuncios, y sin cargar nada si el navegador envía Global Privacy Control.
- La vista previa local (`python3 build.py vista`) no carga GA4.
- Eventos: `page_view` (automático con `config`), `click_to_call`, `estimate_click`, `service_click`, `review_platform_click` (clics); `service_view`, `project_view`, `about_us_view` (al cargar, según `data-ga-vista` del `<body>`); `generate_lead` (envío confirmado del formulario de CrewDay). Parámetros permitidos: `link_location`, `service_name`, `platform`, `project_slug`, `form_name`. Nunca datos personales.
- `pruebas/validar.py` exige el ID autorizado y un único cargador por página.
- Cookie Preferences (pie de página): controlador `window.glAnalitica` en `sitio/plantilla.py` (`activar`, `desactivar`, `limpiar`); preferencia en `localStorage` (`gl-analytics`); al desactivar, `ga-disable`, consentimiento denegado y borrado de cookies `_ga*`, `_gid`, `_gat`.

## Identidad, privacidad y SEO local (Fase 3.3)

- **Negocio de área de servicio.** `contenido/negocio.json` ya no tiene dirección. `area_servicio` (texto y zonas confirmadas) alimenta el pie, las páginas legales y `areaServed`. `privacidad.publicar_direccion` es `false`.
- **Guardia de privacidad.** `sitio/privacidad.py` revisa toda la salida antes de escribirla (`salida.escribir_sitio` genera en una carpeta temporal y solo la publica si no hay hallazgos). Detecta direcciones postales de EE. UU., estado + código postal, coordenadas, JSON-LD con `address`/`geo`/`hasMap` y la huella SHA-256 del domicilio retirado (solo resúmenes, nunca el texto). La variable de entorno `GALLARDO_DOMICILIO_PRIVADO` permite una comprobación literal fuera del repositorio. `pruebas/validar.py` y `pruebas/test_privacidad.py` repiten la revisión; la prueba también recorre todos los archivos rastreados por git.
- **Datos estructurados.** `sitio/esquema.py`: una sola entidad `HomeAndConstructionBusiness` con `@id` `https://www.gallardolandscape.com/#business` y `WebSite` (`#website`) en la portada; `Service` con `provider → #business` en cada servicio; `AboutPage` (`isPartOf → #website`); `BreadcrumbList` en las indexables. `openingHoursSpecification` sale de `horarios`; `sameAs`, de `perfiles` con `verificado` y `en_schema`. Sin `address`, `geo`, `aggregateRating`, `Review` ni precios.
- **Fuentes.** Inter (variable) y Poppins 600/700 se sirven desde `sitio/recursos/fuentes/` (→ `/fuentes/`, licencia OFL incluida), con precarga de Inter y Poppins 700 y fuentes de respaldo con `size-adjust` para evitar saltos. Ya no se usa Google Fonts.
- **Imágenes.** La mascota del encabezado lleva `fetchpriority="high"` y una variante de 400 px en `srcset`. Las galerías aceptan `srcset` explícito por imagen (`[[archivo, ancho], ...]`). La imagen ancha (`imagen_ancha`) usa `height:auto` para conservar su proporción.

## Infraestructura de servicios y proyectos (Fase 3.4.2)

- **Bloques de servicio** en `sitio/bloques.py`: `incluye`, `opciones`, `proceso`, `antes_despues`, `proyectos_relacionados`, `servicios_relacionados` y `zonas`. Reutilizan las tarjetas, las listas con palomita, las reseñas, las preguntas frecuentes y el CTA existentes. Todos son opcionales y devuelven `""` si no tienen contenido real.
- **Contexto del sitio:** `datos.entradas` pasa a cada bloque el catálogo, las zonas, los registros publicados y la página actual (`ctx["_sitio"]`, `ctx["_actual"]`).
- **`contenido/catalogo-servicios.json`:** servicios y subservicios que el sitio ya anuncia. `pagina: null` significa que no hay página propia, y entonces ningún bloque enlaza ese servicio. Al publicar la página y poner su slug, los enlaces aparecen solos.
- **`contenido/zonas.json`:** condados y comunidades. Solo las `autorizada: true` se muestran o se usan en proyectos. Con `pagina` enlazan a su página (Fase 3.7: `sitio/cobertura.py`, mapa propio en `contenido/mapa-cobertura.json`).
- **`contenido/trabajos-locales.json` y `sitio/locales.py` (Fase 3.7, navegación local):** catálogo central de fotos por ciudad y proyectos confirmados, tarjetas de las cuatro divisiones, galería con filtros y la ciudad de origen de la sesión (`gl-origen`, ver `ATRIBUCION-CREWDAY.md`). Las fotos sin autorización solo se copian a la vista previa.
- **`sitio/proyectos.py`:** valida el objeto `proyecto` (servicio, subservicio, ciudad autorizada, condado y estado derivados, fecha, permiso de publicación y fotos con `revisada_privacidad`) y rechaza campos privados (dirección, cliente, teléfono, precio, cuadrilla, camión, coordenadas, ids internos).
- **`revisar_publicacion`** (en `sitio/contenido.py`) bloquea el build si un registro publicado tiene texto de relleno o un enlace interno a una página no publicada.
- **URLs conservadas:** los proyectos siguen en `/project-showcases/<slug>/`. No se creó `/our-work/` ni ninguna redirección.
- Sin conexión con CrewDay; el esquema de intercambio se alineó con el modelo (`contenido/esquemas/crewday-intercambio.schema.json`).
- Pruebas: `pruebas/test_componentes_servicio.py` y la sección "Fase 3.4.2" de `pruebas/navegador/funcional.mjs`.
