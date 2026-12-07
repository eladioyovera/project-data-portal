-- Historial de nivel de avance (visitas registradas en Drive): una fila por emprendimiento y fecha.
select
    {{ dbt_utils.generate_surrogate_key(['e.emprendimiento_id']) }} as emprendimiento_sk,
    s.fecha_visita as fecha,
    s.nivel_avance,
    case s.nivel_avance when 'Inicial' then 1 when 'En desarrollo' then 2 when 'Consolidado' then 3 end
        as nivel_orden,
    {{ dbt_utils.generate_surrogate_key(['s.agente_id']) }} as agente_sk,
    s.observaciones
from {{ ref('stg_drive_seguimiento') }} as s
inner join {{ ref('stg_sgp_emprendimientos') }} as e
    on s.codigo_emprendimiento = e.codigo_emprendimiento
