-- Calendario diario 2022–2027. generate_series no consulta la base: el proyecto compila sin
-- conexión a Databricks (dbt_utils.date_spine sí la necesita).
with dias as (
    select {{ dbt.dateadd('day', 'generated_number - 1', "cast('2022-01-01' as date)") }} as date_day
    from ({{ dbt.generate_series(2191) }}) as serie
)

select
    cast(date_day as date) as fecha,
    cast(extract(year from date_day) as int) as anio,
    cast(extract(month from date_day) as int) as mes,
    cast(extract(quarter from date_day) as int) as trimestre,
    cast(extract(year from date_day) * 100 + extract(month from date_day) as int) as anio_mes,
    cast(date_day as date) = cast({{ dbt.last_day('date_day', 'month') }} as date) as es_fin_de_mes
from dias
