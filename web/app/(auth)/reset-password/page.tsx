import { Suspense } from "react";
import { AuthFrame } from "@/app/components/shell/auth-frame";
import SetPasswordForm from "../set-password-form";

export default function ResetPasswordPage() {
  return (
    <AuthFrame title="Redefinir senha">
      <Suspense>
        <SetPasswordForm
          mode="reset"
          submitLabel="Redefinir senha"
          doneMessage="Senha alterada. Entre com a nova senha."
        />
      </Suspense>
    </AuthFrame>
  );
}
