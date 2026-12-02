"""Configuración común: rutas y parámetros del análisis.

Las rutas se pueden cambiar con variables de entorno, sin editar el código:
  DT_DATA_DIR    carpeta con los datos de entrada (por defecto: data/synthetic)
  DT_OUTPUT_DIR  carpeta de resultados (por defecto: outputs)
  DT_N_BOOT      réplicas bootstrap por conglomerados para la Figura 2 (por defecto: 300)
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.environ.get('DT_DATA_DIR', ROOT / 'data' / 'synthetic'))
OUTPUT_DIR = Path(os.environ.get('DT_OUTPUT_DIR', ROOT / 'outputs'))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

BASE_ANALISIS = DATA_DIR / 'base_analisis.csv'     # una fila por estudiante (seudonimizada)
DEMRE_MATRICULA = DATA_DIR / 'demre_matricula.csv'  # matrícula DEMRE (bases públicas)

N_BOOT = int(os.environ.get('DT_N_BOOT', 300))
SEED = 2026
INST_CODE = os.environ.get('DT_INST_CODE', '53')   # código DEMRE de la institución estudiada
ULTIMA_COHORTE_TRASLADO = 2024  # la nómina registra cambios hasta 2025: el traslado de la cohorte 2025 no es observable


def load_base():
    import pandas as pd
    return pd.read_csv(BASE_ANALISIS)
