-- Personas únicas (usuarios y hogares). Datos personales seudonimizados o marcados sensibles.
-- Atributos: se prefiere el registro del SGP y, dentro de la fuente, el de ingesta más reciente.
with registros as (
    select b.entidad_sk, b.documento_hash, p.*
    from {{ ref('bridge_entidad_fuente') }} as b
    inner join {{ ref('int_personas_fuente') }} as p
        on b.fuente = p.fuente and b.registro_id = p.registro_id
    where b.entidad_tipo = 'persona'
),

ordenados as (
    select
        *,
        row_number() over (
            partition by entidad_sk
            order by case fuente when 'sgp' then 0 else 1 end, _ingest_ts desc, registro_id
        ) as orden
    from registros
),

fuentes as (
    select
        entidad_sk,
        count(*) as registros_origen,
        count(distinct fuente) as fuentes_origen,
        min(fecha_registro) as fecha_registro
    from registros
    group by entidad_sk
)

select
    o.entidad_sk as persona_sk,
    o.documento_hash,
    o.nombre_completo,
    o.fecha_nacimiento,
    o.sexo,
    o.ubigeo,
    o.rol_hogar as rol,
    f.fecha_registro,
    f.registros_origen,
    f.fuentes_origen
from ordenados as o
inner join fuentes as f on o.entidad_sk = f.entidad_sk
where o.orden = 1
