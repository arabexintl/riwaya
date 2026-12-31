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
  integrations: [sitemap({ filter: (page) => !page.includes('/404') && !page.includes('/og/') && !page.includes('/umdat-al-fiqh/') && !page.includes('/hadith-pictures-not-verified/') && !page.endsWith('/topics/') && !unlisted.some((u) => page.endsWith(u)) })],
  // The five-part codification series was merged into one article.
  redirects: {
    '/posts/hadith-codification-sunnah-and-writing/': '/posts/hadith-codification/',
    '/posts/hadith-codification-sahaba/': '/posts/hadith-codification/#നബി-ﷺ-യുടെ-വഫാത്തിന്-ശേഷം-സ്വഹാബികളുടെ-ഹദീസ്-എഴുത്ത്',
    '/posts/hadith-codification-tabiun/': '/posts/hadith-codification/#താബിഉകളുടെ-കാലത്തെ-ഹദീസ്-എഴുത്തും-ഔദ്യോഗിക-ക്രോഡീകരണത്തിൻ്റെ-തുടക്കവും',
    '/posts/hadith-codification-second-century/': '/posts/hadith-codification/#ഹിജ്റ-രണ്ടാം-നൂറ്റാണ്ട്-ഹദീസ്-ക്രോഡീകരണം-വ്യാപകമാകുന്നു',
    '/posts/hadith-codification-golden-age/': '/posts/hadith-codification/#ഹിജ്റ-3-ാം-നൂറ്റാണ്ട്-ഹദീസ്-ക്രോഡീകരണത്തിൻ്റെ-സുവർണ-കാലഘട്ടം',
  },
  markdown: { rehypePlugins: [rehypeArabic, rehypeRefs] },
});
