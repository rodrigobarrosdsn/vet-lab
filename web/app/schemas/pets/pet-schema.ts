import { z } from "zod";
import { SchemaMessageTypes } from "@/app/utils/schema-message";

export const petSpecies = ["dog", "cat", "other"] as const;

export const petSchema = z.object({
  name: z
    .string()
    .trim()
    .min(1, SchemaMessageTypes.REQUIRED_FIELD)
    .max(200, SchemaMessageTypes.MAX_CARACTERS(200)),
  species: z.enum(petSpecies, SchemaMessageTypes.REQUIRED_FIELD),
});

export type PetValues = z.infer<typeof petSchema>;
