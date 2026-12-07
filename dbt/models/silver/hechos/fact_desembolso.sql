-- Transferencias y rendiciones: una fila por desembolso.
select
    {{ dbt_utils.generate_surrogate_key(['desembolso_id']) }} as desembolso_sk,
    desembolso_id,
    {{ dbt_utils.generate_surrogate_key(['proyecto_id']) }} as proyecto_sk,
    fecha_desembolso,
    monto_desembolsado,
    monto_rendido,
    fecha_rendicion,
    coalesce(fecha_rendicion < fecha_desembolso, false) as rendicion_incoherente
from {{ ref('stg_sgp_desembolsos') }}
