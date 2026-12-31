r"""Builds data/hadith/ahmad/*.json, the text behind /hadith/ahmad/.

  python3 scripts/hadith/import-ahmad.py <openiti file> <open-hadith-data csv> \
      <Shamela0025794> <JK000145> <ShamAY0033963> data/hadith/ahmad

Letters, punctuation, order, headings and numbers: OpenITI 0241IbnHanbal.Musnad.Shamela0013157-ara1 (github.com/OpenITI/0250AH),
a digital copy of the edition of Shuayb al-Arnaut and others (al-Risala). Its notes and gradings are not in this copy.
The Musnad goes by Companions, not by subjects. So that no page grows too long, it is cut into pages ("kitabs" here):
each of the Ten, and a Companion of 150 hadiths or more, has pages of his own, of up to 400 hadiths in parts of 50 ("p"); the others follow
one another within their musnad ("g"). These cuts are ours; the headings are those of the print.
lib.collate corrects ours where all the other copies agree against it.
Harakat: Open-Hadith-Data (github.com/mhashim6/Open-Hadith-Data); see lib.py.
"""
import re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib
SRC,CSVF,*OTHERS,OUT=sys.argv[1:]
# numbers whose text is there, but the copy does not show where in the hadith before it begins
JOINED={9126,11073,11593,11781,15414,15863,15966,16513}
SKIP={1762};SWAP=set();FIX=[]
FRESH=r'(?:حدثنا|وحدثنا|حدثني|أخبرنا|أنبأنا|قرأت على|حدثناه)\b'
GROUPS={'مسند العشرة المبشرين بالجنة':0,'مسند الصحابة بعد العشرة':0,'مسند أهل البيت رضوان الله عليهم أجمعين':0,'ومن مسند بني هاشم':'مسند بني هاشم','مسند المكثرين من الصحابة':0,'مسند المكيين':0,
 'مسند المدنيين':0,'مسند الشاميين':0,'أول مسند الكوفيين':'مسند الكوفيين','أول مسند البصريين':'مسند البصريين','مسند الأنصار':0,'الملحق المستدرك من مسند الأنصار بقية خامس عشر الأنصار':'الملحق المستدرك من مسند الأنصار',
 'مسند النساء':0,'من مسند القبائل':'مسند القبائل'}
WITHIN={'مسند الخلفاء الراشدين','مسند باقي العشرة المبشرين بالجنة','تتمة مسند الأنصار'} # headings over headings, inside a group
secs=[];g='';page=False;extra=0
for l in lib.body(SRC):
    l=' '.join(re.sub(r'</?span[^>]*>|[\u200c\u200d]','',l).split())
    if l=='[ص]' or re.match(r'(# |### \|+ )\[ص: *\d+\]$',l): page=True;continue
    if l in ('#','','### |') or l.startswith('# [البحر'): continue
    if m:=re.match(r'### \|+ (\d+) *-$',l): cur['h'].append({'n':[int(m[1])],'x':[],'f':[]})
    elif m:=re.match(r'# (20317|24459)(?: -)?$',l): cur=secs[-1];cur['h'].append({'n':[int(m[1])],'x':[],'f':[]})
    elif l=='### | 0': continue
    elif m:=re.match(r'### \|+ (.*)',l):
        t=m[1]
        if t in GROUPS: g=GROUPS[t] or t
        if t in GROUPS and t!='مسند الأنصار' or t in WITHIN: page=False;continue
        cur={'t':t,'g':g,'x':[],'h':[]};secs.append(cur)
    else:
        assert l[:2]=='# ',l
        t=l[2:]
        if g.startswith('الملحق') and (not cur['h'] or re.match(r'(\. )?'+FRESH,t)): # these are 24009/1, 24009/2 and so on in the print
            extra+=1;cur['h'].append({'n':[24009],'s':extra,'x':[],'f':[]});t=re.sub(r'^\. ','',t);page=False
            if extra>1: cur['h'][-1]['a']=f'24009-{extra}'
        if not cur['h']:
            if cur['t']=='مسند الأنصار': cur['t']=t
            elif re.match('(من|عن|أدرك) ',t) and len(t)<60: cur['t']+=' '+t # the rest of the heading
            else: cur['x'].append(t)
            page=False;continue
        if m:=re.match(r'(«?)(7343 - |10152 - )(.*)',t): cur['h'].append({'n':[int(re.sub(r'\D','',m[2]))],'x':[],'f':[]});t=m[1]+m[3] # numbers that stand inside the text
        if m:=re.match(r'3276 م - (.*)',t): cur['h'].append({'n':[3276],'a':'3276b','x':[],'f':[]});t=m[1]
        x=cur['h'][-1]['x']
        if x and page: x[-1]=re.sub(r' (?=[،:.؛؟»])','',x[-1]+' '+t) if re.match('[،:.؛؟»]',t) else x[-1]+' '+t
        elif x and not re.search('[.؟»"}]$',x[-1]) and not re.match('(و?قال|'+FRESH+')',t) and ' ... ' not in t: x[-1]+=' '+t
        else:
            if re.match(FRESH,t): cur['h'][-1]['f'].append(len(x))
            x.append(t)
    page=False
SHARED={9937:9936,19446:19445} # one hadith under two numbers in the print
for s in secs:
    a=s['h'][0]['n'][0] if s['h'] else 0
    if s['x'] and a in (15667,16558): s['h'].insert(0,{'n':[a-1],'x':s['x'],'f':[]});s['x']=[] # the copy lost its number
    for h in s['h']:
        if h['n'][0] in SHARED: h['n'].insert(0,SHARED[h['n'][0]])
CUT={1431:'فذكره، ',22669:'مثله. '} # the next number begins after these words, on the same line
for s in secs:
    for h in s['h'][:]:
        if h['n'][0] in CUT:
            a,b=' '.join(h['x']).split(CUT[h['n'][0]]);h['x']=[a+CUT[h['n'][0]].strip(' ،')];h['f']=[]
            s['h'].insert(s['h'].index(h)+1,{'n':[h['n'][0]+1],'x':[b],'f':[]})
s,h=next((s,h) for s in secs for h in s['h'] if h['n']==[16663] and len(h['x'])==2) # the first of the two is 16662
s['h'].insert(s['h'].index(h),{'n':[16662],'x':[h['x'].pop(0)],'f':[]});h['f']=[]
# numbers whose heading the copy lost: their text stands in the hadith before, each beginning with its isnad on a new line
flat=[(s,h) for s in secs for h in s['h']]
for (s,h),(_,nx) in zip(flat,flat[1:]):
    k=nx['n'][0]-h['n'][-1]-1;f=[i for i in h['f'] if i]
    if k<1 or 's' in h or 's' in nx: continue
    if len(f)==k:
        at=s['h'].index(h);cut=f+[len(h['x'])]
        s['h'][at+1:at+1]=[{'n':[h['n'][0]+j+1],'x':h['x'][cut[j]:cut[j+1]],'f':[]} for j in range(k)];h['x']=h['x'][:f[0]]
    elif k==1 and h['n'][0]+1 in JOINED: h['n'].append(h['n'][0]+1)
    elif f: print('look at',h['n'],k,[h['x'][i][:60] for i in f])
for s in secs:
    for h in s['h']: del h['f']
empty=[s for s in secs if not s['h']]
print('headings without hadiths',[s['t'][:70] for s in empty],'text before a first hadith',[(s['t'][:30],s['x'][0][:60]) for s in secs if s['x']])
kitabs=[];own=lambda s:len(s['h'])>=150 or s['g'].startswith('مسند العشرة')
def new(t,g): kitabs.append({'n':len(kitabs)+1,'t':t,'g':g,'b':[]});return kitabs[-1]['b']
i=0
while i<len(secs):
    s=secs[i]
    if own(s):
        parts=[s['h'][j:j+50] for j in range(0,len(s['h']),50)];pages=[parts[j:j+8] for j in range(0,len(parts),8)]
        if len(pages)>1 and len(pages[-1])<3: rest=pages.pop();pages[-1]+=rest
        for k,pp in enumerate(pages):
            b=new(s['t']+(f' ({k+1})' if len(pages)>1 else ''),s['g'])
            b+=[{'t':s['t'] if len(parts)==1 else '',**({'p':8*k+j+1} if len(parts)>1 else {}),'x':s['x'] if not k and not j else [],'h':q} for j,q in enumerate(pp)]
        i+=1;continue
    j=i;run=[]
    while j<len(secs) and secs[j]['g']==s['g'] and not own(secs[j]): run.append(secs[j]);j+=1
    pages=[[]]
    for q in run:
        if pages[-1] and sum(len(z['h']) for z in pages[-1])+len(q['h'])>300: pages.append([])
        pages[-1].append(q)
    for pp in pages: new(s['g'],s['g']).extend({'t':q['t'],'x':q['x'],'h':q['h']} for q in pp)
    i=j
for name in {k['g'] for k in kitabs}: # pages that bear the name of their musnad alone
    same=[k for k in kitabs if k['t']==name]
    for j,k in enumerate(same): k['t']+=f' ({j+1})' if len(same)>1 else ''
# numbers that are not those of verses are marks of footnotes or pages
for o,k in lib.texts(kitabs): o[k]=re.sub(r'\[[^\]]*\]| *(?<![\d(])\d+(?!\d)',lambda m:m[0] if m[0][0]=='[' else '',o[k])
for o,k in lib.texts(kitabs): o[k]=' '.join(re.sub(r' ([،:.؟])(?=\s|$)',r'\1',o[k].replace(',','،')).split())
if os.environ.get('RAW'): exec(open(os.environ['RAW'],encoding='utf8').read())
lib.numbers(kitabs,27647)
print(max(sum(len(b['h']) for b in k['b']) for k in kitabs),'hadiths on the longest page')
log=[]
lib.collate(kitabs,OTHERS,SKIP,SWAP,log)
at={h.get('a',h['n'][0]):h['x'] for k in kitabs for b in k['b'] for h in b['h']}
for n,old,new_ in FIX:
    i=[j for j,x in enumerate(at[n]) if old in x];assert i,(n,old)
    at[n][i[0]]=at[n][i[0]].replace(old,new_)
lib.tidy(kitabs)
if os.environ.get('LOG'): open(os.environ['LOG'],'w').write('\n'.join(' | '.join(map(str,x)) for x in log))
lib.vocalise(kitabs,CSVF)
lib.write(kitabs,OUT)
