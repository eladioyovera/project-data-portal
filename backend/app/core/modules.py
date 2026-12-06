"""Registro de módulos de dominio (ADR-0011).

Cada módulo `app/modules/<nombre>/module.py` expone `definition: ModuleDefinition`.
`app/main.py` descubre los módulos y monta los habilitados en `ENABLED_MODULES`.
Agregar un módulo nuevo no requiere tocar el núcleo ni otros módulos.
"""

import importlib
import pkgutil
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field

from fastapi import APIRouter, FastAPI


@dataclass(frozen=True)
class PeriodicTask:
    """Tarea que la aplicación ejecuta cada `interval_seconds` mientras está activa (ADR-0016)."""

    name: str
    interval_seconds: Callable[[FastAPI], float]
    run: Callable[[FastAPI], Awaitable[None]]


@dataclass(frozen=True)
class ModuleDefinition:
    """Definición de un módulo.

    `router` exige autenticación (seguro por defecto, RNF-02); cada endpoint añade
    `require_role(...)` para la autorización fina. `public_router` es opcional y solo
    para endpoints que deben responder sin sesión (p. ej. /health).
    """

    name: str
    title: str
    router: APIRouter | None = None
    public_router: APIRouter | None = None
    description: str = ""
    tags: list[str] = field(default_factory=list)
    periodic_tasks: list[PeriodicTask] = field(default_factory=list)


def discover_modules(package: str) -> list[ModuleDefinition]:
    """Importa `<package>.<modulo>.module` de cada subpaquete y devuelve sus definiciones."""
    pkg = importlib.import_module(package)
    definitions: list[ModuleDefinition] = []
    for info in sorted(pkgutil.iter_modules(pkg.__path__), key=lambda i: i.name):
        if not info.ispkg or info.name.startswith("_"):
            continue
        module = importlib.import_module(f"{package}.{info.name}.module")
        definition = getattr(module, "definition", None)
        if not isinstance(definition, ModuleDefinition):
            raise TypeError(
                f"{package}.{info.name}.module debe exponer `definition: ModuleDefinition`"
            )
        if definition.name != info.name:
            raise ValueError(f"El módulo '{info.name}' declara el nombre '{definition.name}'")
        definitions.append(definition)
    return definitions


def select_modules(
    definitions: list[ModuleDefinition], enabled: frozenset[str] | None
) -> list[ModuleDefinition]:
    if enabled is None:
        return definitions
    unknown = enabled - {d.name for d in definitions}
    if unknown:
        raise ValueError(
            f"ENABLED_MODULES contiene módulos inexistentes: {', '.join(sorted(unknown))}"
        )
    return [d for d in definitions if d.name in enabled]
