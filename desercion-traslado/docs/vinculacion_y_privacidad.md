# Vinculación de fuentes y protección de datos

Este documento describe cómo se prepararon los datos antes del análisis. El código de esta etapa **no se publica** porque opera sobre identificadores personales; se describe aquí para que el procedimiento sea transparente y replicable.

## 1. Fuentes

1. Encuestas de caracterización al ingreso (cohortes 2021–2026), armonizadas en 46 variables.
2. Registros académicos institucionales (estado de matrícula, NEM, rendimiento del primer año).
3. Nómina nacional de gratuidad del Ministerio de Educación (estado del beneficio y cambios de institución o carrera).
4. Bases públicas de matrícula del DEMRE (identificador ya seudonimizado por el DEMRE).

## 2. Seudonimización

- Se validó el dígito verificador del RUT y se normalizó su formato.
- Cada RUT se reemplazó por un código formado por un prefijo institucional y los 10 primeros caracteres de `SHA-256(clave_secreta + RUT_normalizado)`.
- La clave secreta no se publica ni se comparte. La tabla de correspondencia RUT–código se guarda por separado, con acceso restringido.
- Todas las bases de análisis contienen solo el código, sin RUT ni nombres.

Ejemplo del procedimiento, sin la clave real:

```python
import hashlib

def seudonimo(rut_normalizado: str, clave_secreta: str) -> str:
    h = hashlib.sha256((clave_secreta + rut_normalizado).encode('utf-8')).hexdigest()
    return 'ID-' + h[:10].upper()
```

## 3. Minimización

- De la nómina nacional se retuvieron solo los registros de estudiantes de la institución; el resto no se guardó.
- Las unidades que completaron datos académicos y de beneficios recibieron una base sin respuestas sensibles de la encuesta.
- El análisis de la base DEMRE se hizo por separado y no se intentó reidentificar a ninguna persona.

## 4. Autorización ética

El uso secundario de los datos institucionales y de la nómina de gratuidad cuenta con la autorización del Comité de Ética de la institución (número y fecha: *completar*).
