"""Fotos de trabajos en las páginas de servicio (30 dic 2026)."""
import json
import os
import re
import struct
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIUDAD = {"003": "Newark", "117": "Wilmington", "094": "Wilmington", "149": "West Chester", "080": "Wilmington", "154": "Bear", "192": "Newark",
          "194": "Middletown", "108": "Chadds Ford", "247": "Newark", "118": "Oxford", "187": "Oxford", "163": "Newark", "246": "Chadds Ford",
          "166": "Chadds Ford", "038": "Newark", "177": "Chadds Ford", "204": "Newark", "121": "Newark", "054": "West Chester", "105": "Newark",
          "160": "West Chester", "087": "Newark", "034": "Wilmington", "031": "Newark"}


def webp(ruta):
    """Medidas y bloques de un WebP con la biblioteca estándar (la máquina de GitHub no tiene PIL)."""
    with open(ruta, "rb") as f:
        b = f.read()
    assert b[:4] == b"RIFF" and b[8:12] == b"WEBP", ruta
    i, tipos, medida = 12, [], None
    while i + 8 <= len(b):
        t, n = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        d = b[i + 8:i + 8 + n]
        tipos.append(t)
        if t == b"VP8 ":
            medida = [struct.unpack("<H", d[6:8])[0] & 0x3FFF, struct.unpack("<H", d[8:10])[0] & 0x3FFF]
        elif t == b"VP8L":
            v = struct.unpack("<I", d[1:5])[0]
            medida = [(v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1]
        i += 8 + n + (n & 1)
    return medida, tipos


class FotosServicios(unittest.TestCase):
    def setUp(self):
        self.fotos = {}
        carpeta = os.path.join(RAIZ, "contenido", "servicios")
        for a in os.listdir(carpeta):
            with open(os.path.join(carpeta, a), encoding="utf-8") as f:
                self.fotos[a[:-5]] = [x for s in json.load(f)["secciones"] for x in s.get("fotos", [])]

    def test_cada_servicio_tiene_fotos_sin_repetir(self):
        for p, fs in self.fotos.items():
            ids = [f["id"] for f in fs]
            self.assertTrue(ids, p)
            self.assertEqual(len(ids), len(set(ids)), p)

    def test_archivos_medidas_y_metadatos(self):
        for f in (f for fs in self.fotos.values() for f in fs):
            for t in ("sm", "lg"):
                medida, tipos = webp(os.path.join(RAIZ, "fotos", "trabajos", f"{f['id']}-{t}.webp"))
                self.assertFalse({b"EXIF", b"XMP "} & set(tipos), f["id"])
                if t == "sm":
                    self.assertEqual(medida, f["sm"])
            self.assertGreater(len(f["alt"]), 15)

    def test_ciudad_solo_si_esta_confirmada(self):
        for f in (f for fs in self.fotos.values() for f in fs):
            m = re.search(r" in ([A-Z][A-Za-z ]+), (PA|DE)$", f["pie"])
            if m:
                self.assertEqual(CIUDAD.get(f["id"][3:]), m.group(1), f["id"])

    def test_visor_una_vez_por_pagina(self):
        for p in ["index.html"] + [f"{x}/index.html" for x in self.fotos]:
            with open(os.path.join(RAIZ, "docs", p), encoding="utf-8") as f:
                self.assertEqual(f.read().count('class="luz"'), 1, p)


if __name__ == "__main__":
    unittest.main()
