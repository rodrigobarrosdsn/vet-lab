"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { DataTable, pageTitleClass, StatusBadge } from "@/app/components/shell/chrome";
import { Button } from "@/app/components/ui/button";
import { AuthApi } from "@/app/service/endpoints/auth";
import {
  DocumentKind,
  DocumentTemplatesApi,
} from "@/app/service/endpoints/document-templates";

function kindLabel(kind: DocumentKind) {
  return kind === "receita" ? "Receita" : "Documento";
}

export default function DocumentTemplatesPage() {
  const me = useQuery({ queryKey: ["me"], queryFn: AuthApi.me });
  const canManage = me.data?.scopes.includes("document:manage") ?? false;
  const templates = useQuery({
    queryKey: ["document-templates"],
    queryFn: DocumentTemplatesApi.list,
    enabled: canManage,
  });

  if (me.isSuccess && !canManage) {
    return (
      <main className="flex flex-col gap-4">
        <h1 className={pageTitleClass}>Modelos de documento</h1>
        <p>Você não tem permissão para gerenciar modelos.</p>
      </main>
    );
  }

  return (
    <main className="flex flex-col gap-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className={pageTitleClass}>Modelos de documento</h1>
        {canManage && (
          <Button asChild>
            <Link href="/document-templates/new">Novo modelo</Link>
          </Button>
        )}
      </div>

      {templates.isPending && <p className="text-muted-foreground">Carregando...</p>}

      {templates.isError && (
        <div className="flex flex-col gap-3">
          <p>Não foi possível carregar os modelos.</p>
          <Button type="button" variant="outline" onClick={() => templates.refetch()}>
            Tentar de novo
          </Button>
        </div>
      )}

      {templates.isSuccess && templates.data.length === 0 && (
        <p>Nenhum modelo de documento cadastrado.</p>
      )}

      {templates.isSuccess && templates.data.length > 0 && (
        <DataTable label="Modelos de documento">
          <thead>
            <tr>
              <th>Nome</th>
              <th>Tipo</th>
              <th>Situação</th>
              <th>Ações</th>
            </tr>
          </thead>
          <tbody>
            {templates.data.map((template) => (
              <tr key={template.id}>
                <td className="font-medium">{template.name}</td>
                <td>{kindLabel(template.kind)}</td>
                <td>
                  <StatusBadge active={template.status === "ativo"} />
                </td>
                <td>
                  <Button asChild size="sm" variant="outline">
                    <Link href={`/document-templates/${template.id}`}>Editar</Link>
                  </Button>
                </td>
              </tr>
            ))}
          </tbody>
        </DataTable>
      )}
    </main>
  );
}
