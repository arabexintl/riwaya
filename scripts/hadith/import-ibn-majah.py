r"""Builds data/hadith/ibn-majah/*.json, the text behind /hadith/ibn-majah/.

  python3 scripts/hadith/import-ibn-majah.py <openiti file> <open-hadith-data csv> \
      <ShamAY0033959> <Shamela0098138> <Shia001731Vols> <JK000141> data/hadith/ibn-majah

Letters, punctuation, order, headings and numbers: OpenITI 0273IbnMajaQazwini.Sunan.Shamela0001198-ara1 (github.com/OpenITI/0275AH),
a digital copy of the edition of Muhammad Fuad Abd al-Baqi (Dar Ihya al-Kutub al-Arabiyya). It has all headings at one level:
a kitab is known by its first word. The opening part of the book, before Kitab al-Tahara, is kitab 0.
lib.collate corrects ours where all the other copies agree against it.
Harakat: Open-Hadith-Data (github.com/mhashim6/Open-Hadith-Data); see lib.py.
"""
import re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib
SRC,CSVF,*OTHERS,OUT=sys.argv[1:]
SKIP={1493,1076};SWAP=set();FIX=[(2538,'_ أظنه عن جرير بن يزيد _','- أظنه عن جرير بن يزيد -'),(3557,'_ أو قال: ألقى _','- أو قال: ألقى -'),(2287,'خير شريك كنت،','خير شريك، كنت'),(400,'عيسى _ عبيس _ بن','عيسى - عبيس - بن')]
kitabs=[];cur=tgt=None
def newbab(t):
    global cur,tgt
    cur={'t':t,'x':[],'h':[]};kitabs[-1]['b'].append(cur);tgt=cur['x']
L=[' '.join(re.sub(r'</?span[^>]*>|[\u200c\u200d]','',l).split()) for l in lib.body(SRC)]
L=[l for l in L if l not in ('#','','[ص]')]
# a heading at the foot of a page stands one word to a line after the hadith before it; metres of verses are not in the book
i=0
while i<len(L):
    if L[i] in ('# باب','# أبواب') and not L[i-1].startswith('###'):
        j=next(j for j in range(i,len(L)) if L[j].startswith('###'))
        L[i:j]=['### | '+' '.join(x[2:] for x in L[i:j]).replace(' ،','،')]
    i+=1
L=[l for l in L if not l.startswith('# [البحر')]
held=''
q=next(i for i,l in enumerate(L) if l.startswith('### | 2723 -'));assert L[q-4:q]==['# قال','# أبو','# الحسن','# القطان'] # these words open 2723
L[q+1]='# قال أبو الحسن القطان'+L[q+1][2:];del L[q-4:q]
for i,l in enumerate(L):
    nxt=L[i+1] if i+1<len(L) else ''
    if m:=re.match(r'### \| (\d+) *-',l):
        n=[int(m[1])]
        if cur is None: newbab('')
        if not (cur['h'] and cur['h'][-1]['n']==n): cur['h'].append({'n':n,'x':[]})
        tgt=cur['h'][-1]['x']
    elif m:=re.match(r'### \| (كتاب .*|افتتاح .*)',l): kitabs.append({'n':len(kitabs),'t':m[1],'b':[]});cur=tgt=None
    elif m:=re.match(r'### \| (.*)',l): newbab(m[1])
    else:
        assert l[:2]=='# ',l
        t=l[2:]
        if t=='حدثنا' and nxt.startswith('###'): held=t+' ';continue # the first word of the next hadith
        if not kitabs: print('before the book:',t[:80]);continue
        if re.match('(باب|فضل|فضائل|ذكر) ',t) and nxt.startswith(('### ','# حدثنا')) and len(t)<200: newbab(t);continue # a heading that the copy left unmarked
        if not lib.core(t): continue
        if t.startswith('[ش '): continue # a gloss of the editor
        if tgt is None: newbab('')
        tgt.append(held+t);held=''
for k in kitabs: # words of a heading, or the first word of a hadith, that stand on a line of their own
    for b in k['b']:
        if not b['x'] or 'بسم الله' in b['x'][0]: continue
        x=b['x'].pop();assert not b['x'] and len(x)<20 and b['h'],(b['t'],x)
        if x=='حدثنا': b['h'][0]['x'][0]='حدثنا '+b['h'][0]['x'][0]
        else: b['t']=(b['t']+('' if len(x)==1 else ' ')+x).strip()
    for b in k['b']: # the note to 2696 stands in our copy as a second 2708
        for i in range(len(b['h'])-1,0,-1):
            if b['h'][i]['n']==[2708] and b['h'][i-1]['n']==[2696]: b['h'][i-1]['x']+=b['h'].pop(i)['x']
for o,k in list(lib.texts(kitabs)): o[k]=re.sub('(رسول|النبي) (?:الله )?صلى عليه وسلم',lambda m:m[1]+(' الله' if m[1]=='رسول' else '')+' صلى الله عليه وسلم',' '.join(re.sub(r' ([،:.])(?=\s|$)',r'\1',o[k].replace(',','،').replace('_ صلى الله عليه وسلم _','صلى الله عليه وسلم')).split()))
if os.environ.get('RAW'): exec(open(os.environ['RAW'],encoding='utf8').read())
lib.numbers(kitabs,4341)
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
