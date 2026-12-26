import type { Metadata, Viewport } from "next";
import "@fontsource-variable/inter";
import "@fontsource-variable/plus-jakarta-sans";
import "@fontsource-variable/noto-sans-telugu";
import "@fontsource-variable/noto-sans-devanagari";
import "./globals.css";
import { Providers } from "@/components/layout/providers";
import { THEME_SCRIPT } from "@/stores/preferences";

export const metadata: Metadata = {
  title: "PRAYOGA · The world is your classroom",
  description: "Experiential learning that connects school concepts to everyday life, in English, Telugu and Hindi.",
};

export const viewport: Viewport = { themeColor: "#4F46E5", viewportFit: "cover" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }} />
      </head>
      <body className="antialiased">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
