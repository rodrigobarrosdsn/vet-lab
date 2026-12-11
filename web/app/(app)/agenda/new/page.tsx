"use client";

import { useMutation } from "@tanstack/react-query";
import { isAxiosError } from "axios";
import Link from "next/link";
import { useState } from "react";
import { pageTitleClass, textLinkClass } from "@/app/components/shell/chrome";
import { errorMessage } from "@/app/service/endpoints/api";
import { AgendaApi, Appointment } from "@/app/service/endpoints/agenda";
import { AppointmentForm } from "../appointment-form";

export default function NewAppointmentPage() {
  const [saved, setSaved] = useState<Appointment | null>(null);
  const [error, setError] = useState<string | null>(null);
  const create = useMutation({
    mutationFn: AgendaApi.createAppointment,
    onSuccess: (appointment) => {
      setSaved(appointment);
      setError(null);
    },
    onError: (caught) => {
      setSaved(null);
      setError(isAxiosError(caught) ? errorMessage(caught) : "Não foi possível salvar.");
    },
  });

  return (
    <main className="flex flex-col gap-8">
      <div className="flex items-center justify-between gap-3">
        <h1 className={pageTitleClass}>Novo agendamento</h1>
        <Link href="/agenda" className={textLinkClass}>
          Voltar
        </Link>
      </div>
      <AppointmentForm
        pending={create.isPending}
        error={error}
        payload={saved}
        onSubmit={(body) => create.mutate(body)}
        onRetry={() => {
          const body = create.variables;
          if (body) create.mutate(body);
        }}
      />
    </main>
  );
}
