import { z } from "zod";
import { SchemaMessageTypes } from "@/app/utils/schema-message";

export const staffSchema = z.object({
  email: z.email(SchemaMessageTypes.INVALID_EMAIL),
  name: z
    .string()
    .trim()
    .min(1, SchemaMessageTypes.REQUIRED_FIELD)
    .max(200, SchemaMessageTypes.MAX_CARACTERS(200)),
  group_id: z.number(SchemaMessageTypes.REQUIRED_FIELD).int().positive(),
});

export type StaffValues = z.infer<typeof staffSchema>;
