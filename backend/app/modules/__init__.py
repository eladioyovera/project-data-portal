"""Módulos de dominio del portal (ADR-0011).

Estructura fija de cada módulo `app/modules/<nombre>/`:

    __init__.py    API pública: lo único que otros módulos pueden importar
    module.py      `definition = ModuleDefinition(...)` para el registro
    router.py      endpoints HTTP (delgados: validan, autorizan y delegan)
    service.py     casos de uso
    schemas.py     modelos Pydantic de entrada y salida
    repository.py  persistencia propia en PostgreSQL (si aplica)
    tests/         pruebas unitarias del módulo

`salud` es el módulo de referencia: copiarlo como plantilla para uno nuevo.
"""
