-- RF-10 (S-24): métricas de calidad por tabla bronze, fuente y lote de ingesta.
--   duplicados: filas cuya clave natural normalizada ya apareció (en ese lote o antes);
--   nulos: filas con algún campo obligatorio vacío;
--   fuera_de_rango: filas que no cumplen la regla de rango o formato de la tabla;
--   completitud: celdas obligatorias con valor / celdas obligatorias.
{% set tablas = [
    {'tabla': 'sgp_usuarios', 'clave': normalizar_documento('numero_documento'),
     'obligatorias': ['numero_documento', 'nombres', 'apellido_paterno', 'fecha_nacimiento', 'ubigeo'],
     'fuera_de_rango': parse_fecha('fecha_nacimiento') ~ " is null and nullif(trim(fecha_nacimiento), '') is not null"},
    {'tabla': 'excel_padron_participantes', 'clave': normalizar_documento('dni'),
     'obligatorias': ['dni', 'nombre_completo', 'fecha_nac', 'ubigeo'], 'fuera_de_rango': none},
    {'tabla': 'excel_linea_base', 'clave': "codigo_emprendimiento || '|' || variable",
     'obligatorias': ['codigo_emprendimiento', 'variable', 'valor'],
     'fuera_de_rango': a_numero('valor') ~ " < 0 or " ~ a_numero('valor') ~ " > 100000"},
    {'tabla': 'excel_linea_salida', 'clave': "codigo_emprendimiento || '|' || variable",
     'obligatorias': ['codigo_emprendimiento', 'variable', 'valor'],
     'fuera_de_rango': a_numero('valor') ~ " < 0 or " ~ a_numero('valor') ~ " > 100000"},
    {'tabla': 'sgp_desembolsos', 'clave': 'desembolso_id',
     'obligatorias': ['proyecto_id', 'fecha_desembolso', 'monto_desembolsado'],
     'fuera_de_rango': parse_fecha('fecha_rendicion') ~ ' < ' ~ parse_fecha('fecha_desembolso')},
    {'tabla': 'drive_seguimiento_emprendimientos', 'clave': "codigo_emprendimiento || '|' || fecha_visita",
     'obligatorias': ['codigo_emprendimiento', 'fecha_visita', 'nivel_avance'], 'fuera_de_rango': none},
    {'tabla': 'sgp_emprendimientos', 'clave': 'codigo_emprendimiento',
     'obligatorias': ['codigo_emprendimiento', 'proyecto_id', 'linea', 'nivel_avance'], 'fuera_de_rango': none},
] -%}

with
{%- for t in tablas %}
{{ t.tabla }} as (
    select
        '{{ t.tabla }}' as tabla,
        _source_system as fuente,
        _ingest_id,
        cast(_ingest_ts as {{ dbt.type_timestamp() }}) as ingest_ts,
        case when row_number() over (
            partition by {{ t.clave }} order by _ingest_ts, _row_hash) > 1
            and {{ t.clave }} is not null then 1 else 0 end as es_duplicado,
        case when {% for c in t.obligatorias %}nullif(trim({{ c }}), '') is null{% if not loop.last %} or {% endif %}{% endfor %}
            then 1 else 0 end as tiene_nulos,
        ({% for c in t.obligatorias %}case when nullif(trim({{ c }}), '') is null then 0 else 1 end{% if not loop.last %} + {% endif %}{% endfor %})
            as celdas_con_valor,
        {{ t.obligatorias | length }} as celdas_obligatorias,
        {% if t.fuera_de_rango %}case when {{ t.fuera_de_rango }} then 1 else 0 end{% else %}0{% endif %}
            as fuera_de_rango
    from {{ bronze(t.tabla) }}
){% if not loop.last %},{% endif %}
{%- endfor %},

filas as (
{%- for t in tablas %}
    select * from {{ t.tabla }}{% if not loop.last %} union all{% endif %}
{%- endfor %}
)

select
    {{ dbt_utils.generate_surrogate_key(['tabla', '_ingest_id']) }} as metrica_id,
    tabla,
    fuente,
    _ingest_id as ingest_id,
    min(ingest_ts) as ingest_ts,
    count(*) as filas,
    sum(es_duplicado) as duplicados,
    sum(tiene_nulos) as filas_con_nulos,
    sum(fuera_de_rango) as fuera_de_rango,
    round(100.0 * sum(es_duplicado) / count(*), 2) as pct_duplicados,
    round(100.0 * sum(tiene_nulos) / count(*), 2) as pct_nulos,
    round(100.0 * sum(fuera_de_rango) / count(*), 2) as pct_fuera_de_rango,
    round(100.0 * sum(celdas_con_valor) / sum(celdas_obligatorias), 2) as pct_completitud
from filas
group by tabla, fuente, _ingest_id
