# Fase 2.4: Seguro, confianza y profesionalismo

Rama: `fase-2-4-confianza`, derivada de `main` (`23f2ecf`, que ya incluye todas las fases publicadas).

Estado: **completada en la rama, lista para revisión. No publicada. No fusionada. CrewDay sin cambios. Fase 2.5 no iniciada.**

## Qué se ve hoy

- **About Us:** "Your Property. Our Responsibility." con el texto introductorio y tres indicadores: Family-Owned & Operated, Clear Estimates y Locally Operated.
- **Portada, Fence y Landscaping:** franja compacta con los mismos tres indicadores (icono y título).
- **Oculto hasta confirmar el seguro:** el indicador "Insured Business" y la sección "Need a Certificate of Insurance?". La vigencia del seguro de responsabilidad general no está confirmada, así que `cred-general-liability` está en `pending`. La sección del certificado también depende de esa credencial: ofrecer un certificado implicaría afirmar que hay seguro.
- Se generó una vista previa (fuera del sitio) de cómo se verá cuando el seguro esté verificado: 4 indicadores y el botón "Request a Certificate of Insurance", que abre un correo a gallardoserviceL@gmail.com con el asunto "Certificate of Insurance Request".

## Decisiones

- Lawn Mowing y Property Cleanup no llevan la franja compacta, para no repetirla en todas las páginas. Se eligieron Fence y Landscaping por ser proyectos de mayor valor.
- No se agregaron registros de workers' compensation, registro mercantil, registros de contratista, certificaciones ni membresías: no hay datos confirmados. Los tipos están listos para cuando existan.

## Privacidad (reporte)

| Regla | Cómo se cumple |
|---|---|
| Sin números de póliza, límites, costos, primas, deducibles, documentos, beneficiarios, identificaciones fiscales ni datos bancarios | El validador rechaza esos campos en el archivo público; una prueba revisa que no aparezcan en el HTML |
| Sin fechas de vencimiento públicas | Solo en la fuente privada fuera del repositorio; los avisos no incluyen la fecha (probado) |
| Sin documentos en el repositorio | No hay campos de archivo para documentos de seguro; `.gitignore` excluye la fuente privada |
| Sin "Fully Insured", "Licensed & Bonded", "Certified Professionals" | El validador las rechaza; una prueba revisa todo el HTML |
| Sin licencias, certificaciones, garantías o membresías inventadas | Ninguna publicada |
| Regla permanente | Agregada a `CLAUDE.md` y documentada en `CONTENT-GUIDE.md` |

## Pruebas

- Unitarias: **144 de 144** (126 anteriores + 18 nuevas en `pruebas/test_credenciales.py`). Cubren credenciales pendientes, vencidas (por estado y por fuente privada), `hidden` y ocultas; visibles cuando están verificadas; dependencias del indicador y del certificado; enlace `mailto` con asunto; campos privados y frases prohibidas; referencias inexistentes; avisos a 60, 30 y 7 días sin fecha; rechazo de una fuente privada dentro del repositorio; distribución por página y ausencia de datos privados.
- Navegador: **37 de 37** (2 nuevas: tarjetas completas y franja compacta dentro de 390 px).
- Validación del sitio: sin problemas.

## Lighthouse (mediana de 3, base = `main` publicado)

| Página | Dispositivo | Base | Nueva | LCP base | LCP nueva | CLS |
|---|---|---|---|---|---|---|
| / | móvil | 100/100/100/100 | 100/100/100/100 | 1,54 s | 1,52 s | 0,000 |
| /about-us/ | móvil | 100/100/100/100 | 100/100/100/100 | 1,47 s | 1,43 s | 0,000 |
| /fence-solution/ | móvil | 99/100/100/100 | 99/100/100/100 | 1,70 s | 1,72 s | 0,000 |
| / | escritorio | 100/100/100/100 | 100/100/100/100 | 0,48 s | 0,50 s | 0,000 |
| /about-us/ | escritorio | 100/100/100/100 | 100/100/100/100 | 0,43 s | 0,43 s | 0,000 |

## Verificaciones pendientes

1. **Seguro de responsabilidad general:** confirmar que está vigente para mostrar "Insured Business" y la solicitud de certificado.
2. **"Clear Estimates … with clearly defined services and pricing":** confirmar que todos los estimados detallan servicios y precios.
3. **Otras credenciales** (workers' compensation, registro de la LLC, registros de contratista de PA o DE, certificaciones, membresías): enviar solo lo que se pueda respaldar.
4. **Correo del negocio:** sigue marcado como "confirmado temporalmente"; el botón del certificado lo usa.

## Archivos

- Nuevos: `contenido/credenciales.json`, `sitio/credenciales.py`, `pruebas/test_credenciales.py`, `FASE-2.4-REPORTE.md`.
- Modificados: `sitio/bloques.py`, `sitio/componentes.py` (iconos `doc` y `pin`), `sitio/contenido.py`, `sitio/paginas/__init__.py`, `sitio/paginas/inicio.py`, `sitio/recursos/estilo.css`, `contenido/paginas/about-us.json`, `contenido/servicios/fence-solution.json`, `contenido/servicios/landscaping.json`, `pruebas/navegador/funcional.mjs`, `.gitignore`, `CLAUDE.md`, `CONTENT-GUIDE.md`, `ARCHITECTURE.md` y `docs/` regenerado.
