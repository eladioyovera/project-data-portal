"""Verificadores de token según AUTH_MODE (ADR-0008, ADR-0015).

Nunca se registran tokens ni datos personales en los logs (RNF-25).
"""

import asyncio
from collections.abc import Callable
from typing import Any, Protocol

import jwt

from app.core.auth.principal import Principal
from app.core.auth.roles import Role, roles_from_claim
from app.core.config import Settings
from app.core.errors import UnauthorizedError
from app.core.logging import get_logger

logger = get_logger(__name__)

MOCK_TOKEN_PREFIX = "mock."  # noqa: S105 - prefijo de tokens simulados, no un secreto


class TokenVerifier(Protocol):
    async def verify(self, token: str) -> Principal:
        """Devuelve el usuario del token o lanza UnauthorizedError."""
        ...


# ---------------------------------------------------------------------------
# Modo simulado: solo ENVIRONMENT=local|test (lo garantiza Settings)
# ---------------------------------------------------------------------------
MOCK_USERS: dict[str, Principal] = {
    p.oid.removeprefix("mock-"): p
    for p in (
        Principal("mock-admin", "Ana Administradora", "admin@example.org", frozenset({Role.ADMIN})),
        Principal(
            "mock-ingeniero",
            "Iván Ingeniero de Datos",
            "ingeniero@example.org",
            frozenset({Role.DATA_ENGINEER}),
        ),
        Principal(
            "mock-analista", "Alicia Analista", "analista@example.org", frozenset({Role.ANALYST})
        ),
        Principal(
            "mock-directivo", "Diego Directivo", "directivo@example.org", frozenset({Role.VIEWER})
        ),
        Principal(
            "mock-auditor", "Aurora Auditora", "auditor@example.org", frozenset({Role.AUDITOR})
        ),
        Principal("mock-sin-rol", "Sergio Sin Rol", "sinrol@example.org", frozenset()),
    )
}


class MockTokenVerifier:
    """Acepta tokens `mock.<id>` de los usuarios de prueba. Datos 100 % ficticios."""

    async def verify(self, token: str) -> Principal:
        user_id = (
            token.removeprefix(MOCK_TOKEN_PREFIX) if token.startswith(MOCK_TOKEN_PREFIX) else ""
        )
        principal = MOCK_USERS.get(user_id)
        if principal is None:
            raise UnauthorizedError("Token inválido")
        return principal


# ---------------------------------------------------------------------------
# Entra ID: JWT RS256 validado contra las claves públicas (JWKS) del tenant
# ---------------------------------------------------------------------------
KeyResolver = Callable[[str], Any]


class EntraTokenVerifier:
    def __init__(
        self, settings: Settings, key_resolver: KeyResolver | None = None, leeway_seconds: int = 60
    ) -> None:
        tenant = settings.entra_tenant_id
        self._issuers = [
            f"https://login.microsoftonline.com/{tenant}/v2.0",  # tokens v2
            f"https://sts.windows.net/{tenant}/",  # tokens v1 (accessTokenAcceptedVersion=null)
        ]
        self._audiences = [a for a in {settings.entra_audience, settings.entra_client_id} if a]
        self._leeway = leeway_seconds
        if key_resolver is None:
            jwks = jwt.PyJWKClient(
                f"https://login.microsoftonline.com/{tenant}/discovery/v2.0/keys",
                cache_keys=True,
                lifespan=3600,
                timeout=5,
            )
            key_resolver = lambda token: jwks.get_signing_key_from_jwt(token).key  # noqa: E731
        self._resolve_key = key_resolver

    async def verify(self, token: str) -> Principal:
        try:
            key = await asyncio.to_thread(self._resolve_key, token)
            claims: dict[str, Any] = jwt.decode(
                token,
                key,
                algorithms=["RS256"],
                audience=self._audiences,
                issuer=self._issuers,
                leeway=self._leeway,
                options={"require": ["exp", "iat", "iss", "aud", "oid"]},
            )
        except (jwt.PyJWTError, ValueError) as exc:
            logger.warning("token_rechazado", extra={"reason": type(exc).__name__})
            raise UnauthorizedError("Token inválido o expirado") from None

        return Principal(
            oid=str(claims["oid"]),
            name=str(claims.get("name", "")),
            email=claims.get("preferred_username") or claims.get("upn") or claims.get("email"),
            roles=roles_from_claim(claims.get("roles")),
        )
