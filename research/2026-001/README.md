# UTC-2026-001 · Más toneladas, menos diversidad

Carga ferroviaria en Colombia, 1951–2025. Versión pública 1.0.0 — 19 de diciembre de 2026. Análisis descriptivo; revisión abierta.

## Reproducir los resultados publicados

Desde la raíz del repositorio, con Python 3.10+:

```sh
python -m venv .venv
# Active el entorno virtual según su sistema.
python -m pip install -r research/2026-001/requirements.txt
python research/2026-001/reproduce_public.py
```

Lee [observaciones.csv](data/observaciones.csv), genera PNG, SVG y JSON de auditoría en `research/2026-001/figures/`. Requiere solo la dependencia indicada; no necesita red ni archivos privados. Se recomienda instalar Inter. La [figura publicada](assets/utc_2026_001.svg) y el [resultado QAQC](assets/qaqc_results.json) son salidas de esta ejecución.

`reproduce.py` se conserva como versión de auditoría de los tres insumos privados; no es necesario para reproducir la figura pública.

## Expediente

- [Artículo](index.qmd) · [Auditoría](QAQC.md) · [Metadatos](metadata.yml)
- [Datos, diccionario y fuentes](data/README.md)
- [Condiciones de reutilización](REUSE.md)

La compilación factual y sus cálculos seleccionados no son la base nacional completa. No incluye archivos fuente o capturas de terceros. No se ha reconciliado la captura ANI con el conjunto abierto detallado de Supertransporte, ni con cifras distintas publicadas por ANI. No presentar los datos de 2025 como total nacional.
