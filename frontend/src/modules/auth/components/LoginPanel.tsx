import { getServerEnv } from "@/shared/config/server-env";
import { ROLE_LABELS } from "@/shared/auth/roles";
import { safeReturnTo } from "@/shared/auth/return-to";

import { mockLogin } from "../actions";
import { getMockUsers } from "../api";

type Props = { searchParams: Promise<Record<string, string | string[] | undefined>> };

const first = (v: string | string[] | undefined) => (Array.isArray(v) ? v[0] : v);

export async function LoginPanel({ searchParams }: Props) {
  const params = await searchParams;
  const returnTo = safeReturnTo(first(params.returnTo));
  const { authMode } = await getServerEnv();

  const error = first(params.error);
  const notice =
    error === "auditoria"
      ? "No se pudo registrar el inicio de sesión en la auditoría. Inténtelo más tarde."
      : error
        ? "No se pudo completar el inicio de sesión. Inténtelo de nuevo."
        : first(params.expirada)
          ? "Su sesión expiró. Vuelva a iniciar sesión."
          : null;

  return (
    <>
      {notice && (
        <p className="notice" role="alert">
          {notice}
        </p>
      )}
      {authMode === "entra" ? (
        <a className="button" href={`/auth/login?returnTo=${encodeURIComponent(returnTo)}`}>
          Iniciar sesión con Microsoft
        </a>
      ) : (
        <MockUserPicker returnTo={returnTo} />
      )}
    </>
  );
}

async function MockUserPicker({ returnTo }: { returnTo: string }) {
  const users = await getMockUsers();
  return (
    <section aria-labelledby="mock-titulo">
      <h2 id="mock-titulo">Modo de desarrollo</h2>
      <p className="muted">
        Autenticación simulada (<code>AUTH_MODE=mock</code>). Elija un usuario de prueba:
      </p>
      <ul className="user-list">
        {users.map((u) => (
          <li key={u.id}>
            <form action={mockLogin}>
              <input type="hidden" name="userId" value={u.id} />
              <input type="hidden" name="returnTo" value={returnTo} />
              <button type="submit" className="user-button" data-testid={`login-${u.id}`}>
                <span className="user-button__name">{u.name}</span>
                <span className="user-button__roles">
                  {u.roles.length ? u.roles.map((r) => ROLE_LABELS[r]).join(", ") : "Sin rol"}
                </span>
              </button>
            </form>
          </li>
        ))}
      </ul>
    </section>
  );
}
