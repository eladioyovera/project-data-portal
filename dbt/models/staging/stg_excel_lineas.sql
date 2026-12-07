-- Línea base y de salida en formato largo, con la variable armonizada entre portafolios
-- (doc 05 §3.3) y la marca de valor fuera de rango.
with lineas as (
    select 'base' as medicion, * from {{ bronze('excel_linea_base') }}
    union all
    select 'salida' as medicion, * from {{ bronze('excel_linea_salida') }}
)

select
    l.medicion,
    trim(l.codigo_emprendimiento) as codigo_emprendimiento,
    cast(l.portafolio as int) as portafolio,
    v.variable_codigo,
    trim(l.valor) as valor_original,
    {{ a_numero('l.valor') }} as valor,
    {{ a_numero('l.valor') }} is null
        or {{ a_numero('l.valor') }} not between v.rango_min and v.rango_max as fuera_de_rango,
    {{ parse_fecha('l.fecha_medicion') }} as fecha_medicion,
    l._ingest_id
from lineas as l
inner join {{ ref('ref_variable_armonizada') }} as v
    on cast(l.portafolio as int) = v.portafolio
    and trim(l.variable) = v.variable_origen
