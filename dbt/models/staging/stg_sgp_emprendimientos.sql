select
    emprendimiento_id,
    trim(codigo_emprendimiento) as codigo_emprendimiento,
    proyecto_id,
    trim(nombre_emprendimiento) as nombre_emprendimiento,
    {{ canonizar('linea', ['Agropecuaria', 'Transformación', 'Servicios', 'Comercio']) }} as linea,
    {{ canonizar('tipo', ['Individual', 'Asociativo']) }} as tipo,
    {{ canonizar('nivel_avance', ['Inicial', 'En desarrollo', 'Consolidado']) }} as nivel_avance,
    {{ parse_fecha('fecha_inicio') }} as fecha_inicio,
    usuario_id_responsable
from {{ bronze('sgp_emprendimientos') }}
