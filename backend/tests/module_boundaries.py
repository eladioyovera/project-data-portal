"""Verificador de fronteras entre módulos (ADR-0011, RNF-23).

Regla: un archivo de `app/modules/<A>/` solo puede importar de otro módulo `<B>` su
API pública, es decir, el paquete `app.modules.<B>` (su `__init__.py`). Importar
`app.modules.<B>.service`, `from app.modules.<B> import service`, etc. es una violación.

Uso: `uv run python -m tests.module_boundaries` (lo ejecuta también pytest).
"""

import ast
import sys
from dataclasses import dataclass
from pathlib import Path

MODULES_PACKAGE = "app.modules"


@dataclass(frozen=True)
class Violation:
    file: Path
    line: int
    imported: str

    def __str__(self) -> str:
        return (
            f"{self.file}:{self.line}: importa '{self.imported}' (solo se permite la API pública)"
        )


def _resolve_relative(module: str | None, level: int, package: str) -> str:
    base = package.split(".")
    if level > len(base):
        return module or ""
    base = base[: len(base) - level + 1]
    return ".".join([*base, module] if module else base)


def _is_submodule(modules_dir: Path, owner: str, name: str) -> bool:
    return (modules_dir / owner / f"{name}.py").exists() or (modules_dir / owner / name).is_dir()


def check(modules_dir: Path, package: str = MODULES_PACKAGE) -> list[Violation]:
    violations: list[Violation] = []
    prefix = package + "."
    for file in sorted(modules_dir.rglob("*.py")):
        rel = file.relative_to(modules_dir)
        if len(rel.parts) < 2:  # archivos sueltos en app/modules/
            continue
        owner = rel.parts[0]
        file_package = ".".join([package, *rel.parent.parts])
        tree = ast.parse(file.read_text(encoding="utf-8"), filename=str(file))

        for node in ast.walk(tree):
            targets: list[str] = []
            if isinstance(node, ast.Import):
                targets = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                mod = (
                    _resolve_relative(node.module, node.level, file_package)
                    if node.level
                    else node.module or ""
                )
                targets = [mod]
                # `from app.modules.B import service` importa un submódulo interno de B.
                parts = mod.split(".")
                if mod.startswith(prefix) and len(parts) == len(package.split(".")) + 1:
                    other = parts[-1]
                    targets += [
                        f"{mod}.{a.name}"
                        for a in node.names
                        if _is_submodule(modules_dir, other, a.name)
                    ]
            for target in targets:
                if not target.startswith(prefix):
                    continue
                parts = target[len(prefix) :].split(".")
                if parts[0] != owner and len(parts) > 1:
                    violations.append(Violation(file, node.lineno, target))
    return violations


def main() -> int:
    modules_dir = Path(__file__).resolve().parents[1] / "app" / "modules"
    violations = check(modules_dir)
    for v in violations:
        print(v)
    print(f"{len(violations)} violaciones de frontera entre módulos")
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())
