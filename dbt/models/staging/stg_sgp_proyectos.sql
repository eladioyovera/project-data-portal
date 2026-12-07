select
    proyecto_id,
    trim(codigo_proyecto) as codigo_proyecto,
    trim(nombre_proyecto) as nombre_proyecto,
    nucleo_id,
    cast(portafolio as int) as portafolio,
    {{ a_numero('monto_aprobado') }} as monto_aprobado,
    {{ parse_fecha('fecha_inicio') }} as fecha_inicio,
    {{ parse_fecha('fecha_fin_programada') }} as fecha_fin_programada,
    {{ canonizar('estado', ['EN EJECUCION', 'PARALIZADO', 'CONCLUIDO']) }} as estado,
    agente_id
from {{ bronze('sgp_proyectos') }}
