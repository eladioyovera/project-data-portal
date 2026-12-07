{#-
  RF-09 (ADR-0019): resultados de cada prueba de dbt, acumulados entre ejecuciones en
  silver.quality_test_results. La tabla se crea al iniciar y se llena al terminar.
-#}
{% macro relacion_resultados_tests() -%}
    {{ return(api.Relation.create(
        database=target.database, schema='silver', identifier='quality_test_results')) }}
{%- endmacro %}

{% macro crear_esquema_resultados_tests() -%}
    create schema if not exists {{ relacion_resultados_tests().without_identifier() }}
{%- endmacro %}

{% macro crear_tabla_resultados_tests() -%}
    {%- set rel = relacion_resultados_tests() -%}
    create table if not exists {{ rel }} (
        invocation_id {{ dbt.type_string() }},
        ejecutado_en {{ dbt.type_timestamp() }},
        prueba {{ dbt.type_string() }},
        modelo {{ dbt.type_string() }},
        columna {{ dbt.type_string() }},
        estado {{ dbt.type_string() }},
        severidad {{ dbt.type_string() }},
        fallas {{ dbt.type_int() }},
        mensaje {{ dbt.type_string() }},
        duracion_segundos {{ dbt.type_float() }}
    )
{%- endmacro %}

{% macro _literal(valor) -%}
    {%- if valor is none -%}null{%- else -%}
    '{{ valor | string | replace("'", "´") | replace("\\", "/") | truncate(1000, true, "…") }}'
    {%- endif -%}
{%- endmacro %}

{% macro guardar_resultados_tests(results) -%}
    {%- if execute -%}
    {%- set filas = [] -%}
    {%- for r in results if r.node.resource_type == 'test' -%}
        {%- set modelo = (r.node.attached_node or '').split('.')[-1] -%}
        {%- do filas.append(
            "(" ~ _literal(invocation_id) ~ ", cast(" ~ _literal(run_started_at.strftime('%Y-%m-%d %H:%M:%S'))
            ~ " as " ~ dbt.type_timestamp() ~ "), " ~ _literal(r.node.name) ~ ", "
            ~ _literal(modelo or none) ~ ", " ~ _literal(r.node.column_name) ~ ", "
            ~ _literal(r.status) ~ ", " ~ _literal(r.node.config.severity | lower) ~ ", "
            ~ (r.failures if r.failures is not none else 'null') ~ ", "
            ~ _literal(r.message if r.status != 'pass' else none) ~ ", "
            ~ (r.execution_time | round(3)) ~ ")"
        ) -%}
    {%- endfor -%}
    {%- if filas -%}
    insert into {{ relacion_resultados_tests() }} values {{ filas | join(', ') }}
    {%- endif -%}
    {%- endif -%}
{%- endmacro %}
