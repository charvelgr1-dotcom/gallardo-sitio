# Fase 2.1 — About Us / Our Story

Rama: `fase-2-1-about-us`, derivada de `1a0ec72` (última versión de la Fase 1.2).

Estado: **completada en la rama, lista para revisión. No publicada en producción. No fusionada. CrewDay sin cambios. Fase 2.2 no iniciada.**

## Pendiente antes de publicar

1. **Consentimiento para publicar la foto de los trabajadores (estación 01).** La foto muestra a personas reconocibles y, al fondo, una propiedad particular. Las personas son el dueño y su hermano, que lo confirmaron. Queda pendiente confirmar que el dueño de la propiedad del fondo acepta que aparezca. Si alguien no acepta, se retira la foto quitando su entrada de `about-us.json`; la página sigue funcionando sin ella.

Las dos fotos ya están integradas: estación 01 (`historia-primeros-trabajos.webp`, 960 × 720, 151 KB) y estación 02 (`historia-crecimiento.webp`, 1000 × 750, 208 KB). Los originales están en `fotos-originales/` y no se publican.

## Decisiones del dueño (resueltas)

- **Nombre de la staff:** "Mirella" (el brief decía "Miry").
- **Nombre legal:** unificado en todo el sitio como "Gallardo Landscaping, LLC", la forma del perfil de Google Business Profile. Cambian títulos, metadatos, pie, JSON-LD y alt de imágenes. Como efecto SEO, los títulos de las páginas existentes cambian su nombre de marca de "LLC" a ", LLC"; conviene revisarlo en la indexación.
- **Elvia:** "Around 2024", sin fecha exacta.

## Qué se construyó

- **URL** `/about-us/`, con canonical absoluta, sin `noindex` y en el sitemap con su `lastmod` (2026-12-18).
- **Title y meta** exactos según el brief.
- **H1** "Family-Owned. Built on Hard Work. Grown Through Trust." y subtítulo del brief.
- **Línea de tiempo vertical** con las cinco estaciones en orden. Cada una se revela al desplazarse. Sin JavaScript o con movimiento reducido, todo el contenido queda visible.
- **Valores**: cinco tarjetas, con énfasis en comunicación, puntualidad y fechas de entrega.
- **Cierre**: las tres frases del brief, literales, la firma "The Gallardo Landscaping Family", la mascota como elemento secundario y el botón Get an Estimate.
- **JSON-LD `AboutPage`** con `about` y `mainEntity` apuntando al `@id` de la empresa (`/#business`). No duplica la entidad ni incluye `aggregateRating`.
- **Migas**: Home > About Us.
- **Menú y pie**: About Us entre Fence Solutions y Our Work. El pie se genera desde el mismo menú.
- **Portada**: sección "Our story" con enlace a la página.
- **Fotos por JSON**: cada estación tiene `fotos`. Para cada foto se exigen `archivo`, `alt`, `ancho` y `alto`. El build valida que el archivo exista.

## Cambios técnicos

| Archivo | Cambio |
|---|---|
| `contenido/paginas/about-us.json` | Página nueva, con todo el contenido |
| `sitio/**`, `contenido/**` | Nombre legal unificado a "Gallardo Landscaping, LLC" |
| `contenido/negocio.json` | Entrada "About Us" en el menú |
| `sitio/contenido.py` | Colección `paginas` (tipo `pagina`), validación de estaciones y de dimensiones de fotos |
| `sitio/bloques.py` | Tipos `linea_tiempo`, `valores` y `citas`; subtítulo opcional en `cabecera` |
| `sitio/paginas/datos.py` | Metadata `schema` y nombre de migas |
| `sitio/plantilla.py` | JSON-LD `AboutPage` |
| `sitio/paginas/inicio.py` | Sección "Our story" en la portada |
| `sitio/recursos/estilo.css` | Estilos nuevos, solo para las clases nuevas |
| `pruebas/test_about_us.py` | 25 pruebas nuevas |
| `pruebas/test_contenido.py` | Cifra de páginas indexables: 9 → 10 |
| `pruebas/navegador/funcional.mjs` | 6 pruebas nuevas de About Us |
| `fotos-originales/` | Carpeta para los originales (no se publica) |

## Resultados de pruebas

- **Pruebas unitarias**: 59 de 59 correctas (33 antes + 26 de About Us).
- **Pruebas de navegador**: 24 de 24 correctas. Incluyen: contenido visible sin JavaScript (5 de 5 estaciones), revelado al desplazarse, ninguna imagen rota, solo logo y mascota, enlace en el menú y dos enlaces desde la portada.
- **Desbordamiento horizontal**: cero en 390 px en las 11 URL y en 1024, 1280 y 1440 px en la portada y About Us.
- **Validación del sitio**: sin problemas. 12 páginas, 10 URL en el sitemap.

## Lighthouse (mediana de 3 ejecuciones, 6 páginas)

Medido con el mismo método que la Fase 1.1. "Antes" es la versión de `1a0ec72`. "Ahora" es esta rama.

**Móvil**

| Página | Antes (P / A / BP / SEO) | Ahora (P / A / BP / SEO) | LCP ahora | CLS ahora |
|---|---|---|---|---|
| / | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 | 1,48 s | 0,000 |
| /lawn-mowing/ | 99 / 100 / 100 / 100 | 99 / 100 / 100 / 100 | 1,68 s | 0,000 |
| /project-showcases/… | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 | 1,43 s | 0,000 |
| /get-an-estimate/ | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 | 1,43 s | 0,002 |
| /privacy-policy/ | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 | 1,41 s | 0,000 |
| /about-us/ | no existía | 100 / 100 / 100 / 100 | 1,39 s | 0,000 |

**Escritorio**

| Página | Antes | Ahora | LCP ahora |
|---|---|---|---|
| / | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 | 0,46 s |
| /lawn-mowing/ | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 | 0,42 s |
| /project-showcases/… | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 | 0,39 s |
| /get-an-estimate/ | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 | 0,40 s |
| /privacy-policy/ | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 | 0,39 s |
| /about-us/ | no existía | 100 / 100 / 100 / 100 | 0,50 s |

Hallazgo durante la medición: la primera versión de About Us sacaba 95 en accesibilidad móvil por contraste insuficiente del eyebrow sobre el fondo verde. Se corrigió con el mismo color lima que usa la página de proyecto. Después: 100.

Las cifras son de laboratorio. No hay datos de campo (CrUX) para una página nueva, así que los objetivos de campo quedan **pendientes**.

## Comparación de salida

Comparado contra `1a0ec72`: 40 archivos iguales y 13 distintos. Los distintos son:
- 11 páginas con el enlace nuevo a About Us en el menú y en el pie.
- La portada, con la sección "Our story".
- `estilo.css`, con las clases nuevas.
- `sitemap.xml`, con la URL nueva.
- `about-us/index.html`, que es nueva.

No hay cambios en URL, textos, colores, tipografía ni en las integraciones (formulario, Jobber, teléfono, correo).

## Limitaciones

- Las fotos de la historia pesan 359 KB en total. Con ellas, About Us sigue en 100 en las cuatro categorías. El LCP móvil queda en 1,39 s (antes de las fotos, 1,42 s; la diferencia es ruido de medición). El LCP de escritorio sube de 0,39 s a 0,50 s, y las tres ejecuciones van de 0,39 s a 0,52 s; ambas cifras quedan registradas tal como salieron.
- En las capturas de página completa, la mascota de la sección de cierre aparece vacía porque tiene carga diferida y la captura no la alcanza. En navegador real carga al desplazarse, y la prueba de navegador confirma que no hay imágenes rotas.
- Las capturas y el benchmark se hicieron en un servidor local. No se verificó producción.
- La cuadrícula de valores tiene cinco tarjetas. Se centraron para evitar un hueco, pero el número es fijo según el brief.

## Qué no se hizo, a propósito

- No se publicó en producción.
- No se fusionó ningún PR.
- No se modificó CrewDay.
- No se inició la Fase 2.2.
- No se inventaron fotos, fechas ni testimonios.
