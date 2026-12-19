# Auditoría final de Fase 1.1

Rama: `fase-1-website-2`. Pull request #1 abierto, **sin fusionar**. **Sin publicar en producción.** CrewDay: **sin cambios**. Fase 2: **no iniciada**.

Convención de este documento: cada afirmación indica si se verificó en **local** (en esta sesión, contra el build generado), en **GitHub** (flujo de Actions) o en **producción** (no verificado: el entorno no puede abrir `www.gallardolandscape.com`).

## 0. Cambios hechos en esta auditoría

- **Dirección legal.** Se eliminó la excepción `DIRECCION_LEGAL`. Las páginas de privacidad y términos usan ahora `[domicilio retirado en la Fase 3.3]`. Verificado en local: comparado carácter a carácter con la versión anterior, la única diferencia fue la abreviatura del tipo de vía (dato retirado en la Fase 3.3). No se tocó ninguna otra cláusula.
- **Regeneración de capturas.** Las 20 capturas se volvieron a tomar. Solo cambian las dos páginas legales, en la línea de la dirección.
- **Este documento.**

Nada más se modificó.

## 1. Revisión visual

Archivos revisados (en la carpeta de revisión, fuera del repositorio):

- `imagen_open_graph_1200x630.png`: imagen para compartir. Se generó con colores y tipografía del sitio y la mascota existente. **Requiere aprobación de diseño.**
- `portada_escritorio_completa.png` y `portada_movil_completa.png`: capturas completas de la portada (1440 y 390 px). Local.
- `servicios_escritorio.png`: las cuatro páginas de servicio con su mascota (landscaping, lawn mowing, property cleanup, fence solutions). Local.
- `comparativa_portada_movil.png`: antes y después de la portada móvil. **Son idénticas**, porque la última fase no cambió nada visible en la portada. Local.
- `comparativa_legal_direccion.png`: antes y después de la dirección en privacidad. Local.
- `favicon_actualizado.png`: ICO de 16, 32 y 48 px y el icono de 180 px. Local.

Identidad visual: colores, tipografía, logotipo, mascotas y perro de portada se conservan. Verificado en local con comparativa píxel a píxel en 20 capturas.

Observaciones visuales para decidir (no cambiadas):

- En las cuatro páginas de servicio aparece el texto "Rated 4.9 out of 5 from 67 reviews on Google" y tres reseñas con nombres de clientes. Ver sección 7.
- Las páginas de servicio tienen un bloque "Before / After" en gráfica. Es contenido del cliente, no verificado aquí.

## 2. Arquitectura y escalabilidad

### 2.1 Estructura actual

```
build.py                    punto de entrada (20 líneas): genera docs/ o vista-previa/
sitio/
  config.py                 rutas, carpeta de imágenes, ID de GA4 (desde variable de entorno)
  negocio.py                datos de la empresa: teléfono, correo, dirección, horarios, enlaces, reseñas
  componentes.py            piezas HTML compartidas: iconos, reseñas, FAQs, CTA, mascotas, hero, beneficios
  plantilla.py              plantilla base: <head>, metadatos, cabecera, pie, JSON-LD, GA4 opcional
  seo.py                    sitemap.xml y robots.txt
  salida.py                 escribe docs/ o vista-previa/ (copia imágenes, CSS, favicon)
  recursos/estilo.css       hoja de estilos única
  paginas/
    __init__.py             REGISTRO: orden y rutas de todas las páginas
    inicio.py               portada "/"
    servicios.py            /landscaping, /lawn-mowing, /property-cleanup, /fence-solution
    proyectos.py            /project-showcases/...
    sistema.py              /get-an-estimate (formulario), /thank-you, 404
    legal.py                /privacy-policy, /terms-and-conditions
fotos/                      imágenes fuente (copiadas a docs/img/)
pruebas/
  validar.py                validación estructural (solo biblioteca estándar)
  navegador/                pruebas en Chrome: funcional.mjs, capturas.mjs, servidor.mjs
.github/workflows/validacion.yml   validación en cada pull request
docs/                       salida publicada (generada; no se edita a mano)
```

### 2.2 Responsabilidad de cada módulo

- `build.py`: solo llama a `escribir_sitio`. No contiene contenido.
- `config.py`: ajustes técnicos. La medición GA4 se lee de `GA4_MEASUREMENT_ID` y se valida; no hay ningún ID en el código.
- `negocio.py`: **fuente única de datos de la empresa.** Teléfono, correo, dirección, horarios, enlaces del formulario y del cliente, reseñas. Limitación: la calificación "4.9 / 67" no sale de aquí en su totalidad (ver 2.6).
- `componentes.py`: piezas que se repiten en varias páginas (FAQs, CTA, reseñas, hero, mascotas, beneficios). Aquí se centralizan los componentes compartidos.
- `plantilla.py`: `<head>`, metaetiquetas (título, descripción, canonical, robots, Open Graph, Twitter), cabecera, pie, JSON-LD de la portada, y el snippet de GA4 si hay ID.
- `seo.py`: sitemap y robots.txt desde el registro de páginas.
- `salida.py`: escritura de la salida y copia de recursos.
- `paginas/`: **contenido de cada página**, escrito a mano como texto dentro de Python.

### 2.3 Dónde están los elementos transversales

- **Colores, tipografía, espaciados y botones:** `sitio/recursos/estilo.css`. Tipografía declarada en `plantilla.py` (Inter y Poppins desde Google Fonts).
- **Información empresarial:** `sitio/negocio.py`. Teléfono, correo y dirección se usan en cabecera, pie, JSON-LD, páginas legales y textos.
- **Metadatos SEO por página:** la tupla de cada página en `paginas/*.py` aporta título y descripción; `plantilla.py` los convierte en etiquetas. Canonical y robots se calculan a partir de la ruta.
- **Sitemap:** `seo.sitemap_xml`, generado en cada build a partir de las claves de `REGISTRO`, excluyendo `/thank-you`. No incluye `lastmod`.

### 2.4 Cómo se agregan elementos (estado actual)

| Elemento | Cómo se hace hoy | Esfuerzo |
|---|---|---|
| Nuevo servicio | Nueva función o bloque en `paginas/servicios.py` con `hero`, `beneficios`, `faqs`, `cta`. Registrar la ruta en `PAGINAS`. Agregar la imagen de mascota y sus variantes. | Medio: escribir la página completa en Python. |
| Nueva ciudad | No hay mecanismo. Hay que crear otra página a mano, con su contenido propio. Las listas de ciudades están escritas en textos de FAQs. | Alto por página, y arriesga contenido duplicado. |
| Nuevo proyecto | Nuevo módulo similar a `proyectos.py`, con sus imágenes y su texto. Se agrega a `REGISTRO` por módulo. | Medio. |
| Artículo educativo | **No existe un sistema.** Habría que crear una página Python por artículo, sin índice ni fecha de publicación. | Alto. |

Conclusión sobre el estado: hoy el sitio se escribe **página por página en código**. El generador es estático y rápido, pero el contenido no es un dato.

### 2.5 ¿Puede crecer a 100, 500 o 1,000 páginas sin programar cada una?

**Respuesta honesta: no en su forma actual.**

- **Generación técnica:** sí. El generador escribe páginas en un bucle; no hay un límite práctico a unos cientos de páginas. El sitemap admite hasta 50,000 URLs. Esto no está medido con 1,000 páginas; la estimación se basa en que el build es estático.
- **Contenido:** no. Cada página exige un texto redactado en Python. Para 100 páginas locales, 500 o 1,000, eso implica programar cada página, o producir fragmentos de código.
- **Calidad:** no hay control de contenido duplicado ni de contenido delgado (thin content). Las páginas locales generadas por plantilla sin texto propio son exactamente lo que SEO-RULES.md prohíbe.

Lo que hace falta para escalar sin programar cada página:

1. **Contenido como datos:** archivos por página (YAML o Markdown con front matter) para título, descripción, H1, secciones, FAQs e imágenes.
2. **Plantillas por tipo:** plantilla de servicio, de ciudad, de proyecto y de artículo, que consuman esos datos.
3. **Validación de esquema:** cada archivo debe cumplir un esquema antes del build. Hoy no existe.
4. **Control de duplicados:** comparación de textos entre páginas para detectar contenido repetido y listas de ciudades.
5. **Sitemap con `lastmod`:** a partir del historial o de la fecha del archivo fuente.
6. **Pipeline de imágenes:** las variantes 360/480/640 se generan a mano hoy.

Esto es trabajo de diseño que no está hecho. Se presenta para aprobación antes de implementarlo, como pediste.

### 2.6 Limitaciones para CrewDay y generación automatizada de contenido

- **Formulario como iframe con origen fijo.** La URL de la forma y el origen del mensaje están escritos en `negocio.py` y en la página de estimado. Si CrewDay cambia de dominio, hay que cambiar el sitio. El formulario no tiene un contrato versionado.
- **Sin API de lectura.** El sitio no obtiene datos de CrewDay (servicios activos, zonas, precios, disponibilidad). Todo lo publicado se escribe a mano.
- **Sin flujo de aprobación para contenido generado.** Una generación automática de páginas necesitaría una etapa de revisión humana antes de entrar a `REGISTRO`. Hoy no existe.
- **Reseñas y calificación en texto fijo.** La calificación "4.9" y "67 reseñas" está escrita como texto en `componentes.py` (en el encabezado de reseñas y en el chip del hero), no en `negocio.CALIFICACION`. Cambiar la calificación requiere editar varios lugares. Es deuda técnica y un riesgo de consistencia.
- **Los datos de la empresa se usan en varios lugares a la vez.** Teléfono y dirección aparecen en textos de FAQs y en el JSON-LD. Ya están centralizados, pero no todos los textos usan la variable.
- **Sin registro de leads en el sitio.** El evento `generate_lead` depende de GA4, que todavía no está instalado. No hay trazabilidad de origen de la solicitud.

## 3. Control de calidad automático

### 3.1 Las 13 pruebas funcionales (`pruebas/navegador/funcional.mjs`)

Se ejecutan en Chrome real contra `docs/` servido en localhost. Bloquean la publicación si fallan (en el flujo de GitHub).

| # | Prueba | Qué verifica |
|---|---|---|
| 1 | Teléfono de cabecera | El enlace `tel:` apunta a `+14847536742`. |
| 2 | FAQ de contacto | El texto de la FAQ muestra el teléfono desde la configuración. |
| 3 | Sin GA4 configurado | La página no carga ningún script de `googletagmanager`. |
| 4 | Clic en teléfono | Se envía exactamente un evento `click_to_call` (con gtag de prueba). |
| 5 | Origen incorrecto | Un mensaje de otro origen no emite `generate_lead` ni redirige. |
| 6 | Ventana incorrecta | Un mensaje del origen correcto pero desde otra ventana no emite el evento. |
| 7 | `enviada` no booleano | `enviada: "true"` (texto) no emite el evento. |
| 8 | Altura válida | Un valor de altura numérico aplica el tamaño al iframe (720 px para 700). |
| 9 | Mensaje de otro tipo | Un mensaje con `crewday` distinto de `solicitud` no emite. |
| 10 | Envío repetido | Dos envíos válidos seguidos emiten `generate_lead` una sola vez. |
| 11 | Redirección única | Dos envíos válidos seguidos redirigen a gracias una sola vez. |
| 12 | Callback de gtag | Con el callback de gtag, el evento se emite una vez. |
| 13 | Redirección única con callback | Con el callback de gtag, la redirección ocurre una sola vez. |

Resultado: **13 de 13 correctas en local.** Contra la versión anterior del sitio, las pruebas 6 y 7 fallan (la versión anterior aceptaba mensajes desde otra ventana y redirigía), lo que confirma que las pruebas detectan el problema que corrigen.

Limitación: los mensajes del formulario son **simulados** en la página. No se envió ninguna solicitud real, de acuerdo con SEO-RULES.md. El formulario real de CrewDay no se pudo cargar en este entorno.

### 3.2 Estado de cada control

Leyenda: **Automatizado y bloquea** = el flujo de GitHub falla si el control falla. **Parcial** = se comprueba una parte. **Manual** = se hace a mano. **No existe** = no se comprueba.

| Control | Estado | Dónde | Bloquea publicación |
|---|---|---|---|
| Enlaces rotos | Automatizado (solo enlaces internos) | `validar.py` | Sí |
| Títulos SEO duplicados | Automatizado | `validar.py` | Sí |
| Metadescripciones faltantes | Automatizado (presencia; no longitud ni duplicados) | `validar.py` | Sí |
| Encabezados H1 | Automatizado (exactamente uno por página) | `validar.py` | Sí |
| Canonical URLs | Automatizado (absoluta y coherente; sin canonical en gracias y 404) | `validar.py` | Sí |
| Sitemap XML | Parcial (URLs existen, indexables incluidas, no incluye no indexables; no valida esquema XSD ni `lastmod`) | `validar.py` | Sí |
| Robots.txt | Parcial (declara el sitemap; no revisa reglas `Disallow`) | `validar.py` | Sí |
| JSON-LD | Parcial (sintaxis JSON válida; no valida el esquema schema.org) | `validar.py` | Sí |
| Imágenes faltantes | Automatizado (archivo inexistente) | `validar.py` | Sí |
| Atributos ALT | Parcial (presencia; no calidad del texto) | `validar.py` | Sí |
| Desbordamiento horizontal | **No automatizado en CI.** Medido a mano hoy en 11 URLs a 390 px: 0 px de desborde en todas. | Manual | No existe en CI |
| Navegación móvil | **No automatizado.** Medido a mano: el botón existe y `aria-expanded` es `false` en las 11 URLs. No se prueba abrir el menú. | Manual | No existe en CI |
| Formularios | Parcial (mensajes simulados; no se prueba el formulario real) | `funcional.mjs` | Sí (las pruebas simuladas) |
| Regresiones de rendimiento | **Manual.** Lighthouse con mediana de 3 ejecuciones, fuera de CI. | Manual | No |
| Integridad del build | Automatizado (`docs/` debe coincidir con el build; el validador corre sobre el resultado) | CI | Sí |

Resumen: **ninguna comprobación produce solo advertencias.** Todo lo automatizado bloquea. Esto es estricto y correcto para errores de estructura, pero no hay un nivel de advertencia para calidad (por ejemplo, un texto de ALT pobre o un presupuesto de rendimiento).

Lo que falta para cerrar el control de calidad (propuesta, no implementada):

1. Desbordamiento horizontal y apertura del menú en `funcional.mjs` (bloquea).
2. Presupuesto de Lighthouse en CI con advertencia, y con bloqueo para caídas grandes.
3. Verificación de JSON-LD contra campos obligatorios (advertencia).
4. Verificación de ALT vacío solo en imágenes decorativas (advertencia).
5. Verificación de la respuesta HTTP 200 y de `X-Robots-Tag` en producción (solo después de publicar, con autorización).

## 4. Decisiones empresariales

| Decisión | Estado |
|---|---|
| Conservar `gallardoserviceL@gmail.com` | Cumplido. Sigue en `negocio.CORREO`. Se conserva la L mayúscula; Gmail no distingue mayúsculas. |
| Dirección estándar `[domicilio retirado en la Fase 3.3]` | Cumplido en todo el sitio, incluidas páginas legales (solo cambió "Rd" → "Road"). Verificado en local. |
| Páginas legales: solo "Rd" → "Road" | Cumplido. Verificado carácter a carácter. |
| Colores, logotipo y mascotas | Cumplido. Comparativa en local sin cambios visuales. |
| No inventar estadísticas, reseñas, certificaciones ni datos | **No cumplido del todo.** Ver sección 7: la calificación, la cantidad de reseñas, nombres de reseñas y horarios provienen del sitio original y no están verificados. No los he inventado, pero tampoco los he verificado. |

## 5. Auditoría SEO final (SEO-RULES.md)

Cada fila indica dónde se comprobó. "Producción" = no verificado.

| Requisito | Estado | Evidencia | Riesgo | Acción pendiente |
|---|---|---|---|---|
| Intención y título/descripción específicos por página | Cumple en local | Títulos y descripciones únicos (validador). | Bajo | Ninguna. |
| H1 claro y uno por página | Cumple en local | Validador: un H1 en 11 páginas. | Bajo | Ninguna. |
| Evitar listas de ciudades repetidas | Parcial | Lista completa solo en la portada; lawn mowing reducida. Las páginas de servicio siguen mencionando ciudades en el H1 y el texto. | Medio | Revisar textos al crear páginas locales. |
| Páginas locales solo con cobertura confirmada y contenido propio | **No cumple del todo** | Las áreas de servicio (Chester County, New Castle County, Oxford, Kennett Square, etc.) las declara el dueño, pero no hay confirmación documentada. | Alto para Fase 4 | Confirmar cobertura por escrito antes de páginas locales. |
| No inventar reseñas, cifras ni precios | **No cumple verificado** | "4.9 de 67 reseñas", nombres y textos de reseñas, horarios. Origen: sitio original. No verificados en local ni en producción. | **Alto** (bloqueante de publicación) | Verificar con la fuente (Google Business Profile) o retirar. Decisión del dueño. |
| Conservar contenido y enlaces en HTML rastreable | Cumple en local | Contenido en HTML; sin contenido solo por JavaScript. | Bajo | Ninguna. |
| Etiquetas descriptivas, formulario con etiquetas | Parcial | Formulario en iframe; etiqueta `title="Estimate request form"`. El formulario real está en CrewDay. | Medio | Verificar el formulario real en producción. |
| Identidad coherente (datos estructurados) | Cumple en local | JSON-LD con `@id` estable `https://www.gallardolandscape.com/#business`, teléfono, dirección y logotipo. | Bajo | Confirmar horarios y cobertura en el JSON-LD (no incluye horarios hoy). |
| Evitar puntuaciones de reseñas propias en el marcado | Cumple en marcado | No hay `aggregateRating` en JSON-LD. La cifra aparece como texto visible, no como dato estructurado. | Medio (texto visible sin verificar) | Ver fila de reseñas. |
| Canonical absoluta coherente y dominio preferido | Cumple en local | Validador: canonical igual a la URL final en 9 páginas indexables. Dominio `www`. | Bajo | Confirmar en producción. |
| Sitemap solo con URLs canónicas, indexables y 200 | Cumple en local; **producción no verificada** | 9 URLs; sin gracias ni 404. | Medio | Comprobar 200 en producción tras publicar. |
| robots.txt, meta robots, X-Robots-Tag en producción | Cumple en local; **producción no verificada** | `robots.txt` declara el sitemap; gracias y 404 con `noindex`. | Medio | Comprobar en producción. |
| Vistas de prueba privadas | Cumple | `vista-previa/` está en `.gitignore` y no se publica. | Bajo | Ninguna. |
| Formularios, teléfono y enlaces a clientes funcionan | Cumple en local (con mensajes simulados) | Pruebas 1, 2, 4 y 5-13. El enlace de cliente está en el pie, pero no se prueba. | Medio | Probar el formulario real sin enviar solicitudes en producción. |
| No alterar consentimientos, textos legales ni integraciones | Cumple, salvo el cambio pedido | Solo "Rd" → "Road" en legales. GA4 no activo. | Bajo | Revisión legal de la dirección si el dueño la pide. |
| Colores, tipografía, foco visible, teclado, contraste, movimiento reducido | Parcial | Lighthouse accesibilidad 98–100 en móvil (mediana de cinco páginas). Foco visible y movimiento reducido no probados. | Medio | Añadir prueba de teclado y `prefers-reduced-motion`. |
| Evitar desbordamiento horizontal | Cumple en local | 0 px en 11 URLs a 390 px (medición manual). | Bajo | Automatizar (ver 3.2). |
| Imágenes adaptables con dimensiones, WebP, ALT según función | Cumple en local | Mascotas con `alt=""` (decorativas), variantes `srcset`, `width` y `height`. | Bajo | Pipeline de imágenes (ver 2.5). |
| No usar carga diferida en la imagen principal | Cumple en local | El hero no tiene `loading="lazy"`; las imágenes de galería sí. | Bajo | Ninguna. |
| Scripts duplicados y dependencias pesadas | Cumple en local | Un solo script de eventos; sin frameworks. | Bajo | Ninguna. |
| Control de calidad (enlaces, canonical, títulos, datos estructurados) | Cumple en local y en GitHub | Validador y CI. | Bajo | Ver sección 3. |
| Lighthouse móvil: 90 rendimiento, 95 accesibilidad y buenas prácticas, 100 SEO | Cumple en local | Mediana de 3: rendimiento 99–100, accesibilidad 98–100, buenas prácticas 100, SEO 100. | Bajo | Medir en producción. |
| Campo (LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1) | **No verificado** | No hay datos de campo (CrUX). Laboratorio: LCP 1.4–1.7 s móvil; CLS 0. | Medio | Esperar datos reales tras publicar. INP no medido. |
| Mapa de redirecciones si hay migración | No aplica | No hay migración en esta fase. Las URLs se conservan. | Bajo | Ninguna. |

Distinción de pruebas:

- **Local:** validador, 13 pruebas funcionales, 20 capturas con comparativa, Lighthouse (servido localmente, no el dominio público), medición de desbordamiento.
- **GitHub:** flujo "Validación del sitio" en el pull request #1. Terminó en éxito en el commit `751ffec`. Con el commit que incluye el cambio legal, el flujo se ejecuta de nuevo al subirlo (ver sección 9).
- **Producción:** **ninguna verificación.** No se publicó. No hay comprobación de canonical, sitemap, robots, cabeceras ni indexación en el dominio público.

## 6. Preparación para las siguientes fases

Calificación de 1 a 10 sobre la preparación **arquitectónica**. No mide el trabajo editorial ni comercial.

| Fase | Calificación | Justificación (evidencia) |
|---|---|---|
| **2. Confianza, reputación y autoridad** | **4** | Hay un componente de reseñas reutilizable, pero la calificación y las reseñas son texto fijo sin fuente verificada (sección 2.6 y 7). No hay páginas de equipo, licencias, seguros, galería de trabajos verificados ni datos de reseñas en el modelo. Antes de ampliar la confianza hay que resolver la verificación de las reseñas. |
| **3. Servicios especializados y portafolio** | **5** | Las páginas de servicio comparten componentes (`hero`, `beneficios`, `faqs`, `cta`) y una plantilla de metadatos. Pero cada servicio se escribe a mano, no hay modelo de datos de servicio ni de proyecto, y solo existe una página de proyecto. Es viable con trabajo manual por servicio. |
| **4. Expansión territorial y SEO local** | **3** | No hay mecanismo de páginas por ciudad. Las áreas de servicio están en texto, no en datos. La cobertura no está confirmada por escrito (SEO-RULES.md lo exige). El riesgo de contenido delgado y duplicado es alto sin plantillas con datos y control de duplicados. |
| **5. Automatización, IA e integración con CrewDay** | **2** | No hay API de contenido, no hay flujo de aprobación, el formulario depende de un origen fijo sin contrato versionado, y no hay lectura de datos de CrewDay. Los eventos de conversión no están activos. Requiere diseño de integración y de contenido antes de construir. |

Justificación global: la base técnica (generador, validación, CI, pruebas) es sólida para lo que hay hoy. Lo que limita las fases 3 a 5 es el modelo de contenido, no el generador.

## 7. Hallazgos que bloquean o condicionan la publicación

1. **Reseñas y calificación sin verificar (alto).** El sitio muestra "4.9 de 67 reseñas en Google", y tres reseñas con nombres de clientes en todas las páginas de servicio. Están en `componentes.py` como texto fijo. `negocio.CALIFICACION` tiene `verificada: False`. Hay que confirmar la cifra y los textos contra Google Business Profile, o retirarlos. **Esta decisión es del dueño.** Un nombre de reseña ("Joe Dirt") parece genérico y también debe verificarse.
2. **Horarios sin verificar (medio).** "7:00 AM–6:30 PM" y horarios de sábado y domingo están en `negocio.HORAS`. Confirmar con el dueño.
3. **Cobertura sin confirmar (medio para fase 4).** Las áreas de servicio no están confirmadas por escrito.
4. **Producción no verificada (alto antes de publicar).** Canonical, sitemap, robots, cabeceras y 200 deben comprobarse tras publicar.
5. **Configuración de GitHub Pages no confirmada (medio).** El entorno no puede leer la configuración de Pages (la API responde 403). No se sabe con certeza qué rama o carpeta sirve el dominio. Las ejecuciones recientes de Pages son de `main`, no de esta rama.
6. **Imagen para compartir pendiente de aprobación (bajo).**
7. **Correo con L mayúscula (bajo).** Confirmar.

## 8. Deuda técnica

| Deuda | Impacto | Acción propuesta |
|---|---|---|
| Calificación "4.9" y "67" escritas como texto en varios lugares, no en `negocio.CALIFICACION` | Cambios inconsistentes | Centralizar en `negocio` y usar la variable en el encabezado y el chip. |
| Contenido de páginas escrito en código Python | No escala (sección 2.5) | Migrar contenido a archivos de datos con esquema. |
| `from ..negocio import *` y similares (importaciones con `*`) | Difícil saber de dónde viene cada nombre | Importaciones explícitas. Requiere refactor (presentar antes). |
| `seo.py` importa `RAIZ` sin usarlo | Ruido | Eliminar la importación. |
| `validar.py` no revisa calidad de ALT ni JSON-LD por esquema | Falsos negativos | Ver 3.2. |
| Sitemap sin `lastmod` | Menor señal de frescura | Añadir a partir de fechas de archivo fuente. |
| JS en línea en la plantilla (eventos GA4) y en la página de estimado | Difícil de probar fuera del HTML | Mover a archivo propio. Presentar antes. |
| Sin pipeline de imágenes | Variantes hechas a mano | Generar variantes con un script. |
| `__pycache__/` en la raíz del repositorio | Ruido local, no versionado | Ya está en `.gitignore`; eliminar carpeta local. |
| Las capturas de línea base (`/home/claude/regresion/`) están fuera del repositorio | Reproducibilidad | Guardar la línea base de regresión en un artefacto del flujo, o documentar cómo regenerarla. |

## 9. Estado de la rama y del pull request

- Rama `fase-1-website-2`, pull request #1 hacia `main`, **abierto y sin fusionar**.
- Commits de esta fase: `0d5d993` (refactor), `2b7c8b1` (correcciones y controles), `751ffec` (reporte), y el commit de esta auditoría (cambio legal y este documento).
- El flujo de GitHub se volverá a ejecutar con el commit nuevo. Su resultado se verificará después de subirlo.

## 10. Dependencias externas

| Dependencia | Responsable | Estado |
|---|---|---|
| Confirmación de reseñas, calificación y nombres | Dueño | Pendiente |
| Confirmación de horarios | Dueño | Pendiente |
| Confirmación de cobertura por ciudad | Dueño | Pendiente |
| Aprobación de la imagen para compartir | Dueño | Pendiente |
| Confirmación del correo `gallardoserviceL@gmail.com` | Dueño | Pendiente |
| ID de GA4 y decisión de consentimiento | Dueño y asesor legal | Pendiente |
| Acceso a Search Console y envío del sitemap | Dueño | Pendiente |
| Configuración de GitHub Pages (rama y carpeta) | Dueño o administrador del repositorio | No verificable desde aquí |
| Verificación del dominio y DNS | Dueño (Bluehost) | No verificable desde aquí |
| Formulario real de CrewDay (origen y contrato) | Equipo de CrewDay | Sin cambios; no tocado |
| Fuentes de Google (Inter y Poppins) | Google | Bloqueadas en el entorno de medición |
| Revisión legal de la dirección en privacidad y términos | Dueño o asesor legal | Recomendada |

## 11. Trabajo completado, pendiente y recomendación

**Completado en local:** arquitectura modular, correcciones de favicon, metadatos sociales, FAQs, GA4 preparado, validación del formulario, 13 pruebas funcionales, validador estructural, flujo de CI, regresión visual, Lighthouse, dirección estándar en legales.

**Pendiente:** confirmación de reseñas, horarios y cobertura; aprobación de la imagen; verificación de producción; pruebas de navegación móvil y desbordamiento en CI; diseño de contenido por datos.

**Recomendación:** avanzar a la fase 2 **solo después** de resolver la verificación de reseñas y calificación, porque la fase 2 es de confianza y ese es el contenido más sensible del sitio. La arquitectura actual es suficiente para la fase 2. Para las fases 4 y 5 hace falta rediseñar el modelo de contenido antes de construir, y eso requiere aprobación.

**Recomendaciones prioritarias:**

1. Verificar o retirar reseñas y calificación.
2. Confirmar horarios, cobertura y correo.
3. Aprobar la imagen para compartir.
4. Automatizar desbordamiento y menú móvil en CI.
5. Presentar el diseño de contenido por datos antes de la fase 4.
6. Confirmar la configuración de GitHub Pages antes de fusionar.

**Riesgos de publicación:** reseñas y calificación sin verificar; producción no verificada; horarios sin confirmar; GA4 inactivo (sin medición de conversiones).

No se publicó nada, no se fusionó el pull request, CrewDay no se tocó, y no se inició la fase 2.
