import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";

import "@fontsource/instrument-sans/latin-400.css";
import "@fontsource/instrument-sans/latin-500.css";
import "@fontsource/jetbrains-mono/latin-400.css";
import "@fontsource/jetbrains-mono/latin-500.css";
import "./globals.css";

import { PRODUCT_CREDIT, PRODUCT_NAME, PRODUCT_TAGLINE } from "@/shared/brand";

export const metadata: Metadata = {
  title: { default: `${PRODUCT_NAME} · ${PRODUCT_TAGLINE}`, template: `%s · ${PRODUCT_NAME}` },
  description: `${PRODUCT_TAGLINE}: capa de control sobre las plataformas de datos de FONCODES. ${PRODUCT_CREDIT}.`,
  applicationName: PRODUCT_NAME,
};

export const viewport: Viewport = {
  themeColor: "#0A2426",
  colorScheme: "dark",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="es">
      <body>{children}</body>
    </html>
  );
}
