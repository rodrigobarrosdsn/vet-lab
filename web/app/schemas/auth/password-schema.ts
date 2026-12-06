import { z } from "zod";
import { SchemaMessageTypes } from "@/app/utils/schema-message";

export const forgotPasswordSchema = z.object({
  tenant_slug: z.string().trim().min(1, SchemaMessageTypes.REQUIRED_FIELD),
  email: z.email(SchemaMessageTypes.INVALID_EMAIL),
});

export type ForgotPasswordValues = z.infer<typeof forgotPasswordSchema>;

export const setPasswordSchema = z
  .object({
    new_password: z.string().min(8, "A senha deve ter pelo menos 8 caracteres."),
    confirm_password: z.string(),
  })
  .refine((values) => values.new_password === values.confirm_password, {
    message: "As senhas não conferem.",
    path: ["confirm_password"],
  });

export type SetPasswordValues = z.infer<typeof setPasswordSchema>;
