export type ServiceItem = {
  title: string;
  blurb: string;
  whatsappText: string;
};

export type TeamMember = {
  name: string;
  role: string;
  focus: string;
};

export type FaqItem = { question: string; answer: string };

export type DiffItem = { title: string; blurb: string };

export type SiteConfig = {
  brand: string;
  siteUrl: string;
  tagline: string;
  headline: string;
  seoDescription: string;
  openingSoon: boolean;
  openingSoonLabel: string;
  speciesLine: string;
  locationLine: string;
  neighborhood: string;
  city: string;
  state: string;
  address: string | null;
  instagramUrl: string;
  instagramHandle: string;
  whatsappUrl: string | null;
  whatsappDisplay: string;
  cnpj: string;
  legalName: string;
  differentials: DiffItem[];
  services: ServiceItem[];
  team: TeamMember[];
  faqs: FaqItem[];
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

export function whatsappLink(message: string, base = siteConfig.whatsappUrl): string | null {
  if (!base) return null;
  const url = new URL(assertAbsoluteHttpUrl(base));
  url.searchParams.set("text", message);
  return url.toString();
}

export const siteConfig: SiteConfig = {
  brand: "Mega Vet e Pet",
  siteUrl: "https://megavetpet.com.br",
  legalName: "Mega Vet e Pet BCJ LTDA",
  headline: "Clínica veterinária para cães e gatos em Guapimirim",
  tagline:
    "Atendimento clínico e cirúrgico com equipe especializada — em breve em Parada Modelo.",
  seoDescription:
    "Mega Vet e Pet: clínica veterinária em Parada Modelo, Guapimirim/RJ, para cães e gatos. Consultas, vacinação, cirurgia e anestesia. Em breve — fale no WhatsApp.",
  openingSoon: true,
  openingSoonLabel: "Em breve",
  speciesLine: "Cães e gatos",
  locationLine: "Parada Modelo · Guapimirim / RJ",
  neighborhood: "Parada Modelo",
  city: "Guapimirim",
  state: "RJ",
  address: null,
  instagramUrl: assertAbsoluteHttpUrl("https://www.instagram.com/megavetpet/"),
  instagramHandle: "@megavetpet",
  whatsappUrl: assertAbsoluteHttpUrl("https://wa.me/5521985115209"),
  whatsappDisplay: "(21) 98511-5209",
  cnpj: "69.810.240/0001-58",
  differentials: [
    {
      title: "Equipe com especialidades",
      blurb:
        "Três sócias veterinárias sob o mesmo teto — cirurgia, anestesia, clínica e gestão alinhadas no cuidado do pet e do tutor.",
    },
    {
      title: "Foco em cães e gatos",
      blurb:
        "Protocolos pensados para a rotina da família pet: prevenção, clínica e procedimentos com clareza.",
    },
    {
      title: "Comunicação direta",
      blurb:
        "WhatsApp e Instagram para tirar dúvidas e acompanhar a abertura — sem burocracia de formulário.",
    },
  ],
  services: [
    {
      title: "Consultas clínicas",
      blurb:
        "Avaliação, orientação e acompanhamento para sintomas, check-up e rotina preventiva.",
      whatsappText:
        "Olá! Quero saber mais sobre consultas clínicas na Mega Vet e Pet.",
    },
    {
      title: "Vacinação",
      blurb:
        "Atualização da carteira vacinal com orientação sobre o protocolo ideal para a idade do pet.",
      whatsappText: "Olá! Quero informações sobre vacinação na Mega Vet e Pet.",
    },
    {
      title: "Cirurgia",
      blurb:
        "Procedimentos cirúrgicos com planejamento, orientação pré e pós-operatória ao tutor.",
      whatsappText: "Olá! Quero saber sobre cirurgia veterinária na Mega Vet e Pet.",
    },
    {
      title: "Anestesia",
      blurb:
        "Suporte anestésico alinhado ao procedimento, com atenção à segurança do paciente.",
      whatsappText: "Olá! Quero informações sobre anestesia na Mega Vet e Pet.",
    },
    {
      title: "Check-up e prevenção",
      blurb:
        "Rotina de acompanhamento para pets filhotes, adultos e idosos.",
      whatsappText: "Olá! Quero agendar orientação de check-up na Mega Vet e Pet.",
    },
    {
      title: "Orientações ao tutor",
      blurb:
        "Explicação clara do que fazer em casa — alimentação, sinais de alerta e retorno.",
      whatsappText: "Olá! Preciso de orientação sobre o meu pet com a Mega Vet e Pet.",
    },
  ],
  team: [
    {
      name: "Carol",
      role: "Cirurgia e clínica",
      focus: "Condução clínica e procedimentos cirúrgicos com olhar atento ao pós-operatório.",
    },
    {
      name: "Blenda",
      role: "Anestesia e clínica",
      focus: "Segurança anestésica e suporte clínico em procedimentos e internações futuras.",
    },
    {
      name: "Julia",
      role: "Clínica, gestão e recepção",
      focus:
        "Médica veterinária formada, com olhar para a experiência do tutor, comunicação da clínica e organização do atendimento.",
    },
  ],
  faqs: [
    {
      question: "A clínica já está aberta?",
      answer:
        "Ainda não. Estamos em fase de implantação em Parada Modelo, Guapimirim. Acompanhe a abertura pelo Instagram e WhatsApp.",
    },
    {
      question: "Quais animais vocês atendem?",
      answer:
        "O foco inicial é atendimento a cães e gatos. Se tiver dúvida sobre outro pet, fale conosco no WhatsApp.",
    },
    {
      question: "Como faço para entrar na lista de interessados?",
      answer:
        "Chame no WhatsApp dizendo que quer ser avisado(a) da abertura. Respondemos por lá.",
    },
    {
      question: "Onde fica a Mega Vet e Pet?",
      answer:
        "Em Parada Modelo, Guapimirim / RJ. O endereço completo será publicado assim que a unidade estiver pronta para receber visitas.",
    },
    {
      question: "Posso falar com a equipe antes da abertura?",
      answer:
        "Sim. Use o WhatsApp ou o Instagram @megavetpet para dúvidas sobre serviços e abertura.",
    },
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
