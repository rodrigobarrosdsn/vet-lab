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
  const text = readFileSync(file, "utf8").toLowerCase();
  for (const phrase of FORBIDDEN) {
    if (text.includes(phrase)) hits.push(`${file}: ${phrase}`);
  }
}

if (hits.length) {
  console.error("Public copy guard failed — remove internal jargon from the build:");
  for (const hit of hits) console.error(`  - ${hit}`);
  process.exit(1);
}

console.log(`Public copy guard OK (${files.length} files scanned).`);
