# Datos de entrada (no distribuidos todavía)

El repositorio contiene código y documentación propios, no copia de los archivos de terceros. Dar acceso a los datos es el objetivo final; no se presume una licencia abierta por encontrarse una cifra en un portal público.

| Archivo esperado | Contenido y unidades |
|---|---|
| carga_ferrea_colombia_actualizada_2025.csv | 39 observaciones anuales históricas; toneladas; año, fuente y cobertura |
| base_ferrea_QAQC_2025.csv | Auditoría anterior de las mismas 39 filas y localizadores de fuentes |
| ANI_composicion_2024_2025_verificada.csv | Transcripción de categorías visibles, saldo no visible y total; toneladas por año |

Los otros dos insumos del expediente, conciliacion_ferroviaria_2025.csv y carga_ferrea_colombia_reconstruccion.csv, se conservan con sus originales y no son necesarios para ejecutar esta versión.

Fuentes primarias: [DANE (biblioteca)](https://biblioteca.dane.gov.co/), [ANI: estadísticas modo férreo](https://www.ani.gov.co/proyectos-ani-modo-ferreo), [MinTransporte](https://www.mintransporte.gov.co/) y [Supertransporte](https://www.supertransporte.gov.co/).

Las celdas vacías son desconocidas y no equivalen a cero. No carbón = total publicado menos carbón; resto = no carbón menos la categoría ANI «Mineral». Los saldos no visibles no se asignan a categorías específicas. Cobertura histórica variable; corredor mixto no equivale a tipo de producto. Para preparar una entrega abierta, verificar los permisos y reconstruir la procedencia fila por fila, con URL, localizador, fecha de consulta y cobertura.
