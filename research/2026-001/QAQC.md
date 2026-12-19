# Auditoría preliminar

Archivos localizados en biblioteca: carga_ferrea_colombia_actualizada_2025.csv, base_ferrea_QAQC_2025.csv y ferrocarril_cortes_con_cerrejon.csv. No se han copiado al repositorio público.

Bloqueos: cambios de cobertura Cerrejón; clasificación por corredor no equivale a producto; cortes heterogéneos 2025; discrepancias Belencito y Fenoco; ausencia de Paz del Río en determinadas fuentes; posibles duplicaciones de movimientos. Revisar fuentes primarias, derechos y datos completos antes de publicar.

## Revisión 2026-12-19

- Supertransporte, Informe de gestión 2025, tabla de carga 2020–2025: https://www.supertransporte.gov.co/documentos/2026/Enero/Planeacion_30/V3_INFORME_DE_GESTION_2025_VF.pdf
- ANI, notas financieras septiembre 2025, p.24: https://www.ani.gov.co/documents/20117/432921/4_notas_a_los_estados_financieros_a_30_de_septiembre_de_2025.pdf
- ANI, descripción de corredores y mercancías: https://www.ani.gov.co/ar/proyectos-ani-modo-ferreo

La Dorada: 225348 t (2024), 1030789 t (enero–noviembre 2025), incremento respecto al año completo 357.4%. Belencito: ANI 47718 t a septiembre frente a 25742 t en tabla Supertransporte 2025; no reconciliado. Fenoco y Cerrejón pendientes de cierre homogéneo. La Dorada transporta también carbón; no usar corredor mixto como proxy exacto de carga no carbonera. No sumar corredores como toneladas únicas sin deduplicación. Mantener estado borrador. Derechos y fuentes históricas pendientes.

## Reproducción y contraste con el trabajo de LinkedIn — 2026-12-19

Se recuperaron cinco CSV del expediente del autor en Drive, la gráfica histórica de LinkedIn y la captura del tablero ANI. El título original, «Más toneladas, menos diversidad», se conserva como perspectiva histórica; no es una afirmación de aumento del total en 2025. Se distinguen dos fuentes para los años recientes: tablero ANI por producto y tabla Supertransporte por corredor. No se mezclan.

**Verificado directamente en la captura archivada del tablero:** selección de fechas 01/01/2025–31/12/2025, todos los corredores, comparación con periodo anterior; total publicado, carbón y categoría «Mineral» para ambos años. Los valores derivados concuerdan con el CSV y la gráfica original. La composición no carbonera aumenta 203,1 %; «Mineral» 297,4 %; el resto cae 49,7 %. El total del tablero cae 11,5 %. La participación de carbón disminuye de 99,13 % a 97,01 %. La participación de «Mineral» en no carbón crece de 72,84 % a 95,49 %. No se obtuvo una nueva descarga del tablero vivo.

**Controles automáticos superados** con Python y Matplotlib 3.10.8: unicidad de años y de categorías ANI; coincidencia de conjuntos de años y cinco campos de toneladas entre serie y auditoría; no negativos; sumas de componentes históricos cuando ambos están disponibles, tolerancia 0,1 t; conciliación de filas visibles con total ANI y saldo; conciliación de no carbón por diferencia. La figura PNG y SVG y el JSON de resultados se generaron correctamente con los originales recuperados. 39 registros; 36 años ausentes entre 1951 y 2025; 2000–2002 sin valor no carbonero. La figura deja vacíos y separa cambios de cobertura; excluye 2020–2025 de la serie histórica por producto y agrega 2024–2025 únicamente desde el tablero ANI. La auditoría previa de los registros históricos no constituye certificación independiente de cada fuente primaria.

**Reservas y próximos controles:** la ANI muestra filas fuera de la vista y celdas en blanco (una en 2024 y ocho en 2025). El saldo no visible queda sin asignar. El portal de datos abiertos de la ANI identifica licencias para conjuntos específicos; aún no se confirmó que alguna cubra la distribución de toda la tabla de carga. Véanse [términos del portal ANI](https://www.ani.gov.co/documents/20117/630737/sobre-definicion_de_terminos_y_condiciones-de_uso.pdf) y [datos abiertos ANI](https://www.ani.gov.co/datos-abiertos/). No presumir permisos sobre la captura, los CSV reconstruidos ni las fuentes históricas. Solicitar/identificar exportación y condiciones de reutilización, verificar localizadores originales, y resolver discrepancias antes de publicar las bases.
