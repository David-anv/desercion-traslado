"""Ejecuta todo el análisis en orden. Uso: python run_all.py

Por defecto usa los datos sintéticos de data/synthetic. Para los datos reales:
  DT_DATA_DIR=/ruta/a/datos_reales python run_all.py
"""
import runpy, sys, time
from pathlib import Path

SRC = Path(__file__).resolve().parent / 'src'
PASOS = ['01_analisis_principal.py', '02_descriptivos.py', '03_contexto_demre.py', '04_bases_biplot.py', '05_biplots.py']

for paso in PASOS:
    t = time.time(); print(f'\n=== {paso} ===', flush=True)
    sys.argv = [str(SRC / paso)]
    runpy.run_path(str(SRC / paso), run_name='__main__')
    print(f'--- {paso} listo en {time.time() - t:.0f} s')
print('\nResultados en la carpeta outputs/')
