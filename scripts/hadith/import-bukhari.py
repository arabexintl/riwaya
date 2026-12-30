"""Builds data/hadith/bukhari/*.json, the text behind /hadith/bukhari/.

  python3 -I scripts/hadith/import-bukhari.py <openiti file> <open-hadith-data csv> \
      <openiti JK000110> <openiti Shia001715Vols> data/hadith/bukhari

Letters, punctuation, order, headings and numbers: OpenITI 0256Bukhari.Sahih.Shamela0001681-ara1
(github.com/OpenITI/0275AH). It follows the order, pages and numbers of the Sultaniyya print as reissued by Dar Tawq
al-Najah, but it is an older digital copy and differs from the print in a few words, mostly in Kitab al-Tafsir.
That file has no harakat. Its mistakes are repaired below (LOST, WORDS and the splits): numbers that were missing,
sections that had run into the hadith before them, and words that stood alone against both the second copy and the
text of the Sultaniyya. Then collate.py takes the readings on which two more OpenITI copies agree against the file.
Run scripts/hadith/parallels.py afterwards.
Harakat: Open-Hadith-Data (github.com/mhashim6/Open-Hadith-Data). A word gets them only when its letters are
identical in both copies and it sits in a run of three or more matching words; every other word stays bare.
The script stops if any letter would change.
"""
import re,json,csv,os,subprocess,sys,tempfile
SRC,CSVF,JK,SHIA,OUT=sys.argv[1:6]
T=tempfile.mkdtemp();A=T+'/a';B=T+'/b'
raw=open(SRC,encoding='utf8').read()
raw=re.sub(r'\n~~',' ',raw)
raw=re.sub(r' ?\bms\d{3,5}\b','',raw)
lines=raw.split('\n')
# start: after the editor's introduction
start=next(i for i,l in enumerate(lines) if re.match(r'^### \| 1 - *$',l) and lines[i+1:i+20] and any('بدء الوحي' in x for x in lines[i+1:i+4]))
kitabs=[];log=[]
DIAC=re.compile('[\u064b-\u0652\u0670\u0640]')
cur=None;mode=None;pend=False
def newbab(t):
    global cur,mode,pend
    b={'t':t.strip(),'x':[], 'h':[]};kitabs[-1]['b'].append(b);cur=b;mode='x'
def add(t,cont=False):
    t=t.strip()
    if not t: return
    if mode=='skip': log.append(('skipped',t[:120]));return
    tgt=cur['x'] if mode=='x' else cur['h'][-1]['x']
    if cont and tgt: tgt[-1]=tgt[-1]+('' if t[0] in '،:؛.؟»' else ' ')+t
    else: tgt.append(t)
cut=lambda x:x[:200]
tcont=False
page=None;cont=False;titleopen=False;ktitle=False
for l in lines[start:]:
    # pages
    pg=re.findall(r'PageV(\d+)P(\d+)',l)
    had=re.sub(r'PageV\d+P\d+','',l).rstrip()
    m=re.match(r'^### \$ (\d+) -\s*(.*)$',had)
    if m:
        kitabs.append({'n':int(m[1]),'t':m[2].strip(),'b':[]}); ktitle=not m[2].strip(); cur=None;mode='k';cont=False;continue
    if re.match(r'^### \| 1 - *$',had) and not kitabs:
        kitabs.append({'n':1,'t':'','b':[]});mode='k';continue
    m=re.match(r'^### \| \[ص: *(\d+)\]$',had)
    if m: cont=True;continue
    if had.startswith('### | [تعليق مصطفى البغا]'): prev=mode;mode='skip';cont=False;continue
    m=re.match(r'^### \| (\d+) *- *$',had)
    if m:
        if cur is None: newbab('')
        cur['h'].append({'n':[int(m[1])],'x':[]});mode='h';cont=False;continue
    m=re.match(r'^### \|\s*(.*)$',had)
    if m:
        t=m[1].strip();cont=False
        if not t: continue
        if t=='بدء الوحي' and not kitabs[-1]['t']: kitabs[-1]['t']=t;continue
        newbab(t);titleopen=True;continue
    m=re.match(r'^# ?(.*)$',had)
    if not m:
        if had.strip(): log.append(('odd',had[:100]))
        continue
    t=m[1].strip()
    if not t: continue
    if ktitle: kitabs[-1]['t']=t;ktitle=False;continue
    if '</span>' in t:
        a,b=t.split('</span>',1);cur['t']=(cur['t']+' '+a.strip()).strip();log.append(('title',cur['t'][:90],b));t=b.strip()
        if not re.search('[ء-ي]',t): continue
    m=re.match(r'^(\d+) -$',t)
    if m: cur['h'][-1]['n'].append(int(m[1]));continue
    if re.match(r'^(باب|أبواب)( |:|$)|^حديث أبرص',t) or (re.match(r'^سورة ',t) and len(t.split())<6):
        if cont: log.append(('CONT-HEAD',t[:100]))
        newbab(t);tcont=True;cont=False;continue
    if cont and tcont and mode=='x' and not cur['x']:
        cur['t']+=' '+t;log.append(('TITLE+',cut(cur['t'])));cont=False;continue
    tcont=False
    if mode=='k': newbab('')
    add(t,cont);cont=False
k1=kitabs[0]['b'];i=next(i for i,b in enumerate(k1) if b['t'].startswith('كيف كان'))
k1[i]['t']='باب '+k1[i]['t'];pre=[b for b in k1[:i]]
k1[:i]=[{'t':'','x':[x for b in pre for x in b['x']],'h':[]}]
# one hadith whose text is missing in this file; taken from the Sultaniyya page on Turath (vol. 4, p. 149)
for k in kitabs:
    for b in k['b']:
        for h in b['h']:
            if h['n']==[3382] and not h['x']:h['x']=['حدثنا إسحاق بن منصور أخبرنا عبد الصمد حدثنا عبد الرحمن بن عبد الله عن أبيه عن ابن عمر رضي الله عنهما عن النبي صلى الله عليه وسلم أنه قال «الكريم ابن الكريم ابن الكريم ابن الكريم يوسف بن يعقوب بن إسحاق بن إبراهيم عليهم السلام.»']
for k in kitabs:
    for b in k['b']:
        for h in b['h']: h['n']=h['n'][:1]
# Repairs to the digital copy. Each was checked against the Sultaniyya pages (Shamela 1681); nothing else is touched.
def bab(k,start): 
    m=[b for b in kitabs[k-1]['b'] if b['t'].startswith(start)];assert len(m)==1,(k,start,len(m));return m[0]
# a hadith whose number line is missing, so that it had fallen into the text under the bab heading: kitab, bab, first words, number
LOST=[(4,'باب: يهريق الماء على البول','حدثنا عبدان',221),
 *[(19,'باب ما جاء في التطوع مثنى مثنى',w,n) for w,n in [('حدثنا قتيبة',1162),('حدثنا المكي',1163),('حدثنا عبد الله بن يوسف',1164),('حدثنا يحيى',1165),('حدثنا آدم',1166),('حدثنا أبو نعيم',1167)]],
 (25,'باب التهجير','حدثنا عبد الله',1660),(39,'باب جوار أبي بكر','حدثنا يحيى',2297),(56,'باب الأجير','حدثنا عبد الله',2973),
 (61,'باب ذكر قحطان','حدثنا عبد العزيز',3517),(61,'باب ما ينهى من دعوة','حدثنا محمد',3518),(61,'باب ما ينهى من دعوة','حدثني ثابت',3519),
 (61,'باب قصة خزاعة','حدثني إسحاق',3520),(61,'باب قصة خزاعة','حدثنا أبو اليمان',3521),(61,'باب قصة زمزم','حدثنا زيد',3522),(61,'باب جهل العرب','حدثنا أبو النعمان',3524),
 (61,'باب من انتسب','حدثنا عمر',3525),(61,'باب من انتسب','حدثنا أبو اليمان',3527),(61,'باب: ابن أخت','حدثنا سليمان',3528),
 (64,'باب الشاة التي سمت','حدثنا عبد الله',4249),(65,'باب قوله: {وإن كنتم مرضى أو على سفر','حدثني محمد',4583),(65,'باب {كلا لئن لم ينته','حدثنا يحيى',4958),
 (67,'باب من طاف على نسائه','حدثنا عبد الأعلى',5215)]
at=lambda n:next((b,i,h) for k in kitabs for b in k['b'] for i,h in enumerate(b['h']) if n in h['n'])
at(3528)[2]['n']=[3523]
b,i,h=at(2976);assert len(h['x'])==3;b['h'][i:i+1]=[{'n':[2974+j],'x':[x]} for j,x in enumerate(h['x'])]
for k,t,w,n in LOST:
    b=bab(k,t);i=[j for j,x in enumerate(b['x']) if x and x.startswith(w)];assert len(i)==1,(n,i)
    if n==221: b['h'][0]['x'].insert(0,b['x'].pop(i[0]));continue
    b.setdefault('new',[]).append({'n':[n],'x':b['x'][i[0]:i[0]+1]});b['x'][i[0]]=None
    # what stands between two such hadiths belongs to the one before it
    j=i[0]+1
    while j<len(b['x']) and b['x'][j] is not None and not any((k,t)==(q[0],q[1]) and b['x'][j].startswith(q[2]) for q in LOST):
        b['new'][-1]['x'].append(b['x'][j]);b['x'][j]=None;j+=1
for k in kitabs:
    for b in k['b']:
        if 'new' in b: b['h']=b.pop('new')+b['h'];b['x']=[x for x in b['x'] if x is not None]
# two hadiths that stood under one number: the second, first words, number
for n,w,m in [(3525,'وقال لنا قبيصة',3526),(938,'حدثنا عبد الله بن مسلمة، قال: حدثنا ابن أبي حازم',939),(1241,'حدثنا يحيى بن بكير',1243),(4834,'حدثنا مسلم',4835),(6617,'حدثنا علي بن حفص',6618),(5955,'«5956 - وكنت',5956)]:
    b,i,h=at(n);full='\n'.join(h['x']);assert full.count(w)==1,(n,full.count(w));p=full.index(w)
    h['x']=[x.strip() for x in full[:p].split('\n') if x.strip()];b['h'].insert(i+1,{'n':[m],'x':[x.strip() for x in full[p:].split('\n') if x.strip()]})
# sections of the book of tafsir that had run into the hadith before them: hadith, first words, heading (letters of the file)
def cut_off(n,start,upto):
    k=next(k for k in kitabs if any(n in h['n'] for b in k['b'] for h in b['h']));b,i,h=at(n)
    full='\n'.join(h['x']);p=full.index(start);assert full.count(start)==1,(n,full.count(start))
    rest=full[p:].strip();h['x']=[x for x in full[:p].strip().split('\n') if x]
    q=rest.index(upto)+len(upto);t=rest[:q];x=[y.strip() for y in rest[q:].strip().split('\n') if y.strip()]
    if x: x[0]=x[0].lstrip(': ')
    nb={'t':' '.join(t.split()),'x':x,'h':b['h'][i+1:]};b['h']=b['h'][:i+1];k['b'].insert(k['b'].index(b)+1,nb)
for n,s,u in [(4684,'{وإلى مدين','[الأعراف: 85]'),(4708,'{وقضينا إلى','[الإسراء: 4]'),(4796,'إن الله وملائكته','[الأحزاب: 56]'),(4819,'{أفنضرب عنكم','[الزخرف: 5]'),
              (4829,'سورة محمد','وسلم'),(4916,'سورة الملك','[الملك: 1] "'),(4929,'سورة هل أتى','الإنسان "'),(4936,'سورة\nعبس','عبس'),(4952,'سورة اقرأ','خلق')]: cut_off(n,s,u)
h=at(5956)[2];h['x'][0]=h['x'][0].replace('«5956 - ','«')
# single words: this copy stands alone against both the print and the other copy. hadith, wrong, right
WORDS=[(344,'ونفرنا خلوف','ونفرنا خلوفا'),(689,'بهو في مرضه','هو في مرضه'),(1413,'سعيد بن بشر','سعدان بن بشر'),(3595,'سعيد بن بشر','سعدان بن بشر'),
 (3687,'حدثني عمر ابن محمد','حدثني عمر هو ابن محمد'),(3752,'عن لزهري، أخبرني نس','عن الزهري، أخبرني أنس'),(3929,'وفريت لعثمان','فأريت لعثمان'),(4203,'قال لزهري','قال الزهري'),
 (4322,'لا يعطيه أصيبغ','لا يعطه أصيبغ'),(7170,'لا يعطيه أصيبغ','لا يعطه أصيبغ'),(4521,'الذي يتبرر فيه','الذي يبيتون به'),(4730,'وهل تعرفون هذا','هل تعرفون هذا'),
 (7047,'فيتدهده الحجر','فيتهدهد الحجر'),(7110,'فأوقرئوا لي','فأوقروا لي'),(7193,'فاقض بيننا بالله','فاقض بيننا بكتاب الله')]
for n,w,r in WORDS:
    h=at(n)[2];c=sum(x.count(w) for x in h['x'])
    assert c==1 or n==4730,(n,w,c)
    h['x']=[x.replace(w,r,1) for x in h['x']] # 4730 asks twice: only the first question is wrong
# spelling, and the names of metres that the digital copy puts before verses (not in the print)
def tidy(s): return ' '.join(re.sub(r'\[البحر[^\]]*\]',' ',re.sub(r'(?<!\S)الى(?!\S)','إلى',s)).split())
for k in kitabs:
    for b in k['b']:
        b['x']=[y for y in map(tidy,b['x']) if y]
        for h in b['h']: h['x']=[y for y in map(tidy,h['x']) if y]
hs=[h for k in kitabs for b in k['b'] for h in b['h']]
# numbers printed together: a number that has no text of its own belongs to the hadith before it
o=sorted(hs,key=lambda h:h['n'][0])
for a,b in zip(o,o[1:]+[{'n':[7564]}]): a['n']=list(range(a['n'][0],b['n'][0]));assert a['n'],b['n']
for k in kitabs:
    for b in k['b']:
        if b['t'].startswith('إن الله وملائكته'): b['t']='{'+b['t']
        if b['t'].count('"')%2 and b['t'].endswith('"'): b['t']=b['t'][:-1].strip()
have=[n for h in hs for n in h['n']];print('twice',[n for n in have if have.count(n)>1],'missing',[n for n in range(1,7564) if n not in have])
print(len(kitabs),sum(len(k['b']) for k in kitabs),len(hs),sum(len(h['n']) for h in hs))
print('empty',[h['n'] for h in hs if not h['x']][:20],'untitled',sum(1 for k in kitabs for b in k['b'] if not b['t']))
print('short titles',[(k['n'],b['t'],b['x'][:1]) for k in kitabs for b in k['b'] if len(b['t'])<9][:100].__len__())
# --- the print: see collate.py
import importlib.util
spec=importlib.util.spec_from_file_location('collate',os.path.join(os.path.dirname(os.path.abspath(__file__)),'collate.py'))
collate=importlib.util.module_from_spec(spec);spec.loader.exec_module(collate)
done=collate.collate(kitabs,[JK,SHIA])
if os.environ.get('LOG'): open(os.environ['LOG'],'w').write('\n'.join(' | '.join(map(str,x)) for x in done))
print('collated',{w:sum(x[0]==w for x in done) for w in {x[0] for x in done}})
# --- harakat
P=re.compile('[\u200e\u200f]')
strip=lambda w:DIAC.sub('',w)
core=lambda w:re.sub('[^\u0621-\u064a]','',strip(w))
norm=lambda w:re.sub('[أإآٱ]','ا',core(w)).replace('ى','ي')
voc=[]
for r in csv.reader(open(CSVF,encoding='utf8')):
    if len(r)<2: continue
    voc+=[w for w in P.sub('',r[1]).split() if core(w)]
slots=[]
def each(f):
    for k in kitabs:
        k['t']=f(k['t'])
        for b in k['b']:
            b['t']=f(b['t']);b['x']=[f(x) for x in b['x']]
            for h in b['h']: h['x']=[f(x) for x in h['x']]
words=[]
each(lambda s:(words.extend(w for w in s.split() if core(w)),s)[1])
open(A,'w').write('\n'.join(norm(w) for w in words)+'\n')
open(B,'w').write('\n'.join(norm(w) for w in voc)+'\n')
out=subprocess.run(['diff','--speed-large-files',A,B],capture_output=True,text=True).stdout
i=j=0;mp={}
def run(n):
    global i,j
    if n>=3:
        for d in range(n): mp[i+d]=j+d
    i+=n;j+=n
for l in out.split('\n'):
    m=re.match(r'^(\d+)(?:,(\d+))?([acd])(\d+)(?:,(\d+))?$',l)
    if not m: continue
    a1=int(m[1]);a2=int(m[2] or a1);b1=int(m[4]);b2=int(m[5] or b1)
    if m[3]=='a': run(a1-i); j=b2
    elif m[3]=='d': run(a1-1-i); i=a2
    else: run(a1-1-i); i=a2;j=b2
run(len(words)-i)
idx=0;done=0;hw=hd=0
def voc_s(s):
    global idx,done
    o=[]
    for w in s.split():
        if core(w):
            v=voc[mp[idx]] if idx in mp else None
            if v is not None:
                vc=re.sub('[^\u0621-\u0652\u0670]','',v).replace('\u0640','')
                if core(vc)==core(w):
                    # letters and punctuation of the edition, marks of the other copy
                    c=core(w);pos=w.find(c) if c in w else -1
                    if pos>=0 and strip(w)==w: w=w[:pos]+vc+w[pos+len(c):];done+=1
            idx+=1
        o.append(w)
    return ' '.join(o)
import copy
bare=copy.deepcopy(kitabs)
each(voc_s)
print('words',len(words),'mapped',len(mp),'vocalised',done,done/len(words))
# letters must be untouched
b1=[];b2=[]
def coll(ks,a):
    for k in ks:
        a.append(k['t'])
        for b in k['b']:
            a.append(b['t']);a+=b['x']
            for h in b['h']: a+=h['x']
coll(bare,b1);coll(kitabs,b2)
assert [' '.join(x.split()) for x in b1]==[strip(x) for x in b2]
V=re.compile('[\u064b-\u0652]')
hh=[(sum(1 for w in x.split() if core(w)),sum(1 for w in x.split() if V.search(w))) for k in kitabs for b in k['b'] for h in b['h'] for x in h['x']]
print('in hadiths',sum(a[1] for a in hh)/sum(a[0] for a in hh))
os.makedirs(OUT,exist_ok=True)
for k in kitabs:
    with open(f"{OUT}/{k['n']:02d}.json",'w',encoding='utf8') as f:
        json.dump(k,f,ensure_ascii=False,indent=0,separators=(',',':'));f.write('\n')
