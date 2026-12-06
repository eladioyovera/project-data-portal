# 02 — Requerimientos funcionales

Prioridad: **M** = Must (MVP), **S** = Should, **C** = Could.

## 1. Autenticación y autorización
| ID | Requerimiento | Prioridad | Criterios de aceptación |
|---|---|---|---|
| RF-01 | El usuario inicia sesión con SSO de Microsoft Entra ID (OIDC) | M | Sin credenciales propias; redirección a Entra ID y retorno con sesión válida |
| RF-02 | El sistema asigna permisos según los App Roles de Entra ID (claim `roles`), asignados a grupos | M | Cada rol (admin, ingeniero, analista, directivo, auditor) ve solo sus módulos |
| RF-03 | El backend valida el token en cada petición | M | Petición sin token o con token inválido responde 401 |

## 2. Estado de pipelines (orquestación)
| ID | Requerimiento | Prioridad | Criterios de aceptación |
|---|---|---|---|
| RF-04 | Mostrar un semáforo por fuente de datos con último éxito, filas cargadas y errores | M | Estado verde, ámbar o rojo visible por fuente; datos obtenidos de la API de ADF y Databricks Jobs |
| RF-05 | Listar el historial de ejecuciones de cada pipeline | M | Muestra fecha, duración, estado y enlace al detalle |
| RF-06 | Lanzar un pipeline o job bajo demanda | M | Solo roles admin e ingeniero; registra evento de auditoría; muestra confirmación y estado resultante |
| RF-07 | Mostrar el detalle de errores de una ejecución fallida | S | Mensaje de error y actividad que falló |
| RF-08 | Notificar al responsable cuando un pipeline falla | C | Envío de correo o notificación configurable |

## 3. Calidad de datos
| ID | Requerimiento | Prioridad | Criterios de aceptación |
|---|---|---|---|
| RF-09 | Mostrar resultados de los tests de dbt por modelo y por ejecución | M | Aprobados, fallidos y advertencias, con fecha |
| RF-10 | Mostrar métricas de calidad: duplicados, nulos, campos fuera de rango y completitud | M | Porcentajes por tabla y por fuente, con tendencia entre ejecuciones |
| RF-11 | Listar registros candidatos a duplicado para revisión | S | Lista paginada con puntaje de similitud y fuentes de origen; datos personales enmascarados salvo para el rol `data_engineer` (data steward); cada consulta sin enmascarar registra `data.view_sensitive` |
| RF-12 | Permitir al data steward (rol `data_engineer` en el MVP) confirmar o descartar un duplicado | C | Decisión registrada y aplicada en la siguiente ejecución |

## 4. Catálogo y linaje
| ID | Requerimiento | Prioridad | Criterios de aceptación |
|---|---|---|---|
| RF-13 | Navegar el catálogo (catálogo, esquema, tabla) tomado de Unity Catalog | M | Árbol navegable con descripción y propietario |
| RF-14 | Ver el linaje de una tabla o indicador hasta su fuente | M | Grafo con tablas origen y destino |
| RF-15 | Buscar tablas y columnas por nombre o descripción | S | Búsqueda con resultados en menos de 2 s |
| RF-16 | Marcar y respetar columnas sensibles (datos personales) | M | Columnas etiquetadas; acceso restringido por rol |

## 5. Tableros e indicadores
| ID | Requerimiento | Prioridad | Criterios de aceptación |
|---|---|---|---|
| RF-17 | Acceso único a los tableros de Power BI y Databricks Dashboards | M | Listado de tableros según el rol; apertura embebida o enlazada sin nuevo inicio de sesión. En modo mock (H1) se muestra una vista de demostración con datos sintéticos de la capa gold en lugar del embebido |
| RF-18 | Tablero de clasificación de emprendimientos por línea, tipo y nivel de avance, con su evolución | M | Filtros por portafolio, región y periodo |
| RF-19 | Tablero de línea base y de salida integradas por portafolio | M | Comparativa de variables clave entre línea base y salida |
| RF-20 | Indicadores operativos y de resultado con definición documentada | M | Cada indicador muestra fórmula, fuente y periodicidad |
| RF-21 | Exportar reportes a Excel y PDF | M | Roles admin, analista y directivo. La exportación respeta los filtros aplicados y los permisos del usuario. El directivo solo exporta datos agregados (gold) sin columnas sensibles. H1: Excel; PDF en H2 |

## 6. Auditoría y administración
| ID | Requerimiento | Prioridad | Criterios de aceptación |
|---|---|---|---|
| RF-22 | Registrar eventos: inicio de sesión, lanzamiento de pipelines, consultas a datos sensibles y exportaciones | M | Registro con usuario, fecha, acción y recurso; inmutable desde la interfaz. "Consulta a datos sensibles" (`data.view_sensitive`) = toda respuesta que devuelva valores de columnas sensibles **sin enmascarar** (p. ej., candidatos a duplicado o exportaciones con detalle). Ver metadatos del catálogo (nombres de columnas y etiquetas) no cuenta como consulta sensible |
| RF-23 | Consultar y filtrar el registro de auditoría | M | Solo rol auditor y admin; filtros por usuario, fecha y acción |
| RF-24 | Administrar conexiones a las plataformas (URLs, identificadores) | S | Credenciales por variables de entorno o Key Vault; nunca visibles en la interfaz |
| RF-25 | Cargar manualmente un archivo Excel para su ingesta | S | Valida formato, deja el archivo en la zona de aterrizaje y dispara el pipeline. Única excepción a "el backend no mueve datos": solo transfiere el archivo tal cual, sin leerlo ni transformarlo más allá de la validación de formato |

## 7. Matriz de trazabilidad con el reto
| Requerimiento del Reto 2 | Requerimientos funcionales |
|---|---|
| Unificar y depurar registros de distintas fuentes | RF-04, RF-05, RF-06, RF-09, RF-10, RF-11, RF-12, RF-25 |
| Tablero de clasificación de emprendimientos y su evolución | RF-17, RF-18 |
| Integrar línea de base y de salida por portafolio | RF-19 |
| Indicadores operativos y de resultado con reportes exportables | RF-20, RF-21 |
| Gobierno y protección de datos (transversal) | RF-01, RF-02, RF-13, RF-14, RF-16, RF-22, RF-23 |

## 8. Historias de usuario principales
1. **Como ingeniero de datos**, quiero ver qué fuente falló y por qué, para corregirla sin entrar a cada herramienta.
2. **Como analista**, quiero saber de qué fuente viene un indicador, para confiar en él.
3. **Como directivo**, quiero abrir el tablero de emprendimientos desde un solo lugar, para decidir sin pedir reportes.
4. **Como auditor**, quiero saber quién consultó datos personales y cuándo, para cumplir la Ley 29733.
5. **Como data steward** (rol `data_engineer` en el MVP), quiero revisar duplicados sospechosos, para mantener limpia la base de usuarios.

## 9. Alcance por hito
H1 = demo de postulación (14-dic-2026, mocks y datos sintéticos). H2 = piloto con FONCODES (datos reales). "Parcial" indica qué parte entra en H1.

| RF | Prioridad | H1 (14-dic) | H2 (piloto) |
|---|---|---|---|
| RF-01 | M | Parcial: login simulado (`AUTH_MODE=mock`) + integración Entra ID configurable | Entra ID real |
| RF-02 | M | Sí | Sí |
| RF-03 | M | Sí | Sí |
| RF-04 | M | Sí (Mock) | Real (ADF + Databricks Jobs) |
| RF-05 | M | Sí (Mock) | Real |
| RF-06 | M | Sí (Mock) | Real |
| RF-07 | S | Sí (Mock) | Real |
| RF-08 | C | No | Sí |
| RF-09 | M | Sí (resultados de dbt sobre DuckDB) | Real (Databricks) |
| RF-10 | M | Sí | Real |
| RF-11 | S | Sí | Real |
| RF-12 | C | No | Sí |
| RF-13 | M | Sí (Mock de Unity Catalog) | Real |
| RF-14 | M | Sí (linaje desde Mock alineado al proyecto dbt) | Real |
| RF-15 | S | Parcial: búsqueda sobre el Mock | Real |
| RF-16 | M | Sí (etiquetas y enmascaramiento por rol) | Real (etiquetas de Unity Catalog) |
| RF-17 | M | Parcial: listado + vista de demostración | Embebido de Power BI |
| RF-18 | M | Sí (vista de demostración con datos sintéticos) | Tablero Power BI |
| RF-19 | M | Sí (vista de demostración con datos sintéticos) | Tablero Power BI |
| RF-20 | M | Sí | Sí, con definiciones validadas por FONCODES |
| RF-21 | M | Parcial: Excel | Excel y PDF |
| RF-22 | M | Parcial: `auth.login`, `pipeline.run`, `data.view_sensitive`, `report.export` | Todos los eventos |
| RF-23 | M | Sí | Sí |
| RF-24 | S | No | Sí |
| RF-25 | S | No | Sí |
