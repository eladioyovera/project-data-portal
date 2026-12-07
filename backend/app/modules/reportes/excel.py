"""Libro de Excel de un reporte (ADR-0022). Sin fórmulas: los textos peligrosos se neutralizan."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime
from io import BytesIO
from typing import Any

from openpyxl import Workbook
from openpyxl.cell import WriteOnlyCell
from openpyxl.styles import Font
from openpyxl.worksheet._write_only import WriteOnlyWorksheet

# Excel (y LibreOffice) interpretan como fórmula un texto que empieza así.
_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


@dataclass(frozen=True)
class Column:
    key: str
    header: str
    number_format: str | None = None
    width: int = 16


def safe_value(value: Any) -> Any:
    """Antepone un apóstrofo a los textos que Excel ejecutaría como fórmula."""
    if isinstance(value, str) and value.startswith(_FORMULA_PREFIXES):
        return "'" + value
    return value


def _header(ws: WriteOnlyWorksheet, values: Sequence[str]) -> None:
    bold = Font(bold=True)
    cells = []
    for v in values:
        cell = WriteOnlyCell(ws, value=safe_value(v))
        cell.font = bold
        cells.append(cell)
    ws.append(cells)


def build_workbook(
    title: str,
    columns: Sequence[Column],
    rows: Sequence[dict[str, Any]],
    about: Sequence[tuple[str, str]],
) -> bytes:
    wb = Workbook(write_only=True)
    data = wb.create_sheet("Datos")
    for i, col in enumerate(columns):
        data.column_dimensions[chr(ord("A") + i)].width = col.width
    data.freeze_panes = "A2"
    _header(data, [c.header for c in columns])
    for row in rows:
        cells = []
        for col in columns:
            cell = WriteOnlyCell(data, value=safe_value(row.get(col.key)))
            if col.number_format:
                cell.number_format = col.number_format
            cells.append(cell)
        data.append(cells)

    info = wb.create_sheet("Acerca de")
    info.column_dimensions["A"].width = 22
    info.column_dimensions["B"].width = 70
    _header(info, [title, ""])
    for label, value in about:
        info.append([safe_value(label), safe_value(value)])

    buffer = BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


def as_text(value: date | datetime | None) -> str:
    return value.isoformat() if value else "—"
