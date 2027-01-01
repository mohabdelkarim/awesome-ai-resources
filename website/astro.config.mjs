import sitemap from "@astrojs/sitemap";
import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://mohabdelkarim.github.io",
  base: "/awesome-ai-resources",
  trailingSlash: "always",
  integrations: [sitemap()],
  // The resource list lives one folder up, next to the README.
  vite: { server: { fs: { allow: [".."] } } },
});
