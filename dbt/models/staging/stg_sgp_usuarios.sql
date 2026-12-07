-- Usuarios del SGP estandarizados (doc 05 §3.3). Una fila por registro de origen.
select
    usuario_id,
    {{ normalizar_documento('numero_documento') }} as documento,
    {{ normalizar_texto('nombres') }} as nombres,
    {{ normalizar_texto('apellido_paterno') }} as apellido_paterno,
    {{ normalizar_texto('apellido_materno') }} as apellido_materno,
    {{ normalizar_texto(
        "concat_ws(' ', apellido_paterno, apellido_materno, nombres)") }} as nombre_completo,
    {{ parse_fecha('fecha_nacimiento') }} as fecha_nacimiento,
    {{ canonizar('sexo', ['F', 'M']) }} as sexo,
    nullif(trim(ubigeo), '') as ubigeo,
    {{ canonizar('rol_hogar', ['Jefe de hogar', 'Cónyuge']) }} as rol_hogar,
    {{ parse_fecha('fecha_registro') }} as fecha_registro,
    _ingest_id,
    cast(_ingest_ts as {{ dbt.type_timestamp() }}) as _ingest_ts
from {{ bronze('sgp_usuarios') }}
