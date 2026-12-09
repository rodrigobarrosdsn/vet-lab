"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import { isAxiosError } from "axios";
import { CalendarDays, Contact, FileText, KeyRound, PawPrint, Shield, Users } from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { ReactNode, useEffect } from "react";
import { Wordmark } from "@/app/components/brand/wordmark";
import { Button } from "@/app/components/ui/button";
import { AuthApi } from "@/app/service/endpoints/auth";
import { cn } from "@/lib/utils";

const LINKS = [
  { href: "/staff", label: "Equipe", icon: Users },
  { href: "/groups", label: "Grupos", icon: Shield },
  { href: "/tutors", label: "Tutores", icon: PawPrint },
  { href: "/agenda", label: "Agenda", icon: CalendarDays },
  { href: "/crm", label: "CRM", icon: Contact },
  { href: "/document-templates", label: "Modelos", icon: FileText },
  { href: "/settings/mfa", label: "MFA", icon: KeyRound },
];

function isCurrent(pathname: string, href: string) {
  return pathname === href || pathname.startsWith(`${href}/`);
}

export default function AppLayout({ children }: { children: ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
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
    return (
      <main className="grid min-h-screen place-items-center bg-background text-muted-foreground">
        Carregando...
      </main>
    );
  }

  const nav = (
    <nav className="flex gap-1 md:flex-col">
      {LINKS.map((link) => {
        const Icon = link.icon;
        const current = isCurrent(pathname, link.href);
        return (
          <Link
            key={link.href}
            href={link.href}
            aria-current={current ? "page" : undefined}
            className={cn(
              "flex items-center gap-2 rounded-md px-3 py-2.5 text-sm text-sidebar-foreground",
              current
                ? "bg-sidebar-primary font-semibold text-sidebar-primary-foreground"
                : "hover:bg-sidebar-accent hover:text-sidebar-accent-foreground",
            )}
          >
            <Icon className="size-4 shrink-0" />
            {link.label}
          </Link>
        );
      })}
    </nav>
  );

  return (
    <div className="flex min-h-screen bg-background">
      <aside className="hidden w-60 shrink-0 flex-col border-r border-sidebar-border bg-sidebar md:flex">
        <div className="flex h-14 items-center border-b border-[#e2e2e2] bg-white px-4">
          <Wordmark />
        </div>
        <div className="p-3">{nav}</div>
      </aside>
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex h-14 items-center justify-between gap-4 border-b border-[#e2e2e2] bg-white px-4 md:px-6">
          <div className="md:hidden">
            <Wordmark />
          </div>
          <div className="ml-auto flex items-center gap-3 text-sm text-muted-foreground">
            <span className="grid size-8 place-items-center rounded-full bg-secondary text-xs font-semibold text-foreground">
              {me.data.name.slice(0, 1).toUpperCase()}
            </span>
            <span className="hidden sm:inline">
              {me.data.name}
              <span className="text-muted-foreground"> · {me.data.group.name}</span>
            </span>
            <Button variant="outline" size="sm" onClick={() => logout.mutate()}>
              Sair
            </Button>
          </div>
        </header>
        <div className="border-b border-sidebar-border bg-sidebar px-3 py-2 md:hidden">{nav}</div>
        <div className="flex-1 px-4 py-6 md:px-8">{children}</div>
      </div>
    </div>
  );
}
