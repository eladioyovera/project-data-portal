import { describe, expect, it } from "vitest";

import { formatDateTime, formatDuration, formatNumber } from "./format";

describe("formatos (RNF-27)", () => {
  it("duraciones legibles", () => {
    expect(formatDuration(null)).toBe("—");
    expect(formatDuration(42)).toBe("42 s");
    expect(formatDuration(125)).toBe("2 min 5 s");
    expect(formatDuration(3720)).toBe("1 h 2 min");
  });

  it("números con separador de miles", () => {
    expect(formatNumber(18432)).toBe("18,432");
    expect(formatNumber(null)).toBe("—");
  });

  it("fechas en hora de Lima", () => {
    expect(formatDateTime("2026-12-06T17:30:00Z")).toContain("12:30");
    expect(formatDateTime(null)).toBe("—");
  });
});
