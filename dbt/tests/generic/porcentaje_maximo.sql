{#-
  Falla si el porcentaje de filas que cumplen `condicion` supera `maximo` (doc 05 §5:
  porcentaje de duplicados, de nulos o de valores fuera de rango). Pensado para severidad warn.
-#}
{% test porcentaje_maximo(model, condicion, maximo) %}
select porcentaje
from (
    select 100.0 * sum(case when {{ condicion }} then 1 else 0 end) / nullif(count(*), 0) as porcentaje
    from {{ model }}
) as t
where porcentaje > {{ maximo }}
{% endtest %}
