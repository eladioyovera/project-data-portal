"""Capa de integraciones (ADR-0003).

Cada plataforma externa tiene:
- `port.py`: interfaz (Protocol) y modelos de intercambio. Es lo único que importan los módulos.
- `mock.py`: implementación para desarrollo local, demo y tests.
- `real.py`: implementación contra la plataforma real, configurada por variables de entorno.

Los adaptadores concretos solo se instancian en `app/core/composition.py`.
"""
