"""RF-03, ADR-0015: validación de tokens de Entra ID y simulados."""

import time
from typing import Any

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa

from app.core.auth import Role
from app.core.auth.verifiers import EntraTokenVerifier, MockTokenVerifier
from app.core.config import Settings
from app.core.errors import UnauthorizedError

TENANT = "11111111-2222-3333-4444-555555555555"
AUDIENCE = "api://portal-datos"
CLIENT_ID = "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
ISS_V2 = f"https://login.microsoftonline.com/{TENANT}/v2.0"
ISS_V1 = f"https://sts.windows.net/{TENANT}/"

KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
OTHER_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def settings() -> Settings:
    return Settings(  # type: ignore[call-arg]
        _env_file=None,
        environment="prod",
        auth_mode="entra",
        entra_tenant_id=TENANT,
        entra_client_id=CLIENT_ID,
        entra_audience=AUDIENCE,
    )


def verifier() -> EntraTokenVerifier:
    return EntraTokenVerifier(settings(), key_resolver=lambda _token: KEY.public_key())


def token(key: Any = KEY, algorithm: str = "RS256", **overrides: Any) -> str:
    now = int(time.time())
    claims = {
        "iss": ISS_V2,
        "aud": AUDIENCE,
        "iat": now,
        "nbf": now,
        "exp": now + 3600,
        "oid": "oid-123",
        "name": "Persona de Prueba",
        "preferred_username": "p@example.org",
        "roles": ["portal.analyst", "portal.auditor", "otra.app.rol"],
    }
    claims.update(overrides)
    claims = {k: v for k, v in claims.items() if v is not None}
    return jwt.encode(claims, key, algorithm=algorithm)


async def test_token_v2_valido():
    p = await verifier().verify(token())
    assert p.oid == "oid-123"
    assert p.email == "p@example.org"
    assert p.roles == {Role.ANALYST, Role.AUDITOR}  # roles ajenos al portal se ignoran


async def test_token_v1_y_audiencia_por_client_id():
    p = await verifier().verify(token(iss=ISS_V1, aud=CLIENT_ID))
    assert p.oid == "oid-123"


@pytest.mark.parametrize(
    "overrides",
    [
        {"exp": int(time.time()) - 3600},  # expirado (más allá del margen)
        {"aud": "api://otra-api"},  # otra audiencia
        {"iss": "https://login.microsoftonline.com/otro-tenant/v2.0"},  # otro tenant
        {"oid": None},  # sin oid
        {"nbf": int(time.time()) + 3600},  # aún no válido
    ],
    ids=["expirado", "audiencia", "emisor", "sin-oid", "nbf"],
)
async def test_tokens_invalidos(overrides):
    with pytest.raises(UnauthorizedError):
        await verifier().verify(token(**overrides))


async def test_firma_de_otra_clave():
    with pytest.raises(UnauthorizedError):
        await verifier().verify(token(key=OTHER_KEY))


async def test_rechaza_algoritmo_simetrico():
    forged = token(key="secreto-compartido-de-al-menos-32-bytes!!", algorithm="HS256")
    with pytest.raises(UnauthorizedError):
        await verifier().verify(forged)


async def test_rechaza_basura():
    with pytest.raises(UnauthorizedError):
        await verifier().verify("no-es-un-jwt")


async def test_mock_verifier():
    v = MockTokenVerifier()
    assert (await v.verify("mock.admin")).roles == {Role.ADMIN}
    for bad in ("mock.desconocido", "admin", "", token()):
        with pytest.raises(UnauthorizedError):
            await v.verify(bad)
