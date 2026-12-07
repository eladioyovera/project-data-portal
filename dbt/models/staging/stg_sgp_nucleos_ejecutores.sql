select
    nucleo_id,
    {{ normalizar_texto('nombre_nucleo') }} as nombre,
    nullif(trim(ubigeo), '') as ubigeo,
    {{ parse_fecha('fecha_constitucion') }} as fecha_constitucion
from {{ bronze('sgp_nucleos_ejecutores') }}
