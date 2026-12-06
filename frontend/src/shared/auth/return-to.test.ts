import { describe, expect, it } from "vitest";

import { safeReturnTo } from "./return-to";

describe("safeReturnTo (RNF-07: sin redirecciones abiertas)", () => {
  it.each([
    ["/pipelines", "/pipelines"],
    ["/catalogo?q=persona", "/catalogo?q=persona"],
    [null, "/"],
    ["", "/"],
    ["https://malicioso.example", "/"],
    ["//malicioso.example", "/"],
    ["/\\malicioso.example", "/"],
    ["/auth/callback", "/"],
    ["/login", "/"],
  ])("%s → %s", (input, expected) => {
    expect(safeReturnTo(input)).toBe(expected);
  });
});
