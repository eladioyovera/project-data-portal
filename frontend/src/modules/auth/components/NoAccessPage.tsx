export function NoAccessPage() {
  return (
    <main className="login">
      <div className="login__card">
        <h1>Sin acceso al portal</h1>
        <p>
          Su cuenta no tiene ningún rol asignado en el Portal Maestro de Datos. Solicite acceso al
          administrador del portal.
        </p>
        <form action="/auth/logout" method="post">
          <button type="submit" className="button">
            Cerrar sesión
          </button>
        </form>
      </div>
    </main>
  );
}
