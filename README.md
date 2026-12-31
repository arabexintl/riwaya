# രിവായ (Riwaya)

ഹദീസുകൾക്കെതിരെയുള്ള വിമർശനങ്ങൾക്ക് മറുപടി നൽകുന്ന വെബ്സൈറ്റ്. കുല്ലിയ്യത്തുൽ ഹദീസ്, ജാമിഅ അൽ ഹിന്ദ് അൽ ഇസ്‌ലാമിയ്യ.

Live: https://riwaya.blog/

## പുതിയ ലേഖനം ചേർക്കാൻ

1. `src/content/posts/` ഫോൾഡറിൽ ഒരു പുതിയ `.md` ഫയൽ ഉണ്ടാക്കുക. ഫയലിന്റെ പേര് ഇംഗ്ലീഷിൽ, ചെറിയ അക്ഷരത്തിൽ, വാക്കുകൾക്കിടയിൽ `-` (ഉദാ: `hadith-of-the-fly.md`). ഇതാണ് ലേഖനത്തിന്റെ ലിങ്ക്.
2. ഫയലിന്റെ തുടക്കത്തിൽ ഇത് ചേർക്കുക:

```yaml
---
title: "ലേഖനത്തിന്റെ തലക്കെട്ട് | വസ്തുതയെന്ത്?"
author: "ലേഖകന്റെ പേര്"
pubDate: 2026-12-07
section: "hadith-authority"
---
```

`section` ഇവയിൽ ഒന്ന്: `hadith-authority`, `sihr`, `prophet`, `women`, `justice-law`, `quran`, `prophets`.
സിഹ്ർ പരമ്പരയിലാണെങ്കിൽ `series: "sihr"`, `part: 4` എന്നിവ കൂടി ചേർക്കുക.

3. ബാക്കി ലേഖനം Markdown-ൽ എഴുതുക. അറബി ഖണ്ഡികകൾ തനിയെ വലത്തുനിന്ന് ഇടത്തോട്ട് (Amiri ഫോണ്ടിൽ) കാണിക്കും.
4. `main` ബ്രാഞ്ചിലേക്ക് commit ചെയ്താൽ സൈറ്റ് തനിയെ പുതുക്കപ്പെടും.

ലേഖനം എഴുതിയത് ആരെന്ന് അറിയാമെങ്കിൽ ആ പേര് `author` എന്നതിൽ ചേർക്കുക. പേര് പറഞ്ഞിട്ടില്ലെങ്കിൽ `author` വരി ഒഴിവാക്കുക. "Team Riwaya" എന്ന് ചേർക്കേണ്ടത് അങ്ങനെ പ്രത്യേകം പറഞ്ഞിട്ടുള്ള ലേഖനങ്ങളിൽ മാത്രം.

## Developer notes

Astro static site, Pagefind search, deployed by `.github/workflows/deploy.yml`.
`npm install`, `npm run dev`, `npm run build`.
`scripts/legacy-redirects.json` maps old riwayanet.blogspot.com URLs to the new ones.

## മുസ്ത്വലഹാത് (glossary)

പദങ്ങളും വിശദീകരണങ്ങളും `src/data/glossary.ts` ഫയലിലാണ്; അവ "മുസ്ത്വലഹാത്" പേജിൽ മാത്രമാണ് കാണിക്കുന്നത്. `review: true` എന്ന് അടയാളപ്പെടുത്തിയ പദങ്ങൾ വർക്ക്ഷോപ്പ് സ്ലൈഡുകളിൽ നിന്നല്ലാത്തതാണ്; പണ്ഡിതർ പരിശോധിക്കേണ്ടതുണ്ട്.

## Things named in hadiths

`/hadith-pictures/` shows fruits, vessels and other things named in hadiths, each with a picture, what it is (with the source) and its hadith. The entries are in `src/data/hadith-pictures.ts`, the pictures in `src/assets/hadith-pictures/`. Every Arabic quote is checked against `data/hadith/` when the site is built. The pictures are AI-made illustrations and the page says so.
A new entry shows only on `/hadith-pictures-not-verified/`, a page nothing links to and search engines leave out. When Arabex has checked an entry, give it `verified: true` and it moves to `/hadith-pictures/`.

## Hadith library

`/hadith/<book>/` lists the kitabs of a book and `/hadith/<book>/<kitab>/` holds the full text of one kitab, showing its bab list first and one bab at a time (`#b<n>`); every hadith has the anchor `#h<number>`. The tile on `/hadith-books/` opens `/hadith-books/<book>/`, which introduces the book and the printed copy, and links on to the text. `src/lib/hadith.ts` lists the books; the text is in `data/hadith/<book>/`, one file per kitab.
Never edit those files by hand. `scripts/hadith/import-bukhari.py` makes them, and its header names the source of the letters and of the harakat. The Bukhari text is under CC BY-NC-SA 4.0 (OpenITI) and the harakat under ODbL 1.0 (Open-Hadith-Data); keep both credits on the book page. Corrections to the text go in the repair tables of that script; `scripts/hadith/collate.py`, which it calls, brings bab headings and hadiths to the reading of two further OpenITI copies where both differ from ours alike, and lists places to add (`ADD`) or leave alone (`KEEP`).
`scripts/hadith/import-abu-dawud.py` does the same for Sunan Abi Dawud (same two sources and credits). Books after Bukhari share `scripts/hadith/lib.py`, whose `collate` changes our text only where all the other OpenITI copies agree against it: lost words and joined or split words, plus the slips listed in the import script (`SWAP`, `FIX`).
`scripts/hadith/import-muslim.py` makes Sahih Muslim (same two sources and credits). Its print gives all routes of a hadith one number, so the text there has more entries than numbers: the first keeps `#h<number>`, the later ones have `#h<number>-<2, 3, …>`. The hadiths of the introduction are kitab 0.
`scripts/hadith/import-tirmidhi.py` makes Jami al-Tirmidhi from OpenITI/0300AH; what its digital copy has lost ("قال أبو عيسى", sixteen hadiths) comes from a second copy of the same edition.
`scripts/hadith/import-nasai.py` makes Sunan al-Nasai from OpenITI/0325AH (text of the 1348/1930 Cairo print, numbers of Abu Ghudda).
`scripts/hadith/import-ibn-majah.py` makes Sunan Ibn Majah from OpenITI/0275AH (edition of Muhammad Fuad Abd al-Baqi).
`src/lib/speech.ts` finds the Prophet's own words ﷺ, which the pages show in colour; what the text leaves open stays plain.
`scripts/hadith/import-muwatta.py` makes the Muwatta (Yahya al-Laythi) from OpenITI/0200AH (edition of Muhammad Fuad Abd al-Baqi). Its numbers start anew in every kitab: `split` in `src/lib/hadith.ts`.
`scripts/hadith/import-darimi.py` makes Sunan al-Darimi from OpenITI/0275AH (edition of Husayn Salim Asad, without his notes).
`scripts/hadith/import-ahmad.py` makes Musnad Ahmad from OpenITI/0250AH (al-Risala edition, without its notes). It goes by Companions, so its "kitabs" are only pages: `g` names the musnad, `p` a part of 50 hadiths.
`scripts/hadith/albani.py` writes `data/hadith/<book>.albani.json` for the four Sunan: al-Albani's ruling on each hadith, shown under it apart from the text. It uses a ruling only where the words of the hadith match, not the number alone; its header names the source.
`scripts/hadith/editors.py` does the same for Darimi (rulings of Husayn Salim Asad) and Musnad Ahmad (Shuayb al-Arnaut), in `data/hadith/<book>.editor.json`. The Muwatta has none: no copy of Salim al-Hilali's own words was found.
`scripts/hadith/parallels.py` (Bukhari only so far) finds the places where a hadith is repeated and writes `data/hadith/<book>.parallels.json`, shown under each hadith; it works from our own text, favours missing a place over naming a wrong one, and the book page says the list is automatic.
The search box on the book page (`src/components/HadithSearch.astro`) loads `/hadith/<book>/search.json` the first time it is used and ignores harakat and the forms of alif, ya, ta marbuta and hamza.

## Reports of mistakes

`src/components/ReportMistake.astro` is on every page that uses `Base.astro`. A reader marks the wrong words, or taps the flag on a hadith, a picture tile or at the end of an article, and WhatsApp opens with a ready message (place, marked words, the line around them, correction, link). The same message can be copied, for readers on a computer without WhatsApp; an email button appears once `REPORT_EMAIL` in `src/lib/site.ts` holds an address. The site itself stores and sends nothing. The number is `REPORT_WHATSAPP` in `src/lib/site.ts`, its only place. A link ending in `#p12` opens an article at its 12th paragraph or heading.

## Unlisted pages

`public/sunan-tirmidhi/` (https://riwaya.blog/sunan-tirmidhi/) is a stand-alone Arabic reader. It is reachable only by its link: nothing on the site links to it, it is `noindex`, and it is not in the sitemap or the site search. `babs.json` holds the chapters, `ijma.json` the consensus list.

`src/pages/umdat-al-fiqh/` (https://riwaya.blog/umdat-al-fiqh/) is a concise Arabic commentary merged into Ibn Qudama's Umdat al-Fiqh: one continuous page with its own plain layout and no riwaya header, menu or footer (`/umdat-al-fiqh/12/` only redirects to chapter 12 in it). It is unlisted in the same way (`noindex`, not in the sitemap or site search). `src/data/umdat-al-fiqh.json` holds the books, chapters and paragraphs. In each paragraph a plain string is matn, and `[text, refs]` is commentary; a ref is `[source, page, turath page id]`, where the source is `u` (al-Udda), `w` (Wabl al-Ghamama) or `t` (Ibn Taymiyya).
