import type { Metadata } from "next";
import "./globals.css";
import LocaleLayout from "./providers/providers";

export const metadata: Metadata = {
  title: "vet-lab",
  description: "Sistema de clínica veterinária, construído como laboratório de estudo.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return <LocaleLayout>{children}</LocaleLayout>;
}
