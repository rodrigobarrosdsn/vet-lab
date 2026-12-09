import { bff } from "./api";
import { Page } from "./groups";

export type DocumentKind = "documento" | "receita";
export type HeaderLayout = "logo_left" | "logo_narrow" | "logo_only" | "none";
export type IdentificationLayout = "standard" | "with_contact" | "none";
export type FooterLayout = "meta" | "none";
export type DocumentStatus = "ativo" | "inativo";

export type DocumentTemplate = {
  id: number;
  name: string;
  kind: DocumentKind;
  shared: boolean | null;
  controlled: boolean | null;
  header_layout: HeaderLayout;
  identification_layout: IdentificationLayout;
  body: string;
  footer_layout: FooterLayout;
  status: DocumentStatus;
  created_at: string;
};

export type DocumentTemplateInput = {
  name: string;
  kind: DocumentKind;
  shared: boolean | null;
  controlled: boolean | null;
  header_layout: HeaderLayout;
  identification_layout: IdentificationLayout;
  body: string;
  footer_layout: FooterLayout;
  status: DocumentStatus;
};

export const DocumentTemplatesApi = {
  list: async () => {
    const { data } = await bff.get<Page<DocumentTemplate>>("/v1/document-templates", {
      params: { limit: 100 },
    });
    return data.results;
  },
  get: async (id: number) => {
    const { data } = await bff.get<DocumentTemplate>(`/v1/document-templates/${id}`);
    return data;
  },
  create: async (body: DocumentTemplateInput) => {
    const { data } = await bff.post<DocumentTemplate>("/v1/document-templates", body);
    return data;
  },
  update: async ({ id, ...body }: DocumentTemplateInput & { id: number }) => {
    const { data } = await bff.patch<DocumentTemplate>(
      `/v1/document-templates/${id}`,
      body,
    );
    return data;
  },
};
