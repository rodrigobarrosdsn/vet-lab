import { z } from "zod";
import { SchemaMessageTypes } from "@/app/utils/schema-message";

export const groupSchema = z.object({
  name: z
    .string()
    .trim()
    .min(1, SchemaMessageTypes.REQUIRED_FIELD)
    .max(100, SchemaMessageTypes.MAX_CARACTERS(100)),
  permission_ids: z.array(z.number()).min(1, "Escolha pelo menos uma permissão."),
});

export type GroupValues = z.infer<typeof groupSchema>;
