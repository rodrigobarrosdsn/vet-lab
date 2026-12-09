"use client";

import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { pageTitleClass } from "@/app/components/shell/chrome";
import { Button } from "@/app/components/ui/button";
import { AuthApi } from "@/app/service/endpoints/auth";
import { DocumentTemplatesApi } from "@/app/service/endpoints/document-templates";
import { DocumentTemplateEditor } from "../editor";

export default function EditDocumentTemplatePage() {
  const params = useParams<{ id: string }>();
  const id = Number(params.id);
  const me = useQuery({ queryKey: ["me"], queryFn: AuthApi.me });
  const canManage = me.data?.scopes.includes("document:manage") ?? false;
  const template = useQuery({
    queryKey: ["document-templates", id],
    queryFn: () => DocumentTemplatesApi.get(id),
    enabled: canManage && Number.isInteger(id),
  });

  if (!Number.isInteger(id)) {
    return (
      <main className="flex flex-col gap-4">
        <h1 className={pageTitleClass}>Editar modelo</h1>
        <p>Modelo não encontrado.</p>
      </main>
    );
  }

  if (me.isSuccess && !canManage) {
    return (
      <main className="flex flex-col gap-4">
        <h1 className={pageTitleClass}>Editar modelo</h1>
        <p>Você não tem permissão para gerenciar modelos.</p>
      </main>
    );
  }

  if (template.isPending) {
    return <p className="text-muted-foreground">Carregando...</p>;
  }

  if (template.isError) {
    return (
      <main className="flex flex-col gap-3">
        <h1 className={pageTitleClass}>Editar modelo</h1>
        <p>Não foi possível carregar o modelo.</p>
        <Button type="button" variant="outline" onClick={() => template.refetch()}>
          Tentar de novo
        </Button>
      </main>
    );
  }

  return <DocumentTemplateEditor key={template.data.id} initial={template.data} />;
}
