/** Roles del portal (doc 06 §2, ADR-0007). */
export const ROLES = ["admin", "data_engineer", "analyst", "viewer", "auditor"] as const;

export type Role = (typeof ROLES)[number];

export const ROLE_LABELS: Record<Role, string> = {
  admin: "Administrador",
  data_engineer: "Ingeniero de datos",
  analyst: "Analista",
  viewer: "Directivo",
  auditor: "Auditor",
};
