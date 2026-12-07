-- Portafolios desde 2022: el periodo va del primer inicio al último cierre de sus proyectos.
select
    {{ dbt_utils.generate_surrogate_key(['portafolio']) }} as portafolio_sk,
    portafolio as anio,
    'Portafolio ' || cast(portafolio as {{ dbt.type_string() }}) as nombre,
    min(fecha_inicio) as fecha_inicio,
    max(fecha_fin_programada) as fecha_fin
from {{ ref('stg_sgp_proyectos') }}
group by portafolio
