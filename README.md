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

## പുതിയ പോസ്റ്റർ ചേർക്കാൻ

`src/content/posters/` ഫോൾഡറിൽ ഒരു `.md` ഫയൽ ഉണ്ടാക്കുക (ഫയലിന്റെ പേരാണ് ലിങ്ക്). പോസ്റ്റർ ചിത്രം തനിയെ ഉണ്ടാകും, "പോസ്റ്ററുകൾ" പേജിൽ മറ്റുള്ളവയോടൊപ്പം മാറിമാറി വരികയും ചെയ്യും.

```yaml
---
title: "പോസ്റ്ററിന്റെ ചെറിയ തലക്കെട്ട്"
intro: "عن أنس رضي الله عنه، عن النبي ﷺ قال:"   # സ്വഹാബി മുതൽ
hadith: "ഹദീസിന്റെ അറബി മൂലം («» ചേർക്കേണ്ട)"
after: "ഹദീസിന് ശേഷം റാവിയുടെ വാക്കുകളുണ്ടെങ്കിൽ"   # നിർബന്ധമില്ല
meaning: "മലയാളം ആശയം, സ്വഹാബിയുടെ പേര് മുതൽ"
source: "ബുഖാരി: 13, മുസ്‌ലിം: 45"   # ആരെല്ലാം ഉദ്ധരിച്ചു
thought: "ചെറിയ കുറിപ്പ്"   # നിർബന്ധമില്ല
pubDate: 2026-12-30
unlisted: true   # ലിങ്ക് വഴി മാത്രം കാണാൻ; പ്രസിദ്ധീകരിക്കുമ്പോൾ ഒഴിവാക്കുക
---
```

## Developer notes

Astro static site, Pagefind search, deployed by `.github/workflows/deploy.yml`.
`npm install`, `npm run dev`, `npm run build`.
Posters: `src/pages/poster-art/[id].astro` is the design; `scripts/make-posters.mjs` photographs it at build time (so images are missing under `npm run dev`) and stops the build if the text cannot fit. `src/components/PosterBox.astro` is the rotating box on `/posters/`; the menu item appears once a listed poster exists.
`scripts/legacy-redirects.json` maps old riwayanet.blogspot.com URLs to the new ones.

## മുസ്ത്വലഹാത് (glossary)

പദങ്ങളും വിശദീകരണങ്ങളും `src/data/glossary.ts` ഫയലിലാണ്; അവ "മുസ്ത്വലഹാത്" പേജിൽ മാത്രമാണ് കാണിക്കുന്നത്. `review: true` എന്ന് അടയാളപ്പെടുത്തിയ പദങ്ങൾ വർക്ക്ഷോപ്പ് സ്ലൈഡുകളിൽ നിന്നല്ലാത്തതാണ്; പണ്ഡിതർ പരിശോധിക്കേണ്ടതുണ്ട്.

## Unlisted pages

`public/sunan-tirmidhi/` (https://riwaya.blog/sunan-tirmidhi/) is a stand-alone Arabic reader. It is reachable only by its link: nothing on the site links to it, it is `noindex`, and it is not in the sitemap or the site search. `babs.json` holds the chapters, `ijma.json` the consensus list.

`src/pages/umdat-al-fiqh/` (https://riwaya.blog/umdat-al-fiqh/) is a concise Arabic commentary merged into Ibn Qudama's Umdat al-Fiqh: one continuous page with its own plain layout and no riwaya header, menu or footer (`/umdat-al-fiqh/12/` only redirects to chapter 12 in it). It is unlisted in the same way (`noindex`, not in the sitemap or site search). `src/data/umdat-al-fiqh.json` holds the books, chapters and paragraphs. In each paragraph a plain string is matn, and `[text, refs]` is commentary; a ref is `[source, page, turath page id]`, where the source is `u` (al-Udda), `w` (Wabl al-Ghamama) or `t` (Ibn Taymiyya).
