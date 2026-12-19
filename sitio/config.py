"""Ajustes técnicos del generador. Los datos del negocio viven en contenido/."""
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = "/img/"  # fotos, mascotas y logotipo; se copian desde fotos/ a docs/img/

# Medición GA4 (Fase 3.2). Fuente central: contenido/analitica.json.
# La variable de entorno GA4_MEASUREMENT_ID la sustituye si existe ("off" la desactiva).
import json as _json

with open(os.path.join(RAIZ, "contenido", "analitica.json"), encoding="utf-8") as _f:
    ANALITICA = _json.load(_f)

_env = os.environ.get("GA4_MEASUREMENT_ID")
if _env is not None and _env.strip():
    GA4_ID = "" if _env.strip().lower() == "off" else _env.strip()
else:
    GA4_ID = ANALITICA["ga4"]["measurement_id"].strip() if ANALITICA["ga4"].get("activo") else ""
if GA4_ID and not re.fullmatch(r"G-[A-Z0-9]{6,12}", GA4_ID):
    raise ValueError("El Measurement ID de GA4 tiene formato inválido; se espera G-XXXXXXXXXX")
GA4_RESPETAR_GPC = bool(ANALITICA["privacidad"].get("respetar_gpc", True))
GA4_SIGNALS = bool(ANALITICA["privacidad"].get("google_signals", False))
GA4_ANUNCIOS = bool(ANALITICA["privacidad"].get("personalizacion_anuncios", False))
