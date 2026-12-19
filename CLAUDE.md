# Instrucciones para Claude en este repositorio

Sitio público de Gallardo Landscaping LLC (www.gallardolandscape.com), generado con `build.py` y publicado desde `docs/`.

## Reglas permanentes

- Antes de modificar el sitio, lee y aplica [SEO-RULES.md](SEO-RULES.md). Es la regla permanente de SEO, contenido, rastreo, diseño y control de calidad.
- La web pública se escribe en inglés estadounidense. La documentación de cambios y pruebas se escribe en español.
- Edita `build.py`, nunca `docs/` a mano. Regenera con `python3 build.py` y, para vista previa local, `python3 build.py vista` (escribe `vista-previa/`, ignorada por git).
- Trabaja en una rama de prueba. No publiques en producción sin autorización explícita.
- Conserva la identidad visual (colores, tipografía, mascotas, perro de la portada en escritorio) y las integraciones actuales: formulario de estimado (CrewDay), enlace de cliente (Jobber), teléfono y correo vigente.
- No modifiques CrewDay ni el estimador de propiedades desde este repositorio.
- Privacidad empresarial (regla permanente, decisión del propietario, Fase 2.2): no publicar cantidad de empleados, cuadrillas, camiones, trailers, mowers ni maquinaria, modelos de maquinaria, cantidad de clientes, volumen exacto de servicios, ingresos, costos, márgenes, información financiera, metas internas ni información privada de clientes o de CrewDay. Aplica a contenido, HTML, JavaScript, JSON públicos, metadatos, JSON-LD, comentarios del código y recursos descargables. Las estadísticas públicas salen solo de `contenido/estadisticas.json`, con valores autorizados y verificados.
- Domicilio particular (regla permanente, decisión del propietario, Fase 3.3): no publicar la dirección residencial ni sus coordenadas en ninguna salida pública (páginas, pie, metadatos, JSON-LD, JSON, enlaces, imágenes). El sitio es un negocio de área de servicio: en su lugar se muestra "Serving Chester County, PA & New Castle County, DE". `contenido/negocio.json` → `privacidad.publicar_direccion` es `false`; el build falla si aparece un campo de dirección o si `sitio/privacidad.py` detecta una dirección postal, coordenadas o la huella del domicilio retirado. Nunca escribir el domicilio en pruebas, reportes ni comentarios; no enlazar perfiles externos que lo muestren.
