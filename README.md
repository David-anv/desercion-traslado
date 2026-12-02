# ¿Deserción o traslado? — código de análisis

Código que reproduce los análisis del artículo:

> Núñez Villalobos, D., & Galindo Villardón, P. (en preparación). *¿Deserción o traslado? Distinguiendo el abandono del sistema de la movilidad interinstitucional en el primer año universitario bajo gratuidad: evidencia de registros administrativos vinculados en Chile.*

*English summary.* This repository contains the analysis code for a study that separates first-year university dropout from inter-institutional transfer by linking institutional records of a Chilean private university with the national tuition-free policy (*gratuidad*) registry. Individual data cannot be shared; synthetic data with the same structure are provided so that the full pipeline can be run.

## Qué hay en este repositorio

```
desercion-traslado/
├── run_all.py                  Ejecuta todo el análisis en orden
├── src/
│   ├── config.py               Rutas y parámetros (modificables con variables de entorno)
│   ├── 01_analisis_principal.py  Resultado de 3 categorías, logit multinomial, forma en U,
│   │                             validación temporal, retención institucional vs. en el sistema
│   ├── 02_descriptivos.py      Tabla 1
│   ├── 03_contexto_demre.py    Rematrícula nacional por la vía centralizada (bases DEMRE)
│   ├── 04_bases_biplot.py      Matrices para los biplots (también aptas para MultBiplot)
│   └── 05_biplots.py           HJ-Biplot de carreras y biplot canónico (MANOVA)
├── tools/generar_datos_sinteticos.py   Crea datos ficticios con la estructura de los reales
├── data/README.md              Diccionario de variables y acceso a los datos
├── docs/vinculacion_y_privacidad.md    Cómo se vincularon y protegieron los datos
├── requirements.txt            Versiones de las librerías usadas
├── CITATION.cff · LICENSE (MIT)
```

## Correspondencia con el artículo

| Resultado del artículo | Script | Archivo generado en `outputs/` |
|---|---|---|
| Tabla 1 (características por destino) | `02_descriptivos.py` | `tabla1.json` |
| Tabla 2 (cohortes y definiciones alternativas) | `01_analisis_principal.py` | `resultados.json` → `tab_cohorte`, `sens_*` |
| Tabla 3 (logit multinomial, RRR) | `01_analisis_principal.py` | `mnlogit.csv` |
| Tabla 4 (validación temporal, AUC) | `01_analisis_principal.py` | `resultados.json` → `validacion` |
| Tabla 5 (retención por facultad) | `01_analisis_principal.py` | `resultados.json` → `tab_facultad` |
| Figura 1 (forma en U por quintiles) | `01_analisis_principal.py` | `Fig1_quintiles.png` |
| Figura 2 (probabilidades predichas) | `01_analisis_principal.py` | `Fig2_prob_predichas.png` |
| Sección 4.7 (contexto DEMRE) | `03_contexto_demre.py` | `demre.json` |
| Figura 3 y Tabla 6 (HJ-Biplot) | `04_bases_biplot.py`, `05_biplots.py` | `Fig3_HJBiplot_carreras.png`, `biplots.json` |
| Figura S1 (biplot canónico) | `05_biplots.py` | `FigS1_Biplot_canonico.png` |

## Cómo ejecutarlo

Requiere Python 3.11 o superior.

```bash
pip install -r requirements.txt
python tools/generar_datos_sinteticos.py   # crea data/synthetic/
python run_all.py                           # resultados en outputs/
```

Con los datos reales (solo personas autorizadas), basta con indicar la carpeta:

```bash
DT_DATA_DIR=/ruta/segura/datos_reales python run_all.py
```

Otros parámetros: `DT_OUTPUT_DIR` (carpeta de resultados), `DT_N_BOOT` (réplicas *bootstrap* de la Figura 2; 300 en el artículo) y `DT_INST_CODE` (código DEMRE de la institución).

**Importante:** con los datos sintéticos el código corre completo, pero los números **no** coinciden con los del artículo. Los datos sintéticos se generan al azar y solo imitan la estructura de las bases reales.

## Datos

Los datos individuales no se publican porque contienen información personal de estudiantes y provienen de registros administrativos (registros institucionales y la nómina nacional de gratuidad del Ministerio de Educación). Se analizaron seudonimizados y con autorización del Comité de Ética institucional. Las bases de matrícula del DEMRE son públicas. Ver `data/README.md` y `docs/vinculacion_y_privacidad.md`.

## Cómo citar

Ver `CITATION.cff`. DOI del repositorio: *pendiente (Zenodo)*.

## Licencia

Código bajo licencia MIT. Los datos sintéticos pueden usarse libremente (CC0).

## Contacto

David Núñez Villalobos · Universidad Bernardo O’Higgins · ORCID [0000-0002-5651-9595](https://orcid.org/0000-0002-5651-9595)
