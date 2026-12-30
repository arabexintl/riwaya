// The hadith library under /hadith/. Text files are made by scripts/hadith/; see README.
import { readFileSync, readdirSync } from 'node:fs';

/** n: every number the hadith carries in print (some hadiths carry two or more) */
export interface Hadith { n: number[]; x: string[] }
/** t: the bab heading, empty when the text comes before the first bab; x: what follows the heading before its first hadith */
export interface Bab { t: string; x: string[]; h: Hadith[] }
export interface Kitab { n: number; t: string; b: Bab[] }
export interface Source { label: string; text: string; href: string; licence: string; licenceHref: string }
/** also: other places of a hadith, first number → first numbers; made by scripts/hadith/parallels.py */
export interface Book { id: string; name: string; ar: string; author: string; years: string; edition: string; sources: Source[]; kitabs: Kitab[]; also: Record<string, number[]> }

const BOOKS: Omit<Book, 'kitabs' | 'also'>[] = [
  {
    id: 'bukhari', name: 'സ്വഹീഹുൽ ബുഖാരി', ar: 'صحيح البخاري', author: 'الإمام محمد بن إسماعيل البخاري',
    years: '194–256', edition: 'نسخة رقمية قديمة من المكتبة الشاملة على ترتيب الطبعة السلطانية (بولاق، 1311–1313هـ) في مصورة دار طوق النجاة (1422هـ)، بترقيم محمد فؤاد عبد الباقي. وتخالف المطبوع في ألفاظ يسيرة، وأكثرها في كتاب التفسير؛ فليُرجع إلى المطبوع عند النقل.',
    sources: [
      { label: 'النص', text: 'OpenITI, Shamela0001681', href: 'https://github.com/OpenITI/0275AH', licence: 'CC BY-NC-SA 4.0', licenceHref: 'https://creativecommons.org/licenses/by-nc-sa/4.0/' },
      { label: 'التشكيل', text: 'Open-Hadith-Data', href: 'https://github.com/mhashim6/Open-Hadith-Data', licence: 'ODbL 1.0', licenceHref: 'https://opendatacommons.org/licenses/odbl/1.0/' },
    ],
  },
];
const root = `${process.cwd()}/data/hadith`;
export const books: Book[] = BOOKS.map((b) => ({
  ...b,
  also: JSON.parse(readFileSync(`${root}/${b.id}.parallels.json`, 'utf8')),
  kitabs: readdirSync(`${root}/${b.id}`).filter((f) => f.endsWith('.json')).sort()
    .map((f) => JSON.parse(readFileSync(`${root}/${b.id}/${f}`, 'utf8')) as Kitab),
}));

export const hadiths = (k: Kitab) => k.b.flatMap((b) => b.h);
/** Plain letters, for searching and for titles */
export const bare = (s: string) => s.replace(/[\u0640\u064b-\u0652\u0670]/g, '');
export const label = (n: number[]) => (n.length > 1 ? `${n[0]}–${n[n.length - 1]}` : String(n[0]));
// Lowest to highest: in a few places the print does not follow the order of the numbers
export const range = (hs: Hadith[]) => {
  const ns = hs.flatMap((h) => h.n), a = Math.min(...ns), b = Math.max(...ns);
  return label(a === b ? [a] : [a, b]);
};
