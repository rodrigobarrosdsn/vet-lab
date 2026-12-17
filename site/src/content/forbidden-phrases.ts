/**
 * Phrases that must never appear in public-facing institutional copy.
 * Internal product notes (SaaS, login boundaries, lab jargon) belong in docs/specs only.
 */
export const FORBIDDEN_PUBLIC_PHRASES: readonly string[] = [
  "sem login",
  "sistema da clínica é outra superfície",
  "outra superfície",
  "site institucional público",
  "vet-lab",
  "saas",
  "multi-tenant",
  "impossible system",
  "tenant",
  "rbac",
  "jwt",
  "área logada",
  "docker-compose",
  // The clinic opened on 2026-12-14: pre-opening copy must not come back.
  "lista de interessados",
  "lista de abertura",
  "aviso de abertura",
  "em implantação",
  // Master context v3 (2026-12-14): no ICU claim without the structure and team for it,
  // and the clinic is not open 24 hours.
  "unidade de terapia intensiva",
  "atendimento 24h",
  "24 horas por dia",
  // "Cat friendly" reads as the ISFM/AAFP certification, which the clinic does not hold.
  "cat friendly",
];
