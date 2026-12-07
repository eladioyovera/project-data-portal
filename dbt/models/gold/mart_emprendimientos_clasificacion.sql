-- RF-18: emprendimientos por línea, tipo, nivel de avance, región, portafolio y mes.
-- El nivel de cada emprendimiento en un mes es el de su última visita hasta fin de ese mes.
with meses as (
    select fecha as fin_de_mes, anio_mes
    from {{ ref('dim_tiempo') }}
    where es_fin_de_mes
        and fecha >= cast('2022-01-01' as date)
        and fecha <= {{ dbt.last_day("cast('" ~ var('fecha_corte') ~ "' as date)", 'month') }}
),

estado_mensual as (
    select
        m.anio_mes,
        a.emprendimiento_sk,
        a.nivel_avance,
        row_number() over (
            partition by m.anio_mes, a.emprendimiento_sk order by a.fecha desc) as orden
    from meses as m
    inner join {{ ref('fact_avance_emprendimiento') }} as a on a.fecha <= m.fin_de_mes
)

select
    s.anio_mes,
    pf.anio as portafolio,
    u.departamento,
    e.linea,
    e.tipo,
    s.nivel_avance,
    count(*) as emprendimientos
from estado_mensual as s
inner join {{ ref('dim_emprendimiento') }} as e on s.emprendimiento_sk = e.emprendimiento_sk
inner join {{ ref('dim_proyecto') }} as p on e.proyecto_sk = p.proyecto_sk
inner join {{ ref('dim_portafolio') }} as pf on p.portafolio_sk = pf.portafolio_sk
left join {{ ref('dim_ubigeo') }} as u on p.ubigeo = u.ubigeo
where s.orden = 1
group by s.anio_mes, pf.anio, u.departamento, e.linea, e.tipo, s.nivel_avance
