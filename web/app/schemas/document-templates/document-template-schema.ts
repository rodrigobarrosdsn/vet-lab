import { z } from "zod";
import { SchemaMessageTypes } from "@/app/utils/schema-message";

export const documentTemplateSchema = z
  .object({
    name: z
      .string()
      .trim()
      .min(1, SchemaMessageTypes.REQUIRED_FIELD)
      .max(200, SchemaMessageTypes.MAX_CARACTERS(200)),
    kind: z.enum(["documento", "receita"]),
    shared: z.boolean().nullable(),
    controlled: z.boolean().nullable(),
    header_layout: z.enum(["logo_left", "logo_narrow", "logo_only", "none"]),
    identification_layout: z.enum(["standard", "with_contact", "none"]),
    body: z.string(),
    footer_layout: z.enum(["meta", "none"]),
    status: z.enum(["ativo", "inativo"]),
  })
  .superRefine((value, ctx) => {
    if (value.kind !== "receita") return;
    if (value.shared === null) {
      ctx.addIssue({
        code: "custom",
        path: ["shared"],
        message: SchemaMessageTypes.REQUIRED_FIELD,
      });
    }
    if (value.controlled === null) {
      ctx.addIssue({
        code: "custom",
        path: ["controlled"],
        message: SchemaMessageTypes.REQUIRED_FIELD,
      });
    }
  });

export type DocumentTemplateValues = z.infer<typeof documentTemplateSchema>;
