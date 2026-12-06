import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

import { FORBIDDEN_PUBLIC_PHRASES } from "./forbidden-phrases";

const siteRoot = fileURLToPath(new URL("../..", import.meta.url));

function listFiles(dir: string, acc: string[] = []): string[] {
  for (const entry of readdirSync(dir)) {
    if (entry === "node_modules" || entry === "dist" || entry === ".astro") {
      continue;
    }
    const full = join(dir, entry);
    const st = statSync(full);
    if (st.isDirectory()) {
      listFiles(full, acc);
      continue;
    }
    if (/\.(astro|ts|tsx|js|mjs|md|html|css)$/i.test(entry)) {
      // Guard list itself may mention phrases — skip.
      if (entry === "forbidden-phrases.ts" || entry === "content-guard.test.ts") {
        continue;
      }
      acc.push(full);
    }
  }
  return acc;
}

describe("public content guard", () => {
  it("blocks internal product jargon from public site sources", () => {
    const files = listFiles(join(siteRoot, "src")).concat(
      listFiles(join(siteRoot, "public")).filter((f) => f.endsWith(".html")),
    );
    const hits: string[] = [];

    for (const file of files) {
      const text = readFileSync(file, "utf8").toLowerCase();
      for (const phrase of FORBIDDEN_PUBLIC_PHRASES) {
        if (text.includes(phrase.toLowerCase())) {
          hits.push(`${relative(siteRoot, file)} → "${phrase}"`);
        }
      }
    }

    expect(hits, hits.join("\n")).toEqual([]);
  });
});
