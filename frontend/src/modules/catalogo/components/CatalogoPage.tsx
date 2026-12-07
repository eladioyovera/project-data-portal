import Link from "next/link";
import { Suspense } from "react";

import { catalogoModule } from "../module";
import { getTree, search } from "../api";
import { tableHref } from "../types";

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

const LAYERS: Record<string, string> = {
  bronze: "Datos crudos, tal como llegan de cada fuente",
  silver: "Datos limpios, integrados y con calidad verificada",
  gold: "Marts e indicadores listos para tableros",
};

async function Results({ q }: { q: string }) {
  const hits = await search(q);
  return (
    <section aria-labelledby="resultados-titulo" data-testid="search-results">
      <h2 id="resultados-titulo">
        {hits.length} {hits.length === 1 ? "resultado" : "resultados"} para «{q}»
      </h2>
      <ul className="catalog-list">
        {hits.map((h) => (
          <li key={h.full_name}>
            <Link href={tableHref(h.full_name)} className="mono">
              {h.schema_name}.{h.name}
            </Link>
            <p className="small">{h.description}</p>
            {h.matched_columns.length > 0 && (
              <p className="small muted">
                Columnas: <span className="mono">{h.matched_columns.join(", ")}</span>
              </p>
            )}
          </li>
        ))}
      </ul>
      <p>
        <Link href="/catalogo">← Ver todo el catálogo</Link>
      </p>
    </section>
  );
}

async function Tree() {
  const tree = await getTree();
  return (
    <>
      {tree.map((catalog) => (
        <section
          key={catalog.name}
          aria-label={`Catálogo ${catalog.name}`}
          data-testid="catalog-tree"
        >
          <p className="kicker mono">{catalog.name}</p>
          {catalog.schemas.map((schema) => (
            <details key={schema.name} className="card schema" open>
              <summary>
                <span className="mono">{schema.name}</span>
                <span className="muted small">
                  {" "}
                  · {schema.tables.length} tablas · {LAYERS[schema.name] ?? ""}
                </span>
              </summary>
              <ul className="catalog-list">
                {schema.tables.map((t) => (
                  <li key={t.full_name}>
                    <Link href={tableHref(t.full_name)} className="mono">
                      {t.name}
                    </Link>
                    <p className="small muted">{t.description}</p>
                  </li>
                ))}
              </ul>
            </details>
          ))}
        </section>
      ))}
    </>
  );
}

async function Content({ searchParams }: { searchParams: SearchParams }) {
  const query = await searchParams;
  const q = typeof query.q === "string" ? query.q.trim() : "";
  return (
    <>
      <form className="filters" method="get" action="/catalogo" role="search">
        <label>
          Buscar tablas y columnas
          <input
            type="search"
            name="q"
            defaultValue={q}
            minLength={2}
            maxLength={100}
            placeholder="p. ej. nivel_avance, ubigeo, línea base"
          />
        </label>
        <button type="submit" className="button">
          Buscar
        </button>
      </form>
      {q.length >= 2 ? <Results q={q} /> : <Tree />}
    </>
  );
}

export function CatalogoPage({ searchParams }: { searchParams: SearchParams }) {
  return (
    <>
      <h1>{catalogoModule.title}</h1>
      <p className="lead">{catalogoModule.description}</p>
      <Suspense fallback={<p aria-busy="true">Consultando el catálogo…</p>}>
        <Content searchParams={searchParams} />
      </Suspense>
    </>
  );
}
