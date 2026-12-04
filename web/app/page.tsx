"use client";

import { useQuery } from "@tanstack/react-query";
import { HealthApi } from "./service/endpoints/health";

export default function Home() {
  const health = useQuery({ queryKey: ["health"], queryFn: HealthApi.get });

  let status = "verificando...";
  if (health.isSuccess) status = health.data.status;
  if (health.isError) status = "fora do ar";

  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col justify-center gap-4 px-8">
      <h1 className="text-3xl font-semibold tracking-tight">vet-lab</h1>
      <p className="text-muted-foreground">
        Sistema de clínica veterinária, construído como laboratório de estudo.
        Dados fictícios.
      </p>
      <p>
        API: <span className="font-mono">{status}</span>
      </p>
    </main>
  );
}
