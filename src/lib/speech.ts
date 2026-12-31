// Which words of a hadith are the Prophet's own ﷺ. The digital copies put «» or "" around the matn whoever is speaking,
// so the marks alone do not tell. A quotation counts only when the words before it name him as the speaker, or when it
// is his answer in a dialogue with him; where the text leaves that open, nothing is marked.
const BARE = /[\u064b-\u0652\u0670\u0640]/;
const SL = ' صلى الله عليه (?:وآله )?وسلم';
const P = `(?:رسول الله|النبي|نبي الله|نبيكم|أبا القاسم|أبو القاسم)${SL}`;
const SAY = '(?:قال|يقول|فقال|وقال|فيقول|ويقول)';
const ANY_SAY = /(?<![ء-ي])(?:[وف]?(?:قال|قالت|قالوا|قالا|قلت|قلنا|يقول|يقولون|تقول|قيل|أقول|نادى|سأل|سألت|سأله|سألته|سألوه|سألوا|سألنا))(?![ء-ي])/g;
// what may stand between the verb and the words: to whom, when, where
const ADDR = `(?: (?:لي|له|لها|لنا|لهم|لهما|لهن|إلي|إليه|ذات|يوم|يومئذ|يوما|ليلة|حين|مرة|أيضا|ثلاثا|مرتين|بيده|بإصبعه|بأصبعه|هكذا|في|على|المنبر|وهو|عند|عام|حجة|الوداع|خيبر|الفتح|بدر|أحد|حنين|الأحزاب|الخندق|الجمعة|النحر|عرفة|موته|مرضه|خطبته|سجوده|ركوعه|صلاته|لأصحابه|لأزواجه|لنسائه|لرجل|للرجل|لأبي|لابن|لعبد|لعلي|لعمر|لعائشة|لفاطمة|لبلال|لمعاذ|للنساء|للناس|للأنصار|لأهل|الله|بكر|ذر|موسى|مسعود|عباس|عمر|الرحمن|قائم|جالس|يخطب|الذي|لم|يقم|منه|يعني|فيما|يحكي|يروي|يرويه|عن|ربه|عز|وجل|تبارك|وتعالى)){0,7}`;
const END = '[ :،]*$';
// he speaks: «سمعت رسول الله يقول:», «أن النبي مر بقبرين فقال:» with nobody else entering in between
const SUBJECT = new RegExp(`(?:^|[^ء-ي])(?:عن|[وفل]?أن|[وف]?إن|بأن|[وف]?سمعت|يأثر عن|سمع|سمعنا|سمعوا|سمعا|رأيت|كان|وكان|فكان|بينا|بينما|ثم إن|خرج|خرج علينا|خطب|خطبنا|قام|قام فينا|دخل|دخل علي|دخل علينا|مر|مر بي|لقيني|دعاني|بعثني|أخذ|نظر|جاء|أتانا|وجد|قدم|رآني|أقبل|فخرج|فقام|فدخل|فنظر|فأقبل|فجاء|فالتفت|فرفع|فضحك|فغضب|فسكت|فأتاني|فلقيني|فدعا|صلى بنا|فصلى|انصرف|فانصرف|حدثنا|حدثني|علمني|علمنا|أوصاني|سئل|وسئل|فسئل|سألت|سألنا|فسألت|سألوا|فسألوا|أتيت|أتينا|فأتيت|فأتينا|دخلت على|دخلنا على|جئت|جئنا|فجئت|لقيت|ذكر ل|فذكر|فذكرت|كنت مع|كنا مع|كنا عند|كنت عند|جلوس عند|جلوسا عند|قعودا عند|خرجنا مع|خرجت مع|غزونا مع|إلى جنب|[وف]?(?:جلس|قعد|كساني|كساها|كساه|استنشدني|أردفني|ضرب|كتب|أعطى|أعطاني|أعطانا|بعث|أرسل|استقبل|استقبلنا|أبصر|رأى|رآه|رآها|لبث|أهل|ركع|سجد|توضأ|رقد|نام|استيقظ|رفع|أشار|أومأ|مكث|نزل|رجع|سلم|قرأ|تلا|حمد|تبسم|ركب|مشى|غزا|قسم|تزوج|تزوجني|صعد|وقف|اعتكف|حج|طاف|استعمل|أفاض|دفع|بزق|تفل|مسح|زار|زارنا|عاد|عادني|يعودني|وعظنا|سكت|قضى|خلا|مضى|انتهى|اضطجع|اتكأ|تنخم|أشرف|شهد|سار|صلى|خرج|دخل|قام|دعا|دعاه|دعاها|دعاهم|لقيه|عرض|ذبح|نحر|أمر|نهى|حاصر|افتتح|فتح|تناول|أدخل|وضع|بسط|جعل|أخبرني|أخبرنا|حدثهم|أمرني|أمرنا|نهاني|نهانا)) ?${P}([^«»"]{0,170}?)(?:^|[ ،])(?:أنه |ثم )?${SAY}${ADDR}${END}`);
const NAMED = new RegExp(`(?:^|[^ء-ي])[وف]?(?:قال|يقول)(?: (?:لي|له|لها|لنا|لهم|لهما|لهن|يومئذ))? ${P}([^«»"؟.]{0,60})$`);
const FROM = new RegExp(`(?:^|[^ء-ي])(?:عن|به) ${P}(?: (?:مثله|نحوه|يعني|فيما|في|هذا|الحديث)){0,3}${END}`);
const RAISED = /(?:^|[^ء-ي])(?:رفعه|يرفعه|يرفعه إلى النبي صلى الله عليه وسلم|رفع الحديث|رواية|يبلغ به)[ :،]*$/;
const OTHERS = /(?<![ء-ي])(?:[وف]?(?:رجل|رجلا|رجلان|امرأة|أعرابي|أعرابيا|جبريل|ناس|ناسا|قوم|عمر|أبو|أبا|ابن|فلان|علي|عثمان|عائشة|فاطمة|معاذ|بلال|سعد|الناس|يهودي|يهود|غلام|جارية|جاءه|جاءته|أتاه|أتته|أتي|لقيه|سأله|سألته|سألوه|فأخبره|فأخبرته|أخبره|وأبو|وأبي))(?![ء-ي])/;
const TURN = new RegExp(`(?:^|[ ،؟.!])(?:ثم )?[وف]?(?:قال|يقول)(?: (?:لي|له|لها|لنا|لهم|لهما|لهن|رسول الله${SL}|النبي${SL}))?${END}`);
const WRONG = new RegExp(`^[ :،]*(?:يا (?:رسول|نبي) الله|يا محمد|يا أبا القاسم|أن(?:ه|ها|هم)? |كان |كنا |كنت مع|كانوا |رأيت (?:رسول|النبي)|نهى |أمر(?:نا|ني|هم|ه)? |قضى |سألت |سئل |جاء رجل|أتى |أتيت |خرجنا |لما نزلت |قلت|صلى رسول|توضأ (?:رسول|النبي))`);
// a narrator speaks here, whoever is named before
const NARRATED = new RegExp(`^[ :،]*(?:يا (?:رسول|نبي) الله|أن(?:ه|ها|هم)? )|(?<!عن |صحب |أن أصحاب |يا )${P}`);
const NOT_HIS = /(?<![ء-ي])[وف]?(?:قالت|قالوا|قالا|قلت|قلنا|تقول|نقول|أقول|يقولون)(?: [ء-ي]+){0,3}[ :،]*$/;

// a remark set between dashes inside his words: a narrator's doubt, another narrator's wording, a gesture described
const REMARK = new RegExp('^(?:(?:ثم |فلا |لا |[وف])?(?:'
  + '(?:قال|قالها|قالت|قالا|يقول|يقولها|يقوله)(?! الله| ربكم| ربي| تعالى)|قلنا|قيل ل|زاد|أحسب|أراه|أظن|حسبت|شك|الشك|(?:لا |فلا )?(?:أدري|يدري)|ربما قال|لعله قال|كذا قال|ذكر|نسيت ما قال|زعم|سمعت|'
  + 'أشار|يشير|أومأ|عقد|جمع|ضم|صوب|فرج يديه|رفع يديه|قبض أصابعه|نصب إصبع|وصف سفيان|جعل ابن|أسر كلمة|قطع هناد|قرأ|يقرؤه|في (?:حديث|رواية)|لم (?:يقل|يحفظ|يذكر)|الله أعلم أقال|أكثر لفظ)'
  + '|(?:يعني|تعني|يريد|كأنه يعني)(?![ء-ي])|أي(?::| عشاء| كافر)|أو (?:قال|كما قال|كلمة نحو|ذكر)|حتى (?:ذكر|عدها)|إلى قوله|(?:ثلاثا?|مرتين)(?: مرات| مرار| أو ثلاثا)?$|في الثالثة|ومرة أخرى|شعبة|عطاء لا|أبو بكر نسيه|نسبه إلى|مهجى|ك ف ر|ليست (?:هذه )?عن|يسميه باسمه|صلى الله عليه وسلم$|فبدأ به|وجلس وكان متكئا|لعم حفصة|والخبل:|والعنان:|وهو القدح|وهو قدحه|فضرب بها على يده|كان مسترضعا في|لعمود الصبح|للاسم الذي سمع|الإبهام والتي تليها|من بين يديه ومن خلفه وعن يمينه|فيسميه|ثم تسميه بعينه|حتى بلغ|وهي (?:الجحفة|الأوثان)|مسجد قباء$|لمحمد صلى|مثل الجزور، ثم نزلهم)');
const DOUBT = /(?<![ء-ي])(?:شك|الشك|الشاك|يشك|نشك|لا أدري|لا ندري|أو نحو هذا|إحدى الكلمتين)(?![ء-ي])/;
/** the parts of his words that are not his: such remarks, and the references to verses */
function remarks(said: string, from: number): Span[] {
  const out: Span[] = [];
  for (const m of said.matchAll(/(?<=^|[\s«"،:\]}])[-–—] ?([^-–—«»]{2,170}?) ?[-–—](?=[\s،.؛:»"]|$)|\[[^\d[\]]{1,14}: \d+\]/g))
    if (!m[1] || REMARK.test(m[1]) || (m[1].length < 90 && DOUBT.test(m[1]))) out.push({ from: from + m.index, to: from + m.index + m[0].length - 1 });
  return out;
}

interface Span { from: number; to: number; }
/** the quotations of a paragraph: «» , and "" where the marks pair up */
function spans(s: string): Span[] {
  const out: Span[] = []; const plain: number[] = []; let open = -1;
  for (let i = 0; i < s.length; i++) {
    if (s[i] === '«') open = i;
    else if (s[i] === '»' && open >= 0) { out.push({ from: open, to: i }); open = -1; }
    else if (s[i] === '"') plain.push(i);
  }
  if (open >= 0) out.push({ from: open, to: s.length - 1 }); // the closing mark is missing
  if (plain.length % 2 === 0) for (let i = 0; i < plain.length; i += 2) out.push({ from: plain[i], to: plain[i + 1] });
  return out.sort((a, b) => a.from - b.from || b.to - a.to);
}
const his = (before: string, last: { his: boolean; end: number } | null, said: string): boolean => {
  if (NOT_HIS.test(before)) return false;
  const named = before.match(NAMED);
  if (NARRATED.test(said)) return false;
  if (named) return !(named[1].match(ANY_SAY)?.length) && !/(?:^| )(?:عن|بن|أنه|أن|من|كما|ذلك|مثل)(?: |$)/.test(named[1].replace(/ (?:عن ربه|عن الله)/, ''));
  if (FROM.test(before) || RAISED.test(before)) return true;
  const lastP = [...before.matchAll(new RegExp(P, 'g'))].pop();
  const near = lastP ? before.slice(Math.max(0, lastP.index - 30)) : '';
  const sub = near.match(SUBJECT);
  // «tell me something from him: where did he pray? He said:» is the narrator's answer
  if (sub && !(sub[1].includes('؟') && /(?:^|[^ء-ي])عن $/.test(near.slice(0, 30)))) {
    const between = sub[1];
    if (!between.match(ANY_SAY) && !OTHERS.test(between) && (between.length < 25 || !WRONG.test(said))) return true;
  }
  if (WRONG.test(said)) return false;
  if (!TURN.test(before)) return false;
  if (new RegExp(`(?:قال|يقول)(?: \\S+)? ${P}${END}`).test(before)) return true;
  // an answer: after a question that calls him, or after his own words and somebody's reply to them
  const turn = before.search(TURN);
  const call = Math.max(before.lastIndexOf('يا رسول الله', turn), before.lastIndexOf('يا نبي الله', turn), before.lastIndexOf('يا محمد', turn));
  if (call >= 0 && (!last?.his || call > last.end)) {
    const since = before.slice(call, turn);
    if (since.length < 400 && !since.match(ANY_SAY)) return true;
  }
  if (last?.his) {
    const since = before.slice(last.end + 1);
    if (/^[ ،.]*(?:ثم قال|وقال)(?: (?:لي|له|لها|لنا|لهم))?[ :،]*$/.test(since)) return true;
    const heard = since.slice(0, since.search(TURN)); const says = heard.match(ANY_SAY) ?? [];
    if (since.length < 300 && !OTHERS.test(heard) && says.length && says.length < 4 && /قلت|قلنا|قالوا|قيل|قالت/.test(says[says.length - 1])) return true;
  }
  return false;
};

/** the paragraph in pieces; true: the Prophet's words ﷺ, with the marks around them */
export function speech(text: string): [string, boolean][] {
  let s = ''; const at: number[] = [];
  for (let i = 0; i < text.length; i++) if (!BARE.test(text[i])) { s += text[i]; at.push(i); }
  at.push(text.length);
  const found: Span[] = []; let last: { his: boolean; end: number } | null = null; let done = -1;
  const all = spans(s);
  for (const q of all) {
    if (q.from < done) continue;
    const yes = his(s.slice(0, q.from), last, s.slice(q.from + 1, q.to));
    const holds = all.some((r) => r.from > q.from && r.to < q.to);
    if (yes) { found.push(q); done = q.to; last = { his: true, end: q.to }; } else if (!holds) last = { his: false, end: q.to };
  }
  // words of his that carry no marks and run to the end of the paragraph or of the quotation around them
  const lead = new RegExp(`(?<![ء-ي])(?:(?:عن|أن|إن|سمعت|سمع) ${P}(?: أنه)? (?:قال|يقول)|[وف]?قال(?: (?:لي|له|لها|لنا|لهم))? ${P})(?: (?:لي|له|لها|لنا|لهم))? ?:? `, 'g');
  for (let m; (m = lead.exec(s));) {
    let from = m.index + m[0].length;
    if (s[from] === '"' && s.indexOf('"', from + 1) < 0) from++; // the closing mark is missing
    if (found.some((q) => q.from <= from && q.to >= from)) continue;
    const outer = all.filter((q) => q.from < m!.index && q.to > from).sort((a, b) => b.from - a.from)[0];
    const to = outer ? outer.to : s.length; const said = s.slice(from, to);
    if (!said.trim() || /[«»"]/.test(said) || said.match(ANY_SAY) || NARRATED.test(said) || said.length > 700) continue;
    if (/(?<![ء-ي])(?:حدثنا|حدثني|أخبرنا|أخبرني|رواه|وفي الباب|هذا حديث|الحديث|بمثله|بمعناه|بمعنى|معناه|مثله|نحوه|بنحوه|يعني|مثل حديث|بهذا|ثم |فلما |فقام|فخرج|فنزل|فأنزل|رضي الله)(?![ء-ي])/.test(said)) continue;
    found.push({ from, to: to - 1 });
  }
  // his words on rising from the bow, told inside a description of his prayer
  for (const m of s.matchAll(/(?<![ء-ي])[وف]?(?:قال|يقول) ?:? (سمع الله لمن حمده(?:،? (?:اللهم )?ربنا و?لك الحمد)?)/g)) {
    const from = m.index + m[0].length - m[1].length;
    if (found.some((q) => q.from <= from && q.to >= from)) continue;
    const before = s.slice(0, m.index); const p = [...before.matchAll(new RegExp(P, 'g'))].pop();
    if (p && m.index - p.index < 260 && !before.slice(p.index).match(ANY_SAY) && !/(?:لكم|بكم|لنا|أحدكم|الإمام)/.test(before.slice(p.index))) found.push({ from, to: from + m[1].length - 1 });
  }
  if (!found.length) return [[text, false]];
  const out: [string, boolean][] = []; let p = 0;
  for (const q of found.sort((a, b) => a.from - b.from)) {
    const a = at[q.from], b = at[q.to + 1];
    if (a > p) out.push([text.slice(p, a), false]);
    p = a;
    for (const c of remarks(s.slice(q.from, q.to + 1), q.from)) {
      if (at[c.from] > p) out.push([text.slice(p, at[c.from]), true]);
      out.push([text.slice(at[c.from], at[c.to + 1]), false]); p = at[c.to + 1];
    }
    if (b > p) out.push([text.slice(p, b), true]);
    p = b;
  }
  if (p < text.length) out.push([text.slice(p), false]);
  return out;
}
