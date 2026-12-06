# 03 — Requerimientos no funcionales

## 1. Seguridad
| ID | Requerimiento | Verificación |
|---|---|---|
| RNF-01 | Autenticación exclusiva por Microsoft Entra ID (OIDC); sin contraseñas locales. El modo simulado (`AUTH_MODE=mock`) solo se permite con `ENVIRONMENT=local` o `test`: el backend se niega a arrancar si se activa en otro entorno | Revisión de configuración, prueba de login y test de arranque |
| RNF-02 | Autorización por roles basada en App Roles de Entra ID (claim `roles`), aplicada en el backend (no solo en la interfaz) | Tests de acceso denegado por rol |
| RNF-03 | Datos personales protegidos: acceso por rol, enmascaramiento o anonimización en vistas no autorizadas | Prueba con usuario sin permiso |
| RNF-04 | Secretos en variables de entorno o Azure Key Vault; nunca en el repositorio | Escaneo de secretos en CI |
| RNF-05 | Comunicación cifrada (TLS 1.2 o superior) en todos los enlaces | Revisión de configuración |
| RNF-06 | Principio de mínimo privilegio en los Service Principals que usa el backend | Revisión de permisos asignados |
| RNF-07 | Protección contra OWASP Top 10 (validación de entrada, CSRF, cabeceras seguras) | Revisión estática y pruebas |

## 2. Cumplimiento normativo
| ID | Requerimiento | Verificación |
|---|---|---|
| RNF-08 | Cumplir la Ley N° 29733 (Protección de Datos Personales): finalidad, acceso restringido y trazabilidad | Checklist de cumplimiento |
| RNF-09 | Retención de registros de auditoría por al menos 12 meses (ajustable según FONCODES) | Configuración de retención |
| RNF-10 | Datos alojados en la región y nube aprobadas por FONCODES | Confirmación documentada |

## 3. Rendimiento
| ID | Requerimiento | Meta |
|---|---|---|
| RNF-11 | Tiempo de carga de pantallas del portal (excluyendo tableros externos) | Menos de 3 s en el percentil 95 |
| RNF-12 | Respuesta de endpoints de lectura con caché de estados | Menos de 1 s en el percentil 95 |
| RNF-13 | Actualización del semáforo de pipelines | Máximo 60 s de retraso |
| RNF-14 | Búsqueda en catálogo | Menos de 2 s |

## 4. Disponibilidad y confiabilidad
| ID | Requerimiento | Meta |
|---|---|---|
| RNF-15 | Disponibilidad del portal en horario laboral | 99% mensual |
| RNF-16 | Degradación controlada si una plataforma externa no responde | El portal muestra "sin datos" con la última información conocida y el momento de su captura |
| RNF-17 | Reintentos con retroceso exponencial ante fallos transitorios de APIs externas | Máximo 3 reintentos |
| RNF-18 | Respaldo de la base propia del portal (PostgreSQL) | Diario, retención de 7 días |

## 5. Mantenibilidad y extensibilidad
| ID | Requerimiento | Verificación |
|---|---|---|
| RNF-19 | Cada integración externa detrás de una interfaz con implementación Mock y Real | Revisión de código |
| RNF-20 | Cobertura de pruebas unitarias mínima del 70% en servicios del backend | Reporte de cobertura en CI |
| RNF-21 | Código tipado (TypeScript en frontend; type hints en Python) con linter y formateador obligatorios | CI |
| RNF-22 | API documentada con OpenAPI generada automáticamente | Publicación en `/docs` |
| RNF-23 | Arquitectura modular por dominio (ADR-0011): sumar módulos (p. ej., Retos 1 y 3) sin modificar el núcleo ni los módulos existentes | Reglas de dependencia verificadas en CI con `import-linter` (backend) y ESLint (frontend) |
| RNF-33 | Toda decisión de arquitectura significativa queda registrada como ADR en `docs/adr/` antes de implementarse (ADR-0000) | Revisión en cada PR |

## 6. Observabilidad
| ID | Requerimiento | Verificación |
|---|---|---|
| RNF-24 | Logs estructurados (JSON) con identificador de correlación por petición | Revisión de logs |
| RNF-25 | Los logs no contienen datos personales ni tokens | Prueba y revisión |
| RNF-26 | Endpoint de salud (`/health`) y métricas básicas | Prueba automática |

## 7. Usabilidad y accesibilidad
| ID | Requerimiento | Verificación |
|---|---|---|
| RNF-27 | Interfaz en español | Revisión |
| RNF-28 | Diseño responsivo (escritorio y tablet) | Prueba manual |
| RNF-29 | Cumplimiento básico de accesibilidad WCAG 2.1 AA en componentes propios | Auditoría con herramienta automática |

## 8. Aplicabilidad por hito
En H1 (demo del 14-dic) se exigen: RNF-01 (con modo simulado), RNF-02, RNF-04, RNF-19, RNF-21, RNF-22, RNF-23, RNF-24, RNF-25, RNF-26, RNF-27, RNF-30 (solo Docker) y RNF-33. Los demás se verifican en H2. Las metas de rendimiento y disponibilidad (RNF-11 a RNF-18) solo tienen sentido contra plataformas reales.

## 9. Portabilidad y costo
| ID | Requerimiento | Verificación |
|---|---|---|
| RNF-30 | Despliegue contenedorizado (Docker) y reproducible por infraestructura como código | Despliegue de prueba |
| RNF-31 | Documentar un plan B liviano (PostgreSQL o DuckDB más dbt) si el costo de Databricks no es sostenible. El target dbt `local` sobre DuckDB sirve como prueba de concepto de este plan | Documento de alternativa y `dbt build --target local` en verde |
| RNF-32 | Estimación mensual de costos de nube documentada para el piloto | Documento de costos |
