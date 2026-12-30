// The hadith library under /hadith/. Text files are made by scripts/hadith/; see README.
import { readFileSync, readdirSync } from 'node:fs';

/** n: every number the hadith carries in print (some hadiths carry two or more) */
export interface Hadith { n: number[]; x: string[] }
/** t: the bab heading, empty when the text comes before the first bab; x: what follows the heading before its first hadith */
export interface Bab { t: string; x: string[]; h: Hadith[] }
export interface Kitab { n: number; t: string; b: Bab[] }
export interface Source { label: string; text: string; href: string; licence: string; licenceHref: string }
export interface Book { id: string; name: string; ar: string; author: string; years: string; edition: string; sources: Source[]; kitabs: Kitab[] }

const BOOKS: Omit<Book, 'kitabs'>[] = [
  {
    id: 'bukhari', name: 'സ്വഹീഹുൽ ബുഖാരി', ar: 'صحيح البخاري', author: 'الإمام محمد بن إسماعيل البخاري',
    years: '194–256', edition: 'الطبعة السلطانية (بولاق، 1311–1313هـ)، مصورة دار طوق النجاة (1422هـ). ترقيم الأحاديث: محمد فؤاد عبد الباقي.',
    sources: [
      { label: 'النص', text: 'OpenITI, Shamela0001681', href: 'https://github.com/OpenITI/0275AH', licence: 'CC BY-NC-SA 4.0', licenceHref: 'https://creativecommons.org/licenses/by-nc-sa/4.0/' },
      { label: 'التشكيل', text: 'Open-Hadith-Data', href: 'https://github.com/mhashim6/Open-Hadith-Data', licence: 'ODbL 1.0', licenceHref: 'https://opendatacommons.org/licenses/odbl/1.0/' },
    ],
  },
];
const root = `${process.cwd()}/data/hadith`;
export const books: Book[] = BOOKS.map((b) => ({
  ...b,
  kitabs: readdirSync(`${root}/${b.id}`).filter((f) => f.endsWith('.json')).sort()
    .map((f) => JSON.parse(readFileSync(`${root}/${b.id}/${f}`, 'utf8')) as Kitab),
}));

export const hadiths = (k: Kitab) => k.b.flatMap((b) => b.h);
export const label = (n: number[]) => (n.length > 1 ? `${n[0]}–${n[n.length - 1]}` : String(n[0]));
export const range = (hs: Hadith[]) => label([hs[0].n[0], ...hs[hs.length - 1].n.slice(-1)].filter((x, i, a) => a.indexOf(x) === i));
