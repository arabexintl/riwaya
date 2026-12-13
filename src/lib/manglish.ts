// Manglish (Malayalam typed in English letters) search support.
// Both the article text (converted from Malayalam) and the reader's query go through
// the same loose `norm()` so that "hadees", "hadis", "hadeesu" all meet ഹദീസ്.

const V: Record<string, string> = {
  'അ': 'a', 'ആ': 'aa', 'ഇ': 'i', 'ഈ': 'ee', 'ഉ': 'u', 'ഊ': 'oo', 'ഋ': 'ru',
  'എ': 'e', 'ഏ': 'e', 'ഐ': 'ai', 'ഒ': 'o', 'ഓ': 'o', 'ഔ': 'au',
};
const S: Record<string, string> = {
  'ാ': 'aa', 'ി': 'i', 'ീ': 'ee', 'ു': 'u', 'ൂ': 'oo', 'ൃ': 'ru', 'െ': 'e', 'േ': 'e',
  'ൈ': 'ai', 'ൊ': 'o', 'ോ': 'o', 'ൌ': 'au', 'ൗ': 'au',
};
const C: Record<string, string> = {
  'ക': 'k', 'ഖ': 'kh', 'ഗ': 'g', 'ഘ': 'gh', 'ങ': 'ng', 'ച': 'ch', 'ഛ': 'chh', 'ജ': 'j', 'ഝ': 'jh', 'ഞ': 'nj',
  'ട': 't', 'ഠ': 'th', 'ഡ': 'd', 'ഢ': 'dh', 'ണ': 'n', 'ത': 'th', 'ഥ': 'th', 'ദ': 'd', 'ധ': 'dh', 'ന': 'n',
  'പ': 'p', 'ഫ': 'f', 'ബ': 'b', 'ഭ': 'bh', 'മ': 'm', 'യ': 'y', 'ര': 'r', 'റ': 'r', 'ല': 'l', 'ള': 'l',
  'ഴ': 'zh', 'വ': 'v', 'ശ': 'sh', 'ഷ': 'sh', 'സ': 's', 'ഹ': 'h',
};
const CHILLU: Record<string, string> = { 'ൺ': 'n', 'ൻ': 'n', 'ർ': 'r', 'ൽ': 'l', 'ൾ': 'l', 'ൿ': 'k' };

export function mlToLatin(word: string): string {
  const w = word.replace(/[‌‍]/g, '').replace(/റ്റ/g, 'ട്ട').replace(/ന്റ/g, 'ന്ട');
  let out = '';
  for (let i = 0; i < w.length; i++) {
    const ch = w[i], nx = w[i + 1];
    if (V[ch]) out += V[ch];
    else if (C[ch]) {
      out += C[ch];
      if (nx === '്') { i++; }
      else if (nx && S[nx]) { out += S[nx]; i++; }
      else out += 'a';
    }
    else if (CHILLU[ch]) out += CHILLU[ch];
    else if (ch === 'ം') out += 'm';
    else if (ch === 'ഃ') out += 'h';
    else if (/[a-z0-9]/i.test(ch)) out += ch.toLowerCase();
  }
  return out;
}

/** Loose spelling key shared by the index and the query. */
export function norm(latin: string): string {
  let s = latin.toLowerCase().replace(/[^a-z]/g, '');
  if (!s) return '';
  s = s
    .replace(/zh/g, 'l').replace(/x/g, 'ks').replace(/q/g, 'k').replace(/w/g, 'v').replace(/z/g, 's')
    .replace(/ph|f/g, 'p').replace(/sh/g, 's').replace(/sv/g, 's').replace(/chh|ch|c/g, 'k').replace(/kh/g, 'k')
    .replace(/gh/g, 'g').replace(/th/g, 't').replace(/dh/g, 'd').replace(/bh/g, 'b').replace(/jh/g, 'j')
    .replace(/nj|ng/g, 'n');
  const first = s[0];
  s = first + s.slice(1).replace(/h/g, '');           // h only counts at the start
  s = s.replace(/ee|e|y(?=[aiou])/g, 'i').replace(/oo|o/g, 'u').replace(/aa/g, 'a');
  s = s.replace(/(.)\1+/g, '$1');                      // tt -> t, ll -> l
  if (s.length > 3) s = s.replace(/[ua]$/, '');        // hadeesu / hadeesa -> hadis
  return s;
}

/** Hidden search keys for a whole article. */
export function manglishKeys(text: string): string {
  const words = text.match(/[ഀ-ൿ‌‍]+/g) ?? [];
  const keys = new Set<string>();
  for (const w of words) {
    const k = norm(mlToLatin(w));
    if (k.length >= 2) keys.add(k);
  }
  return [...keys].join(' ');
}

/** Rough reading time in minutes (Malayalam reads slower than English). */
export function readingMinutes(text: string): number {
  const words = (text.replace(/<[^>]+>/g, ' ').match(/\S+/g) ?? []).length;
  return Math.max(1, Math.round(words / 130));
}
