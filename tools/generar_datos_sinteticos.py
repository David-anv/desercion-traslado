"""Genera datos SINTÉTICOS con la misma estructura que las bases reales.

Sirven solo para comprobar que el código se ejecuta de principio a fin. No contienen
información de ninguna persona real y sus resultados NO reproducen los del artículo.

Uso:  python tools/generar_datos_sinteticos.py
Salida: data/synthetic/base_analisis.csv y data/synthetic/demre_matricula.csv
"""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(12345)
OUT = Path(__file__).resolve().parents[1] / 'data' / 'synthetic'
OUT.mkdir(parents=True, exist_ok=True)

FACULTADES = ['Ciencias Médicas', 'Ciencias de la Salud', 'Ciencias Humanas (ex Sociales y Educación)',
              'Ingeniería, Ciencia y Tecnología']
CARRERAS = [(f'Carrera {i:02d}', FACULTADES[i % 4], rng.normal(0, .5)) for i in range(1, 27)]
peso = rng.uniform(.5, 2, len(CARRERAS)); peso /= peso.sum()
expit = lambda x: 1 / (1 + np.exp(-x))

filas = []
for cohorte in range(2021, 2027):
    n = rng.integers(1100, 1300)
    idx = rng.choice(len(CARRERAS), n, p=peso)
    for k in idx:
        carrera, facultad, nivel = CARRERAS[k]
        mujer = rng.random() < .62
        diferido = rng.random() < .30
        pg = rng.random() < .55
        bajo40 = rng.random() < .40
        trabaja = rng.random() < (.30 if diferido else .12)
        nem = np.clip(rng.normal(600 + 40 * nivel - 20 * pg, 85), 300, 1000)
        gpa = np.clip(rng.normal(5.3 + .4 * nivel + (nem - 600) / 400, .75), 1, 7)
        inscritas = int(rng.integers(5, 9))
        reprob = int(rng.binomial(inscritas, expit(-1.2 - 1.6 * (gpa - 5))))
        grat = rng.random() < .86
        # salida de 1.er año: forma en U con el promedio
        p_sal = expit(-3.3 + 1.4 * max(4.8 - gpa, 0) ** 1.3 + .9 * max(gpa - 6.0, 0) + .3 * trabaja)
        sale1 = rng.random() < p_sal
        p_tras = expit(-.3 + .9 * (gpa - 5.2) - .6 * diferido - .4 * pg)
        tras = sale1 and grat and cohorte <= 2024 and rng.random() < p_tras
        # salidas posteriores (para el análisis de todas las salidas)
        ultimo = cohorte if sale1 else None
        if not sale1 and cohorte <= 2023 and rng.random() < .10:
            ultimo = int(rng.integers(cohorte + 1, 2025))
        interrup = int(ultimo is not None)
        tras_tard = (not sale1) and interrup and grat and rng.random() < .3
        tipo = 1 if (tras or tras_tard) else (2 if (not interrup and rng.random() < .05 and grat) else np.nan)
        anio_cambio = (cohorte + 1 if tras else (ultimo + 1 if tras_tard else (cohorte + 1 if tipo == 2 else np.nan)))
        filas.append(dict(
            excluido_analisis=int(rng.random() < .02), cohorte=cohorte, carrera=carrera, facultad=facultad,
            genero='Femenino' if mujer else 'Masculino', grat_ingreso_nac=int(grat),
            grat_tipo_cambio=tipo, grat_anio_cambio_ies=anio_cambio,
            abandono_1er_anio=int(sale1), abandono_definitivo_1er_anio=int(sale1 and rng.random() < .9),
            interrupcion=interrup, anio_ultima_matricula_valido=ultimo if ultimo else np.nan,
            asignaturas_inscritas_1er_anio=inscritas, asignaturas_reprobadas_1er_anio=reprob,
            promedio_1er_semestre=round(gpa, 2) if rng.random() > .05 else np.nan,
            NEM=round(nem) if rng.random() > .05 else np.nan,
            primera_generacion=int(pg) if rng.random() > .01 else np.nan, trabaja=int(trabaja),
            tiene_hijos=int(rng.random() < (.12 if diferido else .02)), ingreso_diferido_2mas=int(diferido),
            ingreso_40pct_inferior_cohorte=int(bajo40), jornada_vespertina=int(rng.random() < .12),
            em_tecnico_profesional=int(rng.random() < .30), extranjero=int(rng.random() < .03)))
base = pd.DataFrame(filas)
base.to_csv(OUT / 'base_analisis.csv', index=False)

# DEMRE sintético: 45 universidades, 2021-2025, rematrícula en otra universidad al año siguiente ~3.5 %
dem = []; pid = 0; previos = {}
for anio in range(2021, 2026):
    for u in [str(c) for c in range(1, 46)] + ['53']:
        for _ in range(int(rng.integers(500, 900))):
            pid += 1; dem.append((anio, f'ID{pid:07d}', u))
            if rng.random() < .035: previos.setdefault(anio + 1, []).append(f'ID{pid:07d}')
dem = pd.DataFrame(dem, columns=['ANIO_PROCESO', 'ID_aux', 'CODIGO_UNIV'])
extra = []
for anio, ids in previos.items():
    if anio > 2025: continue
    for i in ids: extra.append((anio, i, str(rng.integers(1, 46))))
dem = pd.concat([dem, pd.DataFrame(extra, columns=dem.columns)], ignore_index=True)
dem['PTJE_POND'] = np.round(rng.normal(620, 80, len(dem)), 1)
dem['PREFERENCIA'] = rng.choice([1, 2, 3, 4, 5], len(dem), p=[.45, .25, .15, .1, .05])
dem['TIPO_MATRICULA'] = '1'
dem.to_csv(OUT / 'demre_matricula.csv', index=False)
print(f'base_analisis.csv: {len(base):,} filas · demre_matricula.csv: {len(dem):,} filas')
