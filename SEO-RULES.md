# Gallardo Landscaping LLC · Reglas permanentes del sitio

Lee este archivo antes de modificar el sitio. Aplica estas reglas a las cinco fases. La web pública se escribe en inglés estadounidense. Documenta los cambios y las pruebas en español.

## Antes de cambiar una página

- Identifica el componente fuente, las rutas afectadas y la configuración de publicación. Trabaja en una rama de prueba. No cambies producción, DNS, correo ni cuentas desde la rama.
- Registra la URL final, código HTTP, title, descripción, canonical, directivas de indexación, H1, datos estructurados y enlaces principales. Conserva una captura móvil y otra de escritorio. Compara con la versión candidata.
- Conserva las URL públicas. Si una migración es inevitable, prepara el mapa de redirecciones permanentes uno a uno, actualiza enlaces y sitemap y comprueba que no haya cadenas ni bucles.

## Contenido y búsqueda local

- Define una intención por página. Escribe un title y una descripción específicos, un H1 claro y subtítulos jerárquicos. Incluye la ubicación donde ayude al lector. Evita repetir listas de ciudades.
- Publica páginas locales solo con cobertura confirmada y contenido propio. No inventes precios, plazos, reseñas, oficinas, seguros ni cifras. Usa fotos autorizadas sin datos privados.
- Conserva el contenido principal y los enlaces en HTML rastreable. Usa enlaces con href real, etiquetas descriptivas y formularios con etiquetas visibles.
- Mantén una identidad coherente de Gallardo Landscaping LLC en el sitio y sus datos estructurados. Reutiliza un identificador estable para la empresa. Verifica teléfono, dirección pública, horarios, logo y cobertura. Evita entidades duplicadas y puntuaciones de reseñas propias en el marcado.

## Rastreo y publicación

- Revisa que cada página pública indexable tenga una canonical absoluta coherente con su URL final. La portada pública de referencia es https://www.gallardolandscape.com/ . Verifica el dominio preferido antes de cambiarlo.
- Incluye en el sitemap solo URLs canónicas, indexables y con respuesta 200. Comprueba robots.txt, meta robots y X-Robots-Tag en producción. Mantén privadas las vistas de prueba y los portales de clientes.
- Los formularios, el teléfono y los enlaces a clientes deben seguir funcionando. No alteres consentimientos, textos legales o integraciones como efecto secundario de un cambio visual.

## Diseño y velocidad

- Reutiliza colores, tipografía, espaciados y botones. Respeta el foco visible, navegación por teclado, contraste y preferencias de movimiento reducido. Evita desplazamiento horizontal.
- Sirve imágenes adaptables con dimensiones reservadas, WebP o AVIF cuando convenga y texto alternativo según su función. Usa alt vacío para decoración. No uses carga diferida en la imagen principal visible. Prioriza solo el recurso crítico identificado al medir.
- Evita scripts duplicados y dependencias pesadas. Mantén disponibles el contenido y el teléfono si falla una integración externa.

## Control de calidad

- Comprueba enlaces internos, canonical, títulos duplicados y errores de datos estructurados. Revisa las rutas del sitemap y las rutas nuevas. Prueba navegación, teléfono y acceso al formulario sin enviar solicitudes reales.
- Mide con el mismo entorno antes y después. Objetivos de Lighthouse móvil de 90 en rendimiento, 95 en accesibilidad y buenas prácticas y 100 en SEO. Registra la mediana de tres ejecuciones en las plantillas afectadas.
- Objetivos de campo al percentil 75 por dispositivo cuando haya datos disponibles — LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1. Distingue mediciones de laboratorio y datos reales. Marca como pendiente todo lo que no se haya podido comprobar.
- Entrega diferencias por URL, resultados, excepciones y pasos de reversión. Después de publicar con autorización, controla indexación, consultas, clics y solicitudes orgánicas. Las puntuaciones técnicas no garantizan posiciones.
