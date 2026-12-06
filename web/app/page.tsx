"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { Wordmark } from "./components/brand/wordmark";
import { Button } from "./components/ui/button";
import { HealthApi } from "./service/endpoints/health";

export default function Home() {
  const health = useQuery({ queryKey: ["health"], queryFn: HealthApi.get });

  let status = "verificando...";
  if (health.isSuccess) status = health.data.status;
  if (health.isError) status = "fora do ar";

  return (
    <main className="mx-auto flex min-h-screen max-w-lg flex-col justify-center gap-5 px-8">
      <Wordmark />
      <h1 className="text-[28px] font-light text-foreground">vet-lab</h1>
      <p className="text-muted-foreground">
        Sistema de clínica veterinária, construído como laboratório de estudo.
        Dados fictícios.
      </p>
      <p>
        API: <span className="font-mono">{status}</span>
      </p>
      <Button asChild className="w-fit rounded-full px-6">
        <Link href="/login">Entrar</Link>
      </Button>
    </main>
  );
}
