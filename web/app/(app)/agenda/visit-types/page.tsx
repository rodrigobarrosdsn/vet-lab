"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { z } from "zod";
import InputField from "@/app/components/form/input-field";
import {
  DataTable,
  fieldLabelClass,
  pageTitleClass,
  panelClass,
  textLinkClass,
} from "@/app/components/shell/chrome";
import { Button } from "@/app/components/ui/button";
import { Form, FormControl, FormField, FormItem, FormLabel, FormMessage } from "@/app/components/ui/form";
import { SchemaMessageTypes } from "@/app/utils/schema-message";
import { AgendaApi, VisitArea } from "@/app/service/endpoints/agenda";
import { AuthApi } from "@/app/service/endpoints/auth";

const AREAS: VisitArea[] = ["Bath and groom", "Clinic", "Pet shop"];

const visitTypeSchema = z.object({
  name: z.string().trim().min(1, SchemaMessageTypes.REQUIRED_FIELD),
  agenda_flow: z.string(),
  attendance_model: z.string(),
  areas: z.array(z.enum(AREAS)),
  statuses: z.string(),
});

type VisitTypeValues = z.infer<typeof visitTypeSchema>;

const EMPTY: VisitTypeValues = {
  name: "",
  agenda_flow: "",
  attendance_model: "",
  areas: [],
  statuses: "",
};

export default function VisitTypesPage() {
  const queryClient = useQueryClient();
  const me = useQuery({ queryKey: ["me"], queryFn: AuthApi.me });
  const canManage = me.data?.scopes.includes("appointment:manage") ?? false;
  const visitTypes = useQuery({ queryKey: ["visit-types"], queryFn: AgendaApi.listVisitTypes });
  const form = useForm<VisitTypeValues>({
    resolver: zodResolver(visitTypeSchema),
    defaultValues: EMPTY,
  });
  const create = useMutation({
    mutationFn: AgendaApi.createVisitType,
    onSuccess: () => {
      form.reset(EMPTY);
      queryClient.invalidateQueries({ queryKey: ["visit-types"] });
    },
  });

  return (
    <main className="flex flex-col gap-8">
      <div className="flex items-center justify-between gap-3">
        <h1 className={pageTitleClass}>Tipos de visita</h1>
        <Link href="/agenda" className={textLinkClass}>
          Voltar
        </Link>
      </div>

      {canManage && (
        <Form {...form}>
          <form
            aria-label="Novo tipo de visita"
            className={`${panelClass} max-w-3xl`}
            onSubmit={form.handleSubmit((values) =>
              create.mutate({
                name: values.name,
                agenda_flow: values.agenda_flow.trim() || null,
                attendance_model: values.attendance_model.trim() || null,
                areas: values.areas,
                statuses: values.statuses
                  .split("\n")
                  .map((label) => label.trim())
                  .filter((label) => label.length > 0),
              }),
            )}
          >
            <h2 className="font-semibold">Novo tipo</h2>
            <InputField control={form.control} name="name" label="Nome" />
            <InputField control={form.control} name="agenda_flow" label="Fluxo da agenda" />
            <InputField
              control={form.control}
              name="attendance_model"
              label="Modelo de atendimento"
            />
            <FormField
              control={form.control}
              name="areas"
              render={({ field }) => (
                <FormItem>
                  <FormLabel className={fieldLabelClass}>Áreas</FormLabel>
                  <FormControl>
                    <div className="flex flex-col gap-1">
                      {AREAS.map((area) => (
                        <label key={area} className="flex items-center gap-2 text-sm">
                          <input
                            type="checkbox"
                            className="accent-primary"
                            checked={field.value.includes(area)}
                            onChange={(event) =>
                              field.onChange(
                                event.target.checked
                                  ? [...field.value, area]
                                  : field.value.filter((item) => item !== area),
                              )
                            }
                          />
                          {area}
                        </label>
                      ))}
                    </div>
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="statuses"
              render={({ field }) => (
                <FormItem>
                  <FormLabel className={fieldLabelClass}>Status (um por linha)</FormLabel>
                  <FormControl>
                    <textarea
                      className="min-h-24 rounded-md border border-input bg-card px-2 py-2 text-sm"
                      value={field.value}
                      onChange={field.onChange}
                    />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
            <Button type="submit" disabled={create.isPending}>
              Salvar
            </Button>
          </form>
        </Form>
      )}

      {visitTypes.isPending && <p className="text-muted-foreground">Carregando...</p>}
      {visitTypes.isSuccess && visitTypes.data.length === 0 && <p>Nenhum tipo de visita.</p>}
      {visitTypes.isSuccess && visitTypes.data.length > 0 && (
        <DataTable label="Tipos de visita">
          <thead>
            <tr>
              <th>Nome</th>
              <th>Fluxo</th>
              <th>Modelo</th>
              <th>Áreas</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {visitTypes.data.map((item) => (
              <tr key={item.id}>
                <td>{item.name}</td>
                <td>{item.agenda_flow ?? "—"}</td>
                <td>{item.attendance_model ?? "—"}</td>
                <td>{item.areas.join(", ") || "—"}</td>
                <td>{item.statuses.join(", ") || "—"}</td>
              </tr>
            ))}
          </tbody>
        </DataTable>
      )}
    </main>
  );
}
