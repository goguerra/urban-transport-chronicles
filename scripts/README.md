# Herramientas UTC

## Editorial

Instalar `python -m pip install -r scripts/editorial-requirements.txt`.

- `new_research.py AAAA-NNN --title "Título"`: crear expediente local sin sobreescribir ni publicar.
- `check_research.py`: valida estado, metadatos, evidencias y huellas SHA-256.
- `check_research.py --reproduce --isolated`: reproduce las investigaciones publicadas con entornos separados, compara el JSON numérico y confirma figuras.
- `seal_release.py AAAA-NNN`: genera las huellas de los artefactos declarados; no cambia estado ni aprueba controles.
- `build_catalog.py`: regenera el catálogo público a partir de los manifiestos aprobados. `--check` comprueba coincidencia.
- `python -m unittest discover -s scripts/tests -v`: pruebas de barreras de control.

Un estudio Python debe aceptar `--output-dir` y producir el JSON y las figuras declaradas. Si se usa otro entorno, incorporar un runner explícito y probado antes de liberar. No se ejecuta código de borradores; los scripts versionados para publicación requieren inspección del autor.

## Visualización

Python: instalar matplotlib; importar utc_style y usar apply(). R: instalar ggplot2, ejecutar source("scripts/utc_style.R"), añadir theme_utc() y scale_colour_manual(values=utc_colors). Incluir fuente y firma UTC. Las plantillas requieren ejecución e inspección visual. Inter es la fuente recomendada; Helvetica o Arial, alternativas.
