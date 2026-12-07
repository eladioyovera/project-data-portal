{#-
  Lee una tabla bronze (ADR-0019): el seed sintético en local, la fuente cargada por ADF en
  Databricks. Con ref() dbt ordena seed → modelo; con source() lee lo que dejó la ingesta.
-#}
{% macro bronze(tabla) -%}
    {%- if var('bronze_desde_seeds') | string | lower == 'true' -%}
        {{ ref(tabla) }}
    {%- else -%}
        {{ source('bronze', tabla) }}
    {%- endif -%}
{%- endmacro %}
