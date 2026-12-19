# Fase 2.3: Reputación, reseñas y reconocimientos

Rama: `fase-2-3-reputacion`, derivada de `main` (`4ac9562`, versión publicada).

Estado: **completada en la rama, lista para revisión. No publicada. No fusionada. CrewDay sin cambios. Fase 2.4 no iniciada.**

## Qué se hizo

- **Trusted by Our Community.** About Us tiene la versión completa: una tarjeta por plataforma (Google 4.9/5 con 79 reseñas, Thumbtack 4.6/5 con 199 reseñas, ambas verificadas el 18 de diciembre de 2026), el total "250+ Customer Reviews Across Google & Thumbtack" y el botón de Thumbtack. La portada tiene una versión compacta dentro de la sección de reseñas.
- **Total calculado automáticamente:** 79 + 199 = 278, redondeado hacia abajo a 250+. Las calificaciones no se promedian.
- **Botones:** solo aparece "Read Our Thumbtack Reviews", porque es el único destino confirmado. "Read Our Google Reviews" queda oculto hasta confirmar la URL del perfil de Google.
- **Awards & Recognition (actualizado el 2026-12-19):** los tres reconocimientos están verificados (según el propietario, con ChatGPT) y visibles: Thumbtack Top Pro 2025 y 2024 (perfil de Thumbtack, con enlace) y Nextdoor Neighborhood Fave 2025 (correo oficial de Nextdoor del 20 de noviembre de 2025). Se muestran con tarjetas tipográficas propias de Gallardo hasta tener las insignias oficiales.
- **Testimonios:** se conservan UK Guru y L S (Google) y se agrega Cindy M. (Thumbtack, 12 de junio de 2026, Lawn Mowing and Trimming) con el texto literal. Amber P. (Landscaping, 15 de julio de 2026) y John Watson (Fencing) quedan pendientes, sin texto y sin mostrarse. Las reseñas antiguas sin verificar siguen ocultas.
- **Distribución:**
  - Portada: tres reseñas destacadas, calificaciones por plataforma, total, reconocimientos y botón de Thumbtack. Se quitó la frase "Rated 4.9 out of 5 from 79 reviews on Google" de esa sección para no repetir la calificación, que ya aparece en el chip del encabezado y en las estadísticas.
  - About Us: reputación completa, reconocimientos y dos testimonios seleccionados (Cindy M. y L S).
  - Servicios: Lawn Mowing muestra sus tres testimonios relacionados. Landscaping, Fence Solutions y Property Cleanup ya no repiten las reseñas de aireación, porque no tienen reseñas propias verificadas; la sección no aparece. Cuando lleguen los textos de Amber P. y John Watson aparecerán en Landscaping y Fence Solutions.
- **Sin aggregateRating ni marcado Review** en el JSON-LD. No se prometen estrellas en Google.

## Pruebas

- Unitarias: **112 de 112 correctas** (repetidas el 2026-12-19 con los tres reconocimientos visibles) (87 anteriores, más 25 nuevas en `pruebas/test_reputacion.py`). Cubren total acumulado y umbral, calificaciones independientes, reconocimientos pendientes, testimonios sin verificar, enlaces solo con destino confirmado y en https, ausencia de datos privados y de aggregateRating, un testimonio por página como máximo, testimonios por servicio, validación de premios (pendiente público, imagen, duplicados, URL) y aviso de 60 días para Thumbtack.
- Se ajustaron tres pruebas anteriores: la frase "Rated 4.9…" de la portada (quitada a propósito), la lista de reseñas verificadas (ahora incluye a Cindy M.) y la prueba de plataforma desconocida (usaba "thumbtack", que ya existe).
- Validación del sitio: "Sin problemas".
- Navegador: **31 de 31 correctas**. Tres nuevas: tarjetas dentro de 390 px en móvil, botón de Thumbtack accesible con el teclado, reconocimientos visibles sin JavaScript. Sin desbordamiento horizontal en las 11 URL.

## Lighthouse (mediana de 3, base = main publicado)

| Página | Dispositivo | Base | Nueva | LCP base | LCP nueva | CLS |
|---|---|---|---|---|---|---|
| / | móvil | 100/100/100/100 | 100/100/100/100 | 1,47 s | 1,54 s | 0,000 |
| /about-us/ | móvil | 100/100/100/100 | 100/100/100/100 | 1,42 s | 1,42 s | 0,000 |
| /lawn-mowing/ | móvil | 99/100/100/100 | 99/100/100/100 | 1,69 s | 1,70 s | 0,000 |
| / | escritorio | 100/100/100/100 | 100/100/100/100 | 0,50 s | 0,50 s | 0,000 |
| /about-us/ | escritorio | 100/100/100/100 | 100/100/100/100 | 0,43 s | 0,43 s | 0,000 |

Medido antes del último ajuste visual (centrado del subtítulo y cuadrícula de dos reseñas), que solo cambia CSS. Son datos de laboratorio; no hay datos de campo.

## Pendientes e imágenes por verificar

1. **URL del perfil de Google** para mostrar "Read Our Google Reviews" (`destino.confirmado` sigue en `false`).
2. **Thumbtack Top Pro 2024:** verificado según el propietario (con ChatGPT) el 2026-12-19; ya visible.
3. **Insignias oficiales** de los tres reconocimientos: descargar de la página de widgets de Thumbtack y del kit de medios de Nextdoor. Los tres diseños personalizados del zip `gallardo-awards.zip` (2026-12-19) no se incorporaron: reproducen los logotipos de Thumbtack y Nextdoor y la marca ® en forma de insignia, y se confundirían con insignias oficiales. Tampoco se subieron al repositorio, que es público.
4. **Textos completos** de Amber P. (Landscaping) y John Watson (Fencing).
5. **Condiciones de uso de Thumbtack y Nextdoor:** confirmar que se permite mostrar las calificaciones, el texto de la reseña de Cindy M. y los nombres de los reconocimientos en el sitio propio. Se mencionan solo como texto, sin logotipos.
6. Instrucción anterior "No incorporar todavía cifras de Thumbtack": sustituida por este brief, que las proporciona y las pide.

## Capturas

En `/home/claude/fase23/capturas/` (no incluidas en el repositorio): `inicio__1440.png`, `inicio__390.png`, `about-us__1440.png`, `about-us__390.png` y el resto de páginas.

## Archivos

- Nuevos: `contenido/reconocimientos.json`, `sitio/reputacion.py`, `pruebas/test_reputacion.py`, `FASE-2.3-REPORTE.md`.
- Modificados: `contenido/resenas.json`, `contenido/paginas/about-us.json`, `contenido/servicios/*.json` (reseñas por servicio), `sitio/componentes.py`, `sitio/bloques.py`, `sitio/contenido.py`, `sitio/paginas/__init__.py`, `sitio/paginas/inicio.py`, `sitio/recursos/estilo.css`, `pruebas/test_contenido.py`, `pruebas/navegador/funcional.mjs`, `CONTENT-GUIDE.md`, `ARCHITECTURE.md`, y `docs/` regenerado.

## Actualización del 2026-12-19 (reconocimientos)

- Pruebas unitarias 112/112, navegador 31/31 (la primera corrida se interrumpió por procesos de Chrome que habían quedado abiertos; al repetir pasaron todas).
- Lighthouse (mediana de 3, base = main publicado): portada móvil 100/100/100/100, LCP 1,48 s → 1,53 s; escritorio 100/100/100/100, LCP 0,50 s → 0,50 s. About Us móvil 100/100/100/100, LCP 1,46 s → 1,39 s; escritorio 100/100/100/100, LCP 0,46 s → 0,43 s. CLS 0 en todos.

## Fuentes oficiales revisadas (2026-12-19)

- **Nextdoor:** el kit oficial de ganadores 2025 incluye un "Website Banner" para la web. No se pudo descargar desde esta sesión (el acceso de red a business.nextdoor.com está bloqueado aquí). Pendiente: que el propietario lo descargue y lo envíe; se integrará sin modificar, enlazado a la página de Nextdoor de Gallardo cuando se tenga su URL.
- **Thumbtack:** la insignia oficial está en la página de widgets de la cuenta del profesional (requiere iniciar sesión) o se pide a Thumbtack. Mientras tanto se mantienen las tarjetas con nombre y año, sin logotipos.
- Los tres reconocimientos verificados siguen visibles aunque falte la imagen oficial.
