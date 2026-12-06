import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "FlowIQ L17 — Laboratorio",
  description: "FlowIQ L17 · Org Experimental A · demo de laboratorio",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es">
      <body>{children}</body>
    </html>
  );
}
