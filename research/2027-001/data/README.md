# Diccionario y alcance

- matrices_celdas.npz: subconjunto exacto de arrays V4/V5. pop (coordenadas EPSG:32618), pop_vals (residentes base ponderados), pop_upz (código), dist_pop (costos equivalentes en m, 5 modos), mode_names, project_years, dist_project_pop (costos por proyecto), scenarios, linked (enlace del origen comprobado por modelo). Inf = costo no alcanzado en dominio de búsqueda; no equivale a ausencia de transporte observada.
- cobertura_2026_v4.csv y sensibilidad_v4.csv: resultados por subsistema y umbral, población fija.
- escenarios_poblacion_fija_v5.csv y tablas UPZ/localidad: horizonte, minutos, población base, cobertura estructurante/integrada (personas equivalentes y %), adicionales respecto a 2026/anterior. Población fija de 7.914.911. Las coberturas por proyecto se superponen y no deben sumarse.
- proyectos_v5.csv: resultados por proyecto; escenarios hipotéticos, no planos ni cronogramas definitivos.
- proyecciones_UPZ.csv: tablas oficiales 2026/2035, 112 UPZ; peso agrupado por sexo/edad y total. No son microdatos.
- celdas_brechas_v8.csv.gz: 36.857 celdas, coordenadas, UPZ, enlace, clase en cada horizonte, población proyectada, área clasificada por manzana, fracciones por estrato 0–6; 0 = sin clasificar, no estrato 0. Cifra de población estimada, no conteo real.
- brechas_UPZ_v7.csv, brechas_localidad_v8.csv, perfil_grupos_v8.csv: agregados por año, población, cobertura y brecha, con perfiles. La tasa de cobertura utiliza población total del grupo; su participación en brecha divide por la brecha total con enlace válido. Los grupos con población cero no admiten tasa.
- resumen_brechas_v8.json y qa_comparativo_v7.json: resultados archivados y balances originales.

Clases excluyentes: cubierta_estructurante, solo_otros_servicios, fuera_todo, sin_enlace. Brecha estructurante modelada suma segunda y tercera clase. Todos los totales y porcentajes deben declarar denominador y corte.

El paquete no contiene geometrías de estaciones, accesos ni límites administrativos originales, grafos OSM, GTFS o rásteres fuente. Véanse [fuentes](../SOURCES.md) y [condiciones](../REUSE.md).

- comparacion_localidades.csv: 19 filas por localidad del universo modelado; población, tasa de cobertura estructurante y habitantes en brecha para 2026 y 2035, cobertura contrafactual de 2035 con pesos de 2026, diferencia por infraestructura y diferencia por reponderación demográfica (puntos porcentuales). El contrafactual usa la proyección oficial por UPZ de 2026 (V7/V8), no la población calibrada de V4/V5. Los cambios son aritméticos del modelo y no constituyen inferencia causal.
