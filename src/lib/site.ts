import { getCollection, type CollectionEntry } from 'astro:content';

export const SECTIONS = [
  { id: 'hadith-authority', name: 'ഹദീസിന്റെ പ്രാമാണികത', blurb: 'ഹദീസും ബുദ്ധിയും, സ്വഹീഹുൽ ബുഖാരി, ഹദീസ് നിഷേധം' },
  { id: 'prophet', name: 'മുഹമ്മദ് നബി ﷺ', blurb: 'നബി ﷺ യെക്കുറിച്ചുള്ള തെറ്റിദ്ധാരണകളും അവയ്ക്കുള്ള മറുപടികളും' },
  { id: 'sihr', name: 'സിഹ്റിന്റെ ഹദീസ്', blurb: 'നബി ﷺ ക്ക് സിഹ്ർ ബാധിച്ചു എന്ന ഹദീസിനെതിരെയുള്ള വിമർശനങ്ങൾ', series: true },
  { id: 'women', name: 'സ്ത്രീകളും ഇസ്‌ലാമും', blurb: 'സ്ത്രീകളെക്കുറിച്ചുള്ള ഹദീസുകളിലെ ആരോപണങ്ങൾ' },
  { id: 'justice-law', name: 'നീതിയും നിയമങ്ങളും', blurb: 'ശിക്ഷാനിയമങ്ങൾ, യുദ്ധമുതൽ' },
  { id: 'quran', name: 'ഖുർആൻ', blurb: 'ഖുർആനിന്റെ സംരക്ഷണവുമായി ബന്ധപ്പെട്ട വിമർശനങ്ങൾ' },
  { id: 'prophets', name: 'പ്രവാചകന്മാർ', blurb: 'മുൻകാല പ്രവാചകന്മാരെക്കുറിച്ചുള്ള ഹദീസുകളിലെ ആരോപണങ്ങൾ' },
] as const;

export type Post = CollectionEntry<'posts'>;
export const base = import.meta.env.BASE_URL.replace(/\/$/, '');
export const url = (p: string) => `${base}${p}`;
export const postUrl = (p: Post) => url(`/posts/${p.id}/`);

// Named article series that run across a section. Their pages show the series name
// and a numbered list of all its articles, with no part numbers in titles.
export const SERIES: Record<string, string> = {
  'hadith-codification': 'ഹദീസ് ക്രോഡീകരണ ചരിത്രം',
  'bukhari-misconceptions': 'സ്വഹീഹുൽ ബുഖാരിയെക്കുറിച്ചുള്ള തെറ്റിദ്ധാരണകൾ',
};

// Every page that gets built, unlisted previews included.
export async function allPages() {
  const ps = await getCollection('posts', (p) => !p.data.draft && p.data.section !== 'about');
  return ps.sort((a, b) => b.data.pubDate.valueOf() - a.data.pubDate.valueOf());
}
// What readers see in lists, search, RSS and related articles: unlisted previews left out.
export async function allPosts() {
  return (await allPages()).filter((p) => !p.data.unlisted);
}
export function inSeries(posts: Post[], series: string) {
  return posts.filter((p) => p.data.series === series).sort((a, b) => (a.data.part ?? 0) - (b.data.part ?? 0));
}
export function inSection(posts: Post[], id: string) {
  const s = posts.filter((p) => p.data.section === id);
  return id === 'sihr'
    ? s.sort((a, b) => (a.data.part ?? 0) - (b.data.part ?? 0))
    : s.sort((a, b) => a.data.pubDate.valueOf() - b.data.pubDate.valueOf());
}
// Poster series, newest first. Numbers follow the order of publication.
export const POSTER_SERIES = 'ഹദീസ് വെളിച്ചം';
export type Poster = CollectionEntry<'posters'>;
export const posterUrl = (p: Poster) => url(`/posters/${p.id}/`);
export async function allPosterPages() {
  const ps = await getCollection('posters');
  return ps.sort((a, b) => b.data.pubDate.valueOf() - a.data.pubDate.valueOf() || b.id.localeCompare(a.id));
}
export async function allPosters() {
  return (await allPosterPages()).filter((p) => !p.data.unlisted);
}
const MONTHS = ['ജനുവരി','ഫെബ്രുവരി','മാർച്ച്','ഏപ്രിൽ','മേയ്','ജൂൺ','ജൂലൈ','ഓഗസ്റ്റ്','സെപ്റ്റംബർ','ഒക്ടോബർ','നവംബർ','ഡിസംബർ'];
export const mlDate = (d: Date) => `${d.getUTCDate()} ${MONTHS[d.getUTCMonth()]} ${d.getUTCFullYear()}`;
export function excerpt(body = '', n = 150) {
  const t = body.replace(/<[^>]+>/g, ' ').replace(/[*_#>`\[\]\\]|\(http[^)]*\)/g, ' ')
    .split('\n').map((l) => l.trim()).filter((l) => l.length > 40 && !/^(വിമർശനം|മറുപടി)\s*:?\s*$/.test(l))[0] ?? '';
  const s = t.replace(/\s+/g, ' ');
  return s.length > n ? s.slice(0, n).replace(/\s\S*$/, '') + '…' : s;
}
export const SOCIAL = {
  instagram: 'https://www.instagram.com/riwaya.blog',
  youtube: 'https://youtube.com/@riwayaconnect',
  facebook: 'https://www.facebook.com/profile.php?id=100085717183992',
  whatsapp: 'https://whatsapp.com/channel/0029Vb99ClT59PwMedniZy11',
};
