{#- regexp_replace de todas las ocurrencias (DuckDB solo reemplaza la primera sin 'g'). -#}
{% macro regexp_reemplazar(columna, patron, reemplazo) -%}
    {{ return(adapter.dispatch('regexp_reemplazar', 'foncodes')(columna, patron, reemplazo)) }}
{%- endmacro %}

{% macro default__regexp_reemplazar(columna, patron, reemplazo) -%}
    regexp_replace({{ columna }}, '{{ patron }}', '{{ reemplazo }}')
{%- endmacro %}

{% macro duckdb__regexp_reemplazar(columna, patron, reemplazo) -%}
    regexp_replace({{ columna }}, '{{ patron }}', '{{ reemplazo }}', 'g')
{%- endmacro %}

{#-
  Estandarización de texto (doc 05 §3.3): sin tildes (la Ñ se conserva), mayúsculas,
  espacios colapsados. Texto vacío → nulo. Los patrones evitan la barra invertida, que en los
  literales de Spark SQL es un carácter de escape.
-#}
{% macro normalizar_texto(columna) -%}
    nullif(upper(trim({{ regexp_reemplazar(
        "translate(" ~ columna ~ ", 'áéíóúÁÉÍÓÚüÜ', 'aeiouAEIOUuU')", ' {2,}', ' ') }})), '')
{%- endmacro %}

{#- Documento: solo dígitos, ceros a la izquierda hasta 8. Vacío → nulo. -#}
{% macro normalizar_documento(columna) -%}
    case
        when length({{ regexp_reemplazar(columna, '[^0-9]', '') }}) between 6 and 8
        then lpad({{ regexp_reemplazar(columna, '[^0-9]', '') }}, 8, '0')
    end
{%- endmacro %}

{#- Número en texto con coma o punto decimal; nulo si no es numérico. -#}
{% macro a_numero(columna) -%}
    try_cast(replace(trim({{ columna }}), ',', '.') as double)
{%- endmacro %}

{#-
  Valor canónico de una categoría: compara el texto normalizado con cada etiqueta.
  Devuelve la etiqueta tal como figura en `valores`, o nulo si no coincide ninguna.
-#}
{% macro canonizar(columna, valores) -%}
    case {{ normalizar_texto(columna) }}
    {%- for v in valores %}
        when {{ normalizar_texto("'" ~ v ~ "'") }} then '{{ v }}'
    {%- endfor %}
    end
{%- endmacro %}

{#- Similitud 0–1 por Levenshtein normalizado: igual en DuckDB y Spark (ADR-0019). -#}
{% macro similitud(a, b) -%}
    (1.0 - cast(levenshtein({{ a }}, {{ b }}) as double)
        / nullif(greatest(length({{ a }}), length({{ b }})), 0))
{%- endmacro %}
