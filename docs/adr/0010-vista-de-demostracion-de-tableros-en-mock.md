# ADR-0010: Vista de demostración de tableros en modo mock

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RF-17, RF-18, RF-19, S-10

## Contexto
Power BI Embedded requiere tenant y capacidad reales. La demo H1 debe mostrar los tableros de RF-18 y RF-19.

## Decisión
En `INTEGRATIONS_MODE=mock`, el endpoint `GET /dashboards/{id}/demo-data` entrega series agregadas de la capa gold sintética y el frontend las muestra en una vista de demostración. El endpoint responde 404 en modo real, donde se embebe Power BI.

## Consecuencias
- (+) La demo muestra los tableros de punta a punta.
- (−) Código que solo existe para la demo; se aísla en el módulo `dashboards` y no crece hacia un motor de BI (ADR-0001).

## Alternativas consideradas
- Esperar al piloto para mostrar tableros: debilita la postulación.
