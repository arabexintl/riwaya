import { defineConfig } from 'astro/config';
import rehypeArabic from './src/lib/rehype-arabic.mjs';

export default defineConfig({
  site: 'https://arabexintl.github.io',
  base: '/riwaya',
  trailingSlash: 'always',
  markdown: { rehypePlugins: [rehypeArabic] },
});
