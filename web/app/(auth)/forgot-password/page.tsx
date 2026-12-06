"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation } from "@tanstack/react-query";
import Link from "next/link";
import { useForm } from "react-hook-form";
import InputField from "@/app/components/form/input-field";
import { Button } from "@/app/components/ui/button";
import { Form } from "@/app/components/ui/form";
import {
  forgotPasswordSchema,
  ForgotPasswordValues,
} from "@/app/schemas/auth/password-schema";
import { AuthApi } from "@/app/service/endpoints/auth";

export default function ForgotPasswordPage() {
  const form = useForm<ForgotPasswordValues>({
    resolver: zodResolver(forgotPasswordSchema),
    defaultValues: { tenant_slug: "megavet", email: "" },
  });
  const forgot = useMutation({ mutationFn: AuthApi.forgotPassword });

  return (
    <main className="mx-auto flex min-h-screen max-w-sm flex-col justify-center gap-6 px-6">
      <h1 className="text-2xl font-semibold tracking-tight">Esqueci minha senha</h1>
      {forgot.isSuccess ? (
        <p role="status">
          Se a conta existir, enviamos um link para redefinir a senha. Confira seu
          email.
        </p>
      ) : (
        <Form {...form}>
          <form
            className="flex flex-col gap-4"
            onSubmit={form.handleSubmit((values) => forgot.mutate(values))}
          >
            <InputField control={form.control} name="tenant_slug" label="Clínica" />
            <InputField
              control={form.control}
              name="email"
              label="Email"
              type="email"
              autoComplete="username"
            />
            <Button type="submit" disabled={forgot.isPending}>
              Enviar link
            </Button>
          </form>
        </Form>
      )}
      <Link href="/login" className="text-sm underline">
        Voltar para o login
      </Link>
    </main>
  );
}
