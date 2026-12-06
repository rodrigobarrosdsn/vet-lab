"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import InputField from "@/app/components/form/input-field";
import {
  DataTable,
  fieldLabelClass,
  pageTitleClass,
  panelClass,
  StatusBadge,
  textLinkClass,
} from "@/app/components/shell/chrome";
import { Button } from "@/app/components/ui/button";
import { Form } from "@/app/components/ui/form";
import { Input } from "@/app/components/ui/input";
import { tutorSchema, TutorValues } from "@/app/schemas/tutors/tutor-schema";
import { AuthApi } from "@/app/service/endpoints/auth";
import { Tutor, TutorsApi } from "@/app/service/endpoints/tutors";

const emptyTutor = { name: "", phone: "" };

export default function TutorsPage() {
  const queryClient = useQueryClient();
  const [q, setQ] = useState("");
  const [editing, setEditing] = useState<Tutor | null>(null);
  const term = q.trim();
  const me = useQuery({ queryKey: ["me"], queryFn: AuthApi.me });
  const canManage = me.data?.scopes.includes("tutor:manage") ?? false;
  const tutors = useQuery({
    queryKey: ["tutors", term],
    queryFn: () => TutorsApi.list(term),
  });

  const form = useForm<TutorValues>({
    resolver: zodResolver(tutorSchema),
    defaultValues: emptyTutor,
  });
  const editForm = useForm<TutorValues>({
    resolver: zodResolver(tutorSchema),
    defaultValues: emptyTutor,
  });

  const refresh = () => queryClient.invalidateQueries({ queryKey: ["tutors"] });

  const create = useMutation({
    mutationFn: TutorsApi.create,
    onSuccess: () => {
      form.reset(emptyTutor);
      toast.success("Tutor cadastrado.");
      refresh();
    },
  });
  const update = useMutation({
    mutationFn: TutorsApi.update,
    onSuccess: () => {
      setEditing(null);
      toast.success("Tutor atualizado.");
      refresh();
    },
  });

  const startEdit = (tutor: Tutor) => {
    setEditing(tutor);
    editForm.reset({ name: tutor.name, phone: tutor.phone });
  };

  return (
    <main className="flex flex-col gap-8">
      <h1 className={pageTitleClass}>Tutores</h1>

      <div className="flex max-w-xl flex-col gap-1">
        <label htmlFor="tutor-search" className={fieldLabelClass}>
          Buscar por nome ou telefone
        </label>
        <Input
          id="tutor-search"
          value={q}
          onChange={(event) => setQ(event.target.value)}
          placeholder="Nome ou telefone"
          autoComplete="off"
        />
      </div>

      {canManage && (
        <Form {...form}>
          <form
            aria-label="Cadastrar tutor"
            className={panelClass}
            onSubmit={form.handleSubmit((values) => create.mutate(values))}
          >
            <h2 className="font-semibold">Novo tutor</h2>
            <InputField control={form.control} name="name" label="Nome" />
            <InputField control={form.control} name="phone" label="Telefone" />
            <Button type="submit" disabled={create.isPending}>
              Cadastrar
            </Button>
          </form>
        </Form>
      )}

      {canManage && editing && (
        <Form {...editForm}>
          <form
            aria-label="Editar tutor"
            className={panelClass}
            onSubmit={editForm.handleSubmit((values) =>
              update.mutate({ id: editing.id, ...values }),
            )}
          >
            <h2 className="font-semibold">Editar {editing.name}</h2>
            <InputField control={editForm.control} name="name" label="Nome" />
            <InputField control={editForm.control} name="phone" label="Telefone" />
            <div className="flex gap-2">
              <Button type="submit" disabled={update.isPending}>
                Salvar
              </Button>
              <Button type="button" variant="outline" onClick={() => setEditing(null)}>
                Cancelar
              </Button>
            </div>
          </form>
        </Form>
      )}

      {tutors.isPending && <p className="text-muted-foreground">Carregando...</p>}

      {tutors.isError && (
        <div className="flex flex-col gap-3">
          <p>Não foi possível carregar os tutores.</p>
          <Button type="button" variant="outline" onClick={() => tutors.refetch()}>
            Tentar de novo
          </Button>
        </div>
      )}

      {tutors.isSuccess && tutors.data.length === 0 && (
        <p>Nenhum tutor encontrado.</p>
      )}

      {tutors.isSuccess && tutors.data.length > 0 && (
        <DataTable label="Tutores">
          <thead>
            <tr>
              <th>Nome</th>
              <th>Telefone</th>
              <th>Situação</th>
              {canManage && <th>Ações</th>}
            </tr>
          </thead>
          <tbody>
            {tutors.data.map((tutor) => (
              <tr key={tutor.id} className="align-top">
                <td className="font-medium">
                  <Link href={`/tutors/${tutor.id}`} className={textLinkClass}>
                    {tutor.name}
                  </Link>
                </td>
                <td>{tutor.phone}</td>
                <td>
                  <StatusBadge active={tutor.is_active} />
                </td>
                {canManage && (
                  <td>
                    <Button size="sm" variant="outline" onClick={() => startEdit(tutor)}>
                      Editar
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
