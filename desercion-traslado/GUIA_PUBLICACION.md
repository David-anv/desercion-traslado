# Guía para publicar este repositorio (GitHub + Zenodo)

Tiempo estimado: 30–40 minutos la primera vez. No requiere usar la terminal.

## Antes de empezar: revisión de seguridad

- [ ] La carpeta `data/` contiene solo `README.md` y `synthetic/` (datos ficticios).
- [ ] No hay ningún archivo `.pkl`, `.xlsx`, `.salt`, base real ni nómina de gratuidad.
- [ ] La carpeta `outputs/` está vacía (solo `.gitkeep`): los resultados con datos reales nunca se suben.

## Paso 1. Crear la cuenta y el repositorio en GitHub

1. Entra a https://github.com y crea una cuenta (idealmente con tu correo institucional).
2. Arriba a la derecha: **+ → New repository**.
3. Nombre: `desercion-traslado`. Descripción: *Código de análisis del artículo «¿Deserción o traslado?»*.
4. Marca **Public**. No agregues README, .gitignore ni licencia (ya vienen en la carpeta).
5. Pulsa **Create repository**.

## Paso 2. Subir los archivos

1. En la página del repositorio vacío, haz clic en **uploading an existing file**.
2. Descomprime el .zip en tu computador y arrastra **el contenido** de la carpeta `desercion-traslado` (no la carpeta misma).
   - GitHub no muestra archivos ocultos al arrastrar: si `.gitignore` no aparece, súbelo aparte con **Add file → Upload files**.
3. Mensaje: `Versión 1.0 del código de análisis` → **Commit changes**.
4. Edita `CITATION.cff` (ícono del lápiz) y reemplaza `USUARIO` por tu nombre de usuario de GitHub.

## Paso 3. Obtener un DOI permanente con Zenodo

1. Entra a https://zenodo.org → **Log in → GitHub** y autoriza.
2. Ve a https://zenodo.org/account/settings/github/ y activa el interruptor junto a `desercion-traslado`.
3. Vuelve a GitHub: **Releases → Create a new release** (columna derecha del repositorio).
   - Tag: `v1.0.0` · Título: `Versión 1.0 (envío del manuscrito)`.
   - Pulsa **Publish release**.
4. En 1–2 minutos aparece el registro en Zenodo con su **DOI** (formato `10.5281/zenodo.XXXXXXX`).
5. Completa el DOI en `CITATION.cff` y en el `README.md`.

## Paso 4. Citar el repositorio en el manuscrito

Reemplaza los marcadores en rojo de las secciones *3.5 Análisis* y *Disponibilidad de datos y código* con:

> Núñez Villalobos, D., & Galindo Villardón, P. (2026). *Código de análisis: ¿Deserción o traslado?* (v1.0.0) [Software]. Zenodo. https://doi.org/10.5281/zenodo.XXXXXXX

## Si la revista usa revisión anónima (doble ciego)

*Studies in Higher Education*, *Higher Education* y otras ocultan la identidad de los autores. En ese caso:

1. **No pongas el enlace de GitHub ni de Zenodo en la versión anónima del manuscrito**: revelan tu nombre.
2. Crea un enlace anónimo con https://anonymous.4open.science: pega la URL del repositorio de GitHub y la herramienta genera una copia sin nombres.
3. En la versión anónima escribe: *“El código está disponible para los revisores en [enlace anónimo] y se publicará con DOI tras la aceptación.”*
4. Revisa que los archivos no muestren tus datos: `LICENSE`, `CITATION.cff` y el README llevan tu nombre. La herramienta permite ocultar términos (por ejemplo, tu nombre, “Bernardo O’Higgins” y “UBO”).

Las revistas de MDPI (por ejemplo, *Education Sciences*) usan revisión simple ciego: puedes poner el enlace directo desde el envío.

## Actualizaciones posteriores

Si cambias el código durante la revisión, súbelo y crea un nuevo *release* (`v1.1.0`). Zenodo genera un DOI nuevo para esa versión y mantiene un DOI general que siempre apunta a la última.
