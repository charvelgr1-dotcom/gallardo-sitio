"""Ajustes técnicos del generador. Los datos del negocio viven en contenido/."""
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = "/img/"  # fotos, mascotas y logotipo; se copian desde fotos/ a docs/img/

# Medición GA4. El ID nunca se escribe en el código: se toma de la variable de entorno
# GA4_MEASUREMENT_ID (formato G-XXXXXXXXXX). Sin variable, las páginas no cargan gtag.
GA4_ID = os.environ.get("GA4_MEASUREMENT_ID", "").strip()
if GA4_ID and not re.fullmatch(r"G-[A-Z0-9]{6,12}", GA4_ID):
    raise ValueError("GA4_MEASUREMENT_ID tiene formato inválido; se espera G-XXXXXXXXXX")
