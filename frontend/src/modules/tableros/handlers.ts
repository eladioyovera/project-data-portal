import "server-only";

import { connection, NextResponse, type NextRequest } from "next/server";

import { BackendError } from "@/shared/api/backend";
import { getRequestEnv } from "@/shared/config/server-env";

import { exportReport } from "./api";
import { parseFilters, type ReportId } from "./types";

const REPORTS: readonly ReportId[] = ["clasificacion", "resultados", "indicadores"];

function back(returnTo: string, error: string): NextResponse {
  const url = new URL(returnTo, getRequestEnv().appBaseUrl);
  url.searchParams.set("error", error);
  return NextResponse.redirect(url, 303);
}

/** POST /tableros/exportar: el BFF pide el Excel al backend con la sesión y lo entrega como
 * descarga (ADR-0022). El navegador nunca habla con el backend. */
export async function exportHandler(request: NextRequest): Promise<NextResponse> {
  await connection();
  const form = await request.formData();
  const raw = form.get("returnTo");
  // Solo rutas internas de tableros: evita redirecciones abiertas.
  const returnTo =
    typeof raw === "string" && /^\/tableros(\/[a-z0-9-]*)?(\?[^\s]*)?$/.test(raw)
      ? raw
      : "/tableros";
  const report = REPORTS.find((r) => r === form.get("report"));
  if (!report) return back(returnTo, "REPORTE_INVALIDO");

  try {
    const file = await exportReport(
      report,
      parseFilters((k) => form.get(k)),
    );
    return new NextResponse(file.body, {
      headers: {
        "Content-Type": file.contentType,
        "Content-Disposition": file.disposition ?? `attachment; filename="dark-${report}.xlsx"`,
        "Cache-Control": "no-store",
      },
    });
  } catch (error) {
    if (error instanceof BackendError) {
      if (error.status === 401)
        return NextResponse.redirect(new URL("/auth/expirada", getRequestEnv().appBaseUrl), 303);
      return back(returnTo, error.code);
    }
    throw error;
  }
}
