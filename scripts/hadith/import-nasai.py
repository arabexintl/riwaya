r"""Builds data/hadith/nasai/*.json, the text behind /hadith/nasai/.

  python3 scripts/hadith/import-nasai.py <openiti file> <open-hadith-data csv> \
      <ShamAY0033998> <Shia001740Vols> <JK000130> data/hadith/nasai

Letters, punctuation, order, headings and numbers: OpenITI 0303Nasai.Sunan.Shamela0000829-ara1 (github.com/OpenITI/0325AH),
a digital copy of the edition of Abd al-Fattah Abu Ghudda (Maktab al-Matbuat al-Islamiyya, Aleppo, 2nd ed., 1406/1986).
JK000130 is an older digital copy with the same numbers. lib.collate corrects ours where all three other copies agree against it.
Harakat: Open-Hadith-Data (github.com/mhashim6/Open-Hadith-Data); see lib.py.
"""
import re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib
SRC,CSVF,*OTHERS,OUT=sys.argv[1:]
SKIP={1065,23,155};SWAP=set();FIX=[(3458,'رحمك û الله','رحمك الله'),(626,'خبرنا محمد','أخبرنا محمد'),(495,'فقال سمعت: أبي','فقال: سمعت أبي'),(213,'قال حدثنا: شعبة','قال: حدثنا شعبة'),(632,'فقال قد: «أمرتك','فقال: «قد أمرتك'),(2599,'قال حدثنا: محمد','قال: حدثنا محمد')]
kitabs=[];cur=tgt=None;head=note=False
def newbab(t):
    global cur,tgt
    cur={'t':t,'x':[],'h':[]};kitabs[-1]['b'].append(cur);tgt=cur['x']
body=lib.body(SRC)
for i,l in enumerate(body):
    span=False # a heading of several lines runs on to the one that closes its tag
    for q in body[i:]:
        if q[0:3]=='###': break
        if '</span>' in q: span=True;break
    l=' '.join(re.sub(r'</?span[^>]*>|[\u200c\u200d]','',l).split())
    if m:=re.match(r'### \| (\d+) - *(.*)',l): kitabs.append({'n':int(m[1]),'t':m[2],'b':[]});cur=tgt=None;head=note=False
    elif m:=re.match(r'### \|\|\| (\d+) *-',l):
        n=[int(m[1])];note=False
        if cur is None: newbab('')
        if cur['h'] and cur['h'][-1]['n']==n: tgt=cur['h'][-1]['x']  # a further route or part under the same number
        else: cur['h'].append({'n':n,'x':[]});tgt=cur['h'][-1]['x']
        head=False
    elif m:=re.match(r'### \|\| ?(.*)',l):
        if m[1]=='[أذان الراعي]': continue  # belongs to the marginal note
        newbab(m[1]);head=True;note=False
    else:
        assert l[0]=='#',l
        t=re.sub(r'(?<!\d)0$','',l[1:].strip()).strip()
        if t.startswith('ورد في هامش المطبوع'): note=True
        if note: print('note left out:',t[:90]);continue
        if not lib.core(t): continue
        if cur and cur['t']=='الرخصة في ترك ذلك' and t in ('قال','البخاري'): continue  # stray words after a heading, in no other copy
        if tgt is None: newbab('')
        if head and (span or re.fullmatch(r'\[[^\]]*: \d+\].*|في|الحضر',t)): cur['t']+=' '+t;continue
        if t=='أول وقت الصبح "': newbab('أول وقت الصبح');continue
        if t=='(25 ما يقول في قيامه ذلك)': newbab('ما يقول في قيامه ذلك');continue
        if cur['h'] and cur['h'][-1]['n']==[216] and len(tgt)>1 and len(tgt[-1])<30: tgt[-1]+=('' if t[0]=='،' else ' ')+t;continue # the chain broken into single words
        tgt.append(re.sub('^[:،] *','',t));head=False
for k in kitabs: # headings that the digital copy cut in two, and empty ones
    bs=k['b']
    for i in range(len(bs)-2,-1,-1):
        if not bs[i]['h'] and not bs[i]['x'] and re.search(r'^(باب|ذكر|باب ترك|الرخصة في|.* من)$',bs[i]['t']): bs[i+1]['t']=bs[i]['t']+' '+bs[i+1]['t'];bs[i]['t']=''
    for b in bs: # the model contracts of kitab 35 run on from their headings
        if not b['h'] and len(b['t'])>150 and (m:=re.match('(.*?) (["«].*)',b['t'])): b['t']=m[1];b['x']=[' '.join([m[2],*b['x']])]
    k['b']=[b for b in bs if b['t'] or b['x'] or b['h']]
for o,k in list(lib.texts(kitabs)): o[k]=' '.join(re.sub('صلى اللهم عليه','صلى الله عليه',o[k]).replace(',','،').replace(' ،','،').replace(' :',':').replace('رسول صلى عليه وسلم','رسول الله صلى الله عليه وسلم').replace('تفعله .','تفعله.').split())
next(h for k in kitabs for b in k['b'] for h in b['h'] if h['n']==[317])['n'].append(318) # the edition passes over this number
lib.numbers(kitabs,5758)
log=[]
lib.collate(kitabs,OTHERS,SKIP,SWAP,log)
at={h['n'][0]:h['x'] for k in kitabs for b in k['b'] for h in b['h']}
for n,old,new in FIX:
    i=[j for j,x in enumerate(at[n]) if old in x];assert i,(n,old)
    at[n][i[0]]=at[n][i[0]].replace(old,new)
lib.tidy(kitabs)
if os.environ.get('LOG'): open(os.environ['LOG'],'w').write('\n'.join(' | '.join(map(str,x)) for x in log))
lib.vocalise(kitabs,CSVF)
lib.write(kitabs,OUT)
