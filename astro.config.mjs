import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import rehypeArabic from './src/lib/rehype-arabic.mjs';
import rehypeRefs from './src/lib/rehype-refs.mjs';
import { readdirSync, readFileSync } from 'node:fs';

// Unlisted articles (unlisted: true) are built at their link but kept out of the sitemap.
const dir = './src/content/posts';
const unlisted = readdirSync(dir).filter((f) => f.endsWith('.md'))
  .filter((f) => /^unlisted:\s*true\s*$/m.test(readFileSync(`${dir}/${f}`, 'utf8').split(/^---\s*$/m)[1] ?? ''))
  .map((f) => `/posts/${f.replace(/\.md$/, '')}/`);

export default defineConfig({
  site: 'https://riwaya.blog',
  base: '/',
  trailingSlash: 'always',
  integrations: [sitemap({ filter: (page) => !page.includes('/404') && !page.includes('/og/') && !page.endsWith('/topics/') && !unlisted.some((u) => page.endsWith(u)) })],
  markdown: { rehypePlugins: [rehypeArabic, rehypeRefs] },
});
