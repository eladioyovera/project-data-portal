-- RF-19: línea base vs. salida por variable y portafolio, solo con pares de mediciones válidas.
select
    pf.anio as portafolio,
    v.variable_codigo,
    v.variable_nombre,
    v.unidad,
    count(*) as emprendimientos,
    round(avg(p.valor_base), 2) as promedio_base,
    round(avg(p.valor_salida), 2) as promedio_salida,
    round(avg(p.valor_salida) - avg(p.valor_base), 2) as cambio_absoluto,
    round(100.0 * (avg(p.valor_salida) - avg(p.valor_base)) / nullif(avg(p.valor_base), 0), 2)
        as cambio_porcentual
from {{ ref('int_pares_base_salida') }} as p
inner join {{ ref('dim_portafolio') }} as pf on p.portafolio_sk = pf.portafolio_sk
inner join (
    select distinct portafolio, variable_codigo, variable_nombre, unidad
    from {{ ref('ref_variable_armonizada') }}
) as v on pf.anio = v.portafolio and p.variable_codigo = v.variable_codigo
group by pf.anio, v.variable_codigo, v.variable_nombre, v.unidad
