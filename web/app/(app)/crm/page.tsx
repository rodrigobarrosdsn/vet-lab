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
import { CrmApi } from "@/app/service/endpoints/crm";

export default function CrmPage() {
  const labels = useQuery({ queryKey: ["crm-labels"], queryFn: CrmApi.labels });
  const origins = useQuery({ queryKey: ["crm-origins"], queryFn: CrmApi.listOrigins });
  const [lifecycle, setLifecycle] = useState("");
  const [originId, setOriginId] = useState("");
  const selected = lifecycle || labels.data?.[0] || "";
  const clients = useQuery({
    queryKey: ["crm-clients", selected, originId],
    queryFn: () =>
      CrmApi.listClients(selected, originId === "" ? undefined : Number(originId)),
    enabled: selected !== "",
  });

  return (
    <main className="flex flex-col gap-8">
      <div className="flex items-center justify-between gap-3">
        <h1 className={pageTitleClass}>CRM</h1>
        <Link href="/crm/origins" className={textLinkClass}>
          Origens
        </Link>
      </div>

      <div className="flex flex-wrap gap-4">
        <label className="flex flex-col gap-1">
          <span className={fieldLabelClass}>Ciclo</span>
          <select
            className={selectClass}
            value={selected}
            onChange={(event) => setLifecycle(event.target.value)}
          >
            {labels.data?.map((label) => (
              <option key={label} value={label}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label className="flex flex-col gap-1">
          <span className={fieldLabelClass}>Origem</span>
          <select
            className={selectClass}
            value={originId}
            onChange={(event) => setOriginId(event.target.value)}
          >
            <option value="">Todas</option>
            {origins.data?.map((origin) => (
              <option key={origin.id} value={origin.id}>
                {origin.name}
              </option>
            ))}
          </select>
        </label>
      </div>

      {clients.isPending && <p className="text-muted-foreground">Carregando...</p>}

      {clients.isSuccess && clients.data.results.length === 0 && (
        <p>Nenhum cliente neste filtro.</p>
      )}

      {clients.isSuccess && clients.data.results.length > 0 && (
        <DataTable label="Clientes">
          <thead>
            <tr>
              <th>Nome</th>
              <th>Telefone</th>
              <th>Origem</th>
              <th>archived</th>
            </tr>
          </thead>
          <tbody>
            {clients.data.results.map((row) => (
              <tr key={row.id}>
                <td>{row.name}</td>
                <td>{row.phone}</td>
                <td>{row.origin_name ?? "—"}</td>
                <td>{row.is_archived ? "true" : "false"}</td>
              </tr>
            ))}
          </tbody>
        </DataTable>
      )}
    </main>
  );
}
