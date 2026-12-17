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
];
