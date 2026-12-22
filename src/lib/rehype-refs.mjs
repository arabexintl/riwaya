// Turns bracketed source references in articles, e.g. "(ബുഖാരി: 113, അഹ്മദ്: 7389)" or
// "(അന്നഹ്ൽ 16:64)", into a small book icon. Tapping it shows the reference in a popover
// (script in Base.astro). The text stays in the page for search, screen readers and the PDF.
const REF = /\(((?:[^()\n]|\([^()\n]{1,60}\)){2,900})\)/g;
const DIGIT = /[0-9٠-٩൦-൯]/;
const MARK = /[:：/]|പേ\.|പേജ്|നമ്പർ|ബുഖാരി|മുസ്‌?ലിം|അഹ്മദ്|അബൂ ?ദാവൂദ്|തിർമിദി|നസാഈ|ഇബ്നു മാജ|ബൈഹഖ|ദാരിമി|البخاري|مسلم|صحيح|أخرجه|الصفحة|المجلد|ص ?[0-9٠-٩]/;
const SKIP = new Set(['a', 'h1', 'h2', 'h3', 'h4', 'code', 'pre', 'figure', 'svg', 'button', 'script', 'style', 'title']);
// A bracket with only a book or collection name and no number, e.g. "(ബുഖാരി)" or
// "(أخرجه أحمد)", counts only where it closes a sentence or quotation, so that names in
// running text such as "(ഇമാം ബുഖാരി)" stay as they are.
const NAME = /ബുഖാരി|മുസ്‌?ലിം|അഹ്മദ്|അബൂ ?ദാവൂദ്|തിർമിദി|നസാഈ|ഇബ്നു ?മാജ|ഹിബ്ബാൻ|ഹാക്കിം|ഹാകിം|ദാറഖുത്വ്നി|ബൈഹഖ|ദാരിമി|ത്വബറാനി|തഫ്സീർ|ബിദായ|ത്വബ(?:ക്ക|ഖ)ാത|മുഖദ്ദിമ|മുഖവുര|മൌഖിഫ|മൗഖിഫ|أخرجه|رواه|صحيح|سنن|مسند|البخاري|مسلم|الترمذي|النسائي|ابن ماجه|أبو داود|فتح الباري|هدي الساري|تفسير/;
const NOT_NAME = /ബുഖാരിയി|മുസ്‌?ലിമി|പോലെ/;
const ENDS_BEFORE = /(?:^|[.!?؟”"'’»]|اهـ)\s*$/;
const ENDS_AFTER = /^\s*(?:[.،,;]|$)/;
const isRef = (s, before = '', after = '') =>
  (DIGIT.test(s) && MARK.test(s)) || (NAME.test(s) && !NOT_NAME.test(s) && (ENDS_BEFORE.test(before) || ENDS_AFTER.test(after)));

const icon = {
  type: 'element', tagName: 'svg',
  properties: { viewBox: '0 0 24 24', width: 14, height: 14, fill: 'none', stroke: 'currentColor', strokeWidth: 2, strokeLinecap: 'round', strokeLinejoin: 'round', ariaHidden: 'true' },
  children: [
    { type: 'element', tagName: 'path', properties: { d: 'M2 5h6a4 4 0 0 1 4 4v11a3 3 0 0 0-3-3H2z' }, children: [] },
    { type: 'element', tagName: 'path', properties: { d: 'M22 5h-6a4 4 0 0 0-4 4v11a3 3 0 0 1 3-3h7z' }, children: [] },
  ],
};

const refNode = (inner) => ({
  type: 'element', tagName: 'span', properties: { className: ['ref'] },
  children: [
    { type: 'element', tagName: 'button', properties: { type: 'button', className: ['ref-btn'], ariaLabel: 'അവലംബം', ariaExpanded: 'false' }, children: [structuredClone(icon)] },
    { type: 'element', tagName: 'span', properties: { className: ['ref-text'] }, children: [{ type: 'text', value: `(${inner})` }] },
  ],
});

export default function rehypeRefs() {
  return (tree) => {
    const walk = (node) => {
      if (!node.children) return;
      if (node.type === 'element' && SKIP.has(node.tagName)) return;
      const out = [];
      for (const child of node.children) {
        if (child.type !== 'text' || !child.value.includes('(')) { walk(child); out.push(child); continue; }
        let last = 0; const v = child.value;
        for (const m of v.matchAll(REF)) {
          if (!isRef(m[1], v.slice(last, m.index), v.slice(m.index + m[0].length))) continue;
          if (m.index > last) out.push({ type: 'text', value: v.slice(last, m.index).replace(/\s+$/, '') });
          out.push(refNode(m[1].trim()));
          last = m.index + m[0].length;
        }
        if (last === 0) out.push(child);
        else if (last < v.length) out.push({ type: 'text', value: v.slice(last) });
      }
      node.children = out;
    };
    walk(tree);
  };
}
