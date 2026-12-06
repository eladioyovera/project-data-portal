# ADR-0017: Auditoría *fail-closed* e inmutable en base de datos

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RF-06, RF-22, RF-23, RNF-08, RNF-09, RNF-25, OBJ-05, ADR-0016

## Contexto
RF-22 exige registrar inicios de sesión, lanzamientos de pipelines, consultas a datos sensibles y exportaciones, de forma inmutable desde la interfaz. OBJ-05 pide que el 100 % de los accesos a datos personales queden auditados, y la Ley N° 29733 exige trazabilidad. Si el registro de auditoría falla después de ejecutar la acción, se pierde trazabilidad. Si se registra antes y la acción falla, queda constancia de un intento, lo cual es aceptable e incluso deseable.

## Decisión
- **Fail-closed:** toda acción sensible registra su evento **antes** de ejecutarse. Si el evento no se puede escribir, la acción no se ejecuta y la API responde `503 AUDIT_UNAVAILABLE`. Así, `pipeline.run` significa "solicitud de ejecución". El identificador de la ejecución (`run_id`) se vincula al evento por `correlation_id`, que se guarda en el evento y en los logs.
- **Excepción `auth.login`:** el inicio de sesión ya ocurrió en Entra ID. El frontend lo informa al backend (`POST /auth/session`) y, si el registro falla, se rechaza el acceso al portal (también fail-closed).
- **Inmutabilidad:** la API no expone actualización ni borrado de eventos. Además, un trigger de PostgreSQL rechaza todo `UPDATE` y todo `DELETE` de eventos con menos de 12 meses (RNF-09), lo que permite depurar por retención pero no alterar el historial reciente.
- **Contenido:** el evento guarda `user_oid`, el correo del usuario, la acción, el recurso, el `correlation_id` y detalles mínimos (JSON). Nunca guarda tokens. Los detalles no incluyen datos personales de hogares (RNF-25).
- **API pública:** el módulo `auditoria` expone `AuditLogger` (`registrar(...)`) como dependencia que usan los demás módulos (ADR-0011).

## Consecuencias
- (+) Ninguna acción sensible queda sin rastro; el historial no se puede alterar ni siquiera con acceso SQL de la aplicación.
- (+) Comportamiento predecible: si la base de datos del portal no está disponible, las acciones sensibles se bloquean y las lecturas no sensibles siguen funcionando (RNF-16).
- (−) La disponibilidad de las acciones sensibles depende de PostgreSQL.
- (−) Un intento fallido también queda registrado como `pipeline.run`; el resultado se consulta en la plataforma de orquestación.

## Alternativas consideradas
- Registrar después de ejecutar: posible pérdida de trazabilidad si falla la escritura.
- Cola o outbox asíncrono: más robusto ante caídas breves, pero complejidad innecesaria para el MVP. Se puede adoptar en H2 con un ADR nuevo.
