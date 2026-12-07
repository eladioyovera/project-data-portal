select
    {{ dbt_utils.generate_surrogate_key(['nucleo_id']) }} as nucleo_sk,
    nucleo_id,
    nombre,
    ubigeo,
    fecha_constitucion
from {{ ref('stg_sgp_nucleos_ejecutores') }}
