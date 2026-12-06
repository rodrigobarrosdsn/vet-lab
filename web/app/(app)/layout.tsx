"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import { isAxiosError } from "axios";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ReactNode, useEffect } from "react";
import { Button } from "@/app/components/ui/button";
import { AuthApi } from "@/app/service/endpoints/auth";

const LINKS = [
  { href: "/staff", label: "Equipe" },
  { href: "/groups", label: "Grupos" },
  { href: "/tutors", label: "Tutores" },
  { href: "/settings/mfa", label: "MFA" },
];

export default function AppLayout({ children }: { children: ReactNode }) {
  const router = useRouter();
  const me = useQuery({ queryKey: ["me"], queryFn: AuthApi.me, retry: false });
  const logout = useMutation({
    mutationFn: AuthApi.logout,
    onSuccess: () => router.replace("/login"),
  });
  const unauthenticated =
    me.isError && isAxiosError(me.error) && me.error.response?.status === 401;

  useEffect(() => {
    if (unauthenticated) router.replace("/login");
  }, [unauthenticated, router]);

  if (!me.isSuccess) {
    return <main className="p-8 text-muted-foreground">Carregando...</main>;
  }

  return (
    <div className="mx-auto flex min-h-screen max-w-5xl flex-col gap-6 px-6 py-6">
      <header className="flex items-center justify-between border-b pb-4">
        <nav className="flex gap-4">
          {LINKS.map((link) => (
            <Link key={link.href} href={link.href} className="font-medium underline">
              {link.label}
            </Link>
          ))}
        </nav>
        <div className="flex items-center gap-3 text-sm">
          <span>
            {me.data.name} · {me.data.group.name}
          </span>
          <Button variant="outline" size="sm" onClick={() => logout.mutate()}>
            Sair
          </Button>
        </div>
      </header>
      {children}
    </div>
  );
}
