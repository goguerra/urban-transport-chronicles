# Fuentes, cortes y trazabilidad

Consulta de fichas y estado institucional: 20 de diciembre de 2026. Los insumos de cálculo son las instantáneas archivadas originales, no nuevas descargas de dichas fichas. No utilizar la fecha de consulta como fecha de validez del modelo.

| Insumo | Fuente y condiciones | Uso / corte |
|---|---|---|
| GTFS SITP | [TransMilenio S.A.](https://datosabiertos.bogota.gov.co/dataset/especificacion-gtfs-general-transport-feed-specification-sitp), CC BY-SA 4.0 | ZIP 29-09-2026; calendario de servicio 17-12-2026; SHA-256 08d14e0b3a5b9caa5451b722659871fd554e3273b94bdd770fdf81a26bf02097 |
| Red peatonal | [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL | 17-12-2026; grafo almacenado, pasos, barreras y accesos aproximados |
| Población | [SDP–DANE, proyecciones 2005–2035](https://datosabiertos.bogota.gov.co/dataset/proyecciones-y-retroproyecciones-de-poblacion-2005-2035), CC BY 4.0 | UPZ 2026 y 2035; calibración de 2026 a control DANE en V4/V5 |
| Malla poblacional | [Comisión Europea, JRC, GHSL GHS-POP R2023A](https://human-settlement.emergency.copernicus.eu/ghs_pop2023.php) | Época 2025, resolución nominal 100 m; malla usada para distribuir proyecciones, no censo de habitantes |
| Estratificación | [SDP, estratificación Bogotá](https://datosabiertos.bogota.gov.co/dataset/estratificacion-para-bogota), CC BY 4.0 | Cruce por manzana; contexto residencial agregado, no dato individual |
| Terreno | [IDECA/UAECD/SDP, MDT 2025](https://datosabiertos.bogota.gov.co/dataset/modelo-digital-de-terreno-de-la-ciudad-de-bogota-ano-2025), CC BY 4.0 | Cuatro teselas a 10 m exportadas de la fuente 2025; control de pendiente |
| Terreno de respaldo | [Copernicus DEM GLO-30](https://copernicus-dem-30m.s3.amazonaws.com/readme.html) | N04 W075/N04 W074, DSM de superficie; puede incluir vegetación y edificaciones |
| Inventario troncal | [TransMilenio S.A.](https://datosabiertos.bogota.gov.co/dataset/estaciones-troncales-de-transmilenio1) | Actualización del dato 02-07-2026; metadatos 19-10-2026; puntos de estación, no accesos exactos |

## Infraestructura hipotética

Los horizontes son supuestos analíticos acumulativos y no fechas oficiales garantizadas. Las fuentes permiten verificar el alcance nominal y el estado institucional, no la posición de todos los accesos ni que se cumplan plazos.

| Horizonte modelado | Proyecto y referencia |
|---|---|
| 2028 | [Metro L1](https://bogota.gov.co/mi-ciudad/movilidad/2026-12/llego-tren-25-linea-1-del-metro-bogota-y-van-21-kilometros-de-viaducto); [capas IDECA de metro](https://serviciosgis.catastrobogota.gov.co/arcgis/rest/services/movilidad/metrobogota/MapServer) |
| 2028 | [Avenida 68](https://bogota.gov.co/mi-ciudad/movilidad/alcalde-galan-verifico-obras-carrera-septima-y-avenida-68-en-bogota); [apertura parcial, 19-12-2026](https://bogota.gov.co/mi-ciudad/movilidad/2026-12/rutas-transmilenio-que-operan-por-carrera-68-en-bogota-diciembre-2026), posterior al corte |
| 2028 | [Avenida Ciudad de Cali](https://www.transmilenio.gov.co/comunicaciones/noticias-de-transmilenio/especiales-transmilenio/avenida-ciudad-cali-transforma-nueva-troncal-conecta-bosa-kennedy-futuro-movilidad) |
| 2028 | [Cable San Cristóbal](https://bogota.gov.co/mi-ciudad/movilidad/bogota-ya-tiene-operador-para-transmicable-de-san-cristobal) |
| 2030 | [RegioTram de Occidente, EFR](https://www.efr-cundinamarca.gov.co/preguntas-frecuentes) |
| 2030 | [Séptima norte, IDU](https://idu.gov.co/page/corredor-carrera-septima) |
| 2035 | [Metro L2, licitación](https://bogota.gov.co/mi-ciudad/movilidad/2026-11/tres-grupos-participaran-en-licitacion-de-linea-2-del-metro-de-bogota) |
| 2035 | [RegioTram del Norte, CONPES 4172](https://colaboracion.dnp.gov.co/CDT/Conpes/Econ%C3%B3micos/4172.pdf) |
| 2035 | [Nueva Calle 13](https://www.transmilenio.gov.co/comunicaciones/noticias-de-transmilenio/comunicados-oficiales/megaproyecto-de-la-nueva-13-y-anuncio-la-licitacion-de-los-tramos-3-4-5-y-6) |
| 2035 | [Cable Potosí](https://bogota.gov.co/mi-ciudad/movilidad/la-region-metropolitana-el-metro-y-el-cable-potosi-no-tienen-reversa) |

Las estaciones se aproximaron a partir de capas del metro, inventarios y cartografía OSM, puntos nominales y corredores. En V5 se añadieron accesos e hipótesis de conexión; el respaldo original conserva esas decisiones. No se publican las geometrías inventariadas.

## Método y archivos archivados

1. V4: grafo peatonal con pendientes; función direccional de Tobler normalizada a 5 km/h en plano, 0,8–5,5 km/h y máximo 2,5 km/h en escaleras (supuestos). Conectores a origen hasta 100 m y paradas ordinarias hasta 75 m.
2. V5: distancia mínima por celda a estaciones nuevas y cobertura acumulativa, manteniendo la oferta no estructurante.
3. V7/V8: reponderación intrazonal por proyecciones, clasificación exclusiva y distribución de brechas por territorio y contexto sociodemográfico.
4. Reproducción pública: matrices de impedancia de V4/V5, celdas V8 y tablas de proyecciones. No usa el grafo ni las geometrías originales.

Los respaldos íntegros y sus huellas se preservan en el archivo de investigación, sin publicar enlaces privados. Las fuentes primarias mantienen sus condiciones propias. Consulte REUSE.md para solicitar datos OSM correspondientes.
