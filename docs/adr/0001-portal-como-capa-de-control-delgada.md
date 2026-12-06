# ADR-0001: Portal como capa de control delgada

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RF-04 a RF-21, R-04

## Contexto
FONCODES necesita unificar el acceso y el control sobre ingesta, almacenamiento, gobierno, transformación y visualización de datos. Existen plataformas maduras (ADF, Databricks, dbt, Unity Catalog, Power BI) que resuelven cada parte.

## Decisión
El portal es una capa de control: orquesta, monitorea, gobierna y unifica el acceso a esas plataformas. No procesa ni transforma datos, no almacena datos analíticos y no reconstruye motores de BI.

## Consecuencias
- (+) Menor superficie de código y riesgo; se apoya en componentes probados.
- (+) Alcance acotado, coherente con el riesgo R-04 (sobreconstrucción).
- (−) Dependencia de las APIs de terceros; requiere degradación controlada (RNF-16).

## Alternativas consideradas
- Plataforma de datos propia: costosa, lenta y duplicaría capacidades existentes.
