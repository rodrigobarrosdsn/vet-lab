"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import InputField from "@/app/components/form/input-field";
import PasswordField from "@/app/components/form/password-field";
import { AuthFrame } from "@/app/components/shell/auth-frame";
import { textLinkClass } from "@/app/components/shell/chrome";
import { Button } from "@/app/components/ui/button";
import { Form } from "@/app/components/ui/form";
import {
  loginSchema,
  LoginValues,
  mfaCodeSchema,
  MfaCodeValues,
} from "@/app/schemas/auth/login-schema";
import { AuthApi, SessionResult } from "@/app/service/endpoints/auth";

const HOME = "/staff";

export default function LoginPage() {
  const router = useRouter();
  const queryClient = useQueryClient();
  const [mfaToken, setMfaToken] = useState<string | null>(null);

  const loginForm = useForm<LoginValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: { tenant_slug: "megavet", email: "", password: "" },
  });
  const mfaForm = useForm<MfaCodeValues>({
    resolver: zodResolver(mfaCodeSchema),
    defaultValues: { code: "" },
  });

  const onSession = (result: SessionResult) => {
    if (result.mfa_required && result.mfa_token) {
      setMfaToken(result.mfa_token);
      return;
    }
    // Queries do not refetch on mount, so a new sign-in must drop the previous user's scopes.
    queryClient.clear();
    router.push(HOME);
  };

  const login = useMutation({ mutationFn: AuthApi.login, onSuccess: onSession });
  const mfa = useMutation({ mutationFn: AuthApi.mfa, onSuccess: onSession });

  return (
    <AuthFrame title="Entrar no vet-lab">
      {mfaToken === null ? (
        <Form {...loginForm}>
          <form
            method="post"
            className="flex flex-col gap-4"
            onSubmit={loginForm.handleSubmit((values) => login.mutate(values))}
          >
            <InputField
              control={loginForm.control}
              name="tenant_slug"
              label="Clínica"
              placeholder="megavet"
            />
            <InputField
              control={loginForm.control}
              name="email"
              label="Email"
              type="email"
              autoComplete="username"
            />
            <PasswordField name="password" label="Senha" />
            <Button type="submit" className="h-10 w-full rounded-full text-base" disabled={login.isPending}>
              Entrar
            </Button>
            <Link href="/forgot-password" className={`${textLinkClass} block text-center`}>
              Esqueci minha senha
            </Link>
          </form>
        </Form>
      ) : (
        <Form {...mfaForm}>
          <form
            method="post"
            className="flex flex-col gap-4"
            onSubmit={mfaForm.handleSubmit(({ code }) =>
              mfa.mutate({ mfa_token: mfaToken, code }),
            )}
          >
            <p className="text-muted-foreground text-sm">
              Digite o código do aplicativo autenticador ou um código de recuperação.
            </p>
            <InputField
              control={mfaForm.control}
              name="code"
              label="Código MFA"
              autoComplete="one-time-code"
            />
            <Button type="submit" className="h-10 w-full rounded-full text-base" disabled={mfa.isPending}>
              Confirmar
            </Button>
          </form>
        </Form>
      )}
    </AuthFrame>
  );
}
