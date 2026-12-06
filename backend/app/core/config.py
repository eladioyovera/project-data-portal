"""Configuración del portal, leída solo de variables de entorno (RNF-04).

Reglas:
- `AUTH_MODE=mock` solo se permite con `ENVIRONMENT=local|test` (RNF-01, ADR-0008).
- `AUTH_MODE=entra` exige tenant, cliente y audiencia de Entra ID.
"""

from enum import StrEnum
from functools import lru_cache

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(StrEnum):
    LOCAL = "local"
    TEST = "test"
    DEV = "dev"
    PILOT = "pilot"
    PROD = "prod"


class IntegrationsMode(StrEnum):
    MOCK = "mock"
    REAL = "real"


class AuthMode(StrEnum):
    MOCK = "mock"
    ENTRA = "entra"


ENVIRONMENTS_WITH_MOCK_AUTH = frozenset({Environment.LOCAL, Environment.TEST})


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    environment: Environment = Environment.LOCAL
    integrations_mode: IntegrationsMode = IntegrationsMode.MOCK
    auth_mode: AuthMode = AuthMode.MOCK

    api_prefix: str = "/api/v1"
    log_level: str = "INFO"
    # Lista separada por comas; vacío = todos los módulos descubiertos.
    enabled_modules: str = ""
    cors_origins: str = "http://localhost:3000"

    database_url: str = "postgresql+asyncpg://portal:portal@localhost:5442/portal"
    local_duckdb_path: str = ""

    # Entra ID (ADR-0007)
    entra_tenant_id: str = ""
    entra_client_id: str = ""
    entra_audience: str = ""

    # Plataformas (se usan solo con INTEGRATIONS_MODE=real)
    adf_subscription_id: str = ""
    adf_resource_group: str = ""
    adf_factory_name: str = ""
    databricks_host: str = ""
    databricks_warehouse_id: str = ""
    databricks_dbt_job_id: str = ""
    uc_catalog: str = "foncodes_dev"
    powerbi_workspace_id: str = ""

    # Duración simulada de una ejecución de pipeline en modo mock (segundos).
    mock_run_duration_seconds: float = Field(default=8.0, ge=0)

    # Pipelines (RNF-13: semáforo con máximo 60 s de retraso)
    pipeline_status_refresh_seconds: float = Field(default=30.0, gt=0, le=60)
    # Horas sin una ejecución exitosa a partir de las cuales el semáforo pasa a ámbar.
    pipeline_stale_hours: float = Field(default=26.0, gt=0)
    # 0 desactiva las tareas periódicas (útil en pruebas).
    periodic_tasks_enabled: bool = True

    @field_validator("api_prefix")
    @classmethod
    def _prefix_sin_barra_final(cls, value: str) -> str:
        return "/" + value.strip("/")

    @model_validator(mode="after")
    def _validar_autenticacion(self) -> "Settings":
        if self.auth_mode is AuthMode.MOCK and self.environment not in ENVIRONMENTS_WITH_MOCK_AUTH:
            raise ValueError(
                "AUTH_MODE=mock solo está permitido con ENVIRONMENT=local o test "
                f"(ENVIRONMENT actual: {self.environment.value}). Ver ADR-0008."
            )
        if self.auth_mode is AuthMode.ENTRA:
            faltantes = [
                nombre
                for nombre, valor in (
                    ("ENTRA_TENANT_ID", self.entra_tenant_id),
                    ("ENTRA_CLIENT_ID", self.entra_client_id),
                    ("ENTRA_AUDIENCE", self.entra_audience),
                )
                if not valor
            ]
            if faltantes:
                raise ValueError(f"AUTH_MODE=entra requiere: {', '.join(faltantes)}")
        return self

    @property
    def enabled_module_names(self) -> frozenset[str] | None:
        nombres = {n.strip() for n in self.enabled_modules.split(",") if n.strip()}
        return frozenset(nombres) or None

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
