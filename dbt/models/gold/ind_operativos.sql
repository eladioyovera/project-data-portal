-- RF-20: indicadores operativos por portafolio (definiciones en ref_indicador_definicion, S-27).
with proyectos as (
    select p.*, pf.anio as portafolio
    from {{ ref('dim_proyecto') }} as p
    inner join {{ ref('dim_portafolio') }} as pf on p.portafolio_sk = pf.portafolio_sk
),

desembolsos as (
    select p.portafolio, d.*
    from {{ ref('fact_desembolso') }} as d
    inner join proyectos as p on d.proyecto_sk = p.proyecto_sk
),

emprendimientos as (
    select p.portafolio, e.nivel_avance
    from {{ ref('dim_emprendimiento') }} as e
    inner join proyectos as p on e.proyecto_sk = p.proyecto_sk
),

aprobado as (
    select portafolio, sum(monto_aprobado) as monto_aprobado
    from proyectos group by portafolio
),

valores as (
    select d.portafolio, 'IO-01' as codigo,
        sum(d.monto_desembolsado) as numerador,
        max(a.monto_aprobado) as denominador
    from desembolsos as d
    inner join aprobado as a on d.portafolio = a.portafolio
    group by d.portafolio
    union all
    select portafolio, 'IO-02', sum(coalesce(monto_rendido, 0)), sum(monto_desembolsado)
    from desembolsos group by portafolio
    union all
    select portafolio, 'IO-03',
        sum({{ dbt.datediff('fecha_desembolso', 'fecha_rendicion', 'day') }}), count(*)
    from desembolsos
    where fecha_rendicion is not null and not rendicion_incoherente
    group by portafolio
    union all
    select portafolio, 'IO-04',
        sum(case when estado = 'PARALIZADO' then 1 else 0 end),
        sum(case when estado in ('EN EJECUCION', 'PARALIZADO') then 1 else 0 end)
    from proyectos group by portafolio
    union all
    select portafolio, 'IO-05', sum(case when nivel_avance = 'Consolidado' then 1 else 0 end), count(*)
    from emprendimientos group by portafolio
)

select
    v.codigo as indicador_codigo,
    d.nombre as indicador_nombre,
    v.portafolio,
    case when d.unidad = '%' then round(100.0 * v.numerador / nullif(v.denominador, 0), 2)
        else round(1.0 * v.numerador / nullif(v.denominador, 0), 2) end as valor,
    d.unidad,
    v.numerador,
    v.denominador,
    cast('{{ var("fecha_corte") }}' as date) as fecha_corte
from valores as v
inner join {{ ref('ref_indicador_definicion') }} as d on v.codigo = d.codigo
