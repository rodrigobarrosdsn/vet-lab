"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { isAxiosError } from "axios";
import Link from "next/link";
import { useState } from "react";
import { useFieldArray, useForm } from "react-hook-form";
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
import { errorMessage } from "@/app/service/endpoints/api";
import { AgendaApi } from "@/app/service/endpoints/agenda";
import { AuthApi } from "@/app/service/endpoints/auth";
import { StaffApi } from "@/app/service/endpoints/staff";
import { SchemaMessageTypes } from "@/app/utils/schema-message";

const settingsSchema = z.object({
  description: z.string().trim().min(1, SchemaMessageTypes.REQUIRED_FIELD),
  recurring_block: z.string(),
  interval: z.string(),
  days: z.array(
    z.object({
      day_label: z.string().trim().min(1, SchemaMessageTypes.REQUIRED_FIELD),
      start_time: z.string().min(1, SchemaMessageTypes.REQUIRED_FIELD),
      end_time: z.string().min(1, SchemaMessageTypes.REQUIRED_FIELD),
    }),
  ),
  user_ids: z.array(z.number()),
});

type SettingsValues = z.infer<typeof settingsSchema>;

const EMPTY: SettingsValues = {
  description: "",
  recurring_block: "",
  interval: "",
  days: [],
  user_ids: [],
};

export default function AgendaSettingsPage() {
  const queryClient = useQueryClient();
  const [apiError, setApiError] = useState<string | null>(null);
  const me = useQuery({ queryKey: ["me"], queryFn: AuthApi.me });
  const canManage = me.data?.scopes.includes("appointment:manage") ?? false;
  const settings = useQuery({ queryKey: ["agenda-settings"], queryFn: AgendaApi.listSettings });
  const staff = useQuery({
    queryKey: ["staff"],
    queryFn: StaffApi.list,
    enabled: canManage,
    retry: false,
  });
  const form = useForm<SettingsValues>({
    resolver: zodResolver(settingsSchema),
    defaultValues: EMPTY,
  });
  const days = useFieldArray({ control: form.control, name: "days" });
  const save = useMutation({
    mutationFn: AgendaApi.createSetting,
    onSuccess: () => {
      setApiError(null);
      form.reset(EMPTY);
      queryClient.invalidateQueries({ queryKey: ["agenda-settings"] });
    },
    onError: (caught) => {
      setApiError(isAxiosError(caught) ? errorMessage(caught) : "Não foi possível salvar.");
    },
  });

  return (
    <main className="flex flex-col gap-8">
      <div className="flex items-center justify-between gap-3">
        <h1 className={pageTitleClass}>Configurações da agenda</h1>
        <Link href="/agenda" className={textLinkClass}>
          Voltar
        </Link>
      </div>

      {canManage && (
        <Form {...form}>
          <form
            aria-label="Configurações da agenda"
            className={`${panelClass} max-w-3xl`}
            onSubmit={form.handleSubmit((values) =>
              save.mutate({
                description: values.description,
                recurring_block: values.recurring_block.trim() || null,
                interval: values.interval.trim() || null,
                days: values.days,
                user_ids: values.user_ids,
              }),
            )}
          >
            <InputField control={form.control} name="description" label="Descrição" />
            <InputField control={form.control} name="recurring_block" label="Bloco recorrente" />
            <InputField control={form.control} name="interval" label="Intervalo" />
            <div className="flex flex-col gap-3">
              <span className={fieldLabelClass}>Dias</span>
              {days.fields.map((day, index) => (
                <div key={day.id} className="grid gap-2 sm:grid-cols-3">
                  <InputField
                    control={form.control}
                    name={`days.${index}.day_label`}
                    label="Dia"
                  />
                  <InputField
                    control={form.control}
                    name={`days.${index}.start_time`}
                    label="Início"
                    type="time"
                  />
                  <InputField
                    control={form.control}
                    name={`days.${index}.end_time`}
                    label="Fim"
                    type="time"
                  />
                </div>
              ))}
              <Button
                type="button"
                variant="outline"
                onClick={() => days.append({ day_label: "", start_time: "", end_time: "" })}
              >
                Adicionar dia
              </Button>
            </div>
            <FormField
              control={form.control}
              name="user_ids"
              render={({ field }) => (
                <FormItem>
                  <FormLabel className={fieldLabelClass}>Usuários</FormLabel>
                  <FormControl>
                    <div className="flex flex-col gap-1">
                      {staff.data?.map((person) => (
                        <label key={person.id} className="flex items-center gap-2 text-sm">
                          <input
                            type="checkbox"
                            className="accent-primary"
                            checked={field.value.includes(person.id)}
                            onChange={(event) =>
                              field.onChange(
                                event.target.checked
                                  ? [...field.value, person.id]
                                  : field.value.filter((id) => id !== person.id),
                              )
                            }
                          />
                          {person.name}
                        </label>
                      ))}
                    </div>
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
            {apiError && <p>{apiError}</p>}
            <Button type="submit" disabled={save.isPending}>
              Salvar
            </Button>
          </form>
        </Form>
      )}

      {settings.isPending && <p className="text-muted-foreground">Carregando...</p>}
      {settings.isSuccess && settings.data.length > 0 && (
        <DataTable label="Configurações da agenda">
          <thead>
            <tr>
              <th>Descrição</th>
              <th>Bloco recorrente</th>
              <th>Intervalo</th>
            </tr>
          </thead>
          <tbody>
            {settings.data.map((row) => (
              <tr key={row.id}>
                <td>{row.description}</td>
                <td>{row.recurring_block ?? "—"}</td>
                <td>{row.interval ?? "—"}</td>
              </tr>
            ))}
          </tbody>
        </DataTable>
      )}
    </main>
  );
}
