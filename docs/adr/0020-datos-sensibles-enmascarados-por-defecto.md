# ADR-0020: Datos sensibles enmascarados por defecto, revelado explícito y auditado, y catálogo sin valores

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RF-11, RF-13, RF-16, RF-22, RNF-03, RNF-25, S-06, S-28, S-29, ADR-0017

## Contexto
La fase 4 es la primera en devolver datos personales: los candidatos a duplicado (RF-11) muestran nombre y fecha de nacimiento de personas de `dim_persona`. RF-11 pide enmascararlos salvo para el data steward (`data_engineer`) y registrar `data.view_sensitive` en cada consulta sin enmascarar. RF-16 pide etiquetar las columnas sensibles y restringir su acceso por rol. El catálogo (RF-13) muestra metadatos de las mismas tablas. Ley 29733: minimización y trazabilidad del acceso.

## Decisión
- **Fuente de la etiqueta:** una columna es sensible si su metadato `sensible: true` está en dbt, que en Databricks se traduce en la etiqueta de Unity Catalog. El portal no mantiene una lista propia.
- **Quién puede ver valores:** solo `data_engineer`. La regla vive en `app/core/privacy.py` (`can_view_sensitive`), junto con las funciones de enmascarado; todos los módulos la usan.
- **Enmascarado por defecto, también para `data_engineer`:** las respuestas que contienen valores sensibles los devuelven enmascarados (iniciales de cada palabra; fecha reducida al año). El `data_engineer` pide el valor real con un parámetro explícito (`revelar=true`); otro rol que lo pida recibe 403.
- **Auditoría fail-closed:** antes de devolver valores sin enmascarar se registra `data.view_sensitive` con el recurso, la página y la cantidad de registros (nunca los valores). Si no se puede registrar, 503 y no se devuelven (ADR-0017).
- **Catálogo sin valores:** el catálogo devuelve solo metadatos (nombres, tipos, descripciones, etiquetas, linaje), nunca filas. Las columnas sensibles se listan con `sensitive: true` y, para quien no puede verlas, `restricted: true`. Ver metadatos no genera `data.view_sensitive` (S-06).
- **Logs:** ningún valor sensible se escribe en logs (RNF-25); los eventos de auditoría guardan identificadores de recurso, no datos.

## Consecuencias
- (+) Privacidad por defecto: incluso el data steward ve datos personales solo cuando decide hacerlo, y cada vez queda registrada.
- (+) Una sola regla de acceso y de enmascarado, probada una vez.
- (+) El catálogo es útil para todos los roles sin exponer datos.
- (−) Un clic más para el data steward cuando necesita comparar nombres.
- (−) El enmascarado ocurre en el backend: en H2, con Databricks, conviene sumar máscaras de columna de Unity Catalog como segunda barrera (un ADR nuevo).

## Alternativas consideradas
- Mostrar sin enmascarar al `data_engineer` siempre: cumple RF-11 al pie de la letra, pero cada visita a la lista generaría un evento de auditoría aunque no necesitara los datos.
- Ocultar las columnas sensibles del catálogo a los demás roles: impide saber que el dato existe y dónde está, que es justamente lo que el catálogo debe responder.
- Máscaras de columna de Unity Catalog como única barrera: no existen en el modo mock (DuckDB) y no cubren la auditoría del portal.
