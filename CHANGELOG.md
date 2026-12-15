# Cambios

## v1.2.0 — 15 de diciembre de 2026
- Nuevo `08_sensibilidad_estimacion.py`: *bootstrap* por conglomerados (carreras) de los coeficientes del logit multinomial, regresión logística penalizada de Firth para cada contraste y prueba de Hausman–McFadden del supuesto de independencia de alternativas irrelevantes (Tabla S3).
- `01_analisis_principal.py`: en el *bootstrap* de la Figura 2 se eliminan, en cada réplica, las indicadoras de cohorte o facultad ausentes de la remuestra. Antes volvían singular la matriz de diseño y cerca de la mitad de las réplicas no convergía; ahora convergen todas.
- `run_all.py` y `README.md` actualizados.

## v1.1.0 — 4 de diciembre de 2026
- Nuevo `06_analisis_complementarios.py`: cotas de identificación parcial, incidencia acumulada con riesgos competitivos (Aalen–Johansen), calibración y tasas de detección del modelo predictivo, e imputación múltiple.
- Nuevo `07_multinivel.R`: modelos logísticos con intercepto aleatorio por carrera.
- `run_all.py`, `README.md` y `requirements.txt` actualizados para los nuevos pasos.

## v1.0.0 — 2 de diciembre de 2026
- Versión inicial asociada al envío del manuscrito.
