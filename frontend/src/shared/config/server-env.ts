import "server-only";

import { connection } from "next/server";

/**
 * Variables de entorno del servidor, leídas en tiempo de ejecución (una sola imagen
 * Docker para todos los entornos). Nunca se exponen al navegador (ADR-0002).
 */
export async function getServerEnv() {
  await connection();
  return {
    backendUrl: process.env.BACKEND_URL ?? "http://localhost:8000",
  };
}
