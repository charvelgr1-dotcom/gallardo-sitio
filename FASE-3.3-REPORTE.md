# Fase 3.3: identidad digital, privacidad y SEO local

**Sitio:** www.gallardolandscape.com
**Rama:** `fase-3-3-identidad-seo-local`
**Pull request:** #5, en borrador y **sin fusionar**
**Fecha:** 19 de diciembre de 2026
**Estado:** lista para revisión. **No se publicó en producción.**

No se modificaron CrewDay, Jobber, el DNS, Google Business Profile ni ninguna otra plataforma externa. Tampoco cambiaron la integración de GA4, Cookie Preferences, el formulario de estimados, las URLs, las mascotas, los iconos ni la Fase 2.4.

> En este repositorio (que es público) no se escribe el domicilio en ninguna parte, ni siquiera en este reporte. Donde hace falta se dice "el domicilio retirado".

---

## 1. Diagnóstico inicial

### Privacidad

| Lugar | Antes |
|---|---|
| Pie de página (las 12 páginas generadas, incluida la 404) | Domicilio completo visible |
| JSON-LD de la portada | `PostalAddress` con calle, ciudad y código postal |
| Privacy Policy y Terms & Conditions | Domicilio en el bloque de contacto |
| `contenido/negocio.json` (repositorio público) | Campo `direccion` completo |
| Reportes antiguos (`FASE-1-REPORTE.md`, `FASE-1.1-REPORTE.md`, `AUDITORIA-FINAL-FASE-1.1.md`) | Domicilio citado textualmente |
| `pruebas/navegador/funcional.mjs` | Nombre de la calle dentro de una expresión regular |
| Imágenes (134 archivos en `docs/img`, `fotos` y `fotos-originales`) | **Ninguna con GPS.** Solo dos fotos originales tienen EXIF básico (orientación, resolución y fecha), sin ubicación |
| Archivos JSON públicos en `docs/` | No había |
| Coordenadas | No había en la salida |
| Historial de Git | El domicilio está en **9 commits** y en todas las ramas que salen de `main` |

### Plataformas externas (revisadas con el Chrome del propietario, sin modificar nada)

| Plataforma | Resultado |
|---|---|
| Google Business Profile | **No muestra dirección** (está configurado como negocio de área de servicio). Mismo teléfono y mismo dominio. Calificación 4.9 con **80** reseñas (el sitio dice 79) |
| Facebook | Página "Gallardo Fencing & Landscaping". Mismo teléfono, enlaza a gallardolandscape.com, la administra el propietario y **no muestra dirección** |
| Thumbtack | Perfil verificado en la Fase 2.3. La URL contiene la ciudad (Avondale), pero no hay dirección |
| **Nextdoor** | La página de negocio "Gallardo Landscaping" (mismo teléfono y dominio) **muestra públicamente el domicilio retirado y un correo personal**. También menciona el número de cuadrillas |
| Instagram | No se encontró un perfil verificable. Los perfiles con nombres parecidos son de otras empresas, en otros estados |

### Horarios

Los horarios autorizados coinciden **exactamente** con el sitio publicado y con Google Business Profile (lunes a jueves 7:00 AM a 6:30 PM; viernes 6:30 AM a 7:00 PM; sábado 8:00 AM a 1:00 PM; domingo cerrado).

Google indica que el horario de Nochebuena (jueves 24) y de Navidad (viernes 25) "podría variar", porque no hay un horario especial cargado.

### Rendimiento: causa real de cada hallazgo de PageSpeed (Fase 3.2.1, producción)

| Hallazgo | Causa comprobada |
|---|---|
| CLS móvil en Home (0.134), Lawn Mowing (0.136) y Property Cleanup (0.138) | La mascota del encabezado bajaba de posición cuando terminaban de cargar las fuentes de Google (Poppins e Inter con `display=swap`), porque cambia la altura del texto. PageSpeed atribuye el salto a la mascota y a los archivos `.woff2` de fonts.gstatic.com |
| Proporción incorrecta en Property Cleanup (Buenas prácticas 96) | La regla global `img{max-width:100%}` sin `height:auto`: la foto antes/después (930×563) se angostaba a 372 px pero conservaba los 563 px de alto del atributo, así que se veía estirada a lo alto |
| LCP móvil de Landscaping (2.7 s) y Fence Solutions (3.1 s) | El recurso LCP es la mascota del encabezado. La hoja de Google Fonts bloqueaba el primer dibujo unos **750 ms**, y la imagen no tenía prioridad alta |

---

## 2. Cambios realizados

### 3.3.1 Identidad y privacidad

- **`contenido/negocio.json`:**
  - Se eliminó el campo `direccion`.
  - Nuevo `area_servicio`: texto "Serving Chester County, PA & New Castle County, DE" y las dos zonas confirmadas.
  - Nuevo `privacidad`: `publicar_direccion: false` y `modelo: service_area_business`.
  - Nuevo `perfiles`: cada perfil externo con su evidencia, `verificado` y `en_schema`.
  - Los horarios quedan como confirmados (autorizados por el propietario y coinciden con Google). El domicilio queda marcado como "retirado".
- **`sitio/negocio.py`:** si `publicar_direccion` es `false` y `negocio.json` vuelve a tener `direccion` o `direccion_publica`, el build se detiene.
- **Pie de página:** la dirección se reemplazó por "Serving Chester County, PA & New Castle County, DE", con el mismo estilo que el resto del bloque de contacto.
- **Privacy Policy y Terms & Conditions:** el bloque de contacto conserva el nombre legal, el teléfono y el correo, y la dirección se cambió por la línea de área de servicio.
  - Las condiciones de SMS y Twilio, las obligaciones y el resto del texto legal **no cambiaron**.
  - La fecha de Terms pasó al 19 de diciembre de 2026, porque cambió su bloque de contacto.
- **Guardia de privacidad (`sitio/privacidad.py`):** el build genera primero en una carpeta temporal, la revisa y solo entonces reemplaza la salida. Si encuentra algo, no se escribe nada. Detecta:
  - direcciones postales de EE. UU. (número + calle + tipo de vía);
  - estado + código postal;
  - coordenadas en enlaces;
  - JSON-LD con `address`, `geo`, `hasMap` o `PostalAddress`;
  - la **huella** del domicilio retirado: tres resúmenes SHA-256 con sal de pares de palabras. El texto del domicilio no aparece en el código;
  - opcionalmente, la variable de entorno `GALLARDO_DOMICILIO_PRIVADO`, para una comprobación literal fuera del repositorio.
- **Repositorio:** el domicilio se tachó en los tres reportes antiguos y se quitó de la prueba de navegador. **El historial de Git no se reescribió** (ver sección 8).
- **Documentación:**
  - nueva regla permanente en `CLAUDE.md`;
  - secciones nuevas en `ARCHITECTURE.md` y `CONTENT-GUIDE.md`.

### 3.3.2 SEO local y datos estructurados (`sitio/esquema.py`)

- **Portada:**
  - `WebSite` (`#website`, con publisher → `#business`).
  - `HomeAndConstructionBusiness` con el identificador permanente `https://www.gallardolandscape.com/#business`. Incluye:
    - `name` y `legalName`, `url`, `telephone` y `email`;
    - `logo` (ImageObject de 600×228) e `image` (imagen para compartir y foto de trabajo);
    - `description`;
    - `areaServed`: los dos condados como `AdministrativeArea`, cada uno dentro de su estado;
    - `openingHoursSpecification`, generada desde `horarios`, agrupada por horario y sin el domingo (cerrado);
    - `sameAs`: Google Business Profile, Facebook y Thumbtack.
- **Cada servicio** (Lawn Mowing, Landscaping, Property Cleanup, Fence Solutions): `Service` con `@id` propio, `provider → #business`, `areaServed`, `description`, `url` e imagen representativa de la misma página.
- **About Us:** `AboutPage`, con `isPartOf → #website` y `about`/`mainEntity → #business`.
- **`BreadcrumbList`** en todas las páginas indexables, menos la portada.
- **Lo que se dejó fuera a propósito:** `address`, `geo`, `hasMap`, `aggregateRating`, `Review`, precios y ofertas. Nextdoor tampoco va en `sameAs`, porque muestra el domicilio, ni Instagram, porque no hay perfil verificado. No se inventaron ubicaciones, oficinas, sucursales, coordenadas, certificaciones ni zonas.

### 3.3.3 Rendimiento

| Cambio | Para qué |
|---|---|
| Inter (variable) y Poppins 600/700 servidas desde `/fuentes/`: los mismos archivos de Google Fonts (paquetes @fontsource, licencia OFL incluida), solo el subconjunto latino | Elimina la hoja de Google Fonts que bloqueaba unos 750 ms. Además, la visita ya no conecta con servidores de Google solo para cargar fuentes |
| Precarga de Inter y Poppins 700. Fuentes de respaldo con `size-adjust`, `ascent-override`, `descent-override` y `line-gap-override`, calculados con fontTools frente a Arial | El texto ocupa lo mismo antes y después de cargar la fuente, así que la mascota ya no se mueve |
| `fetchpriority="high"` en la mascota del encabezado | Es el recurso LCP en todas las páginas con encabezado |
| Variante de **400 px** de cada mascota del encabezado en `srcset` (generada desde el original de 640 px; mismo dibujo) | En el celular se muestra a 220 px, así que basta con 400 px. Ahorra entre 11 y 15 KB por imagen |
| `srcset`/`sizes` con variantes de **300 px** en la galería de cercas de Fence Solutions | En el celular esas fotos se ven a unos 110 px, pero se descargaban de 508 a 600 px. Bajan de 247 KB a 64 KB |
| `height:auto` solo en la imagen ancha (`imagen_ancha`), que hoy existe solo en Property Cleanup | La foto antes/después conserva su proporción y desaparece el aviso de Buenas prácticas |

Primero se probó `height:auto` para todas las imágenes, pero cambiaba la foto vertical del podador en Lawn Mowing (la recortaba y le cortaba la cabeza). Se revirtió para conservar el diseño publicado.

También se probó quitar la precarga de Inter, y el LCP empeoraba, así que se mantuvo.

---

## 3. Evidencia de eliminación del domicilio

| Revisión | Resultado |
|---|---|
| `sitio/privacidad.py` sobre toda la salida (`docs/`: HTML, XML, TXT y CSS) | **0 hallazgos** |
| La misma revisión sobre `vista-previa/` | **0 hallazgos** |
| La misma revisión sobre la salida anterior (`main`) | Encontraba el domicilio en las 12 páginas (pie, JSON-LD y páginas legales), sin falsos positivos |
| Búsqueda en todos los archivos rastreados por git (prueba `TestRepositorio`) | **0 archivos** con la huella del domicilio |
| `pruebas/validar.py` (también corre en GitHub Actions) | Revisa la privacidad en cada pull request |
| Prueba de bloqueo | Si se inyecta una dirección inventada en una página, el build lanza `ErrorPrivacidad` y **no escribe nada** |
| Imágenes | 134 archivos, ninguno con GPS |
| Enlaces que revelen el domicilio | Google Maps (`?cid=`) lleva a una ficha **sin** dirección. No hay enlaces a Nextdoor |
| Ocultamiento por CSS | No se usó: el dato ya no existe en el HTML ni en los datos |

Las comparaciones visuales con el domicilio tapado se entregan aparte (sección 7).

---

## 4. Datos estructurados antes y después

| Página | Antes | Después |
|---|---|---|
| Portada | `HomeAndConstructionBusiness` con `PostalAddress` (domicilio completo), `areaServed` como texto, sin horarios ni `sameAs` | `WebSite` + `HomeAndConstructionBusiness` (`#business`): sin dirección, con `areaServed` estructurado, `openingHoursSpecification`, `sameAs` verificado, logo e imágenes |
| Servicios (4) | Solo `BreadcrumbList` | `Service` (provider → `#business`) + `BreadcrumbList` |
| About Us | `AboutPage` + `BreadcrumbList` | Igual, más `isPartOf → #website` |
| Proyecto, estimado y páginas legales | `BreadcrumbList` | `BreadcrumbList` (sin cambios) |

**Validación:**
- Schema Markup Validator (validator.schema.org), con el código de la portada, Fence Solutions y About Us: **0 errores y 0 advertencias**. El validador une las entidades por su `@id` (AboutPage → WebSite → HomeAndConstructionBusiness).
- Las pruebas y el validador exigen además:
  - una sola definición de la empresa en todo el sitio;
  - `provider → #business` en cada `Service`;
  - ningún `aggregateRating`.

**Limitación por omitir la dirección:**
- La ficha de negocio local de Google (resultado enriquecido `LocalBusiness`) pide `address` como dato requerido. Sin dirección, el marcado sigue siendo válido para schema.org, pero **ese resultado enriquecido no es elegible** y la prueba de resultados enriquecidos de Google puede advertir que falta la dirección.
- El posicionamiento local de un negocio de área de servicio depende sobre todo de Google Business Profile, que ya está configurado sin dirección. El marcado sirve para que Google relacione el sitio con esa ficha (mismo nombre, teléfono, horarios y `sameAs`).

---

## 5. Perfiles sociales

| Perfil | Estado | En `sameAs` |
|---|---|---|
| Google Business Profile | Verificado (teléfono y dominio; administrado por el propietario; sin dirección) | Sí |
| Facebook | Verificado (teléfono y dominio; administrado por el propietario). Su nombre visible es "Gallardo Fencing & Landscaping" | Sí |
| Thumbtack | Verificado (Fase 2.3) | Sí |
| Nextdoor | Es nuestro (teléfono y dominio), pero **muestra el domicilio y un correo personal** | **No**, hasta que el propietario los oculte |
| Instagram | No encontrado | No |

Se descartaron empresas con nombres parecidos: otra "Gallardo Landscaping" en Wilmington, en Nextdoor; "Gallardos Group", de Illinois, en Thumbtack; y "Gallardo Landscape", de California, en BBB.

---

## 6. Rendimiento antes y después

### Antes: PageSpeed Insights en producción (Fase 3.2.1, 19 dic 2026)

| Página | Móvil: Rend. / BP | LCP móvil | CLS móvil | Escritorio |
|---|---|---|---|---|
| Home | 95 / 100 | 1.5 s | **0.134** | 100 |
| About Us | 100 / 100 | 1.5 s | 0.006 | 100 |
| Lawn Mowing | 94 / 100 | 2.1 s | **0.136** | 100 |
| Landscaping | 94 / 100 | **2.7 s** | 0.087 | 100 |
| Property Cleanup | 94 / **96** | 1.7 s | **0.138** | 100 |
| Fence Solutions | 91 / 100 | **3.1 s** | 0.094 | 100 |
| Get an Estimate | 99 / 100 | 1.6 s | 0.01 | 100 |

Rend. = Rendimiento; BP = Buenas prácticas.

### Después: Lighthouse 12 local (mediana de 3 corridas, simulación móvil y escritorio)

| Página | Móvil: Rend. / Acc. / BP / SEO | LCP móvil | CLS móvil | Escritorio: Rend. / Acc. / BP / SEO | LCP escritorio |
|---|---|---|---|---|---|
| Home | 98 / 100 / 100 / 100 | 2.33 s | **0** | 100 / 100 / 100 / 100 | 0.56 s |
| About Us | 99 / 100 / 100 / 100 | 1.95 s | **0** | 100 / 100 / 100 / 100 | 0.46 s |
| Lawn Mowing | 99 / 100 / 100 / 100 | 2.18 s | **0** | 100 / 100 / 100 / 100 | 0.54 s |
| Landscaping | 99 / 100 / 100 / 100 | **2.18 s** | **0** | 100 / 100 / 100 / 100 | 0.54 s |
| Property Cleanup | 99 / 100 / **100** / 100 | 2.03 s | **0** | 100 / 100 / 100 / 100 | 0.48 s |
| Fence Solutions | 97 / 100 / 100 / 100 | **2.33 a 2.64 s** (ver nota) | **0** | 100 / 100 / 100 / 100 | 0.55 s |
| Get an Estimate | 100 / 100 / 100 / 100 | 1.65 s | **0** | 100 / 100 / 100 / 100 | 0.40 s |

**Notas importantes:**

1. **Laboratorio, no datos reales.** Todavía no hay datos de campo (Search Console dice que no hay suficiente tráfico), así que **el INP no se puede medir aún**.
2. **Antes y después no salen del mismo entorno.** La red de este entorno bloquea Google Fonts, así que una medición local de la versión anterior es optimista: no descarga fuentes, no hay salto y no hay bloqueo. Por eso la referencia "antes" son los números reales de PageSpeed en producción.
   - Como control, la versión anterior medida localmente dio CLS 0 y Buenas prácticas 96 en Property Cleanup (por la proporción de la imagen), con LCP de 1.38 a 2.48 s.
   - La versión nueva descarga sus propias fuentes y aun así queda en CLS 0 y Buenas prácticas 100 en todas las páginas.
3. **Fence Solutions es bimodal en la simulación.** En 10 corridas sueltas sobre la versión final, 6 dieron entre 2.33 y 2.39 s y 4 entre 2.63 y 2.64 s (mediana 2.33 s). La serie oficial de 3 corridas dio una mediana de 2.64 s. Queda **en el límite** del objetivo de 2.5 s.
   - Lo que se probó: prioridad y variante de 400 px en la mascota, y fotos de la galería más livianas (−183 KB).
   - Lo que no se tocó: no se recomprimieron imágenes que ya estaban comprimidas con pérdida, para no bajar su calidad.
   - Se confirmará con PageSpeed en producción después de publicar.
4. **Objetivos:**
   - Rendimiento móvil ≥ 90: **cumple** (97 a 100).
   - Accesibilidad 100, Buenas prácticas 100 y SEO 100: **cumple** en las 14 mediciones.
   - CLS ≤ 0.1: **cumple** (0).
   - LCP ≤ 2.5 s: cumple en 6 de 7 páginas; Fence Solutions está en el límite.
   - INP: pendiente de datos reales.

---

## 7. Capturas en móvil (390 px) y escritorio (1440 px)

Se tomaron capturas de página completa antes y después de 8 páginas (Home, About Us, los 4 servicios, Get an Estimate y Privacy Policy), con las mismas fuentes en ambas versiones. Se entregan fuera del repositorio, con el domicilio tapado en las de "antes":

- `pie-escritorio.png` y `pie-movil.png`: la dirección cambia por la línea de área de servicio;
- `contacto-legal-movil.png`: el bloque de contacto de Privacy Policy;
- `property-cleanup-foto-movil.png`: la foto antes/después ya no se ve deformada;
- una hoja con todas las capturas "después".

**Resultado de la comparación píxel a píxel:**
- En escritorio, la única diferencia en las 8 páginas es la línea de dirección del pie (y el bloque de contacto en Privacy Policy).
- En móvil hay además diferencias mínimas de suavizado en la mascota (variante de 400 px del mismo dibujo) y en las fotos de la galería de cercas, más la foto de Property Cleanup, que ahora se ve con su proporción real.
- Privacy Policy en móvil crece 27 px, porque la línea de área de servicio ocupa dos renglones.
- El texto y las fuentes son idénticos.

---

## 8. Riesgos y limitaciones

1. **Historial de Git público.** El domicilio sigue en 9 commits antiguos y en todas las ramas que salen de `main`, y GitHub lo muestra a quien navegue el historial. No se reescribió, porque eso requiere tu autorización. Opciones:
   - **(a)** reescribir el historial con `git filter-repo` y hacer push forzado de todas las ramas. Cambia todos los identificadores de commit, deja inservibles los pull requests y clones anteriores, y las copias en caché de GitHub pueden tardar en desaparecer;
   - **(b)** hacer el repositorio privado. GitHub Pages desde un repositorio privado requiere un plan de pago de GitHub;
   - **(c)** aceptarlo. El domicilio ya es público en Nextdoor.
2. **Nextdoor sigue mostrando el domicilio y un correo personal.** Es la exposición más visible y está fuera del sitio. Solo el propietario puede ocultarlo, desde la página de negocio en Nextdoor.
3. **Twilio y SMS.** Ninguna norma obliga a publicar una dirección en el sitio:
   - CAN-SPAM exige una dirección postal válida en los **correos** comerciales, pero acepta un apartado de correos registrado en USPS o un buzón privado de una agencia comercial de correo.
   - El registro de marca de A2P 10DLC en Twilio pide la dirección del negocio **en el formulario de registro**, no en la página web. El sitio sí debe tener Privacy Policy y Terms con las condiciones de SMS, y las conserva.
   - Algunas guías recomiendan que los datos de contacto de las páginas legales coincidan con el registro. El teléfono y el correo siguen iguales. **Si la campaña de Twilio todavía está en revisión, conviene publicar después de que la aprueben.**
4. **Resultado enriquecido de negocio local.** Sin dirección no es elegible (sección 4).
5. **Fence Solutions** queda en el límite de LCP en laboratorio (sección 6).
6. **Variantes de imagen nuevas.** Se agregaron versiones más pequeñas de las mascotas del encabezado (400 px) y de las fotos de cercas (300 px). El dibujo y las fotos son los mismos; no se cambió ninguna mascota ni icono.

---

## 9. Resultados de las pruebas

| Prueba | Resultado |
|---|---|
| Build completo (`python3 build.py`) y vista previa (`python3 build.py vista`) | Correctos, 11 páginas más la 404 |
| Pruebas unitarias | **164 de 164** (incluye 24 nuevas en `test_privacidad.py`) |
| Pruebas de navegador (`funcional.mjs`) | **54 de 54** |
| Validación SEO y de enlaces (`validar.py`: enlaces, canonical, sitemap, títulos, H1, imágenes, `srcset`, precargas, JSON-LD, GA4) | **Sin problemas** |
| Revisión de privacidad de toda la salida | **0 hallazgos** |
| Schema Markup Validator | **0 errores y 0 advertencias** |
| Lighthouse móvil y escritorio (7 páginas, mediana de 3) | Ver sección 6 |
| Comparación visual antes y después | Ver sección 7 |
| GA4, Cookie Preferences, eventos y formulario de estimados | Byte por byte iguales a `main` |
| URLs y sitemap | Iguales (10 URLs) |
| GitHub Actions en el PR #5 | **Éxito** en `b4f0478` (2 de 2 intentos). Dos corridas intermedias (`064e964` y `a37730f`, que generan el mismo sitio) se cortaron por una caída de Chrome en el servidor de GitHub (`ProtocolError: Session with given id not found`), sin ninguna prueba fallida; las siguientes corridas pasaron completas |

---

## 10. Instrucciones de reversión

- **Antes de fusionar:** basta con cerrar el PR #5. Producción no cambia.
- **Si se fusiona y hay que volver atrás:** `git revert -m 1 <commit de fusión>` en `main` y push; GitHub Pages vuelve a publicar la versión anterior. Ojo: revertir **vuelve a publicar el domicilio**.
- **Para revertir solo el rendimiento y conservar la privacidad:** revertir los commits de la Fase 3.3.3 (fuentes, mascota de 400 px y galería de cercas). La privacidad y los datos estructurados están en el primer commit de la rama.

---

## 11. Decisiones pendientes del propietario

1. **Aprobar la vista previa** y autorizar la fusión y la publicación de la Fase 3.3.
2. **Twilio:** si la campaña de SMS sigue en revisión, ¿publicamos ya o después de la aprobación?
3. **Historial de Git:** ¿reescribirlo, hacer el repositorio privado o dejarlo como está?
4. **Nextdoor:** ocultar el domicilio y el correo personal en la página de negocio. Cuando esté hecho, se puede agregar a `sameAs`.
5. **Dirección postal para correos de marketing (CAN-SPAM):** si se envían, usar un apartado de correos o un buzón privado registrado, nunca el domicilio.
6. **Horario de fiestas** en Google Business Profile (24 y 25 de diciembre).
7. **Instagram:** si existe una cuenta oficial, compartir el enlace para verificarla.
8. **Reseñas de Google:** el perfil muestra 80 y el sitio dice 79. Actualizar la cifra verificada en una fase de contenido, porque está fuera del alcance de esta fase.
