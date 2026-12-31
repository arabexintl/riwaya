// What the search box reads: kitab names, then one row per kitab (no anchor), bab heading (no label) and hadith: [anchor, kitab, label, text].
// The text that follows a bab heading has a row of its own, with a 1 at the end.
import { anchor, bare, books, hadiths, label, range } from '../../../lib/hadith';
export const getStaticPaths = () => books.map((book) => ({ params: { book: book.id }, props: { book } }));
export const GET = ({ props: { book } }: { props: { book: (typeof books)[number] } }) => new Response(JSON.stringify({
  kitabs: Object.fromEntries(book.kitabs.map((k) => [k.n, bare(k.t)])),
  rows: book.kitabs.flatMap((k) => [
    // in a musnad a page may bear the very heading of its one bab
    ...(book.musnad && k.b.some((b) => b.t === k.t) ? [] : [['', k.n, range(hadiths(k)), bare(k.t)]]),
    ...k.b.flatMap((b, i) => [
    ...(b.t ? [[`b${i}`, k.n, '', bare(b.t)]] : []),
    ...(b.x.length ? [[`b${i}`, k.n, '', bare(b.x.join(' ')), 1]] : []),
    ...b.h.map((h) => [anchor(h), k.n, label(h.n), bare(h.x.join(' '))]),
  ])]),
}), { headers: { 'Content-Type': 'application/json' } });
