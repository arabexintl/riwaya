// The hadith library under /hadith/. Text files are made by scripts/hadith/; see README.
import { existsSync, readFileSync, readdirSync } from 'node:fs';

/** n: every number the hadith carries in print (some hadiths carry two or more).
 *  In a book whose print gives all routes of a hadith one number (Muslim): a: the anchor of an entry whose n has come before; s: its number within the kitab */
export interface Hadith { n: number[]; s?: number; a?: string; x: string[] }
/** t: the bab heading, empty when the text comes before the first bab; x: what follows the heading before its first hadith */
/** p: in a long musnad of one Companion, the number of this part of 50 (then t is empty) */
export interface Bab { p?: number; t: string; x: string[]; h: Hadith[] }
/** g: the musnad this page belongs to, in a book that goes by Companions */
export interface Kitab { g?: string; n: number; t: string; b: Bab[] }
export interface Source { label: string; text: string; href: string; licence: string; licenceHref: string }
/** notes: how the text was checked, shown on the book page; also: other places of a hadith, first number → first numbers, made by scripts/hadith/parallels.py (empty for a book without that file) */
/** rulings: number (or anchor) → a later scholar's ruling, made by scripts/hadith/albani.py (the four Sunan) and editors.py (Darimi, Ahmad); ruledBy: whose */
/** musnad: goes by Companions, not by kitabs and babs; n of a kitab is then only the number of a page */
/** split: the print numbers the hadiths anew in every kitab */
export interface Book { split?: true; musnad?: true; id: string; name: string; ar: string; author: string; years: string; edition: string; notes: string[]; sources: Source[]; kitabs: Kitab[]; also: Record<string, number[]>; rulings: Record<string, string>; ruledBy?: string }

const ALBANI = (book: string) => `حكم الألباني المذكور تحت الحديث ليس من أصل الكتاب، بل هو للشيخ محمد ناصر الدين الألباني في «${book}»، نُقل آليًّا من نسخة رقمية بعد مطابقة ألفاظ الحديث، واقتُصر على الحكم دون الإحالات إلى سائر كتبه. وما لم نجد له فيه حكمًا تُرك بلا ذكر.`;

const BOOKS: Omit<Book, 'kitabs' | 'also' | 'rulings' | 'ruledBy'>[] = [
  {
    id: 'bukhari', name: 'സ്വഹീഹുൽ ബുഖാരി', ar: 'صحيح البخاري', author: 'الإمام محمد بن إسماعيل البخاري',
    years: '194–256', edition: 'نسخة رقمية قديمة من المكتبة الشاملة على ترتيب الطبعة السلطانية (بولاق، 1311–1313هـ) في مصورة دار طوق النجاة (1422هـ)، بترقيم محمد فؤاد عبد الباقي. وتخالف المطبوع في ألفاظ يسيرة، وأكثرها في كتاب التفسير؛ فليُرجع إلى المطبوع عند النقل.',
    notes: [
      'قوبلت الأحاديث وتراجم الأبواب آليًّا على نسختين رقميتين أخريين، فما اتفقتا فيه على خلاف نسختنا أُخذ به في الغالب، مع مراجعة عيِّنة من المواضع على نص السلطانية وعلى اثنتي عشرة صفحة من صور المطبوع. وليست هذه مقابلة تامة على المطبوع، فقد بقيت مواضع تخالفه، ومنها ما هو من روايات الهامش.',
      'المواضع الأخرى المذكورة تحت الأحاديث استُخرجت آليًّا بتقارب الألفاظ واتحاد الصحابي، وقد يفوتها بعض المواضع.',
    ],
    sources: [
      { label: 'النص', text: 'OpenITI, Shamela0001681', href: 'https://github.com/OpenITI/0275AH', licence: 'CC BY-NC-SA 4.0', licenceHref: 'https://creativecommons.org/licenses/by-nc-sa/4.0/' },
      { label: 'التشكيل', text: 'Open-Hadith-Data', href: 'https://github.com/mhashim6/Open-Hadith-Data', licence: 'ODbL 1.0', licenceHref: 'https://opendatacommons.org/licenses/odbl/1.0/' },
    ],
  },
  {
    id: 'abu-dawud', name: 'സുനനു അബീദാവൂദ്', ar: 'سنن أبي داود', author: 'الإمام أبو داود سليمان بن الأشعث السجستاني',
    years: '202–275', edition: 'نسخة رقمية من المكتبة الشاملة على ترتيب الطبعة التي حققها محمد محيي الدين عبد الحميد (المكتبة العصرية، صيدا – بيروت، 4 أجزاء) وبترقيمه.',
    notes: [
      'هذه نسخة أولية لم تُقابل على صور المطبوع؛ فليُرجع إلى المطبوع عند النقل.',
      'قوبلت آليًّا على أربع نسخ رقمية أخرى، ولم يُغيَّر نصها إلا حيث اتفقت الأربع على خلافه: في كلمات ساقطة أو متصلة أو منفصلة، وفي تصحيفات ظاهرة رُوجعت واحدًا واحدًا. وأُصلحت معها سقطات طباعية يسيرة في النسخة الرقمية. وما سوى ذلك من اختلاف الألفاظ تُرك على ما في هذه النسخة.',
      'ليس كل ما في السنن صحيحًا، وكلام أبي داود على الأحاديث باقٍ في مواضعه.',
      ALBANI('صحيح وضعيف سنن أبي داود'),
    ],
    sources: [
      { label: 'النص', text: 'OpenITI, Shamela0001726', href: 'https://github.com/OpenITI/0275AH', licence: 'CC BY-NC-SA 4.0', licenceHref: 'https://creativecommons.org/licenses/by-nc-sa/4.0/' },
      { label: 'التشكيل', text: 'Open-Hadith-Data', href: 'https://github.com/mhashim6/Open-Hadith-Data', licence: 'ODbL 1.0', licenceHref: 'https://opendatacommons.org/licenses/odbl/1.0/' },
    ],
  },
  {
    id: 'muslim', name: 'സ്വഹീഹു മുസ്‌ലിം', ar: 'صحيح مسلم', author: 'الإمام مسلم بن الحجاج القشيري النيسابوري',
    years: '206–261', edition: 'نسخة رقمية من المكتبة الشاملة على ترتيب الطبعة التي حققها محمد فؤاد عبد الباقي (مطبعة عيسى البابي الحلبي، القاهرة، 1374هـ / 1955م) وبترقيمه.',
    notes: [
      'الرقم في هذه الطبعة رقمان: رقم عام للحديث، من 1 إلى 3033، تشترك فيه طرق الحديث كلها أينما وقعت؛ ورقم داخل الكتاب، وهو المكتوب هنا بين قوسين بعد الرقم العام. والانتقال برقم الحديث يفتح أول موضع له، وتليه سائر طرقه.',
      'لم يضع الإمام مسلم تراجم للأبواب، وإنما وضعها من بعده؛ والتراجم هنا على ما في هذه الطبعة.',
      'هذه نسخة أولية لم تُقابل على صور المطبوع؛ فليُرجع إلى المطبوع عند النقل.',
      'قوبلت آليًّا على ثلاث نسخ رقمية أخرى، ولم تُغيَّر ألفاظها إلا في مواضع يسيرة اتفقت الثلاث على خلافها. وأُصلحت أرقام سقطت أو تصحفت في النسخة الرقمية بالرجوع إلى نسخة أخرى من الطبعة نفسها وإلى تسلسل الأرقام.',
    ],
    sources: [
      { label: 'النص', text: 'OpenITI, Shamela0001727', href: 'https://github.com/OpenITI/0275AH', licence: 'CC BY-NC-SA 4.0', licenceHref: 'https://creativecommons.org/licenses/by-nc-sa/4.0/' },
      { label: 'التشكيل', text: 'Open-Hadith-Data', href: 'https://github.com/mhashim6/Open-Hadith-Data', licence: 'ODbL 1.0', licenceHref: 'https://opendatacommons.org/licenses/odbl/1.0/' },
    ],
  },
  {
    id: 'tirmidhi', name: 'ജാമിഉത്തിർമിദി', ar: 'جامع الترمذي', author: 'الإمام أبو عيسى محمد بن عيسى الترمذي',
    years: '209–279', edition: 'نسخة رقمية من المكتبة الشاملة على ترتيب الطبعة التي حققها أحمد محمد شاكر ومحمد فؤاد عبد الباقي وإبراهيم عطوة عوض (مصطفى البابي الحلبي، القاهرة، الطبعة الثانية، 1395هـ / 1975م) وبترقيمها.',
    notes: [
      'هذه نسخة أولية لم تُقابل على صور المطبوع؛ فليُرجع إلى المطبوع عند النقل.',
      'سقط من النسخة الرقمية قول المؤلف «قال أبو عيسى» في عامة المواضع، فأُعيد آليًّا من نسخة رقمية أخرى من الطبعة نفسها. ومنها أُخذ أيضًا ستة عشر حديثًا سقطت من نسختنا، وهي في تلك النسخة بلا علامات ترقيم: 611، 612، 980، 1823، 1842، 1973، 3078، 3172، 3308، 3374، 3413، 3515، 3582، 3767، 3793، 3956.',
      'قوبلت آليًّا على ثلاث نسخ رقمية أخرى، ولم تُغيَّر ألفاظها إلا في مواضع يسيرة اتفقت الثلاث على خلافها.',
      'أحكام الترمذي على الأحاديث من أصل الكتاب، وهي باقية في مواضعها.',
      ALBANI('صحيح وضعيف سنن الترمذي'),
    ],
    sources: [
      { label: 'النص', text: 'OpenITI, Shamela0001435', href: 'https://github.com/OpenITI/0300AH', licence: 'CC BY-NC-SA 4.0', licenceHref: 'https://creativecommons.org/licenses/by-nc-sa/4.0/' },
      { label: 'التشكيل', text: 'Open-Hadith-Data', href: 'https://github.com/mhashim6/Open-Hadith-Data', licence: 'ODbL 1.0', licenceHref: 'https://opendatacommons.org/licenses/odbl/1.0/' },
    ],
  },
  {
    id: 'nasai', name: 'സുനനുന്നസാഈ', ar: 'سنن النسائي', author: 'الإمام أبو عبد الرحمن أحمد بن شعيب النسائي',
    years: '215–303', edition: 'نسخة رقمية من المكتبة الشاملة، نصها نص طبعة المكتبة التجارية الكبرى بالقاهرة (الطبعة الأولى، 1348هـ / 1930م)، وترقيم الكتب والأبواب والأحاديث لعبد الفتاح أبي غدة (مكتب المطبوعات الإسلامية، حلب، الطبعة الثانية، 1406هـ / 1986م).',
    notes: [
      'هذه نسخة أولية لم تُقابل على صور المطبوع؛ فليُرجع إلى المطبوع عند النقل.',
      'قوبلت آليًّا على ثلاث نسخ رقمية أخرى، فأُعيدت كلمات سقطت من نسختنا حيث اتفقت الثلاث عليها، وما سوى ذلك من فروق الطبعات تُرك على حاله.',
      'لا يوجد في هذا الترقيم حديث برقم 318، فأُلحق الرقم بالحديث الذي قبله.',
      ALBANI('صحيح وضعيف سنن النسائي'),
    ],
    sources: [
      { label: 'النص', text: 'OpenITI, Shamela0000829', href: 'https://github.com/OpenITI/0325AH', licence: 'CC BY-NC-SA 4.0', licenceHref: 'https://creativecommons.org/licenses/by-nc-sa/4.0/' },
      { label: 'التشكيل', text: 'Open-Hadith-Data', href: 'https://github.com/mhashim6/Open-Hadith-Data', licence: 'ODbL 1.0', licenceHref: 'https://opendatacommons.org/licenses/odbl/1.0/' },
    ],
  },
  {
    id: 'ibn-majah', name: 'സുനനു ഇബ്നു മാജ', ar: 'سنن ابن ماجه', author: 'الإمام أبو عبد الله محمد بن يزيد ابن ماجه القزويني',
    years: '209–273', edition: 'نسخة رقمية من المكتبة الشاملة على ترتيب الطبعة التي حققها محمد فؤاد عبد الباقي (دار إحياء الكتب العربية، فيصل عيسى البابي الحلبي، القاهرة) وبترقيمها.',
    notes: [
      'هذه نسخة أولية لم تُقابل على صور المطبوع؛ فليُرجع إلى المطبوع عند النقل.',
      'قوبلت آليًّا على أربع نسخ رقمية أخرى، فأُعيدت كلمات يسيرة سقطت من نسختنا حيث اتفقت الأربع عليها، وما سوى ذلك من فروق الطبعات تُرك على حاله.',
      'ما قبل كتاب الطهارة هو مقدمة الكتاب، ولا رقم لها بين الكتب.',
      ALBANI('صحيح وضعيف سنن ابن ماجة'),
    ],
    sources: [
      { label: 'النص', text: 'OpenITI, Shamela0001198', href: 'https://github.com/OpenITI/0275AH', licence: 'CC BY-NC-SA 4.0', licenceHref: 'https://creativecommons.org/licenses/by-nc-sa/4.0/' },
      { label: 'التشكيل', text: 'Open-Hadith-Data', href: 'https://github.com/mhashim6/Open-Hadith-Data', licence: 'ODbL 1.0', licenceHref: 'https://opendatacommons.org/licenses/odbl/1.0/' },
    ],
  },
  {
    split: true, id: 'muwatta', name: 'മുവത്ത്വഉ മാലിക്', ar: 'موطأ مالك', author: 'الإمام مالك بن أنس الأصبحي',
    years: '93–179', edition: 'نسخة رقمية من المكتبة الشاملة على ترتيب الطبعة التي صححها ورقمها محمد فؤاد عبد الباقي (دار إحياء التراث العربي، بيروت، 1406هـ / 1985م)، برواية يحيى بن يحيى الليثي.',
    notes: [
      'هذه نسخة أولية لم تُقابل على صور المطبوع؛ فليُرجع إلى المطبوع عند النقل.',
      'رقم الحديث في هذه الطبعة يبدأ من جديد في كل كتاب، فلا بد من ذكر الكتاب مع الرقم. وفيها أرقام يسيرة مكررة، وحديثان بلا رقم أُبقيا في أول بابيهما.',
      'قوبلت آليًّا على ثلاث نسخ رقمية أخرى، ولم تتفق على خلاف نسختنا إلا في موضع واحد سقط منه لفظ الجلالة فأُعيد.',
      'كلام الإمام مالك غير مشكول في أكثره، لأن نسخة التشكيل اقتصرت على الأحاديث والآثار.',
    ],
    sources: [
      { label: 'النص', text: 'OpenITI, Shamela0001699', href: 'https://github.com/OpenITI/0200AH', licence: 'CC BY-NC-SA 4.0', licenceHref: 'https://creativecommons.org/licenses/by-nc-sa/4.0/' },
      { label: 'التشكيل', text: 'Open-Hadith-Data', href: 'https://github.com/mhashim6/Open-Hadith-Data', licence: 'ODbL 1.0', licenceHref: 'https://opendatacommons.org/licenses/odbl/1.0/' },
    ],
  },
  {
    id: 'darimi', name: 'സുനനുദ്ദാരിമി', ar: 'سنن الدارمي', author: 'الإمام أبو محمد عبد الله بن عبد الرحمن الدارمي',
    years: '181–255', edition: 'نسخة رقمية من المكتبة الشاملة على ترتيب الطبعة التي حققها حسين سليم أسد الداراني (دار المغني، المملكة العربية السعودية، الطبعة الأولى، 2000م) وبترقيمها، دون حواشي المحقق إلا حكمه.',
    notes: [
      'هذه نسخة أولية لم تُقابل على صور المطبوع؛ فليُرجع إلى المطبوع عند النقل.',
      'قوبلت آليًّا على ثلاث نسخ رقمية من طبعات أخرى، ولم يُصلح من نصها إلا سقطات ظاهرة في عشرين موضعًا، وما سوى ذلك من فروق الطبعات تُرك على حاله.',
      'عشرة أرقام لا وجود لها في هذه النسخة، ولم يظهر عند النظر في النسخ الأخرى أن حديثًا سقط من مواضعها. وفي الكتاب أرقام يسيرة مكررة.',
      'ما قبل كتاب الطهارة هو مقدمة الكتاب، ولا رقم لها بين الكتب.',
      'الحكم المذكور تحت الحديث ليس من أصل الكتاب، بل هو لمحقق هذه الطبعة حسين سليم أسد، من تعليقه على الحديث نفسه في النسخة الرقمية، واختُصر ما طال من كلامه. وما لم يذكر فيه حكمًا تُرك بلا ذكر.',
    ],
    sources: [
      { label: 'النص', text: 'OpenITI, Shamela0021795', href: 'https://github.com/OpenITI/0275AH', licence: 'CC BY-NC-SA 4.0', licenceHref: 'https://creativecommons.org/licenses/by-nc-sa/4.0/' },
      { label: 'التشكيل', text: 'Open-Hadith-Data', href: 'https://github.com/mhashim6/Open-Hadith-Data', licence: 'ODbL 1.0', licenceHref: 'https://opendatacommons.org/licenses/odbl/1.0/' },
    ],
  },
  {
    musnad: true, id: 'ahmad', name: 'മുസ്നദു അഹ്മദ്', ar: 'مسند أحمد', author: 'الإمام أبو عبد الله أحمد بن محمد بن حنبل الشيباني',
    years: '164–241', edition: 'نسخة رقمية من المكتبة الشاملة على ترتيب الطبعة التي حققها شعيب الأرنؤوط وعادل مرشد وآخرون بإشراف عبد الله بن عبد المحسن التركي (مؤسسة الرسالة، الطبعة الأولى، 1421هـ / 2001م) وبترقيمها، دون حواشي المحققين.',
    notes: [
      'هذه نسخة أولية لم تُقابل على صور المطبوع؛ فليُرجع إلى المطبوع عند النقل.',
      'المسند مرتب على الصحابة لا على الأبواب. وتقسيم المسانيد الطويلة إلى صفحات وأقسام، في كل قسم خمسون حديثًا، من عملنا للتيسير، وليس من الكتاب.',
      'قوبلت آليًّا على ثلاث نسخ رقمية أخرى، ولم تتفق على خلاف نسختنا إلا في موضع واحد. وسقطت من النسخة أرقام يسيرة: فما تبيّن أول حديثه أُعيد رقمه، وما لم يتبيّن جُمع مع الرقم الذي قبله.',
      'أحد عشر رقمًا لا حديث تحتها. والرقم 24009 للملحق المستدرك، وأحاديثه مرقمة بين قوسين.',
      'الحكم المذكور تحت الحديث ليس من أصل الكتاب، بل هو للشيخ شعيب الأرنؤوط، نُقل من نسخة رقمية لطبعة مؤسسة قرطبة ذُيِّلت أحاديثها بأحكامه. وأرقامها تخالف أرقامنا، فأُلحق كل حكم بحديثه آليًّا بمطابقة السند والمتن على الترتيب، واختُصر ما طال من كلامه. وما لم تظهر مطابقته تُرك بلا ذكر.',
    ],
    sources: [
      { label: 'النص', text: 'OpenITI, Shamela0013157', href: 'https://github.com/OpenITI/0250AH', licence: 'CC BY-NC-SA 4.0', licenceHref: 'https://creativecommons.org/licenses/by-nc-sa/4.0/' },
      { label: 'التشكيل', text: 'Open-Hadith-Data', href: 'https://github.com/mhashim6/Open-Hadith-Data', licence: 'ODbL 1.0', licenceHref: 'https://opendatacommons.org/licenses/odbl/1.0/' },
    ],
  },
];
const root = `${process.cwd()}/data/hadith`;
const rulings = (id: string) => {
  for (const [file, ruledBy] of [['albani', 'حكم الألباني'], ['editor', id === 'ahmad' ? 'حكم شعيب الأرنؤوط' : 'حكم حسين سليم أسد']]) {
    const path = `${root}/${id}.${file}.json`;
    if (existsSync(path)) return { ruledBy, rulings: JSON.parse(readFileSync(path, 'utf8')) as Record<string, string> };
  }
  return { rulings: {} };
};
export const books: Book[] = BOOKS.map((b) => ({
  ...b,
  also: existsSync(`${root}/${b.id}.parallels.json`) ? JSON.parse(readFileSync(`${root}/${b.id}.parallels.json`, 'utf8')) : {},
  ...rulings(b.id),
  kitabs: readdirSync(`${root}/${b.id}`).filter((f) => f.endsWith('.json')).sort((a, b) => parseInt(a) - parseInt(b))
    .map((f) => JSON.parse(readFileSync(`${root}/${b.id}/${f}`, 'utf8')) as Kitab),
}));

/** The id of a hadith on its page */
export const anchor = (h: Hadith) => `h${h.a ?? h.n[0]}`;
export const hadiths = (k: Kitab) => k.b.flatMap((b) => b.h);
/** The heading of a bab, or what stands for it: a part of a long musnad, or the text before the first bab */
export const heading = (b: Bab) => b.t || (b.p ? `القسم ${b.p}` : 'أول الكتاب');
/** Plain letters, for searching and for titles */
export const bare = (s: string) => s.replace(/[\u0640\u064b-\u0652\u0670]/g, '');
export const label = (n: number[]) => (n.length > 1 ? `${n[0]}–${n[n.length - 1]}` : String(n[0]));
// Lowest to highest: in a few places the print does not follow the order of the numbers
export const range = (hs: Hadith[]) => {
  const first = hs.filter((h) => !h.a), ns = (first.length ? first : hs).flatMap((h) => h.n), a = Math.min(...ns), b = Math.max(...ns);
  return label(a === b ? [a] : [a, b]);
};
