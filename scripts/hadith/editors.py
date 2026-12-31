r"""Rulings of the editors of two books: data/hadith/<book>.editor.json, number (or anchor of a repeated number) -> ruling.

  python3 scripts/hadith/editors.py darimi <Shamela0021795> [<ShamAY0033928>]   Husayn Salim Asad, github.com/OpenITI/0275AH
  python3 scripts/hadith/editors.py ahmad <ShamAY0033964> [report]               Shuayb al-Arnaut, github.com/OpenITI/0250AH

Darimi: his notes stand in the very copy our text comes from, under the same number; the second file, another print with his rulings, is only a check.
Ahmad: our copy has no notes. The rulings stand in a digital copy of the Cordoba print, whose numbers differ from ours by a few, so each is
given to our hadith by the words of chain and text, in order (the Musnad repeats many hadiths with other chains). No clear match, no ruling.
Only the ruling as he put it is taken; a note without a ruling is left out. Nothing is inferred.
"""
import sys,re,json,glob
from collections import Counter,defaultdict
book,src,*more=sys.argv[1:]
REP=open(more[0],'w') if more and book=='ahmad' else None
plain=lambda s:re.sub('[\u0640\u064b-\u0652\u0670]','',s)
SAME={'ثنا':'حدثنا','انا':'اخبرنا','انبانا':'اخبرنا','نا':'حدثنا','ابن':'بن'}
def words(s):
    w=[re.sub('[أإآ]','ا',x).replace('ى','ي').replace('ة','ه') for x in re.findall('[ء-ي]+',plain(s))]
    return frozenset(SAME.get(x,x) for x in w)
RULED=re.compile(r'(?<![ء-ي])(?:و|ف)?(?:ال)?(?:إ?سناده?|صحيح|حسن|ضعيف|مرسل|منقطع|موقوف|مقطوع|موضوع|منكر|شاذ|معضل|جيد|قوي|رجاله|متفق|باطل|ثقات|مجهول|مرفوعه?|أثر|محتمل|انقطاع|متنه)(?![ء-ي])')
def files(b): return [json.load(open(f)) for f in sorted(glob.glob(f'data/hadith/{b}/*.json'),key=lambda f:int(re.findall(r'(\d+)\.json',f)[0]))]
ours=[(h.get('a') or str(h['n'][0]),h['n'],words(' '.join(h['x']))) for k in files(book) for b in k['b'] for h in b['h']]
def body(f):
    t=open(f,encoding='utf8').read().split('#META#Header#End#')[1]
    return re.sub(' +',' ',re.sub(r' ?(?:PageV\w+P\w+|ms\d+)(?= |\n|$)','',re.sub(r'\n~~',' ',t)))
sim=lambda a,b:2*len(a&b)/(len(a)+len(b)) if a and b else 0
clean=lambda r:re.sub(r'\s+([،.])',r'\1',' '.join(r.split())).strip(' .،-*')
def short(r):
    """a note that goes on for long is cut after a whole sentence, and shows it"""
    r=clean(r)
    if len(r)<300: return r
    i=max(r.rfind(x,40,300) for x in ('. ','... ','.. '));return (r[:i].rstrip(' .') if i>0 else r[:300].rsplit(' ',1)[0])+' …'
def align(theirs,band):
    """theirs: [(number, words)], both in order -> {index of theirs: index of ours}; order-preserving, best total likeness"""
    n,m=len(theirs),len(ours);NEG=-1e9;prev={0:0.};back=[];ofs=0
    pos={};k=0
    for j,(key,ns,w) in enumerate(ours):
        for x in ns: pos.setdefault(x,j)
    prev=None
    for i,(num,w) in enumerate(theirs):
        c=pos.get(num,min(num,m)-1);lo,hi=max(0,min(c-band[0],m)),min(m,c+band[1]+1)
        row={};bk={}
        if prev is None: prev={j:0. for j in range(lo,hi+1)}
        best=NEG
        top=max(prev);last=prev[top]
        for j in range(lo,hi+1): # row[j]: best with ours[:j] used
            up=prev.get(j,last if j>top else NEG);v,b=up,0
            if j>lo:
                if row[j-1]>v: v,b=row[j-1],1
                p=prev.get(j-1,last if j-1>top else NEG);s=sim(w,ours[j-1][2])-.6
                if s>0 and p+s>v: v,b=p+s,2
            row[j]=v;bk[j]=b
        back.append((lo,hi,bk));prev=row
    out={};i=n-1;j=max(prev,key=lambda j:(prev[j],-j))
    while i>=0:
        lo,hi,bk=back[i];j=min(j,hi)
        if j<lo: break
        b=bk[j]
        if b==2: out[i]=j-1;i-=1;j-=1
        elif b==1: j-=1
        else: i-=1
    return out
out={}
if book=='darimi':
    n=None;note=[];on=False;text=[];got=[]
    def flush():
        if n and note: got.append((n,words(' '.join(text)),clean(' '.join(note))))
    for l in body(src).split('\n'):
        if m:=re.match(r'# (\d+) *-(.*)',l) or re.match(r'### \|+ (\d+) *-(.*)',l): flush();n=int(m[1]);note=[];text=[m[2]];on=False;n=699 if n==672 and got and got[-1][0]>690 else n
        elif '[تعليق المحقق]' in l: on=True
        elif l.startswith('###'): on=False
        elif re.match(r'# ?(?:\[ص|$)',l): pass
        elif on: note.append(l[1:]);on=False # one paragraph; then the hadith goes on
        else: text.append(l[1:])
    flush()
    by=defaultdict(list)
    for key,ns,w in ours:
        for x in ns: by[x].append((key,w))
    none=0;away=[]
    for n,w,r in got:
        if not RULED.search(r): none+=1;continue
        key,o=max(by.get(n,[('',frozenset())]),key=lambda x:sim(w,x[1]))
        if sim(w,o)<.7: away.append((n,round(sim(w,o),2),r[:60]));continue
        out[key]=r
    print(len(got),'notes;',none,'without a ruling;',len(away),'whose words differ',away[:12])
else:
    t=re.sub(r'\n(?:# ?|### \|+ )','\n',body(src)).replace('الأرناؤوط :','الأرنؤوط :')
    P=list(re.finditer(r'(?<![\d/])(?<!/ )(\d{1,5}) - (?=\*? ?[ء-ي(\[{*])',t));keep=[];last=0
    for m in P: # a real entry goes on from the one before; other numbers stand in the notes
        if last<int(m[1])<=last+12: keep.append(m);last=int(m[1])
    theirs=[];rul=[]
    for a,b in zip(keep,keep[1:]+[None]):
        x=t[a.end():b.start() if b else len(t)];parts=re.split(r'تعليق شعيب الأرنؤوط ?:',x)
        rs=[short(re.split(r'\n',next((p[:m.start()] for m in re.finditer(r' (\d+) - ',p) if abs(int(m[1])-int(a[1]))<9),p).strip())[0]) for p in parts[1:]]
        theirs.append((int(a[1]),words(parts[0])));rul.append([r for r in rs if RULED.search(r)] if len(parts)>1 else None)
    A=align(theirs,(90,25));low=Counter() # their numbers run ahead of ours by up to some fifty
    for i,j in A.items():
        if rul[i] is None: low['no note']+=1
        elif not rul[i]: low['note without a ruling']+=1
        elif len(rul[i])>1: low['several under one number']+=1 # which report each belongs to is not marked
        else:
            s=sim(theirs[i][1],ours[j][2])
            if s<.75: low['words differ']+=1
            else: out[ours[j][0]]=rul[i][0]
    print(len(theirs),'entries there;',len(A),'matched;',dict(low),'; not matched',[theirs[i][0] for i in range(len(theirs)) if i not in A][:25])
    if len(sys.argv)>3:
        for i,j in A.items():
            if rul[i]: print(theirs[i][0],ours[j][0],round(sim(theirs[i][1],ours[j][2]),2),rul[i],file=REP)
        for i in range(len(theirs)):
            if i not in A: print(theirs[i][0],'NOMATCH',rul[i],file=REP)
    d=Counter(theirs[i][0]-ours[j][1][0] for i,j in A.items());print('difference of numbers',d.most_common(12))
json.dump(out,open(f'data/hadith/{book}.editor.json','w'),ensure_ascii=False,indent=0)
L=sorted(map(len,out.values()));print(book,len(ours),'hadiths;',len(out),'with a ruling; length',L[len(L)//2],L[-1])
