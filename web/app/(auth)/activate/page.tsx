import { Suspense } from "react";
import { AuthFrame } from "@/app/components/shell/auth-frame";
import SetPasswordForm from "../set-password-form";

export default function ActivatePage() {
  return (
    <AuthFrame title="Ativar conta">
      <Suspense>
        <SetPasswordForm
          mode="activate"
          submitLabel="Ativar conta"
          doneMessage="Conta ativada. Entre com seu email e a senha que você definiu."
        />
      </Suspense>
    </AuthFrame>
  );
}
