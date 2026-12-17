import data from "../data/rj-cities.json";
import type { FaqItem } from "./site";
import { postalAddress, siteConfig } from "./site";
import type { Service } from "./services";
import { services } from "./services";

/** One municipality of Rio de Janeiro state, built by scripts/build-cities.mjs. */
export type City = {
  ibge: number;
  name: string;
  slug: string;
  /** IBGE mesorregião, e.g. "Baixadas". */
  region: string;
  /** IBGE microrregião, e.g. "Serrana". */
  subregion: string;
  lat: number;
  lon: number;
  /** Driving distance from the municipality seat to the clinic. */
  km: number;
  /** Free-flow driving time, without traffic. */
  minutes: number;
  /** Main roads on the way, longest stretch first. */
  roads: string[];
};

/** How far the city is, which decides what the page recommends. */
export type Tier = "home" | "near" | "regional" | "far";

export const HOME_CITY_SLUG = "guapimirim";

/**
 * Service × city pages (/servicos/<servico>/<cidade>/). Set to false to drop
 * them from the build and the sitemap in one place.
 */
export const SERVICE_CITY_PAGES = true;

/**
 * The consultation page per city is the city page itself, so it is not repeated.
 * Home visits only happen around the clinic, so they get no city pages either.
 */
export const matrixServices: Service[] = services.filter(
  (service) => service.slug !== "consulta-veterinaria" && !service.localOnly,
);

export const cities: City[] = (data as City[])
  .slice()
  .sort((a, b) => a.name.localeCompare(b.name, "pt-BR"));

export function cityBySlug(slug: string): City | undefined {
  return cities.find((city) => city.slug === slug);
}

export function tier(city: City): Tier {
  if (city.slug === HOME_CITY_SLUG) return "home";
  if (city.minutes <= 45) return "near";
  if (city.minutes <= 100) return "regional";
  return "far";
}

/** "do Rio de Janeiro", "de Teresópolis". */
export function de(city: Pick<City, "name">): string {
  return city.name === "Rio de Janeiro" ? `do ${city.name}` : `de ${city.name}`;
}

/** "no Rio de Janeiro", "em Teresópolis". */
export function em(city: Pick<City, "name">): string {
  return city.name === "Rio de Janeiro" ? `no ${city.name}` : `em ${city.name}`;
}

/** Rounded to 5 minutes: "25 min", "1h", "1h45". */
export function formatDuration(minutes: number): string {
  const rounded = Math.max(5, Math.round(minutes / 5) * 5);
  if (rounded < 60) return `${rounded} min`;
  const hours = Math.floor(rounded / 60);
  const rest = rounded % 60;
  return rest === 0 ? `${hours}h` : `${hours}h${String(rest).padStart(2, "0")}`;
}

/** " pela BR-116", " pela BR-116 e pela RJ-122", or "" when unknown. */
export function roadsPhrase(city: Pick<City, "roads">): string {
  const roads = city.roads.slice(0, 2);
  if (roads.length === 0) return "";
  return ` ${roads.map((road) => `pela ${road}`).join(" e ")}`;
}

function haversineKm(a: Pick<City, "lat" | "lon">, b: Pick<City, "lat" | "lon">): number {
  const rad = (deg: number) => (deg * Math.PI) / 180;
  const dLat = rad(b.lat - a.lat);
  const dLon = rad(b.lon - a.lon);
  const h =
    Math.sin(dLat / 2) ** 2 + Math.cos(rad(a.lat)) * Math.cos(rad(b.lat)) * Math.sin(dLon / 2) ** 2;
  return 2 * 6371 * Math.asin(Math.sqrt(h));
}

/** The n municipalities closest to this one, by straight-line distance. */
export function nearestCities(city: City, n = 6): City[] {
  return cities
    .filter((other) => other.slug !== city.slug)
    .map((other) => ({ other, distance: haversineKm(city, other) }))
    .sort((a, b) => a.distance - b.distance)
    .slice(0, n)
    .map(({ other }) => other);
}

/** Cities closest to the clinic first. */
export function citiesByTrip(): City[] {
  return cities.slice().sort((a, b) => a.minutes - b.minutes);
}

export type RegionGroup = { region: string; cities: City[] };

/** Mesorregiões ordered by their closest city to the clinic; cities by name. */
export function citiesByRegion(): RegionGroup[] {
  const groups = new Map<string, City[]>();
  for (const city of cities) {
    const list = groups.get(city.region) ?? [];
    list.push(city);
    groups.set(city.region, list);
  }
  return [...groups.entries()]
    .map(([region, list]) => ({ region, cities: list }))
    .sort(
      (a, b) =>
        Math.min(...a.cities.map((c) => c.minutes)) - Math.min(...b.cities.map((c) => c.minutes)),
    );
}

export function cityPath(city: City): string {
  return `/veterinario/${city.slug}/`;
}

export function serviceCityPath(service: Service, city: City): string {
  return `/servicos/${service.slug}/${city.slug}/`;
}

/** Services a city's pages may offer: home visits only on the clinic's own city. */
export function servicesFor(city: City): Service[] {
  return services.filter((service) => !service.localOnly || tier(city) === "home");
}

/** Where a service link from a city page should go. */
export function serviceLinkFor(service: Service, city: City): string {
  const inMatrix = matrixServices.some((item) => item.slug === service.slug);
  return SERVICE_CITY_PAGES && inMatrix ? serviceCityPath(service, city) : `/servicos/${service.slug}/`;
}

export type LocalCopy = {
  title: string;
  description: string;
  h1: string;
  lede: string;
  tierHeading: string;
  tierText: string[];
  faqs: FaqItem[];
  whatsappText: string;
};

function tripLine(city: City): string {
  if (tier(city) === "home") {
    return `A Mega Vet e Pet fica em ${siteConfig.neighborhood}, Guapimirim, na ${siteConfig.streetAddress}.`;
  }
  return `A Mega Vet e Pet fica em ${siteConfig.neighborhood}, Guapimirim, a ${city.km} km ${de(city)}: cerca de ${formatDuration(city.minutes)} de carro${roadsPhrase(city)}.`;
}

function tierBlock(city: City): Pick<LocalCopy, "tierHeading" | "tierText"> {
  switch (tier(city)) {
    case "home":
      return {
        tierHeading: "A clínica do bairro, com estrutura completa",
        tierText: [
          "Consulta, vacina, exames e cirurgia no mesmo lugar, sem precisar subir a serra ou ir até a capital.",
          "Cães e gatos têm consultórios separados, e o agendamento é pelo WhatsApp.",
        ],
      };
    case "near":
      return {
        tierHeading: "Perto o bastante para a rotina",
        tierText: [
          `Dá para vir ${de(city)} para consulta, vacina e retorno sem programar o dia inteiro.`,
          "Cães e gatos têm consultórios separados, e o agendamento é pelo WhatsApp.",
        ],
      };
    case "regional":
      return {
        tierHeading: "Vale a viagem quando o caso pede estrutura",
        tierText: [
          "Centro cirúrgico próprio, anestesista dedicada em toda cirurgia, internação e especialistas parceiros com hora marcada na própria clínica.",
          `Combine tudo pelo WhatsApp antes de sair ${de(city)}.`,
        ],
      };
    case "far":
      return {
        tierHeading: "Para quem vem de longe: procedimentos programados",
        tierText: [
          `São ${city.km} km de estrada. A viagem vale para o que se marca com antecedência: castração, cirurgias, exames de imagem e consultas com especialistas.`,
          "Mande uma mensagem no WhatsApp antes de vir: a equipe confirma o horário e o preparo para você não perder a viagem.",
          `Em emergência, procure o atendimento veterinário mais próximo de você ${em(city)}.`,
        ],
      };
  }
}

function emergencyAnswer(city: City): string {
  const hours =
    "Atendemos emergência no horário da clínica: de segunda a sexta, das 8h às 18h, e aos sábados, das 9h às 16h. A clínica não é 24 horas.";
  if (tier(city) === "far" || tier(city) === "regional") {
    return `${hours} Fora desse horário, ou quando a distância pesa, procure o serviço de emergência veterinária mais próximo de você ${em(city)}.`;
  }
  return `${hours} Fora desse horário, procure um serviço de emergência veterinária 24 horas.`;
}

function cityFaqs(city: City): FaqItem[] {
  if (tier(city) === "home") return siteConfig.faqs;
  return [
    {
      question: `Quanto tempo leva ${de(city)} até a Mega Vet e Pet?`,
      answer: `Cerca de ${formatDuration(city.minutes)} de carro, sem trânsito, em ${city.km} km${roadsPhrase(city)}. O endereço é ${postalAddress()}.`,
    },
    {
      question: `A Mega Vet e Pet atende pets ${de(city)}?`,
      answer: `Sim. Atendemos cães e gatos de todo o estado do Rio. O agendamento é pelo WhatsApp ${siteConfig.whatsappDisplay}.`,
    },
    { question: "E se for uma emergência?", answer: emergencyAnswer(city) },
  ];
}

export function cityPageCopy(city: City): LocalCopy {
  const home = tier(city) === "home";
  const descriptions: Record<Tier, string> = {
    home: `Clínica veterinária em ${siteConfig.neighborhood}, Guapimirim. Consultas, vacinas, exames e cirurgias para cães e gatos. Agende pelo WhatsApp.`,
    near: `Mega Vet e Pet: clínica veterinária a ${formatDuration(city.minutes)} ${de(city)}, em Parada Modelo (Guapimirim). Consultas, vacinas, exames e cirurgias para cães e gatos.`,
    regional: `Tutores ${de(city)}: a Mega Vet e Pet fica a ${city.km} km, em Guapimirim. Cirurgia, internação e especialistas para cães e gatos. Agende pelo WhatsApp.`,
    far: `${city.name} até a Mega Vet e Pet, em Guapimirim: ${city.km} km. Cirurgias, castração e especialistas para cães e gatos, com agendamento pelo WhatsApp.`,
  };
  return {
    title: home
      ? `Veterinário em ${city.name} – RJ | Mega Vet e Pet`
      : `Veterinário ${city.name} – RJ | Mega Vet e Pet`,
    description: descriptions[tier(city)],
    h1: home ? `Veterinário em ${city.name}` : `Veterinário para quem é ${de(city)}`,
    lede: tripLine(city),
    ...tierBlock(city),
    faqs: cityFaqs(city),
    whatsappText: home
      ? "Olá! Quero agendar um atendimento na Mega Vet e Pet."
      : `Olá! Sou ${de(city)} e quero agendar um atendimento na Mega Vet e Pet.`,
  };
}

export function serviceCityCopy(service: Service, city: City): LocalCopy {
  const home = tier(city) === "home";
  const notes: Record<Tier, string> = {
    home: "Atendimento com hora marcada, perto de casa.",
    near: `São cerca de ${formatDuration(city.minutes)} de carro: dá para encaixar na rotina.`,
    regional:
      "Combine pelo WhatsApp antes de sair: a equipe organiza o atendimento para você aproveitar a viagem.",
    far: "É um atendimento que se marca com antecedência: mande mensagem antes, e a equipe confirma o horário e o preparo.",
  };
  const tierText = [service.lead, notes[tier(city)]];
  if (tier(city) === "far") {
    tierText.push(`Em emergência, procure o atendimento veterinário mais próximo de você ${em(city)}.`);
  }
  return {
    title: `${service.short} ${city.name} – RJ | Mega Vet e Pet`,
    description: `${service.lead} Na Mega Vet e Pet, em Guapimirim${home ? "" : `, a ${city.km} km ${de(city)}`}. Agende pelo WhatsApp.`,
    h1: home ? `${service.title} em ${city.name}` : `${service.title} para quem é ${de(city)}`,
    lede: tripLine(city),
    tierHeading: service.title,
    tierText,
    faqs: [
      ...service.faqs,
      ...(home ? [] : cityFaqs(city).slice(0, 1)),
      { question: "E se for uma emergência?", answer: emergencyAnswer(city) },
    ],
    whatsappText: home
      ? service.whatsappText
      : `Olá! Sou ${de(city)}. ${service.whatsappText.replace(/^Olá! /, "")}`,
  };
}

/** Copy for /servicos/<servico>/, the service without a city. */
export function servicePageCopy(service: Service): LocalCopy {
  return {
    title: `${service.title} em Guapimirim – RJ | Mega Vet e Pet`,
    description: `${service.lead} Em Parada Modelo, Guapimirim. Agende pelo WhatsApp.`,
    h1: `${service.title} em Guapimirim`,
    lede: service.lead,
    tierHeading: "Como funciona",
    tierText: [
      `Na Mega Vet e Pet, em ${siteConfig.neighborhood}, cães e gatos têm consultórios separados, e o agendamento é pelo WhatsApp ${siteConfig.whatsappDisplay}.`,
    ],
    faqs: [
      ...service.faqs,
      {
        question: "Qual o horário de atendimento?",
        answer: "De segunda a sexta, das 8h às 18h, e aos sábados, das 9h às 16h.",
      },
    ],
    whatsappText: service.whatsappText,
  };
}
