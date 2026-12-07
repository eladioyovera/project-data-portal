{#-
  Seudonimización del documento (RNF-03, doc 05 §3.3): SHA-256 con sal. La sal es obligatoria
  fuera de `local` (DBT_HASH_SALT); en local hay un valor fijo porque los datos son sintéticos.
-#}
{% macro sal_documento() -%}
    {%- if target.name == 'local' -%}
        {{ return(env_var('DBT_HASH_SALT', 'sal-local-datos-sinteticos')) }}
    {%- else -%}
        {{ return(env_var('DBT_HASH_SALT')) }}
    {%- endif -%}
{%- endmacro %}

{% macro hash_documento(columna) -%}
    {{ return(adapter.dispatch('hash_documento', 'foncodes')(columna)) }}
{%- endmacro %}

{% macro default__hash_documento(columna) -%}
    case when {{ columna }} is not null
        then sha2(concat('{{ sal_documento() }}', {{ columna }}), 256) end
{%- endmacro %}

{% macro duckdb__hash_documento(columna) -%}
    case when {{ columna }} is not null
        then sha256('{{ sal_documento() }}' || {{ columna }}) end
{%- endmacro %}
