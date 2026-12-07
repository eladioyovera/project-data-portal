select
    desembolso_id,
    proyecto_id,
    {{ parse_fecha('fecha_desembolso') }} as fecha_desembolso,
    {{ a_numero('monto_desembolsado') }} as monto_desembolsado,
    {{ a_numero('monto_rendido') }} as monto_rendido,
    {{ parse_fecha('fecha_rendicion') }} as fecha_rendicion
from {{ bronze('sgp_desembolsos') }}
