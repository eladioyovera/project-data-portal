import Link from "next/link";
import { Suspense } from "react";

import { BackendError } from "@/shared/api/backend";
import { formatNumber } from "@/shared/ui/format";

import { getDuplicates } from "../api";
import type { PersonView } from "../types";
import { qualityErrorMessage } from "./QualityError";
import { QualityHeader } from "./QualityHeader";

type SearchParams = Promise<Record<string, string | string[] | undefined>>;
const SCORE = new Intl.NumberFormat("es-PE", { maximumFractionDigits: 3 });

function Person({ person }: { person: PersonView }) {
  return (
    <>
      <span className="person__name">{person.name ?? "—"}</span>
      <span className="muted small">
        {person.birth ?? "s/f"} · {person.has_document ? "con documento" : "sin documento"} ·{" "}
        {person.sources} {person.sources === 1 ? "fuente" : "fuentes"}
      </span>
    </>
  );
}

/** RF-11: candidatos a duplicado. Enmascarados por defecto; revelar audita (ADR-0020, S-28). */
async function Duplicates({ searchParams }: { searchParams: SearchParams }) {
  const query = await searchParams;
  const reveal = query.revelar === "1";
  const page = Math.max(1, Number(query.page) || 1);

  let data;
  try {
    data = await getDuplicates(page, reveal);
  } catch (error) {
    if (error instanceof BackendError && error.code === "AUDIT_UNAVAILABLE") {
      return (
        <p role="alert" className="notice">
          No se pudo registrar la auditoría; los datos personales no se mostraron.
        </p>
      );
    }
    const message = qualityErrorMessage(error);
    if (message)
      return (
        <p role="alert" className="notice">
          {message}
        </p>
      );
    throw error;
  }
  const pages = Math.max(1, Math.ceil(data.total / data.page_size));
  const link = (p: number) => `/calidad/duplicados?page=${p}${reveal ? "&revelar=1" : ""}`;

  return (
    <>
      <section className="card privacy" aria-labelledby="privacidad-titulo">
        <h2 id="privacidad-titulo" className="visually-hidden">
          Datos personales
        </h2>
        {data.masked ? (
          <>
            <p>
              Los nombres y fechas de nacimiento están <strong>enmascarados</strong>.{" "}
              {data.can_reveal
                ? "Puede mostrarlos para comparar los registros; la consulta queda registrada en la auditoría."
                : "Solo el rol de ingeniería de datos puede verlos sin máscara."}
            </p>
            {data.can_reveal && (
              /* Formulario GET y no enlace: un enlace se precarga y auditaría sin que el usuario lo pida. */
              <form method="get" action="/calidad/duplicados">
                <input type="hidden" name="revelar" value="1" />
                <input type="hidden" name="page" value={page} />
                <button type="submit" className="button">
                  Mostrar datos personales
                </button>
              </form>
            )}
          </>
        ) : (
          <p role="status" className="notice notice--ok">
            Datos personales visibles. Esta consulta quedó registrada en la auditoría (
            <span className="mono">data.view_sensitive</span>).{" "}
            <Link href={`/calidad/duplicados?page=${page}`}>Volver a enmascarar</Link>
          </p>
        )}
      </section>

      <p className="muted small">
        {formatNumber(data.total)} pares de personas posiblemente duplicadas, ordenados por
        similitud.
      </p>
      <table className="table" data-testid="duplicates-table">
        <caption className="visually-hidden">Candidatos a duplicado</caption>
        <thead>
          <tr>
            <th scope="col" className="num">
              Similitud
            </th>
            <th scope="col">Persona A</th>
            <th scope="col">Persona B</th>
            <th scope="col">Distrito</th>
            <th scope="col">Estado</th>
          </tr>
        </thead>
        <tbody>
          {data.items.map((c) => (
            <tr key={c.id}>
              <td className="num">{SCORE.format(c.score)}</td>
              <td className="person">
                <Person person={c.person_a} />
              </td>
              <td className="person">
                <Person person={c.person_b} />
              </td>
              <td>
                {c.district ?? "—"} <span className="muted mono small">{c.ubigeo}</span>
              </td>
              <td>
                <span className="tag">{c.status}</span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {pages > 1 && (
        <nav className="pager" aria-label="Paginación de duplicados">
          {page > 1 && (
            <Link href={link(page - 1)} prefetch={false}>
              ← Anteriores
            </Link>
          )}
          <span>
            Página {page} de {pages}
          </span>
          {page < pages && (
            <Link href={link(page + 1)} prefetch={false}>
              Siguientes →
            </Link>
          )}
        </nav>
      )}
    </>
  );
}

export function DuplicadosPage({ searchParams }: { searchParams: SearchParams }) {
  return (
    <>
      <Suspense fallback={<h1>Calidad</h1>}>
        <QualityHeader current="duplicados" />
      </Suspense>
      <Suspense fallback={<p aria-busy="true">Consultando los candidatos a duplicado…</p>}>
        <Duplicates searchParams={searchParams} />
      </Suspense>
    </>
  );
}
