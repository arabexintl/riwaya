// The hadith library under /hadith/. Text files are made by scripts/hadith/; see README.
import { existsSync, readFileSync, readdirSync } from 'node:fs';

/** n: every number the hadith carries in print (some hadiths carry two or more) */
export interface Hadith { n: number[]; x: string[] }
/** t: the bab heading, empty when the text comes before the first bab; x: what follows the heading before its first hadith */
export interface Bab { t: string; x: string[]; h: Hadith[] }
export interface Kitab { n: number; t: string; b: Bab[] }
export interface Source { label: string; text: string; href: string; licence: string; licenceHref: string }
/** notes: how the text was checked, shown on the book page; also: other places of a hadith, first number → first numbers, made by scripts/hadith/parallels.py (empty for a book without that file) */
export interface Book { id: string; name: string; ar: string; author: string; years: string; edition: string; notes: string[]; sources: Source[]; kitabs: Kitab[]; also: Record<string, number[]> }

const BOOKS: Omit<Book, 'kitabs' | 'also'>[] = [
  {
    id: 'bukhari', name: 'സ്വഹീഹുൽ ബുഖാരി', ar: 'صحيح البخاري', author: 'الإمام محمد بن إسماعيل البخاري',
    years: '194–256', edition: 'نسخة رقمية قديمة من المكتبة الشاملة على ترتيب الطبعة السلطانية (بولاق، 1311–1313هـ) في مصورة دار طوق النجاة (1422هـ)، بترقيم محمد فؤاد عبد الباقي. وتخالف المطبوع في ألفاظ يسيرة، وأكثرها في كتاب التفسير؛ فليُرجع إلى المطبوع عند النقل.',
    notes: [
      'قوبلت الأحاديث وتراجم الأبواب آليًّا على نسختين رقميتين أخريين، فما اتفقتا فيه على خلاف نسختنا أُخذ به في الغالب، مع مراجعة عيِّنة من المواضع على نص السلطانية وعلى اثنتي عشرة صفحة من صور المطبوع. وليست هذه مقابلة تامة على المطبوع، فقد بقيت مواضع تخالفه، ومنها ما هو من روايات الهامش.',
      'المواضع الأخرى المذكورة تحت الأحاديث استُخرجت آليًّا بتقارب الألفاظ واتحاد الصحابي، وقد يفوتها بعض المواضع.',
    ],
    sources: [
      { label: 'النص', text: 'OpenITI, Shamela0001681', href: 'https://github.com/OpenITI/0275AH', licence: 'CC BY-NC-SA 4.0', licenceHref: 'https://creativecommons.org/licenses/by-nc-sa/4.0/' },
      { label: 'التشكيل', text: 'Open-Hadith-Data', href: 'https://github.com/mhashim6/Open-Hadith-Data', licence: 'ODbL 1.0', licenceHref: 'https://opendatacommons.org/licenses/odbl/1.0/' },
    ],
  },
  {
    id: 'abu-dawud', name: 'സുനനു അബീദാവൂദ്', ar: 'سنن أبي داود', author: 'الإمام أبو داود سليمان بن الأشعث السجستاني',
    years: '202–275', edition: 'نسخة رقمية من المكتبة الشاملة على ترتيب الطبعة التي حققها محمد محيي الدين عبد الحميد (المكتبة العصرية، صيدا – بيروت، 4 أجزاء) وبترقيمه.',
    notes: [
      'هذه نسخة أولية لم تُقابل على صور المطبوع؛ فليُرجع إلى المطبوع عند النقل.',
      'قوبلت آليًّا على أربع نسخ رقمية أخرى، ولم يُغيَّر نصها إلا حيث اتفقت الأربع على خلافه: في كلمات ساقطة أو متصلة أو منفصلة، وفي تصحيفات ظاهرة رُوجعت واحدًا واحدًا. وأُصلحت معها سقطات طباعية يسيرة في النسخة الرقمية. وما سوى ذلك من اختلاف الألفاظ تُرك على ما في هذه النسخة.',
      'ليس كل ما في السنن صحيحًا، وكلام أبي داود على الأحاديث باقٍ في مواضعه. أما أحكام المعاصرين فليست من الكتاب، ولم تُذكر هنا.',
    ],
    sources: [
      { label: 'النص', text: 'OpenITI, Shamela0001726', href: 'https://github.com/OpenITI/0275AH', licence: 'CC BY-NC-SA 4.0', licenceHref: 'https://creativecommons.org/licenses/by-nc-sa/4.0/' },
      { label: 'التشكيل', text: 'Open-Hadith-Data', href: 'https://github.com/mhashim6/Open-Hadith-Data', licence: 'ODbL 1.0', licenceHref: 'https://opendatacommons.org/licenses/odbl/1.0/' },
    ],
  },
];
const root = `${process.cwd()}/data/hadith`;
export const books: Book[] = BOOKS.map((b) => ({
  ...b,
  also: existsSync(`${root}/${b.id}.parallels.json`) ? JSON.parse(readFileSync(`${root}/${b.id}.parallels.json`, 'utf8')) : {},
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
