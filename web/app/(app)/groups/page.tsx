"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { Controller, useForm } from "react-hook-form";
import InputField from "@/app/components/form/input-field";
import { Button } from "@/app/components/ui/button";
import { Form } from "@/app/components/ui/form";
import { groupSchema, GroupValues } from "@/app/schemas/groups/group-schema";
import { AuthApi } from "@/app/service/endpoints/auth";
import { Group, GroupsApi, PermissionsApi } from "@/app/service/endpoints/groups";

const EMPTY: GroupValues = { name: "", permission_ids: [] };

export default function GroupsPage() {
  const queryClient = useQueryClient();
  const me = useQuery({ queryKey: ["me"], queryFn: AuthApi.me });
  const canManage = me.data?.scopes.includes("role:manage") ?? false;
  const groups = useQuery({ queryKey: ["groups"], queryFn: GroupsApi.list });
  const permissions = useQuery({
    queryKey: ["permissions"],
    queryFn: PermissionsApi.list,
    enabled: canManage,
  });
  const [editing, setEditing] = useState<Group | null>(null);

  const form = useForm<GroupValues>({
    resolver: zodResolver(groupSchema),
    defaultValues: EMPTY,
  });

  const done = () => {
    setEditing(null);
    form.reset(EMPTY);
    queryClient.invalidateQueries({ queryKey: ["groups"] });
  };
  const save = useMutation({
    mutationFn: (values: GroupValues) =>
      editing ? GroupsApi.update({ id: editing.id, ...values }) : GroupsApi.create(values),
    onSuccess: done,
  });
  const remove = useMutation({ mutationFn: GroupsApi.remove, onSuccess: done });

  const startEdit = (group: Group) => {
    setEditing(group);
    form.reset({
      name: group.name,
      permission_ids: group.permissions.map((p) => p.id),
    });
  };

  return (
    <main className="flex flex-col gap-8">
      <h1 className="text-2xl font-semibold tracking-tight">Grupos</h1>

      {canManage && (
        <Form {...form}>
          <form
            aria-label={editing ? "Editar grupo" : "Novo grupo"}
            className="flex flex-col gap-4 rounded-md border p-4"
            onSubmit={form.handleSubmit((values) => save.mutate(values))}
          >
            <h2 className="font-semibold">
              {editing ? `Editar grupo ${editing.name}` : "Novo grupo"}
            </h2>
            <InputField control={form.control} name="name" label="Nome" />
            <Controller
              control={form.control}
              name="permission_ids"
              render={({ field, fieldState }) => (
                <fieldset className="flex flex-col gap-2">
                  <legend className="font-bold">Permissões</legend>
                  <div className="grid grid-cols-2 gap-1 sm:grid-cols-3">
                    {permissions.data?.map((permission) => (
                      <label key={permission.id} className="flex items-center gap-2 text-sm">
                        <input
                          type="checkbox"
                          checked={field.value.includes(permission.id)}
                          onChange={(e) =>
                            field.onChange(
                              e.target.checked
                                ? [...field.value, permission.id]
                                : field.value.filter((id) => id !== permission.id),
                            )
                          }
                        />
                        <span title={permission.description}>{permission.name}</span>
                      </label>
                    ))}
                  </div>
                  {fieldState.error && (
                    <p className="text-destructive text-sm">{fieldState.error.message}</p>
                  )}
                </fieldset>
              )}
            />
            <div className="flex gap-2">
              <Button type="submit" disabled={save.isPending}>
                {editing ? "Salvar" : "Criar grupo"}
              </Button>
              {editing && (
                <Button type="button" variant="outline" onClick={done}>
                  Cancelar
                </Button>
              )}
            </div>
          </form>
        </Form>
      )}

      <table className="w-full text-left text-sm">
        <thead>
          <tr className="border-b">
            <th className="py-2">Nome</th>
            <th>Permissões</th>
            {canManage && <th />}
          </tr>
        </thead>
        <tbody>
          {groups.data?.map((group) => (
            <tr key={group.id} className="border-b align-top">
              <td className="py-2 font-medium">{group.name}</td>
              <td className="py-2">{group.permissions.map((p) => p.name).join(", ")}</td>
              {canManage && (
                <td className="flex gap-2 py-2">
                  <Button size="sm" variant="outline" onClick={() => startEdit(group)}>
                    Editar
                  </Button>
                  <Button
                    size="sm"
                    variant="destructive"
                    onClick={() => remove.mutate(group.id)}
                  >
                    Excluir
                  </Button>
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}
