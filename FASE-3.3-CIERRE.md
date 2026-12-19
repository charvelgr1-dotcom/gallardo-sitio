# Fase 3.3: cierre y validación en producción

**Sitio:** https://www.gallardolandscape.com/
**Fecha:** 19 de diciembre de 2026
**Publicado por:** fusión del PR #5 a `main`, con tu aprobación condicional del 19 de diciembre

> Este reporte no reproduce el domicilio particular. Donde hace falta se dice "el domicilio retirado".

---

## 1. Commit publicado

| Dato | Valor |
|---|---|
| Commit de fusión en `main` (producción) | `19bd4dd0598c5190578ce3c152c89fbfc6753bde` |
| Último commit aprobado de la rama (fijado en la fusión) | `a0fbc75`: reseñas de Google 4.9 con 80 |
| `main` antes de la fusión | `36fa417` (Fase 3.2) |
| Commits de la Fase 3.3 | 9, todos de la rama `fase-3-3-identidad-seo-local` |
| GitHub Actions sobre `a0fbc75` | **Éxito** |
| PR #5 | Pasado a "Ready for review" y fusionado con `merge_method=merge`, fijando el SHA `a0fbc75`. No se fusionó nada más (la Fase 2.4 sigue sin fusionar) |

### Cambio previo a la fusión: reseñas

- En Google Business Profile, revisado en vivo con tu Chrome el 19 de diciembre, la ficha sigue mostrando 4.9 con 80 reseñas.
- Se actualizó la fuente central (`contenido/resenas.json`): total 80, fecha de verificación 2026-12-19.
- El sitio muestra "★ 4.9 · 80 Google reviews" y "Verified December 19, 2026" en la tarjeta de Google. El total combinado sigue siendo "250+" (80 + 199 = 279, con umbral de 50).
- Sin `aggregateRating` ni `Review` en el JSON-LD; lo comprueban las pruebas y el validador.

## 2. Evidencia del despliegue

- **GitHub Pages:** el flujo "pages build and deployment" del commit `19bd4dd` terminó con éxito.
- **Producción corresponde al commit aprobado:** desde tu Chrome se descargó cada archivo de producción sin caché, se calculó su SHA-256 y se comparó con lo que genera `19bd4dd`:
  - 12 páginas HTML, `sitemap.xml`, `robots.txt`, `estilo.css` y las 3 fuentes: **18 de 18 iguales**;
  - 61 imágenes y el favicon: **63 de 63 iguales**;
  - una URL inexistente responde **404**.

## 3. Resultados reales de producción

| Revisión (en producción) | Resultado |
|---|---|
| Las 12 páginas generadas | Responden 200 y tienen un H1 cada una |
| Canonical | Absoluta y correcta en las 10 indexables. `noindex, nofollow` en Thank you y 404 |
| Sitemap | 10 URLs, las mismas de antes |
| `robots.txt` | `Allow: /` y declara el sitemap |
| Datos estructurados | Portada: WebSite + HomeAndConstructionBusiness. Servicios: Service + BreadcrumbList. About: AboutPage + BreadcrumbList. Demás indexables: BreadcrumbList. Todos se analizan sin error |
| GA4 | Un solo cargador por página y **un solo `page_view`** por carga (portada y Get an Estimate) |
| Cookie Preferences | El botón aparece; el panel abre con la analítica activada y se cerró **sin guardar** (no quedó ninguna preferencia guardada) |
| Menú móvil | Abre (6 enlaces, `aria-expanded=true`) y cierra. Se probó con el botón desde el código de la página, en ventana de escritorio, no en un teléfono real |
| Botones de llamada | Todos apuntan a `tel:+14847536742`. No se marcó ninguna llamada |
| Formulario de CrewDay | El iframe carga desde gallardo-crewday.netlify.app y muestra el formulario completo. **No se envió ninguna solicitud** |
| Fuentes locales | Inter, Poppins 600 y Poppins 700 se descargan de `/fuentes/` y quedan cargadas. Ninguna petición a Google Fonts |
| Imágenes | Ninguna rota. La mascota usa `fetchpriority="high"` |

## 4. Comparativa de rendimiento (PageSpeed Insights en producción)

Antes = Fase 3.2.1 (19 dic 2026, 11:43 AM). Después = hoy, a partir de la 1:18 PM. Una corrida de PageSpeed por página, que analiza móvil y escritorio.

### Móvil

| Página | Rendimiento | Accesibilidad / Buenas prácticas / SEO | LCP | CLS | FCP |
|---|---|---|---|---|---|
| Home | 95 → **100** | 100 / 100 / 100 | 1.5 → **0.9 s** | **0.134 → 0** | 1.5 → 0.9 s |
| About Us | 100 → **100** | 100 / 100 / 100 | 1.5 → 0.9 s | 0.006 → 0 | 1.5 → 0.9 s |
| Lawn Mowing | 94 → **100** | 100 / 100 / 100 | 2.1 → 1.6 s | **0.136 → 0** | 1.5 → 0.9 s |
| Landscaping | 94 → **100** | 100 / 100 / 100 | **2.7 → 1.5 s** | 0.087 → 0 | 1.5 → 0.9 s |
| Property Cleanup | 94 → **98** | 100 / **96 → 100** / 100 | 1.7 → 2.2 s | **0.138 → 0** | 1.5 → 0.9 s |
| Fence Solutions | 91 → **100** | 100 / 100 / 100 | **3.1 → 1.4 s** | 0.094 → 0 | 1.5 → 0.9 s |
| Get an Estimate | 99 → 99 | 100 / 100 / 100 | 1.6 → 1.6 s | 0.01 → 0.001 | 1.6 → 1.6 s |

### Escritorio

Las 7 páginas dan 100 en las cuatro categorías, igual que antes.

| Página | LCP (antes → después) | CLS (antes → después) |
|---|---|---|
| Home | 0.8 → 0.6 s | 0.035 → 0 |
| About Us | 0.4 → 0.2 s | 0.011 → 0 |
| Lawn Mowing | 0.7 → 0.7 s | 0.009 → 0 |
| Landscaping | 0.5 → 0.5 s | 0.01 → 0 |
| Property Cleanup | 0.7 → 0.3 s | 0.009 → 0 |
| Fence Solutions | 0.7 → 0.7 s | 0.009 → 0 |
| Get an Estimate | 0.5 → 0.4 s | 0.005 → 0.034 |

### Puntos que pediste revisar

- **CLS de Home:** 0.134 → **0**. Corregido.
- **CLS de Lawn Mowing:** 0.136 → **0**. Corregido.
- **Property Cleanup:** CLS 0.138 → **0**. PageSpeed ya no marca "imágenes con proporción incorrecta" (la auditoría pasa) y Buenas prácticas sube de 96 a 100. Su LCP pasó de 1.7 a 2.2 s, dentro del objetivo de 2.5 s. Es una sola corrida y conviene vigilarla.
- **LCP de Landscaping:** 2.7 → **1.5 s**. Corregido.
- **LCP de Fence Solutions:** 3.1 → **1.4 s**. Corregido; el valor en el límite que dio la simulación local no se repitió en producción.
- **Get an Estimate en escritorio:** CLS de 0.005 a 0.034, todavía muy por debajo de 0.1. La página no cambió en esta fase (el formulario y su script son idénticos a los de `main`). Probablemente viene del iframe de CrewDay al ajustar su altura, pero no lo pude comprobar.
- **Sin regresiones** que obliguen a revertir. No se revirtió nada; los cambios de privacidad se conservan.

**Límites de estas mediciones:**
- Son de laboratorio, con una corrida por página; PageSpeed varía de una corrida a otra.
- No hay datos de campo: Search Console todavía no tiene suficiente tráfico, así que **el INP no se puede medir aún**.

## 5. Validación de privacidad

| Revisión | Resultado |
|---|---|
| Salida pública completa (12 HTML, CSS, XML, TXT, JSON-LD, metadatos y JavaScript en línea) con `sitio/privacidad.py`, en `docs/` y `vista-previa/` | **0 hallazgos** |
| Las mismas páginas en producción (direcciones, código postal, coordenadas, claves `address`/`geo`/`aggregateRating` en JSON-LD) | **0 hallazgos** |
| Producción idéntica byte a byte a la salida revisada | Sí (18 archivos de texto y fuentes, 63 imágenes) |
| Imágenes publicadas (61) | **0 con GPS, 0 con EXIF o XMP** |
| Archivos rastreados por git en `main` | 0 con la huella del domicilio (prueba automática) |
| Documentos generados en esta fase (reportes, propuesta) | Sin el domicilio |
| **Diferencias del PR #5** | **Sí lo muestran**: 16 de 66 archivos tienen el domicilio en líneas **eliminadas** (en rojo en la pestaña "Files changed"): la versión anterior de `contenido/negocio.json`, 12 páginas de `docs/` y 3 reportes antiguos. **Ninguna línea agregada lo contiene** |

El riesgo del punto anterior es el mismo que el del historial: cualquiera que abra el PR #5 o un commit antiguo puede verlo. No se reescribió el historial, no hubo push forzado y no cambió la visibilidad. La propuesta para resolverlo está en la sección 8 y en `PROPUESTA-HISTORIAL-GIT.md`.

## 6. Twilio y páginas legales

- **URLs conservadas:** `/privacy-policy/` y `/terms-and-conditions/` (200 en producción, en el sitemap, con canonical).
- **Comparación del texto visible frente a `main`:**
  - Privacy Policy: 45 líneas antes y después. Único cambio: la línea del domicilio del bloque de contacto, reemplazada por "Serving Chester County, PA & New Castle County, DE".
  - Terms & Conditions: 35 líneas antes y después. Únicos cambios: esa misma línea y la fecha de actualización (18 → 19 de diciembre de 2026).
- **Se conservan intactos:** STOP, HELP, "Message and data rates may apply", frecuencia de mensajes, consentimiento y opt-in, "We do not sell or share your SMS opt-in data" y el tratamiento de datos.
- **Requisitos concretos en conflicto:** ninguno encontrado.
  - Twilio pide que las URLs de Privacy Policy y Terms sean públicas y funcionen; ambas siguen igual.
  - La dirección del negocio se pide en el **formulario de registro de marca** de Twilio, no en la página web.
  - El teléfono y el correo de contacto no cambiaron.
- **Twilio y sus campañas no se modificaron.**

## 7. Estado del SEO técnico

- **Indexación:** 10 URLs indexables con canonical absoluta; Thank you y 404 con `noindex`; sitemap y robots correctos.
- **Identidad:** una sola entidad `#business` (HomeAndConstructionBusiness, área de servicio, horarios, `sameAs` verificado); un `Service` por servicio enlazado con `provider`; WebSite, AboutPage y BreadcrumbList. Validación de schema.org en la Fase 3.3: 0 errores y 0 advertencias.
- **Limitación conocida:** sin dirección, el resultado enriquecido de negocio local de Google no es elegible. El SEO local depende de Google Business Profile.
- **Search Console:** vinculado a GA4 desde la Fase 3.2.1. Al momento de esa revisión, la indexación y el rendimiento aún estaban procesándose. No lo volví a revisar en esta fase.

## 8. Propuesta para proteger el historial de GitHub

Resumen de `PROPUESTA-HISTORIAL-GIT.md`:

1. **Primero:** ocultar el domicilio y el correo personal en la página de negocio de Nextdoor (solo tú puedes hacerlo).
2. **Recomendada (Opción A):** contratar GitHub Pro y hacer el repositorio privado.
   - Pages sigue publicando el sitio de forma pública desde un repositorio privado con Pro.
   - No se reescribe nada y no se pierde trabajo.
   - Es reversible y no cambia el dominio ni el DNS.
3. **Opción B:** reescribir el historial con `git filter-repo`, hacer push forzado y pedir al Soporte de GitHub que borre las vistas en caché y las referencias de los PR. Rompe las diferencias de los PR cerrados y los clones viejos.
4. **Opción C:** repositorio nuevo y limpio. **No recomendada**, porque mover el dominio interrumpe Pages mientras se vuelve a emitir el certificado.

No se ejecutó ninguna; espero tu decisión.

## 9. Riesgos pendientes

1. El domicilio sigue visible en el historial, las ramas antiguas y las diferencias de los PR de GitHub (sección 8).
2. Nextdoor muestra públicamente el domicilio y un correo personal.
3. Sin datos de campo todavía (INP pendiente). Las cifras de PageSpeed son de una sola corrida de laboratorio.
4. El LCP móvil de Property Cleanup (2.2 s) quedó más cerca del límite que antes.
5. El horario de fiestas (24 y 25 de diciembre) no está cargado en Google Business Profile.
6. Instagram: no hay perfil verificado.
7. La Fase 2.4 sigue sin fusionar, a la espera de tu aprobación.

## 9 bis. Falla de GitHub Actions en el PR #6 (corregida)

- **Qué pasó:** la validación del PR #6 (solo documentación) falló en las pruebas de navegador. Antes había fallado igual en `064e964` y `a37730f`, siempre en el mismo punto: después de las pruebas del menú móvil, al abrir una pestaña nueva, Chrome perdía la sesión (`ProtocolError: Session with given id not found`). Ninguna prueba del sitio falló, y el build, las pruebas unitarias y la validación pasaron.
- **Causa probable:** la memoria compartida (`/dev/shm`) es pequeña en los servidores de GitHub y el script abría y cerraba muchas pestañas seguidas.
- **Corrección** (solo en `pruebas/navegador/funcional.mjs`, sin tocar el sitio):
  - Chrome se inicia con `--disable-dev-shm-usage`;
  - abrir una pestaña se reintenta una vez si Chrome pierde la sesión;
  - la revisión de desbordamiento usa una sola pestaña para las 11 URL.
- **Resultado:** 54 de 54 en tres corridas locales y **3 de 3 corridas exitosas** en GitHub Actions (commit `c81b239`).
- **Producción no se vio afectada:** el sitio publicado corresponde a `19bd4dd` y no cambió.

## 10. Recomendaciones para la Fase 3.4

Son solo recomendaciones; no se inició la fase.

1. **Seguimiento de producción:** repetir PageSpeed en 7 y 28 días (mediana de 3 corridas) y revisar Search Console: indexación de las 10 URLs, consultas, clics e informes de Search Console en GA4.
2. **Marcar `generate_lead` como evento clave** en GA4 cuando aparezca en la lista de eventos (pendiente desde la Fase 3.2.1).
3. **Contenido local sin inventar cobertura:** solo zonas confirmadas, con texto propio, siguiendo `SEO-RULES.md`. La auditoría de la Fase 3.1 marcó la cobertura geográfica (15/100) y los enlaces internos (45/100) como lo más débil.
4. **Enlazado interno** entre servicios, proyectos y About Us.
5. **Más proyectos reales** en la vitrina, con fotos autorizadas y sin datos de clientes.
6. **Vigilar Property Cleanup:** LCP y peso de sus fotos antes/después; variantes más pequeñas con `srcset` si hace falta, como en Fence Solutions.

---

### Verificado y no verificado

**Verificado directamente:**
- el despliegue y que producción coincide byte a byte con el commit aprobado;
- la ausencia del domicilio en toda la salida y en producción;
- canonical, robots, sitemap, datos estructurados, GA4 (un `page_view`), Cookie Preferences, botones de llamada, carga del formulario, fuentes e imágenes;
- PageSpeed (una corrida por página);
- que Google sigue mostrando 4.9 con 80 reseñas.

**No verificado:**
- el menú en un teléfono físico (se probó desde el código en ventana de escritorio);
- datos de campo e INP;
- la causa del CLS de 0.034 en Get an Estimate en escritorio;
- el estado actual de Search Console.
