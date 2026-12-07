-- Padrón de participantes (Excel). El nombre llega como «PATERNO MATERNO, NOMBRES»: se lleva
-- al mismo orden que el SGP para poder compararlo.
select
    'fila-' || fila as registro_id,
    trim(codigo_emprendimiento) as codigo_emprendimiento,
    {{ normalizar_documento('dni') }} as documento,
    {{ normalizar_texto("replace(nombre_completo, ',', ' ')") }} as nombre_completo,
    {{ parse_fecha('fecha_nac') }} as fecha_nacimiento,
    nullif(trim(ubigeo), '') as ubigeo,
    _ingest_id,
    cast(_ingest_ts as {{ dbt.type_timestamp() }}) as _ingest_ts
from {{ bronze('excel_padron_participantes') }}
