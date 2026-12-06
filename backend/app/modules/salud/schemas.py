from enum import StrEnum

from pydantic import BaseModel


class CheckStatus(StrEnum):
    OK = "ok"
    ERROR = "error"


class OverallStatus(StrEnum):
    OK = "ok"
    DEGRADED = "degraded"


class HealthResponse(BaseModel):
    status: OverallStatus
    version: str
    environment: str
    integrations_mode: str
    auth_mode: str
    modules: list[str]
    checks: dict[str, CheckStatus]
