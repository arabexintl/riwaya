// 1) Marks paragraphs that are mostly Arabic as RTL (rendered in Amiri).
// 2) Wraps the "വിമർശനം" / "ചോദ്യം" part of an article in a highlighted claim box.
const AR = /[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿]/g;
const LETTER = /[\p{L}]/gu;
const CLAIM = ['വിമർശനം', 'ചോദ്യം'];
const text = (n) => n.type === 'text' ? n.value : (n.children || []).map(text).join('');

export default function rehypeArabic() {
  return (tree) => {
    const walk = (node) => {
      // A blockquote or list item that holds paragraphs is judged paragraph by paragraph,
      // so an Arabic verse and its Malayalam translation in one quote each get their own direction.
      const hasBlocks = (node.children || []).some((c) => c.type === 'element' && ['p', 'ul', 'ol', 'blockquote'].includes(c.tagName));
      if (node.type === 'element' && ['p', 'blockquote', 'li', 'h2', 'h3', 'h4'].includes(node.tagName) && !(hasBlocks && ['blockquote', 'li'].includes(node.tagName))) {
        const t = text(node).replace(/\((?:«|﴿)(?:[^()\n]|\([^()\n]{1,60}\)){2,900}\)/g, (r) => r.includes(' — ') ? '' : r);
        const ar = (t.match(AR) || []).length, all = (t.match(LETTER) || []).length;
        if (all > 0 && ar / all > 0.6) node.properties = { ...node.properties, dir: 'rtl', lang: 'ar', className: ['ar'] };
      }
      (node.children || []).forEach(walk);
    };
    walk(tree);

    const kids = tree.children;
    const out = [];
    for (let i = 0; i < kids.length; i++) {
      const n = kids[i];
      const isH2 = (x) => x.type === 'element' && x.tagName === 'h2';
      if (isH2(n) && CLAIM.includes(text(n).trim())) {
        n.properties = { ...n.properties, className: ['claim-label'] };
        const box = { type: 'element', tagName: 'aside', properties: { className: ['claim'], ariaLabel: text(n).trim() }, children: [n] };
        while (i + 1 < kids.length && !isH2(kids[i + 1])) box.children.push(kids[++i]);
        out.push(box);
      } else {
        if (isH2(n) && text(n).trim() === 'മറുപടി') n.properties = { ...n.properties, className: ['reply-label'] };
        out.push(n);
      }
    }
    tree.children = out;
  };
}
