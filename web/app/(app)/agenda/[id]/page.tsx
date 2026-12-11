"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { isAxiosError } from "axios";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useState } from "react";
import { pageTitleClass, textLinkClass } from "@/app/components/shell/chrome";
import { Button } from "@/app/components/ui/button";
import { errorMessage } from "@/app/service/endpoints/api";
import { AgendaApi, AppointmentWrite } from "@/app/service/endpoints/agenda";
import { AuthApi } from "@/app/service/endpoints/auth";
import { TutorsApi } from "@/app/service/endpoints/tutors";
import { AppointmentForm } from "../appointment-form";

function failureText(caught: unknown): string {
  if (isAxiosError(caught)) return errorMessage(caught);
  return "Não foi possível salvar.";
}

export default function EditAppointmentPage() {
  const params = useParams<{ id: string }>();
  const appointmentId = Number(params.id);
  const router = useRouter();
  const queryClient = useQueryClient();
  const [error, setError] = useState<string | null>(null);
  const [lastWrite, setLastWrite] = useState<AppointmentWrite | null>(null);
  const me = useQuery({ queryKey: ["me"], queryFn: AuthApi.me });
  const canManage = me.data?.scopes.includes("appointment:manage") ?? false;
  const appointment = useQuery({
    queryKey: ["appointment", appointmentId],
    queryFn: () => AgendaApi.getAppointment(appointmentId),
    enabled: Number.isInteger(appointmentId),
    retry: false,
  });
  const tutor = useQuery({
    queryKey: ["tutor", appointment.data?.client_id],
    queryFn: () => TutorsApi.get(appointment.data?.client_id ?? 0),
    enabled: appointment.isSuccess,
  });
  const update = useMutation({
    mutationFn: (body: AppointmentWrite) => AgendaApi.updateAppointment(appointmentId, body),
    onSuccess: (row) => {
      setError(null);
      queryClient.setQueryData(["appointment", appointmentId], row);
    },
    onError: (caught) => setError(failureText(caught)),
  });
  const remove = useMutation({
    mutationFn: () => AgendaApi.deleteAppointment(appointmentId),
    onSuccess: () => router.push("/agenda"),
    onError: (caught) => setError(failureText(caught)),
  });

  const retry = () => {
    if (appointment.isError) appointment.refetch();
    if (lastWrite) update.mutate(lastWrite);
  };

  return (
    <main className="flex flex-col gap-8">
      <div className="flex items-center justify-between gap-3">
        <h1 className={pageTitleClass}>Agendamento</h1>
        <Link href="/agenda" className={textLinkClass}>
          Voltar
        </Link>
      </div>

      {appointment.isPending && <p className="text-muted-foreground">Carregando...</p>}

      {(appointment.isError || error) && (
        <div className="flex flex-col gap-3">
          <p>{appointment.isError ? failureText(appointment.error) : error}</p>
          <Button type="button" variant="outline" onClick={retry}>
            Tentar de novo
          </Button>
        </div>
      )}

      {appointment.isSuccess && tutor.isSuccess && canManage && (
        <AppointmentForm
          key={`${appointment.data.id}-${appointment.data.start_time}`}
          initial={{
            visit_type_id: String(appointment.data.visit_type_id),
            visit_type_status_id: String(appointment.data.visit_type_status_id),
            duration_minutes: String(appointment.data.duration_minutes),
            appointment_date: appointment.data.appointment_date,
            professional_id: String(appointment.data.professional_id),
            start_time: appointment.data.start_time.slice(0, 5),
            client_name: tutor.data.name,
            chart_number: "",
            animal_id: String(appointment.data.animal_id),
            recurring: appointment.data.recurring,
            schedule_set: appointment.data.schedule_set,
          }}
          pending={update.isPending || remove.isPending}
          error={error}
          payload={update.data ?? appointment.data}
          onSubmit={(body) => {
            setLastWrite(body);
            update.mutate(body);
          }}
          onRetry={retry}
        />
      )}

      {appointment.isSuccess && canManage && (
        <Button
          type="button"
          variant="outline"
          disabled={remove.isPending}
          onClick={() => remove.mutate()}
        >
          Excluir
        </Button>
      )}
    </main>
  );
}
