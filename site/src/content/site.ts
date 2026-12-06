export type ServiceItem = { title: string; blurb: string };
export type TeamMember = { name: string; role: string };

export type SiteConfig = {
  brand: string;
  tagline: string;
  openingSoon: boolean;
  openingSoonLabel: string;
  instagramUrl: string;
  whatsappUrl: string | null;
  address: string | null;
  city: string;
  cnpj: string;
  services: ServiceItem[];
  team: TeamMember[];
};

export function assertAbsoluteHttpUrl(value: string): string {
  let parsed: URL;
  try {
    parsed = new URL(value);
  } catch {
    throw new Error(`Invalid URL: ${value}`);
  }
  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") {
    throw new Error(`URL must be http(s): ${value}`);
  }
  return value;
}

export const siteConfig: SiteConfig = {
  brand: "Mega Vet e Pet",
  tagline: "Cuidado veterinário com excelência em Guapimirim.",
  openingSoon: true,
  openingSoonLabel: "Em breve",
  instagramUrl: assertAbsoluteHttpUrl("https://www.instagram.com/megavetpet/"),
  whatsappUrl: assertAbsoluteHttpUrl("https://wa.me/5521985115209"),
  address: null,
  city: "Guapimirim",
  cnpj: "69.810.240/0001-58",
  services: [
    {
      title: "Consultas clínicas",
      blurb: "Atendimento clínico para cães e gatos com foco em prevenção e diagnóstico.",
    },
    {
      title: "Cirurgia e anestesia",
      blurb: "Equipe com experiência em procedimentos cirúrgicos e suporte anestésico.",
    },
    {
      title: "Acompanhamento e orientação",
      blurb: "Orientação aos tutores antes e depois do atendimento — placeholders até Carol validar o texto final.",
    },
  ],
  team: [
    { name: "Carol", role: "Cirurgia e clínica" },
    { name: "Blenda", role: "Anestesia e clínica" },
    { name: "Julia", role: "Gestão, marketing e recepção" },
  ],
};

export type ContactCta = { label: string; href: string };

export function contactCtas(
  config: Pick<SiteConfig, "instagramUrl" | "whatsappUrl"> = siteConfig,
): ContactCta[] {
  const ctas: ContactCta[] = [
    { label: "Instagram", href: assertAbsoluteHttpUrl(config.instagramUrl) },
  ];
  if (config.whatsappUrl) {
    ctas.push({
      label: "WhatsApp",
      href: assertAbsoluteHttpUrl(config.whatsappUrl),
    });
  }
  return ctas;
}
