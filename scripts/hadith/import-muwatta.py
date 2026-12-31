r"""Builds data/hadith/muwatta/*.json, the text behind /hadith/muwatta/.

  python3 scripts/hadith/import-muwatta.py <openiti file> <open-hadith-data csv> \
      <JK000466> <Shia000901Vols> <Shamela0028107> data/hadith/muwatta

Letters, punctuation, order, headings and numbers: OpenITI 0179MalikIbnAnas.Muwatta.Shamela0001699-ara1 (github.com/OpenITI/0200AH),
a digital copy of the edition of Muhammad Fuad Abd al-Baqi (Dar Ihya al-Turath al-Arabi, Beirut), the transmission of Yahya ibn Yahya al-Laythi.
Its hadiths are numbered anew in every kitab; a number that the print uses twice gets an anchor of its own ("a").
lib.collate corrects ours where all the other copies agree against it.
Harakat: Open-Hadith-Data (github.com/mhashim6/Open-Hadith-Data); see lib.py.
"""
import re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib
SRC,CSVF,*OTHERS,OUT=sys.argv[1:]
SKIP=set();SWAP=set()
FIX=[((20,64),'أهل /60 بمكة','أهل بمكة'),((20,102),'أهل /60 البصرة','أهل البصرة'),((15,16),'به 0 فيقرأ','به فيقرأ'),((20,68),'#ويسعى@348','ويسعى'),((49,15),'مالك 6،','مالك،')]
kitabs=[];cur=tgt=None;page=False
L=[' '.join(re.sub(r'</?span[^>]*>|[\u200c\u200d]','',l).split()) for l in lib.body(SRC)]
for l in L:
    if l in ('#','','[ص]') or l.startswith('# [البحر'): continue
    if re.match(r'(# |### \|+ )\[ص: *\d+\]$',l): page=True;continue
    if m:=re.match(r'### \| (\d+) - (كتاب .*)',l): kitabs.append({'n':int(m[1]),'t':m[2],'b':[]});cur=tgt=None
    elif m:=re.match(r'### \|+ (.*)',l): cur={'t':m[1],'x':[],'h':[]};kitabs[-1]['b'].append(cur);tgt=cur['x']
    elif m:=re.match(r'# (\d+) *-$',l):
        if cur is None: cur={'t':'','x':[],'h':[]};kitabs[-1]['b'].append(cur)
        h={'n':[int(m[1])],'x':[]};cur['h'].append(h);tgt=h['x']
        same=sum(x['n']==h['n'] for b in kitabs[-1]['b'] for x in b['h'])
        if same>1: h['a']=m[1]+'abc'[same-1]
    else:
        assert l[:2]=='# ',l
        t=l[2:]
        if not lib.core(t): print('left out',t);continue
        if tgt is None: cur={'t':'','x':[],'h':[]};kitabs[-1]['b'].append(cur);tgt=cur['x']
        # a page of the print ends here: the sentence goes on, unless it was closed and Malik or Yahya begins to speak
        if page and tgt and not (re.search('[.؟»"}]$',tgt[-1]) and re.match('(قال|وقال|وسئل|سئل|وحدثني) ',t)): tgt[-1]+=' '+t
        else: tgt.append(t)
    page=False
for k in kitabs:
    for b in k['b']:
        if b['x']==['وحدثني']: b['x'][:]=[];b['h'][0]['x'][0]='وحدثني '+b['h'][0]['x'][0] # 36/49: its first word stands alone
        for x in [b['x']]+[h['x'] for h in b['h']]: # a sentence that the copy breaks in two; verses and the letter in 17/23 keep their lines
            for i in range(len(x)-1,0,-1):
                if re.search('[ء-ي]$',x[i-1]) and not re.match('(و?(قال|حدثني|سئل)|ودخل|يخفض|في أربع) ',x[i]) and ' ... ' not in x[i-1]+x[i]: x[i-1]+=' '+x.pop(i)
for o,k in list(lib.texts(kitabs)): o[k]=re.sub('^، ','',o[k])
for o,k in lib.texts(kitabs): o[k]=' '.join(re.sub(r' ([،:.؟])(?=\s|$)',r'\1',o[k].replace(',','،')).split())
if os.environ.get('RAW'): exec(open(os.environ['RAW'],encoding='utf8').read())
hs=[h for k in kitabs for b in k['b'] for h in b['h']]
print(len(kitabs),'kitabs,',sum(len(k['b']) for k in kitabs),'babs,',len(hs),'hadiths; empty',[h['n'] for h in hs if not h['x']])
for k in kitabs:
    n=[h['n'][0] for b in k['b'] for h in b['h']]
    if n!=list(range(1,len(n)+1)): print(k['n'],'jumps',[(a,b) for a,b in zip([0]+n,n) if b!=a+1],'last',n[-1])
log=[]
lib.collate(kitabs,OTHERS,SKIP,SWAP,log)
at={(k['n'],h.get('a',h['n'][0])):h['x'] for k in kitabs for b in k['b'] for h in b['h']}
for n,old,new in FIX:
    i=[j for j,x in enumerate(at[n]) if old in x];assert i,(n,old)
    at[n][i[0]]=at[n][i[0]].replace(old,new)
for k in kitabs:
    for b in k['b']: b['t']=b['t'].replace('باب ما جاء بالتأمين','باب ما جاء في التأمين')
lib.tidy(kitabs)
if os.environ.get('LOG'): open(os.environ['LOG'],'w').write('\n'.join(' | '.join(map(str,x)) for x in log))
lib.vocalise(kitabs,CSVF)
lib.write(kitabs,OUT)
