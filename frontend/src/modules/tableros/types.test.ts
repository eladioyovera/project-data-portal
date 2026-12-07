import { describe, expect, it } from "vitest";

import { filtersQuery, formatMonth, parseFilters } from "./types";

describe("filtros de tableros (S-33)", () => {
  const from = (o: Record<string, string>) => parseFilters((k) => o[k]);

  it("acepta valores válidos", () => {
    expect(
      from({ portafolio: "2024", departamento: "CUSCO", desde: "202401", hasta: "202412" }),
    ).toEqual({ portafolio: 2024, departamento: "CUSCO", desde: 202401, hasta: 202412 });
  });

  it("descarta lo que el backend rechazaría", () => {
    expect(
      from({ portafolio: "1900", departamento: "cusco;drop", desde: "202413", hasta: "x" }),
    ).toEqual({
      portafolio: undefined,
      departamento: undefined,
      desde: undefined,
      hasta: undefined,
    });
  });

  it("arma la consulta solo con filtros definidos", () => {
    expect(filtersQuery({ portafolio: 2024, departamento: undefined }).toString()).toBe(
      "portafolio=2024",
    );
  });

  it("formatea meses", () => {
    expect(formatMonth(202412)).toMatch(/dic.*2024/);
    expect(formatMonth(null)).toBe("—");
  });
});
