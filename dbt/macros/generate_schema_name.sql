{#- Esquemas bronze, silver y gold con su nombre exacto en todos los entornos (doc 05 §1). -#}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {{ (custom_schema_name or target.schema) | trim }}
{%- endmacro %}
