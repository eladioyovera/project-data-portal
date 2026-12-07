-- RF-11 (S-25): pares de personas que podrían ser la misma, para revisión del data steward.
-- Bloqueo por distrito y año de nacimiento; al menos una de las dos sin documento (si ambas
-- tienen documento distinto, son personas distintas). Puntaje: similitud del nombre.
with personas as (
    select
        persona_sk,
        documento_hash,
        nombre_completo,
        ubigeo,
        extract(year from fecha_nacimiento) as anio_nacimiento,
        fuentes_origen
    from {{ ref('dim_persona') }}
    where ubigeo is not null and fecha_nacimiento is not null
),

pares as (
    select
        a.persona_sk as persona_sk_a,
        b.persona_sk as persona_sk_b,
        a.ubigeo,
        round({{ similitud('a.nombre_completo', 'b.nombre_completo') }}, 3) as puntaje
    from personas as a
    inner join personas as b
        on a.ubigeo = b.ubigeo
        and a.anio_nacimiento = b.anio_nacimiento
        and a.persona_sk < b.persona_sk
        and (a.documento_hash is null or b.documento_hash is null)
)

select
    {{ dbt_utils.generate_surrogate_key(['persona_sk_a', 'persona_sk_b']) }} as candidato_id,
    persona_sk_a,
    persona_sk_b,
    ubigeo,
    puntaje,
    'nombre + distrito + año de nacimiento' as criterio,
    -- RF-12 (H2): las decisiones del data steward se aplicarán en la siguiente ejecución.
    'pendiente' as estado,
    cast('{{ run_started_at.strftime("%Y-%m-%d %H:%M:%S") }}' as {{ dbt.type_timestamp() }})
        as detectado_en
from pares
where puntaje >= {{ var('umbral_duplicado') }}
