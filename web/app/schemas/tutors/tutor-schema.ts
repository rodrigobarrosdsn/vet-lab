import { z } from "zod";
import { SchemaMessageTypes } from "@/app/utils/schema-message";

export const tutorSchema = z.object({
  name: z
    .string()
    .trim()
    .min(1, SchemaMessageTypes.REQUIRED_FIELD)
    .max(200, SchemaMessageTypes.MAX_CARACTERS(200)),
  phone: z.string().trim().min(1, SchemaMessageTypes.REQUIRED_FIELD),
});

export type TutorValues = z.infer<typeof tutorSchema>;
