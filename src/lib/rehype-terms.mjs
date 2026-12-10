// Links the first occurrence of each glossary term in an article to the glossary,
// with a short definition for the pop-up. Whole words only; skips links, headings,
// code, diagrams and Arabic paragraphs.
import { TERMS } from '../data/glossary.ts';

const ML = /[ഀ-ൿ‌‍]/;
const SKIP = new Set(['a', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'code', 'pre', 'script', 'style', 'svg', 'figcaption']);
const rules = TERMS.filter((t) => t.match).map((t) => ({ t, re: new RegExp(`(?<![\\u0D00-\\u0D7F])(?:${t.match})`, 'u') }));

export default function rehypeTerms({ base = '' } = {}) {
  return (tree) => {
    for (const { t, re } of rules) {
      let done = false;
      const visit = (node) => {
        if (done || !node.children) return;
        for (let i = 0; i < node.children.length && !done; i++) {
          const c = node.children[i];
          if (c.type === 'element') {
            if (SKIP.has(c.tagName) || c.properties?.lang === 'ar' || c.properties?.dir === 'rtl') continue;
            visit(c);
          } else if (c.type === 'text') {
            const m = re.exec(c.value);
            if (!m) continue;
            let end = m.index + m[0].length;
            while (end < c.value.length && ML.test(c.value[end])) end++;   // keep the whole word together
            const before = c.value.slice(0, m.index), word = c.value.slice(m.index, end), after = c.value.slice(end);
            const link = {
              type: 'element', tagName: 'a',
              properties: { className: ['term'], href: `${base}/glossary/#${t.id}`, dataTerm: t.id, dataName: t.name, dataDef: t.short },
              children: [{ type: 'text', value: word }],
            };
            const parts = [];
            if (before) parts.push({ type: 'text', value: before });
            parts.push(link);
            if (after) parts.push({ type: 'text', value: after });
            node.children.splice(i, 1, ...parts);
            done = true;
          }
        }
      };
      visit(tree);
    }
  };
}
