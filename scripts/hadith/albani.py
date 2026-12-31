r"""Builds data/hadith/<book>.albani.json: hadith number -> al-Albani's ruling, for the four Sunan.

  python3 scripts/hadith/albani.py <folder> [report]

<folder> holds 1755 (Abu Dawud), 782 (Tirmidhi), 783 (Nasai) and 810 (Ibn Majah): the pages of his "Sahih wa-Da'if Sunan ..."
as kept at github.com/fawazahmed0/maktaba-grades-backup, one hadith a page. (Tirmidhi is also in OpenITI/1425AH.)
Only the ruling is taken, not the references to his other books. Where he limits a ruling ("... except the words ...") or rules on
several reports under one number, the whole line stays as he put it. A ruling is used only if the page carries the words of our hadith
of that number. Nothing is inferred: no ruling there, no ruling here.
"""
import sys,os,re,html,json,glob
from collections import Counter,defaultdict
SRC=sys.argv[1];REP=open(sys.argv[2],'w') if len(sys.argv)>2 else None
BOOKS={'abu-dawud':'1755','tirmidhi':'782','nasai':'783','ibn-majah':'810'}
# a word of ruling, not the first word of the name of a book of his such as "Sahih Abi Dawud"
NAME=r'(?! (?:أبي|أبى|أبو|ابن|سنن|الجامع|الترغيب|الأدب|السيرة|الترمذي|النسائي|الكلم|موارد))'
WORD=rf'(?:(?:صحيح|حسن|ضعيف) الإسناد|حسن صحيح|(?:صحيح|ضعيف){NAME}|حسن|جدا|شاذ|منكر|موضوع|مقطوعا?|موقوفا?|مرفوعا|مرسل|متواتر|باطل|لغيره|لذاته|بما قبله|بما بعده|بما تقدم|الإسناد)'
LEAD=re.compile(rf'(?:صحيح|حسن|ضعيف)(?= (?:أبي|أبى|أبو|ابن|سنن|الجامع|الترغيب|الأدب|السيرة|الترمذي|النسائي|الكلم|موارد)(?![ء-ي]))|{WORD}(?![ء-ي])(?: {WORD}(?![ء-ي]))*')
LIMIT=re.compile(r'(?<![ء-ي])(?:دون|بدون|بلفظ|باللفظ|بهذا|بهذه|بغير|بزيادة|بذكر|إلا|لكن|ولكن|لكنه|ولكنه|شاذة?|منكرة?|مدرجة?|و?المحفوظ|و?الصواب|والصحيح|والأصح|وقفه|الوقف|مرفوعا|المرفوع|موقوفا?|الموقوف|و?الجملة|جملة|زيادة|والزيادة|و?قوله|قول|و?لفظ|قصة|منسوخ|الشطر|الطرف|يثبت|و?أما|سوى|غير|ضعيفة?|صحيحة?|حسنة?|فصحيح|فضعيف|فحسن|فهو|سنده|و?متنه|بتعشير|بتربيع|مقلوب|قلب|اضطراب|مضطرب|فإنه|فإنها|المتن|منقطع|معلول|شك|رواية|بسرد|عنها?)(?![ء-ي])')
REFS=re.compile(r'(?:صحيح|ضعيف) (?:سنن |ابن خزيمة|أبي داود|أبى داود|ابن ماج[هة]|الترمذي|النسائي|الجامع|الترغيب|الأدب|السيرة|موارد|البخاري|مسلم|الكلم|ابن حبان)|قصة (?:الدجال|المسيح)|غير مطبوع|لنسف قصة|على صحيح')
RULED=re.compile(r'(?<![ء-ي])(?:صحيح|حسن|ضعيف|شاذ|منكر|موضوع|مقطوع|موقوف|مرسل|باطل|جيد)(?![ء-ي])')
# references left at the end of a line
TAIL=re.compile(r'(?:(?:،| -)? ?(?:و?بخاصة الحديث|(?:الصحيحة|الضعيفة|الظلال|الإرواء|المشكاة)(?: أيضا)?(?: \([^()]*\)?)?|التعليق على ابن ماج[هة]|انظر))+[ ،]*$')
plain=lambda s:re.sub('[\u0640\u064b-\u0652\u0670]','',s)
words=lambda s:[re.sub('^(?:و|ف)?(?:ال)?','',re.sub('[أإآ]','ا',w)).replace('ى','ي').replace('ة','ه') for w in re.findall('[ء-ي]+',plain(s))]
def ruling(b):
    """-> (what is shown, whole line kept?)"""
    b=' '.join(re.sub(r'//.*?(?://|$)',' ',b).split()).strip(' ،')
    b=re.sub(r' - \d$','',re.split(r' \d+ (?=حدثنا|أخبرنا)',b)[0]) # a footnote number; the next hadith run on
    if b.startswith('('): # several reports under one number; "**" stands for one he did not rule on
        b='، '.join(x.strip(' ،') for x in re.split(r'،? (?=\()',b) if '**' not in x and RULED.search(REFS.sub(' ',re.sub(r'^\(.*?\)','',x))))
        b=TAIL.sub('',b)
        return b or None,True
    b=re.sub('^حديث (?=صحيح|حسن|ضعيف)','',b)
    if re.match('سنده (?:صحيح|حسن|ضعيف)|إسناده معلول',b): return b,True
    m=LEAD.match(b)
    if not m: return None,False
    rest=REFS.sub(' ',re.sub(r'\([^()]*\)',' ',b[m.end():]))
    if not LIMIT.search(re.sub(r'،? والصحيح$','',rest)): return m[0],False
    # what follows the last limiting part is references again
    parts=b[m.end():].split('،');bare=lambda x:REFS.sub(' ',re.sub(r'\([^()]*\)',' ',x))
    last=max((i for i,x in enumerate(parts) if LIMIT.search(bare(x))),default=len(parts))
    return TAIL.sub('',(m[0]+'،'.join(parts[:last+1])).strip(' -')),True
for book,no in BOOKS.items():
    ours=defaultdict(list)
    for f in glob.glob(f'data/hadith/{book}/*.json'):
        for b in json.load(open(f))['b']:
            for h in b['h']:
                for n in h['n']: ours[n].append(set(words(' '.join(h['x']))))
    out={};moved=[];count=Counter()
    for f in os.listdir(f'{SRC}/{no}'):
        s=open(f'{SRC}/{no}/{f}',encoding='utf8').read();i=s.find('class="nass')
        t=re.sub(r'<br ?/?>|</p>|</div>','\n',s[i:s.find('اذهب',i)]);t=html.unescape(re.sub(r'<[^>]+>','',t));t=t[t.find('>')+1:]
        t='\n'.join(' '.join(x.split()) for x in re.split(r'\n\s*<<',t)[0].split('\n') if x.strip())
        if 'تحقيق الألباني:' not in t: count['page without a ruling']+=1;continue
        text,b=t.split('تحقيق الألباني:',1);b=re.split(r'\nج: ?\d|\n>',b)[0]
        m=re.search(r'(?:^|\n)\[?(\d+)\]?',text)
        if not m: count['page without a number']+=1;continue
        n=int(m[1]);r,whole=ruling(b)
        if not r: count['no ruling given']+=1;REP and print(book,n,'NONE',' '.join(b.split())[:120],file=REP);continue
        w=set(words(text[m.end():]))
        near=lambda k:max((len(w&o)/max(1,min(len(w),len(o))) for o in ours.get(k,[])),default=0)
        best=max(range(n-4,n+5),key=lambda k:(near(k),k==n))
        if near(n)<.6 or near(best)>max(.9,near(n)+.15): # the two prints number a few neighbours the other way round
            count['other words']+=1;REP and print(book,n,'OTHER',round(near(n),2),best,round(near(best),2),r,'|',text[:150].replace('\n',' '),file=REP)
            if near(best)>.9: moved.append((best,r))
            continue
        if n in out and out[n]!=r: count['two rulings']+=1;REP and print(book,n,'TWO',out[n],'/',r,file=REP)
        out[n]=r;count['whole line' if whole else 'ruling']+=1
        REP and print(book,n,'WHOLE' if whole else 'OK',r,'<<',' '.join(b.split())[:200],file=REP)
    for n,r in moved:
        if n not in out: out[n]=r;count['moved to the hadith with its words']+=1
    json.dump(dict(sorted(out.items())),open(f'data/hadith/{book}.albani.json','w'),ensure_ascii=False,indent=0)
    print(book,len(ours),'numbers;',len(out),'with a ruling;',dict(count))
    print('  ',Counter(v for v in out.values() if len(v)<40).most_common(45))
