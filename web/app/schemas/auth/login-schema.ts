import { z } from "zod";
import { SchemaMessageTypes } from "@/app/utils/schema-message";

export const loginSchema = z.object({
  tenant_slug: z.string().trim().min(1, SchemaMessageTypes.REQUIRED_FIELD),
  email: z.string().trim().min(1, SchemaMessageTypes.REQUIRED_FIELD),
  password: z.string().min(1, SchemaMessageTypes.REQUIRED_FIELD),
});

export type LoginValues = z.infer<typeof loginSchema>;

export const mfaCodeSchema = z.object({
  code: z.string().trim().min(6, "Informe o código de 6 dígitos ou um código de recuperação."),
});

export type MfaCodeValues = z.infer<typeof mfaCodeSchema>;
