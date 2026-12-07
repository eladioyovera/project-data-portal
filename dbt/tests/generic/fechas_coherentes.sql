{#- Filas donde una fecha posterior es anterior a la fecha de referencia (doc 05 §5). -#}
{% test fechas_coherentes(model, column_name, fecha_posterior) %}
select *
from {{ model }}
where {{ column_name }} is not null
    and {{ fecha_posterior }} is not null
    and {{ fecha_posterior }} < {{ column_name }}
{% endtest %}
