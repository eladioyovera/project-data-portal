select
    {{ dbt_utils.generate_surrogate_key(['agente_id']) }} as agente_sk,
    agente_id,
    nombre,
    tipo,
    ubigeo,
    estado
from {{ ref('stg_sgp_agentes') }}
