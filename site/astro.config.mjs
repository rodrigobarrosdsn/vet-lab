import { defineConfig } from "astro/config";
import sitemap from "@astrojs/sitemap";

export default defineConfig({
  site: "https://megavetpet.com.br",
  output: "static",
  outDir: "dist",
  integrations: [sitemap()],
});
