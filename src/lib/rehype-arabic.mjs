// Marks paragraphs that are mostly Arabic as RTL so they render in Amiri, right-aligned.
const AR = /[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿]/g;
const LETTER = /[\p{L}]/gu;
const text = (n) => n.type === 'text' ? n.value : (n.children || []).map(text).join('');
export default function rehypeArabic() {
  return (tree) => {
    const walk = (node) => {
      if (node.type === 'element' && ['p', 'blockquote', 'li', 'h2', 'h3', 'h4'].includes(node.tagName)) {
        const t = text(node);
        const ar = (t.match(AR) || []).length, all = (t.match(LETTER) || []).length;
        if (all > 0 && ar / all > 0.6) {
          node.properties = { ...node.properties, dir: 'rtl', lang: 'ar', className: ['ar'] };
        }
      }
      (node.children || []).forEach(walk);
    };
    walk(tree);
  };
}
