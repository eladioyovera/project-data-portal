/** Contenido provisional de un módulo aún no implementado. */
export function Placeholder({
  title,
  description,
  phase,
  requirements,
}: {
  title: string;
  description: string;
  phase: string;
  requirements: string;
}) {
  return (
    <>
      <h1>{title}</h1>
      <p className="lead">{description}</p>
      <section className="card">
        <p>
          <strong>En construcción.</strong> Este módulo se implementa en la {phase} ({requirements}
          ).
        </p>
      </section>
    </>
  );
}
