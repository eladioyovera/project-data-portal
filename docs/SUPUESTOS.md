# Supuestos y decisiones

Registro de supuestos ante requerimientos ambiguos y de decisiones de alcance. Cada entrada indica con quién validarla. Al confirmarse o descartarse, se actualiza el estado y el documento afectado.

Estados: **Vigente** (se trabaja así), **Por validar** (se trabaja así, pero requiere confirmación de FONCODES), **Descartado**.

| ID | Fecha | Supuesto / decisión | Motivo | Documentos afectados | Validar con | Estado |
|---|---|---|---|---|---|---|
| S-01 | 2026-12-06 | El trabajo se divide en H1 (demo de postulación, 14-dic-2026, mocks y datos sintéticos) y H2 (piloto con datos reales desde enero de 2027) | Las bases exigen producto funcional y la postulación cierra en 8 días | 01 §5, 02 §9, 07 | Equipo | Vigente |
| S-02 | 2026-12-06 | En H1 se ejecutan las fases 0 a 3 completas y un subconjunto de las fases 4 a 6; el resto se completa en orden antes de la fase 7 | Compatibilizar la regla de "no saltar fases" con el plazo | 07, CLAUDE.md | Equipo | Vigente |
| S-03 | 2026-12-06 | El data steward no es un rol técnico separado: lo ejerce el rol `data_engineer` | No figura entre los 5 roles ni grupos definidos | 01 §6, 02 RF-11/RF-12, 06 §2 | FONCODES (quién será el steward) | Por validar |
| S-04 | 2026-12-06 | El directivo (`viewer`) puede exportar reportes, pero solo datos agregados de gold sin columnas sensibles | Su descripción incluye "reportes", pero la API original no le daba permiso de exportación | 01 §6, 02 RF-21, 06 §3.5 | FONCODES | Por validar |
| S-05 | 2026-12-06 | RF-25 es la única excepción a "el backend no mueve datos": solo transfiere el archivo a la zona de aterrizaje, sin transformarlo | Contradicción entre RF-25 y el principio de capa delgada | 02 RF-25 | Equipo | Vigente |
| S-06 | 2026-12-06 | `data.view_sensitive` se registra cuando una respuesta devuelve valores sensibles sin enmascarar; ver metadatos del catálogo no cuenta | El portal casi no devuelve filas de datos; hacía falta definir el disparador | 02 RF-22, 06 §4 | Equipo / auditor de FONCODES | Vigente |
| S-07 | 2026-12-06 | Los roles se leen del claim `roles` (App Roles de Entra ID asignados a grupos), no del claim `groups` | El claim `groups` se omite con más de 200 grupos; desacopla IDs de grupo del código | 01 §6, 03 RNF-02, ADR-0007, 06 §2 y §5 | TI de FONCODES (permiso para registrar la app y sus App Roles) | Por validar |
| S-08 | 2026-12-06 | `AUTH_MODE` (mock/entra) es independiente de `INTEGRATIONS_MODE`; `AUTH_MODE=mock` solo con `ENVIRONMENT=local/test` | Evitar que el login simulado se active por arrastre en un entorno real | 03 RNF-01, ADR-0008, 06 §5, 07 fase 1 | Equipo | Vigente |
| S-09 | 2026-12-06 | dbt corre en local sobre DuckDB (target `local`) y en Databricks (target `dev`); en modo mock el backend lee los resultados de DuckDB | Desarrollar y demostrar sin workspace de Databricks; prueba el plan B (RNF-31) | 03 RNF-31, ADR-0009, 05 §1.1, 07 fase 3 | Equipo | Vigente |
| S-10 | 2026-12-06 | En modo mock los tableros RF-18 y RF-19 se muestran con una vista de demostración propia (`/dashboards/{id}/demo-data`); en real se embebe Power BI | Power BI Embedded requiere tenant y capacidad reales; no se reconstruye un motor de BI | 02 RF-17, ADR-0010, 06 §3.5 | Equipo | Vigente |
| S-11 | 2026-12-06 | Todos los datos del repositorio y de la demo son sintéticos | Ley 29733 y ausencia de acceso a datos reales | 05 §1.1, CLAUDE.md | Equipo | Vigente |
| S-12 | 2026-12-06 | La nube es Azure hasta que FONCODES confirme lo contrario | Pregunta abierta 2 del doc 07 | 01 §7, 03 RNF-10 | FONCODES | Por validar |
| S-13 | 2026-12-06 | Las entidades y campos del modelo de datos son una propuesta basada en el pliego | No se conoce el esquema real del SGP ni los instrumentos de línea base y salida | 05 | FONCODES | Por validar |
| S-14 | 2026-12-06 | Push y pull requests los hace manualmente el responsable del repositorio; el desarrollo trabaja en ramas locales por fase o funcionalidad | Indicación del responsable del repositorio | ADR-0013, CLAUDE.md | Equipo | Vigente |
