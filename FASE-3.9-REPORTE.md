# Fase 3.9: formulario general de estimados

Estado: en rama `fase-3.9-formulario-general`, sin publicar.

## Qué cambió en este repositorio
- `/get-an-estimate/` abre la forma General por pasos de CrewDay (`gallardo-landscaping-general`), con el mismo funcionamiento que las cuatro especializadas.
- Solo esa página le dice a CrewDay de qué página del sitio llegó el cliente y, si era de ciudad, cuál. No va a la medición.
- `generate_lead`, la página de gracias, el título, la descripción y el H1 quedan iguales. Ninguna otra página de `docs/` cambia.

## Orden para publicar
1. Subir CrewDay (forma, función del servidor y migración `20261223100000_solicitud_sin_repetir.sql`).
2. En CrewDay, Settings → Forma de solicitud: crear la General y prenderla.
3. Comprobar que abre; después fusionar esta rama. Antes de eso la página mostraría una forma que no existe.

## Regresar atrás
Volver `enlaces.formulario` en `contenido/negocio.json` a `gallardo-landscaping` y regenerar. La forma anterior no se borra.

## Pendiente de decidir
La página de Snow Removal lleva a esta forma, que no ofrece Snow Removal: hoy esos clientes tendrían que escoger "Other / Not sure".
