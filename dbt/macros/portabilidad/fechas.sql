{#- Fecha en texto (ISO o dd/mm/aaaa) a date; nula si no se puede interpretar. -#}
{% macro parse_fecha(columna) -%}
    {{ return(adapter.dispatch('parse_fecha', 'foncodes')(columna)) }}
{%- endmacro %}

{% macro default__parse_fecha(columna) -%}
    cast(coalesce(
        try_to_timestamp(trim({{ columna }}), 'yyyy-MM-dd'),
        try_to_timestamp(trim({{ columna }}), 'dd/MM/yyyy')
    ) as date)
{%- endmacro %}

{% macro duckdb__parse_fecha(columna) -%}
    cast(coalesce(
        try_strptime(trim({{ columna }}), '%Y-%m-%d'),
        try_strptime(trim({{ columna }}), '%d/%m/%Y')
    ) as date)
{%- endmacro %}
