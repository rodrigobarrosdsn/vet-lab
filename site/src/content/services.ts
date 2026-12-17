import type { FaqItem } from "./site";

export type Service = {
  /** URL segment under /servicos/. */
  slug: string;
  /** Full name, used in H1 and cards. */
  title: string;
  /** Search phrase that pairs with a city name, e.g. "Castração" + "Teresópolis". */
  short: string;
  /** One sentence for cards and meta descriptions. */
  lead: string;
  bullets: string[];
  /** Who on the team handles it, as shown on the page. */
  team: string;
  faqs: FaqItem[];
  whatsappText: string;
  /**
   * Only offered around the clinic (home visits): no service × city pages, and
   * shown only on the clinic's own city page.
   */
  localOnly?: boolean;
};

/**
 * Sources: the clinic's Instagram posts (Dec 2026) and the master context v3
 * (vault, 2026-12-14), §9, the part cleared for public copy. No prices: the
 * CFMV Resolution 1.649/2025 bars prices of surgery and of procedures that
 * depend on an evaluation.
 */
export const services: Service[] = [
  {
    slug: "consulta-veterinaria",
    title: "Consulta veterinária",
    short: "Veterinário",
    lead: "Avaliação clínica de cães e gatos, com tempo para ouvir o tutor e explicar cada passo.",
    bullets: [
      "Consultórios separados para cães e para gatos",
      "Check-up de filhotes, adultos e idosos",
      "Orientação clara sobre tratamento, alimentação e sinais de alerta",
      "Retorno combinado pelo WhatsApp",
    ],
    team: "Blenda Oliveira e Caroline Freitas, médicas-veterinárias de clínica médica",
    faqs: [
      {
        question: "Preciso agendar a consulta?",
        answer:
          "Sim. Chame no WhatsApp (21) 98511-5209 e a gente combina o melhor horário para o seu pet.",
      },
      {
        question: "O que levar na primeira consulta?",
        answer:
          "A carteira de vacinação, exames anteriores e o nome de remédios que o pet já toma, se tiver.",
      },
    ],
    whatsappText: "Olá! Quero agendar uma consulta na Mega Vet e Pet.",
  },
  {
    slug: "vacinacao",
    title: "Vacinação de cães e gatos",
    short: "Vacina para cães e gatos",
    lead: "Protocolo vacinal montado para a idade e a rotina do pet, do filhote ao idoso.",
    bullets: [
      "Avaliação clínica antes de vacinar",
      "Calendário de reforços combinado com o tutor",
      "Carteira de vacinação sempre atualizada",
      "Dúvidas respondidas pelo WhatsApp",
    ],
    team: "Equipe de clínica médica da Mega Vet e Pet",
    faqs: [
      {
        question: "Com que idade o filhote começa a vacinar?",
        answer:
          "Depende da espécie e do histórico do filhote. Na consulta a veterinária monta o calendário e explica cada dose.",
      },
      {
        question: "Meu pet adulto nunca foi vacinado. Ainda dá tempo?",
        answer:
          "Sim. Ele passa por uma avaliação e começa um protocolo próprio para adultos.",
      },
    ],
    whatsappText: "Olá! Quero vacinar meu pet na Mega Vet e Pet.",
  },
  {
    slug: "castracao",
    title: "Castração de cães e gatos",
    short: "Castração",
    lead: "Castração com avaliação pré-cirúrgica, anestesista dedicada e centro cirúrgico dentro da clínica.",
    bullets: [
      "Avaliação clínica antes do procedimento",
      "Uma veterinária só para a anestesia, do início ao fim",
      "Centro cirúrgico próprio",
      "Orientações de pós-operatório para casa",
    ],
    team: "Caroline Freitas (cirurgia) e Blenda Oliveira (anestesia)",
    faqs: [
      {
        question: "Como me preparo para a castração?",
        answer:
          "A equipe passa as orientações de preparo e de jejum pelo WhatsApp quando a data é marcada.",
      },
      {
        question: "O pet volta para casa no mesmo dia?",
        answer:
          "Na maioria dos casos, sim. A veterinária confirma depois do procedimento e explica os cuidados em casa.",
      },
    ],
    whatsappText: "Olá! Quero informações sobre castração na Mega Vet e Pet.",
  },
  {
    slug: "cirurgia-veterinaria",
    title: "Cirurgia veterinária",
    short: "Cirurgia veterinária",
    lead: "Cirurgia em centro cirúrgico próprio, sempre com anestesista dedicada, do pré ao pós-operatório.",
    bullets: [
      "Avaliação e exames antes da cirurgia",
      "Uma veterinária só para a anestesia em toda cirurgia",
      "Centro cirúrgico dentro da clínica",
      "Internação para a recuperação, quando o caso pede",
    ],
    team: "Caroline Freitas (cirurgia) e Blenda Oliveira (anestesia)",
    faqs: [
      {
        question: "Quais cirurgias vocês fazem?",
        answer:
          "Cirurgias eletivas, como a castração, e cirurgias de tecidos moles, abdominais, reprodutivas, urinárias e oncológicas, além das de emergência no horário de atendimento. A indicação vem depois da avaliação do seu pet.",
      },
      {
        question: "E cirurgia ortopédica?",
        answer:
          "A ortopedia é feita por um parceiro. A equipe avalia o seu pet e faz o encaminhamento.",
      },
      {
        question: "Preciso de exames antes?",
        answer:
          "Em geral, sim. A veterinária pede os exames de acordo com a idade e a saúde do pet.",
      },
    ],
    whatsappText: "Olá! Quero saber sobre cirurgia veterinária na Mega Vet e Pet.",
  },
  {
    slug: "anestesia-veterinaria",
    title: "Anestesia veterinária",
    short: "Anestesia veterinária",
    lead: "Em toda cirurgia, uma veterinária cuida só da anestesia, do planejamento ao despertar.",
    bullets: [
      "Avaliação pré-anestésica",
      "Protocolo escolhido para a idade e a saúde do pet",
      "Anestesista dedicada: quem anestesia não opera",
      "Recuperação observada de perto",
    ],
    team: "Blenda Oliveira, médica-veterinária de anestesia e clínica médica",
    faqs: [
      {
        question: "Anestesia é arriscada para pet idoso?",
        answer:
          "Todo procedimento tem risco, e por isso a avaliação vem antes. A veterinária explica o plano e o que muda para o seu pet.",
      },
    ],
    whatsappText: "Olá! Quero informações sobre anestesia na Mega Vet e Pet.",
  },
  {
    slug: "internacao-veterinaria",
    title: "Internação veterinária",
    short: "Internação veterinária",
    lead: "Internação para o pós-operatório e para o pet que precisa ficar em observação, acompanhado até o caso se resolver.",
    bullets: [
      "Espaço de internação dentro da clínica",
      "Acompanhamento mesmo depois que a clínica fecha",
      "Notícias para o tutor pelo WhatsApp",
      "Alta com orientações para casa",
    ],
    team: "Equipe clínica da Mega Vet e Pet",
    faqs: [
      {
        question: "Posso visitar meu pet internado?",
        answer: "Combine a visita com a equipe pelo WhatsApp.",
      },
      {
        question: "Vocês internam casos de parvovirose ou cinomose?",
        answer:
          "Não. A clínica não tem isolamento por enquanto, por isso não interna doenças infectocontagiosas. Se suspeitar de uma delas, avise pelo WhatsApp antes de vir.",
      },
    ],
    whatsappText: "Olá! Quero saber sobre internação na Mega Vet e Pet.",
  },
  {
    slug: "odontologia-veterinaria",
    title: "Odontologia veterinária",
    short: "Dentista veterinário",
    lead: "Limpeza dos dentes (profilaxia) sob anestesia, com uma veterinária só para a anestesia.",
    bullets: [
      "Avaliação da boca na consulta",
      "Profilaxia com anestesista dedicada",
      "Casos complexos com dentista veterinária parceira",
      "Orientação de cuidados com os dentes em casa",
    ],
    team: "Caroline Freitas (profilaxia) e Blenda Oliveira (anestesia)",
    faqs: [
      {
        question: "Por que a limpeza dos dentes é feita com anestesia?",
        answer:
          "Para limpar com segurança, inclusive abaixo da gengiva, sem estresse para o pet. Por isso uma veterinária cuida só da anestesia.",
      },
      {
        question: "Mau hálito no pet é normal?",
        answer:
          "Muitas vezes é sinal de tártaro ou de gengiva inflamada. Vale uma avaliação na consulta.",
      },
    ],
    whatsappText: "Olá! Quero saber sobre a limpeza dos dentes do meu pet na Mega Vet e Pet.",
  },
  {
    slug: "raio-x-e-ultrassom",
    title: "Raio-X e ultrassom veterinário",
    short: "Raio-X e ultrassom veterinário",
    lead: "Raio-X e ultrassom feitos na própria clínica por parceiros especialistas, com hora marcada.",
    bullets: [
      "Exame na própria clínica, sem levar o pet a outro lugar",
      "Laudo de especialista parceiro",
      "Resultado discutido com a veterinária do seu pet",
      "Horário combinado pelo WhatsApp",
    ],
    team: "Especialistas parceiros, com agenda na clínica",
    faqs: [
      {
        question: "Preciso de pedido de outro veterinário?",
        answer:
          "Não necessariamente. Fale com a equipe pelo WhatsApp e a gente orienta o caminho mais rápido.",
      },
    ],
    whatsappText: "Olá! Quero agendar raio-X ou ultrassom na Mega Vet e Pet.",
  },
  {
    slug: "especialistas",
    title: "Cardiologia, dermatologia e nefrologia veterinária",
    short: "Especialista veterinário",
    lead: "Especialistas parceiros atendem na clínica, com hora marcada: cardiologia, dermatologia, nefrologia e outras áreas.",
    bullets: [
      "Cardiologia: coração e pressão",
      "Dermatologia: pele, pelo e alergias",
      "Nefrologia: rins e trato urinário",
      "Outras especialidades sob consulta",
    ],
    team: "Especialistas parceiros, junto com a equipe da clínica",
    faqs: [
      {
        question: "Como agendo com um especialista?",
        answer:
          "Pelo WhatsApp. A equipe confirma a data em que o especialista atende na clínica.",
      },
    ],
    whatsappText: "Olá! Quero agendar com um especialista na Mega Vet e Pet.",
  },
  {
    slug: "veterinario-para-gatos",
    title: "Atendimento para gatos",
    short: "Veterinário para gatos",
    lead: "Consultório só para gatos, sem cheiro de cão, com manuseio gentil e tempo para o gato se ambientar.",
    bullets: [
      "Consultório exclusivo para gatos",
      "Manuseio gentil, no tempo do gato",
      "Tempo para se ambientar antes do exame",
      "Dica: forre a caixa de transporte com uma toalha com o cheiro de casa",
    ],
    team: "Equipe de clínica médica, em consultório só para gatos",
    faqs: [
      {
        question: "Por que um consultório só para gatos?",
        answer:
          "O gato sente o mundo pelo cheiro e pelo som. Longe do cheiro e do latido de cães, ele chega mais calmo e o exame fica mais tranquilo.",
      },
    ],
    whatsappText: "Olá! Quero agendar uma consulta para o meu gato na Mega Vet e Pet.",
  },
  {
    slug: "atendimento-domiciliar",
    title: "Atendimento veterinário em casa",
    short: "Veterinário em domicílio",
    lead: "Consulta, vacina e coleta de exames na sua casa, sempre com hora marcada.",
    bullets: [
      "Consulta e vacina sem tirar o pet de casa",
      "Coleta de exames",
      "Acompanhamento de pets idosos e cuidados paliativos",
      "Eutanásia em casa, com acolhimento, quando chega a hora",
    ],
    team: "Médicas-veterinárias da clínica",
    faqs: [
      {
        question: "Vocês atendem urgência em casa?",
        answer:
          "Não. O atendimento em casa é sempre agendado. Em urgência, traga o pet à clínica no horário de atendimento.",
      },
      {
        question: "Atendem no meu bairro?",
        answer:
          "Mande o endereço pelo WhatsApp e a equipe confirma se atende a sua região e o horário.",
      },
    ],
    whatsappText: "Olá! Quero agendar um atendimento em casa com a Mega Vet e Pet.",
    localOnly: true,
  },
];

export function serviceBySlug(slug: string): Service | undefined {
  return services.find((service) => service.slug === slug);
}
