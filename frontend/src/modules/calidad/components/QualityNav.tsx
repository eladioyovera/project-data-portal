import Link from "next/link";

const TABS = [
  { href: "/calidad", label: "Pruebas de dbt", id: "pruebas" },
  { href: "/calidad/metricas", label: "Métricas", id: "metricas" },
  { href: "/calidad/duplicados", label: "Duplicados", id: "duplicados" },
] as const;

export type QualityTab = (typeof TABS)[number]["id"];

/** Navegación entre vistas de calidad. Duplicados solo se ofrece a quien puede verlos. */
export function QualityNav({
  current,
  showDuplicates,
}: {
  current: QualityTab;
  showDuplicates: boolean;
}) {
  return (
    <nav className="subnav" aria-label="Vistas de calidad">
      <ul>
        {TABS.filter((t) => t.id !== "duplicados" || showDuplicates).map((t) => (
          <li key={t.id}>
            <Link href={t.href} aria-current={t.id === current ? "page" : undefined}>
              {t.label}
            </Link>
          </li>
        ))}
      </ul>
    </nav>
  );
}
