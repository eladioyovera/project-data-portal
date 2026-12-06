# ADR-0002: El frontend solo habla con el backend propio

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RNF-02, RNF-06, RF-17

## Contexto
El portal accede a servicios de Azure que requieren credenciales de servicio y permisos sensibles.

## Decisión
El frontend Next.js consume únicamente la API del backend propio. Nunca llama directamente a ADF, Databricks, Unity Catalog ni Power BI. Los tokens de embebido de Power BI los emite el backend.

## Consecuencias
- (+) Las credenciales de servicio nunca llegan al navegador.
- (+) Autorización y auditoría centralizadas en el backend.
- (−) El backend actúa como intermediario y debe cachear para cumplir RNF-12.

## Alternativas consideradas
- Llamadas directas a las APIs de Azure desde el navegador: expone permisos y dispersa la autorización.
