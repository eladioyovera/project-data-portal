from app.core.auth import Principal, Role
from app.modules.auth.service import me, mock_users


def test_me_ordena_roles_de_forma_estable():
    p = Principal("oid-1", "Ana", None, frozenset({Role.AUDITOR, Role.ADMIN}))
    assert me(p).roles == [Role.ADMIN, Role.AUDITOR]


def test_mock_users_incluye_un_usuario_por_rol_y_uno_sin_rol():
    users = mock_users()
    roles = [u.roles for u in users]
    for role in Role:
        assert [role] in roles
    assert [] in roles
    assert all("@" not in u.name for u in users)  # no se exponen correos
