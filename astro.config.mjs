import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import { SITE } from './src/config.mjs';

export default defineConfig({
  site: SITE.siteUrl,
  output: 'static',
  trailingSlash: 'always',
  build: { format: 'directory', inlineStylesheets: 'auto' },
  integrations: [sitemap()],
  vite: { build: { assetsInlineLimit: 0 } }, // keep scripts external so the CSP can stay script-src 'self'
});
