"""Builds data/hadith/bukhari/*.json, the text behind /hadith/bukhari/.

  python3 -I scripts/hadith/import-bukhari.py <openiti file> <open-hadith-data csv> data/hadith/bukhari

Letters, punctuation, order, headings and numbers: OpenITI 0256Bukhari.Sahih.Shamela0001681-ara1
(github.com/OpenITI/0275AH), the Sultaniyya print as reissued by Dar Tawq al-Najah. That file has no harakat.
Harakat: Open-Hadith-Data (github.com/mhashim6/Open-Hadith-Data). A word gets them only when its letters are
identical in both copies and it sits in a run of three or more matching words; every other word stays bare.
The script stops if any letter would change.
"""
import re,json,csv,os,subprocess,sys,tempfile
SRC,CSVF,OUT=sys.argv[1:4]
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
# numbers printed together: a gap belongs to the hadith before it
hs=[h for k in kitabs for b in k['b'] for h in b['h']]
for a,b in zip(hs,hs[1:]+[{'n':[7564]}]):
    a['n']=list(range(a['n'][0],b['n'][0]))
    assert a['n'],b['n']
print(len(kitabs),sum(len(k['b']) for k in kitabs),len(hs),sum(len(h['n']) for h in hs))
print('empty',[h['n'] for h in hs if not h['x']][:20],'untitled',sum(1 for k in kitabs for b in k['b'] if not b['t']))
print('short titles',[(k['n'],b['t'],b['x'][:1]) for k in kitabs for b in k['b'] if len(b['t'])<9][:100].__len__())
for x in log:
    print(x)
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
