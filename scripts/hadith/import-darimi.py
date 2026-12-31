r"""Builds data/hadith/darimi/*.json, the text behind /hadith/darimi/.

  python3 scripts/hadith/import-darimi.py <openiti file> <open-hadith-data csv> \
      <JK000842> <Shia001713Vols> <ShamAY0038095> data/hadith/darimi

Letters, punctuation, order, headings and numbers: OpenITI 0255CabdAllahDarimi.Sunan.Shamela0021795-ara3 (github.com/OpenITI/0275AH),
a digital copy of the edition of Husayn Salim Asad al-Darani (Dar al-Mughni). His notes and gradings are left out.
The opening part of the book, before Kitab al-Tahara, is kitab 0.
lib.collate corrects ours where all the other copies agree against it.
Harakat: Open-Hadith-Data (github.com/mhashim6/Open-Hadith-Data); see lib.py.
"""
import re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib
SRC,CSVF,*OTHERS,OUT=sys.argv[1:]
# at these numbers the other printings differ by a reading of theirs, not by a slip of our copy
SKIP={42,46,246,265,591,675,678,728,890,970,1228,1229,1262,1483,1502,1821,1865,1930,1956,2013,2067,2158,2294,2455,2497,2637,2781,2849,2933,3097,3162,3269,3375}
SWAP=set();FIX=[(1189,'شعبة,','شعبة،')]
RENUMBER={(698,672):699}
kitabs=[{'n':0,'t':'مقدمة الكتاب','b':[]}];cur=tgt=None;note=True;last=0
def entry(n):
    h={'n':[n],'x':[]}
    if any(x['n']==[n] for b in kitabs[-1]['b'] for x in b['h']): h['a']=f'{n}b' # "repeated" in the print
    cur['h'].append(h);return h['x']
for l in lib.body(SRC):
    l=' '.join(re.sub(r'</?span[^>]*>|[\u200c\u200d]','',l).split())
    if l in ('#','','### |','[ص]') or re.match(r'(# |### \|+ )\[ص: *\d+\]$',l) or l.startswith('# [البحر'): continue
    if l.endswith('[تعليق المحقق]'): note=1;continue
    if note==1 and note is not True and l.startswith('# '): note=False;continue # a note is one paragraph; what follows it on the next page is the hadith again
    if m:=re.match(r'### \$ (\d+) - (.*)',l): kitabs.append({'n':int(m[1]),'t':m[2],'b':[]});cur=tgt=None;note=False
    elif m:=re.match(r'### \| (\d+) *-$',l):
        n=RENUMBER.get((last,int(m[1])),int(m[1]));last=n;note=False
        if cur is None: cur={'t':'','x':[],'h':[]};kitabs[-1]['b'].append(cur)
        tgt=entry(n)
    elif m:=re.match(r'### \| (باب.*|رسالة .*|أبواب .*)',l): note=False;cur={'t':m[1],'x':[],'h':[]};kitabs[-1]['b'].append(cur);tgt=cur['x']
    elif l.startswith('###'): print('heading left out',l[:90])
    elif not note:
        assert l[:2]=='# ',l
        t=l[2:]
        if not lib.core(t): print('left out',t);continue
        if m:=re.match(r'(1224|1283|2532) (?:م|مكرر) - (.*)',t): tgt=entry(int(m[1]));t=m[2]
        t=re.sub('^مكرر (?=أخبرنا)','',t)
        if cur and tgt is cur['x'] and (cur['t']=='باب' or re.match(r'\[[^\]]*\]$',t)): cur['t']+=' '+t;continue # the rest of the heading
        if tgt is None: cur={'t':'','x':[],'h':[]};kitabs[-1]['b'].append(cur);tgt=cur['x']
        # the copy sets the end of the isnad on a new line, and breaks at every page: only a closed sentence ends a paragraph
        if tgt and not re.search('[.؟»"}]$',tgt[-1]) and ' ... ' not in t: tgt[-1]+=' '+t
        else: tgt.append(t)
for o,k in lib.texts(kitabs): o[k]=' '.join(re.sub(r' ([،:.؟])(?=\s|$)',r'\1',o[k].replace(',','،')).split())
if os.environ.get('RAW'): exec(open(os.environ['RAW'],encoding='utf8').read())
lib.numbers(kitabs,3546)
log=[]
lib.collate(kitabs,OTHERS,SKIP,SWAP,log)
at={h.get('a',h['n'][0]):h['x'] for k in kitabs for b in k['b'] for h in b['h']}
for n,old,new in FIX:
    i=[j for j,x in enumerate(at[n]) if old in x];assert i,(n,old)
    at[n][i[0]]=at[n][i[0]].replace(old,new)
lib.tidy(kitabs)
if os.environ.get('LOG'): open(os.environ['LOG'],'w').write('\n'.join(' | '.join(map(str,x)) for x in log))
lib.vocalise(kitabs,CSVF)
lib.write(kitabs,OUT)
