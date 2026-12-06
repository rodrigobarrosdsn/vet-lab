import { ThemeProvider } from "next-themes";
import { Exo } from "next/font/google";
import { ReactNode } from "react";
import { Toaster } from "../components/ui/sonner";
import QueryProvider from "./query-provider";

const exo = Exo({
  subsets: ["latin"],
  variable: "--font-exo",
  weight: ["300", "400", "600", "700"],
});

export type Props = {
  children: ReactNode;
};

export default async function LocaleLayout({ children }: Props) {
  return (
    <html suppressHydrationWarning>
      <body
        className={`${exo.className} ${exo.variable} antialiased`}
      >
        <ThemeProvider attribute="class" defaultTheme="light" enableSystem={false}>
          <QueryProvider>
            <Toaster />
            {children}
          </QueryProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}
