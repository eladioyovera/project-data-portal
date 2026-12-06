"""ADR-0003: la composición elige adaptadores según INTEGRATIONS_MODE."""

import pytest

from app.core.composition import build_integrations
from app.core.config import Settings
from app.integrations.pipelines.mock import MockPipelineClient


def test_modo_mock_usa_adaptadores_mock():
    integrations = build_integrations(Settings(_env_file=None))  # type: ignore[call-arg]
    assert isinstance(integrations.pipelines, MockPipelineClient)


def test_modo_real_exige_configuracion_de_plataformas():
    settings = Settings(_env_file=None, integrations_mode="real")  # type: ignore[call-arg, arg-type]
    with pytest.raises(ValueError, match="ADF_SUBSCRIPTION_ID"):
        build_integrations(settings)
