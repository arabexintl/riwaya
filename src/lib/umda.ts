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
export const BOOKS = {
  u: { id: 10908, ref: 'العدة ص ' },
  w: { id: 145206, ref: 'وبل الغمامة ' },
  t: { id: 151, ref: 'ابن تيمية ' },
};
export const ar = (x: string | number) => String(x).replace(/\d/g, (c) => '٠١٢٣٤٥٦٧٨٩'[+c]);
export const turath = (book: number, page: number) => `https://app.turath.io/book/${book}?page=${page}`;
// One line of sources for a paragraph: each book once, with its linked pages.
export const paraSources = (p: Para) => (['u', 'w', 't'] as const).map((k) => {
  const m = new Map<string, number>();
  for (const x of p.s) if (Array.isArray(x)) for (const r of x[1]) if (r[0] === k) m.set(String(r[1]), r[2]);
  return { ...BOOKS[k], pages: [...m] };
}).filter((x) => x.pages.length);
export const lessons = (b: Bab) => ([['الراجحي', 37008, b.r], ['أسامة سليمان', 37427, b.o], ['الخضير', 23745, b.k]] as const).filter((x) => x[2]);
