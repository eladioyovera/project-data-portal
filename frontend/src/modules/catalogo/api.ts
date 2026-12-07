import "server-only";

import { backendFetch } from "@/shared/api/backend";

import type { CatalogTree, Lineage, SearchResult, TableDetail } from "./types";

const name = (fullName: string) => encodeURIComponent(fullName);

export function getTree(): Promise<CatalogTree[]> {
  return backendFetch("/catalog/tree");
}

export function getTable(fullName: string): Promise<TableDetail> {
  return backendFetch(`/catalog/tables/${name(fullName)}`);
}

export function getLineage(fullName: string): Promise<Lineage> {
  return backendFetch(`/catalog/tables/${name(fullName)}/lineage`);
}

export function search(q: string): Promise<SearchResult[]> {
  return backendFetch(`/catalog/search?q=${encodeURIComponent(q)}`);
}
