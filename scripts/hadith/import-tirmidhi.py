r"""Builds data/hadith/tirmidhi/*.json, the text behind /hadith/tirmidhi/.

  python3 scripts/hadith/import-tirmidhi.py <openiti file> <open-hadith-data csv> \
      <Shia001735Vols> <Shamela0007895> <JK000140> data/hadith/tirmidhi

Letters, punctuation, order, headings and numbers: OpenITI 0279Tirmidhi.Sunan.Shamela0001435 (github.com/OpenITI/0300AH),
a digital copy of the edition of Ahmad Muhammad Shakir, Muhammad Fuad Abd al-Baqi and Ibrahim Atwa Awad (al-Halabi, 1395).
That copy has dropped the words "قال أبو عيسى" everywhere; they are put back from JK000140, a copy of the same edition,
which also shows where the numbers that ours lacks begin, and
supplies the sixteen hadiths that ours has lost (LOST). lib.collate compares with all three other copies.
Harakat: Open-Hadith-Data (github.com/mhashim6/Open-Hadith-Data); see lib.py.
"""
import re,sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib
SRC,CSVF,*OTHERS,OUT=sys.argv[1:]
LAST=3956
LOST=(611,612,980,1823,1842,1973,3078,3172,3308,3374,3413,3515,3582,3767,3793,3956)
raw=open(SRC,encoding='utf8').read().split('#META#Header#End#',1)[1].translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))
raw=re.sub(r' ?\bms\d{3,5}\b| *PageV\d+P\d+ *|\bhtml\b|[\u200c\u200d]',' ',raw)
raw=re.sub(r'\n#? *\n~~باب:? ',r'\n### || باب ',raw).replace('\n~~',' ')
raw=re.sub(r' *@ *Q[BE] *@ *',' ',raw)
def marks_paired(t):
    """drops a « or » that has no partner, and pairs that open on a comma"""
    out=list(t);op=None
    for i,c in enumerate(t):
        if c=='«':
            if op is not None: out[op]=''
            op=i
        elif c=='»':
            if op is None: out[i]=''
            elif t[op+1:op+2] in '،.:': out[op]=out[i]=''
            op=None
    if op is not None: out[op]=''
    return ''.join(out)
# What the digital copy put between «» though it is al-Tirmidhi's own remark
REMARK=re.compile(r'[«"،.: ]*(?:و?هذا (?:ال)?حديث|و?هذا أصح|و?لا يصح|و?لم ي(?:ذكر|رفع)|و?أصح |لا أعرف|و?في الباب|و?حديث|و?قد |و?رو[ىي] |و?العمل|و?هو |و?هكذا|و?أبو |و?اسمه|و?سألت|و?سمعت محمد|و?إنما |و?لا نعرف|و?ليس |و?اختلف|و?ذهب|و?كره|و?رخص|و?قال بعض|و?معنى|و?غريب|و?حسن |و?بعض |و?اختار|و?شدد|و?رأى)')
kitabs=[];cur=ent=None;fresh=True
def bab(t):
    global cur,ent
    cur={'t':' '.join(t.split()),'x':[],'h':[]};kitabs[-1]['b'].append(cur);ent=None
for l in raw.split('\n'):
    l=l.strip()
    if l in ('','#'): continue
    if m:=re.match(r'### \| (?:(\d+) - )?(.*)',l):
        if m[1]: kitabs.append({'n':int(m[1]),'t':' '.join(m[2].split()),'b':[]});cur=ent=None
        else: bab(m[2]) # parts to which the edition gives no number stand as headings in the kitab before
    elif m:=re.match(r'### \|\|\| (\d+)',l):
        n=int(m[1])
        if cur is None: bab('')
        ent={'n':[n],'x':[]};cur['h'].append(ent);fresh=True
    elif m:=re.match(r'### \|\| (.*)',l): bab(m[1])
    else:
        t=re.sub('^# *','',l);matn=t.startswith('@MATN@');t=' '.join(t.replace('@MATN@','').split())
        if re.sub(r'[«»"،:. ]','',t)=='': continue
        if cur is None: bab('')
        x=(ent or cur)['x']
        if matn and REMARK.match(t) and ent and x and not re.search('(قال|يقول|وسلم|تقول|قالت):?$',x[-1]):
            t=re.sub(r'^[«"] ?| ?["»](?=[،.: ]*$)','',t)
        if x and not fresh: x[-1]+=' '+t
        else: x.append(t)
        fresh=False
# the words of our copy beside those of JK000140
jk=[];start={}
for l in re.sub(r' ?\bms\d+\b|PageV\d+P\d+|\[\d+\]','',open(OTHERS[-1],encoding='utf8').read().split('#META#Header#End#',1)[1].replace('\n~~',' ')).split('\n'):
    if m:=re.match(r'### \|\|\| (\d+)',l): start.setdefault(int(m[1]),len(jk));continue
    jk+=[lib._loose(w) for w in re.sub('^#+ ?','',l).split() if lib._loose(w)]
pos=[];words=[];owner={}
for k in kitabs:
    for b in k['b']:
        for h in b['h']: owner[id(h['x'])]=(b,h)
for o,k in lib.texts(kitabs):
    for i,w in enumerate(o[k].split()):
        if lib._loose(w): pos.append((o,k,i));words.append(lib._loose(w))
at={};i=j=0 # index in jk -> index in ours
for (a,b),(c,d) in [*lib._diff(words,jk),((len(words),)*2,(len(jk),)*2)]:
    assert a-i==c-j
    at.update((j+q,i+q) for q in range(a-i));i,j=b,d
have={n for k in kitabs for b in k['b'] for h in b['h'] for n in h['n']}
marks=collections.defaultdict(list) # (holder, key) -> [(word index, what stands before that word)]
def near(p): # the word of ours at jk word p, or the one after the word at p-1
    if p in at: return at[p]
    return at[p-1]+1 if p-1 in at else None
for n in sorted(set(range(1,LAST+1))-have-{458,*LOST}):
    q=near(start[n]) if n in start else None
    assert q,n
    if q: o,k,i=pos[q];marks[id(o),k].append((i,n))
say=['قال','ابو','عيسي'];lost=put=0
for p in range(len(jk)-3):
    if jk[p:p+3]!=say or p in at: continue
    a=at.get(p-1);b=at.get(p+3)
    q=b if b is not None else a+1 if a is not None else None
    if q is None or q>=len(pos): lost+=1;continue
    o,k,i=pos[q]
    if id(o) not in owner: lost+=1;continue
    marks[id(o),k].append((i,'say'));put+=1
print('قال أبو عيسى put back',put,'without a place',lost)
def entries(xs,n):
    """the paragraphs of a hadith, or of a bab whose number our copy lacks, cut at the marks"""
    out=[({'n':[n]},[])]
    for i,x in enumerate(xs):
        ws=x.split();prev=0;part=[]
        for w,what in sorted(set(marks.get((id(xs),i),[])),key=lambda m:(m[0],m[1]=='say')):
            if ws[prev:w]: out[-1][1].append(' '.join(part+ws[prev:w]));part=[]
            prev=w
            if what=='say': part=['قال أبو عيسى:']
            elif i==w==0: out[-1][0]['n']=[what]
            else: out.append(({'n':[what]},[]))
        out[-1][1].append(' '.join(part+ws[prev:]))
    return [{**g,'x':x} for g,x in out]
for k in kitabs:
    for b in k['b']:
        hs=[g for h in b['h'] for g in entries(h['x'],h['n'][0])]
        if b['x'] and b['x'][0][0]=='«': b['t']+=' '+b['x'].pop(0) # a saying that belongs to the heading
        b['h']=[]
        for h in hs: # a further route or part under the same number
            if b['h'] and b['h'][-1]['n']==h['n']: b['h'][-1]['x']+=h['x']
            else: b['h'].append(h)
# --- hadiths that our digital copy has lost, from JK000140 (which has no punctuation)
lines=re.sub(r' ?\bms\d+\b|PageV\d+P\d+| *\[\d+\]','',open(OTHERS[-1],encoding='utf8').read().replace('\n~~',' ')).split('\n')
for n in LOST:
    i=next(i for i,l in enumerate(lines) if l.strip()==f'### ||| {n}')
    t=re.sub(r'@QB@ *',' {',re.sub(r' *@QE@','}',lines[i+1][2:]));t=re.sub(r'(?<!\S)(عن|حدثنا|حدثني|أخبرنا) بن ',r'\1 ابن ',t)
    t=re.sub(r'(?<=[ء-ي]) \* ',' ',t).replace(' حدثنا بن ',' حدثنا ابن ')
    h={'n':[n],'x':[' '.join(x.split()) for x in re.split('(?=قال أبو عيسى)',t) if x.strip()]}
    k,j=next((k,j) for k in kitabs for j,b in enumerate(k['b']) if any(e['n'][-1]==n-1 for e in b['h']))
    if m:=re.match(r'### \|\| \( \d+ (.*?) \)',lines[i-1]): k['b'].insert(j+1,{'t':m[1],'x':[],'h':[h]})
    else: hs=k['b'][j]['h'];hs.insert(next(q for q,e in enumerate(hs) if e['n'][-1]==n-1)+1,h)
E=[h for k in kitabs for b in k['b'] for h in b['h']]
next(h for h in E if h['n']==[457])['n'].append(458) # the edition gives the second number to the remark after it; no copy marks the place
lib.numbers(kitabs,LAST)
log=[]
lib.collate(kitabs,OTHERS,(),(),log)
for o,k in lib.texts(kitabs):
    x=re.sub(r' +([،.:؛؟])',r'\1',o[k]);x=re.sub(r'[،:]+(?=[.:])|(?<=[.])[،:]+','',x);o[k]=' '.join(re.sub(r'[،:]$','',re.sub(r' +([،.:؛؟])',r'\1',marks_paired(re.sub(' *@ *Q[BE] *@ *',' ',x)))).split())
lib.tidy(kitabs)
if os.environ.get('LOG'): open(os.environ['LOG'],'w').write('\n'.join(' | '.join(map(str,x)) for x in log))
lib.vocalise(kitabs,CSVF)
i=[h for h in E if h['n']==[1770]];i[1]['a']='1770-2' # the edition repeats this number for the next bab
lib.write(kitabs,OUT)
