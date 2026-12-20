# Control de calidad — revisión 20 de diciembre de 2026

## Evidencia de reproducción

- V4: se reconstruyó el GTFS de las dos partes originales (SHA-256 del ZIP completo: 08d14e0b3a5b9caa5451b722659871fd554e3273b94bdd770fdf81a26bf02097; prueba ZIP sin errores); se ejecutaron terrain.py y access_v4.py con grafo cacheado y respaldos V3, MDT y Copernicus. Las seis comparaciones binarias de coverage.csv, coverage_upz.csv, coverage_localidad.csv, results.npz, edge_costs.npz, sensibilidad_escenarios.csv coincidieron. No reconstruye el extracto original de OSM.
- V5: build_scenario.py se ejecutó sobre V4 archivado; escenarios.csv, escenarios_UPZ.csv, escenarios_localidad.csv, proyectos.csv y v5_results.npz coincidieron byte a byte.
- V7: analizar_comparativo.py se ejecutó desde las matrices V4/V5 y ODS/GPKG oficiales archivados; resumen_brechas.json, brechas_UPZ.csv, brechas_localidad.csv, perfil_demografico.csv y qa_comparativo.json coincidieron byte a byte.
- Versiones de ejecución anterior: Python 3.12, NumPy 2.3.5, pandas 2.2.3, Shapely 2.2.0, pyproj 3.8.0, rasterio 1.5.2. No se afirma reproducción del PBF histórico, ni regeneración de los píxeles originales de LinkedIn.
- Paquete reducido: reproduce.py valida 36.857 celdas, 112 UPZ, inclusión integrada, monotonía por año, 18 filas V4 y 12 filas V5, coincidencia de las clases de las celdas y pesos V8, totales, tasas de grupos y estratos sujetos al redondeo original. Los perfiles de edad/sexo se reproducen espacialmente en V7; el paquete reducido verifica su consistencia aritmética, no repite la intersección de manzanas.
- Las tres figuras nuevas se inspeccionaron visualmente; se usan Inter y paleta UTC. Las piezas originales de LinkedIn se preservan separadamente.

## Denominadores

V4/V5: 7.914.911 residentes base, calibración explícita de 7.902.685 a la cabecera DANE (+12.226). V7/V8: 7.902.685 y 7.768.475 en los años respectivos, reponderación intrazonal. El área modelada no equivale a la totalidad del distrito. La brecha con enlace válido excluye falta de enlace. No comparar porcentajes con diferentes denominadores sin declararlo.

## Decisión editorial · 20 de diciembre de 2026

- Procedencia: consulta de fichas oficiales de insumos e información institucional de proyectos; cotejo del contenido archivado y resultados reproducidos. Ver SOURCES.md. La consulta no acredita la geometría de cada acceso o fecha futura.
- Actualización posterior al corte: el 19 de diciembre de 2026 entraron en servicio cuatro estaciones de la carrera 68. Se informa expresamente en el artículo; el resultado histórico no se recalculó.
- Reutilización: se separaron materiales de terceros, topologías, capas originales, geometrías de accesos y respaldos privados; se liberaron resultados analíticos, código propio y selección de proyecciones con atribución y licencias por componente. Véase REUSE.md.
- Calidad de datos: condicionada. No hay validación de campo, accesos físicos exactos, accesibilidad universal, tiempos puerta a puerta, calidad, frecuencia ni capacidad. Las fechas de 2028/2030/2035 son hipótesis.
- Reproducción: el alcance público comienza en matrices de costos calculadas, no desde las fuentes primarias.
- Decisión editorial: publicación descriptiva con reservas autorizada por el autor; no se afirma evaluación académica independiente.

## Ampliación v1.1.0 · 20 de diciembre de 2026

- Se contrastaron los 26 registros de perfiles con numeradores y denominadores de V8, los balances por sexo, edad y estrato y los totales oficiales por sexo reponderados por UPZ. La edad de 15–19 años se divide por proporción de edad simple por localidad según el modelo V7; no se repite esa división en el paquete público, pero se verifican resultados archivados completos.
- Se calcularon las 19 localidades a partir de las clases y pesos exactos por celda; los residentes, cobertura y brecha reproducen las tablas V8 dentro del redondeo original (0,00011 habitantes). Se verifica que a población fija ninguna localidad pierde cobertura física. Se publica el contrafactual de pesos de 2026 y se distingue de la reponderación posterior.
- Las figuras nuevas conservan los resultados de la tercera entrega con identidad UTC. Se separan porcentajes dentro del grupo, participación en brecha y población absoluta. El JSON añade grupos y localidad y conserva exactamente todos los valores de 1.0.0.
