# ADR-0007: Roles por App Roles de Entra ID (claim `roles`)

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RF-02, RNF-02, S-07

## Contexto
La versión inicial derivaba los roles del claim `groups`. Ese claim se omite cuando un usuario pertenece a más de 200 grupos y obliga a configurar IDs de grupo en variables de entorno.

## Decisión
Los roles se leen del claim `roles` del token, con App Roles definidos en el registro de la aplicación: `portal.admin`, `portal.data_engineer`, `portal.analyst`, `portal.viewer`, `portal.auditor`. Los grupos de Entra ID se usan solo para asignar esos App Roles a las personas.

## Consecuencias
- (+) Sin problema de exceso de grupos; nombres de rol estables en el código.
- (−) Requiere permiso de TI de FONCODES para registrar la app y sus App Roles (supuesto S-07).

## Alternativas consideradas
- Claim `groups` con IDs por variables de entorno.
