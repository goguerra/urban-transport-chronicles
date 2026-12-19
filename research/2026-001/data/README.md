# Datos de UTC-2026-001

[observaciones.csv](observaciones.csv) — 35 filas, UTF-8, separador coma, decimal punto, valores en toneladas. Incluye la selección factual y cálculos propios de la figura; no copia las bases originales completas. No es una serie nacional homogénea.

## Diccionario

| Campo | Definición |
|---|---|
| anio | Año calendario |
| fuente_grupo | Grupo de procedencia/cobertura, definido a continuación |
| total_publicado_t | Total impreso o mostrado por la fuente, en toneladas |
| total_analitico_t | Suma de carbón y no carbón; vacío cuando no carbón es desconocido |
| carbon_t | Carbón reportado; en 1951 es carbón mineral y coque |
| no_carbon_t | Diferencia o categoría explícita de concesiones sin carbón, según fuente |
| mineral_ani_t | Producto etiquetado «Mineral» solo en la comparación de ANI |
| resto_ani_t | Total analítico menos carbón y «Mineral»; incluye saldo no visible |
| verificacion | Tipo de comprobación realizada |
| fuente_url | Enlace a documento oficial, archivo histórico o portal del tablero |
| localizador | Tabla, página o configuración |

## Coberturas

- `dane_1951`: Ferrocarriles registrados por DANE; página 36.
- `ffnn_carga_que_paga`: Ferrocarriles Nacionales, carga que paga (1973–1974, 1981–1982).
- `ffnn_prensa_1987`: fuente secundaria, recorte en Archivo de Bogotá/CINEP, p. 28. Valores en toneladas coherentes con el cuadro de tonelaje anual adyacente; no confundir con la carga que paga.
- `mintransporte_hasta_2013`: anuarios T13/T27, columna de concesiones sin carbón; incluye el quiebre posterior de cobertura por Cerrejón.
- `mintransporte_desde_2014`: misma etiqueta, volúmenes carboneros coherentes con la serie posterior del Ministerio que excluye explícitamente Cerrejón. No empalmar el total 2013–2014 sin ajuste.
- `ani_tablero_captura_2026`: comparación 2024–2025 de la captura archivada; no total nacional ni descarga nueva.

En 2000–2002 el total impreso coincide con carbón y no se reporta el valor no carbonero: el total analítico queda vacío. En 2016–2018 se conserva tanto el valor impreso como la suma analítica; redondeo de 100 t. No imputar celdas vacías. Los grupos y localizadores permiten reconstruir cortes sin confundir variación del volumen con cobertura.

## Otros insumos no distribuidos

Los cinco CSV originales del expediente y las capturas no se adjuntan. Para la auditoría ampliada se conserva `reproduce.py` (requiere los insumos privados); el script público solo requiere observaciones.csv. La fuente alternativa abierta [Supertransporte 7atu-2b28](https://www.datos.gov.co/Transporte/Tr-fico-de-pasajeros-y-carga-f-rreo-en-Colombia/7atu-2b28) ofrece registros desde 2018, con tipo de carga, producto y peso, pero respondió HTTP 503 el 19/12/2026 al intentar descargar o consultar API. La unidad del campo peso requiere confirmación.

Ver [QAQC.md](../QAQC.md) y [REUSE.md](../REUSE.md).
