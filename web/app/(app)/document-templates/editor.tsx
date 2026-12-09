"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { useRef } from "react";
import { Controller, useForm, useWatch } from "react-hook-form";
import { toast } from "sonner";
import InputField from "@/app/components/form/input-field";
import { fieldLabelClass, pageTitleClass, selectClass } from "@/app/components/shell/chrome";
import { Button } from "@/app/components/ui/button";
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/app/components/ui/form";
import { Textarea } from "@/app/components/ui/textarea";
import {
  documentTemplateSchema,
  DocumentTemplateValues,
} from "@/app/schemas/document-templates/document-template-schema";
import { AuthApi } from "@/app/service/endpoints/auth";
import {
  DocumentTemplate,
  DocumentTemplatesApi,
  FooterLayout,
  HeaderLayout,
  IdentificationLayout,
} from "@/app/service/endpoints/document-templates";

const HEADER_OPTIONS: { value: HeaderLayout; label: string }[] = [
  { value: "logo_left", label: "Logo à esquerda, clínica à direita" },
  { value: "logo_narrow", label: "Logo estreito (20%) e clínica (80%)" },
  { value: "logo_only", label: "Somente logo" },
  { value: "none", label: "Sem cabeçalho" },
];

const IDENTIFICATION_OPTIONS: { value: IdentificationLayout; label: string }[] = [
  { value: "standard", label: "Padrão" },
  { value: "with_contact", label: "Padrão com contato" },
  { value: "none", label: "Sem identificação" },
];

const FOOTER_OPTIONS: { value: FooterLayout; label: string }[] = [
  { value: "meta", label: "Impresso em, por e página" },
  { value: "none", label: "Sem rodapé" },
];

const MERGE_FIELDS: { id: string; label: string; fields: [string, string][] }[] = [
  {
    id: "animal",
    label: "Animal",
    fields: [
      ["nome", "Nome"],
      ["ficha", "Ficha"],
      ["sexo", "Sexo"],
      ["esterilizacao", "Esterilização"],
      ["idade", "Idade"],
      ["nascimento", "Nascimento"],
      ["aniversario", "Aniversário"],
      ["microchip", "Microchip"],
      ["pelagem", "Pelagem"],
      ["especie", "Espécie"],
      ["raca", "Raça"],
      ["peso", "Peso"],
    ],
  },
  {
    id: "responsavel",
    label: "Responsável",
    fields: [
      ["nome", "Nome"],
      ["primeiro_nome", "Primeiro nome"],
      ["ficha", "Ficha"],
      ["endereco", "Endereço"],
      ["cidade", "Cidade"],
      ["estado", "Estado"],
      ["cep", "CEP"],
      ["rg", "RG"],
      ["cpf", "CPF"],
      ["telefone", "Telefone"],
      ["email", "E-mail"],
    ],
  },
  {
    id: "clinica",
    label: "Clínica",
    fields: [
      ["nome", "Nome"],
      ["razao_social", "Razão social"],
      ["cnpj", "CNPJ"],
      ["endereco", "Endereço"],
      ["cidade", "Cidade"],
      ["estado", "Estado"],
      ["email", "E-mail"],
      ["site", "Site"],
      ["telefone", "Telefone"],
      ["responsavel", "Responsável"],
      ["horario", "Horário"],
    ],
  },
  {
    id: "geral",
    label: "Geral",
    fields: [
      ["data", "Data"],
      ["data_extenso", "Data por extenso"],
      ["ano", "Ano"],
    ],
  },
  {
    id: "usuario",
    label: "Usuário",
    fields: [
      ["nome", "Nome"],
      ["tratamento", "Tratamento"],
      ["celular", "Celular"],
      ["crmv", "CRMV"],
      ["mapa", "MAPA"],
      ["cargo", "Cargo"],
      ["assinatura", "Assinatura"],
      ["numeracao", "Numeração"],
    ],
  },
];

const STANDARD_LABELS = [
  "Animal",
  "Peso",
  "Espécie",
  "Sexo",
  "Raça",
  "Idade",
  "Pelagem",
  "Microchip",
  "Tutor",
  "CPF",
];

const CONTACT_LABELS = ["RG", "E-mail", "Telefone"];

const emptyValues: DocumentTemplateValues = {
  name: "",
  kind: "documento",
  shared: null,
  controlled: null,
  header_layout: "logo_left",
  identification_layout: "standard",
  body: "",
  footer_layout: "meta",
  status: "ativo",
};

function valuesFrom(template: DocumentTemplate): DocumentTemplateValues {
  return {
    name: template.name,
    kind: template.kind,
    shared: template.shared,
    controlled: template.controlled,
    header_layout: template.header_layout,
    identification_layout: template.identification_layout,
    body: template.body,
    footer_layout: template.footer_layout,
    status: template.status,
  };
}

function ChoiceSelect<T extends string>({
  label,
  value,
  onChange,
  options,
}: {
  label: string;
  value: T;
  onChange: (value: T) => void;
  options: { value: T; label: string }[];
}) {
  return (
    <label className="flex flex-col gap-1">
      <span className={fieldLabelClass}>{label}</span>
      <select
        aria-label={label}
        className={`${selectClass} w-full`}
        value={value}
        onChange={(event) => onChange(event.target.value as T)}
      >
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </label>
  );
}

function YesNoSelect({
  label,
  value,
  onChange,
  error,
}: {
  label: string;
  value: boolean | null;
  onChange: (value: boolean | null) => void;
  error?: string;
}) {
  return (
    <label className="flex flex-col gap-1">
      <span className={fieldLabelClass}>{label}</span>
      <select
        aria-label={label}
        className={`${selectClass} w-full`}
        value={value === null ? "" : value ? "sim" : "nao"}
        onChange={(event) => {
          const next = event.target.value;
          onChange(next === "" ? null : next === "sim");
        }}
      >
        <option value="">Escolha</option>
        <option value="sim">Sim</option>
        <option value="nao">Não</option>
      </select>
      {error && <p className="text-sm text-destructive">{error}</p>}
    </label>
  );
}

function LogoMark({ label }: { label: string }) {
  return (
    <div
      aria-label={label}
      className="grid h-16 place-items-center rounded border border-dashed text-xs text-muted-foreground"
    >
      Logo
    </div>
  );
}

function ClinicBlock() {
  return (
    <div aria-label="Dados da clínica" className="text-sm leading-6">
      <p>Nome —</p>
      <p>Razão social —</p>
      <p>Endereço —</p>
      <p>Telefone —</p>
    </div>
  );
}

function HeaderPreview({ layout }: { layout: HeaderLayout }) {
  if (layout === "none") return null;
  if (layout === "logo_only") {
    return (
      <div aria-label="Cabeçalho" className="w-24">
        <LogoMark label="Somente logo" />
      </div>
    );
  }
  if (layout === "logo_narrow") {
    return (
      <div aria-label="Cabeçalho" className="flex gap-4">
        <div className="w-1/5">
          <LogoMark label="Logo estreito" />
        </div>
        <div className="w-4/5">
          <ClinicBlock />
        </div>
      </div>
    );
  }
  return (
    <div aria-label="Cabeçalho" className="flex gap-4">
      <div className="w-36 shrink-0">
        <LogoMark label="Logo à esquerda" />
      </div>
      <div className="flex-1 text-right">
        <ClinicBlock />
      </div>
    </div>
  );
}

function IdentificationPreview({ layout }: { layout: IdentificationLayout }) {
  if (layout === "none") return null;
  const labels =
    layout === "with_contact"
      ? [...STANDARD_LABELS, ...CONTACT_LABELS]
      : STANDARD_LABELS;
  return (
    <div
      aria-label="Identificação"
      className="grid grid-cols-2 gap-x-4 gap-y-1 text-sm sm:grid-cols-4"
    >
      {labels.map((label) => (
        <p key={label}>
          <span className="text-muted-foreground">{label}</span> —
        </p>
      ))}
      <p className="col-span-full">
        <span className="text-muted-foreground">Endereço</span> —
      </p>
    </div>
  );
}

function FooterPreview({ layout }: { layout: FooterLayout }) {
  if (layout !== "meta") return null;
  return (
    <p aria-label="Rodapé" className="border-t pt-3 text-xs text-muted-foreground">
      Impresso em — · Por — · Página —
    </p>
  );
}

function TemplatePreview({ values }: { values: Partial<DocumentTemplateValues> }) {
  const header = values.header_layout ?? emptyValues.header_layout;
  const identification = values.identification_layout ?? emptyValues.identification_layout;
  const body = values.body ?? "";
  const footer = values.footer_layout ?? emptyValues.footer_layout;
  return (
    <div className="flex flex-col gap-3 xl:sticky xl:top-6">
      <h2 className="font-semibold">Pré-visualização</h2>
      <article
        aria-label="Pré-visualização do modelo"
        data-header={header}
        data-identification={identification}
        data-footer={footer}
        className="flex min-h-80 flex-col gap-4 rounded-md border bg-card p-6"
      >
        <HeaderPreview layout={header} />
        <IdentificationPreview layout={identification} />
        <div
          aria-label="Corpo"
          className="min-h-24 flex-1 border-t pt-4 text-sm whitespace-pre-wrap"
        >
          {body}
        </div>
        <FooterPreview layout={footer} />
      </article>
    </div>
  );
}

export function DocumentTemplateEditor({ initial }: { initial?: DocumentTemplate }) {
  const router = useRouter();
  const queryClient = useQueryClient();
  const bodyRef = useRef<HTMLTextAreaElement | null>(null);
  const caret = useRef<{ start: number; end: number } | null>(null);
  const form = useForm<DocumentTemplateValues>({
    resolver: zodResolver(documentTemplateSchema),
    defaultValues: initial ? valuesFrom(initial) : emptyValues,
  });
  const me = useQuery({ queryKey: ["me"], queryFn: AuthApi.me });
  const canManage = me.data?.scopes.includes("document:manage") ?? false;
  const kind = useWatch({ control: form.control, name: "kind" });
  const preview = useWatch({ control: form.control });

  const save = useMutation({
    mutationFn: (values: DocumentTemplateValues) => {
      const payload =
        values.kind === "documento"
          ? { ...values, shared: null, controlled: null }
          : values;
      return initial
        ? DocumentTemplatesApi.update({ id: initial.id, ...payload })
        : DocumentTemplatesApi.create(payload);
    },
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["document-templates"] });
      toast.success("Modelo salvo.");
      router.push("/document-templates");
    },
  });

  const remember = (node: HTMLTextAreaElement) => {
    caret.current = {
      start: node.selectionStart ?? 0,
      end: node.selectionEnd ?? 0,
    };
  };

  const insertPlaceholder = (token: string) => {
    const current = form.getValues("body");
    const saved = caret.current ?? { start: current.length, end: current.length };
    const next = `${current.slice(0, saved.start)}${token}${current.slice(saved.end)}`;
    const pos = saved.start + token.length;
    caret.current = { start: pos, end: pos };
    form.setValue("body", next, { shouldDirty: true });
    requestAnimationFrame(() => {
      const node = bodyRef.current;
      if (!node) return;
      node.focus();
      node.setSelectionRange(pos, pos);
    });
  };

  if (me.isSuccess && !canManage) {
    return (
      <main className="flex flex-col gap-4">
        <h1 className={pageTitleClass}>{initial ? "Editar modelo" : "Novo modelo"}</h1>
        <p>Você não tem permissão para gerenciar modelos.</p>
      </main>
    );
  }

  return (
    <main className="flex flex-col gap-6">
      <h1 className={pageTitleClass}>{initial ? "Editar modelo" : "Novo modelo"}</h1>
      <div className="grid items-start gap-8 xl:grid-cols-2">
        <Form {...form}>
          <form
            aria-label="Modelo de documento"
            className="flex flex-col gap-4 rounded-md border bg-card p-5"
            onSubmit={form.handleSubmit((values) => save.mutate(values))}
          >
            <InputField control={form.control} name="name" label="Nome" />
            <Controller
              control={form.control}
              name="kind"
              render={({ field }) => (
                <ChoiceSelect
                  label="Tipo"
                  value={field.value}
                  options={[
                    { value: "documento", label: "Documento" },
                    { value: "receita", label: "Receita" },
                  ]}
                  onChange={(value) => {
                    field.onChange(value);
                    if (value === "documento") {
                      form.setValue("shared", null);
                      form.setValue("controlled", null);
                    }
                  }}
                />
              )}
            />
            {kind === "receita" && (
              <div className="grid gap-4 sm:grid-cols-2">
                <Controller
                  control={form.control}
                  name="shared"
                  render={({ field, fieldState }) => (
                    <YesNoSelect
                      label="Compartilhada"
                      value={field.value}
                      onChange={field.onChange}
                      error={fieldState.error?.message}
                    />
                  )}
                />
                <Controller
                  control={form.control}
                  name="controlled"
                  render={({ field, fieldState }) => (
                    <YesNoSelect
                      label="Receita controlada"
                      value={field.value}
                      onChange={field.onChange}
                      error={fieldState.error?.message}
                    />
                  )}
                />
              </div>
            )}
            <Controller
              control={form.control}
              name="header_layout"
              render={({ field }) => (
                <ChoiceSelect
                  label="Cabeçalho"
                  value={field.value}
                  options={HEADER_OPTIONS}
                  onChange={field.onChange}
                />
              )}
            />
            <Controller
              control={form.control}
              name="identification_layout"
              render={({ field }) => (
                <ChoiceSelect
                  label="Identificação"
                  value={field.value}
                  options={IDENTIFICATION_OPTIONS}
                  onChange={field.onChange}
                />
              )}
            />
            <FormField
              control={form.control}
              name="body"
              render={({ field }) => (
                <FormItem className="flex flex-col">
                  <FormLabel className="font-normal text-muted-foreground">Corpo</FormLabel>
                  <FormControl>
                    <Textarea
                      {...field}
                      rows={8}
                      className="min-h-40"
                      ref={(node) => {
                        bodyRef.current = node;
                        field.ref(node);
                      }}
                      onBlur={(event) => {
                        remember(event.currentTarget);
                        field.onBlur();
                      }}
                      onClick={(event) => remember(event.currentTarget)}
                      onKeyUp={(event) => remember(event.currentTarget)}
                      onSelect={(event) => remember(event.currentTarget)}
                    />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
            <div className="flex flex-col gap-3">
              <span className={fieldLabelClass}>Campos para inserir</span>
              {MERGE_FIELDS.map((group) => (
                <div key={group.id} className="flex flex-col gap-2">
                  <p className="text-sm font-semibold">{group.label}</p>
                  <div className="flex flex-wrap gap-2">
                    {group.fields.map(([key, label]) => (
                      <Button
                        key={key}
                        type="button"
                        size="sm"
                        variant="outline"
                        aria-label={`${group.label}: ${label}`}
                        onClick={() => insertPlaceholder(`{{${group.id}.${key}}}`)}
                      >
                        {label}
                      </Button>
                    ))}
                  </div>
                </div>
              ))}
            </div>
            <Controller
              control={form.control}
              name="footer_layout"
              render={({ field }) => (
                <ChoiceSelect
                  label="Rodapé"
                  value={field.value}
                  options={FOOTER_OPTIONS}
                  onChange={field.onChange}
                />
              )}
            />
            <Controller
              control={form.control}
              name="status"
              render={({ field }) => (
                <ChoiceSelect
                  label="Situação"
                  value={field.value}
                  options={[
                    { value: "ativo", label: "Ativo" },
                    { value: "inativo", label: "Inativo" },
                  ]}
                  onChange={field.onChange}
                />
              )}
            />
            <div className="flex gap-2">
              <Button type="submit" disabled={save.isPending}>
                Salvar
              </Button>
              <Button
                type="button"
                variant="outline"
                onClick={() => router.push("/document-templates")}
              >
                Cancelar
              </Button>
            </div>
          </form>
        </Form>
        <TemplatePreview values={preview} />
      </div>
    </main>
  );
}
