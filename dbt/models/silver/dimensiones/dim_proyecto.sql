select
    {{ dbt_utils.generate_surrogate_key(['p.proyecto_id']) }} as proyecto_sk,
    p.proyecto_id,
    p.codigo_proyecto,
    p.nombre_proyecto as nombre,
    {{ dbt_utils.generate_surrogate_key(['p.nucleo_id']) }} as nucleo_sk,
    {{ dbt_utils.generate_surrogate_key(['p.portafolio']) }} as portafolio_sk,
    {{ dbt_utils.generate_surrogate_key(['p.agente_id']) }} as agente_sk,
    n.ubigeo,
    p.monto_aprobado,
    p.fecha_inicio,
    p.fecha_fin_programada,
    p.estado
from {{ ref('stg_sgp_proyectos') }} as p
left join {{ ref('stg_sgp_nucleos_ejecutores') }} as n on p.nucleo_id = n.nucleo_id
