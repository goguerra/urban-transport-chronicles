# UTC-2026-001 · Más toneladas, menos diversidad

Carga ferroviaria en Colombia, 1951–2025. Versión 0.2.0 — borrador.

Se conserva el planteamiento de la gráfica original de LinkedIn: no confundir mayor volumen de carga de largo plazo con diversificación de mercancías. El análisis reciente separa la comparación por productos ANI 2024–2025 de los registros por corredor y de los cortes históricos heterogéneos.

## Reproducción

Desde la raíz del repositorio, con Python 3.10 o superior (probado con Matplotlib 3.10.8):

```sh
python -m venv .venv
# Active el entorno virtual según su sistema operativo.
python -m pip install -r research/2026-001/requirements.txt
python research/2026-001/reproduce.py --data-dir /ruta/a/insumos --output-dir /ruta/a/resultados
```

El script lee tres CSV descritos en [data/README.md](data/README.md), ejecuta controles, crea `utc_2026_001.png`, `utc_2026_001.svg` y `qaqc_results.json`. No requiere red y utiliza la guía de estilo de UTC; se recomienda instalar Inter. No imputa datos ni convierte corredores en productos.

## Expediente

- [Artículo](index.qmd): borrador Quarto con resultados y límites.
- [Auditoría](QAQC.md): fuentes previas, controles y pendientes.
- [Metadatos](metadata.yml): identificación y situación editorial.
- [Datos](data/README.md): inventario y condiciones de reproducción.

La versión se ejecutó y verificó con los originales recuperados por el investigador. El repositorio es público: los datos fuente y las figuras no se incluyen hasta establecer derechos de reutilización y trazabilidad. El artículo permanece marcado como borrador. Por tanto, terceras personas aún necesitan obtener los insumos para reproducir el análisis completo.
