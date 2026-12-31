// The hadith books introduced on /hadith-books/, in the order they are shown.
// To add a book, add an entry here; to link a tile to a fuller page about the book, give it `href`.
export interface HadithBook {
  id: string; name: string; ar: string; author: string;
  /** Birth and death, Hijri */
  years: string;
  /** What the book is best known for */
  known: string;
  count: number;
  href?: string;
}
export interface BookGroup { id: string; name: string; ar?: string; books: HadithBook[] }

export const BOOK_GROUPS: BookGroup[] = [
  {
    id: 'kutub-sittah', name: 'അൽ കുതുബുസ്സിത്ത', ar: 'الكتب الستة',
    books: [
      { id: 'bukhari', name: 'സ്വഹീഹുൽ ബുഖാരി', ar: 'صحيح البخاري', author: 'ഇമാം മുഹമ്മദ് ബിൻ ഇസ്മാഈൽ അൽ ബുഖാരി', years: '194–256', count: 7563,
        href: '/hadith-books/bukhari/', known: 'സ്വഹീഹായ ഹദീസുകൾ മാത്രം ഉൾക്കൊള്ളിച്ചു.' },
      { id: 'muslim', name: 'സ്വഹീഹു മുസ്‌ലിം', ar: 'صحيح مسلم', author: 'ഇമാം മുസ്‌ലിം ബിൻ ഹജ്ജാജ്', years: '206–261', count: 7563,
        href: '/hadith-books/muslim/', known: 'സ്വഹീഹായ ഹദീസുകൾ മാത്രം ഉൾക്കൊള്ളിച്ചു.' },
      { id: 'abu-dawud', name: 'സുനനു അബീദാവൂദ്', ar: 'سنن أبي داود', author: 'ഇമാം സുലൈമാൻ ബിൻ അശ്അഥ് അസ്സിജിസ്താനി', years: '202–275', count: 5274,
        href: '/hadith-books/abu-dawud/', known: 'ഫിഖ്ഹീ വിഷയങ്ങളുടെ അടിസ്ഥാന ഹദീസുകൾ സമാഹരിച്ചു; ഗരീബായവയെ ആശ്രയിക്കാതെ, അധികവും മഷ്ഹൂറായ ഹദീസുകൾ നൽകി.' },
      { id: 'tirmidhi', name: 'ജാമിഉത്തിർമിദി', ar: 'جامع الترمذي', author: 'ഇമാം മുഹമ്മദ് ബിൻ ഈസാ അത്തിർമിദി', years: '209–279', count: 4300,
        href: '/hadith-books/tirmidhi/', known: 'മിക്ക ഹദീസുകളുടെയും സ്വീകാര്യതയും ദുർബലതയും ന്യൂനതകളും വ്യക്തമാക്കി.' },
      { id: 'nasai', name: 'സുനനുന്നസാഈ', ar: 'سنن النسائي', author: 'ഇമാം അഹ്മദ് ബിൻ ശുഐബ് അന്നസാഈ', years: '215–303', count: 5761,
        href: '/hadith-books/nasai/', known: 'ഫുഖഹാക്കൾക്ക് തെളിവാക്കാവുന്ന, നബി ﷺ യിൽ നിന്ന് സ്ഥിരപ്പെട്ടവ സമാഹരിക്കാൻ ശ്രമിച്ചു.' },
      { id: 'ibn-majah', name: 'സുനനു ഇബ്നു മാജ', ar: 'سنن ابن ماجه', author: 'ഇമാം മുഹമ്മദ് ബിൻ യസീദ് ഇബ്നു മാജ', years: '209–273', count: 4341,
        href: '/hadith-books/ibn-majah/', known: 'മറ്റ് അഞ്ച് ഗ്രന്ഥങ്ങളിലില്ലാത്ത ഹദീസുകൾ ധാരാളം; അതിനാൽ ആറാമത്തേതായി ഗണിക്കപ്പെട്ടു.' },
    ],
  },
  {
    id: 'other-books', name: 'മറ്റ് പ്രധാന ഗ്രന്ഥങ്ങൾ',
    books: [
      { id: 'muwatta', name: 'മുവത്ത്വഉ മാലിക്', ar: 'موطأ مالك', author: 'ഇമാം മാലിക് ബിൻ അനസ് അൽ അസ്വ്ബഹി', years: '93–179', count: 1952,
        href: '/hadith-books/muwatta/', known: 'ഫഖീഹും മുഹദ്ദിഥുമായ ഒരു ഇമാമിന്റെ രചന. രിവായത്തും ദിറായത്തും ഒരുമിക്കുന്നതിനാൽ ഫഖീഹിന്റെ ഹദീസിന് ഇമാമുമാർ മറ്റുള്ളവരുടേതിനേക്കാൾ മുൻഗണന നൽകിയിരുന്നു.' },
      { id: 'ahmad', name: 'മുസ്നദു അഹ്മദ്', ar: 'مسند أحمد', author: 'ഇമാം അഹ്മദ് ബിൻ മുഹമ്മദ് ബിൻ ഹൻബൽ അശ്ശൈബാനി', years: '164–241', count: 27647,
        href: '/hadith-books/ahmad/', known: 'ഇസ്‌ലാമിക ലോകത്ത് പ്രസിദ്ധമായ ഹദീസുകൾ സമാഹരിച്ചു; മുസ്നദുകളിൽ ഏറ്റവും വിപുലമായത്.' },
      { id: 'darimi', name: 'സുനനുദ്ദാരിമി', ar: 'سنن الدارمي', author: 'ഇമാം അബ്ദുല്ലാഹ് ബിൻ അബ്ദിർറഹ്മാൻ അദ്ദാരിമി', years: '181–255', count: 3546,
        href: '/hadith-books/darimi/', known: 'ഗ്രന്ഥത്തിന്റെ തുടക്കത്തിലുള്ള മുഖദ്ദിമ: ശമാഇൽ, സുന്നത്ത് പിന്തുടരൽ, ഫത്‌വയുടെ മര്യാദകൾ, അറിവിന്റെ ശ്രേഷ്ഠത എന്നീ അധ്യായങ്ങൾ അതിലുണ്ട്.' },
    ],
  },
];
export const BOOK_COUNT = BOOK_GROUPS.reduce((n, g) => n + g.books.length, 0);
