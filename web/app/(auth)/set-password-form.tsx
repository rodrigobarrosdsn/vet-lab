"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation } from "@tanstack/react-query";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useForm } from "react-hook-form";
import PasswordField from "@/app/components/form/password-field";
import { textLinkClass } from "@/app/components/shell/chrome";
import { Button } from "@/app/components/ui/button";
import { Form } from "@/app/components/ui/form";
import {
  setPasswordSchema,
  SetPasswordValues,
} from "@/app/schemas/auth/password-schema";
import { AuthApi } from "@/app/service/endpoints/auth";

type Props = {
  mode: "reset" | "activate";
  submitLabel: string;
  doneMessage: string;
};

// Reset and activation both post the link's ?token= with the new password.
export default function SetPasswordForm({ mode, submitLabel, doneMessage }: Props) {
  const token = useSearchParams().get("token") ?? "";
  const form = useForm<SetPasswordValues>({
    resolver: zodResolver(setPasswordSchema),
    defaultValues: { new_password: "", confirm_password: "" },
  });
  const mutation = useMutation({
    mutationFn: mode === "reset" ? AuthApi.resetPassword : AuthApi.activate,
  });

  if (!token) {
    return <p role="alert">Link inválido: o token está faltando.</p>;
  }
  if (mutation.isSuccess) {
    return (
      <p role="status">
        {doneMessage}{" "}
        <Link href="/login" className={textLinkClass}>
          Entrar
        </Link>
      </p>
    );
  }
  return (
    <Form {...form}>
      <form
        className="flex flex-col gap-4"
        onSubmit={form.handleSubmit(({ new_password }) =>
          mutation.mutate({ token, new_password }),
        )}
      >
        <PasswordField name="new_password" label="Nova senha" />
        <PasswordField name="confirm_password" label="Confirme a senha" />
        <Button type="submit" className="h-10 w-full rounded-full text-base" disabled={mutation.isPending}>
          {submitLabel}
        </Button>
      </form>
    </Form>
  );
}
