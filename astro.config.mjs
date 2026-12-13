import { defineConfig } from 'astro/config';
import rehypeArabic from './src/lib/rehype-arabic.mjs';

export default defineConfig({
  site: 'https://riwaya.blog',
  base: '/',
  trailingSlash: 'always',
  markdown: { rehypePlugins: [rehypeArabic] },
});
