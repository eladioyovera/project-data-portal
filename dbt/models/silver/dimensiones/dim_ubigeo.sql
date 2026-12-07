select ubigeo, departamento, provincia, distrito
from {{ ref('ref_ubigeo') }}
