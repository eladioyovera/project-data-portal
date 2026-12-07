{{ config(materialized='ephemeral') }}
-- Pares válidos de línea base y salida por emprendimiento y variable (insumo de RF-19 y RF-20).
select
    b.emprendimiento_sk,
    b.portafolio_sk,
    b.variable_codigo,
    b.valor as valor_base,
    s.valor as valor_salida
from {{ ref('fact_linea_base') }} as b
inner join {{ ref('fact_linea_salida') }} as s
    on b.emprendimiento_sk = s.emprendimiento_sk
    and b.portafolio_sk = s.portafolio_sk
    and b.variable_codigo = s.variable_codigo
where b.valor is not null and s.valor is not null
