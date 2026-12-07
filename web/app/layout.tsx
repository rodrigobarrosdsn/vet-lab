import type { Metadata } from "next";
import "./globals.css";
import LocaleLayout from "./providers/providers";

const appOrigin = process.env.NEXT_PUBLIC_APP_URL;
const ogImage = { url: "/icon.png", width: 1024, height: 1024 };

export const metadata: Metadata = {
  ...(appOrigin ? { metadataBase: new URL(appOrigin) } : {}),
  title: "Mega Vet e Pet",
  description: "Acesso da equipe à clínica.",
  openGraph: {
    type: "website",
    title: "Mega Vet e Pet",
    description: "Acesso da equipe à clínica.",
    ...(appOrigin ? { images: [ogImage] } : {}),
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <LocaleLayout>
      {appOrigin ? null : (
        <>
          <meta property="og:image" content="/icon.png" />
          <meta property="og:image:width" content="1024" />
          <meta property="og:image:height" content="1024" />
        </>
      )}
      {children}
    </LocaleLayout>
  );
}
