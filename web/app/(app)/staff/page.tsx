"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Controller, useForm } from "react-hook-form";
import { toast } from "sonner";
import InputField from "@/app/components/form/input-field";
import { Button } from "@/app/components/ui/button";
import { Form } from "@/app/components/ui/form";
import { staffSchema, StaffValues } from "@/app/schemas/staff/staff-schema";
import { AuthApi } from "@/app/service/endpoints/auth";
import { Group, GroupsApi } from "@/app/service/endpoints/groups";
import { Staff, StaffApi } from "@/app/service/endpoints/staff";

const selectClass = "h-9 rounded-md border bg-transparent px-2 text-sm";

function GroupSelect({
  groups,
  value,
  onChange,
  label,
}: {
  groups: Group[];
  value: number | undefined;
  onChange: (id: number) => void;
  label: string;
}) {
  return (
    <select
      aria-label={label}
      className={selectClass}
      value={value ?? ""}
      onChange={(e) => onChange(Number(e.target.value))}
    >
      <option value="" disabled>
        Escolha um grupo
      </option>
      {groups.map((group) => (
        <option key={group.id} value={group.id}>
          {group.name}
        </option>
      ))}
    </select>
  );
}

export default function StaffPage() {
  const queryClient = useQueryClient();
  const me = useQuery({ queryKey: ["me"], queryFn: AuthApi.me });
  const canManage = me.data?.scopes.includes("staff:manage") ?? false;
  const staff = useQuery({ queryKey: ["staff"], queryFn: StaffApi.list });
  const groups = useQuery({ queryKey: ["groups"], queryFn: GroupsApi.list });

  const form = useForm<StaffValues>({
    resolver: zodResolver(staffSchema),
    defaultValues: { email: "", name: "" },
  });

  const refresh = () => queryClient.invalidateQueries({ queryKey: ["staff"] });
  const onDone = (message: string) => () => {
    toast.success(message);
    refresh();
  };

  const create = useMutation({
    mutationFn: StaffApi.create,
    onSuccess: (created) => {
      form.reset({ email: "", name: "" });
      onDone(`Convite de ativação enviado para ${created.email}.`)();
    },
  });
  const changeGroup = useMutation({
    mutationFn: StaffApi.changeGroup,
    onSuccess: onDone("Grupo atualizado."),
  });
  const resend = useMutation({
    mutationFn: StaffApi.resendActivation,
    onSuccess: onDone("Novo link de ativação enviado."),
  });
  const clearMfa = useMutation({
    mutationFn: StaffApi.clearMfa,
    onSuccess: onDone("MFA removido."),
  });
  const deactivate = useMutation({
    mutationFn: StaffApi.deactivate,
    onSuccess: onDone("Acesso desativado."),
  });
  const activate = useMutation({
    mutationFn: StaffApi.activate,
    onSuccess: onDone("Acesso reativado."),
  });

  const rowActions = (member: Staff) => (
    <div className="flex flex-wrap gap-2">
      <GroupSelect
        label={`Grupo de ${member.name}`}
        groups={groups.data ?? []}
        value={member.group.id}
        onChange={(group_id) => changeGroup.mutate({ id: member.id, group_id })}
      />
      {!member.is_active && (
        <Button size="sm" variant="outline" onClick={() => resend.mutate(member.id)}>
          Reenviar ativação
        </Button>
      )}
      {member.mfa_enabled && (
        <Button size="sm" variant="outline" onClick={() => clearMfa.mutate(member.id)}>
          Limpar MFA
        </Button>
      )}
      {member.is_active ? (
        <Button size="sm" variant="destructive" onClick={() => deactivate.mutate(member.id)}>
          Desativar
        </Button>
      ) : (
        <Button size="sm" variant="outline" onClick={() => activate.mutate(member.id)}>
          Reativar
        </Button>
      )}
    </div>
  );

  return (
    <main className="flex flex-col gap-8">
      <h1 className="text-2xl font-semibold tracking-tight">Equipe</h1>

      {canManage && (
        <Form {...form}>
          <form
            aria-label="Convidar pessoa"
            className="flex flex-col gap-4 rounded-md border p-4"
            onSubmit={form.handleSubmit((values) => create.mutate(values))}
          >
            <h2 className="font-semibold">Convidar pessoa</h2>
            <p className="text-muted-foreground text-sm">
              A pessoa recebe um email para definir a própria senha.
            </p>
            <InputField control={form.control} name="email" label="Email" type="email" />
            <InputField control={form.control} name="name" label="Nome" />
            <Controller
              control={form.control}
              name="group_id"
              render={({ field, fieldState }) => (
                <div className="flex flex-col gap-1">
                  <span className="font-bold">Grupo</span>
                  <GroupSelect
                    label="Grupo"
                    groups={groups.data ?? []}
                    value={field.value}
                    onChange={field.onChange}
                  />
                  {fieldState.error && (
                    <p className="text-destructive text-sm">{fieldState.error.message}</p>
                  )}
                </div>
              )}
            />
            <Button type="submit" disabled={create.isPending}>
              Enviar convite
            </Button>
          </form>
        </Form>
      )}

      <table className="w-full text-left text-sm">
        <thead>
          <tr className="border-b">
            <th className="py-2">Nome</th>
            <th>Email</th>
            <th>Situação</th>
            <th>MFA</th>
            {canManage ? <th>Ações</th> : <th>Grupo</th>}
          </tr>
        </thead>
        <tbody>
          {staff.data?.map((member) => (
            <tr key={member.id} className="border-b align-top">
              <td className="py-2 font-medium">{member.name}</td>
              <td className="py-2">{member.email}</td>
              <td className="py-2">{member.is_active ? "Ativo" : "Inativo"}</td>
              <td className="py-2">{member.mfa_enabled ? "Sim" : "Não"}</td>
              <td className="py-2">{canManage ? rowActions(member) : member.group.name}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}
