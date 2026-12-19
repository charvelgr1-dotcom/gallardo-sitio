# Propuesta: proteger el historial público de GitHub

**Estado:** propuesta. **No se ejecutó nada.** No se reescribió el historial, no hubo push forzado y no cambió la visibilidad del repositorio.
**Repositorio:** `charvelgr1-dotcom/gallardo-sitio` (público; GitHub Pages sirve www.gallardolandscape.com desde `main` → `docs/`).

## El problema

El sitio publicado y la rama `main` actual ya no contienen el domicilio particular. Sigue visible, sin embargo, en:

1. **El historial de commits:** 8 commits anteriores a la Fase 3.3 y el commit de la Fase 3.3 que lo retira, con todas las versiones antiguas de `docs/`, `contenido/negocio.json` y tres reportes.
2. **Las ramas antiguas** que siguen en GitHub (todas salen de un `main` que lo contenía).
3. **La vista de diferencias de los pull requests:** el PR #5 lo muestra en las líneas eliminadas de 16 archivos, y los PR anteriores en sus versiones.
4. **Clones o copias de terceros**, si existieran. No se pueden controlar desde GitHub.

Hay que tener presente que **el mismo dato está publicado en Nextdoor.** Mientras siga ahí, limpiar GitHub reduce la exposición pero no la elimina.

## Opciones

### Opción A (recomendada): hacer el repositorio privado con GitHub Pro

- **Qué es:** contratar GitHub Pro para la cuenta y cambiar el repositorio a privado. Con Pro, GitHub Pages funciona desde repositorios privados y el sitio sigue siendo público (publicarlo en privado requeriría una organización con GitHub Enterprise Cloud).
- **Ventajas:**
  - No se reescribe nada: se conservan todos los commits, ramas, pull requests y reportes.
  - El historial, las ramas y los PR dejan de ser visibles para el público de inmediato.
  - No cambia la configuración de Pages, del dominio ni del DNS.
- **Costo:** la suscripción mensual de GitHub Pro.
- **Riesgos:**
  - Si la suscripción vence, un repositorio privado sin Pro deja de publicar Pages. Hay que mantener el pago o volverlo público.
  - Los clones que ya existan conservan el historial.
- **Cómo verificar sin cortar el servicio:**
  1. contratar Pro primero;
  2. confirmar en *Settings → Pages* que el sitio sigue configurado;
  3. cambiar la visibilidad;
  4. comprobar el sitio con un `fetch` sin caché (como en el cierre de la Fase 3.3);
  5. si algo falla, volver a público restablece el servicio.

### Opción B: reescribir el historial en el mismo repositorio

- **Qué es:**
  1. reemplazar el texto del domicilio en todo el historial con `git filter-repo` (modo de eliminación de datos sensibles);
  2. hacer push forzado de `main` y de las ramas que se quieran conservar, y borrar las demás;
  3. pedir al Soporte de GitHub que borre las vistas en caché y las referencias de los pull requests.
- **Ventajas:** el repositorio sigue público y gratuito.
- **Riesgos y costos:**
  - Cambian los identificadores de todos los commits. Las diferencias de los PR cerrados dejan de poder verse.
  - Cualquier clon anterior que haga `pull` y luego `push` vuelve a subir el dato. Hay que borrar los clones viejos, incluido el de este entorno, y volver a clonar.
  - Hasta que el Soporte actúe, los commits antiguos siguen accesibles por su identificador, y depende de que el Soporte acepte la solicitud.
  - Pages vuelve a desplegar `main` después del push forzado. Como `docs/` no cambia, el sitio debería quedar igual, pero hay que verificarlo.
- **Requiere:** tu autorización expresa para el push forzado.

### Opción C: repositorio nuevo y limpio

- **Qué es:**
  1. crear un repositorio público nuevo con un solo commit inicial del estado actual de `main` (ya sin el domicilio);
  2. mover allí el dominio de Pages;
  3. dejar el repositorio actual como archivo privado (sin Pages).
- **Ventajas:** gratuito, y el historial público queda limpio desde el primer día.
- **Riesgos:**
  - **Interrumpe el servicio:** el dominio personalizado solo puede estar en un repositorio a la vez. Al moverlo, GitHub vuelve a emitir el certificado HTTPS, y el sitio puede quedar sin HTTPS o sin servicio desde minutos hasta horas.
  - Se pierde el historial público de cambios, aunque queda en el archivo privado.
  - Hay que reconfigurar GitHub Actions.
- No cumple tu condición de no interrumpir GitHub Pages, por eso no la recomiendo.

## Recomendación

1. **Primero, ocultar el domicilio y el correo personal en Nextdoor.** Es la exposición más visible y no tiene costo técnico.
2. **Después, la Opción A.** Es la única que oculta el historial al público sin reescribirlo, sin push forzado, sin interrumpir Pages y sin perder trabajo. Es reversible.
3. La Opción B solo se justificaría si el repositorio tiene que seguir siendo público.

**Decisiones que necesito de ti:** cuál opción eliges y, en el caso de la A, confirmar que contratarás GitHub Pro antes del cambio de visibilidad. No haré ningún cambio de visibilidad, de historial ni de push forzado sin tu autorización expresa.
