import { defineConfig } from 'astro/config';
import rehypeArabic from './src/lib/rehype-arabic.mjs';
import rehypeTerms from './src/lib/rehype-terms.mjs';

export default defineConfig({
  site: 'https://arabexinternational.com',
  base: '/riwaya',
  trailingSlash: 'always',
  markdown: { rehypePlugins: [rehypeArabic, [rehypeTerms, { base: '/riwaya' }]] },
});
