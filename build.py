"""Genera el sitio.

Uso:
  python3 build.py                          genera docs/ (publicación)
  python3 build.py vista                    genera vista-previa/ (uso local)
  python3 build.py --contenido DIR --salida DIR   pruebas: otro contenido y otra salida

Si hay errores de contenido, no se escribe nada y el proceso termina con código 1.
Los datos ficticios ("ficticio": true) solo pueden generarse fuera de docs/ y vista-previa/.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sitio.config import RAIZ  # noqa: E402
from sitio.paginas import PAGINA_404, construir, CONTENIDO  # noqa: E402
from sitio.salida import escribir_sitio, ErrorPrivacidad  # noqa: E402
from sitio.contenido import cargar_registros, Informe  # noqa: E402


def _ficticios(carpeta):
    informe = Informe()
    return [o for o, r in cargar_registros(carpeta, informe) if isinstance(r, dict) and r.get("ficticio")]


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("modo", nargs="?", choices=["vista"], help="vista: genera vista-previa/")
    p.add_argument("--contenido", default=CONTENIDO)
    p.add_argument("--salida")
    a = p.parse_args(argv)
    salida = a.salida or os.path.join(RAIZ, "vista-previa" if a.modo == "vista" else "docs")
    publico = [os.path.join(RAIZ, "docs"), os.path.join(RAIZ, "vista-previa")]
    destino_publico = any(os.path.abspath(salida).startswith(os.path.abspath(d)) for d in publico)

    fict = _ficticios(a.contenido)
    if fict and destino_publico:
        print("ERROR: hay datos ficticios; no se pueden generar en docs/ ni en vista-previa/:", ", ".join(fict))
        return 1

    registro, meta, informe = construir(a.contenido)
    for aviso in informe.avisos:
        print("AVISO:", aviso)
    if informe.errores:
        for e in informe.errores:
            print("ERROR:", e)
        print(f"Build cancelado: {len(informe.errores)} error(es) de contenido.")
        return 1
    try:
        n = escribir_sitio(salida, registro, PAGINA_404, meta, vista=a.modo == "vista")
    except ErrorPrivacidad as err:
        print("ERROR de privacidad: la salida contiene datos de domicilio. No se escribió nada.", err)
        return 1
    print("ok", n, "páginas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
