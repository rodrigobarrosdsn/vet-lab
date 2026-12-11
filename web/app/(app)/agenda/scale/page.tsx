"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useState } from "react";
import { fieldLabelClass, pageTitleClass, panelClass, textLinkClass } from "@/app/components/shell/chrome";
import { Button } from "@/app/components/ui/button";
import { Input } from "@/app/components/ui/input";
import { AgendaApi } from "@/app/service/endpoints/agenda";
import { AuthApi } from "@/app/service/endpoints/auth";

function currentMonth(): string {
  const now = new Date();
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}`;
}

export default function ShiftScalePage() {
  const queryClient = useQueryClient();
  const [monthValue, setMonthValue] = useState(currentMonth);
  const [yearText, monthText] = monthValue.split("-");
  const year = Number(yearText);
  const month = Number(monthText);
  const ready = Number.isInteger(year) && month >= 1 && month <= 12;
  const me = useQuery({ queryKey: ["me"], queryFn: AuthApi.me });
  const canManage = me.data?.scopes.includes("appointment:manage") ?? false;
  const scale = useQuery({
    queryKey: ["shift-scale", year, month],
    queryFn: () => AgendaApi.getShiftScale(year, month),
    enabled: ready,
  });
  const confirm = useMutation({
    mutationFn: () => AgendaApi.confirmShiftScale(year, month),
    onSuccess: (row) => queryClient.setQueryData(["shift-scale", year, month], row),
  });

  return (
    <main className="flex flex-col gap-8">
      <div className="flex items-center justify-between gap-3">
        <h1 className={pageTitleClass}>Escala</h1>
        <Link href="/agenda" className={textLinkClass}>
          Voltar
        </Link>
      </div>

      <section className={panelClass}>
        <label className="flex flex-col gap-1">
          <span className={fieldLabelClass}>Mês</span>
          <Input
            type="month"
            value={monthValue}
            onChange={(event) => setMonthValue(event.target.value)}
          />
        </label>
        {scale.isPending && <p className="text-muted-foreground">Carregando...</p>}
        {scale.isError && (
          <div className="flex flex-col gap-3">
            <p>Não foi possível carregar a agenda.</p>
            <Button type="button" variant="outline" onClick={() => scale.refetch()}>
              Tentar de novo
            </Button>
          </div>
        )}
        {scale.isSuccess && (
          <div className="flex flex-col gap-1 text-sm">
            <p>year: {scale.data.year}</p>
            <p>month: {scale.data.month}</p>
            <p>confirmed: {scale.data.confirmed ? "true" : "false"}</p>
            <p>confirmed_at: {scale.data.confirmed_at ?? "—"}</p>
          </div>
        )}
        {canManage && (
          <Button type="button" disabled={!ready || confirm.isPending} onClick={() => confirm.mutate()}>
            Confirmar mês
          </Button>
        )}
      </section>
    </main>
  );
}
