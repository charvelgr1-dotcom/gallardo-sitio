# Ciudad de origen: qué hace el sitio y qué le faltaría a CrewDay

Fase 3.7 (navegación local). Documento separado, como pide el punto 7 del prompt: **no se cambió CrewDay** desde este repositorio.

## Qué hace el sitio (implementado y probado)

Cuando alguien entra a una página local, el sitio guarda en la pestaña (sessionStorage, se borra al cerrarla) un objeto `gl-origen`:

```json
{
  "origin_city": "Newark",
  "origin_state": "DE",
  "landing_page": "/service-areas/newark-de/",
  "origin_division": "Lawn Care",
  "selected_service": "Aeration & Overseeding",
  "conversion_page": "/get-an-estimate/lawn-care/"
}
```

Reglas:
- `origin_city`, `origin_state` y `landing_page` solo salen de una página local. Si el visitante abre otra ciudad, esa pasa a ser la ciudad de origen (cambio manual de ciudad).
- `origin_division` se actualiza al visitar Lawn Care, Lawn Mowing, Aeration & Overseeding, Landscaping, Property Cleanup, Fence Solutions o Hardscaping.
- `selected_service` se actualiza en páginas de servicio específicas (Lawn Mowing, Aeration & Overseeding, Property Cleanup, Snow Removal). Las páginas principales de división no lo cambian.
- `conversion_page` se fija en las páginas `/get-an-estimate/...`.
- La ciudad de origen **no es la dirección del trabajo**: el sitio no llena ni cambia ningún campo de la forma. Lo que el cliente escribe en City/State/ZIP siempre manda.
- Sin parámetros en la URL, sin localStorage, sin cookies, sin nombre, correo ni teléfono. Si alguien llega directo a la forma, no se inventa ciudad.
- A Google Analytics solo va con analítica permitida (sin GPC y sin rechazo en Cookie Preferences): `origin_city` y `origin_state` en `estimate_click`, `click_to_call` y `division_click`, y el objeto completo en `generate_lead`.

En las páginas de estimado, cuando carga la forma de CrewDay, el sitio le manda el objeto por `postMessage` solo al origen `https://gallardo-crewday.netlify.app`:

```js
{ crewday: "atribucion", datos: { origin_city, origin_state, landing_page, origin_division, selected_service, conversion_page } }
```

Hoy CrewDay ignora ese mensaje, así que no se pierde nada ni falla nada.

## Qué le faltaría a CrewDay (propuesta, no hecha)

Revisado en el repositorio de CrewDay (rama crewday-lite) el 22/12/2026:
- `apps/crewday-lite/solicitud/index.html` solo lee `?c=` y manda `pagina` = `document.referrer` (por la política del navegador, normalmente solo llega el dominio).
- `supabase/functions/forma/index.ts`, acción `mandar`, guarda `respuestas` (JSON) con la solicitud.

Cambio mínimo sugerido, sin tablas ni columnas nuevas:
1. En la forma: escuchar `message` del padre solo si `ev.origin` es `https://www.gallardolandscape.com` (o el dominio configurado de la compañía), aceptar únicamente esas seis llaves, texto de hasta 80 caracteres, y enviarlo como `origen` en `mandar`.
2. En la función `forma`: validar de nuevo (lista cerrada de llaves, largo máximo) y guardarlo dentro de `respuestas.origen`.
3. En la oficina: mostrar "Llegó desde: Newark, DE · Lawn Care" en la solicitud, separado de la dirección del trabajo.
4. Más adelante, para "ventas por mercado": un reporte que agrupe solicitudes, cotizaciones aprobadas y facturas por `respuestas.origen.origin_city`.

Ese cambio se hace en el chat de CrewDay, con sus reglas (multi-compañía, nada fijo de Gallardo, pruebas y `npm run check`).
