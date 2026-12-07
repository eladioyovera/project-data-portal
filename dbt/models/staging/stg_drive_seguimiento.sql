select
    trim(codigo_emprendimiento) as codigo_emprendimiento,
    {{ parse_fecha('fecha_visita') }} as fecha_visita,
    {{ canonizar('nivel_avance', ['Inicial', 'En desarrollo', 'Consolidado']) }} as nivel_avance,
    agente_id,
    nullif(trim(observaciones), '') as observaciones
from {{ bronze('drive_seguimiento_emprendimientos') }}
