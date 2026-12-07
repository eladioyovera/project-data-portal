-- Todos los registros de personas de todas las fuentes, en un formato común (doc 05 §3.3).
select
    'sgp' as fuente,
    usuario_id as registro_id,
    documento,
    nombre_completo,
    fecha_nacimiento,
    ubigeo,
    sexo,
    rol_hogar,
    fecha_registro,
    _ingest_ts
from {{ ref('stg_sgp_usuarios') }}

union all

select
    'excel' as fuente,
    registro_id,
    documento,
    nombre_completo,
    fecha_nacimiento,
    ubigeo,
    cast(null as {{ dbt.type_string() }}) as sexo,
    cast(null as {{ dbt.type_string() }}) as rol_hogar,
    cast(null as date) as fecha_registro,
    _ingest_ts
from {{ ref('stg_excel_padron_participantes') }}
