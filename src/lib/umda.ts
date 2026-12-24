import data from '../data/umdat-al-fiqh.json';
// A paragraph is a list of matn strings and [note, refs]; a ref is [source, page, Turath page id].
type Ref = [string, string | number, number];
export type Seg = string | [string, Ref[]];
export type Para = { i: number; f: number; s: Seg[] };
export type Bab = { t: string; p: Para[]; r?: number; o?: number; k?: number };
export const KITABS = data as unknown as { t: string; b: Bab[] }[];
let n = 0;
// Chapters are numbered from 1 through the whole book; the number is the address.
export const BABS = KITABS.flatMap((k, q) => k.b.map((b) => ({ n: ++n, q, kitab: k.t, bab: b })));
export const babUrl = (x: number) => `/umdat-al-fiqh/${x}/`;
export const BOOKS: Record<string, { id: number; name: string; ref: string }> = {
  u: { id: 10908, name: 'العدة شرح العمدة، بهاء الدين المقدسي', ref: 'العدة شرح العمدة، ص ' },
  w: { id: 145206, name: 'وبل الغمامة في شرح عمدة الفقه، عبد الله الطيار', ref: 'وبل الغمامة، ' },
  t: { id: 151, name: 'شرح عمدة الفقه، ابن تيمية', ref: 'شرح ابن تيمية، ' },
};
export const ar = (x: string | number) => String(x).replace(/\d/g, (c) => '٠١٢٣٤٥٦٧٨٩'[+c]);
export const turath = (book: number, page: number) => `https://app.turath.io/book/${book}?page=${page}`;
export const refText = (refs: Ref[]) => ['u', 'w', 't'].map((s) => {
  const p = [...new Set(refs.filter((r) => r[0] === s).map((r) => ar(r[1])))];
  return p.length ? BOOKS[s].ref + p.join('، ') : '';
}).filter(Boolean).join('؛ ');
export function sources(b: Bab) {
  return ['u', 'w', 't'].map((s) => {
    const m = new Map<string, number>();
    for (const p of b.p) for (const x of p.s) if (Array.isArray(x)) for (const r of x[1]) if (r[0] === s) m.set(String(r[1]), r[2]);
    return { book: BOOKS[s], pages: [...m] };
  }).filter((x) => x.pages.length);
}
export const lessons = (b: Bab) => ([['الراجحي', 37008, b.r], ['أسامة سليمان', 37427, b.o], ['الخضير', 23745, b.k]] as const).filter((x) => x[2]);
