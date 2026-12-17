export type TeamMember = {
  name: string;
  /** "Médica-veterinária · CRMV-RJ 18634". The vet title only goes with a CRMV number. */
  credential: string;
  role: string;
  focus: string;
  /** File name under src/assets/equipe/. */
  photo: "julia" | "blenda" | "caroline";
  photoAlt: string;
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
    "Consultas, vacinas, cirurgia com anestesista dedicada e internação, com consultórios separados para cães e gatos.",
  seoDescription:
    "Clínica veterinária em Parada Modelo, Guapimirim/RJ. Consultas, vacinas, cirurgia com anestesista dedicada e internação para cães e gatos. Agende pelo WhatsApp.",
  openedOn: "2026-12-14",
  speciesLine: "Cães e gatos",
  locationLine: "Parada Modelo · Guapimirim / RJ",
  neighborhood: "Parada Modelo",
  city: "Guapimirim",
  state: "RJ",
  streetAddress: "Rua Olímpio Pereira, 181 — casa 01",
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
  // The three brand pillars of the master context v3 (§7 and §13), in the clinic's words.
  differentials: [
    {
      title: "Anestesista dedicada em toda cirurgia",
      blurb:
        "Enquanto a cirurgiã opera, outra veterinária cuida só da anestesia e do monitoramento do seu pet, do início ao fim.",
    },
    {
      title: "Acompanhamento até resolver",
      blurb:
        "O pet que entra no nosso horário é acompanhado até o caso se resolver, com estabilização, cirurgia ou internação, mesmo depois que a clínica fecha.",
    },
    {
      title: "Consultórios separados para cães e gatos",
      blurb:
        "O gato é atendido num espaço só dele, sem cheiro de cão, e o cão tem um consultório próprio para ser examinado com calma.",
    },
  ],
  team: [
    {
      name: "Blenda Oliveira",
      credential: "Médica-veterinária · CRMV-RJ 18634",
      role: "Anestesia e clínica médica",
      focus: "Atende com calma e escuta: entender o tutor é parte do diagnóstico.",
      photo: "blenda",
      photoAlt: "Blenda Oliveira sorrindo ao lado de um pastor-alemão",
    },
    {
      name: "Caroline Freitas",
      credential: "Médica-veterinária · CRMV-RJ 15089",
      role: "Cirurgia e clínica médica",
      focus: "À frente do centro cirúrgico, com a técnica que cada procedimento pede.",
      photo: "caroline",
      photoAlt: "Caroline Freitas de touca e avental cirúrgico durante um procedimento",
    },
    {
      name: "Julia Muniz",
      // Not "Médica-veterinária" until her CRMV number is known: the master context
      // keeps it pending, and the clinic's Instagram names only Blenda and Caroline.
      credential: "Gestão da clínica",
      role: "Recepção, agenda e WhatsApp",
      focus: "Idealizou a Mega Vet e Pet para que cada tutor encontre aqui o cuidado que daria em casa.",
      photo: "julia",
      photoAlt: "Julia Muniz abraçando um cão preto e caramelo",
    },
  ],
  faqs: [
    {
      question: "Onde fica a Mega Vet e Pet?",
      answer:
        "Na Rua Olímpio Pereira, 181 — casa 01, Parada Modelo, Guapimirim / RJ (CEP 25943-563). A rota pelo Google Maps está na seção Como chegar.",
    },
    {
      question: "Qual o horário de atendimento?",
      answer:
        "De segunda a sexta, das 8h às 18h, e aos sábados, das 9h às 16h. Domingo fechado.",
    },
    {
      question: "Vocês atendem emergência?",
      answer:
        "Sim, dentro do horário de atendimento. A clínica não é 24 horas: depois que fecha, não recebemos novos pacientes. O pet que já está em atendimento segue acompanhado até o caso se resolver, mesmo depois do horário.",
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
        "Sim. Com hora marcada, parceiros fazem raio-X e ultrassom aqui mesmo. Os exames de sangue são coletados na clínica e analisados em laboratório parceiro.",
    },
    {
      question: "Vocês internam casos de parvovirose ou cinomose?",
      answer:
        "Não. A clínica não tem isolamento por enquanto, por isso não interna doenças infectocontagiosas. Se suspeitar de uma delas, avise pelo WhatsApp antes de vir, e a equipe orienta o melhor caminho.",
    },
    {
      question: "Atendem animais silvestres e exóticos?",
      answer:
        "A clínica atende cães e gatos. Para silvestres e exóticos, indicamos um colega parceiro.",
    },
    {
      question: "Tem pet shop?",
      answer: "Sim. Na clínica você encontra ração, acessórios e produtos para cães e gatos.",
    },
  ],
};

/** One-line postal address, as printed on the page. */
export function postalAddress(config: SiteConfig = siteConfig): string {
  return `${config.streetAddress}, ${config.neighborhood}, ${config.city} - ${config.state}, ${config.postalCode}`;
}

/** Address without the unit ("casa 01"), which Google's geocoder does not resolve. */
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

/** Google Maps directions to the clinic (Maps URLs API), optionally from a city. */
export function mapsDirectionsUrl(origin?: string, config: SiteConfig = siteConfig): string {
  const url = new URL("https://www.google.com/maps/dir/");
  url.searchParams.set("api", "1");
  if (origin) url.searchParams.set("origin", origin);
  url.searchParams.set("destination", mapsQuery(config));
  return url.toString();
}

/** Keyless Google Maps iframe with the driving route from a city to the clinic. */
export function mapsRouteEmbedUrl(origin: string, config: SiteConfig = siteConfig): string {
  const url = new URL("https://maps.google.com/maps");
  url.searchParams.set("saddr", origin);
  url.searchParams.set("daddr", mapsQuery(config));
  url.searchParams.set("hl", "pt-BR");
  url.searchParams.set("output", "embed");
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

/** schema.org VeterinaryCare for the clinic, optionally serving more cities. */
export function businessLd(areaServed: string[] = [siteConfig.city]): Record<string, unknown> {
  const config = siteConfig;
  return {
    "@context": "https://schema.org",
    "@type": "VeterinaryCare",
    name: config.brand,
    legalName: config.legalName,
    url: config.siteUrl,
    logo: new URL("/icon.png", config.siteUrl).toString(),
    image: new URL("/img/og-default.jpg", config.siteUrl).toString(),
    description: config.seoDescription,
    telephone: config.telephone,
    taxID: config.cnpj,
    areaServed: areaServed.map((name) => ({ "@type": "City", name })),
    address: {
      "@type": "PostalAddress",
      streetAddress: config.streetAddress,
      addressLocality: config.city,
      addressRegion: config.state,
      postalCode: config.postalCode,
      addressCountry: "BR",
    },
    geo: {
      "@type": "GeoCoordinates",
      latitude: config.geo.latitude,
      longitude: config.geo.longitude,
    },
    hasMap: mapsDirectionsUrl(),
    openingHoursSpecification: config.openingHours.map((item) => ({
      "@type": "OpeningHoursSpecification",
      dayOfWeek: item.days,
      opens: item.opens,
      closes: item.closes,
    })),
    sameAs: [config.instagramUrl],
    knowsAbout: [
      "Consulta veterinária",
      "Vacinação de cães e gatos",
      "Castração",
      "Cirurgia veterinária",
      "Anestesia veterinária",
      "Internação veterinária",
      "Odontologia veterinária",
      "Atendimento veterinário domiciliar",
    ],
  };
}

/** schema.org FAQPage from question/answer pairs. */
export function faqLd(items: FaqItem[]): Record<string, unknown> {
  return {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    mainEntity: items.map((item) => ({
      "@type": "Question",
      name: item.question,
      acceptedAnswer: { "@type": "Answer", text: item.answer },
    })),
  };
}

/** schema.org BreadcrumbList from [label, path] pairs. */
export function breadcrumbLd(trail: Array<[string, string]>): Record<string, unknown> {
  return {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    itemListElement: trail.map(([name, path], index) => ({
      "@type": "ListItem",
      position: index + 1,
      name,
      item: new URL(path, siteConfig.siteUrl).toString(),
    })),
  };
}
