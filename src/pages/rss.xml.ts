import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { allPosts, excerpt } from '../lib/site';

export async function GET(context: APIContext) {
  const posts = await allPosts();
  return rss({
    title: 'രിവായ',
    description: 'ഹദീസുകൾക്കെതിരെയുള്ള വിമർശനങ്ങൾക്ക് പ്രാമാണികമായ മറുപടികൾ.',
    site: context.site!,
    customData: '<language>ml</language>',
    items: posts.map((p) => ({
      title: p.data.title,
      description: p.data.description ?? excerpt(p.body, 200),
      pubDate: p.data.pubDate,
      link: `/posts/${p.id}/`,
    })),
  });
}
