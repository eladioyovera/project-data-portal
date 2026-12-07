-- RF-20: indicadores de resultado (cambios entre línea base y salida) por portafolio (S-27).
with pares as (
    select pf.anio as portafolio, p.*
    from {{ ref('int_pares_base_salida') }} as p
    inner join {{ ref('dim_portafolio') }} as pf on p.portafolio_sk = pf.portafolio_sk
),

valores as (
    select portafolio, 'IR-01' as codigo,
        100.0 * (avg(valor_salida) - avg(valor_base)) / nullif(avg(valor_base), 0) as valor,
        count(*) as emprendimientos
    from pares where variable_codigo = 'ventas_mensuales' group by portafolio
    union all
    select portafolio, 'IR-02',
        100.0 * (avg(valor_salida) - avg(valor_base)) / nullif(avg(valor_base), 0), count(*)
    from pares where variable_codigo = 'ingreso_hogar' group by portafolio
    union all
    select portafolio, 'IR-03',
        100.0 * sum(case when valor_salida > valor_base then 1 else 0 end) / count(*), count(*)
    from pares where variable_codigo = 'ventas_mensuales' group by portafolio
    union all
    select portafolio, 'IR-04', 100.0 * (avg(valor_salida) - avg(valor_base)), count(*)
    from pares where variable_codigo = 'acceso_credito' group by portafolio
)

select
    v.codigo as indicador_codigo,
    d.nombre as indicador_nombre,
    v.portafolio,
    round(v.valor, 2) as valor,
    d.unidad,
    v.emprendimientos,
    cast('{{ var("fecha_corte") }}' as date) as fecha_corte
from valores as v
inner join {{ ref('ref_indicador_definicion') }} as d on v.codigo = d.codigo
