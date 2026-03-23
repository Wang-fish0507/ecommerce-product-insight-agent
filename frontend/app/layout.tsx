import type { Metadata } from "next";
import type { ReactNode } from "react";

import { LanguageProvider } from "@/lib/i18n";

import "./globals.css";

export const metadata: Metadata = {
  title: "E-commerce Product Insight Agent",
  description: "Agent-first product review intelligence dashboard for merchandising decisions."
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <LanguageProvider>{children}</LanguageProvider>
      </body>
    </html>
  );
}
