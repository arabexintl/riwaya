// What the search box reads: kitab names, then one row per bab heading and per hadith: [anchor, kitab, label, text]
import { anchor, bare, books, label } from '../../../lib/hadith';
export const getStaticPaths = () => books.map((book) => ({ params: { book: book.id }, props: { book } }));
export const GET = ({ props: { book } }: { props: { book: (typeof books)[number] } }) => new Response(JSON.stringify({
  kitabs: Object.fromEntries(book.kitabs.map((k) => [k.n, bare(k.t)])),
  rows: book.kitabs.flatMap((k) => k.b.flatMap((b, i) => [
    ...(b.t ? [[`b${i}`, k.n, '', bare([b.t, ...b.x].join(' '))]] : []),
    ...b.h.map((h) => [anchor(h), k.n, label(h.n), bare(h.x.join(' '))]),
  ])),
}), { headers: { 'Content-Type': 'application/json' } });
