# Fase 1.1: consolidación técnica

Rama: `fase-1-website-2`. Producción: no se publicó nada. CrewDay: no se modificó.
Base de comparación: commit `42347e9` (Fase 1).

## 1. Resumen

| Bloque | Estado |
|---|---|
| Arquitectura modular del generador | Hecho. Salida idéntica a la base (verificado byte a byte). |
| Control de calidad automático | Hecho en local. El flujo de GitHub Actions todavía no se ha ejecutado en GitHub. |
| Correcciones pendientes (favicon, compartir, FAQs, GA4, generate_lead) | Hecho. Requiere aprobación de la imagen para compartir. |
| Protección (regresión visual, funcional, rendimiento) | Hecho. Ver resultados abajo. |
| Verificación en producción | No posible: el entorno no puede abrir `www.gallardolandscape.com`. |

## 2. Arquitectura

`build.py` pasó de 415 líneas a un punto de entrada de 20. La lógica vive en `sitio/`:

- `negocio.py`: datos del negocio en un solo lugar (teléfono, correo, dirección, horarios, enlaces, reseñas).
- `config.py`: ajustes técnicos y lectura de la medición GA4 desde el entorno.
- `componentes.py`, `plantilla.py`: piezas HTML y plantilla base (`<head>`, cabecera, pie, datos estructurados).
- `seo.py`: `sitemap.xml` y `robots.txt`.
- `salida.py`: escritura de `docs/` o `vista-previa/`.
- `paginas/`: contenido por tipo de página. `REGISTRO` decide el orden y las rutas.
- `recursos/estilo.css`: hoja de estilos compartida.

Cómo agregar una página: crear un módulo en `sitio/paginas/` que registre su ruta en `PAGINAS`, y añadirlo a `paginas/__init__.py`. El sitemap, los enlaces y las pruebas la toman sin más cambios.

Las URLs, el diseño y las integraciones (formulario de CrewDay, enlace de cliente de Jobber, teléfono y correo) no cambiaron.

Decisión pendiente: la dirección se centraliza como "[domicilio retirado en la Fase 3.3]" en `negocio.DIRECCION`. Las páginas legales siguen diciendo "[domicilio retirado en la Fase 3.3]", porque `DIRECCION_LEGAL` conserva el texto original. Así se respeta "no modificar documentos legales". Si quieres que las páginas legales también digan "Road", hace falta una revisión legal.

## 3. Correcciones

- **Favicon.** `/favicon.ico` es ahora un ICO real con tamaños de 16, 32 y 48 px, generado desde `fotos/favicon.png`. Antes era un PNG de 48 px con extensión `.ico`. Se añadió `<link rel="icon" href="/favicon.ico" sizes="any">`.
- **Compartir en redes.** Todas las páginas llevan `og:site_name`, `og:locale`, `og:image` (URL absoluta, 1200×630 y texto alternativo), `twitter:card` `summary_large_image`, y `twitter:title`, `description` e `image`. La imagen `img/compartir.png` la generé con colores y tipografía del sitio (Poppins) y la mascota existente. **Requiere tu aprobación de diseño.**
- **FAQs.** La lista completa de ciudades queda solo en la FAQ de zonas de servicio de la home. La FAQ de cortes de césped dejó de repetir la lista de ciudades. El teléfono de la FAQ de contacto sale de `negocio.TEL_TXT`, no está escrito a mano.
- **GA4 preparado sin ID.** El ID se lee de la variable de entorno `GA4_MEASUREMENT_ID` y debe tener formato `G-XXXXXXXXXX`; si el formato es incorrecto, el build falla. Sin variable, el HTML no carga gtag (verificado). **No se inventó ningún identificador.** Antes de activarla hay que decidir el consentimiento de cookies y actualizar la política de privacidad, que no se modificó.
- **generate_lead.** Ahora se acepta un mensaje solo si cumple las tres condiciones: origen `https://gallardo-crewday.netlify.app`, procedencia de la ventana del iframe, y `enviada === true` (booleano estricto). Se emite una sola vez y la redirección a `/thank-you/` ocurre una sola vez, aunque el callback de gtag y el respaldo de un segundo se disparen juntos. El texto `location.href="/thank-you/"` se conserva para que la vista local lo reescriba.

## 4. Control de calidad automático

- `pruebas/validar.py` (solo biblioteca estándar). Revisa las 11 páginas generadas: enlaces internos y recursos, `canonical`, sitemap (y que no incluya páginas no indexables), JSON-LD, títulos duplicados, un solo H1, `alt` en imágenes, favicon, imagen de compartir de 1200×630, y que no haya un ID de GA4 escrito en el HTML.
  - Prueba negativa: con enlaces rotos, H1 duplicados, títulos repetidos e imagen faltante, el validador reporta los cuatro problemas y sale con código 1.
- `pruebas/navegador/funcional.mjs` (Chrome real, 13 pruebas). Cubre el teléfono, la FAQ, la ausencia de gtag sin ID, `click_to_call`, y el mensaje de la forma: origen incorrecto, ventana incorrecta, `enviada` no booleano, altura válida, otro tipo de mensaje, envío repetido (una emisión, una redirección) y el callback de gtag.
  - Prueba negativa: contra la versión anterior falla donde corresponde (acepta un mensaje de otra ventana y redirige).
- `.github/workflows/validacion.yml`: solo se ejecuta en `pull_request`. Genera el sitio, comprueba que `docs/` coincida con el build (si no, falla), ejecuta el validador y las pruebas funcionales. No tiene pasos de publicación ni despliegue de Pages.
  - No se ha ejecutado en GitHub. Para verlo funcionar hay que abrir un pull request. Supone que `/usr/bin/google-chrome` existe en `ubuntu-latest`, lo cual es habitual pero no verificado aquí.

## 5. Pruebas de regresión

- **Visual.** 20 capturas (10 páginas × 390 y 1440 px) comparadas píxel a píxel con la base de Fase 1: **todas idénticas**. Esto es esperable: las FAQs cambiadas están en `<details>` cerrados y no aparecen en las capturas. Su contenido se verificó en el HTML.
- **Funcional.** 13 de 13 correctas (ver sección 4).
- **Validación estructural.** Sin problemas.

## 6. Rendimiento (Lighthouse 12, Chrome, mediana de 3 ejecuciones)

Móvil. LCP y FCP en segundos; TBT en ms.

| Página | Perf base → nueva | Acc base → nueva | LCP base → nueva | TBT |
|---|---|---|---|---|
| Inicio | 100 → 100 | 100 → 100 | 1.46 → 1.50 | 0 → 0 |
| Cortes de césped | 99 → 99 | 100 → 100 | 1.66 → 1.67 | 0 → 0 |
| Proyecto | 100 → 100 | 98 → 100 | 1.48 → 1.45 | 0 → 0 |
| Estimado | 100 → 100 | 100 → 100 | 1.39 → 1.41 | 0 → 0 |
| Privacidad | 100 → 100 | 100 → 100 | 1.44 → 1.40 | 0 → 0 |

Escritorio: todas las páginas quedan en 100 en rendimiento, accesibilidad, mejores prácticas y SEO, con LCP entre 0.39 y 0.46 s. Sin cambios frente a la base.

Las diferencias móviles son de ±0.05 s, dentro del ruido de medición. La accesibilidad de la página de proyecto pasa de 98 a 100. No toqué su contenido, así que no la atribuyo a un cambio concreto.

Limitación: el entorno no puede cargar `fonts.gstatic.com` ni el iframe de CrewDay. Ambas mediciones tienen el mismo bloqueo, así que son comparables entre sí, pero no representan la carga real. Tampoco hay datos de campo (CrUX): los valores son de laboratorio.

## 7. Pendiente y no verificado

| Punto | Motivo |
|---|---|
| Producción (`www.gallardolandscape.com`) | El entorno no puede abrir el dominio. No se probó nada en vivo. |
| Flujo de GitHub Actions | Solo se puede ejecutar en GitHub, al abrir un pull request. |
| GA4 activo | Falta el ID. Además hay que decidir consentimiento y política de privacidad. |
| Search Console y sitemap enviado | Requiere acceso a la cuenta. |
| Formulario real de CrewDay | Bloqueado en el entorno. Solo se probaron mensajes simulados. |
| Página de GitHub Pages | No pude confirmar qué rama o carpeta publica. |
| Imagen de compartir | Requiere aprobación de diseño. Ocupa 250 KB; solo la descargan los rastreadores sociales, no las visitas. |
| Correo de contacto | En `negocio.py` aparece `gallardoserviceL@gmail.com` (con L mayúscula). Confirma que es el correo correcto. Gmail no distingue mayúsculas, así que funciona. |

## 8. Archivos cambiados

- Nuevos: `sitio/` (módulos listados en la sección 2), `pruebas/validar.py`, `pruebas/navegador/funcional.mjs`, `.github/workflows/validacion.yml`, `FASE-1.1-REPORTE.md`, `fotos/favicon.ico`, `fotos/compartir.png`.
- Modificados: `build.py` (punto de entrada), `.gitignore`, `docs/` (solo `<head>` y FAQs, según el diff verificado).
- Sin cambios: `SEO-RULES.md` (idéntico al original), `CLAUDE.md`, textos legales, CrewDay.

## 9. Próximo paso sugerido

Antes de Fase 2 conviene decidir tres cosas: aprobar la imagen para compartir, confirmar si las páginas legales pasan a "Road", y facilitar el ID de GA4 cuando quieras medición. Después, abrir un pull request para ver el flujo de GitHub Actions. Mientras tanto, no se publica nada en producción.
