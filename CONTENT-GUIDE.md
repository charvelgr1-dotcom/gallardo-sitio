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
- No agregues zonas donde el negocio no trabaja. Las ciudades se generan en `/areas/<slug>/`.

## Agregar un proyecto (vitrina de trabajo)

Copia `contenido/proyectos/landenberg-weekly-mowing.json`. Antes de publicar:

- Solo usa fotos que tengan autorización de publicación. Las fotos van en `fotos/`; el build rechaza una imagen que no exista.
- No pongas nombre, dirección exacta, teléfono ni correo del cliente.
- Escribe texto propio sobre el trabajo. Un proyecto con un solo párrafo genera un aviso de contenido delgado.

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
| `relacionados` | *`titulo`, *`ids` | Tarjetas de otras páginas. Los `ids` deben existir y estar publicados. |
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

## Integración futura con CrewDay

El formato de intercambio está diseñado en `contenido/esquemas/crewday-intercambio.schema.json`. Hoy **no hay conexión**: los trabajos se agregan a mano con los pasos de arriba. Si en el futuro CrewDay envía trabajos aprobados, el registro debe cumplir ese esquema antes de entrar al sitio. Ningún dato privado de cliente debe pasar a `contenido/`.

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

## Credenciales y confianza (`contenido/credenciales.json`, Fase 2.4)

**Credenciales** (`credenciales`). Tipos admitidos: `general_liability`, `workers_compensation`, `business_registration`, `contractor_registration`, `professional_certification`, `industry_membership`.

Campos: `id`, `tipo`, `nombre`, `descripcion` (texto autorizado), `icono`, `estado` (`pending`, `verified`, `expired` o `hidden`), `fecha_verificacion`, `visibilidad` (`publica` u `oculta`), `orden`.

Una credencial aparece solo si está `verified`, con `fecha_verificacion`, es `publica` y no está vencida según la fuente privada.

**Indicadores** (`indicadores`): título, texto, icono y orden. Con `requiere_credencial`, el indicador se oculta mientras esa credencial no sea visible. Así funciona "Insured Business".

**Certificado de seguro** (`certificado`): la sección "Need a Certificate of Insurance?" abre un correo a la dirección del negocio con el asunto ya escrito. Depende de la misma credencial, porque ofrecer un certificado implica tener seguro.

**Para publicar el seguro:** confirma que la póliza de responsabilidad general está vigente y cambia `cred-general-liability` a `"estado": "verified"` con la fecha de verificación. No agregues el número de póliza, la aseguradora, los límites ni las fechas.

**Vencimientos (privado).** Crea fuera del repositorio un archivo como `{"cred-general-liability": {"vence": "AAAA-MM-DD"}}` y apunta a él con la variable `GALLARDO_CREDENCIALES_PRIVADAS` al generar el sitio. El build avisa a 60, 30 y 7 días sin escribir la fecha, y oculta la credencial si ya venció. Si la variable apunta dentro del repositorio, el build falla. `.gitignore` excluye `credenciales-privadas*.json` como protección adicional.

**El build rechaza:** campos privados (póliza, límites, primas, deducibles, documentos, fechas de vencimiento, identificaciones fiscales, datos bancarios), frases sin respaldo ("fully insured", "licensed & bonded", "certified professionals", "guaranteed"), estados desconocidos y referencias a credenciales que no existen.

**Dónde aparece:** About Us, versión completa (`{"tipo": "confianza", "variante": "completa"}`); portada, Fence y Landscaping, versión compacta (`"variante": "compacta"`). Para agregarla a otra página, añade la sección en su JSON.
