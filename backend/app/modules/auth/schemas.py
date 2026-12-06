from pydantic import BaseModel

from app.core.auth import Role


class MeResponse(BaseModel):
    oid: str
    name: str
    email: str | None
    roles: list[Role]


class MockUser(BaseModel):
    id: str
    name: str
    roles: list[Role]
