# Datos

Los datos reales **no se incluyen** en este repositorio. La carpeta `synthetic/` se crea con `python tools/generar_datos_sinteticos.py` y contiene datos ficticios con la misma estructura.

## `base_analisis.csv` — una fila por estudiante (seudonimizada)

| Variable | Tipo | Descripción |
|---|---|---|
| `excluido_analisis` | 0/1 | 1 = anulación, retracto o fallecimiento (se excluye) |
| `cohorte` | año | Año de ingreso a la institución (2021–2026) |
| `carrera`, `facultad` | texto | Carrera y facultad de ingreso |
| `genero` | texto | `Femenino` / `Masculino` |
| `grat_ingreso_nac` | 0/1 | Gratuidad obtenida en o antes del año de ingreso (nómina nacional) |
| `grat_tipo_cambio` | código | Último cambio registrado en la nómina: 1 = cambio de institución; 2 = cambio de carrera en la misma institución; otros códigos no se usan |
| `grat_anio_cambio_ies` | año | Año del último cambio registrado |
| `abandono_1er_anio` | 0/1 | No continúa en la institución al inicio del 2.º año (deserción, renuncia, eliminación académica, retiro temporal o suspensión) |
| `abandono_definitivo_1er_anio` | 0/1 | Igual al anterior, sin retiro temporal ni suspensión |
| `interrupcion` | 0/1 | Salida de la institución en cualquier año |
| `anio_ultima_matricula_valido` | año | Último año matriculado (si hubo salida) |
| `asignaturas_inscritas_1er_anio`, `asignaturas_reprobadas_1er_anio` | n | Asignaturas inscritas y reprobadas en el 1.er año |
| `promedio_1er_semestre` | 1–7 | Promedio de notas del primer semestre |
| `NEM` | 100–1000 | Puntaje de notas de enseñanza media |
| `primera_generacion` | 0/1 | Primera generación en la educación superior |
| `trabaja`, `tiene_hijos` | 0/1 | Al ingreso (encuesta de caracterización) |
| `ingreso_diferido_2mas` | 0/1 | Ingresó 2 o más años después de egresar de la enseñanza media |
| `ingreso_40pct_inferior_cohorte` | 0/1 | 40 % de menor ingreso per cápita de su cohorte |
| `jornada_vespertina`, `em_tecnico_profesional`, `extranjero` | 0/1 | Jornada, tipo de enseñanza media y nacionalidad |

**Definición del resultado (script 01).** 0 = continúa (incluye cambios de carrera internos); 1 = traslado, si no continúa y la nómina registra un cambio de institución (`grat_tipo_cambio = 1`) en el año siguiente al ingreso; 2 = salida sin traslado registrado.

## `demre_matricula.csv` — matrícula por la vía de admisión centralizada

Columnas tomadas de las bases públicas del DEMRE (2021–2025): `ANIO_PROCESO`, `ID_aux` (identificador seudonimizado del DEMRE, consistente entre años), `CODIGO_UNIV`, `PTJE_POND`, `PREFERENCIA`, `TIPO_MATRICULA`. Las bases originales se descargan desde el portal de datos abiertos del DEMRE.

## Acceso a los datos reales

Los registros institucionales y la nómina de gratuidad contienen datos personales y no pueden compartirse. Las solicitudes de acceso con fines de verificación pueden dirigirse al autor de correspondencia y quedan sujetas a la autorización de la institución y de su Comité de Ética.
