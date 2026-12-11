"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { useState } from "react";
import {
  DataTable,
  fieldLabelClass,
  pageTitleClass,
  selectClass,
  textLinkClass,
} from "@/app/components/shell/chrome";
import { Button } from "@/app/components/ui/button";
import { Input } from "@/app/components/ui/input";
import { AuthApi } from "@/app/service/endpoints/auth";
import {
  AgendaApi,
  AgendaSpan,
  AgendaView,
  ScheduleSet,
} from "@/app/service/endpoints/agenda";

function today(): string {
  const now = new Date();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${now.getFullYear()}-${month}-${day}`;
}

export default function AgendaPage() {
  const [span, setSpan] = useState<AgendaSpan>("day");
  const [on, setOn] = useState(today);
  const [scheduleSet, setScheduleSet] = useState<ScheduleSet>("upcoming");
  const [view, setView] = useState<AgendaView>("summary");
  const me = useQuery({ queryKey: ["me"], queryFn: AuthApi.me });
  const canManage = me.data?.scopes.includes("appointment:manage") ?? false;
  const agenda = useQuery({
    queryKey: ["agenda", span, on, scheduleSet, view],
    queryFn: () => AgendaApi.listAppointments({ span, on, set: scheduleSet, view }),
  });

  return (
    <main className="flex flex-col gap-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className={pageTitleClass}>Agenda</h1>
        <div className="flex flex-wrap gap-3 text-sm">
          {canManage && (
            <Link href="/agenda/new" className={textLinkClass}>
              Novo agendamento
            </Link>
          )}
          <Link href="/agenda/visit-types" className={textLinkClass}>
            Tipos de visita
          </Link>
          <Link href="/agenda/settings" className={textLinkClass}>
            Configurações
          </Link>
          <Link href="/agenda/scale" className={textLinkClass}>
            Escala
          </Link>
        </div>
      </div>

      <div className="flex flex-wrap gap-4">
        <label className="flex flex-col gap-1">
          <span className={fieldLabelClass}>Período</span>
          <select
            className={selectClass}
            value={span}
            onChange={(event) => setSpan(event.target.value as AgendaSpan)}
          >
            <option value="day">Dia</option>
            <option value="week">Semana</option>
            <option value="month">Mês</option>
          </select>
        </label>
        <label className="flex flex-col gap-1">
          <span className={fieldLabelClass}>Data</span>
          <Input type="date" value={on} onChange={(event) => setOn(event.target.value)} />
        </label>
        <label className="flex flex-col gap-1">
          <span className={fieldLabelClass}>Conjunto</span>
          <select
            className={selectClass}
            value={scheduleSet}
            onChange={(event) => setScheduleSet(event.target.value as ScheduleSet)}
          >
            <option value="upcoming">upcoming</option>
            <option value="done">done</option>
          </select>
        </label>
        <label className="flex flex-col gap-1">
          <span className={fieldLabelClass}>Visão</span>
          <select
            className={selectClass}
            value={view}
            onChange={(event) => setView(event.target.value as AgendaView)}
          >
            <option value="summary">summary</option>
            <option value="full">full</option>
          </select>
        </label>
      </div>

      {agenda.isPending && <p className="text-muted-foreground">Carregando...</p>}

      {agenda.isError && (
        <div className="flex flex-col gap-3">
          <p>Não foi possível carregar a agenda.</p>
          <Button type="button" variant="outline" onClick={() => agenda.refetch()}>
            Tentar de novo
          </Button>
        </div>
      )}

      {agenda.isSuccess && agenda.data.results.length === 0 && (
        <p>Nenhum agendamento neste período.</p>
      )}

      {agenda.isSuccess && agenda.data.results.length > 0 && (
        <DataTable label="Agenda">
          <thead>
            <tr>
              <th>Data</th>
              <th>Início</th>
              <th>Duração</th>
              <th>Conjunto</th>
              {view === "full" && <th>Telefone</th>}
              {view === "full" && <th>Raça</th>}
              {view === "full" && <th>Pacotes</th>}
            </tr>
          </thead>
          <tbody>
            {agenda.data.results.map((row) => (
              <tr key={row.id}>
                <td>
                  <Link href={`/agenda/${row.id}`} className={textLinkClass}>
                    {row.appointment_date}
                  </Link>
                </td>
                <td>{row.start_time}</td>
                <td>{row.duration_minutes}</td>
                <td>{row.schedule_set}</td>
                {view === "full" && <td>{row.client_phone}</td>}
                {view === "full" && <td>{row.animal_breed ?? "—"}</td>}
                {view === "full" && <td>{row.active_packages.length}</td>}
              </tr>
            ))}
          </tbody>
        </DataTable>
      )}
    </main>
  );
}
