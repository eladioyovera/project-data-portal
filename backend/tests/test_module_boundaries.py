"""ADR-0011, RNF-23: los módulos solo se usan entre sí a través de su API pública."""

from pathlib import Path

from tests.module_boundaries import check

MODULES_DIR = Path(__file__).resolve().parents[1] / "app" / "modules"


def test_los_modulos_reales_respetan_las_fronteras():
    violations = check(MODULES_DIR)
    assert violations == [], "\n".join(str(v) for v in violations)


def _write(root: Path, rel: str, content: str = "") -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_detecta_importaciones_de_internos_de_otro_modulo(tmp_path: Path):
    _write(tmp_path, "auditoria/__init__.py", "from .service import registrar_evento\n")
    _write(tmp_path, "auditoria/service.py", "def registrar_evento(): ...\n")
    _write(tmp_path, "pipelines/__init__.py")
    _write(
        tmp_path,
        "pipelines/service.py",
        "\n".join(
            [
                "from app.modules.auditoria import registrar_evento",  # permitido: API pública
                "from app.modules.pipelines.schemas import X",  # permitido: mismo módulo
                "import app.modules.auditoria.service",  # violación
                "from app.modules.auditoria.service import registrar_evento as r",  # violación
                "from app.modules.auditoria import service",  # violación: submódulo interno
                "from ..auditoria.service import registrar_evento as r2",  # violación relativa
            ]
        ),
    )
    lines = sorted(v.line for v in check(tmp_path))
    assert lines == [3, 4, 5, 6]
