# Medición por ciudad y ciudad de origen

Estado: rama `medicion-ciudades`, hecha sobre la página publicada (main, PR 27). **Sin publicar.**

Reemplaza a la rama `fase-3-7-navegacion-local`, que quedó vieja: lo demás de esa fase (servicios por ciudad, fotos, Our Work) ya se publicó por otro camino. De ella solo se pasaron la medición y la ciudad de origen. No conviene fusionarla.

## Qué cambia
- **Eventos nuevos de GA4**, sin datos personales y solo con analítica permitida (sin GPC y sin rechazo en Cookie Preferences):
  - `service_area_view` al abrir una página de ciudad, con `service_area`, por ejemplo `newark-de`.
  - `division_click` al pasar de una ciudad a Lawn Care, Landscaping, Fence Solutions o Hardscaping desde el contenido, con `service_area` y `destination_division`. En ese clic no se manda también `service_click`.
  - `gallery_open` al abrir una foto de las galerías (ciudades y Our Work), con `gallery_page`.
- **Ciudad de origen de la sesión** (`gl-origen` en sessionStorage, se borra al cerrar la pestaña). Guarda:
  - la última página de ciudad visitada, por ejemplo `{"ciudad":"Newark, DE","pagina":"/service-areas/newark-de/"}`;
  - el último servicio visto, por ejemplo `"servicio":"lawn-mowing"`.

  La URL no cambia y no se guarda nombre, correo ni teléfono. Si alguien llega directo a la forma, no se inventa ciudad.
- `estimate_click` y `click_to_call` llevan `origin_city`. `generate_lead` lleva `origin_city` y `selected_service`.
- En el HTML solo cambian el atributo `data-gl-ciudad` en las páginas de ciudad y el script de medición, que es común a todas las páginas.

## Para CrewDay (cuando se fusione la Fase 3.9)
La forma General de la Fase 3.9 manda a CrewDay `{crewday:"origen", pagina, ciudad}` y saca la ciudad solo de la página anterior (`document.referrer`).

Con esta rama, la ciudad puede venir de la sesión aunque el cliente haya pasado por otras páginas antes de pedir estimado. Al fusionar las dos, en `_script_origen` de `sitio/paginas/sistema.py` se cambia una sola línea:

    ciudad:(m&&C[m[1]])||((window.glOrigen&&window.glOrigen().ciudad)||"")

El formato no cambia: CrewDay recibe el mismo dato de siempre.

## Comprobado
- Pruebas unitarias: 342 correctas, 4 de ellas nuevas en `pruebas/test_medicion_ciudades.py`.
- Navegador: `medicion-ciudades.mjs` nueva, 18/18. Las que ya existían siguen igual:
  - funcional 99/99;
  - divisiones 83/83;
  - cobertura 1165/1165;
  - galería 215/215.
- Ninguna petición real: gtag es de prueba y la forma de CrewDay queda bloqueada en las pruebas.

## Después de publicar
En GA4, registrar como dimensiones personalizadas `service_area`, `origin_city`, `destination_division` y `selected_service` para ver los informes por ciudad.

## Regresar atrás
Revertir el commit de fusión y regenerar con `python3 build.py`.
