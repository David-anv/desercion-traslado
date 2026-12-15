"""Ejecuta todo el análisis en orden. Uso: python run_all.py

Por defecto usa los datos sintéticos de data/synthetic. Para los datos reales:
  DT_DATA_DIR=/ruta/a/datos_reales python run_all.py
"""
import runpy, sys, time
from pathlib import Path

SRC = Path(__file__).resolve().parent / 'src'
PASOS = ['01_analisis_principal.py', '02_descriptivos.py', '03_contexto_demre.py', '04_bases_biplot.py', '05_biplots.py',
         '06_analisis_complementarios.py', '08_sensibilidad_estimacion.py']

for paso in PASOS:
    t = time.time(); print(f'\n=== {paso} ===', flush=True)
    sys.argv = [str(SRC / paso)]
    runpy.run_path(str(SRC / paso), run_name='__main__')
    print(f'--- {paso} listo en {time.time() - t:.0f} s')
# 07: modelo multinivel en R (opcional: requiere R con lme4 y jsonlite)
import shutil, subprocess, os
sys.path.insert(0, str(SRC)); from config import OUTPUT_DIR
if shutil.which('Rscript'):
    print('\n=== 07_multinivel.R ===', flush=True)
    subprocess.run(['Rscript', str(SRC / '07_multinivel.R'), str(OUTPUT_DIR)], check=True)
else:
    print('\nAviso: no se encontró R; se omite 07_multinivel.R (Tabla S1, columna multinivel).')
print('\nResultados en la carpeta outputs/')
