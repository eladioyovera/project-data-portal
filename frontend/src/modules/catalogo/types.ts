/** Tipos de la API de catálogo (doc 06 §3.4). Solo metadatos, nunca valores (ADR-0020). */
export type TableNode = { full_name: string; name: string; description: string };
export type SchemaTree = { name: string; tables: TableNode[] };
export type CatalogTree = { name: string; schemas: SchemaTree[] };

export type ColumnDetail = {
  name: string;
  data_type: string;
  description: string;
  sensitive: boolean;
  restricted: boolean;
};

export type TableDetail = {
  full_name: string;
  name: string;
  catalog: string;
  schema_name: string;
  description: string;
  owner: string;
  has_sensitive_columns: boolean;
  columns: ColumnDetail[];
};

export type LineageNode = { full_name: string; name: string; schema_name: string; level: number };
export type Lineage = {
  table: string;
  nodes: LineageNode[];
  edges: { source: string; target: string }[];
};

export type SearchResult = {
  full_name: string;
  name: string;
  schema_name: string;
  description: string;
  matched_columns: string[];
};

export const tableHref = (fullName: string) => `/catalogo/${encodeURIComponent(fullName)}`;
