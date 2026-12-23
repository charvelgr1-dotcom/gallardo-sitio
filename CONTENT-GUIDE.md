# Guía de contenido

Cómo agregar o cambiar servicios, ciudades, proyectos, artículos y reseñas **sin escribir Python**. Solo se editan archivos JSON dentro de `contenido/` y se corre el generador.

## Antes de empezar

1. Copia un archivo existente de la misma carpeta y cámbialo. Es más seguro que escribirlo desde cero.
2. Usa un editor que valide JSON (VS Code lo hace). Una coma de más rompe el build.
3. Después de cambiar algo, corre:
   ```
   python3 build.py            # genera docs/ (lo que se publica)
   python3 build.py vista      # genera vista-previa/ (para revisar en local, sin publicar)
   python3 pruebas/validar.py docs
   ```
4. Si el build termina con `ERROR:`, no se escribió nada. Corrige el archivo que indica el mensaje y repite.
5. Los `AVISO:` no bloquean, pero indican datos pendientes o contenido débil.

## Campos comunes de todo registro

```json
{
  "id": "srv-ejemplo",
  "tipo": "servicio",
  "slug": "ejemplo",
  "estado": "published",
  "indexable": true,
  "fecha_modificacion": "2026-12-18",
  "orden": 5,
  "seo": {
    "title": "Título de la página | Gallardo Landscaping LLC",
    "description": "Descripción de 150 a 160 caracteres aproximadamente."
  },
  "secciones": []
}
```

| Campo | Qué es | Reglas |
|---|---|---|
| `id` | Identificador estable | Único en todo el contenido. No se reutiliza aunque se borre la página. |
| `tipo` | Tipo de registro | `servicio`, `proyecto`, `ciudad` o `articulo`. Debe coincidir con la carpeta. |
| `slug` | Parte final de la URL | Solo minúsculas, números y guiones. Único dentro del tipo. **No cambiar** en una página publicada: rompe enlaces. |
| `estado` | Publicación | Ver tabla de estados abajo. |
| `indexable` | ¿Lo puede indexar Google? | `true` o `false`. Solo `true` entra al sitemap. |
| `fecha_modificacion` | Última modificación real | Formato `AAAA-MM-DD`. Actualízala cuando cambies el contenido. |
| `orden` | Posición en listados | Número. Menor aparece primero. |
| `seo.title` | Título de la pestaña y de Google | Debe ser único en el sitio. |
| `seo.description` | Descripción para Google | Debe ser única en el sitio. |
| `secciones` | Bloques de la página | Ver catálogo de secciones abajo. |

### Estados

| Estado | Qué pasa |
|---|---|
| `draft` | Borrador. No se publica. Solo necesita `id`, `tipo`, `slug` y `estado`. |
| `pending_review` | Listo para revisar. Debe estar completo, pero no se publica. |
| `approved` | Aprobado. Debe estar completo, pero no se publica todavía. |
| `published` | **Se publica.** Debe estar completo. |
| `archived` | Retirado. No se publica. |

Para publicar: deja el registro en `published`, revisa que `indexable` sea lo que quieres y corre el build.

## Agregar un servicio

1. Copia `contenido/servicios/lawn-mowing.json` a `contenido/servicios/nuevo-servicio.json`.
2. Cambia `id`, `slug`, `seo`, `fecha_modificacion` y `orden`.
3. Cambia las secciones. El primer bloque suele ser `hero`, con la mascota del servicio. Las mascotas válidas están en `contenido/recursos.json`, en `mascotas`.
4. Corre el build y revisa `vista-previa/nuevo-servicio/index.html`.

## Agregar una ciudad o zona de cobertura

Copia un registro de `contenido/ciudades/` (si ya hay uno) o usa la estructura de servicio con estos campos adicionales:

```json
{
  "tipo": "ciudad",
  "nombre": "West Chester",
  "condado": "Chester County",
  "region": "PA"
}
```

- `region` es `PA` o `DE`.
- Regla de contenido: cada ciudad necesita texto propio, escrito para esa zona. El build avisa si hay párrafos repetidos entre páginas o si una página tiene menos de dos textos propios. No publiques decenas de ciudades con el mismo texto cambiando solo el nombre: `SEO-RULES.md` lo prohíbe.
- No agregues zonas donde el negocio no trabaja. Las ciudades se generan en `/service-areas/<slug>/`.
- Plantilla de página local (Fase 3.7, navegación local), en este orden: `hero_zona` (con `"ciudad": "<slug>"` para usar la foto de portada), `trabajos_locales`, `divisiones_zona` (un texto propio por cada una de las cuatro divisiones), `necesidades`, `local`, `por_que`, `faqs` y `cta_zona` (`"mascota": true` para el perrito estimador). Las tarjetas de división siempre enlazan a la página de la división; los botones de estimado van solo en el encabezado y en la llamada final.
- Fotos locales: `contenido/trabajos-locales.json` (solo datos). Una foto sale en `docs/` únicamente con `"aprobada": true` y su archivo en `fotos/locales/`. Las fotos sin autorización viven en `privado/` (fuera de git) y solo aparecen en `python3 build.py vista`. Para una ciudad nueva agrega su entrada en `ciudades` (portada y destacados).

## Agregar un proyecto (vitrina de trabajo)

Los proyectos se publican en `/project-showcases/<slug>/` (la URL histórica del sitio; no se cambia). Copia `contenido/proyectos/landenberg-weekly-mowing.json`. Cada proyecto que no sea borrador lleva un objeto `proyecto` (Fase 3.4.2):

```json
"proyecto": {
  "servicio": "lawn-mowing",
  "subservicio": "weekly-mowing",
  "ciudad": "landenberg-pa",
  "condado": "chester-county-pa",
  "estado": "PA",
  "fecha": "2026-11",
  "descripcion": "Texto público del trabajo, sin datos del cliente.",
  "fotos": [{"archivo": "foto.webp", "alt": "Descripción", "ancho": 1200, "alto": 900, "revisada_privacidad": true}],
  "permiso_publicacion": {"otorgado": true, "fecha": "2026-12-19", "fuente": "Quién lo autorizó y cómo"},
  "servicios_relacionados": []
}
```

- `servicio` y `subservicio` salen de `contenido/catalogo-servicios.json`. Solo contiene lo que el sitio ya anuncia; para agregar algo nuevo hace falta confirmación del propietario.
- `ciudad` es el id de una comunidad **autorizada** de `contenido/zonas.json`. Condado y estado se derivan de ella; si los escribes, deben coincidir.
- `fecha`: mes (`AAAA-MM`) o día (`AAAA-MM-DD`).
- `permiso_publicacion.otorgado` debe ser `true`, con fecha y fuente, o el build no publica el proyecto.
- Cada foto necesita `revisada_privacidad: true`: sin placas, números de casa, caras ni buzones con nombre.
- **Prohibido** (el build se detiene): dirección, código postal, coordenadas, cliente, teléfono, correo, precio, cuadrilla, camión, empleados, notas internas e identificadores de Jobber o CrewDay.
- `servicios_relacionados` solo lleva servicios que **también se hicieron** en ese trabajo. Las páginas de esos servicios mostrarán el proyecto.
- Escribe texto propio sobre el trabajo. Un proyecto con un solo párrafo genera un aviso de contenido delgado.

Al publicar un proyecto, aparece solo en el bloque `proyectos_relacionados` de la página de su servicio. Su ciudad enlaza al proyecto en el bloque `zonas`.

## Bloques de servicio (Fase 3.4.2)

Todos son opcionales. Si un bloque no tiene contenido real, **no aparece**: no hay secciones vacías ni textos de relleno. El build rechaza textos como *lorem*, *TBD*, *coming soon*, *[City]*, `{{...}}`, "pendiente" o "por confirmar". También rechaza enlaces internos (`href` que empieza por `/`) a páginas que no estén publicadas.

| Tipo | Campos | Qué muestra |
|---|---|---|
| `incluye` | *`titulo`, *`items` (textos, o `{titulo, texto}`), `eyebrow`, `subtitulo` | What's Included: lista con palomitas o tarjetas |
| `opciones` | *`titulo`, *`items` (`{titulo, texto, lista}`) | Service Options: frecuencias, materiales o niveles |
| `proceso` | *`titulo`, *`pasos` (`{titulo, texto}`) | How It Works: pasos numerados |
| `antes_despues` | *`titulo`, *`pares` (`{antes, despues, pie}`), `etiquetas` | Before & After. Cada foto con `revisada_privacidad: true` |
| `proyectos_relacionados` | *`titulo`, `servicio`, `ids`, `limite` (3) | Related Projects: proyectos publicados del servicio de la página |
| `servicios_relacionados` | *`titulo`, *`servicios` (ids del catálogo) | Related Services: solo servicios con página publicada. Los futuros (hardscaping, lawn-care, snow-removal) aparecen solos cuando se publique su página y se ponga su `pagina` en el catálogo |
| `resenas` | `servicio`, `titulo` | Customer Reviews: solo reseñas verificadas de ese servicio |
| `zonas` | `titulo`, `texto`, `comunidades` (ids), `mostrar_comunidades` | Service Areas: condados y comunidades autorizadas. Sin direcciones; las comunidades con `pagina` enlazan a su página |
| `faqs` | *`titulo`, *`items` | Frequently Asked Questions |
| `cta` | *`titulo`, *`texto`, `boton` | Estimate CTA: siempre lleva a `/get-an-estimate/` |

### Opciones agregadas en la Fase 3.4.3-A (modelo: Lawn Mowing)

Todas son opcionales; si una página no las usa, su HTML no cambia.

| Bloque | Opción | Uso |
|---|---|---|
| `hero` | `texto` (párrafos), `indicadores` (lista corta) | Descripción e indicadores de confianza debajo de los botones |
| cualquiera de servicio | `intro` (texto o lista), `cierre` | Párrafo bajo el título y frase final de la sección |
| `incluye` | `icono` por elemento; `presentacion: "lista"` | Tarjetas con icono, o guías en dos columnas sin tarjetas |
| `opciones` | `insignia`, `destacado: true` por elemento | Resaltar con sobriedad la opción recomendada |
| `proceso` | `boton` (`texto`, `href`) | Botón al final de los pasos (solo páginas publicadas) |
| `texto` | `icono`, `eyebrow` | Aviso destacado (por ejemplo, comunicación y lluvia) |
| `texto_imagen` | `subsecciones` (`titulo`, `texto`) | Subtítulos H3 junto a una foto real |
| `proyectos_relacionados` | `con_imagen`, `boton` | Foto real del proyecto; con un solo proyecto se muestra horizontal |
| `servicios_relacionados` | elementos `{id, titulo, texto}` | Texto propio de la tarjeta en esa página |
| `zonas` | `condados` (`id`, `titulo`, `texto` con `{comunidades}`, `comunidades`) | Un H3 por condado; los nombres salen de `zonas.json` |

### Opciones agregadas en la Fase 3.4.3-D (Fence Solutions)

| Bloque | Opción | Uso |
|---|---|---|
| `detalle` → `grupos` | `nivel_items: 4` | Los títulos de los elementos pasan a H4 cuando el grupo ya tiene su H3. Sin la opción siguen en H3, como en Landscaping. |
| `detalle` → `grupos` | `presentacion: "preguntas"` | Preguntas frecuentes propias de un servicio dentro de su sección (por ejemplo, buzones); cada elemento lleva `titulo` (pregunta) y `texto` (respuesta). No se repiten en el FAQ general. |
| imágenes de `detalle` | `srcset`, `sizes` | Versiones por ancho de una foto, por ejemplo `[["cerca-madera-300.webp", 300], ["cerca-madera.webp", 508]]`. |
| `comparativa` | más de 2 `columnas` | La tabla se ensancha y en celular cada fila es una tarjeta con los valores en 2 columnas. |
| `servicios_relacionados` | `{ruta, titulo, texto}` | Tarjeta hacia una página publicada que no es un servicio (`/about-us`, `/get-an-estimate`). |
| `zonas.json` | `west-chester-pa` | Comunidad confirmada por el propietario en la Fase 3.4.3-D. |

### Opciones agregadas en la Fase 3.4.3-C (Landscaping)

| Bloque | Opción | Uso |
|---|---|---|
| `detalle` (nuevo) | `id`, `eyebrow`, `titulo`, `subtitulo`, `intro`, `imagen`, `lista`, `grupos`, `aviso`, `cierre`, `boton`, `prioridad` | Sección de un servicio dentro de una página con varios servicios. `prioridad: true` da más presencia a las categorías principales. La clase propia (`"s alt"`) se conserva. |
| `detalle` → `grupos` | `titulo` (H3), `intro`, `items`, `presentacion: "tarjetas"`, `columnas`, `lista`, `nota` | Subtemas. Cada elemento lleva `titulo`, `texto`, `lista`, `nota` y, opcionales, `icono`, `muestras` (colores orientativos, decorativos) o `diagrama` (`remocion`, `triturado`, `corte`). |
| `comparativa` (nuevo) | `titulo`, `columnas`, `filas` (`aspecto`, `valores`), `cierre` | Tabla accesible con encabezados de fila y columna; en celular cada fila es una tarjeta. |
| `proceso` | `notas` | Tarjetas con políticas del proceso bajo los pasos (estimados, acceso, materiales). |
| `accesos` | `titulo`, `intro` | Encabezado H2 sobre los accesos rápidos; en celular van en 2 columnas. |
| `cta` | `ga` | Valor de `link_location` del botón principal (por ejemplo `landscaping_general`). |
| catálogo → `subservicios` | `ancla` | Sección donde vive hoy cada subservicio, para separarlo en su propia página en el futuro sin cambiar URLs. |

Proveedores: sus nombres son privados. Nunca se escriben en el contenido, el catálogo, las pruebas ni los comentarios. `test_landscaping.py` puede revisarlos con un archivo privado fuera del repositorio (variable `GALLARDO_PROVEEDORES`).

### Opciones agregadas en la Fase 3.4.3-B (Property Cleanup)

| Bloque | Opción | Uso |
|---|---|---|
| cualquiera | `id` | Ancla de la sección (por ejemplo `spring-cleanup`). El build verifica que cada enlace `#ancla` de la página exista. |
| cualquiera | `tono`: `primavera` u `otono` | Detalles discretos de temporada (borde superior, iconos, eyebrow). La marca sigue siendo verde. |
| `accesos` (nuevo) | `items` (`texto`, `href` "#id", `icono`, `tono`), `etiqueta` | Accesos rápidos debajo del hero, sin desplazamiento suave |
| `incluye`, `proceso` | `boton` con `ga` (por ejemplo `spring_cleanup`) | El botón envía ese valor como `link_location` en `estimate_click`. Solo cambia el script de la página que lo usa. |
| `proceso` | `etiqueta` por paso; `cierre` | Texto sobre el título (por ejemplo "Visit 1") y frase final |
| `opciones` | `icono` por elemento | Icono en cada opción |
| `zonas` → `condados` | `y_final: true` | Lista con "and" antes de la última comunidad |


- `servicio_schema` (`name`, `serviceType`, `description`): datos propios del JSON-LD `Service`.
- `migas`: nombre corto en las migas de pan.
- `politicas`: políticas confirmadas, que las pruebas comparan con el texto visible.
- `pendientes_editoriales`: preguntas que **no** se publican hasta que el propietario las confirme.

En el catálogo, `tarjeta` es el texto que usan otras páginas al enlazar ese servicio, así cambiar la descripción SEO de un servicio no altera las demás páginas. En `zonas.json`, `pagina` (hoy `null`) enlazará la comunidad cuando exista su página geográfica.

Orden sugerido en una página de servicio: `hero`, `incluye`, `opciones`, `proceso`, `antes_despues`, `proyectos_relacionados`, `resenas`, `zonas`, `faqs`, `servicios_relacionados`, `cta`. Solo agrega un bloque cuando el propietario haya confirmado su contenido (CUESTIONARIO-SERVICIOS).

## Agregar un artículo

Usa `tipo: "articulo"` y agrega `fecha_publicacion` en formato `AAAA-MM-DD`. Los artículos van a `/articles/<slug>/`.

## Agregar o cambiar reseñas

Todas las reseñas y cifras viven en `contenido/resenas.json`. Hay tres partes:

- `plataformas.google.calificacion`: valor, total, fuente, `estado_verificacion` y `fecha_verificacion`. Es la única fuente de la calificación que aparece en la portada y en las páginas.
- `testimonios`: cada reseña con `id`, `nombre`, `estrellas`, `plataforma`, `servicio`, `fuente`, `texto`, `estado_verificacion` y `fecha_verificacion`.
- `pendientes`: reseñas que se conocen pero aún no tienen texto completo. Nunca se muestran. No agregues `texto` a una pendiente.

**Una reseña o una cifra solo aparece cuando está verificada.** Para actualizar la calificación después de revisar Google Business Profile:

1. Cambia `valor` y `total` según la captura o el perfil.
2. Pon `estado_verificacion` en `"verificada"` y `fecha_verificacion` con la fecha de hoy, formato `AAAA-MM-DD`.
3. Corre el build. Si pasan más de 60 días desde la última verificación, verás un aviso de calificación antigua. Ese aviso no bloquea.

Para una reseña nueva verificada, copia el texto **literalmente**, sin corregir ortografía ni puntuación, y pon `estado_verificacion` en `"verificada"` con su fecha. Las reseñas antiguas que no se han verificado individualmente siguen ocultas.

El enlace "See all reviews on Google" solo se muestra cuando `plataformas.google.destino.confirmado` es `true`. Confírmalo solo cuando la URL en `destino.url` haya sido verificada.

Nunca inventes reseñas, calificaciones ni estadísticas. El sitio no debe mostrar nada que no se pueda comprobar.

## Catálogo de secciones

Cada sección es un objeto con `"tipo"`. Los campos obligatorios están marcados con *.

| Tipo | Campos | Uso |
|---|---|---|
| `hero` | *`mascota`, *`titulo`, *`subtitulo` | Encabezado grande con mascota |
| `cabecera` | *`eyebrow`, *`titulo`, `eyebrow_color` | Encabezado simple de proyecto o artículo |
| `beneficios` | *`eyebrow`, *`titulo`, *`items` (cada uno con `titulo`, `texto`, `icono`) | Lista de beneficios con iconos. Copia los iconos de un servicio existente. |
| `texto_imagen` | *`imagen`, *`eyebrow`, *`titulo`, `parrafos` (lista de `{"texto": ...}`), `lista`, `boton`, `orden` | Texto con imagen a un lado |
| `galeria` | *`imagenes`, *`columnas` | Cuadrícula de imágenes |
| `imagen_ancha` | *`imagen` | Imagen a todo el ancho |
| `tres_tarjetas` | *`tarjetas` (cada una con `titulo` y `parrafo` o `lista`) | Tres tarjetas de resumen |
| `faqs` | *`titulo`, *`items` (cada uno con `pregunta`, `respuesta`), `subtitulo` | Preguntas frecuentes |
| `cta` | *`titulo`, *`texto` | Llamado a la acción al final |
| `resenas` | (ninguno) | Muestra solo reseñas verificadas |
| `relacionados` | *`titulo`, *`ids` | Tarjetas de otras páginas. Los `ids` deben existir; las no publicadas no se muestran y, si no queda ninguna, la sección desaparece. |
| `incluye`, `opciones`, `proceso`, `antes_despues`, `proyectos_relacionados`, `servicios_relacionados`, `zonas` | Ver "Bloques de servicio" | Fase 3.4.2 |
| `texto` | *`parrafos` | Bloque de texto simple |

Cada imagen usa esta forma:

```json
{ "archivo": "cerca-madera.webp", "alt": "Cerca de madera instalada en un patio", "loading": "lazy" }
```

El archivo debe existir en `fotos/`. El texto `alt` describe la imagen para personas que usan lectores de pantalla y para Google.

## Errores frecuentes

| Mensaje | Qué hacer |
|---|---|
| `falta el campo obligatorio 'slug'` | Agrega el campo al registro. |
| `título SEO duplicado` | Cambia `seo.title` para que sea único. |
| `slug duplicado` | Cambia el `slug` o revisa si el registro está copiado. |
| `referencia inexistente` en `relacionados` | Corrige el `id` o publica ese registro. |
| `imagen inexistente en fotos/` | Revisa el nombre exacto del archivo. |
| `faltan campos` en una sección | Agrega los campos de la tabla de secciones. |
| `contenido delgado` | Escribe más texto propio para esa página. |
| `dato sin verificar` | Confirma el dato con el dueño antes de publicar. |
| `texto de relleno no permitido` | Reemplaza el texto provisional por contenido real confirmado, o quita el bloque. |
| `enlace interno a una página inexistente` | Enlaza solo páginas publicadas. Para servicios futuros usa `servicios_relacionados`. |
| `campo privado no permitido en un proyecto` | Quita el campo. Los proyectos nunca guardan datos del cliente ni datos internos. |
| `no está autorizada para publicarse` | La ciudad necesita `"autorizada": true` en `zonas.json`, con aprobación del propietario. |
| `sin permiso de publicación` | Agrega `permiso_publicacion` con `otorgado: true`, fecha y fuente. |

## Integración futura con CrewDay

El formato de intercambio está diseñado en `contenido/esquemas/crewday-intercambio.schema.json`. En la Fase 3.4.2 se alineó con el objeto `proyecto`: servicio y subservicio del catálogo, ciudad autorizada, condado, permiso de publicación y revisión de privacidad por foto. Hoy **no hay conexión**: los trabajos se agregan a mano con los pasos de arriba. Si en el futuro CrewDay envía trabajos aprobados, el registro debe cumplir ese esquema antes de entrar al sitio. Ningún dato privado de cliente debe pasar a `contenido/`.

## Página About Us (`contenido/paginas/about-us.json`)

La página de historia usa el mismo sistema que el resto. Su tipo es `pagina` y su ruta es `/about-us/`. Campos propios:

- `migas`: nombre en las migas de pan ("About Us").
- `schema`: `"AboutPage"` genera el JSON-LD `AboutPage`, vinculado a la identidad de la empresa (`#business`).

Secciones nuevas:

| Tipo | Campos | Notas |
|---|---|---|
| `cabecera` | `eyebrow`, `titulo`, `subtitulo` (opcional) | `subtitulo` aparece bajo el H1 |
| `linea_tiempo` | `estaciones` | Una sola por página. Cada estación: `numero`, `titulo`, `parrafos`, `fotos` (lista, puede ir vacía) |
| `valores` | `titulo`, `items` (cada uno con `titulo` y `texto`), `eyebrow` opcional | Tarjetas centradas |
| `citas` | `items`, `firma`, `mascota` opcional | Frases de cierre; la mascota es decorativa (`alt` vacío) |

### Cómo agregar una foto a la historia (sin Python)

1. Guarda el original en `fotos-originales/` (no se publica).
2. Exporta una versión web a `fotos/`, en WebP, con un ancho máximo de 1600 px y peso razonable. Anota su ancho y alto en píxeles.
3. En `about-us.json`, dentro de la estación que corresponda, agrega a `fotos`:

```json
{ "archivo": "primeros-trabajos.webp", "alt": "Camioneta blanca con tráiler abierto y carretilla azul", "ancho": 1600, "alto": 1067 }
```

- `alt` es obligatorio y describe lo que se ve, sin fecha inventada.
- `ancho` y `alto` son obligatorios (enteros). Reservan el espacio y evitan saltos al cargar.
- Si una estación tiene dos fotos, se muestran en dos columnas en escritorio y una en móvil.
- Una estación sin fotos funciona sin espacios vacíos ni imágenes de relleno.

Las dos fotos de la historia ya están publicadas: primeros trabajos en la estación 01 y tráiler cerrado con máquinas en la estación 02. Antes de publicar en producción, confirmar el consentimiento de las personas y del dueño de la propiedad que aparecen en la foto de la estación 01.

El build valida que el archivo exista y que las dimensiones y el texto alternativo estén completos. Un error bloquea el build; no deja una página a medias.

## Estadísticas públicas (`contenido/estadisticas.json`, Fase 2.2)

Sistema central de indicadores. Solo se publica lo autorizado y verificado. Ver también la regla de privacidad en `CLAUDE.md`.

| Campo | Qué es |
|---|---|
| `id` | Identificador único y estable. |
| `tipo` | `umbral` (valor fijo autorizado), `anios_experiencia` (se calcula desde `anio_inicio`) o `calificacion` (se lee de `resenas.json`). |
| `valor_publico` | Solo para `umbral`. Entero. Es un umbral comercial, nunca el volumen real. |
| `anio_inicio` | Solo para `anios_experiencia`. Por ejemplo 2015. Los años se redondean hacia abajo a múltiplos de 5. |
| `etiqueta`, `icono`, `prefijo`, `sufijo`, `decimales` | Presentación. Iconos permitidos: `pasto`, `cal`, `chat`, `hoja`, `equipo`, `cuadrilla`, `esc`, `casa`, `rayo`. |
| `anio_referencia` | Año al que corresponde el dato. |
| `fuente` | De dónde sale el dato, para quien lo revise después. |
| `fecha_verificacion`, `estado_verificacion` | `verificada` con fecha `AAAA-MM-DD`, o `pendiente`. |
| `visibilidad` | `publica` u `oculta`. |
| `orden`, `animacion` | Orden de presentación (único) y si el número se anima. |

Reglas que valida el build:
- Un indicador `publica` debe estar `verificada`. Si no lo está, el build falla.
- Un indicador `pendiente` no aparece en el sitio, aunque esté en el archivo.
- Campos operativos (`empleados`, `cuadrillas`, `camiones`, `clientes`, `ingresos`, `costos`, `margen`, `facturas`, etc.) no se aceptan en este archivo.
- La calificación de Google no se copia aquí: el valor vive solo en `contenido/resenas.json`.

El indicador de servicios completados en 2026 (1,000+) ya está confirmado por el propietario (2026-12-18) y publicado. Si cambia la cifra, actualiza `valor_publico` y la fecha de verificación. No usar el número de facturas como equivalente.

Para incorporar fotos de flota, maquinaria, cuadrillas o instalaciones, agrega entradas en la sección `capacidad` de `about-us.json` (campo `fotos`). Igual que en la historia: original fuera de `fotos/`, WebP en `fotos/`, y `archivo`, `alt`, `ancho` y `alto` obligatorios. Sin fotos, la galería no se muestra y no queda hueco.

## Reputación, reseñas y reconocimientos (Fase 2.3)

### Plataformas (`contenido/resenas.json`, `plataformas`)

Cada plataforma (hoy `google` y `thumbtack`) tiene `calificacion` (`valor`, `total`, `fuente`, `estado_verificacion`, `fecha_verificacion`) y `destino` (`url`, `confirmado`).
- Las calificaciones se muestran por separado. Nunca se promedian.
- El total combinado ("250+ Customer Reviews Across Google & Thumbtack") se calcula solo: suma de las plataformas verificadas, redondeada hacia abajo a múltiplos de 50. Con una sola plataforma verificada no se muestra.
- El botón "Read Our … Reviews" aparece solo si `destino.confirmado` es `true`. Hoy solo Thumbtack está confirmado; para mostrar el de Google, confirma la URL del perfil y pon `confirmado: true`.
- El aviso interno de 60 días aplica a cada plataforma.
- Para agregar otra plataforma (por ejemplo Nextdoor), añade una entrada nueva en `plataformas` con los mismos campos.

### Testimonios

Campos nuevos: `servicios` (lista de slugs de servicio, por ejemplo `["lawn-mowing"]`) y `fecha_resena` (`AAAA-MM-DD`). El texto se copia literal; nunca se completa ni se corrige. Una reseña sin texto completo va en `pendientes` (sin `texto`).
- En una página de servicio, la sección `{"tipo": "resenas", "servicio": "<slug>"}` muestra solo los testimonios verificados de ese servicio. Si no hay ninguno, la sección no aparece.
- Con `"ids": [...]` se eligen testimonios concretos (así está About Us).

### Reconocimientos (`contenido/reconocimientos.json`)

Campos: `id`, `plataforma`, `nombre`, `anio`, `imagen_oficial`, `fuente`, `url_referencia`, `fecha_verificacion`, `estado_verificacion` (`verificada`, `confirmada_propietario` o `pendiente`), `visibilidad` (`publica` u `oculta`), `orden`.

Para agregar un premio futuro (sin tocar Python):
1. Añade un registro al final de la lista con un `id` y un `orden` nuevos.
2. Si está confirmado, `estado_verificacion` `verificada` (o `confirmada_propietario`), con `fecha_verificacion`, y `visibilidad` `publica`. Si no, `pendiente` y `oculta`.
3. Regenera con `python3 build.py`. El build falla si un premio pendiente está marcado como público.

Para incorporar una insignia oficial: guarda el archivo original sin modificar en `fotos-originales/`, exporta una copia web a `fotos/` sin alterar su diseño, y pon en `imagen_oficial` `{"archivo": "...", "alt": "...", "ancho": N, "alto": N}`. Mientras `imagen_oficial` sea `null`, se muestra una tarjeta tipográfica propia de Gallardo. Nunca se dibuja ni se recrea una insignia oficial.

De dónde sacar las insignias oficiales (revisado el 2026-12-19):
- Nextdoor Neighborhood Fave 2025: el kit oficial de ganadores (https://business.nextdoor.com/hubfs/neighborhood-faves/Neighborhood_Faves_2025_-_Digital_Kit.pdf) incluye un recurso "Website Banner" con botón de descarga. Usar ese archivo sin modificar.
- Thumbtack Top Pro: página de widgets de la cuenta de profesional (thumbtack.com/profile/widgets/, o Profile > Settings > Widgets), que requiere iniciar sesión. En el foro, el administrador de Thumbtack indicó en un momento que los widgets solo ofrecían reseñas y que enviaba la insignia digital por correo a quien la pedía. Si no aparece en widgets, pedirla a soporte de Thumbtack.

No usar recreaciones o diseños propios que incluyan los logotipos o marcas de Thumbtack o Nextdoor: parecen insignias oficiales sin serlo. Los diseños personalizados recibidos el 2026-12-19 no se incorporaron por esta razón.

Al cargar una insignia oficial, la tarjeta muestra la imagen en lugar del icono y conserva el enlace al perfil cuando `url_referencia` existe. Para que se vean del mismo tamaño, exporta las tres con el mismo alto.
## Iconos de servicios en la portada (`contenido/portada-servicios.json`)

La portada muestra una sola mascota (la del hero). Las tarjetas de "Services offered" usan iconos sin mascota.

Cada tarjeta tiene:
- `home_icon`: icono de la portada. `archivo` (300 px, pantallas 2x y 3x), `archivo_1x` (150 px), `ancho`, `alto`.
- `service_mascot`: mascota del servicio, la que se ve en su página individual (campo `mascota` del hero de esa página).
- `pagina` (opcional): slug de la página del servicio. El build comprueba que esa página siga usando la misma mascota.

Para cambiar un icono: guarda el original en `fotos-originales/iconos-servicios/`, exporta dos WebP cuadrados de 150 y 300 px a `fotos/` y actualiza `home_icon`. No hace falta tocar Python. El build falla si el archivo no existe o si se usa una mascota como icono.

Iconos disponibles sin usar (Property Cleanup y Get an Estimate) en `iconos_disponibles`, listos para futuras secciones. Las mascotas originales no se tocaron.

## Analítica (`contenido/analitica.json`, Fase 3.2)

- Para cambiar el ID de GA4, edita `ga4.measurement_id`. Para apagar GA4, pon `"activo": false` (o genera con `GA4_MEASUREMENT_ID=off`).
- No agregues otra etiqueta de Google (ni GTM ni gtag) a mano: el validador falla si hay más de un cargador o un ID distinto.
- Los eventos de vista se activan solos según el tipo de página: un servicio nuevo envía `service_view` y un proyecto nuevo `project_view`, sin tocar código.
- Si cambias la analítica (otra herramienta, publicidad, remarketing), actualiza la sección "Website analytics and cookies" de la política de privacidad antes de publicar.

## Identidad y privacidad (`contenido/negocio.json`, Fase 3.3)

- **No agregues una dirección.** El domicilio particular no se publica. Si algún día hubiera una oficina comercial, se discute primero: requiere `privacidad.publicar_direccion: true`, un campo `direccion_publica` verificado y cambios en el código. Mientras tanto el build se detiene si encuentra una dirección.
- **Área de servicio.** `area_servicio.texto` es la línea del pie y de las páginas legales. `area_servicio.zonas` solo lleva zonas confirmadas por el propietario (hoy: Chester County, PA y New Castle County, DE).
- **Horarios.** `horarios` alimenta la tabla del pie y el JSON-LD. Usa el formato `7:00 AM – 6:30 PM` o `Closed`.
- **Perfiles externos.** En `perfiles`, un perfil entra en `sameAs` solo con `verificado: true` (mismo teléfono o dominio) y `en_schema: true`. No marques `en_schema` si la página externa muestra el domicilio.
- **Galerías.** Para fotos que en el celular se ven pequeñas, agrega `"srcset": [["foto-300.webp", 300], ["foto.webp", 600]]` con la variante creada en `fotos/`.

## Divisiones comerciales (Fase 3.4.5)

Una división es una capa de presentación sobre una página de servicio que ya existe. Incluye cabecera, menú especializado, selector "All Services", pie y tarjeta social propios. No crea URLs, páginas ni entidades: el contenido, las reseñas, el JSON-LD (#business), GA4 y el formulario siguen siendo los mismos.

- **Configuración:** `contenido/divisiones/<id>.json`. Define nombre, página, logo, navegación (anclas), anclas por tipo de sección, galería con mínimo de fotos autorizadas, tarjeta social, código interno y dominio comercial.
- **Activación:** `"activa": true`. El build lo rechaza si el nombre comercial no tiene registro confirmado en PA y DE, o si la página no está publicada. Con todas apagadas, el sitio sale idéntico byte por byte (lo comprueba `pruebas/test_divisiones.py`).
- **Prototipo privado:** `python3 build.py vista --divisiones [--barra-superior] --salida <carpeta>`. Nunca se genera en `docs/`.
- **Recursos:** `sitio/recursos/divisiones/`. Contiene los logos WebP (320, 480 y 640 px), las tarjetas sociales y `divisiones.css`, que solo se incrusta en páginas de división. Los originales de los logos no se modifican.
- **Menú:** un enlace del menú solo aparece si su ancla existe en la página. "Our Work" desaparece si no hay proyectos ni galería suficiente. All Services solo enlaza divisiones activas con página publicada.
- **Medición (solo con divisiones activas):**
  - `content_group` en la configuración de gtag de cada página;
  - `division_name` en todos los eventos;
  - `division_switch` (con `source_division`, `destination_division` y `link_location`) en los enlaces del selector y del pie;
  - `division_name` de la sesión en `generate_lead`.
- **Pruebas de navegador:** `python3 build.py --divisiones --salida /tmp/div && node pruebas/navegador/divisiones.mjs /tmp/div`.
- **Publicación (21/12/2026):** Fencing y Lawn Care están activas con `excepcion_propietario`. El propietario autorizó publicarlas antes de registrar los nombres comerciales; el build muestra un aviso mientras falte el registro. Al registrarlos se anotan en `registro_nombre_comercial` y se retira la excepción. Hardscaping sigue apagada y no se nombra ni se copia nada suyo a docs/.
- **Reversión rápida:** `"activa": false` en las dos divisiones (o `python3 build.py --sin-divisiones` para comprobarlo). El sitio vuelve exactamente al anterior; lo verifica `pruebas/test_divisiones.py`.
