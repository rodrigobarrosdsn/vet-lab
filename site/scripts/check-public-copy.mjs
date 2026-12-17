#!/usr/bin/env node
/**
 * Post-build scan of dist/ — fails CI/deploy if internal jargon leaked into HTML.
 */
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("..", import.meta.url));
const dist = join(root, "dist");

const FORBIDDEN = [
  "sem login",
  "sistema da clínica é outra superfície",
  "outra superfície",
  "site institucional público",
  "vet-lab",
  "saas",
  "multi-tenant",
  "impossible system",
  "área logada",
  "docker-compose",
];

// Patterns checked on the original case of the built text.
const FORBIDDEN_PATTERNS = [
  // CFMV Resolution 1.649/2025, art. 6, V: no prices of surgery or of procedures
  // that depend on an evaluation. The site publishes no prices at all.
  { pattern: /R\$\s?\d/, label: "preço (R$)" },
  // Master context v3: no ICU claim without the structure and team for it.
  { pattern: /\bUTI\b/, label: "UTI" },
];

function walk(dir, acc = []) {
  for (const name of readdirSync(dir)) {
    const full = join(dir, name);
    if (statSync(full).isDirectory()) walk(full, acc);
    else if (/\.(html|css|js|txt|xml)$/i.test(name)) acc.push(full);
  }
  return acc;
}

const files = walk(dist);
const hits = [];
for (const file of files) {
  const raw = readFileSync(file, "utf8");
  const text = raw.toLowerCase();
  for (const phrase of FORBIDDEN) {
    if (text.includes(phrase)) hits.push(`${file}: ${phrase}`);
  }
  if (/\.(html|xml|txt)$/i.test(file)) {
    for (const { pattern, label } of FORBIDDEN_PATTERNS) {
      if (pattern.test(raw)) hits.push(`${file}: ${label}`);
    }
  }
}

if (hits.length) {
  console.error("Public copy guard failed — remove internal jargon from the build:");
  for (const hit of hits) console.error(`  - ${hit}`);
  process.exit(1);
}

console.log(`Public copy guard OK (${files.length} files scanned).`);
