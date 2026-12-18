# Instrucciones para Claude en este repositorio

Sitio público de Gallardo Landscaping LLC (www.gallardolandscape.com), generado con `build.py` y publicado desde `docs/`.

## Reglas permanentes

- Antes de modificar el sitio, lee y aplica [SEO-RULES.md](SEO-RULES.md). Es la regla permanente de SEO, contenido, rastreo, diseño y control de calidad.
- La web pública se escribe en inglés estadounidense. La documentación de cambios y pruebas se escribe en español.
- Edita `build.py`, nunca `docs/` a mano. Regenera con `python3 build.py` y, para vista previa local, `python3 build.py vista` (escribe `vista-previa/`, ignorada por git).
- Trabaja en una rama de prueba. No publiques en producción sin autorización explícita.
- Conserva la identidad visual (colores, tipografía, mascotas, perro de la portada en escritorio) y las integraciones actuales: formulario de estimado (CrewDay), enlace de cliente (Jobber), teléfono y correo vigente.
- No modifiques CrewDay ni el estimador de propiedades desde este repositorio.
