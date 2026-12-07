"""Datos sensibles (RF-16, ADR-0020): quién puede ver valores y cómo se enmascaran.

Única regla del portal. Los valores sensibles salen enmascarados por defecto; solo
`data_engineer` puede pedirlos sin máscara, y el módulo que los devuelve audita
`data.view_sensitive` antes de responder.
"""

from datetime import date

from app.core.auth import Principal, Role

MASK = "•••"


def can_view_sensitive(principal: Principal) -> bool:
    return Role.DATA_ENGINEER in principal.roles


def mask_name(value: str | None) -> str | None:
    """«QUISPE MAMANI ROSA» → «Q••• M••• R•••»: deja ver la forma, no el nombre."""
    if value is None:
        return None
    return " ".join(f"{word[0]}{MASK}" for word in value.split()) or MASK


def mask_date(value: date | None) -> str | None:
    """Fecha de nacimiento → solo el año."""
    return None if value is None else f"{value.year}"
