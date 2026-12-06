"""Utilidades comunes de los adaptadores reales aún no implementados."""

from app.core.errors import ExternalPlatformError


def require_settings(platform: str, **values: str) -> None:
    """Falla al arrancar si falta configuración de la plataforma (RNF-04: nada hardcodeado)."""
    faltantes = [nombre.upper() for nombre, valor in values.items() if not valor]
    if faltantes:
        raise ValueError(f"{platform}: faltan variables de entorno {', '.join(faltantes)}")


def pending(platform: str, fase: str) -> ExternalPlatformError:
    return ExternalPlatformError(f"La integración real con {platform} se implementa en la {fase}")
