-- Variables medidas en la línea de salida: una fila por emprendimiento, portafolio y variable.
-- Los valores fuera de rango se conservan marcados y se excluyen de los indicadores.
select
    {{ dbt_utils.generate_surrogate_key(['e.emprendimiento_id']) }} as emprendimiento_sk,
    {{ dbt_utils.generate_surrogate_key(['l.portafolio']) }} as portafolio_sk,
    l.variable_codigo,
    case when not l.fuera_de_rango then l.valor end as valor,
    l.valor_original,
    l.fuera_de_rango,
    l.fecha_medicion,
    l._ingest_id
from {{ ref('stg_excel_lineas') }} as l
inner join {{ ref('stg_sgp_emprendimientos') }} as e
    on l.codigo_emprendimiento = e.codigo_emprendimiento
where l.medicion = 'salida'
