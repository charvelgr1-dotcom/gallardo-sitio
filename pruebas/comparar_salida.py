"""Compara dos carpetas generadas ignorando solo los espacios entre etiquetas.

Uso: python3 pruebas/comparar_salida.py <carpeta_antes> <carpeta_despues>
Muestra, por archivo, si es igual o qué bloques cambiaron (sin ruido de saltos de línea).
"""
import difflib
import os
import re
import sys


def normalizar(texto):
    texto = re.sub(r">\s+<", "><", texto)
    return re.sub(r"[ \t]+", " ", texto).replace("\n", "")


def archivos(raiz):
    for dp, _, fs in os.walk(raiz):
        for f in fs:
            yield os.path.relpath(os.path.join(dp, f), raiz)


def comparar(antes, despues):
    a, d = set(archivos(antes)), set(archivos(despues))
    resultado = {"solo_antes": sorted(a - d), "solo_despues": sorted(d - a), "distintos": [], "iguales": 0}
    for rel in sorted(a & d):
        pa, pd = os.path.join(antes, rel), os.path.join(despues, rel)
        if rel.endswith((".html", ".xml", ".txt")):
            ta = normalizar(open(pa, encoding="utf-8", errors="replace").read())
            td = normalizar(open(pd, encoding="utf-8", errors="replace").read())
            if ta == td:
                resultado["iguales"] += 1
                continue
            sa, sd = re.split(r"(?=<)", ta), re.split(r"(?=<)", td)
            cambios = [l for l in difflib.unified_diff(sa, sd, lineterm="", n=0) if l[:1] in "+-" and l[:3] not in ("---", "+++")]
            resultado["distintos"].append((rel, cambios))
        else:
            if open(pa, "rb").read() == open(pd, "rb").read():
                resultado["iguales"] += 1
            else:
                resultado["distintos"].append((rel, ["(binario distinto)"]))
    return resultado


if __name__ == "__main__":
    r = comparar(sys.argv[1], sys.argv[2])
    print(f"Iguales: {r['iguales']}. Distintos: {len(r['distintos'])}. Solo antes: {r['solo_antes']}. Solo después: {r['solo_despues']}")
    for rel, cambios in r["distintos"]:
        print(f"\n== {rel} ({len(cambios)} fragmentos distintos)")
        for c in cambios[:12]:
            print("  ", c[:160])
