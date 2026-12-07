-- Resolución de entidades (doc 05 §3.3, ADR-0019): cada registro de cada fuente → su persona.
--   1. documento: clave natural = documento normalizado y seudonimizado;
--   2. exacto: sin documento, mismo nombre normalizado, fecha de nacimiento y ubigeo que una
--      persona con documento;
--   3. unico: no se pudo resolver; queda como entidad propia (posible duplicado, RF-11).
with registros as (
    select *, {{ hash_documento('documento') }} as documento_hash
    from {{ ref('int_personas_fuente') }}
),

identificadas as (
    select documento_hash, nombre_completo, fecha_nacimiento, ubigeo
    from registros
    where documento_hash is not null
    group by documento_hash, nombre_completo, fecha_nacimiento, ubigeo
),

exactas as (
    select r.fuente, r.registro_id, min(i.documento_hash) as documento_hash
    from registros as r
    inner join identificadas as i
        on r.nombre_completo = i.nombre_completo
        and r.fecha_nacimiento = i.fecha_nacimiento
        and r.ubigeo = i.ubigeo
    where r.documento_hash is null
    group by r.fuente, r.registro_id
),

resueltas as (
    select
        r.fuente,
        r.registro_id,
        coalesce(r.documento_hash, e.documento_hash) as documento_hash,
        case
            when r.documento_hash is not null then 'documento'
            when e.documento_hash is not null then 'exacto'
            else 'unico'
        end as metodo_resolucion,
        coalesce(r.documento_hash, e.documento_hash, 'sin-documento|' || r.fuente || '|' || r.registro_id)
            as clave_entidad
    from registros as r
    left join exactas as e
        on r.fuente = e.fuente and r.registro_id = e.registro_id
)

select
    {{ dbt_utils.generate_surrogate_key(['fuente', 'registro_id']) }} as bridge_sk,
    'persona' as entidad_tipo,
    {{ dbt_utils.generate_surrogate_key(['clave_entidad']) }} as entidad_sk,
    fuente,
    registro_id,
    documento_hash,
    metodo_resolucion
from resueltas
