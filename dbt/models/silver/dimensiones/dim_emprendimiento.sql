select
    {{ dbt_utils.generate_surrogate_key(['e.emprendimiento_id']) }} as emprendimiento_sk,
    e.emprendimiento_id,
    e.codigo_emprendimiento,
    e.nombre_emprendimiento as nombre,
    e.linea,
    e.tipo,
    e.nivel_avance,
    {{ dbt_utils.generate_surrogate_key(['e.proyecto_id']) }} as proyecto_sk,
    b.entidad_sk as persona_sk_responsable,
    e.fecha_inicio
from {{ ref('stg_sgp_emprendimientos') }} as e
left join {{ ref('bridge_entidad_fuente') }} as b
    on b.fuente = 'sgp' and b.registro_id = e.usuario_id_responsable
