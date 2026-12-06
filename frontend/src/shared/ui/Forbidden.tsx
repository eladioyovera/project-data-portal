/** Acceso denegado a un módulo por rol (RF-02). El backend aplica la misma regla (RNF-02). */
export function Forbidden({ title }: { title: string }) {
  return (
    <section className="card" role="alert">
      <h1>Acceso restringido</h1>
      <p>Su rol no tiene acceso al módulo «{title}».</p>
    </section>
  );
}
