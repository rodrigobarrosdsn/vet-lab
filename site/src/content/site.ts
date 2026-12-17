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

export type OpeningHours = {
  /** Human label, e.g. "Segunda a sexta". */
  label: string;
  /** schema.org day names, e.g. ["Monday", "Tuesday"]. */
  days: string[];
  opens: string;
  closes: string;
};

export type GeoPoint = { latitude: number; longitude: number };

export type SiteConfig = {
  brand: string;
  siteUrl: string;
  tagline: string;
  headline: string;
  seoDescription: string;
  openedOn: string;
  speciesLine: string;
  locationLine: string;
  neighborhood: string;
  city: string;
  state: string;
  streetAddress: string;
  postalCode: string;
  geo: GeoPoint;
  openingHours: OpeningHours[];
  telephone: string;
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
    "Consultas, vacinas, exames e cirurgias, com consultórios separados para cães e gatos e centro cirúrgico próprio.",
  seoDescription:
    "Clínica veterinária em Parada Modelo, Guapimirim/RJ. Consultas, vacinas, exames e cirurgias para cães e gatos. Agende pelo WhatsApp (21) 98511-5209.",
  openedOn: "2026-12-14",
  speciesLine: "Cães e gatos",
  locationLine: "Parada Modelo · Guapimirim / RJ",
  neighborhood: "Parada Modelo",
  city: "Guapimirim",
  state: "RJ",
  streetAddress: "Rua Olímpio Pereira, 181 — casa 1",
  postalCode: "25943-563",
  geo: { latitude: -22.5472724, longitude: -42.9837569 },
  openingHours: [
    {
      label: "Segunda a sexta",
      days: ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
      opens: "08:00",
      closes: "18:00",
    },
    { label: "Sábado", days: ["Saturday"], opens: "09:00", closes: "16:00" },
  ],
  telephone: "+5521985115209",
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
      title: "Cães de um lado, gatos do outro",
      blurb:
        "Consultórios separados: o gato é atendido num espaço só dele, sem cheiro de cão, com manuseio gentil e tempo para se ambientar.",
    },
    {
      title: "Agenda pelo WhatsApp",
      blurb:
        "Marque consulta, vacina ou exame direto no WhatsApp — sem burocracia de formulário.",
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
      question: "Onde fica a Mega Vet e Pet?",
      answer:
        "Na Rua Olímpio Pereira, 181 — casa 1, Parada Modelo, Guapimirim / RJ (CEP 25943-563). A rota pelo Google Maps está na seção Como chegar.",
    },
    {
      question: "Qual o horário de atendimento?",
      answer:
        "De segunda a sexta, das 8h às 18h, e aos sábados, das 9h às 16h.",
    },
    {
      question: "Como agendo uma consulta?",
      answer:
        "Pelo WhatsApp (21) 98511-5209. Respondemos por lá e combinamos o melhor horário para o seu pet.",
    },
    {
      question: "Cães e gatos são atendidos no mesmo consultório?",
      answer:
        "Não. Cada um tem o seu. O gato é atendido num espaço só dele, sem cheiro de cão, e os cães ganham um consultório próprio para serem examinados com calma.",
    },
    {
      question: "Vocês fazem exames?",
      answer:
        "Sim. Com hora marcada, especialistas parceiros atendem na própria clínica: raio-X, ultrassom, cardiologia, dermatologia, nefrologia e outras áreas.",
    },
  ],
};

/** One-line postal address, as printed on the page. */
export function postalAddress(config: SiteConfig = siteConfig): string {
  return `${config.streetAddress}, ${config.neighborhood}, ${config.city} - ${config.state}, ${config.postalCode}`;
}

/** Address without the unit ("casa 1"), which Google's geocoder does not resolve. */
function mapsQuery(config: SiteConfig): string {
  const street = config.streetAddress.split(" — ")[0];
  return `${street}, ${config.city} - ${config.state}, ${config.postalCode}`;
}

/** Keyless Google Maps iframe centered on the clinic. */
export function mapsEmbedUrl(config: SiteConfig = siteConfig): string {
  const url = new URL("https://maps.google.com/maps");
  url.searchParams.set("q", mapsQuery(config));
  url.searchParams.set("z", "16");
  url.searchParams.set("hl", "pt-BR");
  url.searchParams.set("output", "embed");
  return url.toString();
}

/** Google Maps directions to the clinic (Maps URLs API). */
export function mapsDirectionsUrl(config: SiteConfig = siteConfig): string {
  const url = new URL("https://www.google.com/maps/dir/");
  url.searchParams.set("api", "1");
  url.searchParams.set("destination", mapsQuery(config));
  return url.toString();
}

/** "8h às 18h" from "08:00" / "18:00". */
export function hoursRange(item: Pick<OpeningHours, "opens" | "closes">): string {
  const short = (value: string) => {
    const [h, m] = value.split(":");
    return m === "00" ? `${Number(h)}h` : `${Number(h)}h${m}`;
  };
  return `${short(item.opens)} às ${short(item.closes)}`;
}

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
