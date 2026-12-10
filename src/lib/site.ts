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

export async function allPosts() {
  const ps = await getCollection('posts', (p) => !p.data.draft && p.data.section !== 'about');
  return ps.sort((a, b) => b.data.pubDate.valueOf() - a.data.pubDate.valueOf());
}
export function inSection(posts: Post[], id: string) {
  const s = posts.filter((p) => p.data.section === id);
  return id === 'sihr'
    ? s.sort((a, b) => (a.data.part ?? 0) - (b.data.part ?? 0))
    : s.sort((a, b) => a.data.pubDate.valueOf() - b.data.pubDate.valueOf());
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
