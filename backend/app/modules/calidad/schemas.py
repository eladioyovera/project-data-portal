from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel

from app.core.pagination import Page


class TestStatus(StrEnum):
    PASS = "pass"  # noqa: S105 - estado de una prueba de dbt, no una contraseña
    WARN = "warn"
    FAIL = "fail"
    ERROR = "error"
    SKIPPED = "skipped"


class RunSummary(BaseModel):
    invocation_id: str
    executed_at: datetime
    total: int
    passed: int
    warnings: int
    failed: int


class TestResult(BaseModel):
    test: str
    model: str | None
    column: str | None
    status: TestStatus
    severity: str | None
    failures: int | None
    message: str | None
    duration_seconds: float | None


class TestPage(Page[TestResult]):
    run: RunSummary | None
    models: list[str]


class Metric(BaseModel):
    ingest_id: str
    ingest_ts: datetime
    rows: int
    duplicates: int
    rows_with_nulls: int
    out_of_range: int
    pct_duplicates: float
    pct_nulls: float
    pct_out_of_range: float
    pct_completeness: float


class TableMetrics(BaseModel):
    table: str
    source: str
    latest: Metric
    trend: list[Metric]  # lotes de ingesta, del más antiguo al más reciente (S-24)


class PersonView(BaseModel):
    """Datos de una persona. Enmascarados salvo revelado explícito y auditado (ADR-0020)."""

    name: str | None
    birth: str | None  # fecha ISO, o solo el año si está enmascarada
    has_document: bool
    sources: int


class DuplicateCandidate(BaseModel):
    id: str
    score: float
    ubigeo: str | None
    district: str | None
    status: str
    detected_at: datetime
    person_a: PersonView
    person_b: PersonView


class DuplicatePage(Page[DuplicateCandidate]):
    masked: bool
    can_reveal: bool
