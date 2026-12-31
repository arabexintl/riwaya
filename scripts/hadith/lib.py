"""Shared by the import scripts of the books after Bukhari: reading an OpenITI file, harakat, writing.

A book is a list of kitabs {'n','t','b'}, each with babs {'t','x','h'} and hadiths {'n','x'}; see src/lib/hadith.ts.
"""
import collections,copy,csv,json,os,re,subprocess,sys,tempfile
DIAC=re.compile('[\u064b-\u0652\u0670\u0640]')
strip=lambda w:DIAC.sub('',w)
core=lambda w:re.sub('[^\u0621-\u064a]','',strip(w))
norm=lambda w:re.sub('[أإآٱ]','ا',core(w)).replace('ى','ي')

def body(path):
    """lines of the text after the metadata, continuation lines joined, milestones and page tags removed; page breaks as [ص]"""
    raw=open(path,encoding='utf8').read().split('#META#Header#End#',1)[1]
    raw=re.sub(r' ?\bms\d{3,5}\b','',re.sub(r'\n~~',' ',raw))
    out=[]
    for l in raw.split('\n'):
        l=re.sub(r'PageV\d+P\d+','',l).rstrip()
        if re.match(r'^### \| \[ص: *\d*\]$',l): out.append('[ص]')
        elif l not in ('','#'): out.append(l)
    return out

def texts(kitabs):
    """every string of the book, in reading order, as (holder, key)"""
    for k in kitabs:
        yield k,'t'
        for b in k['b']:
            yield b,'t'
            for i in range(len(b['x'])): yield b['x'],i
            for h in b['h']:
                for i in range(len(h['x'])): yield h['x'],i

def numbers(kitabs,last):
    """a number without text of its own belongs to the hadith before it; reports numbers that come twice or not at all"""
    hs=[h for k in kitabs for b in k['b'] for h in b['h']]
    have=[n for h in hs for n in h['n']]
    print(len(kitabs),'kitabs,',sum(len(k['b']) for k in kitabs),'babs,',len(hs),'hadiths; twice',sorted({n for n in have if have.count(n)>1}),'missing',sorted(set(range(1,last+1))-set(have)),
          'empty',[h['n'] for h in hs if not h['x']],'out of order',[b for a,b in zip(have,have[1:]) if b!=a+1])

def _words(path):
    s=open(path,encoding='utf8').read().split('#META#Header#End#',1)[1]
    s=re.sub(r'<[^>]*>|PageV\d+P\d+|\bms\d+\b|\[ص: *\d*\]|\(\d+\)|\n~~|["«»]|(?<!\S)-','' ' ',s)
    return [w.strip('-') for w in s.split() if core(w)]
_loose=lambda w:norm(w).replace('ة','ه').replace('ء','').replace('ؤ','و').replace('ئ','ي')

LEAN={'إذا','في','من','إن','أن','على','عن','إلى','ما','هم','أنه','إني','فلم','كان','أنا','فرأيت','فقد','يا','هذا','أتاها','ائتوني','ثم','أبي','أبا','بن','ابن','كل'}

def _diff(a,b):
    d=tempfile.mkdtemp()
    for f,ws in (('a',a),('b',b)):
        with open(f'{d}/{f}','w') as h: h.write('\n'.join(ws)+'\n')
    for m in re.finditer(r'(?m)^(\d+)(?:,(\d+))?([acd])(\d+)(?:,(\d+))?$',subprocess.run(['diff','--speed-large-files',d+'/a',d+'/b'],capture_output=True,text=True).stdout):
        a1,b1=int(m[1]),int(m[4])
        yield (a1,a1) if m[3]=='a' else (a1-1,int(m[2] or a1)),(b1,b1) if m[3]=='d' else (b1-1,int(m[5] or b1))

def collate(kitabs,files,skip=(),swap=(),log=None):
    """Mistakes of our digital copy alone, against OpenITI files of other printings. Only where every one of them has the
    same words: a word or phrase that ours has lost is put back, and words run together or split are set right. Another
    word in place of ours is a reading of the edition unless `swap` says it is a slip: (hadith number, our word).
    Nothing is touched where a bracket or a reference is involved. Letters come from the last file; skip: numbers to leave."""
    pos=[];ours=[]   # word -> (holder, key, index in its string, name of the place)
    where={}
    for k in kitabs:
        for b in k['b']:
            for h in b['h']: where[id(h['x'])]=h['n'][0]
    for o,k in texts(kitabs):
        for i,w in enumerate(o[k].split()):
            if _loose(w): pos.append((o,k,i,where.get(id(o),'heading')));ours.append(w)
    found=[]
    for f in files:
        ws=_words(f);ws=[w for w in ws if _loose(w)]
        found.append({a:[ws[i] for i in range(*b)] for a,b in _diff([_loose(w) for w in ours],[_loose(w) for w in ws])})
    forms=collections.defaultdict(collections.Counter)
    for w in ours: forms[_loose(w)][core(w)]+=1
    def spell(w): # our own way of writing the word (alif, final ya), if it is a common one
        c=forms[_loose(w)];best=max(c,key=c.get,default=core(w));return w.replace(core(w),best) if c[core(w)]*20<c[best] else w
    edits=[]
    for (a,b),t in sorted(found[-1].items()):
        if not all((a,b) in r and [_loose(w) for w in r[a,b]]==[_loose(w) for w in t] for r in found[:-1]): continue
        old=ours[a:b];name=pos[a if a<b else a-1][3]
        if name in skip or re.search(r'[\[\]{}()\d\u200d]',' '.join(old+t)): continue
        if not t or not old and name=='heading': continue
        if old and _loose(''.join(old))!=_loose(''.join(t)) and (name,core(old[0])) not in swap: continue
        if a<b and pos[a][0] is not pos[b-1][0]: continue
        edits.append((a,b,[spell(w) for w in t]))
    for a,b,t in reversed(edits):
        o,k,i,name=pos[a if a<b else a-1];ws=o[k].split();bare=[re.sub('[^\u0621-\u064a]+$','',w) for w in t]
        before=' '.join(ws[max(0,i-3):i+b-a+4])
        if a==b:
            new=t[:-1]+bare[-1:]
            # the sign after the word before moves behind what is added, unless the added words open or run on into the next
            if re.match('[وف]|قال$',bare[0]) or bare[-1] in LEAN: new[-1]+=re.sub('[^،:]','',t[-1])
            else: m=re.match('^(.*?)([^\u0621-\u064a]*)$',ws[i]);ws[i]=m[1];new[-1]+=m[2] or re.sub('[^،:]','',t[-1])
            ws[i+1:i+1]=new
        else:
            j=i+b-a-1;new=t[:-1]+bare[-1:]
            new[0]=re.match('^[^\u0621-\u064a]*',ws[i])[0]+new[0];new[-1]+=re.search('[^\u0621-\u064a]*$',ws[j])[0];ws[i:j+1]=new
        o[k]=' '.join(ws)
        if log is not None: log.append((name,before,' '.join(ws[max(0,i-3):i+len(t)+4])))
    print('collated',len(edits),'places')

def tidy(kitabs):
    """words and marks that the digital copies dropped or doubled"""
    for o,k in texts(kitabs):
        t=re.sub(r'(?<!\S)رسول (?=صلى الله)','رسول الله ',o[k])
        t=re.sub(r'(رضي) (عنه(ما|ا|م)?(?!\w))',r'\1 الله \2',t)
        t=re.sub(r' ?\[البحر [^\]]*\]','',t).strip() # names of metres that al-Shamela puts before verses
        t=re.sub('^- (?=[ء-ي])','',t)
        o[k]=re.sub('،،+','،',t).replace('» ،','»،')

def vocalise(kitabs,csvf):
    """Harakat of Open-Hadith-Data. A word gets them only when its letters are the same in both copies and it stands in a
    run of three or more matching words; every other word stays bare. Stops if any letter would change."""
    voc=[]
    csv.field_size_limit(10**8)
    for r in csv.reader(open(csvf,encoding='utf8')):
        if len(r)>1: voc+=[w for w in re.sub('[\u200e\u200f]','',r[1]).split() if core(w)]
    words=[w for o,k in texts(kitabs) for w in o[k].split() if core(w)]
    d=tempfile.mkdtemp()
    for f,ws in (('a',words),('b',voc)):
        with open(f'{d}/{f}','w') as h: h.write('\n'.join(map(norm,ws))+'\n')
    out=subprocess.run(['diff','--speed-large-files',d+'/a',d+'/b'],capture_output=True,text=True).stdout
    i=j=0;mp={}
    def run(n):
        nonlocal i,j
        if n>=3: mp.update((i+q,j+q) for q in range(n))
        i+=n;j+=n
    for l in out.split('\n'):
        m=re.match(r'^(\d+)(?:,(\d+))?([acd])(\d+)(?:,(\d+))?$',l)
        if not m: continue
        a1=int(m[1]);a2=int(m[2] or a1);b2=int(m[5] or m[4])
        run((a1 if m[3]=='a' else a1-1)-i)
        if m[3]!='a': i=a2
        if m[3]!='d': j=b2
    run(len(words)-i)
    before=[o[k] for o,k in copy.deepcopy(list(texts(kitabs)))]
    idx=done=0
    for o,k in list(texts(kitabs)):
        line=[]
        for w in o[k].split():
            c=core(w)
            if c:
                if idx in mp:
                    v=re.sub('[^\u0621-\u0652\u0670]','',voc[mp[idx]]).replace('\u0640','')
                    if core(v)==c and strip(w)==w and c in w: w=w.replace(c,v,1);done+=1
                idx+=1
            line.append(w)
        o[k]=' '.join(line)
    assert [' '.join(x.split()) for x in before]==[strip(o[k]) for o,k in texts(kitabs)]
    print('words',len(words),'with harakat',done,round(done/len(words),3))

def write(kitabs,out):
    os.makedirs(out,exist_ok=True)
    for k in kitabs:
        for b in k['b']:
            for h in [b,*b['h']]: h['x']=[x for x in h['x'] if x]
        with open(f"{out}/{k['n']:02d}.json",'w',encoding='utf8') as f:
            json.dump(k,f,ensure_ascii=False,indent=0,separators=(',',':'));f.write('\n')
