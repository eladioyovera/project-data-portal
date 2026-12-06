# ADR-0008: `AUTH_MODE` separado de `INTEGRATIONS_MODE`

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RNF-01, S-08

## Contexto
El plan original activaba el login simulado con `INTEGRATIONS_MODE=mock`, lo que acopla dos preocupaciones distintas y permite activar el login simulado por arrastre.

## Decisión
La autenticación se controla con `AUTH_MODE=mock|entra`, independiente de `INTEGRATIONS_MODE`. `AUTH_MODE=mock` solo se permite con `ENVIRONMENT=local|test`; en otro caso el backend se niega a arrancar.

## Consecuencias
- (+) Se puede probar Entra ID real con integraciones simuladas.
- (+) El login simulado no puede llegar a un entorno real.
- (−) Una variable más que configurar.

## Alternativas consideradas
- Login simulado atado a `INTEGRATIONS_MODE=mock`.
