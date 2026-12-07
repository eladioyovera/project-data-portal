# 01 — Visión y alcance

## 1. Contexto
FONCODES (programa del MIDIS) financia proyectos productivos y emprendimientos en hogares rurales en situación de pobreza, bajo el modelo de Núcleo Ejecutor. Sus datos de usuarios, agentes, proyectos y emprendimientos están dispersos entre el SGP, archivos Excel, Drive y correo, con campos no uniformes y duplicados. Desde el portafolio 2022 existen líneas de base y de salida que no se analizan de forma integrada.

La convocatoria FONCODES x UTEC Ventures (Reto 2, "Datos que deciden") pide convertir esa información en indicadores confiables para la toma de decisiones, integrándose al SGP y a la app móvil de campo, sin reemplazarlos.

## 2. Visión
**Dark**, un producto de ARKMAPIX (S-20): un **portal maestro** que unifica en una sola interfaz el control de plataformas de datos robustas (ingesta, almacenamiento, gobierno, transformación y visualización), de modo que FONCODES pueda ver el estado de sus datos, confiar en su calidad y consumir indicadores sin depender de conocimiento técnico profundo.

## 3. Principio de diseño
El portal es una **capa de control delgada**, no otra plataforma de datos.

| El portal SÍ hace | El portal NO hace |
|---|---|
| Orquestar y monitorear pipelines y jobs | Procesar ni transformar datos |
| Mostrar calidad, catálogo y linaje | Reemplazar el SGP ni la app de campo |
| Centralizar acceso a tableros | Reconstruir motores de BI |
| Gestionar roles y auditoría | Almacenar datos analíticos propios |

## 4. Objetivos
| ID | Objetivo | Indicador de éxito |
|---|---|---|
| OBJ-01 | Unificar registros de múltiples fuentes sin duplicados | Tasa de duplicados en silver menor al 1% en el alcance del piloto |
| OBJ-02 | Visibilizar clasificación y evolución de emprendimientos | Tablero con línea, tipo y nivel de avance operativo |
| OBJ-03 | Integrar línea de base y de salida por portafolio | Resultados comparables al menos para un portafolio piloto |
| OBJ-04 | Generar indicadores operativos y de resultado exportables | Reportes exportables a Excel y PDF |
| OBJ-05 | Dar trazabilidad y control de acceso a datos sensibles | 100% de accesos a datos personales auditados |

## 5. Alcance

El trabajo se organiza en dos hitos:

| Hito | Fecha | Objetivo | Entorno |
|---|---|---|---|
| **H1 — Demo de postulación** | 14-dic-2026 (cierre de la convocatoria) | Producto funcional demostrable de punta a punta | Local / contenedores, `INTEGRATIONS_MODE=mock`, datos sintéticos |
| **H2 — Piloto con FONCODES** | Desde enero de 2027 (si hay selección) | Validación con datos reales de un portafolio | Azure, `INTEGRATIONS_MODE=real` |

### 5.1 Hito H1 — Demo de postulación (14-dic-2026)
Las bases exigen "producto desarrollado (al menos un MVP)"; no se aceptan ideas. H1 entrega una demo funcional **sin depender de recursos de Azure**:

**Incluido en H1**
- Fases 0 a 3 completas del plan (doc 07): repositorio, CI, entorno local, autenticación (simulada y Entra ID configurable), pipelines contra Mock y modelo dbt con datos sintéticos sobre DuckDB.
- Subconjunto de las fases 4 a 6: vistas de calidad (RF-09, RF-10, RF-11), catálogo y linaje desde Mock (RF-13, RF-14, RF-16), listado de tableros y vista de demostración de los dos tableros base (RF-17, RF-18, RF-19), indicadores documentados (RF-20), exportación a Excel (RF-21), auditoría básica y su consulta (RF-22, RF-23).
- Datos 100 % sintéticos; ningún dato real de FONCODES.

**Fuera de H1 (pasa a H2)**
- Conexión real con ADF, Databricks, Unity Catalog y Power BI, e infraestructura en Azure.
- Exportación a PDF, notificaciones (RF-08), administración de conexiones (RF-24), carga manual de Excel (RF-25), decisión sobre duplicados (RF-12).
- Endurecimiento completo de la fase 6 (rate limiting, revisión OWASP formal, cobertura ≥ 70 %).

El detalle por requerimiento está en el doc 02, sección 9.

### 5.2 Hito H2 — Piloto (MVP con datos reales)
**Incluido**
- Un portafolio (el más reciente con línea base y de salida disponible).
- Entre 2 y 3 fuentes: SGP (API o base de datos), un conjunto de Excel/Drive y, opcionalmente, correo.
- Módulos del portal: estado de pipelines, calidad de datos, catálogo y linaje, tableros, accesos y auditoría, ejecución bajo demanda.
- Un tablero de clasificación de emprendimientos y un tablero de resultados por portafolio.

**Excluido del MVP**
- Todos los portafolios históricos.
- Sincronización en tiempo real con la app móvil de campo.
- Módulos de normativa (Reto 1) y expedientes técnicos (Reto 3).
- Motor propio de machine learning.

## 6. Actores y roles
| Rol | Descripción | App Role de Entra ID | Grupo Entra ID sugerido (al que se asigna el App Role) |
|---|---|---|---|
| Administrador | Gestiona usuarios, conexiones y configuración | `portal.admin` | `portal-admin` |
| Ingeniero de datos | Opera pipelines, jobs y calidad; **ejerce de data steward en el MVP** | `portal.data_engineer` | `portal-data-eng` |
| Analista | Consulta tableros, indicadores y catálogo; exporta reportes | `portal.analyst` | `portal-analyst` |
| Directivo | Lectura de tableros y exportación de reportes agregados (sin datos personales) | `portal.viewer` | `portal-viewer` |
| Auditor | Consulta registros de auditoría | `portal.auditor` | `portal-auditor` |

Los roles llegan al backend en el claim `roles` del token (App Roles), no en el claim `groups`, para evitar el límite de 200 grupos por token. Los grupos se usan solo para asignar App Roles a las personas en Entra ID.

El **data steward** (historias de usuario, RF-11, RF-12) no es un rol técnico separado en el MVP: lo ejerce una persona con rol `data_engineer`. Si FONCODES designa un steward sin perfil técnico, se evaluará un App Role propio en H2 (ver `docs/SUPUESTOS.md`).

## 7. Restricciones y supuestos
- Cumplimiento de la **Ley N° 29733** de Protección de Datos Personales.
- La nube y región deben ser aceptables para FONCODES; asumir Azure hasta confirmar lo contrario.
- La integración con el SGP depende de si ofrece API o solo acceso a base de datos (por confirmar con FONCODES).
- La conectividad rural afecta a la app de campo, no al portal; las cargas desde campo pueden llegar con retraso.
- Los costos de Databricks y Azure deben ser sostenibles para la entidad; se prevé un plan B liviano (PostgreSQL o DuckDB más dbt). El proyecto dbt ya corre sobre DuckDB en desarrollo local, lo que deja probado ese plan B.
- **Plazo:** la postulación cierra el 14-dic-2026; todo lo que no entre en H1 queda planificado para H2.

## 8. Riesgos principales
| ID | Riesgo | Impacto | Mitigación |
|---|---|---|---|
| R-01 | SGP sin API de acceso | Alto | Extracción por base de datos o exportaciones programadas |
| R-02 | Esquemas de línea base cambian entre portafolios | Alto | Armonización de variables y diccionario de datos versionado |
| R-03 | Datos personales expuestos | Alto | Anonimización, control por rol y auditoría |
| R-04 | Sobreconstrucción del portal | Medio | Mantenerlo como capa delgada y acotar el MVP |
| R-05 | Costo no sostenible tras el piloto | Medio | Plan B liviano documentado |
| R-06 | Sin responsable de calidad del dato en FONCODES | Medio | Definir un data steward en el piloto |
| R-07 | Plazo de postulación corto (8 días) | Alto | Hito H1 acotado, desarrollado contra mocks y datos sintéticos |
| R-08 | La demo con mocks se percibe como "no real" | Medio | Contratos de integración idénticos para Mock y Real; mostrar arquitectura y pruebas de contrato |

## 9. Criterios de evaluación de la convocatoria y cómo se cubren
| Criterio (peso) | Cobertura |
|---|---|
| Alineamiento con el reto (30%) | Cada requerimiento del reto mapea a un RF (ver doc 02, sección 7) |
| Viabilidad e integración (30%) | Integración por interfaces con SGP; mocks y alcance acotado |
| Madurez y tracción (20%) | Componentes probados (ADF, Databricks, dbt) y caso previo a presentar |
| Equipo (20%) | Fuera del alcance de este documento |
