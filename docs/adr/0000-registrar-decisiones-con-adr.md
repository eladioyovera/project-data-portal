# ADR-0000: Registrar las decisiones de arquitectura con ADR

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RNF-23

## Contexto
Las decisiones de arquitectura del portal estaban dispersas en una tabla dentro de `docs/04-arquitectura.md`, sin contexto, consecuencias ni historial. El proyecto se desarrollará por fases, con varias personas y con Claude Code, y será evaluado por terceros (UTEC Ventures, FONCODES), por lo que el *porqué* de cada decisión debe quedar trazable.

## Decisión
- Cada decisión de arquitectura significativa se registra como un ADR en `docs/adr/`, con el formato de `docs/adr/plantilla.md` (variante en español de MADR).
- Nombre de archivo: `NNNN-titulo-en-kebab-case.md`, numeración correlativa de cuatro dígitos. Los números no se reutilizan.
- Estados: `Propuesto`, `Aceptado`, `Rechazado`, `Obsoleto`, `Reemplazado por ADR-NNNN`.
- Un ADR aceptado no se reescribe: si la decisión cambia, se crea un ADR nuevo y el anterior pasa a `Reemplazado por ADR-NNNN`.
- Se escribe el ADR **antes** de implementar la decisión, y el commit que lo introduce usa el tipo `docs(ADR-NNNN): …`.
- El índice vive en `docs/adr/README.md`.
- Se considera significativa toda decisión que afecte la estructura de módulos, las integraciones externas, la seguridad, el modelo de datos, el despliegue o que sea costosa de revertir.

## Consecuencias
- (+) Historial auditable de decisiones, útil para la evaluación y el traspaso a FONCODES.
- (+) Claude Code tiene reglas explícitas que respetar.
- (−) Pequeño costo de escritura por decisión.

## Alternativas consideradas
- Mantener la tabla en `04-arquitectura.md`: sin contexto ni historial.
- Wiki externa: se separa del código y no se versiona con él.
