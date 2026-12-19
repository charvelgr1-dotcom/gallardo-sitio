# Fase 1 · Gallardo Website 2.0 · Reporte

Rama de prueba: `fase-1-website-2` (basada en `main`, commit `44c6e2e`). **No se publicó nada en producción.** `main` no cambió.

## 1. Auditoría del punto de partida

Verificado sobre el repositorio y sobre `docs/` (el build reproduce `docs/` sin diferencias antes de cambiar nada). No se revisó la URL pública en vivo desde este entorno.

| Requisito | Estado encontrado | Acción |
|---|---|---|
| 9 rutas en el sitemap | Sí, 9 URLs | Sin cambios |
| robots.txt permite rastreo | Sí (`Allow: /`) | Sin cambios |
| Mascota en la portada | Sí, a la derecha en escritorio | Conservada |
| Canonical absoluta | Sí, en todas las páginas, con `www` | Sin cambios; se excluyen gracias y 404 |
| Title y meta description | Sí, en todas | Reemplazados por la propuesta editorial |
| JSON-LD LocalBusiness | Sí, solo en portada, sin `aggregateRating` | Añadido `@id` estable y `logo` |
| GA4 | **No hay instalación en el repositorio** | No se inventó ID. Eventos listos e inactivos |
| Noindex en gracias y 404 | **No existía** | Añadido |
| Canonical de 404 | **Apuntaba a `/404/`** | Eliminada |
| Mascota antes del texto en móvil | **Sí, `order:-1`** | Corregido: texto y botones primero |
| Dimensiones de mascotas | **Faltaban en servicios; altura fija incorrecta en héroe** | Corregido |
| Encabezados sin saltos | **Saltos h1→h3 en pie y en proyecto** | Corregido |

Mascotas: las 8 existen en `fotos/` (home, lawn-care, lawn-mowing, landscaping, hardscaping, fence-solutions, snow-removal, property-cleanup). **Ninguna falta.**

## 2. Cambios por URL (antes → después)

Se aplicó la propuesta editorial de la Fase 1 en las 5 plantillas. Las descripciones de la propuesta sustituyen a las anteriores.

| Ruta | Title antes | Title después | H1 antes | H1 después |
|---|---|---|---|---|
| `/` | Gallardo Landscaping LLC: Lawn Care & Landscaping in Chester County, PA and New Castle County, DE | Lawn Care & Landscaping in Chester & New Castle Counties · Gallardo | Clear Communication. Fast Solutions. Quality Work That Makes Your Home Stand Out. | Lawn Care & Landscaping in Chester County, PA and New Castle County, DE |
| `/lawn-mowing/` | Lawn Mowing \| Gallardo Landscaping LLC | Lawn Mowing in Chester County, PA & New Castle County, DE · Gallardo | Lawn Mowing Services in New Castle County & Chester County | Lawn Mowing in Chester County, PA and New Castle County, DE |
| `/landscaping/` | Landscaping Services \| Gallardo Landscaping LLC | Landscaping in Wilmington, Newark & Chester County · Gallardo | Expert Landscaping Services in Wilmington, Newark & Chester County | Landscaping in Wilmington and Newark, DE and Chester County, PA |
| `/property-cleanup/` | Property Cleanup \| Gallardo Landscaping LLC | Spring & Fall Yard Cleanup in PA & DE · Gallardo Landscaping | Revitalize Your Property with Expert Cleanup | Spring & Fall Yard Cleanup in Chester and New Castle Counties |
| `/fence-solution/` | Fence Installation & Repair \| Gallardo Landscaping LLC | Fence Installation & Repair in PA & DE · Gallardo Landscaping | Fence Solutions You Can Trust | Fence Installation & Repair in Chester and New Castle Counties |

Decisión documentada: se aplicó la propuesta completa. La versión anterior del título de portada era precisa, pero usaba un prefijo de marca distinto al resto del sitio. Para revertirla, basta con restaurar los valores de `build.py`.

Portada, texto de apoyo y acciones: el texto de apoyo es el propuesto; la acción principal (Get an Estimate → `/get-an-estimate/`) y la secundaria (tel:+14847536742) ya existían y se conservaron.

Páginas sin cambio de contenido: `/landscaping/` (solo título, descripción y H1), `/get-an-estimate/` (solo el script del formulario), `/privacy-policy/` y `/terms-and-conditions/` (texto legal idéntico, verificado), `/project-showcases/…/` (solo encabezados `h3`→`h2` con el mismo tamaño), `/thank-you/` (solo `noindex`).

## 3. Cambios técnicos

- **Rastreo:** `/thank-you/` y `/404.html` con `<meta name="robots" content="noindex, nofollow">` y sin canonical. Sitemap (9 URLs) y robots.txt idénticos a la versión anterior.
- **Datos estructurados:** `@id` estable `https://www.gallardolandscape.com/#business` y `logo`. Sin puntuaciones propias.
- **Imágenes:**
  - Mascotas de servicio con `srcset` 360w/640w y dimensiones reservadas.
  - Mascotas del héroe con `srcset` 480w/640w, `sizes` y `height:auto`.
  - Foto de la podadora en versión de 800 px (antes 1024 px, mostrada a 372 px).
  - Logo en versión 2× para el encabezado.
  - Dimensiones en la imagen de limpieza.
- **Accesibilidad:** `aria-expanded` en el botón del menú; encabezados sin saltos; `prefers-reduced-motion` respetado.
- **Medición:** eventos GA4 `click_to_call` y `estimate_click` en clics de teléfono y de estimado. `generate_lead` solo cuando el formulario envía su señal `enviada`, con una sola emisión. Sin datos personales en ningún evento. Son inactivos hasta que exista `gtag`.

## 4. Pruebas y métricas

Entorno: Chrome 158 en el sandbox, Lighthouse 12, perfil móvil, **mediana de 3 ejecuciones por página**, mismo entorno antes y después. Las fuentes de Google y el formulario de CrewDay estaban bloqueados por la red del entorno, así que los resultados de laboratorio no reflejan esas dependencias.

| Página | Rendimiento antes → después | Accesibilidad | Buenas prácticas | SEO | LCP antes → después | CLS |
|---|---|---|---|---|---|---|
| `/` | 99 → 100 | 100 → 100 | 96 → 100 | 100 → 100 | 1.83 s → 1.46 s | 0 → 0 |
| `/lawn-mowing/` | 99 → 99 | 100 → 100 | 96 → 100 | 100 → 100 | 1.97 s → 1.66 s | 0 → 0 |
| `/project-showcases/…` | 100 → 100 | 98 → 100 | 100 → 100 | 100 → 100 | 1.44 s → 1.48 s | 0 → 0 |
| `/get-an-estimate/` | 100 → 100 | 98 → 100 | 100 → 100 | 100 → 100 | 1.40 s → 1.39 s | 0 → 0 |
| `/privacy-policy/` | 100 → 100 | 100 → 100 | 100 → 100 | 100 → 100 | 1.39 s → 1.44 s | 0 → 0 |

Notas:
- El proyecto de Landenberg se midió en su versión final tras corregir los encabezados; sus cuatro categorías quedaron en 100.
- Objetivos de la Fase 1 (rendimiento ≥90, accesibilidad ≥95, buenas prácticas ≥95, SEO 100): **cumplidos en todas las páginas medidas**.
- LCP en `/lawn-mowing/` y `/privacy-policy/` varía ±0.1 s entre ejecuciones; no es un cambio significativo.
- **Peso de imágenes:** la mascota de servicio y la foto de la podadora bajaron de tamaño; se redujo el ahorro estimado que Lighthouse reportaba.
- **Datos de campo (CrUX, p75):** no disponibles desde este entorno. **Pendiente.**

Pruebas de navegación (Chrome, sin enviar solicitudes reales):
- Sin desbordamiento horizontal en 360, 390, 768 y 1440 px, en las 10 páginas.
- En móvil (390 px), el mensaje y los botones aparecen antes del mascota.
- Menú móvil abre y cierra; `aria-expanded` cambia correctamente.
- Eventos GA con un `gtag` de prueba: `click_to_call`, `estimate_click` y `generate_lead` se emiten una vez cada uno.
- Sin errores en consola (excepto recursos externos bloqueados por el entorno).
- Scripts inline validados (12, sin errores de sintaxis).

Capturas: portada en 390 y 1440 px, en `/home/claude/shots/`.

## 5. Estado de cada requisito

**Implementado y comprobado**
- Títulos, descripciones y H1 de las 5 plantillas.
- Mascota después del texto en móvil; perro a la derecha en escritorio.
- Noindex en gracias y 404; canonical de 404 eliminada.
- JSON-LD con `@id` y `logo`.
- Imágenes con dimensiones y variantes responsivas.
- Encabezados sin saltos; `aria-expanded`; movimiento reducido.
- Eventos GA inactivos hasta tener `gtag`.

**Implementado, pendiente de comprobar en vivo**
- `generate_lead` depende de la señal `enviada` del formulario de CrewDay. El formulario no era accesible desde este entorno. Hay que probarlo con una solicitud de prueba en el entorno de CrewDay, no en producción.

**Pendiente (bloqueado o requiere decisión)**
1. **GA4:** no hay instalación en el repositorio. Falta el ID de medición. Confirmar si la página en Jobber tenía GA4 y cuál era su ID; nunca se inventa.
2. **Search Console:** no hay acceso. Falta comprobar la propiedad y enviar el sitemap.
3. **Calificación 4.9 / 67 reseñas:** no se pudo verificar desde aquí. Hay que confirmar con Google antes de publicar.
4. **Reseña de Kate Becker:** no se pudo confirmar que siga publicada. Se conserva donde ya estaba; no se añadió como ejemplo de avisos por lluvia.
5. **Dirección:** el pie dice "[domicilio retirado en la Fase 3.3]" y las páginas legales dicen "[domicilio retirado en la Fase 3.3]". No se cambió el texto legal. Hay que decidir cuál es la forma oficial.
6. **Correo:** se mantiene el actual. El alias `office@gallardolandscape.com` no se publicó; falta confirmar con la oficina que recibe y envía.
7. **Dominio:** la redirección de apex a `www` y HTTPS están en hosting/DNS. No se verificaron ni se tocaron.
8. **Publicación:** no pude consultar la configuración de GitHub Pages (la API está bloqueada por el proxy). Si Pages publica desde `main`, **fusionar esta rama publicaría los cambios**. Verificar antes de fusionar.
9. **Datos de campo** (CrUX) y **medición en producción** con fuentes externas disponibles: pendientes.
10. **Horarios en JSON-LD:** no se añadieron; los horarios ya están visibles en el sitio y podrían añadirse en una fase posterior.

## 6. Reversión

- Los cambios están solo en la rama `fase-1-website-2`. `main` no se modificó.
- Para descartar: `git switch main` y luego `git branch -D fase-1-website-2`. Si se subió al remoto: `git push origin --delete fase-1-website-2`.
- Para revertir un cambio puntual sin descartar la rama: `git checkout main -- build.py docs/` seguido de `python3 build.py`.

## 7. Fase 2

No se avanzó a la Fase 2. No se crearon páginas de ciudades ni se modificó Our Work.
