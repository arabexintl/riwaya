import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const posts = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/posts' }),
  schema: z.object({
    title: z.string(),
    description: z.string().optional(),
    author: z.string().optional(),
    summary: z.object({ claim: z.string().optional(), answer: z.string().optional() }).optional(),
    pubDate: z.coerce.date(),
    updatedDate: z.coerce.date().optional(),
    section: z.string(),
    tags: z.array(z.string()).default([]),
    series: z.string().optional(),
    part: z.number().optional(),
    legacyUrl: z.string().optional(),
    draft: z.boolean().default(false),
    // Built at its link but left out of lists, search, RSS and the sitemap (a private preview).
    unlisted: z.boolean().default(false),
  }),
});
// The hadith poster series: one short file per poster, no body. See README.
const posters = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/posters' }),
  schema: z.object({
    title: z.string(),
    intro: z.string().optional(),
    hadith: z.string(),
    meaning: z.string(),
    narrator: z.string().optional(),
    source: z.string(),
    thought: z.string().optional(),
    pubDate: z.coerce.date(),
    // Built at its link but left out of lists and the sitemap (a private preview).
    unlisted: z.boolean().default(false),
  }),
});
export const collections = { posts, posters };
