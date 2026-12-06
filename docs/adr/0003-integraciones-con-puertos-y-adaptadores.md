# ADR-0003: Integraciones detrás de puertos con adaptadores Mock y Real

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RNF-19, ADR-0011

## Contexto
El desarrollo, las pruebas y la demo H1 deben poder hacerse sin acceso a recursos de Azure, y el piloto debe usar los servicios reales sin cambiar la lógica del portal.

## Decisión
Cada plataforma externa se accede por un puerto (interfaz `Protocol` en `backend/app/integrations/<plataforma>/port.py`) con dos adaptadores: `Mock` y `Real`. La implementación se selecciona con `INTEGRATIONS_MODE=mock|real` en un único punto de composición. Los módulos de dominio dependen solo del puerto. Un mismo conjunto de pruebas de contrato se ejecuta contra ambos adaptadores.

## Consecuencias
- (+) Desarrollo y CI sin Azure; demo reproducible.
- (+) Cambiar a real es configuración, no código.
- (−) Hay que mantener los Mocks fieles al contrato real (lo garantizan las pruebas de contrato).

## Alternativas consideradas
- Desarrollar solo contra recursos reales: bloquea el avance y encarece las pruebas.
