# Fase 3.1: Auditoría SEO local y de conversiones

Fecha: 2026-12-19. Versión auditada: `main` en `23f2ecf` (la publicada). Rama del reporte: `fase-3-1-auditoria` (solo documentación; no se modificó código).

## Cómo leer este reporte

- **Verificado en el repositorio:** lo que se comprobó directamente en `docs/` (el sitio generado), en `contenido/` y en el código.
- **Requiere acceso externo:** lo que depende de Google Analytics, Search Console, Google Business Profile, CrewDay o el hosting. No se inventaron métricas de tráfico, posiciones ni conversiones: no hay datos de campo disponibles en este entorno.
- Calificaciones de 0 a 100, sobre la situación actual y no sobre el potencial.

## Resumen

El sitio tiene una base técnica sólida: URLs limpias, canonical correctas, sitemap coherente, un H1 por página, contenido generado desde JSON y Lighthouse en 100. Las debilidades están en tres frentes: **no se mide nada en producción** (GA4 no está activo), **no hay páginas de cobertura geográfica** y **las páginas de servicios son delgadas y casi no se enlazan entre sí**. También hay datos de negocio publicados que siguen marcados como pendientes (horarios y correo).

| Área | Calificación | Estado |
|---|---|---|
| Arquitectura SEO | 70 | Funciona; faltan páginas clave |
| Títulos y meta descriptions | 78 | Funciona; ajustes menores |
| Encabezados H1–H3 | 85 | Funciona |
| Datos estructurados | 50 | Incompleto |
| Sitemap, robots y canonical | 90 | Funciona |
| Enlaces internos | 45 | Necesita mejoras |
| Páginas de servicios | 55 | Necesita mejoras |
| Cobertura geográfica | 15 | Falta |
| Duplicado y canibalización | 70 | Riesgo moderado |
| Intención comercial y local | 65 | Necesita mejoras |
| Formulario de cotización | 70 | Funciona; sin atribución |
| Llamadas a la acción | 85 | Funciona |
| Google Analytics y Search Console | 20 | No activo / no verificable |
| Medición de llamadas, solicitudes y conversiones | 30 | Preparado, no activo |
| Preparación para CrewDay | 55 | Diseñado, no implementado |

## 1. Arquitectura SEO — 70

**Verificado:**
- 10 URLs indexables en el sitemap: portada, 4 servicios (`/lawn-mowing/`, `/landscaping/`, `/property-cleanup/`, `/fence-solution/`), 1 proyecto, About Us, estimado y 2 páginas legales. `/thank-you/` y la 404 tienen `noindex, nofollow`.
- El contenido sale de JSON con estados de publicación (Fase 1.2). Las colecciones `ciudades` y `articulos` existen pero están vacías.
- La portada anuncia 6 servicios, pero solo 4 tienen página. Hardscaping y Snow Removal enlazan al formulario, y Lawn Care (aireación y resiembra) enlaza a Lawn Mowing.
- Las URLs heredadas de Jobber (por ejemplo `/fence-solution/` en singular) se conservaron. Es correcto: cambiarlas exigiría redirecciones y no aporta.

**Por qué no es más alta:** faltan páginas para servicios que sí se ofrecen y no hay páginas geográficas. La arquitectura las soporta, pero no se han creado.

## 2. Títulos y meta descriptions — 78

**Verificado:** todos son únicos. Los títulos de servicios incluyen el servicio y la zona. Las descripciones miden entre 69 y 150 caracteres.

**Por mejorar:**
- El título del proyecto mide 81 caracteres y se cortará en Google ("Weekly mowing keeps Landenberg lawn neat and inviting | Gallardo Landscaping, LLC").
- Los separadores no son uniformes ("·" en servicios, "|" en el resto).
- El título de la portada termina en "· Gallardo", sin el nombre completo de la marca.
- Las descripciones de las páginas legales (71 y 84 caracteres), de la 404 y de gracias son cortas, aunque esas páginas tienen poco valor de búsqueda.
- La descripción del estimado ofrece "free estimate". Hay que confirmar que esa promesa es correcta.

## 3. Encabezados H1, H2 y H3 — 85

**Verificado:** cada página tiene un solo H1 y una jerarquía H2 → H3 lógica. Los H1 de servicios incluyen el servicio y la zona.

**Por mejorar:**
- En About Us, "Clear Communication" y "Reliable Scheduling" aparecen dos veces como H3 (en Capacidad y en Valores).
- Algunos H1 son largos ("Fence Installation & Repair in Chester and New Castle Counties"), aunque es aceptable.
- Varios H2 son genéricos ("Ready for a new fence?", "Frequently asked questions") y podrían aportar más contexto local.

## 4. Datos estructurados Schema.org — 50

**Verificado:**
- La portada tiene `HomeAndConstructionBusiness` con `@id`, nombre, teléfono, correo, dirección, `areaServed` y logo.
- Todas las páginas internas tienen `BreadcrumbList`, y About Us tiene `AboutPage` vinculada a la empresa.
- No hay `aggregateRating` propio (correcto, por regla del proyecto).
- El JSON-LD de todas las páginas es válido como JSON.

**Falta o mejorar:**
- La entidad del negocio solo está en la portada.
- Faltan `openingHours` (bien omitido mientras los horarios no estén confirmados), `sameAs` (Google, Facebook, Thumbtack, Nextdoor), `geo`, `image` y `priceRange` (opcional).
- Las páginas de servicios no tienen `Service` vinculado a `#business` ni `areaServed` por servicio.
- El proyecto no tiene marcado propio.
- No se validó con la herramienta de resultados enriquecidos de Google (requiere acceso externo).

## 5. Sitemap, robots.txt y canonical — 90

**Verificado:**
- `robots.txt` permite todo y declara el sitemap.
- El sitemap solo lista URLs canónicas e indexables.
- Cada página indexable tiene una canonical absoluta que coincide con su URL. `CNAME` apunta a `www.gallardolandscape.com`.

**Por mejorar:**
- La portada, el estimado y las legales no tienen `lastmod`.

**Requiere acceso externo:**
- Confirmar que el sitemap está enviado en Search Console.
- Confirmar que `gallardolandscape.com` sin www redirige a www.
- Comprobar en producción los códigos HTTP y las cabeceras `X-Robots-Tag`.

## 6. Enlaces internos — 45

**Verificado:**
- El menú y el pie enlazan a todas las páginas principales.
- Dentro del contenido (fuera del menú y el pie), las 4 páginas de servicios solo enlazan al formulario.
- Ningún servicio enlaza a otro servicio relacionado, al proyecto de Landenberg ni a About Us.
- La portada enlaza a 4 servicios, al proyecto y a About Us.
- La sección `relacionados` ya existe en el sistema de bloques, pero no se usa.

**Impacto:** las páginas de servicios reciben poca autoridad interna contextual, y el usuario no tiene caminos naturales entre servicios afines (por ejemplo, de mowing a cleanup).

## 7. Páginas de servicios — 55

**Verificado (palabras en el contenido principal):** Lawn Mowing 390, Landscaping 264, Fence 191 y Property Cleanup 112. El build ya marca Property Cleanup como contenido delgado.

**Por mejorar:**
- Hay poca información específica: qué incluye el servicio, frecuencia, temporada, zona, proceso y qué esperar.
- Solo Lawn Mowing tiene testimonios relacionados. Las demás no tienen reseñas propias verificadas (Amber P. y John Watson siguen pendientes).
- Hay preguntas frecuentes en dos servicios.
- Faltan páginas para servicios ofrecidos: Hardscaping, Lawn Care (aireación y resiembra) y Snow Removal (temporada de enero a febrero).

**Riesgo:** crear esas páginas sin contenido real (fotos, alcance, zonas) produciría páginas delgadas. Hace falta material del propietario.

## 8. Cobertura geográfica — 15

**Verificado:**
- No existe ninguna página geográfica. La colección `ciudades` está vacía.
- Las zonas solo se mencionan en textos. La pregunta frecuente de la portada lista Oxford, Kennett Square, Avondale, Landenberg, Wilmington, Newark y Bear.
- Landscaping apunta a "Wilmington, Newark & Chester County", mientras que los demás servicios apuntan a nivel condado. Esa falta de criterio puede confundir.

**Riesgo importante:** las páginas por ciudad hechas en serie con texto intercambiable son "doorway pages" y Google las penaliza. La regla del proyecto (SEO-RULES.md) ya exige cobertura confirmada y contenido propio.

**Recomendación:** empezar con 2 páginas de condado (Chester County, PA y New Castle County, DE) con contenido real, y agregar ciudades solo cuando haya proyectos, fotos o testimonios de esa zona.

## 9. Contenido duplicado y canibalización — 70

**Verificado:**
- Hay poca duplicación textual. Solo 6 frases largas se repiten entre páginas: los testimonios (intencional), el bloque de reputación y los datos de contacto de las páginas legales.
- "Landscaping" aparece en todos los títulos porque es parte del nombre de la marca. No es canibalización.

**Riesgos de canibalización:**
- La portada ("Lawn Care & Landscaping in Chester & New Castle Counties") compite con `/landscaping/` y `/lawn-mowing/` por los mismos términos principales.
- `/landscaping/` habla de "seasonal maintenance & clean-ups" y la tarjeta de la portada dice "Spring and fall clean-ups", lo que se cruza con `/property-cleanup/`.
- "Lawn Care" en la portada enlaza a Lawn Mowing, pero describe aireación, que no tiene página.

**Recomendación:** un mapa de palabras clave que asigne una intención principal a cada URL, antes de crear contenido nuevo.

## 10. Intención de búsqueda comercial y local — 65

**Verificado:** las páginas de servicios responden a una intención comercial (servicio + zona + estimado) y tienen llamada a la acción visible. La portada combina marca, servicios y prueba social.

**Por mejorar:**
- Falta contenido que responda dudas típicas antes de contratar (alcance, frecuencias, temporada, qué incluye una limpieza o una cerca).
- No se cubren búsquedas locales por condado ni por ciudad (ver punto 8).
- No hay precios ni rangos. Es una decisión válida del negocio, pero conviene explicar cómo se cotiza (la portada ya lo hace en una pregunta frecuente).

**Requiere acceso externo:** las consultas reales que traen tráfico solo se ven en Search Console.

## 11. Formulario de cotización — 70

**Verificado:**
- `/get-an-estimate/` incrusta el formulario de CrewDay en un iframe con `title` accesible y un enlace alternativo por si no carga.
- La comunicación iframe → sitio valida el origen y la ventana. El aviso de envío se procesa una sola vez y lleva a `/thank-you/` (noindex).
- La página tiene solo 41 palabras: no tiene elementos de confianza alrededor del formulario (reseñas, zona, qué pasa después).

**Falta:**
- El iframe recibe solo `?c=gallardo-landscaping`. No pasa la página de origen ni los parámetros de campaña (UTM, gclid), así que CrewDay no puede saber de dónde vino cada solicitud.

**Requiere acceso externo:** los campos, la validación, la experiencia móvil dentro del formulario y su tasa de envío están en CrewDay.

## 12. Llamadas a la acción — 85

**Verificado:**
- Todas las páginas tienen "Get an Estimate" y el teléfono en la cabecera, más el bloque de llamada a la acción con "Call (484) 753-6742".
- La portada tiene 7 enlaces al estimado.
- Los enlaces `tel:` usan el formato internacional correcto.

**Por mejorar:**
- No hay opción de mensaje de texto (SMS), aunque el negocio usa SMS (Twilio) y hay quien prefiere escribir. Requiere decisión del propietario.
- No hay una llamada a la acción fija en móvil (en revisión visual previa el teléfono se ve en el encabezado; falta medir si conviene).

## 13. Google Analytics y Search Console — 20

**Verificado:**
- El código de GA4 está listo pero **inactivo en producción**: el ID se toma de la variable `GA4_MEASUREMENT_ID` al generar el sitio, y `docs/` no carga gtag en ninguna página.
- No hay etiqueta de verificación de Search Console en el HTML.
- La política de privacidad no menciona analítica ni cookies. Hay que actualizarla antes de activar GA4.

**Requiere acceso externo:**
- Si existe una propiedad GA4 y su ID.
- Si el dominio ya está verificado en Search Console (puede estar verificado por DNS, que no se ve en el HTML).
- El estado de indexación y las consultas.

## 14. Medición de llamadas, solicitudes y conversiones — 30

**Verificado (preparado, no activo):**
- Hay eventos definidos sin datos personales: `click_to_call` (clic en teléfono), `estimate_click` (clic hacia el formulario) y `generate_lead` (envío confirmado por CrewDay, una sola vez).
- Las pruebas automáticas los cubren con un gtag de prueba.

**Falta:**
- GA4 activo y los eventos marcados como conversiones.
- Medir llamadas reales: hoy solo se mediría el clic, no la llamada completada. Una línea de seguimiento de llamadas afectaría la consistencia del teléfono con Google Business Profile y es decisión del propietario.
- Unir solicitudes con trabajos vendidos (CrewDay o Jobber) para saber qué canal produce clientes.

**No se inventaron cifras:** no hay datos de conversiones disponibles.

## 15. Preparación para CrewDay — 55

**Verificado:**
- El formulario ya es de CrewDay.
- Existe el esquema de intercambio `contenido/esquemas/crewday-intercambio.schema.json` (diseño, sin datos privados), pensado para que CrewDay entregue trabajos terminados como proyectos.
- Las estadísticas tienen una estructura lista para indicadores públicos autorizados.

**Falta:**
- Atribución de origen (página y campaña) hacia CrewDay.
- La conexión real (fuera del alcance mientras no se autorice).
- Definir qué datos de CrewDay pueden volverse públicos (proyectos, zonas) sin exponer clientes.

## Datos de negocio pendientes que afectan el SEO local

- **Horarios:** se publican en el pie de todas las páginas, pero en `negocio.json` están como "pendiente: confirmar con el dueño". Deben coincidir con Google Business Profile.
- **Correo:** está marcado como "confirmado temporalmente".
- **Enlace a Google:** el destino del perfil está sin confirmar. El pie ya enlaza a `maps.google.com/?cid=…`.

## Prioridades

| # | Acción | Impacto esperado | Esfuerzo | Riesgo |
|---|---|---|---|---|
| 1 | Activar medición: GA4 (con política de privacidad actualizada), conversiones y Search Console | Alto: sin esto no se puede evaluar nada | Bajo | Bajo |
| 2 | Confirmar horarios, correo y enlace a Google (consistencia con Google Business Profile) | Alto para SEO local | Bajo | Bajo |
| 3 | Pasar el origen y los UTM al formulario de CrewDay | Alto para saber qué canal trae clientes | Medio (requiere cambio en CrewDay, aprobado aparte) | Bajo |
| 4 | Mapa de palabras clave por URL y enlaces internos entre servicios y proyecto | Medio–alto | Bajo | Bajo |
| 5 | Ampliar páginas de servicios delgadas (Property Cleanup, Fence) con contenido real | Medio–alto | Medio (requiere información del propietario) | Bajo |
| 6 | Completar datos estructurados (negocio en todas las páginas, `sameAs`, `Service`) | Medio | Bajo | Bajo |
| 7 | Dos páginas de condado con contenido propio | Alto a mediano plazo | Medio | Medio si el contenido es genérico |
| 8 | Páginas nuevas: Hardscaping, Lawn Care y Snow Removal | Medio | Medio–alto (fotos y alcance reales) | Medio si quedan delgadas |
| 9 | Mejoras de conversión en `/get-an-estimate/` (confianza, qué pasa después) | Medio | Bajo | Bajo |
| 10 | Páginas por ciudad, solo con proyectos o testimonios locales | Medio | Alto | Alto si se hacen en serie |

## Plan por etapas

Cada etapa conserva los estándares actuales: Lighthouse móvil ≥ 90 en rendimiento, 95 en accesibilidad y buenas prácticas y 100 en SEO; pruebas unitarias y de navegador; contenido en JSON; rama de prueba y aprobación antes de publicar.

**Etapa 3.2 — Medición (primero, porque sin ella no hay forma de comparar)**
- Actualizar la política de privacidad (analítica, cookies).
- Activar GA4 con el ID real. Confirmar en GA4 los eventos `generate_lead`, `click_to_call` y `estimate_click`, y marcar las conversiones.
- Verificar Search Console y enviar el sitemap.
- Necesito del propietario: el ID de GA4 (o crear la propiedad) y acceso o confirmación de Search Console.

**Etapa 3.3 — Consistencia local y datos estructurados**
- Confirmar horarios, correo y enlace del perfil de Google.
- Ampliar el JSON-LD del negocio (`sameAs`, `geo`, `image`, y `openingHours` cuando los horarios estén confirmados).
- Añadir `Service` por página de servicio, vinculado a `#business`.

**Etapa 3.4 — Servicios y enlaces internos**
- Mapa de palabras clave para resolver la canibalización entre la portada, Landscaping, Lawn Mowing y Property Cleanup.
- Enlaces contextuales entre servicios y hacia el proyecto.
- Ampliar Property Cleanup y Fence. Decidir con el propietario si se crean Hardscaping, Lawn Care y Snow Removal, y con qué material real.

**Etapa 3.5 — Cobertura geográfica**
- Páginas de Chester County, PA y New Castle County, DE con contenido propio, servicios disponibles, proyectos y testimonios de la zona.
- Ciudades solo cuando haya material local verificable.

**Etapa 3.6 — Conversión**
- Elementos de confianza y "qué pasa después" en `/get-an-estimate/`.
- Evaluar SMS y llamada a la acción fija en móvil, con medición antes y después.

**Etapa 3.7 — Atribución con CrewDay (requiere aprobación para tocar CrewDay)**
- Pasar la página de origen y los UTM al formulario y guardarlos con cada solicitud.
- Más adelante, alimentar proyectos públicos desde CrewDay con el esquema ya diseñado.

## Riesgos generales

- **Páginas delgadas o en serie:** pueden bajar la calidad percibida del sitio completo. Mitigación: publicar solo con contenido propio y validar con el detector de duplicados que ya existe.
- **Cambiar el teléfono por uno de seguimiento:** rompe la consistencia con Google Business Profile. Mitigación: medir clics primero y decidir después.
- **Activar GA4 sin actualizar la privacidad:** riesgo legal y de confianza. Mitigación: hacerlo en la misma etapa.
- **Expectativas:** las mejoras técnicas no garantizan posiciones. Los resultados se evaluarán con Search Console y GA4 después de publicar, sin promesas de tráfico.

## Lo que necesito del propietario para avanzar

1. El ID de GA4, o autorización para crear la propiedad.
2. Confirmación o acceso a Search Console.
3. Los horarios reales (igual que en Google Business Profile) y el correo definitivo.
4. La URL del perfil de Google para el botón "Read Our Google Reviews".
5. Para servicios nuevos o páginas de condado: alcance real, fotos y zonas atendidas.
6. Aprobación para cambiar CrewDay en la etapa de atribución.
