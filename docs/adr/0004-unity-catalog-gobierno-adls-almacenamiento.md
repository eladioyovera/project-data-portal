# ADR-0004: Unity Catalog como gobierno y ADLS Gen2 como almacenamiento

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RF-13, RF-14, RF-16

## Contexto
Es habitual confundir el catálogo de gobierno con la capa de almacenamiento.

## Decisión
ADLS Gen2 con Delta Lake almacena los datos en capas bronze, silver y gold. Unity Catalog los gobierna (permisos, linaje, metadatos, etiquetas de sensibilidad) y no almacena datos.

## Consecuencias
- (+) Separación correcta de responsabilidades; el portal lee metadatos y linaje de Unity Catalog.
- (−) Requiere configurar ambos servicios en el piloto.

## Alternativas consideradas
- Tratar a Unity Catalog como almacenamiento: conceptualmente erróneo.
