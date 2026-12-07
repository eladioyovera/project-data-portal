import { BrandLockup } from "@/shared/brand";

export function NoAccessPage() {
  return (
    <main className="login">
      <div className="login__card">
        <BrandLockup size="large" />
        <h1>Sin acceso a Dark</h1>
        <p>
          Su cuenta no tiene ningún rol asignado en Dark. Solicite acceso al administrador del
          portal.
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
