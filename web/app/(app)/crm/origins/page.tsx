"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { isAxiosError } from "axios";
import Link from "next/link";
import { useState } from "react";
import {
  DataTable,
  fieldLabelClass,
  pageTitleClass,
  panelClass,
  textLinkClass,
} from "@/app/components/shell/chrome";
import { Button } from "@/app/components/ui/button";
import { Input } from "@/app/components/ui/input";
import { errorMessage } from "@/app/service/endpoints/api";
import { AuthApi } from "@/app/service/endpoints/auth";
import { CrmApi, Origin } from "@/app/service/endpoints/crm";

export default function OriginsPage() {
  const queryClient = useQueryClient();
  const [name, setName] = useState("");
  const [editing, setEditing] = useState<Origin | null>(null);
  const [editName, setEditName] = useState("");
  const [apiError, setApiError] = useState<string | null>(null);
  const me = useQuery({ queryKey: ["me"], queryFn: AuthApi.me });
  const canManage = me.data?.scopes.includes("crm:manage") ?? false;
  const origins = useQuery({ queryKey: ["crm-origins"], queryFn: CrmApi.listOrigins });
  const refresh = () => queryClient.invalidateQueries({ queryKey: ["crm-origins"] });
  const showError = (caught: unknown) => {
    setApiError(isAxiosError(caught) ? errorMessage(caught) : "Não foi possível salvar.");
  };
  const create = useMutation({
    mutationFn: () => CrmApi.createOrigin(name),
    onSuccess: () => {
      setName("");
      setApiError(null);
      refresh();
    },
    onError: showError,
  });
  const rename = useMutation({
    mutationFn: () => CrmApi.renameOrigin(editing?.id ?? 0, editName),
    onSuccess: () => {
      setEditing(null);
      setApiError(null);
      refresh();
    },
    onError: showError,
  });
  const remove = useMutation({
    mutationFn: CrmApi.deleteOrigin,
    onSuccess: () => {
      setApiError(null);
      refresh();
    },
    onError: showError,
  });

  return (
    <main className="flex flex-col gap-8">
      <div className="flex items-center justify-between gap-3">
        <h1 className={pageTitleClass}>Origens</h1>
        <Link href="/crm" className={textLinkClass}>
          Voltar
        </Link>
      </div>

      {canManage && (
        <form
          className={panelClass}
          onSubmit={(event) => {
            event.preventDefault();
            create.mutate();
          }}
        >
          <label className="flex flex-col gap-1">
            <span className={fieldLabelClass}>Nome</span>
            <Input value={name} onChange={(event) => setName(event.target.value)} />
          </label>
          <Button type="submit" disabled={create.isPending}>
            Salvar
          </Button>
        </form>
      )}

      {canManage && editing && (
        <form
          className={panelClass}
          onSubmit={(event) => {
            event.preventDefault();
            rename.mutate();
          }}
        >
          <label className="flex flex-col gap-1">
            <span className={fieldLabelClass}>Novo nome</span>
            <Input value={editName} onChange={(event) => setEditName(event.target.value)} />
          </label>
          <div className="flex gap-2">
            <Button type="submit" disabled={rename.isPending}>
              Renomear
            </Button>
            <Button type="button" variant="outline" onClick={() => setEditing(null)}>
              Cancelar
            </Button>
          </div>
        </form>
      )}

      {apiError && <p>{apiError}</p>}

      {origins.isPending && <p className="text-muted-foreground">Carregando...</p>}
      {origins.isSuccess && (
        <DataTable label="Origens">
          <thead>
            <tr>
              <th>Nome</th>
              {canManage && <th>Ações</th>}
            </tr>
          </thead>
          <tbody>
            {origins.data.map((origin) => (
              <tr key={origin.id}>
                <td>{origin.name}</td>
                {canManage && (
                  <td className="flex gap-2">
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => {
                        setEditing(origin);
                        setEditName(origin.name);
                      }}
                    >
                      Renomear
                    </Button>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => remove.mutate(origin.id)}
                    >
                      Excluir
                    </Button>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </DataTable>
      )}
    </main>
  );
}
