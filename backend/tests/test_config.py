"""RNF-01, RNF-04, ADR-0008: reglas de configuración."""

import pytest
from pydantic import ValidationError

from app.core.config import AuthMode, Settings


def make(**values: str) -> Settings:
    return Settings(_env_file=None, **values)  # type: ignore[call-arg, arg-type]


@pytest.mark.parametrize("environment", ["dev", "pilot", "prod"])
def test_auth_mock_prohibido_fuera_de_local_y_test(environment):
    with pytest.raises(ValidationError, match="AUTH_MODE=mock solo está permitido"):
        make(environment=environment, auth_mode="mock")


@pytest.mark.parametrize("environment", ["local", "test"])
def test_auth_mock_permitido_en_local_y_test(environment):
    assert make(environment=environment, auth_mode="mock").auth_mode is AuthMode.MOCK


def test_auth_entra_exige_tenant_cliente_y_audiencia():
    with pytest.raises(ValidationError, match="ENTRA_TENANT_ID, ENTRA_CLIENT_ID, ENTRA_AUDIENCE"):
        make(environment="prod", auth_mode="entra")


def test_auth_entra_completo():
    s = make(
        environment="prod",
        auth_mode="entra",
        entra_tenant_id="t",
        entra_client_id="c",
        entra_audience="api://portal",
    )
    assert s.auth_mode is AuthMode.ENTRA


def test_enabled_modules_vacio_significa_todos():
    assert make().enabled_module_names is None
    assert make(enabled_modules="salud, pipelines").enabled_module_names == {"salud", "pipelines"}


def test_api_prefix_normalizado():
    assert make(api_prefix="api/v1/").api_prefix == "/api/v1"
