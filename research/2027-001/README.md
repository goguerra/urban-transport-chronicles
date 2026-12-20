# UTC-2027-001 · Bogotá a pie

**Publicación v1.1.0 · 20 de diciembre de 2026 · corte de modelo 18 de diciembre de 2026.**

- index.qmd: artículo Quarto.
- figures/: seis figuras UTC, PNG y SVG.
- data/: resultados calculados por celda, tablas de cobertura, brechas, proyecciones seleccionadas y controles.
- code/: reproducción numérica de indicadores y regeneración de figuras.
- SOURCES.md y REUSE.md: procedencia, condiciones y alcance de redistribución.

## Reproducir el paquete reducido
Con Python 3.12, ejecutar desde la raíz de este expediente:

    python -m pip install -r code/requirements.txt
    python code/reproduce.py --output-dir reproducido

El script recalcula las 18 filas de cobertura actual, las 12 filas de comparación temporal y las cuatro clases por celda en 2026/2035, valida perfiles y produce resultados.json y seis figuras, 26 registros de perfiles y 19 localidades. Comparar resultados.json con results/resultados.json; las figuras se verifican visualmente. Los pesos de estrato del CSV se redondearon a cinco decimales en la fuente; el script tolera hasta 8 residentes en la comprobación de estimaciones de grupos. No se reconstruye el grafo desde OSM desde este paquete reducido.

Las ejecuciones anteriores del modelo completo con grafo archivado (V4), construcción de escenarios (V5) y análisis demográfico (V7) obtuvieron resultados idénticos a los originales. El paquete público reproduce los resultados desde las matrices; no reconstruye el PBF histórico ni repite las intersecciones espaciales originales.

La revisión conserva fuentes y respaldos por separado. Ver QAQC.md y SOURCES.md; la apertura de cuatro estaciones de la Avenida 68 el 19 de diciembre de 2026 es posterior al corte. No confundir con el estudio de accesibilidad laboral «Bogotá en 45 minutos».

La comparación territorial adicional está en data/comparacion_localidades.csv; el JSON reproducido incluye estos registros y los perfiles V8.
