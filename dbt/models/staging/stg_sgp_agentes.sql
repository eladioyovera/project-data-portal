select
    agente_id,
    {{ normalizar_texto('nombres_apellidos') }} as nombre,
    {{ canonizar('tipo_agente', ['Promotor', 'Supervisor', 'Yachachiq']) }} as tipo,
    nullif(trim(ubigeo), '') as ubigeo,
    {{ canonizar('estado', ['ACTIVO', 'INACTIVO']) }} as estado
from {{ bronze('sgp_agentes') }}
