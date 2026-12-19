# Ajuste visual: iconos de servicios en la portada

Rama: `ajuste-iconos-servicios-home`, derivada de `main` (`4ac9562`, versión publicada). Es independiente de la Fase 2.3 (que sigue sin fusionar) y no se cruza con ella.

Estado: **listo para aprobación visual. No publicado. No fusionado.**

## Qué cambió

- Portada: las 6 tarjetas de "Services offered" usan los iconos nuevos. El perrito del hero queda igual y es la única mascota de la portada.
- Páginas de servicios: sin cambios; cada una conserva su mascota.
- `contenido/portada-servicios.json`: `home_icon` y `service_mascot` por servicio, más los iconos sin usar (Property Cleanup y Get an Estimate). No se crearon tarjetas nuevas.
- Originales PNG en `fotos-originales/iconos-servicios/` (no se publican). WebP cuadrados de 150 y 300 px, recortados al dibujo con el mismo margen y sin deformar, fondo transparente.
- Las tarjetas mantienen diseño, enlaces y efecto hover. El icono es decorativo (`alt=""`), porque el nombre del servicio ya está en el título.

## Peso de las imágenes de servicios en la portada

| Pantalla | Antes (mascotas) | Ahora (iconos) |
|---|---|---|
| 1x | 233 KB | 66 KB |
| 2x | 233 KB | 192 KB |
| 3x | 545 KB | 192 KB |

Lighthouse (mediana de 3, portada): móvil 100/100/100/100 en ambas versiones, LCP 1,48 s → 1,47 s, peso total 380 KB → 340 KB. Escritorio 100/100/100/100, LCP 0,50 s → 0,48 s, peso total 420 KB → 253 KB. CLS 0 en todos los casos.

## Pruebas

- Unitarias: 101 de 101 (87 anteriores + 14 nuevas en `pruebas/test_iconos_portada.py`).
- Navegador: 32 de 32 (4 nuevas: una sola mascota visible y 6 iconos cargados, cuadrados y dentro de su tarjeta, a 1280 y 390 px).
- Validación del sitio: sin problemas.
- Comparación con `main`: solo cambian `index.html` y `estilo.css`; las otras 54 salidas son idénticas. Título, descripción, H1, canonical, sitemap y URLs sin cambios.

## Archivos

Nuevos: `contenido/portada-servicios.json`, `fotos/icono-*-150.webp` y `fotos/icono-*-300.webp` (16), `fotos-originales/iconos-servicios/*.png` (8), `pruebas/test_iconos_portada.py`, `AJUSTE-ICONOS-REPORTE.md`.
Modificados: `sitio/paginas/inicio.py`, `sitio/contenido.py`, `sitio/paginas/__init__.py`, `sitio/recursos/estilo.css`, `pruebas/navegador/funcional.mjs`, `CONTENT-GUIDE.md`, y `docs/` regenerado.
