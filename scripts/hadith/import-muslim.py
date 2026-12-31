r"""Builds data/hadith/muslim/*.json, the text behind /hadith/muslim/.

  python3 scripts/hadith/import-muslim.py <openiti file> <open-hadith-data csv> \
      <Shia001723Vols> <ShamAY0033938> <JK000109> data/hadith/muslim

Letters, punctuation, order, headings and numbers: OpenITI 0261Muslim.Sahih.Shamela0001727-ara1 (github.com/OpenITI/0275AH),
a digital copy of the edition of Muhammad Fuad Abd al-Baqi. That edition gives a hadith two numbers: n, which runs through
the book to 3033 and which all routes of one hadith share, wherever they stand; and s, which runs through one kitab.
  a: the anchor of an entry whose n has come before, "<n>-<which time>"
JK000109 is a copy of the same edition that writes n before every route: it supplies n where ours has none, and is
one of the three copies that lib.collate compares with.
Harakat: Open-Hadith-Data (github.com/mhashim6/Open-Hadith-Data); see lib.py.
"""
import re,sys,os,difflib,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib
SRC,CSVF,*OTHERS,OUT=sys.argv[1:]
SKIP=set();SWAP=set()
FIX=[]
raw=open(SRC,encoding='utf8').read().split('#META#Header#End#',1)[1]
raw=re.sub(r' ?\bms\d{3,5}\b','',raw.replace('\n~~',' '))
kitabs=[];tgt=None;ent=None;page=False;E=[]
def bab(t):
    global tgt,ent
    kitabs[-1]['b'].append({'t':t,'x':[],'h':[]});tgt=kitabs[-1]['b'][-1]['x'];ent=None
def entry(s,n):
    global tgt,ent
    if not kitabs[-1]['b']: bab('')
    ent={'n':n,'s':s,'x':[],'k':len(kitabs)-1};kitabs[-1]['b'][-1]['h'].append(ent);tgt=ent['x']
heading=lambda t:re.sub(r'^\* *|\s*"$','',re.sub(r'^(\d+)? *- *|^\d+ +(?=باب)','',t)).strip()
def put(t):
    global page
    t=' '.join(t.split())
    if not t: return
    if tgt and (page or t[0] in '،:؛.؟»)' or tgt[-1][-1] in '،:'): tgt[-1]+=('' if t[0] in '،:؛.؟»)' else ' ')+t
    else: tgt.append(t)
    page=False
# two bab headings that the copy has as hadiths
raw=re.sub(r'### \$ \d+ -\n# باب\n# \[ص: \d+\]\n# (.*)',r'### || باب \1',raw)
for old,new in (('# - (512)','# (512)'),('الله xsتعالى','الله تعالى'),('بطوله، N (','بطوله'),('منه. . ولم','منه. ولم'),('بعدي} ، ','بعدي}، ')): raw=raw.replace(old,new)
# the introduction sets this hadith without its number
raw=raw.replace('# وحدثنا عبيد الله بن معاذ العنبري، حدثنا أبي، ح وحدثنا محمد بن المثنى،','### $ 5 - وحدثنا عبيد الله بن معاذ العنبري، حدثنا أبي، ح وحدثنا محمد بن المثنى،',1)
for l in raw.split('\n'):
    l=re.sub(r'\s*PageV\d+P\d+\s*',' ',l).rstrip()
    if l.strip() in ('','#'): continue
    if re.match(r'^# \[ص: *\d*\]$',l): page=True;continue
    if m:=re.match(r'### \| (?:(\d+) - )?(.*)',l):
        # the only part without a number of its own: its hadiths run on from those of kitab 50
        if m[2].startswith('كتاب صفة القيامة'): bab(m[2]);continue
        kitabs.append({'n':int(m[1] or 0),'t':' '.join(m[2].split()),'b':[]});ent=tgt=None
    elif m:=re.match(r'### \|\| (.*)',l): bab(heading(m[1]))
    elif l=='### $ كتاب الرقاق': bab('كتاب الرقاق')
    elif m:=re.match(r'### \$ *(\d+) *- *\d*$',l): entry(int(m[1]),None)
    elif m:=re.match(r'### \$ *(\d*) *(.*)',l):
        if not(ent and ent['s'] and not ent['x']): entry(None,None)
        ent['n']=int(m[1]) if m[1] else ent['n']
        put(m[2])
    else:
        t=re.sub('^# ','',l)
        if t.startswith('(...) '): v=ent['n'];entry(None,v);t=t[6:]
        m=re.match(r'\((\d+)(?:\)| -|(?= و?حدث)) *(.*)',t)
        if m and int(m[1])>4 and (ent is None or ent['x']): entry(None,None) # a further route, or a hadith whose s was lost
        if ent is not None and not ent['x']:
            if m: ent['n']=int(m[1]);t=m[2]
            elif t.startswith(') '): t=t[2:]
        if tgt is None: bab('')
        t=re.sub(r' *\[ص: *\d*\] *',' ',t)
        put(t)
for k in kitabs:
    for b in k['b']: b['h']=[h for h in b['h'] if h['x']]
E=[h for k in kitabs for b in k['b'] for h in b['h']]
for h in E:
    if h['n'] and h['n']>3033: assert str(h['n'])=='293429352935';h['n']=2935
# --- n from the other copy of the edition
def key(t):
    ws=[lib._loose(w) for w in re.sub(r'PageV\d+P\d+|ms\d+','',t).split()]
    return tuple({'بن':'ابن','وبن':'وابن'}.get(w,w) for w in ws if w and w!='ح')
J=[(int(m[1]),key(m[2])) for x in open(OTHERS[-1],encoding='utf8').read().split('#META#Header#End#')[1].replace('\n~~',' ').split('\n') if (m:=re.match(r'# (\d+) (.*)',x))]
T=[key(' '.join(h['x'])) for h in E]
jn={}
for size in (9,6):
    sm=difflib.SequenceMatcher(None,[t[:size] for t in T],[j[1][:size] for j in J],False)
    for i,j,n in sm.get_matching_blocks():
        for q in range(n): jn.setdefault(i+q,J[j+q][0])
# where the two copies differ each place was read: ours is right only in OURS, and JK000109 joins some numbers into one
OURS={(1251,1215),(1748,1784)}
last=0;guess=[]
for i,h in enumerate(E):
    j=jn.get(i)
    if h['n'] and j and j<3034 and h['n']!=j and (h['n'],j) not in OURS: h['n']=j
    if not h['n']: h['n']=jn.get(i)
    if not h['n']: h['n']=last;guess.append((h['k'],h['s'],last,' '.join(T[i][:9])))
    last=h['n']
print('n taken from the hadith before:',len(guess));[print('  ',*g) for g in guess]
MORE={'وقالت: أسماء بنت أبي بكر':2293}
for h in E:
    for t,n in MORE.items():
        if h['x'][0].startswith(t): h['n']=n
if os.environ.get('LOG'):
    for i,h in enumerate(E):
        if i in jn and jn[i]!=h['n']: print('n differs',kitabs[h['k']]['n'],h['s'],h['n'],'JK',jn[i],'around',[e['n'] for e in E[max(0,i-3):i+4]],' '.join(T[i][:7]))
# n that the print sets inside a hadith, at a further saying of it
have={h['n'] for h in E}
for h in E: h['n']=[h['n']]
for n in sorted(set(range(1,3034))-have):
    at=[i for i,t in enumerate(T) for m,j in J if m==n and n-12<E[i]['n'][0]<n and ' '.join(j[:7]) in ' '.join(t)]
    if at: E[at[-1]]['n'].append(n)
    else: print('no place for',n,[' '.join(j[:9]) for m,j in J if m==n])
for h in E:
    if h['n'][0]==1697: h['n'].append(1698)
# --- s: slips of the digital copy, and lines after a hadith that repeat its number
# n that both copies have wrong or lost, by kitab and s; the sequence and the usual citations of the book settle them
N={(11,33):937,(14,6):1173,(15,464):1367,(28,39):1683,(33,15):1824,**{(12,s):1065 for s in range(149,154)}}
prev=0;pk=None
for i,h in enumerate(E):
    if h['k']!=pk: prev=0;pk=h['k']
    v=h['s'];nx=next((e['s'] for e in E[i+1:i+6] if e['k']==pk and e['s']),None)
    if v is None and kitabs[pk]['n']==1 and prev<73: v=prev+1
    if v is None: pass
    elif v==prev+1: prev=v
    elif prev<v<=prev+3 and nx in (v+1,None): prev=v
    elif nx==prev+2: prev=v=prev+1
    else: v=None
    h['s']=v
    if (kitabs[pk]['n'],v) in N: h['n'][0]=N.pop((kitabs[pk]['n'],v))
assert not N,N
seen=collections.Counter()
for h in E:
    n=h['n'][0];seen.update(h['n']);del h['k']
    if not h['s']: del h['s']
    if seen[n]>1: h['a']=f'{n}-{seen[n]}'
alln={n for h in E for n in h['n']}
print(len(kitabs),'kitabs',sum(len(k['b']) for k in kitabs),'babs',len(E),'entries; numbers missing',sorted(set(range(1,3034))-alln))
log=[]
lib.collate(kitabs,OTHERS,SKIP,SWAP,log)
for n,old,new in FIX:
    at=[(h['x'],i) for h in E if n in h['n'] for i,x in enumerate(h['x']) if old in x];assert at,(n,old)
    for o,i in at: o[i]=o[i].replace(old,new)
lib.tidy(kitabs)
if os.environ.get('LOG'): open(os.environ['LOG'],'w').write('\n'.join(' | '.join(map(str,x)) for x in log))
lib.vocalise(kitabs,CSVF)
lib.write(kitabs,OUT)
