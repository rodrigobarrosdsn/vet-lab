import { Suspense } from "react";
import SetPasswordForm from "../set-password-form";

export default function ResetPasswordPage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-sm flex-col justify-center gap-6 px-6">
      <h1 className="text-2xl font-semibold tracking-tight">Redefinir senha</h1>
      <Suspense>
        <SetPasswordForm
          mode="reset"
          submitLabel="Redefinir senha"
          doneMessage="Senha alterada. Entre com a nova senha."
        />
      </Suspense>
    </main>
  );
}
