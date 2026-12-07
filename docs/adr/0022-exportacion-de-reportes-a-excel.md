# ADR-0022: Exportación de reportes a Excel generada por el backend desde gold, auditada y descargada por el BFF

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RF-17, RF-18, RF-19, RF-20, RF-21, RF-22, RNF-03, RNF-25, S-31, S-32, ADR-0002, ADR-0017, ADR-0020

## Contexto
RF-21 pide exportar reportes a Excel (PDF en H2) para admin, analista y directivo, respetando los filtros y los permisos. El directivo solo exporta datos agregados de gold sin columnas sensibles. Cada exportación se audita (`report.export`, RF-22). El frontend solo habla con el backend (ADR-0002) y su cliente `backendFetch` espera JSON. El backend no mueve datos: lee resultados y no procesa volúmenes.

## Decisión
- **Qué se exporta:** solo reportes definidos en el backend, cada uno sobre una tabla gold agregada: `clasificacion` (`mart_emprendimientos_clasificacion`, RF-18), `resultados` (`mart_resultados_portafolio`, RF-19) e `indicadores` (`ind_operativos` e `ind_resultado` con su definición, RF-20). No hay consultas libres ni columnas elegidas por el usuario. Como ninguna tabla gold tiene columnas sensibles, en H1 ningún reporte devuelve datos personales y la exportación nunca genera `data.view_sensitive`. Un reporte futuro con detalle sensible exigirá su propio control (ADR-0020).
- **Filtros:** los mismos que el tablero (portafolio, región, periodo), validados por el backend con la misma consulta que la vista. Lo que se ve es lo que se exporta.
- **Generación:** síncrona en el backend con `openpyxl` (modo de solo escritura), con un tope de 50 000 filas; si se supera, 422 y el usuario acota los filtros. El libro trae una hoja de datos y una hoja «Acerca de» con el reporte, la fuente, los filtros aplicados, la fecha de corte, quién lo exportó y cuándo.
- **Inyección de fórmulas:** todo texto que empiece por `=`, `+`, `-`, `@`, tabulador o retorno de carro se escribe con un apóstrofo delante, para que Excel no lo ejecute.
- **Auditoría fail-closed:** antes de generar se registra `report.export` con el reporte, el formato, los filtros y la cantidad de filas. Si no se puede registrar, 503 y no se entrega el archivo (ADR-0017).
- **Descarga:** un Route Handler de Next.js recibe el formulario, llama al backend con el token de la sesión y devuelve el archivo con `Content-Disposition: attachment`. El navegador nunca habla con el backend.

## Consecuencias
- (+) Exportar no puede revelar más de lo que la vista ya muestra, ni datos personales.
- (+) Un solo lugar define cada reporte: consulta, columnas y títulos.
- (+) El Excel se abre sin riesgo de fórmulas inyectadas desde los datos de origen.
- (−) La generación síncrona limita el tamaño; para reportes grandes en H2 hará falta una cola o exportar desde Databricks (un ADR nuevo).
- (−) Una dependencia más en el backend (`openpyxl`).

## Alternativas consideradas
- Generar el Excel en el navegador: obligaría a enviar todos los datos al cliente y dejaría la auditoría a merced del cliente.
- Exportar desde Power BI: no existe en el modo mock de H1, y en real deja el registro de auditoría fuera del portal.
- Consultas libres sobre gold: más flexibles, pero cada consulta tendría que validarse contra los permisos y el tope de filas.
