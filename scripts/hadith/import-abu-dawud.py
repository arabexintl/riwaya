r"""Builds data/hadith/abu-dawud/*.json, the text behind /hadith/abu-dawud/.

  python3 scripts/hadith/import-abu-dawud.py <openiti file> <open-hadith-data csv> \
      <Shia001733Vols> <JK000142> <ShamAY0033960> <Shamela0117359> data/hadith/abu-dawud

Letters, punctuation, order, headings and numbers: OpenITI 0275AbuDawudSijistani.Sunan.Shamela0001726-ara1
(github.com/OpenITI/0275AH), a digital copy of the edition of Muhammad Muhyi al-Din Abd al-Hamid (al-Maktaba al-Asriyya).
The gradings of al-Albani that the digital copy adds are not part of the book and are left out.
The four other files are OpenITI copies of other printings of the book; lib.collate corrects ours where all four agree against it.
Harakat: Open-Hadith-Data (github.com/mhashim6/Open-Hadith-Data); see lib.py.
"""
import re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib
SRC,CSVF,*OTHERS,OUT=sys.argv[1:]
SKIP={4,2217,2320,2342,4178}
# slips of the digital copy (العارية had become العور and يصلي had become يصل all through): hadith number, our word
SWAP={('heading',w) for w in ('يصل','العور','يصلي','الاقتراض')}|{(n,'يصل') for n in (175,198,366,367)}|{(3562,'عمق'),(3563,'عور'),(3565,'العور'),(3566,'عور'),(3041,'وعور'),(1657,'عور')}|\
 {(210,'من'),(254,'عمرو'),(317,'له'),(388,'أجففته'),(527,'حبيب'),(827,'ورواها'),(1234,'يدعوا'),(1533,'صلي'),(1797,'قال'),(2056,'تعرضنة'),(2264,'الزياد'),(2312,'يكرهن'),
  (2318,'سكينا'),(2387,'رجل'),(2765,'إذ'),(2768,'للأمة'),(2985,'ابناي'),(3094,'سعد'),(3393,'فقال'),(3612,'نمل'),(3893,'عمر'),(3911,'حدثنا'),(4048,'أره'),(4801,'ابن'),(4982,'دابة'),
  (4996,'بن'),(5046,'ونبيك'),(5214,'لي'),(5238,'حجرته')}
FIX=[(2890,'فقالا لابنته النصف: وللأخت','فقالا: لابنته النصف، وللأخت'),(1068,'بجوثاء','بجواثاء'),(3566,'أعور مضمونة','أعارية مضمونة'),(2934,' أن أبي',' إن أبي'),(680,'فأتموا بي','فائتموا بي'),(505,'أشهد أن لا إله إلا الله، أشهد أن لا إله إلا الله»','أشهد أن لا إله إلا الله، أشهد أن لا إله إلا الله، أشهد أن محمدا رسول الله»')]
kitabs=[];cur=None;tgt=None;cont=False;skip=False
def newbab(t):
    global cur,tgt
    cur={'t':t,'x':[],'h':[]};kitabs[-1]['b'].append(cur);tgt=cur['x']
for l in lib.body(SRC):
    if l=='[ص]': cont=not skip;continue
    m=re.match(r'^### \$ (\d+) - *(.*)$',l)
    if m: kitabs.append({'n':int(m[1]),'t':m[2],'b':[]});cur=tgt=None;cont=skip=False;continue
    if re.match(r'^### \| \[?حكم الألباني',l): skip=True;continue
    m=re.match(r'^### \| (\d+) *- *$',l)
    if m:
        if cur is None: newbab('')
        cur['h'].append({'n':[int(m[1])],'x':[]});tgt=cur['h'][-1]['x'];cont=skip=False;continue
    m=re.match(r'^### \| *(.+)$',l)
    if m: newbab(m[1]);cont=skip=False;continue
    assert l.startswith('# '),l
    t=l[2:].strip()
    if skip: skip=False;print('grading left out:',t);continue
    if tgt is None: newbab('')
    if cont and tgt: tgt[-1]+=('' if t[0] in '،:؛.؟»' else ' ')+t
    else: tgt.append(t)
    cont=False
# the same number twice or more: one hadith in several paragraphs
for k in kitabs:
    for b in k['b']:
        for i in range(len(b['h'])-1,0,-1):
            if b['h'][i]['n']==b['h'][i-1]['n']: b['h'][i-1]['x']+=b['h'].pop(i)['x']
        # headings that the digital copy cut at the end of a page
        if b['t'].startswith('باب تفسير أسنان الإبل'): b['x'][:1]=[b['t'][len('باب تفسير أسنان الإبل '):]+' '+b['x'][0]];b['t']='باب تفسير أسنان الإبل'
        elif b['x'] and b['h']: assert len(b['x'])==1;b['t']+=' '+b['x'].pop()
METRE=re.compile(r'\[البحر[^\]]*\]|\u200d') # names of metres that the digital copy puts before verses
for o,k in list(lib.texts(kitabs)): o[k]=' '.join(METRE.sub('',o[k]).split())
for k in kitabs:
    for b in k['b']:
        for h in [b,*b['h']]: h['x']=[x for x in h['x'] if x]
lib.numbers(kitabs,5274)
log=[]
lib.collate(kitabs,OTHERS,SKIP,SWAP,log)
at={h['n'][0]:h['x'] for k in kitabs for b in k['b'] for h in b['h']}
for n,old,new in FIX:
    i=[j for j,x in enumerate(at[n]) if old in x];assert i,(n,old)
    at[n][i[0]]=at[n][i[0]].replace(old,new)
# words and marks that the digital copy dropped or doubled
for o,k in lib.texts(kitabs):
    o[k]=re.sub(r'(رضي) (عنه(ما|ا|م)?(?!\w))',r'\1 الله \2',re.sub(r'(?<!\S)رسول (?=صلى الله)','رسول الله ',o[k]))
    o[k]=re.sub('،،+','،',o[k]).replace('» ،','»،').replace('أبوعيسى','أبو عيسى')
for o,k in lib.texts(kitabs):
    if re.search(r'(?<!\S)(رسول|النبي) (الله )?(صلى )?عليه وسلم',o[k]) and not re.search('(?<!الله )صلى الله عليه وسلم',o[k]): print('check',o[k][:80])
if os.environ.get('LOG'): open(os.environ['LOG'],'w').write('\n'.join(' | '.join(map(str,x)) for x in log))
if os.environ.get('CHECK'): exec(open(os.environ['CHECK'],encoding='utf8').read())
lib.vocalise(kitabs,CSVF)
lib.write(kitabs,OUT)
