# Fase 3.7 · Service Areas y páginas de Newark, Wilmington y West Chester

Estado: publicación autorizada por el propietario el 22 de diciembre de 2026 (PR 21).

## Qué se agregó
- `/service-areas/`, `/service-areas/newark-de/`, `/service-areas/wilmington-de/` y `/service-areas/west-chester-pa/`, con canonical propia, migas y entrada en el sitemap. Sin entidades nuevas de empresa.
- Mapa propio (SVG) hecho al construir el sitio: condados del U.S. Census Bureau y puntos aproximados de GeoNames (CC BY 4.0). Sin claves, sin geolocalización, sin servicios externos. Funciona sin JavaScript y tiene una lista equivalente.
- Mascota de la camioneta solo en Service Areas. El logo de la puerta no era el oficial: se reemplazó por `fotos/logo.png`. La gorra no se tocó.
- Enlace "Service Areas" en el menú del celular, en el menú de computadora desde 1340 px y en todos los pies. Entre 981 y 1339 px no cabe en la barra y queda en el pie. Desde 1340 px la cabecera es 130 px más ancha.
- Las ciudades mencionadas en las secciones de cobertura enlazan a su página.

## Archivos
- Nuevos: `sitio/cobertura.py`, `contenido/mapa-cobertura.json`, `contenido/ciudades/*.json`, `contenido/paginas/service-areas.json`, `herramientas/generar_mapa.mjs`, `fotos/camioneta-gallardo-*.webp`, `pruebas/test_cobertura.py`, `pruebas/util_cobertura.py`, `pruebas/navegador/cobertura.mjs`.
- Modificados: `sitio/` (bloques, contenido, divisiones, esquema, plantilla, páginas, estilo.css), `contenido/zonas.json`, pruebas existentes, guías y `docs/` generado.

## Resultados
- 326 pruebas unitarias, validación estructural sin problemas, 99 pruebas funcionales, 83 de divisiones y 272 comprobaciones nuevas (375 a 1440 px, teclado, foco, contraste, mapa, sin JavaScript, destinos, teléfono y medición simulada). Ninguna solicitud real enviada.
- Lighthouse móvil, una ejecución local por página: rendimiento 99 a 100; accesibilidad, buenas prácticas y SEO 100. Falta la mediana de tres.
- Entre 981 y 1159 px el botón de la cabecera se parte en dos líneas. Ya pasaba antes de esta fase.

## Fuentes de los datos locales (consultadas el 22/12/2026)
DNREC (residuos de jardín), City of Newark (Green Wednesday), City of Wilmington (solicitud de permiso), New Castle County (preguntas y hoja de cercas), West Chester Borough (residuos de jardín). Revisar una vez al año.

## Pendiente
- Un trabajo local autorizado (foto, servicio y mes) por ciudad. No hay ninguno verificable de estas tres.
- West Chester no enlaza Hardscaping porque no hay material local.
- Fase 3.10: los formularios no reciben la ciudad de origen; el general no ofrece cercas, por eso Wilmington usa el de Fencing.

## Cómo revertir
Antes de publicar: cerrar el PR y borrar la rama. Después de publicar: revertir el commit de fusión y volver a generar con `python3 build.py`.

## Fotos por ciudad (23 de diciembre de 2026)
El propietario clasificó las fotos por ciudad y autorizó publicar 24: foto principal en cada ciudad, miniatura en Service Areas y galería local (`galeria_zona` en `sitio/cobertura.py`, archivos en `fotos/trabajos/`). Dos quedaron fuera: GL-105 (se lee el nombre y teléfono de otra empresa) y GL-031 (la máquina no coincide con el servicio indicado). Los mosaicos de privacidad se conservaron, GL-038 se recortó y ningún archivo lleva metadatos.

## West Chester rehecha (23 de diciembre de 2026)
Encabezado general, seis servicios con los iconos de la portada, cuatro proyectos explicados, calendario por temporada, pasos del estimado, siete preguntas y tres reseñas verificadas (sin decir que son de West Chester). Landscaping, Lawn Mowing y Property Cleanup ahora también mencionan y enlazan West Chester. La foto principal usa recortes ligeros.

## Newark y Wilmington rehechas (23 de diciembre de 2026)
Mismo orden que West Chester, con textos, proyectos, calendario y preguntas propios. Newark: cinco proyectos y una galería de seis fotos. Wilmington: cinco proyectos, tres con dos momentos de la obra. El dato de permisos de Wilmington y New Castle County viene de las fuentes oficiales citadas arriba.

## Nueve ciudades nuevas (23/12/2026)

- Páginas nuevas: Oxford, Chadds Ford, West Grove, Landenberg, Kennett Square (PA); Hockessin, Greenville, Bear y Elsmere (DE). Total: 12 ciudades.
- Cada página tiene texto, preguntas y fotos propias. Ninguna foto se repite entre ciudades.
- Donde no hay fotos con ubicación confirmada (West Grove, Landenberg, Kennett Square, Hockessin y Greenville) la página dice que las fotos son de otros trabajos de la zona de servicio. Nunca se afirma que se hicieron en esa ciudad.
- Las 12 páginas nombran tres o cuatro pueblos vecinos sin página propia, en una frase y sin repetirlos.
- El mapa muestra 12 ciudades con etiquetas y líneas que no se enciman.
- Fotos sin metadatos; se taparon rostros y modelos de máquina, y se recortaron una placa y una matrícula.
- Pruebas: 329 unitarias, 1137 de cobertura, 99 funcionales y 83 de divisiones, todas correctas.
- Oxford muestra también un deck, con una frase corta. Los decks no son un servicio principal: no llevan icono, página ni lugar en el menú (decisión del propietario).

- Refuerzo con fotos del Lote 1: West Grove, Landenberg, Kennett Square y Greenville pasan a cuatro trabajos, Hockessin y Elsmere a tres. Son 13 fotos nuevas, sin ciudad atribuida, con rostros y números de casa tapados o recortados.

## Fase 3.8: Our Work (23/12/2026)

- Página `/our-work/` con 31 trabajos de `contenido/galeria.json` y filtros All Projects, Lawn Care, Landscaping, Fencing, Hardscaping y Property Cleanup. Sin JavaScript se ven todos. `/our-work/#fencing` abre un servicio directo.
- "Our Work" (menú), el enlace de la portada y "See our work" (página de gracias) llevan a la galería. La página de Landenberg conserva su URL y se enlaza desde ahí.
- La ciudad solo aparece cuando está confirmada, y enlaza a su página. Cada trabajo lleva al formulario de su división.
- Se taparon o recortaron números de casa, una placa, un modelo de máquina y rostros. Quedaron fuera las fotos con datos de otras empresas.
- Ajustes del propietario (23/12/2026): nuevo orden de los primeros seis trabajos y otra foto de portada; filtros en varias filas en el celular; filtro Transformations con los nueve trabajos de dos fotos; foto del equipo con la cabeza completa y nota de que no es la propiedad; última tarjeta centrada cuando queda sola.
- Pendiente para la siguiente fase (requiere cambiar el formulario, fuera de este repositorio): "Get a Similar Estimate" abre el formulario de la división correcta, pero no transmite qué trabajo eligió el cliente. Propuesta: el botón agrega el identificador del trabajo (por ejemplo `?project=fencing-01`), la página de estimado lo pasa al formulario solo si está en `contenido/galeria.json`, y el formulario lo guarda con la solicitud y lo muestra a la oficina con su título y enlace. Nunca lleva datos personales.
- La foto del equipo en Lawn Care, Lawn Mowing y Landenberg usa la misma versión con el modelo de la máquina tapado.
