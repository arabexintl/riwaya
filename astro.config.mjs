import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import rehypeArabic from './src/lib/rehype-arabic.mjs';

export default defineConfig({
  site: 'https://riwaya.blog',
  base: '/',
  trailingSlash: 'always',
  integrations: [sitemap({ filter: (page) => !page.includes('/404') })],
  markdown: { rehypePlugins: [rehypeArabic] },
});
