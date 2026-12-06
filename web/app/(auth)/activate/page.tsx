import { Suspense } from "react";
import SetPasswordForm from "../set-password-form";

export default function ActivatePage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-sm flex-col justify-center gap-6 px-6">
      <h1 className="text-2xl font-semibold tracking-tight">Ativar conta</h1>
      <Suspense>
        <SetPasswordForm
          mode="activate"
          submitLabel="Ativar conta"
          doneMessage="Conta ativada. Entre com seu email e a senha que você definiu."
        />
      </Suspense>
    </main>
  );
}
