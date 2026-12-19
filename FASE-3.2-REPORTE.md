# Fase 3.2: Activación de Google Analytics 4

Rama: `fase-3-2-ga4`, derivada de `main` (`23f2ecf`, versión publicada). Es independiente de la Fase 2.4 (sin fusionar) y no toca sus archivos de contenido.

Estado: **implementada y probada en la rama. No publicada. No fusionada. CrewDay sin cambios. Fase 3.3 no iniciada.**

## 1. Activación

| Requisito | Cómo quedó |
|---|---|
| ID central y permanente | `contenido/analitica.json` → `G-6HK2N7MCYS`. Sobrevive a cualquier build; ya no depende de una variable de entorno. La variable `GA4_MEASUREMENT_ID` sigue disponible para sustituirlo (`off` lo apaga). |
| Sin etiquetas duplicadas | Un cargador por página (verificado en las 12 páginas). `window.gtag=window.gtag||…` no sustituye un gtag existente. `pruebas/validar.py` falla si hay dos cargadores o un ID distinto. |
| Carga asíncrona | El script se inserta con `async` desde el `<head>`. TBT sigue en 0 ms. |
| Privacidad antes de activar | Consent Mode con `ad_storage`, `ad_user_data` y `ad_personalization` denegados (solo analítica); `allow_google_signals:false`; `allow_ad_personalization_signals:false`; si el navegador envía **Global Privacy Control**, GA4 no se carga. |
| Vista previa local | `python3 build.py vista` no carga GA4, para no mezclar visitas de prueba con datos reales. |

**Consentimiento.** No se agregó un banner de cookies. El sitio no usa publicidad ni remarketing, y GA4 queda limitado a analítica. Si en el futuro se agrega publicidad, remarketing o se atienden mercados con reglas de consentimiento previo, habrá que añadir un banner. No es asesoría legal: conviene que el propietario confirme con su asesor si alguna ley estatal le aplica por su tamaño.

## 2. Eventos

| Evento | Cuándo | Parámetros | Verificado |
|---|---|---|---|
| `page_view` | Cada página, automático al llamar `config` | Los estándar de GA4 | `config` se llama una vez por página |
| `click_to_call` | Clic en cualquier enlace `tel:` | `link_location` (header, content, footer) | Navegador |
| `estimate_click` | Clic hacia `/get-an-estimate/` | `link_location` | Navegador |
| `generate_lead` | El formulario de CrewDay confirma el envío (una sola vez) | `form_name: crewday_estimate` | Navegador (incluye origen, ventana, envío repetido y respaldo de 1 s) |
| `service_view` | Al abrir una página de servicio | `service_name` (slug) | Navegador |
| `service_click` | Clic hacia una página de servicio | `service_name`, `link_location` | Navegador |
| `project_view` | Al abrir un proyecto | `project_slug` | Navegador |
| `review_platform_click` | Clic hacia Thumbtack, Google o Nextdoor | `platform`, `link_location` | Navegador (botón de Thumbtack) |
| `about_us_view` | Al abrir About Us | — | Navegador |

Ningún evento envía nombres, teléfonos, correos, direcciones ni contenido de formularios (comprobado en pruebas unitarias y de navegador). El formulario vive en un iframe de CrewDay en otro dominio, así que GA4 no puede leer sus campos.

## 3. Privacidad

- Política de privacidad: nueva sección **"Website analytics and cookies"** (GA4, qué se recopila, qué no se envía, Signals y anuncios apagados, GPC, cómo bloquear cookies y el complemento de exclusión de Google). Fecha actualizada al 19 de diciembre de 2026.
- El texto de SMS (registro de Twilio) no se modificó; una prueba lo comprueba literalmente.
- **Para revisión del propietario antes de publicar:** la sección nueva de la política, en `/privacy-policy/` de esta rama.

## 4. Google Search Console

- El propietario verificó el dominio por DNS. No hace falta etiqueta en el HTML, así que no se agregó.
- **Pendiente (requiere acceso del propietario):** en Search Console → Sitemaps, enviar `https://www.gallardolandscape.com/sitemap.xml` y confirmar el estado "Correcto". Opcional: en GA4 → Administrar → Vínculos de Search Console, vincular la propiedad para ver consultas en Analytics.

## 5. Validación

- Unitarias: **136 de 136** (126 anteriores + 10 nuevas en `pruebas/test_analitica.py`): ID central, sustitución y apagado por variable, formato inválido rechazado, una etiqueta por página con el ID autorizado, carga asíncrona, Consent Mode y GPC, vistas por tipo de página, lista de servicios, eventos sin datos personales, política de privacidad (incluido el texto SMS intacto) y vista previa sin GA4.
- Navegador: **44 de 44** (7 nuevas y 1 actualizada): una sola etiqueta asíncrona con el ID correcto, `config` una vez, `service_click`, `estimate_click` con ubicación, `service_view`, `about_us_view`, `review_platform_click`, `project_view`, eventos sin datos personales y GPC (sin gtag ni cargador).
- Validación del sitio: sin problemas (regla de GA4 actualizada: antes prohibía cualquier ID porque no existía uno real).
- Formulario de CrewDay: las pruebas de mensajes (origen, ventana, envío repetido, redirección a gracias, `generate_lead` una sola vez) pasan. **No se pudo cargar el iframe real** desde este entorno (el acceso de red a `gallardo-crewday.netlify.app` está bloqueado aquí); hay que probar un envío real después de publicar.

### Lighthouse (mediana de 3, base = `main` publicado)

| Página | Dispositivo | Base | Nueva | LCP base | LCP nueva | CLS / TBT |
|---|---|---|---|---|---|---|
| / | móvil | 100/100/100/100 | 100/100/96/100 | 1,54 s | 1,51 s | 0 / 0 ms |
| / | escritorio | 100/100/100/100 | 100/100/96/100 | 0,48 s | 0,52 s | 0 / 0 ms |
| /lawn-mowing/ | móvil | 99/100/100/100 | 99/100/96/100 | 1,71 s | 1,65 s | 0 / 0 ms |
| /lawn-mowing/ | escritorio | 100/100/100/100 | 100/100/96/100 | 0,44 s | 0,46 s | 0 / 0 ms |

**Limitación importante:** este entorno no puede conectarse a `www.googletagmanager.com`. La bajada de Buenas prácticas a 96 se debe a un único error de consola, `ERR_TUNNEL_CONNECTION_FAILED` al pedir `gtag.js`, causado por ese bloqueo; en producción el archivo carga normalmente. Por la misma razón, estas cifras **no incluyen el peso real de gtag.js** (del orden de 100 KB comprimidos según Google; se carga en asíncrono). Hay que medir con PageSpeed Insights después de publicar. Si el rendimiento móvil bajara de 90, la opción es retrasar la carga de GA4 hasta la primera interacción, con el costo de perder algunas visitas muy cortas.

## 6. Verificaciones que requieren GA4 (después de publicar)

1. **Tiempo real** (Informes → Tiempo real): abrir el sitio y ver la visita y `page_view`.
2. **DebugView** (Administrar → DebugView): con la extensión Google Analytics Debugger, o abriendo una página con `?gtm_debug=x`, provocar cada evento (llamar, estimado, servicio, Thumbtack, About Us, proyecto) y confirmar sus parámetros.
3. **Eventos clave**: marcar `generate_lead` como evento clave (conversión). Opcional: `click_to_call`.
4. **Dimensiones personalizadas** (Administrar → Definiciones personalizadas), alcance de evento: `service_name`, `link_location`, `platform`, `project_slug`, `form_name`. Sin esto los parámetros no aparecen en los informes.
5. **Envío real del formulario**: completar una solicitud de prueba y confirmar la redirección a gracias y `generate_lead` en DebugView. Avisar al equipo para descartar esa solicitud en CrewDay.
6. **Retención de datos** (Administrar → Recopilación de datos): revisar el plazo de retención y que Google Signals siga apagado en la propiedad.
7. **Filtro de tráfico interno** (opcional): excluir la IP de la oficina para que las visitas del equipo no cuenten.
8. **Search Console**: enviar el sitemap (punto 4).

## Archivos

- Nuevos: `contenido/analitica.json`, `pruebas/test_analitica.py`, `FASE-3.2-REPORTE.md`.
- Modificados: `sitio/config.py`, `sitio/plantilla.py`, `sitio/salida.py`, `sitio/paginas/sistema.py` (`form_name` en `generate_lead`), `sitio/paginas/legal.py` (política de privacidad), `pruebas/validar.py`, `pruebas/navegador/funcional.mjs`, `ARCHITECTURE.md`, `CONTENT-GUIDE.md`, y `docs/` regenerado.

## Revisión del propietario (2026-12-19)

Cambio hecho en la rama durante la revisión: GA4 recibe la dirección de la página **sin parámetros ni fragmento**, salvo los de campaña (`utm_source`, `utm_medium`, `utm_campaign`, `utm_term`, `utm_content`, `gclid`, `gbraid`, `wbraid`), y de la página de procedencia solo el sitio y la ruta. Una prueba de navegador abre `/lawn-mowing/?email=…&phone=…&utm_source=google&utm_medium=cpc#contacto` y comprueba que GA4 recibe solo `/lawn-mowing/?utm_source=google&utm_medium=cpc`. Otra prueba confirma que, con gtag.js bloqueado y sin gtag simulado, el formulario sigue visible y el envío lleva a gracias una sola vez.

Pruebas tras la revisión: unitarias 136 de 136; navegador 46 de 46; validación sin problemas.

**Los 27 problemas de la vista previa:** no son fallos del sitio ni de GA4. `pruebas/validar.py` está hecho para `docs/` (rutas absolutas como `/img/…`). La vista previa local usa rutas relativas (`../img/…`) para abrirse sin servidor, y el validador las interpreta mal y da por inexistentes imágenes que sí existen (comprobado: `vista-previa/img/logo-242.webp` existe y `thank-you/index.html` la enlaza como `../img/logo-242.webp`). Ya ocurría antes de esta fase. La vista previa no se publica. Queda como mejora opcional que el validador entienda las rutas relativas.

**Panel de GA4 frente al código:**
- Controlado desde el código: ID y etiqueta única, carga asíncrona, Consent Mode (anuncios denegados), `allow_google_signals` y `allow_ad_personalization_signals` en falso, GPC, URL y procedencia depuradas, nombres y parámetros de los eventos, vista previa sin GA4.
- Depende del panel de GA4: Google Signals y vínculos con Google Ads a nivel de propiedad (mantener apagados), eventos clave (`generate_lead`), dimensiones personalizadas, retención de datos, filtro de tráfico interno, Medición mejorada (desplazamiento, clics salientes y demás; conviene revisar que la búsqueda en el sitio y las interacciones con formularios no aporten nada indebido, aunque el sitio no tiene buscador ni formularios propios), vínculo con Search Console, y la configuración de recopilación de datos por región.

## Ajustes finales antes de publicar (2026-12-19, aprobación condicional)

### 1. Cookie Preferences
- Botón discreto "Cookie Preferences" en el pie de todas las páginas, junto a los enlaces legales. Abre un cuadro de diálogo nativo (`<dialog>`), accesible con teclado y con cierre con Escape.
- **Desactivar:** guarda `gl-analytics = denied` en el almacenamiento local, activa la señal oficial de exclusión de Google (`window['ga-disable-G-6HK2N7MCYS'] = true`), actualiza el consentimiento a `analytics_storage: denied`, borra las cookies `_ga`, `_ga_*`, `_gid` y `_gat` accesibles desde el sitio (dominio actual, `.www…` y `.gallardolandscape.com`) y deja de enviar eventos (incluido `generate_lead`).
- **Visitas siguientes:** con `denied`, GA4 no se carga y se vuelven a borrar las cookies de Analytics, por si quedara alguna.
- **Reactivar:** guarda `granted` y carga GA4 en la misma visita, una sola vez.
- **Global Privacy Control:** tiene prioridad; la casilla queda desactivada con una explicación y GA4 no se carga.
- Sin JavaScript no hay medición, y el botón queda oculto porque no tendría efecto.
- Limitación inherente: el almacenamiento local es por navegador y dispositivo; si el visitante borra sus datos o usa otro navegador, la preferencia vuelve al valor por defecto (activada). La política de privacidad lo explica.

### 2. Protección de datos en la URL
- Lista explícita de parámetros permitidos: `utm_source`, `utm_medium`, `utm_campaign`, `utm_term`, `utm_content` (hasta 100 caracteres, sin correo ni secuencias de 7 o más dígitos) y `gclid`, `gbraid`, `wbraid` (solo letras, números, `_` y `-`, de 10 a 200 caracteres). Todo lo demás se descarta, igual que el fragmento `#…`.
- Rutas que contengan un correo o una secuencia larga de números se envían como `/redacted/`.
- Procedencia: solo el sitio y la ruta, con la misma protección de rutas.
- Casos probados en navegador: utm válidos que se conservan; utm con correo o teléfono, parámetros desconocidos (`email`, `name`, `ref`), `gbraid` mal formado, ruta con correo y búsqueda de Google con nombre y teléfono, que se descartan.

### 3. Medición mejorada: qué revisar en GA4
En Administrar → Flujos de datos → (flujo web) → Medición mejorada:
- **Vistas de página → "La página cambia en función de los eventos del historial del navegador":** puede quedar activada (el sitio no usa navegación de una sola página), pero si se desactiva no se pierde nada.
- **Desplazamientos:** opcional (evento `scroll` al 90 %); no envía datos personales.
- **Clics salientes:** envía la URL de destino (Thumbtack, Jobber, Facebook, Google Maps). Ninguna lleva datos de clientes; puede quedar activada. Se solapa en parte con `review_platform_click`.
- **Búsqueda en el sitio:** **desactivar**. El sitio no tiene buscador, y GA4 podría tomar como "búsqueda" un parámetro `q`, `s` o `search` que alguien agregue a un enlace. Nuestro filtrado ya lo descarta de `page_location`, pero desactivarla evita ese evento.
- **Interacciones con formularios:** **desactivar**. El único formulario está en un iframe de CrewDay y GA4 no lo ve; activada no aporta nada.
- **Interacción con vídeos y descargas de archivos:** opcional; el sitio no tiene vídeos ni descargas.
- Además, en Administrar → Recopilación de datos: Google Signals **desactivado** y recopilación de datos para la personalización de anuncios **desactivada** en todas las regiones; retención de datos de 2 o 14 meses según preferencia.

### 4. Política de privacidad
- Explica el filtrado de la dirección de la página, el funcionamiento de Cookie Preferences (activada por defecto, qué ocurre al desactivar, qué cookies se borran, dónde se guarda la preferencia y cuándo hay que volver a elegir) y la prioridad de GPC. Una prueba unitaria verifica que cada afirmación coincide con el código. El texto SMS sigue intacto.

### 5. Pruebas
- Unitarias: **141 de 141** (5 nuevas de preferencias y coherencia de la política).
- Navegador: **54 de 54** (8 nuevas: filtrado de URL, botón, apertura con teclado, desactivar con borrado de cookies, sin eventos después, preferencia respetada al recargar, reactivar, GPC).
- Validación del sitio: sin problemas. Lighthouse (mediana de 3): portada y política de privacidad en 100/100/96/100 en móvil y escritorio; el 96 se debe solo al bloqueo de gtag.js en este entorno (ver arriba). CLS 0, TBT 0 ms.

### 6. Fase 2.4
Sigue en su rama (`fase-2-4-confianza`), sin fusionar; ninguno de sus commits está en esta rama.
