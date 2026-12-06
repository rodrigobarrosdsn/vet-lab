"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import InputField from "@/app/components/form/input-field";
import { pageTitleClass } from "@/app/components/shell/chrome";
import { Button } from "@/app/components/ui/button";
import { Form } from "@/app/components/ui/form";
import { mfaCodeSchema, MfaCodeValues } from "@/app/schemas/auth/login-schema";
import { AuthApi } from "@/app/service/endpoints/auth";
import { MfaApi } from "@/app/service/endpoints/mfa";

function CodeForm({
  label,
  submitLabel,
  pending,
  onCode,
}: {
  label: string;
  submitLabel: string;
  pending: boolean;
  onCode: (code: string) => void;
}) {
  const form = useForm<MfaCodeValues>({
    resolver: zodResolver(mfaCodeSchema),
    defaultValues: { code: "" },
  });
  return (
    <Form {...form}>
      <form
        className="flex max-w-xs flex-col gap-4"
        onSubmit={form.handleSubmit(({ code }) => onCode(code))}
      >
        <InputField
          control={form.control}
          name="code"
          label={label}
          autoComplete="one-time-code"
        />
        <Button type="submit" className="w-fit rounded-full px-6" disabled={pending}>
          {submitLabel}
        </Button>
      </form>
    </Form>
  );
}

export default function MfaSettingsPage() {
  const queryClient = useQueryClient();
  const me = useQuery({ queryKey: ["me"], queryFn: AuthApi.me });
  const refreshMe = () => queryClient.invalidateQueries({ queryKey: ["me"] });

  const setup = useMutation({ mutationFn: MfaApi.setup });
  const confirm = useMutation({ mutationFn: MfaApi.confirm, onSuccess: refreshMe });
  const disable = useMutation({
    mutationFn: MfaApi.disable,
    onSuccess: () => {
      setup.reset();
      confirm.reset();
      refreshMe();
    },
  });

  if (confirm.isSuccess) {
    return (
      <main className="flex flex-col gap-4">
        <h1 className={pageTitleClass}>MFA ativado</h1>
        <p>
          Guarde estes códigos de recuperação. Cada um funciona uma vez e eles não
          serão mostrados de novo.
        </p>
        <ul aria-label="Códigos de recuperação" className="grid max-w-sm grid-cols-2 gap-2 rounded-md border bg-card p-4 font-mono">
          {confirm.data.map((code) => (
            <li key={code}>{code}</li>
          ))}
        </ul>
      </main>
    );
  }

  return (
    <main className="flex flex-col gap-6">
      <h1 className={pageTitleClass}>Autenticação em dois fatores</h1>

      {me.data?.mfa_enabled ? (
        <>
          <p>O MFA está ativo na sua conta.</p>
          <CodeForm
            label="Código atual do autenticador"
            submitLabel="Desativar MFA"
            pending={disable.isPending}
            onCode={(code) => disable.mutate(code)}
          />
        </>
      ) : setup.isSuccess ? (
        <>
          <p>
            Adicione a conta no aplicativo autenticador (Google Authenticator, Authy,
            1Password...) com a chave abaixo, depois digite o código gerado.
          </p>
          <p>
            Chave: <code className="font-mono">{setup.data.secret}</code>
          </p>
          <p className="text-sm break-all">
            <a href={setup.data.otpauth_uri} className="underline">
              {setup.data.otpauth_uri}
            </a>
          </p>
          <CodeForm
            label="Código do autenticador"
            submitLabel="Confirmar"
            pending={confirm.isPending}
            onCode={(code) => confirm.mutate(code)}
          />
        </>
      ) : (
        <>
          <p>O MFA está desativado. Com ele, a senha sozinha não abre sua conta.</p>
          <Button className="w-fit rounded-full px-6" disabled={setup.isPending} onClick={() => setup.mutate()}>
            Ativar MFA
          </Button>
        </>
      )}
    </main>
  );
}
