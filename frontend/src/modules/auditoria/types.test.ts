import { describe, expect, it } from "vitest";

import { parseAuditQuery, toBackendParams } from "./types";

describe("filtros de auditoría (RF-23)", () => {
  it("descarta acciones y fechas inválidas", () => {
    expect(parseAuditQuery({ action: "borrar", desde: "ayer", page: "-3" })).toEqual({
      email: undefined,
      action: undefined,
      desde: undefined,
      hasta: undefined,
      page: 1,
    });
  });

  it("convierte días de Lima a instantes; hasta incluye el día completo", () => {
    const p = toBackendParams({
      desde: "2026-12-01",
      hasta: "2026-12-06",
      page: 2,
      email: "a@b.pe",
    });
    expect(p.get("desde")).toBe("2026-12-01T00:00:00-05:00");
    expect(p.get("hasta")).toBe("2026-12-07T05:00:00.000Z");
    expect(p.get("user_email")).toBe("a@b.pe");
    expect(p.get("page")).toBe("2");
  });
});
